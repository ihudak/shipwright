#!/usr/bin/env python3
"""watchbill_connect.py — the person's way into the Watchbill reporter: connecting a server, seeing what is connected,
disconnecting, and setting the `watchbill` command up.

  watchbill connect <address>      in a terminal: asks what the server gets and for its API key, tries the key, saves both
  watchbill status                 the servers, and whether the reporter runs and what it sees
  watchbill disconnect <address>   takes the server and its key off this machine, and tells the server
  watchbill_connect.py setup       writes the launcher and HOME/watchbill/root (/workflows-core:watchbill)
  watchbill_connect.py link        a link to the launcher at ~/.local/bin/watchbill, where nothing else is there
  watchbill_connect.py --selftest

watchbill.py hands the three verbs on to main(); the other scripts are loaded by path. A verb ends with exit code 0 where
it did what was asked, else 1. HOME is watchbill_store.py's. The launcher is HOME/bin/watchbill: HOME/watchbill is the
reporter's folder.

The key is typed into this process and nowhere else. It is read only from a terminal whose echo is seen to be off. The
echo stays off from the first question for the key to the end of connect, and what was typed and not read is thrown away
when the terminal is put back, in one place. A paste of more than one line is no key. The key goes to the configuration and to its own server alone: into no output,
argument, environment or other file. Words of a server are never printed: what is said of it comes from watchbill_send.py.

Two calls of connect or disconnect change the configuration one after the other, by a lock in /tmp beside the reporter's,
and each reads it again under that lock. That lock does not hold between a host and containers, or two containers, that
share a home, so each reads the file once more after SETTLE_SECONDS and, where its change is not there, says so and does
nothing else: done a second time, it could bring back a server that was disconnected meanwhile. A configuration that cannot be read whole is not written over. Where it is a link,
connect refuses, and disconnect changes the file that it leads to, in place.

connect and disconnect say what they have seen of the reporter, from its health file, and not what should follow.

After the last server is disconnected, and once the reporters of this HOME have gone, the files that the reporter and the
hooks keep below HOME/watchbill go, one by one by the names they are given; no link is followed, and a folder that holds
something else stays. The launcher and root stay.

--selftest exits 0 when every case passes and 1 otherwise. It starts its own servers on 127.0.0.1, calls in a
pseudo-terminal, and reporters, in homes of their own with a stand-in for claude. Python standard library only, 3.9 on,
Linux and macOS.
"""

from __future__ import annotations

import contextlib
import fcntl
import glob
import importlib.util
import ipaddress
import json
import os
import re
import select
import shlex
import shutil
import signal
import socket
import stat
import sys
import termios
import time
import uuid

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
SECONDS = 10            # for each call of connect
BYE_SECONDS = 5         # for the goodbye of disconnect
GONE_SECONDS = 15       # how long disconnect waits for the reporters to have gone
ALIVE_SECONDS = 120     # a health file that is older says nothing of a living reporter
ADOPT_SECONDS = 15      # how long connect waits to see the reporter take the server up
TOLD_SECONDS = 12       # how long disconnect waits for a running reporter's goodbye
SETTLE_SECONDS = 0.5    # how long after a save the file is read again
PASTE_SECONDS = 0.5     # what follows the key's line this soon belongs to it
KEY_TRIES = 3
MOST_KEY = 512
KEY_MARK = "wbk_"       # how a Watchbill key begins: a word that holds it is not repeated
STOPS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGQUIT)
LAUNCHER_MARK = "# The watchbill command, written by /workflows-core:watchbill."
LAUNCHER = """#!/usr/bin/env bash
""" + LAUNCHER_MARK + """
# It runs the reporter's program of the installed plugin, which HOME/watchbill/root names.
home=${WATCHBILL_TEST_HOME:-~/.claude/dev-workflows}
root=""
[ -f "$home/watchbill/root" ] && IFS= read -r root < "$home/watchbill/root"
if [[ $root != /* ]] || [ ! -f "$root/scripts/watchbill.py" ]; then
    echo 'Start a Claude Code session once, then try again.' >&2
    # a session notes the new place after an update; one that was noted and is gone can also be a plugin that was removed
    [[ $root == /* ]] && echo "Shipwright's plugin is not there any more. To take Watchbill away for good, delete ~/.claude/dev-workflows/watchbill.json and the folder watchbill beside it, and revoke the key on the server's page Keys." >&2
    exit 1
fi
exec python3 -I -X utf8 "$root/scripts/watchbill.py" "$@"
"""
LINK = "~/.local/bin/watchbill"

IN_A_TERMINAL = "Run this in a terminal, not in Claude"
NOT_AFTER = "Type the key when you are asked for it. If that was a key, revoke it: it stands in your shell's history now."
UNENCRYPTED = ("The key crosses your network unencrypted, and a laptop in another network would offer it to whatever has this"
               " address there. https:// avoids both.")
UNTOLD = "The server could not be told. Your sessions stand there as \"No signal\" and go after 3 days."
UNKNOWN = "Not waiting any longer. It is not known whether the server was told."
AT_ONCE = "the servers on this machine were changed at the same moment."
NOT_SAVED = "Your server is not saved: " + AT_ONCE + " Look with %s status, and connect again if you still want to."
STILL_THERE = "The server is still connected: " + AT_ONCE + " Run this again."
CONTAINERS = ("Containers and other Claude folders that are not running were not told: their sessions stand there as \"No signal\" and go after"
              " 3 days.")
SHOWN = "That looks like a key. It stands on the screen now: revoke it on the server's page, and make a new one."
A_LINK = "watchbill.json is a link. Your key would land where it leads. Put a plain file there, or remove the link."
NOT_READ = ("What is saved of your servers cannot be read, so nothing is changed. Remove ~/.claude/dev-workflows/watchbill.json"
            " and connect each server again.")
KEPT = ("state", "health", "marks", "status", "edits", "hints", "asked")  # the folders below HOME/watchbill
RECEIVES = {"everything": "Receives everything", "work": "Receives only projects that name it"}


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


store = _load("watchbill_store")


class _Stop(Exception):
    """A verb ends: what to say, or None."""

    def __init__(self, words=None):
        super().__init__()
        self.words = words


class _Signal(BaseException):
    """Ctrl+C or another signal. No Exception, so that nothing on the way takes it for an error of its own."""


_saved = False  # whether connect has saved the server


def say(text=""):
    print(text, flush=True)


def _short(path):
    """The path as a person can type it."""
    user = os.path.expanduser("~")
    if path.startswith(user + os.sep):
        short = "~" + path[len(user):]
        if shlex.quote(short[1:]) == short[1:]:
            return short
    return shlex.quote(path)


def _typed():
    """The word or path that a person types for the command: the word only where it finds the launcher."""
    found = shutil.which("watchbill")
    if found and os.path.realpath(found) == os.path.realpath(_launcher()):
        return "watchbill"
    return _short(_launcher())


# ==== signals and the terminal ====

_woken = []  # the two ends of a pipe into which a signal writes a byte
_missed = []  # the signals that came while nobody listened


def _listen():
    heard = []
    if not _woken:
        _woken.extend(os.pipe())
        for end in _woken:
            os.set_blocking(end, False)
        signal.set_wakeup_fd(_woken[1], warn_on_full_buffer=False)

    def stop(number, frame):
        if not heard:  # a second one does not break off what the first one puts back
            heard.append(number)
            raise _Signal()

    for number in STOPS:
        signal.signal(number, stop)


def _deaf():
    """From here on a signal changes nothing: what is being done is not left half done. A handler, not SIG_IGN, which a
    program that is started would inherit."""
    for number in STOPS:
        signal.signal(number, lambda *_: _missed.append(number))


def _announce(words):
    """Says that a wait comes. Who reads that can stop it from now on: a signal before the wait begins ends it too."""
    del _missed[:]
    say(words)


def _until_stopped(work):
    """(what work() gives, False), or (None, True) where Ctrl+C or another signal ends it, or came since the last _announce.
    Deaf afterwards."""
    try:
        _listen()
        if _missed:
            del _missed[:]
            raise _Signal()
        return work(), False
    except _Signal:
        return None, True
    finally:
        _deaf()


@contextlib.contextmanager
def _terminal(fd=0):
    """Whatever happens in it, the terminal is then put back as it was, once, and what was typed or pasted and not read is
    thrown away: it would reach the shell."""
    try:
        before = termios.tcgetattr(fd)
    except termios.error:
        before = None
    paused = signal.getsignal(signal.SIGTSTP)
    try:
        yield
    finally:
        blocked = signal.pthread_sigmask(signal.SIG_BLOCK, STOPS)
        try:
            signal.signal(signal.SIGTSTP, paused)
            if before:
                termios.tcsetattr(fd, termios.TCSAFLUSH, before)
        except (termios.error, OSError):
            pass  # the terminal is gone
        finally:
            signal.pthread_sigmask(signal.SIG_SETMASK, blocked)


def _read_line(fd):
    data = b""
    while b"\n" not in data and len(data) < 65536:
        # a signal that comes right before a read would be heard only after it, which is when something is typed
        if _woken and fd not in select.select([fd, _woken[0]], [], [])[0]:
            with contextlib.suppress(BlockingIOError):
                os.read(_woken[0], 4096)
            continue
        chunk = os.read(fd, 4096)
        if not chunk:
            raise _Signal()  # the input has ended, as by Ctrl+D
        data += chunk
    return data


def ask(prompt):
    sys.stdout.write(prompt)
    sys.stdout.flush()
    answer = _read_line(0).decode("utf-8", "replace").strip()
    if KEY_MARK in answer:
        say(SHOWN)
    return answer


def yes(prompt):
    return ask(prompt + " [y/N] ").lower() in ("y", "yes")


def _read_rest(fd, hidden):
    """What follows a line within PASTE_SECONDS: the rest of a paste. It is read with no lines made of it, so that one
    without its end is seen too. At most 64 KB are kept, and it is read for 5 seconds at most."""
    raw = list(hidden)
    raw[3] &= ~termios.ICANON
    raw[6] = list(hidden[6])
    raw[6][termios.VMIN], raw[6][termios.VTIME] = 1, 0
    termios.tcsetattr(fd, termios.TCSANOW, raw)
    kept, until = b"", time.monotonic() + 5
    while time.monotonic() < until and select.select([fd], [], [], PASTE_SECONDS)[0]:
        chunk = os.read(fd, 4096)
        if not chunk:
            break
        if len(kept) < 65536:
            kept += chunk
    termios.tcsetattr(fd, termios.TCSANOW, hidden)
    return kept


def ask_hidden(prompt, fd=0):
    """What is typed or pasted while the terminal does not show it. It is read only where the echo is seen to be off, and
    the echo stays off: the caller's _terminal puts it back. More than one line comes back with its line breaks."""
    try:
        hidden = termios.tcgetattr(fd)
    except termios.error:
        raise _Stop(IN_A_TERMINAL) from None
    hidden[3] = (hidden[3] | termios.ICANON) & ~(termios.ECHO | termios.ECHONL)
    signal.signal(signal.SIGTSTP, signal.SIG_IGN)  # after a stop the shell would give back a terminal that echoes
    termios.tcsetattr(fd, termios.TCSAFLUSH, hidden)
    if termios.tcgetattr(fd)[3] & termios.ECHO:
        raise _Stop(IN_A_TERMINAL)
    sys.stdout.write(prompt)
    sys.stdout.flush()
    data = _read_line(fd)
    data += _read_rest(fd, hidden)
    sys.stdout.write("\n")
    sys.stdout.flush()
    return data.decode("utf-8", "replace").strip()


# ==== the configuration ====

def _config():
    return os.path.join(store.home(), "watchbill.json")


def _servers():
    """The connected servers. _Stop where the file holds more than can be read of it: writing it anew would lose keys."""
    path = _config()
    if not os.path.lexists(path):
        return []
    found = store.servers()
    try:
        if not os.path.isfile(path):
            raise _Stop(NOT_READ)
        with open(path, "rb") as fh:
            entries = json.load(fh)["servers"]
        if not isinstance(entries, list) or len(entries) != len(found):
            raise _Stop(NOT_READ)
    except FileNotFoundError:
        return []
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        raise _Stop(NOT_READ) from None
    return found


