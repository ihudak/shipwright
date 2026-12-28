#!/usr/bin/env python3
"""epic-coverage.py — what a PRD requires, which of its Epics takes each requirement, and the table that says so.

  epic-coverage.py inventory --prd <prd.md> [--spec <specification.md>] --out <file>
  epic-coverage.py compare --dir <PRD folder> --inventory <file> --out <file>
  epic-coverage.py write --dir <PRD folder> --inventory <file> [--new <KEY>]... [--refined <KEY>]... [--later <ID>=<KEY>]...
                         [--settled <ID>]... [--settled-file <file>] [--specs <root> --onto <ref>] [--key <PRD-KEY>] --out <file>
  epic-coverage.py --selftest

It implements workflows-core's epic-coverage reference; a change to its output is a change there, and to --selftest.
It judges nothing: whether a requirement fits an Epic, and whether a gap matters, is its caller's to say.

inventory reads each live requirement of a PRD and, with --spec, of its PRD-level specification, by the item patterns of
lineage-kinds.json (lineage.py beside this script): {source, requirements: [{id, type, title, text}], replaced: {id: the
id that replaces it, or null}}. An item marked `Superseded by` or `Withdrawn` is no requirement, and nor is what stands
under one; a specification's test cases are left out.

compare reads the `epic.md` of each `EPIC-` folder directly under --dir and says {epics: [{key, title, path, criteria,
stories, covers, kept_whole, unreadable}], uncovered: [ids], replaced: {KEY: [{id, by}]}, unknown: {KEY: [ids]}, counts}.
An Epic covers each id its `## Covers` names, and each criterion of a story it names there while naming none of that
story's criteria; a specification's story is taken by each Epic that takes a criterion of it, whose rows show what is
left of it. `unreadable` says why the ids of one could not be told; nothing is said to be covered by it.

write brings `_coverage.md` in step with every `## Covers` and changes nothing else in it: a row whose Epics did not
change keeps its bytes, and the text around the table stands. In a row's *Covered by*, `; `-separated, stand the Epics
that cover it, each with a label and whatever a run wrote after it, and `to add by refining <KEY>` for a part, or the
whole, an Epic still has to take: while one stands there the row is a gap, and it goes once that Epic covers the id.
--later writes one. --settled ends one, and --settled-file gives many of its ids, one on a line. --new and --refined name the Epics this run wrote. With --onto, a table another run
has changed on <ref> since this branch left it is taken from there, and this run's rows and notes are laid on it, with each
Epic only that run changed read as <ref> holds it: that is how two runs on one PRD are brought together. Where nobody
changed it, --onto changes nothing.
It says {counts, changed, added, dropped, kept_gap, gaps: {KEY: [ids]}, unowned: [ids], unreadable}; kept_gap are the
rows an Epic covers and a note of a run keeps open in words this script does not read.

Python standard library only, 3.9 on. git runs through lineage.py's inert read, and only with --onto.
Exit 0: it ran, one line on stdout. Exit 2: it could not run, and stderr holds one line, "epic-coverage: not run (<why>)".
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
import tempfile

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
_KEY = r"[A-Z][A-Z0-9_]*(?:-\d+)+"
KEY = re.compile(_KEY + r"\Z")
TYPES = {"US": "story", "AC": "criterion", "SM": "metric", "SMC": "metric", "UC": "use-case", "FR": "functional"}
GAP, DONE, NONE = "❌ gap", "✅", "—"


class NotRun(Exception):
    """Why the script could not do what it was asked, in one line."""


def _lineage():
    path = os.path.join(HERE, "lineage.py")
    spec = importlib.util.spec_from_file_location("lineage_for_coverage", path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as exc:
        raise NotRun(f"{path} cannot be loaded: {exc}")
    return module


L = _lineage()


def read(path):
    """A file's text with \\n line endings and no byte order mark."""
    return _plain(_raw(path))


def _raw(path):
    try:
        with open(path, encoding="utf-8", newline="") as fh:
            return fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        raise NotRun(f"cannot read {path}: {exc}")


def _plain(text):
    return text.removeprefix("\ufeff").replace("\r\n", "\n")


def shown(path):
    """An id path as a table writes it: ('US#1',) is [US#1], ('U01', 'AC02') is [U01/AC02]."""
    return "[" + "/".join(path) + "]"


def norm(cited):
    """An id in any of its written forms, as one tuple: [U01]/[AC02] and [U1/AC2] are the same."""
    return L._id_path(cited)


# ---------------------------------------------------------------- inventory

_ID = r"\[((?:US|UC|FR|SM|SMC|AC)#\d+)\]"
_DATE = r"(?:\s+\d{4}-\d\d-\d\d)?"
_BY = re.compile(r"Superseded by:?(?:\*\*)?:?\s+((?:\[[^\]]*\]/?)+|[A-Z]+#?\d+)")
# What prd-format puts into the text of a requirement that binds nothing, `**Superseded by:** [AC#9]` and `**Withdrawn:** why`,
# in the ways people write it. The bold word alone is a status a screen shows, and plain prose is prose.
_DEAD = re.compile(r"\*\*Superseded by:?\*\*:?\s*(?:\[|[A-Z]+#\d)|\*\*Superseded by:?\s*\[?[A-Z]+#\d+\]?[^*]*\*\*|\*\*Withdrawn%s:\*\*|\*\*Withdrawn%s\*\*:"
                   r"| \u2014 Superseded by \[| \u2014 Withdrawn \d{4}-" % (_DATE, _DATE))
_OPENS = re.compile(r"^(?:#{2,6}\s+|\s*(?:[-*+]|\d+[.)])\s+|(?=\*\*))(\*\*)?" + _ID)  # a heading, a list item or a bold lead
_IN_TABLE = re.compile(r"^\s*\|\s*(\*\*)?" + _ID)


def _prd_items(text):
    """([(id, its text, whether it binds nothing)] in the PRD's order, [each id the PRD names that opens no item]). An item
    runs from the line that opens it to the next that opens one, a heading, a label over a group, or a rule. An id may open
    several, a list of the scope and the requirement itself. The requirement is the one in a section of requirements, else one
    outside: the first heading there, else the first list item, else the first row of a table. Its text and its mark are
    read there, and nowhere else."""
    row = L.kinds()["prd"]
    label = re.compile(row["label"])
    notes = [re.compile(p) for p in row["notes"]]
    lines = L._strip_frontmatter(text).split("\n")
    code = L._coded(lines, lambda ln: bool(_OPENS.search(ln)))
    found, at, below, home = [], None, None, False  # found: [how sure it is the requirement, where it opens, id, its lines]
    for i, line in enumerate(lines):
        h = None if i in code else L.HEADING.match(line)
        if h and (below is None or len(h.group(1)) <= below):
            below = len(h.group(1)) if any(n.search(line) for n in notes) else None
        if below is not None:
            at = None
            continue
        if h and len(h.group(1)) == 2 and not _OPENS.search(line):
            home = bool(re.search(r"\b(?:stor(?:y|ies)|criteri(?:a|on)|requirements?|metrics?|use cases?)\b", line, re.I))
        m = None if i in code else _OPENS.search(line)
        cell = None if i in code or m else _IN_TABLE.search(line)
        if m:
            words = (m.group(1) or "") + line[m.end():].strip().lstrip(":\u2014\u2013- ").strip()
            if m.group(1) and words.startswith("****"):  # **[AC#1]** The system: the bold held the id alone
                words = words[4:].strip().lstrip(":\u2014\u2013- ").strip()
            at = [(not home, 0 if h else 1), i, m.group(2), [words]]
            found.append(at)
        elif cell:
            found.append([(not home, 2), i, cell.group(2), [" ".join(c for c in cells(line)[1:] if c)]])
            at = None
        elif h or i not in code and (label.match(line) or L.RULE.match(line)):
            at = None
        elif at is not None:
            at[3].append(line.strip())
    out = {}
    for _, i, rid, words in sorted(found, key=lambda f: f[:2]):
        said = " ".join(w for w in words if w)
        out.setdefault(rid, (i, said, bool(_DEAD.search(said))))
    named = {m.group(1) for i, line in enumerate(lines) if i not in code for m in re.finditer(_ID, line)}
    order = sorted(out, key=lambda k: out[k][0])
    return [(k, out[k][1], out[k][2]) for k in order], sorted(named - set(out), key=_natural)


def _spec_said(text):
    """{an item's id path: (its heading less marker and id, the id that replaces it or None)}, by the kind's own patterns."""
    out, stack = {}, []
    starts = [(it["level"], re.compile(it["start"])) for it in L.kinds()["specification"]["items"]]
    lines = L._strip_frontmatter(text).split("\n")
    code = L._coded(lines, lambda ln: any(rx.search(ln) for _, rx in starts))
    for i, line in enumerate(lines):
        for level, rx in starts if i not in code else ():
            m = rx.search(line)
            if m:
                stack = [s for s in stack if s[0] < level] + [(level, m.group(1))]
                by = _BY.search(line)
                out.setdefault(tuple(s[1] for s in stack), (line[m.end():].strip().lstrip(":—–- ").strip(), by and by.group(1)))
                break
    return out


def _title(rest, text):
    """A few words of a requirement: its bold lead or its heading, else its first sentence, cut for a table's cell."""
    bold = re.match(r"\*\*(.+?)\*\*", rest) or re.match(r"\*\*(.+?)(?=[.:;]|$)", rest)
    words = (bold.group(1) if bold else re.split(r"(?<=[.;:])\s", rest or text, maxsplit=1)[0]).strip().rstrip(".:;")
    words = re.sub(r"\s+", " ", words.replace("|", "/"))
    return words if len(words) <= 90 else words[:87].rsplit(" ", 1)[0] + "…"


