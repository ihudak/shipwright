#!/usr/bin/env python3
"""watchbill_report.py — what one Watchbill server is told: the report of contract/report.ts in shipwright-watchbill.

  watchbill_report.py --selftest

The reporter's other scripts load it by path. Here it is decided which of a machine's sessions, and what of them, each
server gets. It is the judgment alone: it reads no file and no clock, starts nothing, and changes nothing it was handed.

  build(...)                  the report for one server, or None where that server must get nothing
  goodbye(reporter, ended)    the smallest last report, where build gives none
  ends_for(server, ends, observed, told)    which ends the server may hear of, for both
  tried(told, report)         what the server may have, before each try to send that report
  remember(told, report, now) what the server has, once it accepted that report: build needs both the next time
  encode(report)              the report as it is sent, in bytes; nothing else writes one
  learnt(history, several, statuses, now)    what the snapshots teach of the accounts, for the next reports
  changed(before, report)     whether a report is worth sending at once
  refused(report)             why a report must not be sent, or None: the net behind build, which build never asks

A server that receives `everything` is the person's own: all sessions, with machine, place, details and reasons. One
that receives `work` is a team's. It gets the sessions whose project names its address in project.yml, and of them what
the table *What is sent to whom* (docs/what-is-sent.md there) promises for a team. What a team gets is put together
from named fields, in _shared and _identity; the rest is added for `everything` alone. So a field that is new in any of
the arguments reaches no team by itself.

Where it is in doubt whether a session is a team's, it is left out. A session goes to a team only where all of these hold:

  - the copy of project.yml in its own folder names the team's server (observed["copies"]), and is of the repository that
    the session's project is of;
  - the running process has read that folder (observed["read"]): what a state file says can be hours old;
  - the folder was read soon after the run began, or the key of the run's Epic or PRD was found in it (sure in
    watchbill_sessions.py): else it may have held another repository then;
  - no copy of the same repository that does not name the server is as new or newer. Such a copy names none or another,
    has another id, or is without project.yml. It counts in whatever folder it was read, whether a session is there or
    not, and also where that folder holds another repository by now. The same repository is one with the same address or
    id, or with the `addr:` id that the other had before.

  How old a copy is does not go by the time of its reading, but by the commit it was read from (tip), and for the one
  that names the server at most by the time at which that commit came here (moved). One that speaks against the server
  goes by newest, which watchbill_sessions.py explains. Where the one that names the server has no age, the other counts
  as newer.

An end goes by the same rule, with the folder and the project of its session. So two clones that disagree keep a project
from a team until the one with the older copy is fetched, or the newer one is the one that names the server.

Everybody who shares the project reads a session's `repo`, also on a server that receives everything. So it is a
repository of the run that gave the session its project, and of that run's family (repo in watchbill_sessions.py), and
nothing where that is not known. The one where the session works now stands in the details, and in `repo` where the session has no project, since its
person alone sees it then. A name that is a path, an address or nothing to look at is left out: a server would refuse the
whole report.

build takes:
  observed   what watchbill_sessions.observe returns. Nothing is told while blind_since is set or no list was read yet
  machine    what watchbill_machine.machine() gives, or None
  load       what its Load.value() gives, or None, with sessionsMemoryBytes beside it where that is known
  statuses   {session id: the snapshot of the status line}: {"at", "input", "branch", "added", "removed", "account",
             "plan", "route", "shipwright", "compact_at", "compact_off", "compact_set", "usage_at", "usage": [{"name", "percent",
             "resets_at", "note"}]}. One from before the session's present process counts as missing
  server     the server, as watchbill_store.servers() gives it: {"address", "key", "receives"}
  reporter   {"id", "seq", "version", "started"}, started being when this process began, and "bye": True in the last
             report of a reporter that ends
  git_name   the person's name in git, or None
  now        the time
  servers    all connected servers, in that form: a person's own server is told which of them get a project
  told       what tried or remember gave last for this server, None at first
  history    who was signed in and what is known of the accounts, as learnt gives it

What a team's server knows is not to be seen in observed. So the caller keeps `told` for each server's address, beside
observed in its state file, for every server alike:

  - before each try to send a report: told = tried(told, report), and the state file is written, as it is for seq;
  - once the server has accepted that report: told = remember(told, report, now). Not when it is built or sent, and not
    for None.

  {"sessions": [id], "ended": [id], "empty_since": float|None,   the ids in the last report that it accepted; when it
   "tried": {id: seq}}                                           accepted the first one without a session, else None;
                                                                 the sessions of reports that it may have taken since

With it a session that ended or left its project goes from the team's wall. While the server has or may have a session
and none is left, a report without sessions is built, for as long as the server is away and after a restart of the
reporter too; then for QUIET_SECONDS after the first such report was accepted; then None. An end is told to a team where
the server has heard of the session for certain, and where the session's last project is the team's: not of one that went
to another project while the server was away. observed holds an end for ten minutes. A server that is away for longer
learns from the empty report that the session is gone, and not how it ended.

After a start the folders are read one by one. Where told names a session whose folder is not read yet, also one that has
ended since, a team gets no report for START_SECONDS at most, so that the session does not go from its wall and come back,
or go without a word of its crash; then it gets one without the session and its end. The person's own server waits for nothing.

What cannot be sent is left out field by field. A field that the format requires takes the object with it, and no other
session. Text goes on one line, without control characters, and is cut to the 200 characters that a server keeps. Where
the report is larger than a server takes, the largest details go first, then the ends of summaries and titles, then the
longest names of repositories. Nothing depends on the system's time zone: a reason says `Usage limit`, and until when stands
in the details' limits, where the one that is full is always among them.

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
import unicodedata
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

SHORT_TEXT = 60      # of a summary and a title in a report that is too large
FREE_SECONDS = 86400  # how long a limit that has started again is still told of
START_SECONDS = 60   # how long a team's wall waits for the folders after a start
MOST_TEXT = 200      # what a server keeps of a text or a name; the contract lets more through
QUIET_SECONDS = 600  # how long a team's server is told that no session is left
LAST_TIME = 253402300799  # the end of the year 9999

BREAK_RE = re.compile(r"[\t\n\v\f\r\x85\u2028\u2029]+")
CONTROL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f\ud800-\udfff\ufeff]")  # halves of a character too, and U+FEFF, a blank to a browser

# what Unicode says can be passed over where it cannot be shown (Default_Ignorable_Code_Point): no category of its own has all
IGNORABLE_RE = re.compile("[\u034f\u115f\u1160\u17b4\u17b5\u180b-\u180f\u2065\u3164\ufe00-\ufe0f\uffa0\ufff0-\ufff8\U000e0000-\U000e0fff]")

KINDS = ("interactive", "background")
STATES = ("working", "needs-you", "done", "stopped")
LIMIT = "rate_limit"
# the error words of Claude Code's StopFailure hook; any other is an Error
FAILURES = dict({word: "Error from the API" for word in ("server_error", "invalid_request", "model_not_found", "max_output_tokens",
                                                         "billing_error", "account_on_hold")},
                **{word: "Needs a new sign-in" for word in ("authentication_failed", "oauth_org_not_allowed", "cloud_credential_error")})
LIMITS = (("five_hour", "5h"), ("seven_day", "7d"), ("spend_limit", "spend"))  # named as the status line names them
MONEY = "usage"  # so it names the monthly budget in the plan usage
WINDOW_RE = re.compile(r"(5h|7d)(?:-(.+))?")
CURRENCY_RE = re.compile(r"[A-Za-z]{3}")

# what moves all the time while a session works: no reason to send a report before its minute is over
RUNNING = ("tokensIn", "tokensOut", "contextPercent", "compactAt", "costUsd", "limits", "limitsAt", "runningMs")


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


store = _load("watchbill_store")
sessions = _load("watchbill_sessions")
accounts = _load("watchbill_account")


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


def _unseen(character):
    """Whether nothing of the character is to be seen: a control or format character, or one that Unicode does not know yet."""
    return unicodedata.category(character) in ("Cc", "Cf", "Cn") or bool(IGNORABLE_RE.match(character))


def _name(value):
    """The text, or "" where nothing of it is to be seen. U+2800 is a blank in the writing of the blind."""
    text = _text(value)
    return text if any(not (_unseen(c) or c.isspace() or c == "\u2800") for c in text) else ""


def _is_place(name):
    """Whether it looks like a path or an address, and no name."""
    seen = "".join(c for c in name if not _unseen(c)).strip()
    return bool(re.search(r"[/\\:]", name)) or seen.startswith("~") or seen in (".", "..")


def _repo(value):
    """The name of a repository, or "" where it is none: a server refuses the whole report for one."""
    name = _name(value)
    return "" if _is_place(name) else name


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
    name, started, ended = _name(command.get("name")), _time(command.get("started")), _time(command.get("ended"))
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
    # once it has a project, others can read it: then only the repository of the run that gave it the project
    repo = _repo(session.get("repo") if project else session.get("here"))
    found.update(_kept({"project": project, "repo": repo, "epic": _kept({"key": key, "title": title}) if key else None, "command": command}))
    return found


# ==== what its person alone may know ====

def _snapshot(value, session):
    """The snapshot, or an empty one where it is damaged or from before the session's present process."""
    value, started = _dict(value), session.get("started")
    at = value.get("at")
    if not _between(at, 0, LAST_TIME) or _between(started, at + 1, LAST_TIME):  # the time of a snapshot is in whole seconds
        return {}
    return value


def _limits(snapshot, now, kind):
    """[(name, percent, when it starts again or None, the other fields)]. One that has started again since goes on for
    FREE_SECONDS as it was: a page makes of it that the limit is free again, which is what a person waits for. kind: that of
    the account (watchbill_account.py), or ""."""
    rates, found = _dict(_dict(snapshot.get("input")).get("rate_limits")), {}
    given = [(name, _dict(rates.get(key)), "used_percentage") for key, name in LIMITS]
    given += [(_text(_dict(usage).get("name")), _dict(usage), "percent") for usage in _list(snapshot.get("usage"))]
    for name, limit, field in given:
        percent, resets = _percent(limit.get(field)), limit.get("resets_at")
        resets = resets if _between(resets, 0, LAST_TIME) else None
        last = found.get(name)  # a window of the input is there again in the plan usage, which can have the one after it
        if name and percent is not None and (last is None or last[2] is not None and last[2] <= now and resets is not None and resets > last[2]):
            found[name] = (name, percent, resets, limit)
    found = [one for one in found.values() if one[2] is None or now - one[2] < FREE_SECONDS]
    # the plan usage's money is all that a seat of an organization has, and comes on top of the hours and days of any other
    # plan. Where these are not known, a month alone would say that all work stops with it
    alone = kind != accounts.SEAT and not {"5h", "7d"} & {name for name, *_ in found}
    return [(name, percent, resets, _about(name, limit, alone)) for name, percent, resets, limit in found]


