#!/usr/bin/env python3
"""spec-items.py — puts edits into the stories, criteria and test cases of a specification.md, by their IDs.

  spec-items.py <specification.md> --edits <file> --base <version>|none [--copy <file>] [--date YYYY-MM-DD] [--check]
  spec-items.py --help | --selftest

It numbers what is new, keeps every citation on the item it names, and writes the whole file or nothing. What a text should
say, and whether a change is one of wording or of meaning, is its caller's to decide.

--base is the merged version, the copy that was archived before the first edit: none of its items is renumbered, dropped or
used again. `none` says that no version has merged: the numbers of a story, of its criteria and of their cases then run on
without a gap, whatever is put in or taken out. A file whose header says `Published: yes` is refused with `none`.

The edits, one behind the other, each opened by a line of its own:

  @@ text <id>              the words up to a line `@@ to` become those behind it. They stand once in this item, or in one below,
                            and in one title or text of it. In an item that is not live, only a `- [ ]` line and an
                            `ARD deviation:` line are changed so, to the same line with `- [x] ` and words behind it
  @@ text                   the same outside every item: in the scope, the terms, the notes
  @@ rewrite <id>           the item gets this title and text. A criterion or a story keeps its questions, its departures and what
                            stands below it, save where cases are given, which take the place of its cases
  @@ add <id> [as <name>] [after <id>]
                            a new criterion below a story, or cases below a criterion, behind the last one there, or behind
                            the one named, where no item of the base follows it
                            <name> is for the edits of this call that speak of the new item. Of cases it takes one alone: give
                            each case that needs a name an `@@ add` of its own
  @@ add story [as <name>] [after <id>]
                            its criteria follow, each an `@@ add <name>`
  @@ supersede <id> as <name>
                            a copy with all live items below it gets the next number, and the old one the base's text and the marker.
                            Edits of the copy follow, by its name
  @@ withdraw <id>          the reason in one line; the old one gets the base's text and the marker
  @@ drop <id>              an item that the base does not hold. Where it stood in the place of one, that one is live again
  @@ revive <id>            takes back a withdrawal that the base does not hold. An item that is live again has open what was
                            ticked with `closed with`, as in the base

An <id> is U01, U01/AC02 or U01/AC02/TC03, and always, in the edits' own texts too, the number that the item had before this
call. A new item has none: it goes by its <name>, small letters and hyphens, given anywhere in the same call and good for it
alone. `refused` stands for an id everywhere, `refused/TC02` for the second case given with it, and [{refused}] in a text
becomes the citation, in the form that fits its place. In the next call, use the number that this one printed. An ID in a new
text that names no item is refused, unless it is another specification's.

The first line below `add` or `rewrite` is the title, without its number, what follows is the text, and then the cases, a line
for each part, which can go on in the lines below it. In cases given with their criterion, [TC01] is the first of them:

  T: <title> — <category>
  P: <preconditions>
  S: <step>                 one line for each step
  E: <expected result>

A citation goes with its item: [AC05], [U01/AC05] and [U01]/[AC05], with a case behind them or without. One of an item that
is superseded names the new one from now on. In these places it goes on naming the old one: a text that is not live, a ticked
line, the notes under `## Engineering review` and `## Refinement notes`, and the requirements of a line `- Accepted for`.
Not changed at all are the IDs in backticks and in the words of the fixed lines between two Epics, and another specification's:
those right behind [[KEY]] or `PRD-level specification`, those behind `its` or `whose` in a sentence that names one of the two,
and those with `of its specification` or `of [[KEY]]` behind them.

It prints a line for each thing it did, with the numbers as they are now: `new`, `edited`, `superseded`, `withdrawn`, `dropped`,
`live again`, and `moved` for a number that is another one. The lines of the places to read name lines of the file as written:

  now      what names the new item in the place of a superseded one
  cited    a live text that names an item which is not live any more
  range    a range of which an end or a member is another one
  left     an ID left as it stands, though an item of this file with that ID has moved
  look     an ID that can be read in two ways, or that was changed in a sentence which names another specification too

--copy names an earlier copy of the file, against which a caller compares: its items take the numbers that they have now, and
those that are dropped go, so that an ID means the same in both. With --check nothing is written.
Exit 0: written. Exit 2: nothing was written, and stderr holds a line for each reason, with the line of the edits it is about.
Python standard library only, 3.9 on.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
import importlib.util
import io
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



def _load(name):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


F = _load("fixed_lines")  # the lines in which two Epics speak about a request or a need: which line is one, it alone says

KINDS = {"U": 0, "AC": 1, "TC": 2}
LETTERS = ("U", "AC", "TC")
STORY = re.compile(r"### \[U(\d+)\]: (.*)$")
CRITERION = re.compile(r"#### \[AC(\d+)\]: (.*)$")
CASE = re.compile(r"\*\*\[TC(\d+)\]: (.*?):\*\*(.*)$")
LOOKS = re.compile(r"\s*(?:#{1,6}\s*\[(?:U|AC|TC)\d+\]|\*\*\[TC\d+\])")  # what looks like the heading of an item
MARKER = re.compile(r" — (?:Superseded by \[(?:U|AC|TC)\d+\], |Withdrawn \d{4}-\d\d-\d\d).*$")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")
TOKEN = re.compile(r"\[\{(?P<name>[a-z][a-z0-9-]*(?:/AC\d+)?(?:/TC\d+)?)\}\]"
                   r"|\[(?:U\d+/)?(?P<first>AC\d+) ?[–—-] ?(?:U\d+/)?(?P<last>AC\d+)\]"
                   r"|\[(?P<path>(?:U|AC|TC)\d+(?:/(?:AC|TC)\d+)*)\]")
NEXT = re.compile(r"(/| )\[((?:AC|TC)\d+(?:/TC\d+)?)\]")
IDENT = re.compile(r"\[?(U\d+(?:/AC\d+(?:/TC\d+)?)?|[a-z][a-z0-9-]*(?:/AC\d+)?(?:/TC\d+)?)\]?$")
NAME = re.compile(r"[a-z][a-z0-9-]*$")
RANGE = re.compile(r"\s*(?:to|through|–|—|-|\.\.)\s*$")
CHAIN = re.compile(r"(?:,? and |,? or | to |, )$")
TICKED = re.compile(r"\s*[-*] \[[xX]\] ")
OWN_LINE = re.compile(r"\s*- (?:\[[ xX]\] |ARD deviation:)")  # a line that a new text of its item leaves standing
HISTORY = re.compile(r"## (?:Engineering review|Refinement notes)\b")
# what makes a citation another specification's: the key of an Epic or those words right before it, other citations between
# them or not; `its`, in a sentence that names an Epic; or those words behind it
SEVERAL = r"(?:\[[^\[\]\n]*\](?:/\[[^\[\]\n]*\])*(?:,\s*| )(?:and |or |to )?)*"
THEIRS = re.compile(r"(?:\[\[[^\[\]\n]+\]\](?:['’]s)?|PRD-level(?: specification)?)[,:]?\s*\(?" + SEVERAL + "$")
ITS = re.compile(r"(?:\[\[[^\[\]\n]+\]\]|PRD-level).*\b(?:its|their|whose) \(?" + SEVERAL + "$")
BEHIND = re.compile(r"(?:(?:,? and |,? or | to |, )\[[^\[\]\n]*\](?:/\[[^\[\]\n]*\])*)* of (?:(?:its|their) specification|the specification of |\[\[)")
ENDS = ("\n", ". ", "? ", "! ")


class Refused(Exception):
    """Why an edit cannot be made, in one line."""


class Cite:
    """An ID as it stands in a text. item: what it names here, or None; others: what else it could mean."""

    def __init__(self, words, item=None, levels=None, joints=(), name=None):
        self.words, self.item, self.levels, self.joints, self.name = words, item, levels, joints, name
        self.others, self.theirs, self.near, self.past, self.edit, self.answer = [], False, False, False, None, False  # near: the sentence names another
        # specification too; past: it tells what was, and goes on naming the old item


class Item:
    """A story, a criterion or a test case. seen: the number by which the edits name it, inside the one above it."""

    def __init__(self, level, seen, title, up=None):
        self.level, self.seen, self.title, self.up = level, seen, title, up
        self.text, self.kids, self.tail = [], [], []  # tail: what stands behind the last kid and is none, such as open questions
        self.rest, self.marker = "", None  # rest: words behind the heading of a case that are no marker
        self.fixed, self.now, self.width, self.line = False, None, 2, None  # fixed: the base holds it; now: its new number
        self.heir, self.name, self.fate = None, None, None  # heir: the item that citations of this one name from now on

    def dead(self):
        return self.marker is not None or self.up is not None and self.up.dead()

    def gone(self):
        return self.fate == "dropped" or self.up is not None and self.up.gone()

    def path(self, number="seen"):
        return (self.up.path(number) if self.up is not None else ()) + (getattr(self, number),)

    def moved(self):
        return self.gone() or self.heir is not None or self.path() != self.path("now")

    def known(self):
        """An item by the name or the number that the edits have for it."""
        item, below = self, ""
        while item.name is None and None in item.path():
            if item.up is None:
                return "a new item"
            below = ("/%s%02d" % (LETTERS[item.level], item.seen) if item.seen else " (a new item)") + below
            item = item.up
        return (item.name or shown(item.path())) + below

    def __iter__(self):
        yield self
        for kid in self.kids:
            yield from kid


def shown(path):
    return "[%s]" % "/".join("%s%02d" % (LETTERS[i], n) for i, n in enumerate(path))


def words_of(chunks):
    return "".join(c if isinstance(c, str) else c.words for c in chunks or ())


class Doc:
    """parts: the text outside every story, a list of chunks, and the stories, in the order of the file."""

    def __init__(self, text, where=""):
        self.parts, self.names, self.coming = [], {}, {}  # coming: the names that the edits give, with the line of each
        self.edit = None
        self._outline(text, where)
        self._twice(where)
        self.parts = [p if isinstance(p, Item) else [p] for p in self.parts]
        for item in list(self.items()):
            for piece in ("title", "text", "tail"):
                setattr(item, piece, self.chunks(getattr(item, piece), item))
            if item.marker is not None:
                item.marker = self.chunks(item.marker, item)
        self.parts = [p if isinstance(p, Item) else self.chunks(p[0], None) for p in self.parts]

    def _outline(self, text, where):
        story = criterion = case = tail = code = None  # tail: the item whose tail the lines go to
        parts = [""]
        for n, line in enumerate(text.splitlines(True), 1):
            bare, fence = line.rstrip("\n"), FENCE.match(line)
            if fence and (code is None or bare.strip().startswith(code) and not bare.strip().strip(code[0])):
                code = fence.group(1) if code is None else None
            plain = code is None and not fence
            head = re.match(r"(#{1,6}) ", line) if plain else None
            level = len(head.group(1)) if head else None
            found = (STORY.match(bare) or story is not None and CRITERION.match(bare) or criterion is not None and CASE.match(bare) or None) if plain else None
            if plain and not found and LOOKS.match(bare):
                raise Refused("%sline %d looks like the heading of an item and is none, by its form or its place: %s" % (where, n, bare.strip()[:70]))
            if found and found.re is STORY:
                story, criterion, case, tail = self._item(0, found, None, n), None, None, None
                parts.append(story)
            elif found and found.re is CRITERION:
                if tail is story and story.tail:  # it stood between two criteria after all
                    if criterion.tail or not criterion.kids:
                        criterion.__dict__["tail" if criterion.kids else "text"] += story.tail
                    else:
                        criterion.tail = story.tail
                    story.tail = ""
                criterion, case, tail = self._item(1, found, story, n), None, None
                story.kids.append(criterion)
            elif found:
                if criterion.tail:
                    criterion.kids[-1].text += criterion.tail
                    criterion.tail = ""
                case, tail = self._item(2, found, criterion, n), None
                criterion.kids.append(case)
            elif story is not None and (level is not None and level <= 3 or plain and bare.strip() == "---"):
                story = criterion = case = tail = None
                parts.append(line)
            elif story is None:
                if isinstance(parts[-1], Item):
                    parts.append("")
                parts[-1] += line
            else:
                if level == 4 and criterion is not None:
                    tail = story
                elif level is not None and case is not None and tail is None:
                    tail = criterion
                if tail is not None:
                    tail.tail += line
                else:
                    (case or criterion or story).text += line
        self.parts = parts

    @staticmethod
    def _item(level, found, up, line):
        title, rest, marker = found.group(2), "", None
        if level == 2:
            rest = found.group(3)
            if MARKER.match(rest):
                rest, marker = "", rest
        elif MARKER.search(title):
            at = MARKER.search(title).start()
            title, marker = title[:at], title[at:]
        item = Item(level, int(found.group(1)), title, up)
        item.text, item.tail, item.rest, item.marker, item.width, item.line = "", "", rest, marker, len(found.group(1)), line
        return item

    def _twice(self, where):
        held = {}
        for item in self.items():
            if item.path() in held:
                raise Refused("%s%s stands twice, in lines %d and %d" % (where, shown(item.path()), held[item.path()], item.line))
            held[item.path()] = item.line

    def items(self):
        for part in self.parts:
            if isinstance(part, Item):
                yield from part

    def find(self, path, item=None):
        """The item with these numbers, as they were before the call, below `item` or from the stories on."""
        kids = [p for p in self.parts if isinstance(p, Item)] if item is None else item.kids
        for number in path:
            item = next((k for k in kids if k.seen == number), None)
            if item is None:
                return None
            kids = item.kids
        return item

    def named(self, name):
        """The item that a name of the edits stands for, with the numbers behind it."""
        first, *rest = name.split("/")
        item = self.names.get(first)
        if item is None:
            if first not in self.coming:
                raise Refused("no item is named %s here; a name lasts for one call" % first)
            raise Refused("%s has its name from line %d, which is made later or was refused" % (first, self.coming[first]))
        for part in rest:
            kind, number = re.match(r"([A-Z]+)(\d+)$", part).groups()
            item = next((k for k in item.kids if k.level == KINDS[kind] and k.seen == int(number)), None)
            if item is None:
                raise Refused("%s has no %s" % (first, part))
        return item

    def item(self, ident):
        m = IDENT.match(ident)
        if not m:
            raise Refused("%s is no ID and no name" % ident)
        ident = m.group(1)
        found = self.named(ident) if ident[0] != "U" else self.find([int(re.sub(r"\D", "", p)) for p in ident.split("/")])
        if found is None:
            raise Refused("the file holds no [%s], by the numbers from before this call and less what was dropped" % ident)
        if found.gone():
            raise Refused("%s was dropped by an edit above" % ident)
        return found

    def chunks(self, text, item, lead="", trail=""):
        """The text with each ID in it as a Cite. lead, trail: what stands around it."""
        said, out, end = lead + text + trail, [], len(lead)
        read = end  # up to here IDs are read, text or not: the half of one is none
        fixed = self._fixed(said)
        before = None  # the citation before this one, and where it ends
        for m in TOKEN.finditer(said):
            if m.start() < read or m.end() > len(lead) + len(text):
                continue
            stop, cite = m.end(), None
            if m.group("name"):
                if self.edit is None:
                    continue
                if m.group("name").split("/")[0] not in self.coming:
                    self.named(m.group("name"))
                cite = Cite(m.group(0), name=m.group("name"))
            elif m.group("first"):
                scope = self.find([int(re.sub(r"\D", "", m.group(0)[1:].split("/")[0]))]) if m.group(0)[1] == "U" else item
                while scope is not None and scope.level > 0:
                    scope = scope.up
                first, last = (int(m.group(k)[2:]) for k in ("first", "last"))
                cite = Cite(m.group(0))
                cite.others = [k for k in scope.kids if k.seen is not None and first <= k.seen <= last] if scope is not None else []
                if not cite.others:
                    continue
            else:
                parts, joints = m.group("path").split("/"), []
                joints = ["/"] * (len(parts) - 1)
                kinds = [KINDS[re.match("[A-Z]+", p).group(0)] for p in parts]
                if kinds != list(range(kinds[0], kinds[0] + len(kinds))):
                    continue
                while True:
                    more = NEXT.match(said, stop)
                    if not more or more.end() > len(lead) + len(text) or KINDS[re.match("[A-Z]+", more.group(2)).group(0)] != kinds[-1] + 1:
                        break
                    for k, part in enumerate(more.group(2).split("/")):
                        joints.append("/" if k else "]%s[" % more.group(1))
                        parts.append(part)
                        kinds.append(KINDS[re.match("[A-Z]+", part).group(0)])
                    stop = more.end()
                read = stop
                cite = self._cite(said, m.start(), stop, item, parts, kinds, joints, before, next((f for f in fixed if f[0] <= m.start() < f[1]), None))
                if cite is None:
                    continue
                before = (cite, stop)
            cite.edit = self.edit
            out += [said[end:m.start()], cite]
            end = read = stop
        return out + [said[end:len(lead) + len(text)]]

    @staticmethod
    def _fixed(said):
        """(where it begins, where it ends, its kind) of each fixed line between two Epics."""
        if "- " not in said:
            return []
        whole = said if re.match(r"---\n[a-z_]+:", said) else "\n" + said  # a rule at the head of a part is no frontmatter
        at = [0]
        for line in whole.split("\n"):
            at.append(at[-1] + len(line) + 1)
        more = len(whole) - len(said)
        return [(at[i.first - 1] - more, at[i.last] - 1 - more, i.kind) for i in F.items(whole) if not i.column]

    def _cite(self, said, start, stop, item, parts, kinds, joints, before, fixed):
        """One ID of a text, and what it means there; None for one that is text like any other."""
        words, numbers = said[start:stop], [int(re.sub(r"\D", "", p)) for p in parts]
        line = said[said.rfind("\n", 0, start) + 1:start]
        closes = said.find("\n", stop)
        rest = said[stop:closes if closes >= 0 else len(said)]
        opens = max([line.rfind(s) + len(s) for s in ENDS if s in line] or [0])
        ends = min([rest.find(s) for s in ENDS if s in rest] or [len(rest)])
        cite = Cite(words, None, kinds, joints)
        answer = bool(fixed and fixed[2] in ("accepted", "changed") and " — " in said[fixed[0]:start] and " — " not in said[stop:fixed[1]])  # the requirements that it names
        cite.answer = answer
        coded = any(m.start() < len(line) < m.end() for m in re.finditer(r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)", line + words + rest))
        cite.theirs = bool(coded or fixed and not answer or THEIRS.search(line[opens:]) or ITS.search(line[opens:]) or BEHIND.match(rest) and ("[[" in line[opens:] + rest[:ends] or "PRD-level" in line[opens:]))
        cite.near = "[[" in line[opens:] + rest[:ends] or "PRD-level" in line[opens:] + rest[:ends]
        section = re.findall(r"^## .*$", said[:start], re.M) if item is None else []
        cite.past = answer or bool(TICKED.match(line)) or bool(section and HISTORY.match(section[-1]))
        if answer:
            cite.near = False
        scope = item
        if kinds[0] == 0:
            cite.item = self.find(numbers)
        else:
            while scope is not None and scope.level >= kinds[0]:
                scope = scope.up
            if scope is not None and scope.level == kinds[0] - 1:
                cite.item = self.find(numbers, scope)
            if before is not None and before[0].item is not None and CHAIN.match(said[before[1]:start]):  # `[U01/AC01], [AC02]`: whose?
                up = before[0].item
                while up is not None and up.level >= kinds[0]:
                    up = up.up
                other = self.find(numbers, up) if up is not None and up.level == kinds[0] - 1 else None
                if other is not None and other is not cite.item:
                    cite.others = [other]
        if self.edit is not None and cite.item is None and not cite.theirs:
            raise Refused("the text names %s, which is no item here: an ID is the number from before this call, in full outside its story, and a new item is cited by its name, [{name}]. One of another specification stands right behind [[KEY]] or `PRD-level specification`, or has `of its specification` or `of [[KEY]]` behind it" % words)
        if cite.item is None and not cite.others:
            if item is not None or kinds[0] == 0:
                return None
            cite.others = [i for i in self.items() if i.level == kinds[-1] and i.seen == numbers[-1]]
            return cite if cite.others and not cite.theirs else None
        return cite


def joined(chunks):
    """Neighbouring texts as one."""
    out = [""]
    for c in chunks:
        if isinstance(c, str) and isinstance(out[-1], str):
            out[-1] += c
        else:
            out.append(c)
    return out if isinstance(out[-1], str) else out + [""]


def exchange(chunks, at, end, new):
    """The chunks with the words from `at` to `end` changed for the chunks `new`."""
    out, pos, done = [], 0, False
    for c in chunks:
        words = c if isinstance(c, str) else c.words
        first, last = pos, pos + len(words)
        pos = last
        if last < at or first > end or not words:
            out.append(c)
            continue
        if not isinstance(c, str):
            if last <= at or first >= end:
                if first >= end and not done:
                    out, done = out + new, True
                out.append(c)
                continue
            if first < at or last > end:
                raise Refused("the words cut the ID %s in two" % c.words)
        elif first < at:
            out.append(c[:at - first])
        if not done and last >= at and (last > at or not isinstance(c, str)):
            out, done = out + new, True
        if isinstance(c, str) and last > end:
            out.append(c[max(0, end - first):])
    return joined(out if done else out + new)


def ticks(old, new):
    """Whether the new lines are the old ones with questions and departures ticked."""
    a, b = old.split("\n"), new.split("\n")
    core = lambda l: re.match(r"(\s*- )(?:\[ \] (.+)|(ARD deviation:.*))$", l)
    return len(a) == len(b) and all(x == y or core(x) and y.startswith(core(x).group(1) + "[x] " + (core(x).group(2) or core(x).group(3)).rstrip()) for x, y in zip(a, b))


def with_ticks(was, now):
    """The base's text with the ticks that stand in the file already."""
    lines = was.split("\n")
    for done in [l for l in now.split("\n") if TICKED.match(l)]:
        fits = [i for i, line in enumerate(lines) if line != done and ticks(line, done)]
        if fits and done not in was.split("\n"):
            lines[max(fits, key=lambda i: len(lines[i]))] = done
    return "\n".join(lines)


