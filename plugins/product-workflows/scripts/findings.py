#!/usr/bin/env python3
"""findings.py -- looks up the findings /product-workflows:prd-ground wrote, marks which document used one, and holds the
answers a run gets against what it asked.

  findings.py list --dir <folder> [--requirement <id>]... [--verdict <verdict>]... [--altitude <altitude>] [--class <1-4>]
                   [--commit <sha, or its start>] [--unused] [--all] [--run <run folder>]
  findings.py show --dir <folder> [--run <run folder>] <id>...
  findings.py mark --dir <folder> --by PRD|ARD|specification <id>...
  findings.py check --run <run folder> [--before] <dispatch id>
  findings.py check --asked <input> --answer <answer>
  findings.py check --run <run folder> --settled
  findings.py check --blocks <file>...
  findings.py entry --answer <answer> [--fields <name>[,<name>...]] [--drop <n>[,<n>...]] [--rename <id>=<id>[,...]]... [<id>...]
  findings.py set --file <grounding file, or a staged part of one> --from <staged edits> [--whole-evidence]
  findings.py --selftest

<folder> is the PRD, slice or BRD folder that holds grounding/; the findings are the blocks of its code-grounding.md and
design-grounding.md, in the form workflows-core's grounding-format section 2 gives them. An <id> is written with or without its
brackets. The program judges nothing: a verdict, an outcome and what a finding means are read, never made.

list: one line a finding, by requirement and then by id, under a line that names the columns:
  <id> <requirement> <verdict> <outcome> <altitude> <horizon> <used by> <class, or -> <commit, or ->
A finding whose claim opens with no requirement's id has "-" there, a design finding of a frame alone "frame-only". Live ones
alone are listed, and with --all the superseded ones too. --unused keeps those whose consumed_by reads none. "no-outcome" is a
finding no check has settled, which is no evidence (section 8). The first line counts: how many are shown, live and on file.
Above the rows, one line each, and only where there is something to say, each with its count and up to 20 ids or places:
- the baseline findings --unused left out: those grounding/baselines.md names, which no document ever uses (section 4.1);
- the findings a filter left out because the field it compares is missing or holds no word of its set, or, for --requirement, since
  their claim opens with no requirement's id and they are neither a baseline finding nor one of a frame alone; and those whose
  claim opens with another requirement and names an asked one further on;
- the findings whose claim opens with no requirement's id, and those whose verdict, outcome or altitude is no word of its set;
- the findings no block was read for: each number below the highest one read, since ids run without a gap, and each id above it
  that a line outside the blocks names, or one inside that opens like a finding; it stands in a form this does not read; and
  a file that names findings and holds no block of one;
- each field that its block has to carry and lacks, "?" in the list, which an older file or a hand can leave out: claim,
  verdict, evidence, altitude, horizon and consumed_by on any; commit on a [CG#n] and a class-4 [DG#n]; class on a [DG#n]; cites
  on a class-4 one; prior_verdict on a superseded one; prerequisite on one that will change. A field that does not apply is
  never remarked on;
- each key no finding has, at a block's own indentation: never taken for more of the text above it;
- each field a block holds twice, of which the first is read;
- each line that opens a finding and that no block was read from, or that was taken for text of the block it stands in, since the
  line below it is no field at its own indentation.
Where one of the two files is not there, it says which; that is no failure.

With --run, the folder of a /prd-ground run: while that run's write of the findings has started and not ended, the files hold
its own new blocks beside the ones that stood before, so the copies it made before its first write are read, and list says so.

show: each finding named, as the file holds it, under its file and line.

mark: adds the document to consumed_by of each finding named, in the form of section 2.1, and takes no other name out. Every
other byte of the files stays. It prints what it changed and what held the mark already. It marks all of them or none: it
refuses, exit 3, where an id is on file nowhere, or twice; where one is a baseline finding or has no outcome, which no document
may use, or reads SUPERSEDED; where its consumed_by reads something else than none or those three names, or stands twice, and it
names all of these at once, by what is wrong; where a file is reached through a symbolic link or is read-only; and where a file
changed while it worked. Two marks at once wait for each other.

check: what an answer of code-grounder, design-grounder or grounding-verifier lacks. It reads the input as the run saved it and the
answer, and prints how many findings were asked for and answered; a line for each find, `<id>: <test>: <what>`; one line a
finding with the fields the run's rules turn on, of a comparison the finding's own verdict too, and "not-blind" last where the notes
hold Not blind: since the agent saw words of the conversation on that finding; and how often each test spoke, those that did not included. It says what does
not fit, and nothing about who is right. The tests:
  missing    asked for, and not in the answer (of a code-grounder: the claim no finding answers)
  twice      in the answer more than once
  not-asked  in the answer, and not asked for
  unread     an entry, a field or a place that could not be read, or a field no answer has; of a grounder, whose ids run from 1
             without a gap, a number no entry was read for
  blank      an entry that reads OK and cites nothing; or, of a grounder, a field its finding has to carry
  word       a status, a verdict, an outcome or another closed word outside its set
  echo       a comparison that does not repeat the blind answer it was given: its verdict, a place's path or lines, its control's result
  position   an entry of blind_false_evidence that names no place of the answer, another path or lines, or one twice; or no list
With --before, for a dispatch whose input is saved and whose agent has not been called:
  unblind    a field in a blind input that is none of those it may carry
  round      a second opinion on a finding no comparison of its pass disputes, or a retry of one whose earlier answers lacked nothing
             (the earlier answers it could not read are named with their count: a find may rest on one)
With --settled, over the state files of the run's verification, once it is through:
  no-outcome a finding that was asked about and whose last entry gives none, save one the run set down as not verified
  settling   a second opinion whose result does not follow from the two blind verdicts: other than unprovable where they differ;
             neither contradict nor, with every place of the second flagged, unprovable where they agree; or no first answer named
             (one settled unprovable outside a second opinion may name none, and is named with its count as not compared)
  pair       two blind verdicts that read AMENDED and REWRITTEN: one verdict where both say the code has no such thing, for the run to see
With --blocks, over parts of a grounding file before they are written: a block twice, a field missing, twice, out of its order,
outside the set or holding a word outside its set, and a line that opens a finding and could not be read.

entry: findings of an answer in the form of a grounding file (section 2.1), each under an empty line: all of them, or those named.
A verifier's own_verdict, own_evidence and own_control are printed as verdict, evidence and control. --fields keeps the fields
named, the id always; --drop leaves out places of the evidence of one finding, by their position from 1; --rename changes ids, in
every field and all at once. Named on standard error, each with its count: an id it met and was given no new one for, a key it
left out since no answer has it or it stands twice, notes that hold words of the conversation (Not blind:), and, where it copies a
whole grounder's answer, a number no entry was read for; and new ids that do not rise as the old ones do, which two swapped ones
never do. A claim is copied as it stands, and every other reference gets its brackets.

set: puts staged edits into the blocks of a file. A staged edit is a block's id line and the fields it sets, in the order of section
2.1; under evidence it holds the places added or widened alone. A place with the path and note of one on file and all of its lines
takes that one's place; one that shares no line with a place on file is added. With --whole-evidence the staged places are all
the block has from then on. A staged field with nothing behind its colon goes out of the block, save one every finding has to
carry. Everything else in the file stays, byte for byte.
It writes all of them or none, and refuses where a block is on file nowhere, or twice, where a staged place shares a line with one
on file and is not that one widened, and for what mark refuses a file for; and where an edit cannot be right, each named: a word
outside its set, another claim than the one on file, a block superseded already, a staged prior_verdict that is not the verdict on
file, and staged notes that leave out a line on file, save beside a staged outcome, whose notes they are, which is then said.

How it reads: by the closed set of field names, at the indentation of the block's own keys. It is no YAML reader, so keys set out
in columns, ids in quotes and any text in a value are all one to it.

Exit 0: it ran, whatever it found. Exit 2: it did not. Exit 3: mark or set refused, and nothing was written. In both, one line on
standard error, `findings: not run (<why>)` or `findings: not written (<why>)`. No git, no network; nothing is written but by mark
and set, and by those only the files named above.
Python standard library only, 3.9 on.
"""

import argparse
import contextlib
import fcntl
import io
import json
import os
import re
import subprocess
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

FILES = ("grounding/code-grounding.md", "grounding/design-grounding.md")
BASELINES = "grounding/baselines.md"
FIELDS = ("id", "claim", "verdict", "prior_verdict", "evidence", "control", "commit", "altitude", "horizon", "class", "cites",
          "prerequisite", "consumed_by", "outcome", "notes")  # grounding-format section 2.1, in its order
OUTCOMES = ("agree", "extend", "contradict", "unprovable")  # section 8
VERDICTS = ("CONFIRMED", "AMENDED", "REWRITTEN", "FALSE-FRIEND", "NOT-PROVABLE", "SUPERSEDED")
ALTITUDES = ("product", "architecture", "implementation")
DOCUMENTS = ("PRD", "ARD", "specification")
COLUMNS = "id requirement verdict outcome altitude horizon used-by class commit"
# What the agents' prompts and answers hold (prd-ground's Phases 5 and 7; agents/grounding-verifier.md), and the run's state files.
ANSWER = ("finding_id", "status", "outcome", "own_verdict", "own_evidence", "own_control", "control_outcome", "blind_disputed", "blind_false_evidence", "commit", "notes")
BLIND = ("id", "claim", "class", "commit", "repo_path")  # all that a blind input may say of a finding
BLIND_TOP = ("mode", "repo_path", "frame_set_dir", "inventory_paths", "findings")  # and of a batch
COMPARED = BLIND + ("verdict", "evidence", "control", "cites", "cited", "derived")
STATE = ("id", "derive", "blind", "outcome", "next", "why", "flagged", "disputed", "routes", "settled", "first")
OWN = {"own_verdict": "verdict", "own_evidence": "evidence", "own_control": "control"}
WORDS = {"status": ("OK", "INPUT_MISSING", "INCOMPLETE"), "outcome": OUTCOMES, "own_verdict": VERDICTS, "control_outcome": ("fired", "failed", "missing", "not-owed"),
         "blind_disputed": ("true", "false"), "verdict": VERDICTS, "altitude": ALTITUDES, "class": ("1", "2", "3", "4")}
ANSWERED = ("missing", "twice", "not-asked", "unread", "blank", "word", "echo", "position")
MOST = 20  # ids named in one line of remarks; the rest are counted

OPENS = re.compile(r"^(\s*)-(\s+)(id|finding_id):\s*[\"']?\[?([A-Z]{2,4}#[1-9]\d*)\]?[\"']?\s*$")
ID_LINE = re.compile(r"^\s*(?:-\s+)?[\"']?(id|finding_id)[\"']?\s*:\s*[\"']?\[?(?:CG|DG)#\d")  # the same line, read a second way
KEY = re.compile(r"^(\s+)([A-Za-z_][A-Za-z0-9_-]*):(?:\s+(.*?))?\s*$")
REQUIREMENT = re.compile(r"\[?([A-Z]{2,4}#[1-9]\d*)\]?(?=[^\w#]|\Z)")
CITED = re.compile(r"(?<![A-Za-z0-9])([A-Z]{2,4}#[1-9]\d*)(?![\w#])")
LIKE_ONE = re.compile(r"\s*(?:[*+-]|#+|\|)\s*(?:\W{0,3}[A-Za-z_]+\W{0,3}:\W{0,4}|\W{0,3})(?:CG|DG)[#-]\d")  # a list's item, a heading or a table's row on one
ASKED = re.compile(r"\[?((?:CG|DG)#[1-9]\d*)\]?\Z")
BELOW = r"\A[|>][+-]?[1-9]?[+-]?"  # what stands behind a key whose value is on the lines below it


class NotRun(Exception):
    """Why nothing was read; main() prints it and exits 2."""


class NotWritten(Exception):
    """Why mark or set wrote nothing; main() prints it and exits 3."""


class Block:
    """One finding: its id, the lines it stands on (from 0, the last one included), each field's (first line, last line, text),
    the keys no finding has and the fields given twice, each with its line."""

    def __init__(self, ident, first, column, key="id"):
        self.id, self.first, self.last, self.column = ident, first, first, column
        self.fields, self.strange, self.twice = {key: (first, first, ident)}, [], []

    def raw(self, name):
        """The field's text as its lines hold it, or an empty one."""
        return self.fields[name][2] if name in self.fields else ""

    def text(self, name):
        """The field's text on one line, a quote round the whole of it left out; None where the block lacks the field."""
        if name not in self.fields:
            return None
        value = re.sub(BELOW + r"(?:\s+|\Z)", "", " ".join(self.fields[name][2].split()))
        return value[1:-1] if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'" else value


class File:
    """A grounding file: its lines, each with its own ending, its blocks, and the lines that open a finding nobody read, each with
    the id of the block it was taken for text of, or None."""

    def __init__(self, name, data):
        self.name, self.data = name, data
        self.lines = re.findall(r"[^\n]*\n|[^\n]+\Z", data.decode("utf-8", "surrogateescape"))
        self.blocks, self.missed = blocks([line.rstrip("\r\n") for line in self.lines])


def blocks(lines, names=FIELDS, series=("CG", "DG")):
    """(the Blocks of a file's lines, [(a line that opens a finding and of which none was read, the id of the block round it)]).
    <names> are the fields an entry has, the one that opens it first; <series> the letters its id may open with."""
    found, block, key = [], None, None

    def opening(line):
        m = OPENS.match(line)
        return m if m and m.group(3) == names[0] and (not series or m.group(4).split("#")[0] in series) else None
    after = [next((n for n in lines[at + 1:at + 4] if n.strip()), "") if opening(line) else "" for at, line in enumerate(lines)]
    for at, line in enumerate(lines):
        m = opening(line)
        column = len(m.group(1)) + 1 + len(m.group(2)) if m else 0
        # Deeper than the keys of the block before it, a line is text of a value, save where a field stands right below it.
        if m and (block is None or len(m.group(1)) < block.column or re.match(r" {%d}(?:%s):" % (column, "|".join(names)), after[at])):
            block, key = Block(m.group(4), at, column, names[0]), None
            found.append(block)
            continue
        if block is None or not line.strip():
            continue
        deep = len(line) - len(line.lstrip())
        k = KEY.match(line)
        if k and key is None and deep > 0:
            block.column = deep  # the first key says where this block's keys stand
        if deep < block.column:
            block = None  # a heading, a paragraph or another list: the block is over
            continue
        if k and deep == block.column:
            key = k.group(2)
            if key not in names:
                block.strange.append((key, at))
            elif key in block.fields:
                block.twice.append((key, at))
            if key in names and key not in block.fields:
                block.fields[key] = (at, at, k.group(3) or "")
            else:
                key = "?"  # its text belongs to no field
        elif key in block.fields:
            first, _, text = block.fields[key]
            block.fields[key] = (first, at, text + "\n" + line)
        block.last = at
    opened = {b.first for b in found}
    seen = [at for at, line in enumerate(lines) if at not in opened and any(m.group(1) == names[0] for m in ID_LINE.finditer(line))]
    return found, [(at, next((b.id for b in found if b.first < at <= b.last), None)) for at in seen]


def requirements(block):
    """The ids of the requirements a finding's claim opens with, never one its text only cites."""
    claim, out = block.text("claim") or "", []
    while claim:
        m = REQUIREMENT.match(claim)
        if not m or m.group(1)[:3] in ("CG#", "DG#"):
            break
        out.append(m.group(1))
        joined = re.match(r"\s*(?:,|/|&|and\b)\s*(?=\[?[A-Z]{2,4}#)", claim[m.end():])
        claim = claim[m.end() + joined.end():] if joined else ""
    return out


def alone(block):
    """Whether this is a finding of a frame that no requirement asks for."""
    return bool(re.match(r"none\b.*frame-only", block.text("claim") or ""))


def used(block):
    """The documents that drew on a finding, in their order; None where consumed_by is missing or reads something else."""
    text = block.text("consumed_by")
    if text is None or not text.strip():
        return None
    words = [w for w in re.split(r"[\s,\[\]\"'-]+", text) if w]
    if words == ["none"] or not words:
        return []
    return [d for d in DOCUMENTS if d in words] if set(words) <= set(DOCUMENTS) else None


