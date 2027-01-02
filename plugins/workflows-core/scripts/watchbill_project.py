#!/usr/bin/env python3
"""watchbill_project.py — a project's identity for Watchbill, .dev-workflows/project.yml: what a specs repository has of it, and
the request that gives it one.

  watchbill_project.py look  --specs <path>
  watchbill_project.py write --specs <path> [--name <text>] [--server <address> | --no-server] [--approval] [--new-key] [--not-public]
  watchbill_project.py quiet --specs <path>
  watchbill_project.py --selftest

look fetches origin first (20 s at most; where that fails it goes on with what is there and says offline) and prints one
JSON object:

  state      none; there; waiting (a branch of origin asks for a change and is not merged); invalid (a file is on the default branch, but does not count);
             no-origin; no-commit; no-repository
  project    {"name", "server", "approval"} of the file on the default branch, or null. Never its id or key
  request    {"branch", "url"} of the one that waits, or null. url is the page on which its request is found or made; at a GitLab
             it is the list of merge requests, since the push has opened one as a rule, and a form would make a second
  suggested  the name to offer
  forge      github, gitlab, bitbucket or other
  page       the repository's address for a browser, without credentials, or null
  default    the name of the default branch, or null
  public     whether git reads it over https without any credential: true, where it does. false, where it is refused or not
             found at an address that is known to be the repository's own: origin's, where that is an https one without a
             query, or one at github.com, gitlab.com or bitbucket.org. null, where that cannot be told: for an ssh or http
             origin anywhere else the address is only worked out, and can have another port or another path on that
             server; and where another refused than the host that was asked, as a proxy or a sign-in page does, but for one
             that the asked host sends on to and that does not find the repository: that is false
  teams      the addresses of the connected servers that receive work
  own        how many connected servers receive everything. Their addresses are never printed, also where project.yml
             names one of them: server is then null
  own_named  true where the server: of the file is one of those, so that it is not mistaken for a file without that line
  folder     the folder of the specs in the repository, such as docs/specs, or null where it is the top one: the file goes there,
             and who has another folder for their specs does not read it
  offline    true where the fetch failed

A request waits where a branch watchbill/project* of origin is no ancestor of the default branch and holds a project.yml
that has never stood on the default branch: a request merged by a squash or a rebase is over, also where its branch is kept
and the file has changed since, and so a change back to an earlier state does not read as waiting. state_of(specs) gives
state, project, request and default from git's objects alone, as the last fetch left them, and reaches no network.

The checkout is never touched: a fetch writes origin's refs alone, and removes those of watchbill/* that origin no longer
has. Where origin has no origin/HEAD, main or master, its HEAD is recorded as origin/HEAD. An origin/HEAD that was recorded
stays what it is when the host's default branch changes, until somebody sets it anew.

write looks first, and then makes the file where there is none or where it does not count, under the name look suggests where
none is given. Where there is one it changes the lines of what is named, and keeps every other byte. --server takes a team's
server that is connected here. --approval, where it is not there yet, always makes a new key too. It makes one commit on top of
origin's default branch, in the person's name and signed where they sign, pushes it as the branch watchbill/project-<the first
8 of the commit>, opens the pull or merge request where the host lets it, and records the branch for after-merge.py. Nothing
else is pushed, and nothing is forced. It prints one JSON object:

  done     whether the branch is on origin
  why      why nothing was done; beside done, what the person should know: that everybody can read the key, or what did not
           work after the push; or null
  branch   the branch, or the one that waits already, or null
  url      the request, or the page that opens it, or null
  opened   whether the request is open
  new_key  whether the project had a key, and now gets another one
  needs    what has to be said before the key may go out: approval (--approval), visibility (--not-public or --approval), or null

why is shown to a person, who types no flag: it names none. What the flags stand for is said by needs, to the caller alone.

A key that origin does not have yet, of a first file or a new one, goes where everybody can read it (public is true) only into
a file with approval: admin; where public is null, the person has to say --not-public, or --approval. --not-public changes
nothing where public is true. A change of something else goes out all the same, and why then says how to let an admin decide.

It writes nothing either where a request waits already, origin cannot be reached or is pushed to another repository than it is
fetched from, there is no repository, origin or commit, the name is empty or longer than 300 characters, the server is none of
look's teams, or nothing would change.

The checkout is not touched: the commit is made from an index of its own, no local branch is made, and the index, the
working tree, HEAD and the stashes stay as they are, in the middle of a merge too. No hook of the person's runs on the
commit, since git commit-tree calls none; the push runs their pre-push hook, as every push of Shipwright's does. Of their
settings none adds a tag, a submodule or a push option to it. After a push that was refused, a blob with the key that was never
used stays in the clone until git cleans up.

quiet keeps, in HOME/watchbill/hints (watchbill_store.py), that the person wants no line on this repository's having no name,
for this machine: nothing goes into the repository and nothing is asked of origin. The repository is the one origin's address
names, else the clone's folder, and the folder of the specs in it. It prints {"done", "why"}.

hint(specs, now) is no call: specs-git.py's start asks it for the line that names /workflows-core:project, and prints that last.
There is one where a server is connected, state_of says none, quiet was not called, and none was given for this repository on
this machine in the 7 days before, which the same file in hints holds as shown. It asks no server and no git host, and has half a
second for all of it: where that is not enough, or anything fails, there is no line.

A key is printed nowhere and is part of no command: it goes to git on its standard input, and is taken out of what a server or
a hook says before that is shown, as each link to another host than origin's is. SIGTERM and SIGHUP end write as SIGINT does,
with its temporary files removed; once the branch is on origin, it is recorded before anything else, and the message names it.

Exit 0: it ran, also where write did nothing. Exit 2: it could not, one line on stderr. --selftest exits 0 when every case
passes and 1 otherwise; it holds look, quiet and hint, and scripts/selftests/watchbill_project_selftest.py, outside the plugin, what write does.
Python standard library only, 3.9 on, Linux and macOS.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
import re
import secrets
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import types
import urllib.parse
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


def _load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), os.path.join(HERE, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


read_ = _load("watchbill_read")
store = read_.store
git_read = read_.git_read
forge = _load("forge")
sb = _load("session-branch")


FETCH_SECONDS = 20
PUBLIC_SECONDS = 10
GH_SECONDS = 60
RECORD_SECONDS = 30
HINT_SECONDS = 0.5
HINT_EVERY = 7 * 24 * 3600
REMOTE = "refs/remotes/origin/"
WAITING = REMOTE + "watchbill/project"
MOST_PAGE = 300  # characters of a repository's page
MOST_NAME = 300  # characters of a project's name: parse_project cuts there
FILE = ".dev-workflows/project.yml"
COMMAND = "/workflows-core:project"  # which command a recorded branch is of
KEY_FORM = re.compile(r"wb[pk]_[\w-]*")
WEB_RE = re.compile(r"https?://(?:(?!https?://)\S)*", re.IGNORECASE)  # whatever a reader could take for a link
LINK_RE = re.compile(r"https?://([A-Za-z0-9.-]+)(?::[0-9]+)?(?:/[!#-;=?-\[\]-~]*)?")  # no user, no quote and no backslash in it
EACH_STATE = ("-c", "log.diffMerges=separate", "-c", "log.showRoot=true")  # a person's own settings can hide a merge, or the first commit
USUAL_PORT = {"http": 80, "https": 443}
KNOWN = {"github.com": "github", "gitlab.com": "gitlab", "bitbucket.org": "bitbucket"}
PROXIES = ("http_proxy", "https_proxy", "all_proxy", "no_proxy")
AUTHORITIES = ("SSL_CERT_FILE", "SSL_CERT_DIR", "CURL_CA_BUNDLE", "GIT_SSL_CAINFO", "GIT_SSL_CAPATH")  # whom to trust, no credential
REFUSED = re.compile(r"^fatal: (?:(?:could not read (?:Username|Password)|Authentication failed) for '([^']+)'|repository '([^']+)' not found"
                     r"|unable to access '([^']+)': The requested URL returned error: 40[14]\b)", re.MULTILINE)  # git's own words, not a server's
A_HEAD = re.compile(rb"^[0-9a-f]{40,64}\trefs/heads/", re.MULTILINE)


def _clean(text):
    """One line without control characters."""
    return "".join(c for c in text if c.isprintable())[:300]


@contextlib.contextmanager
def _here(**also):
    """Without the variables that would point a git call at another repository than the folder it is given, and with these."""
    held = {name: os.environ.pop(name, None) for name in (*read_.GIT_HERE, *also)}
    os.environ.update(also)
    try:
        yield
    finally:
        for name, value in held.items():
            os.environ.pop(name, None)
            if value is not None:
                os.environ[name] = value


def _opened(specs):
    """(the folder's real path, git's inert read of it), the read None where it is in no repository."""
    folder = os.path.realpath(specs)
    if not os.path.isdir(folder) or not read_._in_repository(folder):
        return folder, None
    return folder, git_read.inert(folder, timeout=read_.GIT_SECONDS)


# ==== the host ====

def _web(folder):
    """(the web host origin lies on, the repository's page there), or (None, None) where origin names no host."""
    url, host, path, port = forge.origin(folder)
    if not host or not path:
        return None, None
    web = re.match(r"(https?)://", url, re.IGNORECASE)
    if not web:
        host, port = forge.ssh_host(folder, host), None
    if not read_.HOST_RE.fullmatch(host):
        return None, None
    page = "%s://%s%s/%s" % (web.group(1).lower() if web else "https", host, ":" + port if port else "",
                             urllib.parse.quote(path, safe="/~+%" if web else "/~+", errors="surrogateescape"))  # a web address is encoded already
    return host, page if len(page) <= MOST_PAGE else None  # a cut address would name another repository


def _request_url(kind, page, default, branch):
    """The page of the host on which the request of the branch is found, or None."""
    if not page or not default:
        return None
    quoted = urllib.parse.quote(branch, safe="")
    if kind == "github":
        return "%s/compare/%s...%s?expand=1" % (page, urllib.parse.quote(default), urllib.parse.quote(branch))
    if kind == "bitbucket":
        return "%s/pull-requests/new?source=%s&dest=%s" % (page, quoted, urllib.parse.quote(default, safe=""))
    if kind == "gitlab":
        return "%s/-/merge_requests/new?%s" % (page, urllib.parse.urlencode([("merge_request[source_branch]", branch)]))
    return None


def _asked(folder, host, page):
    """(the address at which git is asked who can read the repository, whether that is known to be the repository's own)."""
    url = forge.origin(folder)[0]
    if re.match(r"https://", url, re.IGNORECASE):  # as it is written: a server need not know it with another ending
        bare = re.sub(r"[?#].*", "", url)  # what stands there can hold a token, and without it the address is another one
        return "https://" + bare[len("https://"):].rpartition("@")[2], bare == url
    return "https" + page[page.index("://"):] + ".git", host.lower() in KNOWN


def _waiting_url(kind, page, default, branch):
    """Where a person finds the request of a branch that waits, or makes it: a GitLab's list of requests, else _request_url."""
    if kind == "gitlab" and page and default:
        return page + "/-/merge_requests"
    return _request_url(kind, page, default, branch)


def _interrupted(e):
    """session-branch.py catches a signal that comes while it waits for git and says so in its NotRun: it is the person's, and
    ends the call as it would anywhere else."""
    if re.search(r" ended by signal \d+$", str(e)):
        raise KeyboardInterrupt from None


def _host_of(url):
    """(scheme, host, port) of a web address."""
    parts = urllib.parse.urlsplit(url)
    return parts.scheme, parts.hostname, parts.port or USUAL_PORT.get(parts.scheme)


def _probe(url):
    """True where git reads the repository at url without any credential, False where the server of that url refuses it or does
    not find it, None where that cannot be told: a proxy that wants a password and a sign-in page elsewhere refuse too, and git
    then quotes their address; a sign-in page that comes in the place of an answer lists no branch. Where the server sends git on
    and the other one finds nothing, git quotes the first address, and that is a False: nobody reads anything there without a
    sign-in. Nothing of the person's reaches the call: an empty HOME, no configuration, helper or prompt."""
    with tempfile.TemporaryDirectory(prefix="watchbill-public-") as empty:
        env = {k: v for k, v in os.environ.items() if k.lower() in PROXIES or k in AUTHORITIES or k == "PATH"}
        env.update(HOME=empty, XDG_CONFIG_HOME=empty, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                   GIT_CEILING_DIRECTORIES=os.path.dirname(empty), GIT_TERMINAL_PROMPT="0", LC_ALL="C")
        # emptyAuth: else libcurl signs in with the user id's Kerberos ticket where a host asks for Negotiate, whatever HOME says
        command = ["git", "-C", empty, "-c", "credential.helper=", "-c", "core.askPass=", "-c", "http.emptyAuth=false",
                   "ls-remote", "--heads", url]
        try:
            done = sb._bounded(command, env, PUBLIC_SECONDS, ("ls-remote",))  # ends git's transport with it
        except sb.NotRun as e:
            _interrupted(e)
            return None
        except OSError:
            return None
    if done.returncode == 0:
        return True if A_HEAD.search(done.stdout) else None
    try:
        refused = [_host_of("".join(quoted)) for quoted in REFUSED.findall(done.stderr.decode("utf-8", "replace"))]
        return False if done.returncode == 128 and _host_of(url) in refused else None
    except ValueError:  # a port that is none
        return None


# ==== what is there ====

class NotHere(git_read.NotRun):
    """A clone that leaves files or folders out until they are asked for lacks what it takes to read the project.yml of the default
    branch, or of one that asks for a change; str() names the command that brings it, by the commit, since a branch's name could
    hold what a shell runs."""

    def __init__(self, commit):
        git_read.NotRun.__init__(self, "This clone leaves out files until they are asked for. 'git cat-file -e %s:./%s' in the specs folder "
                                 "brings the one that is missing; then try again." % (commit, FILE))


def _fetch(folder, read):
    """Fetches origin, within FETCH_SECONDS in all; False where that failed."""
    end = time.monotonic() + FETCH_SECONDS

    def call(*args):
        left = end - time.monotonic()
        try:
            return left > 0 and sb.git_bounded(folder, left, *args).returncode == 0
        except sb.NotRun as e:
            _interrupted(e)
            return False
    # no branch's tracking ref is removed but one of watchbill/*: a request that was closed must not wait for ever
    fetched = call("fetch", "--no-tags", "--no-prune", "origin") and \
        call("fetch", "--no-tags", "--prune", "origin", "+refs/heads/watchbill/*:%swatchbill/*" % REMOTE)
    if fetched and not read_.default_of(read)[0]:
        call("remote", "set-head", "origin", "--auto")  # a default branch of another name, which no clone step recorded
    return fetched


def _host_port(address):
    """(host, port) an address names, the port "" where it is its scheme's own; the host without a dot at its end."""
    parts = store.ADDRESS_RE.fullmatch(address)
    scheme, place = parts.group(1).lower(), parts.group(2).lower()
    host, port = re.fullmatch(r"(.*?)(?::([0-9]*))?", place).groups()
    return host.rstrip("."), "" if not port or int(port) == USUAL_PORT[scheme] else port


def _server_of(server):
    """The server project.yml names, unless it lies where one lies that receives everything, whose address is printed nowhere,
    in whichever spelling; a team's own address is printed all the same."""
    if not server or not store.connected():
        return server
    servers = store.servers()
    if store.address_form(server) in {s["address"] for s in servers if s["receives"] == "work"}:
        return server
    own = {_host_port(s["address"]) for s in servers if s["receives"] == "everything"}
    return None if _host_port(server) in own else server


def _stood(read, commit):
    """The ids of every project.yml that the branch ending in the commit has held, along its first parents."""
    log = git_read.run(read, "log", "--first-parent", "-m", "--no-renames", "--raw", "--no-abbrev", "--format=", commit, "--", "./" + FILE,
                       settings=EACH_STATE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=read_.GIT_SECONDS)
    if log.returncode:
        raise git_read.NotRun("git cannot read the history of project.yml")
    return {line.split()[3] for line in log.stdout.decode("utf-8", "surrogateescape").split("\n") if line.startswith(":")}


def _asked_of(ask, folder, read, commit):
    """What read_.project_at or read_.project_blob answers for the commit; NotHere where the clone left out what that takes."""
    try:
        return ask(read, commit)
    except git_read.NotRun:
        if sb.partial(folder):
            raise NotHere(commit) from None
        raise


def _waiting(folder, read, commit):
    """The branch of origin that asks for a project.yml the commit's branch has never held, the newest of several, or None. A clone
    that left out the folders of old commits cannot tell what the branch held: there each one that is not merged waits."""
    stood = None
    code, refs = read_._git(read, "for-each-ref", "--sort=-committerdate", "--format=%(refname)", REMOTE + "watchbill/")
    if code:
        raise git_read.NotRun("git cannot list origin's branches")
    for ref in refs.split("\n"):
        if not ref.startswith(WAITING):
            continue
        merged = read_._git(read, "merge-base", "--is-ancestor", ref, commit)[0]
        if merged not in (0, 1):
            raise git_read.NotRun("git cannot compare two commits")
        asked = _asked_of(read_.project_blob, folder, read, read_._object(read, ref + "^{commit}")) if merged else None
        if asked:
            try:
                stood = _stood(read, commit) if stood is None else stood
            except git_read.NotRun:
                if not sb.partial(folder):
                    raise
                stood = ()
            if asked not in stood:
                return _clean(ref[len(REMOTE):])
    return None


def _state(folder, read):
    out = {"state": "no-repository", "project": None, "request": None, "default": None, "own_named": False}
    if not read:
        return out
    ref, commit = read_.default_of(read)
    if not forge.origin(folder)[0]:
        return dict(out, state="no-origin" if read_._object(read, "HEAD^{commit}") else "no-commit")
    if not commit:
        return dict(out, state="no-commit")
    if ref.endswith("/HEAD"):
        ref = read_._git(read, "rev-parse", "--symbolic-full-name", ref)[1].strip()
    out["default"] = _clean(ref[len(REMOTE):])
    there, project = _asked_of(read_.project_at, folder, read, commit)
    if project:
        out["project"] = {"name": project["name"], "server": _server_of(project.get("server")), "approval": project.get("approval")}
        out["own_named"] = bool(project.get("server")) and not out["project"]["server"]
    branch = _waiting(folder, read, commit)
    if branch:
        host, page = _web(folder)  # no network: of a host that has to be asked for its kind there is no link here
        out["request"] = {"branch": branch, "url": _waiting_url(KNOWN.get((host or "").lower()), page, out["default"], branch)}
    out["state"] = "waiting" if branch else "there" if project else "invalid" if there else "none"
    return out


def state_of(specs, read=None):
    """{"state", "project", "request", "default"} of a specs folder, from git's objects as the last fetch left them. Reaches no
    network; git_read.NotRun or forge.Stop where the repository cannot be read. read: what _opened gave with the folder."""
    with _here():
        state = _state(*((specs, read) if read else _opened(specs)))
    del state["own_named"]  # look's alone
    return state


def _suggested(folder, read):
    """The name to offer: of origin's address, of its path where it is a folder here, else of the repository's folder."""
    url = forge.origin(folder)[0] if read else None
    address = read_.address_of(url) if url else None
    if not address and url and "@" not in url and (url.startswith(("/", ".", "file://")) or ":" not in url):
        path = os.path.normpath(os.path.join(folder, re.sub(r"^file://", "", url)))
        address = "local" + re.sub(r"/?\.git$", "", path)
    return read_.name_of(address or "local:" + os.path.basename((read_._top_of(folder) if read else None) or folder))


def look(specs):
    """What the module's docstring says look prints, as a dict. git_read.NotRun or forge.Stop where it cannot be read."""
    with _here():
        folder, read = _opened(specs)
        offline = bool(read and forge.origin(folder)[0]) and not _fetch(folder, read)
        state = _state(folder, read)
        host, page = _web(folder) if read else (None, None)
        kind = KNOWN.get((host or "").lower(), "other")
        if host and host.lower() not in KNOWN and forge.which(folder)["forge"] == "gitlab":  # a GitLab of one's own says so itself
            kind = "gitlab"
        if state["request"]:
            state["request"]["url"] = _waiting_url(kind, page, state["default"], state["request"]["branch"])
        servers = store.servers() if store.connected() else []
        public = None
        if page:
            address, own = _asked(folder, host, page)
            public = _probe(address)
            if public is False and not own:
                public = None
        return {"state": state["state"], "project": state["project"], "request": state["request"],
                "suggested": _suggested(folder, read), "forge": kind, "page": page, "default": state["default"], "public": public,
                "teams": [s["address"] for s in servers if s["receives"] == "work"],
                "own": sum(s["receives"] == "everything" for s in servers), "own_named": state["own_named"],
                "folder": _clean(_below(read).rstrip("/")) or None if read else None, "offline": offline}


# ==== no line on a name ====

def _below(read):
    """The folder of the specs in its repository, with a slash at its end, "" where it is the top one."""
    return read_._git(read, "rev-parse", "--show-prefix")[1].strip("\n")


def hint_name(specs, read=None):
    """The name under which the store keeps what was said of the specs folder's repository (kind hints), or None where it is in
    no repository. Reaches no network, and is the same for each clone of one origin."""
    with _here():
        folder, read = (specs, read) if read else _opened(specs)
        if not read:
            return None
        url = forge.origin(folder)[0]
        if url:  # an origin that is a folder here has no address
            place = read_.address_of(url) or os.path.realpath(os.path.join(folder, re.sub(r"^file://", "", url)))
        else:
            place = read_._top_of(folder) or folder
        below = _below(read)
    return "repository-" + hashlib.sha256(os.fsencode(place + "\n" + below)).hexdigest()[:32]


def quiet(specs):
    """What the module's docstring says quiet does and prints, as a dict."""
    name = hint_name(specs)
    if not name:
        return {"done": False, "why": REFUSALS["no-repository"]}
    try:
        store.save("hints", name, dict(store.load("hints", name) or {}, quiet=True))
    except OSError:
        return {"done": False, "why": "The answer could not be kept: ~/.claude/dev-workflows cannot be written."}
    return {"done": True, "why": None}


_limited = threading.Lock()


@contextlib.contextmanager
def _within(seconds):
    """Ends each git and ssh that hint_name and state_of start in here, however many there are, once the seconds are over, and
    starts none after that: TimeoutError. Both start one by these two functions alone, but for what sb.partial asks without a
    limit, to word a refusal that nobody reads here. One at a time: of two that overlap the second would take the first one's
    functions for the real ones and leave them in place, so it gets its TimeoutError at once."""
    if not _limited.acquire(blocking=False):
        raise TimeoutError
    end, run, run_too, partial = time.monotonic() + seconds, git_read.run, forge._run, sb.partial

    def left():
        rest = end - time.monotonic()
        if rest <= 0:
            raise TimeoutError
        return rest
    git_read.run = lambda *args, **more: run(*args, **dict(more, timeout=left()))
    forge._run = lambda argv, cap=forge.PROBE_CAP, **more: run_too(argv, min(cap, left()), **more)
    sb.partial = lambda _: False
    try:
        yield
    finally:
        git_read.run, forge._run, sb.partial = run, run_too, partial
        _limited.release()


def hint(specs, now):
    """What the module's docstring says hint gives: the line, or None. Never raises."""
    try:
        if not store.connected():
            return None
        with _within(HINT_SECONDS), _here():
            folder, read = _opened(specs)
            name = hint_name(folder, read) if read else None
            held = name and store.load("hints", name) or {}
            shown = held.get("shown")
            if not name or held.get("quiet") or isinstance(shown, (int, float)) and abs(now - shown) < HINT_EVERY or \
                    state_of(folder, read)["state"] != "none":
                return None
        line = _load("specs_git_lines").T["pre.no-name"]
        with contextlib.suppress(OSError, ValueError):  # read again: an answer can have come meanwhile
            store.save("hints", name, dict(store.load("hints", name) or {}, shown=now))
        return line
    except Exception:
        return None


# ==== the file ====

def _name(text):
    """A project's name as the file is to hold it, not cut: one line, each blank of another kind a plain one."""
    return "".join(" " if c.isspace() else c for c in text if c.isspace() or c.isprintable()).strip()


def _form(text, quoted):
    """The text as a value of project.yml that is read back as it is, or None: between quotes where it is to be quoted or cannot
    stand without, and, as far as there is a choice, in a form that a YAML parser reads the same."""
    forms = ['"%s"' % text] if "\\" not in text else []
    forms += ["'%s'" % text, text, '"%s"' % text]
    return next((form for form in (forms if quoted else [text] + forms) if read_._value(form) == text), None)


def _said(field, value):
    """The line of project.yml that gives the field this value. ValueError, a sentence, where there is none."""
    form = _form(value, field == "name")
    if form is None:
        raise ValueError("The file cannot hold this name: it stands wholly between quotes and holds the other kind too, or it holds both kinds and a # behind a blank."
                         if field == "name" else "The file cannot hold this value: " + field)
    return "%s: %s" % (field, form)


def _held(text, project):
    """The text, where it is one that is read as this project; else ValueError, a sentence."""
    if len(text.encode("utf-8", "surrogateescape")) > read_.MOST_PROJECT_BYTES:
        raise ValueError("The file would be too large to count.")
    if read_.parse_project(text) != project:
        raise ValueError("The file cannot hold these values.")
    return text


def build(project):
    """The text of the project.yml that parse_project reads as this project, its name as _name has it. ValueError, a sentence, where
    there is none."""
    project = dict(project, name=_name(project["name"]))
    return _held("".join(_said(field, project[field]) + "\n" for field in read_.PROJECT_KEYS if field in project), project)


def _rewritten(text, before, project):
    """The text of a project.yml that is read as before, changed so that it is read as project: the lines of the fields that change,
    and nothing else. ValueError, a sentence, where that cannot be."""
    mark = text[:len(text) - len(text.lstrip("\ufeff"))]
    parts = re.split(r"(\r?\n)", text[len(mark):])
    lines = [[said, end] for said, end in zip(parts[::2], parts[1::2] + [""]) if said or end]
    usual = next((end for _, end in lines if end), "\n")
    for field in read_.PROJECT_KEYS:
        if before.get(field) == project.get(field):
            continue
        fields = [said.partition(":")[0] if ":" in said else None for said, _ in lines]
        at = [n for n, name in enumerate(fields) if name == field]
        if field in project and at:
            lines[at.pop()][0] = _said(field, project[field])  # of several the last one counts
        elif field in project:
            last = max(n for n, name in enumerate(fields) if name in read_.PROJECT_KEYS)
            lines.insert(last + 1, [_said(field, project[field]), lines[last][1]])
            lines[last][1] = lines[last][1] or usual
        for n in reversed(at):
            del lines[n]
    return _held(mark + "".join(said + end for said, end in lines), project)


def _changed(before, name, server, no_server, approval, new_key, suggested):
    """The project that the file is to hold, of the one it holds or None. What is not named stays, a server of any kind too: the file
    is not this person's alone."""
    project = dict(before) if before else {"id": str(uuid.uuid4()), "name": name or suggested}
    if name:
        project["name"] = name
    if no_server:
        project.pop("server", None)
    elif server and store.address_form(project.get("server")) != server:
        project["server"] = server
    if approval and "approval" not in project:
        project["approval"], new_key = "admin", True  # the old key stays readable in the history
    if new_key or not before:
        project["key"] = "wbp_" + secrets.token_urlsafe(32)
    return project


def _readers(public, not_public, fresh, project):
    """(what has to be said before the file may go out, None where nothing; a sentence on who can read the key, or None), where
    fresh says that origin does not have the key yet."""
    if project.get("approval") == "admin":
        return None, None
    if public and fresh:
        return "approval", "Everybody can read this repository, and so the key that lets a person join the project: an admin has to let people in."
    if public:
        return None, ("Everybody can read this repository, and so can join the project. To change that, merge this first, then run "
                      "/workflows-core:project again and choose Who joins needs the admin.")
    if public is None and fresh and not not_public:
        return "visibility", "It cannot be told whether others can read this repository, and so the key. That has to be said first."
    return None, None


def _place(folder, url):
    """((the host, the path there) of the repository that the URL names, whether it is a web address, its port where it is not the
    usual one). No host where it is a folder here, or where nothing tells."""
    address = read_.address_of(url)
    if not address:
        return (None, os.path.realpath(os.path.join(folder, re.sub(r"^file://", "", url)))), False, None
    place, _, path = address.partition("/")
    host, port = re.fullmatch(r"(\[.*\]|[^:]*)(?::([0-9]+))?", place).groups()
    web = bool(re.match(r"https?://", url, re.IGNORECASE))
    if not web:
        host = forge.ssh_host(folder, host)
        port = None if host.lower() in KNOWN else port
    return (host.lower(), path.lower()), web, port


def _elsewhere(folder):
    """Whether a push to origin goes to another repository than a fetch from it: remote.origin.pushurl, or a second url. The same one
    over ssh in place of https is none, and the ports of these two say nothing of each other."""
    fetched = sb.text(sb.git(folder, "remote", "get-url", "origin"))
    for url in sb.text(sb.git(folder, "remote", "get-url", "--push", "--all", "origin")).splitlines():
        if url != fetched:
            (here, web, port), (there, web_too, port_too) = _place(folder, fetched), _place(folder, url)
            if here != there or web == web_too and port != port_too:
                return True
    return False


# ==== the request for it ====

REFUSALS = {"no-repository": "There is no git repository at this path.",
            "no-origin": "The repository has no origin: it needs one on a git host first.",
            "no-commit": "The repository has no commit on origin yet: push the first one."}
TITLES = ("chore: give this project its name for Watchbill", "chore: change this project's Watchbill settings")
BODY = ("This %s `.dev-workflows/project.yml`, which gives this project its name on Watchbill, a page that shows running Claude Code sessions. "
        "It counts once this request is merged. Everybody who can read this repository can see the key in that file, and the key is what lets a person join the project. "
        "A secret scanner, such as GitGuardian or the one of GitHub or GitLab, can report it: it is meant to stand there, since it tells the server who can read this repository.")


def _sentence(text):
    return text if text[-1:] in tuple(".!?:") else text + "."


def _hidden(text, keys=()):
    """The text without these keys, and without anything that has a key's form."""
    for key in keys:
        text = text.replace(key, "...")
    return KEY_FORM.sub("...", text)


def _unlinked(text, page):
    """The text with each link in it that leads to another host than the page's taken out."""
    host = urllib.parse.urlsplit(page or "").hostname

    def shown(found):
        link = found.group().rstrip(".,;:)'\">")
        ours = re.match(r"https?://([A-Za-z0-9.-]+)(?::[0-9]+)?(?![^/?#])", link, re.IGNORECASE)
        return (link if ours and ours.group(1).lower() == host else "(a link of another host)") + found.group()[len(link):]
    return WEB_RE.sub(shown, text)


def _commit(folder, base, text, message):
    """A commit on base that differs from it in the project.yml below the folder alone, on no ref; None where something else
    stands in the file's place there."""
    path = sb.git(folder, "rev-parse", "--show-prefix").stdout.decode("utf-8", "surrogateescape").rstrip("\n") + FILE
    blob = sb.text(sb.git(folder, "hash-object", "-w", "--stdin", data=text.encode("utf-8", "surrogateescape")))
    tree = sb.tree_with(folder, base, ["100644 %s\t%s" % (blob, path)])
    if sb.nul_list(sb.git(folder, "diff-tree", "-r", "-z", "--name-only", "--no-renames", base, tree)) != [path]:
        return None  # git would take away a link, a file or a submodule that bears the folder's name
    return sb.commit_tree(folder, tree, [base], message + "\n")


def _on_origin(folder, commit, branch):
    """Whether origin has the branch at the commit; None where it does not say."""
    done = sb.git_bounded(folder, FETCH_SECONDS, "ls-remote", "origin", "refs/heads/" + branch)
    return commit in done.stdout.decode("utf-8", "replace").split() if done.returncode == 0 else None


def _push(folder, commit, branch, options, hide):
    """Pushes the commit as a new branch of origin: (what git and the server printed, as it stands, None), or (None, why it is not
    there, to be shown)."""
    def call(options):  # with no option of the person's settings: one could have a GitLab merge the request by itself
        return sb.git_bounded(folder, forge.PUSH_CAP, "push", "--no-follow-tags", "--recurse-submodules=no",
                              *(word for option in options for word in ("-o", option)), "origin", "%s:refs/heads/%s" % (commit, branch),
                              settings=("-c", "push.pushOption="))
    with _here(LC_ALL="C", LANGUAGE=""):  # git's own words are read
        done = call(options)
        if done.returncode and options and forge.NO_OPTIONS.encode() in done.stderr:
            done = call(())
        said = (done.stderr + b"\n" + done.stdout).decode("utf-8", "replace")
        there = done.returncode == 0 or _on_origin(folder, commit, branch)  # one that broke off can have landed all the same
    if there:
        with contextlib.suppress(sb.NotRun):  # the branch is on origin, whatever becomes of this
            if sb.rev(folder, REMOTE + branch) != commit:  # a clone of one branch keeps no ref for it
                sb.git(folder, "update-ref", REMOTE + branch, commit, "", check=False)
        return said, None
    if done.returncode == 124:
        why = "the push did not finish within %d seconds" % forge.PUSH_CAP
    else:
        answer = forge._line(hide("\n".join(x for x in said.splitlines() if x.startswith("remote:"))))
        why = "origin refused it: " + answer if answer else forge.git_said(forge._core(), done) or "git push ended with %d" % done.returncode
    return None, _sentence("The branch was not pushed: " + hide(why)) + ("" if there is False else " Whether origin has it all the same could not be read.")


def _link(said, page, branch, kind="other"):
    """The link in a server's answer to the push that leads to the host of origin's page, one that names the branch first, or None. Of
    Bitbucket's others one to a list of pull requests alone: what else it names there is not the request's page."""
    host, links = urllib.parse.urlsplit(page or "").hostname, []
    for line in said.splitlines():
        for word in line[7:].split() if line.startswith("remote:") else ():
            link = LINK_RE.fullmatch(word.rstrip(".,;)"))
            if link and link.group(1).lower() == host and len(link.group()) <= MOST_PAGE:
                links.append(link.group())
    others = [link for link in links if kind != "bitbucket" or "/pull-requests/" in link]
    return next((link for link in links if branch in urllib.parse.unquote(link)), others[0] if others else None)


def _program(seconds, *command, **env):
    """The ended call of a program that is no git, or None where it is not here; its exit code is 124 where it took too long."""
    try:
        return sb._bounded(list(command), dict(os.environ, **env), seconds, (os.path.basename(command[0]),))
    except sb.NotRun as e:
        _interrupted(e)
        raise
    except OSError:
        return None


def _by_gh(page, default, branch, title, body, hide):
    """(the pull request that gh opened, None), or (None, why it opened none), with no reason where gh is not here or not signed in."""
    repository = page.partition("://")[2]
    host = repository.partition("/")[0]
    signed = _program(GH_SECONDS, "gh", "auth", "status", "--hostname", host, GH_PROMPT_DISABLED="1")
    if signed is None or signed.returncode:
        return None, None
    with tempfile.TemporaryDirectory(prefix="watchbill-request-") as beside:
        path = os.path.join(beside, "body.md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(body + "\n")
        done = _program(GH_SECONDS, "gh", "pr", "create", "-R", repository, "--base", default, "--head", branch, "--title", title,
                        "--body-file", path, GH_PROMPT_DISABLED="1")
    if done is None or done.returncode:
        said = "it did not answer in time" if done and done.returncode == 124 else done and forge._line(hide(done.stderr.decode("utf-8", "replace")))
        return None, _sentence("gh could not open the pull request: %s" % (said or "it did not say why"))
    last = (done.stdout.decode("utf-8", "replace").split() or [""])[-1]
    if re.fullmatch(r"https://%s/[\w.-]+/[\w.-]+/pull/[0-9]+" % re.escape(host), last, re.ASCII | re.IGNORECASE):
        return last, None
    return None, "gh did not name the pull request that it opened."


def _requested(folder, kind, page, default, branch, title, body, plan, said, hide):
    """(the request, or the page that opens it, or None; whether it is open; what did not work, or None), once the branch is pushed."""
    there = _request_url(kind, page, default, branch)
    if kind == "github" and page:
        url, why = _by_gh(page, default, branch, title, body, hide)
        return url or there, bool(url), why
    if kind == "gitlab":
        got = forge.answer(folder, plan, said)
        request = got["request"]
        if request:
            url = _link("remote: " + request["url"], page, branch) or (page and "%s/-/merge_requests/%d" % (page, request["number"]))
            return url, True, got["note"] and _sentence("The merge request is open, but " + hide(got["note"]))
        if got["forge"] == "gitlab":
            return got["new"] or there, False, _sentence("GitLab opened no merge request: %s" % hide(got["note"] or "it did not say why"))
        there = None  # it only looked like one
    return _link(said, page, branch, kind) or there, False, None


def _record(folder, branch, request):
    """Records the branch for after-merge.py, as the skill opened-pr does, with its open request or None; a sentence where that failed."""
    top = read_._top_of(folder)
    more = ("--pr", request.rpartition("/")[2], "--url", request) if request else ()
    done = _program(RECORD_SECONDS, sys.executable, "-I", os.path.join(HERE, "after-merge.py"), "record", "--repo", top, "--branch", branch,
                    "--kind", "specs", "--command", COMMAND, *more, SPECS_PATH=top)
    if done is None or done.returncode:
        said = done and re.search(r"\((.*)\)\s*$", done.stderr.decode("utf-8", "replace"))
        return "The %s was not recorded for /workflows-core:after-merge (%s)." % (
            "request" if request else "branch", _clean(sb.redact_text(said.group(1))) if said else "it did not run to its end")
    return None


_under_way = {}  # the branch that write pushes, and whether it is on origin: what is to be said where a signal ends it


def _how_far():
    """What is known of the branch where a signal ended write, or ""."""
    if not _under_way:
        return ""
    return ("the branch %s is on origin already, and its request may still have to be opened" if _under_way["there"] else
            "the branch %s was being pushed, and look says whether it is on origin") % _under_way["branch"]


@contextlib.contextmanager
def _ended_cleanly():
    """SIGTERM and SIGHUP, where they would end the process at once, raise KeyboardInterrupt as SIGINT does."""
    def stop(_signum, _frame):
        raise KeyboardInterrupt
    mine = []
    for signum in (signal.SIGTERM, signal.SIGHUP):
        with contextlib.suppress(ValueError):  # not the main thread: there is nothing to catch
            if signal.getsignal(signum) is signal.SIG_DFL:
                signal.signal(signum, stop)
                mine.append(signum)
    try:
        yield
    finally:
        for signum in mine:
            signal.signal(signum, signal.SIG_DFL)


def _sent(folder, found, commit, title, body, keys, hide):
    """Pushes the commit as its branch, records that, and opens the request: write's fields, done false where the branch is not on
    origin. Where a signal ends it, _how_far says what is known of the branch."""
    branch, kind, page, default = "watchbill/project-" + commit[:8], found["forge"], found["page"], found["default"]
    plan = forge.plan(folder, branch, default, title, body) if kind == "gitlab" else None
    url, opened = _request_url(kind, page, default, branch), False
    _under_way.update(branch=branch, there=False)
    try:
        said, why = _push(folder, commit, branch, plan["options"] if plan else (), hide)
    except sb.NotRun as e:
        _interrupted(e)
        raise
    if why:
        _under_way.clear()
        return {"done": False, "why": why}
    _under_way["there"] = True  # nothing that goes wrong from here on takes the branch back
    unrecorded = _record(folder, branch, None)
    try:
        url, opened, why = _requested(folder, kind, page, default, branch, title, body, plan, _hidden(said, keys), hide)
    except Exception as e:
        why = _sentence("Whether the request is open could not be told: %s" % forge._line(hide(str(e)) or type(e).__name__))
    if opened and url:
        unrecorded = _record(folder, branch, url)
    return {"done": True, "why": hide(" ".join(x for x in (why, unrecorded) if x)) or None, "branch": branch, "url": url, "opened": opened}


def write(specs, name=None, server=None, no_server=False, approval=False, new_key=False, not_public=False):
    """What the module's docstring says write does and prints, as a dict. git_read.NotRun, session-branch.py's NotRun or
    forge.Stop where the repository cannot be read, and nothing is written then; KeyboardInterrupt on a signal, and _how_far then says how far it came."""
    _under_way.clear()
    def fields(**some):
        return dict({"done": False, "why": None, "branch": None, "url": None, "opened": False, "new_key": False, "needs": None}, **some)
    if name is not None:
        name = _name(name)
        if not name or len(name) > MOST_NAME:
            return fields(why="The name is longer than %d characters." % MOST_NAME if name else "The name is empty.")
    with _ended_cleanly():
        try:
            found = look(specs)
        except NotHere as e:
            return fields(why=str(e))
        if found["offline"]:
            return fields(why="origin could not be reached, and nothing is written from an old state.")
        if found["state"] in REFUSALS:
            return fields(why=REFUSALS[found["state"]])
        if found["state"] == "waiting":
            waits = found["request"]
            return fields(why="A change to this file is on your git host already, on the branch %s, and is not merged yet." % waits["branch"], **waits)
        if server is not None:
            server = store.address_form(server)
            if server not in found["teams"]:
                return fields(why="The server is none of those connected here that receive work alone.")
        with _here():
            folder, read = _opened(specs)
            if _elsewhere(folder):
                return fields(why="origin is pushed to another repository than it is fetched from, as far as the addresses tell (remote.origin.pushurl or a second url), "
                                  "and then the branch would not be on origin: give both the same address.")
            base = read_.default_of(read)[1]
            before = read_.project_at(read, base)[1]
            project = _changed(before, name, server, no_server, approval, new_key, found["suggested"])
            if project == before:
                return fields(why="An admin lets people in already, and nothing else would change." if approval else "Nothing would change.")
            fresh = not before or before["key"] != project["key"]
            needs, readers = _readers(found["public"], not_public, fresh, project)
            if needs:
                return fields(why=readers, needs=needs)
            keys = [x["key"] for x in (before, project) if x]

            def hide(said):
                return _unlinked(_hidden(said, keys), found["page"])
            title, body = TITLES[bool(before)], BODY % ("changes" if before else "adds")
            try:
                text = _rewritten(read_._git(read, "cat-file", "blob", "%s:./%s" % (base, FILE))[1], before, project) if before else build(project)
                commit = _commit(folder, base, text, title)
            except ValueError as e:
                return fields(why=str(e))
            except sb.NotRun as e:
                named = (forge.git(folder, "var", who) for who in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"))
                if any(r is None or r.returncode for r in named):
                    return fields(why="The commit could not be made, since git has no name for you: 'git config user.name \"<your name>\"' and 'git config user.email <your address>' set one.")
                return fields(why=_sentence("The commit could not be made: %s" % forge._line(hide(str(e)), "fatal:", "error:")))
            if not commit:
                return fields(why="Something else has the place of the folder .dev-workflows or of its file on the default branch.")
            sent = _sent(folder, found, commit, title, body, keys, hide)
            if sent["done"]:
                sent.update(new_key=bool(before) and fresh, why=" ".join(x for x in (readers, sent["why"]) if x) or None)
            return fields(**sent)


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "watchbill_project.py: %s\n" % _clean(_hidden(message)))  # which can quote a word that was typed in the wrong place


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    parser = _Parser(prog="watchbill_project.py")
    calls = parser.add_subparsers(dest="call", required=True, parser_class=_Parser)
    for call in ("look", "write", "quiet"):
        calls.add_parser(call).add_argument("--specs", required=True)
    write_ = calls.choices["write"]
    write_.add_argument("--name")
    either = write_.add_mutually_exclusive_group()
    either.add_argument("--server")
    either.add_argument("--no-server", action="store_true")
    write_.add_argument("--approval", action="store_true")
    write_.add_argument("--new-key", action="store_true")
    write_.add_argument("--not-public", action="store_true")
    args = vars(parser.parse_args(argv))
    call = args.pop("call")
    sys.stdout.reconfigure(errors="replace")
    try:
        with _ended_cleanly() if call == "write" else contextlib.nullcontext():
            found = {"look": look, "write": write, "quiet": quiet}[call](**args)
            print(json.dumps(found, ensure_ascii=False), flush=True)  # before a signal can end this without a word again
    except KeyboardInterrupt:
        print("watchbill_project.py: interrupted" + (": " + _how_far() if _how_far() else ""), file=sys.stderr)
        return 2
    except Exception as e:  # a message of git's can quote origin's URL
        said = _clean(_hidden(sb.redact_text(str(e)))) or type(e).__name__
        print("watchbill_project.py: the repository could not be %s: %s" % ("looked at" if call == "look" else "read or written to", said), file=sys.stderr)
        return 2
    return 0


# ==== selftest ====

@contextlib.contextmanager
def _lab():
    """What this self-test and the one of write, scripts/selftests/watchbill_project_selftest.py, stand on: a home, a git
    configuration and an ssh of their own, no probe of an address, and helpers that make repositories. Everything is put back."""
    failed, ran = [], [0]

    def check(name, ok, said=""):
        ran[0] += 1
        if not ok:
            failed.append("%s: %r" % (name, said))

    def git(repo, *args):
        done = subprocess.run(["git", "-C", repo, "-c", "maintenance.auto=false", "-c", "gc.auto=0", *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              stdin=subprocess.DEVNULL)
        return done.stdout.decode("utf-8", "replace").strip()

    def put(path, text, mode=0o644):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.chmod(path, mode)

    ident, key = "5b0c6f3e-aaaa-4bbb-8ccc-0123456789ab", "wbp_SELFTESTKEYSELFTESTKEYSELFTESTKEYSELFTE"
    yml = "id: %s\nname: Lantern\nkey: %s\n" % (ident, key)
    before, probe = dict(os.environ), globals()["_probe"]
    try:
        with tempfile.TemporaryDirectory(prefix="watchbill-project-") as tmp:
            tmp = os.path.realpath(tmp)
            for name in list(os.environ):
                if name.startswith("GIT_") or name.lower().endswith("_proxy"):
                    del os.environ[name]
            ssh = os.path.join(tmp, "ssh")
            # a stand-in for ssh: -G answers with the aliases below, a greeting comes from gitlab.example alone, no fetch gets through
            put(ssh, '#!/bin/sh\ncase "$*" in\n  "-G work") echo "hostname ssh.github.com";;\n  -G\\ *) echo "hostname $2";;\n'
                     '  *-T\\ git@gitlab.example|*-T\\ git@git.example.com) echo "Welcome to GitLab, @ana!";;\n  *) exit 255;;\nesac\n', 0o755)
            put(os.path.join(tmp, "gitconfig"), "[user]\n name = Ana\n email = ana@example.com\n[init]\n defaultBranch = main\n"
                "[maintenance]\n auto = false\n[gc]\n auto = 0\n")
            os.environ.update(HOME=tmp, XDG_CONFIG_HOME=tmp, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.path.join(tmp, "gitconfig"),
                              GIT_SSH_COMMAND=ssh, GIT_SSH_VARIANT="ssh", WATCHBILL_TEST_HOME=os.path.join(tmp, "dw"))
            probed = []
            globals()["_probe"] = lambda url: probed.append(url) or False

            def repository(name, origin="lantern-specs.git", commit=True):
                """(a clone, its bare origin), each below tmp/<name>."""
                bare, work = os.path.join(tmp, name, origin), os.path.join(tmp, name, "work")
                os.makedirs(bare)
                git(bare, "init", "-q", "--bare")
                git(tmp, "clone", "-q", bare, work)
                if commit:
                    git(work, "commit", "-q", "--allow-empty", "-m", "x")
                    git(work, "push", "-q", "origin", "HEAD:main")
                    git(work, "remote", "set-head", "origin", "main")
                return work, bare

            def push(work, branch, text, folder=""):
                """A commit with project.yml on a new branch of origin, made in a second clone."""
                other = tempfile.mkdtemp(dir=tmp)
                git(tmp, "clone", "-q", git(work, "remote", "get-url", "origin"), other)
                if branch != "main":
                    git(other, "switch", "-q", "-c", branch)
                put(os.path.join(other, folder, ".dev-workflows", "project.yml"), text)
                git(other, "add", "-A")
                git(other, "commit", "-q", "-m", "identity")
                git(other, "push", "-q", "origin", "HEAD:refs/heads/" + branch)
                return other

            def merge(work, branch, squash=False):
                other = tempfile.mkdtemp(dir=tmp)
                git(tmp, "clone", "-q", git(work, "remote", "get-url", "origin"), other)
                git(other, "commit", "-q", "--allow-empty", "-m", "meanwhile")
                if squash:
                    git(other, "merge", "-q", "--squash", "origin/" + branch)
                    git(other, "commit", "-q", "-m", "squashed")
                else:
                    git(other, "merge", "-q", "--no-ff", "-m", "merged", "origin/" + branch)
                git(other, "push", "-q", "origin", "HEAD:main")

            yield types.SimpleNamespace(check=check, git=git, put=put, repository=repository, push=push, merge=merge, tmp=tmp, yml=yml, ident=ident, key=key,
                                        probed=probed, probe=probe, before=before, failed=failed, ran=ran)
    finally:
        globals()["_probe"] = probe
        os.environ.clear()
        os.environ.update(before)


def _told(lab):
    """Prints what failed and how many checks ran: the exit code."""
    for line in lab.failed:
        print("FAIL " + line)
    print("%d checks, %d failed" % (lab.ran[0], len(lab.failed)))
    return 1 if lab.failed else 0


def selftest():
    import http.server  # here, since no call but this one needs it
    with _lab() as lab:
        check, git, put, repository, push, merge, tmp = lab.check, lab.git, lab.put, lab.repository, lab.push, lab.merge, lab.tmp
        yml, ident, key, probed, probe, before = lab.yml, lab.ident, lab.key, lab.probed, lab.probe, lab.before

        # what a name is offered for
        for i, (origin, wanted) in enumerate((("lantern-specs.git", "lantern"), ("lantern.specs.git", "lantern"),
                                              ("lantern_specs.git", "lantern"), ("orchard/specs.git", "orchard"))):
            work, _ = repository("s%d" % i, origin)
            got = look(work)
            check("suggested " + origin, got["suggested"] == wanted and got["state"] == "none", got)
        check("a local origin", got == {"state": "none", "project": None, "request": None, "suggested": "orchard", "forge": "other",
              "page": None, "default": "main", "public": None, "teams": [], "own": 0, "own_named": False, "folder": None, "offline": False}, got)

        # the file, and the request for it
        work, _ = repository("there")
        push(work, "main", yml)
        held = (git(work, "rev-parse", "HEAD"), git(work, "status", "--porcelain"))
        got = look(work)
        check("there", got["state"] == "there" and got["project"] == {"name": "Lantern", "server": None, "approval": None}, got)
        check("neither id nor key", ident not in json.dumps(got) and key not in json.dumps(got), got)
        check("the checkout stays", held == (git(work, "rev-parse", "HEAD"), git(work, "status", "--porcelain")))
        done = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "look", "--specs", work], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        check("the command", done.returncode == 0 and json.loads(done.stdout) == got, done)

        for how in ("merge", "squash", "squash and delete"):
            work, bare = repository(how)
            push(work, "watchbill/project-1a2b3c4d", yml)
            got = look(work)
            check("waiting " + how, got["state"] == "waiting" and got["project"] is None and
                  got["request"] == {"branch": "watchbill/project-1a2b3c4d", "url": None}, got)
            check("neither id nor key while waiting", ident not in json.dumps(got) and key not in json.dumps(got), got)
            merge(work, "watchbill/project-1a2b3c4d", how != "merge")
            if how == "squash and delete":
                git(bare, "branch", "-q", "-D", "watchbill/project-1a2b3c4d")
            got = look(work)
            check("there after " + how, got["state"] == "there" and got["request"] is None, got)
        # a request that was closed: its branch is gone, and so is what this clone knew of it
        work, bare = repository("closed")
        push(work, "watchbill/project-9", yml)
        check("waits", look(work)["state"] == "waiting")
        git(bare, "branch", "-q", "-D", "watchbill/project-9")
        check("a closed request", look(work)["state"] == "none")
        # a change of a file that is there; a branch of another name, and one without the file, ask for nothing
        work, _ = repository("change")
        push(work, "watchbill/other", yml)
        git(work, "push", "-q", "origin", "HEAD:refs/heads/watchbill/project-empty")
        push(work, "main", yml)
        check("no file on the branch", look(work)["state"] == "there")
        push(work, "watchbill/project-2", yml + "server: https://board.example\n")
        got = look(work)
        check("a change waits", got["state"] == "waiting" and got["project"]["name"] == "Lantern" and got["request"]["branch"] == "watchbill/project-2", got)
        check("state_of reads what was fetched", state_of(work) == {"state": "waiting", "project": got["project"],
              "request": got["request"], "default": "main"}, state_of(work))

        # a merged request whose branch is kept, and a later change of the file on the default branch
        for how in ("squash", "rebase"):
            work, _ = repository("kept " + how)
            push(work, "watchbill/project-3", yml)
            other = tempfile.mkdtemp(dir=tmp)
            git(tmp, "clone", "-q", git(work, "remote", "get-url", "origin"), other)
            git(other, "commit", "-q", "--allow-empty", "-m", "meanwhile")
            if how == "squash":
                git(other, "merge", "-q", "--squash", "origin/watchbill/project-3")
                git(other, "commit", "-q", "-m", "squashed")
            else:
                git(other, "cherry-pick", "origin/watchbill/project-3")
            git(other, "push", "-q", "origin", "HEAD:main")
            push(work, "main", yml + "server: https://board.example\n")
            got = look(work)
            check("kept after a %s, then changed" % how, got["state"] == "there" and got["request"] is None, got)
        push(work, "watchbill/project-4", yml + "approval: admin\n")
        check("another request still waits", look(work)["request"] == {"branch": "watchbill/project-4", "url": None}, look(work))

        # the same under log settings of the person's that hide a merge, or the first commit
        for setting, start in (("log.diffMerges=off", "merge"), ("log.showRoot=false", "root")):
            work, _ = repository("under " + setting, commit=start == "merge")
            if start == "merge":
                push(work, "other", yml)
                merge(work, "other")
            else:
                push(work, "main", yml)
            push(work, "main", yml + "server: https://board.example\n")
            git(work, "fetch", "-q")
            git(work, "update-ref", "refs/remotes/origin/watchbill/project-5", git(work, "commit-tree", "-m", "kept", _tree(work, yml, git)))
            git(work, "config", *setting.split("="))
            check("kept, under " + setting, state_of(work)["state"] == "there", state_of(work))

        # what does not count, and what is missing
        work, _ = repository("invalid")
        push(work, "main", "name: Lantern\nkey: %s\n" % key)
        got = look(work)
        check("invalid", got["state"] == "invalid" and got["project"] is None and key not in json.dumps(got), got)
        work, _ = repository("big")
        push(work, "main", yml + "#" * 20000)
        check("too big is invalid", look(work)["state"] == "invalid")
        work, _ = repository("unfetched")
        git(work, "remote", "set-url", "origin", os.path.join(tmp, "gone", "lantern-specs.git"))
        got = look(work)
        check("offline", got["offline"] and got["state"] == "none" and got["default"] == "main", got)
        work, _ = repository("empty", commit=False)
        check("an origin with no commit", look(work)["state"] == "no-commit")
        local = os.path.join(tmp, "Bookstore-specs")
        os.makedirs(local)
        git(local, "init", "-q")
        check("no commit", look(local)["state"] == "no-commit")
        git(local, "commit", "-q", "--allow-empty", "-m", "x")
        got = look(local)
        check("no remote", got["state"] == "no-origin" and got["suggested"] == "Bookstore" and not got["offline"], got)
        plain = os.path.join(tmp, "plain")
        os.makedirs(plain)
        check("a plain folder", look(plain)["state"] == "no-repository" and look(plain)["suggested"] == "plain", look(plain))
        check("no folder", look(os.path.join(tmp, "nothing"))["state"] == "no-repository")

        # a clone without trees, whose origin moved on: nothing of the new commit is here but the commit
        def treeless(name, *branches):
            """(such a clone, its origin), the branches pushed with a project.yml once it was made. Of the commits before only the
            last one's folders are in it."""
            work, bare = repository(name)
            for text in ("one", "two"):
                put(os.path.join(work, "a.txt"), text)
                git(work, "add", "-A")
                git(work, "commit", "-q", "-m", text)
            git(work, "push", "-q", "origin", "HEAD:main")
            for setting in ("allowFilter", "allowAnySHA1InWant"):
                git(bare, "config", "uploadpack." + setting, "true")
            part = os.path.join(tmp, name, "part")
            git(tmp, "clone", "-q", "--filter=tree:0", "file://" + bare, part)
            for branch in branches:
                push(work, branch, yml)
            git(part, "fetch", "-q")
            return part, bare

        def looked(folder):
            try:
                return look(folder)
            except git_read.NotRun as e:
                return {"state": None, "why": str(e)}
        for name, branch, then in (("treeless", "main", "there"), ("treeless and asked", "watchbill/project-1", "waiting")):
            part, _ = treeless(name, branch)
            got = looked(part)
            named = re.search("'git (cat-file -e [0-9a-f]+:[./a-z-]+)'", got.get("why", ""))
            check("a clone without trees does not say none: " + name, got["state"] is None and named, got)
            if named:
                git(part, *named.group(1).split())
                got = looked(part)
                check("and what it names brings it: " + name, got["state"] == then, got)
        part, _ = treeless("treeless, no file")
        check("one that lacks nothing says none", looked(part)["state"] == "none", looked(part))

        # a default branch with another name, which no origin/HEAD names yet
        bare, work = os.path.join(tmp, "trunk", "lantern-specs.git"), os.path.join(tmp, "trunk", "work")
        os.makedirs(bare)
        git(bare, "init", "-q", "--bare", "-b", "trunk")
        git(tmp, "init", "-q", work)
        git(work, "commit", "-q", "--allow-empty", "-m", "x")
        git(work, "remote", "add", "origin", bare)
        git(work, "push", "-q", bare, "HEAD:trunk")
        got = look(work)
        check("another default branch", got["state"] == "none" and got["default"] == "trunk", got)

        # the specs in a folder of a larger repository; GIT_DIR of the caller's names another one
        work, _ = repository("larger", "shop.git")
        push(work, "main", yml, "docs/specs")
        git(work, "pull", "-q")
        os.environ["GIT_DIR"] = os.path.join(local, ".git")
        got = look(os.path.join(work, "docs", "specs"))
        check("in a folder", got["state"] == "there" and got["suggested"] == "shop" and got.get("folder") == "docs/specs", got)
        check("GIT_DIR stays as it was", os.environ.pop("GIT_DIR", None) == os.path.join(local, ".git"))
        check("beside the folder", look(work)["state"] == "none")

        # the hosts
        work, _ = repository("hosts")
        for url, kind, page in (
                ("git@ssh.bitbucket.org:team/lantern.specs.git", "bitbucket", "https://bitbucket.org/team/lantern.specs"),
                ("ssh://git@altssh.bitbucket.org:443/team/lantern.specs.git", "bitbucket", "https://bitbucket.org/team/lantern.specs"),
                ("git@work:ana/lantern-specs.git", "github", "https://github.com/ana/lantern-specs"),
                ("git@altssh.gitlab.com:team/sub/lantern-specs.git", "gitlab", "https://gitlab.com/team/sub/lantern-specs"),
                ("git@gitlab.example:team/lantern-specs.git", "gitlab", "https://gitlab.example/team/lantern-specs"),
                ("git@h.example:team/lantern-specs.git", "other", "https://h.example/team/lantern-specs")):
            git(work, "remote", "set-url", "origin", url)
            del probed[:]
            got = look(work)
            check("the host of " + url, (got["forge"], got["page"], got["offline"], got["public"], probed) ==
                  (kind, page, True, False if page.split("/")[2] in KNOWN else None, [page + ".git"]), (got, probed))

        # who can read it, by what git says of its address: of one that was only worked out a refusal says nothing
        answer, asked = os.path.join(tmp, "answer"), os.path.join(tmp, "asked")
        put(os.path.join(tmp, "answering", "git"), '#!/bin/sh\ncase " $* " in\n  *" ls-remote --heads https://"*) for last; do :; done; echo "$last" > %s; cat %s; cat %s >&2; exit $(cat %s);;\n'
            '  *" fetch "*|*" ls-remote "*) exit 128;;\nesac\nexec %s "$@"\n' % tuple(map(shlex.quote, (asked, answer + ".out", answer, answer + ".code", shutil.which("git")))), 0o755)
        path, globals()["_probe"] = os.environ["PATH"], probe
        os.environ["PATH"] = os.path.join(tmp, "answering") + os.pathsep + path
        for url, address, refused in (
                ("git@h.example:team/shop.git", "https://h.example/team/shop.git", None), ("ssh://git@h.example:7999/prj/shop.git", "https://h.example/prj/shop.git", None),
                ("git@gitlab.example:team/shop.git", "https://gitlab.example/team/shop.git", None), ("http://h.example/team/shop.git", "https://h.example/team/shop.git", None),
                ("https://h.example/team/shop.git", "https://h.example/team/shop.git", False), ("https://h.example:8443/scm/team/shop", "https://h.example:8443/scm/team/shop", False),
                ("https://ana:pw@h.example/team/shop.git?t=pw#x", "https://h.example/team/shop.git", None), ("https://h.example/team/shop.git#x", "https://h.example/team/shop.git", None),
                ("https://ana:pw@h.example/team/shop.git", "https://h.example/team/shop.git", False), ("https://h.example/acme/My%20Shop/_git/shop/", "https://h.example/acme/My%20Shop/_git/shop/", False),
                ("git@github.com:team/shop.git", "https://github.com/team/shop.git", False), ("git@work:team/shop.git", "https://github.com/team/shop.git", False),
                ("git@gitlab.com:team/shop.git", "https://gitlab.com/team/shop.git", False), ("git@bitbucket.org:team/shop.git", "https://bitbucket.org/team/shop.git", False),
                ("https://ana@bitbucket.org/team/shop", "https://bitbucket.org/team/shop", False)):
            git(work, "remote", "set-url", "origin", url)
            for what, text, code, wanted in (("404", "fatal: repository '%s/' not found" % address, 128, refused), ("200", "", 0, True),
                                             ("401", "fatal: could not read Username for '%s': terminal prompts disabled" % "/".join(address.split("/")[:3]), 128, refused),
                                             ("a proxy", "fatal: could not read Password for 'http://ana@127.0.0.1:9': terminal prompts disabled\nfatal: remote helper 'https' aborted session", 128, None),
                                             ("a sign-in page", "fatal: could not read Username for 'https://login.example': terminal prompts disabled", 128, None),
                                             ("no answer", "fatal: unable to access '%s/': Could not resolve host" % address, 128, None)):
                put(answer, text + "\n")
                put(answer + ".code", str(code))
                put(answer + ".out", "" if code else "%040d\trefs/heads/main\n" % 0)
                got = look(work)["public"]
                with open(asked, encoding="utf-8") as fh:
                    at = fh.read().strip()
                check("public, %s from %s" % (what, url), got is wanted and at == address, (got, at))
        os.environ["PATH"], globals()["_probe"] = path, lambda url: probed.append(url) or False
        # the link of a request that waits
        git(work, "update-ref", "refs/remotes/origin/watchbill/project-7", git(
            work, "commit-tree", "-m", "w", _tree(work, yml, git)))
        for url, wanted in (("git@github.com:ana/s.git", "https://github.com/ana/s/compare/main...watchbill/project-7?expand=1"),
                            ("git@bitbucket.org:ana/s.git", "https://bitbucket.org/ana/s/pull-requests/new?source=watchbill%2Fproject-7&dest=main"),
                            ("git@gitlab.com:ana/s.git", "https://gitlab.com/ana/s/-/merge_requests"),  # the list: its request is open as a rule
                            ("git@h.example:ana/s.git", None)):
            git(work, "remote", "set-url", "origin", url)
            got = look(work)
            check("the request's link at " + url, got["request"] == {"branch": "watchbill/project-7", "url": wanted}, got)
            check("state_of's too", state_of(work)["request"] == got["request"], state_of(work))

        git(work, "remote", "set-url", "origin", "git@h.example:team/" + "x" * 400 + ".git")
        del probed[:]
        got = look(work)
        check("too long an address", (got["page"], got["public"], got["request"]["url"], probed) == (None, None, None, []), (got, probed))

        # a password in origin's URL
        for i, url in enumerate(("https://ana:s3cretpw@127.0.0.1:1/team/lantern-specs.git", "https://ana:s3c@retpw@127.0.0.1:1/team/lantern-specs.git",
                                 "https://127.0.0.1:1/team/lantern-specs.git?token=s3cretpw")):
            git(work, "remote", "set-url", "origin", url)
            del probed[:]
            got = look(work)
            done = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "look", "--specs", work], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            said = json.dumps([got, probed]) + (done.stdout + done.stderr).decode("utf-8", "replace")
            check("no password %d" % i, done.returncode == 0 and "s3c" not in said and "retpw" not in said, said)

        # the servers
        store.save_servers([{"address": "https://board.example", "key": "wbk_teamkeyteamkey", "receives": "work"},
                            {"address": "https://mine.example", "key": "wbk_ownkeyownkey", "receives": "everything"}])
        work, _ = repository("servers")
        push(work, "main", yml + "server: https://MINE.example/\napproval: admin\n")
        got = look(work)
        check("the servers", got["teams"] == ["https://board.example"] and got["own"] == 1, got)
        check("an own server is not printed", "mine.example" not in json.dumps(got).lower() and "wbk_" not in json.dumps(got) and
              got["project"] == {"name": "Lantern", "server": None, "approval": "admin"}, got)
        for spelled in ("http://mine.example", "https://mine.example.:443/api", "HTTP://Mine.Example:80/"):
            push(work, "main", yml + "server: %s\napproval: admin\n" % spelled)
            got = look(work)
            check("an own server as " + spelled, got["state"] == "there" and got["project"]["server"] is None, got)
        push(work, "main", yml + "server: https://mine.example:8443\n")
        check("another port is another server", look(work)["project"]["server"] == "https://mine.example:8443", look(work))
        push(work, "main", yml + "server: https://board.example\n")
        check("a team's is", look(work)["project"]["server"] == "https://board.example")
        done = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "look"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        check("a call without --specs", done.returncode == 2 and not done.stdout and done.stderr.count(b"\n") == 1, done)

        push(work, "main", yml + "server: https://mine.example\n")
        check("that the file names an own server is said", look(work)["own_named"] is True)
        push(work, "main", yml + "server: https://board.example\n")
        check("a team's is no own one", look(work)["own_named"] is False)
        push(work, "main", yml)
        check("no server line is none", look(work)["own_named"] is False)

        # a blank in the address, written %20 as the host writes it
        git(work, "remote", "set-url", "origin", "https://h.example/acme/My%20Shop/_git/shop")
        check("a %20 is not doubled", look(work)["page"] == "https://h.example/acme/My%20Shop/_git/shop", look(work)["page"])
        git(work, "remote", "set-url", "origin", "git@h.example:acme/100%/shop.git")
        check("a % of another address is one", look(work)["page"] == "https://h.example/acme/100%25/shop", look(work)["page"])

        # no line on a repository without a name, once the person said so
        work, _ = repository("hushed", "orchard-specs.git")
        head, status = git(work, "rev-parse", "HEAD"), git(work, "status", "--porcelain")
        got = quiet(work)
        name = hint_name(work)
        kept = os.path.join(tmp, "dw", "watchbill", "hints", name + ".json")
        check("quiet is kept for this repository", got == {"done": True, "why": None} and store.load("hints", name) == {"quiet": True}, got)
        check("for the person alone", os.stat(kept).st_mode & 0o777 == 0o600 and os.stat(os.path.dirname(kept)).st_mode & 0o777 == 0o700)
        check("and nothing in the repository", (git(work, "rev-parse", "HEAD"), git(work, "status", "--porcelain")) == (head, status))
        other = os.path.join(tmp, "hushed", "second")
        git(tmp, "clone", "-q", git(work, "remote", "get-url", "origin"), other)
        check("another clone of the same origin is the same repository", hint_name(other) == name)
        os.makedirs(os.path.join(work, "docs"))
        check("a folder of it with a file of its own is not", hint_name(os.path.join(work, "docs")) != name)
        check("nor is another repository", hint_name(repository("hushed2")[0]) != name)
        store.save("hints", name, {"shown": 5})
        quiet(work)
        check("what else is kept stays", store.load("hints", name) == {"shown": 5, "quiet": True}, store.load("hints", name))
        got = quiet(plain)
        check("quiet without a repository", got["done"] is False and got["why"], got)
        done = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "quiet", "--specs", work], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        check("the quiet command", done.returncode == 0 and json.loads(done.stdout) == {"done": True, "why": None}, done)
        os.environ["WATCHBILL_TEST_HOME"] = os.path.join(tmp, "gitconfig")  # a file, so nothing can be made below it
        got = quiet(work)
        check("an answer that cannot be kept is said", got["done"] is False and "dev-workflows" in got["why"], got)
        os.environ["WATCHBILL_TEST_HOME"] = os.path.join(tmp, "dw")

        # the line on a project without a name, which a command's start gives: each of its conditions alone
        line, week = "This project has no name on your Watchbill server yet: /workflows-core:project gives it one.", 7 * 24 * 3600
        servers, hints = store.servers(), os.path.join(tmp, "dw", "watchbill", "hints")
        work, _ = repository("hinted", "bookstore-specs.git")
        name = hint_name(work)
        store.save_servers([])
        check("no line where no server is connected", hint(work, 1000) is None and store.load("hints", name) is None)
        store.save_servers(servers)
        check("the line, and when it was given", hint(work, 1000) == line and store.load("hints", name) == {"shown": 1000}, store.load("hints", name))
        check("not again within 7 days", hint(work, 1000 + week - 1) is None and store.load("hints", name) == {"shown": 1000})
        other = os.path.join(tmp, "hinted", "second")
        git(tmp, "clone", "-q", git(work, "remote", "get-url", "origin"), other)
        check("nor for another clone of it", hint(other, 1001) is None)
        check("after 7 days again", hint(work, 1000 + week) == line and store.load("hints", name) == {"shown": 1000 + week})
        check("and where the clock was put back by more", hint(work, 1) == line)
        store.save("hints", name, {"shown": "soon"})
        check("a time that is none does not count", hint(work, 2) == line and store.load("hints", name) == {"shown": 2})
        quiet(work)
        check("never where the person wants none", hint(work, 2 + 9 * week) is None and store.load("hints", name) == {"shown": 2, "quiet": True})
        for what, branch, text in (("a file on the default branch", "main", yml), ("a file that does not count", "main", "name: Lantern\n"),
                                   ("a request that waits", "watchbill/project-1", yml)):
            work, _ = repository("hinted, " + what)
            push(work, branch, text)
            check("a line before the fetch brings " + what, hint(work, 0) == line)
            git(work, "fetch", "-q")
            check("no line with " + what, hint(work, 9 * week) is None)
        part, _ = treeless("hinted, treeless", "main")
        check("none in a clone that lacks the trees of a project that has a name", hint(part, 0) is None, store.load("hints", hint_name(part)))
        check("none for a repository without an origin, and for none", hint(local, 0) is None and hint(plain, 0) is None and hint(os.path.join(tmp, "nothing"), 0) is None)
        check("whatever it is asked, it raises nothing", hint("a\0b", 0) is None and hint(None, 0) is None)
        work, _ = repository("answered meanwhile")
        states, at, partial, asked = state_of, read_.project_at, sb.partial, []

        def answering(*args):
            quiet(work)
            return states(*args)

        def unread(*_):
            raise git_read.NotRun("a file of this clone is not here")
        try:
            read_.project_at, sb.partial = unread, asked.append
            check("none where the file cannot be read, and no question without a limit", hint(work, 5) is None and not asked, asked)
            read_.project_at, sb.partial, globals()["state_of"] = at, partial, answering
            check("an answer that comes meanwhile is kept", hint(work, 5) == line and store.load("hints", hint_name(work)) == {"quiet": True, "shown": 5},
                  store.load("hints", hint_name(work)))
        finally:
            read_.project_at, sb.partial, globals()["state_of"] = at, partial, states
        work, _ = repository("unwritten")
        os.rename(hints, hints + ".away")
        put(hints, "")  # a file in the folder's place
        check("the line also where its time cannot be kept", hint(work, 0) == line and hint(work, 0) == line)
        os.unlink(hints)
        os.rename(hints + ".away", hints)

        # a git that hangs, in each of the two ways one is started, and one of which every call takes its time
        slow, path, real, mark = os.path.join(tmp, "slow"), os.environ["PATH"], shutil.which("git"), os.path.join(tmp, "hanging")
        for what, case in (("hangs in an inert read", '*" config "*) echo $$ > %s; exec sleep 30;;'), ("hangs as it names origin", '*" get-url "*) echo $$ > %s; exec sleep 30;;'),
                           ("is slow each time", '*) echo $$ > %s; echo >> "$STARTED"; sleep 0.15;;')):
            put(os.path.join(slow, "git"), '#!/bin/sh\ncase " $* " in\n  %s\nesac\nexec %s "$@"\n' % (case % shlex.quote(mark), shlex.quote(real)), 0o755)
            os.environ.update(PATH=slow + os.pathsep + path, STARTED=mark + "-started")
            put(mark + "-started", "")
            begun = time.monotonic()
            got = hint(work, 0)
            took = time.monotonic() - begun
            os.environ["PATH"] = path
            with open(mark, encoding="utf-8") as fh:
                pid = int(fh.read())
            try:
                os.kill(pid, 0)
                left = True
            except ProcessLookupError:
                left = False
            with open(mark + "-started", encoding="utf-8") as fh:
                starts = fh.read().count("\n")
            check("a git that " + what, got is None and took < 1.5 and not left, (got, took, left))
            check("one limit for all of a git that " + what, starts <= 4, starts)  # 0.15 s each, of the half second
        check("and the next call has its time again", hint(work, 0) == line)
        # two at a time: the first one ends before the second
        calls, entered = (git_read.run, forge._run, sb.partial), []
        first, second = _within(5), _within(5)
        first.__enter__()
        try:
            second.__enter__()
            entered.append(second)
        except TimeoutError:
            pass
        check("no line while another call has its limit", hint(work, 9 * week) is None)
        for one in [first] + entered:
            one.__exit__(None, None, None)
        check("two that overlap leave nothing behind", not entered and (git_read.run, forge._run, sb.partial) == calls)
        check("and the next one has its line", hint(work, 9 * week) == line)

        work, bare = repository("relative", "lantern-specs.git")
        git(work, "remote", "set-url", "origin", "../lantern-specs.git/")
        check("suggested of a relative path", look(work)["suggested"] == "lantern", look(work))

        store.save_servers([])

        # public, by what git says of the address
        globals()["_probe"] = probe
        check("the real call reads what is there", probe(bare) is True and probe(os.path.join(tmp, "nothing.git")) is None)

        class Answers(http.server.BaseHTTPRequestHandler):
            """A server on this machine, by the first folder of a path: on/<path> sends on to the other one, and a number is its answer."""
            def do_GET(self):
                first, rest = self.path[1:].split("/", 1)
                body = b"<html>Sign in</html>" if first == "200" else b"%040d\trefs/heads/main\n" % 0 if first == "git" else b""
                self.send_response({"on": 302, "git": 200}.get(first) or int(first))
                for name, value in (("Location", "http://127.0.0.1:%d/%s" % (self.server.other, rest)) if first == "on" else ("WWW-Authenticate", 'Basic realm="x"'),
                                    ("Content-Type", "text/plain"), ("Content-Length", str(len(body)))):
                    self.send_header(name, value)
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_):
                pass
        one, two = (http.server.ThreadingHTTPServer(("127.0.0.1", 0), Answers) for _ in range(2))
        one.other, two.other = two.server_port, one.server_port
        try:
            for server in (one, two):
                threading.Thread(target=server.serve_forever, daemon=True).start()
            for at, wanted in (("git/shop.git", True), ("401/shop.git", False), ("404/shop.git", False), ("403/shop.git", None), ("200/shop.git", None),
                               ("on/git/shop.git", True), ("on/401/shop.git", None), ("on/200/shop.git", None), ("on/404/shop.git", False)):
                got = probe("http://127.0.0.1:%d/%s" % (one.server_port, at))
                check("what git makes of " + at, got is wanted, got)
        finally:
            for server in (one, two):
                server.shutdown()
                server.server_close()
        os.environ["https_proxy"] = "http://ana@127.0.0.1:1"  # git stops for its password, before it asks anybody
        for address in ("https://h.example/shop.git", "https://github.com/ana/shop.git"):
            check("a proxy that wants a password, on the way to " + address, probe(address) is None)
        fake, record = os.path.join(tmp, "bin"), os.path.join(tmp, "record")
        put(os.path.join(fake, "git"), '#!/bin/sh\n{ echo "$@"; env; ls -A "$HOME"; } > %s\ncat %s\ncat %s >&2\nexit $(cat %s)\n' % tuple(
            map(shlex.quote, (record, record + ".out", record + ".err", record + ".code"))), 0o755)
        os.environ.update(PATH=fake + os.pathsep + os.environ["PATH"], https_proxy="http://proxy.example:3128", SECRET_TOKEN="x",
                          GIT_ASKPASS="/bin/false")
        for code, said, wanted in (
                (0, "", True), (128, "fatal: could not read Username for 'https://h.example': terminal prompts disabled", False),
                (128, "fatal: could not read Username for 'https://H.example:443': terminal prompts disabled", False),
                (128, "fatal: could not read Username for 'https://github.com': terminal prompts disabled", None),
                (128, "fatal: could not read Username for 'https://h.example:8443': terminal prompts disabled", None),
                (128, "fatal: could not read Password for 'http://ana@h.example:443': terminal prompts disabled", None),
                (128, "fatal: Authentication failed for 'https://login.example/a.git/'", None),
                (128, "fatal: unable to access 'https://h.example/a.git/': The requested URL returned error: 401", False),
                (128, "remote: fatal: Authentication failed for 'https://h.example/a.git/'\nfatal: unable to access 'https://h.example/a.git/': The requested URL returned error: 503", None),
                (128, "remote: The project you were looking for could not be found.\nfatal: the remote end hung up unexpectedly", None),
                (128, "remote: Repository not found.\nfatal: repository 'https://h.example/a.git/' not found", False),
                (128, "fatal: Authentication failed for 'https://h.example/a.git/'", False),
                (128, "fatal: unable to access 'https://h.example/a.git/': Could not resolve host: h.example", None),
                (128, "fatal: unable to access 'https://h.example/a.git/': Received HTTP code 407 from proxy after CONNECT", None),
                (1, "", None)):
            put(record + ".err", said + "\n")
            put(record + ".code", str(code))
            put(record + ".out", "" if code else "%040d\trefs/heads/main\n" % 0)
            got = _probe("https://h.example/a.git")
            check("public: %d %s" % (code, said[:40]), got is wanted, got)
        put(record + ".code", "0")
        put(record + ".out", "")
        check("public: an answer without a branch is none", _probe("https://h.example/a.git") is None)
        with open(record, encoding="utf-8") as fh:
            seen = fh.read()
        check("without any credential", "ls-remote --heads https://h.example/a.git" in seen and "credential.helper=" in seen and
              "http.emptyAuth=false" in seen and "core.askPass=" in seen and
              "GIT_CONFIG_NOSYSTEM=1" in seen and "GIT_TERMINAL_PROMPT=0" in seen and "https_proxy=http://proxy.example:3128" in seen
              and "SECRET_TOKEN" not in seen and "GIT_ASKPASS=/bin/false" not in seen and "\nHOME=%s\n" % tmp not in seen
              and "gitconfig" not in seen, seen)

        # the person's interrupt ends the call: the stand-in sends it to its caller during the probe, or during a fetch
        def interrupted(call):
            try:
                return "answered %r" % (call(),)
            except KeyboardInterrupt:
                return None
        real = shutil.which("git", path=before["PATH"])
        put(os.path.join(fake, "git"), '#!/bin/sh\nkill -INT $PPID\nsleep 5\n', 0o755)
        got = interrupted(lambda: probe("https://h.example/a.git"))
        check("an interrupted probe", got is None, got)
        put(os.path.join(fake, "git"), '#!/bin/sh\ncase " $* " in *" fetch "*) kill -INT $PPID; sleep 5;; esac\nexec %s "$@"\n' % shlex.quote(real), 0o755)
        got = interrupted(lambda: look(work))
        check("an interrupted fetch", got is None, got)
        done = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "look", "--specs", work], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        check("the interrupted command", done.returncode == 2 and not done.stdout and done.stderr.count(b"\n") == 1, done)
    return _told(lab)


def _tree(work, text, git):
    """The tree of a project.yml alone, made in the repository's object store."""
    blob = subprocess.run(["git", "-C", work, "hash-object", "-w", "--stdin"], input=text.encode(), check=True, stdout=subprocess.PIPE).stdout.decode().strip()
    inner = subprocess.run(["git", "-C", work, "mktree"], input=("100644 blob %s\tproject.yml\n" % blob).encode(), check=True, stdout=subprocess.PIPE).stdout.decode().strip()
    return subprocess.run(["git", "-C", work, "mktree"], input=("040000 tree %s\t.dev-workflows\n" % inner).encode(), check=True, stdout=subprocess.PIPE).stdout.decode().strip()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
