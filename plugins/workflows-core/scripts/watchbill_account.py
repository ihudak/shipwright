#!/usr/bin/env python3
"""watchbill_account.py — with which Claude account the sessions of one Claude folder work, where that is certain.

  watchbill_account.py --selftest

watchbill.py reads the sign-in with it, and watchbill_report.py asks it for the accounts. Both load it by path.

Claude Code keeps who is signed in under oauthAccount in .claude.json, for all sessions of one folder together. That file
also holds keys and the person's e-mail address, so the fields of FIELDS are taken out of it by name, and nothing else of it
leaves Reader.read, neither in a value nor in an exception.

  Reader().read(path)   {"id", "organization", "account", "plan", "kind"}; {} where nobody is signed in; None where that cannot
                        be told now: the file is missing, just being written, or damaged. While its time and size are
                        the same it is not read again
  noted(history, found, now, apart)    the history with this reading
  drawn(snapshot)       what a snapshot of the status line says of the account, for the next two
  learnt(history, several, now)    the history with what the open sessions teach
  of(history, several, now)        {session id: its account}, without those of which it is not certain

  id             the first 16 hex digits of the SHA-256 of the two ids, with a line feed between them: the same on every
                 machine, and made of nothing that could be guessed
  organization, account, plan    its names, as the status line shows them, or "" where one holds an @: an organization of a
                 person's own is made of their address, and so can their name be
  kind           Claude Code's word for the organization, such as claude_enterprise

Which account a session has:

  1. Taught: a session that began after a reading of the sign-in, and during whose life no other sign-in was read until its
     snapshot was drawn, has that account, and teaches it the end of its seven days. Nothing else teaches. The session has
     to have begun SETTLE_SECONDS after a change, and its snapshot has to be as old when the last of these readings is made;
     while they still go on, that second margin holds for a session with such an end alone. Where the readings begin because
     the reporter started, and not with a change, a session that began up to BROUGHT_SECONDS before them counts too: it is
     the one that started the reporter, as each does in a container. Of these, one that began more than TEACHES_SECONDS
     before them has the account and teaches nothing.
  2. Known end: a session whose seven days end at a time that is taught for one account has that account, whatever the times
     say. Taught for two: none.
  3. One account alone: where no change of the sign-in was ever seen by this reporter, or those before it under its name,
     and all open sessions whose seven days have not passed show one and the same end, or none at all, they have the account
     signed in, but for one that shows seven days where that account is a SEAT. This teaches nothing, and it ends with the
     first change or the first second end. After a time in which nobody looked it holds for sessions alone that began no more
     than BROUGHT_SECONDS before the first reading.
  4. All other sessions have none.

An end that has passed counts for nothing. A session with a route, such as Bedrock, has no account. Only the session's own
input tells its end: the plan usage in a snapshot is that of whoever was signed in when it was fetched.

Why it takes both readings, the one before the session began and the one after its snapshot was drawn: nothing says when a
running session takes a new sign-in over, or whether, and its status line then names the new account beside the limits of the
old one. Two readings of one account hold together only where they are GAP_SECONDS apart at most: nobody signs in twice in
that time. Where nobody looked for longer, somebody can have been signed in meanwhile and gone again. So then a new line
begins in the history, for the same account too, and a session from before it, drawn since, goes by its end alone. Until
then a file that cannot be read takes nothing away. Who signs out and in again with the same account within
SIGNED_OUT_SECONDS has changed nothing.

Why it has to settle: a sign-in writes its token and its file at two moments. Between them a session can answer under an
account that the file does not name. Its end would stand for two accounts until the week is over, and one that shows none
would stand under the wrong one for as long as it is silent.

A history is what its caller keeps in the state file:

  {"read": [{"id": str | None, "first", "last", "start"}],    the oldest first: all readings from first to last gave this
                                                     account, and held together; None is for nobody. start: whether first is
                                                     a reporter's first reading, with the account as it was before; else the
                                                     line begins with a change, or after a time in which it could not look
   "accounts": {id: {"organization", "account", "plan", "kind", "ends": [the ends it was taught]}},
   "changed": when the last change of the sign-in was read | None,
   "one": the one end that all open sessions showed so far | None for none | False once there was a second one}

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
MOST_LINES = 100   # of the history
MOST_ENDS = 20     # of an account
GAP_SECONDS = 30
SETTLE_SECONDS = 15  # between the two moments at which a sign-in writes its token and its file, at most
BROUGHT_SECONDS = 60  # from the start of a session to the first reading of the reporter that it started: it may ask first
TEACHES_SECONDS = 10  # one that began longer before that reading teaches nothing: somebody can have signed in elsewhere
SIGNED_OUT_SECONDS = 600  # the same account again after less is no change
FETCH_SECONDS = 25  # how long after a change a reply on the plan usage can still come in for the account before
USAGE_SECONDS = 3600  # how old a reply the status line draws
MOST_NAME = 300
ID_RE = re.compile(r"[0-9a-f]{16}")
FIELDS = ("accountUuid", "organizationUuid", "organizationName", "displayName", "planDisplayName", "organizationType")
SEAT = "claude_enterprise"  # the kind of account that has a budget alone, and shows no seven days
NAMES = ("organization", "account", "plan")
KEPT = NAMES + ("kind",)
PLANS = {"claude_pro": "Pro", "claude_max": "Max", "claude_team": "Team", "claude_enterprise": "Enterprise"}  # as statusline-command.sh


# ==== the file ====

def _taken(text):
    """What is taken of the file's text."""
    value = json.loads(text)
    if not isinstance(value, dict):
        return None
    account = value.get("oauthAccount")
    account = account if isinstance(account, dict) else {}
    person, company, organization, name, plan, kind = (account.get(field) for field in FIELDS)
    if not isinstance(person, str) or not person:
        return {}
    ids = person + "\n" + (company if isinstance(company, str) else "")
    return {"id": hashlib.sha256(ids.encode("utf-8", "surrogatepass")).hexdigest()[:16], "organization": _name(organization),
            "account": _name(name), "plan": _name(plan) or PLANS.get(_name(kind), _name(kind)), "kind": _name(kind)}