@contextlib.contextmanager
def _changing():
    """One change of the configuration at a time. The lock stands in /tmp: a home on NFS refuses one on a folder."""
    fd, why = store._own(store._at("config", "change"), os.O_RDWR | os.O_CREAT)
    if fd is None:
        raise _Stop("This could not be done: %s." % why)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def _save_through(servers):
    """Writes the servers into the file that the configuration, a link, leads to, in place, and gives that file. It is
    written over with blanks behind, then cut, so that it can be read at every moment. With no server the link goes."""
    path = _config()
    target = os.path.realpath(path)
    text = (json.dumps({"servers": servers}) + "\n").encode("utf-8")
    fd = os.open(target, os.O_WRONLY)
    try:
        data = text.ljust(os.fstat(fd).st_size)
        while data:
            data = data[os.write(fd, data):]
        os.ftruncate(fd, len(text))
        os.fsync(fd)
    finally:
        os.close(fd)
    if not servers:
        os.unlink(path)
    return target


def _save_seen(change, there, lost):
    """change(servers) saves a change on what is there, under the lock; there(servers) says whether it is in them. Gives
    the servers as they are read SETTLE_SECONDS later. _Stop(lost) where the change is not in them: it is not done again."""
    with _changing():
        change(_servers())
    time.sleep(SETTLE_SECONDS)
    servers = _servers()
    if not there(servers):
        raise _Stop(lost)
    return servers


def _listed(servers):
    return ", ".join(server["address"] for server in servers)


def _room(servers, address):
    if len(servers) >= store.MOST_SERVERS and address not in [server["address"] for server in servers]:
        raise _Stop("Three servers are connected already: %s. Disconnect one first:\n    %s disconnect <address>" % (_listed(servers), _typed()))


# ==== one goodbye ====

def _goodbye(send, server, version, ident, seq, seconds):
    """None where the server took a goodbye with this id and seq, else why not, in words for a person."""
    line = send.Line(server, version, number=lambda: seq, trying=lambda *_: None, accepted=lambda *_: None,
                     outdated=lambda *_: None, seconds=seconds)
    line.start()
    report = send.reports.goodbye({"id": ident, "seq": seq, "version": version, "scope": server["receives"]})
    if line.finish(report, seconds):
        return None
    words = line.health()["error"]
    line.finish(None, 0)
    return words or send.NO_ANSWER


# ==== connect ====

def _is_this_machine(send, address):
    _, host, port, _ = send._parts(address)
    try:
        found = socket.getaddrinfo(host, port, 0, socket.SOCK_STREAM)
        ips = [ipaddress.ip_address(entry[4][0].split("%")[0]) for entry in found]
    except (OSError, ValueError):
        return False
    return bool(ips) and all((getattr(ip, "ipv4_mapped", None) or ip).is_loopback for ip in ips)


def _ask_key(send, address, others):
    for left in range(KEY_TRIES - 1, -1, -1):
        key = ask_hidden("API key of this server (it is not shown): ")
        other = next((one["address"] for one in others if one["key"] == key and one["address"] != address), None)
        if "\n" in key or "\r" in key:
            words = "That is more than one line, so it is no key, and nothing of it is sent."
        elif other:
            words = ("That is the key of %s, and it is not sent to another server. If the server has moved here, disconnect the old"
                     " address first:\n    %s disconnect %s\n" % (other, _typed(), other))
        elif store.KEY_RE.fullmatch(key) and len(key) <= MOST_KEY:
            return key
        else:
            words = "That cannot be a key."
        say(words + (" Try again." if left else ""))
    raise _Stop("Nothing was saved.")


def _adopted(bill, server, since):
    """What the reporter has been seen to do with the server, as the line that says it, or None where nothing was seen
    within ADOPT_SECONDS. since: when it was saved, or 0 where it was connected in just this way before."""
    most = _load("watchbill_report").MOST_SESSIONS  # the most that a report holds
    instance, until = store.instance(), time.monotonic() + ADOPT_SECONDS
    again = time.monotonic() + 2
    while True:
        health = _dict(store.load("health", instance))
        held = _dict(_dict(health.get("servers")).get(server["address"]))
        at = _time(health.get("at"))
        if (at and at >= since and _fresh(at, time.time()) and health.get("ended") is None and held.get("receives") == server["receives"]
                and store.holder(instance) is not None):
            answered = _time(held.get("taken_at"))
            accepted = answered is not None and answered >= since and not held.get("error")
            if server["receives"] == "work":
                if accepted or held.get("nothing") is True and not held.get("error"):
                    return "Connected. Only sessions on projects that name this server show up there."
            elif accepted:  # a number is said only of a report that the server took and that holds them all
                seen, coming = health.get("sessions"), health.get("coming")
                count = min(seen, most) if type(seen) is int and seen >= 0 else None
                if count == held.get("taken") == 0 and not coming:
                    return "Connected. No session runs here yet."
                if count and held.get("taken") == count:
                    return "Connected. %s there now." % _count(count, "session stands", "sessions stand")
        if time.monotonic() >= until:
            return None
        if time.monotonic() >= again:  # one that was on its way out has let its lock go by now
            bill.start()
            again = time.monotonic() + 2
        time.sleep(0.1)


def connect(args, bill, send):
    global _saved
    if len(args) > 1:
        raise _Stop(NOT_AFTER)
    if not args:
        raise _Stop("Say which server:\n    %s connect <address>" % _typed())
    address = store.address_form(args[0])
    if address is None:
        raise _Stop(send.NO_ADDRESS + ". It begins with https:// or http://.")
    parts = send._parts(address)
    if parts and parts[3]:
        raise _Stop("Leave out what follows the host and the port: " + "/".join(address.split("/")[:3]))
    if not (os.isatty(0) and os.isatty(1)):
        raise _Stop(IN_A_TERMINAL)
    if os.path.islink(_config()):
        raise _Stop(A_LINK)
    why = send.may_reach(address)
    if why:
        raise _Stop(why + ".")
    servers = _servers()
    _room(servers, address)
    if address in [server["address"] for server in servers]:
        say("This server is connected already. What you answer now takes the place of its key and of what it receives.")
    if address.startswith("http://") and not _is_this_machine(send, address):
        say(UNENCRYPTED)
        if not yes("Connect all the same?"):
            raise _Stop("Nothing was saved.")

    say("What should this server receive?\n  1  Everything, for your own server\n  2  Only projects that name this server, for a team's")
    receives = None
    while receives is None:
        receives = {"1": "everything", "2": "work"}.get(ask("Type 1 or 2: "))
    server = {"address": address, "key": _ask_key(send, address, servers), "receives": receives}

    say("Trying the key\u2026")
    version = bill._version()
    try:
        known = send.ask_versions(address, SECONDS, version)
    except OSError as error:
        raise _Stop("%s. Nothing was saved." % error) from None
    if send.VERSION not in known:
        raise _Stop(send.UPDATE + ". Nothing was saved.")
    why = _goodbye(send, server, version, str(uuid.uuid4()), 1, SECONDS)
    if why:
        raise _Stop(why + ". Nothing was saved.")

    since = []

    def change(servers):
        if os.path.islink(_config()):
            raise _Stop(A_LINK)
        _room(servers, address)
        _deaf()
        if not since:
            since.append(0 if server in servers else time.time())
        if address in [one["address"] for one in servers]:
            store.save_servers([server if one["address"] == address else one for one in servers])
        else:
            store.save_servers(servers + [server])

    _save_seen(change, lambda servers: server in servers, NOT_SAVED % _typed())
    _saved = True
    _announce("The key is good. Waiting for the first report, up to %d seconds\u2026" % ADOPT_SECONDS)
    bill.start()
    line, stopped = _until_stopped(lambda: _adopted(bill, server, since[0]))
    if server not in store.servers():  # taken off while this waited
        _saved = False
        raise _Stop(NOT_SAVED % _typed())
    if stopped:
        say("Connected. Not waiting for the first report.")
    elif line:
        say(line)
    elif store.holder(store.instance()) is not None and _fresh(_dict(store.load("health", store.instance())).get("at"), time.time()):
        say("Connected. Your sessions do not stand there yet. %s status says more." % _typed())
    else:
        bill.start()
        say("Connected. The reporter starts with your next session.")
    return 0


# ==== status ====

def _plain(text, most=300):
    """Text of a file as it may be printed: a name in a project's file is another person's."""
    return "".join(c for c in text if c.isprintable())[:most].strip() if isinstance(text, str) else ""


def _dict(value):
    return value if isinstance(value, dict) else {}


def _time(value):
    return value if type(value) in (int, float) and 0 < value < 1e11 else None


def _fresh(at, now):
    return _time(at) is not None and abs(now - at) < ALIVE_SECONDS


def _clock(at, now):
    then = time.localtime(at)
    return time.strftime("at %H:%M" if then[:3] == time.localtime(now)[:3] else "on %Y-%m-%d at %H:%M", then)


def _words(text):
    """What the reporter wrote of why, without the name of an exception or of a file of its own."""
    text = _plain(text)
    if re.fullmatch(r"\w+ at (\S+\.py:[0-9]+|an unknown place)", text) or text.startswith("The reporter has an error"):
        return "The reporter has an error of its own"
    return text


def _names(observed):
    """{project id: name} of the projects that the reporter has seen."""
    found = {}
    held = [*_dict(observed.get("sessions")).values(), *_dict(observed.get("copies")).values()]
    for one in held:
        project = _dict(_dict(one).get("project"))
        if isinstance(project.get("id"), str):
            found[project["id"]] = _plain(project.get("name"), 100)
    return found


def _count(number, one, many):
    return "%d %s" % (number, one if number == 1 else many)


def status(args, bill, send, now=None):
    now = time.time() if now is None else now
    if args:
        raise _Stop("watchbill status takes nothing after it.")
    servers = _servers()
    if not servers:
        say("No server is connected. Connect one:\n    %s connect <address>" % _typed())
        return 0
    instance = store.instance()
    health = _dict(store.load("health", instance))
    observed = _dict(_dict(store.load("state", instance)).get("observed"))
    names = _names(observed)
    holder = store.holder(instance)
    running = holder is not None and _fresh(health.get("at"), now)
    old = holder is not None and not running  # it lives, and cannot write that down
    for server in servers:
        say(server["address"])
        say("  " + RECEIVES[server["receives"]])
        held = _dict(_dict(health.get("servers")).get(server["address"]))
        answered = _time(held.get("ok_at"))
        error = _words(held.get("error"))
        if error:
            say("  Not reporting: %s%s" % (error, ". Last answered %s" % _clock(answered, now) if answered else ""))
        elif answered:
            say("  Last answered " + _clock(answered, now))
        elif running and server["receives"] == "work" and held.get("nothing") is True:
            say("  Nothing to send yet: no session is on a project that names this server.")
        else:
            say("  Not known whether it answers" if old else "  Has not answered yet")
        if held.get("refused"):
            say("  One report was not sent, because something in it was wrong. Please report this.")
        if server["receives"] == "work":
            for ident, word in _dict(held.get("status")).items():
                name = names.get(ident) or "A project"
                if word == "pending":
                    say("  %s: waits for an admin to let you in" % name)
                elif word == "removed":
                    say("  %s: an admin removed you" % name)
    say()

    if running:
        sessions, waiting = health.get("sessions"), health.get("waiting")
        sessions, waiting = (n if type(n) is int and n >= 0 else 0 for n in (sessions, waiting))
        seen = _count(sessions, "session", "sessions") + (", %s you" % _count(waiting, "needs", "need") if waiting else "")
        say("The reporter runs, version %s. It sees %s." % (_plain(holder["version"] or health.get("version"), 40), seen))
        if health.get("list"):
            say("It cannot see your sessions just now: " + _words(health["list"]))
        unlisted = health.get("unlisted")
        if type(unlisted) is int and unlisted > 0:
            one = unlisted == 1
            say("%s here that Claude Code itself does not list, so %s missing on the wall. If %s at a first question, such as the trust in %s or the sign-in, answer that."
                % (_count(unlisted, "session runs", "sessions run"), *(("it is", "it waits", "its folder") if one else ("they are", "they wait", "their folders")))
                + (" If %s at work, another container that shares this home can have taken %s place in the list: update AI-Containers and start the container again."
                   % (("it is", "its") if one else ("they are", "their")) if store.in_container() else ""))
    else:
        stopped = _dict(health.get("stopped"))
        if old:
            written = _time(health.get("at"))
            say("The reporter runs, but %s, so what stands here may not be true any more. Look whether the disk with ~/.claude is full or cannot be written."
                % ("it last wrote something down " + _clock(written, now) if written else "it has written nothing down yet"))
        else:
            if stopped and (_time(stopped.get("at")) or 0) >= (_time(health.get("at")) or 0):
                why = _words(stopped.get("why"))
            else:
                why = _words(health.get("ended")) or ("It ended without a word" if health else "It has not run yet")
            say("The reporter does not run. %s. It starts with your next session." % why.rstrip("."))

    shown = [sid for sid, one in _dict(observed.get("sessions")).items() if _dict(one).get("shown") is True]

    def drawn(sid):
        try:
            return store.load("status", sid) is not None
        except ValueError:
            return False

    if running and shown and not any(drawn(sid) for sid in shown):
        say("Install Shipwright's status line for cost, context and limits: /workflows-core:statusline")
    if store.in_container() and not _plain(os.environ.get("AI_MACHINE_NAME", "")):
        say("This container has no machine name. Set AI_MACHINE_NAME to the name of your machine: with AI-Containers in its"
            " sandbox.local.env, else in the container's environment. Then start the container again.")
    return 0


