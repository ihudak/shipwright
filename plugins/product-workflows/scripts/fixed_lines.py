"""fixed_lines.py -- the nine lines in which two Epics speak about a request or a need: read, built, and blanked in a text.

Epic A asks and Epic B is asked. TABLE holds the nine forms as workflows-core's epic-requests reference gives them, in its section 1; the
self-test of epic-requests.py holds that table and its copies in the formats of the three documents to this one, and tests this file, which
has no command line. It is loaded by path. It opens no file, starts no program and knows no Git: a text goes in, and what stands in it comes out.

  items(text)  each fixed line of a document, and each broken one, as an Item
  fit(rest, known)  the known words that an answer, or a word on one, repeats
  tail(kind, behind, texts)  what such a line says behind the repeated words
  build(kind, ...)  one line, as a run writes it
  blank(text)  the text without the lines that open with the words of the table, for whoever compares two versions of it
  one(text), numbers(name), unseen(char)  one text without its line breaks, an ID by its numbers, whether a character shows nothing

A line counts as a list item of its own, at any depth, in a document's own text: never in the frontmatter, in a code block, in a hidden
comment, in a quotation or in a table. The text of an item runs on over each following line that is neither blank nor opens something else. A
hidden comment that opens a block and never closes hides the rest of the text; one that opens inside an item ends with this item.

What an item says is somebody else's text. `wrong` alone is this file's own, and holds nothing of it.
Python standard library only, 3.9 on.
"""

from __future__ import annotations

import collections
import re
import unicodedata

KINDS = ("asked", "need", "new-epic", "accepted", "changed", "refused", "enough", "not-enough", "settled")
DOCUMENTS = ("design.md", "specification.md", "epic.md")  # the latest first
LONGEST = 10000  # characters of one item

# (the kind, its form, who writes it, what it says), the last three as the cells of a table in markdown hold them.
TABLE = (
    ("asked", "`- Asked of [[B]]: <what>, in its <document>.`", "Epic A", "The request"),
    ("need", "`- [ ] Need not decided: <what>`", "Epic A",
     "Nobody has decided about this need yet. Where an Epic C fits and is still a draft, `— fits [[C]] on <branch>` stands behind it and is no part of its words. A tick says that the need has been decided"),
    ("new-epic", "`- Need for a new Epic: <what>`", "Epic A", "The need waits for a new Epic"),
    ("accepted", "`- Accepted for [[A]]: \"<words>\" — <requirements>`", "Epic B", "Epic B takes the work in as asked, and these requirements hold it"),
    ("changed", "`- Accepted with a change for [[A]]: \"<words>\" — instead: <change> — <requirements>`", "Epic B", "Epic B does something else instead, and these requirements hold it"),
    ("refused", "`- Refused for [[A]]: \"<words>\" — <reason>`", "Epic B", "Epic B does not do the work"),
    ("enough", "`- Change is enough from [[B]]: \"<words>\" — \"<change>\"`", "Epic A", "Epic A accepts this change"),
    ("not-enough", "`- Change is not enough from [[B]]: \"<words>\" — \"<change>\"`", "Epic A", "Epic A does not accept this change"),
    ("settled", "`- Settled with [[B]]: \"<words>\" — <how>`", "Epic A", "Epic A needs nothing more from Epic B for this request"),
)
OPENINGS = dict(zip(KINDS, ("Asked of", "Need not decided", "Need for a new Epic", "Accepted for", "Accepted with a change for", "Refused for",
                            "Change is enough from", "Change is not enough from", "Settled with")))
KEYED = frozenset(KINDS) - {"need", "new-epic"}  # those that name the other Epic
STATING = ("asked", "need", "new-epic")          # those that say themselves what is needed; the others repeat it in quotation marks

