#!/usr/bin/env python3
"""watchbill_send.py — the reporter's line to one Watchbill server: it sends the newest report, tries again while the
server is away, and gives the server's key to nobody else. docs/api.md in shipwright-watchbill is what it speaks.

  watchbill_send.py --selftest

The reporter's other scripts load it by path. It reads no file and writes none. Of the other scripts it loads
watchbill_report.py, for encode.

  may_reach(address)              None where the address may be sent to, or why not, in words for a person
  ask_versions(address, seconds, version)
                                  the report versions the server knows; OSError, with words for a person, where it cannot
                                  say. version is the reporter's own, as for Line
  Line(server, version, ...)      a daemon thread, one for each server, so that one that hangs holds up no other

Line(server, version, *, number, trying, accepted, outdated, clock=time.time, wait=None, random=random.random, seconds=10,
     fresh=120)
  server                          as watchbill_store.servers() gives it: {"address", "key", "receives"}
  number() -> int                 the next seq; asked anew for each report that is to go out, so that none repeats one
  trying(address, report)         right before a report goes out, as it does, its seq in it. Neither is called before the
                                  connection stands, so not for a server that is not reached
  accepted(address, report, at)   after an answer 200 that is not stale; health() says so already
  outdated(address)               a report came back stale: the owner has to take a new reporter id
  put(report, at=None)            the newest report that waits; takes the place of one that waits already, also where a try
                                  is under way: what goes out is the newest one at the moment when the connection stands.
                                  put(None): none waits any more, and such a try sends nothing. at: when what the report
                                  says was true, now where nothing is given
  finish(report, seconds)         the last report: tried at once, again while it may still help, for seconds at most;
                                  whether it was accepted. The line ends with it. finish(None, 0) ends the line with
                                  nothing sent, and breaks off a try that is under way
  health()                        {"ok_at": float | None, "error": str | None, "status": {project id: status}}

The four calls come from the line's own thread, with no lock of the line held. An exception in one counts as a failed try,
but for Kept from number or trying: then the report is dropped, and a last one ends the line at once.
A report that was put is not changed: what goes out is a copy with its seq. clock, wait(event, seconds), random,
seconds, the time of one call, and fresh are for the self-test.

A report goes out within FRESH_SECONDS of its `at`, or never: where the machine slept, or the owner has put nothing since,
it is dropped, and the line waits for the next one.

Where a report is not accepted:

  no connection, no answer, a redirect, 500   tried again after 5, 10, 20, ... seconds, at most 300
  429                                         after Retry-After, 1 to 300 seconds, else 60
  401                                         every 300 seconds; a new key makes a new line, which the owner does
  400, 403, 413, 415                          the report is dropped; the next one goes 30 seconds later at the earliest
  `versions` without this one                 the line stops and asks ask_versions every 10 minutes; once the version is
                                              known again, it goes on with the newest report
  stale                                       outdated(), and the growing wait; what waited before that call is dropped,
                                              since it has the old id, and what is put during it is kept
  a key that no header takes                  nothing is sent; a new key makes a new line

Each of these waits has up to a tenth added at random. Where the clock jumps forward, as after a sleep, the next try
comes at once; where it is set back, no wait grows.

A call, from the lookup of the name to the end of the answer, has 10 seconds, and 64 KB of an answer are read. https is
checked against the name of the address with Python's default context. http goes only to this machine and a home network
(HOME_NETWORKS), and where every address of the name is one of them. The name is looked up before each send, and the
connection goes to an address of that lookup: it is not looked up a second time. A lookup that does not return is given
up after 5 minutes and another one begins, with at most 3 given-up ones left behind for one name. A redirect is not
followed. No proxy is used, whatever HTTP_PROXY, HTTPS_PROXY or ALL_PROXY say: the key goes to the server's own address
alone.

No word of health() and no exception holds the key or the address, and nothing that the server wrote, but for the field
of a 400 where it looks like one, and the status of a project that the report named.

--selftest exits 0 when every case passes and 1 otherwise. It starts its own servers on 127.0.0.1, looks no name up, and
makes its certificates with openssl, where that is installed. Python standard library only, 3.9 on, Linux and macOS.
"""

from __future__ import annotations

import errno
import http.client
import importlib.util
import ipaddress
import itertools
import json
import os
import random as randomness
import re
import select
import socket
import ssl
import sys
import threading
import time
import urllib.parse

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