def lacks(block):
    """The fields this block has to carry and does not (grounding-format sections 2 and 2.1)."""
    code, kind = block.id.startswith("CG"), block.text("class")
    owed = ["claim", "verdict", "evidence", "altitude", "horizon", "consumed_by"]
    owed += ["commit"] * (code or kind == "4") + ["class"] * (not code) + ["cites"] * (kind == "4")
    owed += ["prior_verdict"] * (block.text("verdict") == "SUPERSEDED") + ["prerequisite"] * (block.text("horizon") or "").startswith("will-change")
    return [f for f in FIELDS if f in owed and not (block.text(f) or "").strip()]


def number(ident):
    return ident.split("#")[0], int(ident.split("#")[1])


def read(path):
    try:
        with open(path, "rb") as fh:
            return fh.read()
    except FileNotFoundError:
        return None
    except OSError as e:
        raise NotRun("%s could not be read: %s" % (os.path.basename(path), e.strerror or type(e).__name__))


def writing(run):
    """Whether the run in this folder has begun to write its findings and not ended."""
    data = read(os.path.join(run, "run.json"))
    if data is None:
        raise NotRun("the run folder holds no run.json")
    try:
        return json.loads(data)["effects"]["p8-write"]["state"] == "started"
    except (ValueError, KeyError, TypeError):
        return False


def load(folder, run=None):
    """({name: File} of the grounding files that are there, the ids baselines.md names, whether they are the run's copies)."""
    if not os.path.isdir(folder):
        raise NotRun("the folder is not there")
    before = bool(run) and writing(run)
    files = {}
    for name in FILES:
        data = read(os.path.join(run, "scratch", "p8-before", os.path.basename(name)) if before else os.path.join(folder, name))
        if data is not None:
            files[name] = File(name, data)
    text = (read(os.path.join(folder, BASELINES)) or b"").decode("utf-8", "replace")
    return files, set(re.findall(r"(?m)^\s*(?:-\s+)?finding:\s*[\"']?\[?(CG#[1-9]\d*)\]?", text)), before


def baseline(block, baselines):
    """Whether this is a repository's baseline finding: one baselines.md names, or one whose claim says so (section 4.1)."""
    return block.id in baselines or (block.text("claim") or "").lower().startswith("baseline integrity")


def told(words, count=None):
    """How many there are, and up to MOST of them, on one line; <count> where <words> are the first of so many."""
    count = len(words) if count is None else count
    return "%d: %s%s" % (count, ", ".join(words[:MOST]), " and %d more" % (count - MOST) if count > MOST else "")


def named(ids, count=None):
    return told(["[%s]" % i for i in sorted(ids, key=number)], count)


def word(block, name):
    """A field of one word, as list prints it: "?" where it is missing or opens with no plain word."""
    text = (block.text(name) or "").split(" ")[0]
    return text if re.fullmatch(r"[A-Za-z0-9-]+", text) else "?"


def row(block):
    names, documents = requirements(block), used(block)
    commit = (block.text("commit") or "")[:7]
    return " ".join((block.id, ",".join(names) or ("frame-only" if alone(block) else "-"), word(block, "verdict"), word(block, "outcome") if block.text("outcome") else "no-outcome",
                     word(block, "altitude"), word(block, "horizon"), "?" if documents is None else ",".join(documents) or "none",
                     word(block, "class") if block.id.startswith("DG") else "-",
                     commit if re.fullmatch(r"[0-9a-f]{7}", commit) else "?" if "commit" in lacks(block) else "-"))


COPIES = "read from the copies this run made before it began to write"


def cmd_list(a):
    files, baselines, before = load(a.dir, a.run)
    every = [b for f in files.values() for b in f.blocks]
    live = [b for b in every if not retired(b)]
    asked = {REQUIREMENT.fullmatch(r).group(1) for r in a.requirement}
    further = [b.id for b in (every if a.all else live) if asked and requirements(b) and not asked & set(requirements(b)) and asked & set(CITED.findall(b.text("claim") or ""))]
    pool, unknown = every if a.all else live, {}  # what a filter compares -> the ids it could not be compared for
    for what, wants, holds, readable in (
            ("id of a requirement", asked, lambda b: asked & set(requirements(b)), lambda b: requirements(b) or baseline(b, baselines) or alone(b)),
            ("verdict", a.verdict, lambda b: b.text("verdict") in a.verdict, lambda b: b.text("verdict") in VERDICTS),
            ("altitude", a.altitude, lambda b: b.text("altitude") == a.altitude, lambda b: b.text("altitude") in ALTITUDES),
            ("class", a.kind, lambda b: b.text("class") == a.kind, lambda b: b.id.startswith("CG") or b.text("class") in ("1", "2", "3", "4")),
            ("commit", a.commit, lambda b: (b.text("commit") or "").startswith(a.commit), lambda b: "commit" not in lacks(b)),
            ("consumed_by", a.unused, lambda b: used(b) == [], lambda b: used(b) is not None)):
        if wants:
            bare = [b for b in pool if not readable(b)]
            unknown.update({what: [b.id for b in bare]} if bare else {})
            pool = [b for b in pool if b not in bare and holds(b)]
    left = [b for b in pool if a.unused and baseline(b, baselines)]
    shown = [b for b in pool if b not in left]
    out = ["%d shown, %d live, %d on file" % (len(shown), len(live), len(every))] + [COPIES] * before
    out += ["%s is not there" % name for name in FILES if name not in files]
    if left:
        out.append("left out, baseline findings, which no document uses, %s" % named(b.id for b in left))
    out += ["left out, no %s to compare, %s" % (what, named(ids)) for what, ids in unknown.items()]
    if further:
        out.append("left out, since the claim opens with another requirement and names one of these further on, %s" % named(further))
    opens = [b.id for b in shown if not (requirements(b) or baseline(b, baselines) or alone(b))]
    out += ["the claim opens with no requirement's id, %s" % named(opens)] * bool(opens)
    for field, words in (("verdict", VERDICTS), ("outcome", OUTCOMES), ("altitude", ALTITUDES)):
        odd = [b.id for b in shown if b.text(field) and b.text(field) not in words]
        out += ["%s reads no word of its set, %s" % (field, named(odd))] * bool(odd)
    missing = {}
    for b in shown:
        for field in lacks(b):
            missing.setdefault(field, []).append(b.id)
    out += ["no %s, %s" % (field, named(missing[field])) for field in FIELDS if field in missing]
    out += gaps(list(files.values())) + remarks(files.values())

    def order(b):
        ids = requirements(b)
        return (0,) + number(ids[0]) + number(b.id) if ids else (1, "", 0) + number(b.id)
    return out + ([COLUMNS] + [row(b) for b in sorted(shown, key=order)] if shown else [])  # last, since a long list is cut at its end


def gaps(files):
    first, count = unseen(files)
    return ["no block was read for these, though a higher number is on file or a line outside the blocks names them, %s" % named(first, count)] * bool(count)


def stray(f, missed=False):
    """{id: its line, from 1} of each finding a line outside the blocks names, or one inside that opens like a finding and opened
    none; with <missed> those too on a line that opens one in a form it was not read in."""
    out, opened, unread = {}, {b.first for b in f.blocks}, {at for at, _ in f.missed}
    inside = {n for b in f.blocks for n in range(b.first, b.last + 1)}
    for at, line in enumerate(f.lines):
        if missed if at in unread else at not in inside or at not in opened and LIKE_ONE.match(line):
            for kind, n in re.findall(r"(?<![A-Za-z0-9])(CG|DG)[#-](0*[1-9]\d*)(?!\w)", line):
                out.setdefault("%s#%d" % (kind, int(n)), at + 1)
    return out


def unseen(files, kinds=("CG", "DG"), part=False):
    """(the first few, how many) findings no block was read for: each number below the highest one read, since ids run without a
    gap (section 2), and each id above it that a line outside the blocks names, or one of a block that opens like a finding. It
    stands in a form this does not read, or somebody took it out. Of a <part> of a file, which begins anywhere, from its lowest
    number on."""
    first, count, cited = [], 0, set()
    for f in files:
        cited.update(stray(f))  # a missed line is named by remarks() or faults()
    for kind in kinds:
        held = {number(b.id)[1] for f in files for b in f.blocks if b.id.startswith(kind)}
        top, last = max(held, default=0), min(held, default=1) - 1 if part else 0
        for n in sorted(held | {n for n in (number(i)[1] for i in cited if i.startswith(kind)) if n > top}):
            absent, many = (range(last + 1, n), n - last - 1) if n <= top else ((n,), 1)  # a range, so that a mistyped, huge number costs nothing
            first, count, last = first + ["%s#%d" % (kind, m) for m in absent[:MOST - len(first)]], count + many, n
    return first, count


def remarks(files):
    """One line for each kind of thing in these files that was not read as a finding's field, with where it stands."""
    found = {}
    for f in files:
        for b in f.blocks:
            for key, at in b.strange:
                found.setdefault("holds %s, which no finding has" % key, []).append("[%s] at %s:%d" % (b.id, f.name, at + 1))
            for key, at in b.twice:
                found.setdefault("holds %s twice, the first is read" % key, []).append("[%s] at %s:%d" % (b.id, f.name, at + 1))
        if not f.blocks and re.search(r"\b(?:CG|DG)[#-]\d", "".join(f.lines)):
            found.setdefault("names findings and holds no block of one, so read it", []).append(f.name)
        for at, inside in f.missed:
            said = "opens a finding, and was taken for text of another" if inside else "opens a finding that could not be read"
            found.setdefault(said, []).append("%s:%d%s" % (f.name, at + 1, " in [%s]" % inside if inside else ""))
    return ["%s, %s" % (said, told(where)) for said, where in found.items()]


def wanted(files, ids, no, why=lambda b: None):
    """(file, block) of each id, in the order asked; raises <no>, naming every one, where some are on file nowhere, or twice, or
    <why> says of a block why it will not do."""
    out, wrong = [], {}
    for i in dict.fromkeys(ASKED.match(i).group(1) for i in ids):
        found = [(f, b) for f in files.values() for b in f.blocks if b.id == i]
        said = why(found[0][1]) if len(found) == 1 else "on file %d times" % len(found) if found else "on file nowhere"
        if said:
            wrong.setdefault(said, []).append(i)
        out += found[:1]
    if wrong:
        raise no("; ".join("%s, %s" % (said, named(of)) for said, of in wrong.items()))
    return out


def unfit(b, baselines):
    """Why no document may be named in this finding, or None."""
    if baseline(b, baselines):
        return "a baseline finding, which no document uses"
    if retired(b):
        return "superseded"
    if b.text("verdict") not in VERDICTS:
        return "its verdict is no word of its set"
    if b.text("outcome") not in OUTCOMES:
        return "its outcome is no word of its set" if b.text("outcome") else "it has no outcome, so it is no evidence"
    if any(key == "consumed_by" for key, _ in b.twice):
        return "it holds consumed_by twice"
    if used(b) is None and (b.text("consumed_by") or "").strip():
        return "its consumed_by reads neither none nor a list of PRD, ARD and specification"
    return None


def cmd_show(a):
    files, _, before = load(a.dir, a.run)
    out = [COPIES] * before
    for f, b in wanted(files, a.ids, NotRun):
        out += ["%s:%d" % (f.name, b.first + 1)] + [line.rstrip("\r\n") for line in f.lines[b.first:b.last + 1]]
    return out


def marked(f, picked, by):
    """The file's lines with <by> added in each picked block; (lines, the ids changed, the ids that held it already)."""
    lines, changed, held = list(f.lines), [], []
    for b in sorted(picked, key=lambda b: -b.first):  # from the end, so that a line put in moves no block still to come
        documents = used(b)
        if by in (documents or []):
            held.append(b.id)
            continue
        end = re.search(r"\r?\n?\Z", lines[b.first]).group(0) or "\n"
        new = " " * b.column + "consumed_by: [%s]" % ", ".join(d for d in DOCUMENTS if d in (documents or []) or d == by) + end
        if "consumed_by" in b.fields:
            first, last, _ = b.fields["consumed_by"]
            lines[first:last + 1] = [new if lines[last].endswith("\n") else new.rstrip("\r\n")]
        else:
            at = max(b.fields[n][1] for n in FIELDS[:FIELDS.index("consumed_by")] if n in b.fields) + 1
            if not lines[at - 1].endswith("\n"):
                lines[at - 1], new = lines[at - 1] + end, new.rstrip("\r\n")
            lines.insert(at, new)
        changed.append(b.id)
    return lines, changed, held


def replace(todo):
    """Writes (path, what was read, lines) over each file: every new text is made and every file looked at again before the first
    is put in place, so that a file changed meanwhile, or one that cannot be written, leaves both as they were."""
    made, done = [], []
    try:
        for path, _, lines in todo:
            if not os.access(path, os.W_OK):
                raise NotWritten("%s is read-only" % os.path.basename(path))
            fd, new = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".findings.", suffix=".tmp")
            made.append(new)
            with os.fdopen(fd, "wb") as fh:
                fh.write("".join(lines).encode("utf-8", "surrogateescape"))
            os.chmod(new, os.stat(path).st_mode & 0o777)
        for path, before, _ in todo:
            if read(path) != before:
                raise NotWritten("%s changed while this worked; look again" % os.path.basename(path))
        for (path, _, _), new in zip(todo, list(made)):
            os.replace(new, path)
            made.remove(new)
            done.append(os.path.basename(path))
    except OSError as e:
        raise NotWritten("%s could not be written: %s%s" % (os.path.basename(path), e.strerror or type(e).__name__, "; %s is marked" % done[0] if done else ""))
    finally:
        for new in made:
            with contextlib.suppress(OSError):
                os.remove(new)


@contextlib.contextmanager
def alone_in(folder):
    """One mark at a time in this folder: two at once could each find the file as they read it, and the later one would then
    put its text over the mark of the other."""
    try:
        fd = os.open(folder, os.O_RDONLY)
    except OSError:
        yield  # the read that follows says why
        return
    try:
        with contextlib.suppress(OSError):  # a file system without locks: the look before the write stays
            fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def standing(f, but):
    """Each block's own lines, those named in <but> left out."""
    return [(b.id, f.lines[b.first:b.last + 1]) for b in f.blocks if b.id not in but]


def cmd_mark(a):
    with alone_in(os.path.join(a.dir, "grounding")):
        return mark(a)


def mark(a):
    for part in ("grounding",) + FILES:
        if os.path.islink(os.path.join(a.dir, part)):
            raise NotWritten("%s is a symbolic link, and nothing is written through one" % part)
    files, baselines, _ = load(a.dir)
    picked = wanted(files, a.ids, NotWritten, lambda b: unfit(b, baselines))
    todo, changed, held = [], [], []
    for f in files.values():
        lines, new, old = marked(f, [b for g, b in picked if g is f], a.by)
        changed, held = changed + new, held + old
        if new:
            again = File(f.name, "".join(lines).encode("utf-8", "surrogateescape"))
            if standing(again, new) != standing(f, new):
                raise NotWritten("another finding of %s would change" % f.name)
            todo.append((f, lines))
    replace([(os.path.join(a.dir, f.name), f.data, lines) for f, lines in todo])
    return ["marked %s, %s" % (a.by, named(changed)) if changed else "marked %s, none" % a.by] + (["held it already, %s" % named(held)] if held else [])


# ---- the places an entry cites

class Place:
    """One entry of an evidence list: its path, its lines (None where it names none), its note, the position and rests_on of an entry
    of blind_false_evidence, whether part of it could not be read, and whether it is bare words, a statement with no keys."""

    def __init__(self, held, unread, bare=False):
        self.path, self.note, self.bare = plain(held.get("path")), held.get("note"), bare
        self.entry, self.rests = plain(held.get("entry")), plain(held.get("rests_on"))
        self.lines, self.unread = None, unread
        if held.get("lines") is not None:
            self.lines = numbers(held["lines"])
            self.unread = self.unread or self.lines is None

    def same(self, other):
        return (self.path, self.lines) == (other.path, other.lines)


def plain(text):
    """A value on one line, a quote round the whole of it left out; None where there is none."""
    text = " ".join((text or "").split())
    return (text[1:-1] if len(text) > 1 and text[0] == text[-1] and text[0] in "\"'" else text) or None


