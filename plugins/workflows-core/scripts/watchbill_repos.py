#!/usr/bin/env python3
"""watchbill_repos.py — in which repository a Claude Code session works, and which name of it others may read.

  watchbill_repos.py --selftest

watchbill_sessions.py loads it by path. It is the judgment alone: it reads no file and no clock, and starts nothing.

What the person reads (here)
  The repository in which the session made the most changes in the last hour. Without one, that of the folder in which it
  stands: the one that the status line drew within the hour, or where that is gone the one of the list. Where that is in no
  repository, the last part of a path: of the folder with the most changes in no repository, or else the session's.

What others may read (repo)
  What a person does beside a Shipwright command can be private, and a command that was broken off looks like one that runs.
  So others read only a repository of the command that gave the session its project, and only one of its family:

  - the repository of its specs;
  - of a command in WRITES, the first other repository in which it makes a change, whoever owns it;
  - and each that has the owner of one of these two: the host and the path of origin's address but for its last part, where
    that is more than the words that some servers put ahead of every repository (AHEAD).

  Of these it is the one in which the command made the most changes. Where a command in WRITES has changed another one of its
  family, its specs do not count. Before its first change it is the folder in which the command began, where that is its
  specs' repository, has the owner of that, or is in no repository. When the command is over, the name stays as it is. In
  doubt there is none, and none once the command has changed a repository that others must not read and none of its family.

For both
  - The name stays until another repository has a quarter more changes, and at least LEAD more.
  - A change in a folder in no repository counts for nothing where there is a repository: a command keeps its notes in such.
    A home folder that is kept in git is no repository.
  - A change below Claude Code's own folder, such as a memory file, counts for nothing, save in here for a session that
    stands there, and in repo for a command that began there, where only the repository in which it began counts.
  - An empty name stands for one that must not be sent.

Whose a change is
  The newest command's of those that had begun by then. That has to be known: the command began since the reading before, or
  it was the newest one in both readings, with no more than UNSEEN_SECONDS between them. So what was changed between the end
  of an inner command and the next reading, while no reporter ran, or while the machine slept is nobody's. Where that, or
  what the file of changes has lost, may have been the first change of a command in another repository, nobody knows the
  first one, and so it is with a command whose beginning was not seen: then its specs alone make the family. The same holds
  for a command that had changed no other repository when its session was closed, once the session is resumed in another
  process: private work can begin there as well. The process tells it, its id and its start, whether a reading saw the
  session gone or not.

Where a folder lies
  For repo only as git said it after the command began, and within PLACED_SECONDS of the change, or where git could say
  nothing after it: a folder can be gone, or hold another repository by now. A change waits for that answer as long. For
  here, which its person alone reads, the last answer does.

follow(session, runs, seen, now) brings six fields of a session up to date. runs: its open run records, each with its
command, started and specs. Of seen, what watchbill_read.look() gives, it goes by these:

  changes    {id: [[when], [folder]]} of the files that a session changed, by time
  drawn      {id: [when, folder]}, the folder that the status line drew last
  runs_read  [until when these two were read whole, when the runs had been read after them]
  places     {folder: [when git was asked last, when it answered last, what tells the place from others, its name]}. What
             tells it from others begins with REPOSITORY or not, and before that with OWN below Claude Code's own folder
  gone       the folders that were not there when they were looked up last

The fields:

  repo       what others may read, or ""
  here       what its person reads, or ""
  held       what tells the repository or folder of here from others, where here goes by changes, else None
  work       a Work of each of its open runs, and of the run its project comes from, over or not
  followed   [until when its changes were read last, when its runs had been read after them], or None
  newest     [command, when it started] of the newest run that was open then, or None

A Work:

  command, started   the run
  repos      {what tells a repository from others: [its name, how many changes, when the last one was]}, of all it changed
  waiting    {folder: [how many changes, when the last one was]} of those whose place is not known yet
  specs      [the folder of its specs, what tells its place from others, or None]
  first      what tells the first other repository that it changed from others; None: there was none yet; "": nobody
             knows, or the command is not one of WRITES
  early      [[when, folder, whether it is known to be the run's]] of the changes that may be the first one there and whose
             place is not known yet; None once one of them was in another repository, or nobody can say where it was
  begun      [the folder in which it began, as it was first read with it, what tells its place from others or None, its
             name], the folder "" where nobody knows it; None: it was not read yet
  stands     what tells the repository of its name from others, where that goes by changes, else None
  name       what repo is while the project comes from this run

part(parted, before, sessions, seen, now) gives what is kept of sessions that are gone, {id: {"at", "process", "work",
"followed", "newest"}}: a session can be resumed with its id, days later, while its command is still open. It is kept until
the run's record is gone, as seen["open"] says it, {id: [[command, when it started]]}, and for the MOST_PARTED that went
last. back(parted, id, pid, started, read_at) gives the fields for a session that comes back, in that process; read_at is
when the list was read last, without it.

--selftest exits 0 when every case passes and 1 otherwise. It goes through watchbill_sessions.observe. Python standard
library only, 3.9 on, Linux and macOS.
"""

from __future__ import annotations

import bisect
import collections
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

HOUR = 3600           # the changes of so long say where a session works now
PLACED_SECONDS = 60   # how far from a change the time may be at which git said where its folder lies, and how long a change waits for it
KEPT = 1000           # so many of a session's last changes the hook keeps at least: of fewer none is missing
UNSEEN_SECONDS = 15   # a command that is typed, changes a file and ends takes longer: none is missed between two readings so close
LEAD = 3              # so many changes more another repository needs to take the name's place, and a quarter more
MOST_PARTED = 50
REPOSITORY = "repository "  # how what tells a place from others begins, where it is no mere folder
OWN = "own "          # and before that, where it lies below Claude Code's own folder
AHEAD = frozenset(("v1", "repos", "scm", "p", "v3", "git"))  # as in git-codecommit.<region>.amazonaws.com/v1/repos/<name>

# the commands that write into another repository than the specs: the code, the documentation, or the architecture. These are
# the ones whose text runs finish-code-branch, finish-and-handoff.md or architecture-promotion.md, and docs-audit, which leaves
# its backlog there; but not docs-profile, which keeps no run record
WRITES = frozenset(("implement", "fix", "upgrade", "vuln", "document", "docs-audit", "docs-brand", "docs-capture", "docs-init", "docs-verify",
                    "docs-write", "apply-decisions", "init-architecture", "promote-decisions"))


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


def _counted(value, texts):
    """Whether it is a dict of lists [..., a count, a time], with so many texts before the two."""
    return _dict(value) and all(isinstance(one, list) and len(one) == texts + 2 and all(map(_text, one[:texts])) and type(one[-2]) is int
                                and _number(one[-1]) for one in value.values())


def _run(value):
    return isinstance(value, list) and len(value) == 2 and _text(value[0]) and _number(value[1])


def _work(value):
    def rows(value, *kinds):
        return isinstance(value, list) and len(value) == len(kinds) and all(fits(one) for fits, one in zip(kinds, value))

    def maybe(value):
        return _optional(value, _text)

    return (_dict(value) and _run([value.get("command"), value.get("started")]) and _counted(value.get("repos"), 1) and _counted(value.get("waiting"), 0)
            and rows(value.get("specs"), _text, maybe) and "first" in value and maybe(value["first"]) and "early" in value
            and _optional(value["early"], lambda v: isinstance(v, list) and all(rows(one, _number, _text, lambda w: isinstance(w, bool)) for one in v))
            and "begun" in value and _optional(value["begun"], lambda v: rows(v, _text, maybe, maybe)) and "stands" in value and maybe(value["stands"])
            and _text(value.get("name")))


def _followed(value):
    return isinstance(value, list) and len(value) == 2 and all(map(_number, value))


def _works(value):
    return isinstance(value, list) and all(map(_work, value))


def are_parted(value):
    """Whether it can be what part() gave."""
    return _dict(value) and all(_dict(one) and _number(one.get("at")) and isinstance(one.get("process"), list) and _works(one.get("work"))
                                and "followed" in one and _optional(one["followed"], _followed)
                                and "newest" in one and _optional(one["newest"], _run) for one in value.values())


# the fields of a session that follow() keeps, and what stands for each where an older version did not keep it
FIELDS = {
    "repo": _text, "here": _text, "held": lambda v: _optional(v, _text), "work": _works,
    "followed": lambda v: _optional(v, _followed), "newest": lambda v: _optional(v, _run),
}
LATER = {"repo": "", "here": "", "held": None, "work": [], "followed": None, "newest": None}


def _of(seen, key, kind):
    value = seen.get(key)
    return value if isinstance(value, kind) else kind()


# ==== the rule ====

def _leader(counts, stands, later):
    """The key that the name goes by, or None where there is none: the one that stands, until another one leads by enough.
    later: of several with as many, the one that was changed last."""
    if not counts:
        return None
    most = max(counts.values())
    if stands in counts and not (most >= counts[stands] + LEAD and most >= counts[stands] * 1.25):
        return stands
    found = [key for key, count in counts.items() if count == most]
    return later(found) if len(found) > 1 else found[0]


