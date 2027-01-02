#!/usr/bin/env python3
"""watchbill_read.py — all the Watchbill reporter reads of the sessions and of what they work on.

  watchbill_read.py --selftest

The reporter's other scripts load it by path.

look(now, known) gives what watchbill_sessions.observe takes, known being the sessions known before and their ends, all
that observe last returned of both: the folder of a session that has just ended is read on for as long as its end is told.

  agents    what `claude agents --json` lists, less the entries with no session id or process; None where it cannot be
            read, and why says why in words for a person
  alive     of the processes listed and known, those that run
  helper    of those, the runs that a program started: Claude Code's record of the session has an entrypoint that begins with
            sdk, or -p or --print stands among the arguments, before any --
  typed     the listed sessions whose name a person typed, in each entry that has the id: it opens with a place, or Claude Code's record of the session,
            sessions/<pid>.json in its folder, has a nameSource in TYPED. All else is Claude's title
  starts    {id: at} of the marks that the SessionStart hook left of the listed and known sessions
  ends      {id: at} of their end marks
  failures  {id: {"kind", "at"}} of their StopFailure marks
  runs      {id: [{"command", "started", "unit", "project", "specs"}]} of the run records specs-git.py keeps
            (specs_git_state.py), without those that no longer protect their run; specs is the folder as the record has
            it, or "". unit is {"key", "title", "found"}, found saying whether the key's folder stands in these specs: of
            a run that began long ago, that shows which repository it is on. project is what the folder gave when it was read after the run had begun, and None until then: the
            folder may hold another repository than it did for the run before
  projects  {specs folder: {"project", "tip", "moved"}}, the last reading of each folder that this process has read, the one read
            last at the end. tip is the age of that copy of project.yml: the commit time of the ref it was read from, or a
            later one among the commits before it, so that a clock that was wrong makes no newer copy look older; None
            where there is no such ref. moved is when that ref came to stand there on this machine, by its reflog, or None:
            a clone made after a branch was put back holds an old commit, and is right. A reading that fails changes nothing. Read again are the folders of the runs and of
            the known: project.yml counts as it is now for a session whose run is over too
  changes   {id: [[when], [folder]]} of the files that a listed or known session changed last, by time, as the hook noted it
            (hooks/watchbill-mark.sh)
  drawn     {id: [when, the folder]} that the status line drew last for it
  runs_read [until when changes and drawn were read whole, when the runs had been read after them]
  places    {folder: [when git was asked last, when it answered last, what tells the place from others, its name]} of the
            folders of the last hour's changes, of the sessions, of drawn and of the runs' specs, as far as this process knows
            them. One that is gone by now keeps what it was. Git is asked again for a folder that was changed a minute after
            its answer, for each of them once a run has begun after it, and else after PLACE_SECONDS; in the background, for
            each session and each specs folder in a thread of its own
  gone      those of these folders that were not there when they were looked up last
  open      {id: [[command, when it started]]} of the run records of the sessions that were closed, {"id", "parted": True}
            among the known. Of those nothing else is read
  booted    when the system started; in a container, its first process
  unlisted  how many sessions in a terminal run here that the list has not had for a minute, which observe does not take

The list is read first, then the processes, and the end marks last: the other way round, a session that ends between two
reads would be dead without a mark. `claude` gets PATH, HOME, CLAUDE_CONFIG_DIR, LANG and TMPDIR and nothing else, and is
killed after 8 seconds with all it started. No call of look reads a specs folder, whose mount may not answer: the project
and the unit are read in the background. Until then the project is None, and the unit has its key and an empty title. An
Epic command's run has no unit at all until then, unless one of its keys goes on from another (ORCH-010-02 of ORCH-010):
the run may be on a PRD, whose key must not be told as an Epic's. A title, and that a key was found, is given with the
project of its own repository alone.

project_of(specs) is the project a specs folder belongs to. Its address is one form of all the ways to write origin's
URL (address_of), or local:<folder name> where there is no remote, and its id is then `addr:` and the SHA-256 of that
address, with the machine's name added for a folder without a remote. Where .dev-workflows/project.yml stands on origin's
default branch, as the last fetch left it, that file gives the id, name, key, server and approval, and the other id is
`was`. Without it the name is the last part of the address without `-specs`, `.specs` or `_specs`, or the part before it
where that is just `specs`. git runs through git-read.py, fetches nothing, and is asked once a minute for each folder, and
once after a run began there; after a reading that failed, 20 seconds later.

place_of is where a folder lies: the repository's address, or its folder where it has no remote, and its name, the last part
of the one or the other; a worktree has those of its repository. For a folder in no repository the last part of its path
stands for it. The person's home folder in git is no repository here, and its name, which mostly is their user name, is "".
What lies below Claude Code's own folder, ~/.claude or CLAUDE_CONFIG_DIR, is marked (OWN in watchbill_repos.py), also where
it is a link into another repository. Whether a name may be sent is not judged here.

unit_of(specs, keys, kind) finds the Epic or PRD folder of a run's keys below specifications/ and its title.

project.yml, a folder's name and a heading are what another person wrote: data, cut to the contract's limits.

--selftest exits 0 when every case passes and 1 otherwise. Python standard library only, 3.9 on, Linux and macOS.
"""

from __future__ import annotations

import bisect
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

HERE = os.path.dirname(os.path.abspath(__file__))
TYPED = frozenset(("user",))  # measured on Claude Code 2.1.358: a name given by --name; one Claude made up says "auto"
AGENTS_SECONDS = 8
PS_SECONDS = 3
UNLISTED_SECONDS = 60  # for so long a session has to be missing from the list
SCAN_SECONDS = 15      # how often the processes are looked through for one
GIT_SECONDS = 5
UNIT_SECONDS = 5      # how often the document of a run's Epic or PRD is looked at again
FOLDERS_SECONDS = 60  # how long the list of a specs tree's folders stands
USUAL_PORTS = ("", "22", "80", "443", "9418")
PROJECT_SECONDS = 60  # how long what git said of a specs folder stands
AGAIN_SECONDS = 20    # when it is asked again after a reading that failed
PLACE_SECONDS = 600   # how long what git said of a session's folder stands
MOST_CHANGES = 2000   # of a session, that are kept
MOST_PLACES = 5000    # folders known at a time, beside those of this round
ENVIRONMENT = ("PATH", "HOME", "CLAUDE_CONFIG_DIR", "LANG", "TMPDIR")  # all that claude gets: no secret
PLACES = ("~/.local/bin/claude", "/opt/homebrew/bin/claude", "/usr/local/bin/claude")
MOST_PROJECT_BYTES = 16 * 1024
MOST_COMMITS = 1000  # of a ref, whose times are looked at
MOST_HEAD = 64 * 1024
DEPTH, MOST_FOLDERS = 3, 5000
DEFAULTS = ("refs/remotes/origin/HEAD", "refs/remotes/origin/main", "refs/remotes/origin/master")
PROJECT_KEYS = ("id", "name", "key", "server", "approval")
SPECS_ENDINGS = ("-specs", ".specs", "_specs")
GIT_HERE = ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE", "GIT_NAMESPACE")  # what points git elsewhere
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
repos = sessions.repos
git_read = _load("git-read")
state = _load("specs_git_state")
state.root = lambda: os.path.join(store.home(), "specs-git")  # HOME as the reporter has it; a self-test moves it

# ==== where a repository lives ====

def address_of(url):
    """One form for all the ways to write one repository, host/path; None for what names no other machine."""
    url = url.strip()
    found = URL_RE.fullmatch(url)
    if found:
        rest = found.group(1)
        authority = re.split("[/?#]", rest, maxsplit=1)[0]
        host, tail = authority.rpartition("@")[2], rest[len(authority):]
        path = re.split("[?#]", tail, maxsplit=1)[0]
        port = re.search(r":([0-9]*)$", host)
        if port:
            host, port = host[:port.start()], port.group(1)
            port = "" if port in USUAL_PORTS else ":" + port
    else:
        found = SCP_RE.fullmatch(url) if "://" not in url and "::" not in url.split("[")[0] else None
        if not found:
            return None
        host, path, port, tail = found.group(1), found.group(2), None, found.group(2)
    if "@" in host or "@" in tail:
        return None  # a part of a user or a password may be left: nothing here says where it ends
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

_projects = {}  # the specs folder, as it was given: (when git was asked, what it gave last {"project", "tip", "moved"} or None, when that was)
_asking = {}    # the specs folder: the thread that asks


def _git(read, *args):
    """(exit code, output) of one inert read."""
    done = git_read.run(read, *args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=GIT_SECONDS)
    return done.returncode, done.stdout.decode("utf-8", "surrogateescape")


def _object(read, name):
    """The id of the object, or None where git has none; NotRun where that cannot be told. 1 is git's answer for one that is not there."""
    code, out = _git(read, "rev-parse", "--verify", "--quiet", name)
    if code not in (0, 1):
        raise git_read.NotRun("git cannot look up %s" % name)
    return out.strip() if code == 0 else None


def _tip(read, commit):
    """The latest commit time among the commit and those before it: its own, where every clock was right."""
    times = [int(line) for line in _git(read, "rev-list", "--max-count=%d" % MOST_COMMITS, "--format=%ct", commit)[1].split("\n") if line.isdigit()]
    if not times:
        raise git_read.NotRun("git cannot read the time of a commit")
    return float(max(times))


def _moved(read, ref):
    """When the ref came to stand where it stands on this machine, or None where no reflog says it. origin/HEAD has one of
    its own, which says when the clone was made."""
    times = []
    for name in {ref, _git(read, "rev-parse", "--symbolic-full-name", ref)[1].strip() or ref}:
        found = re.search(r"@\{([0-9]+)\}", _git(read, "log", "-g", "--max-count=1", "--date=unix", "--format=%gd", name, "--")[1])
        times += [float(found.group(1))] if found else []
    return max(times, default=None)


def default_of(read):
    """(the ref of origin's default branch, as the last fetch left it, and its commit), or (None, None)."""
    for ref in DEFAULTS:
        commit = _object(read, ref + "^{commit}")
        if commit:
            return ref, commit
    return None, None


def project_blob(read, commit):
    """The id of the commit's project.yml, or None where it holds none. NotRun where that cannot be told: of a folder that the
    clone lacks, as one without trees does after a fetch, rev-parse says the same as of a file that is not there."""
    blob = _object(read, commit + ":./.dev-workflows/project.yml")
    if not blob:
        code, out = _git(read, "ls-tree", commit, "--", ".dev-workflows/project.yml")
        if code or out:
            raise git_read.NotRun("git cannot read the folder of project.yml")
    return blob


def project_at(read, commit):
    """(whether the commit holds a project.yml, what parse_project makes of it). NotRun where it cannot be read."""
    blob = project_blob(read, commit)
    if not blob:
        return False, None
    code, size = _git(read, "cat-file", "-s", blob)
    if code or not size.strip().isdigit():
        raise git_read.NotRun("git cannot read project.yml")
    if int(size) > MOST_PROJECT_BYTES:
        return True, None
    code, text = _git(read, "cat-file", "blob", blob)
    if code:
        raise git_read.NotRun("git cannot read project.yml")
    return True, parse_project(text)


def _of_default(read):
    """(project.yml as origin's default branch holds it, or None where it is not there; the tip of that branch and when it
    moved, or None and None where there is none). NotRun where they cannot be read."""
    ref, commit = default_of(read)
    if not commit:
        return None, (None, None)
    age = _tip(read, commit), _moved(read, ref)  # of one commit, also where a fetch comes between
    return project_at(read, commit)[1], age


def _top_of(folder):
    """The folder itself or the nearest one above it that has a .git, or None."""
    while not os.path.exists(os.path.join(folder, ".git")):
        if os.path.dirname(folder) == folder:
            return None
        folder = os.path.dirname(folder)
    return folder


def _in_repository(folder):
    return _top_of(folder) is not None


def _repository(folder):
    """(git's read of the folder, or None where it is in no repository; its address; the `addr:` id of that address). An
    exception where git does not read a repository that is there: it would pass for one without a remote."""
    env = {k: v for k, v in os.environ.items() if k not in GIT_HERE}
    read = url = None
    try:
        read = git_read.inert(folder, env=env, timeout=GIT_SECONDS)
        code, out = _git(read, "remote", "get-url", "origin")
        if code not in (0, 2) and _in_repository(folder):  # 2: there is no such remote
            raise git_read.NotRun("git does not read this repository")
        url = out.strip() if code == 0 else None
    except git_read.NotRun:
        if _in_repository(folder):
            raise
        read = None
    address = address_of(url) if url else None
    if address is not None:
        return read, address, _id_of(address)
    address = "local:" + (os.path.basename(folder) or "specs")[:290]
    return read, address, _id_of(address + "\0" + (machine.machine_name() or socket.gethostname()))


