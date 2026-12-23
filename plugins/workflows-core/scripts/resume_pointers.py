#!/usr/bin/env python3
"""resume_pointers.py — which resume pointers of one folder are open, and which can be deleted.

The rules are session-hygiene §1's (*Read the folder's open pointers first*). A folder holds one pointer per run,
dev-workflows/resume/<name>.md, and perhaps the legacy dev-workflows/resume.md. A pointer is readable where it holds
each of NEEDED's lines exactly once, and only a readable pointer's *Read* line supersedes anything. This module takes
file contents and gives back names: it reads no file and knows no git. after-merge.py calls it, and holds its selftest.
"""
import re

NEEDED = ("Last completed", "Next step", "Carry-forward decisions", "Read")
LEGACY_DAYS = 14  # how long the legacy file must have stood unchanged: an older release's open branch may still edit it
_LEGACY = re.compile(r"resume\.md \((.*)\)\Z")


def _line(text, name):
    """What the template line <name> of a pointer holds, or None where that line does not stand exactly once."""
    opening = "- **%s:**" % name
    found = [line[len(opening):].strip() for line in text.split("\n") if line.startswith(opening)]
    return found[0] if len(found) == 1 else None


def _lists(text):
    """The entries of a pointer's *Read* line, `none` one of them; the empty set for an unreadable pointer alone."""
    if any(_line(text, name) is None for name in NEEDED):
        return set()
    return {entry.strip().strip("`") for entry in _line(text, "Read").split(",")}


def _datetime(legacy):
    """The datetime the legacy file's *Last completed* line ends with, as it reads, or None."""
    found = re.findall(r"\(([^()]*)\)", _line(legacy, "Last completed") or "")
    return found[-1] if found else None


def classify(files, legacy, legacy_age_days):
    """{open, removable, unreadable, legacy} for a folder: <files> is {name: content} of its per-run pointers, <legacy>
    the legacy file's content or None, <legacy_age_days> the whole days it has stood unchanged, None where unknown.

    removable    the pointers another readable pointer lists, an unreadable one among them: the run that listed it had
                 read it. An entry that names no file of <files> names nothing
    open         the readable pointers no other readable pointer lists
    unreadable   the unreadable ones none lists, which stay
    legacy       none: there is no such file; open: no readable pointer lists it with the datetime it holds now;
                 removable: one does, and it is LEGACY_DAYS old; waiting: one does, and it is not

    Deleting all of removable, with the legacy file where that is removable, reopens nothing, since every closed file
    goes. Where the legacy file is waiting it stays, so nothing may go, and removable is empty: deleting the pointer
    that lists it would reopen it. The closed pointers then stand in no list."""
    lists = {name: _lists(text) for name, text in files.items()}
    closed = {name for name in files if any(name in entries for other, entries in lists.items() if other != name)}
    state = "none"
    if legacy is not None:
        read = {m.group(1) for entries in lists.values() for m in map(_LEGACY.match, entries) if m}
        aged = legacy_age_days is not None and legacy_age_days >= LEGACY_DAYS
        state = "open" if _datetime(legacy) not in read else "removable" if aged else "waiting"
    kept = sorted(set(files) - closed)
    return {"open": [name for name in kept if lists[name]], "unreadable": [name for name in kept if not lists[name]],
            "removable": [] if state == "waiting" else sorted(closed), "legacy": state}