def _place(places, folder, since=None, changed=None):
    """(what tells the folder's place from others, its name), or None where that is not known. since: git has to have said it
    after that time; changed: when a file was changed there, for which it must not be too old or too new either."""
    if folder not in places:
        return None
    asked, learned, key, name = places[folder]
    if since is not None and learned < since:
        return None
    if changed is not None and (learned > changed + PLACED_SECONDS or learned < changed - PLACED_SECONDS and asked < changed):
        return None
    return key, name


def _is_own(place):
    return bool(place) and place[0].startswith(OWN)


def _unmarked(place, counts=True):
    """The place without the mark of Claude Code's own folder, or None where it has one and does not count."""
    if _is_own(place):
        return (place[0][len(OWN):], place[1]) if counts else None
    return place


def _owner(key):
    """Whose a repository is, by what tells it from others: the host and the path of origin's address but for its last part.
    None for one without an origin, one whose path has nothing more that is its own, and no repository."""
    address = key[len(REPOSITORY):] if key and key.startswith(REPOSITORY) else ""
    owner = address.rpartition("/")[0]
    return None if address.startswith("/") or AHEAD.issuperset(owner.split("/")[1:]) else owner


def _akin(key, *others):
    """Whether the repository is one of the others, or has the owner of one of them."""
    return key in others or _owner(key) is not None and _owner(key) in map(_owner, others)


def follow(session, runs, seen, now):
    """Brings the session's fields to what was just read. The module's docstring says how."""
    span = seen.get("runs_read")
    until, read = span if isinstance(span, (list, tuple)) and len(span) == 2 and all(map(_number, span)) else (now, now)
    times, folders = _of(seen, "changes", dict).get(session["id"]) or ([], [])
    places, drawn = _of(seen, "places", dict), _of(seen, "drawn", dict).get(session["id"])
    if not (isinstance(drawn, (list, tuple)) and len(drawn) == 2 and _number(drawn[0]) and drawn[0] + 1 >= session["started"]):
        drawn = None  # its time is in whole seconds. One from before the session's present process says nothing of this one
    session["here"], session["held"] = _here(session, times, folders, places, _of(seen, "gone", set), drawn, until)
    records = sorted(runs, key=lambda run: (run["started"], run["command"]))
    runs = [[run["command"], run["started"]] for run in records]
    work = _work_of(session, runs, [run["specs"] for run in records], times, folders, drawn, until)
    for one in work.values():
        _name_work(one, [one["command"], one["started"]] not in runs, session["folder"], places, drawn, now)
    command = session["command"] and (session["command"]["name"], session["command"]["started"])
    session.update(followed=[until, read], newest=runs[-1] if runs else None, work=[one for key, one in work.items() if list(key) in runs or key == command],
                   repo=work[command]["name"] if command in work and session["project"] is not None else "")


def _here(session, times, folders, places, gone, drawn, now):
    """(the name of the repository in which the session works now, or ""; what tells it from others, where it goes by changes)."""
    stands = _place(places, session["folder"])
    if drawn and now - drawn[0] <= HOUR and drawn[1] not in gone:
        stands = _place(places, drawn[1])
    changed = folders[bisect.bisect_right(times, now - HOUR):bisect.bisect_right(times, now)]
    counts, names, of = ({}, {}), {}, {}  # counts: of the mere folders, of the repositories
    for folder, count in collections.Counter(changed).items():
        place = _unmarked(_place(places, folder), _is_own(stands))
        if place:
            key, names[place[0]] = place
            of[folder] = key
            which = counts[key.startswith(REPOSITORY)]
            which[key] = which.get(key, 0) + count
    stands = _unmarked(stands)
    for which in reversed(counts):
        key = _leader(which, session["held"], lambda keys: next(of[folder] for folder in reversed(changed) if of.get(folder) in keys))
        if key is not None:
            return names[key], key
        if stands and stands[0].startswith(REPOSITORY):
            break
    return stands[1] if stands else "", None


def _work_of(session, runs, specs, times, folders, drawn, now):
    """{run: its Work} of the open runs and those before, with what has come since the reading before. specs: the folders of
    the runs, which are in the order in which they began."""
    (until, before), was = session["followed"] or (None, None), session["newest"]
    steady = before is not None and 0 <= now - before <= UNSEEN_SECONDS
    past = until is not None and until <= now  # else there was none, or the clock was set back
    begin, end = bisect.bisect_right(times, until) if past else 0, bisect.bisect_right(times, now)
    work = {(one["command"], one["started"]): one for one in session["work"]}

    def known(run):
        """Whether it is known that no other run was newer, since the reading before or since the run began."""
        return steady and (run[1] + 1 > before or run == was)

    for run, folder, newer in zip(runs, specs, [*(run[1] for run in runs[1:]), None]):
        # A run's start is in whole seconds: what was changed in the rest of that second is nobody's
        low = bisect.bisect_left(times, run[1] + 1)
        one = work.get(tuple(run))
        if one is None:
            one = work[tuple(run)] = {"command": run[0], "started": run[1], "repos": {}, "waiting": {}, "specs": [folder, None], "first": None if run[0] in WRITES else "", "early": [],
                                      "begun": None if known(run) else ["", None, None], "stands": None, "name": ""}
            whole = known(run)
        else:
            low = max(low, begin)
            whole = steady or past and (len(times) < KEPT or times[0] <= until)
        if not whole and one["first"] is None:
            one["first"] = ""
        if one["early"] is not None:
            high = end if newer is None else min(end, bisect.bisect_left(times, newer + 1))
            there = {folder for _, folder, _ in one["early"]}
            earliest = dict(zip(reversed(folders[low:high]), reversed(times[low:high])))
            one["early"] += sorted([at, folder, known(run) and at > before and (newer is None or at < newer)] for folder, at in earliest.items() if folder not in there)
        if known(run):
            low, high = max(low, bisect.bisect_right(times, before)), end if newer is None else min(end, bisect.bisect_left(times, newer))
            last = dict(zip(folders[low:high], times[low:high]))
            for folder, count in collections.Counter(folders[low:high]).items():
                one["waiting"][folder] = [one["waiting"].get(folder, [0])[0] + count, last[folder]]
    if drawn and drawn[0] <= now:
        run = next((run for run in reversed(runs) if run[1] <= drawn[0]), None)
        if run and run[1] + 1 <= drawn[0] and known(run) and (run[1] + 1 > before or drawn[0] >= before):
            one = work[tuple(run)]
            if one["begun"] is None:
                one["begun"] = [drawn[1] if drawn[0] <= run[1] + PLACED_SECONDS else "", None, None]
    return work


def _name_work(one, over, listed, places, drawn, now):
    """Puts the changes that waited where they belong, and brings the Work's name up to date. over: whether its run is over;
    listed: the folder that the list gives for the session."""
    since = one["started"] + 1
    if one["begun"] is None and not over and (drawn is None or drawn[1] == listed):  # one drawn before the run that is another leaves it open
        one["begun"] = [listed if now <= since + PLACED_SECONDS else "", None, None]
    if one["begun"] and one["begun"][1] is None:
        one["begun"][1:] = _place(places, one["begun"][0], since, since) or (None, None)
    begun = one["begun"][1:] if one["begun"] and one["begun"][1] else None
    if one["specs"][1] is None and not over:
        one["specs"][1] = (_unmarked(_place(places, one["specs"][0], since)) or (None,))[0]

    for folder, (count, at) in list(one["waiting"].items()):
        known = _place(places, folder, since, at)
        place = _unmarked(known, known and begun and known[0] == begun[0])
        if place and place[0].startswith(REPOSITORY):
            key, name = place
            _, before, last = one["repos"].get(key) or (name, 0, at)
            one["repos"][key] = [name, before + count, max(at, last)]
        if known or now - at > PLACED_SECONDS:
            del one["waiting"][folder]
    while one["early"]:
        at, folder, sure = one["early"][0]
        known, specs = _place(places, folder, since, at), one["specs"][1]
        place = _unmarked(known, known and begun and known[0] == begun[0])
        if known and (not place or not place[0].startswith(REPOSITORY) or place[0] == specs):
            del one["early"][0]
            continue
        if (place is None or specs is None) and now - at <= PLACED_SECONDS:
            break  # a later one is not the first before this one is known
        if one["first"] is None:
            one["first"] = place[0] if place and specs and sure else ""
        one["early"] = None

    counts = {key: count for key, (_, count, _) in one["repos"].items() if _akin(key, one["specs"][1], one["first"])}
    if one["command"] in WRITES:
        counts = {key: count for key, count in counts.items() if key != one["specs"][1]} or counts
    one["stands"] = _leader(counts, one["stands"], lambda keys: max(keys, key=lambda key: one["repos"][key][2]))
    if one["stands"] is not None:
        one["name"] = one["repos"][one["stands"]][0]
    elif one["early"] is None:
        one["name"] = ""  # it has changed something elsewhere, and nobody knows where, or others must not read it
    elif begun:
        key, name = _unmarked(begun)
        one["name"] = name if not key.startswith(REPOSITORY) or _akin(key, one["specs"][1]) else ""


