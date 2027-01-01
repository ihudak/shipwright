#!/usr/bin/env python3
"""watchbill_store.py — every file the Watchbill reporter keeps: the servers it reports to, its state, marks, snapshots
and health, and the lock that keeps one reporter running per instance.

  watchbill_store.py --selftest

The reporter's other scripts load it by path. HOME, ~/.claude/dev-workflows, is worked out at each call and never moves
with CLAUDE_CONFIG_DIR; a self-test sets WATCHBILL_TEST_HOME, which stands for that folder itself.

  HOME/watchbill.json                 {"servers": [{"address", "key", "receives"}]}; there only while a server is connected
  HOME/watchbill/<kind>/<name>.json   kind: state, health, marks or status
  /tmp/watchbill-<uid>-<instance>.lock    flock-ed by the running reporter; holds its version and process id
  /tmp/watchbill-<uid>-<instance>.leave   a request to that reporter to end, ignored after a minute

A file is written beside its target and moved over it: 0600, in a folder of 0700, and nothing of the old file is kept. A
write that fails raises OSError and leaves the old file. A read of a file that is missing or damaged gives None, or no
server, and never raises. The locks stand in /tmp whatever TMPDIR says, since a hook and a shell can have different ones,
and a container's /tmp is its own. No message holds a key.

--selftest exits 0 when every case passes and 1 otherwise. Python standard library only, 3.9 on, Linux and macOS.
"""

from __future__ import annotations

import fcntl
import hashlib
import importlib.util
import json
import os
import re
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

KINDS = ("state", "health", "marks", "status")
RECEIVES = ("everything", "work")
MOST_SERVERS = 3
NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,199}")
ADDRESS_RE = re.compile(r"https?://[^/\s\x00-\x1f\x7f][^\s\x00-\x1f\x7f]*")
KEY_RE = re.compile(r"[!-~]+")  # it goes into an HTTP header
LEAVE_SECONDS = 60
LOCKS = "/tmp"
TEMP = "watchbill-tmp-"  # how a file that is being written is named
ROOT = "/"  # where the marker files of a container are looked for; the self-test moves it


# ==== where things stand ====

def home():
    """HOME. Also read as the module's attribute HOME."""
    return os.environ.get("WATCHBILL_TEST_HOME") or os.path.join(os.path.expanduser("~"), ".claude", "dev-workflows")


def __getattr__(name):
    if name == "HOME":
        return home()
    raise AttributeError(name)


def _config():
    return os.path.join(home(), "watchbill.json")


def _named(name):
    """name, where it can stand in a file's name; ValueError where not."""
    if not isinstance(name, str) or not NAME_RE.fullmatch(name) or ".." in name:
        raise ValueError("not a name for a file: %r" % (name,))
    return name


def _path(kind, name):
    if kind not in KINDS:
        raise ValueError("not a kind of file: %r" % (kind,))
    return os.path.join(home(), "watchbill", kind, _named(name) + ".json")


# ==== reading and writing ====

def _read(path):
    """The JSON object the file holds, or None: missing, damaged, and no regular file alike."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)  # a pipe in its place is not waited for
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                return None
            with open(fd, "rb", closefd=False) as fh:
                value = json.loads(fh.read().decode("utf-8"))
        finally:
            os.close(fd)
    except (OSError, ValueError, RecursionError):
        return None
    return value if isinstance(value, dict) else None


def _folder(path):
    """The folder, there and 0700."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        os.mkdir(path, 0o700)
    except FileExistsError:
        pass
    os.chmod(path, 0o700)


def _write(path, text, sync=False):
    """A new file of 0600 beside path, moved over it; where that fails, path is as it was and OSError is raised."""
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=TEMP)
    try:
        with open(fd, "w", encoding="utf-8") as fh:
            os.fchmod(fd, 0o600)
            fh.write(text)
            if sync:
                fh.flush()
                os.fsync(fd)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


# ==== the servers ====