def inventory(prd, spec=None):
    rows, replaced = [], {}
    found, unplaced = _prd_items(prd)
    for rid, words, dead in found:
        if dead:
            by = _BY.search(words)
            replaced[shown((rid,))] = _replacement(by and by.group(1), (rid,))
        else:
            rows.append({"id": shown((rid,)), "type": TYPES[rid.split("#")[0]], "title": _title(words, words), "text": words})
    if not rows:
        raise NotRun("the PRD states no live requirement")
    if spec is not None:
        said = _spec_said(spec)
        live = {}
        for key, content in L.items("specification", spec).items():
            path = tuple(re.findall(r"\[([^\]]+)\]", key)) if key.startswith("[") else ()
            if 0 < len(path) < 3 and content != L.WITHDRAWN:  # neither a section's own text nor a test case
                live[path] = content
        for path, (rest, by) in said.items():
            if path in live:
                rows.append({"id": shown(path), "type": "spec-story" if len(path) == 1 else "spec-criterion",
                             "title": _title(rest, live[path]), "text": live[path].split("\0")[0]})
            elif len(path) < 3:  # marked so, or under a story that is
                replaced[shown(path)] = _replacement(by, path)
    binds = {norm(r["id"]) for r in rows}
    by_path = {norm(k): v for k, v in replaced.items()}
    for key in replaced:  # the live id at the end of the chain, or none
        by, seen = replaced[key], set()
        while by and norm(by) not in binds:
            by = None if norm(by) in seen else (seen.add(norm(by)), by_path.get(norm(by)))[1]
        replaced[key] = by
    return {"source": "prd" + (" + PRD-level spec" if spec is not None else ""), "requirements": rows, "replaced": replaced,
            "unplaced": [shown((u,)) for u in unplaced]}


def _replacement(by, path):
    """The id a `Superseded by` names, as a table writes it; one of the same story may be named by its last part alone."""
    ids = re.findall(r"[A-Z]+#?\d+", by or "")
    if not ids:
        return None
    if len(path) == 2 and len(ids) == 1 and ids[0].startswith("AC") and "#" not in ids[0]:
        ids = [path[0], ids[0]]
    return shown(tuple(ids))


# ---------------------------------------------------------------- Epics

def _front(text, name):
    for line in L._parted(text)[0]:
        m = re.match(re.escape(name) + r":\s*(.*)$", line)
        if m:
            return L._scalar(m.group(1))
    return ""


def _section(text, name):
    m = re.search(r"(?ms)^## " + re.escape(name) + r"[ \t]*\n(.*?)(?=^## |\Z)", text)
    return m.group(1) if m else ""


def _count(text, name):
    return len(re.findall(r"(?m)^(?:[-*]|\d+[.)])\s", _section(text, name)))


def epic(text, path):
    """What the table and the plan need of one epic.md; ids None where they cannot be told, `unreadable` saying why. They
    are read from its `## Covers` alone: what its other sections say of a requirement is no claim to it."""
    text = _plain(text)
    covers = _section(text, "Covers")
    ids = L._epic_ids("## Covers\n" + covers)
    why = None
    if not re.search(r"(?m)^## Covers\b", text):
        ids, why = None, "it has no `## Covers`"
    elif ids is None:
        why = "an id in a form that cannot be read: " + _culprit(text, covers)
    elif ids.wider:
        ids, why = None, "its `## Covers` takes a whole set in words"
    title = re.search(r"(?m)^# (.+)$", L._strip_frontmatter(text))
    return {"key": _front(text, "key"), "title": title.group(1).strip() if title else "", "path": path,
            "criteria": _count(text, "Acceptance criteria"), "stories": _count(text, "Suggested stories"),
            "kept_whole": _front(text, "kept_whole") or None, "unreadable": why,
            "ids": None if ids is None else {tuple(p) for p in ids.covers}}


def _culprit(text, covers):
    """The first line of the `## Covers` that makes it unreadable: with an id anybody can read in its place, it can be told."""
    lines = covers.split("\n")
    first = text[:text.index("## Covers")].count("\n") + 2
    if not re.search(r"[A-Z]+#?\d", covers):
        return "it names none"
    for i, line in enumerate(lines):
        if line.strip() and L._epic_ids("## Covers\n" + "\n".join(lines[:i] + ["- [AC#1]"] + lines[i + 1:])) is not None:
            return "line %d" % (first + i)
    return "more than one line"


def epics_on_disk(folder):
    """The Epics under a PRD folder, by key; one whose folder's name is outside addressing §2's class is not read."""
    out = []
    try:
        names = sorted(os.listdir(folder))
    except OSError as exc:
        raise NotRun(f"cannot list {folder}: {exc}")
    for name in names:
        path = os.path.join(folder, name, "epic.md")
        if not (name.startswith("EPIC-") and L._path_in_class(name)):
            continue
        if os.path.islink(path):
            out.append({**epic("", path), "unreadable": "its epic.md is a symbolic link"})
        elif os.path.isfile(path):
            out.append(epic(read(path), path))
    return _keyed(out)


def _keyed(found):
    out = {}
    for e in found:
        if not KEY.match(e["key"]):  # its row says so, and nothing is said to be covered by it
            linked = "symbolic link" in (e["unreadable"] or "")
            out[e["path"]] = {**e, "key": "", "ids": None, "unreadable": e["unreadable"] if linked else "it asserts no key"}
            continue
        if e["key"] in out:
            raise NotRun(f"two Epics assert {e['key']}: {out[e['key']]['path']} and {e['path']}")
        out[e["key"]] = e
    return out


def _folder(e):
    return os.path.basename(os.path.dirname(e["path"]))


def _same(a, b):
    return a is not None and b is not None and a["ids"] == b["ids"]


def at_ref(specs, ref, folder):
    """(the Epics under a PRD folder as <ref> holds them, its _coverage.md there or None)."""
    rel = os.path.relpath(os.path.realpath(folder), os.path.realpath(specs))
    if rel.startswith(".."):
        raise NotRun(f"{folder} is not under {specs}")
    try:
        rc, out = L._git(specs, "ls-tree", "-z", "--name-only", ref, "--", *("./" + form + "/" for form in L._forms(rel)),
                         settings=("--literal-pathspecs", *L._AS_SPELLED))
        if rc != 0:
            raise NotRun(f"cannot read {ref}")
        found, table = [], None
        for name in (n for n in out.decode("utf-8", "surrogateescape").split("\0") if n):
            base = name.rstrip("/").rsplit("/", 1)[-1]
            path = f"{rel}/{base}" + ("/epic.md" if base.startswith("EPIC-") else "")
            if not (base.startswith("EPIC-") and L._path_in_class(base) or base == "_coverage.md"):
                continue
            blob = L._blob_at(specs, ref, path)
            if blob is None:
                continue
            text = L._cat_blob(specs, blob)
            if base == "_coverage.md":
                table = text
            else:
                found.append(epic(text, path))
    except (L.LineageError, UnicodeDecodeError) as exc:
        raise NotRun(str(exc))
    return _keyed(found), table if table is None else _plain(table)


def takers(rows, epics):
    """{a requirement's id: the keys of the Epics that cover it, in key order}."""
    ids = {norm(r["id"]): r["id"] for r in rows}
    out = {r["id"]: [] for r in rows}
    for key in sorted(epics, key=_natural):
        named = {norm("/".join(p)) for p in epics[key]["ids"] or ()}
        parts = {p[0] for p in named if len(p) == 2 and p in ids}  # the stories a live criterion of which it names
        for path, rid in ids.items():
            whole = len(path) == 2 and path[:1] in named and path[0] not in {p[0] for p in named if len(p) == 2}
            if path in named or whole or path[0] in parts and len(path) == 1:
                out[rid].append(key)
    return out


def _natural(key):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", key)]


def compare(inv, epics, text=None):
    by = takers(inv["requirements"], epics)
    live = {norm(r["id"]) for r in inv["requirements"]}
    gone = {norm(k): (k, v) for k, v in inv["replaced"].items()}
    replaced, unknown = {}, {}
    for key, e in epics.items():
        for path in sorted({norm("/".join(p)) for p in e["ids"] or ()}, key=lambda p: [_natural(x) for x in p]):
            if path in gone:
                replaced.setdefault(key, []).append({"id": gone[path][0], "by": gone[path][1]})
            elif path not in live and not path[0].startswith("AD#"):
                unknown.setdefault(key, []).append(shown(path))
    covered = sum(1 for v in by.values() if v)
    out = [{**{k: v for k, v in e.items() if k != "ids"}, "covers": len(e["ids"] or ())} for e in epics.values()]
    waiting = {}  # what the table says an Epic still has to take of a requirement another one takes
    parsed, unread = None, None
    try:
        parsed = parse(text) if text and text.strip() else None
    except NotRun as exc:
        unread = str(exc)
    for r in inv["requirements"] if parsed else ():
        line = parsed[1].get(norm(r["id"]))
        for k in entries(cells(line)[3], epics)[1] if line and by[r["id"]] else ():
            if k in epics and k not in by[r["id"]]:
                waiting.setdefault(k, []).append(r["id"])
    return {"epics": out, "uncovered": [i for i, v in by.items() if not v], "waiting": waiting, "replaced": replaced, "unknown": unknown,
            "table": unread, "counts": {"requirements": len(by), "covered": covered, "uncovered": len(by) - covered}}


# ---------------------------------------------------------------- the table

COLUMNS = ["req", "type", "text (short)", "covered by", "status"]
_DASHED = re.compile(r"\b(US|AC|SMC?|UC|FR)-(\d+)\b")  # the form ids had once
_ROW = re.compile(r"^\s{0,3}\|\s*(?:\*\*)?(\[?[A-Z]+[#-]?\d+[^|]*?)(?:\*\*)?\s*\|")  # [US#1], [U01/AC02], [U01]/[AC02], and U01/AC02 as some runs wrote it
_LINKED = r"(\[\[" + _KEY + r"(?:\\?\|[^\]]*)?\]\]|" + _KEY + r"(?![\w-]))"
_ENTRY = re.compile(r"^((?:[^:]*:\s*)?)" + _LINKED + r"\s*(?:\((new|refined|exist)\))?(.*)$", re.S)
_LATER = re.compile(r"^to add by refining\s+" + _LINKED + r"(.*)$", re.S)
_ROLL = re.compile(r"(?m)^([ \t]*(?:[-*+][ \t]+)?)\*\*Roll-up:.*$")
_SOURCE = re.compile(r"(?m)^_source:.*$")


def cells(line):
    """A row's cells; a `\\|` inside one is its text."""
    return [c.strip() for c in re.split(r"(?<!\\)\|", re.sub(r"(?<!\\)\|\s*$", "", line.strip()).removeprefix("|"))]


