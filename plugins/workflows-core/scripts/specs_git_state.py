"""specs_git_state.py — the run's state record, one file per (session, command), for specs-git.py.

The record lives outside every repository, under ~/.claude/dev-workflows/specs-git/<session>/<command>.json,
keyed by the CLAUDE_CODE_SESSION_ID environment variable (Claude Code sets it in Bash tool subprocesses) and
the command. A different command typed in the middle of another run (specs-repo-git §3.5) is kept off the open
run's record by its own file; the same command typed twice, by parking: the second run's start moves the first's
record aside to <command>.<stamp>.json, the stamp its started with "-" and ":" removed (park) -- still protecting its
branch where the two starts' run key sets differ -- and each run names its
own record by any started its starts returned (find; end, declined, and start --rerun and --resume, by --started), so
the two may end in either order, the second's end restoring the first's record (unpark), and the first's re-run
saving its new record under a stamp of its own (stamped). save, load and remove take that path as at. Python standard library
only; loaded by specs-git.py only for the subcommands that need it.

Of the fields start keeps: branch is the branch HEAD stands on when a start call returns (null on a detached HEAD,
or where the gate did not pass); stage is the stage of specs-preflight start goes on from; settle_todo is null until
the settle loop computes, on entering it, the branches it has still to settle; pending holds the settle loop's
branches whose push origin rejected as non-fast-forward, each {branch, set_upstream, standing}, standing the branch
the run stood on then; budget is the last start call's --budget where it was not the default, which the start --resume
a budget stop or a replay names repeats, and which resumable's argument test never reads; reported holds each
once-a-run report start printed (pre.merged-unknown and pre.scope-failed with their branch, pre.status-failed), so a
resume or a --rerun never prints one again; stay is null, or {branch, kind, reason, merged, command}: the plugin branch
the preflight ended on without leaving it, though it would have left it (specs-repo-git §4 step 1), which end reads --
its kind one of specs-git.py's STAY_KINDS (mid-run, one kept while another run of the session was open there; else
merged, one branch-merged read merged; else unkeyed, one no key of the run names), merged the branch's merged answer
whatever the kind, reason why it stayed, one of STAY_REASONS (g1; unlisted, status could not run; refused, git refused
the merged-branch leave's switch, B2's or B4's; stopped, an early stop before the switch; mid-run), and command the open
run's command where the run was typed mid-run, else null; each preflight derives its own, so a --rerun starts with none,
and a start that leaves the branch clears it. A record an earlier version of this plugin wrote holds merged_stay,
{branch, reason}, in its place, which load maps to a stay of kind merged with its merged flag set. start_dirty is null,
or {path: blob, null or false}: the snapshot of the session files dirty when the run's start took it, each path's
working copy kept as a blob (null for a path with no file, false for one a filter driver leaves untold), taken by a fresh start that is not a --rerun, where the gate passed, no
misrooted flag stands and session-branch mode is not on, and null where it could not be taken; every start call whose
gate passed narrows it as it returns to the paths still dirty, each keeping its blob, and a --rerun carries its first
start's. midrun is null, or {command, started, branch, keys}: the open run this one was typed under (specs-repo-git
§3.5), keys its key set when this run started (a record an earlier version wrote lacks it).
protects is true, save on a record a later start of the same command with the same run key set, or where either start
recorded none, parked or marked so (stop_protecting) -- a restart, after which it no longer protects its branch, and
the later run's own record protects it while that run stands (§3.5); one parked by a later start whose key set
differs keeps it true; and it is false on a record whose protection a later start's question ended (specs-repo-git
§3.5, *A pipeline command asks first*), or a re-run's or a continuation's before a move (*A re-run asks before it moves*), or
the one row C's repair asks before its switch (phase-handoff §3.3's *Row C's repair*), or the one branch-check
asks before its switch or its fast-forward of the run's own branch (phase-handoff §6.2), or the one a handoff asks before its own move (phase-handoff
§2.2's *The move asks first*), which then holds ask_ended_by. park sets it by the two starts' key sets (the
start passes protects), or false where a question's answer parks it, stop_protecting writes it false, unpark keeps it
as it stands, a re-run of a parked record keeps it on the record it saves in its place, and a
re-run of the record at <command>.json saves a new record, its protects true. parked is true on a record park moved aside,
and only there: unpark takes no other, so a record a declined call made at a derived path (find) is never taken for a
parked one. started_before lists the started of each earlier start of the run whose record a re-run, or a continuation that
started afresh on its own record -- named by --started, or, named by none, one marked call_returned false --
took over, oldest first, so that find reaches the run's record by any stamp its
starts returned; a record whose started another record of its command lists there is one a re-run cut off between its
save and its removal of the file it re-ran from left behind: records() leaves it out, so no reader restores it, reads
it as open or names it, and the next save or the removal of the record that lists it, or the save of another run's
record over that one, removes it. call_returned is false from the first write of a plain start or a continuation given
no --started -- calls whose run learns the stamp only from their JSON -- until that call returns its JSON, an error's
included; a named call or a re-run, whose run holds a stamp already, never writes it false. So a record such a call
left where the harness stopped it keeps it false -- until a later start parks it and an end restores it (unpark),
which marks it true. ask_ended_by is null, or {command, at}: the command whose question -- its start's, its
re-run's or continuation's, its row C repair's, its branch-check switch's or its handoff move's -- was
answered "Finished or abandoned" for this record's run, and the stamp of the answer call that ended its protection (park or
stop_protecting, given ended_by). gate_repaired lists the gated paths whose row C repair the run has made
(workflows-core:phase-handoff §3.3's *Row C's repair*), each once, written by require-on-main --repair before its
switch: the gate offers no second repair of a path it holds, and a second --repair call for one is a usage error.
origin_asked is null until a read of the run asks origin which branches it has -- a require-on-main, for a path the
default branch does not hold (§3.2 there), a producer's branch-check (§6.2 there), or ask-origin (addressing §3) -- then "answered", or "short" where origin did not answer or a plugin branch it named
could not be fetched: it stands for the run, so no later one asks before it answers that no branch holds a path, or that none is open.
origin_gone is null where no ask-origin of the run has had an answer, the last one having failed or not asked among the causes, and
so never says that no branch is gone; else the list, sorted, empty where there is none, of the full refs of the branches, of any
prefix, origin has no longer: refs/remotes/origin/<name>, and refs/heads/<name>, this clone's own branch of that name, where
the first holds all of it (specs_git_handoff.py's ask_origin). origin_whole goes with it: whether that call left every branch
origin named, of any prefix, on its remote-tracking ref here at its commit, in a clone that is not partial, so that a locate
--create of the run takes origin's branches from these refs and asks no second time; false where no call had an answer. login_unanswered is true once a call of the run to origin came back
without a login, and every later call of the run then asks for none (specs-repo-git §3.2's *One login question a run*);
specs-git.py's asked_once alone writes it, and a --rerun, the same run, keeps it. A push of the run's that lands takes its branch out of origin_gone again. gate_switched lists the branches branch-check --switch moved the run onto (workflows-core:phase-handoff §6.2's
*Switch*), each once, written once the switch went through from another branch: require-on-main's row B reads a
branch it holds as the run's own (§3.3), the script having moved the run there. handoff_consent is {} until a
handoff's consent step is prepared (workflows-core:phase-handoff §4.3): each handoff's
entry, under its label ("" where it has none), is {class, remote, noted, answer, acted, at} -- class the array its
--class named; remote and noted what §2.1's probe found (origin, none or unreachable; null, fetch-failed or
no-default); answer null until handoff answer records the option picked (1, 2 or 3), a later answer replacing it;
acted false until handoff act reaches an outcome of its own on that answer -- marked true before its gate's or HEAD's
refusal, before the Gate failed row of a failure it meets past its consent check and before its move, or once its
open-run test found no run open or the answer ended each, before its move or git's refusal of it, and never while its
moving question stands (phase-handoff §2.2's *The move asks first*) -- or until handoff answer --not-run closes that
answer, printing its Gate failed line (§4.3's *Where the script records the answer*), which also sets closed true, an
answer recorded again without it reopening the entry, acted and closed false; at the stamp of the call
that last wrote it -- written afresh by each prepare call for its label, the choice asked again; and, once handoff
answer has recorded an answer, paths, the handoff's declared paths that call was given, which specs-git.py end names
in its line for an answer 1 -- an answer the run did not close with --not-run -- never acted on [M4], later,
whether that call was given --later (true or false; an entry an earlier version wrote holds none, read as false) --
on an answer 2 or 3 recorded with it and never recorded again without it, specs-git.py end prints the Declined by
the user line that call did not, naming those paths, and adds them to its declined list (phase-handoff §4.3's *Where
the script records the answer*) -- and declined, the paths that call recorded in the record's declined list
(add_declined; [] on option 1 and under --later), which an answer recorded again, or a prepare call made again,
takes off that list, save a path another label's entry declares in its declined (phase-handoff §4.1's *A consent
choice asked again*). handoff_branches is
[] until a handoff act call stands on the branch phase-handoff §2.2 settled for its handoff: each entry is {label,
branch, how, prefix, at} -- label the handoff's ("" where none), branch the branch, how create, suffix or reuse as
§2.2's rules settled it, prefix the call's --prefix, at the stamp of that call -- one per label, a later call for the
label replacing it; once that call has reached §4.1's row, the entry also holds what handoff pr's line carries (§2.2's
*Where the script runs the handoff*): row, the row reached; sha, the commit made or the tip a re-publish pushed, else
null; paths, the paths the commit carried; clauses, §4.1's clauses the line carries; line, §2.3's Nothing to commit
line where §2.6's *An earlier session's push* or *A reused branch with no pull request* names handoff pr, else null;
and nothing_at, where §2.3's two tests placed a deliverable nothing committed, else null.
tail is {} until a call of specs-git.py's tail records a member of the run's tail there: each
member's entry is {at, outcome, call} -- at, the attempt's stamp; outcome started until the call ends, then done or
failed; call, the call that made it -- which the call writes before anything else, so a call that fails still counts
as made, and which a --rerun keeps. A record an earlier version wrote can lack stay, start_dirty, midrun, protects,
parked, started_before, call_returned, tail, ask_ended_by, gate_repaired, origin_asked, gate_switched, handoff_consent,
handoff_branches, session_commits, origin_gone, origin_whole and login_unanswered: load gives each its default (call_returned true: returned; tail {}: no member called; ask_ended_by
null: no question ended it; gate_repaired []: no path repaired; origin_asked and origin_gone null: not asked; origin_whole false: a locate asks; login_unanswered false: a call may ask; gate_switched []: no switch made; handoff_consent
{}: no consent step prepared; handoff_branches []: no handoff
stands on a branch; session_commits []: no lift committed). session_commits lists the commits a lift before a gate's, a
branch-check's or a handoff's move made on the session branch, {sha, paths} each, which the run's end counts as its own
and pushes (specs-repo-git §8.3). held_changed holds
the paths the held stage took out of their held entries as changed since they were held (specs-repo-git §3.2), which
the flush reports for each it commits (§3.4); a record that lacks it reads as holding none. held_attempted holds the
held entries (each held commit's id) the held stage has tried in this start and reported held again or stuck, which a
resumed stage keeps and does not report again (§3.2), cleared as the stage ends; a record that lacks it reads as
holding none.
"""