def reopened(was, now):
    """The text of an item that is live again: what was closed with it is open, as in the base."""
    lines, held = now.split("\n"), was.split("\n")
    for i, line in enumerate(lines):
        fits = [w for w in held if w != line and ticks(w, line)]
        if TICKED.match(line) and "closed with" in line and fits:
            lines[i] = max(fits, key=len)
    return "\n".join(lines)


class Run:
    def __init__(self, doc, base, date):
        self.doc, self.base, self.date, self.line = doc, base, date, 1
        self.copied = False  # an earlier copy is written, in which an ID of what was dropped is to be none that lives
        self.told, self.dropped = [], []  # what was done to items that stood before; (item, the line of the edit)
        self.start = {i.path(): i for i in doc.items()}
        self.ended = {id(i) for i in doc.items() if i.dead()}  # not live before, so nothing is said of a citation of it
        if base is not None:
            held = {i.path(): i for i in base.items()}
            lost = [shown(p) for p in held if p not in self.start]
            if lost:
                raise Refused("the base holds %s, and the file does not" % ", ".join(lost[:5]))
            for path, was in held.items():
                self.start[path].fixed = True
                if not was.dead():
                    self.ended.discard(id(self.start[path]))
            for item in list(doc.items()):  # what an earlier call has replaced
                if item.marker and words_of(item.marker).startswith(" — Superseded by") and held.get(item.path()) is not None and held[item.path()].marker is None:
                    new = next((c.item for c in item.marker if isinstance(c, Cite)), None)
                    if new is not None:
                        item.heir = new
                        self.pair(item, new)

    # -- the edits

    def scope(self, up):
        return up.kids if up is not None else [p for p in self.doc.parts if isinstance(p, Item)]

    def alive(self, item):
        if item.dead():
            raise Refused("%s is not live" % item.known())
        return item

    def text(self, target, old, new):
        if not old:
            raise Refused("the words to look for are missing")
        doc, closed = self.doc, target is not None and target.dead()
        if target is None:
            homes = [(doc.parts, i, None) for i, p in enumerate(doc.parts) if not isinstance(p, Item)]
        else:
            homes = [(i, piece, i) for i in target if closed or not i.dead() for piece in ("title", "text", "tail")]
        get = lambda home, key: home[key] if isinstance(home, list) else getattr(home, key)
        hits = [(h, k, i) for h, k, i in homes if old in words_of(get(h, k))]
        count = sum(words_of(get(h, k)).count(old) for h, k, _ in hits)
        where = "outside the items" if target is None else "in %s" % target.known()
        if closed and count != 1:
            raise Refused("%s is not live, and the words stand %d times in it" % (target.known(), count))
        if count != 1:
            raise Refused("the words stand %d times %s: give more of them" % (count, where) if count else "the words are not there, %s, in one title or text" % where)
        home, key, item = hits[0]
        held = words_of(get(home, key))
        at = held.index(old)
        end = at + len(old)
        if closed:
            if not ticks(held, held[:at] + new + held[end:]):
                raise Refused("%s is not live: a `- [ ]` line and an `ARD deviation:` line in it are ticked, with words behind them, and nothing else is changed" % target.known())
            setattr(home, key, exchange(get(home, key), at, end, doc.chunks(new, item, held[:at], held[end:])))
        else:
            changed = exchange(get(home, key), at, end, doc.chunks(new, item, held[:at], held[end:]))
            home.__setitem__(key, changed) if isinstance(home, list) else setattr(home, key, changed)
        self.told.append(("edited", item))

    def put(self, item, after):
        """A new item behind `after`, or behind the last one of its scope."""
        doc, scope = self.doc, self.scope(item.up)
        if after is not None:
            if after not in scope:
                raise Refused("%s does not stand among the items that the new one joins" % after.known())
            behind = [i for i in scope[scope.index(after) + 1:] if i.fixed]
            if behind:
                raise Refused("items that the base holds follow there, %s first, and none of them is renumbered" % behind[0].known())
        before = after or (scope[-1] if scope else None)
        if before is not None and item.level == 2 and before is scope[-1]:  # questions that a text has put below the last case
            m = re.search(r"^#{5,6} ", words_of(before.text), re.M)
            if m:
                held, edit, doc.edit = words_of(before.text), doc.edit, None
                before.text, item.up.tail = doc.chunks(held[:m.start()], before), joined(doc.chunks(held[m.start():], item.up) + item.up.tail)
                doc.edit = edit
                self.close(item.up, "tail")
        if before is not None:
            self.blank(before)
        if item.up is not None:
            up = item.up
            if before is None:
                held = words_of(up.text)
                ahead = re.search(r"^#### ", held, re.M) if item.level == 1 else None
                if ahead:
                    up.tail = joined(doc.chunks(held[ahead.start():], up) + up.tail)
                    up.text = doc.chunks(held[:ahead.start()], up)
                self.close(up, "text")
                if item.level == 2 and not re.search(r"^##### Test cases\s*$", held, re.M):
                    up.text = joined(up.text + ["##### Test cases\n\n"])
            up.kids.insert(0 if before is None else scope.index(before) + 1, item)
        elif before is not None:
            at = doc.parts.index(before) + 1
            doc.parts[at:at] = [["---\n\n"], item]
        else:
            at = next((i for i, p in enumerate(doc.parts) if re.search(r"^## User stories\s*$", words_of(p), re.M)), None)
            if at is None:
                raise Refused("the file has no section `## User stories`")
            words = words_of(doc.parts[at])
            opens = re.search(r"^## User stories\s*$", words, re.M).end()
            m = re.search(r"^(?:---\s*\n\s*)?## ", words[opens:], re.M)
            cut = opens + m.start() if m else len(words)
            edit, doc.edit = doc.edit, None
            doc.parts[at:at + 1] = [doc.chunks(words[:cut].rstrip("\n") + "\n\n", None), item, doc.chunks(words[cut:], None)]
            doc.edit = edit

    @staticmethod
    def close(item, piece):
        """A blank line behind this text."""
        chunks = getattr(item, piece)
        chunks[-1] += "" if chunks[-1].endswith("\n\n") else "\n" if chunks[-1].endswith("\n") else "\n\n"

    def blank(self, item):
        while item.kids and not words_of(item.tail):
            item = item.kids[-1]
        self.close(item, "tail" if words_of(item.tail) else "text")

    def cases(self, up, cases, after=None, counted=False):
        """New cases below a criterion. Each has its place before any text is read, so that one can cite the next."""
        made = []
        counted = counted or up.fate in ("new", "copy")
        for case in cases:
            item = Item(2, max([k.seen or 0 for k in up.kids] or [0]) + 1 if counted else None, [], up)
            item.fate, item.text = "new", [""]
            self.put(item, after)
            after = item if after is not None else None
            made.append(item)
        for item, case in zip(made, cases):
            self.write_case(item, case)
        return made

    def write_case(self, item, case):
        steps = " ".join("%d. %s" % (n, s) for n, s in enumerate(case["S"], 1))
        title, text = self.doc.chunks(case["T"], item), self.doc.chunks("- *Preconditions:* %s\n- *Steps:* %s\n- *Expected result:* %s\n\n" % (case["P"], steps, case["E"]), item)
        item.title, item.text = title, text

    def add(self, up, name, after, title, text, cases):
        level = 0 if up is None else up.level + 1
        if up is not None:
            self.alive(up)
        if level == 3:
            raise Refused("nothing stands below a test case")
        if level == 2:
            if title is not None or not cases:
                raise Refused("below a criterion stand cases alone, each opened by a line `T:`")
            if name is not None and len(cases) > 1:
                raise Refused("one name for %d cases: give each an edit of its own" % len(cases))
            made = self.cases(up, cases, after)
            self.call(made[0], name)
            return
        if not title or not text:
            raise Refused("a title in the first line, and a text below it")
        if cases and level == 0:
            raise Refused("a story has no cases of its own: add its criteria below it, by its name")
        seen = max([k.seen or 0 for k in up.kids] or [0]) + 1 if level and up.fate in ("new", "copy") else None
        item = Item(level, seen, [], up)
        item.fate, item.text = "new", [""]
        self.put(item, after)
        self.call(item, name)
        item.title, item.text = self.doc.chunks(title, item), self.doc.chunks("\n%s\n\n" % text, item)
        if cases:
            self.cases(item, cases)

    def call(self, item, name):
        if name is not None:
            self.doc.names[name], item.name = item, name

    def rewrite(self, item, title, text, cases):
        self.alive(item)
        if item.level == 2:
            if title is not None or len(cases) != 1:
                raise Refused("a case is given by its four parts, `T:`, `P:`, `S:` and `E:`")
            self.write_case(item, cases[0])
        else:
            if not title or not text:
                raise Refused("a title in the first line, and a text below it")
            if cases and item.level == 0:
                raise Refused("a story has no cases of its own")
            if cases and any(k.fixed for k in item.kids):
                raise Refused("the base holds cases of %s: replace or withdraw them one by one" % item.known())
            held, kept = words_of(item.text).split("\n"), []
            for i, line in enumerate(held):  # its questions, its departures and what stands below a heading
                if re.match(r"#{1,6} ", line) or OWN_LINE.match(line):
                    kept = held[i:]
                    break
            new = self.doc.chunks("\n%s\n\n" % text, item)
            title, edit, self.doc.edit = self.doc.chunks(title, item), self.doc.edit, None
            item.title, item.text = title, joined(new + self.doc.chunks("\n".join(kept), item))
            self.doc.edit = edit
            if cases:
                held, item.kids = item.kids, []
                for kid in held:
                    kid.fate = "dropped"
                    self.dropped.append((kid, self.line))
                for made in self.cases(item, cases, counted=True):
                    same = [k for k in held if words_of(k.title) == words_of(made.title)]
                    if len(same) == 1:
                        same[0].heir = made
        self.told.append(("edited", item))

    def merged(self, item):
        if self.base is None:
            raise Refused("no version has merged, so nothing is replaced or withdrawn: edit it or drop it")
        self.alive(item)
        if not item.fixed:
            raise Refused("the base does not hold %s: edit it, or drop it" % item.known())

    def restore(self, item):
        """The base's words for an item that is live no longer, with the questions that are ticked already."""
        was, edit = self.base.find(item.path()), self.doc.edit
        self.doc.edit = None
        item.title, item.rest = self.doc.chunks(words_of(was.title), item), was.rest
        for piece in ("text", "tail"):
            setattr(item, piece, self.doc.chunks(with_ticks(words_of(getattr(was, piece)), words_of(getattr(item, piece))), item))
        self.doc.edit = edit
        for kid in item.kids:
            if not kid.fixed:
                kid.fate = "dropped"
        stays = {k.seen: k for k in item.kids if k.fixed}
        item.kids = [stays[k.seen] for k in was.kids]
        for kid, old in zip(item.kids, was.kids):
            kid.marker, kid.fate = [words_of(old.marker)] if old.marker else None, None
            self.restore(kid)

    def copy(self, item, up):
        new = Item(item.level, item.seen, list(item.title), up)
        new.text, new.tail, new.rest, new.fate = list(item.text), list(item.tail), item.rest, "copy"
        new.kids = [self.copy(k, new) for k in item.kids if k.marker is None]
        item.heir = new
        return new

    def supersede(self, item, name):
        self.merged(item)
        new = self.copy(item, item.up)
        self.put(new, None)
        self.call(new, name)
        self.restore(item)
        self.blank(item)  # the base's words again, which end the file where nothing stood behind them
        item.marker = [" — Superseded by ", Cite("", new, [item.level]), ", %s" % self.date]
        item.fate = "superseded"
        self.told.append(("superseded", item))

    def withdraw(self, item, reason):
        self.merged(item)
        if not reason or "\n" in reason:
            raise Refused("the reason, in one line")
        marker = self.doc.chunks(" — Withdrawn %s: %s" % (self.date, reason), item)
        for up in list(item):  # what replaced an item below it goes too, and citations name the old one, which is not live
            for kid in up.kids:
                old = None if kid.fixed else self.replaced(kid, up.kids)
                if old is not None:
                    self.back(kid, old)
        self.dropped += [(kid, self.line) for kid in item if kid is not item and not kid.fixed]
        self.restore(item)
        item.marker, item.fate = marker, "withdrawn"
        self.told.append(("withdrawn", item))

    def revive(self, item):
        if item.marker is None or not words_of(item.marker).startswith(" — Withdrawn"):
            raise Refused("%s is not withdrawn; one that is superseded is live again once the new one is dropped" % item.known())
        if self.base is None or not item.fixed or self.base.find(item.path()).marker is not None:
            raise Refused("the base has %s withdrawn already" % item.known())
        self.live(item)

    def live(self, item):
        """An item of the base that is live again."""
        item.marker, item.fate = None, "revived"
        self.told.append(("live again", item))
        edit, self.doc.edit = self.doc.edit, None
        for i in item:
            was = self.base.find(i.path())
            if was is not None:
                for piece in ("text", "tail"):
                    held = words_of(getattr(i, piece))
                    now = reopened(words_of(getattr(was, piece)), held)
                    if now != held:
                        setattr(i, piece, self.doc.chunks(now, i))
        self.doc.edit = edit

    @staticmethod
    def pair(old, new):
        """Citations of what stands below an item name what has the same title below the one in its place, and nothing else does."""
        live, own = [k for k in new.kids if k.marker is None], [k for k in old.kids if k.marker is None]
        for kid in own:
            same = [k for k in live if words_of(k.title) == words_of(kid.title)]
            alike = [k for k in own if words_of(k.title) == words_of(kid.title)]
            kid.heir = same[alike.index(kid)] if len(same) == len(alike) else None
            if kid.heir is not None:
                Run.pair(kid, kid.heir)

    @staticmethod
    def replaced(item, scope):
        """The item in whose place this one stands."""
        return next((i for i in scope if i.marker and words_of(i.marker[:1]).startswith(" — Superseded by") and any(isinstance(c, Cite) and c.item is item for c in i.marker)), None)

    def back(self, item, old):
        """Citations of a replacement name the old item again."""
        for kid in old:
            kid.heir = None
        item.heir = old
        self.pair(item, old)

    def drop(self, item):
        if any(i.fixed for i in item):
            raise Refused("the base holds %s: supersede or withdraw it" % item.known())
        scope = self.scope(item.up)
        old = self.replaced(item, scope)
        if old is not None:
            self.back(item, old)
            self.live(old)
        item.fate = "dropped"
        self.dropped.append((item, self.line))
        if item.up is not None:
            item.up.kids.remove(item)
            return
        parts = self.doc.parts
        at = parts.index(item)
        del parts[at]
        for near in (at - 1, at):
            if 0 < near < len(parts) and not isinstance(parts[near], Item) and words_of(parts[near]).strip() == "---":
                del parts[near]
                break

    # -- the file

    @staticmethod
    def heir(item, past):
        """The item that a citation names now."""
        seen = set()
        while item.heir is not None and id(item) not in seen and (item.gone() or not past):
            seen.add(id(item))
            item = item.heir
        return item

    def number(self):
        def run(items):
            top = max([i.seen for i in items if i.fixed] or [0]) if self.base is not None else 0
            last = 0
            for item in items:
                item.now = item.seen if self.base is not None and item.fixed else max(top, last) + 1
                last = item.now
                run(item.kids)
        run(self.scope(None))

    def render(self):
        """The file; what its reader has to look at; and why it cannot be written, by the line of the edit."""
        out, line = [], 1
        notes, wrong = {"now": {}, "range": [], "left": [], "look": [], "cited": {}}, {}

        def cited(c, item, past, reason=None):
            """(the words of a citation, the item it names)"""
            past = past or c.past
            target = c.item
            if c.name is not None:
                try:
                    target = self.doc.named(c.name)
                except Refused as exc:
                    wrong.setdefault((c.edit, str(exc)), None)
                    return c.words, None
            if any(o.moved() for o in c.others):
                notes["look"].append((line, c.words))
            if target is None:
                return c.words, None
            named, target = target, self.heir(target, past)
            if c.theirs:
                if named.moved():
                    notes["left"].append((line, c.words))
                return c.words, None
            if target.gone():
                if self.copied:
                    return c.words[:-1] + " dropped]", None
                if reason is not None:
                    wrong.setdefault((next((n for i, n in self.dropped if i in (target, target.up)), 1), "the reason of %s names %s, which is dropped: `@@ revive` the one, and withdraw it again with another reason" % (reason.known(), target.known())), None)
                elif past:
                    notes["look"].append((line, c.words))
                else:
                    n = next((n for i, n in self.dropped if i is target or i is target.up or target.up is not None and i is target.up.up), c.edit or 1)
                    wrong.setdefault((n, target), []).append(item.known() if item is not None else "the text outside the items")
                return c.words, None
            if c.answer and target is named and named.heir is not None:
                notes["left"].append((line, c.words))
            now = target.path("now")
            if target is not named and c.words and c.name is None:
                notes["now"].setdefault((named, target), []).append(line)
            if target.dead() and not past and id(target) not in self.ended:
                notes["cited"].setdefault(target, []).append(line)
            if c.name is not None:
                return self.fitting(target, item), target
            here, up = item, target
            while here is not None and here.level >= c.levels[0]:
                here = here.up
            while up is not None and up.level >= c.levels[0]:
                up = up.up
            if c.levels[0] > 0 and up is not here:  # its short form would name another item in this place
                return shown(now), target
            same = c.words and not target.moved() and target is named
            parts = ["%s%02d" % (LETTERS[i], now[i]) for i in c.levels]
            words = c.words if same else "[%s]" % "".join(p + j for p, j in zip(parts, list(c.joints) + [""]))
            if c.near and words != c.words and c.words:
                notes["look"].append((line, words))
            return words, target

        def say(chunks, item, dead=False, past=False, reason=None):
            nonlocal line
            before = None  # the citation before this one, as it was and as it is
            for n, c in enumerate(chunks):
                if isinstance(c, str) or dead and c.name is None and (c.item is None or c.item.fixed):
                    words = c if isinstance(c, str) else c.words
                else:
                    words, target = cited(c, item, past or dead, reason)
                    if before and target is not None and c.item is not None and isinstance(chunks[n - 1], str) and RANGE.match(chunks[n - 1]):
                        self.between(before, (c.item, target), line, notes)
                    before = (c.item, target) if target is not None and c.item is not None else None
                out.append(words)
                line += words.count("\n")

        def one(item):
            dead = item.dead()
            opens, closes = (("### ", ""), ("#### ", ""), ("**", ":**"))[item.level]
            say(["%s[%s%0*d]: " % (opens, LETTERS[item.level], item.width, item.now)], item)
            say(item.title, item, dead)
            say([closes + item.rest], item)
            say(item.marker or [], item.up, past=True, reason=item)
            say(["\n"], item)
            say(item.text, item, dead)
            for kid in item.kids:
                one(kid)
            say(item.tail, item, dead)

        for part in self.doc.parts:
            one(part) if isinstance(part, Item) else say(part, None)
        return "".join(out), notes, wrong

    def between(self, a, b, line, notes):
        """A range of which an end or a member is another one now."""
        (was, first), (_, last) = a, b
        if was.up is not b[0].up or was.level != b[0].level or None in (was.seen, b[0].seen):
            return
        members = [i for p, i in self.start.items() if i.up is was.up and i.level == was.level and was.seen <= i.seen <= b[0].seen]
        if any(i.moved() or i.dead() and id(i) not in self.ended for i in members):
            notes["range"].append((line, shown(first.path("now")), shown(last.path("now"))))

    @staticmethod
    def fitting(target, item):
        """A citation by name, in the form that fits the place where it stands."""
        path, up = target.path("now"), target.up
        while item is not None and up is not None and item is not up:
            item = item.up
        return "[%s%02d]" % (LETTERS[target.level], path[-1]) if up is not None and item is up else shown(path)


