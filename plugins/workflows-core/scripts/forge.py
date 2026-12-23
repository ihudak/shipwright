#!/usr/bin/env python3
"""forge.py — which forge a repository's origin is, and a GitLab merge request opened by the push itself.

  forge.py which --repo <path>
  forge.py push  --repo <path> --branch <name> --target <name> --title <text> --body-file <file> [--draft]
  forge.py find  --repo <path> --branch <name>
  forge.py --selftest

It implements workflows-core's phase-handoff §2.6.2; a change here is a change there, and to --selftest. GitLab opens a
merge request from a push that carries options, with the right the push already needs and no other tool: measured on a
self-managed GitLab on 2026-12-23, and what it printed there is what the self-test's stand-in prints.

which: {"forge": "github" | "gitlab" | "other", "host", "slug", "sure"}. gitlab only where the server says so: the host is
  gitlab.com, its ssh greeting opens "Welcome to GitLab", or, over https, where nothing greets, origin holds a
  refs/merge-requests/ ref -- then sure is false, since such refs can be carried over, until a push is answered. A host's name proves nothing. Read-only and capped.
push: pushes <branch> with a merge request asked for into <target>, for a gitlab origin alone:
  {"pushed", "why", "request": {"number", "url", "existed", "open"} | null, "draft", "note", "new": <url>, "forge"}.
  why: git's or the server's first line where nothing was pushed. note: why no request came, or what to know of the one that
  did. new: the page that opens one, its title filled in. existed: null where origin's requests could not be read before the
  push. open: true, or null where git cannot tell. forge: other where the answer was no GitLab's: the branch is pushed, and
  its pull request is another tool's to open.
  A branch that may have an open request keeps the title, text and target a person gave it: the push then adds its commits
  alone, and under --draft the draft mark. So it is too where origin's requests cannot be read. A text no push option can
  carry is cut, and note says so. A server that takes no options gets the branch. Nothing is pushed twice, forced or deleted.
find: {"number", "url"} of the request whose head is the commit origin holds <branch> at, or nulls. Whether it is open, merged
  or closed cannot be told from git.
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

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE_CAP, GREET_CAP, PUSH_CAP = 20, 10, 300
OPTION = 65000  # bytes of the longest push option git sends whole
TITLE = 255     # characters of the longest title GitLab takes
SHORT = 300  # of a server's line


class Stop(Exception):
    pass


def _run(argv, cap=PROBE_CAP):
    """The call's CompletedProcess, or None where it could not start or the cap ended it. It runs in a session of its own, so
    nothing it starts can prompt, and the cap ends all of it. The clone's own ssh settings hold."""
    try:
        p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True,
                             env=dict(os.environ, GIT_TERMINAL_PROMPT="0", LC_ALL="C", LANGUAGE=""))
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
    """Plain git: each read here is of refs, commits or settings, which runs nothing the clone's configuration names, or
    asks origin and means to."""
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
        m = re.match(r"^(https?|ssh)://(?:[^/@]*@)?([^/:@]+)(?::(\d+))?/(.+)$", url, re.I) or re.match(r"^()(?:[^/@:]+@)?([^/:@]+)()(?<!\\):(?!//)([^\\].*)$", url)
        if m and not re.match(r"^[A-Za-z]:[\\/]", url) and "@" not in m.group(4):
            return url, m.group(2), re.sub(r"\.git$", "", m.group(4).strip("/")), m.group(3) or None
    return first, None, None, None


def which(root):
    return {k: v for k, v in _which(root).items() if k != "web"}


