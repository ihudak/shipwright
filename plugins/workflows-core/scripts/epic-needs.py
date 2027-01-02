#!/usr/bin/env python3
"""epic-needs.py -- what each Epic of a PRD needs next, what it waits for, in which order the Epics come, and what of this is not decided.

  epic-needs.py answer --v 1 --specs <root> --repos <a:b> --out <dir> (--prd <KEY> | --epic <KEY> [--epic ...]) [--folder <the PRD's folder>]
                       [--for build | --for review] [--drafts] [--no-fetch]
  epic-needs.py --selftest [--group <name>]...
  epic-needs.py --speed <seconds>

This docstring is the authority for what the program reads, returns and refuses. The program alone works these things out: no command, no agent and
no other script does. It judges no text. What it cannot tell for certain it gives as open, with what keeps it open, and never as a yes or a no.

It has two halves with one plain structure between them, Facts. The first reads: it fetches, asks git and fills Facts. The second is functions
over Facts that read nothing.

The call. --v is the number of the answer's shape that the caller reads. --prd asks about every Epic of a PRD, --epic about one Epic or several of
one PRD. --for build takes one --epic, --for review one for each Epic that a run writes. --drafts reads the epic.md files of the checkout in the
place of those on the default branch, as if they were merged. --folder is the whole path of the PRD's folder where it lies outside the work tree
of the specs; --specs may be empty then. --repos is a list of folders, joined by colons, that hold the clones of the code. --no-fetch asks no
server, and what was fetched last counts.

What is read. The specs: each document as the default branch holds it, what the open branches of the server hold beside it, the branches of this
clone and its checkout. An open branch is each branch that the server has, save the default one, whatever its name; of those that change the PRD's
folder the BRANCHES that come first are read, those named after an Epic of the PRD ahead of the others and then the newest, and the number of the
others is said, and apart from it that of the branches which git cannot list. Where the clone has no server, its own branches take the place of the
server's, and nothing is fetched. Where the specs are in no Git repository, and in a --folder, what stands there counts as merged: there is no branch,
no earlier version, and nothing of it is fetched. Where the `specifications` of such specs is a symbolic link, nothing is read, and there is no answer.
Of the code, the clones in the folders of --repos and beside the specs: the name of a repository in a document is compared, whole, with the names
of these clones, and never made into a path. A document is read only where it is a regular file of at most 4 MiB in UTF-8 that no link leads to.

What counts. Of each document the copy on the default branch counts, save one that is marked as unfinished there, and otherwise, of the finished
copies that wait, the one that was changed last. A copy counts for what its branch, or this clone, has changed itself since it left the default
branch: it is nothing where the default branch has held its text since, notes aside; notes where it differs in notes alone; unfinished by the line
`unfinished: true` in its head, and an epic.md by the lack of a mark that fits its text (document-lineage section 1); and waiting otherwise. An
epic.md that this clone alone holds is a change of the user where it is not finished, where the default branch has changed the file since, or where
an open branch holds another version. A branch of this clone counts for nothing where the server holds its last commit, and where the server has
deleted the branch and the default branch has changed the document since (_Copies). An Epic is each folder of the PRD that has a key and an epic.md
of its own by these rules; two folders with one key are none, and one that a merged epic.md names in `took_over:` leaves (heirs). A key is one of the
PRD's where it is the PRD's own and one number more, and, whatever it looks like, where a folder of the PRD has or had it, or `took_over:` names it.

What is behind, lineage.py's check says, with the answers in `accepted:` that the default branch holds (read_behind). Whether code is behind goes
by the history of the design on the default branch, against the implementation record (code_behind). Whether code is merged goes by the merged test
of implementation-format section 5, but for this (merged). Of a branch of the recorded name, here or on the server, only one that holds the recorded commit
shows anything of the work: another one can be a new start, what an earlier build left, or the same work rewritten. What shows the work is compared with the
default branch, and with the commits there that have the key in their title and were made after the work, and git need not find all of it: one state of it that
adds nothing is enough. A title with the key is enough by itself where nothing of the work is here, or where the work was pushed and the server says that it
has the branch no more, since what is left here can then stand behind what was merged. The code is not merged only where its branch still stands, on the
server or, never pushed, here, and git compared all of it, each time with a result; more than WORKS and TITLES allow is not compared. Everything else is
open. It is open too where a commit takes the work back, one that came after the work had reached the default branch, and not one that an Epic's own branch
brought along with it; a revert of a merge takes back all that this merge brought, a revert among it. After a fast-forward nothing shows which one it was, so
there it is open. Each Epic is read in the clone that holds its work (the_clone). The commit that a record names is found by its id alone: a tag or a branch
that has this id as its name never takes its place (held_commit).

What changes. A fetch moves refs under refs/remotes/origin/ and nothing else: no hook runs, no submodule is entered, no tag is taken, no ref is
removed, and git's own maintenance does not start. The specs are fetched first, then the clones of the code, AT_ONCE side by side: each for FETCH
seconds at most and all within FETCH_CODE. A clone that could not be fetched is read as it was fetched last, which a note says with the time of
that fetch; whether code is merged stays open there, unless the last state holds it. Every other read of git is git-read.py's inert one. No
document, no local branch and no checkout changes.

What follows from what is read (Rules). A fact is yes, no, or open with the points that keep it open, and a point bears on an answer where the answer can
differ in it; where Epics wait for each other in a circle, one can be named that changes nothing. The lines under `## Dependencies` lead from an
Epic to others, for sure or perhaps (dependency_lines.py); a key that another Epic took over stands for that one. The walk from an Epic goes along them and stops at each Epic that is built and merged in every repository that its record or its design
names. A first design waits for each Epic that is reached so and has no finished design, building for each whose code is not merged; one with
`code: none` is walked through and never waited for. A command that would write a document of which a finished version waits is not needed. While an open
branch holds an epic.md that is not finished, that branch stands in the place of each /product-workflows:epics command with its key. In a plain folder
nobody can tell what is behind: one point says so for all, no Epic is ready, and no command is named for one.

The answer is one JSON object. In it, Q is {quoted}, a text of somebody else; Tri is `yes`, `no` or `open`; a Step is {run}, a command, {merge: Q, in:
`specs` or Q}, a branch and its repository, or {do, name: Q or null}, one of the sentences TO_; D is `epic.md`, `ard`, `specification`, `design` or `record`,
and for a document above those its kind, such as `prd`; an ID is a point's. A document of an Epic that is an ARD has its `file`, a Q, beside it wherever it
is named, since an Epic can have several.
  v; read: {prd, ref: Q or null, commit, drafts}; notes: [{repo: `specs` or Q, why, last_fetch, names: [Q] where some belong to it}]. On a note that a clone
    could not be fetched, names holds the name of its folder where several clones of this repository are read, and is not there otherwise.
  epics: {KEY: Epic} of those that were asked about and of each on which one of them depends or for which it waits: {title: Q, status: `active`, `without
    code` or `taken over`, by: the Epic that took it over, asked, stands: `not written`, `drafted`, `specified`, `designed` or `built`, code: {step, in the
    words of the report, repos: [{name: Q, branch: Q or null, merged: Tri, behind: Tri}]} or null, documents: {D: Doc, `ard`: [Doc]}, needs: [{run, why,
    waits}], ready, built, current: each Tri, done, settled, next: Step or null, then: the Step after one that brings a document up to date, waits: what an
    Epic waits for whose next step is no command for it, implement_waits: what building waits for as long as there is code to write, depends: [{on, line: Q}],
    changed_waits, notes, points: [ID], requests}. One that was taken over has title, status, by and asked alone. notes: a sentence on each thing that is
    odd about it. An answer that counts for nothing has one, save an answer on the very version from which the document was built: it was given before the
    document was built anew, and hides nothing. requests, [{id, by, of, document, at, words: Q, state, branch, step}], is there only while epic-requests.py
    lets its states be shown.
  Doc: {state: `merged`, `waits`, `not handed off` or `not written`, copies: [{branch, by, on: `server`, `clone` or `checkout`, is: `waits`, `not handed off`,
    `change of the user`, `unfinished` or `notes`, why}] beside the one on the default branch, behind: Tri or null, behind_of: [{of, document}], accepted:
    [{of, document, in: D, by: Q or null}], the answers by which alone it is not behind, step, questions: how many are open}. of and document are both null
    where the answer accepts a document that does not say what it was built from: it names none above it. by: the author that the commit of the answer states,
    null where the history of the clone is cut short there or git does not say.
  A wait: {for: `design`, `code`, `document`, `branch`, `repository` or `point`, epic, document, repo, branch, merge: whether it has to be merged, step, point}.
  changed_waits: {came, went: [{key, line: Q}], worded: [Q], code_none: `came`, `went` or null}, or null: the lines about waiting that have changed since the
    Epic's newest specification or design was built.
  order: [KEY]; circles: [{epics, lines: [{epic, at, keys, line: Q}], opens: [Step]}].
  points: [{id, case: one of CASES, key: that a line leaves open, claimed_by, epics, about, cause, line: Q or null, document, repo, question, step, bears: of
    BEARS, because: the points that alone keep this one open}]. The first of `epics` is the one that it is about.
  above: {ard: Doc, specification: Doc} of the PRD, each with notes: a sentence on each answer about it that counts for nothing; shared: one command for all the Epics asked about whose next step is /product-workflows:epics; once: [{of,
    document, step, epics}], what brings a document up to date and is the next step of several of them.
  without_epic: {requirements: [{id, text: Q, planned_for, covered_by, step}], partly: [{id, text, planned_for, step}], metrics: [id]}.
With --for build it holds v, read, notes and build: {epic, ask: whether there is anything to ask, recommend_stop, missing: [{epic, title, far, repos: [{name,
branch}], step, waits}], without_code: [{epic, title}], points, waited: the points that only a missing one waits for, again: the command that starts this run
again}. With --for review it holds v, read, notes and review: {order, findings: [{what: `circle`, `circle open` or `line`, case, key, claimed_by, epics,
lines, says, point, because}]}.

Whatever comes out of a document, a branch's name or a person's stands in the answer in a field `quoted` alone, on one line and cut (quoted); a
command is built from fixed names, fixed sentences and keys (command); and no address of a repository is ever printed, only the last part of it
(slug).

Exit 0: <dir>/epic-needs.json holds the answer, a new file for the user alone, and its path is the one line on stdout. Exit 2: nothing was
written, and stderr holds one line, "epic-needs: not run (<WHY>: <sentence>)", <WHY> one of WHYS; where the specs could not be fetched, the sentence ends
with the time of their last fetch. The program ends itself after WHOLE seconds, with NO_ANSWER, and leaves no process of git and no file behind. Nothing
that git printed is ever in that line.

--speed makes a PRD with 60 Epics, each with a merged epic.md, specification and design, 20 of them built in two repositories, and takes the time of one
call `answer` for it without a fetch, from its start to its end. Exit 1: the call took longer than <seconds>. Exit 0: it did not. Exit 2: nothing was
measured, as where the file of the self-test, which makes that PRD, is not there: it is not shipped with the plugin.
Python standard library only, 3.9 on; whether code is merged is compared in full with git 2.38 or newer.
"""

from __future__ import annotations

import collections
import concurrent.futures
import contextlib
import dataclasses
import datetime
import functools
import hashlib
import importlib.util
import json
import os
import re
import signal
import stat
import subprocess
import sys
import tempfile
import time
import types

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
SELFTEST_FILE = os.path.join(HERE, "..", "..", "..", "scripts", "selftests", "epic_needs_selftest.py")
RESULT = "epic-needs.json"
V = 1             # the number of the answer's shape: it changes where a field goes, or a value comes where a caller knows all of them
FETCH = 40        # seconds for one clone, the question which branches its server has included
FETCH_CODE = 110  # and for all of them, the specs among them; ending a call that hangs can take ten more
WHOLE = 270       # seconds in all; a caller waits 300
AT_ONCE = 8       # clones fetched, and calls of git made, side by side
BRANCHES = 1000   # open branches whose documents are read
TITLE = 160       # characters of a title or a name in the answer
LINE = 300        # and of a line of a document
ORIGIN = "refs/remotes/origin/"
UNKNOWN = "unknown repository"
WHYS = ("USAGE", "VERSION", "BAD_KEY", "NO_SPECS", "UNREADABLE", "AMBIGUOUS", "EPIC", "NOT_FOUND", "NO_EPICS", "NO_ANSWER", "INTERNAL")


class Stop(Exception):
    """There is no answer. why: one of WHYS; str() is one sentence, in words of this program and of those beside it alone."""

    def __init__(self, why, sentence):
        super().__init__(sentence)
        self.why = why


def _script(file):
    """A script beside this one, loaded once."""
    name = "dw_%s_for_needs" % re.sub(r"\W", "_", file[:-3])
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, file))
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


try:  # the reader of a PRD, with the scripts that it is built on; the lines about waiting; the requirements; and the inert read of git
    R, D, E = map(_script, ("epic-requests.py", "dependency_lines.py", "epic-coverage.py"))
    F, S, L = R.F, R.S, R.L
    G = S._reads()
except Exception:
    if __name__ != "__main__":
        raise
    print("epic-needs: not run (INTERNAL: a script beside it cannot be loaded)", file=sys.stderr)
    sys.exit(2)


# ---- the time ---------------------------------------------------------------------------------------------------------------------

_BUSY = [0, False]  # how many parts are under way that the end of the time does not cut short, and whether it came in one of them


def _no_answer():
    return Stop("NO_ANSWER", "the program gave no answer within its time")


@contextlib.contextmanager
def in_time(seconds):
    """Ends what runs in it with the Stop NO_ANSWER once <seconds> are over, whatever it is waiting for. For the main thread, which alone gets
    signals, and never one within another."""
    def over(*_):
        if _BUSY[0]:
            _BUSY[1] = True
        else:
            raise _no_answer()
    if seconds <= 0:
        raise _no_answer()
    before = signal.signal(signal.SIGALRM, over)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, signal.SIG_DFL if before is None else before)
        _BUSY[1] = False


@contextlib.contextmanager
def _undisturbed():
    """A part that ends by limits of its own, which lie before the end of the time, so that whatever it has started is ended by it: that end comes
    behind it."""
    _BUSY[0] += 1
    try:
        yield
    finally:
        _BUSY[0] -= 1
    if _BUSY[1] and not _BUSY[0]:
        _BUSY[1] = False
        raise _no_answer()


class Clock:
    """How long the program may still take, and how long of that it may still fetch."""

    def __init__(self, whole=None):
        self._end = time.monotonic() + (WHOLE if whole is None else whole)
        self._fetches, self._until = FETCH_CODE, 0.0

    def left(self):
        """The seconds that are left of all."""
        return max(0.0, self._end - time.monotonic())

    @contextlib.contextmanager
    def fetching(self):
        """Clones are fetched meanwhile: the seconds that it takes are gone from FETCH_CODE."""
        began = time.monotonic()
        self._until = min(began + self._fetches, self._end)
        try:
            yield
        finally:
            self._fetches -= time.monotonic() - began

    def cap(self):
        """The seconds that a fetch which begins now may take."""
        return min(FETCH, self._until - time.monotonic())


def _side_by_side(work, items):
    """[work(item)] for <items>, in their order, AT_ONCE at a time. Once one has failed, or the time is over, no more begin, and those under way
    end by their own limit."""
    pool = concurrent.futures.ThreadPoolExecutor(AT_ONCE)
    try:
        return list(pool.map(work, items))
    finally:
        pool.shutdown(wait=True, cancel_futures=True)


