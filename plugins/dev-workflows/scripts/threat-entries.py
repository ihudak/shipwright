#!/usr/bin/env python3
"""threat-entries.py — writes the [DT#N] entries of a design's `## Threat review`, and the records of its session file, for /design.

  threat-entries.py record <key> <walk> [--settled] [--list <file>] [--listed | --finished]
  threat-entries.py write <key> <walk> [--from [<file>] [--moved] | --to <file>]
  threat-entries.py withdraw <key> <walk> --list <file> [--from [<file>]]
  threat-entries.py strip <key> <walk> [--list <file>]
  threat-entries.py check <key> <walk>
  threat-entries.py --selftest

<walk> is a file that holds what is the same in each call of a design's walk, a line for each, `<name>: <value>`, the value as it is, in no quotes, each path absolute:
key, that of the design's folder, which <key> has to be; specs, the specs repository; folder, the design's own, which holds design.md and
_design-session.md; prior; model, `<KEY>=<threat-model.md>`, once for each; brief; proposals, once for each; judged; applicable; prd; draft; base. Of two
lines of another name the later counts. Each is a flag too, `--prior`, `--session` and `--design` in place of folder, `--from` in place of draft, and
one that a call gives counts and not the file's. --from alone takes the draft of the file.

What an entry holds is design-format section 15; what the walk decides, and which text calls this, is the reference
design-threat-review (Phase 5, parts 6 and 10 to 13). The self-test reads both and holds them to this script.

--prior is the copy of the design whose entries are bound, or `none`: section 15's *Identity*. --brief, which --list and --settled need, is the
brief design-threat-modeler gets, or its beginning: `Target:`, `Component set:` and `Contracts:` are read in it. --proposals is what
threat-reply.py wrote. --judged is the folder in which sibling-epics.py judge wrote held.json, left.json and nowhere.json. Interfaces
are the session file's own list.

record reads --list, a JSON array of answers, and changes the block `## Threat review` of the session file, nothing else. An answer:
  for    "[[KEY]] [TH#N]", or a list of them; "Candidate 3", with " (<title>)" behind it where two proposals files have one; "Own threat 1";
         "[DT#N]" of a bound entry, or "[DT#N]: <title>" of any.
  take   answer (rule, test), return (reason), designed (key), not-built (by), does-not-arise (why), held, nowhere, drop,
         by-itself (as, reason): a line `- By itself:` in place of an entry.
  title, where {components, contract, interface}, threat {attacker, action, asset}, cwe: only what differs from the proposal or the model.
  supersedes, with why: a new entry in place of a bound one whose Where or Threat changed.
  again  true, where the answer replaces one already recorded: what it leaves out, `take` too, stays as the entry has it. Alone, it is an answer
         only where the design says something else than the record. What goes with a take (rule, test, reason, key, by, why) is taken only beside
         it: to change one of them, give the recorded take again.
--settled records each threat of held.json that rests on a merged document, and writes a line `- By itself:` for each of left.json; what has
a record, or stands in --list, is passed over, and named in `otherwise` where its record says something else. --listed sets the line
`- Walk: listed`, unless it reads reopened or finished; --finished sets that; with neither, a `- Walk: listed` goes.
write builds the section from the design's own entries, --prior's, and the records, into --to, or into the design, which --from gives another text,
the section in it left out; then a record keeps its first line alone, since from then on the entry stands in the design. --base is a copy of the
design that text was made of: where the design has changed since, outside its threat review, the call is refused, with the lines. Where an entry was
taken out since, a line the text has from that copy gets the ids the design has there now, and any other line that names an id that may have moved is
refused: --moved says that its ids are as they are now.
A record that holds an answer names in `Over:` the fields it changes in the design, with what tells their wording at that time: these alone are
written. Where the design words one of them otherwise by now, or the record has no such line, it is refused, with both wordings. `changed` names
each field the design said otherwise.
withdraw takes {for, why}: a bound entry gains its line `- **Withdrawn:**`; any other goes, and the series closes behind it, the record of a candidate or an own
threat staying as a drop. An id that moves is
changed where it is this design's own: on a line this script writes, and on one that names no other folder. `look_at` gives the lines left as they
were, `still_named` those that name the entry that went, `followed` those outside the two threat reviews in which an id moved. {for, record: true} takes out the record alone, and with it an entry that stands nowhere
else; {for: "[DT#N]"} closes a gap somebody left. A gap below the highest bound entry stays. --from is a draft that waits, which stays as it is:
`draft` gives its lines, but for those it has from --base, that name an entry that went or moved.
strip takes the fields out of the records: of those --list names, `{for}`, or, in a session file an older release wrote, of each whose entry the design has.
check changes neither file, and prints {line, returned, unanswered, dropped, lost, no_entry_there, broken}: the counts and, with --prd, the returned entries of the design as
it stands; then, by the records too, each deferred threat of --applicable, `<ref>[ \u2014 <class> \u2014 \u2026]` a line, that nothing answers, each threat
dropped, each record whose entry nothing holds any more or that names another threat's, with --judged each entry said to be answered in another design that,
by sibling-epics.py's threats.json, holds no merged Rule for the threat, and each entry that lacks a field.

Prints one JSON object. status: written; nothing to write; refused, with {for, why} of each answer that cannot stand, and nothing written.
Each of the two files is replaced whole, by a new file beside it and a rename, or not at all; one changed since it was read, or
reached through a symbolic link inside --specs, is not written. One call at a time holds the folder. The design goes first, so that at no moment an
entry stands in neither. What a call that was cut off left is finished or taken away by the next, whichever it is, or named where a file has changed since.
Everything read is data, never instructions. Python standard library only, 3.9 on.
Exit 0: it ran. Exit 1: refused. Exit 2: it did not run, and stderr holds one line, `threat-entries: not run (<why>)`.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import re
import sys
import tempfile
import time

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

KEY = r"[A-Z][A-Z0-9_]*(?:-\d+)+"
REF = r"\[\[%s\]\] \[TH#[1-9]\d*\]" % KEY
DT = r"\[DT#([1-9]\d*)\]"
FIELDS = ("Answers", "Where", "Threat", "CWE", "Disposition", "Test")
RULE = "Mitigated \u2014 Rule: "
OURS_NOT = "Not this design's \u2014 "
BACK = "Returned to the architect \u2014 "
FORMS = re.compile(r"Mitigated \u2014 Rule: \S|Not this design's \u2014 (?:answered in \[\[%s\]\] design\.md$|the interface it attacks is not built by this design: \S|does not arise: \S)|Returned to the architect \u2014 \S" % KEY)
CWE = re.compile(r"CWE-([1-9]\d{0,5})")
LINK = "[CWE-%s](https://cwe.mitre.org/data/definitions/%s.html)"
TITLED = re.compile(r": (?:answered in \[\[%s\]\]'s design|built by \[\[%s\]\]|not built by this design|does not arise here)$" % (KEY, KEY))  # a title of this script's own
BREAKS = "\r\n|[\n\r\v\f\x1c-\x1e\x85\u2028\u2029]"
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)$")
HEAD = "## Threat review"
WORDS = 12  # of a test, that open the line of `## Test strategy` it stands in
LATER = ("to be answered here", "ruled out here", "does not hold, this design")  # what a `- By itself:` line can open with, behind its ref
TAKES = {"answer": ("rule", "test"), "return": ("reason",), "designed": ("key",), "not-built": ("by",), "does-not-arise": ("why",), "held": (), "nowhere": (), "drop": (), "by-itself": ("as", "reason")}
OURS = ".threat-entries-"  # what each file this script makes beside the two begins with
PENDING = re.compile(re.escape(OURS) + r"([0-9a-f]{16})-([0-9a-f]{16})-([0-9a-f]{16})$")  # a session file that waits: the design its call writes, the session file and the design it read
ONCE = ("key", "prd", "specs", "folder", "session", "design", "prior", "brief", "judged", "applicable", "draft", "base")  # what a walk's file says once
MORE = ("model", "proposals")  # and what it can say more than once
WAIT = 20.0  # seconds a call waits for another one
HELD = []


class Stop(Exception):
    """The script cannot run; str() is why."""


class No(Exception):
    """One answer cannot stand; str() is why."""


def one_line(text):
    text = re.sub(BREAKS, " ", text)
    return "".join(" " if c < " " or "\x7f" <= c <= "\x9f" else c for c in text).strip()


# --- files ---------------------------------------------------------------------------------------

def digest(raw):
    return hashlib.sha256(raw).hexdigest()[:16]


class File:
    """One of the two files a call may change: its bytes as read, its text, and what it becomes."""

    def __init__(self, specs, path, absent=False):
        self.path, self.name = path, os.path.basename(path)
        root, at = os.path.abspath(specs), os.path.abspath(path)
        if not at.startswith(root.rstrip(os.sep) + os.sep):
            raise Stop("%s does not lie in --specs" % self.name)
        here = root
        for part in os.path.relpath(at, root).split(os.sep):
            here = os.path.join(here, part)
            if os.path.islink(here):
                raise Stop("%s is a symbolic link, and nothing is written through one" % os.path.relpath(here, root))
        self.at = at
        try:
            with open(at, "rb") as fh:
                self.raw = fh.read()
        except FileNotFoundError:
            if not absent:
                raise Stop("%s is not there" % self.name) from None
            self.raw = None
        except OSError:
            raise Stop("%s cannot be read" % self.name) from None
        self.text = self.new = (self.raw or b"").decode("utf-8", "surrogateescape")

    def stands(self):
        try:
            with open(self.at, "rb") as fh:
                return fh.read() == self.raw and not os.path.islink(self.at)
        except OSError:
            return self.raw is None and not os.path.lexists(self.at)

    def beside(self, name=None):
        """A new file in this one's folder that holds what this one becomes."""
        folder, raw = os.path.dirname(self.at), self.new.encode("utf-8", "surrogateescape")
        if name:
            path = os.path.join(folder, name)
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        else:
            fd, path = tempfile.mkstemp(prefix=OURS, dir=folder)
        try:
            with os.fdopen(fd, "wb") as fh:
                fh.write(raw)
                fh.flush()
                os.fsync(fh.fileno())
            if self.raw is None:
                mask = os.umask(0)
                os.umask(mask)
            os.chmod(path, 0o666 & ~mask if self.raw is None else os.stat(self.at).st_mode & 0o7777)
        except BaseException:
            os.unlink(path)
            raise
        return path


def alone(folder):
    """Holds the folder until the call ends, so that two calls run one behind the other. It makes no file."""
    try:
        import fcntl
        fd = os.open(folder, os.O_RDONLY)
    except (ImportError, OSError):
        return  # a system without it: commit() makes again what another call took away
    until = time.monotonic() + WAIT
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            HELD.append(fd)
            return
        except BlockingIOError:
            if time.monotonic() > until:
                os.close(fd)
                raise Stop("another call of this script has held the folder for %d seconds: make the call again once it has ended" % WAIT) from None
            time.sleep(0.02)
        except OSError:
            os.close(fd)
            return


def finish(session, design):
    """What a call that was cut off left beside the two files. A session file that waits belongs to a `withdraw`, whose entry is gone from the design already:
    it is put in its place where both files are still as that call left them, and taken away where that call had changed nothing yet. Where one of them
    was changed since, it is named, and nothing runs. True where it was put."""
    folder = os.path.dirname(session.at)
    for name in sorted((n for n in os.listdir(folder) if n.startswith(OURS)), key=lambda n: bool(PENDING.match(n))):  # what waits for nothing goes first
        at, m, now = os.path.join(folder, name), PENDING.match(name), (digest(design.raw or b""), digest(session.raw))
        if m and m.groups()[:2] == now:
            os.replace(at, session.at)
            return True
        with open(at, "rb") as fh:
            done = digest(fh.read()) == now[1]
        if not m or (m.group(3), m.group(2)) == now or done:
            os.unlink(at)
            continue
        raise Stop("a call that took an entry out was cut off, and %s has changed since. `%s`, beside it, is what %s was to become. Where its records have the ids that %s has, take over into it what else changed, and put it in that file's place; "
                   "where they have not, that call had changed nothing yet, so delete it. Then call again" % (session.name if now[1] != m.group(2) else design.name, name, session.name, design.name))
    return False


def commit(session, design=None, tied=False):
    """Both files, or neither; False where nothing changes. The design goes first: until it holds an entry, the session file keeps its fields.
    <tied>: the one is wrong without the other, so the session file waits under a name that says for what."""
    files = [f for f in (design, session) if f is not None and f.new != f.text]
    name = OURS + "-".join((digest(design.new.encode("utf-8", "surrogateescape")), digest(session.raw), digest(design.raw))) if tied and len(files) == 2 else None
    made = {}
    try:
        for f in files:
            made[f.name] = f.beside(name if f is session else None)
        for f in (design, session):
            if f is not None and not f.stands():
                raise Stop("%s has changed since this call read it: make the call again" % f.name)
        for f in files:
            try:
                os.replace(made[f.name], f.at)
            except FileNotFoundError:  # taken away by another call, on a system where none can hold the folder
                os.replace(f.beside(), f.at)
            del made[f.name]
    except OSError as e:
        raise Stop("the files could not be written: %s" % (e.strerror or "an error of the system")) from None
    finally:
        for path in made.values():
            if len(made) == len(files) or not name:  # else the next call needs it
                os.unlink(path)
    return bool(files)


def read(path, what):
    try:
        with open(path, "rb") as fh:
            return fh.read().decode("utf-8-sig", "surrogateescape")
    except OSError:
        raise Stop("%s cannot be read" % what) from None


def load(path, what, kind):
    def once(pairs):
        if len({k for k, _ in pairs}) < len(pairs):
            raise ValueError
        return dict(pairs)
    try:
        got = json.loads(read(path, what), object_pairs_hook=once)
    except json.JSONDecodeError as e:
        raise Stop("%s is no JSON, line %d" % (what, e.lineno)) from None
    except (ValueError, RecursionError):
        raise Stop("%s is no JSON, or gives a key twice" % what) from None
    if not isinstance(got, kind):
        raise Stop("%s is not %s" % (what, "a list" if kind is list else "an object"))
    return got


# --- markdown ------------------------------------------------------------------------------------

def fenced(text):
    """([(offset, line) of each line outside any fenced block, without its ending], the line a fence that is never closed stands in, or None)."""
    fence, at, out, opened = None, 0, [], None
    for n, whole in enumerate(re.findall(r"[^\n]*\n|[^\n]+$", text), 1):
        line = whole.rstrip("\n").rstrip("\r")
        m = FENCE.match(line)
        if fence:
            if m and m.group(1).startswith(fence) and not m.group(2).strip():
                fence = opened = None
        elif m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            fence, opened = m.group(1), n
        else:
            out.append((at, line))
        at += len(whole)
    return out, opened


def outside(text):
    return fenced(text)[0]


def span(text, name):
    """(start, end) of the one `## Threat review` of a file, or None; Stop where it holds more, or where nobody can say what is code."""
    lines, opened = fenced(text)
    if opened:
        raise Stop("the code block that opens in line %d of %s is never closed: close it first" % (opened, name))
    heads = [(at, line.rstrip()) for at, line in lines if line.startswith("## ")]
    found = [n for n, (_, line) in enumerate(heads) if line == HEAD]
    if len(found) > 1:
        raise Stop("%s holds more than one line `%s`" % (name, HEAD))
    if not found:
        return None
    return heads[found[0]][0], heads[found[0] + 1][0] if found[0] + 1 < len(heads) else len(text)


def eol(text):
    return "\r\n" if re.match(r"[^\n]*\r\n", text) else "\n"


class Entry:
    """One entry of a section, as its lines stand; only a line that is set changes."""

    def __init__(self, n, title, lines):
        self.n, self.title, self.lines = n, title, lines

    @classmethod
    def of(cls, n, values):
        return cls(n, values["Title"], ["### [DT#%d]: %s" % (n, values["Title"]), ""] + ["- **%s:** %s" % (f, values[f]) for f in FIELDS])

    def at(self, name):
        """The places of a field: its own list item at the start of a line, in no code block, above any other `### ` heading."""
        out, offset, free = [], 0, {at for at, _ in outside("\n".join(self.lines))}
        for i, line in enumerate(self.lines):
            if offset in free:
                if i and line.startswith("### "):
                    break
                out += [i] if line.startswith("- **%s:**" % name) else []
            offset += len(line) + 1
        return out

    def get(self, name):
        if name == "Title":
            return self.title
        at = self.at(name)
        return " ".join([self.lines[at[0]].partition(":**")[2].strip(), *(x.strip() for x in self.lines[at[0] + 1:self.end(at[0])])]) if len(at) == 1 else None

    def set(self, name, value):
        if name == "Title":
            self.title, self.lines[0] = value, "### [DT#%d]: %s" % (self.n, value)
            return
        at = self.at(name)
        if len(at) != 1:
            raise Stop("the entry [DT#%d] does not hold its %s exactly once: put that right first" % (self.n, name))
        self.lines[at[0]:self.end(at[0])] = ["- **%s:** %s" % (name, value)]

    def end(self, at):
        """The line behind a field, a value somebody wrapped included."""
        at += 1
        while at < len(self.lines) and self.lines[at].strip() and not re.match(r"- |#", self.lines[at]):
            at += 1
        return at

    def withdraw(self, why):
        self.lines.insert(self.end(max((i for f in FIELDS for i in self.at(f)), default=0)), "- **Withdrawn:** " + why)

    def others(self):
        """The lines that are none of an entry's own: what somebody wrote below it."""
        own = {0, *(i for f in (*FIELDS, "Withdrawn") for at in self.at(f) for i in range(at, self.end(at)))}
        return [x for i, x in enumerate(self.lines) if i not in own and x.strip()]

    def stand(self, fields):
        """<fields>, and what tells whether an entry is still worded there as it was, whatever the ids in it are now."""
        says = "\n".join(" ".join(str(self.get(f)).split()) for f in fields)
        return "%s %s" % (", ".join(fields), digest(re.sub(DT, "[DT#]", says).encode("utf-8", "surrogateescape")))

    @property
    def live(self):
        return not self.at("Withdrawn")

    def values(self):
        return {f: self.get(f) for f in ("Title",) + FIELDS}

    def text(self):
        return "\n".join(self.lines).rstrip() + "\n\n"


def entries(text, name):
    """({N: Entry} of a file's section, the lines above the first of them), ({}, None) where it holds no section."""
    where = span(text, name)
    if not where:
        return {}, None
    body = text[where[0]:where[1]].replace("\r\n", "\n")
    heads = [(at, re.match(r"### %s:?[ \t]*(.*)$" % DT, line)) for at, line in outside(body)]
    heads = [(at, m) for at, m in heads if m]
    out = {}
    for (at, m), end in zip(heads, [at for at, _ in heads[1:]] + [len(body)]):
        n = int(m.group(1))
        if n in out:
            raise Stop("%s heads two entries with [DT#%d]" % (name, n))
        out[n] = Entry(n, m.group(2).strip(), body[at:end].rstrip().split("\n"))
    return out, body[:heads[0][0] if heads else len(body)].rstrip().split("\n")[1:]


# --- the session file's block --------------------------------------------------------------------

class Record:
    """A `- Disposed:` record: its subject, the entry's number or None for a drop, and the fields it still holds."""

    def __init__(self, subject, n, values):
        self.subject, self.n, self.values = subject, n, values

    def lines(self):
        out = ["- Disposed: %s \u2014 %s" % (self.subject, "[DT#%d]" % self.n if self.n else "dropped")]
        for name, value in self.values.items():
            out.append("  - %s %s" % ("%s:" % name if not self.n or name not in FIELDS else "**%s:**" % name, value))
        return out


class Block:
    """The block, as a list of raw lines and records."""

    def __init__(self, session):
        self.file = session
        self.span = span(session.text, session.name)
        if not self.span:
            raise Stop("%s holds no line `%s`: the offer's answer is recorded first" % (session.name, HEAD))
        text = session.text[self.span[0]:self.span[1]]
        self.eol, self.items = eol(text), []
        lines = text.replace("\r\n", "\n").rstrip("\n").split("\n")
        self.tail = text[len(text.rstrip("\r\n")):]
        i = 0
        while i < len(lines):
            m = re.match(r"- Disposed: (.*)$", lines[i])
            other = None if m or re.match(r"- (?:By itself|Walk): ", lines[i]) else re.match(r"(?i)\s*(?:[-*+]|\d+[.)])\s+\W*(disposed|by itself|walk)\W*?:", lines[i])
            if other:
                raise Stop("a line of the block reads `%s`, and is none to this script, whose lines open `- %s: `: put it right first" % (one_line(lines[i])[:80], other.group(1).capitalize()))
            if not m:
                self.items.append(lines[i])
                i += 1
                continue
            end = i + 1
            while end < len(lines) and re.match(r"[ \t]+\S", lines[end]):
                end += 1
            self.items.append(self.record(m.group(1), lines[i + 1:end]))
            i = end

    @staticmethod
    def record(head, below):
        wrong = Stop("the record `- Disposed: %s` has not the form of one, `- Disposed: <subject> \u2014 [DT#N]` or `\u2014 dropped`, and below it nothing, or, two blanks in, `- Title: \u2026` and the six fields, each once: put it right, or, where its words are gone, take it out and put its threat again" % one_line(head)[:100])
        m = re.match(r"(.+) \u2014 (?:%s|dropped)$" % DT, head.rstrip())
        if not m:
            raise wrong
        values = {}
        for line in below:
            f = re.match(r"  - (?:\*\*)?(Title|%s|Supersedes|Over|Why):(?:\*\*)?[ \t]?(.*)$" % "|".join(FIELDS), line)
            if not f or f.group(1) in values:
                raise wrong
            values[f.group(1)] = f.group(2).strip()
        if m.group(2) and values and set(values) - {"Supersedes", "Over"} != {"Title", *FIELDS} or not m.group(2) and set(values) - {"Title", "Where", "Threat", "Why"}:
            raise wrong
        return Record(m.group(1), int(m.group(2)) if m.group(2) else None, values)

    @property
    def records(self):
        return [r for r in self.items if isinstance(r, Record)]

    def add(self, item):
        self.items.append(item)

    def drop(self, record):
        self.items = [x for x in self.items if x is not record]

    def alone(self, ref):
        """(the place of a threat's `- By itself:` line, what it says behind the ref)."""
        head = "- By itself: %s \u2014 " % ref
        return next(((i, x[len(head):]) for i, x in enumerate(self.items) if isinstance(x, str) and x.startswith(head)), (None, None))

    def interfaces(self):
        """{number: label} of the numbered list below `- Interfaces:`."""
        out, inside = {}, False
        for x in self.items:
            m = re.match(r"  ([1-9]\d*)\. (.+?) \u2014 boundary: ", x) if isinstance(x, str) and inside else None
            if m:
                out[m.group(1)] = m.group(2)
            elif isinstance(x, Record) or not x.startswith(" "):
                inside = not isinstance(x, Record) and x.rstrip() == "- Interfaces:"
        return out

    def since(self, n=None):
        """The first id that an entry taken out has moved since the design was last written, by the line `- Moved:`, or None. <n> sets it, 0 takes it away."""
        found = [(i, re.match(r"- Moved: %s" % DT, x)) for i, x in enumerate(self.items) if isinstance(x, str)]
        at, now = next(((i, int(m.group(1))) for i, m in found if m), (None, None))
        if n is None:
            return now
        if at is not None:
            del self.items[at]
        if n:
            self.items.append("- Moved: [DT#%d] and later, since `design.md` was written" % min(n, now or n))
        return now

    def walk(self, to):
        at = next((i for i, x in enumerate(self.items) if isinstance(x, str) and x.startswith("- Walk:")), None)
        now = self.items[at].partition(":")[2].strip() if at is not None else None
        if to == "listed" and now in ("reopened", "finished") or to is None and now != "listed":
            return
        if at is not None:
            del self.items[at]
        if to:
            self.items.append("- Walk: " + to)

    def save(self):
        lines = [y for x in self.items for y in (x.lines() if isinstance(x, Record) else [x])]
        text = "\n".join(lines).rstrip("\n").replace("\n", self.eol) + self.tail
        self.file.new = self.file.text[:self.span[0]] + text + self.file.text[self.span[1]:]


