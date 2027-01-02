#!/usr/bin/env python3
"""watchbill_account.py — with which Claude account the sessions of one Claude folder work, as far as that can be told.

  watchbill_account.py --selftest

watchbill.py reads the account with it, and watchbill_report.py asks it for the account of a session. Both load it by path.

Claude Code keeps who is signed in under oauthAccount in .claude.json, for all sessions of one folder together. That file
also holds keys and the person's e-mail address, so the fields of FIELDS are taken out of it by name, and nothing else of it
leaves Reader.read, neither in a value nor in an exception.

  Reader().read(path)   {"id", "organization", "shown"}; {} where nobody is signed in; None where that cannot be told now: the
                        file is missing, just being written, or damaged. One that has not changed is not read again
  noted(history, found, now)    the history with this reading
  learnt(history, several, now)    the history with what the sessions' snapshots say of the accounts
  drawn(snapshot)       what a snapshot says of the account, for learnt and of
  of(history, started, snapshot, now)    the account that a session works with, or None
  shown(name, plan)     what the status line shows of an account, as a hash: to compare it, and for nothing else

  id             the first 16 hex digits of the SHA-256 of the two ids, with a line feed between them: the same on every
                 machine, and made of nothing that could be guessed
  organization   its name, or "" where it holds an @: that of a person's own is made of their address

A history is {"read": [{"id": str | None, "organization", "shown", "first", "last"}], "ends": {id: [[window, end, at]]}}. In read,
the oldest first, the readings from first to last all gave this account, and None is for nobody. ends holds when the long
windows of each account end, as the snapshots of its sessions showed it, last at that time. The caller keeps it in the state
file, so that a change while no reporter ran is seen too.

A person can sign in with another account while sessions run. Nothing says when a running session takes it over, or whether:
its status line then names the new account beside the limits of the old one. So by its times a session has an account only
where one alone was seen from its start to its snapshot, or to now where it has none; the time between two readings that
differ counts for both. What was before the first reading of all nobody has seen: it counts as the first one seen, but for a
snapshot that shows another name or plan. An account that was not read for STALE_SECONDS is not told for what came after
its last reading.

Of a session that saw several, the end of its longest window tells the account, seven days or else the month, since each
account has an end of its own:

  - the end is known of one account: that one, where the session can have seen it. Known of two, they cannot be told apart
  - the end is another than that of an account before, whose window was open too when the snapshot was drawn: the new one,
    where no more than one is left
  - else none, as where the session has shown no limits since, or the window of the account before has started again

A new sign-in is read up to a minute late. So a snapshot that is newer than the last reading teaches nothing, and where its
end is not that of the account read last, the session has none until the next reading.

--selftest exits 0 when every case passes and 1 otherwise. Python standard library only, 3.9 on, Linux and macOS.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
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

MOST_BYTES = 64 * 1024 * 1024  # of the file
MOST_ENTRIES = 100
STALE_SECONDS = 300
NEAR_SECONDS = 60  # two ends no further apart are not known to be two
MOST_ENDS = 20     # of an account
WINDOWS = ("seven_day", "spend_limit")  # of the status line's input: those whose end is an account's own, the better evidence first
MOST_NAME = 300
ID_RE = re.compile(r"[0-9a-f]{16}")
FIELDS = ("accountUuid", "organizationUuid", "organizationName", "displayName", "planDisplayName", "organizationType")
PLANS = {"claude_pro": "Pro", "claude_max": "Max", "claude_team": "Team", "claude_enterprise": "Enterprise"}  # as statusline-command.sh


def shown(name, plan):
    """Its letters and digits alone: the status line takes out some of the other characters."""
    parts = ("".join(c for c in text if c.isalnum()) if isinstance(text, str) else "" for text in (name, plan))
    return hashlib.sha256("\n".join(parts).encode("utf-8", "surrogatepass")).hexdigest()[:16]


def _taken(text):
    """What is taken of the file's text."""
    value = json.loads(text)
    if not isinstance(value, dict):
        return None
    account = value.get("oauthAccount")
    account = account if isinstance(account, dict) else {}
    person, company, name, called, plan, kind = (account.get(field) for field in FIELDS)
    if not isinstance(person, str) or not person:
        return {}
    ids = person + "\n" + (company if isinstance(company, str) else "")
    name = name.strip()[:MOST_NAME] if isinstance(name, str) and "@" not in name else ""
    return {"id": hashlib.sha256(ids.encode("utf-8", "surrogatepass")).hexdigest()[:16], "organization": name,
            "shown": shown(_words(called), _words(plan) or PLANS.get(_words(kind), _words(kind)))}


def _words(value):
    """As jq writes it into the status line."""
    return value if isinstance(value, str) else str(value) if _number(value) else ""


