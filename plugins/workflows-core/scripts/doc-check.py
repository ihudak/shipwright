#!/usr/bin/env python3
"""doc-check.py — what does not hold together in a specification, design, PRD, ARD or threat model.

  doc-check.py <document> [--kind <kind>] [--folder <folder>] [--specs <root> --ref <ref>] [--base <copy>]
               [--repo <slug>=<clone>@<commit>]... [--read-at <slug>=<commit>]... [--changes] [--places] [--counts] [--max <n>]
  doc-check.py <document> [--kind prd|specification] --base <copy> --again
  doc-check.py <document> [--kind <kind>] --base <copy> --replaced
  doc-check.py <document> [--kind <kind>] --repo <slug>=<clone>@<commit>... --cited
  doc-check.py --selftest

It reads and reports. It asks nothing, changes nothing and stops nothing: what a find means is its reader's to say. One line
for each find, `<document>:<line>: <what>`, and nothing where there is none: first what is gone, which has no line, and last
the list of --changes, each line of which ends `since the copy before`. An id cited in several places is one find, the other
places behind it: `(and :40, :52 and 9 more)`, each of them with --places. So are the threat entries of a design whose threats one
model no longer holds live: their count and the first four pairs, all of them with --places.

<kind> is prd, specification, design, ard or threat-model; left out, the document's name says it, an archived copy's too.
<folder> is the feature folder the document belongs to, for a draft that stands elsewhere; left out, the one it stands in,
where its name is the document's own. What it builds on is read there and in the folders above it, up to specifications/:
from the disk, or, with --specs and --ref, as that ref holds it.

Found in any kind, by the item patterns of lineage-kinds.json (lineage.py beside this script):
  - an id given to two items, and a number its series skips;
  - a live item, or text outside every item, that cites an id its document does not hold, or one superseded or withdrawn, the id
    in brackets. An id named as history is none: in a ticked entry, a note another command wrote, an option that lost, a sentence
    that a date opens, beside words such as formerly, unlike, replaces, was withdrawn or lost, or in the item that replaced it. Of one that
    ended the line says `names …, which … replaced`, which is true of a mention of what was too: its reader tells the two apart;
  - the same of an id of another document of the folder, or of the folders above it, and a [[KEY]] of this PRD with no folder.
    A PRD-level specification's id is told by those words before it; one of its ids cited without them is said once for all;
  - a marker that names no item, or, in a PRD or an ARD, one that is not live itself, and one in a form no reader takes for one.
With --base, the copy that stood before: an item or a frontmatter key it held that is gone, and, of a specification or a PRD, a
question, a refinement note or an `ARD deviation:` line; an item not live whose text is another; one revived; and, of a threat
or a design's threat entry that is still live, a Where or an Answers that is another.
--again does something else, and nothing of the rest: it says where a second review looks first, <copy> being the text the first one read. The
reviewer reads the whole document all the same: this list is a help, and an edit that makes a far item untrue in other words is found by no
program. One line for each item, `<id> :<first line>-<last>: <why>`, one for each line outside every item, and `<id> is gone`: what was edited since, and what
  - opens with the situation an edited criterion opens with, or opened with: the same words up to "the ... shall", the articles aside,
  - uses a term an edited text explains, where what it says from there on is another: `**Active order** means`, `**Active order**:`, or a name in
    quotes or backticks that `means` or `stands for` something; a test case explains no term,
  - holds a number, or a name in quotes or backticks, that an edit took out: "within a minute" there, "1 minute" or "60 s" here.
--replaced is a list of its own too, for a session file to take: the text that each item changed, gone or no longer live since held in
<copy>, and each line outside every item that no longer stands under its heading, as `- <id>:` with the old text quoted under it. An item's cases are items of their own, and its
questions lines outside every item. What is new it does not list: --changes does.
--changes lists beside them each item added, changed, superseded or withdrawn since, to be held against what was meant.
Of one kind alone:
  specification  a criterion without a happy path or a negative case, or with more than one `shall`, save one that stood so in
                 the copy before; a header count of open questions that is another, in a design too
  design         a live criterion of the specification that Requirements coverage, Test strategy or the post-release checks do
                 not name, and a test case left out where others of its criterion are named, each only where that section names
                 criteria at all; a threat entry whose Test, interface or threat is not there, and two that answer one threat
  ard            a field a decision lacks or leaves empty; a contract row with no [AD#N], one naming a producer or a consumer that
                 components: does not list, or none, or a status that is none; a `Read with` of the decision behind a contract
                 row, which is never kept beside another; how many points of what it says of today, under Grounding findings and
                 under Edge cases & risks, cite no line of code, one line for each section: which of them speaks of the code as
                 it is, and so needs one, is its reader's to say
  threat-model   a field that lacks, is empty or out of its order, in a design's threat entry too; the three tests of a stale
                 threat (threat-model-format §6), of live threats alone
With --repo, once for each repository, each `<path>:<line>` cited, save in a note or a ticked entry: a file that is not there at
that commit, which is not said where one of the repositories could not be read, a line past its end, one that is blank, or a range that is, and, in an ARD that names
the commit it was read at (`- <slug> @ <commit>` under grounded_repos), a line that has moved or changed since. A citation that
carries a commit of its own is read at that one, and tested for no move. One whose path fits several files is tested for nothing, and a last line says
which these are.
--cited is a list of its own: for each such citation the line of the document, the place, and the first words that stand there, for its reader to hold
against the sentence. Whether a line says what is claimed of it no program can tell.
--read-at gives, for a repository --repo names, the commit the document was read at, which a design does not say: a cited line that has moved
or changed since is told of any document then. And where the two commits differ, up to three lines say what else moved: how many files changed
in between, and which of them the document cites, by their path; which changed file locks the version of a dependency, cited or not; and
which lines cite the repository in a sentence that speaks of a whole surface (WHOLE), since a new file can break such a one and no cited
file shows it. A file that is new, and that the document does not name, is in the first number alone.

`not checked: <what> (<why>)` stands for each thing asked for that could not be read. --counts adds one line, `counts: ...`,
the live items of the kind. At most <n> finds are printed, 80 unless --max says otherwise, then how many more there are.

A specification and a design hold fixed lines too, in which their Epic speaks with another one about a request or a need (fixed_lines.py). What such a
line says is repeated from another Epic, or for one, so no find comes of it, nor of its having gone since the copy before, and no list names
it. One thing counts: a `Need not decided` that nobody has ticked is an open question, for the header's count and for --counts, in
whichever section it stands.

What it cannot judge it leaves out: whether a sentence is still true of the id that replaced another, whether a row or a test
fits its criterion, which threats land on a design. No find is no proof that the document is right.
Exit 0: it ran, whatever it found. Exit 2: it did not, and stderr holds one line, `doc-check: not run (<why>)`.
Python standard library only, 3.9 on. git runs through lineage.py's inert read.
"""

from __future__ import annotations

import argparse
import collections
import importlib.util
import os
import re
import sys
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

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ("prd", "specification", "design", "ard", "threat-model")


class NotRun(Exception):
    """Why the script could not do what it was asked, in one line."""