# ==== disconnect ====

def _lives():
    """A test of whether an instance of this HOME has a reporter: one with a lock file here is asked for its lock; one
    without, as in another container, by the age of its health file. And the instances that have a lock file here."""
    prefix = store.lock_path("x")[:-len("x.lock")]
    here = {path[len(prefix):-len(".lock")] for path in glob.glob(glob.escape(prefix) + "*.lock")}

    def lives(instance):
        try:
            if instance in here:
                return store.holder(instance) is not None
            health = _dict(store.load("health", instance))
            return health.get("ended") is None and _fresh(health.get("at"), time.time())
        except ValueError:  # no name of an instance
            return False

    return lives, here


def _living():
    lives, here = _lives()
    return any(lives(instance) for instance in here | set(store.names("health")))


def _gone():
    """Whether the reporters have gone; None where a server has been connected meanwhile, so that one goes on."""
    until = time.monotonic() + GONE_SECONDS
    while _living():
        if store.connected():
            return None
        if time.monotonic() >= until:
            return False
        time.sleep(0.1)
    return True


def _heard(instance, address):
    """The state and its entry for the server, where it has heard anything from this instance, else (None, None)."""
    state = _dict(store.load("state", instance))
    held = _dict(_dict(state.get("servers")).get(address))
    seq = held.get("seq")
    return (state, held) if type(seq) is int and 0 < seq < 2 ** 52 else (None, None)


def _left_untold(address):
    """Whether a container or another Claude folder that does not run has told the server of sessions: nobody tells it that they are gone."""
    lives, _ = _lives()
    return any(instance != store.instance() and _heard(instance, address)[0] and not lives(instance) for instance in store.names("state"))


def _word(instance, address):
    """What the health file holds of the goodbye to a disconnected server: True, False, or None for nothing yet."""
    return _dict(_dict(store.load("health", instance)).get("byes")).get(address)


def _await_word(instance, address):
    until = time.monotonic() + TOLD_SECONDS
    while _word(instance, address) is None and time.monotonic() < until:
        time.sleep(0.1)
    return _word(instance, address)


def _is_kept(kind, name):
    """Whether the name is one that the reporter or a hook gives a file in this folder."""
    if name.startswith(store.TEMP):
        return True
    if kind == "asked":  # the status line's: the machine and the config folder, every other character as _
        return re.fullmatch(r"[A-Za-z0-9_]{1,200}", name) is not None
    return store._loadable(kind, name) is not None


def _remove_kept():
    """Whether every file that the reporter and the hooks keep is gone. Nothing is reached through a link."""
    flags, done = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, True
    try:
        top = os.open(os.path.join(store.home(), "watchbill"), flags)
    except FileNotFoundError:
        return True
    except OSError:
        return False
    try:
        for kind in KEPT:
            try:
                folder = os.open(kind, flags, dir_fd=top)
            except FileNotFoundError:
                continue
            except OSError:
                done = False
                continue
            try:
                for name in os.listdir(folder):
                    try:
                        if _is_kept(kind, name) and stat.S_ISREG(os.stat(name, dir_fd=folder, follow_symlinks=False).st_mode):
                            os.unlink(name, dir_fd=folder)
                    except FileNotFoundError:
                        pass
                    except OSError:
                        done = False
            finally:
                os.close(folder)
            try:
                os.rmdir(kind, dir_fd=top)
            except OSError:  # something else is in it
                pass
    finally:
        os.close(top)
    return done


def _clean_up(address=None):
    """After the last server. The reporters first: one that runs would write its files again. address: that server,
    where the reporter that runs here is to tell it; its word is read before the files go."""
    gone, stopped = _until_stopped(_gone)
    if gone is None and not stopped:  # it is not the last any more: nothing is removed
        if address:
            told, stopped = _until_stopped(lambda: _await_word(store.instance(), address))
            if stopped:
                say(UNKNOWN)
            elif told is not True:
                say(UNTOLD)
        return
    if address:
        if stopped:
            say(UNKNOWN)
        elif _word(store.instance(), address) is not True:
            say(UNTOLD)
    again = "Once it has ended, run:\n    %s disconnect" % _typed()
    if not gone and not stopped:
        say("The reporter has not ended yet, so what Watchbill kept is still there. " + again)
        return
    with _changing():
        if store.connected():  # one was connected meanwhile
            return
        done = _remove_kept()
    folder = _short(os.path.join(store.home(), "watchbill"))
    say("What Watchbill kept in %s is removed." % folder if done else "Not all that Watchbill kept in %s could be removed." % folder)
    if stopped and _living():
        say("The reporter has not ended yet, and may write there again. " + again)


def _tell(server, bill, send):
    """A goodbye for this instance's reporter, which does not run, with its id and the next seq. Whether it was taken."""
    instance = store.instance()
    state, held = _heard(instance, server["address"])
    ident = _dict(held).get("id")
    if not (isinstance(ident, str) and bill.ID_RE.fullmatch(ident)):
        return False  # it has heard of this machine, and what it knows it by cannot be read any more
    held["seq"] = seq = held["seq"] + 1
    try:
        store.save("state", instance, state)  # before it goes out, so that none repeats it
    except (OSError, ValueError):
        pass
    return not _goodbye(send, server, bill._version(), ident, seq, BYE_SECONDS)


def disconnect(args, bill, send):
    if len(args) > 1:
        raise _Stop("Give one address. If one of those words was a key, revoke it: it stands in your shell's history now.")
    servers = _servers()
    if not servers:
        say("No server is connected.")
        if any(os.path.isdir(os.path.join(store.home(), "watchbill", kind)) for kind in KEPT):  # left by a call before
            _deaf()
            _clean_up()
        return 1 if args else 0
    if args:
        address = store.address_form(args[0])
    elif len(servers) == 1 and os.isatty(0) and os.isatty(1):
        if not yes("Disconnect %s?" % servers[0]["address"]):
            raise _Stop("Nothing was changed.")
        address = servers[0]["address"]
    else:
        raise _Stop("Say which server:\n    %s disconnect <address>\nConnected: %s" % (_typed(), _listed(servers)))
    instance = store.instance()
    server, heard, running, untold, through = None, False, False, False, None

    def change(servers):
        nonlocal server, heard, running, untold, through
        found = next((one for one in servers if one["address"] == address), None)
        if found is None:
            if server is None:
                raise _Stop("That server is not connected. Connected: " + (_listed(servers) or "none"))
            return  # another call has taken it off meanwhile
        if server is None:  # all that a reporter changes is asked before it can see this one
            heard = _heard(instance, address)[0] is not None
            running = store.holder(instance) is not None and _fresh(_dict(store.load("health", instance)).get("at"), time.time())
            untold = _left_untold(address)
        server = found
        _deaf()  # from here on it is done to the end, but for the waits
        rest = [one for one in servers if one["address"] != address]
        if os.path.islink(_config()):
            through = _save_through(rest)
        else:
            store.save_servers(rest)

    left = _save_seen(change, lambda servers: all(one["address"] != address for one in servers), STILL_THERE)
    say("Disconnected " + address)
    if through:
        say("watchbill.json is a link: the key is removed from the file that it leads to, %s.%s"
            % (_plain(through, 1000), "" if left else " The link is removed too."))
    if heard:  # a reporter that ran sees this and says goodbye by itself
        _announce("Telling the server\u2026")
        if not running or left:
            told, stopped = _until_stopped((lambda: _await_word(instance, address)) if running else (lambda: _tell(server, bill, send)))
            if stopped:
                say(UNKNOWN)
            elif told is not True:
                say(UNTOLD)
    if untold:
        say(CONTAINERS)
    if not left:
        _clean_up(address if heard and running else None)
    return 0


# ==== the launcher ====

def _launcher():
    return os.path.join(store.home(), "bin", "watchbill")


def _link_state():
    link = os.path.expanduser(LINK)
    if not os.path.lexists(link):
        return "none"
    return "ours" if os.path.islink(link) and os.readlink(link) == _launcher() else "other"


def _on_path():
    folder = os.path.realpath(os.path.dirname(os.path.expanduser(LINK)))
    return any(os.path.isabs(part) and os.path.realpath(part) == folder for part in os.environ.get("PATH", "").split(os.pathsep))


def _report_setup():
    state = _link_state()
    say({"none": "There is no link at %s yet." % LINK, "ours": "%s is a link to it." % LINK,
         "other": "%s is something else, and stays as it is." % LINK}[state])
    say("The folder ~/.local/bin is on your PATH." if _on_path() else "The folder ~/.local/bin is not on your PATH.")
    say("Type this in a terminal, not in Claude:")
    say("    %s connect <address>" % _typed())


def setup():
    path = _launcher()
    held = None
    if os.path.lexists(path):
        try:
            if not stat.S_ISREG(os.lstat(path).st_mode):
                raise OSError
            with open(path, "rb") as fh:
                held = fh.read(65536).decode("utf-8", "replace")
        except OSError:
            held = ""
    if held is not None and LAUNCHER_MARK not in held:
        say("%s is something else, and stays as it is. Nothing was set up." % path)
        return 1
    root = os.path.join(store.home(), "watchbill", "root")
    store._folder(os.path.dirname(root))
    store._write(root, os.path.dirname(HERE) + "\n")
    if held != LAUNCHER:
        store._folder(os.path.dirname(path))
        store._write(path, LAUNCHER)
    os.chmod(path, 0o700)
    say("The watchbill command is set up at %s" % path)
    _report_setup()
    return 0


def link():
    if not os.path.isfile(_launcher()):
        say("The watchbill command is not set up yet. Run /workflows-core:watchbill in Claude Code.")
        return 1
    target = os.path.expanduser(LINK)
    try:
        os.makedirs(os.path.dirname(target), exist_ok=True)
        os.symlink(_launcher(), target)  # it replaces nothing
    except FileExistsError:
        pass
    except OSError:
        say("The link could not be made.")
    _report_setup()
    return 0 if _link_state() == "ours" else 1


# ==== the verbs ====

class _Times:
    """This module for watchbill.py's _short_times: a script that is loaded by its path stands in no list of modules."""

    def __setattr__(self, name, value):
        globals()[name] = value


VERBS = {"connect": connect, "status": status, "disconnect": disconnect}


def _help():
    word = _typed()
    return "\n".join("%s %-23s %s" % (word, verb, what) for verb, what in (
        ("connect <address>", "Show your sessions on a Watchbill server"), ("status", "See what is connected"),
        ("disconnect <address>", "Stop showing them there")))


def _run(argv):
    if any(KEY_MARK in word for word in argv):  # it is on a command line already: nothing is done with it
        raise _Stop(NOT_AFTER)
    if not argv or argv[0] not in VERBS:
        say(_help())
        return 0 if argv in (["help"], ["--help"], ["-h"]) else 1
    bill = _load("watchbill")
    bill._short_times(connect=_Times())  # the self-test's
    return VERBS[argv[0]](argv[1:], bill, _load("watchbill_send"))