import calendar
import copy
import json
import os
import re
import tempfile
import time

VERSION = 1
SESSION_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")
COMMAND_RE = re.compile(r"/[a-z][a-z0-9-]*")
STAMP = "%Y-%m-%dT%H:%M:%SZ"
STARTED_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")  # a record's started, as STAMP writes it
# A record file's name: <name>.json, or <name>.<stamp>.json -- park's, or a derived path find names -- <stamp> a
# started with "-" and ":" removed, and -2, -3 where park found it taken.
_FILE_RE = re.compile(r"([a-z][a-z0-9-]*)(?:\.([0-9]{8}T[0-9]{6}Z(?:-[0-9]+)?))?\.json")

# The record's keys and their defaults; a key outside this table is refused on new() and save().
FIELDS = {
    "version": VERSION,
    "session": "",
    "command": "",
    "started": "",
    "updated": "",
    "args": {},  # the start call's arguments: specs, keys, commit_key, register_rebuild
    "started_by_script": True,
    "specs": "",
    "env_line": None,
    "gate": None,
    "top": None,
    "keys": [],
    "commit_key": None,
    "register_rebuild": None,
    "specs_git": None,
    "misrooted_notice": None,  # a list of lines
    "guard": None,
    "guard_block": None,
    "guard_paths": [],
    "guard_in_progress": None,  # G1's: the marker or unmerged path of a merge, cherry-pick or revert in progress
    "guard_unread": [],  # G1's: the listed paths a filter driver applies to, which no read could tell were changed
    "default": None,
    "default_ref": None,
    "remote": None,
    "offline": False,
    "mode": None,
    "session_branch": None,
    "session_branch_created": None,
    "session_commits": [],  # [{sha, paths}]: what a lift between the start and the end committed to the session branch (§8.3)
    "b2_left": None,
    "b4_left": None,
    "stay": None,  # {branch, kind, reason, merged, command}: the branch the preflight stayed on and would have left
    "start_dirty": None,  # {path: blob | None | False}: the session files dirty when the start took its snapshot
    "midrun": None,  # {command, started, branch, keys}: the open run this one was typed under
    "protects": True,  # false on a record a later start of its command with the same key set, or keyless, parked or
    # marked (stop_protecting), and kept by the end that restores it; true where the key sets differed
    "parked": False,  # true on a record park moved aside for a later run of the same command
    "started_before": [],  # the started of each earlier start of the run whose record a later start of it took over
    "call_returned": True,  # false from an unnamed plain start's or continuation's first write until its JSON returns
    "branch": None,  # the branch HEAD stands on when a start call returns
    "advised_D": [],
    "reported": [],  # start's once-a-run reports printed: "<template id>[ <branch>]"
    "declined": [],
    "stage": "new",
    "pending": [],
    "settle_todo": [],
    "held_changed": [],  # the held stage's changed held files, which the flush reports where it commits them
    "held_attempted": [],  # the held entries this start's held stage has tried and reported, kept on a resume
    "budget": None,  # a start call's --budget where it was not the default; never part of args
    "end_commit": None,
    "tail": {},  # member -> {at, outcome, call}: each member of the tail the run has called (specs_git_tail.py)
    "ask_ended_by": None,  # {command, at}: the command whose question's answer ended this run's protection (§3.5)
    "gate_repaired": [],  # the gated paths whose row C repair this run has made (phase-handoff §3.3), each once
    "origin_asked": None,  # what came of a read of this run asking origin for its branches (§3.2 and §6.2 there)
    "origin_gone": None,  # the refs of branches origin has no longer, as ask-origin last found them; None: not asked
    "origin_whole": False,  # whether that call left every branch origin named on its ref here, so that a locate --create asks no more
    "login_unanswered": False,  # whether a call of this run to origin came back without a login, so none asks any more
    "gate_switched": [],  # the branches branch-check --switch moved this run onto (phase-handoff §6.2), each once
    "handoff_consent": {},  # label -> {class, remote, noted, answer, acted, at[, probed, paths, declined, later, closed]}: §4.3
    "handoff_branches": [],  # {label, branch, how, prefix, at[, row, sha, paths, clauses, line, nothing_at]} (§2.2-§2.5)
}


