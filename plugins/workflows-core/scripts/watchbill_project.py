#!/usr/bin/env python3
"""watchbill_project.py — what a specs repository has of its identity for Watchbill, .dev-workflows/project.yml.

  watchbill_project.py look --specs <path>
  watchbill_project.py --selftest

look fetches origin first (20 s at most; where that fails it goes on with what is there and says offline) and prints one
JSON object:

  state      none; there; waiting (a request is open); invalid (a file is on the default branch, but does not count);
             no-origin; no-commit; no-repository
  project    {"name", "server", "approval"} of the file on the default branch, or null. Never its id or key
  request    {"branch", "url"} of the one that waits, or null
  suggested  the name to offer
  forge      github, gitlab, bitbucket or other
  page       the repository's address for a browser, without credentials, or null
  default    the name of the default branch, or null
  public     true, false, or null where it cannot be told: whether git reads it over https without any credential
  teams      the addresses of the connected servers that receive work
  own        how many connected servers receive everything. Their addresses are never printed, also where project.yml
             names one of them: server is then null
  offline    true where the fetch failed

A request waits where a branch watchbill/project* of origin is no ancestor of the default branch and holds a project.yml
that has never stood on the default branch: a request merged by a squash or a rebase is over, also where its branch is kept
and the file has changed since, and so a change back to an earlier state does not read as waiting. state_of(specs) gives
state, project, request and default from git's objects alone, as the last fetch left them, and reaches no network.

The checkout is never touched: a fetch writes origin's refs alone, and removes those of watchbill/* that origin no longer
has. Where origin has no origin/HEAD, main or master, its HEAD is recorded as origin/HEAD. An origin/HEAD that was recorded
stays what it is when the host's default branch changes, until somebody sets it anew.

Exit 0: it ran. Exit 2: it could not, one line on stderr. --selftest exits 0 when every case passes and 1 otherwise. Python
standard library only, 3.9 on, Linux and macOS.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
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
REMOTE = "refs/remotes/origin/"
WAITING = REMOTE + "watchbill/project"
MOST_PAGE = 300  # characters of a repository's page
USUAL_PORT = {"http": 80, "https": 443}
KNOWN = {"github.com": "github", "gitlab.com": "gitlab", "bitbucket.org": "bitbucket"}
PROXIES = ("http_proxy", "https_proxy", "all_proxy", "no_proxy")
AUTHORITIES = ("SSL_CERT_FILE", "SSL_CERT_DIR", "CURL_CA_BUNDLE", "GIT_SSL_CAINFO", "GIT_SSL_CAPATH")  # whom to trust, no credential
REFUSED = re.compile(r"could not read (Username|Password)|Authentication failed|HTTP Basic: Access denied|returned error: (401|404)"
                     r"|repository not found|repository '[^']*' not found|could not be found", re.IGNORECASE)


def _clean(text):
    """One line without control characters."""
    return "".join(c for c in text if c.isprintable())[:300]


@contextlib.contextmanager
def _here():
    """Without the variables that would point a git call at another repository than the folder it is given."""
    held = {name: os.environ.pop(name) for name in read_.GIT_HERE if name in os.environ}
    try:
        yield
    finally:
        os.environ.update(held)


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
                             urllib.parse.quote(path, safe="/~+", errors="surrogateescape"))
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


def _interrupted(e):
    """session-branch.py catches a signal that comes while it waits for git and says so in its NotRun: it is the person's, and
    ends the call as it would anywhere else."""
    if re.search(r" ended by signal \d+$", str(e)):
        raise KeyboardInterrupt from None


def _probe(url):
    """True where git reads the repository at url without any credential, False where it is refused or not found, None where
    that cannot be told. Nothing of the person's reaches the call: an empty HOME, no configuration, helper or prompt."""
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
        return True
    return False if done.returncode == 128 and REFUSED.search(done.stderr.decode("utf-8", "replace")) else None


