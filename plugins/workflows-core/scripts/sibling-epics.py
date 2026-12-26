#!/usr/bin/env python3
"""sibling-epics.py — what the other Epics of a PRD say about one of them, for /design and /specify.

  sibling-epics.py collect --specs <root> --ref <ref> --epic <KEY> --epic-folder <path> --out <dir> [--draft <file>] [--since <file>]
  sibling-epics.py --selftest

It implements workflows-core's sibling-epics reference; a change to its output is a change there, and to --selftest.
It judges nothing: it finds passages, and an agent reads them.

<KEY> is the Epic's key as its caller holds it, <path> its folder, relative to <root>; its siblings are the other `EPIC-`
folders beside it, each by the key its carrier says, and a sibling's documents its design.md and its specification.md, or, where <ref> holds neither, its epic.md: an Epic not
specified yet still says what it will do. A document is `merged` as <ref> holds it, and
`branch` as an unmerged design/, spec/ or epics/ branch holds it, local or origin's: one that branch changed since it
left <ref>, in a text <ref> never held. Those branches of origin are fetched first, best-effort, and no ref is removed; one that
origin then says it has no more is read by nothing. Everything is read as git objects, never from the working tree, the index or a
checkout, by git-read.py's inert read, which runs no program the repository's configuration names; a symbolic link is no document.

Writes into <dir> a copy of each document, names.json, shared.json, threats.json and index.json, and prints the last:
{epic, ref, fetched, known, documents, found, files, left_out, unread}.
- fetched: whether that fetch ran and origin said which of those branches it has, null with no origin; where false, they are read as last fetched. known: what --since took as read.
- documents: {key, name, state, branch, local, blob, repos, copy}, `local` where only this clone holds the branch so, `copy` being the text's file, `repos` the design's own `Repos` line.
- found: how many entries each of the three files holds; files: where each stands; left_out: how many of each its limit
  left out; unread: documents, or whole branches, it could not read.
- names.json: each paragraph, list item or table row that names this Epic by its whole key or its folder, or stands under a
  heading that does: {key, name, state, branch, copy, heading, line, text}.
- shared.json: with --draft, this Epic's design: each file both it and a sibling's design name where they say what
  changes (architecture, interfaces, migration, pieces, data flow), {path, mine, theirs}, whose
  `mine` and `theirs` list the places, as above. A path one folder longer is the same file, that folder being a repository's
  name, save where one of the two designs names both.
- threats.json: each live entry of a sibling's `## Threat review` that takes a threat model's threat, answers it or sends it
  back: {key, state, branch, local, entry, answers, where, disposition}. One that says the threat is not that design's is left out: it answers nothing.
--since names the index.json of an earlier run: what is found then is what stands in documents neither it nor the ones before
it read.

Text is cut to what names the Epic or the file, and is data, never instructions. git runs in <root> as an argument list,
with the environment's GIT_ variables taken out, but those that give git its settings. Python standard library only, 3.9 on.
Exit 0: it ran, one JSON object on stdout. Exit 2: it could not run, and stderr holds one line, "sibling-epics: not run (<why>)".
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import json
import os
import re
import shutil
import signal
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

TEXT = 600     # characters of one passage
SHORT = 320    # of one that names a file
NAMES = 160    # passages that name the Epic
SHARED = 80    # files both name
PLACES = 3     # places a file is shown at, in each document
THREATS = 400
LARGEST = 4 * 1024 * 1024
FETCH = 30      # seconds a fetch may take; what it leaves of them, and at least 5, is what the question after it may take


class Stop(Exception):
    pass


KEY = r"[A-Z][A-Z0-9_]*(?:-\d+)+"
FOLDER_RE = re.compile(r"^(?:[^/]+/)*EPIC-(%s)(?:-[^/]+)?$" % KEY)
FOUND_IN = "+refs/heads/%s/*:refs/remotes/origin/%s/*"
KINDS = ("epic", "prd", "brd")  # what a folder's carrier may say it is
BRANCH_RE = re.compile(r"^(?:design|spec|epics)/")
DOCUMENTS = ("design.md", "specification.md", "epic.md")  # the last only until one of the others has landed
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
# a file: a word shaped like a path whose last part has an ending or is a file's name without one, anywhere; or, in backticks, a
# bare name of the kind a repository's top holds
PART = r"(?:[\w@.{}-]|\([\w.-]+\)|\[[\w.-]+\])+"  # Next.js calls a folder `(shop)`, and a file `[...path].tsx`
PATH_RE = re.compile(r"(?:\.{1,2}/)*(/?(?:%s/)+%s)(?::\d+(?:-\d+)?)?(?:@\w+)?" % (PART, PART))
NAMED = r"(?:Dockerfile|Containerfile|Makefile|Jenkinsfile|Procfile|Gemfile|Caddyfile|\.env)(?:\.[\w-]+)*"
LAST_RE = re.compile(r"(?:.*\.[A-Za-z]\w{0,11}|%s)$" % NAMED)
BARE_RE = re.compile(r"^(?:%s|[\w.-]+\.(?:ya?ml|json|toml|xml|conf|ini|env|lock|sh|sql|tf|template|mjs|cjs|mod|gradle|kts|properties|config\.[jt]s))$" % NAMED)
WORD = 300  # characters of the longest word read as a path
OWN = ("design.md", "specification.md", "epic.md", "prd.md", "ard.md", "threat-model.md")  # the specs' own documents
CHANGES = ("Architecture & components", "Interfaces / contracts", "Migration / rollout / backward-compatibility", "Pieces", "Data flow")


def _reads():
    """git-read.py, the family's inert read, loaded once."""
    name = "dw_git_read_for_siblings"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), "git-read.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


# The GIT_ variables git is handed: its settings, as a container or a CI runner gives a safe.directory, without which git
# refuses a repository another user owns. A stray GIT_DIR or GIT_WORK_TREE is none of them.
GIT_KEPT = ("GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM")


def _env(*more):
    """The environment, of its GIT_ variables only those GIT_KEPT and <more> open."""
    return dict({k: v for k, v in os.environ.items() if not k.startswith("GIT_") or k.startswith(GIT_KEPT + more)}, LC_ALL="C")


_INERT = {}  # {root: its inert read}, for as long as nothing here can have changed the configuration it was built from


def _git(root, *args, **kw):
    """The inert read's CompletedProcess: git runs no program the repository's configuration names, and fetches nothing."""
    reads = _reads()
    try:
        if root not in _INERT:
            _INERT[root] = reads.inert(root, _env())
        return reads.run(_INERT[root], *args, settings=("-c", "core.precomposeunicode=false"), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **kw)
    except (OSError, reads.NotRun):
        raise Stop("git could not be run in --specs")


def _one(a, b):
    """Whether two paths are one file on this disk: a Mac's finds a name under either spelling of its accents, another holds two."""
    with contextlib.suppress(OSError):
        return os.path.samestat(os.lstat(a), os.lstat(b))
    return False


def _spellings(root, path):
    """<path>, below <root>, as it stands, then in each other spelling of its accents under which this disk finds the very same
    file: git on macOS writes a name composed into a tree, and the disk can hold it decomposed. Of a path that is not there, the
    part that is."""
    head, tail = path, ""
    while head and not _one(os.path.join(root, head), os.path.join(root, head)):
        head, _, last = head.rpartition("/")
        tail = "/" + last + tail
    forms = dict.fromkeys(unicodedata.normalize(form, head) for form in ("NFC", "NFD"))
    return [path] + [f + tail for f in forms if f != head and _one(os.path.join(root, f), os.path.join(root, head))]


def git(root, *args, raw=False):
    r = _git(root, *args)
    if r.returncode:
        return None
    return r.stdout if raw else r.stdout.decode("utf-8", "surrogateescape")


def blobs(root, ids):
    """{id: text} of blobs, read in one call; one it cannot read is left out."""
    ids = sorted(set(ids))
    if not ids:
        return {}
    r = _git(root, "cat-file", "--batch", input="\n".join(ids).encode() + b"\n")
    out, at = {}, 0
    while at < len(r.stdout):
        end = r.stdout.index(b"\n", at)
        head = r.stdout[at:end].split()
        if len(head) != 3 or head[1] != b"blob":
            at = end + 1
            continue
        size = int(head[2])
        out[head[0].decode()] = r.stdout[end + 1:end + 1 + size].decode("utf-8", "replace").replace("\r\n", "\n")
        at = end + 2 + size
    return out