class NoSession(Exception):
    """No usable session id: the record cannot be keyed, so the caller reports `not run`."""


def session_id():
    value = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    if not SESSION_RE.fullmatch(value):
        raise NoSession("CLAUDE_CODE_SESSION_ID is unset or not a session id")
    return value


def root():
    return os.path.join(os.path.expanduser("~"), ".claude", "dev-workflows", "specs-git")


def path(session, command):
    if not COMMAND_RE.fullmatch(command):
        raise ValueError("a command is /<name>, got %r" % command)
    if not SESSION_RE.fullmatch(session):
        raise ValueError("not a session id: %r" % session)
    return os.path.join(root(), session, command.lstrip("/") + ".json")


def _stamp(started):
    """The stamp a record's file name carries for <started>: STAMP's text with "-" and ":" removed."""
    if not isinstance(started, str) or not STARTED_RE.fullmatch(started):
        raise ValueError("not a started stamp: %r" % (started,))
    return started.replace("-", "").replace(":", "")


def _now():
    return time.strftime(STAMP, time.gmtime())


def _check_keys(rec):
    unknown = sorted(set(rec) - set(FIELDS))
    if unknown:
        raise ValueError("unknown record key: %s" % ", ".join(unknown))


def add_declined(rec, paths):
    """The paths a run's user declined to stage (phase-handoff §4.3, options 2 and 3) appended to <rec>'s declined list,
    each once and in order, a path it holds already left where it stands: the paths given, each once, returned. The
    one rule by which specs-git.py's declined and handoff answer record a decline."""
    added = []
    for p in paths:
        if p not in added:
            added.append(p)
    held = list(rec.get("declined") or [])
    rec["declined"] = held + [p for p in added if p not in held]
    return added