def _stamp(seconds):
    """An instant as the answer writes it."""
    return datetime.datetime.fromtimestamp(seconds, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _seconds(stamp):
    """The seconds of an instant that _stamp(), or a run in an `at:`, wrote."""
    return datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()


# ---- texts of others, commands, and the name of a repository -------------------------------------------------------------------------

COMMANDS = ("/product-workflows:epics", "/product-workflows:create-ard", "/product-workflows:specify", "/product-workflows:update-spec",
            "/dev-workflows:design", "/dev-workflows:implement", "/dev-workflows:conformance", "/dev-workflows:fix")
_EPICS, _ARD, _SPECIFY, _UPDATE, _DESIGN, _IMPLEMENT, _CHECK, _FIX = COMMANDS
SEVERAL = COMMANDS[:1]  # those that take more than one key today
SENTENCES = ("Open the circle between these Epics",)  # what may stand behind the keys


def quoted(text, most):
    """A text of somebody else as the answer holds it: on one line, without a character that shows nothing or turns others, and with at most
    <most> characters, an ellipsis at the end of a cut."""
    said = F.one("".join(c if not F.unseen(c) else " " if c.isspace() else "" for c in text))
    return {"quoted": said if len(said) <= most else said[:most - 1].rstrip(" ") + "\u2026"}


def command(name, keys, sentence=None):
    """The step that runs one of COMMANDS on <keys>, with one of SENTENCES behind them or none. The keys are those of the PRD and of its Epics,
    which a folder has; one that is no key at all, and any other word, is an error of this program and gives no command."""
    keys = [keys] if isinstance(keys, str) else list(keys)
    if name not in COMMANDS or not keys or len(keys) > 1 and name not in SEVERAL or not all(map(R.is_key, keys)) or sentence is not None and sentence not in SENTENCES:
        raise ValueError("no command of this program")
    return {"run": " ".join([name, *keys, *(['"%s"' % sentence] if sentence else [])])}


def slug(address):
    """The name of a repository by its address: the last part of its path, less `.git`, "" where it has none. What stands before it can hold a
    password and is never given out; so a part with a character that belongs to a host or a user is no name."""
    web = re.match(r"[A-Za-z][A-Za-z0-9+.-]*://[^/]*", address)
    far = None if web else re.match(r"(?:[^/:@]*@)?(?:\[[^\]/]*\]|[^/:@]+):", address)
    path = address[(web or far).end():] if web or far else address
    if web and re.match(r"(?i)https?:", address):
        path = re.split(r"[?#]", path)[0]
    path = re.sub(r"(?:/\.git)?/*$", "", path.rstrip("/"))
    name = path.rpartition("/")[2].removesuffix(".git")
    return "" if name in (".", "..", "~") or re.search(r"[:@]", name) else name


def repo_name(address):
    """How the answer calls the repository at an address, or in a folder."""
    return slug(address) or UNKNOWN


# ---- the data between the two halves --------------------------------------------------------------------------------------------------

Named = collections.namedtuple("Named", "key document file")
Named.__doc__ = """A document as others name it: the key of its folder, None where nobody can tell it; what the answer calls it (_called), or for one that is no
document of an Epic its kind in lineage-kinds.json, such as `prd`; and its file."""

Note = collections.namedtuple("Note", "repo why last_fetch names", defaults=(None, ()))
Note.__doc__ = """What is said ahead of the answer. repo: `specs`, or the name of a repository of the code, which a document gave; why: a sentence of this program;
last_fetch: when the clone was fetched last, None where nobody can tell or it is no matter of a fetch; names: texts of others that belong to it, such as two folders, or
that of the clone that could not be fetched where several of one repository are read."""

Check = collections.namedtuple("Check", "at day missing contradicts")
Check.__doc__ = """What the record of the last check says: the instant at which it began, None without one that holds; its day; and how many requirements it found
missing, and how many contradicted, each None where the record does not say so."""


@dataclasses.dataclass(frozen=True)
class Open:
    """What keeps a fact open, as the reading half finds it, or a rule. A point of the answer is made of it, or of several with one cause."""
    case: str                 # one of CASES
    cause: str = ""           # which of the ways in which the case comes about, a word of this program that stands where the Open is made
    key: str | None = None    # the Epic, or the PRD, that it is about; None for one that stands for all of them
    document: str | None = None
    file: str | None = None
    of: tuple = ()            # each Named above the document from which the question comes
    items: tuple = ()         # the ids of what moved there, such as [AD#7], and nothing of its text
    repo: str | None = None   # the repository of the code, by the name in the record
    path: str | None = None   # of what was not read, from the top of the specs
    why: str | None = None    # why it was not read
    about: str | None = None  # the key that a line leaves open, or that several Epics claim; of the branches that were not read, their number
    claimed: tuple = ()       # the Epics that can have the place of that key
    line: str | None = None   # the words of the line
    at: int | None = None     # and its number in the text
    epics: tuple = ()         # those of a circle
    because: tuple = ()       # each Open that alone keeps this one open
    on_server: bool = False   # of code: whether the server still has a branch of the recorded name, so that it can be deleted there


@dataclasses.dataclass(frozen=True)
class Tri:
    """A fact that is `yes`, `no`, or `open` with what keeps it open."""
    is_: str
    points: tuple = ()


YES, NO = Tri("yes"), Tri("no")
PLAIN = Open("not read", "plain")  # there is no earlier version of any document: one point for all of them, and for the code


@dataclasses.dataclass
class Copy:
    """One copy of a document."""
    where: str              # default; server, an open branch, one of the clone's own where it has no server; clone, a branch of this clone; checkout, what is not committed
    branch: str | None
    commit: str | None      # the last one of the branch
    by: str | None          # who made it
    at: int | None          # when, in seconds; of the checkout, the time that the file bears
    text: str | None        # with the line ends of Unix and no byte order mark, None where it was not read
    kind: str               # merged, waits, not handed off, change of the user, unfinished, notes; or not read, which is another version as far as anybody can tell
    why: str | None = None  # of a change of the user, the reason and what the user can do; of one that was not read, why
    path: str = ""          # from the top of the specs


@dataclasses.dataclass
class Document:
    """One document of an Epic, or of the PRD."""
    name: str               # what the answer calls it (_called)
    file: str
    path: str               # of the copy that counts, from the top of the specs; where none does, the place that it would have
    text: str | None        # of the copy that counts, None where none does or it was not read
    unread: str | None      # why the one that counts was not read
    copies: tuple           # every Copy, that of the default branch first where there is one; of --drafts, that of the checkout in its place
    state: str              # merged, waits, not handed off, not written: that of the copy that counts
    behind: Tri | None = None   # whether it is behind what stands above it; None of one that is not merged
    behind_of: tuple = ()   # each Named above it that has changed so that it is behind
    accepted: tuple = ()    # (the Named above it, None where it does not say what it was built from, the Named that holds the answer, who committed the answer) of each answer by which alone it is not behind
    void: tuple = ()        # (the Named above it, the Named that holds the answer, the version that it names) of each answer that counts for nothing there
    questions: int = 0      # its open `- [ ]`


@dataclasses.dataclass(frozen=True)
class Block:
    """One entry of an implementation record."""
    repo: str               # "" where it names none
    branch: str | None      # None where it names none, or one that no command may hold
    commit: str | None      # as it is recorded, None where that has not the shape of one
    pushed: bool
    at: str | None          # the instant, None without one that holds
    day: str                # the day in its heading, by the writer's own clock
    command: str            # implement or fix
    place: int              # among the entries of the file, from 0


@dataclasses.dataclass
class Code:
    """The code of an Epic in one repository."""
    name: str               # as the record or the design gives it
    clone: str | None       # the folder of its clone
    ref: str | None         # its default branch in full, None where nobody can tell it
    fetched: bool | None    # whether it was fetched now, None where nothing was to be fetched
    merged: Tri
    behind: Tri
    branch: str | None      # of the latest entry for it


@dataclasses.dataclass
class OneEpic:
    """An Epic, by the epic.md that counts. Where none does, `title` and `head` come from the copy that was changed last, and nothing is worked out from it."""
    key: str
    folder: str             # from the top of the specs
    title: str
    head: dict              # target, assignee and workitem_key out of its head, and goal, the text of that section; None for one that it has not
    documents: dict         # {"epic.md", "specification", "design", "record": a Document, "ard": [Document], by the names of their files}
    lines: list             # what dependency_lines.py reads under `## Dependencies`
    no_code: bool           # `code: none`
    took_over: tuple        # the keys that it took over, by a merged epic.md alone; also those that one of these had taken over whose folder is gone
    blocks: list            # the entries of its implementation record, in the order of the file
    repos: list             # its Code, those of the record first and then those that its design alone names
    check: Check | None     # of its _conformance.md on the default branch
    changed_on: list        # for the owner: {"document", "branch", "name", "email", "at", "finished", "held_before"} of each document that an open branch has changed itself
    before: str | None = None   # the epic.md that its newest specification or design was built from (read_before); None where nobody can tell


@dataclasses.dataclass
class Facts:
    """What was read of a PRD: all that the rules go by."""
    prd: str                # its key
    plain: bool             # whether the specs are read as a plain folder
    drafts: bool
    epics: dict             # {key: OneEpic}, by their numbers, one that another took over among them
    documents: dict         # {"ard", "specification", "prd": Document} of the PRD
    notes: list
    left_out: int           # open branches that change the PRD's folder and were not read
    requirements: dict | None   # inventory() of epic-coverage.py; None where the PRD states no live requirement or was not read
    table: Document         # _coverage.md of the default branch
    requests: list          # the requests that epic-requests.py works out, once its states may be shown
    ref: str | None = None      # the default branch of the specs, None in a plain folder
    commit: str | None = None   # and its commit
    unlisted: int = 0           # open branches of which git cannot list what they hold of the PRD
    keys: frozenset = frozenset()   # every key by which a line can name an Epic of the PRD, whatever it looks like: that of each folder which is or was an Epic's here, and each that was taken over


# ---- fetching -------------------------------------------------------------------------------------------------------------------------

NOT_FETCHED = "It could not be fetched, so this is what was fetched last."
FLAGS_OF_A_FETCH = ("--quiet", "--refmap=", "--no-prune", "--no-tags", "--no-recurse-submodules")  # after-merge.py's FETCH says why
Fetched = collections.namedtuple("Fetched", "ok heads note")
Fetched.__doc__ = """What came of a fetch. ok: whether it was made; None where nothing was to be fetched. heads: the names of the branches that the server has, None where it
did not say. note: the Note where it failed."""


@dataclasses.dataclass
class Place:
    """A clone that is to be fetched."""
    name: str                       # `specs`, or the repository's
    root: str
    ref: str | None                 # its default branch in full, None where nobody can tell it
    branches: tuple | None = None   # those that are fetched beside it where the server has them; None: all


def fetch_all(specs, clones, clock):
    """{root: Fetched}: brings the Place <specs>, None for none, and then each Place of <clones> to where their servers are. Which clones there are
    can hang on the specs, so a caller may make one call for each; the clock counts both."""
    out = {}
    with _undisturbed(), clock.fetching():
        for places in ([specs] if specs else [], clones):
            out.update(zip([place.root for place in places], _side_by_side(lambda place: _fetch(place, clock), places)))
    return out


def _fetch(place, clock):
    """Asks the server which branches it has, then fetches those that <place> names, both within the seconds that one fetch may take."""
    end = time.monotonic() + clock.cap()
    left = lambda: end - time.monotonic()
    try:  # what the clone alone answers takes no time that counts
        read = G.inert(place.root, S._env("GIT_SSH", "GIT_ASKPASS", "GIT_ALLOW_PROTOCOL"), timeout=5)
        quick = lambda sub, *args: G.run(read, sub, *args, capture_output=True, timeout=5)
        if not quick("config", "--get", "remote.origin.url").stdout.strip() or not (place.ref or "").startswith(ORIGIN):
            return Fetched(None, None, None)
        head = quick("rev-parse", "--git-path", "FETCH_HEAD").stdout.removesuffix(b"\n")
    except (OSError, G.NotRun, subprocess.TimeoutExpired):
        return Fetched(False, None, Note(place.name, NOT_FETCHED))
    head = os.path.join(place.root, os.fsdecode(head))
    # the inert read less what keeps it from any server; a prompt stays off, since nobody could answer it
    env = {name: value for name, value in read.env.items() if name not in L._STOPS_A_FETCH}
    env.update({name: os.environ[name] for name in L._STOPS_A_FETCH if name in os.environ}, GIT_TERMINAL_PROMPT="0")

    def ask(sub, *args, out=subprocess.DEVNULL):  # ask_origin puts `git -C <root>` in front itself, and ends what hangs with all that it started
        return left() > 0 and S.ask_origin(place.root, G.argv(read, sub, *args, settings=L._NO_MAINTENANCE)[3:], left(), out, env)
    before = _seen(head)
    with tempfile.TemporaryFile() as said:
        ok = ask("ls-remote", "--heads", "origin", out=said)
        said.seek(0)
        rows = said.read().decode("utf-8", "surrogateescape").splitlines() if ok else []
    heads = {row.partition("\t")[2][len("refs/heads/"):] for row in rows if "\trefs/heads/" in row}
    if ok:
        names = ["*"] if place.branches is None else dict.fromkeys([place.ref[len(ORIGIN):], *(name for name in place.branches if name in heads)])
        ok = ask("fetch", *FLAGS_OF_A_FETCH, "origin", *("+refs/heads/%s:%s%s" % (name, ORIGIN, name) for name in names))
    if ok:
        return Fetched(True, heads, None)
    _put_back(head, before)
    return Fetched(False, None, Note(place.name, NOT_FETCHED, _last_fetch(read, head, place.ref)))


def _seen(path):
    """(the bytes, the times) of FETCH_HEAD before a fetch, None where it is no file."""
    with contextlib.suppress(OSError):
        there = os.lstat(path)
        if stat.S_ISREG(there.st_mode):
            with open(path, "rb") as fh:
                return fh.read(), (there.st_atime_ns, there.st_mtime_ns)
    return None


def _put_back(path, before):
    """git empties FETCH_HEAD as it begins, and a fetch that fails leaves it so. It gets back what stood there, with its time. One that is not empty
    is somebody else's by now, and stays."""
    with contextlib.suppress(OSError):
        there = os.lstat(path)
        if not stat.S_ISREG(there.st_mode) or there.st_size:
            return
        if before is None:
            os.unlink(path)
            return
        if before[0]:
            with open(path, "r+b") as fh:
                fh.write(before[0])
        os.utime(path, ns=before[1])


def _last_fetch(read, head, ref):
    """When a clone was fetched last: the time of FETCH_HEAD where it is not empty, else that of the newest entry which git noted for the default
    branch; None where neither tells."""
    with contextlib.suppress(OSError):
        there = os.lstat(head)
        if stat.S_ISREG(there.st_mode) and there.st_size:
            return _stamp(there.st_mtime)
    with contextlib.suppress(OSError, subprocess.TimeoutExpired):
        r = G.run(read, "log", "-g", "-1", "--date=unix", "--format=%gd", ref, "--", capture_output=True, timeout=5)
        at = re.search(rb"@\{([0-9]+)\}", r.stdout)
        return _stamp(int(at[1])) if at else None
    return None


# ---- clones ---------------------------------------------------------------------------------------------------------------------------

def git(root, *args):
    """What git printed, or None where it failed."""
    try:
        return S.git(root, *args)
    except S.Stop:
        return None


def held_commit(ask, short):
    """The full id of the one commit whose id begins with <short>, as a record names it; None where a clone holds none, or several. <ask>: a function that gives what git printed for its words, None where
    it failed. The id is never looked up as a name, which git would take a tag or a branch for."""
    ids = dict.fromkeys((ask("rev-parse", "--disambiguate=" + short) or "").split()) if short else ()  # one that is packed and loose can come twice
    found = [one for one in ids if (ask("cat-file", "-t", one) or "").strip() == "commit"]
    return found[0] if len(found) == 1 else None


def default_ref(root):
    """The full name of origin's default branch as the clone remembers it; without an origin, of the clone's own; or None."""
    own = not (git(root, "config", "--get", "remote.origin.url") or "").strip()
    told = (git(root, "symbolic-ref", "--quiet", ORIGIN + "HEAD") or "").strip()
    for ref in ([] if own else [told]) + [("refs/heads/" if own else ORIGIN) + name for name in ("main", "master")]:
        if ref and git(root, "rev-parse", "--verify", "--quiet", ref + "^{commit}"):
            return ref
    return None


def clones(places, wanted):
    """{name: [folder]} of the repositories <wanted> among the clones that stand in the folders <places>, each a folder with a .git of its own; of several, first the one that the steps 3 to 6 of
    `workflows-core:components` section 1 take. A name out of a document is only compared here, whole, with those of the clones: no path is made of it, and one that no clone has leads nowhere."""
    found, met = {}, set()
    for place in places:
        try:
            names = sorted(os.listdir(place))
        except OSError:
            continue
        for there in names:
            folder = os.path.join(place, there)
            if os.path.exists(os.path.join(folder, ".git")) and os.path.realpath(folder) not in met:
                name = slug((git(folder, "config", "--get", "remote.origin.url") or "").strip()) or there
                if name in wanted:
                    met.add(os.path.realpath(folder))
                    found.setdefault(name, []).append(folder)
    there = os.path.basename
    rank = lambda name, at: (os.path.isdir(os.path.join(at, ".git")), there(at).endswith("-repo"), there(at).endswith(("_repo", "_fast")), there(at) == name, there(at))
    return {name: sorted(folders, key=lambda at: rank(name, at), reverse=True) for name, folders in found.items()}


def the_clone(folders, block):
    """Which of the clones of one repository, in the order of clones(), holds the work of an entry (step 2 there, and between its two parts one that has the commit alone): one whose own branch holds the recorded commit, else one that has the commit, since
    work that was never pushed stands nowhere else, else one that has a branch of that name, and the first of them where none does."""
    if len(folders) == 1:
        return folders[0]
    own = "refs/heads/%s" % block.branch
    commits = {at: held_commit(functools.partial(git, at), block.commit) for at in folders}
    holds = [lambda at: block.branch and commits[at] and git(at, "merge-base", "--is-ancestor", commits[at], own) is not None,
             commits.get,
             lambda at: block.branch and git(at, "rev-parse", "--verify", "--quiet", own + "^{commit}")]
    return next((at for held in holds for at in folders if held(at)), folders[0])



# ---- a document's text ----------------------------------------------------------------------------------------------------------------

FILES = {"epic.md": "epic.md", "specification.md": "specification", "design.md": "design", "implementation.md": "record", "_conformance.md": "check"}
ABOVE = ("ard.md", "specification.md")  # the documents of the PRD that an Epic can wait for
TWICE = "Two folders have the key %s, so neither of them is an Epic here."
NO_REQUIREMENT = "The PRD states no live requirement."
LINKED = "The PRD's folder in the checkout lies behind a symbolic link, so nothing was read there."
MODULE = "it is a submodule, which is another repository's"
UNREADABLE_COVERS = "The `## Covers` of %s cannot be read, so it counts as covering nothing."
# What the user can do with an epic.md that is a change of theirs.
UNFINISHED = "It is not finished: finish it, or take it back."
MOVED = "The default branch has changed this file since: bring the two together."
OTHER = "An open branch holds another version of it: bring the two together."


def _called(file):
    """What the answer calls the document of an Epic that has this file, `check` for the record of the last check, None for any other file."""
    return FILES.get(file) or ("ard" if L.kind_of(file) == "ard" else None)


def _read(specs, handle):
    """(the text of a document, None), its line ends those of Unix and no byte order mark in front, or (None, why it was not read)."""
    text, why = specs.text(handle)
    return None if text is None else text.removeprefix("\ufeff").replace("\r\n", "\n"), MODULE if why and handle[0] == "other" else why  # git holds nothing else that is neither a file nor a link


def _head(text):
    """The plain keys in the head of a document."""
    found = (L._FIELD.match(line) for line in L._parted(text)[0])
    return {m[1]: L._scalar(m[2]) for m in found if m and m[2]}


@functools.lru_cache(maxsize=4096)
def _kept(file, text):
    """The lines of a document without its notes, as lineage.py tells them, and without blank ones."""
    return tuple(L.close(L.plain(file, text.encode("utf-8", "surrogatepass"))))


@functools.lru_cache(maxsize=4096)
def _asked(file, text):
    """The open questions of a document, each by its words: its open `- [ ]` outside `## Engineering review` and `## Refinement notes`, and of an
    epic.md those under a heading *Open questions* alone, since a criterion there can have a box too."""
    kind, lines = L.kind_of(file), L._strip_frontmatter(text).split("\n")
    code, notes, asks, out = L._code(kind, lines) if kind else (), None, None, []
    for n, line in enumerate(lines):
        if n in code:
            continue
        heading = L.HEADING.match(line)
        if heading:
            depth = len(heading[1])
            notes = None if notes and depth <= notes else notes
            asks = None if asks and depth <= asks else asks
            if re.match(r"##\s+(?:Engineering review|Refinement notes)\b", line):
                notes = depth
            elif re.match(r"#{2,6}\s+Open questions\b", line):
                asks = asks or depth
            continue
        box = re.match(r"\s*[-*+]\s+\[ \]\s+(.*)", line)
        if box and not notes and (asks or file != "epic.md"):
            out.append(F.one(box[1]))
    return tuple(out)


def _closed(file, old, new):
    """The open questions of <old> that are ticked or gone in <new>, with how often."""
    return collections.Counter(_asked(file, old)) - collections.Counter(_asked(file, new))


def _notes_alone(file, old, new):
    """Whether <new> differs from <old> in no more than notes. A copy that closes an open question is a revision."""
    return old is not None and _kept(file, old) == _kept(file, new) and not _closed(file, old, new)


def _took_in(file, old, new, now):
    """Whether <now> holds what made <new> out of <old>, notes aside."""
    return _kept(file, now) == _kept(file, new) and not (old is not None and _closed(file, old, new) & collections.Counter(_asked(file, now)))


def _holds_notes(old, new, now):
    """Whether <now> holds each change that made <new> out of <old>, line by line."""
    old, new, now = (collections.Counter(line.strip() for line in text.split("\n") if line.strip()) for text in (old, new, now))
    return all(now[line] >= new[line] for line in new - old) and all(now[line] <= new[line] for line in old - new)


def _marks(text):
    """The marks of a finished epic.md as they stand in its head."""
    lines, _, places = L._marks(text)
    return [lines[n] for n in places]


def _finished(file, text, merged=()):
    """Whether the run that wrote a document is over. An epic.md says so by a mark that fits its text, and needs none where it differs from one of
    the <merged> texts by saved answers alone; every other document is finished unless its head says `unfinished: true`, whatever else stands there."""
    if file != "epic.md":
        return not L._unfinished(text)
    return L.marked(text) or any(old is not None and L.unsaved(old) == L.unsaved(text) and _marks(old) == _marks(text) for old in merged)


# ---- rules 1 and 2: the Epics, and which copy of a document counts ----------------------------------------------------------------------

def read_specs(root, ref, prd=None, epics=(), folder=None, heads=None):
    """epic-requests.py's Specs as this program goes by it: every open branch, those that name an Epic of the PRD first, with what they hold beside
    the Epics; compared with the default branch as it stands, since _Copies tells what it has held; and an Epic's folder without the prefix too. <ref>:
    the default branch in full. <heads>: the branches that the server has, None where it was not asked or did not say."""
    names = D._of_the_prd(prd + "-1" if prd else epics[0])
    try:
        return R.Specs(root, ref, epics=tuple(epics), prd=prd, fetch=False, kinds=None, reads=(BRANCHES, lambda name: bool(names and names.search(name))),
                       beside=True, heads=heads, passes=False, loose=True, folder=folder)
    except R.Stop as why:
        if why.why == "NOT_FOUND" and not folder:
            where = "on the default branch of the specs" if ref else "in the specs"
            raise Stop(why.why, "no PRD %s was found %s" % (prd, where) if prd else "no PRD with the Epic %s was found %s" % (epics[0], where))
        raise Stop(why.why or "UNREADABLE", str(why))


State = collections.namedtuple("State", "order commit at day text there")
State.__doc__ = """What the default branch held of a document after one of the commits that changed it: the commit's place in Specs' log, 0 the newest; the commit; when it
was made, in seconds; its day, None where the history that is here begins with it; the text, None where it was not read; and whether the document stood then."""


class History:
    """The default branch's own line of commits, its first parents, as far as the clone holds it. A plain folder has none."""

    def __init__(self, specs):
        self.specs = specs
        said = (specs._ask("log", "--first-parent", "--format=%H %ct", specs.commit) or "").split() if specs.git else []
        self.line = {commit: (n, int(at)) for n, (commit, at) in enumerate(zip(said[::2], said[1::2]))}
        self._later, self._states = {}, {}

    def since(self, base, commit):
        """Whether a commit of the line came to it after another branch left it at <base>; of a branch that shares no commit with it, every one."""
        if base is None:
            return True
        if base in self.line:
            return self.line[commit][0] < self.line[base][0]
        if base not in self._later:  # one that a merge brought in: the line got it with that merge
            self._later[base] = frozenset((self.specs._ask("rev-list", "--first-parent", self.specs.commit, "^" + base) or "").split())
        return commit in self._later[base]

    def states(self, key, file):
        """[State] of a document, the newest first, whatever the folder of its Epic was called."""
        if (key, file) not in self._states:
            versions = self.specs.versions(key, file)
            self.specs.load(handle for version in versions for handle in version.held)
            self._states[key, file] = [State(v.order, v.commit, self.line[v.commit][1], v.day, _read(self.specs, v.held[0])[0] if v.held else None, bool(v.held)) for v in versions]
        return self._states[key, file]

    def held(self, key, file, base):
        """The texts that the default branch has held since a branch left it at <base>."""
        return [state.text for state in self.states(key, file) if state.text is not None and self.since(base, state.commit)]

    def changed(self, key, file, base):
        """Whether the default branch has changed a document since: its text, not the name of its folder."""
        states = self.states(key, file)
        return any(self.since(base, state.commit) and (n + 1 == len(states) or (states[n + 1].text, states[n + 1].there) != (state.text, state.there)) for n, state in enumerate(states))


Side = collections.namedtuple("Side", "where branch commit base name email at gone held")
Side.__doc__ = """What stands beside the default branch: a branch, or the checkout. where: as of a Copy; branch: its name; commit: its last, of the checkout the one that it
stands on; base: where it left the default branch, None where the two share no commit; name, email, at: who made the last commit, and when; gone: whether it is a branch of this
clone that was pushed as it stands and that the server has deleted since; held: {(key, file): [(path, handle)]} of the documents that may be its own."""


class _Copies:
    """The documents of a PRD, each with the copies that stand beside the one on the default branch, by the rules that the head of this file gives."""

    def __init__(self, specs, history, heads, drafts, clock):
        self.specs, self.history, self.heads, self.clock = specs, history, heads, clock
        self.prd = specs.prd[0]
        self.notes, self.changed = [], {}   # changed: {key: [an entry of OneEpic.changed_on]}
        self.found = {}                     # {(key, file): [Copy]} of all that is not the default branch's
        self.merged = {}                    # {(key, file): (path, handle)} of the default branch
        self.instead = {}                   # the same of the epic.md files in the checkout, with --drafts
        self._on = {}
        self.shut = any(os.path.islink(os.path.join(specs.top, *specs.parents[0].split("/")[:n])) for n in range(1, specs.parents[0].count("/") + 2))
        here = {} if self.shut else specs.here
        linked = {} if self.shut else self._linked_here()
        if self.shut and specs.git:
            self.notes.append(Note("specs", LINKED))
        self.twice = self._twice(specs.merged) | (self._twice(here) if drafts else set())
        self.merged.update(self._one_of_each(specs.merged))
        self.merged.update({(self.prd, file): ("%s/%s" % (specs.prd[1], file), handle) for file, handle in specs.whole.documents.items()})
        linked_there = self._linked([specs.commit])[specs.commit] if specs.git else linked
        for key, held in linked_there.items():
            self.merged.setdefault((key, "epic.md"), held)
        if drafts:
            self.instead = {at: held for at, held in self._one_of_each(here).items() if at[1] == "epic.md"}
            self.instead.update({(key, "epic.md"): held for key, held in linked.items() if (key, "epic.md") not in self.instead})
        specs.load([handle for (_, file), (_, handle) in (*self.merged.items(), *self.instead.items()) if _called(file) or file in ("prd.md", "_coverage.md")])  # in one call of git
        if specs.git:
            self._look(here, linked, linked_there, drafts)

    # ---- what stands where

    def _twice(self, epics):
        """The keys that more than one folder with an epic.md has."""
        out = set()
        for key, folders in epics.items():
            folders = [folder.path for folder in folders if "epic.md" in folder.documents]
            if len(folders) > 1:
                out.add(key)
                self.notes.append(Note("specs", TWICE % key, None, tuple(folders)))
        return out

    def _one_of_each(self, epics):
        """{(key, file): (path, handle)} of the Epics, those left out that two folders are."""
        return {(key, file): ("%s/%s" % (folder.path, file), handle) for key, folders in epics.items() if key not in self.twice
                for folder in folders if "epic.md" in folder.documents for file, handle in folder.documents.items()}

    def _held(self, epics):
        """{(key, file): [(path, handle)]} of the documents in [(key, Folder)], of the PRD those in ABOVE."""
        out = {}
        for key, folder in epics:
            for file, handle in folder.documents.items():
                if key not in self.twice and (file in ABOVE if key == self.prd else _called(file)):
                    out.setdefault((key, file), []).append(("%s/%s" % (folder.path, file), handle))
        return out

    def _is_linked(self, path):
        """The key of an Epic of this PRD that the name of a folder holds, or None. Without the prefix, only a key that goes on from the PRD's shows that it is an Epic's."""
        key = R._by_name(path, self.prd, True)
        return key if key and (R._is_epic(path) or self.specs.of_prd(key)) else None

    def _linked(self, commits):
        """{commit: {key: (path, handle)}} of the links, and the folders of other repositories, that stand right in the PRD's folder under the name of an Epic: Specs
        passes over them without a word. A handle holds the path here, and what it is, so that it is not read for the right reason."""
        out, asked = {commit: {} for commit in commits}, [(commit, parent) for commit in commits for parent in self.specs.parents]
        trees = [row[0] if row and row[1] == "tree" else None for row in self.specs._sizes(["%s:%s" % pair for pair in asked])]
        rows = self.specs._trees(tree for tree in trees if tree)
        for (commit, parent), tree in zip(asked, trees):
            for mode, name, _ in rows.get(tree, ()):
                key = self._is_linked("%s/%s" % (parent, name)) if mode in ("120000", "160000") else None
                if key:
                    path = "%s/%s" % (parent, name)
                    out[commit].setdefault(key, (path, ("link" if mode == "120000" else "other", path)))
        return out

    def _linked_here(self):
        """The same of the checkout, or of the plain folder."""
        out, parent = {}, self.specs.parents[0]
        with contextlib.suppress(OSError), os.scandir(os.path.join(self.specs.top, *parent.split("/"))) as entries:
            for entry in entries:
                path = "%s/%s" % (parent, entry.name)
                key = self._is_linked(path) if entry.is_symlink() else None
                if key:
                    out.setdefault(key, (path, ("link", path)))
        return out

    def _at(self, commit):
        """{(key, file): handle} of the documents that a commit holds."""
        parents = self.specs.parents
        rows = (row.partition("\t") for row in (self.specs._ask("ls-tree", "-r", "-z", "--full-tree", commit, "--", *(parent + "/" for parent in parents)) or "").split("\0"))
        files = {path: R._handle(head.split()[0], head.split()[2]) for head, _, path in rows if path.endswith(".md")}
        out = {(key, file): handle for key, folders in self.specs._epics(files).items() for folder in folders for file, handle in folder.documents.items()}
        out.update({(self.prd, path.rpartition("/")[2]): handle for path, handle in files.items() if path.rpartition("/")[0] in parents})
        return out

    def _then(self, wanted):
        """{(commit, key, file): handle} of what the documents in <wanted> were at commits of the default branch, whatever their folders were called then."""
        homes, names, out = {}, [], {}
        for path, key in self.specs._folders.items():
            if "\n" not in path:
                homes.setdefault(key, []).append(path)
        for commit, key, file in dict.fromkeys(wanted):
            names += [((commit, key, file), "%s:%s/%s" % (commit, path, file)) for path in homes.get(key, ())]
        for (at, _), row in zip(names, self.specs._sizes([name for _, name in names])):
            if row and row[1] == "blob":
                out.setdefault(at, ("blob", row[0]))
        return out

    # ---- the branches, and the checkout

    def _git(self, *args):
        """git's CompletedProcess, ended with the time."""
        try:
            return self.specs._git(*args, timeout=max(self.clock.left(), 0.1))
        except subprocess.TimeoutExpired:
            raise _no_answer()

    def _base(self, commit):
        r = self._git("merge-base", self.specs.commit, commit)
        return (r.stdout.decode().split() or [None])[0] if not r.returncode else None

    def _leads_to(self, commit, later):
        """Whether <later> goes on from <commit>, or is it."""
        if (commit, later) not in self._on:
            self._on[commit, later] = commit == later or not self._git("merge-base", "--is-ancestor", commit, later).returncode
        return self._on[commit, later]

    def _who(self, commits):
        """{commit: (the name, the address, the time)} of who made it."""
        out = {}
        for n in range(0, len(commits), 400):
            said = (self.specs._ask("log", "--no-walk=unsorted", "-z", "--format=%H%x00%aN%x00%aE%x00%ct", *commits[n:n + 400]) or "").split("\0")
            out.update((said[i], (said[i + 1], said[i + 2], int(said[i + 3]))) for i in range(0, len(said) - 3, 4))
        return out

    def _gone(self):
        """{the name of a branch of this clone: whether it was pushed once, as it stands, and the server has deleted it since}. That it was pushed shows its
        remote-tracking branch or, where a prune took that one, the upstream that its setting names, where that is not the default branch; and where the
        remote-tracking branch is still here, it has to hold the last commit, since one made after the last push went into no pull request."""
        if self.heads is None:
            return {}
        rows = (self.specs._ask("for-each-ref", "--format=%(refname)%09%(objectname)%09%(upstream)", "refs/heads/", ORIGIN) or "").splitlines()
        refs = {ref: (commit, upstream) for ref, commit, upstream in (row.split("\t") for row in rows)}
        out, default = {}, self.specs.ref[len(ORIGIN):]
        for ref, (commit, upstream) in refs.items():
            if not ref.startswith("refs/heads/"):
                continue
            name = ref[len("refs/heads/"):]
            if name == default or ORIGIN + name not in refs:
                name = upstream[len(ORIGIN):] if upstream.startswith(ORIGIN) else default
            there = refs.get(ORIGIN + name)
            out[ref[len("refs/heads/"):]] = name != default and name not in self.heads and (there is None or self._leads_to(commit, there[0]))
        return out

    def _look(self, here, linked_here, linked_there, drafts):
        """Fills `found` and `changed`: the server's branches first, since what this clone holds is held against them, and the checkout last."""
        specs = self.specs
        server = bool((specs._ask("config", "--get", "remote.origin.url") or "").strip())
        head = (specs._ask("rev-parse", "--verify", "--quiet", "HEAD^{commit}") or "").strip()
        commits = list(dict.fromkeys([branch.commit for branch in specs.branches] + ([head] if head else [])))
        who, bases = self._who(commits), dict(zip(commits, _side_by_side(self._base, commits)))
        gone = self._gone() if server else {}
        sides = [Side("clone" if branch.local and server else "server", branch.name, branch.commit, bases[branch.commit], *who.get(branch.commit, (None, None, 0)), branch.local and gone.get(branch.name, False),
                      self._held((key, folder) for key, folders in branch.folders.items() for folder in folders)) for branch in specs.branches]
        sides.sort(key=lambda side: side.where != "server")
        then = self._then((side.base, key, file) for side in sides if side.base for key, file in side.held)
        linked = self._linked(list(dict.fromkeys([*commits, *filter(None, bases.values())])))
        self._load((places, then.get((side.base, key, file))) for side in sides for (key, file), places in side.held.items())
        for side in sides:
            for (key, file), places in side.held.items():
                self._file(side, key, file, places, then.get((side.base, key, file)))
            for key, (path, handle) in linked[side.commit].items():
                if key not in linked_there and key not in linked.get(side.base, ()):
                    self._add(side, key, "epic.md", path, None, "not read", _read(specs, handle)[1])
        if self.shut:
            return
        # The checkout is a branch that left at the commit it stands on: what is committed there is that branch's.
        beside = R._on_disk(specs.top, specs.parents[0])
        whole = R.Folder(specs.parents[0], self.prd, {path.rpartition("/")[2]: handle for path, handle in beside.items() if path.rpartition("/")[0] == specs.parents[0]})
        side = Side("checkout", None, head or None, bases.get(head), None, None, None, False, self._held([*((key, folder) for key, folders in here.items() for folder in folders), (self.prd, whole)]))
        at_head = self._at(head) if head else {}
        self._load((places, at_head.get(at)) for at, places in side.held.items())
        for (key, file), places in side.held.items():
            if not (drafts and file == "epic.md"):
                self._file(side, key, file, places, at_head.get((key, file)))
        for key, (path, handle) in linked_here.items() if not drafts else ():
            if key not in linked_there and key not in linked.get(head, ()):
                self._add(side, key, "epic.md", path, None, "not read", _read(specs, handle)[1])

    def _load(self, pairs):
        """Reads each copy among <pairs>, ([(path, handle)], what stood there where its side left), that is another one than that, in one call of git."""
        self.specs.load([handle for places, was in pairs for _, now in places if not was or now[1] != was[1] for handle in (now, was) if handle])

    # ---- one copy

    def _file(self, side, key, file, places, was):
        """Puts the copy of a document that a side holds where it belongs, if it is one of its own. <was>: what stood there where the side left."""
        path, handle = next(((path, handle) for path, handle in places if not was or handle[1] != was[1]), (None, None))
        if not handle or was and "link" == handle[0] == was[0]:
            return
        text, why = _read(self.specs, handle)
        old, lost = _read(self.specs, was) if was else (None, None)
        if text is not None and text == old or text is None and side.where == "checkout" and why == lost:
            return
        now = _read(self.specs, self.merged[key, file][1])[0] if (key, file) in self.merged else None
        done = text is not None and _finished(file, text, (old, now))
        if side.where == "server" and key != self.prd:
            before = any(handle == held for version in self.specs.versions(key, file) for held in version.held)
            self.changed.setdefault(key, []).append({"document": _called(file), "branch": side.branch, "name": side.name, "email": side.email, "at": side.at, "finished": done, "held_before": before})
        if _called(file) == "check":
            return  # the record of a check counts from the default branch alone
        held = self.history.held(key, file, side.base)
        if text is None:
            self._add(side, key, file, path, None, "not read", why)
            return
        notes = _notes_alone(file, old, text)
        if text in held or (now is not None and _holds_notes(old, text, now) if notes else any(_took_in(file, old, text, state) for state in held)):
            return
        beside = self.found.get((key, file), ())
        if side.where != "server" and (any(copy.where == "server" and copy.text == text for copy in beside) or side.gone and self._merged_since(side, key, file, notes)):
            return
        why = None
        if notes:
            kind = "notes"
        elif side.where == "server":
            kind = "waits" if done else "unfinished"
        elif file != "epic.md":
            kind = "not handed off" if done else "unfinished"
        else:
            other = any(copy.where == "server" and copy.kind in ("waits", "unfinished") and not self._leads_to(copy.commit, side.commit) for copy in beside) if side.commit else False
            why = " ".join(said for said, holds in ((UNFINISHED, not done), (MOVED, self.history.changed(key, file, side.base)), (OTHER, other)) if holds) or None
            kind = "change of the user" if why else "not handed off"
        self._add(side, key, file, path, text, kind, why)

    def _merged_since(self, side, key, file, notes):
        """Whether the default branch has changed a document after the last commit of a branch, for a copy that holds more than notes in more than notes: after
        a squash, nothing else shows that a branch which the server has deleted was merged."""
        states = self.history.states(key, file)
        for n, state in enumerate(states):
            before = states[n + 1].text if n + 1 < len(states) else None
            if state.at > side.at and (notes or state.text is None or not _notes_alone(file, before, state.text)):
                return True
        return False

    def _add(self, side, key, file, path, text, kind, why):
        at = side.at
        if side.where == "checkout":
            with contextlib.suppress(OSError):
                at = int(os.lstat(os.path.join(self.specs.top, *path.split("/"))).st_mtime)
        self.found.setdefault((key, file), []).append(Copy(side.where, side.branch, side.commit if side.branch else None, side.name, at or 0, text, kind, why, path))

    # ---- one document

    def files(self, key):
        """The names of the files that an Epic has anywhere."""
        return sorted({file for of, file in (*self.merged, *self.instead, *self.found) if of == key})

    def document(self, key, file, folder):
        """The Document that the Epic, or the PRD, with <key> has in <file>, <folder> being where it would stand."""
        path, handle = self.instead.get((key, file)) or self.merged.get((key, file)) or ("%s/%s" % (folder, file), None)
        text, why = _read(self.specs, handle) if handle else (None, None)
        copies, counts = [], None
        if handle:
            whole = why is not None or file == "epic.md" or not L._unfinished(text)
            copies.append(Copy("checkout" if (key, file) in self.instead else "default", None, None, None, None, text, "merged" if whole else "unfinished", why, path))
            counts = copies[0] if whole else None
        copies += self.found.get((key, file), ())
        if file == "specification.md" and any(copy.where in ("clone", "checkout") and copy.kind == "not handed off" for copy in self.found.get((key, "design.md"), ())):
            copies = [copy for copy in copies if copy.kind != "notes" or copy.where == "server"]  # they go along with the design whose run wrote them
        counts = counts or max((copy for copy in copies if copy.kind in ("waits", "not handed off")), key=lambda copy: copy.at, default=None)
        text = counts.text if counts else None
        return Document(_called(file) or {"prd.md": "prd"}.get(file, file), file, counts.path if counts else path, text, why if counts and counts.text is None else None, tuple(copies),
                        counts.kind if counts else "not written", questions=len(re.findall(r"(?m)^\s*- \[ \]", text or "")))


def read_epics(specs, history, heads=None, drafts=False, clock=None):
    """Rules 1 and 2: the Facts of a PRD, less what read_behind() and read_code() put in. <heads>: as read_specs() has them."""
    copies, prd = _Copies(specs, history, heads, drafts, clock or Clock()), specs.prd[0]
    own = lambda key: any(copy.kind in ("waits", "not handed off", "change of the user", "unfinished", "not read") for copy in copies.found.get((key, "epic.md"), ()))
    keys = {key for key, file in (*copies.merged, *copies.instead) if file == "epic.md"} | {key for key, file in copies.found if file == "epic.md" and own(key)}
    epics = {key: _one_epic(specs, copies, key) for key in sorted(keys - {prd} - copies.twice, key=S.natural)}
    once = {*specs.gone, *_through_those_gone(specs, epics)}
    known = {key for key, _ in (*copies.merged, *copies.instead, *copies.found)} | copies.twice | once | {old for epic in epics.values() for old in epic.took_over}
    known = frozenset(known - {prd})
    for key, epic in epics.items():  # last, since a line can name an Epic by any key that one has or had
        epic.lines = D.read(epic.documents["epic.md"].text or "", key, prd, known)
    documents = {name: copies.document(prd, file, specs.prd[1]) for name, file in (("ard", "ard.md"), ("specification", "specification.md"), ("prd", "prd.md"))}
    notes, requirements, there = list(dict.fromkeys(copies.notes)), None, documents["specification"]
    if documents["prd"].text is not None:
        try:
            requirements = E.inventory(documents["prd"].text, there.text if there.state == "merged" else None)
        except E.NotRun:
            notes.append(Note("specs", NO_REQUIREMENT))
    return Facts(prd, not specs.git, drafts, epics, documents, notes, len(set(specs.left_out).difference(specs.unlisted)), requirements, copies.document(prd, "_coverage.md", specs.prd[1]), [],
                 unlisted=len(set(specs.unlisted)), keys=known)


def _one_epic(specs, copies, key):
    path = next((held[key, "epic.md"][0] for held in (copies.instead, copies.merged) if (key, "epic.md") in held), None) or copies.found[key, "epic.md"][0].path
    folder = path.removesuffix("/epic.md")  # of a folder that is a link, the path is its own
    read = lambda file: copies.document(key, file, folder)
    epic, record, design = read("epic.md"), read("implementation.md"), read("design.md")
    counts, shown = epic.text, epic.text
    if epic.state == "not written":  # its name and its owner are known all the same
        shown = max((copy for copy in epic.copies if copy.text is not None and copy.kind in ("unfinished", "change of the user")), key=lambda copy: copy.at, default=Copy("", None, None, None, 0, None, "")).text
    head, title = _head(shown or ""), R._title(shown)
    check = copies.merged.get((key, "_conformance.md"))
    blocks = read_blocks(record.text or "")
    return OneEpic(key, folder, title[0] if title else "", dict({name: head.get(name) or None for name in ("target", "assignee", "workitem_key")}, goal=E._section(shown or "", "Goal").strip() or None),
                   {"epic.md": epic, "ard": [read(file) for file in copies.files(key) if _called(file) == "ard"], "specification": read("specification.md"), "design": design, "record": record},
                   [], counts is not None and head.get("code") == "none", _taken(counts, key, specs.prd[0]) if counts and epic.state == "merged" else (),
                   blocks, [Code(name, None, None, None, NO, NO, None) for name in dict.fromkeys([*(block.repo for block in blocks), *read_repos(design.text or "")])],
                   read_check(_read(specs, check[1])[0], key) if check else None, copies.changed.get(key, []))


def _taken(text, *less):
    """The keys that an epic.md says its Epic took over, whatever they look like, save <less>: its own, and that of the PRD."""
    return tuple(old for old in S.took_over(text) if R.is_key(old) and old not in less)


def _through_those_gone(specs, epics):
    """An Epic that took over one whose folder is gone has what that one had taken over too, by its last epic.md, where no Epic that is there claims it. Returns every key that those which are gone had taken over."""
    claimed = {old for epic in epics.values() for old in epic.took_over}
    claims = {key: [old for folder in folders if "epic.md" in folder.documents for old in _taken(_read(specs, folder.documents["epic.md"])[0] or "", key, specs.prd[0])]
              for key, folders in specs.gone.items() if key not in epics}
    for epic in epics.values():
        todo, out = list(epic.took_over), list(epic.took_over)
        while todo:
            more = [old for old in claims.get(todo.pop(), ()) if old not in claimed and old not in out and old != epic.key]
            todo += more
            out += more
        epic.took_over = tuple(out)
    return {old for claimed in claims.values() for old in claimed}


Heir = collections.namedtuple("Heir", "by leaves at claimed")
Heir.__doc__ = """What became of a key that an Epic says it took over. by: the Epic that has its place now, None where that is not decided; leaves: whether the Epic with the key
leaves; at: where it is not decided, the key at which the way ends, which two Epics claim or which leads back to one that was passed; claimed: who claims that key."""


def heirs(epics):
    """{key: Heir} of each key that one of <epics> took over, through several steps where there are several. Where two claim one, it is not decided which of
    them has its place; where the steps lead back, none of them leaves."""
    claimed, out = {}, {}
    for key in sorted(epics, key=S.natural):
        for old in epics[key].took_over:
            claimed.setdefault(old, []).append(key)
    for old in claimed:
        at, passed = old, {old}
        while len(claimed.get(at, ())) == 1 and claimed[at][0] not in passed:
            at = claimed[at][0]
            passed.add(at)
        out[old] = Heir(None, len(claimed[at]) > 1, at, tuple(claimed[at])) if at in claimed else Heir(at, True, None, tuple(claimed[old]))
    return out


def _leaving(facts):
    """The keys of the Epics that others took over, of which nothing is worked out."""
    return {key for key, heir in heirs(facts.epics).items() if heir.leaves}


# ---- the implementation record, the design's repositories, and the record of a check ------------------------------------------------------

_HEADING = re.compile(r"## ([0-9]{4}-[0-9]{2}-[0-9]{2}) \u2014 /(implement|fix)\b")  # implementation-format section 1
_FIELD = re.compile(r"(- |[ \t]+)([a-z]+):[ \t]*(.*?)(?:[ \t]+#.*)?[ \t]*$")
_SAFE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._/@+-]*")  # section 5, A recorded branch name: no command holds another