def _about(name, limit, alone):
    """What the limit is of, as far as that is known, and what no other field says, as a note. The names are those that the
    status line makes: 5h, 7d, 7d-opus, usage, spend. alone: whether the money of a plan stands without its hours and days."""
    match = WINDOW_RE.fullmatch(name)
    window, model = match.groups() if match else ("", "")
    period = "monthly" if name == MONEY else _text(limit.get("period"))
    if not match and period == "monthly" and not (name == MONEY and alone):
        window = "month"
    # the input has its amounts in dollars, and the plan usage names the currency of its own
    named = limit.get("currency") if "currency" in limit else "USD"
    currency = named.upper() if isinstance(named, str) and CURRENCY_RE.fullmatch(named) else ""
    spent, budget = (_number(limit.get(field, limit.get(other)), MOST_AMOUNT) if currency else None for field, other in (("spent", "used_usd"), ("budget", "limit_usd")))
    note = _text(limit.get("note"))
    if spent is not None and budget is not None:
        note = "" if window else period  # the text of the status line has the amounts once more
    return {"window": window, "model": model and model[0].upper() + model[1:], "spent": spent, "budget": budget, "note": note,
            "currency": currency if currency != "USD" and (spent, budget) != (None, None) else ""}


def _reason(session):
    """Why it waits for its person or has stopped. It can tell of a person's limits, so it stands in no other field."""
    if session.get("state") == "needs-you":
        return _text(session.get("reason"))
    failure = session.get("failure")
    if session.get("state") != "stopped" or not isinstance(failure, str):
        return ""
    if failure != LIMIT:
        return FAILURES.get(failure, "Error")
    return "Usage limit"  # until when, a page says from the details, in the zone of who looks: a container has one of its own


def learnt(history, several, statuses, now):
    """The history of watchbill_account.py with what these sessions, all that are open, teach of the accounts."""
    return accounts.learnt(history, _drawn(several, statuses), now)


def _drawn(several, statuses):
    """The sessions as watchbill_account.py takes them. Where Claude Code's list gave no time of the start, started is when
    the session was first seen, and marks_from is earlier: then nobody knows when it began."""
    return {session["id"]: (session.get("started") if session.get("marks_from") == session.get("started") else None,
                            accounts.drawn(_snapshot(_dict(statuses).get(session["id"]), session))) for session in several if _id(session.get("id"))}


def _details(session, snapshot, limits):
    """All that the status line shows, as far as the contract knows it."""
    given = _dict(snapshot.get("input"))

    def of(part, name):
        return _dict(given.get(part)).get(name)

    typed, off = session.get("typed") is True, _flag(snapshot.get("compact_off"))
    if len(limits) > MOST_LISTED:  # what a session waits for is among those that are sent
        full = [limit for limit in limits if limit[1] >= 100][:MOST_LISTED]
        limits = full + [limit for limit in limits if limit[1] < 100][:MOST_LISTED - len(full)]
    return _kept({
        "repo": _repo(session.get("here")),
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
        "compactAt": None if off is True else _count(snapshot.get("compact_at")),
        "autoCompact": None if off is None else not off,
        "compactSet": None if off is True else _count(snapshot.get("compact_set")),  # where another one is in force: a warning
        "tokensIn": _count(of("context_window", "total_input_tokens")),
        "tokensOut": _count(of("context_window", "total_output_tokens")),
        "costUsd": _number(of("cost", "total_cost_usd"), MOST_AMOUNT),
        "model": _text(of("model", "display_name")),
        "effort": _text(of("effort", "level")),
        "thinking": _flag(of("thinking", "enabled")),
        "agent": _text(of("agent", "name")),
        "limits": [_kept(dict(about, name=name, percent=percent, resetsAt=_time(at))) for name, percent, at, about in limits],
        "limitsAt": _time(snapshot.get("at")) if limits else None,
        "claudeVersion": _text(given.get("version")),
        "shipwrightVersion": _text(snapshot.get("shipwright")),
        "name": _text(session.get("name")) if typed else "",
        "title": "" if typed else _text(session.get("title")),
        "runningMs": _count(of("cost", "total_duration_ms")),
    })


def _private(session, snapshot, account, now):
    """account: what accounts.of has for the session, or None. The account and the plan that the snapshot names are those of
    whoever was signed in when it was drawn, and so is its plan usage: they are not sent for another account, or for none."""
    if not (account and account["usage"]):
        snapshot = dict(snapshot, usage=[])
    details = _details(session, snapshot, _limits(snapshot, now, account["kind"] if account else ""))
    if account:
        details.update(_kept(dict({name: _text(account[name]) for name in accounts.NAMES}, accountId=account["id"])))
    else:
        details.update(_kept({"account": _text(snapshot.get("route"))}))  # how it is paid, as the status line draws it
    return _kept({"reason": _reason(session), "place": _named(session)[0], "details": details})


def _machine(machine, load):
    """The machine with its load, each part left out where a field that it needs cannot be sent."""
    machine, load, box = _dict(machine), _dict(load), _dict(_dict(machine).get("container"))
    found = {"name": _text(machine.get("name")), "os": _text(machine.get("os")), "arch": _text(machine.get("arch")),
             "cores": _count(machine.get("cores")), "memoryBytes": _number(machine.get("memoryBytes"))}
    if len(_kept(found)) < len(found):
        return None
    found.update(_kept({"diskBytes": _number(machine.get("diskBytes"))}))
    name = _text(box.get("name"))
    if name:
        found["container"] = _kept({"name": name, "version": _text(box.get("version")), "mode": _text(box.get("mode")),
                                    "cpus": _number(box.get("cpus"), MOST_AMOUNT), "memoryBytes": _number(box.get("memoryBytes"))})
    parts = {name: _percent(load.get(name)) for name in ("cpu", "memory", "disk")}
    if None not in parts.values() and load.get("seenFrom") in ("host", "vm"):
        found["load"] = _kept(dict(parts, seenFrom=load["seenFrom"], sessionsMemoryBytes=_number(load.get("sessionsMemoryBytes"))))
    return found


# ==== whose a session is ====

def _names(project, address):
    """Whether it is a project of project.yml, and names the server of this address."""
    ident = _id(project.get("id"))
    return bool(ident) and not ident.startswith(PRIVATE) and store.address_form(project.get("server")) == address


def _one_repository(one, other):
    """By the address, the id, and the `addr:` id that one of them had before."""
    return bool(one.get("address")) and one.get("address") == other.get("address") or bool(_known_by(one) & _known_by(other))


def _known_by(project):
    return {ident for ident in (_id(project.get("id")), _id(project.get("was"))) if ident}


def _copy_of(holder, observed):
    """The copy of the folder that a session or an end was in last, or an empty one."""
    specs = holder.get("specs")
    return _dict(_dict(observed.get("copies")).get(specs)) if isinstance(specs, str) else {}


def _of_team(several, observed, address):
    """Those of the sessions or ends that the server of this address may know of. The module's docstring has the rule."""
    address = store.address_form(address)
    if address is None:
        return []  # else it would be that of every project that names no server
    against = []  # (the project, how new it is) of each copy that does not name the server
    for copy_ in list(_dict(observed.get("copies")).values()) + _list(observed.get("left")):
        project, tip, newest = (_dict(copy_).get(key) for key in ("project", "tip", "newest"))
        if _dict(project) and not _names(project, address):
            against.append((project, max((age for age in (tip, newest) if _between(age, 0, LAST_TIME)), default=float("inf"))))
    found = []
    for holder in several:
        held, own = _dict(holder.get("project")), _copy_of(holder, observed)
        project, tip, moved = _dict(own.get("project")), own.get("tip"), own.get("moved")
        tip = tip if _between(tip, 0, LAST_TIME) else 0
        if _between(moved, 0, LAST_TIME):
            tip = min(tip, moved)  # a commit from a clock that is ahead is no newer than its coming here
        if not (held and holder.get("sure") is True and holder["specs"] in _list(observed.get("read"))):
            continue
        if not (_names(project, address) and held.get("address") == project.get("address")):
            continue
        if all(tip > age for other, age in against if _one_repository(project, other)):
            found.append(holder)
    return found


def _reached(several, observed, servers):
    """[(the address of a server, the ids of the projects that it gets, or None where it gets all)]"""
    found = []
    for server in servers:
        address = _address(server["address"])
        if address and server["receives"] == "everything":
            found.append((address, None))
        elif address:
            found.append((address, {_copy_of(session, observed)["project"]["id"] for session in _of_team(several, observed, address)}))
    return found


def _told(value):
    """What tried or remember gave, or as of a server that has heard of nothing where it is damaged."""
    value = _dict(value)
    since = value.get("empty_since")
    return {"sessions": [sid for sid in _list(value.get("sessions")) if _id(sid)], "ended": [sid for sid in _list(value.get("ended")) if _id(sid)],
            "empty_since": since if _between(since, 0, LAST_TIME) else None,
            "tried": {sid: seq for sid, seq in _dict(value.get("tried")).items() if _id(sid) and _between(seq, 0, MOST_COUNT)}}


def tried(told, report):
    """told before a try to send the report: whatever becomes of it, the server may have its sessions from now on."""
    told, seq = _told(told), report["reporter"]["seq"]
    told["tried"].update({session["id"]: seq for session in report["sessions"]})
    return told


def remember(told, report, now):
    """What the server has, now that it accepted this report: see the module's docstring. Every report before this one is
    settled with it, since the server takes none with a lower seq any more."""
    told = _told(told)
    since = told["empty_since"]
    return {"sessions": [s["id"] for s in report["sessions"]], "ended": [e["id"] for e in report["ended"]],
            "empty_since": None if report["sessions"] else now if since is None else since,
            "tried": {sid: seq for sid, seq in told["tried"].items() if seq > report["reporter"]["seq"]}}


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