def _which(root):
    url, host, slug, port = origin(root)
    out = {"forge": "other", "host": host, "slug": slug, "web": None, "sure": True}
    if not host:
        return out
    web = re.match(r"(https?)://", url, re.I)
    if not web:  # an alias of ~/.ssh/config names another host
        r = _ssh(root, "-G", host)
        real = re.search(r"(?m)^hostname (\S+)$", r.stdout.decode("utf-8", "replace")) if r and r.returncode == 0 else None
        out["host"] = {"ssh.github.com": "github.com", "altssh.gitlab.com": "gitlab.com"}.get(real.group(1), real.group(1)) if real else host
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
    """(every merge request's number origin holds, those that may be <branch>'s, origin's tip of it): their head is that tip,
    or, with <target>, a commit of the branch that is not in it and no other branch's tip -- a server moves a request's head
    some time after the push, and a branch can stand on another one with a request of its own.
    None where origin could not be read: that is not the same as holding none."""
    r = git(root, "ls-remote", "origin", "refs/heads/*", "refs/merge-requests/*/head", cap=60)
    if r is None or r.returncode:
        return None
    said = r.stdout.decode("utf-8", "replace")
    tips = {b: c for c, b in re.findall(r"(?m)^([0-9a-f]+)\trefs/heads/(.+)$", said)}
    tip = tips.pop(branch, None)
    every = {int(n): c for c, n in re.findall(r"(?m)^([0-9a-f]+)\trefs/merge-requests/(\d+)/head$", said)}
    mine = {tip} if tip else set()
    if target and every and tip:  # a branch origin never held has no request yet
        r = git(root, "rev-list", "--max-count=5000", "refs/heads/" + branch, "--not", "refs/remotes/origin/" + target)
        if r is None or r.returncode:
            r = git(root, "rev-list", "--max-count=500", "refs/heads/" + branch)
        mine |= set(r.stdout.decode().split()) - set(tips.values()) if r and r.returncode == 0 else set()
    return sorted(every), sorted(n for n, c in every.items() if c in mine), tip


def find(root, branch):
    at = _which(root)
    if at["forge"] != "gitlab":
        raise Stop("origin is no GitLab")
    got = held(root, branch)
    if got is None:
        raise Stop("origin's merge requests could not be read")
    n = got[1][-1] if got[1] else None
    return {"number": n, "url": _page(at, n) if n else None}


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
           "known": seen and seen[0], "held": seen[1] if seen else []}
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
        n = plan["held"][-1]
        return dict(out, new=None, request={"number": n, "url": _page(at, n), "existed": True, "open": None}, note="nothing new was pushed, so GitLab did not say whether it is still open")
    if "up-to-date" not in said and not warned and "merge request" not in words and "/merge_requests" not in words:
        return dict(out, forge="other", new=None, note="origin did not answer as a GitLab does")
    out["note"] = warned or ("nothing new was pushed, so no merge request was asked for" if "up-to-date" in said else "origin's answer named no merge request")
    return out


NO_OPTIONS = "does not support push options"


def push_request(root, branch, target, title, body_file, draft=False):
    at = _which(root)
    if at["forge"] != "gitlab":
        raise Stop("origin is no GitLab")
    p, core = plan(root, branch, target, title, read(body_file), draft), _core()
    out = {"pushed": False, "why": None, "request": None, "draft": False, "note": None, "new": None, "forge": "gitlab"}

    def go(options):
        """(git's exit status, or None where the call was ended; what it said)"""
        try:
            r = core.sb.git_bounded(root, PUSH_CAP, "push", "-u", "origin", branch, *[x for o in options for x in ("-o", o)])
        except core.NotRun as e:
            return None, _line(str(e)) or "git push was ended"
        said = (r.stderr + b"\n" + r.stdout).decode("utf-8", "replace")
        if r.returncode < 0:
            return None, "git push ended by signal %d" % -r.returncode
        return (None, "git push did not finish within %d s" % PUSH_CAP) if r.returncode == 124 else (r.returncode, said)
    code, said = go(p["options"])
    if code and NO_OPTIONS in said:
        code, said = go(())
        if code == 0:
            got = answer(root, p, said, at)
            return dict(out, pushed=True, **dict(got, note=got["note"] if got["request"] or got["forge"] == "other" else "origin takes no push options"))
    if code is None:  # ended, not refused: origin may have taken it
        seen = held(root, branch)
        if seen is None:
            return dict(out, why=said + ", and whether origin took it could not be read")
        if not seen[2] or seen[2] != _ours(root, branch):
            return dict(out, why=said)
        n = seen[1][-1] if seen[1] else None
        return dict(out, pushed=True, note=said + ", though origin holds the branch", new=None if n else _new(at, branch, target, p["title"]),
                    request={"number": n, "url": _page(at, n), "existed": p["known"] and n in p["known"], "open": None} if n else None)
    if code:
        lines = said.splitlines()
        return dict(out, why=_line("\n".join(x for x in lines if x.startswith("remote:") and x[7:].strip(" =")), "gitlab:", "error", "fatal")
                    or _line(said, "!", "error:", "fatal:") or "git exited %d" % code)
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

SSH = """#!/bin/sh
echo "$*" >> "$SSH_LOG"
case "$*" in *git.example.com*) echo "Welcome to GitLab, @ann!"; exit 0 ;; *slow*) sleep 60 ;; *github*) echo "Hi ann! You've successfully authenticated, but GitHub does not provide shell access."; exit 1 ;; esac
echo "PTY allocation request failed: this is not GitLab" >&2; exit 1
"""