def read_blocks(text):
    """[Block] of an implementation.md, in its order: one for each entry, and one that names no repository for a block without any. A block opens with
    its heading and ends at the next line that opens with a `#`."""
    found, entries = [], None
    for line in text.split("\n"):
        if line.startswith("#"):
            heading, entries = _HEADING.match(line), None
            if heading and R._day(heading[1]):
                entries = []
                found.append((heading, entries))
            continue
        field = _FIELD.match(line) if entries is not None else None
        if field and field[1] == "- ":
            entries.append({})
        if field and entries:
            entries[-1].setdefault(field[2], field[3])
    out, word = [], lambda entry, name: (entry.get(name, "").split() or [""])[0]
    for heading, entries in found:
        said = {word(entry, "at") for entry in entries}
        at = R._instant(min(said)) if len(said) == 1 else None
        for entry in entries or [{}]:
            branch, commit = word(entry, "branch"), word(entry, "commit")
            out.append(Block(word(entry, "repo"), branch if _SAFE.fullmatch(branch) else None, commit if re.fullmatch("[0-9a-f]{4,64}", commit) else None,
                             word(entry, "pushed") == "true", at, heading[1], heading[2], len(out)))
    return out


def _order(block):
    """Where a block stands among others, by *Latest, earlier and earliest* of section 5: at its instant, else at the earliest one that its heading's
    day can name anywhere; of two at one, the one further down is the later."""
    if block.at:
        return _seconds(block.at), block.place
    return _seconds(block.day + "T00:00:00Z") - 14 * 3600, block.place


def _unbracketed(text):
    """A text without what stands in round brackets, brackets within them included."""
    while text != (less := re.sub(r"\([^()]*\)", " ", text)):
        text = less
    return text


def read_repos(design):
    """The repositories that the line `Repos` in the header of a design names: between commas and *and*, what stands in brackets left out, each as far as letters, digits, `.`, `_` and `-` go, and of
    a path, as `<owner>/<name>` is one, its last part."""
    line = re.search(r"(?m)^- \*\*Repos\*\*:(.*)$", design)
    names = [re.match(r"[\s`*\[]*(?:[A-Za-z0-9._-]+/)*([A-Za-z0-9._-]+)", part) for part in re.split(r",(?:\s*and\s)?|\sand\s", _unbracketed(line[1]))] if line else []
    return [name for name in dict.fromkeys(m[1] for m in names if m) if name.lower() != "none"]


def read_check(text, key):
    """The Check in a _conformance.md, None where it was not read."""
    if text is None:
        return None
    record, said = R.read_record(text, key), re.search(r"(?m)^- \*\*Verdicts:\*\*(.*)$", text)
    counts = [re.search(r"([0-9]+) %s\b" % verdict, re.sub(r"[0-9]+ left to another Epic.*", "", said[1])) if said else None for verdict in ("missing", "contradicts")]
    return Check(record.at, record.day, *(int(count[1]) if count else None for count in counts))


# ---- rule 3: which documents are behind -------------------------------------------------------------------------------------------------

GIVERS = ("epic.md", "prd.md", "decisions.md", "grounding/code-grounding.md", "grounding/design-grounding.md", "specification.md", "design.md", "implementation.md", "_conformance.md")


def read_behind(facts, specs):
    """Rule 3: puts into each merged document whether it is behind, by one lineage.check() for each Epic and one for the documents of the PRD, with the
    answers that the default branch holds. A document of an Epic is behind where a link says that a change touches it, or where both stand in the
    Epic's own folder; one of the PRD by every change. It is open where nothing written says whether a change concerns the Epic, where the document
    does not say what it was built from, where one came after it that it would have been built from, and where a version or a document above cannot
    be read. In a plain folder there is nothing to compare with."""
    leaving = _leaving(facts)
    units = [(facts.prd, [facts.documents["ard"], facts.documents["specification"]])]
    units += [(key, [epic.documents["epic.md"], *epic.documents["ard"], epic.documents["specification"], epic.documents["design"]]) for key, epic in facts.epics.items() if key not in leaving]
    if facts.plain:
        for _, documents in units:
            for document in documents:
                document.behind = Tri("open", (PLAIN,)) if document.state == "merged" else None
        return
    inside = (specs._ask("rev-parse", "--show-prefix") or "").rstrip("\n")
    unread = {document.path for _, documents in units for document in documents if document.unread} | ({facts.documents["prd"].path} if facts.documents["prd"].unread else set())
    with L.keeping(specs.root):
        look = _Lineage(facts, specs, inside, unread)
        for key, documents in units:
            look.unit(key, [document for document in documents if document.state == "merged" and document.copies[0].where == "default"])


class _Lineage:
    """What lineage.py says of the documents of one PRD. Its paths count from --specs, and those of Specs from the top of the repository."""

    def __init__(self, facts, specs, inside, unread):
        self.facts, self.specs, self.inside, self.unread = facts, specs, inside, unread
        self._homes = {L._composed(folder): key for folder, key in specs._folders.items()}  # in one form of an accent, since a record can have the other one

    def named(self, path):
        """The Named of a document, by its path from --specs."""
        folder, _, file = path.rpartition("/")
        there = L._composed(self.inside + folder)
        key = self._homes.get(there)
        if key is None and any(there.startswith(L._composed(parent) + "/") for parent in self.specs.parents):
            key = self.facts.prd  # a folder of the PRD's own, such as grounding/
        if key is None:  # one above the PRD's, such as that of a BRD
            with contextlib.suppress(L.LineageError):
                key = L._folder_key(self.specs.root, self.specs.commit, folder)
        return Named(key, _called(file) or L.kind_of(file) or file, file)

    def unit(self, key, documents):
        """Puts into <documents>, those of one Epic or of the PRD, whether they are behind."""
        for document in documents:
            if document.unread:
                document.behind = Tri("open", (Open("not read", "document", key, document.name, document.file, path=document.path, why=document.unread),))
        documents = [document for document in documents if not document.unread]
        if not documents:
            return
        folder = documents[0].path.rpartition("/")[0]
        files = [path for path in self.specs.files if path.startswith(folder + "/") and (path[len(folder) + 1:] in GIVERS or path.count("/") == folder.count("/") + 1 and L.kind_of(path) == "ard")]
        root, short = self.specs.root, lambda path: path[len(self.inside):]
        try:
            found = L.check(root, self.specs.commit, [short(document.path) for document in documents],
                            accepted_from=[os.path.join(root, *short(path).split("/")) for path in sorted(files) if path not in self.unread and self.specs.files[path][0] == "blob"], disk=False)
        except (L.LineageError, ValueError):  # the clone lacks something that the check has to read, or a record is in no form that anybody can read
            for document in documents:
                document.behind = Tri("open", (Open("not read", "version", key, document.name, document.file),))
            return
        for document in documents:
            self.document(found, key, document, short(document.path))

    def document(self, found, key, document, path):
        """Puts into one document what check() found of its own links; those further up are other documents'."""
        behind, points = [], []
        ask = lambda case, cause, *of, items=(), **more: points.append(Open(case, cause, key, document.name, document.file, tuple(of), tuple(item for item in items if re.fullmatch(r"(?:/?\[[A-Z]+#?[0-9]+\])+", item)), **more))
        mine = [link for link in found["stale"] if link["downstream"] == path]
        for link in mine:
            up = link["upstream"]
            if up is None or link["unavailable"]:
                ask("not read", "version", *([self.named(up)] if up else []))
            elif self.inside + up in self.unread:
                ask("not read", "above", self.named(up), path=self.inside + up)
            elif key == self.facts.prd or link["touches"] or L._same_folder(up, path):
                behind.append(self.named(up))
            elif link["touches"] is None or link["unsure"]:
                ask("may concern", "moved" if link["unsure"] else "untold", self.named(up), items=link["unsure"] or [item for how in L.HOWS for item in link[how]])
        for entry in found["missing"]:
            if entry["doc"] == path:
                ask("no sources", "")
        for entry in found["arrived"]:
            if entry["downstream"] == path:
                ask("may concern", "arrived", self.named(entry["upstream"]), items=entry["holds"])
        for entry in found["absent"]:
            if entry["downstream"] == path:
                ask("not read", "absent", self.named(entry["upstream"]))
        document.behind_of = tuple(dict.fromkeys(behind))
        document.behind = YES if behind else Tri("open", tuple(dict.fromkeys(points))) if points else NO
        answered = [entry for entry in found["accepted"] if entry.get("downstream", entry.get("missing")) == path]
        above = lambda entry: entry.get("upstream") or entry["missing"]
        document.void = tuple(dict.fromkeys((self.named(above(entry)), self.named(void["by"]), void["blob"]) for entry in [*(link for link in mine if link["upstream"]), *answered] for void in entry["void"]))
        if document.behind == NO:  # an answer on which nothing rests, since the change never concerned the Epic, is not named; one that a later change of other work followed still is
            answered = [(entry, entry["blob"]) for entry in answered if not entry.get("idle")]
            answered += [(link, (link["accepted_copy"] or {}).get("blob")) for link in mine if link["upstream"] and link["held_by"] and not link.get("idle")]
            document.accepted = tuple(dict.fromkeys((None if "missing" in entry else self.named(above(entry)), self.named(by), self.answered_by(by, above(entry), blob)) for entry, blob in answered for by in entry["held_by"]))

    def answered_by(self, by, above, blob):
        """Who committed the line last by which the document <by> accepts a version of <above>: the one that names <blob>, else the last on that document. It is
        the author that the commit itself states, which no .mailmap and no list of commits to pass over changes. "" where git does not say, or where the clone
        lacks a parent of that commit, which then stands for all before it."""
        path, inside, at, found = self.inside + by, False, None, []
        for n, line in enumerate((self.specs.text(self.specs.files[path])[0] or "").split("\n") if path in self.specs.files else [], 1):
            line = line.rstrip("\r")
            if re.match(r"\s*accepted:\s*(?:#.*)?$", line):
                inside, at = True, None
                continue
            field = L._ENTRY.match(line) if inside else None
            if inside and not field and not line.strip().startswith("#"):
                inside = False
            if field and field[1] == "path":
                at = field[2]
            elif field and field[1] == "blob" and at is not None and at.rpartition("/")[2] == above.rpartition("/")[2]:
                found.append((field[2] == blob, n))
        if not found:
            return ""
        n = max(found)[1]
        said = (git(self.specs.top, "log", "-s", "-M", "-L", "%d,%d:%s" % (n, n, path), "--format=%H%x00%P%x00%an", "-n", "1", self.specs.commit, "--") or "").split("\0")
        if len(said) != 3:
            return ""
        commit, parents, name = said
        head = (git(self.specs.top, "cat-file", "commit", commit) or "").partition("\n\n")[0]  # %P leaves out a parent at which the history is cut short, and this does not
        return name.rstrip("\n") if re.findall(r"(?m)^parent ([0-9a-f]+)$", head) == parents.split() else ""