def main(argv):
    """The verbs of `watchbill`. Whatever happens, no traceback, which could show a value. A verb that asks leaves the
    terminal as it found it (_terminal). Each way in which connect ends without success says that nothing was saved."""
    _listen()
    asks = argv[:1] in (["connect"], ["disconnect"]) and os.isatty(0)
    try:
        with _terminal() if asks else contextlib.nullcontext():
            return _run(argv)
    except _Stop as stop:
        words = stop.words
    except _Signal:
        words = "\nStopped." + ("" if argv[:1] == ["connect"] else " Nothing was changed.")
    except OSError as error:
        words = "This could not be done: %s." % (error.strerror or "the system refused it")
    except Exception:
        words = "Something went wrong inside Watchbill."
    if argv[:1] == ["connect"] and not _saved and "Nothing was saved." not in words:
        words += (" " if words.endswith("Stopped.") else "\n") + "Nothing was saved."
    try:
        say(words)
    except OSError:  # nobody reads it any more: nothing more is written, also not at the end of the process
        os.dup2(os.open(os.devnull, os.O_WRONLY), 1)
    return 1


def _own_main(argv):
    if argv in (["setup"], ["link"]):
        try:
            return setup() if argv == ["setup"] else link()
        except OSError as error:
            say("The watchbill command could not be set up: %s." % (error.strerror or "the system refused it"))
            return 1
    if argv == ["--selftest"]:
        return selftest()
    print("usage: watchbill_connect.py setup | link | --selftest", file=sys.stderr)
    return 2


# ==== selftest ====