def encode(report):
    """The report as it is sent. ValueError where it holds what JSON or UTF-8 cannot."""
    return json.dumps(report, allow_nan=False, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _fit(report):
    """Makes the report as small as a server takes it: first without the largest details, one after the other, so that one
    odd session does not cost the others; then with the start of each summary and title alone; then without the longest
    names of repositories, since the start of one can be the name of another."""
    def without(field):
        """Whether it is small enough once the largest of these fields are gone."""
        size = len(encode(report))
        for length, i in sorted(((len(encode(s[field])), i) for i, s in enumerate(report["sessions"]) if field in s), reverse=True):
            if size <= MOST_BYTES:
                break
            del report["sessions"][i][field]
            size -= length
        return size <= MOST_BYTES

    if not without("details"):
        for session in report["sessions"]:
            for holder, name in ((session, "summary"), (session.get("epic", {}), "title")):
                if name in holder:
                    holder[name] = holder[name][:SHORT_TEXT].rstrip()
        without("repo")


def _too_early(holders, observed, told, started, now):
    """Whether a team's wall still holds one of these sessions, or ends, whose folder this process has not read, shortly
    after its start."""
    if not 0 <= now - started < START_SECONDS:
        return False
    named, read = {*told["sessions"], *told["tried"]}, _list(observed.get("read"))
    return any(_id(one.get("id")) in named and _dict(one.get("project")) and one.get("specs") not in read for one in holders)


def ends_for(server, ends, observed, told):
    """Those of the ends that the server may hear of: its person's own all of them, a team's those of its sessions that it
    has heard of for certain. build goes by it, and whoever says goodbye for a reporter that is gone."""
    ends = [end for end in ends if isinstance(end, dict)]
    if server.get("receives") == "everything":
        return ends
    told = _told(told)
    known = set(told["sessions"] + told["ended"])
    return [end for end in _of_team(ends, observed, server.get("address")) if _id(end.get("id")) in known]


def build(observed, machine, load, statuses, server, reporter, git_name, now, *, servers, told, history):
    """The report for the one server, or None where it must get nothing. The module's docstring says what each argument is."""
    observed = _dict(observed)
    if observed.get("blind_since") is not None or observed.get("read_at") is None:
        return None
    everything = server.get("receives") == "everything"  # whatever else it says, it gets what a team gets
    shown = [session for session in _dict(observed.get("sessions")).values() if _dict(session).get("shown") is True]
    ends = [end for end in _list(observed.get("ended")) if isinstance(end, dict)]
    told, reached = _told(told), []
    if everything:
        reached = _reached(shown, observed, servers)
    elif _too_early(shown + ends, observed, told, reporter["started"], now):
        return None
    else:
        shown = _of_team(shown, observed, server.get("address"))
    ends = ends_for(server, ends, observed, told)

    whose = accounts.of(history, _drawn(shown, statuses), now) if everything else {}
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
            entry.update(_private(session, _snapshot(_dict(statuses).get(session["id"]), session), whose.get(session["id"]), now))
        entries.append(entry)
        age = _number(_copy_of(session, observed).get("tip")) or 0, entry["startedAt"], entry["id"]  # a steady choice between two of one age
        if project and (project["id"] not in projects or age > projects[project["id"]][0]):
            if everything:
                where = [address for address, ids in reached if ids is None or project["id"] in ids]
                project.update(_kept({"was": _id(held.get("was")), "address": _address(held.get("address")), "servers": where[:MOST_SERVERS]}))
            projects[project["id"]] = (age, project)

    ended = _ends(ends)
    if not (everything or entries or ended or told["sessions"] or told["tried"]):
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
    _fit(report)
    return report


def goodbye(reporter, ended=()):
    """The smallest last report, for where build has none to give. reporter is as build takes it, with the "scope" of its
    other reports to this server beside it: one that got `everything` and is told `work` forgets the machine. ended: what
    ends_for gives."""
    return {"v": VERSION, "projects": [], "sessions": [], "ended": _ends(ended),
            "reporter": {"id": reporter["id"], "seq": reporter["seq"], "version": _text(reporter["version"]),
                         "scope": "everything" if reporter.get("scope") == "everything" else "work", "bye": True}}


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
        "sessions": {"id": {}, "kind": {}, "state": {}, "since": {}, "startedAt": {}, "summary": {}, "project": {}, "repo": {},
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


def _all_names(report):
    """(path, name) of each name of which something has to be left when spaces are taken off."""
    machine = report.get("machine", {})
    for path, holder in (("machine", machine), ("machine.container", machine.get("container", {}))):
        if holder:
            yield path + ".name", holder["name"]
    for i, project in enumerate(report["projects"]):
        yield "projects[%d].name" % i, project["name"]


def _read_at_a_glance(report):
    """(path, name) of each name of which something has to be seen."""
    for i, session in enumerate(report["sessions"]):
        for path, holder, name in ((".command.name", session.get("command", {}), "name"), (".repo", session, "repo"), (".details.repo", session.get("details", {}), "repo")):
            if name in holder:
                yield "sessions[%d]%s" % (i, path), holder[name]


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
    for path, name in _all_names(report):
        if not _text(name):
            return path + " is blank"
    for path, name in _read_at_a_glance(report):
        if not _name(name):
            return path + " is blank"
        if path.endswith("repo") and _is_place(name):
            return path + " is a path or an address, and no name"
    for path, at in _times(report):
        if not _real(at):
            return path + " is a time that does not exist"
    try:
        size = len(encode(report))
    except ValueError:
        return "the report holds a number or a text that is none"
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
    reporter = {"id": "4c1a8f3e-92d7-4b05-bc6e-27a0f5d1983b", "seq": 7, "version": "1.213.0", "started": T - 9000}
    machine = {"name": "MARK-workstation", "os": "MARK-openSUSE", "arch": "MARK-x86_64", "cores": 4242, "memoryBytes": 42420001, "diskBytes": 42420004,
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
                     "title": "MARK title of " + sid, "command": command(), "unit": unit, "project": orchard, "specs": "/home/ana/FOLDER-OF-SPECS/" + sid, "sure": True, "waits": False, "timely": [],
                     "repo": "orchard-app", "here": "MARK-here", "held": None, "work": [], "followed": [T, T], "newest": None}, **more)

    def end(sid, at=T, how="closed", project=orchard):
        return {"id": sid, "how": how, "at": at, "project": project, "specs": "/home/ana/FOLDER-OF-SPECS/" + sid, "sure": True}

    def observed(*several, **more):
        """What observe returns, each session's folder read and of one age."""
        ended = more.get("ended")
        copies = {one["specs"]: {"project": one["project"], "tip": T - 5000, "moved": None, "newest": T - 5000, "since": None}
                  for one in [*several, *(ended if isinstance(ended, list) else ())] if isinstance(one, dict) and isinstance(one.get("project"), dict) and isinstance(one["specs"], str)}
        return dict({"copies": copies, "left": [], "read": list(copies), "v": 1, "sessions": {s["id"]: s for s in several}, "ended": [], "blind_since": None, "blind_from": None,
                     "read_at": T, "called_at": T, "keep": {}, "helpers": {}, "parted": {}}, **more)

    def snapshot(**more):
        return dict({"at": T - 42, "branch": "MARK-branch", "added": 42421, "removed": 42422, "account": "MARK-account", "plan": "MARK-plan", "route": "", "shipwright": "MARK-1.212.1", "usage_at": T - 100, "compact_at": 424201, "compact_off": False, "compact_set": 424202,
                     "usage": [{"name": "5h", "percent": 1, "resets_at": None, "note": ""},
                               {"name": "7d-opus", "percent": 42.42, "resets_at": T + 9000, "note": "MARK-note"}],
                     "input": status_input()}, **more)

    # the sign-in, as the reporter has read it
    SIGNED_IN = {"organization": "MARK-organization", "account": "MARK-account", "plan": "MARK-plan", "kind": "claude_max", "ends": []}

    def past(*read, changed=None, one=None, **accounts_):
        """A history: these lines, each (id, first, last), and these accounts beside the one of the marks."""
        return {"read": [{"id": ident, "first": first, "last": last, "start": False} for ident, first, last in read], "accounts": dict({"4242424242424242": SIGNED_IN}, **accounts_), "changed": changed, "one": one}

    signed_in = past(("4242424242424242", T - 9000, T + 3600))

    def status_input(**more):
        return dict({"session_id": "a", "session_name": "MARK", "version": "MARK-2.1.358", "transcript_path": "/MARK", "cwd": "/MARK",
                     "workspace": {"current_dir": "/home/ana/MARK-now", "project_dir": "/MARK", "added_dirs": ["/home/ana/MARK-specs"], "git_worktree": "MARK-tree"},
                     "model": {"id": "MARK", "display_name": "MARK-Opus"}, "effort": {"level": "MARK-high"}, "thinking": {"enabled": False}, "agent": {"name": "MARK-agent"},
                     "context_window": {"used_percentage": 42.5, "total_input_tokens": 42423, "total_output_tokens": 42424, "context_window_size": 424200},
                     "cost": {"total_cost_usd": 42.4242, "total_duration_ms": 4242000.7, "total_lines_added": 42425, "total_lines_removed": 42426},
                     "rate_limits": {"five_hour": {"used_percentage": 42, "resets_at": T + 3600}, "seven_day": {"used_percentage": 43.5, "resets_at": T + 86400 * 3},
                                     "spend_limit": {"used_percentage": 104.2, "used_usd": 42.424, "limit_usd": 500, "period": "monthly"}}}, **more)

    def rates_of(week):
        return status_input(rate_limits={"seven_day": {"used_percentage": 1, "resets_at": week}})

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
                     server=server, reporter=reporter, git_name="Ana", now=now, servers=servers, told=told, history=signed_in)
        given.update(more)
        before = copy.deepcopy(given)
        report = build(**given)
        check("nothing that was handed in is changed", repr(given) == repr(before))
        if report is not None:
            wrong = fault(report)
            check("a server takes the report", wrong is None, wrong)
            check("its ends are those that ends_for gives to whoever asks", report["ended"] == _ends(ends_for(server, _list(now_observed.get("ended")), now_observed, told)), report["ended"])
            check("no report, of no scope, holds the specs folder", "FOLDER-OF-SPECS" not in json.dumps(report), report)
        return report

    def elsewhere(ident, **more):
        """A project of another repository that names the team's server too."""
        return dict(orchard, **dict({"id": ident, "address": "x/" + ident, "was": "addr:" + ident}, **more))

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
                      "summary": "design, Export of reading lists", "project": "p-orchard", "repo": "orchard-app", "epic": {"key": "ORCH-010-02", "title": "Export of reading lists"},
                      "command": {"name": "design", "works": True, "startedAt": "2027-01-01T10:30:00Z"}}],
        "ended": []}, got)
    everywhere = observed(session(state="needs-you", reason="MARK reason"), session("b", project=lantern, unit={"key": "MARK-1", "title": "MARK"}),
                          session("c", project=bookstore, typed=True, name="MARK c", title=""), session("e", state="stopped", failure="rate_limit"),
                          session("f", typed=True, name="S42D42P42 reading lists", title=""),
                          ended=[end("MARK-gone"), end("g", how="crashed")])
    got = made(everywhere, told={"sessions": ["a", "g"], "ended": [], "empty_since": None})
    text = json.dumps(got)
    check("the marked report holds its sessions", listed(got) == ["a", "e", "f"] and [e["id"] for e in got["ended"]] == ["g"], got)
    check("nothing private is anywhere in it", not re.search("MARK|424|home.example|addr:|everything|10:39:18|accountId|organization|limitsAt|compact", text), text)
    full = json.dumps(made(everywhere, own))
    for word in ("MARK-workstation", "MARK-here", "MARK-branch", "MARK-account", "MARK-gone", "MARK reason", "MARK title of a", "Lantern MARK", "42.4242", "42420003", "MARK-board",
                 "4242424242424242", "MARK-organization", "10:39:18", "accountId", "limitsAt", "compactAt", "autoCompact", "compactSet"):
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
        got = made(observed(session(project=dict(orchard, server=named)), session("z", project=elsewhere("p-z"))))
        check("project.yml names " + name, listed(got) == (["a", "z"] if wanted else ["z"]), got)
    for address in (None, "", "x", 3, [TEAM]):
        got = made(observed(session(project={k: v for k, v in orchard.items() if k != "server"}), session("b", project=elsewhere("p-b", server=address))), dict(team, address=address))
        check("a server with the address %r gets nothing, least of all a project that names none" % (address,), got is None, got)
    for name, project in (("no project.yml", dict(lantern, server=TEAM)), ("no id", dict(orchard, id=None)), ("an id with a space", dict(orchard, id="a b")),
                          ("the id ..", dict(orchard, id="..")), ("no name", dict(orchard, name="")), ("a blank name", dict(orchard, name=" \n\ufeff")), ("no dict", "p-orchard")):
        check("a project with %s is no team's" % name, made(observed(session(project=project))) is None)
    for receives in ("Everything", None, True, "all"):
        got = made(observed(session()), dict(own, address=TEAM, receives=receives))
        check("a server that does not say `everything` gets what a team gets: %r" % (receives,), got and got["reporter"]["scope"] == "work" and "machine" not in got, got)
    check("one that was seen once is not told yet", made(observed(session(shown=False, readings=1))) is None)
    check("nor to the own server", listed(made(observed(session(shown=False, readings=1)), own)) == [])

    # ---- which copy of project.yml counts, through observe ----
    class Rounds:
        """A machine, and a team's server, in rounds of 5 seconds. What look would give goes through observe, and the state
        through JSON in every round."""

        def __init__(self):
            self.now, self.started, self.seq, self.state, self.told = T, T - 9000, 0, {}, None
            self.folders, self.runs, self.lost = {}, {}, False

        def gives(self, specs, project, tip=None, moved=None):
            """What the folder gives from now on."""
            self.folders[specs] = dict({"project": project, "tip": tip}, **({"moved": moved} if moved else {}))

        def run(self, sid, specs, title="reading lists", key="ORCH-1-01", command="design", ago=0, found=False):
            unit = {"key": key, "title": title, "found": found} if key else None
            self.runs.setdefault(sid, []).append({"command": command, "started": self.now - ago, "unit": unit, "specs": specs})

        def restart(self, after=5):
            """Another process: it has read no folder yet."""
            self.now += after
            self.started, self.folders = self.now, {}

        def go(self, rounds=1, server=team):
            """The last report."""
            for _ in range(rounds):
                self.now += 5
                running = [{"sessionId": sid, "pid": 100 + ord(sid[0]), "kind": "interactive", "cwd": "/w", "name": "", "startedAt": int(T * 1000) - 9000, "status": "busy"} for sid in self.runs]
                runs = {sid: [dict(run, project=(self.folders.get(run["specs"]) or {}).get("project")) for run in runs] for sid, runs in self.runs.items()}
                seen = {"agents": running, "why": None, "alive": {one["pid"] for one in running}, "helper": set(), "typed": set(), "starts": {"a": T * 2}, "ends": {}, "failures": {}, "booted": 0.0,
                        "runs": runs, "projects": self.folders}
                self.state = json.loads(json.dumps(sessions.observe(self.state, seen, self.now), allow_nan=False))
                self.seq += 1
                report = made(self.state, server, self.now, json.loads(json.dumps(self.told)), reporter=dict(reporter, seq=self.seq, started=self.started))
                if report and server is team:
                    self.told = tried(self.told, report)
                    if not self.lost:
                        self.told = remember(self.told, report, self.now)
            return report

        def theirs(self, rounds=1):
            return listed(self.go(rounds)) or []

    gone = {k: v for k, v in orchard.items() if k != "server"}
    deleted = {"id": orchard["was"], "name": "orchard", "address": orchard["address"]}
    OLD, NEW = "/c/old", "/c/new"

    def two(project=gone, own=100.0, other=200.0, **more):
        """a in a clone that names the team, b in one that gives this project."""
        world = Rounds()
        world.gives(OLD, orchard, own)
        world.gives(NEW, project, other, **more)
        world.run("a", OLD)
        world.run("b", NEW)
        return world

    world = two()
    check("server: taken out in the newer clone: not theirs while b lives", [world.theirs() for _ in range(5)] == [[]] * 5)
    del world.runs["b"]
    check("nor when b has ended", [world.theirs() for _ in range(200)] == [[]] * 200)
    world.restart()
    world.gives(OLD, orchard, 100.0)
    check("nor after a restart", [world.theirs() for _ in range(30)] == [[]] * 30)
    world.gives(OLD, orchard, 300.0)
    check("but with a commit that has the server again", world.theirs() == ["a"])
    world = two()
    world.go(3)
    world.gives("/c/other", lantern, 50.0)
    world.run("b", "/c/other", "Secret rest", "LAMP-4-05")
    check("nor when b went to another project", [world.theirs() for _ in range(5)] == [[]] * 5)
    world = two(project=orchard)
    check("both name it: both are theirs", world.theirs(3) == ["a", "b"])
    world.gives(NEW, gone, 200.0)  # git fails for the folder of a: it gives what it gave before
    check("read later for b alone: neither is", world.theirs() == [])
    world = two(own=200.0, other=100.0, project=deleted)
    check("the older clone has no server yet: a is theirs, b is not", world.theirs(3) == ["a"])
    world.gives(NEW, orchard, 200.0)
    check("fetched: b too", world.theirs() == ["a", "b"])

    for name, project in (("names no server", gone), ("has no project.yml", deleted), ("names another server", dict(orchard, server=OTHER)), ("has another id and no server", dict(gone, id="p-new")),
                          ("has another id and names another server", dict(orchard, id="p-new", server=OTHER)), ("lies at another address, with the id", dict(gone, address="ssh-alias/orchard", was="addr:alias")),
                          ("lies at the same address, and shares no id", {"id": "p-other", "name": "x", "address": orchard["address"]}),
                          ("lies at another address, with its addr: id", {"id": orchard["was"], "name": "x", "address": "y/z"})):
        for ours, other, wanted in ((100.0, 200.0, []), (100.0, 100.0, []), (200.0, 100.0, ["a"]), (None, 100.0, []), (100.0, None, []), (None, None, [])):
            got = two(project, ours, other).theirs(50)
            check("for 50 rounds a copy that %s, of %r against %r" % (name, other, ours), got == wanted, got)
    check("a copy of another repository says nothing", two(elsewhere("p-x", server=OTHER)).theirs(3) == ["a"])

    # a branch that was put back to an older commit
    world = two(other=200.0)
    world.go(3)
    world.gives(NEW, orchard, 100.0)
    check("the folder that spoke against it gives the older commit, which names it: theirs again", world.theirs() == ["a", "b"])
    world = two(project=orchard, own=200.0, other=200.0)
    check("put back to a time before the server: theirs", world.theirs(3) == ["a", "b"])
    world.gives(NEW, gone, 50.0)
    check("until one folder gives the older commit", world.theirs(3) == [])
    world = two(own=200.0, other=50.0, moved=250.0)
    check("a clone made after that: its commit is older, and it is right", world.theirs(3) == [])
    world = Rounds()
    world.gives(OLD, orchard, 900.0, 300.0)
    world.gives(NEW, gone, 200.0, 400.0)
    world.run("a", OLD), world.run("b", NEW)
    check("a commit from a clock that is ahead is no newer than its coming here", world.theirs(3) == [])

    # a copy without an age, as of a clone of one branch alone: it speaks as of its first reading
    world = two(deleted, other=None)
    check("a clone without origin's default branch: nothing is told", world.theirs(50) == [])
    world.gives(OLD, orchard, T + 4.0)
    check("nor with a commit from before it was read first", world.theirs() == [])
    world.gives(OLD, orchard, T + 100.0)
    check("but with the next one", world.theirs() == ["a"])
    del world.runs["b"]
    world.restart()
    world.gives(OLD, orchard, T + 100.0)
    check("and so it stays", world.theirs(30) == ["a"])

    # a folder that holds another repository by now
    world = two()
    world.go(3)
    world.gives(NEW, lantern, 500.0)
    del world.runs["b"]
    check("what the folder said of the one before still counts", [world.theirs() for _ in range(5)] == [[]] * 5)
    for name, over in (("idle", True), ("with its run", False)):
        world = Rounds()
        world.gives(OLD, lantern, 100.0)
        world.run("a", OLD, "Secret rest", "LAMP-4-05")
        world.go(3)
        if over:
            world.runs["a"] = []
        world.gives(OLD, orchard, 200.0)
        got = [world.go() for _ in range(20)]
        check("the folder of a private project becomes a team's, the session %s: nothing of it is told" % name, got == [None] * 20, got[0])
        got = first(world.go(server=own))
        check("nor of the run on the own server, %s" % name, got.get("id") == "a" and not {"project", "epic", "command"} & set(got), got)
        world.run("a", OLD)
        got = first(world.go(2))
        check("a new run is the team's, %s" % name, got.get("epic") == {"key": "ORCH-1-01", "title": "reading lists"} and got["project"] == "p-orchard", got)
    world = Rounds()
    world.run("a", OLD)
    world.go(13)
    world.gives(OLD, orchard, 100.0)
    check("a folder that was read long after the run began: who knows what it held then", world.theirs(5) == [] and first(world.go(server=own)).get("project") == "p-orchard")

    # a team's server is connected while sessions run: the first reading comes an hour after the run began
    def connected(**more):
        world = Rounds()
        world.run("a", OLD, ago=3600, **more)
        check("nothing before the folder was read", world.theirs(2) == [])
        world.gives(OLD, orchard, 100.0)
        return world

    got = connected(found=True).go()
    check("its key stands in that repository: told in the first report after the reading, with its title", listed(got) == ["a"] and first(got)["epic"] == {"key": "ORCH-1-01", "title": "reading lists"}
          and first(got)["summary"] == "design, reading lists", got)
    for name, more in (("a key that is not found", dict(title="")), ("no key", dict(key=None, command="ready")), ("a key of another repository, private before", dict(key="LAMP-4-05", title=""))):
        world = connected(**more)
        check("%s: not told" % name, world.theirs(30) == [], name)
        world.runs["a"] = []
        world.run("a", OLD, title="")
        check("%s: but the next command is" % name, world.theirs() == ["a"], name)
    world = Rounds()
    world.gives(OLD, lantern, 100.0)
    world.run("a", OLD, "Secret rest", "LAMP-4-05", found=True)
    world.go(3)
    world.gives(OLD, orchard, 200.0)
    check("a private run whose folder holds the team's repository now: not told, whatever was found", world.theirs(30) == [])

    # after a start
    def restarted(after=5):
        world = Rounds()
        world.gives(OLD, orchard, 100.0)
        world.run("a", OLD)
        check("theirs before the restart", world.theirs(2) == ["a"])
        world.restart(after)
        return world

    world = restarted()
    got = world.go()
    check("its folder is not read yet: no report at all", got is None, got)
    check("the own server waits for nothing", listed(world.go(server=own)) == ["a"])
    world.gives(OLD, orchard, 100.0)
    check("read: there it is, and it was never gone", world.theirs() == ["a"])
    world = restarted(after=8 * 3600)
    world.go()
    world.gives(OLD, gone, 200.0)
    got = world.go()
    check("read, and the server is gone since: gone from the wall", got and listed(got) == [], got)
    world = Rounds()
    world.gives(OLD, orchard, 100.0), world.gives(NEW, lantern, 100.0)
    world.run("a", OLD), world.run("b", NEW)
    world.go(2)
    world.restart()
    world.gives(OLD, orchard, 100.0)
    check("nobody waits for the folder of a session that the team does not know", world.theirs() == ["a"])
    world = Rounds()
    world.gives(OLD, orchard, 100.0)
    world.run("a", OLD)
    world.lost = True
    world.go(2)
    world.restart()
    check("but for one that it may know", world.go() is None)
    world = restarted()
    got = [world.go() for _ in range(12)]
    check("never read: a minute without a report, then one without the session", got[:11] == [None] * 11 and listed(got[11]) == [], got[10:])
    world = restarted()
    del world.runs["a"]
    got = world.go()
    check("it crashed meanwhile: its folder is waited for too", got is None, got)
    world.gives(OLD, orchard, 100.0)
    got = world.go()
    check("read: the team is told of the crash", got and listed(got) == [] and [(e["id"], e["how"]) for e in got["ended"]] == [("a", "crashed")], got)
    world = restarted()
    del world.runs["a"]
    got = [world.go() for _ in range(12)]
    check("never read: a minute, then a report without it and its end", got[:11] == [None] * 11 and got[11] and listed(got[11]) == [] and got[11]["ended"] == [], got[10:])

    # an answer that was lost
    world = Rounds()
    world.gives(OLD, orchard, 100.0)
    world.run("a", OLD)
    world.lost = True
    check("taken by the server, and the answer lost", world.theirs() == [] and world.theirs() == ["a"] and world.told["sessions"] == [] and list(world.told["tried"]) == ["a"], world.told)
    del world.runs["a"]
    got = world.go()
    check("it has ended: a report without it, and no end, since nobody knows", got and listed(got) == [] and got["ended"] == [], got)
    world.restart()
    check("after a restart too", listed(world.go(30)) == [] and list(world.told["tried"]) == ["a"])
    world.lost = False
    world.go()
    check("until one was accepted, which settles it", world.told["tried"] == {} and world.told["empty_since"] == world.now, world.told)
    got = [world.go() for _ in range(121)]
    check("then for ten minutes, and no longer", all(got[:120]) and got[120] is None, got[119:])

    # two of a project that both may be told
    world = two(dict(orchard, name="Orchard 2"))
    got = world.go(3)
    check("the name is that of the newer copy", listed(got) == ["a", "b"] and [p["name"] for p in got["projects"]] == ["Orchard 2"], got)
    world = two(dict(orchard, name="Orchard 2"), other=50.0)
    check("whichever it is", [p["name"] for p in world.go(3)["projects"]] == ["Orchard"])

    # what goes from a team's wall
    def rounds(*steps):
        """[(ids, ends) or None] of the reports of a team's server at each (now, what is observed, away). Away, no try is
        made; told comes back from JSON as after a restart."""
        told, found = None, []
        for now, seen, *away in steps:
            report = made(seen, now=now, told=told, reporter=dict(reporter, seq=len(found)))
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
    for told in (None, 3, {}, [], {"sessions": 3, "ended": None, "empty_since": "x"}, {"sessions": [3, None], "empty_since": float("nan")}, {"empty_since": 10 ** 400}, {"tried": 3}, {"tried": {"a b": 1, "a": "x", "b": float("nan")}}):
        check("damaged memory is none: %.40r" % (told,), made(nothing, told=told) is None)
        check("and what is remembered after it is sound", remember(told, empty, T) == {"sessions": [], "ended": [], "empty_since": T, "tried": {}}, remember(told, empty, T))
    report = made(observed(session(), ended=[end("g")]), own)
    held = {"sessions": ["a"], "ended": ["g"], "empty_since": None, "tried": {}}
    check("what is remembered", remember(None, report, T) == held, remember(None, report, T))
    later_one = dict(report, reporter=dict(report["reporter"], seq=9))
    got = tried(tried(held, report), later_one)
    check("what was tried, and by which report last", got == dict(held, tried={"a": 9}) and held["tried"] == {}, got)
    check("an accepted one settles itself and those before it, and not one that was tried after it", remember(got, report, T)["tried"] == {"a": 9} and remember(got, later_one, T)["tried"] == {}, got)
    check("a server that got everything and is a team's now is told that nothing is left", listed(made(observed(moved), told=held)) == [])

    for server in (own, team):
        check("blind: nobody is told anything", made(blind, server, told=held) is None)
        for unread in ({}, observed(session(), read_at=None)):
            check("nor before the first list was read", made(unread, server, told=held) is None)

    world = Rounds()
    world.gives(OLD, orchard, 100.0)
    world.run("a", OLD)
    world.go(2)
    check("the made-up sessions have the form of real ones", set(world.state["sessions"]["a"]) == set(session()) and set(world.state) == set(observed())
          and sessions._held(everywhere)["sessions"] == everywhere["sessions"] and sessions._held(everywhere)["copies"] == everywhere["copies"], world.state)
    world.run("a", NEW, "MARK", "LAMP-4-05")
    got = world.go()
    check("a new run whose folder is not read yet is no team's", got and listed(got) == [] and "LAMP" not in json.dumps(got), got)
    got = first(world.go(server=own))
    check("and stands without a project on the own server", got.get("id") == "a" and "project" not in got and got["epic"]["key"] == "LAMP-4-05", got)

    # server: is taken out of project.yml, and the session is idle
    for name, project in (("taken out", gone), ("another", dict(orchard, server=OTHER)), ("gone with project.yml", deleted)):
        world = Rounds()
        world.gives(OLD, orchard, 100.0)
        world.run("a", OLD)
        world.go()
        world.runs["a"] = []
        check("idle, and theirs", world.theirs() == ["a"])
        world.gives(OLD, project, 200.0)
        got = world.go()
        check("the server %s: no longer theirs in the same round" % name, got and listed(got) == [], got)
        del world.runs["a"]
        got = world.go()
        check("the server %s: nor is its end" % name, got and got["ended"] == [], got)
    for name, project in (("the server is gone", gone), ("its folder holds another project of the team", elsewhere("p-x"))):
        world = Rounds()
        world.gives(OLD, orchard, 100.0)
        world.run("a", OLD)
        world.go(2)
        del world.runs["a"]
        got = world.go()
        check("its end, from what observe gives", got and [e["id"] for e in got["ended"]] == ["a"], got)
        world.gives(OLD, project, 200.0)
        got = world.go()
        check("and not once " + name, got and got["ended"] == [], got)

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
    def reason(now=T, limits=None, usage=(), **more):
        """(the reason, {limit: when it starts again} of those at 100 % in the details)."""
        status = snapshot(usage=list(usage), input=status_input(rate_limits=limits if limits is not None else {}))
        got = first(made(observed(session(**more)), own, now=now, statuses={"a": status}))
        return got.get("reason"), {limit["name"]: limit.get("resetsAt") for limit in got.get("details", {}).get("limits", ()) if limit["percent"] == 100}

    nine, full_one = T + 37200, {"used_percentage": 100, "resets_at": T + 37200}
    at_nine = "2027-01-01T21:00:00Z"
    hit = dict(state="stopped", failure="rate_limit")
    many = [{"name": "window %d" % i, "percent": 5, "resets_at": nine, "note": ""} for i in range(30)]
    for name, limits, usage, wanted in (
            ("its reset", {"five_hour": full_one}, (), {"5h": at_nine}),
            ("two that are full", {"five_hour": dict(full_one, resets_at=T + 60), "seven_day": full_one}, (), {"5h": "2027-01-01T10:41:00Z", "7d": at_nine}),
            ("one that is not full", {"five_hour": dict(full_one, used_percentage=99.9)}, (), {}),
            ("one that names no reset", {"five_hour": {"used_percentage": 100}}, (), {"5h": None}),
            ("one that is over", {"five_hour": dict(full_one, resets_at=T - 60)}, (), {"5h": "2027-01-01T10:39:00Z"}),
            ("one that has been over for a day", {"five_hour": dict(full_one, resets_at=T - 86400)}, (), {}),
            ("a full one of the plan usage", {}, [{"name": "7d-opus", "percent": 101, "resets_at": nine, "note": ""}], {"7d-opus": at_nine}),
            ("a full one behind more than are sent", {}, many + [{"name": "7d-opus", "percent": 100, "resets_at": nine, "note": ""}], {"7d-opus": at_nine}),
            ("damaged limits", {"five_hour": 3, "seven_day": {"used_percentage": "100", "resets_at": []}}, [None, {"name": None, "percent": 100, "resets_at": nine}], {})):
        got = reason(limits=limits, usage=usage, **hit)
        check("a usage limit says no time, which would be that of the reporter's zone: " + name, got[0] == "Usage limit", got)
        check("the full limit and its reset stand in the details: " + name, got[1] == wanted, got)
    got = first(made(observed(session(**hit)), own, statuses={"a": snapshot(usage=many, input=status_input(rate_limits={}))}))["details"]["limits"]
    check("no more than a server takes, in their order", [limit["name"] for limit in got] == ["window %d" % i for i in range(20)], got)
    got = first(made(observed(session(**hit)), own, statuses={}))
    check("a usage limit with no snapshot", got.get("reason") == "Usage limit", got)
    for word, wanted in (("server_error", "Error from the API"), ("invalid_request", "Error from the API"), ("max_output_tokens", "Error from the API"), ("model_not_found", "Error from the API"),
                         ("billing_error", "Error from the API"), ("account_on_hold", "Error from the API"), ("authentication_failed", "Needs a new sign-in"),
                         ("oauth_org_not_allowed", "Needs a new sign-in"), ("cloud_credential_error", "Needs a new sign-in"), ("unknown", "Error"), ("", "Error"), ("rm -rf x", "Error"), (None, None)):
        check("stopped by %r" % word, reason(state="stopped", failure=word)[0] == wanted, reason(state="stopped", failure=word))
    check("why it needs its person", reason(state="needs-you", reason="Has a question")[0] == "Has a question")
    check("one that works has no reason", reason(state="working", reason="Has a question", failure="unknown")[0] is None)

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
        "folder": "/home/ana/MARK-a", "repo": "MARK-here", "addedFolders": ["/home/ana/MARK-specs"], "branch": "MARK-branch", "worktree": "MARK-tree", "linesAdded": 42425, "linesRemoved": 42426,
        "uncommittedAdded": 42421, "uncommittedRemoved": 42422, "contextPercent": 42.5, "contextWindow": 424200, "compactAt": 424201, "autoCompact": True, "compactSet": 424202, "tokensIn": 42423, "tokensOut": 42424, "costUsd": 42.4242,
        "model": "MARK-Opus", "effort": "MARK-high", "thinking": False, "agent": "MARK-agent", "account": "MARK-account", "plan": "MARK-plan", "claudeVersion": "MARK-2.1.358", "shipwrightVersion": "MARK-1.212.1",
        "title": "MARK title of a", "runningMs": 4242000, "accountId": "4242424242424242", "organization": "MARK-organization", "limitsAt": "2027-01-01T10:39:18Z",
        "limits": [{"name": "5h", "window": "5h", "percent": 42, "resetsAt": "2027-01-01T11:40:00Z"}, {"name": "7d", "window": "7d", "percent": 43.5, "resetsAt": "2027-01-04T10:40:00Z"},
                   {"name": "spend", "window": "month", "percent": 100, "spent": 42.424, "budget": 500}, {"name": "7d-opus", "window": "7d", "model": "Opus", "percent": 42.42, "resetsAt": "2027-01-01T13:10:00Z", "note": "MARK-note"}]}
    whose = {"accountId": "4242424242424242", "organization": "MARK-organization", "account": "MARK-account", "plan": "MARK-plan"}
    a, b, _, d = got["sessions"]
    check("all that the contract knows of a snapshot", a.get("details") == everything, a.get("details"))
    known = set(schema["$defs"]["Report"]["properties"]["sessions"]["items"]["properties"]["details"]["properties"])
    check("and of the contract's details only the name of one without a name is not there", known - set(everything) == {"name"}, known - set(everything))
    check("what a session says itself", a.get("reason") == "Has a question" and b["kind"] == "background" and b["place"] == {"screen": 1, "desktop": 2, "order": "P1 x"}
          and b["details"] == dict(whose, folder="/home/ana/MARK-b", repo="MARK-here", name="S1D2P1 x"), (a, b))
    check("one with nothing but a folder", d == {"id": "d", "kind": "interactive", "state": "working", "since": "2027-01-01T10:39:00Z", "startedAt": "2027-01-01T09:40:00Z", "summary": "", "repo": "MARK-here",
                                                "details": dict(whose, folder="/home/ana/MARK-d", repo="MARK-here")}, d)
    for size in (None, -1, "x", True, float("nan"), 2 ** 53):
        got = made(observed(), own, machine=dict(machine, diskBytes=size))["machine"]
        check("a disk whose size cannot be sent is left out alone: %r" % (size,), got == {k: v for k, v in dict(machine, load=load).items() if k != "diskBytes"}, got)
    check("no machine, no load, no name", not {"machine", "gitName"} & set(made(observed(), own, machine=None, git_name=None)) and "load" not in made(observed(), own, load=None)["machine"])
    got = made(observed(), own, load=dict(load, sessionsMemoryBytes=None), git_name=" \n")
    check("the memory of the sessions is not known", got["machine"]["load"] == {k: v for k, v in load.items() if k != "sessionsMemoryBytes"} and "gitName" not in got, got)
    check("a server alone", made(observed(session()), own, servers=[own])["projects"][0]["servers"] == [OWN])
    check("two own servers are both told", made(observed(session(project=lantern)), own, servers=[own, dict(own, address="https://two.example.com"), team])["projects"][0]["servers"]
          == [OWN, "https://two.example.com"])
    got = made(observed(session(), session("b", project=gone)), own)
    check("a project that is kept from a team is not said to be reported there", got["projects"][0]["servers"] == [OWN], got["projects"])
    for server in (own, team):
        got = made(observed(session()), server, reporter=dict(reporter, bye=True, seq=0))
        check("a goodbye", got["reporter"].get("bye") is True and got["reporter"]["seq"] == 0, got)
        check("and none", "bye" not in made(observed(session()), server, reporter=dict(reporter, bye=False))["reporter"])
    for scope, given in (("everything", dict(reporter, scope="everything")), ("work", dict(reporter, scope="work")), ("work", reporter)):
        got = goodbye(given)
        last = goodbye(given, [{"id": "a", "how": "closed", "at": T}, {"id": "b c", "how": "closed", "at": T}, {"id": "d", "how": "closed", "at": "x"}])
        check("with the ends that can be sent: " + scope, fault(last) is None and last == dict(got, ended=[{"id": "a", "how": "closed", "at": "2027-01-01T10:40:00Z"}]), (fault(last), last))
        check("the smallest goodbye: " + scope, fault(got) is None and got == {"v": 1, "reporter": {"id": reporter["id"], "seq": 7, "version": "1.213.0", "scope": scope, "bye": True},
                                                                              "projects": [], "sessions": [], "ended": []}, (fault(got), got))
    check("told and remembered as any report", remember(tried({"sessions": ["a"]}, goodbye(reporter)), goodbye(reporter), T)["sessions"] == [])

    # a snapshot that is missing, old, damaged or of another account
    bare = dict(session(), name="")
    least = dict(whose, folder="/home/ana/MARK-a", repo="MARK-here", title="MARK title of a")
    for name, status in (("missing", None), ("of the process before", snapshot(at=T - 3602)), ("with no time", snapshot(at=None)), ("with another time", snapshot(at="now")),
                         ("no dict", [1]), ("empty", {})):
        got = first(made(observed(bare), own, statuses={"a": status}))
        check("a snapshot that is " + name, got.get("details") == least and got.get("summary") == a["summary"] and got["command"] == a["command"], got)
    check("one written in the second of the start counts", first(made(observed(bare), own, statuses={"a": snapshot(at=T - 3600.5)}))["details"] == dict(everything, limitsAt="2027-01-01T09:39:59Z"))
    check("no snapshots at all", first(made(observed(bare), own, statuses=None))["details"] == least)
    got = first(made(observed(bare), own, statuses={"a": snapshot(input="x")}))["details"]
    check("a damaged part leaves the others", got == dict(least, compactAt=424201, autoCompact=True, compactSet=424202, branch="MARK-branch", uncommittedAdded=42421, uncommittedRemoved=42422, account="MARK-account", plan="MARK-plan", shipwrightVersion="MARK-1.212.1", limitsAt="2027-01-01T10:39:18Z", limits=[
        {"name": "5h", "window": "5h", "percent": 1}, {"name": "7d-opus", "window": "7d", "model": "Opus", "percent": 42.42, "resetsAt": "2027-01-01T13:10:00Z", "note": "MARK-note"}]), got)
    got = first(made(observed(bare), own, statuses={"a": snapshot(account="", plan="", route="Bedrock")}))["details"]
    check("a route stands for the account, as in the status line", got.get("account") == "Bedrock" and "plan" not in got, got)
    check("also where the snapshot names an account beside it", first(made(observed(bare), own, statuses={"a": snapshot(route="Bedrock")}))["details"].get("account") == "Bedrock")
    check("with a route there is no subscription, whoever is signed in", not {"accountId", "organization"} & set(got) and "limitsAt" in got, got)

    # the account, and when the limits were read
    def account(history, status=None, now=T, **more):
        got = first(made(observed(session(**more)), own, statuses={"a": status}, history=history, now=now))["details"]
        return tuple(got.get(name) for name in ("accountId", "organization", "account", "plan"))

    week, none = int(status_input()["rate_limits"]["seven_day"]["resets_at"]), (None,) * 4
    mine, other_one = ("4242424242424242", "MARK-organization", "MARK-account", "MARK-plan"), {"organization": "", "account": "Ana", "plan": "Team", "kind": "claude_team", "ends": []}
    theirs = ("0123456789abcdef", None, "Ana", "Team")
    both = (("4242424242424242", T - 9000, T - 1060), ("0123456789abcdef", T - 1000, T))
    switched = past(*both, changed=T - 1000, **{"0123456789abcdef": other_one})
    check("without a snapshot", account(signed_in) == mine, account(signed_in))
    check("another account is signed in since: its snapshot is from before, and goes by its account and not by what it shows itself", account(switched, snapshot(at=T - 2000, account="Ana", plan="Team")) == mine)
    check("its snapshot is from after, or there is none: nothing is said of the account, and neither name nor plan of the snapshot", account(switched, snapshot()) == account(switched) == none, (account(switched, snapshot()), account(switched)))
    check("a snapshot of the process before counts for nothing", account(switched, snapshot(at=T - 2000), started=T - 500, marks_from=T - 500) == theirs, account(switched, snapshot(at=T - 2000), started=T - 500, marks_from=T - 500))
    check("one whose start nobody knows has none", account(switched, snapshot(), started=T - 500, marks_from=T - 1100) == none)
    told_by = past(*both, changed=T - 1000, **{"0123456789abcdef": other_one, "4242424242424242": dict(SIGNED_IN, ends=[week])})
    check("the end of its seven days tells the account", account(told_by, snapshot()) == mine, account(told_by, snapshot()))

    def limits(history, now=T, **more):
        got = first(made(observed(session()), own, statuses={"a": snapshot(**more)}, history=history, now=now))["details"]
        return [x["name"] for x in got.get("limits", ())]

    check("the plan usage goes with the account that was signed in when it was fetched", limits(signed_in) == ["5h", "7d", "spend", "7d-opus"], limits(signed_in))
    check("it is that of nobody else", limits(told_by) == limits(switched) == limits(past(both[1], **{"0123456789abcdef": other_one}), usage_at=T - 1000) == ["5h", "7d", "spend"], (limits(told_by), limits(switched)))
    check("nor of one with a route", limits(signed_in, route="API key") == ["5h", "7d", "spend"])
    now_observed = observed(session(), session("b"), session("c"), session("d", started=T - 10, marks_from=T - 10), session("e", started=T - 500, marks_from=T - 1000))
    got = learnt(past(("4242424242424242", T - 9000, T)), list(now_observed["sessions"].values()), {"a": snapshot(), "b": snapshot(route="Bedrock", input=rates_of(week + 1)), "c": [3], "d": snapshot(at=T - 400, input=rates_of(week + 2)), "e": snapshot(input=rates_of(week))}, T)
    check("what the sessions teach of the account", got == past(("4242424242424242", T - 9000, T), one=week, **{"4242424242424242": dict(SIGNED_IN, ends=[week])}), got)
    calls, real = [], accounts.of
    accounts.of = lambda *args: calls.append(1) or real(*args)
    try:
        made(now_observed, own)
        made(now_observed)
    finally:
        accounts.of = real
    check("the accounts are worked out once for a report, and not at all for a team's", len(calls) == 1, calls)
    for history in (None, [], {}, past(("MARK", 1, 2)), past((None, T - 9000, T))):
        check("nobody is known to be signed in: %r" % (history,), account(history, snapshot()) == none, account(history, snapshot()))
    got = account(past(("4242424242424242", T - 9000, T), **{"4242424242424242": dict(SIGNED_IN, organization="Orchard\n\x1b[1m" + "x" * 900, plan="")}))
    check("its names are texts like any", got[1] == "Orchard [1m" + "x" * 189 and got[3] is None, got)
    for name, status, wanted in (("no limits", snapshot(usage=[], input=status_input(rate_limits={})), None), ("limits that have been over for a day", snapshot(usage=[], input=status_input(rate_limits={"five_hour": {"used_percentage": 42, "resets_at": T - 86401}})), None),
                                 ("limits of the plan usage", snapshot(input=3), "2027-01-01T10:39:18Z"), ("no snapshot", None, None)):
        got = first(made(observed(session()), own, statuses={"a": status}))["details"]
        check("when the limits were read: " + name, got.get("limitsAt") == wanted and ("limits" in got) == (wanted is not None), got)
    check("the folder now, where Claude Code lists none", first(made(observed(session(folder="")), own))["details"]["folder"] == "/home/ana/MARK-now")
    def five_hours(now, **more):
        got = first(made(observed(bare), own, now=now, statuses={"a": snapshot(**more)}, history=past(("4242424242424242", T - 9000, now))))["details"]
        return [limit for limit in got.get("limits", ()) if limit["name"] == "5h"], got

    was = [{"name": "5h", "window": "5h", "percent": 42, "resetsAt": "2027-01-01T11:40:00Z"}]  # at T + 3600
    for name, now, wanted in (("before its end", T + 3599, was), ("at its end", T + 3600, was), ("a second after it", T + 3601, was), ("nearly a day after it", T + 3600 + 86399, was), ("a day after it", T + 3600 + 86400, [])):
        check("a limit goes on with its last percentage and its end: " + name, five_hours(now)[0] == wanted, five_hours(now)[0])
    newer = {"five_hour": {"used_percentage": 3, "resets_at": T + 21600}}
    check("until a newer reading takes its place", five_hours(T + 3700, at=T + 3650, input=status_input(rate_limits=newer))[0] == [{"name": "5h", "window": "5h", "percent": 3, "resetsAt": "2027-01-01T16:40:00Z"}])
    for again, wanted in ((T + 21600, [{"name": "5h", "window": "5h", "percent": 3, "resetsAt": "2027-01-01T16:40:00Z"}]), (T + 3500, was), (None, was)):
        got = five_hours(T + 3700, at=T + 3650, usage_at=T + 3640, usage=[{"name": "5h", "percent": 3, "resets_at": again, "note": ""}])[0]
        check("also where the plan usage has it: one that starts again at %r" % (again,), got == wanted, got)
    check("before its end the session's own input goes first", five_hours(T, usage=[{"name": "5h", "percent": 3, "resets_at": T + 21600, "note": ""}])[0] == was)

    # where Claude compacts the conversation by itself
    for name, given, wanted in (("a size", {"compact_at": 400000, "compact_off": False}, {"compactAt": 400000, "autoCompact": True}),
                                ("another one than is set", {"compact_at": 400000, "compact_off": False, "compact_set": 1000000}, {"compactAt": 400000, "autoCompact": True, "compactSet": 1000000}), ("switched off", {"compact_at": None, "compact_off": True}, {"autoCompact": False}),
                                ("switched off, whatever size stands beside it", {"compact_at": 400000, "compact_off": True, "compact_set": 1000000}, {"autoCompact": False}), ("not known", {"compact_at": None, "compact_off": None}, {}),
                                ("a size alone", {"compact_at": 400000, "compact_off": None}, {"compactAt": 400000}), ("a damaged size", {"compact_at": "400000", "compact_off": False}, {"autoCompact": True}),
                                ("another damaged one", {"compact_at": -1, "compact_off": "no", "compact_set": "1M"}, {})):
        got = first(made(observed(bare), own, statuses={"a": snapshot(**dict({"compact_set": None}, **given))}))["details"]
        check("where Claude compacts: " + name, {key: got[key] for key in ("compactAt", "autoCompact", "compactSet") if key in got} == wanted, got)
    older = {key: value for key, value in snapshot().items() if not key.startswith("compact")}
    got = first(made(observed(bare), own, statuses={"a": older}))["details"]
    check("a snapshot of an older status line says nothing of it", not {"compactAt", "autoCompact", "compactSet"} & set(got) and got["contextPercent"] == 42.5, got)

    # what each limit is of
    def fields(rates=None, usage=(), kind="claude_max"):
        given = past(("4242424242424242", T - 9000, T + 3600), **{"4242424242424242": dict(SIGNED_IN, kind=kind)})
        got = first(made(observed(bare), own, statuses={"a": snapshot(input=status_input(rate_limits=rates or {}), usage=list(usage))}, history=given))["details"]
        return [{name: value for name, value in limit.items() if name not in ("percent", "resetsAt")} for limit in got.get("limits", ())]

    def row(name, **more):
        return dict({"name": name, "percent": 5, "resets_at": None, "note": ""}, **more)

    money = row("usage", note="$425.54 / $1000.00 monthly", spent=425.54, budget=1000, currency="USD")
    budget = {"name": "usage", "window": "month", "spent": 425.54, "budget": 1000}
    beside = {"name": "usage", "spent": 425.54, "budget": 1000, "note": "monthly"}  # no window: so the text says it
    hours, days = {"name": "5h", "window": "5h"}, {"name": "7d", "window": "7d"}
    for name, given, wanted in (
            ("those of the plan usage", dict(usage=[row("5h"), row("7d"), row("7d-opus"), row("7d-claude-opus"), row("5h-sonnet"), row("7d-\u00f3pus")]),
             [hours, days, dict(days, name="7d-opus", model="Opus"), dict(days, name="7d-claude-opus", model="Claude-opus"), dict(hours, name="5h-sonnet", model="Sonnet"), dict(days, name="7d-\u00f3pus", model="\u00d3pus")]),
            ("others", dict(usage=[row("30d"), row("7days"), row("7d-"), row("x7d"), row("7d opus")]), [{"name": "30d"}, {"name": "7days"}, {"name": "7d-"}, {"name": "x7d"}, {"name": "7d opus"}]),
            ("the budget of a seat", dict(usage=[money], kind="claude_enterprise"), [budget]),
            ("money beside the five hours", dict(usage=[row("5h"), money]), [hours, budget]),
            ("money beside the seven days of the session's own input", dict(rates={"seven_day": {"used_percentage": 1, "resets_at": T + 9}}, usage=[money]), [days, budget]),
            ("money beside five hours that are over", dict(rates={"five_hour": {"used_percentage": 1, "resets_at": T - 9}}, usage=[money]), [hours, budget]),
            ("money alone, where the plan has hours and days that nobody knows now", dict(usage=[money]), [beside]),
            ("so with the week of one model alone", dict(usage=[row("7d-opus"), money], kind=""), [dict(days, name="7d-opus", model="Opus"), beside]),
            ("a budget in another money", dict(usage=[dict(money, currency="EUR", note="EUR 425.54 / EUR 1000.00 monthly")], kind="claude_enterprise"), [dict(budget, currency="EUR")]),
            ("one written small", dict(usage=[dict(money, currency="eur")], kind="claude_enterprise"), [dict(budget, currency="EUR")]),
            ("dollars written small", dict(usage=[dict(money, currency="usd")], kind="claude_enterprise"), [budget]),
            ("a money that has no such name: ''", dict(usage=[dict(money, currency='')], kind="claude_enterprise"), [{"name": "usage", "window": "month", "note": "$425.54 / $1000.00 monthly"}]),
            ("a money that has no such name: 'EURO'", dict(usage=[dict(money, currency='EURO')], kind="claude_enterprise"), [{"name": "usage", "window": "month", "note": "$425.54 / $1000.00 monthly"}]),
            ("a money that has no such name: 'E1R'", dict(usage=[dict(money, currency='E1R')], kind="claude_enterprise"), [{"name": "usage", "window": "month", "note": "$425.54 / $1000.00 monthly"}]),
            ("a money that has no such name: None", dict(usage=[dict(money, currency=None)], kind="claude_enterprise"), [{"name": "usage", "window": "month", "note": "$425.54 / $1000.00 monthly"}]),
            ("a money that has no such name: 3", dict(usage=[dict(money, currency=3)], kind="claude_enterprise"), [{"name": "usage", "window": "month", "note": "$425.54 / $1000.00 monthly"}]),
            ("a money that has no such name: 'aß'", dict(usage=[dict(money, currency='aß')], kind="claude_enterprise"), [{"name": "usage", "window": "month", "note": "$425.54 / $1000.00 monthly"}]),
            ("one of an older status line", dict(usage=[{"name": "usage", "percent": 5, "resets_at": None, "note": "$4.00 / $10.00 monthly"}], kind="claude_enterprise"), [{"name": "usage", "window": "month", "note": "$4.00 / $10.00 monthly"}]),
            ("amounts that are none", dict(usage=[dict(money, spent=-1, budget="9", currency="EUR")], kind="claude_enterprise"), [{"name": "usage", "window": "month", "note": "$425.54 / $1000.00 monthly"}]),
            ("one amount alone", dict(usage=[dict(money, spent=None, currency="EUR")], kind="claude_enterprise"), [{"name": "usage", "window": "month", "budget": 1000, "currency": "EUR", "note": "$425.54 / $1000.00 monthly"}]),
            ("the other one alone", dict(usage=[dict(money, budget=None)], kind="claude_enterprise"), [{"name": "usage", "window": "month", "spent": 425.54, "note": "$425.54 / $1000.00 monthly"}]),
            ("nothing spent yet", dict(usage=[dict(money, spent=0)], kind="claude_enterprise"), [dict(budget, spent=0)]),
            ("a spend limit by the month", dict(rates={"spend_limit": {"used_percentage": 1, "used_usd": 1, "limit_usd": 9, "period": "monthly"}}), [{"name": "spend", "window": "month", "spent": 1, "budget": 9}]),
            ("one that does not say of what time", dict(rates={"spend_limit": {"used_percentage": 1, "used_usd": 1, "limit_usd": 9}}), [{"name": "spend", "spent": 1, "budget": 9}]),
            ("one by the week, which is no week of the account", dict(rates={"spend_limit": {"used_percentage": 1, "used_usd": 1, "limit_usd": 9, "period": "weekly"}}), [{"name": "spend", "spent": 1, "budget": 9, "note": "weekly"}]),
            ("one of which only the part is known", dict(rates={"spend_limit": {"used_percentage": 1}}), [{"name": "spend"}])):
        got = fields(**given)
        check("what a limit is of: " + name, got == wanted, got)

    over = {"seven_day": {"used_percentage": 100, "resets_at": T - 1}}
    got = first(made(observed(session()), own, statuses={"a": snapshot(at=T - 50, input=status_input(rate_limits=over))}, history=past(both[1], changed=T - 1000, **{"0123456789abcdef": dict(other_one, ends=[int(T - 1)])})))["details"]
    check("an end that has passed is sent, and tells no account", got["limits"] == [{"name": "7d", "window": "7d", "percent": 100, "resetsAt": "2027-01-01T10:39:59Z"}] and "accountId" not in got and got["limitsAt"] == "2027-01-01T10:39:10Z", got)
    got = learnt(past(("4242424242424242", T - 9000, T)), [session()], {"a": snapshot(at=T - 50, input=status_input(rate_limits=over))}, T)
    check("nor does it teach one", got == past(("4242424242424242", T - 9000, T)), got)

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

    good = session("z", project=elsewhere("p-z"))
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
                holds("session %s = %.20r" % (path, by), server, dict(observed(one, good), sessions={"a": spoiled(one, path, by), "z": good}))
    whole = dict(observed(one, good), left=[{"specs": "/x", "project": lantern, "tip": 1.0, "newest": 1.0}])
    for path in [at for at in paths({name: whole[name] for name in ("copies", "left")}) if at != ("copies",) and good["specs"] not in at] + [("read", 0)]:
        for by in junk:
            holds("observed %s = %.20r" % (path, by), team, spoiled(whole, path, by))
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
    got = made(observed(session(), session("b", project=dict(orchard, server=3))))
    check("a damaged copy of the same project is a doubt", got is None, got)

    # ---- the repository ----
    for name, more, theirs_, mine_ in (("the run's for who shares the project, and that of now for its person", {}, "orchard-app", "orchard-app"),
                                       ("none of the run: nothing stands in for it", dict(repo=""), None, None)):
        given = observed(session(**more))
        theirs, mine = first(made(given)), first(made(given, own))
        check("the repository: %s" % name, (theirs.get("repo"), mine.get("repo"), mine["details"].get("repo")) == (theirs_, mine_, "MARK-here") and "details" not in theirs, (theirs, mine))
    for name, more in (("no project", dict(project=None)), ("a project that cannot be sent", dict(project=dict(orchard, name="")))):
        got = first(made(observed(session(**more)), own))
        check("a session with %s has the one of now" % name, got.get("repo") == got["details"]["repo"] == "MARK-here" and "project" not in got, got)
    for name in ("bookstore-api", "My Notes (old)", ".github", "...", "a~b", "x" * 200, "\u4e66\u5e97", "\u200fx"):
        got = made(observed(session(repo=name, here=name)), own)
        check("a name that is one: %.20r" % name, (first(got).get("repo"), first(got)["details"].get("repo")) == (name, name), first(got))
    for name in ("", " ", None, 3, ["x"], "/home/ana/x", "x/", "/", "team\\x", "git@git.example.com:x", "C:", "https://x", "~", "~marko", " ~marko", "\u200b~marko", ".", "..", " .. ", "\u2060..", "\u202a~x", "\ufe0f.",
                 "\u200b", "\u200b\u200d", "\u2800", "\u3164", "\xad", "\u034f\u115f", "\U000e0020\U000e01ef", "\u2800 \ufe0f", "\U000e0fff"):
        for server in (own, team):
            got = first(made(observed(session(repo=name, here=name)), server))
            check("no name is left out, and costs no report: %r" % (name,), got.get("id") == "a" and "repo" not in got and "repo" not in got.get("details", {}), got)
        if isinstance(name, str) and name.strip():
            base = made(observed(session()), own)
            for at in (("sessions", 0, "repo"), ("sessions", 0, "details", "repo")):
                got = refused(spoiled(base, at, name))
                check("the net finds it: %r in %s" % (name, at[-2]), str(got).startswith("sessions[0]%s.repo is " % (".details" if "details" in at else "")) and (name not in str(got) or name in (".", "..")), got)
    for name in ("\u200b", "\u2800\u3164"):
        got = first(made(observed(session(command=command(name=name)))))
        check("a command of which nothing is to be seen is left out: %r" % name, got.get("id") == "a" and "command" not in got, got)
        got = refused(spoiled(made(observed(session())), ("sessions", 0, "command", "name"), name))
        check("and the net finds it: %r" % name, got == "sessions[0].command.name is blank", got)

    # ---- too much ----
    many = [session("s%03d" % i, since=T - 1000 + i, busy_at=None, project=elsewhere("p-%d" % (i % 90))) for i in range(300)]
    for server in (own, team):
        got = made(observed(*many), server)
        check("of 300 sessions the 200 heard from last", listed(got) == ["s%03d" % i for i in range(100, 300)], listed(got)[:3])
    many[0]["busy_at"] = T
    check("one that works is heard from now", "s000" in listed(made(observed(*many))))
    many = [session("s%03d" % i, since=T - 1000 + i, busy_at=None, started=T - 2000 + i, project=elsewhere("p-%d" % i)) for i in range(150)]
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
    check("more than a server takes: the largest details go, and no session", len(got["sessions"]) == 200 and len(encode(got)) <= 1024 * 1024
          and all("details" in s for s in got["sessions"][::2]) and any("details" in s for s in got["sessions"][1::2]), len(encode(got)))
    full, face = "k" * 290, "\U0001f600" * 200
    many = [session("%s%03d" % (full, i), typed=True, name=face, title="", repo="r" * 100, here=face, command=command(name=face), unit={"key": full, "title": face}, project=elsewhere("%s%03d" % (full, i % 100), name=face, key=full))
            for i in range(200)]
    ends = [end("%s%03d" % (full, i), project=many[i % 100]["project"]) for i in range(200, 700)]
    crowd = observed(*many, ended=ends)

    def lengths(report):
        return {len(s["summary"]) for s in report["sessions"]} | {len(s["epic"]["title"]) for s in report["sessions"]}

    got = made(crowd, told={"sessions": [e["id"] for e in ends]})
    check("the largest report there can be for a team still goes whole", (len(got["sessions"]), len(got["ended"]), len(got["projects"]), lengths(got)) == (200, 500, 100, {200}), lengths(got))
    check("with the longest name that a repository gets where most of them are", {s["repo"] for s in got["sessions"]} == {"r" * 100})
    got = made(dict(crowd, sessions={sid: dict(s, repo=face) for sid, s in crowd["sessions"].items()}), told={"sessions": [e["id"] for e in ends]})
    check("with longer ones still, the start of each summary and title", lengths(got) == {60} and {s["repo"] for s in got["sessions"]} == {face}, lengths(got))
    got = made(dict(crowd, sessions={sid: dict(s, name="S1D1P1 " + face, repo=face if i % 2 else "r%d" % i) for i, (sid, s) in enumerate(crowd["sessions"].items())}), own)
    kept = {s["repo"] for s in got["sessions"] if "repo" in s}
    check("and on the own server the longest of them go, one after the other", lengths(got) == {60} and {"r%d" % i for i in range(0, 200, 2)} < kept and face in kept
          and sum("repo" not in s for s in got["sessions"]) > 10 and len(encode(got)) <= 1024 * 1024, (len(encode(got)), len(kept)))
    got = made(dict(crowd, sessions={sid: dict(s, name="S1D1P1 " + face) for sid, s in crowd["sessions"].items()}), own)
    check("the own server's: no details, and the start of each summary and title", lengths(got) == {60} and not any("details" in s for s in got["sessions"]) and len(encode(got)) <= 1024 * 1024, len(encode(got)))
    most = MOST_BYTES
    globals()["MOST_BYTES"] = 900 * 1024
    try:
        got = made(crowd, told={"sessions": [e["id"] for e in ends]})
    finally:
        globals()["MOST_BYTES"] = most
    check("so for a team, were there less room", lengths(got) == {60} and len(got["sessions"]) == 200 and len(encode(got)) <= 900 * 1024, len(encode(got)))
    got = encode({"a": "\u00e9 \u4e2d", "b": [1, 2]})
    check("as it is sent: UTF-8, no escapes, no spaces", got == '{"a":"\u00e9 \u4e2d","b":[1,2]}'.encode("utf-8"), got)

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
                       ("a size at which Claude compacts that is measured anew", dict(statuses={"a": snapshot(compact_at=424300)})),
                       ("tokens", with_input(context_window=dict(window, total_input_tokens=5, total_output_tokens=6, used_percentage=50))),
                       ("cost", with_input(cost=dict(cost, total_cost_usd=99, total_duration_ms=5))), ("limits that were read again", dict(statuses={"a": snapshot(at=T - 1)})), ("a limit that fills", with_input(rate_limits=dict(rates, five_hour={"used_percentage": 50})))):
        before = copy.deepcopy(base)
        check("not for %s alone" % name, changed(base, report(**same)) is False, name)
        check("which changes neither", base == before)
    for name, new in (("a state", dict(sessions=[session(state="done")])), ("a reason", dict(sessions=[session(state="needs-you", reason="x")])), ("a new session", dict(sessions=[session(), session("b")])),
                      ("none left", dict(sessions=[])), ("an end", dict(ended=[end("g")])), ("another model", with_input(model={"display_name": "x"})), ("auto-compaction that is switched off", dict(statuses={"a": snapshot(compact_at=None, compact_off=True)})),
                      ("the warning that Claude compacts at another size than is set", dict(statuses={"a": snapshot(compact_set=None)})), ("a branch", dict(statuses={"a": snapshot(branch="x")})),
                      ("a command", dict(sessions=[session(command=command(ended=T))])), ("a project's server", dict(sessions=[session(project=gone)])), ("another machine", dict(machine=dict(machine, name="x"))),
                      ("a goodbye", dict(reporter=dict(reporter, bye=True))), ("a name", dict(git_name="Marko")), ("the first details", dict(statuses={})), ("another account", dict(history=past(("0123456789abcdef", T - 9000, T), **{"0123456789abcdef": other_one}))), ("another name of its organization", dict(history=past(("4242424242424242", T - 9000, T), **{"4242424242424242": dict(SIGNED_IN, organization="x")})))):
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