# ---- rule 4: whether code is behind its design ------------------------------------------------------------------------------------------

_NEVER = State(float("inf"), None, float("-inf"), "", None, False)  # there was no design yet


def code_behind(history, epic, repo):
    """Rule 4 for one repository: whether the design has changed on the default branch since the last /implement there. The design is held against itself
    over two spans: from when the entry was written to right before the merge that brought it, and from right after that merge to now; what was
    merged together with the entry is the run's own. An entry that waits on a branch has the first alone, up to now. A /fix that is newer than the
    change leaves it open until a check follows, which then decides; so does a check where the history does not show which came first."""
    built = [block for block in epic.blocks if block.repo == repo and block.command == "implement"]
    if epic.no_code or not built:
        return NO
    if not history.specs.git:
        return Tri("open", (PLAIN,))
    point = lambda case, cause="", **more: Tri("open", (Open(case, cause, epic.key, "design", "design.md", repo=repo, **more),))
    design, record, block = epic.documents["design"], epic.documents["record"], max(built, key=_order)
    if design.unread:
        return point("not read", "document", path=design.path, why=design.unread)
    states = history.states(epic.key, "design.md")
    if not states:
        return NO  # none that anybody could have changed
    before_all = _NEVER if history.specs.known or states[-1].day else None  # None: the history that is here begins with it, and what stood there before is not known
    now, first = states[0], None
    if block.at:
        written = [next((state for state in states if state.at <= _seconds(block.at)), before_all)]
    else:  # a change on that very day came before it or behind it
        written = [state for state in states if state.day == block.day] + [next((state for state in states if state.day and state.day < block.day), before_all)]
    if record.state == "merged":
        same = dataclasses.replace(block, place=0)
        for state in history.states(epic.key, "implementation.md"):
            if state.text is None or all(dataclasses.replace(other, place=0) != same for other in read_blocks(state.text)):
                break
            first = state
        known = first is not None and first.day is not None  # else it stood there before the history that is here begins
        differs = [_differs(written, next((state for state in states if state.order > first.order), before_all)) if known else None,
                   _differs([next((state for state in states if state.order >= first.order), before_all)] if known else [states[-1]], now)]
    else:
        differs = [_differs(written, now)]
    # the last change of it that the record did not bring itself
    changed = next((state for n, state in enumerate(states) if not (first and state.order == first.order) and _differs([states[n + 1] if n + 1 < len(states) else _NEVER], state) is not False), now)
    if True in differs:
        later = lambda fix: _seconds(fix.at) > changed.at if fix.at else fix.day >= (changed.day or "")
        fixes = [fix for fix in epic.blocks if fix.repo == repo and fix.command == "fix" and later(fix)]
        if not fixes:
            return YES
        last = max(fixes, key=_order)
        return _checked(epic.check, last.at, last.day) or point("fixed since")
    if None in differs:
        last = max(_order(block)[0], changed.at)
        return _checked(epic.check, _stamp(last), None) or point("design or record first", "history" if block.at else "day")
    return NO


def _differs(olds, new):
    """Whether a design changed from one of the states <olds> to the state <new>, by what lineage.py compares; None where that cannot be told, a state that
    is None among them, or where they do not agree."""
    said = set()
    for old in olds:
        if old is None or new is None:
            said.add(None)
        elif old.order <= new.order or not old.there and not new.there:
            said.add(False)  # it is the same one, or a clock that was wrong puts it behind
        elif old.there != new.there:
            said.add(True)
        else:
            said.add(None if old.text is None or new.text is None else any(L.compare("design", old.text, new.text).values()))
    return said.pop() if len(said) == 1 else None


def _checked(check, at, day):
    """What a check says of the code that began after the instant <at>, or without one after the day <day>: not behind where it found nothing missing and
    nothing contradicted. None where none followed, or its record does not say."""
    followed = check and (check.at > at if check.at and at else bool(check.day and day and check.day > day))
    if not followed or check.missing is None or check.contradicts is None:
        return None
    return YES if check.missing or check.contradicts else NO


# ---- rule 5: whether code is merged -----------------------------------------------------------------------------------------------------

Made = collections.namedtuple("Made", "id at parents subject message")  # a commit of the default branch
_TAKES_BACK = re.compile(r"This reverts commit ([0-9a-f]{7,64})")
_BY_SUBJECT = re.compile(r'(Revert|Reapply) "(.*)"(?: \([#!][0-9]+\))?')
WORKS, TITLES = 20, 5  # how many commits of a branch are compared beside its tip, and with how many that have the key in their title
_NUMBER = re.compile(r" \([#!][0-9]+\)$")  # what a server puts behind the title of a pull or a merge request


class Clone:
    """A clone of a code repository, read inertly, with what git answered kept: several Epics ask the same of it. For one thread at a time."""

    def __init__(self, name, root, clock, fetched=None):
        self.name, self.root, self.clock, self.fetched = name, root, clock, fetched
        self._answers, self._log, self._since, self.unlogged = {}, [], None, False
        try:
            self.read = G.inert(root, S._env(), timeout=max(clock.left(), 0.1))
        except (OSError, G.NotRun, subprocess.TimeoutExpired):
            self.read = None

    def run(self, sub, *args, read=None):
        """git's CompletedProcess, None where it could not be run or did not end in time."""
        if self.read is None or not self.clock.left():
            return None
        try:
            return G.run(read or self.read, sub, *args, capture_output=True, timeout=self.clock.left())
        except (OSError, subprocess.TimeoutExpired):
            return None

    def _kept(self, *call):
        """What the method <call>[0] gives for the rest of <call>, asked for once."""
        if call not in self._answers:
            self._answers[call] = call[0](*call[1:])
        return self._answers[call]

    def out(self, *args):
        """What git printed, None where it failed."""
        return self._kept(self._out, *args)

    def _out(self, *args):
        r = self.run(*args)
        return r.stdout.decode("utf-8", "surrogateescape") if r and not r.returncode else None

    def names(self, name):
        """The id of the commit that a ref names, None where there is none."""
        return (self.out("rev-parse", "--verify", "--quiet", name + "^{commit}") or "").strip() or None

    def recorded(self, commit):
        """(the id, the time) of a commit that a record names, (None, None) where the clone does not hold it."""
        found = held_commit(self.out, commit)
        at = (self.out("log", "-1", "--format=%ct", found, "--") or "").strip() if found else ""
        return (found, int(at)) if at else (None, None)

    def since(self, block):
        """From when on a commit can hold the work of an entry: the time of its own commit, else the start of the day before the one in its heading."""
        _, at = self.recorded(block.commit)
        return at if at is not None else _seconds(block.day + "T00:00:00Z") - 86400

    def leads_to(self, commit, later):
        """Whether <later> holds the commit <commit>, None where git cannot tell."""
        return self._kept(self._leads_to, commit, later)

    def _leads_to(self, commit, later):
        r = self.run("merge-base", "--is-ancestor", commit, later)
        return {0: True, 1: False}.get(r.returncode) if r else None

    def forked(self, ref, commit):
        """The last commit that <ref> and <commit> both hold: where a branch left the default branch, or what it has taken in of it since. None where git finds none."""
        return self._kept(self._forked, ref, commit)

    def _forked(self, ref, commit):
        return next(iter((self.out("merge-base", ref, commit) or "").split()), None)

    def shallow(self):
        return (self.out("rev-parse", "--is-shallow-repository") or "").strip() == "true"

    def log(self, ref, since):
        """[Made] of the default branch from <since> on, the newest first and none ahead of what goes on from it: one call for all Epics of the clone,
        where the first asks for the oldest. A heading can have any day that there is, and git takes none before 1970."""
        if self._since is None or since < self._since:
            # as a filter, which git knows since 2.37: else the log ends at a commit of a computer whose clock is behind
            told = self._out("log", "--date-order", "-z", ("--since-as-filter=" if self.can_compare() else "--since=") + _stamp(max(since - 86400, 86400)), "--format=%H%x00%ct%x00%P%x00%s%x00%B", ref, "--")
            self.unlogged, said = told is None, (told or "").split("\0")
            self._log = [Made(said[n], int(said[n + 1]), tuple(said[n + 2].split()), said[n + 3], said[n + 4]) for n in range(0, len(said) - 4, 5)]
            self._since = since
        return self._log

    def paths_of(self, made):
        """The paths in which a commit differs from its first parent, a renamed file by both of its names; None where it has none here, or git cannot tell."""
        if not made.parents:
            return None
        return self._paths(self.out("diff-tree", "-r", "-z", "--name-only", "--no-renames", "--ignore-submodules=none", made.parents[0], made.id, "--"))

    def paths_between(self, one, other):
        """The paths in which two commits differ, a renamed file by both of its names; None where git cannot tell."""
        return self._kept(self._paths, self.out("diff-tree", "-r", "-z", "--name-only", "--no-renames", "--ignore-submodules=none", one, other, "--"))

    def renamed(self, one, other):
        """The paths of <one> that <other> holds under another name."""
        said = (self.out("diff-tree", "-r", "-z", "-M", "--diff-filter=R", "--name-status", one, other, "--") or "").split("\0")
        return frozenset(said[1::3])

    def paths_since(self, works, before):
        """The paths that the commits change on which the commits <works> are built, those left out that <before> holds, None for none of them; None where git cannot tell."""
        said = self.out("log", "--format=", "-z", "--diff-merges=separate", "--name-only", "--no-renames", "--ignore-submodules=none", *works, *(["^" + before] if before else []), "--")
        return self._kept(self._paths, said)

    @staticmethod
    def _paths(said):
        return None if said is None else frozenset(path.strip("\n") for path in said.split("\0")).difference([""])

    def can_compare(self):
        """Whether this git has the call of the content test, as 2.38 and newer do. -h ends with an error on each."""
        return self._kept(self._can_compare)

    def _can_compare(self):
        r = self.run("merge-tree", "-h")
        return bool(r) and b"--write-tree" in r.stdout + r.stderr

    def adds(self, onto, work, since=None):
        """The content test: what the commit <work> adds to the commit <onto>, or what it changed after the commit <since>. `nothing`; `work`; `conflict`, which is work too;
        or `none`, where git compared nothing."""
        return self._kept(self._adds, onto, work, since)

    def _adds(self, onto, work, since):
        where = os.path.abspath(os.path.join(self.root, (self.out("rev-parse", "--git-path", "objects") or "").removesuffix("\n")))
        if re.search('[:"\\\\]', where):  # git reads one in quotes as C writes it
            where = '"%s"' % re.sub(r'(["\\])', r"\\\1", where)
        with tempfile.TemporaryDirectory(prefix="epic-needs-") as store:  # so that the clone gains no object
            apart = G.Inert(self.read.repo, {**self.read.env, "GIT_OBJECT_DIRECTORY": store, "GIT_ALTERNATE_OBJECT_DIRECTORIES": where}, self.read.drivers)
            ours, theirs = onto, work
            if since:  # git compares from where the two part: a commit of each text right on <since>, made in <store>, since merge-tree takes a --merge-base from 2.40 on alone
                apart.env.update({"GIT_%s_%s" % (who, what): "epic-needs" for who in ("AUTHOR", "COMMITTER") for what in ("NAME", "EMAIL")})
                made = [self.run("commit-tree", "-p", since, "-m", "-", commit + "^{tree}", read=apart) for commit in (onto, work)]
                if not all(r and not r.returncode for r in made):
                    return "none"
                ours, theirs = (r.stdout.decode("ascii", "replace").strip() for r in made)
            r = self.run("merge-tree", "--write-tree", ours, theirs, read=apart)
        tree = r.stdout.split(b"\n")[0].decode("ascii", "replace") if r else ""
        if not r or r.returncode not in (0, 1) or not re.fullmatch("[0-9a-f]{40,64}", tree):
            return "none"
        if r.returncode:  # looked at first, since a conflict can leave the tree as it was
            return "conflict"
        return "nothing" if tree == (self.out("rev-parse", onto + "^{tree}") or "").strip() else "work"


def _gives_back(subject):
    """Whether a subject says that something is taken back, with each `Revert "…"` and `Reapply "…"` in it read: a revert of a reapply is a revert again."""
    said = _BY_SUBJECT.fullmatch(subject)
    return bool(said) and _gives_back(said[2]) is (said[1] == "Reapply")


class _Merge:
    """The merged test for the entries that one Epic's record has for one repository."""

    def __init__(self, clone, ref, blocks, key, heads):
        self.clone, self.ref, self.blocks, self.heads = clone, ref, blocks, heads
        self._title = re.compile(re.escape("[%s]" % key), re.I)
        self._works, self._titled = {}, {}
        self.log = clone.log(ref, min(map(clone.since, blocks)))
        self.made = {made.id: made for made in self.log}
        self.recorded = {clone.recorded(block.commit)[0] for block in blocks} - {None}
        self.ids = sorted({*self.made, *self.recorded})
        # the default branch's own line, its first parents, as far as the log goes, and the commit from which it goes on there, None where nothing stands before it
        self.line, self.before = [], ref
        while self.before in self.made:
            self.line.append(self.before)
            self.before = next(iter(self.made[self.before].parents), None)
        self._brought = {}

    # ---- one entry, and what this clone and its server have of it

    def commit(self, block):
        """The id of the recorded commit, None where the clone does not hold it."""
        return self.clone.recorded(block.commit)[0]

    def tips(self, block):
        """(the last commit of the clone's own branch of the recorded name, that of the fetched one), each None where there is none."""
        return tuple(self.clone.names(where + block.branch) if block.branch else None for where in ("refs/heads/", ORIGIN))

    def shows(self, block, tip):
        """Whether a branch that ends with <tip> shows the work: it holds the recorded commit. Of one that does not, git cannot tell whether somebody has just begun it, an earlier build has left it, or it was
        amended or rebased since."""
        commit = self.commit(block)
        return bool(commit and tip) and self.clone.leads_to(commit, tip) is True

    def earlier(self, block, same_branch=False):
        """The entries before this one; with <same_branch>, those of them that name its branch."""
        return [other for other in self.blocks if _order(other) < _order(block) and (not same_branch or other.branch == block.branch)]

    def after(self, block):
        """From when on a commit counts as made after the recorded work: the time of the recorded commit. Where the clone lacks it, what Clone.since says for a first build; for a later one, the second after its
        `at:`, so that what merged the earlier build does not count, and without an `at:` no commit does. It is no time from which the log can be read."""
        if self.commit(block) or not self.earlier(block):
            return self.clone.since(block)
        return _seconds(block.at) + 1 if block.at else float("inf")

    def on_server(self, block):
        """Whether the server has a branch of the recorded name, None where it has not answered, or the entry names none."""
        return None if self.heads is None or block.branch is None else block.branch in self.heads

    def pushed(self, block):
        """Whether this work was pushed: by the entry, by what was fetched of its branch, or, where no earlier entry can have left them, by any fetched branch of that name or the upstream that git noted for the
        branch here."""
        own, there = self.tips(block)
        if block.pushed or self.shows(block, there):
            return True
        if not block.branch or self.earlier(block, same_branch=True):
            return False
        noted = [(self.clone.out("config", "--get", "branch.%s.%s" % (block.branch, name)) or "").strip() for name in ("remote", "merge")] if own else []
        return bool(there) or noted == ["origin", "refs/heads/" + block.branch]

    def stands(self, block):
        """Whether a branch that shows the work is still there to be merged: on the server, or here where it was never pushed. Where no server has answered, nobody knows it of pushed work."""
        own, there = self.tips(block)
        return self.on_server(block) is True and self.shows(block, there) or self.shows(block, own) and not self.pushed(block)

    # ---- what is compared, and with what

    def works(self, block):
        """([the commits by which the work of an entry is compared], [those set aside], whether the limit left some out, or git did not list them all): of each branch that shows the work its tip and the newest
        WORKS others that go on from the recorded commit by first parents, and then that one itself. Left out are, but for the recorded one itself, the commits of earlier entries and each that holds what one of those does, and what _is_bare
        says. Set aside is each later one that holds, of what the recorded one changed, what a commit of the branch before it does (_goes_back): it can take the recorded work back, or be a state of a build of
        several commits, so it is no evidence that the work came, and hides_a_merge says whether it leaves the answer open."""
        if block not in self._works:
            self._works[block] = self._find_works(block)
        return self._works[block]

    def _find_works(self, block):
        commit, found, left_out = self.commit(block), [], False
        if not commit:
            return [], [], False
        for tip in dict.fromkeys(tip for tip in self.tips(block) if self.shows(block, tip)):
            line = self.clone.out("log", "--first-parent", "--max-count=%d" % (WORKS + 2), "--format=%H", tip, "^" + commit, "--")
            on = self.clone.out("rev-list", "--ancestry-path", tip, "^" + commit, "--")
            goes_on = set((on or "").split())  # the first parents of a merge can lead past the recorded commit
            line_on = [one for one in (line or "").split() if one in goes_on]
            left_out = left_out or None in (line, on) or len(line_on) > WORKS + 1
            found += line_on[:WORKS + 1]
        before = {self.commit(other) for other in self.earlier(block)} - {None, commit}
        bare = {self._tree(one) for one in before} - {None}
        works = [work for work in dict.fromkeys([*found, commit]) if (work == commit or work not in before and self._tree(work) not in bare) and not self._is_bare(block, work)]
        cut = self.clone.forked(self.ref, commit)
        line = self.clone.out("log", "--first-parent", "--format=%H", commit, "^" + cut, "--") if cut else None
        stood = [*(line or "").split()[1:], cut] if line else []  # the states before the recorded one; none where the default branch holds that one
        aside = [work for work in works if work != commit and self._goes_back(commit, work, stood and [*stood, self.clone.forked(self.ref, work)])]
        return [work for work in works if work not in aside], aside, left_out or line is None

    def _goes_back(self, commit, work, stood):
        """Whether <work>, a commit behind the recorded <commit>, holds of all that this one changed since one of the states <stood> what that state does, whatever else it changes. Where it has
        given all of it other names, nothing is taken back. True where git does not say."""
        since = self.clone.paths_between(commit, work)
        if since is None:
            return True
        for state in filter(None, stood) if since else ():
            built = self.clone.paths_between(state, commit)
            if built is None:
                return True
            if built and built <= since:
                left = self.clone.paths_between(state, work)
                if left is None or built.isdisjoint(left) and not built <= self.clone.renamed(commit, work):
                    return True
        return False

    def hides_a_merge(self, block):
        """Whether a commit that works() sets aside can hide that the work came: it adds nothing to the default branch, or to a commit there that has the key in its subject, or git could not compare it. One
        that adds something to each of them hides nothing. Not asked by works() itself, on which titled() builds."""
        onto = (self.ref, *self.titled(block)[0])
        return any(self.clone.adds(commit, work) not in ("work", "conflict") for work in self.works(block)[1] for commit in onto)

    def _is_bare(self, block, work):
        """Whether a commit of the branch leaves everything as it stood where the branch was cut, or where it has taken the default branch in since: it takes the work back there, and holds none of it. After a
        fast-forward, or a merge, the default branch holds the commit itself, and what stood before the recorded one counts. One that goes back to a commit between the cut and the recorded one is not bare:
        _find_works looks for it."""
        cut = self.clone.forked(self.ref, work)
        if cut == work:
            cut = self.clone.names(self.commit(block) + "^")
        return cut is not None and self._tree(cut) == self._tree(work) is not None

    def _tree(self, commit):
        return (self.clone.out("rev-parse", "--verify", "--quiet", commit + "^{tree}") or "").strip() or None

    def names_the_key(self, made, block):
        """Whether a commit has the key in its subject, is no merge, and was made after the work of an entry."""
        return len(made.parents) < 2 and bool(self._title.search(made.subject)) and made.at >= self.after(block)

    def titled(self, block, behind=None):
        """([the newest TITLES commits that have the key in their subject, were made after the work, and take nothing back], whether the limit left some out); with <behind>, a commit of the default branch, only
        those that came after that one."""
        if (block, behind) not in self._titled:
            found = [made.id for made in self.log if self.names_the_key(made, block) and (behind is None or self.clone.leads_to(made.id, behind) is False) and not self.takes_from_it(made)]
            self._titled[block, behind] = found[:TITLES], len(found) > TITLES
        return self._titled[block, behind]

    def adds(self, block, onto, work):
        """The content test for a commit of an entry. Where the recorded one goes on from an earlier entry's, what was changed since that one has to be in <onto> too: a build that only takes something away
        adds nothing to a default branch that still holds it."""
        said, commit = self.clone.adds(onto, work), self.commit(block)
        if said == "nothing" and commit:
            for other in sorted(self.earlier(block), key=_order, reverse=True):
                since = self.commit(other)
                if since and since != commit and self.clone.leads_to(since, commit) is True:
                    return said if self.clone.leads_to(since, onto) is True else self.clone.adds(onto, work, since)
        return said

    def tried(self, block, *onto):
        """What the commits of works() add to each commit of <onto>, up to the first that adds nothing; empty where nothing can be compared."""
        out = []
        for commit in onto if self.clone.can_compare() else ():
            for work in self.works(block)[0]:
                out.append(self.adds(block, commit, work))
                if out[-1] == "nothing":
                    return out
        return out

    def compared(self, block):
        """What the content test gives for all that is compared for an entry."""
        return self.tried(block, self.ref, *self.titled(block)[0])

    def cut_off(self, block):
        """Whether the shortened history of the default branch begins behind the work of an entry, so that a commit which brought it can be missing here."""
        after = self.after(block)
        after = self.clone.since(block) if after == float("inf") else after
        return self.clone.shallow() and any(not made.parents and made.at >= after for made in self.log)

    # ---- the three ways in which the work can have come; with <behind>, a commit of the default branch, whether it came after that one

    def on_default(self, block, behind=None):
        """The default branch holds the recorded commit."""
        commit = self.commit(block)
        return bool(commit) and self.clone.leads_to(commit, self.ref) is True and (behind is None or self.clone.leads_to(commit, behind) is False)

    def content(self, block, behind=None):
        """One state of the work adds nothing to the default branch, or to a commit there that has the key in its subject, under whatever title it came."""
        if not self.clone.can_compare():
            return False
        if any(self.adds(block, self.ref, work) == "nothing" and (behind is None or self.adds(block, behind, work) in ("work", "conflict")) for work in self.works(block)[0]):
            return True
        return "nothing" in self.tried(block, *self.titled(block, behind)[0])

    def by_title(self, block, behind=None):
        """A commit with the key in its subject is enough: nothing of the work is here, or it was pushed and the server says that it has the branch no more. What is left here can then stand behind what was merged,
        so it is no evidence against the title. Of a later build that was not pushed, and that is not here, a title says nothing: it can be that of the earlier one."""
        nothing_here = self.commit(block) is None and self.tips(block) == (None, None) and (block.pushed or not self.earlier(block))
        return (nothing_here or self.on_server(block) is False and self.pushed(block)) and bool(self.titled(block, behind)[0])

    def came(self, block, behind=None):
        """Whether the work of an entry is on the default branch."""
        return self.on_default(block, behind) or self.content(block, behind) or self.by_title(block, behind)

    # ---- what takes the work back

    def taken_back(self):
        """The newest commit of the default branch that says it takes work of the Epic back, where that had come there before it, and that no later one takes back in turn; None without one. Who takes a merge
        back takes back each commit that it brought, a revert among them."""
        undone, found = set(), None
        for n, made in enumerate(self.log):  # the newest first, so whether one counts is known when it is met
            for commit in self.takes(n, made) if made.id not in undone else ():
                brought = self._brought_along(commit)
                if not self._lists(made):
                    undone.update([commit], brought)
                ours = [one for one in brought if one in self.recorded or self._title.search(self.made[one].subject)]  # a merge of a release can bring hundreds
                if found is None and any(self._takes_ours(n, made, one) for one in [commit, *ours]):
                    found = made
        return found

    def _lists(self, made):
        """Whether a message names several commits as taken back, one of them unknown here: a squash, which lists what was taken back on its branch, and may have undone none of it here."""
        named = _TAKES_BACK.findall(made.message)
        return len(named) > 1 and not all(any(commit.startswith(said) for commit in self.ids) for said in named)

    def _brought_along(self, commit):
        """{the commits} that a merge in the log brought: what its other parents hold and its first one does not; of any other commit none."""
        def held(todo):
            out = set()
            while todo:
                at = todo.pop()
                if at in self.made and at not in out:
                    out.add(at)
                    todo += self.made[at].parents
            return out
        parents = self.made[commit].parents if commit in self.made else ()
        return held(list(parents[1:])) - held(list(parents[:1])) if len(parents) > 1 else set()

    def _takes_ours(self, n, made, commit):
        """Whether the default branch lost work of the Epic by the <n>th commit of the log, which takes <commit> back. It lost none where that one came no sooner, and none by a commit with which the same
        work, or a later entry's, came: a squash can list in its message what was taken back on the branch. Where <commit> never came there itself, the work can also have come behind it: a rebase puts each
        commit of the branch there anew, the one that takes another back among them."""
        entries = self._entries_of(commit)
        if not entries or self._came_along(made, commit):
            return False
        came = [made, *(reversed(self.log[:n]) if self._brought_by(commit) is None else ())]  # the oldest first: it is near, where there is one
        return not any(self._is_how_it_came(one, block) for one in came for block in self.blocks if _order(block) >= max(map(_order, entries)))

    def takes(self, n, made):
        """The commits that the <n>th of the log says it takes back: by their ids in its message, else the newest before it whose subject it repeats."""
        found = [commit for said in _TAKES_BACK.findall(made.message) for commit in self.ids if commit.startswith(said) and commit != made.id]
        said = _BY_SUBJECT.fullmatch(made.subject) if not found else None
        if said:
            words = _NUMBER.sub("", said[2]) if said[1] == "Revert" else 'Revert "%s"' % said[2]  # git writes *Reapply* where it takes such a commit back
            found = [older.id for older in self.log[n + 1:] if _NUMBER.sub("", older.subject) == words][:1]
        return found

    def _entries_of(self, commit):
        """The entries whose work is taken back with a commit: it is the one that they record, the merge that brought that one, or a commit by which their work came."""
        recorded = {block: self.clone.recorded(block.commit)[0] for block in self.blocks}
        found = [block for block, own in recorded.items() if own and commit in (own, self._brought_by(own))]
        return found or [block for block in self.blocks if commit in self.made and self._is_how_it_came(self.made[commit], block)]

    def _brought_by(self, commit):
        """The commit of the default branch's own line, its first parents, with which it got <commit>; None where it has not got it."""
        if commit not in self._brought:
            hold = {commit}
            for made in reversed(self.log):  # what a commit goes on from stands before it here
                if hold.intersection(made.parents):
                    hold.add(made.id)
            self._brought[commit] = next((at for at in reversed(self.line) if at in hold), None)
        return self._brought[commit]

    def _came_along(self, made, commit):
        """Whether the default branch got <commit> no sooner than the commit <made>, which takes it back: one merge brought both, from the Epic's own branch. A merge can also bring what the default branch
        itself was before, as a `git pull` on it does: there <commit> had come to the line of <made> by a merge, or no entry records it, as with a squash, and what took it back took it from the default
        branch."""
        had, got = self._brought_by(commit), self._brought_by(made.id)
        if None in (had, got) or had != got:
            return None not in (had, got) and self.line.index(had) < self.line.index(got)
        at = made.id
        while at in self.made and at != commit:
            at = next(iter(self.made[at].parents), None)
        return got == made.id or at == commit and commit in self.recorded

    def _is_elsewhere(self, made, block):
        """Whether git says for certain that a commit changes none of the paths which the work of an entry changes, so that the work did not come with it. That rules
        out without a content test nearly all that is taken back in a repository and has nothing to do with the Epic."""
        works = self.works(block)[0] if self.clone.can_compare() else ()
        changed = self.clone.paths_of(made) if works else None
        there = self.clone.paths_since(works, self.before) if changed else None
        return bool(there) and changed.isdisjoint(there)

    def _is_how_it_came(self, made, block):
        """Whether a commit holds the work of an entry while its first parent does not. Where a title alone shows that the work came, each commit that can be meant by it counts as the one."""
        if not self.names_the_key(made, block) and self._is_elsewhere(made, block):
            return False
        if "nothing" in self.tried(block, made.id):
            return not made.parents or "nothing" not in self.tried(block, made.parents[0])
        return self.names_the_key(made, block) and self.by_title(block) and not self.on_default(block) and not self.content(block) and not self.takes_from_it(made)

    def takes_from_it(self, made):
        """Whether a commit says that it takes back work of the Epic which the default branch holds, and is none that takes such a commit back in turn. A squash can also name one that never came there from
        the branch that it was made of, or one that is another's work."""
        said = _BY_SUBJECT.fullmatch(made.subject)
        if said:
            return _gives_back(made.subject)
        ours = lambda commit: commit in self.recorded or commit in self.made and not _BY_SUBJECT.fullmatch(self.made[commit].subject) and bool(self._title.search(self.made[commit].subject) or self._entries_of(commit))
        named = (self.clone.recorded(told)[0] for told in _TAKES_BACK.findall(made.message))
        return any(commit and ours(commit) and self.clone.leads_to(commit, self.ref) for commit in named)