def numbers(text):
    """The line numbers of `[1, 2]`, `1`, `3-5` or a list of its own, in order; None where it holds anything else."""
    out = []
    for word in re.split(r"[\s,\[\]]+|(?:^|(?<=\s))-(?=\s)", text):
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", word or "0")
        if not m or m.group(2) and int(m.group(2)) - int(m.group(1)) > 9999:
            return None
        out += range(int(m.group(1)), int(m.group(2) or m.group(1)) + 1) if word else []
    return tuple(sorted(set(out))) or None


PLACE = r"(path|lines|note|entry|rests_on)\s*:(?:\s+|\Z)"


def places(text):
    """The Places of an evidence list, in the spellings agents have used: keys on lines of their own, in braces on one line, or
    `path:line` alone."""
    head, _, body = text.partition("\n")
    if head.strip() not in ("", "[]"):
        body = "  - " + re.sub(r"\}\s*,\s*\{", "}\n  - {", head.strip()[1:-1] if head.strip().startswith("[") else head.strip()) + "\n" + body
    lines = [line for line in body.split("\n") if line.strip()]
    if not lines:
        return []
    base, groups = len(lines[0]) - len(lines[0].lstrip()), []
    for line in lines:
        if re.match(r" {%d}-(?:\s|\Z)" % base, line):
            groups.append([" " * (base + 1) + line[base + 1:]])
        elif groups:
            groups[-1].append(line)
        else:
            groups.append([line])
    return [place(g) for g in groups]


def place(lines):
    first = lines[0].strip()
    held = {}
    if first.startswith("{"):
        whole = " ".join(line.strip() for line in lines).strip("{} ")
        parts = re.split(r"(?:\A|,\s*)(?=%s)" % PLACE.replace("(", "(?:", 1), whole)
        for part in filter(None, parts):
            m = re.match(PLACE, part)
            if m and m.group(1) not in held:
                held[m.group(1)] = part[m.end():].strip()
        return Place(held, not held)
    column, key, odd = len(lines[0]) - len(lines[0].lstrip()), None, False
    for line in lines:
        m = re.match(PLACE, line.strip())
        if len(line) - len(line.lstrip()) == column and (m or held and re.match(r"[A-Za-z_]+:(?:\s|\Z)", line.strip())):
            key = m.group(1) if m and m.group(1) not in held else None
            odd = odd or key is None  # a key no place has, or one given twice
            if key:
                held[key] = line.strip()[m.end():]
        elif key:
            held[key] += "\n" + line
    if not held:
        m = re.fullmatch(r"[\"']?([^\s\"':]+):(\d+(?:-\d+)?)[\"']?", first)
        return Place({"path": m.group(1), "lines": m.group(2)}, False) if m and len(lines) == 1 else Place({"note": "\n".join(lines)}, False, True)
    return Place(held, odd)


def result(text):
    """What a control returned: the place it ends on, `no match`, or, where it ends on neither, its words."""
    text = plain(text) or ""
    m = re.search(r"(?:\A|\s)[`'\"(]*([^\s`'\"()]+:\d[\d,-]*)[`'\").]*\Z", text)
    if re.search(r"no match[`'\").]*\Z", text) or m:
        return m.group(1) if m else "no match"
    return (re.findall(r"[^\s`'\"()]+:\d+(?:[,-]\d+)*", text) or [text])[-1]  # words behind the place, which a relay may put otherwise


# ---- an input and its answer

def text_of(path):
    data = read(path)
    if data is None:
        raise NotRun("%s is not there" % os.path.basename(path))
    return data.decode("utf-8", "surrogateescape").replace("\r\n", "\n")


def top(text):
    """The fields of a batch or an answer that stand at its left edge: {name: the text after it, on its line}."""
    return {m.group(1): plain(m.group(2)) for m in re.finditer(r"(?m)^([a-z_]+):(?:[ \t]+(.*))?$", text)}


class Asked:
    """What a saved input asked for: its kind, its entries, and, of a comparison, the blind answer each was given."""

    def __init__(self, text):
        self.top, lines = top(text), text.split("\n")
        self.kind = self.top.get("mode") if self.top.get("mode") in ("derive", "compare") else "claims" if "claims" in self.top else "frames"
        self.blocks, self.missed = blocks(lines, COMPARED) if self.kind in ("derive", "compare") else ([], [])
        self.claims = [b.id for b in blocks(lines, ("id", "text"), None)[0]] if self.kind == "claims" else \
            [m.group(1) for m in re.finditer(r"(?m)^\s+-\s+[\"']?\[?([A-Z]{2,4}#[1-9]\d*)\]?[\"']?\s*$", text)] if self.kind == "frames" else []


class Answer:
    """An agent's answer: its status and its entries, a verifier's or a grounder's."""

    def __init__(self, text):
        self.lines = text.split("\n")
        self.status = top(text).get("status")
        self.own = bool(re.search(r"(?m)^\s*-?\s*finding_id\s*:", text))
        self.blocks, self.missed = blocks(self.lines, ANSWER if self.own else FIELDS)


def inner(text):
    """The entry a comparison was handed as `derived`: {field: its text}, read at the indentation of its own keys."""
    lines = [line for line in text.split("\n")[1:] if line.strip()]
    if lines and lines[0].lstrip().startswith("- "):
        lines[0] = lines[0].replace("- ", "  ", 1)
    held, key = {}, None
    column = next((len(m.group(1)) for m in map(KEY.match, lines) if m and m.group(2) in ANSWER), None)
    for line in lines:
        m = KEY.match(line)
        if m and len(m.group(1)) == column:
            key = m.group(2) if m.group(2) not in held else None
            if key:
                held[key] = m.group(3) or ""
        elif key:
            held[key] += "\n" + line
    return held


def cited(block):
    """The places of a verifier's or a grounder's entry."""
    return places(block.raw("own_evidence" if "finding_id" in block.fields else "evidence"))


def flagged(block):
    return places(block.raw("blind_false_evidence"))


def disputes(block):
    """Whether a comparison doubts the blind answer it was given: it says so, rests the verdict on a false place, or found all false."""
    false, held = flagged(block), cited(block)
    return block.text("blind_disputed") == "true" or any(p.rests == "true" for p in false) or bool(held) and len({p.entry for p in false}) >= len(held)


def faults(asked, answer):
    """[(id, test, what)] of one answer against its input, and the ids asked for."""
    out, times = [], {}
    for b in answer.blocks:
        times[b.id] = times.get(b.id, 0) + 1
    elsewhere = stray(answer, missed=True)
    for at, inside in answer.missed:
        out.append((inside or "line %d" % (at + 1), "unread", "line %d opens an entry that %s" % (at + 1, "was taken for text of this one" if inside else "could not be read")))
    if asked.kind in ("derive", "compare"):
        want = [b.id for b in asked.blocks]
        out += [(i, "unread", "no entry was read for it, though line %d names it" % elsewhere[i]) if i in elsewhere else
                (i, "missing", "asked for, and not in the answer") for i in want if i not in times]
        out += [(i, "not-asked", "in the answer, and not asked for") for i in times if i not in want]
    else:
        want = asked.claims
        first, count = unseen([answer], ("CG" if asked.kind == "claims" else "DG",))
        out += [(i, "unread", "no entry was read for it, though a higher number is in the answer or a line outside the entries names it") for i in first]
        out += [("the answer", "unread", "and %d more ids like these" % (count - len(first)))] * (count > len(first))
        named_in = {}
        for b in answer.blocks:
            for r in requirements(b):
                named_in.setdefault(r, []).append(b.id)
        if asked.kind == "claims":
            out += [(r, "missing", "no finding answers this claim") for r in want if r not in named_in]
            out += [(r, "twice", "answered by %s" % ", ".join(ids)) for r, ids in named_in.items() if r in want and len(ids) > 1]
            out += [(b.id, "not-asked", "its number is above the %d claims asked" % len(want)) for b in answer.blocks if number(b.id)[1] > len(want)]
        out += [(b.id, "not-asked", "its claim opens with %s" % (", ".join(requirements(b)) or "no requirement's id")) for b in answer.blocks
                if want and not set(requirements(b)) & set(want) and not (asked.kind == "frames" and alone(b))]
    out += [(i, "twice", "%d entries" % n) for i, n in times.items() if n > 1]
    given = {b.id: inner(b.raw("derived")) for b in asked.blocks} if asked.kind == "compare" else {}
    for b in answer.blocks:
        out += [(b.id, "unread", "holds %s, which no answer has" % key) for key, _ in b.strange] + [(b.id, "unread", "holds %s twice; the first is read" % key) for key, _ in b.twice]
        out += entry_faults(b, answer.own, given.get(b.id))
    return out, want


def entry_faults(b, own, derived):
    """The faults one entry shows by itself, and against the blind answer a comparison was given."""
    out = [(b.id, "word", "%s reads %s" % (name, b.text(name) or "nothing")) for name in WORDS if name in b.fields and b.text(name) not in WORDS[name]
           and not (name == "outcome" and not own)]
    held = cited(b)
    out += [(b.id, "unread", "place %d of its evidence" % n) for n, p in enumerate(held, 1) if p.unread]
    if not own:
        return out + [(b.id, "blank", "no %s" % name) for name in lacks(b) if name != "consumed_by"]
    if b.text("status") != "OK" and not b.text("outcome"):
        return out + ([(b.id, "word", "no status")] if not b.text("status") else [])
    if not held:
        out.append((b.id, "blank", "no evidence"))
    if not b.text("own_verdict"):
        out.append((b.id, "blank", "no verdict of its own"))
    if derived is None:
        return out
    if not b.text("outcome"):
        out.append((b.id, "blank", "no outcome"))
    was = places(derived.get("own_evidence", ""))
    if (plain(derived.get("own_verdict")) or "") != (b.text("own_verdict") or ""):
        out.append((b.id, "echo", "own_verdict %s, given %s" % (b.text("own_verdict") or "none", plain(derived.get("own_verdict")) or "none")))
    if len(was) != len(held):
        out.append((b.id, "echo", "%d places, given %d" % (len(held), len(was))))
    out += [(b.id, "echo", "place %d is another than the one given" % n) for n, (p, q) in enumerate(zip(held, was), 1) if not p.same(q)]
    if result(b.raw("own_control")) != result(derived.get("own_control")):
        out.append((b.id, "echo", "its control's result is another than the one given"))
    if "blind_false_evidence" not in b.fields:
        out.append((b.id, "position", "no blind_false_evidence"))
    seen = set()
    for p in flagged(b):
        n = int(p.entry) if (p.entry or "").isdigit() else 0
        if not 1 <= n <= len(held) or n in seen or not p.rests or not held[n - 1].path or not p.same(held[n - 1]):
            out.append((b.id, "position", "entry %s of blind_false_evidence %s" % (p.entry or "without a number", "is listed twice" if n in seen else "has no rests_on" if n and not p.rests else "is no such place of its evidence")))
        seen.add(n)
    return out


def not_blind(b):
    """Whether an answer's notes hold words of the conversation: a blind one's open with Not blind:, a comparison's may repeat them."""
    notes = b.text("notes") or ""
    return bool(re.search(r"\bnot blind:", notes, re.I) if b.text("outcome") else re.match(r"\W{0,3}not blind:", notes, re.I))


def fields_of(b, own, verdict=None):
    """One line of the fields the run's rules turn on; <verdict> is the finding's own, which a comparison was given."""
    if not own:
        return row(b)
    false = sorted({p.entry for p in flagged(b) if p.entry})
    words = [b.id, "status %s" % (b.text("status") or "?")] + ["outcome %s" % b.text("outcome")] * bool(b.text("outcome"))
    named_places = [p for p in cited(b) if p.path]
    words += ["finding %s" % verdict] * bool(verdict)
    words += ["blind %s" % (b.text("own_verdict") or "?"), "places %d" % len(named_places)] + ["statements %d" % (len(cited(b)) - len(named_places))] * (len(cited(b)) > len(named_places))
    words += ["control %s" % (b.text("control_outcome") or ("given" if b.text("own_control") else "none"))]
    if b.text("outcome"):
        words += ["disputed %s" % ("yes" if disputes(b) else "no"), "flagged %s" % (",".join(false) or "none")]
    return " ".join(words + ["not-blind"] * not_blind(b))  # never what the words were


DISPATCH = re.compile(r"p7-(first|sweep)((?:_second)?(?:_retry)?)-(derive|compare)-(.+)-(\d+)\Z")
UNITS = ("", "_retry", "_second", "_second_retry")


class Run:
    """A run folder, read only: what was dispatched, and where its input and its answer lie."""

    def __init__(self, folder):
        self.folder = folder
        try:
            held = json.loads(text_of(os.path.join(folder, "run.json")))
            self.made = {k: v for k, v in (held.get("dispatches") or {}).items() if isinstance(v, dict)}
        except (ValueError, AttributeError):
            raise NotRun("the run folder's run.json could not be read")

    def input(self, ident):
        if ident not in self.made:
            raise NotRun("the run has no dispatch %s" % ident)
        area = "blind" if self.made[ident].get("area") == "blind" else "main"
        return Asked(text_of(os.path.join(self.folder, area, "inputs", ident + ".md")))

    def answer(self, ident):
        rel = str((self.made.get(ident) or {}).get("result"))
        if not re.fullmatch(r"(?:main|blind)/results/[A-Za-z0-9._-]+\.md", rel):
            raise NotRun("the run names no answer of %s" % ident)
        return Answer(text_of(os.path.join(self.folder, *rel.split("/"))))

    def earlier(self, unit, group):
        """(the ids doubted, the ids with something missing, the dispatches that could not be read) in one unit and group of the verification."""
        doubted, short, lost = set(), set(), set()
        for ident in sorted(self.made):
            m = DISPATCH.match(ident)
            if not m or m.group(1) + m.group(2) != unit or m.group(4) != group:
                continue
            data = read(os.path.join(self.folder, "scratch", "p7", ident + ".yaml"))  # what the run decided on it, by rules this does not know
            entries, missed = blocks(data.decode("utf-8", "surrogateescape").replace("\r\n", "\n").split("\n"), STATE) if data else ([], [])
            short |= {b.id for b in entries if (b.text("next") or "").startswith("retry")}
            doubted |= {b.id for b in entries if b.text("next") == "second opinion"}
            lost |= {ident} if missed else set()
            try:
                asked, answer = self.input(ident), self.answer(ident)
            except NotRun:
                lost.add(ident)
                continue
            if asked.missed or answer.missed or answer.status != "OK":
                lost.add(ident)
            found, _ = faults(asked, answer)
            short |= {i for i, test, _ in found if test != "not-asked"}
            for b in answer.blocks:
                if m.group(3) == "compare" and b.text("outcome") and disputes(b):
                    doubted.add(b.id)
                false = flagged(b)
                if b.text("status") == "INCOMPLETE" or false and len({p.entry for p in false}) >= len(cited(b)):
                    short.add(b.id)
        return doubted, short, lost


def unread_input(asked):
    return ["%d entries of the input could not be read, at line %s" % (len(asked.missed), ", ".join(str(at + 1) for at, _ in asked.missed[:MOST]))] * bool(asked.missed)


def tally(tests, found):
    return "checks: " + ", ".join("%s %d" % (t, sum(1 for _, test, _ in found if test == t)) for t in tests)


def lines_of(found):
    return ["%s: %s: %s" % f for f in found]


def cmd_check(a):
    if a.blocks:
        return check_parts(a.blocks)
    if a.settled:
        return check_settled(Run(a.run_folder))
    if a.before:
        return check_before(Run(a.run_folder), a.dispatch)
    if a.run_folder:
        run = Run(a.run_folder)
        asked, answer, name = run.input(a.dispatch), run.answer(a.dispatch), a.dispatch
    else:
        asked, answer, name = Asked(text_of(a.asked)), Answer(text_of(a.answer)), "the answer"
    if answer.status != "OK":
        return ["%s: status %s, so nothing was compared" % (name, answer.status or "missing")]
    found, want = faults(asked, answer)
    given = {b.id: b.text("verdict") for b in asked.blocks} if asked.kind == "compare" else {}
    said = "%d claims named, " % len(want) if asked.kind == "frames" else "%d asked, " % len(want)
    return ["%s: %s%d answered" % (name, said, len(answer.blocks))] + unread_input(asked) + lines_of(found) + \
        ([COLUMNS] if answer.blocks and not answer.own else []) + [fields_of(b, answer.own, given.get(b.id)) for b in answer.blocks] + [tally(ANSWERED, found)]