def part(parted, before, sessions, seen, now):
    """What is kept of the sessions that are gone. before: the sessions of the reading before, sessions: those of this one."""
    kept, still = {sid: one for sid, one in parted.items() if sid not in sessions}, _of(seen, "open", dict)
    for sid, session in before.items():
        over = session["command"] and session["command"]["ended"] is not None and (session["command"]["name"], session["command"]["started"])
        work = [one for one in session["work"] if (one["command"], one["started"]) != over]
        if sid not in sessions and work:
            kept[sid] = {"at": now, "process": [session["pid"], session["started"]], "work": work, "followed": session["followed"], "newest": session["newest"]}
    for sid, one in list(kept.items()):
        if sid in still:
            kept[sid] = one = dict(one, work=[work for work in one["work"] if [work["command"], work["started"]] in still[sid]])
        if not one["work"]:
            del kept[sid]
    return dict(sorted(kept.items(), key=lambda item: item[1]["at"])[-MOST_PARTED:])


def closed(work):
    """The Works of a session whose process is another one now, or gone: a first change that was not made until then, nobody
    knows from now on."""
    return [dict(one, first="") if one["first"] is None else one for one in work]


def back(parted, sid, pid, started, read_at):
    """The fields of a session that was gone; none of one that was not. In another process it was closed meanwhile."""
    one = parted.get(sid)
    if one is None:
        return {}
    work = one["work"] if one["process"] == [pid, started] else closed(one["work"])
    followed = one["followed"] and [one["followed"][0], one["followed"][1] if read_at is None else read_at]  # it was not in the list then
    return {"work": work, "followed": followed, "newest": one["newest"]}


# ==== selftest ====

