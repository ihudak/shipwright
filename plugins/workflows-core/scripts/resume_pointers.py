"""resume_pointers.py — which resume pointers of one folder are open, which can be deleted, and what one says.

The rules are session-hygiene §1's (*Read the folder's open pointers first*). A folder holds one pointer per run,
dev-workflows/resume/<name>.md, and perhaps the legacy dev-workflows/resume.md. A pointer is readable where it holds
each of NEEDED's lines exactly once. A run finds that out only for a pointer it opens, and it opens none that another
lists; classify says what follows. This module takes file contents and gives back names: it reads no file and knows no
git. after-merge.py calls it, and holds its selftest; waiting-versions.py asks it which items wait for a run (asks, waiting).
"""
import datetime
import re

NEEDED = ("Last completed", "Next step", "Carry-forward decisions", "Read")
LEGACY_DAYS = 14  # how long the legacy file must have stood unchanged: an older release's open branch may still edit it
_LEGACY = re.compile(r"resume\.md \((.*)\)\Z")
_COMMAND = re.compile(r"/([a-z0-9-]+:[a-z0-9-]+)[ \t`']*")
# A flag behind the key that makes another run of a command, as --triage does of /scan. Those left out here make the same.
_MODE = re.compile(r"[ \t`']*(--(?!effort\b|skip-|enforce-model\b)[a-z][a-z-]*)")
_WHOSE = re.compile(r"(?<![A-Za-z0-9_-])[A-Z][A-Z0-9_]*(?:-[0-9]+)+(?![A-Za-z0-9_-])")  # a key, whole


def _lines(text, name):
    """What each template line <name> of a pointer holds: none, one, or more where the line is repeated."""
    opening = "- **%s:**" % name
    return [line[len(opening):].strip() for line in text.split("\n") if line.startswith(opening)]


def _readable(text):
    return all(len(_lines(text, name)) == 1 for name in NEEDED)


def _entries(text):
    """The entries of every *Read* line a pointer holds, readable or not: what §1's step 1 prints for it."""
    return {entry.strip().strip("`") for line in _lines(text, "Read") for entry in line.split(",")}


def _datetime(text):
    """The datetime a pointer's one *Last completed* line ends with, as it reads, or None."""
    lines = _lines(text, "Last completed")
    found = re.findall(r"\(([^()]*)\)", lines[0]) if len(lines) == 1 else []
    return found[-1] if found else None


def _block(text, name):
    """The lines of a pointer's template line <name>: what stands beside it, and each line down to the next one."""
    lines, opening = text.replace("\r\n", "\n").split("\n"), "- **%s:**" % name
    at = next((n for n, line in enumerate(lines) if line.startswith(opening)), None)
    if at is None:
        return []
    end = next((n for n in range(at + 1, len(lines)) if lines[n].startswith(("- **", "#"))), len(lines))
    return [line.strip() for line in [lines[at][len(opening):]] + lines[at + 1:end] if line.strip()]


def _instant(stamp):
    """An ISO datetime as UTC, YYYY-MM-DDTHH:MM:SSZ, one without an offset read as UTC; None where it is none."""
    try:
        when = datetime.datetime.fromisoformat((stamp or "").strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    when = when if when.tzinfo else when.replace(tzinfo=datetime.timezone.utc)
    return when.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _notes(text):
    """The items of a pointer's Carry-forward decisions, one string each: its bullets, and the words above them where those
    are an item too, or, without a bullet, its lines."""
    lines, bullet = [line for line in _block(text, "Carry-forward decisions") if line.strip(" .`*").lower() != "none"], \
        re.compile(r"(?:[-*+]|[0-9]+[.)])\s")
    if not any(map(bullet.match, lines)):
        return lines
    out = []
    for line in lines:
        if bullet.match(line) or not out:
            out.append(line)
        else:
            out[-1] += " " + line
    return out[1:] if not bullet.match(lines[0]) and lines[0].endswith(":") else out


def _asked(text, commands):
    """[(each of <commands>, a set of full names, that <text> names, the key after it or None, the _MODE after that or
    None)]."""
    out = []
    for m in _COMMAND.finditer(text):
        key = _WHOSE.match(text, m.end())
        mode = _MODE.match(text, key.end()) if key else None
        if "/" + m.group(1) in commands:
            out.append(("/" + m.group(1), key and key.group(0), mode and mode.group(1)))
    return out


_ANY = re.compile(r"(?<![\w/.-])/(?:[a-z0-9-]+:)?([a-z][a-z0-9-]*)(?![\w-])[ \t`']*")


def asks(item, name, key, family, own=False):
    """Whether an item waits for a run of the command <name> on <key>: it names that command, qualified or bare, with the key
    behind it, or with none where it names the key elsewhere or <own> says that it is of that key's own; or it names the key and
    no command of <family>, the bare names of them all."""
    named = [(m.group(1), _WHOSE.match(item, m.end())) for m in _ANY.finditer(item) if m.group(1) in family]
    here = key in _WHOSE.findall(item)
    if not named:
        return here
    return any(command == name and (whose.group(0) == key if whose else here or own) for command, whose in named)


def waiting(text):
    """Every item of a pointer that can wait for a run: its Next step, and each it carries forward; and the last key its title names."""
    title = re.match(r"# Resume \u2014 (.+)", text)
    keys = _WHOSE.findall(title.group(1).partition("(")[0]) if title else []
    ahead = " ".join(_block(text, "Next step"))
    return [x for x in [ahead, *_notes(text)] if x], keys[-1] if keys else None


def about(text, commands):
    """What a report says of the pointer <text>: {title, key: the last its title names, role: the lane it ends on, at: its Last completed instant,
    None where that cannot be read, day: that line's date as it reads, or "", next: its Next step line, commands: [each
    of <commands>, a set of full names, that this line names, the key after it or None], opens: whether the line opens
    with one of them, mode: that one's flag where it makes another run of it (_MODE), or None, last: the command that wrote
    it, by its Last completed line, without its plugin, or None, items: how many items it carries, carried: [each command on
    a key that these name, the key, its mode, whether the item says since when it waits, as one that asks for a run does]}."""
    title = re.match(r"# Resume \u2014 (.+)", text)
    title = title.group(1).strip() if title else ""
    named, ahead = _WHOSE.findall(title.partition("(")[0]), " ".join(_block(text, "Next step"))
    stamp = _datetime(text) or ""
    notes, asked = _notes(text), _asked(ahead, commands)
    first = re.match(r"[ `]*(/[a-z0-9-]+:[a-z0-9-]+)", ahead)
    last = re.match(r"[ `]*/(?:[a-z0-9-]+:)?([a-z0-9-]+)", " ".join(_block(text, "Last completed")))
    return {"title": title or "no title", "key": named[-1] if named else None, "at": _instant(stamp),
            "role": title.rpartition("(")[2].rstrip(")") if title.endswith(")") else None,
            "day": stamp[:10] if re.match(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", stamp) else "", "next": ahead,
            "commands": [(name, key) for name, key, _ in asked],
            "opens": bool(first) and first.group(1) in commands, "last": last and last.group(1),
            "mode": asked[0][2] if first and first.group(1) in commands else None, "items": len(notes),
            "carried": [(name, key, mode, "(waiting since" in note) for note in notes
                        for name, key, mode in _asked(note, commands) if key]}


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