def check_before(run, ident):
    asked, found, lost = run.input(ident), [], set()
    if asked.kind == "derive":
        found += [("the batch", "unblind", "holds %s" % name) for name in asked.top if name not in BLIND_TOP + ("result_path",)]
        for b in asked.blocks:
            found += [(b.id, "unblind", "holds %s" % name) for name in list(b.fields) + [k for k, _ in b.strange] if name not in BLIND]
    m = DISPATCH.match(ident)
    if m and m.group(2):
        base = m.group(2).rpartition("_")[0]
        doubted, short, lost = [set.union(*sets) for sets in zip(*(run.earlier(m.group(1) + u, m.group(4)) for u in ({"", "_retry"} if m.group(2) == "_second" else {base})))]
        ought, why = (doubted, "a second opinion, and no comparison of its pass disputes it") if m.group(2) == "_second" else (short, "a retry, and its earlier answers lacked nothing")
        found += [(b.id, "round", why) for b in asked.blocks if b.id not in ought]
    return ["%s: %d asked" % (ident, len(asked.blocks) or len(asked.claims))] + unread_input(asked) + \
        ["earlier answers that could not be read, or not whole, %s" % told(sorted(lost))] * bool(lost) + lines_of(found) + [tally(("unblind", "round"), found)]


def check_settled(run):
    last, asked, found, unread, single = {}, set(), [], [], []
    for ident in run.made:
        m = DISPATCH.match(ident)
        if m and not m.group(2) and m.group(3) == "derive":
            ask = run.input(ident)
            asked |= {(m.group(1), m.group(4), b.id) for b in ask.blocks}
            unread += ["the input of %s:%d" % (ident, at + 1) for at, _ in ask.missed]
        elif not m and ident.startswith("p7-"):
            unread.append("the dispatch %s" % ident)
    where = os.path.join(run.folder, "scratch", "p7")
    names = sorted(os.listdir(where)) if os.path.isdir(where) else []
    for name in names:
        m = DISPATCH.match(name[:-5]) if name.endswith(".yaml") else None
        if not m:
            unread.append(name)
            continue
        entries, missed = blocks(text_of(os.path.join(where, name)).split("\n"), STATE)
        unread += ["%s:%d" % (name, at + 1) for at in sorted([at for at, _ in missed] + [at for b in entries for _, at in b.strange + b.twice])]
        rank = (UNITS.index(m.group(2)), m.group(3) == "compare", int(m.group(5)))
        for b in entries:
            key = (m.group(1), m.group(4), b.id)
            if key not in last or last[key][0] < rank:
                last[key] = (rank, b)
            if m.group(2).startswith("_second") and m.group(3) == "compare" or "first" in b.fields or "settled" in b.fields and b.text("outcome") != "unprovable":
                found += settled(run, b)
            elif "settled" in b.fields:
                single.append(b.id)  # *Retry once* settles so, and weighs no first answer
    for key in sorted(asked | set(last), key=lambda k: (k[0], k[1]) + number(k[2])):
        b = last[key][1] if key in last else None
        if b is None or b.text("outcome") not in OUTCOMES and b.text("next") != "not verified":
            found.append((key[2], "no-outcome", "no entry in the state files" if b is None else "its last entry gives %s" % (b.text("outcome") or "none")))
    aside = [k[2] for k, (_, b) in last.items() if b.text("outcome") not in OUTCOMES and b.text("next") == "not verified"]
    return ["%d asked about, %d with a last entry" % (len(asked), len(last))] + ["could not be read, %s" % told(unread)] * bool(unread) + \
        ["set down as not verified, %s" % named(aside)] * bool(aside) + \
        ["settled unprovable with no first answer named, so not compared, %s" % named(single)] * bool(single) + lines_of(found) + [tally(("no-outcome", "settling", "pair"), found)]


def settled(run, b):
    """What does not fit in one entry that a second opinion settled."""
    first, second, outcome = b.text("first"), b.text("blind"), b.text("outcome")
    if outcome in (None, "none") or b.text("next") in ("retry derive", "retry compare"):
        return []
    if not first or not re.fullmatch(r"[A-Za-z0-9._-]+", first) or first == "none":
        return [(b.id, "settling", "names no first blind answer")]
    held = next((x for x in Answer(text_of(os.path.join(run.folder, "blind", "results", first + ".md"))).blocks if x.id == b.id), None)
    one = held.text("own_verdict") if held else None
    if not one or not second or second == "none":
        return [(b.id, "settling", "the %s blind verdict could not be read" % ("second" if one else "first"))]
    if {one, second} == {"AMENDED", "REWRITTEN"}:
        return [(b.id, "pair", "blind %s, then %s, and the result %s: one verdict where both say the code has no such thing" % (one, second, outcome))]
    ought = ("contradict", "unprovable") if one == second else ("unprovable",)
    return [] if outcome in ought else [(b.id, "settling", "blind %s, then %s, and the result %s, not %s" % (one, second, outcome, " or ".join(ought)))]


def check_parts(paths):
    out, count, seen, files = [], 0, {}, []
    for path in paths:
        f = File(os.path.basename(path), text_of(path).encode("utf-8", "surrogateescape"))
        count += len(f.blocks)
        files.append(f)
        out += remarks([f])
        for b in f.blocks:
            seen.setdefault(b.id, []).append("%s:%d" % (f.name, b.first + 1))
            kept = [name for name, at in sorted(b.fields.items(), key=lambda i: i[1][0])]
            said = ["no %s" % name for name in lacks(b) + ["outcome"] * (not b.text("outcome"))]
            said += ["its fields stand in another order"] * (kept != [n for n in FIELDS if n in kept])
            said += ["%s reads %s" % (name, b.text(name) or "nothing") for name in ("verdict", "prior_verdict", "outcome", "altitude", "class")
                     if name in b.fields and b.text(name) not in (OUTCOMES if name == "outcome" else WORDS.get(name, VERDICTS))]
            out += ["[%s] at %s:%d: %s" % (b.id, f.name, b.first + 1, "; ".join(said))] * bool(said)
    out += ["[%s] stands %d times: %s" % (i, len(at), ", ".join(at)) for i, at in seen.items() if len(at) > 1]
    first, more = unseen(files, part=True)
    out += ["no block was read for these, though a higher number stands in the parts or a line outside the blocks names them, %s" % named(first, more)] * bool(more)
    return ["%d blocks, %d remarks" % (count, len(out))] + out


# ---- copying an entry, and putting edits in place

def cmd_entry(a):
    answer = Answer(text_of(a.answer))
    picked = answer.blocks
    if a.ids:
        ids = [ASKED.match(i).group(1) for i in a.ids]
        lost = [i for i in ids if sum(b.id == i for b in answer.blocks) != 1]
        if lost:
            raise NotRun("not in the answer, or more than once, %s" % named(lost))
        picked = [next(b for b in answer.blocks if b.id == i) for i in ids]
    if a.drop and (len(picked) != 1 or max(a.drop) > len(cited(picked[0]))):
        raise NotRun("--drop takes one finding, and positions its evidence has")
    left = set()

    def named_as(ident):
        if ident not in a.rename:
            left.add(ident)
        return a.rename.get(ident, ident)

    def new(text):  # each reference in brackets, whatever form the agent gave it
        return re.sub(r"\[?(?<![\w#])((?:CG|DG)#[1-9]\d*)(?!\d)\]?", lambda m: "[%s]" % named_as(m.group(1)), text) if a.rename else text
    out = []
    for b in picked:
        out += ["", "- id: [%s]" % named_as(b.id)]
        held = {OWN.get(name, name): b.raw(name) for name in b.fields if name not in ("id", "finding_id")}
        if not_blind(b) and (not a.fields or "notes" in a.fields):
            del held["notes"]
            print("findings: left out, the notes of [%s], which hold words of the conversation" % b.id, file=sys.stderr)
        for name in FIELDS[1:]:
            if name in held and (not a.fields or name in a.fields):
                lines = spelled(b, name, held[name], a.drop)
                out += lines if name == "claim" else [new(line) for line in lines]  # a claim quotes the requirement
    pairs = sorted(((number(old), number(ident)) for old, ident in a.rename.items()))
    fall = [q for p, q in zip(pairs, pairs[1:]) if p[0][0] == q[0][0] and p[1] > q[1]]
    if fall:
        print("findings: the new ids do not rise as the old ones do, so two may be swapped, %s" % told(["[%s#%d] as [%s#%d]" % (old + ident) for old, ident in fall]), file=sys.stderr)
    if a.rename and left:
        print("findings: no new id for, %s" % named(left), file=sys.stderr)
    if answer.missed:
        raise NotRun("the answer opens entries that could not be read, at line %s" % told([str(at + 1) for at, _ in answer.missed]))
    odd = ["%s of [%s]" % (key, b.id) for b in picked for key, _ in b.strange + b.twice]
    if odd:
        print("findings: left out, keys no answer has or that stand twice, %s" % told(odd), file=sys.stderr)
    first, count = unseen([answer], sorted({b.id[:2] for b in answer.blocks})) if not (answer.own or a.ids) else ([], 0)
    if count:
        print("findings: no entry was read for, %s" % named(first, count), file=sys.stderr)
    return out


def spelled(b, name, text, drop):
    """A field's lines as section 2.1 spells them: one space after a colon, the block's own indentation."""
    if name == "evidence":
        held = places(text)
        if any(p.unread for p in held):
            raise NotRun("place %d of the evidence of [%s] could not be read" % ([p.unread for p in held].index(True) + 1, b.id))
        out = ["  evidence:"]
        for n, p in enumerate(held, 1):
            if n not in drop:
                out += put_place(p, "    ")
        return out
    head, _, more = text.partition("\n")
    if re.fullmatch(BELOW, head.strip()) and name in ("notes", "control"):  # every other field is one line in a grounding file
        lines = more.split("\n")
        cut = min([len(line) - len(line.lstrip()) for line in lines if line.strip()] or [0])
        return ["  %s: |" % name] + [("    " + line[cut:]).rstrip() for line in lines]
    value = " ".join(re.sub(BELOW + r"(?:\s+|\Z)", "", text).split())
    return ["  %s: %s" % (name, value if name in ("claim", "control", "prerequisite", "notes") else plain(value) or "")]  # a word stands without quotes


def put_place(p, deep):
    if p.bare:
        return [deep + "- " + " ".join(p.note.split())]
    lines = ["path: %s" % p.path] * bool(p.path) + ["lines: [%s]" % ", ".join(map(str, p.lines))] * bool(p.lines) + \
        ["note: %s" % " ".join((p.note or "").split())] * bool(p.note)
    return [deep + ("- " if n == 0 else "  ") + line for n, line in enumerate(lines)]


def edited(f, b, part, whole):
    """[(first line, one after the last, the new lines, the field's place in the order)] of one staged edit; [] where all of it stands."""
    out, end = [], re.search(r"\r?\n?\Z", f.lines[b.first]).group(0) or "\n"
    for name in part.fields:
        if name == "id":
            continue
        order = FIELDS.index(name)
        if not part.raw(name).strip():
            if name in ("claim", "verdict", "evidence", "altitude", "horizon", "consumed_by", "outcome"):
                raise NotWritten("the staged %s of [%s] is empty" % (name, b.id))
            out += [(b.fields[name][0], b.fields[name][1] + 1, [], order)] if name in b.fields else []
            continue
        if name == "evidence" and name in b.fields and not whole:
            out += [(at, to, [line + end for line in lines], order) for at, to, lines in evidence_edits(f, b, places(part.raw(name)))]
            continue
        lines = [(" " * b.column + line[2:] if line.strip() else "") + end for line in spelled(part, name, part.raw(name), ())]
        if name in b.fields:
            first, last, _ = b.fields[name]
            if [line.rstrip("\r\n") for line in f.lines[first:last + 1]] != [line.rstrip("\r\n") for line in lines]:
                out.append((first, last + 1, lines, order))
        else:
            at = max(b.fields[n][1] for n in FIELDS[:order] if n in b.fields) + 1
            out.append((at, at, lines, order))
    return out


def evidence_edits(f, b, staged):
    """The edits that add or widen these places in the evidence a block holds."""
    held, out, first, last = cited(b), [], *b.fields["evidence"][:2]
    starts = [at for at in range(first + 1, last + 1) if re.match(r"\s*-(?:\s|\Z)", f.lines[at])]
    base = min((len(f.lines[at]) - len(f.lines[at].lstrip()) for at in starts), default=b.column + 2)
    starts = [at for at in starts if len(f.lines[at]) - len(f.lines[at].lstrip()) == base] + [last + 1]
    if any(p.unread for p in held + staged) or len(starts) != len(held) + 1:
        raise NotWritten("a place of the evidence of [%s] could not be read" % b.id)
    for p in staged:
        if any(p.same(q) and plain(p.note) == plain(q.note) for q in held):
            continue
        near = [n for n, q in enumerate(held) if p.path and q.path == p.path and (q.lines is None or p.lines is None or set(q.lines) & set(p.lines))]
        if not near:
            out.append((last + 1, last + 1, put_place(p, " " * base)))
            continue
        n, q = near[0], held[near[0]]
        if plain(p.note) != plain(q.note) or not q.lines or not p.lines or not set(q.lines) <= set(p.lines):
            raise NotWritten("a staged place of [%s], %s, shares a line with one on file and is not that one widened" % (b.id, p.path))
        out.append((starts[n], starts[n + 1], put_place(p, " " * base)))
    return out


def unfit_edit(b, part):
    """Why these staged fields do not belong in this block, or None: a sign that they were meant for another, or would lose a line."""
    for name in ("verdict", "prior_verdict", "outcome", "altitude", "class"):
        words = OUTCOMES if name == "outcome" else WORDS.get(name, VERDICTS)
        if name == "prior_verdict":  # an older release's verdict, where the block holds one, is what goes in here, and never SUPERSEDED
            words = (set(VERDICTS) | ({b.text("verdict")} if not retired(b) else set())) - {"SUPERSEDED"}
        if part.raw(name).strip() and part.text(name) not in words:
            return "the staged %s reads %s, which is no word of its set" % (name, part.text(name))
    if "claim" in part.fields and part.text("claim") != b.text("claim"):
        return "the staged claim is another than the one on file"
    if part.text("verdict") == "SUPERSEDED" and retired(b):
        return "it is superseded already"
    if part.text("verdict") == "SUPERSEDED" and part.text("prior_verdict") != b.text("verdict"):
        return "the staged prior_verdict reads %s, and the verdict on file %s" % (part.text("prior_verdict") or "nothing", b.text("verdict"))
    if "outcome" not in part.fields and dropped(b, part):
        return "the staged notes leave out a line that stands on file, and no outcome is staged with them: %s" % told(dropped(b, part))
    return None


def retired(b):
    """Whether a block reads SUPERSEDED, in whatever case and with whatever a hand put behind it, as list counts it."""
    return word(b, "verdict").upper() == "SUPERSEDED"


def dropped(b, part):
    """The lines of a block's notes on file that the staged ones, where there are any, do not hold."""
    def lines(block):
        return [" ".join(line.split()) for line in re.sub(BELOW, "", block.raw("notes")).split("\n") if line.strip()]
    return [line for line in lines(b) if line not in lines(part)] if "notes" in part.fields else []


def cmd_set(a):
    with alone_in(os.path.dirname(a.file) or "."):
        return put(a)