def new(command, **values):
    rec = copy.deepcopy(FIELDS)
    _check_keys(values)
    rec.update(copy.deepcopy(values))
    rec["session"] = rec["session"] or session_id()
    rec["command"] = command
    rec["started"] = _now()
    return rec


def load(session, command, at=None):
    """The record of <session> and <command> -- at <at>, the record file to read in place of <command>.json, where
    given -- or None where none stands there, it cannot be read, or another version wrote it."""
    return _read(at or path(session, command))


def _read(target):
    try:
        with open(target, encoding="utf-8", errors="surrogateescape") as fh:  # a path that is not UTF-8, as written
            rec = json.load(fh)
    except (OSError, ValueError):
        return None
    if not isinstance(rec, dict) or rec.get("version") != VERSION:
        return None
    if "merged_stay" in rec:  # an earlier version's record: its stay was always a merged one
        old = rec.pop("merged_stay")
        if isinstance(old, dict) and old.get("branch") and rec.get("stay") is None:
            rec["stay"] = {"branch": old["branch"], "kind": "merged", "reason": old.get("reason"), "merged": True,
                           "command": None}
    # fields a record an earlier version wrote can lack, each taking its default
    for key in ("stay", "start_dirty", "midrun", "protects", "parked", "started_before", "call_returned", "tail",
                "ask_ended_by", "gate_repaired", "origin_asked", "gate_switched", "handoff_consent", "handoff_branches",
                "session_commits", "origin_gone", "origin_whole", "login_unanswered"):
        rec.setdefault(key, copy.deepcopy(FIELDS[key]))
    return rec


