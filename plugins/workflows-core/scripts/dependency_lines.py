"""dependency_lines.py -- the lines under `## Dependencies` of an epic.md, which say for which Epics of the same PRD its Epic waits: read, built, and
blanked in a text.

TABLE holds the four forms of such a line. This file alone knows them; it has no command line and is loaded by path. It opens no document, starts
no program and knows no Git: a text goes in, and what stands in it comes out.

  read(text, key, prd, epics)  each line of the section that names an Epic of the PRD, as a Line; <key> is that of the Epic whose text it is
  build(kind, keys, text)  one line of the first or the second form, as a run writes it
  left_out(text, prd, epics)  the list items of the section that say for whom the Epic waits, or that it waits for nobody
  blank(text)  the text without those items, for whoever compares two versions of it

An Epic of the PRD is told by the form of its key, the key of the PRD and one number more, whole and never as a part of a longer one: which Epics there
are, this file does not know. An Epic can have a key of another form, such as SHOP-12 in the PRD ACME-7, so read() takes the keys that its caller knows
as <epics> and counts each of them too; <prd> is the PRD's key, which it has from <key> where nobody gives it. left_out() takes both as well, and has the
PRD's key from the text's own head where nobody gives it. blank() gives it neither and goes by the form alone: a line about an Epic with another key stays
in the text, so a change of it counts like any other.

A line is a list item with the lines that go on with it, at any depth: one set in beneath another is a line of its own. A box in front of it says
nothing. Which lines belong to an item follows fixed_lines.py, and so does what is no text: frontmatter, code, and hidden comments. The nine
lines in which two Epics speak about a request or a need say nothing about waiting and are passed over here. A paragraph, a heading below the
section's own, a row of a table or a quotation that names such an Epic is a Line too, since somebody may mean a wait by it; no such text is
ever blanked.

What a line says is somebody else's text: `text` of a Line holds it, and nothing else does.
Python standard library only, 3.9 on.
"""

from __future__ import annotations

import collections
import importlib.util
import os
import re