def put(a):
    for path in (a.file, os.path.dirname(a.file) or "."):
        if os.path.islink(path):
            raise NotWritten("%s is a symbolic link, and nothing is written through one" % os.path.basename(path))
    data, part = read(a.file), File("the staged edits", text_of(a.source).encode("utf-8", "surrogateescape"))
    if data is None:
        raise NotRun("%s is not there" % os.path.basename(a.file))
    f = File(os.path.basename(a.file), data)
    if remarks([part]) or not part.blocks:
        raise NotWritten("; ".join(remarks([part])) or "there is no staged edit")
    edits, changed, stood, wrong, renoted = [], [], [], [], []
    for p in part.blocks:
        found = [b for b in f.blocks if b.id == p.id]
        if len(found) != 1 or sum(q.id == p.id for q in part.blocks) != 1:
            raise NotWritten("[%s] is on file %d times, and staged %d times" % (p.id, len(found), sum(q.id == p.id for q in part.blocks)))
        new = edited(f, found[0], p, a.whole_evidence)
        said = new and unfit_edit(found[0], p)
        wrong += ["[%s]: %s" % (p.id, said)] * bool(said)
        renoted += [p.id] * bool(dropped(found[0], p))
        (changed if new else stood).append(p.id)
        edits += new
    if wrong:
        raise NotWritten("; ".join(wrong[:MOST]) + " and %d more" % (len(wrong) - MOST) * (len(wrong) > MOST))
    lines = list(f.lines)
    if lines and edits and not lines[-1].endswith("\n"):
        lines[-1] += "\r\n" if lines[0].endswith("\r\n") else "\n"
    for first, to, new, _ in sorted(edits, key=lambda e: (e[0], e[3]), reverse=True):
        lines[first:to] = new
    if lines and edits and not f.lines[-1].endswith("\n"):
        lines[-1] = lines[-1].rstrip("\r\n")
    if edits:
        again = File(f.name, "".join(lines).encode("utf-8", "surrogateescape"))
        if standing(again, changed) != standing(f, changed) or outside(again) != outside(f) or [b.id for b in again.blocks] != [b.id for b in f.blocks]:
            raise NotWritten("something beside the staged fields would change")
        replace([(a.file, data, lines)])
    return ["changed, %s" % named(changed) if changed else "changed, none"] + ["as staged already, %s" % named(stood)] * bool(stood) + \
        ["notes on file replaced by those of the staged outcome, %s" % named(renoted)] * bool(renoted)


def outside(f):
    """The lines of a file that stand in no block."""
    inside = {at for b in f.blocks for at in range(b.first, b.last + 1)}
    return [line for at, line in enumerate(f.lines) if at not in inside]


