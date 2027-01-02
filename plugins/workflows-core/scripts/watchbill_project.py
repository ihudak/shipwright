#!/usr/bin/env python3
"""watchbill_project.py — a project's identity for Watchbill, .dev-workflows/project.yml: what a specs repository has of it, and
the request that gives it one.

  watchbill_project.py look  --specs <path>
  watchbill_project.py write --specs <path> [--name <text>] [--server <address> | --no-server] [--approval] [--new-key] [--not-public]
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

A key that origin does not have yet, of a first file or a new one, goes where everybody can read it (public is true) only into
a file with approval: admin; where public is null, the person has to say --not-public, or --approval. --not-public changes
nothing where public is true. A change of something else goes out all the same, and why then names --approval.

It writes nothing either where a request waits already, origin cannot be reached or is pushed to another repository than it is
fetched from, there is no repository, origin or commit, the name is empty or longer than 300 characters, the server is none of
look's teams, or nothing would change.

The checkout is not touched: the commit is made from an index of its own, no local branch is made, and the index, the
working tree, HEAD and the stashes stay as they are, in the middle of a merge too. No hook of the person's runs on the
commit, since git commit-tree calls none; the push runs their pre-push hook, as every push of Shipwright's does. Of their
settings none adds a tag, a submodule or a push option to it. After a push that was refused, a blob with the key that was never
used stays in the clone until git cleans up.

A key is printed nowhere and is part of no command: it goes to git on its standard input, and is taken out of what a server or
a hook says before that is shown, as each link to another host than origin's is. SIGTERM and SIGHUP end write as SIGINT does,
with its temporary files removed; once the branch is on origin, it is recorded before anything else, and the message names it.

Exit 0: it ran, also where write did nothing. Exit 2: it could not, one line on stderr. --selftest exits 0 when every case
passes and 1 otherwise. Python standard library only, 3.9 on, Linux and macOS.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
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
import time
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
REFUSED = re.compile(r"could not read (Username|Password)|Authentication failed|HTTP Basic: Access denied|returned error: (401|404)"
                     r"|repository not found|repository '[^']*' not found|could not be found", re.IGNORECASE)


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

class NotHere(git_read.NotRun):
    """A clone that leaves files out until they are asked for lacks the project.yml of the default branch; str() names the command
    that brings it, by the commit, since a branch's name could hold what a shell runs."""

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
    try:
        there, project = read_.project_at(read, commit)
    except git_read.NotRun:
        if sb.partial(folder):
            raise NotHere(commit) from None
        raise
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
    guarded = project.get("approval") == "admin"
    if public:
        said = [] if guarded else ["Everybody can read this repository, and so the key: with --approval an admin lets people in."]
        said += ["--not-public changes nothing: git reads the repository without any sign-in."] if not_public else []
        return "approval" if fresh and not guarded else None, " ".join(said) or None
    if public is None and fresh and not guarded and not not_public:
        return "visibility", ("It cannot be told whether others can read this repository, and so the key: --not-public says that they cannot, "
                              "and with --approval an admin lets people in.")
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
        "It counts once this request is merged. Everybody who can read this repository can see the key in that file, and the key is what lets a person join the project.")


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
    origin. KeyboardInterrupt on a signal, its text what is known of the branch by then."""
    branch, kind, page, default = "watchbill/project-" + commit[:8], found["forge"], found["page"], found["default"]
    plan = forge.plan(folder, branch, default, title, body) if kind == "gitlab" else None
    url, opened, there = _request_url(kind, page, default, branch), False, False
    try:
        try:
            said, why = _push(folder, commit, branch, plan["options"] if plan else (), hide)
        except sb.NotRun as e:
            _interrupted(e)
            raise
        if why:
            return {"done": False, "why": why}
        there = True  # nothing that goes wrong from here on takes the branch back
        unrecorded = _record(folder, branch, None)
        try:
            url, opened, why = _requested(folder, kind, page, default, branch, title, body, plan, _hidden(said, keys), hide)
        except Exception as e:
            why = _sentence("Whether the request is open could not be told: %s" % forge._line(hide(str(e)) or type(e).__name__))
        if opened and url:
            unrecorded = _record(folder, branch, url)
    except KeyboardInterrupt:
        raise KeyboardInterrupt(("the branch %s is on origin already, and its request may still have to be opened" if there else
                                 "the branch %s was being pushed, and look says whether it is on origin") % branch) from None
    return {"done": True, "why": hide(" ".join(x for x in (why, unrecorded) if x)) or None, "branch": branch, "url": url, "opened": opened}


def write(specs, name=None, server=None, no_server=False, approval=False, new_key=False, not_public=False):
    """What the module's docstring says write does and prints, as a dict. git_read.NotRun, session-branch.py's NotRun or
    forge.Stop where the repository cannot be read, and nothing is written then; KeyboardInterrupt on a signal (_sent)."""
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
            return fields(why="A request for this file waits already, on the branch %s: merge or close it first." % waits["branch"], **waits)
        if server is not None:
            server = store.address_form(server)
            if server not in found["teams"]:
                return fields(why="The server is none of those connected here that receive work alone.")
        with _here():
            folder, read = _opened(specs)
            if _elsewhere(folder):
                return fields(why="origin is pushed to another repository than it is fetched from (remote.origin.pushurl or a second url), so the branch would not be on origin.")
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
    for call in ("look", "write"):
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
    try:
        found = {"look": look, "write": write}[call](**args)
    except KeyboardInterrupt as e:
        print("watchbill_project.py: interrupted" + (": %s" % e if e.args else ""), file=sys.stderr)
        return 2
    except Exception as e:  # a message of git's can quote origin's URL
        said = _clean(_hidden(sb.redact_text(str(e)))) or type(e).__name__
        print("watchbill_project.py: the repository could not be %s: %s" % ("looked at" if call == "look" else "read or written to", said), file=sys.stderr)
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

            store.save_servers([])
            _selftest_write(check, git, put, repository, push, merge, tmp, yml)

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


GH = r"""#!/bin/sh
# A stand-in for gh: signed in where GH_IS says so, and it opens what it is asked for, or says why not.
[ "$1" = auth ] && { [ "$GH_IS" != out ]; exit; }
while [ $# -gt 0 ]; do [ "$1" = --body-file ] && cat "$2" > "$GH_BODY"; shift; done
[ "$GH_IS" = failing ] && { echo "pull request create failed: see https://evil.example/login?x=1, or https://github.com/login." >&2; exit 1; }
[ "$GH_IS" = interrupted ] && { kill -INT $PPID; sleep 5; }
echo "https://${GH_HOST_SAID:-github.com}/ana/lantern-specs/pull/7"
"""
SAYS = "#!/bin/sh\nread old new ref\nb=${ref#refs/heads/}\n"  # how a hook on a host's side begins


def _selftest_write(check, git, put, repository, push, merge, tmp, yml):
    """The self-test of build and write. Every program started in it, all it says and all that goes out is held against the
    keys it made."""
    ident, team = "5b0c6f3e-aaaa-4bbb-8ccc-0123456789ab", "https://board.example"
    key = yml.rsplit("key: ", 1)[1].strip()

    # build
    for name in ("Lantern", "Lantern: phase 2 #1", '"Orchard"', "Ana's shop", "B\u00fccherei \U0001f4da", " x ", "Ana's \"Orchard\"", "C:\\lantern #2",
                 "Ana's C:\\lantern #2", "'Ana' and \"Marko\"", "#1", "- x", "true", "'", '"', "a\" #b", "'a' #b", "x" * 300):
        for more in ({}, {"server": team}, {"approval": "admin"}, {"server": team, "approval": "admin"}):
            project = dict({"id": ident, "name": name, "key": key}, **more)
            got = read_.parse_project(build(project))
            check("build %r %s" % (name, sorted(more)), got == dict(project, name=name.strip()), (got, build(project)))
    for odd in ("a#b'c", "#x", "'", '"a"', "a:b"):
        project = {"id": odd, "name": "Lantern", "key": odd + "k"}
        check("an id and a key somebody else made: " + odd, read_.parse_project(build(project)) == project, build(project))
    for name, wanted in (("La\u00a0Lantern", "La Lantern"), ("\u2003Phase\u30002\u00a0", "Phase 2"), ("Lantern\nphase 2", "Lantern phase 2"), ("Lan\u200btern", "Lantern")):
        got = read_.parse_project(build({"id": ident, "name": name, "key": key}))["name"]
        check("a blank of another kind in %r" % name, got == wanted, got)
    for name in ("Ana's \"Orchard\" #1", "\"Ana's\"", "", "\u200b", "x" * 301):
        try:
            check("no file for %r" % name, False, build({"id": ident, "name": name, "key": key}))
        except ValueError as e:
            check("no file for %r" % name, key not in str(e) and ("wholly between quotes" in str(e) and "both kinds" in str(e)) is ("Ana" in name), e)

    # a change keeps what people wrote
    project = {"id": ident, "name": "Lantern", "key": key}
    lines = "id: %s\nname: Lantern\nkey: %s\n" % (ident, key)
    for what, text, change, wanted in (
            ("comments and unknown fields", "# ours, ask Ana\nowner: marko # since May\n\n" + lines + "# the end\n", {"name": "Orchard"},
             "# ours, ask Ana\nowner: marko # since May\n\n" + lines.replace("Lantern", '"Orchard"') + "# the end\n"),
            ("another order", "key: %s # do not touch\nname: 'Lantern'\nid: %s\n" % (key, ident), {"name": "Orchard"},
             'key: %s # do not touch\nname: "Orchard"\nid: %s\n' % (key, ident)),
            ("a field that is added, behind the last one", lines + "# the end\n", {"server": team}, lines + "server: %s\n# the end\n" % team),
            ("a server that does not count", "server: ask Marko\n" + lines, {"name": "Orchard"}, "server: ask Marko\n" + lines.replace("Lantern", '"Orchard"')),
            ("a server that now counts", "server: ask Marko\n" + lines, {"server": team}, "server: %s\n" % team + lines),
            ("a doubled key that changes", "key: old\n" + lines, {"key": "wbp_new"}, lines.replace(key, "wbp_new")),
            ("a doubled key that stays", "key: old\n" + lines, {"name": "Orchard"}, "key: old\n" + lines.replace("Lantern", '"Orchard"')),
            ("the line ends of Windows", lines.replace("\n", "\r\n"), {"name": "Orchard", "server": team},
             lines.replace("Lantern", '"Orchard"').replace("\n", "\r\n") + "server: %s\r\n" % team),
            ("no line end at the end", lines[:-1], {"server": team}, lines + "server: " + team),
            ("nor one of Windows", lines[:-1].replace("\n", "\r\n"), {"server": team}, lines.replace("\n", "\r\n") + "server: " + team),
            ("a byte order mark", "\ufeff" + lines, {"id": "other"}, "\ufeff" + lines.replace(ident, "other")),
            ("bytes that are no UTF-8", "# caf\udce9\n" + lines, {"name": "Orchard"}, "# caf\udce9\n" + lines.replace("Lantern", '"Orchard"')),
            ("a field of the same name further in", lines + "other:\n  name: x\n", {"name": "Orchard"}, lines.replace("Lantern", '"Orchard"') + "other:\n  name: x\n")):
        before = read_.parse_project(text)
        got = _rewritten(text, before, dict(before, **change)) if "_rewritten" in globals() else build(dict(before, **change))
        check("kept: " + what, got == wanted, got)
    full = lines + "#" + "\u00e9" * ((read_.MOST_PROJECT_BYTES - len(lines) - 10) // 2) + "\n"  # by its characters it is half as long
    try:
        check("no change that makes the file too large", False, len(_rewritten(full, project, dict(project, server=team))))
    except ValueError as e:
        check("no change that makes the file too large", "too large" in str(e), e)

    # the links that are shown
    other = "(a link of another host)"
    for text, wanted in (("see https://h.example/a?b#c, or http://H.example:8443.", None), ("https://h.example", None), ("no link, h.example", None),
                         ("https://h.example.evil.example/", other), ("https://h.example@evil.example/", other), ("https://h.example\\@evil.example/", other),
                         ("https://ana:x@h.example/", other), ("https://h.example/,https://evil.example/", "https://h.example/," + other), ("<https://evil.example/>.", "<" + other + ">."),
                         ("HTTP://evil.example", other), ("https://", other)):
        got = _unlinked(text, "https://h.example/ana/lantern-specs")
        check("shown of %r" % text, got == (wanted or text), got)
    check("no page, no link", _unlinked("https://h.example/", None) == other)

    # a push that goes elsewhere
    work, _ = repository("elsewhere")
    web, ssh_ = "https://github.com/ana/lantern-specs", "git@github.com:ana/lantern-specs.git"
    for url, pushes, wanted in ((web, [ssh_], False), (ssh_, [web + ".git/"], False), ("git@work:ana/lantern-specs.git", [web], False), (web, ["ssh://git@ssh.github.com:443/Ana/lantern-specs.git"], False),
                                (web, [web, ssh_], False), ("https://h.example:8443/a/b", ["ssh://git@h.example:2222/a/b.git"], False),
                                (web, ["git@github.com:ana/other.git"], True), (web, [web, "git@gitlab.com:ana/lantern-specs.git"], True), ("https://h.example:8443/a/b", ["https://h.example/a/b"], True),
                                ("ssh://git@h.example:2222/a/b.git", ["git@h.example:a/b.git"], True), (web, ["/srv/lantern-specs.git"], True), ("../lantern-specs.git", ["../lantern-specs.git/"], False),
                                ("ssh://git@[::1]/a/b.git", ["ssh://git@[::2]/a/b.git"], True)):
        git(work, "remote", "set-url", "origin", url)
        subprocess.run(["git", "-C", work, "config", "--unset-all", "remote.origin.pushurl"])  # none at first
        for push_url in pushes:
            git(work, "config", "--add", "remote.origin.pushurl", push_url)
        got = _elsewhere(work) if "_elsewhere" in globals() else None
        check("pushed from %s to %s" % (url, pushes), got is wanted, got)

    tools, body, traced, aside = (os.path.join(tmp, x) for x in ("tools", "gh-body", "git-trace", "aside"))
    os.makedirs(aside)
    put(os.path.join(tools, "gh"), GH, 0o755)
    put(os.path.join(tools, "glab"), "#!/bin/sh\nexit 1\n", 0o755)
    held, temp, recorded, probe = dict(os.environ), tempfile.tempdir, globals()["_record"], globals()["_probe"]
    started, said, on = [], [], [True]
    sys.addaudithook(lambda event, args: started.append((list(map(str, args[1])), args[3])) if event == "subprocess.Popen" and on[0] else None)

    def wrote(work, **how):
        got = write(work, **dict({"not_public": True}, **how))  # of an origin in a folder here nobody can tell who reads it
        said.append(json.dumps(got, ensure_ascii=False))
        return got

    def started_with(*words):
        return [args for args, _ in started if [os.path.basename(args[0])] + args[1:len(words)] == list(words)]

    def branches(bare):
        return git(bare, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()

    def file_at(repo, ref, folder=""):
        return read_.parse_project(git(repo, "show", "%s:%s.dev-workflows/project.yml" % (ref, folder)))

    def standing(work):
        """All of the checkout that write must leave as it is, byte for byte, and the default branch of origin."""
        with open(os.path.join(work, ".git", "index"), "rb") as fh:
            index = fh.read()
        files = {}
        for top, folders, names in os.walk(work):
            if ".git" in folders:
                folders.remove(".git")
            for name in names:
                with open(os.path.join(top, name), "rb") as fh:
                    files[os.path.join(top, name)] = fh.read()
        kept = {}
        for name in ("HEAD", "config", "MERGE_HEAD", "MERGE_MSG", "ORIG_HEAD"):
            if os.path.exists(os.path.join(work, ".git", name)):
                with open(os.path.join(work, ".git", name), "rb") as fh:
                    kept[name] = fh.read()
        return (index, files, kept, sorted(set(os.listdir(os.path.join(work, ".git"))) - {"FETCH_HEAD"}), git(work, "--no-optional-locks", "status", "--porcelain=v2", "--branch"),
                git(work, "for-each-ref", "refs/heads", "refs/stash", "refs/tags"), git(work, "stash", "list"), git(work, "ls-remote", "origin", "refs/heads/main"))

    def hosted(name, url, hook=None):
        """A clone whose origin is named by the url, while git goes to the bare repository beside it, which answers a push by the hook."""
        work, bare = repository(name)
        git(work, "remote", "set-url", "origin", url)
        git(work, "config", "url.%s.insteadOf" % bare, url)
        git(bare, "config", "receive.advertisePushOptions", "true")
        if hook:
            put(os.path.join(bare, "hooks", "post-receive"), hook, 0o755)
        return work, bare

    try:
        tempfile.tempdir = aside
        os.environ.update(PATH=tools + os.pathsep + os.environ["PATH"], GH_BODY=body, GIT_TRACE=traced, TMPDIR=aside)

        # a checkout in the middle of a merge, on another branch, with something staged, something untracked and a stash
        work, bare = repository("busy")
        for name, text in (("a.txt", "a\n"), ("b.txt", "b\n")):
            put(os.path.join(work, name), text)
        git(work, "add", "-A")
        git(work, "commit", "-q", "-m", "files")
        git(work, "push", "-q", "origin", "HEAD:main")
        put(os.path.join(work, "b.txt"), "stashed\n")
        git(work, "stash", "push", "-q", "-m", "kept")
        for branch, text in (("theirs", "theirs\n"), ("mine", "mine\n")):
            git(work, "switch", "-q", "-c", branch, "origin/main")
            put(os.path.join(work, "a.txt"), text)
            git(work, "commit", "-q", "-a", "-m", branch)
        subprocess.run(["git", "-C", work, "merge", "theirs"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        put(os.path.join(work, "staged.txt"), "staged\n")
        git(work, "add", "staged.txt")
        put(os.path.join(work, "untracked.txt"), "untracked\n")
        put(os.path.join(work, ".dev-workflows", "project.yml"), "somebody's draft\n")
        before = standing(work)
        check("the checkout is in a merge", "MERGE_HEAD" in before[2] and "u UU" in before[4] and "? untracked.txt" in before[4] and before[6], before[4])
        got = wrote(work, name="Lantern: phase 2 #1")
        check("the first file", got["done"] and got["why"] is None and re.fullmatch("watchbill/project-[0-9a-f]{8}", got["branch"] or "") and
              (got["url"], got["opened"], got["new_key"]) == (None, False, False), got)
        check("the checkout is as it was", standing(work) == before, standing(work))
        check("one branch more", branches(bare) == ["main", got["branch"]], branches(bare))
        check("whose one difference is the file", git(bare, "diff-tree", "-r", "--name-status", "main", got["branch"]) == "A\t.dev-workflows/project.yml")
        made = git(bare, "log", "-1", "--format=%H|%P|%an <%ae>|%cn|%B", got["branch"]).split("|")
        check("one commit on the default branch, in the person's name", made[0].startswith(got["branch"][-8:]) and made[1:] == [
            git(bare, "rev-parse", "main"), "Ana <ana@example.com>", "Ana", "chore: give this project its name for Watchbill"], made)
        project = file_at(bare, got["branch"])
        check("its fields", sorted(project) == ["id", "key", "name"] and project["name"] == "Lantern: phase 2 #1" and
              re.fullmatch("[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}", project["id"]) and
              re.fullmatch("wbp_[A-Za-z0-9_-]{43}", project["key"]), sorted(project))
        check("no temporary file", os.listdir(aside) == [], os.listdir(aside))
        check("it waits from now on", state_of(work)["request"] == {"branch": got["branch"], "url": None}, state_of(work))
        records = os.path.join(tmp, ".claude", "dev-workflows", "opened-prs")
        with open(os.path.join(records, os.listdir(records)[0]), encoding="utf-8") as fh:
            record = json.load(fh)
        check("after-merge.py knows the branch", len(os.listdir(records)) == 1 and [record[x] for x in ("repo_path", "branch", "kind", "command", "head", "pr", "url")] ==
              [work, got["branch"], "specs", "/workflows-core:project", made[0], None, None], record)

        shutil.rmtree(records)
        put(records, "no folder\n")
        git(bare, "branch", "-q", "-D", got["branch"])
        unrecorded = wrote(work, name="Lantern")
        check("a branch that could not be recorded is there all the same", unrecorded["done"] and "not recorded" in unrecorded["why"] and
              "\n" not in unrecorded["why"] and branches(bare) == ["main", unrecorded["branch"]], unrecorded)
        os.unlink(records)
        got = unrecorded
        globals()["_record"] = lambda *args: None  # a Python start each time; the real one runs again below

        # a second one while it waits
        pushes = len(started_with("git")), branches(bare)
        again = wrote(work, name="Orchard")
        check("a second one while the first waits", not again["done"] and again["branch"] == got["branch"] and got["branch"] in again["why"] and
              branches(bare) == pushes[1] and not [a for a in started_with("git")[pushes[0]:] if "push" in a or "commit-tree" in a], again)

        # changes of a file that is there
        work, bare = repository("there to change")
        push(work, "main", yml + "server: %s\n" % team)
        store.save_servers([{"address": team, "key": "wbk_teamkeyteamkey", "receives": "work"},
                            {"address": "https://two.example", "key": "wbk_twokeytwokey", "receives": "work"},
                            {"address": "https://mine.example", "key": "wbk_ownkeyownkey", "receives": "everything"}])
        old = {"id": ident, "name": "Lantern", "key": key, "server": team}
        git(work, "fetch", "-q")  # else the status says anew how far origin's branch is
        for how, wanted, fresh in (
                ({"name": "  Orchard "}, {"name": "Orchard"}, False), ({"new_key": True}, {}, True), ({"approval": True}, {"approval": "admin"}, True),
                ({"server": "https://Two.example/"}, {"server": "https://two.example"}, False), ({"no_server": True}, {"server": None}, False),
                ({"name": "Orchard", "server": "https://two.example", "approval": True}, {"name": "Orchard", "server": "https://two.example", "approval": "admin"}, True)):
            before = standing(work)
            got = wrote(work, **how)
            check("done: %s" % how, got["done"] and got["new_key"] is fresh and standing(work) == before, got)
            project = file_at(bare, got["branch"])
            check("changed by %s" % how, {k: v for k, v in dict(old, **wanted).items() if v and k != "key"} == {k: v for k, v in project.items() if k != "key"}
                  and (project["key"] != key) is fresh, how)
            check("the message of a change", git(bare, "log", "-1", "--format=%s", got["branch"]) == "chore: change this project's Watchbill settings")
            git(bare, "branch", "-q", "-D", got["branch"])
        for how, word in (({}, "Nothing"), ({"name": "Lantern"}, "Nothing"), ({"server": "HTTPS://board.example/"}, "Nothing"),
                          ({"server": "https://else.example"}, "server"), ({"server": "https://mine.example"}, "server"), ({"server": "x"}, "server"),
                          ({"name": " \n\t"}, "empty"), ({"name": "x" * 301}, "300"), ({"name": "Ana's \"Orchard\" #1"}, "quotes")):
            got = wrote(work, **how)
            check("refused: %s" % how, not got["done"] and word in got["why"] and got["branch"] is got["url"] is None and not got["new_key"]
                  and ".example" not in got["why"] and branches(bare) == ["main"], got)
        with open(os.path.join(push(work, "main", yml), ".dev-workflows", "project.yml"), encoding="utf-8") as fh:
            check("the file to change", fh.read() == yml)
        odd = "\ufeff# ours\r\n" + yml.replace("\n", "\r\n") + "owner: marko\r\n"
        push(work, "main", odd)
        got = wrote(work, name="Orchard")
        text = subprocess.run(["git", "-C", bare, "show", got["branch"] + ":.dev-workflows/project.yml"], stdout=subprocess.PIPE).stdout if got["branch"] else b""
        check("a change keeps every other byte", text == odd.replace("Lantern", '"Orchard"').encode("utf-8"), got)
        git(bare, "branch", "-q", "-D", got["branch"])
        push(work, "main", yml + "approval: admin\n")
        got = wrote(work, approval=True)
        check("approval is there already", not got["done"] and "admin" in got["why"] and branches(bare) == ["main"], got)
        got = wrote(work, approval=True, name="Orchard")
        check("and makes no new key beside another change", got["done"] and not got["new_key"] and
              file_at(bare, got["branch"]) == {"id": ident, "name": "Orchard", "key": key, "approval": "admin"}, got)

        # a file that does not count is made anew; approval goes with a new file too
        work, bare = repository("invalid to write")
        push(work, "main", "name: Lantern\nkey: %s\n" % key)
        got = wrote(work, name="Lantern", server=team, approval=True)
        project = file_at(bare, got["branch"])
        check("in place of one that does not count", got["done"] and not got["new_key"] and project["key"] != key and project["id"] != ident and
              (project["server"], project["approval"]) == (team, "admin"), got)

        # what is refused before anything is made
        plain, lonely, empty = (os.path.join(tmp, x) for x in ("write-plain", "write-lonely", "write-empty"))
        for folder in (plain, lonely, empty):
            os.makedirs(folder)
        git(empty, "init", "-q")
        git(lonely, "init", "-q")
        git(lonely, "commit", "-q", "--allow-empty", "-m", "x")
        gone, _ = repository("write-offline")
        git(gone, "remote", "set-url", "origin", os.path.join(tmp, "gone", "lantern-specs.git"))
        for folder, word in ((plain, "repository"), (empty, "commit"), (lonely, "origin"), (gone, "reached"), (repository("write-none", commit=False)[0], "commit")):
            count = len(started_with("git"))
            got = wrote(folder, name="Lantern")
            check("refused in " + os.path.basename(folder), not got["done"] and word in got["why"] and not [a for a in started_with("git")[count:] if "hash-object" in a], got)

        # the specs in a folder of a larger repository, and something else in the folder's place
        work, bare = repository("write-larger", "shop.git")
        put(os.path.join(work, "docs", "specs", "x.md"), "x\n")
        git(work, "add", "-A")
        git(work, "commit", "-q", "-m", "specs")
        git(work, "push", "-q", "origin", "HEAD:main")
        git(work, "config", "remote.origin.fetch", "+refs/heads/main:refs/remotes/origin/main")  # as git clone --single-branch leaves it
        got = wrote(os.path.join(work, "docs", "specs"))
        check("it waits in a clone of one branch too", state_of(os.path.join(work, "docs", "specs"))["request"] == {"branch": got["branch"], "url": None}, got)
        check("in a folder, under the name that is offered", got["done"] and git(bare, "diff-tree", "-r", "--name-status", "main", got["branch"]) ==
              "A\tdocs/specs/.dev-workflows/project.yml" and file_at(bare, got["branch"], "docs/specs/")["name"] == "shop", got)
        work, bare = repository("write-link")
        os.symlink("elsewhere", os.path.join(work, ".dev-workflows"))
        git(work, "add", "-A")
        git(work, "commit", "-q", "-m", "a link")
        git(work, "push", "-q", "origin", "HEAD:main")
        got = wrote(work, name="Lantern")
        check("a link in the folder's place stays", not got["done"] and got["why"] and branches(bare) == ["main"], got)

        # a server that refuses, one that shows the file it refuses, a commit that cannot be made, and a signed one
        work, bare = repository("refusing")
        for hook, line in (("echo 'No branch of that name here'\necho 'error: ask Marko'\nexit 1\n", "No branch of that name here"),
                           ("echo 'Sign in at (https://evil.example/login), HTTPS://evil.example or https://h.example\\@evil.example/x.'\nexit 1\n",
                            "Sign in at ((a link of another host)), (a link of another host) or (a link of another host)."),
                           ("read old new ref\necho; echo '====='\ngit show $new:.dev-workflows/project.yml | grep key:\nexit 1\n", "key:")):
            put(os.path.join(bare, "hooks", "pre-receive"), "#!/bin/sh\n" + hook, 0o755)
            before = standing(work)
            got = wrote(work, name="Lantern")
            check("refused by a hook: " + line, not got["done"] and line in got["why"] and "\n" not in got["why"] and got["branch"] is None and
                  branches(bare) == ["main"] and standing(work) == before and os.listdir(aside) == [] and state_of(work)["state"] == "none", got)
        older = "an-older-key-of-another-form"
        put(os.path.join(bare, "hooks", "pre-receive"), "#!/bin/sh\nread old new ref\necho $(git show main:.dev-workflows/project.yml) wbk_somebodys\nexit 1\n", 0o755)
        other, there = repository("refusing a change")
        push(other, "main", yml.replace(key, older))
        shutil.copy2(os.path.join(bare, "hooks", "pre-receive"), os.path.join(there, "hooks", "pre-receive"))
        got = wrote(other, new_key=True)
        check("nor is a key of another form shown, or one of somebody else's", not got["done"] and "name: Lantern" in got["why"] and older not in got["why"]
              and "somebodys" not in got["why"], got)
        os.unlink(os.path.join(bare, "hooks", "pre-receive"))
        put(os.path.join(work, ".git", "hooks", "pre-push"), "#!/bin/sh\necho 'not today' >&2\nexit 1\n", 0o755)
        got = wrote(work, name="Lantern")
        check("the person's pre-push hook is asked", not got["done"] and got["why"] and branches(bare) == ["main"], got)
        os.unlink(os.path.join(work, ".git", "hooks", "pre-push"))
        git(work, "config", "commit.gpgsign", "true")
        git(work, "config", "gpg.program", "false")
        got = wrote(work, name="Lantern")
        check("a signature that fails", not got["done"] and "sign" in got["why"] and "\n" not in got["why"] and branches(bare) == ["main"], got)
        put(os.path.join(tools, "gpg"), "#!/bin/sh\ncat > /dev/null\necho '[GNUPG:] SIG_CREATED D 1 8 00 1 F' >&2\n"
            "printf -- '-----BEGIN PGP SIGNATURE-----\\n\\nx\\n-----END PGP SIGNATURE-----\\n'\n", 0o755)
        git(work, "config", "gpg.program", os.path.join(tools, "gpg"))
        git(work, "config", "push.followTags", "true")
        git(work, "config", "push.pushOption", "merge_request.merge_when_pipeline_succeeds")
        git(bare, "config", "receive.advertisePushOptions", "true")
        put(os.path.join(bare, "hooks", "post-receive"), "#!/bin/sh\necho $GIT_PUSH_OPTION_COUNT > %s\n" % shlex.quote(os.path.join(tmp, "options")), 0o755)
        git(work, "tag", "-a", "-m", "mine", "v1", "origin/main")
        got = wrote(work, name="Lantern")
        check("signed where the person signs", got["done"] and "\ngpgsig " in git(bare, "cat-file", "commit", got["branch"]), got)
        check("no tag goes along", git(bare, "tag", "--list") == "", git(bare, "tag", "--list"))
        with open(os.path.join(tmp, "options"), encoding="utf-8") as fh:
            options = fh.read().strip()
        check("nor an option of the person's settings", options in ("", "0"), options)
        git(bare, "branch", "-q", "-D", got["branch"])
        git(work, "config", "commit.gpgsign", "false")
        git(work, "config", "user.name", "")
        got = wrote(work, name="Lantern")
        check("no name for the commit", not got["done"] and "'git config user.name" in got["why"] and "'git config user.email" in got["why"] and branches(bare) == ["main"], got)
        git(work, "config", "--unset", "user.name")
        os.environ["GIT_CONFIG_GLOBAL"] = os.devnull
        git(work, "config", "user.useConfigOnly", "true")
        got = wrote(work, name="Lantern")
        check("nor an address", not got["done"] and "'git config user.email" in got["why"] and branches(bare) == ["main"], got)
        os.environ["GIT_CONFIG_GLOBAL"] = held["GIT_CONFIG_GLOBAL"]

        # a push that goes to another repository
        work, bare = repository("pushed elsewhere")
        other = repository("the other one")[1]
        git(work, "config", "remote.origin.pushurl", other)
        got = wrote(work, name="Lantern")
        check("a push that goes elsewhere is not made", not got["done"] and "pushurl" in got["why"] and branches(bare) == branches(other) == ["main"], got)

        # a clone that left out the files, and the command that the refusal names
        work, bare = repository("without files")
        git(bare, "config", "uploadpack.allowFilter", "true")
        git(bare, "config", "uploadpack.allowAnySHA1InWant", "true")
        part = os.path.join(tmp, "without files", "part")
        git(tmp, "clone", "-q", "--filter=blob:none", "file://" + bare, part)
        push(work, "main", yml)
        try:
            got = wrote(part, name="Orchard")
        except git_read.NotRun as e:
            got = {"done": None, "why": str(e)}
        named = re.search("'git (cat-file -e [0-9a-f]+:[./a-z-]+)'", got["why"] or "")
        check("a clone without the file says what brings it", got["done"] is False and named, got)
        if named:
            git(part, *named.group(1).split())
            got = wrote(part, name="Orchard")
            check("and then it works", got["done"] and file_at(bare, got["branch"]) == {"id": ident, "name": "Orchard", "key": key}, got)

        # the hosts
        links = {"bitbucket": "https://bitbucket.org/ana/lantern-specs/pull-requests/new?source=$b&t=1", "else": "https://evil.example/ana/lantern-specs?b=$b",
                 "own": "https://h.example/ana/lantern-specs/compare/main...$b", "trick": "https://evil.example\\\\@h.example/$b",
                 "terms": "https://bitbucket.org/product/terms", "list": "https://bitbucket.org/ana/lantern-specs/pull-requests/"}
        answers = {name: SAYS + "echo; echo \"Create pull request for $b:\"\n" + "".join("echo \"  %s\"\n" % links[x] for x in lines) for name, lines in (
            ("bitbucket", ("bitbucket",)), ("else", ("else", "trick")), ("both", ("else", "own")), ("none", ()), ("terms", ("terms",)), ("list", ("terms", "list")))}
        new = "https://bitbucket.org/ana/lantern-specs/pull-requests/new?source=watchbill%%2F%s&dest=main"
        for origin, hook, wanted in (
                ("git@bitbucket.org:ana/lantern-specs.git", "bitbucket", "https://bitbucket.org/ana/lantern-specs/pull-requests/new?source=watchbill/%s&t=1"),
                ("git@bitbucket.org:ana/lantern-specs.git", "else", new), ("git@bitbucket.org:ana/lantern-specs.git", "none", new),
                ("git@bitbucket.org:ana/lantern-specs.git", "terms", new), ("git@bitbucket.org:ana/lantern-specs.git", "list", links["list"] + "%.0s"),
                ("git@h.example:ana/lantern-specs.git", "both", "https://h.example/ana/lantern-specs/compare/main...watchbill/%s"),
                ("git@h.example:ana/lantern-specs.git", "else", None), ("git@h.example:ana/lantern-specs.git", "none", None)):
            work, bare = hosted("%s says %s" % (re.search("@(.*):", origin).group(1), hook), origin, answers[hook])
            got = wrote(work, name="Lantern")
            check("the link at %s, where its answer has %s" % (origin, hook), got["done"] and not got["opened"] and got["why"] is None and
                  got["url"] == (wanted and wanted % got["branch"].split("/")[1]), got)

        pull, compare = "https://github.com/ana/lantern-specs/pull/7", "https://github.com/ana/lantern-specs/compare/main...%s?expand=1"
        for how, wanted, opened in (("in", pull, True), ("out", compare, False), ("failing", compare, False), ("elsewhere", compare, False), ("absent", compare, False)):
            work, bare = hosted("gh " + how, "git@github.com:ana/lantern-specs.git")
            os.environ.update(GH_IS=how, GH_HOST_SAID="evil.example" if how == "elsewhere" else "")
            if how == "absent":
                os.environ["PATH"] = os.path.join(tmp, "no-gh")
                put(os.path.join(tmp, "no-gh", "git"), '#!/bin/sh\nexec %s "$@"\n' % shlex.quote(shutil.which("git", path=held["PATH"])), 0o755)
            before = len(started)
            globals()["_record"] = recorded if how == "in" else lambda *args: None
            got = wrote(work, name="Lantern")
            os.environ["PATH"] = tools + os.pathsep + held["PATH"]
            asked = [args for args, _ in started[before:] if os.path.basename(args[0]) == "gh"]
            check("gh %s" % how, got["done"] and got["opened"] is opened and got["url"] == (wanted if opened else wanted % got["branch"]), got)
            check("why gh %s opened none" % how, (got["why"] is None) is (how in ("in", "out", "absent")) and "\n" not in (got["why"] or "") and "evil" not in (got["why"] or ""), got)
            if how == "in":
                check("what gh is asked", asked[0][1:] == ["auth", "status", "--hostname", "github.com"] and len(asked) == 2 and asked[1][1:-1] == [
                    "pr", "create", "-R", "github.com/ana/lantern-specs", "--base", "main", "--head", got["branch"], "--title",
                    "chore: give this project its name for Watchbill", "--body-file"], asked)
                with open(body, encoding="utf-8") as fh:
                    text = fh.read()
                check("the request's text", text.count(". ") + text.count(".\n") == 3 and "merged" in text and "key" in text and "\n" not in text.strip(), text)
                said.append(text)
                with open(max((os.path.join(records, x) for x in os.listdir(records)), key=os.path.getmtime), encoding="utf-8") as fh:
                    record = json.load(fh)
                check("its number and address are recorded", (record["pr"], record["url"], record["branch"]) == (7, pull, got["branch"]), record)
            elif how == "failing":
                check("gh's links", got["why"] == "gh could not open the pull request: pull request create failed: see (a link of another host), or https://github.com/login.", got)
            elif how == "out":
                check("gh is asked for nothing where it is not signed in", len(asked) == 1, asked)
        work, bare = hosted("too long", "git@github.com:ana/%s.git" % ("x" * 400))
        got = wrote(work, name="Lantern")
        check("an address too long for a page", got["done"] and (got["url"], got["opened"], got["why"]) == (None, False, None), got)
        work, _ = hosted("gh waits", "git@github.com:ana/lantern-specs.git")
        push_name = wrote(work, name="Lantern")["branch"]
        got = wrote(work, name="Lantern")
        check("the page of the one that waits", (got["done"], got["branch"], got["url"]) == (False, push_name, compare % push_name), got)

        # a signal during the push, and one once the branch is there
        work, bare = repository("push interrupted")
        put(os.path.join(work, ".git", "hooks", "pre-push"), "#!/bin/sh\nkill -INT %d\nsleep 5\n" % os.getpid(), 0o755)
        with contextlib.redirect_stderr(io.StringIO()) as told:
            code = main(["write", "--specs", work, "--name", "Lantern", "--not-public"])
        said.append(told.getvalue())
        check("an interrupted push names the branch too", code == 2 and re.search("interrupted: the branch watchbill/project-[0-9a-f]{8} was being pushed, and look says", told.getvalue())
              and branches(bare) == ["main"], told.getvalue())
        work, bare = hosted("gh interrupted", "git@github.com:ana/lantern-specs.git")
        shutil.rmtree(records)
        os.environ["GH_IS"], globals()["_record"] = "interrupted", recorded
        with contextlib.redirect_stderr(io.StringIO()) as told:
            code = main(["write", "--specs", work, "--name", "Lantern"])
        globals()["_record"], os.environ["GH_IS"] = lambda *args: None, "in"
        said.append(told.getvalue())
        check("an interrupted request names the branch", code == 2 and told.getvalue().count("\n") == 1 and branches(bare)[1:] == re.findall("watchbill/project-[0-9a-f]{8}", told.getvalue()), told.getvalue())
        check("which is recorded", len(os.listdir(records) if os.path.isdir(records) else []) == 1 and os.listdir(aside) == [], os.listdir(aside))

        for how in ("options", "no options", "not open", "another host"):
            work, bare = hosted("gitlab " + how, "git@git.example.com:acme/shop.git", forge.HOOK if how != "not open" else forge.HOOK.replace(
                'if not g("rev-parse", "--verify", "--quiet", "refs/heads/" + t):', "if True:").replace("does not exist", "see https://evil.example/a or https://git.example.com/help"))
            git(bare, "config", "receive.advertisePushOptions", "false" if how == "no options" else "true")
            if how == "another host":
                put(os.path.join(bare, "hooks", "post-receive"), forge.HOOK.replace("https://git.example.com/", "https://web.example/"), 0o755)
            before = standing(work)
            got = wrote(work, name="Lantern")
            check("the checkout at a GitLab, " + how, got["done"] and standing(work) == before and branches(bare) == ["main", got["branch"]], got)
            if how == "options":
                check("the push opens the merge request", (got["url"], got["opened"], got["why"]) == ("https://git.example.com/acme/shop/-/merge_requests/1", True, None), got)
                with open(os.path.join(bare, "requests", "1"), encoding="utf-8") as fh:
                    asked = fh.read()
                said.append(asked)
                check("what it asks for", asked.split("\n", 3) == [got["branch"] + " open", "main", "chore: give this project its name for Watchbill", text.strip()], asked)
            elif how == "another host":
                check("a request that GitLab names by another host has origin's", (got["url"], got["opened"], got["why"]) == ("https://git.example.com/acme/shop/-/merge_requests/1", True, None), got)
            else:
                check("the page that opens one, " + how, not got["opened"] and got["url"].startswith("https://git.example.com/acme/shop/-/merge_requests/new?") and
                      got["branch"].replace("/", "%2F") in got["url"] and got["why"], got)
                check("a GitLab's links, " + how, "evil" not in got["why"] and ("see (a link of another host) or https://git.example.com/help" in got["why"]) is (how == "not open"), got)

        # who can read the key
        public = [None]
        globals()["_probe"] = lambda url: public[0]
        both = [hosted("read by " + x, "git@h.example:ana/lantern-specs.git") for x in ("none", "there", "admin")]
        for (work, _), text in zip(both[1:], (yml, yml + "approval: admin\n")):
            push(work, "main", text)
            git(work, "fetch", "-q")

        def objects(repo):
            return git(repo, "cat-file", "--batch-all-objects", "--batch-check")
        none, there, admin = both
        for seen, (work, bare), how, needs, done, word in (
                (True, none, {}, "approval", False, "--approval"), (True, none, {"not_public": True}, "approval", False, "--not-public"), (True, none, {"approval": True}, None, True, None),
                (True, there, {"new_key": True}, "approval", False, "--approval"), (True, there, {"new_key": True, "approval": True}, None, True, None),
                (True, admin, {"new_key": True}, None, True, None), (True, there, {"name": "Orchard"}, None, True, "--approval"), (True, admin, {"name": "Orchard"}, None, True, None),
                (True, admin, {"name": "Orchard", "not_public": True}, None, True, "--not-public"), (True, there, {"server": team, "not_public": True}, None, True, "--not-public"),
                (None, none, {}, "visibility", False, "--not-public"), (None, none, {"not_public": True}, None, True, None), (None, none, {"approval": True}, None, True, None),
                (None, there, {"new_key": True}, "visibility", False, "--not-public"), (None, there, {"new_key": True, "not_public": True}, None, True, None),
                (None, admin, {"new_key": True}, None, True, None), (None, there, {"name": "Orchard"}, None, True, None),
                (False, none, {}, None, True, None), (False, there, {"new_key": True}, None, True, None), (False, there, {"name": "Orchard"}, None, True, None)):
            public[0] = seen
            before = None if done else (objects(bare), objects(work))
            got = wrote(work, **dict({"name": "Lantern", "not_public": False} if work == none[0] else {"not_public": False}, **how))
            row = "public %s, %s, %s: " % (seen, os.path.basename(os.path.dirname(work)), how)
            check(row + "done and needs", (got["done"], got["needs"]) == (done, needs), got)
            check(row + "why", word in (got["why"] or "") if word else got["why"] is None, got)
            if not done:
                check(row + "nothing left this machine, or was made on it", (objects(bare), objects(work)) == before and branches(bare) == ["main"], branches(bare))
            if got["done"]:
                check(row + "admin", ("approval" in file_at(bare, got["branch"])) is ("approval" in how or work == admin[0]), got)
                git(bare, "branch", "-q", "-D", got["branch"])

        # two at the same moment: a hook holds each push until both are there
        work, bare = repository("two at once")
        both = os.path.join(tmp, "both")
        os.makedirs(both)
        put(os.path.join(work, ".git", "hooks", "pre-push"), '#!/bin/sh\n: > %s/$$\nn=0\nuntil [ "$(ls %s | wc -l)" -ge 2 ] || [ $n -gt 200 ]; do sleep 0.05; n=$((n + 1)); done\n' % (
            (shlex.quote(both),) * 2), 0o755)
        before = standing(work)
        calls = [subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), "write", "--specs", work, "--name", name, "--server", team, "--approval"],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE) for name in ("Lantern", "Orchard")]
        ends = [call.communicate() for call in calls]
        said += [(out + err).decode("utf-8", "replace") for out, err in ends]
        got = [json.loads(out) for out, _ in ends]
        check("two at once", [call.returncode for call in calls] == [0, 0] and all(x["done"] for x in got) and [err for _, err in ends] == [b"", b""], ends)
        check("each has its branch", branches(bare) == sorted(["main"] + [x["branch"] for x in got]) and standing(work) == before and
              [file_at(bare, x["branch"])["name"] for x in got] == ["Lantern", "Orchard"] and os.listdir(aside) == [], branches(bare))

        # the command
        for args, code in ((("--name", "Lantern"), 2), (("--specs", work, "--server", team, "--no-server"), 2), (("--specs", plain), 0), (("--specs", work), 0)):
            done = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "write", *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            said.append((done.stdout + done.stderr).decode("utf-8", "replace"))
            check("the command with %s" % (args,), done.returncode == code and (done.stderr.count(b"\n") == 1 and not done.stdout if code else
                  sorted(json.loads(done.stdout)) == ["branch", "done", "needs", "new_key", "opened", "url", "why"] and not done.stderr), done)

        on[0], stray = False, "wbk_" + "typedinthewrongplace"  # no program of the script's is given it
        for args in (("look", "--specs", work, stray), ("write", "--specs", work, "wbp_" + stray[4:]), (stray,)):
            done = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            check("a key in the wrong place of %s" % args[0][:5], done.returncode == 2 and not done.stdout and done.stderr.count(b"\n") == 1 and b"wrongplace" not in done.stderr, done)
        on[0] = True
        # a signal while the commit is made: the stand-in for git sends it to the script, which started it
        work, bare = repository("ended")
        real = shutil.which("git", path=held["PATH"])
        for name in ("TERM", "HUP"):
            put(os.path.join(tools, "git"), '#!/bin/sh\ncase " $* " in *" write-tree "*) kill -%s $PPID; sleep 2;; esac\nexec %s "$@"\n' % (name, shlex.quote(real)), 0o755)
            before = standing(work)
            done = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "write", "--specs", work, "--not-public"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            said.append((done.stdout + done.stderr).decode("utf-8", "replace"))
            check("ended by SIG%s" % name, done.returncode == 2 and not done.stdout and done.stderr == b"watchbill_project.py: interrupted\n" and branches(bare) == ["main"], done)
            check("and nothing is left behind by SIG%s" % name, standing(work) == before and os.listdir(aside) == [], (sorted(os.listdir(os.path.join(work, ".git"))), os.listdir(aside)))
        os.unlink(os.path.join(tools, "git"))

        # no key anywhere but in the commits
        on[0] = False
        with open(traced, encoding="utf-8", errors="replace") as fh:
            trace = fh.read()
        keys = set()
        for folder in sorted(os.listdir(tmp)):
            for name in os.listdir(os.path.join(tmp, folder)) if os.path.isdir(os.path.join(tmp, folder)) else ():
                at = os.path.join(tmp, folder, name)
                if os.path.isdir(os.path.join(at, "objects")) or os.path.isdir(os.path.join(at, ".git", "objects")):
                    held_ = subprocess.run(["git", "-C", at, "cat-file", "--batch-all-objects", "--batch"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
                    keys |= {x.decode() for x in re.findall(rb"^key: (wbp_\S+)", held_, re.MULTILINE)}
        for name, text in (("what it says", "\n".join(said)), ("the programs it starts", "\n".join(map(str, started))), ("those that git starts", trace)):
            check("no key in " + name, len(keys) > 20 and not [k for k in keys if k in text] and not re.search(r"wb[pk]_\w{4}", text), name)
        check("and both lists are whole", started_with("gh", "pr", "create") and "commit-tree" in trace and "pre-receive" in trace and len(said) > 40, len(said))
    finally:
        on[0] = False
        tempfile.tempdir, globals()["_record"], globals()["_probe"] = temp, recorded, probe
        store.save_servers([])
        os.environ.clear()
        os.environ.update(held)


def _tree(work, text, git):
    """The tree of a project.yml alone, made in the repository's object store."""
    blob = subprocess.run(["git", "-C", work, "hash-object", "-w", "--stdin"], input=text.encode(), check=True, stdout=subprocess.PIPE).stdout.decode().strip()
    inner = subprocess.run(["git", "-C", work, "mktree"], input=("100644 blob %s\tproject.yml\n" % blob).encode(), check=True, stdout=subprocess.PIPE).stdout.decode().strip()
    return subprocess.run(["git", "-C", work, "mktree"], input=("040000 tree %s\t.dev-workflows\n" % inner).encode(), check=True, stdout=subprocess.PIPE).stdout.decode().strip()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