def _row_id(line):
    """The id path a table's line opens with, or ()."""
    m = _ROW.match(line)
    return norm(_DASHED.sub(r"\1#\2", m.group(1))) if m else ()


def _key_in(link):
    return re.search(_KEY, link).group(0)


def entries(cell, known):
    """(the Epics a cell names: {key: (label, the words before it, those after, the key as it is written)}, {key still to
    take it: (what follows, as written)}, any other words). A key counts as an Epic's place in the row where it has a
    label, or opens its part and is an Epic of this PRD; anywhere else it is a word of somebody's note."""
    named, later, other = {}, {}, []
    for part in (p.strip() for p in cell.split(";")):
        if part in ("", "\u2014", "-", "\u2013"):
            continue
        m = _LATER.match(part)
        if m:
            later[_key_in(m.group(1))] = (m.group(2), m.group(1))
            continue
        m = _ENTRY.match(part)
        plain = m and re.fullmatch(r"(?:Epics?:\s*)?", m.group(1))
        if m and (m.group(3) or plain and _key_in(m.group(2)) in known):
            key, more = _key_in(m.group(2)), m.group(4).rstrip()
            named[key] = (*named[key][:2], _both(named[key][2], more), named[key][3]) if key in named else (m.group(3), m.group(1), more, m.group(2))
        else:
            other.append(part)
    return named, later, other


def _both(a, b):
    """The words two entries put after one Epic, each once."""
    return a if not b.strip(" ,") or b.strip(" ,") in a else b if not a.strip(" ,") else f"{a.rstrip(' ,')}, {b.strip(' ,')}"


def parse(text):
    """(the lines above the rows, {id path: its line}, the lines below) of the one coverage table a text holds. NotRun
    where it holds none, two, or a row this cannot read: writing it then would lose what stands there."""
    lines = text.split("\n")
    for i, l in enumerate(lines):
        if re.match(r"<{7}|>{7}", l):
            raise NotRun(f"line {i + 1} of _coverage.md is the mark of a merge conflict; take one side whole and write it again")
    heads = [i for i, l in enumerate(lines) if [c.lower() for c in cells(l)] == COLUMNS]
    if len(heads) != 1:
        raise NotRun(f"_coverage.md holds {'no' if not heads else 'more than one'} table headed | Req | Type | Text (short) | Covered by | Status |; "
                     "put that right by hand, or move the file away, and write it again")
    first = heads[0] + 1
    if first < len(lines) and re.fullmatch(r"\s*\|?[\s:|-]+\|?\s*", lines[first]) and "-" in lines[first]:
        first += 1
    rows, i = {}, first
    while i < len(lines) and lines[i].lstrip().startswith("|"):
        path = _row_id(lines[i])
        if not path or len(cells(lines[i])) != 5:
            raise NotRun(f"line {i + 1} of _coverage.md is no row of five cells that opens with a requirement's id; put it right by hand and write it again")
        if path in rows:
            raise NotRun(f"line {i + 1} of _coverage.md is a second row for {shown(path)}; bring the two together by hand and write it again")
        rows[path] = lines[i]
        i += 1
    for k in range(i, len(lines)):
        if _row_id(lines[k]) and len(cells(lines[k])) == 5:
            raise NotRun(f"line {k + 1} of _coverage.md is a row that stands apart from its table; put it back by hand and write it again")
    return lines[:first], rows, lines[i:]


def _around(theirs, ours, fork):
    """Their lines with each line of ours that is new since the fork, in its order, at the end: the notes of both runs."""
    had = {l.strip() for l in theirs} | {l.strip() for l in fork}
    more = [l for l in ours if l.strip() and l.strip() not in had and not _ROLL.match(l) and not _SOURCE.match(l)]
    if not more:
        return theirs
    end = len(theirs)
    while end and not theirs[end - 1].strip():
        end -= 1
    return theirs[:end] + [""] + more + (theirs[end:] or [""])


def table(inv, epics, text, new=(), refined=(), later=(), settled=(), other_text=None, fork_text=None, key=""):
    """(_coverage.md brought in step, what was done). Where <text> is another run's, <other_text> is this run's own copy
    and <fork_text> the one both started from: what this run added to its copy since is laid on theirs."""
    rows, own = inv["requirements"], set(new) | set(refined)
    if text and text.strip():
        try:
            head, old, tail = parse(text)
        except NotRun as exc:
            raise NotRun(f"{exc} (the copy the other run merged)" if other_text is not None else exc)
    else:
        head = [f"# Requirement coverage \u2014 {key}".rstrip(" \u2014"), "", "_source: prd_", "**Roll-up: **", "",
                "| Req | Type | Text (short) | Covered by | Status |", "|---|---|---|---|---|"]
        old, tail = {}, [""]
    joining = other_text is not None and bool(other_text.strip())
    m_head, mine, m_tail = parse(other_text) if joining else ([], {}, [])
    f_head, fork, f_tail = [], {}, []
    if joining and fork_text and fork_text.strip():
        try:
            f_head, fork, f_tail = parse(fork_text)
        except NotRun:  # nobody can put right what both started from: what differs then counts as added since
            pass
    if joining:
        cut = next(i for i, l in enumerate(head) if [c.lower() for c in cells(l)] == COLUMNS)
        head = _around(head[:cut], m_head[:-2], f_head) + head[cut:]
        tail = _around(tail, m_tail, f_tail)
    by = takers(rows, epics)
    live = {norm(r["id"]): r["id"] for r in rows}
    dead = {norm(k) for k in inv["replaced"]}
    asked, whole = {}, {norm(i) for i in settled}
    for rid, k in later:
        asked.setdefault(norm(rid), []).append(k)
    for path in [*asked, *whole]:
        if path not in live:
            raise NotRun(f"{shown(path)} is no live requirement")
    link = not old or any("[[" in l for l in old.values())
    did = {"laid_on": joining, "changed": [], "added": [], "dropped": [], "newer": [], "removed": {}, "kept_gap": [], "gaps": {},
           "gone": {}, "unowned": [], "not_settled": [], "not_later": []}
    unread = {k for k, e in epics.items() if e["ids"] is None and k not in own}  # its rows stand until somebody can read it
    out = {}
    for p in old:  # an id neither document holds, live or replaced, is of a PRD newer than this run's, where another run wrote it
        if p in live:
            continue
        if joining and p not in dead and p not in fork:
            out[p] = old[p]
            did["newer"].append(shown(p))
        else:
            did["dropped"].append(shown(p))
    for r in rows:
        path = norm(r["id"])
        if joining and path not in old and path in fork:
            did["dropped"].append(r["id"])  # the other run's PRD holds it no more
            continue
        line = old.get(path)
        was = cells(line) if line else None
        done = bool(was) and was[4].startswith(DONE)
        named, notes, words = entries(was[3], epics) if was else ({}, {}, [])
        open_words = [] if done else list(words)  # what a run wrote beside a gap: it may say that a part is left
        left_open = [set(named)] if named and not done else []  # the Epics of a row a run left a gap all the same
        if path in mine:
            theirs = cells(mine[path])
            n2, l2, w2 = entries(theirs[3], epics)
            n3, l3, w3 = entries(cells(fork[path])[3], epics) if path in fork else ({}, {}, [])
            ours_done, fork_done = theirs[4].startswith(DONE), path in fork and cells(fork[path])[4].startswith(DONE)
            left_open += [set(n2)] if n2 and not ours_done and w2 != w3 else []
            open_words += [] if ours_done else w2
            if ours_done and path in fork and not fork_done:  # this run ended what stood open there
                left_open = []
            notes = {k: v for k, v in notes.items() if k in l2 or k not in l3}  # what this run took out stays out
            notes.update({k: v for k, v in l2.items() if k not in notes and k not in l3})
            words = [w for w in words if w in w2 or w not in w3] + [w for w in w2 if w not in words and w not in w3]
            for k, v in n2.items():
                if k not in named:
                    named[k] = v
                    continue
                a, b = (v, named[k]) if k in own else (named[k], v)  # the run that wrote the Epic first, and the other's words
                was_ = n3.get(k, ("", "", "", ""))[2]
                named[k] = (*a[:2], _both(a[2], b[2]) if b[2] != was_ else a[2], a[3])
        for k in asked.get(path, ()):
            if k in by[r["id"]]:
                did["not_later"].append({"id": r["id"], "key": k})  # it takes the whole of it already
            notes.setdefault(k, ("", f"[[{k}]]" if link else k))
        if path in whole and not any(k in own for k in by[r["id"]]):
            did["not_settled"].append(r["id"])
        elif path in whole:
            gone = [f"to add by refining {k}{v[0]}" for k, v in notes.items() if k not in asked.get(path, ())] + words
            if gone:
                did["removed"][r["id"]] = gone
            notes, words, left_open, open_words = {k: v for k, v in notes.items() if k in asked.get(path, ())}, [], [], []
        keep = {k: v for k, v in named.items() if k in by[r["id"]] or k in unread}
        for k, v in named.items():
            if k not in keep and (v[2].strip(" ,") or v[1] and not v[1].startswith("Epic")):
                did["removed"].setdefault(r["id"], []).append(f"{v[1]}{k}{v[2]}")
        takes = by[r["id"]]
        if r["type"] == "spec-story" and keep:  # its criteria's rows say who takes each: its own gains this run's Epics alone
            takes = [k for k in takes if k in own]
        for k in takes:
            keep.setdefault(k, ("exist", "", "", f"[[{k}]]" if link else k))
        for k in keep:
            if k in own:
                keep[k] = ("new" if k in new else "refined", *keep[k][1:])
        for k, v in notes.items():
            if k in keep and v[0].strip(" ,"):
                did["removed"].setdefault(r["id"], []).append(f"to add by refining {k}{v[0]}")
        notes = {k: v for k, v in notes.items() if k not in keep}
        said = [f"{first}{link_}{f' ({lab})' if lab else ''}{more}" for lab, first, more, link_ in keep.values()] \
            + [f"to add by refining {link_}{more}" for more, link_ in notes.values()] + words
        open_ = not keep or bool(notes)
        if not open_ and (any(set(keep) <= s for s in left_open) or any(w in open_words for w in words)):
            open_ = True  # an Epic takes it and a run left it open in words this does not read, so it stays so
            did["kept_gap"].append(r["id"])
        if was and entries(was[3], epics) == (keep, notes, words) and open_ != done and not _DASHED.search(was[0]):
            out[path] = line
        else:
            first, kind, short = was[:3] if was else (r["id"], r["type"], r["title"])
            first = r["id"] if _DASHED.search(first) else first
            out[path] = f"| {first} | {kind} | {short} | {'; '.join(said) or NONE} | {GAP if open_ else DONE} |"
            did["changed" if line else "added"].append(r["id"])
        if open_ and r["id"] not in did["kept_gap"]:
            for k in notes:
                did["gaps" if k in epics else "gone"].setdefault(k, []).append(r["id"])
            if not any(k in epics for k in notes):
                did["unowned"].append(r["id"])
    order = [p for p in old if p in out]
    last = None
    for r in rows:  # a new row stands after the one that precedes it in the inventory
        path = norm(r["id"])
        if path not in out:
            continue
        if path not in old:
            order.insert(order.index(last) + 1 if last is not None else 0, path)
        last = path
    gaps = sum(1 for p in out if not cells(out[p])[4].startswith(DONE))
    total = len(out)
    share = f"{100 * (total - gaps) / total:.1f}".removesuffix(".0")
    whole_text = "\n".join(head) + "\n" + "\n".join(tail)
    before = _ROLL.search(whole_text)
    verdict = "READY" if not gaps else "NOT READY" if before and "NOT READY" in before.group(0) else "NEEDS WORK"
    roll = f"**Roll-up: {verdict} \u2014 {total - gaps}/{total} requirements covered ({share}%), {gaps} gap{'' if gaps == 1 else 's'}**"
    if before:
        head, tail = ([_ROLL.sub(lambda m: m.group(1) + roll, l) for l in part] for part in (head, tail))
    else:
        cut = next(i for i, l in enumerate(head) if [c.lower() for c in cells(l)] == COLUMNS)
        head = head[:cut] + [roll, ""] + head[cut:]
    head = [_SOURCE.sub(lambda m: f"_source: {inv['source']}_", l) for l in head]
    did["roll_up"] = roll.strip("*")
    did["counts"] = {"requirements": total, "covered": total - gaps, "gaps": gaps}
    did["unreadable"] = {k: e["unreadable"] for k, e in epics.items() if e["unreadable"]}  # one with no key by its path
    return "\n".join(head + [out[p] for p in order] + tail), did


