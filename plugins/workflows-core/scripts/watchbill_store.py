#!/usr/bin/env python3
"""watchbill_store.py — every file the Watchbill reporter keeps or reads from the hooks: the servers it reports to, its
state, marks, snapshots, notes of changes and health, and the lock that keeps one reporter running per instance.

  watchbill_store.py --selftest

The reporter's other scripts load it by path. HOME, ~/.claude/dev-workflows, is worked out at each call and never moves
with CLAUDE_CONFIG_DIR; a self-test sets WATCHBILL_TEST_HOME, which stands for that folder itself.

  HOME/watchbill.json                 {"servers": [{"address", "key", "receives"}]}; there only while a server is connected
  HOME/watchbill/<kind>/<name>.json   kind: state, health, marks, status or hints (of a repository without a name, when a
                                      person was told last and whether they want to be, which watchbill_project.py writes)
  HOME/watchbill/edits/<session>      a line for each change of a file, which a hook writes (hooks/watchbill-mark.sh), and
                                      <session>.old the thousand lines before. lines() reads on where it stopped last
  HOME/watchbill/root                 one line, the plugin's folder, which the SessionStart hook writes
  HOME/watchbill/asked/<name>         when the status line last started the reporter, for one machine and config folder
  /tmp/watchbill-<uid>-<home8>-<instance>.lock    flock-ed by the running reporter; one line, its version and process id
  /tmp/watchbill-<uid>-<home8>-<instance>.leave   a request to that reporter to end, ignored after a minute

<uid> is the user's number and <home8> the first 8 hex digits of the SHA-256 of the real path of HOME, the path's bytes
with nothing after them; <instance> is what instance() gives. So two homes never share a lock. lock_path(instance) gives
the first of the two.

A file is written beside its target and moved over it: 0600, in a folder of 0700, and nothing of the old file is kept. A
write that fails raises OSError and leaves the old file. A read of a file that is missing or damaged gives None, or no
server, and never raises. The locks stand in /tmp whatever TMPDIR says, since a hook and a shell can have different ones,
and a container's /tmp is its own. No message holds a key.

The lock is its process's until release() or the process's end. A program it starts by exec does not get it; a child made
by a bare fork does, and keeps it after its parent has ended, so the reporter forks no child that stays. A lock file that
is removed or replaced under its holder lets a second reporter in: the holder asks still_held() each round.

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

KINDS = ("state", "health", "marks", "status", "hints")
LINES = ("edits",)  # kinds whose files hold lines and not JSON; only hooks write them
OLD = ".old"        # the ending of the older half of such a file
MOST_READ = 4 << 20  # bytes of one in one go; a hook lets it grow to a quarter of that
RECEIVES = ("everything", "work")
MOST_SERVERS = 3
NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,199}")
# printable ASCII alone; no user or password (@ before the path), no query and no fragment
ADDRESS_RE = re.compile(r"([Hh][Tt][Tt][Pp][Ss]?)://([A-Za-z0-9._%\[\]-][A-Za-z0-9._%\[\]:-]*)(/[!-\"$->@-\[\]-~]*)?")
KEY_RE = re.compile(r"[!-~]+")  # it goes into an HTTP header
LEAVE_SECONDS = 60
TEMP_SECONDS = 60  # a file being written for longer than this was left behind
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

def address_form(address):
    """The one form in which a server's address is kept and compared: scheme and host in lower case, no slash at the end.
    None for what is no address of a server."""
    parts = ADDRESS_RE.fullmatch(address.rstrip("/")) if isinstance(address, str) else None
    if not parts:
        return None
    scheme, host, path = parts.groups()
    return scheme.lower() + "://" + host.lower() + (path or "")


def _server(entry):
    """The entry as it is kept, or None where it is damaged."""
    if not isinstance(entry, dict):
        return None
    address, key, receives = address_form(entry.get("address")), entry.get("key"), entry.get("receives")
    if address is None or not isinstance(key, str) or not KEY_RE.fullmatch(key) or receives not in RECEIVES:
        return None
    return {"address": address, "key": key, "receives": receives}


def connected():
    """Whether a server is connected: the same test the hooks make, [ -f watchbill.json ]."""
    return os.path.isfile(_config())


def _sweep(before=None):
    """Removes what a broken-off save_servers left in HOME, which holds keys: written before then, or all of it."""
    try:
        files = os.listdir(home())
    except OSError:
        return
    for file in files:
        path = os.path.join(home(), file)
        held = _file(path) if file.startswith(TEMP) else None
        if held and (before is None or held.st_mtime < before):
            try:
                os.unlink(path)
            except OSError:
                pass


def _left_over(now):
    return (time.time() if now is None else now) - TEMP_SECONDS


def servers(now=None):
    _sweep(_left_over(now))
    held = (_read(_config()) or {}).get("servers")
    found = {}
    for entry in held if isinstance(held, list) else []:
        server = _server(entry)
        if server:
            found.setdefault(server["address"], server)
    return list(found.values())[:MOST_SERVERS]


def save_servers(servers, now=None):
    """Writes the servers; with none, removes the file, so that nothing runs where no server is connected."""
    if not isinstance(servers, list) or len(servers) > MOST_SERVERS:
        raise ValueError("servers are a list of at most %d" % MOST_SERVERS)
    kept = [_server(entry) for entry in servers]
    if None in kept:
        raise ValueError("server %d needs an http or https address, a key, and receives: %s" % (kept.index(None) + 1, " or ".join(RECEIVES)))
    if len({server["address"] for server in kept}) != len(kept):
        raise ValueError("two servers have one address")
    _sweep(_left_over(now) if kept else None)
    if not kept:
        try:
            os.unlink(_config())
        except FileNotFoundError:
            pass
        return
    _folder(home())
    _write(_config(), json.dumps({"servers": kept}) + "\n", sync=True)


# ==== this instance, and its files ====

def container_name():
    """AI_CONTAINER_NAME without the ending AI-Containers give it, or ""."""
    name = os.environ.get("AI_CONTAINER_NAME", "")
    return name[:-len("-ai-container")] if name.endswith("-ai-container") else name


def in_container():
    """As the status line tells a container."""
    return bool(os.environ.get("AI_CONTAINER_NAME") or os.environ.get("DEV_CONTAINER_MODE")
                or os.path.exists(os.path.join(ROOT, ".dockerenv")) or os.path.exists(os.path.join(ROOT, "run", ".containerenv")))


def _digest(text):
    return hashlib.sha256(os.fsencode(text)).hexdigest()[:8]


def _clean(name):
    return re.sub(r"\.{2,}", ".", re.sub(r"[^A-Za-z0-9._-]+", "-", name)).lstrip("._-")[:64]


def claude_folder(env):
    """The real path of Claude Code's own folder for a process with these variables: the one that CLAUDE_CONFIG_DIR names,
    else .claude in HOME. None where that depends on where the process stands, or neither is there."""
    folder = env.get("CLAUDE_CONFIG_DIR") or os.path.join(env.get("HOME") or "", ".claude")
    return os.path.realpath(folder) if os.path.isabs(folder) else None


def account_file():
    """Where Claude Code keeps who is signed in, for a session with this process's variables: in the folder that
    CLAUDE_CONFIG_DIR names, else beside .claude in HOME."""
    config = os.environ.get("CLAUDE_CONFIG_DIR")
    folder = claude_folder({"CLAUDE_CONFIG_DIR": os.path.abspath(config)}) if config else os.path.expanduser("~")
    return os.path.join(folder, ".claude.json")


def instance():
    """The name one reporter runs under: "host" or the container's, plus a part for a CLAUDE_CONFIG_DIR of its own."""
    name = "host"
    if in_container():
        given = container_name() or socket.gethostname() or "container"
        name = _clean(given) or "container"
        if name != given or name == "host":  # two containers, or a container and the host, must not become one
            name += "-" + _digest(given)
    config = os.environ.get("CLAUDE_CONFIG_DIR")
    if config:
        config = claude_folder({"CLAUDE_CONFIG_DIR": os.path.abspath(config)})
        if config != claude_folder({"HOME": os.path.expanduser("~")}):
            name += "-" + _digest(config)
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
    if kind not in KINDS + LINES:
        raise ValueError("not a kind of file: %r" % (kind,))
    folder = os.path.join(home(), "watchbill", kind)
    try:
        return folder, os.listdir(folder)
    except OSError:  # not there, or not to be read
        return folder, []


