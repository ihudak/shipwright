#!/usr/bin/env python3
"""proposal-record.py — which version of each input an effort proposal priced.

  proposal-record.py record --specs <root> --folder <folder> [--baseline <file>] [--brd-key <KEY> --included <dirs> [--excluded <dirs>]] [--ref <ref>]
  proposal-record.py stamp --proposal <proposal.md> --record <file> [--excluded <dir>[,<dir>...]]
  proposal-record.py check --specs <root> --proposal <proposal.md> [--brd-key <KEY>] [--ref <ref> [--working-copy]]
  proposal-record.py land --specs <root> --folder <folder> [--brd-key <KEY> --included <dirs> [--excluded <dirs>]] --ref <ref> --into <dir>
  proposal-record.py slices --specs <root> --folder <BRD folder> --brd-key <KEY> [--ref <ref>]
  proposal-record.py --selftest

record: prints the priced-against record of the inputs -- a slice's input set, or with --brd-key an
umbrella's, over the slices whose brd-link.md names that key as its parent:; --included and --excluded
name, by directory name and comma-separated, the slice folders the umbrella included and excluded --
every slice the commit or the working tree holds must be in exactly one, and one the commit holds that
the working tree lacks, which the walk never saw, cannot run ("slices not checked out:"); a slice
folder at the commit named outside workflows-core:addressing section 2's class cannot run; --baseline (a slice's only) adds the prior
estimate a proposal reconciles against -- by its $SPECS_PATH/ path under the specs root, else as
<outside>, its line flagged "baseline"; an <outside> baseline, or one missing on this machine, is
recorded but never compared (check lists it as "unverifiable").
stamp: makes the record block in <file> the last thing in <proposal.md>, replacing a record that
already ends it, removing any other record block (whole or damaged) so none hides the author's text,
and preserving every other byte; --excluded re-marks which slices of an umbrella's record are
excluded; prints {"written": true} or {"written": false}.
check: parses the record <proposal.md> ends with and compares it with the inputs; prints
{"basis": "content", "current", "changed", "added", "removed"} -- an umbrella's adding "included",
"excluded", "stale_slices" (each included slice whose own record reads stale, with why) and
"unrecorded_slices" (included slices whose proposal carries no readable record), its "current" also
false while any included slice is stale -- or {"basis": "none", "reason": "no-record"} or {"basis": "none", "reason":
"unreadable", "detail"}. With --ref the record read is the one the commit holds at <proposal.md>'s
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

Exit 0: it ran -- a stale or recordless proposal is a result. Exit 2: it could not run; the cause is
on stderr.
"""