def selftest():
    import hashlib
    import http.server
    import pty
    import shutil
    import subprocess
    import tempfile
    import threading
    import traceback

    failed, ran, counting, stops, homes, outputs, arguments = [], [0], threading.Lock(), [], [], [], []
    KEY, KEY2 = "wbk_example_not_a_real_key_0123456789", "wbk_example_another_not_real_key_987654"
    temp = tempfile.mkdtemp(prefix="watchbill-connect-")
    # the homes below hand on nothing of this either: in a container the reporter is named after its host name then
    before = {name: os.environ.pop(name) for name in list(os.environ) if name.startswith("AI_") or name in ("DEV_CONTAINER_MODE", "CLAUDE_CONFIG_DIR")}
    INSTANCE = store.instance()
    HOOK = os.path.join(os.path.dirname(HERE), "hooks", "watchbill-start.sh")
    BASH = shutil.which("bash")

    def check(name, ok, seen=""):
        with counting:
            ran[0] += 1
            if not ok:
                failed.append("%s: %r" % (name, seen))

    def until(what, seconds=8.0):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if what():
                return True
            time.sleep(0.01)
        return bool(what())

    def slower():
        """How many times longer than usual this machine takes to start a program just now, and 1 at least. A limit that a
        check sets is for a machine at rest, and is multiplied by it: with 20 programs waiting for 4 processors each step
        takes longer, and that says nothing of what is checked."""
        began = time.monotonic()
        subprocess.run([sys.executable, "-I", "-S", "-c", ""])
        return max(1.0, (time.monotonic() - began) / 0.025)

    class Server:
        """A Watchbill that keeps what it gets: (report, Authorization). report(body) and start() give (status, body, headers)."""

        def __init__(self, report=None, start=None):
            self.got = []
            self.report = report or (lambda body: (200, {"ok": True, "projects": []}, {}))
            self.start = start or (lambda: (200, {"versions": [1]}, {}))
            outer = self

            class Handler(http.server.BaseHTTPRequestHandler):
                def log_message(self, *args):
                    pass

                def _answer(self, status, body, headers):
                    body = body if isinstance(body, bytes) else json.dumps(body).encode()
                    self.send_response(status)
                    for name, value in headers.items():
                        self.send_header(name, value)
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)

                def do_GET(self):
                    self._answer(*outer.start())

                def do_POST(self):
                    body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                    outer.got.append((body, self.headers["Authorization"]))
                    self._answer(*outer.report(body))

            class Http(http.server.ThreadingHTTPServer):
                daemon_threads = True

                def handle_error(self, request, address):
                    pass

            self.httpd = Http(("127.0.0.1", 0), Handler)
            self.address = "http://127.0.0.1:%d" % self.httpd.server_address[1]
            threading.Thread(target=self.httpd.serve_forever, args=(0.02,), daemon=True).start()
            stops.append(self.stop)

        def stop(self):
            self.httpd.shutdown()
            self.httpd.server_close()

        def byes(self):
            return [body for body, _ in list(self.got) if "bye" in body["reporter"]]

    TIMES = {"ROUND_SECONDS": 0.2, "REST_SECONDS": 0.02, "FIRST_SECONDS": 0.5, "send.FIRST_WAIT": 0.2, "send.JUMP_LOOK": 0.05,
             "connect.SECONDS": 1.5, "connect.BYE_SECONDS": 1, "connect.GONE_SECONDS": 8, "connect.ADOPT_SECONDS": 6,
             "connect.TOLD_SECONDS": 4, "PART_SECONDS": 2, "BYE_SECONDS": 3}

    # holds the lock of its home's reporter until its input ends
    HOLDS = """if True:
        import importlib.util, sys
        spec = importlib.util.spec_from_file_location("watchbill_store", sys.argv[1])
        store = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(store)
        lock = store.Lock(store.instance())
        print(lock.take("1.0.0"), flush=True)
        sys.stdin.read()
        lock.release()
        """

    class Home:
        def __init__(self, **times):
            self.top = tempfile.mkdtemp(dir=temp)
            self.user, self.home = os.path.join(self.top, "user"), os.path.join(self.top, "dev-workflows")
            self.bin = os.path.join(self.top, "bin")
            os.makedirs(self.bin)
            os.makedirs(self.user)
            with open(os.path.join(self.bin, "claude"), "w") as fh:
                fh.write('#!/bin/sh\necho \'[{"pid": %d, "sessionId": "a", "kind": "interactive", "status": "busy", "name": "secret plans",'
                         ' "cwd": "/", "startedAt": 1}]\'\n' % os.getpid())
            os.chmod(os.path.join(self.bin, "claude"), 0o755)
            os.symlink(sys.executable, os.path.join(self.bin, "python3"))
            self.env = {"PATH": self.bin + os.pathsep + os.environ.get("PATH", os.defpath), "HOME": self.user,
                        "WATCHBILL_TEST_HOME": self.home, "WATCHBILL_TEST_TIMES": json.dumps(dict(TIMES, **times))}
            self.plugin = self.plug("1.0.0")
            self.script = os.path.join(self.plugin, "scripts", "watchbill.py")
            homes.append(self)

        def plug(self, version):
            folder = os.path.join(self.top, "plugin-" + version)
            os.makedirs(os.path.join(folder, ".claude-plugin"))
            with open(os.path.join(folder, ".claude-plugin", "plugin.json"), "w") as fh:
                json.dump({"name": "workflows-core", "version": version}, fh)
            os.symlink(HERE, os.path.join(folder, "scripts"))
            return folder

        def path(self, *parts):
            return os.path.join(self.home, *parts)

        def write(self, relative, value):
            path = self.path(*relative.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as fh:
                fh.write(value if isinstance(value, str) else json.dumps(value))

        def connected(self, *servers):
            self.write("watchbill.json", {"servers": [{"address": address, "key": key, "receives": receives}
                                                      for address, receives, key in servers]})

        def config(self):
            try:
                with open(self.path("watchbill.json")) as fh:
                    return {one["address"]: (one["receives"], one["key"]) for one in json.load(fh)["servers"]}
            except FileNotFoundError:
                return {}

        def load(self, relative):
            try:
                with open(self.path(*relative.split("/"))) as fh:
                    return json.load(fh)
            except (FileNotFoundError, ValueError):
                return {}

        def run(self, *words, script=None, env=None):
            """(exit code, output) of one call without a terminal."""
            arguments.extend(words)
            done = subprocess.run([sys.executable, "-I", script or self.script, *words], env=env or self.env, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=20)
            out = done.stdout.decode("utf-8", "replace")
            outputs.append(out)
            return done.returncode, out

        def pids(self):
            listed = subprocess.run(["ps", "-A", "-ww", "-o", "pid=", "-o", "args="], stdout=subprocess.PIPE).stdout.decode("utf-8", "replace")
            arguments.append(listed)
            return [int(line.split()[0]) for line in listed.splitlines() if self.top in line and "--here" in line]

        def clean(self):
            for _ in range(3):
                for pid in self.pids():
                    with contextlib.suppress(ProcessLookupError):  # it has ended since it was listed
                        os.kill(pid, signal.SIGKILL)
                if until(lambda: not self.pids(), 2):
                    break
            mark = hashlib.sha256(os.fsencode(os.path.realpath(self.home))).hexdigest()[:8]
            for path in glob.glob("/tmp/watchbill-%d-%s-*" % (os.getuid(), mark)):
                os.unlink(path)

    class Call:
        """A call in a pseudo-terminal of its own, which is its controlling terminal."""

        CTTY = "import fcntl, os, sys, termios; fcntl.ioctl(0, getattr(termios, 'TIOCSCTTY', 0x20007461), 0); os.execv(sys.executable, [sys.executable, '-I', *sys.argv[1:]])"

        def __init__(self, home, *words):
            self.out, self.master, self.slave = b"", *pty.openpty()
            arguments.extend(words)
            self.child = subprocess.Popen([sys.executable, "-I", "-c", self.CTTY, home.script, *words], env=home.env, stdin=self.slave,
                                          stdout=self.slave, stderr=self.slave, start_new_session=True)
            stops.append(self.end)

        def _read(self, seconds):
            if select.select([self.master], [], [], seconds)[0]:
                self.out += os.read(self.master, 4096)
                return True
            return False

        def sees(self, text, times=1, seconds=8.0):
            end = time.monotonic() + seconds
            while self.text().count(text) < times:
                if time.monotonic() >= end or (not self._read(0.05) and self.child.poll() is not None):
                    return self.text().count(text) >= times
            return True

        def type(self, text):
            os.write(self.master, text.encode())

        def pour(self, text):
            """A paste that is larger than the terminal takes at once."""
            data, end = text.encode(), time.monotonic() + 8
            os.set_blocking(self.master, False)
            try:
                while data and time.monotonic() < end:
                    if select.select([], [self.master], [], 0.01)[1]:
                        with contextlib.suppress(BlockingIOError):
                            data = data[os.write(self.master, data[:1024]):]
                    self._read(0)
            finally:
                os.set_blocking(self.master, True)
            return not data

        def echoes(self):
            return bool(termios.tcgetattr(self.slave)[3] & termios.ECHO)

        def hidden(self):
            return until(lambda: not self.echoes(), 3)

        def text(self):
            return self.out.decode("utf-8", "replace").replace("\r", "")

        def done(self, seconds=10.0):
            end = time.monotonic() + seconds
            while self.child.poll() is None and time.monotonic() < end:
                self._read(0.05)
            while self._read(0):
                pass
            outputs.append(self.text())
            return self.child.poll()

        def end(self):
            if self.child.poll() is None:
                self.child.kill()
                self.child.wait()
            for fd in (self.master, self.slave):
                with contextlib.suppress(OSError):
                    os.close(fd)

        def answer(self, choice="1", key=KEY):
            """Up to the key, and it. Whether the questions came."""
            if not self.sees("Type 1 or 2: "):
                return False
            self.type(choice + "\n")
            if not (self.sees("not shown): ") and self.hidden()):
                return False
            self.type(key + "\n")
            return True

    def connects():
        server, home = Server(), Home()
        call = Call(home, "connect", server.address + "/")
        check("no default: an empty answer asks again", call.sees("Type 1 or 2: ") and (call.type("\n"), call.sees("Type 1 or 2: ", 2))[1], call.text())
        call.type("3\n")
        check("so does another one", call.sees("Type 1 or 2: ", 3), call.text())
        call.type("1\n")
        check("the terminal shows nothing of the key", call.sees("not shown): ") and call.hidden(), call.text())
        call.type("\n  %s  \n\n" % KEY)
        check("connected, with exit code 0", call.done() == 0 and "Connected. 1 session stands there now." in call.text(), call.text())
        check("the terminal is as it was", call.echoes())
        check("after the save it says that it waits", "The key is good. Waiting for the first report, up to 6 seconds\u2026" in call.text(), call.text())
        check("no question of http for this machine", "unencrypted" not in call.text(), call.text())
        check("what is saved: the address in its form, the key without blanks", home.config() == {server.address: ("everything", KEY)}, home.config())
        check("in a file of 0600", os.stat(home.path("watchbill.json")).st_mode & 0o777 == 0o600)
        first = server.got[0] if server.got else ({"reporter": {}}, None)
        check("the key was tried by a goodbye of a reporter of its own", first[0]["reporter"].get("bye") is True and first[0]["reporter"]["seq"] == 1
              and first[0]["reporter"]["scope"] == "everything" and first[0]["sessions"] == [] and "machine" not in first[0] and first[1] == "Bearer " + KEY, first)
        check("the reporter runs then", until(lambda: len(server.got) > 1) and len(home.pids()) == 1, len(server.got))
        check("under another id than the try", server.got[-1][0]["reporter"]["id"] != first[0]["reporter"]["id"])

        living = None

        def seen():
            nonlocal living
            living = home.run("status")
            return "Last answered at" in living[1] and "It sees 1 session" in living[1]

        check("status with a living reporter", until(seen) and living[0] == 0 and server.address in living[1] and "Receives everything" in living[1]
              and "The reporter runs, version 1.0.0. It sees 1 session." in living[1], living)
        check("it asks for the status line, where no session has a snapshot", "Install Shipwright's status line for cost, context and limits: /workflows-core:statusline\n" in living[1], living)
        check("and names no session", "secret plans" not in living[1] and KEY[:8] not in living[1], living)
        home.write("watchbill/status/a.json", {"at": 1})
        check("no such line once one has", "/workflows-core:statusline" not in home.run("status")[1])
        check("and no word of a session that is missing", "does not list" not in living[1], living)
        held = "watchbill/health/" + os.listdir(home.path("watchbill", "health"))[0]
        os.kill(home.pids()[0], signal.SIGSTOP)  # so that it does not write its health file meanwhile
        try:
            for many, wanted in ((1, "1 session runs here that Claude Code itself does not list, so it is missing on the wall. If it waits at a first question, such as the trust in its folder or the sign-in, answer that."),
                                 (2, "2 sessions run here that Claude Code itself does not list, so they are missing on the wall. If they wait at a first question, such as the trust in their folders or the sign-in, answer that."),
                                 (0, None), (None, None), ("x", None), (True, None), (-1, None)):
                home.write(held, dict(home.load(held), unlisted=many, at=time.time()))
                got = home.run("status")
                check("a session that Claude Code does not list: %r" % (many,), (wanted + ("" if store.in_container() else "\n") in got[1]) if wanted else "does not list" not in got[1], got)
        finally:
            os.kill(home.pids()[0], signal.SIGCONT)
        box = Home()
        box.env.update(AI_CONTAINER_NAME="lantern-ai-container", AI_MACHINE_NAME="workstation")
        box.connected((server.address, "everything", KEY))
        box.run("run")
        held = "watchbill/health/lantern.json"
        check("a reporter in a container", until(lambda: "It sees 1 session" in box.run("status")[1]), box.run("status"))
        os.kill(box.pids()[0], signal.SIGSTOP)
        for many, wanted in ((1, "answer that. If it is at work, another container that shares this home can have taken its place in the list: update AI-Containers and start the container again.\n"),
                             (2, "answer that. If they are at work, another container that shares this home can have taken their place in the list: update AI-Containers and start the container again.\n"), (0, None)):
            box.write(held, dict(box.load(held), unlisted=many, at=time.time()))
            got = box.run("status")
            check("in a container the other cause too: %d" % many, wanted in got[1] if wanted else "AI-Containers" not in got[1], got)

        if os.path.isdir("/proc/self"):
            with open("/proc/%d/environ" % home.pids()[0], "rb") as fh:
                check("no key in the reporter's environment", KEY.encode() not in fh.read())

        for pid in home.pids():
            os.kill(pid, signal.SIGKILL)
        until(lambda: not home.pids())
        dead = home.run("status")
        check("status with a dead reporter", dead[0] == 0 and "The reporter does not run. It ended without a word. It starts with your next session." in dead[1], dead)

        again = Call(home, "connect", server.address)
        check("the same address again: it says so before it asks", again.sees("Type 1 or 2: ") and again.text().index("connected already") < again.text().index("What should"), again.text())
        check("and replaces key and choice", again.answer("2", KEY2) and again.done(15) == 0 and "Only sessions on projects that name this server show up there." in again.text()
              and home.config() == {server.address: ("work", KEY2)}, again.text())
        team, other = Server(), Home()
        call = Call(other, "connect", team.address)
        check("a team's server for which there is nothing", call.answer("2") and call.done(15) == 0
              and "Only sessions on projects that name this server show up there." in call.text(), call.text())
        check("status says that there is nothing to send to a team's server",
              until(lambda: "Nothing to send yet: no session is on a project that names this server." in other.run("status")[1]), other.run("status"))

    def with_a_running_reporter():
        server, home = Server(), Home()
        call = Call(home, "connect", server.address)
        check("connected", call.answer() and call.done() == 0, call.text())
        check("it reports", until(lambda: [body for body, _ in server.got if body["sessions"]]), server.got)
        byes = len(server.byes())
        code, out = home.run("disconnect", server.address)
        check("disconnect with a running reporter", code == 0 and "Disconnected " + server.address in out and UNTOLD not in out, out)
        check("that one says goodbye by itself", len(server.byes()) == byes + 1 and server.byes()[-1]["reporter"]["id"] == server.got[-2][0]["reporter"]["id"],
              server.byes())
        check("it has gone, and what it kept is removed", not home.pids() and "What Watchbill kept in %s is removed." % home.path("watchbill") in out
              and os.listdir(home.path("watchbill")) == [] and not home.config(), (out, home.pids(), os.listdir(home.path("watchbill"))))

    IDENT = "4c1a8f3e-92d7-4b05-bc6e-27a0f5d1983b"

    def without_a_reporter():
        server, other, home = Server(), Server(), Home()
        home.connected((server.address, "work", KEY), (other.address, "everything", KEY2))
        home.write("watchbill/state/%s.json" % INSTANCE, {"observed": {}, "servers": {server.address: {"id": IDENT, "seq": 41}}})
        code, out = home.run("disconnect", server.address)
        bye = server.byes()
        check("disconnect without one: a goodbye with the id and the next seq", code == 0 and len(bye) == 1 and bye[0]["reporter"]["id"] == IDENT
              and bye[0]["reporter"]["seq"] == 42 and bye[0]["reporter"]["scope"] == "work" and server.got[0][1] == "Bearer " + KEY, (out, bye))
        check("the seq is in the file", home.load("watchbill/state/%s.json" % INSTANCE)["servers"][server.address]["seq"] == 42)
        check("only that server goes, and nothing is removed", home.config() == {other.address: ("everything", KEY2)} and "removed" not in out
              and os.path.isfile(home.path("watchbill", "state", INSTANCE + ".json")) and not other.got, (out, home.config()))
        code, out = home.run("disconnect", server.address)
        check("one that is not connected: which are", code == 1 and "not connected" in out and other.address in out, out)
        code, out = home.run("disconnect")
        check("without an address and without a terminal: which", code == 1 and other.address in out and home.config(), out)
        call = Call(home, "disconnect")
        check("without an address and with one server it asks", call.sees("Disconnect %s? [y/N] " % other.address), call.text())
        call.type("\n")
        check("no is the default", call.done() == 1 and home.config(), call.text())

    def the_last_one():
        away = Server()
        address = away.address
        away.stop()
        stops.remove(away.stop)
        home = Home()
        home.connected((address, "everything", KEY))
        home.write("watchbill/state/%s.json" % INSTANCE, {"observed": {}, "servers": {address: {"id": IDENT, "seq": 3}}})
        for kept in ("status/a.json", "marks/a.end.json", "edits/a", "edits/a.old", "asked/workstation__", "state/old-box.json", "health/old-box.json", "hints/repository-old.json",
                     "marks/watchbill-tmp-1", "root"):
            home.write("watchbill/" + kept, "{}")
        home.write("bin/watchbill", "x")
        home.write("watchbill/status/notes.txt", "mine")
        outside = os.path.join(home.top, "outside")
        os.makedirs(outside)
        for name in ("a.json", "b.json"):
            open(os.path.join(outside, name), "w").close()
        os.symlink(os.path.join(outside, "a.json"), home.path("watchbill", "marks", "b.json"))
        os.rmdir(home.path("watchbill", "state")) if not os.listdir(home.path("watchbill", "state")) else None
        os.mkdir(home.path("watchbill", "status", "folder.json"))
        code, out = home.run("disconnect", address)
        check("a server that is away cannot be told", code == 0 and UNTOLD in out and "is removed" in out and not home.config(), out)
        left = sorted(os.path.relpath(os.path.join(folder, name), home.path("watchbill"))
                      for folder, folders, files in os.walk(home.path("watchbill")) for name in files + folders)
        check("what was kept goes, and no link, no other file and no folder with something in it", left ==
              ["marks", "marks/b.json", "root", "status", "status/folder.json", "status/notes.txt"], left)
        check("nothing is reached through a link", sorted(os.listdir(outside)) == ["a.json", "b.json"])
        check("the launcher stays", os.path.isfile(home.path("bin", "watchbill")))
        os.rmdir(home.path("watchbill", "status", "folder.json"))
        os.makedirs(home.path("watchbill", "state"), exist_ok=True)
        shutil.rmtree(home.path("watchbill", "marks"))
        os.symlink(outside, home.path("watchbill", "marks"))
        code, out = home.run("disconnect")
        check("a folder that is a link is left alone", code == 0 and sorted(os.listdir(outside)) == ["a.json", "b.json"], out)

    def refusals():
        server, home = Server(), Home()
        code, out = home.run("connect", server.address)
        check("no terminal: refused", code == 1 and out.strip() == IN_A_TERMINAL + "\nNothing was saved." and not server.got and not home.config(), out)
        master, slave = pty.openpty()
        done = subprocess.run([sys.executable, "-I", home.script, "connect", server.address], env=home.env, stdin=slave, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, timeout=20)
        check("nor with the output elsewhere", done.returncode == 1 and done.stdout.decode().strip() == IN_A_TERMINAL + "\nNothing was saved.", done.stdout)
        os.close(master)
        os.close(slave)
        for words in (("connect", server.address, KEY), ("connect", KEY), ("connect", server.address + "/" + KEY), ("disconnect", KEY),
                      ("status", KEY), (KEY,)):
            done = subprocess.run([sys.executable, "-I", home.script, *words], env=home.env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, timeout=20)
            out = done.stdout.decode()
            check("a key on the line: revoke it, and it is not repeated", done.returncode == 1 and "revoke it" in out and "shell's history" in out and KEY not in out, out)
        code, out = home.run("connect", "watch.example.com")
        check("no address of a server", code == 1 and "no address of a server" in out and "Nothing was saved." in out, out)
        code, out = home.run("connect", "HTTP://HomeServer:8080/watchbill/")
        check("a path after host and port", code == 1 and "Leave out what follows the host and the port: http://homeserver:8080" in out
              and "Nothing was saved." in out, out)
        code, out = home.run("connect", server.address, "x")
        check("two words after connect", "Nothing was saved." in out, out)
        call = Call(home, "connect", "http://8.8.8.8")
        check("http to a public address", call.done() == 1 and "use https" in call.text() and "Nothing was saved." in call.text() and "Type 1" not in call.text(), call.text())
        code, out = home.run("connect")
        check("no address at all", code == 1 and "watchbill connect <address>" in out, out)
        code, out = home.run("conect", "x")
        check("another word: what there is", code == 1 and "watchbill connect <address>" in out and "conect" not in out, out)
        servers = [(Server().address, "work", KEY) for _ in range(3)]
        home.connected(*servers)
        call = Call(home, "connect", server.address)
        check("a fourth server: which three there are", call.done() == 1 and "Nothing was saved." in call.text() and "%s disconnect <address>" % home.path("bin", "watchbill") in call.text() and all(one[0] in call.text() for one in servers) and "Type 1" not in call.text(), call.text())
        home.write("watchbill.json", '{"servers": [{"address": "https://a.example.com", "key": "%s"' % KEY)
        call = Call(home, "connect", server.address)
        check("a configuration that cannot be read is not written over", call.done() == 1 and "cannot be read" in call.text()
              and KEY[:8] not in call.text() and os.path.getsize(home.path("watchbill.json")) > 40, call.text())

    def keys():
        server, home = Server(), Home()
        home.connected(("https://other.example.com", "work", KEY2))
        call = Call(home, "connect", server.address)
        check("a key with a space inside asks again", call.answer("1", "two words") and call.sees("not shown): ", 2) and call.hidden(), call.text())
        call.type(KEY2 + "\n")
        check("the key of another server is not sent", call.sees("not shown): ", 3) and "That is the key of https://other.example.com" in call.text()
              and "disconnect https://other.example.com" in call.text() and "has moved" in call.text()
              and call.hidden() and not server.got, call.text())
        call.type("\n")
        check("three times at most", call.done() == 1 and "Nothing was saved." in call.text() and list(home.config()) == ["https://other.example.com"]
              and not server.got and call.echoes(), call.text())

    def stopped():
        server, home = Server(), Home()
        for name, stop in (("Ctrl+C", lambda call: call.type("\x03")), ("Ctrl+D", lambda call: call.type("\x04")),
                           ("SIGTERM", lambda call: os.kill(call.child.pid, signal.SIGTERM)), ("SIGHUP", lambda call: os.kill(call.child.pid, signal.SIGHUP))):
            call = Call(home, "connect", server.address)
            call.sees("Type 1 or 2: ")
            call.type("1\n")
            check("%s: at the key" % name, call.sees("not shown): ") and call.hidden(), call.text())
            call.type("\x1a")  # Ctrl+Z, which would give the shell a terminal that echoes
            time.sleep(0.1 * slower())  # the terminal hands it on in its own time: after the stop it would pause a program that is done
            stop(call)
            check("%s at the key: no traceback, nothing saved" % name, call.done() == 1 and "Nothing was saved." in call.text()
                  and "Traceback" not in call.text() and not home.config(), call.text())
            check("%s: the terminal is as it was" % name, call.echoes())

    def http_away_from_home():
        home = Home()
        call = Call(home, "connect", "http://192.168.255.254:9")
        check("http to another machine: it asks", call.sees("Connect all the same? [y/N] ") and UNENCRYPTED in call.text(), call.text())
        call.type("\n")
        check("no is the default", call.done() == 1 and "Type 1 or 2" not in call.text() and not home.config(), call.text())
        call = Call(home, "connect", "http://192.168.255.254:9")
        call.sees("[y/N] ")
        call.type("y\n")
        check("after yes the next question", call.sees("Type 1 or 2: "), call.text())
        call.type("\x03")
        check("Ctrl+C there too", call.done() == 1 and "Traceback" not in call.text(), call.text())

    def servers_that_do_not_take_it():
        big = b'{"error": "\\u001b[2J' + b"x" * (1 << 20) + b'"}'
        cases = (("a wrong key", Server(lambda body: (401, {"error": "\x1b[31mSECRET-WORDS"}, {})), "The server does not take this key"),
                 ("another program", Server(start=lambda: (404, b"\x1b[2JSECRET-WORDS", {})), "Something else answers at this address"),
                 ("a megabyte", Server(start=lambda: (200, big, {})), "Something else answers at this address"),
                 ("a redirect", Server(start=lambda: (302, b"", {"Location": "http://127.0.0.1:9/"})), "redirects elsewhere"),
                 ("a version that does not fit", Server(start=lambda: (200, {"versions": [99]}, {})), "needs an update"),
                 ("a megabyte to the key", Server(lambda body: (200, big, {})), "Something else answers at this address"),
                 ("a server that is away", None, "The server cannot be reached"))
        home = Home()
        for name, server, words in cases:
            call = Call(home, "connect", server.address if server else "http://127.0.0.1:9")
            check("%s: a sentence, and nothing saved" % name, call.answer() and call.done() == 1 and words in call.text() and "Nothing was saved." in call.text()
                  and not home.config() and "SECRET-WORDS" not in call.text() and "\x1b" not in call.text() and len(call.text()) < 1000, call.text()[:600])
        certificate = "https://127.0.0.1:%d" % Server().httpd.server_address[1]
        call = Call(home, "connect", certificate)
        check("no TLS there: a sentence", call.answer() and call.done() == 1 and "secure connection" in call.text() and not home.config(), call.text())

    def two_at_once():
        """Both are held at the server until both are there."""
        for name, before, kept in (("both stand there", 0, 2), ("with room for one, the other says why not", 2, 3)):
            barrier = threading.Barrier(2)

            def held(body, barrier=barrier):
                barrier.wait(8)
                return 200, {"ok": True, "projects": []}, {}

            home = Home(**{"connect.SECONDS": 8})
            old = [("https://%d.example.com" % i, "work", KEY2) for i in range(before)]
            if old:
                home.connected(*old)
            servers = [Server(held), Server(held)]
            calls = [Call(home, "connect", server.address) for server in servers]
            answered = [call.answer("2") for call in calls]
            codes = [call.done() for call in calls]
            config = home.config()
            check("two connect at once: %s" % name, all(answered) and len(config) == kept and all(one[0] in config for one in old)
                  and sorted(codes) == ([0, 0] if kept - before == 2 else [0, 1]), (codes, list(config), [call.text() for call in calls]))
            if before:
                check("and that is the three", any("Three servers are connected already" in call.text() for call in calls))

    def status_words():
        home = Home()
        code, out = home.run("status")
        check("status with no server", code == 0 and "No server is connected" in out and not os.path.exists(home.path("watchbill")), out)
        own, team = "https://home.example.com", "https://watch.example.com"
        home.connected((own, "everything", KEY), (team, "work", KEY2))
        code, out = home.run("status")
        check("status with no reporter", code == 0 and "Has not answered yet" in out and "The reporter does not run. It has not run yet. It starts with your next session." in out, out)
        home.write("watchbill/state/%s.json" % INSTANCE, {"observed": {"copies": {"/specs": {"project": {"id": "p1", "name": "Orchard\x1b[2J"}},
                                                                         "/more": {"project": {"id": "p2", "name": "Lantern"}}}}})
        home.write("watchbill/health/%s.json" % INSTANCE, {"at": time.time() - 500, "ended": "KeyError at watchbill.py:12", "sessions": 7, "servers": {
            own: {"ok_at": 1700000000.0, "error": "The server cannot be reached", "status": {"p1": "pending"}},
            team: {"ok_at": time.time(), "error": None, "refused": "projects[0].id", "status": {"p1": "pending", "p2": "removed", "p3": "member"}}}})
        code, out = home.run("status")
        check("a report that was held back", "One report was not sent, because something in it was wrong. Please report this." in out, out)
        check("why a server is not reported to, and when it last answered", "Not reporting: The server cannot be reached. Last answered on " in out, out)
        check("the projects that wait or were removed, of the team's alone", out.count("waits for an admin") == 1 and "Orchard[2J: waits" in out
              and "Lantern: an admin removed you" in out and "\x1b" not in out, out)
        check("no name of an exception or a file", "The reporter has an error of its own" in out and "KeyError" not in out and ".py" not in out, out)
        home.write("watchbill/health/%s.json" % INSTANCE, {"at": 1, "stopped": {"at": 2, "why": "An older reporter does not leave"}})
        check("why it could not begin", "The reporter does not run. An older reporter does not leave. It starts" in home.run("status")[1])

        # the reporter lives, and what it wrote down of itself is old: a disk that is full or cannot be written
        holds = subprocess.Popen([sys.executable, "-I", "-c", HOLDS, os.path.join(HERE, "watchbill_store.py")], env=home.env, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        try:
            check("its lock is held", holds.stdout.readline() == b"True\n")
            long_ago = time.time() - 86400 * 3
            for name, health, words in (("three days old", {"at": long_ago, "version": "1.0.0", "sessions": 7, "servers": {own: {"ok_at": long_ago - 9, "error": None}}},
                                         "The reporter runs, but it last wrote something down on 20"), ("not there", None, "The reporter runs, but it has written nothing down yet")):
                if health:
                    home.write("watchbill/health/%s.json" % INSTANCE, health)
                else:
                    os.unlink(home.path("watchbill", "health", INSTANCE + ".json"))
                code, out = home.run("status")
                check("the health file is %s: status does not take it for the truth" % name, code == 0 and words in out and "may not be true" in out and "disk" in out
                      and "Has not answered yet" not in out and "Not known whether it answers" in out and "7 sessions" not in out, out)
        finally:
            holds.communicate()
        code, out = home.run("status", env=dict(home.env, AI_CONTAINER_NAME="lantern-ai-container"))
        check("a container without a machine name: what to set and where", "AI_MACHINE_NAME" in out and "sandbox.local.env" in out, out)
        code, out = home.run("status", env=dict(home.env, AI_CONTAINER_NAME="lantern-ai-container", AI_MACHINE_NAME="homeserver"))
        check("no such line with one", "AI_MACHINE_NAME" not in out, out)

    def launcher():
        server, home = Server(), Home()
        os.makedirs(home.path())
        own = os.path.join(home.plugin, "scripts", "watchbill_connect.py")
        start = os.path.join(os.path.dirname(HERE), "hooks", "watchbill-start.sh")

        def hook(plugin):
            done = subprocess.run([BASH, start], env=dict(home.env, CLAUDE_PLUGIN_ROOT=plugin), input=b"{}", stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, timeout=20)
            return done.returncode, done.stdout

        old_bash = subprocess.run([BASH, "-c", '[ "${BASH_VERSINFO[0]}" -ge 5 ]']).returncode != 0
        check("with neither server nor launcher the hook does nothing", hook(home.plugin) == (0, b"") and os.listdir(home.path()) == [], os.listdir(home.path()))
        code, out = home.run("setup", script=own)
        path = home.path("bin", "watchbill")
        check("setup writes the launcher and the root, and says what to type", code == 0 and os.stat(path).st_mode & 0o777 == 0o700
              and home.run("status")[1] and open(home.path("watchbill", "root")).read() == home.plugin + "\n"
              and "%s connect <address>" % path in out and "no link" in out and "not on your PATH" in out, out)
        check("and connects nothing", not os.path.exists(home.path("watchbill.json")) and not server.got)

        def launched(*words):
            done = subprocess.run([path, *words], env=home.env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=20)
            return done.returncode, done.stdout.decode()

        AGAIN = "Start a Claude Code session once, then try again.\n"
        AWAY = AGAIN + ("Shipwright's plugin is not there any more. To take Watchbill away for good, delete ~/.claude/dev-workflows/watchbill.json and the folder"
                        " watchbill beside it, and revoke the key on the server's page Keys.\n")
        check("the launcher runs the command, and the next step is as it can be typed", launched("status") == (0, "No server is connected. Connect one:\n    %s connect <address>\n" % path), launched("status"))
        newer = home.plug("2.0.0")
        os.rename(home.plugin, home.plugin + "-gone")
        check("the plugin's folder is gone: for an update, and for good", launched("status") == (1, AWAY), launched("status"))
        if not old_bash:
            check("after an update the hook writes the root, and starts nothing", hook(newer) == (0, b"") and launched("status")[0] == 0 and not home.pids()
                  and open(home.path("watchbill", "root")).read() == newer + "\n", launched("status"))
        os.unlink(home.path("watchbill", "root"))
        check("without a root no session has started yet", launched("status") == (1, AGAIN), launched("status"))
        home.plugin, own = newer, os.path.join(newer, "scripts", "watchbill_connect.py")
        home.script = os.path.join(newer, "scripts", "watchbill.py")

        local = os.path.join(home.user, ".local", "bin")
        link_ = os.path.join(local, "watchbill")
        env = dict(home.env, PATH=local + os.pathsep + home.env["PATH"])
        code, out = home.run("link", script=own, env=env)
        check("link makes it, and the word is enough then", code == 0 and os.readlink(link_) == path and "    watchbill connect <address>" in out, out)
        check("and again", home.run("link", script=own, env=env)[0] == 0)
        check("with the link first on the PATH, the verbs say the word", "    watchbill connect <address>" in home.run("status", env=env)[1])
        first = os.path.join(home.top, "first")
        os.makedirs(first)
        shutil.copy(shutil.which("true"), os.path.join(first, "watchbill"))
        other = dict(env, PATH=first + os.pathsep + env["PATH"])
        for words, script in ((("status",), None), (("link",), own), (("setup",), own), (("help",), None)):
            out = home.run(*words, script=script, env=other)[1]
            check("another program of the name comes first: %s names the path" % words[0], "%s connect <address>" % path in out, out)
        os.unlink(link_)
        with open(link_, "w") as fh:
            fh.write("something of the person's")
        for verb in ("setup", "link"):
            code, out = home.run(verb, script=own, env=env)
            check("%s: something else at the link's place stays, and is named" % verb, "~/.local/bin/watchbill is something else" in out
                  and open(link_).read() == "something of the person's" and "%s connect" % path in out, out)
        shutil.move(home.path("bin"), home.path("bin.kept"))
        home.write("bin", "a file in the way")
        code, out = home.run("setup", script=own, env=env)
        check("setup with something in the way: a sentence", code == 1 and "could not be set up" in out and "Traceback" not in out, out)
        os.unlink(home.path("bin"))
        shutil.move(home.path("bin.kept"), home.path("bin"))
        with open(os.path.join(os.path.dirname(HERE), "commands", "watchbill.md"), encoding="utf-8") as fh:
            command = fh.read()
        check("the command: the question promises the name only with the folder on the PATH", "is not on your PATH, so `watchbill` cannot be typed by its name" in command)
        check("the command: the person puts the address in", "the person puts the server's address" in command)
        with open(path, "w") as fh:
            fh.write("#!/bin/sh\necho mine\n")
        code, out = home.run("setup", script=own, env=env)
        check("nor is another launcher replaced", code == 1 and "something else" in out and "mine" in open(path).read(), out)

    def pasted():
        """A paste of the command's answer and more: nothing of the rest is left for the shell."""
        home = Home()
        master, slave = pty.openpty()
        code = Call.CTTY.replace("os.execv(sys.executable, [sys.executable, '-I', *sys.argv[1:]])",
                                 "import subprocess; subprocess.run([sys.executable, '-I', *sys.argv[1:]]); "
                                 "import select; print('LEFT', bool(select.select([0], [], [], 0.3)[0]), flush=True)")
        child = subprocess.Popen([sys.executable, "-I", "-c", code, home.script, "connect", "http://192.168.255.254:9"], env=home.env, stdin=slave,
                                 stdout=slave, stderr=slave, start_new_session=True)
        stops.append(lambda: child.poll() is None and child.kill())
        out = b""
        end = time.monotonic() + 8
        while b"LEFT" not in out or not out.endswith(b"\n"):
            if time.monotonic() >= end:
                break
            if select.select([master], [], [], 0.05)[0]:
                before, out = out, out + os.read(master, 4096)
                if b"[y/N] " in out and b"[y/N] " not in before:
                    os.write(master, b"n\n" + KEY.encode() + b"\n")
        child.wait(5)
        os.close(master)
        os.close(slave)
        check("what was pasted beyond an answer is thrown away", b"LEFT False" in out, out.replace(KEY.encode(), b"KEY"))

    def pastes():
        """The key is pasted again, in two lines, or much too large: none of it is shown or sent."""
        def slow():
            time.sleep(1)
            return 200, {"versions": [1]}, {}

        server, home = Server(start=slow), Home()
        call = Call(home, "connect", server.address)
        check("it says that it tries the key", call.answer() and call.sees("Trying the key\u2026"), call.text())
        shown = call.echoes()
        call.type(KEY + "\n")
        check("while the server is slow the terminal stays hidden", not shown and call.done(15) == 0 and KEY not in call.text() and call.echoes(), call.text())
        for name, end in (("with its line end", "\n"), ("without one", "")):
            home.connected()
            os.unlink(home.path("watchbill.json"))
            server = Server()
            call = Call(home, "connect", server.address)
            call.answer("1", "FIRSTHALF")
            time.sleep(0.2)
            call.type("SECONDHALF" + end)
            check("a paste with a line break and a pause, %s: no key, and no half of it is sent" % name, call.sees("more than one line")
                  and call.sees("not shown): ", 2) and call.hidden() and not server.got and "HALF" not in call.text(), call.text())
            call.type("\x03")
            check("and stopped there", call.done() == 1 and call.echoes())
        server = Server()
        call = Call(home, "connect", server.address)
        call.sees("Type 1 or 2: ")
        call.type("1\n")
        call.sees("not shown): ")
        call.hidden()
        poured = call.pour("PASTEDLINE-abcdefghijklmnopqrstuvwxyz\n" * 2700)
        check("100 KB in many lines: no key, nothing shown, nothing sent", poured and call.sees("not shown): ", 2, 12) and "more than one line" in call.text()
              and "PASTEDLINE" not in call.text() and not server.got, (poured, call.text()[:400]))
        call.type("\x03")
        check("and stopped there", call.done() == 1 and "PASTEDLINE" not in call.text() and call.echoes(), call.text()[:400])

    def says_what_it_has_seen():
        server, home = Server(), Home()
        with open(os.path.join(home.bin, "claude"), "w") as fh:
            fh.write("#!/bin/sh\necho '[]'\n")
        call = Call(home, "connect", server.address)
        check("no session", call.answer() and call.done(15) == 0 and "Connected. No session runs here yet." in call.text(), call.text())
        for seconds in 1, 4, 12:  # a loaded machine can take longer than a second to start the reporter
            server, home = Server(), Home(**{"connect.ADOPT_SECONDS": seconds})
            with open(os.path.join(home.bin, "claude"), "w") as fh:
                fh.write("#!/bin/sh\nexit 1\n")
            call = Call(home, "connect", server.address)
            said = call.answer() and call.done(30) == 0 and "Connected. Your sessions do not stand there yet. %s status says more." % home.path("bin", "watchbill") in call.text()
            if said:
                break
        check("a reporter runs and no report comes", said, call.text())
        server, home = Server(), Home(**{"connect.ADOPT_SECONDS": 1})
        os.makedirs(home.path())
        mark = hashlib.sha256(os.fsencode(os.path.realpath(home.path()))).hexdigest()[:8]
        os.symlink("/dev/null", "/tmp/watchbill-%d-%s-%s.lock" % (os.getuid(), mark, INSTANCE))  # no reporter can have it
        call = Call(home, "connect", server.address)
        check("none runs", call.answer() and call.done(15) == 0 and "Connected. The reporter starts with your next session." in call.text(), call.text())

    def while_the_reporter_leaves():
        release = threading.Event()

        def holds(body):
            if "bye" in body["reporter"] and body["reporter"]["seq"] > 1:
                release.wait(8)
            return 200, {"ok": True, "projects": []}, {}

        old, new, home = Server(holds), Server(), Home(**{"PART_SECONDS": 8, "BYE_SECONDS": 8})
        home.connected((old.address, "everything", KEY))
        home.run("run")
        check("a reporter runs", until(lambda: old.got), old.got)
        pid = home.pids()
        os.unlink(home.path("watchbill.json"))
        check("it says its last goodbye", until(old.byes), old.got)
        call = Call(home, "connect", new.address)
        asked = call.answer("1", KEY2)
        until(lambda: new.got)
        time.sleep(0.3)
        release.set()
        check("connect while it leaves: the new server gets the sessions", asked and call.done(15) == 0 and "Connected. 1 session stands there now." in call.text()
              and until(lambda: [body for body, _ in new.got if body["sessions"]]), (call.text(), new.got))
        check("from the same reporter", home.pids() == pid, (pid, home.pids()))

    def goodbyes_of_a_running_reporter():
        def refuses(body):
            if "bye" in body["reporter"] and body["reporter"]["seq"] > 1:
                return 500, {}, {}
            return 200, {"ok": True, "projects": []}, {}

        hang = threading.Event()

        def hangs(body):
            if "bye" in body["reporter"] and body["reporter"]["seq"] > 1:
                hang.wait(20)
            return 200, {"ok": True, "projects": []}, {}

        first, second, home = Server(refuses), Server(refuses), Home(**{"connect.TOLD_SECONDS": 6})
        home.connected((first.address, "everything", KEY), (second.address, "everything", KEY2))
        home.run("run")
        until(lambda: first.got and second.got)
        time.sleep(0.3)
        code, out = home.run("disconnect", first.address)
        check("a running reporter that could not tell it: the same sentence", code == 0 and "Telling the server\u2026" in out and UNTOLD in out, out)
        code, out = home.run("disconnect", second.address)
        check("so for the last one", code == 0 and UNTOLD in out and "is removed" in out and out.index(UNTOLD) < out.index("is removed"), out)
        server, home = Server(hangs), Home(**{"connect.TOLD_SECONDS": 20, "connect.GONE_SECONDS": 20, "PART_SECONDS": 20})
        home.connected((server.address, "everything", KEY))
        home.run("run")
        until(lambda: server.got)
        time.sleep(0.3)
        call = Call(home, "disconnect", server.address)
        check("it says that it tells", call.sees("Telling the server\u2026"), call.text())
        until(server.byes)
        began = time.monotonic()
        call.type("\x03")
        check("Ctrl+C ends the wait of 20 seconds, not the removal", call.done(18) == 0 and time.monotonic() - began < 15 and "not known whether the server was told" in call.text()
              and not home.config() and not os.path.exists(home.path("watchbill", "state")) and "Traceback" not in call.text(), call.text())
        hang.set()

    def linked_configuration():
        server, home = Server(), Home()
        target = os.path.join(home.top, "dotfiles.json")
        home.connected(("https://a.example.com", "work", KEY), ("https://b.example.com", "work", KEY2))
        os.rename(home.path("watchbill.json"), target)
        os.symlink(target, home.path("watchbill.json"))
        number = os.stat(target).st_ino
        call = Call(home, "connect", server.address)
        check("a link: refused before the key is asked for", call.done() == 1 and "watchbill.json is a link. Your key would land where it leads. Put a plain file there,"
              " or remove the link." in call.text() and "Type 1" not in call.text() and "Nothing was saved." in call.text(), call.text())
        code, out = home.run("disconnect", "https://a.example.com")

        def held():
            with open(target) as fh:
                return fh.read()

        check("disconnect changes the file it leads to, in place", code == 0 and KEY not in held() and KEY2 in held() and os.stat(target).st_ino == number
              and os.path.islink(home.path("watchbill.json")) and list(home.config()) == ["https://b.example.com"] and target in out, (out, held()))
        code, out = home.run("disconnect", "https://b.example.com")
        check("and with the last one the key is gone from it, and the link with it", code == 0 and KEY2 not in held() and os.stat(target).st_ino == number
              and not os.path.lexists(home.path("watchbill.json")) and target in out, (out, held()))

    def small_words():
        # a signal between the words of a wait and the wait itself, in a process of its own
        code = ("import importlib.util, os, signal, sys\nspec = importlib.util.spec_from_file_location('c', sys.argv[1]); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)\n"
                "c._deaf(); os.kill(os.getpid(), signal.SIGINT)\nc._announce('words')\nprint(c._until_stopped(lambda: 'waited'))\n"
                "c._announce('words'); os.kill(os.getpid(), signal.SIGINT)\nprint(c._until_stopped(lambda: 'waited'))\nprint(c._until_stopped(lambda: 'waited'))\n")
        said = subprocess.run([sys.executable, "-I", "-c", code, os.path.abspath(__file__)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=20).stdout.decode().split("\n")
        check("a signal from before the words changes nothing, one after them ends the wait that comes, and no later one",
              said[:5] == ["words", "('waited', False)", "words", "(None, True)", "('waited', False)"], said)
        # a signal ends the wait for a line also where it came right before it: it is heard by a pipe, and not by the read alone
        typed, woken = os.pipe(), os.pipe()
        for end in woken:
            os.set_blocking(end, False)
        _woken[:], got = woken, []
        os.write(woken[1], b"\x01")
        reads = threading.Thread(target=lambda: got.append(_read_line(typed[0])), daemon=True)
        reads.start()
        check("a signal wakes who waits for a line", until(lambda: not select.select([woken[0]], [], [], 0)[0]) and not got)
        os.write(typed[1], b"a line\n")
        reads.join(5)
        check("and the line comes all the same", got == [b"a line\n"], got)
        del _woken[:]
        server, home = Server(), Home()
        call = Call(home, "connect", server.address)
        call.sees("Type 1 or 2: ")
        call.type("wbk_typed_where_it_shows\n")
        check("a key at another question: revoke it", call.sees("It stands on the screen now") and "revoke" in call.text() and call.sees("Type 1 or 2: ", 2), call.text())
        call.type("\x03")
        call.done()
        other = "https://other.example.com"
        home.connected((other, "work", KEY2), ("https://b.example.com", "work", KEY))
        home.write("watchbill/state/lantern.json", {"servers": {other: {"id": IDENT, "seq": 4}}})
        fd = os.open(home.path(), os.O_RDONLY)
        fcntl.flock(fd, fcntl.LOCK_EX)  # a home on which the folder cannot be locked
        try:
            code, out = home.run("disconnect", "https://b.example.com")
            check("the folder HOME is not what is locked", code == 0 and "Disconnected" in out, out)
        except subprocess.TimeoutExpired as error:
            check("the folder HOME is not what is locked", False, error)
        finally:
            os.close(fd)
        check("no word of containers without their state", "Containers" not in out, out)
        home.connected((other, "work", KEY2))
        code, out = home.run("disconnect", other)
        told = "Containers and other Claude folders that are not running were not told: their sessions stand there as \"No signal\" and go after 3 days."
        check("a container that does not run was not told", told in out, out)
        check("which folder was emptied", "What Watchbill kept in %s is removed." % home.path("watchbill") in out, out)
        home.connected((other, "work", KEY2))
        home.write("watchbill/state/host-0123abcd.json", {"servers": {other: {"id": IDENT, "seq": 4}}})
        out = home.run("disconnect", other)[1]
        check("nor was another Claude folder's reporter", told in out, out)

    def other_savers():
        """Somebody who knows nothing of the lock, as in a container that shares the home, writes what it had read before."""
        OTHER, KEPT_ONE = "https://other.example.com", "https://kept.example.com"

        def beside(home, when, writes, times):
            """Writes `writes` over the configuration each time `when(config)` holds, `times` times at most."""
            stop, done = threading.Event(), []

            def run():
                while not stop.wait(0.01) and len(done) < times:
                    try:
                        if when(home.config()):
                            home.write("new.json", {"servers": [{"address": a, "key": k, "receives": "work"} for a, k in writes]})
                            os.replace(home.path("new.json"), home.path("watchbill.json"))
                            done.append(1)
                    except (OSError, ValueError, KeyError):
                        pass

            thread = threading.Thread(target=run, daemon=True)
            thread.start()
            return stop, done

        server, home = Server(), Home()
        home.connected((KEPT_ONE, "work", KEY2))
        stop, done = beside(home, lambda config: server.address in config, [(KEPT_ONE, KEY2), (OTHER, KEY2)], 1)
        call = Call(home, "connect", server.address)
        answered, code = call.answer(), call.done(20)
        stop.set()
        check("connect, a save that is lost: it says so, and saves nothing again", answered and code == 1 and len(done) == 1
              and set(home.config()) == {KEPT_ONE, OTHER} and "Your server is not saved: the servers on this machine were changed at the same moment. Look with %s status,"
              " and connect again if you still want to." % home.path("bin", "watchbill") in call.text() and "Connected" not in call.text(), (home.config(), call.text()))

        server, home = Server(), Home()
        home.connected((server.address, "work", KEY), (KEPT_ONE, "work", KEY2))
        stop, done = beside(home, lambda config: server.address not in config, [(server.address, KEY), (KEPT_ONE, KEY2), (OTHER, KEY2)], 1)
        code, out = home.run("disconnect", server.address)
        stop.set()
        check("disconnect, a removal that is lost: it says so, and does nothing else", code == 1 and len(done) == 1 and set(home.config()) == {server.address, KEPT_ONE, OTHER}
              and "The server is still connected: the servers on this machine were changed at the same moment. Run this again." in out
              and "Disconnected" not in out and not server.got, (home.config(), out))

        server, home = Server(), Home(**{"connect.SETTLE_SECONDS": 3})
        home.connected((KEPT_ONE, "work", KEY2))
        call = Call(home, "connect", server.address)
        answered = call.answer()
        saved = until(lambda: server.address in home.config())
        times = dict(json.loads(home.env["WATCHBILL_TEST_TIMES"]), **{"connect.SETTLE_SECONDS": 0.1})
        code, out = home.run("disconnect", server.address, env=dict(home.env, WATCHBILL_TEST_TIMES=json.dumps(times)))
        check("disconnect while connect looks at its save: the server is gone, and the key with it", answered and saved and code == 0 and call.done(20) == 1
              and list(home.config()) == [KEPT_ONE] and KEY not in open(home.path("watchbill.json")).read() and "Your server is not saved" in call.text(), (out, home.config(), call.text()))

    def what_connect_may_say():
        def takes_the_empty_one(body):
            if body["sessions"]:
                return 400, {"error": "x", "field": "sessions[0]"}, {}
            return 200, {"ok": True, "projects": []}, {}

        for seconds in 3, 9:  # a loaded machine can take longer to a first report with sessions
            server, home = Server(takes_the_empty_one), Home(**{"connect.ADOPT_SECONDS": seconds})
            call = Call(home, "connect", server.address)
            waited = call.answer() and call.done(30) == 0
            if [1 for body, _ in server.got if body["sessions"]]:
                break
        check("a server that refuses the sessions: no number of them", waited and "there now" not in call.text()
              and "Connected. Your sessions do not stand there yet." in call.text() and [1 for body, _ in server.got if body["sessions"]], (call.text(), len(server.got)))
        server, home = Server(), Home(**{"connect.ADOPT_SECONDS": 3})
        with open(os.path.join(home.bin, "claude"), "w") as fh:
            fh.write("#!/bin/sh\nexit 1\n")
        call = Call(home, "connect", server.address)
        check("connected, and it waits", call.answer() and call.sees("Waiting for the first report"), call.text())
        os.unlink(home.path("watchbill.json"))
        check("taken off meanwhile: it says so in place of its last sentence", call.done(20) == 1 and "Your server is not saved" in call.text()
              and "Connected." not in call.text() and "starts with" not in call.text(), call.text())

    def connected_while_disconnect_waits():
        def refuses_late(body):
            if "bye" in body["reporter"] and body["reporter"]["seq"] > 1:
                time.sleep(1.5)
                return 500, {}, {}
            return 200, {"ok": True, "projects": []}, {}

        server, new = Server(refuses_late), Server()
        home = Home(**{"connect.GONE_SECONDS": 30, "connect.TOLD_SECONDS": 4, "PART_SECONDS": 3})
        home.connected((server.address, "everything", KEY))
        home.run("run")
        until(lambda: server.got)
        time.sleep(0.3)
        call = Call(home, "disconnect", server.address)
        check("it waits for the reporter", call.sees("Telling the server") and until(server.byes), call.text())
        home.connected((new.address, "everything", KEY2))
        began = time.monotonic()
        code = call.done(20)
        check("a server connected meanwhile ends the wait: nothing is removed, and the server was not told", code == 0 and time.monotonic() - began < 8
              and UNTOLD in call.text() and "is removed" not in call.text() and "has not ended" not in call.text() and os.path.isdir(home.path("watchbill", "state")), call.text())

    def a_cold_start():
        """With the real times, and a first reading of the list that is half a second slower than the others: ten of them."""
        def one(took):
            server, home = Server(), Home()
            home.env["WATCHBILL_TEST_TIMES"] = "{}"
            claude = os.path.join(home.bin, "claude")
            with open(claude) as fh:
                listed = fh.read().partition("\n")[2]
            with open(claude, "w") as fh:
                fh.write('#!/bin/sh\n[ -f "$HOME/read" ] || { : > "$HOME/read"; sleep 0.5; }\n' + listed)
            call = Call(home, "connect", server.address)
            answered = call.answer()
            began = time.monotonic()
            code = call.done(25)
            took.append((answered and code == 0 and "Connected. 1 session stands there now." in call.text(), round(time.monotonic() - began, 1)))

        for many in 10, 4, 2:
            took, slow = [], slower()
            threads = [threading.Thread(target=one, args=(took,), daemon=True) for _ in range(many)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(40)
            slow = max(slow, slower())
            # on a machine at rest, which the ten homes of this case slow down themselves, all have to do it at the first try;
            # on a loaded one before connect waits no longer
            well = len(took) == many and all(ok and (seconds < 13 or slow > 2) for ok, seconds in took)
            if well or slow <= 2:
                break
        check("a slow first reading: the sessions are named within 13 seconds, ten times out of ten", well, (slow, took))

    def sees_the_sessions():
        """connect's wait, on health files of its own making. Alone: it stands in for parts of the store."""
        server = {"address": "https://home.example.com", "key": KEY, "receives": "everything"}

        class Bill:
            def start(self):
                pass

        def says(sessions, coming, taken):
            now = time.time() + 1
            health = {"at": now, "ended": None, "sessions": sessions, "coming": coming,
                      "servers": {server["address"]: {"receives": "everything", "ok_at": now, "error": None, "taken": taken, "taken_at": now}}}
            real = store.load, store.holder, globals()["ADOPT_SECONDS"]
            store.load, store.holder, globals()["ADOPT_SECONDS"] = (lambda *_: health), (lambda *_: {"version": "1"}), 0.2
            try:
                return _adopted(Bill(), server, now - 1)
            finally:
                store.load, store.holder, globals()["ADOPT_SECONDS"] = real

        check("a report with all that is seen", says(3, 0, 3) == "Connected. 3 sessions stand there now.", says(3, 0, 3))
        check("with fewer: no answer yet", says(3, 0, 2) is None and says(3, 0, 0) is None and says(3, 0, None) is None)
        check("none that is seen", says(0, 0, 0) == "Connected. No session runs here yet.")
        check("one that is still held back is not none", says(0, 1, 0) is None, says(0, 1, 0))
        check("more than a report holds", says(250, 0, 200) == "Connected. 200 sessions stand there now.", says(250, 0, 200))

    def puts_back():
        """An error while the echo is off."""
        master, slave = pty.openpty()
        real = _read_line

        def fails(fd):
            raise KeyError("x")

        globals()["_read_line"] = fails
        try:
            with open(os.devnull, "w") as null, contextlib.redirect_stdout(null), _terminal(slave):
                ask_hidden("", slave)
        except KeyError:
            check("the terminal is as it was after an error", termios.tcgetattr(slave)[3] & termios.ECHO)
        finally:
            globals()["_read_line"] = real
            signal.signal(signal.SIGTSTP, signal.SIG_DFL)
            os.close(master)
            os.close(slave)
        master, slave = pty.openpty()
        real = termios.tcsetattr
        termios.tcsetattr = lambda *_: None  # a terminal that does not take the change
        said = None
        try:
            with open(os.devnull, "w") as null, contextlib.redirect_stdout(null):
                os.write(master, b"typed\n")
                ask_hidden("", slave)
        except _Stop as stop:
            said = stop.words
        finally:
            termios.tcsetattr = real
            os.close(master)
            os.close(slave)
        check("nothing is read where the echo cannot be switched off", said == IN_A_TERMINAL, said)

    def case(run):
        try:
            run()
        except BaseException:
            check("%s came to its end" % run.__name__, False, traceback.format_exc()[-1500:])

    try:
        case(puts_back)  # alone: it stands in for a function of this module
        case(sees_the_sessions)
        cases = (connects, with_a_running_reporter, without_a_reporter, the_last_one, refusals, keys, stopped, http_away_from_home,
                 servers_that_do_not_take_it, two_at_once, status_words, launcher, pasted,
                 pastes, says_what_it_has_seen, while_the_reporter_leaves, goodbyes_of_a_running_reporter, linked_configuration, small_words, other_savers,
                 what_connect_may_say, connected_while_disconnect_waits, a_cold_start)
        threads = [threading.Thread(target=case, args=(one,), daemon=True) for one in cases]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(150)
        check("every case is over", not any(thread.is_alive() for thread in threads))
        found = []
        for folder, _, files in os.walk(temp):
            for name in files:
                path = os.path.join(folder, name)
                if name != "watchbill.json" and os.path.isfile(path) and not os.path.islink(path):
                    with open(path, "rb") as fh:
                        data = fh.read()
                    if KEY.encode() in data or KEY2.encode() in data:
                        found.append(path)
        check("the keys are in no file but the configuration", not found, found)
        check("nor in any output", outputs and not [text for text in outputs if KEY in text or KEY2 in text])
        listed = [one for one in arguments if "\n" in one]  # what ps gave; the words that the cases type on purpose are beside it
        check("nor in an argument of a process that stays", not [1 for one in listed for line in one.splitlines() if "--here" in line and "wbk_" in line])
    finally:
        ends = [threading.Thread(target=case, args=(home.clean,), daemon=True) for home in homes]  # side by side: there are many
        for thread in ends:
            thread.start()
        for thread in ends:
            thread.join(30)
        for stop in stops:
            stop()
        os.environ.update(before)
        shutil.rmtree(temp, ignore_errors=True)
    for line in failed:
        print("FAIL " + line[:2000])
    print("watchbill_connect.py: %d checks, %d failed" % (ran[0], len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(_own_main(sys.argv[1:]))
