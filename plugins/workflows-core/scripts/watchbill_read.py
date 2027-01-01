#!/usr/bin/env python3
"""watchbill_read.py — all the Watchbill reporter reads of the sessions and of what they work on.

  watchbill_read.py --selftest

The reporter's other scripts load it by path.

look(now, known) gives what watchbill_sessions.observe takes, known being the sessions known before:

  agents    what `claude agents --json` lists, less the entries with no session id or process; None where it cannot be
            read, and why says why in words for a person
  alive     of the processes listed and known, those that run
  helper    of those, the `claude -p` runs: -p or --print stands among the arguments, before any --
  typed     the listed sessions whose name a person typed: it opens with a place, or Claude Code's record of the session,
            sessions/<pid>.json in its folder, has a nameSource in TYPED. All else is Claude's title
  ends      {id: at} of the end marks of the listed and known sessions
  failures  {id: {"kind", "at"}} of their StopFailure marks
  runs      {id: [{"command", "started", "unit", "project"}]} of the run records specs-git.py keeps
            (specs_git_state.py), without those that no longer protect their run
  booted    when the system started; in a container, its first process

The list is read first, then the processes, and the end marks last: the other way round, a session that ends between two
reads would be dead without a mark. `claude` gets PATH, HOME, CLAUDE_CONFIG_DIR, LANG and TMPDIR and nothing else, and is
killed after 8 seconds with all it started. No call waits for git: a project is read in the background, and is None in
runs until it is there.

project_of(specs) is the project a specs folder belongs to. Its address is one form of all the ways to write origin's
URL (address_of), or local:<folder name> where there is no remote, and its id is then `addr:` and the SHA-256 of that
address, with the machine's name added for a folder without a remote. Where .dev-workflows/project.yml stands on origin's
default branch, as the last fetch left it, that file gives the id, name, key, server and approval, and the other id is
`was`. git runs through git-read.py, fetches nothing, and is asked at most once a minute for each folder.

unit_of(specs, keys, kind) finds the Epic or PRD folder of a run's keys below specifications/ and its title.

project.yml, a folder's name and a heading are what another person wrote: data, cut to the contract's limits.

--selftest exits 0 when every case passes and 1 otherwise. Python standard library only, 3.9 on, Linux and macOS.
"""

from __future__ import annotations

import calendar
import hashlib
import importlib.util
import json
import os
import re
import shutil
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

HERE = os.path.dirname(os.path.abspath(__file__))
TYPED = frozenset(("user",))  # measured on Claude Code 2.1.358: a name given by --name; one Claude made up says "auto"
AGENTS_SECONDS = 8
PS_SECONDS = 3
GIT_SECONDS = 5
PROJECT_SECONDS = 60  # how long what git said of a specs folder stands
ENVIRONMENT = ("PATH", "HOME", "CLAUDE_CONFIG_DIR", "LANG", "TMPDIR")  # all that claude gets: no secret
PLACES = ("~/.local/bin/claude", "/opt/homebrew/bin/claude", "/usr/local/bin/claude")
MOST_PROJECT_BYTES = 16 * 1024
MOST_HEAD = 64 * 1024
DEPTH, MOST_FOLDERS = 3, 5000
DEFAULTS = ("refs/remotes/origin/HEAD", "refs/remotes/origin/main", "refs/remotes/origin/master")
PROJECT_KEYS = ("id", "name", "key", "server", "approval")
ID_RE = re.compile(r"[!-~]{1,300}")  # the contract's Id
KEY_RE = re.compile(r"[A-Z][A-Z0-9_]*(-[0-9]+)+")  # a folder's key (workflows-core:addressing, section 1)
URL_RE = re.compile(r"(?:ssh|git|https?|git\+ssh|ssh\+git)://(.*)", re.DOTALL | re.IGNORECASE)
SCP_RE = re.compile(r"(?:[^/]*@)?(\[[^\]/]*\]|[^/:@\[\]]{2,}):(.*)", re.DOTALL)  # two letters at least: C: is a drive
HOST_RE = re.compile(r"[A-Za-z0-9._-]+|\[[0-9A-Fa-f:.%]+\]")


