#!/usr/bin/env python3
"""epic-coverage.py — what a PRD requires, which of its Epics takes each requirement, and the table that says so.

  epic-coverage.py inventory --prd <prd.md> [--spec <specification.md>] --out <file>
  epic-coverage.py compare --dir <PRD folder> --inventory <file> --out <file>
  epic-coverage.py write --dir <PRD folder> --inventory <file> [--new <KEY>]... [--refined <KEY>]... [--later <ID>=<KEY>]...
                         [--specs <root> --onto <ref>] [--key <PRD-KEY>] --out <file>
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
--later writes one. --new and --refined name the Epics this run wrote. With --onto, a table another run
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
            os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words.read().split(b"\0")[-len(sys.orig_argv):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

HERE = os.path.dirname(os.path.abspath(__file__))
_KEY = r"[A-Z][A-Z0-9_]*(?:-\d+)+"
KEY = re.compile(_KEY + r"\Z")
TYPES = {"US": "story", "AC": "criterion", "SM": "metric", "SMC": "metric", "UC": "use-case", "FR": "functional"}
GAP, DONE = "❌ gap", "✅"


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
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        raise NotRun(f"cannot read {path}: {exc}")


def shown(path):
    """An id path as a table writes it: ('US#1',) is [US#1], ('U01', 'AC02') is [U01/AC02]."""
    return "[" + "/".join(path) + "]"


def norm(cited):
    """An id in any of its written forms, as one tuple: [U01]/[AC02] and [U1/AC2] are the same."""
    return L._id_path(cited)


# ---------------------------------------------------------------- inventory

_BY = re.compile(r"Superseded by:?(?:\*\*)?:?\s+((?:\[[^\]]*\]/?)+)")
_DEAD = re.compile(r"\*\*(?:Superseded by|Withdrawn):?\*\*:?")  # what prd-format puts into the text of a requirement that binds nothing
_LEAD = re.compile(r"^\*\*\[((?:US|UC|FR|SM|SMC|AC)#\d+)\]")  # a use case may open so, with no list mark


def _prd_items(text):
    """[(id, the text after it on its line and below)] of a PRD: from the line that opens an item to the next that opens
    one, a heading, a label over a group, or a rule. Where an id opens two, the first counts."""
    row = L.kinds()["prd"]
    starts = [re.compile(it["start"]) for it in row["items"]] + [_LEAD]
    label = re.compile(row["label"])
    notes = [re.compile(p) for p in row["notes"]]
    lines = L._strip_frontmatter(text).split("\n")
    code = L._coded(lines, lambda ln: any(rx.search(ln) for rx in starts))
    found, at, below = {}, None, None
    for i, line in enumerate(lines):
        h = None if i in code else L.HEADING.match(line)
        if h and (below is None or len(h.group(1)) <= below):
            below = len(h.group(1)) if any(n.search(line) for n in notes) else None
        if below is not None:
            at = None
            continue
        m = None if i in code else next((m for m in (rx.search(line) for rx in starts) if m), None)
        if m:
            at = found.setdefault(m.group(1), []) if m.group(1) not in found else None
            if at is not None:
                at.append(("**" if m.re is _LEAD else "") + line[m.end():].strip().lstrip(":—–- ").strip())
        elif h or i not in code and (label.match(line) or L.RULE.match(line)):
            at = None
        elif at is not None:
            at.append(line.strip())
    return [(k, " ".join(x for x in v if x)) for k, v in found.items()]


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
    for rid, words in _prd_items(prd):
        if _DEAD.search(words):
            by = _BY.search(words)
            replaced[shown((rid,))] = _replacement(by and by.group(1), (rid,))
        else:
            rows.append({"id": shown((rid,)), "type": TYPES[rid.split("#")[0]], "title": _title(words, words), "text": words})
    if not rows:
        raise NotRun("the PRD states no live requirement")
    if spec is not None:
        said = _spec_said(spec)
        for key, content in L.items("specification", spec).items():
            path = tuple(re.findall(r"\[([^\]]+)\]", key)) if key.startswith("[") else ()
            if not path or len(path) > 2:
                continue  # a section's own text, or a test case
            rest, by = said.get(path, ("", None))
            if content == L.WITHDRAWN:
                replaced[shown(path)] = _replacement(by, path)
            else:
                rows.append({"id": shown(path), "type": "spec-story" if len(path) == 1 else "spec-criterion",
                             "title": _title(rest, content), "text": content.split("\0")[0]})
    return {"source": "prd" + (" + PRD-level spec" if spec is not None else ""), "requirements": rows, "replaced": replaced}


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
    """What the table and the plan need of one epic.md; ids None where they cannot be told, `why` saying so."""
    ids = L._epic_ids(text)
    why = None
    if ids is None:
        why = "no `## Covers`" if not re.search(r"(?m)^## Covers\b", text) else "an id in a form that cannot be read: " + _culprit(text)
    elif ids.wider:
        why = "its `## Covers` takes a whole set in words"
    title = re.search(r"(?m)^# (.+)$", L._strip_frontmatter(text))
    return {"key": _front(text, "key"), "title": title.group(1).strip() if title else "", "path": path,
            "criteria": _count(text, "Acceptance criteria"), "stories": _count(text, "Suggested stories"),
            "kept_whole": _front(text, "kept_whole") or None, "unreadable": why,
            "ids": None if ids is None else {tuple(p) for p in ids.covers}}


def _culprit(text):
    """The first line that makes the ids of an Epic unreadable: with an id anybody can read in its place, they can be told."""
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if re.search(r"[A-Z]+#?\d", line) and L._epic_ids("\n".join(lines[:i] + ["- [AC#1]"] + lines[i + 1:])) is not None:
            return "line %d" % (i + 1)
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
        if name.startswith("EPIC-") and L._path_in_class(name) and os.path.isfile(path) and not os.path.islink(path):
            out.append(epic(read(path), path))
    return _keyed(out)


def _keyed(found):
    out = {}
    for e in found:
        if not KEY.match(e["key"]):  # its row says so, and nothing is said to be covered by it
            out[e["path"]] = {**e, "key": "", "ids": None, "unreadable": "it asserts no key"}
            continue
        if e["key"] in out:
            raise NotRun(f"two Epics assert {e['key']}: {out[e['key']]['path']} and {e['path']}")
        out[e["key"]] = e
    return out


def _same(a, b):
    return a is not None and b is not None and a["ids"] == b["ids"]


def at_ref(specs, ref, folder):
    """(the Epics under a PRD folder as <ref> holds them, its _coverage.md there or None)."""
    rel = os.path.relpath(os.path.realpath(folder), os.path.realpath(specs))
    if rel.startswith(".."):
        raise NotRun(f"{folder} is not under {specs}")
    try:
        rc, out = L._git(specs, "ls-tree", "-z", "--name-only", ref, "--", "./" + rel + "/", settings=("--literal-pathspecs", *L._AS_SPELLED))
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
    return _keyed(found), table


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


def compare(inv, epics):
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
    return {"epics": out, "uncovered": [i for i, v in by.items() if not v], "replaced": replaced, "unknown": unknown,
            "counts": {"requirements": len(by), "covered": covered, "uncovered": len(by) - covered}}


# ---------------------------------------------------------------- the table

_ROW = re.compile(r"^\|\s*(\[?[A-Z]+#?\d+[^|]*?)\s*\|")  # [US#1], [U01/AC02], [U01]/[AC02], and U01/AC02 as some runs wrote it
_ENTRY = re.compile(r"^((?:[^:]*:\s*)?)(?:\[\[)?(" + _KEY + r")(?:\]\])?\s*(?:\((new|refined|exist)\))?(.*)$", re.S)
_LATER = re.compile(r"^to add by refining\s+(?:\[\[)?(" + _KEY + r")(?:\]\])?(.*)$", re.S)
_ROLL = re.compile(r"(?m)^\*\*Roll-up:.*$")
_SOURCE = re.compile(r"(?m)^_source:.*$")


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def entries(cell):
    """(the Epics a cell names: {key: (label, the words before it, those after)}, {key still to take it: what follows}, any
    other words)."""
    named, later, other = {}, {}, []
    for part in (p.strip() for p in cell.split(";")):
        if part in ("", "—", "-", "–"):
            continue
        m = _LATER.match(part)
        if m:
            later[m.group(1)] = m.group(2)
            continue
        m = _ENTRY.match(part)
        if m:
            named[m.group(2)] = (m.group(3), m.group(1), m.group(4).rstrip())
        else:
            other.append(part)
    return named, later, other


def parse(text):
    """(the lines above the rows, {id path: its line}, the lines below), or None where there is no table."""
    lines = text.split("\n")
    at = [i for i, l in enumerate(lines) if _ROW.match(l)]
    if not at:
        return None
    rows = {}
    for i in at:
        rows.setdefault(norm(_ROW.match(lines[i]).group(1)), lines[i])
    return lines[:at[0]], rows, [l for l in lines[at[-1] + 1:]]


def table(inv, epics, text, new=(), refined=(), later=(), other_text=None, key=""):
    """(_coverage.md brought in step, what was done). <other_text> is this run's own copy where <text> is another's:
    the notes of both stand."""
    rows = inv["requirements"]
    parsed = parse(text) if text else None
    if parsed is None:
        head = [f"# Requirement coverage — {key}".rstrip(" —"), "", "_source: prd_", "**Roll-up: **", "",
                "| Req | Type | Text (short) | Covered by | Status |", "|---|---|---|---|---|"]
        parsed = head, {}, [""]
    head, old, tail = parsed
    mine = (parse(other_text) or ([], {}, []))[1] if other_text else {}
    by = takers(rows, epics)
    asked = {}
    for rid, k in later:
        asked.setdefault(norm(rid), []).append(k)
    live = {norm(r["id"]) for r in rows}
    for path in asked:
        if path not in live:
            raise NotRun(f"--later names {shown(path)}, which is no live requirement")
    link = not old or any("[[" in l for l in old.values())
    name = (lambda k: f"[[{k}]]") if link else (lambda k: k)
    did = {"changed": [], "added": [], "dropped": [shown(p) for p in old if p not in live], "kept_gap": [], "gaps": {}, "unowned": []}
    unread = {k for k, e in epics.items() if e["ids"] is None}
    out, order = {}, []
    for r in rows:
        path = norm(r["id"])
        line = old.get(path)
        was = cells(line) if line else None
        named, notes, words = entries(was[3]) if was and len(was) >= 5 else ({}, {}, [])
        left_open = [set(named)] if named and was[4] != DONE else []  # the Epics of a row a run left a gap all the same
        if path in mine:
            theirs = cells(mine[path])
            if len(theirs) >= 5:
                n2, l2, w2 = entries(theirs[3])
                left_open += [set(n2)] if n2 and theirs[4] != DONE else []
                notes = {**l2, **notes}
                words += [w for w in w2 if w not in words]
                named.update({k: v for k, v in n2.items() if k not in named})  # one that takes it no more goes below
        for k in asked.get(path, ()):
            notes.setdefault(k, "")
        keep = {k: v for k, v in named.items() if k in by[r["id"]] or k in unread}
        takes = by[r["id"]]
        if r["type"] == "spec-story" and keep:  # its criteria's rows say who takes each: its own gains this run's Epics alone
            takes = [k for k in takes if k in new or k in refined]
        for k in takes:
            keep.setdefault(k, ("exist", "", ""))
        for k in keep:
            if k in new or k in refined:
                keep[k] = ("new" if k in new else "refined", *keep[k][1:])
        notes = {k: v for k, v in notes.items() if k not in keep}
        said = [f"{first}{name(k)}{f' ({lab})' if lab else ''}{more}" for k, (lab, first, more) in keep.items()] \
            + [f"to add by refining {name(k)}{more}" for k, more in notes.items()] + words
        open_ = not keep or bool(notes)
        if not open_ and any(set(keep) <= s for s in left_open):
            open_ = True  # an Epic covers it and a run left it open: in words this does not read, so it stays so
            did["kept_gap"].append(r["id"])
        status = GAP if open_ else DONE
        if was and len(was) >= 5 and (set(keep), notes, words, status) == (set(entries(was[3])[0]), *entries(was[3])[1:], was[4]) \
                and all(keep[k] == entries(was[3])[0][k] for k in keep):
            out[path] = line
        else:
            kind, short = (was[1], was[2]) if was and len(was) >= 5 else (r["type"], r["title"])
            out[path] = f"| {r['id'] if not was else was[0]} | {kind} | {short} | {'; '.join(said) or '—'} | {status} |"
            (did["changed"] if line else did["added"]).append(r["id"])
        if open_:
            for k in notes:
                did["gaps"].setdefault(k, []).append(r["id"])
            if not notes:
                did["unowned"].append(r["id"])
    order = [p for p in old if p in out]
    last = None
    for r in rows:  # a new row stands after the one that precedes it in the inventory
        path = norm(r["id"])
        if path not in old:
            order.insert(order.index(last) + 1 if last is not None else 0, path)
        last = path
    gaps = sum(1 for p in out if cells(out[p])[4] != DONE)
    total = len(out)
    share = f"{100 * (total - gaps) / total:.1f}".removesuffix(".0") if sys.version_info >= (3, 9) else ""
    top = "\n".join(head)
    before = _ROLL.search(top)
    verdict = "READY" if not gaps else "NOT READY" if before and "NOT READY" in before.group(0) else "NEEDS WORK"
    roll = f"**Roll-up: {verdict} — {total - gaps}/{total} requirements covered ({share}%), {gaps} gap{'' if gaps == 1 else 's'}**"
    top = _ROLL.sub(lambda m: roll, top, 1) if before else top
    top = _SOURCE.sub(lambda m: f"_source: {inv['source']}_", top, 1)
    did["counts"] = {"requirements": total, "covered": total - gaps, "gaps": gaps}
    did["unreadable"] = {k: e["unreadable"] for k, e in epics.items() if e["unreadable"]}  # one with no key by its path
    return "\n".join([top] + [out[p] for p in order] + tail), did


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
        os.makedirs(os.path.join(folder, "EPIC-ACME-7-03-it's"))
        _put(os.path.join(folder, "EPIC-ACME-7-03-it's", "epic.md"), _epic("ACME-7-03", ["[AC#3]"]))
        check("a folder outside the class of names is not read", sorted(epics_on_disk(folder)), ["ACME-7-01", "ACME-7-02"])
        _in_a_repository(check, tmp, folder, inv_file, out, one, two)
    print(f"selftest: {len(ran)} passed")
    return 0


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
    check("both runs' rows, one table", (rows["[AC#3]"], rows["[SM#1]"], rows["[AC#1]"]),
          (["[[ACME-7-01]] (refined)", "✅"], ["[[ACME-7-02]] (refined)", "✅"], ["[[ACME-7-01]] (refined)", "✅"]))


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
    if args.command == "compare":
        got = compare(inv, epics)
        _put(args.out, json.dumps(got, ensure_ascii=False, indent=1) + "\n")
        n = got["counts"]
        return f"compare: {len(epics)} Epics cover {n['covered']} of {n['requirements']} requirements; {len(got['replaced'])} name a replaced one"
    for k in args.new + args.refined + [k for _, k in args.later]:
        if k not in epics:
            raise NotRun(f"no Epic under {args.dir} asserts {k}")
    path = os.path.join(args.dir, "_coverage.md")
    ours = read(path) if os.path.isfile(path) else None
    base, other = ours, None
    if args.onto:
        if not args.specs:
            raise NotRun("--onto needs --specs")
        theirs, there = at_ref(args.specs, args.onto, args.dir)
        rc, fork = L._git(args.specs, "merge-base", "HEAD", args.onto)
        was, stood = at_ref(args.specs, fork.decode().strip(), args.dir) if rc == 0 else ({}, None)
        own = set(args.new) | set(args.refined)
        for k, e in theirs.items():  # another run's copy counts where that run changed it and this checkout did not
            if k not in own and (k not in epics or not _same(e, was.get(k)) and (k not in was or _same(epics[k], was[k]))):
                epics[k] = e
        if there is not None and there != stood:
            base, other = there, ours
    text, did = table(inv, epics, base, set(args.new), set(args.refined), args.later, other, args.key)
    _put(path, text)
    _put(args.out, json.dumps(did, ensure_ascii=False, indent=1) + "\n")
    n = did["counts"]
    return (f"write: {n['covered']} of {n['requirements']} requirements covered, {n['gaps']} gaps; "
            f"{len(did['changed'])} rows changed, {len(did['added'])} added, {len(did['dropped'])} dropped")


if __name__ == "__main__":
    sys.exit(main_(sys.argv[1:]))
