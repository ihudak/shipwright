#!/usr/bin/env python3
"""watchbill_sessions.py — from what the Watchbill reporter read to the state of each session.

  watchbill_sessions.py --selftest

The reporter's other scripts load it by path. It is the judgment alone, with watchbill_repos.py for the repository: it reads
no file and no clock, starts nothing, and changes nothing it was handed. observe(before, seen, now) takes what it returned
last ({} at first) and what watchbill_read.look() gives, and returns what follows. last_ends(before, marks) says how the
sessions of a reporter that is gone have ended.

  {"sessions": {id: Session}, "ended": [{"id", "how": "closed"|"crashed", "at", "project", "specs", "sure"}], "blind_since": float|None,
   "copies": {specs folder: Copy}, "left": [Copy and its "specs"], "read": [specs folder],
   "v", "read_at", "called_at", "blind_from", "keep", "helpers", "parted"}

The whole of it holds only what JSON holds, so it is stored and comes back as `before` after a restart. A `before` that
is damaged or of another form gives a fresh start. A Session:

  id, kind "interactive"|"background", pid, folder
  state      "working", "needs-you", "done" or "stopped"
  reason     why it needs its person, one of five phrases; else ""
  failure    of a stopped session, the error word of its failure mark; else None (a background one can stop with none)
  since      when the state began
  started    when the session started, in seconds
  readings   1 or 2: in how many readings it was listed
  shown      False until its second reading; only a shown session is sent
  gone_since since when it is missing from the list while its process lives, else None
  busy       whether its last known status was busy
  busy_from  the last reading before its last busy period (at first sight, that reading), else None
  busy_at    the last reading in which its status was busy, else None
  listed_from  the first reading of its present stay in the list, in one process
  helper     whether it is a `claude -p` run
  marks_from while never read busy, a failure mark before this time does not count
  name, typed, title    title is the name where nobody typed it, and then name is empty
  command    {"name", "works", "started", "ended"} or None; unit, project: dicts or None
  specs      the folder of the run its project comes from, or "": a path on this machine, which no report holds
  sure       whether it is known that the folder held this repository when that run began: it was read within SURE_SECONDS
             of the start, or the key of the run's Epic or PRD was found there. Else no team is told of the session
  timely     [[command, when it started]] of its runs, as far as they are open, for which that is so
  waits      whether a new run began in that folder, which was not read since
  repo, here, held, work, followed, newest    in which repository it works: watchbill_repos.py, which also keeps parted

A failure mark counts for a done or stopped session as _mark_counts says. A missing session is closed at once where its
end mark is newer than its present stay, or its process now runs another session (`/clear`); a `claude -p` run that never
had a run record is never crashed, nor is one without a start mark of its present stay: the hooks came after it, and it has
no end mark to leave. Where the machine has started since the last list that was read, all from before are
closed, also while the list cannot be read. The command is that of the newest run record there is, so an outer command is
current again when the one typed inside it ends; where no record is left, the last one has ended.

A Copy is what a specs folder says of its project, whoever works there:

  project    the last one that was read of the folder
  tip        its age: the commit time of the ref it was read from, or None
  moved      when that ref came to stand there on this machine, or None
  newest     how new it is where it speaks against a server: the latest of its tip, of moved, and of what this folder
             gave before, since a branch that is put back to an older commit says something newer all the same. Where
             none of them is known, when it was read first
  since      when the folder was first seen with this repository, where it held another one before, else None

copies holds the last of each folder, at most MOST_COPIES, those read last. What a folder gives now takes the place of
what it gave before. They outlive the sessions and a restart, and a reading that fails changes none. Where a folder holds
another repository now, what it said of the one before is still true, and goes to left, until that folder holds that
repository again. read names the folders that the running process has read.

The project of a session is that of its folder's copy, in each round anew, also when the run is over: project.yml may
name no server any more, or another one. Where the folder holds a repository with another address by now, the session
has no project, no unit and no command until a new run: a run record from before that time does not count, since nothing
says in which of the two repositories it began. A run whose folder was not read since it began has no project yet: where
it is the folder of the run before, the session stays as it was until then, for SURE_SECONDS at most; else it has none,
and never that of the run before. One that is over by then leaves the session without a project. An end keeps the last
project and folder of its session, and no project where the session waited for a reading.

Every period is measured from what was last seen. Where more than GAP seconds lie between two calls (the machine slept),
a missing session counts as missing since now, whether the list can be read or not. A `claude -p` run with no usable start
time is young until read for HELPER_SECONDS ("helpers": {id: [first reading, process id]}, of those left out). Nothing is reported
while blind_since is set. An end is held for END_SECONDS from its "at"; one that is held when more than SLEPT_SECONDS
lie between two calls is held for SEND_SECONDS more at least ("keep": {id: until}), so that it can still be sent.

--selftest exits 0 when every case passes and 1 otherwise. Python standard library only, 3.9 on, Linux and macOS.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import os
import re
import sys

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


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


repos = _load("watchbill_repos")

FORM = 1             # of what observe returns; another one starts fresh
MISSING_SECONDS = 60  # how long a missing session with a live process, or a list that cannot be read, stays as before
HELPER_SECONDS = 60   # a `claude -p` run without a command is left out while younger than this
MARK_SECONDS = 15     # how much older than the last busy reading a failure mark may be
HOOK_SECONDS = 10  # the hook of a start can be faster than the time that the list gives of it
END_SECONDS = 600     # how long an end is repeated
SLEPT_SECONDS = 60    # a longer time between two calls: the reporter did not run, so no end was sent
SEND_SECONDS = 120    # how long an end is then still repeated, at least
MOST_ENDS = 500
MOST_COPIES = 200
SURE_SECONDS = 60     # how soon after a run's start its folder has to be read: three rounds of 20 seconds, the longest there can be
GAP = 30              # the round comes every 5 seconds; a longer silence says nothing about what ran in it

STATES = ("working", "needs-you", "done", "stopped")
STATUS = {"busy": "working", "waiting": "needs-you", "idle": "done"}
BACKGROUND = {"working": "working", "blocked": "needs-you", "done": "done", "failed": "stopped", "stopped": "stopped"}
REASONS = {"permission prompt": "Wants permission", "input needed": "Has a question", "dialog open": "A dialog is open"}
OTHER_REASON = "Waits for you"  # never the word Claude Code gave
URGENCY = {"waiting": 2, "busy": 1}  # of two entries with one session id, the one that may need its person counts

WORKS = dict({name: "epic" for name in ("specify", "update-spec", "design", "implement", "fix", "conformance", "scan")},
             **{name: "prd" for name in ("create-prd", "update-prd", "create-ard", "epics")})

# the place, then not a letter or a digit, except the P<number> that sorts
PLACE_RE = re.compile(r"[Ss]([0-9]{1,4})[Dd]([0-9]{1,4})(?=$|[Pp][0-9]|[\W_])(.*)", re.DOTALL)


# ==== what may stand where ====

def _number(value):
    """Whether it is a number that can be a time here: finite, and small enough for arithmetic with a float."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and -1e15 < value < 1e15


def _optional(value, fits):
    return value is None or fits(value)


def _text(value):
    return isinstance(value, str)


def _dict(value):
    return isinstance(value, dict)


def _command(value):
    return (_dict(value) and _text(value.get("name")) and isinstance(value.get("works"), bool) and _number(value.get("started"))
            and "ended" in value and _optional(value["ended"], _number))


def _unit(value):
    return _dict(value) and _text(value.get("key"))


def _run(value):
    return isinstance(value, list) and len(value) == 2 and _text(value[0]) and _number(value[1])


SESSION = {
    "id": _text, "kind": lambda v: v in ("interactive", "background"), "pid": lambda v: type(v) is int, "folder": _text,
    "state": lambda v: v in STATES, "reason": _text, "failure": lambda v: _optional(v, _text), "since": _number, "started": _number,
    "readings": lambda v: v in (1, 2), "shown": lambda v: isinstance(v, bool), "gone_since": lambda v: _optional(v, _number),
    "busy": lambda v: isinstance(v, bool), "busy_from": lambda v: _optional(v, _number), "busy_at": lambda v: _optional(v, _number),
    "listed_from": _number, "marks_from": _number, "helper": lambda v: isinstance(v, bool), "name": _text, "typed": lambda v: isinstance(v, bool), "title": _text,
    "command": lambda v: _optional(v, _command), "unit": lambda v: _optional(v, _unit), "project": lambda v: _optional(v, _dict),
    "specs": _text, "sure": lambda v: isinstance(v, bool), "waits": lambda v: isinstance(v, bool),
    "timely": lambda v: isinstance(v, list) and all(map(_run, v)), **repos.FIELDS,
}
# what stands for a field that an older version did not keep
LATER = {"specs": "", "sure": False, "waits": False, "timely": [], **repos.LATER}
TIMES = ("read_at", "called_at", "blind_from", "blind_since")


def _copy(value):
    return _dict(value) and _dict(value.get("project")) and all(_optional(value.get(key), _number) for key in ("tip", "moved", "newest", "since"))


