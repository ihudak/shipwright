#!/usr/bin/env python3
"""architecture-apply.py — the deterministic half of the apply-decisions command.

  architecture-apply.py --specs <root> --specs-ref <ref> --arch <root> --arch-ref <ref> --collect [--origin-heads <file>]
  architecture-apply.py --arch <root> --record <plan.json> --specs <root> [--check]     {"entries": [<entry>, …], "drop": [{source, digest}, …]}
  architecture-apply.py --arch <root> --arch-ref <ref> --reviews <ard file>
  architecture-apply.py --arch <root> --arch-ref <ref> --needs-adr [--specs <root> --specs-ref <ref>]
  architecture-apply.py --selftest

--collect: every decided thing the architecture repository's chapters may need to say — its accepted ADRs, the
team's live decision records, the statements of the ARDs' rule-bearing sections, and the ARDs' open architecture
reviews — that its ledger, applied.yaml, holds no outcome for; with the citations of dead decisions, the decisions
no harvest has recorded, and the branches of earlier runs that are not merged; with --origin-heads, what `git ls-remote --heads
origin` printed, less those origin has no more.
--record: writes the outcomes a plan file names into applied.yaml, and takes out the entries it drops, every other
line kept; with --check it
validates the plan and writes nothing. applied.yaml is the only file this script ever writes.
--reviews: each open architecture review of one ARD file, read as it stands on disk, with the outcome the ledger
at <arch-ref> holds for it. --needs-adr: the items whose outcome is that an accepted ADR has to be superseded, and is
not yet; with the specs repository, each with its whole text and the place it stands.

What an item is, and the ledger's outcomes, are workflows-core's architecture-chapters reference. Records, ARDs and
ADRs are read by architecture-harvest.py and promotion-signals.py, loaded from beside this file, so the three never
disagree about one. Python standard library only.

Exit 0: it ran — problems are listed in the JSON. Exit 2: it could not run.
"""

import argparse
import concurrent.futures
import functools
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import traceback

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S = _load("promotion-signals")
H = S.H
Abort = H.Abort

LEDGER = "applied.yaml"
HEADER = "# Written by /apply-decisions: what each decision changed in the chapters, or why it needed none.\napplied:\n"
OUTCOMES = ("applied", "not-needed", "refused", "needs-adr")
FIELDS = ("source", "text", "digest", "outcome", "chapters", "note", "adr", "specs")
# how each key of the output is shown, besides text; a source and a text, which a plan gives back, come whole
HOW = dict(H.FILES, **dict.fromkeys(("chapters", "cited_in"), H.shown), pending=H.a_branch, **dict.fromkeys(("source", "was", "text", "note", "why"), H.whole),
           **dict.fromkeys(("id", "ids", "adr", "rejected", "specs", "status"), H.an_id))
NEEDS = {"applied": "chapters", "not-needed": "note", "refused": "note", "needs-adr": "adr"}


PLAIN_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 §._/-]*$")  # a value written bare; any other is a JSON string, valid YAML
DIGEST_RE = re.compile(r"^[0-9a-f]{16}$")
SHOWN = 240  # characters of an item's text the ledger keeps, for a person reading it
# `<file>:<line>` and a forge link's `#L<line>`: where a source stands, which moves with every edit above it
# One start for each run of a path's characters, or, behind a colon, for what follows its first `@`: a line of nothing else is read once
SOURCE_LINE_RE = re.compile(r"((?:(?<![\w@./:-])|(?<=:)[\w./-]*@)(?:[\w@./-]*/[\w@.-]*[\w@-]\.(?:py|rs|sh|md|cc|cs|c|h|cpp|hpp|java|scala|gradle|tf|[cm]?[jt]sx?|vue|php|rb|go|kts?|swift|sql|ya?ml|json|xml|"
                            r"toml|html|s?css)|[\w@.-]*[\w@-]\.(?:[cm]?[jt]sx?|vue|php|rb|kts?|swift|sql|ya?ml|json|xml|toml|html|s?css))):\d+(?:[-–]\d+)?\b"
                            r"|(?<=\w)#L\d+(?:-L?\d+)?\b")  # a bare name that may be a host's, x.sh or x.rs, needs a path before it


# --- the ledger --------------------------------------------------------------------------

def digest(text):
    """What tells one item's text from another. Whitespace is collapsed, so a statement re-wrapped is the same one, and the
    commit a forge link names and the line of a source are left out, since every refine of an ARD may stamp them anew."""
    text = SOURCE_LINE_RE.sub(lambda m: m.group(1) or "", re.sub(r"/blob/[0-9a-f]{40}/", "/blob/", text))
    return hashlib.sha256(" ".join(text.split()).encode("utf-8")).hexdigest()[:16]


def _value(raw):
    raw = raw.strip()
    if raw.startswith("["):
        got = json.loads(raw) if '"' in raw else [x.strip() for x in raw[1:-1].split(",")] if raw.endswith("]") else None
        if not isinstance(got, list) or not got or not all(isinstance(x, str) and x for x in got):
            raise ValueError
        return got
    if raw.startswith('"'):
        got = json.loads(re.sub(r'(?<=")\s+#[^"]*$', "", raw))
        if not isinstance(got, str):
            raise ValueError
        return got
    if raw.startswith("'"):
        m = re.match(r"^'((?:[^']|'')*)'(?:\s+#.*)?$", raw)
        if not m:
            raise ValueError
        return m.group(1).replace("''", "'")
    return re.sub(r"\s+#.*$", "", raw)


def _fault(e):
    """What is wrong with an entry, or None."""
    for k in e:
        if k not in FIELDS:
            return "an unknown field %s" % k
    for k in ("source", "digest", "outcome"):
        if not e.get(k):
            return "no %s" % k
    for k, v in e.items():
        if k == "chapters":
            if not isinstance(v, list) or not v or not all(isinstance(x, str) and x and "\n" not in x for x in v):
                return "chapters is not a list of ids"
        elif not isinstance(v, str) or "\n" in v or "\r" in v:
            return "%s is not one line of text" % k
    if H.whole(e["source"]) != e["source"].strip():
        return "its source is no line of text that can be read"
    if not DIGEST_RE.match(e["digest"]):
        return "its digest is not 16 hexadecimal digits"
    if e["outcome"] not in OUTCOMES:
        return "an unknown outcome %s" % e["outcome"]
    if not e.get(NEEDS[e["outcome"]]):
        return "%s with no %s" % (e["outcome"], NEEDS[e["outcome"]])
    return None


def _parse(text):
    """([(entry, first line, line past the last)], problems), lines counted from 1. An entry with a fault is a problem,
    never an entry, and so is a line that belongs to none. CRLF line endings are read as LF."""
    found, problems, cur, top = [], [], None, False

    def bad(line, detail):
        problems.append(H.problem("ledger", LEDGER, line, detail))

    def close(end):
        if cur is not None and not cur["broken"]:
            found.append((cur["e"], cur["at"], end))

    text = text.replace("\r\n", "\n")
    if "\r" in text:
        bad(1, "a bare carriage return — save it with LF line endings")
        return [], problems
    lines = text.split("\n")
    end = 1
    for n, ln in enumerate(lines, 1):
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        if re.match(r"^applied:\s*(\[\s*\])?\s*(#.*)?$", ln) and not top:
            top = True
            continue
        m = re.match(r"^(  - |    )([a-z]+):(?: (.*))?$", ln) if top else None
        if m and m.group(1) == "  - ":
            close(end)
            cur = {"e": {}, "at": n, "broken": False}
        if not m or cur is None:
            bad(n, "a line that is no part of the ledger's shape")
            continue
        end = n + 1
        try:
            if m.group(2) in cur["e"]:
                raise ValueError
            cur["e"][m.group(2)] = _value(m.group(3) or "")
        except ValueError:
            cur["broken"] = True
            bad(n, "%s is given twice, or its value cannot be read" % m.group(2))
    close(end)
    if not top and text.strip():
        bad(1, "no applied: list")
    out, seen = [], set()
    for e, a, b in found:
        why = _fault(e) or ("a second entry for this source and digest" if (e["source"], e["digest"], e.get("specs")) in seen else None)
        if why:
            bad(a, why)
            continue
        seen.add((e["source"], e["digest"], e.get("specs")))
        out.append((e, a, b))
    return out, sorted(problems, key=lambda p: p["line"])


def parse_ledger(text):
    found, problems = _parse(text)
    return [e for e, _, _ in found], problems


def _render(e):
    def one(v):
        return v if PLAIN_RE.match(v) and v == v.strip() else json.dumps(v, ensure_ascii=False)
    out = []
    for k in FIELDS:
        if k in e:
            v = e[k]
            if k == "chapters":
                v = "[%s]" % ", ".join(v) if all(PLAIN_RE.match(x) for x in v) else json.dumps(v, ensure_ascii=False)
            else:
                v = one(v)
            out.append("%s%s: %s" % ("  - " if not out else "    ", k, v))
    return "\n".join(out) + "\n"


def render_ledger(entries):
    return HEADER + "".join(_render(e) for e in entries)


def _names(root):
    """Every name an edited chapter can go by in the work tree: an artifact's id, its catalog's too, a file's stem and its path."""
    names = set()
    for p in git_files(root):
        base = p.rsplit("/", 1)[-1]
        names |= {p, base.rsplit(".", 1)[0]}
        if base.endswith(".md") or p in S.CATALOGS:
            with open(os.path.join(root, p), encoding="utf-8", errors="replace") as fh:
                held = fh.read()
            names |= set(S.catalog_ids(held)) if p in S.CATALOGS else {S.artifact_id(H.fm_blocks(H.split_frontmatter(held)[0])[1], base)}
    return names


def _umask():
    now = os.umask(0)
    os.umask(now)
    return now


def _numbered(base):
    """The names an ADR whose file opens with its number goes by, `0005-x.md` and `ADR-0005-x.md` alike: `ADR-5`, `ADR-0005`
    and the widths between."""
    n = S.adr_number(base)
    return set() if n is None else {"ADR-%0*d" % (w, n) for w in range(1, 5)}


def git_files(root):
    """The files of the work tree: tracked and untracked, ignored ones left out, those that stand on disk."""
    # The new ones as a status lists them: that stops where a partial clone lacks an ignore file, and ls-files goes on
    new = [p for xy, paths in H.changes(root)[0] if xy == "??" for p in paths]
    return sorted({p for p in H.git(root, "ls-files", "-z").split("\0") + new if p and os.path.isfile(os.path.join(root, p))})


def _shown(text):
    """An item's text cut for a person reading the ledger: a link gives its words and not its target, which says nothing."""
    text = " ".join(re.sub(r"\[([^\]]{0,1000})\]\((?:<[^>]{0,2000}>|[^)\s]{0,2000})\)", lambda m: m.group(1).replace("`", ""), H.whole(text)).split())
    return text if len(text) <= SHOWN else text[:SHOWN].rsplit(" ", 1)[0] + " …"


def _asked(e, by):
    """A needs-adr entry naming its ADR by its id, its note naming each ADR that would have superseded it and was turned
    down before: only one turned down later answers the request."""
    a = by.get(e.get("adr")) if isinstance(e.get("adr"), str) else None
    if a is None:
        raise Abort("%s: no ADR answers to %s" % (e.get("source"), e.get("adr")))
    note = e.get("note") if isinstance(e.get("note"), str) else ""
    before = [r for r in a["rejected"] if not _token(r).search(note)]
    note = "; ".join(x for x in (note, "turned down before: " + ", ".join(before) if before else "") if x)
    return dict({k: v for k, v in e.items() if k != "note"}, adr=a["id"], **({"note": note} if note else {}))


def _token(name):
    return re.compile(r"(?<![\w-])%s(?![\w-])" % re.escape(name))


def _specs_name(specs):
    """What an entry says its specs repository is called: origin's `<owner>/<repository>`, in lower case, since a forge reads
    it so. None where there is no origin, or one that is a path on this machine: another repository could be called the same."""
    path = _repo_path(specs)
    if not path:
        return None
    # some forges put a word of their own into the path of one kind of URL and not of the other
    web = re.match(r"https?:", H.git(specs, "config", "--get", "remote.origin.url", none=1).strip(), re.I)
    return re.sub(r"^scm/(?=[^/]+/)|(?<=/)_git/" if web else r"^v3/(?=[^/]+/)", "", path.lower())


def _of_specs(source):
    """Whether a source is a specs repository's, an ARD's or a record's, and not the architecture repository's own."""
    return " ARD § " in source or source.endswith(" ARD review") or bool(S.RECORD_ID_FULL.match(source))


def record(root, plan_path, check=False, specs=None):
    H.resolve(root, "HEAD")
    with open(plan_path, encoding="utf-8") as fh:
        plan = json.load(fh)
    entries, drop = (plan.get("entries"), plan.get("drop", [])) if isinstance(plan, dict) else (None, None)
    if not isinstance(entries, list) or not isinstance(drop, list) or not (entries or drop) \
            or not all(isinstance(e, dict) for e in entries + drop):
        raise Abort("the plan holds no entries list, or a drop that is none")
    path = os.path.join(root, LEDGER)
    text, mode, crlf = HEADER, 0o666 & ~_umask(), False
    if os.path.lexists(path):
        if os.path.islink(path) or not os.path.isfile(path):
            raise Abort("%s is not a regular file" % LEDGER)
        mode = os.stat(path).st_mode & 0o777
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
        crlf = "\r\n" in text  # written back as it was checked out
        text = text.replace("\r\n", "\n")
        if not [ln for ln in text.split("\n") if ln.strip() and not ln.lstrip().startswith("#")]:
            text = text.rstrip("\n") + "\napplied:\n" if text.strip() else HEADER  # empty, or a comment alone
    old, problems = _parse(text)
    if problems:
        raise Abort("%s line %d: %s" % (LEDGER, problems[0]["line"], problems[0]["detail"]))
    names, seen = _names(root), set()
    # a chapter's name in the quotes it was shown in is that name
    entries = [dict(e, chapters=[c[1:-1] if isinstance(c, str) and re.fullmatch(r'"[^"]+"', c) else c for c in e["chapters"]]) if isinstance(e.get("chapters"), list) else e for e in entries]
    if any(e.get("outcome") == "needs-adr" for e in entries):
        head = H.resolve(root, "HEAD")
        by = _by_name(_organisation(root, head, H.list_files(root, head))[0])
        entries = [_asked(e, by) if e.get("outcome") == "needs-adr" else e for e in entries]
    entries = [{k: v for k, v in e.items() if k != "specs"} for e in entries]  # the script says whose it is
    if not specs and any(isinstance(e.get("source"), str) and _of_specs(e["source"]) for e in entries + drop):
        raise Abort("--specs is needed: an entry of an ARD or a record says which specs repository it is of")
    for n, e in enumerate(entries, 1):  # an older ledger can hold a refused statement: read, and never written again
        why = _fault(e) or ("refused is a review's alone: this one is not-needed, its note the reason" if e["outcome"] == "refused" and not e["source"].endswith(" ARD review") else None)
        lost = [c for c in e.get("chapters", []) if c not in names] if not why else []
        if why or lost or (e["source"], e["digest"]) in seen:
            raise Abort("entry %d: %s" % (n, why or ("no file answers to %s" % lost[0] if lost else "given twice")))
        seen.add((e["source"], e["digest"]))
    ours = _specs_name(specs) if specs else None
    new = [dict(e, **dict({"text": _shown(e["text"])} if "text" in e else {}, **({"specs": ours} if ours and _of_specs(e["source"]) else {}))) for e in entries]
    # an entry replaces this specs repository's own, and one that does not say whose it is
    every = {}
    for e, a, b in sorted(old, key=lambda x: x[0].get("specs") is None):
        if e.get("specs") in (None, ours) or not _of_specs(e["source"]):
            every.setdefault((e["source"], e["digest"]), []).append((a, b))
    at = {k: v[0] for k, v in every.items()}
    out = []
    for d in drop:
        k = (d.get("source"), d.get("digest"))
        if not all(isinstance(x, str) and x for x in k) or k in seen:
            raise Abort("cannot drop %s: %s" % (k[0], "the plan writes it too" if k in seen else "it names no source and digest"))
        if k in at:  # one already gone is no fault: a plan corrected and recorded again drops it a second time
            out.append(k)
    lines = re.sub(r"(?m)^applied:\s*\[\s*\]", "applied:", text).split("\n")
    changed = [(at[(e["source"], e["digest"])], _render(e).rstrip("\n").split("\n")) for e in new if (e["source"], e["digest"]) in at]
    more = [(x, []) for k in at if k in seen for x in every[k][1:]]
    for (a, b), put in sorted(changed + more + [(x, []) for k in set(out) for x in every[k]], reverse=True):
        lines[a - 1:b - 1] = put
    text = "\n".join(lines)
    text += "" if text.endswith("\n") else "\n"
    text += "".join(_render(e) for e in new if (e["source"], e["digest"]) not in at)
    if parse_ledger(text)[1]:
        raise Abort("the ledger would not read back")
    if not check:
        fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=root)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
                fh.write(text.replace("\n", "\r\n") if crlf else text)
            os.chmod(tmp, mode)
            os.replace(tmp, path)
        except BaseException:
            os.unlink(tmp)
            raise
    return {"written": None if check else LEDGER, "entries": len(new), "dropped": len(set(out)),
            "replaced": sum((e["source"], e["digest"]) in at for e in new)}


# --- collecting --------------------------------------------------------------------------

SECTIONS = ("Stack & invariants", "Contracts", "Cross-repo / component approach", "Edge cases & risks")
CHAPTER_DIRS = S.CHAPTER_DIRS
MARKER_RE = re.compile(r"^(?:[-*+]|\d+[.)])\s+")
RULE_ROW_RE = re.compile(r"^[\s:|]*-[\s:|-]*$")
SKIP = H.SKIP
GOVERNANCE_RE = re.compile(r"^[*_`]*Architecture governance:", re.I)
# the baseline an ARD opens its rules with: `Architecture governance: <repository> @ <commit> (<date>)`, or `<repository> (<why no commit>)`
BASELINE_RE = re.compile(r"^[*_`]*Architecture governance:[*_`]*\s*(?:(?:\[[^\]]{0,1000}\]\([^)]{0,1000}\)|[^()@—–])*?@\s*[*_`]*[0-9a-f]{7,40}[*_`]*(?:\s*\([^)]*\)|,?\s*\d{4}-\d\d-\d\d)?"
                         r"|[^()@—–.,;:]*\((?:not|no)\s[^)]*\)|[^\s\[]*)[\s.,;:—–-]*", re.I)
UNLISTED_RE = re.compile(r"\bradar:\s{0,99}\S.{0,1000}?\bnot listed\b", re.I)
LINK_RE = re.compile(r"\[(`?)([^\]\s`]{1,200})(?=[\]\s`])[^\]]{0,1000}\]\(<?([^)\s>]{0,2000})")
A_LINK = r"\[[^\]]{0,1000}\]\((?:<[^>]{0,2000}>|[^)\s]{0,2000})\)"  # whole, its parts no longer than any link's
# What explains the repository and states no rule of it: an id there may be an example, so it never counts as carried.
GUIDE_RE = re.compile(r"(^|/)(README|CONTRIBUTING|CONTRIBUTION|AGENTS|CLAUDE|CHANGELOG)\.md$|^templates/", re.I)
LONGEST = 2000  # characters of a value that says what an ADR replaces
OLD_STATUS = ("superseded", "deprecated", "withdrawn", "rejected")
LIVE = ("accepted", "approved")
CHECKBOX_RE = re.compile(r"^\s+(?=(?:[-*+]|\d+[.)])\s+\[[ xX]?\]\s)")
_heading = H.heading


@functools.lru_cache(maxsize=32)  # asked of one ARD several times in a row, and changed by nobody
def _outline(text):
    return H.outline(text.split("\n"))


def _unclosed(text):
    """The number of the first line where a code block or a comment was left open, or a section's heading stands in a block:
    what is there may be read otherwise than its author meant. None where there is no such line."""
    o = _outline(text)
    return min([i + 1 for i, _ in o.open] + [i + 1 for i, _, what, h in o.held if what == "code block" and h.startswith("## ")], default=None)


def statements(section):
    """[(line, text)] of a section's statements, lines counted from 1 within it: each top-level list item with what is
    indented under it, each row of a table but its header, each paragraph. A fenced block belongs to the statement above
    it, and a comment to none. The text is the statement's without its list marker, whitespace collapsed. A list may
    stand up to three spaces in; what stands deeper than its own markers is an item's. The governance baseline, which every
    ARD revision stamps anew, is left out with the links it lists, and what else its line says is a statement."""
    out, cur, blank, header, base = [], None, True, False, None  # base: where the text of the list item being read stands
    o = _outline(section)
    lines, code = o.lines, o.code

    def start(n, text):
        out.append([n, [text]])
        return out[-1]

    for n, ln in enumerate(lines, 1):
        if ln == SKIP:
            continue
        if n - 1 in code:
            cur = cur or start(n, "")
            cur[1].append(ln)
            continue
        if not ln.strip():
            blank, header = True, False
            continue
        item = re.match(r"^( {0,3})(?:[-*+]|\d+[.)])\s+", ln)
        if n - 1 in o.heads or re.match(r"^\s{0,3}([-*_])(?:\s*\1){2,}\s*$", ln):
            cur = base = None
        elif GOVERNANCE_RE.match(MARKER_RE.sub("", ln)):
            start(n, MARKER_RE.sub("", ln))
            cur = base = None  # what follows it in its own paragraph, or is listed under it, starts a statement
        elif ln.startswith("|"):
            cur = base = None
            if RULE_ROW_RE.match(ln):
                header = True
            elif header or not (n < len(lines) and RULE_ROW_RE.match(lines[n]) and lines[n].startswith("|")):
                start(n, ln)
        elif item and (base is None or len(item.group(1)) < base):
            base = len(item.group(0))
            cur = start(n, MARKER_RE.sub("", ln.lstrip(), count=1))
        elif cur is not None and (ln[0] in " \t" or not blank):
            cur[1].append(ln)
        else:
            cur, base = start(n, ln), None
        blank = False
    flat = [(n, " ".join(" ".join(t).split())) for n, t in out]
    return [(n, t) for n, t in ((n, _beside(t) if GOVERNANCE_RE.match(t) else t) for n, t in flat) if t]


def _beside(text):
    """What a governance line says beside its baseline and the links it lists, or ""."""
    rest = MARKER_RE.sub("", BASELINE_RE.sub("", text, count=1))
    return rest if re.search(r"\w", re.sub(r"\[[^\]]{0,1000}\]\([^)]{0,2000}\)|\band\b", "", rest)) else ""


def _strange(text):
    """([(line, heading)], text): each heading of an ARD that is no section of its format, `## ` ones and a second `# `, and
    each that names a section at another level; and the ARD with every line blank but those that stand under one of these, to
    the next heading as high, or under no section at all."""
    known, read = {_heading(w) for w in H.ARD_SECTIONS}, {_heading(w) for w in SECTIONS + ("Open questions",)}
    out, kept, under, titled, inside = [], [], [], False, False
    o = _outline(text)
    for n, ln in enumerate(o.lines, 1):
        h = o.heads.get(n - 1)
        if h:
            level, name = h.index(" "), _heading(h)
            while under and level <= max(under[-1], 2):
                under.pop()
            inside = level == 2 or level > 2 and inside
            if name not in known if level == 2 else name in read or level == 1 and titled:
                out.append((n, h))
                under.append(level)
            titled = titled or level == 1
        kept.append(ln if under or not inside else "")
    return out, "\n".join(kept)


def _sections(text, wanted):
    """{name: (lines before it, its text)} of a file's `## ` sections named in <wanted>, by _heading; one given twice is read
    as one, its lines keeping their numbers. A line inside a fenced block or a comment is no heading."""
    names = {_heading(w): w for w in wanted}
    out, name = {}, None
    o = _outline(text)
    for n, ln in enumerate(o.lines, 1):
        h = o.heads.get(n - 1, "")
        level = h.find(" ")
        if level in (1, 2):
            name = names.get(_heading(h)) if level == 2 else None
            if name:
                at, body = out.setdefault(name, (n, []))
                body += [""] * (n - at - len(body))
        elif name:
            out[name][1].append(ln)
    return {k: (at, "\n".join(body)) for k, (at, body) in out.items()}


def _section_of(body, heading):
    """The text under a `## <heading>` of a file's body lines, to the next heading as high."""
    got = _sections("\n".join(body), (heading,)).get(heading)
    return got[1].replace(SKIP, "").strip() if got else ""