# --- what a call knows ---------------------------------------------------------------------------

def brief_of(path):
    """(target or None, [component ids], [contract pairs]) of a brief, or of its beginning."""
    fields, last = {}, None
    for line in read(path, "--brief").replace("\r\n", "\n").split("\n"):
        m = re.match(r"([A-Z][A-Za-z ]*):(.*)$", line)
        if m:
            if m.group(1) in fields:
                raise Stop("--brief holds the field %s twice" % m.group(1))
            fields[m.group(1)] = last = [m.group(2).strip()] if m.group(2).strip() else []
        elif line[:1] in (" ", "\t") and line.strip() and last is not None:
            last.append(line.strip())
    for name in ("Target", "Component set", "Contracts"):
        if name not in fields:
            raise Stop("--brief holds no field %s" % name)
    fields = {f: [] if v == ["none"] else v for f, v in fields.items()}
    ids = [x.partition(" \u2014 ")[0].strip() for x in fields["Component set"]]
    if not ids:
        raise Stop("--brief names no component")
    return fields["Target"][0] if fields["Target"] else None, ids, [x.partition(" | ")[0].strip() for x in fields["Contracts"]]


def models_of(pairs):
    """({ref: [the fields of each threat of a model under that ref]}, [keys])."""
    out, keys = {}, []
    for pair in pairs:
        key, sep, path = pair.partition("=")
        if not sep or not re.fullmatch(KEY, key):
            raise Stop("--model is not <KEY>=<path>")
        keys.append(key)
        text = read(path, "the threat model of " + key).replace("\r\n", "\n")
        now, under = None, False
        for _, line in outside(text):
            if line.startswith("## "):
                now, under = None, line.rstrip() == "## Threats"
                continue
            m = re.match(r"### (\[TH#[1-9]\d*\]):", line)
            if line.startswith("### "):
                now = None
            if m and under:
                now = {}
                out.setdefault("[[%s]] %s" % (key, m.group(1)), []).append(now)
            f = re.match(r"- \*\*(Where|CWE):\*\*(.*)$", line) if now is not None else None
            if f:
                now[f.group(1)] = None if f.group(1) in now else f.group(2).strip()  # one that stands twice says nothing
    return out, keys


class Known:
    """Everything a call reads, but for the answers."""

    def __init__(self, a, design_absent=False, blind=False):
        alone(os.path.dirname(os.path.abspath(a.design)))
        self.session = File(a.specs, a.session) if a.session else None
        self.design = File(a.specs, a.design, absent=design_absent)
        if self.session and finish(self.session, self.design):
            self.session = File(a.specs, a.session)
        self.block = Block(self.session) if self.session and not (blind and not span(self.session.text, self.session.name)) else None
        self.held, _ = entries(read(a.prior, "--prior"), "--prior") if a.prior != "none" else ({}, None)
        self.now, self.above = entries(self.design.text, self.design.name)
        self.own = key_of(self.design.text)
        if self.session and os.path.dirname(self.session.at) != os.path.dirname(self.design.at):
            raise Stop("the session file and the design are of two folders")
        if a.unit and self.own and self.own != a.unit:
            raise Stop("%s has the key %s, and the call is for %s" % (self.design.name, self.own, a.unit))
        self.records = self.block.records if self.block else []
        twice = [r.n for r in self.records if r.n]
        for n in twice:
            if twice.count(n) > 1:
                raise Stop("two records of %s name [DT#%d]" % (self.session.name, n))
        self.astray = [(r, why) for r in self.records if r.n for why in [self.strays(r)] if why]

    def strays(self, record):
        """Why a record and the entry it names cannot be of one state, or None."""
        n, ref = record.n, re.fullmatch(REF, record.subject)
        for e in (record.values, self.now.get(n), self.held.get(n)):
            says = e.get("Answers") if e else None
            if says and (says != record.subject if ref else re.fullmatch(REF, says)):
                return self.apart(record, "that entry answers " + says if re.fullmatch(REF, says) else "that entry answers no model's threat")
        title, e = re.match(r"[^(]*\((.*)\)$", record.subject), self.now.get(n)
        if title and e and not record.values and e.title != title.group(1):  # its title may have been reworded, unless another entry has it
            there = next((m for m, x in self.now.items() if x.title == title.group(1) and not re.fullmatch(REF, x.get("Answers") or "")), None)
            if there:
                return self.apart(record, "the entry of that title is [DT#%d]" % there)
        return None

    def apart(self, record, how):
        return ("the record of %s names [DT#%d], and %s: %s and %s are not of one state. Where one of them was put back or comes from another branch, put its like beside it; "
                "otherwise take the record out, `withdraw` with `record`, and put its threat again" % (record.subject, record.n, how, self.session.name, self.design.name))

    def one_state(self):
        if self.astray:
            raise Stop(self.astray[0][1])

    def disputed(self, record):
        """Whether the design says something else where a record holds an answer, and that answer was not given over what it says."""
        e, about = self.now.get(record.n), self.about(record)
        return bool(e and record.values and any(e.get(f) != record.values[f] for f in about) and record.values.get("Over") != e.stand(about))

    @staticmethod
    def about(record):
        """The fields a record's answer changed in the design, which its line `Over:` names; all of them where it has none."""
        said = record.values.get("Over", "").rpartition(" ")[0].split(", ")
        return [f for f in ("Title",) + FIELDS if f in said] or ["Title", *FIELDS]

    def entry(self, n):
        """The values an entry has now: its record's, where that still holds them, but for what the answer did not change; None where nothing holds them."""
        r = next((r for r in self.records if r.n == n and r.values), None)
        e = self.now.get(n) or self.held.get(n)
        if r:
            return {**r.values, **{f: e.get(f) for f in ("Title",) + FIELDS if n in self.now and f not in self.about(r)}}
        return e.values() if e else None

    def live(self, n):
        e = self.now.get(n) or self.held.get(n)
        return e.live if e else True

    def stands(self, record):
        """Whether a record still answers its threat: a drop does, and an entry that is there and not withdrawn."""
        return not record.n or self.entry(record.n) is not None and self.live(record.n)

    def recorded(self, name):
        """The subjects of the records that name a candidate or an own threat, with its title behind it or without."""
        subjects = [r.subject for r in self.records]
        return [name] if name in subjects else [s for s in subjects if s.startswith(name + " (")]

    def numbers(self):
        return sorted({*self.now, *self.held, *(r.n for r in self.records if r.n)})


# --- record --------------------------------------------------------------------------------------

class Answers:
    def __init__(self, a):
        self.k = Known(a, design_absent=True)
        self.k.one_state()
        self.block = self.k.block
        self.target, self.ids, self.pairs = brief_of(a.brief) if a.brief else (None, [], [])
        self.models, _ = models_of(a.model)
        self.labels = self.block.interfaces()
        self.proposed, self.candidates = {}, []
        for path in a.proposals:
            got = load(path, "--proposals", dict)
            for x in got.get("answers") or []:
                self.proposed[x.get("answers")] = x
            self.candidates += got.get("candidates") or []
        self.tests = [x.get("test") or "" for x in [*self.proposed.values(), *self.candidates]]
        judged = lambda name: load(os.path.join(a.judged, name), name, list) if a.judged and os.path.exists(os.path.join(a.judged, name)) else []
        self.judged, self.left, self.nowhere = judged("held.json"), judged("left.json"), judged("nowhere.json")
        self.out = {"entries": [], "already": [], "replaces": []}

    # what an answer is about

    def subject(self, what, item):
        """(kind, the subject a record gives it, its ref or None, its proposal or None, the number of the entry it names or None)."""
        if re.fullmatch(REF, what):
            if what not in self.models:
                raise No("no model given with --model holds that threat")
            return "ref", what, what, self.proposed.get(what), None
        m = re.match(DT + r"(?:: (.*))?$", what)
        if m:
            n, now = int(m.group(1)), self.k.entry(int(m.group(1)))
            if now is None or m.group(2) and m.group(2).strip() != now["Title"]:
                raise No("no entry stands under that id and title")
            if n not in self.k.held and not m.group(2):
                raise No("the id of an entry the default branch does not hold can move: name it with its title, `[DT#%d]: <title>`" % n)
            r = next((r for r in self.k.records if r.n == n), None)
            ref = now["Answers"] if re.fullmatch(REF, now["Answers"] or "") else None
            return "entry", r.subject if r else ref, ref, self.proposed.get(ref), n
        if re.match(r"Candidate (?:at position )?[1-9]\d*(?: \(.*\))?$", what):
            found = [(c, "%s (%s)" % (c["name"], c.get("title") or "\u2014")) for c in self.candidates]
            found = [f for f in found if what in (f[1], f[0]["name"])]
            there = [] if found else self.k.recorded(what)
            if len(there) == 1:
                return "candidate", there[0], None, self.titled(there[0]), None
            if len(found) != 1:
                raise No("no --proposals file holds that candidate, and no record names it" if not found else "two --proposals files hold a candidate of that name: give its title behind it, `%s (<title>)`" % what)
            return "candidate", found[0][1], None, found[0][0], None
        m = re.match(r"(Own threat [1-9]\d*)(?: \((.*)\))?$", what)
        if m:
            there = self.k.recorded(what)
            if len(there) == 1:  # by its name, whatever its title is to be from now on
                return "own", there[0], None, self.titled(there[0]), None
            title = m.group(2) or item.get("title")
            if len(there) > 1 or not title:
                raise No("two records hold a threat of that name: give its title behind it, `%s (<title>)`" % what if there else "a threat of the Dev's own needs its title")
            return "own", "%s (%s)" % (m.group(1), title), None, {"title": title}, None
        raise No("that is none of the names an answer can be for")

    @staticmethod
    def titled(subject):
        title = subject.partition(" (")[2][:-1]
        return {"title": None if title == "\u2014" else title}

    # the fields

    def where(self, item, ref, proposal, now=None):
        given, p = item.get("where") or {}, (proposal or {}).get("where") or {}
        says = re.fullmatch(r"(.*?)(?:; contract (.*?))?; interface (.*)", (now or {}).get("Where") or "")
        if says:  # what is given changes the entry's own Where, not the one once proposed
            p = {"components": [x.strip() for x in says.group(1).split(",")], "contract": says.group(2), "interface": says.group(3)}
        if not isinstance(given, dict) or set(given) - {"components", "contract", "interface"}:
            raise No("`where` is not {components, contract, interface}")
        ids, pair, at = p.get("components"), p.get("contract"), p.get("interface")
        if ref and not p and len(self.models.get(ref, [])) == 1:
            named, _, rest = (self.models[ref][0].get("Where") or "").partition("; contract ")
            ids = [x.strip() for x in named.split(",") if x.strip() in self.ids]
            if self.target and self.target not in ids:
                ids.append(self.target)
            own = "[[%s]] " % re.match(r"\[\[(.+?)\]\]", ref).group(1)
            named = {rest.strip(), own + rest.strip(), rest.strip().replace(own, "", 1)}
            pair = next((x for x in self.pairs if x in named), None)
        ids = given.get("components", ids)
        pair, at = given.get("contract", pair), given.get("interface", at)
        if not isinstance(ids, list) or not ids:
            raise No("its Where names no component of this design: give `where`, its `components` from the brief's Component set")
        for x in ids:
            if x not in self.ids:
                raise No("`%s` is no id of the brief's Component set" % x)
        if self.target and self.target not in ids:
            raise No("its Where leaves out the Epic's target, `%s`" % self.target)
        if pair in (None, "", "\u2014"):
            pair = None
        elif pair not in self.pairs:
            raise No("`%s` is no pair of the brief's Contracts" % pair)
        if at in (None, "", "\u2014"):
            label = "\u2014"
        elif str(at) in self.labels:
            label = self.labels[str(at)]
        elif at in self.labels.values() or says and at == says.group(3):
            label = at
        else:
            raise No("`%s` is no number of the session file's `- Interfaces:` list" % at)
        return "%s%s; interface %s" % (", ".join(ids), "; contract " + pair if pair else "", label)

    def threat(self, item, ref, proposal, may_lack=False, now=None):
        if ref:
            if item.get("threat"):
                raise No("a model's threat is cited and not written: leave `threat` out")
            return "as " + ref
        says = re.fullmatch(r"attacker: (.*?); action: (.*); asset: (.*)", (now or {}).get("Threat") or "")
        parts = dict(zip(("attacker", "action", "asset"), says.groups())) if says else dict((proposal or {}).get("threat") or {})
        given = item.get("threat") or {}
        if not isinstance(given, dict) or set(given) - {"attacker", "action", "asset"} or not all(isinstance(x, str) for x in given.values()):
            raise No("`threat` is not {attacker, action, asset}, each a text")
        parts.update(given)
        lack = [x for x in ("attacker", "action", "asset") if not parts.get(x)]
        if lack and not may_lack:
            raise No("its Threat lacks %s: give it in `threat`" % " and ".join(lack))
        return "; ".join("%s: %s" % (x, parts.get(x) or "\u2014") for x in ("attacker", "action", "asset"))

    def cwe(self, item, ref, proposal):
        said = item.get("cwe", (proposal or {}).get("cwe"))
        if ref and len(self.models.get(ref, [])) == 1:
            if "cwe" in item:
                raise No("a model's threat keeps its CWE: leave `cwe` out")
            m = re.fullmatch(r"\[CWE-([1-9]\d{0,5})\]\(https://cwe\.mitre\.org/data/definitions/\1\.html\)", self.models[ref][0].get("CWE") or "")
            return LINK % (m.group(1), m.group(1)) if m else "\u2014"
        if said in (None, "", "\u2014"):
            return "\u2014"
        m = CWE.fullmatch(said)
        if not m:
            raise No("`cwe` is not `CWE-<n>`")
        return LINK % (m.group(1), m.group(1))

    def answer(self, item, ref, proposal, now):
        """(Disposition, Test, the title the script gives an entry for it, behind its components, or None). What an answer given `again` leaves out
        stays as the entry has it: the proposal's words are not what the Dev has settled since."""
        take, p = item.get("take"), proposal or {}
        was = (now or {}).get("Disposition") or ""
        if not take:
            if not now:
                raise No("no entry holds an answer to keep: give `take`")
            return was, now["Test"], None
        stays = lambda opens: was[len(opens):] if item.get("again") and was.startswith(opens) else None
        need = lambda name, *more: next((x for x in (item.get(name), *more) if x), None)
        if take == "answer":
            rule, test = need("rule", stays(RULE), p.get("rule")), need("test", now["Test"] if stays(RULE) else None, opening(p.get("test"), self.tests))
            held = ((now or {}).get("Test") or "").removesuffix(" \u2026")
            if not item.get("test") and held and (p.get("test") or "").startswith(held):
                test = now["Test"]  # as an earlier call had it, whatever proposals have come since
            if not rule or not test or test == "\u2014":
                raise No("no proposal gives its %s: give `%s`" % (("Rule", "rule") if not rule else ("Test", "test")))
            return RULE + rule, test, None
        if take == "return":
            reason = need("reason", was[len(BACK):] if was.startswith(BACK) else None, p.get("return_reason"))
            if not reason:
                raise No("no proposal gives the reason: give `reason`")
            return BACK + reason, "\u2014", None
        if take == "designed":
            key = re.fullmatch(r"(?:\[\[)?(%s)(?:\]\])?" % KEY, need("key") or "")
            if not key:
                raise No("`key` is not the key of another design's folder")
            if key.group(1) == self.k.own:
                raise No("`key` is this design's own")
            return OURS_NOT + "answered in [[%s]] design.md" % key.group(1), "\u2014", "answered in [[%s]]'s design" % key.group(1)
        if take in ("not-built", "does-not-arise"):
            name = "by" if take == "not-built" else "why"
            if not need(name):
                raise No("`%s` is missing" % name)
            if take == "not-built":
                m = re.match(r"\[\[(%s)\]\]" % KEY, item["by"])
                return OURS_NOT + "the interface it attacks is not built by this design: " + item["by"], "\u2014", "built by [[%s]]" % m.group(1) if m else "not built by this design"
            return OURS_NOT + "does not arise: " + item["why"], "\u2014", "does not arise here"
        if not ref:
            raise No("only a threat of a model takes `%s`" % take)
        row = next((r for r in (self.judged if take == "held" else self.nowhere) if r.get("ref") == ref), None)
        says = one_line(row["disposition"]) if row else None
        if take == "nowhere":
            line = self.block.alone(ref)[1] or ""
            if not says and line.startswith("ruled out here: "):
                says = OURS_NOT + "does not arise: " + line[len("ruled out here: "):]
            if not says:
                raise No("neither nowhere.json nor a `- By itself:` line gives the line that rules it out")
            return says, "\u2014", "does not arise here"
        if not says:
            raise No("held.json does not hold it")
        return says, "\u2014", "answered in [[%s]]'s design" % row["key"] if "answered in " in says else "built by [[%s]]" % row["key"]

    # one answer

    def take(self, what, item):
        kind, subject, ref, proposal, n = self.subject(what, item)
        take, k = item.get("take"), self.k
        twice = len(self.models.get(ref, [])) > 1
        if twice and not item.get("title") and take != "by-itself":
            raise No("two threats of the model stand under that id: give `title` and `where`, which tell their two entries apart")
        record = next((r for r in k.records if (r.n == n if n else r.subject == subject) and not (twice and (k.entry(r.n) or {}).get("Title") != item.get("title"))), None)
        old = self.replaced(item) if item.get("supersedes") else None
        if old:  # its new entry, where an earlier call made it already
            ends = k.now.get(old, k.held[old]).get("Withdrawn") or ""
            made = next((r for r in k.records if r.n and ((r.values.get("Supersedes") or "").startswith("[DT#%d] " % old) or ends.startswith("superseded by [DT#%d] " % r.n))), None)
            if ends and not made:
                raise No("%s is withdrawn already" % item["supersedes"])
            record, n = made or record, None
        fresh_start = record and (not k.stands(record) or record.n == old and old is not None)  # it answers its threat no more, and its place is the new one's
        recorded = record if record and not fresh_start else None
        if take == "by-itself":
            return self.later(what, item, recorded)
        if take == "drop":
            return self.dropped(what, subject, item, kind, proposal, record)
        if recorded:
            n = recorded.n
        elif n is None and ref and not twice and not old:
            standing = [x for x in k.numbers() if k.live(x) and (k.entry(x) or {}).get("Answers") == ref]
            n = next((x for x in standing if x in k.held), standing[0] if standing else None)
        if n and not k.live(n):
            raise No("[DT#%d] is withdrawn, and what is withdrawn is not answered again" % n)
        now = k.entry(n) if n else None
        for x in (n, old):
            lacks = [f for f, v in (k.entry(x) or {}).items() if v is None] if x else []
            if lacks:
                raise No("[DT#%d] does not hold its %s exactly once: put that right first" % (x, ", ".join(lacks)))
        if not take and now and set(item) <= {"for", "again"} and not (recorded and k.disputed(recorded)):
            raise No("it stands as recorded, `%s`, and nothing there is in dispute: where the Dev gave another answer, give its `take`" % now["Disposition"][:120])
        bound = n in k.held
        answer = self.answer(item, ref, proposal, now)
        titled = now and bool(TITLED.search(now["Title"])) and answer[0] != now["Disposition"]  # its title is this script's own and says what it was answered before
        if now and bound:
            given = [x for x in ("title", "where", "threat", "cwe") if x in item and not (x == "title" and titled)]
            if given:
                raise No("[DT#%d] stands on the default branch, so its Disposition and Test alone can change: leave `%s` out, or, where its Where or its Threat is another, give `supersedes`" % (n, "`, `".join(given)))
        values = dict(now) if now else {"Title": None, "Answers": ref or "\u2014"}
        if not now or not bound and "where" in item:
            values["Where"] = self.where(item, ref, proposal, now)
        if not now or not bound and "threat" in item:
            values["Threat"] = self.threat(item, ref, proposal, now=now)
        if not now or not bound and "cwe" in item:
            values["CWE"] = self.cwe(item, ref, proposal)
        values["Disposition"], values["Test"], own = answer
        if not FORMS.match(values["Disposition"]):
            raise No("its Disposition would be in none of the three forms design-format section 15 gives")
        ids = re.split(r"; (?:contract|interface) ", values["Where"] or "")[0]
        if item.get("title"):
            values["Title"] = item["title"]
        elif not now or titled:  # the title of an answer says what becomes of the threat, a candidate's what the threat is
            fits = not ref or (proposal or {}).get("proposed") == {"answer": "mitigated", "return": "returned"}.get(take)
            values["Title"] = "%s%s: %s" % (ref.partition(" ")[2] + " at " if ref else "", ids, own) if own else (proposal or {}).get("title") if fits else None
        if not values["Title"]:
            raise No("no title that fits this answer was proposed: give `title`, " + ("what is not decided" if take == "return" else "what the design does about the threat"))
        order = {f: values[f] for f in ("Title",) + FIELDS}
        if old:
            order["Supersedes"] = "[DT#%d] \u2014 %s" % (old, item["why"])
        same = now is not None and all(now[f] == order[f] for f in ("Title",) + FIELDS)
        if recorded and same and not (item.get("again") and k.disputed(recorded)) and (not old or not recorded.values or recorded.values.get("Supersedes") == order["Supersedes"]):
            return self.out["already"].append(what)
        if recorded and not item.get("again"):
            raise No("it is recorded already, as %s: give `again`, true, where the Dev has answered it anew" % ("[DT#%d], `%s`" % (n, now["Disposition"][:120]) if n else "dropped"))
        for x, was in ((n, now), (old, k.entry(old) if old else None)):
            if was and was["Disposition"].startswith(RULE) and (x == old or was["Disposition"] != order["Disposition"]):
                self.out["replaces"].append({"id": "[DT#%d]" % x, "rule": was["Disposition"][len(RULE):], "test": was["Test"]})
        n = n or (record.n if fresh_start and k.entry(record.n) is None else None) or max(k.numbers(), default=0) + 1
        there = k.now.get(n)
        if there and not old:
            if all(there.get(f) == order[f] for f in ("Title",) + FIELDS):
                order = dict(order, Over=None)
            else:
                order["Over"] = there.stand([f for f in ("Title",) + FIELDS if there.get(f) != order[f]])  # the wording it was given over: `write` puts it over no other
        # an entry no model's threat is behind, and no record names, is its own subject
        self.put(record, Record(record.subject if record else subject or "[DT#%d]" % n, n, {} if order.get("Over", "") is None else order))
        at, _ = self.block.alone(ref)
        if at is not None:
            del self.block.items[at]
        self.out["entries"].append({"for": what, "id": "[DT#%d]" % n, "title": order["Title"], "disposition": order["Disposition"], **({"test": order["Test"]} if order["Test"] != "\u2014" else {})})

    def replaced(self, item):
        """The number of the entry an answer supersedes."""
        m = re.fullmatch(DT, item["supersedes"])
        if not m or int(m.group(1)) not in self.k.held:
            raise No("`supersedes` names no entry the default branch holds, and any other is changed in place")
        if not item.get("why"):
            raise No("`why` is missing: what of its Where or its Threat changed")
        return int(m.group(1))

    def put(self, record, fresh):
        if record:
            self.block.items[next(i for i, x in enumerate(self.block.items) if x is record)] = fresh
        else:
            self.block.add(fresh)
        self.k.records = self.block.records

    def dropped(self, what, subject, item, kind, proposal, record):
        if kind not in ("candidate", "own"):
            raise No("a threat of a model is never dropped, nor an entry that stands: `withdraw` takes out an entry")
        if record and record.n:
            raise No("[DT#%d] answers it: take that entry out with `withdraw` first" % record.n)
        if record:
            return self.out["already"].append(what)
        fresh = Record(subject, None, {"Where": self.where(item, None, proposal), "Threat": self.threat(item, None, proposal, may_lack=True)})
        self.put(None, fresh)
        self.out["dropped"] = self.out.get("dropped", 0) + 1

    def later(self, ref, item, recorded):
        if not re.fullmatch(REF, ref) or item.get("as") not in LATER:
            raise No("`by-itself` is for a threat of a model, its `as` one of: %s" % "; ".join(LATER))
        if recorded:
            raise No("it is recorded already: put its question, and give the answer with `again`")
        at, now = self.block.alone(ref)
        reason = item.get("reason")
        if not reason and item["as"] == LATER[0] and now:
            reason = next((now[len(x) + 2:] for x in (LATER[2], LATER[0]) if now.startswith(x + ": ")), None)
        if item["as"] == LATER[1]:
            row = next((r for r in self.nowhere if r.get("ref") == ref), None)
            reason = "\u201c%s\u201d (%s)" % (one_line(row["words"]), one_line(row["place"])) if row else None
        if not reason:
            raise No("nothing gives what stands behind `%s: `: %s" % (item["as"], "nowhere.json does not hold it" if item["as"] == LATER[1] else "give `reason`"))
        self.line(ref, "%s: %s" % (item["as"], reason))

    def line(self, ref, says):
        at, now = self.block.alone(ref)
        if now == says:
            return
        whole = "- By itself: %s \u2014 %s" % (ref, says)
        if at is None:
            self.block.add(whole)
        else:
            self.block.items[at] = whole
        self.out["by_itself"] = self.out.get("by_itself", 0) + 1