def _held(before):
    """A copy of what observe returned last, or a fresh start where it is not that."""
    fresh = dict({key: None for key in TIMES}, v=FORM, sessions={}, ended=[], keep={}, helpers={}, copies={}, left=[], read=[], parted={})
    if not (_dict(before) and before.get("v") == FORM and _dict(before.get("sessions")) and isinstance(before.get("ended"), list)):
        return fresh
    if not all(key in before and _optional(before[key], _number) for key in TIMES):
        return fresh
    for sid, session in before["sessions"].items():
        if not (_dict(session) and session.get("id") == sid and all(k in session or k in LATER for k in SESSION)
                and all(fits(session.get(k, LATER.get(k))) for k, fits in SESSION.items())):
            return fresh
    keep, helpers = before.get("keep"), before.get("helpers")
    if not (_dict(keep) and all(_number(at) for at in keep.values())):
        return fresh
    if not (_dict(helpers) and all(isinstance(v, list) and len(v) == 2 and _number(v[0]) and type(v[1]) is int for v in helpers.values())):
        return fresh
    for end in before["ended"]:
        if not (_dict(end) and _text(end.get("id")) and end.get("how") in ("closed", "crashed") and _number(end.get("at"))
                and _optional(end.get("project"), _dict) and _text(end.get("specs", ""))):
            return fresh
    copies, left = before.get("copies", {}), before.get("left", [])
    if not (_dict(copies) and all(map(_copy, copies.values())) and isinstance(left, list) and all(_copy(one) and _text(one.get("specs")) for one in left)):
        return fresh
    if not repos.are_parted(before.get("parted", {})):
        return fresh
    try:
        held = copy.deepcopy(before)
    except RecursionError:  # nested too deep to be anything observe returned
        return fresh
    held["sessions"] = {sid: dict(LATER, **session) for sid, session in held["sessions"].items()}
    return dict(fresh, **held)


def _of(seen, key, kind):
    value = seen.get(key)
    return value if isinstance(value, kind) else kind()


# ==== one session ====

def split_name(name):
    """The place a session's name opens with, or None, and the summary: what the person typed after the place."""
    place = PLACE_RE.match(name)
    if not place:
        return None, name
    screen, desktop, rest = place.groups()
    order = rest.strip()
    return {"screen": int(screen), "desktop": int(desktop), "order": order}, re.sub(r"^[Pp][0-9]+", "", order).lstrip()


def _listed(agents):
    """The entries with a session id and a process, one for each id."""
    found = {}
    for entry in agents:
        if not (_dict(entry) and _text(entry.get("sessionId")) and entry["sessionId"] and type(entry.get("pid")) is int):
            continue
        other = found.get(entry["sessionId"])
        if other is None or _urgency(entry) > _urgency(other):
            found[entry["sessionId"]] = entry
    return found


def _urgency(entry):
    return URGENCY.get(entry.get("status"), 0) if _text(entry.get("status")) else 0


def _word(entry, background):
    """The state the entry says, or None where its word is not known."""
    status, state = entry.get("status"), entry.get("state")
    if background and status != "waiting" and state is not None:
        return BACKGROUND.get(state) if _text(state) else None
    return STATUS.get(status) if _text(status) else None


def _records(runs):
    """The run records that can be read, the command without its slash."""
    found = []
    for run in runs if isinstance(runs, list) else []:
        if _dict(run) and _text(run.get("command")) and _number(run.get("started")):
            name = run["command"].lstrip("/")
            if name:
                found.append(dict(run, command=name, specs=run["specs"] if _text(run.get("specs")) else ""))
    return found


def _address(project):
    return project.get("address") if _dict(project) else None


def _latest(*times):
    """The latest of those that are known, or None."""
    return max((time for time in times if time is not None), default=None)


def _look_at_copies(held, seen, now):
    """Brings the copies in held to what the folders give now. The module's docstring says what a copy is."""
    copies, left, read = held["copies"], held["left"], []
    for specs, given in _of(seen, "projects", dict).items():
        if not (_text(specs) and _copy(given)):
            continue
        read.append(specs)
        before, address, tip, at = copies.pop(specs, None), _address(given["project"]), given.get("tip"), given.get("moved")
        moved = before is not None and _address(before["project"]) != address
        left = [one for one in left if one["specs"] != specs or _address(one["project"]) != address]
        if moved:
            left.append(dict(before, specs=specs))
        copies[specs] = {"project": copy.deepcopy(given["project"]), "tip": tip, "moved": at,
                         "newest": _latest(tip, at, None if moved or not before else before.get("newest")) or now,
                         "since": now if moved else before.get("since") if before else None}
    held.update(copies=dict(list(copies.items())[-MOST_COPIES:]), left=left[-MOST_COPIES:], read=read)


def _command_of(session, runs, copies, now):
    """The command of the newest record that counts, with its unit, project and folder. Where none is left, the last one
    has ended. The module's docstring says when the session stays as it was, and when it is sure."""
    held, records, session["waits"] = session["command"], _records(runs), False
    session["timely"] = [[run["command"], run["started"]] for run in records if [run["command"], run["started"]] in session["timely"]
                         or _dict(run.get("project")) and (now - run["started"] <= SURE_SECONDS or _unit(run.get("unit")) and run["unit"].get("found") is True)]
    last = max(records, key=lambda run: (run["started"], run["command"])) if records else None
    if held and held["ended"] is None and not any(_is_run(held, run) for run in records):
        held["ended"] = now
    if last is None:
        return
    since = (copies.get(last["specs"]) or {}).get("since")
    if since is not None and last["started"] < since:
        session.update(NOTHING)
        return
    project = last.get("project")
    if not _dict(project) and session["project"] is not None:
        if _is_run(held, last):
            return
        if last["specs"] == session["specs"] and now - last["started"] <= SURE_SECONDS:
            session["waits"] = True
            return
    session["command"] = {"name": last["command"], "works": last["command"] in WORKS, "started": last["started"], "ended": None}
    unit = last.get("unit")
    session["unit"] = {"key": unit["key"], "title": unit.get("title")} if _unit(unit) else None
    session.update(specs=last["specs"], project=copy.deepcopy(project) if _dict(project) else None,
                   sure=_dict(project) and [last["command"], last["started"]] in session["timely"])


NOTHING = {"project": None, "unit": None, "command": None, "specs": "", "sure": False, "waits": False, "repo": ""}


def _is_run(command, run):
    return command is not None and (command["name"], command["started"]) == (run["command"], run["started"])


def _renew(several, copies):
    """The project of each of the sessions as its folder has it now."""
    for session in several:
        known = copies.get(session["specs"])
        if session["project"] is None or known is None:
            continue
        if _address(known["project"]) == _address(session["project"]):
            session["project"] = copy.deepcopy(known["project"])
        else:
            session.update(NOTHING)


def _mark_counts(at, session):
    """The one rule on the time of a failure mark. It tells of a turn that failed, and counts where both hold:
    it is not before the last reading ahead of the session's last busy period (busy_from), since the turn may have begun
    and failed anywhere after that reading, while the list still said idle or already said busy; and it is at most
    MARK_SECONDS before the last reading in which the session was busy (busy_at), since a session that stays busy after
    a failure has gone on. A session never read busy takes a mark that is not before its process started (marks_from; with
    no usable startedAt, MARK_SECONDS before its first reading), so that one resumed later is not red by an old mark."""
    if session["busy_at"] is None:
        return at >= session["marks_from"]
    since = session["busy_from"]  # None beside a busy_at only in a before that was changed by hand
    return (since is None or at >= since) and at >= session["busy_at"] - MARK_SECONDS


def _read_session(sid, entry, old, seen, copies, parted, now, read_at):
    """The session as the list has it now."""
    background = entry.get("kind") == "background"
    started = entry.get("startedAt")
    usable = _number(started)
    started = started / 1000 if usable else old["started"] if old else now
    same = old is not None and old["pid"] == entry["pid"]  # a command line that cannot be read once changes nothing
    session = old or {"id": sid, "state": None, "reason": "", "failure": None, "since": None, "readings": 0, "shown": False,
                      "busy": False, "busy_from": None, "busy_at": None, "command": None, "unit": None, "project": None, **LATER,
                      "followed": None if read_at is None else [read_at, read_at],  # it was not in the list then
                      **repos.back(parted, sid, entry["pid"], started, read_at)}
    if old is not None and (old["pid"], old["started"]) != (entry["pid"], started):  # closed and resumed, and no reading saw it gone
        session["work"] = repos.closed(session["work"])
    if old is None or old["gone_since"] is not None or old["pid"] != entry["pid"]:
        session["listed_from"] = now
    if old is None or old["pid"] != entry["pid"]:
        session["marks_from"] = started if usable else now - MARK_SECONDS
    word = _word(entry, background)
    state = word or session["state"] or "done"
    reason, failure = (session["reason"], session["failure"]) if word is None else ("", None)
    if word == "needs-you":
        waiting_for = entry.get("waitingFor")
        reason = REASONS.get(waiting_for, OTHER_REASON) if _text(waiting_for) else OTHER_REASON
    status = entry.get("status")
    if _text(status) and status in STATUS:  # an unknown one says nothing about the period
        if status == "busy":
            if not session["busy"]:
                session["busy_from"] = now if old is None or read_at is None else read_at
            session["busy_at"] = now
        session["busy"] = status == "busy"
    mark = _of(seen, "failures", dict).get(sid)
    if state in ("done", "stopped") and _dict(mark) and _text(mark.get("kind")) and _number(mark.get("at")):
        if _mark_counts(mark["at"], session):
            state, failure = "stopped", mark["kind"]
    if state != session["state"]:
        session["since"] = started if session["state"] is None and state == "done" else now

    name = entry.get("name") if _text(entry.get("name")) else ""
    typed = sid in _of(seen, "typed", set)
    readings = min(session["readings"] + 1, 2)
    session.update(kind="background" if background else "interactive", pid=entry["pid"],
                   folder=entry.get("cwd") if _text(entry.get("cwd")) else "", state=state, reason=reason, failure=failure,
                   started=started, readings=readings, shown=session["shown"] or readings == 2, gone_since=None,
                   helper=entry["pid"] in _of(seen, "helper", set) or same and old["helper"],
                   name=name if typed else "", typed=typed, title="" if typed else name)
    _command_of(session, _of(seen, "runs", dict).get(sid), copies, now)
    repos.follow(session, _records(_of(seen, "runs", dict).get(sid)), seen, now)
    return session