def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def selftest():
    import random
    sessions, failed, ran = _load("watchbill_sessions"), [], [0]

    def check(name, ok, said=""):
        ran[0] += 1
        if not ok:
            failed.append("%s: %r" % (name, said))

    T = 1000000.0  # the first reading
    orchard, lantern = {"id": "o", "name": "Orchard", "address": "h/orchard"}, {"id": "l", "name": "Lantern", "address": "h/lantern"}
    epic = {"key": "ORCH-010-02", "title": "Export of reading lists"}

    def agent(cwd="/w/a", started=T - 1000, pid=10):
        return {"sessionId": "a", "pid": pid, "kind": "interactive", "cwd": cwd, "name": "", "startedAt": int(started * 1000), "status": "busy"}

    def seen(*agents, **more):
        return dict({"agents": list(agents), "why": None, "alive": {10}, "helper": set(), "typed": set(), "ends": {}, "failures": {}, "runs": {}, "booted": T - 100000}, **more)

    def record(command, started, unit=None, project=None, specs=None):
        return {"command": command, "started": started, "unit": unit, "project": project, "specs": specs or "/s/" + (project or {"name": "new"})["name"]}

    def copies(**given):
        return {"projects": {"/s/" + name: {"project": project, "tip": 100.0} for name, project in given.items()}}

    def step(before, given, now):
        """observe, which changes nothing that it was handed and gives what JSON holds."""
        kept = copy.deepcopy(before)
        got = sessions.observe(before, given, now)
        check("before is not changed at %g" % (now - T), before == kept, before)
        again = json.loads(json.dumps(got, allow_nan=False))
        check("the result comes back from JSON as it was at %g" % (now - T), again == got, got)
        return again

    def one(got):
        return got["sessions"].get("a") or {}

    def repository(name, owner="h/team"):
        return REPOSITORY + owner + "/" + name, name

    SPECS, API, WEB, SECRET, NOTES = "/w/orchard-specs", "/w/bookstore-api/src", "/w/bookstore-web", "/w/secret", "/w/notes"
    APP, LIB = "/w/orchard-app", "/w/orchard-lib"  # the project's code, where it lies with another owner than its specs
    CLAUDE = "/home/ana/.claude"
    MEMORY = CLAUDE + "/projects/orchard/memory"

    class Days:
        """Session a in rounds of 5 seconds, listed in the specs repository. What look would give goes through observe, and
        its state through JSON. git is asked in each round, and its answer is there in the next one."""

        def __init__(self, drawn=SPECS, **more):
            self.now, self.state, self.runs, self.changed, self.git, self.more = T, {}, [], [], True, more
            self.disk = {SPECS: repository("orchard-specs"), API: repository("bookstore-api"), API + "/x": repository("bookstore-api"), WEB: repository("bookstore-web"),
                         SECRET: repository("secret", "h/client"), APP: repository("orchard-app", "h/code"), LIB: repository("orchard-lib", "h/code"), NOTES: ("folder " + NOTES, "notes"),
                         "/w": ("folder /w", "w"), "/home/ana": ("folder /home/ana", ""), "/s/Orchard": repository("orchard-specs"), "/s/Lantern": repository("lantern-specs", "h/ana")}
            self.disk.update({MEMORY: ("own " + repository("dotfiles", "h/ana")[0], "dotfiles"), CLAUDE: ("own " + repository("dotfiles", "h/ana")[0], "dotfiles")})
            self.places, self.drawn, self.gone = {}, None, set()
            self.draw(drawn)
            self.go(2)

        def draw(self, folder, ago=0):
            self.drawn = folder and [float(int(self.now - ago)), folder]

        def change(self, folder, times=1, ago=-2.0):
            self.changed += [(self.now - ago, folder)] * times

        def start(self, command="/implement", project=orchard, ago=0.0, **more):
            self.runs.append(record(command, float(int(self.now - ago)), epic, project, **more))
            return self.runs[-1]

        def go(self, rounds=1, seconds=5, took=0.0, **more):
            """took: how long after the changes the runs were read."""
            for _ in range(rounds):
                self.now += seconds
                several = sorted(change for change in self.changed if self.now - 7200 < change[0])
                given = dict({"runs": {"a": self.runs}, "changes": {"a": [[at for at, _ in several], [folder for _, folder in several]]}, "places": copy.deepcopy(self.places),
                              "gone": set(self.gone), "open": {"a": [[run["command"][1:], run["started"]] for run in self.runs]}, "runs_read": [self.now, self.now + took]}, **more)
                if self.drawn:
                    given["drawn"] = {"a": self.drawn}
                self.state = step(self.state, seen(agent(**dict({"cwd": SPECS}, **self.more)), **given), self.now)
                for folder in {self.more.get("cwd", SPECS), *(run["specs"] for run in self.runs), *(folder for _, folder in several), *([self.drawn[1]] if self.drawn else [])} if self.git else ():
                    held = self.places.get(folder)
                    self.gone.discard(folder)
                    if folder in self.disk:
                        self.places[folder] = [self.now, self.now, *self.disk[folder]]
                    else:
                        self.gone.add(folder)
                        if held:
                            held[0] = self.now
            return self.repo

        def leave(self, seconds=5, **more):
            """The session is closed: it is not in the list, and its process is gone."""
            self.go(1, seconds, **dict({"agents": [], "alive": set(), "ends": {"a": self.now + seconds - 1}}, **more))

        @property
        def repo(self):
            return one(self.state).get("repo")

        @property
        def here(self):
            return one(self.state)["here"]

    day = Days()
    check("no run, no project: none that others may read, and the folder's for its person", (day.repo, day.here) == ("", "orchard-specs"), one(day.state))
    day.change(API, 2)
    day.change(WEB)
    check("where most was changed", (day.go(2), day.here) == ("", "bookstore-api"), day.here)
    day.change(WEB, 3)
    check("the name stays while another one has not 3 changes more", (day.go(2), day.here) == ("", "bookstore-api"), day.here)
    day.change(WEB)
    check("and goes to the one that has", (day.go(2), day.here) == ("", "bookstore-web"), day.here)
    day.change(API, 15)
    check("of more changes", (day.go(2), day.here) == ("", "bookstore-api"), day.here)
    day.change(WEB, 16)
    check("it takes a quarter more: 21 to 17", (day.go(2), day.here) == ("", "bookstore-api"), day.here)
    day.change(WEB)
    check("22 to 17", (day.go(2), day.here) == ("", "bookstore-web"), day.here)
    day = Days()
    day.change(API, 2, ago=-2)
    day.change(WEB, 2, ago=-3)
    check("as many at first: the later one", (day.go(2), day.here) == ("", "bookstore-web"), day.here)
    day.change(NOTES, 9)
    check("a folder in no repository does not count beside one", (day.go(2), day.here) == ("", "bookstore-web"), day.here)
    day.now += 3590
    day.go()
    check("for an hour", day.here == "orchard-specs", day.here)
    day.change(NOTES)
    check("nor where the session stands in one", (day.go(2), day.here) == ("", "orchard-specs"), day.here)
    day.draw("/w")
    check("but where it stands in none", (day.go(2), day.here) == ("", "notes"), day.here)
    day.change("/home/ana", 5)
    check("the home folder has no name to send", (day.go(2), day.here) == ("", ""), day.here)
    day.changed.clear()
    check("and with no change the folder itself", (day.go(2), day.here) == ("", "w"), day.here)
    day = Days(drawn=WEB)
    check("the folder that was drawn, which follows a cd", day.here == "bookstore-web", day.here)
    day.go(1, 3590)
    check("for an hour too", day.here == "bookstore-web", day.here)
    day.go(1, 20)
    check("then that of the list", day.here == "orchard-specs", day.here)
    day = Days(drawn=WEB, started=T + 2)
    check("one that was drawn for the process before says nothing", day.here == "orchard-specs", day.here)
    day.changed += [(day.now + 100, WEB)]
    check("nor does a change that is still to come", (day.go(2), day.here) == ("", "orchard-specs"), day.here)

    # what others may read: the run's
    day = Days()
    day.change(SECRET, 50)
    day.go(2)
    day.start()
    day.go(2)
    check("a run that has changed nothing: the session's folder, and nothing from before it", day.repo == "orchard-specs" and day.here == "secret", (day.repo, day.here))
    day.change(API)
    day.change(API + "/x")
    day.change(WEB)
    check("then where it changes most, several folders of one repository together", day.go(2) == "bookstore-api", day.repo)
    day.change(WEB, 4)
    check("which can become another one", day.go(2) == "bookstore-web", day.repo)
    held = day.runs.pop()
    day.go(2)
    day.change(SECRET, 99)
    day.draw(SECRET)
    check("over: what is done beside it changes nothing", (day.go(3), day.here) == ("bookstore-web", "secret"), (day.repo, day.here))
    day.go(1, 9000)
    check("nor does time", day.repo == "bookstore-web", day.repo)
    del day.disk[WEB], day.places[WEB]
    day.disk[WEB] = repository("secret")
    check("nor another repository in the same folder", day.go(3) == "bookstore-web", day.repo)
    day.start("/fix")
    day.go(2)
    check("the next run begins anew", day.repo == "", day.repo)
    day.draw(SPECS)
    check("with the folder in which it was drawn first", day.go(2) == "orchard-specs", day.repo)

    # its end is seen only at the next reading
    for name, changed in (("one that changed something", True), ("one that changed nothing", False)):
        day = Days()
        day.start()
        day.go(2)
        if changed:
            day.change(API)
            day.go(2)
        day.runs.clear()
        day.change(SECRET, 9, ago=-1)
        day.draw(SECRET, ago=-1)
        check("what was changed right after the end of %s is not its own" % name, day.go(3) == ("bookstore-api" if changed else "orchard-specs"), day.repo)
    day = Days()
    day.start()
    day.go(2)
    day.change(API)
    day.go()
    day.runs.clear()
    check("its last change counts, though git says only after its end where that was", day.go(2) == "bookstore-api", day.repo)
    day = Days()
    day.change(SECRET, 3, ago=-3.2)
    day.start(ago=-3.9)
    check("nor is what was changed in the second in which it began", day.go(3) == "orchard-specs", day.repo)

    day = Days()
    day.start()
    day.go(2)
    day.change(SECRET, ago=-5.2)
    day.go()
    day.runs.clear()
    check("nor what is changed after that reading began, of which the next one has to say whose it is", day.go(2) == "orchard-specs", day.repo)
    day = Days()
    day.start()
    day.go(2)
    day.change(SECRET, ago=-5.2)
    day.go(1, 5, 0.3)
    check("nor what is changed while it is made, and nobody knows whether that was its first change", day.go(3) == "", day.repo)
    day = Days(drawn=WEB)
    day.start()
    day.go(2)
    day.runs.clear()
    day.draw(SPECS, ago=-2)
    check("a run that had none has none when it is over", day.go(3) == "", day.repo)
    day = Days()
    day.change(SECRET, ago=3)
    day.runs.append(record("/design", T, epic, orchard))  # its record could not be read until now
    check("a run that is seen late, and something was changed in it", day.go(3) == "", day.repo)

    # one run inside another
    for name, outer in (("that had changed something", True), ("that had not", False)):
        day = Days()
        day.start()
        day.go(2)
        if outer:
            day.change(API)
            day.go(2)
        day.start("/fix", lantern)
        day.go(2)
        day.change(SECRET, 20)
        day.draw(SECRET)
        check("an inner run of another project, in an outer one %s: its own" % name, day.go(2) == "secret" and one(day.state)["project"] == lantern, day.repo)
        day.runs.pop()
        got = [day.go() for _ in range(4)]
        check("the outer one again: nothing of the inner one's", got == ["bookstore-api" if outer else "orchard-specs"] * 4 and one(day.state)["project"] == orchard, got)
        day.change(WEB, 4)
        check("and it goes on where it was", day.go(2) == "bookstore-web", day.repo)
    day = Days()
    day.start()
    day.go(2)
    day.start("/fix", lantern)
    day.change(SECRET, 20, ago=-3)
    day.runs.pop()
    day.start("/fix", lantern)
    day.go(1)
    day.change(SECRET, 20, ago=-1)
    day.runs.pop()
    check("changed between the inner one's end and the next reading: whose is not known, so the outer one has none", day.go(3) == "", day.repo)
    day.change(API)
    check("until its own next change", day.go(2) == "bookstore-api", day.repo)

    # to another project and back
    day = Days()
    for project, folder, name in ((orchard, API, "bookstore-api"), (lantern, SECRET, "secret"), (orchard, WEB, "bookstore-web")):
        day.start(project=project)
        day.go(2)
        check("a new run, and nothing of the one before", day.repo == ("orchard-specs" if project is orchard else "") and one(day.state)["project"] == project, day.repo)
        day.change(folder)
        check("a session that goes from project to project: %s" % name, day.go(2) == name, day.repo)
        day.runs.clear()
        day.go(2)
    day = Days()
    day.start()
    day.change(API, ago=-3)
    day.go(2)
    day.runs.clear()
    day.go(2)
    day.runs.append(record("/fix", day.now, epic, None, specs="/s/Orchard"))
    day.change(WEB, 9, ago=-3)
    check("a new run whose folder is not read yet: that of the run whose project it still is", day.go(2) == "bookstore-api" and one(day.state)["command"]["name"] == "implement", day.repo)
    day.runs[0]["project"] = orchard
    check("then its own", day.go() == "bookstore-web" and one(day.state)["command"]["name"] == "fix", day.repo)
    day.runs.append(record("/fix", day.now, epic, None, specs="/s/other"))
    check("one without a project: none", day.go(2) == "" and one(day.state)["project"] is None, day.repo)

    # the reporter was not there all the time
    for name, before, gap, wanted in (("a minute ago, with nothing changed since", 0, 60, ""), ("with changes", 3, 60, "")):
        day = Days()
        day.start()
        day.change(SECRET, before, ago=-20)  # by an inner run, that nobody saw
        day.state = {}
        day.go(1, gap)
        check("the first reading of a run that began %s" % name, day.go(2) == wanted, day.repo)
        day.change(API)
        check("and its next change", day.go(2) == "bookstore-api", day.repo)
    for gap, wanted in ((15, "bookstore-web"), (16, "bookstore-api"), (9000, "bookstore-api")):
        day = Days()
        day.start()
        day.go(2)
        day.change(API)
        day.go(2)
        day.change(WEB, 9, ago=-10)
        day.draw(WEB, ago=-10)
        day.go(1, gap)
        check("%d seconds without a reading" % gap, day.go(2) == wanted, day.repo)
    for name, inner in (("one that changed nothing before", False), ("the inner one of two", True)):
        day = Days()
        day.start()
        day.go(2)
        if inner:
            day.start("/fix", lantern)
            day.go(2)
        day.change(SECRET, 3, ago=-20)
        day.go(1, 60)
        check("changed while nobody read: whose is not known, so %s has none" % name, day.go(2) == "", day.repo)
        if inner:
            day.runs.pop()
            check("but the outer one is not in doubt", day.go(2) == "orchard-specs", day.repo)
    day = Days()
    day.start()
    day.go(2)
    day.change(API)
    day.go(1, 5, agents=None)
    check("a list that cannot be read takes nothing away", day.go(2, 5, agents=None) == "bookstore-api", day.repo)

    # the folder of a run that changes nothing
    day = Days(drawn=WEB)
    day.start(ago=-1)
    check("drawn before the run began, and another one than the list's: nobody knows where it began", day.go(3) == "", day.repo)
    day.draw(API)
    check("the next one that is drawn says it", day.go(3) == "bookstore-api", day.repo)
    check("and it stays, however long nothing is drawn", day.go(1, 29) == "bookstore-api" and [day.go(1, 15) for _ in range(300)][-1] == "bookstore-api", day.repo)
    day.draw(WEB)
    check("a cd is for its person alone, also into a repository of the same owner", [day.go() for _ in range(3)] == ["bookstore-api"] * 3 and day.here == "bookstore-web", (day.repo, day.here))
    day = Days(drawn=None)
    day.start()
    check("without a status line that of the list", day.go(2) == "orchard-specs", day.repo)
    day = Days()
    day.git, day.places = False, {}
    day.start()
    check("git has not answered: none", day.go(3) == "", day.repo)

    # what a folder was before the run, and what it is no more
    day = Days()
    day.disk[WEB] = repository("secret")
    day.change(WEB)
    day.go(2)
    day.git = False
    day.go(2)
    day.disk[WEB] = repository("bookstore-web")
    day.start()
    day.go(2)
    day.change(WEB)
    check("what the folder was before the run began is not said of it", day.go(3) == "", day.repo)
    day.git = True
    check("but what it is now", day.go(2) == "bookstore-web", day.repo)
    day = Days()
    day.start()
    day.disk["/w/tree"] = repository("bookstore-api")
    day.go(2)
    day.change("/w/tree")
    day.go(2)
    del day.disk["/w/tree"]
    day.go(30)
    day.change("/w/tree", 2)
    day.change(WEB, 2, ago=1)
    check("a folder that is gone keeps the name it had in the run", day.go(3) == "bookstore-api" and one(day.state)["work"][0]["repos"][repository("bookstore-api")[0]][1] == 3, day.repo)
    day.change("/w/unknown", 9)
    check("one that was never looked up counts for nothing", day.go(3) == "bookstore-api" and "/w/unknown" in one(day.state)["work"][0]["waiting"], day.repo)
    day.go(13)
    check("and is waited for a minute", one(day.state)["work"][0]["waiting"] == {}, one(day.state)["work"])
    day = Days()
    day.start()
    day.go(2)
    day.change(NOTES, 9)
    check("what a command notes in a mere folder counts for nothing", day.go(2) == "orchard-specs", day.repo)
    day.change(API)
    check("beside a repository too", day.go(2) == "bookstore-api", day.repo)
    day = Days()
    day.start()
    day.go(2)
    day.change(MEMORY, 5)
    check("a file below Claude Code's own folder counts for nothing, though it is in git", (day.go(2), day.here) == ("orchard-specs", "orchard-specs"), (day.repo, day.here))
    day.change(APP)
    check("and is no first change", (day.go(2), day.here) == ("orchard-app", "orchard-app"), (day.repo, day.here))
    day = Days(drawn=CLAUDE, cwd=CLAUDE)
    check("save for a session that stands there", day.here == "dotfiles", day.here)
    day.change(NOTES)
    day.go(2)
    check("in a repository like any other", day.here == "dotfiles", day.here)
    day.start()
    day.draw(CLAUDE, ago=-2)
    day.go(2)
    day.change(MEMORY)
    day.change(NOTES, 9)
    check("where a command can work", (day.go(2), day.here) == ("dotfiles", "dotfiles"), (day.repo, day.here))
    PLUGIN = CLAUDE + "/plugins/marketplaces/tools"
    day.disk[PLUGIN] = ("own " + repository("tools", "h/ana")[0], "tools")
    day.change(PLUGIN, 30)
    check("but only in the repository in which it began", (day.go(2), day.here) == ("dotfiles", "tools"), (day.repo, day.here))
    day = Days(drawn=CLAUDE, cwd=CLAUDE)
    day.disk[PLUGIN] = ("own " + repository("tools", "h/ana")[0], "tools")
    day.start()
    day.draw(CLAUDE, ago=-2)
    day.go(2)
    day.change(PLUGIN)
    day.go(2)
    day.change(APP)
    check("so another one there is no first change", day.go(2) == "orchard-app", day.repo)
    day = Days()
    day.start()
    day.go(2)
    day.draw(CLAUDE)
    day.go(2)
    day.change(MEMORY)
    check("for others it goes by where the command began", (day.go(2), day.here) == ("orchard-specs", "dotfiles"), (day.repo, day.here))
    day = Days(drawn="/home/ana")
    day.start()
    day.draw("/home/ana", ago=-2)
    check("the home folder has no name to send", day.go(3) == "", day.repo)

    # several agents that write alike, and the end of a short command
    for command, folders in (("/implement", (API, WEB, APP, SPECS)), ("/design", (API, WEB, SPECS))):
        for seed in range(5):
            rng, day = random.Random(seed), Days()
            day.disk[APP] = repository("orchard-app")
            day.start(command)
            day.go(2)
            names = [(day.go(), day.here) for _ in range(360) if [day.change(rng.choice(folders), ago=-rng.randrange(1, 5)) for _ in range(rng.randrange(3))] is not None]
            jumps = [sum(one != other for one, other in zip(row, row[1:])) for row in zip(*names[3:])]
            check("agents of %s that write alike, %d: the name hardly moves in 30 minutes" % (command, seed), max(jumps) <= 4, jumps)
    day = Days()
    day.start("/fix")
    day.go(2)
    day.change(SPECS, 4)
    day.go(2)
    day.change(APP)
    check("a short fix, which notes more in its specs than it changes: the code", day.go(2) == "orchard-app", day.repo)
    day.change(SPECS, 9)
    day.go()
    day.runs.clear()
    check("also at its end", day.go(3) == "orchard-app", day.repo)
    day = Days(drawn=None, cwd=SECRET)
    day.start()
    day.go(2)
    day.change(SPECS)
    check("one that has changed its specs alone", day.go(2) == "orchard-specs", day.repo)
    day = Days()
    day.start("/design")
    day.go(2)
    day.change(API, 2)
    day.go(2)
    day.change(SPECS, 5)
    check("a command of specs goes by the most changes, its specs among them", day.go(2) == "orchard-specs", day.repo)
    day = Days()
    day.start(specs="/s/Orchard")
    day.go(2, **copies(Orchard=orchard))
    day.change(API)
    check("before the specs folder holds another repository", day.go(2, **copies(Orchard=orchard)) == "bookstore-api", day.repo)
    check("and after", day.go(**copies(Orchard=lantern)) == "" and day.go(3, **copies(Orchard=lantern)) == "", day.repo)

    # which repositories are of the run's family
    day = Days()
    day.start()
    day.go(2)
    day.change(API, 2)
    day.go(2)
    day.change(SECRET, 50)  # broken off, and nothing says so
    day.draw(SECRET)
    check("a command that was broken off, and private work in another owner's repository: the one before", (day.go(3), day.here) == ("bookstore-api", "secret"), (day.repo, day.here))
    day.change(WEB, 5)
    check("one more of the owner of its specs goes out", day.go(2) == "bookstore-web", day.repo)
    day.runs.clear()
    check("and when it is over too", day.go(3) == "bookstore-web", day.repo)
    day = Days()
    day.start()
    day.go(2)
    day.change(NOTES)
    day.go(2)
    day.change(APP)
    check("specs with one owner and code with another: from the first change on", day.go(2) == "orchard-app", day.repo)
    day.change(LIB, 4)
    check("with a second repository of that owner", day.go(2) == "orchard-lib", day.repo)
    day.change(SECRET, 9)
    check("and none of a third", day.go(2) == "orchard-lib", day.repo)
    day.change(API, 7)
    check("but the specs' owner's", day.go(2) == "bookstore-api", day.repo)
    day = Days()
    day.start()
    day.go(2)
    day.change(SPECS)
    check("a command that writes code, and notes something in its specs first", day.go(2) == "orchard-specs", day.repo)
    day.change(APP, 2)
    check("does not hide the code of another owner", day.go(2) == "orchard-app", day.repo)
    day.change(SECRET, 9)
    check("nor lets one of a third out", day.go(2) == "orchard-app", day.repo)
    for name, first, wanted in (("that had changed its specs", SPECS, "orchard-specs"), ("that had changed nothing", None, "")):
        day = Days()
        day.start("/design")
        day.go(2)
        if first:
            day.change(first)
            day.go(2)
        day.change(SECRET, 9)  # broken off
        check("a command that writes its specs alone, %s, and private work after it: nothing of that" % name, (day.go(3), day.here) == (wanted, "secret"), (day.repo, day.here))
        day.change(API, 9)
        check("but what has the owner of the specs, for the command %s" % name, day.go(2) == "bookstore-api", day.repo)
    for command in ("/ready", "/prompt", "/scan", "/one-that-is-new"):
        day = Days()
        day.start(command)
        day.go(2)
        day.change(APP)
        check("%s is not in the list of those that write elsewhere" % command, day.go(3) == "", day.repo)
    day = Days()
    day.start()
    day.go(2)
    day.start("/design", lantern)
    day.go(2)
    day.change(SECRET, 3)
    check("an inner command of specs in one of code: nothing", day.go(2) == "" and one(day.state)["command"]["name"] == "design", day.repo)
    day.runs.pop()
    day.go(2)
    day.change(APP)
    check("and the outer one's code goes out", day.go(2) == "orchard-app", day.repo)
    day = Days()
    day.start("/design")
    day.go(2)
    day.start("/fix", lantern)
    day.go(2)
    day.change(APP)
    check("an inner command of code in one of specs: its code", day.go(2) == "orchard-app" and one(day.state)["command"]["name"] == "fix", day.repo)
    day.runs.pop()
    day.go(2)
    day.change(APP, 5)
    check("which is not the outer one's", day.go(3) == "", day.repo)
    day = Days()
    day.places, day.git = {}, False
    day.start()
    day.go(2)
    day.change(SPECS)
    day.go(1, places={SPECS: [day.now, day.now, *repository("orchard-specs")]})
    check("nobody knows yet which repository is the specs', so none is the first other one", one(day.state)["work"][0]["first"] is None and day.repo == "", one(day.state)["work"])
    day.git = True
    day.go(2)
    day.change(APP, 2)
    check("then it is known", day.go(2) == "orchard-app", day.repo)
    day = Days()
    del day.disk["/s/Orchard"]
    day.start()
    day.go(2)
    day.change(APP)
    day.go(20)
    day.change(APP)
    check("it is never known: nothing", day.go(3) == "", day.repo)

    plugins = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    if os.path.isdir(os.path.join(plugins, "dev-workflows", "commands")):  # in the repository, and not in an installed plugin
        found = set()
        for plugin in os.listdir(plugins):
            folder = os.path.join(plugins, plugin, "commands")
            for file in os.listdir(folder) if os.path.isdir(folder) else ():
                with open(os.path.join(folder, file), encoding="utf-8") as fh:
                    if re.search("finish-code-branch|finish-and-handoff|architecture-promotion", fh.read()):
                        found.add(file[:-len(".md")])
        check("the commands that write elsewhere are those that say so", found - {"docs-profile"} | {"docs-audit"} == WRITES, sorted(found ^ WRITES))

    # two clients in one group of an agency, and where the session stands
    day = Days()
    day.disk.update({"/w/a": repository("api", "gitlab.example/agency/client-a"), "/w/b": repository("app", "gitlab.example/agency/client-b"), "/w/a2": repository("web", "gitlab.example/agency/client-a"),
                     "/s/Orchard": repository("specs", "gitlab.example/agency/client-a")})
    day.start()
    day.go(2)
    day.change("/w/a")
    day.go(2)
    day.change("/w/b", 9)
    check("gitlab.example/agency/client-b/app is no kin of gitlab.example/agency/client-a/api", day.go(2) == "api", day.repo)
    day.change("/w/a2", 4)
    check("but one beside it is", day.go(2) == "web", day.repo)
    LANTERN = "/home/ana/clients/lantern"
    for command in ("/implement", "/design"):
        for name, stands, wanted in (("in the specs", SPECS, "orchard-specs"), ("in no repository", "/w", "w"), ("in a client's repository", SECRET, "")):
            day = Days(drawn=stands)
            day.disk[LANTERN] = ("folder " + LANTERN, "lantern")
            day.start(command)
            day.draw(stands, ago=-2)
            check("%s, begun %s" % (command, name), day.go(3) == wanted, day.repo)
            day.draw(LANTERN)  # broken off
            check("%s, begun %s: a cd into a folder in no repository is not followed" % (command, name), day.go(4) == wanted, day.repo)
            day.runs.clear()
            check("%s, begun %s: nor when it is over" % (command, name), day.go(3) == wanted, day.repo)
    for name, late in (("is seen late", True), ("has its folder drawn late", False)):
        day = Days(drawn=WEB)
        day.disk[LANTERN] = ("folder " + LANTERN, "lantern")
        day.start(ago=40 if late else 0)
        day.go(2 if late else 14)
        day.draw(LANTERN)
        check("a command that %s: nobody knows where it began" % name, day.go(3) == "", day.repo)
    day = Days(drawn=WEB, cwd="/w")
    day.start()
    day.go(14)
    day.draw(None)
    check("nor by the list alone, a minute after it began", day.go(3) == "", day.repo)
    for name, folder, drawn in (("drawn", LANTERN, LANTERN), ("of the list", "/w", None)):
        day = Days(drawn=WEB, cwd="/w")
        day.disk[LANTERN] = ("folder " + LANTERN, "lantern")
        day.start()
        day.go(2)
        day.change(LANTERN)
        day.go(2)
        day.git = False  # what it said of these folders in the first minute stands
        day.go(12)
        day.draw(drawn)
        check("whatever git has said of the folder %s before" % name, day.go(3) == "", day.repo)
    day = Days(drawn="/w")
    day.start()
    day.draw("/w", ago=-2)
    day.git, day.places = False, {}
    day.go(14)
    day.git = True
    check("and what git says of it later than that", day.go(3) == "", day.repo)

    day = Days()
    day.start()
    day.go(2)
    day.change(API, ago=-2)
    day.change(APP, 9, ago=-3)
    check("the first change is the first by its time, not the most", day.go(2) == "bookstore-api", day.repo)
    day = Days()
    day.git = False
    day.start()
    day.go(2)
    day.change("/w/never", ago=-2)
    day.change(APP, 9, ago=-3)
    day.git = True
    check("one whose place is not known yet is waited for", day.go(3) == "orchard-specs" and one(day.state)["work"][0]["early"][0][1] == "/w/never", day.repo)
    check("and where nobody can say it, there is no first one", day.go(15) == "" and one(day.state)["work"][0]["first"] == "", day.repo)
    day.change(API)
    check("then the specs' owner's alone go out", day.go(2) == "bookstore-api", day.repo)

    for name, folder, listed in (("where the session was started", None, SECRET), ("where it stands", SECRET, SPECS)):
        day = Days(drawn=folder, cwd=listed)
        day.start()
        day.draw(folder, ago=-2)
        check("a command typed in a client's repository, %s: nothing" % name, (day.go(4), day.here) == ("", "secret"), (day.repo, day.here))
        day.change(APP)
        check("until the first change, %s" % name, day.go(2) == "orchard-app", day.repo)
    day = Days(drawn="/w/of-a-client")
    day.disk["/w/of-a-client"] = ("folder /w/of-a-client", "of-a-client")
    day.start()
    day.draw("/w/of-a-client", ago=-2)
    check("a folder in no repository: the last part of its path", day.go(4) == "of-a-client", day.repo)
    day = Days(drawn=API)
    day.start()
    day.draw(API, ago=-2)
    day.disk.pop("/s/Orchard")
    check("the specs folder cannot be looked up: nobody knows whose the session's folder is", day.go(4) == "", day.repo)

    local, other = (REPOSITORY + "/w/local/.git", "local"), (REPOSITORY + "/w/other/.git", "other")
    for name, place, more, wanted, then in (
            ("one without an origin", local, other, "local", "local"),
            ("one at the same owner's name on another host", repository("orchard-app", "g/team"), repository("tools", "g/team"), "orchard-app", "tools"),
            ("one right below its host, which names no owner", repository("solo", "h"), repository("solo-2", "h"), "solo", "solo"),
            ("one of another customer of AWS", repository("app", "git-codecommit.eu-west-1.amazonaws.com/v1/repos"), repository("secret", "git-codecommit.eu-west-1.amazonaws.com/v1/repos"), "app", "app"),
            ("one of another customer of Azure, over SSH", repository("app", "ssh.dev.azure.com/v3/acme/x"), repository("secret", "ssh.dev.azure.com/v3/client/x"), "app", "app"),
            ("one of another customer of Azure, over https", repository("app", "dev.azure.com/acme/x/_git"), repository("secret", "dev.azure.com/client/x/_git"), "app", "app"),
            ("one of the same project at Azure", repository("app", "ssh.dev.azure.com/v3/acme/x"), repository("lib", "ssh.dev.azure.com/v3/acme/x"), "app", "lib")):
        day = Days()
        day.disk.update({"/w/1": place, "/w/2": more})
        day.start()
        day.go(2)
        day.change("/w/1")
        check("the first change in %s" % name, day.go(2) == wanted, day.repo)
        day.change("/w/2", 5)
        check("the next one in another like it: %s" % name, day.go(2) == then, day.repo)
        day = Days()
        day.disk.update({"/w/1": place, "/w/2": more})
        day.start()
        day.go(2)
        day.change(API)
        day.change("/w/1", 9, ago=-3)
        check("not the first change, and %s" % name, day.go(2) == "bookstore-api", day.repo)
    for key, owner in (("github.com/acme/shop", "github.com/acme"), ("gitlab.example/agency/client-a/api", "gitlab.example/agency/client-a"), ("h:8443/acme/shop", "h:8443/acme"), ("h/shop", None), ("h", None),
                       ("/w/acme/shop/.git", None), ("ssh.dev.azure.com/v3/acme/x/shop", "ssh.dev.azure.com/v3/acme/x"), ("dev.azure.com/acme/x/_git/shop", "dev.azure.com/acme/x/_git"), ("h/scm/acme/shop", "h/scm/acme"),
                       ("git-codecommit.eu-west-1.amazonaws.com/v1/repos/shop", None), ("h/scm/shop", None), ("h/p/shop", None), ("h/repos/shop", None), ("h/v3/shop", None), ("h/git/shop", None),
                       ("h/git/scm/shop", None), ("homeserver/srv/git/shop", "homeserver/srv/git")):
        check("the owner of %s" % key, _owner(REPOSITORY + key) == owner, _owner(REPOSITORY + key))
    check("a folder and nothing have none", _owner("folder /w/acme/shop") is None and _owner("") is None and _owner(None) is None)

    # a session that is closed with its command open, and resumed
    def left(hours, command="/implement", **more):
        """Closed after a first change in the code, and back after so many hours in another process."""
        day = Days()
        day.start(command)
        day.go(2)
        day.change(APP)
        day.go(2)
        day.leave(**more)
        for _ in range(3):
            day.go(1, 5, agents=[])
        day.go(1, hours * 3600, agents=[])
        day.go(1, 5, agents=[])
        day.changed.clear()
        day.places = {}
        day.more = {"started": day.now + 1}
        return day

    for hours in (0, 1, 30):
        day = left(hours)
        check("closed: what is known of its open run is kept beside the sessions", day.state["sessions"] == {} and list(day.state["parted"]) == ["a"], day.state["parted"])
        check("resumed after %d hours: the name it had" % hours, day.go(3) == "orchard-app" and day.state["parted"] == {}, day.repo)
        day.change(LIB, 9)
        check("and its first change, %d hours later" % hours, day.go(2) == "orchard-lib", day.repo)
    day = left(1)
    day.runs.clear()
    day.go(1, 5, agents=[])
    check("until the run's record is gone", day.state["parted"] == {}, day.state["parted"])
    day = left(1)
    day.go(1, 5, agents=[], open={})
    check("where nobody looked it stays", list(day.state["parted"]) == ["a"], day.state["parted"])
    for name, more in (("", {}), (", and the list cannot be read at first", {"agents": None})):
        day = left(1, booted=T + 20, **more)
        check("also where the machine was started anew" + name, day.go(3) == "orchard-app", day.repo)
    def unchanged(hours):
        """Closed when its command had changed nothing yet, and back after so many hours in another process."""
        day = Days()
        day.start()
        day.go(2)
        day.leave()
        day.go(3, 5, agents=[])
        day.go(1, hours * 3600, agents=[])
        day.go(1, 5, agents=[])
        day.more = {"started": day.now + 1}
        return day

    for hours in (0, 30):
        day = unchanged(hours)
        day.go(2)
        day.change(SECRET, 3)
        check("closed with nothing changed, and resumed after %d hours for private work: nothing of that" % hours, (day.go(3), day.here) == ("", "secret"), (day.repo, day.here))
        day.change(API)
        check("but what has the owner of its specs, after %d hours" % hours, day.go(2) == "bookstore-api", day.repo)
    for name, folder, wanted in (("is not touched by that", NOTES, "orchard-app"), ("and changed something meanwhile may have made its first change", SECRET, "")):
        day = Days()
        day.start()
        day.go(2)
        for _ in range(20):
            day.go(1, 5, agents=[])  # its process lives
        check("missing from the list for over a minute", day.state["sessions"] == {} and list(day.state["parted"]) == ["a"], day.state["parted"])
        day.change(folder, ago=20)
        day.go(2)
        day.change(APP)
        check("a session that stayed open %s" % name, day.go(2) == wanted, day.repo)
    day = unchanged(1)
    day.start("/fix", ago=-2)
    day.change(APP, ago=-4)
    check("a command that begins in the first round of a resumed session is seen from its beginning", day.go(3) == "orchard-app" and one(day.state)["command"]["name"] == "fix", day.repo)
    day = Days()
    day.start()
    day.go(2)
    day.change(SECRET, ago=-4)
    day.leave()
    day.go(3, 5, agents=[])
    day.more = {"started": day.now + 1}
    day.go(2)
    day.change(SECRET, 3)
    check("a change right before the end that no reading saw may have been the first", day.go(3) == "", day.repo)

    # the same where no reading saw the session gone: then its process tells it
    def unseen(hours=0, blind=0, **more):
        """Open when it was last read, with nothing changed yet. Then so many hours with no reporter, and rounds in which the list could not be read."""
        day = Days()
        day.start()
        day.go(2)
        day.now += hours * 3600
        if hours:
            day.places = {}
        day.go(blind, 5, agents=None, alive=set())
        day.more = more
        return day

    other, away = {"started": T + 20}, {"started": T + 30 * 3600 + 11}
    for name, make, given in (("between two readings", lambda: unseen(**other), {}), ("between two readings, which its process id alone tells", lambda: unseen(pid=11), {}),
                              ("while the list could not be read", lambda: unseen(blind=3, **other), {}), ("while the reporter was away for a day", lambda: unseen(30, **away), {}),
                              ("after the machine was switched off with the session open", lambda: unseen(30, **away), {"booted": T + 30 * 3600}),
                              ("after that, and the list cannot be read at first", lambda: unseen(30, 2, **away), {"booted": T + 30 * 3600})):
        for when, rounds in (("later", 2), ("before it is read", 0)):
            day = make()
            day.go(rounds, **given)
            day.change(SECRET, 3)
            check("resumed %s, for private work %s: nothing of that" % (name, when), (day.go(3, **given), day.here) == ("", "secret"), (day.repo, day.here))
            day.change(API)
            check("but what has the owner of its specs, resumed %s, %s" % (name, when), day.go(2, **given) == "bookstore-api", day.repo)
    day = unseen()
    day.change(SECRET, 3)
    check("resumed for private work while the list cannot be read", day.go(3, agents=None, alive=set()) == "", day.repo)
    day.more = other
    check("and when it can be read again", (day.go(2), day.here) == ("", "secret"), (day.repo, day.here))
    for name, hours in (("the reporter alone was started anew", 0.1), ("the reporter alone was away for a day", 30), ("nothing but the list was missing", 0)):
        day = unseen(hours)
        day.go(3, **({} if hours else {"agents": None}))
        day.change(APP)
        check("%s: the first change is still to come" % name, day.go(2) == "orchard-app", day.repo)
        day.places = {}
        day.now += hours * 3600
        day.go()
        day.change(LIB, 9)
        check("%s: and stays known" % name, day.go(3) == "orchard-lib", day.repo)
    day = Days()
    day.start()
    day.go(2)
    day.change(APP)
    day.go(2)
    day.runs.clear()
    day.go(2)
    day.leave(open={})
    check("of a run that is over nothing is kept", day.state["parted"] == {}, day.state["parted"])
    several = {"s%02d" % i: {"at": T + i, "process": [10, T], "work": [], "followed": [T, T], "newest": None} for i in range(60)}
    day = Days()
    day.start()
    day.go(2)
    day.state["parted"] = copy.deepcopy(several)
    for one_ in day.state["parted"].values():
        one_["work"] = copy.deepcopy(one(day.state)["work"])
    day.now += 3600
    day.leave(open={})
    check("the 50 latest", sorted(day.state["parted"]) == ["a"] + ["s%02d" % i for i in range(11, 60)], sorted(day.state["parted"]))

    day = Days(drawn=WEB)
    day.disk["/w/tree"] = repository("bookstore-api")
    day.draw("/w/tree")
    check("the folder that was drawn", (day.go(2), day.here) == ("", "bookstore-api"), day.here)
    del day.disk["/w/tree"]
    check("it is gone: that of the list", (day.go(2), day.here) == ("", "orchard-specs"), day.here)
    day.draw("/w/never")
    day.go()
    check("one that was never there too", (day.go(), day.here) == ("", "orchard-specs"), day.here)

    # the family after a restart, and where the file of changes does not reach back to the run's beginning
    def begun(*before):
        """A run in its second minute, which has changed the code first, after these changes."""
        day = Days()
        for folder in before:
            day.change(folder, ago=0.5)
        day.start()
        day.go(2)
        day.change(APP)
        day.go(2)
        day.draw(None)
        return day

    for gap in (5, 60, 9000):
        day = begun()
        day.go(1, gap)
        check("the first change is kept, %d seconds later" % gap, day.go(2) == "orchard-app", day.repo)
        day.change(LIB, 9)
        check("with its owner", day.go(2) == "orchard-lib", day.repo)
    day = begun()
    day.state, day.places = {}, {}
    day.go(2)
    day.change(APP, 2)
    check("the state is lost: nobody knows the first change", day.go(2) == "", day.repo)
    day.change(API, 5)
    check("but the owner of the specs", day.go(2) == "bookstore-api", day.repo)
    for folder, wanted in ((LIB, ""), (NOTES, "orchard-app")):
        day = Days()
        day.start()
        day.go(2)
        day.change(folder, 3, ago=-20)
        day.go(1, 40)
        day.change(APP, 2)
        check("not read for a while, in which something was changed in %s" % folder, day.go(3) == wanted, day.repo)
    for many, wanted in ((999, "orchard-app"), (1000, "")):
        day = Days()
        day.start()
        day.go(2)
        day.start("/fix", lantern, ago=-10)
        day.change(NOTES, many, ago=-15)
        day.go(1, 40)
        day.runs.pop()
        day.go(2)
        day.change(APP)
        check("not read for a while, and %d changes in the file, in which the hook keeps the last 1000 at least" % many, day.go(3) == wanted, day.repo)
    day = Days()
    day.start()
    day.go(2)
    day.start("/fix", lantern)
    day.go(2)
    day.change(SECRET, 3, ago=-20)
    day.runs.pop()
    day.go(1, 60)
    day.change(SECRET, 3)
    check("not read for a while, in which an inner command ended: nobody knows whose the first change was", day.go(3) == "", day.repo)
    day = Days()
    day.start()
    day.go(1, 5, 0.3)
    day.change(API, ago=-5.2)
    day.change(SECRET, ago=-5.25)
    day.go(1, 5, 0.3)
    day.go(1, 5, 0.3)
    day.change(SECRET, 9)
    check("a first change while the runs were read: nobody knows either", day.go(3) == "", day.repo)
    day = Days()
    day.start()
    day.change(SECRET, ago=-5.2)
    day.go(2, 5, 0.3)
    day.change(SECRET, 9)
    check("nor by a second one there", day.go(3) == "", day.repo)
    day = Days()
    day.start()
    day.go(2)
    day.state = {}
    day.go(2)
    day.change(APP)
    check("a run whose beginning nobody saw, and no change in the file: there may have been one before the hook noted any", day.go(3) == "", day.repo)
    day = Days()
    day.state = {}
    day.go(1, agents=[])
    day.start(ago=-2)
    day.change(APP, ago=-4)
    check("a session that starts with its command is seen from its beginning", day.go(3) == "orchard-app", day.repo)
    day = Days()
    day.start()
    day.git = False
    day.go(2)
    day.change(APP)
    day.go()
    day.go(1, 600, places={"/s/Orchard": [day.now, day.now, *repository("orchard-specs")], APP: [day.now + 600, day.now + 600, *repository("orchard-app", "h/code")]})
    check("what git says long after the change, in the round of a wakening: the folder can hold another one by then", day.repo == "" and not one(day.state)["work"][0]["repos"], one(day.state)["work"])

    day = Days()
    day.start()
    day.go(2)
    day.change(API, ago=-3.2)
    day.start("/fix", lantern, ago=-3.9)
    day.go(4)
    day.runs.pop()
    day.go(2)
    day.change(SECRET, 3)
    check("what was changed in the second in which an inner command began may have been the first change", day.go(3) == "", day.repo)

    # at random: what others read is only ever where the run itself has changed something, or where it was drawn, and of its family
    for seed in range(40):
        rng = random.Random(seed)
        day, mine, firsts, stood, names, drawn = Days(), {}, {}, {}, 0, (None, SPECS)
        for _ in range(100):
            begin, length = day.now, rng.choice((5, 5, 5, 5, 20, 40, 600))
            for at in sorted(begin + rng.random() * (length + 0.3) for _ in range(rng.randrange(5))):  # the records are read a moment after the round began
                day.now, what = at, rng.random()
                if what < 0.15 and len(day.runs) < 3:
                    day.start(rng.choice(("/design", "/fix", "/implement", "/ready")), rng.choice((orchard, lantern)))
                    day.runs[-1]["started"] = float(int(at))
                    if len({(run["command"], run["started"]) for run in day.runs}) < len(day.runs):
                        day.runs.pop()
                elif what < 0.3:
                    day.runs = [run for run in day.runs if at - run["started"] <= UNSEEN_SECONDS or rng.random() < 0.5]
                else:  # the newest run's, or else the person's own; in a run that was broken off both, which nobody can tell apart
                    run = max(day.runs, key=lambda run: (run["started"], run["command"]), default=None)
                    own = run and day.disk[run["specs"]][0]
                    run = run and (run["command"][1:], run["started"])
                    names += 1
                    if rng.random() < 0.2:  # the specs of one of the two projects
                        folder = rng.choice(("/s/Orchard", "/s/Lantern"))
                        day.change(folder, ago=0)
                        if run and run[0] in WRITES and at >= run[1] + 1 and day.disk[folder][0] != own:
                            firsts.setdefault(run, day.disk[folder][0])
                        continue
                    name = "/r/%s%d" % ("in-a-run" if run else "secret", names)
                    day.disk[name] = repository(name, rng.choice(("h/team", "h/ana", "h/code", "h/client"))) if rng.random() < 0.8 else ("folder " + name, name)
                    mine.setdefault(run, {})[name] = day.disk[name][0]
                    if rng.random() < 0.1:
                        day.change(MEMORY, ago=0)
                    if what < 0.45:
                        day.draw(name)
                        drawn = run, name
                    else:
                        day.change(name, rng.randrange(1, 4), ago=0)
                        if run and run[0] in WRITES and at >= run[1] + 1 and day.disk[name][0].startswith(REPOSITORY):
                            firsts.setdefault(run, day.disk[name][0])
            stood.setdefault(*drawn)  # of two drawings between two readings the last one is read
            day.now = begin
            if rng.random() < 0.05:
                day.state = {}
            if rng.random() < 0.05:  # closed, and resumed later
                day.leave(length, runs_read=[begin + length, begin + length + 0.3])
                day.more = {"started": day.now + 1}
                continue
            repo, command = day.go(1, length, 0.3), one(day.state)["command"]
            if repo:
                run = command["name"], command["started"]
                key = mine.get(run, {}).get(repo) or {"orchard-specs": repository(repo)[0], "lantern-specs": repository(repo, "h/ana")[0]}.get(repo, "?")
                specs = "h/team" if one(day.state)["project"] == orchard else "h/ana"
                family = key == firsts.get(run) or _owner(key) in (specs, _owner(firsts.get(run)))
                if key == "?" or not family and (key.startswith(REPOSITORY) or repo != stood.get(run)):
                    check("at random, %d: %s is not of the run, or not of its family" % (seed, repo), False, (command, key, firsts.get(run)))
                    break

    # a state file of the version before, and a damaged one
    day = Days()
    day.start()
    day.go(2)
    day.change(API)
    day.go(2)
    for field in LATER:
        del day.state["sessions"]["a"][field]
    check("what the version before kept is no fault: none until the next change", day.go(2) == "" and one(day.state)["command"]["name"] == "implement", one(day.state))
    day.change(WEB)
    check("which counts", day.go(2) == "bookstore-web", day.repo)
    good = one(day.state)["work"][0]
    for bad in (None, 3, {}, [3], [{}], [dict(good, repos=3)], [dict(good, repos={"x": ["x", 1]})], [dict(good, repos={"x": [3, 1, T]})], [dict(good, waiting={"/x": [1]})],
                [dict(good, begun=["/x"])], [dict(good, begun=["/x", 3, None])], [dict(good, stands=3)], [dict(good, name=None)], [dict(good, started="x")],
                [dict(good, specs=3)], [dict(good, specs=["/s"])], [dict(good, first=3)], [dict(good, early=3)], [dict(good, early=[["x", "/x", True]])], [dict(good, early=[[T, "/x"]])]):
        damaged = copy.deepcopy(day.state)
        damaged["sessions"]["a"]["work"] = bad
        check("damaged work is a fresh start: %.60r" % (bad,), sessions.observe(damaged, seen(agent()), day.now + 5) == step({}, seen(agent()), day.now + 5))
    for bad in (None, 3, {"a": 3}, {"a": {"at": T}}, {"a": {"at": "x", "process": [10, T], "work": [good], "followed": None, "newest": None}},
                {"a": {"at": T, "process": [10, T], "work": [3], "followed": None, "newest": None}}, {"a": {"at": T, "work": [good], "followed": None, "newest": None}}):
        check("and so is what was kept of a closed one: %.60r" % (bad,), sessions.observe(dict(day.state, parted=bad), seen(agent()), day.now + 5) == step({}, seen(agent()), day.now + 5))
    day = Days()
    day.start()
    for bad in (3, None, [], {"a": 3}, {"a": [1, 2, 3]}):
        for what in ("places", "drawn"):
            day.go(**{what: bad})
    check("what look gives damaged is passed over", day.go(2) == "orchard-specs", day.repo)

    for line in failed[:40]:
        print("FAIL " + line[:600])
    print("watchbill_repos selftest: %d/%d passed" % (ran[0] - len(failed), ran[0]))
    return 1 if failed else 0


def main(argv):
    if argv != ["--selftest"]:
        print("usage: watchbill_repos.py --selftest", file=sys.stderr)
        return 2
    return selftest()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
