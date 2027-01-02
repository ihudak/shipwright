#!/usr/bin/env python3
"""watchbill.py — the Watchbill reporter: one process for each home that runs beside the Claude Code sessions and tells the
person's servers which of them run.

  watchbill.py run          starts the reporter, where a server is connected and no reporter of this version or a newer one
                            runs, and is back at once: with nothing printed and exit code 0, whatever happens, since a hook
                            and the status line call it
  watchbill.py run --here   is the reporter, in this process
  watchbill.py connect <address> | status | disconnect <address>
                            the person's verbs, which watchbill_connect.py has
  watchbill.py --selftest

`run` starts `run --here` in a session of its own, with the folder / and all streams on the null device. Of the caller's
environment it hands on PASSED alone, since a session's can hold keys: of AI_* only what the reporter reads.

The reporter holds the lock of its instance (watchbill_store.py). Where an older version holds it, that one is asked to
leave, and has TAKE_SECONDS for it; after that the request is taken back. Where the same version or a newer one holds it,
this process ends; where the version cannot be read, it asks again for as long. All modules are loaded at the start, since
an update can take the folder away.

A round, every ROUND_SECONDS: what runs is read in a thread of its own, for READ_SECONDS at most, and each server's line
(watchbill_send.py) is given the report that watchbill_report.build makes of it, where it says something new or the last
one is about a minute old, and never two within nine tenths of ROUND_SECONDS: a try that began a few milliseconds late
costs no round. What a server accepts is written into the health file at once. Where build gives none, where the net behind
it refuses the report, and where a new one may not go yet, the one that waits is taken back. The configuration is read
before and after the reading. What was read before the machine slept is thrown away. A reading that hangs counts as a list
that cannot be read, and is not started a second time.

Files below HOME/watchbill, both named after the instance and written as they change:

  state    {"observed", "servers": {address: {"id", "seq", "told"}}, "accounts": the history of watchbill_account.py}: what
           the next reporter goes on with. Each server knows the reporter under an id and a seq of its own. It is written
           before a report goes out, and for the times of reading and the counts of changes alone only once a minute, while
           there are sessions
  health   for a person who asks why nothing is on the wall, at least once a minute while the reporter lives:
           {"version", "pid", "started", "at": when it was written, "ended": why the reporter ended | None,
            "coming": how many are seen and not shown yet,
            "sessions": how many are shown, "waiting": how many of them need their person,
            "list": why the list of sessions cannot be read | None,
            "unlisted": how many sessions run here that the list does not have: no server hears of them,
            "servers": {address: {"receives", "ok_at", "error", "status", "refused": why a report was not sent | None,
                        "nothing": whether the last round had nothing for it,
                        "taken", "taken_at": the sessions in the last report that it accepted, and when | None}},
            "byes": {address: whether the goodbye to a server that was disconnected was taken | None while on its way},
            "fault": {"what": the exception's type, "where": file and line, "at"} | None, "files": why one cannot be written | None}
           and "stopped": {"at", "version", "why"} of a reporter that could not begin, or ended by a fault. No key, and no
           text of an exception

It ends, with its state written and the lock let go:

  with a goodbye, to all servers side by side   after SIGTERM, SIGINT or SIGHUP, in 2 seconds in all; a second one ends it
                                                at once, but for another one right after the first: a logout sends two.
                                                After 5 minutes without a session, and where no server is connected any
                                                more, in 5. After the first of these the list is read once more, and
                                                after the second the configuration: where a session or a server has
                                                come meanwhile, the reporter goes on, after a full wait, and at most
                                                3 times in an hour
  without one                                   where a newer version asks for the lock, the lock is lost, or the plugin's
                                                folder is gone; and where the list could not be read for 30 minutes

The time that the machine sleeps counts for neither. A server that is taken out of the configuration gets a goodbye, and one
with another key or scope a new line. A server that heard nothing under its present id gets no goodbye.

In each round it looks at which Claude account is signed in, in the file that Claude Code keeps it in, and reads that where it
has changed: for the person's own server alone, and not at all where there is none. That file holds keys too: what is taken of
it, and which session works with which account, watchbill_account.py says.

Once a minute it looks after the other reporters of its home that are gone without a goodbye, as those of containers that were
stopped: watchbill_gone.py.

One lock guards the ids, seqs, `told` and the state file, which the lines' threads change too (_number, _trying, _accepted,
_outdated). It is not held while anything is read or built, nor while a line says goodbye.

WATCHBILL_TEST_TIMES, with a WATCHBILL_TEST_HOME, gives the self-test short times.

--selftest exits 0 when every case passes and 1 otherwise. It starts its own reporters, in homes of their own, with a
stand-in for claude, and servers on 127.0.0.1. Python standard library only, 3.9 on, Linux and macOS.
"""

from __future__ import annotations

import os
import signal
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

# Before the other imports: a Ctrl-C in the caller's terminal comes here too, and an import that it breaks off prints a
# traceback. The reporter itself listens for it later.
if __name__ == "__main__" and sys.argv[1:2] == ["run"]:
    signal.signal(signal.SIGINT, signal.SIG_IGN)
elif __name__ == "__main__" and sys.argv[1:2] in (["connect"], ["status"], ["disconnect"]):
    signal.signal(signal.SIGINT, signal.SIG_DFL)  # until the verb listens itself: no traceback while it is imported

import collections
import importlib.util
import json
import re
import select
import shutil
import subprocess
import threading
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(os.path.dirname(HERE), ".claude-plugin", "plugin.json")

# what the reporter gets of the caller's environment
PASSED = ("PATH", "HOME", "USER", "LOGNAME", "LANG", "TZ", "TMPDIR", "CLAUDE_CONFIG_DIR", "CLAUDE_CODE_EXECPATH",
          "AI_MACHINE_NAME", "AI_CONTAINER_NAME", "AI_CONTAINER_VERSION", "DEV_CONTAINER_MODE", "SSL_CERT_FILE", "SSL_CERT_DIR")
PASSED_FAMILIES = ("LC_", "WATCHBILL_")

TAKE_SECONDS = 10      # how long an older reporter has to let the lock go
ROUND_SECONDS = 5
REST_SECONDS = 1       # at least, between two rounds
READ_SECONDS = 17      # of a round's 20, for all that is read
SLEPT_SECONDS = 20     # a reading that took longer by the clock: the machine slept meanwhile
REPEAT_SECONDS = 60    # a server hears from the reporter at least this often, and so does the health file
MACHINE_SECONDS = 600  # how often the machine and the person's name in git are asked for
FIRST_SECONDS = 6      # how long the first round waits for the machine
PRUNE_SECONDS = 3600
OLD_SECONDS = 86400    # a mark or a snapshot that is older goes
IDLE_SECONDS = 300     # without a session
BLIND_SECONDS = 1800   # without a list that can be read
BYE_SECONDS = 10       # for the goodbyes
PART_SECONDS = 5       # for those to servers that were disconnected, since `disconnect` waits to hear of them
MOST_RETURNS = 3       # so often, in RETURN_SECONDS, the reporter goes on after a goodbye, where a session came meanwhile
RETURN_SECONDS = 3600
SIGNAL_SECONDS = 2     # for all of the end after a signal, of which
LAST_SECONDS = 0.3     # are for what comes after the goodbyes
PAIR_SECONDS = 0.5     # another signal this soon after the first belongs to it
GIT_SECONDS = 5
SIGNALS = (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


store = _load("watchbill_store")


def _version():
    """The plugin's version. "0" where it cannot be read: older than any."""
    try:
        with open(MANIFEST, encoding="utf-8") as fh:
            version = json.load(fh)["version"]
    except (OSError, ValueError, KeyError, TypeError):
        version = None
    return version if isinstance(version, str) and version else "0"


def _older(version, other):
    """Whether the one version is older than the other. What is no version is not."""
    one, two = (re.match(r"[0-9]+(?:\.[0-9]+)*", text) if isinstance(text, str) else None for text in (version, other))
    return bool(one and two) and [int(n) for n in one.group().split(".")] < [int(n) for n in two.group().split(".")]


# ==== the start ====

def _environment():
    env = {name: value for name, value in os.environ.items() if name in PASSED or name.startswith(PASSED_FAMILIES)}
    if env.get("CLAUDE_CONFIG_DIR"):
        env["CLAUDE_CONFIG_DIR"] = os.path.abspath(env["CLAUDE_CONFIG_DIR"])  # the reporter stands in another folder
    return env


def start():
    """Starts the reporter where it is missing. It says nothing and raises nothing."""
    try:
        if not store.servers():
            return
        other = store.holder(store.instance())
        if other and other["version"] and not _older(other["version"], _version()):
            return
        null = subprocess.DEVNULL
        child = subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), "run", "--here"],
                                 stdin=null, stdout=null, stderr=null, cwd="/", env=_environment(), start_new_session=True)
        child.returncode = 0  # it lives on, and nobody waits for it: no warning about that
    except BaseException:
        pass


def _last_word(instance, version, why):
    """Says in the health file why there is no reporter, beside what the file holds of the one before."""
    try:
        store.save("health", instance, dict(store.load("health", instance) or {}, stopped={"at": time.time(), "version": version, "why": why}))
    except (OSError, ValueError):
        pass


def _take(instance, version, bell):
    """The lock, or None where it is another reporter's or cannot be had."""
    lock, until, request = store.Lock(instance), time.monotonic() + TAKE_SECONDS, None
    try:
        while not lock.take(version):
            other, why = store.holder(instance), lock.why
            unread = other is not None and other["version"] is None  # it may just be writing it
            if other and not why and not unread:
                if not _older(other["version"], version):
                    return None
                if request is None:
                    try:
                        request = store.ask_to_leave(instance, version)
                    except OSError as error:
                        why = "An older reporter runs, and cannot be asked to leave: %s" % error.strerror
            if not why and time.monotonic() >= until:
                why = "Another reporter has the lock, and its version cannot be read" if unread else "An older reporter does not leave"
            if why or bell.signal_at is not None:
                _last_word(instance, version, why or TOLD)
                return None
            bell.wait(0.05)
        return lock
    finally:
        if request:
            store.stop_asking(instance, request)


class _Bell:
    """Ends a wait early: for a reading that is done, and for a signal, whose handler does no more than write a byte."""

    def __init__(self):
        self.out, self.into = os.pipe()
        os.set_blocking(self.out, False)
        os.set_blocking(self.into, False)
        self.signal = self.signal_at = None
        self.at_second = lambda: None

    def ring(self):
        try:
            os.write(self.into, b"!")
        except OSError:  # full: it rings already
            pass

    def wait(self, seconds):
        if select.select([self.out], [], [], max(0, seconds))[0]:
            os.read(self.out, 4096)

    def listen(self):
        signal.set_wakeup_fd(self.into, warn_on_full_buffer=False)  # a signal that comes right before a wait ends it too
        for number in SIGNALS:
            signal.signal(number, self._heard)
        signal.pthread_sigmask(signal.SIG_UNBLOCK, SIGNALS)

    def _heard(self, number, frame):
        now = time.monotonic()
        if self.signal_at is None:
            self.signal, self.signal_at = number, now
            self.ring()
        elif number == self.signal or now - self.signal_at > PAIR_SECONDS:
            self.at_second()
            os._exit(1)


def _short_times(**modules):
    """Puts the self-test's times into these modules, or into this one: {"ROUND_SECONDS": 0.2, "send.FIRST_WAIT": 0.1}."""
    given = os.environ.get("WATCHBILL_TEST_TIMES") if os.environ.get("WATCHBILL_TEST_HOME") else None
    for name, value in json.loads(given or "{}").items():
        module, _, constant = name.rpartition(".")
        if module in modules:
            setattr(modules[module], constant, value)
        elif not module and not modules:
            globals()[constant] = value


def here():
    """Is the reporter, until it ends. Exit code 1 where that was by a fault."""
    _short_times()
    _short_times(store=store)
    bell = _Bell()
    bell.listen()
    if not store.servers():
        return 0
    version, instance = _version(), store.instance()
    lock = _take(instance, version, bell)
    if lock is None:
        return 0
    try:
        Reporter(version, instance, lock, bell).work()
        return 0
    except BaseException as error:
        _last_word(instance, version, "%s at %s" % _fault(error))
        return 1
    finally:
        lock.release()


def _fault(error):
    """(the exception's type, the last place in the plugin's own files that it came through). Its text can hold anything."""
    place, trace = "an unknown place", error.__traceback__
    while trace:
        file = os.path.abspath(trace.tb_frame.f_code.co_filename)
        if os.path.dirname(file) == HERE:
            place = "%s:%d" % (os.path.basename(file), trace.tb_lineno)
        trace = trace.tb_next
    return type(error).__name__, place


# ==== the reporter ====

TOLD = "It was told to end"


class _End(Exception):
    """The reporter ends: why, in words for a person, and how long its goodbyes may take, None for none. look: called
    after the goodbyes where what ended it can have changed meanwhile; where it says so, the reporter goes on."""

    def __init__(self, why, seconds=None, look=None):
        super().__init__(why)
        self.why, self.seconds, self.look = why, seconds, look


class _Server:
    """A server as it is connected, its line, and what it knows. before: what the state file holds of it, or the _Server
    with its old key or scope."""

    def __init__(self, server, before=None):
        self.server, self.line, self.over = server, None, False
        self.last = self.put_at = self.tried_at = None  # the report put last, and when: (clock, steady); the last try, steady
        self.refused, self.empty = None, False  # empty: the last round had nothing for it
        self.taken = self.taken_at = None  # the sessions in the last report that it accepted, and when
        if isinstance(before, _Server):
            self.id, self.seq, self.told, self.tried_at = before.id, before.seq, before.told, before.tried_at
            return
        before = before if isinstance(before, dict) else {}
        self.id, self.seq, self.told = before.get("id"), before.get("seq"), before.get("told")
        if not (isinstance(self.id, str) and ID_RE.fullmatch(self.id) and type(self.seq) is int and 0 <= self.seq < 2 ** 52):
            self.id, self.seq, self.told = str(uuid.uuid4()), 0, None


def _without_times(observed):
    """What observe returns, without the times of reading, which are others in every round, and the counts of changes, which
    nobody is told of."""
    found = {name: value for name, value in observed.items() if name not in ("read_at", "called_at")}
    if isinstance(found.get("sessions"), dict):
        found["sessions"] = {sid: {name: value for name, value in session.items() if name not in ("busy_at", "followed", "work")} if isinstance(session, dict) else session
                             for sid, session in found["sessions"].items()}
    return found


ID_RE = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")

# all that one round's reports are made of; now is when it was read
Basis = collections.namedtuple("Basis", "observed machine load statuses git_name servers history now")


class _Asked:
    """A value that is asked for in a thread of its own, and again after MACHINE_SECONDS. value is the last answer."""

    def __init__(self, reporter, ask):
        self.reporter, self.ask = reporter, ask
        self.value = self.asked_at = self.thread = None
        self.answered = False

    def renew(self):
        due = self.asked_at is None or self.reporter.passed(self.asked_at, MACHINE_SECONDS)
        if due and not (self.thread and self.thread.is_alive()):
            self.asked_at = self.reporter.moment()
            self.thread = self.reporter.aside(self._run)
        return self.value

    def _run(self):
        try:
            self.value = self.ask()
        except Exception as error:  # the answer before stands
            self.reporter.note(error)
        self.answered = True
        self.reporter.bell.ring()


class _Reading:
    """One reading of all there is, in a thread of its own, since any of it can hang."""

    def __init__(self, reporter, now):
        self.found = self.error = None
        self.done = False
        self.reporter, self.now = reporter, now
        reporter.aside(self._run)

    def _run(self):
        try:
            self.found = self.reporter.gather(self.now)
        except Exception as error:
            self.error = error
        self.done = True
        self.reporter.bell.ring()