def merged(clone, ref, block, blocks, key, heads):
    """Rule 5 for one repository: whether the work of <block>, the latest of <blocks>, all that the record of the Epic <key> has for it, is on the default
    branch <ref> of the Clone. <heads>: the branches that its server has, None where it was not asked or did not say. A commit that takes the work back is
    looked for first, since the one that reverts a squash is itself the newest with the key in its subject: it leaves the answer open, unless an entry
    later than it was merged after it. Then the first that applies decides: the work came; the clone was not fetched; nothing here shows the work; git is too
    old to compare; the history is too short for it; git could compare nothing in one place or more; the work is missing, which needs that all of it was
    compared and that its branch still stands; and what is left is open. Of a point on which somebody has to look on the server, `on_server` says whether
    that has a branch of the recorded name."""
    point = lambda case, cause="", there=False: Tri("open", (Open(case, cause, key, "record", "implementation.md", repo=clone.name, on_server=there),))
    at = clone.names(ref) if ref else None
    if not at:
        return point("no clone", "default" if clone.read and not ref else "unreadable")
    test = _Merge(clone, at, blocks, key, heads)
    if clone.unlogged:
        return point("no clone", "unreadable")
    back = test.taken_back()
    if back and not any(_order(other)[0] > back.at and test.came(other, back.id) for other in blocks):
        return point("taken back")
    if test.came(block):
        return YES
    if clone.fetched is False:
        return point("not fetched")
    there = test.on_server(block) is True
    if not test.commit(block):
        return point("no clone", "shallow") if test.cut_off(block) else point("no clone", "neither", there)
    if not clone.can_compare():
        return point("no clone", "old")
    compared = test.compared(block)
    if test.cut_off(block) or "none" in compared and clone.shallow():
        return point("no clone", "shallow")
    if "none" in compared:
        return point("no clone", "compared", there)
    left_out = test.works(block)[2] or test.titled(block)[1] or test.hides_a_merge(block)
    return NO if compared and not left_out and test.stands(block) else point("no clone", "tip", there)


def read_code(facts, history, places, clock, fetching=True):
    """Rules 4 and 5: puts into each Epic with code where it stands in each repository. <places>: the folders that hold the clones. A repository that a record
    names is looked for there and fetched; for one that a design alone names there is no code yet, whatever is there."""
    leaving = _leaving(facts)
    epics = [epic for key, epic in facts.epics.items() if key not in leaving and not epic.no_code]
    latest = {}  # {(key, name): the latest entry}
    for epic in epics:
        for block in sorted(epic.blocks, key=_order):
            latest[epic.key, block.repo] = block
    names = {name for _, name in latest if name}
    found = clones(places, names) if names else {}
    where = {(key, name): the_clone(found[name], block) for (key, name), block in latest.items() if name in found}  # {(key, name): the clone in which that Epic is looked for}
    named = {root: name for (_, name), root in where.items()}
    refs = {root: default_ref(root) for root in named}
    got = {}
    if fetching:
        got = fetch_all(None, [Place(name, root, refs[root], tuple(dict.fromkeys(latest[of].branch for of, at in where.items() if at == root and latest[of].branch))) for root, name in named.items()], clock)
        alike = collections.Counter(named.values())  # of several clones of one repository, a note says which one it is about
        facts.notes += dict.fromkeys(fetched.note._replace(names=(os.path.basename(root),)) if alike[named[root]] > 1 else fetched.note for root, fetched in got.items() if fetched.note)
    nothing = Fetched(None, None, None)

    def look(root):
        fetched, name = got.get(root, nothing), named[root]
        clone, out = Clone(name, root, clock, fetched.ok), {}
        entries = {key: [block for block in facts.epics[key].blocks if block.repo == name] for (key, _), there in where.items() if there == root}
        at = clone.names(refs[root]) if refs[root] else None
        if at:  # one log for all of them
            clone.log(at, min(clone.since(block) for blocks in entries.values() for block in blocks))
        for key, blocks in entries.items():
            out[key] = merged(clone, refs[root], latest[key, name], blocks, key, fetched.heads)
        return out
    stands = dict(zip(named, _side_by_side(look, named)))
    specs = history.specs  # what the designs and the records were, read in one call of git
    specs.load([handle for epic in epics if epic.blocks for file in ("design.md", "implementation.md") for version in specs.versions(epic.key, file) for handle in version.held])
    for epic in epics:
        for code in epic.repos:
            block = latest.get((epic.key, code.name))
            if not block:
                continue
            code.clone, code.branch = where.get((epic.key, code.name)), block.branch
            code.ref, code.fetched = refs.get(code.clone), got.get(code.clone, nothing).ok
            code.merged = stands[code.clone][epic.key] if code.clone else Tri("open", (Open("no clone", "none", epic.key, "record", "implementation.md", repo=code.name),))
            code.behind = code_behind(history, epic, code.name)


# ---- the rules ------------------------------------------------------------------------------------------------------------------------
# From here to Reading there are functions over Facts alone: none of them opens a file, asks git, or fetches.

CASES = ("named elsewhere", "no such Epic", "denied", "taken over twice", "may concern", "no sources", "design or record first", "fixed since", "own key", "circle", "no clone", "not fetched",
         "no Epic", "not read", "branches left out", "taken back")  # each way in which something is not decided
LINE_CASES = ("named elsewhere", "no such Epic", "denied", "taken over twice", "own key")  # those that a line under `## Dependencies` makes
WAITING = ("not handed off", "waits")  # the kinds of a finished copy that the default branch does not hold, in the order in which they are brought there
WRITER = {"epic.md": _EPICS, "ard": _ARD, "specification": _UPDATE, "design": _DESIGN, "record": _IMPLEMENT}  # which command revises a document
KIND_WORDS = {"epic.md": "the epic.md", "ard": "the ARD", "specification": "the specification", "design": "the design", "record": "the implementation record", "check": "the record of the last check",
              "prd": "the PRD", "decisions": "the decision register", "idea": "the idea", "inventory": "the requirement inventory", "grounding": "the grounding", "threat-model": "the threat model",
              "_coverage.md": "the coverage table"}
FAR = {"not written": "no finished epic.md yet", "drafted": "only its epic.md", "specified": "specified", "designed": "designed"}

# What can be done that is no command: the `do` of a step.
TO_CLONE = "Clone this repository"
TO_FETCH = "Fetch this repository"
TO_DEEPEN = "Fetch the whole history of this repository"
TO_DEEPEN_THE_SPECS = "Fetch the whole history of the specs repository"
TO_ASK = "Have the clone of this repository ask its server which branch is the default one"
TO_LOOK = "Look on the server whether this code was merged"
TO_LOOK_AND_DELETE = "Look on the server whether this code was merged, and delete its branch there, which implementation.md names, if it was and nobody works on it"  # a title is enough then
TO_UPDATE = "Update Git to version 2.38 or newer"
TO_PUSH = "Commit and push the implementation record"
TO_MERGE = "Merge the code"
TO_SETTLE = "Merge this branch, or settle the unfinished epic.md that it holds"
TO_BUILD = "Build the Epic again, or take the revert back"
TO_REVISE = "Revise each of these documents with the command that writes it"

# {(a case, its cause): why it is not decided whether code is merged}.
MERGED_OR_NOT = {
    ("no clone", "none"): "There is no clone of its repository here.",
    ("no clone", "default"): "The clone of its repository does not say which branch is the default one.",
    ("no clone", "shallow"): "The clone of its repository has a shortened history, which does not show whether the code is merged.",
    ("no clone", "neither"): "Nothing that the clone of its repository holds shows this code, and no title on the default branch is enough for it.",
    ("no clone", "tip"): "What the clone of its repository still holds of this code does not show whether it was merged.",
    ("no clone", "compared"): "Git cannot compare this code with the default branch in the clone of its repository, as where the clone lacks a part of it, or the two share no history.",
    ("no clone", "old"): "Git cannot compare code here: it is older than version 2.38.",
    ("no clone", "unreadable"): "The clone of its repository cannot be read.",
    ("not fetched", ""): "Its repository could not be fetched, and what was fetched last does not hold the code.",
    ("taken back", ""): "A later commit on the default branch says that it takes the code back. Nothing since then takes that back, and no later build of the Epic was merged after it."}


# ---- rule 0: three values

def every(facts):
    """*And* over Tris. One `no` decides it, whatever is open beside it, and then no point of the others bears on it."""
    facts = tuple(facts)
    said = {fact.is_ for fact in facts}
    if "no" in said:
        return NO
    return Tri("open", tuple(dict.fromkeys(point for fact in facts for point in fact.points))) if "open" in said else YES


def _not(fact):
    return {"yes": NO, "no": YES}.get(fact.is_, fact)


def both(*facts):
    return every(facts)


def either(*facts):
    return _not(every(map(_not, facts)))


# ---- what the rules give each other

Edge = collections.namedtuple("Edge", "to line key points loose")
Edge.__doc__ = """One way from an Epic to another. to: that Epic; line, key: the Line that names it, and the key by which it does; points: what leaves open whether the line has the
Epic wait for that one, none where it does; loose: whether it is the line's own words that leave it open, so that another line can have the answer."""

Reach = collections.namedtuple("Reach", "sure possible points")
Reach.__doc__ = """What the walk from an Epic reaches. sure: the Epics that it reaches whatever the open points come to; possible: those, and each that it reaches once every open point is taken against
the Epic; points: {an Epic that is only possible: the points on the way there}, and under None those that leave open for whom an Epic waits at all."""

Need = collections.namedtuple("Need", "name why last")
Need.__doc__ = "A command that an Epic needs: its name; why, in fixed sentences; and whether it comes last, since only an open question calls for it."

Next = collections.namedtuple("Next", "step of up", defaults=(None, None, False))
Next.__doc__ = """The next step of an Epic: the step, None for none; the Named of the document that it brings on, None for one that brings on code; and whether that document is behind and the step
brings it up to date."""

Wait = collections.namedtuple("Wait", "what epic document file repo branch merge step point", defaults=(None, None, None, None, None, False, None, None))
Wait.__doc__ = """One thing that something waits for. what: design, code, document, branch, repository or point; epic: whose it is; repo, branch: each as the answer quotes it; merge: whether it has to be merged; step:
what brings it on; point: the Open that keeps it open."""


@dataclasses.dataclass
class Point:
    """Something that is not decided, as the answer gives it: the Opens of one case that have one cause."""
    id: str
    case: str
    cause: str
    about: str              # what is not decided
    question: str           # that would settle it
    step: dict | None       # and what does
    first: Open             # one of the Opens, which has what all of them share
    owners: tuple           # the Epics that it is about
    epics: tuple            # those, and each other one for which it leaves something open
    bears: tuple            # which of BEARS it leaves open, of any Epic
    because: tuple          # the ids of the points that alone keep it open


BEARS = ("ready", "built", "current", "waits")


def _merge(branch, repo=None):
    """The step that merges a branch, of the specs or of a repository of the code."""
    return {"merge": quoted(branch, TITLE), "in": "specs" if repo is None else _repo(repo)}


def _do(sentence, name=None):
    return {"do": sentence, "name": name}


def _repo(name):
    """A repository as the answer calls it, by the name that a record or a design gives it: such a name can be an address, or a path."""
    return quoted(repo_name(name), TITLE)


def _memo(method):
    """A method of Rules that works the same out but once."""
    @functools.wraps(method)
    def asked(self, *words):
        if (method, words) not in self._known:
            self._known[method, words] = method(self, *words)
        return self._known[method, words]
    return asked