Item = collections.namedtuple("Item", "first last kind key box words document fits mark rest raw wrong column")
Item.__doc__ = """One fixed line of a document, or a broken one.
first, last: its lines, counted from 1. kind: one of KINDS, of a broken one the kind that it opens as. key: what stands between its
brackets, whatever that is. box: of a request or an open need " " or "x", and None without a box; a box at any other kind is passed over.
words: what is needed, of the kinds in STATING alone. document: the one a request names. fits: (key, branch) of the draft that an open need
names. mark: (word, key, document, text) of what a run set behind a ticked request, key None where an older mark names none; it is no part of
the words. rest: all that stands behind the colon, with single blanks. raw: its lines as they stand, with their indent and marker, and
without the end of the last one. wrong: None, or what is wrong with it, one sentence. column: only of an item that merely looks like a fixed
line, the place in its line at which it differs, counted from 1; to every other reader, such an item is ordinary text."""

_KEY = r"[A-Z][A-Z0-9_]*(?:-[0-9]+)+"
_DOCUMENT = r"design\.md|specification\.md|epic\.md"
_WHITE = re.compile("[\t\n\x0b\x0c\r \u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]+")  # what shows as a blank, and nothing that shows as none
_OPEN = re.compile(r"(?:%s)(?!\w)" % "|".join("(%s)" % words.replace(" ", r"[ \t]+") for words in OPENINGS.values()))  # its groups are in the order of KINDS
_BOX = re.compile(r"\[([ xX])\][ \t]+")
_ENDS = re.compile(r", in its (`?)(%s)\1\." % _DOCUMENT)
_FITS = re.compile(r" — fits \[\[([^\[\]]+)\]\] on (`?)([^\s`]+)\2$")
_MARK = re.compile(r" — (accepted|refused): (%s) (%s|_conformance\.md), " % (_KEY, _DOCUMENT))
_OLD_MARK = re.compile(r" — (met|declined): ([^\"]*?)(`?)(%s)\3, " % _DOCUMENT)  # as releases before the fixed answers wrote it
_ID = re.compile(r"\[U([0-9]{1,9})(?:/AC([0-9]{1,9})\]|\](?:/\[AC([0-9]{1,9})\])?)(?!/)")
_BRACKET = re.compile(r"\[[^\[\]]+\](?:/\[[^\[\]]+\])?")  # something in an ID's place
_CLOSES = re.compile(r'"(?=, ?["\[]|$)')
_WORK = "in this design:"

_MARKER = re.compile(r"([-*+]|[0-9]{1,9}[.)])(?=[ \t]|$)")
_FENCE = re.compile(r"(`{3,}|~{3,})(.*)$")
_HEADING = re.compile(r"#{1,6}(?:[ \t]|$)")
_COMMENT = "<!--"
_DEEPEST = 100  # list items one inside the other: no person writes more, and each costs time

_ODD = frozenset("\u034f\u115f\u1160\u17b4\u17b5\u180b\u180c\u180d\u180f\u2800\u3164\uffa0")  # invisible, though their category does not say so


def unseen(char):
    """Whether a character shows nothing by itself, or turns or hides others: a control character, an invisible one, one that changes the
    direction of writing, and one that nothing is assigned to."""
    return unicodedata.category(char) in ("Cc", "Cf", "Cn", "Co", "Cs", "Zl", "Zp") or char in _ODD or "\ufe00" <= char <= "\ufe0f" or "\U000e0100" <= char <= "\U000e01ef"


def one(text):
    """<text> with each run of white space as one blank, and none at its ends."""
    return _WHITE.sub(" ", text).strip(" ")


def numbers(name):
    """(2, 3) of `[U02/AC03]` and of `[U02]/[AC03]`, (2,) of `[U02]`: two IDs are one where these are the same. None of anything else."""
    m = _ID.fullmatch(name or "")
    return tuple(int(n) for n in m.groups() if n) if m else None


# ---- the text of a document, block by block

