#!/usr/bin/env python3
"""forge.py — which forge a repository's origin is, and a GitLab merge request opened by the push itself.

  forge.py which --repo <path>
  forge.py push  --repo <path> --branch <name> --target <name> --title <text> --body-file <file> [--draft]
  forge.py find  --repo <path> --branch <name>
  forge.py --selftest

It implements workflows-core's phase-handoff §2.6.2; a change here is a change there, and to --selftest. GitLab opens a
merge request from a push that carries options, with the right the push already needs and no other tool: measured on a
self-managed GitLab on 2026-12-23, and what it printed there is what the self-test's stand-in prints.

which: {"forge": "github" | "gitlab" | "other", "host", "slug"}. gitlab only where the server says so: the host is
  gitlab.com, or its ssh greeting opens "Welcome to GitLab", or origin holds a refs/merge-requests/ ref. A host's name proves
  nothing. Every probe is read-only and capped.
push: pushes <branch> with a merge request asked for into <target>, for a gitlab origin alone:
  {"pushed", "why", "request": {"number", "url", "existed", "open"} | null, "draft", "note", "new": <url>}.
  why: git's first error line where nothing was pushed. note: why no request came, in the server's words, or what to know of
  the one that did. new: the page that opens one, its title filled in. open: true, or null where git cannot tell. The options
  are sent once; where the server takes none, the branch is pushed plainly. A branch that already has an open request keeps
  it, with the title, text and target it has: the push only adds the commits, and under --draft marks it a draft. Nothing is
  pushed twice, forced or deleted.
find: {"number", "url"} of the request whose head is the commit origin holds <branch> at, or nulls. Whether it is open, merged
  or closed cannot be told from git.

Exit 0: it ran, one JSON object on stdout. Exit 2: it could not, one line on stderr. No URL printed holds a credential, and
what a server says is printed as data, one line of it. Python standard library only, 3.9 on.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE_CAP, PUSH_CAP = 20, 300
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
    return _run(["git", "-C", root, *args], cap)


def _ssh(root, *args):
    """ssh as git would run it for <root>: the command its settings name, else ssh."""
    r = git(root, "config", "--get", "core.sshCommand")
    own = os.environ.get("GIT_SSH_COMMAND") or (r.stdout.decode("utf-8", "replace").strip() if r and r.returncode == 0 else "")
    return _run(["sh", "-c", own + ' "$@"', "ssh", *args] if own else ["ssh", *args])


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
    """(origin's URL as configured, the host ssh or https reaches, its path without `.git`), Nones where it has none."""
    r = git(root, "rev-parse", "--git-dir")
    if r is None or r.returncode:
        raise Stop("--repo is no git repository")
    r = git(root, "config", "--get", "remote.origin.url")
    url = r.stdout.decode("utf-8", "replace").strip() if r and r.returncode == 0 else ""
    m = re.match(r"^(https?|ssh)://(?:[^/@]*@)?([^/:@]+)(?::(\d+))?/(.+)$", url, re.I) or re.match(r"^()(?:[^/@:]+@)?([^/:@]+)()(?<!\\):(?!//)([^\\].*)$", url)
    if not m or re.match(r"^[A-Za-z]:[\\/]", url) or "@" in m.group(4):
        return url, None, None, None
    return url, m.group(2), m.group(3) or None, re.sub(r"\.git$", "", m.group(4).strip("/"))


def which(root):
    url, host, port, slug = origin(root)
    out = {"forge": "other", "host": host, "slug": slug}
    if not host:
        return out
    web = re.match(r"https?://", url, re.I)
    if not web:  # an alias of ~/.ssh/config names another host
        r = _ssh(root, "-G", host)
        real = re.search(r"(?m)^hostname (\S+)$", r.stdout.decode("utf-8", "replace")) if r and r.returncode == 0 else None
        out["host"] = {"ssh.github.com": "github.com", "altssh.gitlab.com": "gitlab.com"}.get(real.group(1), real.group(1)) if real else host
    if out["host"].lower() == "github.com":
        return dict(out, forge="github")
    if out["host"].lower() == "gitlab.com":
        return dict(out, forge="gitlab")
    if not web:
        user = re.match(r"^(?:ssh://)?([^/@:]+)@", url)
        r = _ssh(root, "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", *(["-p", port] if port else []), "-T", (user.group(1) + "@" if user else "") + host)
        if r and re.match(rb"\s*Welcome to GitLab\b", r.stdout):
            return dict(out, forge="gitlab")
    r = git(root, "ls-remote", "origin", "refs/merge-requests/*/head")
    return dict(out, forge="gitlab") if r and r.returncode == 0 and b"refs/merge-requests/" in r.stdout else out


def _page(at, rest):
    return "https://%s/%s/-/merge_requests/%s" % (at["host"], at["slug"], rest)


def page(root, branch, target, title):
    """The page that opens a merge request for <branch>, its title filled in."""
    at = which(root)
    if not at["host"]:
        raise Stop("origin names no host")
    return _new(at, branch, target, title)


def _new(at, branch, target, title):
    return _page(at, "new?" + urllib.parse.urlencode([("merge_request[source_branch]", branch), ("merge_request[target_branch]", target), ("merge_request[title]", title)]))


def heads(root):
    """{commit: number} of the merge requests origin holds, the latest of a commit's."""
    r = git(root, "ls-remote", "origin", "refs/merge-requests/*/head", cap=60)
    found = re.findall(r"(?m)^([0-9a-f]+)\s+refs/merge-requests/(\d+)/head$", r.stdout.decode()) if r and r.returncode == 0 else []
    return {c: int(n) for c, n in sorted(found, key=lambda x: int(x[1]))}


def tip(root, branch):
    r = git(root, "ls-remote", "origin", "refs/heads/" + branch)
    return r.stdout.decode().split("\t")[0].strip() or None if r and r.returncode == 0 else None


def find(root, branch, at=None):
    at = at or which(root)
    if at["forge"] != "gitlab":
        raise Stop("origin is no GitLab")
    n = heads(root).get(tip(root, branch))
    return {"number": n, "url": _page(at, n) if n else None}


def push_request(root, branch, target, title, body_file, draft=False):
    at = which(root)
    if at["forge"] != "gitlab":
        raise Stop("origin is no GitLab")
    try:
        with open(body_file, encoding="utf-8") as fh:
            body = fh.read().rstrip("\n")
    except (OSError, ValueError):
        raise Stop("--body-file cannot be read")
    title = " ".join(title.split())
    before = heads(root).get(tip(root, branch))  # the request this branch had, open or not
    out = {"pushed": False, "why": None, "request": None, "draft": False, "note": None, "new": None}
    # a push option holds no line break: GitLab makes one of every \n, a text's own too, so an invisible word joiner keeps
    # that one apart; it leaves every other backslash alone (both read off a real server)
    ask = ["merge_request.create", "merge_request.target=" + target, "merge_request.title=" + ("Draft: " if draft else "") + title,
           "merge_request.description=" + body.replace("\r", "").replace("\\n", "\\\u2060n").replace("\n", "\\n")]
    if before:  # it may be open, and an option would write over the title, the text or the target a person gave it
        ask = ["merge_request.create"] + (["merge_request.draft"] if draft else [])
    plain = ["push", "-u", "origin", branch]
    r = git(root, *plain, *[x for o in ask for x in ("-o", o)], cap=PUSH_CAP)
    if r is not None and r.returncode and b"does not support push options" in r.stderr:
        out["note"] = "origin takes no push options"
        r = git(root, *plain, cap=PUSH_CAP)
    if r is None:
        return dict(out, why="git push did not finish within %d s" % PUSH_CAP)
    if r.returncode:
        said = r.stderr + r.stdout
        return dict(out, why=_line(b"\n".join(x for x in said.splitlines() if x.startswith(b"remote:") and x[7:].strip(b" =")), "gitlab:", "error", "fatal") or _line(said, "!", "error:", "fatal:"))
    out["pushed"] = True
    said = " ".join(x[7:].strip() for x in (r.stderr + r.stdout).decode("utf-8", "replace").splitlines() if x.startswith("remote:"))
    m = re.search(r"View merge request for \S+:\s+(https?://\S+/-/merge_requests/(\d+))(?=\s|$)", said)
    n = int(m.group(2)) if m else before if b"up-to-date" in r.stderr + r.stdout else None
    if n:
        own = "an earlier merge request of this branch is closed, so this one carries GitLab's own title, text and target" if before and n != before else None
        return dict(out, request={"number": n, "url": m.group(1) if m else _page(at, n), "existed": n == before, "open": True if m else None},
                    draft=bool(draft and m and not out["note"]), note=own if m else "nothing new was pushed, so GitLab did not say whether it is still open")
    warned = re.search(r"WARNINGS:\s*(.*?)\s*={10,}", said)
    out["note"] = out["note"] or _line(warned.group(1) if warned else "", "\0") or "origin's answer named no merge request"
    out["new"] = _new(at, branch, target, title)
    return out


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

        def commit(work, branch):
            if sh(work, "branch", "--show-current", env=env) != branch:
                sh(work, "switch", "-q", "-c", branch, "main", env=env)
            sh(work, "commit", "-q", "--allow-empty", "-m", "more", env=env)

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
        check(got == {"pushed": True, "why": None, "request": {"number": 1, "url": url, "existed": False, "open": True}, "draft": False, "note": None, "new": None}, "opened: %r" % got)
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
        # what it is not run on
        sh(w, "remote", "set-url", "origin", "git@github.com:acme/shop.git", env=env)
        check(re.fullmatch(r"forge: not run \([^\n]+\)\n", push("spec/ACME-2-x", code=2)), "an origin that is no GitLab")
        check(re.fullmatch(r"forge: not run \([^\n]+\)\n", run("which", "--repo", tmp, code=2)), "no repository")
        sh(w, "remote", "remove", "origin", env=env)
        check(run("which", "--repo", w) == {"forge": "other", "host": None, "slug": None}, "no origin: %r" % run("which", "--repo", w))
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