class Reader:
    """Reads the file where it has changed since. It keeps what it took of it, and no more."""

    def __init__(self):
        self.which = self.found = None  # which writing of the file was read last, and what it gave

    def read(self, path):
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)  # a pipe in its place is not waited for
        except (OSError, ValueError):
            self.which = None
            return None
        try:
            facts = os.fstat(fd)
            which = facts.st_dev, facts.st_ino, facts.st_size, facts.st_mtime_ns
            if which != self.which:
                self.which, self.found = None, None
                if stat.S_ISREG(facts.st_mode) and facts.st_size <= MOST_BYTES:
                    with open(fd, "rb", closefd=False) as fh:
                        self.found = _taken(fh.read(MOST_BYTES).decode("utf-8"))
                self.which = which
        except Exception as error:  # that of json has the whole text in it: it ends here
            self.which = which if isinstance(error, (ValueError, RecursionError)) else None
        finally:
            os.close(fd)
        return self.found and dict(self.found) if self.which else None


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and -1e15 < value < 1e15


def held(value):
    """A history that comes from a file, or an empty one where its readings are damaged."""
    value = value if isinstance(value, dict) else {}
    read, ends = value.get("read"), value.get("ends")
    for entry in read if isinstance(read, list) else [None]:
        if not isinstance(entry, dict) or "id" not in entry:
            return {"read": [], "ends": {}}
        if not (entry["id"] is None or _is_id(entry["id"])):
            return {"read": [], "ends": {}}
        if not (all(isinstance(entry.get(name), str) for name in ("organization", "shown")) and all(_number(entry.get(name)) for name in ("first", "last"))):
            return {"read": [], "ends": {}}
    found = {}
    for ident, several in (ends.items() if isinstance(ends, dict) else ()):
        good = [list(one) for one in (several if isinstance(several, list) else ())
                if isinstance(one, (list, tuple)) and len(one) == 3 and one[0] in WINDOWS and _number(one[1]) and _number(one[2])]
        if _is_id(ident) and good:
            found[ident] = good
    return {"read": [dict(entry) for entry in read], "ends": found}


def _is_id(value):
    return isinstance(value, str) and bool(ID_RE.fullmatch(value))


def noted(history, found, now):
    """The history with this reading; found as Reader.read gives it."""
    history = held(history)
    if found is None:
        return history
    read, ident, name = history["read"], found.get("id"), found.get("organization") or ""
    if read and read[-1]["id"] == ident:
        read[-1].update(organization=name, first=min(read[-1]["first"], now), last=now)
    else:
        read.append({"id": ident, "organization": name, "shown": found.get("shown") or "", "first": now, "last": now})
    read = read[-MOST_ENTRIES:]
    return {"read": read, "ends": {ident: ends for ident, ends in history["ends"].items() if ident in [entry["id"] for entry in read]}}


def drawn(snapshot):
    """What a snapshot of the status line says of the account: {"at", "shown", "route", "ends": {window: end}}. Its plan usage
    says nothing of the session: the status line asks for that with the token of whoever is signed in by then."""
    at, given = snapshot.get("at"), snapshot.get("input")
    rates, ends = given.get("rate_limits") if isinstance(given, dict) else None, {}
    for window in WINDOWS if isinstance(rates, dict) else ():
        limit = rates.get(window)
        if isinstance(limit, dict) and _number(limit.get("resets_at")):
            ends[window] = int(limit["resets_at"])
    return {"at": at if _number(at) else None, "shown": shown(snapshot.get("account"), snapshot.get("plan")), "route": bool(snapshot.get("route")), "ends": ends}


def learnt(history, several, now):
    """The history with what these snapshots say of the accounts: the ends of their windows. several: [(when the session's
    process started, what drawn gives)]. It is for the round of a reading, with snapshots from before it: one that is newer
    than the last reading can be of an account that nobody has read yet."""
    history = held(history)
    several = sorted(((started, snapshot) for started, snapshot in several if history["read"] and snapshot["ends"] and snapshot["at"] is not None
                      and snapshot["at"] <= history["read"][-1]["last"]), key=lambda one: (one[1]["at"], sorted(one[1]["ends"].items())))
    for alone in True, False:  # first those that one account alone is possible for
        for started, snapshot in several:
            entry, sure = _judged(history, started, snapshot, now)
            if entry and sure is alone:
                known = {(window, end): at for window, end, at in history["ends"].get(entry["id"], ())}
                for one in snapshot["ends"].items():
                    known[one] = max(known.get(one, snapshot["at"]), snapshot["at"])
                history["ends"][entry["id"]] = sorted(([window, end, at] for (window, end), at in known.items()), key=lambda one: (one[2], one[1]))[-MOST_ENDS:]
    return history


def of(history, started, snapshot, now):
    """{"id", "organization", "signed_in"} of the account that a session works with, or None where that cannot be told: the
    module's docstring says when. started: when its process did; snapshot: what drawn gives; signed_in: whether that account
    was the one signed in when the snapshot was drawn, so that the plan usage in it is its own."""
    history = held(history)
    entry, _ = _judged(history, started, snapshot, now)
    return {"id": entry["id"], "organization": entry["organization"], "signed_in": entry["id"] == _possible(history, started, snapshot, now)[-1]["id"]} if entry else None