# ---------------------------------------------------------------- selftest

PRD = """---
kind: prd
key: ACME-7
---
# Exports

## Goal
People get their data out.

## User stories
- [US#1] **Export a list.** As a clerk, I want to export a list, so that I can send it.
- [US#2] **Close an account.** As a clerk, I want to close an account.

## Acceptance criteria
- [AC#1] **File format.** The export shall be a CSV file.
- [AC#2] **Old limit.** The export shall hold at most 100 rows. **Superseded by:** [AC#3] — too few.
- [AC#3] **Limit.** The export shall hold at most 5,000 rows.
- [AC#4] **Email.** The system shall send the file. **Withdrawn:** nobody asked for it; it was not superseded by [AC#1].
- [AC#5] **Closing | asks first.** The system shall ask before it closes an account.

## Success metrics
- [SM#1] Half of the clerks export a list each week.

## Use cases
**[UC#1] A clerk leaves.** The clerk closes the account,
and the system says that a withdrawn account is gone.

**[US#1]** is told again here, and that opens nothing.
"""
SPEC = """# Specification
## User stories
### [U01]: Export
As a clerk, I want to export.
#### [AC01]: Format
The system shall write CSV.
**[TC01]** Export a list.
#### [AC02]: Limit — Superseded by [AC03]
#### [AC03]: Limit
The system shall refuse more than 5,000 rows.
"""


def _epic(key, covers, criteria=2, more=""):
    return (f"---\nkind: epic\nkey: {key}\n{more}---\n# Epic {key}\n\n## Goal\nG.\n\n## Acceptance criteria\n" + "- Given a, when b, then c.\n" * criteria
            + "\n## Covers\n" + "".join(f"- {c}\n" for c in covers) + "\n## Suggested stories\n- One\n")


