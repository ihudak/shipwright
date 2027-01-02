#!/usr/bin/env python3
"""watchbill_gone.py — says goodbye for the other reporters of this home that are gone without one, and removes what they
left.

  watchbill_gone.py --selftest

watchbill.py loads it by path. The containers of a group share one home, each with a reporter of its own, and a container's
instance is its name, which is new at each start (shop-backend-1-748413). One that is stopped has no time to say goodbye: its
sessions would stand on the wall as "No signal" for three days, and its files in the home for ever. So each reporter looks
after the others, once a minute.

Others(instance, version, store, send, clock, steady, aside, note)    for the reporter of that instance; the modules are its
                                                                      own, and so are the two times and the threads
  tick(servers, well)    in each round: servers as watchbill_store.servers() gives them; well: whether its own files can be
                         written

An instance is gone where its health file has not been written for GONE_SECONDS, in all of which this reporter saw it stand
still: a living one writes it once a minute. The time begins anew with a start of this reporter, after a sleep or any other
break of more than GAP_SECONDS between two rounds, and while the disk is full. An instance whose lock can be seen held lives,
whatever its files say; the lock of a reporter in another container cannot be seen. So one that was paused for longer is
taken for gone. It comes back by itself: its next report is stale to the server, it takes a new id and tells all again.

For each server in the gone one's state file that is connected now it says goodbye under that id with the next seq, as any
line sends (watchbill_send.py), with the key and the scope that the configuration has now. Not where the health file says
that the goodbye was taken ("byes"), and not where nothing was ever sent under that id. With it go the ends that the gone
one had noted, and as closed those of its sessions that left an end mark, by the rule that holds for its own reports: a team
hears of an end only where the session was its own to the last (ends_for in watchbill_report.py). Right before the goodbye
goes out the health file is looked at once more.

In the state file of the gone one each server's entry then has, beside id, seq and told:

  bye_at     when a goodbye was accepted, or was stale: then another reporter was faster, or it lives. It is not said again
  bye_from   when the first try failed. It is tried again after 1, 2, 4, ... minutes, an hour at most, for TRY_SECONDS

The seq is written before a goodbye goes out. An instance that lives, or starts again under its name, writes the file anew
without the two. After a goodbye that failed, no other one is tried at that server until the next look.

The state and health files of an instance go where neither was written for KEEP_SECONDS and this reporter saw them stand
still for GONE_SECONDS, as above, but never its own, nor those of an instance whose lock can be seen held.

--selftest exits 0 when every case passes and 1 otherwise. Python standard library only, 3.9 on, Linux and macOS.
"""

from __future__ import annotations

import importlib.util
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

LOOK_SECONDS = 60
GONE_SECONDS = 600
GAP_SECONDS = 30       # a longer break between two rounds: this reporter did not run either
SEND_SECONDS = 10      # for one goodbye
FIRST_WAIT, LONGEST_WAIT = 60, 3600  # until a goodbye that failed is tried again
TRY_SECONDS = 86400    # how long it is tried, from the first time that it failed
KEEP_SECONDS = 7 * 86400
KINDS = ("state", "health")
ID_RE = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")  # a reporter's, as watchbill.py makes it


def _dict(value):
    return value if isinstance(value, dict) else {}


def _time(value):
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None