def _loadable(kind, file):
    """The name load or lines takes for the file, or None."""
    if kind in LINES:
        name = None if file.startswith(TEMP) else file[:-len(OLD)] if file.endswith(OLD) else file
    else:
        name = file[:-len(".json")] if file.endswith(".json") else None
    return name if name and NAME_RE.fullmatch(name) and ".." not in name else None


def _file(path):
    """lstat of a regular file, or None: gone, a folder, a link, or not to be looked at."""
    try:
        held = os.lstat(path)
    except OSError:
        return None
    return held if stat.S_ISREG(held.st_mode) else None


def names(kind):
    folder, files = _listed(kind)
    found = set()
    for file in files:
        name, path = _loadable(kind, file), os.path.join(folder, file)
        if name and _file(path) and os.access(path, os.R_OK):
            found.add(name)
    return sorted(found)


def written(kind, name):
    """(when the file was written last, what tells that writing from any other), or None where it is not there."""
    held = _file(_path(kind, name))
    return (held.st_mtime, (held.st_ino, held.st_mtime_ns)) if held else None


def prune(kind, before, keep=()):
    """Removes the kind's files written before then, what a broken-off save left among them, and says how many. keep: the
    sessions whose files stay, named <session> or <session>.<what>; None where all stay but what broken-off saves left."""
    folder, files = _listed(kind)
    removed = 0
    for file in files:
        name = _loadable(kind, file)
        if not (name or file.startswith(TEMP)) or name and (keep is None or name in keep or name.rpartition(".")[0] in keep):
            continue
        path = os.path.join(folder, file)
        held = _file(path)
        if held and held.st_mtime < before:
            try:
                os.unlink(path)
                removed += 1
            except OSError:
                pass
    return removed