def edits_of(text):
    """[(line, the words behind @@, [lines])]"""
    found = []
    for n, line in enumerate(text.split("\n"), 1):
        if line.startswith("@@ ") and line.strip() != "@@ to":
            found.append((n, line[3:].strip(), []))
        elif found:
            found[-1][2].append(line)
        elif line.strip():
            raise Refused("%d: words ahead of the first edit, which opens with `@@ `" % n)
    if not found:
        raise Refused("1: no edit")
    return found


def body(lines):
    """(title or None, text, cases) of an added or rewritten item."""
    at = next((i for i, l in enumerate(lines) if l.startswith("T: ")), len(lines))
    title, _, text = "\n".join(lines[:at]).strip("\n").partition("\n")
    if re.match(r"\s*(?:#|\*\*)|\s*\[?(?:U|AC|TC)\d+\]?\s*:", title) or LOOKS.search(text) and re.search(r"^" + LOOKS.pattern, text, re.M):
        raise Refused("a title and a text alone, with no heading and no number: %s" % title.strip()[:60])
    cases, part, blank = [], None, 0
    for line in lines[at:]:
        m = re.match(r"([TPSE]): (.*)$", line)
        if m:
            part, blank = m.group(1), 0
            if part == "T":
                cases.append({"T": m.group(2).strip(), "P": None, "S": [], "E": None})
                if " — " not in m.group(2):
                    raise Refused("the case `%s` names no category behind ` — `" % m.group(2))
            elif part == "S":
                if re.match(r"\d+\. ", m.group(2)):
                    raise Refused("a step is given without its number, each in a line `S:` of its own: %s" % m.group(2)[:60])
                cases[-1]["S"].append(m.group(2).strip())
            elif cases[-1][part] is not None:
                raise Refused("the case `%s` has two lines `%s:`" % (cases[-1]["T"], part))
            else:
                cases[-1][part] = m.group(2).strip()
        elif not line.strip():
            blank += 1
        else:
            more, blank = "\n" * (blank + 1) + line, 0
            if part == "S":
                cases[-1]["S"][-1] += more
            else:
                cases[-1][part] += more
    for case in cases:
        for part in "PSE":
            if not case[part]:
                raise Refused("the case `%s` has no line `%s:`" % (case["T"], part))
    return title.strip() or None, text.strip("\n"), cases