def selftest():
    ran = []

    def check(name, got, want):
        ran.append(name)
        if got != want:
            raise AssertionError(f"{name}: got {got!r}, want {want!r}")

    def refused(name, call, words=""):
        try:
            got = call()
        except NotRun as exc:
            check(name, words in str(exc), True)
        else:
            check(name, got, "a refusal")

    inv = inventory(PRD)
    check("live ids", [r["id"] for r in inv["requirements"]], ["[US#1]", "[US#2]", "[AC#1]", "[AC#3]", "[AC#5]", "[SM#1]", "[UC#1]"])
    check("types", [r["type"] for r in inv["requirements"]], ["story", "story", "criterion", "criterion", "criterion", "metric", "use-case"])
    check("replaced", inv["replaced"], {"[AC#2]": "[AC#3]", "[AC#4]": None})
    check("titles", [r["title"] for r in inv["requirements"]][2:], ["File format", "Limit", "Closing / asks first", "Half of the clerks export a list each week", "A clerk leaves"])
    both = inventory(PRD, SPEC)
    check("spec ids", [r["id"] for r in both["requirements"]][7:], ["[U01]", "[U01/AC01]", "[U01/AC03]"])
    check("spec replaced", both["replaced"]["[U01/AC02]"], "[U01/AC03]")
    check("spec source", both["source"], "prd + PRD-level spec")
    try:
        inventory("# Empty\n")
        check("an empty PRD is refused", False, True)
    except NotRun:
        ran.append("an empty PRD is refused")

    def tree(*eps):
        return _keyed([epic(t, f"EPIC-{i}/epic.md") for i, t in enumerate(eps)])

    one = _epic("ACME-7-01", ["[US#1], [AC#1]", "[AC#2] (rows)"])
    two = _epic("ACME-7-02", ["[US#2], [AC#5]"], more='kept_whole: "one \\"unit\\""\n')
    eps = tree(one, two)
    c = compare(inv, eps)
    check("uncovered", c["uncovered"], ["[AC#3]", "[SM#1]", "[UC#1]"])
    check("an Epic names a replaced id", c["replaced"], {"ACME-7-01": [{"id": "[AC#2]", "by": "[AC#3]"}]})
    check("sizes", [(e["key"], e["criteria"], e["stories"], bool(e["kept_whole"])) for e in c["epics"]],
          [("ACME-7-01", 2, 1, False), ("ACME-7-02", 2, 1, True)])
    check("an unknown id", compare(inv, tree(_epic("ACME-7-03", ["[AC#99]"])))["unknown"], {"ACME-7-03": ["[AC#99]"]})
    s = compare(both, tree(_epic("ACME-7-04", ["[U01]"])))
    check("a story named alone takes its criteria", [i for i in s["uncovered"] if i.startswith("[U0")], [])
    s = compare(both, tree(_epic("ACME-7-04", ["[U1]/[AC01]", "[U01]"])))
    check("a story beside one of its criteria takes that one", [i for i in s["uncovered"] if i.startswith("[U0")], ["[U01/AC03]"])
    s = compare(both, tree(_epic("ACME-7-04", ["[U1]/[AC03]"])))
    check("a criterion takes its story along, and no other criterion", [i for i in s["uncovered"] if i.startswith("[U0")], ["[U01/AC01]"])
    bad = compare(inv, tree(_epic("ACME-7-05", ["[AC#1] to [AC#5]"])))["epics"][0]
    check("a range cannot be read, and its line is named", (bad["covers"], bad["unreadable"]),
          (0, "an id in a form that cannot be read: line 15"))
    check("words that take a set are named", compare(inv, tree(_epic("ACME-7-05", ["[US#1] and the rest of the PRD"])))["epics"][0]["unreadable"],
          "its `## Covers` takes a whole set in words")

    odd = tree(one, two, _epic("", ["[AC#3]"]))
    c = compare(inv, odd)
    check("an Epic with no key covers nothing, and is named", (c["uncovered"], [e["unreadable"] for e in c["epics"]]),
          (["[AC#3]", "[SM#1]", "[UC#1]"], [None, None, "it asserts no key"]))
    try:
        tree(one, one)
        check("two Epics with one key are refused", False, True)
    except NotRun:
        ran.append("two Epics with one key are refused")

    # a new table
    text, did = table(inv, eps, None, new=("ACME-7-01", "ACME-7-02"), key="ACME-7")
    check("a new table", text.split("\n")[:4], ["# Requirement coverage — ACME-7", "", "_source: prd_",
                                                "**Roll-up: NEEDS WORK — 4/7 requirements covered (57.1%), 3 gaps**"])
    check("a new row", [l for l in text.split("\n") if l.startswith("| [AC#5]")], ["| [AC#5] | criterion | Closing / asks first | [[ACME-7-02]] (new) | ✅ |"])
    check("a gap", [l for l in text.split("\n") if l.startswith("| [AC#3]")], ["| [AC#3] | criterion | Limit | — | ❌ gap |"])
    check("rows in the PRD's order", [cells(l)[0] for l in text.split("\n") if _ROW.match(l)], [r["id"] for r in inv["requirements"]])

    # a second run changes nothing it need not
    again, did = table(inv, eps, text)
    check("a second run changes no byte", again, text)
    check("and says so", (did["changed"], did["added"], did["dropped"]), ([], [], []))

    # notes, partial cover, and what a refine closes
    hand = text.replace("| Limit | — | ❌ gap |", "| Limit | [[ACME-7-01]] (exist), file side; to add by refining [[ACME-7-02]], the page | ❌ gap |") \
        .replace("Half of the clerks export a list each week | — |", "Half of the clerks export a list each week | measured over the product |").replace("\n\n| Req", "\n\nNotes: ask the lead about [SM#1].\n\n| Req")
    first = text.replace("| [[ACME-7-02]] (new) | ✅ |", "| Epic: [[ACME-7-02]] (new) | ✅ |")
    story = tree(_epic("ACME-7-01", ["[U01/AC01]"]), _epic("ACME-7-02", ["[U01/AC03]"]))
    told = table(both, story, None, key="ACME-7")[0].replace("[[ACME-7-01]] (exist); [[ACME-7-02]] (exist)", "[[ACME-7-01]] (exist)")
    check("a story's row does not grow by every Epic that takes a criterion", table(both, story, told)[0], told)
    check("but by one this run wrote", "| [[ACME-7-01]] (exist); [[ACME-7-02]] (new) | ✅ |" in table(both, story, told, new=("ACME-7-02",))[0], True)
    check("words before an Epic stand", table(inv, eps, first)[0], first)
    part = tree(_epic("ACME-7-01", ["[US#1], [AC#1], [AC#3]"]), two)
    kept, did = table(inv, part, hand)
    check("a part still to take keeps a covered row open, its words and all", kept, hand)
    check("and names who has to take it", (did["gaps"], did["unowned"]), ({"ACME-7-02": ["[AC#3]"]}, ["[SM#1]", "[UC#1]"]))
    full = tree(_epic("ACME-7-01", ["[US#1], [AC#1], [AC#3]"]), _epic("ACME-7-02", ["[US#2], [AC#5], [AC#3]"]))
    closed, did = table(inv, full, hand, refined=("ACME-7-02",))
    check("the refine that takes it closes it", [l for l in closed.split("\n") if l.startswith("| [AC#3]")],
          ["| [AC#3] | criterion | Limit | [[ACME-7-01]] (exist), file side; [[ACME-7-02]] (refined) | ✅ |"])
    check("only the refined Epic's rows change", did["changed"], ["[US#2]", "[AC#3]", "[AC#5]"])
    check("the notes around the table stand", "Notes: ask the lead about [SM#1]." in closed, True)
    open_, did = table(inv, part, hand.replace("; to add by refining [[ACME-7-02]], the page", "; the page is open"))
    check("words it cannot read keep a row open", (did["kept_gap"], "the page is open | ❌ gap" in open_), (["[AC#3]"], True))
    lost, did = table(inv, tree(_epic("ACME-7-01", ["[US#1]"]), two), text)
    check("a dropped id is a gap again", [l for l in lost.split("\n") if l.startswith("| [AC#1]")], ["| [AC#1] | criterion | File format | — | ❌ gap |"])
    wait, did = table(inv, eps, text, later=(("[AC#3]", "ACME-7-02"),))
    check("--later names the Epic", [l for l in wait.split("\n") if l.startswith("| [AC#3]")], ["| [AC#3] | criterion | Limit | to add by refining [[ACME-7-02]] | ❌ gap |"])
    try:
        table(inv, eps, text, later=(("[AC#2]", "ACME-7-02"),))
        check("--later of a dead id is refused", False, True)
    except NotRun:
        ran.append("--later of a dead id is refused")

    # the PRD moved on
    moved = inventory(PRD.replace("- [AC#5]", "- [AC#6] **Undo.** The system shall offer to undo.\n- [AC#5]").replace("- [AC#1] **File format.** The", "- [AC#1] **File format.** **Withdrawn:** The"))
    now, did = table(moved, eps, text)
    check("a new requirement stands where the PRD has it, a dead one goes", [cells(l)[0] for l in now.split("\n") if _ROW.match(l)],
          ["[US#1]", "[US#2]", "[AC#3]", "[AC#6]", "[AC#5]", "[SM#1]", "[UC#1]"])
    check("and both are named", (did["added"], did["dropped"]), (["[AC#6]"], ["[AC#1]"]))
    check("a table of bare keys stays one", "| ACME-7-01 (new) |" in table(inv, eps, text.replace("[[", "").replace("]]", ""))[0], True)
    plain = table(both, eps, None, key="ACME-7")[0].replace("| [U01/AC01] |", "| U01/AC01 |").replace("| [U01/AC03] |", "| [U01]/[AC03] |")
    check("an id is found in each form a run wrote it in", table(both, eps, plain)[0], plain)
    check("NOT READY is a judgement that stands", "NOT READY" in table(inv, eps, text.replace("NEEDS WORK", "NOT READY"))[0], True)
    ready = table(inventory(PRD.replace("- [SM#1] Half", "- Half").replace("**[UC#1] A", "**A")), full, None, key="ACME-7")[0]
    check("READY", ready.split("\n")[3], "**Roll-up: READY — 5/5 requirements covered (100%), 0 gaps**")
    broken = tree(_epic("ACME-7-01", ["[AC#1] to [AC#5]"]), two)
    held, did = table(inv, broken, text)
    check("an Epic that cannot be read keeps its rows, and is named", (held, sorted(did["unreadable"])), (text, ["ACME-7-01"]))

    # two runs on one PRD, brought together
    main = table(inv, tree(_epic("ACME-7-01", ["[US#1], [AC#1], [AC#3]"]), two), text, refined=("ACME-7-01",))[0]
    ours = table(inv, tree(one, _epic("ACME-7-02", ["[US#2], [AC#5], [SM#1]"])), text, refined=("ACME-7-02",), later=(("[AC#3]", "ACME-7-01"),))[0]
    joined, did = table(inv, full | tree(_epic("ACME-7-01", ["[US#1], [AC#1], [AC#3]"]), _epic("ACME-7-02", ["[US#2], [AC#5], [SM#1]"])),
                        main, refined=("ACME-7-02",), other_text=ours)
    check("both runs' rows stand", [cells(l)[3:] for l in joined.split("\n") if re.match(r"\| \[(AC#3|SM#1)\]", l)],
          [["[[ACME-7-01]] (refined)", "✅"], ["[[ACME-7-02]] (refined)", "✅"]])

    _reads(check, refused, tree)
    _keeps(check, refused, tree, inv, eps, text, one, two)

    with tempfile.TemporaryDirectory() as tmp:  # the command line, on files and in a repository
        folder = os.path.join(tmp, "specifications", "PRD-ACME-7-exports")
        for n, t in (("01", one), ("02", two)):
            os.makedirs(os.path.join(folder, f"EPIC-ACME-7-{n}-x"))
            _put(os.path.join(folder, f"EPIC-ACME-7-{n}-x", "epic.md"), t)
        _put(os.path.join(folder, "prd.md"), PRD)
        inv_file, out = os.path.join(tmp, "inv.json"), os.path.join(tmp, "out.json")
        check("inventory runs", main_(["inventory", "--prd", os.path.join(folder, "prd.md"), "--out", inv_file]), 0)
        check("compare runs", main_(["compare", "--dir", folder, "--inventory", inv_file, "--out", out]), 0)
        check("compare's file", json.loads(read(out))["uncovered"], ["[AC#3]", "[SM#1]", "[UC#1]"])
        check("write runs", main_(["write", "--dir", folder, "--inventory", inv_file, "--new", "ACME-7-01", "--new", "ACME-7-02", "--key", "ACME-7", "--out", out]), 0)
        check("write's table", read(os.path.join(folder, "_coverage.md")), text)
        check("a missing PRD is one line and exit 2", main_(["inventory", "--prd", os.path.join(tmp, "none.md"), "--out", out], quiet=True), 2)
        check("an unknown key is refused", main_(["write", "--dir", folder, "--inventory", inv_file, "--new", "ACME-7-09", "--out", out], quiet=True), 2)
        waits, ids = text.replace("| Limit | \u2014 |", "| Limit | [[ACME-7-01]] (new); to add by refining [[ACME-7-02]] |"), os.path.join(tmp, "ids.txt")
        part = os.path.join(folder, "EPIC-ACME-7-01-x", "epic.md")
        call = ["write", "--dir", folder, "--inventory", inv_file, "--refined", "ACME-7-01", "--key", "ACME-7", "--out", out]
        done = []
        for more in (["--settled", "[AC#3]", "--settled", "[AC#1]"], ["--settled-file", ids], ["--settled", "[AC#1]", "--settled-file", ids]):
            _put(part, one.replace("[AC#2] (rows)", "[AC#3]"))
            _put(os.path.join(folder, "_coverage.md"), waits)
            _put(ids, "\ufeff[AC#3]\r\n\n  [AC#1]  \n")
            done.append((main_(call + more), read(os.path.join(folder, "_coverage.md")), json.loads(read(out))["removed"]))
        check("--settled-file ends what --settled does", (done[1] == done[0], done[2] == done[0], done[0][0], done[0][2]), (True, True, 0, {"[AC#3]": ["to add by refining ACME-7-02"]}))
        for said in ("[AC#3], [AC#1]\n", "AC#3\n", "[AC#3]\n[AC#77]\n"):
            _put(ids, said)
            check(f"{said!r} is no list of ids", main_(call + ["--settled-file", ids], quiet=True), 2)
        _put(part, one)
        _put(os.path.join(folder, "_coverage.md"), text)
        os.makedirs(os.path.join(folder, "EPIC-ACME-7-03-it's"))
        _put(os.path.join(folder, "EPIC-ACME-7-03-it's", "epic.md"), _epic("ACME-7-03", ["[AC#3]"]))
        check("a folder outside the class of names is not read", sorted(epics_on_disk(folder)), ["ACME-7-01", "ACME-7-02"])
        _in_a_repository(check, tmp, folder, inv_file, out, one, two)
    print(f"selftest: {len(ran)} passed")
    return 0


