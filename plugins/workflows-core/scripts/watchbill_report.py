#!/usr/bin/env python3
"""watchbill_report.py — what one Watchbill server is told: the report of contract/report.ts in shipwright-watchbill.

  watchbill_report.py --selftest

The reporter's other scripts load it by path. Here it is decided which of a machine's sessions, and what of them, each
server gets. It is the judgment alone: it reads no file and no clock, starts nothing, and changes nothing it was handed.

  build(...)                  the report for one server, or None where that server must get nothing
  remember(told, report, now) what the server has, once it accepted that report: build needs it the next time
  changed(before, report)     whether a report is worth sending at once
  refused(report)             why a report must not be sent, or None: the net behind build, which build never asks

A server that receives `everything` is the person's own: all sessions, with machine, place, details and reasons. One
that receives `work` is a team's. It gets the sessions whose project names its address in project.yml, and of them what
the table *What is sent to whom* (docs/what-is-sent.md there) promises for a team. What a team gets is put together
from named fields, in _shared and _identity; the rest is added for `everything` alone. So a field that is new in any of
the arguments reaches no team by itself.

Where it is in doubt whether a session is a team's, it is left out. Two sessions can hold different copies of one
project.yml, from two clones or from two times. So a session goes to a team only where its copy was read later
(project_at) than each copy of the same repository that does not name the server: one that names none or another, one
with another id, and one without project.yml. What is one repository is told by its address, and by the ids, `was`
among them, where a copy has no address. Copies read at the same time that contradict each other are a doubt, and so is a
time that is not known. A project without project.yml (`addr:`) is never a team's.

build takes:
  observed   what watchbill_sessions.observe returns. Nothing is told while blind_since is set or no list was read yet
  machine    what watchbill_machine.machine() gives, or None
  load       what its Load.value() gives, or None, with sessionsMemoryBytes beside it where that is known
  statuses   {session id: the snapshot of the status line}: {"at", "input", "branch", "added", "removed", "account",
             "plan", "route", "shipwright", "usage": [{"name", "percent", "resets_at", "note"}]}. One from before the
             session's present process counts as missing
  server     the server, as watchbill_store.servers() gives it: {"address", "key", "receives"}
  reporter   {"id", "seq", "version"}, and "bye": True in the last report of a reporter that ends
  git_name   the person's name in git, or None
  now        the time
  servers    all connected servers, in that form: a person's own server is told which of them get a project
  told       what remember gave last for this server, None at first

What a team's server knows is not to be seen in observed. So the caller keeps `told` for each server's address, beside
observed in its state file, and sets it to remember(told, report, now) once the server has accepted that report: not
when it is built, nor when it is sent, and not for None. So `told` is what the server has:

  {"sessions": [id], "ended": [id], "empty_since": float|None}   the ids in the last report that it accepted; when it
                                                                 accepted the first one without a session, else None

With it a session that ended or left its project goes from the team's wall. While the server has a session and none is
left, a report without sessions is built, for as long as the server is away and after a restart of the reporter too; then
for QUIET_SECONDS after the first such report was accepted; then None. An end is told to a team where the server has heard
of the session, and where the session's last project was still the team's: not of one that went to another project while
the server was away, nor of one whose reports never came there. observed holds an end for ten minutes. A server that is
away for longer learns from the empty report that the session is gone, and not how it ended.

What cannot be sent is left out field by field. A field that the format requires takes the object with it, and no other
session. Text goes on one line, without control characters, and is cut to the 200 characters that a server keeps. Where
the report is larger than a server takes, the largest details go first. The one thing that depends on the system is the
time zone, in which a person reads `Usage limit until 21:00`.

--selftest exits 0 when every case passes and 1 otherwise. It holds each report it makes against the contract's schema,
a copy of which stands in fixtures/ with where it is from. Python standard library only, 3.9 on, Linux and macOS.
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import re
import sys
import time
from datetime import datetime, timezone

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
VERSION = 1  # the contract's v that this program writes: every change of the contract is a new one

# the contract's limits
MOST_SESSIONS, MOST_PROJECTS, MOST_ENDS, MOST_LISTED, MOST_SERVERS = 200, 100, 500, 20, 3
MOST_ADDRESS = 300
MOST_BYTES = 1024 * 1024  # of a report
MOST_COUNT = 2 ** 53 - 1  # what a server's language can count exactly
MOST_AMOUNT = 10 ** 12
MOST_PLACE = 99
ID_RE = re.compile(r"[!-~]{1,300}")
TIME_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})(?:\.[0-9]{1,3})?Z")
PRIVATE = "addr:"  # how the id of a project without project.yml begins

MOST_TEXT = 200      # what a server keeps of a text or a name; the contract lets more through
QUIET_SECONDS = 600  # how long a team's server is told that no session is left
DAY = 86400
LAST_TIME = 253402300799  # the end of the year 9999

BREAK_RE = re.compile(r"[\t\n\v\f\r\x85\u2028\u2029]+")
CONTROL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f\ud800-\udfff\ufeff]")  # halves of a character too, and U+FEFF, a blank to a browser

KINDS = ("interactive", "background")
STATES = ("working", "needs-you", "done", "stopped")
LIMIT = "rate_limit"
# the error words of Claude Code's StopFailure hook; any other is an Error
FAILURES = dict({word: "Error from the API" for word in ("server_error", "invalid_request", "model_not_found", "max_output_tokens",
                                                         "billing_error", "account_on_hold")},
                **{word: "Needs a new sign-in" for word in ("authentication_failed", "oauth_org_not_allowed", "cloud_credential_error")})
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
LIMITS = (("five_hour", "5h"), ("seven_day", "7d"), ("spend_limit", "spend"))  # named as the status line names them

# what moves all the time while a session works: no reason to send a report before its minute is over
RUNNING = ("tokensIn", "tokensOut", "contextPercent", "costUsd", "limits", "runningMs")


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


store = _load("watchbill_store")
sessions = _load("watchbill_sessions")


# ==== what may be sent ====

def _dict(value):
    return value if isinstance(value, dict) else {}


def _list(value):
    return value if isinstance(value, list) else []


def _kept(fields):
    """The fields that hold something."""
    return {name: value for name, value in fields.items() if value not in (None, "", [], {})}


def _text(value):
    """The text on one line, as a server keeps it; "" for what is no text."""
    if not isinstance(value, str):
        return ""
    return CONTROL_RE.sub("", BREAK_RE.sub(" ", value)).strip()[:MOST_TEXT].rstrip()


def _address(value):
    """The address, or None where it is too long: one that is cut leads somewhere else."""
    if not isinstance(value, str) or len(value) > MOST_ADDRESS or CONTROL_RE.search(value):
        return None
    return value.strip()


def _id(value):
    return value if isinstance(value, str) and ID_RE.fullmatch(value) and value not in (".", "..") else None


def _between(value, low, high):
    """Whether it is a number from low to high. NaN is not one, and any size of number can be asked about."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and low <= value <= high


def _number(value, most=MOST_COUNT):
    return value if _between(value, 0, most) else None


def _count(value):
    return int(value) if _between(value, 0, MOST_COUNT) else None


def _percent(value):
    """More than all, as what was spent of a limit can be, counts as all."""
    return min(value, 100) if _between(value, 0, MOST_COUNT) else None


def _flag(value):
    return value if isinstance(value, bool) else None