class Others:
    """The module's docstring says what it does."""

    def __init__(self, instance, version, store, send, clock, steady, aside, note):
        self.instance, self.version, self.store, self.send = instance, version, store, send
        self.clock, self.steady, self.aside, self.note = clock, steady, aside, note
        self.still = {}  # {(instance, what of it): (which writing, since when that one stands: steady)}
        self.fails = {}  # {(instance, address, id): (how often its goodbye failed, when the next try may come: steady)}
        self.ticked = self.looked_at = self.thread = None

    def tick(self, servers, well=True):
        now, up, before = self.clock(), self.steady(), self.ticked
        self.ticked = now, up
        if not well or before is None or not (0 <= now - before[0] <= GAP_SECONDS and up - before[1] <= GAP_SECONDS):
            self.still = {}
            self.looked_at = None
        if self.thread and self.thread.is_alive() or self.looked_at is not None and up - self.looked_at < LOOK_SECONDS:
            return
        self.looked_at = up
        self.thread = self.aside(self._look, list(servers), self.still)

    def _look(self, servers, still):
        """Once over all the others, in a thread of its own."""
        down = set()  # the servers at which a goodbye has failed in this look
        names = [name for name in self.store.names("health") if name != self.instance]
        for name in names:
            try:
                which = self.store.written("health", name)
                if self._stands(still, (name, "health"), which) and self.store.holder(name) is None:
                    self._part(name, which, servers, down)
            except Exception as error:  # one that cannot be read keeps nobody else waiting
                self.note(error)
        every = {name for kind in KINDS for name in self.store.names(kind)} - {self.instance}
        for name in every:
            try:
                self._tidy(name, still)
            except OSError as error:
                self.note(error)
        for known in (still, self.fails):
            for key in [key for key in known if key[0] not in every]:
                del known[key]

    def _stands(self, still, what, which):
        """Whether this reporter has seen it stand still for GONE_SECONDS."""
        if what not in still or still[what][0] != which:
            still[what] = which, self.steady()
        return self.steady() - still[what][1] >= GONE_SECONDS

    def _part(self, name, which, servers, down):
        """Says goodbye for the one that is gone, to each server that has heard of it and where that is still to be done."""
        byes = _dict(_dict(self.store.load("health", name)).get("byes"))
        for server in servers:
            address = server["address"]
            entry = self.entry(self.store.load("state", name), address)  # read for each: a goodbye can take long
            ident, seq, since = entry.get("id"), entry.get("seq"), _time(entry.get("bye_from"))
            if address in down or not (isinstance(ident, str) and ID_RE.fullmatch(ident)) or type(seq) is not int or not 0 < seq < 2 ** 52:
                continue
            if byes.get(address) is True or "bye_at" in entry or since is not None and abs(self.clock() - since) > TRY_SECONDS:
                continue
            fails, again = self.fails.get((name, address, ident), (0, None))
            if again is not None and self.steady() < again:
                continue
            leaving = _Leaving(self, name, which, address, ident, seq)
            if leaving.say(server):
                self.fails.pop((name, address, ident), None)
                continue
            down.add(address)
            self.fails[name, address, ident] = fails + 1, self.steady() + min(LONGEST_WAIT, FIRST_WAIT * 2 ** min(fails, 16))
            if since is None:
                leaving.write(bye_from=self.clock())

    @staticmethod
    def entry(state, address):
        """What the state file holds of the server, or an empty one."""
        return _dict(_dict(_dict(state).get("servers")).get(address))

    def _tidy(self, name, still):
        """Removes its files where they are old. Their age alone says nothing after a long sleep: who lives has not written
        them either."""
        which = tuple(self.store.written(kind, name) for kind in KINDS)
        old = all(held is None or held[0] < self.clock() - KEEP_SECONDS for held in which)
        if self._stands(still, (name, "files"), which) and old and self.store.holder(name) is None:
            for kind in KINDS:
                self.store.drop(kind, name)


class _Leaving:
    """One goodbye for one that is gone, to one server."""

    def __init__(self, others, name, which, address, ident, seq):
        self.others, self.store, self.name, self.which = others, others.store, name, which
        self.address, self.ident, self.seq, self.done = address, ident, seq, False

    def say(self, server):
        """Whether the server has it, or needs it no more."""
        reports = self.others.send.reports
        reporter = {"id": self.ident, "seq": self.seq, "version": self.others.version, "scope": server["receives"]}
        last = reports.goodbye(reporter, self._ends(server))
        if reports.refused(last):
            last = reports.goodbye(reporter)
        line = self.others.send.Line(server, self.others.version, clock=self.others.clock, number=self._number, trying=self._trying,
                                     accepted=self._accepted, outdated=self._outdated)
        line.start()
        line.finish(last, SEND_SECONDS)
        return self.done

    def _ends(self, server):
        """The ends that the server may hear of, by the rule that holds for a reporter's own report (ends_for): of a session
        that left an end mark, and what the one that is gone had noted itself."""
        state, marks = _dict(self.store.load("state", self.name)), {}
        for sid in _dict(_dict(state.get("observed")).get("sessions")):
            try:
                marks[sid] = _dict(self.store.load("marks", sid + ".end")).get("at")
            except ValueError:  # an id that can name no file
                pass
        reports = self.others.send.reports
        ends, observed = reports.sessions.last_ends(state.get("observed"), marks)
        return reports.ends_for(server, ends, observed, self.others.entry(state, self.address).get("told"))

    def write(self, **fields):
        """Notes this in the state file of the one that is gone. False where that cannot be, where it lives, and where
        another reporter was faster."""
        state = _dict(self.store.load("state", self.name))
        entry = self.others.entry(state, self.address)
        if self._lives() or entry.get("id") != self.ident or "bye_at" in entry:
            return False
        entry.update(fields, seq=max(self.seq, entry["seq"]) if type(entry.get("seq")) is int else self.seq)
        try:
            self.store.save("state", self.name, state)
        except (OSError, ValueError):
            return False
        return True

    def _lives(self):
        return self.store.written("health", self.name) != self.which or self.store.holder(self.name) is not None

    # ---- the calls of the line ----

    def _number(self):
        self.seq += 1
        return self.seq

    def _trying(self, _, sent):
        if not self.write():  # also where the disk is full: it would be said again and again
            self.done = "bye_at" in self.others.entry(self.store.load("state", self.name), self.address)  # another reporter was faster
            raise self.others.send.Kept()

    def _accepted(self, _, sent, at):
        told = self.others.entry(self.store.load("state", self.name), self.address).get("told")
        self.write(told=self.others.send.reports.remember(told, sent, at), bye_at=at)
        self.done = True

    def _outdated(self, _):
        self.write(bye_at=self.others.clock())
        self.done = True