def _past(line, at, col):
    """(the place, the column) of the first character of <line> from <at> on that is no blank; a tab leads to the next multiple of four."""
    while at < len(line) and line[at] in " \t":
        col += 4 - col % 4 if line[at] == "\t" else 1
        at += 1
    return at, col


def _ruled(body):
    """Whether a line is a rule between two sections."""
    marks = body.replace(" ", "").replace("\t", "")
    return len(marks) > 2 and marks[0] in "-*_" and not marks.strip(marks[0])


def _front(lines):
    """How many lines the frontmatter takes, 0 where there is none or none closes it."""
    if lines[0].rstrip() != "---":
        return 0
    return next((n for n in range(1, len(lines)) if lines[n].rstrip() == "---"), -1) + 1


def _blocks(lines):
    """[[whether a list marker stands in front of it, its rows], ...]: the own text of each list item, and each paragraph beside them. A row is
    (the line's index, the place in it at which its text begins, whether it stands in a hidden comment). What is no text is left out:
    frontmatter, code, hidden comments, quotations, tables, headings and rules. Which line belongs to which item follows CommonMark, save that
    a list marker opens an item however far it is set in, where no code block stands."""
    out = []
    held = []     # the column at which the text of each open list item begins, the outermost first
    text = None   # the block that the next line can go on with
    shut = None   # an open code block or hidden comment: (what closes it, the column of the item that it stands in)
    dull = False  # whether the line before belongs to a quotation or a table, which a plain line goes on with
    for n in range(_front(lines), len(lines)):
        line = lines[n].rstrip(" \t\r")
        at, col = _past(line, 0, 0)
        if at == len(line):
            text, dull = None, False
            continue
        if shut and col >= shut[1]:
            if shut[0] == _COMMENT:
                if text:
                    text[1].append((n, at, True))
                if "-->" in line:
                    shut = None
            elif col < shut[1] + 4 and line.startswith(shut[0], at) and not line[at:].strip(shut[0][0]):
                shut = None
            continue
        if shut:  # the item that it stood in has ended, and it with the item
            shut = text = None
        own = False  # whether a list marker of this line stands in front of what is looked at
        while True:
            body, depth = line[at:], sum(col >= c for c in held)
            deep = col - (held[depth - 1] if depth else 0) > 3
            if deep and text is None:  # code by its indent, or what goes on with a quotation or a table
                if not dull:
                    held[depth:] = []
                break
            marker = None if depth >= _DEEPEST or not deep and _ruled(body) else _MARKER.match(body)
            if marker and text is not None and depth == len(held) and (marker.end() == len(body) or marker[1][:-1] and int(marker[1][:-1]) != 1):
                marker = None  # in the middle of a text, a number other than 1 opens no item, nor does a marker with nothing behind it
            if marker:
                held[depth:] = []
                own, text, dull, width = True, None, False, col + marker.end()
                at, col = _past(line, at + marker.end(), width)
                if at == len(line):  # its text begins on the next line
                    held.append(width + 1)
                    text = [True, [(n, at, False)]]
                    out.append(text)
                    break
                held.append(col if col - width < 5 else width + 1)  # five blanks or more: its text is a code block
                continue
            fence = None if deep else _FENCE.match(body)
            if fence and not (fence[1][0] == "`" and "`" in fence[2]):
                held[depth:] = []
                text, dull, shut = None, False, (fence[1], held[-1] if held else 0)
            elif not deep and (body[0] in ">|" or _HEADING.match(body) or _ruled(body)):
                held[depth:] = []
                text, dull = None, body[0] in ">|"
            elif not deep and body.startswith(_COMMENT):
                if text and text[0] and depth == len(held):
                    text[1].append((n, at, True))
                else:
                    held[depth:] = []
                    text, dull = None, False
                if "-->" not in body:
                    shut = (_COMMENT, held[-1] if held else 0)
            elif text is not None:
                text[1].append((n, at, False))
            elif own or not dull:
                held[depth:] = []
                text = [own, [(n, at, False)]]
                out.append(text)
            break
    return out


