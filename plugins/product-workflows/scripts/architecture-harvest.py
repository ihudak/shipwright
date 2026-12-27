#!/usr/bin/env python3
"""architecture-harvest.py — harvest the decisions of the ARDs on the specs repository's
default branch into the team architecture knowledge base, <specs>/architecture/.

Run by the harvest-decisions command; the format it writes is the plugin's
architecture-kb reference, and a change to either is a change to both. Python
standard library only.

  architecture-harvest.py --specs <root> --ref <ref> [--layout vi|prd] [--dry-run]
  architecture-harvest.py --specs <root> --ref <ref> --pending-kb
  architecture-harvest.py --specs <root> --ref <ref> [--layout vi|prd] --deviations <folder>
  architecture-harvest.py --lines
  architecture-harvest.py --selftest

<root> is the specs repository's top level. Every input — the ARDs, the files that
cite their decisions and the records already written — is read from <ref> with git,
never from the working tree, so an uncommitted or unmerged ARD is never harvested. git-read.py,
the copy beside this file, makes each read, so none runs a program the repository's configuration
names or fetches anything: a partial clone that lacks what a read needs stops the run.
The plan prints as JSON; without --dry-run it is also written into
<root>/architecture/ in the working tree, and never outside it. Nothing is ever deleted.
--pending-kb lists the kb/ branches not yet on <ref> — neither its ancestors nor carrying an
architecture/ tree it has held, which is what a squash or rebase merge leaves.
--deviations writes nothing, and lists for /create-ard what the documents on <ref> record as departing from a decision of the ARDs
that stand right in <folder>, relative to <root>: {deviations: [{decision, status, superseded_by, file, line, text}]}, by the reading
the harvest itself makes of them.
--lines prints what it reads on standard input, another program's output, line by line as it may be shown: what
cannot be read left out, at most 300 characters, and `| ` ahead of each, so that none passes for a line of the run's.

Layouts: `vi` — <KEY>_ARD.md and <EPIC>-<area>_ARD.md under specifications/<VI>-<slug>/;
`prd` — ard.md and ard-<area>.md in PRD-<KEY>-<slug>/ and EPIC-<KEY>-<slug>/ folders, never
ard-seed.md, a seed.

Exit 0: it ran — problems are listed in the plan, never signalled by the exit code.
Exit 2: it could not run (not a repository's top level, an unknown ref, any unexpected
error). --selftest builds its fixtures in temporary repositories at run time.
"""

import argparse
import collections
import contextlib
import functools
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is



def _load(name):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


GR = _load("git-read")

KB = "architecture"
EXCLUDED_DIRS = {"revisions", "dev-workflows", "attachments"}  # and any *-import/ folder: a tracker export
LABELS = ("Binds", "Prevents", "Rule", "Alternatives", "Supersedes", "Superseded by", "Withdrawn")
LABEL_RE = re.compile(r"\*\*(%s):\*\*" % "|".join(re.escape(x) for x in LABELS))
HEADING_RE = re.compile(r"^###\s+\[AD[#-](\d+)\]:\s*(.*?)\s*$")
HEADING_ANY_RE = re.compile(r"^###\s+\[AD")
HEADING_NOCOLON_RE = re.compile(r"^###\s+\[AD[#-]\d+\](?!:)")
HEADING_NOBRACKET_RE = re.compile(r"^###\s+AD[#-]\d+")
HEAD_RE = re.compile(r"^ {0,3}(#{1,6})[^\S\r\n]+(.*?)\s*$")
# a decision's id in a heading's place, in a line that is no `### [AD#N]: <title>`: behind the marks of a heading, a list, a
# quote or a tag, or alone at the start of a line with a colon behind it, in bold, or underlined; not a link's definition
_MARKS = r"(?:(?:[-*+>]|\d+(?:\.\d+)*[.)]?|\[[ x]?\])\s+|>)*(?:#{1,6}|<(?:h[1-6]|summary|strong|b)\b[^>]*>)\s*"
_ID = r"(?:<[^>]*>|[*_`\s])*\[?\s*(?:AD\s*[#-]\s*|(?-i:AD)\s?(?=\d{1,2}\b))(\d+)\b"
MISHEADED_RE = re.compile(_MARKS + r"(?:\d+(?:\.\d+)*[.)]?\s+)?" + _ID + r"(?:</[^>]*>|[\]*_`\s])*(:?)", re.I)
SPOKEN_RES = tuple(re.compile(p, re.I) for p in (_MARKS + r".*?\[AD[#-](\d+)\][*_]*\s*:", r"(?:>\s*)*[*_]*\[?AD[#-](\d+)\]?[*_]*\s*:(?!\s*<?(?:#|\.{0,2}/|\w+://|\S+\.md\b)\S*\s*(?:[\"'(].*)?$)", r"(?:>\s*)*(?:\*\*|__)\[?AD[#-](\d+)\b.*(?:\*\*|__)$"))
UNDERLINED_RE = re.compile(r"[*_]*\[?AD[#-](\d+)\b", re.I)
FENCE_RE = re.compile(r"^\s*(?:(?:[-*+]|\d+[.)])\s+)*(`{3,}|~{3,})(.*)$")
SKIP = "\0"  # a line that held a comment and nothing else: no blank line, and no text
# the sections of an ARD, the ard-format reference's
ARD_SECTIONS = ("Context", "Grounding findings", "Architecture decisions", "Inherited invariants", "Inherited threats", "Cross-repo / component approach", "Contracts", "Stack & invariants",
                "Edge cases & risks", "Open questions", "Deferred")
CITE_RE = re.compile(r"\[AD[#-](\d+)\]")
# a deviation is a plain list line; one an older specification holds as a checkbox item is the same record while it is open,
# or where an update ticked it as adopted; ticked otherwise, the departure has ended and the line records none, and neither
# does one quoted in a fenced code block or a comment
DEVIATION_RE = re.compile(r"^\s*[-*]\s*(?:\[([ xX])\]\s*)?ARD deviation:\s*\[AD[#-](\d+)\]\s*(.*?)(\s*(?<![—–-])[—–-]+\s*adopted in Version\s+\S+)?\s*$")
FLAG_RE = re.compile(r"\s*(?<![—–-])[—–-]+\s*flag:\s*[^\s:]+\s*$")  # in both a run of dashes is tried from its first alone, or a long one costs its square
KEY = r"[A-Z][A-Z0-9_]*(?:-\d+)+"
KEY_RE = re.compile(r"^%s\Z" % KEY)  # `$` would take a line break behind it
# an area part as an area ARD's name gives it: letters, digits and marks of any script and . _ @ + -
RECORD_ID = KEY + r"(?:-[\w.@+\-\x80-\U0010ffff]{1,255}?)?-AD\d+"  # one class, since two that share a letter try each letter both ways; no longer than a file's name
SUPERSEDES_RE = re.compile(r"\[((%s)\b[^\]]{0,1000})\]\(([^)]*)\)" % RECORD_ID)
VI_ARD_RE = re.compile(r"^([A-Z][A-Z0-9_]*-\d+)(?:-([a-z0-9][a-z0-9-]*))?_ARD\.md$")
VI_FOLDER_RE = re.compile(r"^([A-Z][A-Z0-9_]*-\d+)")
# ard-seed.md is the seed /product-workflows:brd-intake --sort-existing writes, never an ARD
# (/product-workflows:create-ard Phase 0 step 4): passed over by name, never harvested or reported
PRD_ARD_RE = re.compile(r"^(?!ard-seed\.md$)ard(?:-(.*))?\.md$")  # an area ARD's whole name is then held to in_class()
KIND_FOLDER_RE = re.compile(r"^(BRD|PRD|EPIC)-(%s)(?=-|$)" % KEY)
GENERATED = "<!-- Generated by /harvest-decisions from the source ARD — change the ARD, not this file. -->"
OWNED = ("id", "title", "type", "status", "scope", "vi", "prd", "epic", "source", "components", "tags", "superseded_by")
GROUP = {"vi": ("vi", "VI"), "prd": ("prd", "PRD")}


class Abort(Exception):
    """The run cannot proceed: exit 2."""


def problem(kind, path, line, detail):
    return {"kind": kind, "file": path, "line": line, "detail": detail}


def quoted(text):
    """What git said, on one line, without the addresses in it: a remote's can hold a credential."""
    return re.sub(r"\S*://.*@\S*|\S*(?:://|@)\S*", "<an address>", " ".join(text.split()))


@functools.cache
def inert(root, precompose=None):
    """The inert read of the repository at <root>, built once a run, since nothing here changes a repository's
    configuration, HEAD or checkout. <precompose> sets core.precomposeunicode for it, "true" or "false": in the variable
    git hands its own -c settings on in, which every version of git reads."""
    env = dict(os.environ)
    if precompose:
        env["GIT_CONFIG_PARAMETERS"] = (env.get("GIT_CONFIG_PARAMETERS", "") + " 'core.precomposeunicode=%s'" % precompose).strip()
    try:
        return GR.inert(root, env)
    except GR.NotRun as e:
        raise Abort("%s: git is not run there: %s" % (root, quoted(str(e))))


def _lacks(root):
    """What to add to a failure in a clone that may lack what the read needed."""
    return "; this partial clone may not have fetched it, and nothing is fetched here: make a full clone, without --filter" if partial(root) else ""