def _lines_of(path, before):
    """(which file it is, where its last whole line ends, the lines after the place that before has for it), or None."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return None
    try:
        held = os.fstat(fd)
        if not stat.S_ISREG(held.st_mode):
            return None
        which = held.st_dev, held.st_ino
        start = before.get(which, 0)
        if start and (start > held.st_size or os.pread(fd, 1, start - 1) != b"\n"):
            start = 0  # a new file can get the number of one that is gone
        data = os.pread(fd, MOST_READ, start) if held.st_size > start else b""
    except OSError:
        return None
    finally:
        os.close(fd)
    end = data.rfind(b"\n") + 1
    return which, start + end, data[:end].split(b"\n")[:-1]


def lines(kind, name, before=None):
    """(the whole lines that came since before, as bytes, where this reading stopped). before: where the last one did, or
    None for all there is. The hooks move the file to its older half while it is read, so the file is read first: one that
    is moved then is read on from the same place."""
    if kind not in LINES:
        raise ValueError("not a kind of file with lines: %r" % (kind,))
    path, found, at = os.path.join(home(), "watchbill", kind, _named(name)), [], {}
    for path in (path, path + OLD):
        held = _lines_of(path, {**(before or {}), **at})
        if held:
            at[held[0]] = held[1]
            found = held[2] + found
    return found, at


def tidy(before):
    """Removes what the status line and the SessionStart hook leave in HOME/watchbill and no kind holds, where it was written
    before then, and says how many: the times of starts in asked/, and what a broken-off write of root left."""
    top = os.path.join(home(), "watchbill")
    removed = 0
    for folder, start in ((os.path.join(top, "asked"), ""), (top, TEMP)):
        try:
            files = os.listdir(folder)
        except OSError:
            continue
        for file in files:
            path = os.path.join(folder, file)
            held = _file(path) if file.startswith(start) else None
            if held and held.st_mtime < before:
                try:
                    os.unlink(path)
                    removed += 1
                except OSError:
                    pass
    return removed


# ==== one reporter per instance ====

def _at(instance, end):
    return os.path.join(LOCKS, "watchbill-%d-%s-%s.%s" % (os.getuid(), _digest(os.path.realpath(home())), _named(instance), end))


def lock_path(instance):
    """Where the instance's lock stands; the module's docstring gives the form."""
    return _at(instance, "lock")


def _unfit(held):
    """Why the file of these facts is no lock file of this user's, or None."""
    if stat.S_ISLNK(held.st_mode):
        return "is a link"
    if not stat.S_ISREG(held.st_mode):
        return "is no plain file"
    if held.st_uid != os.getuid():
        return "belongs to somebody else"
    return None