# ---- the fixed lines among them

def items(text):
    """[Item] of <text>, in its order: each fixed line, and each broken one, which has `wrong`. Broken is an item that opens with the words of the
    table and lacks a part of its form, one of more than LONGEST characters, a line that opens so and is no list item, and an opening that
    differs, up to its brackets or its colon, only in capitals, in the kind of a dash, or in characters that are invisible or not ASCII."""
    lines, out = text.removeprefix("\ufeff").split("\n"), []
    for listed, rows in _blocks(lines):
        found = _item(lines, rows, listed)
        if found:
            out.append(found)
            continue
        starts = [n for n, (line, at, hidden) in enumerate(rows) if n and not hidden and _OPEN.match(lines[line], at)]
        out += [_item(lines, rows[n:end], listed, within=True) for n, end in zip(starts, starts[1:] + [len(rows)])]
    return out


def _item(lines, rows, listed, within=False):
    """The Item that <rows> hold, or None where they are other text; <within>, where they stand in the middle of another one."""
    parts = [(n, at, piece) for n, at, _ in rows for piece in [lines[n][at:].rstrip(" \t\r")] if piece]
    said = " ".join(piece for _, _, piece in parts)
    box = _BOX.match(said)
    opened, place = _OPEN.match(said, box.end() if box else 0), None
    if opened:
        kind, after = KINDS[opened.lastindex - 1], opened.end()
    else:
        like = _like(said, listed)
        if not like:
            return None
        kind, place, after = like
    first, last = rows[0][0] + 1, rows[-1][0] + 1
    raw = "\n".join(lines[first - 1:last]).removesuffix("\r")
    key = words = document = fits = mark = rest = column = wrong = None
    tick = box[1].lower() if box and place is None and kind in ("asked", "need") else None
    if place is not None:
        line, column = _place(parts, place)
        there = '"%s"' % said[place] if said[place].isascii() and said[place].isalpha() else "U+%04X" % ord(said[place])
        wrong = 'its opening only looks like "%s": character %d of line %d is %s' % (OPENINGS[kind], column, line, there)
    elif within:
        column, wrong = rows[0][1] + 1, "it stands in the middle of another text and is no list item of its own"
    elif len(raw) > LONGEST:
        wrong = "it has more than {:,} characters".format(LONGEST)
    elif not listed:
        wrong = "it is no list item of its own: a hyphen and a blank are missing in front of it"
    if len(raw) <= LONGEST:
        key, rest, lacks = _behind(kind, said, after)
        wrong = wrong or lacks
    if not wrong:
        if kind == "asked":
            words, document, mark = _request(rest, tick == "x")
            wrong = None if document else 'it does not end with ", in its <document>.", which is design.md, specification.md or epic.md'
        elif kind == "need":
            m = _FITS.match(rest, max(rest.rfind(" — fits [["), 0))
            words, fits = (rest[:m.start()], (m[1], m[3])) if m else (rest, None)
            wrong = None if tick else "its box `[ ]` is missing"
        elif kind == "new-epic":
            words = rest
        else:
            wrong, other = _unquoted(kind, rest)
            if other is not None:  # the text behind the colon stands at the end of <said>, white space aside
                line, column = _place(parts, len(said.rstrip()) - len(rest) + other)
                wrong += ": character %d of line %d is U+%04X" % (column, line, ord(rest[other]))
        if not wrong and kind in STATING and not words:
            wrong = "it does not say what is needed"
        if wrong:
            words = document = fits = mark = None
    return Item(first, last, kind, key, tick, words, document, fits, mark, rest, raw, wrong, column)


def _place(parts, offset):
    """(the line, the character in it) of a place in the text that <parts> make up, both counted from 1."""
    for n, at, piece in parts:
        if offset <= len(piece):
            return n + 1, at + offset + 1
        offset -= len(piece) + 1
    raise IndexError(offset)