def _address_now(folder):
    return _repository(os.path.realpath(folder))[1]


def _read_copy(folder):
    """{"project", "tip", "moved"} of the folder, asked of git now. None where it is no folder; an exception where it cannot be read."""
    folder = os.path.realpath(folder)
    try:
        if not stat.S_ISDIR(os.stat(folder).st_mode):
            return None
    except (FileNotFoundError, NotADirectoryError):
        return None
    read, address, own = _repository(folder)
    shared, (tip, moved) = None, (None, None)
    try:
        if read:
            shared, (tip, moved) = _of_default(read)
    except git_read.NotRun:
        if _in_repository(folder):
            raise
    if shared:
        return {"project": dict(shared, was=own, address=address), "tip": tip, "moved": moved}
    return {"project": {"id": own, "name": name_of(address), "address": address}, "tip": tip, "moved": moved}


def name_of(address):
    """The name a project has where no project.yml gives one, of its repository's address (address_of, or local:<folder>)."""
    host, *parts = address.split("/")
    name = parts[-1] if parts else host.partition(":")[2] or host
    if name.lower() == "specs" and len(parts) > 1:  # many owners call it just that
        name = parts[-2]
    name = "".join(c for c in name if c.isprintable())
    ending = next((e for e in SPECS_ENDINGS if name.endswith(e)), "")
    return name[:len(name) - len(ending)][:300] or "specs"


def _stale(held, now, seconds):
    return held is None or not 0 <= now - held[0] < seconds


def _ask(specs, now):
    try:
        copy = _read_copy(specs)
    except Exception:
        copy = None
    _, held, at = _projects.get(specs) or (None, None, None)
    _projects[specs] = (now, copy, now) if copy else (now, held, at)  # it could not be read: what was read before stands


def project_of(specs, now=None):
    """The project of a specs folder, or None. Asks git, at most once a minute for each folder."""
    now = time.time() if now is None else now
    if _stale(_projects.get(specs), now, PROJECT_SECONDS):
        _ask(specs, now)
    copy = _projects[specs][1]
    return dict(copy["project"]) if copy else None


def _start(threads, specs, work, now):
    """A thread for the specs folder, unless the one before still reads: one that hangs is not started a second time."""
    thread = threads.get(specs)
    if not (thread and thread.is_alive()):
        thread = threads[specs] = threading.Thread(target=work, args=(specs, now), daemon=True)
        thread.start()


def _project_soon(specs, now, began=None):
    """The project as it was last read, asking again in the background where that is due: a round never waits. With began,
    when a run began: None until it was read after that, and it is asked for at once."""
    held = _projects.get(specs)
    failed = held is not None and held[0] != held[2]
    if _stale(held, now, AGAIN_SECONDS if failed else PROJECT_SECONDS) or began is not None and held[0] < began <= now:
        _start(_asking, specs, _ask, now)
    if not held or not held[1] or began is not None and held[2] < began:
        return None
    return dict(held[1]["project"])


# ==== the Epic or PRD a run is on ====

_documents = {}  # the document: ((its time, its size), its key, its first heading)
_found_folders = {}  # the specs folder: (when it was listed, the folders, whether all of them)
_units = {}      # (the specs folder, the keys, the kind): (when it was read, the unit, the address the folder had then)
_wanted = {}     # the specs folder: what is still to be read of it
_reading = {}    # the specs folder: the thread that reads


def _folders(top):
    """(the folders below top, DEPTH levels deep, no link followed; whether these are all)."""
    level, found = [top], []
    for _ in range(DEPTH):
        below = []
        for folder in level:
            try:
                with os.scandir(folder) as entries:
                    inside = sorted(e.path for e in entries if e.is_dir(follow_symlinks=False) and not e.name.startswith("."))
            except OSError:
                continue
            if len(found) + len(inside) > MOST_FOLDERS:
                return found + inside[:MOST_FOLDERS - len(found)], False
            found += inside
            below += inside
        level = below
    return found, True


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


def _document(text):
    """(the key of the frontmatter or "", the first heading of the first level outside it and outside fenced blocks)."""
    lines, key = text.lstrip("\ufeff").split("\n"), ""
    if lines[0].strip() == "---":
        closing = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), 0)
        for line in lines[1:closing]:
            if line.startswith("key:"):
                key = _value(line[4:])
        lines = lines[closing + 1:]
    fence = None
    for line in lines:
        mark = re.match(r" {0,3}(```|~~~)", line)
        if mark:
            fence = None if fence == mark.group(1) else fence or mark.group(1)
        elif fence is None and line.startswith("# "):
            return key, line[2:].strip()
    return key, ""


def _read_document(path):
    """_document of the file, ("", "") where there is none that can be read; kept while its time and size stay."""
    try:
        held = os.lstat(path)
    except OSError:
        return "", ""
    stamp = (held.st_mtime_ns, held.st_size)
    if path not in _documents or _documents[path][0] != stamp:
        data = _bytes_of(path, MOST_HEAD)
        _documents[path] = (stamp, _document((data or b"").decode("utf-8", "replace")))
    return _documents[path][1]


def _title(heading, key):
    title = re.sub(r"^\[?%s\]?(\s*[:\u2013\u2014|-]\s*|\s+|$)" % re.escape(key), "", heading)
    return "".join(c for c in title if c.isprintable()).strip()[:300]


def unit_of(specs, keys, kind, now=None):
    """{"key", "title", "found"} of the one folder below specifications/ that one of the keys names, as an Epic's or a PRD's;
    None where none does. A folder is a key's where its name begins with EPIC- or PRD- and the key, and its document's
    `key:` is that key; where the document has none, the name decides, and a key that only begins a longer one (LAMP-4 of
    LAMP-4-05) does not name it. A key that names two folders names none, and after a search that stopped at its limit no
    folder is the only one: no title, and not found."""
    now = time.time() if now is None else now
    prefix, document = ("EPIC", "epic.md") if kind == "epic" else ("PRD", "prd.md")
    keys = [k for k in keys if isinstance(k, str) and KEY_RE.fullmatch(k) and len(k) <= 100]
    if not keys:
        return None
    held = _found_folders.get(specs)
    if _stale(held, now, FOLDERS_SECONDS):
        top = os.path.join(specs, "specifications")
        folders, whole = ([], True) if os.path.islink(top) else _folders(top)
        held = _found_folders[specs] = (now, folders, whole)
    _, folders, whole = held
    for key in keys:
        begins = re.compile(r"%s-%s(-.*)?" % (prefix, re.escape(key)), re.DOTALL)
        named = re.compile(r"%s-%s(-(?![0-9]+(-|$)).*)?" % (prefix, re.escape(key)), re.DOTALL)
        found = []
        for path in folders:
            name = os.path.basename(path)
            if begins.fullmatch(name) and os.path.isdir(path) and not os.path.islink(path):  # the list can be a minute old
                own, heading = _read_document(os.path.join(path, document))
                if own == key if own else named.fullmatch(name):
                    found.append(heading)
        if found and not whole:
            return {"key": key, "title": "", "found": False}
        if len(found) == 1:
            return {"key": key, "title": _title(found[0], key), "found": True}
    return None


def _likely(keys, kind):
    """The unit until the folder is read: its key and no title. An Epic's key is the one that goes on from another of the
    run's keys; where none does, the run may be on a PRD, and there is none yet."""
    if kind == "epic":
        keys = [k for k in keys if any(k.startswith(other + "-") for other in keys)]
    return {"key": keys[0], "title": "", "found": False} if keys else None


def _read_units(specs, now):
    """What is wanted of the folder now, read once. What is wished for meanwhile waits for the next thread, which comes
    with a time of its own: else a slow folder would be read with the first one for ever, and its list never renewed."""
    for query in tuple(_wanted.pop(specs, ())):
        try:
            unit = unit_of(specs, query[1], query[2], now)
            _, held, address = _units.get(query) or (None, None, None)
            copy = (_projects.get(specs) or (None, None))[1]
            if unit and (unit != held or not copy or address != copy["project"]["address"]):  # git is asked for a new title alone
                address = _address_now(specs)
            _units[query] = (now, unit, address)
        except Exception:  # what was read before stands
            pass


def _unit_soon(specs, keys, kind, now, project=None):
    """The unit as it was last read, reading again in the background where that is due. Without its title, and not found,
    where it was read in another repository than that of the project: the folder holds another one by now."""
    keys = tuple(dict.fromkeys(k for k in keys if isinstance(k, str) and KEY_RE.fullmatch(k) and len(k) <= 100))
    query = (specs, keys, kind)
    held = _units.get(query)
    if keys and _stale(held, now, UNIT_SECONDS):
        _wanted.setdefault(specs, set()).add(query)
        _start(_reading, specs, _read_units, now)
    if held is None:
        return _likely(keys, kind)
    if held[1] and project and held[2] != project["address"]:
        return dict(held[1], title="", found=False)
    return dict(held[1]) if held[1] else None


# ==== what a session has changed, and where ====

_changed = {}  # a session's id: (where its file was read to, when it changed something, the folders of these changes)
_places = {}   # a folder: (when git was asked, what it gave last [what tells the place from others, its name] or None, when that was)
_tops = {}     # the top folder of a repository: (when git was asked, what it said: [what tells it from others, its name], or None)
_gone = set()  # the folders that were not there when they were looked up last
_unplaced = {}  # a session's id, or a specs folder: {a folder that is still to be looked up: how old an answer may be}
_placing = {}  # the same: the thread that asks


def _is_change(entry):
    return (isinstance(entry, list) and len(entry) == 2 and type(entry[0]) in (int, float) and 0 < entry[0] < 1e12
            and isinstance(entry[1], str) and entry[1].startswith("/") and "\0" not in entry[1])


def _changes(sid):
    """[[when], [folder]] of the session's last changes, by time: the hooks that note them run side by side."""
    at, times, folders = _changed.get(sid) or (None, [], [])
    try:
        new, at = store.lines("edits", sid, at)
    except ValueError:  # a session id that can name no file
        return [[], []]
    if new:
        try:
            entries = json.loads(b"[" + b",".join(new) + b"]")
        except (ValueError, RecursionError):  # one of them is damaged
            entries = []
            for line in new:
                try:
                    entries.append(json.loads(line))
                except (ValueError, RecursionError):
                    pass
        # one text for each folder: what compares them by the thousand in every round is then quick
        several = sorted((entry[0], sys.intern(entry[1])) for entry in entries if _is_change(entry))
        if several and times and several[0][0] < times[-1]:
            several, times, folders = sorted([*zip(times, folders), *several]), [], []
        times, folders = (times + [one[0] for one in several])[-MOST_CHANGES:], (folders + [one[1] for one in several])[-MOST_CHANGES:]
    _changed[sid] = at, times, folders
    return [times, folders]


def _drawn(sid):
    """[when, the folder] that the status line drew last for the session, or None."""
    try:
        snapshot = store.load("status", sid) or {}
        at, folder = snapshot["at"], snapshot["input"]["workspace"]["current_dir"]
    except (ValueError, KeyError, TypeError):
        return None
    return [at, folder] if type(at) in (int, float) and isinstance(folder, str) and os.path.isabs(folder) and "\0" not in folder else None


def _is(path, other):
    """Whether the two real paths are one folder; on a Mac upper and lower case can differ."""
    return path.casefold() == other.casefold()


def _home():
    return os.path.realpath(os.path.expanduser("~"))


def _is_own(*paths):
    """Whether one of the paths of a folder, as it was given and the real one, lies in Claude Code's own folder, by that one's
    path as it is given or the real one: what is in there can be a link to somewhere else."""
    for own in (os.path.join(os.path.expanduser("~"), ".claude"), os.environ.get("CLAUDE_CONFIG_DIR")):
        for top in (os.path.normpath(own), os.path.realpath(own)) if own else ():
            if any((path + "/").casefold().startswith(top.casefold() + "/") for path in paths):
                return True
    return False


def _repository_of(top):
    """[what tells the repository from others, its name] of the one whose .git stands in the folder top, or [] where that is
    the person's home folder or a worktree of it. An exception where git does not read it."""
    if _is(top, _home()):
        return []
    read, address, _ = _repository(top)
    if read is None:
        raise git_read.NotRun("git finds no repository")
    code, out = _git(read, "rev-parse", "--show-toplevel", "--absolute-git-dir", "--git-common-dir")
    said = out.split("\n")
    if code or len(said) != 4:
        raise git_read.NotRun("git does not say where the repository is")
    tree, own, common = (os.path.realpath(os.path.join(top, path)) for path in said[:3])
    if own != common:  # a worktree
        tree = os.path.dirname(common) if os.path.basename(common).startswith(".") else common
    if _is(tree, _home()):
        return []
    if "/" in address and len(address) < 300:  # one that was cut has lost its name
        return [repos.REPOSITORY + address, urllib.parse.unquote(address.rpartition("/")[2])]
    name = os.path.basename(tree)
    return [repos.REPOSITORY + common, name[:-len(".git")] if tree == common and name.endswith(".git") else name]