def _organisation(arch, sha, files):
    """(ADRs, known, problems): each ADR, in any ADR folder at any depth, as promotion-signals.py reads them; and what a
    link may name an artifact of the repository by: `ids`, those a frontmatter gives or a `<letters>-<digits>` stem
    opens with, each with its file's name, `paths`, and `repo`, the path of origin's URL, or None. An ADR has its `names`,
    every one a chapter may cite it by; its `successor`, by its frontmatter, its status text or the accepted ADR that
    supersedes it, which makes it superseded whatever its own status says; and `rejected`, the ADRs that would have
    superseded it and were turned down."""
    adrs, known, problems = [], {"ids": {}, "paths": set(), "left": set(), "repo": _repo_path(arch)}, []
    for p in files:
        base = p.rsplit("/", 1)[-1]
        in_adrs = p.startswith(S.ADR_DIRS)
        if not p.endswith(".md") or base.lower() in ("readme.md", "index.md") or not (in_adrs or p.startswith(CHAPTER_DIRS)):
            continue
        fm, body = H.split_frontmatter(H.read(arch, sha, p))
        _, b = H.fm_blocks(fm)
        if re.search(r"^(.*[-_])?template\.md$", base, re.I) and not re.match(r"[A-Za-z]+-\d+", base) and S.adr_status(b, body) not in S.STATUS_MAP:
            continue  # the form an ADR is written from, not one
        aid = was_called = S.artifact_id(b, base)
        known["paths"].add(p)
        if H.fm_scalar(b, "id") or re.match(r"[A-Za-z]+-\d+", base):
            known["ids"].update({aid: base, base[:-3]: base})
        if in_adrs and H.an_id(aid) != aid:  # by its number, where it is the only ADR of that number
            number = re.match(r"(?:ADR-)?(\d+)(?!\d)", base, re.I)
            alone = number and sum(S.adr_number(q.rsplit("/", 1)[-1]) == int(number.group(1)) for q in files if q.startswith(S.ADR_DIRS) and q.endswith(".md")) == 1
            if H.fm_scalar(b, "id") or not alone:
                problems.append(H.problem("invalid-id", p, 0, "its id is outside the safe class, so %s: give it one of letters, digits and . _ -, and write that one in applied.yaml too, where an entry's source is the old one" % ("it goes by its number" if alone else "it is left out")))
            if not alone:
                known["left"] |= {aid, base[:-3]}  # it is there all the same: what was settled of it stands
                continue
            aid = "ADR-" + number.group(1)
        if in_adrs:
            title = H.fm_scalar(b, "title", strip_comment=False)
            title = title or next((ln[2:].split(":", 1)[-1].strip() for ln in body if ln.startswith("# ")), aid)
            decision = _section_of(body, "Decision") or _section_of(body, "Decision Outcome")
            status = S.adr_status(b, body)
            tell = {}

            def brief(value):
                """What a line says of what an ADR replaces, where it is short enough to be read as that."""
                if len(value) > LONGEST:
                    tell["long"] = H.problem("unknown-adr", p, 0, "what it supersedes, or is superseded by, is longer than 2,000 characters, and is not read")
                    return ""
                return value
            if status not in S.STATUS_MAP:
                problems.append(H.problem("unknown-status", p, 0, "status %r is none of %s, so it is not read as accepted"
                                          % (status, ", ".join(sorted(S.STATUS_MAP)))))
            if _unclosed("\n".join(body)):
                problems.append(H.problem("open-fence", p, 0, "a code block or a comment left open: what follows it may be read as part of it"))
            said = "\n".join(map(brief, [H.fm_scalar(b, "status", strip_comment=False) or ""] + [ln for ln in body[:30] if S.STATUS_LINE_RE.match(S.EMPHASIS_RE.sub("", ln))]
                             + _section_of(body, "Status").split("\n")))
            raw = H.fm_scalar(b, "supersedes") or ""
            one = brief(raw)
            over = [one] if one != raw or "](" in one else H.fm_list(b, "supersedes") or [one]
            over = [t for t in map(brief, over + [ln.split(":", 1)[1].strip() for ln in body if S.SUPERSEDE_RE.match(ln)]) if t]
            over += re.findall(r"(?im)(?:^\s*(?:[-*]\s+)?|^\W*(?:status\W+)?(?:accepted|approved)[\s,;(.]+)\**supersedes\**:?\**\s+(\S.*)$", said)
            adrs.append({"id": aid, "stem": base[:-3], "path": p, "title": title, "status": status, "decision": decision, "rejected": [],
                         "successor": brief(H.fm_scalar(b, "superseded_by") or ""), "said": said.split("\n"), "over": over,
                         "names": {aid, was_called, base[:-3], S.artifact_id({}, base)} | _numbered(base)})
            problems += tell.values()
    given = [n for a in adrs for n in a["names"]]
    for a in adrs:  # a number two files share names neither, save where one is called just that
        a["names"] = {n for n in a["names"] if given.count(n) == 1 or n in (a["id"], a["stem"])}
    by = _by_name(adrs)

    any_name = re.compile(r"(?<![\w-])(?:%s)(?![\w-])" % "|".join(map(re.escape, sorted(by, key=len, reverse=True)))) if by else re.compile(r"(?!)")
    link = re.compile(r"\[([^\]]*)\]\(<?([^)>]*)>?\)")

    a_name = re.compile(r"(?i)(%s|(?<![\w(/-])[\w./-]*[\w-]\.md\b|%s|(?<![\w/-])ADR[\s#-]*\d+(?![\w-]))((?:\s*\(?#\d+(?![\w-])\)?)*)" % (link.pattern, any_name.pattern))

    def parted(value):
        """The value with each `#3` that follows an ADR's name, nothing between but a space or a bracket, as the words `part 3`:
        a part of that ADR, `ADR-0001 #3`, and no other one."""
        return a_name.sub(lambda m: m.group(1) + re.sub(r"\s*\(?#(\d+)\)?", r" part \1", m.group(m.lastindex)), re.sub(r"[`*]+", "", value))

    def plain(value):
        """The value with each way to write an ADR's number, and each file name outside a link, as the name it goes by here."""
        value = re.sub(r"(?<![\w(/-])[\w./-]*?([\w-]+)\.md\b", lambda m: by[m.group(1)]["id"] if m.group(1) in by else m.group(0), value)
        return re.sub(r"(?i)(?<![\w/-])(?:ADR[\s#-]*|#)0*(\d+)(?![\w-])", lambda m: "ADR-%d" % int(m.group(1)) if "ADR-%d" % int(m.group(1)) in by else m.group(0), value)

    def one(text):
        """The id of the ADR a link leads to, or a name or a bare number names, or None. A link's target decides: its words
        can hold any number, as `[9. Use 3 zones](0009-use-3-zones.md)` does."""
        m = link.fullmatch(text.strip())
        if m:
            stem = re.sub(r"\.md$", "", m.group(2).split("#", 1)[0].rsplit("/", 1)[-1], flags=re.I)
            number = re.match(r"(?:ADR-)?0*(\d+)(?=\D|$)", stem, re.I)
            got = by.get(stem) or number and by.get("ADR-%d" % int(number.group(1)))
            return got["id"] if got else one(re.match(r"\W*([\w-]*)", m.group(1)).group(1))
        text = text.strip()
        got = by.get(text) or re.fullmatch(r"0*\d+", text) and by.get("ADR-%d" % int(text))
        return got["id"] if got else None

    def replaced(value):
        """(the ids a value names, whether it says anything beside them): `ADR-1`, `0001`, a link or a list of them names each
        whole; any other word, `in part`, `section 3`, means that not the whole of it is meant. An id's own title is none."""
        ids = []

        def take(m):
            i = one(m.group(0))
            if i and i not in ids:
                ids.append(i)
            return " " if i else m.group(0)
        rest = any_name.sub(take, plain(link.sub(take, parted(value))))
        titled = re.fullmatch(r"\W*(\d+)\W+(\w.*?)\W*", rest) if not ids else None
        if titled and one(titled.group(1)) and titled.group(2).casefold() == by[one(titled.group(1))]["title"].casefold():
            return [one(titled.group(1))], False
        if re.fullmatch(r"(?:[\s\[\]\"',;&]|\band\b)*\d+(?:(?:[\s\"',;&]|\band\b)+\d+)*(?:[\s\]\"',;&]|\band\b)*", rest):
            rest = re.sub(r"\d+", take, rest)
        rest = " ".join(re.sub(r"\band\b|[^\w\s-]|(?<!\w)-+(?!\w)", " ", rest).split())
        return ids, bool(rest) and not (ids and rest.casefold() == " ".join(re.sub(r"[^\w\s-]", " ", by[ids[-1]]["title"]).split()).casefold())

    def each(value):
        """The value's items, a link by the id it leads to, where each is an ADR's name with nothing but its parts and one has a
        part, `ADR-0001 #3, ADR-0003`; else the value, whose other words speak of all it names."""
        items = [x for x in re.split(r"\s*(?:[,;]|\band\b)\s*", link.sub(lambda m: one(m.group(0)) or m.group(0), value)) if x.strip()]
        said = [re.fullmatch(r"\W*(?:%s)((?: part \d+)*)\W*" % any_name.pattern, plain(parted(x))) for x in items]
        return items if len(items) > 1 and all(said) and any(m.group(1) for m in said) else [value]

    was = {a["id"]: a["status"] for a in adrs}
    stood = LIVE + ("superseded", "deprecated")  # accepted once, whatever became of it
    pairs, partly = [], lambda a, i, words: problems.append(H.problem("partly-superseded", a["path"], 0,
        "`%s`: %s is read as it stands — a chapter that cites it may need both" % (" ".join(words.split()), i)))

    def nobody(a, value):
        if not re.fullmatch(r"\W*(?:none|null|no|n/a|nothing)?\W*", value, re.I):
            problems.append(H.problem("unknown-adr", a["path"], 0, "`%s` names no ADR of this repository" % " ".join(value.split())))
    for a in adrs:
        first = a.pop("successor") or ""
        ids, more = replaced(first)
        if not ids:
            nobody(a, first)
        elif more and was[a["id"]] in LIVE:
            partly(a, a["id"], first)
        a["successor"] = ids[0] if ids and not (more and was[a["id"]] in LIVE) else first if re.fullmatch(r"[\w.-]*\d[\w.-]*", first) and not ids else None
        for ln in a.pop("said"):
            ln = re.sub(r"^\s*(?:[-*]\s+)?(?:status\s*:\s*)?", "", re.sub(r"[*`]", "", ln), flags=re.I)
            m = re.match(r"(?:(?:accepted|approved|superseded)\b)?[\s(,;:–—-]*superseded\s+by:?\s+(.*)$", ln, re.I)
            ids, more = replaced(m.group(1)) if m else ([], False)
            if ids and (not more or was[a["id"]] not in LIVE):
                a["successor"] = a["successor"] or ids[0]
            elif was[a["id"]] in LIVE and re.search(r"\bsuperseded\b", ln, re.I):
                partly(a, a["id"], ln)
        if a["successor"] in by:
            pairs.append((a, by[a["successor"]]))
        for value in [one_ for value in a.pop("over") for one_ in each(value)]:
            ids, more = replaced(value)
            if not ids:
                nobody(a, value)
            for old in (by[i] for i in ids if i != a["id"]):
                if more and was[a["id"]] in LIVE and was[old["id"]] in LIVE:
                    partly(a, old["id"], value)
                elif not more:
                    pairs.append((old, a))
    for old, new in pairs:
        if was[new["id"]] in ("rejected", "withdrawn") and new["id"] not in old["rejected"]:
            old["rejected"].append(new["id"])
        elif was[new["id"]] in stood and old is not new and was[old["id"]] in LIVE:
            old["status"], old["successor"] = "superseded", new["id"]

    def after(a):
        """The ADRs that follow one, each the one that replaces the last, up to one that stands or comes a second time."""
        seen = []
        while a["successor"] in by:
            a = by[a["successor"]]
            if a in seen:
                break
            seen.append(a)
            if a["status"] in LIVE:
                break
        return seen
    for a in [a for a in adrs if was[a["id"]] in LIVE and a in after(a)]:
        problems.append(H.problem("circular", a["path"], 0, "%s and the ADRs that replace it replace one another: it is read as it stands" % a["id"]))
        a["status"], a["circle"] = was[a["id"]], True
    for a in adrs:
        if a.pop("circle", False):
            a["successor"] = None
    ends = {a["id"]: after(a) for a in adrs}
    for a in adrs:
        if a["status"] in OLD_STATUS:
            last = ends[a["id"]][-1:]
            a["end"] = (last[0]["id"] if last[0]["status"] in LIVE else None if last[0]["successor"] in by else last[0]["successor"]) if last else a["successor"]
            if was[a["id"]] in LIVE:
                problems.append(H.problem("not-updated", a["path"], 0, "its status says %s, and %s, accepted since, supersedes it" % (was[a["id"]], a["end"] or "an ADR that is dead too")))
    for a in adrs:
        a["successor"] = a.pop("end", a["successor"])
    return adrs, known, problems


def _by_name(adrs):
    return {n: a for a in adrs for n in sorted(a["names"])}


def _over(e, by):
    """What a needs-adr entry waited for, once it waits no longer: its ADR is not accepted any more, or what would have
    superseded it was turned down and the entry's note does not name that; else None."""
    if e["outcome"] != "needs-adr":
        return None
    a = by.get(e["adr"])
    if a is None:
        return {"adr": e["adr"], "status": "gone", "successor": None, "rejected": []}
    turned = [r for r in a["rejected"] if not _token(r).search(e.get("note", ""))]
    if a["status"] in LIVE and not turned:
        return None
    return {"adr": a["id"], "status": a["status"], "successor": a["successor"], "rejected": turned if a["status"] in LIVE else []}


def _repo_path(arch):
    """`<owner>/<repository>` of origin, or None."""
    return _path_in((H.git(arch, "config", "--get", "remote.origin.url", none=1) or "").strip())


def _path_in(url):
    """The path of a remote's URL, or None. The URL can hold a credential, so it is never shown: one written out of its
    place, as with a `/` in it, leaves an `@` or a `:` in what stands as the path, and that is then none."""
    if not url or re.match(r"[./~\\]|file:|[A-Za-z]:[\\/]", url, re.I):
        return None  # a folder of this machine
    path = re.sub(r"^[A-Za-z][A-Za-z0-9+.-]*://[^/]*/", "", url) if "://" in url else url.rsplit(":", 1)[-1]
    if "@" in path:
        return None
    path = re.sub(r"[?#].*$", "", path)
    path = re.sub(r"\.git$", "", path.strip("/"))
    return path if path and ":" not in path else None


def _names_artifact(word, target, known):
    """Whether a link names an artifact of the architecture repository: by an id, by a path inside it, or by a forge link
    into it. A forge link into a repository spelled otherwise, as one renamed, moved or forked is, still names it where
    both the id and the file's name are the artifact's."""
    target = target.split("#", 1)[0]
    m = re.match(r"^[a-z]+://[^/]+/(.+?)/(?:-/)?blob/(.+)$", target)
    if m and known["repo"] and m.group(1).lower() != known["repo"].lower():
        return known["ids"].get(word) == target.rsplit("/", 1)[-1]
    if word in known["ids"]:
        return True
    if "://" in target and not m:
        return False
    path = "/" + (m.group(2) if m else re.sub(r"^(\.{0,2}/)+", "", target))
    return bool(re.search(r"/radar(/|\.(ya?ml|json|csv)$)", path)) or any("/" in p and path.endswith("/" + p) for p in known["paths"])


def _reviews(text, known):
    """[(line, text)] of an ARD's open architecture reviews: the unticked entries of its Open questions that link an
    artifact of the architecture repository, or its radar, or name a technology the radar does not list. An entry with a
    box of its own under another is an entry of its own."""
    out = []
    for name, (before, body) in _sections(text, ("Open questions",)).items():
        code = _outline(body).code
        for n, t in statements("\n".join(ln if i in code else CHECKBOX_RE.sub("", ln) for i, ln in enumerate(body.split("\n")))):
            if re.match(r"^\[[xX]\]", t):
                continue
            t = re.sub(r"^\[ ?\]\s*", "", t)
            if UNLISTED_RE.search(t) or any(_names_artifact(m.group(2), m.group(3), known) for m in LINK_RE.finditer(t)):
                out.append((before + n, t))
    return out


def _ledger_at(arch, sha):
    return H.read(arch, sha, LEDGER) if H.entry(arch, sha, LEDGER) else None


def _pending(arch, sha, heads=None):
    """The branches, local or on origin, whose ledger changed since they left <sha>'s history in a way no commit of it since
    then took up: an earlier run's, not merged. A change is an entry written or worded otherwise, or one taken out. A branch
    <sha> contains is merged, whatever became of its ledger; any other is read by content, so a squash merge lands a branch,
    and an entry a later run replaced or dropped does not bring it back. With <heads>, the branches origin has, a ref of one it
    has no more is passed over; without, each counts as last fetched."""
    kept = {}

    def held(ref):
        if ref not in kept:
            text = _ledger_at(arch, ref) if ref else None
            kept[ref] = {(e["source"], e["digest"], e.get("specs")): json.dumps(e, sort_keys=True) for e in parse_ledger(text)[0]} if text else {}
        return kept[ref]

    def fork(ref):
        return ((H.git(arch, "merge-base", sha, ref, none=1) or "").split() or [None])[0]
    now, out = held(sha), []
    for full in H.unmerged(arch, sha, "refs/heads", "refs/remotes/origin"):
        if full == "refs/remotes/origin/HEAD" or H.gone(full, heads):
            continue
        at = fork(full)
        has, had = held(full), held(at)
        since = [held(c) for c in H.git(arch, "rev-list", at + ".." + sha if at else sha, "--", LEDGER).split()]
        put = {k: e for k, e in has.items() if had.get(k) != e and not any(h.get(k) == e for h in since)}
        gone = {k for k in had if k not in has and k in now and not any(k not in h for h in since)}
        if put or gone:
            out.append(full[len("refs/heads/"):] if full.startswith("refs/heads/") else full[len("refs/remotes/"):])
    return out


def _spelled(section):
    """A pattern for a section's name in a citation, by any spelling _heading reads as one."""
    return "".join({" and ": r"\s*(?:&|and)\s*", "/": r"\s*/\s*", " ": r"\s+"}.get(t, re.escape(t)) for t in re.split(r"( and |/| )", _heading(section)))


def _citations(texts, names, keys):
    """{cited id: [(path, line), …]}, over the chapters. names: each name an ADR or a record can be cited by -> its id, looked
    for as a whole token, so a link to its file counts; then `<KEY> ARD [AD#N]` and each [AD#N] following it, linked or
    not, and `<KEY> ARD § <section>`."""
    out = {}

    def add(name, path, n):
        if (path, n) not in out.setdefault(name, []):
            out[name].append((path, n))

    def any_of(them):
        return "|".join(map(re.escape, sorted(them, key=len, reverse=True)))
    token = re.compile(r"(?<![\w-])(%s)(?![\w-])" % any_of(names)) if names else None
    run = re.compile(r"(?<![\w-])(%s) ARD((?:(?:[,;]|\s+and)?\s*\[AD[#-]\d+\](?:\((?:<[^>]*>|[^)\s]*)\))?)+)" % any_of(keys)) if keys else None
    sec = re.compile(r"(?<![\w-])(%s) ARD §\s*(%s)" % (any_of(keys), "|".join("(?P<s%d>%s)" % (i, _spelled(s)) for i, s in enumerate(SECTIONS))), re.I) if keys else None
    exact = {k.lower(): k for k in keys}
    for path, text in texts:
        for n, ln in enumerate(text.split("\n"), 1):
            for m in token.finditer(ln) if token else ():
                add(names[m.group(1)], path, n)
            if " ARD" not in ln:
                continue
            for m in run.finditer(ln) if run else ():
                for a in H.CITE_RE.findall(m.group(2)):
                    add("%s-AD%s" % (m.group(1), a), path, n)
            for m in sec.finditer(ln) if sec else ():
                add("%s ARD § %s" % (exact[m.group(1).lower()], next(s for i, s in enumerate(SECTIONS) if m.group("s%d" % i))), path, n)
    return out


def _words(t):
    return set(re.findall(r"\w+", t.lower()))


KEY_OF_RE = re.compile(r"^%s(?=-|\s|$)" % H.KEY)


@functools.lru_cache(maxsize=None)  # asked of every entry for every item
def _ard(source):
    """The ARD a statement or a review stands in, `ACME-17` or, for an area's, `ACME-17-billing`."""
    return re.split(r" ARD (?:§ |review$)", source, maxsplit=1)[0]


@functools.lru_cache(maxsize=None)  # asked of every entry for every item
def _base(source):
    """The key of the folder it belongs to, its area left out."""
    m = KEY_OF_RE.match(source)
    return m.group(0) if m else source


def _prior(item, entries, standing, name=lambda source: source):
    """The ledger entry this item's text most likely replaced, its own text no longer decided (standing): of the same source,
    or, for a statement, of the same folder, with half its words in common; or, for a statement or a review, in the same
    words anywhere, as in an ARD or a folder given another name. Those are listed again, not taken for settled: two PRDs can
    say the same, and what one decided is not the other's. A review's words are its own, without those of the artifact it
    links, and only one refused or waiting for an ADR is reworded: one that was allowed is ticked, and another review of the
    same artifact is another departure. name gives an entry's source as it is called now."""
    best, score = None, 0.0
    link = _words(" ".join(re.findall(r"\[([^\]]{0,1000})\]\(", item["text"]))) if item["kind"] == "review" else set()
    near = lambda e: item["kind"] == "statement" and " ARD § " in e["source"] and _base(e["source"]) == _base(item["source"])
    kind = {"statement": " ARD § ", "review": " ARD review"}.get(item["kind"])
    for e in entries:
        same = e["digest"] == item["digest"] and (e.get("specs") or _ard(e["source"]) == _ard(item["source"])) and (kind in e["source"] if kind else item["kind"] == "record" and S.RECORD_ID_FULL.match(e["source"]))
        if name(e["source"]) != item["source"] and not near(e) and not same or standing(e):
            continue
        if item["kind"] in ("adr", "record"):
            best = e  # the last one written
            continue
        if item["kind"] == "review" and not same and e["outcome"] not in ("refused", "needs-adr"):
            continue
        a, b = _words(H.whole(e.get("text", ""))) - link, _words(_shown(item["text"])) - link
        got = 1.0 if same else len(a & b) / max(len(a | b), 1)
        got -= 0.01 * (e["source"] != item["source"])  # of two as near, the one from its own section
        if got >= 0.49 and got > score:
            best, score = e, got
    return best


# what /create-ard ends an entry it ticks with
SETTLED_RE = re.compile(r"\s+—\s+(?:settled by the architecture repository|no departure|no longer departs):.*$")


def _ticked(text):
    """(digest, words) of each ticked entry of an ARD's Open questions, as it was worded while it was open, for as far as that
    can be told: a person may end one with words of their own."""
    return [(digest(t), _shown(t)) for _, body in _sections(text, ("Open questions",)).values()
            for _, t in statements("\n".join(CHECKBOX_RE.sub("", ln) for ln in body.split("\n"))) if re.match(r"^\[[xX]\]", t)
            for t in [SETTLED_RE.sub("", re.sub(r"^\[[xX]\]\s*", "", t))]]


def _ard_items(key, path, text, known):
    """The statements and the open reviews of one ARD, as items."""
    for name, (before, body) in _sections(text, SECTIONS).items():
        for n, t in statements(body):
            links = list(LINK_RE.finditer(t))
            if links and not re.search(r"\w", re.sub(A_LINK + r"|\band\b", "", t)) and all(_names_artifact(m.group(2), m.group(3), known) for m in links):
                continue  # nothing but links to the repository's own artifacts: the standards that bind the work, not a rule
            yield _item("statement", "%s ARD § %s" % (key, name), t, path, before + n)
    for n, t in _reviews(text, known):
        yield _item("review", "%s ARD review" % key, t, path, n)


def _item(kind, source, text, path, line):
    return {"kind": kind, "source": source, "text": text, "digest": digest(text), "path": path, "line": line}


def _adr_text(a):
    return " ".join(("%s — %s" % (a["title"], a["decision"])).split())


def _record_text(specs, sha, r):
    """A record's title and Rule, or None where it has none; the Rule is kept in r."""
    _, body = H.split_frontmatter(H.read(specs, sha, r["path"]))
    body = re.sub(r"\nSource: \[[^\n]*\s*$", "\n", "\n".join(body).split("\n## Applied in", 1)[0])  # the harvest's own line, no field's
    r["rule"] = H.parse_fields(body).get("Rule")
    return " ".join(("%s — %s" % (r["title"], r["rule"])).split()) if r["rule"] else None


def _changed(d, rec, claimed):
    """How a decision's ARD, or claimed, another PRD's live decision that supersedes it, differs from its record, harvested
    before, or None."""
    f = d["fields"]
    if rec["status"] == "accepted" and (f.get("Withdrawn") or f.get("Superseded by")):
        return "withdrawn in its ARD" if f.get("Withdrawn") else "superseded in its ARD"
    if rec["status"] == "accepted" and claimed:
        return "superseded by %s in its ARD" % claimed
    if rec["status"] in ("withdrawn", "superseded") and not (f.get("Withdrawn") or f.get("Superseded by") or claimed):
        return "live again in its ARD"
    if rec["status"] == "accepted" and " ".join(f["Rule"].split()) != " ".join((rec["rule"] or "").split()):
        return "its Rule is worded otherwise in its ARD"
    return None


HOLDS = "holds without its review"  # the note of an exception the architect confirmed after its review had gone


