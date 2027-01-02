#!/usr/bin/env python3
"""forge.py — which forge a repository's origin is, and a GitLab merge request opened by the push itself.

  forge.py which --repo <path>
  forge.py push  --repo <path> --branch <name> --target <name> --title <text> --body-file <file> [--draft]
  forge.py find  --repo <path> --branch <name>
  forge.py search --repo <path> --text <text> [--open]
  forge.py --selftest

It implements workflows-core's phase-handoff §2.6.2; a change here is a change there, and to --selftest. GitLab opens a
merge request from a push that carries options, with the right the push already needs and no other tool: measured on a
self-managed GitLab on 2026-12-23, and what it printed there is what the self-test's stand-in prints.

which: {"forge": "github" | "gitlab" | "other", "host", "slug", "sure"}. gitlab only where the server says so: the host is
  gitlab.com, its ssh greeting opens "Welcome to GitLab", or, over https, where nothing greets, origin holds a
  refs/merge-requests/ ref -- then sure is false, since such refs can be carried over, until a push is answered. A host's name proves nothing. Read-only and capped.
push: pushes <branch> with a merge request asked for into <target>, for a gitlab origin alone:
  {"pushed", "why", "request": {"number", "url", "existed", "open"} | null, "draft", "note", "new": <url>, "forge"}, and
  "left_out", the person's lines, where what looks like a password or a token went out of the title or the text before the
  push, or where they could not be looked through (published_text.py).
  why: git's or the server's first line where nothing was pushed. note: why no request came, or what to know of the one that
  did. new: the page that opens one, its title filled in. existed: null where origin's requests could not be read before the
  push. open: true; or, of a request the push did not touch, what find's state says, null where that is null. forge: other where the answer was no GitLab's: the branch is pushed, and
  its pull request is another tool's to open.
  A branch that may have an open request keeps the title, text and target a person gave it: the push then adds its commits
  alone, and under --draft the draft mark. So it is too where origin's requests cannot be read. A text no push option can
  carry is cut, and note says so. A server that takes no options gets the branch. Nothing is pushed twice, forced or deleted.
find: {"number", "url", "state", "draft"} of the request whose head is the commit origin holds <branch> at, or nulls. state:
  open, closed or merged as glab, GitLab's own client, says it, where it is installed and logged in to that host; without it,
  merged where a commit of origin's, made after the request's head and not held by it, names the request as GitLab's merge
  commits do, and otherwise null: git shows no more. Of several, the open one; one that glab gives to another branch or a fork
  is none. draft: null where glab did not say.
search: {"requests": [{"number", "url", "state", "draft", "branch", "lines"}]}, those whose title or text holds <text>, newest
  first, none from a fork, and the lines that hold it; --open: the open ones alone. Through glab alone: exit 2 where it cannot,
  and where it gave as many as were asked for, 100, since more can stand behind them.
The specs handoff makes the push itself, with plan()'s options, and reads the answer with answer().

Exit 0: it ran, one JSON object on stdout. Exit 2: it could not, one line on stderr. No URL printed holds a credential, and
what a server says is printed as data, one line of it. Python standard library only, 3.9 on.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import signal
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
PROBE_CAP, GREET_CAP, PUSH_CAP = 20, 10, 300
OPTION = 65000  # bytes of the longest push option git sends whole
TITLE = 255     # characters of the longest title GitLab takes
MOVED = 3600    # seconds after a push by which GitLab has long moved an open request's head to it
SHORT = 300  # of a server's line
SSH_NAMES = {"ssh.github.com": "github.com", "altssh.gitlab.com": "gitlab.com",  # a host's names for ssh over another port
             "altssh.bitbucket.org": "bitbucket.org", "ssh.bitbucket.org": "bitbucket.org"}


class Stop(Exception):
    pass


def _run(argv, cap=PROBE_CAP, without=()):
    """The call's CompletedProcess, or None where it could not start or the cap ended it. It runs in a session of its own, so
    nothing it starts can prompt, and the cap ends all of it. The clone's own ssh settings hold. Of the environment it gets no
    variable that <without> names."""
    try:
        p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True,
                             env=dict({k: v for k, v in os.environ.items() if k not in without}, GIT_TERMINAL_PROMPT="0", LC_ALL="C", LANGUAGE="", GLAB_CHECK_UPDATE="false", GLAB_NO_PROMPT="1", NO_PROMPT="1"))
    except OSError:
        return None
    try:
        out, err = p.communicate(timeout=cap)
        return subprocess.CompletedProcess(argv, p.returncode, out, err)
    except subprocess.TimeoutExpired:
        for sent in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(p.pid, sent)
                p.communicate(timeout=5)
            except (OSError, subprocess.TimeoutExpired):
                pass
        return None


def git(root, *args, cap=PROBE_CAP):
    """Plain git: each read here is of refs, commits or settings, with no signature asked for, which runs nothing the clone's
    configuration names, or asks origin and means to."""
    return _run(["git", "-C", root, *args], cap)


def _ssh(root, *args, cap=PROBE_CAP):
    """ssh as git would run it for <root>: the command its settings name, else ssh."""
    r = git(root, "config", "--get", "core.sshCommand")
    own = os.environ.get("GIT_SSH_COMMAND") or (r.stdout.decode("utf-8", "replace").strip() if r and r.returncode == 0 else "")
    return _run(["sh", "-c", own + ' "$@"', "ssh", *args] if own else ["ssh", *args], cap)


def _core():
    """specs-git.py, whose owner-repo and redaction rules are the family's own."""
    spec = importlib.util.spec_from_file_location("dw_specs_git_for_forge", os.path.join(HERE, "specs-git.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


# Of git's own words those that say why it failed: its messages, a ref it could not push, and, under one of them, a file's
# name on a tab and the sentence that ends a refusal. A hint, and a command to type, which git names behind a tab, are advice.
_WHY = re.compile(r"(?:fatal|error|warning): |\s*! \[|\t(?!git )|Please |and the repository exists")


def git_said(core, r):
    """Why the git call <r> failed, on one line: from the first fatal:, error:, refused ref or usual message of ssh's, a forge's
    or gpg's on (session-branch.py's _FIXED), "" where there is none. Only these and git's own words, no hook's either, since a
    hook prints what it likes, under set -x a password (its streams); a credential is stripped, and only then are they cut."""
    usual = core.sb._FIXED.fullmatch
    lines = [x for x in core.sb.streams(r, hooks=False)[0].splitlines() if _WHY.match(x) or usual(x)]
    first = next((n for n, x in enumerate(lines) if x.lstrip().startswith(("fatal:", "error:", "! [")) or usual(x)), len(lines))
    return " ".join(" ".join(core.redact_text("\n".join(lines[first:])).split())[:500].split())


def _line(raw, *starts):
    """The first line of what git or a server printed that opens with one of <starts>, else its first line, else None: as
    data, no credential in it, on one line."""
    text = _core().redact_text(raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw)
    lines = [" ".join(x.replace("remote:", " ", 1).split()) if x.startswith("remote:") else " ".join(x.split()) for x in text.splitlines()]
    lines = [x for x in lines if x.strip("= ")]
    said = next((x for x in lines if starts and x.lower().startswith(starts)), lines[0] if lines else None)
    return "".join(c if c.isprintable() else " " for c in said)[:SHORT] if said else None


def origin(root):
    """(origin's URL, the host ssh or https reaches, its path without `.git`, its port), Nones where it has none: as git expands
    it, and as it is written where that names no host."""
    r = git(root, "rev-parse", "--git-dir")
    if r is None or r.returncode:
        raise Stop("--repo is no git repository")
    first = None
    for ask in (("remote", "get-url", "origin"), ("config", "--get", "remote.origin.url")):
        r = git(root, *ask)
        url = r.stdout.decode("utf-8", "replace").strip() if r and r.returncode == 0 else ""
        first = url if first is None else first
        # A web URL's query can hold a token, and one with an @ after its ? names no host safely; <transport>::<address> names none.
        at = re.sub(r"[?#].*", "", url) if re.match(r"https?://", url, re.I) else url
        m = re.match(r"^(https?|ssh)://(?:[^/@]*@)?([^/:@]+)(?::(\d+))?/(.+)$", at, re.I) or re.match(r"^()(?:[^/@:]+@)?([^/:@]+)()(?<!\\):(?!//|:)([^\\].*)$", at)
        if m and not re.match(r"^[A-Za-z]:[\\/]", url) and "@" not in m.group(4) + url[len(at):]:
            return url, m.group(2), re.sub(r"\.git$", "", m.group(4).strip("/")), m.group(3) or None
    return first, None, None, None


def ssh_host(root, host):
    """The host that <host> of an ssh origin stands for: what `ssh -G` names for it, an alias of ~/.ssh/config among them, and of
    SSH_NAMES the web's name."""
    r = _ssh(root, "-G", host)
    real = re.search(r"(?m)^hostname (\S+)$", r.stdout.decode("utf-8", "replace")) if r and r.returncode == 0 else None
    host = real.group(1) if real else host
    return SSH_NAMES.get(host.lower(), host)


def which(root):
    return {k: v for k, v in _which(root).items() if k != "web"}


def _which(root):
    url, host, slug, port = origin(root)
    out = {"forge": "other", "host": host, "slug": slug, "web": None, "sure": True}
    if not host:
        return out
    web = re.match(r"(https?)://", url, re.I)
    if not web:  # an alias of ~/.ssh/config names another host
        out["host"] = ssh_host(root, host)
    out["web"] = "%s://%s%s" % (web.group(1).lower() if web else "https", out["host"], ":" + port if web and port else "")
    if out["host"].lower() == "github.com":
        return dict(out, forge="github")
    if out["host"].lower() == "gitlab.com":
        return dict(out, forge="gitlab")
    if web:  # nothing greets: what origin holds is a sign, and the answer to a push settles it
        r = git(root, "ls-remote", "origin", "refs/merge-requests/*/head")
        return dict(out, forge="gitlab", sure=False) if r and r.returncode == 0 and b"refs/merge-requests/" in r.stdout else out
    user = re.match(r"^(?:ssh://)?([^/@:]+)@", url)
    r = _ssh(root, "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", *(["-p", port] if port else []), "-T", (user.group(1) + "@" if user else "") + host, cap=GREET_CAP)
    return dict(out, forge="gitlab") if r and re.match(rb"\s*Welcome to GitLab\b", r.stdout) else out


def _page(at, rest):
    return "%s/%s/-/merge_requests/%s" % (at["web"], at["slug"], rest)


def page(root, branch, target, title):
    """The page that opens a merge request for <branch>, its title filled in."""
    at = _which(root)
    if not at["host"]:
        raise Stop("origin names no host")
    return _new(at, branch, target, title)


def _new(at, branch, target, title):
    return _page(at, "new?" + urllib.parse.urlencode([("merge_request[source_branch]", branch), ("merge_request[target_branch]", target), ("merge_request[title]", title)]))


def held(root, branch, target=None):
    """(every merge request's number origin holds, {number: head} of those that may be <branch>'s, origin's tip of it): the head is that tip,
    or, with <target>, a commit of the branch that is not in it and no other branch's tip -- a server moves a request's head
    some time after the push, and a branch can stand on another one with a request of its own. Where this clone saw that tip at
    origin MOVED ago, the head of a request of its own is there by now, and any other commit's is another branch's.
    None where origin could not be read: that is not the same as holding none."""
    r = git(root, "ls-remote", "origin", "refs/heads/*", "refs/merge-requests/*/head", cap=60)
    if r is None or r.returncode:
        return None
    said = r.stdout.decode("utf-8", "replace")
    tips = {b: c for c, b in re.findall(r"(?m)^([0-9a-f]+)\trefs/heads/(.+)$", said)}
    tip = tips.pop(branch, None)
    every = {int(n): c for c, n in re.findall(r"(?m)^([0-9a-f]+)\trefs/merge-requests/(\d+)/head$", said)}
    mine = {tip} if tip else set()
    if target and every and tip and not _settled(root, branch, tip):  # a branch origin never held has no request yet
        r = git(root, "rev-list", "--max-count=5000", "refs/heads/" + branch, "--not", "refs/remotes/origin/" + target)
        if r is None or r.returncode:
            r = git(root, "rev-list", "--max-count=500", "refs/heads/" + branch)
        mine |= set(r.stdout.decode().split()) - set(tips.values()) if r and r.returncode == 0 else set()
    return sorted(every), {n: every[n] for n in sorted(every) if every[n] in mine}, tip


def _settled(root, branch, tip):
    """Whether this clone's own log of origin's <branch> ends at <tip> and was last written MOVED ago or longer: by its file's
    date, since the one in an entry is the committer's and can be set to any."""
    r = git(root, "reflog", "show", "--no-show-signature", "--max-count=1", "--format=%H", "refs/remotes/origin/" + branch, "--")
    at = git(root, "rev-parse", "--path-format=absolute", "--git-path", "logs/refs/remotes/origin/" + branch)
    try:
        return bool(r and at and r.stdout.decode().strip() == tip and time.time() - os.path.getmtime(os.fsdecode(at.stdout).rstrip("\n")) >= MOVED)
    except OSError:
        return False


STATES = {"opened": "open", "locked": "open", "closed": "closed", "merged": "merged"}  # locked: while it is being merged


TOKENS = ("GITLAB_TOKEN", "GITLAB_ACCESS_TOKEN", "OAUTH_TOKEN")  # what glab takes for a login before any that it holds
SERVERS = ("GITLAB_HOST", "GITLAB_URI", "GL_HOST")  # what names its server, the first that is set


def _others(host):
    """Those of TOKENS in the environment that are not for <host>. A token there is for the server GITLAB_HOST names, or
    glab's own setting, or else gitlab.com: glab's rule by now (docs.gitlab.com/cli/authentication, 2026-12-26), where
    1.138.0 still sends it to any host it is asked about. Without it glab uses the login it holds for <host>, if any."""
    held = [name for name in TOKENS if os.environ.get(name)]
    named = next(filter(None, map(os.environ.get, SERVERS)), None) if held else None
    if held and not named:
        r = _run(["glab", "config", "get", "host"], without=TOKENS)
        named = r.stdout.decode("utf-8", "replace").strip() if r and r.returncode == 0 else ""
    server = re.sub(r"^https?://", "", named or "gitlab.com", flags=re.I).partition("/")[0].partition(":")[0]
    return () if server.lower() == host.lower() else held


def asked(at, rest):
    """("answered", GitLab's answer about origin's project), asked by glab, the user's own client, with the login it holds for
    that host; or, with None, why there is none: "capped", it is not installed or did not end in time, so that asking again
    is no use; "no-answer", it failed, as where it holds no login there or nothing of that kind is; "malformed", no JSON. It
    only reads. The host is given without a port, which glab refuses there: a server on a port of its own is told to it once,
    at `glab auth login --api-host`."""
    r = _run(["glab", "api", "--hostname", at["host"], "projects/%s/%s" % (urllib.parse.quote(at["slug"], safe=""), rest)], without=_others(at["host"])) if shutil.which("glab") else None
    if r is None or r.returncode:
        return "capped" if r is None else "no-answer", None
    try:
        return "answered", json.loads(r.stdout)
    except (ValueError, RecursionError):
        return "malformed", None


def _glab(at, rest):
    """asked's answer, None where there is none."""
    return asked(at, rest)[1]


def _inside(x):
    """Whether GitLab says of the request <x> that its branch is in the project itself: in a fork anybody can push one of that
    name, and write what they like in the request's text."""
    return isinstance(x.get("source_project_id"), int) and x["source_project_id"] == x.get("target_project_id")


def state(root, at, branch, n, head):
    """(open, closed or merged; whether it is a draft; whether it is <branch>'s) of request <n>, whose head is <head>: None
    where nothing says it. glab says all three. Without it, a commit of origin's, as last fetched, that names the request as
    GitLab's own merge commits do says that it was merged -- where the head does not hold it and it is no older than that
    head, since a project moved to another server brings commits that name numbers its new requests are given again."""
    got = _glab(at, "merge_requests/%d" % n)
    if isinstance(got, dict) and got.get("iid") == n and got.get("state") in STATES:
        own = got.get("source_branch") in (None, branch) and _inside(got)
        return STATES[got["state"]], got["draft"] if isinstance(got.get("draft"), bool) else None, own
    r = git(root, "log", "-1", "--no-show-signature", "--format=%ct", head, "--")  # `show -s` wants the commit's tree, which a partial clone can lack
    when = r.stdout.decode().strip() if r and r.returncode == 0 else ""
    named = "See merge request %s!%d" % (at["slug"], n)
    r = git(root, "log", "--no-show-signature", "--remotes=origin", "--since=" + when, "--fixed-strings", "--grep=" + named, "--format=%B", "--not", head) if when.isdigit() else None
    return ("merged" if r and r.returncode == 0 and named in r.stdout.decode("utf-8", "replace").splitlines() else None), None, None


def _of(root, at, branch, heads):
    """(number, state, draft) of <branch>'s request among several that may be, {number: head}: the open one, else the newest,
    and none that glab gives to another branch or a fork."""
    said = [(n, *state(root, at, branch, n, heads[n])) for n in sorted(heads)[::-1][:5]]
    said = [x[:3] for x in said if x[3] is not False]
    return next((x for x in said if x[1] == "open"), said[0]) if said else (None, None, None)


def _request(root, at, branch, heads, known):
    """What push says of a request it had no answer about, or None."""
    n, now, _ = _of(root, at, branch, heads)
    return {"number": n, "url": _page(at, n), "existed": None if known is None else n in known, "open": None if now is None else now == "open"} if n else None


def find(root, branch):
    at = _which(root)
    if at["forge"] != "gitlab":
        raise Stop("origin is no GitLab")
    got = held(root, branch)
    if got is None:
        raise Stop("origin's merge requests could not be read")
    n, now, draft = _of(root, at, branch, got[1])
    return {"number": n, "url": _page(at, n) if n else None, "state": now, "draft": draft}


ROWS = 100  # the most GitLab gives a page, and the search reads one


def search(root, text, only_open=False):
    at = _which(root)
    if at["forge"] != "gitlab":
        raise Stop("origin is no GitLab")
    if not shutil.which("glab"):
        raise Stop("glab is not installed")
    got = _glab(at, "merge_requests?" + urllib.parse.urlencode([("state", "opened" if only_open else "all"), ("in", "title,description"), ("per_page", ROWS), ("search", text)]))
    if not isinstance(got, list):
        raise Stop("glab gave no answer for %s; glab auth status --hostname %s says whether it is logged in there%s" % (at["host"], at["host"], (
            ", and the token in %s is not sent to it: where it is for that server, set GITLAB_HOST to %s" % (" and ".join(_others(at["host"])), at["host"])) if _others(at["host"]) else ""))
    if len(got) >= ROWS:  # whatever they are: another one of the project's own can stand behind them
        raise Stop("GitLab gave %d merge requests, as many as were asked for, so there can be more, and these are not the answer" % len(got))
    out, want = [], " ".join(text.split()).lower()
    for x in got:
        if not isinstance(x, dict) or not isinstance(x.get("iid"), int) or not _inside(x):
            continue
        lines = [ln for ln in [str(x.get("title") or "")] + str(x.get("description") or "").splitlines() if want in " ".join(ln.split()).lower()]
        if lines:
            out.append({"number": x["iid"], "url": _page(at, x["iid"]), "state": STATES.get(x.get("state")), "draft": x.get("draft") is True,
                        "branch": _line(str(x.get("source_branch") or "")), "lines": [_line(ln) for ln in lines[:20]]})
    return {"requests": sorted(out, key=lambda x: -x["number"])}


def read(body_file):
    try:
        with open(body_file, encoding="utf-8") as fh:
            return fh.read().replace("\r", "").rstrip("\n")
    except (OSError, ValueError):
        raise Stop("--body-file cannot be read")


def _ours(root, branch):
    """The commit <branch> stands at here, or None."""
    r = git(root, "rev-parse", "--verify", "--quiet", "refs/heads/" + branch)
    return r.stdout.decode().strip() if r and r.returncode == 0 else None


def plan(root, branch, target, title, body, draft=False):
    """What a push asks for: its options, and what answer() reads the server's words against. No title, text or target is sent
    where a request may be open for the branch, or where that could not be read: an option writes over what a person gave it.
    No option at all is sent where origin already holds the branch at our commit: a server reads none where no ref is to
    change, and git, still writing them as the server hangs up, can die of it with nothing said."""
    seen = held(root, branch, target)
    title = ("Draft: " if draft else "") + " ".join(title.split())
    out = {"branch": branch, "target": target, "title": title, "draft": draft, "note": None, "careful": seen is None or bool(seen[1]),
           "known": seen and seen[0], "held": seen[1] if seen else {}}
    if seen and seen[2] and seen[2] == _ours(root, branch):
        return dict(out, options=[])
    if out["careful"]:
        out["options"] = ["merge_request.create"] + (["merge_request.draft"] if draft else [])
        if seen is None:
            out["note"] = "origin's merge requests could not be read before the push, so it sent no title, text or target; a new one carries GitLab's own"
        return out
    # a push option holds no line break: GitLab makes one of every \n, a text's own too, so an invisible word joiner keeps
    # that one apart; it leaves every other backslash alone (both read off a real server)
    lines = [ln.replace("\\n", "\\\u2060n") for ln in body.split("\n")]
    size, keep = len(b"merge_request.description="), 0
    for ln in lines:
        size += len(ln.encode()) + 2
        if size > OPTION - 40:
            break
        keep += 1
    text = "\\n".join(lines[:keep])
    if keep < len(lines):
        room = OPTION - 42 - len(b"merge_request.description=") - len(text.encode())
        if room > 200:  # a line too long to go whole
            text += ("\\n" if keep else "") + lines[keep].encode()[:room].decode("utf-8", "ignore")
        text += "\\n\\n[cut here]"
        out["note"] = "its text was cut, since a push carries no longer one"
    out["options"] = ["merge_request.create", "merge_request.target=" + target, "merge_request.title=" + (title if len(title) <= TITLE else title[:TITLE - 1] + "…"),
                      "merge_request.description=" + text]
    return out


def answer(root, plan, said, at=None):
    """What the server said to a push that landed, git's output <said>, as git printed it: {forge, request, draft, note, new}.
    It is read raw, since redaction takes all from a link to the next @, and redacted where it is shown."""
    at = at or _which(root)
    out = {"forge": "gitlab", "request": None, "draft": False, "note": plan["note"], "new": None}
    words = " ".join(x[7:].strip() for x in said.splitlines() if x.startswith("remote:"))
    m = re.search(r"View merge request for \S+:\s+(https?://\S+/-/merge_requests/(\d+))(?=\s|$)", words)
    warned = re.search(r"WARNINGS:\s*(.*?)\s*(?:={4,}|$)", words)
    warned = _line(warned.group(1)) if warned else None
    if m:
        n, known = int(m.group(2)), plan["known"]
        existed = None if known is None else n in known
        own = "an earlier merge request of this branch is closed, so this one carries GitLab's own title, text and target" if plan["careful"] and existed is False else None
        out["request"] = {"number": n, "url": _core().redact_text(m.group(1)), "existed": existed, "open": True}
        out["draft"] = bool(plan["draft"] and not warned)
        out["note"] = "; ".join(x for x in (warned, own, None if existed else out["note"]) if x) or None
        return out
    out["new"] = _new(at, plan["branch"], plan["target"], plan["title"])
    if "up-to-date" in said and plan["held"]:
        n, now, draft = _of(root, at, plan["branch"], plan["held"])
        if n is None:
            return dict(out, note="nothing new was pushed, so GitLab opened no merge request")
        note = {None: "nothing new was pushed, so GitLab did not say whether it is still open",
                "open": "nothing new was pushed, so it was not marked a draft" if plan["draft"] and not draft else None}.get(now, "nothing new was pushed, and merge request !%d is %s" % (n, now))
        return dict(out, new=out["new"] if now in ("closed", "merged") else None, draft=bool(plan["draft"] and draft), note=note,
                    request={"number": n, "url": _page(at, n), "existed": True, "open": None if now is None else now == "open"})
    if "up-to-date" not in said and not warned and "merge request" not in words and "/merge_requests" not in words:
        return dict(out, forge="other", new=None, note="origin did not answer as a GitLab does")
    out["note"] = warned or ("nothing new was pushed, so no merge request was asked for" if "up-to-date" in said else "origin's answer named no merge request")
    return out


NO_OPTIONS = "does not support push options"


def _looked(title, body):
    """(<title>, <body>, the person's lines): each without what looks like a password or a token (published_text.py), or as it is
    where that could not look, which its line then says."""
    try:
        spec = importlib.util.spec_from_file_location("dw_published_text", os.path.join(HERE, "published_text.py"))
        net = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(net)
    except Exception as e:
        return title, body, ["Not looked through for passwords (%s): the pull request's title and text. Read it before you share it." % type(e).__name__]
    out, lines = [], []
    for what, text in (("title", title), ("pull-request", body)):
        try:
            text, found = net.take_out(text)
            lines.append(net.said(what, found))
        except net.CouldNotLook as e:
            lines.append(net.not_said(what, e))
        out.append(text)
    return out[0], out[1], [x for x in lines if x]


def push_request(root, branch, target, title, body_file, draft=False):
    at = _which(root)
    if at["forge"] != "gitlab":
        raise Stop("origin is no GitLab")
    title, body, lines = _looked(title, read(body_file))
    p, core = plan(root, branch, target, title, body, draft), _core()
    out = _pushed(root, branch, target, draft, at, p, core)
    # A line speaks of a text that went out: none does where a request was open already, or where the server took no options.
    sent = out.pop("sent") and any(o.startswith("merge_request.description=") for o in p["options"])
    return dict(out, left_out=lines) if lines and sent else out


def _pushed(root, branch, target, draft, at, p, core):
    """The push itself; sent says whether the options went with it."""
    out = {"pushed": False, "why": None, "request": None, "draft": False, "note": None, "new": None, "forge": "gitlab", "sent": True}

    def go(options):
        """(git's exit status, or None where the call was ended; what it said, to be read; the call)"""
        try:
            r = core.sb.git_bounded(root, PUSH_CAP, "push", "-u", "origin", "refs/heads/" + branch, *[x for o in options for x in ("-o", o)])
        except core.NotRun as e:
            return None, _line(str(e)) or "git push was ended", None
        if r.returncode < 0:
            return None, "git push ended by signal %d" % -r.returncode, None
        if r.returncode == 124:
            return None, "git push did not finish within %d s" % PUSH_CAP, None
        return r.returncode, (r.stderr + b"\n" + r.stdout).decode("utf-8", "replace"), r
    code, said, r = go(p["options"])
    if code and NO_OPTIONS in said:
        code, said, r = go(())
        if code == 0:
            got = answer(root, dict(p, draft=False), said, at)  # nothing asked for a draft, so nothing marked one
            note = got["note"] if got["request"] or got["forge"] == "other" else "origin takes no push options"
            if draft and got["request"]:
                note = "; ".join(x for x in (note, "origin takes no push options, so it was not marked a draft") if x)
            return dict(out, pushed=True, **dict(got, note=note, sent=False))
    if code is None:  # ended, not refused: origin may have taken it
        seen = held(root, branch)
        if seen is None:
            return dict(out, why=said + ", and whether origin took it could not be read")
        if not seen[2] or seen[2] != _ours(root, branch):
            return dict(out, why=said)
        left = _request(root, at, branch, seen[1], p["known"])
        return dict(out, pushed=True, note=said + ", though origin holds the branch", new=None if left else _new(at, branch, target, p["title"]), request=left)
    if code:
        lines = core.sb.said(r, hooks=False).splitlines()
        return dict(out, why=_line("\n".join(x for x in lines if x.startswith("remote:") and x[7:].strip(" =")), "gitlab:", "error", "fatal")
                    or git_said(core, r)[:SHORT] or "git exited %d" % code)
    return dict(out, pushed=True, **{k: v for k, v in answer(root, p, said, at).items()})


# --- the self-test --------------------------------------------------------------------------

HOOK = r"""#!/usr/bin/env python3
# A stand-in for GitLab's side of a push, as one answered on 2026-12-23.
import os, subprocess, sys
g = lambda *a: subprocess.run(["git", *a], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout.decode().strip()
opts = [os.environ["GIT_PUSH_OPTION_%d" % i] for i in range(int(os.environ.get("GIT_PUSH_OPTION_COUNT") or 0))]
want = dict((o.split("=", 1) + [""])[:2] for o in opts)
base = "https://git.example.com/acme/shop/-/merge_requests/"
state = os.path.join(g("rev-parse", "--absolute-git-dir"), "requests")
os.makedirs(state, exist_ok=True)
say = lambda *l: print("\n" + "\n".join(l) + "\n", file=sys.stderr)
for line in sys.stdin:
    old, new, ref = line.split()
    b = ref[len("refs/heads/"):]
    if set(new) == {"0"} or b == "main":
        continue
    n = next((d for d in sorted(os.listdir(state)) if open(os.path.join(state, d)).read().split("\n")[0] == b + " open"), None)
    if not n and "merge_request.create" in want:
        t = want.get("merge_request.target", "main")
        if not g("rev-parse", "--verify", "--quiet", "refs/heads/" + t):
            say("=" * 72, "        WARNINGS: Error encountered with push options", "  'merge_request.create': Target branch acme/shop:%s" % t, "                   does not exist", "=" * 72)
        else:
            n = str(len(os.listdir(state)) + 1)
            open(os.path.join(state, n), "w").write("%s open\n%s\n%s\n%s" % (b, t, want.get("merge_request.title"), want.get("merge_request.description", "").replace("\\n", "\n")))
    elif n and set(want) - {"merge_request.create"}:
        old = open(os.path.join(state, n)).read().split("\n", 3)
        name = want.get("merge_request.title", old[2])
        name = "Draft: " + name if "merge_request.draft" in want and not name.startswith("Draft: ") else name
        open(os.path.join(state, n), "w").write("\n".join([old[0], want.get("merge_request.target", old[1]), name, want.get("merge_request.description", old[3]).replace("\\n", "\n")]))
    if n:
        g("update-ref", "refs/merge-requests/%s/head" % n, new)
        say("View merge request for %s:" % b, "  " + base + n)
    else:
        say("To create a merge request for %s, visit:" % b, "  " + base + "new?merge_request%5Bsource_branch%5D=" + b.replace("/", "%2F"))
"""


def forget(bare, number):
    """The stand-in's side of time: 14 days after a merge request merged or closed a GitLab drops its ref, as read off a real
    one on 2026-12-23. Its page stands."""
    subprocess.run(["git", "-C", bare, "update-ref", "-d", "refs/merge-requests/%d/head" % number], check=True)


SSH = """#!/bin/sh
echo "$*" >> "$SSH_LOG"
case "$*" in *git.example.com*) echo "Welcome to GitLab, @ann!"; exit 0 ;; *slow*) sleep 60 ;; *github*) echo "Hi ann! You've successfully authenticated, but GitHub does not provide shell access."; exit 1 ;; esac
echo "PTY allocation request failed: this is not GitLab" >&2; exit 1
"""


GLAB = """#!/usr/bin/env python3
import json, os, sys
with open(os.environ["SSH_LOG"], "a") as fh:
    print("glab", *sys.argv[1:], *(["with", os.environ["GITLAB_TOKEN"]] if os.environ.get("GITLAB_TOKEN") else []), file=fh)
said = json.load(open(os.path.join(os.path.dirname(os.environ["SSH_LOG"]), "glab.json")))
last = sys.argv[-1]
if sys.argv[1:] == ["config", "get", "host"]:
    print(said.get("host", "gitlab.com"))
    sys.exit(0)
print(said["raw"] if "raw" in said else json.dumps(said.get("many") if "?" in last else said.get("by", {}).get(last.rsplit("/", 1)[1], said.get("one"))))
sys.exit(said.get("rc", 0))
"""


def selftest():
    failures, ran = [], [0]
    for name in TOKENS + SERVERS:  # the machine's own, which decide what glab is given
        os.environ.pop(name, None)

    def check(ok, what):
        ran[0] += 1
        if not ok:
            failures.append(what)

    def sh(cwd, *args, env=None):
        return subprocess.run(["git", "-C", cwd, *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=dict(os.environ, **(env or {}))).stdout.decode().strip()

    with tempfile.TemporaryDirectory() as tmp:
        tmp = os.path.realpath(tmp)
        bin_, log = os.path.join(tmp, "bin"), os.path.join(tmp, "ssh.log")
        os.mkdir(bin_)
        for name, body in (("ssh", SSH),):
            with open(os.path.join(bin_, name), "w") as fh:
                fh.write(body)
            os.chmod(os.path.join(bin_, name), 0o755)
        env = {"PATH": bin_ + os.pathsep + os.environ["PATH"], "SSH_LOG": log, "HOME": tmp, "GIT_CONFIG_GLOBAL": os.path.join(tmp, "gitconfig"), "GIT_CONFIG_NOSYSTEM": "1"}
        for k, v in (("user.name", "t"), ("user.email", "t@example.invalid"), ("commit.gpgsign", "false"), ("init.defaultBranch", "main"), ("maintenance.auto", "false")):
            subprocess.run(["git", "config", "--file", env["GIT_CONFIG_GLOBAL"], k, v], check=True)

        with open(os.path.join(bin_, "glab"), "w") as fh:
            fh.write(GLAB)
        os.chmod(os.path.join(bin_, "glab"), 0o755)

        def glab(**said):
            here = {"source_project_id": 4, "target_project_id": 4}  # as GitLab gives them with every request
            if isinstance(said.get("one"), dict):
                said["one"] = {**here, **said["one"]}
            said.update({k: {n: {**here, **x} for n, x in v.items()} if k == "by" else [{**here, **x} for x in v] for k, v in said.items() if k in ("by", "many")})
            with open(os.path.join(tmp, "glab.json"), "w") as fh:
                json.dump(said, fh)
        glab(rc=1)

        def world(name, url="git@git.example.com:acme/shop.git", hook=HOOK, options=True):
            bare, work = os.path.join(tmp, name + ".git"), os.path.join(tmp, name)
            sh(tmp, "init", "-q", "--bare", bare, env=env)
            sh(bare, "config", "receive.advertisePushOptions", "true" if options else "false", env=env)
            if hook:
                with open(os.path.join(bare, "hooks", "post-receive"), "w") as fh:
                    fh.write(hook)
                os.chmod(os.path.join(bare, "hooks", "post-receive"), 0o755)
            sh(tmp, "init", "-q", work, env=env)
            sh(work, "remote", "add", "origin", url, env=env)
            sh(work, "config", "url.%s.insteadOf" % bare, url, env=env)
            sh(work, "commit", "-q", "--allow-empty", "-m", "first", env=env)
            sh(work, "push", "-q", "-u", "origin", "main", env=env)
            return work, bare

        made = [0]

        def commit(work, branch):
            if sh(work, "branch", "--show-current", env=env) != branch:
                sh(work, "switch", "-q", "-c", branch, "main", env=env)
            made[0] += 1  # a message of its own: two commits of one second are otherwise one
            sh(work, "commit", "-q", "--allow-empty", "-m", "more %d" % made[0], env=env)

        def run(*args, code=0):
            r = subprocess.run([sys.executable, os.path.abspath(__file__), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=dict(os.environ, **env))
            if r.returncode != code:
                failures.append("exit %d, not %d, of %r: %s" % (r.returncode, code, args[:3], r.stderr.decode("utf-8", "replace")))
            if code:
                return r.stderr.decode("utf-8", "replace")
            try:
                return json.loads(r.stdout)
            except ValueError:
                return {}

        body = os.path.join(tmp, "body.md")
        text = "## What\n\nA `\\n` in code, `C:\\temp`, \"quotes\", 100 % and ü.\n\n- one\n- two\n"
        with open(body, "w", encoding="utf-8") as fh:
            fh.write(text)

        # which forge an origin is: only what its server says
        w, bare = world("a")
        kind = lambda url: (sh(w, "remote", "set-url", "origin", url, env=env), run("which", "--repo", w).get("forge"))[1]
        check(kind("https://gitlab.com/acme/shop.git?private_token=FAKE/TOKEN") == "gitlab" and run("which", "--repo", w)["slug"] == "acme/shop",
              "a token in origin's query is no part of the repository's name: %r" % run("which", "--repo", w))
        for url in ("https://gitlab.com?private_token=FAKE/TOKEN", "x::https://gitlab.com/a/b.git?t=FAKETOKEN", "https://u?FAKE@gitlab.com/a/TOKEN", "https://gitlab.com/a/b?t=FAKE@x/TOKEN"):
            check(kind(url) == "other" and not re.search("FAKE|TOKEN", json.dumps(run("which", "--repo", w))), "a token in %s: %r" % (url, run("which", "--repo", w)))
        for url, want in (("git@github.com:acme/shop.git", "github"), ("https://github.com/acme/shop", "github"), ("git@git.example.com:acme/shop.git", "gitlab"), ("ssh://git@git.example.com:2222/a/b/shop.git", "gitlab"),
                          ("https://gitlab.com/acme/shop.git", "gitlab"), ("git@gitlab.nowhere.example:acme/shop.git", "other"), ("https://u:tok@forge.example/acme/shop.git", "other"), ("/srv/shop.git", "other")):
            check(kind(url) == want, "%s is %s: %r" % (url, want, kind(url)))
        got = run("which", "--repo", w)
        check("tok" not in json.dumps(got) and got.get("host") is None, "a path has no host: %r" % got)
        for name, real in (("ssh.github.com", "github.com"), ("altssh.gitlab.com", "gitlab.com"), ("altssh.bitbucket.org", "bitbucket.org"), ("ssh.bitbucket.org", "bitbucket.org")):
            kind("git@%s:acme/shop.git" % name)
            check(run("which", "--repo", w).get("host") == real, "%s is %s: %r" % (name, real, run("which", "--repo", w)))
        kind("ssh://git@git.example.com:2222/a/b/shop.git")
        check(run("which", "--repo", w).get("slug") == "a/b/shop" and "-p 2222" in open(log).read(), "a nested group and its port: %r" % run("which", "--repo", w))
        v, _ = world("https", url="https://forge.example/acme/shop.git")
        check(run("which", "--repo", v).get("forge") == "other", "an https origin that shows nothing")
        commit(v, "x/one"), sh(v, "push", "-q", "-o", "merge_request.create", "origin", "x/one", env=env)
        check(run("which", "--repo", v).get("forge") == "gitlab", "an https origin that holds a merge request")
        sh(w, "remote", "set-url", "origin", "git@git.example.com:acme/shop.git", env=env)

        y, _ = world("port", url="https://forge.example:8443/acme/shop.git")
        commit(y, "x/one"), sh(y, "push", "-q", "-o", "merge_request.create", "origin", "x/one", env=env), run("find", "--repo", y, "--branch", "x/one")
        check("--hostname forge.example projects/acme%2Fshop/" in open(log).read(), "glab is given the host without its port, which it refuses")

        # a push opens a request, and the next one updates it
        commit(w, "design/ACME-1-x")
        title = "ACME-1 Add \"it\" & 'that' \\ <b>"
        push = lambda b, *more, **k: run("push", "--repo", w, "--branch", b, "--target", "main", "--title", title, "--body-file", body, *more, **k)
        got = push("design/ACME-1-x")
        url = "https://git.example.com/acme/shop/-/merge_requests/1"
        check(got == {"pushed": True, "why": None, "request": {"number": 1, "url": url, "existed": False, "open": True}, "draft": False, "note": None, "new": None, "forge": "gitlab"}, "opened: %r" % got)
        said = open(os.path.join(bare, "requests", "1"), encoding="utf-8").read().split("\n", 3)
        check(said[:3] == ["design/ACME-1-x open", "main", title] and said[3] == text.rstrip("\n").replace("\\n", "\\\u2060n") and "\\new" not in said[3], "its target, title and text arrive whole: %r" % said)
        check(sh(w, "rev-parse", "--abbrev-ref", "design/ACME-1-x@{upstream}", env=env) == "origin/design/ACME-1-x", "the branch follows origin's")
        commit(w, "design/ACME-1-x")
        # what looks like a password goes out of a title and a text before the push, and a line for each says so
        secret = "Zx" + "7" + "q" * 3 + "W9" + "k" * 4  # made up, in parts, and never in a row's name
        leaky = os.path.join(tmp, "leaky.md")
        with open(leaky, "w", encoding="utf-8") as fh:
            fh.write("Evidence\n\nclone of https://jane:%s@git.example.org/x refused\n\nThe last line" % secret)
        lw, lbare = world("look")
        commit(lw, "design/ACME-9-x")
        got = run("push", "--repo", lw, "--branch", "design/ACME-9-x", "--target", "main", "--title", "ACME-9 https://jane:%s@h/x" % secret, "--body-file", leaky)
        kept = open(os.path.join(lbare, "requests", "1"), encoding="utf-8").read()
        check(secret not in kept and secret not in json.dumps(got) and kept.count("[left out: looks like a password]") == 2 and kept.endswith("\n\nThe last line"),
              "a password in a title and in a text goes out of both, and the rest stands")
        check([x.split(":")[0] for x in got.get("left_out", [])] == ["Left out of the pull request's title", "Left out of the pull request's text"], "and a line for each says so")
        check(secret in open(leaky, encoding="utf-8").read(), "the caller's file is not touched")
        commit(lw, "design/ACME-9-x")
        got = run("push", "--repo", lw, "--branch", "design/ACME-9-x", "--target", "main", "--title", "ACME-9 https://jane:%s@h/x" % secret, "--body-file", leaky)
        check(got.get("pushed") is True and "left_out" not in got, "no line where the push sends neither, since a request is open")
        # a person has given it another title, text and target since
        with open(os.path.join(bare, "requests", "1"), "w", encoding="utf-8") as fh:
            fh.write("design/ACME-1-x open\nrelease\nA person's title\nA person's text")
        check(push("design/ACME-1-x").get("request") == {"number": 1, "url": url, "existed": True, "open": True}, "a second push updates it")
        check(open(os.path.join(bare, "requests", "1"), encoding="utf-8").read() == "design/ACME-1-x open\nrelease\nA person's title\nA person's text", "and changes nothing a person wrote")
        commit(w, "design/ACME-1-x")
        got = push("design/ACME-1-x", "--draft")
        check(got.get("draft") is True and open(os.path.join(bare, "requests", "1"), encoding="utf-8").read() == "design/ACME-1-x open\nrelease\nDraft: A person's title\nA person's text", "marked a draft, its own words kept: %r" % got)
        find = lambda b: run("find", "--repo", w, "--branch", b)
        check(find("design/ACME-1-x") == {"number": 1, "url": url, "state": None, "draft": None}, "found by its commit, and git cannot tell its state: %r" % find("design/ACME-1-x"))
        # GitLab's merge commit names the request it merged; another project's, a longer number and a revert do not count
        sh(w, "switch", "-q", "main", env=env)
        for said in ("See merge request acme/other!1", "See merge request acme/shop!12", "This reverts merge request acme/shop!1", "x See merge request acme/shop!1"):
            sh(w, "commit", "-q", "--allow-empty", "-m", "Merge branch 'x' into 'main'\n\nT\n\n" + said, env=env)
        sh(w, "push", "-q", "origin", "main", env=env)
        check(find("design/ACME-1-x")["state"] is None, "words that name no merge of it: %r" % find("design/ACME-1-x"))
        first = sh(w, "rev-parse", "main", env=env)
        sh(w, "commit", "-q", "--allow-empty", "-m", "Merge branch 'x' into 'main'\n\nT\n\nSee merge request acme/shop!1", env=env), sh(w, "push", "-q", "origin", "main", env=env)
        check(find("design/ACME-1-x") == {"number": 1, "url": url, "state": "merged", "draft": None}, "merged, by origin's own history: %r" % find("design/ACME-1-x"))
        sh(w, "update-ref", "refs/heads/kept-main", "main", env=env)
        got = push("design/ACME-1-x")
        check(got.get("request") == {"number": 1, "url": url, "existed": True, "open": False} and "!1 is merged" in got.get("note", "") and "new?" in (got.get("new") or ""), "nothing new to push, and merged: %r" % got)
        sh(w, "reset", "-q", "--hard", first, env=env), sh(w, "push", "-q", "-f", "origin", "main", env=env), sh(w, "switch", "-q", "design/ACME-1-x", env=env)
        check(find("design/ACME-1-x")["state"] is None, "a merge only a local branch holds is none at origin: %r" % find("design/ACME-1-x"))
        # a repository that has git check signatures: these reads run no program for it, and read the same
        g_, _ = world("signed")
        fake, ran_ = os.path.join(tmp, "gpg"), os.path.join(tmp, "gpg.log")
        with open(fake, "w") as fh:
            fh.write("#!/bin/sh\necho \"$*\" >> '%s'\ncase \"$*\" in *--verify*) echo gpg: checked >&2 ;; *) cat > /dev/null; echo '[GNUPG:] SIG_CREATED D 1 8 00 1 F' >&2; printf -- '-----BEGIN PGP SIGNATURE-----\\n\\nx\\n-----END PGP SIGNATURE-----\\n' ;; esac\n" % ran_)
        os.chmod(fake, 0o755)
        for key, value in (("gpg.program", fake), ("commit.gpgSign", "true"), ("log.showSignature", "true")):
            sh(g_, "config", key, value, env=env)
        commit(g_, "x/ten"), run("push", "--repo", g_, "--branch", "x/ten", "--target", "main", "--title", "T", "--body-file", body)
        sh(g_, "switch", "-q", "main", env=env), sh(g_, "commit", "-q", "--allow-empty", "-m", "Merge branch 'x/ten' into 'main'\n\nT\n\nSee merge request acme/shop!1", env=env), sh(g_, "push", "-q", "origin", "main", env=env)
        check("-----BEGIN" in sh(g_, "cat-file", "commit", "main", env=env), "the commits are signed")
        open(ran_, "w").close()
        got = run("find", "--repo", g_, "--branch", "x/ten")
        os.utime(os.path.join(g_, ".git", "logs", "refs", "remotes", "origin", "x", "ten"), (0, 0))
        check(got["state"] == "merged" and _settled(g_, "x/ten", sh(g_, "rev-parse", "x/ten", env=env)) and open(ran_).read() == "", "signatures are not checked: %r, ran %r" % (got, open(ran_).read()))
        # a project moved here with its history, its numbers starting again: the old merges name numbers that open requests have now
        m, mbare = world("moved")
        old = dict(env, GIT_COMMITTER_DATE="@1600000000 +0000", GIT_AUTHOR_DATE="@1600000000 +0000")
        sh(m, "commit", "-q", "--allow-empty", "-m", "Merge branch 'a' into 'main'\n\nT\n\nSee merge request acme/shop!1", env=old), sh(m, "push", "-q", "origin", "main", env=env)
        sh(m, "switch", "-q", "-c", "release/1", env=env), sh(m, "commit", "-q", "--allow-empty", "-m", "Merge branch 'b' into 'release/1'\n\nT\n\nSee merge request acme/shop!1", env=old), sh(m, "push", "-q", "origin", "release/1", env=env)
        commit(m, "x/eight"), sh(m, "commit", "-q", "--allow-empty", "-m", "a note\n\nSee merge request acme/shop!1", env=env)
        run("push", "--repo", m, "--branch", "x/eight", "--target", "main", "--title", "T", "--body-file", body)
        got = run("find", "--repo", m, "--branch", "x/eight")
        check(got["number"] == 1 and got["state"] is None, "an old merge of the same number says nothing of an open request: %r" % got)
        # glab, where the user has it and it is logged in there, says all of it
        for said, want in (("opened", "open"), ("closed", "closed"), ("merged", "merged"), ("locked", "open")):
            glab(one={"iid": 1, "state": said, "draft": said == "opened", "source_branch": "design/ACME-1-x"})
            check(find("design/ACME-1-x") == {"number": 1, "url": url, "state": want, "draft": said == "opened"}, "glab: %s: %r" % (said, find("design/ACME-1-x")))
        check("--hostname git.example.com projects/acme%2Fshop/merge_requests/1" in open(log).read(), "asked of origin's own host and project")
        glab(one={"iid": 1, "state": "closed", "draft": False, "source_branch": "design/ACME-1-x"})
        got = push("design/ACME-1-x")
        check(got["request"]["open"] is False and "!1 is closed" in got["note"] and "new?" in (got["new"] or ""), "nothing new to push, and closed: the page that opens another: %r" % got)
        glab(one={"iid": 1, "state": "opened", "draft": True, "source_branch": "design/ACME-1-x"})
        check(push("design/ACME-1-x")["draft"] is False, "a draft this push was not asked to make is not claimed: %r" % push("design/ACME-1-x"))
        glab(one={"iid": 1, "state": "opened", "draft": False, "source_branch": "design/ACME-1-x"})
        got = push("design/ACME-1-x", "--draft")
        check(got.get("request") == {"number": 1, "url": url, "existed": True, "open": True} and got["draft"] is False and "not marked a draft" in (got.get("note") or "") and got["new"] is None, "nothing new to push, still open: %r" % got)
        check(push("design/ACME-1-x")["note"] is None, "and with no draft asked for, nothing to say")
        # two requests with one head: the open one is the branch's, else the newest; another branch's, or a fork's, is none of them
        sh(bare, "update-ref", "refs/merge-requests/9/head", "refs/merge-requests/1/head", env=env)
        mr = lambda n, said, branch="design/ACME-1-x", **more: dict({"iid": n, "state": said, "draft": False, "source_branch": branch}, **more)
        glab(by={"1": mr(1, "opened"), "9": mr(9, "closed")})
        check(find("design/ACME-1-x")["number"] == 1, "the open one of two: %r" % find("design/ACME-1-x"))
        glab(by={"1": mr(1, "closed"), "9": mr(9, "merged")})
        check(find("design/ACME-1-x")["number"] == 9, "else the newest: %r" % find("design/ACME-1-x"))
        glab(by={"1": mr(1, "closed"), "9": mr(9, "opened", "feat/other")})
        check(find("design/ACME-1-x")["number"] == 1, "never another branch's: %r" % find("design/ACME-1-x"))
        glab(by={"1": mr(1, "opened", "feat/other"), "9": mr(9, "opened", source_project_id=5, target_project_id=4)})
        none = {"number": None, "url": None, "state": None, "draft": None}
        check(find("design/ACME-1-x") == none, "nor a fork's: %r" % find("design/ACME-1-x"))
        got = push("design/ACME-1-x")
        check(got["request"] is None and "nothing new was pushed" in got["note"] and "new?" in (got["new"] or ""), "nothing new to push, and only another branch's request at that commit: %r" % got)
        sh(bare, "update-ref", "-d", "refs/merge-requests/9/head", env=env)
        for bad in ({"one": {"iid": 2, "state": "opened"}}, {"one": {"iid": 1, "state": "odd"}}, {"one": ["x"]}, {"raw": "no JSON"}, {"rc": 1, "one": {"iid": 1, "state": "opened"}}):
            glab(**bad)
            check(find("design/ACME-1-x")["state"] is None, "an answer that settles nothing: %r %r" % (bad, find("design/ACME-1-x")))
        # a token in the environment is for one server
        for host, own, sent in ((None, None, False), ("git.example.com", None, True), ("https://GIT.example.com:8443/x", None, True), ("gitlab.com", "git.example.com", False), (None, "git.example.com", True)):
            glab(**dict({"host": own} if own else {}, one={"iid": 1, "state": "opened", "draft": False, "source_branch": "design/ACME-1-x"}))
            os.environ.update({"GITLAB_TOKEN": "glpat-x"}, **({"GITLAB_HOST": host} if host else {}))
            env.update({k: os.environ[k] for k in ("GITLAB_TOKEN", "GITLAB_HOST") if k in os.environ})
            find("design/ACME-1-x")
            lines = [x for x in open(log).read().splitlines() if x.startswith("glab")]
            check((" with glpat-x" in next(x for x in lines[::-1] if " api " in x)) is sent and not any("config" in x and "with" in x for x in lines), "a token for %s, and glab's own setting %s: %r" % (host, own, lines[-2:]))
            if not sent:
                glab(rc=1, many=[])
                got = run("search", "--repo", w, "--text", "x", code=2)
                check("the token in GITLAB_TOKEN is not sent to it: where it is for that server, set GITLAB_HOST to git.example.com" in got, "and the search says so: %r" % got)
            for k in ("GITLAB_TOKEN", "GITLAB_HOST"):
                os.environ.pop(k, None), env.pop(k, None)
        # search: by a text its title or description holds, through glab alone
        many = [{"iid": 5, "state": "opened", "draft": False, "source_branch": "arch/promote-1", "title": "T", "description": "a\nProposes to supersede ADR-0001\nhttps://u:tok@h/x\nb"},
                {"iid": 4, "state": "merged", "draft": False, "source_branch": "x", "title": "ADR-0002 proposes to Supersede", "description": None}, {"iid": 3, "state": "opened", "draft": False, "source_branch": "y", "title": "supersede", "description": "Proposes"}]
        glab(many=many[::-1])
        look = lambda t, *more, **k: run("search", "--repo", w, "--text", t, *more, **k)
        got = look("Proposes to supersede")
        check(got == {"requests": [{"number": 5, "url": url[:-1] + "5", "state": "open", "draft": False, "branch": "arch/promote-1", "lines": ["Proposes to supersede ADR-0001"]},
                                   {"number": 4, "url": url[:-1] + "4", "state": "merged", "draft": False, "branch": "x", "lines": ["ADR-0002 proposes to Supersede"]}]}, "searched, whole text only: %r" % got)
        glab(many=[dict(many[0], iid=6, source_project_id=5), dict(many[0], iid=7, source_project_id=None)] + many)
        check([x["number"] for x in look("Proposes to supersede")["requests"]] == [5, 4], "none from a fork, nor one that does not say: %r" % look("Proposes to supersede"))
        forks = [dict(many[0], iid=100 + n, source_project_id=5) for n in range(100)]
        for own in ([], [dict(many[0], state="closed")], many[:1]):  # a full answer is none, whatever it holds
            glab(many=(own + forks)[:100])
            check("there can be more" in look("Proposes to supersede", code=2), "a full answer: %r" % look("Proposes to supersede", code=2))
        glab(many=forks[:98] + many[:1])
        check([x["number"] for x in look("Proposes to supersede")["requests"]] == [5], "the project's own among forks', with none left out")
        glab(many=many)
        check("tok" not in json.dumps(look("https://")) and len(look("https://")["requests"]) == 1, "no credential shown: %r" % look("https://"))
        look("a b&c", "--open")
        check("state=opened" in open(log).read().splitlines()[-1] and "search=a+b%26c" in open(log).read().splitlines()[-1], "the open ones, the text quoted: %r" % open(log).read().splitlines()[-1])
        glab(rc=1, many=[])
        check("glab" in look("x", code=2) and "git.example.com" in look("x", code=2), "a glab with no login there: %r" % look("x", code=2))
        os.rename(os.path.join(bin_, "glab"), os.path.join(tmp, "glab"))
        if not shutil.which("glab"):  # a machine that has one of its own
            check("glab is not installed" in look("x", code=2), "no glab: %r" % look("x", code=2))
        os.rename(os.path.join(tmp, "glab"), os.path.join(bin_, "glab"))
        got = push("design/ACME-1-x")
        check(got.get("pushed") is True and got.get("request") == {"number": 1, "url": url, "existed": True, "open": None} and "still open" in got.get("note", ""), "nothing new to push: what is there is found: %r" % got)
        n0, n0bare = world("nodraft")
        commit(n0, "x/one")
        push0 = lambda *more: run("push", "--repo", n0, "--branch", "x/one", "--target", "main", "--title", "T", "--body-file", body, *more)
        push0(), sh(n0bare, "config", "receive.advertisePushOptions", "false", env=env), commit(n0, "x/one")
        got = push0("--draft")
        check(got.get("request", {}).get("existed") is True and got["draft"] is False and "not marked a draft" in (got.get("note") or ""), "an open request a push without options cannot mark a draft: %r" % got)
        # one whose ref the server has dropped is not found by its commit
        head = sh(bare, "rev-parse", "refs/merge-requests/1/head", env=env)
        forget(bare, 1)
        check(run("find", "--repo", w, "--branch", "design/ACME-1-x") == {"number": None, "url": None, "state": None, "draft": None},
              "no ref, no number")
        sh(bare, "update-ref", "refs/merge-requests/1/head", head, env=env)
        # one that was closed stays closed, and the next push opens another
        with open(os.path.join(bare, "requests", "1"), "r+", encoding="utf-8") as fh:
            old = fh.read()
            fh.seek(0), fh.write(old.replace(" open", " shut", 1))
        commit(w, "design/ACME-1-x")
        got = push("design/ACME-1-x")
        check(got.get("request") == {"number": 2, "url": url[:-1] + "2", "existed": False, "open": True} and "GitLab's own title" in (got.get("note") or ""), "after a close, another, said to carry GitLab's own words: %r" % got)
        commit(w, "design/ACME-1-draft")
        got = push("design/ACME-1-draft", "--draft")
        check(got.get("draft") is True and open(os.path.join(bare, "requests", "3"), encoding="utf-8").read().split("\n")[2] == "Draft: " + title, "a new one, a draft: %r" % got)
        # no request came
        commit(w, "spec/ACME-2-x")
        got = run("push", "--repo", w, "--branch", "spec/ACME-2-x", "--target", "nope", "--title", "A & b", "--body-file", body)
        check(got.get("pushed") is True and got.get("request") is None and "Target branch acme/shop:nope does not exist" in (got.get("note") or ""), "the server's reason: %r" % got)
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(got.get("new") or "").query)
        check(q == {"merge_request[source_branch]": ["spec/ACME-2-x"], "merge_request[target_branch]": ["nope"], "merge_request[title]": ["A & b"]}, "the page that opens one: %r" % got.get("new"))
        check(run("find", "--repo", w, "--branch", "spec/ACME-2-x") == {"number": None, "url": None, "state": None, "draft": None}, "none for its commit")
        n, bare2 = world("plain", options=False)
        commit(n, "x/two")
        got = run("push", "--repo", n, "--branch", "x/two", "--target", "main", "--title", "T", "--body-file", body)
        check(got.get("pushed") is True and got.get("request") is None and got.get("note") and got.get("new"), "a server that takes no options gets the branch: %r" % got)
        # nothing pushed
        r, bare3 = world("refused")
        with open(os.path.join(bare3, "hooks", "pre-receive"), "w") as fh:
            fh.write("#!/bin/sh\necho 'GitLab: You are not allowed to push code.' >&2\nexit 1\n")
        os.chmod(os.path.join(bare3, "hooks", "pre-receive"), 0o755)
        commit(r, "x/three")
        got = run("push", "--repo", r, "--branch", "x/three", "--target", "main", "--title", "T", "--body-file", body)
        check(got.get("pushed") is False and "not allowed" in (got.get("why") or "") and got.get("request") is None, "refused: %r" % got)
        # the command that takes the push at origin is not there: git's words, and nothing of the command, which can hold a password
        sh(r, "config", "remote.origin.receivepack", "no-such-program \\\nfatal: -k hunter2", env=env)
        commit(r, "x/no")
        got = run("push", "--repo", r, "--branch", "x/no", "--target", "main", "--title", "T", "--body-file", body)
        check(got.get("pushed") is False and (got.get("why") or "").startswith("fatal: ") and "hunter2" not in repr(got), "a command line: %r" % got)
        # the clone's own ssh settings hold
        used = os.path.join(tmp, "own-ssh.log")
        with open(os.path.join(tmp, "own-ssh"), "w") as fh:
            fh.write("#!/bin/sh\necho \"$*\" >> '%s'\ncase \"$*\" in *git-*) sleep 60 ;; esac\necho 'Welcome to GitLab, @bo!'\n" % used)
        os.chmod(os.path.join(tmp, "own-ssh"), 0o755)
        o, _ = world("ownssh")
        sh(o, "remote", "set-url", "origin", "git@other.example.com:acme/shop.git", env=env), sh(o, "config", "core.sshCommand", os.path.join(tmp, "own-ssh"), env=env)
        check(run("which", "--repo", o).get("forge") == "gitlab" and "-T git@other.example.com" in open(used).read(), "core.sshCommand is used")
        t0 = time.monotonic()
        check(_run(["git", "-C", o, "ls-remote", "origin"], 1) is None and time.monotonic() - t0 < 15, "a call that hangs is ended")
        left = subprocess.run(["pgrep", "-f", os.path.join(tmp, "own-ssh")], stdout=subprocess.PIPE).stdout.split()
        check(not left, "with all it started: %r" % left)
        # what a person wrote stays, also where origin's requests cannot be read, or where the server has not moved a head yet
        def person(bare, n, target="release"):
            f = os.path.join(bare, "requests", n)
            words = "\n".join([open(f, encoding="utf-8").read().split("\n")[0], target, "A person's title", "A person's text"])
            with open(f, "w", encoding="utf-8") as fh:
                fh.write(words)
            return lambda: open(f, encoding="utf-8").read() == words
        q, qbare = world("unread")
        commit(q, "x/four")
        pushq = lambda *more: run("push", "--repo", q, "--branch", "x/four", "--target", "main", "--title", "Mine", "--body-file", body, *more)
        pushq()
        old = sh(qbare, "rev-parse", "refs/merge-requests/1/head", env=env)
        kept = person(qbare, "1")
        commit(q, "x/four"), pushq()
        sh(qbare, "update-ref", "refs/merge-requests/1/head", old, env=env)
        commit(q, "x/four")
        got = pushq()
        check(kept() and got.get("request", {}).get("existed") is True, "a head the server has not moved yet: %r" % got)
        sh(q, "config", "--unset", "url.%s.insteadOf" % qbare, env=env), sh(q, "config", "remote.origin.pushurl", qbare, env=env)
        commit(q, "x/four")
        got = pushq()
        check(kept() and got.get("request") == {"number": 1, "url": "https://git.example.com/acme/shop/-/merge_requests/1", "existed": None, "open": True} and "could not be read" in (got.get("note") or ""), "requests that cannot be read: %r" % got)
        check("could not be read" in run("find", "--repo", q, "--branch", "x/four", code=2), "find says so too")
        # a branch cut from another one with an open request asks for one of its own, whole
        commit(w, "spec/ACME-3-x"), push("spec/ACME-3-x")
        for name in ("prd/ACME-3-x", "prd/ACME-4-x"):
            sh(w, "switch", "-q", "-c", name, "spec/ACME-3-x", env=env)
            if name == "prd/ACME-4-x":  # pushed before, with no request asked for
                sh(w, "commit", "-q", "--allow-empty", "-m", "own", env=env), sh(w, "push", "-q", "origin", name, env=env)
            sh(w, "commit", "-q", "--allow-empty", "-m", "own 2", env=env)
            got = push(name)
            words = open(os.path.join(bare, "requests", str((got.get("request") or {}).get("number"))), encoding="utf-8").read().split("\n")
            check(got["request"]["existed"] is False and got["note"] is None and words[1:3] == ["main", title], "%s, on another's unmerged branch: %r %r" % (name, got, words[:3]))
        def aged(work, name, ago):  # when this clone's log of origin's branch was last written
            f = os.path.join(work, ".git", "logs", "refs", "remotes", "origin", name)
            os.utime(f, (time.time() - ago, time.time() - ago))
        # a person's words, where the server has not moved the head yet: a wrong clock, and a tip another clone pushed since
        for n, (clock, moved_on) in enumerate(((7200, False), (0, True))):
            k, kbare = world("slow%d" % n)
            pushk = lambda: run("push", "--repo", k, "--branch", "x/nine", "--target", "main", "--title", "Mine", "--body-file", body)
            commit(k, "x/nine"), pushk()
            first, words = sh(kbare, "rev-parse", "refs/merge-requests/1/head", env=env), person(kbare, "1")
            commit(k, "x/nine"), sh(k, "push", "-q", "origin", "x/nine", env=dict(env, GIT_COMMITTER_DATE="@%d +0000" % (time.time() - clock)) if clock else env)
            if moved_on:
                log_ = os.path.join(k, ".git", "logs", "refs", "remotes", "origin", "x/nine")
                lines_ = open(log_).read().splitlines(True)
                with open(log_, "w") as fh:
                    fh.writelines(lines_[:-1])
                aged(k, "x/nine", 7200)
            sh(kbare, "update-ref", "refs/merge-requests/1/head", first, env=env)
            commit(k, "x/nine")
            got = pushk()
            check(words() and got["request"]["existed"] is True, "a head not moved yet, %s: %r" % ("the tip another clone's" if moved_on else "a clock two hours back", got))
        # the other branch squash-merged and gone: its request's head is a commit of this one, pushed long ago with no request
        for name, ago, mine in (("prd/ACME-5-x", 7200, True), ("prd/ACME-6-x", 60, False)):
            other = name.replace("prd", "spec")
            sh(w, "switch", "-q", "main", env=env), commit(w, other), push(other), sh(w, "switch", "-q", "-c", name, other, env=env)
            sh(w, "commit", "-q", "--allow-empty", "-m", "own", env=env), sh(w, "push", "-q", "origin", name, env=env)
            sh(w, "push", "-q", "origin", ":" + other, env=env), sh(w, "commit", "-q", "--allow-empty", "-m", "own 2", env=env)
            aged(w, name, ago)
            got = push(name)
            words = open(os.path.join(bare, "requests", str((got.get("request") or {}).get("number"))), encoding="utf-8").read().split("\n")
            check((got["note"] is None and words[2] == title) is mine, "%s, pushed %d s ago: %r %r" % (name, ago, got, words[:3]))
        # what follows the link does not hide it
        commit(w, "feat/node@20")
        got = push("feat/node@20")
        check((got.get("request") or {}).get("open") is True and got["request"]["url"].endswith("/%d" % got["request"]["number"]), "a branch with an @: %r" % got)
        # refs carried over from a GitLab prove nothing
        for name, url in (("mirror", "git@github.corp.example:acme/shop.git"), ("mirrorhttp", "https://github.corp.example/acme/shop.git")):
            z, zbare = world(name, url=url, hook="#!/bin/sh\necho 'Create a pull request' >&2\n")
            sh(zbare, "update-ref", "refs/merge-requests/7/head", "refs/heads/main", env=env)
            commit(z, "x/five")
            if name == "mirror":
                check(run("which", "--repo", z).get("forge") == "other", "ssh greets as another forge")
            else:
                check(run("which", "--repo", z) == {"forge": "gitlab", "host": "github.corp.example", "slug": "acme/shop", "sure": False}, "a sign, and no proof: %r" % run("which", "--repo", z))
                got = run("push", "--repo", z, "--branch", "x/five", "--target", "main", "--title", "T", "--body-file", body)
                check(got.get("pushed") is True and got.get("forge") == "other" and got.get("request") is None, "an answer that is no GitLab's: %r" % got)
                sh(zbare, "config", "receive.advertisePushOptions", "false", env=env), commit(z, "x/five")
                got = run("push", "--repo", z, "--branch", "x/five", "--target", "main", "--title", "T", "--body-file", body)
                check(got.get("pushed") is True and got.get("forge") == "other" and got.get("new") is None, "nor where it takes no options: %r" % got)
        # a text longer than a push option can be, and a title longer than GitLab takes
        big = os.path.join(tmp, "big.md")
        with open(big, "w", encoding="utf-8") as fh:
            fh.write("ü \\n line\n" * 20000)
        commit(w, "x/six")
        got = run("push", "--repo", w, "--branch", "x/six", "--target", "main", "--title", "T" * 400, "--body-file", big, "--draft")
        held = open(os.path.join(bare, "requests", str((got.get("request") or {}).get("number"))), encoding="utf-8").read().split("\n", 3) if got.get("request") else ["", "", "", ""]
        check(got.get("pushed") is True and "cut" in (got.get("note") or "") and len(held[2]) == 255 and held[2].startswith("Draft: T") and 40000 < len(held[3].encode()) < 65516, "a long text is cut, and pushed: %r" % str(got)[:300])
        p = plan(w, "x/six-b", "main", "T", "ü" * 60000)
        check(60000 < len(p["options"][3].encode()) < 65516 and "cut" in p["note"], "one long line is cut inside: %d" % len(p["options"][3].encode()))
        # a push the cap ends, which origin took
        os.environ.update(env)
        commit(w, "x/seven")
        with open(os.path.join(bare, "hooks", "post-receive"), "a") as fh:
            fh.write("\nimport time; time.sleep(30)\n")
        t0, was = time.monotonic(), globals()["PUSH_CAP"]
        globals()["PUSH_CAP"] = 4
        got = push_request(w, "x/seven", "main", "Seven", body)
        globals()["PUSH_CAP"] = was
        glab(one={"iid": got["request"]["number"], "state": "opened", "draft": False, "source_branch": "x/seven"})
        check(_request(w, _which(w), "x/seven", globals()["held"](w, "x/seven")[1], [])["open"] is True, "and glab says that it is open")
        glab(rc=1)
        check(got["pushed"] is True and "did not finish" in (got["note"] or "") and (got["request"] or {}).get("open", 0) is None and time.monotonic() - t0 < 25, "a push the cap ended, and that landed: %r" % got)
        # nothing new to push, and a request asked for with more than a pipe holds: a server reads no option then
        with open(os.path.join(bare, "hooks", "post-receive"), "w") as fh:
            fh.write(HOOK)
        wide = "\U0001f6a2" * 255
        commit(w, "x/eight"), sh(w, "push", "-q", "origin", "x/eight", env=env)
        died = subprocess.run(["git", "-C", w, "push", "-o", "x" * 65000, "-o", wide, "origin", "x/eight"], stdout=subprocess.PIPE, stderr=subprocess.PIPE).returncode
        check(died == -signal.SIGPIPE, "git itself dies there, or this shows nothing: %d" % died)
        got = run("push", "--repo", w, "--branch", "x/eight", "--target", "main", "--title", wide, "--body-file", big)
        check(got.get("pushed") is True and got.get("why") is None and got.get("request") is None and got.get("note") == "nothing new was pushed, so no merge request was asked for" and got.get("new"), "nothing new to push, and a long text: %r" % str(got)[:300])
        # a git a signal ended: what origin holds says whether it landed
        real, dies = shutil.which("git"), os.path.join(tmp, "dies")
        os.mkdir(dies)
        for lands in (True, False):
            with open(os.path.join(dies, "git"), "w") as fh:
                fh.write("#!/bin/sh\ncase \"$*\" in *' push '*) %s; kill -PIPE $$ ;; esac\nexec '%s' \"$@\"\n" % ("'%s' \"$@\"" % real if lands else ":", real))
            os.chmod(os.path.join(dies, "git"), 0o755)
            commit(w, "x/nine")
            env["PATH"], was = dies + os.pathsep + env["PATH"], env["PATH"]
            got = push("x/nine")
            env["PATH"] = was
            check(got.get("pushed") is lands and "ended by signal 13" in ((got.get("note") if lands else got.get("why")) or ""), "a push a signal ended, %s: %r" % ("landed" if lands else "not landed", got))
        # what a server's answer is read as
        p = {"options": [], "known": [4], "held": {4: "4" * 40}, "note": None, "draft": True, "careful": True, "branch": "b", "target": "main", "title": "T"}
        view = "remote: View merge request for b:\nremote:   https://u:tok@git.example.com/acme/shop/-/merge_requests/%d\n"
        at = {"forge": "gitlab", "host": "git.example.com", "slug": "acme/shop", "web": "https://git.example.com"}
        got = answer(w, p, view % 4 + "remote: ====\nremote:   WARNINGS: Error encountered with push options 'merge_request.draft': no such option\nremote: ==========\n", at)
        check(got["request"]["existed"] is True and got["draft"] is False and "no such option" in got["note"] and "tok" not in json.dumps(got), "a warning beside an open request: %r" % got)
        got = answer(w, p, view % 5, at)
        check(got["request"]["existed"] is False and got["draft"] is True and "GitLab's own title" in got["note"], "another number is a new one: %r" % got)
        check(_new(dict(at, web="http://git.example.com:8080"), "b", "main", "T").startswith("http://git.example.com:8080/acme/shop/-/merge_requests/new?"), "the page keeps the origin's scheme and port")
        # what it is not run on
        sh(w, "remote", "set-url", "origin", "git@github.com:acme/shop.git", env=env)
        check(re.fullmatch(r"forge: not run \([^\n]+\)\n", push("spec/ACME-2-x", code=2)), "an origin that is no GitLab")
        check(re.fullmatch(r"forge: not run \([^\n]+\)\n", run("which", "--repo", tmp, code=2)), "no repository")
        sh(w, "remote", "remove", "origin", env=env)
        check(run("which", "--repo", w) == {"forge": "other", "host": None, "slug": None, "sure": True}, "no origin: %r" % run("which", "--repo", w))
    if failures:
        print("forge selftest: FAIL")
        for f in failures:
            print("  " + f)
        return 1
    print("forge selftest: PASS (%d checks)" % ran[0])
    return 0


def main():
    ap = argparse.ArgumentParser(description="Which forge an origin is, and a GitLab merge request opened by a push.")
    ap.add_argument("verb", nargs="?", choices=("which", "push", "find", "search"))
    for name in ("repo", "branch", "target", "title", "body-file", "text"):
        ap.add_argument("--" + name)
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--open", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    os.environ.update(GIT_TERMINAL_PROMPT="0", LC_ALL="C", LANGUAGE="")
    need = {"which": ("repo",), "find": ("repo", "branch"), "search": ("repo", "text"), "push": ("repo", "branch", "target", "title", "body_file")}.get(a.verb)
    try:
        if not need or not all(getattr(a, n) for n in need):
            raise Stop("usage: which --repo; find --repo --branch; search --repo --text; push --repo --branch --target --title --body-file")
        out = which(a.repo) if a.verb == "which" else find(a.repo, a.branch) if a.verb == "find" else search(a.repo, a.text, a.open) if a.verb == "search" else push_request(a.repo, a.branch, a.target, a.title, a.body_file, a.draft)
    except Stop as e:
        print("forge: not run (%s)" % e, file=sys.stderr)
        return 2
    except Exception:  # never a partial result, and never a text it did not write itself
        print("forge: not run (internal error)", file=sys.stderr)
        return 2
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