def place_of(folder, now, since):
    """([what tells the folder's place from others, its name], when that was so), or None where there is no such folder, or
    git did not read its repository a moment ago; an exception where it does not now. An answer on the repository that is not
    older than since stands, so that git runs once a minute for it and not for each of its folders."""
    if not os.path.isdir(folder):
        return None
    real = os.path.realpath(folder)
    top, at, place = _top_of(real), now, []
    if top is not None:
        at, place = _tops.get(top) or (None, None)
        if at is None or at > now or (at < since if place is not None else now - at >= AGAIN_SECONDS):
            try:
                at, place = _tops[top] = now, _repository_of(top)
            except Exception:
                _tops[top] = now, None
                raise
        if place is None:
            return None
    key, name = place or ("folder " + real, "" if real == "/" or _is(real, _home()) else os.path.basename(os.path.normpath(folder)))
    return [repos.OWN + key if _is_own(os.path.normpath(folder), real) else key, name], at


def _ask_places(sid, now):
    for folder, since in tuple(_unplaced.pop(sid, {}).items()):
        try:
            found = place_of(folder, now, since)
        except Exception:
            found = None
        if found or os.path.isdir(folder):
            _gone.discard(folder)
        else:
            _gone.add(folder)
        _, held, at = _places.get(folder) or (None, None, None)
        _places[folder] = (found[1], *found) if found else (now, held, at)


def _place_soon(sid, folder, now, since):
    """Has git asked for the folder where it was not since then, or PLACE_SECONDS ago; after an answer that failed, 20 seconds later."""
    asked, _, learned = _places.get(folder) or (None, None, None)
    if asked is not None and 0 <= now - asked < (AGAIN_SECONDS if asked != learned else PLACE_SECONDS if asked >= since else 0):
        return
    wanted = _unplaced.setdefault(sid, {})
    wanted[folder] = max(since, now - PLACE_SECONDS, wanted.get(folder, 0))


def _look_for_places(sid, folders, changes, runs, now):
    """The folders whose place the session's judgment needs, asked for in the background where that is due. sid: the
    session, or whatever else has a thread of its own for it."""
    began = max((run["started"] + 1 for run in runs), default=0)
    times, changed = changes
    # a change waits for its place no longer than PLACED_SECONDS: those of the last rounds need one that is new enough
    hour, lately = (bisect.bisect_right(times, now - seconds) for seconds in (repos.HOUR, 2 * repos.PLACED_SECONDS))
    wanted = dict.fromkeys(changed[hour:lately], 0)
    wanted.update((folder, max(at - repos.PLACED_SECONDS, began if at >= began else 0)) for at, folder in zip(times[lately:], changed[lately:]))
    for folder in folders:
        if isinstance(folder, str) and os.path.isabs(folder) and "\0" not in folder:
            wanted[folder] = max(wanted.get(folder, 0), began)
    for folder, since in wanted.items():
        _place_soon(sid, folder, now, since)
    if sid in _unplaced:
        _start(_placing, sid, _ask_places, now)
    return wanted


# ==== the sessions ====

def _claude():
    """The claude program, or None."""
    places = [shutil.which("claude"), os.environ.get("CLAUDE_CODE_EXECPATH")] + [os.path.expanduser(p) for p in PLACES]
    return next((p for p in places if p and os.path.isfile(p) and os.access(p, os.X_OK)), None)