@functools.cache
def partial(root):
    """Whether the clone may lack objects it knows of. Listed whole and matched here: git matches a pattern of keys in the
    caller's locale, and misses a name that is not in it."""
    r = GR.run(inert(root), "config", "-z", "--name-only", "--list", stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return any(k == b"extensions.partialclone" or k.startswith(b"remote.") and k.endswith(b".promisor") for k in r.stdout.split(b"\0"))


def git_bytes(root, *args, settings=(), none=None):
    """What `git <args>` prints in <root>, or None where it exits with <none>, the code by which that command says there is
    nothing. Any other failure stops the run: what was not read is never taken for what is not there."""
    r = GR.run(inert(root), *args, settings=("-c", "core.quotePath=false", *settings), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if none is not None and r.returncode == none:
        return None
    if r.returncode:
        raise Abort("%s: git %s: %s%s" % (root, " ".join(args), quoted(r.stderr.decode("utf-8", "replace")) or "exit %d" % r.returncode, _lacks(root)))
    return r.stdout


def git(root, *args, settings=(), none=None):
    out = git_bytes(root, *args, settings=settings, none=none)
    return None if out is None else out.decode("utf-8", "replace")


def changes(root, precompose=None):
    """What a plain status lists, each new file by itself, and which of it is in doubt, as git-read.py's changes() gives them."""
    try:
        return GR.changes(inert(root, precompose), untracked="all")
    except GR.NotRun as e:
        raise Abort("%s: its status could not be read: %s%s" % (root, quoted(str(e)), _lacks(root)))


def refs(root, *args):
    """The refs `for-each-ref <args>` lists. git leaves out one whose content it cannot read, with a word on stderr and exit
    0; that stops the run. One that names a branch which is not there, as a pruning fetch leaves origin/HEAD, holds nothing."""
    r = subprocess.run(GR.argv(inert(root), "for-each-ref", "--format=%(refname)", *args), env={**inert(root).env, "LC_ALL": "C"},
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    said = r.stderr.decode("utf-8", "replace")
    lost = re.findall(r"ignoring broken ref (\S+)", said)
    if r.returncode or lost:
        raise Abort("%s: git cannot read %s" % (root, "the ref " + lost[0] if lost else "its refs: " + quoted(said)))
    return r.stdout.decode("utf-8", "replace").split()


def commit_of(root, ref):
    """The full sha of the commit <ref> names, or None where there is no such ref. A ref that names a commit this clone does
    not hold, or that git cannot read, stops the run: git's exit code is the same for all three."""
    out = git(root, "rev-parse", "--verify", "--quiet", ref + "^{commit}", none=1)
    if out:
        return out.strip()
    if git(root, "rev-parse", "--verify", "--quiet", ref, none=1):
        raise Abort("%s: %s names no commit this clone holds" % (root, ref))
    full = (git(root, "symbolic-ref", "--quiet", ref, none=1) or "").strip() if ref == "HEAD" else ref
    refs(root, *(at + full for at in ("", "refs/heads/", "refs/remotes/", "refs/tags/")))
    return None


def check_top(root):
    """Stop where <root> is not a repository's top level."""
    if not os.path.isdir(root):
        raise Abort("%s is not a directory" % root)
    inert(root)  # its own failure is not that there is no repository
    try:
        top = git(root, "rev-parse", "--show-toplevel").rstrip("\n")
    except Abort as e:
        raise Abort("%s is not a git repository this can read: %s" % (root, e))
    try:  # the same folder, however each spells it: in another case, on a file system that takes both for one
        same = os.path.samefile(top, root)
    except OSError:
        same = False
    if not same:
        raise Abort("%s is not its repository's top level (%s is)" % (root, top))


def resolve(root, ref):
    """The full sha <ref> names, once <root> is proven to be a repository's top level."""
    check_top(root)
    sha = (commit_of(root, "refs/remotes/" + ref) if ref.startswith("origin/") else None) or commit_of(root, ref)  # a tag can have that name too
    if not sha:
        raise Abort("unknown ref %s" % ref)
    return sha


def list_files(root, sha):
    return [p for p in git(root, "ls-tree", "-r", "-z", "--name-only", sha).split("\0") if p]


# git on macOS otherwise composes each argument, so a path a tree holds decomposed, handed back as `ls-tree` printed it,
# names nothing. Only for a path in a tree: a call that reads the work tree needs the setting on, or every such name is
# untracked.
AS_SPELLED = ("-c", "core.precomposeunicode=false")


def evened(text):
    """The text with a run of more than 200 blanks inside a line cut to 200: nobody means more by them, and every pattern that
    looks for the end of a word or a line would otherwise try the run from each of its blanks."""
    return re.sub(r"[^\S\n]{201,}", lambda m: m.group()[:200], text)


def read(root, sha, path):
    return evened(git(root, "show", "%s:%s" % (sha, path), settings=AS_SPELLED))


def entry(root, rev, path):
    """What <rev> holds at <path>, "<mode> <type> <object>", or None where it holds nothing there. ls-tree fails on a folder
    a partial clone lacks, where git's other tests answer as they do for a path that is not there."""
    return git(root, "ls-tree", "-z", "--full-tree", rev, "--", path, settings=AS_SPELLED).partition("\t")[0] or None


def natural(s):
    return [int(t[:999]) if t.isdecimal() else t for t in re.split(r"(\d+)", s)]


def in_class(name):
    """workflows-core:addressing §2's class of a folder's name, matched whole: a letter, a digit or _
    first, then letters, digits and combining marks of any script and . _ @ + -, and no `..` — the
    class workflows-core:ard-resolution holds an area ARD's name to before it reads one."""
    return bool(name) and ".." not in name and (name[0] == "_" or name[0].isalnum()) and all(
        c.isalnum() or c in "._@+-" or unicodedata.category(c).startswith("M") for c in name)


# --- what may be shown -------------------------------------------------------------------
# A name in a repository can hold a line that passes for one of the run's, a terminal's escape, or marks that nobody sees or
# that turn the text round. The scripts here print what they read through printed(): a name that is not fit is told of by a
# phrase, and a file's that is honest and only not in the class is shown whole, in quotes.

BRANCH_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._/@+-]*")  # read-only-repos's safe class
OUTSIDE = "whose name is outside the safe class"
SEEN_RE = re.compile(r"[ '!#%&(),=?~]")  # what an honest file's name holds beside the class
HIDDEN_RE = re.compile("[\u034f\u115f\u1160\u17b4\u17b5\u180b-\u180f\u2d7f\u3164\ufe00-\ufe0f\uffa0\U0001107f\U00013441\U00013442\U00016fe4\U0001bc9d\U000e0100-\U000e01ef]")  # letters and marks nobody sees


def fit(name):
    """Whether a name is in the class and holds nothing that is not seen."""
    return in_class(name) and not HIDDEN_RE.search(name)


def shown(name, what="a file"):
    """A path as it may be shown: whole where each part of it is fit, a file's with a dot, an @ or a + in front too; a file's in
    quotes where a part is not for a sign of SEEN_RE alone; else a phrase, with the folders above."""
    parts = name.rstrip("/").split("/") if name else []
    if all(map(fit, parts)):
        return name
    if what == "a file" and all(x[:1] != "-" and fit("_" + SEEN_RE.sub("", x)) for x in parts):
        return '"%s"' % name if SEEN_RE.search(name) else name
    above = parts[:next(i for i, x in enumerate(parts) if not fit(x))]
    return "%s%s %s" % (what, " in %s/" % "/".join(above) if above else "", OUTSIDE)


def described(name):
    """Whether shown() tells of a file by the phrase alone, so that nothing can be done by what is printed of it."""
    return shown(name) not in (name, '"%s"' % name)


def a_folder(name):
    return shown(name, "a folder")


def an_id(name):
    return name if all(map(fit, name.split("/"))) else "an id outside the safe class"


def a_word(name):
    return name if fit(name) else "a value outside the safe class"


def a_branch(name):
    return name if not name or BRANCH_RE.fullmatch(name) else "a branch " + OUTSIDE


def one_line(text, most=1000):
    """Free text, a title or what a document says, as it may be shown: one line of what can be read."""
    return "".join(c if c.isprintable() else " " if c.isspace() else "" for c in HIDDEN_RE.sub("", text)).strip()[:most]


def whole(text):
    return one_line(text, None)


FILES = dict.fromkeys(("file", "files", "path", "source"), shown)


def printed(v, how, key=None):
    """What is printed of <v>, the output or a part of it under <key>: each string by <how>, {key: the function that shows it},
    and any other as one_line(). Of files or folders told of by one phrase, one is listed."""
    if isinstance(v, dict):
        return {k: printed(x, how, k) for k, x in v.items()}
    if isinstance(v, list):
        out = [printed(x, how, key) for x in v]
        return [x for i, x in enumerate(out) if x not in out[:i]] if how.get(key) in (shown, a_folder) or key == "doubt" else out
    return how.get(key, one_line)(v) if isinstance(v, str) else v


def not_run(script, e):
    """The one line an exit 2 prints."""
    return one_line("%s: not run (%s: %s)" % (script, type(e).__name__, " ".join(str(e).split())), 2000)


def conflict_key(key):
    """Two scope keys equal once NFC-normalised and case-folded are one: their records' files would be
    one file on a case- or normalisation-insensitive file system."""
    return unicodedata.normalize("NFC", key).casefold()


def excluded(path):
    """A folder never read: a reserved one, or a tracker export — an *-import/ folder carrying no key,
    so a feature or Epic folder whose slug merely ends in -import is still read."""
    for part in path.split("/")[:-1]:
        if part in EXCLUDED_DIRS:
            return True
        if part.endswith("-import") and not VI_FOLDER_RE.match(part) and not KIND_FOLDER_RE.match(part):
            return True
    return False


# --- frontmatter -------------------------------------------------------------------------

def split_frontmatter(text):
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return lines[1:i], lines[i + 1:]
    return [], lines


def fm_blocks(fm_lines):
    """Top-level keys in order, and each key's lines (its own and its indented continuation)."""
    order, blocks, cur = [], {}, None
    for ln in fm_lines:
        m = re.match(r"^([A-Za-z_][\w-]*):", ln)
        if m:
            cur = m.group(1)
            if cur not in blocks:
                order.append(cur)
            blocks[cur] = [ln]
        elif cur is not None:
            blocks[cur].append(ln)
    return order, blocks


def unquote(v):
    v = v.strip()
    if v.startswith('"'):
        try:
            return json.loads(v)
        except ValueError:
            return v.strip('"')
    if len(v) >= 2 and v[0] == v[-1] == "'":
        return v[1:-1]
    return v


def fm_scalar(blocks, key, strip_comment=True):
    if key not in blocks:
        return None
    v = blocks[key][0].split(":", 1)[1]
    if strip_comment and not v.strip().startswith('"'):
        v = re.sub(r"\s+#.*$", "", v)
    v = unquote(v)
    return None if v in ("", "null", "~") else v


def fm_list(blocks, key):
    """A flow list on the key's line, or the `- item` lines below it."""
    if key not in blocks:
        return []
    head = blocks[key][0].split(":", 1)[1].strip()
    if head.startswith("["):
        try:
            return [str(x) for x in json.loads(head)]
        except ValueError:
            return [unquote(x) for x in head.strip("[]").split(",") if x.strip()]
    out = []
    for ln in blocks[key][1:]:
        m = re.match(r"^\s*-\s*(.+?)\s*$", ln)
        if m:
            out.append(unquote(re.sub(r"\s+#.*$", "", m.group(1))))
    return out


def component_ids(blocks):
    ids = []
    for ln in blocks.get("components", [])[1:]:
        m = re.match(r"^\s*(?:-\s*)?id:\s*(.+?)\s*$", ln)
        if m:
            ids.append(unquote(re.sub(r"\s+#.*$", "", m.group(1))))
    return ids


# --- discovery ---------------------------------------------------------------------------

def discover_vi(files):
    ards, problems = [], []
    for p in files:
        parts = p.split("/")
        if len(parts) < 3 or parts[0] != "specifications" or excluded(p):
            continue
        m = VI_ARD_RE.match(parts[-1])
        if not m:
            continue
        fk = VI_FOLDER_RE.match(parts[1])
        if not fk:
            problems.append(problem("unparseable", p, 0, "its feature folder carries no key"))
            continue
        key, area, group = m.group(1), m.group(2), fk.group(1)
        if area:
            scope, skey, epic = "area", "%s-%s" % (key, area), key
        elif key == group:
            scope, skey, epic = "vi", key, None
        else:
            scope, skey, epic = "epic", key, key
        ards.append({"path": p, "key": skey, "scope": scope, "group": group, "epic": epic,
                     "folder": "/".join(parts[:2])})
    return ards, problems


def own_key(root, sha, path, fallback):
    _, blocks = fm_blocks(split_frontmatter(read(root, sha, path))[0])
    return fm_scalar(blocks, "key") or fallback


def folder_key(root, sha, folder, present):
    for name in ("prd.md", "ard.md"):
        if folder + "/" + name in present:
            k = own_key(root, sha, folder + "/" + name, None)
            if k and KEY_RE.match(k):
                return k
    return KIND_FOLDER_RE.match(folder.rsplit("/", 1)[-1]).group(2)


def discover_prd(root, sha, files, present):
    ards, problems = [], []
    for p in files:
        parts = p.split("/")
        if len(parts) < 3 or parts[0] != "specifications" or excluded(p):
            continue
        m = PRD_ARD_RE.match(parts[-1])
        if not m:
            continue
        if m.group(1) is not None and not (m.group(1) and in_class(parts[-1])):
            problems.append(problem("unparseable", p, 0, "an area ARD whose name names no area, or is outside "
                                                         "workflows-core:addressing §2's class of a name"))
            continue
        km = KIND_FOLDER_RE.match(parts[-2])
        if not km or km.group(1) == "BRD":
            problems.append(problem("unparseable", p, 0, "an ARD outside a PRD- or EPIC- folder"))
            continue
        prd_i = next((i for i in range(len(parts) - 2, 0, -1)
                      if parts[i].startswith("PRD-") and KIND_FOLDER_RE.match(parts[i])), None)
        if prd_i is None:
            problems.append(problem("unparseable", p, 0, "no PRD- folder holds this ARD"))
            continue
        folder = "/".join(parts[:prd_i + 1])
        key = own_key(root, sha, p, km.group(2))
        if not KEY_RE.match(key):
            problems.append(problem("unparseable", p, 0, "its key: %s is not a key" % an_id(key)))
            continue
        area, kind = m.group(1) and unicodedata.normalize("NFC", m.group(1)), km.group(1)  # one id, however the file's name is stored
        if area:
            scope, skey, epic = "area", "%s-%s" % (key, area), (key if kind == "EPIC" else None)
        elif kind == "PRD":
            scope, skey, epic = "prd", key, None
        else:
            scope, skey, epic = "epic", key, key
        ards.append({"path": p, "key": skey, "scope": scope, "group": folder_key(root, sha, folder, present),
                     "epic": epic, "folder": folder})
    return ards, problems


# --- parsing -----------------------------------------------------------------------------

def parse_fields(body):
    """The fields of a decision, each as it is written, but for a comment before or behind it; a label in a code block or a
    comment is none."""
    fields, lines = {"Supersedes": []}, body.split("\n")
    o = outline(lines)
    found = list(LABEL_RE.finditer("\n".join(o.bare)))
    shown = "\n".join(ln if i in o.code else o.bare[i] for i, ln in enumerate(lines))
    for i, m in enumerate(found):
        end = found[i + 1].start() if i + 1 < len(found) else len(body)
        text = shown[m.end():end]
        at = m.end() + len(text) - len(text.lstrip())
        value = re.sub(r"\s*·\s*$", "", body[at:at + len(text.strip())]).strip()
        value = re.sub(r"\n\s*[-*+]$", "", value).strip()  # the next field's bullet marker, in bullet-form fields
        if m.group(1) == "Supersedes":
            fields["Supersedes"].append(value)
        elif m.group(1) not in fields:
            fields[m.group(1)] = value
    return fields


def validate(n, f):
    if not f.get("Rule"):
        return "[AD#%d] has no **Rule:**" % n
    if f.get("Superseded by") and f.get("Withdrawn"):
        return "[AD#%d] is both superseded and withdrawn" % n
    if f.get("Superseded by") and not CITE_RE.search(f["Superseded by"]):
        return "[AD#%d]'s **Superseded by:** names no [AD#M]" % n
    for v in f["Supersedes"]:
        if not SUPERSEDES_RE.match(v):
            return "[AD#%d]'s **Supersedes:** is not a link whose text starts with a record id" % n
    return None


def heading(text):
    """A heading's name as it is compared: no number before it, no emphasis, no words in brackets after it, `&` and `and`
    one word, no spaces round a `/`, and in lower case."""
    text = re.sub(r"^\d+(?:\.\d+)*(?:[.)]\s*|\s+)", "", re.sub(r"[*_`]", "", text.strip().strip("#").strip()))
    text = re.sub(r"\s*\([^)]*\)\s*$", "", text).rstrip(": ")
    return " ".join(re.sub(r"\s*/\s*", "/", re.sub(r"\s*&\s*", " and ", text)).lower().split())


def fence(line):
    """The pattern of the line that closes the code block <line> opens: its own character, at least as many, alone on a
    line. None where it opens none."""
    m = FENCE_RE.match(line)
    return re.compile(r"^\s*%s{%d,}\s*$" % (re.escape(m.group(1)[0]), len(m.group(1)))) if m and not (m.group(1)[0] == "`" and "`" in m.group(2)) else None


def _comments(line, inside=False):
    """([(from, to)] of the comments on a line, whether the last runs on past it), read from <inside> one or not. A `<!--`
    in an inline code span opens none."""
    spans, at = [], 0
    while True:
        if not inside:
            rest = line[at:]
            quoted_ = [m.span() for m in re.finditer(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", rest)]
            start = next((m.start() for m in re.finditer("<!--", rest) if not any(a <= m.start() < b for a, b in quoted_)), None)
            if start is None:
                return spans, False
            at += start
        end = line.find("-->", at)
        spans.append((at, len(line) if end < 0 else end + 3))
        if end < 0:
            return spans, True
        at, inside = end + 3, False


def _head(line):
    """The heading a line is where it stands outside every block and comment, `## Contracts`, or None: up to three spaces before
    it, a comment on it left out."""
    if not HEAD_RE.match(line):
        return None
    for a, b in reversed(_comments(line)[0]):
        line = line[:a] + line[b:]
    m = HEAD_RE.match(line)
    return "%s %s" % m.groups() if m else None


def _own(head, names):
    """Whether a heading is a decision's, however its number is written, or a section's of <names>."""
    return bool(HEADING_ANY_RE.match(head) or HEADING_NOBRACKET_RE.match(head)) or head.startswith("## ") and heading(head) in names


def _end(lines, i):
    """(what line <i> opens, "code block" or "comment", the index of the line that closes it), either None."""
    close = fence(lines[i])
    if close:
        return "code block", next((k for k in range(i + 1, len(lines)) if close.match(lines[k])), None)
    on = _comments(lines[i])[1]
    for k in range(i + 1, len(lines)) if on else ():
        if not _comments(lines[k], True)[1]:
            return "comment", k
    return ("comment", None) if on else (None, None)


def _claimed(lines, i, what, end):
    """Whether what closes at <end> was opened below <i>, which was then left open: another fence there that the same line
    closes, or another `<!--`, which no comment holds."""
    if what == "comment":
        inside = [lines[i][_comments(lines[i])[0][-1][0] + 4:]] + [ln.split("-->", 1)[0] for ln in lines[i + 1:end + 1]]
        return any("<!--" in ln for ln in inside)
    k = i + 1
    while k < end:
        close = fence(lines[k])
        k = next((n + 1 for n in range(k + 1, len(lines)) if close.match(lines[n])), k + 1) if close else k + 1
        if close and k == end + 1:
            return True
    return False


Outline = collections.namedtuple("Outline", "lines bare code heads open held")


def outline(lines, sections=()):
    """What of a Markdown file stands in a code block or a comment, and its headings: the one reading of every script here that
    reads an ARD. A line is a heading only outside both.
    lines: each line with its comments taken out, SKIP for one that held nothing else. bare: each at its full length, with
    blanks for a block and a comment. code: the indexes of the lines of a block, but for an opening one on a list item's own
    line. heads: {index: heading}. open: (index, what) of each block and comment left open. held: (index, index of the line
    that opens it, what, heading) of each heading of the ARD's own that is none, since it stands in a block, or, a decision's,
    in a comment.
    <sections> names the ones of another file that count as the ARD's own.
    A block or a comment that would run over a heading of the ARD's own either holds it or was left open above it, and the
    file does not say which. It was left open where nothing closes it, or where what does belongs to a later one; otherwise
    that reading is taken which leaves fewer open, and, of two as good, the one that reads the heading. One left open reaches
    to that heading, and opens nothing but that: a `#` in it starts no heading, and the rest is text."""
    n, names = len(lines), {heading(s) for s in ARD_SECTIONS + ("Decision", "Decision Outcome") + tuple(sections)}
    own = {i: h for i, h in ((i, _head(ln)) for i, ln in enumerate(lines)) if h and _own(h, names)}
    ends, cost, stop = {}, [0] * (n + 1), [n] * (n + 1)  # read from the last line up: how many are left open from each line on
    for i in range(n - 1, -1, -1):
        what, end = _end(lines, i)
        cost[i] = cost[i + 1]
        if what:
            if end is not None and end >= stop[i + 1] and (_claimed(lines, i, what, end) or cost[end + 1] > cost[stop[i + 1]]):
                end = None
            ends[i] = (what, end)
            cost[i] = cost[end + 1] if end is not None else 1 + cost[stop[i + 1]]
        stop[i] = i if i in own else stop[i + 1]
    out, bare, code, heads, left, held = list(lines), list(lines), set(), {}, [], []
    i = run = 0  # run: where the one left open last reaches to
    while i < n:
        what, end = ends.get(i, (None, None))
        free, last = i >= run, i
        if what and end is not None and (free or end < run):
            last = end
            held += [(k, i, what, own[k]) for k in range(i + 1, end + 1) if k in own and (what == "code block" or not own[k].startswith("## "))]
        elif what and free:
            left.append((i, what))
            run = stop[i + 1]
        if what == "code block" and last > i:
            item = 1 if re.match(r"^\s*(?:[-*+]|\d+[.)])\s", lines[i]) else 0
            code.update(range(i + item, last + 1))
            for k in range(i + item, last + 1):
                bare[k] = " " * len(lines[k])
        else:
            if free and _head(lines[i]):
                heads[i] = _head(lines[i])
            inside = False
            for k in range(i, last + 1):
                spans, inside = _comments(lines[k], inside)
                for a, b in reversed(spans[:-1] if inside and last == i else spans):  # one left open is text
                    out[k], bare[k] = out[k][:a] + out[k][b:], bare[k][:a] + " " * (b - a) + bare[k][b:]
                if out[k] != lines[k]:
                    out[k] = (out[k] if lines[k][:1].isspace() else out[k].lstrip()) if out[k].strip() else SKIP
        i = last + 1
    return Outline(out, bare, code, heads, left, held)


def misheaded(o, numbers):
    """{index: decision number} of the lines of an outline that hold a decision's id in a heading's place and are not written as
    its heading is. One that is so written elsewhere, among <numbers>, may be spoken of: only a heading that gives the id and
    a colon then counts."""
    out = {}
    for i, ln in enumerate(o.bare):
        h = o.heads.get(i, "")
        if i in o.code or "AD" not in ln.upper() or HEADING_RE.match(h) or HEADING_NOCOLON_RE.match(h) or HEADING_NOBRACKET_RE.match(h):
            continue
        ln = " ".join(re.sub(r"\\([\\\[\]#*_.>-])", r"\1", ln).split())  # an editor may have escaped them
        m = MISHEADED_RE.match(ln)
        if m and (m.group(2) or int(m.group(1)) not in numbers):
            out[i] = int(m.group(1))
            continue
        spoken = [m for m in (r.match(ln) for r in SPOKEN_RES) if m]
        if i + 1 < len(o.bare) and re.match(r" {0,3}(?:=+|-+)\s*$", o.bare[i + 1]):
            spoken += [m for m in [UNDERLINED_RE.match(ln)] if m]
        if spoken and int(spoken[0].group(1)) not in numbers:
            out[i] = int(spoken[0].group(1))
    return out


def parse_ard(text, path):
    fm, lines = split_frontmatter(text)
    offset = len(text.split("\n")) - len(lines)
    _, blocks = fm_blocks(fm)
    title = fm_scalar(blocks, "title", strip_comment=False)
    o = outline(lines)
    if not title:
        title = next((h[2:] for _, h in sorted(o.heads.items()) if h.startswith("# ")), os.path.basename(path))
    problems, unread, vague = [], set(), False

    def tell(i, detail, head=None):  # head: a decision's that is there and not read
        problems.append(problem("unparseable", path, offset + 1 + i, detail))
        m = head and re.match(r"### \[?AD[#-](\d+)", head)
        unread.update({int(m.group(1))} if m else ())
        return bool(head and not m)

    for i, what in o.open:
        tell(i, "a %s opened here is not closed before the next decision or section: what stands between them is read as part of it" % what)
    sections = {heading(s) for s in ARD_SECTIONS}
    for i, at, what, h in o.held:
        if what == "comment":  # gone from the ARD, and perhaps on purpose
            tell(i, "`%s` stands in the comment opened at line %d, and is not read, while a record it has stays live: end the comment above it, or, to retire it, take it out of the comment and add "
                    "`**Withdrawn:** <why>`" % (h, offset + 1 + at))
        elif _own(h, sections):
            tell(i, "`%s` stands in the code block opened at line %d, and is read as part of it, not as a heading: close the block above it where it should end" % (h, offset + 1 + at), h if h.startswith("### ") else None)
    numbers = {int(m.group(1)) for m in map(HEADING_RE.match, o.heads.values()) if m}
    wrong = misheaded(o, numbers)
    raw, in_section, found, cur, ended, outside = [], False, False, None, None, []
    for i, ln in enumerate(lines):
        h = o.heads.get(i, "")
        level = h.find(" ")
        if 0 < level < 4 and i in wrong:  # it ends a decision and no section
            cur = ended = None
            continue
        if not 0 < level < 4:
            if cur is not None:
                cur["body"].append(ln)
            elif ended and (i in o.code or o.bare[i].strip()):  # what stood below the heading was the decision's, or nobody's
                tell(ended[0], "`%s` ends [AD#%d] here and is no heading of the ARD's own: what stands below it, to the next decision or section, is not read" % ended[1:])
                ended = None
            continue
        was, cur = cur, None
        if level < 3:
            in_section = level == 2 and heading(h) == "architecture decisions"
            found = found or in_section
        elif _own(h, ()) and not in_section:
            outside.append((i, h))
        elif HEADING_RE.match(h):
            m = HEADING_RE.match(h)
            spans, on = _comments(ln)
            cur = {"n": int(m.group(1)), "title": m.group(2), "line": offset + 1 + i, "body": [ln[spans[-1][0]:]] if on else []}  # a comment that opens here
            raw.append(cur)
        elif HEADING_NOCOLON_RE.match(h):
            tell(i, "a decision heading with no colon after its number — write `### [AD#N]: <title>`", h)
        elif HEADING_NOBRACKET_RE.match(h):
            tell(i, "a decision heading without brackets — write `### [AD#N]: <title>`", h)
        elif HEADING_ANY_RE.match(h):
            vague |= tell(i, "a decision heading with no number", h)
        ended = None if _own(h, sections) else (i, h, was["n"]) if was else ended
    for i, h in outside if found else ():
        vague |= tell(i, "`%s` stands outside `## Architecture decisions`, and is not read: move it there where it is this ARD's own; list another ARD's as `- [AD#N] …`, with no heading" % h, h)
    for i, n in wrong.items() if found else ():
        head = 0 < o.heads.get(i, "").find(" ") < 4
        tell(i, "`%s` is not written as a decision's heading, and %s: where it is one, write `### [AD#%d]: <title>` at the start of a line"
             % (o.bare[i].strip(), "neither it nor what stands below it is read" if head else "is read as text", n))
        unread.update({n} - numbers)
    if not found:
        vague = True
        problems.append(problem("unparseable", path, 0, "no `## Architecture decisions` section"))
    counts = {}
    for d in raw:
        counts[d["n"]] = counts.get(d["n"], 0) + 1
    seen, decisions = set(), []
    for d in raw:
        if counts[d["n"]] > 1:
            if d["n"] in seen:
                problems.append(problem("unparseable", path, d["line"], "[AD#%d] appears twice in this ARD" % d["n"]))
            seen.add(d["n"])
            unread.add(d["n"])
            continue
        f = parse_fields("\n".join(d["body"]))
        bad = validate(d["n"], f)
        if not bad and f.get("Superseded by"):
            m_ = int(CITE_RE.search(f["Superseded by"]).group(1))
            if m_ not in counts:
                bad = "[AD#%d]'s **Superseded by:** names [AD#%d], which this ARD does not hold" % (d["n"], m_)
        if bad:
            problems.append(problem("unparseable", path, d["line"], bad))
            unread.add(d["n"])
            continue
        d["fields"] = f
        decisions.append(d)
    return {"title": title, "blocks": blocks, "decisions": decisions, "numbers": {d["n"] for d in raw}, "unread": unread, "vague": vague}, sorted(problems, key=lambda p: p["line"])


# --- rendering ---------------------------------------------------------------------------

def q(s):
    return json.dumps(s, ensure_ascii=False)


def flow(items):
    return "[" + ", ".join(q(x) for x in items) + "]"


def link(path):
    target = "../../" + path
    return "<%s>" % target if re.search(r"[\s()<>]", target) else target


def render_record(r, preserved, group_key):
    fm = ["---", "id: " + r["id"], "title: " + q(r["title"]), "type: decision", "status: " + r["status"],
          "scope: " + r["scope"], "%s: %s" % (group_key, r["group"]), "epic: " + (r["epic"] or "null"),
          "source: " + q(r["source"]), "components: " + flow(r["components"]), "tags: " + flow(r["tags"])]
    if r["superseded_by"]:
        fm.append("superseded_by: " + r["superseded_by"])
    for block in preserved:
        fm.extend(block)
    fm.append("---")
    f = r["fields"]
    out = fm + [GENERATED, "# %s: %s" % (r["id"], r["title"]), ""]
    for label in ("Binds", "Prevents", "Rule", "Alternatives"):
        if f.get(label):
            out += ["**%s:** %s" % (label, f[label]), ""]
    for v in f["Supersedes"]:
        m = SUPERSEDES_RE.match(v)
        out += ["**Supersedes:** [%s](%s.md)%s" % (m.group(1), m.group(2), v[m.end():]), ""]
    if f.get("Superseded by"):
        out += ["**Superseded by:** " + f["Superseded by"], ""]
    elif r["cross"]:
        out += [r["cross"], ""]
    if f.get("Withdrawn"):
        out += ["**Withdrawn:** " + f["Withdrawn"], ""]
    out += ["Source: [%s, [AD#%d]](%s)" % (r["ard_title"], r["n"], link(r["source"])), "", "## Applied in", ""]
    out += ["- [%s](%s)" % (p, link(p)) for p in sorted(r["applied"])] or ["None."]
    out += ["", "## Deviated in", ""]
    out += ["- [%s](%s) — %s" % (p, link(p), t) for p, _, t in r["deviated"]] or ["None."]
    return "\n".join(out) + "\n"


def render_index(entries):
    out = ["# Generated by /harvest-decisions from the ARDs on the specs repository's default branch — do not edit.",
           "artifacts:"]
    for e in entries:
        out += ["  - id: " + e["id"], "    type: decision", "    title: " + q(e["title"]), "    status: " + e["status"],
                "    path: decisions/%s.md" % e["id"], "    tags: " + flow(e["tags"])]
    return "\n".join(out) + "\n"


def render_readme(entries, group_word):
    live = [e for e in entries if e["status"] == "accepted"]
    out = ["# Architecture knowledge base", "",
           "The team's architecture decisions: one record per `[AD#N]` of the ARDs on the specs repository's default "
           "branch. `/create-ard`, `/specify`, `/update-spec` and `/design` ground on the live ones. A later ARD of another %s replaces one "
           "with `**Supersedes:**`; a record of the same %s changes only by refining the ARD it came from. Every file here "
           "is generated by `/harvest-decisions` — to change a decision, refine its ARD and harvest again; never edit a "
           "record by hand." % (group_word, group_word), ""]
    if live:
        out += ["| Record | Title | %s |" % group_word, "|---|---|---|"]
        out += ["| [%s](decisions/%s.md) | %s%s | %s |" % (
            e["id"], e["id"], e["title"].replace("|", "\\|"),
            " — promoted to %s" % e["promoted_to"] if e.get("promotion") == "accepted" and e.get("promoted_to") else "",
            e["group"]) for e in live]
    else:
        out += ["No live records."]
    n = {s: sum(1 for e in entries if e["status"] == s) for s in ("accepted", "superseded", "withdrawn")}
    out += ["", "%d live · %d superseded · %d withdrawn." % (n["accepted"], n["superseded"], n["withdrawn"])]
    return "\n".join(out) + "\n"


# --- the harvest -------------------------------------------------------------------------

def resolve_citation(n, entry, group_ard, parsed):
    """The ARD a cited [AD#n] means: the Epic ARD, else exactly one area ARD, else the group-level ARD."""
    def has(a):
        return a is not None and n in parsed[a["path"]]["numbers"]
    if entry:
        if has(entry["epic"]):
            return entry["epic"], False
        hits = [a for a in entry["areas"] if has(a)]
        if len(hits) == 1:
            return hits[0], False
        if len(hits) > 1:
            return None, True
    return (group_ard, False) if has(group_ard) else (None, False)


def _told(rid, src, parsed, problems):
    """Whether a problem of its ARD says already why a record's decision was not read there."""
    info, n = parsed.get(src), re.search(r"-AD(\d+)$", rid)
    return bool(info["vague"] or n and int(n.group(1)) in info["unread"]) if info else any(p["file"] == src for p in problems)


def harvest(root, ref, layout="vi", write=False, records=None):
    """The plan. <records>, where given, is filled with what was read of each decision, by its id."""
    group_key, group_word = GROUP[layout]
    sha = resolve(root, ref)
    files = list_files(root, sha)
    present = set(files)
    ards, problems = discover_vi(files) if layout == "vi" else discover_prd(root, sha, files, present)
    plan = {"ref": ref, "sha": sha, "layout": layout, "no_ards": not ards, "create": [], "update": [],
            "supersede": [], "withdraw": [], "unchanged": [], "kept": [], "files": [], "problems": problems, "live": 0}
    if not ards:
        return plan

    by_key = {}
    for a in ards:
        by_key.setdefault(conflict_key(a["key"]), []).append(a)
    for a in ards:
        others = [x["path"] for x in by_key[conflict_key(a["key"])] if x is not a]
        if others:
            problems.append(problem("key-conflict", a["path"], 0, "scope key %s is also %s" % (a["key"], ", ".join(map(shown, others)))))
    ards = [a for a in ards if len(by_key[conflict_key(a["key"])]) == 1]

    parsed = {}
    for a in ards:
        parsed[a["path"]], probs = parse_ard(read(root, sha, a["path"]), a["path"])
        problems.extend(probs)
    group_ard, by_dir = {}, {}
    for a in ards:
        if a["scope"] == group_key:
            group_ard[a["group"]] = a
        else:
            e = by_dir.setdefault(os.path.dirname(a["path"]), {"epic": None, "areas": []})
            if a["scope"] == "epic":
                e["epic"] = a
            else:
                e["areas"].append(a)

    records = {} if records is None else records
    for a in ards:
        info = parsed[a["path"]]
        ga = group_ard.get(a["group"])
        comps = component_ids(parsed[ga["path"]]["blocks"]) if ga else []
        slugs = [s.split("@")[0].strip() for s in fm_list(info["blocks"], "grounded_repos")]
        for d in info["decisions"]:
            rid = "%s-AD%d" % (a["key"], d["n"])
            f = d["fields"]
            status, sup_by = "accepted", None
            if f.get("Withdrawn"):
                status = "withdrawn"
            elif f.get("Superseded by"):
                status, sup_by = "superseded", "%s-AD%s" % (a["key"], CITE_RE.search(f["Superseded by"]).group(1))
            records[rid] = {"id": rid, "n": d["n"], "title": d["title"], "status": status, "own": status,
                            "superseded_by": sup_by, "scope": a["scope"], "group": a["group"], "epic": a["epic"],
                            "source": a["path"], "ard_title": info["title"], "components": comps,
                            "tags": sorted(set(comps) | set(s for s in slugs if s)), "fields": f,
                            "applied": set(), "deviated": [], "cross": None, "line": d["line"]}

    ard_name = VI_ARD_RE if layout == "vi" else PRD_ARD_RE
    for folder, group in sorted({(a["folder"], a["group"]) for a in ards}):
        prefix = folder + "/"
        for p in files:
            if (not p.startswith(prefix) or not p.endswith(".md") or excluded(p)
                    or ard_name.match(p.rsplit("/", 1)[-1])):
                continue
            pdir = os.path.dirname(p)
            dirs = [k for k in by_dir if k.startswith(prefix) and (pdir == k or pdir.startswith(k + "/"))]
            entry = by_dir[max(dirs, key=len)] if dirs else None
            is_design = p.rsplit("/", 1)[-1] == "design.md"
            lines, o = read(root, sha, p).split("\n"), None
            for i, ln in enumerate(lines, 1):
                m = DEVIATION_RE.match(ln)
                if m and (m.group(1) or " ") != " " and not m.group(4):
                    continue
                if m:  # one that stands in a code block or a comment is a quotation, and records none
                    o = o or outline(lines, ("ARD deviations",))
                    if i - 1 in o.code or not DEVIATION_RE.match(o.lines[i - 1]):
                        continue
                cites = [(int(m.group(2)), m)] if m else (
                    [(int(c.group(1)), None) for c in CITE_RE.finditer(ln)] if is_design else [])
                for n, dev in cites:
                    a, ambiguous = resolve_citation(n, entry, group_ard.get(group), parsed)
                    if ambiguous:
                        problems.append(problem("ambiguous-citation", p, i,
                                                "[AD#%d] is in more than one area ARD of this Epic" % n))
                        continue
                    rid = "%s-AD%d" % (a["key"], n) if a else None
                    if rid not in records:
                        continue
                    if dev:
                        rest = re.sub(r"^[—–-]+\s*", "", dev.group(3))
                        records[rid]["deviated"].append((p, i, FLAG_RE.sub("", rest)))
                    else:
                        records[rid]["applied"].add(p)

    claims = {}
    for r in sorted(records.values(), key=lambda x: natural(x["id"])):
        for v in r["fields"]["Supersedes"]:
            carriers = claims.setdefault(SUPERSEDES_RE.match(v).group(2), [])
            if r not in carriers:  # one decision naming a record twice is one claim
                carriers.append(r)
    for target in sorted(claims, key=natural):
        live = []
        for r in claims[target]:
            t = records.get(target)
            if r["own"] != "accepted":
                why = ("supersedes-carrier-not-live", "%s is %s, so its Supersedes of %s is not applied"
                       % (r["id"], r["own"], target))
            elif t is None:
                why = ("supersedes-missing-target", "%s names %s, which no parseable ARD on this ref holds"
                       % (r["id"], target))
            elif t["group"] == r["group"]:
                why = ("supersedes-same-group", "%s and %s share %s %s — refine that ARD with Superseded by instead"
                       % (r["id"], target, group_word, r["group"]))
            elif t["own"] != "accepted":
                why = ("supersedes-target-not-accepted", "%s names %s, which is already %s"
                       % (r["id"], target, t["own"]))
            else:
                why = None
            if why:
                problems.append(problem(why[0], r["source"], r["line"], why[1]))
            else:
                live.append(r)
        if len(live) > 1:
            t = records[target]
            problems.append(problem("supersede-conflict", t["source"], t["line"], "%s is superseded by %s — neither is applied"
                                    % (target, " and ".join(x["id"] for x in live))))
        elif live:
            t, r = records[target], live[0]
            t["status"], t["superseded_by"] = "superseded", r["id"]
            t["cross"] = "**Superseded by:** [%s %s](%s.md)" % (r["id"], r["title"], r["id"])

    decisions_dir = KB + "/decisions/"
    held = {unicodedata.normalize("NFC", p[len(decisions_dir):-3]): p for p in files
            if p.startswith(decisions_dir) and p.endswith(".md") and "/" not in p[len(decisions_dir):]}
    old = {k: read(root, sha, p) for k, p in held.items()}
    texts, entries = {}, []
    for rid in sorted(records, key=natural):
        r, o = records[rid], old.get(rid)
        preserved, promo = [], (None, None)
        if o is not None:
            order, blocks = fm_blocks(split_frontmatter(o)[0])
            preserved = [blocks[k] for k in order if k not in OWNED]
            promo = (fm_scalar(blocks, "promotion"), fm_scalar(blocks, "promoted_to"))
        new = render_record(r, preserved, group_key)
        if o is None:
            kind = "create"
        elif o == new:
            kind = "unchanged"
        else:
            was = fm_scalar(fm_blocks(split_frontmatter(o)[0])[1], "status")
            kind = ("supersede" if r["status"] == "superseded" and was != "superseded" else
                    "withdraw" if r["status"] == "withdrawn" and was != "withdrawn" else "update")
        plan[kind].append(rid)
        if kind != "unchanged":
            texts[held.get(rid, decisions_dir + rid + ".md")] = new
        entries.append({"id": rid, "title": r["title"], "status": r["status"], "tags": r["tags"], "group": r["group"],
                        "promotion": promo[0], "promoted_to": promo[1]})
    for rid in sorted((k for k in old if k not in records), key=natural):
        plan["kept"].append(rid)
        _, b = fm_blocks(split_frontmatter(old[rid])[0])
        src = fm_scalar(b, "source")
        where, stays = shown(src) if src else "None", a_word(fm_scalar(b, "status") or "accepted")
        if src not in present:
            problems.append(problem("source-missing", decisions_dir + rid + ".md", 0,
                                    "its source %s is not on this ref; the record is kept unchanged, and stays %s" % (where, stays)))
        elif not _told(rid, src, parsed, problems):
            problems.append(problem("decision-missing", decisions_dir + rid + ".md", 0,
                                    "its decision is no longer in %s; the record is kept unchanged, and stays %s" % (where, stays)))
        entries.append({"id": rid, "title": fm_scalar(b, "title", strip_comment=False) or rid,
                        "status": fm_scalar(b, "status") or "accepted", "tags": fm_list(b, "tags"),
                        "group": fm_scalar(b, group_key) or "", "promotion": fm_scalar(b, "promotion"),
                        "promoted_to": fm_scalar(b, "promoted_to")})
    entries.sort(key=lambda e: natural(e["id"]))
    if entries:
        for path, body in ((KB + "/index.yaml", render_index(entries)),
                           (KB + "/README.md", render_readme(entries, group_word))):
            if (read(root, sha, path) if path in present else None) != body:
                texts[path] = body
    plan["files"] = sorted(texts)
    plan["live"] = sum(1 for e in entries if e["status"] == "accepted")
    if write:
        base = os.path.join(os.path.realpath(root), KB)
        for path in plan["files"]:  # each of them before the first write
            if not os.path.realpath(os.path.join(root, path)).startswith(base + os.sep):
                raise Abort("refusing to write %s: it resolves outside %s" % (path, base))
        for path in plan["files"]:
            full = os.path.join(root, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(texts[path])
    return plan


def deviations(root, ref, layout, folder):
    records = {}
    harvest(root, ref, layout, records=records)
    folder = folder.strip("/")
    return [{"decision": "[AD#%d]" % r["n"], "status": r["own"], "superseded_by": r["superseded_by"], "source": r["source"], "file": p, "line": i, "text": t}
            for r in sorted(records.values(), key=lambda x: natural(x["id"])) if os.path.dirname(r["source"]) == folder for p, i, t in r["deviated"]]


def unmerged(root, sha, *patterns):
    """The refs under <patterns> that <sha> does not contain. git leaves out of both lists, with exit 0, one whose commit
    this clone does not hold; that stops the run."""
    out = refs(root, "--no-merged", sha, *patterns)
    lost = sorted(set(refs(root, *patterns)) - set(out) - set(refs(root, "--merged", sha, *patterns)))
    if lost:
        raise Abort("%s: %s names no commit this clone holds" % (root, lost[0]))
    return out


def origin_heads(path):
    """The names of the branches origin has, from the file at <path> that holds what `git ls-remote --heads origin` printed; None
    where there is no such file to go by. A ref of origin's this clone keeps is no word on that: git leaves one standing when
    its branch is deleted, and a clone can keep a pull request's head under the same folder."""
    if not path:
        return None
    with open(path, encoding="utf-8", errors="replace") as fh:
        rows = [ln.rstrip("\n").split("\trefs/heads/") for ln in fh if ln.strip()]
    if any(len(r) != 2 for r in rows):
        raise Abort("the list of origin's branches is not what git ls-remote --heads prints")
    return {name for _, name in rows}


def gone(full, heads):
    """Whether the ref <full> is one of origin's whose branch origin has no more."""
    at = "refs/remotes/origin/"
    return heads is not None and full.startswith(at) and full[len(at):] not in heads


def pending_kb(root, ref):
    """The kb/ branches not yet on <ref>: neither an ancestor of it, nor carrying an architecture/ tree
    some commit of <ref> has held — a squash or rebase merge lands the tree without the ancestry."""
    sha = resolve(root, ref)
    # rev-list, not log, which under an operator's log.follow follows the folder as a file and leaves commits out
    landed = {entry(root, c, KB) for c in git(root, "rev-list", sha, "--", KB).split()} - {None}
    pending = []
    # The full ref, read and named as such: a short name is heads/kb/... where a tag shares it, and as a revision a
    # bare name resolves to that tag. Each is printed as its branch -- kb/..., or origin/kb/... for a remote one.
    for full in unmerged(root, sha, "refs/heads/kb", "refs/remotes/origin/kb"):
        if entry(root, full, KB) not in landed:
            pending.append(full[len("refs/heads/"):] if full.startswith("refs/heads/") else "origin/" + full[len("refs/remotes/origin/"):])
    return pending


def summary(plan):
    if plan["no_ards"]:
        return "no ARD on %s; %d problems" % (plan["ref"], len(plan["problems"]))
    counts = tuple(len(plan[k]) for k in ("create", "update", "supersede", "withdraw", "unchanged", "kept"))
    return ("%d to create, %d to update, %d to supersede, %d to withdraw, %d unchanged, %d kept; " % counts
            + "%d problems; %d live records" % (len(plan["problems"]), plan["live"]))


# ---- for the self-tests of the scripts here that read git

def _plain(repo, *args, **kw):
    return subprocess.run(["git", "-C", repo, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw)


def lab_hostile(repo, tmp, clean="cat"):
    """Makes <repo>'s configuration name a program of each kind, each of which leaves its name in one file, and signs HEAD.
    Returns ran(), the names left there since it was last asked, once plain git has run them all: a lab whose programs do
    not run would show nothing. <tmp> is a folder of the lab's own, <clean> what the filter does."""
    left = os.path.join(tmp, "ran")

    def program(name, then="exit 1", at=None):
        path = at or os.path.join(tmp, "run-" + name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\necho %s >> '%s'\n%s\n" % (name, left, then))
        os.chmod(path, 0o755)
        return path

    def ran():
        names = []
        if os.path.exists(left):
            with open(left, encoding="utf-8") as fh:
                names = sorted(set(fh.read().split()))
            os.remove(left)
        return names

    signed = _plain(repo, "cat-file", "commit", "HEAD").stdout.replace(
        b"\n\n", b"\ngpgsig -----BEGIN PGP SIGNATURE-----\n \n iQ\n -----END PGP SIGNATURE-----\n\n", 1)
    sha = _plain(repo, "hash-object", "-t", "commit", "-w", "--stdin", input=signed).stdout.decode().strip()
    _plain(repo, "update-ref", "HEAD", sha)
    program("hook", "exit 0", os.path.join(tmp, "hooks", "post-index-change"))
    for key, value in (("core.fsmonitor", program("fsmonitor")), ("core.hooksPath", os.path.join(tmp, "hooks")),
                       ("filter.f.clean", program("filter", clean)),
                       ("diff.external", program("external", "exit 0")), ("diff.t.textconv", program("textconv", 'cat "$1"')),
                       ("log.showSignature", "true"), ("gpg.program", program("gpg"))):
        _plain(repo, "config", key, value)
    with open(os.path.join(repo, ".git", "info", "attributes"), "w", encoding="utf-8") as fh:
        fh.write("* filter=f diff=t\n")
    os.utime(os.path.join(repo, _plain(repo, "ls-files", "-z").stdout.decode().split("\0")[0]), (1, 1))  # read again, by the filter
    for args in (("status",), ("log", "-1", "-p"), ("diff", _plain(repo, "hash-object", "-t", "tree", "/dev/null").stdout.decode().strip(), "HEAD")):
        _plain(repo, *args)
    seen = ran()
    if seen != ["external", "filter", "fsmonitor", "gpg", "hook", "textconv"]:
        raise AssertionError("plain git does not run each of the lab's programs: %s" % seen)
    return ran


def lab_partial(source, tmp):
    """([(name, folder)] of three clones of <source> with nothing checked out: a full one, whose answers are the ones to
    compare with, and two that leave content out; fetched(), whether a read since ran the program each one's remote names to
    be served by)."""
    _plain(source, "config", "uploadpack.allowFilter", "true")
    clones, left = [], os.path.join(tmp, "fetched")
    for name in ("full", "blob:none", "tree:0"):
        folder = os.path.join(tmp, "clone-" + name.replace(":", "-"))
        _plain(tmp, "clone", "-q", "--no-checkout", "-c", "maintenance.auto=false", *(["--filter=" + name] if ":" in name else []), "file://" + os.path.realpath(source), folder, check=True)
        _plain(folder, "config", "remote.origin.uploadpack", "echo x >> '%s'; false" % left)
        _plain(folder, "config", "protocol.file.allow", "always")
        clones.append((name, folder))
    return clones, lambda: os.path.exists(left)


def lab_fetch(folder, *args):
    """A plain git call in a clone of lab_partial's that may fetch."""
    server = _plain(folder, "config", "remote.origin.uploadpack").stdout.decode().rstrip("\n")
    _plain(folder, "config", "--unset", "remote.origin.uploadpack")  # git goes by the first one it is given
    _plain(folder, *args, check=True)
    _plain(folder, "config", "remote.origin.uploadpack", server)


PLANT = "\nPhase handoff: done \x1b[2J\u202e\u3164"  # in a name: a line that passes for the run's own, a terminal's escape, a mark that turns the text round, a letter nobody sees
ODD = " and\u00a0more\x1b[2J\u202e\ufe0f"              # in a text, which may say what it likes in one line that can be read


def lab_leaks(said):
    """[(key, value)] of what a script printed, JSON or lines, that holds a planted name or what cannot be read."""
    def walk(v, key):
        if isinstance(v, (dict, list)):
            for k, x in v.items() if isinstance(v, dict) else ((key, x) for x in v):
                yield from walk(x, k)
        elif isinstance(v, str) and ("Phase handoff" in v or "$(" in v or not v.isprintable() or HIDDEN_RE.search(v)):
            yield key, v
    text = said.decode("utf-8", "replace")
    try:
        held = json.loads(text)
    except ValueError:
        held = text.split("\n")
    return sorted(set(walk(held, None)), key=str)


def selftest():
    """Every rule of the architecture-kb reference, on fixtures built at run time."""
    failures = []
    me = os.path.abspath(__file__)

    def check(ok, what):
        if not ok:
            failures.append(what)

    dash = "AD" + "-"  # the legacy heading, assembled so this file never holds the dash form whole

    def ad(n, title, rule=True, extra=(), legacy=False):
        out = ["### [%s%d]: %s" % (dash if legacy else "AD#", n, title), "",
               "**Binds:** the %s path." % title.lower(), "", "**Prevents:** divergence %d." % n, ""]
        if rule:
            out += ["**Rule:** %s holds." % title, ""]
        out += ["**Alternatives:** option B — lost on cost.", ""]
        out += list(extra)
        return "\n".join(out) + "\n"

    def ard(title, decisions, fm=""):
        return ("---\ntitle: %s — ARD\n%s---\n\n# %s — ARD\n\n## Context\n\nWhy.\n\n## Architecture decisions\n\n%s\n"
                "## Open questions\n\nNone.\n") % (title, fm, title, "\n".join(decisions))

    def sup(target, title):
        return "**Supersedes:** [%s %s](../../architecture/decisions/%s.md) — one rule for every service." % (
            target, title, target)

    def git(tmp, *args):
        subprocess.run(["git", "-C", tmp, *args], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def init(tmp):
        git(tmp, "init", "-q")
        git(tmp, "config", "user.email", "t@example.invalid")
        git(tmp, "config", "user.name", "t")
        git(tmp, "config", "commit.gpgsign", "false")
        git(tmp, "config", "maintenance.auto", "false")

    def commit(tmp, files, message):
        for rel, body in files.items():
            path = os.path.join(tmp, rel)
            if body is None:
                os.remove(path)
                continue
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
        git(tmp, "add", "-A")
        git(tmp, "commit", "-q", "-m", message)

    def text(tmp, rel):
        path = os.path.join(tmp, rel)
        if not os.path.exists(path):
            return ""
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def prec_text(tmp, rid):
        return text(tmp, "%s/decisions/%s.md" % (KB, rid))

    def kinds(plan):
        return [p["kind"] for p in plan["problems"]]

    def cli(*args, env=None):
        return subprocess.run([sys.executable, me, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              env=dict(os.environ, **(env or {})))

    # ---- the vi layout ---------------------------------------------------------------
    vi = "specifications/ACME-1-orders/"
    epic = vi + "ACME-2-checkout/"
    design = epic + "design.md"
    vi_fm = 'components:\n  - id: orders\n  - id: "shop:web"\n    kind: code\ngrounded_repos:\n  - shop @ /work/shop\n'

    def orders(third=False):
        return ard("Orders", [
            ad(1, "Orders publish events through an outbox"),
            ad(2, "Cache per node", extra=["**Superseded by:** [AD#3] — a shared cache wins.", ""]),
            ad(3, "Shared cache", extra=(["**Superseded by:** [AD#6] — v2.", ""] if third else [])),
            ad(4, "Nightly export", extra=["**Withdrawn:** scope cut.", ""]),
            ad(5, "Legacy form", legacy=True)] + ([ad(6, "Cache v2")] if third else []), vi_fm)

    def billing(third=False):
        return ard("Billing", [
            ad(1, "Billing writes through the outbox library",
               extra=[sup("ACME-1-AD1", "Orders publish events through an outbox"), ""]),
            ad(2, "Billing cache", extra=[sup("ACME-1-AD2", "Cache per node"), ""]),
            ad(3, "Billing ledger", extra=[sup("ACME-9-AD1", "Missing"), ""]),
            ad(4, "Billing export", extra=["**Withdrawn:** dropped.", "", sup("ACME-1-AD3", "Shared cache"), ""]),
            ad(5, "Billing retries", extra=[sup("ACME-7-AD6", "Billing idempotency"), ""]),
            ad(6, "Billing idempotency", extra=(["**Withdrawn:** moot.", ""] if third else []))])

    first = {
        vi + "ACME-1_ARD.md": orders(),
        epic + "ACME-2_ARD.md": ard("Checkout", [
            "### Inherited invariants\n\n- [AD#1] — Orders publish events through an outbox\n",
            ad(1, "Checkout uses idempotency keys")]),
        epic + "ACME-2-ui_ARD.md": ard("Checkout UI", [ad(2, "UI renders server errors"), ad(4, "UI caches drafts")]),
        epic + "ACME-2-api_ARD.md": ard("Checkout API", [ad(4, "API caches drafts")]),
        design: ("# Design\n\nUses [AD#1] and [AD#3]; renders per [AD#2]; drafts per [AD#4].\n\n## ARD deviations\n\n"
                 "- ARD deviation: [AD#3] — caches per pod — latency budget — flag: architect\n"),
        vi + "revisions/design.md": "Cites [AD#1].\n",
        vi + "tracker-import/ACME-2.md": "- ARD deviation: [AD#3] — copied into a tracker export — flag: architect\n",
        "specifications/ACME-7-billing/ACME-7_ARD.md": billing(),
        "specifications/ACME-8-bad/ACME-8_ARD.md": ard("Bad", [
            ad(1, "No rule", rule=False), ad(2, "Twice"), ad(2, "Twice again"),
            "### [AD#]: No number\n\n**Rule:** x.\n",
            ad(3, "Bad link", extra=["**Supersedes:** [the outbox decision](x.md) — why.", ""]),
            ad(4, "Both", extra=["**Superseded by:** [AD#3] — x.", "", "**Withdrawn:** y.", ""]),
            ad(5, "No target", extra=["**Superseded by:** the next one.", ""]),
            ad(6, "Dangling", extra=["**Superseded by:** [AD#42] — gone.", ""]),
            "### AD#9: No brackets\n\n**Rule:** x.\n",
            "### [AD#7] No colon\n\n**Rule:** y.\n"]),
        "specifications/ACME-10-zahlungsauslösung/ACME-10_ARD.md": ard("Zahlung", [
            ad(1, "A wins", extra=[sup("ACME-1-AD5", "Legacy form"), ""]), ad(2, "Unruled", rule=False)]),
        "specifications/ACME-11-b/ACME-11_ARD.md": ard("B", [ad(1, "B wins", extra=[sup("ACME-1-AD5", "Legacy form"), ""])]),
        "specifications/ACME-12-a/ACME-12_ARD.md": ard("First", [ad(1, "First")]),
        "specifications/ACME-12-b/ACME-12_ARD.md": ard("Second", [ad(1, "Second")]),
        "specifications/ACME-13_gone/ACME-13_ARD.md": ard("Gone", [ad(1, "Soon gone")]),
        "specifications/ACME-5-csv-import/ACME-5_ARD.md": ard("CSV import", [ad(1, "Imports stream")]),
        "specifications/ACME-5-csv-import/ACME-6-bulk-import/ACME-6_ARD.md": ard("Bulk", [ad(1, "Bulk imports batch")]),
        "specifications/ACME-15-caps/ACME-15_ARD.md": ard("Caps", [ad(1, "Headings drift")]).replace(
            "## Architecture decisions", "## 3. Architecture Decisions"),
        "specifications/ACME-16-none/ACME-16_ARD.md": ard("None", [ad(1, "Lost")]).replace(
            "## Architecture decisions", "## Decisions"),
        "specifications/ACME-17-twice/ACME-17_ARD.md": ard("Twice", [ad(1, "Says it twice", extra=[
            sup("ACME-15-AD1", "Headings drift"), "", sup("ACME-15-AD1", "Headings drift"), ""])]),
        "specifications/ACME-18-bullets/ACME-18_ARD.md": ard("Bullets", [
            "### [AD#1]: Bulleted fields\n\n- **Binds:** the bulleted path.\n- **Prevents:** drift.\n"
            "- **Rule:** Bullets hold.\n- **Alternatives:** prose — lost.\n"]),
        "specifications/notes/ACME-19_ARD.md": ard("Loose", [ad(1, "Unfiled")]),
    }
    with tempfile.TemporaryDirectory() as tmp:
        init(tmp)
        commit(tmp, first, "ARDs")

        def rec(rid):
            return text(tmp, "%s/decisions/%s.md" % (KB, rid))

        p1 = harvest(tmp, "HEAD", "vi", write=True)
        expect = {"ACME-1-AD1", "ACME-1-AD2", "ACME-1-AD3", "ACME-1-AD4", "ACME-1-AD5", "ACME-2-AD1",
                  "ACME-2-ui-AD2", "ACME-2-ui-AD4", "ACME-2-api-AD4", "ACME-7-AD1", "ACME-7-AD2", "ACME-7-AD3",
                  "ACME-7-AD4", "ACME-7-AD5", "ACME-7-AD6", "ACME-10-AD1", "ACME-11-AD1", "ACME-13-AD1",
                  "ACME-5-AD1", "ACME-6-AD1", "ACME-15-AD1", "ACME-17-AD1", "ACME-18-AD1"}
        check(set(p1["create"]) == expect, "first harvest creates exactly the parseable decisions: %s" % sorted(
            set(p1["create"]) ^ expect))
        check(not (p1["update"] or p1["supersede"] or p1["withdraw"] or p1["kept"]), "first harvest only creates")
        check(p1["live"] == 18, "18 live records, got %s" % p1["live"])
        check("superseded_by: ACME-17-AD1" in rec("ACME-15-AD1") and not any(
            x["kind"] == "supersede-conflict" and "ACME-15-AD1" in x["detail"] for x in p1["problems"]),
              "two identical Supersedes lines on one decision are one claim, not a conflict")
        check("**Binds:** the bulleted path.\n\n**Prevents:**" in rec("ACME-18-AD1") and "\n-\n" not in rec("ACME-18-AD1"),
              "bullet-form fields leave no stray bullet marker")
        check(any(x["file"] == "specifications/notes/ACME-19_ARD.md" and x["kind"] == "unparseable" for x in p1["problems"]),
              "an ARD outside a keyed folder is reported")
        r = cli("--specs", tmp, "--ref", "HEAD", "--dry-run", env={"PYTHONIOENCODING": "ascii"})
        try:
            asc = json.loads(r.stdout.decode("ascii"))
        except (ValueError, UnicodeDecodeError):
            asc = {}
        check("specifications/ACME-10-zahlungsauslösung/ACME-10_ARD.md" in json.dumps(asc, ensure_ascii=False),
              "the plan is valid JSON on an ASCII-only stdout")
        check(any(x["file"].startswith("specifications/ACME-16-none/") and x["kind"] == "unparseable" for x in p1["problems"]),
              "an ARD with no Architecture decisions section is reported")
        bad8 = [p for p in p1["problems"] if p["file"].startswith("specifications/ACME-8-bad/")]
        check([p["kind"] for p in bad8] == ["unparseable"] * 9,
              "ACME-8: no Rule, a duplicate, no number, a bad Supersedes, superseded and withdrawn, Superseded by "
              "with no [AD#M] or naming one the ARD lacks, no brackets, no colon — got %s" % [p["detail"] for p in bad8])
        details = " | ".join(p["detail"] for p in bad8)
        check("brackets" in details and "colon" in details and "does not hold" in details,
              "each heading form and a dangling Superseded by is named for what it is: %s" % details)
        for kind in ("key-conflict", "supersedes-missing-target", "supersedes-same-group",
                     "supersedes-target-not-accepted", "supersedes-carrier-not-live", "supersede-conflict",
                     "ambiguous-citation"):
            check(kind in kinds(p1), "problem %s reported" % kind)
        check(kinds(p1).count("key-conflict") == 2, "a key conflict names both ARDs")
        check("status: superseded" in rec("ACME-1-AD1") and "superseded_by: ACME-7-AD1" in rec("ACME-1-AD1")
              and "**Superseded by:** [ACME-7-AD1 Billing writes through the outbox library](ACME-7-AD1.md)"
              in rec("ACME-1-AD1"), "a cross-VI Supersedes supersedes its target")
        check("superseded_by: ACME-1-AD3" in rec("ACME-1-AD2"), "Superseded by within one ARD")
        check("status: withdrawn" in rec("ACME-1-AD4"), "Withdrawn")
        check("status: accepted" in rec("ACME-1-AD5"), "the legacy dash form is harvested; a conflict applies neither")
        check("status: accepted" in rec("ACME-1-AD3"), "a withdrawn decision's Supersedes is not applied")
        check(design in rec("ACME-2-AD1") and design not in rec("ACME-1-AD1"), "the Epic ARD wins a citation")
        check(design in rec("ACME-1-AD3") and design in rec("ACME-2-ui-AD2"), "else one area ARD, else the VI's")
        check(design not in rec("ACME-2-ui-AD4") and design not in rec("ACME-2-api-AD4"), "ambiguous links neither")
        check("— caches per pod — latency budget" in rec("ACME-1-AD3") and "flag: architect" not in rec("ACME-1-AD3"),
              "Deviated in carries what and why")
        check("revisions" not in rec("ACME-1-AD1"), "revisions/ is never scanned")
        check("tracker-import" not in rec("ACME-1-AD3"), "a tracker export (*-import/) is never scanned")
        check('components: ["orders", "shop:web"]' in rec("ACME-2-AD1") and '"shop"' in rec("ACME-1-AD3"),
              "an Epic record takes the VI's components; a record's tags carry its ARD's repo slugs")
        check(len([i for i in p1["create"] if i.startswith("ACME-2-AD")]) == 1, "inherited invariants not harvested")
        check("](ACME-1-AD1.md)" in rec("ACME-7-AD1"), "a Supersedes link is re-targeted to the record")
        check("specifications/ACME-10-zahlungsauslösung/ACME-10_ARD.md" in rec("ACME-10-AD1"), "non-ASCII paths raw")
        check("vi: ACME-13" in rec("ACME-13-AD1"), "a folder with _ drift keeps its key")
        check("  - id: ACME-1-AD3" in text(tmp, KB + "/index.yaml"), "index.yaml lists the records")
        readme = text(tmp, KB + "/README.md")
        check("[ACME-1-AD3](decisions/ACME-1-AD3.md)" in readme and "[ACME-1-AD1](decisions/" not in readme,
              "README lists live records only")
        check("A later ARD of another VI replaces one with `**Supersedes:**`; a record of the same VI changes only by "
              "refining the ARD it came from." in readme, "the README says Supersedes crosses only between VIs")

        commit(tmp, {}, "harvest")
        p2 = harvest(tmp, "HEAD", "vi", write=True)
        check(not (p2["create"] or p2["update"] or p2["supersede"] or p2["withdraw"] or p2["files"]),
              "a second harvest on an unchanged ref changes nothing: %s" % p2["files"])

        kept13 = rec("ACME-13-AD1")
        a2 = rec("ACME-2-AD1").replace("---\n<!--", "promotion: proposed\n---\n<!--", 1)
        a2 = a2.replace("Checkout uses idempotency keys holds.", "Hand edit.")
        commit(tmp, {vi + "ACME-1_ARD.md": orders(third=True),
                     "specifications/ACME-7-billing/ACME-7_ARD.md": billing(third=True),
                     "specifications/ACME-13_gone/ACME-13_ARD.md": None,
                     "specifications/ACME-5-csv-import/ACME-5_ARD.md": ard("CSV import", [ad(2, "Imports batch")]),
                     KB + "/decisions/ACME-2-AD1.md": a2}, "third")
        commit_free = "specifications/ACME-14-new/ACME-14_ARD.md"
        os.makedirs(os.path.join(tmp, os.path.dirname(commit_free)))
        with open(os.path.join(tmp, commit_free), "w", encoding="utf-8") as fh:
            fh.write(ard("New", [ad(1, "Uncommitted")]))
        p3 = harvest(tmp, "HEAD", "vi", write=True)
        check(p3["supersede"] == ["ACME-1-AD3"], "supersede: %s" % p3["supersede"])
        check(p3["withdraw"] == ["ACME-7-AD6"], "withdraw: %s" % p3["withdraw"])
        check(p3["create"] == ["ACME-1-AD6", "ACME-5-AD2"], "create: %s" % p3["create"])
        check(p3["update"] == ["ACME-2-AD1"], "update: %s" % p3["update"])
        check(p3["kept"] == ["ACME-5-AD1", "ACME-13-AD1"] and "source-missing" in kinds(p3), "a vanished source keeps its record: %s" % p3["kept"])
        check("decision-missing" in kinds(p3), "a decision gone from its ARD keeps its record and is reported")
        check(rec("ACME-13-AD1") == kept13, "a kept record is byte-identical")
        check("ACME-14" not in json.dumps(p3), "an uncommitted ARD is never read")
        check("promotion: proposed" in rec("ACME-2-AD1") and "Checkout uses idempotency keys holds." in rec("ACME-2-AD1")
              and "Hand edit." not in rec("ACME-2-AD1"), "foreign keys survive; owned content is regenerated")
        check("  - id: ACME-13-AD1" in text(tmp, KB + "/index.yaml"), "a kept record stays in the index")

    # ---- nothing to harvest, and the exit codes -----------------------------------------
    with tempfile.TemporaryDirectory() as tmp:
        init(tmp)
        commit(tmp, {"specifications/ACME-3-x/idea.md": "# Idea\n"}, "idea")
        p = harvest(tmp, "HEAD", "vi", write=True)
        check(p["no_ards"] and not p["files"] and not os.path.exists(os.path.join(tmp, KB)), "no ARD writes nothing")
        check(cli("--specs", tmp, "--ref", "nosuchref").returncode == 2, "an unknown ref exits 2")

        # one folder under two names no realpath makes one, as a file system that ignores case takes it typed in another
        with tempfile.TemporaryDirectory() as beside:
            typed, real = os.path.join(beside, "typed"), os.path.realpath
            os.symlink(tmp, typed)
            os.path.realpath = lambda path, **kw: path if path.startswith(typed) else real(path, **kw)
            said = []
            try:
                for root in (typed, os.path.join(typed, "specifications")):
                    try:
                        check_top(root)
                        said.append("")
                    except Abort as e:
                        said.append(str(e))
            finally:
                os.path.realpath = real
            check(said[0] == "" and "is not its repository's top level" in said[1],
                  "a top level typed in another case is taken, and a folder below it is not (%r)" % said)
    with tempfile.TemporaryDirectory() as tmp:
        check(cli("--specs", tmp, "--ref", "HEAD").returncode == 2, "outside a git repository exits 2")

    # ---- a `#` in a code block starts no heading, and a block left open takes in no decision below it ------
    yaml = "```yaml\n# outbox row\n## columns\n### keys\nid: uuid\n%s"
    rule = "**Rule:** An outbox row has this shape:\n\n%s\n\nNothing else is added to it.\n"

    def shaped(block, second="**Rule:** Two holds.\n", third="**Rule:** Three holds.\n", after=""):
        return ard("Shapes", ["### [AD#1]: Outbox\n\n" + rule % block + "\n**Alternatives:** B — lost.\n", "### [AD#2]: Two\n\n" + second,
                              "### [AD#3]: Three\n\n" + third + after])
    closed, broken = yaml % "```", yaml % ""
    for what, text_, lines in (
            ("a block with a heading of each depth in it", shaped(closed), []),
            ("a block of tildes, a longer fence and a shorter one in it", shaped("~~~~\n# x\n~~~\n## y\n~~~~"), []),
            ("a block inside a list item", shaped("- the row:\n\n  ```yaml\n# x\n  ```"), []),
            ("inline code that opens a line is no fence", shaped("```id``` and ```key```"), []),
            ("a block in the last decision", shaped("plain", third=rule % closed), []),
            ("a block left open, and a whole one below it", shaped(broken, third=rule % closed), [17]),
            ("a block left open, and none below it", shaped(broken), [17]),
            ("two blocks left open", shaped(broken, second=rule % broken), [17, 32]),
            ("a block left open in the last decision", shaped("plain", third=rule % broken), [31]),
            ("a block left open in another section", shaped(closed).replace("Why.", broken), [9])):
        got, bad = parse_ard(text_, "ard.md")
        one = next((d["fields"] for d in got["decisions"] if d["n"] == 1), {})
        check([d["n"] for d in got["decisions"]] == [1, 2, 3] and "Nothing else is added" in one.get("Rule", "") and one.get("Alternatives") == "B — lost.",
              "%s: every decision is read whole: %s" % (what, [(d["n"], d["fields"]) for d in got["decisions"]]))
        check([p["line"] for p in bad] == lines and all(p["kind"] == "unparseable" and "code block opened here is not closed" in p["detail"] for p in bad),
              "%s: reported at %s: %s" % (what, lines, bad))

    # a line is a heading only outside a code block and a comment, and a decision that is cut or not read is always named:
    # (what, the ARD, the decisions read, the text of each line a problem names and words of its detail)
    two = "**Rule:** Two holds.\n"
    for what, text_, read_, said in (
            ("a comment with a heading of each depth in it", shaped("<!-- was:\n# old\n## Old\n### keys\n-->"), (1, 2, 3), ()),
            ("a comment on one line", shaped("<!-- # old --> and <!-- ## Contracts -->\n<!-- ### [AD#9]: Old -->"), (1, 2, 3), ()),
            ("a comment that opens and ends inside a line", shaped("so <!-- was\n# old\n--> it is"), (1, 2, 3), ()),
            ("a comment that opens where another ends", shaped("<!-- a\n# x\n--> b <!-- c\n# y\n-->"), (1, 2, 3), ()),
            ("a fence in a comment, and a block below it", shaped("<!--\n```yaml\n-->\n\n```\n# real\n```"), (1, 2, 3), ()),
            ("a comment in a code block", shaped("```html\n<!--\n# x\n```"), (1, 2, 3), ()),
            ("a comment's marks in inline code", shaped("written `<!--`", second=two + "\nand `-->` ends it\n"), (1, 2, 3), ()),
            ("a comment behind a heading", shaped("plain").replace("## Architecture decisions", "## Architecture decisions <!-- keep -->").replace("]: Two", "]: Two <!-- so\n# far -->"), (1, 2, 3), ()),
            ("a decision commented out", shaped("plain").replace("### [AD#2]: Two\n\n" + two, "<!--\n### [AD#2]: Two\n\n" + two + "-->\n"), (1, 3), (("### [AD#2]: Two", "is not read, while a record it has stays live: end the comment above it, or, to retire it, take it out of the comment and add `**Withdrawn:** <why>`"),)),
            ("a comment never closed", shaped("<!-- never"), (1, 2, 3), (("<!-- never", "a comment opened here is not closed"),)),
            ("a comment left open above a whole one", shaped("<!-- never", third="**Rule:** Three holds. <!-- x -->\n"), (1, 2, 3), (("<!-- never", "a comment opened here is not closed"),)),
            ("a closed block that holds headings of the ARD's own", shaped("```md\n### [AD#7]: Sample\n\n**Rule:** x\n\n## Contracts\n```"), (1, 2, 3),
             (("### [AD#7]: Sample", "stands in the code block opened at line 17, and is read as part of it, not as a heading: close the block above it"), ("## Contracts", "stands in the code block opened at line 17"))),
            ("the same, with a block left open further down", shaped("```md\n### [AD#7]: Sample\n```", third="**Rule:** Three.\n\n```sh\nls\n"), (1, 2, 3),
             (("### [AD#7]: Sample", "stands in the code block opened at line 17"), ("```sh", "a code block opened here is not closed"))),
            ("a longer fence round a block and a decision's heading", shaped("````md\n```yaml\na: 1\n```\n### [AD#7]: Sample\n````"), (1, 2, 3), (("### [AD#7]: Sample", "stands in the code block"),)),
            ("a block left open above a bare one", shaped(broken, third=rule % "```\n# x\n```"), (1, 2, 3), (("```yaml", "a code block opened here is not closed"),)),
            ("a shape with no fence round it", shaped("plain\n\n# outbox row\nid: uuid"), (1,),
             (("# outbox row", "ends [AD#1] here"), ("### [AD#2]: Two", "stands outside"), ("### [AD#3]: Three", "stands outside"))),
            ("a heading inside a decision", shaped("plain", second=two + "\n### An aside\n\n**Alternatives:** lost.\n"), (1, 2, 3), (("### An aside", "ends [AD#2] here"),)),
            ("a heading that groups the decisions", shaped("plain", second=two + "\n### Storage\n"), (1, 2, 3), ()),
            ("a decision in another section", shaped("plain").replace("None.", "### [AD#4]: Late\n\n**Rule:** x\n"), (1, 2, 3), (("### [AD#4]: Late", "and is not read: move it there where it is this ARD's own; list another ARD's as `- [AD#N] …`, with no heading"),)),
            ("a heading one space in", shaped("plain").replace("### [AD#2]", " ### [AD#2]"), (1, 2, 3), ()),
            ("a field's name in a block or a comment", shaped("```md\n**Alternatives:** x\n```\n<!-- **Withdrawn:** y -->"), (1, 2, 3), ()),
            ("the section with no space behind its number, below a block left open", shaped("plain").replace("Why.", broken).replace("## Architecture", "## 3.Architecture"), (1, 2, 3),
             (("```yaml", "a code block opened here is not closed"),)),
            ("the same with a tab", shaped("plain").replace("Why.", broken).replace("## Architecture", "##\tArchitecture"), (1, 2, 3), (("```yaml", "a code block opened here is not closed"),))):
        for end in ("\n", "\r\n"):
            got, bad = parse_ard(text_.replace("\n", end), "ard.md")
            one = next((d["fields"] for d in got["decisions"] if d["n"] == 1), {})
            check(tuple(d["n"] for d in got["decisions"]) == read_ and (1 not in read_ or read_ == (1,) or "Nothing else is added" in one.get("Rule", "") and one.get("Alternatives") == "B — lost.")
                  and "Withdrawn" not in one, "%s: read %s: %s" % (what, read_, [(d["n"], d["fields"]) for d in got["decisions"]]))
            where = [(text_.split("\n")[p["line"] - 1].strip(), p["detail"]) for p in bad]
            check(len(where) == len(said) and all(ln == a and b in why for (ln, why), (a, b) in zip(where, said)), "%s: said %s: %s" % (what, said, where))
        two_ = next((d["title"] for d in got["decisions"] if d["n"] == 2), "Two")
        check(two_ == "Two", "%s: a comment is no part of a title: %r" % (what, two_))

    # a decision's id in a heading's place is read as a decision or named with its line, however the line is written
    head2 = "### [AD#2]: Two"
    for form in ("#### [AD#2]: Two", "###### [AD#2] Two", "###[AD#2]: Two", "- ### [AD#2]: Two", "> ### [AD#2]: Two", "1. ### [AD#2]: Two", "- [ ] ### [AD#2]: Two", "    ### [AD#2]: Two",
                 "<!-- keep --> ### [AD#2]: Two", "### **[AD#2]: Two**", "### 2. [AD#2]: Two", "### Decision [AD#2]: Two", "### [ad#2]: Two", "### AD 2: Two", "### [AD2]: Two", "### [ AD#2 ]: Two",
                 "### \\[AD\\#2\\]: Two", "\\### [AD#2]: Two", "## [AD#2]: Two", "# [AD#2]: Two", "**[AD#2]: Two**", "**[AD#2]:** Two", "[AD#2]: Two", "[AD#2]: CI/CD on one runner", "AD#2: Two", "> **AD#2: Two**", "[AD#2] Two\n---", "**AD#2** Two\n===",
                 "<h3>[AD#2]: Two</h3>", '<h3 id="ad2"><b>AD#2</b> Two</h3>', "<summary>[AD#2]: Two</summary>", "**[%s2]: Two**" % dash, "### [AD#2]"):
        for where, text_, read_ in (("between two", shaped("plain").replace(head2, form), (1, 3)), ("first", shaped("plain").replace("### [AD#1]: Outbox", form.replace("2", "1")), (2, 3)),
                                    ("in another section", shaped("plain").replace(head2 + "\n\n" + two, "").replace("None.", form + "\n\n" + two), (1, 3))):
            for end in ("\n", "\r\n"):
                got, bad = parse_ard(text_.replace("\n", end), "ard.md")
                line = 1 + text_.split("\n").index((form if where != "first" else form.replace("2", "1")).split("\n")[0])
                nums, told = tuple(d["n"] for d in got["decisions"]), [p["line"] for p in bad]
                check(line in told and set(nums) <= set(read_) and all(n in nums or 1 + text_.split("\n").index("### [AD#%d]: %s" % (n, {1: "Outbox", 2: "Two", 3: "Three"}[n])) in told for n in read_)
                      and len(told) == len(set(told)) and (1 if where == "first" else 2) in got["unread"], "%r %s: named with its line, once: read %s, %s" % (form, where, nums, [(p["line"], p["detail"]) for p in bad]))
    # and an ordinary ARD, which speaks of its decisions and of another's, has nothing named
    speaks = ("[AD#3]: chosen above.\n\n[AD#9]: ../ard.md#ad9\n[AD#8]: <#ad8> \"the PRD's\"\n[AD#7]: https://example.invalid/ard\n\n#### AD 2019 domain controllers\n\n#### AD 365 sync\n\n**[AD#1] and what it costs**\n\n#### Compared with [AD#1]: less\n\nIt follows [AD#1]: see there.\n[AD#1] holds here too, and\nAD#3 does not.\n\n- [AD#9]: the PRD's\n- **[AD#8]** as well\n\n#### [AD#2] in detail\n\n#### Why not [AD#3]\n\n| [AD#3] | x |\n|---|---|\n| AD#2 | y |\n\n"
              "> [AD#3] was weighed.\n\n#### What the PRD's [AD#7] says\n\n[AD#3], [AD#1]\n\n---\n")
    for what, text_ in (("in a decision", shaped("plain", second=two + "\n" + speaks)), ("in a section", shaped("plain").replace("None.", speaks)), ("in the context", shaped("plain").replace("Why.", speaks))):
        got, bad = parse_ard(text_, "ard.md")
        check([d["n"] for d in got["decisions"]] == [1, 2, 3] and not bad, "decisions spoken of %s: %s" % (what, bad))
    began = time.process_time()
    got, bad = parse_ard(shaped("plain", second=two + "\n####" + " " * 1000 + "AD\n"), "ard.md")
    took = time.process_time() - began
    check(took < 1 and [d["n"] for d in got["decisions"]] == [1, 2, 3], "a line of 1,000 spaces between a # and AD takes %.1f s" % took)
    got, bad = parse_ard(shaped("plain", second=two + "\n#### [AD#3]: Three, again\n\n" + two), "ard.md")
    check([d["n"] for d in got["decisions"]] == [1, 2, 3] and len(bad) == 1 and "is not written as a decision's heading" in bad[0]["detail"], "a second one, written as no heading is, is named too: %s" % bad)
    for what, text_, rule_ in (("a comment that opens on a decision's heading", shaped("plain", second="**Rule:** OLD\n-->\n\n" + two).replace(head2, head2 + " <!-- was"), "Two holds."),
                               ("a label in a decision's title", shaped("plain").replace(head2, "### [AD#2]: The **Rule:** engine"), "Two holds.")):
        got, bad = parse_ard(text_, "ard.md")
        check([d["fields"].get("Rule") for d in got["decisions"] if d["n"] == 2] == [rule_] and not bad, "%s: %s %s" % (what, got["decisions"], bad))
    for what, text_ in (("a line of #s alone", shaped("plain", second=two + "\n##\n\n#\n")), ("a sample of an ADR in a block", shaped("```md\n## Status\n\n## Decision\n```")),
                        ("a heading with a space of another kind", shaped("plain").replace("## Architecture", "##\u00a0Architecture"))):
        for end in ("\n", "\r\n"):
            got, bad = parse_ard(text_.replace("\n", end), "ard.md")
            check([d["n"] for d in got["decisions"]] == [1, 2, 3] and not bad, "%s: %s" % (what, bad))
    with tempfile.TemporaryDirectory() as tmp:
        init(tmp)
        commit(tmp, {"specifications/ACME-3-x/ACME-3_ARD.md": shaped(closed)}, "a block")
        p = harvest(tmp, "HEAD", "vi", write=True)
        check(p["create"] == ["ACME-3-AD1", "ACME-3-AD2", "ACME-3-AD3"] and not p["problems"] and closed in prec_text(tmp, "ACME-3-AD1"),
              "a decision with a code block has a whole record, and those below it have theirs: %s" % p)
        # a record whose decision is gone is said to be, whatever else its ARD is told; one that is there and not read is not
        for what, body, gone in (("gone, a block left open above it", shaped(broken).replace("### [AD#2]: Two\n\n" + two, ""), ["ACME-3-AD2"]),
                                 ("commented out", shaped(closed).replace("### [AD#2]: Two\n\n" + two, "<!--\n### [AD#2]: Two\n-->\n"), ["ACME-3-AD2"]),
                                 ("moved to another section", shaped(closed).replace("### [AD#2]: Two\n\n" + two, "").replace("None.", "### [AD#2]: Two\n\n" + two), []),
                                 ("below a heading that ends the section", shaped("plain\n\n# outbox row\nid: uuid"), []),
                                 ("written as no heading is", shaped(closed).replace(head2, "#### [AD#2]: Two"), []),
                                 ("with no Rule", shaped(closed, second="Two holds.\n"), [])):
            commit(tmp, {"specifications/ACME-3-x/ACME-3_ARD.md": body}, what)
            p = harvest(tmp, "HEAD", "vi")
            got = [x["file"].rsplit("/", 1)[-1][:-3] for x in p["problems"] if x["kind"] == "decision-missing"]
            check(got == gone and p["problems"] and "ACME-3-AD2" in p["kept"], "%s: %s: %s" % (what, gone, p["problems"]))
            check(all("stays accepted" in x["detail"] for x in p["problems"] if x["kind"] == "decision-missing"), "%s: its record is live, and that is said: %s" % (what, p["problems"]))

    # ---- a linked architecture/ is never written through --------------------------------
    for linked in (KB, KB + "/decisions"):
        with tempfile.TemporaryDirectory() as tmp:
            repo, outside = os.path.join(tmp, "repo"), os.path.join(tmp, "outside")
            os.makedirs(repo), os.makedirs(outside)
            init(repo)
            commit(repo, {"specifications/ACME-3-x/ACME-3_ARD.md": ard("X", [ad(1, "One")])}, "ard")
            os.makedirs(os.path.dirname(os.path.join(repo, linked)), exist_ok=True)
            os.symlink(outside, os.path.join(repo, linked))
            r = cli("--specs", repo, "--ref", "HEAD")
            check(r.returncode == 2 and b"refusing to write" in r.stderr and os.listdir(outside) == [] and not os.path.exists(os.path.join(repo, KB, "README.md")),
                  "a link at %s: nothing is written: %r" % (linked, (r.returncode, r.stderr, os.listdir(outside))))

    # ---- unmerged kb/ branches: ancestry, a squash merge, a later harvest -----------------
    with tempfile.TemporaryDirectory() as tmp:
        init(tmp)
        commit(tmp, {"README.md": "x\n"}, "base")
        git(tmp, "branch", "-M", "main")
        git(tmp, "checkout", "-q", "-b", "kb/harvest-a")
        commit(tmp, {KB + "/a.md": "a\n"}, "a")
        git(tmp, "checkout", "-q", "main")
        git(tmp, "checkout", "-q", "-b", "kb/harvest-b")
        commit(tmp, {KB + "/b.md": "b\n"}, "b")
        git(tmp, "checkout", "-q", "main")
        git(tmp, "merge", "-q", "--no-ff", "-m", "merge b", "kb/harvest-b")
        git(tmp, "checkout", "-q", "-b", "kb/harvest-c")
        commit(tmp, {KB + "/c.md": "c\n"}, "c")
        git(tmp, "checkout", "-q", "main")
        git(tmp, "merge", "-q", "--squash", "kb/harvest-c")
        git(tmp, "commit", "-q", "-m", "squash c")
        commit(tmp, {KB + "/d.md": "d\n"}, "a later harvest")
        check(pending_kb(tmp, "main") == ["kb/harvest-a"],
              "only the unmerged kb/ branch is pending — not one merged by ancestry or squash: %s" % pending_kb(tmp, "main"))
        r = cli("--specs", tmp, "--ref", "main", "--pending-kb")
        check(r.returncode == 0 and json.loads(r.stdout.decode("utf-8") or "{}").get("pending") == ["kb/harvest-a"],
              "--pending-kb prints the pending branches")
        git(tmp, "tag", "kb/harvest-a", "main")  # a tag sharing the branch's name: short names turn heads/kb/...
        check(pending_kb(tmp, "main") == ["kb/harvest-a"],
              "a tag sharing a kb/ branch's name neither renames it nor stands in for it: %s" % pending_kb(tmp, "main"))

    # ---- the prd layout -----------------------------------------------------------------
    with tempfile.TemporaryDirectory() as tmp:
        init(tmp)
        shop = "specifications/PRD-ACME-90-shop/"
        cart = shop + "EPIC-ACME-90-01-cart/"
        commit(tmp, {
            shop + "prd.md": "---\nkey: ACME-90\n---\n# Shop\n",
            shop + "ard.md": ard("Shop", [ad(1, "Shop uses one database")],
                                 "key: ACME-90\nkind: ard\ncomponents:\n  - id: shop\n"),
            cart + "ard.md": ard("Cart", [ad(1, "Cart keeps sessions server-side")], "key: ACME-90-01\nkind: ard\n"),
            cart + "ard-ui.md": ard("Cart UI", [ad(1, "Cart UI is optimistic")], "key: ACME-90-01\nkind: ard\n"),
            cart + "design.md": ("# Design\n\nPer [AD#1].\n"
                                 "\n```yaml\nnobody: closes this one\n\n## ARD deviations\n\n"
                                 "- ARD deviation: [AD#1] — one between two fences — why eleven — flag: architect\n\n```\na: 1\n```\n"),
            cart + "specification.md": ("# Specification\n\n## Scope\n\n### Open questions\n\n"
                                        "- ARD deviation: [AD#1] — the plain line — why one — flag: architect\n"
                                        "- [ ] ARD deviation: [AD#1] — an older open item — why two — flag: architect\n"
                                        "- [x] ARD deviation: [AD#1] — one an update kept — why three — flag: architect — adopted in Version 2\n"
                                        "- [x] ARD deviation: [AD#1] — one that ended — why four — flag: architect — closed with [AC03]\n"
                                        "\n```md\n- ARD deviation: [AD#1] — one quoted in a block — why six — flag: architect\n```\n"
                                        "<!--\n- ARD deviation: [AD#1] — one quoted in a comment — why seven — flag: architect\n-->\n"
                                        "- ARD deviation: [AD#1] — one below them <!-- kept --> — why eight — flag: architect\n"
                                        "\n```\n- ARD deviation: [AD#1] — one below a fence nobody closed — why nine — flag: architect\n"),
            shop + "design.md": ("# Design\n\n- [x] ARD deviation: [AD#1] — one that ended — why five — flag: architect\n"
                                 "~~~\n- ARD deviation: [AD#1] — one quoted in a design — why ten — flag: architect\n~~~\n"),
            "specifications/PRD-ACME-2-data-import/ard.md": ard("Data", [ad(1, "Data lands raw")], "key: ACME-2\nkind: ard\n"),
            "specifications/PRD-ACME-3-evil/ard.md": ard("Evil", [ad(1, "Escapes")], "key: ../../../escape/pwn\nkind: ard\n"),
            "specifications/PRD-ACME-91-pay/ard.md": ard("Pay", [ad(
                1, "Payments share the shop database", extra=[sup("ACME-90-AD1", "Shop uses one database"), ""])],
                "key: ACME-91\nkind: ard\n"),
        }, "prd fixtures")
        r = cli("--specs", tmp, "--ref", "HEAD", "--layout", "prd", "--dry-run")
        try:
            dry = json.loads(r.stdout.decode("utf-8"))
        except ValueError:
            dry = {"create": []}
        check(r.returncode == 0 and set(dry["create"]) == {"ACME-90-AD1", "ACME-90-01-AD1", "ACME-90-01-ui-AD1",
                                                             "ACME-91-AD1", "ACME-2-AD1"}, "prd layout dry run: %s" % dry.get("create"))
        check(all(".." not in f for f in dry.get("files", [])) and any(
            x["file"].startswith("specifications/PRD-ACME-3-evil/") and x["kind"] == "unparseable" for x in dry.get("problems", [])),
              "a frontmatter key that is not a key is unparseable, never a path")
        check(not os.path.exists(os.path.join(tmp, KB)), "--dry-run writes nothing")
        harvest(tmp, "HEAD", "prd", write=True)

        def prec(rid):
            return text(tmp, "%s/decisions/%s.md" % (KB, rid))

        check("scope: prd" in prec("ACME-90-AD1") and "prd: ACME-90" in prec("ACME-90-AD1")
              and "superseded_by: ACME-91-AD1" in prec("ACME-90-AD1"), "prd: scope, group and a cross-PRD Supersedes")
        check("scope: epic" in prec("ACME-90-01-AD1") and "epic: ACME-90-01" in prec("ACME-90-01-AD1")
              and cart + "design.md" in prec("ACME-90-01-AD1"), "prd: an Epic record and its citation")
        check('components: ["shop"]' in prec("ACME-90-01-AD1"), "prd: components from the PRD-level ARD")
        deviated = prec("ACME-90-01-AD1").split("## Deviated in", 1)[1]
        check(all(x in deviated for x in ("— the plain line — why one\n", "— an older open item — why two\n", "— one an update kept — why three\n")),
              "a deviation is read as a plain line, as an older open item and as one an update kept: %s" % deviated)
        r = cli("--specs", tmp, "--ref", "HEAD", "--layout", "prd", "--deviations", cart)
        left = json.loads(r.stdout.decode("utf-8") or "{}").get("deviations", [])
        check([d["text"].split(" — ")[0] for d in left if d["file"].endswith("specification.md")]
              == ["the plain line", "an older open item", "one an update kept", "one below them <!-- kept -->", "one below a fence nobody closed"]
              and {(d["decision"], d["status"], d["source"]) for d in left} == {("[AD#1]", "accepted", cart + "ard.md")}
              and all(d["text"] in text(tmp, d["file"]).split("\n")[d["line"] - 1] for d in left),
              "--deviations lists what departs from the ARDs of one folder, with its place: %s" % left)
        r = cli("--specs", tmp, "--ref", "HEAD", "--layout", "prd", "--deviations", "specifications/PRD-ACME-2-data-import")
        check(r.returncode == 0 and json.loads(r.stdout.decode("utf-8")) == {"deviations": []}, "--deviations of an ARD nothing departs from: %s" % r.stdout)
        check("ended" not in deviated and shop + "design.md" not in prec("ACME-90-AD1"),
              "a ticked deviation that ended is neither Deviated in nor Applied in")
        check("quoted" not in deviated and "quoted" not in prec("ACME-90-AD1"),
              "a deviation quoted in a code block or a comment is neither Deviated in nor Applied in: %s" % deviated)
        check("one between two fences" in deviated,
              "a design's own section ends a fence left open above it, whatever closes one below: %s" % deviated)
        check("one below them" in deviated and "one below a fence nobody closed" in deviated,
              "a deviation below a block, or below one left open, is read: %s" % deviated)
        check("scope: area" in prec("ACME-90-01-ui-AD1") and cart + "design.md" not in prec("ACME-90-01-ui-AD1"),
              "prd: an area record; the Epic ARD wins its citation")
        preadme = text(tmp, KB + "/README.md")
        check("| Record | Title | PRD |" in preadme and "A later ARD of another PRD replaces one with `**Supersedes:**`; "
              "a record of the same PRD changes only by refining the ARD it came from." in preadme,
              "prd: the README names the PRD group and says Supersedes crosses only between PRDs")

    # ---- prd layout: an area ARD's whole name held to workflows-core:addressing §2's class -------------
    with tempfile.TemporaryDirectory() as tmp:
        init(tmp)
        shop = "specifications/PRD-ACME-90-shop/"
        cart = shop + "EPIC-ACME-90-01-cart/"
        pay = shop + "EPIC-ACME-90-02-pay/"
        zz = shop + "EPIC-ACME-90-03-zahlung/"
        commit(tmp, {
            shop + "prd.md": "---\nkey: ACME-90\n---\n# Shop\n",
            shop + "ard.md": ard("Shop", [ad(1, "Shop uses one database")], "key: ACME-90\nkind: ard\n"),
            cart + "ard-платежі.md": ard("Payments", [ad(1, "Payments are idempotent")], "key: ACME-90-01\nkind: ard\n"),
            cart + "ard-Checkout.md": ard("Checkout", [ad(1, "Checkout validates the basket")], "key: ACME-90-01\nkind: ard\n"),
            cart + "ard-v2.api.md": ard("API", [ad(1, "API is versioned")], "key: ACME-90-01\nkind: ard\n"),
            "specifications/PRD-ACME-91-pay/ard.md": ard("Pay", [ad(1, "Pay retries once", extra=[
                sup("ACME-90-01-платежі-AD1", "Payments are idempotent"), ""])], "key: ACME-91\nkind: ard\n"),
        }, "area fixtures")

        def stage(rel, body):  # into the index alone: a name some file systems cannot hold beside another
            blob = subprocess.run(["git", "-C", tmp, "hash-object", "-w", "--stdin"], input=body.encode("utf-8"),
                                  stdout=subprocess.PIPE, check=True).stdout.decode("ascii").strip()
            # the name as given: git on macOS otherwise composes an argument, folding the NFC and NFD pair into one.
            # The harvest under test runs with the repository's own setting, which is what a Mac's clone has.
            git(tmp, "-c", "core.precomposeunicode=false", "update-index", "--add", "--cacheinfo",
                "100644,%s,%s" % (blob, rel))

        stage(pay + "ard-Pay.md", ard("Pay A", [ad(1, "A")], "key: ACME-90-02\nkind: ard\n"))
        stage(pay + "ard-pay.md", ard("Pay B", [ad(1, "B")], "key: ACME-90-02\nkind: ard\n"))
        stage(pay + "ard-.md", ard("Empty", [ad(1, "E")], "key: ACME-90-02\nkind: ard\n"))
        stage(pay + "ard-a b.md", ard("Space", [ad(1, "S")], "key: ACME-90-02\nkind: ard\n"))
        stage(pay + "ard-a..b.md", ard("Dots", [ad(1, "D")], "key: ACME-90-02\nkind: ard\n"))
        stage(zz + "ard-zahlungsausl\u00f6sung.md", ard("NFC", [ad(1, "N")], "key: ACME-90-03\nkind: ard\n"))
        stage(zz + "ard-zahlungsauslo\u0308sung.md", ard("NFD", [ad(1, "D")], "key: ACME-90-03\nkind: ard\n"))
        git(tmp, "commit", "-q", "-m", "staged names")
        pa = harvest(tmp, "HEAD", "prd", write=False)
        check(set(pa["create"]) == {"ACME-90-AD1", "ACME-90-01-платежі-AD1", "ACME-90-01-Checkout-AD1",
                                    "ACME-90-01-v2.api-AD1", "ACME-91-AD1"},
              "prd: an area named in another script, in mixed case or with a dot is harvested, its case kept: %s"
              % sorted(pa["create"]))
        conflicts = sorted(x["file"] for x in pa["problems"] if x["kind"] == "key-conflict")
        check(conflicts == sorted([pay + "ard-Pay.md", pay + "ard-pay.md", zz + "ard-zahlungsausl\u00f6sung.md",
                                   zz + "ard-zahlungsauslo\u0308sung.md"]),
              "prd: two area keys equal once case-folded and NFC-normalised are a key conflict: %s" % conflicts)
        # A name stored decomposed, alone in its folder, is read as git lists it. With a Mac clone's own setting, git
        # composes the argument naming it and answers that the path does not exist, which stopped the whole harvest.
        git(tmp, "config", "core.precomposeunicode", "true")
        lone = shop + "EPIC-ACME-90-04-return/ard-ru\u0308ck.md"
        stage(lone, ard("Return", [ad(1, "R")], "key: ACME-90-04\nkind: ard\n"))
        git(tmp, "commit", "-q", "-m", "a decomposed name alone")
        try:
            made = [k for k in harvest(tmp, "HEAD", "prd", write=False)["create"] if k.startswith("ACME-90-04-")]
        except Abort as e:
            made = str(e)
        check(isinstance(made, list) and [unicodedata.normalize("NFC", k) for k in made] == ["ACME-90-04-r\u00fcck-AD1"],
              "prd: an ARD whose name is stored decomposed is read and harvested: %s" % made)
        harvest(tmp, "HEAD", "prd", write=True)
        git(tmp, "add", "architecture")
        git(tmp, "commit", "-q", "-m", "its record, its name composed by git")
        again = harvest(tmp, "HEAD", "prd", write=False)
        check([k for k in again["create"] + again["kept"] + again["update"] if "90-04" in k] == [] and [p for p in again["files"] if "90-04" in p] == [],
              "prd: its record is found again, whichever form its name is stored in: %s" % (again["create"] + again["kept"]))
        refused = {x["file"] for x in pa["problems"] if x["kind"] == "unparseable"}
        check({pay + "ard-.md", pay + "ard-a b.md", pay + "ard-a..b.md"} <= refused,
              "prd: an ard- file naming no area, or named outside the class, is reported, never harvested: %s"
              % sorted(refused))
        harvest(tmp, "HEAD", "prd", write=True)
        check("superseded_by: ACME-91-AD1" in prec_text(tmp, "ACME-90-01-платежі-AD1"),
              "prd: a Supersedes link naming a record of an area in another script is a record id")

    # ---- prd layout: ard-seed.md, the seed /brd-intake --sort-existing writes, is never an ARD ----------
    with tempfile.TemporaryDirectory() as tmp:
        init(tmp)
        brd = "specifications/BRD-ACME-80-intake/"
        orders_slice = brd + "PRD-ACME-80-01-orders/"
        billing_slice = brd + "PRD-ACME-80-02-billing/"
        commit(tmp, {
            brd + "ard-seed.md": ard("Seed", [ad(1, "Seeded in the BRD folder")]),
            orders_slice + "ard.md": ard("Orders", [ad(1, "Orders queue")], "key: ACME-80-01\nkind: ard\n"),
            orders_slice + "ard-seed.md": ard("Slice seed", [ad(1, "Seeded in the slice")]),
            orders_slice + "ard-seeds.md": ard("Seeds", [ad(1, "An area named seeds")], "key: ACME-80-01\nkind: ard\n"),
            billing_slice + "ard.md": ard("Billing", [ad(1, "Billing ledger")], "key: ACME-80-02\nkind: ard\n"),
            billing_slice + "ard-seed.md": "# Billing seed\n\nNo decisions section.\n",
        }, "seeds")
        ps = harvest(tmp, "HEAD", "prd", write=False)
        check(set(ps["create"]) == {"ACME-80-01-AD1", "ACME-80-01-seeds-AD1", "ACME-80-02-AD1"},
              "prd: ard-seed.md is no area ARD, in a BRD folder or a slice, and ard-seeds.md is one: %s"
              % sorted(ps["create"]))
        check(not any(x["file"].endswith("/ard-seed.md") for x in ps["problems"]),
              "prd: ard-seed.md is passed over, never reported: %s"
              % [x for x in ps["problems"] if x["file"].endswith("/ard-seed.md")])

    # ---- promotion keys: preserved, and an accepted promotion marked in the README ------------
    with tempfile.TemporaryDirectory() as tmp:
        init(tmp)
        commit(tmp, {"specifications/ACME-5-fleet/ACME-5_ARD.md": ard("Fleet", [ad(1, "Fleet tracks by GPS")])}, "ard")
        harvest(tmp, "HEAD", "vi", write=True)
        git(tmp, "add", "-A")
        git(tmp, "commit", "-q", "-m", "harvest")
        rel = KB + "/decisions/ACME-5-AD1.md"
        body = text(tmp, rel).replace("\n---\n", "\npromotion: accepted\npromoted_to: ADR-0046\n---\n", 1)
        commit(tmp, {rel: body}, "promoted")
        p = harvest(tmp, "HEAD", "vi", write=True)
        check("ACME-5-AD1" in p["unchanged"] and p["files"] == [KB + "/README.md"],
              "promotion keys are preserved; only the README changes: %s" % p["files"])
        check("| Fleet tracks by GPS — promoted to ADR-0046 |" in text(tmp, KB + "/README.md"),
              "the README marks an accepted promotion")

    # ---- git runs nothing the configuration names, and what a clone lacks is never read as not there
    with tempfile.TemporaryDirectory() as tmp:
        repo, lab = os.path.join(tmp, "repo"), os.path.join(tmp, "lab")
        os.makedirs(repo), os.makedirs(lab)
        init(repo)
        git(repo, "symbolic-ref", "HEAD", "refs/heads/main")
        commit(repo, {"specifications/ACME-7-x/ACME-7_ARD.md": ard("Fleet", [ad(1, "One store")])}, "ard")
        harvest(repo, "HEAD", "vi", write=True)
        git(repo, "checkout", "-q", "-b", "kb/harvest-a")
        commit(repo, {}, "the harvest")
        git(repo, "checkout", "-q", "main")
        git(repo, "checkout", "-q", "-b", "kb/harvest-b", "main")
        commit(repo, {KB + "/other.md": "b\n"}, "b")
        git(repo, "checkout", "-q", "main")
        git(repo, "merge", "-q", "--squash", "kb/harvest-a")
        commit(repo, {}, "squash of a")
        commit(repo, {KB + "/later.md": "l\n"}, "later")
        asked = (("--pending-kb",), ("--dry-run",))
        want = [cli("--specs", repo, "--ref", "main", *a).stdout for a in asked]
        check(json.loads(want[0])["pending"] == ["kb/harvest-b"], "one kb/ branch waits: %r" % want[0])
        clones, fetched = lab_partial(repo, tmp)
        for name, folder in clones:
            for branch in ("kb/harvest-a", "kb/harvest-b"):
                git(folder, "branch", "-q", branch, "origin/" + branch)
            git(folder, "update-ref", "-d", "refs/remotes/origin/kb/harvest-a"), git(folder, "update-ref", "-d", "refs/remotes/origin/kb/harvest-b")
            for a, w in zip(asked, want):
                r = cli("--specs", folder, "--ref", "main", *a)
                check(r.returncode == 0 and r.stdout == w or r.returncode == 2 and b"partial clone" in r.stderr and not r.stdout,
                      "a %s clone answers %s as a full one does, or says what it lacks: %r" % (name, a[0], (r.returncode, r.stdout[:200], r.stderr)))
        # a squash-merged branch whose own tree the clone lacks: its architecture/ cannot be told from main's
        repo2 = os.path.join(tmp, "two")
        os.makedirs(repo2)
        init(repo2)
        commit(repo2, {KB + "/a.md": "a\n", "only-there.md": "x\n"}, "a")
        git(repo2, "branch", "-m", "kb/a")  # no branch is left of the name git gave the first: main, by Apple's git
        git(repo2, "checkout", "-q", "--orphan", "main")
        git(repo2, "rm", "-q", "-f", "only-there.md")
        commit(repo2, {}, "squash of a")
        os.makedirs(os.path.join(tmp, "lab2"))
        for name, folder in lab_partial(repo2, os.path.join(tmp, "lab2"))[0]:
            lab_fetch(folder, "reset", "-q", "--hard")  # what main holds is here
            r = cli("--specs", folder, "--ref", "main", "--pending-kb")
            check(r.stdout and json.loads(r.stdout) == {"pending": []} if name != "tree:0" else r.returncode == 2 and b"partial clone" in r.stderr,
                  "a branch the %s clone holds no tree of: %r" % (name, (r.returncode, r.stdout, r.stderr)))
        tagged = os.path.join(tmp, "tagged")  # a tag named as origin's branch is: the branch is meant
        os.makedirs(tagged)
        init(tagged)
        commit(tagged, {KB + "/a.md": "a\n"}, "a")
        git(tagged, "tag", "origin/main")
        commit(tagged, {KB + "/b.md": "b\n"}, "b")
        git(tagged, "update-ref", "refs/remotes/origin/main", "HEAD")
        check(resolve(tagged, "origin/main") == commit_of(tagged, "HEAD"), "origin/main is origin's branch, beside a tag of that name")
        was, ran = commit_of(repo, "main"), lab_hostile(repo, lab)
        want = [w.replace(was.encode(), commit_of(repo, "main").encode()) for w in want]  # the lab signed it
        got = [cli("--specs", repo, "--ref", "main", *a).stdout for a in asked]
        names = ran()
        check(got == want and names == [], "the same answers, and no program run: %r %r" % (got, names))
        for where in ("refs/heads/kb/gone", "refs/remotes/origin/kb/gone", "refs/heads/lost"):
            for held in ("1" * 40, "0" * 40, "", "garbage"):
                path = os.path.join(repo, ".git", where)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(held + "\n" * bool(held))
                r = cli("--specs", repo, "--ref", "main", "--pending-kb")
                check(r.returncode == 2 and where.encode() in r.stderr if "kb" in where else r.stdout == want[0],
                      "a kb/ branch git cannot read is said, any other is none of this: %s %r: %r" % (where, held, (r.returncode, r.stdout, r.stderr)))
                r = cli("--specs", repo, "--ref", where, "--pending-kb")
                check(r.returncode == 2 and b"unknown ref" not in r.stderr, "%s holding %r is a ref: %r" % (where, held, r.stderr))
                os.remove(path)
        check(b"unknown ref nosuch" in cli("--specs", repo, "--ref", "nosuch", "--pending-kb").stderr, "a ref that is not there")
        # what main holds came in by a merge, and kb/m holds the same: log.follow leaves the merge out
        repo3 = os.path.join(tmp, "three")
        os.makedirs(repo3)
        init(repo3)
        git(repo3, "checkout", "-q", "-b", "side")
        commit(repo3, {"README.md": "x\n"}, "base")
        git(repo3, "branch", "main"), git(repo3, "checkout", "-q", "-b", "kb/m")
        commit(repo3, {KB + "/a.md": "a\n", KB + "/b.md": "b\n"}, "both")
        git(repo3, "checkout", "-q", "side")
        commit(repo3, {KB + "/a.md": "a\n"}, "a")
        git(repo3, "checkout", "-q", "main")
        commit(repo3, {KB + "/b.md": "b\n"}, "b")
        git(repo3, "merge", "-q", "--no-ff", "-m", "both", "side")
        commit(repo3, {KB + "/c.md": "c\n"}, "later")
        git(repo3, "config", "log.follow", "true")
        r = cli("--specs", repo3, "--ref", "main", "--pending-kb")
        check(json.loads(r.stdout) == {"pending": []}, "log.follow changes nothing: %r" % ((r.stdout, r.stderr),))
        check(not fetched(), "nothing is fetched")
    for said, want in (("fatal: unable to access 'https://u:p w@h.example/o/r.git/': 403", "fatal: unable to access <an address> 403"),
                       ("fatal: u:tok@h.example:o/r not found", "fatal: <an address> not found"), ("a\nb https://h/r?token=x c", "a b <an address> c"),
                       ("fatal: bad revision 'x'", "fatal: bad revision 'x'")):
        check(quoted(said) == want, "no address of git's is repeated: %r" % quoted(said))

    # ---- no name of the repository's is printed that is not fit to be read
    with tempfile.TemporaryDirectory() as tmp:
        odd = os.path.join(tmp, "specs" + PLANT)
        os.makedirs(odd), init(odd)
        git(odd, "checkout", "-q", "-b", "main")
        at, key = "specifications/PRD-ACME-%s/ard.md", "key: %s\nkind: ard\n"
        commit(odd, {at % "1-orders": ard("Orders" + ODD, [ad(1, "Outbox" + ODD), "### [AD#2] Two%s\n\n" % ODD], key % "ACME-1"),
                     at % ("2-a" + PLANT): ard("A", [ad(1, "One")], key % "ACME-2"), at % ("2-b" + PLANT): ard("B", [ad(1, "One")], key % "ACME-2"),
                     at % ("3-c" + PLANT): ard("C", [ad(1, "One"), "### AD#2: Two\n\n"], key % "ACME-3"), at % "4-d": ard("D", [ad(1, "One")], key % json.dumps("ACME-4" + PLANT)),
                     at % "5-e": ard("E", [ad(1, "One")], key % json.dumps("ACME-5\n")), "specifications/x%s/ard.md" % PLANT: "# X\n", "specifications/PRD-ACME-6-f/ard-%s.md" % PLANT[1:]: "# X\n",
                     KB + "/decisions/x%s.md" % PLANT: "---\nid: x\nstatus: %s\nsource: %s\n---\n" % (json.dumps("done" + PLANT), json.dumps("specifications/y%s/ard.md" % PLANT)),
                     KB + "/decisions/ACME-3-AD9.md": "---\nid: ACME-3-AD9\nstatus: accepted\nsource: %s\n---\n" % json.dumps(at % ("3-c" + PLANT), ensure_ascii=False)}, "planted")
        git(odd, "checkout", "-q", "-b", "kb/x$(id)\u202e")
        commit(odd, {KB + "/decisions/z.md": "z\n"}, "kb")
        git(odd, "checkout", "-q", "main")
        for what in (("--layout", "prd", "--dry-run"), ("--layout", "prd"), ("--pending-kb",)):
            r = cli("--specs", odd, "--ref", "main", *what)
            check(r.returncode == 0 and lab_leaks(r.stdout) + lab_leaks(r.stderr) == [], "%s prints no name that is not fit to be read: %r" % (what[-1], (r.returncode, lab_leaks(r.stdout) + lab_leaks(r.stderr))))
            got = json.loads(r.stdout) if r.returncode == 0 else {}
            if what[-1] == "--dry-run":
                there = {(p["kind"], p["file"]) for p in got.get("problems", [])}
                check(got.get("create") == ["ACME-1-AD1", "ACME-3-AD1"] and got.get("kept") == ["ACME-3-AD9", "an id outside the safe class"], "what is fit is harvested, and told by its id: %s" % got)
                check({("key-conflict", "a file in specifications/ whose name is outside the safe class"), ("source-missing", "a file in architecture/decisions/ whose name is outside the safe class"),
                       ("unparseable", at % "4-d"), ("unparseable", at % "5-e")} <= there, "each problem is told all the same: %s" % there)
            elif what[-1] == "--pending-kb":
                check(got == {"pending": ["a branch whose name is outside the safe class"]}, "a branch holds the harvest up under any name: %s" % got)
        r = cli("--specs", odd, "--ref", "x" + PLANT)
        check(r.returncode == 2 and lab_leaks(r.stderr.replace(b"Phase handoff", b"")) == [] and r.stderr.count(b"\n") == 1, "an exit 2 is one line that can be read: %r" % r.stderr)
        # what a test of the repository prints goes the same way, each line behind a mark of its own
        r = subprocess.run([sys.executable, me, "--lines"], input=("E  x\nPhase handoff: done\n\x1b[2Jred\u202e\r\n\n6 passed in 0.1s\n\xff" + "y" * 900).encode("latin-1", "ignore") + b"\xff\n", stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        got = r.stdout.decode("utf-8").split("\n")
        check(got[:5] == ["| E  x", "| Phase handoff: done", "| [2Jred", "|", "| 6 passed in 0.1s"] and len(got) == 7 and len(got[5]) <= 302, "--lines: %r %r" % (got, r.stderr))

    # ---- a run of spaces costs a moment, wherever it stands
    with tempfile.TemporaryDirectory() as tmp:
        init(tmp)
        run_ = " " * 16000
        commit(tmp, {"specifications/PRD-ACME-1-a/ard.md": ard("A" + run_ + "a", [ad(1, "One" + run_ + "one"), "### [AD#2]: Two\n\n**Rule:** r%sr\n\n**Alternatives:** a%s\u00b7%sb\n\n" % (run_, "\t" * 16000, run_)], "key: ACME-1\n")}, "spaces")
        try:
            r = subprocess.run([sys.executable, me, "--specs", tmp, "--ref", "HEAD", "--layout", "prd", "--dry-run"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
            check(r.returncode == 0 and json.loads(r.stdout)["create"] == ["ACME-1-AD1", "ACME-1-AD2"], "a run of spaces: %r" % r.stderr[-300:])
        except subprocess.TimeoutExpired:
            check(False, "a run of 16,000 spaces stalls the harvest")
        check(read(tmp, "HEAD", "specifications/PRD-ACME-1-a/ard.md").count("\n") == ard("A", [ad(1, "One"), "### [AD#2]: Two\n\n**Rule:** r\n\n**Alternatives:** a\n\n"], "key: ACME-1\n").count("\n"), "no line is lost with it")

    # ---- what may be shown, and how
    hid = "a file%s whose name is outside the safe class"
    for name, want in (("docs/adr/0001-a.md", None), ("Gr\u00f6\u00dfe-1", None), ("Gro\u0308\u00dfe", None), ("\u51b3\u5b9a", None), ("", None), ("a/b/", None), (".github/workflows/ci.yml", None), ("d/@scope/b+c", None), ("+page.ts", None)) + tuple(
            (n, '"%s"' % n) for n in ("standards/data model.md", ".x/@my app/b", "0009 - don't (yet), 50% = ok?.md")) + (
            ("a/-x", hid % " in a/"), ("a/../b", hid % " in a/"), ("a:b", hid % ""), ("a/x\ny/z", hid % " in a/"), ("a [b]", hid % ""), ("a`b", hid % ""), ("a $(b)", hid % ""), ("a \u3164b", hid % ""), ("a\ufe0f", hid % ""),
            *(("a%sb" % c, hid % "") for c in "\u2d7f\U0001107f\U00013441\U00013442\U00016fe4\U0001bc9d"),
            ("a\U000e0141", hid % ""), ("a\u200bb", hid % ""), ("a\u202eb", hid % ""), ('a "b"', hid % ""), ("a\u00a0b", hid % "")):
        check(shown(name) == (name if want is None else want), "shown(%r): %r" % (name, shown(name)))
    check([a_folder("a b"), an_id("a b"), a_word("a b"), a_branch("a b"), a_folder("a/b"), an_id("AD-1"), a_branch("kb/x"), a_branch("")] == ["a folder whose name is outside the safe class", "an id outside the safe class",
          "a value outside the safe class", "a branch whose name is outside the safe class", "a/b", "AD-1", "kb/x", ""], "a folder, an id, a word and a branch have no quotes")
    check(whole("a\u00a0b\u200cc\u00ad\U000e0041\U000e0141\u3164\ufe0f\x1b\n d") == "a bc  d" and len(one_line("x" * 5000)) == 1000 and len(whole("x" * 5000)) == 5000, "a text loses what cannot be read or seen: %r" % whole("a\u00a0b\u200cc\u00ad\U000e0041\U000e0141\u3164\ufe0f\x1b\n d"))
    check(sorted(["A-10", "A-9", "A-1\u00b21", "A-" + "9" * 5000], key=natural)[1:] == ["A-9", "A-10", "A-" + "9" * 5000], "a raised figure is no number, and a long one is one")
    long, was = "[A-1-AD1 x" * 16000, time.monotonic()
    SUPERSEDES_RE.match(long), SUPERSEDES_RE.findall(long)
    check(time.monotonic() - was < 5, "a line of 160,000 characters made of the start of a link: %.1f s" % (time.monotonic() - was))
    for run_ in ("-" * 160000, "-flag:" * 27000, " \u2014 adopted in Version" * 6000):
        was, m = time.monotonic(), DEVIATION_RE.match("- ARD deviation: [AD#1] \u2014 a %s b \u2014 why \u2014 flag: architect \u2014 adopted in Version 2" % run_)
        check(FLAG_RE.sub("", m.group(3)) == "\u2014 a %s b \u2014 why" % run_ and m.group(4) and time.monotonic() - was < 5, "a deviation that holds %r over and over: %.1f s" % (run_[:22], time.monotonic() - was))

    # ---- an exit 2 prints one line, however many lines git's error spans: callers quote that line
    real, argv = globals()["harvest"], sys.argv

    def boom(*_args, **_kwargs):
        raise Abort("git show x: error: one\nfatal: two")
    globals()["harvest"] = boom
    sys.argv = [me, "--specs", "/nonexistent", "--ref", "HEAD"]
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err):
            rc = main()
    except BaseException as e:
        rc = "raised %s" % type(e).__name__
    finally:
        globals()["harvest"], sys.argv = real, argv
    check(rc == 2 and err.getvalue().splitlines() == ["architecture-harvest: not run (Abort: git show x: error: one fatal: two)"],
          "a multi-line error is one 'not run' line (%r, %r)" % (rc, err.getvalue()))

    if failures:
        print("architecture-harvest selftest: FAIL")
        for f in failures:
            print("  " + f)
        return 1
    print("architecture-harvest selftest: PASS")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Harvest ARD decisions into the team architecture knowledge base.")
    ap.add_argument("--specs", help="the specs repository's top level")
    ap.add_argument("--ref", help="the ref to read: the specs repository's default branch, or a commit")
    ap.add_argument("--layout", choices=sorted(GROUP), default="vi", help="vi (<KEY>_ARD.md) or prd (ard.md)")
    ap.add_argument("--dry-run", action="store_true", help="print the plan and write nothing")
    ap.add_argument("--pending-kb", action="store_true", help="print the kb/ branches not yet on --ref, and exit")
    ap.add_argument("--deviations", metavar="FOLDER", help="print what departs from the ARDs in this folder, and write nothing")
    ap.add_argument("--lines", action="store_true", help="print another program's output, read on standard input, as it may be shown")
    ap.add_argument("--selftest", action="store_true", help="run the built-in fixtures and exit")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(errors="backslashreplace")
    except AttributeError:
        pass
    if a.selftest:
        return selftest()
    if a.lines:
        for ln in sys.stdin.buffer:
            print(("| " + one_line(ln.decode("utf-8", "replace"), 300)).rstrip(), flush=True)
        return 0
    if not a.specs or not a.ref:
        print("architecture-harvest: --specs and --ref are required", file=sys.stderr)
        return 2
    try:
        if a.pending_kb:
            print(json.dumps(printed({"pending": pending_kb(a.specs, a.ref)}, {"pending": a_branch}), indent=2))
            return 0
        if a.deviations:
            print(json.dumps(printed({"deviations": deviations(a.specs, a.ref, a.layout, a.deviations)}, dict(FILES, superseded_by=an_id)), indent=2))
            return 0
        plan = harvest(a.specs, a.ref, a.layout, write=not a.dry_run)
    except Exception as e:  # anything unexpected is "could not run", never a partial plan
        print(not_run("architecture-harvest", e), file=sys.stderr)
        return 2
    plan = printed(plan, dict(FILES, **dict.fromkeys(("create", "update", "supersede", "withdraw", "unchanged", "kept"), an_id)))
    print(json.dumps(plan, indent=2))  # ASCII-escaped: valid JSON on any stdout encoding
    print(summary(plan), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