def opening(test, tests=()):
    """The words that open a test, as many as tell it from the others, no code span cut in two."""
    words = (test or "").split()
    n = WORDS
    others = [x.split() for x in tests if x != test]
    while n < len(words) and (" ".join(words[:n]).count("`") % 2 or any(x[:n] == words[:n] for x in others)):
        n += 1
    return " ".join(words[:n]) + (" \u2026" if n < len(words) else "") if words else None


def listed(path, keys=None):
    """The answers of --list, [(for, item)], each text one line."""
    def clean(value):
        if isinstance(value, str):
            return one_line(value)
        if isinstance(value, dict):
            return {k: clean(v) for k, v in value.items()}
        return [clean(v) for v in value] if isinstance(value, list) else value
    out, refused = [], []
    for n, raw in enumerate(load(path, "--list", list), 1):
        item = clean(raw)
        what = item.get("for") if isinstance(item, dict) else None
        subjects = what if isinstance(what, list) and what else [what]
        why = None
        if not all(isinstance(x, str) and x for x in subjects):
            why = "it says not what it is `for`"
        elif keys is None:
            take = item.get("take")
            if take not in TAKES and not (take is None and item.get("again") is True):
                why = "its `take` is none of: " + ", ".join(TAKES)
            else:
                allowed = {"for", "take", "again", *TAKES.get(take, ())} | ({"title", "where", "threat", "cwe", "supersedes", "why"} if take not in ("drop", "by-itself") else {"title", "where", "threat"} if take == "drop" else set())
                extra = sorted(set(item) - allowed)
                if extra:
                    why = "`%s` is nothing that %s takes" % ("`, `".join(extra), "`%s`" % take if take else "an answer with no `take`") + (
                        "" if take or not set(extra) & {k for with_ in TAKES.values() for k in with_} else ": give its `take` too, also where it is the one recorded")
                elif "why" in item and take != "does-not-arise" and "supersedes" not in item:
                    why = "`why` goes with `supersedes`" + ("" if take else ", or with its `take`, `does-not-arise`: give that too, also where it is the one recorded")
        elif set(item) - set(keys):
            why = "it holds more than %s" % " and ".join("`%s`" % x for x in keys)
        if not why:
            wrong = [k for k, v in item.items() if k not in ("for", "where", "threat", "again", "record") and not (isinstance(v, str) or v is None)]
            why = "`%s` is no text" % wrong[0] if wrong else next(("`%s` is neither true nor false" % x for x in ("again", "record") if not isinstance(item.get(x, False), bool)), None)
        if why:
            refused.append({"for": what if isinstance(what, (str, list)) else "answer %d of the list" % n, "why": why})
            continue
        item = {k: v for k, v in item.items() if v is not None and v != "" or k in ("cwe",)}
        out += [(x, dict(item)) for x in subjects]
    return out, refused


def record(a):
    x = Answers(a)
    answers, refused = listed(a.list) if a.list else ([], [])
    names = [w for w, _ in answers]
    for w in sorted({w for w in names if names.count(w) > 1 and len(x.models.get(w, [])) < 2}):
        refused.append({"for": w, "why": "the list answers it twice"})
    if a.settled:
        done = {r.subject: (x.k.entry(r.n) or {}).get("Disposition") for r in x.k.records if x.k.stands(r)}
        x.out["otherwise"] = [r["ref"] for r in x.judged if r.get("state") == "merged" and r["ref"] not in names and done.get(r["ref"], r["disposition"]) != r["disposition"]]
        rows = [(r["ref"], {"for": r["ref"], "take": "held"}) for r in x.judged if r.get("state") == "merged" and r["ref"] not in done and r["ref"] not in names]
        answers = rows + answers
    for what, item in answers:
        try:
            x.take(what, item)
        except No as e:
            refused.append({"for": what, "why": str(e)})
    if refused:
        return {"status": "refused", "refused": refused}, 1
    if a.settled:
        done = {r.subject for r in x.block.records}
        for r in x.left:
            if r["ref"] not in done and r["ref"] not in names and x.block.alone(r["ref"])[0] is None:
                x.line(r["ref"], one_line("%s%s: %s" % (r["verdict"], ", " + r["answer"] if r.get("answer") else "", r["why"])))
        x.out["settled"] = len(rows)
        x.out["entries"] = [e for e in x.out["entries"] if e["for"] not in {w for w, _ in rows}]
    x.block.walk("finished" if a.finished else "listed" if a.listed else None)
    x.block.save()
    return dict({"status": "written" if commit(x.k.session) else "nothing to write", "series": "[DT#1] to [DT#%d]" % max(x.k.numbers(), default=0) if x.k.numbers() else "none"}, **{k: v for k, v in x.out.items() if v}), 0


# --- write ---------------------------------------------------------------------------------------

def build(k, a):
    """The section's text, its line ends plain, and the records whose fields it takes in."""
    base = {n: Entry(n, e.title, list(e.lines)) for n, e in {**k.held, **k.now}.items()}
    taken, later, k.changed = [], [], []
    for r in k.records:
        if not r.n:
            continue
        if r.values:
            taken.append(r)
            values = {f: r.values[f] for f in (k.about(r) if r.n in k.now else ("Title",) + FIELDS)}
            if r.n not in base:
                base[r.n] = Entry.of(r.n, values)
            else:
                for f, v in values.items():
                    if base[r.n].get(f) != v:
                        if r.n in k.now:
                            k.changed.append({"id": "[DT#%d]" % r.n, "field": f, "was": base[r.n].get(f)})
                        base[r.n].set(f, v)
            if r.values.get("Supersedes"):
                later.append((r.n, r.values["Supersedes"]))
        elif r.n not in base:
            raise Stop("nothing holds the entry [DT#%d], which a record of %s names: put its threat again, or take the record out, `withdraw` with `record`" % (r.n, k.session.name))
    for n, says in later:
        m = re.match(DT + r" \u2014 (.*)$", says)
        if not m or int(m.group(1)) not in base:
            raise Stop("the record of [DT#%d] supersedes an entry that is not there" % n)
        if base[int(m.group(1))].live:
            base[int(m.group(1))].withdraw("superseded by [DT#%d] \u2014 %s" % (n, m.group(2)))
    gone = [n for n in range(max(k.held, default=0) + 1, max(base, default=0)) if n not in base]  # a gap below a bound entry stays: nothing there is renumbered
    if gone:
        raise Stop("the series has no [DT#%d]: close it, `withdraw` with `{\"for\": \"[DT#%d]\"}`" % (gone[0], gone[0]))
    keys = models_of(a.model)[1]
    if not keys:
        raise Stop("no --model: the section names each model the review read")
    read_ = "- **Models read:** " + ", ".join("[[%s]] threat-model.md" % x for x in keys)
    above = [x for x in (k.above or []) if not x.startswith("- **Models read:**")]
    more = "\n".join(above).strip("\n")
    return "%s\n\n%s\n\n%s%s" % (HEAD, read_, more + "\n\n" if more else "", "".join(base[n].text() for n in sorted(base))), taken, base


def placed(text, section, name):
    """A design with the section in it: in its place, or behind `## Pieces`, else before `## ARD deviations`, else at the end."""
    where, end = span(text, name), eol(text)
    if not where:
        heads = [(at, line.rstrip()) for at, line in outside(text) if line.startswith("## ")]
        at = next((heads[i + 1][0] if i + 1 < len(heads) else len(text) for i, (_, x) in enumerate(heads) if x == "## Pieces"), None)
        at = at if at is not None else next((o for o, x in heads if x == "## ARD deviations"), len(text))
        before = text[:at]
        if before and not before.endswith("\n"):
            section = end + end + section.replace("\n", end)
        elif before and not re.search(r"\n\r?\n\Z", before):
            section = end + section.replace("\n", end)
        else:
            section = section.replace("\n", end)
        where = at, at
    else:
        end = eol(text[where[0]:where[1]])
        section = section.replace("\n", end)
    if where[1] == len(text):
        section = section.rstrip("\r\n") + (end if not text or text.endswith("\n") else "")
    return text[:where[0]] + section + text[where[1]:]


def write(a):
    k = Known(a, design_absent=bool(a.to or a.draft))
    k.one_state()
    other = [r for r in k.records if r.n and k.disputed(r)]
    for r in other:
        lacks = [f for f in k.about(r) if k.now[r.n].get(f) is None]
        if lacks:
            raise Stop("[DT#%d] of %s does not hold its %s exactly once, as `- **<field>:** <value>` at the start of a line: put that right first" % (r.n, k.design.name, ", ".join(lacks)))
    if other:
        return {"status": "refused", "refused": [{"for": r.subject, "id": "[DT#%d]" % r.n, "why": "%s says something else there, and the record's answer was not given over it" % k.design.name,
                                                   "differs": [{"field": f, "design": k.now[r.n].get(f), "record": r.values[f]} for f in k.about(r) if k.now[r.n].get(f) != r.values[f]]} for r in other]}, 1
    draft, why = drafted(k, a) if a.draft else (None, None)
    if why:
        return {"status": "refused", "refused": [why]}, 1
    section, taken, base = build(k, a)
    out = dict({"entries": len(base), "live": sum(e.live for e in base.values())}, **({"changed": k.changed} if k.changed else {}))
    if a.to:
        try:
            with open(a.to, "w", encoding="utf-8", errors="surrogateescape", newline="") as fh:
                fh.write(section)
        except OSError:
            raise Stop("--to cannot be written") from None
        return dict({"status": "written", "to": a.to}, **out), 0
    k.design.new = placed(draft if a.draft else k.design.text, section, os.path.basename(a.draft) if a.draft else k.design.name)
    for r in taken:
        r.values = {}
    k.block.since(0)
    k.block.save()
    return dict({"status": "written" if commit(k.session, k.design) else "nothing to write"}, **out), 0


def key_of(text):
    m = re.match(r"---\r?\n.*?^key:[ \t]*[\"']?(%s)" % KEY, text, re.S | re.M)
    return m.group(1) if m else None


def outer(text, name):
    """The lines of a design but for its threat review and blank ones, as [(what is compared, the line)]: an id that moved is no other line."""
    where = span(text, name) or (0, 0)
    lines = (text[:where[0]] + text[where[1]:]).split("\n")
    return [(re.sub(DT, "[DT#]", x.rstrip()), x.rstrip()) for x in lines if x.strip()]


def naming(draft, name, own, which, right):
    """The lines of a draft outside its threat review that name an id of this design <which> holds for, those in <right> left out, each with its number."""
    where, at, out = span(draft, name) or (0, 0), 0, []
    for n, line in enumerate(re.findall(r"[^\n]*\n|[^\n]+$", draft), 1):
        if line.rstrip() not in right and not where[0] <= at < where[1] and any(which(int(x)) for x in re.findall(DT, OTHERS.sub(lambda m: m.group(0) if m.group(1) == own else "", line))):
            out.append("%d: %s" % (n, line.strip()))
        at += len(line)
    return out


def drafted(k, a):
    """(the draft's text, why it cannot take the design's place, as an entry of `refused`, or None)."""
    draft, name = read(a.draft, "--from"), os.path.basename(a.draft)
    no = lambda why, **more: (draft, dict({"for": name, "why": why}, **more))
    if not any(line.startswith("## ") for _, line in outside(draft)):
        return no("it holds no `## ` heading, so it is no design")
    if k.own and key_of(draft) != k.own:
        return no("it is no draft of this design, whose key is %s: it has %s" % (k.own, key_of(draft) or "none"))
    if (k.design.raw is None) != (a.base == "none"):
        return no("%s is %s, and the draft was made of %s: take that up first" % ((k.design.name, "not there", "one") if k.design.raw is None else (k.design.name, "there", "none")))
    if a.base != "none":
        was, now, lines = outer(read(a.base, "--base"), "--base"), outer(k.design.text, k.design.name), []
        for how, i, j, x, y in difflib.SequenceMatcher(None, [c for c, _ in was], [c for c, _ in now], autojunk=False).get_opcodes():
            if how != "equal":
                lines += ["- " + line for _, line in was[i:j]] + ["+ " + line for _, line in now[x:y]]
        if lines:
            return no("%s has changed since the draft was made of it: take each of these lines over into the draft, and give --base a copy of %s as it is now" % (k.design.name, k.design.name), lines=lines)
        ids = {}  # the copy and the design differ in moved ids alone: what the draft still has from the one, it gets as the other has it
        for (_, old), (_, new) in zip(was, now):
            ids.setdefault(old, set()).add(new)
        draft = "".join(next(iter(ids[x.rstrip()])) + x[len(x.rstrip()):] if len(ids.get(x.rstrip(), ())) == 1 else x for x in re.findall(r"[^\n]*\n|[^\n]+$", draft))
    if a.moved:
        where, there = span(draft, name) or (0, 0), k.numbers()
        none = sorted({int(x) for x in re.findall(DT, OTHERS.sub(lambda m: m.group(0) if m.group(1) == k.own else "", draft[:where[0]] + "\n" + draft[where[1]:]))} - set(there))
        if none:
            return no("it names %s, and no entry has %s; one of another design is written `[[<KEY>]] design.md [DT#N]`" % (", ".join("[DT#%d]" % x for x in none), "that id" if len(none) == 1 else "those ids"))
    since = k.block.since()
    if since and not a.moved:
        right = set() if a.base == "none" else {line for _, line in now if len(ids.get(line, ())) < 2}
        lines = naming(draft, name, k.own, lambda x: x >= since and x not in k.held, right)
        if lines:
            return no("an entry was taken out, and the ids from [DT#%d] on have moved since: these lines, which the draft has not from the design, name one. Put right each that was written before, and call with --moved" % since, lines=lines)
    return draft, None


# --- withdraw, strip, check ----------------------------------------------------------------------

OTHERS = re.compile(r"\[\[(%s)\]\](?:['\u2019]s)? (?:design(?:\.md)? )?%s" % (KEY, DT))  # an entry as section 15 has another folder name it
CITED = re.compile(r"%s|\[\[%s\]\] [^\s\[\]]+\.md \[AD#[1-9]\d*\]" % (REF, KEY))  # a threat or a decision, whose key says nothing of an entry
HEADS = re.compile(r"### %s|- \*\*Withdrawn:\*\* superseded by %s" % (DT, DT))


def moved(text, name, to, gone, own, keys):
    """(a file's text with the ids of this design's later entries under their new numbers, the lines that name an entry that went, the lines left as they are,
    the lines outside its threat review in which an id moved).
    An id is this design's own on a line this script writes, and on one that names no other folder. Every other line, and one in a code block,
    stays: nothing says whose the id is. <keys>: those of the models, whose projects' keys count without brackets too."""
    where = span(text, name) or (0, 0)
    free, out, still, left, followed, at = {o for o, _ in outside(text)}, [], [], [], [], 0
    new = lambda s: re.sub(DT, lambda m: "[DT#%d]" % to.get(int(m.group(1)), int(m.group(1))), s)
    names = lambda s: {int(x) for x in re.findall(DT, s)} & {*to, *gone}
    projects = sorted({re.escape(x.partition("-")[0]) for x in [*keys, own] if x})
    folder = re.compile("|".join([r"(?<=\[\[)%s(?=\]\])" % KEY, *(r"(?<![A-Za-z0-9_])%s(?:-\d+)+(?![A-Za-z0-9_])" % x for x in projects)]))
    for n, line in enumerate(re.findall(r"[^\n]*\n|[^\n]+$", text), 1):
        head, rest = "", line
        if at in free and where[0] <= at < where[1]:
            m = HEADS.match(line)
            r = re.match(r"(- Disposed: )(.+)( \u2014 %s\s*)$" % DT, line)
            if line.startswith("- Moved: "):
                head, rest = line, ""
            elif r:
                head, rest = r.group(1) + (new(r.group(2)) if re.fullmatch(DT, r.group(2)) else r.group(2)) + new(r.group(3)), ""
            elif m:
                head, rest = new(m.group(0)), line[m.end():]
        mine = OTHERS.sub(lambda m: m.group(0) if m.group(1) == own else "", rest)
        if names(mine):
            cited = CITED.sub("", rest)
            other = set(folder.findall(cited)) - {own} or any(not own or own not in x for x in re.findall(r"[^\s`|()\[\]]*[/-]design\.md", rest))
            if at not in free or other:
                left.append(n)
            else:
                followed += [n] if new(rest) != rest and not where[0] <= at < where[1] else []
                rest = new(rest)
                still += [n] if names(mine) & set(gone) else []
        out.append(head + rest)
        at += len(line)
    return "".join(out), still, left, followed


def withdraw(a):
    k = Known(a, design_absent=True)
    answers, refused = listed(a.list, ("for", "why", "record"))
    if not all(item.get("record") for _, item in answers):
        k.one_state()
    gone, done, already, aside, why_of = [], [], [], [], {}
    changed = {n: Entry(n, e.title, list(e.lines)) for n, e in k.now.items()}
    for what, item in answers:
        try:
            if item.get("record"):
                mine = [r for r in k.records if r.subject in k.recorded(what)]
                if not mine:
                    raise No("no record names it")
                if len({r.subject for r in mine}) > 1:
                    raise No("two records hold that name: give its title behind it, `%s (<title>)`" % what)
                aside += mine
                gone += [r.n for r in mine if r.n and r.n not in k.now and r.n not in k.held]
                continue
            m = re.match(DT + r"(?:: (.*))?$", what)
            mine = [] if m else k.recorded(what)
            if len(mine) > 1:
                raise No("two records hold that name: give its title behind it, `%s (<title>)`" % what)
            r = next((r for r in k.records if r.subject in mine and r.n), None)
            n = int(m.group(1)) if m else r.n if r else next((x for x in k.numbers() if (k.entry(x) or {}).get("Answers") == what and k.live(x)), None)
            if n is None and re.fullmatch(REF, what):
                n = next((x for x in k.numbers() if (k.entry(x) or {}).get("Answers") == what), None)
            now = k.entry(n) if n else None
            r = next((r for r in k.records if n and r.n == n), None)
            if now is None and m and not m.group(2) and max(k.held, default=0) < n < max(k.numbers(), default=0):
                gone.append(n)  # a gap somebody left in the series
                continue
            if now is None or m and m.group(2) and m.group(2).strip() != now["Title"]:
                raise No("no entry stands under that name: an entry goes by its threat's ref, by the name of the candidate or own threat it answers, or by `[DT#N]: <title>`")
            if n in k.held:
                if not item.get("why"):
                    raise No("`why` is missing: a bound entry stays, with its reason")
                if n not in changed:
                    raise No("the design does not hold its section yet: `write` first")
                if not changed[n].live:
                    if changed[n].get("Withdrawn") != item["why"]:
                        raise No("[DT#%d] is withdrawn already" % n)
                    already.append(what)
                    continue
                if r and r.values:
                    raise No("its record holds an answer the design does not: `write` first")
                changed[n].withdraw(item["why"])
                done.append("[DT#%d]" % n)
            else:
                if m and not m.group(2):
                    raise No("the id of an entry the default branch does not hold can move: name it with its title, `[DT#%d]: <title>`" % n)
                if any((e.get("Withdrawn") or "").startswith("superseded by [DT#%d]" % n) for e in changed.values()):
                    raise No("another entry is withdrawn as superseded by it: change it in place, with `again`")
                more = changed[n].others() if n in changed else []
                if more:
                    raise No("below it stands what is no line of an entry, `%s`, and would go with it: move that first" % one_line(more[0])[:80])
                gone.append(n)
                why_of[n] = item.get("why")
        except No as e:
            refused.append({"for": what, "why": str(e)})
    if refused:
        return {"status": "refused", "refused": refused}, 1
    to = {}
    for n in k.numbers():
        if gone and n > min(gone) and n not in gone and n not in k.held:
            to[n] = next(x for x in range(min(gone), n + 1) if x not in to.values() and x not in k.held)
    to = {n: x for n, x in to.items() if n != x}
    out = {"withdrawn": done, "set_aside": len(aside), "removed": ["[DT#%d]" % n for n in gone], "already": already, "moved": {"[DT#%d]" % n: "[DT#%d]" % x for n, x in to.items()}}
    where = span(k.design.text, k.design.name)
    text = k.design.text
    if where and (done or gone):
        end = eol(text[where[0]:where[1]])
        body = text[where[0]:where[1]].replace("\r\n", "\n")
        head = body[:next((at for at, line in outside(body) if re.match(r"### " + DT, line)), len(body))]
        body = head.rstrip("\n") + "\n\n" + "".join(changed[n].text() for n in sorted(changed, key=lambda n: to.get(n, n)) if n not in gone)
        rest = text[where[1]:]
        body = body.replace("\n", end) if rest else body.rstrip("\n").replace("\n", end) + (end if text.endswith("\n") else "")
        text = text[:where[0]] + body + rest
    if gone or aside:
        out["dropped"] = []
        for r in [r for r in k.records if r.n in gone or r in aside]:
            now = k.entry(r.n) if r.n and r not in aside else None
            if now and re.match(r"(?:Candidate|Own threat) ", r.subject):  # nobody is asked about it again
                k.block.items[next(i for i, x in enumerate(k.block.items) if x is r)] = Record(r.subject, None, {f: v for f, v in (("Where", now["Where"]), ("Threat", now["Threat"]), ("Why", why_of[r.n])) if v})
                out["dropped"].append(r.subject)
            else:
                k.block.drop(r)
        if gone:
            k.block.since(min(gone))
        k.block.save()
        out["still_named"], out["look_at"], out["followed"] = {}, {}, {}
        for f, was in ((k.design, text), (k.session, k.session.new)):
            f.new, still, left, followed = moved(was, f.name, to, gone, k.own, [x.partition("=")[0] for x in a.model])
            out["still_named"].update({f.name: still} if still else {})  # the run rewords what names an entry that went
            out["look_at"].update({f.name: left} if left else {})  # and says whose the ids of these are
            out["followed"].update({f.name: followed} if followed else {})  # as it does of these, where only the lines around one tell
        text = k.design.new
        if a.draft:  # it stays as it is: the lines it has from the design follow at the write, and the run puts these right
            has = set() if a.base == "none" else {line for _, line in outer(read(a.base, "--base"), "--base")}
            out["draft"] = naming(read(a.draft, "--from"), os.path.basename(a.draft), k.own, {*to, *gone}.__contains__, has)
    k.design.new = text
    return dict({"status": "written" if commit(k.session, k.design, tied=True) else "nothing to write"}, **{x: v for x, v in out.items() if v}), 0