class Rules:
    """What the rules make of one Facts, each thing worked out once and only when it is asked for. A Facts that is changed afterwards needs new ones. The functions
    below the class are the way in: each takes a Facts, or the Rules of one, where a caller asks for more than one thing."""

    def __init__(self, facts):
        self.facts, self.epics, self._known = facts, facts.epics, {}
        self.heirs, self.leaving = heirs(facts.epics), _leaving(facts)
        self.active = [key for key in self._sorted(facts.epics) if key not in self.leaving]  # those that no other one has taken over
        self._claims = {}  # {a key: who says that it took that Epic over}
        for key in self._sorted(facts.epics):
            for old in facts.epics[key].took_over:
                self._claims.setdefault(old, []).append(key)
        self._said = {key: self.read_lines(key, facts.epics[key].lines) for key in self.active}

    @staticmethod
    def _sorted(keys):
        return sorted(keys, key=S.natural)

    # ---- the documents

    def of(self, key, name):
        """The Named of a document that an Epic has but one of."""
        return Named(key, name, self.epics[key].documents[name].file)

    def ards(self, key):
        return [Named(key, document.name, document.file) for document in self.epics[key].documents["ard"]]

    def own(self, key):
        """The documents of an Epic, the topmost first."""
        return [self.of(key, "epic.md"), *self.ards(key), *(self.of(key, name) for name in ("specification", "design", "record"))]

    def prds(self):
        """Those of the PRD on which its Epics are built, the topmost first."""
        return [Named(self.facts.prd, name, self.facts.documents[name].file) for name in ("ard", "specification")]

    def at(self, of):
        """The Document that a Named names."""
        held = (self.facts.documents if of.key == self.facts.prd else self.epics[of.key].documents)[of.document]
        return next(document for document in held if document.file == of.file) if isinstance(held, list) else held

    def merged(self, of):
        return YES if self.at(of).state == "merged" else NO

    def behind(self, of):
        """Whether a document is behind. One that is not merged is not, and with --drafts neither is an epic.md of the checkout, which counts as if it had just been merged."""
        document = self.at(of)
        return document.behind if document.state == "merged" and document.behind else NO

    def written(self, of):
        """Whether there is a finished one, merged or not."""
        return YES if self.at(of).state != "not written" else self._perhaps(of)

    def waiting(self, of):
        """Whether a finished one, or a finished revision, is not merged yet."""
        return YES if any(copy.kind in WAITING for copy in self.at(of).copies) else self._perhaps(of)

    def _perhaps(self, of):
        """`no`, or open where a copy beside the default branch's cannot be read: it could be a finished one."""
        lost = self._lost(of)
        return Tri("open", lost) if lost else NO

    def _lost(self, of):
        document = self.at(of)
        return tuple(dict.fromkeys(Open("not read", "copy", of.key, document.name, document.file, path=copy.path, why=copy.why) for copy in document.copies if copy.kind == "not read"))

    def _unread(self, of):
        """What is open because the copy that counts cannot be read."""
        document = self.at(of)
        return (Open("not read", "document", of.key, document.name, document.file, path=document.path, why=document.unread),) if document.unread else ()

    def _question(self, of):
        """Whether a document has an open question."""
        return Tri("open", self._unread(of)) if self.at(of).unread else YES if self.at(of).questions else NO

    @staticmethod
    def _newest(copies):
        return max(copies, key=lambda copy: copy.at or 0, default=None)

    def draft(self, key):
        """The version of an epic.md that an open branch holds and that is not finished, of several the one that was changed last; one that cannot be read shows no mark that fits. It takes the place of
        each /product-workflows:epics command that would hold this key."""
        return self._newest(copy for copy in self.epics[key].documents["epic.md"].copies if copy.where == "server" and copy.kind in ("unfinished", "not read"))

    def _stopped(self, key):
        """Whether something of an epic.md has to be merged, handed off or settled before /product-workflows:epics is run on it."""
        return self.draft(key) is not None or any(copy.kind in WAITING for copy in self.epics[key].documents["epic.md"].copies)

    # ---- an Epic by itself

    def has_code(self, key):
        """Whether it changes code. Only the epic.md that counts can say that it does not."""
        epic_md = self.of(key, "epic.md")
        return NO if self.epics[key].no_code else Tri("open", self._unread(epic_md)) if self.at(epic_md).unread else YES

    @_memo
    def built(self, key):
        record = self.of(key, "record")
        return YES if self.epics[key].blocks else Tri("open", self._unread(record)) if self.at(record).unread else self._perhaps(record)

    @_memo
    def through(self, key):
        """Whether an Epic is built and its code is merged in every repository that its record or its design names: the walk stops there."""
        design = self.of(key, "design")
        unknown = [Tri("open", self._unread(design))] if self.at(design).unread else []
        return every([self.built(key), *(code.merged for code in self.epics[key].repos), *unknown])

    def _code_behind(self, key):
        return either(*(code.behind for code in self.epics[key].repos))

    @_memo
    def wants(self, key):
        """Whether an Epic has code to write still: it is not built, or its code is behind."""
        return both(self.has_code(key), either(_not(self.built(key)), self._code_behind(key)))

    def _all_read(self):
        """Open where more branches change the PRD's folder than are read, and where git cannot list what one holds there: any of those can hold a revision."""
        points = [Open("branches left out", cause, about=str(many)) for cause, many in (("", self.facts.left_out), ("unlisted", self.facts.unlisted)) if many]
        return Tri("open", tuple(points)) if points else YES

    # ---- rule 6: the lines, the walk, waiting, the order and the circles

    def rivals(self, old):
        """The Epics that can have the place of one of which that is not decided."""
        found, todo = [], [old]
        while todo:
            at = todo.pop()
            if at not in found:
                found.append(at)
                todo += self._claims.get(at, ())
        return tuple(self._sorted(key for key in found if key in self.epics and key not in self.leaving))

    def _meant(self, old):
        """The Epics that a key can mean: the one that has it, or that took it over; several where that is not decided; and none where no Epic has it."""
        heir = self.heirs.get(old)
        if heir is None:
            return (old,) if old in self.epics else ()
        return (heir.by,) if heir.by else self.rivals(old)

    def read_lines(self, key, lines):
        """What the <lines> of an Epic say by themselves: (each Edge; an Open for each key by which nobody can tell what the Epic waits for; the keys, and the Epics, for which it says not to
        wait)."""
        edges, unknown, named = [], [], set()

        def point(case, line, old, cause="", claimed=()):
            return Open(case, cause, key, "epic.md", "epic.md", about=old, claimed=claimed, line=line.text, at=line.first)

        def lead(line, old, points, loose):
            if old in self.heirs and not self.heirs[old].by:
                points = [*points, point("taken over twice", line, old, claimed=self.rivals(old))]
            edges.extend(Edge(to, line, old, tuple(points), loose) for to in self._meant(old) if to != key)
        for line in lines:
            some = line.says == "old" and line.again and set(line.again) != set(line.opening)  # it says of some of its keys alone that they are not waited for
            for old in line.opening:
                if line.says == "named" or line.says == "old" and not (some and old not in line.again):
                    named.update((old, *self._meant(old)))
                elif old == key or not self._meant(old):
                    unknown.append(point("own key" if old == key else "no such Epic", line, old))
                else:
                    lead(line, old, [point("denied", line, old, "others" if some else "")] if line.says != "waits" else [], line.says != "waits")
            for old in line.further if line.says != "named" else ():
                if old != key and self._meant(old):  # one that no Epic has can stand there for many reasons
                    lead(line, old, [point("named elsewhere", line, old)], True)
        return edges, unknown, named

    @_memo
    def _sure(self, key):
        """The Epics that one reaches by lines that leave nothing open, through Epics that are not merged for sure."""
        found, todo = [], [key]
        while todo:
            at = todo.pop(0)
            for edge in self._said[at][0] if at == key or self.through(at) == NO else ():
                if not edge.points and edge.to != key and edge.to not in found:
                    found.append(edge.to)
                    todo.append(edge.to)
        return frozenset(found)

    @_memo
    def edges(self, key):
        """The Edges of an Epic, less each whose open question another line answers: the Epic waits for that one anyhow, or says elsewhere that it does not."""
        edges, _, named = self._said[key]
        return [edge for edge in edges if not (edge.loose and (edge.to in self._sure(key) or edge.to in named or edge.key in named))]

    def unknown(self, key):
        """What leaves open for whom an Epic waits, whatever any other Epic is: a key that leads nowhere, and an epic.md that cannot be read."""
        return (*self._said[key][1], *self._unread(self.of(key, "epic.md")))

    @_memo
    def walk(self, key):
        """The Reach of an Epic. It goes along the lines, and stops at each Epic whose code is merged everywhere."""
        if key not in self._said:
            return Reach(frozenset(), frozenset(), {})
        sure, seen, todo, lost = self._sure(key), set(), [key], False
        while todo:
            at = todo.pop()
            if at != key and self.through(at) == YES:
                continue
            lost = lost or bool(self.unknown(at))
            for edge in self.edges(at):
                if edge.to != key and edge.to not in seen:
                    seen.add(edge.to)
                    todo.append(edge.to)
        points = {to: self._on_the_way(key, to) for to in self._sorted(seen - sure)}
        if lost:
            points[None] = self._on_the_way(key, None)
        return Reach(sure, frozenset(seen), points)

    def _on_the_way(self, key, goal):
        """The Opens on which it hangs whether the walk from <key> comes to <goal>, or, for None, to an Epic of which nobody can tell for whom it waits. A way begins at what is reached for sure and ends at an Epic
        from which a sure one leads to the goal, since nothing that lies before or behind changes the answer."""
        ends, todo = set(), [goal] if goal else []
        while todo:
            to = todo.pop()
            for at in self.active:
                if at not in ends and at != goal and any(edge.to == to and not edge.points for edge in self.edges(at)):
                    ends.add(at)
                    todo += [at] if self.through(at) == NO else []
        starts, ways = {key, *self._sure(key)}, {}  # ways: {an Epic: [(where a way leads from it, the points of this step)]}
        todo = self._sorted(starts)
        while todo:
            at = todo.pop(0)
            if at in ways or at == goal:
                continue
            passing = YES if at == key else _not(self.through(at))
            if passing == NO:
                ways[at] = []
            elif at in ends:
                ways[at] = [(goal, passing.points)]
            else:
                ways[at] = [(edge.to, passing.points + edge.points) for edge in self.edges(at) if edge.to not in starts]
                if goal is None and self.unknown(at):
                    ways[at].append((None, passing.points + self.unknown(at)))
            todo += [to for to, _ in ways[at] if to]
        there, grew = {goal}, True  # the Epics from which a way leads to the goal
        while grew:
            more = {at for at, steps in ways.items() if at not in there and any(to in there for to, _ in steps)}
            there, grew = there | more, bool(more)
        return tuple(dict.fromkeys(point for steps in ways.values() for to, points in steps if to in there for point in points))

    def _waited(self, key, wants, holds):
        """{an Epic: whether <key> waits for it}, each `no` left out. <wants>: whether it waits for anything; <holds>: of an Epic that the walk reaches, whether it is one to wait for. Under None: whether it waits for
        something of which nobody can tell what it is."""
        if wants == NO:
            return {}
        reach = self.walk(key)
        found = {to: every((wants, YES if to in reach.sure else Tri("open", reach.points[to]), holds(to))) for to in self._sorted(reach.possible)}
        if None in reach.points:
            found[None] = every((wants, Tri("open", reach.points[None])))
        return {to: said for to, said in found.items() if said != NO}

    @_memo
    def for_design(self, key):
        """For which Epics the first design of an Epic waits: each that has none itself, that is not merged, and that is not without code."""
        lacks = lambda one: both(self.has_code(one), _not(self.written(self.of(one, "design"))))
        return self._waited(key, lacks(key), lambda to: both(lacks(to), _not(self.through(to))))

    @_memo
    def for_code(self, key):
        """For which Epics building waits while there is code to write: each that is not merged and not without code."""
        return self._waited(key, self.wants(key), lambda to: both(self.has_code(to), _not(self.through(to))))

    @_memo
    def depends(self, key):
        """{each Epic that one reaches by lines that leave nothing open, merged or not: the Line of its own with which the way there starts}."""
        found, todo = {}, [key] if key in self._said else []
        while todo:
            at = todo.pop(0)
            for edge in self.edges(at):
                if not edge.points and edge.to != key and edge.to not in found:
                    found[edge.to] = edge.line if at == key else found[at]
                    todo.append(edge.to)
        return found

    @_memo
    def order(self):
        """The Epics, each behind those on which it depends, and the lowest number first among those that could come next. Those that depend on each other come together."""
        before = {key: set(self.depends(key)) for key in self.active}
        group = {key: [other for other in self.active if other == key or other in before[key] and key in before[other]] for key in self.active}
        out = []
        while len(out) < len(self.active):
            done = set(out)
            out += next(group[key] for key in self.active if key not in done and before[key] <= done.union(group[key]))
        return out

    def _rings(self, waits):
        """[the Epics that wait for each other], by <waits>, which says of two whether the first waits for the second. Whoever waits for one waits for each for which that one waits, so an Epic is in one ring alone."""
        out, placed = [], set()
        for key in self.active:
            ring = tuple(other for other in self.active if other == key or waits(key, other) and waits(other, key)) if key not in placed else ()
            if len(ring) > 1:
                out.append(ring)
                placed.update(ring)
        return out

    @_memo
    def circles(self):
        """[the Epics of a circle], each of which waits for the code of the others."""
        return self._rings(lambda one, other: self.for_code(one).get(other) == YES)

    @_memo
    def maybe(self):
        """The same for those of which it is not decided."""
        return [ring for ring in self._rings(lambda one, other: other in self.for_code(one)) if ring not in self.circles()]

    def closing(self, ring, maybe=False):
        """[(an Epic, the Line, its keys)] of each line that closes a circle: by these keys it leads to another Epic of the circle, directly or through others. <maybe>: the circle is not decided."""
        def leads(first, key):
            seen, todo = {key}, [first]
            while todo:
                at = todo.pop()
                if at in seen:
                    continue
                if at in ring:
                    return True
                seen.add(at)
                if self.through(at) == NO or maybe and self.through(at) != YES:
                    todo += [edge.to for edge in self.edges(at) if maybe or not edge.points]
            return False
        out = []
        for key in ring:
            for line in self.epics[key].lines:
                keys = tuple(dict.fromkeys(edge.key for edge in self.edges(key) if edge.line is line and (maybe or not edge.points) and leads(edge.to, key)))
                out += [(key, line, keys)] if keys else []
        return out

    def opens(self, ring):
        """[the steps] that open a circle: the handoff or the merge of one revision with which it is gone, else of those with which it is gone together; else one command on those of its Epics whose epic.md
        nothing stands in the way of; else what stands there."""
        if self.facts.plain:
            return []
        waits = []  # (an Epic, a finished revision of its epic.md), of each Epic that comes first ahead
        for key in ring:
            document = self.epics[key].documents["epic.md"]
            copies = [copy for copy in document.copies if copy.kind in WAITING and copy.text is not None] if document.state == "merged" else []
            waits += [(key, copy) for copy in sorted(copies, key=lambda copy: (WAITING.index(copy.kind), -(copy.at or 0)))]

        def gone(revisions):
            rules = Rules(functools.reduce(_revised, revisions, self.facts))
            return not any(len(set(ring).intersection(other)) > 1 for other in (*rules.circles(), *rules.maybe()))
        heads = [next(held for held in waits if held[0] == key) for key in dict.fromkeys(key for key, _ in waits)]
        picked = next(([held] for held in waits if gone([held])), None) or (heads if len(heads) > 1 and gone(heads) else [])
        free = [key for key in ring if not self._stopped(key)]
        if picked:
            steps = [self._handoff(self.of(key, "epic.md")) if copy.kind == WAITING[0] else _merge(copy.branch) for key, copy in picked]
        elif free:
            steps = [command(_EPICS, free, SENTENCES[0])]
        else:
            steps = [self.revision(self.of(key, "epic.md"))[0] for key in ring]
        return [step for n, step in enumerate(steps) if step not in steps[:n]]

    # ---- ready, and up to date

    def _stands(self, of):
        """Whether a document is finished and merged, not behind, and without a finished revision that waits."""
        return every((self.merged(of), _not(self.behind(of)), _not(self.waiting(of))))

    def checks(self, key):
        """{a check: whether it holds} of the six by which an Epic is ready to be built, and that no branch was left out that could say otherwise."""
        return {
            "specification": self._stands(self.of(key, "specification")),
            "design": self._stands(self.of(key, "design")),
            "open questions": _not(self._question(self.of(key, "design"))),
            "code to build": self.has_code(key),
            "code": _not(self.built(key)),
            "what it depends on": every(map(_not, self.for_code(key).values())),
            "branches": self._all_read()}

    @_memo
    def ready(self, key):
        return every(self.checks(key).values())

    @_memo
    def current(self, key):
        """Whether an Epic is up to date: each document that it has is merged and not behind, and its code is not behind either."""
        there = [of for of in self.own(key)[:-1] if self.at(of).state != "not written" or of.document == "epic.md"]
        return every([*(both(self.merged(of), _not(self.behind(of))) for of in there), _not(self._code_behind(key)), self._all_read()])

    # ---- rule 8: the commands that an Epic needs

    @_memo
    def rows(self, key):
        """[(a command, whether the Epic needs it, why)] for the five commands, in their order; none in a plain folder, where nobody can tell what is behind."""
        if key in self.leaving or self.facts.plain:
            return []
        epic_md, spec, design = (self.of(key, name) for name in ("epic.md", "specification", "design"))
        late = lambda of, what: ["%s is behind %s." % (what, self._names(self.at(of).behind_of, key))] if self.behind(of) == YES else []
        code, asks = self.has_code(key), self._question(spec)
        return [
            (_EPICS, NO if self.draft(key) else both(self.behind(epic_md), _not(self.waiting(epic_md))), late(epic_md, "Its epic.md")),
            (_SPECIFY, both(code, _not(self.written(spec))), ["It has no specification."]),
            (_UPDATE, every((code, self.merged(spec), _not(self.waiting(spec)), either(self.behind(spec), asks))),
             late(spec, "Its specification") + (["Its specification has an open question."] if asks == YES else [])),
            (_DESIGN, every((code, self.merged(spec), _not(self.waiting(design)), either(_not(self.written(design)), self.behind(design)))), late(design, "Its design") or ["It has no design."]),
            (_IMPLEMENT, both(code, either(self.ready(key), both(self.built(key), self._code_behind(key)))),
             ["Its design has changed since its code was written."] if self.built(key) == YES else ["It is ready to be built."])]

    @_memo
    def needs(self, key):
        """[Need]. A specification that is only asked about, and not behind, holds nothing up once the Epic is ready or built."""
        last = lambda name: name == _UPDATE and self.behind(self.of(key, "specification")) != YES and YES in (self.ready(key), self.built(key))
        return [Need(name, why, last(name)) for name, said, why in self.rows(key) if said == YES]

    # ---- rule 9: the next step

    def built_on(self, name, key):
        """The documents on which a command for an Epic builds, the topmost first. An ARD, and a specification of the PRD, count only where there is one."""
        if key == self.facts.prd:
            return []
        there = {_EPICS: self.prds, _SPECIFY: lambda: [self.of(key, "epic.md"), *self.ards(key)], _UPDATE: lambda: [self.of(key, "epic.md"), *self.ards(key)],
                 _DESIGN: lambda: [*self.ards(key), self.of(key, "specification")], _IMPLEMENT: lambda: [self.of(key, "specification"), self.of(key, "design")]}.get(name, list)()
        return [of for of in there if self.at(of).state != "not written" or of.key != self.facts.prd and of.document != "ard"]

    def _others(self, name, key):
        """For which Epics a command waits: the one that writes a first design, and the one that builds, alone."""
        return self.for_design(key) if name == _DESIGN else self.for_code(key) if name == _IMPLEMENT else {}

    @_memo
    def can_run(self, name, key):
        """Whether a command can run now: what it builds on is merged and not behind, it waits for no other Epic, and all of this is decided."""
        there = self.built_on(name, key)
        return every([*map(self.merged, there), *(_not(self.behind(of)) for of in there), *map(_not, self._others(name, key).values())])

    def _handoff(self, of):
        """The step that hands off a finished document that this clone alone holds: the command that offers it, for a specification always /product-workflows:specify,
        since /product-workflows:update-spec starts nothing while such a change waits. No command hands an implementation record off."""
        if of.document == "record":
            return _do(TO_PUSH)
        if of.document == "epic.md":
            return command(_EPICS, self.facts.prd)
        return command(_SPECIFY if of.document == "specification" else WRITER[of.document], of.key)

    def revision(self, of):
        """(the step that brings a new version of a document to the default branch, whether it can be made now): the handoff, or the merge, of a finished one that waits; else the settling of an unfinished epic.md on
        a branch; and else the command that revises the document."""
        copies = self.at(of).copies
        if any(copy.kind == WAITING[0] for copy in copies):
            return self._handoff(of), YES
        waits, draft = self._newest(copy for copy in copies if copy.kind == WAITING[1]), self.draft(of.key) if of.document == "epic.md" else None
        if waits:
            return _merge(waits.branch), YES
        if draft:
            return _do(TO_SETTLE, quoted(draft.branch, TITLE)), YES
        return command(WRITER[of.document], of.key), self.can_run(WRITER[of.document], of.key)

    def _above(self, of):
        """The documents above one, the topmost first."""
        if of.key == self.facts.prd:
            return self.prds()[:1] if of.document == "specification" else []
        if of.document == "ard":
            return [*self.prds(), self.of(of.key, "epic.md")]
        return self.built_on(WRITER[of.document], of.key)

    def up_to_date(self, of):
        """(the Next that brings up to date a document that is behind, whether it can be made now). Where one above it is behind too, that one comes first, and so on to the topmost."""
        above = next((up for up in self._above(of) if self.behind(up) == YES), None)
        if above:
            return self.up_to_date(above)
        step, now = self.revision(of)
        return Next(step, of, True), now

    @_memo
    def next(self, key):
        """The Next of an Epic: the first of the eight steps that applies and that can be made now."""
        if key in self.leaving or self.facts.plain:
            return Next()
        return next((found for found in (step(self, key) for step in self.EIGHT) if found), Next())

    def _about(self, of, step):
        """The Next that a step on a document of an Epic is."""
        return Next(step, of, self.behind(of) == YES)

    def _first_that(self, kind, key):
        """The topmost document of an Epic that has a copy of this kind, or None."""
        return next((of for of in self.own(key) if any(copy.kind == kind for copy in self.at(of).copies)), None)

    def _hand_off(self, key):
        """1. The handoff of the topmost document that waits in this clone alone."""
        of = self._first_that(WAITING[0], key)
        return self._about(of, self._handoff(of)) if of else None

    def _merge_it(self, key):
        """2. The merge of the topmost document that waits on the server, of several branches the one that was changed last."""
        of = self._first_that(WAITING[1], key)
        return self._about(of, _merge(self._newest(copy for copy in self.at(of).copies if copy.kind == WAITING[1]).branch)) if of else None

    def _bring_up(self, key):
        """3. What brings up to date a document on which a command builds that the Epic needs, or that settles a question of its design. An unfinished epic.md on a branch only stands in the place of a command."""
        wanted = [_EPICS] if self.draft(key) and self.behind(self.of(key, "epic.md")) == YES else []
        wanted += [need.name for need in self.needs(key) if not need.last]
        for name in dict.fromkeys([*wanted, *([_DESIGN] if self._asks(key) else [])]):
            for of in self.built_on(name, key):
                found, now = self.up_to_date(of) if self.behind(of) == YES else (None, NO)
                if now == YES:
                    return found
        return None

    def _run(self, key, last=False):
        """4. The branch that stands in the place of /product-workflows:epics, else the first command that the Epic needs and that can run."""
        epic_md = self.of(key, "epic.md")
        if not last and self.draft(key) and (self.behind(epic_md) == YES or self.at(epic_md).state == "not written"):
            return self._about(epic_md, self.revision(epic_md)[0])
        for need in self.needs(key):
            if need.last == last and self.can_run(need.name, key) == YES:
                of = next((of for of in self.own(key) if need.name == (_SPECIFY if of.document == "specification" and self.at(of).state == "not written" else WRITER[of.document])), None)
                return Next(command(need.name, key)) if need.name == _IMPLEMENT else self._about(of, command(need.name, key))
        return None

    def _asks(self, key):
        """Whether the merged design of an Epic that is not built has an open question."""
        design = self.of(key, "design")
        return every((_not(self.built(key)), self.has_code(key), self.merged(design), self._question(design))) == YES

    def _settle(self, key):
        """5. The command that settles a question of the design."""
        return self._about(self.of(key, "design"), command(_DESIGN, key)) if self._asks(key) and self.can_run(_DESIGN, key) == YES else None

    def _own_ard(self, key):
        """6. What brings an ARD of the Epic itself up to date."""
        for of in self.ards(key) if self.has_code(key) == YES else ():
            found, now = self.up_to_date(of) if self.behind(of) == YES else (None, NO)
            if now == YES:
                return found
        return None

    def where_code_is(self, key):
        """(where the code of a built Epic stands, in the words of the report; the Next for it), by the entries of its record alone; (None, None) for any other Epic."""
        epic = self.epics[key]
        if epic.no_code or not epic.blocks:
            return None, None
        there = [code for code in epic.repos if code.name in self._recorded(key)]
        merged, check = every(code.merged for code in there), epic.check if epic.check and epic.check.day else None
        verify = Next(command(_CHECK, key))
        if not check:
            return "code merged, not checked" if merged == YES else "code written, not checked", verify
        if any(R._later((block.at, block.day), (check.at, check.day)) for block in epic.blocks):
            return "code changed after the check", verify
        if merged == NO:
            return "checked, code not merged", Next(self._merge_code(min((code for code in there if code.merged == NO), key=lambda code: code.name)))
        return ("done", None) if merged == YES else ("checked, merge not known", None)

    def _recorded(self, key):
        """The repositories that the record of an Epic names."""
        return {block.repo for block in self.epics[key].blocks}

    @staticmethod
    def _merge_code(code):
        return _merge(code.branch, code.name) if code.branch else _do(TO_MERGE, _repo(code.name))

    def _on_with_code(self, key):
        """7. The step for the code of a built Epic."""
        return self.where_code_is(key)[1]

    def _run_last(self, key):
        """8. The command for which only an open question of the specification calls."""
        return self._run(key, True)

    EIGHT = (_hand_off, _merge_it, _bring_up, _run, _settle, _own_ard, _on_with_code, _run_last)

    def then(self, key):
        """The step that follows one that brings a document up to date: the next one that the Epic would have if this document were merged and not behind."""
        found = self.next(key)
        return Rules(_as_merged(self.facts, found.of)).next(key).step if found.up else None

    def done(self, key):
        return self.where_code_is(key)[0] == "done"

    def settled(self, key):
        """Whether nothing is left to do for an Epic, and that is decided."""
        if key in self.leaving:
            return True
        if self.facts.plain or not (self.done(key) or self.epics[key].no_code) or self.next(key).step or self.needs(key):
            return False
        return not self._undecided(key)

    def _undecided(self, key):
        """The Opens that leave open which command an Epic needs, or what its next step is."""
        late = [self.behind(of) for of in self.ards(key)] if self.has_code(key) != NO else []
        said = [self.waiting(of) for of in self.own(key)] + [said for _, said, _ in self.rows(key)] + late + [self._all_read()]
        return tuple(dict.fromkeys(point for tri in said for point in tri.points))

    # ---- what an Epic waits for

    def is_own(self, found, key):
        """Whether a Next is a command for this Epic, that which hands off its epic.md among them."""
        return bool(found.step) and "run" in found.step and (found.of is None or found.of.key == key)

    def code_of(self, key):
        """[a Wait for the code of an Epic], one for each repository in which it is missing."""
        epic, recorded = self.epics[key], self._recorded(key)
        lacks = sorted((code for code in epic.repos if code.merged == NO), key=lambda code: (code.name not in recorded, code.name)) if epic.blocks else []
        if not lacks:
            return [Wait("code", key, merge=True, step=self.next(key).step)]
        build = None if self.facts.plain else command(_IMPLEMENT, key)  # to be run in the repository that only the design names
        return [Wait("code", key, repo=_repo(code.name), branch=quoted(code.branch, TITLE) if code.name in recorded and code.branch else None, merge=True, step=self._merge_code(code) if code.name in recorded else build) for code in lacks]

    def others(self, found, what):
        """[Wait] for the Epics of for_design(), <what> `design`, or of for_code(), <what> `code`."""
        out = []
        for to, said in found.items():
            if said != YES:
                out += [self._for_point(point, what == "code", to) for point in said.points]
            else:
                out += self.code_of(to) if what == "code" else [Wait("design", to, "design", step=self.next(to).step)]
        return self._each_once(out)

    def _for_point(self, point, merge=False, epic=None):
        what = "repository" if point.case in ("no clone", "not fetched") and point.repo else "point"
        return Wait(what, epic or (point.key if point.key in self.epics else None), repo=_repo(point.repo) if point.repo else None, merge=merge, step=self.point(point).step, point=point)

    def _each_once(self, waits):
        out = {}
        for wait in waits:
            out.setdefault(("point", self.point(wait.point).id) if wait.point else (wait.what, wait.epic, wait.document, repr((wait.file, wait.repo, wait.branch))), wait)
        return list(out.values())

    @_memo
    def waits(self, key):
        """[Wait]: what an Epic waits for whose next step is no command for it and that is not settled."""
        if key in self.leaving:
            return []
        lacks = self.written(self.of(key, "design")) != YES
        if self.facts.plain:
            return self._each_once([*self.others(self.for_design(key) if lacks else self.for_code(key), "design" if lacks else "code"), self._for_point(PLAIN)])
        found = self.next(key)
        if found.step:
            return [] if self.is_own(found, key) else [self._for_step(found, key)]
        if self.settled(key):
            return []
        epic_md, out = self.of(key, "epic.md"), []
        if self.at(epic_md).state == "not written":  # this clone alone holds one, and nothing but the user brings it on
            out.append(Wait("document", key, "epic.md", epic_md.file, merge=True))
        wanted = [need.name for need in self.needs(key)] + ([_DESIGN] if self._asks(key) else [])
        for name in dict.fromkeys(wanted):
            out += self._holds_up(name, key)
        if not lacks and self.built(key) != YES:
            out += self.others(self.for_code(key), "code")
        there = [code.merged for code in self.epics[key].repos if code.name in self._recorded(key)] if self.has_code(key) != NO else []
        out += [self._for_point(point, True, key) for point in every(there).points]
        out += [self._for_point(point) for point in (*self._undecided(key), *self.ready(key).points)]
        return self._each_once(out)

    def _for_step(self, found, key):
        """The Wait for what a next step brings on that is no command for the Epic."""
        step, of = found.step, found.of
        if of is None:
            return Wait("branch" if "merge" in step else "code", key, repo=step.get("in") or step["name"], branch=step.get("merge"), merge=True, step=step)
        branch = step.get("merge") or step.get("name")
        return Wait("branch" if branch else "document", of.key, of.document, of.file, branch=branch, merge=True, step=step)

    def _holds_up(self, name, key):
        """[Wait] for what keeps a command from running now."""
        out = []
        for of in self.built_on(name, key):
            if self.merged(of) == NO:
                copies = self.at(of).copies
                out.append(Wait("document", of.key, of.document, of.file, merge=True, step=self.revision(of)[0] if any(copy.kind in WAITING for copy in copies) else None))
            out += [self._for_point(point) for point in self.behind(of).points]
        return out + self.others(self._others(name, key), "design" if name == _DESIGN else "code")

    # ---- rule 7: the points

    def _names(self, many, key):
        """The documents <many>, each a Named, as a sentence about a document of the Epic, or the PRD, <key> names them."""
        out = []
        for of in many:
            word = KIND_WORDS.get(of.document)
            out.append("a document above it" if not word else word if of.document == "prd" or not of.key else "its " + word[len("the "):] if of.key == key else "%s of %s" % (word, of.key))
        return R._and(list(dict.fromkeys(out))) if out else "what it was built from"

    def _group(self, point):
        """What tells one point of the answer from another: Opens with the same are one, of several Epics."""
        case, own = point.case, point.key == self.facts.prd
        if case in LINE_CASES:
            return case, point.key, point.about, point.line
        if case == "not read" and point.path:
            return case, point.path
        if case in ("may concern", "no sources", "not read"):  # one cause for many Epics: what stands above, and not whose document it is
            return case, point.cause, own, point.document, [["own" if up.key == point.key else up.key, up.document, up.file] for up in point.of], point.items
        if case == "design or record first" and point.cause == "history":
            return case, point.cause
        if case in ("design or record first", "fixed since", "taken back"):
            return case, point.key, point.repo
        if case == "branches left out" and point.cause:
            return case, point.cause
        return {"no clone": (case, point.cause, point.repo, *([True] if point.on_server else [])), "not fetched": (case, point.repo), "circle": (case, point.epics), "no Epic": (case, point.items)}.get(case, (case,))

    def id_of(self, point):
        """A fingerprint of what tells a point from the others: the same in the next call as long as that is, and nothing else depends on the words of a line."""
        return "p" + hashlib.sha256(json.dumps(self._group(point)).encode()).hexdigest()[:12]

    def _of_document(self, of):
        document = self.at(of)
        return (*(document.behind.points if document.behind else ()), *self._unread(of), *self._lost(of))

    def _every_open(self):
        """Each Open that there is, whatever hangs on it."""
        facts = self.facts
        yield from (PLAIN,) if facts.plain else ()
        yield from self._all_read().points
        told = set()  # the keys that a line leaves open because several Epics claim them
        for key in self.active:
            epic, lines = self.epics[key], [*(point for edge in self.edges(key) for point in edge.points), *self.unknown(key)]
            told.update(point.about for point in lines if point.case == "taken over twice")
            yield from lines
            for of in self.own(key):
                yield from self._of_document(of)
            for code in epic.repos if not epic.no_code else ():
                yield from (*code.merged.points, *code.behind.points)
        for old in self._sorted(self.heirs):
            heir, rivals = self.heirs[old], self.rivals(old)
            if not heir.by and old not in told and (heir.at == old or rivals[:1] == (old,)):
                yield Open("taken over twice", about=old, claimed=rivals)
        for of in (*self.prds(), Named(facts.prd, "prd", facts.documents["prd"].file)):
            yield from self._of_document(of)
        yield from self.without().opens
        for ring in self.maybe():
            yield Open("circle", epics=ring, because=tuple(dict.fromkeys(point for one in ring for other in ring if one != other for point in self.for_code(one)[other].points)))

    @_memo
    def points(self):
        """[Point], in the order of CASES and then of the Epics that they are about."""
        groups, bears = {}, {}  # {the id of a point: its Opens}, {the id: {what it bears on: the Epics of which}}
        for point in self._every_open():
            groups.setdefault(self.id_of(point), []).append(point)
        for key in self.active:
            waits = [point for said in (*self.for_design(key).values(), *self.for_code(key).values()) for point in said.points]
            for word, opens in zip(BEARS, (self.ready(key).points, self.built(key).points, self.current(key).points, waits)):
                for point in opens:
                    groups.setdefault(self.id_of(point), []).append(point)
                    bears.setdefault(self.id_of(point), {}).setdefault(word, set()).add(key)
        out = []
        for name, opens in groups.items():
            first, on = next((point for point in opens if point.cause != "above"), opens[0]), bears.get(name, {})
            there = [point for point in opens if point.key in self.epics]
            owners = first.epics or tuple(self._sorted({point.key for point in there if (point.document, point.cause) == (first.document, first.cause)}))
            rest = self.active if first.case == "branches left out" or first == PLAIN else {point.key for point in there}.union(first.claimed if first.key is None else (), *on.values())
            about, cause, question, step = self._told(first, owners)
            out.append(Point(name, first.case, cause, about, question, step, first, owners, (*owners, *self._sorted(set(rest) - set(owners))),
                             ("waits",) if first.case == "circle" else tuple(word for word in BEARS if word in on), tuple(dict.fromkeys(map(self.id_of, first.because)))))
        return sorted(out, key=lambda point: (CASES.index(point.case), S.natural(point.epics[0]) if point.epics else [], S.natural(point.about), point.first.at or 0, point.id))

    @_memo
    def _by_id(self):
        return {point.id: point for point in self.points()}

    def point(self, point):
        """The Point that an Open belongs to."""
        return self._by_id()[self.id_of(point)]

    def _told(self, point, owners):
        """(what is not decided, its cause, the question that would settle it, the step that does) of a point about the Epics <owners>, by one of its Opens: fixed words, keys and ids of requirements alone."""
        case, cause, keys = point.case, point.cause, R._and(list(owners)) if owners else ""
        if case in LINE_CASES:
            return self._told_of_line(point)
        if case == "circle":
            return "whether %s form a circle" % keys, "They name each other, directly or through others, and something else that is not decided leaves open whether each waits for the code of the others.", "Do %s form a circle?" % keys, None
        if case == "no Epic":
            asked, unread = point.items[0], self.without().unread
            also = " The `## Covers` of %s cannot be read, so it may be covered there." % R._and(unread) if unread else ""
            return "which Epic %s belongs to" % asked, "No merged epic.md covers it." + also, "Which Epic does %s belong to?" % asked, next(row["step"] for row in self.without().requirements if row["id"] == asked)
        if case == "branches left out":
            one, more = point.about == "1", "" if cause == "unlisted" else "more "
            many = "one %sopen branch" % more if one else "%s %sopen branches" % (point.about, more)
            why = "More open branches change the folder of the PRD than the %d that are read." % BRANCHES
            if cause == "unlisted":
                why = "Git cannot list the folder of the PRD, or that of an Epic in it, on %s." % ("this branch" if one else "these branches")
            return "what %s hold%s" % (many, "s" if one else ""), why, "What do%s %s hold?" % ("es" if one else "", many), None
        if case in ("no clone", "not fetched", "taken back"):
            return "whether the code of %s is merged" % keys, MERGED_OR_NOT[case, cause], "Is the code of %s merged?" % keys, self._step_for_code(point)
        if case in ("design or record first", "fixed since"):
            why = {"history": "The design has changed, and the history that this clone holds does not show whether that was before or after the implementation record.",
                   "day": "The design changed on the day on which the code was written, and the implementation record does not say at which time that was."}.get(cause, "The design has changed, and a later fix has added its record, which no check has followed.")
            step = _do(TO_DEEPEN_THE_SPECS) if cause == "history" else self._for_epic(_CHECK, owners[0])
            return "whether the code of %s is behind" % keys, why, "Is the code of %s behind?" % keys, step
        return self._told_of_document(point, owners)

    def _for_epic(self, name, key):
        """A command for an Epic, None in a plain folder."""
        return None if self.facts.plain else command(name, key)

    def with_epics(self, keys):
        """The step that has the epic.md of some Epics written: one command on those of which nothing has to come first, else what has to for the first of them."""
        keys = self._sorted(keys)
        if self.facts.plain or not keys:
            return None
        free = [key for key in keys if not self._stopped(key)]
        return command(_EPICS, free) if free else self.revision(self.of(keys[0], "epic.md"))[0]

    def _told_of_line(self, point):
        key, old, claimed = point.key, point.about, R._and(list(point.claimed)) if point.claimed else ""
        step = self.with_epics({*([key] if key else []), *point.claimed})
        if point.case == "taken over twice":
            why = "More than one Epic has a claim to the place of %s%s: %s." % (old, ", which a line under Dependencies of %s names" % key if key else "", claimed)
            if not self.heirs[old].leaves:
                why = "What %s say of the Epics that they have taken over leads back to where it began." % claimed
            return "which Epic takes the place of %s" % old, why, "Which Epic takes the place of %s?" % old, step
        where = "A line under Dependencies of %s " % key
        if point.case in ("no such Epic", "own key"):
            why = "opens with %s, and no Epic has this key." % old if point.case == "no such Epic" else "opens with the key of that Epic itself."
            return "what %s waits for by the key %s" % (key, old), where + why, "What does %s wait for by the key %s?" % (key, old), step
        why = {"named elsewhere": "names %s in another place than its opening." % old}.get(point.case, "opens with %s, and says in words of its own that somebody does not wait." % old)
        if point.cause == "others":
            why = "opens with %s and others, and says of the others alone that they are not waited for." % old
        return "whether %s waits for %s" % (key, old), where + why, "Does %s wait for %s?" % (key, old), step

    def _step_for_code(self, point):
        if point.case == "taken back":
            return _do(TO_BUILD)
        if point.cause == "old":
            return _do(TO_UPDATE)
        look = TO_LOOK_AND_DELETE if point.on_server else TO_LOOK
        sentence = TO_FETCH if point.case == "not fetched" else {"none": TO_CLONE, "unreadable": TO_CLONE, "default": TO_ASK, "neither": look, "tip": look, "compared": look}.get(point.cause, TO_DEEPEN)
        return _do(sentence, _repo(point.repo or ""))

    def _told_of_document(self, point, owners):
        """A point on a document: whether it is behind, or what rests on one that cannot be read."""
        if point == PLAIN:
            return ("what is behind, and which commands the Epics need",
                    "The specs are read as a plain folder, which holds no earlier version of a document. So it is open too whether a built Epic still waits for code, whether Epics form a circle because of that, and which lines about waiting have changed.",
                    "What is behind, and which commands do the Epics need?", None)
        keys, word = R._and(list(owners) or [self.facts.prd]), KIND_WORDS.get(point.document, "a document")
        whose = word if point.document == "prd" else "%s of %s" % (word, keys)
        behind, ask = "whether %s is behind" % whose, "Is %s behind" % whose
        above = self._names(point.of, point.key) if point.of else "a document above it"
        if point.case == "not read" and point.path:
            rests = {"record": "whether %s is built" % keys, "epic.md": "for whom %s waits" % keys, "prd": "which requirements have no Epic", "_coverage.md": "which Epic an earlier plan gave a requirement to"}
            what = "what rests on a file of the specs that is not read, such as %s" % ("whether a revision of %s waits" % whose if point.cause == "copy" else rests.get(point.document, behind))
            why = "it holds no table that can be read" if point.cause == "table" else point.why or R.UNREAD
            return what, "This file is not read: %s." % why, "W" + what[1:] + "?", None
        if point.case == "not read":
            why = "The default branch does not hold %s any more, on which it was built." if point.cause == "absent" else "The clone lacks a version of %s, or a record there is in no form that can be read."
            return behind, why % above, ask + "?", _do(TO_DEEPEN_THE_SPECS)
        if point.case == "no sources":
            return behind, "It does not say what it was built from.", ask + "?", self._revise(point, owners)
        items = [*point.items[:8], *(["%d more" % (len(point.items) - 8)] if len(point.items) > 8 else [])]
        why = "Its sources do not name %s, which came after it, and nothing written says whether that concerns it." if point.cause == "arrived" else "Something has changed in %s, and nothing written says whether that concerns it."
        return behind, why % above, "%s: does %s concern it?" % (ask, "%s in %s" % (R._and(items), above) if items else "what has changed in %s" % above), self._revise(point, owners)

    def _revise(self, point, owners):
        """The step that settles whether a document is behind: the command that revises it. None but /product-workflows:epics takes several keys, and an Epic without code needs no other one."""
        if point.key == self.facts.prd:
            return self.revision(Named(point.key, point.document, point.file))[0]
        owners = [key for key in owners if point.document == "epic.md" or self.has_code(key) != NO]
        if self.facts.plain or not owners:
            return None
        if point.document == "epic.md":
            return self.with_epics(owners)
        return self.revision(next(of for of in self.own(owners[0]) if of.document == point.document))[0] if len(owners) == 1 else _do(TO_REVISE)

    # ---- rule 11: the requirements that no Epic covers

    @_memo
    def without(self):
        """requirements: each that no merged epic.md covers, with the Epic for which an earlier plan meant it, or the one of which a finished epic.md that waits covers it, and the step; partly: each of which an
        Epic covers a part while the plan has left another part to a second one; metrics: the ids of the success metrics that none covers, which belong to no Epic; unread: the Epics of which nobody can tell what they
        cover; opens: the Opens of all this."""
        facts, table, out = self.facts, self.facts.table, types.SimpleNamespace(requirements=[], partly=[], metrics=[], unread=[], opens=[])
        lost = lambda cause: Open("not read", cause, facts.prd, "_coverage.md", table.file, path=table.path, why=table.unread)
        if table.unread:
            out.opens.append(lost("document"))
        if facts.requirements is None:
            return out
        rows, merged = facts.requirements["requirements"], {}
        for key in self.active:
            document = self.epics[key].documents["epic.md"]
            if document.state == "merged":
                merged[key] = E.epic(document.text or "", document.path)
                out.unread += [key] if merged[key]["ids"] is None else []
        text, planned = table.text or "", {}
        if text.strip():
            try:
                planned = {path: self._sorted(E.entries(E.cells(line)[3], self.epics)[1]) for path, line in E.parse(text)[1].items()}
            except E.NotRun:
                text = ""
                out.opens.append(lost("table"))
        found, waits = E.compare(facts.requirements, merged, text), {}  # waits: {the id of a requirement: (an Epic, a finished epic.md of it that waits and covers it)}
        for key in self.active:
            copies = [copy for copy in self.epics[key].documents["epic.md"].copies if copy.kind in WAITING and copy.text is not None]
            for copy in sorted(copies, key=lambda copy: (WAITING.index(copy.kind), -(copy.at or 0))):
                for name, by in E.takers(rows, {key: E.epic(copy.text, copy.path)}).items():
                    if by:
                        waits.setdefault(name, (key, copy))
        free = lambda key: key in self.active and self.built(key) != YES  # an earlier plan counts for it still
        uncovered = set(found["uncovered"])
        for row in rows:
            name, said = row["id"], quoted(row["text"], LINE)
            if name in uncovered and row["type"] == "metric":
                out.metrics.append(name)
            elif name in uncovered:
                by, copy = waits.get(name, (None, None))
                meant = None if by else next(filter(free, planned.get(E.norm(name), ())), None)
                step = self.with_epics([meant]) if meant else None if not by else self._handoff(self.of(by, "epic.md")) if copy.kind == WAITING[0] else _merge(copy.branch)
                out.requirements.append({"id": name, "text": said, "planned_for": meant, "covered_by": by, "step": step})
                out.opens.append(Open("no Epic", items=(name,)))
            for key in self._sorted(key for key, names in found["waiting"].items() if name in names and key in self.active):
                out.partly.append({"id": name, "text": said, "planned_for": key, "step": self.with_epics([key]) if free(key) else None})
        return out

    # ---- what is shown beside

    def stands(self, key):
        """How far an Epic is."""
        epic = self.epics[key]
        if epic.documents["epic.md"].state == "not written":
            return "not written"
        return "built" if epic.blocks else next((word for word, name in (("designed", "design"), ("specified", "specification")) if epic.documents[name].state != "not written"), "drafted")

    def notes(self, key):
        """[a sentence] on what is odd about an Epic."""
        epic, out = self.epics[key], []
        if epic.no_code:
            there = [words for name, words in (("design", "a design"), ("record", "an implementation record")) if epic.documents[name].state != "not written"]
            out += ["Its epic.md says that it changes no code, and it has %s." % R._and(there)] if there else []
        if epic.documents["record"].text is not None and not epic.blocks:
            out.append("Its implementation record holds no entry, so it does not count as built.")
        for of in self.own(key):
            out += self.void(of)
        return list(dict.fromkeys(out))

    def void(self, of):
        """[a sentence] on each answer that counts for nothing: it names a version that the default branch did not come to after the one from which the document was built. An answer on that very one is left out:
        it was given before the document was built anew, and hides nothing."""
        document, built = self.at(of), set()
        with contextlib.suppress(L.LineageError, ValueError):
            built = {entry["blob"] for entry in L.read_record(document.text or "")[0]["upstreams"]}
        return ["An answer in %s accepts a version of %s for %s that the default branch did not come to after the one from which that was built, so it counts for nothing." % (
            self._names([by], of.key), self._names([above], of.key), self._names([of], of.key)) for above, by, blob in document.void if blob not in built]

    def changed_waits(self, key):
        """What has changed in the lines about waiting of a merged epic.md since the Epic's newest specification or design was built, or None: `came` and `went` hold each key for which the Epic waits since, or no
        more, as (the key, the line that names it now or, where none does, the one that did); `worded` each other changed line; `code_none` whether `code: none` came or went. A key of which it was or is open
        whether the Epic waits for it neither came nor went."""
        epic = self.epics[key]
        document, old = epic.documents["epic.md"], epic.before
        if key in self.leaving or old is None or document.state != "merged" or document.text is None or self.facts.plain:
            return None
        was, now = ([said for _, _, said in D.left_out(text, self.facts.prd, self.facts.keys)] for text in (old, document.text))
        new, lost = [said for said in dict.fromkeys(now) if said not in was], [said for said in dict.fromkeys(was) if said not in now]
        code = [_head(text).get("code") == "none" for text in (old, document.text)]
        if not new and not lost and code[0] == code[1]:
            return None
        waited = []  # of the version before and of this one: ({an Epic: the words of the line by which it is waited for}, the Epics of which that is open, {an Epic: the words of a line that names it})
        for lines in (_lines(self.facts, old, key), epic.lines):
            edges, _, named = self.read_lines(key, lines)
            sure = {edge.to: edge.line.text for edge in reversed(edges) if not edge.points}
            names = {to: line.text for line in reversed(lines) for one in (*line.opening, *line.further) for to in self._meant(one)}
            waited.append((sure, {edge.to for edge in edges if edge.points}.difference(sure, named), names))
        (had, unsure, _), (has, open_, names) = waited
        came = [(to, has[to]) for to in self._sorted(set(has).difference(had, unsure))]
        went = [(to, names.get(to, had[to])) for to in self._sorted(set(had).difference(has, open_))]
        told, counted = {line for _, line in (*came, *went)}, D._of_the_prd(key, self.facts.prd, self.facts.keys)
        about = lambda said: set(counted.findall(said))
        shown = [said for said in new if said not in told]
        for said in lost:  # one that was only worded anew is there already as it stands now
            again = [other for other in new if about(other) & about(said) or not about(other) and not about(said)]
            shown += [said] if said not in told and not again else []
        return {"came": came, "went": went, "worded": shown, "code_none": None if code[0] == code[1] else "came" if code[1] else "went"}