def _fixed_lines():
    """fixed_lines.py, the copy beside this file, which alone tells the blocks of a text apart and knows the lines about a request or a need."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixed_lines.py")
    spec = importlib.util.spec_from_file_location("fixed_lines_for_dependencies", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


F = _fixed_lines()

# (the kind, its form, what it says), the last two as the cells of a table in markdown hold them.
TABLE = (
    ("waits", "`- [[KEY]], [[KEY]] and [[KEY]]: <text>`", "The Epic waits for each of them"),
    ("named", "`- Not waited for: [[KEY]], [[KEY]] — <text>`", "It names them and waits for none"),
    ("fixed", "the nine fixed lines of `workflows-core:epic-requests` §1", "Nothing about waiting"),
    ("old", "`- [[KEY]] — <text>; this Epic does not wait for it`",
     "The old form of the second line, also where the words stand in a sentence of their own. It is read and no longer written"),
)
# The whole text of an item that says that the Epic waits for no other, each with a period behind it or none. A run writes the second.
NOTHING = ("None", "No other Epic of this PRD", "This Epic waits for no other Epic of this PRD")

Line = collections.namedtuple("Line", "first last says opening further again text")
Line.__doc__ = """One line of the section that names an Epic of the PRD.
first, last: its lines in the text that was read, counted from 1. says: `waits`, `named` and `old` as in TABLE; `denied`, where it opens with
keys and says in other words that somebody does not wait; `names`, where no such key stands at its opening. opening: the keys at its opening;
further: those that it names behind it alone; again: of an `old` line, the keys of its opening that it names once more, by which it speaks of
these alone. Each key once, as it stands there. text: its words on one line, without its marker, its box and hidden comments."""

_KEY = r"[A-Z][A-Z0-9_]*(?:-[0-9]+)+"
_WHOLE = r"(?<![A-Za-z0-9_-])%s(?![A-Za-z0-9_]|-[0-9])"
_ONE = r"(?:\[\[ ?%s ?\]\]|%s)" % (_KEY, _WHOLE % _KEY)
_KEYS = re.compile(r"%s(?:(?: ?, ?(?:and )?| and )%s)*" % (_ONE, _ONE))  # one key, or several joined by commas, *and*, or both, of whatever PRD
_IN_HEAD = re.compile(r"key:[ \t]+([\"']?)(%s)\1[ \t]*(?:[ \t]#.*)?\r?$" % _KEY)
_NOT_WAITED = re.compile(r"not waited for: ?", re.I)
_OLD = "this epic does not wait for"  # in small letters
_WAIT = re.compile(r"(?<![^\W_])(?:wait|waits|waited|waiting)(?![^\W_])", re.I)
_DENIES = re.compile(r"(?<![^\W_])(?:no|not|nothing|neither|nor|none|never|cannot|without)(?![^\W_])|[^\W\d_]n['\u2019]t(?![^\W_])", re.I)
_LED = re.compile(r"[ \t]*((?:(?:[-*+]|[0-9]{1,9}[.)])[ \t]+)*)(#{1,6}(?=[ \t\r]|$)|[>|])")  # what opens a heading, a quotation or a row of a table
_COMMENT = re.compile(r"<!--.*?-->")


# ---- the section, block by block

def _parts(text):
    """[(what it is, its first line, its last, its words)] of all that stands under `## Dependencies`, in its order, the lines counted from 0:
    `item`, `text`, `heading`, `quote` or `row`. fixed_lines.py gives the items and the paragraphs, and leaves the rest out. Whether a line that
    looks like a heading, a quotation or a row of a table is one, and stands in no code and in no comment, it tells as well: the text is read
    once more with each such line as a paragraph of its own."""
    if "dependencies" not in text.lower():
        return []
    lines = text.removeprefix("\ufeff").split("\n")
    blocks = F._blocks(lines)
    taken = {n for _, rows in blocks for n, _, _ in rows}
    found = [("item" if listed else "text", rows) for listed, rows in blocks]
    spread, place = [], []  # the lines that are read once more, and which line each of them is
    for n, line in enumerate(lines):
        led = None if n in taken else _LED.match(line)
        again = [line] if not led else ["", line[:led.start(2)] + "x" * len(led[2]) + line[led.end(2):]] + [""] * (led[2][0] == "#")
        spread += again
        place += [n] * len(again)
    for _, rows in F._blocks(spread):
        rows = [(place[n], at, hidden) for n, at, hidden in rows if place[n] not in taken]
        if rows:
            led = _LED.match(lines[rows[0][0]])
            sign = led[2][0] if led else ""
            found.append(({"#": "text" if led and led[1] else "heading", ">": "quote", "|": "row"}.get(sign, "text"), rows))
    out, inside = [], False
    for what, rows in sorted(found, key=lambda part: part[1][0][0]):
        first, last = rows[0][0], rows[-1][0]
        pieces = [lines[n][at:].strip(" \t\r") for n, at, hidden in rows if not hidden]
        if what == "quote":
            pieces = [piece.lstrip("> \t") for piece in pieces]
        elif what == "heading":
            depth = len(pieces[0]) - len(pieces[0].lstrip("#"))
            pieces = [pieces[0].strip("# \t")]
            if depth < 3:
                inside = depth == 2 and pieces[0].rstrip(": \t").lower() == "dependencies"
                continue
        if not inside:
            continue
        if what == "quote" and out and out[-1][0] == what and out[-1][2] + 1 == first:  # one quotation of several lines
            _, first, _, said = out.pop()
            pieces.insert(0, said)
        out.append((what, first, last, " ".join(pieces)))
    return [(what, first, last, F.one(_COMMENT.sub(" ", said))) for what, first, last, said in out]


def _lines(text):
    """_parts() less the lines about a request or a need, broken ones too, as fixed_lines.py blanks them; an item's words without its box."""
    parts, out = _parts(text), []
    fixed = {n for item in F.items(text) if item.column is None for n in range(item.first - 1, item.last)} if parts else ()
    for what, first, last, said in parts:
        if first not in fixed:
            box = F._BOX.match(said) if what == "item" else None
            out.append((what, first, last, said[box.end():] if box else said))
    return out


# ---- the keys