def save(session, command, rec, at=None):
    """<rec> written as the record of <session> and <command> -- at <at>, the record file to write in place of
    <command>.json, where given -- its updated stamp set to now; then each file it left behind removed
    (_remove_left_behind). Where <at> already holds a record -- another run's among them -- it is read before the
    write, and each file it left behind is removed once <rec> is written, as its own removal would: once it is
    overwritten, nothing lists their stamps, and they would be listed, restored and named again. Nothing is removed
    before the write, so a save the disk refuses removes nothing. Whose record it is goes untested, since a started
    stamp tells two runs apart only to the second: for one of this run's records the files are the ones <rec> lists
    too."""
    _check_keys(rec)
    rec["updated"] = _now()
    target = at or path(session, command)
    there = _read(target)
    _write(target, rec)
    if there is not None:
        _remove_left_behind(session, command, there, target)
    _remove_left_behind(session, command, rec, target)


# The record files this process has written (_write), each counted once it is in place: a caller making several
# writes one after another tells by it whether one the disk refused came after one it made -- specs-git.py's start,
# whose writes before its first save exit 2 only where none was made.
WRITES = [0]


def _write(target, rec):
    """<rec> written to <target> whole or not at all: a temporary file beside it, then replaced; counted in WRITES
    once replaced."""
    directory = os.path.dirname(target)
    os.makedirs(directory, mode=0o700, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", errors="surrogateescape") as fh:  # a non-UTF-8 path's own bytes
            json.dump(rec, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, target)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    WRITES[0] += 1


def saved_within(rec, minutes=15):
    """Whether <rec> was saved within the last <minutes>, by its updated stamp; False where that cannot be read."""
    try:
        updated = calendar.timegm(time.strptime(rec.get("updated") or "", STAMP))
    except (ValueError, TypeError):
        return False
    return 0 <= time.time() - updated <= minutes * 60


def resumable(rec, args, minutes=15):
    if rec.get("stage") == "done" or rec.get("args") != args:
        return False
    return saved_within(rec, minutes)


def _rmdir_if_empty(directory):
    try:
        os.rmdir(directory)
    except OSError:
        pass


def remove(session, command, at=None):
    """The record of <session> and <command> removed -- at <at>, the record file to remove in place of
    <command>.json, where given -- and the session's directory with it where that leaves it empty. False where none
    stood there."""
    target = at or path(session, command)
    rec = _read(target)
    try:
        os.unlink(target)
    except FileNotFoundError:
        return False
    if rec is not None:
        _remove_left_behind(session, command, rec, target)
    _rmdir_if_empty(os.path.dirname(target))
    return True


def earlier(rec):
    """The stamps <rec> lists in started_before: the started of each earlier start of its run whose record a later
    start of it took over (specs-repo-git §7)."""
    got = rec.get("started_before") if isinstance(rec, dict) else None
    return [s for s in got if isinstance(s, str) and s] if isinstance(got, list) else []


def _remove_left_behind(session, command, rec, keep):
    """Each file of <command> but <keep> whose record's started <rec> lists in started_before removed: a file a re-run
    cut off between its save and its removal of the file it re-ran from left behind (specs-repo-git §3.5). Best
    effort: one another call removes first is passed over."""
    stamps = set(earlier(rec))
    if not stamps:
        return
    for full, other in _scan(session):
        if full != keep and _name_of(full) == command.lstrip("/") and other.get("started") in stamps:
            try:
                os.unlink(full)
            except OSError:
                pass


def records(session):
    """(path, record) for every record in the session's directory -- <name>.json and <name>.<stamp>.json alike, parked
    ones and those at a derived path included -- oldest started first; a temporary file (.tmp-*), a file of another
    name, one that cannot be read and one another version wrote are left out, and so is a record another record of its
    command lists in started_before: a file a re-run cut off before removing it left behind (_remove_left_behind), which
    no reader restores, reads as an open run or names (others, mine, unpark, find)."""
    found = _scan(session)
    listed = {}
    for full, rec in found:
        for stamp in earlier(rec):
            listed.setdefault((_name_of(full), stamp), set()).add(full)
    return [(full, rec) for full, rec in found
            if not listed.get((_name_of(full), rec.get("started")), set()) - {full}]


def _scan(session):
    """records() before it leaves out the files re-runs left behind."""
    if not SESSION_RE.fullmatch(session):
        raise ValueError("not a session id: %r" % session)
    directory = os.path.join(root(), session)
    try:
        names = sorted(os.listdir(directory))
    except OSError:
        return []
    found = []
    for name in names:
        if not _FILE_RE.fullmatch(name):
            continue
        full = os.path.join(directory, name)
        rec = _read(full)
        if rec is not None:
            found.append((full, rec))
    found.sort(key=lambda pr: (str(pr[1].get("started") or ""), os.path.basename(pr[0])))
    return found


def _name_of(full):
    return _FILE_RE.fullmatch(os.path.basename(full)).group(1)


def others(session, command):
    """Every record in the session's directory that is not <command>'s, by its file's name -- <name>.json or
    <name>.<stamp>.json, parked ones of other commands included -- oldest started first (records)."""
    if not COMMAND_RE.fullmatch(command):
        raise ValueError("a command is /<name>, got %r" % command)
    return [rec for full, rec in records(session) if _name_of(full) != command.lstrip("/")]


def mine(session, command):
    """(path, record) for each of <command>'s own records: <name>.json, parked ones and those at a derived path, oldest
    started first (records)."""
    if not COMMAND_RE.fullmatch(command):
        raise ValueError("a command is /<name>, got %r" % command)
    return [(full, rec) for full, rec in records(session) if _name_of(full) == command.lstrip("/")]


def _parked_path(session, command, started, taken=True):
    """<name>.<stamp>.json for <started>; with <taken>, the first of it, then -2, -3 before .json, that no file holds."""
    base = os.path.join(os.path.dirname(path(session, command)), "%s.%s" % (command.lstrip("/"), _stamp(started)))
    target, n = base + ".json", 2
    while taken and os.path.lexists(target):
        target, n = "%s-%d.json" % (base, n), n + 1
    return target


def stamped(session, command, started):
    """A record file of its own for the run of <command> that started at <started>: <name>.<stamp>.json, -2, -3 before
    .json where taken -- where a re-run of a run whose record is not <command>.json saves its new record (§3.5)."""
    return _parked_path(session, command, started)


def park(session, command, protects=False, ended_by=None):
    """<command>.json moved aside to <name>.<stamp>.json, the stamp its started with "-" and ":" removed (-2, -3
    before .json where taken), marked parked: true, its updated stamp kept: the record of an open run of the same
    command typed twice (specs-repo-git §3.5), for that run's own end. <protects>: true where the two starts' run key
    sets differ -- that run stays protected, and the later run is typed under it -- else false, a restart: it protects
    nothing from then on, and the later run's own record protects the branch while it stands. <ended_by>, where given
    ({command, at}), is written as its ask_ended_by: a question was answered "Finished or abandoned" for that run, at a
    start, before a re-run's or a continuation's move, before row C's repair, before branch-check's switch or before a handoff's own move
    (§3.5, *A pipeline command asks first* and *A re-run asks before it moves*; phase-handoff §3.3's *Row C's repair*,
    §6.2's *Switch* and §2.2's *The move asks first*). Its new path, or None where no record stood."""
    src = path(session, command)
    rec = _read(src)
    if rec is None:
        return None
    target = _parked_path(session, command, rec.get("started") or _now())
    rec.update(parked=True, protects=bool(protects))
    if ended_by is not None:
        rec["ask_ended_by"] = dict(ended_by)
    _write(target, rec)
    os.unlink(src)
    return target


def stop_protecting(target, ended_by=None):
    """The record file <target> -- a parked record of an open run whose command a later start typed again with the
    same run key set (specs-repo-git §3.5), or, with <ended_by> ({command, at}), any record of an open run a question,
    at a start, before a re-run's or a continuation's move, before row C's repair, before branch-check's switch or before a handoff's own
    move, was answered "Finished or abandoned" for (§3.5, *A pipeline command asks first* and *A re-run asks before it
    moves*; phase-handoff §3.3's *Row C's repair*, §6.2's *Switch* and §2.2's *The move asks first*), written
    as its ask_ended_by -- marked protects: false, its updated stamp kept. False where none stands there."""
    rec = _read(target)
    if rec is None:
        return False
    rec["protects"] = False
    if ended_by is not None:
        rec["ask_ended_by"] = dict(ended_by)
    _write(target, rec)
    return True


def unpark(session, command, keep):
    """The newest parked file of <command> -- one marked parked: true, never a record at a derived path -- back to
    <command>.json, parked no longer, its protects as it stands (false where the start that parked it was a restart,
    true where its key set differed), where keep(record) holds: "restored"; removed otherwise: "dropped". None where
    none is parked. A restored record is marked call_returned: true: a later start of its command parked it, so the
    start that left it false was overtaken, and no continuation given no --started remakes it -- the skill makes one
    only straight after the harness stops its run's own start -- so such a continuation of another run, made with the
    same arguments, meets it as a plain start does (specs-repo-git §3.5) rather than going on with it."""
    parked = [(full, rec) for full, rec in mine(session, command)
              if full != path(session, command) and rec.get("parked") is True]
    if not parked:
        return None
    full, rec = parked[-1]
    if keep(rec):
        rec.update(parked=False, call_returned=True)
        _write(path(session, command), rec)
        os.unlink(full)
        return "restored"
    os.unlink(full)
    return "dropped"


def find(session, command, started):
    """The record of <command>'s run that <started> names (specs-repo-git §7's end --started), by any stamp that run's
    starts returned: (path, record) -- of <command>'s own records (mine: <command>.json, parked ones and those at a
    derived path, never one a re-run left behind), one whose started is <started> or whose started_before lists it, the
    newest started where several are; on a tie <command>.json, then <name>.<stamp>.json, the stamp derived from
    <started> as park derives it, then its -2, -3; else that derived path by name, with its record, or with None where
    no file stands there. Never <command>.json for another run: only a later start of the run <started> names lists it
    -- its re-run (_carry), or its continuation that started afresh on its record, named by --started or, named by
    none, finding it marked call_returned false."""
    main = path(session, command)
    derived = _parked_path(session, command, started, taken=False)
    base = derived[:-len(".json")]

    def rank(full):
        if full == main:
            return 0
        if full == derived:
            return 1
        m = re.fullmatch(re.escape(base) + r"-([0-9]+)\.json", full)
        return int(m.group(1)) if m else 1 << 30

    hits = [(full, rec) for full, rec in mine(session, command)
            if rec.get("started") == started or started in earlier(rec)]
    if hits:
        return max(hits, key=lambda pr: (str(pr[1].get("started") or ""), -rank(pr[0])))
    return derived, _read(derived)


def prune(keep_session, days=7):
    removed = []
    base = root()
    cutoff = time.time() - days * 86400
    try:
        sessions = sorted(os.listdir(base))
    except OSError:
        return removed
    for name in sessions:
        directory = os.path.join(base, name)
        if name == keep_session or not os.path.isdir(directory):
            continue
        try:  # best effort: another session's run may remove a file at the same moment
            entries = sorted(os.listdir(directory))
        except OSError:
            continue
        for entry in entries:
            full = os.path.join(directory, entry)
            try:
                if entry.endswith(".json") and os.path.isfile(full) and os.path.getmtime(full) < cutoff:
                    os.unlink(full)
                    removed.append(full)
            except OSError:
                continue
        _rmdir_if_empty(directory)
    return removed