def _possible(history, started, snapshot, now):
    """The readings whose account can have been the one between the session's start and its snapshot. Between two that differ
    it can have been either."""
    read, until = history["read"], now if snapshot["at"] is None else snapshot["at"] + 1  # its time is in whole seconds
    return [entry for i, entry in enumerate(read) if (i == 0 or read[i - 1]["last"] < until) and (i + 1 == len(read) or read[i + 1]["first"] > started)]


def _judged(history, started, snapshot, now):
    """(the entry of the session's account or None, whether its times alone say so)."""
    possible = _possible(history, started, snapshot, now) if _number(started) and not snapshot["route"] else []
    if not possible:
        return None, False
    first, last, at = history["read"][0], history["read"][-1], now if snapshot["at"] is None else snapshot["at"]
    if at > last["last"] and now - last["last"] > STALE_SECONDS:
        return None, False
    if possible[-1]["id"] is None or len({entry["id"] for entry in possible} - {None}) > 1:
        return _by_its_window(history, possible, snapshot), False
    if snapshot["at"] is not None and at + 1 <= first["first"] and snapshot["shown"] != first["shown"]:
        return None, False
    if at > last["last"] and _another(history, possible[-1]["id"], snapshot):  # a new sign-in may not have been read yet
        return None, False
    return possible[-1], True


def _by_its_window(history, possible, snapshot):
    """The entry of the account that the end of the session's longest window tells, among several that are possible."""
    window, end = _longest(snapshot)
    if window is None:
        return None
    same = {ident for ident, ends in history["ends"].items() if any(one[:2] == [window, end] for one in ends)}
    if same:
        return next((entry for entry in reversed(possible) if {entry["id"]} == same), None)
    if snapshot["at"] > history["read"][-1]["last"]:
        return None  # it can be that of an account that nobody has read yet
    others = {entry["id"] for entry in possible if entry["id"] and _another(history, entry["id"], snapshot)}
    left = [i for i, entry in enumerate(possible) if entry["id"] and entry["id"] not in others]
    if len({possible[i]["id"] for i in left}) == 1 and others & {entry["id"] for entry in possible[:left[-1]]}:
        return possible[left[-1]]
    return None


def _longest(snapshot):
    return next(((window, snapshot["ends"][window]) for window in WINDOWS if window in snapshot["ends"]), (None, None))


def _another(history, ident, snapshot):
    """Whether the snapshot is of another account than this one for certain: when it was drawn, both had this window open, and
    its end is none of this account's. Once a window has started again, another end says nothing. An account of which this
    window was never seen, but another one that is open, is another one too."""
    (window, end), known = _longest(snapshot), history["ends"].get(ident, ())
    alike = [one for one in known if one[0] == window]
    if window is None or end <= snapshot["at"] or not any(one[1] > snapshot["at"] for one in alike or known):
        return False
    return not any(abs(one[1] - end) <= NEAR_SECONDS for one in alike)


# ==== selftest ====