def _server(entry):
    """The entry as it is kept, or None where it is damaged."""
    if not isinstance(entry, dict):
        return None
    address, key, receives = entry.get("address"), entry.get("key"), entry.get("receives")
    if not isinstance(address, str) or not isinstance(key, str) or receives not in RECEIVES:
        return None
    address = address.rstrip("/")
    if not ADDRESS_RE.fullmatch(address) or not KEY_RE.fullmatch(key):
        return None
    return {"address": address, "key": key, "receives": receives}


def connected():
    """Whether a server is connected: the same test the hooks make, [ -f watchbill.json ]."""
    return os.path.isfile(_config())


def servers():
    held = (_read(_config()) or {}).get("servers")
    found = {}
    for entry in held if isinstance(held, list) else []:
        server = _server(entry)
        if server:
            found.setdefault(server["address"], server)
    return list(found.values())[:MOST_SERVERS]


def save_servers(servers):
    """Writes the servers; with none, removes the file, so that nothing runs where no server is connected."""
    if not isinstance(servers, list) or len(servers) > MOST_SERVERS:
        raise ValueError("servers are a list of at most %d" % MOST_SERVERS)
    kept = [_server(entry) for entry in servers]
    if None in kept:
        raise ValueError("server %d needs an http or https address, a key, and receives: %s" % (kept.index(None) + 1, " or ".join(RECEIVES)))
    if len({server["address"] for server in kept}) != len(kept):
        raise ValueError("two servers have one address")
    if not kept:
        try:
            os.unlink(_config())
        except FileNotFoundError:
            pass
        return
    _folder(home())
    _write(_config(), json.dumps({"servers": kept}) + "\n", sync=True)


# ==== this instance, and its files ====

def _in_container():
    """As the status line tells a container."""
    return bool(os.environ.get("AI_CONTAINER_NAME") or os.environ.get("DEV_CONTAINER_MODE")
                or os.path.exists(os.path.join(ROOT, ".dockerenv")) or os.path.exists(os.path.join(ROOT, "run", ".containerenv")))


def _clean(name):
    return re.sub(r"\.{2,}", ".", re.sub(r"[^A-Za-z0-9._-]+", "-", name)).lstrip("._-")[:64]


def instance():
    """The name one reporter runs under: "host" or the container's, plus a part for a CLAUDE_CONFIG_DIR of its own."""
    name = "host"
    if _in_container():
        given = os.environ.get("AI_CONTAINER_NAME", "")
        if given.endswith("-ai-container"):
            given = given[:-len("-ai-container")]
        name = _clean(given) or _clean(socket.gethostname()) or "container"
    config = os.environ.get("CLAUDE_CONFIG_DIR")
    if config:
        name += "-" + hashlib.sha256(os.fsencode(os.path.normpath(config))).hexdigest()[:8]
    return name


def load(kind, name):
    return _read(_path(kind, name))


def save(kind, name, value):
    path = _path(kind, name)
    if not isinstance(value, dict):
        raise ValueError("a file holds a dict")
    text = json.dumps(value, allow_nan=False)  # ASCII, so a lone surrogate from a session's name is kept
    folder = os.path.dirname(path)
    for level in (os.path.dirname(folder), folder):
        _folder(level)
    _write(path, text)


def drop(kind, name):
    try:
        os.unlink(_path(kind, name))
    except FileNotFoundError:
        pass


def _listed(kind):
    """The kind's folder and the names in it; none where it is not there."""
    if kind not in KINDS:
        raise ValueError("not a kind of file: %r" % (kind,))
    folder = os.path.join(home(), "watchbill", kind)
    try:
        return folder, os.listdir(folder)
    except (FileNotFoundError, NotADirectoryError):
        return folder, []


def _loadable(file):
    """The name load takes for the file, or None."""
    name = file[:-len(".json")]
    return name if file.endswith(".json") and NAME_RE.fullmatch(name) and ".." not in name else None