VERBS = ("text", "rewrite", "add", "supersede", "withdraw", "revive", "drop")


def split(words):
    """(verb, its ID or None, the name, the ID behind `after`) of the line that opens an edit."""
    verb, *rest = words.split()
    options = {}
    if verb not in VERBS:
        raise Refused("`%s` is no edit; there are %s" % (verb, ", ".join(VERBS)))
    while verb in ("add", "supersede") and len(rest) > 2 and rest[-2] in ("as", "after") and rest[-2] not in options:
        options[rest[-2]] = rest[-1]
        rest = rest[:-2]
    if len(rest) != 1 and not (verb == "text" and not rest):
        raise Refused("`%s` takes one ID or name" % verb)
    if verb == "supersede" and "after" in options:
        raise Refused("a replacement stands at the end of its scope, and takes no `after`")
    name = options.get("as")
    if name is not None and (not NAME.match(name) or name in ("story", "to")):
        raise Refused("%s cannot be a name: small letters, digits and hyphens, a letter first" % name)
    return verb, rest[0] if rest else None, name, options.get("after")


def make(run, words, lines):
    """One edit."""
    doc = run.doc
    verb, ident, name, after = split(words)
    if name is not None and doc.coming[name] != run.line:
        raise Refused("the name %s is given twice" % name)
    if verb == "text":
        cut = [i for i, l in enumerate(lines) if l.strip() == "@@ to"]
        if len(cut) != 1:
            raise Refused("the old words and the new ones stand apart by one line `@@ to`")
        run.text(doc.item(ident) if ident else None, "\n".join(lines[:cut[0]]).rstrip("\n"), "\n".join(lines[cut[0] + 1:]).rstrip("\n"))
    elif verb == "add":
        run.add(None if ident == "story" else doc.item(ident), name, doc.item(after) if after else None, *body(lines))
    elif verb == "rewrite":
        run.rewrite(doc.item(ident), *body(lines))
    elif verb == "withdraw":
        run.withdraw(doc.item(ident), "\n".join(lines).strip())
    else:
        if any(l.strip() for l in lines):
            raise Refused("`%s` takes no text: edit the item by its name or ID" % verb)
        if verb == "supersede" and name is None:
            raise Refused("`supersede` gives the new item a name: `as <name>`")
        item = doc.item(ident)
        run.supersede(item, name) if verb == "supersede" else getattr(run, verb)(item)


def read(path):
    try:
        with open(path, encoding="utf-8", newline="") as f:
            return f.read()
    except (OSError, UnicodeDecodeError) as exc:
        raise Refused("%s cannot be read: %s" % (path, exc))


def write(path, text):
    """The file whole, or as it was."""
    fd, part = tempfile.mkstemp(prefix=".spec-items-", dir=os.path.dirname(os.path.abspath(path)))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.chmod(part, os.stat(path).st_mode & 0o777)
        os.replace(part, path)
    except BaseException:
        os.unlink(part)
        raise


def apply(text, edits, base, date, copy=None):
    """(the new text, the lines to print, the copy with the new numbers); raises Refused with every reason."""
    run = Run(Doc(text), Doc(base, "the base: ") if base is not None else None, date)
    wrong, made = [], edits_of(edits)
    for line, words, _ in made:
        with contextlib.suppress(Refused):
            name = split(words)[2]
            if name is not None:
                run.doc.coming.setdefault(name, line)
    for line, words, lines in made:
        run.line = run.doc.edit = line
        try:
            make(run, words, lines)
        except Refused as exc:
            wrong.append("%d: %s" % (line, exc))
    if wrong:
        raise Refused("\n".join(wrong))
    run.number()
    new, notes, broken = run.render()
    for (line, what), places in broken.items():
        wrong.append("%d: %s" % (line, what if places is None else "%s is dropped and still cited in %s" % (what.known(), ", ".join(dict.fromkeys(places)))))
    if wrong:
        raise Refused("\n".join(wrong))
    if text.endswith("\n") and not text.endswith("\n\n"):
        new = new.rstrip("\n") + "\n"
    want, got = [i.path("now") for i in run.doc.items()], [i.path() for i in Doc(new, "the file as these edits would leave it: ").items()]
    if want != got:
        odd = next((p for p in got if p not in want), None) or next((p for p in want if p not in got), None)
        raise Refused("the file as these edits would leave it holds other items than they make, %s first: a text of theirs holds a heading or a line `---`" % (shown(odd) if odd else "in another order"))
    return new, report(run, notes), follow(run, copy) if copy is not None else None