import argparse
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
            os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words.read().split(b"\0")[-len(sys.orig_argv):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

OPEN = "<!-- priced-against"
CLOSE = "-->"
PROFILE_REL = ".dev-workflows/proposal-profile.yml"
PROFILE_TOKEN = "$SPECS_PATH/" + PROFILE_REL
SLICE_FILES = ("prd.md", "decisions.md", "ard.md", "specification.md", "code-defect-log.md")
ROUND_RE = re.compile(r"round-\d+\.md")
SELF_REVIEW_RE = re.compile(r"self-review-\d{8}(?:-\d+)?\.md")
LINE_RE = re.compile(r"(?P<path>.+) (?P<id>[0-9a-f]{40}|[0-9a-f]{64})(?: (?P<flag>excluded|baseline))?")
BRD_LINK_RE = re.compile(r"[^/]+/brd-link\.md")
OUTSIDE_TOKEN = "<outside>"
PARENT_RE = re.compile(r"\s*parent:\s*(['\"]?)([^'\"\s#]+)\1\s*(?:#.*)?")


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


def _write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


# ---- self-test ----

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
    PROFILE_TOKEN, "EPIC-1-01-orders/epic.md", "code-defect-log.md", "decisions.md",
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
                "coverage-ledger.md", "interview/notes.md", "EPIC-1-01-orders/specification.md",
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
    import contextlib
    import errno
    import io
    specs, folder = _slice(tmp)
    prop = os.path.join(folder, "proposal.md")
    rec = os.path.join(tmp, "rec.txt")
    _put(rec, record(specs, folder, None, []))
    real = globals()["_write_text"]

    def refuse(path, text):
        raise PermissionError(13, "Permission denied", path)

    globals()["_write_text"] = refuse
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            code = main(["stamp", "--proposal", prop, "--record", rec])
    finally:
        globals()["_write_text"] = real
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
        path = os.path.join(folder, name)
        if name.startswith("EPIC-") and _plain_dir(path) and _plain_file(os.path.join(path, "epic.md")):
            out[name + "/epic.md"] = os.path.join(path, "epic.md")
    _add_profile(specs, out)
    return out


def brd_link_parent(path):
    """The parent: a brd-link.md's frontmatter names, or None."""
    if not _plain_file(path):
        return None
    return _parent_in(_read(path))


def _parent_in(text):
    lines = text.lstrip("﻿").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for line in lines[1:]:
        if line.strip() == "---":
            return None
        m = PARENT_RE.fullmatch(line)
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
        proposal = os.path.join(folder, name, "proposal.md")
        if _plain_file(proposal):
            out[name + "/proposal.md"] = proposal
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
                         "run here, and the file was written since git last looked at it, or is not tracked -- commit it, "
                         "and run this again" % lost[0])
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
    if len(parts) == 2 and parts[0].startswith("EPIC-") and parts[1] == "epic.md":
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
        if name + "/proposal.md" in tree.files:
            out[name + "/proposal.md"] = tree.files[name + "/proposal.md"]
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
        _write_text(proposal, new)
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
            own = _check_text(specs, os.path.dirname(proposal), mine, brd_key, commit)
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
    folder = os.path.dirname(proposal)
    commit = _commit_at(specs, ref)
    if not commit or working_copy:
        return _check_text(specs, folder, _read(proposal), brd_key, commit)
    _under(specs, folder)
    rel = os.path.relpath(proposal, specs).replace(os.sep, "/")
    held = _blob_at(specs, commit, rel)
    if held is None:
        return {"basis": "none", "reason": "no-record"}
    try:
        text = held[1].decode("utf-8")
    except UnicodeDecodeError:
        raise Unrunnable("%s at %s is not UTF-8 text" % (rel, commit))
    out = _check_text(specs, folder, text, brd_key, commit)
    out["working_copy"] = _working_copy(specs, proposal, rel, held[0], text, brd_key, commit)
    return out


def _check_text(specs, folder, text, brd_key, commit):
    found = parse(text, umbrella=brd_key is not None)
    if found["status"] == "no-record":
        return {"basis": "none", "reason": "no-record"}
    if found["status"] == "unreadable":
        return {"basis": "none", "reason": "unreadable", "detail": found["detail"]}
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
    out = {"basis": "content", "current": not (changed or added or removed),
           "changed": changed, "added": added, "removed": removed}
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
                unrecorded.append(name)
                continue
            if own.get("unverifiable"):
                unverified[name] = own["unverifiable"]
            if not own["current"]:
                stale[name] = (["%s changed" % p for p in own["changed"]] + ["%s added" % p for p in own["added"]]
                               + ["%s removed" % p for p in own["removed"]])
        out["stale_slices"] = stale
        out["unrecorded_slices"] = unrecorded
        out["unverifiable_slices"] = unverified
        out["current"] = out["current"] and not stale
    return out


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
    args = parser.parse_args(argv)

    def names(value):
        return None if value is None else [name.strip() for name in value.split(",") if name.strip()]

    try:
        if args.command in ("record", "land") and args.brd_key and args.included is None:
            raise Unrunnable("--brd-key needs --included: the slices the walk included, comma-separated, "
                             "--included \"\" where it included none")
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
        else:
            # with --ref the proposal may be one no working tree holds, but its folder must be one
            proposal = args.proposal if args.ref and not args.working_copy else _file(args.proposal, "--proposal")
            _dir(os.path.dirname(os.path.abspath(proposal)), "--proposal's folder")
            print(json.dumps(check(_dir(args.specs, "--specs"), proposal, args.brd_key, args.ref, args.working_copy),
                             ensure_ascii=False))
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