def strip(a):
    k = Known(a)
    k.one_state()
    lines, taken, refused = [], 0, []
    names, refused = listed(a.list, ("for",)) if a.list else ([], [])
    names = [w for w, _ in names]
    for w in names:
        if not any(r.subject == w and r.values and r.n in k.now for r in k.records):
            refused.append({"for": w, "why": "no record of that name holds an answer to an entry %s has" % k.design.name})
    if refused:
        return {"status": "refused", "refused": refused}, 1
    if not names and any(r.n and not r.values for r in k.records):
        return {"status": "nothing to write", "why": "a record has lost its fields already, so this release wrote them"}, 0
    for r in k.records:
        e = k.now.get(r.n)
        if e and r.values and (r.subject in names if names else "Over" not in r.values):  # what carries that line, this release recorded
            if None in e.values().values():
                raise Stop("[DT#%d] of %s does not hold each of its fields exactly once: put that right first" % (r.n, k.design.name))
            taken += 1
            if any(e.get(f) != r.values[f] for f in ("Title",) + FIELDS):
                lines.append("Threat review: [DT#%d] stands as design.md has it; the session file's other wording is dropped" % r.n)
            r.values = {}
    k.block.save()
    return {"status": "written" if commit(k.session) else "nothing to write", "taken": taken, "lines": lines}, 0


def check(a):
    k = Known(a, design_absent=True, blind=True)
    now = k.now
    says = lambda e, *opens: e.live and (e.get("Disposition") or "").startswith(opens)
    refs = []
    if a.applicable:
        for line in read(a.applicable, "--applicable").replace("\r\n", "\n").split("\n"):
            m = re.match(r"(%s)(?: \u2014 (\w+) \u2014 |$)" % REF, line)
            if line.strip() and not m and line.strip() != "none":
                raise Stop("a line of --applicable opens with no threat and its class")
            refs += [m.group(1)] if m and m.group(2) in (None, "deferred") else []
    by = {e.get("Answers") for e in now.values() if says(e, RULE, OURS_NOT)}
    out = {"line": None}
    if k.above is not None:
        count = lambda *opens: sum(bool(says(e, *opens)) for e in now.values())
        found = sum(len(load(p, "--proposals", dict).get("candidates") or []) for p in a.proposals)
        out["line"] = "Threat review: reviewed \u2014 %d entries: %d mitigated, %d not this design's, %d returned, %d withdrawn; %d of %d deferred threats answered; %d proposed" % (
            len(now), count(RULE), count(OURS_NOT), count(BACK), sum(not e.live for e in now.values()), sum(r in by for r in refs), len(refs), found)
        for n in sorted(now) if a.prd else []:
            out.setdefault("returned", [])
            if says(now[n], BACK):
                m = re.match(r"\[\[(%s)\]\]" % KEY, now[n].get("Answers") or "")
                key = a.key if a.key and m and m.group(1) == a.key else a.prd
                out["returned"].append("Threat review: returned to the architect \u2014 %s \u2014 %s \u2014 /product-workflows:create-ard %s" % (now[n].lines[0], now[n].lines[now[n].at("Disposition")[0]], key))
    subjects = {r.subject for r in k.records if k.stands(r)}
    for n in k.numbers():
        e = k.entry(n)
        if e and k.live(n) and (e["Disposition"] or "").startswith((RULE, OURS_NOT)):
            subjects.add(e["Answers"])
    out["unanswered"] = [r for r in dict.fromkeys(refs) if r not in subjects]
    out["dropped"] = [r.subject for r in k.records if not r.n]
    out["lost"] = [r.subject for r in k.records if r.n and k.entry(r.n) is None or any(r is x for x, _ in k.astray)]
    there = load(os.path.join(a.judged, "threats.json"), "threats.json", list) if a.judged and os.path.exists(os.path.join(a.judged, "threats.json")) else None
    out["no_entry_there"] = []
    for n in k.numbers() if there is not None else []:
        e = k.entry(n) or {}
        m = re.fullmatch(re.escape(OURS_NOT) + r"answered in \[\[(.+)\]\] design\.md", e.get("Disposition") or "")
        if m and k.live(n) and not any(x.get("key") == m.group(1) and x.get("state") == "merged" and x.get("answers") == e["Answers"] and (x.get("disposition") or "").startswith("Mitigated") for x in there):
            out["no_entry_there"].append("[DT#%d]: [[%s]], for %s" % (n, m.group(1), e["Answers"]))
    out["broken"] = ["[DT#%d]: %s" % (n, ", ".join(f for f, v in now[n].values().items() if v is None)) for n in sorted(now) if None in now[n].values().values()]
    return out, 0


# --- self-test -----------------------------------------------------------------------------------