def main(argv):
    if argv == ["--selftest"]:
        return selftest()

    def identity(text):
        if not ASKED.match(text):
            raise argparse.ArgumentTypeError("%r is no finding's id" % text)
        return text

    def requirement(text):
        if not REQUIREMENT.fullmatch(text):
            raise argparse.ArgumentTypeError("%r is no requirement's id" % text)
        return text

    parser = argparse.ArgumentParser(prog="findings.py", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("list")
    p.add_argument("--requirement", action="append", default=[], type=requirement)
    p.add_argument("--verdict", action="append", default=[], choices=VERDICTS)
    p.add_argument("--altitude", choices=ALTITUDES)
    p.add_argument("--class", dest="kind", choices=("1", "2", "3", "4"))
    p.add_argument("--commit")
    p.add_argument("--unused", action="store_true")
    p.add_argument("--all", action="store_true")
    p.set_defaults(run_it=cmd_list)
    p = sub.add_parser("show")
    p.add_argument("ids", nargs="+", type=identity)
    p.set_defaults(run_it=cmd_show)
    p = sub.add_parser("mark")
    p.add_argument("--by", required=True, choices=DOCUMENTS)
    p.add_argument("ids", nargs="+", type=identity)
    p.set_defaults(run_it=cmd_mark)
    for name, p in sub.choices.items():
        p.add_argument("--dir", required=True)
        if name != "mark":
            p.add_argument("--run")

    def renames(text):
        pairs = [re.fullmatch(r"\[?((?:CG|DG)#[1-9]\d*)\]?=\[?((?:CG|DG)#[1-9]\d*)\]?", pair) for pair in text.split(",")]
        if not all(pairs):
            raise argparse.ArgumentTypeError("%r is no list of <id>=<id>" % text)
        return [p.groups() for p in pairs]

    def record_fields(text):
        if not set(text.split(",")) <= set(FIELDS):
            raise argparse.ArgumentTypeError("%r names a field no finding has" % text)
        return text.split(",")
    p = sub.add_parser("check")
    p.add_argument("--run", dest="run_folder")
    p.add_argument("--before", action="store_true")
    p.add_argument("--settled", action="store_true")
    p.add_argument("--asked")
    p.add_argument("--answer")
    p.add_argument("--blocks", nargs="+")
    p.add_argument("dispatch", nargs="?")
    p.set_defaults(run_it=cmd_check)
    p = sub.add_parser("entry")
    p.add_argument("--answer", required=True)
    p.add_argument("--fields", type=record_fields, default=[])
    p.add_argument("--drop", type=lambda text: [int(n) for n in text.split(",")], default=[])
    p.add_argument("--rename", type=renames, action="append", default=[])
    p.add_argument("ids", nargs="*", type=identity)
    p.set_defaults(run_it=cmd_entry)
    p = sub.add_parser("set")
    p.add_argument("--file", required=True)
    p.add_argument("--from", dest="source", required=True)
    p.add_argument("--whole-evidence", action="store_true")
    p.set_defaults(run_it=cmd_set)
    try:
        args = parser.parse_args(argv)
        if args.command == "check":
            shape = (bool(args.run_folder), bool(args.dispatch), args.before, args.settled, bool(args.asked and args.answer), bool(args.asked or args.answer), bool(args.blocks))
            if shape not in ((True, True, False, False, False, False, False), (True, True, True, False, False, False, False), (True, False, False, True, False, False, False),
                             (False, False, False, False, True, True, False), (False, False, False, False, False, False, True)):
                parser.error("check takes --run with a dispatch, --run with --settled, --asked with --answer, or --blocks")
        if args.command == "entry":
            pairs = {pair for pairs in args.rename for pair in pairs}
            args.rename = dict(pairs)
            if len(args.rename) != len(pairs) or len(set(args.rename.values())) != len(pairs):
                parser.error("--rename gives one finding two new ids, or two findings one")
    except SystemExit as e:
        return 2 if e.code else 0
    try:
        out = "\n".join(args.run_it(args)) + "\n"
        sys.stdout.flush()
        sys.stdout.buffer.write(out.encode("utf-8", "surrogateescape"))
    except NotRun as e:
        print("findings: not run (%s)" % e, file=sys.stderr)
        return 2
    except NotWritten as e:
        print("findings: not written (%s)" % e, file=sys.stderr)
        return 3
    except OSError as e:
        print("findings: not run (%s)" % (e.strerror or type(e).__name__), file=sys.stderr)
        return 2
    return 0


# ---- self-test ----

SHA = "4f1c9ab0d2e7c35a91b8f6e04c2d7a5b9e13f860"
EXPORT = "[AC#1] \u2014 the nightly export runs at 02:00 UTC"


def _block(ident, claim=EXPORT, pad="", quote="", drop=(), **more):
    """A finding's block as section 2.1 spells it, one field after another, or as an older file or a hand did."""
    has = {"claim": claim, "verdict": "CONFIRMED", "evidence": "", "altitude": "product", "horizon": "current", "consumed_by": "none", "outcome": "agree"}
    has.update({"commit": SHA} if ident.startswith("CG") else {"class": "2"})
    has.update(more)
    lines = ["- id: %s%s[%s]%s" % (pad, quote, ident, quote)]
    for f in FIELDS[1:]:
        if f in has and f not in drop:
            lines.append(("  %s: %s%s" % (f, pad, has[f])).rstrip())
            if f == "evidence":
                lines += ["    - path: jobs/export.py", "      lines: [88]", "      note: it says: at two, see # 4 and [CG#9]"]
    return "\n".join(lines) + "\n"


def _tree(tmp, code=None, design=None, baselines=None, end="\n"):
    os.makedirs(os.path.join(tmp, "grounding"), exist_ok=True)
    for name, text in zip(FILES + (BASELINES,), (code, design, baselines)):
        if text is not None:
            if isinstance(text, list):
                text = "---\nupstreams:\n  - path: prd.md\n---\n\n# Grounding\n\n" + "\n".join(text)
            with open(os.path.join(tmp, name), "wb") as fh:
                fh.write(text.replace("\n", end).encode("utf-8", "surrogateescape"))
    return tmp


def _get(tmp, name=FILES[0]):
    with open(os.path.join(tmp, name), "rb") as fh:
        return fh.read()


def _call(*argv):
    out, err = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", errors="surrogateescape"), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
        out.flush()
    return code, out.buffer.getvalue().decode("utf-8", "surrogateescape").split("\n")[:-1], err.getvalue()


def _list(tmp, *argv):
    code, out, err = _call("list", "--dir", tmp, *argv)
    assert code == 0 and not err, (code, out, err)
    return out


def _ids(out):
    return [line.split()[0] for line in out if re.match(r"(?:CG|DG)#\d+ ", line)]


def _said(out):
    """The lines between the first one, with the counts, and the rows."""
    return out[1:out.index(COLUMNS) if COLUMNS in out else None]


def case_list_orders_by_requirement_and_counts(tmp):
    _tree(tmp, [_block("CG#3", "[AC#10] \u2014 a"), _block("CG#1", "[AC#2] \u2014 b"), _block("CG#2", "[AC#2] \u2014 c", verdict="SUPERSEDED", prior_verdict="AMENDED"), _block("CG#4", "the checkout is clean")],
          [_block("DG#1", "none \u2014 frame-only: Sort by", **{"class": "1"}), _block("DG#2", "[AC#2] \u2014 b", consumed_by="[PRD, ARD]", cites="[CG#1]", commit=SHA, **{"class": "4"})])
    out = _list(tmp)
    assert out == ["5 shown, 5 live, 6 on file", "the claim opens with no requirement's id, 1: [CG#4]", COLUMNS, "CG#1 AC#2 CONFIRMED agree product current none - 4f1c9ab", "DG#2 AC#2 CONFIRMED agree product current PRD,ARD 4 4f1c9ab",
                   "CG#3 AC#10 CONFIRMED agree product current none - 4f1c9ab", "CG#4 - CONFIRMED agree product current none - 4f1c9ab",
                   "DG#1 frame-only CONFIRMED agree product current none 1 -"], out
    assert _ids(_list(tmp, "--all")) == ["CG#1", "CG#2", "DG#2", "CG#3", "CG#4", "DG#1"]


def case_list_filters(tmp):
    _tree(tmp, [_block("CG#1", "[AC#1] \u2014 a", altitude="architecture"), _block("CG#2", "[AC#1], [AC#7] \u2014 see [FR#3]", verdict="AMENDED"),
                _block("CG#3", '"[FR#3] \u2014 c"', commit="a" * 40, consumed_by="PRD")], [_block("DG#1", "[FR#3] \u2014 c")])
    for argv, want in ((("--requirement", "[AC#1]"), ["CG#1", "CG#2"]), (("--requirement", "AC#7"), ["CG#2"]), (("--requirement", "FR#3"), ["CG#3", "DG#1"]),
                       (("--requirement", "AC#7", "--requirement", "FR#3"), ["CG#2", "CG#3", "DG#1"]), (("--verdict", "AMENDED"), ["CG#2"]),
                       (("--altitude", "architecture"), ["CG#1"]), (("--class", "2"), ["DG#1"]), (("--commit", "aaaa"), ["CG#3"]),
                       (("--unused",), ["CG#1", "CG#2", "DG#1"]), (("--requirement", "AC#99"), [])):
        out = _list(tmp, *argv)
        assert _ids(out) == want and out[0] == "%d shown, 4 live, 4 on file" % len(want), (argv, out)


def case_aligned_keys_quoted_ids_and_any_text_are_read(tmp):
    text = "|\n    it says: own words, # 4, {a: b}\n    - id: [CG#99]\n    verdict: AMENDED, he says\n\n    after an empty line"
    _tree(tmp, [_block("CG#1", pad="     "), _block("CG#2", quote='"', notes=text), _block("CG#3", quote="'"), "".join("   " + line + "\n" for line in _block("CG#4").splitlines()),
                "## Next\n\n- id: none of ours\n  verdict: AMENDED\n"])
    out = _list(tmp)
    assert _ids(out) == ["CG#1", "CG#2", "CG#3", "CG#4"] and out[0] == "4 shown, 4 live, 4 on file", out
    assert len(out) == 1 + 2 + 1 + 4 and re.fullmatch(r"opens a finding, and was taken for text of another, 1: grounding/code-grounding\.md:\d+ in \[CG#2\]", _said(out)[-1]), "the quoted line: %r" % out


def case_a_finding_that_cannot_be_read_is_named(tmp):
    _tree(tmp, [_block("CG#1"), "- verdict: AMENDED\n  id: [CG#2]\n", "- id: [CG#3] and [CG#4]\n  verdict: AMENDED\n"], [])
    out = _list(tmp)
    lines = _get(tmp).decode().split("\n")
    assert _ids(out) == ["CG#1"], out
    at = ["grounding/code-grounding.md:%d" % (n + 1) for n, line in enumerate(lines) if "[CG#2]" in line or "[CG#3]" in line]
    assert _said(out)[-1] == "opens a finding that could not be read, 2: %s" % ", ".join(at), out


def case_what_is_missing_and_what_does_not_apply_are_two_things(tmp):
    _tree(tmp, [_block("CG#1", drop=("consumed_by", "commit")), _block("CG#2", drop=("outcome",)), _block("CG#3"), _block("CG#5", horizon="will-change")],
          [_block("DG#1", drop=("class",)), _block("DG#2", **{"class": "4"})])
    out = _list(tmp)
    assert "CG#1 AC#1 CONFIRMED agree product current ? - ?" in out and "CG#2 AC#1 CONFIRMED no-outcome product current none - 4f1c9ab" in out, out
    said = _said(out)
    assert said == ["no commit, 2: [CG#1], [DG#2]", "no class, 1: [DG#1]", "no cites, 1: [DG#2]", "no prerequisite, 1: [CG#5]", "no consumed_by, 1: [CG#1]",
                    "no block was read for these, though a higher number is on file or a line outside the blocks names them, 1: [CG#4]"], said
    _tree(tmp, [_block("CG#%d" % n, drop=("altitude",)) for n in range(1, 26)], [])
    said = _said(_list(tmp))
    assert len(said) == 1 and said[0].startswith("no altitude, 25: [CG#1], ") and said[0].endswith("[CG#20] and 5 more"), said


def case_a_key_no_finding_has_is_named_and_not_read_into_the_line_above(tmp):
    _tree(tmp, [_block("CG#1", altitude="product\n  reviewed_by: somebody\n    and more of it"), _block("CG#2", verdict="CONFIRMED\n  verdict: AMENDED")])
    out = _list(tmp)
    assert "CG#1 AC#1 CONFIRMED agree product current none - 4f1c9ab" in out and "CG#2 AC#1 CONFIRMED agree product current none - 4f1c9ab" in out, out
    assert [re.sub(r":\d+$", "", line) for line in _said(out)[1:]] == ["holds reviewed_by, which no finding has, 1: [CG#1] at grounding/code-grounding.md",
                                                                         "holds verdict twice, the first is read, 1: [CG#2] at grounding/code-grounding.md"], out


def case_nothing_on_file_is_passed_over_in_silence(tmp):
    _tree(tmp, [_block("CG#1", ">-\n    [AC#4] \u2014 on the line below"), _block("CG#2", "[US#3]; [AC#4] \u2014 two"), _block("CG#3", "**[AC#4]** \u2014 bold"),
                "* id: [CG#4]\n  claim: [AC#4]\n", _block("CG#5", "[FR#1] \u2014 see [AC#40]", verdict="AMENDED, he says"), _block("CG#6", "baseline integrity: `shop` is pinned"),
                _block("CG#7", verdict="SUPERSEDED # by hand")], "# Findings\n\n| [DG#1] | [AC#4] | AMENDED |\n")
    out = _list(tmp, "--requirement", "AC#4")
    assert _ids(out) == ["CG#1"] and _said(out) == [
        "left out, no id of a requirement to compare, 1: [CG#3]", "left out, since the claim opens with another requirement and names one of these further on, 1: [CG#2]",
        "no block was read for these, though a higher number is on file or a line outside the blocks names them, 2: [CG#4], [DG#1]", "names findings and holds no block of one, so read it, 1: grounding/design-grounding.md"], out
    out = _list(tmp)
    assert out[0] == "5 shown, 5 live, 6 on file" and "the claim opens with no requirement's id, 1: [CG#3]" in out and "verdict reads no word of its set, 1: [CG#5]" in out, out
    _tree(tmp, [_block("CG#1"), _block("CG#30000000000000000000000000"), "### [CG#30000000000000000000000001]\n"], [])
    said = _said(_list(tmp))
    assert len(said) == 1 and "30000000000000000000000001" not in said[0] and "29999999999999999999999999: [CG#2], " in said[0] and said[0].endswith("[CG#21] and 29999999999999999999999979 more"), said
    _tree(tmp, [_block("CG#1"), "### [CG#2]\n\n[AC#4], AMENDED\n"], [])
    assert _said(_list(tmp)) == ["no block was read for these, though a higher number is on file or a line outside the blocks names them, 1: [CG#2]"], _list(tmp)
    for last in ("* id: CG#2\n", "### CG#2\n", "- id: `CG#2`\n", "- id: [CG-2]\n", "  * id: [CG#2]\n    verdict: AMENDED\n", "  - finding: [CG#2]\n"):
        _tree(tmp, _block("CG#1") + last, "")
        assert any(line.startswith("no block was read for these") and line.endswith(", 1: [CG#2]") for line in _said(_list(tmp))), (last, _list(tmp))


def case_unused_leaves_the_baseline_findings_out_and_says_so(tmp):
    _tree(tmp, [_block("CG#1", "the checkout is clean at its pin"), _block("CG#2"), _block("CG#3", consumed_by="[ARD]")], None,
          "# Baselines\n\n- repo: shop\n  commit: %s\n  finding: [CG#1]\n" % SHA)
    out = _list(tmp, "--unused")
    assert _ids(out) == ["CG#2"] and "left out, baseline findings, which no document uses, 1: [CG#1]" in out, out
    assert _ids(_list(tmp)) == ["CG#2", "CG#3", "CG#1"] and "grounding/design-grounding.md is not there" in out, out


def case_a_filter_names_what_it_could_not_compare(tmp):
    _tree(tmp, [_block("CG#1", drop=("altitude",)), _block("CG#2"), _block("CG#3", drop=("consumed_by",)), _block("CG#4", altitude="architecture")], [_block("DG#1", drop=("class",))])
    out = _list(tmp, "--altitude", "product", "--unused")
    assert _ids(out) == ["CG#2", "DG#1"] and _said(out) == ["left out, no altitude to compare, 1: [CG#1]", "left out, no consumed_by to compare, 1: [CG#3]", "no class, 1: [DG#1]"], out
    out = _list(tmp, "--class", "2")
    assert _ids(out) == [] and _said(out)[-1] == "left out, no class to compare, 1: [DG#1]", out
    _tree(tmp, [_block("CG#1", verdict="confirmed"), _block("CG#2", "the export runs at night"), _block("CG#3", "the checkout is clean"), _block("CG#4", consumed_by="the PRD")],
          [_block("DG#1", "none \u2014 frame-only: Sort by", **{"class": "1"})], "- finding: [CG#3]\n")
    out = _list(tmp, "--verdict", "CONFIRMED", "--requirement", "AC#1", "--unused")
    assert _ids(out) == [] and out[-3:] == ["left out, no id of a requirement to compare, 1: [CG#2]", "left out, no verdict to compare, 1: [CG#1]",
                                            "left out, no consumed_by to compare, 1: [CG#4]"], out


def case_no_finding_and_no_folder(tmp):
    out = _list(tmp)
    assert out == ["0 shown, 0 live, 0 on file"] + ["%s is not there" % n for n in FILES], out
    code, out, err = _call("list", "--dir", os.path.join(tmp, "absent"))
    assert (code, out, err) == (2, [], "findings: not run (the folder is not there)\n"), (code, out, err)
    for argv in ((), ("list",), ("list", "--dir", tmp, "--requirement", "7"), ("show", "--dir", tmp), ("show", "--dir", tmp, "AC#1"), ("mark", "--dir", tmp, "--by", "Epic", "CG#1")):
        assert _call(*argv)[0] == 2, argv


def case_while_a_run_writes_its_copies_are_read(tmp):
    folder, run = os.path.join(tmp, "prd"), os.path.join(tmp, "run")
    _tree(folder, [_block("CG#1"), _block("CG#2")], [])
    os.makedirs(os.path.join(run, "scratch", "p8-before"))
    with open(os.path.join(run, "scratch", "p8-before", "code-grounding.md"), "w", encoding="utf-8") as fh:
        fh.write(_block("CG#1"))
    for state, ids in ((None, ["CG#1", "CG#2"]), ("started", ["CG#1"]), ("done", ["CG#1", "CG#2"])):
        with open(os.path.join(run, "run.json"), "w", encoding="utf-8") as fh:
            json.dump({"effects": {"p8-write": {"state": state}} if state else {}}, fh)
        out = _list(folder, "--run", run)
        assert _ids(out) == ids and (COPIES in out) == (state == "started"), (state, out)
    os.remove(os.path.join(run, "run.json"))
    assert _call("list", "--dir", folder, "--run", run)[0] == 2


def case_show_prints_a_block_as_it_stands(tmp):
    text = _block("CG#2", notes="|\n    two\n\n    three", pad="  ")
    _tree(tmp, [_block("CG#1"), text, _block("CG#3")], [])
    code, out, err = _call("show", "--dir", tmp, "[CG#2]", "CG#2")
    assert code == 0 and out == ["grounding/code-grounding.md:%d" % (_get(tmp).decode().split("\n").index("- id:   [CG#2]") + 1)] + text.rstrip("\n").split("\n"), (out, err)
    code, out, err = _call("show", "--dir", tmp, "CG#1", "CG#9")
    assert (code, out, err) == (2, [], "findings: not run (on file nowhere, 1: [CG#9])\n"), (code, out, err)


def case_mark_changes_that_line_alone(tmp):
    for end in ("\n", "\r\n"):
        _tree(tmp, [_block("CG#1"), _block("CG#2", consumed_by="ARD", pad="   "), _block("CG#3", consumed_by="[PRD]"), _block("CG#4", consumed_by='["specification", ARD]')],
              [_block("DG#1", notes="a byte that is no text: \udcff")], end=end)
        code, design = _get(tmp), _get(tmp, FILES[1])
        rc, out, err = _call("mark", "--dir", tmp, "--by", "PRD", "CG#4", "[CG#1]", "CG#2", "CG#3", "DG#1")
        assert (rc, out) == (0, ["marked PRD, 4: [CG#1], [CG#2], [CG#4], [DG#1]", "held it already, 1: [CG#3]"]), (rc, out, err)
        was, now = code.decode().split(end), _get(tmp).decode().split(end)
        assert len(was) == len(now) and [(a, b) for a, b in zip(was, now) if a != b] == [
            ("  consumed_by: none", "  consumed_by: [PRD]"), ("  consumed_by:    ARD", "  consumed_by: [PRD, ARD]"),
            ('  consumed_by: ["specification", ARD]', "  consumed_by: [PRD, ARD, specification]")], now
        assert _get(tmp, FILES[1]) == design.replace(b"consumed_by: none", b"consumed_by: [PRD]") and b"\xff" in design
        rc, out, err = _call("mark", "--dir", tmp, "--by", "PRD", "CG#1")
        assert (rc, out) == (0, ["marked PRD, none", "held it already, 1: [CG#1]"]), out


def case_mark_puts_the_line_in_where_an_older_block_has_none(tmp):
    _tree(tmp, [_block("CG#1", drop=("consumed_by",)), _block("CG#2", drop=("consumed_by",), notes="last").rstrip("\n")], [])
    before = _get(tmp).decode().split("\n")
    assert _call("mark", "--dir", tmp, "--by", "ARD", "CG#1", "CG#2")[0] == 0
    after, new = _get(tmp).decode().split("\n"), "  consumed_by: [ARD]"
    assert [line for line in after if line != new] == before and after.count(new) == 2, after
    assert all(after[i - 1].startswith("  horizon") and after[i + 1].startswith("  outcome") for i, line in enumerate(after) if line == new), after


def case_mark_marks_all_or_none(tmp):
    _tree(tmp, [_block("CG#1"), _block("CG#2", drop=("outcome",)), _block("CG#3", "the checkout is clean"), _block("CG#4", consumed_by="the PRD team"), _block("CG#5"), _block("CG#5")],
          [], "- finding: [CG#3]\n")
    before = _get(tmp)
    code, out, err = _call("mark", "--dir", tmp, "--by", "PRD", "CG#1", "CG#9", "CG#4", "CG#3", "CG#8")
    assert code == 3 and _get(tmp) == before and err == ("findings: not written (on file nowhere, 2: [CG#8], [CG#9]; its consumed_by reads neither none nor a list of PRD, ARD and "
                                                         "specification, 1: [CG#4]; a baseline finding, which no document uses, 1: [CG#3])\n"), err
    for i, want in (("CG#2", "has no outcome"), ("CG#3", "a baseline finding"), ("CG#4", "reads neither none"), ("CG#5", "on file 2 times"), ("CG#9", "on file nowhere")):
        code, out, err = _call("mark", "--dir", tmp, "--by", "PRD", "CG#1", i)
        assert code == 3 and not out and want in err and err.startswith("findings: not written (") and _get(tmp) == before, (i, code, out, err)
    assert sorted(os.listdir(os.path.join(tmp, "grounding"))) == ["baselines.md", "code-grounding.md", "design-grounding.md"], "a temporary file left"


def case_mark_refuses_what_is_no_live_evidence_and_what_is_read_only(tmp):
    for more, want in (({"verdict": "SUPERSEDED", "prior_verdict": "AMENDED"}, "(superseded, 1"), ({"verdict": "SUPERSEDED # x"}, "(superseded, 1"), ({"outcome": "null"}, "its outcome is no word"),
                       ({"verdict": "AMENDED, he says"}, "its verdict is no word"),
                       ({"claim": "Baseline integrity: `shop` is pinned"}, "a baseline finding"), ({"consumed_by": "none\n  consumed_by: ARD"}, "consumed_by twice")):
        _tree(tmp, [_block("CG#1", **more)], [])
        before = _get(tmp)
        code, out, err = _call("mark", "--dir", tmp, "--by", "PRD", "CG#1")
        assert code == 3 and want in err and _get(tmp) == before, (more, code, out, err)
    _tree(tmp, [_block("CG#1")], [_block("DG#1")])
    os.chmod(os.path.join(tmp, FILES[1]), 0o444)
    before = _get(tmp)
    if not os.access(os.path.join(tmp, FILES[1]), os.W_OK):  # root writes anywhere
        code, out, err = _call("mark", "--dir", tmp, "--by", "PRD", "CG#1", "DG#1")
        assert code == 3 and "design-grounding.md is read-only" in err and _get(tmp) == before and len(os.listdir(os.path.join(tmp, "grounding"))) == 2, (code, err)


def case_a_change_to_one_file_leaves_both_and_two_marks_at_once_both_stand(tmp):
    global read
    _tree(tmp, [_block("CG#%d" % n) for n in range(1, 9)], [_block("DG#1")])
    before, real, seen = _get(tmp), read, []

    def moved(path):
        if path.endswith("design-grounding.md") and seen.append(path) is None and len(seen) == 2:
            with open(path, "ab") as fh:
                fh.write(b"\nmore\n")
        return real(path)
    read = moved
    try:
        code, out, err = _call("mark", "--dir", tmp, "--by", "PRD", "CG#1", "DG#1")
    finally:
        read = real
    assert code == 3 and "design-grounding.md changed" in err and _get(tmp) == before, (code, out, err)
    runs = [subprocess.Popen([sys.executable, "-I", "-B", os.path.abspath(__file__), "mark", "--dir", tmp, "--by", "PRD", "CG#%d" % n], stdout=subprocess.DEVNULL) for n in range(1, 9)]
    assert [p.wait() for p in runs] == [0] * 8 and _get(tmp).count(b"consumed_by: [PRD]") == 8, _get(tmp).decode()


def case_mark_writes_through_no_link_and_over_no_change(tmp):
    folder, real = os.path.join(tmp, "a"), os.path.join(tmp, "b")
    _tree(real, [_block("CG#1")], [])
    os.makedirs(folder)
    os.symlink(os.path.join(real, "grounding"), os.path.join(folder, "grounding"))
    before = _get(real)
    code, out, err = _call("mark", "--dir", folder, "--by", "PRD", "CG#1")
    assert code == 3 and "symbolic link" in err and _get(real) == before, (code, err)
    f = File(FILES[0], before)
    with open(os.path.join(real, FILES[0]), "ab") as fh:
        fh.write(b"\nmore\n")
    try:
        replace([(os.path.join(real, FILES[0]), f.data, marked(f, f.blocks, "PRD")[0])])
    except NotWritten as e:
        assert "changed while this worked" in str(e)
    else:
        raise AssertionError("a change made meanwhile was written over")
    assert _get(real) == before + b"\nmore\n" and len(os.listdir(os.path.join(real, "grounding"))) == 2


def case_a_large_file_is_read_and_put_together_again(tmp):
    words = "it says: at two, see # 4; - id: [CG#9] {a: b} 'x' \"y\" verdict: AMENDED".split()
    text = [_block("CG#%d" % n, "[AC#%d] \u2014 %s" % (n % 90 + 1, " ".join(words[n % 5:])), pad="    " * (n % 3 == 0), quote='"' * (n % 4 == 0),
                   notes="|\n    " + " ".join(words * (n % 9 + 1)), verdict=VERDICTS[n % 5]) for n in range(1, 1201)]
    _tree(tmp, text, [])
    f = File(FILES[0], _get(tmp))
    assert [b.id for b in f.blocks] == ["CG#%d" % n for n in range(1, 1201)] and not f.missed
    assert "".join(f.lines).encode("utf-8", "surrogateescape") == f.data
    assert all(b.text("verdict") == VERDICTS[n % 5] and requirements(b) == ["AC#%d" % (n % 90 + 1)] and not b.strange and not lacks(b) for n, b in enumerate(f.blocks, 1))


# ---- of step two: made-up inputs, answers and a run folder

GUARD = (("src/order.py", (41,), "the send button is off while the order has no line"),)
WIDE = GUARD + (("src/order.py", (90, 91), "a guard: see # 4"),)


def _derive_ask(ids, *more):
    return "mode: derive\nrepo_path:     /r/shop\nfindings:\n" + "".join("  - id:        %s\n    claim:     [AC#1] \u2014 an order needs a line\n    commit:    %s\n%s" % (i, SHA, "".join("    %s\n" % m for m in more)) for i in ids) + \
        "Write no file but the one at result_path, where you are given one.\n"


def _derived(ident, verdict="CONFIRMED", held=GUARD, control=None, style=0, notes=None, status="OK"):
    """A blind entry, in one of the spellings agents have used."""
    deep, q, pad = " " * (style % 3 * 2), '"' * (style % 2), "   " * (style % 2)
    out = ["%s- finding_id: %s%s%s" % (deep, q, ident, q), "%s  status: %s%s" % (deep, pad, status)]
    if verdict:
        out.append("%s  own_verdict: %s%s%s%s" % (deep, pad, q, verdict, q))
    out.append("%s  own_evidence:%s" % (deep, "" if held else " []"))
    for path, lines, note in held:
        if style % 4 == 3:
            out.append("%s    - {path: %s, lines: [%s], note: \"%s\"}" % (deep, path, ", ".join(map(str, lines)), note))
        elif style % 4 == 2:
            out += ["%s    - path: '%s'" % (deep, path), "%s      lines:" % deep] + ["%s        - %d" % (deep, n) for n in lines] + ["%s      note: %s" % (deep, note)]
        else:
            out += ["%s    - path:%s %s" % (deep, pad, path), "%s      lines: [%s]" % (deep, ", ".join(map(str, lines))), "%s      note: %s" % (deep, note)]
    if control:
        out.append("%s  own_control: %s" % (deep, control))
    return "\n".join(out + ["%s  notes: |" % deep, "%s    %s" % (deep, notes or "own_verdict: as I read it")]) + "\n"


def _answer(entries, status="OK", mode="derive"):
    return "mode: %s\nstatus: %s\nfindings:\n%s" % (mode, status, "".join(entries))


def _compare_ask(derived, verdict="CONFIRMED"):
    out = "mode: compare\nrepo_path: /r/shop\nfindings:\n"
    for ident, entry in derived.items():
        out += "  - id: %s\n    claim: [AC#1] \u2014 an order needs a line\n    commit: %s\n    verdict: %s\n    evidence:\n      - path: src/order.py\n        lines: [41]\n    derived:\n%s" % (
            ident, SHA, verdict, "".join("      %s\n" % line for line in entry.rstrip("\n").split("\n")))
    return out + "Return blind_false_evidence on every finding that returns an outcome.\n"


def _compared(ident, outcome="agree", false="[]", disputed="false", status="OK", control="not-owed", **more):
    head, tail = _derived(ident, status=status, **more).split("  notes: |")
    return head.replace("status: %s\n" % status, "status: %s\n    outcome: %s\n" % (status, outcome) if outcome else "status: %s\n" % status, 1).replace("\n    outcome", "\n  outcome") + \
        "  control_outcome: %s\n  blind_disputed: %s\n  blind_false_evidence: %s\n  notes: |%s" % (control, disputed, false, tail)


def _folder(tmp, **made):
    """A run folder holding these dispatches, {id with _ for -: (input, answer or None)}."""
    held = {}
    for ident, (asked, answer) in made.items():
        ident = ident.replace("__", "-")
        area = "blind" if "-derive-" in ident else "main"
        rel = "%s/results/%s.md" % (area, "%012x" % (len(held) + 1) if area == "blind" else ident + ".%012x" % (len(held) + 1))
        held[ident] = {"area": area, "result": rel}
        for path, text in ((os.path.join(area, "inputs", ident + ".md"), asked), (rel, answer)):
            if text is not None:
                os.makedirs(os.path.dirname(os.path.join(tmp, path)), exist_ok=True)
                with open(os.path.join(tmp, path), "w", encoding="utf-8") as fh:
                    fh.write(text)
    with open(os.path.join(tmp, "run.json"), "w", encoding="utf-8") as fh:
        json.dump({"dispatches": held}, fh)
    return tmp


def _finds(out, tests=ANSWERED):
    """The finds of a check, as (id, test), and its tally held against them."""
    found = [tuple(m.groups()) for m in (re.match(r"(\S+|the batch|line \d+): ([a-z-]+): ", line) for line in out[1:]) if m and m.group(2) in tests]
    assert out[-1] == "checks: " + ", ".join("%s %d" % (t, sum(x == t for _, x in found)) for t in tests), out
    return found


def _check(*argv):
    code, out, err = _call("check", *argv)
    assert code == 0 and not err, (code, out, err)
    return out


def _files(tmp, **texts):
    made = []
    for name, text in texts.items():
        made.append(os.path.join(tmp, name))
        with open(made[-1], "w", encoding="utf-8") as fh:
            fh.write(text)
    return made


def _held_against(tmp, asked, answer):
    one, two = _files(tmp, asked=asked, answer=answer)
    return _check("--asked", one, "--answer", two)


def case_check_reads_every_spelling_and_finds_nothing(tmp):
    ids = ["CG#%d" % n for n in range(1, 13)]
    out = _held_against(tmp, _derive_ask(ids), _answer([_derived(i, style=n, held=WIDE, control="grep -n total src: src/order.py:7") for n, i in enumerate(ids)]))
    assert _finds(out) == [] and out[0] == "the answer: 12 asked, 12 answered", out
    assert out[1:13] == ["%s status OK blind CONFIRMED places 2 control given" % i for i in ids], out


def case_check_names_what_a_blind_answer_lacks(tmp):
    entries = [_derived("CG#1"), _derived("CG#1"), _derived("CG#9"), _derived("CG#3", held=()), _derived("CG#4", verdict="PLAUSIBLE"),
               _derived("CG#5").replace("lines: [41]", "lines: [about 41]"), _derived("CG#6").replace("status: OK", "status: OK\n  remark: mine"),
               _derived("CG#7").replace("lines: [41]", "line: 41"), _derived("CG#8").replace("  notes: |", "    - no route of that name; searched api/ whole\n  notes: |")]
    out = _held_against(tmp, _derive_ask(["CG#%d" % n for n in range(1, 9)]), _answer(entries))
    assert out[0] == "the answer: 8 asked, 9 answered" and "CG#8 status OK blind CONFIRMED places 1 statements 1 control none" in out, out
    assert sorted(_finds(out)) == [("CG#1", "twice"), ("CG#2", "missing"), ("CG#3", "blank"), ("CG#4", "word"), ("CG#5", "unread"), ("CG#6", "unread"), ("CG#7", "unread"), ("CG#9", "not-asked")], out
    out = _held_against(tmp, _derive_ask(["CG#1"]), _answer([], status="COMMIT_MISMATCH"))
    assert out == ["the answer: status COMMIT_MISMATCH, so nothing was compared"], out


def case_check_holds_a_comparison_against_the_blind_answer(tmp):
    blind = {"CG#%d" % n: _derived("CG#%d" % n, held=WIDE, control="as asked: src/order.py:7", style=n) for n in range(1, 10)}
    ok = dict(held=WIDE, control="other words: src/order.py:7")
    false = "\n    - entry: 2\n      path: src/order.py\n      lines: [90, 91]\n      rests_on: %s"

    def one(ident, change=(), **more):
        text = _compared(ident, **dict(held=WIDE, **more)).replace("  control_outcome", "  own_control: other words: src/order.py:7\n  control_outcome", 1)
        return text.replace(*change) if change else text
    entries = [one("CG#1"), one("CG#2", ("own_verdict: CONFIRMED", "own_verdict: AMENDED")), one("CG#3", ("lines: [41]", "lines: [42]")), one("CG#4", ("order.py:7", "order.py:8")),
               one("CG#5", outcome="contradict", false=false % "true"), one("CG#6", false=false.replace("entry: 2", "entry: 5") % "false"), one("CG#7", ("  blind_false_evidence: []\n", "")),
               one("CG#8", ("other words", "its words")), one("CG#9", status="INCOMPLETE")]
    out = _held_against(tmp, _compare_ask(blind), _answer(entries, mode="compare"))
    assert _finds(out) == [("CG#2", "echo"), ("CG#3", "echo"), ("CG#4", "echo"), ("CG#6", "position"), ("CG#7", "position")], out
    assert "CG#5 status OK outcome contradict finding CONFIRMED blind CONFIRMED places 2 control not-owed disputed yes flagged 2" in out, out
    assert "CG#9 status INCOMPLETE outcome agree finding CONFIRMED blind CONFIRMED places 2 control not-owed disputed no flagged none" in out and ok, out


def case_check_of_a_grounders_answer(tmp):
    asked = "repo_path: /r/shop\ncommit: %s\nclaims:\n  - id:   [AC#1]\n    text: an order needs a line\n  - id:   [AC#2]\n    text: it says: [AC#9]\n  - id:   [AC#3]\n    text: x\nrefresh:\n  pull: false\n" % SHA
    made = [_block("CG#1", "[AC#1] \u2014 a", drop=("outcome",)), _block("CG#2", "[AC#1] \u2014 b", drop=("outcome", "horizon")), _block("CG#5", "[AC#7] \u2014 c", drop=("outcome",))]
    out = _held_against(tmp, asked, "status: OK\nrepo: shop\nfindings:\n" + "".join("  " + line + "\n" for b in made for line in b.splitlines()) + "notes: |\n  none\n")
    assert out[0] == "the answer: 3 asked, 3 answered", out
    assert sorted(_finds(out)) == [("AC#1", "twice"), ("AC#2", "missing"), ("AC#3", "missing"), ("CG#2", "blank"), ("CG#3", "unread"), ("CG#4", "unread"), ("CG#5", "not-asked"), ("CG#5", "not-asked")], out
    asked = "frame_set_dir: /s/design/a\nclasses: 2-4\nclaim_ids:\n  - [AC#1]\n  - [AC#2]\ninventory_paths:\n  - /s/claims-1.yaml\n"
    design = _block("DG#1", "none \u2014 frame-only: Sort", drop=("outcome",), **{"class": "1"}) + _block("DG#2", "[AC#5] \u2014 x", drop=("outcome",))
    out = _held_against(tmp, asked, "status: OK\nfindings:\n" + design)
    assert out[0] == "the answer: 2 claims named, 2 answered" and _finds(out) == [("DG#2", "not-asked")], out
    out = _held_against(tmp, asked, "status: OK\nfindings:\n" + design.replace("DG#2", "DG#4") + "\n### [DG#5]\n\n[AC#1], AMENDED\n")
    assert [i for i, test in _finds(out) if test == "unread"] == ["DG#2", "DG#3", "DG#5"] and "unread 3" in out[-1], out
    for last in ("  * id: [DG#3]\n", "- id: `DG#3`\n", "- id: [DG-3]\n"):
        out = _held_against(tmp, asked, "status: OK\nfindings:\n" + design + last)
        assert ("DG#3", "unread") in _finds(out), (last, out)


def case_check_before_a_dispatch_is_paid_for(tmp):
    _folder(tmp, **{"p7__first__derive__cg__api__1": (_derive_ask(["CG#1", "CG#2", "CG#3"]), _answer([_derived("CG#1"), _derived("CG#2", held=WIDE), _derived("CG#3")])),
                    "p7__first__compare__cg__api__1": (_compare_ask({"CG#1": _derived("CG#1"), "CG#2": _derived("CG#2", held=WIDE), "CG#3": _derived("CG#3")}),
                                                       _answer([_compared("CG#1", outcome="contradict", disputed="true"), _compared("CG#2", held=WIDE, status="INCOMPLETE")], mode="compare")),
                    "p7__first_second__derive__cg__api__1": (_derive_ask(["CG#1", "CG#2"]), None),
                    "p7__first_retry__derive__cg__api__1": (_derive_ask(["CG#1", "CG#2", "CG#3"]), None),
                    "p7__sweep__derive__dg__cart__1": (_derive_ask(["DG#1"], "verdict:   CONFIRMED", "cites:     CG#1").replace("mode: derive", "mode: derive\nearlier: a guess"), None),
                    "p7__sweep_retry__derive__dg__cart__1": (_derive_ask(["DG#1"]) + "  - id: [DG#2] and [DG#3]\n    claim: x\n", None)})
    tests = ("unblind", "round")
    assert _finds(_check("--run", tmp, "--before", "p7-first-derive-cg-api-1"), tests) == []
    assert _finds(_check("--run", tmp, "--before", "p7-first_second-derive-cg-api-1"), tests) == [("CG#2", "round")]
    assert _finds(_check("--run", tmp, "--before", "p7-first_retry-derive-cg-api-1"), tests) == [("CG#1", "round")]
    out = _check("--run", tmp, "--before", "p7-sweep-derive-dg-cart-1")
    assert _finds(out, tests) == [("the batch", "unblind"), ("DG#1", "unblind"), ("DG#1", "unblind")], out
    out = _check("--run", tmp, "--before", "p7-sweep_retry-derive-dg-cart-1")
    assert out[1].startswith("1 entries of the input could not be read, at line ") and out[2] == "earlier answers that could not be read, or not whole, 1: p7-sweep-derive-dg-cart-1", out
    assert _check("--run", tmp, "p7-first-compare-cg-api-1")[0] == "p7-first-compare-cg-api-1: 3 asked, 2 answered"
    for argv in (("--run", tmp), ("--run", tmp, "p7-none"), ("--run", tmp, "p7-first_second-derive-cg-api-1"), ("--asked", "x"), ("--run", tmp, "--settled", "x"), ()):
        assert _call("check", *argv)[0] == 2, argv


def case_an_answer_that_saw_the_conversation_is_marked(tmp):
    out = _held_against(tmp, _derive_ask(["CG#1", "CG#2"]), _answer([_derived("CG#1", notes="Not blind: SECRET"), _derived("CG#2", notes="the claim is not blind: it says so")]))
    assert [line.endswith(" not-blind") for line in out if line.startswith("CG#")] == [True, False] and "SECRET" not in "".join(out), out


def case_nothing_of_the_first_finding_is_in_what_a_blind_check_prints(tmp):
    asked = _derive_ask(["CG#1"], *("%s: SECRET" % name for name in ("verdict", "evidence", "control", "cites", "outcome", "notes", "prior_verdict", "horizon")))
    _folder(tmp, **{"p7__first__derive__cg__api__1": (asked, _answer([_derived("CG#1")]))})
    for argv in (("--before", "p7-first-derive-cg-api-1"), ("p7-first-derive-cg-api-1",)):
        assert "SECRET" not in "\n".join(_check("--run", tmp, *argv)), argv
    assert len(_finds(_check("--run", tmp, "--before", "p7-first-derive-cg-api-1"), ("unblind", "round"))) == 8


def _state(ident, **has):
    return "- id: %s\n%s" % (ident, "".join("  %s: %s\n" % (k, has[k]) for k in STATE if k in has))


def case_check_settled(tmp):
    ids = ["CG#%d" % n for n in range(1, 9)]
    verdicts = dict(zip(ids, ("CONFIRMED", "CONFIRMED", "AMENDED", "CONFIRMED", "CONFIRMED", "CONFIRMED", "CONFIRMED", "CONFIRMED")))
    _folder(tmp, **{"p7__first__derive__cg__api__1": (_derive_ask(ids), _answer([_derived(i, verdict=v) for i, v in verdicts.items()]))})
    with open(os.path.join(tmp, "run.json"), encoding="utf-8") as fh:
        held = json.load(fh)
    held["dispatches"]["p7-again-cg-api-1"] = dict(held["dispatches"]["p7-first-derive-cg-api-1"])
    with open(os.path.join(tmp, "run.json"), "w", encoding="utf-8") as fh:
        json.dump(held, fh)
    first, states = "%012x" % 1, os.path.join(tmp, "scratch", "p7")
    os.makedirs(states)
    _files(states, **{"p7-first-compare-cg-api-1.yaml": "result: x\nfindings:\n" + "".join(_state(i, blind=verdicts[i], outcome="contradict", next="second opinion") for i in ids[:5]) +
                      _state("CG#6", blind="CONFIRMED", outcome="agree", next="done") + _state("CG#7", blind="none", outcome="none", next="not verified"),
                      "p7-first_second-compare-cg-api-1.yaml": "result: y\nfindings:\n" + _state("CG#1", blind="AMENDED", outcome="extend", settled="upheld", first=first) +
                      _state("CG#2", blind="CONFIRMED", outcome="contradict", settled="upheld", first=first) + _state("CG#3", blind="REWRITTEN", outcome="contradict", settled="upheld", first=first) +
                      _state("CG#4", blind="AMENDED", outcome="unprovable", settled="two blind re-derivations disagreed", first=first) + _state("CG#5", blind="AMENDED", outcome="agree") + "  outcom: agree\n",
                      "other.txt": "x"})
    out = _check("--run", tmp, "--settled")
    assert _finds(out, ("no-outcome", "settling", "pair")) == [("CG#1", "settling"), ("CG#3", "pair"), ("CG#5", "settling"), ("CG#8", "no-outcome")], out
    assert out[:3] == ["8 asked about, 7 with a last entry", "could not be read, 3: the dispatch p7-again-cg-api-1, other.txt, p7-first_second-compare-cg-api-1.yaml:26", "set down as not verified, 1: [CG#7]"], out
    assert "CG#1: settling: blind CONFIRMED, then AMENDED, and the result extend, not unprovable" in out, out


def case_check_blocks(tmp):
    good, = _files(tmp, good="".join("\n" + _block("CG#%d" % n) for n in range(1, 4)))
    assert _check("--blocks", good) == ["3 blocks, 0 remarks"]
    bad = _block("CG#4", altitude="wide", drop=("outcome",)) + "\n" + _block("CG#1") + "\n- id: [CG#5]\n  verdict: AMENDED\n  claim: x\n  mine: y\n"
    out = _check("--blocks", good, _files(tmp, bad=bad)[0])
    assert _check("--blocks", *_files(tmp, more=_block("CG#7") + "\n" + _block("CG#9") + "\n* id: [CG#10]\n"))[-1].endswith("names them, 2: [CG#8], [CG#10]")
    assert out[0] == "6 blocks, 4 remarks" and out[1].startswith("holds mine, which no finding has, 1: [CG#5]") and out[2].endswith("no outcome; altitude reads wide") \
        and "its fields stand in another order" in out[3] and out[4].startswith("[CG#1] stands 2 times: good:2, bad:"), out


def case_entry_spells_an_answer_as_a_file_holds_it(tmp):
    text = _answer([_derived("CG#142", verdict="AMENDED", held=WIDE, control="as in [CG#144]: src/order.py:7", style=3, notes="see CG#144\n    and [CG#1420]"), _derived("CG#144", style=2)])
    path, = _files(tmp, answer=text)
    code, out, err = _call("entry", "--answer", path, "--fields", "verdict,evidence,control", "--drop", "1", "--rename", "CG#142=CG#144,CG#144=CG#142", "CG#142")
    assert code == 0 and err == "findings: the new ids do not rise as the old ones do, so two may be swapped, 1: [CG#144] as [CG#142]\n" and out == ["", "- id: [CG#144]", "  verdict: AMENDED", "  evidence:", "    - path: src/order.py", "      lines: [90, 91]", "      note: \"a guard: see # 4\"",
                                             "  control: as in [CG#142]: src/order.py:7"], (out, err)
    code, out, err = _call("entry", "--answer", path, "--rename", "CG#142=CG#7")
    assert code == 0 and out[1] == "- id: [CG#7]" and "    see [CG#144]" in out and "    and [CG#1420]" in out and err == "findings: no new id for, 2: [CG#144], [CG#1420]\n", (out, err)
    again = blocks(out)[0]
    assert [b.id for b in again] == ["CG#7", "CG#144"] and not again[0].strange and [p.lines for p in cited(again[0])] == [(41,), (90, 91)], out
    for argv in (("CG#9",), ("--fields", "own_verdict"), ("--rename", "CG#1")):
        assert _call("entry", "--answer", path, *argv)[0] == 2, argv
    path, = _files(tmp, answer=_answer([_derived("CG#1").replace("  notes: |", "    - no route; searched: api/\n  notes: |")]))
    assert _call("entry", "--answer", path, "--fields", "evidence")[1][-1] == "    - no route; searched: api/"
    whole = "status: OK\nfindings:\n" + _block("CG#1", ">-\n    [AC#4] \u2014 on the line below\n    and the next", drop=("outcome",), notes="|2\n    one\n    two") + "* id: [CG#2]\n\n" + _block("CG#3", drop=("outcome",)) + "  remark: mine\n"
    path, = _files(tmp, answer=whole)
    code, out, err = _call("entry", "--answer", path, "--rename", "CG#1=CG#7,CG#3=CG#8,CG#9=CG#10")
    assert code == 0 and "  claim: [AC#4] \u2014 on the line below and the next" in out and out[out.index("  notes: |"):][:3] == ["  notes: |", "    one", "    two"], out
    assert err == "findings: left out, keys no answer has or that stand twice, 1: remark of [CG#3]\nfindings: no entry was read for, 1: [CG#2]\n", err
    for argv in (("--drop", "1"), ("--drop", "9", "CG#1")):
        assert _call("entry", "--answer", path, *argv)[0] == 2, argv
    path, = _files(tmp, answer=text.replace("lines: [41]", "lines: [some]"))
    assert _call("entry", "--answer", path, "CG#142")[0] == 2


def case_entry_copies_what_it_may_and_says_the_rest(tmp):
    whole = "status: OK\nfindings:\n" + _block("CG#1", "[AC#1] \u2014 print CG#1 on the label", drop=("outcome",), control="as CG#2 says \u2014 no match") + _block("CG#2", drop=("outcome",))
    path, = _files(tmp, answer=whole.replace("    - path: jobs/export.py\n      lines: [88]\n      note: it says: at two, see # 4 and [CG#9]\n", "    - jobs/export.py:88\n"))
    code, out, err = _call("entry", "--answer", path, "--rename", "CG#1=CG#41,CG#2=CG#42")
    assert code == 0 and not err and "  claim: [AC#1] \u2014 print CG#1 on the label" in out and "  control: as [CG#42] says \u2014 no match" in out, (out, err)
    assert "    - path: jobs/export.py" in out and not [line for line in out if "note" in line], "a place as the format's own example spells one: %r" % out
    for pairs in ("CG#1=CG#41,CG#2=CG#41", "CG#1=CG#41,CG#1=CG#42"):
        assert _call("entry", "--answer", path, "--rename", pairs)[0] == 2, pairs
    path, = _files(tmp, answer=_answer([_derived("CG#1", notes="Not blind: SECRET")]))
    code, out, err = _call("entry", "--answer", path)
    assert code == 0 and "SECRET" not in "\n".join(out) + err and "the notes of [CG#1]" in err, (out, err)


def case_check_sends_nobody_back_for_nothing(tmp):
    asked = _derive_ask(["CG#1", "CG#2", "CG#3"])
    assert _finds(_held_against(tmp, asked, _answer([_derived("CG#1"), "      * finding_id: CG#2\n", _derived("CG#3")]))) == [("CG#2", "unread")]
    first = "  - status: OK\n    finding_id: CG#2\n    own_verdict: CONFIRMED\n"
    assert _finds(_held_against(tmp, asked, _answer([_derived("CG#1")]) + first + "| CG#3 | AMENDED |\n")) == [("CG#1", "unread"), ("CG#2", "unread"), ("CG#3", "unread")]
    given = _derived("CG#1", control="grep x \u2014 src/a.py:7 (the import)")
    one = _compared("CG#1", outcome="contradict").replace("  control_outcome", "  own_control: grep x: src/a.py:7, the import\n  control_outcome", 1)
    out = _held_against(tmp, _compare_ask({"CG#1": given}, verdict="AMENDED"), _answer([one], mode="compare"))
    assert _finds(out) == [] and "CG#1 status OK outcome contradict finding AMENDED blind CONFIRMED" in out[1], out
    prose = [("README.md", [3], "it says so")]
    _folder(tmp, **{"p7__first__derive__cg__api__1": (_derive_ask(["CG#1", "CG#2"]), _answer([_derived("CG#1", held=prose), _derived("CG#2")])),
                    "p7__first_retry__derive__cg__api__1": (_derive_ask(["CG#1", "CG#2"]), None)})
    states = os.path.join(tmp, "scratch", "p7")
    os.makedirs(states)
    _files(states, **{"p7-first-derive-cg-api-1.yaml": "result: x\nfindings:\n" + _state("CG#1", blind="CONFIRMED", outcome="none", next="retry derive"),
                      "p7-first_retry-compare-cg-api-1.yaml": "result: y\nfindings:\n" + _state("CG#1", blind="CONFIRMED", outcome="unprovable", next="done", settled="every entry was found false") +
                      _state("CG#2", blind="CONFIRMED", outcome="agree", next="done")})
    assert _finds(_check("--run", tmp, "--before", "p7-first_retry-derive-cg-api-1"), ("unblind", "round")) == [("CG#2", "round")]
    out = _check("--run", tmp, "--settled")
    assert _finds(out, ("no-outcome", "settling", "pair")) == [] and "settled unprovable with no first answer named, so not compared, 1: [CG#1]" in out, out


def case_set_changes_the_staged_fields_alone(tmp):
    for end in ("\n", "\r\n"):
        _tree(tmp, [_block("CG#1"), _block("CG#2", pad="   ", notes="|\n    one\n\n    two"), "Between them.\n", _block("CG#3"), _block("CG#4", drop=("outcome",)).rstrip("\n")], [], end=end)
        before, path = _get(tmp), os.path.join(tmp, FILES[0])
        note = "it says: at two, see # 4 and [CG#9]"
        edits, = _files(tmp, edits="- id: [CG#1]\n  verdict: SUPERSEDED\n  prior_verdict: CONFIRMED\n  notes: superseded by [CG#8]\n\n"
                        "- id: [CG#2]\n  evidence:\n    - path: jobs/export.py\n      lines: [80, 88]\n      note: %s\n    - path: src/a.py\n      lines: [3]\n      note: new\n  outcome: extend\n  notes: |\n    first\n    second\n\n"
                        "- id: [CG#4]\n  outcome: agree\n  notes: held\n\n- id: [CG#3]\n  outcome: agree\n" % note)
        code, out, err = _call("set", "--file", path, "--from", edits)
        assert (code, out, err) == (0, ["changed, 3: [CG#1], [CG#2], [CG#4]", "as staged already, 1: [CG#3]", "notes on file replaced by those of the staged outcome, 1: [CG#2]"], ""), (out, err)
        was, now = before.decode().split(end), _get(tmp).decode().split(end)
        text = end.join(now)
        assert [line for line in was if line not in now] == ["  outcome:    agree", "  notes:    |", "    one", "    two"], [line for line in was if line not in now]
        assert "  claim: %s%s  verdict: SUPERSEDED%s  prior_verdict: CONFIRMED%s  evidence:" % (EXPORT, end, end, end) in text, text
        assert end.join(["    - path: jobs/export.py", "      lines: [80, 88]", "      note: " + note, "    - path: src/a.py", "      lines: [3]", "      note: new", "  commit:    " + SHA]) in text, text
        assert end.join(["  outcome: extend", "  notes: |", "    first", "    second", "", "Between them."]) in text and text.endswith(end.join(["  consumed_by: none", "  outcome: agree", "  notes: held"])), text
        after = _get(tmp)
        assert _call("set", "--file", path, "--from", edits)[1] == ["changed, none", "as staged already, 4: [CG#1], [CG#2], [CG#3], [CG#4]"] and _get(tmp) == after


def case_set_replaces_the_evidence_and_takes_a_field_out(tmp):
    part, edits = _files(tmp, part="\n" + _block("CG#1", control="searched jobs/: src/a.py:3") + "\n" + _block("CG#2"),
                         edits="- id: [CG#1]\n  verdict: AMENDED\n  evidence:\n    - path: src/b.py\n      lines: [7]\n      note: seen\n  control:\n  outcome: contradict\n")
    code, out, err = _call("set", "--file", part, "--from", edits, "--whole-evidence")
    assert (code, out) == (0, ["changed, 1: [CG#1]"]), (out, err)
    one, two = File("part", read(part)).blocks
    assert [(p.path, p.lines) for p in cited(one)] == [("src/b.py", (7,))] and "control" not in one.fields and one.text("outcome") == "contradict" and one.text("verdict") == "AMENDED"
    assert read(part).decode().endswith("\n" + _block("CG#2")) and _check("--blocks", part) == ["2 blocks, 0 remarks"]
    assert _call("set", "--file", part, "--from", edits, "--whole-evidence")[1] == ["changed, none", "as staged already, 1: [CG#1]"]
    code, out, err = _call("set", "--file", part, "--from", _files(tmp, edits="- id: [CG#1]\n  outcome:\n")[0])
    assert code == 3 and "is empty" in err, err


def case_set_refuses_what_was_meant_for_another_or_loses_a_line(tmp):
    _tree(tmp, [_block("CG#1", notes="|\n    the requirement was reworded\n    and more"), _block("CG#2", verdict="AMENDED"), _block("CG#3", verdict="SUPERSEDED", prior_verdict="AMENDED"),
                _block("CG#4", verdict="Superseded", prior_verdict="AMENDED"), _block("CG#5", verdict="SUPERSEDED  # by hand", prior_verdict="AMENDED")], [])
    path, before = os.path.join(tmp, FILES[0]), _get(tmp)
    retired = "- id: [%s]\n  verdict: SUPERSEDED\n  prior_verdict: %s\n  notes: superseded by [CG#9]\n"
    for text, want in ((retired % ("CG#1", "CONFIRMED"), "leave out a line that stands on file"), (retired % ("CG#2", "CONFIRMED"), "the verdict on file AMENDED"), (retired % ("CG#3", "AMENDED"), "superseded already"),
                       ("- id: [CG#3]\n  prior_verdict: SUPERSEDED\n", "the staged prior_verdict reads SUPERSEDED"),
                       (retired % ("CG#4", "Superseded"), "prior_verdict reads Superseded"), (retired % ("CG#5", "AMENDED"), "superseded already"),
                       ("- id: [CG#2]\n  verdict: AMENDET\n", "no word of its set"), ("- id: [CG#2]\n  outcome: agreed\n", "no word of its set"), ("- id: [CG#2]\n  claim: [AC#9] \u2014 x\n  outcome: extend\n", "another than the one on file")):
        edit, = _files(tmp, edit=text)
        code, out, err = _call("set", "--file", path, "--from", edit)
        assert code == 3 and want in err and _get(tmp) == before, (text, code, out, err)
    edit, = _files(tmp, edit="- id: [CG#1]\n  verdict: SUPERSEDED\n  prior_verdict: CONFIRMED\n  notes: |\n    the requirement was reworded\n    and more\n    superseded by [CG#9]\n- id: [CG#2]\n  outcome: extend\n  notes: new\n")
    assert _call("set", "--file", path, "--from", edit)[0] == 0
    edit, = _files(tmp, edit="- id: [CG#1]\n  altitude: wide\n- id: [CG#2]\n  claim: x\n")
    err = _call("set", "--file", path, "--from", edit)[2]
    assert "[CG#1]: the staged altitude reads wide" in err and "[CG#2]: the staged claim" in err, err
    old = os.path.join(tmp, "old.md")
    with open(old, "w", encoding="utf-8") as fh:
        fh.write(_block("CG#1", verdict="SATISFIED", notes="|\n    one\n    two"))
    assert _call("set", "--file", old, "--from", _files(tmp, edit=retired.replace("notes: s", "outcome: extend\n  notes: s") % ("CG#1", "SATISFIED"))[0])[1] == \
        ["changed, 1: [CG#1]", "notes on file replaced by those of the staged outcome, 1: [CG#1]"]
    edit, = _files(tmp, edit="- id: [CG#1]\n  verdict: SUPERSEDED\n  prior_verdict: CONFIRMED\n  notes: |\n    the requirement was reworded\n    and more\n    superseded by [CG#9]\n- id: [CG#2]\n  outcome: extend\n  notes: new\n")
    assert _call("set", "--file", path, "--from", edit)[1] == ["changed, none", "as staged already, 2: [CG#1], [CG#2]"]


def case_set_writes_all_or_none(tmp):
    _tree(tmp, [_block("CG#1"), _block("CG#2"), _block("CG#2")], [])
    before, path = _get(tmp), os.path.join(tmp, FILES[0])
    place = "- id: [CG#1]\n  evidence:\n    - path: jobs/export.py\n      lines: [%s]\n      note: %s\n"
    for text, want in (("- id: [CG#1]\n  outcome: extend\n\n- id: [CG#9]\n  outcome: agree\n", "[CG#9] is on file 0 times"), ("- id: [CG#2]\n  outcome: extend\n", "[CG#2] is on file 2 times"),
                       (place % ("88, 89", "other words"), "is not that one widened"), ("- id: [CG#1]\n  mine: x\n", "no finding has"), ("no block\n", "no staged edit"),
                       ("- id: [CG#1]\n  outcome: extend\n- id: [CG#1]\n  outcome: agree\n", "staged 2 times")):
        code, out, err = _call("set", "--file", path, "--from", _files(tmp, edits=text)[0])
        assert code == 3 and not out and want in err and _get(tmp) == before, (text, code, out, err)
    os.symlink(path, os.path.join(tmp, "link.md"))
    assert _call("set", "--file", os.path.join(tmp, "link.md"), "--from", _files(tmp, edits="- id: [CG#1]\n  outcome: extend\n")[0])[0] == 3
    assert _get(tmp) == before


def selftest():
    cases = sorted((name, fn) for name, fn in globals().items() if name.startswith("case_"))
    failed = 0
    for name, fn in cases:
        with tempfile.TemporaryDirectory() as tmp:
            try:
                fn(os.path.realpath(tmp))
                print("ok   " + name)
            except (Exception, SystemExit) as e:  # any exception, or an argparse exit, is that case failing, and it is named
                failed += 1
                print("FAIL %s: %s: %s" % (name, type(e).__name__, e))
    print("selftest: %d/%d passed" % (len(cases) - failed, len(cases)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