def _lines(facts, text, key):
    """What dependency_lines.py reads in a version of the epic.md of the Epic <key>."""
    return D.read(text, key, facts.prd, facts.keys)


def _revised(facts, held):
    """<facts> as they would be were a revision of an epic.md merged, <held> being its Epic and the copy, as far as the lines about waiting go."""
    key, copy = held
    epic = dataclasses.replace(facts.epics[key], lines=_lines(facts, copy.text, key), no_code=_head(copy.text).get("code") == "none")
    return dataclasses.replace(facts, epics={**facts.epics, key: epic})


def _as_merged(facts, of):
    """<facts> as they would be were the document that a Named names merged and not behind."""
    held = facts.documents if of.key == facts.prd else facts.epics[of.key].documents

    def done(document):
        return dataclasses.replace(document, state="merged", behind=NO, behind_of=(), accepted=(), copies=tuple(copy for copy in document.copies if copy.kind in ("merged", "notes")))
    there = held[of.document]
    held = {**held, of.document: [done(document) if document.file == of.file else document for document in there] if isinstance(there, list) else done(there)}
    if of.key == facts.prd:
        return dataclasses.replace(facts, documents=held)
    return dataclasses.replace(facts, epics={**facts.epics, of.key: dataclasses.replace(facts.epics[of.key], documents=held)})


# ---- the rules one by one, each by a Facts, or by the Rules of one

def _rules(facts):
    return facts if isinstance(facts, Rules) else Rules(facts)


def walk(facts, key):
    return _rules(facts).walk(key)


def waits_for_design(facts, key):
    return _rules(facts).for_design(key)


def waits_for_code(facts, key):
    return _rules(facts).for_code(key)


def circles(facts):
    return _rules(facts).circles()


def opens(facts, circle):
    return _rules(facts).opens(circle)


def order(facts):
    return _rules(facts).order()


def points(facts):
    return _rules(facts).points()


def needs(facts, key):
    return _rules(facts).needs(key)


def ready(facts, key):
    return _rules(facts).ready(key)


def next_step(facts, key):
    return _rules(facts).next(key)


def brings_up_to_date(facts, document):
    """The Next that brings up to date the document that a Named names, None where it is not behind."""
    rules = _rules(facts)
    return rules.up_to_date(document)[0] if rules.behind(document) == YES else None


def without_epic(facts):
    return _rules(facts).without()


def changed_waits(facts, key):
    return _rules(facts).changed_waits(key)


# ---- the answer -----------------------------------------------------------------------------------------------------------------------

class Answer(dict):
    """The answer as it is written, with the Rules by which it was worked out, for the two cuts of it: what a build asks can go beyond what the whole answer says of an Epic."""
    rules = None