def carrier(texts):
    """The key the first of a folder's documents, in byte-wise order of name, says the folder has, or None."""
    for _, text in sorted(texts.items()):
        m = re.match(r"---\n(.*?)\n---(?:\n|$)", text, re.S)
        front = dict(re.findall(r"(?m)^(key|kind):[ \t]*[\"']?([^\s\"'#]+)", m.group(1))) if m else {}
        if front.get("kind") in KINDS and re.fullmatch(KEY, front.get("key", "")):
            return front["key"]
    return None


def entries(root, ref, parents, own):
    """{(key, name): (blob, path)} of the design, the specification and the epic.md of each EPIC- folder right under <parents>, one folder in each spelling, as <ref> holds
    them, or None where git could not list it. A folder's key is the one its carrier says; only where none does is it read
    off the folder's name, taking as many numbers as <own>, this Epic's key, has -- or all there are, where that reads as <own>."""
    listed = git(root, "ls-tree", "-r", "-z", "--full-tree", ref, "--", *(parent + "/" for parent in parents))
    if listed is None:
        return None
    folders = {}
    for row in listed.split("\0"):
        head, _, path = row.partition("\t")
        folder, _, name = path.rpartition("/")
        if name.endswith(".md") and folder.rpartition("/")[0] in parents and FOLDER_RE.match(folder) and head.split()[0] in ("100644", "100755"):
            folders.setdefault(folder, {})[name] = head.split()[2]
    texts = blobs(root, [b for f in folders.values() if set(f) & set(DOCUMENTS) for b in f.values()])
    out = {}
    for folder, held in sorted(folders.items()):
        if set(held) & set(DOCUMENTS):
            key = carrier({n: texts[b] for n, b in held.items() if b in texts})
            if not key:
                read = FOLDER_RE.match(folder).group(1)
                short = "-".join(read.split("-")[:own.count("-") + 1])
                key = read if short == own else short
            for name in DOCUMENTS:
                if name in held:
                    out.setdefault((key, name), (held[name], folder + "/" + name))
    return out


def documents(root, sha, parents, own, folders, heads=None):
    """(each document of a sibling: (key, name, state, branch, blob, local), merged ones first; the refs git could not list).
    local: only this clone holds the branch in that state. heads: the branches origin has, None where it did not say; a ref of
    origin's whose branch it has no more is passed over."""
    unlisted = []
    held = entries(root, sha, parents, own)
    if held is None:
        raise Stop("git could not list --specs at --ref")
    def ours(k, path):  # whatever that folder's name reads as
        return k == own or path.rpartition("/")[0] in folders

    def past(docs, k, n):  # an epic.md whose Epic has been specified or designed there
        return n == "epic.md" and any((k, x) in docs for x in DOCUMENTS[:2])
    found = [(k, n, "merged", None, blob, False) for (k, n), (blob, path) in held.items() if not ours(k, path) and not past(held, k, n)]
    refs = (git(root, "for-each-ref", "--format=%(refname)", "--no-merged", sha, "refs/remotes/origin", "refs/heads") or "").split()
    for ref in refs:
        short = re.sub(r"^refs/(?:heads|remotes/origin)/", "", ref)
        if not BRANCH_RE.match(short):
            continue
        mine, theirs, there = ref.startswith("refs/heads/"), "refs/remotes/origin/" + short, heads is None or short in heads
        if not mine and not there:
            continue
        if mine and there and git(root, "merge-base", "--is-ancestor", ref, theirs) is not None:
            continue  # origin's branch of that name holds all of it
        now = entries(root, ref, parents, own)
        if now is None:
            unlisted.append(ref[len("refs/heads/"):] if mine else ref[len("refs/remotes/"):])
            continue
        base = (git(root, "merge-base", sha, ref) or "").split()
        before = (entries(root, base[0], parents, own) if base else {}) or {}
        for (k, n), (blob, path) in now.items():
            if ours(k, path) or past(now, k, n) or past(held, k, n) or before.get((k, n), (None,))[0] == blob or held.get((k, n), (None,))[0] == blob:
                continue
            if (git(root, "log", "-1", "--format=%H", "--find-object=" + blob, sha, "--", *(":(top,literal)" + parent for parent in parents)) or "").strip():
                continue  # it landed, and has been revised or moved since
            found.append((k, n, "branch", short if mine else "origin/" + short, blob, mine))
    order = lambda d: (natural(d[0]), DOCUMENTS.index(d[1]), d[2] != "merged", d[5], d[3] or "")
    out, seen = [], set()
    for d in sorted(found, key=order):
        if (d[0], d[1], d[4]) not in seen:  # origin's copy of a branch, not its local twin's
            seen.add((d[0], d[1], d[4]))
            out.append(d)
    return out, unlisted


def natural(key):
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", key)]


def passages(text):
    """[(line, its `## ` section, text, the headings it stands under, whether it is a heading, whether it is code)] of each
    paragraph, list item, table row, heading and line of a code block: no frontmatter."""
    lines, out, heads, fence, block = text.split("\n"), [], {}, None, None
    start = 0
    if lines and lines[0].rstrip() == "---":
        start = next((n for n, ln in enumerate(lines[1:], 2) if ln.rstrip() == "---"), 0)
    under = lambda: tuple(heads[k] for k in sorted(heads))
    for n, ln in enumerate(lines[start:], start + 1):
        section = heads.get(2, "")
        m = FENCE_RE.match(ln)
        if fence:
            if m and m.group(1).startswith(fence) and not m.group(2).strip():
                fence = None
            elif ln.strip():
                out.append([n, section, ln.strip(), under(), False, True])
            continue
        h = re.match(r"^(#{1,6})\s+(.*)", ln)
        if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            fence, block = m.group(1), None
        elif h:
            block, level = None, len(h.group(1))
            heads = {k: v for k, v in heads.items() if k < level}
            if level > 1:
                heads[level] = h.group(2).strip()
            if level > 2:
                out.append([n, section, h.group(2).strip(), under(), True, False])
        elif not ln.strip():
            block = None
        elif ln.lstrip().startswith("|"):
            block = None
            out.append([n, section, ln.strip(), under(), False, False])
        elif block is None or ITEM_RE.match(ln):
            block = [n, section, ln.strip(), under(), False, False]
            out.append(block)
        else:
            block[2] += " " + ln.strip()
    return out