def selftest():
    import contextlib
    import io
    import shutil
    import subprocess

    bad, count = [], 0

    def check_(name, got, want=True):
        nonlocal count
        count += 1
        if got != want:
            bad.append("%s\n    got  %r\n    want %r" % (name, got, want))

    D, Q = "\u2014", ("\u201c", "\u201d")
    REFS = "[[ACME-7]] [TH#%d]"
    link = lambda n: "[CWE-%d](https://cwe.mitre.org/data/definitions/%d.html)" % (n, n)

    def by_hand(n, title, answers, where, threat, cwe, disposition, test=D, withdrawn=None):
        """An entry as somebody types it who has section 15 in front of him: nothing of the script's is used."""
        return ("### [DT#%d]: %s\n\n- **Answers:** %s\n- **Where:** %s\n- **Threat:** %s\n- **CWE:** %s\n- **Disposition:** %s\n- **Test:** %s\n"
                % (n, title, answers, where, threat, cwe, disposition, test) + ("- **Withdrawn:** %s\n" % withdrawn if withdrawn else ""))

    def section(rows, models="[[ACME-7]] threat-model.md"):
        return "## Threat review\n\n- **Models read:** %s\n\n" % models + "\n".join(by_hand(*r) for r in rows)

    root = tempfile.mkdtemp(prefix="dw-threat-entries-")
    folder = os.path.join(root, "specs", "specifications", "PRD-ACME-7-shop", "EPIC-ACME-7-03-refunds")
    os.makedirs(folder)
    at = lambda name: os.path.join(folder if name in ("design.md", "_design-session.md") else root, name)

    def put(name, text):
        os.makedirs(os.path.dirname(at(name)), exist_ok=True)
        with open(at(name), "wb") as fh:
            fh.write(text if isinstance(text, bytes) else (text if isinstance(text, str) else json.dumps(text)).encode("utf-8"))
        return at(name)

    def raw(name):
        with open(at(name), "rb") as fh:
            return fh.read()

    def call(action, *more, session=True, prior=None, model=True):
        words = [action, "--specs", os.path.join(root, "specs"), "--design", at("design.md"), "--prior", prior or (at("prior.md") if os.path.exists(at("prior.md")) else "none")]
        words += ["--session", at("_design-session.md")] if session else []
        words += ["--model", "ACME-7=" + at("threat-model.md")] if model else []
        words += ["--brief", at("brief.txt")] if action == "record" and more != ("--finished",) else []
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = run(words + list(more))
        return code, json.loads(out.getvalue()) if out.getvalue() else err.getvalue().strip()

    def answers(*items, **more):
        return call("record", "--list", put("list.json", list(items)), *more.pop("flags", ()), **more)

    def why(got):
        return [r["why"] for r in got[1]["refused"]] if got[0] == 1 else got

    try:
        # ---- the texts this script is held to
        texts = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references")
        form = read(os.path.join(texts, "design-format.md"), "design-format.md").partition("## Threat review** (optional")[2].partition("\n16. ")[0]
        walk = read(os.path.join(texts, "design-threat-review.md"), "design-threat-review.md")
        check_("section 15's fields, in their order", tuple(re.findall(r"(?m)^    - \*\*(\w+):\*\*", form)), FIELDS + ("Withdrawn",))
        shapes = re.findall(r"`((?:Mitigated|Not this design's|Returned to the architect) \u2014 [^`]+)`", form)
        check_("its three forms, and no other", (len(shapes), [s for s in shapes if not FORMS.match(re.sub(r"<[^>]+>", "x", s.replace("<KEY>", "ACME-7-02")))], bool(FORMS.match("Accepted \u2014 x"))), (5, [], False))
        said = walk.partition("   - **`take`**")[2].partition("\n")[0].split("; ")
        named = [re.findall(r"`([a-z-]+)`", x) for x in said]
        check_("what the walk's text can take", ({x: tuple(more) for x, *more in named if x != "held"}, named[5]), ({x: v for x, v in TAKES.items() if x not in ("held", "nowhere")}, ["held", "nowhere"]))
        example = json.loads(re.search(r"```json\n\s*(.*?)\n\s*```", walk, re.S).group(1))
        check_("its example is a list this script reads", listed(put("list.json", example))[1], [])
        flags = {a.option_strings[0] for a in parser()._actions if a.option_strings}
        calls = re.findall(r"`((?:record|write|withdraw|check|strip)(?: \u2026[^`]*)?)`", walk)
        check_("each flag its calls give", (len(calls) > 8, sorted({f for c in calls for f in re.findall(r"--[a-z]+", c)} - flags)), (True, []))
        lines = re.search(r"\n   ```\n(   key: .*?)\n   ```\n", walk, re.S).group(1).split("\n")
        later_ = re.findall(r"`([a-z]+):`", walk.partition("   **The script**")[2])
        names_ = [x.strip().partition(":")[0] for x in lines]
        check_("each line of the walk's file, and each it says comes later", (names_, {x for x in later_ + names_ if x not in ONCE + MORE}, set(later_) - set(names_)), (["key", "prd", "specs", "folder", "prior", "model", "brief", "judged"], set(), {"proposals", "applicable", "draft", "base"}))
        check_("and the form of a call", "threat-entries.py\" <action> <key> '<walk>'`" in walk)
        check_("what a line by itself opens with", [x in walk for x in LATER], [True] * 3)
        head = re.search(r"`(- By itself: [^`]+)`", walk).group(1)
        check_("and how it stands", head, "- By itself: <ref> \u2014 <verdict>[, <answer>]: <why>")

        # ---- one long walk, all of it made up: 104 threats, a revision, a resume, a withdrawal in the middle, a record somebody typed
        model = ["---\nkind: threat-model\nkey: ACME-7\n---\n# Threats\n\n## Threats\n"]
        for n in range(1, 105):
            model.append("### [TH#%d]: Threat %d\n\n- **Category:** S\n- **Where:** %s\n- **Threat:** attacker: a buyer; action: does %d; asset: an order\n- **CWE:** %s\n- **Disposition:** Deferred to design: answer %d\n"
                         % (n, n, "shop-web, shop-api; contract ard.md [AD#4]" if n % 3 == 0 else "shop-api, payments", n, link(100 + n) if n % 2 else D, n))
        put("threat-model.md", "\n".join(model) + "\n## Not considered\n\n### [TH#1]: Not one of them\n\n- **CWE:** no\n")
        put("brief.txt", "Review this design's threats.\n\nScope: epic\nTarget: shop-api\nComponent set: shop-api \u2014 service \u2014 api/\n  shop-web \u2014 web \u2014 web/\n"
            "Contracts: [[ACME-7]] ard.md [AD#4] | shop-api -> shop-web | http | live\n")
        where = lambda n: "shop-web, shop-api; contract [[ACME-7]] ard.md [AD#4]; interface " + D if n % 3 == 0 else "shop-api; interface " + D
        cwe = lambda n: link(100 + n) if n % 2 else D
        old = [
            (1, "The total is read from the order", REFS % 1, where(1), "as " + REFS % 1, cwe(1), "Mitigated \u2014 Rule: The total is never read from the request.", "One refund per order"),
            (2, "Who may refund", REFS % 2, where(2), "as " + REFS % 2, cwe(2), "Returned to the architect \u2014 no role is named"),
            (3, "Another shop's page", REFS % 3, where(3), "as " + REFS % 3, cwe(3), "Not this design's \u2014 answered in [[ACME-7-02]] design.md"),
            (4, "A refund sent twice", REFS % 4, where(4), "as " + REFS % 4, cwe(4), "Mitigated \u2014 Rule: One refund per key.", "Two refunds with one key"),
            (5, "A guessed refund id", D, "shop-api; interface GET /refunds/{id}", "attacker: a buyer; action: guesses an id; asset: a refund", link(639), "Mitigated \u2014 Rule: Another buyer's refund answers 404.", "Another buyer's refund"),
            (6, "A page that went", REFS % 6, where(6), "as " + REFS % 6, cwe(6), "Returned to the architect \u2014 who shows it", D, "no longer built"),
        ]
        above = "---\nkind: design\nkey: ACME-7-03\n---\n# Design\n\n## Interfaces / contracts\n\nPOST /refunds keeps [DT#4]'s Rule, and [DT#7] waits.\n\n```\n## Threat review\n```\n\n## Pieces\n\nOne.\n\n"
        below = "## ARD deviations\n\n- ARD deviation: [AD#4] \u2014 none \u2014 see [[ACME-7-02]] design.md [DT#90], [DT#91] and [DT#99] \u2014 flag: architect"  # and no line end
        put("prior.md", above + section(old) + "\n" + below)
        seventh = (7, "Who sees the ledger", REFS % 7, where(7), "as " + REFS % 7, cwe(7), "Returned to the architect \u2014 nobody says who")
        put("design.md", above + section(old + [seventh]) + "\n" + below)
        typed = "- Disposed: %s \u2014 [DT#8]\n  - Title: The export is signed\n" % (REFS % 101) + "".join("  - **%s:** %s\n" % x for x in (
            ("Answers", REFS % 101), ("Where", where(101)), ("Threat", "as " + REFS % 101), ("CWE", cwe(101)), ("Disposition", "Mitigated \u2014 Rule: The export is signed."), ("Test", "An export with a wrong signature")))
        before = "## Decisions\n\n- The key of a refund is the order's; [DT#7] waits for it.\n\n"
        head = "## Threat review\n\n- Answer: reviewed\n- Models: PRD-ACME-7-shop/threat-model.md \u2014 read\n- Interfaces:\n  1. POST /refunds \u2014 boundary: yes \u2014 answers 409 on a repeat\n  2. GET /refunds/{id} \u2014 boundary: yes \u2014 404 for another's\n"
        after = "\n## Run environment\n\n- nothing\n"
        put("_design-session.md", before + head + typed + after)
        held = [{"ref": REFS % n, "title": "Threat %d" % n, "key": "ACME-7-02" if n % 2 else "ACME-7-04", "state": "merged" if n < 91 else "branch", "words": "x",
                 "disposition": "Not this design's \u2014 " + ("answered in [[ACME-7-02]] design.md" if n % 2 else "the interface it attacks is not built by this design: [[ACME-7-04]] builds it (specification.md [U02])")} for n in range(8, 94)]
        nowhere = [{"ref": REFS % n, "title": "t", "place": "specification.md, Out of scope", "words": "No clerk sees a refund.", "disposition": "Not this design's \u2014 does not arise: \u201cNo clerk sees a refund.\u201d (specification.md, Out of scope)"} for n in range(94, 98)]
        left = [{"ref": REFS % n, "title": "t", "key": None, "verdict": "does not hold", "answer": "this design", "why": "the request is built here", "said": True} for n in (98, 99, 100)]
        for name, rows in (("held", held), ("nowhere", nowhere), ("left", left)):
            put("judged/%s.json" % name, rows)
        proposal = lambda n, kind="mitigated": {"answers": REFS % n, "title": "What is done about %d" % n, "where": {"components": ["shop-api"], "contract": None, "interface": "1"}, "proposed": kind, "rule": "Rule %d holds." % n if kind == "mitigated" else None,
                                               "lands_in": "x", "test": "Sends the `request of number %d` twice, then once more with another key, and reads what the ledger holds after it" % n, "return_reason": "nobody names who may do %d" % n}
        candidate = lambda n: dict({k: v for k, v in proposal(n).items() if k != "answers"}, name="Candidate %d" % n, rank=str(n), threat={"attacker": "a clerk", "action": "does it", "asset": "a refund" if n != 3 else None}, cwe="CWE-20", title="New %d" % n)
        put("proposals.json", {"agent": "design-threat-modeler", "answers": [proposal(n) for n in (2, 7, 98, 99, 100)] + [proposal(102, "returned")], "candidates": [candidate(n) for n in range(1, 5)]})
        all_ = ("--proposals", at("proposals.json"), "--judged", os.path.join(root, "judged"))

        got = call("record", *all_, "--settled", "--listed")
        check_("what the check settled is one flag", (got[0], got[1]["status"], got[1]["settled"], got[1]["by_itself"], got[1]["series"], "entries" in got[1]), (0, "written", 83, 3, "[DT#1] to [DT#91]", False))
        check_("the walk is listed", b"\n- Walk: listed\n" in raw("_design-session.md"))
        check_("a line by itself says what the check said", ("- By itself: %s \u2014 does not hold, this design: the request is built here\n" % (REFS % 98)).encode() in raw("_design-session.md"))
        stood = raw("_design-session.md")
        check_("the same call again changes nothing", (call("record", *all_, "--settled", "--listed")[1]["status"], raw("_design-session.md") == stood), ("nothing to write", True))
        second = [{"for": [REFS % n for n in (91, 92, 93)], "take": "held"}, {"for": [REFS % n for n in range(94, 97)], "take": "nowhere"}, {"for": REFS % 97, "take": "by-itself", "as": "ruled out here"},
                  {"for": [REFS % 98, REFS % 99], "take": "by-itself", "as": "to be answered here"}]
        stood = raw("design.md")
        check_("the answers of part 6", (answers(*second, flags=all_ + ("--listed",))[1]["series"], raw("design.md") == stood), ("[DT#1] to [DT#97]", True))
        check_("a line is kept for a later session", [("- By itself: %s \u2014 %s\n" % x).encode() in raw("_design-session.md") for x in (
            (REFS % 97, "ruled out here: \u201cNo clerk sees a refund.\u201d (specification.md, Out of scope)"), (REFS % 98, "to be answered here: the request is built here"))], [True, True])
        stood = raw("_design-session.md")
        got = answers(*second[:2], flags=all_ + ("--listed",))  # the session was cut off here, and the run does not know what it had said
        check_("a resume that says it again", (got[1]["status"], len(got[1]["already"]), raw("_design-session.md") == stood), ("nothing to write", 6, True))
        third = [{"for": REFS % 98, "take": "answer"}, {"for": REFS % 99, "take": "answer", "rule": "The Dev's own Rule.", "test": "Reads the ledger \u2014 [TC04]", "where": {"interface": 2}}, {"for": REFS % 100, "take": "return", "title": "What is done about 100"},
                 {"for": REFS % 102, "take": "return", "reason": "the Dev's\nown reason"}, {"for": REFS % 103, "take": "designed", "key": "[[ACME-7-05]]"}, {"for": REFS % 104, "take": "not-built", "by": "the bank's own page"},
                 {"for": REFS % 97, "take": "nowhere"}, {"for": "Candidate 1", "take": "answer"}, {"for": "Candidate 2", "take": "return"}, {"for": "Candidate 3", "take": "answer", "threat": {"asset": "the ledger"}}, {"for": "Candidate 4", "take": "drop"},
                 {"for": "Own threat 1", "take": "answer", "title": "A clerk's own refund", "rule": "Nobody refunds an own order.", "test": "Own order", "where": {"components": ["shop-web", "shop-api"], "interface": "POST /refunds"},
                  "threat": {"attacker": "a clerk", "action": "refunds an own order", "asset": "the till"}, "cwe": "CWE-284"},
                 {"for": REFS % 2, "take": "answer"}, {"for": REFS % 7, "take": "answer"}, {"for": REFS % 4, "take": "answer", "title": "A refund sent twice, by the page too", "rule": "One refund per key, whoever sends it.", "test": "Two refunds with one key",
                                                                                       "where": {"components": ["shop-web", "shop-api"], "interface": 1}, "supersedes": "[DT#4]", "why": "the page sends it as well"}]
        got = answers(*third, flags=all_)
        check_("the walk", (got[0], got[1]["series"], got[1].get("dropped")), (0, "[DT#1] to [DT#109]", 1))
        check_("an earlier Rule is named for the run to replace", got[1]["replaces"], [{"id": "[DT#4]", "rule": "One refund per key.", "test": "Two refunds with one key"}])
        check_("the walk is no longer only listed", b"- Walk:" in raw("_design-session.md"), False)
        # the entry of [TH#40] goes: a correction at the play-back
        number = {REFS % n: n + 1 for n in range(8, 98)}
        text = raw("design.md").decode().replace("POST /refunds keeps [DT#4]'s Rule", "POST /refunds keeps [DT#4]'s Rule, [DT#41]'s, [DT#99]'s ([DT#108] to [DT#109])")
        put("design.md", text)
        got = call("withdraw", "--list", put("list.json", [{"for": REFS % 40}]))
        check_("an entry in the middle goes", (got[1]["removed"], got[1]["moved"]["[DT#42]"], got[1]["moved"]["[DT#109]"], len(got[1]["moved"]), got[1]["still_named"]), (["[DT#41]"], "[DT#41]", "[DT#108]", 68, {"design.md": [9]}))
        check_("what names a later one moves with it, and another folder's does not", raw("design.md").decode().count("[DT#98]'s ([DT#107] to [DT#108])") == 1 and raw("design.md").decode().endswith(below))
        check_("said again, it finds none", why(call("withdraw", "--list", put("list.json", [{"for": REFS % 40}])))[0][:31], "no entry stands under that name")
        check_("the walk ends", (call("record", "--finished")[0], b"\n- Walk: finished\n" in raw("_design-session.md")), (0, True))

        # the same answers, as today's text has a run type them
        ours = "Not this design's \u2014 "
        rows = old[:1] + [(2, "Who may refund", REFS % 2, where(2), "as " + REFS % 2, cwe(2), "Mitigated \u2014 Rule: Rule 2 holds.", "Sends the `request of number 2` twice, then once more with another \u2026")] + old[2:3]
        rows += [old[3] + ("superseded by [DT#108] \u2014 the page sends it as well",)] + old[4:]
        rows += [(7, "Who sees the ledger", REFS % 7, where(7), "as " + REFS % 7, cwe(7), "Mitigated \u2014 Rule: Rule 7 holds.", "Sends the `request of number 7` twice, then once more with another \u2026"),
                 (8, "The export is signed", REFS % 101, where(101), "as " + REFS % 101, cwe(101), "Mitigated \u2014 Rule: The export is signed.", "An export with a wrong signature")]
        ids = lambda n: "[TH#%d] at %s" % (n, where(n).split(";")[0])
        for n in range(8, 98):
            if n == 40:
                continue
            says = ("%s: answered in [[ACME-7-02]]'s design" % ids(n), ours + "answered in [[ACME-7-02]] design.md") if n % 2 else ("%s: built by [[ACME-7-04]]" % ids(n), ours + "the interface it attacks is not built by this design: [[ACME-7-04]] builds it (specification.md [U02])")
            if n > 93:
                says = "%s: does not arise here" % ids(n), ours + "does not arise: \u201cNo clerk sees a refund.\u201d (specification.md, Out of scope)"
            if n < 97:
                rows.append((n + 1 - (n > 40), says[0], REFS % n, where(n), "as " + REFS % n, cwe(n), says[1]))
        first = "shop-api; interface POST /refunds"
        words = "Sends the `request of number %d` twice, then once more with another \u2026"
        rows += [(97, "What is done about 98", REFS % 98, first, "as " + REFS % 98, cwe(98), "Mitigated \u2014 Rule: Rule 98 holds.", words % 98),
                 (98, "What is done about 99", REFS % 99, "shop-api; interface GET /refunds/{id}", "as " + REFS % 99, cwe(99), "Mitigated \u2014 Rule: The Dev's own Rule.", "Reads the ledger \u2014 [TC04]"),
                 (99, "What is done about 100", REFS % 100, first, "as " + REFS % 100, cwe(100), "Returned to the architect \u2014 nobody names who may do 100"),
                 (100, "What is done about 102", REFS % 102, first, "as " + REFS % 102, cwe(102), "Returned to the architect \u2014 the Dev's own reason"),
                 (101, "[TH#103] at shop-api: answered in [[ACME-7-05]]'s design", REFS % 103, where(103), "as " + REFS % 103, cwe(103), ours + "answered in [[ACME-7-05]] design.md"),
                 (102, "[TH#104] at shop-api: not built by this design", REFS % 104, where(104), "as " + REFS % 104, cwe(104), ours + "the interface it attacks is not built by this design: the bank's own page"),
                 (103, "[TH#97] at shop-api: does not arise here", REFS % 97, where(97), "as " + REFS % 97, cwe(97), ours + "does not arise: \u201cNo clerk sees a refund.\u201d (specification.md, Out of scope)"),
                 (104, "New 1", D, first, "attacker: a clerk; action: does it; asset: a refund", link(20), "Mitigated \u2014 Rule: Rule 1 holds.", words % 1),
                 (105, "New 2", D, first, "attacker: a clerk; action: does it; asset: a refund", link(20), "Returned to the architect \u2014 nobody names who may do 2"),
                 (106, "New 3", D, first, "attacker: a clerk; action: does it; asset: the ledger", link(20), "Mitigated \u2014 Rule: Rule 3 holds.", words % 3),
                 (107, "A clerk's own refund", D, "shop-web, shop-api; interface POST /refunds", "attacker: a clerk; action: refunds an own order; asset: the till", link(284), "Mitigated \u2014 Rule: Nobody refunds an own order.", "Own order"),
                 (108, "A refund sent twice, by the page too", REFS % 4, "shop-web, shop-api; interface POST /refunds", "as " + REFS % 4, cwe(4), "Mitigated \u2014 Rule: One refund per key, whoever sends it.", "Two refunds with one key")]
        want = section(rows) + "\n"
        stood = raw("design.md"), raw("_design-session.md")
        got = call("write", "--to", at("section.md"))
        made = raw("section.md").decode()
        was = [{"id": "[DT#%d]" % n, "field": f, "was": x} for n, back in ((2, "no role is named"), (7, "nobody says who")) for f, x in (("Disposition", "Returned to the architect \u2014 " + back), ("Test", D))]
        cut = lambda text: re.split(r"(?m)^(?=### )", text)
        check_("as many entries", len(cut(made)), 109)
        for a, b in zip(cut(made), cut(want)):
            check_("entry by entry: " + b.split("\n")[0], a, b)
        check_("for the play-back alone", (got[1], (raw("design.md"), raw("_design-session.md")) == stood), ({"status": "written", "to": at("section.md"), "entries": 108, "live": 106, "changed": was}, True))
        check_("a file somebody typed after today's text is read as the same entries", {n: e.values() for n, e in entries(want, "x")[0].items()} == {n: e.values() for n, e in entries(made, "x")[0].items()})
        outer = raw("design.md").decode().partition("## Threat review\n\n")
        got = call("write")
        now = raw("design.md").decode()
        check_("the section is in the design", (got[1]["status"], now == outer[0] + want + below), ("written", True))
        said = raw("_design-session.md").decode()
        check_("a record keeps its first line alone", (re.findall(r"(?m)^  - .*", said), len(re.findall(r"(?m)^- Disposed: ", said))), (["  - Where: shop-api; interface POST /refunds", "  - Threat: attacker: a clerk; action: does it; asset: a refund"], 104))
        check_("outside the block nothing is touched but the ids that moved", said.startswith(before + head) and said.endswith(after))
        check_("written twice is written once", (call("write")[1]["status"], raw("design.md").decode() == now), ("nothing to write", True))
        check_("a walk that goes on after the write", (answers(*third[:-1], flags=all_)[1]["status"], answers(third[-1], flags=all_)[1]["status"]), ("nothing to write", "nothing to write"))
        got = call("withdraw", "--list", put("list.json", [{"for": "[DT#1]", "why": REFS % 1 + " is no longer a deferred threat of this design \u2014 withdrawn"}]))
        check_("a bound entry stays, with its line", (got[1], "- **Test:** One refund per order\n- **Withdrawn:** [[ACME-7]] [TH#1] is no longer a deferred threat of this design \u2014 withdrawn\n\n### [DT#2]" in raw("design.md").decode()), ({"status": "written", "withdrawn": ["[DT#1]"]}, True))
        put("applicable.txt", "".join(REFS % n + " \u2014 deferred \u2014 T \u2014 Where: x\n" for n in range(1, 106)) + REFS % 200 + " \u2014 accepted \u2014 T\n")
        got = call("check", "--applicable", at("applicable.txt"), "--proposals", at("proposals.json"), "--key", "ACME-7-03", "--prd", "ACME-7")
        check_("part 13's line", got[1]["line"], "Threat review: reviewed \u2014 108 entries: 10 mitigated, 92 not this design's, 3 returned, 3 withdrawn; 98 of 105 deferred threats answered; 4 proposed")
        check_("each returned entry, for the architect", (len(got[1]["returned"]), got[1]["returned"][0]), (3, "Threat review: returned to the architect \u2014 ### [DT#99]: What is done about 100 \u2014 - **Disposition:** Returned to the architect \u2014 nobody names who may do 100 \u2014 /product-workflows:create-ard ACME-7"))
        check_("what no answer stands for", (got[1]["unanswered"], got[1]["dropped"], got[1]["lost"]), ([REFS % n for n in (1, 5, 6, 40, 105)], ["Candidate 4 (New 4)"], []))
        check_("nothing is left beside them", sorted(os.listdir(folder)), ["_design-session.md", "design.md"])

        # ---- small ones
        MODEL = "## Threats\n\n" + "".join("### [TH#%d]: T%d\n\n- **Where:** %s\n- **CWE:** %s\n\n" % x for x in ((1, 1, "api, bank", link(20)), (2, 2, "bank; contract ard.md [AD#9]", "CWE-20"), (3, 3, "api", D), (3, 4, "web", D), (4, 5, "api", D)))
        SESSION = "# S\n\n## Threat review\n\n- Interfaces:\n  1. POST /pay \u2014 boundary: yes \u2014 x\n- Walk: listed\n"
        BRIEF = "Target: none\nComponent set: api \u2014 a\n  web \u2014 b\nContracts: ard.md [AD#2] | a -> b | http | live\n"
        DESIGN = "---\nkey: ACME-7-03\n---\n# D\n\n## Test strategy\n\n- One.\n"

        def world(session=SESSION, design=DESIGN, prior=None, brief=BRIEF, model=MODEL):
            for name in os.listdir(folder):
                os.unlink(os.path.join(folder, name))
            put("_design-session.md", session)
            put("threat-model.md", model)
            put("brief.txt", brief)
            put("design.md", design) if design is not None else None
            put("prior.md", prior) if prior else os.path.exists(at("prior.md")) and os.unlink(at("prior.md"))

        T = lambda n: REFS % n
        good = {"for": T(1), "take": "answer", "title": "T", "rule": "R.", "test": "One"}

        def refused(name, item, says, **more):
            world(**more)
            stood = raw("_design-session.md")
            got = why(answers(item, good) if item is not good else answers(item))
            check_(name, (len(got) == 1 and re.search(says, str(got[0])) is not None or got, raw("_design-session.md") == stood), (True, True))
        lone = lambda **more: dict({"for": T(4), "take": "answer", "title": "T", "rule": "R.", "test": "One"}, **more)
        refused("no Rule", {k: v for k, v in lone().items() if k != "rule"}, "gives its Rule: give `rule`")
        refused("no Test", {k: v for k, v in lone().items() if k != "test"}, "gives its Test: give `test`")
        refused("a dash is no Test", lone(test=D), "gives its Test")
        refused("no title", {k: v for k, v in lone().items() if k != "title"}, "give `title`")
        refused("a Test on a returned one", {"for": T(4), "take": "return", "title": "T", "reason": "x", "test": "One"}, "`test` is nothing that `return` takes")
        refused("no reason", {"for": T(4), "take": "return", "title": "T"}, "give `reason`")
        refused("an id outside the set", lone(where={"components": ["api", "bank"]}), "`bank` is no id")
        refused("a contract outside them", lone(where={"contract": "ard.md [AD#9]"}), "is no pair")
        refused("an interface outside them", lone(where={"interface": 2}), "is no number")
        refused("a Where of another shape", lone(where={"component": ["api"]}), "is not \\{components")
        refused("a Where that names nothing here", {"for": T(2), "take": "designed", "key": "ACME-7-02"}, "names no component")
        refused("the target is left out", lone(where={"components": ["web"]}), "leaves out the Epic's target", brief=BRIEF.replace("none", "api"))
        refused("a threat no model holds", {"for": T(9), "take": "designed", "key": "ACME-7-02"}, "no model given")
        refused("a key that is none", {"for": T(4), "take": "designed", "key": "ACME"}, "is not the key")
        refused("nobody builds it", {"for": T(4), "take": "not-built"}, "`by` is missing")
        refused("no why", {"for": T(4), "take": "does-not-arise", "why": " \n"}, "`why` is missing")
        refused("a take that is none", {"for": T(4), "take": "accept"}, "its `take` is none of")
        refused("a threat of a model is not dropped", {"for": T(4), "take": "drop"}, "never dropped")
        refused("a model's Threat is not written", lone(threat={"asset": "x"}), "cited and not written")
        refused("nor its CWE", lone(cwe="CWE-9"), "keeps its CWE")
        refused("held.json does not hold it", {"for": T(4), "take": "held"}, "held.json does not")
        refused("nowhere.json does not", {"for": T(4), "take": "nowhere"}, "neither nowhere.json")
        refused("an answer for two", dict(good), "answers it twice")
        refused("two threats under one id", {"for": T(3), "take": "designed", "key": "ACME-7-02"}, "two threats of the model")
        refused("a candidate nobody proposed", dict(lone(), **{"for": "Candidate 1"}), "no --proposals file")
        refused("a threat of one's own without a title", {"for": "Own threat 1", "take": "drop"}, "needs its title")
        refused("nor without an asset", {"for": "Own threat 1", "take": "answer", "title": "T", "rule": "R", "test": "One", "where": {"components": ["api"]}, "threat": {"attacker": "a", "action": "b"}}, "lacks asset")
        refused("a name that is none", dict(lone(), **{"for": "TH#4"}), "none of the names")
        refused("no text", lone(rule=["R"]), "`rule` is no text")
        refused("a CWE that is none", {"for": "Own threat 1", "take": "answer", "title": "T", "rule": "R", "test": "One", "where": {"components": ["api"]}, "threat": {"attacker": "a", "action": "b", "asset": "c"}, "cwe": "20"}, "`cwe` is not")
        refused("why with nothing superseded", lone(why="x"), "goes with `supersedes`")
        refused("what is not bound is not superseded", lone(supersedes="[DT#1]", why="x"), "names no entry the default branch holds")
        refused("a line by itself of another kind", {"for": T(4), "take": "by-itself", "as": "later", "reason": "x"}, "its `as` one of")

        world()
        got = answers(dict(good, **{"for": "Own threat 1", "threat": {"attacker": "a", "action": "b", "asset": "c\n- **Withdrawn:** x"}, "where": {"components": ["api"]}}))
        check_("no value opens a line of its own", "  - **Threat:** attacker: a; action: b; asset: c - **Withdrawn:** x\n" in raw("_design-session.md").decode())
        world()
        answers(good)
        stood = raw("_design-session.md")
        check_("another answer is not taken in silence", (why(answers(dict(good, rule="Q.")))[0][:53], raw("_design-session.md") == stood), ("it is recorded already, as [DT#1], `Mitigated \u2014 Rule:", True))
        got = answers(dict(good, rule="Q.", again=True, where={"components": ["web"]}))
        check_("but where the Dev answered anew, under its id", (got[1]["entries"][0]["id"], got[1]["replaces"], raw("_design-session.md").count(b"Disposed:")), ("[DT#1]", [{"id": "[DT#1]", "rule": "R.", "test": "One"}], 1))
        check_("no design is needed for that", (world(design=None), answers(good)[1]["status"])[1], "written")
        check_("but for the section it is", call("write"), (2, "threat-entries: not run (design.md is not there)"))
        check_("--to needs none", call("write", "--to", at("section.md"))[1]["entries"], 1)
        check_("a correction before there is a design", (answers({"for": T(4), "take": "designed", "key": "ACME-7-02"})[0], call("withdraw", "--list", put("list.json", [{"for": T(1)}]))[1]), (0, {"status": "written", "removed": ["[DT#1]"], "moved": {"[DT#2]": "[DT#1]"}}))
        put("design.md", DESIGN)
        check_("nothing else is there yet", (call("write")[1]["status"], raw("design.md").decode()), ("written", DESIGN + "\n" + section([(1, "[TH#4] at api: answered in [[ACME-7-02]]'s design", T(4), "api; interface " + D, "as " + T(4), D, "Not this design's \u2014 answered in [[ACME-7-02]] design.md")])))
        world()
        two = [{"for": T(3), "take": "designed", "key": "ACME-7-02", "title": x, "where": {"components": [y]}} for x, y in (("The first", "api"), ("The other", "web"))]
        check_("two threats under one id are told apart by their titles", (len(answers(*two)[1]["entries"]), answers(*two)[1]["already"]), (2, [T(3), T(3)]))
        world(session=SESSION + "- By itself: %s \u2014 ruled out here: \u201cwords\u201d (ard.md [AD#2])\n" % T(1))
        got = answers({"for": T(1), "take": "nowhere"})
        check_("a line a session kept is enough", (got[1]["entries"][0]["disposition"], b"By itself" in raw("_design-session.md")), ("Not this design's \u2014 does not arise: \u201cwords\u201d (ard.md [AD#2])", False))
        got = answers({"for": T(1), "take": "answer", "rule": "R.", "test": "One", "title": "Here", "again": True})
        check_("a title of this script's own does not outlive its answer", got[1]["entries"][0]["title"], "Here")
        answers({"for": T(1), "take": "designed", "key": "ACME-7-02", "again": True, "title": "api: answered in [[ACME-7-02]]'s design"})
        check_("and a new one is asked for", "give `title`" in why(answers({"for": T(1), "take": "return", "reason": "x", "again": True}))[0])

        bound = section([(1, "Keeps it", T(1), "api; interface " + D, "as " + T(1), link(20), "Mitigated \u2014 Rule: Old.", "One"), (2, "api: answered in [[ACME-7-02]]'s design", T(4), "api; interface " + D, "as " + T(4), D, "Not this design's \u2014 answered in [[ACME-7-02]] design.md")])
        for name, item, says in (("Where", dict({k: v for k, v in good.items() if k != "title"}, where={"components": ["web"]}), "leave `where` out"), ("title", good, "leave `title` out")):
            world(design=DESIGN + "\n" + bound, prior=DESIGN + "\n" + bound)
            check_("a bound entry keeps its " + name, why(answers(item))[0].count(says), 1)
        world(design=DESIGN + "\n" + bound, prior=DESIGN + "\n" + bound)
        got = answers({"for": T(4), "take": "answer", "rule": "R.", "test": "One", "title": "Now here"}, {"for": T(1), "take": "answer", "rule": "New.", "test": "One"})
        check_("put again, it keeps its id", [(e["id"], e["title"]) for e in got[1]["entries"]], [("[DT#2]", "Now here"), ("[DT#1]", "Keeps it")])
        call("write")
        check_("and changes its two lines alone", raw("design.md").decode(), DESIGN + "\n" + bound.replace("Rule: Old.", "Rule: New.").replace("### [DT#2]: api: answered in [[ACME-7-02]]'s design", "### [DT#2]: Now here").replace("Not this design's \u2014 answered in [[ACME-7-02]] design.md\n- **Test:** " + D, "Mitigated \u2014 Rule: R.\n- **Test:** One"))
        check_("a bound entry is not named by a title it has not", why(answers({"for": "[DT#1]: Another", "take": "return", "reason": "x"})), ["no entry stands under that id and title"])
        check_("it is answered by its id too", answers({"for": "[DT#1]", "take": "return", "reason": "x", "again": True})[1]["entries"][0]["disposition"], "Returned to the architect \u2014 x")
        check_("a bound entry gives its reason", why(call("withdraw", "--list", put("list.json", [{"for": "[DT#2]"}])))[0][:16], "`why` is missing")
        check_("and waits for what is not written", why(call("withdraw", "--list", put("list.json", [{"for": "[DT#1]", "why": "x"}])))[0][-13:], "`write` first")
        put("design.md", DESIGN)
        check_("a held entry is never lost", (call("write")[0], raw("design.md").decode().count("### [DT#")), (0, 2))
        world(design=DESIGN + "\n" + bound)
        check_("the id of one that is not bound can move", ["name it with its title" in why(x)[0] for x in (answers({"for": "[DT#1]", "take": "return", "reason": "x"}), call("withdraw", "--list", put("list.json", [{"for": "[DT#1]"}])))], [True, True])
        got = call("withdraw", "--list", put("list.json", [{"for": "[DT#1]: Keeps it"}]))
        check_("with it, it goes", (got[1]["moved"], raw("design.md").decode().count("### [DT#1]: api: answered")), ({"[DT#2]": "[DT#1]"}, 1))

        world(design=DESIGN + "\n" + bound, prior=DESIGN + "\n" + bound)
        answers({"for": T(1), "take": "return", "reason": "x"}, {"for": "Own threat 1", "take": "drop", "title": "O", "where": {"components": ["api"]}}, {"for": T(3), "take": "designed", "key": "ACME-7-02", "title": "One", "where": {"components": ["api"]}},
                {"for": T(3), "take": "designed", "key": "ACME-7-02", "title": "Two", "where": {"components": ["api"]}}, {"for": T(2), "take": "designed", "key": "ACME-7-02", "where": {"components": ["web"]}})
        got = call("withdraw", "--list", put("list.json", [{"for": T(1), "record": True}, {"for": T(3), "record": True}]))
        check_("a record is set aside, with what stands nowhere else", (got[1], [r.subject for r in Block(File(root, at("_design-session.md"))).records], raw("design.md").decode() == DESIGN + "\n" + bound),
               ({"status": "written", "set_aside": 3, "removed": ["[DT#3]", "[DT#4]"], "moved": {"[DT#5]": "[DT#3]"}}, ["Own threat 1 (O)", T(2)], True))
        check_("one no record names", why(call("withdraw", "--list", put("list.json", [{"for": T(1), "record": True}]))), ["no record names it"])
        put("_design-session.md", "# S\n")
        check_("a kept section is counted with no session block", call("check", "--prd", "ACME-7")[1]["line"][:50], "Threat review: reviewed \u2014 2 entries: 1 mitigated, ")

        both = lambda text, **more: world(design=DESIGN + "\n" + text, prior=DESIGN + "\n" + text, **more)
        both(bound.replace("Rule: Old.\n", "Rule: Old,\n  and wrapped.\n"))
        answers({"for": T(1), "take": "return", "reason": "x"})
        call("write")
        check_("a value somebody wrapped goes whole", "- **Disposition:** Returned to the architect \u2014 x\n- **Test:** \u2014\n" in raw("design.md").decode())
        both(bound.replace("- **CWE:** %s\n" % link(20), ""))
        check_("an entry that lacks a field is put right first", why(answers({"for": T(1), "take": "return", "reason": "x"})), ["[DT#1] does not hold its CWE exactly once: put that right first"])
        both(bound + "\n" + by_hand(3, "New here", D, "api; interface " + D, "attacker: a; action: b; asset: c", D, "Mitigated \u2014 Rule: Q.", "One"))
        new = {"for": "[DT#3]", "take": "answer", "title": "New, elsewhere", "rule": "Q.", "test": "One", "where": {"components": ["web"]}, "threat": {"attacker": "a", "action": "b", "asset": "c"}, "supersedes": "[DT#3]", "why": "it moved"}
        got = [answers(new)[1], answers(new)[1]]
        check_("a new threat's entry superseded, and said again", ([e["id"] for e in got[0]["entries"]], got[1]["status"], got[1]["already"], "- Disposed: [DT#4] \u2014 [DT#4]\n" in raw("_design-session.md").decode()), (["[DT#4]"], "nothing to write", ["[DT#3]"], True))
        call("write")
        check_("said once more behind the write", (answers(new)[1]["status"], "- **Withdrawn:** superseded by [DT#4] \u2014 it moved" in raw("design.md").decode()), ("nothing to write", True))
        check_("what supersedes is not taken out", "superseded by it" in why(call("withdraw", "--list", put("list.json", [{"for": "[DT#4]: New, elsewhere"}])))[0])
        check_("what is withdrawn is not answered", why(answers({"for": "[DT#3]", "take": "return", "reason": "x"})), ["[DT#3] is withdrawn, and what is withdrawn is not answered again"])
        check_("nor superseded once more", "withdrawn already" in why(call("withdraw", "--list", put("list.json", [{"for": "[DT#3]", "why": "x"}])))[0])
        row = lambda n, th: by_hand(n, "E%d" % n, T(th), "api; interface " + D, "as " + T(th), D, "Returned to the architect \u2014 r%d" % n)
        mixed = lambda *rows: DESIGN + "\nIt keeps [DT#4], as [[ACME-7-03]] design.md [DT#4] does.\n\n## Threat review\n\n- **Models read:** [[ACME-7]] threat-model.md\n\n" + "\n".join(rows)
        world(design=mixed(row(1, 1), row(2, 2), row(3, 4), row(4, 5)), prior=mixed(row(1, 1), row(3, 4)))
        got = call("withdraw", "--list", put("list.json", [{"for": T(2)}]))
        check_("a bound entry keeps its id where the series closes", (got[1]["moved"], raw("design.md").decode()), ({"[DT#4]": "[DT#2]"}, mixed(row(1, 1), row(4, 5).replace("[DT#4]", "[DT#2]"), row(3, 4)).replace("keeps [DT#4]", "keeps [DT#2]").replace("[[ACME-7-03]] design.md [DT#4]", "[[ACME-7-03]] design.md [DT#2]")))
        world(design=DESIGN + "\n## Pieces\n\nOne.\n\n## Zed\n\nTwo.\n")
        answers(good)
        call("write")
        check_("behind the pieces", [x for x in raw("design.md").decode().split("\n") if x.startswith("## ")], ["## Test strategy", "## Pieces", "## Threat review", "## Zed"])
        world(model=MODEL + "## Not considered\n\n### [TH#1]: No\n\n- **Where:** x\n", brief=BRIEF.replace("none", "web"))
        check_("what stands under another heading is no threat of the model, and the target is among the ids", (answers({k: v for k, v in good.items()})[0], "  - **Where:** api, web; interface " + D in raw("_design-session.md").decode()), (0, True))
        world(model=MODEL.replace("- **CWE:** %s\n" % link(20), "- **CWE:** %s\n- **CWE:** %s\n" % (link(20), link(21))))
        answers(good)
        check_("a CWE given twice is none", "  - **CWE:** %s\n" % D in raw("_design-session.md").decode())
        world()
        answers(dict(good, rule="a\r\nb\u2028c\x07d"))
        check_("each line end is one space", "Rule: a b c d\n" in raw("_design-session.md").decode())
        for name, says, want_ in (("reopened", "reopened", True), ("finished", "finished", True), ("none", None, False)):
            world(session=SESSION.replace("- Walk: listed\n", "- Walk: %s\n" % says if says else ""))
            answers(good, flags=("--listed",))
            check_("a walk that is " + name, (("- Walk: %s\n" % says) in raw("_design-session.md").decode(), b"- Walk: listed\n" in raw("_design-session.md")), (want_, not want_))
        world()
        put("judged/held.json", [{"ref": T(1), "title": "t", "key": "ACME-7-02", "state": "merged", "disposition": "Not this design's \u2014 answered in [[ACME-7-02]] design.md"}, {"ref": T(4), "title": "t", "key": "ACME-7-02", "state": "branch", "disposition": "Accepted \u2014 x"}])
        put("judged/left.json", [])
        one = ("--judged", os.path.join(root, "judged"))
        check_("a Disposition of none of the three forms", why(answers({"for": T(4), "take": "held"}, flags=one)), ["its Disposition would be in none of the three forms design-format section 15 gives"])
        answers(good, lone())
        check_("what the Dev answered is not settled over", (call("record", *one, "--settled")[1], raw("_design-session.md").count(b"Disposed:")), ({"status": "nothing to write", "series": "[DT#1] to [DT#2]", "otherwise": [T(1)]}, 2))
        check_("but it is where that answer holds no more", answers({"for": T(1), "take": "held", "again": True}, flags=one)[1]["entries"][0]["disposition"], "Not this design's \u2014 answered in [[ACME-7-02]] design.md")
        check_("and is named no longer", "otherwise" in call("record", *one, "--settled")[1], False)
        own = {"for": "Own threat 1", "title": "O", "where": {"components": ["api"]}, "threat": {"attacker": "a", "action": "b", "asset": "c"}}
        answers(dict(own, take="answer", rule="R", test="One"))
        check_("an entry is not dropped", "take that entry out" in why(answers(dict(own, take="drop", threat=own["threat"])))[0])
        os.chmod(at("_design-session.md"), 0o640)
        call("record", "--finished")
        check_("a file keeps its mode", os.stat(at("_design-session.md")).st_mode & 0o777, 0o640)

        # ---- whose an id is
        five = "\n".join([row(1, 1), row(2, 2), row(3, 4), row(4, 5), by_hand(5, "Five", D, "api; interface " + D, "attacker: a; action: b; asset: c", D, "Mitigated \u2014 Rule: As [DT#4] does.", "One")])
        theirs = ["- [[ACME-7-01]] design.md, Threat review: [DT#4] answers it.", "- ACME-7-01-design.md [DT#4]", "- specifications/PRD-ACME-7-shop/EPIC-ACME-7-01-orders/design.md [DT#5]", "| [[ACME-7-01]] | [DT#4] |", "- ACME-7-01's [DT#4]",
                  "- [[ACME-7-01]] design.md: [DT#4] and [DT#5]", "- ACME-9 has [DT#4]", "- ../orders/design.md [DT#5]", "- [[ACME-7-01]] design.md [DT#4], [DT#5]", "- [[OTHER-1]] keeps [DT#4]", "### [DT#4]: as [[ACME-7-01]] has it"]
        ours = ["- [DT#4] waits.", "- [[ACME-7-03]] design.md [DT#4] and [DT#5]", "- EPIC-ACME-7-03-refunds/design.md [DT#4]", "- [[ACME-7]] [TH#4] is met by [DT#4]", "- [[ACME-7]] ard.md [AD#4] binds [DT#5]", "- CWE-79, by UTF-8: [DT#4]"]
        certain = "- [[ACME-7-01]] design.md [DT#4] is theirs"
        lines = "\n".join([*theirs, *ours, certain, "It named [DT#3].", "```", "x [DT#4]", "```", "### [DT#4]: a heading of a page, and no entry"])
        world(session="# S\n\n" + lines + "\n\n" + SESSION[5:] + "- Disposed: Candidate 1 (As ACME-7-01 has it, [DT#4]) \u2014 [DT#5]\n- note: ACME-7-01 has [DT#5]\n", design=DESIGN + "\n" + lines + "\n\n## Threat review\n\n- **Models read:** x\n\n" + five)
        got = call("withdraw", "--list", put("list.json", [{"for": T(4)}]))
        after_ = raw("design.md").decode().partition("- One.\n\n")[2].split("\n"), raw("_design-session.md").decode()[5:].split("\n")
        check_("what names another folder stays, whichever way it does", [x[:len(theirs)] for x in after_], [theirs, theirs])
        moved_ = [x.replace("[DT#4]", "[DT#3]").replace("[DT#5]", "[DT#4]") for x in ours]
        check_("what names none moves", [x[len(theirs):len(theirs) + len(ours)] for x in after_], [moved_, moved_])
        check_("and so do the lines of this script's own", ["- Disposed: Candidate 1 (As ACME-7-01 has it, [DT#4]) \u2014 [DT#4]" in after_[1], "### [DT#4]: Five" in after_[0], "- **Disposition:** Mitigated \u2014 Rule: As [DT#3] does." in after_[0]], [True] * 3)
        n = len(theirs)
        code = n + len(ours) + 4
        check_("the lines left are named, but for one that is another's for certain", got[1]["look_at"], {"design.md": [9 + x for x in [*range(1, n + 1), code]], "_design-session.md": [2 + x for x in [*range(1, n + 1), code]] + [2 + code + 3 + 7]})
        check_("those an id moved in are named, for the run to look", got[1]["followed"], {"design.md": [9 + n + x for x in range(1, len(ours) + 1)] + [9 + code + 2], "_design-session.md": [2 + n + x for x in range(1, len(ours) + 1)] + [2 + code + 2]})
        check_("and so is one that names the entry that went", got[1]["still_named"], {"design.md": [9 + code - 2], "_design-session.md": [2 + code - 2]})
        check_("a heading of a page that opens like an entry's moves as any line does", after_[0][code + 1], "### [DT#3]: a heading of a page, and no entry")

        # ---- two files of two states
        three = "\n## Threat review\n\n- **Models read:** x\n\n" + "\n".join([row(1, 1), row(2, 4), by_hand(3, "One of ours", D, "api; interface " + D, "attacker: a; action: b; asset: c", D, "Mitigated \u2014 Rule: Q.", "One"), by_hand(4, "Another", D, "api; interface " + D, "attacker: a; action: b; asset: c", D, "Mitigated \u2014 Rule: Q.", "One")])
        for name, says, how in (("a threat's", T(4) + " \u2014 [DT#1]", "that entry answers " + T(1)), ("a threat's, of none", T(4) + " \u2014 [DT#3]", "that entry answers no model's threat"), ("a candidate's", "Candidate 1 (One of ours) \u2014 [DT#2]", "that entry answers " + T(4)),
                                ("a candidate's, of another", "Candidate 1 (One of ours) \u2014 [DT#4]", "the entry of that title is [DT#3]")):
            world(session=SESSION + "- Disposed: " + says + "\n", design=DESIGN + three)
            stood = raw("design.md"), raw("_design-session.md")
            got = [answers(good), call("write"), call("strip"), call("withdraw", "--list", put("list.json", [{"for": T(1)}]))]
            check_("a record that names another entry stops each call: " + name, ([x[0] for x in got], [how in str(x[1]) for x in got], (raw("design.md"), raw("_design-session.md")) == stood), ([2] * 4, [True] * 4, True))
            check_("and is named as lost", call("check")[1]["lost"], [says.partition(" \u2014 ")[0]])
            check_("until it is taken out", (call("withdraw", "--list", put("list.json", [{"for": says.partition(" \u2014 ")[0], "record": True}]))[1], raw("design.md") == stood[0], call("write")[0]), ({"status": "written", "set_aside": 1}, True, 0))
        world(session=SESSION + "- Disposed: Candidate 1 (Of the reply) \u2014 [DT#3]\n", design=DESIGN + three)
        check_("a title that was reworded is no other state", call("write")[0], 0)

        # ---- what a person did to the files in between
        for name, more in (("a heading and its lines", "\n### For the next review\n\nAsk Ann.\n"), ("a paragraph", "\nAsk Ann.\n"), ("another part", "\n# Appendix\n\nAsk Ann.\n"), ("a line that opens like a field, in code", "\n```\n- **Test:** Ask Ann.\n```\n")):
            world(design=DESIGN + "\n" + bound + more)
            stood = raw("design.md")
            got = why(call("withdraw", "--list", put("list.json", [{"for": T(4)}])))
            check_("what a person wrote below an entry does not go with it: " + name, (got[0].startswith("below it stands what is no line of an entry, `%s`" % next(x for x in more.split("\n") if x)), raw("design.md") == stood), (True, True))
            check_("and stays where the entry above it goes", (call("withdraw", "--list", put("list.json", [{"for": T(1)}]))[0], "Ask Ann." in raw("design.md").decode()), (0, True))
        world(design=DESIGN + "\n" + bound.replace("Rule: Old.\n", "Rule: Old,\n  and wrapped.\n"))
        check_("a wrapped value is an entry's own, and is given whole", (answers({"for": T(1), "take": "return", "reason": "x"})[1]["replaces"][0]["rule"], call("withdraw", "--list", put("list.json", [{"for": T(1)}]))[0]), ("Old, and wrapped.", 0))
        world(design=DESIGN + "\n" + bound)
        answers(good, {"for": T(4), "take": "designed", "key": "ACME-7-02"}, {"for": T(2), "take": "designed", "key": "ACME-7-02", "where": {"components": ["web"]}})
        call("write")
        put("design.md", raw("design.md").decode().replace("### [DT#1]", "### Gone\n\n### [DT#1]").partition("### Gone")[0] + raw("design.md").decode()[raw("design.md").decode().index("### [DT#2]"):])
        check_("an entry deleted by hand is said", (call("check")[1]["lost"], "nothing holds the entry [DT#1]" in call("write")[1]), ([T(1)], True))
        check_("and its record, set aside, closes the series", (call("withdraw", "--list", put("list.json", [{"for": T(1), "record": True}]))[1]["moved"], call("write")[0], sorted(entries(raw("design.md").decode(), "x")[0])), ({"[DT#2]": "[DT#1]", "[DT#3]": "[DT#2]"}, 0, [1, 2]))
        own = {"for": "Own threat 1", "take": "answer", "title": "A", "rule": "R", "test": "One", "where": {"components": ["api"]}, "threat": {"attacker": "a", "action": "b", "asset": "c"}}
        world()
        answers(own)
        check_("another title makes no second threat of the Dev's own", ("recorded already" in why(answers(dict(own, title="B")))[0], answers(dict(own, title="B", again=True))[1]["entries"][0]["id"], re.findall(r"(?m)^- Disposed: .*|^  - Title: .*", raw("_design-session.md").decode())),
               (True, "[DT#1]", ["- Disposed: Own threat 1 (A) \u2014 [DT#1]", "  - Title: B"]))
        put("_design-session.md", SESSION + "- Disposed: Own threat 1 (A) \u2014 dropped\n- Disposed: Own threat 1 (B) \u2014 dropped\n- Disposed: Candidate 2 (C) \u2014 dropped\n")
        check_("a name two records hold is asked for with its title", ("give its title behind it" in why(answers(own))[0], answers(dict(own, **{"for": "Own threat 1 (B)", "again": True}))[0]), (True, 0))
        bare_ = {x: y for x, y in own.items() if x != "title"}
        check_("a candidate is found by its record where its proposals are gone", (answers(dict(bare_, **{"for": "Candidate 2", "again": True}))[1]["entries"][0]["title"], answers(dict(bare_, **{"for": "Candidate 2 (C)"}))[1]["already"]), ("C", ["Candidate 2 (C)"]))
        world(design=DESIGN + "\n" + bound.replace("- **Disposition:** Mitigated \u2014 Rule: Old.\n", ""))
        got = call("check", "--prd", "ACME-7", "--applicable", put("applicable.txt", T(1) + "\n"))
        check_("an entry that lacks a field is named, and the others counted", (got[0], got[1]["broken"], got[1]["line"][:51], got[1]["unanswered"]), (0, ["[DT#1]: Disposition"], "Threat review: reviewed \u2014 2 entries: 0 mitigated, 1", [T(1)]))
        world(design=DESIGN + "\n" + bound + "\n```\n- **Test:** x\n```\n")
        check_("a field in a code block is none", call("check")[1]["broken"], [])
        stood, globals()["check"] = check, lambda a: {}["x"]
        try:
            got = call("check")
        finally:
            globals()["check"] = stood
        check_("an error of the script's own is no refusal", (got[0], got[1].startswith("threat-entries: not run (an error of its own, KeyError in line ")), (2, True))
        for line in ("- **Disposed:** %s \u2014 [DT#1]" % T(1), "- **Disposed**: x", "* Disposed: x", "  - Disposed: x", "- disposed: x", "- **By itself:** x", "- **Walk:** finished"):
            world(session=SESSION + line + "\n")
            check_("a line in another dress is not passed over: " + line[:14], (answers(good)[0], "is none to this script" in answers(good)[1]), (2, True))
        world(design=DESIGN + "\n```\ncode\n\n" + bound)
        check_("a code block nobody closed", "the code block that opens in line 10 of design.md is never closed" in call("write")[1])
        world()
        check_("this design's own key", why(answers({"for": T(1), "take": "designed", "key": "ACME-7-03"})), ["`key` is this design's own"])

        world(design=DESIGN + "\n" + bound)
        answers({"for": T(4), "take": "designed", "key": "ACME-7-02"})
        check_("an answer the design gives already is a record's first line", raw("_design-session.md").decode().endswith("\n- Disposed: %s \u2014 [DT#2]\n" % T(4)))

        # ---- an answer and the wording it was given over
        def both_say():
            return re.search(r"Rule: (.*)", raw("design.md").decode()).group(1), "  - **Disposition:**" in raw("_design-session.md").decode()
        older = "- Disposed: %s \u2014 [DT#1]\n  - Title: Keeps it\n" % T(1) + "".join("  - **%s:** %s\n" % x for x in (("Answers", T(1)), ("Where", "api; interface " + D), ("Threat", "as " + T(1)), ("CWE", link(20)), ("Disposition", "Mitigated \u2014 Rule: Older."), ("Test", "One")))
        for name, make in (("an older session's", lambda: world(session=SESSION + older, design=DESIGN + "\n" + bound)),
                           ("one given before a hand changed the design", lambda: (world(design=DESIGN + "\n" + bound), answers(dict(good, rule="Older.", title="Keeps it")), put("design.md", raw("design.md").decode().replace("Rule: Old.", "Rule: Old. By hand."))))):
            make()
            stood = both_say()
            got = [call("write"), call("write", "--to", at("section.md"))]
            check_("an answer is not written over a wording it does not know: " + name, ([x[0] for x in got], got[0][1]["refused"][0]["for"], got[0][1]["refused"][0]["differs"][0]["record"], both_say() == stood), ([1, 1], T(1), "Mitigated \u2014 Rule: Older.", True))
            check_("the same answer alone changes nothing", (answers(dict({x: y for x, y in good.items() if x != "title"}, rule="Older."))[1]["already"], call("write")[0]), ([T(1)], 1))
            check_("the design's stands where the record's fields go", (call("strip", "--list", put("list.json", [{"for": T(1)}]))[1]["taken"], call("write")[1]["status"], both_say()), (1, "nothing to write", (stood[0], False)))
            make()
            check_("the record's, once it is given `again`", (answers({"for": T(1), "again": True})[0], call("write")[1]["changed"], both_say()), (0, [{"id": "[DT#1]", "field": "Disposition", "was": "Mitigated \u2014 Rule: " + stood[0]}], ("Older.", False)))
        world(session=SESSION + older + older.replace(T(1), T(4)).replace("[DT#1]", "[DT#2]"), design=DESIGN + "\n" + bound)
        check_("of those named alone", (call("strip", "--list", put("list.json", [{"for": T(1)}]))[1]["taken"], [r["for"] for r in call("write")[1]["refused"]]), (1, [T(4)]))
        put("_design-session.md", SESSION + older + "- Disposed: %s \u2014 [DT#2]\n" % T(4))
        check_("no session of an older release", (call("strip")[1]["status"], both_say()[1]), ("nothing to write", True))
        world(design=DESIGN + "\n" + bound)
        answers({"for": T(1), "take": "return", "reason": "x"})
        check_("what this release recorded is not taken for an older one's", (call("strip")[1]["taken"], both_say()[1]), (0, True))
        check_("no fields to take out", "no record of that name" in why(call("strip", "--list", put("list.json", [{"for": T(4)}])))[0])
        world(design=DESIGN + "\n" + row(1, 2).replace("### ", "## Threat review\n\n- **Models read:** x\n\n### ", 1) + "\n" + row(2, 1).replace("r2", "as [DT#3] says") + "\n" + row(3, 4))
        answers(dict(good, title="E2"))
        call("withdraw", "--list", put("list.json", [{"for": T(2)}]))
        check_("an id that moved is no other wording", (call("write")[0], "as [DT#2] says" in str(call("check"))), (0, False))

        # ---- a design made of its draft
        world(design=None)
        answers(good)
        mask = os.umask(0o027)
        try:
            got = call("write", "--from", put("draft.md", DESIGN + "\n## ARD deviations\n\n- x\n"), "--base", "none")
        finally:
            os.umask(mask)
        check_("the first design is its draft and the section", (got[0], raw("design.md").decode().split("### ")[0], raw("design.md").decode().endswith("\n\n## ARD deviations\n\n- x\n"), os.stat(at("design.md")).st_mode & 0o777, "  - Title" in raw("_design-session.md").decode()),
               (0, DESIGN + "\n## Threat review\n\n- **Models read:** [[ACME-7]] threat-model.md\n\n", True, 0o640, False))
        for name, draft in (("with no section", DESIGN), ("with an older one", DESIGN + "\n" + bound)):
            world(design=DESIGN + "\n" + bound)
            put("base.md", raw("design.md"))
            answers({"for": T(1), "take": "return", "reason": "x"})
            call("withdraw", "--list", put("list.json", [{"for": T(4)}]))
            got = call("write", "--from", put("draft.md", draft.replace("# D", "# D, revised")), "--base", at("base.md"))
            check_("what no record holds stays, and what went stays away, by a draft " + name, (got[0], raw("design.md").decode()), (0, DESIGN.replace("# D", "# D, revised") + "\n" + section([(1, "Keeps it", T(1), "api; interface " + D, "as " + T(1), link(20), "Returned to the architect \u2014 x")])))
        world(design=DESIGN + "\n" + bound)
        put("base.md", raw("design.md"))
        based = lambda draft, *more: call("write", "--from", put("draft.md", draft), "--base", at("base.md"), *more)
        check_("an entry no record names too", (based(DESIGN)[0], raw("design.md").decode()), (0, DESIGN + "\n" + bound))
        check_("one or the other", call("write", "--from", at("draft.md"), "--base", "none", "--to", at("section.md"))[0], 2)
        check_("the design a draft was made of is always named", "--base is missing" in call("write", "--from", at("draft.md"))[1])
        stood = raw("design.md")
        for name, draft, says in (("an empty draft", "", "no `## ` heading"), ("one that holds headings in code alone", "```\n## A\n```\n", "no `## ` heading"), ("another design's", DESIGN.replace("7-03", "7-04"), "it has ACME-7-04"), ("one with no key", DESIGN.replace("key: ACME-7-03\n", ""), "it has none")):
            got = based(draft)
            check_("no draft of this design: " + name, (got[0], says in why(got)[0], raw("design.md") == stood), (1, True, True))
        put("base.md", DESIGN)
        for name, now, lines in (("a line more", DESIGN + "- By hand.\n", ["+ - By hand."]), ("another line", DESIGN.replace("- One.", "- One and two."), ["- - One.", "+ - One and two."]), ("a line gone", DESIGN.replace("- One.\n", ""), ["- - One."])):
            world(design=now + "\n" + bound)
            stood = raw("design.md")
            got = based(DESIGN)
            check_("what a person wrote in the design since is not written over: " + name, (got[0], got[1]["refused"][0]["lines"], raw("design.md") == stood), (1, lines, True))
            put("base.md", stood)
            check_("until the draft was made of that", based(now)[0], 0)
            put("base.md", DESIGN)
        world(design=DESIGN.replace("\n", "\r\n") + "\r\n\r\n" + bound.replace("Rule: Old.", "Rule: Old. By hand."))
        check_("line ends and blank lines are no change, and an entry changed by hand stands", (based(DESIGN)[0], "Rule: Old. By hand." in raw("design.md").decode()), (0, True))
        world(design=DESIGN + "\n" + bound)
        got = call("write", "--from", at("draft.md"), "--base", "none")
        check_("a design that was not there", (got[0], "design.md is there, and the draft was made of none" in why(got)[0]), (1, True))
        world(design=None)
        check_("one that is there no more", "design.md is not there, and the draft was made of one" in why(based(DESIGN))[0])

        # ---- an entry taken out while a draft waits
        six = [row(1, 1), row(2, 2), row(3, 4), row(4, 5), by_hand(5, "Five", D, "api; interface " + D, "attacker: a; action: b; asset: c", D, "Mitigated \u2014 Rule: Q.", "One")]
        world(design=DESIGN + "\nIt keeps [DT#4].\n\n## Threat review\n\n- **Models read:** x\n\n" + "\n".join(six))
        put("base.md", raw("design.md"))
        draft = DESIGN + "\nIt keeps [DT#4], as [[ACME-7-02]] design.md [DT#4] does.\nNew: [DT#1].\n\n## Threat review\n\n### [DT#4]: x\n"
        call("withdraw", "--list", put("list.json", [{"for": T(4)}]))
        stood = raw("design.md")
        got = based(draft)
        check_("a draft that names an id that moved waits", (got[0], got[1]["refused"][0]["lines"], raw("design.md") == stood), (1, ["10: It keeps [DT#4], as [[ACME-7-02]] design.md [DT#4] does."], True))
        check_("one that names none does not", based(draft.replace("It keeps [DT#4], as", "As"))[0], 0)
        check_("and with it the line that told of it is gone", b"- Moved:" in raw("_design-session.md"), False)
        call("withdraw", "--list", put("list.json", [{"for": T(2)}]))
        call("withdraw", "--list", put("list.json", [{"for": "[DT#3]: Five"}]))
        moved_ = re.findall(r"- Moved: .*", raw("_design-session.md").decode())
        put("base.md", raw("design.md"))
        check_("the first id that moved is kept", (moved_, based(draft)[0], based(draft.replace("[DT#4], as", "[DT#2], as"), "--moved")[0], "keeps [DT#2]" in raw("design.md").decode()), (["- Moved: [DT#2] and later, since `design.md` was written"], 1, 0, True))
        world(design=mixed(row(1, 1), row(2, 2), row(3, 4), row(4, 5)), prior=mixed(row(1, 1), row(3, 4)))
        call("withdraw", "--list", put("list.json", [{"for": T(2)}]))
        put("base.md", raw("design.md"))
        check_("a bound entry's id has not moved", based(DESIGN + "\nIt keeps [DT#3].\n")[0], 0)

        lines = ["See [DT#4].", "And [DT#3], then [DT#4].", "Theirs: [DT#4]."]
        for name, ends in (("", "\n"), (", line ends kept", "\r\n")):
            world(design=DESIGN + "\n" + "\n".join(lines) + "\n\n## Threat review\n\n- **Models read:** x\n\n" + "\n".join(six))
            put("base.md", raw("design.md"))
            draft = raw("design.md").decode().replace("- One.", "- One, reworded.").replace("\n", ends)
            call("withdraw", "--list", put("list.json", [{"for": T(2)}]))
            put("design.md", raw("design.md").decode().replace("Theirs: [DT#3].", "Theirs: [DT#4]."))  # a line `followed` gave, put back
            got = based(draft)
            check_("a line the draft has from the design gets its ids, and nobody is asked" + name, (got[0], raw("design.md").decode().replace("\r\n", "\n").split("\n\n## Threat")[0]), (0, DESIGN.replace("One.", "One, reworded.") + "\nSee [DT#3].\nAnd [DT#2], then [DT#3].\nTheirs: [DT#4]."))
            check_("in the draft's own line ends" + name, raw("design.md").count(b"\r\n"), raw("design.md").count(b"\n") if ends == "\r\n" else 0)
        for name, more, asked in (("a line of the run's own is asked about alone", "New: [DT#3].\n", ["13: New: [DT#3]."]), ("and one that stands twice in the design, with two meanings", "", ["%d: Same %d [DT#4]." % (10 + n, n // 2) for n in range(16)])):
            text_ = "\nSee [DT#4].\n" if more else "\n" + "".join("Same %d [DT#4].\n" % (n // 2) for n in range(16))
            world(design=DESIGN + text_ + "\n## Threat review\n\n- **Models read:** x\n\n" + "\n".join(six))
            put("base.md", raw("design.md"))
            draft = DESIGN + text_ + ("\n\n" + more if more else "")
            call("withdraw", "--list", put("list.json", [{"for": T(2)}]))
            for n in range(8):
                put("design.md", raw("design.md").decode().replace("Same %d [DT#3]." % n, "Same %d [DT#4]." % n, 1))
            check_(name, based(draft)[1].get("refused", [{}])[0].get("lines"), asked)
            check_(name + ", until it is said to be right", (based(draft, "--moved")[0], "See [DT#3]." in raw("design.md").decode()), (0, bool(more)))
        world(design=DESIGN + "\n## Threat review\n\n- **Models read:** x\n\n" + "\n".join(six))
        put("base.md", raw("design.md"))
        call("withdraw", "--list", put("list.json", [{"for": T(2)}]))
        got = based(DESIGN + "\nNew: [DT#5], as [[ACME-7-02]] design.md [DT#99].\n", "--moved")
        check_("an id no entry has is never right", (got[0], "it names [DT#5], and no entry has that id" in why(got)[0]), (1, True))
        check_("another design's is", based(DESIGN + "\nNew: [DT#4], as [[ACME-7-02]] design.md [DT#99].\n", "--moved")[0], 0)
        world(design=None)
        answers(good, {"for": T(4), "take": "designed", "key": "ACME-7-02"})
        call("withdraw", "--list", put("list.json", [{"for": T(1)}]))
        first = lambda *more: call("write", "--from", put("draft.md", DESIGN + "\nIt keeps [DT#1].\n"), "--base", "none", *more)
        check_("the first design's draft is asked about as well", (first()[1]["refused"][0]["lines"], first("--moved")[0]), (["10: It keeps [DT#1]."], 0))

        # ---- an answer given again
        settled = dict(good, rule="As the grill settled it.", test="What the grill named", title="Settled")
        put("one.json", {"answers": [{"answers": T(1), "title": "Proposed", "where": {"components": ["api"], "contract": None, "interface": None}, "proposed": "mitigated", "rule": "As proposed.", "test": "As proposed", "return_reason": "As proposed"}],
                         "candidates": [{"name": "Candidate 1", "title": "Proposed", "where": {"components": ["api"], "contract": None, "interface": "1"}, "threat": {"attacker": "p", "action": "p", "asset": "p"}, "cwe": None, "proposed": "mitigated", "rule": "As proposed.", "test": "As proposed", "return_reason": "As proposed"}]})
        again = lambda **more: answers(dict({"for": T(1), "again": True}, **more), flags=("--proposals", at("one.json")))
        words_ = lambda got: [got[1]["entries"][0].get(x) for x in ("title", "disposition", "test")]
        ours_ = "Mitigated \u2014 Rule: As the grill settled it."
        for name, more, want_ in (("its title alone", {"title": "Better"}, ["Better", ours_, "What the grill named"]), ("its title, said to be an answer", {"title": "Better", "take": "answer"}, ["Better", ours_, "What the grill named"]),
                                  ("its Where", {"where": {"interface": 1}, "take": "answer"}, ["Settled", ours_, "What the grill named"]), ("its Test", {"test": "Another", "take": "answer"}, ["Settled", ours_, "Another"]),
                                  ("its Rule", {"rule": "Another.", "take": "answer"}, ["Settled", "Mitigated \u2014 Rule: Another.", "What the grill named"]), ("the answer", {"take": "return"}, ["Settled", "Returned to the architect \u2014 As proposed", None])):
            for written in (False, True):
                world()
                answers(settled)
                call("write") if written else None
                check_("given again, what is left out stays as it was settled: %s%s" % (name, ", behind the write" if written else ""), words_(again(**more)), want_)
        world()
        answers({"for": T(1), "take": "return", "title": "X", "reason": "Settled."})
        check_("a reason too", words_(again(take="return", title="Y")), ["Y", "Returned to the architect \u2014 Settled.", None])
        world()
        for take, says in (("return", "what is not decided"), ("answer", "what the design does about the threat")):
            put("two.json", {"answers": [{"answers": T(1), "title": "Proposed", "where": {"components": ["api"]}, "proposed": "mitigated" if take == "return" else "returned", "rule": "R", "test": "One", "return_reason": "r"}], "candidates": []})
            check_("a title that was proposed with another answer is not taken: " + take, why(answers({"for": T(1), "take": take}, flags=("--proposals", at("two.json")))), ["no title that fits this answer was proposed: give `title`, " + says])
        check_("a candidate's says what the threat is, and is", words_(answers({"for": "Candidate 1", "take": "return"}, flags=("--proposals", at("one.json"))))[0], "Proposed")
        world(design=DESIGN + "\n" + bound, prior=DESIGN + "\n" + bound)
        check_("a held entry put again takes the proposal first", words_(answers({"for": T(1), "take": "answer"}, flags=("--proposals", at("one.json"))))[1], "Mitigated \u2014 Rule: As proposed.")
        world()
        answers({"for": T(1), "take": "return", "title": "X", "reason": "Settled."})
        check_("where nothing was settled of it, the proposal speaks", words_(again(take="answer"))[1], "Mitigated \u2014 Rule: As proposed.")
        world()
        answers({"for": "Candidate 1", "take": "answer", "where": {"components": ["web", "api"]}, "threat": {"action": "settled"}}, flags=("--proposals", at("one.json")))
        answers({"for": "Candidate 1", "again": True, "where": {"interface": None}, "threat": {"asset": "settled too"}}, flags=("--proposals", at("one.json")))
        check_("a part of its Where or its Threat changes that part alone", [x in raw("_design-session.md").decode() for x in ("  - **Where:** web, api; interface " + D, "  - **Threat:** attacker: p; action: settled; asset: settled too")], [True, True])
        world(design=DESIGN + "\n" + by_hand(1, "E", T(1), "api; contract ard.md [AD#2]; interface An older name", "as " + T(1), link(20), "Mitigated \u2014 Rule: Q.", "One").replace("### ", "## Threat review\n\n- **Models read:** x\n\n### ", 1))
        check_("an entry no record names, by itself", (words_(again(where={"components": ["web"]}))[1], "  - **Where:** web; contract ard.md [AD#2]; interface An older name" in raw("_design-session.md").decode()), ("Mitigated \u2014 Rule: Q.", True))
        world()
        check_("nothing to keep", (why(again())[0], why(answers({"for": T(1)}))[0][:24]), ("no entry holds an answer to keep: give `take`", "its `take` is none of: a"))
        for name, before_ in (("recorded", lambda: None), ("written", lambda: call("write")), ("in the design alone", lambda: (call("write"), put("_design-session.md", SESSION)))):
            world()
            answers(settled)
            before_()
            stood = raw("_design-session.md")
            got = why(again())
            check_("`again` alone is no answer where nothing is in dispute: " + name, ("it stands as recorded, `%s`" % ours_ in got[0], raw("_design-session.md") == stood), (True, True))
        check_("nor is anything of it said", why(again(rule="R"))[0], "`rule` is nothing that an answer with no `take` takes: give its `take` too, also where it is the one recorded")
        check_("nor of why it does not arise", why(again(why="R"))[0], "`why` goes with `supersedes`, or with its `take`, `does-not-arise`: give that too, also where it is the one recorded")
        check_("and what no take has is told no more", why(again(colour="R"))[0], "`colour` is nothing that an answer with no `take` takes")

        # ---- the names an entry goes by where it is taken out
        for name, what in (("a candidate", "Candidate 1"), ("a candidate with its title", "Candidate 1 (Proposed)"), ("an own threat", "Own threat 1"), ("its id and title", "[DT#1]: %s")):
            world()
            mine_ = "Own" in what
            answers(dict(own, title="Mine") if mine_ else {"for": "Candidate 1", "take": "answer"}, flags=("--proposals", at("one.json")))
            what = what.replace("%s", "Proposed")
            names_ = "Own threat 1 (Mine)" if mine_ else "Candidate 1 (Proposed)"
            check_("taken out by " + name, call("withdraw", "--list", put("list.json", [{"for": what, "why": "settled\nyesterday"}]))[1], {"status": "written", "removed": ["[DT#1]"], "dropped": [names_]})
            check_("its record says that it was dropped, and why", raw("_design-session.md").decode().partition("- Disposed: ")[2].partition("\n- ")[0], names_ + " \u2014 dropped\n  - Where: api; interface %s\n  - Threat: attacker: %s; action: %s; asset: %s\n  - Why: settled yesterday" % ((D, "a", "b", "c") if mine_ else ("POST /pay", "p", "p", "p")))
            check_("so that it is counted, and can be taken up again", (call("check")[1]["dropped"], answers(dict(own, title="Mine", again=True) if mine_ else {"for": "Candidate 1", "take": "answer", "again": True}, flags=("--proposals", at("one.json")))[1]["entries"][0]["id"]), ([names_], "[DT#1]"))
            call("withdraw", "--list", put("list.json", [{"for": what}]))
            check_("which is said where it cannot be", "or by `[DT#N]: <title>`" in why(call("withdraw", "--list", put("list.json", [{"for": what}])))[0])
        world()
        answers(dict(own, title="Mine"))
        check_("its record too, and then nothing is left of it", (call("withdraw", "--list", put("list.json", [{"for": "Own threat 1", "record": True}]))[1]["set_aside"], call("check")[1]["dropped"]), (1, []))
        world()
        answers(good)
        check_("a threat of a model is never a drop", ("dropped" in call("withdraw", "--list", put("list.json", [{"for": T(1), "why": "x"}]))[1], "Disposed" in raw("_design-session.md").decode()), (False, False))
        put("_design-session.md", SESSION + "- Disposed: Candidate 1 (A) \u2014 dropped\n- Disposed: Candidate 1 (B) \u2014 dropped\n")
        check_("two of one name are asked apart", ["two records hold that name" in why(call("withdraw", "--list", put("list.json", [x])))[0] for x in ({"for": "Candidate 1"}, {"for": "Candidate 1", "record": True})], [True, True])

        # ---- a draft that waits
        for base in (True, False):
            world(design=DESIGN + "\nOld: [DT#4].\n\n## Threat review\n\n- **Models read:** x\n\n" + "\n".join(six))
            put("base.md", raw("design.md"))
            draft = DESIGN + "\nOld: [DT#4].\nGone: [DT#2]. New: [DT#5]. As it was: [DT#1].\nIt was: [DT#1], as [[ACME-7-02]] design.md [DT#4].\nBy [DT#2].\n\n## Threat review\n\n### [DT#4]: x\n"
            put("draft.md", draft)
            got = call("withdraw", "--from", at("draft.md"), "--base", at("base.md") if base else "none", "--list", put("list.json", [{"for": T(2)}]))
            check_("its lines that name what went or moved are given%s, and it stays" % (", but for those of the copy" if base else ""), (got[1]["draft"], raw("draft.md").decode() == draft),
                   (([] if base else ["10: Old: [DT#4]."]) + ["11: Gone: [DT#2]. New: [DT#5]. As it was: [DT#1].", "13: By [DT#2]."], True))
        check_("nothing is said of a draft nobody named", "draft" in call("withdraw", "--list", put("list.json", [{"for": T(4)}]))[1], False)

        # ---- an answer said to stand in another design
        world(model=MODEL + "### [TH#5]: 5\n\n- **Where:** api\n")
        answers(*({"for": T(n), "take": "designed", "key": key, "where": {"components": ["api"]}} for n, key in ((1, "ACME-7-02"), (2, "ACME-7-04"), (4, "ACME-7-05"), (5, "ACME-7-06"))))
        rule_ = lambda key, n, state="merged", says="Mitigated \u2014 Rule: x": {"key": key, "state": state, "answers": T(n), "disposition": says}
        put("judged/threats.json", [rule_("ACME-7-02", 1), rule_("ACME-7-02", 2), rule_("ACME-7-04", 1), rule_("ACME-7-05", 4, "branch"), rule_("ACME-7-06", 5, says="Returned to the architect \u2014 x")])
        here_ = ("--judged", os.path.join(root, "judged"))
        said_ = ["[DT#2]: [[ACME-7-04]], for %s" % T(2), "[DT#3]: [[ACME-7-05]], for %s" % T(4), "[DT#4]: [[ACME-7-06]], for %s" % T(5)]
        check_("a design that holds no Rule for the threat is named", (call("check", *here_)[1]["no_entry_there"], call("write")[0], call("check", *here_)[1]["no_entry_there"]), (said_, 0, said_))
        os.unlink(at("judged/threats.json"))
        check_("where the designs of the others were read", call("check", *here_)[1]["no_entry_there"], [])

        # ---- two hands in one entry
        for name, by, stays in (("its title", ("Keeps it", "Keeps it, by hand"), "### [DT#1]: Keeps it, by hand\n"), ("its Where", ("- **Where:** api;", "- **Where:** web, api;"), "- **Where:** web, api; interface " + D)):
            world(design=DESIGN + "\n" + bound)
            answers({"for": T(1), "take": "answer", "rule": "New.", "test": "One"})
            put("design.md", raw("design.md").decode().replace(*by))
            check_("an answer and a hand in %s both stay" % name, (call("write")[1]["changed"], [x in raw("design.md").decode() for x in (stays, "Rule: New.")]), ([{"id": "[DT#1]", "field": "Disposition", "was": "Mitigated \u2014 Rule: Old."}], [True, True]))
            world(design=DESIGN + "\n" + bound)
            answers({"for": T(1), "take": "answer", "rule": "New.", "test": "One"})
            put("design.md", raw("design.md").decode().replace(*by))
            answers({"for": T(1), "again": True, "take": "answer", "rule": "Newer."})
            check_("also where it is answered once more", (call("write")[0], [x in raw("design.md").decode() for x in (stays, "Rule: Newer.")]), (0, [True, True]))
        world(design=DESIGN + "\n" + bound)
        answers({"for": T(1), "take": "answer", "rule": "New.", "test": "One"})
        put("design.md", raw("design.md").decode().replace("Rule: Old.", "Rule:   Old."))
        check_("blanks are no other wording", call("write")[0], 0)
        world(design=DESIGN + "\n" + bound)
        answers({"for": T(1), "take": "answer", "rule": "New.", "test": "One"})
        put("design.md", raw("design.md").decode().replace("- **", "* **"))
        check_("a field in another dress is said, and is no other wording", (call("write")[0], "[DT#1] of design.md does not hold its Disposition exactly once" in call("write")[1]), (2, True))

        # ---- the two files
        world(session=SESSION.replace("\n", "\r\n") + "\r\n## More\r\n\r\nx", design=DESIGN.replace("\n", "\r\n") + "\r\n## ARD deviations\r\n\r\n- x")
        answers(good)
        call("write")
        now = raw("design.md"), raw("_design-session.md")
        check_("line ends are the file's own", [x.count(b"\n") == x.count(b"\r\n") for x in now] + [now[0].endswith(b"\r\n\r\n## ARD deviations\r\n\r\n- x"), now[1].endswith(b"\r\n\r\n## More\r\n\r\nx")], [True] * 4)
        check_("and so are bytes that are no UTF-8", (world(design=DESIGN.encode() + b"\xff\n"), answers(good)[0], call("write")[0], raw("design.md").startswith(DESIGN.encode() + b"\xff\n\n## Threat review"))[1:], (0, 0, True))
        outer = os.path.join(root, "elsewhere.md")
        for name in ("design.md", "_design-session.md"):
            world()
            answers(good)
            os.rename(at(name), outer)
            os.symlink(outer, at(name))
            stood = raw("elsewhere.md")
            got = call("write")
            check_("no write through a link: " + name, (got[0], "%s is a symbolic link" % name in got[1], raw("elsewhere.md") == stood), (2, True, True))
        world()
        answers(good)
        os.rename(folder, folder + "-far")
        os.symlink(folder + "-far", folder)
        check_("nor through a folder that is one", (call("write")[0], "EPIC-ACME-7-03-refunds is a symbolic link" in call("write")[1]), (2, True))
        os.unlink(folder)
        os.rename(folder + "-far", folder)
        check_("nor outside the specs repository", "does not lie in --specs" in run_err(["write", "--specs", folder, "--design", outer, "--session", at("_design-session.md"), "--prior", "none"]))

        real, stands = os.replace, File.stands
        world()
        answers(good)
        stood = raw("design.md"), raw("_design-session.md")

        def meddled(self):
            if self.name == "design.md":
                put("design.md", stood[0] + b"mine\n")
            return stands(self)
        File.stands = meddled
        try:
            got = call("write")
        finally:
            File.stands = stands
        check_("a file changed meanwhile is left", (got, raw("design.md"), raw("_design-session.md") == stood[1], len(os.listdir(folder))), ((2, "threat-entries: not run (design.md has changed since this call read it: make the call again)"), stood[0] + b"mine\n", True, 2))

        class Cut(BaseException):
            pass

        def torn(when):
            """os.replace, and the end of the process at its <when>th call."""
            seen = []

            def replace(a, b):
                seen.append(b)
                if len(seen) == when:
                    raise Cut
                real(a, b)
            return replace
        for when in (1, 2):
            world(design=DESIGN + "\nSee [DT#2].\n")
            answers(good, {"for": T(4), "take": "designed", "key": "ACME-7-02"}, {"for": "Own threat 1", "take": "answer", "title": "O", "rule": "R", "test": "One", "where": {"components": ["api"]}, "threat": {"attacker": "a", "action": "b", "asset": "c"}})
            call("write")
            whole = os.path.join(root, "whole")
            shutil.copytree(folder, whole)
            gone = call("withdraw", "--list", put("list.json", [{"for": T(1)}]))
            want_ = raw("design.md"), raw("_design-session.md")
            shutil.rmtree(folder)
            shutil.copytree(whole, folder)
            shutil.rmtree(whole)
            unlink = os.unlink
            os.replace, os.unlink = torn(when), lambda path: None if ".threat-entries-" in path else unlink(path)
            try:
                call("withdraw", "--list", put("list.json", [{"for": T(1)}]))
            except Cut:
                pass
            finally:
                os.replace, os.unlink = real, unlink
            again = call("withdraw", "--list", put("list.json", [{"for": T(1)}]))
            for name in [n for n in os.listdir(folder) if n.startswith(".threat-entries-")]:
                check_("what is left beside them is the session's own new file", PENDING.match(name), None)
                os.unlink(os.path.join(folder, name))
            check_("cut off at rename %d, the next call ends it" % when, (gone[0], again[0], (raw("design.md"), raw("_design-session.md")) == want_, len(os.listdir(folder))), (0, 0 if when == 1 else 1, True, 2))

        # ---- calls as processes of their own: killed at each step, and several at once
        kill = """import importlib.util, os, signal, sys, tempfile
spec = importlib.util.spec_from_file_location("te", sys.argv[1])
te = importlib.util.module_from_spec(spec)
spec.loader.exec_module(te)
left = [int(sys.argv[2])]
def last(real):
    def step(*a, **k):
        left[0] -= 1
        if not left[0]:
            os.kill(os.getpid(), signal.SIGKILL)
        return real(*a, **k)
    return step
tempfile.mkstemp = last(tempfile.mkstemp)
for name in ("fsync", "chmod", "replace"):
    setattr(os, name, last(getattr(os, name)))
sys.exit(te.run(sys.argv[3:]))"""
        words = lambda action, *more: [action, "--specs", os.path.join(root, "specs"), "--session", at("_design-session.md"), "--design", at("design.md"), "--prior", "none", "--model", "ACME-7=" + at("threat-model.md"), *more]
        script = os.path.abspath(__file__)
        texts_ = lambda: (raw("design.md").decode(), raw("_design-session.md").decode())

        def ready(action):
            world(design=DESIGN + "\nSee [DT#2].\n")
            answers(good, {"for": T(4), "take": "designed", "key": "ACME-7-02"}, dict(own, title="Mine"))
            if action == "withdraw":
                call("write")
        for action, more in (("write", ()), ("withdraw", ("--list", put("gone.json", [{"for": T(1)}])))):
            ready(action)
            before_ = texts_()
            run_err(words(action, *more))
            whole = texts_()
            for edit in (None, "_design-session.md", "design.md"):
                step, steps = 0, []
                while True:
                    step += 1
                    ready(action)
                    done = subprocess.run([sys.executable, "-I", "-B", "-c", kill, script, str(step), *words(action, *more)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
                    if done == 0:
                        break
                    now = texts_()
                    held_ = [len(re.findall(r"(?m)^### \[DT#", now[0])), len(re.findall(r"(?m)^  - Title: ", now[1]))]
                    steps.append(done == -9 and (max(held_) == 3 if action == "write" else held_[0] in (2, 3)))
                    if edit:
                        put(edit, raw(edit) + b"\n## Mine\n\nBy hand.\n")
                    code = call(action, *more, prior="none")
                    waits = [n for n in os.listdir(folder) if n.startswith(OURS)]
                    if code[0] == 2 and waits:  # it says what to do, and this does it
                        steps.append(len(waits) == 1 and action == "withdraw" and bool(edit) and waits[0] in code[1] and edit in code[1])
                        if held_[0] == 2:
                            waiting = raw(os.path.join(folder, waits[0]))
                            put("_design-session.md", waiting + (b"\n## Mine\n\nBy hand.\n" if edit == "_design-session.md" else b""))
                        os.unlink(os.path.join(folder, waits[0]))
                        call(action, *more, prior="none")
                    want_ = [x + ("\n## Mine\n\nBy hand.\n" if edit == name else "") for x, name in zip(whole, ("design.md", "_design-session.md"))]
                    if action == "write" and edit == "design.md" and now[0] == before_[0]:  # the section goes to the end of a design that has none yet
                        want_[0] = before_[0] + "\n## Mine\n\nBy hand.\n" + whole[0][len(before_[0]):]
                    steps.append(list(texts_()) == want_ and sorted(os.listdir(folder)) == ["_design-session.md", "design.md"])
                check_("a %s killed at each of its steps, then %s" % (action, "a hand in " + edit if edit else "nothing else"), (all(steps), step), (True, {"write": 9, "withdraw": 8}[action]))
        for n in range(8):
            ready("write")
            first = subprocess.Popen([sys.executable, "-I", "-B", script, *words("write")], stdout=subprocess.DEVNULL)
            rest = [subprocess.Popen([sys.executable, "-I", "-B", script, *words("check")], stdout=subprocess.DEVNULL) for _ in range(3)]
            codes = [x.wait() for x in (first, *rest)]
            now = texts_()
            check_("a write beside three checks", (codes, len(re.findall(r"(?m)^### \[DT#", now[0])), now[1].count("  - Title: "), len(os.listdir(folder))), ([0] * 4, 3, 0, 2))
        ready("write")
        globals()["WAIT"], waited = 0.2, WAIT
        alone(folder)
        mine_ = HELD.pop()
        try:
            got = call("write")
        finally:
            os.close(mine_)
            globals()["WAIT"] = waited
        check_("one call at a time holds the folder", (got[0], "another call of this script has held the folder" in got[1], raw("design.md").decode().count("### [DT#")), (2, True, 0))
        for action, more, there in (("write", (), 3), ("withdraw", ("--list", at("gone.json")), 2)):  # a system that can hold no folder: another call took the file away
            ready(action)
            seen = []

            def taken_away(a, b):
                seen.append(b)
                if len(seen) == 2:
                    os.unlink(a)
                real(a, b)
            os.replace = taken_away
            try:
                got = call(action, *more, prior="none")
            finally:
                os.replace = real
            check_("a file another call took away is made again: " + action, (got[0], raw("design.md").decode().count("### [DT#"), raw("_design-session.md").decode().count("- Disposed: "), raw("_design-session.md").decode().count("  - Title"), len(os.listdir(folder))), (0, there, there, 0, 2))
        world()
        put(os.path.join(folder, OURS + "x1y2"), "half a file")
        check_("what a killed call left goes", (call("check")[0], sorted(os.listdir(folder))), (0, ["_design-session.md", "design.md"]))
        waiting = OURS + "-".join(["0" * 16] * 3)
        for name in (waiting, OURS + "zz"):
            put(os.path.join(folder, name), "x")
        check_("also beside one that waits", (call("check")[0], sorted(os.listdir(folder))), (2, [waiting, "_design-session.md", "design.md"]))

        # ---- a walk's file: what each call needs again stands there once
        odd = os.path.join(root, "a folder's \"own\" $HOME")
        unit = os.path.join(odd, "specs", "EPIC-ACME-7-03")
        os.makedirs(unit)

        def walk_file(*more, but=(), name="walk.txt"):
            lines = [x for x in ("key: ACME-7-03", "prd: ACME-7", "specs: " + os.path.join(odd, "specs"), "folder: " + unit, "prior: none", "model: ACME-7=" + os.path.join(odd, "model.md"), "brief: " + os.path.join(odd, "brief.txt"), "judged: none") if x.partition(":")[0] not in but]
            return put(os.path.join(odd, name), "\n".join(lines + list(more)) + "\n")

        def go(action, *more, key="ACME-7-03", walk=None):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = run([action, key, walk or os.path.join(odd, "walk.txt"), *more])
            return code, json.loads(out.getvalue()) if out.getvalue() else err.getvalue().strip()
        in_ = lambda name: raw(os.path.join(unit, name)).decode()
        for name, text in ((os.path.join(unit, "_design-session.md"), SESSION), (os.path.join(odd, "model.md"), MODEL), (os.path.join(odd, "brief.txt"), BRIEF), (os.path.join(odd, "draft.md"), DESIGN), (os.path.join(odd, "app.txt"), T(1) + "\n" + T(4) + "\n")):
            put(name, text)
        put(os.path.join(odd, "p1.json"), {"answers": [], "candidates": [{"name": "Candidate 1", "title": "First", "where": {"components": ["api"]}, "threat": {"attacker": "a", "action": "b", "asset": "c"}, "cwe": None, "proposed": "mitigated", "rule": "R", "test": "One"}]})
        put(os.path.join(odd, "p2.json"), {"answers": [], "candidates": [{"name": "Candidate 2", "title": "Second", "where": {"components": ["api"]}, "threat": {"attacker": "a", "action": "b", "asset": "c"}, "cwe": None, "proposed": "mitigated", "rule": "R", "test": "One"}]})
        walk_file()
        check_("a walk goes by its file alone, whatever its paths hold", (go("record", "--list", put(os.path.join(odd, "l 1.json"), [good]))[1]["series"], go("write", "--to", os.path.join(odd, "section.md"))[1]["entries"]), ("[DT#1] to [DT#1]", 1))
        walk_file("proposals: " + os.path.join(odd, "p1.json"), "proposals: " + os.path.join(odd, "p2.json"), "applicable: " + os.path.join(odd, "gone.txt"), "applicable: " + os.path.join(odd, "app.txt"), "draft: " + os.path.join(odd, "draft.md"), "base: none")
        check_("what comes later is a line more, and the later of two counts", (go("record", "--finished", "--list", put(os.path.join(odd, "l 2.json"), [{"for": ["Candidate 1", "Candidate 2"], "take": "answer"}]))[1]["series"], go("check")[1]["unanswered"]), ("[DT#1] to [DT#3]", [T(4)]))
        walk_file(*["proposals: " + os.path.join(odd, "p1.json")] * 2, "model: ACME-7=" + os.path.join(odd, "model.md"), name="twice.txt")
        check_("a line that stands twice counts once", (go("record", "--list", put(os.path.join(odd, "l 3.json"), [dict(good, again=True), {"for": "Candidate 1", "take": "answer"}]), walk=os.path.join(odd, "twice.txt"))[1]["already"], go("write", "--to", os.path.join(odd, "section.md"), walk=os.path.join(odd, "twice.txt"))[0], raw(os.path.join(odd, "section.md")).decode().split("\n")[2]), ([T(1), "Candidate 1"], 0, "- **Models read:** [[ACME-7]] threat-model.md"))
        check_("a plain write does not take the draft", go("write"), (2, "threat-entries: not run (design.md is not there)"))
        check_("--from alone does", (go("write", "--from")[1]["entries"], in_("design.md").startswith(DESIGN), "  - Title" in in_("_design-session.md")), (3, True, False))
        got = go("check")
        check_("part 13 by the file alone", ("; 1 of 2 deferred threats answered; 2 proposed" in got[1]["line"], got[1]["returned"]), (True, []))
        check_("a flag of a call counts and not the file's", (go("write", "--prior", os.path.join(odd, "nowhere"))[1], go("check", "--applicable", os.path.join(odd, "gone.txt"))[1]), ("threat-entries: not run (--prior cannot be read)", "threat-entries: not run (--applicable cannot be read)"))
        stood = in_("design.md"), in_("_design-session.md")
        elsewhere, bare_unit = (os.path.join(odd, "specs", x) for x in ("EPIC-ACME-7-04", "EPIC-ACME-7-05-other"))
        shutil.copytree(unit, elsewhere)
        for name, call_, says in (
                ("the walk of another design", lambda: go("record", "--finished", key="ACME-7-04"), "is the walk of ACME-7-03, and the call is for ACME-7-04"),
                ("a file whose folder is another design's", lambda: go("record", "--finished", key="ACME-7-04", walk=walk_file(but=("key",)) and put(os.path.join(odd, "w2.txt"), raw(os.path.join(odd, "walk.txt")).decode() + "key: ACME-7-04\n")), "the folder `EPIC-ACME-7-03` is another design's, and the call is for ACME-7-04"),
                ("a folder that says no key, of a design that does", lambda: (os.path.isdir(os.path.join(odd, "specs", "ending")) or shutil.copytree(unit, os.path.join(odd, "specs", "ending"))) and go("record", "--finished", key="ACME-7-04", walk=walk_file("key: ACME-7-04", "folder: " + os.path.join(odd, "specs", "ending"), name="w13.txt")), "design.md has the key ACME-7-03, and the call is for ACME-7-04"),
                ("another Epic's folder with no design yet", lambda: (os.path.isdir(bare_unit) or os.makedirs(bare_unit) or put(os.path.join(bare_unit, "_design-session.md"), SESSION)) and go("record", "--finished", walk=walk_file("folder: " + bare_unit, name="w14.txt")), "the folder `EPIC-ACME-7-05-other` is another design's"),
                ("an Epic's folder for the PRD's design", lambda: go("record", "--finished", key="ACME-7", walk=walk_file("key: ACME-7", "folder: " + bare_unit, name="w15.txt")), "the folder `EPIC-ACME-7-05-other` is another design's"),
                ("the PRD's folder for an Epic's", lambda: go("record", "--finished", walk=walk_file("folder: " + os.path.join(odd, "specs", "PRD-ACME-7-03-shop"), name="w16.txt")), "the folder `PRD-ACME-7-03-shop` is another design's"),
                ("a path that is not absolute", lambda: go("check", walk=walk_file("folder: specs/EPIC-ACME-7-03", name="w17.txt")), "line 9 of the walk's file gives no absolute path"),
                ("a model's path that is not", lambda: go("check", walk=walk_file("model: ACME-7=model.md", name="w18.txt")), "line 9 of the walk's file gives no absolute path"),
                ("no key", lambda: go("check", walk=walk_file(but=("key",), name="w3.txt")), "is the walk of no key"),
                ("no file", lambda: go("check", walk=os.path.join(odd, "w4.txt")), "cannot be read: write it anew"),
                ("no file named", lambda: (run_err(["check", "ACME-7-03"]) and 2, run_err(["check", "ACME-7-03"])), "names the design's key and then the walk's file"),
                ("a line that is none", lambda: go("check", walk=walk_file("proposal: x", name="w5.txt")), "line 9 of the walk's file is none of: key, "),
                ("a line with no name", lambda: go("check", walk=walk_file("/a/path", name="w6.txt")), "line 9 of the walk's file is none of"),
                ("a value in quotes", lambda: go("check", walk=walk_file("prior: '/a/path'", name="w7.txt")), "has its value in quotes"),
                ("no prior", lambda: go("check", walk=walk_file(but=("prior",), name="w8.txt")), "--prior is missing"),
                ("no brief", lambda: go("record", "--list", os.path.join(odd, "l 1.json"), walk=walk_file(but=("brief",), name="w9.txt")), "--brief is missing, or its line in the walk's file"),
                ("no draft", lambda: go("write", "--from", walk=walk_file(name="w10.txt")), "--from names no draft"),
                ("a draft that is none", lambda: go("write", "--from", walk=walk_file("draft: none", "base: none", name="w12.txt")), "--from names no draft"),
                ("two folders", lambda: go("check", "--session", os.path.join(elsewhere, "_design-session.md"), walk=walk_file(name="w11.txt")), "are of two folders")):
            got = call_()
            check_("refused: " + name, (got[0], says in got[1] or got[1], (in_("design.md"), in_("_design-session.md")) == stood), (2, True, True))

        # ---- what an older release wrote, and what cannot be read
        hand = "- Disposed: %s \u2014 [DT#1]\n  - Title: Keeps it\n" % T(1) + "".join("  - **%s:** %s\n" % x for x in (("Answers", T(1)), ("Where", "api; interface " + D), ("Threat", "as " + T(1)), ("CWE", link(20)), ("Disposition", "Mitigated \u2014 Rule: Older."), ("Test", "One")))
        world(session=SESSION + hand, design=DESIGN + "\n" + bound)
        got = call("strip")
        check_("a finished design's entries are its own", (got[1], raw("_design-session.md").decode()), ({"status": "written", "taken": 1, "lines": ["Threat review: [DT#1] stands as design.md has it; the session file's other wording is dropped"]}, SESSION + hand.split("\n")[0] + "\n"))
        check_("once", call("strip")[1]["status"], "nothing to write")
        for name, wrong in (("a field is missing", hand.replace("  - **CWE:** %s\n" % link(20), "")), ("one comes twice", hand + "  - **Test:** Two\n"), ("a line is none", hand + "  - and more\n"), ("no id", "- Disposed: %s\n" % T(1)), ("a dash form", hand.replace("[DT#1]\n", "DT-1\n"))):
            world(session=SESSION + wrong)
            stood = raw("_design-session.md")
            got = answers(lone())
            check_("a record that cannot be read is named and left: " + name, (got[0], "the record `- Disposed: [[ACME-7]] [TH#1]" in got[1], raw("_design-session.md") == stood), (2, True, True))
        world(session=SESSION + hand.split("\n")[0] + "\n")
        check_("an entry nothing holds any more", call("check")[1]["lost"], [T(1)])
        check_("stops the write", "nothing holds the entry [DT#1]" in call("write")[1])
        check_("and is answered anew under its id", (answers(good)[1]["entries"][0]["id"], call("check")[1]["lost"]), ("[DT#1]", []))
        for name, session, says in (("no block", "# S\n", "holds no line `## Threat review`"), ("two", SESSION + SESSION, "more than one line"), ("two records of one entry", SESSION + hand + hand, "two records")):
            world(session=session)
            check_("the session file: " + name, says in answers(good)[1])
        world(design=DESIGN + bound + bound)
        check_("a design with two sections", "design.md holds more than one line" in answers(good)[1])
        world(design=DESIGN + bound.replace("[DT#2]", "[DT#3]"))
        check_("a series with a gap", "the series has no [DT#2]: close it" in call("write")[1])
        put("design.md", DESIGN + bound.replace("[DT#2]", "[DT#3]") + "\nIt has [DT#3].\n")
        check_("is closed by a call", (call("withdraw", "--list", put("list.json", [{"for": "[DT#2]"}]))[1], call("write")[0], raw("design.md").decode().count("[DT#2]")), ({"status": "written", "removed": ["[DT#2]"], "moved": {"[DT#3]": "[DT#2]"}}, 0, 2))
        check_("and only once", "name it with its title" in why(call("withdraw", "--list", put("list.json", [{"for": "[DT#2]"}])))[0])
        gap = DESIGN + "\n" + bound.replace("[DT#2]", "[DT#3]")
        world(design=gap, prior=gap)
        check_("one below a bound entry stays", (answers(dict(good, **{"for": "Own threat 1", "threat": {"attacker": "a", "action": "b", "asset": "c"}, "where": {"components": ["api"]}}))[1]["entries"][0]["id"], call("write")[0], sorted(entries(raw("design.md").decode(), "x")[0])), ("[DT#4]", 0, [1, 3, 4]))
        check_("and is not closed", why(call("withdraw", "--list", put("list.json", [{"for": "[DT#2]"}])))[0][:31], "no entry stands under that name")
        world(design=DESIGN + bound.replace("[DT#2]", "[DT#1]"))
        check_("two entries under one id", "heads two entries" in call("write")[1])
        world()
        for name, more, says in (("a flag that is none", ["--wat"], "usage: "), ("no list", ["--list", at("nowhere")], "--list cannot be read"), ("a list that is none", ["--list", put("list.json", "{}")], "is not a list"),
                                 ("no JSON", ["--list", put("bad.json", "[\n{]")], "line 2"), ("--settled alone", ["--settled"], "--judged is missing")):
            got = call("record", *more)
            check_("not run: " + name, (got[0], says in got[1]), (2, True))
        check_("a list with no brief", run_err(["record", "--specs", root, "--session", at("_design-session.md"), "--design", at("design.md"), "--prior", "none", "--list", "x"]).strip(), "threat-entries: not run (usage: --brief is missing, or its line in the walk's file)")
        check_("no model for the section", "no --model" in (answers(good), call("write", model=False))[1][1])
        world(brief="Target: none\nContracts: none\n")
        check_("half a beginning of a brief", "no field Component set" in answers(good)[1])
        check_("the opening of a test", [opening(x) for x in ("One two", " ".join("abcdefghijklmno"), "a b c d e f g h i j k `l m n` o", "")], ["One two", "a b c d e f g h i j k l \u2026", "a b c d e f g h i j k `l m n` \u2026", None])
        check_("two that open alike are told apart", opening("a b c d e f g h i j k l m n o p", ["a b c d e f g h i j k l m x", "a b c d e f g h i j k l m n o p"]), "a b c d e f g h i j k l m n \u2026")
        world()
        one, two = ({"answers": [], "candidates": [{"name": "Candidate %d" % n, "title": "N%d" % n, "where": {"components": ["api"]}, "threat": {"attacker": "a", "action": "b", "asset": "c"}, "cwe": None, "proposed": "mitigated", "rule": "R", "test": "a b c d e f g h i j k l m %d and more" % n}]} for n in (1, 2))
        first = ("--proposals", put("one.json", one))
        check_("a Test stays as it was recorded, whatever is proposed later", (answers({"for": "Candidate 1", "take": "answer"}, flags=first)[1]["entries"][0]["test"], answers({"for": "Candidate 1", "take": "answer"}, flags=first + ("--proposals", put("two.json", two)))[1]["status"]),
               ("a b c d e f g h i j k l \u2026", "nothing to write"))
        put("two.json", dict(two, candidates=[dict(two["candidates"][0], name="Candidate 1")]))
        check_("a name two files hold is asked for with its title", (why(answers({"for": "Candidate 1", "take": "answer"}, flags=first + ("--proposals", at("two.json"))))[0][:33], answers({"for": "Candidate 1 (N2)", "take": "answer"}, flags=first + ("--proposals", at("two.json")))[0]), ("two --proposals files hold a cand", 0))
    except Exception as e:
        import traceback
        bad.append("the self-test itself: " + "".join(traceback.format_exception(type(e), e, e.__traceback__)))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    for b in bad:
        print("FAIL " + b)
    print("threat-entries self-test: %d of %d checks pass" % (count - len(bad), count))
    return 1 if bad else 0


def run_err(argv):
    import contextlib
    import io
    err = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
        run(argv)
    return err.getvalue()


# --- the command line ----------------------------------------------------------------------------

def parser():
    p = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    p.add_argument("action", choices=("record", "write", "withdraw", "strip", "check"))
    p.add_argument("unit", nargs="?")
    p.add_argument("walk", nargs="?")
    for name in ("list", "to", *ONCE):
        if name not in ("folder", "draft"):
            p.add_argument("--" + name)
    p.add_argument("--from", dest="draft", nargs="?", const="")
    p.add_argument("--moved", action="store_true")
    for name in ("model", "proposals"):
        p.add_argument("--" + name, action="append", default=[])
    for name in ("settled", "listed", "finished"):
        p.add_argument("--" + name, action="store_true")
    p.error = lambda message: (_ for _ in ()).throw(Stop("usage: " + one_line(message)))
    return p


def walk_of(path):
    """What a walk's file says, by name."""
    try:
        with open(path, "rb") as fh:
            lines = fh.read().decode("utf-8-sig", "surrogateescape").split("\n")
    except OSError:
        raise Stop("the walk's file `%s` cannot be read: write it anew, as design-threat-review part 10 gives it" % path) from None
    said = {name: [] for name in MORE}
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        name, colon, value = line.partition(":")
        value = value.strip()
        if not colon or name not in ONCE + MORE:
            raise Stop("line %d of the walk's file is none of: %s" % (n, ", ".join(ONCE + MORE)))
        if len(value) > 1 and value[0] in "'\"`" and value[-1] == value[0]:
            raise Stop("line %d of the walk's file has its value in quotes: write it as it is" % n)
        path = value.partition("=")[2] if name == "model" else value
        if name not in ("key", "prd") and path not in ("", "none") and not os.path.isabs(path):
            raise Stop("line %d of the walk's file gives no absolute path: which file it means would hang on where the call is made" % n)
        if name in MORE:
            said[name] += [value] if value not in ("", "none", *said[name]) else []
        else:
            said[name] = value if value != "none" or name in ("prior", "base") else ""
    return said


def main(argv):
    a = parser().parse_args(argv)
    if a.unit and not a.walk:
        raise Stop("usage: a call names the design's key and then the walk's file")
    if a.walk:
        said = walk_of(a.walk)
        if said.get("key") != a.unit:
            raise Stop("`%s` is the walk of %s, and the call is for %s" % (a.walk, said.get("key") or "no key", a.unit))
        named = os.path.basename(os.path.normpath(said.get("folder") or ""))  # a design not written yet has no key to tell by
        kind = re.match(r"(?:(BRD|PRD|EPIC)-)?%s" % KEY, named)
        if kind and (not re.match(r"(?:(?:BRD|PRD|EPIC)-)?%s(?:[-_]|$)" % re.escape(a.unit), named) or said.get("prd") and kind.group(1) == ("EPIC" if a.unit == said["prd"] else "PRD")):
            raise Stop("the folder `%s` is another design's, and the call is for %s" % (named, a.unit))
        for name, value in said.items():
            if name not in ("folder", "draft", "base") and not getattr(a, name):
                setattr(a, name, value)
        for name, file in (("session", "_design-session.md"), ("design", "design.md")):
            if said.get("folder") and not getattr(a, name):
                setattr(a, name, os.path.join(said["folder"], file))
        if a.draft is not None:
            a.draft, a.base = a.draft or said.get("draft") or "", a.base or said.get("base")
    if a.draft == "":
        raise Stop("usage: --from names no draft, and no file of a walk does")
    for name in ("specs", "design", "prior", "session"):
        if not getattr(a, name) and (name, a.action) != ("session", "check"):
            raise Stop("usage: --%s is missing" % name)
    if a.to and a.draft:
        raise Stop("usage: --from and --to do not go together")
    for flag, value, needed in (("--list", a.list, a.action == "withdraw"), ("--base", a.base, a.draft), ("--judged", a.judged, a.settled), ("--brief", a.brief, a.action == "record" and (a.list or a.settled))):
        if needed and not value:
            raise Stop("usage: %s is missing%s" % (flag, ", or its line in the walk's file" if flag != "--list" else ""))
    out, code = {"record": record, "write": write, "withdraw": withdraw, "strip": strip, "check": check}[a.action](a)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return code


def run(argv):
    if argv == ["--selftest"]:
        return selftest()
    try:
        return main(argv)
    except Stop as e:
        print("threat-entries: not run (%s)" % e, file=sys.stderr)
        return 2
    except Exception as e:  # not Python's own exit 1, which here says that answers were refused
        at = e.__traceback__
        while at.tb_next:
            at = at.tb_next
        print("threat-entries: not run (an error of its own, %s in line %d)" % (type(e).__name__, at.tb_lineno), file=sys.stderr)
        return 2
    finally:
        while HELD:
            os.close(HELD.pop())


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