VERSION = 1  # the contract's v of the reports that watchbill_report.py writes
CALL_SECONDS = 10
MOST_ANSWER = 64 * 1024
FIRST_WAIT, LONGEST_WAIT = 5, 300
REFUSED_KEY_WAIT = 300
AFTER_DROP_WAIT = 30
FRESH_SECONDS = 120  # a report that was true longer ago than this is not sent: two minutes are what a server waits for one
VERSIONS_WAIT = 600  # until a line that stopped for the versions asks again
LOOKUP_AGAIN = 300   # a lookup older than this is given up, and another one begins
MOST_ABANDONED = 3   # threads of given-up lookups, for one name
USUAL_RETRY = 60     # where Retry-After says nothing of use
LAST_AGAIN = 1       # between two tries of the last report
JUMP_LOOK = 1.0      # how often a waiting line looks at the clock
MOST_ADDRESSES = 8   # of one name, that are tried
STATUSES = ("member", "pending", "removed")
HOME_NETWORKS = tuple(ipaddress.ip_network(net) for net in (
    "127.0.0.0/8", "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "::1/128", "fc00::/7", "fe80::/10"))
FIELD_RE = re.compile(r"[A-Za-z0-9.\[\]_]{1,100}")
PRINTABLE_RE = re.compile(r"[!-~]+")

NO_ADDRESS = "This is no address of a server"
NOT_OVER_HTTP = "Over http only this machine and a home network are reached, and this address is outside them: use https"
NO_NAME = "The server's name cannot be found"
NO_SERVER = "The server cannot be reached"
NO_ANSWER = "The server did not answer in time"
BAD_CERTIFICATE = "The server's certificate is not valid for this address"
NO_TLS = "No secure connection to the server could be made"
SOMETHING_ELSE = "Something else answers at this address"
NO_LOOKUP = "The name of the server could not be looked up"
BAD_KEY = "The key cannot be used as it stands in the configuration"
REDIRECT = "The address redirects elsewhere, which is not followed"
NO_KEY = "The server does not take this key"
TOO_MANY = "The server says that there are too many calls"
SERVER_ERROR = "The server has an error of its own"
UPDATE = "The server does not take version %d of the report: the server or this reporter needs an update" % VERSION
STALE = "The server knows newer reports of this machine: this reporter starts anew"
REFUSED = {400: "The server refused a report", 403: "The server refused a report as a call of another website",
           413: "The server refused a report as too large", 415: "The server refused the form of a report"}


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


reports = _load("watchbill_report")  # at the start, not with the first report: an update can take the folder away

_getaddrinfo = socket.getaddrinfo  # the self-test puts stand-ins here and below
_context = ssl.create_default_context
_lookup_thread = threading.Thread  # of a lookup
_lookup_clock = time.monotonic     # for the age of one
_lookups, _lookups_lock = {}, threading.Lock()
_numbers = itertools.count(1)


class _Failed(Exception):
    """A call that did not come to an answer; its one argument is what to tell a person."""


class _Withdrawn(Exception):
    """The connection stands, and there is no report that may go out: no try that failed."""


class Kept(Exception):
    """number() or trying() raises it where the report is not to go out after all: it is dropped, and that is no failure."""


class _Theirs(Exception):
    """A call of the owner's raised an exception; its one argument is that one's type."""


class _Call:
    """The time one call has, and the way to break it off from another thread."""

    def __init__(self, seconds):
        self.deadline = time.monotonic() + seconds
        self.over = threading.Event()
        self._lock, self._held, self._paused_at = threading.Lock(), None, None
        self._set_timer()

    def _set_timer(self):
        self._timer = threading.Timer(max(0, self.deadline - time.monotonic()), self.cut)
        self._timer.daemon = True
        self._timer.start()

    def pause(self):
        """Its time stands until resume(): the owner is at work."""
        self._timer.cancel()
        self._paused_at = time.monotonic()

    def resume(self, latest=None):
        """latest: when it is over in any case."""
        self.deadline += time.monotonic() - self._paused_at
        if latest is not None:
            self.deadline = min(self.deadline, latest)
        self._set_timer()

    def left(self):
        left = self.deadline - time.monotonic()
        if left <= 0 or self.over.is_set():
            raise _Failed(NO_ANSWER)
        return left

    def hold(self, sock):
        """Keeps a second handle on the connection: TLS takes the first one over."""
        with self._lock:
            self._held = sock.dup()
        self.left()

    def cut(self):
        self.over.set()
        with self._lock:
            if self._held:
                try:
                    self._held.shutdown(socket.SHUT_RDWR)  # wakes whatever reads or writes it
                except OSError:
                    pass

    def end(self):
        self._timer.cancel()
        with self._lock:
            if self._held:
                self._held.close()
                self._held = None


def _parts(address):
    """(scheme, host, port, path) of an address, or None."""
    if not isinstance(address, str) or not PRINTABLE_RE.fullmatch(address):
        return None
    try:
        split = urllib.parse.urlsplit(address)
        host, port = split.hostname, split.port
    except ValueError:
        return None
    scheme = split.scheme.lower()
    if scheme not in ("http", "https") or not host or "@" in split.netloc or "?" in address or "#" in address:
        return None
    default = 443 if scheme == "https" else 80
    return scheme, host.replace("%25", "%"), default if port is None else port, split.path.rstrip("/")


def _begin_lookup(host, port, held):
    """Starts a lookup and puts it into held, its name's list, under _lookups_lock. RuntimeError where no thread starts."""
    entry = (threading.Event(), [], _lookup_clock())

    def look(ask=_getaddrinfo):
        try:
            entry[1].extend(ask(host, port, 0, socket.SOCK_STREAM))
        except Exception:
            pass
        finally:
            with _lookups_lock:
                held.remove(entry)  # its own entry alone: a later one may be under way
            entry[0].set()

    held.append(entry)
    try:
        _lookup_thread(target=look, name="watchbill-lookup", daemon=True).start()
    except RuntimeError:
        held.remove(entry)
        raise


def _lookup(host, port, call):
    """What the system says the name stands for. A lookup has no time limit of its own, so it runs in a thread; one that
    hangs is waited for again by the next call. After LOOKUP_AGAIN seconds it is given up and another one begins, as long
    as no more than MOST_ABANDONED threads of the name are left behind: a lookup that never returns cuts no server off."""
    with _lookups_lock:
        held = _lookups.setdefault((host, port), [])  # the threads of this name, the one that is waited for last
        if not held or (_lookup_clock() - held[-1][2] >= LOOKUP_AGAIN and len(held) <= MOST_ABANDONED):
            try:
                _begin_lookup(host, port, held)
            except RuntimeError:
                raise _Failed(NO_LOOKUP) from None
        done, found, _ = held[-1]
    try:
        while not done.wait(min(0.05, call.left())):
            pass
    except _Failed:
        raise _Failed(NO_LOOKUP) from None
    if not found:
        raise _Failed(NO_NAME)
    return found


def _at_home(ip):
    try:
        ip = ipaddress.ip_address(ip.split("%")[0])
    except ValueError:
        return False
    ip = getattr(ip, "ipv4_mapped", None) or ip
    return any(ip.version == net.version and ip in net for net in HOME_NETWORKS)


def _checked(address, call):
    """(parts of the address, what its name stands for), where it may be sent to: what is checked here is what is then
    connected to."""
    parts = _parts(address)
    if not parts:
        raise _Failed(NO_ADDRESS)
    found = _lookup(parts[1], parts[2], call)
    if parts[0] == "http" and not all(_at_home(entry[4][0]) for entry in found):
        raise _Failed(NOT_OVER_HTTP)
    return parts, found


def may_reach(address):
    """None, or why the address is not sent to. An https address is not looked up: its certificate is what counts."""
    parts = _parts(address)
    if not parts:
        return NO_ADDRESS
    if parts[0] == "https":
        return None
    call = _Call(CALL_SECONDS)
    try:
        _checked(address, call)
    except _Failed as failed:
        return failed.args[0]
    finally:
        call.end()
    return None


def _open(entry, until, call):
    """A connection to one looked-up address. It is waited for in small steps, so that a cut reaches it."""
    family, kind, proto, _, where = entry
    sock = socket.socket(family, kind, proto)
    try:
        sock.setblocking(False)
        error = sock.connect_ex(where)
        if error not in (0, errno.EINPROGRESS, errno.EWOULDBLOCK):
            raise OSError(error, "not connected")
        while not select.select([], [sock], [], 0.05)[1]:
            call.left()
            if time.monotonic() >= until:
                raise OSError(errno.ETIMEDOUT, "not connected")
        error = sock.getsockopt(socket.SOL_SOCKET, socket.SO_ERROR)
        if error:
            raise OSError(error, "not connected")
        sock.settimeout(call.left())
    except BaseException:
        sock.close()
        raise
    return sock


def _connect(found, call):
    found = found[:MOST_ADDRESSES]
    for number, entry in enumerate(found):
        try:
            return _open(entry, time.monotonic() + call.left() / (len(found) - number), call)
        except OSError:
            pass
    call.left()
    raise _Failed(NO_SERVER)


def _exchange(address, method, path, headers, body, call):
    """(status, headers, body) of one request to the server at address. body: the bytes, or a call that gives them once the
    connection stands."""
    (scheme, host, port, base), found = _checked(address, call)
    sock = _connect(found, call)
    connection = http.client.HTTPConnection(host, port)  # it connects nowhere itself: the socket is given to it
    try:
        call.hold(sock)
        if scheme == "https":
            connection.default_port = 443  # so that the Host header names no port that goes without saying
            sock = _context().wrap_socket(sock, server_hostname=host)
        connection.sock, connection.auto_open = sock, 0  # never a connection by the name: it was looked up once
        if callable(body):
            body = body()
        try:
            connection.request(method, base + path, body=body, headers=dict(headers, Connection="close"))
        except OSError as error:
            try:
                response = connection.getresponse()  # a server may answer and close before it has read all
            except Exception:
                raise error
        else:
            response = connection.getresponse()
        with response:
            answer = response.read(MOST_ANSWER + 1)
        call.left()  # an answer that was cut off can look like a whole one
        if len(answer) > MOST_ANSWER:
            raise _Failed(SOMETHING_ELSE)
        return response.status, response.headers, answer
    finally:
        connection.close()
        sock.close()


def _request(address, method, path, headers, body, call):
    """_exchange, with every failure as _Failed in our own words: an exception's text can hold what was sent."""
    try:
        return _exchange(address, method, path, headers, body, call)
    except _Failed as failed:
        words = failed.args[0]
    except (_Withdrawn, _Theirs):
        raise
    except ssl.SSLCertVerificationError:
        words = BAD_CERTIFICATE
    except ssl.SSLError:
        words = NO_TLS
    except (socket.timeout, TimeoutError):
        words = NO_ANSWER
    except http.client.RemoteDisconnected:
        words = NO_SERVER
    except http.client.HTTPException:
        words = SOMETHING_ELSE
    except OSError:
        words = NO_SERVER
    except Exception as error:
        words = "The call failed (%s)" % type(error).__name__
    raise _Failed(NO_ANSWER if call.over.is_set() and words != NO_LOOKUP else words)


def _object(answer):
    """The JSON object of an answer, or {}."""
    try:
        value = json.loads(answer.decode("utf-8"))
    except (ValueError, RecursionError):
        return {}
    return value if isinstance(value, dict) else {}


def _versions(value):
    found = value.get("versions")
    if not isinstance(found, list) or not all(type(v) is int for v in found):
        return None
    return found


def _agent(version):
    return "watchbill-reporter/%s" % version


def ask_versions(address, seconds, version):
    """The versions of the report that the server knows. It needs no key. version: the reporter's own, for the server's log."""
    call = _Call(seconds)
    try:
        status, _, answer = _request(address, "GET", "/api/v1/start", {"User-Agent": _agent(version)}, None, call)
        found = _versions(_object(answer)) if status == 200 else None
        words = None if found is not None else _status_words(status)
    except _Failed as failed:
        words = failed.args[0]
    finally:
        call.end()
    if words:
        raise OSError(words)
    return found


def _retry_after(text):
    text = (text or "").strip()
    seconds = int(text) if re.fullmatch(r"[0-9]{1,4}", text) else 0
    return seconds if 1 <= seconds <= LONGEST_WAIT else USUAL_RETRY


def _status_words(status):
    """What to say of a status that no rule of its own covers."""
    if status == 429:
        return TOO_MANY
    return REDIRECT if 300 <= status < 400 else SERVER_ERROR if status >= 500 else SOMETHING_ELSE


class Line(threading.Thread):
    """The line to one server: see the module's docstring."""

    def __init__(self, server, version, *, number, trying, accepted, outdated,
                 clock=time.time, wait=None, random=randomness.random, seconds=CALL_SECONDS, fresh=FRESH_SECONDS):
        super().__init__(name="watchbill-line-%d" % next(_numbers), daemon=True)
        self._address, self._key = server["address"], server["key"]
        self._version = version
        self._number, self._trying, self._accepted, self._outdated = number, trying, accepted, outdated
        self._clock, self._sleeper, self._random, self._seconds = clock, wait or threading.Event.wait, random, seconds
        self._lock, self._wake, self._done = threading.Lock(), threading.Event(), threading.Event()
        self._fresh = fresh
        self._pending, self._serial = None, 0   # (the report that waits, when it was true), and how many were put
        self._final = self._current = None      # (the last report, when it was true, its deadline); the _Call under way
        self._fails, self._hold, self._held_at = 0, 0.0, clock()
        self._closed, self._last_ok = False, False   # closed: the server takes no report of this version, for now
        self._ok_at, self._error, self._status = None, None, {}

    # ==== for the owner ====

    def put(self, report, at=None):
        with self._lock:
            if self._final is None:
                self._pending = None if report is None else (report, self._clock() if at is None else at)
                self._serial += 1
        self._wake.set()

    def health(self):
        with self._lock:
            return {"ok_at": self._ok_at, "error": self._error, "status": dict(self._status)}

    def finish(self, report, seconds):
        if not self.is_alive():
            return False
        with self._lock:
            if self._final is None:
                self._final = (report, self._clock(), time.monotonic() + seconds)
                if self._current:
                    self._current.cut()  # its report is older than this one
            closed = self._closed
        self._wake.set()
        if closed:
            return False  # nothing is sent, also where the line is just asking for the versions
        self._done.wait(max(0, seconds))
        return self._last_ok

    # ==== the line's own thread ====

    def run(self):
        try:
            while True:
                with self._lock:
                    self._wake.clear()
                    if self._pending and not self._is_fresh(self._pending[1]):
                        self._pending = None  # the machine slept, or nothing newer came for long
                    final, waits = self._final, self._pending
                if final:
                    return self._send_last(final)
                if waits is None and not self._closed:
                    self._sleeper(self._wake, None)
                    continue
                left = self._remaining()
                if left > 0:
                    self._sleeper(self._wake, min(left, JUMP_LOOK))
                elif self._closed:
                    self._ask_again()
                else:
                    self._attempt()
        finally:
            self._done.set()

    def _is_fresh(self, at):
        return abs(self._clock() - at) <= self._fresh  # a clock that was set back says nothing of the age

    def _newest(self, last):
        """(the report that may go out now, its number), or _Withdrawn where there is none. last is what finish has given,
        which has no number, or None for the report that waits."""
        with self._lock:
            waits, serial = (last, None) if last else (None if self._final else self._pending, self._serial)
            if not waits or not self._is_fresh(waits[1]):
                raise _Withdrawn()
            return waits[0], serial

    def _compose(self, last, call):
        """(the report as it goes out, its number, its bytes), once the connection stands: the newest there is, with a seq
        of its own. Where a newer one was put while the owner was told of it, that one. What the owner takes is not of the
        call's time."""
        while True:
            report, serial = self._newest(last)
            call.pause()
            try:
                sent = dict(report, reporter=dict(report["reporter"], seq=self._number()))
                self._trying(self._address, sent)
                body = reports.encode(sent)
            except Kept:
                self._settle(serial)
                raise _Withdrawn() from None
            except BaseException as error:
                raise _Theirs(type(error).__name__) from None
            finally:
                call.resume(last and last[2])
            if self._newest(last)[1] == serial:
                call.left()  # of the last report's time the owner may have taken all
                return sent, serial, body

    def _remaining(self):
        """How long no try is to be made. It goes by the clock, which runs on while the machine sleeps."""
        now = self._clock()
        self._hold = max(0.0, self._hold - max(0.0, now - self._held_at))
        self._held_at = now
        return self._hold

    def _wait_for(self, seconds):
        self._hold, self._held_at = seconds * (1 + 0.1 * self._random()), self._clock()

    def _ask_again(self):
        """Whether a server that did not know our version does by now: it may have been rolled back for a while."""
        try:
            known = VERSION in ask_versions(self._address, self._seconds, self._version)
        except Exception:  # away, or no thread for the time limit
            known = False
        if not known:
            return self._wait_for(VERSIONS_WAIT)
        self._fails, self._hold = 0, 0.0
        with self._lock:
            if self._final is None:  # else finish has said that the last report does not go out
                self._closed, self._error = False, None

    def _send_last(self, last):
        deadline = last[2]
        while not self._closed:
            if deadline <= time.monotonic():
                return
            outcome, pause = self._attempt(last)
            self._last_ok = outcome == "accepted"
            if outcome != "again" or pause >= deadline - time.monotonic():
                return
            time.sleep(pause)

    def _attempt(self, last=None):
        """One try, with the newest report or with the last one: ("accepted" | "again" | "no", how long the last report
        waits for another try)."""
        try:
            return self._try(last)
        except _Withdrawn:
            return "no", 0
        except _Theirs as theirs:
            kind = theirs.args[0]
        except BaseException as error:  # a fault here: the thread goes on
            kind = type(error).__name__
        return self._failed("The reporter has an error (%s)" % kind)

    def _failed(self, words, seconds=None, pause=None):
        self._fails += 1
        self._wait_for(seconds if seconds is not None else min(LONGEST_WAIT, FIRST_WAIT * 2 ** min(self._fails - 1, 16)))
        with self._lock:
            self._error = words
        return "again", LAST_AGAIN if pause is None else pause

    def _settle(self, serial):
        """The report is done with: it waits no more, unless another one was put meanwhile."""
        with self._lock:
            if serial == self._serial:
                self._pending = None

    def _try(self, last):
        if not PRINTABLE_RE.fullmatch(self._key):  # no header takes it: only a new line, with a new key, can send
            self._failed(BAD_KEY, REFUSED_KEY_WAIT)
            return "no", 0
        headers = {"Authorization": "Bearer " + self._key, "Content-Type": "application/json", "User-Agent": _agent(self._version)}
        call = _Call(min(self._seconds, last[2] - time.monotonic()) if last else self._seconds)
        with self._lock:
            if not last and self._final:  # finish came meanwhile
                call.end()
                return "no", 0
            self._current = call
        gone = []  # what _compose gave

        def body():
            gone.extend(self._compose(last, call))
            return gone[2]

        try:
            status, answered, answer = _request(self._address, "POST", "/api/v1/report", headers, body, call)
        except _Failed as failed:
            return self._failed(failed.args[0])
        finally:
            with self._lock:
                self._current = None
            call.end()
        sent, serial, _ = gone
        value = _object(answer)
        if status == 200:
            if value.get("ok") is not True or not isinstance(value.get("projects"), list):
                return self._failed(SOMETHING_ELSE)
            if value.get("stale") is True:
                # each try has a fresh seq and one is under way at a time, so this is the answer to the newest report
                with self._lock:
                    self._error, before = STALE, self._serial
                self._outdated(self._address)  # where it raises, the report is kept
                self._settle(before)  # what waited has the old id; what the owner put during the call stays
                self._failed(STALE)
                return "no", 0
            answered_at = self._clock()
            # the ids that we sent and the words of the format alone: nothing else of the server's is kept
            named = {p.get("id") for p in sent.get("projects", ())}
            status_of = {p["id"]: p["status"] for p in value["projects"] if isinstance(p, dict)
                         and isinstance(p.get("id"), str) and p["id"] in named and p.get("status") in STATUSES}
            with self._lock:
                self._ok_at, self._error, self._status = answered_at, None, status_of
            self._accepted(self._address, sent, answered_at)  # who is told of it finds it in health() already
            self._fails, self._hold = 0, 0.0
            self._settle(serial)
            return "accepted", 0
        if status == 400 and _versions(value) is not None and VERSION not in _versions(value):
            self._wait_for(VERSIONS_WAIT)
            with self._lock:
                self._closed, self._error = True, UPDATE  # the newest report goes once the version is known again
            return "no", 0
        if status in REFUSED:
            words, field = REFUSED[status], value.get("field")
            if (status == 400 and isinstance(field, str) and FIELD_RE.fullmatch(field)
                    and self._key not in field and not (len(field) >= 8 and field in self._key)):  # no key, and no long piece of it
                words += ": field " + field
            with self._lock:
                self._error = words
            self._wait_for(AFTER_DROP_WAIT)
            self._settle(serial)
            return "no", 0
        if status == 401:
            self._failed(NO_KEY, REFUSED_KEY_WAIT)
            return "no", 0
        if status == 429:
            after = _retry_after(answered.get("Retry-After"))
            return self._failed(TOO_MANY, after, after)
        return self._failed(_status_words(status))


# ==== selftest ====

def selftest():
    import contextlib
    import http.server
    import shutil
    import subprocess
    import tempfile
    import traceback

    global _getaddrinfo, _context, _lookup_thread, _lookup_clock, LAST_AGAIN
    failed, ran, said, counting = [], [0], [], threading.Lock()
    saved = _getaddrinfo, _context, _lookup_thread, _lookup_clock, LAST_AGAIN, threading.excepthook
    KEY = "wbk_example_not_a_real_key_0123456789"
    ORCHARD = "3f2b8c1a-6d4e-4f0a-9b7c-2e5a1d8c4b10"
    stops = []

    def check(name, ok, seen=""):
        with counting:
            ran[0] += 1
        if not ok:
            failed.append("%s: %r" % (name, seen))

    def until(what, seconds=3.0):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if what():
                return True
            time.sleep(0.005)
        return False

    # ---- names: nothing is looked up outside ----
    names, asked = {}, []

    def lookup(host, port, family=0, kind=0, *rest):
        asked.append(host)
        answers = names.get(host)
        if answers is None:
            return socket.getaddrinfo(host, port, family, kind, 0, socket.AI_NUMERICHOST)
        if callable(answers):
            answers = answers()
        out = []
        for ip in answers:
            out.extend(socket.getaddrinfo(ip, port, family, kind, 0, socket.AI_NUMERICHOST))
        return out

    names["localhost"] = ["127.0.0.1"]
    _getaddrinfo = lookup
    later = 0.0  # by how much the age of a lookup is ahead
    _lookup_clock = lambda: time.monotonic() + later
    without_threads = set()

    def thread_or_none(**words):
        if threading.get_ident() in without_threads:
            raise RuntimeError("can't start new thread")
        return threading.Thread(**words)

    _lookup_thread = thread_or_none

    # ---- servers ----
    class Server:
        """answers: a list of (status, headers, body) used one by one, the last one for ever; or a call of the request."""

        def __init__(self, answers=None, tls=None):
            self.got, self.answers = [], answers or [OK]
            outer = self

            class Handler(http.server.BaseHTTPRequestHandler):
                def log_message(self, *args):
                    pass

                def do_GET(self):
                    self.do_POST()

                def do_POST(self):
                    body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                    got = {"path": self.path, "headers": dict(self.headers), "body": body, "method": self.command}
                    outer.got.append(got)
                    answer = outer.answers
                    if not callable(answer):
                        answer = answer.pop(0) if len(answer) > 1 else answer[0]
                    else:
                        answer = answer(got)
                    status, headers, data = answer
                    if not isinstance(data, bytes):
                        data = json.dumps(data).encode()
                    self.send_response(status)
                    for name, value in headers.items():
                        self.send_header(name, value)
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)

            class Http(http.server.ThreadingHTTPServer):
                daemon_threads = True

                def handle_error(self, request, address):
                    pass

            self.httpd = Http(("127.0.0.1", 0), Handler)
            if tls:
                context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                context.load_cert_chain(*tls)
                self.httpd.socket = context.wrap_socket(self.httpd.socket, server_side=True)
            self.port = self.httpd.server_address[1]
            self.address = "%s://127.0.0.1:%d" % ("https" if tls else "http", self.port)
            threading.Thread(target=self.httpd.serve_forever, args=(0.02,), daemon=True).start()
            stops.append(self.stop)

        def stop(self):
            self.httpd.shutdown()
            self.httpd.server_close()

        def seqs(self):
            return [json.loads(g["body"])["reporter"]["seq"] for g in self.got]

    OK = (200, {}, {"ok": True, "projects": [{"id": ORCHARD, "status": "member"}]})
    STALE_ANSWER = (200, {}, {"ok": True, "stale": True, "projects": []})

    class Raw:
        """A server that takes connections and answers nothing, or one byte at a time."""

        def __init__(self, drip=None):
            self.sock, self.drip, self.taken, self.ended = socket.socket(), drip, [], threading.Event()
            self.sock.bind(("127.0.0.1", 0))
            self.sock.listen(16)
            self.address = "http://127.0.0.1:%d" % self.sock.getsockname()[1]
            threading.Thread(target=self.serve, daemon=True).start()
            stops.append(self.stop)

        def serve(self):
            while True:
                try:
                    client = self.sock.accept()[0]
                except OSError:
                    return
                self.taken.append(client)
                if self.drip:
                    threading.Thread(target=self.feed, args=(client,), daemon=True).start()

        def feed(self, client):
            try:
                client.sendall(self.drip[0])
                for byte in self.drip[1]:
                    if self.ended.wait(0.05):
                        return
                    client.sendall(bytes([byte]))
            except OSError:
                pass

        def stop(self):
            self.ended.set()
            for sock in [self.sock] + self.taken:
                sock.close()

    def refusing():
        """An address where nothing listens: the port is held, and not listened on."""
        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        stops.append(sock.close)
        return "http://127.0.0.1:%d" % sock.getsockname()[1]

    # ---- a line and its owner ----
    def report(mark="a"):
        return {"v": 1, "reporter": {"id": "00000000-0000-4000-8000-000000000001", "seq": 0, "version": "1.2.3",
                                     "scope": "work", "mark": mark},
                "projects": [{"id": ORCHARD, "name": "Orchard"}], "sessions": [], "ended": []}

    class Clock:
        def __init__(self):
            self.at, self.waits = 1000.0, []

        def __call__(self):
            return self.at

        def wait(self, event, seconds):
            if event.is_set():
                return
            if seconds is None:
                event.wait(0.01)
            else:
                self.at += seconds
                time.sleep(0)

    class Still(Clock):
        """A clock that stands, until the case moves it."""

        def wait(self, event, seconds):
            if seconds is not None:
                self.waits.append(seconds)
            event.wait(0.005)

    class Owner:
        def __init__(self, address, clock=None, key=KEY, random=lambda: 0.0, seconds=3, fresh=float("inf"), **calls):
            self.seq, self.tried, self.times, self.taken, self.stale, self.waited = 0, [], [], [], [], []
            self.known = []  # the health at each call of accepted
            self.clock = clock

            def rolled():  # asked for with each wait, so once for each try that failed
                self.waited.append((clock or time.time)())
                return random()

            extra = {"clock": clock, "wait": clock.wait} if clock else {}
            mine = {"number": self.number, "trying": self.trying, "accepted": self.accepted, "outdated": self.stale.append}
            mine.update(calls)
            self.line = Line({"address": address, "key": key, "receives": "work"}, "1.2.3", random=rolled, seconds=seconds,
                             fresh=fresh, **mine, **extra)
            self.line.start()
            said.extend((repr(self.line), str(self.line), self.line.name))

        def number(self):
            self.seq += 1
            self.times.append((self.clock or time.time)())
            return self.seq

        def trying(self, address, sent):
            self.tried.append((address, sent))

        def accepted(self, address, sent, at):
            self.known.append(self.line.health())
            self.taken.append((address, sent, at))

        def gaps(self, many, times=None):
            times = self.times if times is None else times
            until(lambda: len(times) > many, 5)
            return [round(b - a, 3) for a, b in zip(times, times[1:])][:many]

        def health(self):
            health = self.line.health()
            said.append(repr(health))
            return health

        def error(self):
            until(lambda: self.line.health()["error"], 3)
            return self.health()["error"]

        def end(self):
            self.line.finish(report("end"), 0.05)

    def close_to(gaps, wanted, slack=0.01):
        return len(gaps) == len(wanted) and all(abs(g - w) <= slack for g, w in zip(gaps, wanted))

    def marks_of(server):
        return [json.loads(g["body"])["reporter"]["mark"] for g in server.got if g["method"] == "POST"]

    def gate(answer=("127.0.0.1",)):
        """A lookup that hangs until its event is set."""
        opened = threading.Event()
        return opened, lambda: opened.wait(5) and list(answer)

    def errors(call):
        """The exception's words, and it with all its causes kept for the search for the key."""
        try:
            return "returned %r" % (call(),)
        except Exception as error:
            step = error
            while step is not None:
                said.extend((str(step), repr(step), repr(step.args)))
                step = step.__cause__ or step.__context__
            return "%s: %s" % (type(error).__name__, error)

    def addresses():
        """where may it be sent"""
        names.update({"home.test": ["192.168.1.20", "fd00::20"], "mixed.test": ["10.0.0.1", "203.0.113.9"],
                      "public.test": ["203.0.113.9"]})
        for address in ("https://public.test", "https://gone.test/watchbill", "http://localhost:8080", "http://127.0.0.1",
                        "http://127.8.9.10", "http://[::1]:3000/x", "http://10.1.2.3", "http://172.16.0.1",
                        "http://172.31.255.255", "http://192.168.0.1", "http://[fc00::1]", "http://[fd12::1]",
                        "http://[fe80::1]", "http://[::ffff:192.168.0.1]", "http://home.test"):
            check("may reach " + address, may_reach(address) is None, may_reach(address))
        for address in ("http://public.test", "http://mixed.test", "http://172.32.0.1", "http://169.254.1.1",
                        "http://100.64.0.1", "http://0.0.0.0", "http://[::]", "http://[::ffff:203.0.113.9]",
                        "http://[2001:db8::1]"):
            check("may not reach " + address, may_reach(address) == NOT_OVER_HTTP, may_reach(address))
        check("a name that is not there", may_reach("http://gone.test") == NO_NAME, may_reach("http://gone.test"))
        bad = ("https://[", "https://x:abc", "http://x:99999", "ftp://127.0.0.1", "https://", "https://a b",
               "https://user@host.test", "http://127.0.0.1\r\n", "https://h.test/?q", "", None)
        for address in bad:
            check("no address %r" % (address,), may_reach(address) == NO_ADDRESS, may_reach(address))
            check("no versions of %r" % (address,), errors(lambda: ask_versions(address, 1, "1.2.3")) == "OSError: " + NO_ADDRESS,
                  errors(lambda: ask_versions(address, 1, "1.2.3")))

    def taken():
        """a send that is taken"""
        server = Server()
        owner = Owner(server.address + "/base")
        first = report()
        before = json.dumps(first)
        owner.line.put(first)
        check("accepted", until(lambda: owner.taken), owner.health())
        got = server.got[0]
        headers = got["headers"]
        check("path", got["method"] == "POST" and got["path"] == "/base/api/v1/report", got["path"])
        check("headers", headers.get("Authorization") == "Bearer " + KEY and headers.get("Content-Type") == "application/json"
              and headers.get("User-Agent") == "watchbill-reporter/1.2.3" and headers.get("Host") == "127.0.0.1:%d" % server.port
              and "Origin" not in headers and "Cookie" not in headers, sorted(headers))
        sent = owner.tried[0][1]
        check("the body is encode of what is tried", got["body"] == reports.encode(sent) and sent["reporter"]["seq"] == 1
              and owner.tried[0][0] == server.address + "/base", got["body"])
        check("what was put is not changed", json.dumps(first) == before, first)
        check("accepted gets what went out", owner.taken[0][:2] == (server.address + "/base", sent), owner.taken)
        health = owner.health()
        check("health after it", health == {"ok_at": owner.taken[0][2], "error": None, "status": {ORCHARD: "member"}}, health)
        check("and already when the owner is told of it", owner.known == [health], owner.known)
        owner.line.put(report("b"))
        check("each try a new seq", until(lambda: len(server.got) == 2) and server.seqs() == [1, 2], server.seqs())
        time.sleep(0.05)
        check("an accepted report is not sent again", len(server.got) == 2, len(server.got))
        check("the line is a daemon", owner.line.daemon)
        check("finish", owner.line.finish(report("end"), 2) is True and len(server.got) == 3, server.seqs())
        owner.line.join(2)
        check("the line ends with finish", not owner.line.is_alive())
        owner.line.put(report("late"))
        check("finish and put after the end", owner.line.finish(report(), 1) is False and len(server.got) == 3)

    def newest():
        """only the newest waits"""
        release = threading.Event()

        def held(got):
            release.wait(5)
            return OK

        server = Server(held)
        owner = Owner(server.address)
        owner.line.put(report("a"))
        until(lambda: server.got)
        owner.line.put(report("b"))
        owner.line.put(report("c"))
        release.set()
        until(lambda: len(server.got) == 2)
        time.sleep(0.05)
        marks = marks_of(server)
        check("only the newest waiting report is sent", marks == ["a", "c"], marks)
        owner.end()

        server = Server([(500, {}, {}), OK])
        clock = Still()
        owner = Owner(server.address, clock)
        owner.line.put(report("a"))
        owner.error()
        owner.line.put(report("b"))
        owner.line.put(None)
        clock.at += 1000
        time.sleep(0.05)
        check("put(None) takes away what waits", len(server.got) == 1 and len(owner.tried) == 1, marks_of(server))
        owner.line.put(report("c"))
        check("and the next one goes", until(lambda: owner.taken) and marks_of(server) == ["a", "c"], marks_of(server))
        owner.end()

        server, inside, release = Server(), threading.Event(), threading.Event()

        def told_late(address, sent):
            inside.set()
            release.wait(5)

        owner = Owner(server.address, trying=told_late)
        owner.line.put(report("a"))
        inside.wait(2)
        threading.Timer(0.1, release.set).start()
        check("finish while the owner is told of another one: that one does not go, and is no failure", owner.line.finish(report("end"), 3) is True
              and marks_of(server) == ["end"] and not owner.waited, (marks_of(server), owner.waited))

        # a try that is under way while it is taken away: the report has not gone out yet
        for name in ("number", "trying"):
            server, inside, release = Server(), threading.Event(), threading.Event()

            def held_up(*args):
                inside.set()
                release.wait(5)
                return 1

            owner = Owner(server.address, **{name: held_up})
            owner.line.put(report("a"))
            inside.wait(2)
            owner.line.put(None)
            release.set()
            time.sleep(0.05)
            check("put(None) during %s: nothing is sent" % name, not server.got and owner.health()["error"] is None, owner.health())
            owner.line.put(report("b"))
            check("put(None) during %s: the next one goes, with no wait" % name, until(lambda: marks_of(server) == ["b"], 1), marks_of(server))
            owner.end()
        server = Server()
        opened, late = gate()
        names["late.test"] = late
        owner = Owner("http://late.test:%d" % server.port)
        owner.line.put(report("a"))
        until(lambda: "late.test" in asked)
        owner.line.put(None)
        owner.line.put(report("b"))
        opened.set()
        check("put(None) during the lookup: nothing of it is sent", until(lambda: server.got) and marks_of(server) == ["b"], marks_of(server))
        owner.end()

        # a newer one while the name is looked up, or while the connection is made secure: that one goes, and no other
        server = Server()
        opened, late = gate()
        names["newer.test"] = late
        owner = Owner("http://newer.test:%d" % server.port)
        owner.line.put(report("a"))
        until(lambda: "newer.test" in asked)
        owner.line.put(report("b"))
        owner.line.put(report("c"))
        opened.set()
        until(lambda: owner.taken)
        time.sleep(0.05)
        check("put during the lookup: the newest goes, once", marks_of(server) == ["c"], marks_of(server))
        check("and number and trying are called for it alone", [sent["reporter"]["mark"] for _, sent in owner.tried] == ["c"] and server.seqs() == [1], owner.tried)
        owner.end()

    def waits():
        """waiting times"""
        for name, address, words in (("refused", refusing(), NO_SERVER), ("500", Server([(500, {}, {})]).address, SERVER_ERROR),
                                     ("404", Server([(404, {}, b"no")]).address, SOMETHING_ELSE),
                                     ("no name", "http://gone.test", NO_NAME), ("no address", "https://[", NO_ADDRESS),
                                     ("bad port", "https://x:abc", NO_ADDRESS)):
            owner = Owner(address, Clock())
            owner.line.put(report())
            gaps = owner.gaps(8, owner.waited)
            check("%s: 5, 10, 20, ... 300" % name, close_to(gaps, [5, 10, 20, 40, 80, 160, 300, 300]), gaps)
            check("%s: said" % name, owner.error() == words, owner.error())
            if name in ("500", "404"):
                check("%s: each report that goes out is told" % name, len(owner.tried) >= 8
                      and [s["reporter"]["seq"] for _, s in owner.tried[:8]] == list(range(1, 9)), len(owner.tried))
            else:
                check("%s: no connection, and no number used up" % name, not owner.tried and not owner.times, len(owner.tried))
            owner.end()
        owner = Owner(refusing(), Clock(), random=lambda: 1.0)
        owner.line.put(report())
        gaps = owner.gaps(3, owner.waited)
        check("up to a tenth is added", close_to(gaps, [5.5, 11, 22], 1.01) and all(g >= w for g, w in zip(gaps, (5.5, 11, 22))), gaps)
        owner.end()
        server = Server([(500, {}, {}), (500, {}, {}), OK, (500, {}, {}), OK])
        owner = Owner(server.address, Clock())
        owner.line.put(report())
        until(lambda: owner.taken)
        owner.line.put(report())
        until(lambda: len(owner.taken) == 2)
        check("none after an accepted one", len(owner.times) == 5 and abs(owner.times[4] - owner.times[3] - 5) < 0.01, owner.times)
        owner.end()

        for header, wait in (("17", 17), ("1", 1), ("300", 300), ("0", 60), ("301", 60), ("-5", 60), ("soon", 60), (None, 60),
                             ("Wed, 21 Oct 2026 07:28:00 GMT", 60)):
            headers = {} if header is None else {"Retry-After": header}
            owner = Owner(Server([(429, headers, {}), OK]).address, Clock())
            owner.line.put(report())
            gaps = owner.gaps(1)
            check("429, Retry-After %r" % header, close_to(gaps, [wait]), gaps)
            owner.end()

        owner = Owner(Server([(401, {}, {"error": KEY})]).address, Clock())
        owner.line.put(report())
        gaps = owner.gaps(3)
        check("401 is tried every 5 minutes", close_to(gaps, [300, 300, 300]), gaps)
        check("401 is said", owner.error() == NO_KEY, owner.error())
        owner.end()

    def refusals():
        """a report that the server will never take"""
        for status, field, words in ((400, "sessions[3].details.context_Percent", REFUSED[400] + ": field sessions[3].details.context_Percent"),
                                     (400, None, REFUSED[400]), (400, "a b", REFUSED[400]), (400, "x" * 101, REFUSED[400]),
                                     (400, KEY, REFUSED[400]), (400, KEY[4:], REFUSED[400]), (400, ["v"], REFUSED[400]),
                                     (403, "v", REFUSED[403]), (413, None, REFUSED[413]), (415, None, REFUSED[415])):
            server = Server([(status, {}, {"error": "wrote " + KEY, "field": field}), OK])
            owner = Owner(server.address, Clock())
            owner.line.put(report())
            check("%d, %r: said" % (status, field), owner.error() == words, owner.error())
            time.sleep(0.05)
            check("%d: dropped" % status, len(server.got) == 1, len(server.got))
            owner.line.put(report("next"))
            until(lambda: owner.taken)
            check("%d: the next one is tried as usual" % status, owner.taken and len(server.got) == 2
                  and owner.health()["error"] is None, owner.health())
            check("%d: not sooner than 30 seconds" % status, owner.times[1] - owner.times[0] >= 30 - 0.01, owner.times)
            owner.end()

    def rolled_back():
        """versions"""
        server = Server([(400, {}, {"error": "no", "field": "v", "versions": [2, 3]}), OK])
        owner = Owner(server.address)
        owner.line.put(report())
        check("no version 1: said", owner.error() == UPDATE and "update" in UPDATE, owner.error())
        owner.line.put(report())
        time.sleep(0.05)
        check("no version 1: the line stops", len(server.got) == 1 and owner.line.finish(report(), 2) is False
              and len(server.got) == 1, len(server.got))
        rolled = {"back": True, "away": False}

        def mended(got):
            if rolled["away"]:
                return 500, {}, {}
            if got["method"] == "GET":
                return 200, {}, {"versions": [2] if rolled["back"] else [1, 2]}
            return (400, {}, {"field": "v", "versions": [2]}) if rolled["back"] else OK

        def methods():
            return [g["method"] for g in server.got]

        server, clock = Server(mended), Still()
        owner = Owner(server.address, clock)
        owner.line.put(report("a"))
        owner.error()
        owner.line.put(report("b"))
        time.sleep(0.05)
        check("rolled back: nothing more for now", methods() == ["POST"], methods())
        clock.at += 599
        time.sleep(0.05)
        check("not asked before 10 minutes", methods() == ["POST"], methods())
        clock.at += 2
        check("asked after 10 minutes", until(lambda: methods() == ["POST", "GET"], 1), methods())
        time.sleep(0.1)  # the line reads the answer before the clock moves on
        owner.line.put(report("c"))
        rolled["away"] = True
        clock.at += 601
        check("asked again where it is away", until(lambda: methods()[2:] == ["GET"], 1) and owner.health()["error"] == UPDATE,
              (methods(), owner.health()))
        time.sleep(0.1)
        rolled.update(away=False, back=False)
        clock.at += 601
        check("the version is known again: the newest goes", until(lambda: owner.taken, 1) and methods()[3:] == ["GET", "POST"]
              and marks_of(server) == ["a", "c"] and owner.health()["error"] is None, (methods(), marks_of(server), owner.health()))
        owner.end()
        release = threading.Event()

        def asked_and_hangs(got):
            if got["method"] == "GET":
                release.wait(5)
            return 400, {}, {"field": "v", "versions": [2]}

        server, clock = Server(asked_and_hangs), Still()
        owner = Owner(server.address, clock)
        owner.line.put(report())
        owner.error()
        clock.at += 601
        until(lambda: len(server.got) == 2, 1)
        start = time.monotonic()
        check("finish while it asks: at once", owner.line.finish(report(), 3) is False and time.monotonic() - start < 0.5
              and len(server.got) == 2, (time.monotonic() - start, len(server.got)))
        release.set()
        release = threading.Event()

        def asked_and_knows_late(got):
            if got["method"] == "GET":
                release.wait(5)
                return 200, {}, {"versions": [1]}
            return (400, {}, {"field": "v", "versions": [2]}) if len(server.got) == 1 else OK

        server, clock = Server(asked_and_knows_late), Still()
        owner = Owner(server.address, clock)
        owner.line.put(report())
        owner.error()
        clock.at += 601
        until(lambda: len(server.got) == 2, 1)
        check("finish while it asks", owner.line.finish(report("end"), 3) is False)
        release.set()
        owner.line.join(2)
        check("no last report goes out after finish said False", methods() == ["POST", "GET"] and not owner.line.is_alive(), methods())

        server = Server([(400, {}, {"field": "x", "versions": [1]})])
        owner = Owner(server.address)
        owner.line.put(report())
        check("versions with 1 is a 400 like any", owner.error() == REFUSED[400] + ": field x", owner.error())
        owner.end()

    def redirects():
        """a redirect"""
        target = Server()
        for status in (301, 302, 307, 308):
            owner = Owner(Server([(status, {"Location": target.address + "/api/v1/report"}, b"")]).address)
            owner.line.put(report())
            check("%d is not followed" % status, owner.error() == REDIRECT and not target.got, (owner.error(), target.got))
            owner.end()
        server = Server([(302, {"Location": target.address}, b"")])
        check("nor for the versions", errors(lambda: ask_versions(server.address, 1, "1.2.3")) == "OSError: " + REDIRECT and not target.got)

    def odd_answers():
        """an answer that is none of Watchbill"""
        for name, answer in (("not JSON", b"<html>" + KEY.encode()), ("a list", []), ("not ok", {"ok": False, "projects": []}),
                             ("no projects", {"ok": True}), ("too large", b" " * MOST_ANSWER + b'{"ok":true,"projects":[]}'),
                             ("deep", b"[" * 60000)):
            owner = Owner(Server([(200, {}, answer)]).address)
            owner.line.put(report())
            check("200, %s" % name, owner.error() == SOMETHING_ELSE and not owner.taken, owner.error())
            owner.end()
        owner = Owner(Server([(200, {}, {"ok": True, "projects": [
            {"id": ORCHARD, "status": KEY}, {"id": KEY, "status": "member"}, 7, {"id": [], "status": "member"}]})]).address)
        owner.line.put(report())
        until(lambda: owner.taken)
        check("only known projects and words are kept", owner.health()["status"] == {}, owner.health())
        owner.end()
        server = Server([(200, {}, {"ok": True, "projects": [{"id": ORCHARD, "status": "pending"}], "new": 1})])
        owner = Owner(server.address)
        owner.line.put(report())
        until(lambda: owner.taken)
        check("pending", owner.health()["status"] == {ORCHARD: "pending"}, owner.health())
        owner.end()

    def stale_answers():
        """stale"""
        server = Server([STALE_ANSWER, OK])
        owner = Owner(server.address)
        owner.line.put(report())
        check("stale", until(lambda: owner.stale) and owner.stale == [server.address] and owner.error() == STALE,
              (owner.stale, owner.health()))
        time.sleep(0.05)
        check("it is not sent again, and not taken", len(server.got) == 1 and not owner.taken
              and owner.health()["ok_at"] is None, owner.health())
        owner.end()
        release = threading.Event()

        def late(got):
            if len(server.got) == 1:
                release.wait(5)
                return STALE_ANSWER
            return OK

        server, clock = Server(late), Clock()
        owner = Owner(server.address, clock)
        owner.line.put(report("a"))
        until(lambda: server.got)
        owner.line.put(report("waits, with the old id"))
        release.set()
        until(lambda: owner.stale)
        time.sleep(0.05)
        check("stale drops what waited before outdated", owner.stale == [server.address] and len(server.got) == 1
              and owner.error() == STALE, (len(server.got), owner.health()))
        owner.end()
        server, clock = Server([STALE_ANSWER, OK]), Clock()
        owner = Owner(server.address, clock, outdated=lambda address: owner.line.put(report("new id")))
        owner.line.put(report())
        check("what outdated puts is sent, after a wait", until(lambda: owner.taken)
              and owner.taken[0][1]["reporter"]["mark"] == "new id" and owner.times[1] - owner.times[0] >= 5 - 0.01,
              (owner.times, owner.health()))
        owner.end()
        server = Server([STALE_ANSWER] * 4 + [OK, STALE_ANSWER, OK])
        owner = Owner(server.address, Clock(), outdated=lambda address: owner.line.put(report("new id")))
        owner.line.put(report())
        until(lambda: owner.taken)
        gaps = [round(b - a) for a, b in zip(owner.times, owner.times[1:])]
        check("stale after stale: the wait grows", gaps == [5, 10, 20, 40], gaps)
        owner.line.put(report())
        until(lambda: len(owner.taken) == 2)
        gaps = [round(b - a) for a, b in zip(owner.times, owner.times[1:])]
        check("an accepted report clears it", gaps[-1:] == [5], gaps)
        owner.end()
        server, clock = Server([STALE_ANSWER, OK]), Clock()
        owner = Owner(server.address, clock, outdated=lambda address: 1 / 0)
        owner.line.put(report("kept"))
        check("outdated raises: the report is kept", until(lambda: owner.taken)
              and owner.taken[0][1]["reporter"]["mark"] == "kept", owner.health())
        owner.end()

    def failing_calls():
        """a call of the owner's that fails"""
        def broken(*args):
            raise RuntimeError("holds " + KEY)

        for name, answers, sends in (("number", [OK], 0), ("trying", [OK], 0), ("accepted", [OK], 2), ("outdated", [STALE_ANSWER], 2)):
            server, clock = Server(answers), Clock()
            calls = []

            def failing(*args, calls=calls):
                calls.append(clock())
                broken()

            owner = Owner(server.address, clock, **{name: failing})
            owner.line.put(report())
            until(lambda: len(calls) > 2)
            check("%s fails: a failed try" % name, [round(b - a) for a, b in zip(calls, calls[1:])][:2] == [5, 10]
                  and owner.line.is_alive() and owner.error() == "The reporter has an error (RuntimeError)"
                  and (owner.health()["ok_at"] is not None) is (name == "accepted"), (calls[:3], owner.health()))  # the server did take it
            check("%s fails: sent or not" % name, (len(server.got) >= sends) if sends else not server.got, len(server.got))
            owner.end()

    def hanging():
        """a server that hangs, and time"""
        hangs = Raw()
        stuck, well = Owner(hangs.address, seconds=30), Owner(Server().address)
        stuck.line.put(report())
        until(lambda: hangs.taken)
        well.line.put(report())
        check("the other line goes on", until(lambda: well.taken) and not stuck.taken)
        well.end()
        stuck.line.put(report("b"))
        start = time.monotonic()
        check("finish while a try hangs: no longer than told", stuck.line.finish(report("end"), 0.4) is False
              and time.monotonic() - start < 1.5, time.monotonic() - start)
        check("the last report was tried at once", len(hangs.taken) == 2, len(hangs.taken))
        stuck.line.join(2)
        check("and the line ends", not stuck.line.is_alive())
        release = threading.Event()

        def first_hangs(got):
            if len(server.got) == 1:
                release.wait(5)
            return OK

        server = Server(first_hangs)
        owner = Owner(server.address, seconds=30)
        owner.line.put(report("a"))
        until(lambda: server.got)
        start = time.monotonic()
        check("finish breaks off the try under way", owner.line.finish(report("end"), 3) is True
              and time.monotonic() - start < 1.5 and marks_of(server)[1] == "end", (time.monotonic() - start, owner.health()))
        release.set()

    HEAD = b"HTTP/1.1 200 OK\r\nContent-Length: 400\r\n\r\n"

    def dripping(name, drip):
        """an answer that does not end"""
        owner = Owner(Raw(drip).address, seconds=0.4)
        start = time.monotonic()
        owner.line.put(report())
        words = owner.error()
        check("%s: over after the time of a call" % name, words == NO_ANSWER and 0.3 < time.monotonic() - start < 1.5
              and not owner.taken, (words, time.monotonic() - start))
        owner.end()

    def versions_dripping():
        """the versions have their own time"""
        start = time.monotonic()
        server = Raw((HEAD, b" " * 400))
        check("the versions have their own time", errors(lambda: ask_versions(server.address, 0.3, "1.2.3")) == "OSError: " + NO_ANSWER
              and time.monotonic() - start < 1.5, time.monotonic() - start)

    def lookups():
        """a lookup that hangs"""
        nonlocal later
        waited, slow = gate()
        names["slow.test"] = slow
        for _ in range(2):
            words = errors(lambda: ask_versions("http://slow.test", 0.15, "1.2.3"))
            check("a lookup that hangs", words == "OSError: " + NO_LOOKUP, words)
        check("it is not started again", asked.count("slow.test") == 1, asked)
        start = time.monotonic()
        owner = Owner("http://slow.test", seconds=0.4)
        owner.line.put(report())
        check("nor does it hold a send", owner.error() == NO_LOOKUP and time.monotonic() - start < 1.5, owner.health())
        check("finish then", owner.line.finish(report(), 0.2) is False)
        waited.set()
        port = Server([(200, {}, {"versions": [1]})]).port

        def versions_of(name, seconds=0.05):
            return errors(lambda: ask_versions("http://%s:%d" % (name, port), seconds, "1.2.3"))

        # one that never comes back does not keep the server off
        gates = [gate() for _ in range(6)]
        turn = iter(gates)
        names["never.test"] = lambda: next(turn)[1]()
        versions_of("never.test")
        later += LOOKUP_AGAIN - 10
        check("not given up yet", versions_of("never.test") and asked.count("never.test") == 1, asked)
        later += 20
        versions_of("never.test")
        check("given up after 5 minutes, and another one begins", asked.count("never.test") == 2, asked)
        for _ in range(4):
            later += LOOKUP_AGAIN + 1
            versions_of("never.test")
        check("three abandoned at most", asked.count("never.test") == 4, asked)
        gates[0][0].set()
        time.sleep(0.05)
        versions_of("never.test")
        check("one that ended makes room", asked.count("never.test") == 5, asked)
        gates[1][0].set()
        time.sleep(0.05)
        versions_of("never.test")
        check("an old one removes only itself", asked.count("never.test") == 5, asked)
        for opened, _ in gates:
            opened.set()
        time.sleep(0.05)
        check("and it recovers", versions_of("never.test", 2) == "returned [1]", versions_of("never.test", 2))
        names["thread.test"] = ["127.0.0.1"]
        without_threads.add(threading.get_ident())
        check("no thread for a lookup", versions_of("thread.test", 2) == "OSError: " + NO_LOOKUP, versions_of("thread.test", 2))
        without_threads.clear()
        check("and the next one works", versions_of("thread.test", 2) == "returned [1]", versions_of("thread.test", 2))

    def last_reports():
        """the last report"""
        server = Server([(500, {}, {}), (500, {}, {}), OK])
        owner = Owner(server.address)
        check("the last report is tried again", owner.line.finish(report("end"), 2) is True and len(server.got) == 3
              and server.seqs() == [1, 2, 3], server.seqs())
        for name, answers in (("400", [(400, {}, {}), OK]), ("401", [(401, {}, {}), OK]), ("stale", [STALE_ANSWER, OK]),
                              ("429 for longer than there is", [(429, {"Retry-After": "60"}, {}), OK])):
            server = Server(answers)
            owner = Owner(server.address)
            start = time.monotonic()
            check("the last report, %s: given up at once" % name, owner.line.finish(report(), 5) is False
                  and len(server.got) == 1 and time.monotonic() - start < 1.5, (len(server.got), time.monotonic() - start))
        server = Server([(500, {}, {}), OK])
        owner = Owner(server.address, Still())  # the wait of the first one never ends
        owner.line.put(report())
        owner.error()
        time.sleep(0.05)
        check("the last report does not wait out the others", len(server.got) == 1 and owner.line.finish(report("end"), 2) is True
              and marks_of(server) == ["a", "end"], (marks_of(server), owner.health()))

        for slow_one in ("number", "trying"):
            server = Server()

            def slow_call(*args):
                time.sleep(0.3)
                return 1

            owner = Owner(server.address, **{slow_one: slow_call})
            check("no time left after %s: False" % slow_one, owner.line.finish(report(), 0.1) is False)
            owner.line.join(2)
            check("no time left after %s: nothing sent" % slow_one, not server.got, len(server.got))

    def slow_calls():
        """a slow call of the owner's, and a put during a try that fails"""
        server, inside, told = Server(), threading.Event(), []

        def slowly(address, sent):
            told.append(sent["reporter"]["mark"])
            inside.set()
            time.sleep(1.2)

        owner = Owner(server.address, trying=slowly, seconds=1)
        owner.line.put(report("a"))
        inside.wait(2)
        start = time.monotonic()
        owner.line.put(report("b"))
        owner.health()
        check("a slow call holds neither put nor health", time.monotonic() - start < 0.1, time.monotonic() - start)
        check("and takes nothing of the time of a call", until(lambda: owner.taken, 8) and owner.health()["error"] is None, owner.health())
        check("what was put during it goes in place of the one before", marks_of(server) == ["b"] and told == ["a", "b"], (marks_of(server), told))
        owner.end()
        release = threading.Event()

        def fails_late(got):
            if len(server.got) == 1:
                release.wait(5)
                return 500, {}, {}
            return OK

        server, clock = Server(fails_late), Clock()
        owner = Owner(server.address, clock)
        owner.line.put(report("a"))
        until(lambda: server.got)
        owner.line.put(report("b"))
        release.set()
        until(lambda: owner.taken)
        check("put during a try that fails: the newer one goes", marks_of(server) == ["a", "b"]
              and owner.times[1] - owner.times[0] >= 5 - 0.01, (marks_of(server), owner.times))
        owner.end()

    def jumps():
        """a clock that jumps"""
        clock = Still()
        server = Server([(500, {}, {}), (500, {}, {}), OK])
        owner = Owner(server.address, clock)
        owner.line.put(report())
        owner.error()
        time.sleep(0.05)
        check("it waits", len(server.got) == 1 and clock.waits and max(clock.waits) <= JUMP_LOOK, len(server.got))
        clock.at += 100000
        check("after a jump forward at once", until(lambda: len(server.got) == 2, 1), len(server.got))
        time.sleep(0.05)
        clock.at -= 100000
        time.sleep(0.05)
        for _ in range(12):
            clock.at += 1
            time.sleep(0.02)
        check("set back, no wait grows", until(lambda: len(server.got) == 3), len(server.got))  # the clock stands now
        owner.end()

    def too_old():
        """a report that waited too long"""
        server, clock = Server([(500, {}, {}), (500, {}, {}), OK]), Still()
        owner = Owner(server.address, clock, fresh=FRESH_SECONDS)
        owner.line.put(report("a"))
        owner.error()
        clock.at += FRESH_SECONDS
        check("as old as it may be: sent", until(lambda: len(server.got) == 2, 1), len(server.got))
        time.sleep(0.05)
        clock.at += 1
        time.sleep(0.05)
        clock.at += 100000
        time.sleep(0.05)
        check("older, as after a sleep: never sent", len(server.got) == 2 and len(owner.tried) == 2, marks_of(server))
        owner.line.put(report("b"))
        check("and the next one goes at once", until(lambda: owner.taken, 1) and marks_of(server) == ["a", "a", "b"], marks_of(server))
        owner.line.put(report("c"), clock.at - FRESH_SECONDS - 1)
        time.sleep(0.05)
        check("its age counts from when it was true", len(server.got) == 3 and owner.line.is_alive(), marks_of(server))
        owner.line.put(report("d"), clock.at + FRESH_SECONDS + 1)
        time.sleep(0.05)
        check("nor is one sent from before the clock was set back", len(server.got) == 3, marks_of(server))
        owner.end()

        # the machine sleeps while the connection is made
        for name, last in (("a report", False), ("the last report", True)):
            server, clock = Server(), Still()
            opened, late = gate()
            names["sleeps%d.test" % last] = late
            owner = Owner("http://sleeps%d.test:%d" % (last, server.port), clock, fresh=FRESH_SECONDS)
            if last:
                thread = threading.Thread(target=owner.line.finish, args=(report(), 3), daemon=True)
                thread.start()
            else:
                owner.line.put(report())
            until(lambda: "sleeps%d.test" % last in asked)
            clock.at += 30000
            opened.set()
            time.sleep(0.1)
            check("%s whose try slept is not sent" % name, not server.got and owner.health()["error"] is None, owner.health())
            owner.line.finish(None, 0)

    def kept_back():
        """The owner says, once the connection stands, that the report is not to go out."""
        for name in ("number", "trying"):
            keeps, asked_ = [True], []

            def says(*args):
                asked_.append(1)
                if keeps:
                    raise Kept()
                return 1

            server = Server()
            owner = Owner(server.address, **{name: says})
            start = time.monotonic()
            check("the last report, kept by %s: over at once" % name, owner.line.finish(report("end"), 5) is False and time.monotonic() - start < 1 and not server.got, time.monotonic() - start)
            owner = Owner(server.address, **{name: says})
            del asked_[:]
            owner.line.put(report("a"))
            until(lambda: asked_)
            time.sleep(0.1)
            check("one that waits, kept by %s: it goes, and that is no failure" % name, not server.got and not owner.waited and owner.health()["error"] is None and owner.line.is_alive(), (len(server.got), owner.waited, owner.health()))
            keeps.clear()
            time.sleep(0.05)
            check("and is not tried again", not server.got, marks_of(server))
            owner.line.put(report("b"))
            check("the next one goes", until(lambda: marks_of(server) == ["b"], 1), marks_of(server))
            owner.end()

    def ends_unsaid():
        """a line that ends with nothing sent"""
        release = threading.Event()

        def held(got):
            release.wait(5)
            return OK

        server = Server(held)
        owner = Owner(server.address)
        owner.line.put(report("a"))
        until(lambda: server.got)
        owner.line.put(report("b"))
        start = time.monotonic()
        check("finish(None, 0) is back at once", owner.line.finish(None, 0) is False and time.monotonic() - start < 0.2)
        owner.line.join(2)
        release.set()
        time.sleep(0.05)
        check("and the line ends with nothing more sent", not owner.line.is_alive() and marks_of(server) == ["a"] and not owner.taken, marks_of(server))

    def one_lookup():
        """the name that was checked is the address that is used"""
        server = Server()
        answers = [["127.0.0.1"], ["203.0.113.9"]]
        names["lantern.test"] = lambda: answers.pop(0) if len(answers) > 1 else answers[0]
        owner = Owner("http://lantern.test:%d" % server.port)
        owner.line.put(report())
        until(lambda: owner.taken)
        check("one lookup for a send, and that address", asked.count("lantern.test") == 1 and owner.taken
              and server.got[0]["headers"]["Host"] == "lantern.test:%d" % server.port, (asked, owner.health()))
        owner.line.put(report())
        check("asked again before the next send", owner.error() == NOT_OVER_HTTP and len(server.got) == 1
              and asked.count("lantern.test") == 2, (asked, owner.health()))
        owner.end()
        names["two.test"] = ["::1", "127.0.0.1"]
        owner = Owner("http://two.test:%d" % server.port)
        owner.line.put(report())
        check("the next address of a name", until(lambda: owner.taken), owner.health())
        owner.end()
        proxies = {name: os.environ.get(name) for name in ("HTTP_PROXY", "http_proxy", "ALL_PROXY", "NO_PROXY", "no_proxy")}
        os.environ.update({"HTTP_PROXY": refusing(), "http_proxy": refusing(), "ALL_PROXY": refusing()})
        os.environ.pop("NO_PROXY", None)
        os.environ.pop("no_proxy", None)
        try:
            check("no proxy is used", errors(lambda: ask_versions(Server([(200, {}, {"versions": [1]})]).address, 2, "1.2.3"))
                  == "returned [1]")
        finally:
            for name, value in proxies.items():
                os.environ.pop(name, None)
                if value is not None:
                    os.environ[name] = value

    def versions():
        """the versions"""
        server = Server([(200, {}, {"versions": [1, 2], "name": "x"})])
        check("versions", ask_versions(server.address + "/base", 2, "1.2.3") == [1, 2] and server.got[0]["method"] == "GET"
              and server.got[0]["path"] == "/base/api/v1/start" and "Authorization" not in server.got[0]["headers"], server.got)
        check("the versions are asked for as the reports are sent", server.got[0]["headers"].get("User-Agent") == "watchbill-reporter/1.2.3",
              server.got[0]["headers"])
        for name, answer, words in (("500", (500, {}, {}), SERVER_ERROR), ("429", (429, {}, {}), TOO_MANY), ("no list", (200, {}, {"versions": "1"}), SOMETHING_ELSE),
                                    ("not JSON", (200, {}, b"hello"), SOMETHING_ELSE)):
            address = Server([answer]).address
            check("versions, %s" % name, errors(lambda: ask_versions(address, 2, "1.2.3")) == "OSError: " + words)
        address = refusing()
        check("versions, away", errors(lambda: ask_versions(address, 2, "1.2.3")) == "OSError: " + NO_SERVER)

    def damaged_key():
        """a key that no header takes"""
        server = Server()
        owner = Owner(server.address, key=KEY + "\r\nX-Other: 1")
        owner.line.put(report())
        check("a damaged key is not sent", owner.error() == BAD_KEY and not server.got and not owner.tried, owner.error())
        owner.end()

    def https():
        """https"""
        global _context
        openssl = shutil.which("openssl")
        if not openssl:
            notes.append("left out: the https cases, since openssl is not installed")
        else:
            def run(*words):
                subprocess.run((openssl,) + words, cwd=temp, check=True, capture_output=True)

            with open(os.path.join(temp, "ca.cnf"), "w") as fh:
                fh.write("[req]\ndistinguished_name=dn\nx509_extensions=ca\nprompt=no\n[dn]\nCN=Watchbill test issuer\n"
                         "[ca]\nbasicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\n"
                         "subjectKeyIdentifier=hash\n")
            with open(os.path.join(temp, "leaf.cnf"), "w") as fh:
                fh.write("basicConstraints=CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\n"
                         "extendedKeyUsage=serverAuth\nsubjectAltName=DNS:secure.test,IP:127.0.0.1\n"
                         "subjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid\n")
            run("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", "ca.key", "-out", "ca.crt", "-days", "2",
                "-config", "ca.cnf")
            run("req", "-newkey", "rsa:2048", "-nodes", "-keyout", "leaf.key", "-out", "leaf.csr", "-subj", "/CN=secure.test")
            run("x509", "-req", "-in", "leaf.csr", "-CA", "ca.crt", "-CAkey", "ca.key", "-CAcreateserial", "-out", "leaf.crt",
                "-days", "2", "-extfile", "leaf.cnf")
            server = Server(tls=(os.path.join(temp, "leaf.crt"), os.path.join(temp, "leaf.key")))
            names.update({"secure.test": ["127.0.0.1"], "elsewhere.test": ["127.0.0.1"]})
            for name, address, trusted, words in (("unknown issuer", server.address, False, BAD_CERTIFICATE),
                                                  ("wrong name", "https://elsewhere.test:%d" % server.port, True, BAD_CERTIFICATE)):
                _context = (lambda: ssl.create_default_context(cafile=os.path.join(temp, "ca.crt"))) if trusted else saved[1]
                owner = Owner(address)
                owner.line.put(report())
                check("https, %s: refused, no key sent" % name, owner.error() == words and not server.got, (owner.error(), server.got))
                owner.end()
            _context = lambda: ssl.create_default_context(cafile=os.path.join(temp, "ca.crt"))
            for address in (server.address, "https://secure.test:%d" % server.port):
                owner = Owner(address)
                owner.line.put(report())
                check("https to " + address.split(":")[1], until(lambda: owner.taken), owner.health())
                owner.end()
            owner = Owner("https://127.0.0.1:%d" % Server().port)
            owner.line.put(report())
            check("no TLS there", owner.error() == NO_TLS, owner.error())
            owner.end()
            owner = Owner("https" + Raw().address[4:], seconds=0.4)
            owner.line.put(report())
            check("a handshake that hangs", owner.error() == NO_ANSWER, owner.error())
            owner.end()

    def case(run, *args):
        """One of the cases below, in a thread of its own: they run side by side, each with its own servers and names."""
        try:
            run(*args)
        except BaseException:
            check("%s came to its end" % (args[0] if args else run.__name__), False, traceback.format_exc())

    output = tempfile.TemporaryFile("w+")
    kept = os.dup(1), os.dup(2)
    sys.stdout.flush()
    sys.stderr.flush()
    os.dup2(output.fileno(), 1)
    os.dup2(output.fileno(), 2)
    crashed = []
    threading.excepthook = crashed.append
    notes = []
    temp = tempfile.mkdtemp(prefix="watchbill-send-")
    LAST_AGAIN = 0.02
    try:
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            cases = [(run,) for run in (
                addresses, taken, newest, waits, refusals, rolled_back, redirects, odd_answers, stale_answers, failing_calls,
                hanging, versions_dripping, lookups, last_reports, slow_calls, jumps, too_old, kept_back, ends_unsaid, one_lookup, versions, damaged_key, https)]
            cases += [(dripping, name, drip) for name, drip in (
                ("silent", None), ("a dripping status line", (b"", b"HTTP/1.1 200 OK\r\n" * 20)),
                ("a dripping body", (HEAD, b" " * 400)),
                ("a body that ends with the connection", (b"HTTP/1.0 200 OK\r\n\r\n" + b'{"ok":true,"projects":[]}', b" " * 400)))]
            threads = [threading.Thread(target=case, args=one, daemon=True) for one in cases]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(60)
            check("every case is over", not any(thread.is_alive() for thread in threads))
    finally:
        for stop in stops:
            stop()
        shutil.rmtree(temp, ignore_errors=True)
        _getaddrinfo, _context, _lookup_thread, _lookup_clock, LAST_AGAIN, threading.excepthook = saved
        os.dup2(kept[0], 1)
        os.dup2(kept[1], 2)
        os.close(kept[0])
        os.close(kept[1])
    output.seek(0)
    shown = output.read()
    output.close()
    check("nothing is printed", shown == "", shown[:500])
    check("no thread crashed", not crashed, [c.exc_type for c in crashed])
    leaked = [text for text in said + [shown] if KEY in text or KEY[4:20] in text]
    check("the key is shown nowhere", said and not leaked, leaked[:3])
    for note in notes:
        print(note)
    for line in failed:
        print("FAIL " + line)
    print("watchbill_send.py: %d checks, %d failed" % (ran[0], len(failed)))
    return 1 if failed else 0


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    print("usage: watchbill_send.py --selftest", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