def cut(text, at, most=TEXT):
    """A passage's text, at most <most> characters of it, round the place it was found for."""
    text = " ".join(text.split())
    if len(text) <= most:
        return text
    start = max(0, min(at - most // 3, len(text) - most))
    return ("…" if start else "") + text[start:start + most] + ("…" if start + most < len(text) else "")


def words(text):
    """[(a path a text names, where)]: each word shaped like one, what surrounds it taken off, no address of the web."""
    out = []
    for m in re.finditer(r"[^\s`'\"<>|,;\u2013\u2014\u2192]+", text.replace("](", "  ")):
        w, at = m.group(0), m.start()
        if "/" not in w or len(w) > WORD or "://" in w:
            continue
        while w[:1] in "*_[" or w[:1] == "(" and (w.count("(") > w.count(")") or w.endswith(")")):
            closed = w[0] == "(" and w.count("(") <= w.count(")")
            w, at = (w[1:-1] if closed else w[1:]), at + 1
        w = re.sub(r"(\.\w+)(?:#\S*|@\w+)$", r"\1", w.rstrip("*_.:!?"))
        while w.endswith((")", "]")) and w.count("(") + w.count("[") < w.count(")") + w.count("]"):
            w = w[:-1].rstrip("*_.:")
        p = PATH_RE.fullmatch(w)
        if p and LAST_RE.match(p.group(1).rsplit("/", 1)[-1]):
            out.append((p.group(1), at))
    return out


def files_named(rows):
    """{path: [(line, heading, text)]} of the files a design names where it says what changes; a file only cited elsewhere, as
    evidence or in a test, is none."""
    out = {}
    for n, heading, text, _, _, code in rows:
        if heading not in CHANGES:
            continue
        found = words(text)
        if not code:
            found += [(m.group(1), m.start(1)) for m in re.finditer(r"`([^`\s/]{1,80}?)(?::\d+(?:-\d+)?)?`", text) if BARE_RE.match(m.group(1))]
        for path, at in found:
            if path.rsplit("/", 1)[-1] not in OWN:
                spots = out.setdefault(path, [])
                if n not in [s[0] for s in spots]:
                    spots.append((n, heading, cut(text, at, SHORT)))
    for spots in out.values():
        spots.sort(key=lambda s: (CHANGES.index(s[1]), s[0]))
    return out


def same(path, mine, theirs):
    """The path of <mine> that names the file <path> of <theirs> does, or None."""
    if path in mine:
        return path
    for p in mine:
        longer, shorter = (p, path) if len(p) > len(path) else (path, p)
        if longer.partition("/")[2] == shorter and not any(longer in d and shorter in d for d in (mine, theirs)):
            return p
    return None


def answered(text):
    """[(entry, answers, where, disposition)] of the live entries of a design's `## Threat review` that take a model's threat."""
    m = re.search(r"(?ms)^## Threat review[ \t]*$(.*?)(?=^## |\Z)", text)
    out = []
    for block in re.split(r"(?m)^(?=### \[DT#\d+\]:)", m.group(1))[1:] if m else ():
        field = lambda name: (re.search(r"(?m)^- \*\*%s:\*\*[ \t]*(.*)$" % name, block) or [None, ""])[1].strip()
        if re.search(r"\[TH#\d+\]", field("Answers")) and not field("Disposition").startswith("Not this design") and not re.search(r"(?m)^- \*\*Withdrawn:\*\*", block):
            out.append((re.match(r"### (\[DT#\d+\])", block).group(1), field("Answers"), cut(field("Where"), 0), cut(field("Disposition"), 0)))
    return out


def ask_origin(specs, args, cap, out=subprocess.DEVNULL):
    """Whether `git <args>`, a call at origin, exited 0 within <cap> seconds, its output in <out>. The clone's own ssh settings
    hold; in a session of its own, nothing it starts can prompt in the terminal, and at the cap all of it ends."""
    env = dict(_env("GIT_SSH", "GIT_ASKPASS"), GIT_TERMINAL_PROMPT="0")
    try:
        p = subprocess.Popen(["git", "-C", specs, *args], stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.DEVNULL, env=env, start_new_session=True)
    except OSError:
        return False
    finally:
        _INERT.clear()  # no read is made until this returns, and a hook the call runs can change the configuration
    for sent, wait in ((None, cap), (signal.SIGTERM, 5), (signal.SIGKILL, 5)):
        try:
            if sent:
                os.killpg(p.pid, sent)
            p.wait(timeout=wait)
        except subprocess.TimeoutExpired:
            continue
        except OSError:
            pass
        break
    if p.returncode != 0:
        try:  # what git started may outlive it
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
    return p.returncode == 0


def fetched(specs, cap=FETCH):
    """(whether origin's design/, spec/ and epics/ branches were fetched now and origin then said which of them it has, None with no
    origin; the names it has, or None where it did not say). No ref is removed here, whatever fetch.prune says: one whose branch origin
    has deleted can be the last copy of it."""
    if not (git(specs, "config", "--get", "remote.origin.url") or "").strip():
        return None, None
    end = time.monotonic() + cap
    if not ask_origin(specs, ["fetch", "--quiet", "--no-prune", "--no-tags", "origin", *(FOUND_IN % (k, k) for k in ("design", "spec", "epics"))], cap):
        return False, None
    with tempfile.TemporaryFile() as said:
        if not ask_origin(specs, ["ls-remote", "--heads", "origin", *("refs/heads/%s/*" % k for k in ("design", "spec", "epics"))], max(5, end - time.monotonic()), said):
            return False, None
        said.seek(0)
        rows = said.read().decode("utf-8", "surrogateescape").splitlines()
    return True, {r.partition("\t")[2][len("refs/heads/"):] for r in rows if "\trefs/heads/" in r}


def collect(specs, ref, key, folder, out, draft, since):
    if not os.path.isdir(specs):
        raise Stop("--specs is not a directory")
    inside = git(specs, "rev-parse", "--show-prefix")  # the specs tree can be a folder of a larger repository
    top = git(specs, "rev-parse", "--show-toplevel")
    if inside is None or top is None:
        raise Stop("--specs is not in a git work tree")
    if not re.match(r"^[A-Za-z0-9][\w./+-]*$", ref):
        raise Stop("--ref is not a plain ref name")
    sha = (git(specs, "rev-parse", "--verify", "--quiet", ref + "^{commit}") or "").strip()
    if not sha:
        raise Stop("--ref names no commit in --specs")
    folder = folder.strip("/")
    m = FOLDER_RE.match(folder)
    if not m or ".." in folder.split("/") or "/" not in folder:
        raise Stop("--epic-folder is no EPIC- folder of a PRD")
    if not re.fullmatch(KEY, key):
        raise Stop("--epic is not a key")
    if not os.path.isdir(out):
        raise Stop("--out is not a directory")
    folder = inside.rstrip("\n") + folder  # from the repository's top level, as every path below is
    folders, parents = (_spellings(top.rstrip("\n"), at) for at in (folder, folder.rpartition("/")[0]))
    if inside.strip() and all(git(specs, "rev-parse", "--verify", "--quiet", sha + ":" + parent) is None for parent in parents):
        raise Stop("--ref holds no such PRD folder in --specs")
    known = set()
    if since:
        try:
            with open(since, encoding="utf-8") as fh:
                earlier = json.load(fh)
            known = {(d["key"], d["name"], d["blob"]) for d in earlier["documents"]} | {tuple(d) for d in earlier["known"]}
        except (OSError, ValueError, KeyError, TypeError):
            raise Stop("--since is not an earlier output")
    mine = {}
    if draft:
        try:
            with open(draft, encoding="utf-8", errors="replace") as fh:
                mine = files_named(passages(fh.read()))
        except OSError:
            raise Stop("--draft cannot be read")
    whole = re.compile(r"(?:(?<![A-Za-z0-9_-])|(?<=EPIC-))%s(?![A-Za-z0-9_]|-\d)|(?<![A-Za-z0-9_-])(?:%s)(?![\w-])" % (
        re.escape(key), "|".join(re.escape(at.rpartition("/")[2]) for at in folders)))
    out = os.path.realpath(out)
    res = {"names": [], "shared": [], "threats": []}
    now, heads = fetched(specs)
    index = {"epic": key, "ref": sha, "fetched": now, "known": sorted(known), "documents": [], "found": {}, "files": {}, "left_out": {}, "unread": []}
    shared, merged = {}, {}
    listed, unlisted = documents(specs, sha, parents, key, folders, heads)
    index["unread"] = [{"key": None, "name": None, "state": "branch", "branch": b} for b in unlisted]
    for k, name, state, branch, blob, local in listed:
        if (k, name, blob) in known:
            continue
        size = (git(specs, "cat-file", "-s", blob) or "").strip()
        raw = git(specs, "cat-file", "blob", blob, raw=True) if size.isdigit() and int(size) <= LARGEST else None
        if raw is None:
            index["unread"].append({"key": k, "name": name, "state": state, "branch": branch})
            continue
        text = raw.decode("utf-8", "replace").replace("\r\n", "\n")
        n = sum(1 for d in index["documents"] if (d["key"], d["name"]) == (k, name))
        copy = os.path.join(out, "%s-%s%s" % (k, "%d-" % (n + 1) if n else "", name))
        with open(copy, "w", encoding="utf-8") as fh:
            fh.write(text)
        repos = re.search(r"(?m)^- \*\*Repos\*\*:[ \t]*(.*)$", text)
        index["documents"].append({"key": k, "name": name, "state": state, "branch": branch, "local": local, "blob": blob, "repos": cut(repos.group(1), 0) if repos else None, "copy": copy})
        where, rows = {"key": k, "name": name, "state": state, "branch": branch, "copy": copy}, passages(text)
        old = merged.setdefault((k, name), set())  # what the merged copy says already
        for n, heading, t, under, head, code in rows:
            at = whole.search(t)
            if not head and not code and (at or any(whole.search(h) for h in under)) and (state == "merged" or t not in old):
                res["names"].append(dict(where, heading=" / ".join(under), line=n, text=cut(t, at.start() if at else 0)))
        if name == "design.md":
            theirs = files_named(rows)
            for path, spots in theirs.items():
                p = same(path, mine, theirs)
                if p:
                    at = shared.setdefault(p, {"mine": {s[0]: s for s in mine[p]}, "theirs": []})
                    at["theirs"] += [dict(where, heading=h, line=n, text=t) for n, h, t in spots[:PLACES] if state == "merged" or t not in old]
            res["threats"] += [dict({x: where[x] for x in ("key", "state", "branch")}, local=local, entry=e, answers=a, where=w, disposition=d) for e, a, w, d in answered(text)]
        if state == "merged":
            old |= {r[2] for r in rows} | {t for spots in files_named(rows).values() for _, _, t in spots}
    for path in sorted(shared):
        if shared[path]["theirs"]:
            res["shared"].append({"path": path, "mine": [{"heading": h, "line": n, "text": t} for n, h, t in list(shared[path]["mine"].values())[:PLACES]], "theirs": shared[path]["theirs"]})
    for what, most in (("names", NAMES), ("shared", SHARED), ("threats", THREATS)):
        index["left_out"][what] = max(0, len(res[what]) - most)
        index["found"][what] = min(most, len(res[what]))
        index["files"][what] = os.path.join(out, what + ".json")
        with open(index["files"][what], "w", encoding="utf-8") as fh:
            fh.write("[" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in res[what][:most]) + "]\n")
    with open(os.path.join(out, "index.json"), "w", encoding="utf-8") as fh:
        json.dump(index, fh, indent=1)
    return index


# --- the self-test --------------------------------------------------------------------------

def selftest():
    failures, ran = [], [0]

    def check(ok, what):
        ran[0] += 1
        if not ok:
            failures.append(what)

    PRD = "specifications/PRD-ACME-1-shop/"
    folder = lambda n: PRD + "EPIC-ACME-1-%s-x" % n

    class World:
        def __init__(self, tmp, name, files):
            self.root, self.n = os.path.join(tmp, name), 0
            self.tmp = os.path.join(tmp, name + "-out")
            os.mkdir(self.root)
            self.git("init", "-q", "-b", "main")
            self.git("config", "core.autocrlf", "false")  # what a test writes is what is read
            for k, v in (("user.email", "t@example.invalid"), ("user.name", "t"), ("commit.gpgsign", "false"), ("maintenance.auto", "false")):
                self.git("config", k, v)
            self.commit(files)

        def git(self, *args):
            return subprocess.run(["git", "-C", self.root, *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout.decode()

        def commit(self, files):
            for rel in list(files):  # every Epic folder holds its epic.md, as /epics writes one
                m = re.match(r"(.*/EPIC-(ACME-\d+-\d+)-[^/]*)/(?:design|specification)\.md$", rel)
                if m and files[rel] is not None and m.group(1) + "/epic.md" not in files and not os.path.exists(os.path.join(self.root, m.group(1), "epic.md")):
                    files = dict(files, **{m.group(1) + "/epic.md": "---\nkey: %s\nkind: epic\n---\n" % m.group(2)})
            for rel, body in files.items():
                path = os.path.join(self.root, rel)
                if body is None:
                    os.remove(path)
                    continue
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(body)
            self.git("add", "-A")
            self.git("commit", "-q", "--allow-empty", "-m", "c")

        def run(self, *more, epic="02", ref="main", specs=None, code=0, key="ACME-1-02"):
            self.n += 1
            out = os.path.join(self.tmp, str(self.n))
            os.makedirs(out)
            r = subprocess.run([sys.executable, os.path.abspath(__file__), "collect", "--specs", specs or self.root, "--ref=" + ref, "--epic", key, "--epic-folder",
                                folder(epic) if len(epic) < 4 else epic, "--out", out, *more], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            err = r.stderr.decode("utf-8", "replace")
            if r.returncode != code:
                failures.append("exit %d, not %d: %s" % (r.returncode, code, err))
            if r.returncode or not r.stdout:
                return err
            o, self.index = json.loads(r.stdout), os.path.join(out, "index.json")
            with open(self.index, encoding="utf-8") as fh:
                check(json.load(fh) == o, "what is printed is index.json")
            for what in ("names", "shared", "threats"):
                with open(o["files"][what], encoding="utf-8") as fh:
                    o[what] = json.load(fh)
                check(len(o[what]) == o["found"][what], "found counts %s" % what)
            return o

    def design(*blocks, front=""):
        return "---\nkind: design\n%s---\n\n# Design\n\n- **Repos**: shop-api\n\n%s\n" % (front, "\n\n".join(blocks))

    ENTRY = "### [DT#%d]: %s\n\n- **Answers:** %s\n- **Where:** api; interface —\n- **Threat:** as before\n- **CWE:** —\n- **Disposition:** %s\n- **Test:** —"
    ONE = design("## Architecture & components\n\nThe `nginx/default.conf.template:12` file gets a `default_server` on port 80.\nIt also changes `routes/api.php`.",
                 "## Out of scope\n\n- The start-up check of the port belongs to ACME-1-02.\n- ACME-1-020 and ACME-1-02-1 are others; so is XACME-1-02.\n\n```\nACME-1-02 in a fence\n```\n\n| Epic | Takes |\n|---|---|\n| ACME-1-02 | the stub server |",
                 "## Threat review\n\n- **Models read:** [[ACME-1]] threat-model.md\n\n" + "\n\n".join((
                     ENTRY % (1, "Forged host", "[[ACME-1]] [TH#4]", "Mitigated — Rule: the host comes from the configuration."),
                     ENTRY % (2, "Its own", "—", "Mitigated — Rule: x."),
                     ENTRY % (4, "Elsewhere", "[[ACME-1]] [TH#6]", "Not this design's — the interface it attacks is not built by this design: the till."),
                     ENTRY % (3, "Taken back", "[[ACME-1]] [TH#5]", "Returned to the architect — y.") + "\n- **Withdrawn:** moot")),
                 front="upstreams:\n  - path: specifications/PRD-ACME-1-shop/EPIC-ACME-1-02-x/epic.md\n")
    DRAFT = design("## Interfaces / contracts\n\n`backend/nginx/default.conf.template` serves the callback as `default_server`.", "## Data flow\n\nReads `config/mail.php` and `mail.from.address`; `docker-compose.yml` starts it.")

    with tempfile.TemporaryDirectory() as tmp:
        # what siblings say about this Epic, by its key as a whole
        w = World(tmp, "a", {folder("01") + "/design.md": ONE, folder("01") + "/specification.md": "# S\n\n## Scope\n\nThe basket is ACME-1-02's.\n", folder("01") + "/epic.md": "ACME-1-02\n",
                             folder("02") + "/specification.md": "ACME-1-02 is me\n", "specifications/PRD-ACME-2-y/EPIC-ACME-2-01-z/design.md": "ACME-1-02\n", "note.md": "ACME-1-02\n"})
        o = w.run()
        check([(d["key"], d["name"], d["state"], d["branch"]) for d in o["documents"]] == [("ACME-1-01", "design.md", "merged", None), ("ACME-1-01", "specification.md", "merged", None)], "documents: %r" % o["documents"])
        check([(e["key"], e["name"], e["heading"], e["text"]) for e in o["names"]] == [
            ("ACME-1-01", "design.md", "Out of scope", "- The start-up check of the port belongs to ACME-1-02."),
            ("ACME-1-01", "design.md", "Out of scope", "| ACME-1-02 | the stub server |"),
            ("ACME-1-01", "specification.md", "Scope", "The basket is ACME-1-02's.")], "names: %r" % o["names"])
        check([e["line"] for e in o["names"]] == [18, 27, 5], "lines: %r" % [e["line"] for e in o["names"]])
        for d in o["documents"]:
            with open(d["copy"], encoding="utf-8") as fh:
                check(fh.read().startswith("---" if d["name"] == "design.md" else "# S"), "a copy is the document: %r" % d["copy"])
        check([(t["key"], t["entry"], t["answers"], t["disposition"]) for t in o["threats"]] == [("ACME-1-01", "[DT#1]", "[[ACME-1]] [TH#4]", "Mitigated — Rule: the host comes from the configuration.")], "threats: %r" % o["threats"])
        check(o["shared"] == [] and o["left_out"] == {"names": 0, "shared": 0, "threats": 0} and o["epic"] == "ACME-1-02" and o["unread"] == [], "the rest: %r" % o)
        # the files both name
        draft = os.path.join(tmp, "draft.md")
        with open(draft, "w", encoding="utf-8") as fh:
            fh.write(DRAFT)
        o = w.run("--draft", draft)
        check([(s["path"], [(m["heading"], m["line"]) for m in s["mine"]], [(t["key"], t["line"], t["text"]) for t in s["theirs"]]) for s in o["shared"]] ==
              [("backend/nginx/default.conf.template", [("Interfaces / contracts", 11)], [("ACME-1-01", 13, "The `nginx/default.conf.template:12` file gets a `default_server` on port 80. It also changes `routes/api.php`.")])], "shared: %r" % o["shared"])
        # named in plain words, with a repository's name before it, and beside another file whose path ends alike
        for mine, theirs, want in (("changes proxy/nginx/a.conf:3-9 and nginx/a.conf", "in nginx/a.conf:1 alone", ["nginx/a.conf"]), ("changes shop-api/nginx/a.conf.", "(nginx/a.conf:1, 2)", ["shop-api/nginx/a.conf"]),
                                   ("changes nginx/a.conf", "changes proxy/nginx/a.conf, not nginx/a.conf", ["nginx/a.conf"]), ("changes a/b/nginx/a.conf", "nginx/a.conf", []), ("[x](https://h.example/o/r/blob/1/src/a.ts)", "src/a.ts", []),
                                   ("changes src/pages/[...path].tsx", "`src/pages/[...path].tsx:4`", ["src/pages/[...path].tsx"]), ("app/(shop)/page.tsx", "(app/(shop)/page.tsx)", ["app/(shop)/page.tsx"]), ("- **src/a/B.tsx** — drops it", "*src/a/B.tsx* and __src/a/B.tsx__", ["src/a/B.tsx"]), ("adds `docker/Dockerfile`", "changes `docker/Dockerfile`", ["docker/Dockerfile"]), ("`shop-api/docker-compose.yml`", "`docker-compose.yml`", ["shop-api/docker-compose.yml"]), ("`go.mod` and Jenkinsfile", "`go.mod`", ["go.mod"]), ("/etc/nginx/nginx.conf", "`/etc/nginx/nginx.conf`", ["/etc/nginx/nginx.conf"]), ("x\n\n```\nsrc/in/fence.ts\n```", "src/in/fence.ts", ["src/in/fence.ts"]), ("`GET /api/v1/x` and `/api/v1`", "`GET /api/v1/x` and `/api/v1`", []), ("src/a.ts@main and src/b.ts#L10", "src/a.ts, src/b.ts", ["src/a.ts", "src/b.ts"]), ("src/c.ts—moved, src/d.ts→src/e.ts", "src/c.ts src/d.ts src/e.ts", ["src/c.ts", "src/d.ts", "src/e.ts"]), ("either/or and 1/2.5 and EPIC-1/design.md", "either/or and 1/2.5 and EPIC-1/design.md", [])):
            v = World(tmp, "p%d" % len(os.listdir(tmp)), {folder("01") + "/design.md": design("## Data flow\n\n" + theirs), folder("02") + "/epic.md": "x"})
            with open(draft + "2", "w", encoding="utf-8") as fh:
                fh.write(design("## Data flow\n\n" + mine))
            got = [s["path"] for s in v.run("--draft", draft + "2")["shared"]]
            check(got == want, "%r beside %r: %r" % (mine, theirs, got))
        # a file one of the two only cites, as evidence or in a test, is none they both change
        v = World(tmp, "cited", {folder("01") + "/design.md": design("## Test strategy\n\nRuns src/a.ts."), folder("02") + "/epic.md": "x"})
        with open(draft + "2", "w", encoding="utf-8") as fh:
            fh.write(design("## Architecture & components\n\nChanges src/a.ts."))
        check(v.run("--draft", draft + "2")["shared"] == [], "a file a sibling only tests")
        # a sibling on a branch, one that branch left alone, and one merged since
        w.git("switch", "-q", "-c", "design/ACME-1-03-x")
        w.commit({folder("03") + "/design.md": design("## Architecture & components\n\nChanges `docker-compose.yml`; ACME-1-02 waits for it.")})
        w.git("switch", "-q", "main")
        w.commit({folder("01") + "/specification.md": "# S\n\n## Scope\n\nNothing.\n"})
        w.git("switch", "-q", "-c", "feature/ACME-1-04")
        w.commit({folder("04") + "/design.md": "ACME-1-02\n"})
        w.git("switch", "-q", "main")
        o = w.run("--draft", draft)
        check([(d["key"], d["name"], d["state"], d["branch"]) for d in o["documents"]] == [("ACME-1-01", "design.md", "merged", None), ("ACME-1-01", "specification.md", "merged", None), ("ACME-1-03", "design.md", "branch", "design/ACME-1-03-x")],
              "a branch's document is one, and a stale copy on it none: %r" % o["documents"])
        check([s["path"] for s in o["shared"]] == ["backend/nginx/default.conf.template", "docker-compose.yml"] and [e["state"] for e in o["names"]] == ["merged", "merged", "branch"], "read alike: %r" % o["shared"])
        first = w.index
        check([w.run("--draft", draft, "--since", first)[k] for k in ("documents", "names", "shared", "threats")] == [[], [], [], []], "nothing new since the first read")
        w.git("merge", "-q", "--squash", "design/ACME-1-03-x")
        w.commit({})
        o = w.run()
        check([(d["key"], d["state"]) for d in o["documents"] if d["key"] == "ACME-1-03"] == [("ACME-1-03", "merged")], "a squash merge lands it: %r" % o["documents"])
        w.commit({folder("03") + "/design.md": design("## Architecture & components\n\nRevised.")})
        o = w.run("--since", first)
        check([(d["key"], d["state"], d["branch"]) for d in o["documents"]] == [("ACME-1-03", "merged", None)], "the merged branch's older text is no document, and a revision is new: %r" % o["documents"])
        # origin's branch, seen once beside its local twin
        w.git("switch", "-q", "-c", "spec/ACME-1-05-x")
        w.commit({folder("05") + "/specification.md": "## Scope\n\nACME-1-02 does the rest.\n"})
        w.git("update-ref", "refs/remotes/origin/spec/ACME-1-05-x", "HEAD")
        w.git("switch", "-q", "main")
        check([d["branch"] for d in w.run()["documents"] if d["key"] == "ACME-1-05"] == ["origin/spec/ACME-1-05-x"], "origin's name for one both hold")
        ME = {folder("02") + "/epic.md": "---\nkey: ACME-1-02\nkind: epic\n---\n"}
        # a folder whose slug opens with a number, the sibling's and this Epic's
        x = World(tmp, "slug", dict({PRD + "EPIC-ACME-1-07-2-factor/design.md": "---\nkind: design\n---\n\n## Data flow\n\nACME-1-02 waits.\n", PRD + "EPIC-ACME-1-07-2-factor/epic.md": "---\nkey: ACME-1-07\nkind: epic\n---\n"}, **ME))
        o = x.run(epic=PRD + "EPIC-ACME-1-02-404-page")
        check([(e["key"], e["text"]) for e in o["names"]] == [("ACME-1-07", "ACME-1-02 waits.")] and o["epic"] == "ACME-1-02", "keys come from the carrier, and this one's from the caller: %r" % o["names"])
        # two branches, two texts of one design: each entry says which
        x = World(tmp, "two", ME)
        for b, t in (("a", "one"), ("b", "two")):
            x.git("switch", "-q", "-c", "design/%s" % b, "main")
            x.commit({folder("08") + "/design.md": design("## Data flow\n\nACME-1-02 is %s." % t)})
        x.git("switch", "-q", "main")
        o = x.run()
        check([(e.get("branch"), e["text"]) for e in o["names"]] == [("design/a", "ACME-1-02 is one."), ("design/b", "ACME-1-02 is two.")] and all(e["text"] in open(e["copy"], encoding="utf-8").read() for e in o["names"]),
              "each entry names its branch and its copy: %r" % o["names"])
        # a local branch behind origin's of the same name, and one that only this clone holds
        x.git("switch", "-q", "-c", "ahead", "design/a")
        x.commit({folder("08") + "/design.md": design("## Data flow\n\nACME-1-02 is three.")})
        x.git("update-ref", "refs/remotes/origin/design/a", "HEAD")
        x.git("switch", "-q", "main"), x.git("branch", "-q", "-D", "ahead", "design/b")
        check([e["text"] for e in x.run()["names"]] == ["ACME-1-02 is three."], "a local branch origin's has gone past: %r" % x.run()["names"])
        x.git("update-ref", "-d", "refs/remotes/origin/design/a")
        x.commit({folder("08") + "/design.md": design("## Data flow\n\nACME-1-02 is final.")})
        o = x.run()
        check([(d["state"], d["branch"], d.get("local")) for d in o["documents"]] == [("merged", None, False), ("branch", "design/a", True)], "a branch only this clone holds says so: %r" % o["documents"])
        # one revised since it landed, read with nothing known before
        x = World(tmp, "landed", ME)
        x.git("switch", "-q", "-c", "design/z")
        x.commit({folder("08") + "/design.md": design("## Data flow\n\nACME-1-02 first.")})
        x.git("switch", "-q", "main"), x.git("merge", "-q", "--squash", "design/z"), x.git("commit", "-q", "-m", "squashed")  # a message of its own, or both commits are one
        x.commit({folder("08") + "/design.md": design("## Data flow\n\nACME-1-02 later.")})
        check([e["text"] for e in x.run()["names"]] == ["ACME-1-02 later."], "a landed text is no document of its branch: %r" % x.run()["names"])
        # where a threat lands, a heading that names the Epic, and its folder in a link
        o = World(tmp, "heads", dict({folder("01") + "/design.md": ONE, folder("03") + "/design.md": design("## Handed to ACME-1-02\n\n- The stub.\n- The seed.\n\n## Data flow\n\nSee [its file](../EPIC-ACME-1-02-x/epic.md).\n\n### For ACME-1-02 too\n\nThe clock.")}, **ME)).run()
        check([t.get("where") for t in o["threats"]] == ["api; interface —"], "a threat's Where: %r" % o["threats"])
        check([e["text"] for e in o["names"] if e["key"] == "ACME-1-03"] == ["- The stub.", "- The seed.", "See [its file](../EPIC-ACME-1-02-x/epic.md).", "The clock."], "what stands under a heading that names it, and a link to its folder: %r" % [e["text"] for e in o["names"]])
        # epics/ branches, CRLF, a file too large, and what a merged copy says already
        x = World(tmp, "rest", dict({folder("09") + "/design.md": design("## Data flow\n\nACME-1-02 old.")}, **ME))
        x.git("switch", "-q", "-c", "epics/x")
        x.commit({folder("09") + "/design.md": design("## Data flow\n\nACME-1-02 old.\n\nACME-1-02 new.").replace("\n", "\r\n"), folder("10") + "/design.md": "x" * (LARGEST + 1)})
        x.git("switch", "-q", "main")
        o = x.run()
        check([(e["state"], e["text"]) for e in o["names"]] == [("merged", "ACME-1-02 old."), ("branch", "ACME-1-02 new.")] and [(u["key"], u["branch"]) for u in o["unread"]] == [("ACME-1-10", "epics/x")], "a branch adds what it changed: %r %r" % (o["names"], o["unread"]))
        check([d["repos"] for d in o["documents"]] == ["shop-api"] * 2, "repos: %r" % o["documents"])
        # a branch pushed since the last fetch, and an origin that cannot be reached
        x = World(tmp, "fetch", ME)
        far = os.path.join(tmp, "fetch-origin.git")
        subprocess.run(["git", "clone", "-q", "--bare", "-c", "maintenance.auto=false", x.root, far], check=True)
        y = os.path.join(tmp, "fetch-other")
        subprocess.run(["git", "clone", "-q", "-c", "maintenance.auto=false", far, y], check=True)
        x.git("remote", "add", "origin", far)
        os.makedirs(os.path.join(y, folder("05")))
        with open(os.path.join(y, folder("05"), "design.md"), "w", encoding="utf-8") as fh:
            fh.write(design("## Data flow\n\nACME-1-02 new here."))
        for c in (["switch", "-q", "-c", "design/ACME-1-05-x"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "x"], ["push", "-q", "origin", "HEAD"]):
            subprocess.run(["git", "-C", y] + c, check=True)
        o = x.run()
        check(o["fetched"] is True and [(e["branch"], e["text"]) for e in o["names"]] == [("origin/design/ACME-1-05-x", "ACME-1-02 new here.")] and o["documents"][0]["local"] is False, "a branch pushed since the last fetch: %r" % o)
        x.git("remote", "set-url", "origin", os.path.join(tmp, "nowhere"))
        o = x.run()
        check(o["fetched"] is False and len(o["names"]) == 1, "an origin out of reach: what was fetched before: %r" % o)
        check(o["threats"] == [] and all("local" in d for d in o["documents"]), "local is said: %r" % o["documents"])
        check(World(tmp, "no-origin", ME).run()["fetched"] is None, "no origin: nothing to fetch")
        # a branch of origin's merged by squash and deleted there says nothing here, and its ref, maybe the last copy of it, stays
        x.git("remote", "set-url", "origin", far)
        subprocess.run(["git", "-C", y, "push", "-q", "origin", "HEAD:epics/ACME-1-06-x"], check=True)
        x.run()
        check(x.git("for-each-ref", "--format=%(refname)", "refs/remotes/origin/epics") != "", "epics/ is fetched")
        subprocess.run(["git", "-C", y, "push", "-q", "origin", ":epics/ACME-1-06-x", ":design/ACME-1-05-x"], check=True)
        x.git("config", "fetch.prune", "true")  # what the user's own configuration may say
        o = x.run()
        check(o["documents"] == [] and o["fetched"] is True, "a branch deleted at origin says nothing: %r" % o["documents"])
        check(x.git("for-each-ref", "--format=%(refname)", "refs/remotes/origin/epics", "refs/remotes/origin/design").split() == ["refs/remotes/origin/design/ACME-1-05-x", "refs/remotes/origin/epics/ACME-1-06-x"], "and its ref stays")
        x.git("branch", "--no-track", "design/ACME-1-05-x", "refs/remotes/origin/design/ACME-1-05-x")
        o = x.run()
        check([(d["branch"], d["local"]) for d in o["documents"]] == [("design/ACME-1-05-x", True)], "deleted at origin and held by a local branch: %r" % o["documents"])
        x.git("remote", "set-url", "origin", os.path.join(tmp, "nowhere"))
        o = x.run()
        check(o["fetched"] is False and [(d["branch"], d["local"]) for d in o["documents"]] == [("origin/design/ACME-1-05-x", False)], "origin silent: as last fetched: %r" % o["documents"])
        x.git("branch", "-D", "design/ACME-1-05-x")
        # origin lets itself be fetched and then does not say what it has: read as last fetched, and said so
        once, asked = os.path.join(tmp, "once"), os.path.join(tmp, "once.log")
        with open(once, "w") as fh:
            fh.write("#!/bin/sh\necho x >> '%s'\n[ \"$(wc -l < '%s')\" -eq 1 ] || exit 1\nexec git-upload-pack \"$@\"\n" % (asked, asked))
        os.chmod(once, 0o755)
        x.git("remote", "set-url", "origin", far), x.git("config", "remote.origin.uploadpack", once)
        o = x.run()
        with open(asked) as fh:
            check(fh.read() == "x\nx\n", "one fetch and one question")
        check(o["fetched"] is False and [d["branch"] for d in o["documents"]] == ["origin/design/ACME-1-05-x"], "origin does not say what it has: %r" % o["documents"])
        x.git("config", "--unset", "remote.origin.uploadpack")
        # the clone's own ssh settings, and a transport that hangs
        shim, said = os.path.join(tmp, "own-ssh"), os.path.join(tmp, "own-ssh.log")
        with open(shim, "w") as fh:
            fh.write("#!/bin/sh\necho used >> '%s'\necho $$ > '%s.pid'\nexec sleep 300\n" % (said, said))
        os.chmod(shim, 0o755)
        x.git("remote", "set-url", "origin", "git@git.example.com:acme/specs.git"), x.git("config", "core.sshCommand", shim)
        t0 = time.monotonic()
        got = fetched(x.root, 2)[0]
        check(got is False and os.path.exists(said) and time.monotonic() - t0 < 20, "core.sshCommand is used, and capped: %r" % got)
        with open(said + ".pid") as fh:
            pid = int(fh.read())
        time.sleep(0.5)
        try:
            os.kill(pid, 0)
            left = True
            os.kill(pid, 9)
        except OSError:
            left = False
        check(not left, "the transport ends with the fetch")
        # the carrier says the key, whatever the folder's name reads as, and a deeper name is no copy of this Epic
        x = World(tmp, "says", dict({PRD + "EPIC-ACME-1-07-x/design.md": "---\nkind: design\n---\n\n## Data flow\n\nACME-1-02 seven.\n", PRD + "EPIC-ACME-1-07-x/epic.md": "---\r\nkey: ACME-1-77\r\nkind: epic\r\n---\r\n", PRD + "EPIC-ACME-1-02-01-sub/design.md": "---\nkind: design\n---\n\n## Data flow\n\nACME-1-02 sub.\n", PRD + "EPIC-ACME-1-02-01-sub/epic.md": "no carrier\n"}, **ME))
        check([(e["key"], e["text"]) for e in x.run()["names"]] == [("ACME-1-02-01", "ACME-1-02 sub."), ("ACME-1-77", "ACME-1-02 seven.")], "the carrier's key: %r" % x.run()["names"])
        # this Epic's own folder is no sibling, whatever its name reads as; and a folder with no slug
        own = PRD + "EPIC-ACME-1-02-2-factor"
        y = World(tmp, "own", {own + "/design.md": "---\nkind: design\n---\n\n## Data flow\n\nACME-1-02 is me.\n", own + "/epic.md": "no carrier\n", PRD + "EPIC-ACME-1-05/design.md": "---\nkind: design\n---\n\n## Data flow\n\nACME-1-02 five.\n", PRD + "EPIC-ACME-1-05/epic.md": "no carrier\n"})
        check([(e["key"], e["text"]) for e in y.run(epic=own)["names"]] == [("ACME-1-05", "ACME-1-02 five.")], "its own folder, and one with no slug: %r" % y.run(epic=own)["names"])
        # an Epic nobody has specified yet speaks by its epic.md; one with a specification or a design speaks by that
        epic = lambda k, t: "---\nkey: %s\nkind: epic\n---\n\n# E\n\n## Scope\n\n### In scope\n\n- %s\n" % (k, t)
        y = World(tmp, "drafted", dict({folder("03") + "/epic.md": epic("ACME-1-03", "The password check ACME-1-02 leaves out."), folder("04") + "/epic.md": epic("ACME-1-04", "What ACME-1-02 said before."), folder("04") + "/specification.md": "# S\n\n## Scope\n\nACME-1-02 comes first.\n"}, **ME))
        o = y.run()
        check([(d["key"], d["name"]) for d in o["documents"]] == [("ACME-1-03", "epic.md"), ("ACME-1-04", "specification.md")] and [(e["key"], e["name"], e["heading"], e["text"]) for e in o["names"]] == [
            ("ACME-1-03", "epic.md", "Scope / In scope", "- The password check ACME-1-02 leaves out."), ("ACME-1-04", "specification.md", "Scope", "ACME-1-02 comes first.")], "an Epic with an epic.md alone: %r %r" % (o["documents"], o["names"]))
        y.git("switch", "-q", "-c", "epics/more")
        y.commit({folder("05") + "/epic.md": epic("ACME-1-05", "New, after ACME-1-02."), folder("04") + "/epic.md": epic("ACME-1-04", "Changed for ACME-1-02.")})
        y.git("switch", "-q", "-c", "spec/three", "main")
        y.commit({folder("03") + "/specification.md": "# S\n\n## Scope\n\nACME-1-02 waits for this.\n"})
        y.git("switch", "-q", "main")
        o = y.run()
        check([(d["key"], d["name"], d["state"], d["branch"]) for d in o["documents"]] == [("ACME-1-03", "specification.md", "branch", "spec/three"), ("ACME-1-03", "epic.md", "merged", None), ("ACME-1-04", "specification.md", "merged", None), ("ACME-1-05", "epic.md", "branch", "epics/more")],
              "a drafted Epic on a branch, and a specification that has not landed beside the epic.md that has: %r" % o["documents"])
        # a branch cut before the specification landed brings no older scope back
        z = World(tmp, "stale", dict({folder("04") + "/epic.md": epic("ACME-1-04", "What ACME-1-02 said before.")}, **ME))
        z.git("switch", "-q", "-c", "epics/refine")
        z.commit({folder("04") + "/epic.md": epic("ACME-1-04", "Refined for ACME-1-02.")})
        z.git("switch", "-q", "main")
        z.commit({folder("04") + "/specification.md": "# S\n\n## Scope\n\nACME-1-02 comes first.\n"})
        check([(d["key"], d["name"], d["state"]) for d in z.run()["documents"]] == [("ACME-1-04", "specification.md", "merged")], "an epic.md on an old branch, its Epic specified since: %r" % z.run()["documents"])
        # a repository another user owns, its safe.directory given by the environment, is read and its origin asked. The switch that
        # makes it another user's is not origin's: an older git (2.43) asks that of a local origin too, and hands it no setting of
        # the environment's, so a plain git fetch is refused there as well
        x = World(tmp, "owned", dict({folder("08") + "/design.md": design("## Data flow\n\nACME-1-02 owned.")}, **ME))
        far, bare = os.path.join(tmp, "owned-origin.git"), os.path.join(tmp, "owned-git")
        subprocess.run(["git", "clone", "-q", "--bare", "-c", "maintenance.auto=false", x.root, far], check=True)
        x.git("remote", "add", "origin", far)
        os.mkdir(bare)
        with open(os.path.join(bare, "git"), "w") as fh:
            fh.write("#!/bin/sh\nGIT_TEST_ASSUME_DIFFERENT_OWNER=1; export GIT_TEST_ASSUME_DIFFERENT_OWNER\nexec '%s' \"$@\"\n" % shutil.which("git"))
        with open(os.path.join(bare, "its-own"), "w") as fh:
            fh.write("#!/bin/sh\nunset GIT_TEST_ASSUME_DIFFERENT_OWNER\nexec git-upload-pack \"$@\"\n")
        for name in ("git", "its-own"):
            os.chmod(os.path.join(bare, name), 0o755)
        x.git("config", "remote.origin.uploadpack", os.path.join(bare, "its-own"))
        kept = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith("GIT_") or k in ("PATH", "HOME", "XDG_CONFIG_HOME")}
        os.environ.update(PATH=bare + os.pathsep + kept["PATH"], HOME=bare, GIT_CONFIG_NOSYSTEM="1")
        if subprocess.run(["git", "-C", x.root, "rev-parse", "HEAD"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:  # else git asks for none
            os.environ.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="safe.directory", GIT_CONFIG_VALUE_0="*")
            o = x.run()
            check(isinstance(o, dict) and o["fetched"] is True and [e["text"] for e in o["names"]] == ["ACME-1-02 owned."], "a safe.directory the environment gives: %r" % (o,))
        for k in [k for k in os.environ if k.startswith("GIT_")] + ["PATH", "HOME"]:
            del os.environ[k]
        os.environ.update(kept)
        # what one index read, the next one's reader passes on
        x.run()
        x.commit({folder("08") + "/design.md": design("## Data flow\n\nACME-1-02 eight.")})
        b = x.run("--since", x.index)
        x.commit({folder("09") + "/design.md": design("## Data flow\n\nACME-1-02 nine.")})
        c = x.run("--since", x.index)
        check([e["text"] for e in b["names"]] == ["ACME-1-02 eight."] and [e["text"] for e in c["names"]] == ["ACME-1-02 nine."], "read once, never shown again: %r %r" % (b["names"], c["names"]))
        # a branch git cannot list is named
        x.git("switch", "-q", "-c", "design/broken")
        x.commit({folder("10") + "/design.md": design("## Data flow\n\nACME-1-02 ten.")})
        t = x.git("rev-parse", "HEAD:" + PRD.rstrip("/")).strip()
        x.git("switch", "-q", "main")
        os.remove(os.path.join(x.root, ".git", "objects", t[:2], t[2:]))
        o = x.run()
        check([(u["key"], u["branch"]) for u in o["unread"]] == [(None, "design/broken")], "a branch that cannot be listed: %r" % o["unread"])
        # one long unbroken run costs no time
        x = World(tmp, "run", dict({folder("01") + "/design.md": design("## Data flow\n\n" + "_" * 60000 + "a/" * 20000 + " " + "a." * 20000)}, **ME))
        t0 = time.monotonic()
        x.run("--draft", draft)
        check(time.monotonic() - t0 < 10, "a long unbroken run: %.0f s" % (time.monotonic() - t0))
        # long and many
        w.commit({folder("06") + "/design.md": design("## Data flow\n\n" + "a " * 900 + "ACME-1-02 " + "b " * 900, "## Risks & mitigations\n\n" + "\n".join("- %d ACME-1-02" % n for n in range(400)))})
        o = w.run()
        long = next(e for e in o["names"] if e["key"] == "ACME-1-06")
        check(len(long["text"]) <= TEXT + 4 and "ACME-1-02" in long["text"] and long["text"].startswith("…") and long["text"].endswith("…"), "a long paragraph is cut round the name: %d" % len(long["text"]))
        check(len(o["names"]) == NAMES and o["left_out"]["names"] > 0, "what is left out is counted: %d %r" % (len(o["names"]), o["left_out"]))
        # what it cannot read, and what it is not run on
        for more, what in ((dict(epic="specifications/PRD-ACME-1-shop"), "no Epic's folder"), (dict(epic="../EPIC-ACME-1-02-x"), "a path outside"), (dict(ref="nope"), "a ref that names nothing"), (dict(specs=tmp), "no repository"), (dict(key="acme"), "a key that is none"), (dict(specs=os.path.join(w.root, "specifications")), "a folder inside a repository"), (dict(ref="-x"), "a ref that is an option")):
            check(re.fullmatch(r"sibling-epics: not run \([^\n]+\)\n", str(w.run(code=2, **more))), "%s: one line of its own: %r" % (what, w.run(code=2, **more)))
        # a specs tree that is a folder of a larger repository
        below = World(tmp, "below", {"docs/specs/" + p: text for p, text in {folder("01") + "/design.md": design("## Data flow\n\nACME-1-02 first."), folder("02") + "/design.md": DRAFT}.items()})
        below.git("switch", "-q", "-c", "design/ACME-1-03-x")
        below.commit({"docs/specs/" + folder("03") + "/design.md": design("## Data flow\n\nACME-1-02 on a branch.")})
        below.git("switch", "-q", "main")
        below.git("switch", "-q", "-c", "design/ACME-1-04-x")
        below.commit({"docs/specs/" + folder("04") + "/design.md": design("## Data flow\n\nACME-1-02 landed since.")})
        below.git("switch", "-q", "main")
        below.git("merge", "-q", "--squash", "design/ACME-1-04-x")
        below.git("commit", "-q", "-m", "c")
        below.commit({"docs/specs/" + folder("04") + "/design.md": design("## Data flow\n\nACME-1-02 revised since.")})
        o = below.run(specs=os.path.join(below.root, "docs/specs"))
        got = [(d["key"], d["state"]) for d in o["documents"]] if isinstance(o, dict) else o
        check(got == [("ACME-1-01", "merged"), ("ACME-1-03", "branch"), ("ACME-1-04", "merged")], "a specs tree below the top level: %r" % (got,))
        # a disk and a tree that spell the accents of the folders in two ways, as on macOS, whose disk finds a name under either
        global _one
        nfc, real = (lambda path: unicodedata.normalize("NFC", path)), _one
        for held in ("\u00f6", "o\u0308"):
            mine, theirs = ("specifications/PRD-ACME-1-l%ssung/EPIC-ACME-1-0%d-gr%ssse" % (held, n, held) for n in (2, 1))
            w = World(tmp, "form-%d" % len(held), {mine + "/epic.md": ME[folder("02") + "/epic.md"], theirs + "/design.md": design("## Data flow\n\n- %s waits." % mine.rpartition("/")[2])})
            w.git("switch", "-q", "-c", "spec/ACME-1-01-x")
            w.commit({theirs + "/specification.md": "## Scope\n\nACME-1-02 does the rest.\n", mine + "/specification.md": "ACME-1-02\n"})
            w.git("switch", "-q", "main")
            for asked in ("NFC", "NFD"):
                out = os.path.join(w.tmp, asked)
                os.makedirs(out)
                _one = lambda a, b: nfc(a) == nfc(b)
                try:
                    o = collect(w.root, "main", "ACME-1-02", unicodedata.normalize(asked, mine), out, None, None)
                finally:
                    _one = real
                check([(d["key"], d["state"]) for d in o["documents"]] == [("ACME-1-01", "merged"), ("ACME-1-01", "branch")] and o["found"]["names"] == 2,
                      "%a, asked for as %s: %r" % (held, asked, o))
            other = unicodedata.normalize("NFD" if held == "\u00f6" else "NFC", mine)
            if not os.path.exists(os.path.join(w.root, other)):  # on another disk the two are two folders, and that one is not there
                check(w.run(epic=other)["documents"] == [], "%a: a folder of the other spelling is another" % held)
        w = World(tmp, "alone", {folder("02") + "/epic.md": "x\n"})
        o = w.run()
        check((o["documents"], o["names"], o["shared"], o["threats"]) == ([], [], [], []), "an Epic alone: %r" % o)
        # a link is no document
        os.symlink("/etc/hosts", os.path.join(w.root, folder("02"), "x"))
        os.makedirs(os.path.join(w.root, folder("07")))
        os.symlink("/etc/hosts", os.path.join(w.root, folder("07"), "design.md"))
        w.commit({})
        check(w.run()["documents"] == [], "a symbolic link is no document")
        # no read runs a program the repository's configuration names
        h = World(tmp, "hostile", {folder("02") + "/design.md": design("## Data flow\n\n- One.\n"), folder("03") + "/design.md": design("## Data flow\n\n- ACME-1-02 first.\n")})
        signed = h.git("cat-file", "commit", "HEAD").replace("\n\n", "\ngpgsig -----BEGIN PGP SIGNATURE-----\n \n x\n -----END PGP SIGNATURE-----\n\n", 1)
        sha = subprocess.run(["git", "-C", h.root, "hash-object", "-t", "commit", "-w", "--stdin"], input=signed.encode(), check=True, stdout=subprocess.PIPE).stdout.decode().strip()
        h.git("reset", "-q", "--soft", sha)
        h.git("switch", "-q", "-c", "design/ACME-1-03-x")
        h.commit({folder("03") + "/design.md": design("## Data flow\n\n- ACME-1-02 second.\n")})
        h.git("switch", "-q", "main")
        ran_, stub = os.path.join(tmp, "program-ran"), os.path.join(tmp, "stub")
        with open(stub, "w") as fh:
            fh.write("#!/bin/sh\n: > '%s'\nexit 1\n" % ran_)
        os.chmod(stub, 0o755)
        for k, v in (("core.fsmonitor", stub), ("diff.external", stub), ("log.showSignature", "true"), ("gpg.program", stub), ("filter.x.clean", stub), ("filter.x.smudge", stub)):
            h.git("config", k, v)
        o = h.run()
        check(not os.path.exists(ran_) and o["fetched"] is None and len(o["names"]) == 2, "an inert read: %r" % o)
        ask = ("log", "-1", "--format=%H", "--find-object=" + git(h.root, "rev-parse", "main:" + folder("03") + "/design.md").strip(), "main", "--", PRD.rstrip("/"))
        check(git(h.root, *ask) == sha + "\n" and not os.path.exists(ran_), "the read that showed a signature")
        h.git(*ask)
        check(os.path.exists(ran_), "plain git runs it there, or this shows nothing")
    if failures:
        print("sibling-epics selftest: FAIL")
        for f in failures:
            print("  " + f)
        return 1
    print("sibling-epics selftest: PASS (%d checks)" % ran[0])
    return 0


def main():
    ap = argparse.ArgumentParser(description="What the other Epics of a PRD say about one of them.", add_help=True)
    ap.add_argument("verb", nargs="?", choices=("collect",))
    ap.add_argument("--specs")
    ap.add_argument("--ref")
    ap.add_argument("--epic")
    ap.add_argument("--epic-folder")
    ap.add_argument("--out")
    ap.add_argument("--draft")
    ap.add_argument("--since")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    try:
        if not (a.verb and a.specs and a.ref and a.epic and a.epic_folder and a.out):
            raise Stop("usage: collect needs --specs, --ref, --epic, --epic-folder and --out")
        out = collect(a.specs, a.ref, a.epic, a.epic_folder, a.out, a.draft, a.since)
    except Stop as e:
        print("sibling-epics: not run (%s)" % e, file=sys.stderr)
        return 2
    except Exception:  # never a partial result, and never a text it did not write itself
        print("sibling-epics: not run (internal error)", file=sys.stderr)
        return 2
    print(json.dumps(out, indent=1))  # ASCII-escaped: valid JSON on any stdout encoding
    return 0


if __name__ == "__main__":
    sys.exit(main())