# ==== what is there ====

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
    code, log = read_._git(read, "log", "--first-parent", "-m", "--no-renames", "--raw", "--no-abbrev", "--format=", commit,
                           "--", "./.dev-workflows/project.yml")
    if code:
        raise git_read.NotRun("git cannot read the history of project.yml")
    return {line.split()[3] for line in log.split("\n") if line.startswith(":")}


def _waiting(read, commit):
    """The branch of origin that asks for a project.yml the commit's branch has never held, the newest of several, or None."""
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
        asked = read_._object(read, ref + ":./.dev-workflows/project.yml")
        if merged == 1 and asked:
            stood = _stood(read, commit) if stood is None else stood
            if asked not in stood:
                return _clean(ref[len(REMOTE):])
    return None


def _state(folder, read):
    out = {"state": "no-repository", "project": None, "request": None, "default": None}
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
    there, project = read_.project_at(read, commit)
    if project:
        out["project"] = {"name": project["name"], "server": _server_of(project.get("server")), "approval": project.get("approval")}
    branch = _waiting(read, commit)
    if branch:
        host, page = _web(folder)  # no network: of a host that has to be asked for its kind there is no link here
        out["request"] = {"branch": branch, "url": _request_url(KNOWN.get((host or "").lower()), page, out["default"], branch)}
    out["state"] = "waiting" if branch else "there" if project else "invalid" if there else "none"
    return out


def state_of(specs):
    """{"state", "project", "request", "default"} of a specs folder, from git's objects as the last fetch left them. Reaches no
    network; git_read.NotRun or forge.Stop where the repository cannot be read."""
    with _here():
        return _state(*_opened(specs))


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
            state["request"]["url"] = _request_url(kind, page, state["default"], state["request"]["branch"])
        servers = store.servers() if store.connected() else []
        public = None
        if page:
            public = _probe("https" + page[page.index("://"):] + ".git")
        return {"state": state["state"], "project": state["project"], "request": state["request"],
                "suggested": _suggested(folder, read), "forge": kind, "page": page, "default": state["default"], "public": public,
                "teams": [s["address"] for s in servers if s["receives"] == "work"],
                "own": sum(s["receives"] == "everything" for s in servers), "offline": offline}


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "watchbill_project.py: %s\n" % _clean(message))


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    parser = _Parser(prog="watchbill_project.py")
    calls = parser.add_subparsers(dest="call", required=True, parser_class=_Parser)
    calls.add_parser("look").add_argument("--specs", required=True)
    args = parser.parse_args(argv)
    try:
        found = look(args.specs)
    except KeyboardInterrupt:
        print("watchbill_project.py: interrupted", file=sys.stderr)
        return 2
    except Exception as e:  # a message of git's can quote origin's URL
        said = _clean(sb.redact_text(str(e))) or type(e).__name__
        print("watchbill_project.py: the repository could not be looked at: %s" % said, file=sys.stderr)
        return 2
    sys.stdout.reconfigure(errors="replace")
    print(json.dumps(found, ensure_ascii=False))
    return 0


# ==== selftest ====