def _of_the_prd(key, prd=None, epics=()):
    """The pattern of a key that counts as one of an Epic of the PRD that the Epic <key> belongs to: each that has the form, and each of <epics>, those that the caller knows. <prd>: the key of that PRD;
    without it, <key> less its last number. None where <key> is no key of an Epic of a PRD, and the caller knows none."""
    prd = prd or (key.rpartition("-")[0] if re.fullmatch(_KEY, key) else "")
    forms = [re.escape(prd) + "-[0-9]+"] if re.fullmatch(_KEY, prd) else []
    forms += [re.escape(known) for known in sorted(epics) if re.fullmatch(_KEY, known)]
    return re.compile(_WHOLE % ("(?:%s)" % "|".join(forms))) if forms else None


def _own_key(text):
    """The key in the head of an epic.md, the last where it has several, "" where it has none."""
    lines = text.removeprefix("\ufeff").split("\n")
    found = [m[2] for m in map(_IN_HEAD.match, lines[1:F._front(lines)]) if m]
    return found[-1] if found else ""


# ---- reading

def read(text, key, prd=None, epics=()):
    """[Line] of the epic.md <text> of the Epic <key>, in its order. <prd>, <epics>: the PRD's key, and the keys of its Epics, as the caller knows them."""
    counted, out = _of_the_prd(key, prd, epics), []
    for what, first, last, said in _lines(text) if counted else ():
        opens = keys = None
        if what == "item":
            opens = _NOT_WAITED.match(said)
            keys = _KEYS.match(said, opens.end() if opens else 0)
        behind = said[(keys or opens).end():] if keys or opens else said
        opening, named = (tuple(dict.fromkeys(counted.findall(words))) for words in (keys[0] if keys else "", behind))
        if not opening and not named:
            continue
        if opens:
            says = "named"
        elif not opening:
            says = "names"
        elif _OLD in said.lower():
            says = "old"
        else:
            says = "denied" if _denied(said) else "waits"
        out.append(Line(first + 1, last + 1, says, opening, tuple(k for k in named if k not in opening), tuple(k for k in opening if k in named) if says == "old" else (), said))
    return out


def _denied(said):
    """Whether one sentence of a line holds a form of *wait* and a word that denies. A sentence ends at a `.`, a `!` or a `?` with a blank behind it."""
    return any(_WAIT.search(sentence) and _DENIES.search(sentence) for sentence in re.split(r"(?<=[.!?]) ", said))


# ---- writing, and leaving out

def build(kind, keys, text):
    """One line, as a run writes it: <kind> `waits`, for Epics that are waited for, or `named`, for those that are not."""
    links = ["[[%s]]" % key for key in keys]
    if kind not in ("waits", "named") or not links:
        raise ValueError("no line of the kind %r on %d Epics is written" % (kind, len(links)))
    if kind == "named":
        return "- Not waited for: %s — %s" % (", ".join(links), F.one(text))
    return "- %s: %s" % (" and ".join(filter(None, (", ".join(links[:-1]), links[-1]))), F.one(text))


def left_out(text, prd=None, epics=()):
    """[(its first line, its last, its words)] of each list item under `## Dependencies` that names an Epic of the PRD, or a key of the PRD that no Epic
    has, and of each one that says no more than that the Epic waits for no other (NOTHING), the lines counted from 1. An item set in beneath
    such a one is judged by itself. <prd>, <epics>: as read() has them."""
    prd = _of_the_prd(_own_key(text), prd, epics)
    return [(first + 1, last + 1, said) for what, first, last, said in _lines(text)
            if what == "item" and (prd and prd.search(said) or said.removesuffix(".") in NOTHING)]


def blank(text):
    """<text> with each line emptied of the items that left_out() finds, and no line taken out: for whom an Epic waits is no requirement of it, so a
    change there makes no document out of date."""
    mark = "\ufeff" if text.startswith("\ufeff") else ""
    lines = text[len(mark):].split("\n")
    for first, last, _ in left_out(text):
        for n in range(first - 1, last):
            lines[n] = "\r" if lines[n].endswith("\r") else ""
    return mark + "\n".join(lines)
