#!/usr/bin/env python3
"""proposal-record.py — which version of each input an effort proposal priced, what its tables add up to, and what became of each requirement.

  proposal-record.py record --specs <root> --folder <folder> [--baseline <file>] [--brd-key <KEY> --included <dirs> [--excluded <dirs>]] [--ref <ref>]
  proposal-record.py stamp --proposal <proposal.md> --record <file> [--excluded <dir>[,<dir>...]]
  proposal-record.py check --specs <root> --proposal <proposal.md> [--brd-key <KEY>] [--ref <ref> [--working-copy]]
  proposal-record.py land --specs <root> --folder <folder> [--brd-key <KEY> --included <dirs> [--excluded <dirs>]] --ref <ref> --into <dir>
  proposal-record.py slices --specs <root> --folder <BRD folder> --brd-key <KEY> [--ref <ref>]
  proposal-record.py figures --proposal <proposal.md> [--specs <root> --ref <ref>] [--hours-per-week <n>] [--deduct '[WP#n]=<hours>']...
  proposal-record.py figures --umbrella --proposal <proposal.md> [--specs <root> --ref <ref>] [--slices <dir>]
  proposal-record.py coverage --specs <root> --landed <dir> --brd-key <KEY> [--excluded <dirs>]
  proposal-record.py --selftest

record: prints the priced-against record of the inputs -- a slice's input set, or with --brd-key an
umbrella's, over the slices whose brd-link.md names that key as its parent:; --included and --excluded
name, by directory name and comma-separated, the slice folders the umbrella included and excluded --
every slice the commit or the working tree holds must be in exactly one, and one the commit holds that
the working tree lacks, which the walk never saw, cannot run ("slices not checked out:"), nor can an
empty --included, since an umbrella of no slice has nothing to price; an umbrella's inputs hold the
coverage-ledger.md of each slice, included or excluded; a slice
folder at the commit named outside workflows-core:addressing section 2's class cannot run; --baseline (a slice's only) adds the prior
estimate a proposal reconciles against -- by its $SPECS_PATH/ path under the specs root, else as
<outside>, its line flagged "baseline"; an <outside> baseline, or one missing on this machine, is
recorded but never compared (check lists it as "unverifiable").
stamp: makes the record block in <file> the last thing in <proposal.md>, replacing a record that
already ends it, removing any other record block (whole or damaged) so none hides the author's text,
and preserving every other byte; --excluded re-marks which slices of an umbrella's record are
excluded; prints {"written": true} or {"written": false}. The proposal is written whole to a temporary
file beside it, which then replaces it, so a write that is cut off leaves it as it was; one that
somebody edits meanwhile is left as they made it, and stamp cannot run. Only a run that is killed leaves
the temporary file, .tmp-proposal-<name>: nothing reads it, and a person may delete it.
check: parses the record <proposal.md> ends with and compares it with the inputs; prints
{"basis": "content", "current", "changed", "added", "removed"} -- an umbrella's adding "included",
"excluded", "stale_slices" (each included slice whose own record reads stale, with why) and
"unrecorded_slices" (included slices whose proposal carries no readable record), its "current" also
false while any included slice is stale -- or {"basis": "none", "reason": "no-record"} or {"basis": "none", "reason":
"unreadable", "detail"}. One whose frontmatter reads `draft: true`, which the run that wrote it takes out once its
review has ended, is never current: "draft": true is then in the result, with a record or without one, and such an
included slice stands in "stale_slices", "draft" its first reason.
A proposal that stands in a folder named revisions, an archived one, is held to the inputs of the folder above it.
With --ref the record read is the one the commit holds at <proposal.md>'s
path -- "no-record" where it holds none -- and with --working-copy too the working copy's: the proposal
a run wrote and has not handed off. With --ref and no --working-copy, where the commit holds the
proposal, "working_copy" is "same" where its working copy is the commit's, "current" where it differs
and its own record reads current at the commit (a re-priced proposal not yet landed), "unread" where a
filter covers it, so that whether it differs cannot be told, and its record shows no re-pricing, else
"other". A
record line whose path names no file under the folder on every system is never opened: it is no
input's, so it reads "removed".
land: writes each input the ref holds to <into>, at its path relative to the folder -- an umbrella's
included slices' prd.md with them -- and prints {"commit", "landed", "not_landed", "not_regular",
"differs", "unread", "unrecordable"}: the commit the ref named, then paths relative to the specs root -- what it
wrote, each input the working tree holds that the ref holds nothing for, each entry the ref holds as no
regular file (a symbolic link or a submodule) at a working-tree input's path or a folder above it, each
it wrote whose working copy is absent or differs, each whose working copy a filter covers, so that
whether it differs cannot be told ("Filters", below), and each entry the ref or the working tree holds
where an input would be whose path names no file under the folder on every system.
slices: settles the slices of the BRD folder the working tree holds -- the ones brd-proposal's walk
walks -- against those the ref's commit holds, landing and recording nothing, and prints {"commit",
"slices"}, the working tree's; one only the commit holds cannot run ("slices not checked out:").
figures: adds up the tables of a slice's proposal and writes nothing. It reads the tier from the
frontmatter's readiness_tier, and five tables, each found by its header row, outside code blocks, HTML,
comments and quotations, one of each in the document, its last row opening with **Total** (the plugin's
proposal-format reference, section 4.1): baseline, drivers (not at tier 1, where no driver is known), hours, grades and
weeks. A figure is the digits 0 to 9 with one decimal at most; any other form is not read, never guessed at. With
--ref the proposal is the one the commit holds at its path. It prints
  "readable": true where the tier, baseline, drivers, hours and grades were read; weeks does not count;
  "unread": [{"table", "why"}], table one of proposal (the commit holds none), tier, baseline, drivers,
    hours, grades, weeks, and why what is not in the form, with its line;
  "mismatches": [{"table", "row", "column", "printed", "computed", "what"}]: row the [WP#n], the [ED#n],
    the week, or Total; column the header of the cell at fault; printed what stands there; computed the
    figure it ought to be, or null where no figure settles it, as where the weeks give a role other hours
    than the hours table; what the disagreement in words. A total is the sum of the figures as printed
    above it, a wrong one among them included; a Low, a High or a range end is the package's Expected by
    its band, a half up, at the precision it is printed in; an FTE, with --hours-per-week, is the role's
    hours by the week's, to two decimals;
  "deviations": [{"row", "grade", "side", "band", "default", "narrower_than_allowed"}], each side, low or
    high, of a band that is not its grade's default, narrower_than_allowed being narrower than the default
    of the grade one step above, for High than its own;
  "tier": 1 to 4; "roles" {<role>: hours}, "expected", "low", "high" and "by_grade" ("High 45, Medium 75"):
    the sums of the packages' rows as printed; "baseline"; "drivers", their total, and "largest_driver"
    {"id", "hours"}, of equals the lowest number, both null at tier 1, and the second too where no
    driver is live;
  "deductions", with --deduct alone: [{"from", "roles", "expected", "low", "high"}], for each option in
    its order what those hours of the package are in the package's own proportion, the role with the most
    hours in it taking what the rounding leaves; the options that name one package take no more than it holds.
Each figure it works out is a string of one decimal at most, a 0 there dropped, and an FTE's of two; a
field whose table could not be read is null. A --deduct it cannot answer -- a package withdrawn or not
there, no hours or more than the package holds, too few to divide over its roles to one decimal, hours
or grades it could not read -- cannot run.
figures --umbrella: the same of an umbrella's proposal (the reference's section 14), over other tables:
slices, one line for each included slice; hours and grades, the programme's own packages; deductions, what
is counted once and comes off, none where there is no such table; programme, its rows Slices, Own packages
and Less shared work; and baselines. All that have roles have the same ones. "tier" is the frontmatter's;
"roles", "expected", "low" and "high" are the programme's, the first row plus the second less the third as
printed; "baseline" is the sum of the slices'; "by_grade", "drivers" and "largest_driver" are null; and
"readable" is true where all but deductions were read. In "mismatches" a slice's row is named by its key,
a deduction's by its first cell's words, and the frontmatter's tier is table tier, row frontmatter, column
readiness_tier. The programme's first three rows are held to the rows of their tables, and the two tiers
to the lowest of the lines; the Expected hours that come off one slice are no more than its line. A row
Less shared work that takes hours off where no such table was found has "computed" null: whether the hours
or the table are missing no figure says. --deduct and --hours-per-week cannot run with it.
--slices names the folder that holds the slices' folders, each with its brd-link.md and proposal.md, as
land writes them. The umbrella's record, which must be readable, says which slices it includes and which
revision of each proposal it was priced from. Each of them has one row, by its key, in slices and in
baselines, and no other slice has one; each figure of its line, its grades and tier, its baseline, drivers
and largest driver, and each deduction, as --deduct answers it, are what that proposal gives; and the
deductions from one package, row <key>/[WP#n], are together no more than it holds. The sums are then told
from the figures the slices give. Where a deduction's own figures leave open how many hours come off, or
which package, "computed" is null and no sum over it is told. A slice no line can be held to -- no proposal in its folder, another
revision, one that cannot be read or in which a figure disagrees, two folders of one key -- is named in
column Slice, "computed" null. A ruling on shared work that was forgotten, or taken off twice within what
the package holds, stands in words alone, and is not seen.

coverage: what became of each requirement of a BRD container (the reference's section 14, rules 1 and 2), and writes
nothing. <dir> is where land wrote the copies, or, on a specs root that is no git work tree, the BRD folder itself;
--excluded names the slices left out, and every other slice there is included. It reads those copies and, by the id a
slice's record holds, the prd.md its proposal priced; never the working tree. It prints, on lines a reader can page
through,
  "ledger": "read"; "none" where the container holds no coverage-ledger.md; or "unread", "why" the cause, where its
    table cannot be split. In the last two "n", "replaced" and "counts" are null, and "rows" is empty;
  "n", "replaced", "counts": the requirements, those replaced by another, and the seven counts, which add up to "n";
  "undecided": the ids that are in no count, since a file they rest on does not say it in the form the rule reads;
  "rows": [{"id", "text", "disposition", "slice", "count", "reason", "why", "stories", "parts", "questions", "loose",
    "taken_on_by"}], one for each row of the container's ledger: disposition the word that settles it, and slice the
    key of the slice it was looked up in, or null; count one of the seven, "replaced", or null, with why; reason the
    words section 14 gives for it, null where it is priced or replaced; stories {[US#n]: [the packages with hours that
    price it]}, the live ones that carry it; parts [{"story", "title", "text", "whole"}], what of it is left out: a
    line of section 20 as it stands, less its bold marks, whole false; its reason alone, whole true, where it opens
    with the story's id and title and so leaves the story out; the same of a story neither section names; and with
    story and title null what a "not in this PRD" line of the PRD gives; questions, the open ones on it; loose, each
    open question that holds its id elsewhere than at the end, which counts for nothing until somebody has read it;
    taken_on_by, where the container reads unallocated, the included slices that read covered-here;
  "slices": [{"key", "folder", "title", "included", "traced", "priced", "notes", "untold"}]: title the landed
    prd.md's, else what the folder is named after the key; traced false where its PRD holds no Traces to: line, so
    that each row it reads covered-here counts as priced; priced how many do; notes what its line still holds hours
    for: {"id", "text", "now", "stories"}, a requirement it no longer builds as it was priced, now the word that says
    so, the container's (null for no row) where that gives it to another, and covered-here where the PRD alone
    changed, and {"story", "text", "replaced_by"}, a story by itself; and untold why some could not be told, or null.
A line of section 20 that names a story section 21 maps, and does not open with its id and title, takes nothing from
the count and is a part, whole false: one an older proposal wrote may name the story whole, which no script can tell
and a reader is to. Where git no longer holds the PRD a proposal priced, a requirement no section names is not priced,
and its reason says what could not be checked. A proposal without the two headings of section 4.1, and one whose
section 21 gives a package work in a line that is no row naming a story, leave each row undecided that rests on it. No
slice of the key there, an --excluded that is none, or every one of them, cannot run.

--ref: the folder's inputs are those the commit the ref names holds, each identified by its blob id
there and enumerated by the same rules as on disk; a symlink at the commit is no input, since nothing
is read through one there. A file name at the commit that is not UTF-8 stops the run only where it is
an input's, as on disk. An entry whose path names no file under the folder on every system -- a part
that is empty, "." or ".."; holds a backslash, a colon or a NUL; ends in a dot or a space; or names a
device Windows reserves -- is no input, at the commit or on disk: never recorded or written, and
named by land; a --baseline under the specs root whose path is one cannot run. The profile and the baseline are always the working tree's. With no --ref,
the inputs are those on disk now. On a specs root that is no git work tree there is no other copy:
--ref is ignored there, and land writes and names nothing. A ref naming no commit cannot run.

The input sets and the record's grammar are the plugin's proposal-format reference, section 15. The
ids are git blob ids -- `git hash-object` ids for a working-tree file no filter driver covers
("Filters", below) -- so one content checked out with CRLF or with LF hashes alike inside a repository. Python standard library only.

Git is read through git-read.py, the copy beside this file, which runs no program the repository's
configuration names and fetches nothing: where a partial clone lacks what a read needs, the script
cannot run.

Filters: git-lfs or another filter driver decides what git stores of a file it covers, and it is not
run. Of such a file the id is the one the index holds, where nothing wrote the file since git last
looked at it; any other cannot be identified, and record and check cannot run. A baseline outside the
specs root is identified by its content with no filter applied; nothing compares that id.

Exit 0: it ran -- a stale or recordless proposal is a result, and so is one whose figures disagree or
cannot be read. Exit 2: it could not run; the cause is
on stderr.
"""

import argparse
import collections
import contextlib
import decimal
import errno
import functools
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

OPEN = "<!-- priced-against"
CLOSE = "-->"
PROFILE_REL = ".dev-workflows/proposal-profile.yml"
PROFILE_TOKEN = "$SPECS_PATH/" + PROFILE_REL
SLICE_FILES = ("prd.md", "decisions.md", "ard.md", "specification.md", "code-defect-log.md")
EPIC_FILES = ("epic.md", "specification.md")  # in each EPIC- folder of a slice, one there without the other too
ROUND_RE = re.compile(r"round-\d+\.md")
SELF_REVIEW_RE = re.compile(r"self-review-\d{8}(?:-\d+)?\.md")
LINE_RE = re.compile(r"(?P<path>.+) (?P<id>[0-9a-f]{40}|[0-9a-f]{64})(?: (?P<flag>excluded|baseline))?")
BRD_LINK_RE = re.compile(r"[^/]+/brd-link\.md")
OUTSIDE_TOKEN = "<outside>"
PARENT_RE = re.compile(r"\s*parent:\s*(['\"]?)([^'\"\s#]+)\1\s*(?:#.*)?")
LINK_KEY_RE = re.compile(r"\s*key:\s*(['\"]?)([^'\"\s#]+)\1\s*(?:#.*)?")


class Unrunnable(Exception):
    """The script could not run; main() prints the message and exits 2."""


def _read(path):
    try:
        with open(path, encoding="utf-8", newline="") as fh:
            return fh.read()
    except UnicodeDecodeError:
        raise Unrunnable("%s is not UTF-8 text" % path)
    except OSError as e:
        raise Unrunnable("cannot read %s: %s" % (path, e.strerror))


# ---- self-test ----

def _write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def _git(cwd, *args):
    if args[0] in ("config", "init"):
        _open.cache_clear()  # what a run never does to the repository it reads
    return subprocess.run(["git", "-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid", "-c", "maintenance.auto=false", *args],
                          cwd=cwd, check=True, capture_output=True, text=True).stdout


def _put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    _write_text(path, text)


def _blob(raw):
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


def _slice(tmp, git=True):
    """A specs root holding one slice with every kind of input and every kind of non-input."""
    specs = os.path.join(tmp, "specs")
    folder = os.path.join(specs, "specifications", "BRD-1", "PRD-1-01")
    for rel, body in (
        ("prd.md", "# PRD\n"), ("decisions.md", "# Decision register\n"), ("specification.md", "spec\n"),
        ("code-defect-log.md", "log\n"), ("grounding/code-grounding.md", "cg\n"),
        ("grounding/sub/design-grounding.md", "dg\n"), ("grounding/.DS_Store", "x"), ("grounding/.cache/x.md", "x\n"),
        ("grounding/code-grounding.md~", "bak\n"), ("grounding/code-grounding.md.orig", "orig\n"),
        ("grounding/#code-grounding.md#", "autosave\n"), ("grounding/notes.txt", "txt\n"),
        ("interview/round-1.md", "r1\n"), ("interview/round-12.md", "r12\n"),
        ("interview/customer-questions.md", "q\n"), ("interview/notes.md", "n\n"),
        ("self-review-20261001.md", "sr\n"), ("self-review-20261001-2.md", "sr2\n"), ("self-review-notes.md", "no\n"),
        ("EPIC-1-01-orders/epic.md", "e\n"), ("EPIC-1-01-orders/specification.md", "es\n"),
        ("proposal.md", "# Proposal\n"), ("proposal-brief.md", "brief\n"),
        ("revisions/PRD-1-01_proposal_20261001.md", "old\n"),
        ("brd-link.md", "---\nkind: brd\nkey: PRD-1-01\nparent: BRD-1\n---\n"), ("coverage-ledger.md", "ledger\n"),
    ):
        _put(os.path.join(folder, rel), body)
    _put(os.path.join(specs, PROFILE_REL), "roles: []\n")
    os.symlink(os.path.join("..", "prd.md"), os.path.join(folder, "grounding", "link.md"))  # relative, as a repository holds one
    if git:
        _git(specs, "init", "-q")
    return specs, folder


SLICE_EXPECTED = [
    PROFILE_TOKEN, "EPIC-1-01-orders/epic.md", "EPIC-1-01-orders/specification.md", "code-defect-log.md", "decisions.md",
    "grounding/code-grounding.md", "grounding/link.md", "grounding/sub/design-grounding.md", "interview/customer-questions.md",
    "interview/round-1.md", "interview/round-12.md", "prd.md", "self-review-20261001-2.md",
    "self-review-20261001.md", "specification.md",
]


def _stamped(tmp, specs, folder, brd_key=None, excluded=()):
    prop = os.path.join(folder, "proposal.md")
    _put(prop, "# Proposal\n\nText.\n")
    rec = os.path.join(tmp, "rec.txt")
    _put(rec, record(specs, folder, brd_key, list(excluded)))
    stamp(prop, rec)
    return prop, rec


def _brd(tmp):
    specs = os.path.join(tmp, "specs")
    brd = os.path.join(specs, "specifications", "BRD-1")

    def link(name, parent):
        _put(os.path.join(brd, name, "brd-link.md"),
             "---\nkind: brd\nkey: %s\nparent: %s\nclaims: []\n---\n" % (name, parent))

    link("PRD-1-01", "BRD-1")
    _put(os.path.join(brd, "PRD-1-01", "proposal.md"), "p1\n")
    link("PRD-1-02", '"BRD-1"')
    _put(os.path.join(brd, "PRD-1-02", "proposal.md"), "p2\n")
    link("PRD-1-03", "BRD-1")
    link("PRD-9-01", "BRD-9")
    _put(os.path.join(brd, "brd", "brd-inventory.md"), "inv\n")
    _put(os.path.join(brd, "coverage-ledger.md"), "ledger\n")
    _put(os.path.join(specs, PROFILE_REL), "roles: []\n")
    _git(specs, "init", "-q")
    return specs, brd


def case_slice_input_set(tmp):
    specs, folder = _slice(tmp)
    got = sorted(slice_inputs(specs, folder))
    assert got == SLICE_EXPECTED, got


def case_ids_are_git_hash_object_ids(tmp):
    specs, folder = _slice(tmp)
    ids = hash_ids(specs, slice_inputs(specs, folder))
    want = _git(folder, "hash-object", "--", "prd.md").strip()
    assert ids["prd.md"] == want, (ids["prd.md"], want)
    assert all(re.fullmatch(r"[0-9a-f]{40}", v) for v in ids.values()), ids


def case_record_is_sorted_and_parses(tmp):
    specs, folder = _slice(tmp)
    block = record(specs, folder, None, [])
    lines = block.splitlines()
    assert lines[0] == OPEN and lines[-1] == CLOSE, lines
    assert [line.rsplit(" ", 1)[0] for line in lines[1:-1]] == SLICE_EXPECTED, lines
    got = parse(block, umbrella=False)
    assert got["status"] == "ok" and sorted(got["entries"]) == SLICE_EXPECTED, got


def case_stamp_appends_once_and_preserves_the_body(tmp):
    specs, folder = _slice(tmp)
    prop = os.path.join(folder, "proposal.md")
    body = "# Proposal\n\nText without a final newline"
    _put(prop, body)
    rec = os.path.join(tmp, "rec.txt")
    _put(rec, record(specs, folder, None, []))
    assert stamp(prop, rec) == {"written": True}
    once = _read(prop)
    assert once.startswith(body + "\n\n" + OPEN + "\n"), repr(once[:80])
    assert stamp(prop, rec) == {"written": False} and _read(prop) == once


def case_stamp_replaces_a_damaged_trailing_record(tmp):
    specs, folder = _slice(tmp)
    prop, rec = _stamped(tmp, specs, folder)
    good = _read(prop)
    lines = good.split("\n")
    i = next(k for k, line in enumerate(lines) if line.startswith("prd.md "))
    lines[i] = "prd.md " + "0" * 40
    _put(prop, "\n".join(lines))
    assert stamp(prop, rec) == {"written": True} and _read(prop) == good


def case_stamp_appends_when_text_follows_a_record(tmp):
    specs, folder = _slice(tmp)
    prop, rec = _stamped(tmp, specs, folder)
    tail = _read(prop) + "\nA paragraph someone added after the record.\n"
    _put(prop, tail)
    assert parse(tail, False)["status"] == "unreadable"
    assert stamp(prop, rec) == {"written": True}
    after = _read(prop)
    assert "A paragraph someone added after the record." in after and after.count(OPEN) == 1, after
    assert parse(after, False)["status"] == "ok", after[-200:]


def case_stamp_never_deletes_text_after_an_unclosed_open_line(tmp):
    specs, folder = _slice(tmp)
    prop = os.path.join(folder, "proposal.md")
    body = "# Proposal\n\n" + OPEN + "\n\nA section the author wrote after a stray line.\n"
    _put(prop, body)
    rec = os.path.join(tmp, "rec.txt")
    _put(rec, record(specs, folder, None, []))
    assert stamp(prop, rec) == {"written": True}
    after = _read(prop)
    assert after.startswith("# Proposal\n\n\nA section the author wrote after a stray line.\n"), repr(after[:120])
    assert after.count(OPEN) == 1 and check(specs, prop, None)["current"] is True


def case_stamp_unhides_author_text_a_damaged_record_swallowed(tmp):
    specs, folder = _slice(tmp)
    prop, rec = _stamped(tmp, specs, folder)
    good = _read(prop)
    damaged = good.replace("\n-->\n", "\n") + "\n## A section written after the record\n"
    _put(prop, damaged)
    assert stamp(prop, rec) == {"written": True}
    after = _read(prop)
    hidden = after[:after.index("## A section written after the record")]
    assert OPEN not in hidden, "the author's section still sits inside an unclosed comment"
    assert after.count(OPEN) == 1 and check(specs, prop, None)["current"] is True


def case_stamp_moves_a_record_left_mid_file_to_the_end(tmp):
    specs, folder = _slice(tmp)
    prop, rec = _stamped(tmp, specs, folder)
    _put(prop, _read(prop) + "\n## Appended later\n")
    assert stamp(prop, rec) == {"written": True}
    after = _read(prop)
    assert after.count(OPEN) == 1 and after.index("## Appended later") < after.index(OPEN), after
    assert check(specs, prop, None)["current"] is True and stamp(prop, rec) == {"written": False}


def case_stamp_keeps_a_crlf_file_crlf(tmp):
    specs, folder = _slice(tmp)
    prop = os.path.join(folder, "proposal.md")
    _put(prop, "# Proposal\r\n\r\nText.\r\n")
    rec = os.path.join(tmp, "rec.txt")
    _put(rec, record(specs, folder, None, []))
    stamp(prop, rec)
    text = _read(prop)
    assert "\n" not in text.replace("\r\n", ""), "a bare LF in a CRLF file"
    assert check(specs, prop, None)["current"] is True
    assert stamp(prop, rec) == {"written": False}


def case_current_whether_untracked_staged_or_committed(tmp):
    specs, folder = _slice(tmp)
    prop, _ = _stamped(tmp, specs, folder)
    assert check(specs, prop, None)["current"] is True
    _git(specs, "add", "-A")
    assert check(specs, prop, None)["current"] is True
    _git(specs, "commit", "-q", "-m", "c")
    assert check(specs, prop, None)["current"] is True


def case_changed_added_removed(tmp):
    specs, folder = _slice(tmp)
    prop, _ = _stamped(tmp, specs, folder)
    _put(os.path.join(folder, "prd.md"), "# PRD, edited\n")
    _put(os.path.join(folder, "ard.md"), "# ARD\n")
    os.remove(os.path.join(folder, "grounding", "code-grounding.md"))
    got = check(specs, prop, None)
    assert got == {"basis": "content", "current": False, "changed": ["grounding/link.md", "prd.md"], "added": ["ard.md"],
                   "removed": ["grounding/code-grounding.md"]}, got


def case_profile_absent_then_added_then_changed(tmp):
    specs, folder = _slice(tmp)
    profile = os.path.join(specs, PROFILE_REL)
    os.remove(profile)
    prop, _ = _stamped(tmp, specs, folder)
    assert PROFILE_TOKEN not in _read(prop)
    _put(profile, "roles: []\n")
    assert check(specs, prop, None)["added"] == [PROFILE_TOKEN]
    prop, _ = _stamped(tmp, specs, folder)
    _put(profile, "roles: [tl]\n")
    assert check(specs, prop, None)["changed"] == [PROFILE_TOKEN]


def case_non_inputs_never_move_the_verdict(tmp):
    specs, folder = _slice(tmp)
    prop, _ = _stamped(tmp, specs, folder)
    for rel in ("proposal-brief.md", "revisions/PRD-1-01_proposal_20261001.md", "revisions/new.md", "brd-link.md",
                "coverage-ledger.md", "interview/notes.md", "EPIC-1-01-orders/design.md", "EPIC-1-01-orders/notes/specification.md",
                "self-review-notes.md", "grounding/.DS_Store", "grounding/.cache/x.md", "grounding/code-grounding.md~",
                "grounding/code-grounding.md.orig", "grounding/#code-grounding.md#", "grounding/notes.txt"):
        _put(os.path.join(folder, rel), "moved\n")
    assert check(specs, prop, None)["current"] is True


def case_crlf_and_lf_checkouts_hash_alike(tmp):
    win, lin = os.path.join(tmp, "win"), os.path.join(tmp, "lin")
    for root, body, autocrlf in ((win, "a\r\nb\r\n", "true"), (lin, "a\nb\n", "false")):
        _put(os.path.join(root, "f", "prd.md"), body)
        _git(root, "init", "-q")
        _git(root, "config", "core.autocrlf", autocrlf)
    a = hash_ids(win, {"prd.md": os.path.join(win, "f", "prd.md")})["prd.md"]
    b = hash_ids(lin, {"prd.md": os.path.join(lin, "f", "prd.md")})["prd.md"]
    assert a == b == _blob(b"a\nb\n"), (a, b)


def case_outside_a_repository_ids_are_raw_content_ids(tmp):
    specs, folder = _slice(tmp, git=False)
    ids = hash_ids(specs, slice_inputs(specs, folder))
    assert ids["prd.md"] == _blob(b"# PRD\n"), ids["prd.md"]


def case_specs_below_the_repository_root(tmp):
    root = os.path.join(tmp, "root")
    os.makedirs(root)
    _git(root, "init", "-q")
    specs, folder = _slice(root, git=False)
    _put(os.path.join(root, ".gitattributes"), "*.md text eol=lf\n")
    _put(os.path.join(folder, "prd.md"), "a\r\nb\r\n")
    ids = hash_ids(specs, slice_inputs(specs, folder))
    assert ids["prd.md"] == _blob(b"a\nb\n"), ids["prd.md"]
    prop, _ = _stamped(tmp, specs, folder)
    assert check(specs, prop, None)["current"] is True


def case_a_moved_folder_keeps_its_record(tmp):
    specs, folder = _slice(tmp)
    prop, _ = _stamped(tmp, specs, folder)
    _git(specs, "add", "-A")
    _git(specs, "commit", "-q", "-m", "c")
    moved = os.path.join(os.path.dirname(folder), "PRD-1-01-renamed")
    _git(specs, "mv", os.path.relpath(folder, specs), os.path.relpath(moved, specs))
    assert check(specs, os.path.join(moved, "proposal.md"), None)["current"] is True


def case_no_record_and_an_inline_mention_are_no_record(tmp):
    specs, folder = _slice(tmp)
    prop = os.path.join(folder, "proposal.md")
    _put(prop, "# Proposal\n\nThe `<!-- priced-against` record is explained elsewhere.\n")
    assert check(specs, prop, None) == {"basis": "none", "reason": "no-record"}


def case_unreadable_records(tmp):
    specs, folder = _slice(tmp)
    prop, _ = _stamped(tmp, specs, folder)
    good = _read(prop)
    pid = re.search(r"^prd\.md ([0-9a-f]{40})$", good, re.M).group(1)
    bad = {
        "not last": good + "Trailing prose.\n",
        "unclosed": good.replace("\n-->\n", "\n"),
        "bad line": good.replace("prd.md " + pid, "prd.md"),
        "short id": good.replace(pid, pid[:39]),
        "duplicate": good.replace("prd.md " + pid, "prd.md %s\nprd.md %s" % (pid, pid)),
        "excluded in a slice record": good.replace("prd.md " + pid, "prd.md %s excluded" % pid),
    }
    for name, text in bad.items():
        _put(prop, text)
        got = check(specs, prop, None)
        assert got["basis"] == "none" and got["reason"] == "unreadable" and got["detail"], (name, got)


def case_editor_whitespace_is_tolerated(tmp):
    specs, folder = _slice(tmp)
    prop, rec = _stamped(tmp, specs, folder)
    _put(prop, _read(prop).replace("\n", "  \n").rstrip(" \n"))
    assert check(specs, prop, None)["current"] is True
    assert stamp(prop, rec) == {"written": True} and check(specs, prop, None)["current"] is True


def case_a_path_with_a_space_round_trips(tmp):
    specs, folder = _slice(tmp)
    _put(os.path.join(folder, "grounding", "a b.md"), "x\n")
    prop, _ = _stamped(tmp, specs, folder)
    assert "\ngrounding/a b.md " in _read(prop) and check(specs, prop, None)["current"] is True


def case_sha256_repository_ids_are_64_characters(tmp):
    specs, folder = _slice(tmp, git=False)
    try:
        _git(specs, "init", "-q", "--object-format=sha256")
    except subprocess.CalledProcessError:
        print("     (this git cannot create a SHA-256 repository; case skipped)")
        return
    prop, _ = _stamped(tmp, specs, folder)
    entries = parse(_read(prop), False)["entries"]
    assert all(len(entry[0]) == 64 for entry in entries.values()), entries
    assert check(specs, prop, None)["current"] is True


def case_umbrella_record(tmp):
    specs, brd = _brd(tmp)
    prop, _ = _stamped(tmp, specs, brd, brd_key="BRD-1", excluded=["PRD-1-02", "PRD-1-03"])
    entries = parse(_read(prop), True)["entries"]
    assert sorted(entries) == [PROFILE_TOKEN, "PRD-1-01/brd-link.md", "PRD-1-01/proposal.md",
                               "PRD-1-02/brd-link.md", "PRD-1-02/proposal.md", "PRD-1-03/brd-link.md",
                               "coverage-ledger.md"], sorted(entries)
    assert sorted(p for p, entry in entries.items() if entry[1]) == ["PRD-1-02/brd-link.md", "PRD-1-03/brd-link.md"]
    got = check(specs, prop, "BRD-1")
    assert got["current"] is True and got["included"] == ["PRD-1-01"], got
    assert got["excluded"] == ["PRD-1-02", "PRD-1-03"], got


def case_umbrella_reports_every_kind_of_move(tmp):
    specs, brd = _brd(tmp)
    prop, _ = _stamped(tmp, specs, brd, brd_key="BRD-1", excluded=["PRD-1-02", "PRD-1-03"])
    _put(os.path.join(brd, "PRD-1-01", "proposal.md"), "p1, re-priced\n")
    _put(os.path.join(brd, "PRD-1-03", "proposal.md"), "p3, priced since\n")
    _put(os.path.join(brd, "PRD-1-04", "brd-link.md"), "---\nkind: brd\nkey: PRD-1-04\nparent: BRD-1\n---\n")
    shutil.rmtree(os.path.join(brd, "PRD-1-02"))
    _put(os.path.join(specs, PROFILE_REL), "roles: [tl]\n")
    got = check(specs, prop, "BRD-1")
    assert got["current"] is False, got
    assert got["changed"] == [PROFILE_TOKEN, "PRD-1-01/proposal.md"], got
    assert got["added"] == ["PRD-1-03/proposal.md", "PRD-1-04/brd-link.md"], got
    assert got["removed"] == ["PRD-1-02/brd-link.md", "PRD-1-02/proposal.md"], got


def case_umbrella_excluded_only_on_brd_link_lines(tmp):
    specs, brd = _brd(tmp)
    prop, _ = _stamped(tmp, specs, brd, brd_key="BRD-1")
    text = re.sub(r"^(coverage-ledger\.md [0-9a-f]{40})$", r"\1 excluded", _read(prop), flags=re.M)
    _put(prop, text)
    assert check(specs, prop, "BRD-1")["reason"] == "unreadable"


def case_cli(tmp):
    specs, brd = _brd(tmp)
    me = [sys.executable, os.path.abspath(__file__)]

    def run(*args):
        return subprocess.run(me + list(args), capture_output=True, text=True)

    r = run("record", "--specs", specs, "--folder", os.path.join(brd, "nope"))
    assert r.returncode == 2 and r.stderr.startswith("proposal-record: "), r
    r = run("record", "--specs", specs, "--folder", brd, "--brd-key", "BRD-1", "--excluded", "PRD-9-01",
            "--included", "PRD-1-01")
    assert r.returncode == 2 and "not a slice" in r.stderr, r
    r = run("record", "--specs", specs, "--folder", os.path.join(brd, "PRD-1-01"), "--excluded", "x")
    assert r.returncode == 2 and "--brd-key" in r.stderr, r
    r = run("record", "--specs", os.path.join(brd, "PRD-1-01"), "--folder", brd)
    assert r.returncode == 2 and "not under" in r.stderr, r
    bad = os.path.join(tmp, "bad.txt")
    _put(bad, "not a record\n")
    prop = os.path.join(brd, "proposal.md")
    _put(prop, "# P\n")
    r = run("stamp", "--proposal", prop, "--record", bad)
    assert r.returncode == 2 and _read(prop) == "# P\n", r
    r = run("record", "--specs", specs, "--folder", brd, "--brd-key", "BRD-1", "--excluded", "PRD-1-03, PRD-1-02")
    assert r.returncode == 2 and "--included" in r.stderr, ("the walk's sets are named explicitly", r)
    r = run("record", "--specs", specs, "--folder", brd, "--brd-key", "BRD-1", "--excluded", "PRD-1-03, PRD-1-02",
            "--included", "PRD-1-01")
    assert r.returncode == 0 and r.stdout.startswith(OPEN + "\n"), r
    rec = os.path.join(tmp, "rec.txt")
    _put(rec, r.stdout)
    r = run("stamp", "--proposal", prop, "--record", rec)
    assert r.returncode == 0 and json.loads(r.stdout) == {"written": True}, r
    s1 = os.path.join(brd, "PRD-1-01")
    _put(os.path.join(s1, "prd.md"), "# PRD\n")
    outside = os.path.join(tmp, "prior.md")
    _put(outside, "prior\n")
    r = run("record", "--specs", specs, "--folder", s1, "--baseline", outside)
    assert r.returncode == 0 and re.search(r"^<outside> [0-9a-f]{40} baseline$", r.stdout, re.M), r
    r = run("record", "--specs", specs, "--folder", s1, "--baseline", os.path.join(s1, "proposal.md"))
    assert r.returncode == 2 and "rewrites" in r.stderr, r
    r = run("check", "--specs", specs, "--proposal", prop, "--brd-key", "BRD-1")
    got = json.loads(r.stdout)
    assert r.returncode == 0 and got["current"] is True and got["excluded"] == ["PRD-1-02", "PRD-1-03"], r
    _commit(specs)
    r = run("check", "--specs", specs, "--proposal", prop, "--brd-key", "BRD-1", "--ref", "HEAD", "--working-copy")
    assert r.returncode == 0 and json.loads(r.stdout)["current"] is True, r
    r = run("check", "--specs", specs, "--proposal", os.path.join(brd, "PRD-1-01", "nowhere", "proposal.md"),
            "--ref", "HEAD")
    assert r.returncode == 2, ("a proposal under no folder cannot be checked", r)
    r = run("record", "--specs", specs, "--folder", s1, "--ref", "nowhere")
    assert r.returncode == 2 and "nowhere" in r.stderr, r
    into = os.path.join(tmp, "landed")
    r = run("land", "--specs", specs, "--folder", brd, "--brd-key", "BRD-1", "--excluded", "PRD-1-02,PRD-1-03",
            "--ref", "HEAD", "--into", into)
    assert r.returncode == 2 and "--included" in r.stderr, r
    r = run("land", "--specs", specs, "--folder", brd, "--brd-key", "BRD-1", "--excluded", "PRD-1-02,PRD-1-03",
            "--included", "PRD-1-01", "--ref", "HEAD", "--into", into)
    got = json.loads(r.stdout)
    assert r.returncode == 0 and got["differs"] == [] and os.path.isfile(os.path.join(into, "coverage-ledger.md")), r
    r = run("land", "--specs", specs, "--folder", brd, "--into", into)
    assert r.returncode == 2, r


def case_stamp_sets_the_excluded_marks(tmp):
    specs, brd = _brd(tmp)
    prop, rec = _stamped(tmp, specs, brd, brd_key="BRD-1", excluded=["PRD-1-03"])
    assert stamp(prop, rec, excluded=["PRD-1-02", "PRD-1-03"]) == {"written": True}
    got = check(specs, prop, "BRD-1")
    assert got["excluded"] == ["PRD-1-02", "PRD-1-03"] and got["included"] == ["PRD-1-01"], got
    assert stamp(prop, rec, excluded=["PRD-1-02", "PRD-1-03"]) == {"written": False}
    try:
        stamp(prop, rec, excluded=["PRD-9-01"])
    except Unrunnable as e:
        assert "PRD-9-01" in str(e)
    else:
        raise AssertionError("an --excluded naming no slice of the record was accepted")


def case_failures_exit_2_never_a_traceback(tmp):
    import io
    specs, folder = _slice(tmp)
    prop = os.path.join(folder, "proposal.md")
    rec = os.path.join(tmp, "rec.txt")
    _put(rec, record(specs, folder, None, []))
    real = globals()["_write_whole"]

    def refuse(path, was, text):
        raise PermissionError(13, "Permission denied", path)

    globals()["_write_whole"] = refuse
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            code = main(["stamp", "--proposal", prop, "--record", rec])
    finally:
        globals()["_write_whole"] = real
    assert code == 2 and "proposal-record:" in err.getvalue(), (code, err.getvalue())
    try:
        fd = os.open(os.path.join(folder, "grounding").encode() + b"/\xff.md", os.O_WRONLY | os.O_CREAT, 0o644)
    except OSError as e:
        # A filesystem that holds only UTF-8 names (macOS APFS) refuses the name, so the
        # case it guards against cannot arise there; Linux still runs it.
        if e.errno != errno.EILSEQ:
            raise
        return
    os.close(fd)
    err = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
        code = main(["record", "--specs", specs, "--folder", folder])
    assert code == 2 and "proposal-record:" in err.getvalue(), (code, err.getvalue())


def case_a_parent_with_a_comment_or_an_indent_is_still_the_parent(tmp):
    specs, brd = _brd(tmp)
    _put(os.path.join(brd, "PRD-1-04", "brd-link.md"), "---\nkind: brd\nparent: BRD-1   # carved 2026-10\n---\n")
    _put(os.path.join(brd, "PRD-1-05", "brd-link.md"), "---\n  kind: brd\n  parent: 'BRD-1'\n---\n")
    assert slices(brd, "BRD-1") == ["PRD-1-01", "PRD-1-02", "PRD-1-03", "PRD-1-04", "PRD-1-05"], slices(brd, "BRD-1")


def case_a_legacy_named_prd_is_no_input(tmp):
    # addressing section 5's fallback covers the folder name only: a <KEY>_<slug>.md PRD is renamed to prd.md before pricing
    specs, folder = _slice(tmp)
    os.remove(os.path.join(folder, "prd.md"))
    _put(os.path.join(folder, "PRD-1-01_orders.md"), "# PRD\n")
    _put(os.path.join(folder, "PRD-1-01_ARD.md"), "# ARD\n")
    got = slice_inputs(specs, folder)
    assert "PRD-1-01_orders.md" not in got and "PRD-1-01_ARD.md" not in got, sorted(got)


def case_umbrella_records_its_own_defect_sources(tmp):
    specs, brd = _brd(tmp)
    for rel in ("code-defect-log.md", "grounding/code-grounding.md", "self-review-20261001.md"):
        _put(os.path.join(brd, rel), "x\n")
    prop, _ = _stamped(tmp, specs, brd, brd_key="BRD-1")
    entries = parse(_read(prop), True)["entries"]
    for rel in ("code-defect-log.md", "grounding/code-grounding.md", "self-review-20261001.md"):
        assert rel in entries, sorted(entries)
    _put(os.path.join(brd, "grounding", "code-grounding.md"), "y\n")
    assert check(specs, prop, "BRD-1")["changed"] == ["grounding/code-grounding.md"]


def case_umbrella_reports_stale_and_unrecorded_included_slices(tmp):
    specs, brd = _brd(tmp)
    s1 = os.path.join(brd, "PRD-1-01")
    _put(os.path.join(s1, "prd.md"), "# PRD\n")
    _stamped(tmp, specs, s1)
    prop, _ = _stamped(tmp, specs, brd, brd_key="BRD-1", excluded=["PRD-1-03"])
    got = check(specs, prop, "BRD-1")
    assert got["current"] is True and got["stale_slices"] == {} and got["unrecorded_slices"] == ["PRD-1-02"], got
    _put(os.path.join(s1, "prd.md"), "# PRD, edited\n")
    got = check(specs, prop, "BRD-1")
    assert got["current"] is False and got["changed"] == [] and got["stale_slices"] == {"PRD-1-01": ["prd.md changed"]}, got


def case_an_excluded_unpriced_slice_is_watched_through_its_own_inputs(tmp):
    specs, brd = _brd(tmp)
    s3 = os.path.join(brd, "PRD-1-03")
    _put(os.path.join(s3, "prd.md"), "# PRD\n")
    prop, rec = _stamped(tmp, specs, brd, brd_key="BRD-1", excluded=["PRD-1-02", "PRD-1-03"])
    entries = parse(_read(prop), True)["entries"]
    assert "PRD-1-03/prd.md" in entries and not any(k.startswith("PRD-1-02/") and k.endswith("prd.md") for k in entries), sorted(entries)
    assert check(specs, prop, "BRD-1")["current"] is True
    _put(os.path.join(s3, "grounding", "code-grounding.md"), "verified\n")
    got = check(specs, prop, "BRD-1")
    assert got["current"] is False and got["added"] == ["PRD-1-03/grounding/code-grounding.md"], got
    try:
        stamp(prop, rec, excluded=["PRD-1-02"])
    except Unrunnable as e:
        assert "PRD-1-03" in str(e)
    else:
        raise AssertionError("stamp re-marked a slice whose inputs the record holds instead of a proposal")


def case_a_symlink_counts_as_what_it_points_at(tmp):
    specs, folder = _slice(tmp)
    shared = os.path.join(tmp, "shared")
    _put(os.path.join(shared, "extra-grounding.md"), "shared finding\n")
    os.symlink(shared, os.path.join(folder, "grounding", "shared"))
    os.symlink(os.path.join(folder, "grounding"), os.path.join(folder, "grounding", "sub", "loop"))
    os.symlink(os.path.join(tmp, "nowhere.md"), os.path.join(folder, "grounding", "dangling.md"))
    got = slice_inputs(specs, folder)
    assert "grounding/shared/extra-grounding.md" in got and "grounding/dangling.md" not in got, sorted(got)
    assert not any("/loop/" in k for k in got), sorted(got)
    prop, _ = _stamped(tmp, specs, folder)
    _put(os.path.join(shared, "extra-grounding.md"), "shared finding, revised\n")
    _put(os.path.join(folder, "prd.md"), "# PRD, edited through the link's target\n")
    got = check(specs, prop, None)
    assert got["changed"] == ["grounding/link.md", "grounding/shared/extra-grounding.md", "prd.md"], got


def _baselined(tmp, specs, folder, baseline):
    prop = os.path.join(folder, "proposal.md")
    _put(prop, "# Proposal\n")
    rec = os.path.join(tmp, "rec.txt")
    _put(rec, record(specs, folder, None, [], baseline=baseline))
    stamp(prop, rec)
    return prop


def case_a_baseline_inside_the_specs_root_is_watched(tmp):
    specs, folder = _slice(tmp)
    baseline = os.path.join(specs, "estimates", "prior.md")
    _put(baseline, "prior: 400h\n")
    prop = _baselined(tmp, specs, folder, baseline)
    assert re.search(r"^\$SPECS_PATH/estimates/prior\.md [0-9a-f]{40} baseline$", _read(prop), re.M), _read(prop)
    assert check(specs, prop, None)["current"] is True
    _put(baseline, "prior: 450h\n")
    assert check(specs, prop, None)["changed"] == ["$SPECS_PATH/estimates/prior.md"]
    os.remove(baseline)
    got = check(specs, prop, None)
    assert got["current"] is True and got["removed"] == [] and got["unverifiable"] == ["$SPECS_PATH/estimates/prior.md"], got


def case_a_baseline_inside_the_folder_moves_with_it(tmp):
    specs, folder = _slice(tmp)
    _put(os.path.join(folder, "revisions", "PRD-1-01_proposal_20260901.md"), "an earlier estimate\n")
    prop = _baselined(tmp, specs, folder, os.path.join(folder, "revisions", "PRD-1-01_proposal_20260901.md"))
    assert re.search(r"^revisions/PRD-1-01_proposal_20260901\.md [0-9a-f]{40} baseline$", _read(prop), re.M)
    _git(specs, "add", "-A")
    _git(specs, "commit", "-q", "-m", "c")
    moved = os.path.join(os.path.dirname(folder), "PRD-1-01-renamed")
    _git(specs, "mv", os.path.relpath(folder, specs), os.path.relpath(moved, specs))
    assert check(specs, os.path.join(moved, "proposal.md"), None)["current"] is True


def case_a_baseline_outside_the_specs_root_is_recorded_but_not_checked(tmp):
    specs, folder = _slice(tmp)
    baseline = os.path.join(tmp, "elsewhere", "prior-estimate.md")
    _put(baseline, "prior: 400h\n")
    link = os.path.join(specs, "estimates", "prior-link.md")
    os.makedirs(os.path.dirname(link))
    os.symlink(baseline, link)
    for given in (baseline, os.path.relpath(baseline)):
        prop = _baselined(tmp, specs, folder, given)
        text = _read(prop)
        assert re.search(r"^<outside> [0-9a-f]{40} baseline$", text, re.M) and "elsewhere" not in text, text
        got = check(specs, prop, None)
        assert got["current"] is True and got["unverifiable"] == ["<outside>"], got
    prop = _baselined(tmp, specs, folder, link)
    assert "\n$SPECS_PATH/estimates/prior-link.md " in _read(prop), "a link under the root is recorded where it sits"
    for bad in (os.path.join(folder, "proposal.md"), os.path.join(folder, "proposal-brief.md")):
        _put(bad, "x\n")
        try:
            record(specs, folder, None, [], baseline=bad)
        except Unrunnable as e:
            assert "rewrites" in str(e), e
        else:
            raise AssertionError("this run's own output was accepted as its baseline: %s" % bad)
    try:
        record(specs, os.path.dirname(folder), "BRD-1", [], baseline=baseline)
    except Unrunnable:
        pass
    else:
        raise AssertionError("an umbrella record accepted --baseline")


def case_a_baseline_flag_belongs_to_one_slice_line(tmp):
    specs, folder = _slice(tmp)
    prop, _ = _stamped(tmp, specs, folder)
    pid = re.search(r"^prd\.md ([0-9a-f]{40})$", _read(prop), re.M).group(1)
    for name, text in (("two baselines", _read(prop).replace("prd.md %s\n" % pid, "prd.md %s baseline\na.md %s baseline\n" % (pid, pid))),):
        _put(prop, text)
        assert check(specs, prop, None)["reason"] == "unreadable", name
    specs2, brd = _brd(os.path.join(tmp, "u"))
    uprop, _ = _stamped(tmp, specs2, brd, brd_key="BRD-1")
    _put(uprop, re.sub(r"^(coverage-ledger\.md [0-9a-f]{40})$", r"\1 baseline", _read(uprop), flags=re.M))
    assert check(specs2, uprop, "BRD-1")["reason"] == "unreadable"


def case_the_walk_order_never_decides_the_record(tmp):
    specs, folder = _slice(tmp)
    _put(os.path.join(folder, "grounding", "run-3", "code-grounding.md"), "run 3\n")
    os.symlink("run-3", os.path.join(folder, "grounding", "latest"))
    os.symlink("run-3", os.path.join(folder, "grounding", "zz-latest"))
    plain = sorted(slice_inputs(specs, folder))
    real_scandir = os.scandir

    class Reversed:
        def __init__(self, path):
            self._it = real_scandir(path)
            self._entries = list(self._it)[::-1]

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            self._it.close()

        def __iter__(self):
            return iter(self._entries)

        def __next__(self):
            if not self._entries:
                raise StopIteration
            return self._entries.pop(0)

        def close(self):
            self._it.close()

    os.scandir = Reversed
    try:
        flipped = sorted(slice_inputs(specs, folder))
    finally:
        os.scandir = real_scandir
    assert plain == flipped, (plain, flipped)
    assert "grounding/latest/code-grounding.md" in plain, plain


def case_a_link_up_the_tree_is_not_followed(tmp):
    specs, folder = _slice(tmp)
    os.symlink("..", os.path.join(folder, "grounding", "slice"))
    os.symlink(os.path.dirname(folder), os.path.join(folder, "grounding", "brd"))
    got = slice_inputs(specs, folder)
    assert not any(k.startswith(("grounding/slice/", "grounding/brd/")) for k in got), sorted(got)
    prop, _ = _stamped(tmp, specs, folder)
    assert check(specs, prop, None)["current"] is True


def case_symlinked_inputs_are_read_through(tmp):
    specs, folder = _slice(tmp)
    store = os.path.join(tmp, "store")
    for rel in ("grounding/code-grounding.md", "EPIC-1-01-orders/epic.md", "prd.md"):
        src = os.path.join(folder, rel)
        dst = os.path.join(store, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        os.replace(src, dst)
    os.replace(os.path.join(folder, "grounding"), os.path.join(store, "grounding-rest"))
    for name in os.listdir(os.path.join(store, "grounding-rest")):
        os.replace(os.path.join(store, "grounding-rest", name), os.path.join(store, "grounding", name))
    os.symlink(os.path.join(store, "grounding"), os.path.join(folder, "grounding"))
    os.replace(os.path.join(folder, "EPIC-1-01-orders"), os.path.join(store, "EPIC-1-01-orders-rest"))
    os.symlink(os.path.join(store, "EPIC-1-01-orders"), os.path.join(folder, "EPIC-1-01-orders"))
    os.symlink(os.path.join(store, "prd.md"), os.path.join(folder, "prd.md"))
    got = slice_inputs(specs, folder)
    for key in ("grounding/code-grounding.md", "EPIC-1-01-orders/epic.md", "prd.md"):
        assert key in got, (key, sorted(got))
    prop, _ = _stamped(tmp, specs, folder)
    _put(os.path.join(store, "grounding", "code-grounding.md"), "edited at the target\n")
    assert "grounding/code-grounding.md" in check(specs, prop, None)["changed"]


def case_the_umbrella_carries_its_slices_unverifiable_inputs(tmp):
    specs, brd = _brd(tmp)
    s1 = os.path.join(brd, "PRD-1-01")
    _put(os.path.join(s1, "prd.md"), "# PRD\n")
    outside = os.path.join(tmp, "elsewhere", "prior.md")
    _put(outside, "prior\n")
    _baselined(tmp, specs, s1, outside)
    prop, _ = _stamped(tmp, specs, brd, brd_key="BRD-1")
    got = check(specs, prop, "BRD-1")
    assert got["current"] is True and got["unverifiable_slices"] == {"PRD-1-01": ["<outside>"]}, got

def case_markdown_in_any_case_counts_and_a_dotdot_line_reads_removed(tmp):
    specs, folder = _slice(tmp)
    _put(os.path.join(folder, "grounding", "LEGACY.MD"), "x\n")
    assert "grounding/LEGACY.MD" in slice_inputs(specs, folder)
    prop, _ = _stamped(tmp, specs, folder)
    pid = re.search(r"^prd\.md ([0-9a-f]{40})$", _read(prop), re.M).group(1)
    # N4: a line whose path no system can open as one file under the folder is an input no longer
    # present -- never joined into a path, so a file a join would find is never read for it
    _put(os.path.join(folder, "x:y.md"), "a file a join would find\n")
    for bad in ("$SPECS_PATH/../outside.md %s baseline" % pid, "../prd.md %s" % pid, "grounding/../prd.md %s" % pid,
                "x:y.md %s baseline" % pid, "grounding/x:y.md %s" % pid, "grounding/a\\b.md %s" % pid,
                "grounding/con.md %s" % pid, "grounding/sub./x.md %s" % pid):
        path = bad.split(" ")[0]
        _put(prop, _read(prop).replace("prd.md %s\n" % pid, "prd.md %s\n%s\n" % (pid, bad)))
        got = check(specs, prop, None)
        assert got["basis"] == "content" and got["current"] is False and got["removed"] == [path], (bad, got)
        assert path not in got.get("unverifiable", []), (bad, got)
        _stamped(tmp, specs, folder)

def _aged(*paths):
    """Ten seconds old, as a file is by the time somebody stores it, so that no clock decides what a case shows."""
    for path in paths:
        os.utime(path, ns=(os.stat(path).st_mtime_ns - 10**10,) * 2)


def _commit(specs):
    _git(specs, "add", "-A")
    _git(specs, "commit", "-q", "-m", "c")
    return _git(specs, "rev-parse", "HEAD").strip()


def _commit_named(specs, rel, data):
    """Commit `specs` with `data` at `rel`, bytes under it. A file system may refuse a name that is not UTF-8, as macOS
    does: the file is then staged into the index alone, so the commit holds the name on every system. Where it takes the
    name, the file stays, for a read of the working tree to meet."""
    path, held = os.path.join(os.fsencode(specs), rel), True
    try:
        with open(path, "wb") as fh:
            fh.write(data)
    except OSError as e:
        if e.errno != errno.EILSEQ:
            raise
        held = False
    _git(specs, "add", "-A")
    if not held:
        oid = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=specs, check=True, input=data,
                             capture_output=True).stdout.strip()
        subprocess.run(["git", "update-index", "-z", "--add", "--index-info"], cwd=specs, check=True,
                       input=b"100644 " + oid + b"\t" + rel + b"\0", capture_output=True)
    _git(specs, "commit", "-q", "-m", "c")
    return _git(specs, "rev-parse", "HEAD").strip()


def _at(specs, commit, rel):
    return _git(specs, "rev-parse", "%s:./%s" % (commit, rel)).strip()


def _entries(text, umbrella=False):
    return {path: entry[0] for path, entry in parse(text, umbrella)["entries"].items()}


def case_record_at_the_ref_holds_the_refs_blobs(tmp):
    specs, folder = _slice(tmp)
    head = _commit(specs)
    rel = os.path.relpath(folder, specs)
    _put(os.path.join(folder, "prd.md"), "# PRD, edited and not committed\n")
    got = _entries(record(specs, folder, None, [], ref=head))
    # the link is a symlink at the ref, not a file: no input there, as the working tree's walk would read through it
    assert sorted(got) == [k for k in SLICE_EXPECTED if k != "grounding/link.md"], sorted(got)
    assert got["prd.md"] == _at(specs, head, rel + "/prd.md"), got["prd.md"]
    assert got["decisions.md"] == _at(specs, head, rel + "/decisions.md")
    assert got[PROFILE_TOKEN] == _git(specs, "hash-object", "--", PROFILE_REL).strip(), "the profile is the working tree's"


def case_check_at_the_ref_compares_with_the_ref(tmp):
    specs, folder = _slice(tmp)
    head = _commit(specs)
    prop = os.path.join(folder, "proposal.md")
    rec = os.path.join(tmp, "rec.txt")
    _put(rec, record(specs, folder, None, [], ref=head))
    stamp(prop, rec)  # the proposal a run wrote and has not handed off: its record is the working copy's
    assert check(specs, prop, None, ref=head, working_copy=True)["current"] is True
    _put(os.path.join(folder, "decisions.md"), "# Decision register, edited and not committed\n")
    _put(os.path.join(folder, "ard.md"), "an ARD on no branch\n")
    got = check(specs, prop, None, ref=head, working_copy=True)
    assert got["current"] is True, ("a working copy the ref does not hold moved the verdict", got)
    assert check(specs, prop, None)["current"] is False, "the working-tree check still sees the edit"
    _git(specs, "add", "--", os.path.relpath(os.path.join(folder, "decisions.md"), specs),
         os.path.relpath(os.path.join(folder, "ard.md"), specs))
    _git(specs, "commit", "-q", "-m", "landed")
    got = check(specs, prop, None, ref="HEAD", working_copy=True)
    assert got["current"] is False and got["changed"] == ["decisions.md"] and got["added"] == ["ard.md"], got
    assert check(specs, prop, None, ref=head, working_copy=True)["current"] is True, "a pinned commit does not move"


def case_an_input_only_in_the_working_tree_is_not_in_the_set(tmp):
    specs, folder = _slice(tmp)
    head = _commit(specs)
    _put(os.path.join(folder, "ard.md"), "untracked\n")
    _put(os.path.join(folder, "grounding", "late-grounding.md"), "staged, never committed\n")
    _git(specs, "add", "--", os.path.relpath(os.path.join(folder, "grounding", "late-grounding.md"), specs))
    _put(os.path.join(folder, "EPIC-1-02-pay", "epic.md"), "an Epic on no branch\n")
    got = _entries(record(specs, folder, None, [], ref=head))
    for rel in ("ard.md", "grounding/late-grounding.md", "EPIC-1-02-pay/epic.md"):
        assert rel not in got, (rel, sorted(got))


def case_a_differing_input_uses_the_refs_blob(tmp):
    specs, folder = _slice(tmp)
    head = _commit(specs)
    rel = os.path.relpath(folder, specs)
    _put(os.path.join(folder, "grounding", "code-grounding.md"), "cg, edited\n")
    os.remove(os.path.join(folder, "specification.md"))
    _git(specs, "rm", "-q", "--cached", "--", rel + "/interview/round-1.md")
    _put(os.path.join(folder, "interview", "round-1.md"), "r1, untracked and edited\n")
    got = _entries(record(specs, folder, None, [], ref=head))
    for name in ("grounding/code-grounding.md", "specification.md", "interview/round-1.md"):
        assert got[name] == _at(specs, head, rel + "/" + name), name
    into = os.path.join(tmp, "landed")
    out = land(specs, folder, None, [], head, into)
    assert out["commit"] == head, out
    assert out["differs"] == sorted(rel + "/" + n for n in ("grounding/code-grounding.md", "interview/round-1.md",
                                                             "specification.md")), out
    assert _read(os.path.join(into, "grounding", "code-grounding.md")) == "cg\n"
    assert _read(os.path.join(into, "specification.md")) == "spec\n"
    assert not os.path.exists(os.path.join(into, "proposal.md")) and not os.path.exists(os.path.join(into, "brd-link.md"))


def case_land_names_what_did_not_land_and_passes_an_identical_untracked_copy(tmp):
    specs, folder = _slice(tmp)
    head = _commit(specs)
    rel = os.path.relpath(folder, specs)
    _put(os.path.join(folder, "ard.md"), "an ARD on no branch\n")
    _git(specs, "rm", "-q", "--cached", "--", rel + "/decisions.md")  # untracked now, its bytes the ref's
    into = os.path.join(tmp, "landed")
    out = land(specs, folder, None, [], head, into)
    assert out["not_landed"] == [rel + "/ard.md"], out
    assert out["not_regular"] == [rel + "/grounding/link.md"], "a symlink at the ref is no file, and is not unlanded"
    assert out["differs"] == [], out
    assert sorted(out["landed"]) == sorted(rel + "/" + k for k in SLICE_EXPECTED
                                           if k not in (PROFILE_TOKEN, "grounding/link.md")), out
    assert not os.path.exists(os.path.join(into, "ard.md"))
    assert _read(os.path.join(into, "EPIC-1-01-orders", "epic.md")) == "e\n"


def case_an_epics_specification_is_an_input_of_its_own(tmp):
    specs, folder = _slice(tmp)
    os.remove(os.path.join(folder, "grounding", "link.md"))
    for name in ("EPIC-1-01-orders/specification.md", "EPIC-1-01-orders/epic.md"):
        os.remove(os.path.join(folder, name))
    _put(os.path.join(folder, "EPIC-1-02-pay", "epic.md"), "e2\n")
    rel, prop = os.path.relpath(folder, specs), os.path.join(folder, "proposal.md")
    first = _commit(specs)
    rec = os.path.join(tmp, "rec.txt")
    _put(rec, record(specs, folder, None, [], ref=first))
    stamp(prop, rec)
    head = _commit(specs)
    assert check(specs, prop, None)["current"] is True and check(specs, prop, None, ref=head)["current"] is True
    # one beside its Epic's epic.md, and one in a folder that holds no epic.md
    news = ["EPIC-1-01-orders/specification.md", "EPIC-1-02-pay/specification.md"]
    for name in news:
        _put(os.path.join(folder, name), "# %s\n" % name)
    for name in ("EPIC-1-01-orders/notes/specification.md", "drafts/specification.md"):
        _put(os.path.join(folder, name), "of no Epic\n")
    assert check(specs, prop, None, ref=head)["current"] is True, "on no branch, it is no input"
    assert land(specs, folder, None, [], head, os.path.join(tmp, "a"))["not_landed"] == [rel + "/" + name for name in news]
    got = check(specs, prop, None)
    assert got["current"] is False and got["added"] == news and got["changed"] == got["removed"] == [], got
    head = _commit(specs)
    got = check(specs, prop, None, ref=head)
    assert got["current"] is False and got["added"] == news and got["changed"] == got["removed"] == [], got
    assert record(specs, folder, None, [], ref=head) == record(specs, folder, None, []), "the disk and the commit disagree"
    assert _entries(record(specs, folder, None, [], ref=head))[news[0]] == _at(specs, head, rel + "/" + news[0])
    into = os.path.join(tmp, "b")
    assert rel + "/" + news[1] in land(specs, folder, None, [], head, into)["landed"] and _read(os.path.join(into, news[1])) == "# %s\n" % news[1]
    # an umbrella watches an excluded slice that holds no proposal through its inputs, these among them
    specs, brd = _brd(os.path.join(tmp, "u"))
    prop, _ = _stamped(tmp, specs, brd, "BRD-1", ["PRD-1-03"])
    _put(os.path.join(brd, "PRD-1-03", news[0]), "one\n")
    _put(os.path.join(brd, "PRD-1-01", news[0]), "priced, and its proposal watched in its place\n")
    _put(os.path.join(brd, news[0]), "in no slice\n")
    head = _commit(specs)
    for ref in (None, head):
        assert check(specs, prop, "BRD-1", ref=ref, working_copy=True)["added"] == ["PRD-1-03/" + news[0]], ref


def case_a_non_git_tree_falls_back_to_the_working_tree(tmp):
    specs, folder = _slice(tmp, git=False)
    assert record(specs, folder, None, [], ref="origin/main") == record(specs, folder, None, [])
    prop, _ = _stamped(tmp, specs, folder)
    assert check(specs, prop, None, ref="origin/main")["current"] is True
    _put(os.path.join(folder, "prd.md"), "# PRD, edited\n")
    assert check(specs, prop, None, ref="origin/main")["changed"] == ["grounding/link.md", "prd.md"]
    into = os.path.join(tmp, "landed")
    assert land(specs, folder, None, [], "origin/main", into) == {"commit": None, "landed": [], "not_landed": [],
                                                                  "not_regular": [], "differs": [], "unread": [], "unrecordable": []}
    assert not os.path.exists(into), "a non-git tree has no other copy, so nothing is written"


def case_a_non_git_tree_passes_over_a_name_no_proposal_can_record(tmp):
    # N4 on a specs tree that is no git repository: there is no other copy and no land to name one, so
    # such a name on disk is passed over unnamed -- never recorded, and its arrival moves no verdict
    specs, folder = _slice(tmp, git=False)
    want = record(specs, folder, None, [])
    prop, _ = _stamped(tmp, specs, folder)
    for name in ("grounding/x:y.md", "grounding/con.md", "grounding/sub./x.md"):
        _put(os.path.join(folder, name), "x\n")
        assert record(specs, folder, None, [], ref="origin/main") == want, name
        got = check(specs, prop, None, ref="origin/main")
        assert got["current"] is True and got["added"] == [], (name, got)
        os.remove(os.path.join(folder, name))
    specs2, brd = _brd(os.path.join(tmp, "u"))
    shutil.rmtree(os.path.join(specs2, ".git"))
    uwant = record(specs2, brd, "BRD-1", ["PRD-1-03"])
    uprop, _ = _stamped(tmp, specs2, brd, "BRD-1", ["PRD-1-03"])
    _put(os.path.join(brd, "grounding", "aux.md"), "x\n")
    assert record(specs2, brd, "BRD-1", ["PRD-1-03"]) == uwant
    got = check(specs2, uprop, "BRD-1", ref="origin/main")
    assert got["current"] is True and got["added"] == [], got

def case_the_ref_and_the_working_tree_agree_on_a_clean_tree(tmp):
    specs, folder = _slice(tmp)
    os.remove(os.path.join(folder, "grounding", "link.md"))
    head = _commit(specs)
    assert record(specs, folder, None, [], ref=head) == record(specs, folder, None, [])
    specs2, brd = _brd(os.path.join(tmp, "u"))
    for rel in ("PRD-1-03/prd.md", "PRD-1-03/grounding/code-grounding.md", "code-defect-log.md",
                "grounding/code-grounding.md", "self-review-20261001.md"):
        _put(os.path.join(brd, rel), "x\n")
    head2 = _commit(specs2)
    assert (record(specs2, brd, "BRD-1", ["PRD-1-03"], ref=head2, included=["PRD-1-01", "PRD-1-02"])
            == record(specs2, brd, "BRD-1", ["PRD-1-03"])), "the two enumerations disagree"


def case_an_umbrella_at_the_ref(tmp):
    specs, brd = _brd(tmp)
    _put(os.path.join(brd, "PRD-1-01", "prd.md"), "---\ndepends_on: []\n---\n# PRD\n")
    head = _commit(specs)
    _put(os.path.join(brd, "PRD-1-01", "proposal.md"), "p1, re-priced on no branch\n")
    _put(os.path.join(brd, "PRD-1-04", "brd-link.md"), "---\nkind: brd\nkey: PRD-1-04\nparent: BRD-1\n---\n")
    both = ["PRD-1-01", "PRD-1-02"]
    got = _entries(record(specs, brd, "BRD-1", ["PRD-1-03", "PRD-1-04"], ref=head, included=both), umbrella=True)
    assert "PRD-1-04/brd-link.md" not in got, "a slice carved on no branch has no line"
    assert got["PRD-1-01/proposal.md"] == _at(specs, head, "specifications/BRD-1/PRD-1-01/proposal.md")
    prop = os.path.join(brd, "proposal.md")
    _put(prop, "# Umbrella\n")
    rec = os.path.join(tmp, "rec.txt")
    _put(rec, record(specs, brd, "BRD-1", ["PRD-1-03", "PRD-1-04"], ref=head, included=both))
    stamp(prop, rec)
    got = check(specs, prop, "BRD-1", ref=head, working_copy=True)
    assert got["current"] is True and got["included"] == ["PRD-1-01", "PRD-1-02"], got
    into = os.path.join(tmp, "landed")
    out = land(specs, brd, "BRD-1", ["PRD-1-03", "PRD-1-04"], head, into, included=both)
    root = "specifications/BRD-1/"
    assert out["differs"] == [root + "PRD-1-01/proposal.md"], out
    assert out["not_landed"] == [root + "PRD-1-04/brd-link.md"], out
    assert _read(os.path.join(into, "PRD-1-01", "proposal.md")) == "p1\n"
    assert _read(os.path.join(into, "PRD-1-01", "prd.md")).startswith("---\ndepends_on"), "an included slice's prd.md is landed"
    assert root + "PRD-1-01/prd.md" in out["landed"], out
    try:
        record(specs, brd, "BRD-1", ["PRD-9-01"], ref=head, included=both)
    except Unrunnable as e:
        assert "not a slice" in str(e), e
    else:
        raise AssertionError("an --excluded naming no slice anywhere was accepted")


def case_a_ref_that_names_no_commit_cannot_run(tmp):
    specs, folder = _slice(tmp)
    _commit(specs)
    for call in (lambda: record(specs, folder, None, [], ref="origin/nowhere"),
                 lambda: land(specs, folder, None, [], "origin/nowhere", os.path.join(tmp, "x"))):
        try:
            call()
        except Unrunnable as e:
            assert "origin/nowhere" in str(e), e
        else:
            raise AssertionError("a ref naming no commit was accepted")


def _git_in(cwd, data, *args):
    return subprocess.run(["git", "-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid", "-c", "maintenance.auto=false", *args],
                          cwd=cwd, check=True, capture_output=True, input=data).stdout


def _crafted(specs, files, parent="HEAD"):
    """A commit on top of parent whose tree is parent's plus files ({path: bytes}), built with git mktree so
    a name git's own index refuses -- '..' among them -- can sit in it. Returns the commit."""
    tree = {}
    for path, data in files.items():
        node, parts = tree, path.split("/")
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        node[parts[-1]] = _git_in(specs, data, "hash-object", "-w", "--stdin").strip().decode()

    def build(node, base):
        lines = []
        old = {}
        if base:
            for item in _git_in(specs, b"", "ls-tree", "-z", base).split(b"\0"):
                if item:
                    meta, name = item.split(b"\t", 1)
                    old[name.decode("utf-8", "surrogateescape")] = meta.decode().split()
        for name, (mode, kind, oid) in old.items():
            if name not in node:
                lines.append(b"%s %s %s\t%s" % (mode.encode(), kind.encode(), oid.encode(), os.fsencode(name)))
        for name, sub in node.items():
            if isinstance(sub, dict):
                prior = old.get(name)
                oid = build(sub, prior[2] if prior and prior[1] == "tree" else None)
                lines.append(b"040000 tree %s\t%s" % (oid.encode(), os.fsencode(name)))
            else:
                lines.append(b"100644 blob %s\t%s" % (sub.encode(), os.fsencode(name)))
        return _git_in(specs, b"\0".join(lines) + b"\0", "mktree", "-z").strip().decode()

    base = _git(specs, "rev-parse", parent + "^{tree}").strip()
    top = build(tree, base)
    return _git_in(specs, b"", "commit-tree", top, "-p", parent, "-m", "crafted").strip().decode()


def _refused(call, *words):
    try:
        call()
    except Unrunnable as e:
        for word in words:
            assert word in str(e), (word, str(e))
        return str(e)
    raise AssertionError("accepted, where it must refuse: " + " ".join(words))


def case_a_slice_only_the_ref_holds_is_never_recorded_as_included(tmp):
    # I1: a checkout behind the default branch lacks a slice the commit holds; the walk never saw it
    specs, brd = _brd(tmp)
    _put(os.path.join(brd, "PRD-1-05", "brd-link.md"), "---\nkind: brd\nkey: PRD-1-05\nparent: BRD-1\n---\n")
    _put(os.path.join(brd, "PRD-1-05", "proposal.md"), "p5\n")
    head = _commit(specs)
    shutil.rmtree(os.path.join(brd, "PRD-1-05"))  # the checkout as it stood before the slice landed
    walk = (["PRD-1-03"], ["PRD-1-01", "PRD-1-02"])
    for call in (lambda: record(specs, brd, "BRD-1", walk[0], ref=head, included=walk[1]),
                 lambda: land(specs, brd, "BRD-1", walk[0], head, os.path.join(tmp, "x"), included=walk[1])):
        _refused(call, "slices not checked out:", "PRD-1-05")
    assert not os.path.exists(os.path.join(tmp, "x")), "nothing is landed for a walk the commit outran"
    _refused(lambda: record(specs, brd, "BRD-1", walk[0], ref=head), "--included")
    _refused(lambda: record(specs, brd, "BRD-1", [], ref=head, included=["PRD-1-01", "PRD-1-05"]),
             "unsettled slices:", "PRD-1-02", "PRD-1-03")
    _refused(lambda: record(specs, brd, "BRD-1", ["PRD-1-03", "PRD-1-02"], ref=head,
                            included=["PRD-1-01", "PRD-1-02", "PRD-1-05"]), "PRD-1-02")
    _refused(lambda: record(specs, brd, "BRD-1", walk[0], ref=head, included=walk[1] + ["PRD-1-05", "PRD-7-01"]),
             "not a slice", "PRD-7-01")
    got = _entries(record(specs, brd, "BRD-1", walk[0], ref=head, included=walk[1] + ["PRD-1-05"]), umbrella=True)
    assert "PRD-1-05/proposal.md" in got, "named, a slice only the commit holds is recorded as the commit holds it"
    _put(os.path.join(brd, "PRD-1-06", "brd-link.md"), "---\nkind: brd\nkey: PRD-1-06\nparent: BRD-1\n---\n")
    out = land(specs, brd, "BRD-1", walk[0] + ["PRD-1-06"], head, os.path.join(tmp, "y"),
               included=walk[1] + ["PRD-1-05"])
    assert out["not_landed"] == ["specifications/BRD-1/PRD-1-06/brd-link.md"], "a slice carved on disk is listed"


def case_slices_settles_the_walk_before_any_question(tmp):
    # N2: brd-proposal Phase 2 settles the walk's slices against the default branch before it asks
    # anything; N1: the cause names both ways a checkout lacks a slice the default branch holds
    specs, brd = _brd(tmp)
    head = _commit(specs)
    assert settle(specs, brd, "BRD-1", head) == {"commit": head, "slices": ["PRD-1-01", "PRD-1-02", "PRD-1-03"]}
    _put(os.path.join(brd, "PRD-1-05", "brd-link.md"), "---\nkind: brd\nkey: PRD-1-05\nparent: BRD-1\n---\n")
    main = _commit(specs)
    _git(specs, "checkout", "-q", "-b", "brd/BRD-1-root-split")
    _git(specs, "rm", "-q", "-r", "--", os.path.join(brd, "PRD-1-05"))
    _commit(specs)  # removed on a branch, which is no commit behind main
    for got in (_refused(lambda: settle(specs, brd, "BRD-1", main), "slices not checked out:", "PRD-1-05"),
                _refused(lambda: record(specs, brd, "BRD-1", ["PRD-1-03"], ref=main,
                                        included=["PRD-1-01", "PRD-1-02"]), "slices not checked out:")):
        assert "behind" in got and "removed" in got and "not yet merged" in got, got
    assert settle(specs, brd, "BRD-1", "HEAD")["slices"] == ["PRD-1-01", "PRD-1-02", "PRD-1-03"]
    _git(specs, "checkout", "-q", main)
    assert settle(specs, brd, "BRD-1", main)["slices"] == ["PRD-1-01", "PRD-1-02", "PRD-1-03", "PRD-1-05"]
    _git(specs, "checkout", "-q", head)  # behind main
    _refused(lambda: settle(specs, brd, "BRD-1", main), "slices not checked out:", "PRD-1-05")
    # a slice carved only in the working tree is the walk's own; a non-git tree has no other copy
    _put(os.path.join(brd, "PRD-1-06", "brd-link.md"), "---\nkind: brd\nkey: PRD-1-06\nparent: BRD-1\n---\n")
    assert settle(specs, brd, "BRD-1", head)["slices"][-1] == "PRD-1-06"
    plain, pbrd = _brd(os.path.join(tmp, "plain"))
    shutil.rmtree(os.path.join(plain, ".git"))
    assert settle(plain, pbrd, "BRD-1", "main") == {"commit": None, "slices": ["PRD-1-01", "PRD-1-02", "PRD-1-03"]}
    me = [sys.executable, os.path.abspath(__file__)]
    r = subprocess.run(me + ["slices", "--specs", specs, "--folder", brd, "--brd-key", "BRD-1", "--ref", main],
                       capture_output=True, text=True)
    assert r.returncode == 2 and r.stderr.startswith("proposal-record: slices not checked out:"), r
    r = subprocess.run(me + ["slices", "--specs", specs, "--folder", brd, "--brd-key", "BRD-1", "--ref", head],
                       capture_output=True, text=True)
    assert r.returncode == 0 and json.loads(r.stdout)["commit"] == head, r


def case_check_names_a_working_copy_awaiting_its_landing(tmp):
    # N3: a slice stale at the default branch whose working copy is a re-priced proposal that reads
    # current there is one to land, not to price again
    specs, folder = _slice(tmp)
    os.remove(os.path.join(folder, "grounding", "link.md"))
    c0 = _commit(specs)
    prop = os.path.join(folder, "proposal.md")
    rec = os.path.join(tmp, "rec.txt")
    _put(prop, "# Proposal v1\n")
    _put(rec, record(specs, folder, None, [], ref=c0))
    stamp(prop, rec)
    c1 = _commit(specs)
    got = check(specs, prop, None, ref=c1)
    assert got["current"] is True and got["working_copy"] == "same", got
    _put(os.path.join(folder, "prd.md"), "# PRD v2\n")
    c2 = _commit(specs)
    got = check(specs, prop, None, ref=c2)
    assert got["current"] is False and got["working_copy"] == "same", got
    _put(prop, "# Proposal v2\n")
    _put(rec, record(specs, folder, None, [], ref=c2))
    stamp(prop, rec)  # re-priced on a branch, not yet landed
    got = check(specs, prop, None, ref=c2)
    assert got["current"] is False and got["working_copy"] == "current", got
    assert "working_copy" not in check(specs, prop, None, ref=c2, working_copy=True)
    _put(prop, _read(prop).replace("# Proposal v2", "# Proposal v2, edited"))
    assert check(specs, prop, None, ref=c2)["working_copy"] == "current", "a record current at the commit"
    _put(rec, record(specs, folder, None, [], ref=c1))
    stamp(prop, rec)  # a working copy priced against the older commit: stale there too
    assert check(specs, prop, None, ref=c2)["working_copy"] == "other"
    _put(prop, "# no record\n")
    assert check(specs, prop, None, ref=c2)["working_copy"] == "other"
    os.remove(prop)
    assert check(specs, prop, None, ref=c2)["working_copy"] == "other"
    _git(specs, "checkout", "-q", "--", ".")
    plain, pfolder = _slice(os.path.join(tmp, "plain"), git=False)
    pprop, _ = _stamped(tmp, plain, pfolder)
    assert "working_copy" not in check(plain, pprop, None, ref="HEAD")


def case_a_draft_is_never_current(tmp):
    # proposal-format section 4: a run writes `draft: true` in the frontmatter and takes it out once its review has ended
    specs, brd = _brd(tmp)
    folder = os.path.join(brd, "PRD-1-01")
    _put(os.path.join(folder, "prd.md"), "# PRD\n")
    head = _commit(specs)
    prop, rec = os.path.join(folder, "proposal.md"), os.path.join(tmp, "rec.txt")
    _put(rec, record(specs, folder, None, [], ref=head))

    def written(front, body="# Proposal\n"):
        _put(prop, front + body)
        stamp(prop, rec)
        return check(specs, prop, None, ref=head, working_copy=True)

    for front, body, draft in (("---\nkind: proposal\ndraft: true\n---\n", "# P\n", True), ("---\r\ndraft: 'True'  # not reviewed\r\n---\r\n", "# P\r\n", True),
                               ("\ufeff---\ndraft: true\n...\n", "# P\n", True),
                               ("---\nkind: proposal\n---\n", "\ndraft: true\n", False), ("---\ndraft: false\n---\n", "# P\n", False), ("---\nx-draft: true\n---\n", "# P\n", False),
                               ("draft: true\n", "# P\n", False), ("---\ndraft: true\n", "never closed\n", False)):
        got = written(front, body)
        assert got["basis"] == "content" and got["changed"] == got["added"] == got["removed"] == [], (front, got)
        assert (got["current"], got.get("draft")) == ((False, True) if draft else (True, None)), (front, got)
    # cut off before its record was written, or with one that does not parse
    for text, reason in (("---\ndraft: true\n---\n# P\n", "no-record"), ("---\ndraft: true\n---\n# P\n" + OPEN + "\nno id\n" + CLOSE + "\n", "unreadable")):
        _put(prop, text)
        got = check(specs, prop, None, ref=head, working_copy=True)
        assert (got["basis"], got["reason"], got.get("draft")) == ("none", reason, True), got
    # a finished one beside the draft of a re-pricing: the draft is no re-priced proposal that waits to be landed
    written("---\nkind: proposal\n---\n")
    head = _commit(specs)
    written("---\nkind: proposal\ndraft: true\n---\n", "# Priced again\n")
    got = check(specs, prop, None, ref=head)
    assert (got["current"], got.get("draft"), got["working_copy"]) == (True, None, "other"), got
    written("---\nkind: proposal\n---\n", "# Priced again\n")
    assert check(specs, prop, None, ref=head)["working_copy"] == "current"
    # one that was merged all the same: its folder's next run, and the umbrella that includes it, are told
    written("---\nkind: proposal\ndraft: true\n---\n")
    head = _commit(specs)
    got = check(specs, prop, None, ref=head)
    assert (got["current"], got.get("draft"), got["working_copy"]) == (False, True, "same"), got
    umbrella = os.path.join(brd, "proposal.md")
    _put(rec, record(specs, brd, "BRD-1", ["PRD-1-03"], ref=head, included=["PRD-1-01", "PRD-1-02"]))
    for front, draft, why in (("---\nkind: proposal\n---\n", None, "its slice is a draft"), ("---\ndraft: true\n---\n", True, "both are")):
        _put(umbrella, front + "# Umbrella\n")
        stamp(umbrella, rec)
        got = check(specs, umbrella, "BRD-1", ref=head, working_copy=True)
        assert (got["current"], got.get("draft"), got["stale_slices"], got["unrecorded_slices"]) == (False, draft, {"PRD-1-01": ["draft"]}, ["PRD-1-02"]), (why, got)
    _put(prop, "---\ndraft: true\n---\n# No record\n")
    head = _commit(specs)
    got = check(specs, umbrella, "BRD-1", ref=head, working_copy=True)
    assert (got["stale_slices"], got["unrecorded_slices"]) == ({"PRD-1-01": ["draft"]}, ["PRD-1-02"]), got


def case_an_archived_revision_is_held_to_its_folders_inputs(tmp):
    # proposal-format section 2: the copy the customer has can stand in revisions/ alone, and a run asks what moved since it was priced
    for git in (True, False):
        specs, folder = _slice(os.path.join(tmp, str(git)), git)
        os.remove(os.path.join(folder, "grounding", "link.md"))
        head = _commit(specs) if git else None
        prop, _ = _stamped(tmp, specs, folder)
        kept = os.path.join(folder, "revisions", "1-01_proposal_20261214.md")
        shutil.copy(prop, kept)
        _put(prop, "# A draft\n")
        want = {"basis": "content", "current": True, "changed": [], "added": [], "removed": []}
        assert check(specs, kept, None, ref=head, working_copy=git) == want, git
        _put(os.path.join(folder, "prd.md"), "# PRD, changed\n")
        head = _commit(specs) if git else None
        assert check(specs, kept, None, ref=head, working_copy=git)["changed"] == ["prd.md"], git
        if git:
            got = check(specs, kept, None, ref=head)  # as the commit holds it, which since the last commit it does
            assert got["changed"] == ["prd.md"] and got["working_copy"] == "same", got


def case_a_slice_name_at_the_ref_is_held_to_the_class(tmp):
    # I1 and M8: a name git's index refuses, put in a commit by mktree, never reaches a record or a landing
    specs, brd = _brd(tmp)
    _commit(specs)
    link = b"---\nkind: brd\nparent: BRD-1\n---\n"
    walk = (["PRD-1-03"], ["PRD-1-01", "PRD-1-02"])
    into = os.path.join(tmp, "deep", "landed")
    for name in ("..", "PRD 1-07", "x'y"):
        bad = _crafted(specs, {"specifications/BRD-1/%s/brd-link.md" % name: link,
                               "specifications/BRD-1/%s/proposal.md" % name: b"escaped\n"})
        for call in (lambda: record(specs, brd, "BRD-1", walk[0], ref=bad, included=walk[1] + [name]),
                     lambda: land(specs, brd, "BRD-1", walk[0], bad, into, included=walk[1] + [name])):
            _refused(call, "addressing")
        assert not os.path.exists(os.path.join(tmp, "deep")), "nothing is written"
    # the guards behind the class: record refuses every path land refuses, and land never writes outside --into
    for path in ("../proposal.md", "PRD-1-01/../../x.md", "./prd.md", "/etc/x.md", "a//b.md"):
        _refused(lambda: _recordable([path]), "cannot record")
    home = os.path.realpath(tmp)
    for path in ("../x.md", "a/../../x.md"):
        _refused(lambda: _landing(home, path), "outside --into")
    assert _landing(home, "PRD-1-01/proposal.md") == os.path.join(home, "PRD-1-01", "proposal.md")


def case_check_at_the_ref_reads_the_proposal_the_ref_holds(tmp):
    # I3: a slice's currency is its proposal's record as the default branch holds it, never the working copy's
    specs, brd = _brd(tmp)
    s1 = os.path.join(brd, "PRD-1-01")
    _put(os.path.join(s1, "prd.md"), "# PRD\n")
    head0 = _commit(specs)
    rec = os.path.join(tmp, "rec.txt")
    _put(rec, record(specs, s1, None, [], ref=head0))
    p1 = os.path.join(s1, "proposal.md")
    stamp(p1, rec)
    head = _commit(specs)
    assert check(specs, p1, None, ref=head)["current"] is True
    _put(p1, "p1, re-priced on no branch and not stamped\n")
    got = check(specs, p1, None, ref=head)
    assert got["basis"] == "content" and got["current"] is True, ("the working copy's record was read", got)
    assert check(specs, p1, None, ref=head, working_copy=True) == {"basis": "none", "reason": "no-record"}, \
        "--working-copy reads it"
    assert check(specs, p1, None)["reason"] == "no-record", "no --ref: the working copy"
    p2 = os.path.join(brd, "PRD-1-03", "proposal.md")
    _put(p2, _read(p1))
    assert check(specs, p2, None, ref=head) == {"basis": "none", "reason": "no-record"}, "the ref holds none"
    os.remove(p2)
    assert check(specs, p2, None, ref=head) == {"basis": "none", "reason": "no-record"}
    # the umbrella: each included slice's record is read as the commit holds it (mutation M7 reads the file)
    prop = os.path.join(brd, "proposal.md")
    _put(prop, "# Umbrella\n")
    _put(rec, record(specs, brd, "BRD-1", ["PRD-1-03"], ref=head, included=["PRD-1-01", "PRD-1-02"]))
    stamp(prop, rec)
    got = check(specs, prop, "BRD-1", ref=head, working_copy=True)
    assert got["current"] is True and got["stale_slices"] == {} and got["unrecorded_slices"] == ["PRD-1-02"], got
    assert check(specs, prop, "BRD-1", ref=head) == {"basis": "none", "reason": "no-record"}, "the umbrella too"


def case_a_name_that_is_not_utf8_at_the_ref(tmp):
    # M4: only an input whose name is not UTF-8 stops the run; any other such name at the ref is passed over
    specs, folder = _slice(tmp)
    os.remove(os.path.join(folder, "grounding", "link.md"))
    rel = os.fsencode(os.path.relpath(folder, specs))
    head = _commit_named(specs, rel + b"/notes-\xff.txt", b"not an input\n")
    # both reads pass over it: the ref's, and the working tree's where the file system holds the name
    assert record(specs, folder, None, [], ref=head) == record(specs, folder, None, [])
    named = rel + b"/grounding/\xfe-grounding.md"
    head = _commit_named(specs, named, b"an input\n")
    if os.path.lexists(os.path.join(os.fsencode(specs), named)):
        os.remove(os.path.join(os.fsencode(specs), named))
    _refused(lambda: record(specs, folder, None, [], ref=head), "not UTF-8")
    _refused(lambda: land(specs, folder, None, [], head, os.path.join(tmp, "x")), "not UTF-8")


def case_land_names_a_symlink_at_the_ref_apart(tmp):
    # M5: an input the default branch holds as a symlink is not unlanded: merging changes nothing
    specs, folder = _slice(tmp)
    _put(os.path.join(specs, "shared", "x.md"), "shared\n")
    os.symlink(os.path.join("..", "..", "..", "..", "shared"), os.path.join(folder, "grounding", "ext"))
    head = _commit(specs)
    rel = os.path.relpath(folder, specs)
    assert "grounding/ext/x.md" in slice_inputs(specs, folder), "the working tree reads through the link"
    out = land(specs, folder, None, [], head, os.path.join(tmp, "x"))
    assert out["not_regular"] == [rel + "/grounding/ext", rel + "/grounding/link.md"], out
    assert out["not_landed"] == [], out


def _files(top):
    return sorted(os.path.relpath(os.path.join(d, f), top) for d, _, names in os.walk(top) for f in names)


def case_a_name_no_proposal_can_record_is_no_input(tmp):
    # M10, N4, N5: a name some system reads as a separator, a drive, a stream or a device is no input,
    # at the commit (git reads one out of a crafted tree although a Windows checkout refuses it) or on
    # disk: never recorded and never written, named by land, and the run goes on
    specs, folder = _slice(tmp)
    os.remove(os.path.join(folder, "grounding", "link.md"))
    head = _commit(specs)
    rel = os.path.relpath(folder, specs).replace(os.sep, "/")
    prop, _ = _stamped(tmp, specs, folder)
    want = record(specs, folder, None, [], ref=head)
    clean = land(specs, folder, None, [], head, os.path.join(tmp, "clean"))
    into = os.path.join(tmp, "deep", "landed")
    names = ("grounding/a\\..\\..\\x.md", "grounding/x:y.md", "grounding/C:x.md", "EPIC-1:2/epic.md",
             "grounding/con.md", "grounding/AUX.tar.md", "grounding/sub./x.md", "grounding/sub /x.md",
             "grounding/lpt1/x.md")
    for name in names:
        bad = _crafted(specs, {rel + "/" + name: b"crafted\n"}, parent=head)
        assert record(specs, folder, None, [], ref=bad) == want, name
        got = land(specs, folder, None, [], bad, into)
        assert got["unrecordable"] == [rel + "/" + name], (name, got)
        assert {k: v for k, v in got.items() if k not in ("commit", "unrecordable")} == \
            {k: v for k, v in clean.items() if k not in ("commit", "unrecordable")}, (name, got, clean)
        assert _files(into) == _files(os.path.join(tmp, "clean")), (name, _files(into))
        got = check(specs, prop, None, ref=bad, working_copy=True)
        assert got["basis"] == "content" and got["current"] is True, (name, got)
        shutil.rmtree(os.path.join(tmp, "deep"))
    # on disk: a real file of that name is passed over by record, and land names it beside the rest
    _put(os.path.join(folder, "grounding", "x:y.md"), "a colon is a file name here\n")
    _put(os.path.join(folder, "grounding", "nul.md"), "so is nul\n")
    assert record(specs, folder, None, [], ref=head) == want
    got = land(specs, folder, None, [], head, into)
    assert got["unrecordable"] == [rel + "/grounding/nul.md", rel + "/grounding/x:y.md"], got
    assert got["not_landed"] == [], got
    assert check(specs, prop, None, ref=head, working_copy=True)["current"] is True
    os.remove(os.path.join(folder, "grounding", "x:y.md"))
    os.remove(os.path.join(folder, "grounding", "nul.md"))
    # an umbrella: the same, its own grounding and an included slice's name alike
    specs2, brd = _brd(os.path.join(tmp, "u"))
    head2 = _commit(specs2)
    walk = (["PRD-1-03"], ["PRD-1-01", "PRD-1-02"])
    uwant = record(specs2, brd, "BRD-1", walk[0], ref=head2, included=walk[1])
    uprop, urec = os.path.join(brd, "proposal.md"), os.path.join(tmp, "urec.txt")
    _put(uprop, "# Umbrella\n")
    _put(urec, uwant)
    stamp(uprop, urec)
    for name in ("grounding/a\\b.md", "grounding/x:y.md", "grounding/prn.md"):
        bad = _crafted(specs2, {"specifications/BRD-1/" + name: b"x\n"}, parent=head2)
        assert record(specs2, brd, "BRD-1", walk[0], ref=bad, included=walk[1]) == uwant, name
        got = land(specs2, brd, "BRD-1", walk[0], bad, into, included=walk[1])
        assert got["unrecordable"] == ["specifications/BRD-1/" + name], (name, got)
        got = check(specs2, uprop, "BRD-1", ref=bad, working_copy=True)
        assert got["basis"] == "content" and got["current"] is True, (name, got)
        shutil.rmtree(os.path.join(tmp, "deep"))
    # a name that is no umbrella input is passed over, as the walk passes it on disk
    odd = _crafted(specs2, {"specifications/BRD-1/EPIC-1:2/epic.md": b"x\n"}, parent=head2)
    assert record(specs2, brd, "BRD-1", walk[0], ref=odd, included=walk[1]) == uwant
    assert land(specs2, brd, "BRD-1", walk[0], odd, into, included=walk[1])["unrecordable"] == []
    # a record line naming a slice no system can open is no slice: never joined, never listed
    lid = re.search(r"^PRD-1-01/brd-link\.md ([0-9a-f]{40})$", _read(uprop), re.M).group(1)
    _put(uprop, _read(uprop).replace("PRD-1-01/brd-link.md %s\n" % lid,
                                     "C:x/brd-link.md %s\nPRD-1-01/brd-link.md %s\n" % (lid, lid)))
    got = check(specs2, uprop, "BRD-1", ref=head2, working_copy=True)
    assert got["removed"] == ["C:x/brd-link.md"] and "C:x" not in got["included"], got
    # the baseline is the operator's own argument: one whose name no proposal can record cannot run
    _put(os.path.join(folder, "old:estimate.md"), "old\n")
    _refused(lambda: record(specs, folder, None, [], baseline=os.path.join(folder, "old:estimate.md"), ref=head),
             "cannot record")

def case_the_containment_check_normalises_the_path(tmp):
    # M10, the backstop: containment is judged on the normalised, resolved path, never on one holding '..'
    home = os.path.realpath(tmp)
    assert not _contained(home, os.path.join(home, "a", "..", "..", "x.md")), "a '..'-bearing join read as inside"
    assert _contained(home, os.path.join(home, "a", "..", "b.md"))
    assert _contained(home, os.path.join(home, "PRD-1-01", "proposal.md"))
    # a link inside home: after its links, link/.. is the link target's parent; lexically, it is home
    outside = os.path.join(tmp, "elsewhere", "deep")
    os.makedirs(outside)
    os.makedirs(os.path.join(home, "in", "deep", "er"))
    home = os.path.join(home, "in")
    os.symlink(outside, os.path.join(home, "out"))
    assert not _contained(home, os.path.join(home, "out", "..", "x.md")), "read only lexically"
    os.symlink(os.path.join(home, "deep", "er"), os.path.join(home, "down"))
    assert os.path.realpath(os.path.join(home, "down", "..", "..", "x.md")) == os.path.join(home, "x.md")
    assert not _contained(home, os.path.join(home, "down", "..", "..", "x.md")), "read only after its links"
    assert _contained(home, os.path.join(home, "down", "x.md"))
    # a path the rule passes still lands outside through a link already in --into: the backstop's case
    _refused(lambda: _landing(home, "out/x.md"), "outside --into")
    assert _landing(home, "down/x.md") == os.path.join(home, "down", "x.md")
    for path in ("a\\b.md", "C:x.md", "x:y", "a\0b.md", "a/../b.md", "./x.md"):
        _refused(lambda: _landing(home, path), "outside --into")
        _refused(lambda: _recordable([path]), "cannot record")
    # this system's own separators, where they are not '/', are held too: one a system reads, here '|'
    altsep = os.altsep
    try:
        os.altsep = "|"
        _refused(lambda: _recordable(["grounding/a|b.md"]), "cannot record")
    finally:
        os.altsep = altsep
    assert _unsafe("grounding/a|b.md") is None


def case_names_some_system_reserves(tmp):
    # N5: Windows reserves a device name, with any extension and in any case, and drops a part's
    # trailing dot or space -- so each names no file under its folder there
    for path in ("con", "CON.md", "grounding/nul.tar.gz", "Aux", "com1.md", "LPT9", "grounding/com¹.md",
                 "lpt³", "conin$", "CONOUT$.txt", "nul .md", "grounding/x.", "grounding/x ", "a. /b.md",
                 "sub./x.md", "EPIC-1 /epic.md", "a\\b.md", "C:x.md", "x:y", "a\0b.md", "a/../b.md", "./x.md", "a//b"):
        assert _unsafe(path), path
        _refused(lambda: _recordable([path]), "cannot record")
    for path in ("console.md", "com10.md", "com0.md", "lpt.md", "auxiliary.md", "grounding/con-notes.md", "nul_.md",
                 "x.y.md", ".dev-workflows/x.yml", PROFILE_TOKEN, OUTSIDE_TOKEN, "EPIC-1-01-orders/epic.md",
                 "grounding/#x.md#", "a b.md", "self-review-20261001.md"):
        assert _unsafe(path) is None, path


def case_an_accented_name_is_found_in_either_spelling_git_finds(tmp):
    """git on macOS composes a path given to ls-tree. A tree can hold it decomposed, and a disk one the tree holds composed."""
    _git_in(tmp, None, "init", "-q")
    _git_in(tmp, None, "config", "core.precomposeunicode", "true")
    oid = _git_in(tmp, b"x\n", "hash-object", "-w", "--stdin").decode().strip()
    one, two = "PRD-A-1-a\u0304/proposal.md", "PRD-A-2-e\u0301/proposal.md"
    for held in (one, two.replace("e\u0301", "\u00e9")):
        _git_in(tmp, None, "-c", "core.precomposeunicode=false", "update-index", "--add", "--cacheinfo", "100644,%s,%s" % (oid, held))
    _git_in(tmp, None, "commit", "-q", "-m", "one")
    for asked in (one, two.replace("e\u0301", "\u00e9")) + ((two,) if _git_in(tmp, None, "ls-tree", "HEAD", "--", two) else ()):  # the last where git composes
        assert _blob_at(tmp, "HEAD", asked) == (oid, b"x\n"), ascii(asked)
    assert _blob_at(tmp, "HEAD", "PRD-A-3-o\u0308/proposal.md") is None


def _asked_of(specs, folder, into, *refs):
    """What each call that reads git answers of a slice, what land writes included; an exit 2 as its words."""
    prop = os.path.join(folder, "proposal.md")
    calls = [lambda: record(specs, folder, None, [])] if os.path.exists(os.path.join(folder, "prd.md")) else []
    for ref in refs:
        calls += [lambda ref=ref: record(specs, folder, None, [], ref=ref), lambda ref=ref: check(specs, prop, None, ref=ref),
                  lambda ref=ref: land(specs, folder, None, [], ref, into),
                  lambda: sorted((os.path.relpath(os.path.join(d, n), into), _read(os.path.join(d, n))) for d, _, names in os.walk(into) for n in names)]
    out = []
    for call in calls:
        try:
            out.append(call())
        except Unrunnable as e:
            out.append("cannot run: %s" % e)
    shutil.rmtree(into, ignore_errors=True)
    return out


def case_git_runs_nothing_the_configuration_names(tmp):
    specs, folder = _slice(tmp)
    os.remove(os.path.join(folder, "grounding", "link.md"))
    _stamped(tmp, specs, folder)
    _commit(specs)
    _put(os.path.join(folder, "decisions.md"), "# Decided since\n")
    _commit(specs)
    lab, into = os.path.join(tmp, "lab"), os.path.join(tmp, "into")
    os.mkdir(lab)
    ran = _load("architecture-harvest").lab_hostile(specs, lab)
    _open.cache_clear()
    want = _asked_of(specs, folder, into, "HEAD", "HEAD~1")
    names = ran()
    assert names == [], names
    assert want[2]["working_copy"] == "same" and want[3]["differs"] == want[3]["unread"] == [], want
    assert want[7]["differs"] == [os.path.relpath(folder, specs) + "/decisions.md"], want[7]
    for name in (".git/config", ".git/info/attributes"):
        os.rename(os.path.join(specs, name), os.path.join(lab, os.path.basename(name)))
    _git(specs, "init", "-q")
    assert _asked_of(specs, folder, into, "HEAD", "HEAD~1") == want, "it answers otherwise than with no such configuration"


def case_a_file_a_filter_covers_has_the_id_git_stores_or_none(tmp):
    # plain git, which runs the filter, says what each id is, and whether each working copy differs
    states = ("as committed", "touched", "edited", "staged", "written back", "not tracked", "assumed unchanged", "deleted", "a link",
              "a link, as committed", "touched, and stored before the filter covered it")
    for n, (below, name, state) in enumerate((b, f, s) for b in ("", "below") for f in ("specifications/PRD-1/prd.md", PROFILE_REL) for s in states):
        top = os.path.join(tmp, str(n))
        specs = os.path.join(top, below) if below else top
        folder, path = os.path.join(specs, "specifications", "PRD-1"), os.path.join(specs, name)
        for rel in ("prd.md", "decisions.md", "proposal.md"):
            _put(os.path.join(folder, rel), "abc\n")
        _put(os.path.join(specs, PROFILE_REL), "roles: []\n")
        _aged(os.path.join(folder, "prd.md"), os.path.join(specs, PROFILE_REL))
        _git(top, "init", "-q")
        _git(top, "config", "filter.up.clean", "tr a-z A-Z")
        if state.endswith("before the filter covered it"):
            _commit(top)
            os.utime(path, (5, 5))
            _git(top, "update-index", "-q", "--refresh")  # older than the index, or git stores it again, through the filter
        _put(os.path.join(top, ".gitattributes"), "prd.md filter=up\n*.yml filter=up\n")
        if state == "a link, as committed":  # the index holds the id of where it points, never the content's
            os.rename(path, path + ".real")
            os.symlink(os.path.basename(path) + ".real", path)
        head = _commit(top)
        if state in ("edited", "staged", "written back", "assumed unchanged"):
            text = _read(path)
            if state == "assumed unchanged":
                _git(specs, "update-index", "--assume-unchanged", name)
            _write_text(path, "edited\n")
            if state == "staged":
                _aged(path)
                _git(top, "add", "-A")
            if state == "written back":
                _write_text(path, text)
        if state.startswith("touched"):
            os.utime(path, (1, 1))
        if state == "not tracked":
            _git(specs, "rm", "-q", "--cached", "--", name)
        if state == "deleted":
            os.remove(path)
        if state == "a link":
            os.rename(path, path + ".real")
            os.symlink(os.path.basename(path) + ".real", path)
        key, seen = (PROFILE_TOKEN if name == PROFILE_REL else "prd.md"), os.path.isfile(path)
        real = _git(specs, "hash-object", "--", name).strip() if seen else None
        assert state != states[-1] or _git(specs, "rev-parse", ":./" + name).strip() != real, "the filter stored it"
        try:
            got = {p: e[0] for p, e in parse(record(specs, folder, None, []), umbrella=False)["entries"].items()}
        except Unrunnable as e:
            assert "cannot identify " + name in str(e) and state not in ("as committed", "staged", "deleted"), (below, name, state, str(e))
        else:
            assert got.get(key) == real and got["decisions.md"] == _blob(b"abc\n") and state in ("as committed", "staged", "deleted"), (below, name, state, got, real)
        if name != PROFILE_REL and state != "a link, as committed":
            out = land(specs, folder, None, [], head, os.path.join(tmp, "into"))
            differs = [] if state in ("as committed", "touched", "written back", "not tracked") else [name]
            unread = [name] if state in ("touched", "edited", "written back", "not tracked") else []
            if state in ("assumed unchanged", states[-1]):  # git is told not to look, and says what the index holds; and
                differs = []  # there the commit holds the very bytes of the working copy
            assert out["unread"] == unread and out["differs"] == [p for p in differs if p not in unread], (below, state, out)


def case_a_covered_proposal_priced_again_is_told_by_its_record(tmp):
    specs, folder = _slice(tmp)
    os.remove(os.path.join(folder, "grounding", "link.md"))
    _git(specs, "config", "filter.up.clean", "sed s/Text/T/")  # what stands above the record is shorter there
    _put(os.path.join(specs, ".gitattributes"), "proposal.md filter=up\n")
    prop, rec = _stamped(tmp, specs, folder)
    _aged(prop)
    head = _commit(specs)
    says = lambda ref: check(specs, prop, None, ref=ref)["working_copy"]
    assert says(head) == "same" and check(specs, prop, None, ref=head)["current"] is True, says(head)
    os.utime(prop, (1, 1))
    assert says(head) == "unread", "its record is the commit's, and says nothing"
    _put(os.path.join(folder, "decisions.md"), "# Decided since\n")
    _git(specs, "add", "--", os.path.relpath(os.path.join(folder, "decisions.md"), specs))
    _git(specs, "commit", "-q", "-m", "decided")
    head = _git(specs, "rev-parse", "HEAD").strip()
    os.utime(prop, (2, 2))  # the commit had git look at it again
    assert says(head) == "unread" and check(specs, prop, None, ref=head)["current"] is False, check(specs, prop, None, ref=head)
    _put(rec, record(specs, folder, None, [], ref=head))
    stamp(prop, rec)
    assert says(head) == "current", "priced again, and not landed"
    # what git-lfs stores holds no record to compare with
    _git(specs, "config", "filter.up.clean", "echo version https://git-lfs.github.com/spec/v1; cat >/dev/null")
    head = _commit(specs)
    os.utime(prop, (3, 3))
    assert check(specs, prop, None, ref=head) == {"basis": "none", "reason": "no-record", "working_copy": "unread"}, check(specs, prop, None, ref=head)


def case_what_a_partial_clone_lacks_is_never_read_as_not_there(tmp):
    specs, folder = _slice(tmp)
    os.remove(os.path.join(folder, "grounding", "link.md"))
    _stamped(tmp, specs, folder)
    first = _commit(specs)
    _put(os.path.join(folder, "decisions.md"), "# Decided since\n")
    _put(os.path.join(folder, "proposal.md"), _read(os.path.join(folder, "proposal.md")).replace("Text", "Texts"))
    last, want = _commit(specs), None
    clones, fetched = _load("architecture-harvest").lab_partial(specs, tmp)
    for name, clone in clones:
        there = os.path.join(clone, os.path.relpath(folder, specs))
        os.makedirs(there)
        got = _asked_of(clone, there, os.path.join(tmp, "into"), first, last)
        want = want or got
        assert not any(isinstance(x, str) and x.startswith("cannot run") for x in want), want
        for n, (a, b) in enumerate(zip(got, want)):
            # the copies land writes before it stops are of no use, and the run throws them away
            assert a == b or ":" in name and (isinstance(a, str) and "partial clone" in a or n % 4 == 3), (name, n, a)
        if ":" in name:
            assert any(a != b for a, b in zip(got, want)), "this clone lacks nothing the calls read"
    assert not fetched(), "a read fetched"


def case_a_repository_git_does_not_read_is_not_taken_for_none(tmp):
    specs, folder = _slice(tmp)
    _commit(specs)
    config, other = os.path.join(specs, ".git", "config"), os.path.join(tmp, "elsewhere")
    text = _read(config)

    def refused(*words):
        _open.cache_clear()
        for call in (lambda: record(specs, folder, None, [], ref="HEAD"), lambda: land(specs, folder, None, [], "HEAD", os.path.join(tmp, "into"))):
            assert "SECRET" not in _refused(call, *words)

    _put(config, text + "[core\n")
    refused("not read")
    _put(config, text + "[core]\n\tbare = https://u:SECRET@h.example/r\n")
    refused("not read")
    _put(config, text)
    os.environ["GIT_TEST_ASSUME_DIFFERENT_OWNER"] = "1"
    try:
        refused("dubious ownership")
    finally:
        del os.environ["GIT_TEST_ASSUME_DIFFERENT_OWNER"]
    os.rename(os.path.join(specs, ".git"), other)
    _put(os.path.join(specs, ".git"), "gitdir: %s\n" % os.path.join(tmp, "nowhere"))
    refused("read")
    os.remove(os.path.join(specs, ".git"))
    os.rename(other, os.path.join(specs, ".git"))
    for part in ("HEAD", "objects", "refs"):
        os.rename(os.path.join(specs, ".git", part), other)
        if part == "HEAD":
            for held in ("", "garbage"):
                _put(os.path.join(specs, ".git", part), held)
                refused("does not read")
            os.remove(os.path.join(specs, ".git", part))
        refused("does not read")
        os.rename(other, os.path.join(specs, ".git", part))
    shutil.rmtree(os.path.join(specs, ".git"))
    os.symlink(os.path.join(tmp, "nowhere"), os.path.join(specs, ".git"))
    refused("does not read")
    os.remove(os.path.join(specs, ".git"))
    os.makedirs(os.path.join(specs, ".git", "hooks"))  # no part of a repository
    _open.cache_clear()
    # a damaged repository above is this one's, save past the place where git stops looking
    _put(os.path.join(tmp, ".git", "HEAD"), "garbage")
    os.environ["GIT_CEILING_DIRECTORIES"] = os.path.realpath(tmp)
    _open.cache_clear()
    assert "prd.md " in record(specs, folder, None, [], ref="HEAD")
    del os.environ["GIT_CEILING_DIRECTORIES"]
    refused("does not read")
    own = globals()["_device"]
    globals()["_device"] = lambda path: len(path) < len(os.path.realpath(specs))  # what is above is another file system
    _open.cache_clear()
    try:
        assert "prd.md " in record(specs, folder, None, [], ref="HEAD")
    finally:
        globals()["_device"] = own
    shutil.rmtree(os.path.join(tmp, ".git"))
    _open.cache_clear()
    # in no repository, with a filter the operator's own configuration defines, as git-lfs's is
    _put(os.path.join(specs, ".gitattributes"), "*.md filter=up\n")
    os.environ.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="filter.up.clean", GIT_CONFIG_VALUE_0="tr a-z A-Z")
    try:
        assert "prd.md %s\n" % _blob(b"# PRD\n") in record(specs, folder, None, [], ref="HEAD")
    finally:
        for name in ("COUNT", "KEY_0", "VALUE_0"):
            del os.environ["GIT_CONFIG_" + name]
        _open.cache_clear()


# -- figures: the worked examples, as a proposal holds them --

SLICE_A = """---
kind: proposal
key: ACME-9-01
readiness_tier: 3 · Architected
---

# Invoice intake

## 3. The naive baseline

| Requirement | Face-value reading | Hours |
|---|---|---|
| Refuse a second copy of an invoice | compare the number | 5 |
| Show why a copy was refused | one message | 3 |
| The intake screens | one form | 4 |
| Testing | try it once | 2 |
| **Total** | | **14** |

## 4. Cost drivers

| Driver | What it is | Evidence | Packages and hours | Hours |
|---|---|---|---|---|
| [ED#1] | **Copies are not found today** | [CG#5] (`intake/check.py:40-52`) | [WP#2] 18, [WP#4] 4 | 22 |
| [ED#2] | **A reason on every refusal** | [CD#1] | [WP#3] 9 | 9 |
| **Total** | | | | **31** |

| | Hours |
|---|---|
| Naive baseline | 14 |

## 6. Hours by package and role

| Package | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|
| [WP#1] Discovery and design | 10 | 6 | 4 | 20 | 16.0 | 28.0 |
| [WP#2] Duplicate check and rules | 4 | 34 | 7 | 45 | 38.3 | 58.5 |
| [WP#3] Intake screens | 2 | 21 | 7 | 30 | 24.0 | 48.0 |
| [WP#4] Test, UAT and release | 5 | 8 | 12 | 25 | 20.0 | 35.0 |
| **Total** | **21** | **69** | **30** | **120** | **98.3** | **169.5** |

## 7. Confidence and range

| Package | Confidence | Band | Range (hours) | Reason |
|---|---|---|---|---|
| [WP#1] | Medium | −20 % / +40 % | 16.0 – 28.0 | No decision covers it |
| [WP#2] | High | −15 % / +30 % | 38.3 – 58.5 | [AD#1] covers it |
| [WP#3] | Medium | −20 % / +60 % | 24.0 – 48.0 | Widened above: no design of the screens exists |
| [WP#4] | Medium | −20 % / +40 % | 20.0 – 35.0 | One environment is assumed |
| **Total** | | | **98.3 – 169.5** | Each total is the sum of its column |

## 11. Indicative schedule

| Week | Packages | TL | BE | QA | Hours |
|---|---|---|---|---|---|
| 1 | [WP#1] | 10 (0.25 FTE) | 6 (0.15 FTE) | 4 (0.10 FTE) | 20 |
| 2 | [WP#2] | 4 (0.10 FTE) | 34 (0.85 FTE) | 7 (0.18 FTE) | 45 |
| 3 | [WP#3] | 2 (0.05 FTE) | 21 (0.53 FTE) | 7 (0.18 FTE) | 30 |
| 4 | [WP#4] | 5 (0.13 FTE) | 8 (0.20 FTE) | 12 (0.30 FTE) | 25 |
| **Total** | | **21** | **69** | **30** | **120** |
"""

# the other slices as the worked examples give them in short: tier, baseline, the drivers and their total, the packages
SLICE_B = (2, 11, [("[ED#1]", "Copies of an invoice are paid twice today", "[WP#2] 14", 14),
                   ("[ED#2]", "Two people approve", "[WP#3] 6, [WP#5] 2", 8), ("[ED#3]", "The customer approves by post", None, None)], 22, """
[WP#1] Discovery and design | Medium | 8 | 4 | 3 | 15 | 12.0 | 21.0
[WP#2] Payment run with the duplicate check | Medium | 5 | 27 | 6 | 38 | 30.4 | 53.2
[WP#3] Approval | Medium | 2 | 14 | 5 | 21 | 16.8 | 29.4
[WP#4] Withdrawn
[WP#5] Test, UAT and release | Medium | 4 | 7 | 11 | 22 | 17.6 | 30.8
Total | 19 | 52 | 25 | 96 | 76.8 | 134.4""")
SLICE_C = (1, 9, None, None, """
[WP#1] Discovery and design | Low | 6 | 5 | 2 | 13 | 7.2 | 23.4
[WP#2] Report and export | Low | 3 | 20 | 6 | 29 | 16.0 | 52.2
[WP#3] Test, UAT and release | Low | 3 | 4 | 8 | 15 | 8.3 | 27.0
Total | 12 | 29 | 16 | 57 | 31.5 | 102.6""")
SLICE_S1 = (4, 12, [("[ED#1]", "One export job", "[WP#2] 15", 15), ("[ED#2]", "Old lists are converted", "[WP#4] 4, [WP#5] 2", 6)], 21, """
[WP#1] Discovery and design | Medium | 4 | 3 | 2 | 9 | 7.2 | 12.6
[WP#2] Export job and lists | High | 2 | 18 | 5 | 25 | 21.3 | 32.5
[WP#3] Withdrawn
[WP#4] Conversion, time-boxed | High | 1 | 7 | 0 | 8 | 8.0 | 8.0
[WP#6] Help text, which the customer writes | Medium | 0 | 0 | 0 | 0 | 0.0 | 0.0
[WP#5] Test, UAT and release | Medium | 2 | 3 | 6 | 11 | 8.8 | 15.4
Total | 9 | 31 | 13 | 53 | 45.3 | 68.5""")
SLICE_S2 = (2, 16, [("[ED#1]", "The same export job", "[WP#2] 12", 12), ("[ED#2]", "Large archives", "[WP#3] 5", 5)], 17, """
[WP#1] Discovery and design | Medium | 4 | 3 | 3 | 10 | 8.0 | 14.0
[WP#2] Export job and archives | Medium | 3 | 24 | 6 | 33 | 26.4 | 46.2
[WP#3] Test, UAT and release | Medium | 4 | 8 | 10 | 22 | 17.6 | 30.8
Total | 11 | 35 | 19 | 65 | 52.0 | 91.0""")
SLICE_S3 = (2, 10, [("[ED#1]", "The portal has no sign-in", "[WP#2] 8", 8)], 8, """
[WP#1] Discovery and design | Medium | 3 | 2 | 2 | 7 | 5.6 | 9.8
[WP#2] Portal screens | Medium | 2 | 16 | 2 | 20 | 16.0 | 28.0
[WP#3] Test, UAT and release | Medium | 3 | 4 | 6 | 13 | 10.4 | 18.2
Total | 8 | 22 | 10 | 40 | 32.0 | 56.0""")
SLICE_S3_AGAIN = SLICE_S3[:4] + ("""
[WP#1] Discovery and design | Medium | 3 | 2 | 2 | 7 | 5.6 | 9.8
[WP#2] Portal screens | Medium | 2 | 22 | 2 | 26 | 20.8 | 36.4
[WP#3] Test, UAT and release | Medium | 3 | 4 | 6 | 13 | 10.4 | 18.2
Total | 8 | 28 | 10 | 46 | 36.8 | 64.4""",)


def _slice_text(short, bands=(), roles=("TL", "BE", "QA")):
    """A slice given in short, written as slice A is: the five tables, one week for each package, at 40 hours a week."""
    tier, baseline, drivers, their_total, packages = short
    names = {1: "Indicative", 2: "Grounded", 3: "Architected", 4: "Specified"}
    usual = {"High": "−15 % / +30 %", "Medium": "−20 % / +40 %", "Low": "−45 % / +80 %"}
    out = ["---", "kind: proposal", "readiness_tier: %d · %s" % (tier, names[tier]), "---"]

    def table(header, *rows):
        out.append("")
        for row in (header, ["---"] * len(header)) + rows:
            out.append("|%s|" % "|".join(" %s " % cell if cell != "" else " " for cell in row))

    def share(hours):  # of a week of 40 hours, in hundredths, halves up, in whole numbers
        return "%s (%d.%02d FTE)" % ((hours,) + divmod((200 * int(hours) + 40) // 80, 100))

    rows = [line.split(" | ") for line in packages.strip().split("\n")]
    n, total = len(roles), rows.pop()[1:]
    live, bold = [row for row in rows if row[1:]], ["**%s**" % cell for cell in total]
    table(["Requirement", "Face-value reading", "Hours"], ["All of it", "as it reads", baseline], ["**Total**", "", "**%d**" % baseline])
    if drivers is not None:
        table(["Driver", "What it is", "Evidence", "Packages and hours", "Hours"],
              *[[who, what, "[CG#1]", parts, hours] if parts else [who + " Withdrawn", what, "", "", ""] for who, what, parts, hours in drivers],
              ["**Total**", "", "", "", "**%d**" % their_total])
    table(["Package", *roles, "Expected", "Low", "High"], *[row[:1] + (row[2:] or [""] * (n + 3)) for row in rows], ["**Total**"] + bold)
    table(["Package", "Confidence", "Band", "Range (hours)", "Reason"],
          *[[row[0][:6], row[1], dict(bands).get(row[0][:6], usual[row[1]]), "%s – %s" % (row[n + 3], row[n + 4]), "as section 6 says"] if row[1:]
            else [row[0][:6], "Withdrawn", "", "", "the customer dropped it"] for row in rows],
          ["**Total**", "", "", "**%s – %s**" % (total[n + 1], total[n + 2]), ""])
    table(["Week", "Packages", *roles, "Hours"],
          *[[week, row[0][:6]] + [share(hours) for hours in row[2:n + 2]] + [row[n + 2]] for week, row in enumerate(live, 1)],
          ["**Total**", ""] + bold[:n + 1])
    return "\n".join(out) + "\n"


def _figures(tmp, text, **kw):
    prop = os.path.join(tmp, "proposal.md")
    _put(prop, text)
    return figures(prop, **kw)


def _swap(text, *pairs):
    for old, new in pairs:
        assert text.count(old) == 1, ("the fixture holds it %d times" % text.count(old), old)
        text = text.replace(old, new)
    return text


def _disagree(got):
    assert all(m["what"] for m in got["mismatches"]), got["mismatches"]
    return [(m["table"], m["row"], m["column"], m["printed"], m["computed"]) for m in got["mismatches"]]


def _clean(got):
    assert got["readable"] is True and got["unread"] == [] and got["mismatches"] == [], got
    return got


def _unread(got, readable=False):
    """{table: why} of what could not be read, once none of it is given as a figure."""
    fields = {"tier": ["tier"], "baseline": ["baseline"], "drivers": ["drivers", "largest_driver"], "weeks": [],
              "hours": ["roles", "expected", "low", "high", "by_grade"], "grades": ["by_grade"]}
    assert got["readable"] is readable, got
    for entry in got["unread"]:
        assert set(entry) == {"table", "why"} and all(got[name] is None for name in fields[entry["table"]]), got
    assert len({entry["table"] for entry in got["unread"]}) == len(got["unread"]), got
    return {entry["table"]: entry["why"] for entry in got["unread"]}


def _line_of(text, part):
    return "line %d" % (text[:text.index(part)].count("\n") + 1)


def case_figures_adds_up_the_first_example_slice(tmp):
    got = _clean(_figures(tmp, SLICE_A, hours_per_week="40"))
    assert got == {"readable": True, "unread": [], "mismatches": [],
                   "deviations": [{"row": "[WP#3]", "grade": "Medium", "side": "high", "band": "60", "default": "40", "narrower_than_allowed": False}],
                   "tier": 3, "roles": {"TL": "21", "BE": "69", "QA": "30"}, "expected": "120", "low": "98.3", "high": "169.5",
                   "by_grade": "High 45, Medium 75", "baseline": "14", "drivers": "31", "largest_driver": {"id": "[ED#1]", "hours": "22"}}, got
    assert list(got["roles"]) == ["TL", "BE", "QA"]


def case_figures_adds_up_the_other_example_slices(tmp):
    for short, roles, sums, grades, baseline, drivers, largest, tier in (
            (SLICE_B, "19 52 25", "96 76.8 134.4", "Medium 96", "11", "22", ("[ED#1]", "14"), 2),
            (SLICE_C, "12 29 16", "57 31.5 102.6", "Low 57", "9", None, None, 1),
            (SLICE_S2, "11 35 19", "65 52 91", "Medium 65", "16", "17", ("[ED#1]", "12"), 2),
            (SLICE_S3, "8 22 10", "40 32 56", "Medium 40", "10", "8", ("[ED#1]", "8"), 2),
            (SLICE_S3_AGAIN, "8 28 10", "46 36.8 64.4", "Medium 46", "10", "8", ("[ED#1]", "8"), 2)):
        got = _clean(_figures(tmp, _slice_text(short), hours_per_week="40"))
        assert (" ".join(got["roles"].values()), " ".join((got["expected"], got["low"], got["high"]))) == (roles, sums), got
        assert (got["by_grade"], got["baseline"], got["drivers"], got["tier"], got["deviations"]) == (grades, baseline, drivers, tier, []), got
        assert got["largest_driver"] == (largest and {"id": largest[0], "hours": largest[1]}), got


def case_figures_reads_a_time_box_a_package_of_no_hours_and_one_that_is_gone(tmp):
    text = _slice_text(SLICE_S1, bands={"[WP#4]": "−0 % / +0 %"})
    got = _clean(_figures(tmp, text, hours_per_week="40"))
    assert got["roles"] == {"TL": "9", "BE": "31", "QA": "13"} and (got["expected"], got["low"], got["high"]) == ("53", "45.3", "68.5"), got
    assert (got["by_grade"], got["drivers"], got["largest_driver"]) == ("High 33, Medium 20", "21", {"id": "[ED#1]", "hours": "15"}), got
    assert got["deviations"] == [{"row": "[WP#4]", "grade": "High", "side": side, "band": "0", "default": default, "narrower_than_allowed": True}
                                 for side, default in (("low", "15"), ("high", "30"))], got
    got = _clean(_figures(tmp, _swap(text, ("| [WP#6] | Medium | −20 % / +40 % |", "| [WP#6] | Low | −45 % / +80 % |"))))
    assert got["by_grade"] == "High 33, Medium 20, Low 0", got


def case_figures_rounds_a_half_up_and_adds_what_is_printed(tmp):
    # 45 hours at -15 % is 38.25, which prints 38.3; the total is the sum of what is printed
    got = _figures(tmp, _swap(SLICE_A, ("45 | 38.3 |", "45 | 38.2 |"), ("| 38.3 – 58.5 |", "| 38.2 – 58.5 |")))
    assert got["readable"] is True and sorted(_disagree(got)) == [
        ("grades", "Total", "Range (hours)", "98.3", "98.2"), ("grades", "[WP#2]", "Range (hours)", "38.2", "38.3"),
        ("hours", "Total", "Low", "98.3", "98.2")], got["mismatches"]
    # 57 hours at -45 % would print 31.4; the lows printed above it add to 31.5
    text = _slice_text(SLICE_C)
    got = _figures(tmp, _swap(text, ("**31.5** |", "**31.4** |"), ("**31.5 –", "**31.4 –")))
    assert sorted(_disagree(got)) == [("grades", "Total", "Range (hours)", "31.4", "31.5"), ("hours", "Total", "Low", "31.4", "31.5")], got["mismatches"]
    # ranges in whole hours, as an earlier release printed them: 30.4 as 30, 53.2 as 53, and a half up, 58.5 as 59
    text = _swap(_slice_text(SLICE_B), ("38 | 30.4 | 53.2 |", "38 | 30 | 53 |"), ("30.4 – 53.2", "30 – 53"),
                 ("**76.8** | **134.4**", "**76.4** | **134.2**"), ("**76.8 – 134.4**", "**76.4 – 134.2**"))
    assert _clean(_figures(tmp, text))["low"] == "76.4"
    text = _swap(SLICE_A, ("38.3 | 58.5 |", "38.3 | 59 |"), ("38.3 – 58.5", "38.3 – 59"), ("**169.5** |\n\n## 7", "**170** |\n\n## 7"), ("– 169.5**", "– 170**"))
    assert _clean(_figures(tmp, text))["high"] == "170"
    got = _figures(tmp, text.replace("59 |", "58 |").replace("170**", "169**"))
    assert _disagree(got) == [("grades", "[WP#2]", "Range (hours)", "58", "59")], got["mismatches"]


def case_figures_names_the_one_figure_that_is_wrong(tmp):
    b = _slice_text(SLICE_B)
    for name, text, want, words in (
        ("a role column's total", _swap(SLICE_A, ("**21** | **69** | **30** | **120** | **98.3**", "**21** | **68** | **30** | **120** | **98.3**")),
         ("hours", "Total", "BE", "68", "69"), "69"),
        ("a package's roles", _swap(SLICE_A, ("| 4 | 34 | 7 | 45 |", "| 4 | 35 | 7 | 45 |"), ("**69** | **30** | **120** | **98.3**", "**70** | **30** | **120** | **98.3**"),
                                    ("34 (0.85 FTE) | 7 (0.18 FTE) | 45 |", "35 (0.88 FTE) | 7 (0.18 FTE) | 46 |"),
                                    ("| **Total** | | **21** | **69** | **30** | **120** |", "| **Total** | | **21** | **70** | **30** | **121** |")),
         ("hours", "[WP#2]", "Expected", "45", "46"), "roles"),
        ("a driver's parts", _swap(SLICE_A, ("[WP#2] 18, [WP#4] 4 |", "[WP#2] 18, [WP#4] 3 |")), ("drivers", "[ED#1]", "Hours", "22", "21"), "21"),
        ("the drivers' total", _swap(SLICE_A, ("**31** |", "**30** |")), ("drivers", "Total", "Hours", "30", "31"), "31"),
        ("the baseline's total", _swap(SLICE_A, ("**14** |", "**15** |")), ("baseline", "Total", "Hours", "15", "14"), "14"),
        ("a driver on a package that is gone", _swap(b, ("[WP#3] 6, [WP#5] 2", "[WP#3] 6, [WP#4] 2")),
         ("drivers", "[ED#2]", "Packages and hours", "[WP#4] 2", None), "withdrawn"),
        ("a driver on no package", _swap(b, ("[WP#3] 6, [WP#5] 2", "[WP#3] 6, [WP#7] 2")), ("drivers", "[ED#2]", "Packages and hours", "[WP#7] 2", None), "no package"),
        ("drivers above their package", _swap(SLICE_A, ("| [WP#3] 9 | 9 |", "| [WP#3] 31 | 31 |"), ("**31** |", "**53** |")),
         ("drivers", "[WP#3]", "Packages and hours", "31", None), "holds 30"),
        ("a week's roles", _swap(SLICE_A, ("7 (0.18 FTE) | 30 |", "7 (0.18 FTE) | 31 |"), ("**30** | **120** |\n", "**30** | **121** |\n")),
         ("weeks", "3", "Hours", "31", "30"), "roles"),
        ("the weeks against the hours", _swap(SLICE_A, ("| 5 (0.13 FTE) | 8 (0.20 FTE) | 12 (0.30 FTE) | 25 |", "| 6 (0.15 FTE) | 8 (0.20 FTE) | 12 (0.30 FTE) | 26 |"),
                                              ("| **Total** | | **21** | **69** | **30** | **120** |", "| **Total** | | **22** | **69** | **30** | **121** |")),
         ("weeks", "Total", "TL", "22", None), "21"),
        ("a week against the hours and the total", _swap(SLICE_A, ("| 5 (0.13 FTE) | 8 (0.20 FTE) | 12 (0.30 FTE) | 25 |", "| 6 (0.15 FTE) | 8 (0.20 FTE) | 12 (0.30 FTE) | 26 |")),
         ("weeks", "Total", "TL", "21", None), "22"),
        ("the weeks' total", _swap(SLICE_A, ("| **Total** | | **21** | **69** | **30** | **120** |", "| **Total** | | **22** | **69** | **30** | **120** |")),
         ("weeks", "Total", "TL", "22", "21"), "21"),
        ("an FTE", _swap(SLICE_A, ("7 (0.18 FTE) | 45 |", "7 (0.17 FTE) | 45 |")), ("weeks", "2", "QA", "0.17", "0.18"), "40"),
        ("an FTE of one tenth", _swap(SLICE_A, ("4 (0.10 FTE) | 20 |", "4 (0.11 FTE) | 20 |")), ("weeks", "1", "QA", "0.11", "0.10"), "40"),
        ("a Low in the hours table alone", _swap(SLICE_A, ("45 | 38.3 |", "45 | 38.2 |"), ("**98.3** |", "**98.2** |")), ("hours", "[WP#2]", "Low", "38.2", "38.3"), "38.3"),
        ("a range in the grades alone", _swap(SLICE_A, ("| 38.3 – 58.5 |", "| 38.3 – 58.4 |"), ("– 169.5**", "– 169.4**")),
         ("grades", "[WP#2]", "Range (hours)", "58.4", "58.5"), "58.5"),
        ("whole hours in one table alone", _swap(SLICE_A, ("45 | 38.3 |", "45 | 38 |"), ("**98.3** |", "**98** |")), ("hours", "[WP#2]", "Low", "38", "38.3"), "38.3"),
        ("a package without a grade", _swap(SLICE_A, ("| [WP#4] | Medium | −20 % / +40 % | 20.0 – 35.0 | One environment is assumed |\n", ""), ("**98.3 – 169.5**", "**78.3 – 134.5**")),
         ("grades", "[WP#4]", "Package", None, None), "hours table"),
        ("a grade without a package", _swap(SLICE_A, ("| **Total** | | | **98.3 –", "| [WP#5] | Low | −45 % / +80 % | 0.0 – 0.0 | none |\n| **Total** | | | **98.3 –")),
         ("hours", "[WP#5]", "Package", None, None), "grades"),
        ("a package gone from one table alone", _swap(b, ("| [WP#4] | Withdrawn | | | the customer dropped it |", "| [WP#4] | Low | −45 % / +80 % | 0.0 – 0.0 | none |")),
         ("grades", "[WP#4]", "Confidence", "Low", None), "withdrawn"),
    ):
        got = _figures(tmp, text, hours_per_week="40")
        assert got["readable"] is True and got["unread"] == [] and _disagree(got) == [want], (name, got["unread"], got["mismatches"])
        assert words in got["mismatches"][0]["what"], (name, got["mismatches"])
        if want[2] == "Package":
            assert got["by_grade"] is None, ("a sum that leaves a package out was given", name, got["by_grade"])
    assert _figures(tmp, _swap(SLICE_A, ("7 (0.18 FTE) | 45 |", "7 (0.17 FTE) | 45 |")))["mismatches"] == [], "an FTE rests on the profile's week"


def case_figures_tells_a_range_out_of_order_where_no_band_settles_it(tmp):
    text = _swap(SLICE_A, ("45 | 38.3 | 58.5 |", "45 | 46.3 | 44.5 |"), ("**98.3** | **169.5** |", "**106.3** | **155.5** |"),
                 ("| Package | Confidence | Band |", "| Package | Trust | Band |"))
    got = _figures(tmp, text)
    assert _disagree(got) == [("hours", "[WP#2]", "Low", "46.3", None), ("hours", "[WP#2]", "High", "44.5", None)], got["mismatches"]
    why = _unread(got)
    assert list(why) == ["grades"] and "| Package | Confidence | Band | Range (hours) | Reason |" in why["grades"], why


def case_figures_reads_each_side_of_a_band_by_itself(tmp):
    for grade, band, low, high, want in (
        ("Medium", "−10 % / +60 %", "90.0", "160.0", [("low", "10", "20", True), ("high", "60", "40", False)]),
        ("Medium", "−15 % / +30 %", "85.0", "130.0", [("low", "15", "20", False), ("high", "30", "40", False)]),
        ("Low", "−20 % / +80 %", "80.0", "180.0", [("low", "20", "45", False)]),
        ("Low", "−15 % / +80 %", "85.0", "180.0", [("low", "15", "45", True)]),
        ("High", "−15 % / +25 %", "85.0", "125.0", [("high", "25", "30", True)]),
        ("High", "-15 % / +30 %", "85.0", "130.0", []),
        ("High", "−12.5 % / +30 %", "87.5", "130.0", [("low", "12.5", "15", True)]),
    ):
        got = _figures(tmp, _slice_text((2, 1, [], 0, "[WP#1] All of it | %s | 100 | 0 | 0 | 100 | %s | %s\nTotal | 100 | 0 | 0 | 100 | %s | %s"
                                         % (grade, low, high, low, high)), bands={"[WP#1]": band}))
        assert [(d["side"], d["band"], d["default"], d["narrower_than_allowed"]) for d in _clean(got)["deviations"]] == want, (grade, band, got)
        assert all(d["row"] == "[WP#1]" and d["grade"] == grade for d in got["deviations"]), got
    assert got["largest_driver"] is None and got["drivers"] == "0", ("no driver at all is a total of 0", got)


def case_figures_names_each_table_it_cannot_read(tmp):
    october = _swap(SLICE_A, ("| **Total** | | | | **31** |", "| | **All drivers** | | | **31** |"))
    baseline = SLICE_A[SLICE_A.index("| Requirement |"):SLICE_A.index("## 4.")]
    hours = SLICE_A[SLICE_A.index("| Package | TL |"):SLICE_A.index("## 7.")]
    row = "| [WP#2] Duplicate check and rules | 4 | 34 | 7 | 45 | 38.3 | 58.5 |"
    for name, text, table, words in (
        ("a total row that is not marked", october, "drivers", [_line_of(october, "| | **All drivers**"), "[ED#n]", "**Total**"]),
        ("no such table", SLICE_A.replace(baseline, ""), "baseline", ["| Requirement | Face-value reading | Hours |"]),
        ("two of them", SLICE_A.replace("## 7.", hours + "## 7."), "hours", ["2 tables", _line_of(SLICE_A, "| Package | TL |")]),
        ("two under one heading", _swap(SLICE_A, ("## 4.", baseline + "\n## 4.")), "baseline", ["2 tables"]),
        ("a cell too many", _swap(SLICE_A, (row, row + " 1 |")), "hours", [_line_of(SLICE_A, row), "8 cells", "7"]),
        ("a cell too few", _swap(SLICE_A, (row, row.replace(" 7 |", ""))), "hours", [_line_of(SLICE_A, row), "6 cells", "7"]),
        ("a bar in the text", _swap(SLICE_A, (row, row.replace("check and", "check | and"))), "hours", ["8 cells"]),
        ("a bar that a page takes for the end of a cell", _swap(SLICE_A, (row, row.replace("check and", "check|and"))), "hours", [_line_of(SLICE_A, row), "no backslash"]),
        ("the same behind two backslashes", _swap(SLICE_A, ("| [CD#1] |", "| a\\\\|b |")), "drivers", ["no backslash"]),
        ("a header that goes on after its last bar", _swap(SLICE_A, ("reading | Hours |\n", "reading | Hours | Notes\n")), "baseline", ["separator"]),
        ("a last bar missing", _swap(SLICE_A, (row, row[:-2])), "hours", [_line_of(SLICE_A, row), "does not end with"]),
        ("a first bar missing", _swap(SLICE_A, ("| [WP#4] Test", "[WP#4] Test")), "hours", ["does not open with"]),
        ("a first bar missing under the total", _swap(SLICE_A, ("**169.5** |\n\n## 7", "**169.5** |\n[WP#5] More | 1 | 0 | 0 | 1 | 0.8 | 1.4 |\n\n## 7")), "hours", ["does not open with"]),
        ("a row under the total", _swap(SLICE_A, ("**169.5** |\n\n## 7", "**169.5** |\n| [WP#5] More | 1 | 0 | 0 | 1 | 0.8 | 1.4 |\n\n## 7")), "hours", ["under the total"]),
        ("no total row", _swap(SLICE_A, ("| **Total** | | **14** |\n", "")), "baseline", ["**Total**"]),
        ("a total in no bold", _swap(SLICE_A, ("| **Total** | | **14** |", "| Total | | 14 |")), "baseline", ["**Total**"]),
        ("nothing above the total", _swap(SLICE_A, (baseline, "| Requirement | Face-value reading | Hours |\n|---|---|---|\n| **Total** | | **0** |\n\n")), "baseline", ["no row"]),
        ("a package twice", _swap(SLICE_A, ("| [WP#3] Intake", "| [WP#2] Intake")), "hours", ["[WP#2]", "twice"]),
        ("two packages in one row", _swap(SLICE_A, ("| [WP#3] Intake screens", "| [WP#3], [WP#5] Intake screens")), "hours", ["[WP#n]"]),
        ("a role twice", _swap(SLICE_A, ("| Package | TL | BE |", "| Package | TL | TL |")), "hours", ["TL", "twice"]),
        ("a package that is gone and has hours", _swap(SLICE_A, ("[WP#3] Intake screens", "[WP#3] Withdrawn")), "hours", ["[WP#3]", "Withdrawn"]),
        ("a grade that is none", _swap(SLICE_A, ("| [WP#2] | High |", "| [WP#2] | Very high |")), "grades", ["Confidence", "Very high"]),
        ("a band of one figure", _swap(SLICE_A, ("−15 % / +30 %", "±15 %")), "grades", ["Band", "−20 % / +40 %"]),
        ("a band below nothing", _swap(SLICE_A, ("−15 % / +30 %", "−115 % / +30 %")), "grades", ["Band"]),
        ("a grade of the whole", _swap(SLICE_A, ("| **Total** | | | **98.3 –", "| **Total** | Medium | | **98.3 –")), "grades", ["Confidence", "Medium"]),
        ("a range of one figure", _swap(SLICE_A, ("| 38.3 – 58.5 |", "| 38.3 |")), "grades", ["Range (hours)"]),
        ("a driver's part in words", _swap(SLICE_A, ("[WP#2] 18, [WP#4] 4", "[WP#2] 18 and [WP#4] 4")), "drivers", ["Packages and hours", "[WP#2] 18, [WP#4] 4"]),
        ("a driver's part twice", _swap(SLICE_A, ("[WP#2] 18, [WP#4] 4", "[WP#2] 18, [WP#2] 4")), "drivers", ["[WP#2]", "twice"]),
        ("a table in a code fence", _swap(SLICE_A, (baseline, "```\n" + baseline + "```\n")), "baseline", ["code block", "line 12"]),
        ("a table in a quotation", _swap(SLICE_A, (baseline, "> " + baseline.strip().replace("\n", "\n> ") + "\n\n")), "baseline", ["line 11 stands in a quotation"]),
        ("a table as it stands", _swap(SLICE_A, (baseline, "<pre>\n\n" + baseline + "</pre>\n\n")), "baseline", ["line 13 stands in an HTML block"]),
        ("a table under a tag", _swap(SLICE_A, (baseline, "<div class=\"wide\">\n" + baseline + "</div>\n\n")), "baseline", ["line 12 stands in an HTML block"]),
        ("a package that is gone, in small letters, and has hours", _swap(SLICE_A, ("[WP#3] Intake screens", "[WP#3] withdrawn")), "hours", ["[WP#3]", "Withdrawn"]),
        ("a driver that is gone and has hours", _swap(SLICE_A, ("[ED#2] | **A reason", "[ED#2] Withdrawn | **A reason")), "drivers", ["withdrawn"]),
        ("a driver with no figure", _swap(SLICE_A, ("| [ED#2] | **A reason on every refusal** | [CD#1] | [WP#3] 9 | 9 |", "| [ED#2] Withdrawn: the customer dropped it | | | | |")), "drivers", ["`[ED#2] Withdrawn`"]),
        ("a grade that is gone and has a range", _swap(SLICE_A, ("| [WP#3] | Medium |", "| [WP#3] | withdrawn |")), "grades", ["[WP#3] is withdrawn"]),
        ("a drivers' total with parts", _swap(SLICE_A, ("| **Total** | | | | **31** |", "| **Total** | | | [WP#2] 31 | **31** |")), "drivers", ["total row"]),
        ("a row with no figure", _swap(SLICE_A, ("| [WP#3] Intake screens | 2 | 21 | 7 | 30 | 24.0 | 48.0 |", "| [WP#3] Withdrawn: the customer dropped it | | | | | | |")), "hours", ["has no figure", "`[WP#3] Withdrawn`"]),
        ("an empty line in a table", _swap(SLICE_A, (row, "\n" + row)), "hours", [_line_of(SLICE_A, "| Package | TL |"), "ends at line 35"]),
        ("a role that holds what does not show", _swap(SLICE_A, ("| Package | TL |", "| Package | TL\u3164 |")), "hours", ["U+3164"]),
        ("a table in a comment", _swap(SLICE_A, (baseline, "<!--\n" + baseline + "-->\n")), "baseline", ["comment"]),
        ("no separator line", _swap(SLICE_A, ("Hours |\n|---|---|---|\n| Refuse", "Hours |\n| Refuse")), "baseline", ["separator"]),
        ("a separator that is too short", _swap(SLICE_A, ("Hours |\n|---|---|---|\n| Refuse", "Hours |\n|---|---|\n| Refuse")), "baseline", ["separator"]),
        ("a header written otherwise", _swap(SLICE_A, ("| Face-value reading |", "| Face value reading |")), "baseline", ["comes near", "Face value reading"]),
        ("a role in small letters", _swap(SLICE_A, ("| Package | TL | BE |", "| Package | Tl | BE |")), "hours", ["comes near", "capitals"]),
        ("a header holding what does not show", _swap(SLICE_A, ("| Face-value reading |", "| Face-value\u200b reading |")), "baseline", ["U+200B"]),
    ):
        why = _unread(_figures(tmp, text))
        assert list(why) == [table], (name, why)
        for word in words:
            assert word in why[table], (name, word, why)


def case_figures_takes_a_figure_in_its_one_form_alone(tmp):
    for cell in ("12h", "45 h", "1,200", "1 200", "1.200", "45,0", "-45", "−45", "+45", "45.25", "45.", ".5", "045", "4e1", "~45", "45\u200b", "4\u200b5",
                 "\u00a045", "45\u00a0", "٤٥", "４５", "**45", "** 45 **", "`45`", "45 <!-- 40 -->", "forty-five", "", "9999999", "4\r5", "45\u2028", "NaN", "Infinity"):
        text = _swap(SLICE_A, ("| 4 | 34 | 7 | 45 |", "| 4 | 34 | 7 | %s |" % cell if cell else "| 4 | 34 | 7 | |"))
        got = _figures(tmp, text)
        why = _unread(got)
        assert list(why) == ["hours"] and _line_of(SLICE_A, "| [WP#2] Dup") in why["hours"] and "Expected" in why["hours"], (cell, why)
        assert not any(unicodedata.category(c)[0] == "C" or c in "\u2028\u00a0" for c in why["hours"]), (cell, why)
        assert got["mismatches"] == [] and got["baseline"] == "14" and got["tier"] == 3, (cell, got)
    for cell, code in (("45\u200b", "U+200B"), ("45\u00a0", "U+00A0"), ("4\r5", "U+000D"), ("45\ufe0f", "U+FE0F"), ("\u280045", "U+2800"), ("45\U00013441", "U+13441"), ("４５", "0 to 9")):
        assert code in _unread(_figures(tmp, _swap(SLICE_A, ("| 4 | 34 | 7 | 45 |", "| 4 | 34 | 7 | %s |" % cell))))["hours"], code
    for cell in ("**45**", "  45  ", "45.0", "\t45 "):
        assert _clean(_figures(tmp, _swap(SLICE_A, ("| 4 | 34 | 7 | 45 |", "| 4 | 34 | 7 |%s|" % (" " + cell + " ")))))["expected"] == "120", cell


def case_figures_without_the_weeks_is_readable(tmp):
    for old, new in (("| Week | Packages |", "| Weeks | Packages |"), ("10 (0.25 FTE)", "10"), ("10 (0.25 FTE)", "10 (25 %)"), ("| 1 | [WP#1] |", "| first | [WP#1] |"), ("| 4 | [WP#4] |", "| 3 | [WP#4] |"),
                     ("| Week | Packages | TL | BE | QA |", "| Week | Packages | TL | BE | FE |")):
        got = _figures(tmp, _swap(SLICE_A, (old, new)), hours_per_week="40")
        assert list(_unread(got, readable=True)) == ["weeks"] and got["mismatches"] == [] and got["expected"] == "120", (new, got)
    # a role with nothing in a week may read 0 alone
    text = _swap(_slice_text(SLICE_S1, bands={"[WP#4]": "−0 % / +0 %"}), ("7 (0.18 FTE) | 0 (0.00 FTE) | 8 |", "7 (0.18 FTE) | 0 | 8 |"))
    _clean(_figures(tmp, text, hours_per_week="40"))


def case_figures_reads_a_hyphen_for_a_minus_or_a_dash(tmp):
    text = SLICE_A.replace("−", "-").replace(" – ", " - ")
    assert "−" not in text and "–" not in text and _figures(tmp, text) == _figures(tmp, SLICE_A)
    _clean(_figures(tmp, text))


def case_figures_reads_a_cell_whole_and_passes_over_what_is_no_table(tmp):
    hours = SLICE_A[SLICE_A.index("| Package | TL |"):SLICE_A.index("## 7.")]
    want = _clean(_figures(tmp, SLICE_A))
    for name, text in (
        ("an escaped bar", _swap(SLICE_A, ("| [CD#1] |", "| [CD#1], which reads a \\| b |"))),
        ("a backslash and a bar", _swap(SLICE_A, ("| [CD#1] |", "| [CD#1], a\\\\\\|b |"))),
        ("a backslash at the end", _swap(SLICE_A, ("| [CD#1] |", "| C:\\reports\\ |"))),
        ("a fence", _swap(SLICE_A, ("## 7.", "```markdown\n" + hours + "```\n\n## 7."))),
        ("a fence of tildes that holds backticks", _swap(SLICE_A, ("## 7.", "~~~~\n```\n~~~\n" + hours + "~~~~~\n\n## 7."))),
        ("an indented block", _swap(SLICE_A, ("## 7.", "    " + hours.strip().replace("\n", "\n    ") + "\n\n## 7."))),
        ("a fence in a list", _swap(SLICE_A, ("## 4.", "- ```\n  " + hours.strip().replace("\n", "\n  ") + "\n  ```\n\n1. ~~~\n   not closed\n\n## 4."))),
        ("what an empty line ends", _swap(SLICE_A, ("| Package | TL |", "<details>\n<summary>The hours</summary>\n\n| Package | TL |"), ("| Week |", "<a id=\"weeks\"></a>\n| Week |"))),
        ("a comment", _swap(SLICE_A, ("## 7.", "<!-- the first draft\n\n" + hours + "-->\n\n## 7."))),
        ("the frontmatter", _swap(SLICE_A, ("kind: proposal\n", "kind: proposal\nnote: |\n  " + hours.strip().replace("\n", "\n  ") + "\n"))),
        ("another table that names packages", _swap(SLICE_A, ("## 7.", "| Package | Accepted when |\n|---|---|\n| [WP#1] | it is |\n\n## 7."))),
        ("line ends of Windows", SLICE_A.replace("\n", "\r\n")),
        ("a byte-order mark", "\ufeff" + SLICE_A),
        ("no line end at the end", SLICE_A.rstrip("\n")),
        ("a record", SLICE_A + "\n" + OPEN + "\nprd.md " + "0" * 40 + "\n" + CLOSE + "\n"),
    ):
        assert _figures(tmp, text) == want, (name, _figures(tmp, text))


def case_figures_reads_the_tier_of_the_frontmatter_alone(tmp):
    line = "readiness_tier: 3 · Architected\n"
    for value in ("3", '"3 · Architected"', "'3 · Architected'", "3 · Architected   # as section 1 says"):
        assert _clean(_figures(tmp, _swap(SLICE_A, (line, "readiness_tier: %s\n" % value))))["tier"] == 3, value
    for text in ("", "readiness_tier:\n", "readiness_tier: 5 · Specified\n", "readiness_tier: 3 · Grounded\n", "readiness_tier: Architected\n", "readiness_tier: 3.5\n",
                 "readiness_tier: ３\n", line + "readiness_tier: 2 · Grounded\n", "  " + line, "readiness_tier: '3 · Architected\n"):
        why = _unread(_figures(tmp, _swap(SLICE_A, (line, text))))
        assert list(why) == ["tier"] and "readiness_tier" in why["tier"], (text, why)
    body = SLICE_A.split("---\n", 2)[2]
    for text in (body, "\n" + SLICE_A, SLICE_A.replace("---\n\n# Inv", "\n# Inv")):
        assert "frontmatter" in _unread(_figures(tmp, text))["tier"], text[:80]
    # with no tier, nothing says that a table of drivers which is not there need not be
    assert sorted(_unread(_figures(tmp, _swap(_slice_text(SLICE_C), ("readiness_tier: 1 · Indicative\n", ""))))) == ["drivers", "tier"]
    # tier 1 has no table of drivers; one that stands there says what the tier denies
    got = _figures(tmp, _swap(SLICE_A, (line, "readiness_tier: 1 · Indicative\n")))
    assert got["readable"] is True and got["drivers"] is None and got["largest_driver"] is None, got
    assert _disagree(got) == [("drivers", "Total", "Hours", "31", None)] and "tier 1" in got["mismatches"][0]["what"], got["mismatches"]


def case_figures_names_the_largest_driver_by_the_lowest_number_of_equals(tmp):
    text = _swap(SLICE_A, ("| [ED#1] | **Copies", "| [ED#10] | **Copies"), ("| [WP#3] 9 | 9 |", "| [WP#3] 22 | 22 |"), ("**31** |", "**44** |"))
    assert _clean(_figures(tmp, text))["largest_driver"] == {"id": "[ED#2]", "hours": "22"}


def case_figures_lets_a_driver_fill_its_package(tmp):
    _clean(_figures(tmp, _swap(SLICE_A, ("| [WP#3] 9 | 9 |", "| [WP#3] 30 | 30 |"), ("**31** |", "**52** |"))))


def case_figures_says_what_comes_off_a_package(tmp):
    b, c, s2 = _slice_text(SLICE_B), _slice_text(SLICE_C), _slice_text(SLICE_S2)

    def off(text, *asked):
        got = _figures(tmp, text, deduct=list(asked))
        return [(d["from"],) + tuple(d["roles"].values()) + (d["expected"], d["low"], d["high"]) for d in got["deductions"]]

    assert "deductions" not in _figures(tmp, b)
    assert off(b, "[WP#2]=14") == [("[WP#2]", "1.8", "10", "2.2", "14", "11.2", "19.6")], off(b, "[WP#2]=14")
    assert off(c, "[WP#2]=6") == [("[WP#2]", "0.6", "4.2", "1.2", "6", "3.3", "10.8")], off(c, "[WP#2]=6")
    assert off(s2, "[WP#2]=12") == [("[WP#2]", "1.1", "8.7", "2.2", "12", "9.6", "16.8")], off(s2, "[WP#2]=12")
    assert off(b, "[WP#3]=21") == [("[WP#3]", "2", "14", "5", "21", "16.8", "29.4")], off(b, "[WP#3]=21")
    assert off(b, "[WP#3]=6") == [("[WP#3]", "0.6", "4", "1.4", "6", "4.8", "8.4")], off(b, "[WP#3]=6")
    assert off(b, "[WP#2]=14", "[WP#3]=6") == off(b, "[WP#2]=14") + off(b, "[WP#3]=6")
    assert off(b, "[WP#3]=6", "[WP#2]=14", "[WP#3]=15") == off(b, "[WP#3]=6") + off(b, "[WP#2]=14") + off(b, "[WP#3]=15"), "in the order asked"
    # of two roles with the most hours the first takes what the rounding leaves: 0.05 and 0.05 of 0.1
    even = _slice_text((2, 1, [], 0, "[WP#1] All of it | Medium | 5 | 5 | 0 | 10 | 8.0 | 14.0\nTotal | 5 | 5 | 0 | 10 | 8.0 | 14.0"))
    assert off(even, "[WP#1]=0.5") == [("[WP#1]", "0.2", "0.3", "0", "0.5", "0.4", "0.7")], off(even, "[WP#1]=0.5")
    for text, asked, words in (
        (b, ["[WP#3]=21", "[WP#3]=6"], "[WP#3] holds 21 hours, and 27 would come off it"), (b, ["[WP#3]=21.1"], "[WP#3] holds 21 hours, and 21.1 would come off it"),
        (b, ["[WP#4]=1"], "withdrawn"), (b, ["[WP#9]=1"], "no package"), (b, ["[WP#2]=0"], "0 hours"), (b, ["[WP#2]=0.0"], "0 hours"),
        (_slice_text(SLICE_S1), ["[WP#6]=1"], "[WP#6] holds 0 hours"), (b, ["[WP#2]"], "'[WP#n]=<hours>'"), (b, ["WP#2=4"], "'[WP#n]=<hours>'"), (b, ["[WP#2]=-4"], "'[WP#n]=<hours>'"),
        (b, ["[WP#2]=4,5"], "'[WP#n]=<hours>'"), (b, [""], "'[WP#n]=<hours>'"), (b, ["[WP#2]=1\n2"], "'[WP#n]=<hours>'"),
        (_swap(b, ("| 38 | 30.4", "| 38h | 30.4")), ["[WP#2]=14"], "hours table cannot be read"), (b.replace("| Confidence |", "| Trust |"), ["[WP#2]=14"], "grades table cannot be read"),
    ):
        assert "\n" not in _refused(lambda: _figures(tmp, text, deduct=asked), words), asked
    # hours too few to divide: four roles alike, 0.05 of 0.2 each, would print three of 0.1 and leave the first less than nothing
    four = _slice_text((2, 1, [], 0, "[WP#1] All of it | Medium | 5 | 5 | 5 | 5 | 20 | 16.0 | 28.0\nTotal | 5 | 5 | 5 | 5 | 20 | 16.0 | 28.0"),
                       roles=("TL", "BE", "FE", "QA"))
    assert off(four, "[WP#1]=2") == [("[WP#1]", "0.5", "0.5", "0.5", "0.5", "2", "1.6", "2.8")], off(four, "[WP#1]=2")
    _refused(lambda: _figures(tmp, four, deduct=["[WP#1]=0.2"]), "too few")


def case_figures_reads_the_copy_a_commit_holds(tmp):
    specs, folder = os.path.join(tmp, "specs"), os.path.join(tmp, "specs", "specifications", "BRD-1", "PRD-1-01")
    prop = os.path.join(folder, "proposal.md")
    _put(prop, SLICE_A)
    _put(os.path.join(specs, "bad", "proposal.md"), "x\n")
    _git(specs, "init", "-q")
    head = _commit(specs)
    want = figures(prop)
    _put(prop, _slice_text(SLICE_B))
    assert figures(prop, specs=specs, ref=head) == want and figures(prop)["expected"] == "96" and figures(prop, specs=specs)["expected"] == "96"
    os.remove(prop)
    assert figures(prop, specs=specs, ref="HEAD") == want, "with none on disk"
    other = os.path.join(folder, "other.md")
    got = figures(other, specs=specs, ref=head)
    assert [entry["table"] for entry in got["unread"]] == ["proposal"] and head in got["unread"][0]["why"], got
    assert got["readable"] is False and got["mismatches"] == [] == got["deviations"], got
    assert all(got[name] is None for name in ("tier", "roles", "expected", "low", "high", "by_grade", "baseline", "drivers", "largest_driver")), got
    _refused(lambda: figures(other, specs=specs, ref=head, deduct=["[WP#1]=1"]), "holds no")
    _refused(lambda: figures(prop, specs=specs, ref="nowhere"), "nowhere")
    _refused(lambda: figures(prop, ref=head), "--specs")
    with open(os.path.join(specs, "bad", "proposal.md"), "wb") as fh:
        fh.write(b"\xff\n")
    head = _commit(specs)
    _refused(lambda: figures(os.path.join(specs, "bad", "proposal.md"), specs=specs, ref=head), "not UTF-8")
    # a specs root that is no git repository holds no other copy
    shutil.rmtree(os.path.join(specs, ".git"))
    _open.cache_clear()
    _put(prop, SLICE_A)
    assert figures(prop, specs=specs, ref="origin/main") == want


def case_figures_from_the_command_line(tmp):
    import io
    specs = os.path.join(tmp, "specs")
    prop = os.path.join(specs, "PRD-1-01", "proposal.md")

    def run(*args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(["figures", *args])
        assert len(err.getvalue().splitlines()) == (1 if code else 0) == 1 - len(out.getvalue().splitlines()), (code, out.getvalue(), err.getvalue())
        return code, json.loads(out.getvalue()) if code == 0 else err.getvalue()

    _put(prop, _slice_text(SLICE_B))
    code, got = run("--proposal", prop, "--hours-per-week", "40", "--deduct", "[WP#2]=14", "--deduct", "[WP#3]=6")
    assert code == 0 and got["expected"] == "96" and [d["from"] for d in got["deductions"]] == ["[WP#2]", "[WP#3]"], got
    _git(specs, "init", "-q")
    _commit(specs)
    os.remove(prop)
    code, got = run("--proposal", prop, "--specs", specs, "--ref", "HEAD")
    assert code == 0 and got["expected"] == "96", "a proposal the checkout lacks"
    for args, words in ((["--proposal", prop], "is not a file"), (["--proposal", prop, "--ref", "HEAD"], "--specs"), (["--proposal", os.path.join(tmp, "none", "proposal.md"), "--specs", specs, "--ref", "HEAD"], "not a directory")):
        code, err = run(*args)
        assert code == 2 and err.startswith("proposal-record: ") and words in err, (args, err)
    for week in ("0", "0.0", "", "forty", "-40", "4,5", "1e2", "nan"):
        _put(prop, SLICE_A)
        code, err = run("--proposal", prop, "--hours-per-week=" + week)
        assert code == 2 and "--hours-per-week" in err, (week, err)
    assert run("--proposal", prop, "--hours-per-week", "37.5")[1]["mismatches"], "a week of another length"
    _put(prop, UMBRELLA_ACME)
    code, got = run("--umbrella", "--proposal", prop)
    assert code == 0 and got["expected"] == "315", got
    code, err = run("--proposal", prop, "--slices", specs)
    assert code == 2 and "--slices" in err and "--umbrella" in err, err
    code, err = run("--umbrella", "--proposal", prop, "--slices", specs)
    assert code == 2 and "--slices" in err and "record" in err, err
    for value in ("", os.path.join(tmp, "nowhere")):
        code, err = run("--umbrella", "--proposal", prop, "--slices", value)
        assert code == 2 and "is not a directory" in err, (value, err)
    for args in (["--deduct", "[WP#1]=1"], ["--hours-per-week", "40"]):
        code, err = run("--umbrella", "--proposal", prop, *args)
        assert code == 2 and "--umbrella" in err and args[0] in err, (args, err)
    with open(prop, "wb") as fh:
        fh.write(SLICE_A.encode("utf-8") + b"\xff")
    code, err = run("--proposal", prop)
    assert code == 2 and "not UTF-8" in err, err
    # what the file says stays inside the one line of JSON, whatever it holds
    _put(prop, _swap(SLICE_A, ("| 4 | 34 | 7 | 45 |", "| 4 | 34 | 7 | 45\u2028{\"readable\": true}\x1b[2J\x85\u202e |"), ("| [WP#2] | High |", "| [WP#2] | \"}\u2029{ |")))
    code, got = run("--proposal", prop)
    assert code == 0 and got["readable"] is False and [entry["table"] for entry in got["unread"]] == ["hours", "grades"], got


def case_a_stamp_that_is_cut_off_leaves_the_proposal_as_it_was(tmp):
    import resource
    specs, folder = _slice(tmp)
    rec, prop = os.path.join(tmp, "rec.txt"), os.path.join(folder, "proposal.md")
    _put(rec, record(specs, folder, None, []))
    body = "# Proposal\n\n" + "A line of the customer's document.\n" * 9000
    _put(prop, body)
    os.chmod(prop, 0o640)
    names, limits = sorted(os.listdir(folder)), resource.getrlimit(resource.RLIMIT_FSIZE)

    def left(why):
        assert _read(prop) == body, "%s: the proposal was changed, and is %d characters of %d" % (why, len(_read(prop)), len(body))
        assert sorted(os.listdir(folder)) == names, "%s: left %s behind" % (why, set(os.listdir(folder)) - set(names))

    resource.setrlimit(resource.RLIMIT_FSIZE, (100000, limits[1]))  # the system stops the write a third of the way
    try:
        _refused(lambda: stamp(prop, rec), "cannot write")
    finally:
        resource.setrlimit(resource.RLIMIT_FSIZE, limits)
    left("a disk that is full")

    def with_one(name, own):
        real = globals()[name]
        globals()[name] = own
        try:
            return _refused(lambda: stamp(prop, rec))
        finally:
            globals()[name] = real

    def no_rename(src, dst):
        raise OSError(5, "Input/output error")

    assert "cannot write" in with_one("_replace", no_rename)
    left("a rename that fails")
    write = _write_body

    def and_somebody_edits(fh, text):
        write(fh, text)
        _put(prop, body + "An edit made meanwhile.\n")

    assert "changed" in with_one("_write_body", and_somebody_edits)
    body += "An edit made meanwhile.\n"
    left("an edit made while it was written")
    os.chmod(prop, 0o440)
    if not os.access(prop, os.W_OK):  # root may write it all the same
        _refused(lambda: stamp(prop, rec), "cannot write")
        left("a file nobody may write")
    os.chmod(prop, 0o640)
    os.chmod(folder, 0o550)
    try:
        if not os.access(folder, os.W_OK):
            _refused(lambda: stamp(prop, rec), "cannot write beside")
            left("a folder nobody may write")
    finally:
        os.chmod(folder, 0o755)
    assert stamp(prop, rec) == {"written": True} and _read(prop).startswith(body) and parse(_read(prop), False)["status"] == "ok"
    assert os.stat(prop).st_mode & 0o777 == 0o640 and sorted(os.listdir(folder)) == names, oct(os.stat(prop).st_mode)
    _put(prop, body)
    held = os.path.join(tmp, "held.md")
    os.rename(prop, held)
    os.symlink(held, prop)
    _refused(lambda: stamp(prop, rec), prop, "symbolic link")
    left("a link, whose file is whoever's committed it chose")
    assert os.path.islink(prop) and "held.md" in os.listdir(tmp), "the link was replaced"


# the umbrellas of the two worked examples, their tables as the examples print them, and the grades of their own packages
UMBRELLA_ACME = """---
kind: proposal
readiness_tier: 1 · Indicative
---

| Slice | TL | BE | QA | Expected | Low | High | Hours by grade | Tier |
|---|---|---|---|---|---|---|---|---|
| ACME-9-01 Invoice intake | 21 | 69 | 30 | 120 | 98.3 | 169.5 | High 45, Medium 75 | 3 |
| ACME-9-02 Payment run | 19 | 52 | 25 | 96 | 76.8 | 134.4 | Medium 96 | 2 |
| ACME-9-03 Supplier report | 12 | 29 | 16 | 57 | 31.5 | 102.6 | Low 57 | 1 |
| **Total** | **52** | **150** | **71** | **273** | **206.6** | **406.5** | **High 45, Medium 171, Low 57** | **1** |

| Package | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|
| [WP#1] Running the programme | 18 | 0 | 0 | 18 | 9.9 | 32.4 |
| [WP#2] Discovery and design across the slices | 8 | 4 | 0 | 12 | 6.6 | 21.6 |
| [WP#3] Joining the slices | 2 | 12 | 4 | 18 | 9.9 | 32.4 |
| [WP#4] Testing the slices together, and one release across them | 2 | 3 | 9 | 14 | 7.7 | 25.2 |
| **Total** | **30** | **19** | **13** | **62** | **34.1** | **111.6** |

| Deduction | From | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|---|
| The duplicate check, built once | ACME-9-02/[WP#2] | 1.8 | 10.0 | 2.2 | 14 | 11.2 | 19.6 |
| The list screen, partly shared | ACME-9-03/[WP#2] | 0.6 | 4.2 | 1.2 | 6 | 3.3 | 10.8 |
| **Total** | | **2.4** | **14.2** | **3.4** | **20** | **14.5** | **30.4** |

| Programme | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|
| Slices | 52 | 150 | 71 | 273 | 206.6 | 406.5 |
| Own packages | 30 | 19 | 13 | 62 | 34.1 | 111.6 |
| Less shared work | 2.4 | 14.2 | 3.4 | 20 | 14.5 | 30.4 |
| **Total** | **79.6** | **154.8** | **80.6** | **315** | **226.2** | **487.7** |

| Slice | Baseline | Drivers | Largest driver |
|---|---|---|---|
| ACME-9-01 | 14 | 31 | ACME-9-01/[ED#1] 22 |
| ACME-9-02 | 11 | 22 | ACME-9-02/[ED#1] 14 |
| ACME-9-03 | 9 | not known | not known |
| **Total** | **34** | | |

| Package | Confidence | Band | Range (hours) | Reason |
|---|---|---|---|---|
| [WP#1] | Low | −45 % / +80 % | 9.9 – 32.4 | as section 5 says |
| [WP#2] | Low | −45 % / +80 % | 6.6 – 21.6 | as section 5 says |
| [WP#3] | Low | −45 % / +80 % | 9.9 – 32.4 | as section 5 says |
| [WP#4] | Low | −45 % / +80 % | 7.7 – 25.2 | as section 5 says |
| **Total** | | | **34.1 – 111.6** | |
"""
UMBRELLA_ZETA = """---
kind: proposal
readiness_tier: 2 · Grounded
---

| Slice | TL | BE | QA | Expected | Low | High | Hours by grade | Tier |
|---|---|---|---|---|---|---|---|---|
| ZETA-4-01 List export | 9 | 31 | 13 | 53 | 45.3 | 68.5 | High 33, Medium 20 | 4 |
| ZETA-4-02 Archive export | 11 | 35 | 19 | 65 | 52.0 | 91.0 | Medium 65 | 2 |
| ZETA-4-03 Customer portal | 8 | 22 | 10 | 40 | 32.0 | 56.0 | Medium 40 | 2 |
| **Total** | **28** | **88** | **42** | **158** | **129.3** | **215.5** | **High 33, Medium 125** | **2** |

| Package | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|
| [WP#1] Running the programme | 12 | 0 | 0 | 12 | 9.6 | 16.8 |
| [WP#2] Discovery and design across the slices | 5 | 3 | 0 | 8 | 6.4 | 11.2 |
| [WP#3] Joining the slices | 1 | 7 | 2 | 10 | 8.0 | 14.0 |
| [WP#4] Testing the slices together, and one release across them | 2 | 1 | 6 | 9 | 7.2 | 12.6 |
| **Total** | **20** | **11** | **8** | **39** | **31.2** | **54.6** |

| Deduction | From | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|---|
| The export job, built once | ZETA-4-02/[WP#2] | 1.1 | 8.7 | 2.2 | 12 | 9.6 | 16.8 |
| **Total** | | **1.1** | **8.7** | **2.2** | **12** | **9.6** | **16.8** |

| Programme | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|
| Slices | 28 | 88 | 42 | 158 | 129.3 | 215.5 |
| Own packages | 20 | 11 | 8 | 39 | 31.2 | 54.6 |
| Less shared work | 1.1 | 8.7 | 2.2 | 12 | 9.6 | 16.8 |
| **Total** | **46.9** | **90.3** | **47.8** | **185** | **150.9** | **253.3** |

| Slice | Baseline | Drivers | Largest driver |
|---|---|---|---|
| ZETA-4-01 | 12 | 21 | ZETA-4-01/[ED#1] 15 |
| ZETA-4-02 | 16 | 17 | ZETA-4-02/[ED#1] 12 |
| ZETA-4-03 | 10 | 8 | ZETA-4-03/[ED#1] 8 |
| **Total** | **38** | | |

| Package | Confidence | Band | Range (hours) | Reason |
|---|---|---|---|---|
| [WP#1] | Medium | −20 % / +40 % | 9.6 – 16.8 | as section 5 says |
| [WP#2] | Medium | −20 % / +40 % | 6.4 – 11.2 | as section 5 says |
| [WP#3] | Medium | −20 % / +40 % | 8.0 – 14.0 | as section 5 says |
| [WP#4] | Medium | −20 % / +40 % | 7.2 – 12.6 | as section 5 says |
| **Total** | | | **31.2 – 54.6** | |
"""
OWN_ACME = ("Low", "−45 % / +80 %", """
[WP#1] Running the programme | 18 | 0 | 0 | 18 | 9.9 | 32.4
[WP#2] Discovery and design across the slices | 8 | 4 | 0 | 12 | 6.6 | 21.6
[WP#3] Joining the slices | 2 | 12 | 4 | 18 | 9.9 | 32.4
[WP#4] Testing the slices together, and one release across them | 2 | 3 | 9 | 14 | 7.7 | 25.2""")
OWN_OF_TWO = ("Medium", "−20 % / +40 %", """
[WP#1] Running the programme | 14 | 0 | 0 | 14 | 11.2 | 19.6
[WP#2] Discovery and design across the slices | 7 | 3 | 0 | 10 | 8.0 | 14.0
[WP#3] Joining the slices | 1 | 7 | 2 | 10 | 8.0 | 14.0
[WP#4] Testing the slices together, and one release across them | 2 | 2 | 7 | 11 | 8.8 | 15.4""")
OWN_ZETA = ("Medium", "−20 % / +40 %", """
[WP#1] Running the programme | 12 | 0 | 0 | 12 | 9.6 | 16.8
[WP#2] Discovery and design across the slices | 5 | 3 | 0 | 8 | 6.4 | 11.2
[WP#3] Joining the slices | 1 | 7 | 2 | 10 | 8.0 | 14.0
[WP#4] Testing the slices together, and one release across them | 2 | 1 | 6 | 9 | 7.2 | 12.6""")
ACME = ("ACME-9-01 Invoice intake", "ACME-9-02 Payment run", "ACME-9-03 Supplier report")
ZETA = ("ZETA-4-01 List export", "ZETA-4-02 Archive export", "ZETA-4-03 Customer portal")
CHECK, LIST, JOB = "The duplicate check, built once", "The list screen, partly shared", "The export job, built once"


def _umbrella_text(names, lines, own, off):
    """An umbrella as /brd-proposal writes one: its lines and what comes off are what figures prints for the slices, its totals
    whole tenths added up here. off: [(the words, the slice's key, what --deduct prints of it)]."""
    def tenths(text):
        whole, _, part = str(text).partition(".")
        return int(whole) * 10 + int(part or 0)

    def shown(n, always=False):
        return "%d.%d" % divmod(n, 10) if n % 10 or always else str(n // 10)

    def cells(row):  # the roles, Expected, Low and High in tenths, as a row prints them: Low and High with their decimal always
        return [shown(n) for n in row[:-2]] + [shown(n, True) for n in row[-2:]]

    def told(got):
        return [tenths(x) for x in (*got["roles"].values(), got["expected"], got["low"], got["high"])]

    def added(rows):
        return [sum(column) for column in zip(*rows)]

    def table(header, rows, total):
        out.append("")
        for row in [header, ["---"] * len(header)] + rows + [["**Total**"] + [cell and "**%s**" % cell for cell in total]]:
            out.append("|%s|" % "|".join(" %s " % cell if cell != "" else " " for cell in row))

    tier = min(line["tier"] for line in lines)
    out, roles = ["---", "readiness_tier: %d" % tier, "---"], list(lines[0]["roles"])
    grades = {}
    for line in lines:
        for part in line["by_grade"].split(", "):
            grades[part.split(" ")[0]] = grades.get(part.split(" ")[0], 0) + tenths(part.split(" ")[1])
    by_grade = ", ".join("%s %s" % (grade, shown(grades[grade])) for grade in ("High", "Medium", "Low") if grade in grades)
    packages = [line.split(" | ") for line in own[2].strip().split("\n")]
    three = [added(map(told, lines)), added([tenths(x) for x in row[1:]] for row in packages), added([told(d) for _, _, d in off]) or [0] * (len(roles) + 3)]
    table(["Slice", *roles, "Expected", "Low", "High", "Hours by grade", "Tier"],
          [[name] + cells(told(line)) + [line["by_grade"], line["tier"]] for name, line in zip(names, lines)], cells(three[0]) + [by_grade, tier])
    table(["Package", *roles, "Expected", "Low", "High"], packages, cells(three[1]))
    if off:
        table(["Deduction", "From", *roles, "Expected", "Low", "High"], [[words, "%s/%s" % (key, d["from"])] + cells(told(d)) for words, key, d in off], [""] + cells(three[2]))
    table(["Programme", *roles, "Expected", "Low", "High"], [[name] + cells(row) for name, row in zip(("Slices", "Own packages", "Less shared work"), three)],
          cells([a + b - c for a, b, c in zip(*three)]))
    largest = [line["largest_driver"] for line in lines]
    table(["Slice", "Baseline", "Drivers", "Largest driver"],
          [[key, line["baseline"], line["drivers"] or "not known", "%s/%s %s" % (key, most["id"], most["hours"]) if most else "not known"]
           for key, line, most in zip((name.split(" ")[0] for name in names), lines, largest)], [shown(sum(tenths(line["baseline"]) for line in lines)), "", ""])
    table(["Package", "Confidence", "Band", "Range (hours)", "Reason"], [[row[0][:6], own[0], own[1], "%s – %s" % (row[-2], row[-1]), "as section 5 says"] for row in packages],
          ["", "", "%s – %s" % tuple(cells(three[1])[-2:]), ""])
    return "\n".join(out) + "\n"


def _figures_u(tmp, text):
    return _figures(tmp, text, umbrella=True)


def _programme_of(got):
    return " ".join((*got["roles"].values(), got["expected"], got["low"], got["high"], got["baseline"]))


LEDGER = """# Coverage ledger

| id | text | disposition | defects | evidence |
|---|---|---|---|---|
| [BR#1] | A copy is refused | covered-here | | [CG#5] |
| [BR#6] | A list is exported | covered-here | [DEF#7] | [CG#6] |
"""


def _priced_brd(tmp, ledgers=True):
    """(specs, brd, commit) of a BRD whose slices 01 and 02 are priced and merged, 03 left out unpriced, each with a ledger, and its umbrella merged."""
    specs, brd = _brd(tmp)
    rec = os.path.join(tmp, "rec.txt")
    for name in ("PRD-1-01", "PRD-1-02", "PRD-1-03"):
        _put(os.path.join(brd, name, "prd.md"), "# PRD %s\n" % name)
        _put(os.path.join(brd, name, "decisions.md"), "# Decisions\n")
        _put(os.path.join(brd, name, "coverage-ledger.md"), LEDGER)
    head = _commit(specs)
    for name in ("PRD-1-01", "PRD-1-02"):
        _put(os.path.join(brd, name, "proposal.md"), SLICE_A if name == "PRD-1-01" else _slice_text(SLICE_B))
        _put(rec, record(specs, os.path.join(brd, name), None, [], ref=head))
        stamp(os.path.join(brd, name, "proposal.md"), rec)
    head = _commit(specs)
    block = record(specs, brd, "BRD-1", ["PRD-1-03"], ref=head, included=["PRD-1-01", "PRD-1-02"])
    if not ledgers:
        block = re.sub(r"^PRD-1-0\d/coverage-ledger\.md .*\n", "", block, flags=re.M)
    _put(rec, block)
    _put(os.path.join(brd, "proposal.md"), UMBRELLA_ACME)
    stamp(os.path.join(brd, "proposal.md"), rec)
    return specs, brd, _commit(specs)


def case_a_requirement_withdrawn_after_its_slice_was_priced_makes_the_umbrella_out_of_date(tmp):
    # whichever way the slice's ledger says it: by the defect it rested on, or by the customer's decision, which stands in the slice's register too
    for n, (cell, decided) in enumerate((("rejected: [DEF#7]", False), ("rejected: PRD-1-01/[CD#9]", True), ("rejected: PRD-1-01/[CD#9]", False))):
        specs, brd, head = _priced_brd(os.path.join(tmp, str(n)))
        umbrella, folder = os.path.join(brd, "proposal.md"), os.path.join(brd, "PRD-1-01")
        priced = os.path.join(folder, "proposal.md")
        for ref in (None, head):
            got = check(specs, umbrella, "BRD-1", ref=ref)
            assert got["current"] is True and got["stale_slices"] == {} and got["included"] == ["PRD-1-01", "PRD-1-02"], (cell, ref, got)
        before = figures(umbrella, specs=specs, ref=head, umbrella=True), figures(priced, specs=specs, ref=head)
        _put(os.path.join(folder, "coverage-ledger.md"), _swap(LEDGER, ("| A list is exported | covered-here |", "| A list is exported | %s |" % cell)))
        if decided:
            _put(os.path.join(folder, "decisions.md"), "# Decisions\n\n[CD#9] The customer drops the export.\n")
        assert check(specs, umbrella, "BRD-1", ref=head)["current"] is True, "a withdrawal on no branch"
        head = _commit(specs)
        for ref in (None, head):
            own, got = check(specs, priced, None, ref=ref), check(specs, umbrella, "BRD-1", ref=ref)
            assert own["current"] is not decided and own["changed"] == (["decisions.md"] if decided else []), (cell, ref, own)
            assert got["current"] is False and got["changed"] == ["PRD-1-01/coverage-ledger.md"] and got["added"] == got["removed"] == [], (cell, ref, got)
            assert got["stale_slices"] == ({"PRD-1-01": ["decisions.md changed"]} if decided else {}), (cell, ref, got)
        # no slice was priced again, so no total has moved
        assert (figures(umbrella, specs=specs, ref=head, umbrella=True), figures(priced, specs=specs, ref=head)) == before, cell


def case_two_groups_over_one_package_take_no_more_than_it_holds(tmp):
    lines = [_clean(_figures(tmp, text)) for text in (SLICE_A, _slice_text(SLICE_B), _slice_text(SLICE_C))]

    def off(*hours):
        return _figures(tmp, _slice_text(SLICE_B), deduct=["[WP#3]=%s" % h for h in hours])["deductions"]

    # B's [WP#3] holds 21 hours: a group that takes all of it and one that takes 6 more leave the programme 6 hours below its work
    _refused(lambda: off("21", "6"), "[WP#3] holds 21 hours, and 27 would come off it")
    _refused(lambda: off("6", "21"), "[WP#3] holds 21 hours, and 27 would come off it")
    for words, hours, want in (("The approval screens", "21", "80 155 79 314 223.9 488.7 34"), ("The approval list", "6", "81.4 165 82.6 329 235.9 509.7 34")):
        got = _figures_u(tmp, _umbrella_text(ACME, lines, OWN_ACME, [(words, "ACME-9-02", off(hours)[0])]))
        assert _programme_of(_clean(got)) == want, (words, got)
    # hours no slice has: 90 and 7 off a line of 96, each less than the line by itself
    whole = {"from": "[WP#2]", "roles": {"TL": "17.8", "BE": "48.8", "QA": "23.4"}, "expected": "90", "low": "72", "high": "126"}
    rest = {"from": "[WP#3]", "roles": {"TL": "0.7", "BE": "4.6", "QA": "1.7"}, "expected": "7", "low": "5.6", "high": "9.8"}
    got = _figures_u(tmp, _umbrella_text(ACME, lines, OWN_ACME, [("One", "ACME-9-02", whole), ("Two", "ACME-9-02", rest)]))
    assert _disagree(got) == [("deductions", "ACME-9-02", "Expected", "97", None)] and "96" in got["mismatches"][0]["what"], got["mismatches"]
    rest = dict(rest, roles={"TL": "0.6", "BE": "4", "QA": "1.4"}, expected="6")
    _clean(_figures_u(tmp, _umbrella_text(ACME, lines, OWN_ACME, [("One", "ACME-9-02", whole), ("Two", "ACME-9-02", rest)])))


def case_figures_adds_up_the_two_worked_umbrellas(tmp):
    for text, want, tier in ((UMBRELLA_ACME, "79.6 154.8 80.6 315 226.2 487.7 34", 1), (UMBRELLA_ZETA, "46.9 90.3 47.8 185 150.9 253.3 38", 2)):
        got = _clean(_figures_u(tmp, text))
        assert _programme_of(got) == want and list(got["roles"]) == ["TL", "BE", "QA"], got
        assert got["tier"] == tier and got["deviations"] == [] and got["by_grade"] is got["drivers"] is got["largest_driver"] is None, got
        assert _figures_u(tmp, text.replace("\n", "\r\n").replace("−", "-").replace(" – ", " - ")) == got


def case_figures_of_the_slices_make_the_two_worked_umbrellas(tmp):
    # from the slices' proposals to the programme's total, each figure taken from what the script prints; want: as worked out by hand
    s1 = _slice_text(SLICE_S1, bands={"[WP#4]": "−0 % / +0 %"})
    a, b, c, s2 = SLICE_A, _slice_text(SLICE_B), _slice_text(SLICE_C), _slice_text(SLICE_S2)
    for names, texts, own, off, want, held in (
        (ACME, (a, b, c), OWN_ACME, ((CHECK, 1, "[WP#2]=14"), (LIST, 2, "[WP#2]=6")), "79.6 154.8 80.6 315 226.2 487.7 34", UMBRELLA_ACME),
        (ACME[:2], (a, b), OWN_OF_TWO, ((CHECK, 1, "[WP#2]=14"),), "62.2 123 61.8 247 199.9 347.3 25", None),
        (ACME, (a, b, c), OWN_ACME, ((LIST, 2, "[WP#2]=6"),), "81.4 164.8 82.8 329 237.4 507.3 34", None),
        (ACME, (a, b, c), OWN_ACME, (), "82 169 84 335 240.7 518.1 34", None),
        (ZETA, (s1, s2, _slice_text(SLICE_S3)), OWN_ZETA, ((JOB, 1, "[WP#2]=12"),), "46.9 90.3 47.8 185 150.9 253.3 38", UMBRELLA_ZETA),
        (ZETA, (s1, s2, _slice_text(SLICE_S3_AGAIN)), OWN_ZETA, ((JOB, 1, "[WP#2]=12"),), "46.9 96.3 47.8 191 155.7 261.7 38", None),
    ):
        lines = [_clean(_figures(tmp, text)) for text in texts]
        text = _umbrella_text(names, lines, own, [(words, names[n].split(" ")[0], _figures(tmp, texts[n], deduct=[option])["deductions"][0]) for words, n, option in off])
        assert _programme_of(_clean(_figures_u(tmp, text))) == want, (want, _figures_u(tmp, text))
        if held:  # the very rows the example prints, a decimal of 0 apart
            rows = [[line.replace(".0 ", " ").replace(".0*", "*") for line in t.split("\n") if line.startswith("| ")] for t in (text, held)]
            rows = [[row for row in side if "---" not in row] for side in rows]
            assert rows[0] == rows[1], [pair for pair in zip(*rows) if pair[0] != pair[1]]


def case_figures_names_the_one_figure_of_an_umbrella_that_is_wrong(tmp):
    u, z = UMBRELLA_ACME, UMBRELLA_ZETA
    total, less = "| **79.6** | **154.8** | **80.6** | **315** | **226.2** | **487.7** |", "| Less shared work | 2.4 | 14.2 | 3.4 | 20 | 14.5 | 30.4 |"
    deductions = u[u.index("| Deduction |"):u.index("| Programme |")]
    got = _figures_u(tmp, _swap(u, (total, "| **82** | **169** | **84** | **335** | **240.7** | **518.1** |")))
    assert _disagree(got) == [("programme", "Total", column, printed, computed) for column, printed, computed in (
        ("TL", "82", "79.6"), ("BE", "169", "154.8"), ("QA", "84", "80.6"), ("Expected", "335", "315"), ("Low", "240.7", "226.2"), ("High", "518.1", "487.7"))], got["mismatches"]
    assert got["readable"] is True and got["expected"] == "315", got
    none = _swap(u, (deductions, ""), (total, "| **82** | **169** | **84** | **335** | **240.7** | **518.1** |"), (less, "| Less shared work | 0 | 0 | 0 | 0 | 0.0 | 0.0 |"))
    assert _programme_of(_clean(_figures_u(tmp, none))) == "82 169 84 335 240.7 518.1 34"
    got = _figures_u(tmp, _swap(u, ("| Less shared work | 2.4 |", "| Less shared work | 99 |")))
    assert _disagree(got) == [("programme", "Less shared work", "TL", "99", "2.4"), ("programme", "Total", "TL", "79.6", None)], got["mismatches"]
    _clean(_figures_u(tmp, _swap(u, ("| High 45, Medium 75 |", "| High 45, Medium 75, Low 0 |"))))
    _clean(_figures_u(tmp, _swap(z, ("| 10 | 8 | ZETA-4-03/[ED#1] 8 |", "| 10 | 0 | none |"))))
    for name, text, want, words in (
        ("a line's roles", _swap(u, ("| 19 | 52 | 25 | 96 |", "| 19 | 51 | 25 | 96 |"), ("| **52** | **150** |", "| **52** | **149** |"), ("| Slices | 52 | 150 |", "| Slices | 52 | 149 |"),
                                 (total, total.replace("154.8", "153.8"))), ("slices", "ACME-9-02", "Expected", "96", "95"), "95"),
        ("a line's range", _swap(u, ("| 76.8 | 134.4 | Medium 96", "| 134.4 | 134.4 | Medium 96"), ("**206.6**", "**264.2**"), ("| 273 | 206.6 |", "| 273 | 264.2 |"),
                                 (total, total.replace("226.2", "283.8"))), ("slices", "ACME-9-02", "Low", "134.4", None), "above"),
        ("the lines' total", _swap(u, ("**273** | **206.6**", "**273** | **206.5**")), ("slices", "Total", "Low", "206.5", "206.6"), "206.6"),
        ("a line's grades", _swap(u, ("| High 45, Medium 75 |", "| High 44, Medium 75 |")), ("slices", "ACME-9-01", "Hours by grade", "High 44, Medium 75", None), "119"),
        ("the total's grades", _swap(u, ("**High 45, Medium 171, Low 57**", "**High 45, Medium 172, Low 56**")),
         ("slices", "Total", "Hours by grade", "High 45, Medium 172, Low 56", "High 45, Medium 171, Low 57"), "lines"),
        ("the total's tier", _swap(u, ("Low 57** | **1** |", "Low 57** | **2** |")), ("slices", "Total", "Tier", "2", "1"), "lowest"),
        ("the frontmatter's tier", _swap(u, ("1 · Indicative", "2 · Grounded")), ("tier", "frontmatter", "readiness_tier", "2", "1"), "lowest"),
        ("own packages", _swap(u, ("| Own packages | 30 | 19 | 13 | 62 |", "| Own packages | 30 | 19 | 13 | 63 |"), (total, total.replace("315", "316"))),
         ("programme", "Own packages", "Expected", "63", "62"), "62"),
        ("an own package's roles", _swap(u, ("| 2 | 12 | 4 | 18 |", "| 2 | 11 | 4 | 18 |"), ("**30** | **19** | **13**", "**30** | **18** | **13**"), ("| Own packages | 30 | 19 |", "| Own packages | 30 | 18 |"),
                                         (total, total.replace("154.8", "153.8"))), ("hours", "[WP#3]", "Expected", "18", "17"), "17"),
        ("an own package's Low", _swap(u, ("| 12 | 6.6 | 21.6 |", "| 12 | 6.5 | 21.6 |"), ("| 6.6 – 21.6 |", "| 6.5 – 21.6 |"), ("**62** | **34.1**", "**62** | **34.0**"), ("**34.1 –", "**34.0 –"),
                                       ("| 62 | 34.1 |", "| 62 | 34.0 |"), (total, total.replace("226.2", "226.1"))), ("grades", "[WP#2]", "Range (hours)", "6.5", "6.6"), "6.6"),
        ("a deduction's roles", _swap(u, ("| 1.8 | 10.0 | 2.2 |", "| 1.8 | 9.9 | 2.2 |"), ("**2.4** | **14.2**", "**2.4** | **14.1**"), (less, less.replace("14.2", "14.1")), (total, total.replace("154.8", "154.9"))),
         ("deductions", CHECK, "Expected", "14", "13.9"), "13.9"),
        ("a deduction from no slice", _swap(u, ("ACME-9-03/[WP#2]", "ACME-9-07/[WP#2]")), ("deductions", LIST, "From", "ACME-9-07/[WP#2]", None), "ACME-9-07"),
        ("hours off that no table holds", _swap(none, ("| Less shared work | 0 | 0 | 0 | 0 |", "| Less shared work | 0 | 0 | 0 | 20 |"), ("**335**", "**315**")),
         ("programme", "Less shared work", "Expected", "20", None), "no table has the header `| Deduction | From |"),
        ("a slice with no baseline", _swap(u, ("| ACME-9-03 | 9 | not known | not known |\n", ""), ("**34** |", "**25** |")), ("baselines", "ACME-9-03", "Slice", None, None), "slices table"),
        ("a slice with no line", _swap(u, ("| ACME-9-03 | 9 | not known | not known |\n", "| ACME-9-03 | 9 | not known | not known |\n| ACME-9-04 | 1 | 1 | ACME-9-04/[ED#1] 1 |\n"), ("**34** |", "**35** |")),
         ("slices", "ACME-9-04", "Slice", None, None), "baselines table"),
        ("the baselines' total", _swap(u, ("**34** |", "**33** |")), ("baselines", "Total", "Baseline", "33", "34"), "34"),
        ("another slice's driver", _swap(u, ("ACME-9-02/[ED#1] 14", "ACME-9-01/[ED#1] 14")), ("baselines", "ACME-9-02", "Largest driver", "ACME-9-01/[ED#1] 14", None), "another slice"),
        ("a driver above them all", _swap(u, ("ACME-9-02/[ED#1] 14", "ACME-9-02/[ED#1] 23")), ("baselines", "ACME-9-02", "Largest driver", "ACME-9-02/[ED#1] 23", None), "22"),
        ("no driver, and hours of them", _swap(u, ("ACME-9-02/[ED#1] 14", "none")), ("baselines", "ACME-9-02", "Largest driver", "none", None), "22"),
        ("drivers known by half", _swap(u, ("| 9 | not known | not known |", "| 9 | 4 | not known |")), ("baselines", "ACME-9-03", "Largest driver", "not known", None), "says 4"),
    ):
        got = _figures_u(tmp, text)
        assert got["readable"] is True and got["unread"] == [] and _disagree(got) == [want], (name, got["unread"], got["mismatches"])
        assert words in got["mismatches"][0]["what"], (name, got["mismatches"])


def case_figures_names_each_table_of_an_umbrella_it_cannot_read(tmp):
    u = UMBRELLA_ACME
    def part(name, after):
        return u[u.index("| %s |" % name):u.index("| %s |" % after)]
    for name, text, table, words in (
        ("no slices", u.replace(part("Slice", "Package"), ""), "slices", ["Hours by grade | Tier |"]),
        ("a key in small letters", _swap(u, ("| ACME-9-02 Payment", "| acme-9-02 Payment")), "slices", [_line_of(u, "| ACME-9-02 Payment"), "a slice's key"]),
        ("a folder for a key", _swap(u, ("| ACME-9-02 Payment", "| PRD-ACME-9-02-payment")), "slices", ["a slice's key"]),
        ("a slice twice", _swap(u, ("| ACME-9-02 Payment", "| ACME-9-01 Payment")), "slices", ["ACME-9-01 stands twice"]),
        ("grades in another form", _swap(u, ("| High 45, Medium 75 |", "| High 45; Medium 75 |")), "slices", ["Hours by grade", "High 45; Medium 75"]),
        ("a grade twice", _swap(u, ("| High 45, Medium 75 |", "| Medium 45, Medium 75 |")), "slices", ["Hours by grade", "Medium twice"]),
        ("a tier in words", _swap(u, ("Medium 96 | 2 |", "Medium 96 | 2 · Grounded |")), "slices", ["Tier", "2 · Grounded"]),
        ("own packages without grades", u.replace(u[u.index("| Package | Confidence |"):], ""), "grades", ["Confidence"]),
        ("no programme", u.replace(part("Programme", "Slice | Baseline"), ""), "programme", ["| Programme |"]),
        ("its rows in another order", _swap(u, ("| Own packages |", "| Less |"), ("| Less shared work |", "| Own packages |"), ("| Less |", "| Less shared work |")), "programme", ["`Slices`, `Own packages`, `Less shared work`"]),
        ("a row of its own", _swap(u, ("| Less shared work |", "| Reserve | 0 | 0 | 0 | 0 | 0.0 | 0.0 |\n| Less shared work |")), "programme", ["`Slices`, `Own packages`, `Less shared work`"]),
        ("a row missing", _swap(u, ("| Less shared work | 2.4 | 14.2 | 3.4 | 20 | 14.5 | 30.4 |\n", "")), "programme", ["`Less shared work`"]),
        ("hours less than nothing", _swap(u, ("| Less shared work | 2.4 |", "| Less shared work | −2.4 |")), "programme", ["−2.4", "no sign"]),
        ("other roles", _swap(u, ("| Programme | TL | BE | QA |", "| Programme | TL | BE | FE |")), "programme", ["TL, BE, FE", "slices table's TL, BE, QA"]),
        ("other roles of its own packages", _swap(u, ("| Package | TL | BE | QA |", "| Package | TL | BE | FE |")), "hours", ["slices table's TL, BE, QA"]),
        ("no baselines", u.replace(part("Slice | Baseline", "Package | Confidence"), ""), "baselines", ["| Slice | Baseline |"]),
        ("a driver without its slice", _swap(u, ("ACME-9-02/[ED#1] 14", "[ED#1] 14")), "baselines", ["Largest driver", "`[ED#1] 14`"]),
        ("a total of drivers", _swap(u, ("**34** | | |", "**34** | **53** | |")), "baselines", ["Drivers", "total row"]),
    ):
        why = {entry["table"]: entry["why"] for entry in _figures_u(tmp, text)["unread"]}
        assert _figures_u(tmp, text)["readable"] is False and list(why) == [table], (name, why)
        for word in words:
            assert word in why[table], (name, word, why)
    # what comes off may be missing, so a table of it that cannot be read is named, and the rest is told
    for name, text, words in (
        ("a From in another form", _swap(u, ("ACME-9-02/[WP#2]", "ACME-9-02, [WP#2]")), ["From", "ACME-9-02, [WP#2]"]),
        ("a deduction twice", _swap(u, ("| " + LIST, "| " + CHECK)), [CHECK + " stands twice"]),
        ("a deduction without words", _swap(u, ("| " + LIST, "|")), ["its first cell is empty"]),
        ("two tables of them", _swap(u, ("| Programme |", part("Deduction", "Programme") + "| Programme |")), ["2 tables"]),
        ("a header that comes near", _swap(u, ("| Deduction | From |", "| deduction | from |")), ["comes near it"]),
        ("a header of another word", _swap(u, ("| Deduction | From |", "| Discount | From |")), None),
    ):
        got = _figures_u(tmp, text)
        if words is None:  # no table of them, then: the programme says that 20 hours come off
            assert got["unread"] == [] and [m["row"] for m in got["mismatches"]] == ["Less shared work"] * 6, (name, got)
            assert all(m["computed"] is None for m in got["mismatches"]), ("the total would count the shared work twice", got["mismatches"])
            continue
        assert got["readable"] is True and [entry["table"] for entry in got["unread"]] == ["deductions"] and got["expected"] == "315", (name, got)
        assert all(word in got["unread"][0]["why"] for word in words) and got["mismatches"] == [], (name, got)
    # told as what it is not
    assert list(_unread_tables(_figures_u(tmp, SLICE_A))) == ["slices", "programme", "baselines"]
    assert _unread_tables(_figures(tmp, u)) == ["baseline", "weeks"] and _unread_tables(_figures(tmp, UMBRELLA_ZETA)) == ["baseline", "drivers", "weeks"]


def _unread_tables(got):
    assert got["readable"] is False, got
    return [entry["table"] for entry in got["unread"]]


def case_an_umbrella_records_and_lands_every_slices_ledger(tmp):
    specs, brd, head = _priced_brd(tmp)
    walk = (["PRD-1-03"], ["PRD-1-01", "PRD-1-02"])
    held = [name + "/coverage-ledger.md" for name in ("PRD-1-01", "PRD-1-02", "PRD-1-03")]
    block = record(specs, brd, "BRD-1", walk[0], ref=head, included=walk[1])
    entries = _entries(block, umbrella=True)
    assert block == record(specs, brd, "BRD-1", walk[0]), "the disk and the commit disagree"
    for name in held:
        assert entries[name] == _at(specs, head, "specifications/BRD-1/" + name), (name, sorted(entries))
    into = os.path.join(tmp, "landed")
    out = land(specs, brd, "BRD-1", walk[0], head, into, included=walk[1])
    assert all("specifications/BRD-1/" + name in out["landed"] and _read(os.path.join(into, name)) == LEDGER for name in held), out
    assert "coverage-ledger.md" not in _entries(record(specs, os.path.join(brd, "PRD-1-01"), None, [], ref=head)), "a slice's own set holds none"
    # the ledger of a slice left out counts as well: its row says what became of the requirement
    _put(os.path.join(brd, held[2]), LEDGER.replace("covered-here", "deferred-to: PRD-1-03"))
    out = land(specs, brd, "BRD-1", walk[0], head, into, included=walk[1])
    assert out["differs"] == ["specifications/BRD-1/" + held[2]], out
    head = _commit(specs)
    for ref in (None, head):
        got = check(specs, os.path.join(brd, "proposal.md"), "BRD-1", ref=ref)
        assert got["current"] is False and got["changed"] == [held[2]] and got["stale_slices"] == {}, (ref, got)
    os.remove(os.path.join(brd, held[1]))
    assert check(specs, os.path.join(brd, "proposal.md"), "BRD-1")["removed"] == [held[1]]
    # an umbrella of an earlier release holds no ledger of a slice
    specs, brd, head = _priced_brd(os.path.join(tmp, "earlier"), ledgers=False)
    for ref in (None, head):
        got = check(specs, os.path.join(brd, "proposal.md"), "BRD-1", ref=ref)
        assert got["current"] is False and got["added"] == held and got["changed"] == got["removed"] == [], (ref, got)


# slice B as an earlier revision priced it, its second package at 32 hours for 38
SLICE_B_BEFORE = SLICE_B[:4] + ("""
[WP#1] Discovery and design | Medium | 8 | 4 | 3 | 15 | 12.0 | 21.0
[WP#2] Payment run with the duplicate check | Medium | 5 | 21 | 6 | 32 | 25.6 | 44.8
[WP#3] Approval | Medium | 2 | 14 | 5 | 21 | 16.8 | 29.4
[WP#4] Withdrawn
[WP#5] Test, UAT and release | Medium | 4 | 7 | 11 | 22 | 17.6 | 30.8
Total | 19 | 46 | 25 | 90 | 72.0 | 126.0""",)


class _Acme:
    """The first worked example as a run of /brd-proposal has it before its review: the slices' proposals as landed, under .landed, a
    fourth slice left out, the umbrella's record, and the lines the script gave."""

    def __init__(self, tmp, excluded=("04",), twice=()):
        self.tmp, self.landed = tmp, os.path.join(tmp, "landed")
        specs, brd = os.path.join(tmp, "specs"), os.path.join(tmp, "specs", "BRD-ACME-9")
        self.prop, self.rec = os.path.join(brd, "proposal.md"), os.path.join(tmp, "rec.txt")
        self.texts = [SLICE_A, _slice_text(SLICE_B), _slice_text(SLICE_C)]
        self.names = {n: "PRD-ACME-9-%s-%s" % (n, word) for n, word in (("01", "intake"), ("02", "payment"), ("03", "report"), ("04", "reminders"))}
        for n, text in zip(self.names, self.texts + [None]):
            _put(os.path.join(brd, self.names[n], "brd-link.md"), "---\nkind: brd\nkey: \"ACME-9-%s\"  # as split\nparent: ACME-9\n---\n\nkey: of no matter\n" % ("02" if n in twice else n))
            if text:
                _put(os.path.join(brd, self.names[n], "proposal.md"), text)
        _git(specs, "init", "-q")
        out = [self.names[n] for n in excluded]
        head, within = _commit(specs), [name for name in self.names.values() if name not in out]
        land(specs, brd, "ACME-9", out, head, self.landed, included=within)
        _put(self.rec, record(specs, brd, "ACME-9", out, ref=head, included=within))
        self.lines = [_clean(_figures(tmp, text)) for text in self.texts]
        self.right = self.write([(CHECK, "02", "[WP#2]=14"), (LIST, "03", "[WP#2]=6")])

    def write(self, off, lines=None, names=ACME, own=OWN_ACME, texts=None):
        return _umbrella_text(names, lines or self.lines, own, [
            (words, "ACME-9-" + n, _figures(self.tmp, (texts or self.texts)[int(n) - 1], deduct=[option])["deductions"][0]) for words, n, option in off])

    def path(self, n, name="proposal.md"):
        return os.path.join(self.landed, self.names[n], name)

    def told(self, text):
        _put(self.prop, text)
        stamp(self.prop, self.rec)
        return figures(self.prop, umbrella=True, slices_in=self.landed)


def case_figures_holds_an_umbrella_to_the_proposals_of_its_slices(tmp):
    acme = _Acme(tmp)
    right, b = acme.right, _slice_text(SLICE_B)
    got = _clean(acme.told(right))
    assert _programme_of(got) == "79.6 154.8 80.6 315 226.2 487.7 34" and got == _figures_u(tmp, right), got
    _clean(acme.told(right.replace("\n", "\r\n")))
    # two calls, each by itself, and 27 hours come off a package of 21: 308 hours, which reads clean by its own tables
    text = acme.write([("The approval screens", "02", "[WP#3]=21"), ("The approval list", "02", "[WP#3]=6")])
    assert _clean(_figures_u(tmp, text))["expected"] == "308"
    got = acme.told(text)
    assert _disagree(got) == [("deductions", "ACME-9-02/[WP#3]", "Expected", "27", None)] and "holds 21 hours, and 27" in got["mismatches"][0]["what"], got["mismatches"]
    # an earlier revision's line: every figure is told as the slice's own proposal has it, and so are the sums it stands in
    before = [acme.lines[0], _clean(_figures(tmp, _slice_text(SLICE_B_BEFORE))), acme.lines[2]]
    text = acme.write([(CHECK, "02", "[WP#2]=14"), (LIST, "03", "[WP#2]=6")], lines=before)
    assert _clean(_figures_u(tmp, text))["expected"] == "309"
    line = [("BE", "46", "52"), ("Expected", "90", "96"), ("Low", "72.0", "76.8"), ("High", "126.0", "134.4")]
    total = [("BE", "144", "150"), ("Expected", "267", "273"), ("Low", "201.8", "206.6"), ("High", "398.1", "406.5")]
    assert _disagree(acme.told(text)) == [("slices", "ACME-9-02") + x for x in line + [("Hours by grade", "Medium 90", "Medium 96")]] + [("slices", "Total") + x for x in total] + [
        ("slices", "Total", "Hours by grade", "High 45, Medium 165, Low 57", "High 45, Medium 171, Low 57")] + [("programme", "Slices") + x for x in total], acme.told(text)["mismatches"]
    assert all("put right" in m["what"] for m in acme.told(text)["mismatches"] if m["row"] in ("Total", "Slices")), "the rows as they stand add to something else"
    # a right total is not told to follow a line that is wrong
    assert _disagree(acme.told(_swap(right, ("| 19 | 52 | 25 | 96 |", "| 19 | 51 | 25 | 96 |")))) == [("slices", "ACME-9-02", "BE", "51", "52")]
    for name, text, want, words in (
        ("the tier", _swap(right, ("High 45, Medium 75 | 3 |", "High 45, Medium 75 | 4 |")), [("slices", "ACME-9-01", "Tier", "4", "3")], "gives 3"),
        ("the grades", _swap(right, ("| High 45, Medium 75 |", "| High 46, Medium 74 |")), [("slices", "ACME-9-01", "Hours by grade", "High 46, Medium 74", "High 45, Medium 75")], "gives"),
        ("the drivers", _swap(right, ("| 11 | 22 |", "| 11 | 21 |")), [("baselines", "ACME-9-02", "Drivers", "21", "22")], "gives 22"),
        ("the largest driver's hours", _swap(right, ("[ED#1] 14 |", "[ED#1] 13 |")), [("baselines", "ACME-9-02", "Largest driver", "ACME-9-02/[ED#1] 13", "ACME-9-02/[ED#1] 14")], "gives"),
        ("its number", _swap(right, ("[ED#1] 14 |", "[ED#2] 14 |")), [("baselines", "ACME-9-02", "Largest driver", "ACME-9-02/[ED#2] 14", "ACME-9-02/[ED#1] 14")], "gives"),
        ("drivers of a slice that knows none", _swap(right, ("| 9 | not known | not known |", "| 9 | 4 | ACME-9-03/[ED#1] 4 |")),
         [("baselines", "ACME-9-03", "Drivers", "4", "not known"), ("baselines", "ACME-9-03", "Largest driver", "ACME-9-03/[ED#1] 4", "not known")], "gives not known"),
        ("the baseline, its total with it", _swap(right, ("| 11 | 22 |", "| 12 | 22 |"), ("**34** |", "**35** |")), [("baselines", "ACME-9-02", "Baseline", "12", "11"), ("baselines", "Total", "Baseline", "35", "34")], "gives 11"),
        ("a deduction's Low", _swap(right, ("| 14 | 11.2 | 19.6 |", "| 14 | 11.3 | 19.6 |")), [("deductions", CHECK, "Low", "11.3", "11.2")], "gives 11.2"),
        ("a deduction's roles", _swap(right, ("| 1.8 | 10 | 2.2 |", "| 1.9 | 9.9 | 2.2 |")), [("deductions", CHECK, "TL", "1.9", "1.8"), ("deductions", CHECK, "BE", "9.9", "10")], "gives"),
        ("a deduction's hours", _swap(right, ("| 14 | 11.2 | 19.6 |", "| 17 | 11.2 | 19.6 |")), [("deductions", CHECK, "Expected", "17", "14")], "its other figures"),
        ("a deduction's hours, above its package", _swap(right, ("| 14 | 11.2 | 19.6 |", "| 74 | 11.2 | 19.6 |")), [("deductions", CHECK, "Expected", "74", "14")], "its other figures"),
        ("a deduction's hours, none", _swap(right, ("| 14 | 11.2 | 19.6 |", "| 0 | 11.2 | 19.6 |")), [("deductions", CHECK, "Expected", "0", "14")], "its other figures"),
        ("one role of a deduction", _swap(right, ("| 1.8 | 10 | 2.2 |", "| 1.8 | 11 | 2.2 |")), [("deductions", CHECK, "BE", "11", "10")], "gives 10"),
        ("a deduction of no one ruling", _swap(right, ("| 1.8 | 10 | 2.2 | 14 | 11.2 | 19.6 |", "| 1.8 | 10 | 2.2 | 17 | 9.9 | 19.6 |")), [("deductions", CHECK, "Expected", "17", None)], "the ruling"),
        ("hours of one package off another", _swap(right, ("ACME-9-02/[WP#2]", "ACME-9-02/[WP#5]")), [("deductions", CHECK, "From", "ACME-9-02/[WP#5]", None)], "14 hours of [WP#2]"),
        ("hours off a package that is gone", _swap(right, ("ACME-9-02/[WP#2]", "ACME-9-02/[WP#4]")), [("deductions", CHECK, "From", "ACME-9-02/[WP#4]", None)], "withdrawn"),
        ("hours off no package", _swap(right, ("ACME-9-02/[WP#2]", "ACME-9-02/[WP#9]")), [("deductions", CHECK, "From", "ACME-9-02/[WP#9]", None)], "no package"),
        ("a slice with no baseline", _swap(right, ("| ACME-9-03 | 9 | not known | not known |\n", ""), ("**34** |", "**25** |")), [("baselines", "ACME-9-03", "Slice", None, None)], "this table does not hold it"),
        ("a slice of another programme, in one table", _swap(right, ("| ACME-9-03 | 9 |", "| ZETA-4-01 | 0 | 0 | none |\n| ACME-9-03 | 9 |")), [("baselines", "ZETA-4-01", "Slice", "ZETA-4-01", None)], "includes no such slice"),
        ("a slice left out, and nothing said", acme.write([(CHECK, "02", "[WP#2]=14")], lines=acme.lines[:2], names=ACME[:2], own=OWN_OF_TWO),
         [("slices", "ACME-9-03", "Slice", None, None), ("baselines", "ACME-9-03", "Slice", None, None)], "the record includes it"),
    ):
        got = acme.told(text)
        assert got["readable"] is True and got["unread"] == [] and _disagree(got) == want, (name, got["unread"], got["mismatches"])
        assert words in got["mismatches"][0]["what"], (name, got["mismatches"])
    # what stands in words alone no table tells: one ruling taken off twice, and a ruling forgotten
    for off, hours in ((((CHECK, "02", "[WP#2]=14"), ("The same check, once more", "02", "[WP#2]=14")), "307"), ((), "335")):
        assert _clean(acme.told(acme.write(off)))["expected"] == hours


def case_figures_holds_an_umbrella_to_the_slices_its_record_includes(tmp):
    acme = _Acme(tmp, excluded=("03", "04"))
    two = acme.write([(CHECK, "02", "[WP#2]=14")], lines=acme.lines[:2], names=ACME[:2], own=OWN_OF_TWO)
    assert _clean(acme.told(two))["expected"] == "247", "a slice the record leaves out has no line, priced or not"
    got = acme.told(acme.right)
    assert _disagree(got) == [("slices", "ACME-9-03", "Slice", "ACME-9-03", None), ("baselines", "ACME-9-03", "Slice", "ACME-9-03", None)], got["mismatches"]
    assert "includes no such slice" in got["mismatches"][0]["what"], got["mismatches"]
    # two folders of one key: which of the two a line stands for nothing says
    acme = _Acme(os.path.join(tmp, "twice"), excluded=("04",), twice=("03",))
    got = acme.told(two)
    assert _disagree(got) == [("slices", "ACME-9-02", "Slice", "ACME-9-02", None)] and "two folders" in got["mismatches"][0]["what"], got["mismatches"]
    acme = _Acme(os.path.join(tmp, "once"), excluded=("03", "04"), twice=("03",))
    _clean(acme.told(two))
    # the umbrella says by its record which slices it includes; without one that can be read nothing is held to anything
    bare = os.path.join(tmp, "bare.md")
    for text in (acme.right, acme.right + "\n" + OPEN + "\nprd.md\n" + CLOSE + "\n"):
        _put(bare, text)
        _refused(lambda: figures(bare, umbrella=True, slices_in=acme.landed), "--slices", "record")


def case_figures_names_a_slice_whose_proposal_it_cannot_hold_a_line_to(tmp):
    acme = _Acme(tmp)
    prop, link, good = acme.path("02"), acme.path("02", "brd-link.md"), _slice_text(SLICE_B)
    folder, away = os.path.dirname(prop), os.path.join(tmp, "away")
    wrong = _swap(acme.right, ("| 11 | 22 |", "| 11 | 21 |"))

    def named(*words):
        for text in (acme.right, wrong):  # a line that cannot be held to its slice is held to nothing, and the others are
            got = acme.told(text)
            assert got["readable"] is True and _disagree(got) == [("slices", "ACME-9-02", "Slice", "ACME-9-02", None)], got["mismatches"]
            for word in words:
                assert word in got["mismatches"][0]["what"], (word, got["mismatches"])
        assert ("slices", "ACME-9-01", "Tier", "4", "3") in _disagree(acme.told(_swap(acme.right, ("High 45, Medium 75 | 3 |", "High 45, Medium 75 | 4 |"))))

    def recorded(raw):  # the record names what stands there, so that it is no other revision
        with open(prop, "wb") as fh:
            fh.write(raw)
        keep = _read(acme.rec)
        _put(acme.rec, re.sub(r"(?m)^(%s/proposal\.md) .*$" % acme.names["02"], r"\1 " + _blob(raw), keep))
        return keep

    os.remove(prop)
    named("holds no proposal.md")
    _put(prop, _slice_text(SLICE_B_BEFORE))
    named("another revision")
    for raw, words in ((good.replace("| **Total** | | | | **22** |", "| | **All drivers** | | | **22** |").encode(), ["drivers"]), (good.replace("**96**", "**97**").encode(), ["a figure in it disagrees"]),
                       (good.encode() + b"\xff\n", ["UTF-8"]), (b"", ["tier", "hours"])):
        keep = recorded(raw)
        named(*words)
        _put(acme.rec, keep)
    # a link is read through, since a specs tree that is no git repository is priced so: what it leads to is the revision recorded, or is not
    os.remove(prop)
    _put(os.path.join(away, "there.md"), good)
    os.symlink(os.path.join(away, "there.md"), prop)
    assert _disagree(acme.told(wrong)) == [("baselines", "ACME-9-02", "Drivers", "21", "22")] and _clean(acme.told(acme.right))
    _put(os.path.join(away, "there.md"), _slice_text(SLICE_B_BEFORE))
    named("another revision")
    os.remove(os.path.join(away, "there.md"))
    named("holds no proposal.md")
    os.remove(prop)
    _put(prop, good.replace("\n", "\r\n"))
    _clean(acme.told(acme.right))  # one content, checked out with the line ends of Windows
    _put(prop, good)
    shutil.move(folder, os.path.join(away, "folder"))
    os.symlink(os.path.join(away, "folder"), folder)
    _clean(acme.told(acme.right))
    # a folder that does not say its key
    for text in ("---\nkind: brd\n---\nkey: ACME-9-02\n", None):
        os.remove(link)
        if text:
            _put(link, text)
        got = acme.told(acme.right)
        assert _disagree(got) == [("slices", acme.names["02"], "Slice", None, None)] and "brd-link.md" in got["mismatches"][0]["what"], got["mismatches"]


def case_figures_names_the_hours_of_a_role_an_umbrella_has_no_column_for(tmp):
    acme = _Acme(tmp)
    text = _swap(_slice_text(SLICE_B), ("| Package | TL | BE | QA |", "| Package | TL | FE | QA |"), ("| Week | Packages | TL | BE | QA |", "| Week | Packages | TL | FE | QA |"))
    _put(acme.path("02"), text)
    _put(acme.rec, re.sub(r"(?m)^(%s/proposal\.md) .*$" % acme.names["02"], r"\1 " + _blob(text.encode()), _read(acme.rec)))
    got = _disagree(acme.told(acme.right))
    assert got[:2] == [("slices", "ACME-9-02", "BE", "52", "0"), ("slices", "ACME-9-02", "FE", None, "52")], got
    assert ("deductions", CHECK, "FE", None, "10") in got and not [entry for entry in got if entry[2] == "Expected"], ("its roles are named, and not its sum", got)


def case_a_slice_priced_again_and_not_merged_is_read_in_its_own_copy(tmp):
    specs, brd, _ = _priced_brd(tmp)
    folder = os.path.join(brd, "PRD-1-01")
    prop, rec = os.path.join(folder, "proposal.md"), os.path.join(tmp, "rec.txt")
    good = _read(prop)
    _put(prop, _swap(good, ("| **Total** | | | | **31** |", "| | **All drivers** | | | **31** |")))
    _put(os.path.join(folder, "decisions.md"), "# Decided since\n")
    head = _commit(specs)
    _put(rec, record(specs, folder, None, [], ref=head))
    _put(prop, good)
    stamp(prop, rec)
    got = check(specs, prop, None, ref=head)
    assert got["current"] is False and got["working_copy"] == "current", got
    assert _unread_tables(figures(prop, specs=specs, ref=head)) == ["drivers"] and _clean(figures(prop))["drivers"] == "31"


def case_no_umbrella_is_recorded_over_no_slice(tmp):
    specs, brd = _brd(tmp)
    head, every = _commit(specs), ["PRD-1-01", "PRD-1-02", "PRD-1-03"]
    into = os.path.join(tmp, "x")
    for ref in (None, head):
        _refused(lambda: record(specs, brd, "BRD-1", every, ref=ref, included=[]), "no slice is included")
    _refused(lambda: land(specs, brd, "BRD-1", every, head, into, included=[]), "no slice is included")
    me = [sys.executable, os.path.abspath(__file__)]
    for args in (["record", "--ref", head], ["land", "--ref", head, "--into", into]):
        r = subprocess.run(me + args + ["--specs", specs, "--folder", brd, "--brd-key", "BRD-1", "--included", "", "--excluded", ",".join(every)], capture_output=True, text=True)
        assert r.returncode == 2 and r.stderr.startswith("proposal-record: no slice is included") and not r.stdout, r
    assert not os.path.exists(into)
    assert settle(specs, brd, "BRD-7", head) == {"commit": head, "slices": []}, "a BRD with no slice yet"


# -- coverage: the ledgers, the slices' PRDs and their proposals, as a run of /brd-proposal lands them --

def _ledger_text(key, rows):
    return "---\nkind: coverage-ledger\nkey: %s\n---\n\n# Coverage ledger: %s\n\n| id | text | disposition | defects | evidence |\n|---|---|---|---|---|\n%s" % (
        key, key, "".join("| [BR#%d] | %s | %s | | |\n" % row for row in rows))


def _prd_text(title, stories, asked=(), criteria=()):
    """stories: (number, title, what its Traces to: line names, None for no such line, its mark, if any); criteria: (the story's number, its lines)."""
    out = "---\nkind: prd\ntitle: %s\n---\n\n# A PRD\n\n## User Stories\n" % title
    for us, name, trace, *mark in stories:
        out += "\n### [US#%d]: %s\n\n%s%sAs a user, I want it.\n" % (us, name, "" if trace is None else "Traces to: %s\n\n" % trace, "".join("%s\n\n" % m for m in mark))
    out += "\n## Acceptance Criteria\n" + "".join("\n**For [US#%d] — what it is held to**\n\n%s" % (us, "".join("- %s\n" % line for line in lines)) for us, lines in criteria)
    return out + "\n## Assumptions & open questions\n\n" + "".join("- %s\n" % (line if line[:3] == "[x]" else "[ ] " + line) for line in asked) + "\n## References\n\n- [ ] Not a question of it: [BR#1]\n"


def _priced_text(short, s20=(), s21=(), headings=("## 20. Exclusions from scope", "## 21. Traceability")):
    """A slice's proposal, given in short, with its sections 20 and 21 as proposal-format section 4.1 has them."""
    return "%s\n%s\n\n%s\n%s\n\n- `[US#n]` a story of what a user does\n- `[WP#n]` a work package\n\n| Requirement | Packages |\n|---|---|\n%s" % (
        short if isinstance(short, str) else _slice_text(short), headings[0], "".join("- %s\n" % line for line in s20), headings[1], "".join("| %s | %s |\n" % pair for pair in s21))


class _Programme:
    """A BRD in scratch: the container's rows, and its slices by folder name, each {"rows", "prd", "proposal"}. In a repository each slice is priced at one
    commit, edit() moves a file after that, and told() lands and counts; in none, the folder itself stands for the landed copies."""

    def __init__(self, tmp, key, rows, held, git=True, root="specs"):
        self.tmp, self.key, self.names, self.git = tmp, key, list(held), git
        self.specs = os.path.join(tmp, root)
        self.brd = os.path.join(self.specs, "specifications", "BRD-" + key)
        if rows is not None:
            _put(os.path.join(self.brd, "coverage-ledger.md"), _ledger_text(key, rows))
        for name, one in held.items():
            own = re.match("PRD-(%s)" % KEY, name).group(1)
            self.put(name, "brd-link.md", "---\nkind: brd\nkey: %s\nparent: %s\n---\n" % (one.get("key", own), key))
            if "rows" in one:
                self.put(name, "coverage-ledger.md", _ledger_text(own, one["rows"]))
            if "prd" in one:
                self.put(name, "prd.md", one["prd"])
            if "proposal" in one:
                self.put(name, "proposal.md", one["proposal"])
        if git:
            _git(self.specs, "init", "-q")
        self.price(*[name for name, one in held.items() if "proposal" in one])

    def head(self):
        if self.git:
            _git(self.specs, "add", "-A")
            _git(self.specs, "commit", "-q", "--allow-empty", "-m", "c")
            return _git(self.specs, "rev-parse", "HEAD").strip()

    def price(self, *names):
        head, rec = self.head(), os.path.join(self.tmp, "rec.txt")
        for name in names:
            _put(rec, record(self.specs, os.path.join(self.brd, name), None, [], ref=head))
            stamp(os.path.join(self.brd, name, "proposal.md"), rec)

    def put(self, name, rel, text):
        _put(os.path.join(self.brd, name, rel), text)

    def edit(self, name, rel, *pairs):
        self.put(name, rel, _swap(_read(os.path.join(self.brd, name, rel)), *pairs))

    def told(self, *excluded):
        into = self.brd
        if self.git:
            into = tempfile.mkdtemp(prefix="landed ", dir=self.tmp)
            land(self.specs, self.brd, self.key, list(excluded), self.head(), into, included=[name for name in self.names if name not in excluded])
        return _adds_up(coverage(self.specs, into, self.key, excluded))


def _adds_up(got):
    if got["n"] is not None:
        assert list(got["counts"]) == list(COUNTS) and sum(got["counts"].values()) == got["n"], got["counts"]
        assert got["n"] + got["replaced"] + len(got["undecided"]) == len(got["rows"]), got
        assert [row["id"] for row in got["rows"] if row["count"] is None] == got["undecided"] == [row["id"] for row in got["rows"] if row["why"]], got
    return got


def _told(got):
    return "%s and %s: %s" % (got["n"], got["replaced"], " ".join(map(str, got["counts"].values())))


def _of(got, n):
    return next(row for row in got["rows"] if row["id"] == "[BR#%d]" % n)


def _why(got, n):
    row = _of(got, n)
    return row["count"], row["reason"]


def _notes(got):
    return {one["key"]: [(note.get("id") or note["story"], note.get("now"), note.get("stories") or note.get("replaced_by")) for note in one["notes"]] for one in got["slices"] if one["notes"]}


def _one(tmp, stories, asked=(), criteria=(), s20=(), s21=(), short=None, prd=None, proposal=None, rows=((1, "List the berths", "covered-here"),)):
    """(the row of [BR#1], all that is told) of a BRD of one slice that stands in no repository, its hours those of the second example's first slice:
    [WP#3] of it is withdrawn, and [WP#6] holds 0 hours."""
    held = {"rows": rows, "prd": prd or _prd_text("Berths", stories, asked, criteria), "proposal": proposal or _priced_text(short or SLICE_S1, s20, s21)}
    got = _Programme(tempfile.mkdtemp(dir=tmp), "PORT-1", [(n, text, "covered-by: PORT-1-01") for n, text, _ in rows], {"PRD-PORT-1-01-berths": held}, git=False).told()
    return _of(got, 1), got


def _harb(tmp, root="specs"):
    """The programme the review of the umbrella's texts works out by hand: twelve requirements, three slices priced and a fourth left out; and what happened since."""
    words = {1: "Book a berth", 2: "Take a deposit", 3: "Plan a crane", 4: "Stop at wind", 5: "Report the dues", 6: "A captain signs in", 7: "A captain pays", 8: "Reserve a berth",
             9: "Show tide tables", 10: "Export the dues", 11: "Keep crane plans", 12: "Cancel a berth"}
    where = {1: "01", 2: "01", 3: "02", 4: "02", 5: "03", 6: "04", 7: "04", 10: "03", 11: "02", 12: "01"}

    def rows(**cells):
        return [(int(n[1:]), words[int(n[1:])], cell) for n, cell in cells.items()]

    port = _Programme(tmp, "HARB-7", [(n, words[n], "covered-by: HARB-7-" + where[n] if n in where else {8: "superseded-by: [BR#1]", 9: "deferred-to: HARB-7"}[n]) for n in words], {
        "PRD-HARB-7-01-berth": {"rows": rows(r1="covered-here", r2="covered-here"), "prd": _prd_text("Berth booking", [(1, "Book", "[BR#1]"), (2, "Deposit", "[BR#2]; [CD#1]")]),
                                "proposal": _priced_text(SLICE_B, ["[US#2] Deposit: the payment provider is not chosen"], [("[US#1] Book", "[WP#2], [WP#3]"), ("[US#2] Deposit", "section 20")])},
        "PRD-HARB-7-02-crane": {"rows": rows(r3="covered-here", r4="covered-here", r11="covered-here"),
                                "prd": _prd_text("Crane planning", [(1, "Plan", "[BR#3]"), (2, "Wind", "[BR#4]"), (3, "Keep", "[BR#11]")], ["How long crane plans are kept — [BR#11]"]),
                                "proposal": _priced_text(SLICE_B, ["The night shift of the crane plan ([US#1])"], [("[US#1] Plan", "[WP#2]"), ("[US#2] Wind", "[WP#3]"), ("[US#3] Keep", "[WP#2]")])},
        "PRD-HARB-7-03-dues": {"rows": rows(r5="covered-here", r10="covered-here"), "prd": _prd_text("Harbour dues report", [(1, "Report", "[BR#5]"), (2, "Export", "[BR#10]")]),
                               "proposal": _priced_text(SLICE_B, s21=[("[US#1] Report", "[WP#2]"), ("[US#2] Export", "[WP#2]")])},
        "PRD-HARB-7-04-captain-desk": {"rows": rows(r6="covered-here", r7="unallocated"), "prd": _prd_text("Captain's desk", [(1, "Sign in", "[BR#6]")])}}, root=root)
    # since the pricing: the customer drops [BR#4]; /update-prd puts [US#3] in the place of slice 3's first story and withdraws its second
    port.edit("PRD-HARB-7-02-crane", "coverage-ledger.md", ("| Stop at wind | covered-here |", "| Stop at wind | rejected: [DEF#2] |"))
    port.put("PRD-HARB-7-03-dues", "prd.md", _prd_text("Harbour dues report", [
        (1, "Report", "[BR#5]", "**Superseded by:** [US#3] — by quarter"), (2, "Export", "[BR#10]", "**Withdrawn:** cut"), (3, "Report by quarter", "[BR#5]")]))
    return port


def case_coverage_counts_a_programme_worked_out_by_hand(tmp):
    got = _harb(tmp).told("PRD-HARB-7-04-captain-desk")
    assert _told(got) == "11 and 1: 3 2 1 1 1 2 1" and got["ledger"] == "read" and got["why"] is None and got["undecided"] == [], got
    assert {row["id"]: (row["count"], row["reason"]) for row in got["rows"] if row["count"] != "priced"} == {
        "[BR#2]": ("not priced", "the payment provider is not chosen"),
        "[BR#4]": ("withdrawn or rejected", "withdrawn or rejected over a defect we raised on it, [DEF#2]"),
        "[BR#5]": ("not priced", "its wording has changed since its slice was priced"),
        "[BR#6]": ("in a slice left out", "Captain's desk is left out"),
        "[BR#7]": ("not yet placed", "it is not decided yet which part builds it"),
        "[BR#8]": ("replaced", None),
        "[BR#9]": ("deferred", "put off; nothing in this programme builds it"),
        "[BR#10]": ("not yet placed", "its slice's PRD does not hold it"),
        "[BR#12]": ("not readable", "our own records on it do not agree yet")}, got["rows"]
    assert _of(got, 11)["questions"] == ["How long crane plans are kept"] and _of(got, 11)["stories"] == {"[US#3]": ["[WP#2]"]}, _of(got, 11)
    assert _of(got, 3)["parts"] == [{"story": "[US#1]", "title": "Plan", "text": "The night shift of the crane plan ([US#1])", "whole": False}] and _of(got, 1)["stories"] == {"[US#1]": ["[WP#2]", "[WP#3]"]}, got["rows"]
    assert (_of(got, 9)["slice"], _of(got, 9)["disposition"], _of(got, 10)["slice"], _of(got, 10)["disposition"]) == (None, "deferred-to: HARB-7", "HARB-7-03", "covered-here"), got["rows"]
    assert _notes(got) == {"HARB-7-02": [("[BR#4]", "rejected: [DEF#2]", ["[US#2]"])],
                           "HARB-7-03": [("[BR#5]", "covered-here", ["[US#1]"]), ("[BR#10]", "covered-here", ["[US#2]"])]}, got["slices"]
    assert got["slices"][1]["notes"][0]["text"] == "Stop at wind", got["slices"]
    assert [(one["key"], one["folder"], one["title"], one["included"], one["priced"], one["untold"]) for one in got["slices"]] == [
        ("HARB-7-01", "PRD-HARB-7-01-berth", "Berth booking", True, 1, None), ("HARB-7-02", "PRD-HARB-7-02-crane", "Crane planning", True, 2, None),
        ("HARB-7-03", "PRD-HARB-7-03-dues", "Harbour dues report", True, 0, None), ("HARB-7-04", "PRD-HARB-7-04-captain-desk", "Captain's desk", False, 0, None)], got["slices"]


def _acme_covered(tmp):
    t = dict(enumerate(("Refuse a second copy", "Show why a copy was refused", "Accept paper invoices", "Send a mail on receipt", "Pay in one run", "Pay in dollars", "Pay monthly", "Two people approve", "List suppliers",
                        "Export suppliers", "Print suppliers", "Keep archives", "Fax invoices", "Sign invoices", "Show a refusal"), 1))
    held = dict.fromkeys(range(1, 5), "01") | dict.fromkeys(range(5, 9), "02") | dict.fromkeys(range(9, 12), "03")
    own = {12: "deferred-to: ACME-9", 13: "rejected: [DEF#4]", 14: "unallocated", 15: "superseded-by: [BR#2]"}
    return _Programme(tmp, "ACME-9", [(n, t[n], own.get(n) or "covered-by: ACME-9-" + held[n]) for n in t], {
        "PRD-ACME-9-01-intake": {"rows": [(1, t[1], "covered-here"), (2, t[2], "covered-here"), (3, t[3], "rejected: ACME-9-01/[CD#2]"), (4, t[4], "covered-here")],
                                 "prd": _prd_text("Invoice intake", [(1, "Refuse", "[BR#1]"), (2, "Reason", "[BR#2]")], ["Mail on receipt — [BR#4], not in this PRD: the mail service is replaced next year"]),
                                 "proposal": _priced_text(SLICE_A, s21=[("[US#1] Refuse", "[WP#2]"), ("[US#2] Reason", "[WP#3]")])},
        "PRD-ACME-9-02-payment": {"rows": [(5, t[5], "covered-here"), (6, t[6], "deferred-to: ACME-9-02"), (7, t[7], "superseded-by: [BR#5]"), (8, t[8], "covered-here")],
                                  "prd": _prd_text("Payment run", [(1, "The run", "[BR#5]"), (2, "Approval", "[BR#8]"), (3, "Approval by phone", "[BR#8]")]),
                                  "proposal": _priced_text(SLICE_B, s21=[("[US#1] The run", "[WP#2]"), ("[US#2] Approval", "[WP#3]"), ("[US#3] Approval by phone", "[WP#3]")])},
        "PRD-ACME-9-03-report": {"rows": [(9, t[9], "covered-here"), (10, t[10], "unallocated")], "prd": _prd_text("Supplier report", [(1, "The list", None)]),
                                 "proposal": _priced_text(SLICE_C, s21=[("[US#1] The list", "[WP#2]")])}})


def _zeta_covered(tmp):
    t = dict(enumerate(("Export a list", "Export twice a day", "Export to paper", "Export pictures", "Export an archive", "Convert old lists", "Search by name", "Search by sound", "Remind by mail", "Export lists",
                        "Remind by phone", "See archives"), 1))
    held = {1: "01", 2: "01", 3: "01", 4: "01", 5: "02", 6: "01", 7: "04", 8: "04", 9: "05", 12: "03"}
    return _Programme(tmp, "ZETA-4", [(n, t[n], {10: "superseded-by: [BR#1]", 11: "unallocated"}.get(n) or "covered-by: ZETA-4-" + held[n]) for n in t], {
        "PRD-ZETA-4-01-export": {"rows": [(1, t[1], "covered-here"), (2, t[2], "deferred-to: ZETA-4-01"), (3, t[3], "rejected: ZETA-4-01/[CD#4]"), (4, t[4], "covered-here"), (6, t[6], "covered-here")],
                                 "prd": _prd_text("List export", [(1, "Export", "[BR#1]"), (2, "Old lists", "[BR#6]")], ["Pictures — [BR#4], not in this PRD: no list holds one"]),
                                 "proposal": _priced_text(SLICE_S1, s21=[("[US#1] Export", "[WP#2]"), ("[US#2] Old lists", "[WP#4]")])},
        "PRD-ZETA-4-02-archive": {"rows": [(5, t[5], "covered-here")], "prd": _prd_text("Archive export", [(1, "Archive", "[BR#5]")]), "proposal": _priced_text(SLICE_S2, s21=[("[US#1] Archive", "[WP#2]")])},
        "PRD-ZETA-4-03-portal": {"rows": [(5, t[5], "covered-here"), (12, t[12], "superseded-by: [BR#5]")], "prd": _prd_text("Customer portal", [(1, "Portal", "none")]), "proposal": _priced_text(SLICE_S3, s21=[("[US#1] Portal", "[WP#2]")])},
        "PRD-ZETA-4-04-search": {"rows": [(7, t[7], "covered-here"), (8, t[8], "rejected: [DEF#2]")], "prd": _prd_text("Search", [(1, "Search", "[BR#7]")])},
        "PRD-ZETA-4-05-reminders": {"rows": [(9, t[9], "unallocated")]}})


def case_coverage_of_the_two_worked_examples(tmp):
    acme = _acme_covered(os.path.join(tmp, "acme"))
    got = acme.told()
    assert _told(got) == "13 and 2: 5 0 2 2 0 3 1" and _notes(got) == {} and not any(one["untold"] for one in got["slices"]), got
    assert [one["traced"] for one in got["slices"]] == [True, True, False] and _of(got, 9)["count"] == "priced" and _of(got, 9)["stories"] == {}, got["slices"]
    assert _why(got, 3) == ("withdrawn or rejected", "you withdrew it, by your decision [CD#2] on Invoice intake") and _why(got, 4) == ("not yet placed", "the mail service is replaced next year"), got["rows"]
    got = acme.told("PRD-ACME-9-03-report")
    assert _told(got) == "13 and 2: 4 0 2 2 1 3 1" and _why(got, 10)[0] == "not yet placed", ("the slice's word comes first", got["rows"])
    zeta, out = _zeta_covered(os.path.join(tmp, "zeta")), ("PRD-ZETA-4-04-search", "PRD-ZETA-4-05-reminders")
    got = zeta.told(*out)
    assert _told(got) == "10 and 2: 3 0 2 1 1 3 0" and _notes(got) == {} and [one["priced"] for one in got["slices"]] == [2, 1, 0, 0, 0], got
    # what the customer drops, or a sibling takes, after the slice was priced: whichever way the ledger says it, the hours are still in the line
    for cell in ("rejected: [DEF#7]", "rejected: ZETA-4-01/[CD#5]", "deferred-to: ZETA-4-01", "superseded-by: [BR#1]", "covered-by: ZETA-4-02"):
        zeta.put("PRD-ZETA-4-01-export", "coverage-ledger.md", _ledger_text("ZETA-4-01", [(1, "Export a list", "covered-here"), (3, "Export to paper", "rejected: ZETA-4-01/[CD#4]"), (6, "Convert old lists", cell)]))
        got = zeta.told(*out)
        assert _notes(got) == {"ZETA-4-01": [("[BR#6]", cell, ["[US#2]"])]}, (cell, got["slices"])
    # and one the container gives to another slice, which its first one priced
    zeta = _zeta_covered(os.path.join(tmp, "two"))
    zeta.put("PRD-ZETA-4-03-portal", "prd.md", _prd_text("Customer portal", [(1, "Portal", "[BR#5]")]))
    zeta.price("PRD-ZETA-4-03-portal")
    got = zeta.told(*out)
    assert _told(got) == "10 and 2: 3 0 2 1 1 3 0" and _notes(got) == {"ZETA-4-03": [("[BR#5]", "covered-by: ZETA-4-02", ["[US#1]"])]}, got["slices"]
    # it was left unpriced, and then dropped: none of its hours are in the line
    zeta.put("PRD-ZETA-4-02-archive", "proposal.md", _priced_text(SLICE_S2, ["[US#1] Archive: its size is not known"], [("[US#1] Archive", "section 20")]))
    zeta.price("PRD-ZETA-4-02-archive")
    assert _why(zeta.told(*out), 5) == ("not priced", "its size is not known")
    zeta.edit("PRD-ZETA-4-02-archive", "coverage-ledger.md", ("covered-here", "rejected: [DEF#9]"))
    got = zeta.told(*out)
    assert _why(got, 5)[0] == "withdrawn or rejected" and "ZETA-4-02" not in _notes(got), got["slices"]


def case_coverage_of_a_proposal_of_october(tmp):
    # nineteen rows as the first real programme has them: labels without "For", what is no id after a semicolon, a story withdrawn, a table that opens
    # with the customer's own numbers, and sections 20 and 21 written before section 4.1 fixed their form
    rows = [(n, "Requirement %d" % n, "covered-here" if n not in (3, 10, 11) else "rejected: [DEF#%d]" % n) for n in range(1, 20)]
    prd = _prd_text("Checked reviews", [(1, "Review", "[BR#1], [BR#4]; [CD#1], [VD#2]."), (2, "Change", "[BR#2], [BR#9]; [CD#4]."), (3, "On the page", "[BR#5], [BR#6], [BR#7]; [VD#3]."), (4, "On the list", "[BR#7], [BR#8]; [CD#10]."),
                                        (5, "Remove", "[CD#6], [VD#1]; the addition in section 4 of the review."), (6, "Clean up", "[BR#1], [BR#2]; [CD#2].", "**Withdrawn:** already done ([CD#19])."), (7, "Comments", "[CD#17]; the same.")],
                    criteria=[(1, ["[AC#1] A buyer alone.", "[AC#3] Whole stars."]), (2, ["[AC#6] Two fields stand. **Withdrawn:** restates [AC#7]", "[AC#8] A change is checked."]), (4, ["[AC#17] An average."]), (6, ["[AC#25] Once. **Withdrawn:** with [US#6]"])]).replace("**For [US#", "**[US#")
    s21 = [("3.1 — only a buyer | [US#1]: [AC#1]; [US#2]: [AC#8]", "[WP#2], [WP#5]"), ("3.2 — one each (\"final\" withdrawn, [CD#5]) | [US#2]: [AC#7]", "[WP#2]"), ("3.5 — none yet | [US#3]: [AC#15]; [US#4]: [AC#18]", "[WP#2], [WP#4]"),
           ("3.8 — a probe | withdrawn ([CD#11])", "not estimated"), ("The rules hold however one arrives | —", "[WP#2]"), ("Success measures | [SM#1], [SM#2]", "[WP#5]")]
    got = _Programme(tmp, "BOOK-2", [(n, words, "covered-by: BOOK-2-0%d" % (1 if n < 12 else 2)) for n, words, _ in rows], {
        "PRD-BOOK-2-01-checked": {"rows": rows[:11], "prd": prd, "proposal": _priced_text(SLICE_S1, ["A probe that buys: requirement 3.8, withdrawn ([CD#11]).", "Paging of the summary (R7)."], s21)},
        "PRD-BOOK-2-02-finding": {"rows": rows[11:]}}).told("PRD-BOOK-2-02-finding")
    assert _told(got) == "19 and 0: 8 0 3 0 8 0 0" and _notes(got) == {} and not any(row["parts"] or row["questions"] for row in got["rows"]), got
    assert _why(got, 12) == ("in a slice left out", "finding is left out"), got["rows"][11]


# the ten places where a program would have to guess, each with the words that settle it

def case_a_mark_at_the_end_of_a_criterion_is_the_criterions(tmp):
    for stories, criteria, count in (
            ([(1, "List", "[BR#1]")], [(1, ["[AC#1] All of them. **Withdrawn:** with [AC#2]", "[AC#2] The free ones. **Superseded by:** [AC#3]"])], "priced"),
            ([(1, "List", "[BR#1]", "The list was **Withdrawn:** once, and is back.")], (), "priced"),
            ([(1, "List", "[BR#1]", "- [AC#1] All of them. **Withdrawn:** no")], (), "priced"),
            ([(1, "List", "[BR#1]", "- **Withdrawn:** opens no line here")], (), "priced"),
            ([(1, "List", "[BR#1]", "**Withdrawn:** cut")], (), "not yet placed"),
            ([(1, "List", "[BR#1]", "**Superseded by:** [US#2] — more"), (2, "List", "none")], (), "not yet placed")):
        row, _ = _one(tmp, stories, criteria=criteria, s21=[("[US#1] List", "[WP#2]")])
        assert row["count"] == count, (stories, criteria, row)


def case_an_open_question_names_the_ids_at_its_end(tmp):
    carried = [(1, "List", "[BR#1]")]
    s21 = [("[US#1] List", "[WP#2]")]
    for line, questions, parts in (
            ("Is approval left to the manager? — [BR#1]", ["Is approval left to the manager?"], []),
            ("What is not in this PRD, and should be? — [AS#2], [BR#1]", ["What is not in this PRD, and should be?"], []),
            ("How it is stored — [BR#1], left to the architecture record", [], []),
            ("Its paging — [BR#1], [CD#3], not in this PRD: ten berths are enough", [], ["ten berths are enough"]),
            ("Does the limit of [BR#1] hold for guests? — [BR#7]", [], []),
            ("Sorting — [BR#1]–[BR#3]", ["Sorting"], []),
            ("[x] Sorting — [BR#1]", [], []),
            ("[BR#1]: what is a berth?", [], [])):
        row, _ = _one(tmp, carried, [line], s21=s21)
        assert (row["count"], row["questions"], [part["text"] for part in row["parts"]]) == ("priced", questions, parts), (line, row)
    # where no story carries the row, the line is all that names it
    for line, count, reason in (
            ("Which berths count — [BR#1]", "not priced", "Which berths count"),
            ("Which berths count — [BR#1], left to the specification", "not priced", "Which berths count, left to the specification"),
            ("Berths — [BR#1], not in this PRD: another tool lists them", "not yet placed", "another tool lists them"),
            ("[x] Which berths count — [BR#1]: all of them", "not yet placed", "its slice's PRD does not hold it"),
            ("Does the limit of [BR#1] hold for guests? — [BR#7]", "not yet placed", "its slice's PRD does not hold it"),
            ("[BR#1]: what is a berth?", "not yet placed", "its slice's PRD does not hold it")):
        row, _ = _one(tmp, [(1, "List", "none")], [line], s21=s21)
        assert (row["count"], row["reason"]) == (count, reason), (line, row)


def case_a_question_of_many_ids_is_read_at_once(tmp):
    import time
    began = time.monotonic()
    row, _ = _one(tmp, [(1, "List", "[BR#1]")], ["Which? — " + "[BR#1] " * 400 + "or none", "(new) Which? — " + "[CD#1], " * 400 + "PORT-1-01/[CD#2] and [BR#1]."], s21=[("[US#1] List", "[WP#2]")])
    assert row["questions"] == ["(new) Which?"] and time.monotonic() - began < 20, row


def case_sections_20_and_21_are_found_by_their_headings(tmp):
    carried, s21 = [(1, "List", "[BR#1]")], [("[US#1] List", "[WP#2]")]
    for headings in (("## 20. Exclusions from scope", "## Requirements and packages"), ("## Not in scope", "## 21. Traceability"), ("## 20. Exclusions from scope", "## 21. Traceability\n\n## 21. Traceability")):
        row, got = _one(tmp, carried, proposal=_priced_text(SLICE_S1, s21=s21, headings=headings))
        assert row["count"] is None and "PRD-PORT-1-01-berths/proposal.md" in row["why"] and "headings read" in row["why"], (headings, row)
    for other in ("```\n## 21. Traceability\n```", "### 21. Traceability", "## Traceability of the measures"):
        assert _one(tmp, carried, proposal=_priced_text(SLICE_S1, s21=s21).replace("## 20.", other + "\n\n## 20."))[0]["count"] == "priced", other


def case_a_criterion_is_the_storys_its_label_names(tmp):
    stories, criteria = [(1, "List", "[BR#1]"), (2, "Map", "[BR#2]")], [(1, ["[AC#1] All of them."]), (2, ["[AC#2] As on [AC#1]."])]
    for s21, count in (([("[AC#1]", "[WP#2]")], "priced"), ([("[AC#2]", "[WP#2]"), ("[US#1] List", "section 20")], "not priced")):
        assert _one(tmp, stories, criteria=criteria, s21=s21)[0]["count"] == count, s21
    row, _ = _one(tmp, stories, criteria=criteria, s20=["All of them, [AC#1]: not decided"], s21=[("[US#1] List", "[WP#2]")])
    assert row["count"] == "priced" and row["parts"] == [{"story": "[US#1]", "title": "List", "text": "All of them, [AC#1]: not decided", "whole": False}], row


def case_two_ids_of_one_kind_joined_by_a_dash_name_each_between_them(tmp):
    stories = [(1, "Sort", "none"), (2, "List", "[BR#1]"), (3, "Map", "none")]
    for told, count in (("[US#1]–[US#3]", "priced"), ("[US#1] - [US#3]", "priced"), ("[US#3]—[US#1]", "priced"), ("[US#3] ‑ [US#9]", "not priced"), ("[US#1]–[AC#3]", "not priced"), ("[US#1], [US#3]", "not priced"),
                        ("[US#1]–[US#999999999999]", "priced")):
        row, _ = _one(tmp, stories, s21=[(told, "[WP#2]"), ("[US#2] List", "section 20")])
        assert row["count"] == count, (told, row)
    for trace in ("[BR#0], [BR#1]–[BR#4]", "[BR#1] – [BR#2]; [CD#1]"):
        assert _one(tmp, [(1, "List", trace)], s21=[("[US#1] List", "[WP#2]")])[0]["count"] == "priced", trace
    assert _one(tmp, [(1, "List", "[BR#1]")], s21=[("[US#1] List", "[WP#2]–[WP#4]")])[0]["stories"] == {"[US#1]": ["[WP#2]", "[WP#4]"]}, "[WP#3] is withdrawn"


def case_the_reason_stands_after_the_storys_title(tmp):
    for line, reason in (("[US#1] Export: as CSV: the format is not decided", "the format is not decided"), ("[US#1] Export of lists: not decided", "[US#1] Export of lists: not decided"),
                         ("Export ([US#1]): not decided", "Export ([US#1]): not decided")):
        row, _ = _one(tmp, [(1, "Export: as CSV", "[BR#1]")], s20=[line], s21=[("[US#1] Export: as CSV", "section 20")])
        assert (row["count"], row["reason"]) == ("not priced", reason), (line, row)


def case_a_line_of_section_20_leaves_the_story_out_that_opens_it(tmp):
    stories, s21 = [(1, "Map", "none"), (2, "List", "[BR#1]")], [("[US#1] Map", "[WP#2]"), ("[US#2] List", "[WP#2]")]
    for line, count, part in (("[US#2] List: not described", "not priced", None), ("**[US#2]** List: not described", "not priced", None),
                              ("The list of berths, [US#2]: not described", "priced", "The list of berths, [US#2]: not described"),  # an older one may name it whole: the run reads it
                              ("[US#1] Map: it waits for [US#2]", "priced", "[US#1] Map: it waits for [US#2]"), ("[US#1], [US#2]: not described", "priced", "[US#1], [US#2]: not described")):
        row, _ = _one(tmp, stories, s20=[line], s21=s21)
        assert row["count"] == count and row["parts"] == ([{"story": "[US#2]", "title": "List", "text": part, "whole": False}] if part else []), (line, row)


def case_what_no_row_of_the_table_covers_is_not_readable(tmp):
    for cell in ("covered-by: PORT-1-01", "covered", "covered-here since May", "rejected"):
        row, _ = _one(tmp, [(1, "List", "[BR#1]")], s21=[("[US#1] List", "[WP#2]")], rows=((1, "List the berths", cell),))
        assert (row["count"], row["reason"]) == ("not readable", "our own records on it do not agree yet"), (cell, row)
    rows, one = [(1, "List", "covered-by: PORT-1-01"), (2, "Map", "covered-by: PORT-1-09"), (3, "Sort", "covered-by: PORT-1-02"), (4, "Print", "later"), (5, "Book", "covered-here")], {"rows": [(1, "List", "covered-here")]}
    got = _Programme(tmp, "PORT-1", rows, {"PRD-PORT-1-01-berths": one, "PRD-PORT-1-02-maps": {}, "PRD-PORT-1-03-again": dict(one, key="PORT-1-01")}, git=False).told("PRD-PORT-1-02-maps")
    assert _told(got) == "5 and 0: 0 0 0 0 0 1 4", ("two slices of one key, a key of none, a slice with no ledger, no word of the six", got["rows"])


def case_a_package_withdrawn_or_of_no_hours_prices_nothing(tmp):
    for package, count in (("[WP#2]", "priced"), ("[WP#3]", "not priced"), ("[WP#6]", "not priced"), ("[WP#3], [WP#6]", "not priced"), ("[WP#3], [WP#4]", "priced"), ("[WP#9]", "not priced")):
        row, _ = _one(tmp, [(1, "List", "[BR#1]")], s21=[("[US#1] List", package)])
        assert row["count"] == count and row["reason"] == (None if count == "priced" else "its slice's proposal gives no hours for it"), (package, row)


def case_coverage_names_a_part_and_never_a_form_it_cannot_read(tmp):
    two = [(1, "List", "[BR#1]"), (2, "List by phone", "[BR#1]")]
    row, _ = _one(tmp, two, s20=["[US#2] List by phone: no phone system is named"], s21=[("[US#1] List", "[WP#2]"), ("[US#2] List by phone", "section 20")])
    assert row["count"] == "priced" and row["stories"] == {"[US#1]": ["[WP#2]"], "[US#2]": []} and row["parts"] == [{"story": "[US#2]", "title": "List by phone", "text": "no phone system is named", "whole": True}], row
    row, _ = _one(tmp, two, s21=[("[US#1] List", "[WP#2]")])
    assert row["count"] == "priced" and row["parts"] == [{"story": "[US#2]", "title": "List by phone", "text": "its slice's proposal gives no hours for it", "whole": True}], row
    # section 21 as an earlier proposal wrote it: a list, or a table of requirements; nothing is told of a story that no row of it names
    for old in ("- [US#1] → [WP#2]\n", "| [BR#1] List the berths | [WP#2] |\n", "| US#1 | [WP#2] |\n", "| 3.1 List the berths | [WP#2] |\n"):
        row, got = _one(tmp, two[:1], proposal=_priced_text(SLICE_S1) + old)
        assert row["count"] is None and row["reason"] is None and "of its proposal.md gives a package work" in row["why"] and got["undecided"] == ["[BR#1]"] and _told(got) == "0 and 0: 0 0 0 0 0 0 0", (old, row)
        row, _ = _one(tmp, two[:1], proposal=_priced_text(SLICE_S1, s21=[("[US#1] List", "[WP#4]")]) + old)
        assert row["count"] == "priced", (old, "a row in the form tells it all the same", row)
        assert _one(tmp, two[:1], proposal=_priced_text(SLICE_S1, ["[US#1] List: not decided"]) + old)[0]["count"] == "not priced", old
    row, _ = _one(tmp, two[:1], proposal=_priced_text(SLICE_S1) + "| Success measures, [SM#1] | [WP#2] |\n")
    assert row["count"] == "not priced", ("a measure traced says nothing of a story", row)
    row, _ = _one(tmp, two[:1], proposal=_priced_text(SLICE_S1, s21=[("[US#1] List", "[WP#2]")]).replace("| Package | TL |", "| Parcel | TL |"))
    assert row["count"] is None and "hours" in row["why"], row
    row, _ = _one(tmp, (), prd="---\nkind: prd\n---\n\n## User Stories\n\n### Story 1\n\nTraces to: [BR#1]\n", s21=[("[US#1] List", "[WP#2]")])
    assert row["count"] is None and "PRD-PORT-1-01-berths/prd.md: the `Traces to:` line 9 " in row["why"], ("a Traces to: line of no story", row)


def case_a_line_that_opens_with_the_id_and_other_words_is_a_part(tmp):
    stories, mapped = [(1, "The list", "[BR#1]")], [("[US#1] The list", "[WP#2]")]
    for line in ("[US#1] paging of the list is not estimated: no design of it", "[US#1]: as PDF, later", "**[US#1]** The list on paper: later"):
        row, _ = _one(tmp, stories, s20=[line], s21=mapped)
        plain = line.replace("**", "")
        assert row["count"] == "priced" and row["parts"] == [{"story": "[US#1]", "title": "The list", "text": plain, "whole": False}], (line, row)
        # of a story no row of section 21 names it is the reason all the same
        row, _ = _one(tmp, stories, s20=[line], s21=())
        assert (row["count"], row["reason"]) == ("not priced", plain), (line, row)
    assert _why(_one(tmp, stories, s20=["**[US#1] The list:** not described"], s21=mapped)[1], 1) == ("not priced", "not described")


def case_a_table_row_of_section_20_is_a_line_of_it(tmp):
    proposal = _priced_text(SLICE_S1, ["x"], [("[US#1] The list", "[WP#2]")]).replace("- x\n", "| Left out | Why |\n|---|---|\n| [US#1] The list | later |\n")
    row, _ = _one(tmp, [(1, "The list", "[BR#1]")], proposal=proposal)
    assert row["count"] == "priced" and row["parts"] == [{"story": "[US#1]", "title": "The list", "text": "| [US#1] The list | later |", "whole": False}], row


def case_an_open_question_in_another_form_is_given_to_be_read(tmp):
    row, got = _one(tmp, [(1, "List", "[BR#1]")], ["How long — [BR#1] (asked on 3 May)", "[BR#2]: which bank?", "Does [BR#1] hold for guests? — [BR#7]", "Which? — [BR#1]"], s21=[("[US#1] List", "[WP#2]")],
                    rows=((1, "List the berths", "covered-here"), (2, "Pay", "covered-here")))
    assert (row["count"], row["questions"], row["loose"]) == ("priced", ["Which?"], ["How long — [BR#1] (asked on 3 May)"]), row
    assert (_of(got, 2)["count"], _of(got, 2)["loose"]) == ("not yet placed", ["[BR#2]: which bank?"]), got["rows"]


def case_the_long_dash_before_a_questions_ids_joins_no_two(tmp):
    row, got = _one(tmp, [(1, "List", "[BR#1]")], ["Does it take the place of [BR#1] — [BR#3]"], s21=[("[US#1] List", "[WP#2]")], rows=[(n, "Row %d" % n, "covered-here") for n in (1, 2, 3)])
    assert row["questions"] == [] and _why(got, 2) == ("not yet placed", "its slice's PRD does not hold it") and _why(got, 3) == ("not priced", "Does it take the place of [BR#1]"), got["rows"]


def case_a_traces_line_in_another_form_does_not_make_a_slice_taken_on(tmp):
    for line in ("- Traces to: [BR#1]", "**Traces to:** [BR#1]", "> Traces to: [BR#1]", "Traces to [BR#1]"):
        row, got = _one(tmp, [(1, "List", None, line)], s20=["[US#1] List: not described"])
        assert row["count"] is None and "in another form than" in row["why"] and got["slices"][0]["traced"] is None, (line, row)


def case_a_requirement_whose_priced_prd_is_lost_is_counted_and_says_what_is_not_known(tmp):
    held = {"rows": [(1, "List the berths", "covered-here")], "prd": _prd_text("Berths", [(1, "List", "[BR#1]")]), "proposal": _priced_text(SLICE_S1, s21=[("[US#1] List", "[WP#2]")])}
    port = _Programme(tmp, "PORT-1", [(1, "List the berths", "covered-by: PORT-1-01")], {"PRD-PORT-1-01-berths": held}, git=False)
    port.put("PRD-PORT-1-01-berths", "prd.md", _prd_text("Berths", [(1, "List", "[BR#1]", "**Superseded by:** [US#2]"), (2, "List by day", "[BR#1]")]))
    got = port.told()
    assert _why(got, 1) == ("not priced", "this estimate gives no hours for it as it is worded now; whether hours for an earlier wording are still in it could not be checked"), got["rows"]
    assert got["undecided"] == [] and "as it was priced" in got["slices"][0]["untold"], got


def case_a_row_the_container_puts_off_for_another_is_not_readable(tmp):
    rows = [(1, "List", "deferred-to: PORT-1"), (2, "Map", "deferred-to: PORT-1-01")]
    got = _Programme(tmp, "PORT-1", rows, {"PRD-PORT-1-01-berths": {"rows": [(2, "Map", "covered-here")]}}, git=False).told()
    assert [_why(got, n)[0] for n in (1, 2)] == ["deferred", "not readable"], got["rows"]


def case_what_coverage_prints_is_read_by_lines(tmp):
    port = _harb(tmp)
    into = os.path.join(tmp, "landed")
    land(port.specs, port.brd, "HARB-7", [port.names[3]], port.head(), into, included=port.names[:3])
    out = subprocess.run([sys.executable, os.path.abspath(__file__), "coverage", "--specs", port.specs, "--landed", into, "--brd-key", "HARB-7", "--excluded", port.names[3]],
                         capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
    assert len(out) > 200 and max(map(len, out)) < 200 and json.loads("\n".join(out)) == port.told(port.names[3]), (len(out), max(map(len, out)))


def case_coverage_of_a_prd_without_traces(tmp):
    row, got = _one(tmp, [(1, "List", None)], s21=[])
    assert row["count"] == "priced" and row["stories"] == {} and got["slices"][0]["traced"] is False and got["slices"][0]["priced"] == 1 and got["slices"][0]["untold"] is None, got
    hidden = _prd_text("Berths", [(1, "List", None)]).replace("As a user", "<!--\nTraces to: [BR#1]\n-->\n\nAs a user")
    assert _one(tmp, (), prd=hidden)[1]["slices"][0]["traced"] is False


def case_a_ledger_that_cannot_be_split_is_named_and_not_counted(tmp):
    port = _harb(tmp)
    port.edit("PRD-HARB-7-02-crane", "coverage-ledger.md", ("| [BR#11] | Keep crane plans |", "| [BR#11] | Keep crane | plans |"))
    got = port.told("PRD-HARB-7-04-captain-desk")
    assert got["undecided"] == ["[BR#3]", "[BR#4]", "[BR#11]"] and _told(got) == "8 and 1: 1 2 0 1 1 2 1", got
    assert _of(got, 3)["why"].startswith("PRD-HARB-7-02-crane/coverage-ledger.md: the row at line ") and got["slices"][1]["untold"] == _of(got, 3)["why"], got["slices"][1]
    port.edit("", "coverage-ledger.md", ("| id | text |", "| no | text |"))
    got = port.told("PRD-HARB-7-04-captain-desk")
    assert (got["ledger"], got["n"], got["replaced"], got["counts"], got["rows"]) == ("unread", None, None, None, []) and got["why"].startswith("coverage-ledger.md: the header at line "), got
    assert _notes(got)["HARB-7-03"] == [("[BR#5]", "covered-here", ["[US#1]"]), ("[BR#10]", "covered-here", ["[US#2]"])], ("the notes rest on the slices", got["slices"])
    os.remove(os.path.join(port.brd, "coverage-ledger.md"))
    got = port.told("PRD-HARB-7-04-captain-desk")
    assert (got["ledger"], got["why"], got["n"], got["rows"]) == ("none", None, None, []), "no ledger: the document claims no count"


def case_a_slice_whose_prd_is_gone_holds_no_requirement(tmp):
    port = _harb(tmp)
    for name in port.names[:2]:
        os.remove(os.path.join(port.brd, name, "prd.md"))
    got = port.told(*port.names[2:])
    assert [_why(got, n) for n in (1, 11)] == [("not yet placed", "its slice's PRD does not hold it")] * 2, got["rows"]
    assert _notes(got) == {"HARB-7-01": [("[BR#1]", "covered-here", ["[US#1]"])], "HARB-7-02": [("[BR#3]", "covered-here", ["[US#1]"]), ("[BR#4]", "rejected: [DEF#2]", ["[US#2]"]), ("[BR#11]", "covered-here", ["[US#3]"])]}, got["slices"]
    # its title is the landed prd.md's: where none is landed, of a slice left out though it is priced too, its folder's name
    assert [one["title"] for one in got["slices"]] == ["berth", "crane", "dues", "Captain's desk"] and got["slices"][0]["traced"], got["slices"]


def case_a_new_intake_says_which_slices_hold_a_row_already(tmp):
    port = _harb(tmp)
    port.put("", "coverage-ledger.md", re.sub(r"\| (?:covered-by|deferred-to|superseded-by): [^|]* \|", "| unallocated |", _read(os.path.join(port.brd, "coverage-ledger.md"))))
    got = port.told("PRD-HARB-7-04-captain-desk")
    assert _told(got) == "12 and 0: 0 0 0 0 0 12 0" and {row["id"]: row["taken_on_by"] for row in got["rows"] if row["taken_on_by"]} == {
        "[BR#1]": ["HARB-7-01"], "[BR#2]": ["HARB-7-01"], "[BR#3]": ["HARB-7-02"], "[BR#5]": ["HARB-7-03"], "[BR#10]": ["HARB-7-03"], "[BR#11]": ["HARB-7-02"]}, got["rows"]
    assert ("[BR#1]", "unallocated", ["[US#1]"]) in _notes(got)["HARB-7-01"], got["slices"]


def case_a_story_gone_since_the_pricing_has_a_note_of_its_own(tmp):
    before = [(1, "List", "[BR#1]"), (2, "List by phone", "[BR#1]"), (3, "Night watch", "[CD#3]"), (4, "Never priced", "none"), (5, "Tides", "[BR#2]"), (7, "List on paper", "[BR#1]")]
    port = _Programme(tmp, "PORT-1", [(1, "List the berths", "covered-by: PORT-1-01"), (2, "Show the tides", "covered-by: PORT-1-01")], {"PRD-PORT-1-01-berths": {
        "rows": [(1, "List the berths", "covered-here"), (2, "Show the tides", "covered-here")], "prd": _prd_text("Berths", before),
        "proposal": _priced_text(SLICE_S1, ["[US#4] Never priced: open"], [("[US#%d]" % n, "[WP#2]") for n in (1, 2, 3, 5, 7)])}})
    assert _notes(port.told()) == {}
    now = [(1, "List", "[BR#1]"), (2, "List by phone", "[BR#1]", "**Withdrawn:** cut"), (3, "Night watch", "[CD#3]", "**Superseded by:** [US#6] — by day too"), (4, "Never priced", "none", "**Withdrawn:** cut"), (6, "Watch", "[CD#3]")]
    port.put("PRD-PORT-1-01-berths", "prd.md", _prd_text("Berths", now))
    got = port.told()
    assert _why(got, 1) == ("priced", None) and _why(got, 2) == ("not yet placed", "its slice's PRD does not hold it"), got["rows"]
    # [US#7] is no longer in the PRD, with no mark; [US#2]'s row still counts as priced through [US#1], [US#3] carries none, no hours stood for [US#4], and [BR#2]'s note covers [US#5]
    assert got["slices"][0]["notes"] == [{"id": "[BR#2]", "text": "Show the tides", "now": "covered-here", "stories": ["[US#5]"]},
                                         {"story": "[US#2]", "text": "List by phone", "replaced_by": None}, {"story": "[US#3]", "text": "Night watch", "replaced_by": "[US#6]"},
                                         {"story": "[US#7]", "text": "List on paper", "replaced_by": None}], got["slices"]


def case_what_a_line_still_holds_is_untold_without_the_prd_it_priced(tmp):
    port = _harb(tmp)
    prop = os.path.join("PRD-HARB-7-03-dues", "proposal.md")
    good = _read(os.path.join(port.brd, prop))
    oid = parse(good, False)["entries"]["prd.md"][0]
    for text, words in ((good.replace(oid, "0" * 39 + "1"), "as it was priced"), (good[:good.index(OPEN)], "no record"), (re.sub(r"(?m)^prd\.md .*\n", "", good), "no record")):
        port.put("", prop, text)
        got = port.told("PRD-HARB-7-04-captain-desk")
        assert _notes(got).get("HARB-7-03") is None and words in got["slices"][2]["untold"] and got["slices"][0]["untold"] is None, (words, got["slices"])
        assert _why(got, 5)[0] == "not priced" and _of(got, 10)["count"] == "not yet placed" and got["undecided"] == [], got["rows"]
    # the PRD it priced says of no story which row it carries: a story by itself is told all the same
    before = _prd_text("Berths", [(1, "List", None), (2, "Map", None)])
    port = _Programme(os.path.join(tmp, "untraced"), "PORT-1", [(1, "List the berths", "covered-by: PORT-1-01")], {"PRD-PORT-1-01-berths": {
        "rows": [(1, "List the berths", "covered-here")], "prd": before, "proposal": _priced_text(SLICE_S1, s21=[("[US#1]–[US#2]", "[WP#2]")])}})
    port.put("PRD-PORT-1-01-berths", "prd.md", _prd_text("Berths", [(1, "List", None), (2, "Map", None, "**Withdrawn:** cut")]))
    got = port.told()
    assert _notes(got) == {"PORT-1-01": [("[US#2]", None, None)]} and got["slices"][0]["untold"] is None, got["slices"]
    port.edit("PRD-PORT-1-01-berths", "coverage-ledger.md", ("covered-here", "rejected: [DEF#1]"))
    assert "Traces to:" in port.told()["slices"][0]["untold"]


def case_coverage_reads_any_name_and_either_line_end(tmp):
    title = "\"Die \\\"große\\\" Übersicht\""
    rows = [(1, "Zeige die „Übersicht“ \\| alles<br>und mehr", "covered-by: HAFEN-1-01"), (2, "Drucke sie", "covered-by: HAFEN-1-01"), (3, "Größe", "covered-by: HAFEN-1-02")]
    port = _Programme(tmp, "HAFEN-1", rows, {
        "PRD-HAFEN-1-01-übersicht_größe": {"rows": [(1, rows[0][1], "covered-here"), (2, "Drucke sie", "rejected: HAFEN-1-01/[CD#2]")], "prd": _prd_text(title, [(1, "Über\"sicht\"", "[BR#1]"), (2, "Druck", "[BR#2]")]),
                                           "proposal": _priced_text(SLICE_S1, s21=[("[US#1] Über\"sicht\"", "[WP#2]"), ("[US#2] Druck", "[WP#2]")])},
        "PRD-HAFEN-1-02-größe-später": {"rows": [(3, "Größe", "covered-here")]}}, root="spécs d'été \"x\" $HOME")
    left = "PRD-HAFEN-1-02-größe-später"
    want = port.told(left)
    assert _told(want) == "3 and 0: 1 0 1 0 1 0 0" and _of(want, 1)["text"] == "Zeige die „Übersicht“ | alles\nund mehr", want
    assert _why(want, 2)[1] == "you withdrew it, by your decision [CD#2] on Die \"große\" Übersicht" and _why(want, 3)[1] == "größe später is left out", want["rows"]
    assert _notes(want) == {"HAFEN-1-01": [("[BR#2]", "rejected: HAFEN-1-01/[CD#2]", ["[US#2]"])]}, want["slices"]
    for name, rel in [("", "coverage-ledger.md")] + [(name, rel) for name in port.names for rel in ("coverage-ledger.md", "prd.md", "proposal.md", "brd-link.md")]:
        path = os.path.join(port.brd, name, rel)
        if os.path.exists(path):
            _put(path, "\ufeff" * (rel == "prd.md") + _read(path).replace("\n", "\r\n"))
    assert port.told(left) == want, "the same content with the line ends of Windows"


def case_coverage_from_the_command_line(tmp):
    port = _harb(tmp)
    into, me = os.path.join(tmp, "landed"), [sys.executable, os.path.abspath(__file__), "coverage"]
    land(port.specs, port.brd, "HARB-7", [port.names[3]], _commit(port.specs), into, included=port.names[:3])
    was = _git(port.specs, "status", "--porcelain")
    shutil.rmtree(os.path.join(port.brd, port.names[2]))  # the working tree is not read

    def run(*args):
        r = subprocess.run(me + list(args), capture_output=True, text=True, encoding="utf-8")
        assert (len(r.stderr.splitlines()), bool(r.stdout)) == ((1, False) if r.returncode else (0, True)), r
        return r.returncode, json.loads(r.stdout) if r.returncode == 0 else r.stderr

    good = ["--specs", port.specs, "--landed", into, "--brd-key", "HARB-7"]
    code, got = run(*good, "--excluded", port.names[3])
    assert code == 0 and _told(_adds_up(got)) == "11 and 1: 3 2 1 1 1 2 1" and len(_notes(got)["HARB-7-03"]) == 2 and was == "", got
    assert _told(run(*good)[1]) != _told(got), "nothing left out"
    for args, words in ((good[:5] + ["HARB-8"], "holds no slice of HARB-8"), (good + ["--excluded", "PRD-HARB-7-09"], "PRD-HARB-7-09"), (good + ["--excluded", ",".join(port.names)], "no slice is included"),
                        (["--specs", port.specs, "--landed", os.path.join(tmp, "none"), "--brd-key", "HARB-7"], "--landed"), (["--specs", os.path.join(tmp, "none")] + good[2:], "--specs")):
        code, err = run(*args)
        assert code == 2 and err.startswith("proposal-record: ") and words in err, (args, err)
    # a tree in no repository is read where it stands, and there is no object to ask for
    plain = _Programme(os.path.join(tmp, "plain"), "PORT-1", [(1, "List", "covered-by: PORT-1-01")], {"PRD-PORT-1-01-berths": {
        "rows": [(1, "List", "covered-here")], "prd": _prd_text("Berths", [(1, "List", "[BR#1]")]), "proposal": _priced_text(SLICE_S1, s21=[("[US#1] List", "[WP#2]")])}}, git=False)
    assert _told(plain.told()) == "1 and 0: 1 0 0 0 0 0 0" and plain.told()["slices"][0]["untold"] is None
    plain.edit("PRD-PORT-1-01-berths", "prd.md", ("As a user", "As a pilot"))
    assert "as it was priced" in plain.told()["slices"][0]["untold"], plain.told()["slices"]


def selftest():
    os.environ["GIT_CONFIG_GLOBAL"] = os.devnull
    os.environ["GIT_CONFIG_NOSYSTEM"] = "1"
    cases = sorted((name, fn) for name, fn in globals().items() if name.startswith("case_"))
    failed = 0
    for name, fn in cases:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = os.path.realpath(tmp)
            os.environ["GIT_CEILING_DIRECTORIES"] = tmp
            try:
                fn(tmp)
                print("ok   " + name)
            except (Exception, SystemExit) as e:  # any exception, or an argparse exit, is that case failing, and it is named
                failed += 1
                print("FAIL %s: %s: %s" % (name, type(e).__name__, e))
    print("selftest: %d/%d passed" % (len(cases) - failed, len(cases)))
    return 1 if failed else 0


# ---- implementation ----

def _plain_file(path):
    """A file the pricing can read: a regular file, or a symlink to one (a dangling link is none)."""
    return os.path.isfile(path)


def _plain_dir(path):
    return os.path.isdir(path)


def _under(specs, folder):
    if os.path.commonpath([specs, folder]) != specs:
        raise Unrunnable("%s is not under --specs %s" % (folder, specs))


def _add_profile(specs, out):
    path = os.path.join(specs, PROFILE_REL)
    if _plain_file(path):
        out[PROFILE_TOKEN] = path


def _grounding_and_self_reviews(folder, out):
    """Every .md file under grounding/ (no dot-name; a symlink read through) and every self-review-<date>.md."""
    grounding = os.path.join(folder, "grounding")
    if _plain_dir(grounding):
        home, seen = os.path.realpath(folder), set()
        for dirpath, dirnames, filenames in os.walk(grounding, followlinks=True):
            real = os.path.realpath(dirpath)
            # a directory reached twice through links is walked once, by the path a sorted walk meets
            # first; a link up to this folder or above it would record the folder's own proposal
            if real in seen or home == real or home.startswith(real + os.sep):
                dirnames[:] = []
                continue
            seen.add(real)
            dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
            for name in filenames:
                path = os.path.join(dirpath, name)
                # grounding records are markdown: an editor's backup or autosave, or any other file, is not one
                if not name.startswith(".") and name.lower().endswith(".md") and _plain_file(path):
                    out[os.path.relpath(path, folder).replace(os.sep, "/")] = path
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if SELF_REVIEW_RE.fullmatch(name) and _plain_file(path):
            out[name] = path


def slice_inputs(specs, folder):
    """A slice's input set (section 15.1): {record path: absolute path}, present files only."""
    out = {}
    for name in SLICE_FILES:
        path = os.path.join(folder, name)
        if _plain_file(path):
            out[name] = path
    _grounding_and_self_reviews(folder, out)
    interview = os.path.join(folder, "interview")
    if _plain_dir(interview):
        for name in os.listdir(interview):
            path = os.path.join(interview, name)
            if (ROUND_RE.fullmatch(name) or name == "customer-questions.md") and _plain_file(path):
                out["interview/" + name] = path
    for name in os.listdir(folder):
        for held in EPIC_FILES if name.startswith("EPIC-") else ():
            path = os.path.join(folder, name, held)
            if _plain_file(path):
                out[name + "/" + held] = path
    _add_profile(specs, out)
    return out


def brd_link_parent(path):
    """The parent: a brd-link.md's frontmatter names, or None."""
    if not _plain_file(path):
        return None
    return _parent_in(_read(path))


def _parent_in(text, field=PARENT_RE):
    lines = text.lstrip("﻿").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for line in lines[1:]:
        if line.strip() == "---":
            return None
        m = field.fullmatch(line)
        if m:
            return m.group(2)
    return None


def slices(folder, brd_key):
    """A BRD container's slice folders, by directory name: brd-proposal Phase 2's positive test."""
    return sorted(name for name in os.listdir(folder)
                  if _plain_dir(os.path.join(folder, name))
                  and brd_link_parent(os.path.join(folder, name, "brd-link.md")) == brd_key)


def umbrella_inputs(specs, folder, brd_key, unpriced=()):
    """An umbrella's input set (section 15.1): {record path: absolute path}, present files only.
    unpriced names the slices it excluded holding no proposal.md: each one's own input set is
    watched instead, under its folder, so a slice that becomes estimable is seen."""
    out = {}
    for name in slices(folder, brd_key):
        if name in unpriced:
            for key, path in slice_inputs(specs, os.path.join(folder, name)).items():
                if key != PROFILE_TOKEN:
                    out[name + "/" + key] = path
        out[name + "/brd-link.md"] = os.path.join(folder, name, "brd-link.md")
        for held in ("proposal.md", "coverage-ledger.md"):  # the ledger: what the slice did with each requirement it took
            if _plain_file(os.path.join(folder, name, held)):
                out[name + "/" + held] = os.path.join(folder, name, held)
    for name in ("coverage-ledger.md", "code-defect-log.md"):
        path = os.path.join(folder, name)
        if _plain_file(path):
            out[name] = path
    # the container's own defect sources, which brd-proposal Phase 6 step 3 sweeps
    _grounding_and_self_reviews(folder, out)
    _add_profile(specs, out)
    return out


# Windows' reserved device names, as CPython's ntpath.isreserved holds them: reserved with any
# extension and in any case, the part's name being what precedes its first dot, trailing spaces dropped
DEVICE_NAMES = frozenset(["con", "prn", "aux", "nul", "conin$", "conout$"]
                         + [kind + digit for kind in ("com", "lpt") for digit in "123456789\u00b9\u00b2\u00b3"])


def _unsafe(path):
    """Why a '/'-separated path cannot be turned into one file path under its folder on every system,
    or None: a part that is empty, '.' or '..'; one holding a backslash, a colon or a NUL -- which Windows
    reads as a separator, a drive or a stream -- or this system's own separators where they are not '/';
    one ending in a dot or a space, which Windows drops; or a device name Windows reserves."""
    seps = ["\\", ":", "\0"] + [sep for sep in (os.sep, os.altsep) if sep and sep != "/"]
    for part in path.split("/"):
        if part in ("", ".", ".."):
            return "an empty, '.' or '..' part"
        held = [sep for sep in seps if sep in part]
        if held:
            return "a part holding %r" % held[0]
        if part[-1] in ". ":
            return "a part ending in %r" % part[-1]
        if part.partition(".")[0].rstrip(" ").lower() in DEVICE_NAMES:
            return "a part naming the device %r" % part.partition(".")[0].rstrip(" ")
    return None


def _inputs_only(found):
    """(the entries of {record path: ...} whose path _unsafe passes, the sorted paths it refuses): an
    entry whose name no proposal can record on every system is no input -- never recorded, read or
    written -- and the run goes on, land naming it."""
    bad = sorted(path for path in found if _unsafe(path))
    return {path: v for path, v in found.items() if path not in bad}, bad


def _recordable(paths):
    for path in paths:
        if len(path.splitlines()) != 1 or CLOSE in path:
            raise Unrunnable("cannot record %r: a path holding a line break or '-->' cannot sit in the record" % path)
        try:
            path.encode("utf-8")
        except UnicodeEncodeError:
            raise Unrunnable("cannot record %r: a file name that is not UTF-8 cannot sit in the record" % path)
        why = _unsafe(path)
        if why:
            raise Unrunnable("cannot record %r: a path with %s names no file under its folder on some system"
                             % (path, why))


def _load(name):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


GR = _load("git-read")


def _quoted(text):
    """What git said, on one line, without the addresses in it: a remote's can hold a credential.
    architecture-harvest.py's quoted() is the same rule."""
    return re.sub(r"\S*://.*@\S*|\S*(?:://|@)\S*", "<an address>", " ".join(text.split()))


def _asked(call, *args, **kw):
    """The answer of one of git-read.py's functions; its refusal is this script's."""
    try:
        return call(*args, **kw)
    except GR.NotRun as e:
        raise Unrunnable("git was not read: " + _quoted(str(e)))


@functools.cache
def _open(specs):
    """The inert read of the repository the specs root is in, built once a run, which changes nothing there.
    Pathspecs are read literally; git refuses the variable that says so beside another of its kind."""
    env = {key: value for key, value in os.environ.items() if not key.endswith("_PATHSPECS")}
    return _asked(GR.inert, specs, dict(env, GIT_LITERAL_PATHSPECS="1"))


def _covered(specs, paths):
    """Those of the paths, relative to the specs root, that a filter driver of the configuration applies to; none on
    a specs root that is in no repository, where git applies none."""
    read = _open(specs)
    return _asked(GR.filtered, read, paths) if paths and read.drivers and _in_repository(specs) else []


def _held(specs, paths):
    """{path: the blob id the index holds} for each of the paths, relative to the specs root, that is a regular
    file there and was not written since git last looked at it: what git stores of it, with no filter to ask. By the
    times and the size the index holds, never by the content: a file stored before a filter covered it holds the blob's
    own bytes, which the filter would change. diff-files looks inside one written in the second the index was, which
    those times tell too."""
    if not paths:
        return {}
    spec = ["./" + path for path in paths]
    read, root = _open(specs), _git_out(specs, "rev-parse", "--show-toplevel").rstrip("\n")
    listed = _git_out(specs, "diff-files", "--no-relative", "--name-only", "-z", "--", *spec, binary=True)
    moved = set(os.fsdecode(listed).split("\0")) - _asked(GR._unwritten, read, root, spec, None)
    top, listed = _git_out(specs, "rev-parse", "--show-prefix").rstrip("\n"), {}
    for item in _git_out(specs, "ls-files", "-s", "-v", "-z", "--full-name", "--", *spec, binary=True).split(b"\0"):
        head, _, name = item.partition(b"\t")
        fields = head.decode("ascii").split()
        # H: a file status looks at, as it does not at one marked assume-unchanged or skip-worktree; 0: no conflict
        if len(fields) == 4 and fields[0] == "H" and fields[1] in ("100644", "100755") and fields[3] == "0":
            listed[os.fsdecode(name)] = fields[2]
    return {path: listed[top + path] for path in paths if top + path in listed and top + path not in moved}


def hash_ids(specs, inputs):
    """{record path: git hash-object id} for {record path: absolute path}."""
    _recordable(inputs)
    if not inputs:
        return {}
    keys = sorted(inputs)
    # Paths as arguments, never --stdin-paths: git reads those relative to the repository's top level
    # rather than to -C, which breaks a specs root below it.
    paths = [os.path.relpath(inputs[key], specs).replace(os.sep, "/") for key in keys]
    paths = [inputs[key] if path.startswith("../") else path for key, path in zip(keys, paths)]
    # hash-object would run the driver, and under the inert read it answers with an id git does not record
    ids = dict.fromkeys(_covered(specs, [path for path in paths if not os.path.isabs(path)]))
    ids.update(_held(specs, list(ids)))
    lost = [path for path in ids if ids[path] is None]
    if lost:
        raise Unrunnable("cannot identify %s: a filter (git-lfs or another) decides what git stores of it, no filter is "
                         "run here, and the file was written since git last looked at it, or is not tracked -- a git status of "
                         "your own there settles a file that did not change; where it lists the file, commit it, and run "
                         "this again" % lost[0])
    rest = [path for path in paths if path not in ids]
    if rest:
        run = _git_run(specs, "hash-object", "--", *rest)
        said = run.stdout.decode("ascii", "replace").split()
        if run.returncode != 0 or len(said) != len(rest):
            raise Unrunnable("git hash-object failed: " + (_quoted(run.stderr.decode("utf-8", "replace")) or "no output"))
        ids.update(zip(rest, said))
    return {key: ids[path] for key, path in zip(keys, paths)}


# ---- the ref: the inputs as a commit holds them ----

def _git_run(specs, sub, *args, env=None, settings=()):
    read = _open(specs)
    try:
        return subprocess.run(GR.argv(read, sub, *args, settings=settings), env={**read.env, **(env or {})}, stdin=subprocess.DEVNULL,
                              capture_output=True)
    except FileNotFoundError:
        raise Unrunnable("git is not installed -- the record's ids are git's")


def _git_out(specs, *args, binary=False):
    """git's standard output, run against the specs root. git on macOS composes a path ls-tree is given: a tree can hold it
    decomposed, and a disk one the tree holds composed. So it is asked for as spelled, and where that finds nothing as the
    clone's own setting has it."""
    for spelled in (("-c", "core.precomposeunicode=false"), ()) if args[0] == "ls-tree" and not all(a.isascii() for a in args) else ((),):
        run = _git_run(specs, *args, settings=spelled)
        if run.returncode != 0 or run.stdout:
            break
    if run.returncode != 0:
        raise Unrunnable("git %s failed: %s%s" % (args[0], _quoted(run.stderr.decode("utf-8", "replace")) or "no output",
                                                  _partial(specs)))
    if binary:
        return run.stdout
    try:
        return run.stdout.decode("utf-8")
    except UnicodeDecodeError:
        raise Unrunnable("git %s printed a file name that is not UTF-8, which cannot sit in the record" % args[0])


def _partial(specs):
    """What to add to a failure where the clone may lack what the read needed. The keys are matched here, since git
    matches a pattern in the caller's locale, and misses a name that is not in it."""
    keys = _git_run(specs, "config", "-z", "--name-only", "--list").stdout.split(b"\0")
    if any(key == b"extensions.partialclone" or key.startswith(b"remote.") and key.endswith(b".promisor") for key in keys):
        return "; this partial clone may not have fetched it, and nothing is fetched here: make a full clone, without --filter"
    return ""


def _z(out):
    return [item for item in out.split("\0") if item]


def _commit_at(specs, ref):
    """The commit --ref names, or None where the specs root is no git work tree: there is no other copy
    there, and the working tree is read instead."""
    if ref is None or not _in_repository(specs):
        return None
    if ref.startswith("-"):
        raise Unrunnable("--ref %s is not a ref" % ref)
    run = _git_run(specs, "rev-parse", "--verify", "--quiet", ref + "^{commit}")
    if run.returncode != 0 or not run.stdout.strip():
        raise Unrunnable("--ref %s names no commit in %s" % (ref, specs))
    return run.stdout.decode("ascii").strip()


def _in_repository(specs):
    """Whether the specs root is in a git work tree. A repository git does not read -- another user's, or one whose
    configuration, .git file or .git folder is broken -- is not taken for none: the script cannot run."""
    run = _git_run(specs, "rev-parse", "--is-inside-work-tree", env={"LC_ALL": "C"})
    if run.returncode != 0 and (b"not a git repository (or any" not in run.stderr or _dot_git(specs)):
        raise Unrunnable("git does not read %s: %s" % (_dot_git(specs) or specs, _quoted(run.stderr.decode("utf-8", "replace"))))
    return run.stdout.strip() == b"true"


def _device(path):
    return os.stat(path).st_dev


def _dot_git(folder):
    """The nearest .git at the folder or above it that is no empty folder's: one that holds a part of a repository, or is
    a file or a link; None where there is none before the place where git itself stops looking, another file system or a
    folder of GIT_CEILING_DIRECTORIES."""
    ceilings = {os.path.realpath(at) for at in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if os.path.isabs(at)}
    device = _device(folder)
    while True:
        at = os.path.join(folder, ".git")
        if os.path.lexists(at) and (not os.path.isdir(at) or any(os.path.lexists(os.path.join(at, part)) for part in ("HEAD", "objects", "refs"))):
            return at
        above = os.path.dirname(folder)
        if above == folder or above in ceilings or _device(above) != device:
            return None
        folder = above


class RefTree:
    """A folder as a commit holds it: {folder-relative path: blob id} over its regular files. A symlink
    or a submodule at the commit is no file, so nothing is read through one: each is kept apart, in
    others. The listing is read as bytes and each name decoded as the working tree's walk decodes one,
    so a name that is not UTF-8 stops the run only where _recordable meets it -- an input's."""

    def __init__(self, specs, commit, folder):
        self.specs, self.commit = specs, commit
        rel = os.path.relpath(folder, specs).replace(os.sep, "/")
        self.prefix = "" if rel == "." else rel + "/"
        self.files, self.others = {}, {}
        prefix = os.fsencode(self.prefix)
        listing = _git_out(specs, "ls-tree", "-r", "-z", commit, "--", "./" + self.prefix, binary=True)
        for item in listing.split(b"\0"):
            if not item:
                continue
            meta, raw = item.split(b"\t", 1)
            mode, kind, oid = meta.decode("ascii").split()
            if not raw.startswith(prefix):
                continue
            path = raw[len(prefix):].decode("utf-8", "surrogateescape")
            if kind == "blob" and mode in ("100644", "100755"):
                self.files[path] = oid
            else:
                self.others[path] = mode

    def raw(self, path):
        return _git_out(self.specs, "cat-file", "blob", self.files[path], binary=True)

    def text(self, path):
        try:
            return self.raw(path).decode("utf-8")
        except UnicodeDecodeError:
            raise Unrunnable("%s at %s is not UTF-8 text" % (self.prefix + path, self.commit))


def _ref_kind(sub):
    """Which input of section 15.1 a folder-relative path is at the ref, or None: the working tree's
    rules (slice_inputs, _grounding_and_self_reviews), read over a commit's regular files."""
    parts = sub.split("/")
    if len(parts) == 1:
        if parts[0] in SLICE_FILES:
            return "file"
        return "self-review" if SELF_REVIEW_RE.fullmatch(parts[0]) else None
    if parts[0] == "grounding":
        ok = not any(p.startswith(".") for p in parts[1:]) and parts[-1].lower().endswith(".md")
        return "grounding" if ok else None
    if len(parts) == 2 and parts[0] == "interview" and (ROUND_RE.fullmatch(parts[1]) or parts[1] == "customer-questions.md"):
        return "interview"
    if len(parts) == 2 and parts[0].startswith("EPIC-") and parts[1] in EPIC_FILES:
        return "epic"
    return None


def _ref_slice(tree, prefix=""):
    """A slice's input set at the ref, less the profile: {record path: blob id}, before _inputs_only."""
    return {path: oid for path, oid in tree.files.items()
            if path.startswith(prefix) and _ref_kind(path[len(prefix):])}


def _in_class(name):
    """workflows-core:addressing section 2's class, tested as that section's program tests it."""
    try:
        n = os.fsencode(name).decode("utf-8")
    except UnicodeError:
        return False
    return (n != "" and ".." not in n and (n[0] == "_" or n[0].isalnum())
            and all(c.isalnum() or c in "._@+-" or unicodedata.category(c).startswith("M") for c in n))


def _ref_slices(tree, brd_key):
    """The slices the commit holds: brd-proposal Phase 2's positive test, each folder holding a
    brd-link.md held to the class before it is read -- as the walk holds the working tree's."""
    names = sorted({path.split("/", 1)[0] for path in tree.files if BRD_LINK_RE.fullmatch(path)},
                   key=os.fsencode)
    for place, name in enumerate(names, 1):
        if not _in_class(name):
            raise Unrunnable("%s holds a folder under %s named outside workflows-core:addressing section 2's "
                             "class -- place %d, in byte order, of the folders there holding a brd-link.md -- which "
                             "may be a slice; rename it on that branch" % (tree.commit, tree.prefix or "./", place))
    return [name for name in names if _parent_in(tree.text(name + "/brd-link.md")) == brd_key]


def _ref_umbrella(tree, brd_key, unpriced):
    """An umbrella's input set at the ref, less the profile, as umbrella_inputs builds it on disk."""
    out = {}
    for name in _ref_slices(tree, brd_key):
        if name in unpriced:
            out.update(_ref_slice(tree, name + "/"))
        out[name + "/brd-link.md"] = tree.files[name + "/brd-link.md"]
        for held in ("proposal.md", "coverage-ledger.md"):
            if name + "/" + held in tree.files:
                out[name + "/" + held] = tree.files[name + "/" + held]
    for path, oid in tree.files.items():
        if path in ("coverage-ledger.md", "code-defect-log.md") or _ref_kind(path) in ("grounding", "self-review"):
            out[path] = oid
    return out


def _settle(folder, tree, brd_key, excluded, included):
    """The excluded slices holding no proposal.md -- each watched through its own inputs -- once the
    walk's two sets are checked against the slices the commit (tree, where there is one) and the
    working tree hold: every name a slice, none in both sets, and every slice in one. A slice only the
    commit holds is one the walk never saw, since it walks the working tree, so it cannot run. A slice
    carved only in the working tree is accepted and gets no line at the commit: it holds nothing of it."""
    at_ref = _ref_slices(tree, brd_key) if tree else []
    on_disk = slices(folder, brd_key)
    named = set(excluded) | set(included or ())
    stray = sorted(named - set(at_ref) - set(on_disk))
    if stray:
        raise Unrunnable("--excluded or --included names a folder that is not a slice of %s: %s"
                         % (brd_key, ", ".join(stray)))
    if included is None:
        if tree:
            raise Unrunnable("--brd-key with --ref needs --included: the slices the walk included, so a slice "
                             "the commit holds and the walk never saw is not recorded as included")
    else:
        both = sorted(set(excluded) & set(included))
        if both:
            raise Unrunnable("--included and --excluded both name %s" % ", ".join(both))
        behind = sorted(set(at_ref) - set(on_disk) - named)
        if behind:
            raise Unrunnable("slices not checked out: this checkout lacks %s, slices of %s that %s holds -- it is "
                             "behind that commit, or it removed them on a branch not yet merged -- so the walk "
                             "never saw them" % (", ".join(behind), brd_key, tree.commit))
        unsettled = sorted((set(at_ref) | set(on_disk)) - named)
        if unsettled:
            raise Unrunnable("unsettled slices: neither --included nor --excluded names %s of %s"
                             % (", ".join(unsettled), brd_key))
    if tree:
        return [name for name in excluded if name in at_ref and name + "/proposal.md" not in tree.files]
    return [name for name in excluded if not _plain_file(os.path.join(folder, name, "proposal.md"))]


def settle(specs, folder, brd_key, ref=None):
    """brd-proposal Phase 2's check, before the walk asks anything: the slices the working tree holds --
    the ones the walk walks -- settled against the ones the commit holds, as record and land settle them,
    so one the commit holds that the working tree lacks cannot run ("slices not checked out:"). Nothing
    is landed or recorded; prints {"commit", "slices"}, the slices being the working tree's."""
    specs, folder = os.path.realpath(specs), os.path.realpath(folder)
    _under(specs, folder)
    on_disk = slices(folder, brd_key)
    commit = _commit_at(specs, ref)
    if commit:
        _settle(folder, RefTree(specs, commit, folder), brd_key, [], on_disk)
    return {"commit": commit, "slices": on_disk}


def _differs(specs, commit, paths):
    """Of the specs-relative paths in {path: blob id at commit}: (those whose working copy is absent or other
    than the commit's, those a filter covers whose working copy cannot be told from it) -- phase-handoff section
    3.2's worktree test: git's own diff for a tracked path, so a CRLF checkout reads as the same content; for an
    untracked one, which diff reads as deleted whatever its bytes, a symlink or a non-file differs, and a file by
    its id."""
    if not paths:
        return set(), set()
    spec = ["./" + path for path in sorted(paths)]
    untracked = set(_z(_git_out(specs, "ls-files", "--others", "-z", "--", *spec)))
    tracked = ["./" + path for path in sorted(paths) if path not in untracked]
    out = set(untracked)
    if tracked:
        out.update(_z(_git_out(specs, "diff", "--name-only", "--relative", "--no-renames", "-z", commit, "--", *tracked)))
    out &= set(paths)
    files = {path for path in out if os.path.isfile(os.path.join(specs, path)) and not os.path.islink(os.path.join(specs, path))}
    # the diff read these with no filter, so for them the index says what git stores, where it can
    covered = _covered(specs, sorted(files))
    held = _held(specs, covered)
    unread = set(covered) - set(held)
    ids = {**{path: held[path] for path in held}, **hash_ids(specs, {path: os.path.join(specs, path)
                                                                    for path in (files & untracked) - set(covered)})}
    return {path for path in out - unread if ids.get(path) != paths[path]}, unread


def render(ids, excluded=(), baseline=None):
    lines = [OPEN]
    for path in sorted(ids):
        flag = " excluded" if BRD_LINK_RE.fullmatch(path) and path.split("/", 1)[0] in excluded else ""
        flag = " baseline" if path == baseline else flag
        lines.append("%s %s%s" % (path, ids[path], flag))
    lines.append(CLOSE)
    return "\n".join(lines) + "\n"


def _lines(text):
    """[(offset, line without its line break)], splitting on LF and CRLF only."""
    out, pos = [], 0
    for raw in text.split("\n"):
        out.append((pos, raw[:-1] if raw.endswith("\r") else raw))
        pos += len(raw) + 1
    return out


def parse(text, umbrella):
    """The record a proposal's text ends with: {"status": "ok" | "no-record" | "unreadable", "entries"
    (path -> (id, excluded, baseline)), "detail", "start" (offset of its first line), "trailing" (whether stamp
    may replace it: it ends the file and nothing an author wrote follows it)}."""
    lines = _lines(text)
    opens = [i for i, (_, line) in enumerate(lines) if line.rstrip() == OPEN]
    if not opens:
        return {"status": "no-record"}
    first = opens[-1]
    start = lines[first][0]
    close = next((i for i in range(first + 1, len(lines)) if lines[i][1].strip() == CLOSE), None)
    if close is None:
        return {"status": "unreadable", "detail": "the record is not closed with '-->'", "start": start,
                "trailing": False}
    if any(line.strip() for _, line in lines[close + 1:]):
        return {"status": "unreadable", "detail": "the record is not the last thing in the file", "start": start,
                "trailing": False}
    entries = {}
    for _, line in lines[first + 1:close]:
        m = LINE_RE.fullmatch(line.rstrip())
        if not m:
            detail = "not a '<path> <id>' line: %r" % line
        elif m.group("path") in entries:
            detail = "a path recorded twice: %s" % m.group("path")
        elif m.group("flag") == "excluded" and not (umbrella and BRD_LINK_RE.fullmatch(m.group("path"))):
            detail = "'excluded' on a line that is not an umbrella's <slice>/brd-link.md: %s" % m.group("path")
        elif m.group("flag") == "baseline" and (umbrella or any(e[2] for e in entries.values())):
            detail = "'baseline' on an umbrella's line, or on a second line: %s" % m.group("path")
        elif m.group("path") == OUTSIDE_TOKEN and m.group("flag") != "baseline":
            detail = "%s on a line not flagged baseline" % OUTSIDE_TOKEN
        else:
            entries[m.group("path")] = (m.group("id"), m.group("flag") == "excluded", m.group("flag") == "baseline")
            continue
        return {"status": "unreadable", "detail": detail, "start": start, "trailing": True}
    return {"status": "ok", "entries": entries, "start": start, "trailing": True}


def _baseline_input(specs, folder, baseline):
    """The --baseline file as a record input, by where it sits: inside the folder by its folder-relative
    path, so a moved folder keeps it; elsewhere under the specs root by its $SPECS_PATH/ path; outside
    the root as <outside> -- a local path has no place in a document a customer receives, and no other
    machine could open it."""
    if not _plain_file(baseline):
        raise Unrunnable("--baseline %s is not a readable file" % baseline)
    where = os.path.abspath(baseline)
    where = os.path.join(os.path.realpath(os.path.dirname(where)), os.path.basename(where))
    real = os.path.realpath(baseline)
    for own in ("proposal.md", "proposal-brief.md"):
        if real == os.path.realpath(os.path.join(folder, own)):
            raise Unrunnable("--baseline %s is this folder's own %s, which this run archives and rewrites -- name "
                             "the archived revision under revisions/ instead" % (baseline, own))
    if os.path.commonpath([folder, where]) == folder:
        return os.path.relpath(where, folder).replace(os.sep, "/"), where
    if os.path.commonpath([specs, where]) == specs:
        return "$SPECS_PATH/" + os.path.relpath(where, specs).replace(os.sep, "/"), where
    return OUTSIDE_TOKEN, real


def _slice_sets(brd_key, excluded, included):
    if excluded and not brd_key:
        raise Unrunnable("--excluded needs --brd-key: only an umbrella excludes slices")
    if included is not None and not brd_key:
        raise Unrunnable("--included needs --brd-key: only an umbrella includes slices")
    if included is not None and not included:
        raise Unrunnable("no slice is included: an umbrella of none has nothing to price")


def record(specs, folder, brd_key, excluded, baseline=None, ref=None, included=None):
    specs, folder = os.path.realpath(specs), os.path.realpath(folder)
    _under(specs, folder)
    if baseline and brd_key:
        raise Unrunnable("--baseline is a slice proposal's: an umbrella reconciles against no prior estimate")
    _slice_sets(brd_key, excluded, included)
    commit, ids = _commit_at(specs, ref), {}
    if commit:
        # the folder's inputs as the commit holds them; the profile and the baseline stay the working tree's
        tree = RefTree(specs, commit, folder)
        if brd_key:
            ids = _ref_umbrella(tree, brd_key, _settle(folder, tree, brd_key, excluded, included))
        else:
            ids = _ref_slice(tree)
        ids = _inputs_only(ids)[0]
        _recordable(ids)
        inputs = {}
        _add_profile(specs, inputs)
    elif brd_key:
        inputs = _inputs_only(umbrella_inputs(specs, folder, brd_key,
                                              _settle(folder, None, brd_key, excluded, included)))[0]
    else:
        inputs = _inputs_only(slice_inputs(specs, folder))[0]
    key = None
    if baseline:
        key, path = _baseline_input(specs, folder, baseline)
        inputs[key] = path
    ids.update(hash_ids(specs, inputs))
    return render(ids, set(excluded), key)


def _contained(home, where):
    """Whether where is home or under it, read both ways a system resolves a '..': lexically, before its
    links (normalised, then resolved), and after its links (resolved as it stands). A path still
    holding '..' shares home's leading parts while naming a file outside it."""
    home = os.path.realpath(home)
    for real in (os.path.realpath(os.path.normpath(where)), os.path.realpath(where)):
        try:
            if os.path.commonpath([home, real]) != home:
                return False
        except ValueError:  # another drive
            return False
    return True


def _landing(home, path):
    """Where a folder-relative path lands under --into; one that would land outside it cannot run. The
    path's parts are the rule (_unsafe); the resolved containment is the backstop."""
    why = _unsafe(path)
    if why:
        raise Unrunnable("%s would land outside --into on some system: %s" % (path, why))
    where = os.path.join(home, *path.split("/"))
    if not _contained(home, where):
        raise Unrunnable("%s would land outside --into" % path)
    return where


def land(specs, folder, brd_key, excluded, ref, into, included=None):
    """Write each input the ref holds to <into>/<its folder-relative path> -- an umbrella's included
    slices' prd.md beside its set, which brd-proposal Phase 6 reads -- and name, relative to the specs
    root, what landed, each working-tree input the ref holds nothing for, each entry the ref holds as
    no regular file at a working-tree input's path or above it, each landed input whose working
    copy is absent or differs, each whose working copy a filter covers and cannot be compared, and each
    entry the ref or the working tree holds where an input would be, whose name no proposal can record on every system (_inputs_only). A specs root that is no git work tree has no other copy: nothing is
    written and nothing named."""
    specs, folder = os.path.realpath(specs), os.path.realpath(folder)
    _under(specs, folder)
    _slice_sets(brd_key, excluded, included)
    commit = _commit_at(specs, ref)
    if not commit:
        return {"commit": None, "landed": [], "not_landed": [], "not_regular": [], "differs": [], "unread": [], "unrecordable": []}
    tree = RefTree(specs, commit, folder)
    if brd_key:
        at_ref = _ref_umbrella(tree, brd_key, _settle(folder, tree, brd_key, excluded, included))
        on_disk = umbrella_inputs(specs, folder, brd_key, [name for name in excluded
                                  if not _plain_file(os.path.join(folder, name, "proposal.md"))])
        for name in included:
            if name + "/prd.md" in tree.files:
                at_ref[name + "/prd.md"] = tree.files[name + "/prd.md"]
            if _plain_file(os.path.join(folder, name, "prd.md")):
                on_disk[name + "/prd.md"] = os.path.join(folder, name, "prd.md")
    else:
        at_ref, on_disk = _ref_slice(tree), slice_inputs(specs, folder)
    on_disk.pop(PROFILE_TOKEN, None)
    at_ref, bad = _inputs_only(at_ref)
    on_disk, bad_on_disk = _inputs_only(on_disk)
    _recordable(at_ref)
    home = os.path.realpath(into)
    landing = {path: _landing(home, path) for path in sorted(at_ref)}
    for path, where in landing.items():
        os.makedirs(os.path.dirname(where), exist_ok=True)
        with open(where, "wb") as fh:
            fh.write(tree.raw(path))
    # an input the working tree holds where the ref holds a symlink or a submodule -- at its path or a
    # folder above it -- is not unlanded: no merge makes the ref hold a file there (section 15.1)
    others = sorted(entry for entry in tree.others
                    if any(path == entry or path.startswith(entry + "/") for path in on_disk))
    covered = {path for path in on_disk for entry in others if path == entry or path.startswith(entry + "/")}
    own = tree.prefix
    differs, unread = _differs(specs, commit, {own + path: oid for path, oid in at_ref.items()})
    return {"commit": commit,
            "landed": sorted(own + path for path in at_ref),
            "not_landed": sorted(own + path for path in on_disk if path not in at_ref and path not in covered),
            "not_regular": [own + entry for entry in others],
            "differs": sorted(differs),
            "unread": sorted(unread),
            "unrecordable": sorted(own + path for path in set(bad) | set(bad_on_disk))}


def _remark(block, excluded):
    """The block with exactly the named slices' brd-link.md lines marked excluded."""
    lines, slices_held, priced, moved = [], set(), set(), set()
    for line in block.split("\n"):
        m = LINE_RE.fullmatch(line.rstrip())
        if m and m.group("path").endswith("/proposal.md") and m.group("path").count("/") == 1:
            priced.add(m.group("path").split("/", 1)[0])
        if m and BRD_LINK_RE.fullmatch(m.group("path")):
            name = m.group("path").split("/", 1)[0]
            lines.append("%s %s%s" % (m.group("path"), m.group("id"), " excluded" if name in excluded else ""))
            slices_held.add(name)
            if (m.group("flag") == "excluded") != (name in excluded):
                moved.add(name)
        else:
            lines.append(line)
    stray = sorted(set(excluded) - slices_held)
    if stray:
        raise Unrunnable("--excluded names a folder that is not a slice this record holds: %s" % ", ".join(stray))
    unpriced = sorted(moved - priced)
    if unpriced:
        raise Unrunnable("--excluded would re-mark a slice the record watches through its own inputs, not a "
                         "proposal: %s -- an unpriced slice's exclusion is fixed when the record is taken" % ", ".join(unpriced))
    return "\n".join(lines)


def _without_record_blocks(text):
    """The text less every record block in it: an OPEN line, the record lines after it, and the CLOSE
    line where one directly follows them -- a damaged block's stray OPEN line included, since an
    unclosed comment hides everything after it from a reader."""
    lines = _lines(text)
    kept, pos, i = [], 0, 0
    while i < len(lines):
        if lines[i][1].rstrip() != OPEN:
            i += 1
            continue
        j = i + 1
        while j < len(lines) and LINE_RE.fullmatch(lines[j][1].rstrip()):
            j += 1
        if j < len(lines) and lines[j][1].strip() == CLOSE:
            j += 1
        kept.append(text[pos:lines[i][0]])
        pos = lines[j][0] if j < len(lines) else len(text)
        i = j
    kept.append(text[pos:])
    return "".join(kept)


def _parse_either(text):
    """stamp does not know whose record it handles: a block valid as a slice's or as an umbrella's."""
    found = parse(text, umbrella=False)
    return found if found["status"] != "unreadable" else parse(text, umbrella=True)


def _write_body(fh, text):
    fh.write(text)


_replace = os.replace


def _write_whole(path, was, text):
    """Writes the text to a temporary file beside the file, and puts that in its place, so what cuts the write off leaves the
    old file or the new one, never a part. Where the file no longer holds `was`, the text this one was made from, somebody has
    edited it since: nothing is written. Nor is anything where the path is a symbolic link, whose file whoever committed the link
    chose."""
    if os.path.islink(path):
        raise Unrunnable("%s is a symbolic link, so nothing is written through it: put the file itself in its place" % path)
    target, tmp = os.path.realpath(path), None
    try:
        if not os.access(target, os.W_OK):  # a file in a folder one may write is replaced all the same
            raise PermissionError(errno.EACCES, os.strerror(errno.EACCES))
        try:
            fd, tmp = tempfile.mkstemp(dir=os.path.dirname(target), prefix=".tmp-proposal-")  # a name no run commits (workflows-core:specs-repo-git section 2.1)
        except OSError as e:
            raise Unrunnable("cannot write beside %s, where its new text is put first: %s" % (path, e.strerror or type(e).__name__))
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            _write_body(fh, text)
            fh.flush()
            os.fsync(fh.fileno())
        shutil.copymode(target, tmp)
        if _read(target) != was:
            raise Unrunnable("%s was changed while it was stamped, and nothing is written: run this again" % path)
        _replace(tmp, target)
        tmp = None
    except OSError as e:
        raise Unrunnable("cannot write %s: %s" % (path, e.strerror or type(e).__name__))
    finally:
        if tmp is not None:
            with contextlib.suppress(OSError):
                os.remove(tmp)


def stamp(proposal, record_file, excluded=None):
    block = _read(record_file)
    own = _parse_either(block)
    if own["status"] != "ok" or own["start"] != 0:
        raise Unrunnable("%s does not hold one record block and nothing else" % record_file)
    block = block.replace("\r\n", "\n").rstrip("\n")
    if excluded is not None:
        block = _remark(block, set(excluded))
    text = _read(proposal)
    newline = "\r\n" if "\r\n" in text else "\n"
    block = block.replace("\n", newline) + newline
    found = _parse_either(text)
    if found["status"] != "no-record" and found["trailing"]:
        new = _without_record_blocks(text[:found["start"]]) + block
    else:
        body = _without_record_blocks(text)
        if body and not body.endswith("\n"):
            body += newline
        new = body + (newline if body else "") + block
    if new != text:
        _write_whole(proposal, text, new)
    return {"written": new != text}


def _blob_at(specs, commit, rel):
    """(blob id, bytes) of the regular file the commit holds at the specs-relative path, or None."""
    listing = _git_out(specs, "ls-tree", "-z", commit, "--", "./" + rel, binary=True)
    for item in listing.split(b"\0"):
        if item:
            mode, kind, oid = item.split(b"\t", 1)[0].decode("ascii").split()
            if kind == "blob" and mode in ("100644", "100755"):
                return oid, _git_out(specs, "cat-file", "blob", oid, binary=True)
    return None


def _landed(specs, proposal, commit):
    """(its path relative to the specs root, blob id, text) of the proposal as the commit holds it, or None where it holds no file there."""
    _under(specs, os.path.dirname(proposal))
    rel = os.path.relpath(proposal, specs).replace(os.sep, "/")
    held = _blob_at(specs, commit, rel)
    if held is None:
        return None
    try:
        return rel, held[0], held[1].decode("utf-8")
    except UnicodeDecodeError:
        raise Unrunnable("%s at %s is not UTF-8 text" % (rel, commit))


DRAFT_RE = re.compile(r"draft:[ \t]+(['\"]?)true\1[ \t]*(?:[ \t]#.*)?", re.IGNORECASE)


def _is_draft(text):
    """Whether the frontmatter the text opens with reads `draft: true`, which a run writes there and takes out once its
    review has ended (proposal-format section 4)."""
    lines = [line.rstrip() for _, line in _lines(text)]
    if lines[0].lstrip("\ufeff") != "---":
        return False
    end = next((n for n in range(1, len(lines)) if lines[n] in ("---", "...")), 0)
    return any(DRAFT_RE.fullmatch(line) for line in lines[1:end])


def _priced_folder(proposal):
    """The folder whose inputs a proposal priced: its own, or, of a revision archived there, the one above revisions/."""
    folder = os.path.dirname(proposal)
    return os.path.dirname(folder) if os.path.basename(folder) == "revisions" else folder


def _working_copy(specs, proposal, rel, oid, text, brd_key, commit):
    """The proposal's working copy against the commit's, by phase-handoff section 3.2's worktree test:
    "same" where it is the commit's; "current" where it differs and its own record reads current at the
    commit -- a re-priced proposal not yet landed, which landing makes the commit's; "unread" where a filter
    covers it, so that whether it differs cannot be told, unless its record differs from the one in the commit's
    text; "other" otherwise."""
    differs, unread = _differs(specs, commit, {rel: oid})
    if not differs and not unread:
        return "same"
    rest = "unread" if unread else "other"
    if _plain_file(proposal):
        try:
            mine = _read(proposal)
            own = _check_text(specs, _priced_folder(proposal), mine, brd_key, commit)
        except UnicodeError:
            return rest
        landed = parse(text, brd_key is not None)
        if own["basis"] == "content" and own["current"] and (
                differs or landed["status"] == "ok" and parse(mine, brd_key is not None)["entries"] != landed["entries"]):
            return "current"
    return rest


def check(specs, proposal, brd_key, ref=None, working_copy=False):
    """With a commit, the record read is the one the commit holds at the proposal's path, as every
    input is -- a proposal no merge carried has none there -- unless working_copy names the proposal a
    run wrote and has not handed off, whose record is its working copy's."""
    specs, proposal = os.path.realpath(specs), os.path.realpath(proposal)
    folder = _priced_folder(proposal)
    commit = _commit_at(specs, ref)
    if not commit or working_copy:
        return _check_text(specs, folder, _read(proposal), brd_key, commit)
    held = _landed(specs, proposal, commit)
    if held is None:
        return {"basis": "none", "reason": "no-record"}
    rel, oid, text = held
    out = _check_text(specs, folder, text, brd_key, commit)
    out["working_copy"] = _working_copy(specs, proposal, rel, oid, text, brd_key, commit)
    return out


def _check_text(specs, folder, text, brd_key, commit):
    found, draft = parse(text, umbrella=brd_key is not None), {"draft": True} if _is_draft(text) else {}
    if found["status"] == "no-record":
        return {"basis": "none", "reason": "no-record", **draft}
    if found["status"] == "unreadable":
        return {"basis": "none", "reason": "unreadable", "detail": found["detail"], **draft}
    _under(specs, folder)
    tree = RefTree(specs, commit, folder) if commit else None
    unpriced = []
    if brd_key:
        flagged = [p.split("/", 1)[0] for p, entry in found["entries"].items() if BRD_LINK_RE.fullmatch(p) and entry[1]]
        unpriced = [name for name in flagged if name + "/proposal.md" not in found["entries"]]
    if tree:
        at_ref = _inputs_only(_ref_umbrella(tree, brd_key, unpriced) if brd_key else _ref_slice(tree))[0]
        _recordable(at_ref)
        inputs = {}
        _add_profile(specs, inputs)
    else:
        at_ref = {}
        inputs = _inputs_only(umbrella_inputs(specs, folder, brd_key, unpriced) if brd_key
                              else slice_inputs(specs, folder))[0]
    unverifiable = []
    for path, entry in found["entries"].items():
        # a line whose path no system can open as one file is never joined into one: it is an input no
        # longer present, so it reads removed
        if not entry[2] or _unsafe(path):
            continue
        # the baseline: compared where this machine holds it; <outside>, or missing here, it is reported
        # rather than counted -- its absence says nothing about whether the reconciliation still holds
        target = None
        if path != OUTSIDE_TOKEN:
            target = os.path.join(specs, path[len("$SPECS_PATH/"):]) if path.startswith("$SPECS_PATH/") else os.path.join(folder, path)
        if target and _plain_file(target):
            inputs[path] = target
        else:
            unverifiable.append(path)
    now = dict(at_ref)
    now.update(hash_ids(specs, inputs))
    then = {path: entry[0] for path, entry in found["entries"].items() if path not in unverifiable}
    changed = sorted(p for p in then if p in now and now[p] != then[p])
    added = sorted(p for p in now if p not in then)
    removed = sorted(p for p in then if p not in now)
    out = {"basis": "content", "current": not (draft or changed or added or removed),
           "changed": changed, "added": added, "removed": removed, **draft}
    if unverifiable:
        out["unverifiable"] = unverifiable
    if brd_key:
        links = {p.split("/", 1)[0]: entry[1] for p, entry in found["entries"].items()
                 if BRD_LINK_RE.fullmatch(p) and not _unsafe(p)}
        out["included"] = sorted(name for name, excluded in links.items() if not excluded)
        out["excluded"] = sorted(name for name, excluded in links.items() if excluded)
        stale, unrecorded, unverified = {}, [], {}
        for name in out["included"]:
            path = os.path.join(folder, name, "proposal.md")
            if tree:
                if name + "/proposal.md" not in tree.files:
                    continue  # its proposal.md is listed as removed already
                own = _check_text(specs, os.path.join(folder, name), tree.text(name + "/proposal.md"), None, commit)
            elif not _plain_file(path):
                continue
            else:
                own = check(specs, path, None)
            if own["basis"] == "none":
                if own.get("draft"):
                    stale[name] = ["draft"]
                else:
                    unrecorded.append(name)
                continue
            if own.get("unverifiable"):
                unverified[name] = own["unverifiable"]
            if not own["current"]:
                stale[name] = (["draft"] * own.get("draft", False) + ["%s changed" % p for p in own["changed"]] + ["%s added" % p for p in own["added"]]
                               + ["%s removed" % p for p in own["removed"]])
        out["stale_slices"] = stale
        out["unrecorded_slices"] = unrecorded
        out["unverifiable_slices"] = unverified
        out["current"] = out["current"] and not stale
    return out


# ---- figures ----

LE = _load("ledger-evidence")  # its _split is the one rule that parts a row into cells (brd-format section 2.3)

WHOLE, TENTH, HUNDREDTH = decimal.Decimal("1"), decimal.Decimal("0.1"), decimal.Decimal("0.01")
# A table is known by its header row: the columns it opens with and, where the roles' columns follow those, the ones it closes with.
TABLES = {
    "baseline": (("Requirement", "Face-value reading", "Hours"), ()),
    "drivers": (("Driver", "What it is", "Evidence", "Packages and hours", "Hours"), ()),
    "hours": (("Package",), ("Expected", "Low", "High")),
    "grades": (("Package", "Confidence", "Band", "Range (hours)", "Reason"), ()),
    "weeks": (("Week", "Packages"), ("Hours",)),
}
SUMS = ("Expected", "Low", "High")
UMBRELLA = {  # an umbrella's own packages and their grades stand as a slice's do
    "slices": (("Slice",), SUMS + ("Hours by grade", "Tier")),
    "hours": TABLES["hours"],
    "grades": TABLES["grades"],
    "deductions": (("Deduction", "From"), SUMS),
    "programme": (("Programme",), SUMS),
    "baselines": (("Slice", "Baseline", "Drivers", "Largest driver"), ()),
}
PROGRAMME = (("Slices", "slices"), ("Own packages", "hours"), ("Less shared work", "deductions"))  # its rows, and the table each adds up
TIERS = ("Indicative", "Grounded", "Architected", "Specified")
BANDS = {"High": (15, 30), "Medium": (20, 40), "Low": (45, 80)}  # proposal-format section 6: each grade's own band, below and above
FLOORS = {"High": (15, 30), "Medium": (15, 30), "Low": (20, 40)}  # the band of the grade one step above, and High's own
TOTAL = "**Total**"
FIGURE = r"(?:0|[1-9][0-9]{0,5})(?:\.[0-9])?"
FIGURE_RE = re.compile("(%s)" % FIGURE)
BAND_RE = re.compile(r"[−-]((?:0|[1-9][0-9]?|100)(?:\.[0-9])?) % / \+((?:0|[1-9][0-9]{0,2})(?:\.[0-9])?) %")
RANGE_RE = re.compile("(%s) [–-] (%s)" % (FIGURE, FIGURE))
FTE_RE = re.compile(r"(%s) \(((?:0|[1-9][0-9]{0,3})\.[0-9]{2}) FTE\)|(0)" % FIGURE)
PARTS_RE = re.compile(r"\[WP#[1-9][0-9]{0,5}\] %s(?:, \[WP#[1-9][0-9]{0,5}\] %s)*" % (FIGURE, FIGURE))
WEEK_RE = re.compile(r"[1-9][0-9]{0,3}")
KEY = r"[A-Z][A-Z0-9_]*(?:-[0-9]+)+"  # workflows-core:addressing section 1
SLICE_RE = re.compile("(%s)(?: .*)?" % KEY)
GRADED_RE = re.compile("(?:(?:High|Medium|Low) %s(?:, (?:High|Medium|Low) %s)*)?" % (FIGURE, FIGURE))
FROM_RE = re.compile(r"(%s)/\[WP#[1-9][0-9]{0,5}\]" % KEY)
DRIVEN_RE = re.compile("(%s)|not known" % FIGURE)
LARGEST_RE = re.compile(r"(%s)/\[ED#[1-9][0-9]{0,5}\] (%s)|none|not known" % (KEY, FIGURE))
ROLE_RE = re.compile(r"\w[\w .&/+-]*")
BOLD_RE = re.compile(r"\*\*(?=\S)([^*]+)(?<=\S)\*\*")
BARE_BAR_RE = re.compile(r"(?<!\\)(?:\\\\)*\|")  # behind no backslash, or behind as many as escape each other: a page ends the cell there
# what a page shows as it stands: a fence, in a list item that opens on its line too; or HTML, to its closing mark or to an empty line
FENCE_RE = re.compile(r" {0,3}((?:(?:[-*+]|[0-9]{1,9}[.)]) {1,4})*)(`{3,}(?=[^`]*$)|~{3,})")
HTML_RE = re.compile(r" {0,3}<(?:(!--)|(pre|script|style|textarea)(?=[\s>]|$)|/?(?:address|article|aside|base|basefont|blockquote|body|caption|center|"
                     r"col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h[1-6]|head|header|hr|html|"
                     r"iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|search|section|summary|table|tbody|td|tfoot|"
                     r"th|thead|title|tr|track|ul)(?=\s|/?>|$))", re.IGNORECASE)
QUOTED_RE = re.compile(r" {0,3}>[> \t]*(?=\|)")
BLOCK_RE = re.compile(r" {0,3}(?:#{1,6}[ \t]|>|[-*+][ \t]|[0-9]{1,9}[.)][ \t]|<|```|~~~)")  # what ends a table with no empty line
TIER_RE = re.compile(r"readiness_tier:[ \t]+(['\"]?)([1-4])(?: · (\w+))?\1[ \t]*(?:[ \t]#.*)?")
DEDUCT_RE = re.compile(r"(\[WP#[1-9][0-9]{0,5}\])=(%s)" % FIGURE)
UNSEEN_RE = re.compile("[\u034f\u115f\u1160\u17b4\u17b5\u180b-\u180d\u180f\u2800\u2d7f\u3164\ufe00-\ufe0f\uffa0\U0001107f\U00013441\U00013442\U00016fe4\U0001bc9d\U000e0100-\U000e01ef]")  # shows nothing, and no category says so
A_FIGURE = "a figure is the digits 0 to 9, six at most before the point and one after it, with no unit, no sign and no separator for thousands"

Figure = collections.namedtuple("Figure", "text value")  # as printed, and what it is worth


class _Unread(Exception):
    """A table, or the tier, is not in its fixed form; the message says where and how."""


class _Missing(_Unread):
    """No table a reader sees has the header, or one that comes near it."""


def _clear(text, most=80):
    """A text of the file as it may be printed: on one line, cut where it is long, each character a reader would not see named."""
    def seen(c):
        kind = unicodedata.category(c)
        return "<U+%04X>" % ord(c) if kind[0] == "C" or kind in ("Zl", "Zp") or kind == "Zs" and c != " " or UNSEEN_RE.match(c) else "'" if c == "`" else c
    return "".join(map(seen, text[:most])) + ("…" if len(text) > most else "")


def _shown(text, most=80):
    return "`%s`" % _clear(text, most)


def _bare(cell):
    """A cell less its padding and its bold marks."""
    return BOLD_RE.sub(r"\1", cell.strip(" \t"))


def _gone(text):
    """Whether a cell, or what follows an id in it, says that the package or the driver is withdrawn, in capitals or not."""
    return text.strip().casefold() == "withdrawn"


def _figure(text):
    return Figure(text, decimal.Decimal(text))


def _num(value):
    """A sum, or a figure rounded already, as figures prints it: one decimal at most, and none where it is 0."""
    text = str(value.quantize(TENTH))
    return text[:-2] if text.endswith(".0") else text


def _half_up(value, step=TENTH):
    """A half goes up, as a reader rounds; round() takes 38.25 to 38.2. A quotient of two figures is worked out to 28 digits, and one
    that is no half differs from the nearest half by far more than the last of them."""
    return value.quantize(step, rounding=decimal.ROUND_HALF_UP)


def _add(values):
    return sum(values, decimal.Decimal(0))


def _like(name):
    return "".join(c for c in name.casefold() if c.isalnum())


def _kind(names, known, near=False):
    """Which of the known tables a header row is, or None; with near, which it comes near to, its letters and digits alone compared."""
    for kind, (head, tail) in known.items():
        fixed, roles = names[:len(head)] + names[len(names) - len(tail):], names[len(head):len(names) - len(tail)]
        if bool(roles) != bool(tail) or len(names) < len(head) + len(tail):
            continue
        if fixed == head + tail and all(ROLE_RE.fullmatch(role) and role == role.upper() and not UNSEEN_RE.search(role) for role in roles) or \
                near and [_like(name) for name in fixed] == [_like(name) for name in head + tail]:
            return kind
    return None


def _header(columns):
    head, tail = columns
    return "`| %s |`" % " | ".join(head + (("<each role, in capitals>",) + tail if tail else ()))


def _hidden_in(lines, start):
    """For each line, what it stands in that a page shows no table of: "a code block", "a comment", "an HTML block", or None."""
    out, ends, inside, depth = [None] * start, None, None, 0

    def closes(mark):
        return lambda line: set(line.strip(" \t")) == {mark[0]} and len(line.strip(" \t")) >= len(mark) and len(line) - len(line.lstrip(" ")) <= depth + 3

    for content, _ in lines[start:]:
        if ends and depth and content.strip() and len(content) - len(content.lstrip(" ")) < depth:
            ends = None  # the list item the fence stands in is over, and the fence with it
        if ends:
            out.append(inside)
            if ends(content):
                ends = None
            continue
        first, inside, depth = content.lstrip(" ")[:1], None, 0
        fence = FENCE_RE.match(content) if first and first in "`~-*+0123456789" else None
        html = HTML_RE.match(content) if first == "<" else None
        if fence:
            inside, ends, depth = "a code block", closes(fence.group(2)), fence.start(2) if fence.group(1) else 0
        elif html and html.group(1):
            inside, ends = "a comment", None if CLOSE in content else lambda line: CLOSE in line
        elif html:
            inside, tag = "an HTML block", html.group(2) and "</%s>" % html.group(2).lower()
            ends = (lambda line: not line.strip(" \t")) if not tag else None if tag in content.lower() else lambda line, tag=tag: tag in line.lower()
        out.append(inside)
    return out


def _tables(lines, start, known):
    """{kind: a _Table in its fixed form, or an _Unread} for each of the known tables, of the lines after the frontmatter."""
    def width(n):  # of the header a line would be: how many columns, none where text stands after the last
        _, cells, rest = LE._split(lines[n][0])
        return 0 if rest.strip(" \t") else len(cells)

    hidden, found, i = _hidden_in(lines, start), [], start
    while i < len(lines):
        if not LE.TABLE_LINE_RE.match(lines[i][0]):
            quoted = QUOTED_RE.match(lines[i][0])
            if quoted:
                found.append((i, tuple(_bare(cell) for cell in LE._split(lines[i][0][quoted.end():])[1]), i + 1, "stands in a quotation"))
            i += 1
            continue
        end = i + 1
        while end < len(lines) and hidden[end] == hidden[i] and LE.TABLE_LINE_RE.match(lines[end][0]):
            end += 1
        # the header is the line over the first separator line of as many columns; without one a page shows no table
        parted = next((n for n in range(i + 1, end) if LE.SEPARATOR_RE.fullmatch(lines[n][0]) and lines[n][0].count("|") - 1 == width(n - 1)), None)
        at = i if parted is None else parted - 1
        names = tuple(_bare(cell) for cell in LE._split(lines[at][0])[1])
        content = lines[i][0].expandtabs(4)
        why = hidden[i] or ("a code block" if len(content) - len(content.lstrip(" ")) >= 4 else None)
        why = "stands in " + why if why else "has no separator line of as many columns under it" if parted is None else None
        found.append((at, names, end, why))
        i = end
    out = {}
    for kind, columns in known.items():
        same = [entry for entry in found if entry[3] is None and _kind(entry[1], known) == kind]
        if len(same) == 1:
            at, names, end, _ = same[0]
            out[kind] = _Table(kind, columns, names, lines, at, end, hidden)
        elif same:
            out[kind] = _Unread("%d tables have the header %s, the first at line %d and line %d: the document is to hold one"
                                % (len(same), _header(columns), same[0][0] + 1, same[1][0] + 1))
        else:
            near = next((entry for entry in found if _kind(entry[1], known, near=True) == kind), None)
            out[kind] = (_Unread if near and not near[3] else _Missing)("no table has the header %s%s" % (_header(columns), "" if near is None else
                "; the one at line %d %s" % (near[0] + 1, near[3] or "comes near it: " + _shown("| %s |" % " | ".join(near[1]), 200))))
    return out


class _Table:
    """A table of the fixed form: its rows and its total row, each (line number, {column: cell}). What is not in the form is
    kept in faults, and settle() raises them all as one _Unread."""

    def __init__(self, kind, columns, names, lines, at, end, hidden):
        head, tail = columns
        self.names, self.roles = names, names[len(head):len(names) - len(tail)]
        self.rows, self.total, self.faults, self.at, self.span = [], None, [], {}, (at + 1, end)
        for role in sorted({role for role in self.roles if self.roles.count(role) > 1}):
            self.faults.append("its header, at line %d, names %s twice" % (at + 1, role))
        for n in range(at + 2, end):
            _, cells, rest = LE._split(lines[n][0])
            if rest.strip(" \t"):
                self.faults.append("the row at line %d does not end with a space and a |" % (n + 1))
            elif len(cells) != len(names):
                self.faults.append("the row at line %d has %d cell%s where the header has %d%s" % (
                    n + 1, len(cells), "" if len(cells) == 1 else "s", len(names),
                    ", each between two | with a space on either side of it" if len(cells) < len(names) else ""))
            elif any(BARE_BAR_RE.search(cell) for cell in cells):
                self.faults.append("the row at line %d has a | inside a cell with no backslash before it, which a page takes for the cell's end" % (n + 1))
            elif self.total:
                self.faults.append("line %d stands under the total row, which is the last" % (n + 1))
            elif cells[0].strip(" \t") == TOTAL:
                self.total = (n + 1, dict(zip(names, cells)))
            else:
                self.rows.append((n + 1, dict(zip(names, cells))))
        if end < len(lines) and hidden[end] is None and "|" in lines[end][0] and not BLOCK_RE.match(lines[end][0]):
            self.faults.append("the row at line %d does not open with a |" % (end + 1))  # a page shows it as a row all the same
        if not self.faults and not (self.rows or kind == "drivers"):
            self.faults.append("the table at line %d has no row above its total" % (at + 1))

    def settle(self):
        if not self.faults and self.total is None:
            self.faults.append("the table at line %d ends at line %d, and no row of it opens with `%s`, as its total row does" % (self.span + (TOTAL,)))
        if self.faults:
            raise _Unread("; ".join(self.faults[:3]) + ("; and %d more" % (len(self.faults) - 3) if len(self.faults) > 3 else ""))

    def cell(self, row, column, pattern, form):
        """The match of a cell with the form its column takes, or None and a fault."""
        text = _bare(row[1][column])
        m = pattern.fullmatch(text)
        if m is None:
            self.faults.append("the %s cell at line %d %s; %s" % (column, row[0], "reads " + _shown(text) if text else "is empty", form))
        return m

    def figure(self, row, column):
        m = self.cell(row, column, FIGURE_RE, A_FIGURE)
        return m and _figure(m.group(1))

    def figures(self, row):
        """{column: figure} of the roles, Expected, Low and High."""
        return {column: self.figure(row, column) for column in self.roles + SUMS}

    def empty(self, row, columns, why):
        for column in columns:
            text = _bare(row[1][column])
            if text:
                self.faults.append("the %s cell at line %d reads %s, and %s" % (column, row[0], _shown(text), why))

    def named(self, row, kind):
        """(the [WP#n] or [ED#n] a row opens with, whether it reads Withdrawn); None and a fault where it opens with none."""
        m = self.first(row, re.compile(r"(\[%s#[1-9][0-9]{0,5}\])(?: (.*))?" % kind), "a `[%s#n]`" % kind)
        return m and (m.group(1), _gone(m.group(2) or ""))

    def first(self, row, pattern, form):
        """The match of a row's first cell with what a row of the table opens with, its first group once in the table; None and a fault otherwise."""
        text = _bare(row[1][self.names[0]])
        m = pattern.fullmatch(text)
        if m is None:
            self.faults.append("the row at line %d opens neither with %s nor with `%s`: its first cell %s"
                               % (row[0], form, TOTAL, "reads " + _shown(text) if text else "is empty"))
        return m if m and self.once(row, m.group(1)) else None

    def once(self, row, name, word=""):
        if name in self.at:
            self.faults.append("%s%s stands twice, at lines %d and %d" % (word, _clear(name), self.at[name], row[0]))
            return None
        self.at[name] = row[0]
        return name


def _read_baseline(table):
    """([the hours of each row], the total)"""
    rows = [table.figure(row, "Hours") for row in table.rows]
    total = table.total and table.figure(table.total, "Hours")
    table.settle()
    return rows, total


def _read_drivers(table):
    """({[ED#n]: ({[WP#n]: hours}, the row's hours), or None where the driver is withdrawn}, the total)"""
    rows = {}
    for row in table.rows:
        name = table.named(row, "ED")
        if name and name[1]:
            table.empty(row, ("Packages and hours", "Hours"), "the driver is withdrawn")
            rows[name[0]] = None
        elif name and not any(_bare(row[1][column]) for column in ("Packages and hours", "Hours")):
            table.faults.append("the row at line %d has no figure; a driver that is gone reads `%s Withdrawn` and nothing more, its cause under What it is" % (row[0], name[0]))
        elif name:
            m, parts = table.cell(row, "Packages and hours", PARTS_RE, "it is written `[WP#2] 18, [WP#4] 4`, and " + A_FIGURE), {}
            for part in m.group().split(", ") if m else ():
                package, hours = part.split(" ")
                if package in parts:
                    table.faults.append("the Packages and hours cell at line %d names %s twice" % (row[0], package))
                parts[package] = _figure(hours)
            rows[name[0]] = (parts, table.figure(row, "Hours"))
    if table.total:
        table.empty(table.total, ("Packages and hours",), "a total row gives the hours alone")
    total = table.total and table.figure(table.total, "Hours")
    table.settle()
    return rows, total


def _read_hours(table):
    """({[WP#n]: {column: figure}, or None where the package is withdrawn}, the total row's {column: figure})"""
    rows, columns = {}, table.names[1:]
    for row in table.rows:
        name = table.named(row, "WP")
        if name and name[1]:
            table.empty(row, columns, "the row of %s says it is Withdrawn" % name[0])
            rows[name[0]] = None
        elif name and not any(_bare(row[1][column]) for column in columns):
            table.faults.append("the row at line %d has no figure; a package that is gone reads `%s Withdrawn` and nothing more, its cause in the grades table"
                                % (row[0], name[0]))
        elif name:
            rows[name[0]] = {column: table.figure(row, column) for column in columns}
    total = table.total and {column: table.figure(table.total, column) for column in columns}
    table.settle()
    return rows, total


def _read_grades(table):
    """({[WP#n]: (its grade, its band's two sides, its range's two ends), or None where the package is withdrawn}, the total range)"""
    def ends(row):
        m = table.cell(row, "Range (hours)", RANGE_RE, "a range is written `30.4 – 53.2`, and " + A_FIGURE)
        return m and (_figure(m.group(1)), _figure(m.group(2)))

    rows = {}
    for row in table.rows:
        name = table.named(row, "WP")
        grade = _bare(row[1]["Confidence"])
        if name and _gone(grade):
            table.empty(row, ("Band", "Range (hours)"), "%s is withdrawn" % name[0])
            rows[name[0]] = None
        elif name:
            table.cell(row, "Confidence", re.compile("|".join(BANDS)), "a grade is High, Medium or Low, or the cell says Withdrawn")
            m = table.cell(row, "Band", BAND_RE, "a band is written `−20 % / +40 %`, and takes off no more than the whole")
            band = m and (decimal.Decimal(m.group(1)), decimal.Decimal(m.group(2)))
            if band and band[0] > 100:
                table.faults.append("the Band cell at line %d takes off more than the whole" % row[0])
            rows[name[0]] = (grade, band, ends(row))
    if table.total:
        table.empty(table.total, ("Confidence", "Band"), "no total has a grade or a band")
    total = table.total and ends(table.total)
    table.settle()
    return rows, total


def _read_weeks(table):
    """({week: ({role: (hours, FTE or None)}, the row's hours)}, the total row's {column: figure})"""
    rows = {}
    for row in table.rows:
        m = table.cell(row, "Week", WEEK_RE, "a week is its number alone")
        week = m and table.once(row, m.group(), "week ")
        roles = {}
        for role in table.roles:
            m = table.cell(row, role, FTE_RE, "a role's cell is written `20 (0.67 FTE)`, or `0` where it has no hours in the week, and " + A_FIGURE)
            roles[role] = m and ((_figure(m.group(1)), _figure(m.group(2))) if m.group(1) else (_figure("0"), None))
        rows[week] = (roles, table.figure(row, "Hours"))
    total = table.total and {column: table.figure(table.total, column) for column in table.roles + ("Hours",)}
    table.settle()
    return rows, total


def _read_slices(table):
    """({the slice's key: ({column: figure}, its hours by grade as printed, the same as {grade: hours}, its tier)}, the total row's the same)"""
    def line(row):
        m, grades = table.cell(row, "Hours by grade", GRADED_RE, "it is written `High 45, Medium 75`, and " + A_FIGURE), {}
        for part in m.group().split(", ") if m and m.group() else ():
            grade, hours = part.split(" ")
            if grade in grades:
                table.faults.append("the Hours by grade cell at line %d names %s twice" % (row[0], grade))
            grades[grade] = decimal.Decimal(hours)
        tier = table.cell(row, "Tier", re.compile("[1-4]"), "a tier is 1, 2, 3 or 4")
        return table.figures(row), m and m.group(), grades, tier and int(tier.group())

    rows = {}
    for row in table.rows:
        m = table.first(row, SLICE_RE, "a slice's key, such as `ACME-9-01`,")
        if m:
            rows[m.group(1)] = line(row)
    total = table.total and line(table.total)
    table.settle()
    return rows, total


def _read_deductions(table):
    """({the words of the row's first cell: ({column: figure}, its From as printed, the key in that)}, the total row's {column: figure})"""
    rows = {}
    for row in table.rows:
        name = table.first(row, re.compile("(.+)"), "the words of what is shared")
        m = table.cell(row, "From", FROM_RE, "it is written `<the slice's key>/[WP#n]`")
        if name:
            rows[name.group(1)] = (table.figures(row), m and m.group(), m and m.group(1))
    total = table.total and table.figures(table.total)
    table.settle()
    return rows, total


def _read_programme(table):
    """([the {column: figure} of each of its three rows], the total row's)"""
    names = [_bare(row[1]["Programme"]) for row in table.rows]
    if names != [name for name, _ in PROGRAMME]:
        table.faults.append("the rows above its total open with %s; they are to be %s, in that order" % (
            ", ".join(map(_shown, names[:4])) or "nothing", ", ".join("`%s`" % name for name, _ in PROGRAMME)))
    rows = [table.figures(row) for row in table.rows]
    total = table.total and table.figures(table.total)
    table.settle()
    return rows, total


def _read_baselines(table):
    """({the slice's key: (its baseline, its drivers' total or None, its Largest driver as printed, the key and the hours in that)}, the total)"""
    rows = {}
    for row in table.rows:
        key, baseline = table.first(row, SLICE_RE, "a slice's key, such as `ACME-9-01`,"), table.figure(row, "Baseline")
        given = table.cell(row, "Drivers", DRIVEN_RE, "it is `not known` at tier 1, and else " + A_FIGURE)
        most = table.cell(row, "Largest driver", LARGEST_RE, "it is written `<the slice's key>/[ED#n] <hours>`, or `none` or `not known`")
        if key and given and most:
            rows[key.group(1)] = (baseline, given.group(1) and _figure(given.group(1)), most.group(), most.group(1), most.group(2) and _figure(most.group(2)))
    if table.total:
        table.empty(table.total, ("Drivers", "Largest driver"), "a total row gives the baselines alone")
    total = table.total and table.figure(table.total, "Baseline")
    table.settle()
    return rows, total


READERS = {"baseline": _read_baseline, "drivers": _read_drivers, "hours": _read_hours, "grades": _read_grades, "weeks": _read_weeks,
           "slices": _read_slices, "deductions": _read_deductions, "programme": _read_programme, "baselines": _read_baselines}


def _tier(lines):
    """(the frontmatter's readiness_tier or an _Unread, the index of the first line after the frontmatter)"""
    if not lines or lines[0][0].lstrip("\ufeff").rstrip() != "---":
        return _Unread("the file opens with no frontmatter, whose readiness_tier says the tier"), 0
    end = next((n for n in range(1, len(lines)) if lines[n][0].rstrip() in ("---", "...")), None)
    if end is None:
        return _Unread("the frontmatter opens with --- and never closes, so its readiness_tier is not read"), 0
    held = [content for content, _ in lines[1:end] if re.match(r"readiness_tier[ \t]*:", content)]
    if len(held) != 1:
        return _Unread("the frontmatter holds %s readiness_tier" % ("%d lines of" % len(held) if held else "no")), end + 1
    m = TIER_RE.fullmatch(held[0])
    if m is None or m.group(3) not in (None, TIERS[int(m.group(2)) - 1]):
        return _Unread("the frontmatter reads %s; it is written `readiness_tier: <n> · <name>`, one of %s"
                       % (_shown(held[0]), ", ".join("%d · %s" % pair for pair in enumerate(TIERS, 1)))), end + 1
    return int(m.group(2)), end + 1


class _Check:
    """What the tables that could be read add up to, against what they print; each disagreement goes into mismatches."""

    def __init__(self):
        self.mismatches, self.deviations = [], []
        self.mended = set()  # the tables of which a figure is told as a slice's own proposal has it, and is added up as told
        self.short = set()  # (table, row) of each row whose own sum says nothing: a role has no column, or no figure says which is wrong
        self.open = set()  # the tables with a row of the latter kind: what their columns ought to add to is not known

    def off(self, table, row, column, printed, computed, what):
        self.mismatches.append({"table": table, "row": _clear(row), "column": column, "printed": printed, "computed": computed, "what": what})

    def total(self, table, column, printed, above, what="the figures above it add to %s"):
        value = _add(figure.value for figure in above)
        if printed.value != value and table not in self.open:
            self.off(table, "Total", column, printed.text, _num(value), what % _num(value) + self.once_right(table))

    def once_right(self, table):
        return ", once they are put right" if table in self.mended else ""

    def baseline(self, rows, total):
        self.total("baseline", "Hours", total, rows)

    def hours(self, rows, total, roles, table="hours"):
        live = {name: row for name, row in rows.items() if row}
        for name, row in live.items():
            value = _add(row[role].value for role in roles)
            if row["Expected"].value != value and (table, name) not in self.short:
                self.off(table, name, "Expected", row["Expected"].text, _num(value), "the hours of its roles add to %s" % _num(value))
        for column in roles + SUMS:
            self.total(table, column, total[column], [row[column] for row in live.values()])

    def order(self, table, name, row, column):
        """That a Low is not above its Expected, or a High below it, where no band says what it ought to be."""
        value, expected = row[column].value, row["Expected"]
        if (table, name) not in self.short and (value > expected.value if column == "Low" else value < expected.value):
            self.off(table, name, column, row[column].text, None, "it is %s the Expected hours, %s" % ("above" if column == "Low" else "below", expected.text))

    def drivers(self, rows, total, tier, packages):
        live, given = {name: row for name, row in rows.items() if row}, {}
        for name, (parts, hours) in live.items():
            value = _add(part.value for part in parts.values())
            if hours.value != value:
                self.off("drivers", name, "Hours", hours.text, _num(value), "its hours in the packages add to %s" % _num(value))
            for package, part in parts.items():
                given.setdefault(package, []).append(part.value)
                if packages is not None and not packages.get(package):
                    self.off("drivers", name, "Packages and hours", "%s %s" % (package, part.text), None,
                             "%s is withdrawn" % package if package in packages else "the hours table holds no package %s" % package)
        for package, values in given.items():
            if packages is not None and packages.get(package) and _add(values) > packages[package]["Expected"].value:
                self.off("drivers", package, "Packages and hours", _num(_add(values)), None, "the drivers put %s hours into %s, which holds %s"
                         % (_num(_add(values)), package, _num(packages[package]["Expected"].value)))
        self.total("drivers", "Hours", total, [hours for _, hours in live.values()])
        if tier == 1:
            self.off("drivers", "Total", "Hours", total.text, None, "at tier 1 no driver is known, and the document prints a table of them")

    def grades(self, rows, total):
        for name, row in rows.items():
            for side, band, usual, least in zip(("low", "high"), row[1], BANDS[row[0]], FLOORS[row[0]]) if row else ():
                if band != usual:
                    self.deviations.append({"row": name, "grade": row[0], "side": side, "band": _num(band), "default": str(usual),
                                            "narrower_than_allowed": band < least})
        for end, word in enumerate(("low", "high")):
            self.total("grades", "Range (hours)", total[end], [row[2][end] for row in rows.values() if row], "the %s ends above it add to %%s" % word)

    def ranges(self, hours, grades):
        """Each package of the one table against the other's: that both hold it, and that its Low and High follow from its band."""
        for name in dict.fromkeys([*(hours or ()), *(grades or ())]):
            row, graded = (hours or {}).get(name), (grades or {}).get(name)
            if hours is not None and grades is not None:
                if name not in grades:
                    self.off("grades", name, "Package", None, None, "the hours table holds it, and this table does not")
                elif name not in hours:
                    self.off("hours", name, "Package", None, None, "the grades table holds it, and this table does not")
                elif (row is None) != (graded is None):
                    self.off("grades", name, "Confidence", graded[0] if graded else "Withdrawn", None,
                             "it is withdrawn in the %s table alone" % ("grades" if row else "hours"))
            for end, column in enumerate(("Low", "High")) if row else ():
                if graded is None:
                    self.order("hours", name, row, column)
                    continue
                exact = row["Expected"].value * (100 + (graded[1][end] if end else -graded[1][end])) / 100
                says = "%s hours at %s%s %% give " % (row["Expected"].text, "+" if end else "−", _num(graded[1][end]))
                # each at the precision it is printed in: an earlier release printed whole hours
                right = [figure.value == _half_up(exact, TENTH if "." in figure.text else WHOLE) for figure in (graded[2][end], row[column])]
                tenth = _num(_half_up(exact))
                if not right[0]:
                    printed = graded[2][end].text
                    value = tenth if "." in printed else _num(_half_up(exact, WHOLE))
                    self.off("grades", name, "Range (hours)", printed, value, says + value)
                if graded[2][end].value != row[column].value:
                    if row[column].value != _half_up(exact):
                        self.off("hours", name, column, row[column].text, tenth, says + tenth + ", and the grades table prints " + graded[2][end].text)
                    elif right[0]:
                        self.off("grades", name, "Range (hours)", graded[2][end].text, tenth, says + tenth + ", as the hours table prints")

    def weeks(self, rows, total, roles, packages, week):
        for name, (cells, hours) in rows.items():
            value = _add(cell[0].value for cell in cells.values())
            if hours.value != value:
                self.off("weeks", name, "Hours", hours.text, _num(value), "the hours of its roles add to %s" % _num(value))
            for role, (figure, fte) in cells.items() if week else ():
                value = _half_up(figure.value / week, HUNDREDTH)
                if fte and fte.value != value:
                    self.off("weeks", name, role, fte.text, str(value), "%s hours in a week of %s are %s FTE" % (figure.text, week, value))
        apart = False
        for role in roles:
            above = [cells[role][0] for cells, _ in rows.values()]
            given = _add(figure.value for figure in above)
            held = given if packages is None else _add(row[role].value for row in packages.values() if row)
            if given == held:
                self.total("weeks", role, total[role], above)
            else:  # which week is wrong no figure says, and a total row that is right must not follow it
                apart = True
                self.off("weeks", "Total", role, total[role].text, None, "the weeks give %s %s hours, and the hours table %s" % (role, _num(given), _num(held)))
        if not apart:
            self.total("weeks", "Hours", total["Hours"], [hours for _, hours in rows.values()])

    def slices(self, rows, total, roles, tier):
        self.hours({key: row[0] for key, row in rows.items()}, total[0], roles, "slices")
        apart, graded = False, {}
        for key, (row, printed, grades, _) in rows.items():
            for column in ("Low", "High"):
                self.order("slices", key, row, column)
            value = _add(grades.values())
            if value != row["Expected"].value:
                apart = True
                self.off("slices", key, "Hours by grade", printed, None, "its grades add to %s hours, and the line is %s" % (_num(value), row["Expected"].text))
            for grade, hours in grades.items():
                graded[grade] = graded.get(grade, 0) + hours
        if not apart and any(total[2].get(grade, 0) != graded.get(grade, 0) for grade in BANDS):  # a line that is wrong is put right first
            value = ", ".join("%s %s" % (grade, _num(graded[grade])) for grade in BANDS if grade in graded)
            self.off("slices", "Total", "Hours by grade", total[1], value, "the lines above it add to %s" % value + self.once_right("slices"))
        lowest = min(row[3] for row in rows.values())
        for table, row, column, printed in (("slices", "Total", "Tier", total[3]), ("tier", "frontmatter", "readiness_tier", tier)):
            if printed not in (None, lowest):
                self.off(table, row, column, str(printed), str(lowest), "the lowest tier of the lines is %d" % lowest)

    def deductions(self, rows, total, roles, lines):
        self.hours({name: row[0] for name, row in rows.items()}, total, roles, "deductions")
        taken = {}
        for name, (row, printed, key) in rows.items():
            for column in ("Low", "High"):
                self.order("deductions", name, row, column)
            if lines is not None and key not in lines:
                self.off("deductions", name, "From", printed, None, "the slices table holds no %s" % key)
            taken[key] = taken.get(key, 0) + row["Expected"].value
        for key, hours in taken.items():
            if lines is not None and key in lines and hours > lines[key][0]["Expected"].value:
                self.off("deductions", key, "Expected", _num(hours), None, "%s hours come off %s, whose line is %s" % (_num(hours), key, lines[key][0]["Expected"].text))

    def programme(self, rows, total, columns, above):
        """above: {table: the rows a row of the programme adds up, [] where the document has no such table}, less those that could not be read."""
        for (name, table), row in zip(PROGRAMME, rows):
            for column in columns if table in above and table not in self.open else ():
                value = _add(line[column].value for line in above[table])
                if row[column].value != value:
                    # with no table of what comes off, whether the hours or the table are missing no figure says
                    self.off("programme", name, column, row[column].text, _num(value) if above[table] else None,
                             "the rows of the %s table add to %s" % (table, _num(value)) + self.once_right(table) if above[table] else
                             "hours come off, and no table has the header " + _header(UMBRELLA[table]))
        for column in columns:
            slices_in, own, less = (row[column] for row in rows)
            value = slices_in.value + own.value - less.value
            if total[column].value != value:
                self.off("programme", "Total", column, total[column].text, None if value < 0 else _num(value),
                         "%s and %s less %s are %s" % (slices_in.text, own.text, less.text, _num(value)))

    def held(self, table, name, row, own):
        """The figures of a row as its slice's proposal gives them, {column: hours} in own; each that the row prints otherwise is named."""
        own = {**dict.fromkeys(row, decimal.Decimal(0)), **own}
        for column, value in own.items():
            if column not in row and value:
                self.short.add((table, name))
                self.off(table, name, column, None, _num(value), "its slice's proposal gives %s, and this table has no such column" % _num(value))
            elif column in row:
                self.held_text(table, name, column, row[column].text, _num(value), same=row[column].value == value)
        return {column: Figure(_num(own[column]), own[column]) for column in row}

    def held_text(self, table, name, column, printed, own, same=False):
        if printed != own and not same:
            self.mended.add(table)
            self.off(table, name, column, printed, own, "its slice's proposal gives %s" % own)

    def baselines(self, rows, total, lines):
        for key, (_, drivers, printed, whose, most) in rows.items():
            says = None
            if (drivers is None) != (printed == "not known"):
                says = "the Drivers cell says %s" % (drivers.text if drivers else "not known")
            elif whose and whose != key:
                says = "it is a driver of another slice"
            elif drivers and (most.value > drivers.value if most else drivers.value > 0):
                says = "all its drivers are %s hours" % drivers.text
            if says:
                self.off("baselines", key, "Largest driver", printed, None, says)
        for key in dict.fromkeys([*lines, *rows]) if lines is not None else ():
            if (key in lines) != (key in rows):
                self.off("baselines" if key in lines else "slices", key, "Slice", None, None,
                         "the %s table holds it, and this table does not" % ("slices" if key in lines else "baselines"))
        self.total("baselines", "Baseline", total, [row[0] for row in rows.values()])


def _asked_off(options):
    """[([WP#n], hours)] for the --deduct options."""
    out = []
    for option in options:
        m = DEDUCT_RE.fullmatch(option)
        if m is None:
            raise Unrunnable("--deduct %s is not '[WP#n]=<hours>'; %s" % (_shown(option), A_FIGURE))
        out.append((m.group(1), decimal.Decimal(m.group(2))))
    return out


def _deductions(asked, packages, roles):
    """What the hours that come off each package are by role, Low and High: in the package's own proportion, each to one decimal,
    the role with the most hours in it taking what the rounding leaves."""
    taken, out = {}, []
    for name, hours in asked:
        if not packages.get(name):
            raise Unrunnable("--deduct: %s" % ("%s is withdrawn, and holds no hours" % name if name in packages else "the hours table holds no package %s" % name))
        if not hours:
            raise Unrunnable("--deduct: 0 hours would come off %s, which takes nothing off" % name)
        row, taken[name] = packages[name], taken.get(name, 0) + hours
        if taken[name] > row["Expected"].value:
            raise Unrunnable("--deduct: %s holds %s hours, and %s would come off it" % (name, _num(row["Expected"].value), _num(taken[name])))
        part = {column: _half_up(hours * row[column].value / row["Expected"].value) for column in roles + ("Low", "High")}
        most = max(roles, key=lambda role: row[role].value)  # the first of equals
        part[most] = hours - _add(part[role] for role in roles if role != most)
        if part[most] < 0:
            raise Unrunnable("--deduct: %s hours are too few to divide over the roles of %s to one decimal" % (_num(hours), name))
        out.append({"from": name, "roles": {role: _num(part[role]) for role in roles}, "expected": _num(hours),
                    "low": _num(part["Low"]), "high": _num(part["High"])})
    return out


def figures(proposal, specs=None, ref=None, hours_per_week=None, deduct=(), umbrella=False, slices_in=None):
    """What the tables of a proposal, a slice's or an umbrella's, add up to, and every figure in them that disagrees (proposal-format
    sections 4.1 and 14); with slices_in, the folder that holds the slices' folders, also each that is not what a slice's own proposal gives."""
    asked, week, commit = _asked_off(deduct), None, None
    if hours_per_week is not None:
        if not re.fullmatch(r"[0-9]{1,3}(?:\.[0-9]{1,2})?", hours_per_week) or not decimal.Decimal(hours_per_week):
            raise Unrunnable("--hours-per-week %s is not a number of hours above 0" % _shown(hours_per_week))
        week = decimal.Decimal(hours_per_week)
    if umbrella and (asked or week):
        raise Unrunnable("--umbrella takes no %s: %s" % (("--deduct", "what comes off a package is worked out on its slice's proposal") if asked
                                                         else ("--hours-per-week", "no table of an umbrella's weeks is read")))
    if slices_in is not None and not umbrella:
        raise Unrunnable("--slices needs --umbrella: only an umbrella has slices to be held to")
    if ref is not None and specs is None:
        raise Unrunnable("--ref needs --specs: the root of the repository whose commit it names")
    if ref is not None:
        specs, proposal = os.path.realpath(specs), os.path.realpath(proposal)
        commit = _commit_at(specs, ref)
    held = _landed(specs, proposal, commit) if commit else (None, None, _read(proposal))
    if held is None:
        why = "the commit %s holds no file at the proposal's path" % commit
        if asked:
            raise Unrunnable("--deduct: " + why)
        return {**_nothing(), "unread": [{"table": "proposal", "why": why}]}
    out, found, tier, tables, read = _added_up(held[2], umbrella)
    if umbrella:
        if slices_in is not None:
            _hold(found, read, held[2], slices_in)
        _umbrella_figures(out, found, tier, tables, read, slices_in is not None)
    else:
        _slice_figures(out, found, tier, tables, read, week, asked)
    out.update(mismatches=found.mismatches, deviations=found.deviations)
    return out


def _nothing():
    out = {"readable": False, "unread": [], "mismatches": [], "deviations": []}
    out.update(dict.fromkeys(("tier", "roles", "expected", "low", "high", "by_grade", "baseline", "drivers", "largest_driver")))
    return out


def _added_up(text, umbrella=False):
    """(what figures prints, so far what could not be read and the tier; a _Check; the tier; the tables; what each was read as)"""
    out, lines = _nothing(), LE._lines(text)
    tier, start = _tier(lines)
    tables = _tables(lines, start, UMBRELLA if umbrella else TABLES)
    # what the document may do without: at tier 1 no driver is known, and of an umbrella nothing need come off
    for kind in [kind for kind in ("drivers", "deductions") if isinstance(tables.get(kind), _Missing) and (kind == "deductions" or tier == 1)]:
        del tables[kind]
    if isinstance(tier, _Unread):
        out["unread"].append({"table": "tier", "why": str(tier)})
        tier = None
    read = _read_tables(tables, out["unread"])
    out["readable"] = all(entry["table"] in ("weeks", "deductions") for entry in out["unread"])
    out["tier"] = tier
    return out, _Check(), tier, tables, read


def _is_blob(raw, oid):
    """Whether git gives a file of these bytes that id, checked out with the line ends of Windows or not."""
    kind = hashlib.sha1 if len(oid) == 40 else hashlib.sha256
    return oid in [kind(b"blob %d\0" % len(held) + held).hexdigest() for held in (raw, raw.replace(b"\r\n", b"\n"))]


def _own(folder, name, oid):
    """(what figures prints of a slice's proposal, its packages, its roles), or why no line can be held to it, in words. oid: the id the
    umbrella's record holds for that proposal, so that a line is held to the revision the umbrella was priced from and to no other."""
    path = os.path.join(folder, name, "proposal.md")
    if not _plain_file(path):
        return "its folder, %s, holds no proposal.md" % _clear(name)
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as e:
        return "its proposal.md cannot be read: %s" % (e.strerror or type(e).__name__)
    if oid is None:
        return "the umbrella's record names no proposal of it"
    if not _is_blob(raw, oid):
        return "its proposal.md is another revision than the one the umbrella's record names"
    try:
        out, found, tier, tables, read = _added_up(raw.decode("utf-8"))
    except UnicodeDecodeError:
        return "its proposal.md is not UTF-8 text"
    if not out["readable"]:
        return "in its proposal.md these cannot be read: %s" % ", ".join(entry["table"] for entry in out["unread"] if entry["table"] != "weeks")
    _slice_figures(out, found, tier, tables, read, None, ())
    if found.mismatches:
        return "in its proposal.md a figure in it disagrees with the others"
    return out, read["hours"][0], tables["hours"].roles


def _hold(found, read, text, folder):
    """Holds an umbrella's lines, its baselines and what comes off to the slices' own proposals under the folder, for the slices its record
    includes, and puts what those give in the place of what it prints: the sums above are then told from the right figures, at once."""
    record = parse(text, umbrella=True)
    if record["status"] != "ok":
        raise Unrunnable("--slices needs the record the umbrella ends with, which says what slices it includes: %s"
                         % (record.get("detail") or "it ends with none"))
    folders, nameless = {}, False
    for path, entry in sorted(record["entries"].items()):
        if BRD_LINK_RE.fullmatch(path) and not entry[1]:
            name, key = path.split("/", 1)[0], None
            with contextlib.suppress(Unrunnable):
                key = None if _unsafe(path) else _parent_in(_read(os.path.join(folder, name, "brd-link.md")), LINK_KEY_RE)
            if key:
                folders.setdefault(key, []).append(name)
            else:
                nameless = True
                found.off("slices", name, "Slice", None, None, "the record includes this folder, and no brd-link.md in it says a key")
    lines, bases, off = (read.get(kind, (None,))[0] for kind in ("slices", "baselines", "deductions"))
    for key in dict.fromkeys([*folders, *(lines or ()), *(bases or ())]):
        for table, rows in (("slices", lines), ("baselines", bases)):
            if rows is not None and (key in rows) != (key in folders) and not (nameless and key in rows):
                found.off(table, key, "Slice", key if key in rows else None, None,
                          "the record includes no such slice" if key in rows else "the record includes it, and this table does not hold it")
    for key, names in folders.items():
        own = ("two folders the record includes have this key: %s" % " and ".join(map(_clear, names)) if len(names) > 1
               else _own(folder, names[0], record["entries"].get(names[0] + "/proposal.md", (None,))[0]))
        if isinstance(own, str):
            found.off("slices", key, "Slice", key if lines and key in lines else None, None, own)
            continue
        got, packages, roles = own
        if lines and key in lines:
            row, printed, grades, tier = lines[key]
            right = {part.split(" ")[0]: decimal.Decimal(part.split(" ")[1]) for part in got["by_grade"].split(", ") if part}
            row = found.held("slices", key, row, {**{role: decimal.Decimal(got["roles"][role]) for role in roles},
                                                  **{column: decimal.Decimal(got[column.lower()]) for column in SUMS}})
            found.held_text("slices", key, "Hours by grade", printed, got["by_grade"], same=all(grades.get(g, 0) == right.get(g, 0) for g in BANDS))
            found.held_text("slices", key, "Tier", str(tier), str(got["tier"]))
            lines[key] = (row, got["by_grade"], right, got["tier"])
        if bases and key in bases:
            baseline, drivers, printed, whose, most = bases[key]
            baseline = found.held("baselines", key, {"Baseline": baseline}, {"Baseline": decimal.Decimal(got["baseline"])})["Baseline"]
            known, largest = got["drivers"] is not None, got["largest_driver"]
            found.held_text("baselines", key, "Drivers", drivers.text if drivers else "not known", got["drivers"] if known else "not known",
                            same=drivers is not None and known and drivers.value == decimal.Decimal(got["drivers"]))
            named = largest and "%s/%s %s" % (key, largest["id"], largest["hours"])
            told = "not known" if not known else "none" if got["drivers"] == "0" else named
            same = most is not None and largest is not None and printed.split(" ")[0] == named.split(" ")[0] and most.value == decimal.Decimal(largest["hours"])
            found.held_text("baselines", key, "Largest driver", printed, told, same=same)
            bases[key] = (baseline, _figure(got["drivers"]) if known else None, told, *((key, _figure(largest["hours"])) if known and told == named else (None, None)))
        _hold_deductions(found, key, off or {}, packages, roles)


def _hold_deductions(found, key, off, packages, roles):
    """Holds what comes off a slice to what --deduct answers on its proposal, all that comes off one package told together."""
    ruled = {}
    for name, (row, printed, whose) in off.items():
        package = printed.split("/", 1)[1]
        if whose == key and packages.get(package):
            own, column, why = _ruled(row, package, packages, roles)
            if own:
                ruled.setdefault(package, {})[name] = own
            else:
                found.short.add(("deductions", name))
                found.open.add("deductions")
                found.off("deductions", name, column, printed if column == "From" else row[column].text, None, why)
        elif whose == key:
            found.off("deductions", name, "From", printed, None, "%s is withdrawn, and holds no hours" % package if package in packages
                      else "its slice's proposal holds no package %s" % package)
    for package, rows in ruled.items():
        hours, holds = _add(own["Expected"] for own in rows.values()), packages[package]["Expected"].value
        if hours > holds:
            found.off("deductions", "%s/%s" % (key, package), "Expected", _num(hours), None, "%s holds %s hours, and %s would come off it" % (package, _num(holds), _num(hours)))
        for name, own in rows.items():
            row, printed, whose = off[name]
            if row["Expected"].value != own["Expected"]:
                found.mended.add("deductions")
                found.off("deductions", name, "Expected", row["Expected"].text, _num(own["Expected"]), "its other figures are those of %s hours" % _num(own["Expected"]))
                row = {**row, "Expected": Figure(_num(own["Expected"]), own["Expected"])}
            off[name] = (found.held("deductions", name, row, own), printed, whose)


def _ruled(row, package, packages, roles):
    """(what --deduct answers for the hours a deduction takes off, {column: hours}, None, None), or (None, the column in doubt, why) where the
    row does not say how many they are, or of which package: its other figures would be told to follow the wrong one. The hours are its Expected
    where its roles add up to it; where they do not, one of the two is wrong, and Low and High say which."""
    def answers(name, hours):
        with contextlib.suppress(Unrunnable):
            part, = _deductions([(name, hours)], packages, roles)
            return {**{role: decimal.Decimal(part["roles"][role]) for role in roles}, **{column: decimal.Decimal(part[column.lower()]) for column in SUMS}}

    printed, added = row["Expected"].value, _add(row[column].value for column in row if column not in SUMS)
    if printed == added:
        own = answers(package, printed)
        if own and any(row[column].value != own.get(column, 0) for column in row):
            for name in packages:
                other = packages[name] and answers(name, printed)
                if other and all(row[column].value == other.get(column, 0) for column in row):
                    return None, "From", "its figures are those of %s hours of %s" % (_num(printed), name)
        if own:
            return own, None, None
    fit = [own for own in (answers(package, printed), answers(package, added)) if own and all(row[column].value == own[column] for column in ("Low", "High"))]
    if printed != added and len(fit) == 1:
        return fit[0], None, None
    return None, "Expected", "%s hours of %s are not these by role, Low and High: the ruling says how many come off" % (row["Expected"].text, package)


def _read_tables(tables, unread):
    """{kind: what its reader makes of it} for each table that is in its form, and holds the roles of the first one read that has any."""
    read, roles = {}, None
    for kind, table in tables.items():
        try:
            if isinstance(table, _Unread):
                raise table
            got = READERS[kind](table)
            if table.roles and roles and sorted(table.roles) != sorted(roles[1]):
                raise _Unread("its roles are %s, and the %s table's %s" % (", ".join(table.roles), roles[0], ", ".join(roles[1])))
            read[kind], roles = got, roles or table.roles and (kind, table.roles)
        except _Unread as e:
            unread.append({"table": kind, "why": str(e)})
    return read


def _slice_figures(out, found, tier, tables, read, week, asked):
    packages, grades = read.get("hours", (None,))[0], read.get("grades", (None,))[0]
    if asked and (packages is None or grades is None):
        name = "hours" if packages is None else "grades"
        raise Unrunnable("--deduct: the %s table cannot be read: %s" % (name, next(e["why"] for e in out["unread"] if e["table"] == name)))
    if "baseline" in read:
        found.baseline(*read["baseline"])
        out["baseline"] = _num(_add(figure.value for figure in read["baseline"][0]))
    if "drivers" in read:
        found.drivers(*read["drivers"], tier, packages)
        live = {name: row[1].value for name, row in read["drivers"][0].items() if row}
        if tier != 1:
            out["drivers"] = _num(_add(live.values()))
            if live:
                most = min(live, key=lambda name: (-live[name], int(name[4:-1])))
                out["largest_driver"] = {"id": most, "hours": _num(live[most])}
    if packages is not None:
        roles = tables["hours"].roles
        found.hours(*read["hours"], roles)
        live = {name: row for name, row in packages.items() if row}
        out["roles"] = {role: _num(_add(row[role].value for row in live.values())) for role in roles}
        for column in SUMS:
            out[column.lower()] = _num(_add(row[column].value for row in live.values()))
        # with a package in one table alone, no sum by grade would hold every hour
        if grades is not None and set(live) == {name for name, row in grades.items() if row}:
            graded = [(grade, [live[name]["Expected"].value for name in live if grades[name][0] == grade]) for grade in BANDS]
            out["by_grade"] = ", ".join("%s %s" % (grade, _num(_add(hours))) for grade, hours in graded if hours)
    found.ranges(packages, grades)
    if grades is not None:
        found.grades(*read["grades"])
    if "weeks" in read:
        found.weeks(*read["weeks"], tables["weeks"].roles, packages, week)
    if asked:
        out["deductions"] = _deductions(asked, packages, tables["hours"].roles)


def _umbrella_figures(out, found, tier, tables, read, by_record):
    """by_record: the record has said already which slices the two tables of them are to hold."""
    lines, above = read.get("slices", (None,))[0], {}
    if lines is not None:
        found.slices(*read["slices"], tables["slices"].roles, tier)
        above["slices"] = [row[0] for row in lines.values()]
    if "hours" in read:
        found.hours(*read["hours"], tables["hours"].roles)
        above["hours"] = [row for row in read["hours"][0].values() if row]
    found.ranges(read.get("hours", (None,))[0], read.get("grades", (None,))[0])
    if "grades" in read:
        found.grades(*read["grades"])
    if "deductions" in read:
        found.deductions(*read["deductions"], tables["deductions"].roles, lines)
    if "deductions" in read or "deductions" not in tables:
        above["deductions"] = [row[0] for row in read.get("deductions", ({},))[0].values()]
    if "programme" in read:
        (first, second, third), total = read["programme"]
        roles = tables["programme"].roles
        found.programme(*read["programme"], roles + SUMS, above)
        value = {column: _num(first[column].value + second[column].value - third[column].value) for column in roles + SUMS}
        out["roles"] = {role: value[role] for role in roles}
        out.update({column.lower(): value[column] for column in SUMS})
    if "baselines" in read:
        found.baselines(*read["baselines"], None if by_record else lines)
        out["baseline"] = _num(_add(row[0].value for row in read["baselines"][0].values()))


# ---- coverage ----

SR = _load("split-rows")  # its rows() is the one reader of a ledger's table
COUNTS = ("priced", "not priced", "withdrawn or rejected", "deferred", "in a slice left out", "not yet placed", "not readable")
SETTLED = {"deferred-to": ("deferred", "put off; nothing in this programme builds it"), "unallocated": ("not yet placed", "it is not decided yet which part builds it"),
           "superseded-by": ("replaced", None)}  # what a word settles by itself, the container's or a slice's: the count, and the reason in section 14's words
UNLIKE = ("not readable", "our own records on it do not agree yet")
UNCHECKED = "this estimate gives no hours for it as it is worded now; whether hours for an earlier wording are still in it could not be checked"
DASH = "[-\u2010-\u2015\u2212]"
SPANS = {kind: re.compile(r"\[%s#([1-9][0-9]*)\](?:[ \t]*%s[ \t]*\[%s#([1-9][0-9]*)\])?" % (kind, DASH, kind)) for kind in ("BR", "US", "AC", "WP")}
STORY_RE = re.compile(r"\[US#([1-9][0-9]*)\][ \t]*(?::|%s)?[ \t]*(.*?)[ \t]*" % DASH)
GONE_RE = re.compile(r"[ \t]*\*\*(?:Withdrawn|Superseded by):\*\*(.*)")
TRACES_RE = re.compile(r"[ \t]*Traces to:(.*)")
LABEL_RE = re.compile(r"[ \t]*\*\*(?:For[ \t]+)?\[US#([1-9][0-9]*)\].*")
CRITERION_RE = re.compile(r"[ \t]*[-*+][ \t]+\[AC#([1-9][0-9]*)\].*")
OPEN_BOX_RE = re.compile(r"[ \t]*[-*+][ \t]+\[ \][ \t]+(.*?)[ \t]*")
# an open question: its words, the ids at its end, and what may stand after them; the long dash stands before the ids and joins no two
ASKED_RE = re.compile(r"(.*?)((?:(?:%s/)?\[[A-Z]+#[1-9][0-9]*\](?:(?:[ \t]*(?:[,;&]|and\b|%s)[ \t]*|[ \t]+)(?=[\[A-Z]))?)+)(?:, (not in this PRD|left to)\b(.*)|[ \t.)]*)" % (KEY, "[-\u2010-\u2013\u2212]"))
MARK_RE = re.compile(r"[ \t]*(?:[-*+]|[0-9]+[.)])[ \t]+")


def _names(kind, line, n):
    """Whether a line names the id [<kind>#n]: by itself, or between two joined by a hyphen or a dash."""
    return any(min(ends) <= n <= max(ends) for ends in ((int(m.group(1)), int(m.group(2) or m.group(1))) for m in SPANS[kind].finditer(line)))


class _Prd:
    """A PRD as section 14 rule 2 reads one."""

    def __init__(self, text):
        lines = LE._lines(text)
        start, self.title = SR._frontmatter_end(lines), SR._field(lines, "title")
        # stories: {number: its title, what its Traces to: lines name, None or the text of its mark}; criteria: {number: the story it stands under}
        self.stories, self.criteria, self.asked, self.traced = {}, {}, [], False
        at, under, asking = None, None, False
        for n, hidden in enumerate(_hidden_in(lines, start)):
            line = lines[n][0]
            head = re.match(r" {0,3}(#{1,6})[ \t]+(.*)", line)
            if n < start or hidden:
                continue
            if head:
                story, deep = STORY_RE.fullmatch(head.group(2)), len(head.group(1))
                if story or deep < 4:
                    at = under = int(story.group(1)) if story else None
                if story:
                    self.stories.setdefault(at, {"title": story.group(2), "traces": "", "gone": None})
                if deep < 3:
                    asking = _like(head.group(2)) in ("assumptionsopenquestions", "assumptionsandopenquestions")
            elif TRACES_RE.fullmatch(line):
                if at is None:
                    raise _Unread("the `Traces to:` line %d stands under no `### [US#n]:` heading" % (n + 1))
                self.traced = True
                self.stories[at]["traces"] += TRACES_RE.fullmatch(line).group(1) + ";"
            elif re.match(r"[ \t]*(?:[-*+>][ \t]+)?\**Traces to\b", line):
                raise _Unread("line %d opens with `Traces to` in another form than `Traces to: [BR#n]`" % (n + 1))
            elif at and GONE_RE.fullmatch(line):
                self.stories[at]["gone"] = GONE_RE.fullmatch(line).group(1)
            elif not at and LABEL_RE.fullmatch(line):
                under = int(LABEL_RE.fullmatch(line).group(1))
            elif under and CRITERION_RE.fullmatch(line):
                self.criteria.setdefault(int(CRITERION_RE.fullmatch(line).group(1)), under)
            elif asking and OPEN_BOX_RE.fullmatch(line):
                self.asked.append(OPEN_BOX_RE.fullmatch(line).group(1))

    def live(self, us):
        return us in self.stories and self.stories[us]["gone"] is None

    def carry(self, n):
        return [us for us in self.stories if self.live(us) and _names("BR", self.stories[us]["traces"], n)]

    def tells(self, line, us):
        """Whether a line names the story, by its id or by a criterion that stands under it."""
        return _names("US", line, us) or any(owner == us and _names("AC", line, ac) for ac, owner in self.criteria.items())

    def on(self, n):
        """{"", "not in this PRD", "left to": what the open questions of that kind say of a requirement, whose id stands at the end or before those words}."""
        out = {"": [], "not in this PRD": [], "left to": []}
        for text in self.asked:
            m = ASKED_RE.fullmatch(text)
            if m and _names("BR", m.group(2), n):
                words, how, rest = m.group(1).rstrip(" \t-\u2010\u2011\u2012\u2013\u2014\u2015("), m.group(3) or "", (m.group(4) or "").strip(" \t:")
                out[how].append((rest if how[:3] == "not" else "%s, %s %s" % (words, how, rest) if how else words) or text)
        return out


class _Priced:
    """What sections 20 and 21 of a slice's proposal say of a story (section 4.1), and the packages of it that hold hours."""

    def __init__(self, text):
        lines, held = LE._lines(text), []
        start = _tier(lines)[1]
        hidden = _hidden_in(lines, start)
        for title in ("## 20. Exclusions from scope", "## 21. Traceability"):
            at = [n for n in range(start, len(lines)) if not hidden[n] and lines[n][0].rstrip(" \t") == title]
            if len(at) != 1:
                raise _Unread("%d headings read `%s`, and one is to" % (len(at), title))
            end = next((n for n in range(at[0] + 1, len(lines)) if not hidden[n] and re.match("##?[ \t]", lines[n][0])), len(lines))
            held.append([(n + 1, lines[n][0]) for n in range(at[0] + 1, end) if not hidden[n]])
        out, *_, read = _added_up(text)
        if "hours" not in read:
            raise _Unread("its hours table cannot be read: " + next(entry["why"] for entry in out["unread"] if entry["table"] == "hours"))
        self.packages = [int(name[4:-1]) for name, row in read["hours"][0].items() if row and row["Expected"].value]
        self.left, self.rows = [MARK_RE.sub("", line, count=1).strip() for _, line in held[0]], [line for _, line in held[1] if LE.TABLE_LINE_RE.match(line)]
        # a line that gives a package work and is no row, or names nothing a PRD numbers: of a story that no row names, section 21 then tells nothing
        self.odd = [n for n, line in held[1] if SPANS["WP"].search(line) and not (LE.TABLE_LINE_RE.match(line) and re.search(r"\[(?:US|AC|SM|SMC|UC|FR)#[1-9]", line))]

    def on(self, us, prd):
        """(the packages that price the story, [(a line of section 20 on it, whether it leaves the story out whole: it opens with the id and the title, or,
        where no row of section 21 names the story, with the id)])."""
        told, titled = [line.replace("**", "") for line in self.left if prd.tells(line, us)], "[US#%d] %s: " % (us, prd.stories[us]["title"])
        rows, opens = [line for line in self.rows if prd.tells(line, us)], [SPANS["US"].match(line) for line in told]
        whole = [bool(m and _names("US", m.group(), us)) and (line.startswith(titled) or not rows) for line, m in zip(told, opens)]
        if self.odd and not rows and not any(whole):
            raise _Unread("line %d of its proposal.md gives a package work and is no row that names a story, and no row names [US#%d]" % (self.odd[0], us))
        packages = [n for n in self.packages if not any(whole) and any(_names("WP", line, n) for line in rows)]
        return ["[WP#%d]" % n for n in packages], [(line[len(titled):] if line.startswith(titled) else line, all_of_it) for line, all_of_it in zip(told, whole)]


def _need(read):
    if isinstance(read, _Unread):
        raise read
    return read


def _form(kind, raw, what):
    """What the bytes of a file are read as, or an _Unread that names it; raw is None where there is no such file."""
    if raw is None:
        return _Unread("%s: it is not there to be read" % what)
    try:
        return kind(raw.decode("utf-8"))
    except (_Unread, SR.Refused, UnicodeDecodeError) as e:
        return _Unread("%s: %s" % (what, "it is not UTF-8 text" if isinstance(e, UnicodeDecodeError) else e))


def _raw(path):
    if not _plain_file(path):
        return None
    with open(path, "rb") as fh:
        return fh.read()


def _object(specs, oid):
    run = _git_run(specs, "cat-file", "blob", oid) if _in_repository(specs) else None
    return run.stdout if run and run.returncode == 0 else None


def _prd_id(text):
    entry = parse(text, umbrella=False).get("entries", {}).get("prd.md")
    if entry is None:
        raise _Unread("no record in it names the prd.md it priced")
    return entry[0]


def _rows(folder, name):
    """{id: row} of the ledger in a folder, None where it holds none, or an _Unread where its table cannot be split."""
    if not _plain_file(os.path.join(folder, name, "coverage-ledger.md")):
        return None
    try:
        return {row["id"]: row for row in SR.rows(os.path.join(folder, name), ledger_only=True)["rows"]}
    except SR.Refused as e:
        return _Unread("%s: %s" % (os.path.join(name, "coverage-ledger.md"), str(e).replace("the ledger: ", "", 1)))


class _Taken:
    """A slice as landed: its ledger's rows, its PRD, its proposal, and was, the PRD that proposal priced; each an _Unread where it cannot be read."""

    def __init__(self, specs, folder, name, included):
        self.name, self.included, self.rows = name, included, _rows(folder, name)
        self.key = _parent_in(_read(os.path.join(folder, name, "brd-link.md")), LINK_KEY_RE)
        prd, proposal = (_raw(os.path.join(folder, name, rel)) for rel in ("prd.md", "proposal.md"))
        self.prd, self.priced = _form(_Prd, prd or b"", name + "/prd.md"), _form(_Priced, proposal, name + "/proposal.md")
        self.title = isinstance(self.prd, _Prd) and self.prd.title or name.partition(self.key or name)[2].strip("-").replace("-", " ") or name
        if prd is None:
            self.prd.traced = True  # one that is gone holds nothing; it is not one written before a run checked it
        self.was = oid = _form(_prd_id, proposal, name + "/proposal.md") if included else None
        if isinstance(oid, str):
            self.was = self.prd if prd is not None and _is_blob(prd, oid) else _form(_Prd, _object(specs, oid), "%s/prd.md as it was priced, %s" % (name, oid))

    def settle(self, n):
        """(count, reason, stories, parts, questions) of a requirement this included slice's ledger reads covered-here; _Unread where a file does not tell."""
        prd = _need(self.prd)
        carry, on = prd.carry(n), prd.on(n)
        parts, asked = [{"story": None, "title": None, "text": text, "whole": False} for text in on["not in this PRD"]], on[""]
        if not prd.traced:
            return "priced", None, {}, parts, asked
        if not carry and (asked or on["left to"]):
            return "not priced", "; ".join(asked + on["left to"]), {}, parts, []
        if not carry:
            return "not yet placed", "; ".join(on["not in this PRD"]) or "its slice's PRD does not hold it", {}, [], []
        got = {"[US#%d]" % us: _need(self.priced).on(us, prd) for us in carry}
        stories = {us: packages for us, (packages, _) in got.items()}
        if not any(stories.values()):
            return "not priced", "; ".join(line for _, lines in got.values() for line, _ in lines) or self.no_hours(n), stories, parts, asked
        parts += [{"story": us, "title": prd.stories[int(us[4:-1])]["title"], "text": line, "whole": whole} for us, (packages, lines) in got.items() for line, whole in lines or ([] if packages else [(self.no_hours(n, stories), True)])]
        return "priced", None, stories, parts, asked

    def no_hours(self, n, now=()):
        """Why a story that neither section names has no hours: one that carried the requirement when it was priced, and is none of now's, had them, or none did."""
        if isinstance(self.was, _Unread):
            return UNCHECKED
        was = self.was
        before = [us for us in was.carry(n) if not now or not now.get("[US#%d]" % us)]
        return "its wording has changed since its slice was priced" if any(self.priced.on(us, was)[0] for us in before) else "its slice's proposal gives no hours for it"

    def notes(self, given, texts):
        """(the notes of its line: what the slice builds no longer as it was priced, its hours still there; why some could not be told, or None). given: {id: the
        container's word for it}, None where that says nothing; texts: {id: the container's words of it}."""
        if not isinstance(self.rows, dict):
            return [], str(self.rows or "%s/coverage-ledger.md: it is not there to be read" % self.name)
        moved, untold, out, covered = {}, None, [], set()
        for rid, row in self.rows.items():
            now, kind = row["disposition"], SR.kind_of(row["disposition"])
            if kind == "covered-here" and given is not None and given.get(rid) != "covered-by: %s" % self.key:
                moved[rid] = given.get(rid)
            elif kind in ("rejected", "deferred-to", "superseded-by", "covered-by") or kind == "covered-here" and _count(self, rid)[0] != "priced":
                moved[rid] = now
        if self.was is self.prd and not moved:
            return [], None
        try:
            prd, priced, was = map(_need, (self.prd, self.priced, self.was))
        except _Unread as e:
            return [], str(e)

        def hours(us):
            nonlocal untold
            try:
                return priced.on(us, was)[0]
            except _Unread as e:
                untold = str(e)

        if moved and not was.traced:
            untold = "%s/prd.md: as it was priced it holds no `Traces to:` line" % self.name
        for rid, now in moved.items():
            held = [us for us in was.carry(int(rid[4:-1])) if hours(us)]
            if held:
                covered.update(held)
                out.append({"id": rid, "text": texts.get(rid, self.rows[rid]["text"]), "now": now, "stories": ["[US#%d]" % us for us in held]})
        for us in was.stories:
            if was.live(us) and not prd.live(us) and us not in covered and hours(us):
                mark = SPANS["US"].match((prd.stories.get(us, {}).get("gone") or "").strip())
                out.append({"story": "[US#%d]" % us, "text": was.stories[us]["title"], "replaced_by": mark and "[US#%s]" % mark.group(1)})
        return out, untold


def _count(one, rid):
    """What an included slice settles of a row it reads covered-here, or (None, why) where a file does not tell."""
    try:
        return one.settle(int(rid[4:-1]))
    except _Unread as e:
        return None, str(e), {}, [], []


def coverage(specs, landed, brd_key, excluded=()):
    """What became of each requirement of a container (proposal-format section 14 rule 2), and what the line of each included slice still holds hours for though
    the slice no longer builds it as it was priced (rule 1): from the copies land wrote, and the PRD each proposal's record names."""
    specs, names = os.path.realpath(specs), slices(landed, brd_key)
    stray = sorted(set(excluded) - set(names))
    if stray or not names:
        raise Unrunnable("--excluded names a folder that is not a slice of %s under --landed: %s" % (brd_key, ", ".join(stray)) if names else "--landed %s holds no slice of %s" % (landed, brd_key))
    _slice_sets(brd_key, excluded, [name for name in names if name not in excluded])
    taken, ledger, rows = [_Taken(specs, landed, name, name not in excluded) for name in names], _rows(landed, ""), []
    for rid, row in (ledger if isinstance(ledger, dict) else {}).items():
        word, whose, unread = row["disposition"], None, None
        if SR.kind_of(word) == "covered-by":
            named = [one for one in taken if one.key == word.split(": ")[1]]
            held = named[0].rows if len(named) == 1 else None
            if held:
                whose, unread = named[0], held if isinstance(held, _Unread) else None
                word = held[rid]["disposition"] if not unread and rid in held else word
        kind, more = SR.kind_of(word), ({}, [], [])
        if kind == "deferred-to" and not whose and word != "deferred-to: %s" % brd_key:
            kind = "other"  # the container puts a row off for itself alone
        if unread:
            count, reason = None, str(unread)
        elif kind == "covered-here" and whose and whose.included:
            count, reason, *more = _count(whose, rid)
        elif kind == "covered-here" and whose:
            count, reason = "in a slice left out", "%s is left out" % whose.title
        elif kind == "rejected":
            key, _, by = word[len("rejected: "):].rpartition("/")
            on = next((one.title for one in taken if one.key == key), key)
            count, reason = "withdrawn or rejected", "you withdrew it, by your decision %s on %s" % (by, on) if key else "withdrawn or rejected over a defect we raised on it, %s" % by
        else:
            count, reason = SETTLED.get("unallocated" if kind == "covered-here" else kind, UNLIKE)
        held_by = [one.key for one in taken if one.included and isinstance(one.rows, dict) and rid in one.rows and one.rows[rid]["disposition"] == "covered-here"]
        rows.append({"id": rid, "text": row["text"], "disposition": word, "slice": whose and whose.key, "count": count, "reason": reason if count else None, "why": None if count else reason,
                     **dict(zip(("stories", "parts", "questions"), more)), "loose": [text for text in whose.prd.asked if not ASKED_RE.fullmatch(text) and _names("BR", text, int(rid[4:-1]))]
                     if whose and whose.included and isinstance(whose.prd, _Prd) else [], "taken_on_by": held_by if row["disposition"] == "unallocated" else []})
    known = isinstance(ledger, dict)
    counts = {name: sum(row["count"] == name for row in rows) for name in COUNTS}
    given, texts = {rid: row["disposition"] for rid, row in ledger.items()} if known else None, {row["id"]: row["text"] for row in rows}
    out = {"ledger": "read" if known else "unread" if ledger else "none", "why": str(ledger) if isinstance(ledger, _Unread) else None, "n": sum(counts.values()) if known else None,
           "replaced": sum(row["count"] == "replaced" for row in rows) if known else None, "counts": counts if known else None, "undecided": [row["id"] for row in rows if not row["count"]], "rows": rows, "slices": []}
    for one in taken:
        notes, untold = one.notes(given, texts) if one.included else ([], None)
        out["slices"].append({"key": one.key, "folder": one.name, "title": one.title, "included": one.included, "traced": one.prd.traced if one.included and isinstance(one.prd, _Prd) else None,
                              "priced": sum(row["count"] == "priced" and row["slice"] == one.key for row in rows), "notes": notes, "untold": untold})
    return out


# ---- the command line ----

def _dir(path, flag):
    if not os.path.isdir(path):
        raise Unrunnable("%s %s is not a directory" % (flag, path))
    return path


def _file(path, flag):
    if not os.path.isfile(path):
        raise Unrunnable("%s %s is not a file" % (flag, path))
    return path


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    parser = argparse.ArgumentParser(prog="proposal-record.py", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    rec = sub.add_parser("record")
    rec.add_argument("--specs", required=True)
    rec.add_argument("--folder", required=True)
    rec.add_argument("--brd-key")
    rec.add_argument("--excluded", default="")
    rec.add_argument("--included")
    rec.add_argument("--baseline")
    rec.add_argument("--ref")
    stm = sub.add_parser("stamp")
    stm.add_argument("--proposal", required=True)
    stm.add_argument("--record", required=True)
    stm.add_argument("--excluded")
    chk = sub.add_parser("check")
    chk.add_argument("--specs", required=True)
    chk.add_argument("--proposal", required=True)
    chk.add_argument("--brd-key")
    chk.add_argument("--ref")
    chk.add_argument("--working-copy", action="store_true")
    sls = sub.add_parser("slices")
    sls.add_argument("--specs", required=True)
    sls.add_argument("--folder", required=True)
    sls.add_argument("--brd-key", required=True)
    sls.add_argument("--ref")
    lnd = sub.add_parser("land")
    lnd.add_argument("--specs", required=True)
    lnd.add_argument("--folder", required=True)
    lnd.add_argument("--brd-key")
    lnd.add_argument("--excluded", default="")
    lnd.add_argument("--included")
    lnd.add_argument("--ref", required=True)
    lnd.add_argument("--into", required=True)
    fig = sub.add_parser("figures")
    fig.add_argument("--proposal", required=True)
    fig.add_argument("--specs")
    fig.add_argument("--ref")
    fig.add_argument("--umbrella", action="store_true")
    fig.add_argument("--slices")
    fig.add_argument("--hours-per-week")
    fig.add_argument("--deduct", action="append", default=[], metavar="'[WP#n]=<hours>'")
    cov = sub.add_parser("coverage")
    cov.add_argument("--specs", required=True)
    cov.add_argument("--landed", required=True)
    cov.add_argument("--brd-key", required=True)
    cov.add_argument("--excluded", default="")
    args = parser.parse_args(argv)

    def names(value):
        return None if value is None else [name.strip() for name in value.split(",") if name.strip()]

    try:
        if args.command in ("record", "land") and args.brd_key and args.included is None:
            raise Unrunnable("--brd-key needs --included: the slices the walk included, comma-separated")
        if args.command == "record":
            sys.stdout.write(record(_dir(args.specs, "--specs"), _dir(args.folder, "--folder"), args.brd_key,
                                    names(args.excluded), args.baseline, args.ref, names(args.included)))
        elif args.command == "stamp":
            excluded = None if args.excluded is None else [n.strip() for n in args.excluded.split(",") if n.strip()]
            print(json.dumps(stamp(_file(args.proposal, "--proposal"), _file(args.record, "--record"), excluded)))
        elif args.command == "slices":
            print(json.dumps(settle(_dir(args.specs, "--specs"), _dir(args.folder, "--folder"), args.brd_key, args.ref),
                             ensure_ascii=False))
        elif args.command == "land":
            print(json.dumps(land(_dir(args.specs, "--specs"), _dir(args.folder, "--folder"), args.brd_key,
                                  names(args.excluded), args.ref, args.into, names(args.included)), ensure_ascii=False))
        elif args.command == "coverage":
            print(json.dumps(coverage(_dir(args.specs, "--specs"), _dir(args.landed, "--landed"), args.brd_key, names(args.excluded)), ensure_ascii=False, indent=1))
        else:
            # with --ref the proposal may be one no working tree holds, but its folder must be one
            on_disk = not args.ref or args.command == "check" and args.working_copy
            proposal = _file(args.proposal, "--proposal") if on_disk else args.proposal
            _dir(os.path.dirname(os.path.abspath(proposal)), "--proposal's folder")
            specs = None if args.specs is None else _dir(args.specs, "--specs")
            if args.command == "figures":
                out = figures(proposal, specs, args.ref, args.hours_per_week, args.deduct, args.umbrella,
                              None if args.slices is None else _dir(args.slices, "--slices"))
            else:
                out = check(specs, proposal, args.brd_key, args.ref, args.working_copy)
            print(json.dumps(out, ensure_ascii=False))
    except Unrunnable as e:
        print("proposal-record: %s" % e, file=sys.stderr)
        return 2
    except (OSError, UnicodeError) as e:
        print("proposal-record: %s: %s" % (type(e).__name__, e), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