def _name(value):
    return value.strip()[:MOST_NAME] if isinstance(value, str) and "@" not in value else ""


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


# ==== the history ====

def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and -1e15 < value < 1e15


def _is_id(value):
    return isinstance(value, str) and bool(ID_RE.fullmatch(value))


def held(value):
    """A history that comes from a file, as it was, or an empty one where anything of it is damaged."""
    empty = {"read": [], "accounts": {}, "changed": None, "one": None}
    if not isinstance(value, dict) or set(value) != set(empty):
        return empty
    read, accounts, changed, one = (value[name] for name in empty)
    if not (isinstance(read, list) and isinstance(accounts, dict) and (changed is None or _number(changed)) and (one is None or one is False or _number(one))):
        return empty
    for line in read:
        if not (isinstance(line, dict) and set(line) == {"id", "first", "last", "start"} and isinstance(line["start"], bool) and _number(line["first"]) and _number(line["last"]) and (line["id"] is None or _is_id(line["id"]) and line["id"] in accounts)):
            return empty
    for ident, account in accounts.items():
        if not (_is_id(ident) and isinstance(account, dict) and set(account) == {*KEPT, "ends"} and all(isinstance(account[name], str) for name in KEPT)
                and isinstance(account["ends"], list) and all(map(_number, account["ends"]))):
            return empty
    return {"read": [dict(line) for line in read], "accounts": {ident: dict(account, ends=list(account["ends"])) for ident, account in accounts.items()}, "changed": changed, "one": one}


def noted(history, found, now, apart=None):
    """The history with this reading; found as Reader.read gives it. apart: the seconds since the last one that gave
    something, by a clock that stands while the machine sleeps; None where this process has made none yet."""
    history = held(history)
    if found is None:
        return history
    read, accounts, ident = history["read"], history["accounts"], found.get("id")
    last = read[-1] if read else None
    # a clock that was set back shows the same times once more: they must not fall into a line from before
    read = [dict(line, last=min(line["last"], now)) for line in read if line["first"] <= now]
    together = last is not None and last["first"] <= now and 0 <= (now - last["last"] if apart is None else apart) <= GAP_SECONDS
    if together and last["id"] is None and len(read) > 1 and read[-2]["id"] == ident and last["first"] - read[-2]["last"] <= GAP_SECONDS and now - last["first"] < SIGNED_OUT_SECONDS:
        last = read[-2]  # signed out, and in again as the same one
        read.pop()
    if together and last["id"] == ident:
        read[-1]["last"] = now
    else:
        another = last is not None and last["id"] != ident
        if ident and another:
            history["changed"] = now
        read = read[-MOST_LINES + 1:] + [{"id": ident, "first": now, "last": now, "start": apart is None and not another}]
    if ident:
        accounts[ident] = {**{name: found.get(name) or "" for name in KEPT}, "ends": accounts.get(ident, {}).get("ends", [])}
    return _tidy(dict(history, read=read), now)


def _tidy(history, now):
    """Without ends that have passed, and without accounts of which nothing else is known."""
    signed_in, accounts = {line["id"] for line in history["read"]}, {}
    for ident, account in history["accounts"].items():
        ends = [end for end in account["ends"] if end > now][-MOST_ENDS:]
        if ends or ident in signed_in:
            accounts[ident] = dict(account, ends=ends)
    return dict(history, accounts=accounts)


# ==== the sessions ====

def drawn(snapshot):
    """What a snapshot says of the account: {"at", "route", "end": that of its seven days | None, "usage_at": when its plan
    usage was fetched | None}."""
    at, given = snapshot.get("at"), snapshot.get("input")
    rates = given.get("rate_limits") if isinstance(given, dict) else None
    week = rates.get("seven_day") if isinstance(rates, dict) else None
    end = week.get("resets_at") if isinstance(week, dict) else None
    return {"at": at if _number(at) else None, "route": bool(snapshot.get("route")), "end": int(end) if _number(end) else None,
            "usage_at": snapshot["usage_at"] if _number(snapshot.get("usage_at")) else None}


def learnt(history, several, now):
    """The history with what the open sessions teach: several, {session id: (when its process started, what drawn gives)}, all
    of them, read before the reading that noted was given last."""
    history = held(history)
    for started, snapshot in several.values():
        end = snapshot["end"]
        if snapshot["route"] or end is None or end <= now:
            continue
        if history["one"] is not False:
            history["one"] = end if history["one"] is None or history["one"] <= now or history["one"] == end else False
        line = _line(history, started, snapshot, now, counts=True)
        if line and line["id"] and started >= line["first"] - TEACHES_SECONDS and end not in history["accounts"][line["id"]]["ends"]:
            history["accounts"][line["id"]]["ends"].append(end)
    return _tidy(history, now)


def _line(history, started, snapshot, now, counts=False):
    """The first rule: the line of the history in which the session began and its snapshot was drawn, or in which it is still,
    where it has none. counts: whether it is asked for the end of its seven days, which has to be older and to have been seen
    by this line. A snapshot's time is in whole seconds: one of the second of the start can be of the process before."""
    read, at = history["read"], now if snapshot["at"] is None else snapshot["at"]
    if not _number(started) or at < started:
        return None
    for line in reversed(read):
        begins = line["first"] + (-BROUGHT_SECONDS if line["start"] else SETTLE_SECONDS)
        # the line that is still open goes on through a round in which the file cannot be read
        ends = line["last"] + (GAP_SECONDS if line is read[-1] and not counts else -SETTLE_SECONDS)
        if begins <= started and at <= ends and not (counts and at < line["first"]):
            return line
    return None