def whole(facts, asked=None):
    """The whole Answer about the Epics <asked>, None for all, and about each one on which one of them depends or for which it waits."""
    rules = _rules(facts)
    facts, there = rules.facts, set()
    asked = [key for key in rules._sorted(facts.epics) if asked is None or key in asked]
    for key in asked:
        there |= {key, *rules.walk(key).possible, *rules.depends(key)}
    shown, active = _Shown(rules), [key for key in asked if key not in rules.leaving]
    nexts = {key: rules.next(key) for key in active}
    epics_too = [key for key in active if nexts[key].step == {"run": "%s %s" % (_EPICS, key)}]
    once = {}  # {a document: the Epics whose next step brings it up to date}
    for key in active:
        if nexts[key].up:
            once.setdefault(nexts[key].of, []).append(key)
    rest = rules.without()
    notes = [*facts.notes, *(Note("specs", UNREADABLE_COVERS % key) for key in rest.unread)]
    answer = Answer({
        "v": V, "read": {"prd": facts.prd, "ref": facts.ref and quoted(facts.ref, TITLE), "commit": facts.commit, "drafts": facts.drafts},
        "notes": [shown.note(note) for note in notes],
        "epics": {key: shown.epic(key, key in asked) for key in rules._sorted(there)},
        "order": [key for key in rules.order() if key in there],
        "circles": [{"epics": list(ring), "lines": shown.lines(rules.closing(ring)), "opens": rules.opens(ring)} for ring in rules.circles() if there.intersection(ring)],
        "points": [shown.point(point, there) for point in rules.points() if not point.epics or there.intersection(point.epics)],
        "above": {of.document: {**shown.document(of), "notes": rules.void(of)} for of in rules.prds()},
        "shared": [{**command(_EPICS, epics_too), "epics": epics_too}] if len(epics_too) > 1 else [],
        "once": [{**shown.named(of), "step": nexts[keys[0]].step, "epics": keys} for of, keys in once.items() if len(keys) > 1],
        "without_epic": {"requirements": rest.requirements, "partly": rest.partly, "metrics": rest.metrics}})
    answer.rules = rules
    return answer


class _Shown:
    """What the Rules say, as the values of the answer."""

    def __init__(self, rules):
        self.rules, self.facts = rules, rules.facts

    def note(self, note):
        out = {"repo": note.repo if note.repo == "specs" else _repo(note.repo), "why": note.why, "last_fetch": note.last_fetch}
        return {**out, "names": [quoted(name, LINE) for name in note.names]} if note.names else out

    def named(self, of):
        """A document as another one, or a wait, names it."""
        out = {"of": of.key if of.key and R.is_key(of.key) else None, "document": of.document if of.document in KIND_WORDS else "another document"}
        return {**out, "file": quoted(of.file, TITLE)} if of.document == "ard" and of.key != self.facts.prd else out

    def lines(self, closing):
        return [{"epic": key, "at": line.first, "keys": list(keys), "line": quoted(line.text, LINE)} for key, line, keys in closing]

    def copy(self, copy):
        return {"branch": quoted(copy.branch, TITLE) if copy.branch else None, "by": quoted(copy.by, TITLE) if copy.by else None, "on": copy.where, "is": copy.kind, "why": copy.why}

    def document(self, of):
        """A Doc."""
        rules, document = self.rules, self.rules.at(of)
        behind = document.behind if document.state == "merged" else None
        out = {"state": document.state, "copies": [self.copy(copy) for copy in document.copies if copy.where != "default" and copy.kind not in ("merged", "not read")],
               "behind": behind and behind.is_, "behind_of": [self.named(up) for up in document.behind_of],
               "accepted": [{**(self.named(up) if up else {"of": None, "document": None}), "in": by.document if by.document in KIND_WORDS else "another document", "by": quoted(who, TITLE) if who else None} for up, by, who in document.accepted],
               "step": self.step(of), "questions": document.questions}
        return {**out, "file": quoted(of.file, TITLE)} if of.document == "ard" and of.key != self.facts.prd else out

    def step(self, of):
        """What brings a document on: what waits of it, or what revises it where it is behind; None where the Epic does not need that."""
        rules, document = self.rules, self.rules.at(of)
        late, own = rules.behind(of) == YES, of.key != self.facts.prd
        if self.facts.plain:
            return None
        if any(copy.kind in WAITING for copy in document.copies) or own and of.document == "epic.md" and rules.draft(of.key) and (late or document.state == "not written"):
            return rules.revision(of)[0]
        if not late:
            return None
        if not own:
            return rules.up_to_date(of)[0].step
        return rules.revision(of)[0] if of.document == "epic.md" or rules.has_code(of.key) != NO else None

    def wait(self, wait):
        file = {"file": quoted(wait.file, TITLE)} if wait.document == "ard" and wait.epic != self.facts.prd and wait.file else {}
        return {"for": wait.what, "epic": wait.epic, "document": wait.document, **file, "repo": wait.repo, "branch": wait.branch, "merge": wait.merge, "step": wait.step,
                "point": self.rules.point(wait.point).id if wait.point else None}

    def waits(self, waits):
        return [self.wait(wait) for wait in waits]

    def point(self, point, there=None):
        """A Point. <there>: the Epics that the answer holds."""
        first, repo = point.first, None if point.first.cause == "history" else point.first.repo  # that is a matter of the specs, whichever the code
        return {"id": point.id, "case": point.case, "key": first.about if first.case in LINE_CASES else None, "claimed_by": list(first.claimed), "epics": [key for key in point.epics if there is None or key in there],
                "about": point.about, "cause": point.cause, "line": quoted(first.line or first.path, LINE) if first.line or first.path else None, "document": first.document,
                "repo": None if repo is None else _repo(repo), "question": point.question, "step": point.step, "bears": list(point.bears), "because": list(point.because)}

    def changed(self, key):
        found = self.rules.changed_waits(key)
        rows = lambda many: [{"key": to, "line": quoted(line, LINE)} for to, line in many]
        return found and {"came": rows(found["came"]), "went": rows(found["went"]), "worded": [quoted(line, LINE) for line in found["worded"]], "code_none": found["code_none"]}

    def code(self, key):
        """Where the code of a built Epic stands, None for any other one."""
        words = self.rules.where_code_is(key)[0]
        return words and {"step": words, "repos": [{"name": _repo(code.name), "branch": quoted(code.branch, TITLE) if code.branch else None, "merged": code.merged.is_, "behind": code.behind.is_} for code in self.rules.epics[key].repos]}

    def request(self, held):
        """What epic-requests.py says of one request to the Epic."""
        line, after = held.line, held.next
        step = None if self.facts.plain else _merge(after["merge"]) if after["merge"] else command(*after["command"].split(" ", 1)) if after["command"] else None
        return {"id": held.id, "by": held.a, "of": held.lead.key, "document": FILES.get(line.document, "epic.md"), "at": line.item.first, "words": quoted(held.words, LINE), "state": held.state,
                "branch": quoted(held.branch, TITLE) if held.branch else None, "step": step}

    def epic(self, key, asked):
        """An Epic; of one that another one has taken over, that alone."""
        rules, epic = self.rules, self.rules.epics[key]
        title = quoted(epic.title, TITLE)
        if key in rules.leaving:
            return {"title": title, "status": "taken over", "by": rules.heirs[key].by, "asked": asked}
        found, own = rules.next(key), {of.document: self.document(of) for of in rules.own(key) if of.document != "ard"}
        out = {
            "title": title, "status": "without code" if epic.no_code else "active", "by": None, "asked": asked, "stands": rules.stands(key), "code": self.code(key),
            "documents": {"epic.md": own["epic.md"], "ard": [self.document(of) for of in rules.ards(key)], **{name: own[name] for name in ("specification", "design", "record")}},
            "needs": [{**command(need.name, key), "why": need.why, "waits": self.waits(rules.others(rules._others(need.name, key), "design" if need.name == _DESIGN else "code"))} for need in rules.needs(key)],
            "ready": rules.ready(key).is_, "built": rules.built(key).is_, "current": rules.current(key).is_, "done": rules.done(key), "settled": rules.settled(key),
            "next": found.step, "then": rules.then(key), "waits": self.waits(rules.waits(key)), "implement_waits": self.waits(rules.others(rules.for_code(key), "code")),
            "depends": [{"on": to, "line": quoted(line.text, LINE)} for to, line in sorted(rules.depends(key).items(), key=lambda held: S.natural(held[0]))],
            "changed_waits": self.changed(key), "notes": rules.notes(key), "points": [point.id for point in rules.points() if key in point.epics]}
        if R.STATES_SHOWN:
            out["requests"] = [self.request(held) for held in self.facts.requests if held.lead.key == key]
        return out


# ---- the two cuts of the answer

def for_build(answer, key):
    """What /dev-workflows:implement asks before it builds the Epic <key>, whether it was built before or not: on the Epics that the walk of rule 6 reaches."""
    rules, by_id = answer.rules, {point["id"]: point for point in answer["points"]}
    shown, reach = _Shown(rules), rules.walk(key)
    missing, without, open_ = [], [], [*reach.points.get(None, ())]
    for to in rules._sorted(reach.possible):
        way, there, code = YES if to in reach.sure else Tri("open", reach.points[to]), rules.through(to), rules.has_code(to)
        if there == YES:
            continue  # its code is there, whatever it depends on itself
        if way == YES and code == NO:
            without.append({"epic": to, "title": quoted(rules.epics[to].title, TITLE)})
        elif way == code == YES and there == NO:
            missing.append(_missing(rules, shown, to))
        else:
            open_ += [*way.points, *there.points, *code.points]
    asks = list(dict.fromkeys(rules.point(point).id for point in open_))
    waited = [name for name in dict.fromkeys(wait["point"] for entry in missing for wait in entry["waits"]) if name and name not in asks]
    find = lambda names: [by_id.get(name) or shown.point(rules._by_id()[name]) for name in names]
    return {**{name: answer[name] for name in ("v", "read", "notes")},
            "build": {"epic": key, "ask": bool(missing or without or asks), "recommend_stop": bool(missing or asks), "missing": missing, "without_code": without, "points": find(asks), "waited": find(waited),
                      "again": command(_IMPLEMENT, key)["run"]}}


def _missing(rules, shown, key):
    """An Epic whose code is missing: how far it is, and what brings its code on or, where nothing does now, what it waits for."""
    epic, recorded = rules.epics[key], rules._recorded(key)
    codes = [code for code in epic.repos if code.merged == NO]
    far = FAR.get(rules.stands(key)) or ("built and not merged" if any(code.name in recorded for code in codes) else "no code yet")
    step = rules.code_of(key)[0].step
    return {"epic": key, "title": quoted(epic.title, TITLE), "far": far, "repos": [{"name": _repo(code.name), "branch": quoted(code.branch, TITLE) if code.branch else None} for code in codes],
            "step": step, "waits": [] if step else shown.waits(rules.waits(key))}


def for_review(answer, keys):
    """What the review of the Epics <keys> goes by: the order, and each circle, unclear line and circle that is not decided in which one of them has a part."""
    rules, findings = answer.rules, []
    shown = _Shown(rules)

    def find(what, epics, lines, says, point=None):
        first = point.first if point else None
        findings.append({"what": what, "case": point and point.case, "key": first.about if point and first.case in LINE_CASES else None, "claimed_by": list(first.claimed) if point else [], "epics": list(epics),
                         "lines": lines, "says": says, "point": point and point.id, "because": list(point.because) if point else []})
    for ring in rules.circles():
        if set(ring).intersection(keys):
            find("circle", ring, shown.lines(rules.closing(ring)), "These Epics wait for the code of each other, so none of them can be built first.")
    for point in rules.points():
        first = point.first
        if point.case == "circle" and set(point.owners).intersection(keys):
            find("circle open", point.owners, shown.lines(rules.closing(point.owners, True)), point.cause, point)
        elif first.line is not None and first.key in keys:
            find("line", [first.key], [{"epic": first.key, "at": first.at, "keys": [first.about], "line": quoted(first.line, LINE)}], point.cause, point)
    return {**{name: answer[name] for name in ("v", "read", "notes")}, "review": {"order": answer["order"], "findings": findings}}


# ---- reading, and the answer to it ------------------------------------------------------------------------------------------------------

def read_before(facts, specs):
    """Puts into each Epic the epic.md from which its newest specification or design was built, by their lineage records: of two versions the one that the default branch held later."""
    if facts.plain:
        return
    inside, found = (specs._ask("rev-parse", "--show-prefix") or "").rstrip("\n"), {}
    for key, epic in facts.epics.items():
        if not epic.documents["epic.md"].copies or epic.documents["epic.md"].copies[0].where != "default":
            continue
        held = {handle[1]: -version.order for version in reversed(specs.versions(key, "epic.md")) for handle in version.held}  # when the default branch held each version last
        blobs = []
        for name in ("specification", "design"):
            with contextlib.suppress(L.LineageError, ValueError):
                for entry in L.read_record(epic.documents[name].text or "")[0]["upstreams"]:
                    folder, _, file = (entry["path"] or "").rpartition("/")
                    if file == "epic.md" and specs._folders.get(inside + folder, key) == key and re.fullmatch("[0-9a-f]{40,64}", entry["blob"] or ""):
                        blobs.append(entry["blob"])
        if blobs:
            found[key] = ("blob", max(blobs, key=lambda blob: held.get(blob, float("-inf"))))
    specs.load(found.values())
    for key, handle in found.items():
        facts.epics[key].before = _read(specs, handle)[0]


def load(specs, repos, prd=None, epics=(), folder=None, drafts=False, fetching=True):
    """The Reading of a PRD, by its key or by those of some of its Epics; the parameters are the flags of the call `answer`. A Stop says why there is none."""
    clock, late = Clock(), []  # late: the note on the specs, where they could not be fetched
    with _with_last_fetch(late), in_time(clock.left()):
        return _load(clock, late, specs, repos, prd, tuple(epics), folder, drafts, fetching)


@contextlib.contextmanager
def _with_last_fetch(late):
    """A Stop out of what runs in it says too when the specs were fetched last, where <late> holds the note that they could not be fetched now. One of the caller's own stays as it is."""
    try:
        yield
    except (Stop, R.Stop) as why:
        said = str(why)
        if late and (why.why is None or why.why in WHYS):
            said += "; the specs could not be fetched now, and %s" % ("were fetched last at " + late[0].last_fetch if late[0].last_fetch else "nobody can tell when they were fetched last")
        raise Stop(why.why or "UNREADABLE", said)


def _load(clock, late, specs, repos, prd, epics, folder, drafts, fetching):
    top = os.path.realpath(specs) if specs and os.path.isdir(specs) else None
    if folder is None and not top:
        raise Stop("NO_SPECS", "SPECS_PATH names no folder" if specs else "SPECS_PATH is not set")
    home, ref, heads = top and (git(top, "rev-parse", "--show-toplevel") or "").rstrip("\n"), None, None
    if folder is None and R._under_git(top):
        ref = default_ref(top) if home else None
        if not ref:
            raise Stop("NO_SPECS" if home else "UNREADABLE", "the specs repository has no default branch that this clone knows" if home else "git could not read the specs repository")
        if fetching:
            got = fetch_all(Place("specs", top, ref), (), clock)[top]
            heads = got.heads
            late += [got.note] if got.note else []
    elif folder is None and os.path.islink(os.path.join(top, "specifications")):
        raise Stop("UNREADABLE", "the folder specifications is a symbolic link, so nothing was read behind it")
    held = read_specs(top or "", ref, prd, epics, folder, heads)
    history = History(held)
    facts = read_epics(held, history, heads, drafts, clock)
    facts.notes, facts.ref, facts.commit = [*late, *facts.notes], re.sub(r"^refs/(?:remotes|heads)/", "", ref) if ref else None, held.commit
    twice = [key for key in epics if any(note.why == TWICE % key for note in facts.notes)]
    lost = [key for key in epics if key not in facts.epics]
    if twice:
        raise Stop("AMBIGUOUS", "two folders have the key %s" % twice[0])
    if lost:
        raise Stop("NOT_FOUND", "no Epic %s was found in %s" % (lost[0], facts.prd))
    if not facts.epics:
        raise Stop("NO_EPICS", "%s has no Epic yet" % facts.prd)
    read_behind(facts, held)
    beside = [os.path.dirname(home or top)] if top else []
    read_code(facts, history, list(dict.fromkeys([*beside, *filter(None, repos.split(":"))])), clock, fetching)
    read_before(facts, held)
    if R.STATES_SHOWN:
        facts.requests = R.work_out(held).requests
    return Reading(facts, held, clock, list(epics) or None, late)


class Reading:
    """What was read of a PRD, and the answer to it. Beside the answer it gives epic-report.py what that one needs for its own: each text in it is somebody else's as it stands in the repository, to be cleaned and cut (quoted)
    before it is written anywhere."""

    def __init__(self, facts, specs, clock, asked=None, late=()):
        self._rules, self._specs, self._clock, self._asked, self._late = Rules(facts), specs, clock, asked, late
        # the top of the specs; the default branch, None in a plain folder; its commit; the PRD's folder, from the top
        self.place = {"root": specs.top, "ref": specs.ref, "commit": specs.commit, "folder": specs.prd[1]}
        # {each Epic, those that only a branch or this clone holds among them: what its epic.md says, and who has changed a document of it on an open branch}
        self.epics = {key: {"folder": epic.folder, "title": epic.title, "goal": epic.head.get("goal") or "", **{name: epic.head.get(name) for name in ("target", "assignee", "workitem_key")},
                            "changed_on": epic.changed_on} for key, epic in facts.epics.items()}

    def answer(self, epics=None):
        """The whole Answer about the Epics <epics>; None: those about which this was read. It asks git nothing."""
        return whole(self._rules, self._asked if epics is None else epics)

    def text(self, key, name):
        """A file of the Epic's folder as the default branch holds it, "" where it holds none; <key> None: of the PRD's."""
        for folder in self._specs.parents if key is None else [folder.path for folder in self._specs.merged.get(key, ())]:
            handle = self._specs.files.get("%s/%s" % (folder, name))
            if handle:
                return _read(self._specs, handle)[0] or ""
        return ""

    def left(self):
        """The seconds that are left of WHOLE."""
        return self._clock.left()

    @contextlib.contextmanager
    def in_time(self):
        """Ends what runs in it, which goes on from this reading, once these seconds are over. The Stop is like one of load()."""
        with _with_last_fetch(self._late), in_time(self.left()):
            yield


# ---- the call -------------------------------------------------------------------------------------------------------------------------

FLAGS = {"v": True, "specs": True, "repos": True, "out": True, "prd": True, "epic": True, "folder": True, "for": True, "drafts": False, "no-fetch": False}  # whether it takes a value
CALLERS = {"build": "dev-workflows", "review": "product-workflows"}  # which plugin asks for which cut


def arguments(argv):
    """The flags of the call `answer`: specs, repos, out, prd, epics, folder, purpose, drafts, fetching. A caller of another shape is told so first, since it
    can have flags that this program does not know."""
    value = lambda flag: next((argv[n + 1] for n, word in enumerate(argv[:-1]) if word == flag), None)
    if argv[:1] != ["answer"]:
        raise Stop("USAGE", "the call is answer")
    if not re.fullmatch("[0-9]{1,6}", value("--v") or ""):
        raise Stop("USAGE", "--v, the number of the answer's shape that the caller reads, is missing")
    if int(value("--v")) != V:
        lags = "workflows-core" if int(value("--v")) > V else CALLERS.get(value("--for"), "the plugin that asks")
        raise Stop("VERSION", "the caller reads version %d of the answer and this program gives version %d: update %s" % (int(value("--v")), V, lags))
    given, words = {}, iter(argv[1:])
    for word in words:
        name = word[2:] if word.startswith("--") else None
        if name not in FLAGS:
            raise Stop("USAGE", "answer takes --%s alone" % ", --".join(FLAGS))
        held = next(words, None) if FLAGS[name] else ""
        if held is None or "\n" in held or "\r" in held or FLAGS[name] and not held and name not in ("specs", "repos"):
            raise Stop("USAGE", "the value of --%s is missing, or holds a line break" % name)
        given.setdefault(name, []).append(held)
    if any(len(held) > 1 for name, held in given.items() if name != "epic"):
        raise Stop("USAGE", "only --epic may come more than once")
    if not {"specs", "repos", "out"} <= given.keys() or ("prd" in given) == ("epic" in given):
        raise Stop("USAGE", "answer takes --specs, --repos and --out, and one of --prd and --epic")
    purpose, epics = given.get("for", [None])[0], list(dict.fromkeys(given.get("epic", ())))
    if purpose is not None and (purpose not in CALLERS or not epics or purpose == "build" and len(epics) > 1):
        raise Stop("USAGE", "--for is build, with one --epic, or review, with one for each Epic")
    for name in ("prd", "epic"):
        if not all(map(R.is_key, given.get(name, ()))):
            raise Stop("BAD_KEY", "the value of --%s is no key, such as %s" % (name, "ACME-7" if name == "prd" else "ACME-7-01"))
    folder = given.get("folder", [None])[0]
    if folder is not None and not os.path.isabs(folder):
        raise Stop("USAGE", "the value of --folder is no whole path")
    if not given["specs"][0] and folder is None:
        raise Stop("NO_SPECS", "SPECS_PATH is not set")
    return types.SimpleNamespace(specs=given["specs"][0], repos=given["repos"][0], out=given["out"][0], prd=given.get("prd", [None])[0], epics=epics, folder=folder,
                                 purpose=purpose, drafts="drafts" in given, fetching="no-fetch" not in given)


def _write(folder, answer):
    """The path of the new file in <folder> that holds the answer, for the user alone. It takes no other file's place, a link among them, and goes again where it
    cannot be made whole."""
    path, data = os.path.join(folder, RESULT), json.dumps(answer, ensure_ascii=False, indent=1).encode("utf-8", "replace") + b"\n"
    try:
        os.makedirs(folder, exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    except OSError as why:
        raise Stop("USAGE", "--out holds an %s already" % RESULT if isinstance(why, FileExistsError) and os.path.isdir(folder) else "the answer could not be written to --out")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
    except BaseException as why:
        with contextlib.suppress(OSError):
            os.unlink(path)
        if isinstance(why, OSError):
            raise Stop("USAGE", "the answer could not be written to --out")
        raise
    return path


def main(argv):
    if argv[:1] == ["--selftest"]:
        return _run_selftest(argv[1:])
    if argv[:1] == ["--speed"]:
        return _load_selftest() or globals()["speed"](argv[1:])
    try:
        flags = arguments(argv)
        reading = load(flags.specs, flags.repos, flags.prd, flags.epics, flags.folder, flags.drafts, flags.fetching)
        with reading.in_time():
            answer = reading.answer()
            if flags.purpose:
                answer = for_build(answer, flags.epics[0]) if flags.purpose == "build" else for_review(answer, flags.epics)
        path = _write(flags.out, answer)
    except Stop as why:
        print("epic-needs: not run (%s: %s)" % (why.why, why), file=sys.stderr)
        return 2
    except Exception as error:  # never a part of an answer, and never a text that this program did not write itself
        print("epic-needs: not run (INTERNAL: an error that nobody has thought of, %s)" % type(error).__name__, file=sys.stderr)
        return 2
    print(path)
    return 0


def _load_selftest():
    """The self-test, and the PRD that --speed takes the time for, once: executed in this module's namespace, since its tests reach the script through its own
    names and patch it there. 0, or 2 where the file is not there to run, cannot be read, or rebinds a name that this module held, since the script's own code
    would then meet the file's object under that name."""
    path, scope = os.path.normpath(SELFTEST_FILE), globals()
    if "GROUPS" in scope:
        return 0
    try:
        with open(path, encoding="utf-8") as fh:
            source = fh.read()
    except (FileNotFoundError, NotADirectoryError):
        print("epic-needs: not run (the self-test is not shipped with the plugin; run it from the repository: %s is not there)" % path, file=sys.stderr)
        return 2
    except OSError as why:
        print("epic-needs: not run (the self-test could not be read: %s: %s)" % (path, why.strerror), file=sys.stderr)
        return 2
    before = dict(scope)
    exec(compile(source, path, "exec"), scope)
    rebound = sorted(name for name, value in before.items() if scope.get(name, value) is not value)
    if rebound:
        print("epic-needs: not run (the self-test file redefines a name of the script: %s)" % ", ".join(rebound), file=sys.stderr)
        return 2
    return 0


def _run_selftest(args):
    return _load_selftest() or globals()["selftest"](args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