def selftest():
    import shutil
    import tempfile
    import traceback

    failed, ran = [], [0]

    def check(name, ok, seen=""):
        ran[0] += 1
        if not ok:
            failed.append("%s: %r" % (name, seen))

    SECRET, ADDRESS = "made-up-token-of-a-person", "ana@example.com"
    ANA, TEAM = "0f3a77c1-1d2e-4a5b-8c6d-000000000001", "7d2f8c1a-6d4e-4f0a-9b7c-2e5a1d8c4b01"
    HASH = hashlib.sha256((ANA + "\n" + TEAM).encode()).hexdigest()[:16]
    temp = tempfile.mkdtemp(prefix="watchbill-account-")
    path = os.path.join(temp, ".claude.json")

    def put(value, name=path):
        """Written beside it and moved over it, as Claude Code does."""
        with open(name + ".new", "wb") as fh:
            fh.write(value if isinstance(value, bytes) else json.dumps(value).encode())
        os.replace(name + ".new", name)

    def account(**more):
        return {"numStartups": 7, "primaryApiKey": SECRET, "oauthAccount": dict({"accountUuid": ANA, "emailAddress": ADDRESS, "organizationUuid": TEAM, "organizationName": "Orchard Ltd",
                                                                                "displayName": "Ana", "planDisplayName": "Max"}, **more), "projects": {"/home/ana/x": {"history": [SECRET]}}}

    def read(value, reader=None):
        put(value)
        return (reader or Reader()).read(path)

    try:
        # ---- the file ----
        got = read(account())
        check("the id is made of the two ids, and the organization has its name", got == {"id": HASH, "organization": "Orchard Ltd", "shown": shown("Ana", "Max")}, got)
        check("another organization of the same person is another account", read(account(organizationUuid="x"))["id"] != HASH and read(account(accountUuid="x"))["id"] != HASH)
        check("without an organization", read(account(organizationUuid=None, organizationName=None)) == {"id": hashlib.sha256((ANA + "\n").encode()).hexdigest()[:16], "organization": "", "shown": shown("Ana", "Max")})
        for given, name, plan in ((dict(planDisplayName=None, organizationType="claude_enterprise"), "Ana", "Enterprise"), (dict(planDisplayName="", organizationType="claude_pro"), "Ana", "Pro"), (dict(planDisplayName=None, organizationType="claude_new"), "Ana", "claude_new"),
                                  (dict(planDisplayName=None), "Ana", ""), (dict(displayName=None), "", "Max"), (dict(displayName="A\x07n\\a\x85"), "Ana", "Max"), (dict(displayName=7), "7", "Max")):
            check("as the status line shows it: %r" % (given,), read(account(**given))["shown"] == shown(name, plan), given)
        check("another name or plan is shown in another way", len({shown("Ana", "Max"), shown("Ana", "Pro"), shown("Marko", "Max"), shown("AnaM", "ax"), shown("", "")}) == 5)
        check("what is no text is shown as nothing", shown(None, ["x"]) == shown("", "") == shown(" ", "\x00"))
        for name in (ADDRESS + "'s Organization", "ana@example", "@", "  ", "", 7, None, ["x"]):
            check("no name of an organization, or one that holds an address: %r" % (name,), read(account(organizationName=name)) == {"id": HASH, "organization": "", "shown": shown("Ana", "Max")}, read(account(organizationName=name)))
        check("a long one is cut", read(account(organizationName="x" * 1000))["organization"] == "x" * MOST_NAME)
        for name, value in (("no account", {"numStartups": 1}), ("null", {"oauthAccount": None}), ("no id of the person", account(accountUuid=None)), ("an empty one", account(accountUuid="")), ("one that is none", account(accountUuid=[ANA])),
                            ("an account of another kind", {"oauthAccount": [SECRET]})):
            check("nobody is signed in: %s" % name, read(value) == {}, read(value))
        whole = json.dumps(account()).encode()
        for name, data in (("a file that is just being written", whole[:-40]), ("an empty one", b""), ("one that is no object", b"[1]"), ("one that is no text", b"\xff\xfe" + whole), ("one nested too deep", b'{"a":' * 200000)):
            try:
                got = read(data)
            except BaseException:
                got = traceback.format_exc()
            check("it cannot be told: %s" % name, got is None, str(got)[-300:])
        os.unlink(path)
        check("nor without a file", Reader().read(path) is None)
        os.mkdir(path)
        check("nor of a folder", Reader().read(path) is None)
        os.rmdir(path)
        os.mkfifo(path)
        check("a pipe is not waited for", Reader().read(path) is None)
        os.unlink(path)
        found = {"id": HASH, "organization": "Orchard Ltd", "shown": shown("Ana", "Max")}
        put(account(), os.path.join(temp, "elsewhere.json"))
        os.symlink(os.path.join(temp, "elsewhere.json"), path)
        check("a link is followed", Reader().read(path) == found)
        os.unlink(path)
        os.symlink(os.path.join(temp, "nowhere"), path)
        check("one that leads nowhere", Reader().read(path) is None)
        os.unlink(path)
        big = account()
        big["projects"] = {"/home/ana/%d" % i: {"history": [SECRET * 20] * 10} for i in range(1000)}
        check("a file of megabytes", read(big) == found and os.path.getsize(path) > 4 << 20, os.path.getsize(path))
        global MOST_BYTES
        most, MOST_BYTES = MOST_BYTES, 1 << 20
        check("one that is larger than is read", Reader().read(path) is None)
        MOST_BYTES = most
        reader, loads = Reader(), []
        real = json.loads
        json.loads = lambda *args, **more: loads.append(1) or real(*args, **more)
        try:
            MOST_BYTES = 1 << 20
            Reader().read(path)
            MOST_BYTES = most
            os.unlink(path)
            os.mkfifo(path)
            Reader().read(path)
            os.unlink(path)
            check("nothing is made of a file that is too large, nor of a pipe", not loads, loads)
            check("it is read once", read(account(), reader)["id"] == HASH and reader.read(path)["id"] == HASH and len(loads) == 1, len(loads))
            put(whole[:-9])
            check("also a damaged one", reader.read(path) is None and reader.read(path) is None and len(loads) == 2, len(loads))
            put(account(organizationName="Bookstore"))
            check("and again once it has changed", reader.read(path) == dict(found, organization="Bookstore") and len(loads) == 3, len(loads))
            def fails(*args):
                raise MemoryError()

            json.loads, reader = fails, Reader()
            got = reader.read(path)
            json.loads = real
            check("what fails for another reason than the file itself is tried again", got is None and reader.read(path) == dict(found, organization="Bookstore"), got)
        finally:
            json.loads = real
        free = os.open(temp, os.O_RDONLY)
        os.close(free)
        for name in (path, temp, os.path.join(temp, "nowhere")):
            Reader().read(name)
        after = os.open(temp, os.O_RDONLY)
        os.close(after)
        check("no file is left open", after == free, (free, after))
        kept = repr(vars(reader)) + repr(read(account(), reader))
        check("nothing else of the file is kept", not [word for word in (SECRET, ADDRESS, ANA, TEAM, "/home/ana", "Ana") if word in kept], kept)

        # ---- the history ----
        def nothing():
            return {"read": [], "ends": {}}

        first, second = {"id": "a" * 16, "organization": "Orchard Ltd", "shown": shown("Ana", "Max")}, {"id": "b" * 16, "organization": "", "shown": shown("Ana", "Team")}
        third = dict(second, id="c" * 16)
        history = nothing()
        for now in range(1000, 1600, 60):
            history = noted(history, first, float(now))
        check("one account, read again and again, is one entry", history == {"read": [dict(first, first=1000.0, last=1540.0)], "ends": {}}, history)
        check("a reading that could not be made changes nothing", noted(history, None, 1600.0) == history)
        check("another name of the same one", noted(history, dict(first, organization="Orchard"), 1600.0)["read"] == [dict(first, organization="Orchard", first=1000.0, last=1600.0)])
        check("how it was shown at first stays", noted(history, dict(first, shown=shown("Ana", "Pro")), 1600.0)["read"][0]["shown"] == first["shown"])
        before = json.dumps(history)
        two = noted(history, second, 1600.0)
        check("another account begins another entry, and what was handed in is not changed", two["read"] == history["read"] + [dict(second, first=1600.0, last=1600.0)] and json.dumps(history) == before, two)
        out = noted(history, {}, 1600.0)
        check("nobody is an entry too", out["read"][-1] == {"id": None, "organization": "", "shown": "", "first": 1600.0, "last": 1600.0}, out)
        many = nothing()
        for i in range(150):
            many = noted(many, {"id": "%016x" % i, "organization": "", "shown": ""}, 1000.0 + i)
        check("the last hundred are kept", len(many["read"]) == MOST_ENTRIES and many["read"][-1]["id"] == "%016x" % 149, len(many["read"]))
        check("and the ends of those alone", noted(dict(two, ends={"a" * 16: [["seven_day", 5, 5]], "d" * 16: [["seven_day", 5, 5]]}), second, 1601.0)["ends"] == {"a" * 16: [["seven_day", 5, 5]]})
        whole = dict(two, ends={"a" * 16: [["seven_day", 50000, 1500], ["spend_limit", 70000, 1500]]})
        check("it comes back from a file as it was", held(json.loads(json.dumps(whole))) == whole, held(whole))
        for bad in (None, 3, [], {}, [3], [dict(first)], [dict(first, first="x", last=1)], [dict(first, id="x", first=1, last=2)], [dict(first, organization=3, first=1, last=2)], [dict(first, shown=None, first=1, last=2)], [dict(first, first=True, last=2)], [dict(first, first=1, last=float("nan"))]):
            for value in (bad, {"read": bad}):
                check("a damaged one is none: %r" % (value,), held(value) == nothing() and noted(value, first, 5.0)["read"] == [dict(first, first=5.0, last=5.0)] and of(value, 1, drawn({"at": 2}), 3) is None, held(value))
        for bad in (None, 3, [], {"x": [["seven_day", 5, 5]]}, {"a" * 16: []}, {"a" * 16: 3}, {"a" * 16: [3]}, {"a" * 16: [["seven_day", 5]]}, {"a" * 16: [["week", 5, 5]]}, {"a" * 16: [["seven_day", "5", 5]]}, {"a" * 16: [["seven_day", 5, float("nan")]]}):
            check("damaged ends cost the readings nothing: %r" % (bad,), held(dict(two, ends=bad)) == two, held(dict(two, ends=bad)))
        check("a clock that was set back", noted(history, first, 500.0)["read"] == [dict(first, first=500.0, last=500.0)], noted(history, first, 500.0))

        # ---- what a snapshot says ----
        def rates(week=None, month=None):
            return {"rate_limits": {name: {"used_percentage": 5, "resets_at": end} for name, end in (("five_hour", 7), ("seven_day", week), ("spend_limit", month)) if end is not None}}

        got = drawn({"at": 1500, "account": "Ana", "plan": "Max", "route": "", "input": rates(50000.6, 70000), "usage": [{"name": "7d", "percent": 5, "resets_at": 9}]})
        check("the ends of its long windows, out of the session's own input", got == {"at": 1500, "shown": shown("Ana", "Max"), "route": False, "ends": {"seven_day": 50000, "spend_limit": 70000}}, got)
        check("the plan usage is that of whoever is signed in, and says nothing of the session", drawn({"at": 1500, "usage": [{"name": "7d", "percent": 5, "resets_at": 9}]})["ends"] == {})
        for value in ({}, {"input": 3}, {"input": {"rate_limits": []}}, {"input": {"rate_limits": {"seven_day": 3}}}, {"input": rates("x")}, {"input": rates(float("inf"))}, {"input": rates(True)}, {"at": "x"}):
            check("what it does not say: %r" % (value,), drawn(value) == {"at": None, "shown": shown("", ""), "route": False, "ends": {}}, drawn(value))

        # ---- the account of a session ----
        def snap(at, plan="Max", name="Ana", route="", **ends):
            return drawn({"at": at, "account": name, "plan": plan, "route": route, "input": rates(**ends)} if at is not None else {})

        def who(history, started, at, now, **more):
            got = of(history, started, snap(at, **more), now)
            return got and got["id"][0]

        #            a was read from 1000 to 1540, b from 1600 to 2200
        two = noted(two, second, 2200.0)
        for name, started, at, now, wanted in (
                ("one account all its life", 1100, 1500, 1550, "a"), ("with no snapshot", 1100, None, 1550, "a"), ("a snapshot newer than the last reading", 1100, 1560, 1565, "a")):
            check("before anybody signed in anew: %s" % name, who(history, started, at, now) == wanted, who(history, started, at, now))
        for name, started, at, now, wanted in (
                ("its snapshot is from before the change", 1100, 1500, 2210, "a"), ("its snapshot is from after it: the limits can be those of either", 1100, 1700, 2210, None), ("or from the minute of the change", 1100, 1570, 2210, None),
                ("no snapshot", 1100, None, 2210, None), ("started after the change", 1700, 2000, 2210, "b"), ("with no snapshot", 1700, None, 2210, "b"), ("started in the minute of the change", 1570, 2000, 2210, None),
                ("started before the first reading of all", 10, 1500, 2210, "a"), ("a snapshot from before it", 10, 900, 2210, "a")):
            check("a person signed in with another account: %s" % name, who(two, started, at, now) == wanted, who(two, started, at, now))
        for name, at, seen, wanted in (("as the account that was read first", 900, {}, "a"), ("another plan: the person has signed in anew since", 900, {"plan": "Team"}, None), ("another name", 998, {"name": "Marko"}, None),
                                       ("of the second of the first reading", 999.5, {"plan": "Team"}, "a"), ("from after it: that reading says more", 1500, {"plan": "Team"}, "a")):
            check("a snapshot from before the first reading shows %s" % name if at < 999 else "one %s" % name, who(history, 10, at, 1550, **seen) == wanted, who(history, 10, at, 1550, **seen))
        for started, at in ((None, 1500), ("x", 1500), (float("nan"), 1500)):
            check("a session with no start: %r" % (started,), who(history, started, at, 1550) is None)
        check("one with a route has none", who(history, 1100, 1500, 1550, route="Bedrock") is None)
        out = noted(noted(history, {}, 1600.0), {}, 1660.0)
        check("nobody is signed in any more: what was drawn before has its account", who(out, 1100, 1500, 1670) == "a" and who(out, 1100, 1650, 1670) is None and who(out, 1100, None, 1670) is None)
        back = noted(out, first, 1720.0)
        check("and the same one again", who(back, 1100, 1730, 1740) == "a" and who(back, 1100, None, 1740) == "a")
        check("signed in only after the start", who(noted(noted(nothing(), {}, 100.0), first, 160.0), 90, None, 170) == "a")
        there_and_back = noted(two, first, 2260.0)
        check("another one and back: one that saw both has none", who(there_and_back, 1100, 2270, 2280) is None and who(there_and_back, 2265, 2270, 2280) == "a")
        check("not read for long: what was drawn before has its account, and nothing else", who(history, 1100, 1500, 9000) == "a" and who(history, 1100, None, 9000) is None and who(history, 1100, 8990, 9000) is None)
        check("nothing read yet", who(nothing(), 1100, 1500, 1600) is None)
        check("what comes back is an id, a name, and that it is the one signed in", of(history, 1100, snap(1500), 1550) == {"id": "a" * 16, "organization": "Orchard Ltd", "signed_in": True}, of(history, 1100, snap(1500), 1550))

        # ---- told apart by the end of the longest window ----
        OF_A, OF_B, OF_C = 50000, 60000, 65000

        def round_(history, found, now, *sessions):
            """A reading, and what these sessions' snapshots show then: (started, at, {window: end})."""
            return learnt(noted(history, found, float(now)), [(started, snap(at, **ends)) for started, at, ends in sessions], now)

        # three are open while the person signs in with another account
        known = round_(history, first, 1560, (1100, 1500, {"week": OF_A}), (1200, 1550, {"week": OF_A, "month": 70000}), (1300, 1400, {"week": OF_A}), (1350, None, {}))
        check("what is known of an account: when its windows end", known["ends"] == {"a" * 16: [["seven_day", OF_A, 1550], ["spend_limit", 70000, 1550]]}, known)
        check("of a session with a route nothing is", learnt(history, [(1100, snap(1500, route="API key", week=OF_A))], 1550) == history)
        switched = round_(known, second, 1620)
        check("one goes on under the account before", who(switched, 1100, 1610, 1625, week=OF_A) == "a" and of(switched, 1100, snap(1610, week=OF_A), 1625)["signed_in"] is False, who(switched, 1100, 1610, 1625, week=OF_A))
        check("one answers under the new one", who(switched, 1200, 1610, 1625, week=OF_B) == "b", who(switched, 1200, 1610, 1625, week=OF_B))
        check("one says nothing since: its snapshot has the account before", who(switched, 1300, 1400, 1625, week=OF_A) == "a")
        check("one that has no snapshot, or none with limits, has no account", who(switched, 1350, None, 1625) is None and who(switched, 1350, 1610, 1625) is None)
        check("nor one of which only the five hours are known", of(switched, 1350, drawn({"at": 1610, "input": {"rate_limits": {"five_hour": {"resets_at": 9999}}}}), 1625) is None)
        check("one that was drawn after the last reading is told once that reading has come", who(switched, 1200, 1622, 1625, week=OF_B) is None and who(round_(switched, second, 1680), 1200, 1622, 1685, week=OF_B) == "b")
        after = round_(switched, second, 1680, (1100, 1670, {"week": OF_A}), (1200, 1650, {"week": OF_B}))
        check("and then known by its end, in every round", after["ends"]["b" * 16] == [["seven_day", OF_B, 1650]] and who(after, 1200, 1690, 1695, week=OF_B) == "b", after)
        check("what was handed in is not changed", "b" * 16 not in switched["ends"])

        # nothing is known of the account before
        blank = round_(round_(history, second, 1620), second, 1680, (1100, 1650, {"week": OF_B}))
        check("of the account before nothing is known: none", who(blank, 1100, 1650, 1685, week=OF_B) is None and blank["ends"] == {}, blank)
        proven = round_(blank, second, 1740, (1700, 1730, {"week": OF_B}))
        check("until a session that began after the change has the same end", who(proven, 1100, 1650, 1745, week=OF_B) == "b" and who(proven, 1100, 1650, 1745, week=OF_A) is None, proven)

        check("an older snapshot with an end that is known changes nothing", learnt(after, [(1200, snap(1610, week=OF_B))], 1685) == after)
        check("the plan usage in a snapshot from before the change is its own account's", of(after, 1300, snap(1400, week=OF_A), 1685)["signed_in"] is True)

        # back to the first one
        again = round_(after, first, 1740)
        check("a switch back: each has the account of its end", who(again, 1100, 1730, 1745, week=OF_A) == "a" and who(again, 1200, 1730, 1745, week=OF_B) == "b" and who(again, 1100, 1730, 1745) is None)
        check("and which one is signed in", of(again, 1100, snap(1738, week=OF_A), 1745)["signed_in"] is True and of(again, 1200, snap(1738, week=OF_B), 1745)["signed_in"] is False)
        check("one that shows another end than both has none", who(again, 1100, 1735, 1745, week=OF_C) is None)
        more = round_(again, third, 1800)
        check("a third one: another end than both before is that of the third", who(more, 1100, 1795, 1805, week=OF_C) == "c", who(more, 1100, 1795, 1805, week=OF_C))
        check("with two of which nothing is known there is none", who(round_(round_(known, second, 1620), third, 1680), 1100, 1675, 1685, week=OF_C) is None)
        before = round_(round_(round_(nothing(), third, 500, (400, 500, {"week": OF_C})), first, 1000, (990, 1000, {"week": OF_A})), second, 1200)
        check("an end that is known of an account from before the session is not that of the new one", who(before, 1100, 1190, 1205, week=OF_C) is None and who(before, 1100, 1190, 1205, week=OF_B) == "b" and len(before["ends"]) == 2, before)

        # while no reporter ran
        slept = held(json.loads(json.dumps(known)))
        slept = round_(slept, second, 90000 - 50000, (39990, 39995, {"week": OF_B}), (1100, 39000, {"week": OF_A}))
        check("a switch while no reporter ran: the one whose start brought it back, and one from before", who(slept, 39990, 39995, 40005, week=OF_B) == "b" and who(slept, 1100, 39000, 40005, week=OF_A) == "a", slept)

        # two accounts with one end
        twins = round_(switched, second, 1680, (1650, 1670, {"week": OF_A}))
        check("two accounts with the same end cannot be told apart", who(twins, 1100, 1670, 1685, week=OF_A) is None and who(twins, 1650, 1670, 1685, week=OF_A) == "b", twins)
        check("nor are two ends within a minute known to be two", who(switched, 1200, 1610, 1625, week=OF_A + 30) is None and who(switched, 1200, 1610, 1625, week=OF_A + 61) == "b")

        shared = round_(round_(round_(nothing(), third, 500, (400, 500, {"week": OF_A})), first, 1000, (1000, 1000, {"week": OF_A})), second, 1200)
        shared = round_(round_(shared, second, 1260, (1210, 1220, {"week": OF_B})), first, 1400)
        check("nor where the other one was there before the session", who(shared, 1100, 1390, 1405, week=OF_A) is None and len(shared["ends"]) == 3 and who(shared, 1100, 1390, 1405, week=OF_B) == "b", shared)

        # a window that starts again
        late = round_(round_(known, first, 49990), second, OF_A + 100)
        check("the window of the account before has started again meanwhile: another end says nothing", who(late, 1100, OF_A + 90, OF_A + 105, week=OF_A + 604800) is None, who(late, 1100, OF_A + 90, OF_A + 105, week=OF_A + 604800))
        check("until it is known of whom it is", who(round_(late, second, OF_A + 160, (OF_A + 110, OF_A + 150, {"week": OF_A + 604800})), 1100, OF_A + 90, OF_A + 165, week=OF_A + 604800) == "b")
        check("one that is idle still shows the end that has passed", who(late, 1100, OF_A + 90, OF_A + 105, week=OF_A) == "a")
        anew = round_(round_(known, first, 49990), first, OF_A + 100, (1100, OF_A + 90, {"week": OF_A + 604800}))
        anew = round_(anew, second, OF_A + 200)
        check("an end that had passed when it was drawn says only whose it is", who(anew, 1100, OF_A + 190, OF_A + 205, week=40000) is None and who(anew, 1100, OF_A + 190, OF_A + 205, week=OF_A) == "a" and who(anew, 1100, OF_A + 190, OF_A + 205, week=OF_B + 604800) == "b", anew)

        # the month, where there is no week
        paid = round_(round_(history, first, 1560, (1100, 1500, {"month": 70000})), second, 1620)
        check("without a week, the month", who(paid, 1100, 1610, 1625, month=70000) == "a" and who(paid, 1100, 1610, 1625, month=80000) == "b")
        check("a week where the account before has a month alone, and the other way round", who(paid, 1100, 1610, 1625, week=OF_B, month=70000) == "b" and who(round_(round_(history, first, 1560, (1100, 1500, {"week": OF_A})), second, 1620), 1100, 1610, 1625, month=80000) == "b")
        check("the week goes before the month", who(switched, 1100, 1610, 1625, week=OF_B, month=70000) == "b")

        # the minute until the change is read
        unread = learnt(known, [(1100, snap(1590, week=OF_B)), (1580, snap(1590, week=OF_B))], 1595)
        check("before the change is read, the end of the new account is not taken for that of the old one", unread == known, unread)
        check("nor where nothing is known of the old one", learnt(history, [(1100, snap(1590, week=OF_B))], 1595) == history)
        check("and the session has no account meanwhile", who(known, 1100, 1590, 1595, week=OF_B) is None and who(known, 1580, 1590, 1595, week=OF_B) is None and who(known, 1100, 1590, 1595, week=OF_A) == "a")
        check("one drawn in the second of the reading counts", round_(history, first, 1560.4, (1100, 1560, {"week": OF_A}))["ends"] == {"a" * 16: [["seven_day", OF_A, 1560]]})
        check("nobody is signed in any more: its end still says whose the limits are", who(round_(known, {}, 1620), 1100, 1610, 1625, week=OF_A) == "a" and who(round_(known, {}, 1620), 1100, 1610, 1625, week=OF_B) is None)

        # which are learnt first, and how many
        both = [(1100, snap(1610, week=OF_C)), (1200, snap(1605, week=OF_B)), (1615, snap(1618, week=OF_B))]
        mixed = [learnt(switched, several, 1625) for several in (both[:2], both[1::-1])]
        check("the order of the sessions says nothing", mixed[0] == mixed[1] and mixed[0]["ends"]["b" * 16] == [["seven_day", OF_B, 1605]], mixed)
        sure = learnt(noted(switched, second, 1640.0), [(1100, snap(1610, week=OF_C)), (1625, snap(1630, week=OF_B))], 1645)
        check("a session of one account alone goes before one that is told by its end", sure["ends"]["b" * 16] == [["seven_day", OF_B, 1630]], sure)
        lot = known
        for i in range(30):
            lot = round_(lot, first, 1561 + i, (1100, 1561 + i, {"week": OF_A + 100 * i}))
        check("the last twenty ends of an account are kept", len(lot["ends"]["a" * 16]) == MOST_ENDS and lot["ends"]["a" * 16][-1] == ["seven_day", OF_A + 2900, 1590], lot["ends"])
    finally:
        shutil.rmtree(temp, ignore_errors=True)
    for line in failed:
        print("FAIL " + line[:900])
    print("watchbill_account selftest: %d/%d passed" % (ran[0] - len(failed), ran[0]))
    return 1 if failed else 0


def main(argv):
    if argv != ["--selftest"]:
        print("usage: watchbill_account.py --selftest", file=sys.stderr)
        return 2
    return selftest()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