def _reads(check, refused, tree):
    """The forms people write a requirement in, and mark it in."""
    def got(body, spec=None):
        inv = inventory("## Acceptance criteria\n" + body, spec)
        return [r["id"] for r in inv["requirements"]], inv["replaced"], inv["unplaced"]

    for name, line in (("a bold id", "- **[AC#1]** The system shall x."), ("a numbered item", "1. [FR#1] The system shall x."),
                       ("a plus", "+ [AC#4] x"), ("a heading", "### [US#2] Export"), ("a bold lead", "**[UC#3] A clerk leaves.** x"),
                       ("a table's row", "| [FR#2] | The system shall x. |")):
        rid = re.search(_ID, line).group(0)
        check(f"{name} opens a requirement", got(line + "\n")[0], [rid])
    check("a bold id keeps its words", inventory("- **[AC#1]** The system shall x.\n")["requirements"][0]["text"], "The system shall x.")
    check("a table that only names one opens none", got("| [AC#1] | [US#1] |\n\n- [AC#1] The system shall do more than that.\n- [US#1] As a clerk.\n")[0], ["[AC#1]", "[US#1]"])
    check("nor is its row the requirement's text, however long", inventory("| [AC#1] | a remark that is longer than the requirement |\n\n- [AC#1] The system shall x.\n")["requirements"][0]["text"], "The system shall x.")
    check("an id that opens nothing is named", got("- [AC#1] The system shall x, as [FR#7] asks.\n")[2], ["[FR#7]"])
    check("a list of the scope is not the requirement", inventory("## Scope\n- [US#1] export\n\n## Stories\n### [US#1] Export\nAs a clerk, I want to export a list.\n")["requirements"][0]["text"],
          "Export As a clerk, I want to export a list.")
    for name, words, by in (("the mark", "x. **Superseded by:** [AC#2] \u2014 why", "[AC#2]"), ("a mark with its id in bold", "x. **Superseded by [AC#2]**", "[AC#2]"),
                            ("a heading's mark", "x \u2014 Superseded by [AC#2], 2026-01-01", "[AC#2]"), ("a dated end", "x. **Withdrawn 2026-01-01:** no", None),
                            ("an end", "x. **Withdrawn:** no", None)):
        check(f"{name} binds nothing", got(f"- [AC#1] {words}\n- [AC#2] y\n")[:2], (["[AC#2]"], {"[AC#1]": by}))
    for name, words in (("a status in bold", "the status shows **Withdrawn** and the row stays."), ("plain prose", "an offer is superseded by [AC#2] or withdrawn.")):
        check(f"{name} is no mark", got(f"- [AC#1] {words}\n- [AC#2] y\n")[0], ["[AC#1]", "[AC#2]"])
    check("a mark counts wherever the id stands", got("- [US#1] export\n\n### [US#1] Export\nx **Superseded by:** [US#4]\n\n### [US#4] Export all\n")[:2], (["[US#4]"], {"[US#1]": "[US#4]"}))
    impact = "## Acceptance criteria\n- [AC#1] The export shall be a CSV file.\n\n## Documentation impact\n- [AC#1] needs a new page in the user guide, and a screenshot of the dialog.\n\n## History\n- [AC#1] stays; another was **Withdrawn:** on 3 May.\n"
    check("a later remark is neither its text nor its mark", [r["text"] for r in inventory(impact)["requirements"]], ["The export shall be a CSV file."])
    history = "## Change history\n- [AC#1] raised; the first draft was **Withdrawn:** 3 May.\n\n## Acceptance Criteria\n- [AC#1] The export shall hold 5,000 rows.\n"
    check("a history is no section of stories", [r["text"] for r in inventory(history)["requirements"]], ["The export shall hold 5,000 rows."])
    rows = "## Functional requirements\n| ID | Text |\n|---|---|\n| [FR#1] | It shall write CSV. |\n| [FR#2] | It shall write XML. **Withdrawn:** nobody asked |\n\n## Assumptions\n- [FR#1] waits for the bank.\n- [FR#2] was dropped.\n"
    check("a row among the requirements counts before a remark elsewhere", (inventory(rows)["requirements"][0]["text"], inventory(rows)["replaced"]), ("It shall write CSV.", {"[FR#2]": None}))
    demo = "## Acceptance Criteria\n- [AC#1] x\n- [AC#2] old **Superseded by:** [AC#1]\n\n## E2E Demo\n### [AC#2] Show the old one\n### [AC#1] Show it\n"
    check("and before a heading elsewhere", got(demo)[:2], (["[AC#1]"], {"[AC#2]": "[AC#1]"}))
    check("a mark with a bare id", got("- [AC#1] x **Superseded by:** AC#2\n- [AC#2] y\n")[1], {"[AC#1]": "[AC#2]"})
    check("a heading with a bold id has its title", inventory("### **[US#1]**: Export\nAs a clerk.\n")["requirements"][0]["title"], "Export As a clerk")
    check("the end of a chain", got("- [AC#1] x **Superseded by:** [AC#2]\n- [AC#2] x **Superseded by:** [AC#3]\n- [AC#3] y\n- [AC#4] x **Superseded by:** [AC#5]\n- [AC#5] x **Withdrawn:** z\n")[1],
          {"[AC#1]": "[AC#3]", "[AC#2]": "[AC#3]", "[AC#4]": None, "[AC#5]": None})
    check("a chain that runs in a circle", got("- [AC#1] x **Superseded by:** [AC#2]\n- [AC#2] x **Superseded by:** [AC#1]\n- [AC#3] y\n")[1], {"[AC#1]": None, "[AC#2]": None})
    spec = "### [U01]: Old \u2014 Superseded by [U02], 2026-01-01\n#### [AC01]: A\nx\n### [U02]: New\n#### [AC01]: A\ny\n"
    check("a criterion goes with its story", got("- [AC#1] x\n", spec)[1], {"[U01]": "[U02]", "[U01/AC01]": None})
    check("CRLF and a byte order mark", [r["id"] for r in inventory(_plain("\ufeff- [AC#1] x\r\n- [AC#2] y\r\n"))["requirements"]], ["[AC#1]", "[AC#2]"])
    prose = _epic("ACME-7-01", ["[AC#1]"]).replace("## Goal\nG.", "## Goal\nBuilds what [AC#1]\u2013[AC#4] and US#1 ask, with U2 connectors.")
    check("prose is no claim, and hides none", [(e["unreadable"], e["ids"]) for e in tree(prose).values()], [(None, {("AC#1",)})])