class _Survey:
    """What the specs repository says at a commit, beside the architecture repository's ADRs: its items, and of a ledger's
    entry, whether what it settles still stands (fate)."""

    def __init__(self, specs, sha, adrs, known):
        files = H.list_files(specs, sha)
        self.name, self.by, self.left = _specs_name(specs), _by_name(adrs), known["left"]
        self.ards, self.problems = H.discover_prd(specs, sha, files, set(files))
        for p in files:  # `ARD.md` is no ARD to any command, and looks like one to a person
            base = p.rsplit("/", 1)[-1]
            if p.startswith("specifications/") and not H.excluded(p) and not H.PRD_ARD_RE.match(base) and H.PRD_ARD_RE.match(base.lower()):
                self.problems.append(H.problem("unparseable", p, 0, "an ARD is called ard.md or ard-<area>.md, in lower case: this one is not read"))
        self.sections = set()  # the source of each section that is read
        self.hidden, self.like, self.fenced = set(), {}, set()  # what stands in an ARD and cannot be read, by its digest and, in each ARD, its words; those whose code fence is never closed
        self.refused = bool(self.problems)  # an ARD not read for its name, key or place: a key no ARD has may be its
        self.recs = S.load_records(specs, sha, files)
        self.problems += S.unfit(self.recs)
        self.said = {rid: _record_text(specs, sha, r) for rid, r in self.recs.items()}
        self.ards = [dict(a, text=H.read(specs, sha, a["path"])) for a in sorted(self.ards, key=lambda a: H.natural(a["key"]))]
        claimed, self.own, self.stands, self.ticked, self.unharvested, changed_ids = {}, [], {}, {}, [], set()
        for a in self.ards:
            a["parsed"], a["bad"] = H.parse_ard(a["text"], a["path"])
            for d in a["parsed"]["decisions"]:
                if not (d["fields"].get("Withdrawn") or d["fields"].get("Superseded by")):
                    for v in d["fields"]["Supersedes"]:
                        target = H.SUPERSEDES_RE.match(v).group(2)
                        if (self.recs.get(target) or {"group": a["group"]})["group"] != a["group"]:  # the harvest refuses a claim within one PRD
                            claimed.setdefault(target, set()).add("%s-AD%d" % (a["key"], d["n"]))
        for a in self.ards:
            text, parsed, ard = a["text"], a["parsed"], a["key"]
            strange, under = _strange(text)
            self.problems += [p for p in a["bad"] if p["line"] not in dict(strange)]  # each heading is said once
            self.problems += [H.problem("section", a["path"], n, "`%s` is no section of an ARD, or stands at another level than `##`: what it holds is not read — correct it, or read it by hand" % h) for n, h in strange]
            under = text if _unclosed(text) else under
            for part in (under, "\n".join(CHECKBOX_RE.sub("", ln) for ln in under.split("\n"))):  # a box under another is an entry of its own
                for _, t in statements(part):
                    t = CHECKBOX_RE.sub("", re.sub(r"^\[[ xX]\]\s*", "", t))
                    self.hidden.add(digest(t))
                    self.like.setdefault(ard, []).append(_words(_shown(t)))
            if _unclosed(text):
                self.fenced.add(ard)
            ids = {"%s-AD%d" % (a["key"], d["n"]): d for d in parsed["decisions"]}
            changed = [{"id": i, "why": why} for i in sorted(ids, key=H.natural) if i in self.recs
                       for why in [_changed(ids[i], self.recs[i], min(claimed[i]) if len(claimed.get(i, ())) == 1 else None)] if why]
            missing = sorted((i for i in ids if i not in self.recs), key=H.natural)
            if missing or changed:
                self.unharvested.append({"file": a["path"], "ids": missing, "changed": changed})
            changed_ids |= {c["id"] for c in changed}
            self.own += _ard_items(a["key"], a["path"], text, known)
            self.sections |= {"%s ARD § %s" % (ard, name) for name in _sections(text, SECTIONS)} | {"%s ARD review" % ard for _ in _sections(text, ("Open questions",))}
            self.stands.setdefault(ard, set()).update(digest(t) for _, body in _sections(text, SECTIONS).values() for _, t in statements(body))
            self.ticked.setdefault(ard, []).extend(_ticked(text))
        self.problems += S.astray(self.recs, {a["path"]: a["parsed"] for a in self.ards}, set(files))
        self.dead = {rid: (r["status"], r["superseded_by"]) for rid, r in self.recs.items() if r["status"] != "accepted"}
        self.dead.update({rid: ("rejected", None) for rid, r in self.recs.items() if r["promotion"] == "rejected" and rid not in self.dead})
        self.dead.update({a["id"]: (a["status"], a["successor"]) for a in adrs if a["status"] in OLD_STATUS})
        self.items, self.waiting = [], []
        for a in sorted(adrs, key=lambda a: H.natural(a["id"])):
            if a["status"] in LIVE and not a["decision"]:
                self.problems.append(H.problem("no-decision", a["path"], 0, "an accepted ADR with no Decision section"))
            elif a["status"] in LIVE:
                self.items.append(_item("adr", a["id"], _adr_text(a), a["path"], 0))
        for rid in sorted(self.recs, key=H.natural):
            r = self.recs[rid]
            if r["status"] != "accepted" or rid in changed_ids:
                continue
            if r["promotion"] == "proposed":
                self.waiting.append({"id": rid, "title": r["title"], "adr": r["promoted_to"]})
            elif r["promotion"] in (None, "declined") and r["rule"]:
                self.items.append(_item("record", rid, self.said[rid], r["path"], 0))
            elif r["promotion"] in (None, "declined"):
                self.problems.append(H.problem("no-decision", r["path"], 0, "a record with no **Rule:**"))
        self.items += [i for i in self.own if i["kind"] == "statement"] + [i for i in self.own if i["kind"] == "review"]
        self.live = {(i["source"], i["digest"]) for i in self.items}
        self.here = {(i["kind"], _ard(i["source"]), i["digest"]): i for i in reversed(self.own)}

    def adr(self, source):
        """An entry's source, an ADR's by the id it has now, the one a citation names too: it may have been given one since the
        entry was written."""
        m = re.match(r"citation of (.+?) in (.+)$", source)
        if m:
            return "citation of %s in %s" % (self.adr(m.group(1)), m.group(2))
        return self.by[source]["id"] if source in self.by else source

    def ours(self, e):
        """Whether an entry may be this specs repository's: it says so, or says nothing, or is the architecture repository's."""
        return e.get("specs") in (None, self.name) or not _of_specs(e["source"])

    def item(self, e):
        """The item an entry settles where it stands now, or None: a statement keeps its outcome in whichever section of its ARD
        holds it."""
        kind = "statement" if " ARD § " in e["source"] else "review"
        return self.here.get((kind, _ard(e["source"]), e["digest"])) if self.ours(e) else None

    def named(self, e):
        """Whether an entry says it is this specs repository's."""
        return bool(self.name) and e.get("specs") == self.name

    def fate(self, e):
        """(state, why) of what an entry settles: `stands`; `gone`, where the entry says it was this repository's and nothing
        here holds it; `unknown`, where it says another's, or not whose; `unsure`, where an ARD that may hold it, as it was or
        edited, could not be read whole, or `perhaps`, where it was edited and its own section is still read, so that it is
        more likely what stands there now; `reworded`, an ADR or a record that says something else now; `ticked`, a review closed in its ARD; `unbacked`, one its ARD holds no more, which does not end what was
        allowed."""
        s = self.adr(e["source"])
        statement, review = " ARD § " in s, s.endswith(" ARD review")
        if not self.ours(e):
            return "unknown", None
        if (s, e["digest"]) in self.live or self.item(e):
            return "stands", None
        if statement or review:
            ard = _ard(s)
            if statement and e["digest"] in self.stands.get(ard, ()):
                return "stands", None
            text = H.whole(e.get("text", "")).removesuffix(" …")
            if review and any(d == e["digest"] or text and shown.startswith(text) for d, shown in self.ticked.get(ard, ())):
                return "ticked", "its review is ticked"
            unread = "an ARD could not be read whole"
            if e["digest"] in self.hidden or ard in self.fenced or ard not in self.stands and (self.refused or self.fenced):
                return "unsure", unread
            words = _words(text)
            if self.named(e) and any(len(words & w) * 2 >= len(words | w) > 0 for w in self.like.get(ard, ())):
                return "perhaps" if e["source"] in self.sections else "unsure", unread  # edited, it may stand under a heading that is not read
            if not self.named(e):
                return "unknown", None
            return ("unbacked" if review else "gone"), "no longer in its ARD" if ard in self.stands else "its ARD is gone"
        if s in self.dead:
            return "gone", self.dead[s][0]
        if s in self.recs or s in self.by:
            if any(i["source"] == s for i in self.items):  # it has one text at a time, and this is another
                return "reworded", "it says something else now"
            return "stands", None
        if S.RECORD_ID_FULL.match(s):
            return ("gone", "its record is gone") if self.recs and self.named(e) else ("unknown", None)
        return ("unsure", "its ADR is there, and is left out for its id") if s in self.left else ("gone", "no longer there")


def collect(specs, specs_ref, arch, arch_ref, heads=None):
    sha, asha = H.resolve(specs, specs_ref), H.resolve(arch, arch_ref)
    afiles = H.list_files(arch, asha)
    adrs, known, bad = _organisation(arch, asha, afiles)
    v = _Survey(specs, sha, adrs, known)
    problems, by, dead, items, live = v.problems + bad, v.by, v.dead, v.items, v.live
    ledger = _ledger_at(arch, asha)
    entries, bad = parse_ledger(ledger or "")
    problems += bad
    mine, held = [e for e in entries if v.ours(e)], {}
    for e in sorted(mine, key=lambda e: (v.adr(e["source"]) != e["source"], e.get("specs") is None)):  # one under the name an ADR has now, then one that says whose it is
        held.setdefault((v.adr(e["source"]), e["digest"]), e)
    for e in mine:
        i = v.item(e)
        if i and (e["source"], e["digest"]) not in live:
            held.setdefault((i["source"], i["digest"]), e)
    texts = [(p, H.read(arch, asha, p)) for p in afiles if p.endswith((".md", ".yaml", ".yml"))
             and not p.startswith(S.ADR_DIRS) and not p.startswith(("tests/", "."))
             and p not in (LEDGER, "index.yaml", "catalog.yaml") and p.rsplit("/", 1)[-1].lower() != "changelog.md"]
    names = dict({n: a["id"] for n, a in by.items()}, **{r: r for r in v.recs})
    # `ADR 5`, in words, may be another repository's: it is looked for where a dead one of ours is cited, never as proof that a live one is
    names.update({n.replace("-", " ", 1): i for n, i in list(names.items()) if i in dead and re.fullmatch(r"ADR-\d+", n)})
    cited = _citations(texts, names, {a["key"] for a in v.ards} | {e["source"].split(" ARD § ", 1)[0] for e in entries if " ARD § " in e["source"]})
    # a chapter that is only described could be neither edited nor recorded by what is printed here
    odd = {p for p, _ in texts if H.described(p)}
    for p in sorted(odd):
        hits = [name for name in sorted(cited, key=H.natural) if any(q == p for q, _ in cited[name])]
        if hits:
            problems.append(H.problem("unfit-name", p, 0, "it cites %s, and is in none of these lists: rename the file, or see to it by hand" % ", ".join(hits)))
    cited = {name: at for name, at in ((n, [x for x in a if x[0] not in odd]) for n, a in cited.items()) if at}
    where = {name: sorted({p for p, _ in at if not GUIDE_RE.search(p)}) for name, at in cited.items()}
    fresh, moved, seen, done = [], [], set(), 0
    for i in items:
        key = (i["source"], i["digest"])
        if key in seen:
            continue
        seen.add(key)
        e = held.get(key)
        waited = _over(e, by) if e else None
        if e and not waited:
            done += 1
            if e["source"] != i["source"] and e["outcome"] == "applied" and e["source"] in cited:
                moved.append({"source": i["source"], "was": e["source"], "digest": i["digest"], "text": i["text"], "chapters": e["chapters"]})
            continue
        i["cited_in"], i["prior"], i["waited_for"] = where.get(i["source"], []), _prior(i, mine, lambda e: v.fate(e)[0] in ("stands", "unsure"), v.adr) if not e else None, waited
        fresh.append(dict({"n": len(fresh) + 1}, **i))
    stale, lines = [], {p: t.split("\n") for p, t in texts}
    applied = [e for e in entries if e["outcome"] == "applied"]
    kept = {(v.adr(e["source"]), e["digest"]) for e in entries if e["outcome"] != "applied"}
    for name in sorted(set(cited) & set(dead), key=H.natural):
        for p, n in cited[name]:
            c = {"id": name, "status": dead[name][0], "successor": dead[name][1], "path": p, "line": n,
                 "source": "citation of %s in %s" % (name, p), "text": " ".join(lines[p][n - 1].split()),
                 "entries": [{"source": e["source"], "digest": e["digest"]} for e in applied if v.adr(e["source"]) == name]}
            c["digest"] = digest(c["text"])
            same = next((x for x in stale if (x["source"], x["digest"]) == (c["source"], c["digest"])), None)
            if same:  # lines alike are one row
                same["lines"].append(n)
            elif (c["source"], c["digest"]) not in kept:  # one recorded as moved that stands again is stale again
                stale.append(dict(c, lines=[n]))
    used = [i["prior"] for i in fresh if i["prior"]]
    out = {"orphans": [], "over": [], "unbacked": [], "unknown": []}
    for e in entries:
        if e in used or e["source"].startswith("citation of "):
            continue
        state, why = v.fate(e)
        now = held.get((v.adr(e["source"]), e["digest"]))
        if v.adr(e["source"]) != e["source"] and now is not e and now in mine:
            state, why = "reworded", "decided again as %s" % now["source"]
        brief = {"source": e["source"], "digest": e["digest"], "outcome": e["outcome"], "text": e.get("text", "")}
        if state in ("unknown", "unsure", "perhaps"):
            out["unknown"].append(dict(brief, why=why))
        elif state == "unbacked" and e["outcome"] == "applied":
            if HOLDS not in e.get("note", ""):
                out["unbacked"].append(dict(brief, chapters=e["chapters"]))
        elif state == "reworded" or state in ("gone", "unbacked") and e["outcome"] != "applied" and not (state == "gone" and e.get("chapters")) or state == "ticked" and e["outcome"] == "needs-adr":  # it says why nothing had to be written, and there is nothing left to say it of
            out["over"].append(dict(brief, why=why))
        elif state == "gone" and not (v.adr(e["source"]) in dead and v.adr(e["source"]) in cited):  # one a chapter cites is a stale citation
            out["orphans"].append({"source": e["source"], "digest": e["digest"], "text": e.get("text", ""), "chapters": e["chapters"], "why": why,
                                   "successor": dead.get(v.adr(e["source"]), (None, None))[1] or next((i["source"] for i in v.own if i["digest"] == e["digest"]), None)})
    return dict({"specs": sha, "arch": asha, "team": bool(v.recs), "ledger": "none" if ledger is None else "read",
                 "done": done, "items": fresh, "stale_citations": stale, "waiting": v.waiting,
                 "unharvested": v.unharvested, "pending": _pending(arch, asha, heads), "moved": moved, "problems": problems}, **out)


def reviews(arch, arch_ref, ard):
    asha = H.resolve(arch, arch_ref)
    with open(ard, encoding="utf-8", newline="") as fh:
        text = H.evened(fh.read().replace("\r\n", "\n"))
    base, folder = os.path.basename(ard), os.path.basename(os.path.dirname(os.path.abspath(ard)))
    _, blocks = H.fm_blocks(H.split_frontmatter(text)[0])
    m, km = H.PRD_ARD_RE.match(base), H.KIND_FOLDER_RE.match(folder)
    key = H.fm_scalar(blocks, "key") or (km.group(2) if km else "")
    if not m or not H.KEY_RE.match(key):
        raise Abort("%s is not an ARD with a key" % base)
    source = "%s%s ARD review" % (key, "-" + m.group(1) if m.group(1) else "")
    ledger = _ledger_at(arch, asha)
    entries, problems = parse_ledger(ledger or "")
    # an outcome of an ARD of this folder that has been given another name since is this one's
    here = {"%s%s ARD review" % (key, "-" + a.group(1) if a.group(1) else "") for f in os.listdir(os.path.dirname(os.path.abspath(ard))) for a in [H.PRD_ARD_RE.match(f)] if a}
    ours = _specs_name(os.path.dirname(os.path.abspath(ard)))
    held = {e["digest"]: e for e in sorted(entries, key=lambda e: e.get("specs") is not None) if e["source"] == source and e.get("specs") in (None, ours)}
    adrs, known, _ = _organisation(arch, asha, H.list_files(arch, asha))
    by = _by_name(adrs)
    out = []
    for n, t in _reviews(text, known):
        e = held.get(digest(t), {})
        a = by.get(e.get("adr"))
        out.append(dict({"line": n, "text": t, "digest": digest(t)}, **{k: e.get(k) for k in ("outcome", "chapters", "note", "adr")},
                        adr_live=a["status"] in LIVE if a else False if e.get("adr") else None, successor=a["successor"] if a else None,
                        rejected=(_over(e, by) or {}).get("rejected", []) if e else []))
    return {"source": source, "ledger": "none" if ledger is None else "read", "reviews": out, "problems": problems}


def needs_adr(arch, arch_ref, specs=None, specs_ref=None):
    """The items that wait for an accepted ADR to be superseded, each with its text: as the ledger shortened it, or, with the
    specs repository, whole, with the ARD or record it stands in, and none whose decision is known to be gone."""
    asha = H.resolve(arch, arch_ref)
    entries, problems = parse_ledger(_ledger_at(arch, asha) or "")
    adrs, known, _ = _organisation(arch, asha, H.list_files(arch, asha))
    by, v = _by_name(adrs), _Survey(specs, H.resolve(specs, specs_ref), adrs, known) if specs else None
    whole = {(i["source"], i["digest"]): i for i in v.items} if v else {}
    out = []
    for e in entries:
        if e["outcome"] != "needs-adr" or e["adr"] not in by or _over(e, by) or v and v.fate(e)[0] in ("gone", "unbacked", "ticked", "reworded"):
            continue
        i = v and v.ours(e) and (v.item(e) or whole.get((v.adr(e["source"]), e["digest"]))) or {}
        ours = i.get("kind") != "adr"  # an ADR's path is one in the architecture repository
        out.append({"adr": by[e["adr"]]["id"], "source": e["source"], "text": i.get("text", e.get("text", "")), "path": i.get("path") if ours else None, "line": i.get("line") if ours else None})
    return {"entries": out, "problems": problems}