def _lineage():
    path = os.path.join(HERE, "lineage.py")
    spec = importlib.util.spec_from_file_location("lineage_for_check", path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as exc:
        raise NotRun(f"{path} cannot be loaded: {exc}")
    return module


L = _lineage()

# --------------------------------------------------------------------------- a document, read into its items

Part = collections.namedtuple("Part", "path at lines dead note")
Part.__doc__ = """One item, or one stretch of text outside every item (path ()): its id path, ('U1', 'AC2') or ('AD#3',); the line it opens on;
its own lines by their places, no nested item's among them; the path of the item, itself or one above it, whose marker says that
it is not live, or None; and whether it is a section of notes."""

MARKER = re.compile(r"\*\*(Superseded by|Withdrawn):\*\*\s*(.*)")
OWN_MARKER = re.compile(r"^-\s+\*\*(Superseded by|Withdrawn):\*\*\s*(.*)")  # a threat's: its own list item at a line's start
HEAD_MARKER = re.compile(r" — (Superseded by|Withdrawn)\b(.*)$")  # a specification's: on the item's own line
NEARLY = {"specification": re.compile(r"(?:\s[–-]|[(\[—])\s*(?:superseded by \[|withdrawn \d{4}-)", re.I), "prd": re.compile(r"\*\*(?:Superseded by|Withdrawn)\*\*\s*:")}
NEARLY.update({"ard": NEARLY["prd"], **dict.fromkeys(("threat-model", "design"), re.compile(r"^\s*(?:-\s+)?\*\*(?:Superseded by|Withdrawn)(?::\*\*|\*\*\s*:)"))})
TICKED = re.compile(r"^\s*[-*]\s+\[[xX]\]")
OPEN = re.compile(r"^\s*[-*]\s+\[ \]")
ENTRY = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\**\[([A-Z]+#\d+)\]")  # a list line that opens with an id, in whatever form
SEVERAL = re.compile(r"\s*[-*]\s+\[[A-Z]+#\d+\]\s*(?:[,/&–—-]|and\b|to\b)\s*\[")  # a list line that opens with more than one id: it cites them
DEFINES = {"prd": ("US", "AC", "SM", "SMC", "UC", "FR"), "ard": ("AD",), "threat-model": ("TH",), "specification": ("U", "AC", "TC"), "design": ("DT",)}


def series(ident):
    """The letters an id opens with, a hash kept: AC# of AC#4, AC of AC02."""
    return re.match(r"[A-Z]+#?", ident).group(0)


def number(ident):
    return int(re.search(r"\d+$", ident).group(0)[:9])


class Doc:
    """A document's text and what it is made of."""

    def __init__(self, kind, text, name):
        self.kind, self.name = kind, name
        text = text.removeprefix("\ufeff").replace("\r\n", "\n")
        self.text = L.blanked(kind, text)  # without what two Epics say to each other, each line where it stands
        self.needs = [item.first for item in L._fixed_lines().items(text) if item.kind == "need" and item.box == " " and item.column is None] if self.text != text else []  # the lines of what is still to be decided
        self.front, body = L._parted(self.text)
        self.lines = body.split("\n")
        self.offset = len(self.text.split("\n")) - len(self.lines)
        self.code = L._code(kind, self.lines)
        row = L.kinds()[kind]
        self.ignored = [re.compile(p) for p in row["ignore_lines"]] + [re.compile(r"^\s*[-*]\s+(?:\[[xX]\]\s+)?ARD deviation:")]
        self.listed = set()  # ids that open a list line of another section than their series is written in, or in another form: cited there
        self.labels = set()  # the lines that name the story whose criteria follow
        self.marks, self.at, self.parts = {}, {}, []
        for path, at, lines, note in self._outline(row):
            mark = path and self._marker(at, lines) or None  # of one given twice, each is read by its own
            if path:
                self.marks.setdefault(path, mark)
            dead = path if mark else next((path[:n] for n in range(len(path) - 1, 0, -1) if self.marks.get(path[:n])), None)
            self.parts.append(Part(path, at, lines, dead, note))
            if path:
                self.at.setdefault(path, self.parts[-1])

    def _outline(self, row):
        """[path, line, lines, note] of each part, in the document's order."""
        starts = [(it["level"], re.compile(it["start"])) for it in row["items"]] or [(1, re.compile(r"^###\s+\[(DT#\d+)\]"))]
        label = re.compile(row["label"]) if row.get("label") else None
        noted = L._noted(self.kind, self.lines, self.code)
        home = self._homes(starts) if self.kind == "prd" else {}
        out, stack, section = [[(), 0, {}, False]], [], ""  # stack: (level, depth, part)
        for i, line in enumerate(self.lines):
            code = i in self.code
            h = None if code else L.HEADING.match(line)
            depth = len(h.group(1)) if h else 0
            if h and depth <= 2:
                section = line.strip()
            if i in noted:
                if not out[-1][3]:
                    out.append([(), i, {}, True])
                out[-1][2][i] = line
                continue
            item = None if code or self.kind == "design" and section != "## Threat review" else \
                next(((level, m.group(1)) for level, m in ((lv, rx.search(line)) for lv, rx in starts) if m), None)
            if item and home.get(series(item[1]), section) != section and not (h and re.search(r"stories|criteria", section, re.I)) or item and SEVERAL.match(line):
                self.listed.add((L._part(item[1]),))
                item = None
            elif not item and not code and self.kind == "prd" and ENTRY.match(line):
                self.listed.add((L._part(ENTRY.match(line).group(1)),))
            if item:
                level, ident = item
                stack = [s for s in stack if s[0] < level]
                out.append([(*(s[2][0][-1] for s in stack), L._part(ident)), i, {i: line}, False])
                stack.append((level, depth or 7, out[-1]))
                continue
            held = len(stack)
            if h:
                stack = [s for s in stack if s[1] < depth]
            if label and not code and (label.match(line) or L._LIKE_LABEL.match(line)):
                stack = []
                self.labels.add(i)
            if not stack and (held or 0 < depth <= 2 or out[-1][0] or out[-1][3]):
                out.append([(), i, {}, False])
            (stack[-1][2] if stack else out[-1])[2][i] = line
        return out

    def _homes(self, starts):
        """{series: the `## ` section its requirements are written in}, of a PRD, whose other sections can open a line with an id too: the
        section named for them, else the one that holds the most, else the one that heads them, the first of two alike."""
        section, seen = "", collections.defaultdict(dict)
        for i, line in enumerate(self.lines):
            h = None if i in self.code else L.HEADING.match(line)
            if h and len(h.group(1)) <= 2:
                section = line.strip()
            for _, rx in starts if i not in self.code and not SEVERAL.match(line) else ():
                m = rx.search(line)
                if m:
                    seen[series(m.group(1))].setdefault(section, (set(), set()))[not h].add(m.group(1))
        named = {"US#": "stories", "AC#": "criteria", "SM#": "metric", "SMC#": "metric", "UC#": "use case", "FR#": "requirement"}
        return {s: max(at, key=lambda name: (named[s] in name.lower(), len(at[name][0] | at[name][1]), len(at[name][0]))) for s, at in seen.items()}

    def _marker(self, at, lines):
        """What an item's own text says of its end, as (word, the rest of it), or None."""
        if self.kind == "specification":
            m = HEAD_MARKER.search(self.lines[at])
            return (m.group(1), m.group(2).strip()) if m else None
        rx = OWN_MARKER if self.kind in ("threat-model", "design") else MARKER
        m = next((m for m in (rx.search(line) for i, line in sorted(lines.items()) if i not in self.code) if m), None)
        return (m.group(1), m.group(2).strip()) if m else None

    def has(self, path):
        """Whether the document holds an item, or lists its id; True too of a series it writes no item of."""
        s = series(path[0])
        return path in self.at or path in self.listed or not any(series(p[0]) == s for p in self.at)

    def section(self, name):
        """The lines of a `## ` section by their places, its heading left out; {} where there is none."""
        out, inside = {}, False
        for i, line in enumerate(self.lines):
            if i not in self.code and re.match(r"#{1,2}\s", line):
                inside = line.strip() == "## " + name
            elif inside:
                out[i] = line
        return out

    def after(self, path):
        """The paths of the items that the marker of one says replaced it, each in its own scope."""
        word, rest = self.marks[path]
        if word != "Superseded by":
            return []
        said = [p for c in L._CITED.findall(rest.split(" — ")[0]) for p in L._id_paths(c)]
        return [p if "#" in p[0] or p[0].startswith("U") else path[:-1] + p for p in said]


def shown(path):
    """An id path as a person reads it, a specification's numbers with their zero: [U02]/[AC03], [AD#4]."""
    return "/".join("[%s]" % (x if "#" in x else series(x) + "%02d" % number(x)) for x in path)


def listed(paths, most=12):
    """Ids in one line, those of one story behind its id once, no more than <most> of them."""
    out, story = [], None
    for path in paths[:most]:
        out.append(shown(path[1:] if len(path) > 1 and path[:1] == story else path))
        story = path[:1]
    return ", ".join(out) + (f" and {len(paths) - most} more" if len(paths) > most else "")


def fate(doc, path):
    """What became of an item that is not live: `superseded by [AC05]`, `withdrawn`; `withdrawn with [U01]` where the one above went."""
    top = doc.at[path].dead
    by = ", ".join(map(shown, doc.after(top)))
    return ("withdrawn" if doc.marks[top][0] == "Withdrawn" else "superseded" + (f" by {by}" if by else "")) + ("" if top == path else f" with {shown(top)}")


def ended(doc, path):
    """The same behind a cited id, in words that are true of a mention of what was too: `which [AC05] replaced`, `which was withdrawn`."""
    top, by = doc.at[path].dead, " and ".join(map(shown, doc.after(doc.at[path].dead)))
    return (f"which {by} replaced" if by else "which was " + ("withdrawn" if doc.marks[top][0] == "Withdrawn" else "superseded")) + ("" if top == path else f" with {shown(top)}")


# --------------------------------------------------------------------------- how a sentence names an id

# an id named as what was, not as what holds: by the words right before it or right behind it, or by a date that opens the sentence.
# A word further off speaks of something else: `the previous order is shown, as [AD#2] rules` cites it as what holds. A word that can end a
# sentence before a bare id (`rows are dropped [AD#2]`, `is not [AD#2]`) counts only where it opens one, or stands behind an article, a comma,
# a colon or a bracket: a live citation passed over is worse than a line too many
_WAS = (r"former|formerly|unlike|instead of|in place of|rather than|replac(?:es|ing)|supersed(?:es|ing)|(?:took|takes|taken) over from|closed with|used to be"
        r"|(?:(?<=\bthe\s)|(?<=\bthis\s)|(?<=^)|(?<=[-*,;:(]\s)|(?<=[(*_~-]))(?:old|ex|previous|previously|earlier|superseded|withdrawn|dropped|replaced|replace|retired|merged|was|were|no longer|not)")
BEFORE = re.compile(rf"(?:(?<![\w-])(?:{_WAS})[\s:`*]+(?:(?:what|the|by|with|decision|story|criterion|rule)[\s`*]+)*|\b(?:until|till)\s+(?:(?-i:[A-Z][a-z]+|\d[\w.-]*|then|that)\s+){{0,2}}|~~)$", re.I)
_ENDED = r"(?:superseded|withdrawn|replaced|dropped|gone|retired|merged|renumbered|moved)\b"
BEHIND = re.compile(rf"^[`*)\]]*(?:'s|’s)?\s*(?:~~|→|->|=>|\(?(?:had(?=\s+(?:it|was|were|is)\b|\s*(?:[,.;]|$))|(?:went|lost|used to|(?:is\s+)?no longer(?! than))\b|became\s+\[|until\s+(?-i:[A-Z]|\d)"
                    rf"|(?:is|are|was|were|got|now|has(?:\s+since)?\s+been)\s+{_ENDED}|{_ENDED}(?=\s*(?:[).,;:]|by\b|$))))", re.I)
DATED = re.compile(r"^[\s\-*>(|]*\d{4}-\d{2}-\d{2}\b")
_LIST = re.compile(r"(?:\[[A-Z]+#?\d+(?:/[A-Z]+\d+)*\][\s,/&`*]*(?:and\s+)?)+$")


def history(text, start, end):
    """Whether a sentence names the id that stands at [start, end) as what was."""
    before = _LIST.sub("", text[max(0, start - 300):start])  # of a list of ids, what stands before the first counts for each
    return bool(DATED.match(text) or BEFORE.search(before) or BEHIND.match(text[end:end + 60]))


FOREIGN = re.compile(r"\[\[|PRD-level|\bparent(?:'s)? specification|\bsibling", re.I)  # another document's ids stand in this sentence
SENTENCE = re.compile(r"(?<=[.;!?])\s+|(?<!\\)\|")  # or a table's cell


def cited(text):
    """(id path, what else it can be, the file named right before it) of each id a sentence cites. `[U02] [AC16]` is a criterion of U02, as
    `[U02]/[AC16]` is; an [AC16] further on can be one of U02's too."""
    behind, last, end = (), (), 0
    for m in L._CITED.finditer(text):
        file = re.search(r"([\w.-]+\.md)[\s`]*$", text[max(end, m.start() - 80):m.start()])
        for n, path in enumerate(L._id_paths(m.group(0))):
            level = L._LEVELS.get(series(path[0])) or 0
            other = behind[:level] + path if level and len(behind) >= level else None
            if other and n == 0 and len(last) == level and not text[end:m.start()].strip(" /"):
                path, other = last + path, None
            behind, last = path if path[0].startswith("U") else behind, path if path[0].startswith("U") else ()
            yield path, other, file and file.group(1), m.span()
        end = m.end()


def sentences(doc, part, skip=()):
    """(line, sentence) of what a part's own lines say of today: no code, no marker, no ticked entry, no option that lost, no history,
    and none of the fields named in <skip>."""
    lost = ticked = False
    for i, line in sorted(part.lines.items()):
        if i in doc.code:
            continue
        if L.HEADING.match(line):
            lost = bool(re.search(r"alternatives|history|change ?log", line, re.I))
        field = re.match(r"\s*(?:[-*]\s+)?\*\*([A-Z][\w ]*):\*\*", line)
        if field:
            lost = field.group(1) == "Alternatives"
        ticked = bool(TICKED.match(line)) or ticked and line[:1] in " \t" and bool(line.strip()) and not re.match(r"\s*[-*]\s", line)
        if lost or ticked or MARKER.search(line) or field and field.group(1) in skip:
            continue
        if doc.kind == "specification" and i == part.at:
            line = HEAD_MARKER.sub("", line)
        for said in SENTENCE.split(L._ADDRESS.sub("]", line)):
            if said.strip():
                yield i, said.strip()


# --------------------------------------------------------------------------- what stands around a document

class Tree:
    """The specs tree, from the disk or as a ref holds it."""

    def __init__(self, folder, specs=None, ref=None):
        self.specs, self.ref, self.folder = specs, ref, None
        self.why = None
        if not folder:
            return
        folder = os.path.abspath(folder)
        if ref:
            self.folder = os.path.relpath(os.path.realpath(folder), os.path.realpath(specs)).replace(os.sep, "/")
            if self.folder.startswith(".."):
                raise NotRun(f"{folder} does not lie in {specs}")
            try:
                if L._commit(specs, ref) is None:
                    raise NotRun(f"{ref} names no commit in {specs}")
            except L.LineageError as exc:
                raise NotRun(str(exc))
        else:
            self.folder = folder

    def chain(self):
        """The document's folder and those above it, up to the one that holds the whole tree; at most three."""
        out, at = [], self.folder
        while at and len(out) < 3 and os.path.basename(at) not in ("", ".", "specifications"):
            out.append(at)
            at = os.path.dirname(at)
            if not L._from_key(os.path.basename(out[-1])):
                break  # a folder named for no key: what stands above it is none of this tree
        return out

    def names(self, folder):
        if self.ref:
            return L._names_at(self.specs, self.ref, folder)
        try:
            return set(os.listdir(folder))
        except OSError:
            return set()

    def text(self, folder, name):
        """A document's text, or None where it is not there; NotRun's reason goes to why where it cannot be read."""
        try:
            if self.ref:
                path = f"{folder}/{name}"
                blob = L._blob_at(self.specs, self.ref, path)
                return L._text_at(self.specs, blob, path) if blob else None
            with open(os.path.join(folder, name), encoding="utf-8", errors="replace", newline="") as fh:
                return fh.read()
        except FileNotFoundError:
            return None
        except (OSError, L.LineageError) as exc:
            self.why = str(exc)
            return None

    def doc(self, folder, name, above=1):
        """The Doc of a document of the tree, or None; called by its name alone where it stands beside the one that is checked."""
        text = self.text(folder, name)
        if text is None:
            return None
        doc = Doc(L.kind_of(name), text, name if above == 0 else f"{os.path.basename(folder)}/{name}")
        doc.folder = os.path.basename(folder)
        return doc

    def prd(self):
        """(the PRD's folder, its key as its own frontmatter gives it), or (None, None)."""
        for folder in self.chain():
            text = self.text(folder, "prd.md") or self.text(folder, "brd-link.md")
            for line in L._parted(text)[0] if text else ():
                m = L._FIELD.match(line)
                if m and m.group(1) == "key" and re.fullmatch(L._KEY, L._scalar(m.group(2))):
                    return folder, L._scalar(m.group(2))
        return None, None


def neighbours(tree, own):
    """{kind: [Doc]} of the documents beside this one and in the folders above it, the nearest first."""
    out = collections.defaultdict(list)
    for n, folder in enumerate(tree.chain()):
        for name in sorted(tree.names(folder)):
            if L.kind_of(name) in KINDS and not (n == 0 and name == own):
                doc = tree.doc(folder, name, n)
                if doc:
                    out[doc.kind].append(doc)
    return out


def of_key(name, key):
    """Whether a folder's name is that of this key."""
    return bool(re.match(re.escape(key) + r"(?:[-_]|$)", L._from_key(name) or ""))


# --------------------------------------------------------------------------- the checks

class Check:
    def __init__(self, doc, beside, tree, base=None, own=None):
        self.doc, self.beside, self.tree, self.base, self.own = doc, beside, tree, base, own  # own: its name in the feature folder
        self.finds, self.missed, self.cites = [], [], {}  # cites: what is wrong with a cited id -> [(line, the item that cites it)]

    def find(self, i, what):
        """One find, at the document's line <i> (its place in the body), or at none."""
        self.finds.append((None if i is None else self.doc.offset + i + 1, what))

    def cite(self, i, part, what):
        """One place of a citation that does not hold: each cited id is one find, with all its places."""
        self.cites.setdefault(what, []).append((i, shown(part.path) + " " if part.path else ""))

    def cited_at(self, most=6):
        """One find for each cited id, <most> places behind the first; all of them where <most> is None."""
        for what, places in self.cites.items():
            at = sorted({i for i, _ in places})
            told = at[1:] if most is None else at[1:1 + most]
            more = [":%d" % (self.doc.offset + i + 1) for i in told] + ([f"{len(at) - 1 - len(told)} more"] if len(at) > 1 + len(told) else [])
            also = f" (and {', '.join(more[:-1])}{' and ' if more[:-1] else ''}{more[-1]})" if more else ""
            self.find(at[0], (places[0][1] if len({who for _, who in places}) == 1 else "") + what + also)

    # ---- ids

    def ids(self):
        scopes = collections.defaultdict(dict)
        for part in self.doc.parts:
            first = part.path and self.doc.at[part.path]
            if first and first is not part:
                self.find(part.at, f"{shown(part.path)} is given twice, first on line {self.doc.offset + first.at + 1}")
            elif first:
                scopes[part.path[:-1], series(part.path[-1])][number(part.path[-1])] = part
        for (above, s), held in scopes.items():
            want, aside = 1, {number(p[0]) for p in self.doc.listed if not above and series(p[0]) == s}  # one that stands there in another form is not missing
            for n in sorted(aside | set(held)):
                if n > want and n in held:
                    names = " to ".join(shown((f"{s}{k}",)) for k in dict.fromkeys((want, n - 1)))
                    self.find(held[n].at, f"{names} {'is' if n - want == 1 else 'are'} missing before {shown(held[n].path)}")
                want = n + 1

    def markers(self):
        doc = self.doc
        for path, mark in doc.marks.items():
            if not mark:
                part = doc.at[path]
                i = next((i for i in ([part.at] if doc.kind == "specification" else sorted(part.lines)) if i not in doc.code and NEARLY[doc.kind].search(doc.lines[i])), None)
                if i is not None and not part.dead:
                    self.find(i, f"{shown(path)} says that it ended in a form that no reader takes for a marker, and counts as live")
                continue
            i, (word, rest) = doc.at[path].at, mark
            if doc.kind == "specification":
                one = r"\[[A-Z]+\d+\](?:/\[[A-Z]+\d+\])*"
                if not re.match(rf"{one}(?:(?:, | and ){one})*, \d{{4}}-\d\d-\d\d$" if word == "Superseded by" else r"\d{4}-\d\d-\d\d: \S", rest):
                    self.find(i, f"{shown(path)}: its marker is not in the form ` — {'Superseded by [<id>], <date>' if word == 'Superseded by' else 'Withdrawn <date>: <reason>'}`")
            elif word == "Withdrawn" and not rest.strip(" .—-"):
                self.find(i, f"{shown(path)} is withdrawn with no reason")
            if word == "Withdrawn":
                continue
            if not doc.after(path):
                self.find(i, f"{shown(path)} is superseded, and its marker names no item")
            for by in doc.after(path):
                if by == path:
                    self.find(i, f"{shown(path)} is superseded by itself")
                elif by not in doc.at:
                    self.find(i, f"{shown(path)} is superseded by {shown(by)}, which is not there")
                elif doc.at[by].dead and doc.kind in ("prd", "ard"):  # the other kinds follow the chain
                    self.find(i, f"{shown(path)} is superseded by {shown(by)}, which is not live: {fate(doc, by)}")

    def citations(self):
        """Each id a live item, or text outside every item, cites as what holds, of this document or of one beside or above it."""
        doc, theirs = self.doc, {}
        above = next((d for d in self.beside.get("specification", []) if "/" in d.name), None)  # the PRD-level specification
        others = {s + "#": self.beside.get(k, []) for k in ("prd", "ard", "threat-model") for s in DEFINES[k]}
        spec = next(iter(self.beside.get("specification", [])), None) if doc.kind == "design" else None
        skip = {"threat-model": ("Where", "Disposition"), "design": ("Answers", "Threat")}.get(doc.kind, ())  # tested as what they are
        for part in doc.parts:
            if part.dead or part.note:
                continue
            for i, text in sentences(doc, part, skip):
                foreign = FOREIGN.search(text)
                if above and foreign and foreign.group(0) == "PRD-level":
                    for path, _, _, at in cited(text[foreign.start():]):
                        if not history(text[foreign.start():], *at) and path[0].startswith("U") and (path not in above.at or above.at[path].dead):
                            self.cite(i, part, f"names {shown(path)} of {above.name}, {ended(above, path)}" if path in above.at else f"cites {shown(path)} of {above.name}, which is not there")
                for path, other, file, at in cited(text[:foreign.start()] if foreign else text):
                    s, docs = series(path[0]), []
                    if s in others:
                        docs = ([doc] if s[:-1] in DEFINES[doc.kind] else []) + others[s]
                        docs = [d for d in docs if (self.own if d is doc else os.path.basename(d.name)) == file] or docs
                    elif doc.kind == "specification" and s in L._LEVELS:
                        up = L._LEVELS[s]
                        if up and (len(part.path) < up or series(part.path[0]) != "U"):
                            continue  # a criterion named outside every story: nobody can say whose
                        path, docs = part.path[:up] + path, [doc]
                        path = other if path not in doc.at and other in doc.at else path
                    elif spec and s == "U":
                        docs = [spec]
                    held = [d for d in docs if path in d.at]
                    if path == part.path or not docs or any(not d.at[path].dead for d in held):
                        continue
                    own = docs == [doc]
                    heir = held and held[0] is doc and part.path and any(part.path[:len(by)] == by for by in doc.after(doc.at[path].dead))  # what replaced it tells what it replaced
                    if held and not heir and not history(text, *at) and i not in doc.labels:
                        what = f"names {shown(path)}{'' if held[0] is doc else ' of ' + held[0].name}, {ended(held[0], path)}"
                    elif not held and not foreign and not self.tree.why and not any(d.has(path) for d in docs):
                        what = f"cites {shown(path)}, which is not " + ("there" if own else "in " + " or ".join(d.name for d in docs))
                    else:
                        continue
                    if not held and above and doc.kind == "specification" and path in above.at and not (self.base and path in self.base.at):
                        theirs.setdefault(path, i)
                        continue
                    self.cite(i, part, what)
        if theirs:
            self.find(min(theirs.values()), f"{listed(list(theirs))} {'is' if len(theirs) == 1 else 'are'} not this document's own, and {above.name} holds {'it' if len(theirs) == 1 else 'them'}: "
                      "`PRD-level specification` before an id says so")

    def keys(self):
        """A [[KEY]] below this PRD's key that names no folder of it, and an id cited beside a key that its document says is not live."""
        doc, (top, prd) = self.doc, self.tree.prd()
        if not top:
            return
        names, docs = self.tree.names(top), {}
        for part in doc.parts:
            if part.dead or part.note:
                continue
            for i, text in sentences(doc, part, ("Answers", "Threat") if doc.kind == "design" else ("Where", "Disposition") if doc.kind == "threat-model" else ()):
                for m in re.finditer(r"\[\[(%s)\]\](?:(?:'s|’s)?\s+(?:([\w.-]+\.md)\s+)?(%s(?: \[AC\d+\])?))?" % (L._KEY, L._CITED.pattern), text):
                    if history(text, m.start(), m.end()):
                        continue
                    key, name, said_so = m.group(1), m.group(2), m.group(3)
                    folder = top if key == prd else next((f"{top}/{n}" for n in sorted(names) if of_key(n, key)), None)
                    if folder is None:
                        if key.startswith(prd + "-"):
                            self.cites.setdefault(f"[[{key}]] has no folder in {os.path.basename(top)}", []).append((i, ""))
                        continue
                    for path, _, _, _ in cited(said_so or ""):
                        s = series(path[0])
                        file = name or next((k + ".md" for k, own in DEFINES.items() if s.rstrip("#") in own and ("#" in s) == (k != "specification")), None)
                        if not file or L.kind_of(file) not in KINDS:
                            continue
                        if (folder, file) not in docs:  # the document itself is read as it is checked, wherever it stands
                            docs[folder, file] = doc if folder == self.tree.folder and file == self.own else self.tree.doc(folder, file)
                        there = docs[folder, file]
                        if there and (path in there.at and there.at[path].dead or not there.has(path)):
                            self.cite(i, part, f"names {shown(path)} of {there.name}, {ended(there, path)}" if path in there.at else f"cites {shown(path)} of {there.name}, which is not there")

    # ---- against the copy before

    @staticmethod
    def _own_text(doc, part):
        """An item's own text to compare: its open and ticked questions, its deviation lines, the lines its kind ignores and its marker left out."""
        rx, out, aside = OWN_MARKER if doc.kind in ("threat-model", "design") else MARKER, [], False
        for i, line in sorted(part.lines.items()):
            if i != part.at:
                aside = any(r.search(line) for r in doc.ignored) or aside and line[:1] in " \t" and bool(line.strip()) and not re.match(r"\s*[-*]\s", line)
                if aside or L.RULE.match(line):
                    continue
            out.append(HEAD_MARKER.sub("", line) if doc.kind == "specification" and i == part.at else rx.sub("", line))
        return " ".join(" ".join(out).split())

    def against(self, changes):
        doc, base = self.doc, self.base
        for path, was in base.at.items():
            now = doc.at.get(path)
            if now is None:
                if all(path[:n] in doc.at for n in range(1, len(path))):
                    self.find(None, f"{shown(path)} is gone: the copy before held it")
            elif was.dead and not now.dead:
                self.find(now.at, f"{shown(path)} is live again: in the copy before it was {fate(base, path)}")
            elif now.dead and self._own_text(base, was) != self._own_text(doc, now):
                self.find(now.at, f"{shown(path)} is not live ({fate(doc, path)}), and its text is not what the copy before held")
            elif not now.dead and doc.kind in ("threat-model", "design"):
                for field in ("Where",) if doc.kind == "threat-model" else ("Answers", "Where"):
                    a, b = (next(iter(fields(d, p).get(field, [])), None) for d, p in ((base, was), (doc, now)))
                    if a and b and a[1] != b[1]:
                        self.find(b[0], f"{shown(path)} has another {field} than in the copy before: that makes it a new entry")
        keys = [[m.group(1) for m in map(L._FIELD.match, d.front) if m] for d in (base, doc)]
        for key in keys[0]:
            if key not in keys[1] and key not in ("upstreams", "inputs_at", "unfinished"):
                self.find(None, f"the frontmatter key {key}: is gone: the copy before held it")
        if doc.kind in ("prd", "specification"):
            plain = lambda line: " ".join(re.sub(r"[*`_]", "", re.sub(r"^\s*[-*]\s+(?:\[[ xX]\]\s+)?", "", line)).split())
            now = "\n".join(plain(line) for line in doc.lines)
            notes = base.section("Refinement notes")
            for i, line in enumerate(base.lines):
                if i not in base.code and (OPEN.match(line) or TICKED.match(line) or i in notes and re.match(r"[-*]\s", line) or "ARD deviation:" in line and re.match(r"\s*[-*]\s", line)):
                    if plain(line)[:60] not in now:  # settled, it is ticked with what became of it behind it
                        self.find(None, f"a note is gone that the copy before held: {clean(plain(line)[:60])}")
        if changes:
            got = L.compare(doc.kind, base.text, doc.text)
            for word, held in (("is new", got["added"]), ("changed", got["changed"]), ("is no longer live", got["withdrawn"])):
                for key in held:
                    path = L._id_path(key) if key.startswith("[") else None
                    part, was = doc.at.get(path), base.at.get(path)
                    if part or not path:  # one that is gone is told above
                        self.find(part and part.at, f"{clean(shown(path) if path else key)} {'is no longer live' if part and part.dead and was and not was.dead else word} since the copy before")

    # ---- one kind's own

    def specification(self):
        doc, same = self.doc, collections.defaultdict(list)  # same: what is said of a criterion -> the criteria it is said of
        for part in doc.parts:
            if len(part.path) != 2 or part.dead:
                continue
            cases = [p for p in doc.parts if p.path[:2] == part.path and len(p.path) == 3 and not p.dead]
            has = [" / ".join(x.strip() for x in doc.lines[c.at].split(":**")[0].rpartition(" — ")[2].replace("-", " ").lower().split("/")) for c in cases]
            lacks = [w for w in ("Happy path", "Negative / boundary") if not any(h.startswith(w.lower()) for h in has)]
            if lacks:
                same["has no " + (f"{' and no '.join(lacks)} test case" if cases else "test case")].append(part)
            text = " ".join(line for i, line in sorted(part.lines.items()) if i not in doc.code and not L.HEADING.match(line) and not any(r.search(line) for r in doc.ignored))
            times = len(re.findall(r"\bshall\b", re.sub(r"`[^`]*`|\"[^\"]*\"|“[^”]*”", "", text), re.I))
            old = self.base and self.base.at.get(part.path)
            if times > 1 and not (old and self._own_text(self.base, old) == self._own_text(doc, part)):  # one that stood so is split by nobody
                same["says `shall` more than once, and is to be one statement"].append(part)
        for what, parts in same.items():
            if len(parts) > 6:  # one fault of the whole document, not of each
                self.find(parts[0].at, f"each of these {len(parts)} criteria {what}: {listed([p.path for p in parts])}")
            for part in parts if len(parts) <= 6 else ():
                self.find(part.at, f"{shown(part.path)} {what}")
        self.open_questions(range(len(doc.lines)))

    def open_questions(self, where):
        """The header's count of open questions against the `- [ ]` lines among <where>, and each need that is not decided."""
        doc = self.doc
        for i, line in enumerate(doc.lines):
            m = re.match(r"^- \*\*Open questions\*\*:\s*(\d+)\s*$", line)
            n = sum(bool(OPEN.match(doc.lines[k])) for k in where if k not in doc.code) + len(doc.needs) if m else 0
            if m:
                return None if int(m.group(1)) == n else self.find(i, f"the header counts {int(m.group(1))} open questions, and the document holds {n}")
        return None

    def ard(self):
        doc = self.doc
        for part in doc.parts:
            if not part.path:
                continue
            for name in ("Binds", "Prevents", "Rule", "Alternatives"):
                old = self.base and self.base.at.get(part.path)
                if named_field(doc, part, name) or name == "Alternatives" and (part.dead or old and not named_field(self.base, old, name)):
                    continue  # a decision older than the field gains it when somebody touches it
                self.find(part.at, f"{shown(part.path)} has no **{name}:**")
        known, behind = components(doc), in_contracts(doc)
        for i, row in contract_rows(doc):
            if not L._CITED.search(row["AD"]):
                self.find(i, f"a contract row names no decision as [AD#N]: its AD cell is {clean(row['AD']) or 'empty'}")
            for name in ("Producer", "Consumers") if known else ():
                for ident in re.split(r",\s*", row.get(name, "?")):
                    if not ident.strip("`— -"):
                        self.find(i, f"a contract row has no {name}")
                    elif ident not in ("?", *known) and ident.strip("`") not in known:
                        self.find(i, f"a contract row names {clean(ident)}, which components: does not list")
            if row.get("Status") not in (None, "new", "changed", "exists"):
                self.find(i, f"a contract row's status is {clean(row['Status']) or 'empty'}, and not new, changed or exists")
        for part in doc.parts:
            for i, line in part.lines.items():
                m = None if part.dead or i in doc.code else re.search(r"\*\*Rule:\*\*\s*`?Read with\s+((?:\[AD#\d+\](?:,| and)?\s*)+)", line)
                for path in (p for c in L._CITED.findall(m.group(1)) for p in L._id_paths(c)) if m else ():
                    if path in behind:
                        self.find(i, f"{shown(part.path)} reads with {shown(path)}, the decision of a contract row: such a one is superseded, never kept beside another")

        for i, line in enumerate(doc.lines):
            name = line.strip()[3:]
            if i not in doc.code and re.match(r"## (?:Grounding findings\b|Edge cases\b)", line):
                self.unsourced(name)

    def unsourced(self, name):
        """The list points of a section that cite no line of code, told in one line."""
        doc, points = self.doc, []  # points: [its line, whether it cites one]
        for i, line in sorted(doc.section(name).items()):
            if i in doc.code or TICKED.match(line) or not line.strip():
                points += [None] if TICKED.match(line) else []
            elif re.match(r"[-*]\s", line):
                points.append([i, bool(cited_lines(line))])
            elif points and points[-1]:
                points[-1][1] = points[-1][1] or line[:1] in " \t" and bool(cited_lines(line))
        points = [p for p in points if p]
        bare = [i for i, cites in points if not cites]
        if bare:
            rest = [str(doc.offset + i + 1) for i in bare[1:]]
            more = f" (the other{'s' * (len(rest) > 1)} on line{'s' * (len(rest) > 1)} {some(rest)})" if rest else ""
            self.find(bare[0], f"{len(bare)} of {len(points)} points of ## {clean(name)} {'cites' if len(bare) == 1 else 'cite'} no line of code{more}")

    def threat_model(self):
        doc, ards = self.doc, self.beside.get("ard", [])
        held = next((c for c in map(components, ards) if c), None)
        if held is None and any(p.path and not p.dead for p in doc.parts):
            self.missed.append("the components the threats name (no ARD beside or above the model lists any)")
        for part in doc.parts:
            if not part.path:
                continue
            got = self.fields_in_order(part, ("Category", "Where", "Threat", "CWE", "Disposition"))
            if part.dead:
                continue
            for i, where in got.get("Where", [])[:1]:
                ids, _, contract = where.partition("; contract ")
                for ident in ids.split(", ") if held and where else ():
                    if ident not in held:
                        self.find(i, f"{shown(part.path)} is stale: {clean(ident)} is not among the components")
                if contract:
                    self.pair(part, i, contract, ards, row=True)
            for i, says in got.get("Disposition", [])[:1]:
                if says.startswith("Mitigated by "):
                    for pair in re.split(r"; the rest (?:deferred to design: |accepted — )", says[len("Mitigated by "):])[0].split(", "):
                        self.pair(part, i, pair, ards)

    def pair(self, part, i, pair, ards, row=False):
        """A decision pair of a live threat: the ARD file is there, holds the decision, live, and, for a contract, in a row."""
        m = re.match(r"^(?:\[\[(%s)\]\] )?(ard(?:-[^ ]*)?\.md) \[(AD#\d+)\]$" % L._KEY, pair)
        if not m:
            self.find(i, f"{shown(part.path)} names a decision in another form than `<ARD file> [AD#N]`")
            return
        key, name, path = m.group(1), m.group(2), L._id_path(m.group(3))
        ard = next((a for a in ards if os.path.basename(a.name) == name and (of_key(a.folder, key) if key else "/" not in a.name)), None)
        if ard is None:
            if not key and not self.tree.why and self.tree.folder:
                self.find(i, f"{shown(part.path)} is stale: there is no {name} beside it")
        elif path not in ard.at or ard.at[path].dead:
            self.find(i, f"{shown(part.path)} is stale: {shown(path)} of {ard.name} is {fate(ard, path) if path in ard.at else 'not there'}")
        elif row and path not in in_contracts(ard):
            self.find(i, f"{shown(part.path)} is stale: no contract row of {ard.name} names {shown(path)}")

    def fields_in_order(self, part, want):
        got = fields(self.doc, part)
        for name in want:
            if len(got.get(name, [])) != 1:
                self.find(part.at, f"{shown(part.path)} has {'no' if name not in got else 'more than one'} **{name}:**")
            elif not got[name][0][1]:
                self.find(got[name][0][0], f"{shown(part.path)} has an empty **{name}:**")
        if [n for _, n in sorted((at[0][0], n) for n, at in got.items() if n in want)] != [n for n in want if n in got]:
            self.find(part.at, f"{shown(part.path)}: its fields are not in the order {', '.join(want)}")
        return got

    def design(self, places=False):
        spec = next((d for d in self.beside.get("specification", []) if "/" not in d.name), None)
        if spec:
            self.covered(spec)
        elif self.tree.folder:
            self.missed.append("whether each criterion is covered (no specification.md beside the design)")
        self.open_questions(self.doc.section("Open questions"))
        self.threat_review(places)

    def covered(self, spec):
        """The live criteria, or the stories where no criterion is named, that a section which lists them leaves out."""
        live = [p.path for p in spec.parts if p.path and not p.dead]
        stories, criteria, cases = ([p for p in live if len(p) == n] for n in (1, 2, 3))
        aside = Named(self.doc, {**self.doc.section("Out of scope"), **self.doc.section("Open questions")}, live)
        for name in ("Requirements coverage", "Test strategy", "Observability & release verification"):
            lines = self.doc.section(name)
            named = Named(self.doc, lines, live)
            if named.all or not named.said or name[0] == "O" and re.search(r"(?m)^- \*\*Classification\*\*:\s*`?SIMPLE\b", self.doc.text):
                continue  # a small change may have one check for all
            at = min(named.said.values())
            level = criteria if any(len(p) > 1 for p in named.said) else stories if name[0] == "R" else []
            left = [p for p in level if not named.holds(p) and not aside.holds(p)]
            if len(left) > max(8, len(level) // 2):
                self.find(at, f"{name} names {len(level) - len(left)} of the {len(level)} live {'criteria' if level is criteria else 'stories'} of {spec.name}")
            elif left:
                self.find(at, f"{name} does not name {listed(left)}")
            if name[0] == "T":
                for path in criteria:
                    mine = [c for c in cases if c[:2] == path]
                    out = [c for c in mine if not named.holds(c)]
                    if out and len(out) < len(mine):
                        self.find(at, f"{name} names other test cases of {shown(path)}, and not {', '.join(shown(c[2:]) for c in out)}")

    def threat_review(self, places=False):
        doc, answered, moot = self.doc, {}, {}  # moot: a model -> [(line, the entry that answers a threat it does not hold live, what became of the threat)]
        plain = lambda text: " ".join(re.sub(r"[`*_\\\"“”]", "", text).split()).lower()
        said = {name: plain("\n".join(doc.section(name).values())) for name in ("Interfaces / contracts", "Test strategy")}
        for part in doc.parts:
            if not part.path:
                continue
            got = self.fields_in_order(part, ("Answers", "Where", "Threat", "CWE", "Disposition", "Test"))
            if part.dead:
                continue
            for i, says in got.get("Answers", [])[:1]:
                m = re.match(r"^\[\[(%s)\]\] \[(TH#\d+)\]$" % L._KEY, says)
                if m:
                    key, path = m.group(1), L._id_path(m.group(2))
                    if (key, path) in answered:
                        self.find(i, f"{shown(part.path)} answers {shown(path)} of [[{key}]], and so does {shown(answered[key, path])}")
                    answered.setdefault((key, path), part.path)
                    model = next((d for d in self.beside.get("threat-model", []) if of_key(d.folder, key)), None)
                    if model and (path not in model.at or model.at[path].dead):
                        moot.setdefault(model.name, []).append((i, shown(part.path), shown(path), fate(model, path) if path in model.at else "which is not there"))
            for i, says in got.get("Where", [])[:1]:
                label = plain(says.partition("; interface ")[2])
                if label and label != "—" and any(x not in said["Interfaces / contracts"] for x in ([label] if label in said["Interfaces / contracts"] else label.split(", "))):
                    self.find(i, f"{shown(part.path)} attacks an interface that Interfaces / contracts does not name: {clean(says.partition('; interface ')[2])}")
            for i, says in got.get("Test", [])[:1]:
                words = plain(re.sub(r"(?<!\s)\s+—\s+[\[(`]*(?:U|AC|TC)\d+.*$", "", says))
                if words != "—" and any(x.strip(" .,") not in said["Test strategy"] for x in re.split(r"…|\.{3}", words)):
                    self.find(i, f"{shown(part.path)}: Test strategy holds no line that opens as its Test says")
        for name, at in moot.items():
            pairs = [f"{entry} → {threat}, {what}" for _, entry, threat, what in (at if places else at[:4])]
            self.find(at[0][0], "%s answers %s of %s, %s" % (at[0][1], at[0][2], name, at[0][3]) if len(at) == 1 else
                      f"{len(at)} threat entries answer threats that {name} does not hold live: {'; '.join(pairs)}{f' and {len(at) - len(pairs)} more' if len(at) > len(pairs) else ''}")

    def run(self, changes=False, places=False):
        self.ids()
        self.markers()
        self.citations()
        self.keys()
        self.cited_at(None if places else 6)
        {"specification": self.specification, "design": lambda: self.design(places), "ard": self.ard, "threat-model": self.threat_model, "prd": lambda: None}[self.doc.kind]()
        if self.base:
            self.against(changes)


def clean(text):
    """Text of a document as a find shows it: one line, nothing in it that cannot be seen."""
    text = "".join(c if c.isprintable() else "?" for c in " ".join(text.split()))
    return text if len(text) <= 120 else text[:119] + "…"


def in_full(text):
    """A message of the scripts' own as a line shows it: whole, since what stands at its end can be the reason, or the command to run."""
    return "".join(c if c.isprintable() else "?" for c in " ".join(text.splitlines()))


def fields(doc, part):
    """{name: [(line, value)]} of an item's `- **Name:** value` list items at a line's start, in their order."""
    out = {}
    for i, line in sorted(part.lines.items()):
        m = None if i in doc.code else re.match(r"^-\s+\*\*([A-Z][A-Za-z ]*):\*\*(.*)$", line)
        if m:
            out.setdefault(m.group(1), []).append((i, m.group(2).strip()))
    return out


def named_field(doc, part, name):
    """Whether an item holds a `**Name:**` with something behind it, on its line or below."""
    said = "\n".join("x" if i in doc.code else line for i, line in sorted(part.lines.items()))
    return bool(re.search(r"\*\*%s(?::\*\*|\*\*:)\s*(?!(?:[-*]\s+)?\*\*[A-Z][\w ]*(?::\*\*|\*\*:))\S" % name, said))


def contract_rows(doc):
    """(line, {column: cell}) of each row of the ARD's contracts table, the one whose head has an AD column."""
    out, head = [], None
    for i, line in sorted(doc.section("Contracts").items()):
        if i in doc.code or not line.lstrip().startswith("|"):
            head = None
            continue
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if head is None:
            head = cells
        elif "AD" in head and not all(re.fullmatch(r":?-+:?", c) for c in cells):
            out.append((i, dict(zip(head, cells))))
    return out


def in_contracts(doc):
    """The id paths of the decisions a contract row names."""
    return {p for _, row in contract_rows(doc) for c in L._CITED.findall(row.get("AD", "")) for p in L._id_paths(c)}


def components(doc):
    """The ids an ARD's components: lists."""
    return {k.partition("/")[2] for k in L._front("ard", doc.text) if k.startswith("§components/")}


class Named:
    """Which live stories, criteria and test cases of a specification a section names, read as widely as its words allow: ids in brackets or
    bare, a criterion behind the story named last, ranges and lists of numbers, and a story or a criterion said to be taken whole.
    said: {id path: its line}; all: a sentence takes every criterion, and names none."""
    _TOKEN = re.compile(r"(?<![\w#])(U|AC|TC)(\d{1,6})((?:\s*(?:[,/&–—-]|and)\s*\d{1,3}(?![\w.%]))*)(?![\w#])")
    _RANGED = re.compile(r"^[\]\s`*/]*(?:[%s]|->|\.{2,3}|…|to|through|thru|until|till)[\[\s`*/]*$" % L._DASH)
    _CELL = re.compile(r"(?<=[.;!?])\s+|\s[—–]\s|(?<!\\)\|")  # a sentence, what stands beside a dash, a table's cell
    _WHOLE = re.compile(r"\b(?:all|every|each|whole|entire|any)\b", re.I)
    _SET = re.compile(r"\b(?:all|every|each)\b[^.|]{0,50}\b(?:criteri|requirement|stor(?:y|ies)\b|test cases?\b|scenario)", re.I)

    def __init__(self, doc, lines, live):
        self.said, self.wide, self.all = {}, set(), False
        known, story, case = {p[0] for p in live}, None, None
        fits = lambda p, q: len(p) == len(q) and all(a is None or a == b for a, b in zip(p, q))
        for i, line in sorted(lines.items()):
            if i in doc.code:
                continue
            heading, every = bool(L.HEADING.match(line)), []
            self.all = self.all or not heading and any(self._SET.search(x) and not self._TOKEN.search(x) for x in SENTENCE.split(line))
            cells = [x for x in self._CELL.split(line) if x.strip(" *_`-|")]
            for at, cell in enumerate(cells):
                found, here = [m for m in self._TOKEN.finditer(cell) if m.group(1) != "U" or "U%d" % int(m.group(2)) in known], []
                for n, m in enumerate(found):
                    kind, numbers = m.group(1), [int(m.group(2))]
                    for sign, more in re.findall(r"([,/&–—-]|and)\s*(\d+)", m.group(3)):
                        numbers += range(numbers[-1], int(more) + 1) if sign in "–—-" else [int(more)]
                    back = found[n - 1] if n else None
                    if back and back.group(1) == "U" != kind and n > 1 and cell[back.end():m.start()].strip("[]` ") == "/" and "U%d" % int(back.group(2)) == story:
                        back, gap = found[n - 2], cell[found[n - 2].end():back.start()]  # [U01]/[AC01]–[U01]/[AC04]
                    else:
                        gap = cell[back.end():m.start()] if back else ""
                    if back and back.group(1) == kind and self._RANGED.match(gap):
                        numbers += range(int(back.group(2)), min(numbers[0], int(back.group(2)) + 300))
                    for k in numbers:
                        if kind == "U":
                            story, case = f"U{k}", None
                        elif kind == "AC":
                            case = f"AC{k}"
                        here.append((story,) if kind == "U" else (story, case) if kind == "AC" else (story, case, f"TC{k}"))
                here = [p for p in dict.fromkeys(here) if any(fits(p, q) for q in live)]
                under = lambda p: any(q != p and q[:len(p)] == p for q in here)
                heads = len(cells) == 1 and not re.search(r"[a-z]{3}", self._TOKEN.sub("", cell)) or at + 1 < len(cells) and re.match(r"[\s\[(`*]*(?:AC|TC)\d", cells[at + 1])
                if not heading and not heads:  # what a cell or a sentence names with nothing under it is taken whole there, whatever another adds
                    self.wide.update(p for p in here if len(p) < 3 and not under(p))
                every += here
            here = list(dict.fromkeys(every))
            if not heading:
                for path in here:
                    self.said.setdefault(path, i)
                if self._WHOLE.search(line):
                    self.wide.update(p for p in here if not any(q != p and q[:len(p)] == p for q in here))

    def holds(self, path):
        """Whether it names the item, an item under it, or one above it whole: said so in words, or named with nothing under it anywhere."""
        fits = lambda p, q: len(p) >= len(q) and all(a is None or a == b for a, b in zip(p, q))
        if any(fits(p, path) for p in self.said):
            return True
        return any(up in self.wide or up in self.said and not any(len(p) > len(up) and fits(p, up) for p in self.said)
                   for up in (path[:n] for n in range(1, len(path))))


# --------------------------------------------------------------------------- citations of code

_EXT = ("adoc astro bash bat c cc cfg cjs clj conf cpp cs css cts dart env erl ex exs ftl go gql gradle graphql groovy h hbs hpp html ini j2 java jl js json "
        "jsp jsx kt kts less lock lua md mdx mjs mts mustache php pl properties proto ps1 py r rb rs scala scss sh sql svelte swift tf toml tpl ts tsx txt vue xml yaml yml").split()
CITED_AT = re.compile(r"(?<![\w./@~+-])((?:[\w.@~+-]+/)*(?:[\w.@~+-]*[\w@~+-]\.(?:%s)|Dockerfile|Makefile|Jenkinsfile)):(\d+)(?:\s*[-–]\s*(\d+))?(?![\w])(?:`?\s*(?:@|at)\s*`?([0-9a-f]{7,40})\b)?" % "|".join(_EXT))
FORGE = re.compile(r"/blob/([0-9a-f]{7,64})/([^)\s#\"]{1,500})#L(\d+)(?:-L?(\d+))?")


class Repo:
    """One repository at one commit."""

    def __init__(self, slug, path, commit):
        self.slug, self.path = slug, path
        self.commit = L._commit(path, commit)
        if self.commit is None:
            raise L.LineageError(f"no commit {commit} in {path}")
        self._names, self._texts = {}, {}

    def at(self, commit):
        return L._commit(self.path, commit)

    def names(self, commit):
        """Every file of the commit."""
        if commit not in self._names:
            rc, out = L._git(self.path, "ls-tree", "-r", "-z", "--name-only", "--full-tree", commit)
            if rc != 0:
                raise L.LineageError(f"git cannot list {commit[:10]} in {self.path}")
            self._names[commit] = [n for n in os.fsdecode(out).split("\0") if n]
        return self._names[commit]

    def files(self, commit, cited):
        """The files of the commit a cited path can mean: that path, less the repository's name, or those that end so."""
        names = self.names(commit)
        for path in dict.fromkeys((cited, cited.partition("/")[2] if cited.startswith(self.slug + "/") else cited)):
            if path in names:
                return [path]
            found = [n for n in names if n.endswith("/" + path)]
            if found:
                return found
        return []

    def text(self, commit, name):
        if (commit, name) not in self._texts:
            rc, out = L._git(self.path, "cat-file", "blob", f"{commit}:{name}")
            if rc != 0:
                raise L.LineageError(f"git cannot read {name} at {commit[:10]} in {self.path}")
            self._texts[commit, name] = out.decode("utf-8", "replace").split("\n")
        return self._texts[commit, name]


def read_at(doc):
    """{slug: commit} of the repositories an ARD says it was grounded on, each at the commit it names."""
    out, inside = {}, False
    for line in doc.front:
        m = L._FIELD.match(line)
        if m:
            inside = m.group(1) == "grounded_repos"
        elif inside:
            m = re.match(r"\s*-\s+[\"']?([\w.-]+) @ ([0-9a-f]{40}|[0-9a-f]{64})\b", line)
            if m:
                out[m.group(1)] = m.group(2)
    return out


WHOLE = re.compile(r"\b(?:every(?:thing|body|one|where)?|each|all|any(?:thing|body|one|where)?|no(?:thing|body|where)?|none|never|always|only|solely)\b", re.I)
PATHS = re.compile(r"[\w./@+-]*[\w@+-]")
LOCKS = re.compile(r"(?:^|/)(?:[^/]*\.lock(?:b|file)?|[^/]*[.-]lock\.(?:json|ya?ml)|go\.sum|npm-shrinkwrap\.json|Package\.resolved)$")


def since_read(check, repo, was):
    """What the document has to be read for again where its repository moved from <was>, the commit it was read at."""
    doc, then = check.doc, repo.at(was)
    if then is None:
        check.missed.append(f"whether {clean(repo.slug)} moved since {clean(was)[:10]} ({repo.path} holds no such commit)")
        return
    if then == repo.commit:
        return
    rc, out = L._git(repo.path, "diff", "--no-renames", "--name-only", "-z", then, repo.commit, "--")
    if rc != 0:
        raise L.LineageError(f"git cannot compare {then[:10]} with {repo.commit[:10]} in {repo.path}")
    changed = [n for n in os.fsdecode(out).split("\0") if n]
    files = {n for c in (then, repo.commit) for n in repo.names(c)}
    ends = {n.rpartition("/")[2] for n in files}
    means = {}  # a path the text names -> the files of either commit it can mean

    def meant(said):
        if said not in means:
            means[said] = set(repo.files(then, said)) | set(repo.files(repo.commit, said)) if said.rpartition("/")[2] in ends else set()
        return means[said]
    named, whole = set(), []
    for part in doc.parts:
        if part.dead or part.note:
            continue
        for i, said in sentences(doc, part):
            here = set().union(*(meant(p) for p in dict.fromkeys(PATHS.findall(said) + [c[0] for c in cited_lines(said)])))
            named |= here
            if here and WHOLE.search(said):
                whole.append(i)
        for line in part.lines.values():  # the page a link leads to: its address ends in the file's own path
            for address in re.findall(r"\]\(<?([^()\s>]+)", line):
                steps = address.partition("#")[0].split("/")
                named |= next(({at} for k in range(len(steps)) for at in ["/".join(steps[k:])] if ("/" in at or not k) and at in files), set())
    cited = [n for n in changed if n in named]
    told = f"{clean(repo.slug)} moved from {then[:7]} to {repo.commit[:7]}: {len(changed)} files changed, {len(cited)} of them cited here"
    check.find(None, told + (": " + clean(some(cited)) if cited else ""))
    locks = [n for n in changed if LOCKS.search(n)]
    if locks:
        check.find(None, f"{clean(repo.slug)}: a dependency's version can be another now: {clean(some(locks))}")
    if whole:
        at = [":%d" % (i + doc.offset + 1) for i in dict.fromkeys(whole)]
        check.find(None, f"{clean(repo.slug)} moved, and a sentence that cites it speaks of all or none of something: {some(at)}")


def some(words, most=30):
    """The first of these words in one line, and how many more there are."""
    return ", ".join(words[:most]) + (f" and {len(words) - most} more" if len(words) > most else "")


def repo_of(given):
    """(the slug, the clone, the commit) of a --repo."""
    slug, _, rest = given.partition("=")
    path, _, commit = rest.rpartition("@")
    if not slug or not path or not commit:
        raise NotRun("--repo takes <slug>=<clone>@<commit>")
    return slug, path, commit


def cited_lines(line):
    """(path, first line, last line, the commit it is cited at or None) of each place in code a line of a document names. A link to a forge's
    page says it whole, its own words left out."""
    out = []

    def link(m):
        at = FORGE.search(m.group(2))
        if at:
            out.append((at.group(2), int(at.group(3)), int(at.group(4) or at.group(3)), at.group(1)))
        return " " if at else m.group(1)

    line = re.sub(r"\[([^\[\]]*)\]\(([^()\s]*)\)", link, line)
    return out + [(m.group(1), int(m.group(2)), int(m.group(3) or m.group(2)), m.group(4)) for m in CITED_AT.finditer(line)]


def code_citations(check, repos, whole=True, given=None):
    """whole: whether every repository asked for was read; a file none of the others holds can stand in the one that was not. given:
    the commits the document was read at, by repository, beside those an ARD names."""
    doc, before, unread, several = check.doc, {**read_at(check.doc), **(given or {})}, set(), []
    for repo in repos:
        if repo.slug in (given or {}):
            since_read(check, repo, given[repo.slug])
    for part in doc.parts:
        for i, line in sorted(part.lines.items()):
            if part.dead or part.note or i in doc.code or TICKED.match(line):
                continue  # a note, and a ticked entry, says what stood there when it was written
            for name, first, last, own in dict.fromkeys(cited_lines(line)):
                if L.kind_of(name):
                    continue  # a document of the specs tree
                try:
                    what = one_citation(name, first, last, own, repos, before, whole)
                    held = behind(name, first, last, own, repos)
                except L.LineageError as exc:
                    unread.add(in_full(str(exc)))
                    continue
                if len(held) == 1 and held[0] and not what and not any(ln.strip() for ln in held[0]):
                    what = f"is {'a blank line' if last == first else 'blank'} at {(own or next(r.commit for r in repos if r.files(r.commit, name)))[:10]}"
                    check.find(i, f"{clean(name)}:{first}{'' if last == first else '-%d' % last} {what}")
                elif what:
                    check.find(i, f"{clean(name)}:{first} {what}")
                elif len(held) > 1:
                    several.append(f"{clean(name)}:{first} at :{doc.offset + i + 1}")
    if several:
        check.missed.append(f"{len(several)} citation{'s' if len(several) > 1 else ''} whose path fits several files ({some(several)}); write each path whole")
    check.missed += [f"some citations ({why})" for why in sorted(unread)]
    old = [r.slug for r in repos if not (r.slug in before and r.at(before[r.slug]))] if doc.kind == "ard" else []
    if old:
        check.missed.append(f"whether a cited line of {clean(', '.join(old))} has moved (grounded_repos names no commit of it that the clone holds)")


def behind(name, first, last, own, repos):
    """[the cited lines] of each file that a citation can mean, those past the end of a file left out: none where it is in no repository given."""
    out = []
    for repo in repos:
        commit = repo.at(own) if own else repo.commit
        for path in repo.files(commit, name) if commit else ():
            lines = repo.text(commit, path)
            out.append(lines[first - 1:min(last, len(lines) - (lines[-1] == ""))])
    return out


def text_cited(doc, repos):
    """What --cited gives: one line for each citation, and the first words that stand there."""
    out = []
    for part in doc.parts:
        for i, line in sorted(part.lines.items()):
            if part.dead or part.note or i in doc.code or TICKED.match(line):
                continue
            for name, first, last, own in dict.fromkeys(cited_lines(line)):
                if L.kind_of(name):
                    continue
                held = behind(name, first, last, own, repos)
                if len(held) > 1:
                    says = f"(its path fits {len(held)} files)"
                elif not held or not held[0]:
                    says = "(not there)"
                else:
                    said = next((" ".join(ln.split()) for ln in held[0] if ln.strip()), "(blank)")
                    says = clean(said[:160] + ("…" if len(said) > 160 else ""))
                out.append((i, f":{doc.offset + i + 1} {clean(name)}:{first}{'' if last == first else '-%d' % last} | {says}"))
    return [said for _, said in sorted(out, key=lambda held: held[0])]


def one_citation(name, first, last, own, repos, before, whole=True):
    """What is wrong with one citation of a file's line, or None."""
    worst = "is in none of the repositories given" if len(repos) > 1 else f"is not in {repos[0].slug} at {repos[0].commit[:10]}"
    if own:
        homes = [(r, r.at(own)) for r in repos]
        homes = [(r, c) for r, c in homes if c]
        if not homes:
            return f"is cited at {own[:10]}, a commit none of the repositories given holds" if whole else None
        worst = f"is not there at {own[:10]}"
    else:
        homes = [(r, r.commit) for r in repos]
    for repo, commit in homes:
        files = repo.files(commit, name)
        if not files:
            continue
        texts = [repo.text(commit, f) for f in files]
        if not any(1 <= first <= last <= len(t) - (t[-1] == "") for t in texts):
            return f"is past the end: the file has {max(len(t) - (t[-1] == '') for t in texts)} lines at {commit[:10]}"
        was = before.get(repo.slug)
        if own or not was or was == commit or len(files) > 1:
            return None
        old = repo.files(was, name) if repo.at(was) else []
        if len(old) != 1:
            return None
        then, now = repo.text(was, old[0]), texts[0]
        if first > len(then) or then[first - 1] == now[first - 1]:
            return None
        said = then[first - 1].strip()
        at = [n for n, ln in enumerate(now, 1) if ln.strip() == said]
        if len(said) < 4 or len(at) > 1:
            return f"holds another line since {was[:10]}"
        return f"has moved to :{at[0]} since {was[:10]}" if at else f"was changed or removed since {was[:10]}"
    return worst if whole else None


# --------------------------------------------------------------------------- where a second review looks first

COUNTS = {w: str(n) for n, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())} | {
    "fifteen": "15", "twenty": "20", "thirty": "30", "forty": "40", "fifty": "50", "sixty": "60", "ninety": "90", "hundred": "100", "once": "1", "twice": "2"}
NAMED = re.compile(r"`([^`\n]{2,80})`|\"([^\"\n]{2,80})\"|\u201c([^\u201d\n]{2,80})\u201d|\u201e([^\u201c\n]{2,80})\u201c|\u00ab([^\u00bb\n]{2,80})\u00bb")
# a term and what it means: in bold, whatever goes on from it; in quotes or backticks only where the text says so, since a key or a file's
# name stands so in many places, and "`acme-7` is paid" explains nothing (one run had over 100 such lines beside 45 real edits)
MEANS = re.compile(r"(?:\*\*([^*\"`\u201c\u201d\n]{2,60}?):?\*\*:?\s*(?:(?:means|is|are|stands for)\b|\u2014|\u2013|:|=)"
                   r"|[\"`\u201c\u201e]([^*\"`\u201c\u201d\n]{2,60}?)[\"`\u201d\u201c]\s*(?:means|stands for)\b)", re.I)
TIMES = {"s": 1, "sec": 1, "second": 1, "min": 60, "minute": 60, "h": 3600, "hr": 3600, "hour": 3600, "day": 86400, "week": 604800}
HEADER = re.compile(r"^- \*\*(?:Feature name|Version|Created|Author|Published|Open questions)\*\*:")  # a specification's own fields explain no term
LOOSE = frozenset("and are as at by for from in is less more no not of on or than that the to with".split())  # behind a number, no thing it counts
WHEN = re.compile(r"^(?:[-*]\s+)?(?:\*{0,2}\[[^\]\n]+\][:*]*\s+)?((?:when|while|during|if|where)\b[^\n]+?)"
                  r"(?:,\s+(?:then\s+)?the\b[^,\n]*?|\s+(?:then\s+)?the\b(?:(?!\bthe\b)[^,\n])*?)\bshall\b", re.I | re.M)


def values(text):
    """{(a number, what it counts): the words of the text}, however they are written: "one minute", "a minute", "1 minutes" and "60 s" are one."""
    words = re.findall(r"\d+(?:[.,:]\d+)*%?|[^\W\d_]+|%", L._CITED.sub(" ", L._ADDRESS.sub("]", text)).lower())
    out = {}
    for n, word in enumerate(words):
        behind = words[n + 1] if n + 1 < len(words) and not words[n + 1][0].isdigit() and words[n + 1] not in LOOSE else ""
        unit, said = behind if len(behind) < 2 else behind.rstrip("s"), f"{word} {behind}".strip()
        many = COUNTS.get(word, word) if word in COUNTS or word[0].isdigit() else ""
        one = many or ("1" if word in ("a", "an", "per", "each", "every") else "")
        if unit in TIMES and re.fullmatch(r"\d+(?:\.\d+)?", one):
            out.setdefault(("%.12g" % (float(one) * TIMES[unit]), "second"), said)
        elif many or one and unit in ("month", "quarter", "year"):
            out.setdefault((one, unit), said)
    return out


def conditions(text):
    """{its words, less the articles: as the text has it} of the situation each criterion opens with, up to what the system does."""
    return {" ".join(w for w in re.findall(r"\w+", m.group(1).lower()) if w not in ("a", "an", "the")): m.group(1).strip() for m in WHEN.finditer(re.sub(r"[^\S\n]+", " ", text))}


def names(text):
    """{a name in quotes or backticks: as the text has it}."""
    return {" ".join(said.lower().split()): said for m in NAMED.finditer(text) for said in [next(g for g in m.groups() if g)]}


def meanings(text):
    """{term: what it is said to mean} of what a text defines: "**Active order** means ...", from there to the next term or the end."""
    found = [(" ".join((m.group(1) or m.group(2)).lower().rstrip(":").split()), m.start()) for m in MEANS.finditer(text)]
    return {term: " ".join(text[at:end].split()) for (term, at), end in zip(found, [at for _, at in found[1:]] + [len(text)])}


def again(doc, base):
    """The lines of --again: what was edited since base, the text the first review read, and what speaks of the same thing elsewhere."""
    text = lambda lines: "\n".join(line.rstrip() for _, line in sorted(lines.items())).strip("\n")
    was = {p.path: "" if p.dead else text(p.lines) for p in base.parts if p.path}  # one that is not live says nothing any more
    now = {p.path: "" if p.dead else text(p.lines) for p in doc.parts if p.path}
    loose = [dict.fromkeys(line.strip() for p in d.parts if not p.path for line in p.lines.values() if line.strip() and not HEADER.match(line)) for d in (base, doc)]
    edited = [path for path in now if now[path] != was.get(path, "")]
    gone = [path for path in was if path not in now]
    had = [(shown(p), was.get(p, "")) for p in edited + gone] + [("a line outside every item", line) for line in loose[0] if line not in loose[1]]
    has = [(shown(p), now[p]) for p in edited] + [("a line outside every item", line) for line in loose[1] if line not in loose[0]]
    cases = {shown(p.path) for d in (base, doc) for p in d.parts if p.path and series(p.path[-1]).rstrip("#") == "TC"}  # they use terms, and explain none
    pool = lambda of: [{key: (at, words) for at, said in texts if of is not meanings or at not in cases for key, words in of(said).items()} for texts in (had, has)]
    (then, today), (old, new), (numbers, kept), (called, still) = map(pool, (conditions, meanings, values, names))
    opens = {**then, **today}
    terms = {t: at for t, (at, _) in {**old, **new}.items() if t not in old or t not in new or old[t][1] != new[t][1]}

    def same(said):
        """What this text has in common with an edited one, or None."""
        plain = " ".join(said.lower().split())
        for key, words in conditions(said).items():
            if key in opens:
                return f"speaks of the same situation as {opens[key][0]}: {clean(words)}"
        for term, at in terms.items():
            if re.search(r"(?<!\w)" + re.escape(term) + r"s?(?!\w)", plain):
                return f"uses \"{clean(term)}\", which {at} explains another way now"
        for name, (at, _) in called.items():
            if name not in still and name in plain:
                return f"holds \"{clean(name)}\", which an edit took out of {at}"
        return next((f"holds \"{words}\", which an edit took out of {numbers[v][0]}" for v, words in values(said).items()
                     if v in numbers and v not in kept and (v[1] or len(v[0]) > 1)), None)
    out = [f"{shown(path)} is gone" for path in gone]
    for p in doc.parts:
        if p.path:
            why = "edited" if p.path in edited else same(now[p.path])
            if why:
                out.append(f"{shown(p.path)} :{doc.offset + min(p.lines) + 1}-{doc.offset + max(p.lines) + 1}: {why}")
        elif not p.dead:
            for i, line in sorted(p.lines.items()):
                why = "edited" if line.strip() in loose[1] and line.strip() not in loose[0] else same(line)
                if why:
                    out.append(f"outside every item :{doc.offset + i + 1}: {why}")
    return out


def replaced(doc, base):
    """The lines of --replaced: what each item that was edited, dropped or ended since base said there."""
    def text(part):
        lines = [in_full(line.expandtabs(4)).rstrip() for _, line in sorted(part.lines.items())]
        while len(lines) > 1 and (not lines[-1] or L.HEADING.match(lines[-1])):  # the heading its cases stand under is none of its text
            lines.pop()
        return lines
    quoted = lambda lines: ["  > " + line if line else "  >" for line in lines]

    def outside(d):
        """{(the heading it stands under, the line)} of each line outside every item, in the document's order."""
        heads, last = {}, ""
        for i, line in enumerate(d.lines):
            last = clean(line) if i not in d.code and L.HEADING.match(line) else last
            heads[i] = last
        return dict.fromkeys((heads[i], line.strip()) for p in d.parts if not p.path for i, line in sorted(p.lines.items())
                             if line.strip() and not HEADER.match(line) and not (i not in d.code and L.HEADING.match(line)))
    held, out = outside(doc), []
    for part in base.parts:
        if part.path and not part.dead:
            now = doc.at.get(part.path)
            if now is None or now.dead or " ".join(" ".join(text(now)).split()) != " ".join(" ".join(text(part)).split()):
                out += [f"- {shown(part.path)}{' (gone)' if now is None else ' (no longer live)' if now.dead else ''}:", *quoted(text(part))]
    for head, line in outside(base):
        if (head, line) not in held:
            out += [f"- a line outside every item{', under ' + head if head else ''}:", *quoted([in_full(line.expandtabs(4)).rstrip()])]
    return out


# --------------------------------------------------------------------------- the command line

def counts(doc):
    live = [p for p in doc.parts if p.path and not p.dead]
    gone = sum(bool(p.path and p.dead) for p in doc.parts)
    n = collections.Counter(series(p.path[-1]).rstrip("#") for p in live)
    names = {"U": "stories", "AC": "criteria", "TC": "test cases", "US": "stories", "SM": "metrics", "SMC": "counter-metrics", "UC": "use cases",
             "FR": "functional requirements", "AD": "decisions", "TH": "threats", "DT": "threat entries"}
    said = ["%d %s" % (n[s], names[s]) for s in DEFINES[doc.kind] if n[s] or len(DEFINES[doc.kind]) < 4]
    questions = sum(bool(OPEN.match(ln)) for i, ln in enumerate(doc.lines) if i not in doc.code) + len(doc.needs)
    return f"counts: {', '.join(said) or 'no item'} live, {gone} not live, {questions} open questions"


def kind_named(path):
    """The kind a document's name says, an archived copy's (`specification_20260102-2.md`) too."""
    name = os.path.basename(path)
    kind = L.kind_of(name) or L.kind_of(re.sub(r"_\d{8}(?:-[\w-]+)?(?=\.md$)", "", name))
    return kind if kind in KINDS else None


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace", newline="") as fh:
            return fh.read()
    except OSError as exc:
        raise NotRun(f"{path} cannot be read: {exc.strerror}")


def lines_of(argv):
    ap = argparse.ArgumentParser(prog="doc-check.py", add_help=False, allow_abbrev=False)
    ap.error = lambda message: (_ for _ in ()).throw(NotRun(message))
    ap.add_argument("document")
    ap.add_argument("--kind", choices=KINDS)
    for flag in ("--folder", "--specs", "--ref", "--base"):
        ap.add_argument(flag)
    ap.add_argument("--repo", action="append", default=[])
    ap.add_argument("--read-at", action="append", default=[])
    ap.add_argument("--changes", action="store_true")
    ap.add_argument("--again", action="store_true")
    ap.add_argument("--replaced", action="store_true")
    ap.add_argument("--cited", action="store_true")
    ap.add_argument("--places", action="store_true")
    ap.add_argument("--counts", action="store_true")
    ap.add_argument("--max", type=int, default=80)
    a = ap.parse_args(argv)
    kind = a.kind or kind_named(a.document)
    if kind is None:
        raise NotRun(f"{os.path.basename(a.document)} names no kind of document: give --kind")
    if bool(a.specs) != bool(a.ref):
        raise NotRun("--specs and --ref go together")
    if a.changes and not a.base:
        raise NotRun("--changes needs --base")
    name = os.path.basename(a.document)
    if a.again and (not a.base or kind not in ("prd", "specification") or a.changes or a.counts or a.places or a.repo or a.read_at):
        raise NotRun("--again takes --base and a PRD or a specification, and no other flag but --kind and --folder")
    if a.replaced and (not a.base or a.again or a.changes or a.counts or a.places or a.repo or a.read_at):
        raise NotRun("--replaced takes --base, and no other flag but --kind and --folder")
    doc = Doc(kind, read(a.document), name)
    if a.replaced:
        return replaced(doc, Doc(kind, read(a.base), name))
    if a.again:
        return again(doc, Doc(kind, read(a.base), name))
    if a.cited:
        if not a.repo or a.base or a.changes or a.counts or a.places or a.read_at:
            raise NotRun("--cited takes --repo, and no other flag but --kind")
        return text_cited(doc, [Repo(*repo_of(given)) for given in a.repo])
    base = Doc(kind, read(a.base), os.path.basename(a.base)) if a.base else None
    folder = a.folder or (os.path.dirname(os.path.abspath(a.document)) if L.kind_of(name) == kind else None)
    tree = Tree(folder, a.specs, a.ref)
    own = name if L.kind_of(name) == kind else {"ard": "ard.md"}.get(kind, kind + ".md")
    check = Check(doc, neighbours(tree, own), tree, base, own)
    if folder is None:
        check.missed.append("what the document builds on (no --folder)")
    if tree.why:
        check.missed.append(f"all it builds on ({in_full(tree.why)})")
    check.run(a.changes, a.places)
    repos = []
    for given in a.repo:
        slug, path, commit = repo_of(given)
        try:
            repos.append(Repo(slug, path, commit))
        except L.LineageError as exc:
            check.missed.append(f"the citations of {clean(slug)} ({in_full(str(exc))})")
    read_at_ = dict(given.rpartition("=")[::2] for given in a.read_at)
    if any(not slug or not commit for slug, commit in read_at_.items()) or set(read_at_) - {given.partition("=")[0] for given in a.repo}:
        raise NotRun("--read-at takes <slug>=<commit>, of a repository --repo names")
    if repos:
        code_citations(check, repos, whole=len(repos) == len(a.repo), given=read_at_)
    finds = sorted(dict.fromkeys(check.finds), key=lambda f: (f[1].endswith(" since the copy before"), f[0] is not None, f[0] or 0))  # what is gone first, the list of --changes last
    out = [f"{clean(name)}{'' if at is None else ':%d' % at}: {what}" for at, what in finds[:max(a.max, 0)]]
    if len(finds) > len(out):
        out.append(f"… and {len(finds) - len(out)} more: --max {len(finds)} prints them all")
    out += [f"not checked: {m}" for m in dict.fromkeys(check.missed)]
    return out + ([counts(doc)] if a.counts else [])


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    try:
        for line in lines_of(argv):
            print(line)
    except (NotRun, L.LineageError) as exc:
        print(f"doc-check: not run ({in_full(str(exc))})", file=sys.stderr)
        return 2
    return 0


# --------------------------------------------------------------------------- selftest

PRD = """---
kind: prd
key: ACME-7
workitem_key: null
---
# Checkout

## Problem

Buyers abandon carts. See [the study](https://example.com/study#US#9).

## User Stories

### [US#1]: Pay by card

As a buyer, I want to pay by card, so that I can finish.

### [US#2]: Pay by invoice

As a business buyer, I want an invoice, so that I can pay later.

## Acceptance Criteria

**For [US#1] — Pay by card**

- [AC#1] A valid card is charged once. **Superseded by:** [AC#3] — a retry charged twice, unlike [AC#9] of the old shop
- [AC#2] A refused card names the reason.
- [AC#3] A valid card is charged once, however often the buyer presses the button; it replaces [AC#1].

**For [US#2] — Pay by invoice**

- [AC#4] An invoice is issued within one minute of the order, as [AC#3] charges a card.
- [AC#5] An invoice can be split. **Withdrawn:** no buyer asked for it

## Scope

- **In scope:** [US#1], [US#2]
- **Out of scope:** splitting, formerly [AC#5]

## Success Metrics

- [SM#1] Nine of ten carts are paid.

## Assumptions & open questions

- [x] May an invoice be split? No: [AC#5] went.
- [ ] Which countries need a tax number? [AC#4]

## Traceability

- [AC#4], [AC#3]: the finance team
- [AC#2] is the support team's
"""

ARD = """---
kind: ard
key: ACME-7
grounded_repos:
  - shop @ {then}
components:
  - id: shop:web
  - id: shop:api
    kind: code
---
# Checkout — ARD

## Context

It serves [US#1] and [AC#3].

## Grounding findings (architecture as-is)

- Orders are written in one place (`src/orders.py:3`, shop/src/orders.py:4-5), read at `src/orders.py:2`@{then}.
- A pull request opened [the port](https://example.com/acme/shop/blob/{then}/src/orders.py#L2).

## Architecture decisions

### [AD#1]: Orders own the total

**Binds:** shop:api
**Prevents:** two totals.
**Rule:** The total is computed in shop:api alone.
**Alternatives:** the browser computes it — lost, as [AD#3] shows.
**Superseded by:** [AD#2] — a discount is computed elsewhere

### [AD#2]: One service computes the total

- **Binds:** shop:api, shop:web
- **Prevents:** two totals.
- **Rule:** shop:api computes the total, a discount included.
- **Alternatives:** none weighed

### [AD#3]: The browser computes the total

**Binds:** shop:web
**Prevents:** a slow page.
**Rule:** The browser shows its own total.
**Withdrawn:** it can be forged

### [AD#4]: A retry is safe

**Binds:** shop:web
**Prevents:** a double charge.
**Rule:** Every retry carries the first request's key, whatever [AD#2] computes.
**Alternatives:** no retry — lost, since [AD#1] had it.

## Cross-repo / component approach

- Paying lands in shop:api ([AD#2]).

## Contracts

| AD | Producer | Consumers | Kind | Status | Artifact |
|---|---|---|---|---|---|
| [AD#2] | shop:api | shop:web | REST | new | — |

## Open questions

- [ ] Whether [AD#4] holds for a refund.
"""

THREATS = """---
kind: threat-model
key: ACME-7
status: reviewed
---
# Checkout — threat model

## Scope

- **Components:** shop:web, shop:api

## Threats

### [TH#1]: A forged total

- **Category:** T
- **Where:** shop:web, shop:api; contract ard.md [AD#2]
- **Threat:** attacker: a buyer; action: sends a lower total; asset: the shop's money
- **CWE:** —
- **Disposition:** Mitigated by ard.md [AD#2], ard.md [AD#4]; the rest deferred to design: which log shows it

### [TH#2]: A stolen session

- **Category:** S
- **Where:** shop:web, shop:gone
- **Threat:** attacker: a thief; action: replays a cookie; asset: an account
- **CWE:** —
- **Disposition:** Mitigated by ard.md [AD#1]
- **Superseded by:** [TH#3] — the cookie moved

### [TH#3]: A stolen token

- **Category:** S
- **Where:** shop:web
- **Threat:** attacker: a thief; action: replays a token; asset: an account
- **CWE:** —
- **Disposition:** Deferred to design: how long a token lives
"""

SPEC = """---
kind: specification
key: ACME-7-01
accepted: []
---
# Specification

- **Feature name**: Paying
- **Version**: 2
- **Published**: yes
- **Open questions**: 1

## Scope

- In scope: [U01], [U02]/[AC02]; what [U03] had was withdrawn. It builds on PRD-level specification [U09/AC01].
- It meets [AC#3] and [AD#2]; [[ACME-7-02]] [U01]/[AC01] shows the receipt.

## User stories

### [U01]: Pay by card

As a buyer, I want to pay by card, so that I can finish.

#### [AC01]: Card accepted — Superseded by [AC03], 2026-01-02

When the buyer submits a valid card, the shop shall record the payment.

##### Test cases

**[TC01]: Valid card — Happy path:**
- *Expected result:* recorded as [AC02] says

#### [AC02]: Card refused

If the card is refused, then the shop shall show "the bank shall call you", unlike [AC03].

##### Test cases

**[TC01]: No funds — Happy path:**
- *Expected result:* the reason

**[TC02]: Expired — Negative / boundary:** — Superseded by [TC03], 2026-01-02
- *Expected result:* the reason

**[TC03]: Expired today — Negative / boundary:**
- *Expected result:* the reason, as [TC01] has it

#### [AC03]: Card accepted once

When the buyer submits a valid card, the shop shall record one payment.

##### Test cases

**[TC01]: Valid card — Happy path:**
- *Expected result:* one payment

**[TC02]: Pressed twice — Negative / boundary:**
- *Expected result:* one payment

### [U02]: Pay by invoice

As a business buyer, I want an invoice, so that I can pay later.

#### [AC01]: Invoice split — Withdrawn 2026-01-02: no buyer asked for it

When the buyer splits an invoice, the shop shall issue two.

#### [AC02]: Invoice issued

When the buyer chooses invoice, the shop shall issue one within a minute.

##### Open questions

- [ ] Whether a tax number is needed, now that [AC01] went.
- [x] Whether to split — closed with [AC01]

##### Test cases

**[TC01]: One order — Happy path:**
- *Expected result:* one invoice

**[TC02]: No address — Negative / boundary:**
- *Expected result:* none

### [U03]: Pay in cash — Withdrawn 2026-01-02: no shop takes it

#### [AC01]: Cash taken

The shop shall take cash. The shop shall count it.

## Refinement notes

- The reviewer asked about [U01]/[AC01].
"""

DESIGN = """---
kind: design
key: ACME-7-01
---
# Paying — design

- **Version**: 1
- **Open questions**: 0

## Requirements coverage

| Item | How | Note |
|---|---|---|
| [U01]/[AC02] | the refusal page | validated |
| [U01/AC03] | the key of [AD#4], as [TH#1] asks | proposed-change |
| [U02] | one job; [U02]/[AC01] was withdrawn | validated |

## Interfaces / contracts

- `POST /orders`: takes a key. It is new in `src/new/keys.py`.

## Test strategy

- **Unit** — a refused card shows its reason: [U01]/[AC02]/[TC01], [TC03]
- One payment per key: U01/AC03, all test cases
- The invoice job: [U02]/[AC02]

## Observability & release verification

- [U01]/[AC02]–[U01]/[AC03]: the payment counter
- [U02]/[AC02]: n/a — no signal shows it

## Open questions

None.

## Threat review

- **Models read:** [[ACME-7]] threat-model.md

### [DT#1]: The total

- **Answers:** [[ACME-7]] [TH#1]
- **Where:** shop:web; contract [[ACME-7]] ard.md [AD#2]; interface POST /orders
- **Threat:** as [[ACME-7]] [TH#1]
- **CWE:** —
- **Disposition:** Mitigated — Rule: the total is never read from the request
- **Test:** One payment per key … — [U01]/[AC03]/[TC02]

### [DT#2]: The cookie

- **Answers:** [[ACME-7]] [TH#2]
- **Where:** shop:web; interface GET /gone
- **Threat:** as [[ACME-7]] [TH#2]
- **CWE:** —
- **Disposition:** Not this design's — answered in [[ACME-7-02]] design.md
- **Test:** —
- **Withdrawn:** the model superseded it
"""

THEN = "import total\nLIMIT = 1\ndef order():\n    return total()\n\n# end\n"
NOW = "import total\nimport key\nLIMIT = 1\ndef order():\n    return total()\n\n# end\n"


def selftest():
    import contextlib
    import io
    import subprocess
    import tempfile
    import time
    bad, ran = [], [0]

    def eq(what, got, want):
        ran[0] += 1
        if got != want:
            bad.append("%s:\n    got  %r\n    want %r" % (what, got, want))

    def put(path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)

    def call(*argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(argv))
        return code, out.getvalue().split("\n")[:-1], err.getvalue()

    def git(root, *args):
        done = subprocess.run(["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", "-c", "maintenance.auto=false", *args],
                              check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        return done.stdout.decode().strip()

    with tempfile.TemporaryDirectory() as tmp:
        shop, specs = os.path.join(tmp, "the shop"), os.path.join(tmp, "specs")
        put(os.path.join(shop, "src/orders.py"), THEN)
        git(shop, "init", "-q", "-b", "main")
        git(shop, "add", "-A"), git(shop, "commit", "-q", "-m", "a")
        then = git(shop, "rev-parse", "HEAD")
        put(os.path.join(shop, "src/orders.py"), NOW)
        git(shop, "commit", "-q", "-a", "-m", "b")
        now = git(shop, "rev-parse", "HEAD")
        prd = os.path.join(specs, "specifications/PRD-ACME-7-shop")
        epic, other = os.path.join(prd, "EPIC-ACME-7-01-paying"), os.path.join(prd, "EPIC-ACME-7-02-receipts")
        tree = {os.path.join(prd, "prd.md"): PRD, os.path.join(prd, "ard.md"): ARD.replace("{then}", then), os.path.join(prd, "threat-model.md"): THREATS,
                os.path.join(epic, "specification.md"): SPEC, os.path.join(epic, "design.md"): DESIGN,
                os.path.join(other, "specification.md"): SPEC.replace("ACME-7-01", "ACME-7-02").replace("[[ACME-7-02]]", "[[ACME-7-01]]").replace("[U01]/[AC01] shows", "[U01]/[AC03] shows")}
        tree[os.path.join(epic, "specification.md")] = SPEC.replace("[[ACME-7-02]] [U01]/[AC01]", "[[ACME-7-02]] [U01]/[AC03]")
        for path, text in tree.items():
            put(path, text)
        spec, design, ard, threats, product = (os.path.join(epic, "specification.md"), os.path.join(epic, "design.md"), os.path.join(prd, "ard.md"),
                                               os.path.join(prd, "threat-model.md"), os.path.join(prd, "prd.md"))
        repo = ["--repo", "shop=%s@%s" % (shop, then)]

        # documents with nothing wrong in them, worded in the ways documents are, give no line at all
        for path in tree:
            eq("nothing wrong in " + os.path.basename(path), call(path), (0, [], ""))
            eq("nor against itself, " + os.path.basename(path), call(path, "--base", path, "--changes"), (0, [], ""))
            crlf = os.path.join(tmp, "crlf", os.path.basename(path))
            put(crlf, "\ufeff" + tree[path].replace("\n", "\r\n"))
            eq("nor with other line endings, " + os.path.basename(path), call(crlf, "--folder", os.path.dirname(path), "--base", path), (0, [], ""))
        eq("nor in its citations", call(ard, *repo), (0, [], ""))
        eq("nor in a design's", call(design, *repo), (0, [], ""))

        def line(text, words):
            return next(n for n, ln in enumerate(text.split("\n"), 1) if words in ln)

        def wrong(what, path, changes, *want, argv=(), whole=False):
            """Each of <want> is (the words of the line it stands on or None, the find) of the document with <changes> made in it."""
            text = tree[path]
            for old, new in changes:
                if text.count(old) != 1:
                    bad.append("%s: the fixture holds %r %d times" % (what, old, text.count(old)))
                text = text.replace(old, new)
            put(path, text)
            name = os.path.basename(path)
            got = call(path, *argv)
            put(path, tree[path])
            eq(what, got, (0, ["%s%s: %s" % (name, "" if at is None else ":%d" % (at if isinstance(at, int) else line(text, at)), said) for at, said in want], ""))

        base = os.path.join(tmp, "base")
        for path in tree:
            put(os.path.join(base, os.path.basename(path)), tree[path]) if path != os.path.join(other, "specification.md") else None
        against = lambda path: ("--base", os.path.join(base, os.path.basename(path)))

        # ids
        wrong("an id twice", ard, [("### [AD#3]", "### [AD#2]")], ("### [AD#2]: The browser", "[AD#2] is given twice, first on line %d" % line(tree[ard], "### [AD#2]")),
              ("### [AD#4]", "[AD#3] is missing before [AD#4]"))
        wrong("numbers skipped, in one story alone", spec, [("#### [AC03]", "#### [AC06]"), ("Superseded by [AC03]", "Superseded by [AC06]"), ("unlike [AC03]", "unlike [AC06]")],
              ("#### [AC06]", "[AC03] to [AC05] are missing before [U01]/[AC06]"))

        # citations
        wrong("a live item cites one that was replaced", product, [("as [AC#3] charges", "as [AC#1] charges")], ("as [AC#1]", "[AC#4] names [AC#1], which [AC#3] replaced"))
        wrong("one that was withdrawn, of the document above", spec, [("It meets [AC#3]", "It meets [AC#5]")], ("[AC#5]", "names [AC#5] of PRD-ACME-7-shop/prd.md, which was withdrawn"))
        wrong("one that is not there", spec, [("as [TC01] has it", "as [TC07] has it"), ("[AD#2];", "[AD#12];")],
              ("[AD#12]", "cites [AD#12], which is not in PRD-ACME-7-shop/ard.md"), ("[TC07]", "[U01]/[AC02]/[TC03] cites [U01]/[AC02]/[TC07], which is not there"))
        for said in ("The previous order is shown, as [AD#2] rules.", "The offer of 2026-12-24 ends as [AD#2] says.", "A withdrawn order is no order ([AD#2]).", "The code stays valid until the order is collected ([AD#2]).",
                     "By [AD#2] the code is valid until the order is collected.", "Valid by [AD#2] until the order is collected.", "By [AD#2] no longer than an hour is waited.", "Under [AD#2] replaced cards are refused.",
                     "Any other order is not ([AD#2]).", "The card is replaced ([AD#2]).", "It keeps [AD#1], [AD#2].",
                     "How long a code lives is set by [AD#2].", "If the provider refuses, the retry rule of [AD#2] applies.", "An order cancelled earlier [AD#2] is not counted.",
                     "The row is written and the lock dropped, as [AD#2] requires.", "[AD#2] was written for this case and still holds.", "The buyer gets one message, not two [AD#2].",
                     "Rows older than a year are dropped [AD#2].", "What [AD#2] says of retries holds for texts too.", "Keep the limit of [AD#2]; do not raise it.", "A lost card is replaced [AD#2], a stolen one refused.",
                     "Any other card is not [AD#2].", "Orders paid previously [AD#2] keep their price.", "[AD#2] became the rule for texts too.", "[AD#2] were the only rule for refunds, and it is still that.",
                     "Items merged into one parcel are shown once [AD#2].", "A code that was used is refused [AD#2].", "[AD#2] had to cover two shops, so it names both.", "The basket is emptied before [AD#2] applies.",
                     "An old code is refused under [AD#2].", "It is asked for once, not on every page, [AD#2].", "The price stays as it was [AD#2].", "A card is kept for a year and no longer [AD#2]."):
            eq("cited as what holds: " + said, [history(said, *at) for path, _, _, at in cited(said) if path == ("AD#2",)], [False])
        for said in ("The old [AD#2] sent it twice.", "Unlike [AD#1] and [AD#2], it asks.", "(was: [AD#2])", "~~[AD#2]~~ [AD#6]", "[AD#2] \u2192 [AD#6]", "[AD#2] was withdrawn.", "`[AD#2]` (withdrawn) sent it twice.",
                     "[AD#2] is superseded by [AD#6].", "Until March 2026 [AD#2] held.", "- 2026-01-02: [AD#2] gave way", "It replaces the decision [AD#2].",
                     "Follows [AD#6], not [AD#2].", "The withdrawn [AD#2] asked for a lock.", "Earlier [AD#2] ruled this.", "[AD#2] became [AD#6].", "This (previously [AD#2]) is one row."):
            eq("named as what was: " + said, [history(said, *at) for path, _, _, at in cited(said) if path == ("AD#2",)], [True])
        wrong("what replaced an item tells of it", spec, [("the shop shall record one payment.", "the shop shall record one payment, which [AC01] left open.")])
        wrong("one id in many places, and a key", spec, [("## Refinement notes", "## Data\n\n" + "- [AC#5]\n" * 9 + "- [[ACME-7-09]], [[ACME-7-09]]\n- [[ACME-7-09]]\n\n## Refinement notes")],
              ("- [AC#5]", "names [AC#5] of PRD-ACME-7-shop/prd.md, which was withdrawn (and %s and 2 more)" % ", ".join(":%d" % (line(SPEC, "## Refinement") + 2 + n) for n in range(1, 7))),
              ("- [[ACME-7-09]],", "[[ACME-7-09]] has no folder in PRD-ACME-7-shop (and :%d)" % (line(SPEC, "## Refinement") + 12)))
        wrong("each of its places", spec, [("## Refinement notes", "## Data\n\n" + "- [AC#5]\n" * 9 + "\n## Refinement notes")],
              ("- [AC#5]", "names [AC#5] of PRD-ACME-7-shop/prd.md, which was withdrawn (and %s and :%d)" % (", ".join(":%d" % (line(SPEC, "## Refinement") + 2 + n) for n in range(1, 8)), line(SPEC, "## Refinement") + 10)), argv=("--places",))
        wrong("one withdrawn with the story above it", spec, [("[U01], [U02]/[AC02];", "[U01], [U03]/[AC01];")], ("[U03]/[AC01];", "names [U03]/[AC01], which was withdrawn with [U03]"))
        wrong("a design's, of its specification", design, [("[U02]/[AC02]: n/a", "[U02]/[AC02], [U01]/[AC01]: n/a")], ("[U02]/[AC02], ", "names [U01]/[AC01] of specification.md, which [U01]/[AC03] replaced"))
        wrong("a sibling's", spec, [("[[ACME-7-02]] [U01]/[AC03]", "[[ACME-7-02]] [U01]/[AC01]")],
              ("[[ACME-7-02]]", "names [U01]/[AC01] of EPIC-ACME-7-02-receipts/specification.md, which [U01]/[AC03] replaced"))
        wrong("an Epic that has no folder", design, [("answered in [[ACME-7-02]]", "answered in [[ACME-7-03]]"), ("- **Withdrawn:** the model superseded it\n", "")],
              ("- **Answers:** [[ACME-7]] [TH#2]", "[DT#2] answers [TH#2] of PRD-ACME-7-shop/threat-model.md, superseded by [TH#3]"),
              ("interface GET", "[DT#2] attacks an interface that Interfaces / contracts does not name: GET /gone"), ("[[ACME-7-03]]", "[[ACME-7-03]] has no folder in PRD-ACME-7-shop"))
        dt = lambda n, th: "### [DT#%d]: E\n\n- **Answers:** [[ACME-7]] [TH#%d]\n- **Where:** shop:web; interface —\n- **Threat:** as [[ACME-7]] [TH#%d]\n- **CWE:** —\n- **Disposition:** Returned to the architect — none\n- **Test:** —\n\n" % (n, th, th)
        for flag, pairs in (((), "[DT#3] → [TH#2], superseded by [TH#3]; [DT#4] → [TH#9], which is not there; [DT#5] → [TH#10], which is not there; [DT#6] → [TH#11], which is not there and 1 more"),
                            (("--places",), "[DT#3] → [TH#2], superseded by [TH#3]; [DT#4] → [TH#9], which is not there; [DT#5] → [TH#10], which is not there; [DT#6] → [TH#11], which is not there; [DT#7] → [TH#12], which is not there")):
            wrong("many entries whose threats went", design, [("- **Withdrawn:** the model superseded it\n", "- **Withdrawn:** the model superseded it\n\n" + "".join(dt(n, th) for n, th in ((3, 2), (4, 9), (5, 10), (6, 11), (7, 12))))],
                  (line(DESIGN, "- **Withdrawn:**") + 4, "5 threat entries answer threats that PRD-ACME-7-shop/threat-model.md does not hold live: " + pairs), argv=flag)
        wrong("a story and its criterion with a space between", spec, [("[U01], [U02]/[AC02];", "[U01], [U02] [AC01], [AC02];"), ("as [TC01] has it", "as [TC01] has it and [U02] [AC02] or, further on, [AC03] and [AC04]")],
              ("[U02] [AC01]", "names [U02]/[AC01], which was withdrawn"), ("[U02] [AC02] or", "[U01]/[AC02]/[TC03] cites [U01]/[AC04], which is not there"))
        wrong("the label over the criteria of a story that went", product, [("### [US#2]: Pay by invoice\n", "### [US#2]: Pay by invoice\n\n**Withdrawn:** no buyer\n"), ("**For [US#2] — Pay by invoice**", "**[US#2] Pay by invoice**"), ("[US#1], [US#2]\n", "[US#1]\n")])
        wrong("criteria in another form", product, [("- [AC#2] A refused", "- **[AC#2]** A refused"), ("- [AC#4] An", "- **[AC#4]** An"), ("- [AC#5] An", "2. [AC#5] An")])
        put(os.path.join(prd, "ard-web.md"), "### [AD#1]: Pages\n\n### [AD#2]: Colours\n\n**Withdrawn:** none\n")
        wrong("two ARD files, and which one is meant", spec, [("It meets [AC#3] and [AD#2];", "It meets [AD#1] and `ard-web.md` [AD#2];")], ("ard-web.md", "names [AD#2] of PRD-ACME-7-shop/ard-web.md, which was withdrawn"))
        os.remove(os.path.join(prd, "ard-web.md"))
        above = os.path.join(prd, "specification.md")
        put(above, "## User stories\n\n### [U09]: S\n\n#### [AC01]: C — Withdrawn 2026-01-02: none\n\n### [U04]: T\n\n#### [AC01]: C\n")
        wrong("the PRD-level specification's own", spec, [("It meets [AC#3]", "The PRD's [U04/AC01] and [U04] are met, and [AC#3]")],
              ("[U09/AC01]", "names [U09]/[AC01] of PRD-ACME-7-shop/specification.md, which was withdrawn"),
              ("[U04/AC01]", "[U04]/[AC01], [U04] are not this document's own, and PRD-ACME-7-shop/specification.md holds them: `PRD-level specification` before an id says so"))
        os.remove(above)
        wrong("a marker that names one not live", product, [("**Withdrawn:** no buyer", "**Superseded by:** [AC#1] — no buyer")], ("- [AC#5]", "[AC#5] is superseded by [AC#1], which is not live: superseded by [AC#3]"))
        wrong("a marker that names nothing there", ard, [("**Superseded by:** [AD#2]", "**Superseded by:** [AD#7]")], ("### [AD#1]", "[AD#1] is superseded by [AD#7], which is not there"))
        wrong("a marker in another form", spec, [("Superseded by [TC03], 2026-01-02", "Superseded by [TC03]")], ("**[TC02]: Expired —", "[U01]/[AC02]/[TC02]: its marker is not in the form ` — Superseded by [<id>], <date>`"))

        wrong("a marker that no reader takes for one", spec, [(" — Superseded by [TC03], 2026-01-02", " (superseded by [TC03], 2026-01-02)"), (" — Withdrawn 2026-01-02: no buyer asked for it", " - Withdrawn 2026-01-02: no buyer asked for it")],
              ("**[TC02]: Expired —", "[U01]/[AC02]/[TC02] says that it ended in a form that no reader takes for a marker, and counts as live"), ("#### [AC01]: Invoice", "[U02]/[AC01] says that it ended in a form that no reader takes for a marker, and counts as live"),
              ("#### [AC01]: Invoice", "[U02]/[AC01] has no test case"))
        wrong("nor in an ARD", ard, [("**Withdrawn:** it can be forged", "**Withdrawn**: it can be forged\n**Alternatives:** none")], ("**Withdrawn**:", "[AD#3] says that it ended in a form that no reader takes for a marker, and counts as live"))

        log = "## Change history\n\n- [AC#1] raised\n- [US#1] raised, then split\n\n## Goal\n\nPaid carts.\n\n## User Stories"
        wrong("ids that open lines elsewhere", product, [("## User Stories", log), ("## Scope\n", "## Demo\n\n### [AC#2]: Show it\n\n## Scope\n\n- [US#1], [US#2]\n")])
        wrong("a story's heading over its criteria", product, [("**For [US#2] — Pay by invoice**", "### [US#2]: Pay by invoice")],
              (line(tree[product], "**For [US#2]"), "[US#2] is given twice, first on line %d" % line(tree[product], "### [US#2]")))

        # against the copy before
        wrong("an item gone, and a key", spec, [("accepted: []\n", ""), ("**[TC02]: No address — Negative / boundary:**\n- *Expected result:* none\n", "")],
              (None, "[U02]/[AC02]/[TC02] is gone: the copy before held it"), (None, "the frontmatter key accepted: is gone: the copy before held it"),
              ("#### [AC02]: Invoice", "[U02]/[AC02] has no Negative / boundary test case"), argv=against(spec))
        story = PRD[PRD.index("### [US#2]"):PRD.index("## Acceptance")]
        wrong("a story gone, told once, and what is left of it", product, [(story, ""), ("within one minute", "within one hour"), ("- [ ] Which countries need a tax number? [AC#4]\n", "")],
              (None, "[US#2] is gone: the copy before held it"), (None, "a note is gone that the copy before held: Which countries need a tax number? [AC#4]"), ("**For [US#2]", "cites [US#2], which is not there (and :%d)" % (line(PRD, "[US#1], [US#2]") - story.count("\n"))),
              ("- [AC#4] An", "[AC#4] changed since the copy before"), argv=(*against(product), "--changes"))
        wrong("a note settled, and one of a review lost", spec, [("- [ ] Whether a tax number is needed, now that [AC01] went.", "- [x] Whether a tax **number** is needed, now that [AC01] went. — adopted in Version 3"), ("- **Open questions**: 1", "- **Open questions**: 0"),
              ("- The reviewer asked about [U01]/[AC01].\n", "")], (None, "a note is gone that the copy before held: The reviewer asked about [U01]/[AC01]."), argv=against(spec))
        wrong("the text of one replaced", ard, [("computed in shop:api alone", "computed in shop:api")], ("### [AD#1]", "[AD#1] is not live (superseded by [AD#2]), and its text is not what the copy before held"), argv=against(ard))
        wrong("one replaced now, its text kept", ard, [("**Alternatives:** no retry", "**Withdrawn:** no retry is made\n**Alternatives:** no retry"), ("([AD#2]).", "([AD#2]), [AD#4].")],
              ("([AD#2]), [AD#4]", "names [AD#4], which was withdrawn (and :%d)" % (line(tree[ard], "- [ ] Whether") + 1)), argv=against(ard))
        wrong("one alive again", product, [(" **Withdrawn:** no buyer asked for it", "")], ("- [AC#5]", "[AC#5] is live again: in the copy before it was withdrawn"), argv=against(product))
        wrong("a threat moved in place", threats, [("- **Where:** shop:web\n", "- **Where:** shop:api\n")], ("- **Where:** shop:api\n"[:-1], "[TH#3] has another Where than in the copy before: that makes it a new entry"), argv=against(threats))
        wrong("what changed", spec, [("within a minute", "within an hour"), ("- In scope: [U01]", "- In: [U01]")],
              (None, "§Scope changed since the copy before"), ("#### [AC02]: Invoice", "[U02]/[AC02] changed since the copy before"), argv=(*against(spec), "--changes"))
        wrong("what ended since", ard, [("**Alternatives:** no retry", "**Withdrawn:** no retry is made\n**Alternatives:** no retry")], ("- [ ] Whether", "names [AD#4], which was withdrawn"), ("### [AD#4]", "[AD#4] is no longer live since the copy before"), argv=(*against(ard), "--changes"))

        # what an ARD says of today, with nothing it rests on
        wrong("points that cite nothing", ard, [("- A pull request opened", "- Nobody writes an order twice.\n  A second write is refused.\n- [x] Every order has a total.\n- Tried on 2026-01-02: a second\n  write fails, see src/orders.py:3.\n- The shop is slow.\n- A pull request opened"), ("## Open questions", "## Edge cases & risks\n\n- An order can come twice.\n\n## Open questions")],
              ("- Nobody writes", "2 of 5 points of ## Grounding findings (architecture as-is) cite no line of code (the other on line %d)" % (line(tree[ard], "- A pull request opened") + 5)),
              ("- An order can come twice", "1 of 1 points of ## Edge cases & risks cites no line of code"))

        # a specification's own
        wrong("a criterion with no negative case, one with two statements", spec, [("Pressed twice — Negative / boundary", "Pressed twice — State / lifecycle"), ("issue one within a minute", "issue one and shall mail it")],
              ("#### [AC03]", "[U01]/[AC03] has no Negative / boundary test case"), ("#### [AC02]: Invoice", "[U02]/[AC02] says `shall` more than once, and is to be one statement"))
        two = [("#### [AC03]: Card accepted once\n\nWhen the buyer submits a valid card, the shop shall record one payment.", "#### [AC03]: Card accepted once\n\nThe shop shall record one payment. The shop shall say so.")]
        wrong("two statements", spec, two, ("#### [AC03]", "[U01]/[AC03] says `shall` more than once, and is to be one statement"), argv=against(spec))
        put(os.path.join(base, "specification.md"), SPEC.replace(*two[0]))
        wrong("which stood so before", spec, two, argv=against(spec))
        put(os.path.join(base, "specification.md"), tree[spec])
        wrong("a wrong count", spec, [("- **Open questions**: 1", "- **Open questions**: 0")], ("- **Open questions**", "the header counts 0 open questions, and the document holds 1"))

        # what two Epics say to each other in fixed lines: of all of it, an open need alone counts, as an open question
        build, words = L._fixed_lines().build, 'Drop "old", as [AC#1] and [U07]/[AC09] of the shop say, at src/gone.py:4 '
        names = [("[U01/AC02]", None), ("[U09/AC09]", None)]
        fixed = {"asked": dict(key="ACME-7-02", document="design.md", box="x", mark=("refused", "ACME-7-02", "design.md", "`[AD#1] had it`")), "need": dict(box="x"), "new-epic": {}, "accepted": dict(key="ACME-7-02", requirements=names),
                 "changed": dict(key="ACME-7-02", change="It shall go, and [AD#3] shall stay", requirements=names), "refused": dict(key="ACME-7-02", reason="[AC#5] reads it"), "enough": dict(key="ACME-7-02", change="later"),
                 "not-enough": dict(key="ACME-7-02", change="never"), "settled": dict(key="ACME-7-02", how="[US#1] does it")}
        eq("each of the nine", list(fixed), list(L._fixed_lines().KINDS))
        lines = "\n".join(build(kind, words=words, **parts) for kind, parts in fixed.items())
        need, its = build("need", words=words), next(ln for ln in tree[spec].split("\n") if ln.startswith("- It meets [AC#3]"))
        said = [(its + "\n", "%s\n\n%s\n" % (its, lines))]
        wrong("every fixed line but the open need", spec, said)
        wrong("nor against the copy before", spec, said, argv=(*against(spec), "--changes"))
        wrong("nor in what they cite", spec, said, argv=repo)
        risky = "## Risks & mitigations\n\n%s\n\n## Test strategy"
        wrong("nor in a design", design, [("## Test strategy", risky % lines)], argv=against(design))
        for at, note in (("a line of the scope", its), ("a criterion's text", "When the buyer chooses invoice, the shop shall issue one within a minute.")):
            wrong("an open need the header does not count, below " + at, spec, [(note + "\n", "%s\n\n%s\n" % (note, need))], ("- **Open questions**", "the header counts 1 open questions, and the document holds 2"))
        wrong("and one it does", spec, [(its + "\n", "%s\n\n%s\n" % (its, need)), ("- **Open questions**: 1", "- **Open questions**: 2")])
        wrong("an open need that lacks a part is open all the same", spec, [(its + "\n", "%s\n\n- [ ] Need not decided\n" % its)], ("- **Open questions**", "the header counts 1 open questions, and the document holds 2"))
        wrong("an open need of a design, in whichever section", design, [("## Test strategy", risky % need)], ("- **Open questions**", "the header counts 0 open questions, and the document holds 1"))
        wrong("and an open request, which is none", design, [("## Test strategy", risky % "- [ ] Asked of [[ACME-7-02]]: Drop it, in its design.md.")])
        put(os.path.join(base, "specification.md"), tree[spec].replace(its + "\n", "%s\n\n%s\n%s\n" % (its, lines, need)))
        wrong("fixed lines gone since the copy before", spec, [], argv=(*against(spec), "--changes"))
        for argv in ("--again", "--replaced"):
            eq("nor in the list of " + argv, call(spec, *against(spec), argv), (0, [], ""))
        put(os.path.join(base, "specification.md"), tree[spec])
        put(os.path.join(tmp, "counted", "specification.md"), "\ufeff" + tree[spec].replace(its + "\n", "%s\n\n%s\n%s\n" % (its, lines, need)).replace("\n", "\r\n"))
        eq("the open questions, an open need among them", call(os.path.join(tmp, "counted", "specification.md"), "--counts", "--folder", epic)[1][-1], "counts: 2 stories, 3 criteria, 6 test cases live, 6 not live, 2 open questions")

        # a design's own
        wrong("a criterion without its row, its test and its check", design, [("| [U01]/[AC02] | the refusal page | validated |\n", ""), ("- The invoice job: [U02]/[AC02]\n", ""), ("[TC01], [TC03]", "[TC01]"), ("[U01]/[AC02]–[U01]/[AC03]", "[U01]/[AC03]")],
              ("| [U01/AC03]", "Requirements coverage does not name [U01]/[AC02]"), ("- **Unit**", "Test strategy does not name [U02]/[AC02]"),
              ("- **Unit**", "Test strategy names other test cases of [U01]/[AC02], and not [TC03]"), ("the payment counter", "Observability & release verification does not name [U01]/[AC02]"))
        wrong("a story taken whole, and a note on one criterion of it", design, [("| [U01]/[AC02] | the refusal page | validated |\n| [U01/AC03] | the key of [AD#4], as [TH#1] asks | proposed-change |\n",
              "| [U01] | the refusal page, the key of [AD#4], as [TH#1] asks | questioned: [U01/AC03] says nothing of a refund |\n"), ("U01/AC03, all test cases", "U01/AC03; a refund is not part of [U01/AC03/TC02]")])
        wrong("one check for all of a small change", design, [("- **Version**: 1", "- **Classification**: SIMPLE\n- **Version**: 1"), ("[U01]/[AC02]–[U01]/[AC03]", "[U01]/[AC03]")])
        wrong("all of them taken in words", design, [("- The invoice job: [U02]/[AC02]\n", "- Every other criterion has a unit test.\n")])
        wrong("a threat entry whose test and interface are not there", design, [("One payment per key …", "Two payments per key"), ("interface POST /orders", "interface POST /order-lines"), ("- **CWE:** —\n- **Disposition:** Mitigated", "- **Disposition:** Mitigated")],
              ("### [DT#1]", "[DT#1] has no **CWE:**"), ("- **Where:** shop:web; contract", "[DT#1] attacks an interface that Interfaces / contracts does not name: POST /order-lines"),
              ("- **Test:** Two", "[DT#1]: Test strategy holds no line that opens as its Test says"))

        # an ARD's own
        wrong("a contract row of a decision that went, and one read beside it", ard, [("| [AD#2] | shop:api", "| [AD#1] | shop:api"), ("**Rule:** Every retry", "**Rule:** Read with [AD#1]: every retry"), ("**Alternatives:** no retry — lost, since [AD#1] had it.\n", "")],
              ("### [AD#4]", "[AD#4] has no **Alternatives:**"), ("Read with [AD#1]", "names [AD#1], which [AD#2] replaced (and :%d)" % (line(tree[ard], "| [AD#2] | shop:api") - 1)),
              ("Read with [AD#1]", "[AD#4] reads with [AD#1], the decision of a contract row: such a one is superseded, never kept beside another"))

        wrong("a Rule on the lines below it, and one that is not there", ard, [("**Rule:** The browser shows its own total.", "**Rule:**"), ("- **Rule:** shop:api computes", "- **Rule:**\n  - shop:api computes")], ("### [AD#3]", "[AD#3] has no **Rule:**"))
        wrong("a contract between components that are not there", ard, [("| shop:api | shop:web | REST | new |", "| shop:api | shop:web, shop:app | REST | planned |")],
              ("shop:app |", "a contract row names shop:app, which components: does not list"), ("shop:app |", "a contract row's status is planned, and not new, changed or exists"))

        wrong("contract cells with nothing in them", ard, [("| [AD#2] | shop:api | shop:web |", "| AD2 | | — |")], ("| AD2", "a contract row names no decision as [AD#N]: its AD cell is AD2"), ("| AD2", "a contract row has no Producer"), ("| AD2", "a contract row has no Consumers"))
        wrong("a field with nothing in it", threats, [("a thief; action: replays a token; asset: an account\n- **CWE:** —", "a thief; action: replays a token; asset: an account\n- **CWE:**")], (line(THREATS, "asset: an account") + 10, "[TH#3] has an empty **CWE:**"))

        # a threat model's own: the three tests, of live threats alone
        wrong("a stale threat", threats, [("shop:web, shop:api; contract ard.md [AD#2]", "shop:web, shop:app; contract ard.md [AD#4]"), ("Mitigated by ard.md [AD#2], ard.md [AD#4];", "Mitigated by ard.md [AD#1], ard-pay.md [AD#4], [AD#2];")],
              ("shop:app;", "[TH#1] is stale: shop:app is not among the components"), ("shop:app;", "[TH#1] is stale: no contract row of ard.md names [AD#4]"),
              ("ard-pay.md", "[TH#1] is stale: [AD#1] of ard.md is superseded by [AD#2]"), ("ard-pay.md", "[TH#1] is stale: there is no ard-pay.md beside it"),
              ("ard-pay.md", "[TH#1] names a decision in another form than `<ARD file> [AD#N]`"))
        wrong("a field out of its place", threats, [("- **Category:** T\n", ""), ("which log shows it\n", "which log shows it\n- **Category:** T\n")],
              ("### [TH#1]", "[TH#1]: its fields are not in the order Category, Where, Threat, CWE, Disposition"))

        # code: a line that moved, one that changed, a file and a line that are not there, a commit that is not
        fresh = ["--repo", "shop=%s@%s" % (shop, now)]
        wrong("citations that no longer hold", ard, [("`src/orders.py:3`, shop/src/orders.py:4-5)", "`src/orders.py:3`, shop/src/orders.py:4-5, orders.py:90, `src/order.py:1`, src/orders.py:1 at abcdef1)")],
              *[("`src/orders.py:3`", s) for s in ("src/orders.py:3 has moved to :4 since " + then[:10], "shop/src/orders.py:4 has moved to :5 since " + then[:10], "orders.py:90 is past the end: the file has 7 lines at " + now[:10],
                                                    "src/order.py:1 is not in shop at " + now[:10], "src/orders.py:1 is cited at abcdef1, a commit none of the repositories given holds")], argv=fresh)
        wrong("in a note, or a ticked entry, a line stands as it was", ard, [("- [ ] Whether [AD#4] holds for a refund.\n", "- [ ] Whether [AD#4] holds for a refund.\n- [x] Read at src/gone.py:4 — closed\n\n## Engineering review\n\n- [ ] [AD#2] — src/gone.py:7\n")], argv=repo)
        far = ("--repo", "web=" + os.path.join(tmp, "nowhere") + "@" + now)
        put(os.path.join(tmp, "two", "ard.md"), tree[ard].replace("grounded_repos:\n  - shop @ " + then, "grounded_repos:\n  - shop").replace("Orders are written", "src/order.py:1, orders.py:90 and src/orders.py:1 at abcdef1 are written"))
        got = call(os.path.join(tmp, "two", "ard.md"), *fresh, *far)[1]
        eq("one repository of two, and no commit to compare with", (len(got), got[0].split(": ", 1)[1], got[1].split(" (")[0], got[2]),
           (3, "orders.py:90 is past the end: the file has 7 lines at " + now[:10], "not checked: the citations of web", "not checked: whether a cited line of shop has moved (grounded_repos names no commit of it that the clone holds)"))
        put(os.path.join(shop, "src/orders.py"), NOW.replace("def order", "def orders"))
        git(shop, "commit", "-q", "-a", "-m", "c")
        eq("a line that changed", call(ard, "--repo", "shop=%s@HEAD" % shop)[1][0], "ard.md:%d: src/orders.py:3 was changed or removed since %s" % (line(tree[ard], "`src/orders.py:3`"), then[:10]))

        # a repository that moved since a design was read at it: how much, what of it is cited, a locked version, a sentence on a whole surface
        web = os.path.join(tmp, "web")
        for name, text in (("src/orders.py", THEN), ("src/mail.py", "import total\n"), ("app/package-lock.json", "{}\n"), ("docs/a.md", "a\n")):
            put(os.path.join(web, name), text)
        git(web, "init", "-q", "-b", "main"), git(web, "add", "-A"), git(web, "commit", "-q", "-m", "a")
        read = git(web, "rev-parse", "HEAD")
        plan = os.path.join(epic, "design.md")
        said = tree[plan] + "\n## Data flow\n\nThe total comes from `src/orders.py:3`. Every handler in web/src/mail.py sends one mail. Nothing else does, and no job.\n"
        put(plan, said)
        argv = ["--repo", "web=%s@main" % web, "--read-at", "web=" + read]
        eq("one that did not move", call(plan, *argv), (0, [], ""))
        for name, text in (("src/orders.py", NOW), ("app/package-lock.json", "{ }\n"), ("docs/a.md", "b\n"), ("src/new.py", "import mail\n")):  # docs/a.md is cited by a link alone, below
            put(os.path.join(web, name), text)
        git(web, "add", "-A"), git(web, "commit", "-q", "-m", "b")
        tip, at = git(web, "rev-parse", "HEAD"), line(said, "Every handler in")
        eq("one that did", call(plan, *argv)[1], ["design.md: web moved from %s to %s: 4 files changed, 1 of them cited here: src/orders.py" % (read[:7], tip[:7]),
                                                  "design.md: web: a dependency's version can be another now: app/package-lock.json",
                                                  "design.md: web moved, and a sentence that cites it speaks of all or none of something: :%d" % at,
                                                  "design.md:%d: src/orders.py:3 has moved to :4 since %s" % (at, read[:10])])
        api = os.path.join(tmp, "api")  # a repository that stood still is named too, or what it holds reads as missing
        put(os.path.join(api, "lib/tax.py"), "rate = 1\n")
        git(api, "init", "-q", "-b", "main"), git(api, "add", "-A"), git(api, "commit", "-q", "-m", "a")
        put(plan, said + "\nThe rate stands in `lib/tax.py:1`.\n")
        both = call(plan, *argv, "--repo", "api=%s@main" % api, "--read-at", "api=" + git(api, "rev-parse", "HEAD"))[1]
        eq("a citation of a repository that stood still", ([w for w in both if "tax.py" in w or "api" in w], len(both), any("lib/tax.py:1 is not in web" in w for w in call(plan, *argv)[1])), ([], 4, True))
        put(plan, said.replace("sends one mail.", "sends one mail ([rule](https://forge.example/shop/web/blob/main/docs/a.md#one))."))
        eq("a page a link leads to", call(plan, *argv)[1][0].split(" cited here: ")[1], "docs/a.md, src/orders.py")
        put(plan, said)
        put(plan, said.replace("Every handler in web/src/mail.py sends one mail.", "One handler sends one mail, and nothing else in web/src/mail.py does."))
        eq("a sentence that says nothing else does", "speaks of all or none of something" in " ".join(call(plan, *argv)[1]), True)
        put(plan, said)
        eq("and without the commit it was read at", call(plan, "--repo", "web=%s@main" % web), (0, [], ""))
        eq("a commit the clone lacks", call(plan, "--repo", "web=%s@main" % web, "--read-at", "web=" + "0" * 40)[1], ["not checked: whether web moved since 0000000000 (%s holds no such commit)" % web])
        eq("one no --repo names", call(plan, "--read-at", "web=" + read)[0], 2)
        # a cited line that holds nothing, a path that fits two files, and the text behind each citation
        put(os.path.join(web, "src/blank.py"), "a = 1\n\n\nb = 2\n")
        put(os.path.join(web, "old/src/mail.py"), "import old\n")
        git(web, "add", "-A"), git(web, "commit", "-q", "-m", "c")
        tip, says = git(web, "rev-parse", "HEAD"), "It is read at `src/blank.py:2`, `src/blank.py:2-3`, `src/blank.py:2-4`, `mail.py:1`, `src/blank.py:9` and `src/none.py:1`.\n"
        said = tree[plan] + "\n## Data flow\n\n" + says
        put(plan, said)
        at, here = line(said, "It is read at"), ["--repo", "web=%s@main" % web]
        got = call(plan, *here)[1]
        eq("a citation that points at nothing", got, ["design.md:%d: src/blank.py:2 is a blank line at %s" % (at, tip[:10]), "design.md:%d: src/blank.py:2-3 is blank at %s" % (at, tip[:10]),
                                                      "design.md:%d: src/blank.py:9 is past the end: the file has 4 lines at %s" % (at, tip[:10]), "design.md:%d: src/none.py:1 is not in web at %s" % (at, tip[:10]),
                                                      "not checked: 1 citation whose path fits several files (mail.py:1 at :%d); write each path whole" % at])
        eq("the text behind each citation", call(plan, *here, "--cited")[1], [":%d src/blank.py:2 | (blank)" % at, ":%d src/blank.py:2-3 | (blank)" % at, ":%d src/blank.py:2-4 | b = 2" % at, ":%d mail.py:1 | (its path fits 2 files)" % at,
                                                                              ":%d src/blank.py:9 | (not there)" % at, ":%d src/none.py:1 | (not there)" % at])
        eq("which takes a repository, and no list beside it", (call(plan, "--cited")[0], call(plan, *here, "--cited", "--counts")[0]), (2, 2))
        put(plan, tree[plan])

        # a draft that stands elsewhere, a tree read at a ref, and what is said where something cannot be read
        draft = os.path.join(tmp, "draft-xyz.md")
        put(draft, tree[spec].replace("It meets [AC#3]", "It meets [AC#5]"))
        eq("a draft, with nothing said of its place", call(draft, "--kind", "specification"), (0, ["not checked: what the document builds on (no --folder)"], ""))
        put(draft, tree[product].replace("- [AC#4], [AC#3]: the", "- [[ACME-7]] [AC#6]: the").replace("## Scope", "- [AC#6] A new one.\n\n## Scope"))
        eq("a draft that names itself", call(draft, "--kind", "prd", "--folder", prd), (0, [], ""))
        put(draft, tree[spec].replace("It meets [AC#3]", "It meets [AC#5]"))
        want = "draft-xyz.md:%d: names [AC#5] of PRD-ACME-7-shop/prd.md, which was withdrawn" % line(tree[spec], "It meets")
        eq("a draft and its folder", call(draft, "--kind", "specification", "--folder", epic), (0, [want], ""))
        git(specs, "init", "-q", "-b", "main"), git(specs, "add", "-A"), git(specs, "commit", "-q", "-m", "a")
        put(product, PRD.replace(" **Withdrawn:** no buyer asked for it", ""))
        eq("the tree as a ref holds it", call(draft, "--kind", "specification", "--folder", epic, "--specs", specs, "--ref", "main"), (0, [want], ""))
        eq("and as the disk does", call(draft, "--kind", "specification", "--folder", epic), (0, [], ""))
        put(product, PRD)
        eq("an archived copy says its kind", call(os.path.join(base, "specification.md"), "--counts")[1][-1], "counts: 2 stories, 3 criteria, 6 test cases live, 6 not live, 1 open questions")
        eq("counts of a PRD", call(product, "--counts"), (0, ["counts: 2 stories, 3 criteria, 1 metrics live, 2 not live, 1 open questions"], ""))
        eq("a repository that cannot be read", call(ard, "--repo", "shop=%s@%s" % (os.path.join(tmp, "nowhere"), now))[1][0].split(" (")[0], "not checked: the citations of shop")
        eq("a commit that is not there", call(ard, "--repo", "shop=%s@%s" % (shop, "0" * 40))[1], ["not checked: the citations of shop (no commit %s in %s)" % ("0" * 40, shop)])
        far = os.path.join(tmp, "far/" * 40 + "design.md")
        eq("a document that is not there", call(far), (2, [], "doc-check: not run (%s cannot be read: %s)\n" % (far, os.strerror(2))))

        # where a second review looks first: what was edited, and what speaks of the same thing elsewhere
        more = "".join("### [U%02d]: Story %d\n\nAs a buyer, I want thing %d.\n\n#### [AC01]: Thing %d\n\nWhen it comes in, the shop shall keep it.\n\n" % (n, n, n, n) for n in range(4, 9))
        big = SPEC.replace("### [U03]: Pay in cash", more + "### [U30]: Orders\n\n**Active order** means an order with a line. It is kept.\n\n### [U03]: Pay in cash")
        first, now_ = os.path.join(tmp, "reviewed.md"), os.path.join(tmp, "again", "specification.md")

        def looks(what, item, why, change, *others, kind="specification", text=big):
            for a, b in others:  # what stands elsewhere, before and after
                text = text.replace(a, b)
            put(first, text)
            if text.count(change[0]) != 1:
                raise AssertionError("%r stands %d times" % (change[0], text.count(change[0])))
            put(now_, text.replace(*change))
            code, got, err = call(now_, "--kind", kind, "--base", first, "--again")
            eq("where a second review looks first: " + what, (code, err, dict((ln.split(" :")[0], ln.split(": ", 1)[1]) for ln in got if " :" in ln).get(item)), (0, "", why))
            return got

        day = ("within a minute", "within a day")
        got = looks("the edited item", "[U02]/[AC02]", "edited", day)
        eq("and nothing that has nothing to do with it", [ln for ln in got if ln.startswith("[U0") and not ln.startswith("[U02]")], [])
        for words, holds in (("in 1 minute", "1 minute"), ("in 60 s", "60 s"), ("each minute", "each minute")):
            looks("a length of time, " + words, "[U05]", 'holds "%s", which an edit took out of [U02]/[AC02]' % holds, day, ("I want thing 5.", "I want it %s." % words))
        looks("a line outside every item", "outside every item", 'holds "one minute", which an edit took out of [U02]/[AC02]', day, ("- In scope: [U01]", "- In scope: a bill in one minute"))
        looks("an item, where such a line was edited", "[U05]", 'holds "30 days", which an edit took out of a line outside every item', ("kept 30 days", "kept 40 days"), ("- In scope: [U01]", "- In scope: a bill, kept 30 days"), ("I want thing 5.", "I want it for 30 days."))
        looks("the line outside every item itself", "outside every item", "edited", ("- In scope: [U01]", "- In scope today: [U01]"))
        half = [("As a buyer, I want thing 4.", "As a buyer, I want **thrift** : little spent. I want 5 bags from the `Basket` page."), ("I want thing 5.", "I want 5 bags, thrift and a basket.")]
        looks("no number, name or term that the edit left there", "[U05]", None, ("As a buyer, I want **thrift**", "As a guest, I want **thrift**"), *half)
        looks("nothing in an item that is not live", "[U05]", None, day, ("### [U05]: Story 5\n", "### [U05]: Story 5 \u2014 Withdrawn 2026-01-02: no use\n"), ("I want thing 5.", "I want it in 1 minute."))
        looks("no number that counts nothing", "[U05]", None, ("I want one of them.", "I want them."), ("I want thing 4.", "I want one of them."), ("I want thing 5.", "I want one of these."))
        looks("a name", "[U05]", 'holds "basket", which an edit took out of [U04]', ("the `Basket` page", "the `Cart` page"), ("I want thing 4.", "I want the `Basket` page."), ("I want thing 5.", "I want a basket."))
        for change in (("an order with a line.", "an order that is paid."), ("It is kept.", "It is thrown away.")):
            looks("a term, " + change[0], "[U05]", 'uses "active order", which [U30] explains another way now', change, ("I want thing 5.", "I want active orders."))
        for where, said in (("I want thing 4.", 'I want "a key" is one of ours.'), ("I want thing 4.", "I want `acme-7`: a shop.")):
            looks("no definition in a name that a sentence goes on from: " + said, "[U05]", None, (said, said + " So it is."), (where, said), ("I want thing 5.", "I want a key and acme-7."))
        looks("a name in quotes that a text explains", "[U05]", 'uses "a key", which [U04] explains another way now', ("means one of ours", "means one of theirs"), ("I want thing 4.", 'I want "a key" means one of ours.'), ("I want thing 5.", "I want a key."))
        looks("no definition in a test case", "[U05]", None, ("**The shop** is shut", "**The shop** is empty"), ("the reason, as [TC01] has it\n", "the reason, as [TC01] has it: **The shop** is shut\n"), ("I want thing 5.", "I want the shop."))
        late = [("comes in, the shop shall keep it.\n\n### [U05]", "comes late, the shop shall say so at once.\n\n### [U05]"), ("comes in, the shop shall keep it.\n\n### [U06]", "comes late, the shop shall say so.\n\n### [U06]"), ("When it comes late, the shop shall say so.", "When the parcel comes late, the shop shall say so.")]
        looks("the same situation", "[U05]/[AC01]", "speaks of the same situation as [U04]/[AC01]: When the parcel comes late", ("shall say so at once", "shall be silent"), *late, ("When it comes late", "When a parcel comes late"))
        looks("the situation it had been", "[U04]/[AC01]", "speaks of the same situation as [U05]/[AC01]: When a parcel comes late", ("When the parcel comes late", "When the parcel is lost"), *late, ("When it comes late", "When a parcel comes late"))
        looks("what one replaced had said", "[U05]", 'holds "30 days", which an edit took out of [U04]/[AC01]', ("#### [AC01]: Thing 4\n", "#### [AC01]: Thing 4 \u2014 Withdrawn 2026-01-02: no use\n"), ("I want thing 5.", "I want it for 30 days."), ("keep it.\n\n### [U05]", "keep it for 30 days.\n\n### [U05]"))
        got = looks("what one cut out had said", "[U05]", 'holds "10 minutes", which an edit took out of [U04]/[AC01]', ("#### [AC01]: Thing 4\n\nWhen it comes in, the shop shall keep it for ten minutes.\n\n", ""),
                    ("I want thing 5.", "I want it for 10 minutes."), ("keep it.\n\n### [U05]", "keep it for ten minutes.\n\n### [U05]"))
        eq("and that it is gone", got[0], "[U04]/[AC01] is gone")
        looks("a PRD's requirement", "[AC#4]", 'holds "one minute", which an edit took out of [AC#3]', ("a minute passes", "a day passes"), ("however often the buyer presses the button", "until a minute passes"), kind="prd", text=PRD)
        eq("the situation a criterion opens with", [list(conditions(t).values()) for t in ("When a buyer empties the basket then the shop shall ask.", "- **[AC#4]** If the list is empty, then the shop page shall say so.", "The shop shall ask when the list is empty.")],
           [["When a buyer empties the basket"], ["If the list is empty"], []])
        began = time.process_time()
        eq("a long line that opens like a criterion", ([list(conditions("When " + part * 20000)) for part in (" ", ", the ", " the x", "a, ")], time.process_time() - began < 10), ([[]] * 4, True))
        looks("no field of the header", "outside every item", None, ("- **Open questions**: 1", "- **Open questions**: 2"))
        put(now_, big)
        put(first, big)
        eq("nothing where nothing was edited", call(now_, "--kind", "specification", "--base", first, "--again"), (0, [], ""))
        for argv in ((spec, "--again"), (ard, "--base", ard, "--again"), (spec, "--base", spec, "--again", "--counts")):
            eq("a second review of nothing it can compare", call(*argv)[0], 2)

        # the text that a revision replaced
        def replaced(what, path, changes, *want):
            text = tree[path]
            for old, new in changes:
                eq(what + ": the fixture holds it once", text.count(old), 1)
                text = text.replace(old, new)
            put(path, text)
            got = call(path, *against(path), "--replaced")
            put(path, tree[path])
            eq(what, got, (0, list(want), ""))

        own = lambda text, opens, till: ["  > " + ln if ln else "  >" for ln in text[text.index(opens):text.index(till, text.index(opens) + 1)].rstrip("\n").split("\n")]
        replaced("nothing replaced", spec, [])
        replaced("a criterion's own text, without its cases", spec, [("within a minute", "within an hour")], "- [U02]/[AC02]:", *own(SPEC, "#### [AC02]: Invoice", "\n\n##### Open"))
        replaced("a case that is gone", spec, [("**[TC02]: No address — Negative / boundary:**\n- *Expected result:* none\n", "")], "- [U02]/[AC02]/[TC02] (gone):", "  > **[TC02]: No address — Negative / boundary:**", "  > - *Expected result:* none")
        replaced("one that ended", ard, [("**Alternatives:** no retry", "**Withdrawn:** no retry is made\n**Alternatives:** no retry")], "- [AD#4] (no longer live):", *own(tree[ard], "### [AD#4]", "\n\n## Cross-repo"))
        replaced("a line outside every item", spec, [("- In scope: [U01]", "- In: [U01]")], "- a line outside every item, under ## Scope:", "  > " + next(ln for ln in SPEC.split("\n") if ln.startswith("- In scope: [U01]")))
        moved = next(ln for ln in SPEC.split("\n") if ln.startswith("- In scope: [U01]"))
        replaced("a line that moved to another section", spec, [(moved + "\n", ""), ("## User stories\n", "## Out of scope\n\n" + moved + "\n\n## User stories\n")], "- a line outside every item, under ## Scope:", "  > " + moved)
        for argv in ((spec, "--replaced"), (spec, "--base", spec, "--replaced", "--changes"), (spec, "--base", spec, "--replaced", "--again")):
            eq("no text replaced without a copy, or beside another list", call(*argv)[0], 2)

        # a bound on what is printed, and nothing printed that hides or hangs
        many = os.path.join(tmp, "many", "specification.md")
        put(many, "# S\n\n## User stories\n\n" + "".join("### [U%02d]: S\n\n#### [AC01]: C\n\nThe shop shall sell.\n\n" % n for n in range(1, 201)))
        eq("one fault of all", call(many)[1], ["specification.md:7: each of these 200 criteria has no test case: %s and 188 more" % ", ".join("[U%02d]/[AC01]" % n for n in range(1, 13))])
        put(many, "# S\n\n## User stories\n\n" + "".join("### [U%02d]: S\n\nAs [U%d].\n\n" % (n, n + 1000) for n in range(1, 201)))
        got = call(many)[1]
        eq("a bound", (len(got), got[-1]), (81, "… and 120 more: --max 200 prints them all"))
        eq("another", len(call(many, "--max", "200")[1]), 200)
        hostile = "a/" * 4000 + "x" * 60000 + " " + "[U01]/" * 4000 + "-" * 60000 + " [[" * 4000 + "AC01-" * 4000 + "`" * 3000
        put(many, "## Test strategy\n\n%s\n\n| %s |\n" % (hostile, "| " * 20000))
        for kind in KINDS:
            eq("a hostile line, " + kind, call(many, "--kind", kind, "--folder", epic, *repo)[0], 0)
        blank, spent = " " * 50000, time.process_time()
        put(many, "- In scope: [U01]%s| x\n- **Answers:** a%sb\n- **Test:** a%sb\n**[TC01]: a — Happy%spath:**\n[a](x%s)\n" % ((blank,) * 4 + ("/blob/abcdef0/" * 7000,)))
        for kind in KINDS:
            call(many, "--kind", kind, "--folder", epic, *repo)
        put(many, "### [U01]: a\n\n#### [AC01]: b\n\n**[TC01]: a — Happy%spath:**\n\n## Threat review\n\n### [DT#1]: a\n\n- **Test:** a%sb\n" % (blank, blank))
        call(many, "--kind", "specification", "--folder", epic), call(many, "--kind", "design", "--folder", epic)
        eq("lines of blanks take no time to speak of", time.process_time() - spent < 15, True)
        put(many, "- [AC#1] a **Withdrawn:** b\n- [AC#2] %s\n" % ("[AC#1], " * 20000 + "until " * 20000 + "[AC#1]"))
        eq("a line of nothing but one id", call(many, "--kind", "prd", "--folder", tmp)[1], ["specification.md:2: [AC#2] names [AC#1], which was withdrawn"])
        put(many, "### [AD#1]: a\u202eb\x1b[31m\n\n**Superseded by:** [AD#1]\n")
        eq("what cannot be seen", call(many, "--kind", "ard", "--folder", tmp)[1][0], "specification.md:1: [AD#1] is superseded by itself")
        eq("in_full", in_full("a\nb  c" + "d" * 200 + "\x1b"), "a b  c" + "d" * 200 + "?")
        eq("clean", clean("a\u202eb\x1b[31m\nc" + "d" * 200), "a?b?[31m c" + "d" * 109 + "…")

        for what, argv in (("no document", ()), ("one that is not there", (os.path.join(tmp, "prd.md"),)), ("a name of no kind", (os.path.join(prd, "notes.md"),)), ("a ref alone", (product, "--ref", "main")),
                           ("changes of nothing", (product, "--changes")), ("a ref that is none", (product, "--specs", specs, "--ref", "nope")), ("a folder outside", (product, "--folder", tmp, "--specs", specs, "--ref", "main")),
                           ("a repository in another form", (product, "--repo", "shop"))):
            code, out, err = call(*argv)
            eq("no run: " + what, (code, out, err.startswith("doc-check: not run (") and err.endswith(")\n") and err.count("\n") == 1), (2, [], True))
    if bad:
        print("doc-check selftest: FAIL\n  " + "\n  ".join(bad))
        return 1
    print("doc-check selftest: PASS (%d checks)" % ran[0])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
