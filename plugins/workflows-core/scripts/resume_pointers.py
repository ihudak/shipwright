#!/usr/bin/env python3
"""resume_pointers.py — which resume pointers of one folder are open, and which can be deleted.

The rules are session-hygiene §1's (*Read the folder's open pointers first*). A folder holds one pointer per run,
dev-workflows/resume/<name>.md, and perhaps the legacy dev-workflows/resume.md. A pointer is readable where it holds
each of NEEDED's lines exactly once. A run finds that out only for a pointer it opens, and it opens none that another
lists; classify says what follows. This module takes file contents and gives back names: it reads no file and knows no
git. after-merge.py calls it, and holds its selftest.
"""
import re

NEEDED = ("Last completed", "Next step", "Carry-forward decisions", "Read")
LEGACY_DAYS = 14  # how long the legacy file must have stood unchanged: an older release's open branch may still edit it
_LEGACY = re.compile(r"resume\.md \((.*)\)\Z")


def _lines(text, name):
    """What each template line <name> of a pointer holds: none, one, or more where the line is repeated."""
    opening = "- **%s:**" % name
    return [line[len(opening):].strip() for line in text.split("\n") if line.startswith(opening)]


def _readable(text):
    return all(len(_lines(text, name)) == 1 for name in NEEDED)


def _entries(text):
    """The entries of every *Read* line a pointer holds, readable or not: what §1's step 1 prints for it."""
    return {entry.strip().strip("`") for line in _lines(text, "Read") for entry in line.split(",")}


def _datetime(legacy):
    """The datetime the legacy file's one *Last completed* line ends with, as it reads, or None."""
    lines = _lines(legacy, "Last completed")
    found = re.findall(r"\(([^()]*)\)", lines[0]) if len(lines) == 1 else []
    return found[-1] if found else None


def classify(files, legacy, legacy_age_days):
    """{open, removable, unreadable, legacy} for a folder: <files> is {name: content} of its per-run pointers, <legacy>
    the legacy file's content or None, <legacy_age_days> the whole days it has stood unchanged, None where unknown.

    What is open is what a run following §1's two steps takes as open. Every pointer's *Read* lines count at first, and
    a pointer no other's counted line lists is opened; one found unreadable then has its lines dropped, which can open
    more. A pointer that is listed is never opened, so its own lines go on counting, unreadable or not.

    open         the readable pointers opened
    unreadable   the unreadable ones opened, which stay
    removable    the rest, each listed by a line that still counts. An entry that names no file of <files> names nothing
    legacy       none: there is no such file; open: no line that still counts lists it with the datetime it holds now;
                 removable: one does, and it is LEGACY_DAYS old; waiting: one does, and it is not

    Deleting all of removable, with the legacy file where that is removable, reopens nothing: only opened pointers are
    left, and with fewer lines counting each is opened again. Where the legacy file is waiting it stays, so nothing may
    go, and removable is empty: deleting the pointer that lists it would reopen it. The pointers that are not open then
    stand in no list."""
    counted = {name: _entries(text) for name, text in files.items()}
    opened, new = set(), set(files)
    while new:
        new = {name for name in set(files) - opened
               if not any(name in entries for other, entries in counted.items() if other != name)}
        opened |= new
        for name in new:
            if not _readable(files[name]):
                counted[name] = set()
    state = "none"
    if legacy is not None:
        read = {m.group(1) for entries in counted.values() for m in map(_LEGACY.match, entries) if m}
        aged = legacy_age_days is not None and legacy_age_days >= LEGACY_DAYS
        state = "open" if _datetime(legacy) not in read else "removable" if aged else "waiting"
    return {"open": sorted(name for name in opened if _readable(files[name])),
            "unreadable": sorted(name for name in opened if not _readable(files[name])),
            "removable": [] if state == "waiting" else sorted(set(files) - opened), "legacy": state}