def selftest():
    failures = []
    me = os.path.abspath(__file__)

    def check(ok, what):
        if not ok:
            failures.append(what)

    parts = []  # each in a folder of its own, reading nothing another one makes, so that they can run side by side

    def part(f):
        parts.append(f)

    def run_part(f):
        try:
            with tempfile.TemporaryDirectory() as tmp:
                f(tmp)
        except Exception:  # a part that breaks off fails, and the others still say what they find
            failures.append("%s broke off: %s" % (f.__name__, traceback.format_exc()))

    def git(tmp, *args):
        subprocess.run(["git", "-C", tmp, *args], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def init(tmp):
        git(tmp, "init", "-q", "-b", "main")
        for k, v in (("remote.origin.url", "git@h.example:Acme/%s.git" % os.path.basename(tmp)), ("user.email", "t@example.invalid"), ("user.name", "t"), ("commit.gpgsign", "false"),
                     ("maintenance.auto", "false")):
            git(tmp, "config", k, v)

    def commit(tmp, files, message="c"):
        for rel, body in files.items():
            path = os.path.join(tmp, rel)
            if body is None:
                os.remove(path)
                continue
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(body)
        git(tmp, "add", "-A")
        git(tmp, "commit", "-q", "--allow-empty", "-m", message)

    def text(path):
        with open(path, encoding="utf-8", newline="") as fh:
            return fh.read()

    def cli(*args):
        r = subprocess.run([sys.executable, me, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            out = json.loads(r.stdout) if r.returncode == 0 else None
        except ValueError:
            out = None
        return r.returncode, out, r.stderr.decode("utf-8", "replace")

    # --- the ledger
    E = [{"source": "ADR-0007", "digest": "a" * 16, "outcome": "applied", "chapters": ["STD-DATA-002", "GLOSSARY"]},
         {"source": "ACME-17 ARD § Contracts", "text": "say \"`x`\" | --- 'y' é # no: comment", "digest": "b" * 16,
          "outcome": "not-needed", "note": "one service"},
         {"source": "ACME-17 ARD review", "text": "t", "digest": "c" * 16, "outcome": "needs-adr", "adr": "ADR-0002"}]
    check(parse_ledger(render_ledger(E)) == (E, []), "ledger_round_trip: %r" % (parse_ledger(render_ledger(E)),))
    check(digest("a  b\n c") == digest("a b c") != digest("a b d") and re.fullmatch("[0-9a-f]{16}", digest("x") or ""),
          "digest_ignores_wrapping")
    check(parse_ledger("applied: []\n") == ([], []) and parse_ledger("# only a comment\napplied:\n") == ([], []),
          "ledger_empty")
    hand = ("applied:\n  # a person's comment\n  - digest: %s\n    outcome: not-needed\n    source: ADR-0001\n    note: ours\n"
            % ("d" * 16))
    check(parse_ledger(hand) == ([{"digest": "d" * 16, "outcome": "not-needed", "source": "ADR-0001", "note": "ours"}], []),
          "ledger_keys_in_any_order")
    broken = ("applied:\n  - source: ADR-0001\n    outcome: not-needed\n    note: no digest\n"                      # 2
              "  - source: ADR-0002\n    digest: %s\n    outcome: maybe\n    note: n\n"                             # 5
              "  - source: ADR-0003\n    digest: %s\n    outcome: not-needed\n    note: good\n"                     # 9
              "  - source: ADR-0003\n    digest: %s\n    outcome: refused\n    note: twice\n"                       # 13
              "    what is this\n" % ("1" * 16, "2" * 16, "2" * 16))                                                # 17
    got, bad = parse_ledger(broken)
    check([e["source"] for e in got] == ["ADR-0003"] and sorted(p["line"] for p in bad) == [2, 5, 13, 17],
          "ledger_problem_names_line: %r %r" % (got, bad))
    check(parse_ledger("something: else\n")[1] != [], "ledger_that_is_not_one")

    check(len({digest(x) for x in ("[Schema](orders.yaml)", "[Schema](carts.yaml)", "`h[t](event)`", "`h[t](payload)`")}) == 4,
          "digest_tells_targets_apart")
    url = "[STD-API-002 Lists](https://github.com/o/r/blob/%s/standards/l.md) binds"
    check(digest(url % ("a" * 40)) == digest(url % ("b" * 40)) != digest(url.replace("binds", "helps") % ("a" * 40)), "digest_ignores_a_link_s_commit")
    for a, b, same in (("see src/a.ts:42", "see src/a.ts:7", True), ("x:3@y/a.ts:5", "x:3@y/a.ts:9", True), ("a.md:3", "a.md:4", False), ("p/a.md:3-9 b", "p/a.md:4 b", True), ("https://h:80/a.ts:5", "https://h:80/a.ts:6", False), ("(p/a.py:1), q.ts:2", "(p/a.py:8), q.ts:9", True),
                       ("x.sh:3", "x.sh:4", False), ("[f](u#L3-L9)", "[f](u#L5)", True), ("@s/p/a.tsx:3 b.vue:4b", "@s/p/a.tsx:5 b.vue:4b", True)):
        check((digest(a) == digest(b)) == same, "digest_and_a_line_s_number: %r %r" % (a, b))
    check(parse_ledger("applied:\n  - source: 'ADR-0001'\n    digest: %s\n    outcome: not-needed\n    note: 'it''s ours'\n" % ("a" * 16))
          == ([{"source": "ADR-0001", "digest": "a" * 16, "outcome": "not-needed", "note": "it's ours"}], []), "ledger_single_quotes")
    check(parse_ledger(render_ledger(E).replace("\n", "\r\n")) == (E, []) and [x["kind"] for x in parse_ledger("applied:\r  - x")[1]] == ["ledger"],
          "ledger_crlf_is_read, and a bare carriage return is said")

    @part
    def part_1(tmp):
        init(tmp)
        commit(tmp, {"standards/data/STD-DATA-002-x.md": "---\nid: STD-DATA-002\ntype: standard\nstatus: active\n---\n# X\n",
                     "GLOSSARY.md": "# G\n", "radar/radar.yaml": "entries: []\n", "decisions/ADR-0002-y.md": "# ADR-0002: y\n"})
        path = os.path.join(tmp, LEDGER)

        def rec(entries, *extra, drop=None):
            fd, plan = tempfile.mkstemp(suffix=".json")
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(dict({"entries": entries}, **({"drop": drop} if drop is not None else {})), fh)
            try:
                return cli("--arch", tmp, "--record", plan, "--specs", tempfile.gettempdir(), *extra)
            finally:
                os.unlink(plan)

        ok = dict(E[0])
        code, out, err = rec([ok], "--check")
        check(code == 0 and not os.path.exists(path), "record_check_writes_nothing: %s" % err)
        code, out, err = rec([ok, dict(E[1], text="word " * 60)])
        got = parse_ledger(text(path))[0] if os.path.exists(path) else []
        check(code == 0 and [e["source"] for e in got] == [E[0]["source"], E[1]["source"]] and len(got[1]["text"]) <= SHOWN + 2
              and got[1]["text"].endswith(" …"), "record_writes_and_shortens: %s %r" % (err, got))
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(render_ledger(E[:2]).replace("applied:\n", "applied:\n  # kept by hand\n", 1))
        before = text(path)
        code, out, err = rec([dict(E[0], chapters=["radar/radar.yaml"]), E[2]])
        after = text(path)
        check(code == 0 and "# kept by hand" in after and [e["source"] for e in parse_ledger(after)[0]] == [e["source"] for e in E]
              and parse_ledger(after)[0][0]["chapters"] == ["radar/radar.yaml"]
              and after[after.index("  - source: \"ACME") if "  - source: \"ACME" in after else after.index("  - source: ACME"):]
              .startswith(before[before.index("  - source: ACME"):]), "record_replaces_same_item: %s\n%s" % (err, after))
        for why, e in (("applied with no chapters", {k: v for k, v in E[0].items() if k != "chapters"}),
                       ("a chapter nothing answers to", dict(E[0], chapters=["STD-NOPE-9"])),
                       ("not-needed with no reason", {k: v for k, v in E[1].items() if k != "note"}),
                       ("needs-adr with no ADR", {k: v for k, v in E[2].items() if k != "adr"}),
                       ("an unknown outcome", dict(E[0], outcome="maybe")),
                       ("a digest that is none", dict(E[0], digest="xyz")),
                       ("a source on two lines", dict(E[0], source="A\nB")),
                       ("an unknown field", dict(E[0], colour="red"))):
            code, _, err = rec([e])
            check(code == 2 and err.count("\n") == 1 and text(path) == after, "record_refuses: %s (%s %r)" % (why, code, err))
        gone = {"source": E[1]["source"], "digest": E[1]["digest"]}
        code, out, err = rec([], drop=[gone])
        left = parse_ledger(text(path))[0]
        check(code == 0 and [e["source"] for e in left] == [E[0]["source"], E[2]["source"]] and "# kept by hand" in text(path), "record_drops: %s %r" % (err, left))
        after = text(path)
        code, out, err = rec([], drop=[gone])
        check(code == 0 and out["dropped"] == 0 and text(path) == after, "record_drops_twice: %s" % err)
        for why, d in (("no digest", [{"source": "ADR-0007"}]), ("what it also writes", [{"source": E[0]["source"], "digest": E[0]["digest"]}])):
            code, _, err = rec([ok] if why.startswith("what") else [], drop=d)
            check(code == 2 and text(path) == after, "record_refuses_drop: %s" % why)
        check(rec([dict(E[2], adr="ADR-9999")])[0] == 2 and text(path) == after, "record_refuses: an ADR nothing answers to")
        for name, body in (("index.yaml", "artifacts:\n  - id: RADAR\n    path: radar/radar.yaml\n  - id: Data Radar\n"), ("catalog.yaml", "- {type: radar, id: 'RADAR'}\n- {id: \"Data Radar\"}\n"),
                           ("index.json", '{"artifacts": [{"path": "radar/radar.yaml", "id": "RADAR"}, {"id": "Data Radar"}]}\n')):
            with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
                fh.write(body)
            got = [rec([dict(E[0], chapters=[c])], "--check")[0] for c in ("RADAR", "Data Radar", "RADARS", "Data", "radar.yaml")]
            os.remove(os.path.join(tmp, name))
            check(got == [0, 0, 2, 2, 2], "record_takes_an_id_the_catalog_alone_gives: %s: %r" % (name, got))
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(broken)
        code, _, err = rec([ok])
        check(code == 2 and "line 2" in err and text(path) == broken, "record_refuses_broken_ledger: %s" % err)

    # --- the statements of a section
    sec = ("\nIntro paragraph,\nwrapped.\n\n- One bullet\n  that goes on.\n\n  And on.\n* Two\n1. Three\n\n| Interface | Kind |\n|---|:--|\n"
           "| list | new |\n| save | changed |\n\n### A heading\n\nBefore code:\n\n```\n- not a bullet\n```\n\nArchitecture governance: kb @ abc1234 (2026-01-01)\n")
    got = [t for _, t in statements(sec)]
    check(got == ["Intro paragraph, wrapped.", "One bullet that goes on. And on.", "Two", "Three", "| list | new |", "| save | changed |",
                  "Before code: ``` - not a bullet ```"], "statements_split: %r" % got)
    junk = "- One\n\n---\n\n<!-- a comment\n- not an item\nof three lines -->\n\n- Two <!-- inline --> here\n"
    check([t for _, t in statements(junk)] == ["One", "Two here"], "statements_skip_rules_and_comments: %r" % statements(junk))
    fenced = "## Contracts\n\n```yaml\n# a comment\n## and another\na: 1\n```\n\n- AFTER\n\n## Next\n\n- no\n"
    check([t for _, t in statements(_sections(fenced, ("Contracts",))["Contracts"][1])][-1:] == ["AFTER"], "a heading in a fence ends no section")
    def split(body):
        got = _sections("## Contracts\n\n%s\n\n## Edge cases & risks\n\n- LAST\n" % body, SECTIONS)
        return [t for _, t in statements(got["Contracts"][1])], [t for _, t in statements(got.get("Edge cases & risks", (0, ""))[1])]
    for why, body, want in (
            ("a fence on a list item's line", "- ```yaml\n  # a: 1\n  ```\n- after", ["```yaml # a: 1 ```", "after"]),
            ("a fence on a numbered item's line", "1. ```sh\n   # run\n   ```\n2. after", ["```sh # run ```", "after"]),
            ("an inline span that opens a line", "```GET /x``` answers 200.\n\n- after", ["```GET /x``` answers 200.", "after"]),
            ("four backticks round three", "Text\n\n````md\n```\n# x\n```\n````\n\n- after", ["Text ````md ``` # x ``` ````", "after"]),
            ("tildes inside backticks", "Text\n\n```\n~~~\n# x\n```\n\n- after", ["Text ``` ~~~ # x ```", "after"]),
            ("a fence never closed", "Text\n\n```\n# x", ["Text", "``` # x"]),
            ("a comment never closed", "Text\n\n<!-- x\n# y", ["Text", "<!-- x # y"]),
            ("a comment behind a heading", "- a\n\n### Sub <!-- so\n# far -->\n\n- b", ["a", "b"]),
            ("text after a comment", "<!-- why --> The api owns totals.\n\n- One\n  <!-- note -->\n  goes on", ["The api owns totals.", "One goes on"]),
            ("a comment's marks in inline code", "- write ``<!--`` first\n- between\n- and ``-->`` last", ["write ``<!--`` first", "between", "and ``-->`` last"]),
            ("a heading in a comment", "<!--\n## Contracts\n- no\n-->\n- yes", ["yes"])):
        got = split(body)
        check(got == (want, ["LAST"]), "fences and comments: %s: %r" % (why, got))
    lost = "## Contracts\n\n```yaml\na: 1\n\n## Edge cases & risks\n\n```yaml\nb: 2\n```\n"
    check(_unclosed(lost) == 3 and [t for _, t in statements(_sections(lost, SECTIONS)["Edge cases & risks"][1])] == ["```yaml b: 2 ```"] and _unclosed("```\n## Usage\n```\n") is None, "a fence that takes in a section's heading is known, and the section read: %r" % _unclosed(lost))
    check(_unclosed("## Contracts\n\n```md\n## Open questions\n```\n") == 4 and _unclosed("## Contracts\n\n<!--\n## Open questions\n-->\n") is None, "a section's heading in a closed block is known, and one commented out is none")
    check(_unclosed("a\n```\nb\n") == 2 and _unclosed("```\nb\n```\n") is None, "a fence never closed is known")
    check([n for n, _ in statements(sec)][:3] == [2, 5, 9], "statements_lines: %r" % [n for n, _ in statements(sec)])

    # --- collecting
    def rid(n, status="accepted", more="", rule=None):
        return ("---\nid: ACME-17-AD%d\ntitle: \"T%d\"\ntype: decision\nstatus: %s\nscope: prd\nprd: ACME-17\n%s---\n# ACME-17-AD%d: T%d\n\n"
                "**Binds:** all\n\n**Rule:** %s\n\n**Alternatives:** none\n\n## Applied in\n\nNone.\n" % (n, n, status, more, n, n, rule or "rule %d." % n))

    def adr(n, status, decision, more=""):
        return ("---\nid: ADR-%04d\ntitle: A%d\ntype: decision\nstatus: %s\n%s---\n# ADR-%04d: A%d\n\n## Context\n\nWhy.\n\n## Decision\n\n%s\n\n"
                "## Consequences\n\nSome.\n" % (n, n, status, more, n, n, decision))
    ARD_AT = "specifications/PRD-ACME-17-x/ard.md"
    ARD = ("---\nkind: ard\nkey: ACME-17\n---\n# ARD\n\n## Context\n\n- never read\n\n## Architecture decisions\n\n"
           + "".join("### [AD#%d]: T%d\n\n**Rule:** rule %d.\n\n%s" % (n, n, n, "**Superseded by:** [AD#1]\n\n" if n == 7 else "") for n in range(1, 9)) +
           "## Contracts\n\n| AD | Interface |\n|---|---|\n| [AD#1] | lists use a cursor |\n\n## Stack & invariants\n\n"
           "Architecture governance: kb @ abc1234 (2026-01-01)\n\n- Times are UTC.\n\n## Edge cases & risks\n\n- A retry may arrive twice.\n\n"
           "## Cross-repo / component approach\n\n- The api owns totals.\n\n## Open questions\n\n"
           "- [ ] Architecture review — [STD-API-002 Lists](standards/api/STD-API-002-l.md): the export has no page size\n"
           "- No checkbox — [ADR-0001 A1](decisions/ADR-0001-a.md): departs, needs a review\n- [ ] radar: Redis not listed\n"
           "- [x] Settled — [STD-API-002 Lists](standards/api/STD-API-002-l.md): done\n"
           "- [ ] See [ACME-17-AD3 T3](../../architecture/decisions/ACME-17-AD3.md)\n- [ ] A plain question\n\n## Deferred\n\n- never read\n")
    RECS = {1: rid(1), 2: rid(2, more="promotion: declined\npromotion_note: ours\n"), 3: rid(3, more="promotion: rejected\npromoted_to: ADR-0009\n"),
            4: rid(4, more="promotion: proposed\npromoted_to: ADR-0002\n"), 5: rid(5, more="promotion: accepted\npromoted_to: ADR-0001\n"),
            6: rid(6, more="promotion: covered\npromoted_to: STD-API-002\n"), 7: rid(7, "superseded", "superseded_by: ACME-17-AD1\n")}
    SPECS = dict({ARD_AT: ARD, "architecture/index.yaml": "artifacts: []\n"},
                 **{"architecture/decisions/ACME-17-AD%d.md" % n: b for n, b in RECS.items()})
    ARCH = {"decisions/ADR-0001-a.md": adr(1, "accepted", "Everything is versioned."), "decisions/ADR-0002-b.md": adr(2, "proposed", "Not yet."),
            "decisions/README.md": "# ADRs\n\nADR-0001\n", "index.yaml": "artifacts: [] # ACME-17-AD1\n", "tests/test_x.py": "# ACME-17-AD1\n",
            "standards/api/STD-API-002-l.md": "---\nid: STD-API-002\ntype: standard\nstatus: active\n---\n# Lists\n\n- Page (ACME-17-AD2).\n",
            "GLOSSARY.md": "# G\n", "CONTRIBUTING.md": "Write `docs: propose ADR-0001 ...`, citing ACME-17-AD7.\n", "README.md": "ADR-0001\n",
            "templates/ADR-template.md": "Origin: ACME-17-AD1\n"}

    @part
    def part_2(tmp):
        sp, ar = os.path.join(tmp, "specs"), os.path.join(tmp, "arch")
        os.mkdir(sp), os.mkdir(ar), init(sp), init(ar)
        commit(sp, SPECS), commit(ar, ARCH)

        def run():
            code, out, err = cli("--specs", sp, "--specs-ref", "main", "--arch", ar, "--arch-ref", "main", "--collect")
            if out is None:
                failures.append("collect did not run: %s" % err)
            return out or dict.fromkeys(("items", "stale_citations", "waiting", "unharvested", "pending", "orphans", "problems"), [])

        def keys(out):
            return [(i["kind"], i["source"]) for i in out["items"]]

        out = run()
        want = [("adr", "ADR-0001"), ("record", "ACME-17-AD1"), ("record", "ACME-17-AD2"), ("statement", "ACME-17 ARD § Contracts"),
                ("statement", "ACME-17 ARD § Cross-repo / component approach"), ("statement", "ACME-17 ARD § Edge cases & risks"),
                ("statement", "ACME-17 ARD § Stack & invariants"), ("review", "ACME-17 ARD review"), ("review", "ACME-17 ARD review"),
                ("review", "ACME-17 ARD review")]
        check(sorted(keys(out)) == sorted(want) and [i["n"] for i in out["items"]] == list(range(1, 11)), "items_by_source: %r" % keys(out))
        by = {i["source"]: i for i in out["items"]}
        check(by.get("ADR-0001", {}).get("text") == "A1 — Everything is versioned." and by.get("ACME-17-AD1", {}).get("text") == "T1 — rule 1."
              and by.get("ACME-17 ARD § Stack & invariants", {}).get("text") == "Times are UTC.", "item_texts: %r" % by)
        check([w["id"] for w in out["waiting"]] == ["ACME-17-AD4"], "waiting: %r" % out["waiting"])
        check([i["text"][:12] for i in out["items"] if i["kind"] == "review"] == ["Architecture", "No checkbox ", "radar: Redis"],
              "reviews_open_only: %r" % [i["text"] for i in out["items"] if i["kind"] == "review"])
        check(out["unharvested"] == [{"file": ARD_AT, "ids": ["ACME-17-AD8"], "changed": []}], "unharvested: %r" % out["unharvested"])
        check(out.get("ledger") == "none" and out.get("done") == 0 and out["problems"] == [], "no_ledger: %r" % out["problems"])
        line = SPECS[ARD_AT].split("\n").index("- Times are UTC.") + 1
        check(by.get("ACME-17 ARD § Stack & invariants", {}).get("line") == line, "item_line")
        check(by.get("ACME-17-AD2", {}).get("cited_in") == ["standards/api/STD-API-002-l.md"]
              and by.get("ACME-17-AD1", {}).get("cited_in") == [] and by.get("ADR-0001", {}).get("cited_in") == [],
              "cited_in leaves out the catalog, the tests, the ADR folder and what only explains the repository: %r" % by.get("ADR-0001"))
        check([(c["id"], c["path"]) for c in out["stale_citations"]] == [("ACME-17-AD7", "CONTRIBUTING.md")], "stale_citation in a guide: %r" % out["stale_citations"])

        # every spelling of a citation, and a dead one
        commit(ar, {"GLOSSARY.md": "# G\n\n| a | ACME-17 ARD [AD#5] [AD#1] | x |\n| b | ACME-17 ARD § Contracts | ADR-0001. |\n| c | ACME-17-AD7, ACME-17-AD12 | |\n"})
        out = run()
        by = {i["source"]: i for i in out["items"]}
        check(all(by.get(k, {}).get("cited_in") == ["GLOSSARY.md"] for k in ("ACME-17-AD1", "ACME-17 ARD § Contracts", "ADR-0001")),
              "cited_in_forms: %r" % {k: v.get("cited_in") for k, v in by.items()})
        check(out["stale_citations"] [1:] == [{"id": "ACME-17-AD7", "status": "superseded", "successor": "ACME-17-AD1", "path": "GLOSSARY.md", "line": 5,
                                                "source": "citation of ACME-17-AD7 in GLOSSARY.md", "text": "| c | ACME-17-AD7, ACME-17-AD12 | |",
                                                "entries": [], "digest": digest("| c | ACME-17-AD7, ACME-17-AD12 | |"), "lines": [5]}], "stale_citation: %r" % out["stale_citations"])
        commit(sp, {"architecture/decisions/ACME-17-AD7.md": rid(7, "withdrawn")})
        check([(c["status"], c["successor"]) for c in run()["stale_citations"]] == [("withdrawn", None)] * 2, "stale_citation withdrawn")

        # a ledger: what is done stays done, moved and wrapped text too; what was edited comes back with what it was
        out = run()
        done = [{"source": i["source"], "digest": i["digest"], "text": i["text"], "outcome": "not-needed", "note": "n"} for i in out["items"]]
        for e in done:
            if e["source"].endswith("§ Contracts"):
                e.update(outcome="applied", chapters=["GLOSSARY"])
                del e["note"]
        plan = os.path.join(tmp, "plan.json")
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"entries": done}, fh)
        code, _, err = cli("--arch", ar, "--record", plan, "--specs", sp)
        commit(ar, {})
        out = run()
        check(code == 0 and out["items"] == [] and out.get("done") == 10 and out.get("ledger") == "read", "all_done: %s %r" % (err, keys(out)))
        moved = ARD.replace("- Times are UTC.\n", "- New one.\n- Times\n  are UTC.\n").replace("- A retry may arrive twice.", "- A retry may arrive three times.")
        commit(sp, {ARD_AT: moved})
        out = run()
        check([i["text"] for i in out["items"]] == ["New one.", "A retry may arrive three times."], "statement_moved_or_wrapped_is_done: %r" % keys(out))
        prior = {i["text"]: i["prior"] for i in out["items"]}
        check((prior.get("A retry may arrive three times.") or {}).get("text") == "A retry may arrive twice." and prior.get("New one.") is None,
              "statement_edited_is_new: %r" % prior)
        commit(sp, {"architecture/decisions/ACME-17-AD1.md": rid(1, rule="rule 1, stricter."), ARD_AT: moved.replace("rule 1.", "rule 1, stricter.")})
        check(("record", "ACME-17-AD1") in keys(run()), "record_changed_is_new")
        commit(sp, {"architecture/decisions/ACME-17-AD1.md": rid(1), ARD_AT: moved})
        commit(sp, {ARD_AT: moved.replace("| [AD#1] | lists use a cursor |\n", "")})
        out = run()
        check([(o["source"], o["chapters"]) for o in out["orphans"]] == [("ACME-17 ARD § Contracts", ["GLOSSARY"])], "orphans: %r" % out["orphans"])
        # what replaced an entry drops it: the old text is no orphan, and back again it is new
        keep = text(os.path.join(ar, LEDGER))
        lists = moved.replace("lists use a cursor", "lists use a cursor of 50")
        commit(sp, {ARD_AT: lists})
        got = [i for i in run()["items"] if i["source"].endswith("§ Contracts")]
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"entries": [{"source": i["source"], "digest": i["digest"], "text": i["text"], "outcome": "applied", "chapters": ["GLOSSARY"]} for i in got],
                       "drop": [{"source": i["prior"]["source"], "digest": i["prior"]["digest"]} for i in got if i["prior"]]}, fh)
        code, _, err = cli("--arch", ar, "--record", plan, "--specs", sp)
        commit(ar, {})
        out = run()
        check(code == 0 and len(got) == 1 and out["orphans"] == [] and not [i for i in out["items"] if i["source"].endswith("§ Contracts")],
              "replaced_is_no_orphan: %s %r" % (err, out["orphans"]))
        commit(sp, {ARD_AT: moved})
        check([i["text"] for i in run()["items"] if i["source"].endswith("§ Contracts")] == ["| [AD#1] | lists use a cursor |"], "reverted_text_is_new")
        commit(ar, {LEDGER: keep, "GLOSSARY.md": "# G\n\n| c | ACME-17-AD7, ACME-17-AD12 | |\n"})
        commit(sp, {ARD_AT: moved.replace("| [AD#1] | lists use a cursor |\n", "")})
        check([(o["source"], o["chapters"]) for o in run()["orphans"]] == [("ACME-17 ARD § Contracts", ["GLOSSARY"])],
              "an orphan whose section no chapter cites is still one: the ledger names the chapter")
        c = run()["stale_citations"][-1]
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"entries": [{"source": c["source"], "digest": c["digest"], "text": c["text"], "outcome": "not-needed", "note": "history"}]}, fh)
        code, _, err = cli("--arch", ar, "--record", plan, "--specs", sp)
        commit(ar, {"CHANGELOG.md": "- ACME-17-AD7 replaced\n"})
        check(code == 0 and [x["path"] for x in run()["stale_citations"]] == ["CONTRIBUTING.md"], "a dead citation kept on purpose is settled; a changelog is history: %s" % err)

        # a ledger a person broke is said, never read as empty in silence
        good = text(os.path.join(ar, LEDGER)) if os.path.exists(os.path.join(ar, LEDGER)) else HEADER
        commit(ar, {LEDGER: good.replace("    outcome: not-needed\n", "    outcome: perhaps\n", 1)})
        out = run()
        check([p["kind"] for p in out["problems"]] == ["ledger"], "ledger_problem_is_reported: %r" % out["problems"])
        commit(ar, {LEDGER: good})

        # an earlier run's branch
        more = good + "  - source: ADR-0009\n    digest: %s\n    outcome: not-needed\n    note: n\n" % ("9" * 16)
        git(ar, "switch", "-q", "-c", "docs/apply-1")
        commit(ar, {LEDGER: more})
        git(ar, "switch", "-q", "main")
        check(run()["pending"] == ["docs/apply-1"], "pending_branch")
        git(ar, "switch", "-q", "-c", "other")
        commit(ar, {"GLOSSARY.md": "# other\n"})
        git(ar, "switch", "-q", "main")
        check(run()["pending"] == ["docs/apply-1"], "pending_branch: one that touches no ledger is not")
        for ref in ("feat/gone", "pr/7", "docs/there"):  # origin's as this clone holds them, of which origin has one still
            git(ar, "update-ref", "refs/remotes/origin/" + ref, "docs/apply-1")
        heads = os.path.join(os.path.dirname(plan), "heads.txt")
        with open(heads, "w", encoding="utf-8") as fh:
            fh.write("%s\trefs/heads/docs/there\n%s\trefs/heads/main\n" % ("1" * 40, "2" * 40))
        got = [(cli("--specs", sp, "--specs-ref", "main", "--arch", ar, "--arch-ref", "main", "--collect", *more_)[1] or {}).get("pending") for more_ in ((), ("--origin-heads", heads))]
        check(got == [["docs/apply-1", "origin/docs/there", "origin/feat/gone", "origin/pr/7"], ["docs/apply-1", "origin/docs/there"]], "pending_branch: with what origin says it has, a ref of a branch it has no more waits for nobody: %r" % got)
        check(cli("--specs", sp, "--specs-ref", "main", "--arch", ar, "--arch-ref", "main", "--collect", "--origin-heads", heads + "x")[0] == 2, "pending_branch: a list that cannot be read stops the call")
        with open(heads, "w", encoding="utf-8") as fh:
            fh.write("fatal: could not read from remote repository\n")
        check(cli("--specs", sp, "--specs-ref", "main", "--arch", ar, "--arch-ref", "main", "--collect", "--origin-heads", heads)[0] == 2, "pending_branch: a list that is none stops the call")
        for ref in ("feat/gone", "pr/7", "docs/there"):
            git(ar, "update-ref", "-d", "refs/remotes/origin/" + ref)
        commit(ar, {LEDGER: more + "  - source: ADR-0008\n    digest: %s\n    outcome: not-needed\n    note: n\n" % ("8" * 16)}, "squashed")
        check(run()["pending"] == [], "pending_branch: squash-merged")

        git(ar, "switch", "-q", "-c", "old", "main")
        commit(ar, {"GLOSSARY.md": "# old\n"})
        git(ar, "switch", "-q", "main")
        commit(ar, {LEDGER: "\n".join(more.split("\n")[:-5]) + "\n"}, "an entry taken out, to be asked again")
        check(run()["pending"] == [], "pending_branch: one cut before an entry was taken out holds nothing new: %r" % run()["pending"])

        commit(ar, {LEDGER: more}, "squash of docs/apply-1")
        commit(ar, {LEDGER: good}, "a later run drops its entry")
        check(run()["pending"] == [], "pending_branch: landed once, dropped since: %r" % run()["pending"])
        git(ar, "switch", "-q", "-c", "docs/apply-2")
        commit(ar, {LEDGER: more.replace("9" * 16, "7" * 16)})
        git(ar, "switch", "-q", "main")
        git(ar, "merge", "-q", "-s", "ours", "-m", "its ledger left out", "docs/apply-2")
        check(run()["pending"] == [], "pending_branch: merged with its ledger left out: %r" % run()["pending"])
        commit(ar, {"docs/adr/template.md": "# T\n\nStatus: <status>\n", "templates/x.md": "x\n"})
        commit(sp, {ARD_AT: moved + "\n```\nnever closed\n"})
        check([(x["kind"], x["file"]) for x in run()["problems"]] == [("unparseable", ARD_AT)], "an open fence is said once, an ADR template is not: %r" % run()["problems"])

        # no team knowledge base
        commit(sp, dict({p: None for p in SPECS if p.startswith("architecture/")}))
        out = run()
        check(out.get("team") is False and [u["ids"] for u in out["unharvested"]] == [["ACME-17-AD%d" % n for n in range(1, 9)]] and [p for p in out["problems"] if p["kind"] not in ("ledger", "unparseable")] == [], "no_team_kb: %r" % out["problems"])
        code, _, err = cli("--specs", sp, "--specs-ref", "nope", "--arch", ar, "--arch-ref", "main", "--collect")
        check(code == 2 and err.count("\n") == 1, "bad_ref")

    # --- where an architecture repository keeps things
    @part
    def part_3(tmp):
        sp, ar = os.path.join(tmp, "specs"), os.path.join(tmp, "arch")
        os.mkdir(sp), os.mkdir(ar), init(sp), init(ar)
        git(ar, "remote", "set-url", "origin", "git@h:o/r.git")
        q = ("- [ ] see the [security questionnaire](https://h/form)\n- [ ] see [their rule](https://h/o/other/blob/main/docs/standards/lists.md)\n- [ ] departs from [ADR-0002-b B](x.md)\n- [ ] and from [PAT-001-outbox Outbox](https://h/o/r/blob/%s/patterns/PAT-001-outbox.md)\n"
             "- [ ] and [our list rule](https://h/o/r/-/blob/main/standards/lists.md#x)\n" % ("a" * 40))
        commit(sp, {ARD_AT: "---\nkey: ACME-17\n---\n# A\n\n## Architecture decisions\n\n### [AD#1]: T\n\nno rule\n\n## Open questions\n\n```\n# c\n```\n\n" + q,
                    "architecture/decisions/ACME-17-AD9.md": rid(9)})
        commit(ar, {"decisions/README.md": "# none here\n", "docs/adr/api/ADR-0002-b.md": "# ADR-0002: B\n\n## Status\n\nAccepted\n\n## Decision\n\nDo:\n\n```sh\n# run it\n```\n\nand NEVER y.\n",
                    "docs/adr/0003-c.md": "# C\n\nStatus: Implemented\n\n## Decision\n\nZ.\n", "patterns/PAT-001-outbox.md": "# Outbox\n", "standards/lists.md": "# Lists\n\nAB-17 ARD § Contracts\n", "principles/security.md": "# S\n", "docs/adr/ADR-0012-one-invoice-template.md": "# ADR-0012: I\n\nStatus: Accepted\n\n## Decision\n\nOne template.\n",
                    LEDGER: render_ledger([{"source": "ACME-17 ARD review", "digest": "e" * 16, "text": "t", "outcome": "needs-adr", "adr": "ADR-0002-b"}])})
        check((cli("--arch", ar, "--arch-ref", "main", "--needs-adr")[1] or {}).get("entries") == [{"adr": "ADR-0002", "source": "ACME-17 ARD review", "text": "t", "path": None, "line": None}],
              "needs_adr_by_stem")
        code, out, err = cli("--specs", sp, "--specs-ref", "main", "--arch", ar, "--arch-ref", "main", "--collect")
        out = out or dict.fromkeys(("items", "problems", "unharvested"), [])
        check([(i["source"], i["text"][-12:]) for i in out["items"] if i["kind"] == "adr"] == [("ADR-0002", "and NEVER y."), ("ADR-0012", "ne template.")], "adrs_in_any_folder: %s %r" % (err, out["items"]))
        check([x["kind"] for x in out["problems"] if x["file"].startswith("docs/adr")] == ["unknown-status"], "adr_status_unknown_is_said: %r" % out["problems"])
        check(len([i for i in out["items"] if i["kind"] == "review"]) == 3, "reviews_by_stem_and_by_path: %r" % [i["text"] for i in out["items"] if i["kind"] == "review"])
        known = _organisation(ar, H.resolve(ar, "main"), H.list_files(ar, "main"))[1]
        for want, word, to in ((True, "ADR-0002", "https://h/O/R/blob/main/docs/adr/api/ADR-0002-b.md"), (True, "ADR-0002", "https://h/old/r/blob/main/docs/adr/api/ADR-0002-b.md"),
                               (False, "ADR-0002", "https://h/other/x/blob/main/ADR-0002-theirs.md"), (True, "our", "../arch/standards/lists.md#x"), (True, "our", "./standards/lists.md"),
                               (True, "our", "https://h/o/r/blob/feat/x/standards/lists.md"), (True, "the", "../radar/radar.yaml"), (False, "security", "https://h/form")):
            check(_names_artifact(word, to, known) is want, "names_artifact: %s %s" % (word, to))
        check(out["unharvested"] == [], "unharvested leaves out what a harvest cannot record")
    check(_citations([("a.md", "AB-17 ARD § Contracts")], {}, {"B-17"}) == {}, "a key is matched whole")

    # --- the two reads other commands make
    @part
    def part_4(tmp):
        ar = os.path.join(tmp, "arch")
        os.mkdir(ar), init(ar), commit(ar, ARCH)
        ard = os.path.join(tmp, "ard.md")
        with open(ard, "w", encoding="utf-8") as fh:
            fh.write(ARD)
        code, out, err = cli("--arch", ar, "--arch-ref", "main", "--reviews", ard)
        found = (out or {}).get("reviews", [])
        check(code == 0 and [r["outcome"] for r in found] == [None] * 3 and out["ledger"] == "none", "reviews_with_no_ledger: %s %r" % (err, out))
        led = [{"source": "ACME-17 ARD review", "digest": digest(found[0]["text"]) if found else "0" * 16, "outcome": "applied", "chapters": ["STD-API-002"]},
               {"source": "ACME-17 ARD review", "digest": digest(found[1]["text"]) if found else "1" * 16, "outcome": "needs-adr", "adr": "ADR-0001", "text": "departs"},
               {"source": "ACME-18 ARD review", "digest": "2" * 16, "outcome": "needs-adr", "adr": "ADR-0002", "text": "not accepted"}]
        commit(ar, {LEDGER: render_ledger(led)})
        code, out, err = cli("--arch", ar, "--arch-ref", "main", "--reviews", ard)
        found = (out or {}).get("reviews", [])
        check([(r["outcome"], r["chapters"], r["adr"]) for r in found]
              == [("applied", ["STD-API-002"], None), ("needs-adr", None, "ADR-0001"), (None, None, None)]
              and [r["adr_live"] for r in found] == [None, True, None]
              and [ARD.split("\n")[r["line"] - 1][:6] for r in found] == ["- [ ] ", "- No c", "- [ ] "], "reviews_with_outcomes: %s %r" % (err, found))
        code, out, err = cli("--arch", ar, "--arch-ref", "main", "--needs-adr")
        check(out == {"entries": [{"adr": "ADR-0001", "source": "ACME-17 ARD review", "text": "departs", "path": None, "line": None}], "problems": []},
              "needs_adr_live_only: %s %r" % (err, out))
        commit(ar, {"decisions/ADR-0001-a.md": adr(1, "superseded", "Everything is versioned.", "superseded_by: ADR-0003\n")})
        got = (cli("--arch", ar, "--arch-ref", "main", "--reviews", ard)[1] or {}).get("reviews", [{}, {}])
        check([(r.get("adr_live"), r.get("successor")) for r in got][1:2] == [(False, "ADR-0003")], "reviews_whose_adr_was_superseded: %r" % got)
        commit(ar, {"decisions/ADR-0001-a.md": ARCH["decisions/ADR-0001-a.md"]})
        area = os.path.join(tmp, "ard-billing.md")
        with open(area, "w", encoding="utf-8") as fh:
            fh.write(ARD)
        commit(ar, {LEDGER: render_ledger([dict(led[0], source="ACME-17-billing ARD review")])})
        check([r["outcome"] for r in (cli("--arch", ar, "--arch-ref", "main", "--reviews", area)[1] or {}).get("reviews", [])][:1] == ["applied"],
              "reviews_of_an_area_ard")
        nokey = os.path.join(tmp, "ard-nokey.md")
        with open(nokey, "w", encoding="utf-8") as fh:
            fh.write(ARD.replace("key: ACME-17\n", ""))
        check(cli("--arch", ar, "--arch-ref", "main", "--reviews", nokey)[0] == 2, "reviews_of_an_ard_with_no_key")

    # --- a decision's whole life, from acceptance to what replaces or withdraws it
    class World:
        def __init__(self, tmp, name, specs, arch):
            self.sp, self.ar = os.path.join(tmp, name + "-s"), os.path.join(tmp, name + "-a")
            for d, files in ((self.sp, specs), (self.ar, arch)):
                os.mkdir(d), init(d), commit(d, files)

        def out(self):
            code, out, err = cli("--specs", self.sp, "--specs-ref", "main", "--arch", self.ar, "--arch-ref", "main", "--collect")
            if out is None:
                failures.append("collect did not run: %s" % err)
            return out or dict(dict.fromkeys(("items", "stale_citations", "waiting", "unharvested", "pending", "orphans", "problems"), []), done=0)

        def record(self, entries, drop=(), land=True):
            plan = os.path.join(self.sp + ".json")
            with open(plan, "w", encoding="utf-8") as fh:
                json.dump({"entries": entries, "drop": list(drop)}, fh)
            code, _, err = cli("--arch", self.ar, "--record", plan, "--specs", self.sp)
            if land:
                commit(self.ar, {})
            return code, err

        def needs(self, *more):
            return (cli("--arch", self.ar, "--arch-ref", "main", "--needs-adr", *more)[1] or {}).get("entries")

    def ent(i, outcome, **more):
        return dict({"source": i["source"], "digest": i["digest"], "text": i["text"], "outcome": outcome}, **more)

    def doc(*sections, key="ACME-17"):
        return "---\nkey: %s\n---\n# A\n\n%s" % (key, "\n".join("## %s\n\n%s\n" % x for x in sections))

    DEC = ("Architecture decisions", "### [AD#1]: T1\n\n**Rule:** rule 1.\n")
    KB = {"architecture/index.yaml": "artifacts: []\n", "architecture/decisions/ACME-17-AD1.md": rid(1)}
    @part
    def part_5(tmp):
        # an ADR asked for comes back once it is there, once it is turned down, and never while it is open
        w = World(tmp, "wait", dict({ARD_AT: doc(DEC, ("Contracts", "- Stmt."))}, **KB),
                  {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old."), "decisions/ADR-0002-b.md": adr(2, "accepted", "New.")})
        held = [i for i in w.out()["items"] if i["source"] != "ADR-0001"]
        w.record([ent(i, "needs-adr", adr="ADR-0001") for i in held] + [ent(i, "not-needed", note="n") for i in w.out()["items"] if i["source"] == "ADR-0001"])
        check(len(held) == 3 and w.out()["items"] == [] and len(w.needs() or []) == 3, "needs-adr waits while its ADR stands: %r" % w.out()["items"])
        commit(w.ar, {"decisions/ADR-0003-c.md": adr(3, "rejected", "No.").replace("## Context", "Proposes to supersede: ADR-0001\n\n## Context")})
        got = w.out()["items"]
        check(sorted(i["source"] for i in got) == ["ACME-17 ARD § Contracts", "ACME-17-AD1", "ADR-0002"]
              and all(i.get("waited_for") == {"adr": "ADR-0001", "status": "accepted", "successor": None, "rejected": ["ADR-0003"]} for i in got)
              and w.needs() == [], "an ADR asked for and turned down brings its items back: %r %r" % (got, w.needs()))
        w.record([ent(i, "needs-adr", adr="ADR-0001", note="again, another way than ADR-0003") for i in got])
        check(w.out()["items"] == [] and len(w.needs() or []) == 3, "asked for again, naming what was turned down, it waits again: %r" % w.out()["items"])
        commit(w.ar, {"decisions/ADR-0001-a.md": adr(1, "superseded", "Old.", "superseded_by: ADR-0004\n"), "decisions/ADR-0004-d.md": adr(4, "accepted", "Now.")})
        got = [i for i in w.out()["items"] if i["source"] != "ADR-0004"]
        check(len(got) == 3 and all((i.get("waited_for") or {}).get("successor") == "ADR-0004" for i in got) and w.needs() == [],
              "once the ADR is superseded every item that waited comes back: %r" % got)
        commit(w.ar, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old."), "decisions/ADR-0004-d.md": adr(4, "accepted", "Now.", "supersedes: ADR-0001\n")})
        out = w.out()
        check(len([i for i in out["items"] if i.get("waited_for")]) == 3 and "ADR-0001" not in [i["source"] for i in out["items"]] and w.needs() == []
              and [p["kind"] for p in out["problems"]] == ["not-updated"], "superseded by an accepted ADR, whatever its own status still says: %r" % out["problems"])

    @part
    def part_6(tmp):
        # turned down before anybody asked: the request stands, and is passed on
        w = World(tmp, "before", {ARD_AT: doc(("Contracts", "- Stmt."))}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old."),
                  "decisions/ADR-0003-c.md": adr(3, "rejected", "No.").replace("## Context", "Proposes to supersede: ADR-0001\n\n## Context"), "GLOSSARY.md": "# G\n"})
        i = next(i for i in w.out()["items"] if i["kind"] == "statement")
        w.record([ent(i, "needs-adr", adr="ADR-1")])
        got = parse_ledger(text(os.path.join(w.ar, LEDGER)))[0][0]
        check(got["adr"] == "ADR-0001" and "ADR-0003" in got.get("note", "") and [x["source"] for x in w.out()["items"]] == ["ADR-0001"] and len(w.needs() or []) == 1,
              "an ADR turned down before the request is in its note: %r" % got)
        for bad in ("GLOSSARY", "GLOSSARY.md", "decisions", "ADR-0009"):
            check(w.record([ent(i, "needs-adr", adr=bad)], land=False)[0] == 2, "an adr that is none: %s" % bad)
        # a request whose decision is gone is asked for no longer; one that moved is
        commit(w.sp, {ARD_AT: doc(("Edge cases & risks", "- Stmt."))})
        got = w.needs("--specs", w.sp, "--specs-ref", "main") or [{}]
        check([(e.get("text"), e.get("path")) for e in got] == [("Stmt.", ARD_AT)], "a request that moved is whole: %r" % got)
        commit(w.ar, {"decisions/ADR-0001-a.md": adr(1, "superseded", "Old.")})
        check([(x["waited_for"] or {}).get("adr") for x in w.out()["items"] if x["kind"] == "statement"] == ["ADR-0001"], "one that moved comes back with what it waited for")
        commit(w.ar, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
        commit(w.sp, {ARD_AT: doc(("Edge cases & risks", "- Another."))})
        check(w.needs("--specs", w.sp, "--specs-ref", "main") == [] and len(w.needs() or []) == 1, "a request whose decision is gone is dropped where the specs can be read")
        ard = os.path.join(tmp, "ard.md")
        q = "- [ ] from [ADR-0001 A](decisions/ADR-0001-a.md): x"
        with open(ard, "w", encoding="utf-8") as fh:
            fh.write(doc(("Open questions", q + "\n- [ ] radar: Redis not listed\n")))
        commit(w.ar, {LEDGER: render_ledger([{"source": "ACME-17 ARD review", "digest": digest(t), "outcome": "needs-adr", "adr": a} for t, a in ((q[6:], "ADR-0001"), ("radar: Redis not listed", "ADR-0077"))])})
        got = (cli("--arch", w.ar, "--arch-ref", "main", "--reviews", ard)[1] or {}).get("reviews", [])
        check([(r["adr_live"], r["rejected"]) for r in got] == [(True, ["ADR-0003"]), (False, [])], "reviews say what was turned down, and that an ADR is gone: %r" % got)

    @part
    def part_7(tmp):
        # which ADR replaces which
        def both(new, old="Status: Accepted", first="0001-a.md", second="0002-b.md"):
            w = World(tmp, "sup%d" % len(os.listdir(tmp)), {ARD_AT: doc(("Contracts", "- Stmt."))}, {
                "docs/adr/" + first: "# A\n\n%s\n\n## Decision\n\nOld.\n" % old, "docs/adr/" + second: "%s\n\n## Decision\n\nNew.\n" % new, "standards/a.md": "# A\n\nExports are signed (ADR-0001).\n"})
            out = w.out()
            return [i["source"] for i in out["items"] if i["kind"] == "adr"], [(c["id"], c["successor"]) for c in out["stale_citations"]], [p["kind"] for p in out["problems"] if p["kind"] != "unparseable"]
        gone = (["0002-b"], [("0001-a", "0002-b")], ["not-updated"])
        for new in ("---\nsupersedes: 0001\n---\n# B\n\nStatus: Accepted", '---\nsupersedes: ["0001"]\n---\n# B\n\nStatus: Accepted', "---\nsupersedes: [ADR-0001 A](0001-a.md)\n---\n# B\n\nStatus: Accepted",
                    "# B\n\n## Status\n\nAccepted\n\nSupersedes [1. A](0001-a.md)"):
            check(both(new) == gone, "supersedes, whole: %r: %r" % (new, both(new)))
        check(both("# B\n\nStatus: Accepted", "Status: Accepted (superseded by ADR-0002)") == gone, "said beside an accepted status")
        for part in ("ADR-0001 (section 3 only)", "partially ADR-0001", "ADR-0001 § Retention", "none; amends ADR-0001"):
            got = both('---\nsupersedes: "%s"\n---\n# B\n\nStatus: Accepted' % part)
            check(got == (["0001-a", "0002-b"], [], ["partly-superseded"]), "supersedes in part leaves it live, and is said: %s: %r" % (part, got))
        for n, value in enumerate(("ADR-0001, 0003", "0001, ADR-0003", "0001 and ADR-0003", "0001 and 0003")):
            out = World(tmp, "mixed%d" % n, {ARD_AT: doc(DEC)}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "A."), "decisions/ADR-0002-b.md": adr(2, "accepted", "B.", 'supersedes: "%s"\n' % value), "decisions/ADR-0003-c.md": adr(3, "accepted", "C.")}).out()
            check([i["source"] for i in out["items"] if i["kind"] == "adr"] == ["ADR-0002"] and [p["kind"] for p in out["problems"]] == ["not-updated"] * 2, "a list in two forms: %r" % out["problems"])
        for new in ("supersedes: ADR 0001", "supersedes: ADR 1", 'supersedes: "#1"', "supersedes: adr-0001", "supersedes: 0001-a.md", "supersedes: docs/adr/0001-a.md", "supersedes: [ADR 1]", 'supersedes: "0001 A"'):
            check(both("---\n%s\n---\n# B\n\nStatus: Accepted" % new) == gone, "written another way: %s: %r" % (new, both("---\n%s\n---\n# B\n\nStatus: Accepted" % new)))
        for new in ("Accepted, supersedes ADR-0001", "Accepted (supersedes [1. A](0001-a.md))"):
            check(both("# B\n\nStatus: " + new) == gone, "on the status's own line: %s: %r" % (new, both("# B\n\nStatus: " + new)))
        got = both("# B\n\nStatus: Accepted", "Status: Accepted, superseded by ADR 0002")
        check(got == gone, "ADR 0002, in words: %r" % (got,))
        for old in ('"ADR-0002 (retention only)"', '"ADR-0002, in part"', '"none yet; ADR-0002 is proposed for it"'):
            got = both("# B\n\nStatus: Accepted", "X", first="0001-a.md")[0], World(tmp, "fm%d" % len(os.listdir(tmp)), {ARD_AT: doc(DEC)}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.", "superseded_by: %s\n" % old), "decisions/ADR-0002-b.md": adr(2, "accepted", "B.")}).out()
            check([i["source"] for i in got[1]["items"] if i["kind"] == "adr"] == ["ADR-0001", "ADR-0002"] and [p["kind"] for p in got[1]["problems"]] == ["partly-superseded"], "superseded_by, in part: %s: %r" % (old, got[1]["problems"]))
        for value, kinds in (("supersedes: ADR-0077\n", ["unknown-adr"]), ("supersedes: none\n", []), ("supersedes: []\n", []), ("superseded_by: the new one\n", ["unknown-adr"]), ("superseded_by: null\n", [])):
            got = World(tmp, "no%d" % len(os.listdir(tmp)), {ARD_AT: doc(DEC)}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.", value)}).out()["problems"]
            check([p["kind"] for p in got] == kinds, "a value that names no ADR here is said: %r: %r" % (value, got))
        for part in ('"[ADR-0001 A](0001-a.md) in part"', '"ADR-0001, in part"', '"ADR-0001, retention only"', '"ADR-0001, section 3"'):
            got = both("---\nsupersedes: %s\n---\n# B\n\nStatus: Accepted" % part)
            check(got[0] == ["0001-a", "0002-b"] and got[2] == ["partly-superseded"], "in part, however it is written: %s: %r" % (part, got))
        check(both("# B\n\n## Status\n\nAccepted\n\nSupersedes [1. A](0001-a.md) in part")[0] == ["0001-a", "0002-b"], "in part, in a status section")
        for old in ("Accepted. Section 2 superseded by ADR-0002.", "Accepted (partly superseded by ADR-0002)", "Accepted. To be superseded by ADR-0002 once the migration ends.", "Accepted. Not superseded by ADR-0002, whatever they say."):
            got = both("# B\n\nStatus: Accepted", "Status: " + old)
            check(got[0] == ["0001-a", "0002-b"] and got[2] == ["partly-superseded"], "a status that says more than superseded: %s: %r" % (old, got))
        check(both('---\nsupersedes: "ADR-0001 and ADR-0002"\n---\n# B\n\nStatus: Accepted') == gone, "two in one value")
        w = World(tmp, "zones", {ARD_AT: doc(DEC)}, {"docs/adr/0003-c.md": "# C\n\nStatus: Accepted\n\n## Decision\n\nC.\n", "docs/adr/0009-use-3-zones.md": "# 9. Use 3 zones\n\nStatus: Accepted\n\n## Decision\n\nZ.\n",
                  "docs/adr/0001-a.md": "# A\n\n## Status\n\nSuperseded by [9. Use 3 zones](0009-use-3-zones.md)\n\n## Decision\n\nA.\n", "standards/a.md": "# A\n\nOf ADR-0001.\n"})
        check([c["successor"] for c in w.out()["stale_citations"]] == ["0009-use-3-zones"], "a link's target names the ADR, not a number in its title: %r" % w.out()["stale_citations"])
        chain = lambda *more: World(tmp, "by%d" % len(os.listdir(tmp)), {ARD_AT: doc(DEC)}, dict({"decisions/ADR-%04d-x.md" % n: adr(n, st, "D%d." % n, x) for n, st, x in more}, **{"standards/a.md": "# A\n\nOf ADR-0001.\n"})).out()
        up = lambda n: "superseded_by: ADR-%04d\n" % n
        out = chain((1, "accepted", up(2)), (2, "accepted", up(3)), (3, "accepted", ""))
        check([i["source"] for i in out["items"] if i["kind"] == "adr"] == ["ADR-0003"] and [c["successor"] for c in out["stale_citations"]] == ["ADR-0003"], "a chain by superseded_by: %r" % out["items"])
        out = chain((1, "accepted", up(2)), (2, "superseded", up(3)), (3, "accepted", ""))
        check([i["source"] for i in out["items"] if i["kind"] == "adr"] == ["ADR-0003"], "one whose successor was replaced too")
        out = chain((1, "accepted", up(2)), (2, "accepted", up(1)))
        check([i["source"] for i in out["items"] if i["kind"] == "adr"] == ["ADR-0001", "ADR-0002"] and [p["kind"] for p in out["problems"]] == ["circular", "circular"], "two that replace each other are said, and stand: %r" % out["problems"])
        out = chain((1, "accepted", up(2)), (2, "accepted", up(1)), (5, "accepted", up(1)))
        check([i["source"] for i in out["items"] if i["kind"] == "adr"] == ["ADR-0001", "ADR-0002"] and [p["kind"] for p in out["problems"]].count("circular") == 2, "one replaced by an ADR of a circle is in none: %r" % out["problems"])
        check(next((p["detail"] for p in out["problems"] if p["file"].startswith("decisions/ADR-0005")), "").endswith("ADR-0001, accepted since, supersedes it"), "and goes to the one that does, read as it stands: %r" % out["problems"])
        out = chain((1, "superseded", up(2)), (2, "deprecated", ""))
        check([c["successor"] for c in out["stale_citations"]] == [None], "a dead ADR is nobody's successor")
        w = World(tmp, "chain", {ARD_AT: doc(("Contracts", "- Stmt."))}, {"decisions/ADR-%d-x.md" % n: ("---\nid: ADR-%d\nstatus: accepted\n%s---\n# x\n\n## Decision\n\nD%d.\n" % (n, "supersedes: ADR-%d\n" % (n - 1) if n > 8 else "", n)) for n in (8, 9, 10)})
        commit(w.ar, {"standards/a.md": "# A\n\nOf ADR-8.\n"})
        out = w.out()
        check([i["source"] for i in out["items"] if i["kind"] == "adr"] == ["ADR-10"] and [c["successor"] for c in out["stale_citations"]] == ["ADR-10"], "a chain, whatever order it is read in: %r" % out["stale_citations"])

    @part
    def part_8(tmp):
        # one dead id on two lines alike, and every way to write a list of decisions
        w = World(tmp, "twice", dict({ARD_AT: doc(DEC)}, **{"architecture/index.yaml": "artifacts: []\n", "architecture/decisions/ACME-17-AD1.md": rid(1, "withdrawn")}),
                  {"decisions/ADR-0001-a.md": adr(1, "deprecated", "Old."), "standards/a.md": "# A\n\nSource: ADR-0001\n\nb\n\nSource: ADR-0001\n",
                   "standards/b.md": "# B\n\nACME-17 ARD [AD#3] and [AD#1]\nACME-17 ARD [AD#3]; [AD#1]\nACME-17 ARD [AD#3](<u v>), [AD#1](u)\n"})
        c = [x for x in w.out()["stale_citations"] if x["id"] == "ADR-0001"]
        check(len(c) == 1 and c[0]["lines"] == [3, 7] and w.record([ent(x, "applied", chapters=["standards/a.md"], note="on docs/x") for x in c])[0] == 0, "one row for lines alike: %r" % c)
        check([x["line"] for x in w.out()["stale_citations"] if x["id"] == "ACME-17-AD1"] == [3, 4, 5], "lists of decisions: %r" % [x["line"] for x in w.out()["stale_citations"] if x["id"] == "ACME-17-AD1"])
    @part
    def part_9(tmp):
        # another repository's ADR 1, in words, is no sign that this one is carried
        w = World(tmp, "words", {ARD_AT: doc(DEC)}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old."), "standards/a.md": "# A\n\nThe billing repository keeps its own ADR 1.\n"})
        check([i["cited_in"] for i in w.out()["items"] if i["kind"] == "adr"] == [[]], "ADR 1 in words is no citation of a live one")

    @part
    def part_10(tmp):
        # what the harvest itself writes, with and without the field that came later; and one decision replacing another PRD's
        def two(first, second=None):
            w = World(tmp, "real%d" % len(os.listdir(tmp)), dict({ARD_AT: doc(("Architecture decisions", first))}, **({"specifications/PRD-ACME-18-y/ard.md": doc(("Architecture decisions", second), key="ACME-18")} if second else {})),
                      {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
            H.harvest(w.sp, "main", "prd", write=True)
            commit(w.sp, {})
            return w
        def seen(w):
            out = w.out()
            return [i["source"] for i in out["items"] if i["kind"] == "record"], [c for u in out["unharvested"] for c in u["changed"]], [i for u in out["unharvested"] for i in u["ids"]]
        bare = "### [AD#1]: T1\n\n**Binds:** all\n\n**Prevents:** drift\n\n**Rule:** one line.\n"
        for body in (bare, bare + "\n**Alternatives:** none.\n", "### [AD#1]: T1\n\n- **Binds:** all\n- **Rule:** one\n  line.\n"):
            check(seen(two(body)) == (["ACME-17-AD1"], [], []), "harvested is not changed: %r: %r" % (body, seen(two(body))))
        w = two(bare)
        other = "### [AD#1]: U1\n\n**Rule:** two.\n\n**Supersedes:** [ACME-17-AD1 T1](x) — for all\n"
        commit(w.sp, {"specifications/PRD-ACME-18-y/ard.md": doc(("Architecture decisions", other), key="ACME-18")})
        check(seen(w) == ([], [{"id": "ACME-17-AD1", "why": "superseded by ACME-18-AD1 in its ARD"}], ["ACME-18-AD1"]), "replaced by another PRD's, not harvested: %r" % (seen(w),))
        w = two(bare, other)
        check(seen(w) == (["ACME-18-AD1"], [], []), "replaced and harvested: %r" % (seen(w),))
        commit(w.sp, {"specifications/PRD-ACME-18-y/ard.md": doc(("Architecture decisions", other.split("\n\n**Supersedes")[0] + "\n"), key="ACME-18")})
        check(seen(w) == (["ACME-18-AD1"], [{"id": "ACME-17-AD1", "why": "live again in its ARD"}], []), "live again: %r" % (seen(w),))

        # a whole ARD taken away, its record left
        w = two(bare)
        commit(w.sp, {ARD_AT: None, "specifications/PRD-ACME-18-y/ard.md": doc(DEC, key="ACME-18")})
        check([p["kind"] for p in w.out()["problems"]] == ["decision-missing"], "a record whose ARD is gone is said: %r" % w.out()["problems"])

        # a claim the harvest refuses replaces nothing, and a decision taken out of its ARD is said
        carrier = "### [AD#1]: E1\n\n**Rule:** two.\n\n**Supersedes:** [ACME-17-AD1 T1](x) — for all\n"
        w = two(bare)
        commit(w.sp, {"specifications/PRD-ACME-17-x/EPIC-ACME-17-01-e/ard.md": doc(("Architecture decisions", carrier), key="ACME-17-01")})
        H.harvest(w.sp, "main", "prd", write=True), commit(w.sp, {})
        check(seen(w) == (["ACME-17-01-AD1", "ACME-17-AD1"], [], []), "claimed from within its own PRD: %r" % (seen(w),))
        w = two(bare)
        commit(w.sp, {"specifications/PRD-ACME-%d-y/ard.md" % n: doc(("Architecture decisions", carrier), key="ACME-%d" % n) for n in (18, 19)})
        H.harvest(w.sp, "main", "prd", write=True), commit(w.sp, {})
        check(seen(w) == (["ACME-17-AD1", "ACME-18-AD1", "ACME-19-AD1"], [], []), "claimed by two: %r" % (seen(w),))
        w = two(bare)
        commit(w.sp, {ARD_AT: doc(("Architecture decisions", bare.replace("AD#1", "AD#2")))})
        check([p["kind"] for p in w.out()["problems"]] == ["decision-missing"], "a decision taken out of its ARD is said: %r" % w.out()["problems"])
    @part
    def part_11(tmp):
        # what is left of a decision that is gone, and of a statement that moved
        w = World(tmp, "left", dict({ARD_AT: doc(DEC, ("Contracts", "- One.\n- Two.\n- Four."), ("Open questions", "- [ ] radar: Redis not listed\n- [ ] radar: Kafka not listed"))}, **KB),
                  {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old."), "GLOSSARY.md": "# G\n\nTwo (ACME-17 ARD § Contracts).\n"})
        by = {i["text"]: i for i in w.out()["items"]}
        w.record([ent(by["One."], "needs-adr", adr="ADR-0001"), ent(by["Two."], "applied", chapters=["GLOSSARY"]), ent(by["T1 — rule 1."], "not-needed", note="n"), ent(by["Four."], "not-needed", note="the rest was refused", chapters=["GLOSSARY"]),
                  ent(by["radar: Redis not listed"], "applied", chapters=["GLOSSARY"]), ent(by["radar: Kafka not listed"], "applied", chapters=["GLOSSARY"])])
        check(w.out()["over"] == [] and w.out()["moved"] == [], "nothing is over yet: %r" % w.out()["over"])
        commit(w.sp, {ARD_AT: doc(DEC, ("Contracts", "- Three."), ("Edge cases & risks", "- Two."), ("Open questions", "- [x] radar: Redis not listed — settled by the architecture repository: GLOSSARY")),
                      "architecture/decisions/ACME-17-AD1.md": rid(1, "withdrawn")})
        out = w.out()
        check(sorted((o["source"], o["outcome"]) for o in out["over"]) == [("ACME-17 ARD § Contracts", "needs-adr"), ("ACME-17-AD1", "not-needed")], "entries that settle nothing any more: %r" % out["over"])
        check([(o["text"], o["chapters"]) for o in out["orphans"]] == [("Four.", ["GLOSSARY"])], "the rule of a decision refused in part stands in a chapter still: %r" % out["orphans"])
        check([(o["source"], o["text"]) for o in out["unbacked"]] == [("ACME-17 ARD review", "radar: Kafka not listed")], "an exception whose review is gone is named, and nothing proposed: %r" % out["unbacked"])
        check([(m["was"], m["source"], m["chapters"]) for m in out["moved"]] == [("ACME-17 ARD § Contracts", "ACME-17 ARD § Edge cases & risks", ["GLOSSARY"])], "a statement whose citation names the section it left: %r" % out["moved"])
        m = out["moved"][0]
        w.record([ent(m, "applied", chapters=m["chapters"])], [{"source": m["was"], "digest": m["digest"]}] + [{"source": o["source"], "digest": o["digest"]} for o in out["over"]])
        out = w.out()
        check(out["over"] == [] and out["moved"] == [] and [i["text"] for i in out["items"] if i["kind"] == "statement"] == ["Three."], "and done with: %r" % out)

        for end in (" – settled by hand", " (done 2026-12-23)", ""):
            commit(w.sp, {ARD_AT: doc(DEC, ("Open questions", "- [x] radar: Kafka not listed%s\n- [x] radar: Redis not listed%s" % (end, end)))})
            check(w.out()["unbacked"] == [], "a review ticked by hand is there: %r: %r" % (end, w.out()["unbacked"]))

    @part
    def part_12(tmp):
        # what a request waits for ends with its review
        w = World(tmp, "tick", {ARD_AT: doc(DEC, ("Open questions", "- [ ] radar: Redis not listed"))}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
        w.record([ent(i, "needs-adr", adr="ADR-0001") for i in w.out()["items"] if i["kind"] == "review"])
        check(len(w.needs("--specs", w.sp, "--specs-ref", "main")) == 1, "a request with its review open")
        for end in ("", " — no longer departs: [AD#1]"):
            commit(w.sp, {ARD_AT: doc(DEC, ("Open questions", "- [x] radar: Redis not listed" + end))})
            check(w.needs("--specs", w.sp, "--specs-ref", "main") == [] and [o["why"] for o in w.out()["over"]] == ["its review is ticked"], "a request whose review is ticked is over: %r: %r" % (end, w.out()["over"]))
    @part
    def part_13(tmp):
        # an outcome that still stands is nobody's earlier form
        w = World(tmp, "near", {ARD_AT: doc(DEC, ("Contracts", "- Lists use a cursor of 50."))}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
        w.record([ent(i, "applied", chapters=["ADR-0001"]) for i in w.out()["items"] if i["kind"] == "statement"])
        commit(w.sp, {ARD_AT: doc(DEC, ("Contracts", "- Exports use a cursor of 50."), ("Stack & invariants", "- Lists use a cursor of 50."))})
        check([i["prior"] for i in w.out()["items"] if i["kind"] == "statement"] == [None], "a statement that moved is no earlier form of what took its place")
    @part
    def part_14(tmp):
        # a review is one ARD's, and goes with it where the file is given another name
        two_areas = lambda a, b: {ARD_AT.replace("ard.md", "ard-%s.md" % n): doc(DEC, ("Open questions", "- [%s] radar: Redis not listed" % x)) for n, x in (("billing", a), ("shop", b))}
        w = World(tmp, "areas", two_areas(" ", " "), {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
        w.record([ent(i, "applied", chapters=["ADR-0001"]) for i in w.out()["items"] if i["source"].startswith("ACME-17-billing")])
        commit(w.sp, two_areas("x", " "))
        check([i["source"] for i in w.out()["items"] if i["kind"] == "review"] == ["ACME-17-shop ARD review"], "another area's review is not decided by the same words")
        commit(w.sp, {ARD_AT.replace("ard.md", "ard-billing.md"): None})
        got = [(i["source"], (i["prior"] or {}).get("source")) for i in w.out()["items"] if i["kind"] == "review"]
        check(got == [("ACME-17-shop ARD review", "ACME-17-billing ARD review")], "nor is it once that area's ARD is gone: %r" % got)
        # an ARD given another name, a folder another key: listed again, its earlier answer beside it, by both who read it
        new = ARD_AT.replace("ard.md", "ard-billing.md")
        for name, at, key in (("renamed", new, "ACME-17"), ("rekeyed", "specifications/PRD-NOVA-5-x/ard.md", "NOVA-5")):
            w = World(tmp, name, {ARD_AT: doc(DEC, ("Contracts", "- One.\n- Two."), ("Open questions", "- [ ] radar: Redis not listed"))}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old."), "GLOSSARY.md": "# G\n\nOne (ACME-17 ARD § Contracts).\n"})
            its = {i["text"]: i for i in w.out()["items"]}
            w.record([ent(its["One."], "applied", chapters=["GLOSSARY"]), ent(its["Two."], "not-needed", note="n"), ent(its["radar: Redis not listed"], "refused", note="no")])
            check(w.record([ent(its["Two."], "refused", note="n")], land=False)[0] == 2, "refused is for a review alone")
            commit(w.sp, {ARD_AT: None, at: doc(DEC, ("Contracts", "- One.\n- Two."), ("Open questions", "- [ ] radar: Redis not listed"), key=key)})
            out = w.out()
            got = (cli("--arch", w.ar, "--arch-ref", "main", "--reviews", os.path.join(w.sp, at))[1] or {}).get("reviews", [{}])
            check([(i["text"], (i["prior"] or {}).get("outcome")) for i in out["items"] if i["kind"] != "adr"] == [("One.", "applied"), ("Two.", "not-needed"), ("radar: Redis not listed", "refused")]
                  and [r.get("outcome") for r in got] == [None] and [out[k] for k in ("orphans", "over", "unbacked", "moved")] == [[]] * 4, "%s: %r %r" % (name, out["items"], got))
    @part
    def part_15(tmp):
        # the same words in two PRDs are two decisions
        at = {k: "specifications/PRD-ACME-%s-x/ard.md" % k for k in ("17", "99")}
        both = lambda a, b: {at[k]: doc(DEC, *(("Contracts", "- Times are UTC."),) * v, key="ACME-" + k) for k, v in (("17", a), ("99", b))}
        w = World(tmp, "words", both(1, 1), {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old."), "GLOSSARY.md": "# G\n"})
        its = {i["source"]: i for i in w.out()["items"]}
        w.record([ent(its["ACME-17 ARD § Contracts"], "not-needed", note="internal to one service")])
        commit(w.sp, both(0, 1))
        out = w.out()
        check([(i["source"], i["prior"]["source"]) for i in out["items"] if i["kind"] == "statement"] == [("ACME-99 ARD § Contracts", "ACME-17 ARD § Contracts")] and out["over"] == [], "one nobody decided is listed: %r" % out["items"])
        w.record([ent(its["ACME-17 ARD § Contracts"], "applied", chapters=["GLOSSARY"]), ent(its["ACME-99 ARD § Contracts"], "applied", chapters=["GLOSSARY"])])
        out = w.out()
        check([(o["source"], o["successor"]) for o in out["orphans"]] == [("ACME-17 ARD § Contracts", "ACME-99 ARD § Contracts")] and [i["kind"] for i in out["items"]] == ["adr"], "one that is gone is an orphan, with what still says it: %r" % out["orphans"])
    @part
    def part_16(tmp):
        # an exception that holds without its review
        w = World(tmp, "holds", {ARD_AT: doc(DEC, ("Open questions", "- [ ] radar: Redis not listed"))}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
        i = next(i for i in w.out()["items"] if i["kind"] == "review")
        w.record([ent(i, "applied", chapters=["ADR-0001"])]), commit(w.sp, {ARD_AT: doc(DEC)})
        check(len(w.out()["unbacked"]) == 1 and w.record([ent(i, "applied", chapters=["ADR-0001"], note="holds without its review")])[0] == 0 and w.out()["unbacked"] == [], "answered once: %r" % w.out()["unbacked"])
    @part
    def part_17(tmp):
        # two teams, each with a specs repository of its own, and one architecture repository
        w = World(tmp, "team-a", dict({ARD_AT: doc(DEC, ("Contracts", "- One.\n- Two."), ("Open questions", "- [ ] radar: Redis not listed"))}, **KB), {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old."), "GLOSSARY.md": "# G\n"})
        its = {i["text"]: i for i in w.out()["items"]}
        w.record([ent(its["One."], "applied", chapters=["GLOSSARY"]), ent(its["Two."], "not-needed", note="n"), ent(its["T1 — rule 1."], "applied", chapters=["GLOSSARY"]), ent(its["radar: Redis not listed"], "needs-adr", adr="ADR-0001")])
        other = World(tmp, "team-b", {"specifications/PRD-SHOP-3-y/ard.md": doc(DEC, ("Contracts", "- Three."), key="SHOP-3"), "architecture/index.yaml": "artifacts: []\n", "architecture/decisions/SHOP-3-AD1.md": rid(1).replace("ACME-17", "SHOP-3")},
                      {"x.md": "x"})
        other.ar = w.ar
        out = other.out()
        check(out["orphans"] == [] and out["over"] == [] and sorted(u["source"] for u in out["unknown"]) == ["ACME-17 ARD review", "ACME-17 ARD § Contracts", "ACME-17 ARD § Contracts", "ACME-17-AD1"]
              and sorted(i["source"] for i in out["items"]) == ["ADR-0001", "SHOP-3 ARD § Contracts", "SHOP-3-AD1"], "another team's entries are left alone, and named: %r %r %r" % (out["orphans"], out["over"], out["unknown"]))
        check([e["source"] for e in other.needs("--specs", other.sp, "--specs-ref", "main")] == ["ACME-17 ARD review"], "and so are its requests")
        same = World(tmp, "team-c", dict({ARD_AT: doc(DEC, ("Contracts", "- Other."), ("Open questions", "- [ ] radar: Kafka not listed"))}, **{k: v.replace("rule 1.", "rule one.") for k, v in KB.items()}), {"x.md": "x"})
        same.ar = w.ar
        out = same.out()
        check(out["orphans"] == [] and out["over"] == [] and [i["prior"] for i in out["items"]] == [None] * len(out["items"]), "nor does another team that uses the same key: %r %r %r" % (out["orphans"], out["over"], [i["prior"] for i in out["items"]]))
        i = next(i for i in same.out()["items"] if i["kind"] == "review")
        same.record([ent(i, "refused", note="no")])
        got = {r: [x.get("outcome") for x in cli("--arch", w.ar, "--arch-ref", "main", "--reviews", os.path.join(r, ARD_AT))[1]["reviews"]] for r in (same.sp,)}
        commit(w.sp, {ARD_AT: doc(DEC, ("Contracts", "- One.\n- Two."), ("Open questions", "- [ ] radar: Kafka not listed"))})
        got[w.sp] = [x.get("outcome") for x in cli("--arch", w.ar, "--arch-ref", "main", "--reviews", os.path.join(w.sp, ARD_AT))[1]["reviews"]]
        check(got == {same.sp: ["refused"], w.sp: [None]} and "review" in [x["kind"] for x in w.out()["items"]], "another team's answer to the same words is not this one's: %r" % got)
        near = World(tmp, "near", {"specifications/PRD-SHOP-3-y/ard.md": doc(DEC, ("Contracts", "- Three."), key="SHOP-3")}, {"x.md": "x"})
        near.ar = w.ar
        for url in ("git@h.example:shop/team-a-s.git", "https://u:tok@h.example/shop/team-a-s", None, os.path.join(tmp, "team-a-s"), "file:///srv/team-a-s.git"):
            git(near.sp, "config", *(["remote.origin.url", url] if url else ["--unset", "remote.origin.url"]))
            out = near.out()
            check(out["orphans"] == [] and out["over"] == [], "one whose repository is called the same under another owner, or has no origin: %r" % url)
            near.record([ent(i, "not-needed", note="n") for i in out["items"] if i["kind"] == "statement"], land=False)
            got = [e.get("specs") for e in parse_ledger(text(os.path.join(w.ar, LEDGER)))[0] if e["source"].startswith("SHOP-3")]
            check(got == ["shop/team-a-s" if url and "h.example" in url else None], "what it is called: %r: %r" % (url, got))
            git(w.ar, "checkout", "-q", "--", ".")
        for url in ("https://H.example/acme/Team-A-S/", "ssh://git@h.example:22/acme/team-a-s.git?x=y", "https://h.example/scm/acme/team-a-s.git", "https://h.example/acme/_git/team-a-s", "git@ssh.h.example:v3/acme/team-a-s"):
            git(w.sp, "config", "remote.origin.url", url)
            check([i["kind"] for i in w.out()["items"] if i["kind"] == "statement"] == [], "one repository, however its clone names it: %s" % url)
        for url, name in (("git@gitlab.example:scm/tools/specs.git", "scm/tools/specs"), ("https://gitlab.example/v3/tools/specs.git", "v3/tools/specs"), ("https://h.example/scm/tools/specs.git", "tools/specs")):
            git(near.sp, "config", "remote.origin.url", url)
            check(_specs_name(near.sp) == name, "a group of that name is one: %s: %r" % (url, _specs_name(near.sp)))
        entry = parse_ledger(text(os.path.join(w.ar, LEDGER)))[0][0]
        check(entry.get("specs") == "acme/team-a-s" and parse_ledger(render_ledger([entry, dict(entry, specs="other")])) == ([entry, dict(entry, specs="other")], []), "an entry says whose it is: %r" % entry)
        commit(w.sp, {p: None for p in KB})
        check([o["source"] for o in w.out()["orphans"]] == [], "a knowledge base that is not there says nothing of its records: %r" % w.out()["orphans"])
        # one whose name is no ARD's
        commit(w.sp, {ARD_AT: None})
        commit(w.sp, {ARD_AT.replace("ard.md", "ARD.md"): doc(DEC, ("Contracts", "- One."))})
        out = w.out()
        check(out["orphans"] == [] and [p["kind"] for p in out["problems"]] == ["unparseable"], "ARD.md is said, and orphans nothing: %r" % out["problems"])
    @part
    def part_31(tmp):
        # what an ARD that cannot be read whole may still hold is nobody's earlier form, and is counted
        w = World(tmp, "hidden", {ARD_AT: doc(DEC, ("Contracts", "- Lists use a cursor of 50."))}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
        w.record([ent(i, "applied", chapters=["ADR-0001"]) for i in w.out()["items"] if i["kind"] == "statement"])
        commit(w.sp, {ARD_AT: doc(DEC, ("Contract", "- Lists use a cursor of 50."), ("Stack & invariants", "- Exports use a cursor of 50."))})
        out = w.out()
        check([i["prior"] for i in out["items"] if i["kind"] == "statement"] == [None] and [(u["source"], u["why"]) for u in out["unknown"]] == [("ACME-17 ARD § Contracts", "an ARD could not be read whole")], "a heading misspelt: %r %r" % (out["items"], out["unknown"]))
        # one that is gone may stand where another ARD cannot be read, and only where it does
        for body, want in (("- x", ("orphans", 1)), ("- Lists use a cursor of 50.", ("unknown", 0))):
            commit(w.sp, dict({"specifications/PRD-ACME-99-x/ard.md": doc(DEC, ("Rollout", body), key="ACME-99")}, **({ARD_AT: None} if body == "- x" else {})))
            out = w.out()
            check([o["source"] for o in out[want[0]]] == ["ACME-17 ARD § Contracts"] and len(out["orphans"]) == want[1], "an ARD deleted while another has a heading nobody knows: %s: %r %r" % (body, out["orphans"], out["unknown"]))
        commit(w.sp, {ARD_AT.replace("ard.md", "ard-billing.md"): doc(DEC, ("Contracts", "- Lists use a cursor of 50.")), "specifications/PRD-ACME-99-x/ard.md": doc(DEC, ("Rollout", "- x"), key="ACME-99")})
        check([(i["prior"] or {}).get("source") for i in w.out()["items"] if i["kind"] == "statement"] == ["ACME-17 ARD § Contracts"], "nor does that heading hide the earlier answer of one renamed")
        # nor does a heading nobody knows in its own ARD: edited, it replaces what it said, and set back is new again
        lists = lambda n, *more: {ARD_AT: doc(DEC, ("Contracts", "- Lists use a cursor of %d." % n), ("Rollout", "- First the shop, then the till."), *more)}
        w = World(tmp, "rollout", lists(50), {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
        for n, was in ((50, None), (60, 50), (50, 60)):
            commit(w.sp, lists(n))
            i = next((i for i in w.out()["items"] if i["kind"] == "statement"), None)
            check(i and (i["prior"] or {}).get("text") == (was and "Lists use a cursor of %d." % was), "a statement edited beside an unknown heading, to %d: %r" % (n, i))
            w.record([ent(i, "applied", chapters=["ADR-0001"])] if i else [], drop=[{"source": i["prior"]["source"], "digest": i["prior"]["digest"]}] if i and i["prior"] else [])
        commit(w.sp, {ARD_AT: doc(DEC, ("Contract", "- Lists use a cursor of 70."))})
        out = w.out()
        check(out["orphans"] == [] and [u["why"] for u in out["unknown"]] == ["an ARD could not be read whole"], "edited and its heading misspelt at once: %r" % out["orphans"])
        commit(w.sp, {ARD_AT: doc(DEC, ("Contract", "- The till prints a receipt."))})
        check(len(w.out()["orphans"]) == 1, "one taken out beside a heading that holds something else: %r" % w.out()["orphans"])
        # an entry of no name may be another team's: it is nobody's earlier form in another ARD
        w = World(tmp, "noname", {ARD_AT: doc(DEC, ("Contracts", "- Times are UTC."))}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
        i = next(i for i in w.out()["items"] if i["kind"] == "statement")
        commit(w.ar, {LEDGER: render_ledger([dict(ent(i, "refused", note="n"), source="SHOP-3 ARD § Contracts")])})
        check([x["prior"] for x in w.out()["items"] if x["kind"] == "statement"] == [None], "an entry with no name in another ARD: %r" % w.out()["items"])
        # a request of an ADR that says something else now is asked about again, not passed on
        w = World(tmp, "asked", {ARD_AT: doc(DEC)}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old."), "decisions/ADR-0002-b.md": adr(2, "accepted", "B.")})
        w.record([ent(i, "needs-adr", adr="ADR-0001") for i in w.out()["items"] if i["source"] == "ADR-0002"])
        got = len(w.needs("--specs", w.sp, "--specs-ref", "main"))
        commit(w.ar, {"decisions/ADR-0002-b.md": adr(2, "accepted", "B, otherwise.")})
        check((got, w.needs("--specs", w.sp, "--specs-ref", "main")) == (1, []) and "ADR-0002" in [i["source"] for i in w.out()["items"]], "a request whose own ADR was edited: %r" % w.needs("--specs", w.sp, "--specs-ref", "main"))
        # an ADR edited, or a record reworded, replaces what it said, and set back is new again
        w = World(tmp, "edited", dict({ARD_AT: doc(DEC)}, **KB), {"decisions/ADR-0001-a.md": adr(1, "accepted", "Keep it 30 days.")})
        rec = next(k for k in KB if k.endswith("ACME-17-AD1.md"))
        pick = lambda: {i["source"]: i for i in w.out()["items"] if i["source"] in ("ADR-0001", "ACME-17-AD1")}
        settle = lambda its: w.record([ent(i, "applied", chapters=["ADR-0001"]) for i in its.values()], drop=[{"source": i["prior"]["source"], "digest": i["prior"]["digest"]} for i in its.values() if i["prior"]])
        first = pick()
        settle(first)
        for a, r in (("Keep it 90 days.", "rule 1b."), ("Keep it 30 days.", "rule 1.")):
            commit(w.ar, {"decisions/ADR-0001-a.md": adr(1, "accepted", a)}), commit(w.sp, {rec: KB[rec].replace("rule 1.", r), ARD_AT: doc(DEC).replace("rule 1.", r)})
            now = pick()
            check(sorted(now) == ["ACME-17-AD1", "ADR-0001"] and all(i["prior"] and i["prior"]["source"] == i["source"] for i in now.values()), "edited to %s: %r" % (a, now))
            settle(now)
        check(pick() == {}, "and settled then")
        w.record([dict(ent(first["ADR-0001"], "applied", chapters=["ADR-0001"]), digest="0" * 16)])
        check([(o["source"], o["digest"], o["why"]) for o in w.out()["over"]] == [("ADR-0001", "0" * 16, "it says something else now")], "an older text's entry goes: %r" % w.out()["over"])
        # a record under another key is listed again with its earlier answer
        w = World(tmp, "record", dict({ARD_AT: doc(DEC)}, **KB), {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
        w.record([ent(i, "applied", chapters=["ADR-0001"]) for i in w.out()["items"] if i["kind"] == "record"])
        old = [k for k in KB if k.endswith("-AD1.md")]
        commit(w.sp, dict({ARD_AT: None, "specifications/PRD-NOVA-5-x/ard.md": doc(DEC, key="NOVA-5")}, **dict({k: None for k in KB if "ACME-17" in k}, **{k.replace("ACME-17", "NOVA-5"): KB[k].replace("ACME-17", "NOVA-5") for k in old})))
        out = w.out()
        check([((i["prior"] or {}).get("source")) for i in out["items"] if i["source"] == "NOVA-5-AD1"] == ["ACME-17-AD1"] and "ACME-17-AD1" not in [o["source"] for o in out["orphans"]], "a record given another key: %r %r" % (out["items"], out["orphans"]))
    @part
    def part_32(tmp):
        # only what stands under a heading nobody knows is hidden, not the rest of its ARD
        old = {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")}
        roll, one = ("Rollout", "- First the shop, then the till."), "- Lists use a cursor of 50."
        states = lambda w: {k: [e["source"] for e in w.out()[k]] for k in ("orphans", "unknown")}
        settled = lambda w: w.record([ent(i, "applied", chapters=["ADR-0001"]) for i in w.out()["items"] if i["kind"] != "adr"])
        C = "ACME-17 ARD § Contracts"
        for name, files in (("like", {ARD_AT: doc(DEC, ("Context", one), roll)}),
                            ("other", {ARD_AT: doc(DEC, roll), "specifications/PRD-ACME-99-x/ard.md": doc(DEC, ("Context", one), roll, key="ACME-99")}),
                            ("level", {ARD_AT: doc(DEC, ("Context", "### Contracts\n\n- x\n\n### More\n\n" + one))})):
            w = World(tmp, "under-" + name, {ARD_AT: doc(DEC, ("Contracts", one), roll)}, old)
            settled(w), commit(w.sp, files)
            check(states(w) == {"orphans": [C], "unknown": []}, "%s: taken out, and its words stand only where it is known that they are no statement: %r" % (name, states(w)))
        for name, body in (("level2", "### Contracts\n\n#### Of lists\n\n%s\n\n### More" % one), ("list", "### Contracts\n%s" % one)):
            w = World(tmp, "under-" + name, {ARD_AT: doc(DEC, ("Contracts", one))}, old)
            settled(w), commit(w.sp, {ARD_AT: doc(DEC, ("Context", body))})
            check(states(w) == {"orphans": [], "unknown": [C]}, "%s: under one at another level, to the next as high: %r" % (name, states(w)))
        w = World(tmp, "under-renamed", {ARD_AT: doc(DEC, ("Contracts", one), roll)}, old)
        settled(w), commit(w.sp, {ARD_AT: None, ARD_AT.replace("ard.md", "ard-billing.md"): doc(DEC, ("Contracts", one), roll)})
        got = [(i["source"], (i["prior"] or {}).get("source")) for i in w.out()["items"] if i["kind"] == "statement"]
        check(got == [("ACME-17-billing ARD § Contracts", C)], "an ARD given another name keeps its earlier answers: %r" % got)
        # edited in the change that misspells its heading, beside a new one like it that is read: whose earlier form it is cannot be told
        w = World(tmp, "under-both", {ARD_AT: doc(DEC, ("Contracts", one))}, old)
        settled(w), commit(w.sp, {ARD_AT: doc(DEC, ("Contract", "- Lists use a cursor of 70."), ("Stack & invariants", "- Exports use a cursor of 50."))})
        check([i["prior"] for i in w.out()["items"] if i["kind"] == "statement"] == [None] and states(w) == {"orphans": [], "unknown": [C]}, "no earlier form is guessed: %r %r" % (w.out()["items"], states(w)))
        # edited where it always stood, beside an unread line like it: that is its earlier form
        w = World(tmp, "under-beside", {ARD_AT: doc(DEC, ("Contracts", one), ("Rollout", "- Lists use a cursor of 40."))}, old)
        settled(w), commit(w.sp, {ARD_AT: doc(DEC, ("Contracts", "- Lists use a cursor of 60."), ("Rollout", "- Lists use a cursor of 40."))})
        check([(i["prior"] or {}).get("source") for i in w.out()["items"] if i["kind"] == "statement"] == [C], "its section is still read: %r" % w.out()["items"])
        # what stands under no section, or under a heading of the title's own level, is not read either
        for name, text, said in (("title", doc(DEC).replace("# A\n", "# A\n\n" + one + "\n"), []), ("level1", doc(DEC) + "\n# Contract\n\n" + one + "\n", ["# Contract"]), ("later", doc(DEC) + "\n# Contracts\n\n" + one + "\n\n## Context\n\n- x\n", ["# Contracts"])):
            w = World(tmp, "under-" + name, {ARD_AT: doc(DEC, ("Contracts", one))}, old)
            settled(w), commit(w.sp, {ARD_AT: text})
            check(states(w) == {"orphans": [], "unknown": [C]} and [p["detail"].split("`")[1] for p in w.out()["problems"] if p["kind"] == "section"] == said, "%s: %r %r" % (name, states(w), w.out()["problems"]))
        # a review with a box of its own under another, its section's name misspelt
        asks = "- [ ] radar: Redis not listed\n" + "".join("  - [ ] radar: %s not listed\n" % x for x in ("Kafka", "Consul", "Vault", "Nomad", "Envoy"))
        w = World(tmp, "under-boxes", {ARD_AT: doc(DEC, ("Open questions", asks))}, old)
        w.record([ent(i, "refused", note="n") for i in w.out()["items"] if i["kind"] == "review"])
        for heading in ("## Open question", "## Context\n\n### Open questions"):
            commit(w.sp, {ARD_AT: doc(DEC) + "\n%s\n\n%s" % (heading, asks)})
            out = w.out()
            check(out["over"] == [] and len(out["unknown"]) == 6 and [p["kind"] for p in out["problems"]] == ["section"], "every box under %r may stand: %r %r" % (heading, out["over"], out["unknown"]))
    @part
    def part_33(tmp):
        # an ADR given an id it did not have is the same ADR: its answer stands, and an older text's goes
        file_, bare = "decisions/0004-queue.md", "# 4. Queue\n\n## Status\n\nAccepted\n\n## Decision\n\n%s\n"
        named = "---\nid: ARCH-7\ntitle: Queue\nstatus: accepted\n---\n" + bare
        for at in ("0004-queue.md", "adr-0004-queue.md", "RFC-0004-queue.md"):
            file_, before, after = "decisions/" + at, bare.replace("# 4. Queue", "# Queue"), named.replace("# 4. Queue", "# Queue")
            w = World(tmp, "id-" + at, {ARD_AT: doc(DEC)}, {file_: before % "One queue.", "standards/a.md": "# A\n\nOf ADR-4.\n"})
            first = [i for i in w.out()["items"] if i["kind"] == "adr"]
            w.record([ent(first[0], "applied", chapters=["standards/a.md"])])
            commit(w.ar, {file_: after % "One queue."})
            out = w.out()
            check([i["source"] for i in out["items"] if i["kind"] == "adr"] == [] and out["done"] == 1 and out["orphans"] == out["over"] == [], "%s: settled still: %r" % (at, out["items"]))
            commit(w.ar, {file_: after % "Two queues."})
            got = [i for i in w.out()["items"] if i["kind"] == "adr"]
            check(len(got) == 1 and (got[0]["prior"] or {}).get("source") == first[0]["source"] != got[0]["source"], "%s: reworded, listed with its earlier answer: %r" % (at, got))
            w.record([ent(got[0], "applied", chapters=["standards/a.md"])] if got else [])
            check([(o["source"], o["why"]) for o in w.out()["over"]] == [(first[0]["source"], "it says something else now")], "%s: and the older entry goes: %r" % (at, w.out()["over"]))
        # its answer waits for an ADR, it is given an id, and what it waits for is replaced: asked again once, and settled by the new answer
        bare, named = bare.replace("# 4. Queue", "# Queue"), named.replace("# 4. Queue", "# Queue")
        more = {"decisions/ADR-0001-a.md": adr(1, "accepted", "A."), "decisions/ADR-0002-b.md": adr(2, "accepted", "B.")}
        w = World(tmp, "id-waits", {ARD_AT: doc(DEC)}, dict(more, **{"decisions/0004-queue.md": bare % ("One queue. " * 40)}))
        queue = lambda: [i for i in w.out()["items"] if "Queue" in i["text"]]
        w.record([ent(i, "not-needed", note="n") for i in w.out()["items"] if i not in queue()]), w.record([ent(queue()[0], "needs-adr", adr="ADR-0001")])
        commit(w.ar, {"decisions/0004-queue.md": named % ("One queue. " * 40)})
        got = w.needs("--specs", w.sp, "--specs-ref", "main")
        check(queue() == [] and len(got) == 1 and len(got[0]["text"]) > 400, "it waits under its new id, its text whole: %r" % got)
        commit(w.ar, {"decisions/ADR-0002-b.md": adr(2, "accepted", "B.", "supersedes: ADR-0001\n")})
        got = queue()
        w.record([ent(got[0], "applied", chapters=["ADR-0002"])] if got else [])
        check([i["source"] for i in got] == ["ARCH-7"] and queue() == [], "answered once, it is not asked again: %r" % queue())
        check([(o["source"], o["why"]) for o in w.out()["over"] if "queue" in o["source"]] == [("0004-queue", "decided again as ARCH-7")], "and the entry under its old name goes: %r" % w.out()["over"])
        # superseded under its new id: a chapter that cites it holds a stale citation, and with none its answer is an orphan
        for cites in ("Of ADR-4.", "Of nothing."):
            w = World(tmp, "id-dead%d" % len(cites), {ARD_AT: doc(DEC)}, dict(more, **{"decisions/0004-queue.md": bare % "One queue.", "standards/a.md": "# A\n\n%s\n" % cites}))
            w.record([ent(i, "applied", chapters=["standards/a.md"]) for i in w.out()["items"]])
            commit(w.ar, {"decisions/0004-queue.md": (named % "One queue.").replace("status: accepted", "status: superseded\nsuperseded_by: ADR-0002")})
            out = w.out()
            got = [(c["id"], c["successor"], [e["source"] for e in c["entries"]]) for c in out["stale_citations"]], [(o["source"], o["successor"]) for o in out["orphans"]]
            check(got == (([("ARCH-7", "ADR-0002", ["0004-queue"])], []) if "4" in cites else ([], [("0004-queue", "ADR-0002")])), "superseded under its new id, %s: %r" % (cites, got))
        # what a chapter's citation of it was answered with, too
        w = World(tmp, "id-cited", {ARD_AT: doc(DEC)}, {"decisions/0004-queue.md": (bare % "One queue.").replace("Accepted", "Deprecated"), "standards/a.md": "# A\n\nOnce of ADR-4.\n"})
        got = w.out()["stale_citations"]
        w.record([ent(c, "not-needed", note="history") for c in got])
        commit(w.ar, {"decisions/0004-queue.md": (named % "One queue.").replace("accepted", "deprecated").replace("Accepted", "Deprecated")})
        check(len(got) == 1 and w.out()["stale_citations"] == [], "a citation answered under the old name: %r" % w.out()["stale_citations"])
        # a number after an ADR's name is a part of that ADR, and no other one; after a comma or an `and` it is one
        three = {"decisions/ADR-0001-a.md": adr(1, "accepted", "A."), "decisions/ADR-0002-c.md": adr(2, "accepted", "C."), "decisions/ADR-0003-b.md": adr(3, "accepted", "B.")}
        for value, stand, kinds in (("ADR-0001 #3", [1, 2, 3], ["partly-superseded"]), ("ADR-0001 (#3)", [1, 2, 3], ["partly-superseded"]), ("ADR-0001 #3 #5", [1, 2, 3], ["partly-superseded"]), ("[ADR-0001 A1](ADR-0001-a.md) #3", [1, 2, 3], ["partly-superseded"]),
                                    ("ADR 1 #3", [1, 2, 3], ["partly-superseded"]),
                                    *((v, [1, 2, 3], ["partly-superseded"]) for v in ("ADR-0001-a #3", "decisions/ADR-0001-a.md #3", "[A1](ADR-0001-a.md)#3", "ADR-0001 `#3`", "ADR-0001 **#3**", "ADR-0001#3")), ("ADR-0001 #3, ADR-0003", [1, 2], ["not-updated", "partly-superseded"]),
                                    ("[A1, or 3](ADR-0001-a.md)", [2, 3], ["not-updated"]), ("[ADR-0003 Retries and queues](ADR-0003-b.md)", [1, 2], ["not-updated"]), ("[ADR-0003 Zones, 1 of them](ADR-0003-b.md)", [1, 2], ["not-updated"]),
                                    ("`ADR-0001` #3", [1, 2, 3], ["partly-superseded"]), ("**ADR-0001** #3", [1, 2, 3], ["partly-superseded"]), ("ADR-0001 sections 1 and 3", [1, 2, 3], ["partly-superseded"]), ("ADR-0001 #1 and ADR-0003 #2", [1, 2, 3], ["partly-superseded"] * 2),
                                    *((v, [1, 2, 3], ["partly-superseded"] * 2) for v in ("the retry rules of ADR-0001 and ADR-0003", "in part ADR-0001 and ADR-0003", "ADR-0001 and ADR-0003 in part")), *((v, [2], ["not-updated"] * 2) for v in ("ADR-0001, #3", "ADR-0001 and #3", "#1 #3", "#1, #3", "ADR-0001 ADR-0003"))):
            w = World(tmp, "part%d" % len(os.listdir(tmp)), {ARD_AT: doc(DEC)}, dict(three, **{"decisions/ADR-0002-c.md": adr(2, "accepted", "C.", 'supersedes: "%s"\n' % value)}))
            out = w.out()
            got = [int(i["source"][-1]) for i in out["items"] if i["kind"] == "adr"], sorted(p["kind"] for p in out["problems"])
            check(got == (stand, kinds), "supersedes: %r: %r" % (value, got))
    @part
    def part_30(tmp):
        # two teams, one key, the same words: each has its own entry, and touches no other
        files = {ARD_AT: doc(DEC, ("Contracts", "- One."), ("Open questions", "- [ ] radar: Redis not listed"))}
        a, b = World(tmp, "a", files, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")}), World(tmp, "b", files, {"x.md": "x"})
        b.ar = a.ar
        i, r = ([x for x in a.out()["items"] if x["kind"] == k][0] for k in ("statement", "review"))
        held = lambda: [(e["source"].split()[-1], e.get("specs"), e["outcome"]) for e in parse_ledger(text(os.path.join(a.ar, LEDGER)))[0]]
        a.record([ent(i, "not-needed", note="a"), ent(r, "needs-adr", adr="ADR-0001")]), b.record([ent(i, "applied", chapters=["ADR-0001"])])
        check(held() == [("Contracts", "acme/a-s", "not-needed"), ("review", "acme/a-s", "needs-adr"), ("Contracts", "acme/b-s", "applied")], "beside each other: %r" % held())
        commit(b.sp, {ARD_AT: files[ARD_AT].replace("- [ ]", "- [x]")})
        check(b.out()["over"] == [] and [u["source"] for u in b.out()["unknown"]] == ["ACME-17 ARD § Contracts", "ACME-17 ARD review"], "another team's request is not over with ours: %r" % b.out()["over"])
        for change in (dict(entries=[ent(i, "not-needed", note="other")]), dict(entries=[], drop=[{"source": i["source"], "digest": i["digest"]}])):
            git(a.ar, "switch", "-q", "-c", "docs/run")
            a.record(**change), git(a.ar, "switch", "-q", "main")
            check(a.out()["pending"] == ["docs/run"] and ("Contracts", "acme/b-s", "applied") in held(), "a run on a branch is seen: %r" % change)
            git(a.ar, "branch", "-q", "-D", "docs/run")
        # one an earlier release wrote says nothing of whose it is; ours takes its place, wherever it stands
        named, bare = dict(ent(i, "not-needed", note="a"), specs="acme/a-s"), ent(i, "refused", note="b")
        for old in ([named, bare], [bare, named], [bare]):
            commit(a.ar, {LEDGER: render_ledger(old)})
            code, err = a.record([ent(i, "not-needed", note="c")])
            check(code == 0 and held() == [("Contracts", "acme/a-s", "not-needed")], "one entry is left: %s %r" % (err, held()))
            commit(a.ar, {LEDGER: render_ledger(old + [dict(named, specs="acme/b-s")])})
            code, err = a.record([], drop=[{"source": i["source"], "digest": i["digest"]}])
            check(code == 0 and held() == [("Contracts", "acme/b-s", "not-needed")], "dropped, and another team's kept: %s %r" % (err, held()))
        with open(a.sp + ".json", "w", encoding="utf-8") as fh:
            json.dump({"entries": [ent(i, "not-needed", note="c")]}, fh)
        code, _, err = cli("--arch", a.ar, "--record", a.sp + ".json")
        check(code == 2 and "--specs" in err, "an entry of an ARD needs its specs repository named: %r" % err)
    @part
    def part_18(tmp):
        # moved and edited at once
        w = World(tmp, "both", {ARD_AT: doc(DEC, ("Contracts", "- The api owns every total."))}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
        w.record([ent(i, "applied", chapters=["ADR-0001"]) for i in w.out()["items"] if i["kind"] == "statement"])
        commit(w.sp, {ARD_AT: doc(DEC, ("Edge cases & risks", "- The api owns every total and discount."))})
        out = w.out()
        check([(i["prior"] or {}).get("text") for i in out["items"] if i["kind"] == "statement"] == ["The api owns every total."] and out["orphans"] == [], "moved and edited: %r" % out["orphans"])

    @part
    def part_19(tmp):
        # a slip in a heading takes nothing out of the chapters
        w = World(tmp, "slip", {ARD_AT: doc(DEC, ("Stack & invariants", "- One."), ("Contracts", "- Two."))}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old."), "GLOSSARY.md": "# G\n"})
        w.record([ent(i, "applied", chapters=["GLOSSARY"]) for i in w.out()["items"] if i["kind"] == "statement"])
        good = text(os.path.join(w.sp, ARD_AT))
        for heading in ("## Stack, invariants", "### Stack & invariants", "# Stack & invariants"):
            commit(w.sp, {ARD_AT: good.replace("## Stack & invariants", heading)})
            out = w.out()
            check(out["orphans"] == [] and [p["kind"] for p in out["problems"]] == ["section"], "a slip is said, and orphans nothing: %s: %r %r" % (heading, out["orphans"], out["problems"]))
        for heading in ("##\tStack & invariants", " ## Stack & invariants"):
            commit(w.sp, {ARD_AT: good.replace("## Stack & invariants", heading)})
            out = w.out()
            check(out["orphans"] == [] and out["problems"] == [], "a heading all the same: %r: %r" % (heading, out["problems"]))
        commit(w.sp, {ARD_AT: good.replace("key: ACME-17", "key: acme 17")})
        check(w.out()["orphans"] == [], "an ARD whose key cannot be read orphans nothing: %r" % w.out()["orphans"])
        commit(w.sp, {ARD_AT: good.replace("## Stack & invariants\n\n- One.\n", "")})
        check([(o["text"], o["why"]) for o in w.out()["orphans"]] == [("One.", "no longer in its ARD")], "a section taken out leaves its orphans: %r" % w.out()["orphans"])

        w = World(tmp, "links", {ARD_AT: doc(DEC, ("Stack & invariants", "- [STD-API-002 Lists](standards/l.md) and [their API](standards/l.md)\n- [PostgreSQL 16 is pinned](https://h/x)\n- See [A](u) for times."))},
                  {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old."), "standards/l.md": "---\nid: STD-API-002\n---\n# L\n"})
        check([i["text"] for i in w.out()["items"] if i["kind"] == "statement"] == ["[PostgreSQL 16 is pinned](https://h/x)", "See [A](u) for times."],
              "the standards that bind the work are no statement, a rule written as a link is: %r" % [i["text"] for i in w.out()["items"]])
        w.record([{"source": "ACME-17 ARD § Stack & invariants", "digest": digest("[STD-API-002 Lists](standards/l.md) and [their API](standards/l.md)"), "text": "t", "outcome": "applied", "chapters": ["STD-API-002"]}])
        check(w.out()["orphans"] == [], "nor is one recorded before gone from its ARD")

        w = World(tmp, "nowhere", {ARD_AT: doc(DEC, ("Contracts", "- One."))}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old."), "decisions/ADR-0002-b.md": adr(2, "accepted", "B.")})
        w.record([ent(i, "needs-adr", adr="ADR-0002") for i in w.out()["items"] if i["kind"] == "statement"])
        commit(w.ar, {"decisions/ADR-0002-b.md": None})
        check([i["waited_for"] for i in w.out()["items"] if i["kind"] == "statement"] == [{"adr": "ADR-0002", "status": "gone", "successor": None, "rejected": []}], "an ADR waited for that is gone")

    @part
    def part_20(tmp):
        # headings as people write them, a section given twice, and one no ARD has
        w = World(tmp, "heads", {ARD_AT: doc(("Stack & Invariants", "- One."), ("Contracts (PRD level)", "- Two."), ("Cross-repo/component approach", "- Three."),
                                             ("6. Edge cases and risks", "- Four."), ("**Contracts**", "- Five."), ("Risk and edges", "- Six."),
                                             ("Open Questions", "- [ ] departs from [ADR-0001 A](d.md)\n- [x] settled\n  - [ ] but not [ADR-0001 A](e.md)"))},
                  {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
        out = w.out()
        its, ard_lines = [i for i in out["items"] if i["kind"] == "statement"], text(os.path.join(w.sp, ARD_AT)).split("\n")
        check(sorted(i["text"] for i in its) == ["Five.", "Four.", "One.", "Three.", "Two."] and all(ard_lines[i["line"] - 1] == "- " + i["text"] for i in its)
              and {i["source"] for i in out["items"] if i["kind"] == "statement"} == {"ACME-17 ARD § " + n for n in SECTIONS}, "sections by any spelling: %r" % [(i["text"], i["line"], i["source"]) for i in its])
        check(len([i for i in out["items"] if i["kind"] == "review"]) == 2, "an open review under a ticked entry is one")
        check([(p["kind"], "Risk and edges" in p["detail"]) for p in out["problems"] if p["kind"] == "section"] == [("section", True)], "a section nobody knows is said: %r" % out["problems"])

    @part
    def part_21(tmp):
        # a decision the ARD withdrew, replaced or reworded since the harvest is not offered as live
        ads = ("### [AD#1]: T1\n\n**Rule:** rule 1.\n\n**Withdrawn:** gone\n\n### [AD#2]: T2\n\n**Rule:** rule 2.\n\n**Superseded by:** [AD#3]\n\n"
               "### [AD#3]: T3\n\n**Rule:** rule 3, and more.\n\n### [AD#4]: T4\n\n**Rule:** rule\n4.\n")
        w = World(tmp, "late", dict({ARD_AT: doc(("Architecture decisions", ads)), "architecture/index.yaml": "artifacts: []\n"},
                                    **{"architecture/decisions/ACME-17-AD%d.md" % n: rid(n) for n in range(1, 5)}), {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
        out = w.out()
        check([i["source"] for i in out["items"]] == ["ADR-0001", "ACME-17-AD4"] and [(u["ids"], [c["id"] for c in u["changed"]]) for u in out["unharvested"]]
              == [([], ["ACME-17-AD1", "ACME-17-AD2", "ACME-17-AD3"])], "changed since the harvest: %r %r" % ([i["source"] for i in out["items"]], out["unharvested"]))

    @part
    def part_22(tmp):
        # what a review asks for reaches whoever drafts the ADR
        q1 = "[`ADR-0001` Every interface is versioned by a header](https://h/o/r/blob/%s/decisions/ADR-0001-a.md)" % ("a" * 40)
        long = "the partner export cannot send a version header, " + "and says so at length " * 20 + "END"
        w = World(tmp, "ask", {ARD_AT: doc(("Open questions", "- [ ] %s: %s\n" % (q1, long)))}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
        r = [i for i in w.out()["items"] if i["kind"] == "review"]
        w.record([ent(r[0], "needs-adr", adr="ADR-0001")])
        led = text(os.path.join(w.ar, LEDGER))
        check("the partner export cannot send a version header" in led and "https" not in led, "the ledger keeps the words, not the link: %s" % led)
        got = w.needs("--specs", w.sp, "--specs-ref", "main") or [{}]
        check(got[0].get("text", "").endswith("END") and got[0].get("path") == ARD_AT and got[0].get("line") == r[0]["line"], "the whole request, and where it stands: %r" % got)
        rule = "rule 9, " + "at length " * 40 + "END"
        commit(w.sp, {"architecture/index.yaml": "artifacts: []\n", "architecture/decisions/ACME-17-AD9.md": rid(9, rule=rule)})
        commit(w.ar, {"decisions/ADR-0005-e.md": adr(5, "accepted", "Said " + "at length " * 40 + "END")})
        w.record([ent(i, "needs-adr", adr="ADR-0001") for i in w.out()["items"] if i["source"] in ("ACME-17-AD9", "ADR-0005")])
        got = {e["source"]: e for e in w.needs("--specs", w.sp, "--specs-ref", "main") or []}
        check([(got.get(k, {}).get("text", "")[-3:], got.get(k, {}).get("path")) for k in ("ACME-17-AD9", "ADR-0005")] == [("END", "architecture/decisions/ACME-17-AD9.md"), ("END", None)],
              "a record's and an ADR's request is whole too: %r" % got)
        # two reviews of one artifact are two reviews
        w.record([ent(r[0], "applied", chapters=["ADR-0001"])])
        commit(w.sp, {ARD_AT: doc(("Open questions", "- [x] %s: %s\n- [ ] %s: a nightly job has no caller to send one\n" % (q1, long, q1)))})
        check([i["prior"] for i in w.out()["items"] if i["kind"] == "review"] == [None], "a granted review is no earlier form of another one")
        w.record([ent(r[0], "refused", note="n")])
        commit(w.sp, {ARD_AT: doc(("Open questions", "- [ ] %s: %s, still\n" % (q1, long.replace("cannot", "can not"))))})
        check([(i["prior"] or {}).get("outcome") for i in w.out()["items"] if i["kind"] == "review"] == ["refused"], "a refused review reworded is the same one")

    @part
    def part_23(tmp):
        # dead decisions, however a chapter names them
        w = World(tmp, "dead", dict({ARD_AT: doc(("Architecture decisions", "### [AD#1]: T1\n\n**Rule:** rule 1.\n\n**Withdrawn:** x\n\n### [AD#2]: T2\n\n**Rule:** rule 2.\n"))},
                                    **{"architecture/index.yaml": "artifacts: []\n", "architecture/decisions/ACME-17-AD1.md": rid(1, "withdrawn"),
                                       "architecture/decisions/ACME-17-AD2.md": rid(2, more="promotion: rejected\npromoted_to: ADR-0009\n")}),
                  {"docs/adr/0005-use-outbox.md": "# Use outbox\n\n## Status\n\nSuperseded by [0006](0006-use-inbox.md)\n\n## Decision\n\nX.\n",
                   "docs/adr/0006-use-inbox.md": "# Use inbox\n\n## Status\n\nAccepted\n\n## Decision\n\nY.\n", "decisions/ADR-0008-y.md": adr(8, "deprecated", "Z."),
                   "standards/a.md": "# A\n\nAs ADR-0005 says.\nAnd ADR 5.\nBy [our rule](../decisions/ADR-0008-y.md).\nSee ACME-17 ARD [AD#2](u), [AD#1](u).\nOf ADR-0006.\n"})
        out = w.out()
        check([(c["line"], c["id"], c["successor"]) for c in out["stale_citations"]] == [(6, "ACME-17-AD1", None), (6, "ACME-17-AD2", None), (3, "0005-use-outbox", "0006-use-inbox"),
              (4, "0005-use-outbox", "0006-use-inbox"), (5, "ADR-0008", None)] or sorted((c["line"], c["id"], c["successor"] or "") for c in out["stale_citations"])
              == [(3, "0005-use-outbox", "0006-use-inbox"), (4, "0005-use-outbox", "0006-use-inbox"), (5, "ADR-0008", ""), (6, "ACME-17-AD1", ""), (6, "ACME-17-AD2", "")],
              "dead_by_any_name: %r" % [(c["line"], c["id"], c["successor"]) for c in out["stale_citations"]])
        check([i["cited_in"] for i in out["items"] if i["source"] == "0006-use-inbox"] == [["standards/a.md"]], "a numbered ADR is cited by its number: %r" % out["items"])
        # a citation moved is recorded, and one that comes back is seen
        c = out["stale_citations"][0]
        code, err = w.record([ent(c, "applied", chapters=["standards/a.md"])])
        check(code == 0 and len(w.out()["stale_citations"]) == 5, "a citation moved and written again is stale again: %s" % err)

    @part
    def part_24(tmp):
        # what a chapter was given and nothing decides any more, cited or not
        w = World(tmp, "gone", dict({ARD_AT: doc(DEC, ("Contracts", "- Stmt.\n- Moves."))}, **KB), {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old."), "GLOSSARY.md": "# G\n"})
        w.record([ent(i, "applied", chapters=["GLOSSARY"]) for i in w.out()["items"]])
        check(w.out()["orphans"] == [], "live, applied, no orphan")
        commit(w.sp, {ARD_AT: doc(DEC, ("Contracts", "- Stmt."), ("Edge cases & risks", "- Moves."))})
        out = w.out()
        check(out["items"] == [] and out["orphans"] == [], "a statement moved to another section is the same one: %r %r" % (out["items"], out["orphans"]))
        commit(w.sp, {ARD_AT: None, "specifications/PRD-ACME-18-y/ard.md": doc(DEC, key="ACME-18"), "architecture/decisions/ACME-17-AD1.md": rid(1, "withdrawn")})
        commit(w.ar, {"decisions/ADR-0001-a.md": adr(1, "deprecated", "Old.")})
        check(sorted(o["source"] for o in w.out()["orphans"]) == ["ACME-17 ARD § Contracts", "ACME-17 ARD § Contracts", "ACME-17-AD1", "ADR-0001"],
              "a withdrawn record, a deprecated ADR and a deleted ARD leave orphans: %r" % w.out()["orphans"])
        commit(w.ar, {"GLOSSARY.md": "# G\n\nOf ADR-0001.\n"})
        out = w.out()
        check("ADR-0001" not in [o["source"] for o in out["orphans"]] and [c["entries"] for c in out["stale_citations"]] == [[{"source": "ADR-0001", "digest": next(
              e["digest"] for e in parse_ledger(text(os.path.join(w.ar, LEDGER)))[0] if e["source"] == "ADR-0001")}]], "one cited is a stale citation alone, naming its entry: %r" % out["stale_citations"])

    @part
    def part_25(tmp):
        # an earlier run, whatever it changed
        w = World(tmp, "pend", {ARD_AT: doc(("Contracts", "- Stmt.\n- Two."))}, {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old.")})
        its = w.out()["items"]
        w.record([ent(i, "not-needed", note="n") for i in its])
        for name, plan, drop in (("docs/outcome", [ent(its[0], "applied", chapters=["ADR-0001"])], []), ("docs/drop", [], [{"source": its[1]["source"], "digest": its[1]["digest"]}])):
            git(w.ar, "switch", "-q", "-c", name)
            w.record(plan, drop)
            git(w.ar, "switch", "-q", "main")
            check(w.out()["pending"] == [name], "pending: %s: %r" % (name, w.out()["pending"]))
            git(w.ar, "merge", "-q", "--squash", name), commit(w.ar, {}, "squash")
            check(w.out()["pending"] == [], "landed by a squash: %s: %r" % (name, w.out()["pending"]))
            git(w.ar, "branch", "-q", "-D", name)

        # a run that changed a note alone, or set an outcome back to one the ledger once held
        now = next(e for e in parse_ledger(text(os.path.join(w.ar, LEDGER)))[0] if e["source"] == its[0]["source"])
        for name, entry in (("docs/cited", {"source": "citation of ADR-0009 in x.md", "digest": "9" * 16, "text": "t", "outcome": "applied", "chapters": ["ADR-0001"], "note": "on docs/cited"}), ("docs/note", dict(now, note="and why")), ("docs/back", dict(ent(its[0], "not-needed", note="n")))):
            git(w.ar, "switch", "-q", "-c", name)
            w.record([entry])
            git(w.ar, "switch", "-q", "main")
            check(w.out()["pending"] == [name], "pending: %s: %r" % (name, w.out()["pending"]))
            git(w.ar, "merge", "-q", "--squash", name), commit(w.ar, {}, "squash")
            check(w.out()["pending"] == [], "landed by a squash: %s: %r" % (name, w.out()["pending"]))
            git(w.ar, "branch", "-q", "-D", name)

        # the file as it stands
        path = os.path.join(w.ar, LEDGER)
        for was, more in (("", "empty"), ("# mine\n", "a comment alone"), (HEADER.replace("\n", "\r\n"), "CRLF")):
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(was)
            os.chmod(path, 0o664)
            code, err = w.record([ent(its[0], "not-needed", note="n")], land=False)
            now = text(path)
            check(code == 0 and len(parse_ledger(now)[0]) == 1 and now.startswith(was[:6]) and os.stat(path).st_mode & 0o777 == 0o664
                  and ("\r\n" in now) == ("\r\n" in was) and "\r" not in now.replace("\r\n", ""), "written over %s: %s %r" % (more, err, now))
    check(digest("see `src/a/b.ts:10-12` now") == digest("see `src/a/b.ts:44` now") != digest("see `src/a/c.ts:44` now") and digest("[a](x/b.ts#L10-L12)") == digest("[a](x/b.ts#L7)"),
          "a line number that moved changes no statement")
    check(digest("at metrics.acme.sh:9090") != digest("at metrics.acme.sh:9100") and digest("db.acme.rs:5432") != digest("db.acme.rs:5433") and digest("src/run.sh:9") == digest("src/run.sh:10"), "a host's port is no line")
    check(_shown("use `x` and `y` per [`a` b](u) now") == "use `x` and `y` per a b now", "only a link's words lose their marks: %r" % _shown("use `x` and `y` per [`a` b](u) now"))
    check(digest("on https://h.example.sh:443/x") != digest("on https://h.example.sh:80/x") and digest("port 80") != digest("port 81"), "a port is no line number")
    for body, want in (("Architecture governance: kb @ abc1234 (2026-01-01)\nTimes are UTC.\n", [(2, "Times are UTC.")]),
                       ("Architecture governance: kb @ abc1234 (2026-01-01). All writes go through the outbox.\n", [(1, "All writes go through the outbox.")]),
                       ("- **Architecture governance:** kb @ abc1234\n  - Postgres 16 is pinned.\n  - Redis too.\n- b\n", [(2, "Postgres 16 is pinned."), (3, "Redis too."), (4, "b")]),
                       ("Architecture governance: acme-arch — all writes go through the outbox (ADR-0004), retries too.\n", [(1, "all writes go through the outbox (ADR-0004), retries too.")]),
                       ("Architecture governance: kb @ abc1234, 2026-01-01 — [A](u), [B](v) and [C](w)\n", []), ("Architecture governance: [kb](u) @ abc1234 (2026-01-01)\n", []),
                       ("Rules:\n - a\n - b\n", [(1, "Rules:"), (2, "a"), (3, "b")]), ("- a\n - b\n  - in b\n", [(1, "a"), (2, "b"), (3, "in b")]), ("1. a\n   - in a\n2. b\n", [(1, "a - in a"), (3, "b")]),
                       ("Architecture governance: kb @ abc1234 (2026-01-01) — [STD-API-002 Lists](u), [`STD-DATA-001` X](v)\n", []),
                       ("- Architecture governance: kb (not a git checkout)\n  - [STD-API-002 Lists](u)\n", [(2, "[STD-API-002 Lists](u)")]),
                       (" - a\n - b\n   - in b\n\npara\n\n  - c\n  - d\n- e\n", [(1, "a"), (2, "b - in b"), (5, "para"), (7, "c"), (8, "d"), (9, "e")]),
                       ("- a\n\n  para of a\n  1. of a\n", [(1, "a para of a 1. of a")])):
        check(statements(body) == want, "governance and indented lists: %r: %r" % (body, statements(body)))

    @part
    def part_git_runs_nothing(tmp):
        # git runs nothing the configuration names, and what a clone lacks is never read as not there
        w = World(tmp, "lab", dict({ARD_AT: doc(DEC, ("Contracts", "- Stmt."), ("Open questions", "- [ ] radar: Kafka not listed"))}, **KB), {"decisions/ADR-0001-a.md": adr(1, "accepted", "Old."), ".gitignore": "out/\n"})
        w.record([ent(i, "not-needed", note="n") for i in w.out()["items"] if i["source"] == "ADR-0001"])
        git(w.ar, "switch", "-q", "-c", "docs/apply-1")
        w.record([ent(i, "not-needed", note="n") for i in w.out()["items"]])
        git(w.ar, "switch", "-q", "main")
        for d in (w.sp, w.ar):
            git(d, "config", "remote.origin.url", "file:///nowhere/x")  # no repository's name, as in the clones
        full = w.out()
        check(full["pending"] == ["docs/apply-1"] and len(full["items"]) == 3, "a branch waits, and three items: %r" % full)

        def asked(sp, ar):
            both = "--specs", sp, "--specs-ref", "main", "--arch", ar, "--arch-ref", "main"
            return [cli(*both, "--collect"), cli(*both, "--needs-adr"), cli("--arch", ar, "--arch-ref", "main", "--reviews", os.path.join(w.sp, ARD_AT))]
        want = asked(w.sp, w.ar)
        os.mkdir(os.path.join(tmp, "s")), os.mkdir(os.path.join(tmp, "a"))
        (sps, fetched_s), (ars, fetched_a) = H.lab_partial(w.sp, os.path.join(tmp, "s")), H.lab_partial(w.ar, os.path.join(tmp, "a"))
        sps, ars = dict(sps), dict(ars)
        for name in ars:
            git(ars[name], "branch", "-q", "docs/apply-1", "origin/docs/apply-1"), git(ars[name], "update-ref", "-d", "refs/remotes/origin/docs/apply-1")
        for sn, sp in sps.items():
            for an, ar in ars.items():
                for n, (got, exp) in enumerate(zip(asked(sp, ar), want)):
                    check(got == exp or got[0] == 2 and got[1] is None and "partial clone" in got[2] and ":" in sn + an,
                          "a %s specs clone and a %s architecture one answer %d as full ones do, or say what they lack: %r" % (sn, an, n, got))
        check(not fetched_s() and not fetched_a(), "nothing is fetched")
        git(w.ar, "switch", "-q", "--orphan", "alone")
        commit(w.ar, {LEDGER: render_ledger([{"source": "ADR-0009", "digest": "9" * 16, "outcome": "not-needed", "note": "n"}])})
        git(w.ar, "switch", "-q", "main")
        check(w.out()["pending"] == ["alone", "docs/apply-1"], "a branch with no commit in common waits too: %r" % w.out()["pending"])
        git(w.ar, "branch", "-q", "-D", "alone")
        for d in (w.sp, w.ar):
            os.mkdir(d + "-lab")
        rans = [H.lab_hostile(d, d + "-lab") for d in (w.sp, w.ar)]
        got = asked(w.sp, w.ar)
        got[0][1].update(specs=want[0][1]["specs"], arch=want[0][1]["arch"])  # the lab signed both commits
        code, err = w.record([ent(i, "applied", chapters=["GLOSSARY"]) for i in full["items"]], land=False)
        names = [ran() for ran in rans]
        check(got == want and names == [[], []] and code == 2 and "no file answers" in err, "no program run: %r %r %r" % (got, names, err))
        # an ignored file answers to no name; where the ignore file is neither here nor fetched, the run says so
        for more, want_code in (({"new/GLOSSARY.md": "# G\n"}, 0), ({"new/GLOSSARY.md": None, "out/GLOSSARY.md": "# G\n"}, 2)):
            for p, body in more.items():
                p = os.path.join(w.ar, p)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                os.remove(p) if body is None else open(p, "w").close()
            code, err = w.record([ent(i, "applied", chapters=["GLOSSARY"]) for i in full["items"]], land=False)
            check(code == want_code, "a new file answers to its name, and an ignored one does not: %r %s" % (more, err))
        blobless = ars["blob:none"]
        os.makedirs(os.path.join(blobless, "out"))
        open(os.path.join(blobless, "out", "GLOSSARY.md"), "w").close()
        git(blobless, "read-tree", "main")
        plan = os.path.join(tmp, "plan.json")
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"entries": [ent(i, "applied", chapters=["GLOSSARY"]) for i in full["items"]]}, fh)
        code, _, err = cli("--arch", blobless, "--record", plan, "--specs", w.sp, "--check")
        check(code == 2 and "partial clone" in err, "an ignore file the clone lacks: %r %s" % (code, err))
        # the ledger of main is here and the branch's is not: whether the branch holds one more entry is not known
        for name in ("blob:none", "tree:0"):
            H.lab_fetch(ars[name], "reset", "-q", "--hard")
            code, out, err = cli("--specs", w.sp, "--specs-ref", "main", "--arch", ars[name], "--arch-ref", "main", "--collect")
            check(code == 2 and "partial clone" in err, "a branch whose ledger a %s clone lacks: %r %r %s" % (name, code, out and out["pending"], err))
        # a credential, wherever origin's URL holds it, is in no name
        odd = ("", "/", "#", "?", "@", ":", "/#", "#/", ".", " ")
        shapes = ("https://u:%s@h.example/o/r.git", "https://%s@h.example/o/r", "https://u:%s@h.example", "https:/u:%s@h.example/o/r.git", "u:%s@h.example/o/r.git",
                  "u:%s@h.example:o/r.git", "%s@h.example:o/r.git", "ssh://git:%s@h.example:22/o/r.git")
        for url in [shape % ("SECRET%sSECRET%sSECRET" % (a, b)) for shape in shapes for a in odd for b in odd] + [
                "https://h.example/o/r.git?private_token=SECRET", "https://h.example/o/r.git#SECRET", "https://h.example/o/r.git?x=a@SECRET", "https://h.example:8443", "https://h.example", "ext::sh -c SECRET@h/x"]:
            got = _path_in(url)
            check(got in (None, "o/r"), "a credential in a repository's name: %s: %s" % (url, got))

    @part
    def part_planted_names(tmp):
        """No name of either repository's is printed that is not fit to be read, and what is printed can be recorded."""
        sp, ar, X, O, js = os.path.join(tmp, "specs"), os.path.join(tmp, "arch"), H.PLANT, H.ODD, lambda v: json.dumps(v, ensure_ascii=False)
        for r in (sp, ar):
            os.makedirs(r), init(r)
        ard = ("---\ntitle: T\nkey: %s\nkind: ard\n---\n\n# T\n\n## Architecture decisions\n\n### [AD#1]: One\n\n**Binds:** b\n\n**Prevents:** p\n\n**Rule:** r%s\n\n**Alternatives:** a\n\n"
               "## Contracts\n\n- A list answers with a cursor%s " + "long " * 400 + "\n\n## Odd%s\n\nx\n\n## Open questions\n\n- [ ] Departs from [ADR-0001 A](https://h.example/x) \u2014 why%s\n")
        rec = "---\nid: %s\ntitle: %s\nstatus: accepted\nscope: prd\nprd: ACME-1\nsource: %s\n%s---\n# T\n\n**Rule:** r%s\n\nSource: x\n"
        one, odd = "specifications/PRD-ACME-1-a/ard.md", "specifications/PRD-ACME-2-b%s/ard.md" % X
        commit(sp, {one: ard % ("ACME-1", O, O, O, O), odd: ard % ("ACME-2", "", "", "", ""), "specifications/PRD-ACME-3-c%s/ARD.md" % X: "x\n",
                    S.DECISIONS + "ACME-1-AD1.md": rec % ("ACME-1-AD1", js("One" + O), one, "", O), S.DECISIONS + "ACME-1-AD5.md": rec % ("ACME-1-AD5", "Five", js(one), "promotion: proposed\npromoted_to: %s\n" % js("ADR-9" + X), ""),
                    S.DECISIONS + "x%s.md" % X: rec % (js("ACME-1-AD7" + X), "Seven", js("specifications/y%s.md" % X), "", ""), S.DECISIONS + "ACME-1-AD8.md": rec % ("ACME-1-AD8", "Eight", js("specifications/y%s.md" % X), "", "")})
        adr = "---\n%sstatus: %s\n%s---\n# %s\n\n## Decision\n\nD%s.\n"
        old = {"source": "ADR-0099", "digest": "9" * 16, "outcome": "applied", "chapters": ["standards/s%s.md" % X[13:]], "note": "n" + O.replace("\n", " ")}
        ledger = render_ledger([old, {"source": "ACME-1 ARD review", "text": "w" + O, "digest": "8" * 16, "outcome": "needs-adr", "adr": "ADR-0001"}, dict(old, source="ADR-0098", digest="7" * 16, outcome="refused", note="n"),
                                       {"source": "ADR 7", "digest": digest("Seven \u2014 D."), "outcome": "not-needed", "note": "settled under the id it had"}])
        commit(ar, {"docs/adr/ADR-0001-a.md": adr % ("id: ADR-0001\n", "accepted", "superseded_by: %s\n" % js("nobody" + O), "A" + O, O), "docs/adr/0004-d%s.md" % X: adr % ("", "accepted", "", "Four", ""),
                    "docs/adr/0005-e.md": adr % ("id: %s\n" % js("ADR-5" + X), "superseded", "", "Five", ""), "docs/adr/0006-f.md": adr % ("id: %s\n" % js("ADR-6" + X), "accepted", "", "Six", ""), "docs/adr/0006-g.md": adr % ("", "accepted", "", "Other six", ""),
                    "docs/adr/0007-h.md": adr % ("id: ADR 7\n", "accepted", "", "Seven", ""),
                    "standards/s%s.md" % X: "ADR-0001 and ADR-0005 and ACME-1 ARD \u00a7 Contracts\n", "standards/data model.md": "ADR-0001 says so, ADR-0005 too%s\n" % O, LEDGER: ledger})
        git(ar, "checkout", "-q", "-b", "docs/apply$(id)\u202e")
        commit(ar, {LEDGER: ledger + render_ledger([dict(old, digest="6" * 16)])[len(HEADER):]})
        git(ar, "checkout", "-q", "main")
        at = ("--arch", ar, "--arch-ref", "main")
        got = {}
        for what in (("--collect", "--specs", sp, "--specs-ref", "main"), ("--needs-adr",), ("--needs-adr", "--specs", sp, "--specs-ref", "main"), ("--reviews", os.path.join(sp, one))):
            r = subprocess.run([sys.executable, me, *at, *what], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            check(r.returncode == 0 and H.lab_leaks(r.stdout) + H.lab_leaks(r.stderr) == [], "%s prints no name that is not fit to be read: %r" % (what[0], (r.returncode, H.lab_leaks(r.stdout) + H.lab_leaks(r.stderr))))
            got[what[0]] = json.loads(r.stdout) if r.returncode == 0 else {}
        c, hid = got["--collect"], "a file in %s whose name is outside the safe class"
        adrs = [i["source"] for i in c.get("items", []) if i["kind"] == "adr"]
        check(adrs == ["0006-g", "ADR-0001", "ADR-0004"], "an ADR whose name is unfit goes by its number, where no other has it: %s" % adrs)
        told = {(p["kind"], p["file"]) for p in c.get("problems", [])}
        check({("invalid-id", "docs/adr/0006-f.md"), ("unfit-name", hid % "standards/"), ("invalid-id", hid % (H.KB + "/decisions/")), ("unparseable", hid % "specifications/")} <= told, "what is left out is told of: %s" % sorted(told))
        check(sorted((s["id"], s["path"]) for s in c.get("stale_citations", [])) == [("ADR-0005", '"standards/data model.md"')] and next((i["cited_in"] for i in c.get("items", []) if i["source"] == "ADR-0001"), 0) == ['"standards/data model.md"'],
              "a chapter with a space in its name is read like any: %s" % c.get("stale_citations"))
        texts = [i["text"] for i in c.get("items", []) if i["source"] == "ACME-1 ARD \u00a7 Contracts"]
        check(len(texts) == 1 and len(texts[0]) > 1900 and texts[0].startswith("A list answers with a cursor and more[2J long"), "a statement comes whole: %r" % [t[:60] for t in texts])
        check(c.get("pending") == ["a branch whose name is outside the safe class"], "a branch holds the run up under any name: %s" % c.get("pending"))
        check([x["adr"] for x in c.get("waiting", [])] == ["an id outside the safe class"], "a record's ADR: %s" % c.get("waiting"))
        # what the list gives can be written as it stands, and is settled then
        plan = os.path.join(tmp, "plan.json")
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"entries": [{k: i[k] for k in ("source", "digest", "text")} | {"outcome": "applied", "chapters": i["cited_in"] or ["standards/data model.md"]} for i in c.get("items", [])]}, fh)
        r = cli("--arch", ar, "--record", plan, "--specs", sp)
        commit(ar, {})
        r2 = cli("--specs", sp, "--specs-ref", "main", *at, "--collect")
        check(r[0] == r2[0] == 0 and r2[1]["items"] == [] and r2[1]["done"] == len(c.get("items", [])) + c["done"], "every item can be recorded: %s %s %s" % (r[2], r2[2], [i["source"] for i in (r2[1] or {}).get("items", [])]))
        commit(ar, {LEDGER: ledger.replace("source: ADR-0099", "source: " + json.dumps("ADR-0099\u202e"))})
        r = cli("--specs", sp, "--specs-ref", "main", *at, "--collect")
        check(r[0] == 0 and [(p["kind"], p["line"]) for p in r[1]["problems"] if p["kind"] == "ledger"] == [("ledger", 3)], "a source that cannot be read is a fault of the ledger: %s" % (r[1] and r[1]["problems"]))
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"entries": [{"source": "ADR-0001", "digest": "1" * 16, "outcome": "applied", "chapters": ["x" + X.replace("\n", " ")]}]}, fh)
        commit(ar, {LEDGER: ledger})
        code, _, err = cli("--arch", ar, "--record", plan, "--specs", sp)
        check(code == 2 and err.count("\n") == 1 and err.rstrip("\n").isprintable(), "an exit 2 is one line that can be read: %r" % err)

    @part
    def part_left_out(tmp):
        """An ADR that is there and is left out for its id is not gone: what was settled of it stands, and is asked again of nobody."""
        sp = os.path.join(tmp, "specs")
        os.makedirs(sp), init(sp)
        commit(sp, {"specifications/README.md": "x\n"})
        adr = lambda title, id_="": "---\n%sstatus: accepted\n---\n# %s\n\n## Decision\n\nD.\n" % (id_, title)
        settled = lambda source, title, outcome: dict({"source": source, "digest": digest("%s \u2014 D." % title), "outcome": outcome}, **({"chapters": ["GLOSSARY"]} if outcome == "applied" else {"note": "n"}))
        rows = (("words before the number", {"ADR 0001 record.md": "R", "ADR 0002 use an outbox.md": "O"}, ("ADR 0001 record", "R"), ("ADR 0002 use an outbox", "O"), []),
                ("one number twice", {"0002 - use an outbox.md": "O", "0002 - use a ledger.md": "L"}, ("0002 - use an outbox", "O"), ("0002 - use a ledger", "L"), []),
                ("a second one comes", {"0002 - use an outbox.md": "O", "0002-other.md": "T"}, ("0002 - use an outbox", "O"), None, ["0002-other"]))
        for n, (what, files, one, two, waits) in enumerate(rows):
            ar = os.path.join(tmp, "arch%d" % n)
            os.makedirs(ar), init(ar)
            commit(ar, dict({"docs/adr/" + f: adr(t) for f, t in files.items()}, **{"GLOSSARY.md": "# G\n\nD.\n", LEDGER: render_ledger([settled(*x, outcome) for x, outcome in ((one, "applied"), (two, "not-needed")) if x])}))
            at = ("--specs", sp, "--specs-ref", "main", "--arch", ar, "--arch-ref", "main", "--collect")
            code, out, err = cli(*at)
            check(code == 0 and out["orphans"] == out["over"] == [] and [(e["source"], e["why"]) for e in out["unknown"]] == [(x[0], "its ADR is there, and is left out for its id") for x in (one, two) if x]
                  and [i["source"] for i in out["items"]] == waits, "left_out: %s: %s %s" % (what, err, out and {k: out[k] for k in ("orphans", "over", "unknown", "items")}))
            commit(ar, {"docs/adr/" + next(f for f, t in files.items() if t == one[1]): adr(one[1], "id: ADR-0077\n")})
            code, out, err = cli(*at)
            check(code == 0 and out["done"] == 1 and one[0] not in [e["source"] for e in out["unknown"]], "left_out: %s: settled as before once it has an id: %s %s" % (what, err, out and (out["done"], out["unknown"])))

    @part
    def part_long_lines(tmp):
        """A line made to hurt, in an ARD, an ADR or a chapter, costs a moment, and a value too long to be read is told of."""
        for what, f in (("digest", lambda: digest("x@" * 20000)), ("a radar's review", lambda: UNLISTED_RE.search("radar: " * 6000))):
            was = time.process_time()
            f()
            check(time.process_time() - was < 3, "%s of a line made to hurt: %.1f s" % (what, time.process_time() - was))
        sp, ar = os.path.join(tmp, "specs"), os.path.join(tmp, "arch")
        for r in (sp, ar):
            os.makedirs(r), init(r)
        hurt = [(u * 16000)[:16000] + "!" for u in ("[", "[A-1 ", "_", "1", "1.", "-", "|-", "x@", "radar: ", "[x](", "a/")] + ["x" + u * 16000 + "y" for u in (" ", "\t")]
        commit(sp, {"specifications/PRD-ACME-1-a/ard.md": "---\nkey: ACME-1\n---\n# T\n\n## Architecture decisions\n\n### [AD#1]: One%sone\n\n**Binds:** b\n\n**Prevents:** p\n\n**Rule:** r%sr\n\n**Alternatives:** a\n\n## Contracts\n\n%s\n\n## Open questions\n\n%s\n" % (" " * 16000, "\t" * 16000, "\n\n".join(hurt), "\n\n".join("- [ ] " + h for h in hurt))})
        commit(ar, dict({"docs/adr/%04d-a.md" % n: "---\nid: ADR-%04d\nstatus: accepted\nsupersedes: %s\nsuperseded_by: %s\n---\n# A\n\n## Status\n\nAccepted, superseded by %s\n\n## Decision\n\nD.\n\nProposes to supersede: %s\n" % (n, h, h, h, h)
                         for n, h in enumerate(hurt, 1)}, **{"docs/adr/0100-b.md": "---\nid: ADR-0100\nstatus: accepted\nsupersedes: [%s]\n---\n# B\n\n## Decision\n\nD.\n" % ", ".join("ADR-%04d" % n for n in range(101, 160))}))
        try:
            r = subprocess.run([sys.executable, me, "--specs", sp, "--specs-ref", "main", "--arch", ar, "--arch-ref", "main", "--collect"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=25)
        except subprocess.TimeoutExpired:
            check(False, "a line made to hurt stalls --collect")
            return
        out = json.loads(r.stdout or "{}")
        told = [p["file"] for p in out.get("problems", []) if "is longer than 2,000 characters" in p["detail"]]
        check(r.returncode == 0 and len(set(told)) == len([h for h in hurt if h[1] not in " \t"]) and "docs/adr/0100-b.md" not in told, "a value too long to be read is told of: %s %s" % (told, r.stderr[-300:]))

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(2, min(6, os.cpu_count() or 2))) as pool:
        list(pool.map(run_part, parts))
    if failures:
        print("architecture-apply selftest: FAIL")
        for f in failures:
            print("  " + f)
        return 1
    print("architecture-apply selftest: PASS")
    return 0


def main():
    ap = argparse.ArgumentParser(description="What an architecture repository's chapters do not carry yet, and the ledger of what they do.")
    ap.add_argument("--specs", help="the specs repository's top level")
    ap.add_argument("--specs-ref", help="the specs ref to read: its default branch")
    ap.add_argument("--arch", help="the architecture repository's top level")
    ap.add_argument("--arch-ref", help="the architecture ref to read: its default branch")
    ap.add_argument("--collect", action="store_true", help="print every item the ledger holds no outcome for")
    ap.add_argument("--origin-heads", metavar="FILE", help="with --collect: what git ls-remote --heads origin printed, so that a branch origin has no more is not taken for one that waits")
    ap.add_argument("--record", metavar="PLAN", help="write the outcomes a plan file names into applied.yaml")
    ap.add_argument("--check", action="store_true", help="with --record: validate the plan and write nothing")
    ap.add_argument("--reviews", metavar="ARD", help="print an ARD file's open architecture reviews with their outcomes")
    ap.add_argument("--needs-adr", action="store_true", help="print the ADRs a review asked to supersede")
    ap.add_argument("--selftest", action="store_true", help="run the built-in fixtures and exit")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(errors="backslashreplace")
    except AttributeError:
        pass
    if a.selftest:
        return selftest()
    modes = [m for m in ("collect", "record", "reviews", "needs_adr") if getattr(a, m)]
    if len(modes) != 1 or not a.arch or (a.check and not a.record):
        print("architecture-apply: give --arch and exactly one of --collect, --record, --reviews, --needs-adr "
              "(--check only with --record)", file=sys.stderr)
        return 2
    try:
        if a.record:
            out = record(a.arch, a.record, a.check, a.specs)
        elif not a.arch_ref:
            raise Abort("--%s needs --arch-ref" % modes[0].replace("_", "-"))
        elif a.reviews:
            out = reviews(a.arch, a.arch_ref, a.reviews)
        elif a.needs_adr:
            if bool(a.specs) != bool(a.specs_ref):
                raise Abort("--needs-adr takes --specs and --specs-ref together")
            out = needs_adr(a.arch, a.arch_ref, a.specs, a.specs_ref)
        else:
            if not (a.specs and a.specs_ref and a.arch_ref):
                raise Abort("--collect needs --specs, --specs-ref and --arch-ref")
            out = collect(a.specs, a.specs_ref, a.arch, a.arch_ref, H.origin_heads(a.origin_heads))
    except Exception as e:  # anything unexpected is "could not run", never a partial result
        print(H.not_run("architecture-apply", e), file=sys.stderr)
        return 2
    print(json.dumps(H.printed(out, HOW), indent=2))  # ASCII-escaped: valid JSON on any stdout encoding
    return 0


if __name__ == "__main__":
    sys.exit(main())