class Reporter:
    """The one that holds the lock. work() goes round until there is a reason to end. clock and steady are the two times:
    the first jumps when the machine has slept, the second is never set."""

    def __init__(self, version, instance, lock, bell, clock=time.time, steady=time.monotonic):
        self.send, self.read, gone = _load("watchbill_send"), _load("watchbill_read"), _load("watchbill_gone")
        self.report, self.machines = self.send.reports, self.read.machine
        self.sessions, self.accounts = self.report.sessions, self.report.accounts
        _short_times(send=self.send, sessions=self.sessions, read=self.read, machine=self.machines, gone=gone)
        self.version, self.instance, self.held, self.bell, self.clock, self.steady = version, instance, lock, bell, clock, steady
        bell.at_second = self.machines.end_running
        self.started = clock()
        state = store.load("state", instance) or {}
        self.known = state.get("servers") if isinstance(state.get("servers"), dict) else {}  # of servers not connected yet
        self.observed = state.get("observed") if isinstance(state.get("observed"), dict) else {}
        self.reader, self.signed_in_at = self.accounts.Reader(), None  # when it was read last, by steady
        self.history = self.accounts.held(state.get("accounts"))  # who was signed in when, and what is known of the accounts
        self.lock = threading.Lock()
        self.servers, self.basis, self.over = {}, None, False
        self.parting = set()  # the servers that a goodbye is on its way to
        self.byes = {}  # {address: whether its last goodbye was taken; None while it is on its way}
        self.news = False  # a server has accepted a report, and the health file does not say so yet
        self.reading, self.projects, self.why, self.unlisted = None, {}, None, 0
        self.load, self.memory = self.machines.Load(), self.machines.SessionsMemory()
        self.machine, self.git_name = _Asked(self, self.machines.machine), _Asked(self, self._name_in_git)
        self.pruned_at = self.counted_at = self.idle = self.said = self.said_at = self.fault = None
        self.lasting = self.saved_at = None  # what the state file holds, without the times, and when it was written
        self.blind, self.unwritten = 0, {}
        self.returns = []  # when it went on after a goodbye
        self.others = gone.Others(instance, version, store, self.send, clock, steady, lambda *work: self.aside(*work), self.note)

    def aside(self, work, *args):
        """A thread that no end waits for."""
        thread = threading.Thread(target=work, args=args, daemon=True)
        thread.start()
        return thread

    # ==== time ====

    def moment(self):
        return self.clock(), self.steady()

    def passed(self, since, seconds):
        """Whether so much time has passed since that moment, by either clock: one stands while the machine sleeps, and the
        other can be set back."""
        return not 0 <= self.clock() - since[0] < seconds or self.steady() - since[1] >= seconds

    def _wait(self, seconds, done=None):
        """Waits so long, or until done() is so: whether it is. Ends the reporter where a signal comes."""
        until = self.steady() + seconds
        while True:
            if self.bell.signal_at is not None:
                raise _End(TOLD, SIGNAL_SECONDS)
            if done and done():
                return True
            left = until - self.steady()
            if left <= 0:
                return False
            if self.news and done is None:  # between two rounds
                self.news = False
                self._say()
            if done:  # a reading can take long, and a newer version does not wait for ever
                self._may_stay()
            self.bell.wait(min(left, 1) if done else left)

    # ==== the rounds ====

    def work(self):
        threading.excepthook = lambda args: self.note(args.exc_value)
        self._say()
        while True:
            try:
                self._rounds()
            except _End as end:
                self._say_goodbyes(end)
                if not (end.look and self._may_return() and end.look()):
                    return self._close(end.why)
                self.returns.append(self.steady())
                try:  # whatever the next round finds, neither it nor another goodbye follows at once
                    self._wait(ROUND_SECONDS)
                except _End as told:
                    return self._close(told.why)

    def _rounds(self):
        while True:
            began = self.steady()
            self._turn()
            self._wait(max(began + ROUND_SECONDS - self.steady(), REST_SECONDS))

    def _turn(self):
        """All of a round but the wait after it."""
        was_read = False
        try:
            was_read = self._round()
        except _End:
            raise
        except Exception as error:
            self.note(error)
        self._count(was_read)
        self._say()
        try:
            self.others.tick([one.server for one in self.servers.values()], not self.unwritten)
        except Exception as error:
            self.note(error)

    def _may_stay(self):
        if not self.held.still_held():
            raise _End("Its lock was taken away")
        if self.held.asked_to_leave():
            raise _End("A newer version takes over")
        try:
            os.stat(HERE)
        except (FileNotFoundError, NotADirectoryError):
            raise _End("The plugin's folder is gone") from None
        except OSError:
            pass

    def _round(self):
        """One round. Whether the list of sessions was read."""
        self._may_stay()
        servers = store.servers()
        if not servers:
            raise _End("No server is connected any more", PART_SECONDS, look=self._server_came)
        self._follow(servers)
        machine, began = self.machine.renew(), self.steady()
        found, now = self._read()
        if found is None:
            return False
        if self.basis is None:
            self._wait(FIRST_SECONDS - (self.steady() - began), lambda: self.machine.answered)
            machine = self.machine.value
        later = store.servers()  # the reading can take long: nothing goes by what was so before it
        if not later:
            raise _End("No server is connected any more", PART_SECONDS, look=self._server_came)
        if later != servers:
            self._follow(later)
            servers = later
        observed, statuses, load, self.why, self.unlisted = found
        if observed["copies"]:  # git has run for them already: on a Mac without git, asking it opens a window
            self.git_name.renew()
        basis = Basis(observed, machine, load, statuses, self.git_name.value, servers, self.history, now)
        with self.lock:
            self.observed, self.basis = observed, basis
            self._save_state(always=False)
        for one in list(self.servers.values()):
            try:
                self._give(one, basis)
            except Exception as error:
                self.note(error)
                with self.lock:
                    self._put(one, None, now)
        return self.why is None

    def _count(self, was_read):
        """Ends the reporter where there was no session, or no list, for long. What passed while the machine slept does
        not count."""
        now = self.clock()
        passed = now - self.counted_at if self.counted_at is not None else 0
        self.counted_at = now
        if not 0 <= passed <= self.sessions.GAP:
            passed = 0
        if was_read:
            self.blind = 0
            self.idle = None if self.observed["sessions"] or self.unlisted else 0 if self.idle is None else self.idle + passed
        else:
            self.blind += passed
        if self.idle is not None and self.idle >= IDLE_SECONDS:
            raise _End("There was no session any more", BYE_SECONDS, look=self._session_came)
        if self.blind >= BLIND_SECONDS:
            raise _End("The list of sessions could not be read for long")

    # ==== what is read ====

    def _read(self):
        """(what gather gave, when it began); (None, None) where the machine slept over it. An exception of the reading's
        is raised here. One that hangs counts as a list that cannot be read, and is waited for again the next time."""
        until, mine = self.steady() + READ_SECONDS, None
        while True:
            if self.reading is None:
                self.reading = mine = _Reading(self, self.clock())
            reading = self.reading
            if not self._wait(until - self.steady(), lambda: reading.done):
                now = self.clock()
                seen = {"agents": None, "projects": self.projects}  # the folders are as they were read last
                why = "The sessions could not be read within %g seconds" % READ_SECONDS
                return (self.sessions.observe(self.observed, seen, now), self.basis.statuses if self.basis else {}, None, why, 0), now
            self.reading = None
            if reading is not mine:
                continue  # it is from a round before
            if reading.error:
                raise reading.error
            if not 0 <= self.clock() - reading.now <= SLEPT_SECONDS:
                return None, None
            self.projects = reading.found[0]
            return reading.found[1:], reading.now

    def gather(self, now):
        """All that a round reads: (the specs folders' projects, what observe gives, the snapshots of the status line, the
        load, why the list cannot be read, how many sessions it does not have). It runs in a thread of its own, one at a time."""
        if self.signed_in_at is None:  # before the list, which can take long: a person can sign in anew meanwhile
            self.history = self._signed_in([], {})
        before = self.observed
        known, ended, parted = before.get("sessions"), before.get("ended"), before.get("parted")
        seen = self.read.look(now, (list(known.values()) if isinstance(known, dict) else []) + (ended if isinstance(ended, list) else [])
                              + [{"id": sid, "parted": True} for sid in (parted if isinstance(parted, dict) else ())])
        observed = self.sessions.observe(before, seen, now)
        shown, statuses = [s for s in observed["sessions"].values() if s["shown"]], {}
        for session in shown:
            try:
                statuses[session["id"]] = store.load("status", session["id"])
            except ValueError:  # an id that can name no file
                pass
        self.history = self._signed_in(shown, statuses)
        self.load.sample(now)
        load, memory = self.load.value(), self.memory.value(now, {s["pid"] for s in shown})
        if load is not None and memory is not None:
            load["sessionsMemoryBytes"] = memory
        # a list that could not be read says nothing of who is gone
        if seen["agents"] is not None and (self.pruned_at is None or self.passed(self.pruned_at, PRUNE_SECONDS)):
            self.pruned_at = self.moment()
            sessions, parted = self._needed(observed)
            for kind in ("marks", "status", "edits"):  # of a session that can come back, what it has changed stays
                store.prune(kind, now - OLD_SECONDS, sessions | parted if kind == "edits" else sessions)
            for kind in ("state", "health", "hints"):  # those of other instances stay, and what a person said
                store.prune(kind, now - OLD_SECONDS, None)
            store.tidy(now - OLD_SECONDS)
        why = None if seen["agents"] is not None else seen["why"] or "The list of sessions cannot be read"
        return seen["projects"], observed, statuses, load, why, seen.get("unlisted", 0)

    def _needed(self, observed):
        """(the sessions, those that can come back) of all the reporters of this home: each sees others, as in containers that
        share it, and their files lie in one place."""
        sessions, parted = set(), set()
        for held in [observed] + [(store.load("state", name) or {}).get("observed") for name in store.names("state")]:
            for found, name in ((sessions, "sessions"), (parted, "parted")):
                several = held.get(name) if isinstance(held, dict) else None
                found.update(several if isinstance(several, dict) else ())
        return sessions, parted

    def _signed_in(self, shown, statuses):
        """The history of watchbill_account.py with who is signed in now, and what the sessions teach. It is read after their
        snapshots: so each was drawn before this reading. Nothing is read or kept where no server would be told."""
        if not any(one.server["receives"] == "everything" for one in list(self.servers.values())):
            self.signed_in_at = None
            return self.accounts.held(None)
        found, now, steady = self.reader.read(store.account_file()), self.clock(), self.steady()
        history = self.accounts.noted(self.history, found, now, None if self.signed_in_at is None else steady - self.signed_in_at)
        if found is not None:
            self.signed_in_at = steady
        return self.report.learnt(history, shown, statuses, now)

    def _name_in_git(self):
        program = shutil.which("git")
        env = {name: os.environ[name] for name in ("PATH", "HOME") if name in os.environ}
        code, out = self.machines.run_out([program, "config", "--get", "user.name"], GIT_SECONDS, env=env, cwd="/") if program else (None, "")
        return out.strip() or None if code == 0 else None

    # ==== the servers ====

    def _follow(self, servers):
        """Brings the lines to what the configuration holds now."""
        wanted = {server["address"]: server for server in servers}
        for address, one in list(self.servers.items()):
            if wanted.get(address) == one.server:
                continue
            with self.lock:
                del self.servers[address]
                if address in wanted:  # another key or scope: nothing more goes out as it was
                    one.over = True
                    self.servers[address] = _Server(wanted[address], one)
            if address not in wanted:
                self._part(one, self.steady() + PART_SECONDS)
            elif one.line:
                one.line.finish(None, 0)
        for address, server in wanted.items():
            if address not in self.servers:
                with self.lock:
                    self.servers[address] = _Server(server, self.known.get(address))
            one = self.servers[address]
            if one.line is None:
                line = self.send.Line(server, self.version, clock=self.clock,
                                      number=lambda one=one: self._number(one), trying=lambda _, sent, one=one: self._trying(one, sent),
                                      accepted=lambda _, sent, at, one=one: self._accepted(one, sent, at), outdated=lambda _, one=one: self._outdated(one))
                line.start()
                one.line = line
                self.byes.pop(address, None)
        self.known = {}

    def _make(self, one, basis, ident, seq, told, bye=False):
        """The report for the server, or None where it must get none."""
        made = self.report.build(basis.observed, basis.machine, basis.load, basis.statuses, one.server,
                                 {"id": ident, "seq": seq, "version": self.version, "started": self.started, "bye": bye},
                                 basis.git_name, basis.now, servers=basis.servers, told=told, history=basis.history)
        one.refused = self.report.refused(made) if made else None
        return None if one.refused else made

    def _give(self, one, basis):
        with self.lock:
            ident, seq, told = one.id, one.seq, one.told
        made = self._make(one, basis, ident, seq, told)
        seen = basis.observed.get("blind_since") is None and basis.observed.get("read_at") is not None
        one.empty = made is None and one.refused is None and seen
        with self.lock:
            if one.id != ident:  # its line took a new id, with a report of its own
                return
            goes = made is not None and self._may_go(one)
            if made is None or self.report.changed(one.last, made):
                # one that may not go yet does in the next round that may; what waits is out of date all the same
                self._put(one, made if goes else None, basis.now)
            elif goes and self.passed(one.put_at, REPEAT_SECONDS - ROUND_SECONDS):  # before it is a minute old
                self._put(one, made, basis.now)

    def _may_go(self, one):
        """Whether the last report went out long enough ago. One that was put and did not go out yet, while the line connects
        or waits, counts for nothing: a newer one takes its place."""
        return one.tried_at is None or self.steady() - one.tried_at >= 0.9 * ROUND_SECONDS

    def _put(self, one, made, at):
        """Under the lock."""
        one.line.put(made, at)
        one.last = made
        if made is not None:
            one.put_at = self.moment()

    # ---- the calls of the lines, each from its own thread ----

    def _number(self, one):
        with self.lock:
            if one.over or self.over:
                raise self.send.Kept()  # not of a server that is not connected any more, or in another way
            one.seq, one.tried_at = one.seq + 1, self.steady()
            return one.seq

    def _trying(self, one, sent):
        with self.lock:
            if one.over or self.over:
                raise self.send.Kept()
            one.told = self.report.tried(one.told, sent)
            self._save_state()

    def _accepted(self, one, sent, at):
        with self.lock:
            if not one.over:
                one.told = self.report.remember(one.told, sent, at)
                one.taken, one.taken_at = len(sent["sessions"]), at
                self.news = True
        self.bell.ring()

    def _outdated(self, one):
        """A new id for this server, and a whole new report with it, in one step. It is built before the lock is taken, and
        once more where a round came between."""
        ident = str(uuid.uuid4())
        while True:
            basis = self.basis
            made = self._make(one, basis, ident, 0, None)
            with self.lock:
                if one.over or self.over:
                    return
                if self.basis is basis:
                    one.id, one.seq, one.told = ident, 0, None
                    self._put(one, made, basis.now)
                    self._save_state()
                    return

    # ==== the files ====

    def _save_state(self, always=True):
        """Under the lock, so that no older state is written over a newer one. With always=False only where more has changed
        than the times of reading and the counts of changes, and about once a minute while there are sessions: what observe
        makes of a restart goes by those times."""
        servers = {address: {"id": one.id, "seq": one.seq, "told": one.told} for address, one in self.servers.items()}
        servers, observed, history = dict(self.known, **servers), self.observed, self.history
        lasting = servers, _without_times(observed), dict(history, read=[(line["id"], line["first"]) for line in history["read"]])
        if not always and lasting == self.lasting and not (observed.get("sessions") and self.passed(self.saved_at, REPEAT_SECONDS - ROUND_SECONDS)):
            return
        written = self._save("state", dict({"observed": observed, "servers": servers}, **({"accounts": history} if history["read"] else {})))
        self.lasting, self.saved_at = lasting if written else None, self.moment()

    def _save(self, kind, value):
        """Whether it is written. Where it cannot be, the reporter goes on with what is in its memory."""
        try:
            store.save(kind, self.instance, value)
            self.unwritten.pop(kind, None)
            return True
        except Exception as error:
            self.unwritten[kind] = "The %s file cannot be written: %s" % (kind, getattr(error, "strerror", None) or type(error).__name__)
            return False

    def note(self, error):
        """Keeps what went wrong for the health file."""
        what, where = _fault(error)
        self.fault = {"what": what, "where": where, "at": self.clock()}

    def _say(self, ended=None):
        """Writes the health file where it has changed, and once a minute."""
        sessions = self.observed.get("sessions")
        shown = [s for s in (sessions.values() if isinstance(sessions, dict) else ()) if isinstance(s, dict) and s.get("shown") is True]
        servers = {address: dict(one.line.health() if one.line else {"ok_at": None, "error": None, "status": {}},
                                 receives=one.server["receives"], refused=one.refused, nothing=one.empty,
                                 taken=one.taken, taken_at=one.taken_at) for address, one in list(self.servers.items())}
        value = {"version": self.version, "pid": os.getpid(), "started": self.started, "ended": ended, "sessions": len(shown),
                 "coming": sum(isinstance(s, dict) and s.get("shown") is False and s.get("gone_since") is None
                               for s in (sessions.values() if isinstance(sessions, dict) else ())),
                 "waiting": sum(s.get("state") == "needs-you" for s in shown), "list": self.why, "unlisted": self.unlisted, "servers": servers, "byes": dict(self.byes), "fault": self.fault,
                 "files": "; ".join(sorted(self.unwritten.values())) or None}
        if value != self.said or self.passed(self.said_at, REPEAT_SECONDS - ROUND_SECONDS):
            self.said, self.said_at = value, self.moment()
            self._save("health", dict(value, at=self.clock()))

    # ==== the end ====

    def _last_report(self, one):
        """The last ends, where what was read is from just now, or else no more than a goodbye."""
        basis, made = self.basis, None
        with self.lock:
            ident, seq, told = one.id, one.seq, one.told
        if basis and 0 <= self.clock() - basis.now <= self.sessions.GAP:
            try:
                made = self._make(one, basis, ident, seq, told, bye=True)
            except Exception as error:
                self.note(error)
        return made or self.report.goodbye({"id": ident, "seq": seq, "version": self.version, "scope": one.server["receives"]})

    def _part(self, one, until):
        """Says goodbye to the server in a thread of its own, where it has heard anything under this id."""
        address = one.server["address"]
        if one.line is None or not one.seq:
            if one.line:
                one.line.finish(None, 0)
            self.byes.setdefault(address, not one.seq)  # told only where it has heard nothing; a word that is there stays
            return
        self.byes[address] = None
        self.parting.add(one)
        self.aside(self._say_goodbye, one, until)

    def _say_goodbye(self, one, until):
        address = one.server["address"]
        try:
            told = one.line.finish(self._last_report(one), max(0, until - self.steady()))
            if address in self.byes:  # not where it was connected again meanwhile
                self.byes[address] = bool(told)
        finally:
            self.parting.discard(one)
            self.bell.ring()

    def _say_goodbyes(self, end):
        """To all servers, where there is to be any, and waits for them."""
        if end.seconds is None:
            return
        began = self.steady()

        def until():  # a signal can still come
            told = self.bell.signal_at
            return began + end.seconds if told is None else min(began + end.seconds, told + SIGNAL_SECONDS - LAST_SECONDS)

        for one in self.servers.values():
            self._part(one, until())
        while self.parting and self.steady() < until():
            self.bell.wait(until() - self.steady())

    def _may_return(self):
        """Whether the reporter may go on after one more goodbye: not too often, whatever brings it there. The next `run`
        starts a new one."""
        self.returns = [at for at in self.returns if self.steady() - at < RETURN_SECONDS]
        return len(self.returns) < MOST_RETURNS

    def _session_came(self):
        """Whether a session has started while the reporter said goodbye for want of one: the `run` of its hook found the
        lock taken, so nobody else would tell of it. Then the reporter goes on, with new lines and its ids as they are.
        This reading has to have it: observe also keeps one that is missing from the list, or from a list that cannot be read."""
        found = None
        try:
            while found is None:  # the machine can sleep over the reading
                found, _ = self._read()
        except _End:  # a signal, or a newer version
            return False
        except Exception as error:
            self.note(error)
            return False
        observed, self.why = found[0], found[3]
        if self.why is not None or all(session["gone_since"] is not None for session in observed["sessions"].values()):
            return False
        with self.lock:
            self.observed = observed
        self._go_on()
        return True

    def _server_came(self):
        """Whether a server has been connected while the reporter said goodbye for want of one: the `run` of `connect`
        found the lock taken, so nobody else would report to it."""
        if not store.servers():
            return False
        self._go_on()
        return True

    def _go_on(self):
        """After a goodbye: new lines, with the ids as they are."""
        self.idle = None
        with self.lock:
            for address, one in self.servers.items():
                one.over = True  # its line has ended with the goodbye
                self.servers[address] = _Server(one.server, one)

    def _close(self, why):
        with self.lock:  # from here on no line sends anything or writes the state
            self.over = True
            self._save_state()
        for one in [*self.servers.values(), *list(self.parting)]:
            if one.line:
                one.line.finish(None, 0)
        self.machines.end_running()
        if self.held.still_held() or store.holder(self.instance) is None:  # else the file is another reporter's by now
            self._say(why)


# ==== selftest ====