def _load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), os.path.join(HERE, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # git-read.py's dataclass looks itself up there
    spec.loader.exec_module(module)
    return module


machine = _load("watchbill_machine")
store = machine.store
sessions = _load("watchbill_sessions")
git_read = _load("git-read")
state = _load("specs_git_state")
state.root = lambda: os.path.join(store.home(), "specs-git")  # HOME as the reporter has it; a self-test moves it

# ==== where a repository lives ====

def address_of(url):
    """One form for all the ways to write one repository, host/path; None for what names no other machine."""
    url = url.strip()
    found = URL_RE.fullmatch(url)
    if found:
        authority, _, path = re.split("[?#]", found.group(1), maxsplit=1)[0].partition("/")
        if "@" not in authority and "@" in path and ":" in authority:
            return None  # a password with a slash in it: nothing here says where it ends
        host = authority.rpartition("@")[2]
        port = re.search(r":([0-9]*)$", host)
        if port:
            host, port = host[:port.start()], port.group(1)
            port = "" if port in ("", "22", "443") else ":" + port
    else:
        found = SCP_RE.fullmatch(url) if "://" not in url and "::" not in url.split("[")[0] else None
        if not found:
            return None
        host, path, port = found.group(1), found.group(2), None
    if not HOST_RE.fullmatch(host):
        return None
    path = path.strip("/")
    while path.lower().endswith(".git"):
        path = path[:-4].rstrip("/")
    path = "".join(c for c in path if c.isprintable())
    return (host.lower() + (port or "") + ("/" + path if path else ""))[:300]


def _id_of(text):
    return "addr:" + hashlib.sha256(text.encode("utf-8", "surrogateescape")).hexdigest()


# ==== project.yml ====

def _value(text):
    """The rest of a line, without its quotes and a comment behind it."""
    text = text.strip()
    if text[:1] in ("'", '"'):
        end = text.find(text[0], 1)
        if end > 0 and re.fullmatch(r"(\s+#.*)?", text[end + 1:]):
            return text[1:end]
    return re.split(r"(?:^|\s)#", text, maxsplit=1)[0].strip()


def parse_project(text):
    """What project.yml says of the five keys it may hold, or None where it does not count."""
    if not isinstance(text, str) or len(text) > MOST_PROJECT_BYTES or "\t" in text:
        return None
    found = {}
    for line in text.lstrip("\ufeff").split("\n"):
        key, colon, value = line.rstrip("\r").partition(":")
        if colon and key in PROJECT_KEYS:
            found[key] = _value(value)
    ident, key = found.get("id", ""), found.get("key", "")
    name = "".join(c for c in found.get("name", "") if c.isprintable()).strip()[:300]
    for value in (ident, key):
        if not ID_RE.fullmatch(value) or value in (".", ".."):
            return None
    if not name or ident.startswith("addr:"):  # that form says that no project.yml gave it
        return None
    project = {"id": ident, "name": name, "key": key}
    server = found.get("server", "")
    if len(server) <= 300 and store.ADDRESS_RE.fullmatch(server):
        project["server"] = server
    if found.get("approval") == "admin":
        project["approval"] = "admin"
    return project


# ==== the project of a specs folder ====

_projects = {}  # the folder's real path: (when git was asked, the project)
_asking = {}    # the folder's real path: the thread that asks


def _git(read, *args):
    """(exit code, output) of one inert read."""
    done = git_read.run(read, *args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=GIT_SECONDS)
    return done.returncode, done.stdout.decode("utf-8", "surrogateescape")


def _file_of_default(read):
    """project.yml as origin's default branch holds it, or None."""
    for ref in DEFAULTS:
        if _git(read, "rev-parse", "--verify", "--quiet", ref + "^{commit}")[0] == 0:
            blob = ref + ":./.dev-workflows/project.yml"
            code, size = _git(read, "cat-file", "-s", blob)
            if code or not size.strip().isdigit() or int(size) > MOST_PROJECT_BYTES:
                return None
            code, text = _git(read, "cat-file", "blob", blob)
            return None if code else parse_project(text)
    return None


def _in_repository(folder):
    while not os.path.exists(os.path.join(folder, ".git")):
        if os.path.dirname(folder) == folder:
            return False
        folder = os.path.dirname(folder)
    return True


def _read_project(folder):
    """The project of the folder, asked of git now. None where it is no folder; an exception where git does not answer."""
    if not os.path.isdir(folder):
        return None
    env = {k: v for k, v in os.environ.items()
           if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE", "GIT_NAMESPACE")}
    url = shared = None
    try:
        read = git_read.inert(folder, env=env, timeout=GIT_SECONDS)
        code, out = _git(read, "remote", "get-url", "origin")
        if code not in (0, 2) and _in_repository(folder):  # 2: there is no such remote
            raise git_read.NotRun("git does not read this repository")
        url = out.strip() if code == 0 else None
        shared = _file_of_default(read)
    except git_read.NotRun:
        if _in_repository(folder):
            raise  # else it would pass for a folder without a remote, under another id
    address = address_of(url) if url else None
    if address is None:
        name = os.path.basename(folder) or "specs"
        address = "local:" + name[:290]
        owner = machine.machine_name() or socket.gethostname()
        own = _id_of(address + "\0" + owner)
    else:
        own = _id_of(address)
    if shared:
        return dict(shared, was=own, address=address)
    name = address.rpartition("/")[2] if "/" in address else address.partition(":")[2] or address
    name = "".join(c for c in name if c.isprintable())
    if name.endswith("-specs"):
        name = name[:-len("-specs")]
    return {"id": own, "name": name[:300] or "specs", "address": address}


def _stale(folder, now):
    held = _projects.get(folder)
    return held is None or not 0 <= now - held[0] < PROJECT_SECONDS


def _ask(folder, now):
    try:
        found = _read_project(folder)
    except Exception:  # git did not answer: what it said before stands
        found = _projects.get(folder, (0, None))[1]
    _projects[folder] = (now, found)


def project_of(specs, now=None):
    """The project of a specs folder, or None. Asks git, at most once a minute for each folder."""
    now = time.time() if now is None else now
    folder = os.path.realpath(specs)
    if _stale(folder, now):
        _ask(folder, now)
    found = _projects[folder][1]
    return dict(found) if found else None


def _project_soon(specs, now):
    """The project as it was last read, asking again in the background where that is due: a round never waits."""
    folder = os.path.realpath(specs)
    thread = _asking.get(folder)
    if _stale(folder, now) and not (thread and thread.is_alive()):
        thread = _asking[folder] = threading.Thread(target=_ask, args=(folder, now), daemon=True)
        thread.start()
    found = _projects.get(folder, (0, None))[1]
    return dict(found) if found else None


# ==== the Epic or PRD a run is on ====

_titles = {}  # the document: ((its time, its size), the title)


def _folders(top):
    """The folders below top, DEPTH levels deep, no link followed."""
    level, count = [top], 0
    for _ in range(DEPTH):
        below = []
        for folder in level:
            try:
                with os.scandir(folder) as entries:
                    found = sorted(e.path for e in entries if e.is_dir(follow_symlinks=False) and not e.name.startswith("."))
            except OSError:
                continue
            for path in found:
                count += 1
                if count > MOST_FOLDERS:
                    return
                below.append(path)
                yield path
        level = below


def _bytes_of(path, most):
    """The start of a regular file that is no link, or None."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return None
    try:
        with open(fd, "rb", closefd=False) as fh:
            return fh.read(most) if stat.S_ISREG(os.fstat(fd).st_mode) else None
    except OSError:
        return None
    finally:
        os.close(fd)


def _heading(text, key):
    """The first heading of the first level, outside the frontmatter and fenced blocks, without a leading key."""
    lines = text.lstrip("\ufeff").split("\n")
    if lines[0].strip() == "---":
        closing = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), 0)
        lines = lines[closing + 1:]
    fence = None
    for line in lines:
        mark = re.match(r" {0,3}(```|~~~)", line)
        if mark:
            fence = None if fence == mark.group(1) else fence or mark.group(1)
        elif fence is None and line.startswith("# "):
            title = re.sub(r"^\[?%s\]?(\s*[:\u2013\u2014|-]\s*|\s+|$)" % re.escape(key), "", line[2:].strip())
            return "".join(c for c in title if c.isprintable()).strip()[:300]
    return ""


def _title(path, key):
    try:
        held = os.lstat(path)
    except OSError:
        return ""
    stamp = (held.st_mtime_ns, held.st_size)
    if path not in _titles or _titles[path][0] != stamp:
        data = _bytes_of(path, MOST_HEAD)
        _titles[path] = (stamp, _heading((data or b"").decode("utf-8", "replace"), key))
    return _titles[path][1]


def unit_of(specs, keys, kind):
    """{"key", "title"} of the one folder below specifications/ that one of the keys names, as an Epic's or a PRD's;
    None where none does. A key that only begins a longer one (LAMP-4 of LAMP-4-05) does not name that folder, and a key
    that names two folders names none."""
    prefix, document = ("EPIC", "epic.md") if kind == "epic" else ("PRD", "prd.md")
    keys = [k for k in keys if isinstance(k, str) and KEY_RE.fullmatch(k) and len(k) <= 100]
    top = os.path.join(specs, "specifications")
    if not keys or os.path.islink(top):
        return None
    folders = list(_folders(top))
    for key in keys:
        named = re.compile(r"%s-%s(-(?![0-9]+(-|$)).*)?" % (prefix, re.escape(key)), re.DOTALL)
        found = [path for path in folders if named.fullmatch(os.path.basename(path))]
        if len(found) == 1:
            return {"key": key, "title": _title(os.path.join(found[0], document), key)}
    return None


# ==== the sessions ====

def _claude():
    """The claude program, or None."""
    places = [shutil.which("claude"), os.environ.get("CLAUDE_CODE_EXECPATH")] + [os.path.expanduser(p) for p in PLACES]
    return next((p for p in places if p and os.path.isfile(p) and os.access(p, os.X_OK)), None)


def _agents():
    """(the sessions Claude Code lists, None), or (None, why not)."""
    program = _claude()
    if program is None:
        return None, "claude was not found"
    env = {name: os.environ[name] for name in ENVIRONMENT if name in os.environ}
    try:
        code, out = machine.run_out([program, "agents", "--json"], AGENTS_SECONDS, env=env, cwd=os.path.expanduser("~"))
    except OSError as error:
        return None, "claude could not be started: %s" % error.strerror
    if code is None:
        return None, "claude agents did not answer within %g seconds" % AGENTS_SECONDS
    if code:
        return None, "claude agents ended with exit code %d" % code
    try:
        listed = json.loads(out)
    except (ValueError, RecursionError):
        listed = None
    if not isinstance(listed, list):
        return None, "claude agents printed no list of sessions"
    return [e for e in listed if isinstance(e, dict) and isinstance(e.get("sessionId"), str) and e["sessionId"]
            and type(e.get("pid")) is int and 0 < e["pid"] < 2 ** 31], None


def _running(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except OSError:  # another user's
        return True
    fields = None if machine.MACOS else machine.stat_fields(pid)
    return not fields or fields[0] != "Z"  # one that has ended and that nobody has waited for


def _arguments(pids):
    """{pid: its arguments}, for those that can be read."""
    found = {}
    if machine.MACOS:
        listed = ",".join(str(pid) for pid in sorted(pids))
        env = {"PATH": os.environ.get("PATH", os.defpath)}
        try:
            out = machine.run_out([shutil.which("ps") or "/bin/ps", "-ww", "-o", "pid=,args=", "-p", listed],
                                  PS_SECONDS, env=env)[1]
        except OSError:
            out = ""
        for line in out.splitlines():  # the exit code says only whether every pid was still there
            words = line.split()
            if words and words[0].isdigit():
                found[int(words[0])] = words[1:]
        return found
    for pid in pids:
        try:
            with open("/proc/%d/cmdline" % pid, "rb") as fh:
                found[pid] = fh.read(1 << 20).decode("utf-8", "replace").split("\0")
        except OSError:
            pass
    return found


def _is_print(words):
    """Whether -p or --print is a word of its own among the arguments, before any --."""
    for word in words[1:]:
        if word == "--":
            return False
        if word in ("-p", "--print"):
            return True
    return False


def _typed(entry):
    """Whether a person typed the session's name."""
    name = entry.get("name")
    if not isinstance(name, str) or not name:
        return False
    if sessions.split_name(name)[0]:
        return True
    folder = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    try:
        record = json.loads((_bytes_of(os.path.join(folder, "sessions", "%d.json" % entry["pid"]), 1 << 20) or b"").decode("utf-8"))
        # the same session and name: a record left by another process, or one not yet written, says nothing
        return (record["sessionId"] == entry["sessionId"] and record["name"] == name and record["nameSource"] in TYPED)
    except (ValueError, KeyError, TypeError, RecursionError):
        return False


def _mark(sid, kind):
    try:
        return store.load("marks", "%s.%s" % (sid, kind)) or {}
    except ValueError:  # a session id that can name no file
        return {}


def _runs(sid, now):
    try:
        records = state.records(sid)
    except (ValueError, OSError, TypeError):
        return []
    found = []
    for _, record in records:
        command, specs = record.get("command"), record.get("specs")
        if record.get("protects") is False or not isinstance(command, str):
            continue  # its person declared it finished or abandoned, or a later start of the command took it over
        try:
            started = calendar.timegm(time.strptime(record.get("started"), state.STAMP))
        except (ValueError, TypeError):
            continue
        command = command.lstrip("/")
        unit = project = None
        if isinstance(specs, str) and os.path.isabs(specs):
            project = _project_soon(specs, now)
            works = sessions.WORKS.get(command)
            keys = record.get("keys") if isinstance(record.get("keys"), list) else []
            if works:
                unit = unit_of(specs, [record.get("commit_key")] + keys, works)
        found.append({"command": command, "started": float(started), "unit": unit, "project": project})
    return found


_booted = []


def _boot_time():
    """When the system started, or in a container its first process; 0 where that cannot be told."""
    if not _booted:
        if machine.MACOS:
            found = re.search(r"sec = ([0-9]+)", machine.tool("sysctl", "-n", "kern.boottime", timeout=PS_SECONDS))
            at = float(found.group(1)) if found else 0.0
        else:
            found = re.search(r"^btime ([0-9]+)$", machine._text("proc/stat"), re.MULTILINE)
            at = float(found.group(1)) if found else 0.0
            first = machine.stat_fields(1) if store._in_container() else None
            if at and first:
                at += int(first[19]) / os.sysconf("SC_CLK_TCK")
        if not at:
            return 0.0
        _booted.append(at)
    return _booted[0]


def look(now, known=()):
    """What can be read now, as watchbill_sessions.observe takes it. known: the sessions known before."""
    agents, why = _agents()
    listed = agents or []
    known = [s for s in known if isinstance(s, dict)]
    pids = {e["pid"] for e in listed} | {s["pid"] for s in known if type(s.get("pid")) is int and 0 < s["pid"] < 2 ** 31}
    alive = {pid for pid in pids if _running(pid)}
    helper = {pid for pid, words in _arguments(alive).items() if pid in alive and _is_print(words)} if alive else set()
    ids = [e["sessionId"] for e in listed]
    ids = list(dict.fromkeys(ids + [s["id"] for s in known if isinstance(s.get("id"), str)]))
    failures = {}
    for sid in ids:
        mark = _mark(sid, "failure")
        if mark:
            failures[sid] = {"kind": mark.get("kind"), "at": mark.get("at")}
    runs = {sid: found for sid, found in ((sid, _runs(sid, now)) for sid in ids) if found}
    typed = {e["sessionId"] for e in listed if _typed(e)}
    booted = _boot_time()
    ends = {}  # last: see the module's docstring
    for sid in ids:
        at = _mark(sid, "end").get("at")
        if isinstance(at, (int, float)):
            ends[sid] = at
    return {"agents": agents, "why": why, "alive": alive, "helper": helper, "typed": typed, "ends": ends,
            "failures": failures, "runs": runs, "booted": booted}


# ==== selftest ====

def selftest():
    global AGENTS_SECONDS
    failed, ran = [], [0]

    def check(name, ok, said=""):
        ran[0] += 1
        if not ok:
            failed.append("%s: %r" % (name, said))

    before = dict(os.environ)
    children, seconds = [], AGENTS_SECONDS

    def put(path, text, mode=0o600):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.chmod(path, mode)

    def git(repo, *args):
        subprocess.run(["git", "-C", repo, "-c", "user.name=Ana", "-c", "user.email=ana@example.com", "-c",
                        "maintenance.auto=false", "-c", "gc.auto=0", *args], check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)

    def repository(path, url=None, files=(), default="main"):
        """A repository whose origin's default branch holds the files, as a fetch would have left it."""
        os.makedirs(path)
        git(path, "init", "-q", "-b", "main")
        for name, text in files:
            put(os.path.join(path, name), text)
        git(path, "add", "-A")
        git(path, "commit", "-q", "--allow-empty", "-m", "x")
        if url:
            git(path, "remote", "add", "origin", url)
        if default:
            git(path, "update-ref", "refs/remotes/origin/" + default, "HEAD")
        return path

    def fresh():
        _projects.clear()
        _asking.clear()

    def settle():
        for thread in list(_asking.values()):
            thread.join(10)

    try:
        with tempfile.TemporaryDirectory(prefix="watchbill-read-") as tmp:
            tmp = os.path.realpath(tmp)
            for name in list(os.environ):
                if name.startswith(("GIT_", "CLAUDE", "AI_")) or name == "DEV_CONTAINER_MODE":
                    del os.environ[name]
            user = os.path.join(tmp, "user")
            bin_, home = os.path.join(tmp, "bin"), os.path.join(tmp, "dev-workflows")
            os.makedirs(user)
            os.environ.update(HOME=user, WATCHBILL_TEST_HOME=home, PATH=bin_ + os.pathsep + before.get("PATH", os.defpath),
                              GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", AI_MACHINE_NAME="workstation",
                              ANTHROPIC_API_KEY="secret-1", GITHUB_TOKEN="secret-2")

            # addresses
            for url in ("https://u:p@h.example/team/x.git", "git@H.example:team/x.git", "ssh://git@h.example/team/x",
                        "ssh://git@h.example:22/team/x.git/", "https://h.example:443/team/x?token=secret#y",
                        "https://oauth2:ghp_secret@h.example/team/x", "h.example:/team/x"):
                check("one address for %s" % url, address_of(url) == "h.example/team/x", address_of(url))
            for url, wanted in (("https://h.example/x.git", "h.example/x"), ("git@h.example:x.git", "h.example/x"),
                                ("ssh://git@h.example/x", "h.example/x"), ("https://h.example:8443/x", "h.example:8443/x"),
                                ("https://u:p@ss@h.example/x", "h.example/x"), ("git://[::1]/x.git", "[::1]/x")):
                check("the address of %s" % url, address_of(url) == wanted, address_of(url))
            for url in ("/home/ana/x.git", "../x", "file:///home/ana/x", "https://ana:se/cret@h.example/x", "ext::sh -c x",
                        "C:\\x", "", "https:///x"):
                check("no address for %r" % url, address_of(url) is None, address_of(url))

            # project.yml
            good = 'id: lantern-1\nname: "Lantern"  # the shop\nkey: LAMP # short\nother: 1\n  id: no\n# id: no\n'
            check("the keys of project.yml", parse_project(good) == {"id": "lantern-1", "name": "Lantern", "key": "LAMP"}, parse_project(good))
            full = "\ufeffid: 'a#1'\r\nname: Lantern # x\r\nkey: LAMP\r\nserver: https://board.example\r\napproval: admin\r\n"
            check("all five", parse_project(full) == {"id": "a#1", "name": "Lantern", "key": "LAMP",
                  "server": "https://board.example", "approval": "admin"}, parse_project(full))
            base = "id: a\nname: b\nkey: C\n"
            got = parse_project(base + "server: https://u:p@board.example\napproval: nobody\n")
            check("a server with a password, and another approval, are left out", got == {"id": "a", "name": "b", "key": "C"}, got)
            check("a long name is cut", len(parse_project("id: a\nname: %s\nkey: C\n" % ("n" * 999))["name"]) == 300)
            for name, text in (("no id", "name: b\nkey: C\n"), ("no name", "id: a\nkey: C\n"), ("no key", "id: a\nname: b\n"),
                               ("a tab", base + "\tx: 1\n"), ("1 MB", base + "x" * 2 ** 20), ("an id of 400", "id: %s\nname: b\nkey: C\n" % ("i" * 400)),
                               ("an id with a space", "id: a b\nname: b\nkey: C\n"), ("the id ..", "id: ..\nname: b\nkey: C\n"),
                               ("an id that claims to be private", "id: addr:12\nname: b\nkey: C\n"), ("nothing", "")):
                check("project.yml does not count: " + name, parse_project(text) is None, parse_project(text))

            # the project of a specs folder
            ids, made = [], []
            for i, url in enumerate(("https://u:pw@h.example/team/lantern-specs.git", "git@h.example:team/lantern-specs.git",
                                     "ssh://git@h.example/team/lantern-specs")):
                got = project_of(repository(os.path.join(tmp, "form%d" % i), url), 100.0) or {}
                ids.append(got.get("id"))
                made.append(got)
            wanted = "addr:" + hashlib.sha256(b"h.example/team/lantern-specs").hexdigest()
            check("without project.yml", made[0] == {"id": wanted, "name": "lantern", "address": "h.example/team/lantern-specs"}, made[0])
            check("the three forms give one id", ids == [wanted] * 3, ids)
            yml = "id: p-77\nname: Orchard shop\nkey: ORCH\n"
            specs = repository(os.path.join(tmp, "orchard"), "git@h.example:team/orchard-specs.git", [(".dev-workflows/project.yml", yml)])
            got = project_of(specs, 100.0)
            check("project.yml on the default branch", got == {"id": "p-77", "name": "Orchard shop", "key": "ORCH", "address": "h.example/team/orchard-specs",
                  "was": "addr:" + hashlib.sha256(b"h.example/team/orchard-specs").hexdigest()}, got)
            for i, ref in enumerate(("HEAD", "master")):
                other = repository(os.path.join(tmp, "ref%d" % i), "git@h.example:t/r.git", [(".dev-workflows/project.yml", yml)],
                                   default="trunk" if ref == "HEAD" else "master")
                if ref == "HEAD":
                    git(other, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
                check("the default branch as origin/%s" % ref, (project_of(other, 100.0) or {}).get("id") == "p-77")
            deep = repository(os.path.join(tmp, "mono"), "git@h.example:t/mono.git", [("docs/specs/.dev-workflows/project.yml", yml)])
            check("a specs folder below its repository's top", project_of(os.path.join(deep, "docs", "specs"), 100.0)["id"] == "p-77")
            tree = repository(os.path.join(tmp, "tree"), "git@h.example:t/tree.git")
            put(os.path.join(tree, ".dev-workflows", "project.yml"), yml)
            check("one in the working tree alone does not count", project_of(tree, 100.0)["name"] == "tree")
            huge = repository(os.path.join(tmp, "huge"), "git@h.example:t/huge.git", [(".dev-workflows/project.yml", yml + "#" * 2 ** 20)])
            check("one of 1 MB does not count", project_of(huge, 100.0)["name"] == "huge")

            git(tree, "remote", "set-url", "origin", "git@h.example:t/moved.git")
            check("git is asked once a minute", project_of(tree, 159.0)["address"] == "h.example/t/tree")
            check("and again after it", project_of(tree, 160.0)["address"] == "h.example/t/moved")

            local = repository(os.path.join(tmp, "Bookstore-specs"), default=None)
            got = project_of(local, 100.0)
            check("without a remote", got == {"id": "addr:" + hashlib.sha256(b"local:Bookstore-specs\0workstation").hexdigest(),
                  "name": "Bookstore", "address": "local:Bookstore-specs"}, got)
            os.environ["AI_MACHINE_NAME"] = "mini"
            fresh()
            check("two machines' folders of one name do not meet", project_of(local, 100.0)["id"] != got["id"])
            os.environ["AI_MACHINE_NAME"] = "workstation"
            bare = os.path.join(tmp, "Bookstore")
            os.makedirs(bare)
            check("a folder that is no repository", project_of(bare, 100.0)["address"] == "local:Bookstore")
            check("no folder, no project", project_of(os.path.join(tmp, "none"), 100.0) is None)

            broken = repository(os.path.join(tmp, "broken"), "git@h.example:t/broken.git")
            project_of(broken, 100.0)
            put(os.path.join(broken, ".git", "config"), "[oops\n")
            check("a repository git cannot read keeps what it said", project_of(broken, 200.0)["address"] == "h.example/t/broken")
            fresh()
            check("and is never taken for one without a remote", project_of(broken, 200.0) is None)

            # the Epic and the PRD
            tree = os.path.join(tmp, "units")
            where = os.path.join(tree, "specifications", "PRD-LAMP-4-shop")
            epic = os.path.join(where, "EPIC-LAMP-4-05-export")
            put(os.path.join(where, "prd.md"), "---\nkey: LAMP-4\n---\n# LAMP-4: The shop\n")
            put(os.path.join(epic, "epic.md"), "---\n# not this\n---\n```\n# nor this\n```\n## nor this\n# [LAMP-4-05] Export of reading lists\n# later\n")
            got = unit_of(tree, ["LAMP-4", "LAMP-4-05"], "epic")
            check("the Epic's folder and its heading", got == {"key": "LAMP-4-05", "title": "Export of reading lists"}, got)
            check("the PRD of the same keys", unit_of(tree, ["LAMP-4-05", "LAMP-4"], "prd") == {"key": "LAMP-4", "title": "The shop"})
            check("a PRD's key names no Epic", unit_of(tree, ["LAMP-4"], "epic") is None)
            put(os.path.join(epic, "epic.md"), "# Export of lists\n")
            os.utime(os.path.join(epic, "epic.md"), (5, 5))
            check("a changed document is read again", unit_of(tree, ["LAMP-4-05"], "epic")["title"] == "Export of lists")
            put(os.path.join(where, "EPIC-LAMP-4-06", "notes.md"), "x")
            check("a folder of exactly that name, with no epic.md", unit_of(tree, ["LAMP-4-06"], "epic") == {"key": "LAMP-4-06", "title": ""})
            put(os.path.join(tree, "specifications", "a", "b", "c", "EPIC-LAMP-9", "epic.md"), "# deep\n")
            check("no deeper than 3 levels", unit_of(tree, ["LAMP-9"], "epic") is None)
            put(os.path.join(tmp, "outside", "EPIC-LAMP-8", "epic.md"), "# outside\n")
            os.symlink(os.path.join(tmp, "outside"), os.path.join(tree, "specifications", "link"))
            check("no link is followed", unit_of(tree, ["LAMP-8"], "epic") is None)
            os.makedirs(os.path.join(where, "EPIC-LAMP-4-07"))
            os.symlink(os.path.join(tmp, "outside", "EPIC-LAMP-8", "epic.md"), os.path.join(where, "EPIC-LAMP-4-07", "epic.md"))
            check("not for the document either", unit_of(tree, ["LAMP-4-07"], "epic") == {"key": "LAMP-4-07", "title": ""})
            os.makedirs(os.path.join(tree, "specifications", "EPIC-LAMP-4-06-copy"))
            check("a key that names two folders names none", unit_of(tree, ["LAMP-4-06"], "epic") is None)
            check("keys of another form", unit_of(tree, [None, "..", "*"], "epic") is None and unit_of(os.path.join(tmp, "none"), ["LAMP-4"], "prd") is None)

            # the list, from a stand-in claude
            def claude(script):
                put(os.path.join(bin_, "claude"), "#!/bin/sh\n" + script + "\n", 0o755)

            answer = os.path.join(tmp, "answer")
            stand_in = 'test "$1 $2" = "agents --json" || exit 9\nenv > "%s"\ncat "%s"' % (os.path.join(tmp, "env"), answer)
            claude(stand_in)
            sleeper = subprocess.Popen([sys.executable, "-I", "-c", "import sys; print(1, flush=True); sys.stdin.read()"],
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            printer = subprocess.Popen([sys.executable, "-I", "-c", "import sys; print(1, flush=True); sys.stdin.read()", "-p"],
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            ended = subprocess.Popen([sys.executable, "-I", "-c", "pass"])
            ended.wait()
            children.extend((sleeper, printer))
            sleeper.stdout.readline(), printer.stdout.readline()

            def entry(sid, process, name="", **more):
                return dict({"sessionId": sid, "pid": process.pid, "kind": "interactive", "cwd": "/w", "name": name,
                             "status": "busy", "startedAt": 1000}, **more)

            listed = [entry("s-1", sleeper, "S1D2 tests"), entry("s-2", printer, "Fix the login")]
            put(answer, json.dumps(listed + [3, "x", {"pid": 1}, {"sessionId": "x"}, {"sessionId": "x", "pid": True}]))
            got = look(100.0, [])
            check("the list, without entries of another form", got["agents"] == listed and got["why"] is None, got)
            check("which run, and which is a -p run", got["alive"] == {sleeper.pid, printer.pid} and got["helper"] == {printer.pid}, got)
            with open(os.path.join(tmp, "env")) as fh:
                env = fh.read()
            check("claude gets no secret", "secret" not in env and "HOME=" + user in env and "AI_MACHINE_NAME" not in env, env)
            check("nothing of them yet", got["ends"] == got["failures"] == got["runs"] == {}, got)
            check("the boot time is the system's", 0 < got["booted"] < time.time(), got["booted"])
            if not machine.MACOS:
                with open("/proc/stat") as fh:
                    btime = float(re.search(r"^btime (\d+)", fh.read(), re.M).group(1))
                check("and btime, on a host", got["booted"] == btime or store._in_container(), got["booted"])
            for words, wanted in ((["claude", "-p"], True), (["claude", "--print", "x"], True), (["claude", "--", "-p"], False),
                                  (["claude", "say -p"], False), (["claude", "--permission-mode"], False), (["-p"], False)):
                check("a -p run: %r" % words, _is_print(words) is wanted)

            # a typed name
            def record(process, **value):
                put(os.path.join(user, ".claude", "sessions", "%d.json" % process.pid), json.dumps(value))

            check("a place makes a name typed, and no record makes a title", got["typed"] == {"s-1"}, got["typed"])
            record(printer, sessionId="s-2", name="Fix the login", nameSource="user")
            check("typed by its record", look(101.0, [])["typed"] == {"s-1", "s-2"})
            for name, value in (("Claude's own", dict(sessionId="s-2", name="Fix the login", nameSource="auto")),
                                ("another session's", dict(sessionId="s-9", name="Fix the login", nameSource="user")),
                                ("of another name", dict(sessionId="s-2", name="old", nameSource="user")),
                                ("with no source", dict(sessionId="s-2", name="Fix the login"))):
                record(printer, **value)
                check("a title where the record is " + name, look(101.0, [])["typed"] == {"s-1"})
            put(os.path.join(user, ".claude", "sessions", "%d.json" % printer.pid), "{")
            check("or damaged", look(101.0, [])["typed"] == {"s-1"})
            os.environ["CLAUDE_CONFIG_DIR"] = os.path.join(tmp, "config")
            put(os.path.join(tmp, "config", "sessions", "%d.json" % printer.pid), json.dumps(dict(sessionId="s-2", name="Fix the login", nameSource="user")))
            check("the record is in Claude's folder", look(101.0, [])["typed"] == {"s-1", "s-2"})
            del os.environ["CLAUDE_CONFIG_DIR"]

            # marks and processes of sessions known before
            store.save("marks", "s-1.end", {"at": 50.0})
            store.save("marks", "s-old.failure", {"at": 60.0, "kind": "rate_limit"})
            store.save("marks", "s-none.end", {"at": 70.0})
            known = [{"id": "s-old", "pid": ended.pid}, {"id": "../x", "pid": -1}, "junk"]
            got = look(102.0, known)
            check("marks of the listed and the known", got["ends"] == {"s-1": 50.0} and got["failures"] == {"s-old": {"kind": "rate_limit", "at": 60.0}}, got)
            check("a process that has ended is not alive", ended.pid not in got["alive"] and -1 not in got["alive"], got["alive"])
            sleeper.kill()
            for _ in range(200):
                if not _running(sleeper.pid):
                    break
                time.sleep(0.01)
            check("nor one that nobody has waited for", not _running(sleeper.pid))

            # the run records
            def run_record(sid, command, **more):
                value = dict(state.new(command, session=sid), specs=specs, keys=["ORCH-010", "ORCH-010-02"],
                             started="2027-01-01T10:00:00Z")
                value.update(more)
                state.save(sid, command, value)

            put(os.path.join(specs, "specifications", "PRD-ORCH-010-lists", "EPIC-ORCH-010-02-export", "epic.md"), "# ORCH-010-02: Export\n")
            run_record("s-2", "/design", commit_key="ORCH-010-02")
            run_record("s-2", "/fix", protects=False)
            run_record("s-old", "/ready")
            fresh()
            project = {"id": "p-77", "name": "Orchard shop", "key": "ORCH"}
            got = look(103.0, known)
            first = got["runs"].get("s-2") or [{}]
            check("a run, before git has answered", [r.get("command") for r in first] == ["design"] and first[0]["project"] is None, got["runs"])
            settle()
            got = look(104.0, known)["runs"]
            run = (got.get("s-2") or [{}])[0]
            check("a run: bare command, start, Epic", (run.get("command"), run.get("started"), run.get("unit")) ==
                  ("design", 1798797600.0, {"key": "ORCH-010-02", "title": "Export"}), got)
            check("and its project", {k: run["project"][k] for k in project} == project, run)
            check("a command that works on nothing has no unit, and a known session has its runs",
                  [(r["command"], r["unit"]) for r in got.get("s-old", [])] == [("ready", None)], got)
            check("a run that no longer protects is left out", len(got["s-2"]) == 1, got)

            # what cannot be read
            for name, script, wanted in (("garbage", "echo '{oops'", "no list"), ("no list", "echo '{}'", "no list"),
                                         ("exit 1", "echo '[]'; exit 1", "exit code 1")):
                claude(script)
                got = look(105.0, known)
                check(name + ": no list, and why", got["agents"] is None and wanted in (got["why"] or ""), got["why"])
            check("the known are still asked about", got["alive"] == set() and "s-old" in got["runs"], got)
            check("claude is killed after 8 seconds", seconds == 8)
            AGENTS_SECONDS = 0.5
            pidfile = os.path.join(tmp, "grandchild")
            claude('sleep 30 & echo $! > "%s"\nsleep 30' % pidfile)
            started = time.time()
            got = look(106.0, [])
            check("a hang: no list, and why", got["agents"] is None and got["why"] == "claude agents did not answer within 0.5 seconds"
                  and time.time() - started < 5, got["why"])
            with open(pidfile) as fh:
                grandchild = int(fh.read())
            for _ in range(200):
                if not _running(grandchild):
                    break
                time.sleep(0.01)
            check("with all it started", not _running(grandchild))
            AGENTS_SECONDS = seconds

            os.unlink(os.path.join(bin_, "claude"))
            os.environ["PATH"] = bin_
            globals()["PLACES"], places = (), PLACES
            try:
                got = look(107.0, [])
                check("no claude at all", got["agents"] is None and got["why"] == "claude was not found", got)
                put(os.path.join(tmp, "elsewhere", "claude"), "#!/bin/sh\necho '[]'\n", 0o755)
                os.environ["CLAUDE_CODE_EXECPATH"] = os.path.join(tmp, "elsewhere", "claude")
                check("claude where CLAUDE_CODE_EXECPATH says", look(108.0, [])["agents"] == [])
            finally:
                globals()["PLACES"] = places
                os.environ["PATH"] = bin_ + os.pathsep + before.get("PATH", os.defpath)
    finally:
        AGENTS_SECONDS = seconds
        for child in children:
            child.kill()
            child.wait()
        os.environ.clear()
        os.environ.update(before)

    for line in failed:
        print("FAIL " + line)
    print("watchbill_read selftest: %d/%d passed" % (ran[0] - len(failed), ran[0]))
    return 1 if failed else 0


def main(argv):
    if argv != ["--selftest"]:
        print("usage: watchbill_read.py --selftest", file=sys.stderr)
        return 2
    return selftest()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