def _helper_run(entry, seen, now, since):
    """A young `claude -p` run that runs no command: plugins make many that last seconds. Without a usable start time it
    is as old as the readings of it, the first of them at since."""
    started = entry.get("startedAt")
    return (entry["pid"] in _of(seen, "helper", set) and not _records(_of(seen, "runs", dict).get(entry["sessionId"]))
            and now - (started / 1000 if _number(started) else since) < HELPER_SECONDS)


def _gone(session, seen, now, restarted, gap, pids):
    """What becomes of a session that the list does not have: (the session or None, how it ended or None)."""
    mark, start = (_of(seen, name, dict).get(session["id"]) for name in ("ends", "starts"))
    marked = _number(mark) and mark > session["listed_from"]  # an older one is of an earlier stay under this id
    # whether the hooks were there when it began: without them it leaves no end mark however it ends
    hooked = _number(start) and start >= session["marks_from"] - HOOK_SECONDS
    # pids: those of the listed sessions, none of which is this one
    if restarted or marked or session["pid"] in pids or session["pid"] not in _of(seen, "alive", set):
        if not session["shown"]:
            return None, None  # no server has heard of it
        helped = session["helper"] and session["command"] is None  # a command stays on the session once it had one
        crashed = hooked and not (marked or restarted or helped or session["pid"] in pids or session["kind"] == "background")
        return None, "crashed" if crashed else "closed"
    if session["gone_since"] is None or gap:
        session["gone_since"] = now
    return (session if now - session["gone_since"] < MISSING_SECONDS else None), None


# ==== all of them ====

def _too_long(since, now):
    """Whether more than a round's silence lies between, a clock set back included."""
    return since is not None and not 0 <= now - since <= GAP


def _with(ended, session, how, now):
    """The ends with that of this session, which takes the place of an earlier one."""
    end = {"id": session["id"], "how": how, "at": now, "project": None if session["waits"] else session["project"], "specs": session["specs"], "sure": session["sure"]}
    return [other for other in ended if other["id"] != session["id"]] + [end]


def _newest(ended):
    return sorted(ended, key=lambda end: end["at"])[-MOST_ENDS:]


def last_ends(before, marks):
    """(the ends that one who is gone leaves, what it had seen as observe would take it). before: what observe gave it last;
    marks: {session id: when its end mark was written}. The ends are those it had noted itself, and that of each session that
    it has told of and that left a mark in its present stay."""
    held = _held(before)
    ended = held["ended"]
    for sid, session in held["sessions"].items():
        mark = marks.get(sid)
        if session["shown"] and _number(mark) and mark > session["listed_from"]:  # as _gone has it
            ended = _with(ended, session, "closed", mark)
    return _newest(ended), held


def observe(before, seen, now):
    """What is so now, from what was so before and what was just read. The module's docstring gives the form."""
    held = _held(before)
    keep, called_at = held["keep"], held["called_at"]
    if called_at is not None and now - called_at > SLEPT_SECONDS:
        keep.update({end["id"]: now + SEND_SECONDS for end in held["ended"]})
    ended = [end for end in held["ended"] if now - end["at"] <= END_SECONDS or now <= keep.get(end["id"], now - 1)]
    keep = {end["id"]: keep[end["id"]] for end in ended if end["id"] in keep}
    _look_at_copies(held, seen, now)
    old, agents, copies = held["sessions"], seen.get("agents"), held["copies"]
    before = dict(old)
    booted, read_at = seen.get("booted"), held["read_at"]
    restarted = read_at is not None and _number(booted) and booted > read_at
    gap = _too_long(called_at, now)
    helpers = {sid: [now if gap else at, pid] for sid, (at, pid) in held["helpers"].items()}

    if not isinstance(agents, list):
        for sid, session in list(old.items()):
            if restarted:  # its process is gone, whatever the list would say
                how = _gone(session, seen, now, restarted, gap, set())[1]
                if how:
                    ended = _with(ended, session, how, now)
                del old[sid]
            elif gap and session["gone_since"] is not None:
                session["gone_since"] = now
        if held["blind_from"] is None or (held["blind_since"] is None and gap):
            held["blind_from"] = now
        if now - held["blind_from"] >= MISSING_SECONDS:
            held["blind_since"] = held["blind_from"]
        for sid, session in old.items():  # the run records are there all the same: a new run can be of another project
            if _records(_of(seen, "runs", dict).get(sid)):
                _command_of(session, seen["runs"][sid], copies, now)
                if session["pid"] not in _of(seen, "alive", set):  # closed, and perhaps resumed in a process that no list shows yet
                    session["work"] = repos.closed(session["work"])
                repos.follow(session, _records(seen["runs"][sid]), seen, now)
        _renew(old.values(), copies)
        held.update(ended=_newest(ended), keep=keep, helpers=helpers, called_at=now, parted=repos.part(held["parted"], before, old, seen, now))
        return held

    listed, sessions = _listed(agents), {}
    # a run that is still left out stays a -p run while it has its process, whether its command line can be read or not
    known = {pid for sid, (_, pid) in helpers.items() if sid in listed and listed[sid]["pid"] == pid}
    seen = dict(seen, helper=_of(seen, "helper", set) | known)
    for sid, entry in listed.items():
        if sid in old or not _helper_run(entry, seen, now, helpers.get(sid, [now])[0]):
            sessions[sid] = _read_session(sid, entry, old.get(sid), seen, copies, held["parted"], now, read_at)
    pids = {entry["pid"] for entry in listed.values()}
    for sid, session in old.items():
        if sid in listed:
            continue
        kept, how = _gone(session, seen, now, restarted, gap, pids)
        if kept:
            sessions[sid] = kept
        if how:
            ended = _with(ended, session, how, now)
    ended = [end for end in ended if not sessions.get(end["id"], {}).get("shown")]  # it runs again
    _renew(sessions.values(), copies)
    helpers = {sid: [helpers.get(sid, [now])[0], entry["pid"]] for sid, entry in listed.items() if sid not in sessions}
    return {"v": FORM, "sessions": sessions, "ended": _newest(ended), "keep": keep, "helpers": helpers,
            "copies": copies, "left": held["left"], "read": held["read"], "blind_since": None, "blind_from": None, "read_at": now, "called_at": now,
            "parted": repos.part(held["parted"], before, sessions, seen, now)}


# ==== selftest ====