def _keeps(check, refused, tree, inv, eps, text, one, two):
    """What stands in a table that this script did not write stays, or the script says that it cannot write there."""
    row = "| [AC#1] | criterion | File format | [[ACME-7-01]] (new) | \u2705 |"
    check("the fixture's row", row in text, True)
    for name, new in (("an escaped bar in a cell", row.replace("File format", r"csv \| tsv")), ("a link with a title", row.replace("[[ACME-7-01]]", r"[[ACME-7-01\|Export]]")),
                      ("a word after the status", row.replace("\u2705 |", "\u2705 covered |")), ("a bold id", row.replace("[AC#1]", "**[AC#1]**")),
                      ("a note that opens like a key", row.replace("(new)", "(new); UTF-8 or UTF-16, Mia decides")),
                      ("a note that names an Epic", row.replace("(new)", "(new); see also: ACME-7-02 builds the page"))):
        was = text.replace(row, new)
        check(f"{name} stays", table(inv, eps, was)[0], was)
    esc = table(inv, eps, text.replace(row, row.replace("File format", r"csv \| tsv").replace("(new)", "(new), file side only")), refined=("ACME-7-01",))[0]
    check("and is still there in a row that changes", r"| csv \| tsv | [[ACME-7-01]] (refined), file side only | " in esc, True)
    legal = text + "\n## Open points\n| Req | Who | What |\n|---|---|---|\n| [AC#3] | Mia | waits for legal |\n"
    check("another table below stays", table(inv, eps, legal, refined=("ACME-7-01",))[0].endswith(legal[len(text):]), True)
    refused("two tables of this kind are refused", lambda: table(inv, eps, text + "\n" + text), "more than one")
    refused("a sixth column is refused", lambda: table(inv, eps, text.replace("| Status |", "| Status | Notes |")), "holds no table")
    refused("a text with no table is refused, never replaced", lambda: table(inv, eps, "# Coverage\nAsk Mia.\n"), "holds no table")
    refused("a second row of one id is refused", lambda: table(inv, eps, text.replace(row, row + "\n" + row)), "second row for [AC#1]")
    refused("a row of six cells is refused", lambda: table(inv, eps, text.replace(row, row + " x |")), "no row of five cells")
    low = "\n".join(l for l in text.split("\n") if not l.startswith("**Roll-up")) + "- **Roll-up: READY \u2014 7/7 requirements covered (100%), 0 gaps**\n"
    check("a roll-up below the table is kept right", table(inv, eps, low)[0].endswith("- **Roll-up: NEEDS WORK \u2014 4/7 requirements covered (57.1%), 3 gaps**\n"), True)
    bare = "\n".join(l for l in text.split("\n") if not l.startswith("**Roll-up"))
    check("a table without one gets one", "**Roll-up: NEEDS WORK \u2014 4/7" in table(inv, eps, bare)[0], True)

    lone = text.replace(row, "\n" + row)
    refused("a row apart from its table is refused", lambda: table(inv, eps, lone), "stands apart from its table")
    refused("the mark of a conflict is refused", lambda: table(inv, eps, text.replace(row, "<<<<<<< HEAD\n" + row)), "merge conflict")
    check("compare goes on beside a table it cannot read, and says why", (compare(inv, eps, lone)["uncovered"], compare(inv, eps, lone)["waiting"], "apart" in compare(inv, eps, lone)["table"]),
          (["[AC#3]", "[SM#1]", "[UC#1]"], {}, True))
    dashed = re.sub(r"\[(US|AC|SM|UC)#(\d)\]", r"\1-\2", text)
    check("the ids of an early release are brought up to date", table(inv, eps, dashed)[0], text)
    wide = _epic("ACME-7-01", ["All requirements of the PRD except [AC#3]"])
    check("an Epic that takes a set in words takes nothing it names", compare(inv, tree(wide, two))["uncovered"], ["[US#1]", "[AC#1]", "[AC#3]", "[SM#1]", "[UC#1]"])
    twice = text.replace(row, row.replace("(new)", "(new), file side; [[ACME-7-01]] (new), mail side waits for Mia"))
    check("an Epic twice in a cell keeps both words", "[[ACME-7-01]] (refined), file side, mail side waits for Mia | " in table(inv, eps, twice, refined=("ACME-7-01",))[0], True)

    # a part still to take, and what ends it
    waits = text.replace("| Limit | \u2014 |", "| Limit | [[ACME-7-01]] (exist), file side; to add by refining [[ACME-7-02]] |")
    part = tree(_epic("ACME-7-01", ["[US#1], [AC#1], [AC#3]"]), two)
    check("compare tells the Epic that still has to take it", compare(inv, part, waits)["waiting"], {"ACME-7-02": ["[AC#3]"]})
    done, did = table(inv, part, waits, refined=("ACME-7-01",), settled=("[AC#3]",))
    check("--settled ends it, and says what it took away", ([l for l in done.split("\n") if "[AC#3]" in l], did["removed"]),
          (["| [AC#3] | criterion | Limit | [[ACME-7-01]] (refined), file side | \u2705 |"], {"[AC#3]": ["to add by refining ACME-7-02"]}))
    lost, did = table(inv, tree(_epic("ACME-7-01", ["[US#1] to [US#2]"]), two), text, refined=("ACME-7-01",))
    check("an Epic of the run nobody can read takes nothing, and is named", ("ACME-7-01" in lost, list(did["unreadable"])), (False, ["ACME-7-01"]))
    did = table(inv, eps, text, later=(("[AC#1]", "ACME-7-01"),))[1]
    check("--later of an Epic that takes it already is named", did["not_later"], [{"id": "[AC#1]", "key": "ACME-7-01"}])
    said = text.replace("| Limit | \u2014 |", "| Limit | the page side is built by nobody |")
    did = table(inv, part, said, refined=("ACME-7-01",))[1]
    check("words beside a gap keep it one when an Epic comes in", did["kept_gap"], ["[AC#3]"])
    mail = waits.replace("to add by refining [[ACME-7-02]]", "to add by refining [[ACME-7-02]]; the mail is open")
    did = table(inv, part, mail, refined=("ACME-7-01",), other_text=done, fork_text=waits)[1]
    check("what the other run says is open stays open where this run settled the rest", (did["kept_gap"], did["gaps"]), (["[AC#3]"], {}))
    ours_open = text.replace("| Limit | \u2014 |", "| Limit | the page is open |")
    theirs_done = table(inv, part, text, refined=("ACME-7-01",))[0]
    check("and what this run says is open, where the other took it", table(inv, part, theirs_done, other_text=ours_open, fork_text=text)[1]["kept_gap"], ["[AC#3]"])
    left = table(inv, part, waits, refined=("ACME-7-02",), settled=("[AC#3]",))
    check("--settled ends nothing an Epic of the run did not take", (left[1]["not_settled"], left[1]["gaps"], "to add by refining [[ACME-7-02]]" in left[0]),
          (["[AC#3]"], {"ACME-7-02": ["[AC#3]"]}, True))
    taken = tree(_epic("ACME-7-01", ["[US#1], [AC#1], [AC#3]"]), _epic("ACME-7-02", ["[US#2], [AC#5], [AC#3]"]))
    check("words after a part go by name when it is taken", table(inv, taken, waits.replace("ACME-7-02]] |", "ACME-7-02]], once legal has signed |"), refined=("ACME-7-02",))[1]["removed"],
          {"[AC#3]": ["to add by refining ACME-7-02, once legal has signed"]})
    joined, did = table(inv, part, waits + "\n## Theirs\n", refined=("ACME-7-01",), other_text=done, fork_text=waits)
    check("what this run settled stays so on the other's table", [cells(l)[3:] for l in joined.split("\n") if l.startswith("| [AC#3]")], [["[[ACME-7-01]] (refined), file side", "\u2705"]])
    sign, bank = (text.replace(row, row.replace("(new)", f"(new), {w}")) for w in ("legal must sign", "waits for the bank"))
    for own_ in ((), ("ACME-7-01",)):
        said = table(inv, eps, bank, refined=own_, other_text=sign, fork_text=text)[0]
        check(f"what both runs wrote after one Epic stands, {'its own' if own_ else 'another'}'s", ["legal must sign" in said, "waits for the bank" in said], [True, True])
    refused("the other run's copy is named where it cannot be read", lambda: table(inv, eps, lone, other_text=text, fork_text=text), "the copy the other run merged")
    check("one both started from may be unreadable", table(inv, eps, text + "\n- more\n", other_text=text, fork_text=lone)[1]["laid_on"], True)
    words = waits.replace("to add by refining [[ACME-7-02]]", "the page is open")
    did = table(inv, part, words, refined=("ACME-7-01",))[1]
    check("a row left open in words is named, and is no gap to ask about", (did["kept_gap"], "[AC#3]" in did["unowned"]), (["[AC#3]"], False))
    check("--settled ends that too", table(inv, part, words, refined=("ACME-7-01",), settled=("[AC#3]",))[1]["removed"], {"[AC#3]": ["the page is open"]})
    did = table(inv, part, waits.replace("ACME-7-02]] |", "ACME-7-09]] |"))[1]
    check("an Epic that is gone is named", (did["gone"], "[AC#3]" in did["unowned"], did["gaps"]), ({"ACME-7-09": ["[AC#3]"]}, True, {}))
    did = table(inv, tree(_epic("ACME-7-01", ["[US#1]"]), two), text.replace(row, row.replace("(new)", "(new), file side only")))[1]
    check("words that go with an Epic are named", did["removed"], {"[AC#1]": ["ACME-7-01, file side only"]})

    # two runs: each adds to the copy both started from
    theirs = text.replace("\n\n| Req", "\n\nTheirs: ask Mia.\n\n| Req", 1) + "\n## Theirs\n- one\n"
    ours = text.replace("\n\n| Req", "\n\nOurs: legal approves [AC#5].\n\n| Req", 1) + "\n## Decisions\n- two\n"
    both, did = table(inv, eps, theirs, other_text=ours, fork_text=text)
    check("the notes of both runs stand", [w in both for w in ("Theirs: ask Mia.", "Ours: legal approves", "## Theirs\n- one", "## Decisions\n- two")], [True] * 4)
    check("and it says that it laid one on the other", (did["laid_on"], both.count("| Req |")), (True, 1))
    gone = theirs.replace("Theirs: ask Mia.\n\n", "")
    check("a line the other run took out stays out", "Ask Bo" in table(inv, eps, gone, other_text=ours.replace("Ours:", "Ask Bo.\nOurs:"), fork_text=text.replace("\n\n| Req", "\n\nAsk Bo.\n\n| Req", 1))[0], False)
    newer = theirs.replace("| [AC#3] | criterion | Limit | \u2014 | \u274c gap |", "| [AC#7] | criterion | New limit | [[ACME-7-01]] (refined) | \u2705 |")
    rows, did = table(inv, eps, newer, other_text=text, fork_text=text)
    check("a requirement only the other run's PRD holds stays, the one it replaced stays out", (did["newer"], did["dropped"], "[AC#7]" in rows, "| [AC#3] |" in rows),
          (["[AC#7]"], ["[AC#3]"], True, False))


def _in_a_repository(check, tmp, folder, inv_file, out, one, two):
    """Another run merged its table and its Epic while this one refined ACME-7-02."""
    import subprocess
    env = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}

    def git(*a):
        subprocess.run(["git", "-C", tmp, *a], check=True, capture_output=True, env=env)

    git("init", "-q", "-b", "main")
    git("config", "maintenance.auto", "false")
    git("add", "-A")
    git("commit", "-qm", "start")
    git("checkout", "-qb", "theirs")
    _put(os.path.join(folder, "EPIC-ACME-7-01-x", "epic.md"), one.replace("[AC#2] (rows)", "[AC#3]"))
    main_(["write", "--dir", folder, "--inventory", inv_file, "--refined", "ACME-7-01", "--out", out])
    git("commit", "-qam", "theirs")
    git("checkout", "-q", "main")
    _put(os.path.join(folder, "EPIC-ACME-7-02-x", "epic.md"), two.replace("[AC#5]", "[AC#5], [SM#1]"))
    main_(["write", "--dir", folder, "--inventory", inv_file, "--refined", "ACME-7-02", "--out", out])
    check("laid on the other run's table", main_(["write", "--dir", folder, "--inventory", inv_file, "--refined", "ACME-7-02",
                                                  "--specs", tmp, "--onto", "theirs", "--out", out]), 0)
    rows = {cells(l)[0]: cells(l)[3:] for l in read(os.path.join(folder, "_coverage.md")).split("\n") if _ROW.match(l)}
    earlier = os.path.join(folder, "EPIC-ACME-7-04-x")  # an Epic of this branch alone, and one it refined before this run
    os.makedirs(earlier)
    _put(os.path.join(earlier, "epic.md"), _epic("ACME-7-04", ["[UC#1]"]))
    git("add", "-A")
    git("commit", "-qm", "this branch")
    _put(os.path.join(folder, "EPIC-ACME-7-04-x", "epic.md"), _epic("ACME-7-04", ["[UC#1], [AC#1]"]))
    main_(["write", "--dir", folder, "--inventory", inv_file, "--refined", "ACME-7-04", "--specs", tmp, "--onto", "theirs", "--out", out])
    now = {cells(l)[0]: cells(l)[3] for l in read(os.path.join(folder, "_coverage.md")).split("\n") if _ROW.match(l)}
    check("an Epic this branch changed before the run is read here", (now["[SM#1]"], now["[UC#1]"], now["[AC#3]"]),
          ("[[ACME-7-02]] (refined)", "[[ACME-7-04]] (refined)", "[[ACME-7-01]] (refined)"))
    git("commit", "-qam", "this branch again")
    git("checkout", "-qb", "ahead")
    call = ["write", "--dir", folder, "--inventory", inv_file, "--refined", "ACME-7-04", "--out", out]
    main_(call)
    held = read(os.path.join(folder, "_coverage.md"))
    main_(call + ["--specs", tmp, "--onto", "main"])
    check("where nobody else moved, --onto changes nothing", read(os.path.join(folder, "_coverage.md")), held)
    _states(check)
    check("both runs' rows, one table", (rows["[AC#3]"], rows["[SM#1]"], rows["[AC#1]"]),
          (["[[ACME-7-01]] (refined)", "✅"], ["[[ACME-7-02]] (refined)", "✅"], ["[[ACME-7-01]] (refined)", "✅"]))