def selftest():
    failures, ran = [], [0]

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
        for k, v in (("user.name", "t"), ("user.email", "t@example.invalid"), ("commit.gpgsign", "false"), ("init.defaultBranch", "main")):
            subprocess.run(["git", "config", "--file", env["GIT_CONFIG_GLOBAL"], k, v], check=True)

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
        for url, want in (("git@github.com:acme/shop.git", "github"), ("https://github.com/acme/shop", "github"), ("git@git.example.com:acme/shop.git", "gitlab"), ("ssh://git@git.example.com:2222/a/b/shop.git", "gitlab"),
                          ("https://gitlab.com/acme/shop.git", "gitlab"), ("git@gitlab.nowhere.example:acme/shop.git", "other"), ("https://u:tok@forge.example/acme/shop.git", "other"), ("/srv/shop.git", "other")):
            check(kind(url) == want, "%s is %s: %r" % (url, want, kind(url)))
        got = run("which", "--repo", w)
        check("tok" not in json.dumps(got) and got.get("host") is None, "a path has no host: %r" % got)
        kind("ssh://git@git.example.com:2222/a/b/shop.git")
        check(run("which", "--repo", w).get("slug") == "a/b/shop" and "-p 2222" in open(log).read(), "a nested group and its port: %r" % run("which", "--repo", w))
        v, _ = world("https", url="https://forge.example/acme/shop.git")
        check(run("which", "--repo", v).get("forge") == "other", "an https origin that shows nothing")
        commit(v, "x/one"), sh(v, "push", "-q", "-o", "merge_request.create", "origin", "x/one", env=env)
        check(run("which", "--repo", v).get("forge") == "gitlab", "an https origin that holds a merge request")
        sh(w, "remote", "set-url", "origin", "git@git.example.com:acme/shop.git", env=env)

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
        # a person has given it another title, text and target since
        with open(os.path.join(bare, "requests", "1"), "w", encoding="utf-8") as fh:
            fh.write("design/ACME-1-x open\nrelease\nA person's title\nA person's text")
        check(push("design/ACME-1-x").get("request") == {"number": 1, "url": url, "existed": True, "open": True}, "a second push updates it")
        check(open(os.path.join(bare, "requests", "1"), encoding="utf-8").read() == "design/ACME-1-x open\nrelease\nA person's title\nA person's text", "and changes nothing a person wrote")
        commit(w, "design/ACME-1-x")
        got = push("design/ACME-1-x", "--draft")
        check(got.get("draft") is True and open(os.path.join(bare, "requests", "1"), encoding="utf-8").read() == "design/ACME-1-x open\nrelease\nDraft: A person's title\nA person's text", "marked a draft, its own words kept: %r" % got)
        check(run("find", "--repo", w, "--branch", "design/ACME-1-x") == {"number": 1, "url": url}, "found by its commit: %r" % run("find", "--repo", w, "--branch", "design/ACME-1-x"))
        got = push("design/ACME-1-x")
        check(got.get("pushed") is True and got.get("request") == {"number": 1, "url": url, "existed": True, "open": None} and "still open" in got.get("note", ""), "nothing new to push: what is there is found: %r" % got)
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
        check(run("find", "--repo", w, "--branch", "spec/ACME-2-x") == {"number": None, "url": None}, "none for its commit")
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
        p = {"options": [], "known": [4], "held": [4], "note": None, "draft": True, "careful": True, "branch": "b", "target": "main", "title": "T"}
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
    ap.add_argument("verb", nargs="?", choices=("which", "push", "find"))
    for name in ("repo", "branch", "target", "title", "body-file"):
        ap.add_argument("--" + name)
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    os.environ.update(GIT_TERMINAL_PROMPT="0", LC_ALL="C", LANGUAGE="")
    need = {"which": ("repo",), "find": ("repo", "branch"), "push": ("repo", "branch", "target", "title", "body_file")}.get(a.verb)
    try:
        if not need or not all(getattr(a, n) for n in need):
            raise Stop("usage: which --repo; find --repo --branch; push --repo --branch --target --title --body-file")
        out = which(a.repo) if a.verb == "which" else find(a.repo, a.branch) if a.verb == "find" else push_request(a.repo, a.branch, a.target, a.title, a.body_file, a.draft)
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