# ==== selftest ====

def selftest():
    import shutil
    import socket
    import tempfile
    import time

    def load(name):
        spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    failed, ran = [], [0]
    store, send = load("watchbill_store"), load("watchbill_send")
    START, KEY = 1798800000.0, "wbk_example_not_a_real_key_0123456789"
    OWN, TEAM = ({"address": a, "key": KEY, "receives": r} for a, r in (("https://home.example.com", "everything"), ("https://watch.example.com", "work")))
    IDS = {name: "00000000-0000-4000-8000-%012d" % i for i, name in enumerate(("own", "team", "other", "new"))}
    MINUTE = 60

    def check(name, ok, seen=""):
        ran[0] += 1
        if not ok:
            failed.append("%s: %r" % (name, seen))

    class Time:
        def __init__(self):
            self.at, self.up = START, 0.0

        def go(self, seconds):
            self.at += seconds
            self.up += seconds

    class Wall:
        """A server as docs/api.md there has it: {id: the last seq}, and what was accepted."""

        def __init__(self):
            self.seqs, self.taken, self.tries, self.away = {}, [], [], False

        def take(self, server, report):
            ident, seq = report["reporter"]["id"], report["reporter"]["seq"]
            self.tries.append((clock.at, server["address"]))
            if seq <= self.seqs.get((server["address"], ident), 0):
                return "stale"
            self.seqs[server["address"], ident] = seq
            self.taken.append((server, report))
            return "ok"

    class Line:
        """Stands in for a line, which tries its last report once."""
        between = late = staticmethod(lambda: None)  # called when the connection stands, and right before the report arrives

        def __init__(self, server, version, *, clock, number, trying, accepted, outdated):
            self.server, self.number, self.trying, self.accepted, self.outdated = server, number, trying, accepted, outdated

        def start(self):
            pass

        def finish(self, report, seconds):
            wall.tries.append((clock.at, self.server["address"], "connect"))
            if wall.away:
                return False
            Line.between()
            try:
                report = dict(report, reporter=dict(report["reporter"], seq=self.number()))
                self.trying(self.server["address"], report)
            except Exception:
                return False
            Line.late()
            if wall.take(self.server, report) == "stale":
                self.outdated(self.server["address"])
                return False
            self.accepted(self.server["address"], report, clock.at)
            return True

    real_line, send.Line = send.Line, Line
    temp = tempfile.mkdtemp(prefix="watchbill-gone-")
    store.LOCKS = os.path.join(temp, "locks")
    os.mkdir(store.LOCKS)
    before = os.environ.get("WATCHBILL_TEST_HOME")
    clock = wall = None

    def home():
        nonlocal clock, wall
        os.environ["WATCHBILL_TEST_HOME"] = os.path.join(tempfile.mkdtemp(dir=temp), "dev-workflows")
        clock, wall = Time(), Wall()
        Line.between = Line.late = staticmethod(lambda: None)

    def others(instance="lantern-1", well=True):
        """A reporter's look at the others, its threads run on the spot, and its faults."""
        faults = []
        one = Others(instance, "1.2.3", store, send, clock=lambda: clock.at, steady=lambda: clock.up, aside=lambda work, *args: work(*args), note=faults.append)
        one.faults = faults
        return one

    def rounds(seconds, *several, servers=(OWN, TEAM), well=True, each=lambda: None):
        """The rounds of so much time, one every 5 seconds."""
        until = clock.at + seconds
        while clock.at < until:
            for one in several:
                one.tick(servers, well)
            each()
            clock.go(5)

    def project(server=None, name="orchard"):
        return dict({"id": "p-" + name, "name": name.capitalize(), "key": "wbp_" + name, "address": "git.example.com/team/%s-specs" % name}, **({"server": server["address"]} if server else {}))

    def observed(sids, of=None, tip=START - 9000):
        """What the one that is gone had seen last: these sessions since START - 5000, each in a run on the project."""
        entries = [{"sessionId": sid, "pid": 100 + i, "kind": "interactive", "status": "busy", "name": "", "cwd": "/home/ana/x", "startedAt": (START - 7200) * 1000} for i, sid in enumerate(sids)]
        seen = {"agents": entries, "why": None, "alive": {entry["pid"] for entry in entries}, "helper": set(), "typed": set(), "ends": {}, "failures": {}, "runs": {}, "projects": {}, "booted": START - 90000}
        if of:
            seen["projects"] = {"/specs": {"project": of, "tip": tip, "moved": None}}
            seen["runs"] = {sid: [{"command": "design", "started": START - 6000, "project": of, "specs": "/specs", "unit": {"key": "ORCH-010-02", "title": "Reading lists", "found": True}}] for sid in sids}
        sessions = send.reports.sessions
        return sessions.observe(sessions.observe({}, seen, START - 5000), seen, START - 4995)

    def writes_health(name, **more):
        store.save("health", name, dict({"at": clock.at, "ended": None, "byes": {}}, **more))

    def gone(name="lantern-2", sessions=("a",), health={}, **entries):
        """An instance that has reported and was stopped."""
        servers = {OWN["address"]: {"id": IDS["own"], "seq": 41, "told": {"sessions": list(sessions), "ended": [], "empty_since": None, "tried": {}}}}
        for address, entry in entries.items():
            servers[{"own": OWN, "team": TEAM}.get(address, {"address": "https://" + address})["address"]] = entry
        store.save("state", name, {"observed": observed(sessions, project(TEAM)), "servers": {a: e for a, e in servers.items() if e is not None}})
        writes_health(name, **health)
        wall.seqs[OWN["address"], IDS["own"]] = 41

    def entry(name="lantern-2", server=OWN):
        return ((store.load("state", name) or {}).get("servers") or {}).get(server["address"])

    def ids():
        return [(report["reporter"]["id"], report["reporter"]["seq"]) for _, report in wall.taken]

    def cases():
        # ---- when one is gone ----
        home()
        gone()
        one = others()
        rounds(GONE_SECONDS - 5, one)
        check("not before 10 minutes", not wall.tries, wall.tries)
        rounds(MINUTE + 10, one)
        check("after 10 minutes a goodbye, under its id, with the next seq", ids() == [(IDS["own"], 42)], wall.taken)
        server, report = wall.taken[0] if wall.taken else (None, {"reporter": {}})
        check("the smallest there is, with the key and the scope of the configuration", server == OWN and report == {
            "v": 1, "projects": [], "sessions": [], "ended": [], "reporter": {"id": IDS["own"], "seq": 42, "version": "1.2.3", "scope": "everything", "bye": True}}, report)
        check("it is noted in its state file, and the rest stays", (entry() or {}).get("seq") == 42 and "bye_at" in entry() and entry()["told"]["sessions"] == [] and entry()["told"]["empty_since"]
              and "a" in store.load("state", "lantern-2")["observed"]["sessions"], entry())
        rounds(7200, one)
        check("and not said again", len(wall.tries) == 2, wall.tries)
        rounds(1500, others())
        check("nor by a reporter that starts later", len(wall.tries) == 2, wall.tries)
        check("with no fault", not one.faults, one.faults)

        home()
        gone()
        one = others()
        rounds(3600, one, each=lambda: int(clock.up) % 60 or writes_health("lantern-2"))
        check("one that writes its health file lives", not wall.tries, wall.tries)
        rounds(GONE_SECONDS + 70, one)
        check("until it does not any more", len(ids()) == 1, ids())

        home()
        gone()
        one = others()
        for _ in range(6):
            rounds(500, one)
            clock.at += 30000  # the machine sleeps: one of the two times stands
        check("a sleep begins the 10 minutes anew", not wall.tries, wall.tries)
        for _ in range(6):
            rounds(500, one)
            clock.go(300)  # this reporter itself was held, as in a container that was paused
        check("and so does a break of this reporter's own", not wall.tries, wall.tries)
        for _ in range(6):
            rounds(500, one)
            clock.up += 300
            clock.at += 10
        check("also where the clock was set back meanwhile", not wall.tries, wall.tries)
        for _ in range(6):
            rounds(500, one)
            rounds(5, one, well=False)
        check("and a full disk, on which nobody can write that they live", not wall.tries, wall.tries)
        for _ in range(3):
            rounds(500, others())
        check("and a start", not wall.tries, wall.tries)
        rounds(500, one)
        for _ in range(3):
            clock.at -= 5000
            rounds(500, one)
        check("and a clock that was set back", not wall.tries, wall.tries)
        rounds(200, one)
        check("awake for long enough, it says it", len(ids()) == 1, ids())

        home()
        gone()
        lock = store.Lock("lantern-2")
        lock.take("1.0.0")
        one = others()
        rounds(3600, one)
        check("one whose lock can be seen held lives", not wall.tries, wall.tries)
        lock.release()
        rounds(120, one)
        check("and one that has let it go does not", len(ids()) == 1, ids())
        home()
        gone("lantern-1")
        rounds(3600, others("lantern-1"))
        check("never for itself", not wall.tries, wall.tries)

        # ---- which servers ----
        for name, byes, wanted in (("was taken", {OWN["address"]: True}, 0), ("was not taken", {OWN["address"]: False}, 1), ("did not come to its end", {OWN["address"]: None}, 1),
                                   ("is not spoken of", {}, 1), ("is damaged", [3], 1)):
            home()
            gone(health={"ended": "It was told to end", "byes": byes})
            rounds(GONE_SECONDS + 70, others())
            check("one that ended by itself and whose goodbye %s" % name, len(ids()) == wanted, ids())
        home()
        gone(**{"team": {"id": IDS["team"], "seq": 7, "told": {"sessions": ["a"]}}, "gone.example.com": {"id": IDS["other"], "seq": 3, "told": None}})
        one = others()
        rounds(GONE_SECONDS + 70, one)
        check("each server that is connected hears it, under its own id", sorted(ids()) == [(IDS["own"], 42), (IDS["team"], 8)], ids())
        check("the team in its scope", [report["reporter"]["scope"] for server, report in wall.taken if server == TEAM] == ["work"], wall.taken)
        check("one that is not connected is told nothing, and nothing is noted", store.load("state", "lantern-2")["servers"]["https://gone.example.com"] == {"id": IDS["other"], "seq": 3, "told": None})
        other = {"address": "https://gone.example.com", "key": "another", "receives": "work"}
        rounds(120, one, servers=(OWN, TEAM, other))
        check("once it is connected, it is, with its key", ids()[-1:] == [(IDS["other"], 4)] and wall.taken[-1][0]["key"] == "another", wall.taken[-1:])
        for name, bad in (("nothing was sent to", {"id": IDS["own"], "seq": 0, "told": None}), ("has no id", {"seq": 4}), ("has an id that is none", {"id": 7, "seq": 4}), ("has one that is a text alone", {"id": "../x", "seq": 4}), ("has a seq that is none", {"id": IDS["own"], "seq": "4"}),
                          ("has one that is true", {"id": IDS["own"], "seq": True}), ("has one without room", {"id": IDS["own"], "seq": 2 ** 53}), ("is no entry", 3)):
            home()
            gone(own=bad, team={"id": IDS["team"], "seq": 7, "told": 5})
            one = others()
            rounds(GONE_SECONDS + 130, one)
            check("a server that %s is passed over, and the next one told" % name, ids() == [(IDS["team"], 8)] and {address for _, address, *_ in wall.tries} == {TEAM["address"]} and not one.faults,
                  (wall.tries, one.faults))
        home()
        gone()
        gone("lantern-3")
        for data in (b"[1]", b"{", b'{"servers": 3}'):
            with open(os.path.join(store.home(), "watchbill", "state", "lantern-2.json"), "wb") as fh:
                fh.write(data)
            wall.taken.clear()
            one = others()
            rounds(GONE_SECONDS + 70, one)
            check("a damaged state file says nothing, and keeps nobody else waiting: %r" % data, len(ids()) <= 1 and not one.faults, (ids(), one.faults))
        check("and the other one was told of", "bye_at" in entry("lantern-3"), entry("lantern-3"))
        home()
        gone()
        gone("lantern-3", own={"id": IDS["other"], "seq": 3, "told": None})
        one, real = others(), store.written

        def hurts(kind, name):
            if name == "lantern-2":
                raise PermissionError(13, "x")
            return real(kind, name)

        store.written = hurts
        try:
            rounds(GONE_SECONDS + 70, one)
        finally:
            store.written = real
        check("a fault at one is noted, and keeps nobody else waiting", ids() == [(IDS["other"], 4)] and one.faults and {type(error) for error in one.faults} == {PermissionError}, (ids(), one.faults))

        # ---- the ends of its sessions ----
        home()
        gone(sessions=("a", "b", "c", "d"), team={"id": IDS["team"], "seq": 7, "told": {"sessions": ["b"]}})
        for sid, at in (("a", START - 60), ("b", START - 50), ("c", START - 9000), ("x", START)):
            store.save("marks", sid + ".end", {"at": at})
        rounds(GONE_SECONDS + 70, others())
        ended = {server["address"]: [(end["id"], end["how"], end["at"]) for end in report["ended"]] for server, report in wall.taken}
        check("the sessions that left an end mark go as closed: not one of an earlier stay, or with none", ended.get(OWN["address"]) == [("a", "closed", "2027-01-01T10:39:00Z"), ("b", "closed", "2027-01-01T10:39:10Z")], ended)
        check("a team hears of those alone that it has", ended.get(TEAM["address"]) == [("b", "closed", "2027-01-01T10:39:10Z")], ended)

        # what a team hears of an end is what build would tell it
        def moves(held, sid):
            held["sessions"][sid].update(project=project(name="lantern"), specs="/lantern")
            held["copies"]["/lantern"] = {"project": project(name="lantern"), "tip": START - 9000, "moved": None, "newest": START - 9000, "since": None}
            held["read"].append("/lantern")

        def clones(held, sid):
            held["copies"]["/clone"] = {"project": project(), "tip": START - 100, "moved": None, "newest": START - 100, "since": None}

        for name, change, wanted in (("is the team's", lambda held, sid: None, True), ("had moved to a private project", moves, False), ("may be of another repository", lambda held, sid: held["sessions"][sid].update(sure=False), False),
                                     ("had no project any more", lambda held, sid: held["sessions"][sid].update(project=None), False), ("waited for its folder to be read", lambda held, sid: held["sessions"][sid].update(waits=True), False),
                                     ("is of a project that no longer names the team, as a newer clone says", clones, False)):
            home()
            gone(team={"id": IDS["team"], "seq": 7, "told": {"sessions": ["a"]}})
            state = store.load("state", "lantern-2")
            change(state["observed"], "a")
            store.save("state", "lantern-2", state)
            store.save("marks", "a.end", {"at": START - 60})
            one = others()
            rounds(GONE_SECONDS + 70, one)
            ended = {server["address"]: [end["id"] for end in report["ended"]] for server, report in wall.taken}
            check("the end of a session that %s: whether the team hears of it" % name, ended == {OWN["address"]: ["a"], TEAM["address"]: ["a"] if wanted else []} and not one.faults, (ended, one.faults))

        # what it had noted itself, and could not tell any more
        home()
        gone(sessions=("a", "b"), team={"id": IDS["team"], "seq": 7, "told": {"sessions": ["a", "b"]}})
        state = store.load("state", "lantern-2")
        of = state["observed"]["sessions"]["b"]
        for sid, how, at, more in (("b", "crashed", START - 30, {}), ("c", "closed", START - 20, {}), ("d", "crashed", START - 10, {"project": project(name="lantern")})):
            state["observed"]["ended"].append(dict({"id": sid, "how": how, "at": at, "project": of["project"], "specs": of["specs"], "sure": True}, **more))
        del state["observed"]["sessions"]["b"]
        store.save("state", "lantern-2", state)
        store.save("marks", "a.end", {"at": START - 60})
        rounds(GONE_SECONDS + 70, others())
        ended = {server["address"]: [(end["id"], end["how"]) for end in report["ended"]] for server, report in wall.taken}
        check("the ends that it had noted go too, a crash as one", ended.get(OWN["address"]) == [("a", "closed"), ("b", "crashed"), ("c", "closed"), ("d", "crashed")], ended)
        check("a team hears of those that are its own and that it knows", ended.get(TEAM["address"]) == [("a", "closed"), ("b", "crashed")], ended)
        home()
        gone()
        for bad in (3, {"v": 1, "sessions": {"a": {"x": 1}}, "ended": [3]}, None):
            wall.seqs.clear()
            store.save("state", "lantern-2", {"observed": bad, "servers": {OWN["address"]: {"id": IDS["own"], "seq": 41, "told": {"sessions": ["a"]}}}})
            wall.taken.clear()
            one = others()
            rounds(GONE_SECONDS + 70, one)
            check("what it had seen is damaged: a goodbye without ends", len(ids()) == 1 and wall.taken[0][1]["ended"] == [] and not one.faults, (wall.taken, one.faults))

        home()
        gone(sessions=("../x", "a"))
        store.save("marks", "a.end", {"at": "x"})
        one = others()
        rounds(GONE_SECONDS + 70, one)
        check("an id that names no file, and a damaged mark", len(ids()) == 1 and wall.taken[0][1]["ended"] == [] and not one.faults, (wall.taken, one.faults))

        # ---- what failed ----
        home()
        gone()
        wall.away = True
        one = others()
        rounds(4 * 3600, one)
        times = [at for at, *_ in wall.tries]
        gaps = [(b - a) // 60 for a, b in zip(times, times[1:])] or [-1]
        check("a server that is away: again and again, with waits that grow to an hour", gaps[:7] == sorted(gaps[:7]) and gaps[0] <= 2 and 60 <= max(gaps) <= 62 and len(times) <= 12, gaps)
        check("no seq is used up for it", entry()["seq"] == 41 and "bye_at" not in entry() and times and entry()["bye_from"] == times[0], entry())
        wall.away = False
        rounds(3700, one)
        check("and once it is back, the goodbye", ids() == [(IDS["own"], 42)], ids())
        home()
        gone()
        wall.away = True
        one = others()
        rounds(TRY_SECONDS + 2 * 3600, one)
        many = len(wall.tries)
        wall.away = False
        rounds(7200, one)
        rounds(1500, others())
        check("for a day, and then no more, also by another reporter", len(wall.tries) == many and not wall.taken, (many, len(wall.tries)))
        home()
        for i in range(3):
            gone("lantern-%d" % (i + 2), own={"id": "00000000-0000-4000-8000-%012d" % (i + 50), "seq": 5, "told": None}, team={"id": "00000000-0000-4000-8000-%012d" % (i + 70), "seq": 5, "told": None})
        wall.away = True
        one = others()
        rounds(GONE_SECONDS + 65, one)
        first = [address for _, address, *_ in wall.tries]
        check("where one goodbye failed, no other is tried at that server in that look", sorted(first) == sorted([OWN["address"], TEAM["address"]] * (len(first) // 2)) and len(first) <= 4, first)
        wall.away = False
        rounds(600, one)
        check("and each has its turn", len(ids()) == 6, ids())

        # ---- two at the same moment, and one that lives ----
        for name, hook, same in (("the other one is done before this one has its seq", "between", False), ("the other one goes out before this one, with the same seq", "late", True), ("the other one takes the next seq", "late", False)):
            home()
            gone()
            first, second = others("lantern-1"), others("lantern-3")

            def meanwhile():
                """The second one is at the same place at this very moment, and may have read the seq before the first one wrote."""
                Line.between = Line.late = staticmethod(lambda: None)
                if same:
                    Line.between = staticmethod(lambda: setattr(leaving[0], "seq", 41))
                second.still["lantern-2", "health"] = (store.written("health", "lantern-2"), clock.up - GONE_SECONDS)
                second.tick([OWN, TEAM])
                Line.between = staticmethod(lambda: None)

            leaving, real = [], _Leaving.say

            def says(self, server):
                leaving[:] = [self]
                return real(self, server)

            _Leaving.say = says
            try:
                rounds(GONE_SECONDS, first, second)
                second.looked_at = None
                setattr(Line, hook, staticmethod(meanwhile))
                first.tick([OWN, TEAM])
            finally:
                _Leaving.say = real
            check("two reporters at the same moment, %s: one goodbye is taken" % name, len(ids()) == 1 and ids()[0][0] == IDS["own"] and "bye_at" in entry() and entry()["seq"] in (42, 43), (ids(), entry()))
            if hook == "between":
                check("the slower one sends nothing", len([one for one in wall.tries if len(one) == 2]) == 1, wall.tries)
            check("and that is no failure for either: %s" % name, not first.fails and not second.fails and "bye_from" not in entry(), (first.fails, second.fails, entry()))
            many = len(wall.tries)
            rounds(7200, first, second)
            check("neither says it again: %s" % name, len(wall.tries) == many, wall.tries)

        home()
        gone()
        wall.seqs[OWN["address"], IDS["own"]] = 99  # somebody was faster, and could not write it down
        rounds(7200, others())
        check("stale counts as done", not wall.taken and "bye_at" in entry() and len(wall.tries) == 2, (wall.tries, entry()))

        for name, comes_back in (("writes its health file", lambda: writes_health("lantern-2")), ("has a new id", lambda: store.save("state", "lantern-2", {"servers": {OWN["address"]: {"id": IDS["new"], "seq": 1, "told": None}}})),
                                 ("is seen to hold its lock", lambda: lock.take("1.0.0"))):
            home()
            gone()
            lock = store.Lock("lantern-2")
            one = others()
            rounds(GONE_SECONDS, one)
            Line.between = staticmethod(comes_back)
            one.tick([OWN, TEAM])
            clock.go(60)
            one.tick([OWN, TEAM])
            check("one that %s right before the goodbye goes out: nothing goes" % name, len(wall.tries) == 1 and not wall.taken and "bye_at" not in entry(), (wall.tries, entry()))
            lock.release()

        home()
        gone()
        real, one = store.save, others()

        def full(*args):
            raise OSError(28, "No space left on device")

        rounds(GONE_SECONDS, one)
        store.save = full
        try:
            rounds(300, one)
        finally:
            store.save = real
        check("a seq that cannot be written down: nothing goes", not wall.taken and entry()["seq"] == 41, (wall.taken, entry()))
        rounds(3600, one)
        check("and once it can, the goodbye", ids() == [(IDS["own"], 42)], ids())

        # ---- what they left ----
        home()

        def files():
            return sorted(name for kind in KINDS for name in store.names(kind))

        def aged(name, days, kinds=KINDS):
            for kind in kinds:
                os.utime(os.path.join(store.home(), "watchbill", kind, name + ".json"), (clock.at - days * 86400,) * 2)

        for name in ("lantern-1", "lantern-2", "lantern-3", "lantern-4", "lantern-5"):
            gone(name, own=None)
            aged(name, 8)
        aged("lantern-3", 6)
        aged("lantern-4", 6, ("state",))
        lock = store.Lock("lantern-5")
        lock.take("1.0.0")
        one = others()
        rounds(GONE_SECONDS - 10, one)
        check("old files of those that may live stay, as after a sleep of a week", len(files()) == 10, files())
        rounds(80, one)
        check("after 7 days both files of an instance go, once this one has seen them stand still: not this one's own, one written since, or one that holds its lock",
              files() == ["lantern-1", "lantern-1", "lantern-3", "lantern-3", "lantern-4", "lantern-4", "lantern-5", "lantern-5"], files())
        lock.release()
        rounds(70, one)
        check("the last one once its lock is free", "lantern-5" not in files(), files())
        store.save("state", "lantern-6", {})
        os.utime(os.path.join(store.home(), "watchbill", "state", "lantern-6.json"), (clock.at - 8 * 86400,) * 2)
        rounds(GONE_SECONDS + 70, one)
        check("also one that has a state file alone", "lantern-6" not in files(), files())
        for name in ("lantern-3", "lantern-4"):
            for kind in KINDS:
                store.drop(kind, name)
        rounds(70, one)
        check("and nothing is kept of those that are gone from here", not one.still and not one.fails, (one.still, one.fails))
        check("with no fault", not one.faults, one.faults)

        home()
        for name in ("lantern-2", "lantern-3"):
            gone(name, own=None)
            aged(name, 8)
        one = others()
        rounds(100, one)
        clock.at += 9 * 86400  # the machine sleeps, and the others are as long about waking up as they can be
        rounds(55, one)
        writes_health("lantern-2")
        os.utime(os.path.join(store.home(), "watchbill", "health", "lantern-2.json"), (clock.at,) * 2)
        rounds(GONE_SECONDS + 130, one)
        check("after a long sleep the files of one that lives stay, and those of one that does not go", files() == ["lantern-2", "lantern-2"], files())

        # ---- a goodbye that is not to go out any more ----
        home()
        gone()
        listening = socket.create_server(("127.0.0.1", 0))
        here = {"address": "http://127.0.0.1:%d" % listening.getsockname()[1], "key": KEY, "receives": "everything"}
        state = store.load("state", "lantern-2")
        state["servers"] = {here["address"]: state["servers"][OWN["address"]]}
        store.save("state", "lantern-2", state)
        one = others()
        rounds(GONE_SECONDS, one, servers=(here,))
        which = store.written("health", "lantern-2")
        writes_health("lantern-2", ended="x")  # right after it was taken for gone
        send.Line = real_line
        try:
            began = time.monotonic()
            one._part("lantern-2", which, [here], set())
            took = time.monotonic() - began
        finally:
            send.Line = Line
        listening.setblocking(False)
        calls = []
        try:
            while True:
                calls.append(listening.accept()[0])
        except BlockingIOError:
            pass
        for call in calls:
            call.close()
        listening.close()
        check("a goodbye that is not to go out any more ends at once, with one connection at most", took < 1 and len(calls) <= 1 and entry(server=here)["seq"] == 41, (took, len(calls)))

        # ---- its threads ----
        home()
        started = []
        one = Others("lantern-1", "1.2.3", store, send, clock=lambda: clock.at, steady=lambda: clock.up, note=lambda error: None,
                     aside=lambda work, *args: started.append(args) or type("Thread", (), {"is_alive": staticmethod(lambda: len(started) == 1)}))
        rounds(600, one)
        check("a look that hangs is not started a second time", len(started) == 1, len(started))
        started.append(None)
        rounds(600, one)
        check("else one a minute", 9 <= len(started) - 2 <= 11, len(started))

    try:
        cases()
    finally:
        os.environ.pop("WATCHBILL_TEST_HOME", None)
        if before is not None:
            os.environ["WATCHBILL_TEST_HOME"] = before
        shutil.rmtree(temp, ignore_errors=True)
    for line in failed[:40]:
        print("FAIL " + line[:900])
    print("watchbill_gone selftest: %d/%d passed" % (ran[0] - len(failed), ran[0]))
    return 1 if failed else 0


def main(argv):
    if argv != ["--selftest"]:
        print("usage: watchbill_gone.py --selftest", file=sys.stderr)
        return 2
    return selftest()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