def _like(said, listed):
    """(the kind, the place at which it differs, where its opening words end) of a text that only looks like a fixed line, or None."""
    at, place = 0, None
    while at < len(said) and unseen(said[at]):
        at += 1
    if at:
        place = 0
    if not listed and said[at + 1:at + 2].isspace() and (unicodedata.category(said[at]) == "Pd" or said[at] in "\u2212\u2022"):
        place = 1 if said[0] == "-" else 0  # another dash, or a bullet, in the marker's place; or another blank behind a hyphen
        at += 1
        while said[at:at + 1].isspace():
            at += 1
    if not at and not listed and said[:1] in ("-", "*", "+") and _OPEN.match(said, 1):
        place = at = 1  # no blank behind the marker
    box = _BOX.match(said, at)
    at = box.end() if box else at
    opened = _OPEN.match(said, at) if place is not None else None
    if opened:
        return KINDS[opened.lastindex - 1], place, opened.end()
    for kind, words in OPENINGS.items():
        found = _differs(said, at, words, " [[" if kind in KEYED else ":")
        if found:
            return kind, found[0] if place is None else place, found[1]
    return None


def _differs(said, at, words, close):
    """(the first place at which it differs, where its words end) of a text that opens at <at> as <words> do, with <close> behind them, but for
    capitals, invisible characters, and others outside ASCII; None of any other. At least one letter has to be the right one, since a text in
    another script can have words as long as these."""
    want, first, ends, right, n = words + close, None, None, 0, 0
    while n < len(want):
        if at >= len(said):
            return None
        char, asked = said[at], want[n]
        if n == len(words) and ends is None:
            ends = at
        if char == asked or asked == " " and char == "\t":
            right += asked.isalpha()
        elif not (asked == " " and char.isspace()) and (unseen(char) or unicodedata.category(char) in ("Mn", "Me")):
            first = at if first is None else first
            at += 1
            continue
        else:
            if unicodedata.normalize("NFKC", char).lower() == asked.lower():
                right += asked.isalpha()
            elif char.isascii():
                return None
            first = at if first is None else first
        at += 1
        while asked == " " and said[at:at + 1] in (" ", "\t"):
            at += 1
        n += 1
    return (first, ends) if right and first is not None else None


def _behind(kind, said, at):
    """(the key, the text behind the colon, None), or as much of the two as is there and what is missing."""
    at, key = _past(said, at, 0)[0], None
    if kind in KEYED:
        end = said.find("]]", at + 2) if said.startswith("[[", at) else -1
        key = said[at + 2:end].strip(" \t") if end >= 0 else ""
        if not key:
            return None, None, "no key in [[ ]] stands behind its opening words"
        at = _past(said, end + 2, 0)[0]
    if not said.startswith(":", at):
        return key, None, "no colon stands behind its %s" % ("key" if key else "opening words")
    rest = one(said[at + 1:])
    return key, rest, None if rest else "nothing stands behind its colon"


def _request(rest, ticked):
    """(the words, the document, the mark) of a request, all None where it names no document. Of a ticked one, a whole mark at its end is taken
    off first. The words end at the last place that names a document; where other text stands behind it, they are the whole of <rest>."""
    at, mark = _marked(rest) if ticked else (len(rest), None)
    rest = rest[:at]
    ends = list(_ENDS.finditer(rest))
    if not ends:
        return None, None, None
    return rest[:ends[-1].start()].strip(" ") if ends[-1].end() == len(rest) else rest, ends[-1][2], mark


def _marked(rest):
    """(where the mark begins, (word, key, document, text)): the earliest that stands right behind the name of a document and runs to the end of
    <rest>, else (its length, None). The text of a new one is one closed code span, that of an older one what its quotation marks hold."""
    for end in _ENDS.finditer(rest):
        for form in (_MARK, _OLD_MARK):
            m = form.match(rest, end.end())
            text = rest[m.end():] if m else ""
            if len(text) < 3 or text[0] != '"' or text[-1] != '"':
                continue
            if form is _MARK and _span(text[1:-1]):
                return end.end(), (m[1], m[2], m[3], text[1:-1])
            if form is _OLD_MARK:
                return end.end(), (m[1], next(iter(re.findall(_KEY, m[2])), None), m[4], text[1:-1])
    return len(rest), None