def _agents():
    """(what Claude Code lists, None), or (None, why not)."""
    program = _claude()
    if program is None:
        return None, "claude was not found"
    env = {name: os.environ[name] for name in ENVIRONMENT if name in os.environ}
    try:
        code, out = machine.run_out([program, "agents", "--json"], AGENTS_SECONDS, env=env, cwd=os.path.expanduser("~"))
    except machine.TooMuch:
        return None, "claude agents printed more than 4 MB"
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
    return [e for e in listed if isinstance(e, dict)], None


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
            out = machine.run_out([shutil.which("ps") or "/bin/ps", "-ww", "-o", "pid=", "-o", "args=", "-p", listed],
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
            with open(os.path.join(machine.ROOT, "proc", str(pid), "cmdline"), "rb") as fh:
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


def _record(entry):
    """Claude Code's own record of the listed session, or {}: it is named by the process id alone, so one that another
    process has left says nothing."""
    folder = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    try:
        record = json.loads((_bytes_of(os.path.join(folder, "sessions", "%d.json" % entry["pid"]), 1 << 20) or b"").decode("utf-8"))
        return record if record["sessionId"] == entry["sessionId"] else {}
    except (ValueError, KeyError, TypeError, RecursionError):
        return {}


def _typed(entry, record):
    """Whether a person typed the session's name."""
    name = entry.get("name")
    if not isinstance(name, str) or not name:
        return False
    source = record.get("nameSource")
    return bool(sessions.split_name(name)[0]) or record.get("name") == name and isinstance(source, str) and source in TYPED


def _by_sdk(record):
    """Whether a program started it: `cli` is a person's terminal, an editor has a name of its own, and `claude -p` and the
    SDKs have names that begin with sdk."""
    return isinstance(record.get("entrypoint"), str) and record["entrypoint"].startswith("sdk")


def _mark(sid, kind):
    try:
        return store.load("marks", "%s.%s" % (sid, kind)) or {}
    except ValueError:  # a session id that can name no file
        return {}


def _records(sid):
    """The run records of a session (specs_git_state.py), each read by itself: a damaged one is passed over, and so are
    one that a re-run left behind and a file of a name that no record has (`fix copy.json`)."""
    if not state.SESSION_RE.fullmatch(sid):
        return []
    folder = os.path.join(state.root(), sid)
    try:
        files = os.listdir(folder)
    except OSError:
        return []
    found, earlier = [], {}
    for file in sorted(files):
        path = os.path.join(folder, file)
        if not state._FILE_RE.fullmatch(file) or not os.path.isfile(path):
            continue
        try:
            record = state.load(sid, None, at=path)
            if not record or not all(isinstance(record.get(k), str) for k in ("command", "started")):
                continue
            if "\0" in str(record.get("specs")):
                continue
            for stamp in state.earlier(record):
                earlier.setdefault((record["command"], stamp), set()).add(path)
        except Exception:  # JSON nested too deep among them
            continue
        found.append((path, record))
    return [record for path, record in found if not earlier.get((record["command"], record["started"]), set()) - {path}]


def _open_runs(sid):
    """[(command, when it started, its record)] of those of the session that are open."""
    found = []
    for record in _records(sid):
        if record.get("protects") is False:
            continue  # its person declared it finished or abandoned, or a later start of the command took it over
        try:
            found.append((record["command"].lstrip("/"), float(calendar.timegm(time.strptime(record["started"], state.STAMP))), record))
        except ValueError:
            pass
    return found


_still = {}  # the id of a session that was closed: (when its folder of records changed last, what is open there)


def _still_open(sid):
    """[[command, when it started]] of the open runs of a session that was closed, or None where that cannot be told."""
    try:
        at = os.stat(os.path.join(state.root(), sid)).st_mtime_ns
    except (FileNotFoundError, NotADirectoryError):
        return []
    except OSError:
        return None
    if (_still.get(sid) or (None,))[0] != at:
        _still[sid] = at, [[command, started] for command, started, _ in _open_runs(sid)]
    return _still[sid][1]


def _runs(sid, now):
    found = []
    for command, started, record in _open_runs(sid):
        unit, project, specs = None, None, record.get("specs")
        if isinstance(specs, str) and os.path.isabs(specs):  # nothing of it is read here: a mount may not answer
            project = _project_soon(specs, now, began=started + 1)  # a record's time is in whole seconds
            works = sessions.WORKS.get(command)
            keys = record.get("keys") if isinstance(record.get("keys"), list) else []
            if works:
                unit = _unit_soon(specs, [record.get("commit_key")] + keys, works, now, project)
        found.append({"command": command, "started": started, "unit": unit, "project": project,
                      "specs": specs if isinstance(specs, str) else ""})
    return found


def _copies(folders, now):
    """What look gives as projects, asking again in the background for those of the folders where that is due."""
    for specs in folders:
        if isinstance(specs, str) and os.path.isabs(specs) and "\0" not in specs:
            _project_soon(specs, now)
    read = sorted(((at, specs, copy) for specs, (_, copy, at) in list(_projects.items()) if copy), key=lambda one: one[:2])
    return {specs: dict(copy, project=dict(copy["project"])) for _, specs, copy in read}


_booted = []


def _boot_time():
    """When the system started, or in a container its first process; 0 where that cannot be told."""
    if not _booted:
        if machine.MACOS:
            found = re.search(r"sec = ([0-9]+)", machine.tool("sysctl", "-n", "kern.boottime", timeout=PS_SECONDS))
            at = float(found.group(1)) if found else 0.0
        else:
            found = re.search(r"^btime ([0-9]+)$", machine.read_below("proc/stat"), re.MULTILINE)
            at = float(found.group(1)) if found else 0.0
            first = machine.stat_fields(1) if store.in_container() else None
            if at and first:
                at += int(first[19]) / os.sysconf("SC_CLK_TCK")
        if not at:
            return 0.0
        _booted.append(at)
    return _booted[0]


def look(now, known=()):
    """What can be read now, as watchbill_sessions.observe takes it. known: the sessions known before, and their ends."""
    began = time.monotonic()
    every, why = _agents()
    listed = [e for e in every or [] if isinstance(e.get("sessionId"), str) and e["sessionId"] and type(e.get("pid")) is int and 0 < e["pid"] < 2 ** 31]
    agents = None if every is None else listed
    known = [s for s in known if isinstance(s, dict)]
    closed, known = [s["id"] for s in known if s.get("parted") and isinstance(s.get("id"), str)], [s for s in known if not s.get("parted")]
    pids = {e["pid"] for e in listed} | {s["pid"] for s in known if type(s.get("pid")) is int and 0 < s["pid"] < 2 ** 31}
    alive = {pid for pid in pids if _running(pid)}
    helper = {pid for pid, words in _arguments(alive).items() if pid in alive and _is_print(words)} if alive else set()
    records = [(e, _record(e)) for e in listed]
    helper |= {e["pid"] for e, record in records if _by_sdk(record)}
    ids = [e["sessionId"] for e in listed]
    ids = list(dict.fromkeys(ids + [s["id"] for s in known if isinstance(s.get("id"), str)]))
    failures = {}
    for sid in ids:
        mark = _mark(sid, "failure")
        if mark:
            failures[sid] = {"kind": mark.get("kind"), "at": mark.get("at")}
    # before the runs: what was changed or drawn while a run's record was still there is of that run
    until = now + time.monotonic() - began
    living = {**{s["id"]: s.get("folder") for s in known if isinstance(s.get("id"), str) and "folder" in s}, **{e["sessionId"]: e.get("cwd") for e in listed}}
    changes = {sid: _changes(sid) for sid in living}
    drawn = {sid: found for sid, found in ((sid, _drawn(sid)) for sid in living) if found}
    runs = {sid: found for sid, found in ((sid, _runs(sid, now)) for sid in ids) if found}
    runs_read = [until, now + time.monotonic() - began]
    open_ = {sid: found for sid, found in ((sid, _still_open(sid)) for sid in closed if sid not in living) if found is not None}
    wanted = {folder for sid, folder in living.items() for folder in _look_for_places(
        sid, [folder, drawn.get(sid, [None, None])[1]], changes[sid], runs.get(sid, ()), now)}
    for specs in {run["specs"] for found in runs.values() for run in found}:  # in a thread of its own: it may be on a mount that does not answer
        wanted.update(_look_for_places(specs, [specs], [[], []], [run for found in runs.values() for run in found if run["specs"] == specs], now))
    places = {folder: [asked, learned, *place] for folder, (asked, place, learned) in list(_places.items()) if place and folder in wanted}
    gone = wanted & _gone
    for sid in set(_changed) - set(living):
        del _changed[sid]
    for sid in set(_still) - set(closed):
        del _still[sid]
    if len(_places) > MOST_PLACES:
        for folder in set(_places) - wanted:
            del _places[folder]
        _gone.intersection_update(wanted)
    folders = [run["specs"] for found in runs.values() for run in found] + [s.get("specs") for s in known]
    projects = _copies(folders, now)
    # of an id that is listed twice, every entry has to be typed: else a title Claude made up would pass for a name
    typed = {e["sessionId"] for e in listed} - {e["sessionId"] for e, record in records if not _typed(e, record)}
    booted = _boot_time()
    # the ends last: see the module's docstring
    starts, ends = ({sid: at for sid, at in ((sid, _mark(sid, kind).get("at")) for sid in ids) if isinstance(at, (int, float))} for kind in ("start", "end"))
    return {"agents": agents, "why": why, "alive": alive, "helper": helper, "typed": typed, "starts": starts, "ends": ends,
            "failures": failures, "runs": runs, "projects": projects, "changes": changes, "drawn": drawn, "runs_read": runs_read, "places": places, "gone": gone, "open": open_, "booted": booted,
            "unlisted": _unlisted(every, now)}


# ==== sessions that Claude Code does not list ====

# the first word after `claude` with which it is no session that a person talks to, and the flags that make it none
NO_SESSION = frozenset(("agents", "attach", "auth", "auto-mode", "config", "daemon", "doctor", "gateway", "import", "install", "logs", "mcp", "migrate-installer", "plugin", "plugins", "project",
                        "purge", "remote-control", "respawn", "rm", "self-hosted-agent-proxy", "self-hosted-runner", "setup-token", "stop", "ultrareview", "update", "upgrade"))
NO_SESSION_FLAGS = frozenset(("-p", "--print", "-v", "--version", "-h", "--help", "--bg", "--background", "--cloud", "--remote", "--desktop", "--init-only"))
# options that take no value: of any other the next word may be one
NO_VALUE = frozenset(("-c", "--continue", "--dangerously-skip-permissions", "--allow-dangerously-skip-permissions", "--verbose", "--bare", "--safe-mode", "--ide", "--chrome", "--no-chrome", "--restricted",
                      "--strict-mcp-config", "--enable-auto-mode", "--disable-slash-commands", "--fork-session", "--ax-screen-reader", "--allow-account-switch"))
_missing = {}  # {(process id, its start): since when no list has had it}
_scan = {}     # "at": when _unlisted was last asked; "read": (when the processes were read, what _claudes gave)


def _is_session(words):
    """Whether these are the arguments of a claude that a person talks to."""
    before = [word for word in (words[1:words.index("--", 1)] if "--" in words[1:] else words[1:]) if word]
    for word in before:
        if word.startswith(("--input-format", "--output-format")):
            return False  # for -p alone: so an SDK starts it
        # short ones can be joined, as far as they take no value: -cp is -c and -p, and -np is a name
        joined = re.match(r"-(c*)([pvh])", word) if not word.startswith("--") else None
        if word in NO_SESSION_FLAGS or joined:
            return False
    if not before:
        return True
    option = before[-2] if len(before) > 1 else "--verbose"  # what the last word can be a value of
    is_value = option.startswith("-") and "=" not in option and option not in NO_VALUE
    return not (before[0] in NO_SESSION or before[-1] in NO_SESSION and not is_value)


def _folder_of(pid):
    """The real path of Claude Code's folder for that process, or None where it cannot be told. The environment of a process
    can hold keys: two names are taken out of it, the rest is kept nowhere, and no exception leaves here with a word of it."""
    try:
        found = {}
        with open(os.path.join(machine.ROOT, "proc", str(pid), "environ"), "rb") as fh:
            for entry in fh.read().split(b"\0"):
                name, _, value = entry.partition(b"=")
                if name in (b"HOME", b"CLAUDE_CONFIG_DIR"):
                    found.setdefault(name.decode(), os.fsdecode(value))  # of two the first counts, as for the process itself
        return store.claude_folder(found)
    except Exception:
        return None


def _claudes():
    """{process id: (its start, the claude processes above it, whether it is a session of this user's in a terminal)} of
    the claude processes that /proc shows. Linux alone. A host sees those in its containers too, which have a reporter of
    their own: they have more than one number there (NSpid). Those of another account have one too, and another folder."""
    try:
        pids = [int(name) for name in os.listdir(os.path.join(machine.ROOT, "proc")) if name.isdigit()]
    except OSError:
        return {}
    table = {pid: found for pid, found in ((pid, machine.process(pid)) for pid in pids) if found}
    claudes = [pid for pid, (name, _) in table.items() if name == "claude"]
    words, found, folder = _arguments(claudes), {}, store.claude_folder(dict(os.environ, HOME=os.path.expanduser("~")))
    for pid in claudes:
        fields, above, way = table[pid][1], [], {pid}
        parent = int(fields[1])
        while parent in table and parent not in way:  # the processes were read one after the other: a number can come twice
            way.add(parent)
            if table[parent][0] == "claude":
                above.append(parent)
            parent = int(table[parent][1][1])
        try:
            mine = os.stat(os.path.join(machine.ROOT, "proc", str(pid))).st_uid == os.getuid()
        except OSError:
            continue
        spaces = re.search(r"^NSpid:(.*)$", machine.read_below("proc/%d/status" % pid, 8192), re.MULTILINE)
        alone = mine and not above and spaces is not None and len(spaces.group(1).split()) == 1
        session = alone and fields[0] != "Z" and int(fields[4]) != 0 and pid in words and _is_session(words[pid])
        found[pid] = fields[19], above, session and folder is not None and _folder_of(pid) == folder
    return found


def _unlisted(agents, now):
    """How many sessions run in this process space that Claude Code's list (None where it could not be read) has not had for
    UNLISTED_SECONDS: it keeps a file for each, named by the process id alone, and containers that share a home overwrite
    each other's. 0 where that cannot be told, and on macOS."""
    before, _scan["at"] = _scan.get("at"), now
    if agents is None or before is None or not 0 <= now - before <= sessions.GAP:
        _missing.clear()  # nobody looked meanwhile: the time begins anew
    if machine.MACOS or agents is None:
        return 0
    if "read" not in _scan or not 0 <= now - _scan["read"][0] < SCAN_SECONDS:
        _scan["read"] = now, _claudes()
    claudes = _scan["read"][1]
    listed = {entry["pid"] for entry in agents if type(entry.get("pid")) is int}
    listed |= {above for pid in listed if pid in claudes for above in claudes[pid][1]}  # it has started the one on the list
    lost = {(pid, start) for pid, (start, _, session) in claudes.items() if session and pid not in listed}
    for one in set(_missing) - lost:
        del _missing[one]
    for one in lost:
        _missing.setdefault(one, now)
    return sum(now - since >= UNLISTED_SECONDS for since in _missing.values())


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

    def git(repo, *args, at=None):
        """One git command; at: the commit time it gives."""
        env = os.environ if at is None else dict(os.environ, GIT_COMMITTER_DATE="@%d +0100" % at)
        subprocess.run(["git", "-C", repo, "-c", "user.name=Ana", "-c", "user.email=ana@example.com", "-c",
                        "maintenance.auto=false", "-c", "gc.auto=0", *args], check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, env=env)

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
        for name in ("_projects", "_asking", "_units", "_reading", "_wanted", "_found_folders", "_changed", "_places", "_tops", "_gone", "_unplaced", "_placing", "_still", "_missing", "_scan"):
            globals().get(name, {}).clear()

    def before_any_answer(now, known_):
        """What look gives while all that it reads in the background takes its time."""
        back, real = threading.Event(), _start
        globals()["_start"] = lambda threads, specs, work, at: real(threads, specs, lambda *args: back.wait(10) and work(*args), at)
        try:
            return look(now, known_)
        finally:
            back.set()
            globals()["_start"] = real

    def settle():
        for thread in list(_asking.values()) + list(globals().get("_reading", {}).values()) + list(globals().get("_placing", {}).values()):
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

            for url in ("ana:ghp_TOKEN@h.example/team/x.git", "ana:pa/ss@h.example:team/x", "https://user:p@ss/word@h.example/team/x",
                        "https://ghp_TO/KEN@h.example/team/x", "https://tok#en@h.example/x", "https://u:12?3@h.example/x"):
                check("nothing of a credential stays: %r" % url, address_of(url) is None, address_of(url))
            for url in ("http://h.example:80/team/x", "git://h.example:9418/team/x.git"):
                check("the usual port is dropped: %s" % url, address_of(url) == "h.example/team/x", address_of(url))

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
            for i, (url, wanted) in enumerate((("https://github.com/orchard/specs", "orchard"), ("git@h.example:clients/bookstore/specs.git", "bookstore"), ("git@h.example:clients/bookstore/Specs", "bookstore"),
                                               ("git@h.example:lantern-specs/specs", "lantern"), ("git@h.example:specs/specs", "specs"), ("https://h.example/specs", "specs"), ("https://h.example:8443/specs", "specs"),
                                               ("git@h.example:orchard/my-specs", "my"), ("git@h.example:orchard/specs-old", "specs-old"))):
                got = _read_copy(repository(os.path.join(tmp, "name%d" % i), url, default=None))["project"]
                check("the name of a project without an identity: %s" % url, got["name"] == wanted and got["address"] == address_of(url), got)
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
            # how old a copy is
            def commit(at, text=None):
                """A commit made at that time, fetched at once."""
                if text:
                    put(os.path.join(aged, ".dev-workflows", "project.yml"), text)
                git(aged, "add", "-A")
                git(aged, "commit", "-q", "--allow-empty", "-m", "x", at=at)
                git(aged, "update-ref", "refs/remotes/origin/main", "HEAD")

            aged = repository(os.path.join(tmp, "aged"), "git@h.example:t/aged.git", default=None)
            git(aged, "commit", "-q", "--amend", "--allow-empty", "-m", "x", at=1000000)
            check("no ref of origin: no age", _read_copy(aged) == {"project": project_of(aged, 100.0), "tip": None, "moved": None}, _read_copy(aged))
            commit(1000100)
            check("the commit time of the ref, also without project.yml", _read_copy(aged)["tip"] == 1000100.0, _read_copy(aged))
            commit(1000500, yml)
            git(aged, "commit", "-q", "--allow-empty", "-m", "not fetched", at=2000000)
            got = _read_copy(aged)
            check("with one, and not that of a commit that is not fetched", got["tip"] == 1000500.0 and got["project"]["id"] == "p-77", got)
            git(aged, "reset", "-q", "--hard", "HEAD^")
            commit(1000200, yml + "server: https://watch.example.com\n")
            got = _read_copy(aged)
            check("a clock that was behind makes no copy older than the one before it", got["tip"] == 1000500.0 and got["project"].get("server"), got)
            began = int(time.time())
            clone = os.path.join(tmp, "a-clone")
            git(tmp, "clone", "-q", aged, clone)
            got = _read_copy(clone)
            check("when the ref came to stand there: when it was cloned", got["tip"] == 1000500.0 and began <= got["moved"] <= time.time(), got)
            git(clone, "update-ref", "--create-reflog", "refs/remotes/origin/main", "HEAD^", at=began + 5000)
            check("or when it moved, back too", _read_copy(clone)["moved"] == began + 5000.0 and _read_copy(clone)["tip"] == 1000500.0, _read_copy(clone))
            git(aged, "checkout", "-q", "--orphan", "trunk")
            git(aged, "commit", "-q", "--allow-empty", "-m", "x", at=9000)
            git(aged, "update-ref", "refs/remotes/origin/trunk", "HEAD")
            git(aged, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
            check("of the ref that the copy is from", _read_copy(aged)["tip"] == 9000.0, _read_copy(aged))

            check("a repository git cannot read keeps what it said", project_of(broken, 200.0)["address"] == "h.example/t/broken")
            fresh()
            check("and is never taken for one without a remote", project_of(broken, 200.0) is None)

            lost = repository(os.path.join(tmp, "lost"), "git@h.example:t/lost.git", [(".dev-workflows/project.yml", yml)])
            fresh()
            check("the file is there", project_of(lost, 100.0)["id"] == "p-77")
            blob = subprocess.run(["git", "-C", lost, "rev-parse", "HEAD:.dev-workflows/project.yml"], check=True,
                                  stdout=subprocess.PIPE).stdout.decode().strip()
            os.unlink(os.path.join(lost, ".git", "objects", blob[:2], blob[2:]))
            got = project_of(lost, 200.0)
            check("a file that cannot be read: the last project stands", (got or {}).get("id") == "p-77", got)
            fresh()
            check("and a project never read stays None", project_of(lost, 200.0) is None, project_of(lost, 200.0))
            # the same where the folder that holds the file is missing, as in a clone without trees after a fetch
            lost = repository(os.path.join(tmp, "treeless"), "git@h.example:t/lost.git", [(".dev-workflows/project.yml", yml)])
            fresh()
            check("the folder is there", project_of(lost, 100.0)["id"] == "p-77")
            tree = subprocess.run(["git", "-C", lost, "rev-parse", "HEAD:.dev-workflows"], check=True, stdout=subprocess.PIPE).stdout.decode().strip()
            os.unlink(os.path.join(lost, ".git", "objects", tree[:2], tree[2:]))
            got = project_of(lost, 200.0)
            check("a folder that cannot be read: the last project stands", (got or {}).get("id") == "p-77", got)

            # the Epic and the PRD
            tree = os.path.join(tmp, "units")
            where = os.path.join(tree, "specifications", "PRD-LAMP-4-shop")
            epic = os.path.join(where, "EPIC-LAMP-4-05-export")
            put(os.path.join(where, "prd.md"), "---\nkey: LAMP-4\n---\n# LAMP-4: The shop\n")
            put(os.path.join(epic, "epic.md"), "---\n# not this\n---\n```\n# nor this\n```\n## nor this\n# [LAMP-4-05] Export of reading lists\n# later\n")
            got = unit_of(tree, ["LAMP-4", "LAMP-4-05"], "epic", 1100.0)
            check("the Epic's folder and its heading", got == {"key": "LAMP-4-05", "title": "Export of reading lists", "found": True}, got)
            check("the PRD of the same keys", unit_of(tree, ["LAMP-4-05", "LAMP-4"], "prd", 1200.0) == {"key": "LAMP-4", "title": "The shop", "found": True})
            check("a PRD's key names no Epic", unit_of(tree, ["LAMP-4"], "epic", 1300.0) is None)
            put(os.path.join(epic, "epic.md"), "# Export of lists\n")
            os.utime(os.path.join(epic, "epic.md"), (5, 5))
            check("a changed document is read again", unit_of(tree, ["LAMP-4-05"], "epic", 1400.0)["title"] == "Export of lists")
            put(os.path.join(where, "EPIC-LAMP-4-06", "notes.md"), "x")
            check("a folder of exactly that name, with no epic.md", unit_of(tree, ["LAMP-4-06"], "epic", 1500.0) == {"key": "LAMP-4-06", "title": "", "found": True})
            put(os.path.join(tree, "specifications", "a", "b", "c", "EPIC-LAMP-9", "epic.md"), "# deep\n")
            check("no deeper than 3 levels", unit_of(tree, ["LAMP-9"], "epic", 1600.0) is None)
            put(os.path.join(tmp, "outside", "EPIC-LAMP-8", "epic.md"), "# outside\n")
            os.symlink(os.path.join(tmp, "outside"), os.path.join(tree, "specifications", "link"))
            check("no link is followed", unit_of(tree, ["LAMP-8"], "epic", 1700.0) is None)
            os.makedirs(os.path.join(where, "EPIC-LAMP-4-07"))
            os.symlink(os.path.join(tmp, "outside", "EPIC-LAMP-8", "epic.md"), os.path.join(where, "EPIC-LAMP-4-07", "epic.md"))
            check("not for the document either", unit_of(tree, ["LAMP-4-07"], "epic", 1800.0) == {"key": "LAMP-4-07", "title": "", "found": True})
            os.makedirs(os.path.join(tree, "specifications", "EPIC-LAMP-4-06-copy"))
            check("a key that names two folders names none", unit_of(tree, ["LAMP-4-06"], "epic", 1900.0) is None)
            check("keys of another form", unit_of(tree, [None, "..", "*"], "epic", 2000.0) is None and unit_of(os.path.join(tmp, "none"), ["LAMP-4"], "prd", 2100.0) is None)

            numbers = os.path.join(tmp, "numbers")
            put(os.path.join(numbers, "specifications", "PRD-ACME-1-2024", "prd.md"), "---\nkey: ACME-1\n---\n# ACME-1: 2024\n")
            put(os.path.join(numbers, "specifications", "PRD-ACME-1-2024", "EPIC-LAMP-4-2027-roadmap", "epic.md"), "---\nkey: 'LAMP-4'  # x\n---\n# Roadmap\n")
            put(os.path.join(numbers, "specifications", "EPIC-LAMP-4-05-export", "epic.md"), "---\nkey: LAMP-4-05\n---\n# Export\n")
            put(os.path.join(numbers, "specifications", "EPIC-LAMP-4-06", "epic.md"), "# no key\n")
            check("a title that begins with a number: the document's key decides", unit_of(numbers, ["LAMP-4"], "epic", 100.0) == {"key": "LAMP-4", "title": "Roadmap", "found": True}
                  and unit_of(numbers, ["ACME-1"], "prd", 100.0) == {"key": "ACME-1", "title": "2024", "found": True}, unit_of(numbers, ["LAMP-4"], "epic", 100.0))
            put(os.path.join(numbers, "specifications", "EPIC-LAMP-7-x", "epic.md"), "---\nkey: LAMP-8\n---\n# Other\n")
            check("a document with another key is not that folder's", unit_of(numbers, ["LAMP-7"], "epic", 200.0) is None)
            check("the folder list is kept for a minute", unit_of(numbers, ["LAMP-7"], "epic", 200.0) is None and
                  put(os.path.join(numbers, "specifications", "EPIC-LAMP-7", "epic.md"), "# Seven\n") is None and
                  unit_of(numbers, ["LAMP-7"], "epic", 259.0) is None and (unit_of(numbers, ["LAMP-7"], "epic", 260.0) or {}).get("title") == "Seven")
            os.rename(os.path.join(numbers, "specifications", "EPIC-LAMP-7"), os.path.join(numbers, "gone"))
            check("a folder that is gone since it was listed is not found", unit_of(numbers, ["LAMP-7"], "epic", 261.0) is None, unit_of(numbers, ["LAMP-7"], "epic", 261.0))
            globals()["MOST_FOLDERS"], most = 2, MOST_FOLDERS
            try:
                fresh()
                got = unit_of(numbers, ["LAMP-4-05"], "epic", 300.0)
            finally:
                globals()["MOST_FOLDERS"] = most
            check("a search that stopped at its limit calls no key unique, and none found", got == {"key": "LAMP-4-05", "title": "", "found": False}, got)

            # the list, from a stand-in claude
            def claude(script):
                """Written by a process of its own. A thread of this one can start git at any moment, and for an instant that
                child holds what is open for writing here: the script could then not be started, `Text file busy`."""
                subprocess.run(["sh", "-c", 'mkdir -p "${2%/*}" && printf "%s" "$1" > "$2" && chmod 755 "$2"', "sh", "#!/bin/sh\n" + script + "\n", os.path.join(bin_, "claude")], check=True)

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
            check("nothing of them yet", got["ends"] == got["starts"] == got["failures"] == got["runs"] == {}, got)
            check("the boot time is the system's", 0 < got["booted"] < time.time(), got["booted"])
            if not machine.MACOS:
                with open("/proc/stat") as fh:
                    btime = float(re.search(r"^btime (\d+)", fh.read(), re.M).group(1))
                check("and btime, on a host", got["booted"] == btime or store.in_container(), got["booted"])
            for words, wanted in ((["claude", "-p"], True), (["claude", "--print", "x"], True), (["claude", "--", "-p"], False),
                                  (["claude", "say -p"], False), (["claude", "--permission-mode"], False), (["-p"], False)):
                check("a -p run: %r" % words, _is_print(words) is wanted)

            # a session that the list does not have
            made_up, real_root = os.path.join(tmp, "system"), machine.ROOT

            SECRET = "made-up-secret-of-a-process"

            def process(pid, *words, name="claude", parent=1, tty=34817, spaces="7", state_="S", start=500, env=(("HOME", user),)):
                given = (("ANTHROPIC_API_KEY", SECRET),) + env + (("X_HOME", "/x"), ("LAST", "CLAUDE_CONFIG_DIR=/x"))
                for file, text in (("environ", "".join("%s=%s\0" % one for one in given)),("stat", "%d (%s) %s %d %d %d %d 0 0 %s\n" % (pid, name, state_, parent, pid, pid, tty, " ".join(["0"] * 12 + [str(start)] + ["0"] * 5))),
                                   ("status", "Name:\t%s\n%s" % (name, "NSpid:\t%s\n" % spaces if spaces else "")), ("cmdline", "\0".join(("claude",) + words) + "\0")):
                    put(os.path.join(made_up, "proc", str(pid), file), text)

            def without(pid):
                shutil.rmtree(os.path.join(made_up, "proc", str(pid)))

            def on_list(*pids):
                return [{"sessionId": "s-%d" % pid, "pid": pid} for pid in pids]

            def counts(start, seconds, agents, step=5):
                """What is counted in each round of so much time."""
                return [_unlisted(agents, at) for at in range(start, start + seconds, step)]

            if not machine.MACOS:
                machine.ROOT = made_up
                try:
                    process(1, name="tini", parent=0, tty=0)
                    for pid, words in ((20, ()), (21, ("--dangerously-skip-permissions", "fix the login")), (22, ("-n", "mcp")), (23, ("--resume", "x", "--", "-p")),
                                       (24, ("-np",)), (25, ("-rp",)), (26, ("--model", "opus", "-n", "agents")), (27, ("-c", "--", "mcp")), (28, ("--unknown", "mcp")), (29, ("-c", "explain mcp"))):
                        process(pid, *words)
                        count = counts(1000, 130, [])
                        check("a session that the list does not have: %r" % (words,), count[:12] == [0] * 12 and set(count[13:]) == {1}, count)
                        check("one that has it again: not counted from that moment on", counts(1130, 60, on_list(pid)) == [0] * 12)
                        check("nor before a minute has passed without it", counts(1190, 60, []) == [0] * 12 and counts(1250, 30, [])[-1] == 1)
                        without(pid)
                        check("nor once it is over", counts(1280, 60, [])[-1] == 0)
                    for name, words, more in (("-p", ("-p", "x"), {}), ("a run by an SDK", ("--output-format", "stream-json", "--verbose", "--input-format", "stream-json"), {}), ("the same in one word", ("--output-format=stream-json",), {}), ("--print behind another word", ("--model", "opus", "--print"), {}), ("agents", ("agents",), {}), ("mcp", ("mcp", "serve"), {}), ("--version", ("--version",), {}),
                                              ("-cp", ("-cp", "x"), {}), ("-pc", ("-pc", "x"), {}), ("agents behind an option and its value", ("--model", "opus", "agents"), {}), ("one behind an option without a value", ("--dangerously-skip-permissions", "doctor"), {}),
                                              ("one behind a value that is joined", ("--model=opus", "mcp"), {}), ("-cv", ("-cv",), {}),
                                              ("remote-control", ("remote-control",), {}), ("no terminal", (), {"tty": 0}), ("one of another program", (), {"name": "sleep"}), ("one that has ended", (), {"state_": "Z"}),
                                              ("one in a container, seen from its host", (), {"spaces": "4711\t7"}), ("one of which that cannot be told", (), {"spaces": ""})):
                        process(20, *words, **more)
                        count = counts(2000, 200, [])
                        check("no session: %s" % name, set(count) == {0}, count)
                        without(20)
                    process(20)
                    process(30, name="bash", parent=20)
                    process(31, parent=30)
                    check("one below another is no session of its own", counts(3000, 120, on_list(20))[-1] == 0)
                    check("and one that has started the session on the list is none either", counts(3200, 120, on_list(31))[-1] == 0)
                    check("but both unlisted are one", counts(3400, 120, [])[-1] == 1)
                    process(50, name="bash", parent=51)
                    process(51, name="bash", parent=50)
                    process(52, parent=51)
                    check("numbers that were used again between two readings make no circle", 52 in _claudes())
                    for pid in (50, 51, 52):
                        without(pid)
                    process(40)
                    check("two are two", counts(3520, 120, [])[-1] == 2)
                    count = counts(3640, 30, None) + counts(3670, 60, []) + counts(3730, 30, [])
                    check("a list that cannot be read says nothing, and the minute begins anew", count[:18] == [0] * 18 and count[-1] == 2, count)
                    count = counts(3760, 30, []) + counts(3900, 60, []) + counts(3960, 30, [])
                    check("nor does the time that the machine slept", count[:6] == [2] * 6 and count[6:18] == [0] * 12 and count[-1] == 2, count)
                    without(40)
                    process(40, start=900)
                    count = counts(3990, 60, [])
                    check("another process with the number of one that is gone has a minute of its own", 1 in count and count[-1] == 1, count)
                    real, os.getuid = os.getuid, lambda: real() + 1
                    try:
                        check("another user's are not looked at", set(counts(5000, 120, [])) == {0})
                    finally:
                        os.getuid = real
                    for pid in (20, 30, 31, 40):
                        without(pid)

                    # two accounts on one machine, each with a folder, a list and a reporter of its own
                    other, usual = os.path.join(tmp, "other-account"), os.path.join(user, ".claude")
                    os.makedirs(other)
                    os.symlink(other, os.path.join(tmp, "link-to-other"))
                    at = [10000]

                    def after_two_minutes(agents):
                        """What the reporter with this environment counts in the end, having begun anew."""
                        at[0] += 1000
                        return counts(at[0], 120, agents)[-1]

                    process(20)
                    process(21, env=(("HOME", user), ("CLAUDE_CONFIG_DIR", other)))
                    check("each on the list of its own account: the one reporter misses none", after_two_minutes(on_list(20)) == 0)
                    os.environ["CLAUDE_CONFIG_DIR"] = other + "/"
                    check("nor does the other one", after_two_minutes(on_list(21)) == 0)
                    check("which misses its own", after_two_minutes([]) == 1)
                    for name, env, wanted in (("the folder by a link", (("HOME", user), ("CLAUDE_CONFIG_DIR", os.path.join(tmp, "link-to-other"))), 1), ("the first of two", (("CLAUDE_CONFIG_DIR", other), ("CLAUDE_CONFIG_DIR", usual), ("HOME", user)), 1),
                                              ("another one", (("HOME", user), ("CLAUDE_CONFIG_DIR", usual)), 0), ("none", (("HOME", user),), 0), ("one that depends on where it stands", (("HOME", user), ("CLAUDE_CONFIG_DIR", "other-account")), 0)):
                        process(21, env=env)
                        check("a reporter with a folder of its own, and a process with %s" % name, after_two_minutes(on_list(20)) == wanted)
                    del os.environ["CLAUDE_CONFIG_DIR"]
                    check("as this one misses its own", after_two_minutes(on_list(21)) == 1)
                    for name, env, wanted in (("the usual folder by its name", (("HOME", "/nowhere"), ("CLAUDE_CONFIG_DIR", usual)), 1), ("an empty name", (("HOME", user), ("CLAUDE_CONFIG_DIR", "")), 1),
                                              ("another home", (("HOME", other),), 0), ("no home", (), 0), ("a home that depends on where it stands", (("HOME", "user"),), 0)):
                        process(21, env=env)
                        check("a reporter with the usual folder, and a process with %s" % name, after_two_minutes(on_list(20)) == wanted)
                    process(21)
                    os.remove(os.path.join(made_up, "proc", "21", "environ"))
                    check("an environment that cannot be read: not counted", after_two_minutes(on_list(20)) == 0)
                    os.mkdir(os.path.join(made_up, "proc", "21", "environ"))
                    check("nor one that fails", after_two_minutes(on_list(20)) == 0)
                    shutil.rmtree(os.path.join(made_up, "proc", "21"))
                    process(21, "-p")
                    opened, real_open = [], open
                    globals()["open"] = lambda path, *rest, **more: opened.append(str(path)) or real_open(path, *rest, **more)
                    try:
                        after_two_minutes(on_list(20))
                    finally:
                        del globals()["open"]
                    check("nothing of it is read where the process is no session anyway", any(path.endswith("20/environ") for path in opened) and not any(path.endswith("21/environ") for path in opened), opened[-6:])
                    held = repr([value for name, value in globals().items() if name.startswith("_") and isinstance(value, (dict, list, tuple, set, str, bytes))])
                    check("and nothing but the two is kept", SECRET not in held and "ANTHROPIC" not in held)

                    shutil.rmtree(os.path.join(made_up, "proc"))
                    check("no list of processes: nothing", set(counts(60000, 120, [])) == {0})
                    process(20)
                    check("one that the list has without the id of a session", set(counts(60500, 120, [{"pid": 20, "status": "busy"}, {"pid": "x"}])) == {0})
                finally:
                    machine.ROOT = real_root
                check("look gives their number", look(61000.0)["unlisted"] == 0)
                # a real one, in a terminal of its own
                os.symlink(shutil.which("sleep"), os.path.join(tmp, "claude"))
                code = "import fcntl, os, sys, termios; fcntl.ioctl(0, termios.TIOCSCTTY, 0); print(1, flush=True); os.execv(sys.argv[1], sys.argv[1:])"
                ours, theirs = os.openpty()
                lost = subprocess.Popen([sys.executable, "-I", "-c", code, os.path.join(tmp, "claude"), "60"], stdin=theirs, stdout=subprocess.PIPE, start_new_session=True)
                children.append(lost)
                lost.stdout.readline()
                until = time.time() + 5
                # in the midst of an exec it has its new name before its arguments and its environment
                while (machine.process(lost.pid)[0] != "claude" or _folder_of(lost.pid) is None) and time.time() < until:
                    time.sleep(0.01)
                count = _claudes().get(lost.pid)  # where a claude runs this self-test, it stands above it
                check("a real process in a terminal", count and count[2] is (not count[1]), count)
                os.close(ours), os.close(theirs)
            machine.MACOS, real = True, machine.MACOS
            try:
                check("on macOS nothing is counted", set(counts(8000, 120, [])) == {0})
            finally:
                machine.MACOS = real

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

            # what started a run, by the same record
            own = {"sleeper": sleeper.pid, "printer": printer.pid}
            for name, value, wanted in (("a person's session", dict(sessionId="s-1", entrypoint="cli"), {"printer"}), ("one in an editor", dict(sessionId="s-1", entrypoint="claude-vscode"), {"printer"}),
                                        ("a run by the SDK for Python", dict(sessionId="s-1", entrypoint="sdk-py"), {"printer", "sleeper"}), ("for TypeScript", dict(sessionId="s-1", entrypoint="sdk-ts"), {"printer", "sleeper"}),
                                        ("`claude -p`", dict(sessionId="s-1", entrypoint="sdk-cli"), {"printer", "sleeper"}), ("another session's record", dict(sessionId="s-9", entrypoint="sdk-py"), {"printer"}),
                                        ("one that does not say", dict(sessionId="s-1"), {"printer"}), ("one that says it in another form", dict(sessionId="s-1", entrypoint=["sdk-py"]), {"printer"}), ("no dict", ["sdk-py"], {"printer"})):
                put(os.path.join(user, ".claude", "sessions", "%d.json" % sleeper.pid), json.dumps(value))
                got_ = look(101.0, [])
                check("a helper run: " + name, got_["helper"] == {own[one] for one in wanted} and len(got_["agents"]) == 2, got_["helper"])
            os.unlink(os.path.join(user, ".claude", "sessions", "%d.json" % sleeper.pid))
            check("where the record is gone its arguments tell", look(101.0, [])["helper"] == {printer.pid})

            record(printer, sessionId="s-2", name="Lawsuit of client Orchard", nameSource="auto")
            put(answer, json.dumps([entry("s-2", sleeper, "S1D2 tests", status="idle"), entry("s-2", printer, "Lawsuit of client Orchard")]))
            check("one id in two processes: a title beside a typed name is no typed name", look(101.5, [])["typed"] == set(), look(101.5, [])["typed"])
            put(answer, json.dumps([entry("s-2", sleeper, "S1D2 tests"), entry("s-2", printer, "S1D3 tests")]))
            check("typed where each of them is", look(101.6, [])["typed"] == {"s-2"})
            put(answer, json.dumps(listed))

            # the end mark is read last
            real_arguments = _arguments

            def meanwhile(pids):
                store.save("marks", "s-late.end", {"at": 90.0})
                return real_arguments(pids)

            globals()["_arguments"] = meanwhile
            try:
                got = look(101.7, [{"id": "s-late", "pid": ended.pid}])
            finally:
                globals()["_arguments"] = real_arguments
            check("a mark written while the processes are read is seen", got["ends"].get("s-late") == 90.0, got["ends"])

            # ps on macOS
            asked, real_macos, real_out = [], machine.MACOS, machine.run_out
            machine.MACOS = True
            machine.run_out = lambda argv, *a, **k: asked.append(argv) or (0, "  7 claude -p\n")
            try:
                got = _arguments({7, 8})
            finally:
                machine.MACOS, machine.run_out = real_macos, real_out
            check("ps gets one -o for each column", asked[0][1:] == ["-ww", "-o", "pid=", "-o", "args=", "-p", "7,8"] and got == {7: ["claude", "-p"]}, (asked, got))

            # marks and processes of sessions known before
            store.save("marks", "s-1.end", {"at": 50.0})
            store.save("marks", "s-old.failure", {"at": 60.0, "kind": "rate_limit"})
            store.save("marks", "s-none.end", {"at": 70.0})
            store.save("marks", "s-old.start", {"at": 40.0})
            store.save("marks", "s-1.start", {"at": "x"})
            known = [{"id": "s-old", "pid": ended.pid}, {"id": "../x", "pid": -1}, "junk"]
            got = look(102.0, known)
            check("marks of the listed and the known", got["ends"] == {"s-1": 50.0} and got["failures"] == {"s-old": {"kind": "rate_limit", "at": 60.0}} and got["starts"] == {"s-old": 40.0}, got)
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
                             started="1970-01-01T00:00:50Z")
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
                  ("design", 50.0, {"key": "ORCH-010-02", "title": "Export", "found": True}), got)
            check("and its project", {k: run["project"][k] for k in project} == project, run)
            check("a command that works on nothing has no unit, and a known session has its runs",
                  [(r["command"], r["unit"]) for r in got.get("s-old", [])] == [("ready", None)], got)
            check("a run that no longer protects is left out", len(got["s-2"]) == 1, got)
            check("its specs folder, as its record has it", run.get("specs") == specs, run)

            # a run that began after the last reading
            reads, real_copy, real_time = [], _read_copy, time.time

            def counted(folder):
                reads.append(folder)
                if broken_now:
                    raise OSError("git")
                return real_copy(folder)

            def of_run(now):
                return (look(now, [])["runs"].get("s-2") or [{}])[0]

            broken_now = False
            globals()["_read_copy"] = counted
            try:
                fresh()
                run_record("s-2", "/design", commit_key="ORCH-010-02")
                of_run(103.0), settle()
                check("read after it began: its project", (of_run(104.0)["project"] or {}).get("id") == "p-77" and len(reads) == 1, reads)
                run_record("s-2", "/design", commit_key="ORCH-010-02", started="1970-01-01T00:01:45Z")  # 105
                got = look(105.5, [])
                check("a run that began since has none yet, though the folder was read", got["runs"]["s-2"][0]["project"] is None and specs in got["projects"], got["runs"])
                check("nor is it asked for in the second of its start", len(reads) == 1, reads)
                broken_now = True
                of_run(110.0), settle()
                check("it is asked for at once; a reading that fails is none", of_run(115.0)["project"] is None and len(reads) == 2, reads)
                settle()
                of_run(129.0), settle()
                check("and is not tried again in every round", len(reads) == 2, reads)
                of_run(130.0), settle()
                check("but after 20 seconds", len(reads) == 3, reads)
                broken_now = False
                of_run(171.0), settle()
                check("read: it has it", (of_run(172.0)["project"] or {}).get("id") == "p-77", reads)

                # another repository at the same path
                git(specs, "remote", "set-url", "origin", "git@h.example:ana/private-specs.git")
                epic = os.path.join(specs, "specifications", "PRD-ORCH-010-lists", "EPIC-ORCH-010-02-export", "epic.md")
                put(epic, "# ORCH-010-02: Secret rest\n")
                of_run(180.0), settle()
                got = of_run(181.0)
                check("a title of the new one never stands beside the project of the old one, nor is a key found there found here",
                      got["project"]["address"] == "h.example/team/orchard-specs" and got["unit"] == {"key": "ORCH-010-02", "title": "", "found": False}, got)
                of_run(235.0), settle(), of_run(236.0), settle()
                got = of_run(241.0)
                check("but beside its own", got["project"]["address"] == "h.example/ana/private-specs" and got["unit"]["title"] == "Secret rest", got)
                git(specs, "remote", "set-url", "origin", "git@h.example:ana/renamed-specs.git")
                of_run(300.0), settle(), of_run(301.0), settle(), of_run(307.0), settle()
                got = of_run(308.0)
                check("also where the same title stands in both", got["project"]["address"] == "h.example/ana/renamed-specs" and got["unit"]["title"] == "Secret rest", got)
            finally:
                globals()["_read_copy"] = real_copy
                settle()
                git(specs, "remote", "set-url", "origin", "git@h.example:team/orchard-specs.git")
                put(epic, "# ORCH-010-02: Export\n")
                run_record("s-2", "/design", commit_key="ORCH-010-02")
                fresh()

            # the projects, also of sessions whose run is over
            fresh()
            idle = repository(os.path.join(tmp, "idle"), "git@h.example:team/idle-specs.git", [(".dev-workflows/project.yml", yml + "server: https://watch.example.com\n")])
            over = known + [{"id": "s-idle", "pid": ended.pid, "specs": idle}, {"id": "s-none", "specs": ""}, {"id": "s-odd", "specs": 3}, {"id": "s-rel", "specs": "idle"},
                            {"id": "s-nul", "specs": "/x\0y"}, {"id": "s-gone", "specs": os.path.join(tmp, "nowhere")}]
            got = before_any_answer(1000.0, over)
            check("a folder that was not read yet is absent", got.get("projects") == {}, got.get("projects"))
            settle()
            got = look(1001.0, over).get("projects") or {}
            check("the projects of the runs and of the sessions known before, with their age", {k: p["project"].get("server") for k, p in got.items()} ==
                  {specs: None, idle: "https://watch.example.com"} and all(set(p) == {"project", "tip", "moved"} and isinstance(p["tip"], float) for p in got.values()), got)
            got = look(1001.5, known)["projects"]
            check("what this process has read is given on, for a session that went elsewhere too", set(got) == {specs, idle}, got)
            put(os.path.join(idle, ".dev-workflows", "project.yml"), yml)
            git(idle, "commit", "-q", "-a", "-m", "no server")
            look(1061.0, over)
            settle()
            check("what is not fetched does not count", look(1062.0, over)["projects"][idle]["project"].get("server") == "https://watch.example.com")
            git(idle, "update-ref", "refs/remotes/origin/main", "HEAD")
            settle()
            check("read again after a minute, not before", look(1120.0, over)["projects"][idle]["project"].get("server") == "https://watch.example.com")
            look(1122.0, over)
            settle()
            got = look(1123.0, over)["projects"][idle]
            check("a server that was taken out is gone, with no run there", got["project"]["id"] == "p-77" and "server" not in got["project"], got)
            kept = dict(_projects)
            _projects.clear()
            _projects.update({"/%s" % name: (9.0, {"project": {"id": name}, "tip": None}, at) for name, at in (("b", 5.0), ("a", 7.0), ("c", 6.0))})
            check("the folder read last comes last", list(_copies([], 10.0)) == ["/b", "/c", "/a"], _copies([], 10.0))
            _projects.clear()
            _projects.update(kept)
            put(os.path.join(idle, ".git", "config"), "[oops\n")
            look(1200.0, over)
            settle()
            check("where a later reading fails, the last one stands", look(1201.0, over)["projects"][idle] == got, got)
            os.rename(idle, idle + "-away")
            look(1270.0, over)
            settle()
            check("and where the folder is gone", look(1271.0, over)["projects"][idle] == got, got)
            os.rename(idle + "-away", idle)
            claude("exit 1")
            check("also where the list cannot be read", idle in look(1272.0, over)["projects"])
            claude(stand_in)

            # where a folder lies
            def place(folder):
                try:
                    return (place_of(folder, time.time(), time.time()) or [None])[0]
                except git_read.NotRun:
                    return "git does not read it"

            shop = os.path.join(tmp, "shop")
            api = repository(os.path.join(shop, "api-clone"), "https://ana:secret-3@h.example/team/bookstore-api.git")
            alone = repository(os.path.join(shop, "orchard-app"))
            os.makedirs(os.path.join(api, "src", "deep"))
            os.makedirs(os.path.join(shop, "notes", "old"))
            remote = [repos.REPOSITORY + "h.example/team/bookstore-api", "bookstore-api"]
            check("a repository is its address, and the last part of it", place(os.path.join(api, "src", "deep")) == place(api) == remote, place(api))
            check("no password in it", "secret" not in json.dumps(place(api)))
            check("without a remote its folder", place(alone) == [repos.REPOSITORY + os.path.join(alone, ".git"), "orchard-app"], place(alone))
            for name, url, wanted in (("a folder as its remote", os.path.join(tmp, "x", "private.git"), "orchard-app"), ("no path in its remote", "https://h.example", "orchard-app"),
                                      ("what can be a password in it", "https://ana:pa/ss@h.example/x", "orchard-app"), ("a remote whose name is cut", "https://h.example/" + "x" * 300, "orchard-app"),
                                      ("one in the other form", "git@h.example:team/orchard.app.git", "orchard.app")):
                git(alone, "remote", "add", "origin", url)
                check("a repository with " + name, (place(alone) or [""])[-1] == wanted, place(alone))
                git(alone, "remote", "remove", "origin")
            for of, name in ((api, "bookstore-api"), (alone, "orchard-app")):
                tree = os.path.join(shop, "trees", "feature-" + name)
                git(of, "worktree", "add", "-q", tree)
                check("a worktree is its repository: " + name, place(tree) == place(of) and place(of)[1] == name, place(tree))
            bare = os.path.join(shop, "lantern-firmware.git")
            git(shop, "clone", "-q", "--bare", alone, bare)
            git(bare, "remote", "remove", "origin")
            git(bare, "worktree", "add", "-q", os.path.join(shop, "trees", "of-bare"))
            check("also one of a bare one", place(os.path.join(shop, "trees", "of-bare"))[1] == "lantern-firmware", place(os.path.join(shop, "trees", "of-bare")))
            hidden = os.path.join(shop, "bookstore-web", ".bare")
            git(shop, "clone", "-q", "--bare", alone, hidden)
            git(hidden, "remote", "remove", "origin")
            git(hidden, "worktree", "add", "-q", os.path.join(shop, "bookstore-web", "main"))
            check("and of one in a hidden folder", place(os.path.join(shop, "bookstore-web", "main"))[1] == "bookstore-web", place(os.path.join(shop, "bookstore-web", "main")))
            check("a folder in no repository: the last part of its path", place(os.path.join(shop, "notes", "old") + "/") == ["folder " + os.path.join(shop, "notes", "old"), "old"],
                  place(os.path.join(shop, "notes", "old") + "/"))
            check("the folder of a .git is in its repository", place(os.path.join(api, ".git", "hooks")) == remote, place(os.path.join(api, ".git", "hooks")))
            check("no folder, no place", place(os.path.join(shop, "none")) is None and place(os.path.join(api, "none")) is None)
            check("the root has no name", place("/")[1] == "", place("/"))
            check("the home folder has none", place(user) == ["folder " + user, ""], place(user))
            os.symlink(user, os.path.join(shop, "me"))
            check("nor by another path", place(os.path.join(shop, "me"))[1] == "", place(os.path.join(shop, "me")))
            os.environ["HOME"] = os.path.join(tmp, "USER")
            check("nor where it is written otherwise, as a Mac finds it all the same", place(user) == ["folder " + user, ""], place(user))
            os.environ["HOME"] = user
            garden = os.path.join(user, "garden")
            os.makedirs(garden)
            check("a folder in it has its own", place(garden) == ["folder " + garden, "garden"], place(garden))
            git(user, "init", "-q", "-b", "main")
            git(user, "commit", "-q", "--allow-empty", "-m", "x")
            git(user, "worktree", "add", "-q", os.path.join(shop, "trees", "of-home"))
            for url in (None, "git@h.example:ana/dotfiles.git", "git@h.example:ana/User.git"):
                if url:
                    git(user, "remote", "remove", "origin") if url.endswith("User.git") else None
                    git(user, "remote", "add", "origin", url)
                got = [place(folder) for folder in (user, garden, os.path.join(shop, "trees", "of-home"))]
                check("with the home folder in git, origin %s, each is a folder in no repository" % url,
                      got == [["folder " + user, ""], ["folder " + garden, "garden"], ["folder " + os.path.join(shop, "trees", "of-home"), "of-home"]], got)
            inner = repository(os.path.join(user, "orchard-app"))
            check("and a repository below it is one", place(inner) == [repos.REPOSITORY + os.path.join(inner, ".git"), "orchard-app"], place(inner))
            shutil.rmtree(os.path.join(user, ".git"))

            # Claude Code's own folder
            claudes, other = os.path.join(user, ".claude"), os.path.join(tmp, "config")
            memory = os.path.join(claudes, "projects", "orchard", "memory")
            os.makedirs(memory)
            os.makedirs(os.path.join(other, "projects"))
            check("below Claude Code's own folder a place is marked", place(memory) == ["own folder " + memory, "memory"], place(memory))
            git(claudes, "init", "-q", "-b", "main")
            git(claudes, "remote", "add", "origin", "git@h.example:ana/dotfiles.git")
            check("in a repository too", place(memory) == place(claudes) == ["own repository h.example/ana/dotfiles", "dotfiles"], place(memory))
            os.symlink(memory, os.path.join(shop, "memory"))
            check("and by another path", place(os.path.join(shop, "memory"))[0].startswith("own "), place(os.path.join(shop, "memory")))
            os.environ["CLAUDE_CONFIG_DIR"] = other
            check("the one that CLAUDE_CONFIG_DIR names beside it", [place(folder)[0][:4] for folder in (os.path.join(other, "projects"), memory)] == ["own ", "own "], place(other))
            del os.environ["CLAUDE_CONFIG_DIR"]
            check("and no other", place(os.path.join(other, "projects"))[0].startswith("folder "), place(os.path.join(other, "projects")))
            os.makedirs(claudes + "-notes")
            check("nor one whose name begins like it", place(claudes + "-notes")[0].startswith("folder "), place(claudes + "-notes"))
            shutil.rmtree(os.path.join(claudes, ".git"))
            dots = repository(os.path.join(user, "dotfiles"), "git@h.example:ana/dotfiles.git")
            os.makedirs(os.path.join(dots, "claude", "review"))
            os.symlink(os.path.join(dots, "claude"), os.path.join(claudes, "skills"))
            linked = [place(os.path.join(claudes, "skills")), place(os.path.join(claudes, "skills", "review")), place(os.path.join(dots, "claude"))]
            own = ["own repository h.example/ana/dotfiles", "dotfiles"]
            check("a folder below it that is a link into another repository is marked, and not that repository", linked == [own, own, [own[0][4:], "dotfiles"]], linked)
            os.symlink(os.path.join(dots, "claude"), os.path.join(other, "skills"))
            os.symlink(other, os.path.join(tmp, "config-link"))
            for config, paths in ((other, (other,)), (os.path.join(tmp, "config-link"), (other, os.path.join(tmp, "config-link")))):
                os.environ["CLAUDE_CONFIG_DIR"] = config
                got = [place(os.path.join(folder, "skills")) for folder in paths]
                check("as CLAUDE_CONFIG_DIR names it, and as it is: %s" % os.path.basename(config), got == [own] * len(paths), got)
            del os.environ["CLAUDE_CONFIG_DIR"]
            os.rename(claudes, os.path.join(tmp, "claude-real"))
            os.symlink(os.path.join(tmp, "claude-real"), claudes)
            got = [place(os.path.join(folder, rest)) for folder in (claudes, os.path.join(tmp, "claude-real")) for rest in ("skills", os.path.join("projects", "orchard"))]
            check("where it is a link itself, by either path", [one[0][:4] for one in got] == ["own "] * 4, got)
            os.unlink(claudes)
            os.rename(os.path.join(tmp, "claude-real"), claudes)
            os.symlink(api, os.path.join(shop, "api-link"))
            got = [place(os.path.join(shop, "api-link", "src")), place(os.path.join(claudes, "..", "orchard-app"))]
            check("a project that is reached through a link, or past it, is not marked", got == [remote, [repos.REPOSITORY + os.path.join(inner, ".git"), "orchard-app"]], got)

            for url, wanted in (("https://h.example/team/My%20App.git", "My App"), ("https://h.example/team/b%C3%BCcher", "b\u00fccher"), ("https://h.example/team/a%2Fb", "a/b"), ("https://h.example/team/100%", "100%")):
                git(alone, "remote", "add", "origin", url)
                check("a name as it is read: %s" % url, place(alone)[1] == wanted and place(alone)[0].endswith(url.rpartition("/")[2].replace(".git", "")), place(alone))
                git(alone, "remote", "remove", "origin")
            broken = repository(os.path.join(shop, "broken"))
            put(os.path.join(broken, ".git", "config"), "[oops\n")
            check("a repository that git does not read is not taken for a folder", place(broken) == "git does not read it", place(broken))

            # what a session has changed, and where it stands
            def noted(sid, *several, end="\n"):
                path = os.path.join(home, "watchbill", "edits", sid)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "a", encoding="utf-8") as fh:
                    fh.write("".join((one if isinstance(one, str) else json.dumps(one)) + end for one in several))

            def seen_at(now, more=()):
                """look, when the threads before it are done."""
                settle()
                return look(now, more)

            fresh()
            put(answer, json.dumps([entry("s-1", sleeper, cwd=alone), entry("s-2", printer, cwd="w", status="idle")]))
            src = os.path.join(api, "src")
            noted("s-1", [4990.5, src], [4980.25, api], [4995, os.path.join(shop, "notes")])
            store.save("status", "s-1", {"at": 4999, "input": {"workspace": {"current_dir": tree}}})
            for sid, snapshot in (("s-2", {"at": 4999, "input": {"workspace": {"current_dir": "w"}}}), ("s-old", {"at": 4999, "input": 3})):
                store.save("status", sid, snapshot)
            older = known + [{"id": "s-old", "pid": ended.pid, "folder": api}, {"id": "s-gone", "how": "closed", "specs": "", "project": None}]
            noted("s-gone", [4990, "/gone"])
            got = before_any_answer(5000.0, older)
            check("the changes by time, of the sessions listed and known, and of no end", got["changes"] == {
                "s-1": [[4980.25, 4990.5, 4995], [api, src, os.path.join(shop, "notes")]], "s-2": [[], []], "s-old": [[], []]}, got["changes"])
            check("the folder drawn last", got["drawn"] == {"s-1": [4999, tree]}, got["drawn"])
            check("until when they were read, and when the runs had been", 5000 <= got["runs_read"][0] <= got["runs_read"][1] < 5005, got["runs_read"])
            check("git has not answered yet, and nobody waits for it", got["places"] == {}, got["places"])
            got = seen_at(5005.0, older)
            check("the place of each folder: of the changes, of the sessions, of the specs, and the one drawn", got["places"] == {
                folder: [5000.0, 5000.0, *place(folder)] for folder in (api, src, os.path.join(shop, "notes"), alone, tree, specs)}, got["places"])
            for name, given in (("a damaged line", '[5001.5, "/x'), ("no change", [5001]), ("a time that is none", ["5001", api]), ("true", [True, api]), ("no number", '[NaN, "/x"]'),
                                ("no whole path", [5001, "x"]), ("a path with a NUL", [5001, "/x\0y"]), ("a deep nest", "[" * 100000), ("half a character", '[5001, "/\\ud800"]')):
                noted("s-1", given)
            noted("s-1", [5001, api], [5002, src])
            noted("s-1", '[5003, "/w', end="")
            got = seen_at(5010.0)
            check("what came since, and no damaged line", got["changes"]["s-1"][0] == [4980.25, 4990.5, 4995, 5001, 5001, 5002] and got["changes"]["s-1"][1][-1] == src, got["changes"]["s-1"])
            noted("s-1", 'hole"]')
            check("one that was being written counts when it is whole", seen_at(5015.0)["changes"]["s-1"][1][-1] == "/whole")
            check("of a session that has gone nothing is kept", set(_changed) == {"s-1", "s-2"}, set(_changed))
            os.unlink(os.path.join(home, "watchbill", "edits", "s-1"))
            fresh()
            noted("s-1", *[[4000 + i, api] for i in range(2500)])
            check("the last 2000", seen_at(7000.0)["changes"]["s-1"][0] == list(range(4500, 6500)))

            # when git is asked again
            asked, real_place = [], place_of

            def counting(folder, *times):
                asked.append(folder)
                return real_place(folder, *times)

            def asks(now):
                """The folders that git is asked for in the round."""
                settle()
                del asked[:]
                seen_at(now)
                settle()
                return sorted(set(asked))

            settle()
            globals()["place_of"] = counting
            try:
                os.unlink(os.path.join(home, "watchbill", "edits", "s-1"))
                fresh()
                store.drop("status", "s-1")
                noted("s-1", [9990, api])
                check("first each of them", asks(10000.0) == sorted((alone, api, specs)), asked)
                check("then none", asks(10005.0) == [], asked)
                noted("s-1", [10050, api])
                check("nor one that is changed again within a minute", asks(10051.0) == [], asked)
                noted("s-1", [10061, api])
                check("after that the one that is changed", asks(10062.0) == [api], asked)
                run_record("s-1", "/design", started=time.strftime(state.STAMP, time.gmtime(10070)))
                check("when a run begins the session's folder, and that of its specs", asks(10072.0) == sorted((alone, specs)), asked)
                check("whose owner says which repositories others may read of", seen_at(10073.0)["places"].get(specs, [None] * 3)[2] == repos.REPOSITORY + "h.example/team/orchard-specs", _places.get(specs))
                noted("s-1", [10073, api])
                check("and one that is changed in it", asks(10074.0) == [api], asked)
                check("once", asks(10079.0) == [], asked)
                check("each of them again after ten minutes", asks(10600.0) == [] and asks(10700.0) == sorted((alone, api, specs)), asked)
                away = os.path.join(shop, "trees", "feature-bookstore-api")
                noted("s-1", [10701, away])
                asks(10702.0)
                shutil.rmtree(away)
                noted("s-1", [10801, away])
                check("a folder that is gone is asked for", asks(10802.0) == [away], asked)
                got = seen_at(10803.0)["places"]
                check("and keeps what it was", got.get(away) == [10802.0, 10702.0, *remote], got)
                check("it is not asked for in every round", asks(10807.0) == [] and asks(10830.0) == [away], asked)
                noted("s-1", [10831, os.path.join(shop, "never")])
                asks(10832.0)
                got = seen_at(10837.0)
                check("one that was never there has no place", os.path.join(shop, "never") not in got["places"], got["places"])
                check("which folders were not there when they were looked up", got["gone"] == {away, os.path.join(shop, "never")}, got["gone"])
                globals()["place_of"], real_repository, asked_of = real_place, _repository_of, []
                globals()["_repository_of"] = lambda top: asked_of.append(top) or real_repository(top)
                noted("s-1", *[[10840, folder] for folder in (api, src, os.path.join(api, "src", "deep"), broken, os.path.join(broken, ".git"))])
                fresh()
                asks(10841.0)
                check("git runs once for all folders of a repository, also where it cannot read it", sorted(asked_of) == sorted([alone, api, broken, specs]), asked_of)
                del asked_of[:]
                noted("s-1", [10890, src], [10890, os.path.join(api, "tests")])
                os.mkdir(os.path.join(api, "tests"))
                check("and not for one more of them within a minute", asks(10895.0) is not None and api not in asked_of, asked_of)
                got = seen_at(10896.0)["places"]
                check("whose place is as old as that answer", got[os.path.join(api, "tests")] == [10841.0, 10841.0, *remote], got)
                noted("s-1", [10902, src])
                check("but again after it", asks(10903.0) is not None and asked_of.count(api) == 1, asked_of)
                globals()["_repository_of"] = real_repository
                hangs = threading.Event()
                globals()["place_of"] = lambda *_: hangs.wait(5) and None
                began = time.monotonic()
                fresh()
                look(10900.0, []), look(10905.0, [])
                check("a folder that does not answer holds nobody up, and is not asked for twice at a time", time.monotonic() - began < 3 and len([t for t in threading.enumerate() if t is _placing.get("s-1")]) == 1)
                hangs.set()
            finally:
                globals()["place_of"] = real_place
                settle()
            shutil.rmtree(os.path.join(state.root(), "s-1"))
            put(answer, json.dumps(listed))

            # the runs of a session that was closed
            fresh()
            record_of = os.path.join(state.root(), "s-closed")
            run_record("s-closed", "/implement", started="1970-01-01T01:00:00Z", keys=["ORCH-010-02"])
            run_record("s-closed", "/ready", protects=False)
            away = [{"id": "s-closed", "parted": True}, {"id": "s-2", "parted": True}, {"id": "s-nothing", "parted": True}, {"id": "../x", "parted": True}]
            put(answer, json.dumps([entry("s-1", sleeper)]))
            got = look(11000.0, away)
            check("the open runs of each", got["open"] == {"s-closed": [["implement", 3600.0]], "s-2": [["design", 50.0]], "s-nothing": [], "../x": []}, got["open"])
            check("and nothing else of them", "s-closed" not in got["runs"] and "s-closed" not in got["changes"] and got["projects"] == {} and not _asking, (got["runs"], got["projects"]))
            reads, real_records = [], _records
            globals()["_records"] = lambda sid: reads.append(sid) or real_records(sid)
            try:
                check("they are read again only where something has changed there", look(11005.0, away)["open"] == got["open"] and "s-closed" not in reads, reads)
                os.unlink(os.path.join(record_of, "implement.json"))
                check("as when the record is gone", look(11010.0, away)["open"]["s-closed"] == [] and "s-closed" in reads, reads)
            finally:
                globals()["_records"] = real_records
            shutil.rmtree(record_of)
            check("or its folder", look(11015.0, away)["open"]["s-closed"] == [])
            put(answer, json.dumps(listed))

            # a damaged record is passed over by itself
            fresh()
            folder = os.path.join(state.root(), "s-2")
            run_record("s-2", "/specify", specs="/x\0y")
            put(os.path.join(folder, "deep.json"), '{"a":' * 100000)
            put(os.path.join(folder, "odd.json"), json.dumps({"version": 1, "command": "/ready", "started": [1]}))
            try:
                got = [r["command"] for r in look(104.5, known)["runs"].get("s-2", [])]
            except Exception as e:
                got = e
            check("damaged run records: the others count", got == ["design"], got)
            for name in ("specify.json", "deep.json", "odd.json"):
                os.unlink(os.path.join(folder, name))
            settle()

            # which files are run records
            with open(os.path.join(folder, "design.json"), encoding="utf-8") as fh:
                one = dict(json.load(fh), started="2027-01-01T10:00:00Z")
            put(os.path.join(folder, "design.json"), json.dumps(one))
            for name, command in (("ready copy.json", "/ready"), ("Ready.json", "/ready"), ("ready.old.json", "/ready"), (".tmp-1.json", "/ready"),
                                  ("epics.20270101T080000Z.json", "/epics"), ("scan.20270101T080000Z-2.json", "/scan")):
                put(os.path.join(folder, name), json.dumps(dict(one, command=command)))
            got = sorted(r["command"] for r in look(104.6, known)["runs"].get("s-2", []))
            check("a run record is a file whose name specs-git.py gives", got == ["design", "epics", "scan"], got)
            for name in os.listdir(folder):
                if name not in ("design.json", "fix.json"):
                    os.unlink(os.path.join(folder, name))
            settle()

            # a run that was started again
            earlier = "2027-01-01T09:00:00Z"
            put(os.path.join(folder, "design.20270101T090000Z.json"), json.dumps(dict(one, started=earlier)))
            put(os.path.join(folder, "ready.json"), json.dumps(dict(one, command="/ready", started=earlier)))

            def started():
                return sorted((r["command"], time.strftime("%H:%M", time.gmtime(r["started"]))) for r in look(104.7, known)["runs"].get("s-2", []))

            got = started()
            check("two open runs of one command both count", got == [("design", "09:00"), ("design", "10:00"), ("ready", "09:00")], got)
            put(os.path.join(folder, "design.json"), json.dumps(dict(one, started_before=[earlier, one["started"]])))
            got = started()
            check("the file that a run started again left behind does not, and neither its own start nor another command's is that file",
                  got == [("design", "10:00"), ("ready", "09:00")], got)
            run_record("s-2", "/design", commit_key="ORCH-010-02")
            for name in ("design.20270101T090000Z.json", "ready.json"):
                if os.path.exists(os.path.join(folder, name)):
                    os.unlink(os.path.join(folder, name))
            settle()

            # a specs folder on a mount that does not answer
            fresh()
            gate, hung = threading.Event(), []
            real = {name: getattr(os, name) for name in ("stat", "lstat", "scandir")}

            def hanging(call):
                def stand_in(path, *a, **k):
                    if isinstance(path, str) and path.startswith(specs) and not gate.is_set():
                        hung.append(threading.current_thread())
                        gate.wait(5)
                    return call(path, *a, **k)
                return stand_in

            for name, call in real.items():
                setattr(os, name, hanging(call))
            try:
                began = time.time()
                got = (look(1000.0, known)["runs"].get("s-2") or [{}])[0]
                look(2000.0, known)
                time.sleep(0.2)
                took, threads = time.time() - began, len(set(hung))
                check("look returns, and reads nothing of the folder itself", took < 3 and threading.current_thread() not in hung, (took, len(hung)))
                check("until it was read, a unit has its key and no title, and is not found", got.get("unit") == {"key": "ORCH-010-02", "title": "", "found": False} and got.get("project") is None, got)
                check("a thread that hangs is not started a second time: one for the project, the unit and the place", threads == 3, threads)
            finally:
                gate.set()
                for name, call in real.items():
                    setattr(os, name, call)
            settle()

            # a slow folder: what is wished for meanwhile waits for the next thread, and its time
            fresh()
            gate, asked, real_unit_of = threading.Event(), [], unit_of

            def slow(specs, keys, kind, now=None):
                asked.append((keys[-1], now))
                gate.wait(5)
                return {"key": keys[-1], "title": "Read at %g" % now}

            globals()["unit_of"] = slow
            try:
                _unit_soon(specs, ["ORCH-1-01"], "epic", 100.0)
                for _ in range(200):
                    if asked:
                        break
                    time.sleep(0.01)
                _unit_soon(specs, ["ORCH-1-02"], "epic", 200.0)
                _unit_soon(specs, ["ORCH-1-01"], "epic", 200.0)
                gate.set()
                settle()
                first = list(asked)
                got = [_unit_soon(specs, ["ORCH-1-0%d" % n], "epic", 300.0) for n in (1, 2)]
                settle()
                settled = [_unit_soon(specs, ["ORCH-1-0%d" % n], "epic", 301.0) for n in (1, 2)]
                settle()
            finally:
                gate.set()
                globals()["unit_of"] = real_unit_of
            check("a thread takes what is wished for once, and ends", first == [("ORCH-1-01", 100.0)], first)
            check("what came meanwhile is read by the next one, with its own time", sorted(asked[1:]) == [("ORCH-1-01", 300.0), ("ORCH-1-02", 300.0)], asked)
            check("and told then", [u and u["title"] for u in settled] == ["Read at 300"] * 2, (got, settled))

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
