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
  of(history, started, at, now, seen)    {"id", "organization"} of the account that a session works with, or None
  shown(name, plan)     what the status line shows of an account, as a hash: to compare it, and for nothing else

  id             the first 16 hex digits of the SHA-256 of the two ids, with a line feed between them: the same on every
                 machine, and made of nothing that could be guessed
  organization   its name, or "" where it holds an @: that of a person's own is made of their address

A history is a list of {"id": str | None, "organization", "shown", "first", "last"}, the oldest first: the readings from first to last
all gave this account, and None is for nobody. Its caller keeps it in the state file.

A person can sign in with another account while sessions run. Nothing says when a running session takes it over, or whether:
its status line then names the new account beside the limits of the old one. So a session has an account only where one
alone was seen from its start to its snapshot, or to now where it has none; the time between two readings that differ counts
for both. Of a session that saw two, the snapshots from before the change still have the first one. It gets an account again
once its process is started anew. What was before the first reading of all nobody has seen: it counts as the first one seen,
but for a snapshot that shows another name or plan.
An account that was not read for STALE_SECONDS is not told for what came after its last reading.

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
    """A history that comes from a file, or an empty one where it is damaged."""
    for entry in value if isinstance(value, list) else [None]:
        if not isinstance(entry, dict) or "id" not in entry:
            return []
        if not (entry["id"] is None or isinstance(entry["id"], str) and ID_RE.fullmatch(entry["id"])):
            return []
        if not (all(isinstance(entry.get(name), str) for name in ("organization", "shown")) and all(_number(entry.get(name)) for name in ("first", "last"))):
            return []
    return [dict(entry) for entry in value]


def noted(history, found, now):
    """The history with this reading; found as Reader.read gives it."""
    history = held(history)
    if found is None:
        return history
    ident, name = found.get("id"), found.get("organization") or ""
    if history and history[-1]["id"] == ident:
        history[-1].update(organization=name, first=min(history[-1]["first"], now), last=now)
    else:
        history.append({"id": ident, "organization": name, "shown": found.get("shown") or "", "first": now, "last": now})
    return history[-MOST_ENTRIES:]


def of(history, started, at, now, seen):
    """{"id", "organization"} of the account that a session works with, or None where that cannot be told: the module's
    docstring says when. started: when its process did; at: the time of its snapshot, in whole seconds, or None;
    seen: what shown gives for the snapshot."""
    if not _number(started):
        return None
    history, until = held(history), now if at is None else at + 1
    # between two readings that differ either account can have been the one
    possible = [entry for i, entry in enumerate(history) if (i == 0 or history[i - 1]["last"] < until)
                and (i + 1 == len(history) or history[i + 1]["first"] > started)]
    if not possible or possible[-1]["id"] is None or len({entry["id"] for entry in possible} - {None}) > 1:
        return None
    if until > history[-1]["last"] and now - history[-1]["last"] > STALE_SECONDS:
        return None
    if at is not None and until <= history[0]["first"] and seen != history[0]["shown"]:
        return None
    return {"id": possible[-1]["id"], "organization": possible[-1]["organization"]}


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
        first, second = {"id": "a" * 16, "organization": "Orchard Ltd", "shown": shown("Ana", "Max")}, {"id": "b" * 16, "organization": "", "shown": shown("Ana", "Team")}
        history = []
        for now in range(1000, 1600, 60):
            history = noted(history, first, float(now))
        check("one account, read again and again, is one entry", history == [dict(first, first=1000.0, last=1540.0)], history)
        check("a reading that could not be made changes nothing", noted(history, None, 1600.0) == history)
        check("another name of the same one", noted(history, dict(first, organization="Orchard"), 1600.0) == [dict(first, organization="Orchard", first=1000.0, last=1600.0)])
        check("how it was shown at first stays", noted(history, dict(first, shown=shown("Ana", "Pro")), 1600.0)[0]["shown"] == first["shown"])
        before = json.dumps(history)
        two = noted(history, second, 1600.0)
        check("another account begins another entry, and what was handed in is not changed", two == history + [dict(second, first=1600.0, last=1600.0)] and json.dumps(history) == before, two)
        out = noted(history, {}, 1600.0)
        check("nobody is an entry too", out[-1] == {"id": None, "organization": "", "shown": "", "first": 1600.0, "last": 1600.0}, out)
        many = []
        for i in range(150):
            many = noted(many, {"id": "%016x" % i, "organization": "", "shown": ""}, 1000.0 + i)
        check("the last hundred are kept", len(many) == MOST_ENTRIES and many[-1]["id"] == "%016x" % 149, len(many))
        check("it comes back from a file as it was", held(json.loads(json.dumps(two))) == two)
        for bad in (None, 3, {}, [3], [dict(first)], [dict(first, first="x", last=1)], [dict(first, id="x", first=1, last=2)], [dict(first, organization=3, first=1, last=2)], [dict(first, shown=None, first=1, last=2)], [dict(first, first=True, last=2)], [dict(first, first=1, last=float("nan"))]):
            check("a damaged one is none: %r" % (bad,), held(bad) == [] and noted(bad, first, 5.0) == [dict(first, first=5.0, last=5.0)] and of(bad, 1, 2, 3, "") is None, held(bad))
        check("a clock that was set back", noted(history, first, 500.0) == [dict(first, first=500.0, last=500.0)], noted(history, first, 500.0))

        # ---- the account of a session ----
        def who(history, started, at, now, seen=shown("Ana", "Max")):
            got = of(history, started, at, now, seen)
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
        for name, at, seen, wanted in (("as the account that was read first", 900, shown("Ana", "Max"), "a"), ("another plan: the person has signed in anew since", 900, shown("Ana", "Team"), None), ("another name", 998, shown("Marko", "Max"), None),
                                       ("of the second of the first reading", 999.5, shown("Ana", "Team"), "a"), ("from after it: that reading says more", 1500, shown("Ana", "Team"), "a")):
            check("a snapshot from before the first reading shows %s" % name if at < 999 else "one %s" % name, who(history, 10, at, 1550, seen) == wanted, who(history, 10, at, 1550, seen))
        for started, at in ((None, 1500), ("x", 1500), (float("nan"), 1500)):
            check("a session with no start: %r" % (started,), who(history, started, at, 1550) is None)
        out = noted(noted(history, {}, 1600.0), {}, 1660.0)
        check("nobody is signed in any more: what was drawn before has its account", who(out, 1100, 1500, 1670) == "a" and who(out, 1100, 1650, 1670) is None and who(out, 1100, None, 1670) is None)
        back = noted(out, first, 1720.0)
        check("and the same one again", who(back, 1100, 1730, 1740) == "a" and who(back, 1100, None, 1740) == "a")
        check("signed in only after the start", who(noted(noted([], {}, 100.0), first, 160.0), 90, None, 170) == "a")
        there_and_back = noted(two, first, 2260.0)
        check("another one and back: one that saw both has none", who(there_and_back, 1100, 2270, 2280) is None and who(there_and_back, 2265, 2270, 2280) == "a")
        check("not read for long: what was drawn before has its account, and nothing else", who(history, 1100, 1500, 9000) == "a" and who(history, 1100, None, 9000) is None and who(history, 1100, 8990, 9000) is None)
        check("nothing read yet", of([], 1100, 1500, 1600, "") is None)
        check("what comes back is an id and a name", of(history, 1100, 1500, 1550, "") == {"id": "a" * 16, "organization": "Orchard Ltd"}, of(history, 1100, 1500, 1550, ""))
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