def report(run, notes):
    """What was done, and what its reader has to look at."""
    said, now = [], lambda item: shown(item.path("now"))
    for item in run.doc.items():
        if item.fate == "new" and (item.level < 2 or item.up.fate != "new"):
            said.append("new %s %s" % (now(item), item.name or words_of(item.title)))
    for what, item in run.told:
        if item is None:
            said.append("edited outside the items")
        elif not item.gone():
            if what == "superseded" and item.fate == what:
                said.append("superseded %s by %s %s" % (now(item), now(item.heir), item.heir.name))
            elif what == "edited" and item.fate not in ("new", "copy") or what == "withdrawn" and item.fate == what or what == "live again" and item.fate == "revived":
                said.append("%s %s" % (what, now(item)))
    said += ["dropped %s %s" % (shown(i.path()), words_of(i.title)) for i, _ in run.dropped if None not in i.path() and run.start.get(i.path()) is i]
    said += ["moved %s -> %s" % (shown(p), now(i)) for p, i in run.start.items() if not i.gone() and i.seen != i.now]
    places = lambda lines: ", ".join(":%d" % n for n in dict.fromkeys(lines))
    said += ["now %s -> %s %s" % (old.known(), now(new), places(lines)) for (old, new), lines in notes["now"].items()]
    said += ["cited %s %s, which is not live" % (places(lines), now(item)) for item, lines in notes["cited"].items()]
    said += ["range :%d %s to %s" % r for r in notes["range"]]
    said += ["left :%d %s, another specification's or a fixed line's" % l for l in notes["left"]]
    said += ["look :%d %s" % l for l in notes["look"]]
    return list(dict.fromkeys(said))


def follow(run, text):
    """An earlier copy of the file, in which each item takes the number that it has now, and one that is dropped goes."""
    doc = Doc(text, "the copy: ")
    other = Run(doc, None, run.date)
    for path, item in other.start.items():
        here = run.start.get(path)
        item.now = None if here is None or here.gone() else here.now
    for item in list(doc.items()):
        item.kids = [k for k in item.kids if k.now is not None]
    doc.parts = [p for p in doc.parts if not isinstance(p, Item) or p.now is not None]
    for item in other.start.values():
        if item.now is None:
            item.fate = "dropped"
    other.copied = True
    return other.render()[0]


class Arguments(argparse.ArgumentParser):
    def error(self, message):
        raise Refused(message)