def _states(check):
    """What --onto makes of an Epic this branch took away, of a clone without the shared history, and of a name's accents."""
    import subprocess
    env = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}
    with tempfile.TemporaryDirectory() as root:
        folder = os.path.join(root, "x", "PRD-ACME-7-r\u00e9sum\u00e9")
        epic_ = os.path.join(folder, "EPIC-ACME-7-01-x", "epic.md")
        os.makedirs(os.path.dirname(epic_))
        inv, out, table_ = os.path.join(root, "inv.json"), os.path.join(root, "out.json"), os.path.join(folder, "_coverage.md")

        def git(*a):
            subprocess.run(["git", "-C", root, *a], check=True, capture_output=True, env=env)

        def write(*a, where=folder):
            return main_(["write", "--dir", where, "--inventory", inv, "--key", "ACME-7", "--out", out, *a], quiet=True)

        git("init", "-q", "-b", "main")
        git("config", "maintenance.auto", "false")
        _put(os.path.join(folder, "prd.md"), PRD)
        _put(epic_, _epic("ACME-7-01", ["[AC#1]"]))
        main_(["inventory", "--prd", os.path.join(folder, "prd.md"), "--out", inv], quiet=True)
        write()
        git("add", "-A")
        git("commit", "-qm", "start")
        os.unlink(epic_)
        write("--specs", root, "--onto", "main")
        check("an Epic this branch took away covers nothing", "ACME-7-01" in read(table_), False)
        git("checkout", "-q", "--", ".")
        git("checkout", "-qb", "theirs")
        _put(epic_, _epic("ACME-7-01", ["[AC#1], [AC#3]"]))
        write("--refined", "ACME-7-01")
        git("commit", "-qam", "theirs")
        git("checkout", "-q", "main")
        os.unlink(epic_)
        write("--specs", root, "--onto", "theirs")
        check("nor where another run changed it meanwhile", "ACME-7-01" in read(table_), False)
        git("checkout", "-q", "--", ".")
        git("checkout", "-qb", "without", "main")
        git("rm", "-qr", "--", os.path.dirname(epic_))
        write()
        git("commit", "-qam", "without")
        git("checkout", "-q", "main")
        write("--specs", root, "--onto", "without")
        check("an Epic another run took away covers nothing", "ACME-7-01" in read(table_), False)
        git("checkout", "-q", "--", ".")
        for branch, name in (("three", "EPIC-ACME-7-03-theirs"), (None, "EPIC-ACME-7-03-ours")):
            if branch:
                git("checkout", "-qb", branch)
            os.makedirs(os.path.join(folder, name))
            _put(os.path.join(folder, name, "epic.md"), _epic("ACME-7-03", ["[AC#3]"]))
            if branch:
                git("add", "-A")
                git("commit", "-qm", branch)
                git("checkout", "-q", "main")
        held = _raw(table_)
        check("one key for two Epics is refused, and nothing is written", (write("--new", "ACME-7-03", "--specs", root, "--onto", "three"), _raw(table_) == held), (2, True))
        os.unlink(os.path.join(folder, "EPIC-ACME-7-03-ours", "epic.md"))
        git("checkout", "-qb", "renamed")
        git("mv", "x/" + os.path.basename(folder), "x/PRD-ACME-7-exports")
        git("commit", "-qm", "renamed")
        git("checkout", "-q", "main")
        held = _raw(table_)
        check("a folder renamed on the other side is refused, and nothing is written", (write("--specs", root, "--onto", "renamed"), _raw(table_) == held), (2, True))
        import unicodedata
        typed = os.path.join(root, "x", unicodedata.normalize("NFD", os.path.basename(folder)))
        if os.path.isdir(typed):  # a file system that takes both spellings for one folder, as macOS's does
            write("--specs", root, "--onto", "theirs", where=typed)
            check("a name's accents in either form", json.loads(read(out))["counts"]["covered"], 2)
            git("checkout", "-q", "--", ".")
        _put(table_, _raw(table_).replace("\n", "\r\n"))
        held = _raw(table_)
        write()
        check("line endings are the file's own", _raw(table_) == held and "\r\n" in held, True)
        git("checkout", "-q", "--", ".")
        git("checkout", "-q", "--orphan", "alone")
        git("commit", "-qm", "alone")
        held = _raw(table_)
        check("no shared history is refused, and nothing is written", (write("--specs", root, "--onto", "theirs"), _raw(table_) == held), (2, True))
        os.unlink(epic_)
        os.symlink(os.path.join(folder, "prd.md"), epic_)
        check("a linked epic.md is named", [e["unreadable"] for e in epics_on_disk(folder).values()], ["its epic.md is a symbolic link"])


def _put(path, text):
    folder = os.path.dirname(path)
    if os.path.islink(path):
        raise NotRun(f"{path} is a symbolic link, and nothing is written through one")
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".epic-coverage-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


# ---------------------------------------------------------------- the command line

def _later(value):
    m = re.fullmatch(r"\s*(\[[^=]+\])\s*=\s*(" + _KEY + r")\s*", value)
    if not m:
        raise argparse.ArgumentTypeError("--later takes [ID]=KEY")
    return m.group(1), m.group(2)


def _ids(path, inv):
    """The ids of a file that holds one on each line, in brackets."""
    out = []
    for n, line in enumerate(read(path).splitlines(), 1):
        cited = line.strip()
        if not cited:
            continue
        if not re.fullmatch(r"\[[^\[\]]+\]", cited):
            raise NotRun(f"line {n} of {path} is not one id in brackets")
        if norm(cited) not in {norm(r["id"]) for r in inv["requirements"]}:
            raise NotRun(f"line {n} of {path} names {cited}, which is no live requirement")
        out.append(cited)
    return out


def main_(argv, quiet=False):
    p = argparse.ArgumentParser(prog="epic-coverage.py")
    p.add_argument("--selftest", action="store_true")
    sub = p.add_subparsers(dest="command")
    a = sub.add_parser("inventory")
    a.add_argument("--prd", required=True)
    a.add_argument("--spec")
    b = sub.add_parser("compare")
    c = sub.add_parser("write")
    for x in (b, c):
        x.add_argument("--dir", required=True)
        x.add_argument("--inventory", required=True)
    c.add_argument("--new", action="append", default=[])
    c.add_argument("--refined", action="append", default=[])
    c.add_argument("--later", action="append", default=[], type=_later)
    c.add_argument("--settled", action="append", default=[])
    c.add_argument("--settled-file")
    c.add_argument("--specs")
    c.add_argument("--onto")
    c.add_argument("--key", default="")
    for x in (a, b, c):
        x.add_argument("--out", required=True)
    args = p.parse_args(argv)
    if args.selftest:
        return selftest()
    if not args.command:
        p.error("name inventory, compare or write")
    try:
        said = _run(args)
    except (NotRun, L.LineageError) as exc:
        if not quiet:
            print("epic-coverage: not run (%s)" % re.sub(r"\s+", " ", str(exc)), file=sys.stderr)
        return 2
    if not quiet and argv is not None and sys.argv[1:] == list(argv):
        print(said)
    return 0


def _run(args):
    if args.command == "inventory":
        inv = inventory(read(args.prd), read(args.spec) if args.spec else None)
        _put(args.out, json.dumps(inv, ensure_ascii=False, indent=1) + "\n")
        return f"inventory: {len(inv['requirements'])} live requirements, {len(inv['replaced'])} replaced or withdrawn"
    try:
        inv = json.loads(read(args.inventory))
        rows = inv["requirements"]
    except (ValueError, KeyError, TypeError):
        raise NotRun(f"{args.inventory} is no inventory")
    epics = epics_on_disk(args.dir)
    path = os.path.join(args.dir, "_coverage.md")
    if os.path.islink(path):
        raise NotRun(f"{path} is a symbolic link, and nothing is read or written through one")
    raw = _raw(path) if os.path.isfile(path) else None
    ours = None if raw is None else _plain(raw)
    if args.command == "compare":
        got = compare(inv, epics, ours)
        _put(args.out, json.dumps(got, ensure_ascii=False, indent=1) + "\n")
        n = got["counts"]
        return f"compare: {len(epics)} Epics cover {n['covered']} of {n['requirements']} requirements; {len(got['replaced'])} name a replaced one"
    for k in args.new + args.refined + [k for _, k in args.later]:
        if k not in epics:
            raise NotRun(f"no Epic under {args.dir} asserts {k}")
    settled = args.settled + (_ids(args.settled_file, inv) if args.settled_file else [])
    base, other, stood = ours, None, None
    if args.onto:
        if not args.specs:
            raise NotRun("--onto needs --specs")
        theirs, there = at_ref(args.specs, args.onto, args.dir)
        rc, fork = L._git(args.specs, "merge-base", "HEAD", args.onto)
        if rc != 0:
            raise NotRun(f"this clone holds no commit that HEAD and {args.onto} share; fetch more of its history (git fetch --unshallow)")
        was, stood = at_ref(args.specs, fork.decode().strip(), args.dir)
        if (was or stood is not None) and not theirs and there is None:
            raise NotRun(f"{args.onto} holds nothing under {os.path.basename(os.path.normpath(args.dir))} any more: the folder was renamed or taken away there")
        own = set(args.new) | set(args.refined)
        for k in [k for k in was if k not in theirs and k not in own and k in epics and _same(epics[k], was[k])]:
            del epics[k]  # another run took it away
        for k, e in theirs.items():  # another run's copy counts where that run changed it and this checkout did not
            here = epics.get(k)
            if here and k not in was and _folder(here) != _folder(e):
                raise NotRun(f"two runs gave the key {k} to an Epic each: {_folder(here)} here and {_folder(e)} on {args.onto}; this one needs another key")
            if k in own or _same(e, was.get(k)) or k in was and (k not in epics or not _same(epics[k], was[k])):
                continue
            epics[k] = e
        if there is not None and there != stood and there != ours:
            base, other = there, ours
    text, did = table(inv, epics, base, set(args.new), set(args.refined), args.later, settled, other, stood, args.key)
    if raw is not None and "\r\n" in raw:
        text = text.replace("\n", "\r\n")
    if raw is not None and raw.startswith("\ufeff"):
        text = "\ufeff" + text
    if text != raw:
        _put(path, text)
    _put(args.out, json.dumps(did, ensure_ascii=False, indent=1) + "\n")
    n = did["counts"]
    return (f"write: {n['covered']} of {n['requirements']} requirements covered, {n['gaps']} gaps; {len(did['changed'])} rows changed, "
            f"{len(did['added'])} added, {len(did['dropped'])} dropped" + ("; laid on another run's table" if did["laid_on"] else ""))


if __name__ == "__main__":
    sys.exit(main_(sys.argv[1:]))