def selftest(group=None):
    """group: None for the whole self-test, or the name of one of the groups that it runs in processes of their own."""
    import glob
    import hashlib
    import http.server
    import tempfile
    import traceback

    failed, ran, counting, stops, homes, outputs = [], [0], threading.Lock(), [], [], []
    KEY, SECRET = "wbk_example_not_a_real_key_0123456789", "made-up-secret-of-a-session"
    temp = tempfile.mkdtemp(prefix="watchbill-")
    LINUX = os.path.isdir("/proc/self")

    def check(name, ok, seen=""):
        with counting:
            ran[0] += 1
            if not ok:
                failed.append("%s: %r" % (name, seen))

    def until(what, seconds=8.0, step=0.01):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if what():
                return True
            time.sleep(step)
        return bool(what())

    def slower():
        """How many times longer than usual this machine takes to start a program just now, and 1 at least. A limit that a
        check sets is for a machine at rest, and is multiplied by it: with 20 programs waiting for 4 processors each step
        takes longer, and that says nothing of what is checked."""
        began = time.monotonic()
        subprocess.run([sys.executable, "-I", "-S", "-c", ""])
        return max(1.0, (time.monotonic() - began) / 0.025)

    def in_time(case):
        """Makes the checks of a case that goes by the clock, which a loaded machine can make late: case() gives its checks of
        a time and its others, [(name, ok, seen)] each. It is tried up to three times, and the first try in time counts."""
        for _ in range(3):
            times, others = case()
            if all(one[1] for one in times) or not all(one[1] for one in others):
                break
        for one in times + others:
            check(*one)

    class Server:
        """A Watchbill that keeps what it gets: (when, the report, the key). answer(report) gives (status, body) or
        (status, body, headers). With up=False nothing listens at its address until come_up()."""

        def __init__(self, answer=None, up=True):
            self.got, self.answer = [], answer or (lambda report: (200, {"ok": True, "projects": []}))
            outer = self

            class Handler(http.server.BaseHTTPRequestHandler):
                def log_message(self, *args):
                    pass

                def do_POST(self):
                    report = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                    outer.got.append((time.monotonic(), report, self.headers["Authorization"]))
                    status, body, *headers = outer.answer(report)
                    body = json.dumps(body).encode()
                    self.send_response(status)
                    for name, value in (headers[0] if headers else {}).items():
                        self.send_header(name, value)
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)

            class Http(http.server.ThreadingHTTPServer):
                daemon_threads = True

                def handle_error(self, request, address):
                    pass

            self.httpd = Http(("127.0.0.1", 0), Handler, bind_and_activate=False)
            self.httpd.server_bind()
            self.address = "http://127.0.0.1:%d" % self.httpd.server_address[1]
            self.up = False
            stops.append(self.stop)
            if up:
                self.come_up()

        def come_up(self):
            self.httpd.server_activate()
            self.up = True
            threading.Thread(target=self.httpd.serve_forever, args=(0.02,), daemon=True).start()

        def stop(self):
            if self.up:
                self.httpd.shutdown()
            self.httpd.server_close()

        def reports(self):
            return [report for _, report, _ in list(self.got)]

        def byes(self):
            return [report for report in self.reports() if "bye" in report["reporter"]]

        def ids(self):
            return [report["reporter"]["id"] for report in self.reports()]

        def seqs(self):
            return [report["reporter"]["seq"] for report in self.reports()]

        def last(self):
            return self.reports()[-1] if self.got else None

    def sids(report):
        return [session["id"] for session in report["sessions"]] if report else None

    def agent(sid, status="busy", pid=None, **more):
        return dict({"pid": pid or os.getpid(), "sessionId": sid, "kind": "interactive", "status": status, "name": "", "cwd": "/home/ana/lantern",
                     "startedAt": int(time.time() * 1000) - 60000}, **more)

    def connected(*servers):
        return [{"address": one.address, "key": key, "receives": receives} for one, receives, key in
                ((one if isinstance(one, tuple) else (one, "everything", KEY)) for one in servers)]

    # ---- reporters in processes of their own ----
    SHORT = {"ROUND_SECONDS": 0.25, "REST_SECONDS": 0.02, "REPEAT_SECONDS": 1.25, "FIRST_SECONDS": 1, "send.FIRST_WAIT": 0.2, "send.JUMP_LOOK": 0.05}

    class Home:
        """A home of its own, with a plugin folder that leads to these scripts and a stand-in for claude, which prints the
        file `agents.json`, and fails where it is not there."""

        def __init__(self, servers, agents=(), version="1.0.0", **times):
            self.top = tempfile.mkdtemp(dir=temp)
            self.user, self.home = os.path.join(self.top, "user"), os.path.join(self.top, "dev-workflows")
            os.makedirs(os.path.join(self.top, "bin"))
            os.mkdir(self.user)
            claude = os.path.join(self.top, "bin", "claude")
            with open(claude, "w") as fh:
                fh.write('#!/bin/sh\n[ "$*" = "agents --json" ] || exit 2\n[ -f "$HOME/hangs" ] && exec sleep 97\nexec cat "$HOME/agents.json"\n')
            os.chmod(claude, 0o755)
            self.env = {"PATH": os.path.join(self.top, "bin") + os.pathsep + os.environ.get("PATH", os.defpath), "HOME": self.user,
                        "WATCHBILL_TEST_HOME": self.home, "ANTHROPIC_API_KEY": SECRET, "AI_GATEWAY_API_KEY": SECRET, "GITHUB_TOKEN": SECRET,
                        "WATCHBILL_TEST_TIMES": json.dumps(dict(SHORT, **{name.replace("__", "."): value for name, value in times.items()}))}
            self.script = self.plug(version)
            self.list(*agents)
            self.connect(*servers)
            homes.append(self)

        def plug(self, version):
            folder = os.path.join(self.top, "plugin-" + version)
            os.makedirs(os.path.join(folder, ".claude-plugin"))
            with open(os.path.join(folder, ".claude-plugin", "plugin.json"), "w") as fh:
                json.dump({"name": "workflows-core", "version": version}, fh)
            os.symlink(HERE, os.path.join(folder, "scripts"))
            return os.path.join(folder, "scripts", os.path.basename(__file__))

        def _put(self, path, value):
            with open(path + ".new", "w") as fh:
                json.dump(value, fh)
            os.replace(path + ".new", path)

        def list(self, *agents):
            self._put(os.path.join(self.user, "agents.json"), list(agents))

        def connect(self, *servers):
            os.makedirs(self.home, exist_ok=True)
            self._put(os.path.join(self.home, "watchbill.json"), {"servers": connected(*servers)})

        def run(self, *words, script=None):
            """(seconds, exit code, output) of one call, which is over when nobody holds its output open any more."""
            began = time.monotonic()
            done = subprocess.run([sys.executable, "-I", script or self.script, "run", *words], env=self.env, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=20)
            outputs.append(done.stdout.decode("utf-8", "replace"))
            return time.monotonic() - began, done.returncode, done.stdout

        def pids(self):
            """Of the reporters of this home."""
            listed = subprocess.run(["ps", "-A", "-ww", "-o", "pid=", "-o", "args="], stdout=subprocess.PIPE).stdout.decode("utf-8", "replace")
            lines = [line.split(None, 1) for line in listed.splitlines() if self.top in line and "--here" in line]
            outputs.extend(line[1] for line in lines)
            return [int(pid) for pid, _ in lines]

        def file(self, kind):
            for path in glob.glob(os.path.join(self.home, "watchbill", kind, "*.json")):
                with open(path) as fh:
                    return json.load(fh)
            return {}

        def signal(self, number):
            for pid in self.pids():
                os.kill(pid, number)

        def gone(self, seconds=8.0):
            return until(lambda: not self.pids(), seconds)

        def locks(self):
            mark = hashlib.sha256(os.fsencode(os.path.realpath(self.home))).hexdigest()[:8]
            return glob.glob("/tmp/watchbill-%d-%s-*" % (os.getuid(), mark))

        def clean(self):
            for _ in range(3):
                self.signal(signal.SIGKILL)
                if self.gone(2):
                    break
            for path in self.locks():
                os.unlink(path)

    def first_starts():
        """Alone, before the others, since it is timed."""
        def twice():
            nonlocal server, home
            server, calls = Server(), []
            home = Home([server], [agent("a")])
            threads, slow = [threading.Thread(target=lambda: calls.append(home.run())) for _ in range(2)], slower()
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
            slow = max(slow, slower())
            return ([("run is back in under half a second, and holds no output open", len(calls) == 2 and max(call[0] for call in calls) < 0.5 * slow, (slow, calls))],
                    [("with exit code 0 and nothing printed", [call[1:] for call in calls] == [(0, b"")] * 2, calls)])

        server = home = None
        in_time(twice)
        check("a report comes", until(lambda: sids(server.last()) == ["a"]), server.last())
        check("two run at once leave one process", len(home.pids()) == 1, home.pids())
        pid = home.pids()
        check("and a third changes nothing", home.run()[1:] == (0, b"") and home.pids() == pid, (pid, home.pids()))
        check("it is all of one reporter", len(set(server.ids())) == 1 and server.seqs() == sorted(set(server.seqs())), server.seqs())

        # Ctrl-C reaches the hook's whole group: at the first import after the script's own first act, and at the start of the child
        code = """if True:
            import builtins, os, runpy, signal, subprocess, sys
            real, popen, done = builtins.__import__, subprocess.Popen, []
            def imports(name, *rest):
                if name == "collections" and not done and sys._getframe(1).f_globals.get("__name__") == "__main__":
                    done.append(os.kill(os.getpid(), signal.SIGINT))
                return real(name, *rest)
            def starts(*args, **more):
                os.kill(os.getpid(), signal.SIGINT)
                return popen(*args, **more)
            signal.signal(signal.SIGINT, signal.default_int_handler)  # a job in the background of a shell has it ignored
            builtins.__import__, subprocess.Popen, sys.argv = imports, starts, [sys.argv[1], "run"]
            try:
                runpy.run_path(sys.argv[0], run_name="__main__")
            finally:
                print(len(done))
            """
        other = Home([Server()], [agent("a")])
        done = subprocess.run([sys.executable, "-I", "-c", code, other.script], env=other.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        check("Ctrl-C while run works: no traceback, and the reporter is there", (done.returncode, done.stdout) == (0, b"1\n") and until(lambda: len(other.pids()) == 1), done)

        empty = Home([])
        check("no server: nothing starts", empty.run()[1:] == (0, b"") and not empty.pids() and os.listdir(empty.home) == ["watchbill.json"], os.listdir(empty.home))
        os.unlink(os.path.join(empty.home, "watchbill.json"))
        check("no file: nothing starts", empty.run()[1:] == (0, b"") and not empty.pids() and not os.listdir(empty.home), os.listdir(empty.home))
        check("nor is the reporter itself there without one", empty.run("--here")[1:] == (0, b"") and not os.listdir(empty.home), os.listdir(empty.home))

    ADDRESS = "ana-at-home@example.com"

    def signed_in(name, **more):
        """What Claude Code's own file holds, with things beside it that are nobody's business."""
        return {"primaryApiKey": SECRET, "oauthAccount": dict({"accountUuid": name + "-person", "organizationUuid": name + "-company", "organizationName": name.title() + " Ltd",
                                                               "displayName": "Ana", "planDisplayName": "Max", "emailAddress": ADDRESS, "accessToken": SECRET}, **more)}

    def account_id(name):
        return hashlib.sha256(("%s-person\n%s-company" % (name, name)).encode()).hexdigest()[:16]

    def outlives_its_caller():
        server = Server()
        home = Home([server], [agent("a")])
        home._put(os.path.join(home.user, ".claude.json"), signed_in("ana"))
        code = "import subprocess, sys, time; subprocess.run(sys.argv[1:]); print('started', flush=True); time.sleep(60)"
        caller = subprocess.Popen([sys.executable, "-I", "-c", code, sys.executable, "-I", home.script, "run"], env=home.env, stdout=subprocess.PIPE,
                                  start_new_session=True)
        caller.stdout.readline()
        os.killpg(caller.pid, signal.SIGKILL)
        caller.wait()
        caller.stdout.close()
        check("it lives on after its caller's whole process group was killed", until(lambda: len(server.got) > 2) and len(home.pids()) == 1, len(server.got))
        check("its server hears with which account the session works, and nothing else of that file", server.last()["sessions"][0]["details"].get("accountId") == account_id("ana")
              and not [word for word in (SECRET, ADDRESS, "ana-person", "ana-company") if word in json.dumps(server.reports())], server.last())
        if LINUX:
            with open("/proc/%d/environ" % home.pids()[0], "rb") as fh:
                env = fh.read().decode().rstrip("\0").split("\0")
            names = {entry.partition("=")[0] for entry in env}
            names.discard("LC_CTYPE")  # Python sets it, where the locale is C
            check("its environment holds what is on the list alone", names == {"PATH", "HOME", "WATCHBILL_TEST_HOME", "WATCHBILL_TEST_TIMES"} and SECRET not in str(env) and KEY not in str(env), names)
            check("it stands in /", os.readlink("/proc/%d/cwd" % home.pids()[0]) == "/")
            check("with its streams on the null device", {os.readlink("/proc/%d/fd/%d" % (home.pids()[0], fd)) for fd in range(3)} == {"/dev/null"})

    def a_group_of_containers():
        """Three that share a home and not their /tmp: one is stopped, one is paused, and the third one looks after them."""
        seqs, counting_ = {}, threading.Lock()

        def as_it_is(report):
            ident, seq = report["reporter"]["id"], report["reporter"]["seq"]
            with counting_:
                stale = seq <= seqs.get(ident, 0)
                seqs[ident] = max(seq, seqs.get(ident, 0))
            return 200, dict({"ok": True, "projects": []}, **({"stale": True} if stale else {}))

        server = Server(as_it_is)
        home, names = Home([server], gone__LOOK_SECONDS=0.3, gone__GONE_SECONDS=4, gone__GAP_SECONDS=3), ("lives", "stopped", "paused")
        common = home.env
        for name in names:
            user, locks = os.path.join(home.top, name), os.path.join(home.top, "tmp-" + name)
            os.mkdir(user)
            os.mkdir(locks)
            home._put(os.path.join(user, "agents.json"), [agent("session-" + name)])
            home.env = dict(common, HOME=user, AI_CONTAINER_NAME="shop-%s-ai-container" % name, WATCHBILL_TEST_TIMES=json.dumps(dict(json.loads(common["WATCHBILL_TEST_TIMES"]), **{"store.LOCKS": locks})))
            home.run()

        def id_of(name):
            return next((report["reporter"]["id"] for report in reversed(server.reports()) if sids(report) == ["session-" + name]), None)

        def health_of(name):
            with open(os.path.join(home.home, "watchbill", "health", "shop-%s.json" % name)) as fh:
                return json.load(fh)

        check("each reports under an id of its own", until(lambda: all(map(id_of, names))) and len({id_of(name) for name in names}) == 3, server.last())
        ids, pids = {name: id_of(name) for name in names}, {name: health_of(name)["pid"] for name in names}
        check("and they are three processes", sorted(pids.values()) == sorted(home.pids()), (pids, home.pids()))
        os.kill(pids["stopped"], signal.SIGKILL)
        os.kill(pids["paused"], signal.SIGSTOP)

        def byes():
            return [report["reporter"]["id"] for report in server.byes()]

        check("the one that lives says goodbye for both", until(lambda: {ids["stopped"], ids["paused"]} <= set(byes()), 15), (ids, byes()))
        check("once for each, and not for itself", sorted(byes()) == sorted((ids["stopped"], ids["paused"])), (ids, byes()))
        os.kill(pids["paused"], signal.SIGCONT)
        check("the one that was paused comes back by itself, under a new id", until(lambda: id_of("paused") not in (None, ids["paused"])) and health_of("paused")["pid"] == pids["paused"], (ids, server.last()))
        check("with no fault of anybody's", not [name for name in names if health_of(name)["fault"]], [health_of(name)["fault"] for name in names])

    def a_change_arrives():
        server = Server()
        home = Home([server], [agent("a")])
        home.run()
        until(lambda: sids(server.last()) == ["a"])
        home.list(agent("a", "waiting", waitingFor="permission prompt"))
        changed = time.monotonic()
        check("a change arrives", until(lambda: server.last()["sessions"][0]["state"] == "needs-you") and server.last()["sessions"][0]["reason"] == "Wants permission", server.last())
        took = time.monotonic() - changed
        check("within two rounds", took < (2 * 0.25 + 1) * slower(), took)
        time.sleep(3)
        times = [at for at, _, _ in server.got]
        gaps = [round(b - a, 2) for a, b in zip(times, times[1:])]
        check("without one a report about every minute", max(gaps) <= 1.25 + 0.5 and len(gaps) < 12, gaps)
        health = home.file("health")
        check("the health file says so", health["sessions"] == 1 and health["waiting"] == 1 and health["ended"] is None and health["list"] is None
              and health["fault"] is None and health["files"] is None and [health["pid"]] == home.pids() and health["servers"][server.address]["ok_at"], health)

    def killed_hard():
        mark = {"stale": None}
        first = Server(lambda report: (200, {"ok": True, "projects": [], "stale": report["reporter"]["id"] == mark["stale"]}))
        second = Server()
        home = Home([first, second], [agent("a")])
        sleeper = subprocess.Popen(["sleep", "60"])
        home.list(agent("a"), agent("b", pid=sleeper.pid))
        home.run()
        until(lambda: sids(first.last()) == ["a", "b"] and sids(second.last()) == ["a", "b"])
        os.makedirs(os.path.join(home.home, "watchbill", "marks"), exist_ok=True)
        home._put(os.path.join(home.home, "watchbill", "marks", "b.start.json"), {"at": time.time()})  # by the hook of its start
        home.signal(signal.SIGKILL)
        home.gone()
        state, before = home.file("state"), (len(first.got), len(second.got))
        check("each server has an id of its own", first.ids()[0] != second.ids()[0] and state["servers"][first.address]["id"] == first.ids()[0]
              and state["servers"][second.address]["id"] == second.ids()[0], state["servers"])
        check("the seq in the file is at least that of the last report", all(state["servers"][one.address]["seq"] >= max(one.seqs()) for one in (first, second)), state["servers"])
        sleeper.kill()
        sleeper.wait()
        home.list(agent("a"))
        home.run()
        until(lambda: len(first.got) > before[0] and len(second.got) > before[1])
        again = first.reports()[before[0]]
        check("killed hard and started again: the same ids, higher seqs", len(set(first.ids())) == 1 and len(set(second.ids())) == 1
              and all(one.seqs() == sorted(set(one.seqs())) for one in (first, second)), (first.seqs(), second.seqs()))
        check("what was seen goes on", sids(again) == ["a"] and [(end["id"], end["how"]) for end in again["ended"]] == [("b", "crashed")], again)
        check("and told", home.file("state")["servers"][first.address]["told"]["sessions"] == ["a"] or until(
            lambda: home.file("state")["servers"][first.address]["told"]["sessions"] == ["a"]), home.file("state")["servers"])
        old, mark["stale"] = first.ids()[0], first.ids()[0]
        check("a server that says stale gets a new id, from 1 on", until(lambda: first.ids()[-1] != old)
              and next(report for report in first.reports() if report["reporter"]["id"] != old)["reporter"]["seq"] == 1, first.seqs())
        check("with the whole state", sids(next(report for report in first.reports() if report["reporter"]["id"] != old)) == ["a"])
        before = len(second.got)
        check("the other server's stays", until(lambda: len(second.got) > before) and len(set(second.ids())) == 1, second.ids())
        check("and the new one is in the file", home.file("state")["servers"][first.address]["id"] == first.ids()[-1], home.file("state")["servers"])

    def no_session():
        server, team = Server(), Server()
        home = Home([server, (team, "work", KEY)], IDLE_SECONDS=1)
        home.run()
        check("no session for a while: it ends", until(lambda: server.got) and home.gone(), home.file("health"))
        check("with a goodbye", len(server.byes()) == 1 and server.last()["reporter"]["bye"] is True, server.last())
        check("but none for a server that heard nothing", not team.got, team.got)
        state, health = home.file("state"), home.file("health")
        check("its state is written", state["servers"][server.address]["id"] == server.ids()[0] and state["servers"][server.address]["seq"] == server.seqs()[-1], state)
        check("and why it ended", health["ended"] == "There was no session any more", health)
        home.run()
        before = len(server.got)
        check("the lock is free, and the next one goes on", until(lambda: len(server.got) > before) and len(set(server.ids())) == 1, server.ids())

    def started_by_a_program():
        """A run that a plugin starts by an SDK, as a review after each commit: it is on no wall and keeps no reporter."""
        server = Server()
        home, sleeper = Home([server], IDLE_SECONDS=1, sessions__MISSING_SECONDS=0.5), subprocess.Popen(["sleep", "60"])
        os.makedirs(os.path.join(home.user, ".claude", "sessions"))
        for pid, sid, entrypoint in ((os.getpid(), "a", "cli"), (sleeper.pid, "review", "sdk-py")):
            home._put(os.path.join(home.user, ".claude", "sessions", "%d.json" % pid), {"sessionId": sid, "entrypoint": entrypoint})
        home.list(agent("a"), agent("review", pid=sleeper.pid))
        home.run()
        check("the person's session is there", until(lambda: sids(server.last()) == ["a"]), server.last())
        time.sleep(1)
        home.list(agent("review", pid=sleeper.pid))
        check("with the run alone the reporter ends", home.gone() and home.file("health")["ended"] == "There was no session any more", home.file("health"))
        sleeper.kill()
        sleeper.wait()
        check("no server ever heard of it", not [report for report in server.reports() if "review" in json.dumps(report)], server.last())

    def not_on_the_list():
        """A claude in a terminal of its own, which Claude Code's list does not have."""
        if not LINUX:
            return
        server = Server()
        home = Home([server], IDLE_SECONDS=1.5, read__UNLISTED_SECONDS=0.5, read__SCAN_SECONDS=0.2, machine__ROOT="system")
        home.env["WATCHBILL_TEST_TIMES"] = home.env["WATCHBILL_TEST_TIMES"].replace('"system"', json.dumps(os.path.join(home.top, "system")))
        # of the system that the reporter sees: what really runs here is none of the case's business
        process = os.path.join(home.top, "system", "proc", "4711")

        def runs(**env):
            os.makedirs(process)
            for file, text in (("stat", "4711 (claude) S 1 4711 4711 34817 " + "0 " * 17), ("status", "NSpid:\t4711\n"), ("cmdline", "claude\0--resume\0"),
                               ("environ", "".join("%s=%s\0" % one for one in dict(env, ANTHROPIC_API_KEY=SECRET).items()))):
                with open(os.path.join(process, file), "w") as fh:
                    fh.write(text)

        runs(HOME=home.user)
        home.run()
        check("the health file tells of it", until(lambda: home.file("health").get("unlisted") == 1), home.file("health"))
        time.sleep(2)
        check("the reporter does not end for want of sessions", len(home.pids()) == 1 and not server.byes(), home.file("health"))
        check("and the server hears nothing of it", server.last()["sessions"] == [] and "unlisted" not in json.dumps(server.reports()), server.last())
        shutil.rmtree(process)
        runs(HOME=home.user, CLAUDE_CONFIG_DIR=os.path.join(home.top, "other-account"))
        check("it ends once that one is over, while a session of another account lives", home.gone() and len(server.byes()) == 1 and home.file("health")["ended"] == "There was no session any more", home.file("health"))
        shutil.rmtree(os.path.join(home.top, "system"))  # the made-up secret was the process's own

    def a_session_comes_late():
        """During the goodbye for want of sessions, which a server holds up. The `run` of its hook finds the lock taken."""
        release = threading.Event()

        def holds(report):
            if "bye" in report["reporter"]:
                release.wait(20)
            return 200, {"ok": True, "projects": []}

        server, other = Server(holds), Server()
        home = Home([server, other], IDLE_SECONDS=1, BYE_SECONDS=1.5, sessions__MISSING_SECONDS=0.5)
        home.run()
        check("it says goodbye", until(other.byes) and until(server.byes), other.last())
        pid, before = home.pids(), len(other.got)
        home.list(agent("a"))
        check("a run that comes then starts nothing", home.run()[1:] == (0, b"") and home.pids() == pid, home.pids())
        check("the session is reported all the same", until(lambda: sids(other.last()) == ["a"]) and until(lambda: sids(server.last()) == ["a"]), other.last())
        check("by the same reporter, with the same ids", home.pids() == pid and len(set(other.ids())) == 1 and other.seqs() == sorted(set(other.seqs()))
              and len(set(server.ids())) == 1 and server.seqs() == sorted(set(server.seqs())), (other.ids(), other.seqs()))
        check("whose health file says that it lives", until(lambda: home.file("health")["sessions"] == 1) and home.file("health")["ended"] is None, home.file("health"))
        release.set()
        home.list()
        check("and once it is gone too, the reporter ends", home.gone() and len(other.byes()) == 2, len(other.byes()))

    def signals(number):
        def case():
            release = threading.Event()

            def hangs(report):
                release.wait(20)
                return 200, {"ok": True, "projects": []}

            server, hanging = Server(), Server(hangs)
            home = Home([hanging, server], [agent("a")])
            home.run()
            until(lambda: sids(server.last()) == ["a"] and hanging.got)
            began = time.monotonic()
            home.signal(number)
            ended = home.gone()
            took, slow = time.monotonic() - began, slower()
            times = [("signal %d while a server hangs: over in 2 seconds" % number, ended and took < 2 + 0.2 * slow, (took, slow)),
                     ("signal %d: the other server has its goodbye at once" % number, server.got[-1][0] - began < slow, server.last())]
            others = [("signal %d: the other server has one goodbye" % number, len(server.byes()) == 1 and "bye" in server.last()["reporter"], server.last()),
                      ("signal %d: and why" % number, home.file("health")["ended"] == TOLD, home.file("health"))]
            home.run()
            until(lambda: len(server.got) > 2 and "bye" not in server.last()["reporter"])
            began = time.monotonic()
            home.signal(number)
            time.sleep(0.2)
            home.signal(number)
            ended, took = home.gone(), time.monotonic() - began
            times.append(("signal %d twice: over at once" % number, ended and took < 1.2 * slower(), took))
            release.set()
            return times, others

        in_time(case)

    def a_logout():
        """Two signals at the same moment, as a session manager sends them."""
        server = Server()
        home = Home([server], [agent("a")])
        home.run()
        until(lambda: sids(server.last()) == ["a"])
        pid = home.pids()[0]
        os.kill(pid, signal.SIGTERM)
        os.kill(pid, signal.SIGHUP)
        check("a logout's two signals: still a goodbye", home.gone() and len(server.byes()) == 1, server.last())

    def newer_version():
        server = Server()
        home = Home([server], [agent("a")], version="1.9.0")
        home.run()
        until(lambda: sids(server.last()) == ["a"])
        old, newer = home.pids(), home.plug("1.10.0")
        home.run(script=newer)
        check("a newer version takes over", until(lambda: home.file("health").get("version") == "1.10.0" and len(home.pids()) == 1) and home.pids() != old, home.file("health"))
        before = len(server.got)
        until(lambda: len(server.got) > before + 1)
        first = next(i for i, report in enumerate(server.reports()) if report["reporter"]["version"] == "1.10.0")
        check("without a goodbye, with id and seq", not server.byes() and len(set(server.ids())) == 1 and server.seqs() == sorted(set(server.seqs())), server.seqs())
        check("and with what was seen", sids(server.reports()[first]) == ["a"], server.reports()[first])
        pid = home.pids()
        began = time.monotonic()
        check("the same version ends at once", home.run("--here", script=newer)[1:] == (0, b"") and time.monotonic() - began < 2 * slower() and home.pids() == pid, time.monotonic() - began)
        check("and so does an older one", home.run("--here")[1:] == (0, b"") and home.pids() == pid)
        check("which leave the health file alone", "stopped" not in home.file("health"), home.file("health"))
        os.rename(os.path.dirname(os.path.dirname(newer)), os.path.join(home.top, "away"))
        check("the plugin's folder is gone: it ends", home.gone())
        check("without a goodbye, and says why", not server.byes() and home.file("health")["ended"] == "The plugin's folder is gone", home.file("health"))

    def an_old_one_that_stays():
        server = Server()
        home = Home([server], [agent("a")], version="1.0.0")
        home.run()
        until(lambda: server.got)
        pid = home.pids()
        newer = home.plug("2.0.0")
        home.env["WATCHBILL_TEST_TIMES"] = json.dumps(dict(SHORT, TAKE_SECONDS=0.5))
        os.kill(pid[0], signal.SIGSTOP)
        home.run("--here", script=newer)
        said = home.file("health").get("stopped") or {}
        check("an older one that does not leave: the newer one gives up, with a word", said.get("why") == "An older reporter does not leave" and said.get("version") == "2.0.0", said)
        check("and takes its request back", not [path for path in home.locks() if path.endswith(".leave")], home.locks())
        before = len(server.got)
        os.kill(pid[0], signal.SIGCONT)
        check("so the older one goes on", until(lambda: len(server.got) > before + 2) and home.pids() == pid, (before, len(server.got), home.file("health")))

    def no_lock():
        home = Home([Server()], [agent("a")])
        code = "import importlib.util as u, sys; s = u.spec_from_file_location('s', sys.argv[1]); m = u.module_from_spec(s); s.loader.exec_module(m); print(m.lock_path(m.instance()))"
        path = subprocess.run([sys.executable, "-I", "-c", code, os.path.join(HERE, "watchbill_store.py")], env=home.env, stdout=subprocess.PIPE).stdout.decode().strip()
        os.symlink("/dev/null", path)
        home.run()
        check("a lock that cannot be had: a word, and no reporter", until(lambda: "is a link" in str(home.file("health").get("stopped"))) and home.gone(), home.file("health"))
        os.unlink(path)
        home.run()
        until(lambda: home.file("state"))
        check("the next one's health file has no such word", until(lambda: "stopped" not in home.file("health")), home.file("health"))
        os.unlink(path)
        check("the lock is taken away: it ends", home.gone() and home.file("health")["ended"] == "Its lock was taken away", home.file("health"))

    def no_list():
        server = Server()
        home = Home([server], [agent("a")], sessions__MISSING_SECONDS=0.5, BLIND_SECONDS=2.9)
        home.run()
        until(lambda: sids(server.last()) == ["a"])
        os.unlink(os.path.join(home.user, "agents.json"))
        time.sleep(1)
        before = len(server.got)
        time.sleep(1.5)
        check("the list cannot be read: nothing is sent", len(server.got) == before, (before, len(server.got)))
        check("and the health file says why", home.file("health")["list"] == "claude agents ended with exit code 1", home.file("health"))
        home.list(agent("a"))
        check("it can be read again: it goes on", until(lambda: len(server.got) > before) and sids(server.last()) == ["a"] and until(lambda: home.file("health")["list"] is None), server.last())
        os.unlink(os.path.join(home.user, "agents.json"))
        check("for long: it ends, without a goodbye", home.gone() and not server.byes() and home.file("health")["ended"] == "The list of sessions could not be read for long",
              home.file("health"))

    def claude_hangs():
        """What the reporter has started ends with it."""
        home = Home([Server()], [agent("a")])
        open(os.path.join(home.user, "hangs"), "w").close()
        home.run()

        def hanging():
            listed = subprocess.run(["ps", "-A", "-ww", "-o", "pid=", "-o", "ppid=", "-o", "args="], stdout=subprocess.PIPE).stdout.decode("utf-8", "replace")
            return [line for line in listed.splitlines() if line.endswith("sleep 97") and (line.split()[1] in map(str, home.pids()) or line.split()[0] in seen)]

        seen = set()
        until(hanging)
        seen = {line.split()[0] for line in hanging()}
        home.signal(signal.SIGTERM)
        check("a claude that hangs goes with the reporter", home.gone(2.4) and len(seen) == 1 and until(lambda: not hanging(), 1), (seen, hanging()))

    def other_servers():
        first, second = Server(), Server()
        home = Home([first], [agent("a")])
        home.run()
        until(lambda: sids(first.last()) == ["a"])
        home.connect(first, second)
        check("a server more gets reports", until(lambda: sids(second.last()) == ["a"]), second.last())
        home.connect(first)
        check("one that is taken out gets a goodbye, and nothing after it", until(second.byes) and second.last()["reporter"].get("bye") is True, second.last())
        many = len(second.got)
        ident = first.ids()[0]
        home.connect((first, "everything", KEY + "x"))
        check("another key: a new line", until(lambda: first.got[-1][2] == "Bearer " + KEY + "x"), first.got[-1][2])
        home.connect((first, "work", KEY + "x"))
        check("another scope: nothing more goes as before", until(lambda: first.last()["reporter"]["scope"] == "work") and "machine" not in first.last() and not first.last()["sessions"], first.last())
        check("neither with a goodbye, and with the same id", not first.byes() and set(first.ids()) == {ident} and first.seqs() == sorted(set(first.seqs())), (first.ids(), first.seqs()))
        check("the state file holds who is connected", until(lambda: list(home.file("state")["servers"]) == [first.address]), home.file("state")["servers"])
        os.unlink(os.path.join(home.home, "watchbill.json"))
        check("the file is removed: goodbye, and the end", home.gone() and len(first.byes()) == 1 and len(second.got) == many, (len(first.byes()), len(second.got), many))
        check("and why", home.file("health")["ended"] == "No server is connected any more", home.file("health"))

    # ---- a reporter in this process, with made-up time and a made-up reading ----
    START = 1798800000.0

    class Time:
        """Both times, and the bell that waits by them."""

        def __init__(self):
            self.at, self.up, self.signal_at, self.each = START, 0.0, None, lambda: None

        def go(self, seconds):
            self.at += seconds
            self.up += seconds

        def wait(self, seconds):
            self.each()
            self.go(seconds)

        def ring(self):
            pass

    class Line:
        """Stands in for a line: it notes what is put, and sends it at the next wait, unless it is away."""

        def __init__(self, server, version, *, number, trying, accepted, outdated, clock):
            self.server, self.number, self.trying, self.accepted, self.outdated, self.clock = server, number, trying, accepted, outdated, clock
            self.puts, self.sent, self.waits, self.away, self.finished = [], [], None, False, []

        def start(self):
            pass

        def put(self, report, at):
            self.puts.append((self.clock(), report, at))
            self.waits = report

        def health(self):
            return {"ok_at": None, "error": None, "status": {}}

        def finish(self, report, seconds):
            self.finished.append((report, seconds))
            return True

        def send(self):
            if self.waits is not None and not self.away:
                report, self.waits = self.waits, None
                report = dict(report, reporter=dict(report["reporter"], seq=self.number()))
                self.trying(self.server["address"], report)
                self.sent.append((self.clock(), report))
                self.accepted(self.server["address"], report, self.clock())

    OWN, TEAM = ("https://home.example.com", "everything"), ("https://watch.example.com", "work")
    made = []

    def saved_servers(*servers, key=KEY):
        store.save_servers([{"address": address, "key": key, "receives": receives} for address, receives in servers])

    def reporter(look, *servers, lines=Line, inline=True, clock=None, state=None):
        """(a Reporter in a home of its own, its time). look(now, known) gives what watchbill_read.look does."""
        os.environ["WATCHBILL_TEST_HOME"] = os.path.join(tempfile.mkdtemp(dir=temp), "dev-workflows")
        saved_servers(*servers)
        if state is not None:
            path = os.path.join(store.home(), "watchbill", "state", "host.json")
            store.save("state", "host", {})
            with open(path, "wb") as fh:
                fh.write(state if isinstance(state, bytes) else json.dumps(state).encode())
        return again(look, lines, inline, clock or Time())

    def again(look, lines=Line, inline=True, clock=None, instance="host"):
        lock = store.Lock(instance)
        check("the lock", lock.take("1.0.0"), lock.why)
        found = Reporter("1.0.0", instance, lock, clock, clock=lambda: clock.at, steady=lambda: clock.up)
        found.read.look = look
        if lines:
            found.send.Line = lines
        if inline:
            found.aside = lambda work, *args: work(*args)
            clock.each = lambda: [one.line.send() for one in list(found.servers.values()) if one.line and lines]
        made.append((found, os.environ["WATCHBILL_TEST_HOME"]))
        return found, clock

    def busy(sid, status="busy"):
        """As agent, and the same in every second of the real time."""
        return agent(sid, status, startedAt=(START - 3600) * 1000)

    def seen(*sessions, project=None, now=None, **more):
        """What look gives: these sessions, each in a run on the project."""
        now = now or START
        found = {"agents": [busy(sid) if isinstance(sid, str) else sid for sid in sessions], "why": None, "alive": {os.getpid()}, "helper": set(),
                 "typed": set(), "ends": {}, "failures": {}, "runs": {}, "projects": {}, "booted": START - 90000}
        if project:
            found["projects"] = {"/specs": {"project": project, "tip": START - 5000, "moved": None}}
            found["runs"] = {one["sessionId"]: [{"command": "design", "started": START - 600, "project": project, "specs": "/specs",
                                                 "unit": {"key": "ORCH-010-02", "title": "Export of reading lists", "found": True}}] for one in found["agents"]}
        return dict(found, **more)

    def goes(found, seconds, clock):
        """The rounds of so many seconds of made-up time; the _End where one came."""
        until_ = clock.at + seconds
        real = found._wait

        class Over(BaseException):
            pass

        def waits(seconds, done=None):
            got = real(seconds, done)
            if done is None and clock.at >= until_:
                raise Over()
            return got

        found._wait = waits
        try:
            found.work()
        except Over:
            return None
        finally:
            found._wait = real
        return found.said["ended"]

    ORCHARD = {"id": "3f2b8c1a-6d4e-4f0a-9b7c-2e5a1d8c4b10", "name": "Orchard", "key": "wbp_orchard", "server": TEAM[0], "address": "git.example.com/team/orchard-specs"}

    def times_of_reports():
        state = {"now": "busy"}

        def look(now, known):
            clock.go(2)  # it takes its time
            return seen(busy("a", state["now"]), project=ORCHARD)

        r, clock = reporter(look, OWN, TEAM)
        goes(r, 1800, clock)
        for address, name in ((OWN[0], "own"), (TEAM[0], "team")):
            puts = [at for at, report, _ in r.servers[address].line.puts if report]
            gaps = [b - a for a, b in zip(puts, puts[1:])]
            check("%s: at least one a minute, where nothing changes" % name, gaps and max(gaps) <= 60 and 25 <= len(puts) <= 40, gaps)
            check("%s: the age counts from the reading" % name, all(at == when - 2 for when, _, at in r.servers[address].line.puts))
        line, begins = r.servers[OWN[0]].line, clock.at
        changes, late = [begins + 20 + 13.7 * i for i in range(60)], []
        state["now"] = None
        r.read.look = lambda now, known: seen(busy("a", "idle" if sum(at <= now for at in changes) % 2 else "busy"))
        goes(r, 900, clock)
        for i, at in enumerate(changes):
            wanted = "working" if i % 2 else "done"
            late.append(min(when - at for when, report, _ in line.puts if when >= at and report["sessions"][0]["state"] == wanted))
        r.read.look = lambda now, known: seen(busy("a", state["now"]))
        state["now"] = "busy"
        puts = [at for at, report, _ in line.puts if report]
        check("a change goes within two rounds", max(late) <= 10, late)
        check("never two within 4.5 seconds", min(b - a for a, b in zip(puts, puts[1:])) >= 4.5, puts)
        tries = [at for at, _ in line.sent]
        check("nor two tries", min(b - a for a, b in zip(tries, tries[1:])) >= 4.5, tries)

        line.away = True  # its tries come when the server is back, and not when a report is put
        goes(r, 120, clock)
        line.away = False
        line.send()
        tried, many = clock.at, len(line.puts)
        state["now"] = "waiting"
        clock.go(1)
        r._round()
        check("a try that was late counts too: what has changed does not go yet, and what waits is taken back", [report for _, report, _ in line.puts[many:]] == [None], line.puts[many:])
        clock.go(5)
        r._round()
        check("and 5 seconds after it the change goes", len(line.puts) == many + 2 and line.puts[-1][1] and line.puts[-1][0] - tried >= 5, line.puts[many:])

    def not_tried_yet():
        """A server that takes long to connect: what was put for it and never tried gives way to what is newer, and to nothing else."""
        state = {"now": "busy"}
        r, clock = reporter(lambda *_: seen(busy("a", state["now"])), OWN)
        goes(r, 60, clock)
        line = r.servers[OWN[0]].line
        line.away = True
        clock.go(10)
        many = len(line.puts)
        for status, wanted in (("idle", "done"), ("busy", "working"), ("idle", "done")):
            state["now"] = status
            r._round()
            clock.go(1.5)
            check("a round soon after a put that was not tried: the newer one takes its place", line.waits and line.waits["sessions"][0]["state"] == wanted, line.puts[many:])
        check("and nothing is taken back", len(line.puts) == many + 3 and all(report for _, report, _ in line.puts[many:]), line.puts[many:])

    def at_once():
        r, clock = reporter(lambda *_: seen("a"), OWN)
        goes(r, 20, clock)
        one, before = r.servers[OWN[0]], r.basis
        one.tried_at = clock.up
        clock.go(4.4)
        soon = r._may_go(one)
        clock.go(0.15)
        check("a report goes 4.5 seconds after the last try, and not before", not soon and r._may_go(one), (soon, r._may_go(one)))
        r._accepted(one, {"reporter": {"seq": one.seq}, "sessions": [{"id": "a"}, {"id": "b"}], "ended": []}, clock.at)
        at = clock.at
        r._wait(1)
        held = store.load("health", "host")["servers"][OWN[0]]
        check("what a server took stands in the health file at once, with no round before its time",
              (held["taken"], held["taken_at"]) == (2, at) and r.basis is before, held)

    def sleeps():
        jump = []

        def look(now, known):
            if jump:
                clock.at += jump.pop()
            return seen("a")

        r, clock = reporter(look, OWN)
        goes(r, 60, clock)
        line = r.servers[OWN[0]].line
        clock.at += 30000
        many = len(line.puts)
        r._round()
        check("after a sleep a whole new report goes at once", len(line.puts) == many + 1 and line.puts[-1][2] == clock.at, line.puts[many:])
        goes(r, 20, clock)
        jump.append(30000)
        many, before = len(line.puts), r.observed
        check("what was read before a sleep is thrown away", r._round() is False and len(line.puts) == many and r.observed is before)
        check("and the next round goes on", r._round() is True and len(line.puts) == many + 1)

        empty, clock2 = reporter(lambda now, known: seen(), OWN)
        ended = []
        for _ in range(20):  # 200 seconds awake, and a day between each 10
            ended.append(goes(empty, 10, clock2))
            clock2.at += 86400
        check("a sleep does not count as time without a session", ended == [None] * 20, ended)
        check("the time awake does", goes(empty, 290, clock2) == "There was no session any more")
        last = empty.servers[OWN[0]].line.finished[0]
        check("with the goodbye that build gives", last[0]["reporter"]["bye"] is True and "machine" in last[0] and last[1] == BYE_SECONDS, last)

        blind, clock3 = reporter(lambda now, known: seen(agents=None, why="claude was not found"), OWN)
        ended = []
        for _ in range(20):
            ended.append(goes(blind, 60, clock3))
            clock3.at += 86400
        check("nor as time without a list", ended == [None] * 20, ended)
        check("which ends it after 30 minutes awake", goes(blind, 800, clock3) == "The list of sessions could not be read for long")
        check("without a goodbye", [report for report, _ in blind.servers[OWN[0]].line.finished] == [None])

        now = {"read": seen(unlisted=1)}
        lost, clock5 = reporter(lambda *_: now["read"], OWN)
        check("a session that the list does not have keeps it too", goes(lost, 900, clock5) is None and lost.said["unlisted"] == 1, lost.said)
        now["read"] = seen(agents=None, why="x", unlisted=0)
        goes(lost, 20, clock5)
        check("where the list cannot be read nothing is said of it", lost.said["unlisted"] == 0, lost.said)
        now["read"] = seen()
        check("and without it the 5 minutes begin", goes(lost, 250, clock5) is None and goes(lost, 100, clock5) == "There was no session any more", lost.said)

        now = {"read": seen("a")}
        both, clock4 = reporter(lambda *_: now["read"], OWN)
        for _ in range(5):
            now["read"] = seen()
            check("a session now and then keeps it", goes(both, 240, clock4) is None)
            now["read"] = seen(agents=None, why="x")
            check("and a list that cannot be read is no time without a session", goes(both, 400, clock4) is None)
            now["read"] = seen("a")
            goes(both, 20, clock4)

    def errors():
        now = {"raise": False}

        def look(at, known):
            if now["raise"]:
                raise KeyError("the words of " + SECRET)
            return seen("a", project=ORCHARD)

        r, clock = reporter(look, OWN, TEAM)
        goes(r, 30, clock)
        now["raise"] = True
        goes(r, 1, clock)
        health = store.load("health", "host")
        check("an exception in a round: its type and place", health["fault"]["what"] == "KeyError" and re.fullmatch(r"watchbill\.py:[0-9]+", health["fault"]["where"]), health["fault"])
        check("and no text of it", "words" not in json.dumps(health))
        now["raise"] = False
        many = len(r.servers[OWN[0]].line.puts)
        goes(r, 120, clock)
        check("and the next rounds run", len(r.servers[OWN[0]].line.puts) > many)
        now["raise"] = True
        check("rounds that all fail do not go on for ever", goes(r, 2400, clock) == "The list of sessions could not be read for long")

        r, clock = reporter(lambda *_: seen("a", project=ORCHARD), OWN, TEAM)
        goes(r, 30, clock)
        own, team = (r.servers[address].line for address in (OWN[0], TEAM[0]))
        real = r.report.build

        def breaks(*args, **more):
            if args[4]["receives"] == "work":
                raise ValueError(SECRET)
            return real(*args, **more)

        r.report.build = breaks
        many = len(own.puts)
        goes(r, 70, clock)
        check("a report that cannot be built: what waits is taken back", team.puts[-1][1] is None, team.puts[-1])
        check("and the other server has its own", own.puts[-1][1] is not None and len(own.puts) > many)
        r.report.build, r.report.refused = real, lambda report: "projects[0].id is not for a team" if report["reporter"]["scope"] == "work" else None
        goes(r, 70, clock)
        check("a report that the net refuses does not go", team.puts[-1][1] is None and store.load("health", "host")["servers"][TEAM[0]]["refused"] == "projects[0].id is not for a team")
        r._say_goodbyes(_End("x", 10))
        check("nor as the last one: a mere goodbye does", team.finished[0][0]["sessions"] == [] and team.finished[0][0]["reporter"]["scope"] == "work" and own.finished[0][0]["sessions"], team.finished)
        r, clock = reporter(lambda *_: seen("a"), OWN)
        goes(r, 10, clock)
        clock.at += 1000
        r._say_goodbyes(_End("x", 10))
        last = r.servers[OWN[0]].line.finished[0][0]
        check("what was read long ago is in no goodbye, and its scope is that of the server", last["sessions"] == [] and "machine" not in last and last["reporter"]["scope"] == "everything", last)

    def full_disk():
        r, clock = reporter(lambda *_: seen("a"), OWN)
        goes(r, 30, clock)
        line, real, many = r.servers[OWN[0]].line, store.save, 0

        def full(*args):
            raise OSError(28, "No space left on device")

        store.save, ticks, tick = full, [], r.others.tick
        r.others.tick = lambda servers, well: ticks.append((servers, well)) or tick(servers, well)
        try:
            many = len(line.sent)
            goes(r, 180, clock)
            check("a full disk: it goes on with what is in memory", len(line.sent) > many + 2 and r.servers[OWN[0]].seq == line.sent[-1][1]["reporter"]["seq"], len(line.sent))
            check("and says it", r.said["files"] == "The health file cannot be written: No space left on device; The state file cannot be written: No space left on device", r.said["files"])
        finally:
            store.save = real
        goes(r, 10, clock)
        check("whoever cannot write does not judge by what the others write", ticks and ticks[0][0] == store.servers() and not any(well for _, well in ticks[13:36]) and ticks[-1][1] is True, ticks[:2])
        check("there is room again", store.load("health", "host")["files"] is None and store.load("state", "host")["servers"][OWN[0]]["seq"] == r.servers[OWN[0]].seq)

    def damaged_state():
        good = {"id": "4c1a8f3e-92d7-4b05-bc6e-27a0f5d1983b", "seq": 41, "told": None}
        for name, state in (("no JSON", b"{\"observed"), ("a list", b"[]"), ("other kinds", {"observed": [1], "servers": [2]}), ("servers that are none", {"servers": {OWN[0]: 3}}),
                            ("no id", {"servers": {OWN[0]: {"seq": 4}}}), ("another id", {"servers": {OWN[0]: dict(good, id="../x")}}), ("a seq that is none", {"servers": {OWN[0]: dict(good, seq="4")}}),
                            ("a seq that is true", {"servers": {OWN[0]: dict(good, seq=True)}}), ("one without room", {"servers": {OWN[0]: dict(good, seq=2 ** 53 - 1)}}),
                            ("sessions that are none", {"observed": {"v": 1, "sessions": [1], "ended": 3, "parted": 3}})):
            r, clock = reporter(lambda *_: seen("a"), OWN, state=state)
            goes(r, 30, clock)
            line = r.servers[OWN[0]].line
            check("a damaged state file, %s: it starts anew" % name, r.fault is None and line.sent and line.sent[0][1]["reporter"]["seq"] == 1
                  and line.sent[0][1]["reporter"]["id"] != good["id"] and sids(line.sent[-1][1]) == ["a"], (r.fault, line.sent[:1]))
        for told in (None, 7, {"sessions": 3}):
            r, clock = reporter(lambda *_: seen("a"), OWN, state={"observed": {"x": 1}, "servers": {OWN[0]: dict(good, told=told), "https://old.example.com": good}})
            goes(r, 30, clock)
            line = r.servers[OWN[0]].line
            check("what is right in it is used", r.fault is None and line.sent[0][1]["reporter"]["id"] == good["id"] and line.sent[0][1]["reporter"]["seq"] == 42, (r.fault, line.sent[:1]))
            check("a server that is not connected any more goes", list(store.load("state", "host")["servers"]) == [OWN[0]])

    def a_reading_hangs():
        global READ_SECONDS, ROUND_SECONDS, REST_SECONDS
        release, hang, began = threading.Event(), [], []

        def look(now, known):
            began.append(now)
            if hang:
                release.wait(20)
            return seen("a")

        r, _ = reporter(look, OWN, inline=False)
        bell = _Bell()
        r.bell, r.clock, r.steady = bell, time.time, time.monotonic
        kept = READ_SECONDS
        READ_SECONDS = 0.1
        try:
            r._round()
            hang.append(1)
            threads = threading.active_count()
            lasted = []
            for _ in range(5):
                start = time.monotonic()
                check("a round whose reading hangs was not read", r._round() is False)
                lasted.append(time.monotonic() - start)
            check("and is over in its time", max(lasted) < 1, lasted)
            check("it is not read a second time meanwhile", len(began) == 2 and threading.active_count() <= threads + 1, (len(began), threads, threading.active_count()))
            r._say()
            check("the health file says so", r.said["list"] == "The sessions could not be read within 0.1 seconds", r.said["list"])
            hang.clear()
            release.set()
            READ_SECONDS = 5
            check("once it is back, it is read anew", r._round() is True and len(began) == 3 and r.why is None, (len(began), r.why))
        finally:
            READ_SECONDS = kept
            release.set()
            os.close(bell.out)
            os.close(bell.into)

    def leaves_while_away():
        """With the real line, and a server that is away: what waits there when a session leaves its project never arrives."""
        for name, up, after in (("the project names no server any more", False, dict(project=dict(ORCHARD, server=None))), ("the same, and the server may have the session", True, dict(project=dict(ORCHARD, server=None))),
                                ("the list cannot be read", False, dict(agents=None, why="x"))):
            back, now = threading.Event(), {}
            server = Server(lambda report: (200, {"ok": True, "projects": []}) if back.is_set() else (500, {}), up=up)
            project = dict(ORCHARD, server=server.address)
            now["read"] = seen("a", project=project)
            r, clock = reporter(lambda *_: now["read"], (server.address, "work"), lines=None)
            r.send.JUMP_LOOK = 0.01
            goes(r, 20, clock)
            one = r.servers[server.address]
            check("%s: a try was made" % name, until(lambda: one.line.health()["error"]), one.line.health())
            now["read"] = seen("a", **after) if "project" in after else dict(seen("a", project=project), **after)
            if "project" in after:
                now["read"]["projects"]["/specs"]["tip"] = START + 1
            goes(r, 100, clock)
            many = len(server.got)
            back.set()
            if not up:
                server.come_up()
            goes(r, 30, clock)
            time.sleep(0.1)
            goes(r, 400, clock)
            time.sleep(0.1)
            check("%s: the report that waited never arrives" % name, all(not sids(report) for report in server.reports()[many:]), server.reports()[many:])
            check("%s: what comes in its place" % name, (len(server.got) > many) is up, len(server.got) - many)
            one.line.finish(None, 0)

    def a_line_that_is_busy():
        """A server that says 429 with a short Retry-After, so that the line tries all the time: a report that has changed
        takes the old one's place, also where the new one may not go yet."""
        server = Server(lambda report: (429, {"error": "x"}, {"Retry-After": "2"}))
        orchard, lantern = dict(ORCHARD, server=server.address), {"id": "addr:1", "name": "Lantern", "address": "git.example.com/ana/lantern-specs"}
        both = seen("a", "b", project=orchard)
        left = seen("a", "b", project=orchard)
        left["projects"]["/lantern"] = {"project": lantern, "tip": START, "moved": None}
        left["runs"]["b"] = [dict(left["runs"]["b"][0], command="specify", started=START - 30, project=lantern, specs="/lantern")]
        now = {"read": both}
        r, clock = reporter(lambda *_: now["read"], (server.address, "work"), lines=None)
        r.send.JUMP_LOOK = 0.002

        def wait(seconds):  # second by second, and the line has time to try in each
            while seconds > 0:
                clock.go(min(1, seconds))
                seconds -= 1
                time.sleep(0.015)

        clock.wait = wait
        goes(r, 30, clock)
        check("the line tries all the time", len(server.got) >= 6 and sids(server.last()) == ["a", "b"], len(server.got))
        now["read"] = left
        r._round()
        many = len(server.got)
        goes(r, 40, clock)
        later = [sids(report) for report in server.reports()[many:]]
        check("a session that has left is in no report any more", later and all(sids_ == ["a"] for sids_ in later), later)
        r.servers[server.address].line.finish(None, 0)

    def ends_while_a_line_sends():
        """The reporter ends, or the server is taken out, between two steps of its line: that is no fault of anybody's."""
        server = Server()
        for name, over in (("the reporter ends", lambda r, one: setattr(r, "over", True)), ("the server is taken out", lambda r, one: setattr(one, "over", True))):
            r, clock = reporter(lambda *_: seen("a"), (server.address, "everything"), lines=None)
            goes(r, 5, clock)
            one = r.servers[server.address]
            check("%s: a report went out before" % name, until(lambda: one.line.health()["ok_at"]), one.line.health())
            time.sleep(0.05)
            many = len(server.got)
            over(r, one)
            clock.go(60)
            one.line.put(one.last, clock.at)
            time.sleep(0.3)
            check("%s: nothing goes out, and nothing went wrong" % name, len(server.got) == many and one.line.health()["error"] is None, (len(server.got) - many, one.line.health()))
            one.line.finish(None, 0)

    def another_scope_while_it_reads():
        """The configuration changes while the sessions are read, which can take long."""
        change = []

        def look(now, known):
            if change:
                change.pop()()
            return seen("a", project=dict(ORCHARD, server=OWN[0]))

        r, clock = reporter(look, OWN)
        goes(r, 30, clock)
        full = r.servers[OWN[0]].line
        many = len(full.puts)
        clock.go(60)
        change.append(lambda: saved_servers((OWN[0], "work")))
        r._round()
        line = r.servers[OWN[0]].line
        check("no full report goes after the scope has changed", len(full.puts) == many and full.finished == [(None, 0)], full.puts[many:])
        check("the one of the new scope does", line is not full and line.puts and line.puts[-1][1]["reporter"]["scope"] == "work" and "machine" not in line.puts[-1][1], line.puts)
        clock.go(60)
        change.append(lambda: saved_servers((OWN[0], "work"), TEAM))
        r._round()
        check("a server more is heard of in the same round", list(r.servers) == [OWN[0], TEAM[0]] and r.basis.servers == store.servers(), list(r.servers))
        change.append(lambda: saved_servers())
        try:
            r._round()
            check("no server any more: it ends", False)
        except _End as end:
            check("no server any more: it ends", end.seconds == PART_SECONDS, end.why)

    def a_lock_without_a_version():
        global TAKE_SECONDS
        os.environ["WATCHBILL_TEST_HOME"] = os.path.join(tempfile.mkdtemp(dir=temp), "dev-workflows")
        saved_servers(OWN)
        held, bell, kept = store.Lock("host"), _Bell(), TAKE_SECONDS
        held.take("1.0.0")
        made.append((collections.namedtuple("Holder", "held")(held), os.environ["WATCHBILL_TEST_HOME"]))

        def says(line):
            with open(held.path, "r+b") as fh:
                fh.truncate(0)
                fh.write(line)

        try:
            says(b"{\"vers")
            TAKE_SECONDS = 0.4
            began = time.monotonic()
            lock = _take("host", "2.0.0", bell)
            took = time.monotonic() - began
            said = (store.load("health", "host") or {}).get("stopped") or {}
            check("a version that cannot be read: it asks again until the time is over", lock is None and 0.4 <= took < 2, took)
            check("and leaves a word", said.get("why") == "Another reporter has the lock, and its version cannot be read", said)
            check("nobody was asked to leave", not held.asked_to_leave())
            TAKE_SECONDS = 5

            def mends():
                says(b'{"version": "1.0.0", "pid": 1}\n')
                until(held.asked_to_leave)
                held.release()

            threading.Timer(0.2, mends).start()
            lock = _take("host", "2.0.0", bell)
            check("once it can be read, it is asked to leave", lock is not None and store.holder("host")["version"] == "2.0.0")
            lock and lock.release()
        finally:
            TAKE_SECONDS = kept
            os.close(bell.out)
            os.close(bell.into)

    def whose_account():
        """Who is signed in is looked at in each round, and the history of it goes on with the next reporter."""
        path = os.path.join(os.environ["HOME"], ".claude.json")

        def put(value):
            with open(path + ".new", "wb") as fh:
                fh.write(value if isinstance(value, bytes) else json.dumps(value).encode())
            os.replace(path + ".new", path)

        def told(found, server=OWN):
            return {one["id"]: tuple(one.get("details", {}).get(name) for name in ("accountId", "organization", "account")) for one in found.servers[server[0]].line.sent[-1][1]["sessions"]}

        def snapshot(sid, at, **more):
            store.save("status", sid, dict({"at": int(at), "input": {"rate_limits": {"five_hour": {"used_percentage": 42, "resets_at": START + 9000}}}, "account": "Marko", "plan": "Pro", "route": ""}, **more))

        def new(sid):
            return agent(sid, startedAt=(clock.at + 1) * 1000)

        now, ana, shop, none = {"read": seen("a", "b", "c", project=ORCHARD)}, (account_id("ana"), "Ana Ltd", "Ana"), (account_id("shop"), "Shop Ltd", "Ana"), (None,) * 3
        try:
            put(signed_in("ana"))
            r, clock = reporter(lambda *_: now["read"], OWN, TEAM)
            snapshot("a", START)
            snapshot("c", START, route="Bedrock", account="", plan="")
            real, reads, taken, parsed = r.reader.read, [], r.accounts._taken, []
            r.reader.read = lambda path: reads.append(clock.at) or real(path)
            r.accounts._taken = lambda text: parsed.append(1) or taken(text)
            goes(r, 600, clock)
            check("the account of each session, and none with a route", told(r) == {"a": ana, "b": ana, "c": (None, None, "Bedrock")}, told(r))
            check("when the limits were read", r.servers[OWN[0]].line.sent[-1][1]["sessions"][0]["details"].get("limitsAt") == "2027-01-01T10:40:00Z", r.servers[OWN[0]].line.sent[-1])
            check("a team hears nothing of it", r.servers[TEAM[0]].line.sent and not [word for word in ("accountId", "Ana Ltd", "organization", "limitsAt", ana[0]) if word in json.dumps([report for _, report in r.servers[TEAM[0]].line.sent])])
            check("it is looked at in each round, and read once as long as it stays as it is", len(reads) >= 110 and max(b - a for a, b in zip(reads, reads[1:])) <= 6 and len(parsed) == 1, (len(reads), len(parsed)))
            kept = store.load("state", "host")["accounts"]
            check("what is known of it is in the state file, in one line", [(one["id"], one["first"]) for one in kept["read"]] == [(ana[0], START)] and kept["read"][0]["last"] >= clock.at - 130, kept)

            now["read"] = seen("a", "b", "c", new("d"), project=ORCHARD)
            goes(r, 20, clock)
            snapshot("d", clock.at)
            goes(r, 10, clock)
            put(b'{"oauthAccount": {"accountUuid": "')
            goes(r, 10, clock)
            everybody = {"a": ana, "b": ana, "c": (None, None, "Bedrock"), "d": ana}
            check("a file that cannot be read for two rounds takes nothing away", told(r) == everybody and r.fault is None, (told(r), r.fault))
            put(signed_in("ana"))
            goes(r, 10, clock)
            check("and the rest comes back with it", told(r)["a"] == told(r)["b"] == ana and len(r.history["read"]) == 1, (told(r), r.history))
            clock.at += 30000  # the machine has slept
            goes(r, 20, clock)
            check("nobody signs in while the machine sleeps", told(r)["a"] == told(r)["d"] == ana and len(r.history["read"]) == 1, (told(r), r.history))

            put(signed_in("shop"))
            goes(r, 20, clock)
            now["read"] = seen("a", "b", "c", "d", new("e"), project=ORCHARD)
            now["read"]["agents"][3]["startedAt"] = r.observed["sessions"]["d"]["started"] * 1000
            goes(r, 30, clock)
            wanted = {"a": none, "b": none, "c": (None, None, "Bedrock"), "d": ana, "e": shop}
            check("another one is signed in: who began and was drawn before has the first, who began after it the new one, and the others none", told(r) == wanted, told(r))
            check("a change is in the state file at once", [one["id"] for one in store.load("state", "host")["accounts"]["read"]] == [ana[0], shop[0]] and store.load("state", "host")["accounts"]["changed"] == r.history["changed"])
            r._close("A newer version takes over")
            r.held.release()
            clock.go(20)
            r, clock = again(lambda *_: now["read"], clock=clock)
            goes(r, 20, clock)
            check("the next reporter goes on with it", told(r) == wanted and [one["id"] for one in r.history["read"]] == [ana[0], shop[0]], (told(r), r.history))

            # without a session: its state file is not written for the time of the reading
            store_save, written = store.save, []
            store.save = lambda kind, *rest: written.append(kind) or store_save(kind, *rest)
            try:
                alone, now["read"] = now["read"], seen()
                goes(r, 100, clock)
                for one in r.servers.values():
                    one.line.away = True  # its tries write the state too
                written.clear()
                goes(r, 150, clock)
                check("the time of a reading alone is no reason to write the state", "state" not in written, written)
                put(signed_in("ana"))
                goes(r, 30, clock)
                check("a change is", written.count("state") == 1 and len(r.history["read"]) == 3, (written, r.history))
                clock.go(4000)  # it was paused, and the rest of the machine was not
                goes(r, 30, clock)
                check("and so is a time in which it could not look", written.count("state") == 2 and len(r.history["read"]) == 4 and r.history["read"][-1]["id"] == ana[0], (written, r.history))
            finally:
                store.save = store_save

            # no server of the person's own
            looks, now["read"] = [], alone
            saved_servers(TEAM)
            r.reader.read = lambda path: looks.append(1)
            goes(r, 20, clock)
            check("where no server receives everything, nothing of it is read or kept", not looks and "accounts" not in store.load("state", "host") and not r.history["read"] and r.fault is None, (looks, r.history, r.fault))

            put(signed_in("shop"))
            for bad in (None, 3, {"id": "x"}, {"read": [{"id": ana[0]}]}, {"read": [float("nan")], "accounts": {}, "changed": None, "one": None}):
                r, clock = reporter(lambda *_: now["read"], OWN, clock=clock, state={"observed": {}, "servers": {}, "accounts": bad})
                goes(r, 20, clock)
                check("a damaged one begins anew: %r" % (bad,), r.fault is None and not r.unwritten and told(r)["b"] == shop, (r.fault, told(r)))
            os.unlink(path)
            r, clock = reporter(lambda *_: now["read"], OWN, clock=clock, state={"observed": {}, "servers": {}, "accounts": {"read": [float("nan")]}})
            goes(r, 20, clock)
            check("also where there is no file", r.fault is None and not r.unwritten and told(r)["b"] == none, (r.fault, told(r)))
            put(dict(signed_in("shop"), oauthAccount=None))
            goes(r, 90, clock)
            check("nobody is signed in", told(r)["b"] == none, told(r))
            for seconds, lines in ((20, 1), (60, 2)):
                put(signed_in("shop"))
                r, clock = reporter(lambda *_: now["read"], OWN, clock=clock)
                goes(r, 10, clock)
                put(b"{")
                goes(r, seconds, clock)
                put(signed_in("shop"))
                goes(r, 10, clock)
                check("a file that could not be read for %d seconds" % seconds, len(r.history["read"]) == lines, r.history)
        finally:
            os.unlink(path)

    def another_sign_in():
        """The person signs in with another account while sessions are open: what is certain of each of them, and no more."""
        path = os.path.join(os.environ["HOME"], ".claude.json")
        ana, shop, ends = account_id("ana"), account_id("shop"), {"ana": START + 200000, "shop": START + 300000}
        weeks = {"2027-01-03T18:13:20Z": ana, "2027-01-04T22:00:00Z": shop}
        sessions, now = {}, {"read": None}

        def signs_in(name):
            with open(path + ".new", "w") as fh:
                json.dump(signed_in(name), fh)
            os.replace(path + ".new", path)

        def starts(*sids):
            sessions.update({sid: agent(sid, startedAt=(clock.at + 1) * 1000) for sid in sids})
            now["read"] = seen(*sessions.values())

        def draws(sid, name, at=None, fetched=None):
            at = clock.at if at is None else at
            rates = {"five_hour": {"used_percentage": 42, "resets_at": START + 90000}, **({"seven_day": {"used_percentage": 7, "resets_at": ends[name]}} if name else {})}
            store.save("status", sid, {"at": int(at), "input": {"rate_limits": rates}, "account": "Ana", "plan": "Max", "route": "", "usage_at": at if fetched is None else fetched,
                                       "usage": [{"name": "usage", "percent": 3, "resets_at": None, "note": "$3 / $100 monthly"}]})

        def last(found):
            return {one["id"]: one["details"] for one in found.servers[OWN[0]].line.sent[-1][1]["sessions"]}

        def told(found):
            return {sid: details.get("accountId") for sid, details in last(found).items()}

        def wrong(found):
            return [(one["id"], one["details"]) for _, report in found.servers[OWN[0]].line.sent for one in report["sessions"] for limit in one["details"].get("limits", ())
                    if limit["name"] == "7d" and one["details"].get("accountId") not in (None, weeks[limit["resetsAt"]])]

        try:
            signs_in("ana")
            r, clock = reporter(lambda *_: now["read"], OWN)
            now["read"] = seen()
            goes(r, 10, clock)
            starts("goes-on", "answers", "silent")
            clock.go(3)
            for sid in sessions:
                draws(sid, "ana")
            goes(r, 70, clock)
            check("sessions of one account", told(r) == dict.fromkeys(sessions, ana), told(r))
            signs_in("shop")
            clock.go(2)
            draws("goes-on", "ana")
            draws("answers", "shop")
            fetched = clock.at - 30
            starts("new")
            clock.go(2)
            draws("new", None, fetched=fetched)
            goes(r, 130, clock)
            check("a switch: who shows an end that nobody was taught has no account, and no name either", told(r) == {"goes-on": ana, "answers": None, "silent": ana, "new": None} and not {"account", "plan", "organization"} & set(last(r)["answers"]), last(r))
            starts("after")
            clock.go(2)
            draws("after", None, fetched=fetched)
            goes(r, 20, clock)
            check("a new session has the new account, and nothing of the plan usage that was fetched for the other one", told(r)["after"] == shop and [x["name"] for x in last(r)["after"]["limits"]] == ["5h"], last(r)["after"])
            draws("after", "shop")
            goes(r, 20, clock)
            check("once it has answered, its end tells the others too", told(r) == {"goes-on": ana, "answers": shop, "silent": ana, "new": None, "after": shop}, told(r))
            check("the plan usage goes with the account that was signed in when it was fetched", [x["name"] for x in last(r)["after"]["limits"]] == ["5h", "7d", "usage"] and [x["name"] for x in last(r)["goes-on"]["limits"]] == ["5h", "7d"], last(r))
            signs_in("ana")
            goes(r, 70, clock)
            draws("goes-on", "ana")
            draws("answers", "shop")
            goes(r, 70, clock)
            check("a switch back", told(r) == {"goes-on": ana, "answers": shop, "silent": ana, "new": None, "after": shop}, told(r))

            # no reporter runs while the person signs in again, and the session that starts brings it back
            r.held.release()
            clock.go(4000)
            signs_in("shop")
            draws("silent", "shop", clock.at - 1000)
            draws("goes-on", "ana", clock.at - 1000)
            starts("brings-it")
            clock.go(2)
            last_one = r
            r, clock = again(lambda *_: now["read"], clock=clock)
            goes(r, 20, clock)
            check("a switch while no reporter ran: each that shows an end, and not the one that brought it back", told(r) == {"goes-on": ana, "answers": shop, "silent": shop, "new": None, "after": shop, "brings-it": None}, (told(r), r.history))
            check("no session ever stood under another account than that of its limits", not wrong(last_one) and not wrong(r), (wrong(last_one), wrong(r)))

            # a container: each session brings a reporter of its own, three seconds after it began, and it goes with it
            for container in "one", "two":
                r._close("It was told to end")
                r.held.release()
                clock.go(5000)
                sessions.clear()
                starts(container)
                clock.go(4)
                r, clock = again(lambda *_: now["read"], clock=clock)
                goes(r, 20, clock)
                check("the session in container %s has the account" % container, told(r) == {container: shop}, (told(r), r.history))
            check("with no fault", r.fault is None, r.fault)

            # a home of its own, in which the session waited with a question on trust: 45 seconds after it began it brings the
            # reporter, and while that waits for its first list of sessions, the person signs in with another account
            for answers in "ana", "shop":  # the session goes over to the new account, or goes on under the old one
                signs_in("shop")
                sessions.clear()
                starts("s")
                clock.go(45)
                began = clock.at

                def slow(*_):
                    if clock.at == began:
                        clock.go(12)
                        signs_in("ana")
                        draws("s", answers)
                    return now["read"]

                r, clock = reporter(slow, OWN, clock=clock)
                goes(r, 90, clock)
                taught = {ident: one["ends"] for ident, one in r.history["accounts"].items() if one["ends"]}
                check("a sign-in in the first minute, and it answers as %s: nothing wrong is told or taught" % answers, not wrong(r) and not taught and told(r) == {"s": None}
                      and [(one["id"], one["start"]) for one in r.history["read"]] == [(shop, True), (ana, False)], (told(r), r.history))
        finally:
            os.unlink(path)

    def few_writes():
        """The state is written where it has changed, and not for the time alone."""
        now = {"read": seen("a")}
        r, clock = reporter(lambda *_: now["read"], OWN)
        goes(r, 30, clock)
        r.servers[OWN[0]].line.away = True  # its tries write the state too
        real, written = store.save, []

        def counts(kind, name, value):
            written.append((clock.at, kind))
            return real(kind, name, value)

        def states():
            return [at for at, kind in written if kind == "state"]

        store.save = counts
        try:
            goes(r, 600, clock)
            gaps = [b - a for a, b in zip(states(), states()[1:])]
            check("with a session and nothing new, the state is written about once a minute", 9 <= len(states()) <= 13 and max(gaps) <= 60, states())
            check("and holds when it was read", store.load("state", "host")["observed"]["read_at"] >= clock.at - 65)
            written.clear()
            now["read"] = seen(busy("a", "idle"))
            r._round()
            check("a change is written in its round", len(states()) == 1, written)
            now["read"] = seen()
            goes(r, 100, clock)  # a session that is missing stays for a minute
            written.clear()
            goes(r, 180, clock)
            check("without a session and with nothing new, it is not written", not states(), written)

            # a file is changed in every round
            def changing(at, known):
                times = [at - 5 * i for i in range(int(at - START) // 5, -1, -1)]
                return seen("a", project=ORCHARD, changes={"a": [times, ["/dev/api"] * len(times)]},
                            places={"/dev/api": [at, at, "repository h/team/api", "bookstore-api"], "/specs": [at, at, "repository h/team/specs", "orchard-specs"]})

            r, clock = reporter(changing, OWN)
            goes(r, 30, clock)
            r.servers[OWN[0]].line.away = True
            written.clear()
            goes(r, 600, clock)
            held = store.load("state", "host")["observed"]["sessions"]["a"]
            check("nor in each round for a change more in the same repository", 9 <= len(states()) <= 13 and held["repo"] == "bookstore-api" and held["work"][0]["repos"]["repository h/team/api"][1] > 80, (states(), held))
        finally:
            store.save = real

    def reads_once_more():
        """After the goodbye for want of sessions alone."""
        reads, late = [], []

        def look(now, known):
            reads.append(now)
            return seen(*late)

        r, clock = reporter(look, OWN)
        r._round()
        line, ident, many = r.servers[OWN[0]].line, r.servers[OWN[0]].id, len(reads)
        finish = line.finish

        def finishes(report, seconds):
            late.append("a")
            clock.go(8)  # a server that hangs
            return finish(report, seconds)

        line.finish = finishes
        check("a session came during the goodbye: it goes on", goes(r, 400, clock) is None and line.finished[0][0]["reporter"]["bye"] is True, r.said)
        one = r.servers[OWN[0]]
        check("the first report after it has the session", sids(next(report for _, report, _ in one.line.puts if report)) == ["a"], one.line.puts[:2])
        check("with a new line, and the id as it was", one.line is not line and one.id == ident and sids(one.line.sent[-1][1]) == ["a"], one.line.sent[-1:])
        late.clear()
        line.finish = None
        check("no session came: it ends", goes(r, 400, clock) == "There was no session any more")
        check("with one reading after the goodbye", reads[-1] == clock.at and len(one.line.finished) >= 1, (reads[-3:], clock.at))
        for name, why, change in (("another end", "No server is connected any more", lambda: saved_servers()), ("a lost lock", "Its lock was taken away", lambda: r.held.release())):
            r, clock = reporter(look, OWN)
            goes(r, 20, clock)
            change()
            many = len(reads)
            check("%s: nothing is read after it" % name, goes(r, 60, clock) == why and len(reads) == many, (r.said["ended"], len(reads) - many))
        r, clock = reporter(look, OWN)
        goes(r, 20, clock)
        line, saved_servers_ = r.servers[OWN[0]].line, saved_servers
        finish = line.finish

        def connects_again(report, seconds):
            saved_servers_(OWN)
            return finish(report, seconds)

        saved_servers()
        line.finish = connects_again
        check("a server came during the goodbye: it goes on, with a new line", goes(r, 60, clock) is None and r.servers[OWN[0]].line is not line
              and r.servers[OWN[0]].line.sent and r.byes == {}, (r.said["ended"], r.byes))
        r, clock = reporter(look, OWN)
        goes(r, 20, clock)
        line = r.servers[OWN[0]].line

        def refused(report, seconds):  # the goodbye is not taken, and another server is connected meanwhile
            saved_servers(TEAM)
            return False

        saved_servers()
        line.finish = refused
        goes(r, 60, clock)
        check("a goodbye that failed stays failed, whatever comes after it", r.byes == {OWN[0]: False} and list(r.servers) == [TEAM[0]], (r.byes, list(r.servers)))
        r, clock = reporter(look, OWN)
        goes(r, 200, clock)
        real = r.read.look
        r.read.look = lambda now, known: real(now, known) if not r.servers[OWN[0]].line.finished else seen(agents=None, why="x")
        check("a list that cannot be read then: it ends", goes(r, 400, clock) == "There was no session any more")

    def stopped_and_paused():
        """Two containers that share a home: one is paused, comes back, and is stopped for good."""
        taken, seqs = [], {}  # as a server has them: a report that is not newer than the last one of its id changes nothing

        class Walled(Line):
            def arrives(self, report):
                report = dict(report, reporter=dict(report["reporter"], seq=self.number()))
                self.trying(self.server["address"], report)
                ident, seq = report["reporter"]["id"], report["reporter"]["seq"]
                if seq <= seqs.get(ident, 0):
                    self.outdated(self.server["address"])
                    return False
                seqs[ident] = seq
                taken.append((self.clock(), report))
                self.accepted(self.server["address"], report, self.clock())
                return True

            def send(self):
                if self.waits is not None:
                    report, self.waits = self.waits, None
                    self.arrives(report)

            def finish(self, report, seconds):
                return super().finish(report, seconds) and report is not None and self.arrives(report)

        def rounds(seconds, *several):
            """Their rounds side by side, in one made-up time."""
            until_ = clock.at + seconds
            while clock.at < until_:
                for one in several:
                    one._turn()
                    for server in one.servers.values():
                        server.line.send()
                clock.go(5)

        def reports(ident, since=0):
            return [report for at, report in taken if report["reporter"]["id"] == ident and at >= since]

        first, clock = reporter(lambda *_: seen("a"), OWN, lines=Walled)
        kept, store.LOCKS = store.LOCKS, tempfile.mkdtemp(dir=temp)  # a container has a /tmp of its own
        name = "shop-backend-1-748413"
        second, _ = again(lambda *_: seen("b"), lines=Walled, clock=clock, instance=name)
        store.LOCKS = kept
        rounds(1200, first, second)
        ident = second.servers[OWN[0]].id
        check("while both live, neither says goodbye for the other", not [report for _, report in taken if "bye" in report["reporter"]] and len({report["reporter"]["id"] for _, report in taken}) == 2, len(taken))
        rounds(500, first)
        check("one is paused: nothing for 10 minutes", "bye" not in reports(ident)[-1]["reporter"])
        rounds(200, first)
        last = reports(ident)[-1]
        check("then the other one says goodbye for it", last["reporter"].get("bye") is True and last["reporter"]["seq"] == second.servers[OWN[0]].seq + 1 and last["sessions"] == [], last)
        rounds(900, first)
        check("once", reports(ident)[-1] is last, reports(ident)[-1])
        back = clock.at
        rounds(20, first, second)
        new = second.servers[OWN[0]].id
        check("it goes on: its next report is stale, and it tells all again under a new id", new != ident and not reports(ident, back) and sids(reports(new)[-1]) == ["b"] and second.fault is None, (new != ident, second.fault))
        check("its state file has the new id, and no word of a goodbye", store.load("state", name)["servers"][OWN[0]].keys() == {"id", "seq", "told"} and store.load("state", name)["servers"][OWN[0]]["id"] == new)
        rounds(3600, first, second)
        check("and nobody says goodbye for it while it lives", not [report for report in reports(new) if "bye" in report["reporter"]] and sids(reports(new)[-1]) == ["b"], reports(new)[-1])
        store.save("marks", "b.end", {"at": clock.at})
        rounds(700, first)
        last = reports(new)[-1]
        check("it is stopped for good: a goodbye again, with the end of its session", last["reporter"].get("bye") is True and [(end["id"], end["how"]) for end in last["ended"]] == [("b", "closed")], last)
        check("the reporter that said so goes on itself", sids(reports(first.servers[OWN[0]].id)[-1]) == ["a"] and first.fault is None, first.fault)

    def no_goodbye_loop():
        """Whatever becomes of the list after the reporter went on, it does not say goodbye again and again."""
        class TooMany(BaseException):
            """Ends a loop that no wait interrupts."""

        def parts(look, during):
            """A reporter whose lines note the goodbyes, and call during() in each: (it, its time, when they were)."""
            byes = []

            class Parting(Line):
                def finish(self, report, seconds):
                    if report:
                        byes.append(self.clock())
                        if len(byes) > 20:
                            raise TooMany()
                        during()
                    return super().finish(report, seconds)

            r, clock = reporter(look, OWN, lines=Parting)
            return r, clock, byes

        for name in ("the list cannot be read", "the round raises", "the session is gone"):
            now, reads, before = {"read": seen()}, [], []

            def look(at, known):
                reads.append(at)
                found = now["read"]
                if now.get("next") is not None:  # the one reading after the goodbye sees the session
                    now["read"], now["next"] = now["next"], None
                if isinstance(found, Exception):
                    raise found
                return found

            def during():
                before.append(len(reads))
                now.update(read=seen("a"), next={"the list cannot be read": seen(agents=None, why="x"), "the round raises": KeyError("x"), "the session is gone": seen()}[name])

            r, clock, byes = parts(look, during)
            try:
                ended = goes(r, 330, clock)
                check("%s after it went on: it lives, with one goodbye" % name, ended is None and len(byes) == 1, (ended, byes[:5]))
                after = reads[before[0]:]  # the one reading, and the next round's
                check("%s: a full wait lies between the goodbye and the next round" % name, after[1] - byes[0] >= ROUND_SECONDS, (byes, after[:3]))
                if name == "the session is gone":
                    continue
                check("%s for good: it ends after the time for that" % name, goes(r, 1700, clock) is None and goes(r, 200, clock) == "The list of sessions could not be read for long"
                      and len(byes) == 1, (r.said["ended"], byes))
            except TooMany:
                check("%s after it went on: no goodbye without a pause" % name, False, byes[:5])

        # a session that comes and goes during each goodbye
        now = {"until": 0}

        def comes_and_goes(at, known):
            return seen("a") if at < now["until"] else seen()

        def stays(seconds):
            now["until"] = clock.at + seconds

        r, clock, byes = parts(comes_and_goes, lambda: stays(1))
        try:
            ended = goes(r, 7200, clock)
            check("it goes on three times in an hour, and then it ends", ended == "There was no session any more" and len(byes) == 4 and byes[-1] - byes[0] < 3600, (ended, byes))
        except TooMany:
            check("it goes on three times in an hour", False, byes[:5])
        now["until"] = 0
        r, clock, byes = parts(comes_and_goes, lambda: stays(1000))
        check("and as often as there is need, where it is not more in an hour", goes(r, 10000, clock) is None and len(byes) > 5, byes)

        # what observe keeps from before is no session that came
        r, clock = reporter(lambda *_: now["read"], OWN)
        for name, read, came in (("a list that cannot be read", seen(agents=None, why="x"), False), ("one that no longer has it", seen(), False), ("one that has it", seen("a"), True)):
            now["read"] = seen("a")
            r._round()
            check("a session is known", list(r.observed["sessions"]) == ["a"])
            now["read"] = read
            check("%s: whether a session came" % name, r._session_came() is came)

        # a signal while it waits after the goodbye
        now = {"read": seen()}
        r, clock, byes = parts(lambda *_: now["read"], lambda: now.update(read=seen("a")))
        quiet = clock.wait

        def waits(seconds):
            quiet(seconds)
            if byes and clock.signal_at is None and not r.servers[OWN[0]].line:
                clock.signal_at = clock.up

        clock.wait = waits
        check("a signal after the goodbye: the end, and no second goodbye", goes(r, 400, clock) == TOLD and len(byes) == 1, (r.said["ended"], byes))

    def a_new_id():
        r, clock = reporter(lambda *_: seen("a", project=ORCHARD), OWN, TEAM)
        goes(r, 30, clock)
        one, other = r.servers[OWN[0]], r.servers[TEAM[0]]
        ident, kept, real, calls = one.id, other.id, r.report.build, []

        def once_more(*args, **more):
            calls.append(r.lock.locked())
            if len(calls) == 1:  # a round comes between
                r.basis = r.basis._replace(now=r.basis.now + 5)
            return real(*args, **more)

        r.report.build = once_more
        one.line.outdated(OWN[0])
        check("a new id, from 1 on, with nothing told", one.id != ident and one.seq == 0 and one.told is None and ID_RE.fullmatch(one.id))
        check("and a whole report of the last round with it", one.line.puts[-1][1]["reporter"]["id"] == one.id and sids(one.line.puts[-1][1]) == ["a"] and len(calls) == 2
              and one.line.puts[-1][2] == r.basis.now, calls)
        check("the lock is not held while it is built", calls == [False, False], calls)
        check("it is in the file before the call is back", store.load("state", "host")["servers"][OWN[0]] == {"id": one.id, "seq": 0, "told": None})
        check("the other server's stays", other.id == kept)
        r.report.build = real
        r._part(one, clock.up + 1)
        check("no goodbye under an id that was never tried", one.line.finished == [(None, 0)], one.line.finished)

        # a round builds while the line takes a new id
        one, many = r.servers[OWN[0]], len(r.servers[OWN[0]].line.puts)

        def meanwhile(*args, **more):
            if args[4]["address"] == OWN[0]:
                r.report.build = real
                one.line.outdated(OWN[0])
                clock.go(6)
            return real(*args, **more)

        clock.go(60)
        r.report.build = meanwhile
        r._round()
        check("a report with the id before does not go", {report["reporter"]["id"] for _, report, _ in one.line.puts[many:]} == {one.id}, one.line.puts[many:])

        # of a server that was taken out meanwhile
        state, line = store.load("state", "host"), other.line
        saved_servers(OWN)
        r._round()
        check("one that is taken out says goodbye", line.finished[0][0]["reporter"]["bye"] is True and line.finished[0][0]["reporter"]["id"] == kept)
        gone, r.over = r.servers[OWN[0]], True
        before = (gone.id, gone.seq, gone.told)
        for name, call in (("number", lambda: gone.line.number()), ("trying", lambda: gone.line.trying("", line.sent[0][1]))):
            try:
                call()
                check("%s after the end" % name, False)
            except r.send.Kept:
                check("%s after the end" % name, True)
        gone.line.outdated("")
        check("and nothing has changed", (gone.id, gone.seq, gone.told) == before and store.load("state", "host")["servers"][OWN[0]]["seq"] <= gone.seq, state)
        r.over = False
        saved_servers(OWN, key="other")
        old = gone.line
        r._follow(store.servers())
        before, told, now = (gone.id, gone.seq), gone.told, r.servers[OWN[0]]
        old.accepted("", line.sent[0][1], 1.0)
        check("nor for a line that was replaced", now is not gone and gone.over and gone.told is told and (now.id, now.seq) == before and now.line is not old and old.finished[-1] == (None, 0))
        check("a server that comes back after its goodbye has a new id", saved_servers(OWN, TEAM) is None and r._round() and r.servers[TEAM[0]].id != kept)

    def ends_early():
        """Before the first round, and by a signal while it says goodbye for another reason."""
        state = {"observed": {}, "servers": {OWN[0]: {"id": "4c1a8f3e-92d7-4b05-bc6e-27a0f5d1983b", "seq": 41, "told": None}}}
        r, _ = reporter(lambda *_: seen("a"), OWN, state=state)
        r.held.release()
        r.work()
        check("an end before the first round keeps the ids", r.said["ended"] == "Its lock was taken away" and store.load("state", "host")["servers"] == state["servers"], store.load("state", "host"))

        r, _ = reporter(lambda *_: seen(), OWN, inline=False)
        bell, hangs = _Bell(), threading.Event()
        goes_on = r.servers
        r.bell, r.clock, r.steady = bell, time.time, time.monotonic
        r._round()
        line = goes_on[OWN[0]].line
        goes_on[OWN[0]].seq = 1
        line.finish = lambda report, seconds: hangs.wait(seconds) if report else None

        def tells():
            bell.signal_at = time.monotonic() - 1.5
            bell.ring()

        timer = threading.Timer(0.1, tells)
        timer.start()
        began = time.monotonic()
        r._say_goodbyes(_End("x", 10))
        check("a signal during the goodbyes: what is left of its 2 seconds", 0.1 < time.monotonic() - began < slower(), time.monotonic() - began)
        hangs.set()
        os.close(bell.out)
        os.close(bell.into)

    def what_another_one_needs():
        """Two instances in one home, as two containers that share it: each sees sessions that the other does not."""
        r, clock = reporter(lambda *_: seen("a"), OWN)
        now = {"read": seen("b", project=ORCHARD)}
        other, _ = again(lambda *_: now["read"], clock=clock, instance="lantern-2")

        def old(kind, name, **held):
            path = os.path.join(store.home(), "watchbill", kind, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as fh:
                json.dump(held, fh)
            os.utime(path, (clock.at - 90000, clock.at - 90000))

        def put():
            for sid in ("a", "b", "parted", "nobody"):
                for kind, name in (("status", sid + ".json"), ("marks", sid + ".failure.json"), ("marks", sid + ".start.json"), ("edits", sid), ("edits", sid + ".old")):
                    old(kind, name, at=1)

        def left():
            return {kind: sorted({name.partition(".")[0] for name in os.listdir(os.path.join(store.home(), "watchbill", kind))}) for kind in ("status", "marks", "edits")}

        goes(other, 20, clock)
        state = store.load("state", "lantern-2")
        state["observed"]["parted"] = {"parted": {}}  # one that is closed and can be resumed
        store.save("state", "lantern-2", state)
        store.save("state", "damaged", {"observed": {"sessions": 3, "parted": [1]}})
        put()
        r.read.look = lambda *_: seen(agents=None, why="x")
        r._round()
        check("a round whose list could not be read removes nothing", left() == {kind: ["a", "b", "nobody", "parted"] for kind in ("status", "marks", "edits")}, left())
        r.read.look = lambda *_: seen("a")
        clock.go(5)
        r._round()
        check("what the other one's sessions need stays", left() == {"status": ["a", "b"], "marks": ["a", "b"], "edits": ["a", "b", "parted"]} and r.fault is None, (left(), r.fault))
        store.drop("state", "lantern-2")
        put()
        clock.go(4000)
        r._round()
        check("once that one is forgotten it goes", left() == {kind: ["a"] for kind in ("status", "marks", "edits")}, left())

    def what_is_read():
        sleeper = str(uuid.uuid4())
        now = {"read": seen("a", sleeper)}
        r, clock = reporter(lambda *_: now["read"], OWN)
        store.save("status", "a", {"at": START, "input": {"model": {"display_name": "Opus"}}, "branch": "feat/reading-lists"})
        os.makedirs(os.path.join(store.home(), "watchbill", "edits"))
        once = r.sessions.observe({}, dict(seen("p", project=ORCHARD), projects={}), START - 20)
        r.observed = r.sessions.observe(once, dict(seen(), alive=set()), START - 10)  # p was closed while its run was open
        for name in ("a", "a.old", "b", "b.old", "p"):
            path = os.path.join(store.home(), "watchbill", "edits", name)
            open(path, "w").close()
            os.utime(path, (START - 90000, START - 90000))
        for name in ("a.end", "b.end", "b.failure"):
            store.save("marks", name, {"at": 1})
            os.utime(os.path.join(store.home(), "watchbill", "marks", name + ".json"), (START - 90000, START - 90000))
        os.utime(os.path.join(store.home(), "watchbill", "status", "a.json"), (START - 90000, START - 90000))
        for kind in ("state", "health"):
            store.save(kind, "old-container", {})
            for name, age in (("old-container.json", 90000), ("watchbill-tmp-old", 90000), ("watchbill-tmp-new", 80000)):
                path = os.path.join(store.home(), "watchbill", kind, name)
                open(path, "a").close()
                os.utime(path, (START - age, START - age))
        store.save("hints", "repository-old", {"quiet": True})
        hints = os.path.join(store.home(), "watchbill", "hints")
        for name in ("repository-old.json", "watchbill-tmp-old"):
            open(os.path.join(hints, name), "a").close()
            os.utime(os.path.join(hints, name), (START - 90000, START - 90000))
        asked = os.path.join(store.home(), "watchbill", "asked")
        os.makedirs(asked, exist_ok=True)
        for folder, name, age in ((asked, "old_host_", 90000), (asked, "watchbill-tmp-old", 90000), (asked, "new_host_", 80000),
                                  (os.path.dirname(asked), "watchbill-tmp-root-1", 90000), (os.path.dirname(asked), "root", 90000)):
            path = os.path.join(folder, name)
            open(path, "a").close()
            os.utime(path, (START - age, START - age))
        r._round()
        check("the times of old starts and what is left of a write of the root go", os.listdir(asked) == ["new_host_"]
              and sorted(n for n in os.listdir(os.path.dirname(asked)) if n.startswith(("watchbill-tmp-", "root"))) == ["root"],
              (os.listdir(asked), os.listdir(os.path.dirname(asked))))
        check("old marks of sessions that are gone go", store.names("marks") == ["a.end"] and store.names("status") == ["a"], store.names("marks"))
        check("and what they have changed", sorted(os.listdir(os.path.join(store.home(), "watchbill", "edits"))) == ["a", "a.old", "p"], store.names("edits"))
        for kind in ("state", "health"):
            check("what a broken-off save of the %s left goes, and nothing else there" % kind, sorted(os.listdir(os.path.join(store.home(), "watchbill", kind)))
                  == ["host.json"] * (kind == "state") + ["old-container.json", "watchbill-tmp-new"], os.listdir(os.path.join(store.home(), "watchbill", kind)))
        check("what a person said of a repository stays, however old, and what a broken-off save left goes", os.listdir(hints) == ["repository-old.json"]
              and store.load("hints", "repository-old") == {"quiet": True}, os.listdir(hints))
        store.save("marks", "c.end", {"at": 1})
        os.utime(os.path.join(store.home(), "watchbill", "marks", "c.end.json"), (START - 90000, START - 90000))
        clock.go(5)
        r._round()
        check("once an hour", "c.end" in store.names("marks"))
        first = next(session for session in r.servers[OWN[0]].line.puts[-1][1]["sessions"] if session["id"] == "a")
        check("the snapshot of the status line is in the report", first["details"]["branch"] == "feat/reading-lists", first)
        clock.go(3600)
        r._round()
        check("and an hour later again", "c.end" not in store.names("marks"))
        check("a memory that is not known is left out", "sessionsMemoryBytes" not in (r.basis.load or {}) or r.basis.load["sessionsMemoryBytes"] is not None)
        check("git is not asked while no specs folder was read", r.git_name.asked_at is None)
        path = os.path.join(os.environ["HOME"], ".gitconfig")
        with open(path, "w") as fh:
            fh.write("[user]\n\tname = Ana\n")
        now["read"] = seen("a", project=ORCHARD)
        clock.go(60)
        r._round()
        check("then the person's name is asked for", r.servers[OWN[0]].line.puts[-1][1].get("gitName") == "Ana", r.git_name.value)
        os.unlink(path)

    def small_parts():
        for one, other, older in (("1.9.0", "1.10.0", True), ("1.10.0", "1.9.0", False), ("1.9.0", "1.9.0", False), ("1.9", "1.9.1", True), (None, "1.9.0", False), ("x", "1.0", False),
                                  ("0", "1.212.2", True), ("2.0.0-beta", "2.0.1", True)):
            check("%s older than %s: %s" % (one, other, older), _older(one, other) is older)
        before = dict(os.environ)
        try:
            os.environ.clear()
            os.environ.update({"PATH": "/bin", "LC_ALL": "C", "LC_TIME": "C", "TZ": "UTC", "AI_MACHINE_NAME": "workstation", "DEV_CONTAINER_MODE": "x", "WATCHBILL_TEST_HOME": "/x",
                               "CLAUDE_CONFIG_DIR": "config", "AI_GATEWAY_API_KEY": SECRET, "GITHUB_TOKEN": SECRET, "HTTPS_PROXY": SECRET, "PYTHONPATH": "/x", "CLAUDE_CODE_SESSION_ID": "x"})
            got = _environment()
        finally:
            os.environ.clear()
            os.environ.update(before)
        check("the environment is made from a list", set(got) == {"PATH", "LC_ALL", "LC_TIME", "TZ", "AI_MACHINE_NAME", "DEV_CONTAINER_MODE", "WATCHBILL_TEST_HOME", "CLAUDE_CONFIG_DIR"}, got)
        check("a folder in it does not depend on where the caller stands", got["CLAUDE_CONFIG_DIR"] == os.path.join(os.getcwd(), "config"), got["CLAUDE_CONFIG_DIR"])
        try:
            store.instance(None)
        except TypeError as error:
            check("the place of an exception is the last one of the plugin's", re.fullmatch(r"TypeError watchbill\.py:[0-9]+", " ".join(_fault(error))), _fault(error))

    def a_day():
        """Two servers, one of them away, a change every now and then, and the real lines. A round every 20 seconds: with one
        every 5 this case alone takes 20 seconds."""
        global ROUND_SECONDS
        server, away, now, tries = Server(), Server(up=False), {"read": None}, []
        r, clock = reporter(lambda *_: now["read"], (server.address, "everything"), (away.address, "everything"), lines=None)
        r.memory.value, r.load.sample = lambda now, pids: 1 << 20, lambda now: None  # all of this machine's processes, 5,760 times
        r.send.JUMP_LOOK, puts = 0.01, []
        open_files = "/proc/self/fd" if LINUX else "/dev/fd"

        def put(one, made, at, real=r._put):
            real(one, made, at)
            if one.server["address"] == server.address and made:
                puts.append(at)

        def connects(entry, *rest, real=r.send._open):
            if entry[4][1] == int(away.address.rsplit(":", 1)[1]):
                tries.append(clock.at)
            return real(entry, *rest)

        r._put, r.send._open = put, connects
        clock.each = lambda: until(lambda: len(server.got) >= len(puts), 2, 0.001)
        counts, kept, ROUND_SECONDS = [], ROUND_SECONDS, 20
        try:
            for hour in range(25):
                now["read"] = seen(*["s%d" % i for i in range(hour % 4)] or ["s"])
                check("an hour of the day", goes(r, 3600, clock) is None)
                counts.append((threading.active_count(), len(os.listdir(open_files))))
        finally:
            ROUND_SECONDS = kept
        # one for each try or round would be hundreds: a few are under way at any moment
        check("after a day no more threads or open files than after an hour", all(last <= first + 10 for first, last in zip(counts[0], counts[-1])), counts)
        check("a report a minute all day long", len(server.got) >= 1440 and server.seqs() == list(range(1, len(server.got) + 1)), len(server.got))
        check("and the other line goes on trying", len(tries) > 200 and r.servers[away.address].seq == 0, len(tries))
        check("with no fault", r.fault is None, r.fault)

    # ---- the hooks ----
    HOOKS = os.path.join(os.path.dirname(HERE), "hooks")
    BASH = shutil.which("bash")
    OLD_BASH = subprocess.run([BASH, "-c", '[ "${BASH_VERSINFO[0]}" -ge 5 ]']).returncode != 0  # the hooks do nothing there

    def hook_of(env, name, *words, given=None):
        """(seconds, exit code, output) of one hook, over when nobody holds its output open."""
        began = time.monotonic()
        done = subprocess.run([BASH, os.path.join(HOOKS, "watchbill-%s.sh" % name), *words], env=env, input=given or b"",
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=20)
        outputs.append(done.stdout.decode("utf-8", "replace"))
        return time.monotonic() - began, done.returncode, done.stdout

    def hooks():
        top = tempfile.mkdtemp(dir=temp)
        wb, stubs, tools, plugin, called = (os.path.join(top, name) for name in ("home", "stubs", "tools", "plugin", "called"))
        for folder in (wb, stubs, tools, os.path.join(plugin, "scripts")):
            os.makedirs(folder)
        # each program a hook could start, as one that only notes its name; in tools the real ones, without jq
        for name in ("python3", "jq", "cat", "mkdir", "mv", "rm"):
            with open(os.path.join(stubs, name), "w") as fh:
                fh.write("#!%s\necho %s >> '%s'\n" % (BASH, name, called))
            os.chmod(os.path.join(stubs, name), 0o755)
            if name not in ("python3", "jq"):
                os.symlink(shutil.which(name), os.path.join(tools, name))
        with open(os.path.join(plugin, "scripts", "watchbill.py"), "w") as fh:
            fh.write("import os, sys\nwith open(os.environ['WATCHBILL_TEST_HOME'] + '.run', 'a') as fh:\n    fh.write(' '.join(sys.argv[1:]) + '\\n')\n")
        os.symlink(sys.executable, os.path.join(top, "python3"))
        full = {"PATH": top + os.pathsep + os.environ.get("PATH", os.defpath), "HOME": top, "WATCHBILL_TEST_HOME": wb, "CLAUDE_PLUGIN_ROOT": plugin}
        stubbed, no_jq = dict(full, PATH=stubs), dict(full, PATH=tools)
        marks, root, runs = os.path.join(wb, "watchbill", "marks"), os.path.join(wb, "watchbill", "root"), wb + ".run"
        calls = (("start",), ("mark", "end"), ("mark", "failure"), ("mark", "prompt"), ("mark", "edit"))
        event = json.dumps({"session_id": "s-1", "error": "rate_limit", "error_details": SECRET, "prompt": SECRET, "reason": "clear"}).encode()

        def read(path):
            with open(path) as fh:
                return fh.read()

        def all_files():
            return sorted(os.path.relpath(os.path.join(folder, name), wb) for folder, _, names in os.walk(wb) for name in names)

        def silent(result):
            return result[1:] == (0, b"")

        # no server: nothing at all
        for call in calls:
            took = [hook_of(stubbed, *call, given=event) for _ in range(5)]  # the best of five counts
            check("%s with no server: silent" % " ".join(call), all(map(silent, took)), took)
            check("%s with no server: under 30 ms" % " ".join(call), min(one[0] for one in took) < 0.03 * slower(), took)
        check("with no server no program is started and nothing written", not os.path.exists(called) and not os.listdir(wb), os.listdir(wb))
        if OLD_BASH:
            return
        open(os.path.join(wb, "watchbill.json"), "w").close()

        # the start
        check("start notes the root and calls run", silent(hook_of(full, "start", given=event)) and read(root) == plugin + "\n" and read(runs) == "run\n", all_files())
        check("the root is 0600, its folder 0700", (os.stat(root).st_mode & 0o777, os.stat(os.path.dirname(root)).st_mode & 0o777) == (0o600, 0o700))
        inode = os.stat(root).st_ino
        hook_of(full, "start")
        check("the same root is not written again", os.stat(root).st_ino == inode and read(runs) == "run\nrun\n", read(runs))
        with open(root, "w") as fh:
            fh.write("/old\n")
        hook_of(full, "start")
        check("another one is", read(root) == plugin + "\n", read(root))
        check("start without python3: silent", silent(hook_of(no_jq, "start")))
        check("start from a root with no script: nothing", silent(hook_of(dict(full, CLAUDE_PLUGIN_ROOT=stubs), "start")) and read(root) == plugin + "\n", read(root))

        # the mark of a start, by which the reporter knows that a session has an end mark to leave
        path = os.path.join(marks, "s-1.start.json")
        mark = json.loads(read(path))
        check("the start mark: its time alone", list(mark) == ["at"] and isinstance(mark["at"], float) and abs(time.time() - mark["at"]) < 30 and SECRET not in read(path), mark)
        check("it is 0600, its folder 0700, and nothing is beside it", (os.stat(path).st_mode & 0o777, os.stat(marks).st_mode & 0o777) == (0o600, 0o700) and os.listdir(marks) == ["s-1.start.json"], os.listdir(marks))
        for source in "resume", "clear", "compact":
            hook_of(full, "start", given=json.dumps({"session_id": "s-" + source, "transcript_path": "/x/\"session_id\": \"s-9\"", "source": source}).encode())
        check("also for a resumed session, after /clear and after a compaction", sorted(os.listdir(marks)) == ["s-%s.start.json" % name for name in ("1", "clear", "compact", "resume")], os.listdir(marks))
        before = all_files()
        for given in (b"", b"not json", b'"session_id": "s-3"', b'{"session_id": "../s-3"}', b'{"session_id": "-s-3"}', b'{"session_id": "%s"}' % (b"a" * 101), b'{"session_id": 3}', b"[1]"):
            check("%r leaves no mark, and starts the reporter all the same" % given[:30], silent(hook_of(full, "start", given=given)) and all_files() == before, all_files())
        took = hook_of(full, "start", given=event[:-1] + b', "x": "' + b"a" * 3000000 + b'"}')
        check("a long input is read to its end, and its session is noted", silent(took) and json.loads(read(path))["at"] > mark["at"] and took[0] < 3, took)
        os.unlink(os.path.join(wb, "watchbill.json"))
        os.makedirs(os.path.join(wb, "bin"))
        for name in ("bin/watchbill", "watchbill.json"):  # with the launcher alone, and then with a server again
            shutil.rmtree(marks, ignore_errors=True)
            open(os.path.join(wb, name), "w").close()
            hook_of(full, "start", given=event)
            check("a start is noted only where a server is connected: %s" % name, os.path.exists(path) is (name == "watchbill.json"), all_files())
        shutil.rmtree(os.path.join(wb, "bin"))
        shutil.rmtree(marks)

        # the hook of a session that began before an update, run by /clear or a compaction
        cache = os.path.join(top, "config", "plugins", "cache", "market", "workflows-core")
        registry = os.path.join(top, "config", "plugins", "installed_plugins.json")

        def installed(version, text=None, edition=None, script=True):
            """The folder of that version, as Claude Code installs it; its script notes which one ran."""
            folder = os.path.join(cache, version)
            os.makedirs(os.path.join(folder, ".claude-plugin"), exist_ok=True)
            os.makedirs(os.path.join(folder, "scripts"), exist_ok=True)
            with open(os.path.join(folder, ".claude-plugin", "plugin.json"), "w") as fh:
                fh.write(text or '{\n  "name": "workflows-core",\n  "version": "%s",\n  "description": "x"\n}\n' % version)
            if edition:
                with open(os.path.join(folder, "edition"), "w") as fh:
                    fh.write(edition + "\n")
            if script:
                with open(os.path.join(folder, "scripts", "watchbill.py"), "w") as fh:
                    fh.write("import os\nwith open(os.environ['WATCHBILL_TEST_HOME'] + '.run', 'a') as fh:\n    fh.write('%s\\n')\n" % version)
            return folder

        def after(stands, hook, registered, newer=False, env=full):
            """(the version in the root, the version that ran) once the hook of one version has run where another stands."""
            for path in (runs, root, registry):
                if os.path.exists(path):
                    os.unlink(path)
            with open(root, "w") as fh:
                fh.write(stands + "\n")
            if registered:
                with open(registry, "w") as fh:
                    json.dump({"version": 2, "plugins": {"workflows-core@market": [{"scope": "user", "installPath": registered}]}}, fh)
                os.utime(registry, (time.time() + (60 if newer else -60),) * 2)
            took = hook_of(dict(env, CLAUDE_PLUGIN_ROOT=hook), "start", given=event)
            check("silent", silent(took), took)
            return os.path.basename(read(root).rstrip("\n")), read(runs).strip() if os.path.exists(runs) else None

        one, nine, ten = (installed(version) for version in ("1.215.9", "1.216.9", "1.216.10"))
        forked, odd, empty = installed("1.300.0", edition="Another"), installed("0.0.1-dev", '{"version": "0.0.1-dev"}'), installed("2.0.0", script=False)
        for name, given, wanted in (("an older one leaves the newer one's place, and runs its script", (ten, nine, ten), "1.216.10"), ("also by the second number", (nine, one, nine), "1.216.9"),
                                    ("a newer one takes it", (nine, ten, ten), "1.216.10"), ("a step back to an older version is followed", (ten, nine, nine), "1.216.9"),
                                    ("without a registry the versions tell", (ten, nine, None), "1.216.10"), ("a newer one whose script is gone holds nobody up", (empty, nine, ten), "1.216.9"),
                                    ("versions of two editions are not compared", (forked, nine, None), "1.216.9"), ("nor is one that is none", (ten, odd, None), "0.0.1-dev")):
            got = after(*given)
            check("the root after an update: %s" % name, got == (wanted, wanted), got)
        for name, given, wanted in (("another edition has been installed since", (forked, nine, forked), "1.300.0"), ("and this one is it", (forked, nine, nine), "1.216.9"), ("one that has no version that can be read has been passed by", (ten, odd, ten), "1.216.10"), ("between versions of one edition the numbers tell", (one, nine, ten), "1.216.9")):
            got = after(*given, newer=True)
            check("with a registry that is newer than the root: %s" % name, got == (wanted, wanted), got)
        check("handed options change nothing of it", after(ten, nine, ten, env=dict(full, SHELLOPTS="errexit:nounset:noglob:noclobber:xtrace", BASHOPTS="nullglob:failglob:nocasematch", GLOBIGNORE="*")) == ("1.216.10", "1.216.10"))
        if os.path.exists(called):
            os.unlink(called)
        check("and no program is started for it but python3, and one that moves the mark", after(ten, nine, ten, env=stubbed) == ("1.216.10", None) and read(called) == "mv\npython3\n", read(called) if os.path.exists(called) else None)
        os.unlink(called)
        with open(root, "w") as fh:
            fh.write(plugin + "\n")

        # the marks, with jq and without
        for label, env in (("jq", full), ("no jq", no_jq)):
            shutil.rmtree(marks, ignore_errors=True)
            began = time.time()
            took = hook_of(env, "mark", "end", given=event)
            path = os.path.join(marks, "s-1.end.json")
            mark = json.loads(read(path))
            check("%s: the end mark, within 300 ms" % label, silent(took) and took[0] < 0.3 * slower() and list(mark) == ["at"] and began - 0.01 <= mark["at"] <= time.time() + 0.01
                  and isinstance(mark["at"], float), (took, mark))
            check("%s: a mark is 0600, its folder 0700" % label, (os.stat(path).st_mode & 0o777, os.stat(marks).st_mode & 0o777) == (0o600, 0o700))
            for given, kind in (({"error": "rate_limit", "error_details": SECRET}, "rate_limit"), ({"error": "Not a word"}, "unknown"),
                                ({"error": "a" * 41}, "unknown"), ({}, "unknown")):
                took = hook_of(env, "mark", "failure", given=json.dumps(dict(given, session_id="s-1", last_assistant_message=SECRET)).encode())
                mark = json.loads(read(os.path.join(marks, "s-1.failure.json")))
                check("%s: the failure mark holds the word %s and nothing else of the input" % (label, kind),
                      silent(took) and sorted(mark) == ["at", "kind"] and mark["kind"] == kind, mark)
            hook_of(env, "mark", "failure", given=b'{"session_id": "s-2", "error": "overloaded"}')
            check("%s: a prompt takes its own session's failure mark" % label, silent(hook_of(env, "mark", "prompt", given=event))
                  and sorted(os.listdir(marks)) == ["s-1.end.json", "s-2.failure.json"], os.listdir(marks))
            before = all_files()
            for given in (b"", b"not json", b'"session_id": "s-3"', b'{"session_id": "../s-3"}', b'{"session_id": "-s-3"}', b'{"session_id": "_s-3"}', b'{"session_id": "%s"}' % (b"a" * 101), b'{"session_id": 3}', b"[1]"):
                results = [hook_of(env, "mark", which, given=given) for which in ("end", "failure", "prompt")]
                check("%s: %r leaves no mark" % (label, given[:30]), all(map(silent, results)) and all_files() == before, (results, all_files()))
        os.unlink(os.path.join(marks, "s-2.failure.json"))
        if os.path.exists(called):
            os.unlink(called)
        check("a prompt with no failure mark starts no process", silent(hook_of(stubbed, "mark", "prompt", given=event)) and not os.path.exists(called))
        # options that a shell hands on to every bash it starts change neither the exit code nor what is done
        handed = {"SHELLOPTS": "errexit:nounset:noglob:noclobber:xtrace", "BASHOPTS": "nullglob:failglob:nocasematch", "GLOBIGNORE": "*"}
        for label, env in (("jq", full), ("no jq", no_jq)):
            env = dict(env, **handed)
            shutil.rmtree(marks, ignore_errors=True)
            results = [hook_of(env, "mark", "end", given=event), hook_of(env, "mark", "failure", given=b'{"session_id": "s-1", "error": "NOT_A_WORD"}')]
            check("%s, handed options: the marks are written" % label, all(map(silent, results)) and sorted(os.listdir(marks)) == ["s-1.end.json", "s-1.failure.json"]
                  and json.loads(read(os.path.join(marks, "s-1.failure.json")))["kind"] == "unknown", (results, os.listdir(marks)))
            took = hook_of(env, "mark", "prompt", given=event)
            check("%s, handed options: a prompt takes the failure mark" % label, silent(took) and os.listdir(marks) == ["s-1.end.json"], (took, os.listdir(marks)))
            results = [hook_of(env, "mark", "prompt", given=event), hook_of(env, "mark", "end", given=b"not json")]
            check("%s, handed options: nothing to do is silent" % label, all(map(silent, results)), results)
        with open(root, "w") as fh:
            fh.write("/old\n")
        took = hook_of(dict(full, **handed), "start", given=event)
        check("handed options: the start notes the root and calls run", silent(took) and read(root) == plugin + "\n", (took, read(root)))
        took = [hook_of(dict(stubbed, WATCHBILL_TEST_HOME=top, **handed), *call, given=event) for call in calls]
        check("handed options: with no server all are silent", all(map(silent, took)), took)

        # a change of a file
        edits = os.path.join(wb, "watchbill", "edits")

        def change(sid="s-1", path="/home/ana/orchard-app/src/" + SECRET, key="file_path", **more):
            """What Claude Code says of one, with a file's whole text in it, which can look like a path."""
            text = '{"file_path": "/home/ana/%s/x", "session_id": "s-9"}\n' % SECRET
            return json.dumps(dict({"session_id": sid, "cwd": "/home/ana/orchard-app", "hook_event_name": "PostToolUse", "tool_name": "Edit",
                                    "tool_response": {"originalFile": text * 5}, "tool_input": {"new_string": text, key: path}}, **more)).encode() + b"\n"

        def lines(name="s-1"):
            return [json.loads(line) for line in read(os.path.join(edits, name)).splitlines()] if os.path.exists(os.path.join(edits, name)) else []

        began = time.time()
        took = hook_of(full, "mark", "edit", given=change())
        check("a change: when, and the folder, and nothing else of it", silent(took) and [line[1:] for line in lines()] == [["/home/ana/orchard-app/src"]]
              and began - 0.01 <= lines()[0][0] <= time.time() + 0.01, (took, lines()))
        check("its file is 0600, its folder 0700", (os.stat(os.path.join(edits, "s-1")).st_mode & 0o777, os.stat(edits).st_mode & 0o777) == (0o600, 0o700))
        for name, given, wanted in (("a notebook", change(path="/n/x.ipynb", key="notebook_path"), "/n"), ("a path from where the session stands", change(path="src/x"), "/home/ana/orchard-app/src"),
                                    ("a name alone", change(path="x"), "/home/ana/orchard-app"), ("a file in the root", change(path="/x"), "/"), ("an odd name", change(path='/a/\u00e9 "\n\x1f/x'), '/a/\u00e9 "\n\x1f')):
            before = lines()
            check("a change: " + name, silent(hook_of(full, "mark", "edit", given=given)) and [line[1] for line in lines()[len(before):]] == [wanted], lines()[len(before):])
        before = all_files(), lines()
        for name, env, given in (("no jq, so nobody can tell which of the texts is the path", no_jq, change()), ("no path", full, change(path="")), ("a path that is none", full, change(path=3)), ("no input of a tool", full, event),
                                 ("nothing", full, b""), ("no JSON", full, b'"file_path": "/x/y"'), ("a list", full, b"[1]"), ("no folder to count from", full, change(path="x", cwd=None)),
                                 ("nor a whole one", full, change(path="x", cwd="y")), ("a session id that leads elsewhere", full, change("../s-1")), ("none", full, change(None)), ("a folder of 1000 characters", full, change(path="/%s/x" % ("d" * 1000)))):
            check("no change is noted: " + name, silent(hook_of(env, "mark", "edit", given=given)) and (all_files(), lines()) == before, (all_files(), lines()[len(before[1]):]))
        took = hook_of(dict(full, SHELLOPTS="errexit:nounset:noglob:noclobber:xtrace", BASHOPTS="nullglob:failglob"), "mark", "edit", given=change())
        check("a change, handed options", silent(took) and len(lines()) == len(before[1]) + 1, took)
        for what in ("pipe", "link", "folder"):
            path = os.path.join(edits, "s-" + what)
            os.mkfifo(path) if what == "pipe" else os.symlink(os.path.join(wb, "elsewhere"), path) if what == "link" else os.mkdir(path)
            check("a %s in the file's place is left alone" % what, silent(hook_of(full, "mark", "edit", given=change("s-" + what))) and not os.path.exists(os.path.join(wb, "elsewhere")))
        in_time(lambda: ([("a change takes under 30 ms: %s" % label, min(hook_of(env, "mark", "edit", given=change(path="/a/" + "x" * 200, more="y" * 50000))[0] for _ in range(5)) < 0.03 * slower(), label)
                          for label, env in (("with a server", full), ("without", dict(full, WATCHBILL_TEST_HOME=top)))], []))

        # a dozen subagents at a time, while the file gets long
        with open(os.path.join(edits, "s-2"), "w") as fh:
            fh.write("".join("[%d, \"/before\"]\n" % i for i in range(930)))
        threads = [threading.Thread(target=lambda n=n: [hook_of(full, "mark", "edit", given=change("s-2", "/agent-%d/change-%d/x" % (n, i))) for i in range(10)]) for n in range(12)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        older, newer = lines("s-2.old"), lines("s-2")
        check("side by side: each line is whole, and none is lost", sorted(line[1] for line in older + newer) == sorted(["/before"] * 930 + ["/agent-%d/change-%d" % (n, i) for n in range(12) for i in range(10)]),
              (len(older), len(newer)))
        check("at a thousand the file is the older half", 1000 <= len(older) < 1100 and older[:930] == [[i, "/before"] for i in range(930)], len(older))
        with open(os.path.join(edits, "s-2"), "w") as fh:
            fh.write("".join("[%d, \"/then\"]\n" % i for i in range(999)))
        hook_of(full, "mark", "edit", given=change("s-2"))
        check("at the next thousand that half goes", len(lines("s-2.old")) == 1000 and lines("s-2.old")[0] == [0, "/then"] and not os.path.exists(os.path.join(edits, "s-2")), all_files())
        with open(os.path.join(edits, "s-2"), "w") as fh:
            fh.write("".join("[%d, \"/then\"]\n" % i for i in range(1090)))  # the hook that had to move it was ended
        for _ in range(10):
            hook_of(full, "mark", "edit", given=change("s-2"))
        check("or a hundred later", len(lines("s-2.old")) == 1100 and not os.path.exists(os.path.join(edits, "s-2")), len(lines("s-2")))
        shutil.rmtree(edits)

        # a hook reads its input away: a caller that writes a large prompt is not left with a broken pipe
        def write(env, call, given):
            child = subprocess.Popen([BASH, os.path.join(HOOKS, "watchbill-%s.sh" % call[0]), *call[1:]], env=env, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=0)
            broken, rest = False, memoryview(given)
            try:
                while rest:
                    rest = rest[child.stdin.write(rest):]
                child.stdin.close()
            except BrokenPipeError:
                broken = True
            out = child.stdout.read()
            return broken, child.wait(20), out

        os.unlink(os.path.join(marks, "s-1.end.json"))
        for size in (100, 200000, 5000000):
            large = json.dumps({"session_id": "s-1", "error": "rate_limit", "prompt": "x" * size, "tool_input": {"file_path": "/a/b"}}).encode()
            for label, env in (("no server", dict(full, WATCHBILL_TEST_HOME=top)), ("a server", full), ("no python3, no jq", no_jq)):
                for call in calls:
                    got = write(env, call, large)
                    check("%s with %s reads %d characters away" % (" ".join(call), label, size), got == (False, 0, b""), got)
        # a caller that leaves the pipe open is not waited for, and what was asked is done
        linked = os.path.join(top, "hooks")  # other cases run hooks meanwhile
        os.symlink(HOOKS, linked)

        def left_open(env, call, given):
            child = subprocess.Popen([BASH, os.path.join(linked, "watchbill-%s.sh" % call[0]), *call[1:]], env=env, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=0)
            child.stdin.write(given)
            try:
                results.append((call, child.wait(15), child.stdout.read()))
            except subprocess.TimeoutExpired:
                child.kill()
                results.append((call, "it waits", child.wait()))
            child.stdin.close()
            child.stdout.close()

        def all_left_open(*cases):
            """Side by side, since each waits for a second or two."""
            del results[:]
            threads = [threading.Thread(target=left_open, args=one) for one in cases]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
            return all(one[1:] == (0, b"") for one in results) and len(results) == len(cases)

        results, without = [], dict(full, WATCHBILL_TEST_HOME=top)
        long = json.dumps({"session_id": "s-1", "error": "rate_limit", "prompt": "x" * 20000}).encode() + b"\n"
        os.unlink(runs)
        check("an input whose end never comes: no hook waits for it", all_left_open(*[(env, call, given) for env in (without, full, no_jq) for call in calls[:3] for given in (event, long)],
                                                                                    (without, calls[3], event), (without, calls[3], long), (without, calls[4], event), (full, calls[4], change("s-5")), (full, calls[4], change("s-5", more="x" * 20000))), results)
        check("and a change is noted", len(lines("s-5")) == 2, lines("s-5"))
        check("the reporter is asked for and the marks are written all the same", read(runs) == "run\n" * 2 and sorted(os.listdir(marks)) == ["s-1.end.json", "s-1.failure.json", "s-1.start.json"], os.listdir(marks))
        check("a prompt takes the failure mark then too", all_left_open((full, calls[3], event)) and sorted(os.listdir(marks)) == ["s-1.end.json", "s-1.start.json"], (results, os.listdir(marks)))
        listed = subprocess.run(["ps", "-A", "-ww", "-o", "args="], stdout=subprocess.PIPE).stdout.decode("utf-8", "replace")
        check("and none leaves a process behind", linked not in listed, [line for line in listed.splitlines() if linked in line])

        def work_first():
            os.unlink(runs)
            child = subprocess.Popen([BASH, os.path.join(HOOKS, "watchbill-start.sh")], env=full, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)
            waits = until(lambda: os.path.exists(runs)) and child.poll() is None
            child.communicate()
            return [("the start does its work first, and reads the input away after that", waits, child.returncode)], []

        in_time(work_first)
        check("a change with a large text is noted", [line[1] for line in lines()] == ["/a"] * 3, lines())
        hook_of(full, "mark", "failure", given=event)
        got = write(full, ("mark", "prompt"), large)
        check("a large prompt takes the failure mark", got == (False, 0, b"") and "s-1.failure.json" not in os.listdir(marks), (got, os.listdir(marks)))
        shutil.rmtree(marks)
        open(marks, "w").close()  # a file where the folder belongs
        shutil.rmtree(edits)
        open(edits, "w").close()
        results = [hook_of(env, "mark", which, given=event) for env in (full, no_jq) for which in ("end", "failure", "prompt")] + [hook_of(full, "mark", "edit", given=change())]
        check("where nothing can be written the marks are silent", all(map(silent, results)), results)
        shutil.rmtree(os.path.join(wb, "watchbill"))
        open(os.path.join(wb, "watchbill"), "w").close()
        check("and so is the start", silent(hook_of(full, "start")))

    def from_a_hook():
        """From the SessionStart hook to reports at a server, with the marks and the status line's snapshot."""
        if OLD_BASH:
            return
        server = Server()
        home = Home([server], [agent("a", status="idle")])
        plugin = os.path.dirname(os.path.dirname(home.script))
        os.symlink(sys.executable, os.path.join(home.top, "bin", "python3"))
        env = dict(home.env, CLAUDE_PLUGIN_ROOT=plugin)

        def first():
            return (server.last() or {}).get("sessions", [{}])[:1] or [{}]

        def says(state):
            return until(lambda: first()[0].get("state") == state)

        check("the hook starts the reporter", hook_of(env, "start")[1:] == (0, b"") and until(lambda: sids(server.last()) == ["a"]), server.last())
        given = json.dumps({"session_id": "a", "model": {"display_name": "Opus"}, "workspace": {"current_dir": "/home/ana/lantern"}}).encode()
        line = subprocess.run([BASH, os.path.join(HERE, "statusline-command.sh")], env=dict(env, HOME=home.user), input=given, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=20)
        check("the status line's snapshot is in a report", not line.stderr and until(lambda: first()[0].get("details", {}).get("model") == "Opus"), (line, first()))
        hook_of(env, "mark", "failure", given=b'{"session_id": "a", "error": "rate_limit"}')
        check("a failure mark stops the session", says("stopped") and first()[0].get("reason") == "Usage limit", first())
        hook_of(env, "mark", "prompt", given=b'{"session_id": "a"}')
        check("a prompt takes that back", says("done"), first())
        hook_of(env, "mark", "end", given=b'{"session_id": "a"}')
        home.list()
        check("after the end mark the session is gone, and not as one that crashed", until(lambda: sids(server.last()) == []), server.last())

    def repositories():
        """From the hook on a change to what each server is told of where a session works: a person's own, and a team's, which
        must not hear of what is done beside the team's command."""
        if OLD_BASH or not shutil.which("jq"):
            return
        own, team = Server(), Server()
        home = Home([own, (team, "work", KEY)])
        env = dict(home.env, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

        def repository(name, owner="ana", **files):
            path = os.path.join(home.top, "dev", "clone-of-" + name)
            os.makedirs(os.path.join(path, ".dev-workflows"))
            for file, text in files.items():
                with open(os.path.join(path, ".dev-workflows", file + ".yml"), "w") as fh:
                    fh.write(text)
            for words in (("init", "-q", "-b", "main"), ("add", "-A"), ("-c", "user.name=Ana", "-c", "user.email=ana@example.com", "-c", "maintenance.auto=false", "commit", "-q", "--allow-empty", "-m", "x"),
                          ("remote", "add", "origin", "git@git.example.com:%s/%s.git" % (owner, name)), ("update-ref", "refs/remotes/origin/main", "HEAD")):
                subprocess.run(["git", "-C", path, *words], env=env, check=True, stdout=subprocess.DEVNULL)
            return path

        specs = repository("orchard-specs", project="id: p-orchard\nname: Orchard\nkey: ORCH\nserver: %s\n" % team.address)
        api, private = repository("bookstore-api", owner="code"), repository("private-client", owner="client")

        def changes(folder, times):
            given = json.dumps({"session_id": "a", "cwd": "/", "tool_input": {"file_path": os.path.join(folder, "x")}}).encode()
            threads = [threading.Thread(target=hook_of, args=(env, "mark", "edit"), kwargs={"given": given}) for _ in range(times)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()

        def told(server):
            """(what others may read, what the person alone may) of the last report."""
            session = ((server.last() or {}).get("sessions") or [{}])[0]
            return session.get("repo"), session.get("details", {}).get("repo")

        home.list(agent("a", cwd=specs))
        home.run()
        check("before a command the session's folder, for its person alone", until(lambda: told(own) == ("orchard-specs",) * 2) and not team.got, (told(own), team.last()))
        changes(private, 3)
        check("or where it changes files", until(lambda: told(own) == ("private-client",) * 2), told(own))
        record = os.path.join(home.home, "specs-git", "a", "implement.json")
        os.makedirs(os.path.dirname(record))
        with open(record, "w") as fh:
            json.dump({"version": 1, "session": "a", "command": "/implement", "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "specs": specs, "keys": []}, fh)
        check("a command of the team's: it is told of the session's folder, and not of what was changed before", until(lambda: told(team)[0] == "orchard-specs") and until(lambda: told(own) == ("orchard-specs", "private-client")),
              (told(own), told(team)))
        changes(api, 7)
        check("then where the command makes its changes", until(lambda: told(team)[0] == "bookstore-api" and told(own) == ("bookstore-api",) * 2), (told(own), told(team)))
        changes(private, 12)
        check("it is broken off, which nobody can see, and private work begins: that is for the person alone", until(lambda: told(own) == ("bookstore-api", "private-client")) and told(team)[0] == "bookstore-api", (told(own), told(team)))
        home.list()
        hook_of(env, "mark", "end", given=b'{"session_id": "a"}')
        check("the session is closed with its command open", until(lambda: sids(own.last()) == [] and sids(team.last()) == []), (own.last(), team.last()))
        home.list(agent("a", cwd=specs, startedAt=int(time.time() * 1000)))
        check("resumed: the team reads the same name as before", until(lambda: told(team)[0] is not None and told(own)[0] is not None) and told(team)[0] == "bookstore-api", (told(team), told(own)))
        memory, before, many = os.path.join(home.user, ".claude", "projects", "orchard", "memory"), told(own), len(own.got)
        os.makedirs(memory)
        for words in (("init", "-q", "-b", "main"), ("remote", "add", "origin", "git@git.example.com:ana/dotfiles.git")):
            subprocess.run(["git", "-C", os.path.join(home.user, ".claude"), *words], env=env, check=True, stdout=subprocess.DEVNULL)
        changes(memory, 30)
        check("files below Claude Code's own folder, which the person keeps in git, are nobody's work", until(lambda: len(own.got) > many + 2) and told(own) == before and "dotfiles" not in json.dumps(own.reports()),
              (before, told(own)))
        os.unlink(record)
        check("the command is over", until(lambda: "endedAt" in team.last()["sessions"][0].get("command", {})) and told(team)[0] == "bookstore-api", team.last())
        changes(private, 3)
        check("what is changed after it is for the person alone", until(lambda: told(own)[1] == "private-client") and told(own)[0] == "bookstore-api", told(own))
        before = len(team.got)
        check("the team hears of it in no report, and of no folder", until(lambda: len(team.got) > before + 1) and "private-client" not in json.dumps(team.reports()) and home.top not in json.dumps(team.reports())
              and told(team) == ("bookstore-api", None), team.last())
        check("with no fault", home.file("health")["fault"] is None, home.file("health"))

    # ---- all of them ----
    # the cases in this process change its environment and its modules, so they run one after another; each group of them
    # runs in a process of its own, beside the others and the cases that start reporters
    groups = {"a-day": (a_day,),
              "lines": (no_goodbye_loop, a_line_that_is_busy, leaves_while_away, a_lock_without_a_version, a_reading_hangs, ends_while_a_line_sends, another_scope_while_it_reads),
              "hooks": (hooks,),
              "rest": (times_of_reports, not_tried_yet, stopped_and_paused, at_once, sleeps, errors, full_disk, damaged_state, whose_account, another_sign_in, few_writes, reads_once_more, a_new_id, ends_early, what_is_read, what_another_one_needs, small_parts)}
    def case(run, *args):
        try:
            run(*args)
        except BaseException:
            check("%s came to its end" % run.__name__, False, traceback.format_exc()[-1200:])

    envs = ("WATCHBILL_TEST_HOME", "WATCHBILL_TEST_TIMES", "CLAUDE_CONFIG_DIR", "AI_MACHINE_NAME", "AI_CONTAINER_NAME", "AI_CONTAINER_VERSION", "DEV_CONTAINER_MODE", "HOME")
    before, hook = {name: os.environ.pop(name, None) for name in envs}, threading.excepthook
    os.environ["HOME"] = os.path.join(temp, "nobody")  # nothing of the person's own is read
    os.environ["AI_MACHINE_NAME"] = "workstation"  # without it a container is no machine
    os.mkdir(os.environ["HOME"])
    try:
        if group is None:
            case(first_starts)
            children = {name: subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), "--selftest", name], stdin=subprocess.DEVNULL,
                                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for name in groups}
            beside = [(outlives_its_caller,), (a_group_of_containers,), (a_change_arrives,), (killed_hard,), (no_session,), (started_by_a_program,), (not_on_the_list,), (a_session_comes_late,), (signals, signal.SIGTERM), (signals, signal.SIGINT), (signals, signal.SIGHUP), (a_logout,),
                      (newer_version,), (an_old_one_that_stays,), (no_lock,), (no_list,), (claude_hangs,), (other_servers,), (from_a_hook,), (repositories,)]
            threads = [threading.Thread(target=case, args=one, daemon=True) for one in beside]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(150)
            check("every case is over", not any(thread.is_alive() for thread in threads))
            for name, child in children.items():
                out = b""
                try:
                    out = child.communicate(timeout=180)[0]
                    got = json.loads(out.splitlines()[-1])
                    with counting:
                        ran[0] += got["ran"]
                        failed.extend(got["failed"])
                except (subprocess.TimeoutExpired, ValueError, KeyError, IndexError):
                    child.kill()
                    check("the cases of the group %s came to their end" % name, False, out[-1200:])
        else:
            for run in groups[group]:
                case(run)
        # the key stands in the configuration alone
        found = []
        for folder, _, files in os.walk(temp):
            for name in files:
                with open(os.path.join(folder, name), "rb") as fh:
                    data = fh.read()
                if name != "watchbill.json" and KEY.encode() in data or name != ".claude.json" and (SECRET.encode() in data or ADDRESS.encode() in data):
                    found.append(os.path.join(folder, name))
        check("the key is in no file but the configuration", not found, found)
        check("nor in an argument or an output", (outputs or group) and not [text for text in outputs if KEY in text or SECRET in text or ADDRESS in text])
    finally:
        threading.excepthook = hook
        for home in homes:
            case(home.clean)
        for one, home in made:
            os.environ["WATCHBILL_TEST_HOME"] = home
            one.held.release()
            for path in glob.glob(store.lock_path(getattr(one, "instance", "host"))[:-len("lock")] + "*"):
                os.unlink(path)
        for name, value in before.items():
            os.environ.pop(name, None)
            if value is not None:
                os.environ[name] = value
        for stop in stops:
            stop()
        shutil.rmtree(temp, ignore_errors=True)
    if group:
        print(json.dumps({"ran": ran[0], "failed": failed}))
        return 1 if failed else 0
    for line in failed:
        print("FAIL " + line[:1500])
    print("watchbill.py: %d checks, %d failed" % (ran[0], len(failed)))
    return 1 if failed else 0


def main(argv):
    if argv == ["run"]:
        start()
        return 0
    if argv == ["run", "--here"]:
        os._exit(here())  # no thread that hangs holds the end up
    if argv[:1] == ["--selftest"] and len(argv) <= 2:  # the second word is the self-test's own, for a group of its cases
        return selftest(*argv[1:])
    return _load("watchbill_connect").main(argv)  # what a person types


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