def main(argv):
    parser = Arguments(prog="spec-items", add_help=False)
    parser.add_argument("document")
    parser.add_argument("--edits", required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--copy")
    parser.add_argument("--date", default=datetime.date.today().isoformat())
    parser.add_argument("--check", action="store_true")
    if argv == ["--help"]:
        print(__doc__)
        return 0
    prefix = ""
    try:
        args = parser.parse_args(argv)
        for path in filter(None, (args.document, args.copy)):
            if os.path.islink(path):
                raise Refused("%s is a symbolic link" % path)
        if not re.match(r"\d{4}-\d\d-\d\d$", args.date):
            raise Refused("--date takes YYYY-MM-DD")
        held = read(args.document)
        ends = "\r\n" if "\r\n" in held else "\n"
        text = held.replace("\r\n", "\n")
        if text.replace("\n", ends) != held:
            raise Refused("%s has two kinds of line ends" % args.document)
        base = None if args.base == "none" else read(args.base).replace("\r\n", "\n")
        copy = read(args.copy).replace("\r\n", "\n") if args.copy else None
        if base is None and re.search(r"^- \*\*Published\*\*: *yes\b", text, re.M | re.I):
            raise Refused("its header says `Published: yes`, so its IDs stand: give the published version as --base")
        edits = read(args.edits).replace("\r\n", "\n")
        prefix = os.path.basename(args.edits) + ":"
        new, said, copy = apply(text, edits, base, args.date, copy)
        if not args.check:
            if copy is not None:
                write(args.copy, copy.replace("\n", ends))
            write(args.document, new.replace("\n", ends))
    except (Refused, OSError) as exc:
        for reason in str(exc).split("\n"):
            print("spec-items: %s%s" % (prefix if re.match(r"\d+: ", reason) else "", reason), file=sys.stderr)
        return 2
    except Exception as exc:
        print("spec-items: a fault of the script, and nothing was written: %s: %s" % (type(exc).__name__, exc), file=sys.stderr)
        return 2
    print("\n".join(said + ["not written: --check"] * args.check))
    return 0


SPEC = """---
kind: specification
---

# Specification

- **Published**: no
- **Open questions**: 0

## Scope

- **The refusal** ([U01/AC02]): and its text.
- ARD deviation: [AD#3] — a late answer ([U01/AC02], [U02/AC01]) — it is rare — flag: architect

## User stories

- **Refused** means what [U01/AC02] says.

### [U01]: Order a book

As a reader, I want to order, so that I get a book.

#### [AC01]: The order

When a reader orders, the shop shall save the order. [AC02] says what is refused.

##### Test cases

**[TC01]: One book — Happy path:**
- *Preconditions:* None.
- *Steps:* 1. Order it.
- *Expected result:* It is saved.

**[TC02]: Two books — Negative / boundary:**
- *Preconditions:* As in [TC01].
- *Steps:* 1. Order both. 2. Look.
- *Expected result:* Both are saved.

#### [AC02]: The refusal

If the book is sold out, then the shop shall refuse the order.

##### Test cases

**[TC01]: Sold out — Happy path:**
- *Preconditions:* No copy is left.
- *Steps:* 1. Order it.
- *Expected result:* It is refused.

**[TC02]: The last copy — Negative / boundary:**
- *Preconditions:* As in [TC01], but one copy is left.
- *Steps:* 1. Order it.
- *Expected result:* It is saved.

#### [AC03]: The mail

When an order is saved by [AC01], the shop shall send a mail, and none by [AC02].

---

### [U02]: Send it back

As a reader, I want to send a book back, so that I get my money.

#### [AC01]: The return

If [U01/AC02] or [U01]/[AC02]/[TC02] applies, then the shop shall take nothing back. [[ACME-7-02]] holds the rest ([U01/AC02] of its specification).

##### Test cases

**[TC01]: A return — Happy path:**
- *Preconditions:* As in [U01/AC02/TC02].
- *Steps:* 1. Send it back.
- *Expected result:* The shop refuses, by [U01/AC01] to [U01/AC03].

---

## Refinement notes

- [x] [U01/AC02] was worded twice. — corrected
"""


def selftest():
    failed, ran = [], [0]

    def check(what, good, said=""):
        ran[0] += 1
        if not good:
            failed.append(what)
            print("FAIL %s: %s" % (what, str(said)[:900]))

    with tempfile.TemporaryDirectory() as tmp:
        def at(name, text=None):
            path = os.path.join(tmp, name)
            if text is not None:
                with open(path, "w", encoding="utf-8", newline="") as f:
                    f.write(text)
            return path

        def call(edits, spec=SPEC, base="none", *more):
            """(exit code, the file after it, stdout, stderr)"""
            path, out, err = at("specification.md", spec), io.StringIO(), io.StringIO()
            argv = [path, "--edits", at("edits.txt", edits), "--base", base if base == "none" else at("base.md", base), "--date", "2026-03-04"] + list(more)
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    code = main(argv)
                except Exception as exc:  # a test that runs into nothing fails, and the others go on
                    code, _ = None, err.write("%s: %s" % (type(exc).__name__, exc))
            with open(path, encoding="utf-8", newline="") as f:
                return code, f.read(), out.getvalue(), err.getvalue()

        def has(what, got, *parts, no=()):
            code, text, out, err = got
            check(what, code == 0 and all(p in text for p in parts) and not any(p in text for p in no),
                  [p for p in parts if p not in text] or [p for p in no if p in text] or (code, err))

        def refused(what, got, *words, was=SPEC):
            check(what, got[0] == 2 and got[1] == was and all(w in got[3] for w in words) and not got[2], got[:1] + got[2:])

        case = "T: %s — Negative / boundary\nP: %s\nS: Order it.\nE: %s\n"
        # nothing merged: numbers run on
        got = call("@@ text U01/AC01\nshall save the order\n@@ to\nshall save the order at once\n")
        has("a text in an item", got, "shall save the order at once. [AC02]"); check("and nothing else has changed", got[1].replace(" at once", "") == SPEC)
        check("the edited item is named", "edited [U01/AC01]" in got[2], got[2])
        has("a text of a case, by its criterion", call("@@ text U01/AC02\none copy is left\n@@ to\na single copy is left\n"), "As in [TC01], but a single copy is left.")
        has("a text outside every item", call("@@ text\nand its text.\n@@ to\nand its words.\n"), "([U01/AC02]): and its words.")
        has("a text is taken out", call("@@ text U01/AC01\n [AC02] says what is refused.\n@@ to\n"), "shall save the order.\n")
        refused("a text that stands twice", call("@@ text U01/AC02\nOrder it.\n@@ to\nx\n"), "edits.txt:1", "2 times")
        refused("a text that is not there", call("@@ text U01/AC02\nno such words\n@@ to\nx\n"), "edits.txt:1", "not there")
        refused("a text outside, that stands in an item", call("@@ text\nshall save the order\n@@ to\nx\n"), "not there")
        got = call("@@ add U01 as late\nThe late order\nIf an order comes late, then the shop shall refuse it as [AC02] and [{late}] say.\n" + case % ("Late", "As in [U01/AC02/TC01].", "It is refused.") + case % ("Later", "As in [TC01].", "The same."))
        has("a criterion with its cases", got, "none by [AC02].\n\n#### [AC04]: The late order\n\nIf an order comes late, then the shop shall refuse it as [AC02] and [AC04] say.\n\n##### Test cases\n\n**[TC01]: Late — Negative / boundary:**\n- *Preconditions:* As in [U01/AC02/TC01].\n- *Steps:* 1. Order it.\n- *Expected result:* It is refused.\n\n**[TC02]: Later — Negative / boundary:**", "The same.\n\n---\n\n### [U02]")
        check("its number is told", "new [U01/AC04] late" in got[2], got[2])
        got = call("@@ add U01 as late after U01/AC01\nThe late order\nThe shop shall wait.\n@@ text U02/AC01\ntake nothing back.\n@@ to\ntake nothing back, as [{late}] and [U01/AC02] say.\n")
        has("a criterion in between moves those behind it", got, "#### [AC02]: The late order", "#### [AC03]: The refusal", "#### [AC04]: The mail", "saved by [AC01], the shop shall send a mail, and none by [AC03].",
            "([U01/AC03], [U02/AC01])", "If [U01/AC03] or [U01]/[AC03]/[TC02] applies", "as [U01/AC02] and [U01/AC03] say.", "As in [U01/AC03/TC02].", "means what [U01/AC03] says", "([U01/AC02] of its specification)", "- [x] [U01/AC03] was worded")
        check("what moved is told", "moved [U01/AC02] -> [U01/AC03]" in got[2] and "moved [U01/AC03] -> [U01/AC04]" in got[2], got[2])
        check("a range is told", re.search(r"range :\d+ \[U01/AC01\] to \[U01/AC04\]", got[2]), got[2])
        check("the other specification's is told", re.search(r"left :\d+ \[U01/AC02\]", got[2]), got[2])
        has("a case in between", call("@@ add U01/AC02 after U01/AC02/TC01\n" + case % ("New", "None.", "None.")), "**[TC02]: New — Negative", "**[TC03]: The last copy — Negative", "[U01]/[AC02]/[TC03]", "As in [U01/AC02/TC03].")
        has("a first case brings its heading", call("@@ add U01/AC03\n" + case % ("A mail", "None.", "One.")), "none by [AC02].\n\n##### Test cases\n\n**[TC01]: A mail — Negative / boundary:**", "One.\n\n---\n\n### [U02]")
        got = call("@@ add story as gift\nGive a book\nAs a reader, I want to give, so that I please.\n@@ add gift as wrap\nThe paper\nThe shop shall wrap it, by [U01/AC01].\n" + case % ("Red", "None.", "[{wrap}] holds."))
        has("a story, and a criterion below it by its name", got, "to [U01/AC03].\n\n---\n\n### [U03]: Give a book\n\nAs a reader, I want to give, so that I please.\n\n#### [AC01]: The paper\n\nThe shop shall wrap it, by [U01/AC01].", "[AC01] holds.\n\n---\n\n## Refinement notes")
        got = call("@@ add story as gift after U01\nGive a book\nAs a reader, I want to give, so that I please.\n")
        has("a story in between", got, "### [U02]: Give a book", "### [U03]: Send it back", "([U01/AC02], [U03/AC01])")
        got = call("@@ drop U01/AC01\n@@ text U01/AC03\nWhen an order is saved by [AC01], the\n@@ to\nThe\n@@ text U02/AC01\n, by [U01/AC01] to [U01/AC03]\n@@ to\n")
        has("an item that goes closes the gap", got, "#### [AC01]: The refusal", "#### [AC02]: The mail", "([U01/AC01], [U02/AC01])", no=("The order\n",))
        refused("an item that goes and is cited", call("@@ drop U01/AC01\n"), "[U01/AC01]", "still cited", "[U01/AC03]")
        has("a rewrite keeps the cases", call("@@ rewrite U01/AC02\nThe new refusal\nThe shop shall refuse.\n"), "#### [AC02]: The new refusal\n\nThe shop shall refuse.\n\n##### Test cases\n\n**[TC01]: Sold out")
        got = call("@@ rewrite U01/AC02\nThe new refusal\nThe shop shall refuse.\n" + case % ("Only", "None.", "None.") + "@@ text U02/AC01\n or [U01]/[AC02]/[TC02]\n@@ to\n@@ text U02/AC01\nAs in [U01/AC02/TC02].\n@@ to\nNone.\n")
        has("a rewrite with cases", got, "**[TC01]: Only — Negative", no=("Sold out", "The last copy"))
        has("a rewrite of a case", call("@@ rewrite U01/AC02/TC01\nT: None left — Happy path\nP: None is left.\nS: Order it.\nS: Look.\nE: Refused.\n"), "**[TC01]: None left — Happy path:**\n- *Preconditions:* None is left.\n- *Steps:* 1. Order it. 2. Look.\n- *Expected result:* Refused.\n\n**[TC02]")
        refused("a rewrite with cases that takes a cited one out", call("@@ text\nand its text.\n@@ to\nx\n@@ rewrite U01/AC02\nx\ny\n" + case % ("Only", "None.", "None.")), "edits.txt:5", "[U01/AC02/TC02]", "still cited")
        last = SPEC[:SPEC.index("\n---\n\n## Refinement notes")]
        got = call("@@ add U02/AC01\n" + case % ("End", "None.", "The end."), last); check("a last case ends the file", got[0] == 0 and got[1].endswith("The end.\n") and not got[1].endswith("\n\n"), got[1][-60:])
        got = call("@@ drop U02/AC01/TC02\n", got[1]); check("and gone, the file is as it was", got[1] == last, got[1][-60:])
        for op in ("supersede U01/AC02 as x", "withdraw U01/AC02\nnobody wants it"):
            refused("nothing merged: no " + op.split()[0], call("@@ %s\n" % op), "no version has merged")
        refused("published, and no base", call("@@ drop U01/AC03\n", SPEC.replace("**Published**: no", "**Published**: yes")), "Published", was=SPEC.replace("**Published**: no", "**Published**: yes"))
        bare = SPEC[:SPEC.index("- **Refused** means")] + "\n## Refinement notes\n\nNone.\n"
        has("a first story in an empty file", call("@@ add story as order\nOrder\nAs a reader, I order.\n@@ add order\nSave\nThe shop shall save it.\n" + case % ("One", "None.", "None."), bare.replace("[U01/AC02], [U02/AC01]", "x").replace("[U01/AC02]", "x")),
            "## User stories\n\n### [U01]: Order\n\nAs a reader, I order.\n\n#### [AC01]: Save\n\nThe shop shall save it.\n\n##### Test cases\n\n**[TC01]: One — Negative / boundary:**", "\n\n## Refinement notes\n\nNone.\n")
        asked = SPEC.replace("\n#### [AC03]: The mail", "\n###### Open questions\n\n- [ ] [TC02]: how old?\n\n#### [AC03]: The mail")
        has("open questions stay behind the last case", call("@@ add U01/AC02 as old\n" + case % ("Old", "None.", "None.") + "@@ add U01 as late after U01/AC02\nLate\nThe shop shall wait.\n", asked), "**[TC03]: Old — Negative", "None.\n\n###### Open questions\n\n- [ ] [TC02]: how old?\n\n#### [AC03]: Late")
        for words in ("[[ACME-7-02]] [U01/AC02]", "([[ACME-7-02]] [U01]/[AC01], [U01]/[AC02])", "PRD-level specification [U02], [U01/AC02]", "[[ACME-7-02]]'s [U01/AC02]", "[[ACME-7-02]] ([U01/AC02], *Open questions*)"):
            got = call("@@ add U01 after U01/AC01\nx\ny\n", SPEC.replace("- **Refused** means", "- **Theirs** means %s.\n- **Refused** means" % words))
            has("a citation of another specification: " + words, got, "means %s." % words); check("which is told: " + words, "left " in got[2], got[2])
        has("one of this file behind another's", call("@@ add U01 after U01/AC01\nx\ny\n", SPEC.replace("- **Refused** means", "- **Both** means [[ACME-7-02]] [U01/AC02]; [U01/AC03].\n- **Refused** means")), "[[ACME-7-02]] [U01/AC02]; [U01/AC04].")
        # a merged version
        got = call("@@ supersede U01/AC02 as refusal\n@@ text refusal\nIf the book is sold out, then\n@@ to\nIf the book is sold out or too old, then\n@@ add refusal\n" + case % ("Too old", "As in [TC01].", "By [{refusal}]."), base=SPEC)
        old = SPEC[SPEC.index("#### [AC02]"):SPEC.index("#### [AC03]")]
        has("a criterion that is replaced", got, old.replace("The refusal\n", "The refusal — Superseded by [AC04], 2026-03-04\n"), "#### [AC04]: The refusal\n\nIf the book is sold out or too old, then the shop shall refuse the order.\n\n##### Test cases\n\n**[TC01]: Sold out",
            "**[TC03]: Too old — Negative / boundary:**\n- *Preconditions:* As in [TC01].", "By [AC04].", "[AC04] says what is refused", "none by [AC04].", "([U01/AC04], [U02/AC01])", "If [U01/AC04] or [U01]/[AC04]/[TC02] applies", "As in [U01/AC04/TC02].", "- [x] [U01/AC02] was worded", "([U01/AC02] of its specification)")
        check("both are told", "superseded [U01/AC02] by [U01/AC04] refusal" in got[2], got[2])
        check("and where a citation names the new one", re.search(r"now \[U01/AC02\] -> \[U01/AC04\] :\d+", got[2]), got[2])
        new = got[1]
        got = call("@@ drop U01/AC04\n", new, SPEC)
        has("a replacement that is dropped leaves the old one live", got, SPEC[SPEC.index("## Scope"):])
        got = call("@@ supersede U01/AC02/TC02 as last\n@@ text last\nIt is saved.\n@@ to\nIt is kept.\n", base=SPEC)
        has("a case that is replaced", got, "**[TC02]: The last copy — Negative / boundary:** — Superseded by [TC03], 2026-03-04\n", "**[TC03]: The last copy — Negative / boundary:**\n- *Preconditions:* As in [TC01], but", "It is kept.", "[U01]/[AC02]/[TC03]")
        got = call("@@ supersede U01 as order\n@@ text order\nI get a book\n@@ to\nI own a book\n", base=SPEC)
        has("a story that is replaced", got, "### [U01]: Order a book — Superseded by [U03], 2026-03-04", "### [U03]: Order a book\n\nAs a reader, I want to order, so that I own a book.\n\n#### [AC01]: The order", "([U03/AC02], [U02/AC01])", "If [U03/AC02] or [U03]/[AC02]/[TC02] applies")
        got = call("@@ withdraw U01/AC03\nNobody reads it.\n", base=SPEC)
        has("a criterion that is withdrawn", got, "#### [AC03]: The mail — Withdrawn 2026-03-04: Nobody reads it.\n"); check("and is still cited", re.search(r"cited :\d+ \[U01/AC03\]", got[2]), got[2])
        refused("an item of the base is not dropped", call("@@ drop U01/AC03\n", base=SPEC), "the base holds")
        refused("nor is one put before it", call("@@ add U01 after U01/AC01\nx\ny\n", base=SPEC), "the base", "follow")
        refused("one that is no longer live is not edited", call("@@ text U01/AC02\nsold out\n@@ to\nx\n", new, SPEC), "not live", was=new)
        refused("nor replaced again", call("@@ supersede U01/AC02 as x\n", new, SPEC), "not live", was=new)
        refused("a new one is not replaced but edited", call("@@ supersede U01/AC04 as x\n", new, SPEC), "the base does not hold", was=new)
        refused("an item of the base that the file has lost", call("@@ text\nand its text.\n@@ to\nx\n", SPEC.replace("#### [AC03]: The mail", "#### [AC04]: The mail"), SPEC), "[U01/AC03]", was=SPEC.replace("#### [AC03]: The mail", "#### [AC04]: The mail"))
        worded = SPEC.replace("is sold out, then", "is not there, then")
        has("the old one gets the base's text back", call("@@ supersede U01/AC02 as x\n", worded, SPEC), old.replace("The refusal\n", "The refusal — Superseded by [AC04], 2026-03-04\n"), "#### [AC04]: The refusal\n\nIf the book is not there, then")
        got = call("@@ supersede U01 as order\n", new, new)
        has("a story that holds a replaced criterion is replaced", got, "### [U01]: Order a book — Superseded by [U03], 2026-03-04", "#### [AC02]: The refusal — Superseded by [AC04], 2026-03-04", "none by [AC04].\n\n#### [AC04]: The refusal", "### [U03]: Order a book", "#### [AC03]: The refusal\n\nIf the book is sold out or too old", "none by [AC03].")
        back = call("@@ drop U03\n", got[1], new); check("and is live again as it was, citations and all", back[:2] == (0, new), back)
        gap = SPEC.replace("#### [AC03]: The mail", "#### [AC05]: The mail").replace("[U01/AC03]", "[U01/AC05]")
        has("a number that the base leaves out stays out", call("@@ add U01\nx\ny\n", gap, gap), "#### [AC05]: The mail", "#### [AC06]: x", "to [U01/AC05].")
        told = SPEC.replace("## User stories\n", "- [x] [U01/AC02] or nothing? — nothing\n- [ ] [U01/AC02] or more?\n\n## User stories\n", 1).replace("## Refinement notes\n", "## Engineering review\n\n- [ ] Shall [U01/AC02] wait?\n\n## Refinement notes\n")
        has("what a ticked entry and a note name is history", call("@@ supersede U01/AC02 as x\n", told, SPEC), "- [x] [U01/AC02] or nothing?", "- [ ] [U01/AC04] or more?", "- [ ] Shall [U01/AC02] wait?")
        # what a first reader of this script found
        def words(what, got, *lines, no=()):
            check(what, got[0] == 0 and all(re.search(l, got[2], re.M) for l in lines) and not any(re.search(l, got[2], re.M) for l in no), got[2] or got[3])

        asks = SPEC.replace("shall refuse the order.\n", "shall refuse the order.\n\n##### Open questions\n\n- [ ] How old?\n- ARD deviation: [AD#4] — no mail — it is late — flag: architect\n")
        has("a rewrite keeps the questions and the departures", call("@@ rewrite U01/AC02\nNew\nThe shop shall refuse.\n", asks), "#### [AC02]: New\n\nThe shop shall refuse.\n\n##### Open questions\n\n- [ ] How old?\n- ARD deviation: [AD#4] — no mail", "##### Test cases\n\n**[TC01]: Sold out")
        for what, edits, spec in (("cases typed as they stand in the file", "@@ rewrite U01/AC02\nx\ny\n\n##### Test cases\n\n**[TC01]: One — Happy path:**\n- *Preconditions:* a\n", SPEC), ("a heading in a text", "@@ text U01/AC01\nshall save the order.\n@@ to\nshall save it.\n\n#### [AC03]: x\n\ny\n", SPEC),
                                  ("a line across a story", "@@ add U01\nx\ny\n", SPEC.replace("#### [AC02]", "---\n\n#### [AC02]")), ("a heading without its colon", "@@ add U01\nx\ny\n", SPEC.replace("#### [AC02]: The", "#### [AC02] The")),
                                  ("a case with its colon outside", "@@ add U01/AC02\n" + case % ("x", "a", "b"), SPEC.replace("copy — Negative / boundary:**", "copy — Negative / boundary**:")), ("a title with its number", "@@ add U01\n#### [AC04]: Four\ny\n", SPEC), ("a number that stands twice", "@@ add U01\nx\ny\n", SPEC.replace("#### [AC03]", "#### [AC02]"))):
            refused("never a number twice: " + what, call(edits, spec), was=spec)
        refused("nor an item that no edit makes", call("@@ text U01/AC03\nand none by [AC02].\n@@ to\nand none.\n\n#### [AC04]: x\n\ny\n"), "[AC04]", "no item")
        loose = SPEC.replace("shall refuse the order.\n", "shall refuse the order.\n- [ ] How old?\n")
        has("a question with no heading stays too", call("@@ rewrite U01/AC02\nNew\nThe shop shall refuse.\n", loose), "The shop shall refuse.\n\n- [ ] How old?\n\n##### Test cases")
        turned = SPEC.replace("[AC02]: The refusal", "[AC09]: The refusal").replace("[AC03]: The mail", "[AC02]: The mail").replace("[AC09]: The refusal", "[AC03]: The refusal")
        has("a base out of order", call("@@ add U01\nx\ny\n", turned, turned), "#### [AC04]: x")
        gone = call("@@ withdraw U01/AC02\nOut.\n", SPEC, SPEC)[1].replace("and none by [AC02].", "and none by [AC02], which has gone.")
        got = call("@@ supersede U01 as n\n", gone, gone)
        has("a dead item is cited in full from a copy", got, "#### [AC02]: The mail\n\nWhen an order is saved by [AC01], the shop shall send a mail, and none by [U01/AC02], which has gone.")
        for what, edits, spec, base in (("replaced and dropped at once", "@@ supersede U01/AC02 as a\n@@ drop a\n", SPEC, SPEC), ("added below a story that is replaced", "@@ add U01 as late\nx\ny\n@@ supersede U01 as s\n@@ text late\ny\n@@ to\nz\n", SPEC, SPEC), ("behind an item of another story", "@@ add U01 as a\nx\ny\n@@ add U02 after a\nx\ny\n", SPEC, "none"),
                                        ("dropped twice", "@@ add U01 as x\na\nb\n@@ drop x\n@@ drop x\n", SPEC, "none"), ("a story that a new one cites", "@@ add story\nx\nas [U01].\n@@ drop U01\n", SPEC, "none"), ("a replacement in a story that is replaced", "@@ supersede U01 as s\n", new.replace("- [x] [U01/AC02] was", "- [x] [U01/AC04] was"), SPEC)):
            got = call(edits, spec, base); check("no fault of the script: " + what, got[0] in (0, 2) and "fault" not in got[3], got[3])
        got = call("@@ supersede U01/AC02 as a\n@@ drop a\n", base=SPEC); check("replaced and dropped at once leaves the file", got[:2] == (0, SPEC), got)
        got = call("@@ add U01 as late after U01/AC01\nx\ny\n@@ text late\ny\n@@ to\nz\n@@ add U01\nx\ny\n", base=SPEC); check("a refused edit is told by its own reason", "edits.txt:1: items that the base holds follow" in got[3] and "fault" not in got[3], got[3])
        got = call("@@ add U02 as n\nThe mail\nThe shop shall send a mail.\n@@ withdraw U01/AC03\nIt moved to [{n}].\n", base=SPEC); has("a reason that names a new item", got, "Withdrawn 2026-03-04: It moved to [U02/AC02].\n")
        back = call("@@ drop U02/AC02\n", got[1], SPEC); check("one that is cited in a reason alone is no replacement", "#### [AC03]: The mail — Withdrawn" in back[1], back)
        has("a withdrawal is taken back", call("@@ revive U01/AC03\n", call("@@ withdraw U01/AC03\nOut.\n", base=SPEC)[1], SPEC), SPEC)
        closed = call("@@ supersede U01/AC02 as n\n@@ text U01/AC02\n- [ ] How old?\n@@ to\n- [x] How old? — closed with [U01/AC02]\n@@ text U01/AC02\n- ARD deviation: [AD#4] — no mail\n@@ to\n- [x] ARD deviation: [AD#4] — no mail\n", asks, asks)
        has("a question under an item that is not live is ticked", closed, "- [x] How old? — closed with [U01/AC02]\n- [x] ARD deviation: [AD#4]", "shall refuse the order.\n\n##### Open questions\n\n- [ ] How old?\n- ARD deviation: [AD#4]")
        has("and stays so where its story is replaced", call("@@ supersede U01 as s\n", closed[1], asks), "- [x] How old? — closed with [U01/AC02]\n- [x] ARD deviation: [AD#4]")
        ends = SPEC[:SPEC.index("#### [AC01]")] + "#### [AC01]: First\n\nThe shop shall save.\n\n#### [AC02]: Last\n\nThe shop shall print."
        for end in ("", "\n", "\n\n"):  # the last item of the file, with and without the line break that closes it
            has("a blank line ahead of what replaces the last criterion, %r" % end, call("@@ supersede U01/AC02 as n\n", ends + end, ends + end), "The shop shall print.\n\n#### [AC03]: Last\n")
            has("and the last story, %r" % end, call("@@ supersede U01 as s\n", ends + end, ends + end), "The shop shall print.\n\n---\n\n### [U02]: ")
        for typed in ("[AC09]", "[U02/AC07]", "[U01/AC01]"):
            refused("a text that names no item: " + typed, call("@@ drop U01/AC03\n@@ text U02/AC01\n, by [U01/AC01] to [U01/AC03]\n@@ to\n\n@@ text U01/AC02\nshall refuse the order\n@@ to\nshall refuse it, as %s says\n" % typed.replace("[U01/AC01]", "[AC03]")), "edits.txt:6", "no item")
        for typed in ("[[ACME-7-02]] [U07/AC01]", "`[U07/AC01]`", "PRD-level specification [U07/AC01]"):
            has("a text that names another's: " + typed, call("@@ text U01/AC02\nshall refuse the order\n@@ to\nshall refuse it (%s)\n" % typed), "(%s)" % typed)
        alone = SPEC.replace(", [U02/AC01])", ")")
        got = call("@@ add U01 after U01/AC01\nx\ny\n@@ drop U02\n", alone, "none", "--copy", at("copy.md", alone))
        with open(at("copy.md"), encoding="utf-8") as f:
            kept = f.read()
        check("a copy takes the new numbers", got[0] == 0 and "#### [AC03]: The refusal" in kept and "#### [AC04]: The mail\n\nWhen an order is saved by [AC01], the shop shall send a mail, and none by [AC03]." in kept and "x\n\ny" not in kept and "Send it back" not in kept, (got[3], kept[300:900]))
        spaced = SPEC.replace("If [U01/AC02] or", "If [U01] [AC02] or")
        has("an ID in two brackets with a space", call("@@ add U01 after U01/AC01\nx\ny\n", spaced), "If [U01] [AC03] or")
        loose = SPEC.replace("- **Refused** means", "- **Both** means [U01/AC01], [AC02], and [U01/AC02–AC03].\n- **Refused** means")
        got = call("@@ add U01 after U01/AC01\nx\ny\n", loose); has("a loose ID stays", got, "means [U01/AC01], [AC02], and [U01/AC02–AC03]."); words("and is told", got, r"^look :\d+ \[AC02\]", r"^look :\d+ \[U01/AC02–AC03\]")
        has("one behind `its` is the other Epic's", call("@@ add U01 after U01/AC01\nx\ny\n", SPEC.replace("- **Refused** means", "- **It** means that [[ACME-7-02]] refuses it too, by its [U01/AC02].\n- **Refused** means")), "too, by its [U01/AC02].")
        got = call("@@ add U01 after U01/AC01\nx\ny\n", SPEC.replace("- **Refused** means", "- **It** means what PRD-level specification [U02/AC01] asks, and that [U01/AC02] refuses.\n- **Refused** means"))
        has("one of this file in a sentence that names another's", got, "specification [U02/AC01] asks, and that [U01/AC03] refuses."); words("and is told too", got, r"^look :\d+ \[U01/AC03\]")
        for theirs in ("PRD-level specification [U08]/[AC02]", "[[ACME-7-02]] [U08]/[AC02]", "PRD-level [U02]/[AC01], [U01]/[AC02]", "PRD-level specification says it, by its [U01]/[AC02]", "[[ACME-7-02]] [U08]/[AC01], whose [AC02] waits", "[U08]/[AC02]"):
            has("half of an ID is none of its own: " + theirs, call("@@ supersede U01/AC02 as x\n", SPEC.replace("I get a book.", "I get a book (%s)." % theirs), SPEC), "(%s)" % theirs)
        wide = SPEC.replace("shall refuse the order.\n", "shall refuse the order.\n").replace("*Expected result:* It is saved.\n\n#### [AC03]", "*Expected result:* It is saved.\n\n\n#### [AC03]")
        has("a second blank line stays", call("@@ add U01 after U01/AC02\nx\ny\n", wide), "It is saved.\n\n\n#### [AC03]: x")
        lines = "- Asked of [[ACME-7-03]]: the reason that [U01/AC02] names, in its design.\n- Accepted for [[ACME-7-04]]: \"the refusal by [U01/AC02]\" — [U01/AC02]\n"
        asked = SPEC.replace("\n## User stories", "\n" + lines + "\n## User stories", 1)
        has("a line that only looks like a fixed one is text", call("@@ add U01 after U01/AC01\nx\ny\n", asked.replace("- Asked of [[ACME-7-03]]", "- asked of [[ACME-7-03]]")), "- asked of [[ACME-7-03]]: the reason that [U01/AC03] names")
        got = call("@@ supersede U01/AC02 as x\n", asked, asked); has("fixed lines stay where an item is replaced", got, lines); words("and are told", got, r"^left :\d+ \[U01/AC02\]")
        has("and where numbers move, the requirements follow", call("@@ add U01 after U01/AC01\nx\ny\n", asked), lines.replace("— [U01/AC02]", "— [U01/AC03]"))
        words("a withdrawn story: what is cited of it", call("@@ withdraw U01\nOut.\n", base=SPEC), r"^cited .*\[U01/AC02\]"); once = call("@@ withdraw U01/AC02\nOut.\n", base=SPEC)[1]
        words("and in a later call", call("@@ text U01/AC01\nshall save\n@@ to\nshall keep\n", once, SPEC), r"^cited .*\[U01/AC02\]"); words("but none that the base has withdrawn", call("@@ text U01/AC01\nshall save\n@@ to\nshall keep\n", once, once), no=(r"^cited",))
        words("a range that lost one in between", call("@@ supersede U01/AC02 as x\n", base=SPEC), r"^range :\d+ \[U01/AC01\] to \[U01/AC03\]")
        two = call("@@ supersede U01/AC03 as m\n", call("@@ supersede U01/AC01 as o\n", base=SPEC)[1], SPEC)[1]
        has("one that is live again names what is live now", call("@@ drop U01/AC05\n", two, SPEC), "#### [AC03]: The mail\n\nWhen an order is saved by [AC04],")
        got = call("@@ add U01 as a\nFirst\nAs [{b/TC02}] says, the shop shall wait.\n@@ add U01 as b\nSecond\nThe shop shall wait.\n" + case % ("One", "As in [TC02].", "x") + case % ("Two", "a", "b"))
        has("a name from further down, and a case by its place", got, "#### [AC04]: First\n\nAs [U01/AC05/TC02] says,", "- *Preconditions:* As in [TC02]."); refused("a name of no edit", call("@@ text\nand its text.\n@@ to\nsee [{late}]\n"), "late", "one call")
        has("words behind a case's heading stay", call("@@ add U01/AC02\n" + case % ("x", "a", "b"), SPEC.replace("**[TC01]: Sold out — Happy path:**", "**[TC01]: Sold out — Happy path:** (slow)")), "**[TC01]: Sold out — Happy path:** (slow)\n")
        has("a blank line in a part stays", call("@@ add U01/AC02\nT: x — y\nP: This:\n```\na\n\nb\n```\nS: b\nE: c\n"), "This:\n```\na\n\nb\n```\n- *Steps:*")
        has("a ticked line in an item is history", call("@@ supersede U01/AC02 as x\n", SPEC.replace("and none by [AC02].\n", "and none by [AC02].\n\n##### Open questions\n\n- [x] As [AC02]? — yes\n"), SPEC), "none by [AC04].", "- [x] As [AC02]? — yes")
        has("a first criterion stands ahead of the story's questions", call("@@ add story as s\nx\ny\n\n#### Open questions\n\n- [ ] z\n@@ add s\nThe one\nThe shop shall.\n"), "y\n\n#### [AC01]: The one\n\nThe shop shall.\n\n#### Open questions\n\n- [ ] z\n")
        words("what is dropped is told", call("@@ drop U01/AC03\n@@ text U02/AC01\n to [U01/AC03]\n@@ to\n"), r"^dropped \[U01/AC03\] The mail$"); words("and a case below a replacement", call("@@ supersede U01/AC02 as x\n@@ add x\n" + case % ("n", "a", "b"), base=SPEC), r"^new \[U01/AC04/TC03\]")
        refused("a replacement stands at the end", call("@@ supersede U01/AC02 as x after U01/AC01\n", base=SPEC), "after")
        # what a second reader found
        idle = "@@ text U02/AC01\nSend it back.\n@@ to\nSend it back.\n"
        def later(edits, first, base=SPEC):
            """A call on the file that another call has left."""
            return call(edits, call(first, base=base)[1], base)

        first = "@@ withdraw U01/AC02\nOut.\n@@ supersede U01 as order\n"
        got = later(idle, first); check("an edit that changes nothing changes nothing", got[1] == call(first, base=SPEC)[1] and got[0] == 0, got[3] or got[2])
        first = "@@ supersede U01/AC02 as x\n@@ drop x/TC02\n@@ add x as late\n" + case % ("Late", "a", "b") + "@@ text U01/AC01\nshall save the order\n@@ to\nshall save it ([{late}])\n@@ text U02/AC01\n or [U01]/[AC02]/[TC02]\n@@ to\n@@ text U02/AC01\nAs in [U01/AC02/TC02].\n@@ to\nNone.\n"
        got = later("@@ drop U01/AC04\n", first); check("a case that stood in the place of none is cited no more", got[0] == 2 and "[U01/AC04/TC02] is dropped and still cited in [U01/AC01]" in got[3], got)
        both = SPEC.replace("- [x] [U01/AC02] was", "- [x] It was"); path = at("copy.md", both)
        got = call("@@ drop U01/AC02\n@@ text U02/AC01\nIf [U01/AC02] or [U01]/[AC02]/[TC02] applies\n@@ to\nIf [U01/AC03] applies\n@@ text U02/AC01\nAs in [U01/AC02/TC02].\n@@ to\nNone.\n@@ text U01/AC01\n [AC02] says what is refused.\n@@ to\n@@ text U01/AC03\n, and none by [AC02]\n@@ to\n@@ text\n([U01/AC02]): and\n@@ to\nand\n@@ text\n[U01/AC02], [U02/AC01]\n@@ to\n[U02/AC01]\n@@ text\nmeans what [U01/AC02] says\n@@ to\nmeans no\n", both, "none", "--copy", path)
        with open(path, encoding="utf-8") as f:
            kept = f.read()
        check("in a copy an ID of what is dropped is none that lives", got[0] == 0 and "If [U01/AC02] applies" in got[1] and "If [U01/AC02 dropped] or [U01]/[AC02]/[TC02 dropped] applies" in kept, (got[3], kept[-700:]))
        shut = "@@ text U01/AC02\n- [ ] How old?\n@@ to\n- [x] How old? — closed with [U01/AC02]\n@@ text U01/AC02\n- ARD deviation: [AD#4] — no mail — it is late — flag: architect\n@@ to\n- [x] ARD deviation: [AD#4] — no mail — it is late — flag: architect — closed with [U01/AC02]\n"
        got = later("@@ drop U01/AC04\n", "@@ supersede U01/AC02 as x\n" + shut, asks); check("what was closed with an item is open again with it", got[:2] == (0, asks), got)
        got = later("@@ revive U01/AC02\n", "@@ withdraw U01/AC02\nOut.\n" + shut, asks); check("and after a withdrawal", got[:2] == (0, asks), got)
        named = call("@@ supersede U01/AC02 as x\n@@ text U01/AC02\n- [ ] How old?\n@@ to\n- [x] How old? — adopted, [{x}] says it\n", asks, asks); has("a name in a tick", named, "- [x] How old? — adopted, [AC04] says it")
        has("whose number moves with it", later("@@ drop U01/AC04\n", "@@ add U01 as a\nx\ny\n@@ supersede U01/AC02 as x\n@@ text U01/AC02\n- [ ] How old?\n@@ to\n- [x] How old? — adopted, [{x}] says it\n", asks), "adopted, [AC04] says it", "— Superseded by [AC04]")
        has("so does the reason of a case", later("@@ drop U01/AC04\n", "@@ add U01 as a\nx\ny\n@@ add U01 as b\nz\ny\n@@ withdraw U01/AC01/TC02\nIt is a case of [{b}] now.\n"), "Withdrawn 2026-03-04: It is a case of [AC04] now.")
        got = later("@@ drop U02/AC02\n", "@@ add U02 as n\nx\ny\n@@ withdraw U01/AC03\nIt moved to [{n}].\n"); check("what a reason names is not dropped", got[0] == 2 and "the reason of [U01/AC03]" in got[3] and "revive" in got[3], got)
        for what, edits in (("replaced", "@@ supersede U01 as order\n"), ("withdrawn", "@@ withdraw U01\nOut.\n")):
            one = "@@ supersede U01/AC02 as refusal\n"
            check("a story is %s behind its criterion" % what, call(one + edits, base=SPEC)[0] == 0, call(one + edits, base=SPEC)[3]); check("and in a later call: " + what, later(edits, one)[0] == 0, later(edits, one)[3])
        words("whose citations go back to the old one", later("@@ withdraw U01\nOut.\n", "@@ supersede U01/AC02 as refusal\n"), r"^cited .* \[U01/AC02\], which is not live")
        got = call("@@ rewrite U01/AC02\nx\ny\nT: Sold out — Happy path\nP: No copy is left.\nS: Order it.\nE: It is refused.\nT: The last copy — Negative / boundary\nP: As in [TC01], but one copy is left.\nS: Order it.\nE: It is saved.\nT: New — State / lifecycle\nP: As in [TC02].\nS: a\nE: b\n")
        has("new cases that cite each other, and one that others cite", got, "As in [TC01], but one copy is left.", "As in [TC02].", "[U01]/[AC02]/[TC02] applies", "As in [U01/AC02/TC02].")
        got = later("@@ drop U01/AC04\n", "@@ add U01 as a\nx\ny\n@@ supersede U01/AC02 as b\n@@ text\n## User stories\n@@ to\n- Accepted for [[ACME-7-04]]: \"the refusal\" — [{b}]\n\n## User stories\n"); has("the requirement of an answer", got, "\"the refusal\" — [U01/AC04]\n"); words("that has followed is not left", got, no=(r"^left :\d+ \[U01/AC04\]",))
        got = later("@@ drop U01/AC04\n", "@@ supersede U01/AC02 as b\n@@ text\n## User stories\n@@ to\n- Accepted for [[ACME-7-04]]: \"the refusal\" — [{b}]\n\n## User stories\n"); has("the requirement that is taken back", got, "\"the refusal\" — [U01/AC02]\n"); words("is not left either", got, no=(r"^left :\d+ \[U01/AC04\]",))
        has("a question that was answered stays so", later("@@ drop U01/AC04\n", "@@ supersede U01/AC02 as x\n@@ text U01/AC02\n- [ ] How old?\n@@ to\n- [x] How old? — adopted in Version 2\n", asks), "- [x] How old? — adopted in Version 2\n")
        refused("a step with its number", call("@@ add U01/AC01\nT: x — y\nP: a\nS: 1. Order it. 2. Look.\nE: b\n"), "without its number")
        refused("another's ID in a form nobody can tell", call("@@ text U01/AC01\nshall save the order\n@@ to\nshall save it, as [[ACME-7-02]] says ([U09/AC01])\n"), "behind [[KEY]]", "of its specification"); has("and one that can be told", call("@@ text U01/AC01\nshall save the order\n@@ to\nshall save it, by [U09/AC01] of [[ACME-7-02]]\n"), "by [U09/AC01] of [[ACME-7-02]].")
        got = call("@@ text U01/AC01/TC02\nBoth are saved.\n@@ to\nBoth are saved.\n\n###### Open questions\n\n- [ ] [TC02]: when?\n@@ add U01/AC01\n" + case % ("New", "a", "b")); has("a case goes ahead of the questions of the same call", got, "Both are saved.\n\n**[TC03]: New — Negative / boundary:**", "- *Expected result:* b\n\n###### Open questions\n\n- [ ] [TC02]: when?\n\n#### [AC02]")
        has("an ID in double backticks", call("@@ add U01 after U01/AC01\nx\ny\n", SPEC.replace("I get a book.", "I get a book (``[U01/AC02]``).")), "(``[U01/AC02]``)")
        pair = asks.replace("- [ ] How old?\n", "- [ ] How old?\n- [ ] How old? Or new?\n"); two = "@@ supersede U01/AC02 as x\n@@ text U01/AC02\n- [ ] How old? Or new?\n@@ to\n- [x] How old? Or new? — new\n"
        has("a tick stays on its question", later("@@ supersede U01 as s\n", two, pair), "- [ ] How old?\n- [x] How old? Or new? — new\n")
        # the edits themselves
        for what, edits, word in (("an id that is not there", "@@ text U01/AC09\na\n@@ to\nb\n", "U01/AC09"), ("a name that is not there", "@@ text\nand its text.\n@@ to\nsee [{late}]\n", "late"), ("a name given twice", "@@ add U01 as a\nx\ny\n@@ add U01 as a\nx\ny\n", "a"),
                                  ("an unknown edit", "@@ move U01\n", "move"), ("words ahead of the first edit", "hello\n@@ drop U01/AC03\n", "edits.txt:1"), ("no `to`", "@@ text U01\na\n", "@@ to"), ("a case that lacks a part", "@@ add U01/AC01\nT: x — y\nP: a\nE: b\n", "S:"),
                                  ("a case without a category", "@@ add U01/AC01\nT: x\nP: a\nS: b\nE: c\n", "category"), ("a story below a criterion", "@@ add U01/AC01\nA title\nA text.\n", "T:"), ("no edits", "", "no edit"), ("a name that looks like an id", "@@ add U01 as AC05\nx\ny\n", "AC05")):
            refused(what, call(edits), word)
        got = call("@@ text U01/AC09\na\n@@ to\nb\n@@ text U01/AC01\nnothing\n@@ to\nb\n"); check("each reason is told, not the first alone", got[3].count("\n") == 2, got[3])
        got = call("@@ text U01/AC01\nshall save the order\n@@ to\nshall save it\n", SPEC, "none", "--check"); check("--check writes nothing", got[0] == 0 and got[1] == SPEC and "edited [U01/AC01]" in got[2], got)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = main(["--help"])
        check("--help prints the form of the edits", code == 0 and "@@ supersede <id> as <name>" in out.getvalue())
        crlf = SPEC.replace("\n", "\r\n"); got = call("@@ text U01/AC01\nshall save the order\n@@ to\nshall save it\n", crlf); check("line ends stay", got[1] == crlf.replace("shall save the order", "shall save it"), got[1][:200])
        fenced = SPEC.replace("As a reader, I want to order", "```\n### [U09]: no story\n#### [AC01]: no criterion\n```\n\nAs a reader, I want to order"); has("a heading in a code block is none", call("@@ add story\nx\ny\n", fenced), "### [U03]: x")
        link = os.path.join(tmp, "link.md"); os.symlink(at("target.md", SPEC), link)
        with contextlib.redirect_stderr(io.StringIO()) as err, contextlib.redirect_stdout(io.StringIO()):
            try:
                code = main([link, "--edits", at("e.txt", "@@ drop U01/AC03\n"), "--base", "none"])
            except Exception:
                code = None
        check("no writing through a link", code == 2 and "link" in err.getvalue() and open(at("target.md"), encoding="utf-8").read() == SPEC, err.getvalue())
    print("spec-items selftest: %d checks, %d failed" % (ran[0], len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(selftest() if sys.argv[1:] == ["--selftest"] else main(sys.argv[1:]))