def _span(text):
    """Whether <text> is one code span and nothing else: no run of backticks inside it is as long as the two that hold it."""
    ticks = len(text) - len(text.lstrip("`"))
    inside = text[ticks:-ticks] if ticks else ""
    return bool(inside) and text.endswith("`" * ticks) and inside[-1] != "`" and ticks not in map(len, re.findall("`+", inside))


_LACKED = {"accepted": "the requirements", "changed": "the change and the requirements", "refused": "the reason", "enough": "the change", "not-enough": "the change", "settled": "how"}


_QUOTES = "\u00ab\u00bb\u2018\u2019\u201a\u201b\u201c\u201d\u201e\u201f\u2033\u2036\u2039\u203a\u275d\u275e\u301d\u301e\u301f\uff02'"  # other marks that stand where a `"` has to


def _unquoted(kind, rest):
    """(what an answer, or a word on one, lacks as far as its form alone can tell, the place in <rest> of another kind of quotation mark that stands there in its
    stead), each None where there is none."""
    if rest[0] != '"':
        return 'the words of the request do not stand in quotation marks like this one: "', 0 if rest[0] in _QUOTES else None
    ends = re.search("[%s](?= \u2014 )" % _QUOTES, rest[1:])
    if '"' not in rest[1:]:
        return "the quotation of the words does not end" + (' with a mark like this one: "' if ends else ""), ends and ends.start() + 1
    if '" \u2014 ' not in rest[1:]:
        return 'behind the quotation, " \u2014 " and %s are missing' % _LACKED[kind], None
    return None, None


# ---- what a line repeats, and what it says behind that

def fit(rest, known):
    """(the words, the text behind their closing quotation mark): the longest of the <known> words with which the text behind the first
    quotation mark of <rest> begins, and behind which such a mark stands; None where there are none. Quotation marks, dashes and brackets in
    the words need no sign of their own, since they are compared and never parsed. Both <rest> and the words are as one() gives them."""
    at, best = rest.find('"') + 1, None
    if not at:
        return None
    for words in known:
        if words and (best is None or len(words) > len(best)) and rest.startswith(words + '"', at):
            best = words
    return None if best is None else (best, rest[at + len(best) + 1:])


def tail(kind, behind, texts=()):
    """What an answer, or a word on one, says in <behind>, the text behind the closing quotation mark of the words (fit).
    requirements: [(ID, None) or (None, whole text)], an ID as `[U02/AC03]` or `[U02]`, and as it stands where numbers() knows none in it. A text is
    looked up among <texts>, the live items that can be named so; one that is none of them comes back all the same, up to its closing
    quotation mark, and names nothing. change, reason, how: that part. work: what `in this design:` says in the requirements' place, which a
    design alone may do. wrong: None, or which part is missing."""
    out = {"requirements": [], "change": None, "reason": None, "how": None, "work": None, "wrong": None}
    said, texts = one(behind[3:]) if behind.startswith(" — ") else "", list(texts)
    if not said:
        out["wrong"] = 'behind the quotation, " — " and %s are missing' % _LACKED[kind]
    elif kind in ("refused", "settled"):
        out["reason" if kind == "refused" else "how"] = said
    elif kind in ("enough", "not-enough"):
        if len(said) > 2 and said[0] == said[-1] == '"':
            out["change"] = one(said[1:-1])
        else:
            out["wrong"] = "the change does not stand in quotation marks"
    elif kind == "accepted":
        held = _held(said, texts, False) or _held(said, texts, True)
        if held:
            out["requirements"], out["work"] = held
        else:
            out["wrong"] = _NAMELESS
    elif not said.startswith("instead: "):
        out["wrong"] = "`instead: ` and the change are missing"
    else:
        found = _parted(said[len("instead: "):], texts, False) or _parted(said[len("instead: "):], texts, True)
        if found:
            out["change"], (out["requirements"], out["work"]) = found
        else:
            out["wrong"] = _NAMELESS
    return out