def _own(path, flags):
    """(descriptor, None) of the file at path, or (None, why not) in words for a person."""
    try:
        fd = os.open(path, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    except OSError as error:
        try:
            why = _unfit(os.lstat(path))
        except OSError:
            why = None
        return None, "%s %s" % (path, why or "cannot be opened: %s" % error.strerror)
    held = os.fstat(fd)
    why = _unfit(held) or ("has a second name" if held.st_nlink > 1 else None)  # taking the lock writes into it
    if why:
        os.close(fd)
        return None, "%s %s" % (path, why)
    return fd, None


def _same(path, fd):
    """Whether the open file is the one at path."""
    try:
        there, held = os.lstat(path), os.fstat(fd)
    except OSError:
        return False
    return (there.st_dev, there.st_ino) == (held.st_dev, held.st_ino)


def _json_of(fd):
    """The object on the file's first line, or None."""
    try:
        value = json.loads(os.pread(fd, 4096, 0).split(b"\n")[0].decode("utf-8"))
    except (OSError, ValueError, RecursionError):
        return None
    return value if isinstance(value, dict) else None


def _flock(fd, how, tries=1):
    """None where the lock is had, else the error of the last try."""
    for left in range(tries, 0, -1):
        try:
            fcntl.flock(fd, how | fcntl.LOCK_NB)
            return None
        except OSError as error:
            if left == 1:
                return error
            time.sleep(0.02)


class Lock:
    """The lock of one instance's reporter. The process holds it until release() or its end, however it ends.

    why: after a take() that was False, None where another reporter holds the lock, else the reason in words for a person.
    """

    def __init__(self, instance):
        self.path, self.leave = _at(instance, "lock"), _at(instance, "leave")
        self.fd = self.version = self.why = None

    def still_held(self):
        """False where the lock was not taken, or its file is gone or another one: the reporter asks each round."""
        return self.fd is not None and _same(self.path, self.fd)

    def take(self, version):
        """True where this process holds the lock now. False where another does, or it cannot be had: see why."""
        self.why = None
        if self.fd is not None and not self.still_held():
            self._close()
        if self.fd is None:
            if not self._acquire():
                return False
            self._forget_request()  # it was for the holder before
        self.version = version
        line = (json.dumps({"version": version, "pid": os.getpid()}) + "\n").encode("ascii")
        try:
            os.fchmod(self.fd, 0o600)
            # written before the file is cut, so that a full disk can use the block that is there
            if os.pwrite(self.fd, line, 0) == len(line):
                os.ftruncate(self.fd, len(line))
        except OSError:
            pass  # the lock is held all the same; holder() has what can be read
        return True

    def _acquire(self):
        for _ in range(3):
            fd, self.why = _own(self.path, os.O_RDWR | os.O_CREAT)
            if fd is None:
                return False
            # tried again: holder() holds the lock for a moment while it looks
            error = _flock(fd, fcntl.LOCK_EX, tries=5)
            if _same(self.path, fd):  # else it was removed or replaced, and this lock would keep nobody out
                if error is None:
                    self.fd = fd
                    return True
                os.close(fd)
                if not isinstance(error, BlockingIOError):
                    self.why = "%s cannot be locked: %s" % (self.path, error.strerror)
                return False
            os.close(fd)
        self.why = "%s was removed or replaced again and again" % self.path
        return False

    def asked_to_leave(self, now=None):
        fd, _ = _own(self.leave, os.O_RDONLY)
        if fd is None:
            return False
        try:
            request = _json_of(fd) or {}
        finally:
            os.close(fd)
        at, now = request.get("at"), time.time() if now is None else now
        if not isinstance(at, (int, float)) or request.get("version") == self.version:
            return False
        return now - LEAVE_SECONDS <= at <= now + LEAVE_SECONDS  # no sum with at: it can be too large

    def release(self):
        if self.fd is None:
            return
        if self.still_held():  # else the request may be for the one who holds the new file
            self._forget_request()
        try:
            os.ftruncate(self.fd, 0)
        except OSError:
            pass
        self._close()

    def _close(self):
        os.close(self.fd)
        self.fd = self.version = None

    def _forget_request(self):
        try:
            os.unlink(self.leave)
        except OSError:
            pass


def holder(instance):
    """{"version", "pid"} of the running reporter, both None where the lock is held and cannot be read; None where
    nobody holds it."""
    path, unread = _at(instance, "lock"), {"version": None, "pid": None}
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None
    except OSError:
        try:
            return None if _unfit(os.lstat(path)) else unread
        except FileNotFoundError:
            return None
        except OSError:
            return unread
    try:
        if _unfit(os.fstat(fd)) or _flock(fd, fcntl.LOCK_SH) is None:
            return None  # no lock of this user's, or nobody's; closing it lets go
        value = _json_of(fd) or {}
    finally:
        os.close(fd)
    version, pid = value.get("version"), value.get("pid")
    return {"version": version, "pid": pid} if isinstance(version, str) and isinstance(pid, int) else unread


def ask_to_leave(instance, version, now=None):
    """Asks the instance's reporter to end, for the one of the given version, and returns the request. OSError where it
    cannot be written."""
    request = {"version": version, "at": time.time() if now is None else now}
    _write(_at(instance, "leave"), json.dumps(request))
    return request


def stop_asking(instance, request):
    """Removes the request, for one that gives up: the running reporter would else end with nobody to follow it. Another
    one's that took its place stays."""
    path = _at(instance, "leave")
    fd, _ = _own(path, os.O_RDONLY)
    if fd is None:
        return
    try:
        if _json_of(fd) == request and _same(path, fd):
            os.unlink(path)
    except OSError:
        pass
    finally:
        os.close(fd)


# ==== selftest ====

CHILD = """
import importlib.util, sys
spec = importlib.util.spec_from_file_location("store", sys.argv[1])
store = importlib.util.module_from_spec(spec)
spec.loader.exec_module(store)
print(store.Lock(sys.argv[2]).take("1.0.0"), flush=True)
sys.stdin.read()
"""

# the same, with a program of its own started by exec, which lives as long as stdin is open
PARENT = CHILD.replace("sys.stdin.read()\n", "import subprocess\n"
                       "print(subprocess.Popen([sys.executable, '-I', '-c', 'import sys; sys.stdin.read()'], close_fds=False).pid, flush=True)\n"
                       "sys.stdin.read()\n")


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

    def digest(text):
        return hashlib.sha256(os.fsencode(text)).hexdigest()[:8]

    def at(name, end="lock"):
        return "/tmp/watchbill-%d-%s-%s.%s" % (os.getuid(), digest(os.path.realpath(home())), name, end)

    def lock(suffix):
        """An instance of this run's own, whose files are removed at the end."""
        locks.extend(at(mine + suffix, end) for end in ("lock", "leave"))
        return mine + suffix

    def child(name, code=CHILD):
        p = subprocess.Popen([sys.executable, "-I", "-c", code, here, name], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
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
            usual, there = os.path.realpath(os.path.join(tmp, "user", ".claude")), os.path.join(tmp, "config")
            for env, wanted in (({"HOME": os.path.join(tmp, "user")}, usual), ({"HOME": "/x", "CLAUDE_CONFIG_DIR": there + "/"}, os.path.realpath(there)), ({"HOME": os.path.join(tmp, "user"), "CLAUDE_CONFIG_DIR": ""}, usual),
                                ({}, None), ({"HOME": "user"}, None), ({"HOME": "/x", "CLAUDE_CONFIG_DIR": "config"}, None)):
                check("Claude Code's folder by an environment: %r" % sorted(env), claude_folder(env) == wanted, claude_folder(env))
            for config, wanted in ((None, os.path.join(tmp, "user", ".claude.json")), ("", os.path.join(tmp, "user", ".claude.json")), (there, os.path.join(os.path.realpath(there), ".claude.json")),
                                   (os.path.relpath(there), os.path.join(os.path.realpath(there), ".claude.json"))):
                os.environ.update({} if config is None else {"CLAUDE_CONFIG_DIR": config})
                check("where Claude Code keeps the account: %r" % (config,), account_file() == wanted, account_file())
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
                                ("an address with no host", [dict(one, address="https:///")]), ("an address with a space", [dict(one, address="https://a b")]),
                                ("an address with a user", [dict(one, address="https://me@x.example")]), ("with a password", [dict(one, address="https://me:k-secret-2@x.example")]),
                                ("an address with a question", [dict(one, address="https://x.example/a?b=1")]), ("with a mark", [dict(one, address="https://x.example/#a")]),
                                ("an address that is not ASCII", [dict(one, address="https://\u00fc.example")]), ("a path that is not ASCII", [dict(one, address="https://x.example/\u00fc")]),
                                ("a backslash", [dict(one, address="https://x.example\\@y")]), ("a port with no host", [dict(one, address="https://:80")]),
                                ("two that differ in case alone", [dict(one, address="https://X.example"), dict(two, address="HTTPS://x.example/")])):
                said = raises(name + " raises ValueError", ValueError, lambda: save_servers(given))
                check(name + ": no key in the message", "k-secret" not in said, said)
            check("and nothing of it is saved", read(config) == kept)
            save_servers([dict(one, address="HTTPS://Box.Example:8443/Watch@Bill/"), dict(two, address="http://[::1]:80")])
            check("the form of an address, for who compares one", [address_form(a) for a in ("HTTPS://Box.Example/Watch//", "https://me@x.example", "", None, 3)]
                  == ["https://box.example/Watch", None, None, None, None])
            check("scheme and host are kept in lower case, the path as it is", [s["address"] for s in servers()] == ["https://box.example:8443/Watch@Bill", "http://[::1]:80"], servers())

            # what a broken-off save_servers left behind
            def left(name, age):
                put(os.path.join(where, name), b'{"servers": "k-secret-3"}')
                os.utime(os.path.join(where, name), (now - age, now - age))
                return os.path.join(where, name)

            now = 2000000.0
            for what, call in (("servers()", lambda: servers(now)), ("save_servers", lambda: save_servers([one], now))):
                old, new, other = left("watchbill-tmp-old", 61), left("watchbill-tmp-new", 59), left("other-tmp", 999)
                call()
                check(what + " removes what was left over a minute ago, and no more", not os.path.exists(old) and os.path.exists(new) and os.path.exists(other),
                      os.listdir(where))
            save_servers([], now)
            check("with no server left, all of it goes", not os.path.exists(new) and os.path.exists(other), os.listdir(where))
            os.remove(other)
            left("watchbill-tmp-old", 10 ** 7)
            servers()
            check("the time is now where none is given, for servers too", not os.path.exists(os.path.join(where, "watchbill-tmp-old")))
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
            for kind in KINDS:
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

            # whether a file was written since
            save("health", "w", {})
            at_, first = os.path.getmtime(os.path.join(where, "watchbill", "health", "w.json")), written("health", "w")
            check("when it was written", first[0] == at_ and written("health", "w") == first, first)
            held = os.open(os.path.join(where, "watchbill", "health", "w.json"), os.O_RDONLY)  # keeps its inode from being used again
            save("health", "w", {})
            os.utime(os.path.join(where, "watchbill", "health", "w.json"), ns=(first[1][1],) * 2)
            check("another writing of the same moment is told from it", written("health", "w") != first, written("health", "w"))
            os.close(held)
            check("one that is not there", written("health", "none") is None)
            raises("a name that is none", ValueError, lambda: written("health", "../x"))
            drop("health", "w")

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
            kept = ("s-1",)
            for name in ("s-1", "s-1.end", "s-1.failure", "s-2.end", "s-10.end", "s-3.x"):
                save("marks", name, {})
            put(os.path.join(folder, "watchbill-tmp-s-1"), b"{")
            got = prune("marks", 1e12, kept)
            check("the files of the sessions that are kept stay, and no others", names("marks") == ["s-1", "s-1.end", "s-1.failure"] and got == 6, (got, names("marks")))
            put(os.path.join(folder, "watchbill-tmp-old"), b"{")
            there = sorted(os.listdir(folder))
            got = prune("marks", 1e12, None)
            check("with no session named, only what broken-off saves left goes", got == 1 and sorted(os.listdir(folder)) == [name for name in there if name != "watchbill-tmp-old"], (got, os.listdir(folder)))
            prune("marks", 1e12)

            # the files that hold lines, which hooks write
            edits = os.path.join(where, "watchbill", "edits")
            check("no file, no lines", lines("edits", "s-1") == ([], {}) and not os.path.exists(edits))
            path = os.path.join(edits, "s-1")
            put(path, b"1\n2\n3")
            got, at_ = lines("edits", "s-1")
            check("the whole lines, and not one that is being written", got == [b"1", b"2"], got)
            with open(path, "ab") as fh:
                fh.write(b"3\n4\n")
            got, at_ = lines("edits", "s-1", at_)
            check("the next time what came since", got == [b"33", b"4"], got)
            got, at_ = lines("edits", "s-1", at_)
            check("and nothing where nothing came", got == [], got)
            with open(path, "ab") as fh:
                fh.write(b"5\n")
            os.rename(path, path + ".old")
            put(path, b"6\n")
            got, at_ = lines("edits", "s-1", at_)
            check("a file that was moved to be the older half is read on there, and its lines come first", got == [b"5", b"6"], got)
            with open(path + ".old", "ab") as fh:
                fh.write(b"5b\n")  # from a hook that had it open
            got, at_ = lines("edits", "s-1", at_)
            check("where a hook can still write", got == [b"5b"], got)
            os.rename(path, path + ".old")
            got, at_ = lines("edits", "s-1", at_)
            check("moved, and no new one yet", got == [], got)
            check("all there is, for who has read nothing", lines("edits", "s-1")[0] == [b"6"])
            put(path, b"longer\n")
            at_ = {(os.stat(path).st_dev, os.stat(path).st_ino): 5}
            check("another file that has the number of one that is gone is read from its start", lines("edits", "s-1", at_)[0] == [b"6", b"longer"], lines("edits", "s-1", at_))
            check("and so is one that is shorter", lines("edits", "s-1", {key: 99 for key in at_})[0] == [b"6", b"longer"])
            os.remove(path)
            os.remove(path + ".old")
            os.mkfifo(path)
            os.symlink(config, path + ".old")
            check("a pipe is not waited for, and a link not followed", lines("edits", "s-1") == ([], {}))
            os.remove(path)
            os.remove(path + ".old")
            raises("a name that is none", ValueError, lambda: lines("edits", "../x"))
            raises("another kind holds no lines", ValueError, lambda: lines("marks", "a"))
            for what, call in (("load", lambda: load("edits", "a")), ("save", lambda: save("edits", "a", {})), ("drop", lambda: drop("edits", "a"))):
                raises("and %s is not for lines" % what, ValueError, call)
            for name in ("s-1", "s-1.old", "s-2", "s-3.old", "s-4", "watchbill-tmp-x"):
                put(os.path.join(edits, name), b"1\n")
                os.utime(os.path.join(edits, name), (500, 500))
            os.utime(os.path.join(edits, "s-4"), (1000, 1000))
            check("whose lines there are", names("edits") == ["s-1", "s-2", "s-3", "s-4"], names("edits"))
            got = prune("edits", 1000, ("s-1",))
            check("old ones go like the marks, both halves, and those of a session that is kept stay", got == 3 and sorted(os.listdir(edits)) == ["s-1", "s-1.old", "s-4"], (got, os.listdir(edits)))
            save("marks", "new", {})
            os.utime(os.path.join(folder, "new.json"), (1000, 1000))
            top = os.path.join(home(), "watchbill")
            old = [os.path.join(top, "asked", "host_"), os.path.join(top, "asked", "watchbill-tmp-1"), os.path.join(top, "watchbill-tmp-root-1")]
            stays = [os.path.join(top, "asked", "fresh_"), os.path.join(top, "root"), os.path.join(top, "watchbill-tmp-root-2")]
            for path in old + stays:
                put(path, b"1")
            for path in old + [os.path.join(top, "root")]:
                os.utime(path, (500, 500))
            os.mkdir(os.path.join(top, "asked", "folder_"))
            got = tidy(600)
            check("tidy takes old start times and old temporaries of the root, and nothing else", got == 3 and not any(map(os.path.exists, old))
                  and all(map(os.path.exists, stays + [os.path.join(top, "asked", "folder_")])), (got, os.listdir(top)))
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

            for name in ("locked", "open"):
                save("marks", name, {})
            locked = os.path.join(folder, "locked.json")
            for call in ("lstat", "unlink"):
                real = getattr(os, call)

                def refusing(path, *a, **k):
                    if str(path) == locked:
                        raise PermissionError(13, "not yours")
                    return real(path, *a, **k)

                setattr(os, call, refusing)
                try:
                    got = prune("marks", 1e12), names("marks")
                except OSError as e:
                    got = e
                finally:
                    setattr(os, call, real)
                check("what may not be touched at %s is passed over, and the rest goes" % call,
                      isinstance(got, tuple) and os.path.exists(locked) and "open" not in got[1] and (call == "lstat") == ("locked" not in got[1]), got)
                save("marks", "open", {})
            os.chmod(locked, 0)
            if not os.access(locked, os.R_OK):  # root may read it all the same
                check("names pass over what may not be read", names("marks") == ["open"], names("marks"))
            os.chmod(locked, 0o600)
            listdir = os.listdir

            def shut(path):
                raise PermissionError(13, "not yours")

            os.listdir = shut
            try:
                got = names("marks"), prune("marks", 1e12)
            except OSError as e:
                got = e
            finally:
                os.listdir = listdir
            check("a folder that may not be read holds nothing", got == ([], 0), got)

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
            for given, wanted in (("a b", "a-b-" + digest("a b")), ("a-b", "a-b"), ("x" * 70 + "-ai-container", "x" * 64 + "-" + digest("x" * 70)),
                                  ("host", "host-" + digest("host")), ("///", "container-" + digest("///"))):
                os.environ["AI_CONTAINER_NAME"] = given
                check("%r keeps apart from others" % given[:12], instance() == wanted, (instance(), wanted))
            del os.environ["AI_CONTAINER_NAME"]
            hostname = socket.gethostname
            socket.gethostname = lambda: "box.example"
            try:
                os.environ["DEV_CONTAINER_MODE"] = "open"
                check("DEV_CONTAINER_MODE makes a container, named by its host name", instance() == "box.example", instance())
                socket.gethostname = lambda: "host"
                check("a container whose host name is host is not the host", instance() == "host-" + digest("host"), instance())
                socket.gethostname = lambda: "box.example"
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
            real_dir, usual = os.path.join(tmp, "config-real"), os.path.join(os.environ["HOME"], ".claude")
            os.makedirs(real_dir)
            os.makedirs(usual)
            os.symlink(real_dir, os.path.join(tmp, "config-link"))
            os.symlink(usual, os.path.join(tmp, "usual-link"))
            got = []
            for given in (real_dir, os.path.join(tmp, "config-link"), usual, usual + "/", os.path.join(tmp, "usual-link")):
                os.environ["CLAUDE_CONFIG_DIR"] = given
                got.append(instance())
            check("a link to a config folder is the same instance", got[0] == got[1] == "host-" + digest(os.path.realpath(real_dir)), got)
            check("~/.claude, by any way there, adds nothing", got[2:] == ["host"] * 3, got)
            del os.environ["CLAUDE_CONFIG_DIR"]

            # the lock
            name = lock("-a")
            check("no lock file: nobody holds it", holder(name) is None and not os.path.exists(at(name)))
            check("its path, as the status line will ask it", lock_path(name) == at(name), lock_path(name))
            own = Lock(name)
            check("not held before it is taken", own.still_held() is False)
            tmpdir = os.environ.get("TMPDIR")
            os.environ["TMPDIR"] = tmp
            check("the lock is taken", own.take("1.2.3") is True)
            os.environ.pop("TMPDIR")
            if tmpdir is not None:
                os.environ["TMPDIR"] = tmpdir
            check("in /tmp whatever TMPDIR says, 0600", mode(at(name)) == 0o600)
            check("its holder is told", holder(name) == {"version": "1.2.3", "pid": os.getpid()}, holder(name))
            check("taking it again is fine", own.take("1.2.3") is True)
            check("it is still held", own.still_held() is True and own.why is None)
            other = Lock(name)
            check("another may not have it, and needs no reason", other.take("2") is False and other.why is None and other.still_held() is False, other.why)
            _, got = child(name)
            check("nor another process", got == b"False", got)
            own.release()
            own.release()
            check("released: nobody holds it", holder(name) is None and own.still_held() is False)
            check("and the file is left empty", read(at(name)) == b"")
            first, got = child(name)
            check("another process takes it", got == b"True" and holder(name) == {"version": "1.0.0", "pid": first.pid}, (got, holder(name)))
            check("a second take is False", own.take("1.2.3") is False)
            first.kill()
            first.wait()
            check("and True after the holder is killed", own.take("1.2.3") is True)
            own.release()
            parent, got = child(name, PARENT)
            kid = int(parent.stdout.readline())
            parent.kill()
            parent.wait()
            os.kill(kid, 0)  # it lives on
            check("a program started by exec does not keep its killed holder's lock", got == b"True" and own.take("1.2.3") is True, got)
            own.release()
            parent.stdin.close()
            parent.stdout.read()  # until that program has ended

            # a lock file that goes away
            own.take("1")
            os.remove(at(name))
            check("the file gone: no longer held", own.still_held() is False)
            other = Lock(name)
            check("another takes the new one", other.take("1") is True and other.still_held() is True)
            check("and the first is not held with another file there", own.still_held() is False)
            check("nor can it be taken back", own.take("1") is False and own.why is None, own.why)
            ask_to_leave(name, "2")
            own.release()
            check("the first, as it goes, leaves the other's request", os.path.exists(at(name, "leave")) and other.asked_to_leave() is True)
            other.release()
            own.take("1")
            os.remove(at(name))
            check("taking it again finds the file gone and makes another", own.take("1") is True and own.still_held() is True and os.path.isfile(at(name)))
            own.release()
            flock = fcntl.flock
            for times, wanted in ((1, True), (99, False)):
                count = [0]

                def cleaner(fd, how):
                    if count[0] < times:
                        count[0] += 1
                        os.remove(at(name))
                    flock(fd, how)

                fcntl.flock = cleaner
                try:
                    got = own.take("1")
                finally:
                    fcntl.flock = flock
                check("the file removed under the lock %d times over" % times, got is wanted and own.still_held() is wanted and (own.why is None) is wanted, (got, own.why))
                own.release()

            def no_locks(fd, how):
                raise OSError(37, "No locks available")

            fcntl.flock = no_locks
            try:
                got = own.take("1")
            finally:
                fcntl.flock = flock
            check("a lock that cannot be had says why", got is False and own.why == at(name) + " cannot be locked: No locks available", own.why)

            # held, and not readable
            unknown = {"version": None, "pid": None}
            own.take("1")
            for data in (b"", b"{", b"[1]\n", b'{"version": 1, "pid": "x"}\n'):
                put(at(name), data)
                check("held and unreadable, %r" % data, holder(name) == unknown, holder(name))
            put(at(name), b"x" * 500)
            calls, pwrite, ftruncate = [], os.pwrite, os.ftruncate
            os.pwrite = lambda *a: calls.append("write") or pwrite(*a)
            os.ftruncate = lambda *a: calls.append("cut") or ftruncate(*a)
            try:
                own.take("1.2.3")
            finally:
                os.pwrite, os.ftruncate = pwrite, ftruncate
            check("the content is written before the file is cut", calls == ["write", "cut"] and holder(name) == {"version": "1.2.3", "pid": os.getpid()}, (calls, holder(name)))

            def no_room(*_):
                raise OSError(28, "No space left on device")

            os.pwrite = no_room
            try:
                got = own.take("9")
            finally:
                os.pwrite = pwrite
            check("a full disk: held all the same, with what was there", got is True and holder(name) == {"version": "1.2.3", "pid": os.getpid()}, holder(name))
            opened = os.open

            def no_files(*_):
                raise OSError(24, "Too many open files")

            os.open = no_files
            try:
                got = holder(name)
            finally:
                os.open = opened
            check("a lock file that cannot be opened may be held", got == unknown, got)
            own.release()

            # each home has its own locks
            os.environ["WATCHBILL_TEST_HOME"] = os.path.join(tmp, "second-home")
            os.makedirs(home())
            second_home = Lock(lock("-a"))
            os.environ["WATCHBILL_TEST_HOME"] = where
            own.take("1")
            check("two homes never share a lock", second_home.take("1") is True and second_home.path != own.path, second_home.path)
            second_home.release()
            os.symlink(where, os.path.join(tmp, "home-link"))
            os.environ["WATCHBILL_TEST_HOME"] = os.path.join(tmp, "home-link")
            check("a link to a home is that home", lock_path(name) == own.path, lock_path(name))
            os.environ["WATCHBILL_TEST_HOME"] = where
            own.release()

            # a glance at the holder, made while the lock is being taken
            glance = os.open(at(name), os.O_RDONLY)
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
            check("the request is 0600", mode(at(name, "leave")) == 0o600)
            check("a request older than a minute is ignored", own.asked_to_leave(now + 61) is False)
            own.release()
            check("the holder removes it as it goes", not os.path.exists(at(name, "leave")))
            ask_to_leave(name, "2.0.0", now)
            check("one who does not hold the lock takes no request away", Lock(name).release() is None and os.path.exists(at(name, "leave")))
            check("a request left over goes when the lock is taken", own.take("2.0.0") is True and own.asked_to_leave(now) is False)
            ask_to_leave(name, "2.0.0", now)
            check("a request of the holder's own version is ignored", own.asked_to_leave(now) is False)
            ask_to_leave(name, "3.0.0")
            check("the time is now where none is given", own.asked_to_leave() is True)
            first = ask_to_leave(name, "3.0.0", now)
            second = ask_to_leave(name, "3.0.0", now + 1)
            stop_asking(name, first)
            check("a request that another one has replaced stays", own.asked_to_leave(now) is True)
            stop_asking(name, second)
            check("its own goes", own.asked_to_leave(now) is False and not os.path.exists(at(name, "leave")))
            stop_asking(name, second)
            check("and one that is gone already is no error", not os.path.exists(at(name, "leave")))
            for data in (b"", b"{", b"[]", b'{"at": "x"}', b'{"at": NaN}', b'{"at": 1%s}' % (b"0" * 400)):
                put(at(name, "leave"), data)
                check("a damaged request is ignored, %r" % data, own.asked_to_leave(now) is False)
            os.remove(at(name, "leave"))
            put(os.path.join(tmp, "request"), json.dumps({"version": "9", "at": now}).encode())
            os.symlink(os.path.join(tmp, "request"), at(name, "leave"))
            check("a request that is a link is ignored", own.asked_to_leave(now) is False)
            own.release()

            # a lock path somebody prepared
            name = lock("-link")
            # beside the locks: a second name cannot be given across file systems
            fd, target = tempfile.mkstemp(dir="/tmp", prefix="watchbill-selftest-")
            os.close(fd)
            locks.append(target)
            put(target, b"untouched")

            def refused(why):
                got = Lock(name)
                return got.take("1") is False and got.why == "%s %s" % (at(name), why)

            os.mkdir(at(name))
            check("a folder is refused", refused("is no plain file") and holder(name) is None)
            os.rmdir(at(name))
            os.symlink(target, at(name))
            check("a link is refused", refused("is a link") and holder(name) is None and read(target) == b"untouched", read(target))
            os.remove(at(name))
            os.link(target, at(name))
            if os.stat(target).st_nlink == 2:
                check("a second name of another file is refused", refused("has a second name") and read(target) == b"untouched")
            os.remove(at(name))
            os.mkfifo(at(name))
            check("a pipe is refused, without waiting", refused("is no plain file") and holder(name) is None)
            os.remove(at(name))
            put(at(name), b"theirs")
            fstat = os.fstat

            def theirs(fd):
                s = list(fstat(fd))
                s[4] += 1
                return os.stat_result(s)

            os.fstat = theirs
            try:
                got = refused("belongs to somebody else")
            finally:
                os.fstat = fstat
            check("another's file is refused, and left alone", got is True and read(at(name)) == b"theirs", got)
            for bad in ("", "a/b", "..", None):
                raises("no lock under the name %r" % (bad,), ValueError, lambda: Lock(bad))
                raises("no request under the name %r" % (bad,), ValueError, lambda: ask_to_leave(bad, "1"))
    finally:
        for p in children:
            if p.poll() is None:
                p.kill()
                p.wait()
        for path in locks:
            try:
                os.remove(path)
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