def selftest():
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
    before, probe = dict(os.environ), globals().get("_probe")
    try:
        with tempfile.TemporaryDirectory(prefix="watchbill-project-") as tmp:
            tmp = os.path.realpath(tmp)
            for name in list(os.environ):
                if name.startswith("GIT_") or name.lower().endswith("_proxy"):
                    del os.environ[name]
            ssh = os.path.join(tmp, "ssh")
            # a stand-in for ssh: -G answers with the aliases below, a greeting comes from gitlab.example alone, no fetch gets through
            put(ssh, '#!/bin/sh\ncase "$*" in\n  "-G work") echo "hostname ssh.github.com";;\n  -G\\ *) echo "hostname $2";;\n'
                     '  *-T\\ git@gitlab.example) echo "Welcome to GitLab, @ana!";;\n  *) exit 255;;\nesac\n', 0o755)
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

            # what a name is offered for
            for i, (origin, wanted) in enumerate((("lantern-specs.git", "lantern"), ("lantern.specs.git", "lantern"),
                                                  ("lantern_specs.git", "lantern"), ("orchard/specs.git", "orchard"))):
                work, _ = repository("s%d" % i, origin)
                got = look(work)
                check("suggested " + origin, got["suggested"] == wanted and got["state"] == "none", got)
            check("a local origin", got == {"state": "none", "project": None, "request": None, "suggested": "orchard", "forge": "other",
                  "page": None, "default": "main", "public": None, "teams": [], "own": 0, "offline": False}, got)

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
            check("in a folder", got["state"] == "there" and got["suggested"] == "shop", got)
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
                      (kind, page, True, False, [page + ".git"]), (got, probed))
            # the link of a request that waits
            git(work, "update-ref", "refs/remotes/origin/watchbill/project-7", git(
                work, "commit-tree", "-m", "w", _tree(work, yml, git)))
            for url, wanted in (("git@github.com:ana/s.git", "https://github.com/ana/s/compare/main...watchbill/project-7?expand=1"),
                                ("git@bitbucket.org:ana/s.git", "https://bitbucket.org/ana/s/pull-requests/new?source=watchbill%2Fproject-7&dest=main"),
                                ("git@gitlab.com:ana/s.git", "https://gitlab.com/ana/s/-/merge_requests/new?merge_request%5Bsource_branch%5D=watchbill%2Fproject-7"),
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

            work, bare = repository("relative", "lantern-specs.git")
            git(work, "remote", "set-url", "origin", "../lantern-specs.git/")
            check("suggested of a relative path", look(work)["suggested"] == "lantern", look(work))

            # public, by what git says of the address
            globals()["_probe"] = probe
            check("the real call reads what is there", probe(bare) is True and probe(os.path.join(tmp, "nothing.git")) is None)
            fake, record = os.path.join(tmp, "bin"), os.path.join(tmp, "record")
            put(os.path.join(fake, "git"), '#!/bin/sh\n{ echo "$@"; env; ls -A "$HOME"; } > %s\ncat %s >&2\nexit $(cat %s)\n' % tuple(
                map(shlex.quote, (record, record + ".err", record + ".code"))), 0o755)
            os.environ.update(PATH=fake + os.pathsep + os.environ["PATH"], https_proxy="http://proxy.example:3128", SECRET_TOKEN="x",
                              GIT_ASKPASS="/bin/false")
            for code, said, wanted in (
                    (0, "", True), (128, "fatal: could not read Username for 'https://github.com': terminal prompts disabled", False),
                    (128, "remote: Repository not found.\nfatal: repository 'https://h.example/a.git/' not found", False),
                    (128, "fatal: Authentication failed for 'https://h.example/a.git/'", False),
                    (128, "fatal: unable to access 'https://h.example/a.git/': Could not resolve host: h.example", None),
                    (128, "fatal: unable to access 'https://h.example/a.git/': Received HTTP code 407 from proxy after CONNECT", None),
                    (1, "", None)):
                put(record + ".err", said + "\n")
                put(record + ".code", str(code))
                got = _probe("https://h.example/a.git")
                check("public: %d %s" % (code, said[:40]), got is wanted, got)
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
    finally:
        globals()["_probe"] = probe
        os.environ.clear()
        os.environ.update(before)
    for line in failed:
        print("FAIL " + line)
    print("%d checks, %d failed" % (ran[0], len(failed)))
    return 1 if failed else 0


def _tree(work, text, git):
    """The tree of a project.yml alone, made in the repository's object store."""
    blob = subprocess.run(["git", "-C", work, "hash-object", "-w", "--stdin"], input=text.encode(), check=True, stdout=subprocess.PIPE).stdout.decode().strip()
    inner = subprocess.run(["git", "-C", work, "mktree"], input=("100644 blob %s\tproject.yml\n" % blob).encode(), check=True, stdout=subprocess.PIPE).stdout.decode().strip()
    return subprocess.run(["git", "-C", work, "mktree"], input=("040000 tree %s\t.dev-workflows\n" % inner).encode(), check=True, stdout=subprocess.PIPE).stdout.decode().strip()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