def _time(value):
    """The time as the contract writes it, or None."""
    if not _between(value, 0, LAST_TIME):
        return None
    return datetime.fromtimestamp(int(value), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ==== what everybody in a project may know ====

def _identity(project):
    """The project as a team may know it, or None where its id or name cannot be sent."""
    ident, name = _id(project.get("id")), _text(project.get("name"))
    if not ident or not name:
        return None
    return _kept({"id": ident, "name": name, "key": _id(project.get("key")),
                  "approval": "admin" if project.get("approval") == "admin" else None})


def _named(session):
    """(the place that opens the session's name, or None; what its person typed after it, or the whole of a name without one)."""
    name = session.get("name")
    if session.get("typed") is not True or not isinstance(name, str):
        return None, ""
    place, rest = sessions.split_name(name)
    if place and max(place["screen"], place["desktop"]) > MOST_PLACE:
        place = None
    return place and dict(place, order=_text(place["order"])), _text(rest)


def _command(session):
    command = _dict(session.get("command"))
    name, started, ended = _text(command.get("name")), _time(command.get("started")), _time(command.get("ended"))
    if not name or started is None or _flag(command.get("works")) is None:
        return None
    if ended is None and command.get("ended") is not None:
        return None  # without its end it would seem to run
    return _kept({"name": name, "works": command["works"], "startedAt": started, "endedAt": ended})


def _shared(session, project):
    """What everybody in the project may know of the session, named field by field; None where a field that every session
    needs cannot be sent. project: the id, or None."""
    seen = session.get("listed_from")
    found = {"id": _id(session.get("id")), "kind": session.get("kind"), "state": session.get("state"),
             "since": _time(session.get("since")) or _time(seen), "startedAt": _time(session.get("started")) or _time(seen)}
    if None in found.values() or found["kind"] not in KINDS or found["state"] not in STATES:
        return None
    command, unit = _command(session), _dict(session.get("unit"))
    key, title = _id(unit.get("key")), _text(unit.get("title"))
    summary = _named(session)[1]
    if not summary and command and key and title:
        summary = _text("%s, %s" % (command["name"], title))  # never Claude's title, and never a reason
    found["summary"] = summary
    found.update(_kept({"project": project, "epic": _kept({"key": key, "title": title}) if key else None, "command": command}))
    return found


# ==== what its person alone may know ====

def _snapshot(value, session):
    """The snapshot, or an empty one where it is damaged or from before the session's present process."""
    value, started = _dict(value), session.get("started")
    at = value.get("at")
    if not _between(at, 0, LAST_TIME) or _between(started, at + 1, LAST_TIME):  # the time of a snapshot is in whole seconds
        return {}
    return value


def _spent(limit):
    """What was spent of a spend limit, as the status line writes it."""
    used, most = (_number(limit.get(name), MOST_AMOUNT) for name in ("used_usd", "limit_usd"))
    return "" if used is None or most is None else ("$%.2f / $%.2f %s" % (used, most, _text(limit.get("period")))).strip()


def _limits(snapshot, now):
    """[(name, percent, when it starts again or None, note)]. One that has started again since is left out: what was used
    of it then says nothing of now."""
    rates, found = _dict(_dict(snapshot.get("input")).get("rate_limits")), {}
    given = [(name, _dict(rates.get(key)), "used_percentage") for key, name in LIMITS]
    given += [(_text(_dict(usage).get("name")), _dict(usage), "percent") for usage in _list(snapshot.get("usage"))]
    for name, limit, field in given:
        percent, resets = _percent(limit.get(field)), limit.get("resets_at")
        if name and percent is not None and name not in found:  # a window of the input is there again in the plan usage
            found[name] = (name, percent, resets if _between(resets, 0, LAST_TIME) else None, _text(limit.get("note")) or _spent(limit))
    return [limit for limit in found.values() if limit[2] is None or limit[2] > now]


def _clock(at, now):
    """The time of day where the person is, with the day where it is not within a day."""
    local = time.localtime(at)
    hour = "%02d:%02d" % (local.tm_hour, local.tm_min)
    return hour if at - now < DAY else "%d %s, %s" % (local.tm_mday, MONTHS[local.tm_mon - 1], hour)


def _reason(session, limits, now):
    """Why it waits for its person or has stopped. It can tell of a person's limits, so it stands in no other field."""
    if session.get("state") == "needs-you":
        return _text(session.get("reason"))
    failure = session.get("failure")
    if session.get("state") != "stopped" or not isinstance(failure, str):
        return ""
    if failure != LIMIT:
        return FAILURES.get(failure, "Error")
    resets = [at for _, percent, at, _ in limits if percent >= 100 and at is not None]
    return "Usage limit until " + _clock(max(resets), now) if resets else "Usage limit"


def _details(session, snapshot, limits):
    """All that the status line shows, as far as the contract knows it."""
    given = _dict(snapshot.get("input"))

    def of(part, name):
        return _dict(given.get(part)).get(name)

    typed = session.get("typed") is True
    return _kept({
        "folder": _text(session.get("folder")) or _text(of("workspace", "current_dir")),
        "addedFolders": [folder for folder in map(_text, _list(of("workspace", "added_dirs"))) if folder][:MOST_LISTED],
        "branch": _text(snapshot.get("branch")),
        "worktree": _text(of("workspace", "git_worktree")),
        "linesAdded": _count(of("cost", "total_lines_added")),
        "linesRemoved": _count(of("cost", "total_lines_removed")),
        "uncommittedAdded": _count(snapshot.get("added")),
        "uncommittedRemoved": _count(snapshot.get("removed")),
        "contextPercent": _percent(of("context_window", "used_percentage")),
        "contextWindow": _count(of("context_window", "context_window_size")),
        "tokensIn": _count(of("context_window", "total_input_tokens")),
        "tokensOut": _count(of("context_window", "total_output_tokens")),
        "costUsd": _number(of("cost", "total_cost_usd"), MOST_AMOUNT),
        "model": _text(of("model", "display_name")),
        "effort": _text(of("effort", "level")),
        "thinking": _flag(of("thinking", "enabled")),
        "agent": _text(of("agent", "name")),
        "account": _text(snapshot.get("account")) or _text(snapshot.get("route")),  # as the status line draws it
        "plan": _text(snapshot.get("plan")),
        "limits": [_kept({"name": name, "percent": percent, "resetsAt": _time(at), "note": note})
                   for name, percent, at, note in limits[:MOST_LISTED]],
        "claudeVersion": _text(given.get("version")),
        "shipwrightVersion": _text(snapshot.get("shipwright")),
        "name": _text(session.get("name")) if typed else "",
        "title": "" if typed else _text(session.get("title")),
        "runningMs": _count(of("cost", "total_duration_ms")),
    })


def _private(session, snapshot, now):
    limits = _limits(snapshot, now)
    return _kept({"reason": _reason(session, limits, now), "place": _named(session)[0], "details": _details(session, snapshot, limits)})


def _machine(machine, load):
    """The machine with its load, each part left out where a field that it needs cannot be sent."""
    machine, load, box = _dict(machine), _dict(load), _dict(_dict(machine).get("container"))
    found = {"name": _text(machine.get("name")), "os": _text(machine.get("os")), "arch": _text(machine.get("arch")),
             "cores": _count(machine.get("cores")), "memoryBytes": _number(machine.get("memoryBytes"))}
    if len(_kept(found)) < len(found):
        return None
    name = _text(box.get("name"))
    if name:
        found["container"] = _kept({"name": name, "version": _text(box.get("version")), "mode": _text(box.get("mode")),
                                    "cpus": _number(box.get("cpus"), MOST_AMOUNT), "memoryBytes": _number(box.get("memoryBytes"))})
    parts = {name: _percent(load.get(name)) for name in ("cpu", "memory", "disk")}
    if None not in parts.values() and load.get("seenFrom") in ("host", "vm"):
        found["load"] = _kept(dict(parts, seenFrom=load["seenFrom"], sessionsMemoryBytes=_number(load.get("sessionsMemoryBytes"))))
    return found


# ==== whose a session is ====

def _read_at(holder, unknown):
    """When the copy of project.yml that a session or an end holds was read; where that cannot be told, what is given for it."""
    return holder.get("project_at") if _between(holder.get("project_at"), 0, LAST_TIME) else unknown


def _repository(project):
    """(the address of the project's repository or "", the ids it goes by or went by)"""
    address = project.get("address")
    return address if isinstance(address, str) else "", frozenset(filter(None, (_id(project.get("id")), _id(project.get("was")))))


def _one_repository(one, other):
    return one[0] == other[0] if one[0] and other[0] else bool(one[1] & other[1])


def _of_team(several, copies, address):
    """Those of the sessions or ends whose project names the server of this address. copies: all that hold a copy of a
    project, each of which can count against one. The module's docstring has the rule."""
    address = store.address_form(address)
    if address is None:
        return []  # else it would be that of every project that names no server

    def names_it(project):
        ident = _id(project.get("id"))
        return bool(ident) and not ident.startswith(PRIVATE) and store.address_form(project.get("server")) == address

    against = {}  # the repository: when a copy that does not name the server was read last
    for holder in copies:
        project = _dict(holder.get("project"))
        if project and not names_it(project):
            where = _repository(project)
            against[where] = max(_read_at(holder, float("inf")), against.get(where, 0))
    found = []
    for holder in several:
        project, read = _dict(holder.get("project")), _read_at(holder, 0)
        if names_it(project):
            where = _repository(project)
            if all(read > at for other, at in against.items() if _one_repository(where, other)):
                found.append(holder)
    return found


def _reached(several, copies, servers):
    """[(the address of a server, the ids of the projects that it gets, or None where it gets all)]"""
    return [(server["address"], None if server["receives"] == "everything" else {s["project"]["id"] for s in _of_team(several, copies, server["address"])})
            for server in servers if _address(server["address"])]


def _told(value):
    """What remember gave, or as of a server that has heard of nothing where it is damaged."""
    value = _dict(value)
    since = value.get("empty_since")
    return {"sessions": [sid for sid in _list(value.get("sessions")) if _id(sid)], "ended": [sid for sid in _list(value.get("ended")) if _id(sid)],
            "empty_since": since if _between(since, 0, LAST_TIME) else None}


def remember(told, report, now):
    """What the server has, now that it accepted this report: see the module's docstring."""
    since = _told(told)["empty_since"]
    return {"sessions": [s["id"] for s in report["sessions"]], "ended": [e["id"] for e in report["ended"]],
            "empty_since": None if report["sessions"] else now if since is None else since}


# ==== the report ====

def _heard(session):
    """When the session was heard from last: its state began, or it was busy."""
    times = [at for at in (session.get("since"), session.get("busy_at")) if _between(at, 0, LAST_TIME)]
    return max(times, default=0), _text(session.get("id"))


def _ends(ends):
    """The last of these ends, as they are sent."""
    found = []
    for end in ends:
        sid, at = _id(end.get("id")), _time(end.get("at"))
        if sid and at and end.get("how") in ("closed", "crashed"):
            found.append({"id": sid, "how": end["how"], "at": at})
    return sorted(found, key=lambda end: (end["at"], end["id"]))[-MOST_ENDS:]


def _shrink(report):
    """Takes the largest details away until a server takes the report, so that one odd session does not cost the others."""
    size = len(json.dumps(report))
    sizes = sorted(((len(json.dumps(s["details"])), i) for i, s in enumerate(report["sessions"]) if "details" in s), reverse=True)
    for length, i in sizes:
        if size <= MOST_BYTES:
            break
        del report["sessions"][i]["details"]
        size -= length


def build(observed, machine, load, statuses, server, reporter, git_name, now, *, servers, told):
    """The report for the one server, or None where it must get nothing. The module's docstring says what each argument is."""
    observed = _dict(observed)
    if observed.get("blind_since") is not None or observed.get("read_at") is None:
        return None
    everything = server.get("receives") == "everything"  # whatever else it says, it gets what a team gets
    running = [session for session in _dict(observed.get("sessions")).values() if isinstance(session, dict)]
    shown = [session for session in running if session.get("shown") is True]
    ends = [end for end in _list(observed.get("ended")) if isinstance(end, dict)]
    copies, told, reached = running + ends, _told(told), []
    if everything:
        reached = _reached(shown, copies, servers)
    else:
        known = set(told["sessions"] + told["ended"])
        shown = _of_team(shown, copies, server.get("address"))
        ends = [end for end in _of_team(ends, copies, server.get("address")) if _id(end.get("id")) in known]

    entries, projects = [], {}  # projects: {id: (what makes this copy the newest, the project)}
    for session in sorted(shown, key=_heard, reverse=True):
        if len(entries) == MOST_SESSIONS:
            break
        held = _dict(session.get("project"))
        project = _identity(held)
        if project and project["id"] not in projects and len(projects) == MOST_PROJECTS:
            project = None
        if project is None and not everything:
            continue
        entry = _shared(session, project and project["id"])
        if entry is None:
            continue
        if everything:
            entry.update(_private(session, _snapshot(_dict(statuses).get(session["id"]), session), now))
        entries.append(entry)
        read = _read_at(session, 0), entry["startedAt"], entry["id"]  # a steady choice between two read at the same time
        if project and (project["id"] not in projects or read > projects[project["id"]][0]):
            if everything:
                where = [address for address, ids in reached if ids is None or project["id"] in ids]
                project.update(_kept({"was": _id(held.get("was")), "address": _address(held.get("address")), "servers": where[:MOST_SERVERS]}))
            projects[project["id"]] = (read, project)

    ended = _ends(ends)
    if not (everything or entries or ended or told["sessions"]):
        if told["empty_since"] is None or now - told["empty_since"] > QUIET_SECONDS:
            return None
    report = {
        "v": VERSION,
        "reporter": _kept({"id": reporter["id"], "seq": reporter["seq"], "version": _text(reporter["version"]),
                           "scope": "everything" if everything else "work", "bye": True if reporter.get("bye") is True else None}),
        "projects": [projects[ident][1] for ident in sorted(projects)],
        "sessions": sorted(entries, key=lambda s: (s["startedAt"], s["id"])),  # a steady order: changed compares them
        "ended": ended,
    }
    report.update(_kept({"gitName": _text(git_name)}))
    if everything:
        report.update(_kept({"machine": _machine(machine, load)}))
        _shrink(report)
    return report


def _steady(report):
    """The report without what moves all the time."""
    found = dict(report, reporter={name: value for name, value in report["reporter"].items() if name != "seq"})
    if "machine" in report:
        found["machine"] = {name: value for name, value in report["machine"].items() if name != "load"}
    found["sessions"] = [dict(session, details={name: value for name, value in session.get("details", {}).items() if name not in RUNNING})
                         for session in report["sessions"]]
    return found


def changed(before, report):
    """Whether the report says more than the one before it that is worth sending at once: not for the load, or for what runs
    along with the work (RUNNING), alone. None before it: yes."""
    return before is None or _steady(before) != _steady(report)


# ==== the net ====

# all that a team may get. build does not use it: what it puts in by mistake is found here
TEAM = {"v": {}, "reporter": {"id": {}, "seq": {}, "version": {}, "scope": {}, "bye": {}}, "gitName": {},
        "projects": {"id": {}, "name": {}, "key": {}, "approval": {}},
        "sessions": {"id": {}, "kind": {}, "state": {}, "since": {}, "startedAt": {}, "summary": {}, "project": {},
                     "epic": {"key": {}, "title": {}}, "command": {"name": {}, "works": {}, "startedAt": {}, "endedAt": {}}},
        "ended": {"id": {}, "how": {}, "at": {}}}


def _beyond(value, allowed, at=""):
    """The path of the first field that is not allowed, or None."""
    if isinstance(value, list):
        found = (_beyond(item, allowed, "%s[%d]" % (at, i)) for i, item in enumerate(value))
        return next((path for path in found if path), None)
    for name, inside in _dict(value).items():
        path = "%s.%s" % (at, name) if at else str(name)
        found = _beyond(inside, allowed[name], path) if name in allowed else path
        if found:
            return found
    return None


def _real(value):
    """Whether it is a time there is, in the contract's form."""
    parts = TIME_RE.fullmatch(value) if isinstance(value, str) else None
    try:
        return bool(parts) and bool(datetime(*map(int, parts.groups())))
    except ValueError:
        return False


def _names(report):
    """(path, name) of each name that must not be blank."""
    machine = report.get("machine", {})
    for path, holder in (("machine", machine), ("machine.container", machine.get("container", {}))):
        if holder:
            yield path + ".name", holder["name"]
    for i, project in enumerate(report["projects"]):
        yield "projects[%d].name" % i, project["name"]
    for i, session in enumerate(report["sessions"]):
        if "command" in session:
            yield "sessions[%d].command.name" % i, session["command"]["name"]


def _times(report):
    """(path, time) of each time."""
    for i, session in enumerate(report["sessions"]):
        command, limits = session.get("command", {}), session.get("details", {}).get("limits", [])
        places = [("", session, "since"), ("", session, "startedAt"), (".command", command, "startedAt"), (".command", command, "endedAt")]
        places += [(".details.limits[%d]" % n, limit, "resetsAt") for n, limit in enumerate(limits)]
        for path, holder, name in places:
            if name in holder:
                yield "sessions[%d]%s.%s" % (i, path, name), holder[name]
    for i, end in enumerate(report["ended"]):
        yield "ended[%d].at" % i, end["at"]


def refused(report):
    """Why a report of build's must not be sent: the first rule between fields (docs/api.md there) that it breaks, without
    what the report holds; None where it may be. One that is refused is a fault of build's. The schema is not asked here."""
    scope = report["reporter"]["scope"]
    work = scope != "everything"
    if scope not in ("everything", "work"):
        return "reporter.scope is neither everything nor work"
    beyond = _beyond(report, TEAM) if work else None
    if beyond:
        return beyond + " is not for a team"
    listed = [project["id"] for project in report["projects"]]
    for i, ident in enumerate(listed):
        if work and ident.startswith(PRIVATE):
            return "projects[%d].id is that of a project without project.yml, which is not for a team" % i
    for i, session in enumerate(report["sessions"]):
        if "project" not in session:
            if work:
                return "sessions[%d].project is missing, which is not for a team" % i
        elif session["project"] not in listed:
            return "sessions[%d].project is not in projects" % i
    for path, name in _names(report):
        if not _text(name):
            return path + " is blank"
    for path, at in _times(report):
        if not _real(at):
            return path + " is a time that does not exist"
    try:
        size = len(json.dumps(report, allow_nan=False))
    except ValueError:
        return "the report holds a number that is none"
    return "the report is larger than 1 MiB" if size > MOST_BYTES else None


# ==== selftest ====

KEYWORDS = frozenset(("$schema", "$ref", "$defs", "title", "description", "type", "const", "anyOf", "required", "properties",
                      "additionalProperties", "items", "maxItems", "minLength", "maxLength", "minimum", "maximum", "pattern"))


def _is(kind, value):
    if kind in ("number", "integer"):
        return isinstance(value, int if kind == "integer" else (int, float)) and not isinstance(value, bool)
    return isinstance(value, {"object": dict, "array": list, "string": str, "boolean": bool}[kind])


def _misfit(schema, value, root, at="report"):
    """Where the value does not fit the schema, or None. It knows the parts of JSON Schema that the contract uses and raises
    at any other, so that none is passed over."""
    if set(schema) - KEYWORDS:
        raise ValueError("unknown parts of the schema: %s" % sorted(set(schema) - KEYWORDS))
    if "$ref" in schema:
        target = root
        for name in schema["$ref"][2:].split("/"):
            target = target[name]
        return _misfit(target, value, root, at)
    if "anyOf" in schema:
        return None if any(_misfit(one, value, root, at) is None for one in schema["anyOf"]) else at + " is none of its kinds"
    if "type" in schema and not _is(schema["type"], value):
        return "%s is no %s" % (at, schema["type"])
    if "const" in schema and value != schema["const"]:
        return at + " is another value"
    if isinstance(value, str):
        if not schema.get("minLength", 0) <= len(value) <= schema.get("maxLength", len(value)):
            return at + " is too short or too long"
        if "pattern" in schema and not re.fullmatch(schema["pattern"], value):
            return at + " does not fit its pattern"
    if _is("number", value) and not schema.get("minimum", value) <= value <= schema.get("maximum", value):
        return at + " is out of range"
    if isinstance(value, list):
        if len(value) > schema.get("maxItems", len(value)):
            return at + " has too many entries"
        found = (_misfit(schema["items"], item, root, "%s[%d]" % (at, i)) for i, item in enumerate(value))
        return next((one for one in found if one), None)
    if isinstance(value, dict):
        if schema["additionalProperties"] is not False:
            raise ValueError("%s is open" % at)
        for name in schema.get("required", ()):
            if name not in value:
                return "%s.%s is missing" % (at, name)
        for name, inside in value.items():
            if name not in schema["properties"]:
                return "%s.%s is unknown" % (at, name)
            found = _misfit(schema["properties"][name], inside, root, at + "." + name)
            if found:
                return found
    return None


def selftest():
    failed, ran = [], [0]

    def check(name, ok, said=""):
        ran[0] += 1
        if not ok:
            failed.append("%s: %r" % (name, said))

    with open(os.path.join(HERE, "fixtures", "watchbill-report.schema.json"), "rb") as fh:
        data = fh.read()
    with open(os.path.join(HERE, "fixtures", "watchbill-report.schema.source.json"), encoding="utf-8") as fh:
        source = json.load(fh)
    schema = json.loads(data.decode("utf-8"))
    check("the schema is the copy that its note names", hashlib.sha256(data).hexdigest() == source["sha256"], source)
    check("and of the version that is written here", schema["$defs"]["Report"]["properties"]["v"]["const"] == VERSION)

    T = 1798800000.0  # 2027-01-01T10:40:00Z
    OWN, TEAM, OTHER = "https://home.example.com", "https://watch.example.com", "https://MARK-board.example.com"
    own, team, other = ({"address": a, "key": "MARK-wbk", "receives": r} for a, r in ((OWN, "everything"), (TEAM, "work"), (store.address_form(OTHER), "work")))
    servers = [own, team, other]
    reporter = {"id": "4c1a8f3e-92d7-4b05-bc6e-27a0f5d1983b", "seq": 7, "version": "1.213.0"}
    machine = {"name": "MARK-workstation", "os": "MARK-openSUSE", "arch": "MARK-x86_64", "cores": 4242, "memoryBytes": 42420001,
               "container": {"name": "MARK-lantern-48213", "version": "MARK-0.11.0", "mode": "MARK-restricted", "cpus": 42.42, "memoryBytes": 42420002}}
    load = {"cpu": 42.421, "memory": 42.422, "disk": 42.423, "seenFrom": "host", "sessionsMemoryBytes": 42420003}
    orchard = {"id": "p-orchard", "name": "Orchard", "key": "wbp_orchard", "approval": "admin", "address": "MARK-git.example.com/team/orchard-specs",
               "was": "addr:MARK-orchard", "server": TEAM}
    bookstore = {"id": "p-bookstore", "name": "Bookstore MARK", "key": "MARK-wbp", "address": "MARK-git.example.com/team/bookstore-specs", "server": OTHER}
    lantern = {"id": "addr:MARK-lantern", "name": "Lantern MARK", "address": "MARK-git.example.com/ana/lantern-specs"}
    unit = {"key": "ORCH-010-02", "title": "Export of reading lists"}

    def command(**more):
        return dict({"name": "design", "works": True, "started": T - 600, "ended": None}, **more)

    def session(sid="a", **more):
        return dict({"id": sid, "kind": "interactive", "pid": 42424, "folder": "/home/ana/MARK-" + sid, "state": "working", "reason": "", "failure": None,
                     "since": T - 60, "started": T - 3600, "readings": 2, "shown": True, "gone_since": None, "busy": True, "busy_from": T - 60,
                     "busy_at": T, "listed_from": T - 3600, "marks_from": T - 3600, "helper": False, "name": "", "typed": False,
                     "title": "MARK title of " + sid, "command": command(), "unit": unit, "project": orchard, "specs": "/home/ana/FOLDER-OF-SPECS", "project_at": T}, **more)

    def end(sid, at=T, how="closed", project=orchard):
        return {"id": sid, "how": how, "at": at, "project": project, "project_at": at}

    def observed(*several, **more):
        return dict({"v": 1, "sessions": {s["id"]: s for s in several}, "ended": [], "blind_since": None, "blind_from": None,
                     "read_at": T, "called_at": T, "keep": {}, "helpers": {}}, **more)

    def snapshot(**more):
        return dict({"at": T - 5, "branch": "MARK-branch", "added": 42421, "removed": 42422, "account": "MARK-account", "plan": "MARK-plan", "route": "", "shipwright": "MARK-1.212.1",
                     "usage": [{"name": "5h", "percent": 1, "resets_at": None, "note": ""},
                               {"name": "7d-opus", "percent": 42.42, "resets_at": T + 9000, "note": "MARK-note"}],
                     "input": status_input()}, **more)

    def status_input(**more):
        return dict({"session_id": "a", "session_name": "MARK", "version": "MARK-2.1.358", "transcript_path": "/MARK", "cwd": "/MARK",
                     "workspace": {"current_dir": "/home/ana/MARK-now", "project_dir": "/MARK", "added_dirs": ["/home/ana/MARK-specs"], "git_worktree": "MARK-tree"},
                     "model": {"id": "MARK", "display_name": "MARK-Opus"}, "effort": {"level": "MARK-high"}, "thinking": {"enabled": False}, "agent": {"name": "MARK-agent"},
                     "context_window": {"used_percentage": 42.5, "total_input_tokens": 42423, "total_output_tokens": 42424, "context_window_size": 424200},
                     "cost": {"total_cost_usd": 42.4242, "total_duration_ms": 4242000.7, "total_lines_added": 42425, "total_lines_removed": 42426},
                     "rate_limits": {"five_hour": {"used_percentage": 42, "resets_at": T + 3600}, "seven_day": {"used_percentage": 43.5, "resets_at": T + 86400 * 3},
                                     "spend_limit": {"used_percentage": 104.2, "used_usd": 42.424, "limit_usd": 500, "period": "monthly"}}}, **more)

    def fault(report):
        """What is wrong with a report, as a server or a sender would find it, or None."""
        try:
            json.dumps(report, allow_nan=False, ensure_ascii=False).encode("utf-8")
        except ValueError as error:
            return str(error)
        return _misfit(schema, report, schema) or refused(report)

    def made(now_observed, server=team, now=T, told=None, **more):
        """build, with the checks that every report has to pass: nothing handed in is changed, and a server takes the report."""
        given = dict(observed=now_observed, machine=machine, load=load, statuses={sid: snapshot() for sid in now_observed.get("sessions") or ()},
                     server=server, reporter=reporter, git_name="Ana", now=now, servers=servers, told=told)
        given.update(more)
        before = copy.deepcopy(given)
        report = build(**given)
        check("nothing that was handed in is changed", repr(given) == repr(before))
        if report is not None:
            wrong = fault(report)
            check("a server takes the report", wrong is None, wrong)
            check("no report, of no scope, holds the specs folder", "FOLDER-OF-SPECS" not in json.dumps(report), report)
        return report

    def listed(report):
        return [s["id"] for s in report["sessions"]] if report else report

    def first(report):
        return report["sessions"][0] if report and report["sessions"] else {}

    # ---- a team's server ----
    got = made(observed(session(), session("b", project=lantern), session("c", project=bookstore), session("d", project=None)))
    check("a team's report, all of it", got == {
        "v": 1, "reporter": {"id": "4c1a8f3e-92d7-4b05-bc6e-27a0f5d1983b", "seq": 7, "version": "1.213.0", "scope": "work"}, "gitName": "Ana",
        "projects": [{"id": "p-orchard", "name": "Orchard", "key": "wbp_orchard", "approval": "admin"}],
        "sessions": [{"id": "a", "kind": "interactive", "state": "working", "since": "2027-01-01T10:39:00Z", "startedAt": "2027-01-01T09:40:00Z",
                      "summary": "design, Export of reading lists", "project": "p-orchard", "epic": {"key": "ORCH-010-02", "title": "Export of reading lists"},
                      "command": {"name": "design", "works": True, "startedAt": "2027-01-01T10:30:00Z"}}],
        "ended": []}, got)
    everywhere = observed(session(state="needs-you", reason="MARK reason"), session("b", project=lantern, unit={"key": "MARK-1", "title": "MARK"}),
                          session("c", project=bookstore, typed=True, name="MARK c", title=""), session("e", state="stopped", failure="rate_limit"),
                          session("f", typed=True, name="S42D42P42 reading lists", title=""),
                          ended=[end("MARK-gone"), end("g", how="crashed")])
    got = made(everywhere, told={"sessions": ["a", "g"], "ended": [], "empty_since": None})
    text = json.dumps(got)
    check("the marked report holds its sessions", listed(got) == ["a", "e", "f"] and [e["id"] for e in got["ended"]] == ["g"], got)
    check("nothing private is anywhere in it", not re.search("MARK|424|home.example|addr:|everything", text), text)
    full = json.dumps(made(everywhere, own))
    for word in ("MARK-workstation", "MARK-branch", "MARK-account", "MARK-gone", "MARK reason", "MARK title of a", "Lantern MARK", "42.4242", "42420003", "MARK-board"):
        check("though it was there to be found: " + word, word.lower() in full.lower())

    later = {"new": "MARK", "host": {"name": "MARK"}}
    more = dict(later, **session(command=dict(later, **command()), unit=dict(later, **unit), project=dict(later, **orchard)))
    got = made(dict(later, **observed(more, ended=[dict(later, **end("g"))])), dict(later, **team), told=dict(later, sessions=["a", "g"], ended=[], empty_since=None),
               reporter=dict(later, **reporter))
    check("a field that is new in any argument reaches no team", "MARK" not in json.dumps(got) and listed(got) == ["a"] and len(got["ended"]) == 1, got)

    # which sessions are a team's
    for name, named, wanted in (("the same address", TEAM, True), ("written in another way", "HTTPS://Watch.Example.com//", True), ("another", OTHER, False),
                                ("another path", TEAM + "/x", False), ("another scheme", "http://watch.example.com", False), ("a port", TEAM + ":443", False),
                                ("no address", "watch.example.com", False), ("a user", "https://ana@watch.example.com", False), ("an empty one", "", False),
                                ("no text", 3, False), ("a list", [TEAM], False), ("none", None, False), ("a line break", TEAM + "\n", False)):
        got = made(observed(session(project=dict(orchard, server=named)), session("z", project=dict(orchard, id="p-z", address="x/z"))))
        check("project.yml names " + name, listed(got) == (["a", "z"] if wanted else ["z"]), got)
    for address in (None, "", "x", 3, [TEAM]):
        got = made(observed(session(project={k: v for k, v in orchard.items() if k != "server"}), session("b", project=dict(orchard, server=address))), dict(team, address=address))
        check("a server with the address %r gets nothing, least of all a project that names none" % (address,), got is None, got)
    for name, project in (("no project.yml", dict(lantern, server=TEAM)), ("no id", dict(orchard, id=None)), ("an id with a space", dict(orchard, id="a b")),
                          ("the id ..", dict(orchard, id="..")), ("no name", dict(orchard, name="")), ("a blank name", dict(orchard, name=" \n\ufeff")), ("no dict", "p-orchard")):
        check("a project with %s is no team's" % name, made(observed(session(project=project))) is None)
    for receives in ("Everything", None, True, "all"):
        got = made(observed(session()), dict(own, address=TEAM, receives=receives))
        check("a server that does not say `everything` gets what a team gets: %r" % (receives,), got and got["reporter"]["scope"] == "work" and "machine" not in got, got)
    check("one that was seen once is not told yet", made(observed(session(shown=False, readings=1))) is None)
    check("nor to the own server", listed(made(observed(session(shown=False, readings=1)), own)) == [])

    # several copies of one project.yml: one that does not name the server, and was not read before this one, counts against it
    gone, before = {k: v for k, v in orchard.items() if k != "server"}, T - 100
    deleted = {"id": orchard["was"], "name": "orchard", "address": orchard["address"]}
    renamed = dict(gone, id="p-new", was=orchard["was"])

    def bare(project):
        return {k: v for k, v in project.items() if k != "address"}

    for name, old, new in (("names no server", orchard, gone), ("has no project.yml any more", orchard, deleted), ("has another id and no server", orchard, renamed),
                           ("has another id and names another server", orchard, dict(renamed, server=OTHER)), ("names another server", orchard, dict(orchard, server=OTHER)),
                           ("has no address, and the same id", orchard, bare(gone)), ("has no address and no project.yml", orchard, bare(deleted)),
                           ("has no project.yml, where the one before has no address", bare(orchard), deleted), ("has no id at all", orchard, dict(gone, id=None))):
        for a, b, wanted in (((old, before), (new, T), None), ((old, T), (new, T), None), ((new, before), (old, T), ["b"]), ((old, None), (new, None), None),
                             ((old, T), (new, None), None), ((old, None), (new, before), None)):
            one, two = session(project=a[0], project_at=a[1]), session("b", project=b[0], project_at=b[1])
            got = made(observed(one, two))
            check("another copy that %s, read at %r and %r" % (name, a[1], b[1]), listed(got) == wanted, got)
    for name, other in (("of another repository", dict(gone, address="x/copy")), ("of another one with no address", dict(bare(gone), id="p-x", was="addr:x")),
                        ("that holds nothing", {}), ("that is none", None)):
        check("a copy %s says nothing" % name, "a" in (listed(made(observed(session(project_at=before), session("b", project=other)))) or ()))
    for times in ((before, T), (T, before)):
        against = [session("b%d" % i, project=deleted, project_at=at) for i, at in enumerate(times)]
        check("of several copies the last counts", made(observed(session(project_at=T - 50), *against)) is None)
    against = session("b", project=deleted, shown=False, readings=1)
    check("one of a session that is not shown yet counts", made(observed(session(project_at=before), against)) is None)
    check("so does that of a session that has just ended", made(observed(session(project_at=before), ended=[end("b", project=deleted)])) is None)
    got = made(observed(session(project_at=before), session("b", project=dict(orchard, name="Orchard 2"))))
    check("two that name it, and the name that was read last", listed(got) == ["a", "b"] and [p["name"] for p in got["projects"]] == ["Orchard 2"], got)
    got = made(observed(session(), session("b", project=dict(orchard, name="Old"), project_at=before)))
    check("whatever the order", [p["name"] for p in got["projects"]] == ["Orchard"], got)
    got = [made(observed(session(started=T - 90, busy_at=busy), session("b", project=dict(orchard, name="Old"))))["projects"][0]["name"] for busy in (T, None)]
    check("read at the same time: that of the session that started last, whoever is busy", got == ["Orchard"] * 2, got)

    # what goes from a team's wall
    def rounds(*steps):
        """[(ids, ends) or None] of the reports of a team's server at each (now, what is observed, away). A report is
        remembered where the server is not away, and comes back from JSON as after a restart."""
        told, found = None, []
        for now, seen, *away in steps:
            report = made(seen, now=now, told=told)
            found.append(report and (listed(report), [e["id"] for e in report["ended"]]))
            if report and not away:
                told = json.loads(json.dumps(remember(told, report, now), allow_nan=False))
        return found

    moved, nothing = session(project=lantern), observed()
    check("never one of theirs: nothing, ever", rounds((T, observed(moved)), (T + 5, nothing), (T + 9999, observed(moved))) == [None] * 3)
    got = rounds((T, observed(session())), (T + 5, observed(moved)), (T + 300, observed(moved)), (T + 605, observed(moved)), (T + 606, observed(moved)), (T + 9999, observed(moved)))
    check("gone to another project: ten minutes of empty reports, then none", got == [(["a"], []), ([], []), ([], []), ([], []), None, None], got)
    got = rounds((T, observed(session())), (T + 5, observed(moved)), (T + 10, observed(ended=[end("a", T + 10, project=lantern)])), (T + 15, observed(ended=[end("a", T + 10, project=lantern)])))
    check("its end in the other project is not theirs", got == [(["a"], []), ([], []), ([], []), ([], [])], got)
    got = rounds((T, observed(session(), session("b", project=lantern))), (T + 5, observed(ended=[end("a", T + 5), end("b", T + 5, project=lantern)])), (T + 300, observed(ended=[end("a", T + 5)])),
                 (T + 604, observed(ended=[end("a", T + 5)])), (T + 606, nothing))
    check("ended: its end, and no other's, as long as it is repeated", got == [(["a"], []), ([], ["a"]), ([], ["a"]), ([], ["a"]), None], got)
    got = rounds((T, observed(session(), session("b"))), (T + 5, observed(session("b"), ended=[end("a", T + 5)])), (T + 500, observed(session("b"))), (T + 505, nothing), (T + 1105, nothing), (T + 1106, nothing))
    check("the ten minutes begin when the last one has gone", got == [(["a", "b"], []), (["b"], ["a"]), (["b"], []), ([], []), ([], []), None], got)
    night = T + 8 * 3600
    got = rounds((T, observed(session())), (night, observed(ended=[end("a", night)])), (night + 600, nothing), (night + 601, nothing))
    check("after a night of sleep it goes too", got == [(["a"], []), ([], ["a"]), ([], []), None], got)
    got = rounds((T, observed(session())), (T + 5, observed(ended=[end("a", T + 5)])), (night, observed(ended=[end("a", T + 5)])), (night + 5, nothing))
    check("an end that is still held after the sleep is told", got == [(["a"], []), ([], ["a"]), ([], ["a"]), None], got)
    blind = observed(session(), blind_since=T - 60)
    got = rounds((T, observed(session())), (T + 5, blind), (T + 900, blind), (T + 905, observed(ended=[end("a", T + 905)])))
    check("blind: nothing is told, and nothing forgotten", got == [(["a"], []), None, None, ([], ["a"])], got)
    got = rounds((T, observed(session())), (T + 5, nothing), (T + 10, observed(session("b"))), (T + 700, nothing), (T + 1300, nothing), (T + 1301, nothing))
    check("a new one starts it over", got == [(["a"], []), ([], []), (["b"], []), ([], []), ([], []), None], got)

    # a server that is away hears of it when it is back
    AWAY = True
    crash = [end("a", T + 60, "crashed")]
    got = rounds((T, observed(session())), (T + 65, observed(ended=crash), AWAY), (T + 660, observed(ended=crash), AWAY), (T + 665, nothing, AWAY), (T + 1800, nothing),
                 (T + 1805, nothing), (T + 2400, nothing), (T + 2401, nothing))
    check("away for half an hour: empty reports until one was taken, and ten minutes more", got == [(["a"], []), ([], ["a"]), ([], ["a"]), ([], []), ([], []), ([], []), ([], []), None], got)
    got = rounds((T, observed(session())), (T + 5, observed(moved), AWAY), (T + 9 * 3600, observed(moved), AWAY), (T + 9 * 3600 + 5, observed(moved)))
    check("for a session that went to another project too", got == [(["a"], [])] + [([], [])] * 3, got)
    got = rounds((T, observed(session())), (T + 5, observed(moved), AWAY), (T + 10, observed(ended=[end("a", T + 10, project=lantern)]), AWAY), (T + 15, observed(ended=[end("a", T + 10, project=lantern)])))
    check("one that went to another project while the server was away, and ended there: no end is told", got == [(["a"], [])] + [([], [])] * 3, got)
    got = rounds((T, observed(session())), (T + 5, observed(moved), AWAY), (T + 10, observed(session()), AWAY), (T + 15, observed(ended=[end("a", T + 15)])))
    check("one that came back: its end is theirs", got == [(["a"], []), ([], []), (["a"], []), ([], ["a"])], got)
    got = rounds((T, observed(session()), AWAY), (T + 5, observed(ended=[end("a", T + 5)]), AWAY), (T + 10, observed(ended=[end("a", T + 5)])), (T + 15, nothing))
    check("one that the server never heard of: no end, and no report", got == [(["a"], []), None, None, None], got)
    got = rounds((T, observed(session("b"))), (T + 5, observed(session(), session("b")), AWAY), (T + 10, observed(session("b"), ended=[end("a", T + 10)])))
    check("nor beside one that it has heard of", got == [(["b"], []), (["a", "b"], []), (["b"], [])], got)
    got = rounds((T, observed(session())), (T + 5, observed(ended=[end("a", T + 5)])), (T + 10, observed(ended=[end("a", T + 5)]), AWAY), (T + 600, observed(ended=[end("a", T + 5)])), (T + 606, nothing))
    check("an end that was taken is repeated as long as it is held", got == [(["a"], [])] + [([], ["a"])] * 3 + [None], got)
    got = rounds((T, observed(session())), (T + 5, observed(ended=[end("a", T + 5, project=gone)])), (T + 10, observed(ended=[end("a", T + 5, project=None)])))
    check("an end whose project is theirs no more, or not known, is not told", got == [(["a"], []), ([], []), ([], [])], got)

    empty = made(observed(), own)
    for told in (None, 3, {}, [], {"sessions": 3, "ended": None, "empty_since": "x"}, {"sessions": [3, None], "empty_since": float("nan")}, {"empty_since": 10 ** 400}):
        check("damaged memory is none: %.40r" % (told,), made(nothing, told=told) is None)
        check("and what is remembered after it is sound", remember(told, empty, T) == {"sessions": [], "ended": [], "empty_since": T}, remember(told, empty, T))
    report = made(observed(session(), ended=[end("g")]), own)
    held = {"sessions": ["a"], "ended": ["g"], "empty_since": None}
    check("what is remembered", remember(None, report, T) == held, remember(None, report, T))
    check("a server that got everything and is a team's now is told that nothing is left", listed(made(observed(moved), told=held)) == [])

    for server in (own, team):
        check("blind: nobody is told anything", made(blind, server, told=held) is None)
        for unread in ({}, observed(session(), read_at=None)):
            check("nor before the first list was read", made(unread, server, told=held) is None)

    # a run whose project was not read yet: the whole way from what look gives
    agent = {"sessionId": "a", "pid": 10, "kind": "interactive", "cwd": "/w", "name": "S1D1 x", "startedAt": int(T * 1000) - 9000, "status": "busy"}
    seen = {"agents": [agent], "why": None, "alive": {10}, "helper": set(), "typed": {"a"}, "ends": {}, "failures": {}, "booted": 0.0,
            "runs": {"a": [{"command": "design", "started": T - 50, "unit": unit, "project": orchard, "specs": "/specs"}]}, "projects": {}}
    state = sessions.observe(sessions.observe({}, seen, T), seen, T + 5)
    check("the made-up sessions have the form of real ones", set(state["sessions"]["a"]) == set(session()) and set(state) == set(observed())
          and sessions._held(everywhere)["sessions"] == everywhere["sessions"], state)
    check("read: it is theirs", listed(made(state, now=T + 5)) == ["a"])
    seen["runs"]["a"].append({"command": "design", "started": T + 8, "unit": {"key": "LAMP-4-05", "title": "MARK"}, "project": None, "specs": "/other"})
    state = sessions.observe(state, seen, T + 10)
    got = made(state, now=T + 10, told={"sessions": ["a"], "ended": [], "empty_since": None})
    check("a new run whose project is not read yet is no team's", got and listed(got) == [] and "LAMP" not in json.dumps(got), got)
    got = first(made(state, own, now=T + 10))
    check("and stands without a project on the own server", got.get("id") == "a" and "project" not in got and got["epic"]["key"] == "LAMP-4-05", got)

    # server: is taken out of project.yml, and the session is idle: the whole way too
    idle = dict(seen, runs={}, projects={"/specs": orchard})
    state = sessions.observe({}, dict(seen, runs={"a": [{"command": "design", "started": T - 50, "unit": unit, "project": orchard, "specs": "/specs"}]}), T)
    state = sessions.observe(sessions.observe(state, idle, T + 5), idle, T + 10)
    told = remember(None, made(state, now=T + 10), T + 10)
    check("idle, and theirs", told["sessions"] == ["a"], told)
    for name, project in (("taken out", gone), ("another", dict(orchard, server=OTHER)), ("gone with project.yml", deleted)):
        got = made(sessions.observe(state, dict(idle, projects={"/specs": project}), T + 15), now=T + 15, told=told)
        check("the server %s: no longer theirs in the same round" % name, got and listed(got) == [], got)
    got = made(sessions.observe(state, dict(idle, agents=[], alive=set()), T + 15), now=T + 15, told=told)
    check("its end, from what observe gives", got and [e["id"] for e in got["ended"]] == ["a"], got)

    # ---- the summary ----
    for name, typed, wanted, place in (("S1D1P1 reading lists", True, "reading lists", {"screen": 1, "desktop": 1, "order": "P1 reading lists"}),
                                       ("s2d10: group 3", True, ": group 3", {"screen": 2, "desktop": 10, "order": ": group 3"}),
                                       ("P2 fix the login", True, "P2 fix the login", None), ("fix\tthe\n\nlogin ", True, "fix the login", None),
                                       ("S1D2", True, "design, Export of reading lists", {"screen": 1, "desktop": 2, "order": ""}),
                                       ("S1D2P7", True, "design, Export of reading lists", {"screen": 1, "desktop": 2, "order": "P7"}),
                                       ("S100D1 far", True, "far", None), ("", True, "design, Export of reading lists", None), ("\x00\x1b", True, "design, Export of reading lists", None),
                                       ("Never this", False, "design, Export of reading lists", None), ("Never this", 1, "design, Export of reading lists", None)):
        given = observed(session(name=name, typed=typed))
        mine, theirs = first(made(given, own)), first(made(given))
        check("the summary of %r" % name, mine.get("summary") == theirs.get("summary") == wanted, mine)
        check("its place, for its person alone", mine.get("place") == place and "place" not in theirs, mine)
        check("a name that nobody typed is nowhere", "Never this" not in json.dumps(mine), mine)
        check("a typed one stands whole in the details", mine["details"].get("name") == (_text(name) or None if typed is True else None), mine)
    for name, given, wanted in (("no title yet", dict(unit={"key": "ORCH-010-02", "title": ""}), ""), ("no unit", dict(unit=None), ""), ("no command", dict(command=None), ""),
                                ("a command that has ended", dict(command=command(ended=T - 5)), "design, Export of reading lists"), ("a title of None", dict(unit={"key": "ORCH-010-02", "title": None}), "")):
        got = first(made(observed(session(**given))))
        check("the summary with " + name, got.get("summary") == wanted, got)
        check("a unit without a title is sent without one", ("title" in (got.get("epic") or {})) == bool(given.get("unit", unit) and given.get("unit", unit)["title"]), got)
    got = first(made(observed(session()), own))
    check("Claude's title stands in the details alone", got.get("details", {}).get("title") == "MARK title of a" and "title of a" not in json.dumps(dict(got, details=None)), got)
    got = first(made(observed(session(command=command(ended=T - 5)))))
    check("when the command ended", got.get("command", {}).get("endedAt") == "2027-01-01T10:39:55Z", got)

    # ---- the reason ----
    zone = os.environ.get("TZ")

    def reason(now=T, limits=None, usage=(), **more):
        status = snapshot(usage=list(usage), input=status_input(rate_limits=limits if limits is not None else {}))
        got = first(made(observed(session(**more)), own, now=now, statuses={"a": status}))
        return got.get("reason")

    try:
        os.environ["TZ"] = "UTC"
        time.tzset()
        nine, full_one = T + 37200, {"used_percentage": 100, "resets_at": T + 37200}  # 21:00
        hit = dict(state="stopped", failure="rate_limit")
        for name, limits, usage, wanted in (
                ("its reset", {"five_hour": full_one}, (), "Usage limit until 21:00"),
                ("the later of two", {"five_hour": dict(full_one, resets_at=T + 60), "seven_day": full_one}, (), "Usage limit until 21:00"),
                ("one that is not full", {"five_hour": dict(full_one, used_percentage=99.9)}, (), "Usage limit"),
                ("one that names none", {"five_hour": {"used_percentage": 100}}, (), "Usage limit"),
                ("one that is over", {"five_hour": dict(full_one, resets_at=T - 60)}, (), "Usage limit"),
                ("a full one of the plan usage", {}, [{"name": "7d-opus", "percent": 101, "resets_at": nine, "note": ""}], "Usage limit until 21:00"),
                ("a reset days away", {"seven_day": dict(full_one, resets_at=nine + 3 * 86400)}, (), "Usage limit until 4 January, 21:00"),
                ("damaged limits", {"five_hour": 3, "seven_day": {"used_percentage": "100", "resets_at": []}}, [None, {"name": None, "percent": 100, "resets_at": nine}], "Usage limit")):
            check("a usage limit with " + name, reason(limits=limits, usage=usage, **hit) == wanted, reason(limits=limits, usage=usage, **hit))
        os.environ["TZ"] = "UTC-1"
        time.tzset()
        check("in the time of the person's machine", reason(limits={"five_hour": full_one}, **hit) == "Usage limit until 22:00", reason(limits={"five_hour": full_one}, **hit))
    finally:
        os.environ.pop("TZ", None)
        if zone is not None:
            os.environ["TZ"] = zone
        time.tzset()
    got = first(made(observed(session(**hit)), own, statuses={}))
    check("a usage limit with no snapshot", got.get("reason") == "Usage limit", got)
    for word, wanted in (("server_error", "Error from the API"), ("invalid_request", "Error from the API"), ("max_output_tokens", "Error from the API"), ("model_not_found", "Error from the API"),
                         ("billing_error", "Error from the API"), ("account_on_hold", "Error from the API"), ("authentication_failed", "Needs a new sign-in"),
                         ("oauth_org_not_allowed", "Needs a new sign-in"), ("cloud_credential_error", "Needs a new sign-in"), ("unknown", "Error"), ("", "Error"), ("rm -rf x", "Error"), (None, None)):
        check("stopped by %r" % word, reason(state="stopped", failure=word) == wanted, reason(state="stopped", failure=word))
    check("why it needs its person", reason(state="needs-you", reason="Has a question") == "Has a question")
    check("one that works has no reason", reason(state="working", reason="Has a question", failure="unknown") is None)

    # ---- the own server ----
    got = made(observed(session(state="needs-you", reason="Has a question"), session("b", project=lantern, typed=True, name="S1D2P1 x", title="", kind="background"),
                        session("c", project=bookstore), session("d", project=None, command=None, unit=None, title=""), ended=[end("g"), end("h", T - 9.5, "crashed")]),
               own, statuses={"a": snapshot()})
    check("who reports", got["reporter"]["scope"] == "everything" and got["gitName"] == "Ana", got)
    check("the machine", got.get("machine") == dict(machine, load=load), got.get("machine"))
    check("each project, and where it is reported", got["projects"] == [
        {"id": "addr:MARK-lantern", "name": "Lantern MARK", "address": lantern["address"], "servers": [OWN]},
        {"id": "p-bookstore", "name": "Bookstore MARK", "key": "MARK-wbp", "address": bookstore["address"], "servers": [OWN, store.address_form(OTHER)]},
        {"id": "p-orchard", "name": "Orchard", "key": "wbp_orchard", "approval": "admin", "was": "addr:MARK-orchard", "address": orchard["address"], "servers": [OWN, TEAM]}], got["projects"])
    check("no key of a server", "MARK-wbk" not in json.dumps(got))
    check("all sessions, with and without a project", [(s["id"], s.get("project")) for s in got["sessions"]] ==
          [("a", "p-orchard"), ("b", "addr:MARK-lantern"), ("c", "p-bookstore"), ("d", None)], got["sessions"])
    check("all ends", got["ended"] == [{"id": "h", "how": "crashed", "at": "2027-01-01T10:39:50Z"}, {"id": "g", "how": "closed", "at": "2027-01-01T10:40:00Z"}], got["ended"])
    everything = {
        "folder": "/home/ana/MARK-a", "addedFolders": ["/home/ana/MARK-specs"], "branch": "MARK-branch", "worktree": "MARK-tree", "linesAdded": 42425, "linesRemoved": 42426,
        "uncommittedAdded": 42421, "uncommittedRemoved": 42422, "contextPercent": 42.5, "contextWindow": 424200, "tokensIn": 42423, "tokensOut": 42424, "costUsd": 42.4242,
        "model": "MARK-Opus", "effort": "MARK-high", "thinking": False, "agent": "MARK-agent", "account": "MARK-account", "plan": "MARK-plan", "claudeVersion": "MARK-2.1.358", "shipwrightVersion": "MARK-1.212.1",
        "title": "MARK title of a", "runningMs": 4242000,
        "limits": [{"name": "5h", "percent": 42, "resetsAt": "2027-01-01T11:40:00Z"}, {"name": "7d", "percent": 43.5, "resetsAt": "2027-01-04T10:40:00Z"},
                   {"name": "spend", "percent": 100, "note": "$42.42 / $500.00 monthly"}, {"name": "7d-opus", "percent": 42.42, "resetsAt": "2027-01-01T13:10:00Z", "note": "MARK-note"}]}
    a, b, _, d = got["sessions"]
    check("all that the contract knows of a snapshot", a.get("details") == everything, a.get("details"))
    known = set(schema["$defs"]["Report"]["properties"]["sessions"]["items"]["properties"]["details"]["properties"])
    check("and of the contract's details only the name of one without a name is not there", known - set(everything) == {"name"}, known - set(everything))
    check("what a session says itself", a.get("reason") == "Has a question" and b["kind"] == "background" and b["place"] == {"screen": 1, "desktop": 2, "order": "P1 x"}
          and b["details"] == {"folder": "/home/ana/MARK-b", "name": "S1D2P1 x"}, (a, b))
    check("one with nothing but a folder", d == {"id": "d", "kind": "interactive", "state": "working", "since": "2027-01-01T10:39:00Z", "startedAt": "2027-01-01T09:40:00Z", "summary": "",
                                                "details": {"folder": "/home/ana/MARK-d"}}, d)
    check("no machine, no load, no name", not {"machine", "gitName"} & set(made(observed(), own, machine=None, git_name=None)) and "load" not in made(observed(), own, load=None)["machine"])
    got = made(observed(), own, load=dict(load, sessionsMemoryBytes=None), git_name=" \n")
    check("the memory of the sessions is not known", got["machine"]["load"] == {k: v for k, v in load.items() if k != "sessionsMemoryBytes"} and "gitName" not in got, got)
    check("a server alone", made(observed(session()), own, servers=[own])["projects"][0]["servers"] == [OWN])
    check("two own servers are both told", made(observed(session(project=lantern)), own, servers=[own, dict(own, address="https://two.example.com"), team])["projects"][0]["servers"]
          == [OWN, "https://two.example.com"])
    got = made(observed(session(project_at=before), session("b", project=gone)), own)
    check("a project that is kept from a team is not said to be reported there", got["projects"][0]["servers"] == [OWN], got["projects"])
    for server in (own, team):
        got = made(observed(session()), server, reporter=dict(reporter, bye=True, seq=0))
        check("a goodbye", got["reporter"].get("bye") is True and got["reporter"]["seq"] == 0, got)
        check("and none", "bye" not in made(observed(session()), server, reporter=dict(reporter, bye=False))["reporter"])

    # a snapshot that is missing, old, damaged or of another account
    bare = dict(session(), name="")
    least = {"folder": "/home/ana/MARK-a", "title": "MARK title of a"}
    for name, status in (("missing", None), ("of the process before", snapshot(at=T - 3602)), ("with no time", snapshot(at=None)), ("with another time", snapshot(at="now")),
                         ("no dict", [1]), ("empty", {})):
        got = first(made(observed(bare), own, statuses={"a": status}))
        check("a snapshot that is " + name, got.get("details") == least and got.get("summary") == a["summary"] and got["command"] == a["command"], got)
    check("one written in the second of the start counts", first(made(observed(bare), own, statuses={"a": snapshot(at=T - 3600.5)}))["details"] == everything)
    check("no snapshots at all", first(made(observed(bare), own, statuses=None))["details"] == least)
    got = first(made(observed(bare), own, statuses={"a": snapshot(input="x")}))["details"]
    check("a damaged part leaves the others", got == dict(least, branch="MARK-branch", uncommittedAdded=42421, uncommittedRemoved=42422, account="MARK-account", plan="MARK-plan", shipwrightVersion="MARK-1.212.1", limits=[
        {"name": "5h", "percent": 1}, {"name": "7d-opus", "percent": 42.42, "resetsAt": "2027-01-01T13:10:00Z", "note": "MARK-note"}]), got)
    got = first(made(observed(bare), own, statuses={"a": snapshot(account="", plan="", route="Bedrock")}))["details"]
    check("a route stands for the account, as in the status line", got.get("account") == "Bedrock" and "plan" not in got, got)
    check("the folder now, where Claude Code lists none", first(made(observed(session(folder="")), own))["details"]["folder"] == "/home/ana/MARK-now")
    passed = first(made(observed(bare), own, now=T + 3600))["details"]["limits"]
    check("a limit that has begun again is no longer known", [x["name"] for x in passed] == ["7d", "spend", "7d-opus"], passed)

    # ---- what cannot be sent ----
    junk = [None, True, 3, -1, 2.5, 1e300, 10 ** 400, float("nan"), float("inf"), "", " ", "x" * 20000, "\U0001f600" * 20000, "\ud800", "a\x00b\nc\x9b", "..", "\ufeff", [], [None], {}, {"x": 1}]

    def paths(value, at=()):
        """Every place in the value, the value itself left out."""
        for key in (value if isinstance(value, dict) else range(len(value)) if isinstance(value, list) else ()):
            yield at + (key,)
            yield from paths(value[key], at + (key,))

    def spoiled(value, path, by):
        value = copy.deepcopy(value)
        inside = value
        for key in path[:-1]:
            inside = inside[key]
        inside[path[-1]] = by
        return value

    good = session("z", project=dict(orchard, id="p-z", address="x/z", was="addr:z"))
    unhurt = {name: first(made(observed(good), server)) for name, server in (("own", own), ("team", team))}
    lost = []

    def holds(name, server, now_observed, **more):
        """Builds with something damaged: a valid report comes, and the good session is in it as it ever was."""
        try:
            got = made(now_observed, server, **more)
        except Exception as error:
            lost.append("%s: %s: %s" % (name, type(error).__name__, error))
            return None
        if got is None or unhurt["own" if server is own else "team"] not in got["sessions"]:
            lost.append(name)
        return got

    one = session(typed=True, name="S1D1 x", state="stopped", failure="rate_limit", command=command(ended=T - 9))
    for path in paths(one):
        for by in junk:
            for server in (own, team):
                holds("session %s = %.20r" % (path, by), server, dict(observed(good), sessions={"a": spoiled(one, path, by), "z": good}))
    for path in paths(snapshot()):
        for by in junk:
            holds("snapshot %s = %.20r" % (path, by), own, observed(one, good), statuses={"a": spoiled(snapshot(), path, by), "z": snapshot()})
    for by in junk:
        for server in (own, team):
            holds("a session that is %.20r" % (by,), server, dict(observed(good), sessions={"a": by, "z": good}))
            holds("an end that is %.20r" % (by,), server, observed(good, ended=[by, end("z2")]), told={"sessions": ["z2"]})
            holds("ends that are %.20r" % (by,), server, observed(good, ended=by))
            holds("a git name of %.20r" % (by,), server, observed(good), git_name=by)
            holds("told %.20r" % (by,), server, observed(good), told=by)
            for key in end("g"):
                holds("the %s of an end = %.20r" % (key, by), server, observed(good, ended=[dict(end("g"), **{key: by})]), told={"sessions": ["g"]})
        holds("statuses of %.20r" % (by,), own, observed(one, good), statuses={"a": by, "z": snapshot()})
    for path in paths(machine):
        for by in junk:
            holds("machine %s = %.20r" % (path, by), own, observed(good), machine=spoiled(machine, path, by))
    for path in paths(load):
        for by in junk:
            holds("load %s = %.20r" % (path, by), own, observed(good), load=spoiled(load, path, by))
    check("whatever is damaged, the report is valid and the other session whole", not lost, lost[:8])
    got = first(made(observed(session(typed=True, name="y" * 20000, title="", unit={"key": "ORCH-1-01", "title": "t" * 20000})), own))
    check("long text is cut to what a server keeps", got["summary"] == "y" * 200 and got["epic"]["title"] == "t" * 200 and got["details"]["name"] == "y" * 200, got)
    got = first(made(observed(session(typed=True, name="a\ud83d b\x07\r\nc\u2028d\x9b \U0001f600")), own))
    check("one line, no control characters, no half of a character", got["summary"] == "a b c d \U0001f600", got)
    got = first(made(observed(session(command=command(works="yes"), unit={"key": "a b", "title": "x"})), own))
    check("a field that the format requires takes its object along", "command" not in got and "epic" not in got and got["id"] == "a", got)
    got = first(made(observed(session(command=command(ended=1e14)))))
    check("a command whose end cannot be told is not said to run", got.get("id") == "a" and "command" not in got, got)
    got = first(made(observed(session(since=1e14, started=-5)), own))
    check("a time that is none: when it was first seen", got["since"] == got["startedAt"] == "2027-01-01T09:40:00Z", got)
    long = "https://watch.example.com/" + "x" * 300
    got = made(observed(session(project=dict(orchard, server=long, address="h" * 301))), own, servers=[own, dict(team, address=long)])["projects"][0]
    check("an address is never cut: it would lead somewhere else", "address" not in got and got["servers"] == [OWN], got)
    got = made(observed(session(), session("z", project=dict(orchard, server=3))))
    check("a damaged copy of the same project is a doubt", got is None, got)

    # ---- too much ----
    many = [session("s%03d" % i, since=T - 1000 + i, busy_at=None, project=dict(orchard, id="p-%d" % (i % 90), address="h/%d" % (i % 90))) for i in range(300)]
    for server in (own, team):
        got = made(observed(*many), server)
        check("of 300 sessions the 200 heard from last", listed(got) == ["s%03d" % i for i in range(100, 300)], listed(got)[:3])
    many[0]["busy_at"] = T
    check("one that works is heard from now", "s000" in listed(made(observed(*many))))
    many = [session("s%03d" % i, since=T - 1000 + i, busy_at=None, started=T - 2000 + i, project=dict(orchard, id="p-%d" % i, address="h/%d" % i)) for i in range(150)]
    got = made(observed(*many), own)
    check("the projects of the 100 heard from last, and every session", len(got["sessions"]) == 150 and len(got["projects"]) == 100 and
          [s["id"] for s in got["sessions"] if "project" not in s] == ["s%03d" % i for i in range(50)], got["projects"][:1])
    check("for a team, the sessions of those", listed(made(observed(*many))) == ["s%03d" % i for i in range(50, 150)])
    got = made(observed(ended=[end("e%03d" % i, T - 600 + i) for i in range(600)]), own)
    check("the 500 last ends", [e["id"] for e in got["ended"]] == ["e%03d" % i for i in range(100, 600)], len(got["ended"]))
    got = made(observed(session()), own, servers=[dict(own, address="https://%d.example.com" % i) for i in range(5)])["projects"][0]
    check("three servers at most", len(got["servers"]) == 3, got)
    wide = "\u00e9\u4e2d" * 200
    heavy = snapshot(branch=wide, usage=[{"name": "%d %s" % (i, wide), "percent": 1, "resets_at": None, "note": wide} for i in range(30)],
                     input=status_input(workspace={"added_dirs": [wide] * 30}))
    got = first(made(observed(session()), own, statuses={"a": heavy}))["details"]
    check("twenty folders, and twenty limits", len(got["addedFolders"]) == 20 and len(got["limits"]) == 20, got)
    many = [session("s%03d" % i, title=wide) for i in range(200)]
    got = made(observed(*many), own, statuses={s["id"]: heavy if i % 2 else snapshot() for i, s in enumerate(many)})
    check("more than a server takes: the largest details go, and no session", len(got["sessions"]) == 200 and len(json.dumps(got)) <= 1024 * 1024
          and all("details" in s for s in got["sessions"][::2]) and any("details" in s for s in got["sessions"][1::2]), len(json.dumps(got)))

    # ---- what is worth sending at once ----
    def report(server=own, **more):
        sessions_ = more.pop("sessions", [session()])
        return made(observed(*sessions_, ended=more.pop("ended", [])), server, **more)

    def with_input(**more):
        return dict(statuses={"a": snapshot(input=status_input(**more))})

    base = report()
    check("a first report", changed(None, base) is True)
    window, cost, rates = (status_input()[k] for k in ("context_window", "cost", "rate_limits"))
    for name, same in (("nothing new", {}), ("the next number", dict(reporter=dict(reporter, seq=8))), ("load", dict(load=dict(load, cpu=99, sessionsMemoryBytes=5))), ("the first load", dict(load=None)),
                       ("tokens", with_input(context_window=dict(window, total_input_tokens=5, total_output_tokens=6, used_percentage=50))),
                       ("cost", with_input(cost=dict(cost, total_cost_usd=99, total_duration_ms=5))), ("a limit that fills", with_input(rate_limits=dict(rates, five_hour={"used_percentage": 50})))):
        before = copy.deepcopy(base)
        check("not for %s alone" % name, changed(base, report(**same)) is False, name)
        check("which changes neither", base == before)
    for name, new in (("a state", dict(sessions=[session(state="done")])), ("a reason", dict(sessions=[session(state="needs-you", reason="x")])), ("a new session", dict(sessions=[session(), session("b")])),
                      ("none left", dict(sessions=[])), ("an end", dict(ended=[end("g")])), ("another model", with_input(model={"display_name": "x"})), ("a branch", dict(statuses={"a": snapshot(branch="x")})),
                      ("a command", dict(sessions=[session(command=command(ended=T))])), ("a project's server", dict(sessions=[session(project=gone)])), ("another machine", dict(machine=dict(machine, name="x"))),
                      ("a goodbye", dict(reporter=dict(reporter, bye=True))), ("a name", dict(git_name="Marko")), ("the first details", dict(statuses={}))):
        check("for " + name, changed(base, report(**new)) is True and changed(report(**new), base) is True, name)
    check("for a team too", changed(report(team), report(team)) is False and changed(report(team), report(team, sessions=[session(state="done")])) is True)
    shuffled = [session(s, since=T - i) for i, s in enumerate("abc")]
    check("the order says nothing", changed(report(sessions=shuffled), report(sessions=shuffled[::-1])) is False)

    # ---- the net behind it ----
    mine = report(sessions=[session(typed=True, name="S1D1 x", state="needs-you", reason="x", command=command(ended=T))], ended=[end("g")])
    theirs = report(team, ended=[end("g")], told={"sessions": ["g"]})
    check("both may go", refused(mine) is None and refused(theirs) is None and len(theirs["ended"]) == 1)

    def breaks(base, path, by):
        return refused(spoiled(base, path, by))

    for name, base_, path, by, wanted in (
            ("a project that is not listed", mine, ("sessions", 0, "project"), "MARK", "sessions[0].project"), ("for a team", theirs, ("sessions", 0, "project"), "MARK", "sessions[0].project"),
            ("a day that is none", mine, ("sessions", 0, "since"), "2027-02-30T10:00:00Z", "sessions[0].since"), ("a start", mine, ("sessions", 0, "startedAt"), "2027-01-01T25:00:00Z", "sessions[0].startedAt"),
            ("a command's start", theirs, ("sessions", 0, "command", "startedAt"), "MARK", "sessions[0].command.startedAt"), ("its end", mine, ("sessions", 0, "command", "endedAt"), "2027-13-01T10:00:00Z", "sessions[0].command.endedAt"),
            ("a reset", mine, ("sessions", 0, "details", "limits", 1, "resetsAt"), "2027-01-01T10:00:00.1234Z", "sessions[0].details.limits[1].resetsAt"), ("the time of an end", theirs, ("ended", 0, "at"), "2027-00-01T10:00:00Z", "ended[0].at"),
            ("a blank machine", mine, ("machine", "name"), " ", "machine.name"), ("a blank container", mine, ("machine", "container", "name"), "\t", "machine.container.name"),
            ("a blank project", theirs, ("projects", 0, "name"), "\u00a0", "projects[0].name"), ("a blank command", mine, ("sessions", 0, "command", "name"), " ", "sessions[0].command.name"),
            ("another scope", mine, ("reporter", "scope"), "MARK", "reporter.scope"), ("the whole of it called a team's", mine, ("reporter", "scope"), "work", "projects[0].was"),
            ("a project without project.yml", spoiled(theirs, ("sessions", 0, "project"), "addr:MARK"), ("projects", 0, "id"), "addr:MARK", "projects[0].id"),
            ("a team's machine", theirs, ("machine",), mine["machine"], "machine"), ("a new field", theirs, ("later",), 1, "later"),
            ("a new field of an Epic", theirs, ("sessions", 0, "epic", "later"), 1, "sessions[0].epic.later"), ("of a command", theirs, ("sessions", 0, "command", "later"), 1, "sessions[0].command.later"),
            ("of the reporter", theirs, ("reporter", "machine"), 1, "reporter.machine")):
        got = breaks(base_, path, by)
        check("refused: " + name, isinstance(got, str) and got.startswith(wanted + " "), got)
        check("and what was sent is not repeated", "MARK" not in str(got), got)
    for rows, names in (("projects", ("was", "address", "servers", "later")), ("sessions", ("place", "details", "reason", "later")), ("ended", ("later",))):
        for name in names:
            got = breaks(theirs, (rows, 0, name), {} if name in ("place", "details") else "")
            check("refused for a team: %s of %s, empty too" % (name, rows), str(got).startswith("%s[0].%s " % (rows, name)), got)
    alone = copy.deepcopy(theirs)
    del alone["sessions"][0]["project"]
    check("refused: a team's session without a project", str(refused(alone)).startswith("sessions[0].project "), refused(alone))
    check("which the own server takes", refused(made(observed(session(project=None)), own)) is None)
    check("refused: more than a server takes", "1 MiB" in str(breaks(mine, ("gitName",), "x" * 1024 * 1024)), breaks(mine, ("gitName",), "x" * 1024 * 1024))
    check("refused: what JSON cannot hold", isinstance(breaks(mine, ("machine", "load", "cpu"), float("nan")), str))

    # ---- the checker of this self-test ----
    for name, path, by in (("a missing field", ("reporter",), {}), ("an unknown one", ("x",), 1), ("no kind", ("sessions", 0, "state"), "x"), ("a number out of range", ("machine", "load", "cpu"), 101),
                           ("a count that is none", ("machine", "cores"), 1.5), ("a number that is true", ("machine", "cores"), True), ("another version", ("v",), 2), ("a name too long", ("gitName",), "x" * 301),
                           ("an empty name", ("gitName",), ""), ("an id with a line break", ("sessions", 0, "id"), "a\n"), ("the id ..", ("projects", 0, "id"), ".."), ("too many", ("sessions",), mine["sessions"] * 201),
                           ("a time", ("ended", 0, "at"), "2027-01-01 10:00:00Z"), ("another type", ("ended",), {})):
        check("the checker sees " + name, _misfit(schema, spoiled(mine, path, by), schema) is not None)
    try:
        got = _misfit({"type": "string", "format": "x"}, "x", {})
    except ValueError as error:
        got = str(error)
    check("and passes over no part of a schema that it does not know", "format" in str(got), got)

    for line in failed[:40]:
        print("FAIL " + line[:600])
    print("watchbill_report selftest: %d/%d passed" % (ran[0] - len(failed), ran[0]))
    return 1 if failed else 0


def main(argv):
    if argv != ["--selftest"]:
        print("usage: watchbill_report.py --selftest", file=sys.stderr)
        return 2
    return selftest()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