def _alone(history, started, snapshot, now):
    """The third rule: whether the session has the account signed in because there was never a sign of another one. A session
    that was open while nobody looked has seen what nobody knows; before the very first reading, that is what is risked."""
    read, end = history["read"], snapshot["end"]
    if not read or history["changed"] is not None or history["one"] is False or now > read[-1]["last"] + GAP_SECONDS or end is not None and end <= now:
        return False
    if end is not None and read[-1]["id"] and history["accounts"][read[-1]["id"]]["kind"] == SEAT:
        return False  # it is of another account
    return _number(started) and (len(read) == 1 or started >= read[-1]["first"] - BROUGHT_SECONDS)


def of(history, several, now):
    """{session id: {"id", "organization", "account", "plan", "kind", "usage"}} of these sessions, as learnt takes them: those of whose
    account it is certain. usage: whether the plan usage in its snapshot is that account's own."""
    history, found = held(history), {}
    signed_in = history["read"][-1]["id"] if history["read"] else None
    for sid, (started, snapshot) in several.items():
        if snapshot["route"]:
            continue
        end = snapshot["end"] if snapshot["end"] is not None and snapshot["end"] > now else None
        taught = [ident for ident, account in history["accounts"].items() if end in account["ends"]]
        line = _line(history, started, snapshot, now, counts=end is not None)
        if taught:
            ident = taught[0] if len(taught) == 1 else None
        elif line:
            ident = line["id"]
        else:
            ident = signed_in if _alone(history, started, snapshot, now) else None
        if ident:
            account = history["accounts"][ident]
            found[sid] = dict({name: account[name] for name in KEPT}, id=ident, usage=ident == signed_in and _own_usage(history, snapshot))
    return found