def _file(path):
    """lstat of a regular file, or None: gone, a folder, a link."""
    try:
        held = os.lstat(path)
    except FileNotFoundError:
        return None
    return held if stat.S_ISREG(held.st_mode) else None


def names(kind):
    folder, files = _listed(kind)
    return sorted(name for file in files for name in [_loadable(file)] if name and _file(os.path.join(folder, file)))


def prune(kind, before):
    """Removes the kind's files written before then, what a broken-off save left among them, and says how many."""
    folder, files = _listed(kind)
    removed = 0
    for file in files:
        if not (_loadable(file) or file.startswith(TEMP)):
            continue
        path = os.path.join(folder, file)
        held = _file(path)
        if held and held.st_mtime < before:
            try:
                os.unlink(path)
                removed += 1
            except FileNotFoundError:
                pass
    return removed


# ==== one reporter per instance ====

def _at(instance, end):
    return os.path.join(LOCKS, "watchbill-%d-%s.%s" % (os.getuid(), _named(instance), end))


def _own(path, flags):
    """A descriptor of the file at path, or None: none there, a link, no regular file, not this user's, or with a second name."""
    try:
        fd = os.open(path, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    except OSError:
        return None
    held = os.fstat(fd)
    if stat.S_ISREG(held.st_mode) and held.st_uid == os.getuid() and held.st_nlink == 1:
        return fd
    os.close(fd)
    return None


def _json_of(fd):
    try:
        value = json.loads(os.pread(fd, 4096, 0).decode("utf-8"))
    except (OSError, ValueError, RecursionError):
        return None
    return value if isinstance(value, dict) else None


def _flock(fd, how, tries=1):
    for left in range(tries, 0, -1):
        try:
            fcntl.flock(fd, how | fcntl.LOCK_NB)
            return True
        except OSError:
            if left > 1:
                time.sleep(0.02)
    return False


class Lock:
    """The lock of one instance's reporter. The process holds it until release() or its end, however it ends."""

    def __init__(self, instance):
        self.path, self.leave = _at(instance, "lock"), _at(instance, "leave")
        self.fd = None

    def take(self, version):
        """True where this process holds the lock now. False where another does, or the path cannot be trusted."""
        fd = self.fd
        if fd is None:
            fd = _own(self.path, os.O_RDWR | os.O_CREAT)
            if fd is None:
                return False
            # tried again: holder() holds the lock for a moment while it looks
            if not _flock(fd, fcntl.LOCK_EX, tries=5):
                os.close(fd)
                return False
            self.fd = fd
            self._forget_request()  # it was for the holder before
        try:
            os.fchmod(fd, 0o600)
            os.ftruncate(fd, 0)
            os.pwrite(fd, json.dumps({"version": version, "pid": os.getpid()}).encode("ascii"), 0)
        except OSError:
            pass  # the lock is held all the same; status has no version to show
        return True

    def asked_to_leave(self, now=None):
        fd = _own(self.leave, os.O_RDONLY)
        if fd is None:
            return False
        try:
            at = (_json_of(fd) or {}).get("at")
        finally:
            os.close(fd)
        now = time.time() if now is None else now
        return isinstance(at, (int, float)) and now - LEAVE_SECONDS <= at <= now + LEAVE_SECONDS  # no sum with at: it can be too large

    def release(self):
        if self.fd is None:
            return
        self._forget_request()
        os.close(self.fd)
        self.fd = None

    def _forget_request(self):
        try:
            os.unlink(self.leave)
        except OSError:
            pass


def holder(instance):
    """{"version", "pid"} of the running reporter, or None where nobody holds the lock."""
    fd = _own(_at(instance, "lock"), os.O_RDONLY)
    if fd is None:
        return None
    try:
        if _flock(fd, fcntl.LOCK_SH):
            return None  # closing it lets go
        value = _json_of(fd) or {}
    finally:
        os.close(fd)
    version, pid = value.get("version"), value.get("pid")
    return {"version": version, "pid": pid} if isinstance(version, str) and isinstance(pid, int) else None


def ask_to_leave(instance, version, now=None):
    """Asks the instance's reporter to end, for the one of the given version. OSError where it cannot be written."""
    path = _at(instance, "leave")
    _write(path, json.dumps({"version": version, "at": time.time() if now is None else now}))


# ==== selftest ====

CHILD = """
import importlib.util, sys
spec = importlib.util.spec_from_file_location("store", sys.argv[1])
store = importlib.util.module_from_spec(spec)
spec.loader.exec_module(store)
print(store.Lock(sys.argv[2]).take("1.0.0"), flush=True)
sys.stdin.read()
"""


def selftest():
    global ROOT
    failed, ran = [], [0]
    here = os.path.abspath(__file__)

    def check(name, ok, said=""):
        ran[0] += 1
        if not ok:
            failed.append("%s: %r" % (name, said))

    def raises(name, kind, call):
        try:
            got = call()
        except kind as e:
            check(name, True)
            return str(e)
        except Exception as e:
            check(name, False, e)
            return ""
        check(name, False, got)
        return ""

    def mode(path):
        return stat.S_IMODE(os.lstat(path).st_mode)

    def put(path, data):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(data)

    def read(path):
        with open(path, "rb") as fh:
            return fh.read()

    envs = ("WATCHBILL_TEST_HOME", "AI_CONTAINER_NAME", "DEV_CONTAINER_MODE", "CLAUDE_CONFIG_DIR", "HOME")
    before = {k: os.environ.pop(k, None) for k in envs}
    root, mask = ROOT, os.umask(0o022)
    mine = "selftest-%d" % os.getpid()
    locks, children = [], []

    def lock_path(name, end="lock"):
        return "/tmp/watchbill-%d-%s.%s" % (os.getuid(), name, end)

    def lock(suffix):
        """An instance of this run's own, whose files are removed at the end."""
        locks.append(mine + suffix)
        return locks[-1]

    def child(name):
        p = subprocess.Popen([sys.executable, "-I", "-c", CHILD, here, name], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        children.append(p)
        return p, p.stdout.readline().strip()

    try:
        with tempfile.TemporaryDirectory(prefix="watchbill-store-") as tmp:
            # where HOME is
            os.environ["HOME"] = os.path.join(tmp, "user")
            check("HOME is under the user's home", home() == os.path.join(tmp, "user", ".claude", "dev-workflows"), home())
            os.environ["CLAUDE_CONFIG_DIR"] = os.path.join(tmp, "config")
            check("HOME does not move with CLAUDE_CONFIG_DIR", home() == os.path.join(tmp, "user", ".claude", "dev-workflows"), home())
            del os.environ["CLAUDE_CONFIG_DIR"]
            where = os.environ["WATCHBILL_TEST_HOME"] = os.path.join(tmp, "dev-workflows")
            spec = importlib.util.spec_from_file_location("watchbill_store", here)
            loaded = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(loaded)
            check("a self-test moves HOME", home() == where and loaded.HOME == where, home())

            # the servers
            config = os.path.join(where, "watchbill.json")
            check("nothing is connected at first", not connected() and servers() == [] and not os.path.exists(where))
            one = {"address": "https://one.example/", "key": "k-secret-1", "receives": "everything"}
            two = {"address": "http://127.0.0.1:8080/watchbill//", "key": "k2", "receives": "work"}
            three = {"address": "https://three.example", "key": "k3", "receives": "work"}
            os.makedirs(where, mode=0o755)
            os.umask(0o277)
            save_servers([one, two])
            os.umask(0o022)
            check("a saved config is 0600 in a 0700 folder", mode(config) == 0o600 and mode(where) == 0o700, (mode(config), mode(where)))
            check("an address is kept without a slash at its end",
                  [s["address"] for s in servers()] == ["https://one.example", "http://127.0.0.1:8080/watchbill"], servers())
            check("key and receives are kept", [(s["key"], s["receives"]) for s in servers()] == [("k-secret-1", "everything"), ("k2", "work")])
            check("and connected", connected())
            os.chmod(config, 0o644)
            held = os.open(config, os.O_RDONLY)  # keeps the old inode from being used again
            old = os.fstat(held).st_ino
            save_servers([one])
            check("a second save is a whole new file, 0600", os.stat(config).st_ino != old and mode(config) == 0o600 and len(servers()) == 1)
            os.close(held)
            save_servers([one, two, three])
            check("three servers are kept", len(servers()) == 3)
            kept = read(config)
            four = dict(three, address="https://four.example")
            for name, given in (("a fourth server", [one, two, three, four]), ("two with one address", [one, dict(two, address="https://one.example")]),
                                ("no list", one), ("an entry that is no dict", ["x"]), ("no key", [dict(one, key="")]), ("a key with a line break", [dict(one, key="k-secret-1\nx")]),
                                ("another receives", [dict(one, receives="all")]), ("an address of another scheme", [dict(one, address="file:///etc")]),
                                ("an address with no host", [dict(one, address="https:///")]), ("an address with a space", [dict(one, address="https://a b")])):
                said = raises(name + " raises ValueError", ValueError, lambda: save_servers(given))
                check(name + ": no key in the message", "k-secret" not in said, said)
            check("and nothing of it is saved", read(config) == kept)
            good = json.dumps(one)
            for name, data in (("half a file", b'{"servers": [{"addr'), ("no JSON", b"\xff\x00"), ("a list", b"[1]"), ("servers that are no list", b'{"servers": 3}'),
                               ("a deep nest", b"[" * 200000)):
                put(config, data)
                check(name + " holds no server", servers() == [], servers())
            put(config, ('{"servers": [3, {"address": 1}, {"address": "https://x.example", "key": 5, "receives": "work"}, %s, %s, '
                         '{"address": "https://y.example", "key": "k", "receives": []}]}' % (good, good)).encode())
            check("a damaged entry is skipped, and a second of one address", [s["address"] for s in servers()] == ["https://one.example"], servers())
            put(config, json.dumps({"servers": [dict(one, address="https://%d.example" % i) for i in range(5)]}).encode())
            check("no more than three are given", len(servers()) == 3)
            os.remove(config)
            os.mkdir(config)
            check("a folder in the config's place is no config", not connected() and servers() == [])
            os.rmdir(config)
            save_servers([one])
            save_servers([])
            check("no server left: no config file", not connected() and not os.path.exists(config))
            save_servers([])
            check("and saving none again is fine", not connected())

            # state, marks, snapshots, health
            for kind in ("state", "health", "marks", "status"):
                value = {"id": "a", "seq": 3, "name": "Zo\u00eb \udcff\n"}
                save(kind, "abc-1.end", value)
                path = os.path.join(where, "watchbill", kind, "abc-1.end.json")
                check(kind + " is saved and loaded", load(kind, "abc-1.end") == value and os.path.isfile(path), load(kind, "abc-1.end"))
                check(kind + " is 0600 in 0700 folders", [mode(path), mode(os.path.dirname(path)), mode(os.path.dirname(os.path.dirname(path)))] == [0o600, 0o700, 0o700])
                drop(kind, "abc-1.end")
                check(kind + " is dropped, twice over", drop(kind, "abc-1.end") is None and load(kind, "abc-1.end") is None and not os.path.exists(path))
            path = os.path.join(where, "watchbill", "state", "host.json")
            for name, data in (("half a file", b'{"id": "x", "se'), ("an empty file", b""), ("no text", b"\xff\xfe{"), ("a list", b"[1]"),
                               ("a deep nest", b'{"a":' * 100000)):
                put(path, data)
                check(name + " loads as None", load("state", "host") is None)
            os.remove(path)
            os.mkdir(path)
            check("a folder loads as None", load("state", "host") is None)
            os.rmdir(path)
            for name in ("", "a/b", "..", "a..b", "../x", "a\n", "a\nb", ".a", "-a", "a b", "a" * 201, None, 3):
                for what, call in (("load", lambda: load("state", name)), ("save", lambda: save("state", name, {})), ("drop", lambda: drop("state", name))):
                    raises("%s refuses the name %r" % (what, name), ValueError, call)
            check("a name of 200 characters is taken", save("state", "a" * 200, {}) is None and load("state", "a" * 200) == {})
            for kind in ("logs", "", "..", None):
                raises("the kind %r is refused" % (kind,), ValueError, lambda: load(kind, "a"))
            raises("a value that is no dict is refused", ValueError, lambda: save("state", "a", [1]))

            # listing and clearing a kind
            os.environ["WATCHBILL_TEST_HOME"] = os.path.join(tmp, "empty-home")
            check("where the folder is not there", names("marks") == [] and prune("marks", 1e12) == 0 and not os.path.exists(home()))
            os.environ["WATCHBILL_TEST_HOME"] = where
            folder = os.path.join(where, "watchbill", "marks")
            for name in ("b.end", "a.end", "a.failure", "new"):
                save("marks", name, {"at": 1})
            others = ["note.txt", ".hidden.json", "a..b.json", "-x.json", "a b.json", ".json", "x" * 201 + ".json"]
            for name in others:
                put(os.path.join(folder, name), b"{}")
            put(os.path.join(folder, "watchbill-tmp-old"), b"{")
            put(os.path.join(folder, "watchbill-tmp-new"), b"{")
            os.mkdir(os.path.join(folder, "dir.json"))
            os.symlink(os.path.join(folder, "a.end.json"), os.path.join(folder, "link.json"))
            check("names are what load takes, sorted, and no folder or link", names("marks") == ["a.end", "a.failure", "b.end", "new"], names("marks"))
            for name in os.listdir(folder):
                if name not in ("new.json", "watchbill-tmp-new"):
                    os.utime(os.path.join(folder, name), (500, 500), follow_symlinks=False)
            os.utime(os.path.join(folder, "new.json"), (1000, 1000))
            os.utime(os.path.join(folder, "watchbill-tmp-new"), (1000, 1000))
            check("nothing written before then: nothing goes", prune("marks", 500) == 0 and len(names("marks")) == 4)
            got = prune("marks", 1000)
            check("older files and left-over temporaries go, and are counted", got == 4 and names("marks") == ["new"], (got, names("marks")))
            check("the rest is left", sorted(os.listdir(folder)) == sorted(others + ["new.json", "watchbill-tmp-new", "dir.json", "link.json"]), os.listdir(folder))
            for what, call in (("names", lambda: names("logs")), ("prune", lambda: prune("..", 1))):
                raises(what + " refuses another kind", ValueError, call)
            save("marks", "gone", {})
            for lost in ("lstat", "unlink"):
                save("marks", "gone", {})
                real = getattr(os, lost)

                def vanishing(path, *a, **k):
                    if str(path).endswith("gone.json"):
                        raise FileNotFoundError(2, "gone")
                    return real(path, *a, **k)

                setattr(os, lost, vanishing)
                try:
                    got = prune("marks", 1e12)
                except OSError as e:
                    got = e
                finally:
                    setattr(os, lost, real)
                check("a file gone at %s is passed over and not counted" % lost, isinstance(got, int) and os.path.exists(os.path.join(folder, "gone.json")), got)
                check("and the others go all the same, " + lost, "new" not in names("marks"), names("marks"))
                save("marks", "new", {})

            # a write that fails
            save("state", "full", {"seq": 1})
            folder = os.path.join(where, "watchbill", "state")
            listed, replace = sorted(os.listdir(folder)), os.replace

            def full(*_):
                raise OSError(28, "No space left on device")

            os.replace = full
            try:
                raises("a full disk raises OSError", OSError, lambda: save("state", "full", {"seq": 2}))
            finally:
                os.replace = replace
            check("and the old file stays, with nothing beside it", load("state", "full") == {"seq": 1} and sorted(os.listdir(folder)) == listed, os.listdir(folder))
            os.environ["WATCHBILL_TEST_HOME"] = os.path.join(tmp, "a-file")
            put(os.path.join(tmp, "a-file"), b"")
            raises("a folder that cannot be made raises OSError", OSError, lambda: save("state", "a", {}))
            raises("for the config too", OSError, lambda: save_servers([one]))
            os.environ["WATCHBILL_TEST_HOME"] = where

            # the instance
            ROOT = os.path.join(tmp, "root")
            os.makedirs(os.path.join(ROOT, "run"))
            check("no container is host", instance() == "host", instance())
            os.environ["AI_CONTAINER_NAME"] = "webshop-48213-ai-container"
            check("an AI container goes by its name", instance() == "webshop-48213", instance())
            os.environ["AI_CONTAINER_NAME"] = "../a b\n" + "x" * 300
            check("a name of any shape makes a name to save by", NAME_RE.fullmatch(instance()) and ".." not in instance() and len(instance()) <= 100, instance())
            del os.environ["AI_CONTAINER_NAME"]
            hostname = socket.gethostname
            socket.gethostname = lambda: "box.example"
            try:
                os.environ["DEV_CONTAINER_MODE"] = "open"
                check("DEV_CONTAINER_MODE makes a container, named by its host name", instance() == "box.example", instance())
                del os.environ["DEV_CONTAINER_MODE"]
                for marker in (".dockerenv", os.path.join("run", ".containerenv")):
                    put(os.path.join(ROOT, marker), b"")
                    check(marker + " makes a container", instance() == "box.example", instance())
                    os.remove(os.path.join(ROOT, marker))
            finally:
                socket.gethostname = hostname
            os.environ["CLAUDE_CONFIG_DIR"] = "/x/one"
            first = instance()
            os.environ["CLAUDE_CONFIG_DIR"] = "/x/one/"
            same = instance()
            os.environ["CLAUDE_CONFIG_DIR"] = "/x/two"
            second = instance()
            check("each CLAUDE_CONFIG_DIR is its own instance", re.fullmatch(r"host-[0-9a-f]{8}", first) and re.fullmatch(r"host-[0-9a-f]{8}", second) and first != second, (first, second))
            check("a slash at its end makes no other one", same == first, (first, same))
            del os.environ["CLAUDE_CONFIG_DIR"]

            # the lock
            name = lock("-a")
            check("no lock file: nobody holds it", holder(name) is None and not os.path.exists(lock_path(name)))
            own = Lock(name)
            tmpdir = os.environ.get("TMPDIR")
            os.environ["TMPDIR"] = tmp
            check("the lock is taken", own.take("1.2.3") is True)
            os.environ.pop("TMPDIR")
            if tmpdir is not None:
                os.environ["TMPDIR"] = tmpdir
            check("in /tmp whatever TMPDIR says, 0600", mode(lock_path(name)) == 0o600)
            check("its holder is told", holder(name) == {"version": "1.2.3", "pid": os.getpid()}, holder(name))
            check("taking it again is fine", own.take("1.2.3") is True)
            check("another may not have it", Lock(name).take("2") is False)
            _, got = child(name)
            check("nor another process", got == b"False", got)
            own.release()
            own.release()
            check("released: nobody holds it", holder(name) is None)
            first, got = child(name)
            check("another process takes it", got == b"True" and holder(name) == {"version": "1.0.0", "pid": first.pid}, (got, holder(name)))
            check("a second take is False", own.take("1.2.3") is False)
            first.kill()
            first.wait()
            check("and True after the holder is killed", own.take("1.2.3") is True)
            own.release()

            # a glance at the holder, made while the lock is being taken
            glance = os.open(lock_path(name), os.O_RDONLY)
            fcntl.flock(glance, fcntl.LOCK_SH)
            timer = threading.Timer(0.02, os.close, (glance,))
            timer.start()
            check("a look at the holder does not cost the take", own.take("1") is True)
            timer.join()

            # the request to leave
            now = 1000000.0
            check("nobody asked", own.asked_to_leave(now) is False)
            ask_to_leave(name, "2.0.0", now)
            check("asked", own.asked_to_leave(now + 1) is True and own.asked_to_leave(now + 59) is True)
            check("the request is 0600", mode(lock_path(name, "leave")) == 0o600)
            check("a request older than a minute is ignored", own.asked_to_leave(now + 61) is False)
            own.release()
            check("the holder removes it as it goes", not os.path.exists(lock_path(name, "leave")))
            ask_to_leave(name, "2.0.0", now)
            check("one who does not hold the lock takes no request away", Lock(name).release() is None and os.path.exists(lock_path(name, "leave")))
            check("a request left over goes when the lock is taken", own.take("2.0.0") is True and own.asked_to_leave(now) is False)
            ask_to_leave(name, "3.0.0")
            check("the time is now where none is given", own.asked_to_leave() is True)
            for data in (b"", b"{", b"[]", b'{"at": "x"}', b'{"at": NaN}', b'{"at": 1%s}' % (b"0" * 400)):
                put(lock_path(name, "leave"), data)
                check("a damaged request is ignored, %r" % data, own.asked_to_leave(now) is False)
            os.remove(lock_path(name, "leave"))
            put(os.path.join(tmp, "request"), json.dumps({"version": "9", "at": now}).encode())
            os.symlink(os.path.join(tmp, "request"), lock_path(name, "leave"))
            check("a request that is a link is ignored", own.asked_to_leave(now) is False)
            own.release()

            # a lock path somebody prepared
            name = lock("-link")
            target = os.path.join(tmp, "target")
            put(target, b"untouched")
            os.symlink(target, lock_path(name))
            check("a link is refused", Lock(name).take("1") is False and holder(name) is None and read(target) == b"untouched", read(target))
            os.remove(lock_path(name))
            os.link(target, lock_path(name))
            if os.stat(target).st_nlink == 2:
                check("a second name of another file is refused", Lock(name).take("1") is False and read(target) == b"untouched")
            os.remove(lock_path(name))
            os.mkfifo(lock_path(name))
            check("a pipe is refused, without waiting", Lock(name).take("1") is False and holder(name) is None)
            os.remove(lock_path(name))
            put(lock_path(name), b"theirs")
            fstat = os.fstat

            def theirs(fd):
                s = list(fstat(fd))
                s[4] += 1
                return os.stat_result(s)

            os.fstat = theirs
            try:
                got = Lock(name).take("1")
            finally:
                os.fstat = fstat
            check("another's file is refused, and left alone", got is False and read(lock_path(name)) == b"theirs", got)
            for bad in ("", "a/b", "..", None):
                raises("no lock under the name %r" % (bad,), ValueError, lambda: Lock(bad))
                raises("no request under the name %r" % (bad,), ValueError, lambda: ask_to_leave(bad, "1"))
    finally:
        for p in children:
            if p.poll() is None:
                p.kill()
                p.wait()
        for name in locks:
            for end in ("lock", "leave"):
                try:
                    os.remove(lock_path(name, end))
                except OSError:
                    pass
        ROOT = root
        os.umask(mask)
        for k, v in before.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v

    for line in failed:
        print("FAIL " + line)
    print("watchbill_store selftest: %d/%d passed" % (ran[0] - len(failed), ran[0]))
    return 1 if failed else 0


def main(argv):
    if argv != ["--selftest"]:
        print("usage: watchbill_store.py --selftest", file=sys.stderr)
        return 2
    return selftest()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