def selftest():
    failed, ran = [], [0]

    def check(name, ok, said=""):
        ran[0] += 1
        if not ok:
            failed.append("%s: %r" % (name, said))

    T = 1000000.0  # the first reading

    def agent(sid="a", status="busy", pid=10, started=T - 1000, kind="interactive", name="", **more):
        entry = {"sessionId": sid, "pid": pid, "kind": kind, "cwd": "/w/" + sid, "name": name, "startedAt": int(started * 1000)}
        if status is not None:
            entry["status"] = status
        entry.update(more)
        return entry

    def bg(state, status="idle", **more):
        return agent(kind="background", status=status, state=state, **more)

    def seen(*agents, **more):
        value = {"agents": list(agents), "why": None, "alive": {a.get("pid") for a in agents if isinstance(a, dict)},
                 "helper": set(), "typed": set(), "ends": {}, "failures": {}, "runs": {}, "booted": T - 100000,
                 "starts": {"a": T + 1e6}}  # the hook has noted the start of a, whenever that was
        value.update(more)
        return value

    unread = dict(seen(), agents=None, why="claude did not answer")

    def step(before, given, now):
        """observe, with the checks every call has to pass: before is not changed, and JSON holds the result."""
        kept = copy.deepcopy(before)
        got = observe(before, given, now)
        check("before is not changed at %g" % (now - T), before == kept, before)
        again = json.loads(json.dumps(got, allow_nan=False))
        check("the result comes back from JSON as it was at %g" % (now - T), again == got, got)
        return again

    def rounds(before, given, start, end):
        """A reading every 5 seconds from start to end, both read."""
        now = start
        while now < end:
            before = step(before, given, now)
            now += 5
        return step(before, given, end)

    def two(*agents, **more):
        """Two readings, at T and T+5: the sessions are shown."""
        return step(step({}, seen(*agents, **more), T), seen(*agents, **more), T + 5)

    def one(got, sid="a"):
        return got["sessions"].get(sid) or {}

    def ends(got):
        return [(e["id"], e["how"], e["at"]) for e in got["ended"]]

    # the names
    for name, wanted in (("S1D2P3 fix the login", ({"screen": 1, "desktop": 2, "order": "P3 fix the login"}, "fix the login")),
                         ("s1d2 tests", ({"screen": 1, "desktop": 2, "order": "tests"}, "tests")),
                         ("S1D10", ({"screen": 1, "desktop": 10, "order": ""}, "")),
                         ("S1D2P10", ({"screen": 1, "desktop": 2, "order": "P10"}, "")),
                         ("S1D2: a\nb", ({"screen": 1, "desktop": 2, "order": ": a\nb"}, ": a\nb")),
                         ("S3D printing", (None, "S3D printing")), ("s1d1abc", (None, "s1d1abc")), ("fix the login", (None, "fix the login")),
                         ("S1D2Pa", (None, "S1D2Pa")), ("S1D" + "9" * 9000, (None, "S1D" + "9" * 9000)), ("", (None, ""))):
        try:
            got = split_name(name)
        except Exception as e:
            got = e
        check("split_name(%r)" % name[:20], got == wanted, got)

    check("the commands that work", WORKS == {"specify": "epic", "update-spec": "epic", "design": "epic", "implement": "epic", "fix": "epic",
          "conformance": "epic", "scan": "epic", "create-prd": "prd", "update-prd": "prd", "create-ard": "prd", "epics": "prd"}, WORKS)

    # what the list says
    for status, wanted in (("busy", "working"), ("waiting", "needs-you"), ("idle", "done")):
        got = one(two(agent(status=status)))
        check(status + " is " + wanted, got.get("state") == wanted, got)
    for word, wanted in (("permission prompt", "Wants permission"), ("input needed", "Has a question"), ("dialog open", "A dialog is open"),
                         ("sandbox request", "Waits for you"), ("rm -rf secrets", "Waits for you"), (None, "Waits for you"), (["x"], "Waits for you")):
        got = one(two(agent(status="waiting", waitingFor=word)))
        check("waitingFor %r" % (word,), got.get("reason") == wanted, got.get("reason"))
    for state, status, wanted in (("working", "idle", "working"), ("blocked", "idle", "needs-you"), ("done", "idle", "done"),
                                  ("failed", "idle", "stopped"), ("stopped", "idle", "stopped"), ("working", "waiting", "needs-you"),
                                  ("done", "waiting", "needs-you"), (None, "busy", "working")):
        entry = bg(state, status)
        if state is None:
            del entry["state"]
        got = one(two(entry))
        check("background %s, %s is %s" % (state, status, wanted), got.get("state") == wanted and got.get("kind") == "background", got)
    got = one(two(agent(status="idle", state="blocked")))
    check("state is for background sessions alone", got.get("state") == "done", got)
    got = one(two(agent()))
    check("what a session carries", (got.get("id"), got.get("pid"), got.get("folder"), got.get("started"), got.get("reason"), got.get("command"),
          got.get("unit"), got.get("project"), got.get("gone_since")) == ("a", 10, "/w/a", T - 1000, "", None, None, None, None), got)
    nopid = agent()
    del nopid["pid"]
    check("no pid: left out", two(nopid)["sessions"] == {}, two(nopid))
    junk = [None, 3, "x", {}, {"pid": 1}, {"sessionId": "x", "pid": True}, {"sessionId": 5, "pid": 1}, {"sessionId": "", "pid": 1}]
    got = two(*(junk + [agent()]))
    check("entries of another form are passed over", list(got["sessions"]) == ["a"], got["sessions"])
    got = one(two(agent(status="busy"), agent(status="waiting", pid=11)))
    check("two entries of one id: the one that waits", got.get("state") == "needs-you" and got.get("pid") == 11, got)

    # an unknown word
    for word in ("compacting", None, 5):
        got = one(two(agent(status=word, started=T - 70)))
        check("never seen, status %r: done since its start" % (word,), got.get("state") == "done" and got.get("since") == T - 70, got)
    first = two(agent(status="waiting", waitingFor="input needed"))
    got = one(step(first, seen(agent(status="compacting")), T + 10))
    check("an unknown status: the last state stands, with its reason and since", (got.get("state"), got.get("reason"), got.get("since")) == ("needs-you", "Has a question", T), got)
    got = one(step(two(bg("working")), seen(bg("pondering", "busy")), T + 10))
    check("an unknown state word: the last state stands", got.get("state") == "working", got)

    # held back until the second reading
    first = step({}, seen(agent()), T)
    check("one reading: held back", (one(first).get("readings"), one(first).get("shown")) == (1, False), first)
    got = step(first, seen(agent()), T + 5)
    check("the second reading shows it", (one(got).get("readings"), one(got).get("shown")) == (2, True), got)
    got = rounds(first, seen(), T + 5, T + 100)
    check("listed once and gone, process dead: nothing is said", got["sessions"] == {} and got["ended"] == [], got)
    got = rounds(first, seen(alive={10}), T + 5, T + 100)
    check("listed once and gone, process alive: nothing is said", got["sessions"] == {} and got["ended"] == [], got)
    got = step(step(first, seen(alive={10}), T + 5), seen(agent()), T + 10)
    check("listed again within the minute: its second reading", one(got).get("shown") is True, got)

    # since
    first = two(agent(status="idle", started=T - 500))
    check("first seen as done: since its start", one(first).get("since") == T - 500, first)
    for status in ("busy", "waiting"):
        check("first seen as %s: since now" % status, one(two(agent(status=status))).get("since") == T, two(agent(status=status)))
    got = rounds(two(agent()), seen(agent()), T + 10, T + 40)
    check("since stays while the state stays", one(got).get("since") == T, got)
    got = step(got, seen(agent(status="idle")), T + 45)
    check("since moves with the state", one(got).get("since") == T + 45, got)
    got = step(json.loads(json.dumps(got)), seen(agent(status="idle")), T + 5000)
    check("and survives a restart of the reporter", one(got).get("since") == T + 45 and one(got).get("shown") is True, got)
    got = one(step(two(agent(status="waiting", waitingFor="permission prompt")), seen(agent(status="waiting", waitingFor="input needed")), T + 10))
    check("another reason, the same state: since stays", got.get("reason") == "Has a question" and got.get("since") == T, got)

    # the failure mark
    mark = {"a": {"kind": "rate_limit", "at": T + 7}}
    busy = two(agent())  # busy at T and T+5
    got = step(busy, seen(agent(status="idle"), failures=mark), T + 10)
    check("idle with a mark newer than the last busy: stopped", (one(got).get("state"), one(got).get("failure"), one(got).get("since")) == ("stopped", "rate_limit", T + 10), got)
    got2 = step(got, seen(agent(), failures=mark), T + 15)
    check("busy again: working", (one(got2).get("state"), one(got2).get("failure")) == ("working", None), got2)
    got3 = step(got2, seen(agent(status="idle"), failures=mark), T + 20)
    check("and the mark that is still there counts no more", one(got3).get("state") == "done", got3)
    got = one(step(busy, seen(agent(status="idle"), failures={"a": {"kind": "rate_limit", "at": T - 1}}), T + 10))
    check("a mark from before the last busy period does not count", got.get("state") == "done", got)
    got = one(step(busy, seen(agent(status="idle"), failures={"a": {"kind": "rate_limit", "at": T + 4}}), T + 10))
    check("a mark written while the list still said busy counts once idle", got.get("state") == "stopped", got)
    got = one(step(busy, seen(agent(status="idle"), failures={"a": {"kind": "rate_limit", "at": T}}), T + 10))
    check("one of the very start of the period too", got.get("state") == "stopped", got)
    seq = step(step(busy, seen(agent(status="idle")), T + 10), seen(agent()), T + 15)
    got = one(step(seq, seen(agent(status="idle"), failures={"a": {"kind": "x", "at": T + 4}}), T + 20))
    check("a new busy period ends the mark of the one before", got.get("state") == "done", got)
    seq = step(step(busy, seen(agent(status="compacting")), T + 10), seen(agent()), T + 15)
    got = one(step(seq, seen(agent(status="idle"), failures={"a": {"kind": "x", "at": T + 4}}), T + 20))
    check("an unknown status does not end a busy period", got.get("state") == "stopped", got)
    got = one(two(agent(status="idle"), failures={"a": {"kind": "server_error", "at": T - 900}}))
    check("never seen busy: the mark counts", got.get("state") == "stopped" and got.get("failure") == "server_error", got)
    got = one(step(busy, seen(agent(status="waiting"), failures=mark), T + 10))
    check("a waiting session needs you, mark or not", got.get("state") == "needs-you" and got.get("failure") is None, got)
    got = one(step(two(bg("working")), seen(bg("done"), failures=mark), T + 10))
    check("a background session that is done, with a mark: stopped", got.get("state") == "stopped", got)
    got = one(step(two(bg("working", "busy")), seen(bg("done"), failures={"a": {"kind": "x", "at": T - 1}}), T + 10))
    check("a background session was busy after the mark", got.get("state") == "done", got)
    got = one(step(two(bg("working", "idle")), seen(bg("done"), failures={"a": {"kind": "x", "at": T + 4}}), T + 10))
    check("working while idle is not busy", got.get("state") == "stopped", got)
    for bad in ({"a": None}, {"a": {"kind": 3, "at": T + 7}}, {"a": {"kind": "x"}}, {"a": {"kind": "x", "at": "y"}}):
        got = one(step(busy, seen(agent(status="idle"), failures=bad), T + 10))
        check("a damaged mark is no mark: %r" % (bad,), got.get("state") == "done", got)

    # the time of a failure mark
    def failed_at(at, kind="rate_limit"):
        return {"a": {"kind": kind, "at": at}}

    idle2 = two(agent(status="idle"))  # idle at T and T+5
    turn = step(idle2, seen(agent(), failures=failed_at(T + 9.9)), T + 10)
    got = rounds(turn, seen(agent(status="idle"), failures=failed_at(T + 9.9)), T + 15, T + 60)
    check("a turn that fails within one round: stopped", one(got).get("state") == "stopped", one(got))
    for at, wanted in ((T + 5, "stopped"), (T + 4.9, "done")):
        got = step(step(idle2, seen(agent(), failures=failed_at(at)), T + 10), seen(agent(status="idle"), failures=failed_at(at)), T + 15)
        check("a mark at %g, the last reading before the busy period at +5" % (at - T), one(got).get("state") == wanted, one(got))
    long = rounds(two(agent()), seen(agent(), failures=failed_at(T + 7)), T + 10, T + 600)
    got = one(step(long, seen(agent(status="idle"), failures=failed_at(T + 7)), T + 605))
    check("ten busy minutes after a mark: done", got.get("state") == "done", got)
    long = rounds(two(agent()), seen(agent()), T + 10, T + 40)
    for at, wanted in ((T + 25, "stopped"), (T + 24.9, "done")):
        got = one(step(long, seen(agent(status="idle"), failures=failed_at(at)), T + 45))
        check("a mark at %g, last read busy at +40" % (at - T), got.get("state") == wanted, got)

    # a session never read busy
    for at, wanted in ((T - 1000, "stopped"), (T - 1000.1, "done")):
        got = two(agent(status="idle"), failures=failed_at(at))  # started at T-1000
        check("first seen, a mark at %g against its start at -1000" % (at - T), one(got).get("state") == wanted, one(got))
        got = rounds(got, seen(agent(status="idle"), failures=failed_at(at)), T + 10, T + 60)
        check("and so it stays, %g" % (at - T), one(got).get("state") == wanted, one(got))
    for at, wanted in ((T - 15, "stopped"), (T - 15.1, "done")):
        got = two(agent(status="idle", startedAt=None), failures=failed_at(at))
        check("no start time, a mark %g s old at first sight" % (T - at), one(got).get("state") == wanted, one(got))
        got = rounds(got, seen(agent(status="idle", startedAt=None), failures=failed_at(at)), T + 10, T + 60)
        check("and so it stays, %g s" % (T - at), one(got).get("state") == wanted, one(got))
    resumed = agent(status="idle", pid=12, started=T + 98)
    got = two(agent(status="idle"), failures=failed_at(T + 2))
    got = step(step(got, seen(ends={"a": T + 12}), T + 15), seen(resumed, failures=failed_at(T + 2)), T + 100)
    check("resumed later: the old mark does not turn it red", one(got).get("state") == "done", one(got))
    got = step(two(agent(status="idle"), failures=failed_at(T + 2)), seen(resumed, failures=failed_at(T + 2)), T + 10)
    check("nor in a new process that was not seen gone", one(got).get("state") == "done", one(got))

    # a background session that stopped by its own state
    got = one(step(two(bg("working", "busy")), seen(bg("failed"), failures=failed_at(T + 8)), T + 10))
    check("its mark says why", (got.get("state"), got.get("failure")) == ("stopped", "rate_limit"), got)
    got = one(step(two(bg("working", "busy")), seen(bg("failed"), failures=failed_at(T - 60)), T + 10))
    check("an old mark does not", (got.get("state"), got.get("failure")) == ("stopped", None), got)

    # -p runs
    young, old = agent(started=T - 20), agent(started=T - 60)
    check("a young -p run is left out", two(young, helper={10})["sessions"] == {}, two(young, helper={10}))
    check("one of a minute is not", "a" in two(old, helper={10})["sessions"])
    run = {"a": [{"command": "/implement", "started": T - 10, "unit": None, "project": None}]}
    check("nor a young one with a command", "a" in two(young, helper={10}, runs=run)["sessions"])
    got = step(two(young, helper={10}, runs=run), seen(young, helper={10}), T + 10)
    check("once in, it stays when its record goes", one(got).get("shown") is True, got)
    got = rounds({}, seen(young, helper={10}), T, T + 35)
    check("left out up to its minute", got["sessions"] == {}, got)
    got = step(got, seen(young, helper={10}), T + 40)
    check("then held back like any other", one(got).get("shown") is False, got)

    nostart = agent(startedAt=None)
    got = rounds({}, seen(nostart, helper={10}), T, T + 55)
    check("a -p run with no start time is left out", got["sessions"] == {}, got)
    got = step(got, seen(nostart, helper={10}), T + 60)
    check("until it was read for a minute", one(got).get("shown") is False, got)
    slept = step(step({}, seen(nostart, helper={10}), T), seen(nostart, helper={10}), T + 9000)
    check("a sleep does not make that minute", slept["sessions"] == {}, slept)
    got = rounds(step(rounds({}, seen(nostart, helper={10}), T, T + 30), seen(), T + 35), seen(nostart, helper={10}), T + 40, T + 95)
    check("one that was gone between begins anew", got["sessions"] == {}, got)
    got = rounds({}, seen(nostart, helper={10}), T, T + 30)
    got = rounds(got, unread, T + 35, T + 55)
    got = step(got, seen(nostart, helper={10}), T + 60)
    check("a list that could not be read does not begin it anew", one(got).get("shown") is False, got)

    helped = two(agent(started=T - 70), helper={10})
    got = step(helped, seen(), T + 10)
    check("a -p run without a command that is gone is closed", ends(got) == [("a", "closed", T + 10)], got)
    helped = two(agent(started=T - 70), helper={10}, runs=run)
    got = step(step(helped, seen(agent(started=T - 70), helper={10}), T + 10), seen(), T + 15)
    check("one that ran a command has crashed", ends(got) == [("a", "crashed", T + 15)], got)
    helped = two(agent(started=T - 70), helper={10})
    unsaid = step(helped, seen(agent(started=T - 70)), T + 10)
    got = step(unsaid, seen(), T + 15)
    check("a command line not read once: still a -p run, and closed", one(unsaid).get("helper") is True and ends(got) == [("a", "closed", T + 15)], got)
    got = step(helped, seen(agent(started=T - 70, pid=11)), T + 10)
    check("another process does not take the flag over", one(got).get("helper") is False, got)

    young = agent(started=T - 20)
    left = step({}, seen(young, helper={10}), T)
    got = step(left, seen(young), T + 5)
    check("a young -p run whose command line is not read once stays left out", got["sessions"] == {}, got)
    got = rounds(got, seen(young), T + 10, T + 45)
    check("and is a -p run when its minute is over", one(got).get("helper") is True, got)
    got = step(left, seen(agent(started=T - 20, pid=11)), T + 5)
    check("another process is not taken for it", one(got).get("helper") is False, got)

    # gone, the process alive
    base = two(agent())
    gone = seen(alive={10})
    got = step(base, gone, T + 10)
    check("gone, alive: as before", (one(got).get("state"), one(got).get("shown"), one(got).get("gone_since")) == ("working", True, T + 10), got)
    later = rounds(got, gone, T + 15, T + 65)
    check("still there just under a minute", "a" in later["sessions"] and later["ended"] == [], later)
    later = step(later, gone, T + 70)
    check("after a minute left out, with no end", later["sessions"] == {} and later["ended"] == [], later)
    back = step(got, seen(agent()), T + 15)
    check("listed again: as if never missing", one(back).get("gone_since") is None and one(back).get("since") == T, back)

    # gone, the process dead
    got = step(base, seen(ends={"a": T + 7}), T + 10)
    check("dead with an end mark: closed", got["sessions"] == {} and ends(got) == [("a", "closed", T + 10)], got)
    got = step(base, seen(), T + 10)
    check("dead, no mark, interactive, shown: crashed", got["sessions"] == {} and ends(got) == [("a", "crashed", T + 10)], got)
    got = step(two(bg("working")), seen(), T + 10)
    check("dead, no mark, background: closed", ends(got) == [("a", "closed", T + 10)], got)
    got = step(base, seen(booted=T + 8), T + 300)
    check("dead, the machine has started since the last reading: closed", ends(got) == [("a", "closed", T + 300)], got)
    got = step(base, seen(booted=T + 8, alive={10}), T + 300)
    check("a pid that lives again after a restart is another's", got["sessions"] == {} and ends(got) == [("a", "closed", T + 300)], got)
    got = step(base, seen(booted=T + 2), T + 10)
    check("a start before the last reading says nothing", ends(got) == [("a", "crashed", T + 10)], got)
    got = step(base, seen(ends={"a": T - 2000}), T + 10)
    check("an end mark from before the session started is not its end", ends(got) == [("a", "crashed", T + 10)], got)
    got = step(base, seen(ends={"a": "x"}), T + 10)
    check("a damaged end mark is none", ends(got) == [("a", "crashed", T + 10)], got)

    got = step(base, seen(alive={10}, ends={"a": T + 7}), T + 10)
    check("an end mark closes at once, the process alive or not", got["sessions"] == {} and ends(got) == [("a", "closed", T + 10)], got)
    got = step(base, seen(alive={10}, ends={"a": T - 2000}), T + 10)
    check("an old end mark does not", one(got).get("gone_since") == T + 10 and got["ended"] == [], got)
    got = step(base, seen(agent(sid="b")), T + 10)
    check("its process hosts another session: closed", list(got["sessions"]) == ["b"] and ends(got) == [("a", "closed", T + 10)], got)
    got = step(step({}, seen(agent()), T), seen(agent(sid="b")), T + 5)
    check("one never shown just goes", list(got["sessions"]) == ["b"] and got["ended"] == [], got)
    got = step(base, seen(agent(sid="b", pid=11), alive={10, 11}), T + 10)
    check("another process is no reason", "a" in got["sessions"] and got["ended"] == [], got)

    # the end mark and the session's stay in the list
    back = step(step(base, seen(alive={10}), T + 10), seen(agent()), T + 15)
    got = step(back, seen(ends={"a": T + 12}), T + 20)
    check("a mark from before this stay: crashed", ends(got) == [("a", "crashed", T + 20)], got)
    began = one(base)["started"]
    for name, starts, wanted in (("its start was noted", {"a": began + 0.4}, "crashed"), ("no start was noted: the hooks came after it", {}, "closed"), ("that of another session", {"b": began + 5}, "closed"),
                                 ("the hook was a little faster than the list", {"a": began - 10}, "crashed"), ("that of an earlier stay: resumed where there were no hooks", {"a": began - 11}, "closed"), ("a damaged one", {"a": "x"}, "closed"), ("none at all", None, "closed")):
        got = step(base, seen(starts=starts), T + 10)
        check("dead, no end mark, %s: %s" % (name, wanted), ends(got) == [("a", wanted, T + 10)], got)
    resumed = agent(pid=11, startedAt=int((T + 8) * 1000))
    got = step(two(resumed), seen(starts={"a": T + 9}), T + 20)
    check("resumed with the hooks there, and gone without an end mark: crashed", ends(got) == [("a", "crashed", T + 20)], got)
    got = step(step(base, seen(resumed, starts={"a": T - 70}), T + 10), seen(starts={"a": T - 70}), T + 20)
    check("resumed without them: closed, whatever was noted of the stay before", ends(got) == [("a", "closed", T + 20)], got)
    cleared = step(step(base, seen(agent(sid="b")), T + 10), seen(agent(sid="b")), T + 15)  # /clear: another session in the same process
    check("the one before /clear is closed", ends(cleared) == [("a", "closed", T + 10)], cleared)
    got = step(cleared, seen(starts={"b": T + 9}), T + 20)
    check("the one after it, noted by the hook that /clear runs: crashed", ends(got)[-1] == ("b", "crashed", T + 20), got)
    got = step(cleared, seen(starts={"a": T + 9}), T + 20)
    check("and not noted, in a session from before the hooks: closed", ends(got)[-1] == ("b", "closed", T + 20), got)
    nostart = agent(startedAt=None)
    for at, wanted in ((T - 24, "crashed"), (T - 26, "closed")):
        got = step(two(nostart), seen(starts={"a": at}), T + 20)
        check("one whose start the list does not tell, noted %d seconds before it was first seen: %s" % (T - at, wanted), ends(got) == [("a", wanted, T + 20)], got)
    got = step(back, seen(ends={"a": T + 17}), T + 20)
    check("one of this stay: closed", ends(got) == [("a", "closed", T + 20)], got)
    again = step(base, seen(agent(pid=11), ends={"a": T + 8}), T + 10)
    got = step(again, seen(ends={"a": T + 8}), T + 15)
    check("another process is another stay", ends(got) == [("a", "crashed", T + 15)], got)

    # ends
    gone1 = step(base, seen(), T + 10)
    def minutes(before, end):
        """A call every minute up to end: no gap among them."""
        while before["called_at"] + 60 < end:
            before = step(before, seen(), before["called_at"] + 60)
        return step(before, seen(), end)

    got = minutes(gone1, T + 10 + 599)
    check("an end stands for 10 minutes", ends(got) == [("a", "crashed", T + 10)], got)
    got = step(got, seen(), T + 10 + 601)
    check("and then goes", got["ended"] == [], got)
    for name, given in (("read", seen()), ("unread", unread)):
        woke = step(gone1, given, T + 9000)
        check("an end survives a sleep, %s: its at unchanged" % name, ends(woke) == [("a", "crashed", T + 10)], woke)
        got = minutes(woke, T + 9000 + 119)
        check("for 2 more minutes, " + name, ends(got) == [("a", "crashed", T + 10)], got)
        got = step(got, seen(), T + 9000 + 121)
        check("and then goes, " + name, got["ended"] == [], got)
    got = step(minutes(gone1, T + 560), seen(), T + 621)
    check("61 seconds between two calls do it", ends(got) == [("a", "crashed", T + 10)], got)
    got = step(minutes(gone1, T + 560), seen(), T + 620)
    check("60 seconds do not", got["ended"] == [], got)
    got = step(gone1, seen(agent(pid=11)), T + 20)
    check("come back under its id: held back, its end still said", one(got).get("shown") is False and len(got["ended"]) == 1, got)
    got = step(got, seen(agent(pid=11)), T + 25)
    check("shown again: running, and the end is gone", one(got).get("shown") is True and one(got).get("pid") == 11 and got["ended"] == [], got)
    many = [agent(sid="s%03d" % i, pid=100 + i) for i in range(510)]
    full = two(*many)
    got = step(step(full, seen(*many[:5], alive=set()), T + 10), seen(), T + 15)
    check("at most 500 ends, the newest", len(got["ended"]) == 500 and {"s%03d" % i for i in range(5)} <= {e["id"] for e in got["ended"]}, len(got["ended"]))

    # the list cannot be read
    got = step(base, unread, T + 10)
    check("unread: as before", got["sessions"] == base["sessions"] and got["blind_since"] is None and got["ended"] == [], got)
    got = rounds(got, unread, T + 15, T + 65)
    check("still so just under a minute", got["blind_since"] is None, got)
    got = step(got, unread, T + 70)
    check("then blind since the first failure", got["blind_since"] == T + 10 and got["sessions"] == base["sessions"] and got["ended"] == [], got)
    got2 = step(got, unread, T + 9000)
    check("and stays so through a sleep", got2["blind_since"] == T + 10, got2)
    got3 = step(got2, seen(alive={10}), T + 9005)
    check("read again: not blind, and a missing session is missing since now", got3["blind_since"] is None and one(got3).get("gone_since") == T + 9005, got3)
    got = step(step(base, unread, T + 10), unread, T + 9000)
    check("a sleep does not make blind by itself", got["blind_since"] is None, got)
    got = rounds(got, unread, T + 9005, T + 9060)
    check("a minute of it after the sleep does", got["blind_since"] == T + 9000, got)
    got = step(step(base, unread, T + 10), seen(agent()), T + 15)
    got = step(got, unread, T + 20)
    got = rounds(got, unread, T + 25, T + 75)
    check("each blindness begins anew", got["blind_since"] is None, got)

    # the list read only now and then
    got = base
    for i in range(2, 60):
        got = step(got, seen(alive={10}) if i % 7 == 0 else unread, T + 5 * i)
    check("one good reading in seven: a missing session goes", got["sessions"] == {}, got)
    got = base
    for i in range(1, 30):
        got = step(got, seen(alive={10}) if i % 3 == 0 else unread, T + 5 + 13 * i)
    check("two calls in three failing: it goes", got["sessions"] == {}, got)
    missing = step(base, seen(alive={10}), T + 10)
    woke = step(missing, unread, T + 30000)
    check("missing, a sleep, the first call fails: since now", one(woke).get("gone_since") == T + 30000, woke)
    got = step(woke, seen(alive={10}), T + 30005)
    check("and stays", one(got).get("gone_since") == T + 30000, got)
    got = step(step(base, unread, T + 30000), seen(alive={10}), T + 30005)
    check("a sleep, the first call fails, then missing: since then", one(got).get("gone_since") == T + 30005, got)

    # the machine has started, and the list cannot be read
    after = dict(unread, booted=T + 800)
    got = step(base, after, T + 900)
    check("closed at once", got["sessions"] == {} and ends(got) == [("a", "closed", T + 900)], got)
    got = step(step(got, after, T + 905), seen(booted=T + 800), T + 910)
    check("and said once", ends(got) == [("a", "closed", T + 900)], got)
    got = step(step({}, seen(agent()), T), after, T + 900)
    check("one never shown just goes, unread", got["sessions"] == {} and got["ended"] == [], got)
    got = step(base, dict(unread, booted=T + 2), T + 10)
    check("a start before the last reading closes nothing", "a" in got["sessions"] and got["ended"] == [], got)

    # a gap
    got = step(base, seen(alive={10}), T + 8000)
    check("missing in the first reading after a gap: since now", one(got).get("gone_since") == T + 8000, got)
    got = step(step(base, seen(alive={10}), T + 10), seen(alive={10}), T + 8000)
    check("missing before the gap and after it: since now", one(got).get("gone_since") == T + 8000, got)
    got = step(base, seen(agent()), T + 8000)
    check("a listed session passes a gap as it was", (one(got).get("state"), one(got).get("since"), got["ended"]) == ("working", T, []), got)
    got = step(step(base, seen(alive={10}), T + 10), seen(alive={10}), T - 8000)
    check("a clock set back is a gap", one(got).get("gone_since") == T - 8000, got)

    # names and titles
    got = one(two(agent(name="S1D1 tests"), typed={"a"}))
    check("a typed name is the name", (got.get("name"), got.get("typed"), got.get("title")) == ("S1D1 tests", True, ""), got)
    got = one(two(agent(name="Fix the login")))
    check("else it is the title", (got.get("name"), got.get("typed"), got.get("title")) == ("", False, "Fix the login"), got)
    long = "x\n\udcff" * 5000
    got = one(two(agent(name=long), typed={"a"}))
    check("a name is kept as it is", got.get("name") == long)
    got = one(two(agent(name=None, cwd=7, startedAt="x")))
    check("damaged fields are empty, and it started when first seen", (got.get("title"), got.get("folder"), got.get("started")) == ("", "", T), got)

    # the command
    orchard, lantern = {"id": "o", "name": "Orchard", "address": "h/orchard"}, {"id": "l", "name": "Lantern", "address": "h/lantern"}
    epic, prd = {"key": "ORCH-010-02", "title": "Export of reading lists"}, {"key": "ORCH-010", "title": "Reading lists"}

    def record(command, started, unit=None, project=None, specs=None):
        return {"command": command, "started": started, "unit": unit, "project": project,
                "specs": specs or "/s/" + (project or {"name": "new"})["name"]}

    design = record("/design", T - 50, epic, orchard)
    running = two(agent(), runs={"a": [design]})
    got = one(running)
    check("the command", got.get("command") == {"name": "design", "works": True, "started": T - 50, "ended": None}, got.get("command"))
    check("an Epic command takes the Epic's key", got.get("unit") == epic and got.get("project") == orchard, got)
    got = one(two(agent(), runs={"a": [record("/create-ard", T - 5, prd, lantern), design]}))
    check("of two records the one that started last", got["command"]["name"] == "create-ard" and got["unit"] == prd and got["project"] == lantern, got)
    got = one(two(agent(), runs={"a": [record("ready", T - 5)]}))
    check("a command that only looks works on nothing, and has no project", (got["command"]["works"], got["unit"], got["project"]) == (False, None, None), got)
    ended = step(running, seen(agent()), T + 10)
    got = one(ended)
    check("its record gone: ended now", got.get("command") == {"name": "design", "works": True, "started": T - 50, "ended": T + 10}, got.get("command"))
    check("and the Epic and the project stay", got.get("unit") == epic and got.get("project") == orchard, got)
    ended = step(ended, seen(agent()), T + 15)
    check("ended once", one(ended)["command"]["ended"] == T + 10, one(ended))
    inner = step(running, seen(agent(), runs={"a": [design, record("/ready", T + 8)]}), T + 10)
    check("a command typed inside another is the current one", one(inner)["command"]["name"] == "ready" and one(inner)["unit"] is None, one(inner))
    back = one(step(inner, seen(agent(), runs={"a": [design]}), T + 15))
    check("it goes: the outer one is current again, with its start and unit",
          back["command"] == {"name": "design", "works": True, "started": T - 50, "ended": None} and back["unit"] == epic, back)
    got = [one(two(agent(), runs={"a": [record("/specify", T - ago, epic, orchard)]}))["sure"] for ago in (20, 54, 61, 500)]
    check("sure: the folder was read within a minute of the run's start", got == [True, True, False, False], got)
    hour = T - 3600
    there, not_there = dict(epic, title="", found=True), dict(epic, found=False)
    for name, run, wanted in (("whose key was found in the folder", record("/design", hour, there, orchard), True), ("whose key was not", record("/design", hour, not_there, orchard), False),
                              ("without a key", record("/ready", hour, None, orchard), False), ("whose folder was not read", record("/design", hour, there), False),
                              ("read in time, whose key is not found", record("/design", T - 20, not_there, orchard), True)):
        got = one(two(agent(), runs={"a": [run]}))
        check("sure of a run " + name, got["sure"] is wanted and set(got["unit"] or epic) == {"key", "title"}, got)
    got = step(two(agent(), runs={"a": [record("/design", hour, there, orchard)]}), seen(agent(), runs={"a": [record("/design", hour, not_there, orchard)]}), T + 10)
    check("found once, it stays so while the run is open", one(got)["sure"] is True, one(got))
    got = one(step(got, seen(agent()), T + 15))
    check("and when it is over", got["sure"] is True and got["command"]["ended"] == T + 15, got)
    both = step({}, seen(agent(), runs={"a": [design]}), T)
    both = rounds(both, seen(agent(), runs={"a": [design, record("/ready", T + 3, None, orchard)]}), T + 5, T + 205)
    both = step(both, seen(agent(), runs={"a": [design]}), T + 210)
    check("so it stays for the outer one, however long the inner one took", one(both)["sure"] is True and one(both)["command"]["name"] == "design", one(both))
    got = one(step(inner, seen(agent()), T + 15))
    check("all gone: the last one has ended", got["command"] == {"name": "ready", "works": False, "started": T + 8, "ended": T + 15}, got)
    got = one(step(ended, seen(agent(), runs={"a": [record("/epics", T + 18, prd, lantern)]}), T + 20))
    check("a new one takes its place", got["command"] == {"name": "epics", "works": True, "started": T + 18, "ended": None} and got["project"] == lantern, got)
    got = one(step(ended, seen(agent(), runs={"a": [record("/ready", T + 18)]}), T + 20))
    check("one whose project is not read yet has none: never that of the run before it", got["command"]["name"] == "ready" and got["project"] is None and got["unit"] is None, got)
    got = one(step(running, seen(agent(), runs={"a": [record("/design", T - 50, dict(epic, title="Another"), specs="/s/Orchard")]}), T + 10))
    check("the same run, not read again yet after a restart, keeps its project and its unit", got["project"] == orchard and got["unit"] == epic, got)
    wait = step(running, seen(agent(), runs={"a": [record("/fix", T + 8, prd, specs="/s/Orchard")]}), T + 10)
    got = step(wait, seen(), T + 15)["ended"]
    check("gone while it waited: no project", [(e["id"], e["project"]) for e in got] == [("a", None)], got)
    got = one(step(wait, seen(agent(), runs={"a": [record("/fix", T + 8, prd, specs="/s/Orchard")]}), T + 69))
    check("not for longer than a minute", (got["command"]["name"], got["project"], got["sure"]) == ("fix", None, False), got)
    check("a new run in the same folder, not read since: as before until then, and the run before has ended",
          (one(wait)["command"]["name"], one(wait)["command"]["ended"], one(wait)["unit"], one(wait)["project"]) == ("design", T + 10, epic, orchard), one(wait))
    got = one(step(wait, seen(agent(), runs={"a": [record("/fix", T + 8, prd, orchard)]}), T + 15))
    check("then it is the current one", (got["command"]["name"], got["command"]["ended"], got["unit"], got["project"]) == ("fix", None, prd, orchard), got)
    got = one(step(running, seen(agent(), runs={"a": [record("/design", T + 8, prd)]}), T + 10))
    check("the same command started again, in another folder, is another run", got["project"] is None, got)
    got = one(step(running, unread, T + 10))
    check("blind: the command is as before", got["command"]["ended"] is None, got)

    # the project is that of the folder's copy, also when its run is over
    def copies(tip=100.0, **given):
        return {"projects": {"/s/" + name: {"project": project, "tip": tip} for name, project in given.items()}}

    def said(got, name="Orchard"):
        found = got["copies"].get("/s/" + name) or {}
        return (found.get("project") or {}).get("name"), found.get("tip"), found.get("newest"), found.get("since")

    check("the folder of its run", one(running).get("specs") == "/s/Orchard" and one(two(agent())).get("specs") == "", one(running))
    newer = dict(orchard, name="Orchard 2")
    got = step(ended, seen(agent(), **copies(Orchard=newer, other=lantern)), T + 20)
    check("an idle session takes the project as it is now", one(got)["project"] == newer and one(got)["command"]["ended"] == T + 10 and one(got)["unit"] == epic, one(got))
    check("the copy of each folder, and which were read", said(got) == ("Orchard 2", 100.0, 100.0, None) and said(got, "other")[0] == "Lantern" and sorted(got["read"]) == ["/s/Orchard", "/s/other"], got)
    got = one(step(running, seen(agent(), runs={"a": [design]}, **copies(Orchard=newer)), T + 20))
    check("one with a run too", got["project"] == newer, got)
    for name, more in (("whose folder was not read", copies(other=lantern)), ("where nothing was read", {}), ("where it is no copy", {"projects": {"/s/Orchard": None}}),
                       ("where the project is none", copies(Orchard=None)), ("where projects are none", {"projects": 3})):
        got = one(step(ended, seen(agent(), **more), T + 20))
        check("a session %s keeps its project" % name, got["project"] == orchard, got)
    got = one(step(ended, dict(unread, **copies(Orchard=newer)), T + 20))
    check("also while the list cannot be read", got["project"] == newer, got)
    got = one(step(running, dict(unread, runs={"a": [design, record("/ready", T + 8)]}), T + 10))
    check("and a new run in another folder is seen then", (got["command"]["name"], got["project"]) == ("ready", None), got)
    got = one(step(ended, seen(alive={10}, **copies(Orchard=newer)), T + 20))
    check("and while it is missing from the list", got["project"] == newer and got["gone_since"] == T + 20, got)
    got = step(ended, seen(agent(), runs={"a": [record("/ready", T + 18)]}), T + 20)
    check("a new run in another folder: that one's, not read yet", (one(got)["project"], one(got).get("specs")) == (None, "/s/new"), one(got))
    got = one(step(got, seen(agent(), **copies(new=lantern)), T + 25))
    check("over before its folder was read: none", got["project"] is None and got["command"]["ended"] == T + 25, got)
    got = step(two(agent(), agent("b", pid=11), runs={"a": [design]}), seen(), T + 10)["ended"]
    check("an end says whose it was, and where", [(e["id"], e.get("project"), e.get("specs")) for e in got] == [("a", orchard, "/s/Orchard"), ("b", None, "")], got)

    # the copies outlive sessions, failed readings and a restart
    got = step(step(ended, seen(**copies(300.0, Orchard=newer)), T + 20), seen(), T + 9000)
    check("a copy stays when its session and its reading are gone", said(got) == ("Orchard 2", 300.0, 300.0, None) and got["read"] == [] and got["sessions"] == {}, got)
    got = step(got, seen(**copies(200.0, Orchard=orchard)), T + 9005)
    check("what it says now takes its place; the newest it ever gave stays", said(got) == ("Orchard", 200.0, 300.0, None), got["copies"])
    got = step(got, seen(**copies(None, Orchard=orchard)), T + 9010)
    check("with no age too", said(got) == ("Orchard", None, 300.0, None), got["copies"])
    got = step(got, dict(unread, **copies(400.0, Orchard=orchard)), T + 9015)
    check("read while the list is not", said(got) == ("Orchard", 400.0, 400.0, None) and got["read"] == ["/s/Orchard"], got)
    got = step({}, seen(projects={"/s/Orchard": {"project": orchard, "tip": 50.0, "moved": 900.0}}), T)
    check("a ref that moved lately says something new, whatever the commit", said(got) == ("Orchard", 50.0, 900.0, None), got["copies"])
    got = step(got, seen(projects={"/s/Orchard": {"project": newer, "tip": 40.0, "moved": 800.0}}), T + 5)
    check("whatever its age, what the folder says now takes the place of what it said", said(got) == ("Orchard 2", 40.0, 900.0, None) and got["left"] == [], got["copies"])
    got = step(step({}, seen(**copies(None, Orchard=orchard)), T), seen(**copies(None, Orchard=orchard)), T + 5)
    check("a copy without an age speaks as of its first reading", said(got) == ("Orchard", None, T, None), got["copies"])
    lots = {}
    for i in range(5):
        lots = step(lots, seen(**copies(float(i), **{"%d-%d" % (i, n): orchard for n in range(60)})), T + i)
    check("200 copies, those read last", len(lots["copies"]) == 200 and "/s/1-39" not in lots["copies"] and "/s/1-40" in lots["copies"], list(lots["copies"])[:3])

    # another repository at the same path
    secret = {"key": "LAMP-4-05", "title": "Secret rest", "found": True}
    for name, before, runs in (("an idle session", ended, {}), ("a run that goes on", running, {"a": [dict(design, project=lantern)]}),
                               ("a run that began before that was seen", ended, {"a": [record("/fix", T + 18, secret, lantern, "/s/Orchard")]})):
        moved = step(step(before, seen(agent(), runs=runs, **copies(Orchard=orchard)), T + 15), seen(agent(), runs=runs, **copies(Orchard=lantern)), T + 20)
        got = one(moved)
        check("%s: no project, unit or command" % name, (got["project"], got["unit"], got["command"], got["specs"]) == (None, None, None, ""), got)
        check("%s: what was said of the one before stays true" % name, said(moved) == ("Lantern", 100.0, 100.0, T + 20) and [(c["specs"], c["project"], c["newest"]) for c in moved["left"]] ==
              [("/s/Orchard", orchard, 100.0)], moved["left"])
        got = one(step(moved, seen(agent(), runs=runs, **copies(Orchard=lantern)), T + 25))
        check("%s: nor later" % name, (got["project"], got["unit"], got["command"]) == (None, None, None), got)
        got = one(step(moved, seen(agent(), runs={"a": runs.get("a", []) + [record("/specify", T + 24, secret, lantern, "/s/Orchard")]}, **copies(Orchard=lantern)), T + 30))
        check("%s: a new run has those of the new one" % name, (got["project"], got["unit"], got["command"] and got["command"]["name"]) == (lantern, {"key": "LAMP-4-05", "title": "Secret rest"}, "specify"), got)
    got = step(moved, seen(agent(), **copies(50.0, Orchard=newer)), T + 30)
    check("the first one is back, as an older clone: what it says now takes the place of what it said", said(got) == ("Orchard 2", 50.0, 50.0, T + 30) and [c["project"] for c in got["left"]] == [lantern], got["left"])
    got = step(moved, seen(agent(), **copies(100.0, Orchard=newer)), T + 30)
    check("the first one is back: what it says now takes the place of what it said", said(got) == ("Orchard 2", 100.0, 100.0, T + 30) and [c["project"] for c in got["left"]] == [lantern], got["left"])

    earlier = copy.deepcopy(step(ended, seen(agent(), agent("b", pid=11)), T + 15))
    earlier["ended"] = [{"id": "x", "how": "closed", "at": T + 14}]
    earlier["copies"] = {"/s/x": {"project": orchard, "tip": 5.0}}
    for name in ("left", "read"):
        del earlier[name]
    for name in ("specs", "sure", "waits", "timely"):
        del earlier["sessions"]["a"][name]
    got = step(earlier, seen(agent(), **copies(Orchard=newer)), T + 20)
    check("what an older version kept is no fault", one(got)["project"] == orchard and one(got)["command"]["ended"] == T + 10 and [e["id"] for e in got["ended"]] == ["x"]
          and sorted(got["copies"]) == ["/s/Orchard", "/s/x"], got)

    # what came from before
    whole = step(two(agent(), runs={"a": [design]}), seen(agent(), agent("b", pid=11), runs={"a": [design]}), T + 10)
    whole = step(whole, seen(agent()), T + 15)
    fresh = step({}, seen(agent()), T + 20)
    spoiled = [None, 3, [], "x", {"sessions": {}}, {"sessions": {"a": {"state": "working"}}, "ended": []}, dict(whole, v=0),
               dict(whole, sessions=[]), dict(whole, ended=[{"id": "a"}]), dict(whole, ended=[{"id": "x", "how": "closed", "at": T, "project": 3}]), dict(whole, copies=3), dict(whole, copies={"/s": {"project": 3}}),
               dict(whole, copies={"/s": {"project": {}, "tip": "x"}}), dict(whole, left={}), dict(whole, left=[{"project": {}, "tip": 1}]), dict(whole, ended=3), dict(whole, read_at="x"), dict(whole, blind_from="x"),
               dict(whole, blind_since=[]), dict(whole, keep=3), dict(whole, keep={"a": "x"}),
               dict(whole, helpers=3), dict(whole, helpers={"a": None})]
    deep = {}
    for _ in range(100000):
        deep = {"x": deep}
    nested = copy.deepcopy(whole)
    nested["sessions"]["a"]["project"] = deep
    spoiled.append(nested)
    for key, value in (("state", "gone"), ("pid", None), ("pid", []), ("since", None), ("since", 10 ** 400), ("readings", "2"), ("shown", 1),
                       ("gone_since", "x"), ("busy", 1), ("busy_from", "x"), ("busy_at", "x"), ("listed_from", None), ("marks_from", None), ("helper", 1), ("command", {"name": "design"}), ("command", 3), ("project", 3), ("kind", "x"), ("specs", 3), ("specs", None),
                       ("repo", None), ("here", 3), ("followed", "x"), ("newest", 3), ("newest", ["x"])):
        damaged = copy.deepcopy(whole)
        damaged["sessions"]["a"][key] = value
        spoiled.append(damaged)
    for value in spoiled:
        try:
            got = observe(value, seen(agent()), T + 20)
        except Exception as e:
            got = e
        check("a before that is damaged starts fresh: %s" % (type(value).__name__,), got == fresh, got)

    odd = two(agent())  # each field is one observe could have written, the two together are not
    odd["sessions"]["a"]["busy_from"] = None
    try:
        got = step(odd, seen(agent(status="idle"), failures={"a": {"kind": "x", "at": T + 6}}), T + 10)
        got = one(got).get("state")
    except Exception as e:
        got = e
    check("busy with no start of the period: no exception, the other half of the rule holds", got == "stopped", got)

    # the ends that one who is gone leaves
    orchard = {"id": "p", "name": "Orchard", "address": "x/orchard"}
    run = dict(design, project=orchard, specs="/specs", unit={"key": "ORCH-1", "title": "", "found": True})
    was = two(agent(), agent("b", pid=11), runs={"a": [run]}, projects={"/specs": {"project": orchard, "tip": T, "moved": None}})
    was = step(was, seen(agent(), agent("b", pid=11), agent("c", pid=12), runs={"a": [run]}, projects={"/specs": {"project": orchard, "tip": T, "moved": None}}), T + 10)
    was["ended"] = [{"id": "a", "how": "crashed", "at": T - 900, "project": None, "specs": "", "sure": False}, {"id": "x", "how": "crashed", "at": T + 8, "project": None, "specs": "", "sure": False}]
    kept = copy.deepcopy(was)
    got, held = last_ends(was, {"a": T + 11, "b": T - 1, "c": T + 11, "x": T + 11, "y": T, "d": "x"})
    check("those it had noted, and of each session that it has told of and that left a mark in this stay", got == [
        {"id": "x", "how": "crashed", "at": T + 8, "project": None, "specs": "", "sure": False}, {"id": "a", "how": "closed", "at": T + 11, "project": orchard, "specs": "/specs", "sure": True}], got)
    check("and what it had seen, which is not changed", held == was == kept, held)
    was["sessions"]["a"]["waits"] = True
    check("as observe makes them: none of a folder that was not read yet", [end["project"] for end in last_ends(was, {"a": T + 11})[0] if end["id"] == "a"] == [None])
    for bad in (None, 3, {"v": 1, "sessions": {"a": 3}, "ended": []}):
        got, held = last_ends(bad, {"a": T + 11})
        check("what it had seen is damaged: no end", got == [] and held["sessions"] == {}, got)
    check("a mark that is none", last_ends(kept, {"b": "x", "a": None})[0] == [kept["ended"][0], kept["ended"][1]])

    # what came from look that is not as it should be
    try:
        got = observe(two(agent()), {"agents": [agent()]}, T + 10)
        got = one(got).get("state")
    except Exception as e:
        got = e
    check("a seen with the list alone", got == "working", got)

    for line in failed:
        print("FAIL " + line)
    print("watchbill_sessions selftest: %d/%d passed" % (ran[0] - len(failed), ran[0]))
    return 1 if failed else 0


def main(argv):
    if argv != ["--selftest"]:
        print("usage: watchbill_sessions.py --selftest", file=sys.stderr)
        return 2
    return selftest()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