_NAMELESS = "it names no requirement at its end, neither an ID in brackets nor a whole text in quotation marks"


def _parted(text, texts, loose):
    """(the change, the requirements and the work behind it), parted at the last ` — ` behind which such a list or work stands, or None."""
    at = text.rfind(" — ")
    while at > 0:
        held = _held(text[at + 3:], texts, loose)
        if held:
            return text[:at], held
        at = text.rfind(" — ", 0, at + 2)
    return None


def _held(text, texts, loose):
    """(the requirements, the work): one of the two is there. None where <text> is neither."""
    if text.startswith(_WORK):
        work = text[len(_WORK):].strip(" ")
        return ([], work) if work else None
    names = _names(text, texts, loose)
    return (names, None) if names else None


def _names(text, texts, loose):
    """The requirements in a list with commas, as tail() gives them, or None where <text> is no such list; <loose> takes any quotation."""
    out, at = [], 0
    while at < len(text):
        m = _ID.match(text, at) or _BRACKET.match(text, at)
        if m:
            out.append(("[U%s/AC%s]" % (m[1], m[3]) if m.re is _ID and m[3] else m[0], None))
            at = m.end()
        elif text[at] != '"':
            return None
        else:
            known = fit(text[at:], texts)
            end = None if known or not loose else _CLOSES.search(text, at + 2)
            if not known and not end:
                return None
            out.append((None, known[0] if known else text[at + 1:end.start()]))
            at = at + len(known[0]) + 2 if known else end.end()
        if at == len(text):
            return out
        if text[at] != ",":
            return None
        at += 2 if text.startswith(" ", at + 1) else 1
    return None


# ---- writing, and leaving out

def build(kind, key=None, words="", document=None, fits=None, box=None, mark=None, requirements=(), change=None, reason=None, how=None, work=None):
    """One fixed line, as a run writes it. A requirement is one that tail() gives, or a text that is put there as it stands; `work` takes
    the place of all of them. The text of a mark is a code span already."""
    box = (box or " " if kind == "need" else box) if kind in ("asked", "need") else None
    said = "- %s%s%s: " % ("[%s] " % box if box else "", OPENINGS[kind], " [[%s]]" % key if kind in KEYED else "")
    if kind in STATING:
        said += one(words)
        if kind == "asked":
            said += ", in its %s." % document
        if mark:
            said += ' — %s: %s %s, "%s"' % tuple(mark)
        return said + (" — fits [[%s]] on %s" % tuple(fits) if fits else "")
    held = "%s %s" % (_WORK, one(work)) if work else ", ".join(r if isinstance(r, str) else r[0] or '"%s"' % one(r[1]) for r in requirements)
    ends = {"accepted": held, "changed": "instead: %s — %s" % (one(change or ""), held), "refused": one(reason or ""), "settled": one(how or "")}
    return said + '"%s" — %s' % (one(words), ends.get(kind, '"%s"' % one(change or "")))


def blank(text):
    """<text> with each line emptied of every item that opens with the words of the table, broken or not, and no line taken out: a fixed line
    makes no document out of date. An item that only looks like one (Item.column) stays, since it is ordinary text."""
    mark = "\ufeff" if text.startswith("\ufeff") else ""
    lines = text[len(mark):].split("\n")
    for item in items(text):
        for n in range(item.first - 1, item.last) if item.column is None else ():
            lines[n] = "\r" if lines[n].endswith("\r") else ""
    return mark + "\n".join(lines)