def _own_usage(history, snapshot):
    """Whether the plan usage in the snapshot was fetched for the account signed in, since the last change. An older
    status line does not say when that was: then no reply from before the change may be left that it could draw."""
    fetched, changed = snapshot["usage_at"], history["changed"]
    if fetched is None:
        return changed is None or snapshot["at"] is not None and snapshot["at"] >= changed + FETCH_SECONDS + USAGE_SECONDS
    return (changed is None or fetched >= changed) and any(line["first"] + FETCH_SECONDS <= fetched <= line["last"] - SETTLE_SECONDS for line in history["read"])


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
                                                                                "displayName": "Ana", "planDisplayName": "Max", "organizationType": "claude_max"}, **more), "projects": {"/home/ana/x": {"history": [SECRET]}}}

    def read(value, reader=None):
        put(value)
        return (reader or Reader()).read(path)

    try:
        # ---- the file ----
        got = read(account())
        check("the id is made of the two ids, and the organization has its name", got == {"id": HASH, "organization": "Orchard Ltd", "account": "Ana", "plan": "Max", "kind": "claude_max"}, got)
        check("another organization of the same person is another account", read(account(organizationUuid="x"))["id"] != HASH and read(account(accountUuid="x"))["id"] != HASH)
        check("without an organization", read(account(organizationUuid=None, organizationName=None)) == {"id": hashlib.sha256((ANA + "\n").encode()).hexdigest()[:16], "organization": "", "account": "Ana", "plan": "Max", "kind": "claude_max"})
        for given, name, plan in ((dict(planDisplayName=None, organizationType="claude_enterprise"), "Ana", "Enterprise"), (dict(planDisplayName="", organizationType="claude_pro"), "Ana", "Pro"), (dict(planDisplayName=None, organizationType="claude_new"), "Ana", "claude_new"),
                                  (dict(planDisplayName=None, organizationType=None), "Ana", ""), (dict(displayName=None), "", "Max"), (dict(displayName=7), "", "Max"), (dict(displayName=ADDRESS), "", "Max"), (dict(displayName=" Ana ", planDisplayName=ADDRESS, organizationType=""), "Ana", "")):
            got = read(account(**given))
            check("its name and plan: %r" % (given,), (got["account"], got["plan"]) == (name, plan), got)
        check("what kind of account it is", [read(account(organizationType=kind))["kind"] for kind in ("claude_enterprise", None, 3)] == ["claude_enterprise", "", ""])
        for name in (ADDRESS + "'s Organization", "ana@example", "@", "  ", "", 7, None, ["x"]):
            check("no name of an organization, or one that holds an address: %r" % (name,), read(account(organizationName=name)) == {"id": HASH, "organization": "", "account": "Ana", "plan": "Max", "kind": "claude_max"}, read(account(organizationName=name)))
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
        found = {"id": HASH, "organization": "Orchard Ltd", "account": "Ana", "plan": "Max", "kind": "claude_max"}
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
        check("nothing else of the file is kept", not [word for word in (SECRET, ADDRESS, ANA, TEAM, "/home/ana") if word in kept], kept)

        # ---- the history ----
        A, B, C = ({"id": letter * 16, "organization": letter.upper() + " Ltd", "account": "Ana", "plan": "Max", "kind": "claude_max"} for letter in "abc")
        nothing = {"read": [], "accounts": {}, "changed": None, "one": None}

        def line(one, first, last, start=False):
            return {"id": one and one["id"], "first": first, "last": last, "start": start}

        def entry(one, *ends):
            return {"organization": one["organization"], "account": one["account"], "plan": one["plan"], "kind": one["kind"], "ends": list(ends)}

        history = nothing
        for now in range(1000, 1060, 5):
            history = noted(history, A, now, 5.0 if now > 1000 else None)
        check("one account, read again and again, is one line", history == dict(nothing, read=[line(A, 1000, 1055, True)], accounts={A["id"]: entry(A)}), history)
        check("a reading that could not be made changes nothing", noted(history, None, 1060, 5) == history)
        check("its names are those read last", noted(history, dict(A, plan="Pro", account="Ana K"), 1060, 5)["accounts"] == {A["id"]: dict(entry(A), plan="Pro", account="Ana K")})
        before = json.dumps(history)
        two = noted(history, B, 1060, 5)
        check("another account begins a line", two == dict(nothing, read=[line(A, 1000, 1055, True), line(B, 1060, 1060)], accounts={A["id"]: entry(A), B["id"]: entry(B)}, changed=1060), two)
        check("what was handed in is not changed", json.dumps(history) == before)
        # nobody is signed in for a while
        for name, steps, lines, changed in (
                ("the same one again", [({}, 1060, 5), (A, 1065, 5)], [line(A, 1000, 1065, True)], None),
                ("after nearly ten minutes", [({}, 1060, 5)] + [({}, t, 20) for t in range(1080, 1660, 20)] + [(A, 1659, 19)], [line(A, 1000, 1659, True)], None),
                ("after ten minutes", [({}, 1060, 5)] + [({}, t, 20) for t in range(1080, 1660, 20)] + [(A, 1660, 20)], [line(A, 1000, 1055, True), line(None, 1060, 1640), line(A, 1660, 1660)], 1660),
                ("another one", [({}, 1060, 5), (B, 1065, 5)], [line(A, 1000, 1055, True), line(None, 1060, 1060), line(B, 1065, 1065)], 1065),
                ("the same one, once a reporter has followed at once", [({}, 1060, 5), ({}, 1070, None), (A, 1075, 5)], [line(A, 1000, 1075, True)], None),
                ("the same one, but nobody looked before it", [({}, 1100, 45), (A, 1105, 5)], [line(A, 1000, 1055, True), line(None, 1100, 1100), line(A, 1105, 1105)], 1105),
                ("nor after it", [({}, 1060, 5), (A, 1105, 45)], [line(A, 1000, 1055, True), line(None, 1060, 1060), line(A, 1105, 1105)], 1105),
                ("nobody", [({}, 1060, 5), ({}, 1065, 5)], [line(A, 1000, 1055, True), line(None, 1060, 1065)], None)):
            got = history
            for found, now, apart in steps:
                got = noted(got, found, now, apart)
            check("signed out, and then %s" % name, got["read"] == lines and got["changed"] == changed, got)
        check("two readings in one moment are one line", noted(noted(nothing, A, 1000), A, 1000, 0)["read"] == [line(A, 1000, 1000, True)], noted(noted(nothing, A, 1000), A, 1000, 0))
        check("somebody after nobody is a change", noted(noted(nothing, {}, 1000), A, 1005, 5)["changed"] == 1005)
        # what a line begins with
        for name, got, wanted in (("the very first", history, True), ("the first reading of a reporter", noted(history, A, 5000), True), ("a change", two, False), ("a change that the reporter found when it started", noted(history, B, 5000), False),
                                  ("a time in which it could not look", noted(history, A, 5000, 4000), False)):
            check("a session can have brought the reporter: %s" % name, got["read"][-1]["start"] is wanted, got)
        for name, now, apart, wanted in (("as long as two readings may be apart", 1085, 30, 1), ("longer", 1086, 31, 2), ("the first reading of a reporter that follows at once", 1085, None, 1), ("one that follows later", 1086, None, 2),
                                         ("the machine has slept for a day", 1060 + 86400, 5, 1), ("a container was paused for an hour", 1055 + 3600, 3600, 2)):
            got = noted(history, A, now, apart)
            check("do they hold together: %s" % name, len(got["read"]) == wanted and got["read"][-1]["last"] == now and got["changed"] is None, got)
        got = noted(noted(noted(history, B, 1060, 5), A, 1065, 5), A, 900, 5)
        check("the clock was set back: a new line, and nothing reaches beyond it", got["read"] == [line(A, 900, 900)] and got["changed"] == 1065, got)
        got = noted(two, B, 1030, 5)
        check("and what began before it ends there", got["read"] == [line(A, 1000, 1030, True), line(B, 1030, 1030)], got)
        check("the line that was read last goes on, where nothing came between", noted(history, A, 1030, 5)["read"] == [line(A, 1000, 1030, True)], noted(history, A, 1030, 5))
        check("but not where nobody knows for how long nobody looked", noted(history, A, 1030)["read"] == [line(A, 1000, 1030, True), line(A, 1030, 1030, True)], noted(history, A, 1030))
        got = noted(two, A, 1030, 5)
        check("nor over one that has gone with the times", got["read"] == [line(A, 1000, 1030, True), line(A, 1030, 1030)] and got["changed"] == 1030, got)
        got = noted(dict(two, read=[line(A, 900, 1000), line(A, 1040, 1055)]), A, 1030, 5)
        check("nor over a gap", got["read"] == [line(A, 900, 1000), line(A, 1030, 1030)], got)
        taught = dict(two, accounts={A["id"]: entry(A, 5000, 90000), B["id"]: entry(B, 5000)}, one=5000)
        check("it comes back from a file as it was", held(json.loads(json.dumps(taught))) == taught and held(json.loads(json.dumps(dict(taught, one=False)))) == dict(taught, one=False), held(taught))
        got = noted(taught, B, 5000, None)["accounts"]
        check("an end that has passed goes", got == {A["id"]: entry(A, 90000), B["id"]: entry(B)}, got)
        got = noted(dict(taught, accounts={A["id"]: entry(A, *range(90000, 90030)), B["id"]: entry(B)}), B, 1065, 5)["accounts"][A["id"]]["ends"]
        check("the last twenty ends of an account are kept", got == list(range(90010, 90030)), got)
        check("an end that has passed since tells nothing", of(dict(taught, accounts={A["id"]: entry(A, 5000, 90000), B["id"]: entry(B)}), {"s": (1, dict(drawn({"at": 1062}), end=5000)), "t": (1, dict(drawn({"at": 1062}), end=90000))}, 6000).keys() == {"t"})
        check("a change keeps what an account was taught", noted(taught, A, 1065, 5)["accounts"][A["id"]] == entry(A, 5000, 90000))
        for name, bad in [(name, value) for name in nothing for value in (3.5 if name not in ("changed", "one") else "3", True if name != "one" else True, [3], {"x": 1})] + [
                ("read", [dict(line(A, 1, 2), first="1")]), ("read", [dict(line(A, 1, 2), last=float("nan"))]), ("read", [line(C, 1, 2)]), ("read", [dict(line(A, 1, 2), id=[3])]), ("read", [dict(line(A, 1, 2), more=1)]), ("read", [dict(line(A, 1, 2), start=1)]), ("read", [{"id": None}]),
                ("accounts", {A["id"]: entry(A), B["id"]: dict(entry(B), ends=["5"])}), ("accounts", {A["id"]: entry(A), B["id"]: dict(entry(B), ends=3)}), ("accounts", {A["id"]: entry(A), B["id"]: dict(entry(B), plan=None)}),
                ("accounts", {A["id"]: entry(A), B["id"]: entry(B), "x": entry(C)}), ("accounts", {A["id"]: entry(A), B["id"]: 3}), ("accounts", {A["id"]: entry(A), B["id"]: {name: value for name, value in entry(B).items() if name != "kind"}}), ("accounts", {A["id"]: entry(A), B["id"]: {}}), ("changed", float("inf"))]:
            got = held(dict(taught, **{name: bad}))
            check("where anything is damaged, nothing is believed: %s %r" % (name, bad), got == nothing, got)
        for bad in (None, 3, [], {}, {"read": []}, dict(taught, more=1)):
            check("nor of another form: %r" % (bad,), held(bad) == nothing and of(bad, {"s": (1, drawn({"at": 2}))}, 3) == {})

        # ---- what a snapshot says ----
        def rates(week=None, month=None):
            return {"rate_limits": {name: {"used_percentage": 5, "resets_at": end} for name, end in (("five_hour", 7), ("seven_day", week), ("spend_limit", month)) if end is not None}}

        silent = {"at": None, "route": False, "end": None, "usage_at": None}
        got = drawn({"at": 1500, "route": "", "input": rates(50000.6, 70000), "usage_at": 1400, "usage": [{"name": "7d", "percent": 5, "resets_at": 9}]})
        check("the end of its seven days, out of the session's own input", got == {"at": 1500, "route": False, "end": 50000, "usage_at": 1400}, got)
        for value in ({}, {"input": 3}, {"input": {"rate_limits": []}}, {"input": {"rate_limits": {"seven_day": 3}}}, {"input": rates("x")}, {"input": rates(float("inf"))}, {"input": rates(True)}, {"at": "x"}, {"usage_at": "x"}, {"input": rates(None, 70000)},
                      {"usage": [{"name": "7d", "percent": 5, "resets_at": 9}]}):
            check("what it does not say: %r" % (value,), drawn(value) == silent, drawn(value))

        # ---- the account of a session ----
        class World:
            """A home as the reporter sees it: in each round it reads the snapshots, then who is signed in. Each start and
            each draw of a session takes a second."""

            def __init__(self, history=None):
                self.now, self.history, self.open, self.read_at = 1000, history, {}, None

            def start(self, sid, at=None):
                self.now += at is None
                self.open[sid] = (self.now if at is None else at, silent)

            def draw(self, sid, end=None, at=None, **more):
                self.now += at is None
                self.open[sid] = (self.open[sid][0], dict(silent, at=self.now if at is None else at, end=end, **more))

            def round(self, found, seconds=5, times=1):
                """(the account of each open session, without those that have none) after so many rounds."""
                for _ in range(times):
                    self.now += seconds
                    self.history = learnt(noted(self.history, found, self.now, self.read_at and self.now - self.read_at), self.open, self.now)
                    self.read_at = self.read_at if found is None else self.now
                return self.told()

            def settles(self, found):
                """What was drawn last is old enough now to count."""
                return self.round(found, times=4)

            def told(self):
                return {sid: one["id"][0] for sid, one in of(self.history, self.open, self.now).items()}

            def stops(self, seconds):
                """No reporter runs for so long."""
                self.now, self.read_at = self.now + seconds, None

            def taught(self):
                return {ident[0]: account["ends"] for ident, account in self.history["accounts"].items() if account["ends"]}

        OF_A, OF_B, OF_C = 500000, 510000, 520000

        # the first rule
        world = World()
        world.round(A)
        world.start("s")
        check("a session that began after a reading has the account, without a snapshot too", world.round(A) == {"s": "a"})
        world.draw("s", OF_A)
        check("but not at once", world.round(A) == {"s": "a"} and world.taught() == {}, world.history)
        check("then it teaches it", world.settles(A) == {"s": "a"} and world.taught() == {"a": [OF_A]} and of(world.history, world.open, world.now)["s"] == dict(A, usage=True), of(world.history, world.open, world.now))
        world.draw("s", OF_B)  # the person has signed in with B, s has answered under B, and nobody has read that yet
        world.now += 2
        check("before the change is read, the new end teaches nothing, and the session has none", of(learnt(world.history, world.open, world.now), world.open, world.now) == {} and learnt(world.history, world.open, world.now)["accounts"] == world.history["accounts"])
        check("nor after it", world.round(B) == {} and world.taught() == {"a": [OF_A]}, world.taught())
        world.settles(B)
        world.start("t")
        check("one that began after the change has the new account", world.round(B) == {"t": "b"})
        world.draw("t", OF_B)
        check("once that has answered, the second rule has the other one too", world.settles(B) == {"s": "b", "t": "b"} and world.taught() == {"a": [OF_A], "b": [OF_B]}, world.taught())
        # the margins: a sign-in writes its token and its file at two moments
        lines = dict(nothing, read=[line(A, 1000, 1100), line(B, 1105, 1200)], accounts={A["id"]: entry(A), B["id"]: entry(B)}, changed=1105)
        for began, at, wanted in ((1014, 1050, {}), (1015, 1050, {"s": "a"}), (1050, 1085, {"s": "a"}), (1050, 1086, {}), (1050, 1103, {}), (1050, 1150, {}), (1119, 1150, {}), (1120, 1150, {"s": "b"}), (1120, 1200, {"s": "b"}), (1120, 1230, {"s": "b"}), (1120, 1231, {}),
                                  (1050, 1049, {}), (1050, 1050, {"s": "a"}), (None, 1050, {}), ("x", 1050, {})):
            got = {sid: one["id"][0] for sid, one in of(lines, {"s": (began, dict(silent, at=at))}, 1200).items()}
            check("one without limits, that began at %r and was drawn at %r" % (began, at), got == wanted, got)
        for began, at, wanted in ((1014, 1050, {}), (1015, 1050, {"a": [OF_A]}), (1050, 1085, {"a": [OF_A]}), (1050, 1086, {}), (1050, 1103, {}), (1119, 1150, {}), (1120, 1150, {"b": [OF_A]}), (1120, 1185, {"b": [OF_A]}), (1120, 1186, {})):
            got = learnt(lines, {"s": (began, dict(silent, at=at, end=OF_A))}, 1200)
            seen = {ident[0]: one["ends"] for ident, one in got["accounts"].items() if one["ends"]}
            check("one that began at %r and showed its end at %r teaches" % (began, at), seen == wanted and of(got, {"s": (began, dict(silent, at=at, end=OF_A))}, 1200).keys() == ({"s"} if wanted else set()), seen)
        world = World()
        world.round(B)
        world.settles(A)
        world.start("s")
        check("one that has not answered has the account", world.settles(A) == {"s": "a"}, world.told())
        world.draw("s", OF_A)
        check("one that has just answered has none, until its end counts", world.round(A) == {} and world.taught() == {} and world.settles(A) == {"s": "a"} and world.taught() == {"a": [OF_A]}, world.history)
        world = World()
        world.round(B)
        world.settles(A)
        world.start("s")
        world.round(A)
        world.draw("s", OF_B)  # the token of B is written, and s has answered with it; the file still has A
        check("the token before the file: the session has no account", world.round(A) == {}, world.told())
        world.round(B, times=10)
        world.start("t")
        world.draw("t", OF_B)
        check("and the end is that of B alone", world.settles(B) == {"s": "b", "t": "b"} and world.taught() == {"b": [OF_B]}, world.history)
        world = World()
        world.round(A, times=10)
        world.round(B)
        world.start("s")       # the file has B already, and the token is still that of A
        world.draw("s", OF_A)
        world.round(B, times=10)
        check("the file before the token: nothing is taught", world.told() == {} and world.taught() == {}, world.history)
        for first in "token", "file":  # a seat that shows no limits, and answers in the seconds between
            world = World()
            world.round(A, times=10)
            world.start("seat")
            world.draw("seat")
            world.settles(A)
            if first == "file":
                world.round(B)
                world.start("seat")
            world.draw("seat")
            world.round(A if first == "token" else B)
            check("a seat without limits, the %s first: for the rest of its days it has none" % first, world.round(B, times=20) == {}, (world.told(), world.history))

        # the session that brings the reporter: in a container each of them
        for seconds, wanted, teaches in ((3, {"s": "b"}, True), (10, {"s": "b"}, True), (11, {"s": "b"}, False), (60, {"s": "b"}, False), (61, {}, False)):
            world = World()
            world.round(A)
            world.round(B, times=5)
            world.stops(5000)
            world.round(B)
            world.stops(5000)
            world.start("s", world.now + 5 - seconds)
            check("after a change, one that began %d seconds before its reporter" % seconds, world.round(B) == wanted, (world.told(), world.history))
            world.draw("s", OF_B)
            check("teaches its end as well, unless it began much earlier", world.settles(B) == wanted and world.taught() == ({"b": [OF_B]} if teaches else {}), world.history)
        world = World()  # a home that containers share: another one signs in while this session waits for its person
        world.start("s", world.now + 5 - 40)
        world.round(B)
        world.draw("s", OF_A)
        world.settles(B)
        check("a sign-in elsewhere before the first reading: no end of another account is taught", world.taught() == {}, world.history)
        world = World()
        world.round(A)
        world.stops(5000)
        world.start("s", world.now + 2)
        check("where the sign-in has changed meanwhile, nobody knows", world.round(B) == {} and world.settles(B) == {}, (world.told(), world.history))

        # a sign-in in the first minute of such a session, which goes over to the new account, or goes on under the old one
        for after in 1, 12, 20, 40:
            for before, end in (B, OF_A), (A, OF_B), (A, OF_A):
                for answers in False, True:
                    world = World()
                    world.round(before, times=5)
                    world.stops(5000)
                    world.start("s", world.now + 5 - 50)  # it waited for its person with a question on trust
                    world.round(before)
                    if answers:
                        world.draw("s", OF_A if before is A else OF_B)
                    world.round(before, seconds=after)
                    world.draw("s", end)
                    world.round(B if before is A else A, times=30)
                    wrong = [one for ident, ends in world.taught().items() for one in ends if one != {"a": OF_A, "b": OF_B}[ident]]
                    check("a sign-in %d seconds after the first reading" % after, not wrong and world.told().get("s") in (None, {OF_A: "a", OF_B: "b"}[end]), (world.told(), world.history))
        for before in A, None:  # before the first reading the session itself signs in, and goes over with it
            world = World()
            if before:
                world.round(before, times=5)
                world.stops(5000)
            world.start("s", world.now + 5 - 50)
            world.round(B)
            world.draw("s", OF_B)
            world.round(B, times=10)
            check("a sign-in before the first reading%s" % (", which is a change" if before else ""), (world.told(), world.taught()) == ({} if before else {"s": "b"}, {}), world.history)
        world = World()
        world.round(A, times=5)
        world.stops(5000)
        world.start("s", world.now + 5 - 50)
        world.draw("s", OF_B, at=world.now - 20)
        world.round(A)
        check("the same of a session without limits says whose it is", of(dict(world.history, changed=5), {"s": (world.open["s"][0], dict(silent, at=world.now - 20))}, world.now)["s"]["id"] == A["id"], world.history)
        check("an end that was shown before the first reading teaches nothing", world.settles(A) and world.taught() == {}, world.history)

        # one round in which the file cannot be read
        world = World()
        world.round(A)
        world.round(B, times=5)
        for sid in ("blank", "month", "week"):
            world.start(sid)
        world.draw("month")
        world.draw("week", OF_B)
        every = {"blank": "b", "month": "b", "week": "b"}
        check("before it", world.settles(B) == every, world.told())
        world.draw("month")
        check("one round in which the file cannot be read takes nothing away", world.round(None) == every, world.told())
        check("nor do five", world.round(None, times=4) == every, world.told())
        check("but longer ones", world.round(None, times=3) == {"month": "b", "week": "b"}, world.told())  # drawn when it could still be read
        world = World()
        world.start("s", 500)
        world.round(A)
        check("nor from a session of which only the third rule tells", world.round(None, times=6) == {"s": "a"} and world.round(None) == {}, world.told())

        # a switch with open sessions: goes on under A, takes B over, is silent
        world = World()
        world.round(A)
        for sid in ("goes-on", "takes-over", "silent", "no-limits"):
            world.start(sid)
        for sid in ("goes-on", "takes-over", "silent"):
            world.draw(sid, OF_A)
        world.settles(A)
        world.draw("goes-on", OF_A)
        world.draw("takes-over", OF_B)
        check("a switch: nothing is taken for the new account before it is taught", world.settles(B) == {"goes-on": "a", "silent": "a"}, world.told())
        world.start("new")
        world.round(B)
        world.draw("new", OF_B)
        check("then by its end", world.settles(B) == {"goes-on": "a", "silent": "a", "takes-over": "b", "new": "b"}, world.told())
        check("a switch back: each has the account of its end", world.round(A, times=3) == {"goes-on": "a", "silent": "a", "takes-over": "b", "new": "b"}, world.told())
        world.draw("new", OF_A)
        check("and one that takes it over that of its new one", world.round(A).get("new") == "a", (world.told(), world.history, world.open))
        check("nothing was taught that is not so", world.taught() == {"a": [OF_A], "b": [OF_B]}, world.taught())
        world.now = OF_A - 5
        world.round(A, seconds=5)
        check("an end that has passed tells nothing; who was there by its times alone still is", world.told() == {"silent": "a", "takes-over": "b"}, world.told())

        # the third rule
        world = World()
        world.start("s", 500)
        world.start("t", 600)
        check("nobody was ever seen to change: what was open at the first reading has the account signed in", world.round(A) == {"s": "a", "t": "a"})
        world.draw("s", OF_A)
        check("that teaches nothing", world.round(A) == {"s": "a", "t": "a"} and world.taught() == {}, world.taught())
        world.stops(5000)
        world.start("brings-it", world.now - 2)
        check("one that brought the reporter back has it, one that was open meanwhile has not", world.round(A) == {"brings-it": "a"}, world.told())
        world.draw("t", OF_A)
        world.draw("brings-it", OF_A)
        world.round(A)
        world.start("new")
        world.draw("new", OF_A)
        check("but by its end", world.settles(A) == {"s": "a", "t": "a", "brings-it": "a", "new": "a"}, world.told())
        for name, does in (("a second end", lambda w: w.draw("t", OF_B)), ("a second end, in another round", lambda w: (w.open.pop("s"), w.draw("t", OF_B))), ("a change", lambda w: (w.round(B), w.round(A))), ("a sign-out of ten minutes", lambda w: (w.round({}, times=121), w.round(A)))):
            world = World()
            world.start("s", 500)
            world.start("t", 600)
            world.draw("s", OF_A, at=990)
            check("before %s" % name, world.round(A) == {"s": "a", "t": "a"})
            does(world)
            check("it ends with %s" % name, world.round(A) == {} and world.taught() == {}, (world.told(), world.history))
            world.open = {"t": world.open["t"]}
            check("and does not come back", world.round(A, times=3) == {} and held(json.loads(json.dumps(world.history))) == world.history, world.told())
        world = World()
        world.start("s", 500)
        world.start("t", 600)
        world.draw("s", 1500)
        world.round(A, seconds=20, times=30)
        world.draw("t", OF_A)
        check("a week that has begun anew is no second end, and who shows one that has passed has none", world.round(A) == {"t": "a"}, world.told())
        world = World()
        world.start("t", 600)
        world.start("s", 500)
        world.draw("t", OF_A)
        world.draw("s", 1000)
        check("whichever comes first", world.round(A) == {"t": "a"} and world.history["one"] == OF_A, (world.told(), world.history))
        for kind, wanted in (("claude_max", {"s": "c", "t": "c", "u": "c"}), ("claude_enterprise", {"t": "c", "u": "c"})):
            world = World()
            for sid, more in (("s", {"end": OF_A}), ("t", {}), ("u", None)):
                world.start(sid, 500)
                if more is not None:
                    world.draw(sid, **more)
            check("an account of the kind %s, and a session that shows seven days" % kind, world.round(dict(C, kind=kind)) == wanted, world.told())
        world = World()
        world.start("s", 500)
        check("nobody is signed in", world.round({}) == {})
        world.start("t")
        world.draw("t", OF_A)
        check("nor is anybody taught then", world.round({}) == {} and world.history["accounts"] == {}, world.history)
        world = World()
        world.start("s", 500)
        world.draw("s", OF_A, route=True)
        world.start("t", 500)
        world.draw("t", OF_B)
        check("a session with a route has no account, and its end is none of anybody's", world.round(A) == {"t": "a"} and world.taught() == {}, world.history)

        # the review's cases
        world = World()
        for sid in "st":
            world.start(sid, 500)
            world.draw(sid, OF_A, at=900)
        check("the first start, B signed in, two sessions of A: what the third rule risks", world.round(B) == {"s": "b", "t": "b"} and world.taught() == {})
        world.start("new")
        world.round(B)
        world.draw("new", OF_B)
        check("until a session of B has answered: they have none, and nothing wrong was taught", world.settles(B) == {"new": "b"} and world.taught() == {"b": [OF_B]}, world.history)
        world.settles(A)
        world.start("old")
        world.draw("old", OF_A)
        check("and A once one of A has", world.settles(A) == {"new": "b", "s": "a", "t": "a", "old": "a"}, world.told())

        for name, seconds, apart in (("between two readings that are far apart", 60, True), ("while no reporter ran", 4000, False)):
            for knows in True, False:
                world = World()
                world.round(A)
                world.start("s")
                world.start("blank")
                if knows:
                    world.draw("s", OF_A)
                world.settles(A)
                world.now += 20
                world.draw("s", OF_B)  # B was signed in, and is gone again
                if apart:
                    world.round(A, seconds=seconds)
                else:
                    world.stops(seconds)
                    world.round(A)
                check("B and back to A %s: %s" % (name, "the end of A is known" if knows else "no end is known"), world.told() == {} and world.taught() == ({"a": [OF_A]} if knows else {}), (world.told(), world.history))
                world.round(A, times=3)
                check("nor later", world.told() == {} and "b" not in world.taught() and OF_B not in world.taught().get("a", []), world.history)
        world = World()
        world.round(A)
        world.start("s")
        world.round(A)
        for one, end in ((B, OF_B), (C, OF_C), (A, OF_A), (B, OF_B)):
            world.draw("s", end)
            world.round(one, times=3)
            check("A, B, C and back within a minute", world.told() == {} and world.taught() == {}, world.history)

        world = World()
        world.round(A)
        world.start("s")
        world.draw("s", OF_A)
        world.settles(A)
        world.start("t")
        world.round(A)
        world.draw("t", OF_C)
        for i in range(150):
            world.round((B, A)[i % 2])
        check("after more than a hundred changes the history is no longer, and a session from before it has none", len(world.history["read"]) == MOST_LINES and world.told() == {"s": "a"}, (len(world.history["read"]), world.told()))
        for i in range(30):
            world.round(dict(C, id="%016x" % i), times=4)
            world.start("n%d" % i)
            world.draw("n%d" % i, OF_C + i)
            world.settles(dict(C, id="%016x" % i))
        for i in range(110):
            world.round((B, A)[i % 2])
        check("an account whose line is gone is known by its end", world.told()["n7"] == "0" and len([sid for sid in world.told() if sid[0] == "n"]) == 30 and of(world.history, world.open, world.now)["n7"]["id"] == "%016x" % 7, world.told())
        world.now = OF_C + 100
        world.open = {}
        world.round(A, seconds=5)
        check("and goes with it", set(world.history["accounts"]) == {A["id"], B["id"]}, set(world.history["accounts"]))

        world = World()
        world.round(A)
        world.start("idle")
        world.start("works")
        world.draw("idle", OF_A)
        world.draw("works", OF_A)
        world.settles(A)
        world.draw("works", OF_A + 7000)
        check("the week of A starts anew before its time: both ends are its own", world.settles(A) == {"idle": "a", "works": "a"} and world.taught() == {"a": [OF_A, OF_A + 7000]}, world.history)
        world.round(B)
        world.draw("idle", OF_A + 7000)
        check("after a change too", world.round(B) == {"idle": "a", "works": "a"}, world.told())

        twins = World()
        twins.round(A)
        twins.start("s")
        twins.draw("s", OF_A)
        twins.settles(A)
        twins.settles(B)
        twins.start("t")
        twins.round(B)
        twins.draw("t", OF_A)
        check("two accounts with one end cannot be told apart", twins.settles(B) == {} and twins.taught() == {"a": [OF_A], "b": [OF_A]}, twins.told())
        check("the same end of the month tells nothing", drawn({"at": 5, "input": rates(None, 70000)})["end"] is None)

        # ---- the plan usage ----
        def own(usage_at, at=None, history=None, sid="s"):
            return of(history or world.history, {sid: (world.open[sid][0], dict(silent, at=world.now if at is None else at, usage_at=usage_at))}, world.now).get(sid, {}).get("usage")

        world = World()
        world.round(A)
        world.start("s")
        world.draw("s", OF_A)
        world.round(A, times=20)
        a = world.history["read"][-1]
        check("a reply from since the reading, and one from before it", own(a["last"] - 15) is True and own(a["last"] - 14) is False and own(a["first"] + 25) is True and own(a["first"] + 24) is False)
        check("one of which the time is not known, where nobody ever changed", own(None) is True)
        world.round(B)
        world.settles(B)
        world.start("new")
        world.round(B, times=6)
        b = world.history["read"][-1]
        check("a new session of B that has not answered, while the file still holds the reply for A", {own(at, sid="new") for at in (a["last"] - 3, b["first"] - 1, b["first"] + 24)} == {False})
        world.round(B, times=3)
        check("the first one that was asked for as B", own(b["first"] + 25, sid="new") is True)
        check("a session of A has none of it any more", own(a["last"] - 25, at=a["last"] - 20) is False)
        check("without its time: an hour after the change", own(None, sid="new") is False)
        world.draw("s", OF_A, at=a["last"] - 2)
        world.round(B)
        world.round(B, times=740)
        check("then it is sent", own(None, at=b["first"] + 3624, sid="new") is False and own(None, at=b["first"] + 3625, sid="new") is True)
        at = b["first"] + 3625
        goes_on = of(world.history, {"s": (world.open["s"][0], dict(silent, at=at, end=OF_A))}, world.now)["s"]
        check("but not with a session that goes on under A", goes_on["id"] == A["id"] and goes_on["usage"] is False, goes_on)
        last = world.history["read"][-1]["last"]
        world.stops(100)
        world.round(B)
        check("one from while nobody looked is nobody's, and one from before that still its own", own(last + 50, at=last - 20, sid="new") is False and own(last - 50, at=last - 20, sid="new") is True and own(last - 14, at=last - 20, sid="new") is False and len(world.history["read"]) == 3, world.history["read"])
        world.round(A, times=5)
        check("once A is back, one from its first time is from before the last change", own(a["last"] - 25, at=a["last"] - 20) is False)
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
