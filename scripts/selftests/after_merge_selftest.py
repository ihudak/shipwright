# after_merge_selftest.py — after-merge.py's selftest, and that of opened_prs.py, resume_pointers.py and after_merge_report.py.
#
# after-merge.py --selftest executes this file in that script's own namespace, so every name here that this file does not
# define is the script's. It is never imported, because the tests read and patch the script through its own names. It lives
# outside the plugin so that it is not shipped to users.

# Run on its own, this file has no script around it: _run_selftest is a name only that script defines. (__name__ cannot tell
# the two apart, since in the script's namespace it is "__main__" too.)
if "_run_selftest" not in globals():
    raise SystemExit("after_merge_selftest.py: not run (it runs only inside after-merge.py: "
                     "python3 plugins/workflows-core/scripts/after-merge.py --selftest)")

import collections
import concurrent.futures
import contextlib
import hashlib
import http.server
import json
import os
import random
import re
import shlex
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import threading
import time

FAILED, CHECKED = [], [0]


def check(cond, name):
    """One check, on one line: a run of every group counts the lines."""
    CHECKED[0] += 1
    print(("ok   " if cond else "FAIL ") + " ".join(name.splitlines()))
    if not cond:
        FAILED.append(name)


def raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return True
    return False


OFF, HELD = [], [0]  # the lines with a command off the report's list, and how many lines were held against it
GIT_NAMES = set()  # git's own commands, as git lists them


def _off_list(line):
    """The commands that <line> names, git's, gh's and glab's, rm and mv, and after_merge_report.py's FORMS do not have."""
    if not GIT_NAMES:
        GIT_NAMES.update(subprocess.run(["git", "--list-cmds=main"], check=True, capture_output=True, text=True).stdout.split())
    for form in _ar().FORMS:
        line = form.sub(" ", line)
    return [x[0] for x in re.finditer(r"\b(?:git((?: -[cC] \S+| --(?:git-dir|work-tree)[ =]\S+| --?[\w=./-]+)*) ([a-z][\w-]*)|(?:glab|rm|mv) [\w~/'-]+|"
                                      r"gh (?:api|auth|issue|pr|release|repo|run|workflow)\b[^,;]*)", line)
            if x[1] or x[2] is None or x[2] in GIT_NAMES]


def _hold(said):
    """Hold what this script printed, <said>, against that list: a report's lines and the texts of its questions."""
    with contextlib.suppress(ValueError, AttributeError, TypeError):
        said = json.loads(said) if isinstance(said, str) else said
        lines = list(said.get("report") or []) + [x for ask in said.get("asks") or [] for x in ask.values() if isinstance(x, str)]
        HELD[0] += len(lines)
        OFF.extend("%s: %s" % (", ".join(_off_list(line)), line) for line in lines if _off_list(line))


def _env(home):
    """A child's environment: its own HOME, no GIT_ variable of the caller's and none of the user's git config. git's own
    clean-up is off, at the far end of a push too: it runs on beside the test, and its lock file comes and goes."""
    env, settings = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, os.path.join(home, ".gitconfig")
    if not os.path.exists(settings):
        _write(settings, "[maintenance]\n\tauto = false\n")
    env.update(HOME=home, XDG_CONFIG_HOME=home, GIT_CONFIG_GLOBAL=settings, GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_NAME="Tester", GIT_AUTHOR_EMAIL="tester@example.invalid", GIT_COMMITTER_NAME="Tester",
               GIT_COMMITTER_EMAIL="tester@example.invalid", CLAUDE_CODE_SESSION_ID="session-1",
               PATH=os.path.join(home, "bin") + os.pathsep + env.get("PATH", os.defpath), GIT_SSH_VARIANT="ssh",
               GIT_SSH_COMMAND="'%s'" % os.path.join(home, "bin", "fake-ssh"))
    for name in ("SPECS_PATH", "REPOS_PATH", "DOCS_PATH", "ARCHITECTURE_REPO_PATH", "GIT_USER_INITIALS"):
        env.pop(name, None)
    return env


def _git(home, repo, *args):
    subprocess.run(["git", "-C", repo] + list(args), check=True, capture_output=True, env=_env(home))


def _repo(tmp, name, origin=None):
    path = os.path.join(tmp, name)
    os.makedirs(path)
    _git(tmp, path, "init", "-q")
    if origin:
        _git(tmp, path, "remote", "add", "origin", origin)
    return path


def _cli(tmp, *args, cwd=None, **env):
    r = subprocess.run([sys.executable, os.path.join(HERE, "after-merge.py")] + list(args), capture_output=True,
                       text=True, env=dict(_env(tmp), **env), cwd=cwd, timeout=60)
    _hold(r.stdout)
    return r


def _record_texts():
    out = []
    folder = _op().folder()
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        with open(os.path.join(folder, name), encoding="utf-8") as fh:
            out.append(fh.read())
    return "\n".join(out)


def _rec(**kw):
    r = {"repo_path": "/work/api", "host": "github.com", "slug": "acme/api", "branch": "feat/A-1-x", "pr": 1,
         "url": "https://github.com/acme/api/pull/1", "kind": "code", "command": "/dev-workflows:implement",
         "key": "A-1", "specs": "github.com/acme/specs", "head": "c" * 40, "at": "2026-12-22T10:00:00Z"}
    r.update(kw)
    return r


def _files(folder):
    return sorted(os.listdir(folder))


def _unlistable(op):
    good, bad = op.read_all()
    return good == [] and [b["path"] for b in bad] == [op.folder()] and bool(bad[0]["reason"])


def group_records(tmp):
    """opened_prs.py: write, read_all, remove."""
    op = _op()
    check(op.folder() == os.path.join(tmp, ".claude", "dev-workflows", "opened-prs"), "the folder is under HOME")
    check(op.read_all() == ([], []), "no folder, no records")
    p1 = op.write(_rec(pr=None))
    p2 = op.write(_rec(pr=7))
    check(p1 == p2 and len(op.read_all()[0]) == 1, "one branch, one record")
    check(op.read_all()[0][0]["pr"] == 7, "the later push replaces the record")
    want = hashlib.sha256(b"github.com\nacme/api\nfeat/A-1-x").hexdigest()[:24] + ".json"
    check(p1 == os.path.join(op.folder(), want), "the file name comes from host, slug and branch")
    check(op.read_all()[0][0] == dict(_rec(pr=7), path=p1), "a record reads back whole, with its path")
    check(op.held("github.com", "acme/api", "feat/A-1-x") == _rec(pr=7), "the record of one branch is found")
    check([op.held(*key) for key in (("github.com", "acme/api", "feat/other"), ("ghe.example", "acme/api", "feat/A-1-x"),
                                     (None, None, None))] == [None] * 3, "and another's is not")
    check(op.write(op.read_all()[0][0]) == p1 and "path" not in json.loads(_record_texts()),
          "a record read back can be written, and its path is not stored")
    for name, kw in (("an unsafe branch", {"branch": "--upload-pack=x"}), ("a key of another shape", {"key": "PRD 12"}),
                     ("a key that runs something", {"key": "$(touch x)"}), ("a key with a line after it", {"key": "A-1\n"}),
                     ("a command that names no plugin", {"command": "/implement"}),
                     ("a command with words after it", {"command": "/dev-workflows:implement now"}),
                     ("an unknown kind", {"kind": "tests"}), ("a relative repo_path", {"repo_path": "api"}),
                     ("a pr that is a bool", {"pr": True}), ("a pr of 0", {"pr": 0}),
                     ("an empty slug", {"slug": ""}), ("a command of two lines", {"command": "a\nb"}),
                     ("an at that is no UTC time", {"at": "yesterday"}), ("a null branch", {"branch": None}),
                     ("a head that is no full commit id", {"head": "c" * 39}),
                     ("a head in capitals", {"head": "C" * 40}),
                     ("a head that is no text", {"head": 7}), ("a head that is an option", {"head": "--all"})):
        check(raises(ValueError, op.write, _rec(**kw)), name + " is refused")
    missing = _rec()
    del missing["kind"]
    check(raises(ValueError, op.write, missing), "a missing field is refused")
    nulls = op.write(_rec(branch="docs/n", pr=None, url=None, key=None, specs=None, head=None, host="",
                          slug="/srv/api", at="2026-12-21T10:00:00Z"))
    good, bad = op.read_all()
    check([r["branch"] for r in good] == ["docs/n", "feat/A-1-x"] and bad == [],
          "nullable fields may be null, and the oldest record comes first")
    names = [op.specs_name(dict(zip(("host", "slug"), origin))) for origin in (
        ("github.com", "acme/specs"), ("", "/srv/specs"), (None, None), ("github.com", ""), ("github.com", "a\nb"))]
    check(names == ["github.com/acme/specs"] + [None] * 4, "a specs repository is named by its host and slug, or not")
    with open(nulls, encoding="utf-8") as fh:
        older = json.load(fh)
    del older["specs"], older["head"]
    _write(nulls, json.dumps(older))
    good, bad = op.read_all()
    check((bad, [(r["specs"], r["head"]) for r in good]) == ([], [(None, None), ("github.com/acme/specs", "c" * 40)]),
          "a record that says nothing of its specs repository or its commit reads as one that names none")
    op.remove(nulls)
    op.remove(nulls)
    check(len(op.read_all()[0]) == 1, "remove takes one record, and a missing file is no error")

    hostile = {"bad.json": '{"branch":', "evil.json": json.dumps(_rec(branch="--upload-pack=x")),
               "key.json": json.dumps(_rec(key="$(--upload-pack)")),
               "list.json": "[]", "deep.json": "[" * 60000, "huge.json": " " * 70000, "latin.json": b"\xff"}
    for name, data in hostile.items():
        with open(os.path.join(op.folder(), name), "wb") as fh:
            fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))
    os.makedirs(os.path.join(op.folder(), "dir.json"))
    if hasattr(os, "mkfifo"):
        os.mkfifo(os.path.join(op.folder(), "fifo.json"))
        hostile["fifo.json"] = None
    good, bad = op.read_all()
    check(len(good) == 1 and sorted(os.path.basename(b["path"]) for b in bad) == sorted(list(hostile) + ["dir.json"]),
          "every unreadable, truncated or hostile record is named, the rest read")
    check(all(b["reason"] and "upload-pack" not in b["reason"] for b in bad),
          "each bad record has a reason that quotes none of it")

    check(raises(ValueError, op.remove, "/etc/hosts"), "remove stays in its folder")
    outside = os.path.join(tmp, "outside.json")
    open(outside, "w").close()
    check(raises(ValueError, op.remove, os.path.join(op.folder(), "..", "..", "..", "outside.json"))
          and os.path.exists(outside), "remove follows no .. out of its folder")

    check(raises(ValueError, op.remove, os.path.join(op.folder(), "dir.json")), "remove's one failure is ValueError")
    before = _files(op.folder())
    check(raises(ValueError, op.write, _rec(branch="big", url="x" * op.READ_CAP)) and _files(op.folder()) == before,
          "a record too large to read back is not written")
    shutil.rmtree(op.folder())
    open(op.folder(), "w").close()
    check(_unlistable(op), "a records folder that is a file is one bad entry")
    os.unlink(op.folder())
    os.makedirs(op.folder())
    os.chmod(op.folder(), 0)
    check(os.geteuid() == 0 or _unlistable(op), "a records folder nobody can read is one bad entry")
    os.chmod(op.folder(), 0o700)

    sg = _sg()
    check((op.SAFE_BRANCH.pattern, op.SAFE_BRANCH.flags) == (sg.SAFE_BRANCH.pattern, sg.SAFE_BRANCH.flags),
          "the safe-branch pattern is specs-git.py's")
    check(op.KEY.pattern == "(?:%s)\\Z" % sg.KEY_RE.pattern, "and a key's is")
    names = ["", "feat/A-1-x", "-x", "--upload-pack=x", "a b", "a$(b)", "a\n", "a..b", "x@{1}", "a`b", None, 3]
    names += [s for n in range(0x300) for s in (chr(n), "a" + chr(n))]
    check([op.safe_branch(n) for n in names] == [sg.safe_branch(n) for n in names],
          "safe_branch accepts and refuses the names specs-git.py's does")


def group_record(tmp):
    """after-merge.py record."""
    op = _op()
    token = _repo(tmp, "token", "https://user:TOKEN@github.com/acme/api.git")
    sub = os.path.join(token, "src")
    os.makedirs(sub)
    r = _cli(tmp, "record", "--repo", sub, "--branch", "feat/A-1-x", "--kind", "code",
             "--command", "/dev-workflows:implement")
    check((r.returncode, r.stdout, r.stderr) == (0, "", ""), "record prints nothing")
    good = op.read_all()[0]
    check(len(good) == 1 and "TOKEN" not in _record_texts(), "no credential is recorded")
    got = {k: v for k, v in good[0].items() if k not in ("path", "at")} if good else {}
    check(got == {"repo_path": os.path.realpath(token), "host": "github.com", "slug": "acme/api",
                  "branch": "feat/A-1-x", "pr": None, "url": None, "kind": "code",
                  "command": "/dev-workflows:implement", "key": None, "specs": None, "head": None},
          "record takes the checkout's top level and origin's name")
    r = _cli(tmp, "record", "--repo", ".", "--branch", "feat/A-1-x", "--kind", "code",
             "--command", "/dev-workflows:fix", "--pr", "7",
             "--url", "https://user:TOKEN@github.com/acme/api/pull/7", "--key", "A-1",
             cwd=token)
    good = op.read_all()[0]
    check(r.returncode == 0 and len(good) == 1
          and (good[0]["pr"], good[0]["url"], good[0]["key"], good[0]["repo_path"])
          == (7, "https://github.com/acme/api/pull/7", "A-1", os.path.realpath(token)),
          "record takes pr, url and key, and replaces the earlier record")
    r = _cli(tmp, "record", "--repo", token, "--branch", "b2", "--kind", "docs", "--command", "/a:c",
             "--pr", "", "--url", "", "--key", "")
    check(r.returncode == 0 and [(x["pr"], x["url"], x["key"]) for x in op.read_all()[0]
                                 if x["branch"] == "b2"] == [(None, None, None)], "an empty value is no value")
    specs, plain = _repo(tmp, "specs", "https://user:TOKEN@github.com/acme/specs.git"), os.path.join(tmp, "plain")
    os.makedirs(plain)
    bare, local = _repo(tmp, "bare"), _repo(tmp, "local", plain)
    _git(tmp, local, "commit", "-q", "--allow-empty", "-m", "x")
    _git(tmp, local, "worktree", "add", "-q", os.path.join(tmp, "beside"))
    os.makedirs(os.path.join(specs, "sub"))
    for name, path, want in (("$SPECS_PATH's origin", specs, "github.com/acme/specs"),
                             ("none for a folder inside a repository", os.path.join(specs, "sub"), None),
                             ("none for a folder in no repository", plain, None),
                             ("none for a folder that is not there", os.path.join(tmp, "gone"), None),
                             ("its own path where it has no origin", bare, bare),
                             ("its own path where its origin is a path", local, local),
                             ("the same from another worktree of it", os.path.join(tmp, "beside"), local),
                             ("none where it is empty", "", None)):
        _no_records()
        r = _cli(tmp, "record", "--repo", token, "--branch", "b2", "--kind", "code", "--command", "/a:c", SPECS_PATH=path)
        got = [x["specs"] for x in op.read_all()[0]]
        check((r.returncode, r.stderr, got) == (0, "", [want]) and "TOKEN" not in _record_texts(),
              "the specs repository recorded: " + name)
    _tools(tmp)
    api = _clone(tmp, "pushed")
    _branch(tmp, api, "feat/x")
    ours, theirs = "refs/heads/feat/x", "refs/remotes/origin/feat/x"
    first = _out(tmp, api, "rev-parse", theirs)
    _git(tmp, api, "checkout", "-q", "feat/x")
    _commit(tmp, api, "second")
    second = _out(tmp, api, "rev-parse", ours)
    for name, refs, want in (("the commit both refs stand on", {ours: first, theirs: first}, first),
                             ("the local branch's, where origin's ref did not move, as in a clone of one branch",
                              {ours: second, theirs: first}, second),
                             ("the local branch's, where origin's ref is not here", {ours: second}, second),
                             ("origin's, where an earlier push went further", {ours: first, theirs: second}, second),
                             ("origin's, where the local branch is gone", {theirs: second}, second),
                             ("none, where neither is here", {}, None)):
        _no_records()
        _git(tmp, api, "checkout", "-q", "main")
        for ref in (ours, theirs):
            _git(tmp, api, "update-ref", *((ref, refs[ref]) if ref in refs else ("-d", ref)))
        r = _cli(tmp, "record", "--repo", api, "--branch", "feat/x", "--kind", "code", "--command", "/a:c")
        check((r.returncode, r.stderr, [x["head"] for x in op.read_all()[0]]) == (0, "", [want]),
              "the commit recorded: " + name)
    _no_records()
    r = _json(tmp, "check", patch="""
real = m._sg().sb.is_ancestor
def fails(*args):
    raise m._sg().NotRun("git stopped")
m._sg().sb.is_ancestor = fails
args = m.argparse.Namespace(repo=%r, branch="main", kind="code", command="/a:c", pr=None, url=None, key=None)
if m.cmd_record(args):
    raise SystemExit("not recorded")
m._sg().sb.is_ancestor = real
""" % api)
    check([x["head"] for x in op.read_all()[0]] == [None],
          "a commit that cannot be told is null, and the record stands")
    before = _record_texts()
    refused = {"no origin, no record": (_repo(tmp, "lonely"), "x", []),
               "no repository, no record": (plain, "x", []),
               "an unsafe branch is not recorded": (token, "--upload-pack=x", []),
               "a pr that is no number is not recorded": (token, "b3", ["--pr", "seven"])}
    for name, (repo, branch, more) in refused.items():
        r = _cli(tmp, "record", "--repo", repo, "--branch=" + branch, "--kind", "code", "--command", "/a:c", *more)
        check(r.returncode == 2 and r.stdout == "" and r.stderr.count("\n") == 1
              and r.stderr.startswith("after-merge: the pull request was not recorded (")
              and r.stderr.endswith(")\n") and "Traceback" not in r.stderr, name)
    check(_record_texts() == before, "a refused record writes nothing")


def group_skill(tmp):
    """The skill opened-pr: its one Bash call, run as it is written, in each shell that is here."""
    op, root = _op(), os.path.dirname(HERE)
    with open(os.path.join(root, "skills", "opened-pr", "SKILL.md"), encoding="utf-8") as fh:
        text = fh.read()
    block = re.search(r"^```bash\n(.*?)^```", text, re.M | re.S).group(1)
    repo = _repo(tmp, "it's $(touch pwned)", "git@github.com:acme/api.git")
    specs = _repo(tmp, "its' $(touch pwned)", "git@github.com:acme/specs.git")
    check("`SPECS_PATH='<path>' ` directly after `err=$(`" in text, "the skill says where that goes")
    flags = "--repo '%s' --branch 'feat/x' --kind code --command '/dev-workflows:fix'" % repo.replace("'", "'\\''")
    warned = "\u26a0 the pull request was not recorded for /workflows-core:after-merge (%s)\n"
    check(text.count(warned.partition("%s")[0]) == 4, "each line it prints opens in the same words")

    def run(shell, given, script=block):
        r = subprocess.run([shell, "-c", script.replace("<flags>", given)], capture_output=True, text=True, cwd=tmp,
                           env=dict(_env(tmp), CLAUDE_PLUGIN_ROOT=root), timeout=60)
        return r.returncode, r.stdout, r.stderr

    for shell in [name for name in ("bash", "zsh") if shutil.which(name)]:
        _no_records()
        got = run(shell, flags + " --pr 7 --url 'https://github.com/acme/api/pull/7' --key 'A-1'")
        good = op.read_all()[0]
        check(got == (0, "", "") and [(r["repo_path"], r["branch"], r["pr"], r["key"]) for r in good]
              == [(os.path.realpath(repo), "feat/x", 7, "A-1")] and "pwned" not in _files(tmp),
              shell + ": a record made prints nothing, and no value runs")
        _no_records()
        own = "SPECS_PATH='%s' " % specs.replace("'", "'\\''")
        got = run(shell, flags, block.replace("err=$(", "err=$(" + own))
        check((got, [r["specs"] for r in op.read_all()[0]]) == ((0, "", ""), ["github.com/acme/specs"]),
              shell + ": a specs repository that is not the environment's is given where the skill says")
        check(run(shell, flags.replace("feat/x", "+x")) == (0, warned % "branch is not a safe branch name", ""),
              shell + ": the script's reason is the line's")
        check(run(shell, flags + " --nope 'x'") == (0, warned % "the script exited 2", ""),
              shell + ": its usage text is never printed")
        check(run(shell, flags, block.replace("after-merge.py", "gone.py"))[:2] == (0, warned % "the script exited 2"),
              shell + ": nor is another program's")


# The fake gh answers from $HOME/gh.json: {"prs": [a pull request with its "head" branch], "fail": bool, "raw": text,
# "hang": the -R value it never answers for, "refuse": whether pr create fails}. It opens pull request 77.
FAKE_GH = """
import json, os, sys, time
home, a = os.environ["HOME"], sys.argv[1:]
with open(os.path.join(home, "gh.log"), "a") as fh:
    fh.write(json.dumps([a, os.environ.get("GH_PROMPT_DISABLED"), os.environ.get("GH_HOST")]) + "\\n")
with open(os.path.join(home, "gh.json")) as fh:
    say = json.load(fh)
if say.get("hang") == a[a.index("-R") + 1]:
    time.sleep(60)
if say.get("fail") in (True, a[1]):
    sys.exit("not logged in")
if "raw" in say:
    print(say["raw"])
    sys.exit()
if a[:2] == ["pr", "create"]:
    if say.get("refuse"):
        sys.exit("no access to https://user:TOKEN@github.com/acme/specs")
    print("https://github.com/%s/pull/77" % a[a.index("-R") + 1])
    sys.exit()
fields = a[a.index("--json") + 1].split(",")
prs = say["prs"]
if a[:2] == ["pr", "view"]:
    prs = [p for p in prs if str(p["number"]) == a[2]]
    if not prs:
        sys.exit("no such pull request")
else:
    prs = [p for p in prs if "--head" not in a or p["head"] == a[a.index("--head") + 1]]
    prs = [p for p in prs if a[a.index("--state") + 1] in ("all", p["state"].lower())]
got = [{f: p["head" if f == "headRefName" else f] for f in fields} for p in prs]
print(json.dumps(got[0] if a[:2] == ["pr", "view"] else got))
"""
# GitLab's own client, by what $HOME/glab.json holds: the requests of any project, in GitLab's own fields, or how it fails.
FAKE_GLAB = """
import json, os, sys, time, urllib.parse
home, a = os.environ["HOME"], sys.argv[1:]
with open(os.path.join(home, "glab.log"), "a") as fh:
    fh.write(" ".join(a) + "\\n")
with open(os.path.join(home, "glab.json")) as fh:
    say = json.load(fh)
if say.get("hang"):
    time.sleep(60)
path, _, query = a[-1].partition("?")
query = dict(urllib.parse.parse_qsl(query))
if say.get("fail") == True or say.get("fail") == ("list" if query else "one"):
    sys.exit("glab: 401 Unauthorized (HTTP 401) for https://user:TOKEN@git.example.com")
if "raw" in say:
    print(say["raw"])
    sys.exit()
mrs = sorted(say["mrs"], key=lambda x: -x["iid"])
if query:
    mrs = [x for x in mrs if query["state"] in ("all", x["state"]) and query.get("source_branch", x["source_branch"]) == x["source_branch"]]
    print(json.dumps(mrs[:int(query["per_page"])]))
else:
    mrs = [x for x in mrs if str(x["iid"]) == path.rsplit("/", 1)[1]]
    print(json.dumps(mrs[0] if mrs else {"message": "404 Not found"}))
    sys.exit(0 if mrs else "glab: 404 Not found (HTTP 404)")
"""
# The fake ssh serves $HOME/remote/<path> as git@<any host>:<path>, and greets as a GitLab on git.example.com;
# $HOME/ssh-down makes it fail.
FAKE_SSH = """#!/bin/sh
case " $* " in
  *" -G "*) exit 1 ;;
  *" -T "*) echo x >> "$HOME/greet.log"; case "$*" in *git.example.com*) echo "Welcome to GitLab, @ann!" ;; esac; exit 1 ;;
esac
echo x >> "$HOME/ssh.log"
[ ! -e "$HOME/ssh-down" ] || { echo "https://user:TOKEN@github.com is down" >&2; exit 1; }
for last; do :; done
cd "$HOME/remote" && eval "exec git ${last#git-}"
"""
OID = "a" * 40
URL = "https://github.com/acme/%s/pull/%d"


def _write(path, text, mode=0o644):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.chmod(path, mode)


def _tools(tmp):
    _write(os.path.join(tmp, "bin", "gh.py"), FAKE_GH)
    _write(os.path.join(tmp, "bin", "gh"), "#!/bin/sh\nexec '%s' \"$HOME/bin/gh.py\" \"$@\"\n" % sys.executable, 0o755)
    _write(os.path.join(tmp, "bin", "fake-ssh"), FAKE_SSH, 0o755)
    _write(os.path.join(tmp, "bin", "glab.py"), FAKE_GLAB)
    _write(os.path.join(tmp, "bin", "glab"), "#!/bin/sh\nexec '%s' \"$HOME/bin/glab.py\" \"$@\"\n" % sys.executable, 0o755)
    _gh_says(tmp)
    _glab_says(tmp, fail=True)


def _gh_says(tmp, *prs, **say):
    _write(os.path.join(tmp, "gh.json"), json.dumps(dict(say, prs=prs)))


def _glab_says(tmp, *mrs, **say):
    _write(os.path.join(tmp, "glab.json"), json.dumps(dict(say, mrs=mrs)))


def _mr(n, branch, state="merged", **fields):
    """Request <n> of <branch> as glab prints it, by default merged with a merge commit, after _rec's time."""
    ended = "2026-12-22T12:00:00.123Z"
    return dict({"iid": n, "id": 9000 + n, "source_branch": branch, "target_branch": "main", "state": state, "draft": False,
                 "source_project_id": 4, "target_project_id": 4, "sha": OID, "squash_commit_sha": None,
                 "merge_commit_sha": "b" * 40 if state == "merged" else None,
                 "merged_at": ended if state == "merged" else None, "closed_at": ended if state == "closed" else None,
                 "web_url": "https://user:TOKEN@evil.example/-/merge_requests/%d" % n}, **fields)


def _pr(n, branch, state="MERGED", base="main", repo="api", **fields):
    return dict({"number": n, "head": branch, "state": state, "baseRefName": base, "headRefOid": OID,
                 "isCrossRepository": False, "isDraft": False, "url": URL % (repo, n),
                 "closedAt": None if state == "OPEN" else "2026-12-22T12:00:00Z",  # after _rec's at
                 "mergeCommit": {"oid": "b" * 40} if state == "MERGED" else None}, **fields)


def _commit(tmp, repo, name, text="x\n"):
    _write(os.path.join(repo, name), text)
    _git(tmp, repo, "add", "-A")
    _git(tmp, repo, "commit", "-qm", "add " + name)


def _clone(tmp, name):
    """A checkout of github.com's acme/<name>, which the fake ssh serves, on main with one commit pushed."""
    _git(tmp, tmp, "init", "-q", "--bare", "-b", "main", os.path.join(tmp, "remote", "acme", name + ".git"))
    repo = _repo(tmp, name, "git@github.com:acme/%s.git" % name)
    _git(tmp, repo, "checkout", "-qb", "main")
    _commit(tmp, repo, "README")
    _git(tmp, repo, "push", "-q", "origin", "main")
    _git(tmp, repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
    return repo


def _on_gitlab(tmp, name):
    """_clone's checkout with its origin on a GitLab, whose side of a push is forge.py's own stand-in: a push that asks
    for a merge request opens one, and its commit stays at refs/merge-requests/<n>/head."""
    repo, bare = _clone(tmp, name), os.path.join(tmp, "remote", "acme", name + ".git")
    _git(tmp, repo, "remote", "set-url", "origin", "git@git.example.com:acme/%s.git" % name)
    _write(os.path.join(bare, "hooks", "post-receive"), _fo().HOOK.replace("/acme/shop/", "/acme/%s/" % name), 0o755)
    _git(tmp, bare, "config", "receive.advertisePushOptions", "true")
    return repo, bare


def _branch(tmp, repo, name, merged=False):
    """<name>, one commit on main and pushed; with <merged>, squash-merged into main, which is pushed too."""
    _git(tmp, repo, "checkout", "-qb", name, "main")
    _commit(tmp, repo, name.replace("/", "-"))
    _git(tmp, repo, "push", "-q", "origin", name)
    _git(tmp, repo, "checkout", "-q", "main")
    if merged:
        _git(tmp, repo, "merge", "-q", "--squash", name)
        _git(tmp, repo, "commit", "-qm", "squash " + name)
        _git(tmp, repo, "push", "-q", "origin", "main")


# The script in a child of its own with one name of its replaced first: argv holds the script, python code that reads it
# as m, and the arguments.
PATCHED = """
import importlib.util, sys
spec = importlib.util.spec_from_file_location("after_merge", sys.argv[1])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
exec(sys.argv[2])
sys.exit(m.main(sys.argv[3:]))
"""


def _json(tmp, *args, patch=None, **kw):
    if patch:
        r = subprocess.run([sys.executable, "-c", PATCHED, os.path.join(HERE, "after-merge.py"), patch, *args],
                           capture_output=True, text=True, env=_env(tmp), timeout=50)
        _hold(r.stdout)
    else:
        r = _cli(tmp, *args, **kw)
    if r.returncode != 0:
        raise AssertionError("%s exited %d: %s" % (args[:1], r.returncode, r.stderr[-1500:]))
    return json.loads(r.stdout)


def _check(tmp, *args, **kw):
    """The plan check made, and the questions it printed beside it, as asks."""
    said = _json(tmp, "check", *args, **kw)
    with open(said["plan"], encoding="utf-8") as fh:
        plan = json.load(fh)
    os.unlink(said["plan"])
    return dict(plan, asks=said["asks"])


def _call(tmp, code, patch=""):
    """What the expression <code> gives in a child, m being this script and sg specs-git.py."""
    return _json(tmp, patch="import json, os\nsg = m._sg()\n%s\nprint(json.dumps(%s))\nraise SystemExit(0)" % (
        patch, code))


def _lines(tmp, name):
    path = os.path.join(tmp, name)
    if not os.path.exists(path):
        return []
    with open(path) as fh:
        return fh.read().splitlines()


def _develop(tmp, name):
    """_clone's checkout with develop origin's default, main left beside it, and origin/HEAD unset, as it stays."""
    repo, bare = _clone(tmp, name), os.path.join(tmp, "remote", "acme", name + ".git")
    _git(tmp, repo, "config", "remote.origin.followRemoteHEAD", "never")  # git 2.48 and later: a fetch sets it
    _git(tmp, repo, "remote", "set-head", "origin", "-d")
    _git(tmp, repo, "checkout", "-qb", "develop")
    _git(tmp, repo, "push", "-q", "origin", "develop")
    _git(tmp, bare, "symbolic-ref", "HEAD", "refs/heads/develop")
    return repo


def _no_records():
    shutil.rmtree(_op().folder(), ignore_errors=True)


def group_check(tmp):
    """after-merge.py check: a recorded pull request's state."""
    _tools(tmp)
    op, api, branch = _op(), _clone(tmp, "api"), "feat/A-1-x"
    _branch(tmp, api, branch)
    path = op.write(_rec(repo_path=api, pr=None, url=None))

    def state(*prs, **say):
        _gh_says(tmp, *prs, **say)
        got = _check(tmp)["items"]
        return (got[0]["state"], got[0]["evidence"]) if len(got) == 1 else got

    check(state(_pr(3, branch)) == ("merged", "host"), "merged into the default branch")
    item = _check(tmp)["items"][0]
    check(item == dict(_rec(repo_path=api, pr=3, url=URL % ("api", 3)), path=path, state="merged", evidence="host",
                       merged_head=OID, later=0, merged_into="main", default="main", default_ref="origin/main",
                       above=False, offline=False, host_answer="answered", merge_commit="b" * 40, on_origin=True,
                       merged_at="2026-12-22T12:00:00Z", draft=False, loose=False, dropped=False, replaced=False, lacks=None,
                       gitlab=False, folder=None, unit_folder=None),
          "an item holds the whole record, the pull request found and its state")
    check(state(_pr(3, branch, base="design/x")) == ("merged-elsewhere", "host")
          and [_check(tmp)["items"][0][f] for f in ("merged_into", "merge_commit")] == ["design/x", None],
          "merged into another branch, which is named")
    check(state(_pr(3, branch, mergeCommit=None)) == ("merged", "host")
          and _check(tmp)["items"][0]["merge_commit"] is None, "a merge commit the host does not name is null")
    check(state(_pr(3, branch, "OPEN")) == ("open", "host") and state(_pr(3, branch, "CLOSED")) == ("closed", "host")
          and _check(tmp)["items"][0]["merged_head"] is None, "open and closed")
    _same([(state(_pr(3, branch, was, isDraft=True))[0], _check(tmp)["items"][0]["draft"]) for was in ("OPEN", "MERGED")],
          [("open", True), ("merged", False)], "an open one that is a draft is told from one that is ready")
    check(state() == ("none", "host"), "no pull request found")
    check(state(_pr(9, branch), _pr(4, branch, "OPEN")) == ("open", "host"), "an open pull request comes first")
    check(state(_pr(4, branch, "CLOSED"), _pr(9, branch)) == ("merged", "host"), "else the highest number does")
    log = json.loads(_lines(tmp, "gh.log")[-1])
    check(log == [["pr", "list", "-R", "acme/api", "--head", branch, "--state", "all", "--limit", "100", "--json",
                   "number,state,url,headRefOid,baseRefName,isCrossRepository,isDraft,mergeCommit,closedAt"],
                  "1", "github.com"],
          "gh is asked by head branch, without a prompt, on origin's host")
    check(state(fail=True) == ("none", "git"), "git not showing it merged claims nothing")
    for name, kw in (("a head that is no commit", {"headRefOid": "--force"}),
                     ("a number that is text", {"number": "3"}),
                     ("a base that is no text", {"baseRefName": None}),
                     ("a fork mark that is no boolean", {"isCrossRepository": "no"}),
                     ("a draft mark that is none", {"isDraft": None}),
                     ("an unknown state", {"state": "DONE"}),
                     ("a merged one that never closed", {"closedAt": None}),
                     ("a closing time that is none", {"closedAt": "yesterday"}),
                     ("a merge commit that is none", {"mergeCommit": {"oid": "-x"}}),
                     ("a url that holds a credential", {"url": "https://u:TOKEN@github.com/acme/api/pull/3"}),
                     ("a url on another host", {"url": "https://evil.example/acme/api/pull/3"})):
        check(state(_pr(3, branch, **kw)) == ("none", "git")
              and _check(tmp)["items"][0].get("host_answer") == "malformed", name + " is no answer")
    check(state(raw="[") == state(raw="{}") == state(raw="[" * 60000) == ("none", "git"), "nor is unreadable text")
    check(state(_pr(3, branch, base="rel(1)")) == ("none", "git")
          and _check(tmp)["items"][0].get("host_answer") == "unsafe-base",
          "a base outside the safe class has its own reason")
    check(state(_pr(3, branch, "CLOSED", base="rel(1)"), _pr(4, branch)) == ("merged", "host"),
          "and spoils no other pull request's answer")
    check(state(_pr(3, branch), _pr(8, branch, "OPEN", isCrossRepository=True)) == ("merged", "host"),
          "a fork's pull request from a branch of the same name is not ours")
    check(state(_pr(8, branch, isCrossRepository=True)) == ("none", "host"), "nor is it where it is the only one")
    forks = [_pr(n, branch, "OPEN", isCrossRepository=True) for n in range(100, 200)]
    for name, prs, want in (("99 of forks are all there are", forks[1:], ("none", "host", "answered")),
                            ("100 can hide one of ours", forks, ("none", "git", "cut")),
                            ("a closed one of ours too", forks[1:] + [_pr(3, branch, "CLOSED")], ("none", "git", "cut")),
                            ("a merged one says what it says", forks[1:] + [_pr(3, branch)], ("merged", "host", "answered"))):
        _gh_says(tmp, *prs)
        item = _check(tmp)["items"][0]
        _same(tuple(item[f] for f in ("state", "evidence", "host_answer")), want, "a list as long as it may be: " + name)

    op.write(_rec(repo_path=api, pr=7))
    check(state(_pr(7, "renamed"), _pr(9, branch, "OPEN")) == ("merged", "host")
          and json.loads(_lines(tmp, "gh.log")[-1])[0][:5] == ["pr", "view", "7", "-R", "acme/api"],
          "a recorded number is asked by number")
    check(state(raw=json.dumps(_pr(8, branch))) == ("none", "git"), "another pull request's answer is no answer")
    check(state(_pr(7, branch, isCrossRepository=True)) == ("none", "host"), "a fork's by number is not ours either")

    _git(tmp, api, "tag", "origin/main", branch)
    check(state(fail=True) == ("none", "git"), "a tag of the default ref's name shows nothing merged")
    _git(tmp, api, "tag", "-d", "origin/main")
    _git(tmp, api, "merge", "-q", "--squash", branch)
    _git(tmp, api, "commit", "-qm", "squash")
    _git(tmp, api, "push", "-q", "origin", "main")
    check(state(fail=True) == ("merged", "git"), "gh cannot answer: git's tests do")
    item = _check(tmp)["items"][0]
    check([item[f] for f in ("merged_head", "merged_into", "pr", "host_answer")] == [None, "main", 7, "no-answer"],
          "git's evidence names no merged head")
    _git(tmp, api, "branch", "-qD", branch)
    check(state(fail=True) == ("merged", "git"), "without the local branch git's tests read origin's")
    _write(os.path.join(tmp, "ssh-down"), "")
    got = _check(tmp)
    item = got["items"][0]
    check((item["state"], item["offline"]) == ("merged", True) and "TOKEN" not in json.dumps(got),
          "a fetch that fails leaves the refs held, and is said")
    os.unlink(os.path.join(tmp, "ssh-down"))
    _git(tmp, os.path.join(tmp, "remote", "acme", "api.git"), "branch", "-D", branch)
    check(state(fail=True) == ("none", "git"), "with neither ref git claims nothing")
    check(state(_pr(7, branch)) == ("merged", "host"), "and the hosting service is asked all the same")


def group_check_trouble(tmp):
    """after-merge.py check: a default branch nobody named, a gh that hangs, a fetch that cannot start."""
    _tools(tmp)
    op, dev = _op(), _develop(tmp, "dev")
    _git(tmp, dev, "checkout", "-qb", "feat/a")
    _commit(tmp, dev, "a")
    _git(tmp, dev, "checkout", "-qb", "feat/b")
    _commit(tmp, dev, "b")
    _git(tmp, dev, "push", "-q", "origin", "feat/a", "feat/b")
    op.write(_rec(repo_path=dev, slug="acme/dev", branch="feat/a", pr=None))
    deaf = """
real = m._sg()._run_capped
m._sg()._run_capped = lambda seconds, argv, env: real(seconds, ["false"] if "ls-remote" in argv else argv, env)
"""

    def of(base, patch=None, **say):
        """(the state, the default) of feat/a's item, its pull request merged into <base>; else the skip reasons."""
        _gh_says(tmp, _pr(1, "feat/a", base=base, repo="dev"), **say)
        got = _check(tmp, patch=patch)
        return [(i["state"], i["default"]) for i in got["items"]] or [x["fix"] for x in got["skipped"]]

    check(of("main") == [("merged-elsewhere", "develop")], "a main left beside the real default is not the default")
    check(of("develop") == [("merged", "develop")], "origin is asked which its default is")
    check(of("feat/b") == [("merged-elsewhere", "develop")], "HEAD's branch is never taken for the default")
    for name, say in (("gh's", {}), ("git's", {"fail": True})):
        got = [of(base, deaf, **say) for base in ("main", "develop", "feat/b")]
        check(all(x == [NO_DEFAULT.format(dev)] for x in got),
              "where origin does not say, the record is skipped, on %s word" % name)
    _git(tmp, dev, "remote", "set-head", "origin", "-a")
    check(of("main", deaf) == [("merged-elsewhere", "develop")],
          "origin/HEAD answers with no call, as the remedy sets it")

    _no_records()
    api, web = _clone(tmp, "api"), _clone(tmp, "web")

    def three():
        for branch in ("feat/one", "feat/two"):
            op.write(_rec(repo_path=api, branch=branch, pr=None))
        op.write(_rec(repo_path=web, slug="acme/web", branch="feat/three", pr=None))

    three()
    _gh_says(tmp, _pr(3, "feat/three", repo="web"), hang="acme/api")
    before = len(_lines(tmp, "gh.log"))
    got = {i["branch"]: (i["state"], i["evidence"], i.get("host_answer"))
           for i in _check(tmp, patch="m.GH_CAP = 1")["items"]}
    check(got == {"feat/one": ("none", "git", "capped"), "feat/two": ("none", "git", "capped"),
                  "feat/three": ("merged", "host", "answered")}, "a gh that hangs ends at its cap, and git answers")
    check(len(_lines(tmp, "gh.log")) == before + 2, "a repository whose call was capped is not asked again")
    specs = _clone(tmp, "specs")
    for name in ("one", "two", "three"):
        _git(tmp, specs, "branch", "design/A-1-" + name)
    _gh_says(tmp, hang="acme/specs")
    before = len(_lines(tmp, "gh.log"))
    _no_records()
    got = _check(tmp, "--specs", specs, "--cwd", tmp, patch="m.GH_CAP = 1")
    check((got["items"], len(got["skipped"]), len(_lines(tmp, "gh.log"))) == ([], 3, before + 1),
          "nor is it where the capped call's own branch was skipped")

    three()
    _gh_says(tmp, _pr(3, "feat/three", repo="web"))
    try:
        got = {i["branch"]: i["offline"] for i in _check(tmp, patch="""
real = m._sg()._run_capped
def run(seconds, argv, env):
    if argv[2].endswith("api"):
        raise OSError("no more processes")
    return real(seconds, argv, env)
m._sg()._run_capped = run
""")["items"]}
    except AssertionError as e:
        got = str(e)
    check(got == {"feat/one": True, "feat/two": True, "feat/three": False},
          "a call to origin that cannot start stops nothing")
    # Repositories are looked at side by side, and one's write drops what session-branch.py keeps of every one.
    try:
        got = len(_check(tmp, patch="""
class Emptied(dict):
    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        self.clear()
sb = m._sg().sb
sb._INERT, sb._PARTIAL = Emptied(), Emptied()
""")["items"])
    except AssertionError as e:
        got = str(e)
    _same(got, 3, "what another repository's thread drops in between is no trouble")


def group_check_default(tmp):
    """after-merge.py check: which branch is the default one, where origin/HEAD does not say it or says what cannot be."""
    _tools(tmp)
    op, specs, api = _op(), _clone(tmp, "specs"), _clone(tmp, "api")
    bare, prd, design = os.path.join(tmp, "remote", "acme", "specs.git"), "prd/PRD-12-x", "design/PRD-12-3-y"
    for branch in (prd, design):
        _branch(tmp, specs, branch)
    sets = "%s fetch --refmap= --no-prune origin '+refs/heads/*:refs/remotes/origin/*' && %s remote set-head origin -a"
    deaf = """
real = m._sg()._run_capped
m._sg()._run_capped = lambda seconds, argv, env: real(seconds, ["false"] if "ls-remote" in argv else argv, env)
"""

    def clone(name, *how):
        path = os.path.join(tmp, name)
        _git(tmp, tmp, "clone", "-q", *how, "git@github.com:acme/specs.git", path)
        _no_records()
        op.write(_rec(repo_path=path, slug="acme/specs", branch=design, kind="specs", key="PRD-12-3", pr=None))
        return path

    def of(path, base, patch=None):
        """(the state, the default) of the design's item, its pull request merged into <base>, else why there is none and what to
        do; and what Next: says."""
        _gh_says(tmp, _pr(4, design, base=base, repo="specs"))
        got = _check(tmp, "--specs", path, patch=patch) if patch else _check(tmp, SPECS_PATH=path)
        return [(i["state"], i["default"]) for i in got["items"]] or list(dict.fromkeys(
            (x["reason"].partition(": ")[2], x.get("fix")) for x in got["skipped"])), _ar().report(got)[-1]

    # A clone of one branch holds neither origin/HEAD nor the default branch.
    one = ("--depth", "1", "--branch", prd)
    _same(of(clone("one", *one), "main")[0], [("merged", "main")], "a clone of a handoff's branch alone is told by origin which "
          "its default is, and does not take that branch")
    path = clone("mute", *one)
    git = "git -C " + path
    said, after = of(path, "main", deaf)
    fix = "run " + sets % (git, git) + ", or, where origin names none, end that with the branch's own name in place of -a"
    _same(said, [("its default branch cannot be told", fix)], "where origin does not answer, the command that sets it")
    _same(after, "Next: %s, then run /workflows-core:after-merge again" % fix, "which is the next step")
    line = (said[0][1] or "").partition("run ")[2].partition(", or,")[0]
    r = subprocess.run(["sh", "-c", line], env=_env(tmp), capture_output=True, text=True)
    _same((r.returncode, _out(tmp, path, "symbolic-ref", "-q", "refs/remotes/origin/HEAD")), (0, "refs/remotes/origin/main"), "and "
          "which works in that clone: " + r.stderr)
    _same(of(path, "main", deaf)[0], [("merged", "main")], "after which nobody has to be asked")

    # A host makes the first branch that is pushed into an empty repository the default one, a handoff's too. Where main stands
    # beside it, the run works from main, as specs-git.py's does.
    _git(tmp, bare, "symbolic-ref", "HEAD", "refs/heads/" + prd)
    path = clone("beside")
    _same(of(path, "main")[0], [("merged", "main")], "main stands in for a default branch of a handoff's name")
    _same(of(path, prd), ([("merged-elsewhere", "main")], "Next: bring %s into main, then run /workflows-core:after-merge again" % prd),
          "and what merges into that one has not landed")
    _same(of(path, "main", deaf)[0], [("merged", "main")], "also where origin does not answer")
    _same([(i["state"], i["default"]) for i in _check(tmp)["items"]], [("merged", "main")],
          "and where its record alone says that this is the specs repository")
    _git(tmp, path, "checkout", "-q", design)

    def settle(base):
        """What the report says of the repository and of the design, and where the checkout stands after."""
        _gh_says(tmp, _pr(4, design, base=base, repo="specs", headRefOid=_out(tmp, path, "rev-parse", "origin/" + design)))
        plan = _json(tmp, "check", SPECS_PATH=path)["plan"]
        got = _json(tmp, "settle", "--plan", plan, SPECS_PATH=path)["report"]
        os.unlink(plan)
        return got[2], got[3].partition(" \u2014 ")[0], _out(tmp, path, "branch", "--show-current"), bool(
            _out(tmp, path, "for-each-ref", "refs/heads/" + design))

    _same(settle(prd), ("specs  ~/beside", "  #4  merged into %s, but its work is not on main yet" % prd, design, True), "so nothing is "
          "moved or deleted for it")
    done = lambda name: ("specs  ~/%s \u2014 on main, up to date" % name, "  #4  merged", "main", False)
    _same(settle("main"), done("beside"), "and what merged into main is cleaned up")

    # With neither main nor master there.
    main = _out(tmp, bare, "rev-parse", "main")
    _git(tmp, bare, "update-ref", "-d", "refs/heads/main")
    path = clone("first")
    why, way = "origin's default branch is %s, a name that only a handoff's branch should have, so nothing on it counts as merged" % prd, \
        "give origin another default branch where it is hosted, such as main, pushed first where origin has none"
    _same(of(path, prd), ([(why, way)], "Next: %s, then run /workflows-core:after-merge again" % way), "without one no default branch "
          "is known, whatever origin says")
    _same(of(path, prd, deaf)[0], [("its default branch cannot be told", fix.replace("mute", "first"))], "nor is what origin/HEAD "
          "said once, where origin does not answer")
    _same(_call(tmp, "[m._default_name(sg, %r, said, dict.fromkeys(heads), True) for said, heads in ((%r, [%r, 'master', 'main']), (%r, "
                "['master']), (%r, ['x']), (None, ['main', 'master']))]" % (path, prd, prd, prd, prd)), ["main", "master", None, None],
          "main stands in, or else master, and neither where no name was given")
    _no_records()
    _branch(tmp, api, FEAT)
    op.write(_rec(repo_path=api, branch=FEAT, pr=None, key="PRD-12-3"))
    _gh_says(tmp, _pr(3, FEAT))
    asked = _check(tmp, SPECS_PATH=path)["asks"]
    _same([(a["ask"], a["text"].split(" \u2014 ")[-1], a["stop"][-1]) for a in asked], [("unseen", "the specs repository: " + why, "Next: "
          "%s, then run /workflows-core:after-merge again \u2014 nothing was changed" % way)], "and of code that merged, its checks are "
          "not looked for there")
    got = _check(tmp, SPECS_PATH=_repo(tmp, "alone"))["specs"]
    _same((got["default"], got["why"], got["fix"]), (None, None, None), "one with no origin and no commit is asked for none")

    # Put right on the host: the clone goes on naming the old one, which stands on origin still.
    _git(tmp, bare, "update-ref", "refs/heads/main", main)
    _git(tmp, bare, "symbolic-ref", "HEAD", "refs/heads/main")
    _no_records()
    op.write(_rec(repo_path=path, slug="acme/specs", branch=design, kind="specs", key="PRD-12-3", pr=None))
    _git(tmp, path, "checkout", "-q", design)
    _same(settle("main"), done("first"), "once the host is put right, the clean-up goes by origin's word")

    # In a code repository such a name is anybody's.
    _git(tmp, api, "push", "-q", "origin", "main:refs/heads/design/v2")
    _git(tmp, os.path.join(tmp, "remote", "acme", "api.git"), "symbolic-ref", "HEAD", "refs/heads/design/v2")
    _git(tmp, api, "fetch", "-q", "origin")
    _git(tmp, api, "remote", "set-head", "origin", "design/v2")
    _no_records()
    op.write(_rec(repo_path=api, branch=FEAT, pr=None, key=None))
    _gh_says(tmp, _pr(3, FEAT, base="design/v2"))
    _same([(i["state"], i["default"]) for i in _check(tmp)["items"]], [("merged", "design/v2")], "a code repository's default branch "
          "may have any name")
    _no_records()
    _git(tmp, api, "checkout", "-qb", "design/v2", "origin/design/v2")
    got = _check(tmp, "--cwd", tmp, DOCS_PATH=api)
    _same((got["items"], got["skipped"]), ([], []), "and so may a documentation repository's, which is no candidate then")


def group_check_partial(tmp):
    """after-merge.py in a partial clone, where no read fetches: what git cannot compare is never called unmerged without a
    word, and the command that is named settles it."""
    _tools(tmp)
    whole = _clone(tmp, "api")
    bare = os.path.join(tmp, "remote", "acme", "api.git")
    for key in ("allowFilter", "allowAnySHA1InWant"):
        _git(tmp, bare, "config", "uploadpack." + key, "true")
    _gh_says(tmp, fail=True)
    for kept in ("blob:none", "tree:0"):
        part = os.path.join(tmp, "part-" + kept[:4])
        branch, other = "feat/" + kept[:4], "feat/open-" + kept[:4]
        _git(tmp, tmp, "clone", "-q", "--filter=" + kept, "git@github.com:acme/api.git", part)
        _git(tmp, part, "checkout", "-qb", branch)
        for name in ("w1", "w2"):
            _commit(tmp, part, name + kept[:4])
        _git(tmp, part, "push", "-q", "origin", branch)
        _git(tmp, whole, "fetch", "-q", "origin")
        _commit(tmp, whole, "beside-" + kept[:4], "a text that the partial clone does not have, %s\n" % kept)
        _git(tmp, whole, "merge", "-q", "--squash", "origin/" + branch)
        _git(tmp, whole, "commit", "-qm", "squash")
        _git(tmp, whole, "push", "-q", "origin", "main")
        _no_records()
        _op().write(_rec(repo_path=part, branch=branch, pr=None, url=None, head=_out(tmp, part, "rev-parse", "HEAD")))
        calls = len(_lines(tmp, "ssh.log"))
        item = _check(tmp)["items"][0]
        _same((item["state"], item["lacks"], len(_lines(tmp, "ssh.log")) - calls), ("none", "origin/main..." + branch, 2),
              "%s: origin is asked twice, no read fetches, and what is not told is said to be" % kept)
        command = [x for x in _json(tmp, "settle", "--plan", _json(tmp, "check")["plan"])["report"] if x.startswith("  git -C")]
        _same(command, ["  git -C ~/part-%s log -p --output=/dev/null origin/main...%s" % (kept[:4], branch)], "the report has "
              "the command that fetches it")
        subprocess.run(["sh", "-ec", command[0]], check=True, capture_output=True, env=_env(tmp))
        item = _check(tmp)["items"][0]
        _same((item["state"], item["evidence"], item["lacks"]), ("merged", "git", None), "which settles it")
        _git(tmp, part, "checkout", "-qb", other, "main")
        _commit(tmp, part, "o" + kept[:4])
        _git(tmp, part, "push", "-q", "origin", other)
        _no_records()
        _op().write(_rec(repo_path=part, branch=other, pr=None, url=None, head=_out(tmp, part, "rev-parse", "HEAD")))
        item = _check(tmp)["items"][0]
        _same((item["state"], item["lacks"]), ("none", None), "one that is not merged, and that git can compare, gets no such "
              "line")

    # A clean-up there, on a GitLab and where the hosting service answers. What git can compare is cleaned up as anywhere.
    lines = "".join("line %d\n" % n for n in range(9))
    for name, service in (("lab", "gitlab"), ("hub", "github")):
        whole, bare = _on_gitlab(tmp, name) if service == "gitlab" else (
            _clone(tmp, name), os.path.join(tmp, "remote", "acme", name + ".git"))
        for key in ("allowFilter", "allowAnySHA1InWant"):
            _git(tmp, bare, "config", "uploadpack." + key, "true")
        _commit(tmp, whole, "both.txt", lines)
        _git(tmp, whole, "push", "-q", "origin", "main")
        for n, more in enumerate((False, True), 1):
            part, branch = os.path.join(tmp, "%s-%d" % (name, n)), "feat/%s-%d" % (name, n)
            _git(tmp, tmp, "clone", "-q", "--filter=blob:none", _out(tmp, whole, "remote", "get-url", "origin"), part)
            _git(tmp, part, "checkout", "-qb", branch)
            for file in ("w1", "w2"):
                _commit(tmp, part, file + branch[-1])
            _git(tmp, part, "push", "-qu", *(["-o", "merge_request.create"] if service == "gitlab" else []), "origin", branch,
                 *(["HEAD:refs/pull/%d/head" % n] if service == "github" else []))
            head = _out(tmp, part, "rev-parse", "HEAD")
            _git(tmp, whole, "fetch", "-q", "origin")
            _commit(tmp, whole, "beside%d" % n, "a text that the partial clone does not have\n")
            _git(tmp, whole, "merge", "-q", "--squash", "origin/" + branch)
            _git(tmp, whole, "commit", "-qm", "squash")
            if more:  # a commit made here since, whose change main got too, beside another in the same file
                _commit(tmp, part, "both.txt", lines.replace("line 0", "line nought"))
                _commit(tmp, whole, "both.txt", lines.replace("line 0", "line nought").replace("line 8", "line eight"))
            _git(tmp, whole, "push", "-q", "origin", "main")
            _git(tmp, bare, "branch", "-D", branch)
            _no_records()
            _op().write(_rec(repo_path=part, branch=branch, pr=n, url=None, head=head, slug="acme/" + name,
                             host="git.example.com" if service == "gitlab" else "github.com"))
            _gh_says(tmp, _pr(n, branch, repo=name, headRefOid=head))

            def run():
                said = _json(tmp, "settle", "--plan", _json(tmp, "check")["plan"])["report"]
                return said, bool(_out(tmp, part, "branch", "--list", branch)), len(_op().read_all()[0])

            said, there, records = run()
            if not more:
                _same((there, records, [x for x in said if "partial" in x or "fatal" in x]), (False, 0, []), "%s: a branch that "
                      "git shows merged without a file it lacks is deleted" % service)
                continue
            command = "  git -C ~/%s-2 log -p --output=/dev/null origin/main...%s" % (name, branch)
            _same((there, records, [x for x in said if x.startswith("  git -C")]), (True, 1, [command]), "%s: one with a later "
                  "commit that git cannot compare there stays, its record too, and the report has the command that fetches "
                  "what it takes" % service)
            check(not any(word in " ".join(said) for word in ("fatal", "lineage.py", "not merged", "To stop hearing"))
                  and "kept %s: this clone lacks files that it takes to compare it" % branch in " ".join(said), "with no word of "
                  "git's own, and nothing said of that commit that is not known: %r" % said)
            subprocess.run(["sh", "-ec", command], check=True, capture_output=True, env=_env(tmp))
            said, there, _ = run()
            line = next(x for x in said if "kept " + branch in x)
            look = re.search(r"Look at (?:it|them): (.*?) \u2014 ", line)
            shown = look and subprocess.run(["sh", "-ec", look[1]], check=True, capture_output=True, text=True, env=_env(tmp)).stdout
            check(there and shown and "\n+" in shown, "%s: after which git shows that main holds that commit too, and the report has "
                  "it read, since git's own -d refuses the branch: %s" % (service, line))
            _git(tmp, part, "checkout", "-q", "main")
            line = next(x for x in run()[0] if "kept " + branch in x)
            check(re.search(r" \u2014 and if you need none of (it|them), delete %s here yourself" % re.escape(branch), line), "%s: "
                  "and off that branch, the delete is the user's: %s" % (service, line))

    # A treeless clone lacks the folders of each new commit: with a submodule the look before the move asks origin for them.
    lib = _repo(tmp, "lib")
    _git(tmp, lib, "checkout", "-qb", "main")
    _commit(tmp, lib, "l.txt", "one\n")
    allow = ("-c", "protocol.file.allow=always")

    def treeless(name, submodule, there=None):
        """(the item of a merged FEAT in a treeless clone, the clone), with <submodule> at p, main having <there> in its place."""
        whole, bare = _clone(tmp, name), os.path.join(tmp, "remote", "acme", name + ".git")
        for key in ("allowFilter", "allowAnySHA1InWant"):
            _git(tmp, bare, "config", "uploadpack." + key, "true")
        if submodule:
            _git(tmp, whole, *allow, "submodule", "add", "-q", lib, "p")
        _commit(tmp, whole, "deep/er/x.txt")
        _git(tmp, whole, "push", "-q", "origin", "main")
        part = os.path.join(tmp, name + "-part")
        _git(tmp, tmp, "clone", "-q", "--filter=tree:0", "git@github.com:acme/%s.git" % name, part)
        _git(tmp, part, *allow, "submodule", "update", "--init", "-q")
        _git(tmp, part, "checkout", "-qb", FEAT)
        _commit(tmp, part, "a.txt")
        head = _out(tmp, part, "rev-parse", "HEAD")
        _git(tmp, part, "push", "-q", "origin", FEAT, "HEAD:refs/pull/7/head")
        _git(tmp, whole, "fetch", "-q", "origin")
        _git(tmp, whole, "merge", "-q", "--squash", "origin/" + FEAT)
        _commit(tmp, whole, "deep/er/y.txt")
        if there:
            _git(tmp, whole, "rm", "-rqf", "p")
            _commit(tmp, whole, there)
        _git(tmp, whole, "push", "-q", "origin", "main")
        return _planning(part, head, slug="acme/" + name), part

    no_look = """
def looked(*args):
    raise AssertionError("no such look here")
m._listed = looked
"""
    no_folders = """
sg = m._sg()
capped = sg._run_capped
sg._run_capped = lambda seconds, argv, env: None if "ls-tree" in argv else capped(seconds, argv, env)
"""
    for name, submodule, there, patch, want in (
            ("plain", False, None, no_look, None),
            ("held", True, None, None, None),
            ("gone", True, "p/l.txt", None, "main has a file at p/l.txt, in the folder of the submodule p, where git can "
                                            "remove what is yours without asking"),
            ("offline", True, None, no_folders, "whether main has anything else where the submodule p stands is not told: "
                                                "this clone lacks the folders of its last commit, and origin did not give "
                                                "them")):
        item, part = treeless(name, submodule, there)
        said = []
        entry = _settle(tmp, item, patch=patch, said=said)["repos"][0]
        _same((entry["stayed"], _out(tmp, part, "branch", "--show-current"), [x for x in said if "fatal" in x or "ls-tree" in x]),
              (want, FEAT if want else "main", []), "a treeless clone, %s: %s" % (name, want or "moved, as any other"))
    check(entry["way"] == "see that origin can be reached", "and the way on where origin gave nothing: %s" % entry["way"])
    item, part = treeless("cut", False)
    said, down = [], os.path.join(tmp, "ssh-down")
    entry = _settle(tmp, item, said=said, patch="real = m._pull\ndef pull(*args):\n    open(%r, 'w').close()\n    return real("
                                                "*args)\nm._pull = pull" % down)["repos"][0]
    os.unlink(down)
    check(entry["stayed"].startswith("git refused the switch to main") and _out(tmp, part, "branch", "--show-current") == FEAT
          and not any("cannot be told" in x or "lineage.py" in x or "broke the move off" in x for x in said), "where origin goes "
          "away between, git cannot begin, and no more is said than that: %s" % said)
    _gh_says(tmp, fail=True)

    # The pointers of a specs repository's folder, brought by a commit whose trees or files the clone does not have.
    specs = _clone(tmp, "specs")
    _git(tmp, os.path.join(tmp, "remote", "acme", "specs.git"), "config", "uploadpack.allowFilter", "true")
    for kept in ("blob:none", "tree:0"):
        _git(tmp, tmp, "clone", "-q", "--filter=" + kept, "git@github.com:acme/specs.git", os.path.join(tmp, "specs-" + kept[:4]))
    _commit(tmp, specs, "specifications/PRD-A-1-x/dev-workflows/resume/p.md", "a pointer\n")
    _git(tmp, specs, "push", "-q", "origin", "main")
    read = """
def read(root, folder):
    try:
        return m._pointers_at(sg, root, "refs/remotes/origin/main", folder)
    except sg.NotRun as e:
        return "partial clone" in str(e)
"""
    code = "[read(%r, 'specifications/' + x) for x in ('PRD-A-1-x', 'PRD-A-2-y')]"
    for kept, want in (("blob", [True, [{}, None]]), ("tree", [True, True])):
        part = os.path.join(tmp, "specs-" + kept)
        _git(tmp, part, "fetch", "-q", "origin")
        _same(_call(tmp, code % part, read), want, "%s: pointers that cannot be read are not taken for none" % kept)
    _same(_call(tmp, code % specs, read), [[{"p.md": "a pointer\n"}, None], [{}, None]], "in a whole clone both are told")


def group_check_records(tmp):
    """after-merge.py check: which records it takes, and which it skips."""
    _tools(tmp)
    op, api = _op(), _clone(tmp, "api")

    def keys(*args):
        return {(i["key"], i["above"]) for i in _check(tmp, *args)["items"]}

    for n, key in enumerate(("PRD-12", "PRD-12-3", "PRD-120", "PRD-12-3-1", None), 1):
        op.write(_rec(repo_path=api, branch="feat/b%d" % n, key=key, pr=None))
    _gh_says(tmp, _pr(1, "feat/b1", "OPEN"))
    before = len(_lines(tmp, "ssh.log"))
    check(len(_check(tmp)["items"]) == 5, "without a key every record is taken")
    check(len(_lines(tmp, "ssh.log")) == before + 1, "one repository is asked once, and nothing fetched that is here")
    check(keys("--key", "PRD-12") == {("PRD-12", False), ("PRD-12-3", False), ("PRD-12-3-1", False)},
          "a PRD covers its Epics, not PRD-120")
    check(keys("--key", "PRD-12-3") == {("PRD-12", True), ("PRD-12-3", False), ("PRD-12-3-1", False)},
          "an open one above is mentioned")
    _gh_says(tmp, _pr(1, "feat/b1"))
    check(keys("--key", "PRD-12-3") == {("PRD-12-3", False), ("PRD-12-3-1", False)}, "a merged one above is not")
    r = _cli(tmp, "check", "--key", "prd 12")
    check((r.returncode, r.stdout, r.stderr) == (2, "", "after-merge: not run (--key is not a unit's key)\n"),
          "a key of another shape is refused")

    _no_records()
    os.makedirs(os.path.join(api, "sub"))
    os.makedirs(os.path.join(api, "hollow", ".git"))  # no repository, so git answers for api above it
    lonely, plain = _repo(tmp, "lonely"), os.path.join(tmp, "plain")
    os.makedirs(plain)
    local = _repo(tmp, "local", os.path.join(tmp, "remote", "acme", "api.git"))
    _git(tmp, local, "fetch", "-q", "origin")
    want = {"nowhere": {"repo_path": "/nowhere"}, "plain": {"repo_path": plain}, "lonely": {"repo_path": lonely},
            "sub": {"repo_path": os.path.join(api, "sub")}, "hollow": {"repo_path": os.path.join(api, "hollow")},
            "slug": {"repo_path": api, "slug": "acme/other"},
            "host": {"repo_path": api, "host": "ghe.example"}, "main": {"repo_path": api},
            "session/me": {"repo_path": api, "kind": "specs"}}
    paths = {op.write(_rec(branch=name, pr=None, **kw)): name for name, kw in want.items()}
    _write(os.path.join(op.folder(), "evil.json"), json.dumps(_rec(branch="--upload-pack=x")))
    paths[os.path.join(op.folder(), "evil.json")] = "evil"
    op.write(_rec(repo_path=api, branch="feat/good", pr=None))
    op.write(_rec(repo_path=local, host="", slug=os.path.join(tmp, "remote", "acme", "api"),
                  branch="feat/local", pr=None, url=None))
    _gh_says(tmp)
    got = _check(tmp)
    check({paths[s["path"]] for s in got["skipped"]} == set(want) | {"evil"}
          and all(s["reason"] for s in got["skipped"]),
          "a record of another container, another origin, the default or the session branch is skipped, and named")
    check(sorted((i["branch"], i["state"], i["evidence"]) for i in got["items"])
          == [("feat/good", "closed", "host"), ("feat/local", "none", "git")],
          "the other records are still checked, a local origin by git alone: these branches stand nowhere")
    check((got["fallback"], got["session_pr"], got["specs_offline"], got["elsewhere"]) == (False, None, None, []),
          "no fallback, no session pull request and no word on a specs repository unasked")

    specs = _clone(tmp, "specs")
    _no_records()
    _git(tmp, specs, "config", "user.initials", "me")
    _gh_says(tmp, _pr(5, "session/me", "OPEN", repo="specs"))

    def session_pr():
        return _check(tmp, "--specs", specs)["session_pr"]

    check(session_pr() is None, "the session pull request is not looked up with the mode off")
    _git(tmp, specs, "config", "workflows.sessionBranch", "true")
    check(session_pr() == URL % ("specs", 5), "the open session pull request is reported in its mode")
    _gh_says(tmp, _pr(5, "session/me", repo="specs"))
    check(session_pr() is None, "a merged one is not")
    got = _check(tmp, "--specs", plain)
    check((got["session_pr"], got["specs_offline"], got["specs"]["path"], got["specs"]["why"])
          == (None, None, None, "$SPECS_PATH is not the top level of a git repository"),
          "a specs folder that is no repository is as none")
    check(_check(tmp)["specs"]["why"] == "$SPECS_PATH is not set", "and none is said to be none")

    def fetched(*args):
        """(specs_offline, how many calls reached origin) of check --specs."""
        was = len(_lines(tmp, "ssh.log"))
        return _check(tmp, "--specs", specs, *args)["specs_offline"], len(_lines(tmp, "ssh.log")) - was

    other = os.path.join(tmp, "elsewhere")
    _git(tmp, tmp, "clone", "-q", "git@github.com:acme/specs.git", other)
    _git(tmp, other, "commit", "-q", "--allow-empty", "-m", "news")
    _git(tmp, other, "push", "-q", "origin", "main")
    news = _out(tmp, other, "rev-parse", "HEAD")
    check(fetched()[0] is False and _out(tmp, specs, "rev-parse", "origin/main") == news,
          "the specs repository is fetched with no record there")
    _write(os.path.join(tmp, "ssh-down"), "")
    check(fetched()[0] is True, "a call to it that fails is said")
    os.unlink(os.path.join(tmp, "ssh-down"))
    op.write(_rec(repo_path=specs, slug="acme/specs", kind="specs", branch="design/A-1",
                  pr=None))
    check(fetched() == (False, 1), "it is asked once where a record is there too")
    _gh_says(tmp, hang="acme/specs")
    before = len(_lines(tmp, "gh.log"))
    got = _check(tmp, "--specs", specs, patch="m.GH_CAP = 1")
    check((got["items"][0]["host_answer"], got["session_pr"], len(_lines(tmp, "gh.log")))
          == ("capped", None, before + 1),
          "nor is it asked for where a call for that repository reached its cap")


def group_check_folders(tmp):
    """after-merge.py check: the folders of an item's unit."""
    _tools(tmp)
    op, api, specs = _op(), _clone(tmp, "api"), _clone(tmp, "specs")
    tree, brd = "specifications/", "specifications/BRD-ACME-9-billing"
    for path, kind, key in (("PRD-PRD-12-orders/prd.md", "prd", "PRD-12"),
                            ("PRD-PRD-12-orders/EPIC-PRD-12-3-intake/epic.md", "epic", "PRD-12-3"),
                            ("BRD-ACME-9-billing/brd/brd-inventory.md", "brd", "ACME-9"),
                            ("BRD-ACME-9-billing/PRD-ACME-9-01-slice/brd-link.md", "brd", "ACME-9-01"),
                            ("BRD-ACME-9-billing/PRD-ACME-9-01-slice/EPIC-ACME-9-01-1-x/epic.md", "epic",
                             "ACME-9-01-1"),
                            ("OLD-4-legacy/prd.md", "prd", "OLD-4"),
                            ("PRD-TWO-1-a/prd.md", "prd", "TWO-1"), ("PRD-TWO-1-b/prd.md", "prd", "TWO-1"),
                            ("PRD-ODD-1-it's/prd.md", "prd", "ODD-1"),
                            ("PRD-PRD-12-orders/design/PRD-HID-1-x/prd.md", "prd", "HID-1"),
                            ("EPIC-TOP-1-x/epic.md", "epic", "TOP-1")):
        _write(os.path.join(specs, tree, path), "---\nkind: %s\nkey: %s\n---\n" % (kind, key))
    _git(tmp, specs, "checkout", "-qb", "design/elsewhere")
    _commit(tmp, specs, "notes")
    _git(tmp, specs, "push", "-q", "origin", "HEAD:main")
    shutil.rmtree(os.path.join(specs, "specifications"))
    orders, slice_ = tree + "PRD-PRD-12-orders", brd + "/PRD-ACME-9-01-slice"
    want = {"PRD-12": (orders, orders), "PRD-12-3": (orders, orders + "/EPIC-PRD-12-3-intake"), "ACME-9": (brd, brd),
            "ACME-9-01": (slice_, slice_), "ACME-9-01-1": (slice_, slice_ + "/EPIC-ACME-9-01-1-x"),
            "OLD-4": (tree + "OLD-4-legacy",) * 2}
    want.update(dict.fromkeys(("TWO-1", "ODD-1", "HID-1", "TOP-1", "PRD-99", None), (None, None)))
    for n, key in enumerate(want):
        op.write(_rec(repo_path=api, branch="feat/b%d" % n, key=key, pr=None))
    got = {i["key"]: (i["folder"], i["unit_folder"]) for i in _check(tmp, "--specs", specs)["items"]}
    for key in want:
        check(got.get(key) == want[key], "the folders of %s, read on origin's default branch" % key)
    check({(i["folder"], i["unit_folder"]) for i in _check(tmp)["items"]} == {(None, None)}, "none without --specs")
    got = _check(tmp, "--specs", tmp)
    check((len(got["items"]), got["elsewhere"]) == (len(want), []), "where --specs is no repository, every record is taken")

    # A commit whose tree holds a path that leads out of the folder its files are laid out in: git makes none, and takes it.
    def tree(rows):
        order = sorted(rows, key=lambda x: x[1] + b"/" * (x[0] == b"40000"))
        return subprocess.run(["git", "-C", specs, "hash-object", "-w", "-t", "tree", "--literally", "--stdin"], check=True,
                              input=b"".join(mode + b" " + name + b"\0" + bytes.fromhex(oid) for mode, name, oid in order),
                              stdout=subprocess.PIPE, env=_env(tmp)).stdout.decode().strip()

    blob = lambda text: subprocess.run(["git", "-C", specs, "hash-object", "-w", "--stdin"], input=text, check=True,
                                       stdout=subprocess.PIPE, env=_env(tmp)).stdout.decode().strip()
    out, theirs = os.path.join(tmp, "victim"), blob(b"planted\n")
    os.makedirs(out)
    way = os.path.relpath(os.path.join(out, "planted.md"), "/").encode()  # after enough of .. to stand at the root
    down = theirs
    for name in reversed([b".."] * 24 + way.split(b"/")):
        down = tree([(b"100644" if down == theirs else b"40000", name, down)])
    for what, entry in (("a name with slashes", (b"100644", b"../" * 25 + way, theirs)), ("folders named ..", (b"40000", b"..", down)),
                        ("an absolute name", (b"100644", b"/" + way, theirs))):
        unit = tree([(b"100644", b"prd.md", blob(b"---\nkind: prd\nkey: PRD-12\n---\n")), entry])
        root = tree([(b"40000", b"specifications", tree([(b"40000", b"PRD-PRD-12-orders", unit)]))])
        _git(tmp, specs, "push", "-qf", "origin", _out(tmp, specs, "commit-tree", root, "-m", "crafted") + ":refs/heads/main")
        got = {i["key"]: i["folder"] for i in _check(tmp, "--specs", specs)["items"]}
        wrote = os.listdir(out)
        for name in wrote:  # each row speaks for itself
            os.unlink(os.path.join(out, name))
        check(wrote == [], "%s in a unit's folder: no file is written outside the run's own" % what)
        check(got.get("PRD-12") == orders, "%s is left out alone, and the unit's folder is found all the same" % what)
    units = [tree([(b"100644", b"prd.md", blob(b"---\nkind: prd\nkey: %s\n---\n" % key))]) for key in (b"PRD-12", b"PRD-13")]
    root = tree([(b"40000", b"specifications", tree([(b"40000", b"PRD-PRD-12-orders", units[0]), (
        b"40000", b"PRD-PRD-13-bills", units[1]), (b"100644", b"../../victim/planted.md", theirs)]))])
    _git(tmp, specs, "push", "-qf", "origin", _out(tmp, specs, "commit-tree", root, "-m", "crafted") + ":refs/heads/main")
    with _environment(_env(tmp)):
        keys = _all_units(_sg(), specs)[0]
    check(keys == {"PRD-12", "PRD-13"}, "nor does one such name keep the units of that commit from being read: %s" % sorted(keys))


def group_check_specs(tmp):
    """after-merge.py check: a record of another specs repository's, whose keys can be the same."""
    _tools(tmp)
    op = _op()
    api, web, docs, mine, theirs = (_clone(tmp, name) for name in ("api", "web", "docs", "specs", "theirs"))
    for specs, slug in ((mine, "mine"), (theirs, "theirs")):
        _write(os.path.join(specs, "specifications", "PRD-PRD-12-" + slug, "prd.md"),
               "---\nkind: prd\nkey: PRD-12\n---\n")
        _commit(tmp, specs, "notes")
        _git(tmp, specs, "push", "-q", "origin", "main")
    other, folder = "github.com/acme/theirs", "specifications/PRD-PRD-12-mine"
    _branch(tmp, docs, "docs/PRD-12-page")
    _git(tmp, docs, "checkout", "-q", "docs/PRD-12-page")
    there = {"specs": other, "pr": None, "url": None, "key": "PRD-12"}
    left = [op.write(_rec(repo_path=repo, slug="acme/" + os.path.basename(repo), branch=branch,
                          **dict(there, **kw)))
            for repo, branch, kw in ((api, "feat/theirs", {}), (docs, "docs/PRD-12-page", {"kind": "docs"}),
                                     (theirs, "design/PRD-12-x", {"kind": "specs", "specs": None}),
                                     (web, "feat/keyless", {"key": None}))]
    op.write(_rec(repo_path=api, branch="feat/mine", key="PRD-12", pr=None))
    op.write(_rec(repo_path=mine, slug="acme/specs", kind="specs", specs=None,
                  branch="design/PRD-12-y", key="PRD-12", pr=None))
    op.write(_rec(repo_path=api, branch="feat/whose", key="PRD-12", specs=None, pr=None))
    _gh_says(tmp, *[_pr(n, b, repo=repo) for n, (b, repo) in enumerate((
        ("feat/theirs", "api"), ("feat/mine", "api"), ("feat/whose", "api"), ("docs/PRD-12-page", "docs"),
        ("design/PRD-12-y", "specs")), 1)])

    def names(got):
        return {(x["specs"].lower(), tuple(sorted(r["branch"] for r in x["records"]))) for x in got["elsewhere"]}

    keyed = ("design/PRD-12-x", "docs/PRD-12-page", "feat/theirs")
    calls = len(_lines(tmp, "ssh.log"))
    got = _check(tmp, "--specs", mine)
    check(({i["branch"]: i["folder"] for i in got["items"]}, got["skipped"])
          == ({"feat/mine": folder, "design/PRD-12-y": folder, "feat/whose": None}, []),
          "another specs repository's record is no item, and one that names none has no folder")
    check(names(got) == {(other, tuple(sorted(keyed + ("feat/keyless",))))} and all(map(os.path.exists, left))
          and len(_lines(tmp, "ssh.log")) == calls + 2, "it is named, kept, and its repository not asked")
    check(names(_check(tmp, "--specs", mine, "--key", "PRD-12")) == {(other, keyed)}, "with a key, the unit's are")
    got = _check(tmp, "--specs", mine, "--key", "PRD-12-3")
    check((got["items"], got["elsewhere"]) == ([], []), "and none of a unit above it")
    op.write(_rec(repo_path=api, branch="feat/mine", key="PRD-12", pr=None, specs="GitHub.com/Acme/Specs"))
    left[0] = op.write(_rec(repo_path=api, slug="acme/api", branch="feat/theirs",
                            **dict(there, specs="github.com/ACME/theirs")))
    got = _check(tmp, "--specs", mine)
    check({i["branch"]: i["folder"] for i in got["items"]}.get("feat/mine") == folder,
          "a name spelled in another case is the same repository's")
    check(names(got) == {(other, tuple(sorted(keyed + ("feat/keyless",))))} and len(got["elsewhere"]) == 1
          and {r["path"] for r in got["elsewhere"][0]["records"]} == set(left),
          "and so are two spellings of another one, each record with its file")
    got = _check(tmp, "--specs", theirs)
    check({i["branch"]: i["folder"] for i in got["items"]}
          == dict.fromkeys(keyed, "specifications/PRD-PRD-12-theirs") | {"feat/whose": None, "feat/keyless": None}
          and {branches for _, branches in names(got)} == {("design/PRD-12-y", "feat/mine")},
          "where --specs is that repository they are its items")
    got = _check(tmp)
    check((len(got["items"]), got["elsewhere"], {i["folder"] for i in got["items"]}) == (7, [], {None}),
          "without --specs every record is taken")
    for rec in op.read_all()[0]:
        if rec["path"] not in left:
            op.remove(rec["path"])
    got = _check(tmp, "--specs", mine, "--cwd", tmp, DOCS_PATH=docs)
    check((got["items"], names(got)) == ([], {(other, tuple(sorted(keyed + ("feat/keyless",))))}),
          "the fallback leaves out a branch whose record is another specs repository's")
    _no_records()
    got = _check(tmp, "--specs", mine, "--cwd", tmp, DOCS_PATH=docs)
    check([(i["branch"], i["folder"]) for i in got["items"]] == [("docs/PRD-12-page", folder)],
          "and takes it where it has none")
    local = _repo(tmp, "bylocal", os.path.join(tmp, "remote", "acme", "specs.git"))
    _git(tmp, local, "fetch", "-q", "origin")
    _git(tmp, local, "remote", "set-head", "origin", "main")
    where = {"repo_path": local, "host": "", "slug": os.path.join(tmp, "remote", "acme", "specs")}
    op.write(_rec(branch="design/PRD-12-z", kind="specs", key="PRD-12", specs=None, pr=None, url=None, **where))
    got = _check(tmp, "--specs", local)
    check(([(i["branch"], i["folder"]) for i in got["items"]], got["elsewhere"]) == ([("design/PRD-12-z", folder)], []),
          "a specs repository whose origin is a path still knows its own")
    lonely = _repo(tmp, "lonely")
    check([x["specs"] for x in _check(tmp, "--specs", lonely)["elsewhere"]] == [where["slug"]],
          "and one with no origin takes no other's")


def group_check_unhosted(tmp):
    """after-merge.py check: a specs repository with no hosted origin, or with none."""
    _tools(tmp)
    api = _clone(tmp, "api")
    _branch(tmp, api, "feat/PRD-12-x", merged=True)
    _gh_says(tmp, _pr(7, "feat/PRD-12-x", headRefOid=_out(tmp, api, "rev-parse", "feat/PRD-12-x")))
    _git(tmp, tmp, "init", "-q", "--bare", "-b", "main", os.path.join(tmp, "there.git"))
    for name, origin in (("none", None), ("a path", os.path.join(tmp, "there.git"))):
        specs = _repo(tmp, name, origin)
        _git(tmp, specs, "checkout", "-qb", "main")
        _write(os.path.join(specs, PRD, "prd.md"), "---\nkind: prd\nkey: PRD-12\n---\n")
        _write(os.path.join(specs, RESUME, "1.md"), _pointer())
        _commit(tmp, specs, "notes")
        if origin:
            _git(tmp, specs, "push", "-qu", "origin", "main")
            _git(tmp, specs, "remote", "set-head", "origin", "main")
        _no_records()
        r = _cli(tmp, "record", "--repo", api, "--branch", "feat/PRD-12-x", "--kind", "code", "--command",
                 "/dev-workflows:implement", "--pr", "7", "--key", "PRD-12", SPECS_PATH=specs)
        got = _check(tmp, SPECS_PATH=specs)
        pointers = got["looked"]["folders"].get(PRD, {"pointers": None})["pointers"]
        check((r.returncode, [i["folder"] for i in got["items"]], got["asks"], got["elsewhere"], got["specs_offline"],
               pointers and [p["name"] for p in pointers]) == (0, [PRD], [], [], False if origin else None, ["resume/1.md"]),
              "its records say whose their key is, and its default branch is read, with no question: origin " + name)
        check(len(_check(tmp, SPECS_PATH=_repo(tmp, name + " other"))["elsewhere"]) == 1, "and another one's are not its: "
              + name)


def group_check_reached(tmp):
    """after-merge.py check and settle: a pull request merged into another branch, which then reached the default."""
    _tools(tmp)
    op = _op()

    def state(name, how, forget=False):
        """(the item, its checkout) of FEAT, merged into develop by a merge commit, and develop into main by <how>. With
        <forget>, develop squashed it, and the checkout is a clone that never held the merged head."""
        repo = _clone(tmp, name)
        _git(tmp, repo, "branch", "develop")
        _git(tmp, repo, "checkout", "-qb", FEAT)
        _commit(tmp, repo, "a.txt")
        head = _out(tmp, repo, "rev-parse", "HEAD")
        _git(tmp, repo, "push", "-q", "origin", "HEAD:refs/pull/7/head")
        _git(tmp, repo, "checkout", "-q", "develop")
        _git(tmp, repo, "merge", "-q", *(("--squash",) if forget else ("--no-ff", "--no-commit")), FEAT)
        _git(tmp, repo, "commit", "-qm", "take " + FEAT)
        _commit(tmp, repo, "b.txt")
        _git(tmp, repo, "push", "-q", "origin", "develop")
        _git(tmp, repo, "checkout", "-q", "main")
        if how:
            _git(tmp, repo, "merge", "-q", *how, "develop")
            _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "develop")
            _git(tmp, repo, "push", "-q", "origin", "main")
        if forget:
            shutil.rmtree(repo)
            _git(tmp, tmp, "clone", "-q", "git@github.com:acme/%s.git" % name, repo)
        op.write(_rec(repo_path=repo, slug="acme/" + name, pr=7, url=None))
        _gh_says(tmp, _pr(7, FEAT, base="develop", repo=name, headRefOid=head))
        item = _check(tmp)["items"][0]
        _no_records()
        return item, repo

    def said(item):
        return tuple(item[f] for f in ("state", "evidence", "merged_into", "default", "merge_commit"))

    reached = ("merged", "host", "develop", "main", None)
    for name, how in (("merge", ("--no-ff", "--no-commit")), ("squash", ("--squash",))):
        item, repo = state(name, how)
        check(said(item) == reached, "what a %s brought to the default branch since is merged" % name)
        item["path"] = op.write({f: item[f] for f in op.FIELDS})
        got = _settle(tmp, item)
        check(got["skipped"] == [] and got["repos"][0]["branches"][0]["deleted"] and not os.path.exists(item["path"]),
              "and its branch is settled")
    def reindented(name, how):
        """(check's item, the checkout) of FEAT, which sets a line in from 8 blanks to 4 and is merged into develop;
        <how> is what main made of that line since, so that only patch ids, which skip blanks, take the two for one."""
        def line(blanks):
            _commit(tmp, repo, "a.py", "def f():\n%sreturn 1\n" % (" " * blanks))

        repo = _clone(tmp, name)
        line(8)
        _git(tmp, repo, "push", "-q", "origin", "main")
        _git(tmp, repo, "checkout", "-qb", FEAT)
        line(4)
        head = _out(tmp, repo, "rev-parse", "HEAD")
        _git(tmp, repo, "push", "-qu", "origin", FEAT, "HEAD:refs/heads/develop")
        _git(tmp, repo, "checkout", "-q", "main")
        _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "beside")  # else the same change is the same commit
        line(how)
        _git(tmp, repo, "push", "-q", "origin", "main")
        _no_records()
        op.write(_rec(repo_path=repo, slug="acme/" + name, pr=7, url=None))
        _gh_says(tmp, _pr(7, FEAT, base="develop", repo=name, headRefOid=head))
        return _check(tmp)["items"][0], repo

    check(said(reindented("indent", 12)[0]) == ("merged-elsewhere",) + reached[1:],
          "a line that main indented another way is no work of the pull request's")
    check(said(reindented("picked", 4)[0]) == reached, "the same change made on main itself is")
    item = _check(tmp, patch="""
real = m._sg().sb.git
def git(root, *args, **kw):
    r = real(root, *args, **kw)
    if any(a.startswith("--attr-source") for a in kw.get("settings", ())):
        r.returncode = 129
    return r
m._sg().sb.git = git
""")["items"][0]
    check(item["state"] == "merged-elsewhere", "but no yes comes from a git that knows no --attr-source")
    where = {"in the tree": ".gitattributes", "in info/attributes": ".git/info/attributes",
             "in the user's own": os.path.join(tmp, "attributes")}
    for n, (name, path) in enumerate(where.items()):
        repo = _clone(tmp, "driver%d" % n)
        for key, value in (("merge.ours.driver", "true"), ("core.attributesFile", os.path.join(tmp, "attributes"))):
            _git(tmp, repo, "config", key, value)
        _write(os.path.join(repo, path), "*.lock merge=ours\n")
        _commit(tmp, repo, "a.lock", "1\n")
        _git(tmp, repo, "push", "-q", "origin", "main")
        _git(tmp, repo, "checkout", "-qb", FEAT)
        _commit(tmp, repo, "a.lock", "2\n")
        head = _out(tmp, repo, "rev-parse", "HEAD")
        _git(tmp, repo, "push", "-q", "origin", FEAT, "HEAD:refs/heads/develop")
        _git(tmp, repo, "checkout", "-q", "main")
        _commit(tmp, repo, "a.lock", "3\n")
        _git(tmp, repo, "push", "-q", "origin", "main")
        _no_records()
        op.write(_rec(repo_path=repo, slug="acme/driver%d" % n, pr=7, url=None))
        _gh_says(tmp, _pr(7, FEAT, base="develop", repo="driver%d" % n, headRefOid=head))
        before = _out(tmp, repo, "count-objects", "-v")
        check((said(_check(tmp)["items"][0]), _out(tmp, repo, "count-objects", "-v"))
              == (("merged-elsewhere",) + reached[1:], before),
              "a merge driver named %s, which keeps main's side, shows no work, and nothing is written" % name)
        if os.path.isabs(path):
            os.unlink(path)
    item, repo = reindented("silent", 12)
    _gh_says(tmp, fail=True)
    item = _check(tmp)["items"][0]
    got = _settle(tmp, item)["repos"][0]["branches"][0]
    check((item["state"], item["evidence"], got["deleted"], got["look"], got["record"])
          == ("merged", "git", False, None, "kept"),
          "and where git alone answers, by its patch ids, nothing is deleted on them, nor offered to be")
    _no_records()
    item, repo = state("never", None)
    check(said(item) == ("merged-elsewhere",) + reached[1:], "what is not there yet is merged elsewhere")
    check(said(state("unheld", ("--squash",), forget=True)[0]) == reached, "a merged head not held here is fetched")
    check(said(state("unreached", None, forget=True)[0])[0] == "merged-elsewhere", "and one not there yet still is not")


def group_check_no_pull_request(tmp):
    """after-merge.py check and settle: a recorded branch the hosting service has no pull request for."""
    _tools(tmp)
    op, repo = _op(), _clone(tmp, "api")
    bare = os.path.join(tmp, "remote", "acme", "api.git")

    def rev(name):
        return _out(tmp, repo, "rev-parse", "-q", "--verify", name + "^{commit}")

    def of(branch, head="", patch=None, **say):
        """check's item for <branch>, recorded with the pushed commit <head>, or else the one it stands on, here first,
        for which gh lists no pull request."""
        _no_records()
        head = rev("refs/heads/" + branch) or rev("refs/remotes/origin/" + branch) or None if head == "" else head
        op.write(_rec(repo_path=repo, branch=branch, pr=None, url=None, head=head))
        _gh_says(tmp, **say)
        return _check(tmp, patch=patch)["items"][0]

    def said(item):
        return tuple(item[f] for f in ("state", "evidence", "host_answer", "merged_into", "merged_head", "pr"))

    def settled(item):
        got = _settle(tmp, item)["repos"][0]["branches"][0]
        return got["deleted"], bool(got["kept"]), bool(got["look"]), got["record"], os.path.exists(item["path"])

    def land(branch, *how):
        """<branch> merged into main by hand, which is pushed."""
        _git(tmp, repo, "merge", "-q", *how, branch)
        _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "land")
        _git(tmp, repo, "push", "-q", "origin", "main")

    def drop(branch, here=True, there=True):
        """<branch> deleted, here and on origin."""
        if here:
            _git(tmp, repo, "branch", "-qD", branch)
        if there:
            _git(tmp, bare, "branch", "-D", branch)

    by_hand, none = ("merged", "git", "answered", "main", None, None), ("none", "host", "answered", None, None, None)
    gone, away = ("closed", "host", "answered", None, None, None), (True, False, False, "removed", False)
    _branch(tmp, repo, "feat/open")
    given = rev("feat/open")
    item = of("feat/open")
    check((said(item), item["later"]) == (none, 1),
          "a branch nobody merged is none, and what main lacks of it is counted")
    _branch(tmp, repo, "feat/merge")
    land("feat/merge", "--no-ff", "--no-commit")
    item = of("feat/merge")
    check((said(item), item["later"], settled(item)) == (by_hand, 0, away),
          "one merged by hand is merged by git's evidence, and settled")
    _branch(tmp, repo, "feat/squash")
    land("feat/squash", "--squash")
    item, squashed = of("feat/squash"), rev("feat/squash")
    check((said(item), settled(item)) == (by_hand, (False, True, True, "kept", True)),
          "one squashed by hand too, and never force-deleted")
    _git(tmp, repo, "checkout", "-q", "feat/squash")
    _commit(tmp, repo, "later")
    _git(tmp, repo, "checkout", "-q", "main")
    check(said(of("feat/squash")) == none, "not one whose pushed commit is not there")
    item = of("feat/squash", squashed)
    check((said(item), item["later"], settled(item)) == (by_hand, 1, (False, True, False, "kept", True)),
          "a commit made here after the pushed one is counted, and keeps the branch")
    check(_settle(tmp, item)["repos"][0]["branches"][0]["kept"] == "commits on it that main lacks: 2",
          "whose line says what main lacks of it, never that it is not merged")
    _git(tmp, repo, "push", "-q", "origin", "feat/squash")
    _git(tmp, repo, "branch", "-qf", "feat/squash", squashed)
    check(of("feat/squash", squashed)["later"] == 1, "and so is one on origin alone")
    counted = """
real = m._holds_work
def held(*args):
    with open(m.os.environ["HOME"] + "/compared", "a") as fh:
        fh.write("once\\n")
    return real(*args)
m._holds_work = held
"""
    _branch(tmp, repo, "feat/twice")
    land("feat/twice", "--squash")
    check((said(of("feat/twice", patch=counted)), len(_lines(tmp, "compared"))) == (by_hand, 1),
          "a commit that the record and both branches name is compared once")
    check((said(of("feat/open", patch=counted)), len(_lines(tmp, "compared"))) == (none, 2), "merged or not")
    for name, at in (("feat/cut", "main"), ("feat/older", "main~1"), ("feat/first", "main~2")):
        _git(tmp, repo, "branch", name, at)
        _git(tmp, repo, "push", "-q", "origin", name)
        items = [of(name, head) for head in (given, None, "d" * 40)]
        check([(said(item), item["later"]) for item in items] == [(none, 0)] * 3,
              "a branch cut again from main shows nothing of a pushed commit that is not there, or not known: " + at)
        check(said(of(name, given, raw="["))[:3] == ("none", "git", "malformed"),
              "nor where the hosting service does not answer: " + at)
        check([said(of(name, head, raw="["))[:3] for head in (None, "d" * 40)] == [("merged", "git", "malformed")] * 2,
              "where that commit is not known, or not here, git's own reading of the tip stands: " + at)
        check(said(of(name, squashed)) == by_hand,
              "but one that is there has merged, whatever the branch is now: " + at)
    for name, later in (("feat/forward", False), ("feat/passed", True)):
        _branch(tmp, repo, name)
        _git(tmp, repo, "merge", "-q", "--ff-only", name)
        if later:
            _commit(tmp, repo, "after-" + name.replace("/", "-"))
        _git(tmp, repo, "push", "-q", "origin", "main")
        item = of(name)
        check(said(item) == by_hand and settled(item) == away, "a fast-forward by hand is a merge")
    _branch(tmp, repo, "feat/added")
    pushed = rev("feat/added")
    _git(tmp, repo, "checkout", "-q", "feat/added")
    _commit(tmp, repo, "mine")
    _git(tmp, repo, "push", "-q", "origin", "feat/added")
    _git(tmp, repo, "checkout", "-q", "main")
    _git(tmp, repo, "merge", "-q", "--ff-only", "feat/added")
    _git(tmp, repo, "push", "-q", "origin", "main")
    item = of("feat/added", pushed)
    check(said(item) == by_hand and item["later"] == 0 and settled(item) == away,
          "and so is one of a branch with one more commit of the user's")
    for how in (("--no-ff", "--no-commit"), ("--squash",)):
        name = "feat/amended" + how[0]
        _branch(tmp, repo, name)
        pushed = rev(name)
        _git(tmp, repo, "checkout", "-q", name)
        _write(os.path.join(repo, name.replace("/", "-")), "y\n")
        _git(tmp, repo, "commit", "-qa", "--amend", "-m", "amended")
        _git(tmp, repo, "push", "-qf", "origin", name)
        _git(tmp, repo, "checkout", "-q", "main")
        check([said(of(name, head)) for head in (pushed, None)] == [none] * 2, "a branch amended since still waits")
        land(name, *how)
        items = [of(name, head) for head in (pushed, None)]
        check([(said(item), item["later"]) for item in items] == [(by_hand, 0)] * 2,
              "and once it is merged by hand it has merged, its pushed commit not there or not known: " + how[0])
        check([said(of(name, head, raw="["))[:3] for head in (pushed, None)] == [("merged", "git", "malformed")] * 2,
              "as it has where the hosting service does not answer: " + how[0])
    _branch(tmp, repo, "feat/forced")
    pushed = rev("feat/forced")
    _git(tmp, repo, "checkout", "-q", "feat/forced")
    _write(os.path.join(repo, "feat-forced"), "y\n")
    _git(tmp, repo, "commit", "-qa", "--amend", "-m", "amended")
    _git(tmp, repo, "push", "-qf", "origin", "feat/forced")
    _git(tmp, repo, "checkout", "-q", "main")
    _git(tmp, repo, "merge", "-q", "--ff-only", "feat/forced")
    _git(tmp, repo, "push", "-q", "origin", "main")
    item = of("feat/forced", pushed)
    check((said(item), item["later"]) == (none, 0),
          "an amended branch fast-forwarded by hand is none, as one cut again is, with no commit main lacks")
    _git(tmp, repo, "checkout", "-qb", "feat/empty")
    _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "nothing")
    _git(tmp, repo, "checkout", "-q", "main")
    check(said(of("feat/empty")) == none, "a commit that changes nothing shows nothing")
    _commit(tmp, repo, "list.md", "one\ntwo\nthree\n")
    _git(tmp, repo, "checkout", "-qb", "feat/line")
    _commit(tmp, repo, "list.md", "one\nthree\n")
    _git(tmp, repo, "push", "-q", "origin", "feat/line")
    _git(tmp, repo, "checkout", "-q", "main")
    _commit(tmp, repo, "list.md", "one\n2\nthree\n")
    _git(tmp, repo, "push", "-q", "origin", "main")
    _write(os.path.join(tmp, "git", "attributes"), "*.md merge=union\n")  # tmp is XDG_CONFIG_HOME
    check(said(of("feat/line")) == none, "nor does a deleted line main holds, a union in the user's own attributes")
    os.unlink(os.path.join(tmp, "git", "attributes"))
    _branch(tmp, repo, "feat/silent")
    land("feat/silent", "--no-ff", "--no-commit")
    check([said(of("feat/silent", head, raw="["))[:3] for head in ("", None)] == [("merged", "git", "malformed")] * 2,
          "a hosting service that does not answer changes nothing of git's own reading")

    for how in (("--no-ff", "--no-commit"), ("--squash",), ("--ff-only",)):
        name = "feat/gone" + how[0]
        _branch(tmp, repo, name)
        head = rev(name)
        land(name, *how)
        drop(name)
        item = of(name, head)
        check((said(item), item["later"], settled(item)) == (by_hand, 0, (False, False, False, "removed", False)),
              "one merged by hand and deleted here and on origin is merged, and its record goes: " + how[0])
        check(said(of(name, head, raw="["))[:3] == ("merged", "git", "malformed"),
              "and so it is where the hosting service does not answer: " + how[0])
        check([said(of(name, head)) for head in (None, "d" * 40)] == [gone] * 2,
              "but nothing is left to check of a pushed commit that is not known, or not here: " + how[0])
    drop("feat/open", there=False)
    check(said(of("feat/open", given)) == none, "a branch that stands on origin alone still waits")
    _git(tmp, repo, "branch", "feat/open", "refs/remotes/origin/feat/open")
    drop("feat/open", here=False)
    check(said(of("feat/open", given)) == none, "and so does one that stands here alone")
    drop("feat/open", there=False)
    item = of("feat/open", given)
    check(said(item) == gone, "one given up, which stands nowhere, has nothing left to check")
    _git(tmp, repo, "branch", "feat/open", "main")
    check(settled(item) == (False, True, False, "kept", True), "but where it stands here again, its record stays")
    drop("feat/open", there=False)
    check(settled(item) == (False, False, False, "removed", False), "else its record goes")
    check(said(of("feat/open", given, raw="["))[:3] == ("none", "git", "malformed"),
          "a hosting service that did not answer is no word on a pull request")
    _write(os.path.join(tmp, "ssh-down"), "")
    check(said(of("feat/open", given)) == none, "nor a fetch that failed on a branch")
    os.unlink(os.path.join(tmp, "ssh-down"))


def group_check_reused_name(tmp):
    """after-merge.py check and settle: a record without a number, of a branch whose name had a pull request before."""
    _tools(tmp)
    op, repo, name = _op(), _clone(tmp, "api"), "feat/PRD-12-3-x"
    bare = os.path.join(tmp, "remote", "acme", "api.git")

    def rev(ref):
        return _out(tmp, repo, "rev-parse", ref)

    def of(*prs, **kw):
        """check's item for the branch, recorded at 10:00 on its new commit."""
        _no_records()
        op.write(_rec(**dict({"repo_path": repo, "branch": name, "pr": None, "url": None, "head": new}, **kw)))
        _gh_says(tmp, *prs)
        return _check(tmp)["items"][0]

    def said(item):
        return tuple(item[f] for f in ("state", "evidence", "pr"))

    def settled(item):
        got = _settle(tmp, item)["repos"][0]["branches"][0]
        return got["deleted"], got["ahead"], got["record"]

    def at(clock, state="MERGED", n=97, head=None):
        """Pull request <n> of the branch, its head the first work's or <head>, closed at <clock> that day."""
        return _pr(n, name, state, headRefOid=head or first, closedAt="2026-12-22T%s:00Z" % clock)

    _branch(tmp, repo, name, merged=True)
    first = rev(name)
    _git(tmp, repo, "branch", "-qD", name)
    _git(tmp, bare, "branch", "-D", name)
    _git(tmp, repo, "checkout", "-qb", name, "main")
    _commit(tmp, repo, "second")
    _git(tmp, repo, "push", "-q", "origin", name)
    new = rev(name)
    _commit(tmp, repo, "third")
    beyond = rev(name)
    _git(tmp, repo, "checkout", "-q", "main")
    _git(tmp, repo, "branch", "-qf", name, new)
    none = ("none", "host", None)
    check([said(of(at("08:00", state))) for state in ("MERGED", "CLOSED")] == [none] * 2,
          "a pull request that closed before the push is no answer for it, merged or not")
    check([said(of(at("08:00", state), head=None)) for state in ("MERGED", "CLOSED")] == [none] * 2,
          "nor where the pushed commit is not known")
    check([said(of(at("08:00"), at("12:00", state, 98, new))) for state in ("OPEN", "MERGED", "CLOSED")]
          == [("open", "host", 98), ("merged", "host", 98), ("closed", "host", 98)],
          "and one opened for it since is")
    check([said(of(at("08:00", state, head=new))) for state in ("MERGED", "CLOSED")]
          == [("merged", "host", 97), ("closed", "host", 97)],
          "one that holds the pushed commit answers, whenever it closed")
    check(said(of(at("08:00", head=OID), head=OID)) == ("merged", "host", 97),
          "though that commit is not in this clone")
    check([said(of(at(clock))) for clock in ("09:56", "10:04")] == [none] * 2,
          "a clock some minutes off does not make an earlier one an answer")
    check([said(of(at(clock, head=head))) for clock in ("09:56", "10:04") for head in (new, beyond)]
          == [("merged", "host", 97)] * 4, "nor take the answer from the push's own, or one with more commits")
    check([said(of(at("10:06", head=head), head=kept)) for head, kept in ((OID, new), (first, None))]
          == [("merged", "host", 97)] * 2,
          "one that closed later answers, on a rewritten branch or an unknown commit too")
    merge = _out(tmp, repo, "rev-parse", "main")
    check([said(of(dict(at("13:00"), mergeCommit={"oid": oid}))) for oid in (merge, "b" * 40)]
          == [none, ("merged", "host", 97)],
          "one whose merge the pushed commit was cut from is earlier, whatever the clock")
    _git(tmp, repo, "push", "-q", "origin", beyond + ":refs/pull/98/head")
    apart = os.path.join(tmp, "apart")
    _git(tmp, tmp, "clone", "-q", "git@github.com:acme/api.git", apart)
    check([said(of(at("08:00", n=n, head=beyond), repo_path=apart)) for n in (97, 98)]
          == [none, ("merged", "host", 98)], "a head that is not here is fetched before it is compared")
    item = of(at("08:00"), pr=97)
    check((said(item), settled(item)[0], bool(rev(name))) == (("merged", "host", 97), False, True),
          "a record that names the number is of that push: where a later one was not recorded, the branch stays")
    _git(tmp, repo, "branch", "-qD", name)
    check(said(of(at("08:00"))) == none, "work that stands on origin alone still waits")
    _git(tmp, repo, "branch", name, new)
    _git(tmp, repo, "merge", "-q", "--ff-only", name)
    _git(tmp, repo, "push", "-q", "origin", "main")
    item = of(at("08:00"))
    check((said(item), settled(item)) == (("merged", "git", None), (True, 0, "removed")),
          "new work under the name, merged by hand, is merged by git's evidence, and settled")


def group_check_replaced(tmp):
    """after-merge.py check and settle: a recorded pull request that was closed, on a branch that has another."""
    _tools(tmp)
    op, repo, name = _op(), _clone(tmp, "api"), "feat/PRD-12-3-x"
    _branch(tmp, repo, name, merged=True)
    pushed = _out(tmp, repo, "rev-parse", name)
    _git(tmp, repo, "checkout", "-q", name)
    _git(tmp, repo, "commit", "-q", "--amend", "-m", "rewritten")
    rewritten = _out(tmp, repo, "rev-parse", name)
    _git(tmp, repo, "reset", "-q", "--hard", pushed)
    _git(tmp, repo, "checkout", "-q", "main")

    def of(*prs, **kw):
        """(state, pr) of the branch, recorded with #97, which is closed, beside <prs>."""
        _no_records()
        op.write(_rec(repo_path=repo, branch=name, pr=97, head=pushed))
        _gh_says(tmp, _pr(97, name, "CLOSED", headRefOid=pushed), *prs, **kw)
        item = _check(tmp)["items"][0]
        return item["state"], item["pr"], item

    def pr(n, state, head=pushed, clock="12:00"):
        return _pr(n, name, state, headRefOid=head, closedAt="2026-12-22T%s:00Z" % clock)

    check([of(pr(98, state))[:2] for state in ("OPEN", "MERGED")] == [("open", 98), ("merged", 98)],
          "an open or a merged one of the branch's answers for one that was closed")
    check(of(pr(98, "MERGED", rewritten))[:2] == ("merged", 98), "one of a branch rewritten since too")
    check(of()[:2] == of(pr(98, "CLOSED"))[:2] == ("closed", 97), "another closed one does not")
    check(of(pr(96, "MERGED", OID, "08:00"))[:2] == ("closed", 97), "nor one that merged before this push")
    deaf = """
ask = m._pull_request
m._pull_request = lambda sg, origin, branch, number=None, *a: ask(sg, origin, branch, number, *a) if number else ("no-answer", None)
"""
    of(pr(98, "MERGED"))
    item = _check(tmp, patch=deaf)["items"][0]
    check((item["state"], item["evidence"], item["host_answer"], item["pr"]) == ("none", "host", "no-answer", 97)
          and _settle(tmp, item)["repos"] == [] and os.path.exists(item["path"]),
          "where the hosting service does not say whether another stands, the record stays")
    item = of(pr(98, "MERGED"))[2]
    got = _settle(tmp, item)["repos"][0]["branches"][0]
    check((got["deleted"], got["record"]) == (True, "removed"), "and what the other merged is settled")

    # A reviewer amends the request before it merges: the commit that was pushed is no later work.
    name = "feat/PRD-12-4-y"
    _branch(tmp, repo, name)
    pushed = _out(tmp, repo, "rev-parse", name)
    there = os.path.join(tmp, "there")
    _git(tmp, tmp, "clone", "-q", os.path.join(tmp, "remote", "acme", "api.git"), there)
    _git(tmp, there, "checkout", "-q", name)
    _write(os.path.join(there, name.replace("/", "-")), "amended\n")
    _git(tmp, there, "commit", "-qa", "--amend", "-m", "amended")
    merged = _out(tmp, there, "rev-parse", "HEAD")
    _git(tmp, there, "push", "-q", "origin", "HEAD:refs/pull/98/head")
    _git(tmp, there, "checkout", "-q", "main")
    _git(tmp, there, "merge", "-q", "--squash", "-X", "theirs", merged)
    _git(tmp, there, "commit", "-qm", "squash")
    _git(tmp, there, "push", "-q", "origin", "main")

    lines = []

    def amended(head, tip=None):
        """What settle says of the branch, recorded at <head> and standing at <tip>, where the request merged at merged."""
        _no_records()
        op.write(_rec(repo_path=repo, branch=name, pr=98, head=head))
        _git(tmp, repo, "branch", "-qf", name, tip or head)
        _gh_says(tmp, _pr(98, name, headRefOid=merged))
        said = []
        b = _settle(tmp, _check(tmp)["items"][0], said=said)["repos"][0]["branches"][0]
        lines.append(next(x for x in said if "#98" in x))
        return b["deleted"], b["replaced"], b["ahead"], bool(b["look"])

    check(amended(pushed) == (False, True, 1, True), "a commit the merged request has another for: it is counted, since main "
          "lacks it as it was pushed, for the user to read")
    _git(tmp, repo, "checkout", "-q", name)
    _commit(tmp, repo, "more")
    after = _out(tmp, repo, "rev-parse", "HEAD")
    _git(tmp, repo, "checkout", "-q", "main")
    check(amended(pushed, after) == (False, False, 2, False), "with a commit since, that is what is told")
    _git(tmp, repo, "checkout", "-q", "--detach", merged)
    _commit(tmp, repo, "yet more")
    after = _out(tmp, repo, "rev-parse", "HEAD")
    _git(tmp, repo, "checkout", "-q", "main")
    check(amended(after) == (False, False, 1, False), "and one pushed on top of what merged is later work, whatever the record "
          "says")
    # What a merge commit changes by itself, which git log -p alone does not show.
    _git(tmp, repo, "checkout", "-q", "-B", name, pushed)
    _git(tmp, repo, "fetch", "-q", "origin")
    _git(tmp, repo, "merge", "-q", "--no-ff", "--no-commit", "-X", "theirs", "origin/main")
    _write(os.path.join(repo, "by-hand.txt"), "put right by hand\n")
    _git(tmp, repo, "add", "-A")
    _git(tmp, repo, "commit", "-qm", "merge")
    after = _out(tmp, repo, "rev-parse", "HEAD")
    if not _out(tmp, repo, "rev-parse", "-q", "--verify", after + "^2"):
        raise AssertionError("no merge commit")
    _git(tmp, repo, "checkout", "-q", "main")
    check(amended(after)[1] and lines[-1].count("\n") == 0, "a pushed branch with a merge commit, and the request changed since")
    look = re.search(r"Look at (?:it|them): (.*?) \u2014", lines[-1])[1]
    shown = subprocess.run(["sh", "-ec", look], check=True, capture_output=True, text=True, env=_env(tmp)).stdout
    check("put right by hand" in shown, "what the user put right in the merge commit itself is shown: " + look)
    # The same words of a commit are the same work: nothing to look at.
    _git(tmp, repo, "checkout", "-q", "--detach", merged)
    _git(tmp, repo, "commit", "-q", "--amend", "-m", "other words")
    after = _out(tmp, repo, "rev-parse", "HEAD")
    _git(tmp, repo, "checkout", "-q", "main")
    check(amended(after) == (False, True, 0, True), "one whose work main holds is not counted")


def _requested(tmp, name, how=None, gone=True, number=True, review=False, into="main", then=None, old=False, hand=False,
               known=True):
    """(the item check gives a branch pushed with a merge request, its checkout, the plan) of a new repository, the
    request merged into <into> by <how>, its source branch deleted there where <gone>; the record names the request
    where <number>; with <review>, a reviewer added a commit to the request first, on the same file or beside it, or amended
    it; <then> is what came after the merge: edit, a commit on the reviewer's lines, or revert; <old>, that it is over 14 days ago; <hand>, a second commit that
    was pushed by hand, so that the record names the first; not <known>, a record without its commit."""
    repo, bare = _on_gitlab(tmp, name)
    _git(tmp, repo, "branch", "develop")
    _git(tmp, repo, "push", "-q", "origin", "develop")
    _git(tmp, repo, "checkout", "-qb", FEAT)
    _commit(tmp, repo, "a.txt", "one\n")
    _git(tmp, repo, "push", "-qu", "-o", "merge_request.create", "origin", FEAT)
    head = _out(tmp, repo, "rev-parse", "HEAD")
    if hand:
        _commit(tmp, repo, "a.txt", "one\ntwo\n")
        _git(tmp, repo, "push", "-q", "origin", FEAT)
    there = os.path.join(tmp, name + "-there")
    _git(tmp, tmp, "clone", "-q", bare, there)
    _git(tmp, there, "checkout", "-q", FEAT)
    if review:
        _write(os.path.join(there, "b.txt" if review == "beside" else "a.txt"), "two\n")
        _git(tmp, there, "add", "-A")
        _git(tmp, there, "commit", "-qa", *(["--amend"] if review == "amend" else []), "-m", "review")
        _git(tmp, there, "push", "-qf", "origin", FEAT)
    _git(tmp, there, "checkout", "-q", into)
    if how != "--ff-only":
        _commit(tmp, there, "news")
    if how == "rebase":
        _git(tmp, there, "cherry-pick", FEAT)
    elif how == "server":  # its Rebase button, which rewrites the source branch, and then a fast-forward
        _git(tmp, there, "checkout", "-q", FEAT)
        _git(tmp, there, "rebase", "-q", into)
        _git(tmp, there, "push", "-qf", "origin", FEAT)
        _git(tmp, there, "checkout", "-q", into)
        _git(tmp, there, "merge", "-q", "--ff-only", FEAT)
    elif how:
        _git(tmp, there, "merge", "-q", how, *(["-m", "merge"] if how == "--no-ff" else []), FEAT)
        _git(tmp, there, "commit", "-q", "--allow-empty", "-m", "take it") if how == "--squash" else None
    if then == "edit":
        _commit(tmp, there, "b.txt" if review == "beside" else "a.txt", "one\nand more\n")
    elif then:
        _git(tmp, there, "revert", "--no-edit", *(["-m", "1"] if how == "--no-ff" else []), "HEAD")
    _git(tmp, there, "push", "-q", "origin", into)
    if gone:
        _git(tmp, bare, "branch", "-D", FEAT)
    if old:
        _fo().forget(bare, 1)
    _no_records()
    _op().write(_rec(repo_path=repo, host="git.example.com", slug="acme/" + name, branch=FEAT, head=head if known else None,
                     pr=1 if number else None, url=None))
    plan = _check(tmp)
    return plan["items"][0], repo, plan


def group_gitlab(tmp):
    """after-merge.py on a GitLab origin where glab gives no answer, so that git alone is asked: forge.py's stand-in answers
    the pushes."""
    _tools(tmp)
    op, home = _op(), "https://git.example.com/acme/%s/-/merge_requests/%d"

    def world(name, *args, **kw):
        return _requested(tmp, name, *args, **kw)

    def said(item):
        return tuple(item[f] for f in ("state", "evidence", "host_answer", "pr", "url"))

    greeted = 0
    for how in ("--no-ff", "--squash", "rebase", "--ff-only"):
        for gone in (True, False):
            name = "shop%s%d" % (how.strip("-"), gone)
            item, repo, _ = world(name, how, gone)
            check(said(item) == ("merged", "git", "gitlab", 1, home % (name, 1)),
                  "a request merged by %s reads merged, its source branch %s" % (how, "deleted" if gone else "standing"))
            lines, was = [], _out(tmp, repo, "rev-parse", "origin/main")
            got = _settle(tmp, item, said=lines)["repos"][0]
            b = got["branches"][0]
            check((_out(tmp, repo, "branch", "--show-current"), got["pulled"], b["deleted"] or b["look"] is not None)
                  == ("main", True, True) and _out(tmp, repo, "rev-parse", "main") == was
                  and (b["deleted"] or "delete %s here yourself" % FEAT in "\n".join(lines)),
                  "and is settled by the rule for git's word: gone, or the user reads it and deletes it")
            greeted += 1
    check((_lines(tmp, "gh.log"), len(_lines(tmp, "greet.log"))) == ([], greeted),
          "gh is asked nothing, and the server once for each repository what it is")
    for name, how, kw in (("open", None, {"gone": False}), ("shut", None, {}), ("dev", "--no-ff", {"into": "develop"})):
        item, repo, plan = world(name, how, **kw)
        lines = _ar().report(plan)
        check(said(item) == ("none", "git", "gitlab", 1, home % (name, 1)) and os.path.exists(item["path"])
              and not any(word in " ".join(lines) for word in ("OPEN", "closed without")),
              "one that is not on main is not shown merged, and never open or closed on git's word: " + name)
    # What main holds no longer as it was pushed: the merge is seen in its history, and the branch stays.
    for then, review in (("edit", False), ("revert", False), ("edit", True)):
        name = then + "ed" * review
        item, repo, _ = world(name, "--squash", then=then, review=review)
        check(said(item)[:4] + (item["loose"], item["later"]) == ("merged", "git", "gitlab", 1, True, 0),
              "a squash whose lines main has since changed (%s) is merged all the same" % name)
        lines, heads = [], _out(tmp, repo, "for-each-ref")
        b = _settle(tmp, item, said=lines)["repos"][0]["branches"][0]
        check((b["deleted"], b["look"] and b["look"][0], b["record"], _out(tmp, repo, "rev-parse", FEAT)) == (
              False, 1 if review else None, "kept", item["head"]) and "refs/remotes/origin/" + FEAT in heads and "refs/remotes/origin/" + FEAT in _out(tmp, repo, "for-each-ref"),
              "but nothing of it is deleted: " + name)
        want = "  !1  merged, as git shows it \u2014 kept %s: main does not have its lines as they were pushed. Where %s shows " \
            "it merged with all your commits, or you no longer need them, delete %s here yourself" % (
                FEAT, home % (name, 1), FEAT) if not review else (
                "  !1  merged, as git shows it \u2014 kept %s: its pull request got other commits before it merged, and 1 commit here "
                "is not on main as you pushed it. No other branch or tag holds it. Look at it: git -C ~/%s log -p --cc "
                "origin/main..%s \u2014 it is checked out at ~/%s: once it no longer is, run this command again" % (
                    FEAT, name, FEAT, name))
        check(want in lines and not any("To stop" in line for line in lines), "the user is told what to look at: " + name
              + ("" if want in lines else "\n" + "\n".join(lines)))
    _git(tmp, repo, "checkout", "-q", "main")
    _git(tmp, repo, "branch", "-qf", FEAT, "main")  # cut again where main stands: nothing on it is unmerged
    b = _settle(tmp, _check(tmp)["items"][0])["repos"][0]["branches"][0]
    check((b["deleted"], bool(b["kept"])) == (False, True), "nor where the branch was cut again since")
    _git(tmp, repo, "branch", "-qD", FEAT)
    b = _settle(tmp, _check(tmp)["items"][0])["repos"][0]["branches"][0]
    check((b["record"], "refs/remotes/origin/" + FEAT in _out(tmp, repo, "for-each-ref")) == ("removed", True),
          "once the user has deleted it the record goes, and no ref with it")
    # Main holds what stands under the branch's name, whatever became of the commit that was recorded.
    for name, how, kw in (("byhand", "server", dict(hand=True)), ("nohead", "--squash", dict(
            known=False, review="beside", then="edit"))):
        item = world(name, how, **kw)[0]
        b = _settle(tmp, item)["repos"][0]["branches"][0]
        check((item["state"], item["loose"], b["deleted"] or bool(b["look"])) == ("merged", False, True),
              "a branch whose own lines main holds goes as it did before the looser test: " + name)
    lines, item = [], world("byhandedited", "server", hand=True, then="edit")[0]
    b = _settle(tmp, item, said=lines)["repos"][0]["branches"][0]
    check((item["state"], item["loose"], item["later"], b["deleted"]) == ("merged", True, 0, False)
          and not any("later commit" in line for line in lines), "a commit pushed by hand that merged with it is no later work")
    item, repo, _ = world("undone", "--no-ff", then="revert")
    check(said(item)[:4] + (item["loose"],) == ("merged", "git", "gitlab", 1, False)
          and _settle(tmp, item)["repos"][0]["branches"][0]["deleted"], "a merge commit that was reverted: main holds each "
          "commit by name, so the branch goes")
    # A merge driver of the repository's keeps main's side, whatever the request says.
    repo, bare = _on_gitlab(tmp, "driver")
    _write(os.path.join(repo, ".gitattributes"), "a.txt merge=ours\n")
    _commit(tmp, repo, "a.txt", "top\n")
    _git(tmp, repo, "push", "-q", "origin", "main")
    _git(tmp, repo, "config", "merge.ours.driver", "true")
    _git(tmp, repo, "checkout", "-qb", FEAT)
    _commit(tmp, repo, "a.txt", "mine\n")
    _git(tmp, repo, "push", "-qu", "-o", "merge_request.create", "origin", FEAT)
    head = _out(tmp, repo, "rev-parse", "HEAD")
    _git(tmp, repo, "checkout", "-q", "main")
    _commit(tmp, repo, "a.txt", "theirs\n")
    _git(tmp, repo, "push", "-q", "origin", "main")
    _no_records()
    op.write(_rec(repo_path=repo, host="git.example.com", slug="acme/driver", branch=FEAT, head=head, pr=1, url=None))
    check(_check(tmp)["items"][0]["state"] == "none", "an open request that a merge driver would drop is not shown merged")
    _no_records()
    _git(tmp, repo, "checkout", "-q", FEAT)
    check(_check(tmp, DOCS_PATH=repo)["items"] == [], "nor is its branch where no record names it")
    item = world("found", "--squash", number=False)[0]
    check(said(item)[:4] == ("merged", "git", "gitlab", 1), "a record with no number finds the request by its commit")
    for review in ("more", "amend"):
        item = world(review, "--squash", review=review)[0]
        b = _settle(tmp, item)["repos"][0]["branches"][0]
        check(said(item)[:4] + (item["later"], b["deleted"], b["replaced"], b["ahead"], bool(b["look"])) == (
            "merged", "git", "gitlab", 1, 0, False, True, 1, True), "a request that was changed in review is read at its own last "
              "commit, and what was pushed is no later work, but is counted: " + review)
    repo = world("norecord", "--squash")[1]
    _no_records()
    got = _check(tmp, DOCS_PATH=repo)
    check((got["fallback"], [said(i)[:4] for i in got["items"]]) == (True, [("merged", "git", "gitlab", 1)]),
          "a branch no record names is known by its request")
    # 14 days after the merge the server drops the request's ref, and the pushed commit is all there is to go by.
    for how, review, state in (("--squash", False, "merged"), ("--no-ff", False, "merged"), ("--squash", True, "none")):
        for gone in (True, False):
            name = "old%s%d%d" % (how.strip("-"), review, gone)
            item, repo, _ = world(name, how, gone, review=review, old=True)
            _same(said(item) + (item["dropped"],), (state, "git", "gitlab", 1, home % (name, 1), True),
                  "its ref gone, read off the pushed commit alone: " + name)
            text, lines, was = _read(item["path"]), [], set(_out(tmp, repo, "rev-list", "--all").split())
            _no_records()
            got = _check(tmp, DOCS_PATH=repo)
            _same(([(i["state"], i["pr"]) for i in got["items"]], len(got["skipped"])), (
                [("merged", None)] if (how, review) == ("--squash", False) else [], int(how == "--no-ff")),
                "with no record either, what git shows of the branch itself: " + name)
            _write(item["path"], text)
            _settle(tmp, item, said=lines)
            check(not was - set(_out(tmp, repo, "rev-list", "--all").split()), "and no commit is lost: " + name)
            want = "  !1  git does not show its work on main; most likely it was closed or merged over two weeks ago \u2014 look " \
                "at %s: merge it; or, where it merged with all your commits, or was closed and you no longer need them, delete " \
                "%s here and on origin" % (
                    home % (name, 1), FEAT)
            check((want in lines) == (state == "none"), "what that most likely means is said\n" + "\n".join(lines))
    # A fast-forward leaves the request's own commit at the tip of main, where a branch just cut stands too.
    repo = world("justcut", "--ff-only")[1]
    _no_records()
    _git(tmp, repo, "checkout", "-q", "main")
    _git(tmp, repo, "branch", "-qD", FEAT)
    _git(tmp, repo, "pull", "-q", "--ff-only", "origin", "main")
    _git(tmp, repo, "checkout", "-qb", "docs/new")
    got = _check(tmp, DOCS_PATH=repo)
    _same((got["items"], [s["reason"] for s in got["skipped"]]), ([], [
        "docs/new in %s: the hosting service did not settle it, and git cannot tell a merged branch from one with no commit of its "
        "own" % repo]),
          "a branch just cut there is not that request's, and the skip says why")
    item, repo, _ = world("never", None, number=False)
    _git(tmp, os.path.join(tmp, "remote", "acme", "never.git"), "update-ref", "-d", "refs/merge-requests/1/head")
    check(said(_check(tmp)["items"][0]) == ("none", "git", "gitlab", None, None), "one with no request at all is none")
    item, repo, _ = world("givenup", None)
    _git(tmp, repo, "checkout", "-q", "main")
    _git(tmp, repo, "branch", "-qD", FEAT)
    plan = _check(tmp)
    item = plan["items"][0]
    check(said(item) == ("closed", "git", "gitlab", 1, home % ("givenup", 1)),
          "one whose branch stands nowhere is left to nobody: done with, and not said to be closed")
    lines = []
    b = _settle(tmp, item, said=lines)["repos"][0]["branches"][0]
    check(b["record"] == "removed" and "  !1  git does not show its work on main, and %s stands neither here nor on origin: nothing "
          "is left to do (not named again). %s says whether it merged" % (FEAT, home % ("givenup", 1)) in lines
          and not any("closed" in line for line in lines if "merge request is open" not in line), "it is named once\n" + "\n".join(lines))
    unsure = """
at = dict(m._fo()._which(%r), sure=False)
m._fo()._which = lambda root: at
""" % world("sign", "--squash")[1]
    head = _check(tmp)["items"][0]["head"]
    _gh_says(tmp, dict(_pr(1, FEAT, "OPEN", repo="sign", headRefOid=head), url="https://git.example.com/acme/sign/pull/1"))
    check(said(_check(tmp, patch=unsure)["items"][0])[:3] == ("open", "host", "answered"),
          "where only a ref says that the host is a GitLab, gh is asked first")
    _gh_says(tmp, fail=True)
    check(said(_check(tmp, patch=unsure)["items"][0])[:3] == ("merged", "git", "gitlab"), "and git where gh does not answer")

    # A specs repository there: the push that brings the cleanup branch opens its merge request.
    specs, bare = _on_gitlab(tmp, "specs")
    names = ["%02d.md" % n for n in range(21)]
    for n, name in enumerate(names):
        _write(os.path.join(specs, RESUME, name), _pointer(names[n - 1] if n else "none"))
    _commit(tmp, specs, "notes")
    _git(tmp, specs, "push", "-q", "origin", "main")
    plan, asked = os.path.join(tmp, "plan.json"), len(_lines(tmp, "gh.log"))

    def cleanup():
        """What settle finds of the superseded pointers, off a plan with one merged unit of that folder."""
        _write(plan, json.dumps({"items": [], "specs": dict(EMPTY["specs"], path=specs), "settled": {
            "repos": [], "skipped": []}, "cleanup": _call(tmp, "m._cleanup(sg, plan)", """
plan = {"specs": {"path": %r}, "items": [{"state": "merged", "folder": %r}]}""" % (specs, PRD))}))
        got = json.loads(_read(plan))["cleanup"]
        return got["due"], got["host_answer"], got["pending"]

    check(cleanup() == ({PRD: 20}, "gitlab", None), "a cleanup can be offered there")
    before = _out(tmp, specs, "for-each-ref", "refs/heads"), _out(tmp, specs, "config", "--local", "--list")
    report = _json(tmp, "prune", "--plan", plan)["report"]
    got = json.loads(_read(plan))["cleanup"]["opened"]
    day = CLEANUP + time.strftime("%Y-%m-%d", time.gmtime())
    check((got["branch"], got["pr"], got["url"], got["error"]) == (day, 1, home % ("specs", 1), None)
          and any(got["url"] in line for line in report), "the push opens it")
    said_ = _read(bare, "requests", "1").split("\n")
    check(said_[:3] == [day + " open", "main", "chore: remove 20 superseded resume pointers"]
          and (_out(tmp, specs, "for-each-ref", "refs/heads"), _out(tmp, specs, "config", "--local", "--list")) == before
          and _out(tmp, bare, "diff", "--name-status", "main", day).count("D\t") == 20,
          "into the default branch, with its title, and nothing of the checkout is touched")
    check(cleanup()[1:] == ("gitlab", "%s (%s)" % (day, home % ("specs", 1))), "while that branch stands none is offered")
    _json(tmp, "prune", "--plan", plan)
    check("stands on origin" in json.loads(_read(plan))["cleanup"]["opened"]["error"] and not
          os.path.exists(os.path.join(bare, "requests", "2")), "nor opened")
    _git(tmp, bare, "update-ref", "refs/heads/main", day)
    _git(tmp, specs, "pull", "-q", "--ff-only", "origin", "main")
    for n in range(20):
        _write(os.path.join(specs, RESUME, "1%02d.md" % n), _pointer("1%02d.md" % (n - 1) if n else names[-1]))
    _commit(tmp, specs, "more")
    _git(tmp, specs, "push", "-q", "origin", "main")
    check(cleanup() == ({PRD: 20}, "gitlab", None), "one whose branch still stands once it has merged stops no other")
    # Another container's clean-up, squash-merged, its branch left standing: this clone never had its commit.
    there = os.path.join(tmp, "specs-there")
    _git(tmp, tmp, "clone", "-q", bare, there)
    _git(tmp, there, "checkout", "-qb", CLEANUP + "2026-12-01")
    _commit(tmp, there, "x")
    _git(tmp, there, "push", "-q", "origin", "HEAD")
    _git(tmp, there, "checkout", "-q", "main")
    _git(tmp, there, "merge", "-q", "--squash", CLEANUP + "2026-12-01")
    _git(tmp, there, "commit", "-qm", "squash")
    _git(tmp, there, "push", "-q", "origin", "main")
    _git(tmp, specs, "fetch", "-q", "origin", "main")
    check(cleanup() == ({PRD: 20}, "gitlab", None), "nor one of another clone's, whose commit is fetched to see that")
    # A server that takes no push options.
    _git(tmp, bare, "config", "receive.advertisePushOptions", "false")
    report, was = _json(tmp, "prune", "--plan", plan)["report"], len(os.listdir(os.path.join(bare, "requests")))
    got = json.loads(_read(plan))["cleanup"]["opened"]
    by_hand = "origin takes no push options, so open the merge request by hand: https://git.example.com/acme/specs/-/merge_requests/new?"
    check(got["branch"] and got["branch"] in _out(tmp, bare, "branch", "--list", got["branch"]) and got["error"].startswith(by_hand)
          and got["pr"] is None and any("not cleaned up: " + by_hand in line and "(%s was pushed)" % got["branch"] in line
                                        for line in report)
          and len(os.listdir(os.path.join(bare, "requests"))) == was, "the branch is pushed all the same, and the page that opens "
          "its request is given: %r" % got)
    _git(tmp, bare, "config", "receive.advertisePushOptions", "true")
    check(len(_lines(tmp, "gh.log")) == asked, "and gh was asked nothing of it")


def group_gitlab_says(tmp):
    """after-merge.py on a GitLab origin where glab answers: GitLab's word, as gh's is a GitHub's."""
    _tools(tmp)
    op, home = _op(), "https://git.example.com/acme/%s/-/merge_requests/%d"
    fields = ("state", "evidence", "host_answer", "pr")

    def said(**kw):
        got = _check(tmp, **kw)["items"]
        return tuple(got[0][f] for f in fields) if len(got) == 1 else got

    def asked_of(call):
        """(what <call>() gives, the lines glab was called with by it)."""
        was = len(_lines(tmp, "glab.log"))
        return call(), _lines(tmp, "glab.log")[was:]

    repo, bare = _on_gitlab(tmp, "api")
    _branch(tmp, repo, FEAT)
    head = _out(tmp, repo, "rev-parse", FEAT)
    rec = _rec(repo_path=repo, host="git.example.com", slug="acme/api", branch=FEAT, head=head, pr=None, url=None)
    path = op.write(rec)
    of_name = "api --hostname git.example.com projects/acme%2Fapi/merge_requests?source_branch=" + FEAT.replace("/", "%2F") \
        + "&state=all&scope=all&per_page=100"
    by_number = "api --hostname git.example.com projects/acme%%2Fapi/merge_requests/%d"
    _glab_says(tmp, _mr(3, FEAT))
    got, calls = asked_of(lambda: _check(tmp)["items"][0])
    _same(got, dict(rec, path=path, pr=3, url=home % ("api", 3), state="merged", evidence="host", host_answer="answered",
                    merged_head=OID, later=0, merged_into="main", default="main", default_ref="origin/main", above=False,
                    offline=False, merge_commit="b" * 40, on_origin=True, merged_at="2026-12-22T12:00:00Z", draft=False,
                    loose=False, dropped=False, replaced=False, lacks=None, gitlab=True, folder=None, unit_folder=None),
          "a merged request is one item, its address made from its number and not the one it was printed with")
    _same(calls, [of_name], "asked by the branch's name, once, of origin's own host and project")
    for name, mrs, want in (
            ("open", [_mr(3, FEAT, "opened")], ("open", "host", "answered", 3)),
            ("being merged", [_mr(3, FEAT, "locked")], ("open", "host", "answered", 3)),
            ("closed", [_mr(3, FEAT, "closed")], ("closed", "host", "answered", 3)),
            ("an open one before a newer merged one", [_mr(3, FEAT, "opened"), _mr(9, FEAT)], ("open", "host", "answered", 3)),
            ("else the newest", [_mr(3, FEAT, "closed"), _mr(9, FEAT)], ("merged", "host", "answered", 9)),
            ("none", [], ("none", "host", "answered", None)),
            ("a fork's alone", [_mr(3, FEAT, source_project_id=5)], ("none", "host", "answered", None)),
            ("one whose fork is gone", [_mr(3, FEAT, source_project_id=None)], ("none", "host", "answered", None)),
            ("a fork's that says little", [_mr(3, FEAT), _mr(8, FEAT, "opened", source_project_id=5, sha=None)],
             ("merged", "host", "answered", 3)),
            ("into another branch", [_mr(3, FEAT, target_branch="develop")], ("merged-elsewhere", "host", "answered", 3)),
            ("into one whose name no command may hold", [_mr(3, FEAT, target_branch="rel(1)")],
             ("none", "git", "unsafe-base", None))):
        _glab_says(tmp, *mrs)
        _same(said(), want, "what GitLab says: " + name)
    _glab_says(tmp, _mr(3, FEAT, "opened", draft=True))
    plan = _check(tmp)
    check(plan["items"][0]["draft"] is True and "  !3  OPEN, a draft \u2014 " + home % ("api", 3) in _ar().report(plan)
          and "glab" not in "\n".join(_ar().report(plan)), "a draft is told from a ready one, and nothing is said of git's limits")
    _glab_says(tmp, _mr(3, FEAT, "opened"))
    check("  !3  OPEN \u2014 " + home % ("api", 3) in _ar().report(_check(tmp)), "and an open one is called open, by GitLab's sign")
    for name, made, want in (("a squash and a merge commit", {"squash_commit_sha": "c" * 40}, "b" * 40),
                             ("a squash alone", {"merge_commit_sha": None, "squash_commit_sha": "c" * 40}, "c" * 40),
                             ("a fast-forward, after which none is named", {"merge_commit_sha": None}, None)):
        _glab_says(tmp, _mr(3, FEAT, **made))
        _same(_check(tmp)["items"][0]["merge_commit"], want, "the commit the merge made: " + name)
    for stamp, want in (("2026-12-22T12:00:00Z", "2026-12-22T12:00:00Z"), ("2026-12-23T01:30:00.000+02:00", "2026-12-22T23:30:00Z"),
                        ("2026-12-22T22:30:00.5-0330", "2026-12-23T02:00:00Z")):
        _glab_says(tmp, _mr(3, FEAT, merged_at=stamp))
        _same(_check(tmp)["items"][0]["merged_at"], want, "when it merged, in UTC: " + stamp)
    alone = ("none", "git", "gitlab", None)
    for name, kw in (("a head that is no commit", {"sha": "--force"}), ("one with no head", {"sha": None}),
                     ("a number that is text", {"iid": "3"}), ("a base that is no text", {"target_branch": None}),
                     ("an unknown state", {"state": "done"}), ("a state that is no text", {"state": ["merged"]}),
                     ("a merged one with no time", {"merged_at": None}), ("a time that is none", {"merged_at": "yesterday"}),
                     ("a time no calendar has", {"merged_at": "2026-13-41T00:00:00Z"}),
                     ("a time before all others", {"merged_at": "0001-01-01T00:00:00+14:00"}),
                     ("a merge commit that is none", {"merge_commit_sha": "-x"})):
        _glab_says(tmp, raw=json.dumps([_mr(3, FEAT, **kw)]))
        _same(said(), alone, name + " is no answer")
    for name, raw in (("no JSON", "["), ("no list", "{}"), ("a list of none", "[7]"), ("too deep a one", "[" * 60000),
                      ("another branch's", json.dumps([_mr(3, "feat/other")]))):
        _glab_says(tmp, raw=raw)
        _same(said(), alone, name + " is no answer")
    forks = [_mr(n, FEAT, "opened", source_project_id=5) for n in range(100, 200)]
    for name, mrs, want in (("99 of forks are all there are", forks[1:], ("none", "host", "answered", None)),
                            ("100 can hide one of ours", forks, alone),
                            ("a merged one says what it says", forks[1:] + [_mr(203, FEAT)], ("merged", "host", "answered", 203))):
        _glab_says(tmp, *mrs)
        _same(said(), want, "a list as long as it may be: " + name)

    # A record with a number: found by a commit, it can be another branch's.
    _no_records()
    op.write(dict(rec, pr=7))
    other = _mr(7, "feat/other", "opened")
    for name, mrs, want, calls in (
            ("the number alone is asked about", [_mr(7, FEAT), _mr(9, FEAT, "opened")], ("merged", "host", "answered", 7), 1),
            ("another branch's is not this one's", [other, _mr(5, FEAT)], ("merged", "host", "answered", 5), 2),
            ("nor where this one has none", [other], ("none", "host", "answered", None), 2),
            ("nor is a fork's", [_mr(7, FEAT, "opened", source_project_id=5), _mr(5, FEAT)], ("merged", "host", "answered", 5), 2),
            ("one that was closed can have been replaced", [_mr(7, FEAT, "closed"), _mr(9, FEAT, "opened")],
             ("open", "host", "answered", 9), 2),
            ("or not", [_mr(7, FEAT, "closed")], ("closed", "host", "answered", 7), 2),
            ("one that is gone", [_mr(9, FEAT, "opened")], ("open", "host", "answered", 9), 2),
            ("and has no other: nothing says that there is none", [], ("none", "git", "gitlab", 7), 2)):
        _glab_says(tmp, *mrs)
        got, lines = asked_of(said)
        _same((got, lines), (want, [by_number % 7, of_name][:calls]), "a recorded number: " + name)
    _glab_says(tmp, raw=json.dumps(_mr(8, FEAT)))
    _same(said(), alone[:3] + (7,), "another request's answer is no answer")
    _glab_says(tmp, _mr(7, FEAT, "closed"), fail="list")
    plan, lines = _check(tmp), None
    lines = _ar().report(plan)
    check(tuple(plan["items"][0][f] for f in fields) == ("none", "host", "no-answer", 7) and "  !7  closed without merging, and "
          "whether another pull request replaced it could not be told \u2014 " + home % ("api", 7) in lines and lines[-1]
          == "Next: look at !7, then run /workflows-core:after-merge again", "a closed one, and no word on whether another "
          "replaced it\n" + "\n".join(lines))

    _no_records()
    for n, branch in ((7, FEAT), (8, "feat/two"), (9, "feat/three")):
        op.write(dict(rec, pr=n, branch=branch))
    _glab_says(tmp, _mr(7, FEAT, "closed"), _mr(8, "feat/two", "closed"), _mr(9, "feat/three", "closed"), fail="list")
    _same([tuple(i[f] for f in fields[:3]) for i in _check(tmp)["items"]], [("none", "host", "no-answer")] * 3,
          "one call that fails, where GitLab has answered another, stops nothing")

    # An earlier push's request of the same name.
    _no_records()
    op.write(rec)
    _glab_says(tmp, _mr(3, FEAT, merged_at="2026-12-01T00:00:00Z"))
    _same(said(), ("none", "host", "answered", None), "one that had merged when this push was recorded is not this push's")
    _git(tmp, bare, "update-ref", "refs/merge-requests/3/head", head)
    _glab_says(tmp, _mr(3, FEAT, merged_at="2026-12-01T00:00:00Z", sha=head))
    _same(said(), ("merged", "host", "answered", 3), "save where its own commit is the pushed one")

    # No glab, one with no login there, and one that hangs: git alone, and who is asked how often.
    _branch(tmp, repo, "feat/two")
    op.write(dict(rec, branch="feat/two", head=_out(tmp, repo, "rev-parse", "feat/two")))
    absent, slow = ("m._fo().shutil = type('none', (), {'which': staticmethod(lambda name: None)})\n",
                    "m._fo()._run.__defaults__ = (1, ())\n")
    for name, say, patch, calls in (("not installed", {}, absent, 0), ("no login there", {"fail": True}, None, 1),
                                    ("a hanging one", {"hang": True}, slow, 1)):
        _glab_says(tmp, _mr(3, FEAT), **say)
        plan, lines = asked_of(lambda: _check(tmp, patch=patch))
        _same(([tuple(i[f] for f in fields[:3]) + (i["gitlab"],) for i in plan["items"]], len(lines)),
              ([("none", "git", "gitlab", True)] * 2, calls), "git alone answers, and glab is called no more than is of use: " + name)
        check(sum("glab auth status" in line for line in _ar().report(plan)) == 1 and "TOKEN" not in json.dumps(plan),
              "the report says once what brings GitLab's word: " + name)
    _same(_lines(tmp, "gh.log"), [], "and gh is asked nothing")
    unsure = "at = dict(m._fo()._which(%r), sure=False)\nm._fo()._which = lambda root: at\n" % repo
    _glab_says(tmp, _mr(3, FEAT))
    _gh_says(tmp, fail=True)
    plan, lines = asked_of(lambda: _check(tmp, patch=unsure))
    _same((sorted(i[f] for i in plan["items"] for f in fields[:3]), len(_lines(tmp, "gh.log")), len(lines)),
          (["answered", "answered", "host", "host", "merged", "none"], 1, 2),
          "where only a ref says that it is a GitLab, glab is asked once gh gave no answer, and gh no more")
    _no_records()
    op.write(dict(rec, pr=3))
    _gh_says(tmp, dict(_pr(3, FEAT, "CLOSED", headRefOid=head), url="https://git.example.com/acme/api/pull/3"), fail="list")
    plan, lines = asked_of(lambda: _check(tmp, patch=unsure))
    check(lines == [] and any(line.startswith("  #3  closed without merging, and whether another") for line in _ar().report(plan)),
          "and where gh has answered once it is none, whatever becomes of the next call: %r" % lines)
    _no_records()
    for one in (rec, dict(rec, branch="feat/two", head=None)):
        op.write(one)
    _gh_says(tmp, dict(_pr(3, FEAT, "OPEN", headRefOid=head), url="https://git.example.com/acme/api/pull/3"))
    plan, lines = asked_of(lambda: _check(tmp, patch=unsure))
    _same((sorted((i["state"], i["gitlab"]) for i in plan["items"]), lines), ([("none", False), ("open", False)], []),
          "and not at all where gh answers")


def group_gitlab_merges(tmp):
    """after-merge.py on a GitLab origin where glab answers: each way to merge, from the check to the clean-up. With GitLab's
    word that it merged nothing is left that git alone would clean up."""
    _tools(tmp)
    op, fields = _op(), ("state", "evidence", "host_answer", "pr")

    def world(name, how, then=None, **kw):
        """(the item by git alone, the one once GitLab says how the request merged, the checkout), those of _requested, the
        request's last commit not here where nothing of the checkout's own holds it."""
        _glab_says(tmp, fail=True)
        before, repo, _ = _requested(tmp, name, how, then=then, **kw)
        _git(tmp, repo, "prune", "--expire=now")
        there = os.path.join(tmp, name + "-there")
        made = _out(tmp, there, "rev-parse", "main~1" if then else "main")
        _glab_says(tmp, _mr(1, FEAT, sha=_out(tmp, there, "rev-parse", FEAT),
                            merge_commit_sha=made if how == "--no-ff" else None,
                            squash_commit_sha=made if how == "--squash" else None))
        return before, _check(tmp)["items"][0], repo

    for how in ("--no-ff", "--squash", "--ff-only", "server"):
        for gone, old in ((True, False), (True, True), (False, False)):
            name = "%s-%d%d" % (how.strip("-"), gone, old)
            before, item, repo = world(name, how, gone=gone, old=old)
            lines, was = [], _out(tmp, repo, "rev-parse", "origin/main")
            b = _settle(tmp, item, said=lines)["repos"][0]["branches"][0]
            _same(([item[f] for f in fields], _out(tmp, repo, "branch", "--show-current"), _out(tmp, repo, "rev-parse", "main")),
                  (["merged", "host", "answered", 1], "main", was), "merged by %s, as GitLab says" % name)
            # Where the branch was rebased on the server and still stands there, git refuses.
            left = how == "server" and not gone
            check((b["deleted"], b["record"]) == (not left, "kept" if left else "removed") and any(line.startswith(
                "  !1  merged \u2014 " + ("kept %s: its pull request got other commits before it merged, and 1 commit here is not on "
                                      "main by name." if left else "deleted %s") % FEAT) for line in lines),
                  "its branch is gone, or the user is told: %s\n%s" % (name, "\n".join(lines)))
    # Lines that main has changed since: git alone kept such a branch.
    before, item, repo = world("edited", "--squash", then="edit")
    _same((before["loose"], item["loose"], _settle(tmp, item)["repos"][0]["branches"][0]["deleted"]), (True, False, True),
          "a branch whose lines a later merge touched goes, since GitLab names the commit that merged")
    # Over 14 days after the merge, changed in review and squashed: a commit on top of what was pushed holds that, an amended
    # one does not.
    for review, kept in (("more", False), ("amend", True)):
        before, item, repo = world("late-" + review, "--squash", old=True, review=review)
        lines, here = [], _out(tmp, repo, "cat-file", "-t", item["merged_head"])
        b = _settle(tmp, item, said=lines)["repos"][0]["branches"][0]
        _same((before["state"], before["dropped"], item["state"], here, b["deleted"], b["replaced"], b["ahead"], b["look"]),
              ("none", True, "merged", "", not kept, kept, int(kept), [1, 1] if kept else None),
              "git alone cannot tell by then, and GitLab's word and its commit do, which is fetched by its name: " + review)
        check(any(line.startswith("  !1  merged \u2014 " + (
            "kept %s: its pull request got other commits before it merged, and 1 commit here is not on main as you pushed it"
            if kept else "deleted %s") % FEAT) for line in lines), "and it is said: %s\n%s" % (review, "\n".join(lines)))
        # The request merged before the record was written, by a clock that is off: its commit, not here, holds the pushed one.
        _git(tmp, repo, "prune", "--expire=now")
        with open(os.path.join(tmp, "glab.json"), encoding="utf-8") as fh:
            _glab_says(tmp, *(dict(x, merged_at="2026-12-01T00:00:00Z") for x in json.load(fh)["mrs"]))
        _no_records()
        op.write(dict({f: item[f] for f in op.FIELDS}, pr=None, url=None))
        _same(_check(tmp)["items"][0]["state"], "none" if kept else "merged", "which request is this push's: " + review)
    # The delete cannot be made: the record has to be there for the run that makes it.
    for name, held in (("inuse", "it is checked out at"), ("away", "could not be fetched again before the delete")):
        before, item, repo = world(name, "server")
        _git(tmp, repo, "checkout", "-q", "main")
        if name == "inuse":
            _git(tmp, repo, "worktree", "add", "-q", os.path.join(tmp, "linked"), FEAT)
        else:
            _write(os.path.join(tmp, "ssh-down"), "")
        b = _settle(tmp, item)["repos"][0]["branches"][0]
        check((b["deleted"], b["record"]) == (False, "kept") and held in b["kept"], "%s: %r" % (name, b))
        if name == "inuse":
            _git(tmp, repo, "worktree", "remove", os.path.join(tmp, "linked"))
        else:
            os.unlink(os.path.join(tmp, "ssh-down"))
        b = _settle(tmp, _check(tmp)["items"][0])["repos"][0]["branches"][0]
        _same((b["deleted"], b["record"]), (True, "removed"), "and the next run finishes it: " + name)
    # A server that gives a commit by its ref alone, as git's first protocol has it, and then has dropped the ref.
    for old, kept in ((False, "its pull request got other commits before it merged"),
                      (True, "the merged commit %s cannot be read here, so nothing shows what was merged")):
        before, item, repo = world("byref%d" % old, "--squash", old=old, review="amend")
        _git(tmp, repo, "config", "protocol.version", "0")
        lines = []
        b = _settle(tmp, item, said=lines)["repos"][0]["branches"][0]
        kept = kept % item["merged_head"][:7] if old else kept
        check(b["deleted"] is False and any("merged \u2014 kept %s: %s" % (FEAT, kept) in line for line in lines),
              "a commit that cannot be had by its name, its ref dropped: %d\n%s" % (old, "\n".join(lines)))
    before, item, repo = world("unread", "--squash", old=True, review="beside")
    _git(tmp, repo, "config", "protocol.version", "0")
    _same((_settle(tmp, item)["repos"][0]["branches"][0]["deleted"], _out(tmp, repo, "cat-file", "-t", item["merged_head"])),
          (True, ""), "one whose work main holds goes all the same, by git's own rule")
    before, item, repo = world("reworded", "server")
    _git(tmp, repo, "commit", "-q", "--amend", "-m", "other words")
    lines = []
    b = _settle(tmp, item, said=lines)["repos"][0]["branches"][0]
    check((b["deleted"], b["refused"], b["replaced"]) == (False, True, False) and any(line.startswith(
        "  !1  merged \u2014 kept %s: git shows it merged but would not delete it, and 1 commit here is not on main by name. No other "
        "branch or tag holds it. Look at it: git -C ~/reworded log -p --cc origin/main..%s \u2014 and if" % (FEAT, FEAT))
        for line in lines), "one git refuses to delete, which holds no commit that was pushed\n" + "\n".join(lines))
    # A commit made since the merge.
    before, item, repo = world("since", "--squash")
    _commit(tmp, repo, "more")
    lines = []
    b = _settle(tmp, item, said=lines)["repos"][0]["branches"][0]
    check((b["deleted"], b["ahead"]) == (False, 1) and any("1 later commit on it, not merged" in line for line in lines),
          "a commit made since the merge keeps the branch\n" + "\n".join(lines))
    # Merged there, and nothing recorded here.
    before, item, repo = world("unrecorded", "--ff-only")
    _no_records()
    got = _check(tmp, DOCS_PATH=repo)
    _same((got["fallback"], [tuple(i[f] for f in fields) for i in got["items"]]), (True, [("merged", "host", "answered", 1)]),
          "a branch no record names, merged by a fast-forward, which git alone cannot tell from one just cut")


def group_gitlab_specs(tmp):
    """after-merge.py on a specs repository on a GitLab where glab answers: the session branch's request, and the clean-up's."""
    _tools(tmp)
    home = "https://git.example.com/acme/%s/-/merge_requests/%d"
    specs, bare = _on_gitlab(tmp, "specs")
    _git(tmp, specs, "config", "user.initials", "me")
    _git(tmp, specs, "config", "workflows.sessionBranch", "true")
    _glab_says(tmp, _mr(4, "session/me", "opened"))
    _same(_check(tmp, "--specs", specs)["session_pr"], home % ("specs", 4), "the session branch's open request is named")
    _glab_says(tmp, _mr(4, "session/me", "closed"))
    _same(_check(tmp, "--specs", specs)["session_pr"], None, "and a closed one is not")
    _op().write(_rec(repo_path=specs, host="git.example.com", slug="acme/specs", kind="specs", branch="design/A-1", pr=None, url=None,
                     specs="git.example.com/acme/specs"))
    _glab_says(tmp, hang=True)
    got, calls = _check(tmp, "--specs", specs, patch="m._fo()._run.__defaults__ = (1, ())"), _lines(tmp, "glab.log")[-2:]
    _same(([i["host_answer"] for i in got["items"]], got["session_pr"], ["design" in line for line in calls]),
          (["gitlab"], None, [False, True]), "nor is it asked for where a call for that repository hung")
    _no_records()
    _git(tmp, specs, "config", "--unset", "workflows.sessionBranch")
    names = ["%02d.md" % n for n in range(21)]
    for n, name in enumerate(names):
        _write(os.path.join(specs, RESUME, name), _pointer(names[n - 1] if n else "none"))
    _commit(tmp, specs, "notes")
    _git(tmp, specs, "push", "-q", "origin", "main")
    plan = os.path.join(tmp, "plan.json")

    def cleanup():
        """What settle finds of the superseded pointers, off a plan with one merged unit of that folder, and its lines."""
        got = _call(tmp, "m._cleanup(sg, plan)", """
plan = {"specs": {"path": %r}, "items": [{"state": "merged", "folder": %r}]}""" % (specs, PRD))
        whole = dict(EMPTY, specs=dict(EMPTY["specs"], path=specs), settled={"repos": [], "skipped": []}, cleanup=got)
        _write(plan, json.dumps(whole))
        return (got["due"], got["host_answer"], got["pending"]), "\n".join(_ar().report(whole))

    ours, all_open = CLEANUP + "2026-12-01", "projects/acme%2Fspecs/merge_requests?state=opened&scope=all&per_page=100"
    _glab_says(tmp, _mr(6, ours, "closed"), _mr(8, "feat/x", "opened"), _mr(9, ours, "opened", source_project_id=5))
    was = len(_lines(tmp, "glab.log"))
    _same((cleanup()[0], [line.rpartition(" ")[2] for line in _lines(tmp, "glab.log")[was:]]), (
        ({PRD: 20}, "answered", None), [all_open]), "no clean-up is open: one can be offered")
    _git(tmp, bare, "branch", ours, "main~1")
    there = os.path.join(tmp, "specs-there")
    _git(tmp, tmp, "clone", "-q", bare, there)
    _git(tmp, there, "checkout", "-q", ours)
    _commit(tmp, there, "x")
    _git(tmp, there, "push", "-q", "origin", ours)
    _same(cleanup()[0], ({PRD: 20}, "answered", None), "also beside the branch of one that was closed, which git alone takes for open")
    _glab_says(tmp, _mr(6, ours, "opened"))
    got, report = cleanup()
    check(got == ({PRD: 20}, "answered", home % ("specs", 6)) and "Resume pointers: a cleanup pull request is open already \u2014 "
          + home % ("specs", 6) in report, "beside an open one none is, and it is named: %r\n%s" % (got, report))
    _json(tmp, "prune", "--plan", plan)
    got = json.loads(_read(plan))["cleanup"]["opened"]
    check(got["branch"] is None and "a cleanup pull request is open already: " + home % ("specs", 6) in got["error"], "nor opened")
    for name, say in (("as many open ones as are read", [_mr(n, "feat/%d" % n, "opened") for n in range(10, 110)]),
                      ("one with no branch", [_mr(6, None, "opened")])):
        _glab_says(tmp, raw=json.dumps(say))
        _same(cleanup()[0], ({PRD: 20}, "gitlab", ours), "git's own test where GitLab does not settle it: " + name)
    _glab_says(tmp, _mr(6, ours, "closed"))
    cleanup()
    _json(tmp, "prune", "--plan", plan)
    got = json.loads(_read(plan))["cleanup"]["opened"]
    check((got["error"], got["pr"], got["url"]) == (None, 1, home % ("specs", 1)) and got["branch"] in _out(tmp, bare, "branch"),
          "the push opens the request, as where git alone answers: %r" % got)
    _same(_lines(tmp, "gh.log"), [], "and gh was asked nothing of any of it")


def group_check_fallback(tmp):
    """after-merge.py check, where no record can be checked: the known sets, and nothing else."""
    _tools(tmp)
    specs, api, docs, arch = (_clone(tmp, name) for name in ("specs", "api", "docs", "arch"))
    prd = os.path.join(specs, "specifications", "PRD-PRD-12-orders")
    _write(os.path.join(prd, "prd.md"), "---\nkind: prd\nkey: PRD-12\n---\n")
    epic = os.path.join(prd, "EPIC-PRD-12-3-intake")
    _write(os.path.join(epic, "epic.md"), "---\nkind: epic\nkey: PRD-12-3\n---\n")
    block = "# Implementation\n\n- repo: api\n  branch: feat/outside\n\n"
    for command, repo, branch in (("implement", "api", "feat/PRD-12-3-x   # note"), ("fix", "api", "feat/open"),
                                  ("implement", "web", "feat/other-repo"), ("implement", "api", "--upload-pack=x"),
                                  ("implement", "api", "feat/gone")):
        block += ("## 2026-12-01 \u2014 /%s\n- repo:    %s\n  branch:  %s\n  base:    main\n  commit:  abc1234\n\n"
                  % (command, repo, branch))
    _write(os.path.join(epic, "implementation.md"), block)
    _write(os.path.join(prd, "brd", "source", "implementation.md"),
           "## 2026-12-01 \u2014 /implement\n- repo: api\n  branch: feat/quoted\n")
    _commit(tmp, specs, "notes")
    for branch in ("design/PRD-12-x", "spec/PRD-12-3-y", "ard/PRD-9-z", "feat/mine"):
        _branch(tmp, specs, branch)
    for branch in ("feat/PRD-12-3-x", "feat/open", "feat/other-repo", "feat/outside", "feat/quoted", "feat/unknown"):
        _branch(tmp, api, branch)
    _git(tmp, api, "checkout", "-q", "feat/unknown")
    _branch(tmp, docs, "docs/PRD-12-page")
    _branch(tmp, docs, "docs/not-stood-on")
    _git(tmp, docs, "checkout", "-q", "docs/PRD-12-page")
    _branch(tmp, arch, "adr/proposal")
    _git(tmp, arch, "checkout", "-q", "adr/proposal")
    prs = [_pr(1, "design/PRD-12-x", repo="specs"), _pr(2, "spec/PRD-12-3-y", "OPEN", repo="specs"),
           _pr(3, "ard/PRD-9-z", repo="specs"), _pr(4, "feat/mine", repo="specs"), _pr(5, "feat/open", "OPEN")]
    prs += [_pr(n, b) for n, b in enumerate(("feat/PRD-12-3-x", "feat/other-repo", "feat/outside", "feat/quoted",
                                             "feat/unknown", "feat/gone"), 10)]
    prs += [_pr(20, "docs/PRD-12-page", repo="docs"), _pr(21, "docs/not-stood-on", repo="docs"),
            _pr(22, "adr/proposal", repo="arch")]
    _gh_says(tmp, *prs)
    env = {"DOCS_PATH": docs, "ARCHITECTURE_REPO_PATH": arch}

    def found(*args, **kw):
        got = _check(tmp, "--specs", specs, *args, **kw)
        return {i["branch"]: i for i in got["items"]}, got

    items, got = found("--cwd", api, **env)
    check(sorted(items) == ["adr/proposal", "ard/PRD-9-z", "design/PRD-12-x", "docs/PRD-12-page", "feat/PRD-12-3-x"]
          and got["fallback"] is True and got["skipped"] == [],
          "only merged branches of the three known sets; an unknown feat/ branch is never a candidate")
    _same((got["here"], found("--cwd", tmp, **env)[1]["here"]), ("api", None), "and which repository was looked in is kept")
    check({b: (i["kind"], i["key"], i["command"]) for b, i in items.items()} == {
        "adr/proposal": ("architecture", None, None), "ard/PRD-9-z": ("specs", None, None),
        "design/PRD-12-x": ("specs", "PRD-12", None), "docs/PRD-12-page": ("docs", "PRD-12", None),
        "feat/PRD-12-3-x": ("code", "PRD-12-3", "/dev-workflows:implement")},
          "each with its kind and the key it is known by")
    check({i["specs"] for i in items.values()} == {"github.com/acme/specs"}, "each of --specs' own")
    check(all(set(i) == set(_op().FIELDS) | {"path", "state", "evidence", "merged_head", "later",
                                             "merged_into", "default",
                                             "default_ref", "above", "offline", "host_answer", "merge_commit", "on_origin",
                                             "folder", "unit_folder", "merged_at", "draft", "loose", "dropped",
                                             "replaced", "lacks", "gitlab"}
              and i["path"] is None
              for i in items.values()), "a fallback item has an item's shape and no path")
    check(sorted(found("--cwd", api, "--key", "PRD-12", **env)[0]) == ["design/PRD-12-x", "docs/PRD-12-page",
                                                                       "feat/PRD-12-3-x"], "--key keeps the unit's")
    check(sorted(found("--cwd", api, "--key", "PRD-9", **env)[0]) == ["ard/PRD-9-z"],
          "a key given is known, though no folder holds it")
    check(sorted(found("--cwd", tmp)[0]) == ["ard/PRD-9-z", "design/PRD-12-x"], "a cwd that is no checkout gives none")
    check("docs/PRD-12-page" not in found("--cwd", docs)[0],
          "an unmarked checkout is not known to be a docs repository")
    _write(os.path.join(docs, ".dev-workflows", "docs-profile.yml"), "x: 1\n")
    check("docs/PRD-12-page" in found("--cwd", docs)[0], "one with a docs profile is")
    _git(tmp, docs, "tag", "docs/PRD-12-page")
    check("docs/PRD-12-page" in found("--cwd", docs)[0], "nor does a tag of its name hide the branch stood on")
    _git(tmp, docs, "checkout", "-q", "main")
    _git(tmp, docs, "tag", "main")
    items, got = found("--cwd", docs)
    check("main" not in items and got["skipped"] == [], "the default branch is no candidate")

    dev = _develop(tmp, "dev")
    _git(tmp, dev, "checkout", "-qb", "docs/page")
    _git(tmp, os.path.join(tmp, "remote", "acme", "dev.git"), "symbolic-ref", "HEAD", "refs/heads/nowhere")
    _gh_says(tmp, _pr(30, "docs/page", base="develop", repo="dev"))
    items, got = found("--cwd", tmp, DOCS_PATH=dev)
    check(items == {} and [x["fix"] for x in got["skipped"]] == [NO_DEFAULT.format(dev)],
          "a checkout whose default cannot be told is named")

    landed = os.path.join(tmp, "landed")
    _git(tmp, tmp, "clone", "-q", "git@github.com:acme/specs.git", landed)
    _write(os.path.join(landed, "specifications", "PRD-PRD-7-x", "implementation.md"),
           "## 2026-12-01 \u2014 /implement\n- repo: api\n  branch: feat/unknown\n")
    _commit(tmp, landed, "notes")
    _git(tmp, landed, "push", "-q", "origin", "HEAD:main")
    times = dict(zip((3, 1, 10, 14), ("10", "09", "08", "11")))
    _gh_says(tmp, *[dict(pr, closedAt="2026-12-22T%s:00:00Z" % times.get(pr["number"], "07")) for pr in prs])
    items, got = found("--cwd", api)
    check(list(items) == ["feat/PRD-12-3-x", "design/PRD-12-x", "ard/PRD-9-z", "feat/unknown"],
          "a branch origin's default branch records counts though the checkout is behind, and they stand as they merged")
    _git(tmp, specs, "pull", "-q", "--rebase", "origin", "main")

    _branch(tmp, specs, "design/PRD-12-squashed", merged=True)
    _branch(tmp, specs, "design/PRD-12-true")
    _git(tmp, specs, "merge", "-q", "--no-ff", "-m", "merge", "design/PRD-12-true")
    _git(tmp, specs, "push", "-q", "origin", "main")
    _git(tmp, specs, "branch", "design/PRD-12-fresh")
    _gh_says(tmp, fail=True)
    items, got = found("--cwd", tmp)
    check(list(items) == ["design/PRD-12-squashed"]
          and sorted(x["reason"].split(" ")[0] for x in got["skipped"])
          == ["design/PRD-12-fresh", "design/PRD-12-true"],
          "on git's word alone, a branch that may hold no commit of its own is left out, and named")


FEAT = "feat/A-1-x"


def _out(tmp, repo, *args):
    r = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True, env=_env(tmp))
    return r.stdout.strip()


def _read(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as fh:
        return fh.read()


def _merged(tmp, name, extra=0, work=None):
    """_clone's checkout standing on FEAT, one commit (<work>'s, or a.txt), pushed as pull request 7 and squash-merged
    on origin's main, the local main left behind; with <extra> commits made on it since. And the merged head."""
    repo = _clone(tmp, name)
    _git(tmp, repo, "checkout", "-qb", FEAT)
    (work or (lambda: _commit(tmp, repo, "a.txt")))()
    _git(tmp, repo, "push", "-q", "origin", FEAT, "HEAD:refs/pull/7/head")
    head = _out(tmp, repo, "rev-parse", "HEAD")
    _git(tmp, repo, "checkout", "-q", "main")
    _git(tmp, repo, "merge", "-q", "--squash", FEAT)
    _git(tmp, repo, "commit", "-qm", "squash")
    _git(tmp, repo, "push", "-q", "origin", "main")
    _git(tmp, repo, "reset", "-q", "--hard", "HEAD~1")
    _git(tmp, repo, "checkout", "-q", FEAT)
    for n in range(extra):
        _commit(tmp, repo, "later%d" % n)
    return repo, head


def _planning(repo, head, pushed=None, **kw):
    """The item check prints for pull request 7 of FEAT merged at <head>, or by git's word alone where that is None,
    <kw> laid over it; its record is written, of the commit <pushed>, <head> where that is not given."""
    name = os.path.basename(repo)
    rec = _rec(repo_path=repo, slug="acme/" + name, pr=7, url=URL % (name, 7), **({"head": pushed or head} if pushed or head else {}))
    rec.update({k: v for k, v in kw.items() if k in rec})
    return dict(rec, **dict({"path": _op().write(rec), "state": "merged", "evidence": "host" if head else "git",
                             "host_answer": "answered" if head else "no-answer", "merged_head": head,
                             "later": 0, "merged_into": "main",
                             "default": "main", "default_ref": "origin/main", "above": False, "offline": False},
                            **({"merge_commit": OID} if head else {}), **kw))  # a plan an earlier check made has none


# A patch of _settle's: session-branch.py's git takes nothing back of a move that broke off, as where its time was over.
GAVE_UP = "m._sg().sb._took_back = lambda *args: [(None, 'a file could not be put back')]\n"


def _settle(tmp, *items, specs=None, said=None, **kw):
    """What settle did with a plan of <items>, off the plan it saved; its report goes into the list <said>."""
    path = os.path.join(tmp, "plan.json")
    plan = {"items": [dict({"folder": None, "unit_folder": None}, **i) if isinstance(i, dict) else i for i in items]}
    _write(path, json.dumps(dict(plan, specs=dict(EMPTY["specs"], path=specs))))
    report = _json(tmp, "settle", "--plan", path, **kw)["report"]
    if said is not None:
        said += report
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)["settled"]


def _worded(entry):
    """A repo's entry with "" for each reason that is null, so that a check can look for a word in it."""
    return dict(entry, stayed=entry["stayed"] or "", pull_error=entry["pull_error"] or "",
                branches=[dict(b, kept=b["kept"] or "") for b in entry["branches"]])


def _submodules_kept(tmp, settle):
    """group_settle's states of a submodule under submodule.recurse, by which git switch would write into one: whatever
    stands there, each file and each commit of it is there after the run."""
    allow, made = ("-c", "protocol.file.allow=always"), [0]

    def there(root):
        """What stands in the submodule out of <root> and in the one within it: each file, and HEAD's commit."""
        held = {}
        for at in (os.path.join(root, "out"), os.path.join(root, "out", "in")):
            held[at] = _out(tmp, at, "rev-parse", "HEAD")
            for folder, _, names in os.walk(at):
                held.update({os.path.join(folder, name): _read(folder, name) for name in names if name != ".git"})
        return held

    def run(change, ignore=None, recurse="true", on=FEAT, moved=True):
        """(where the checkout stands after settle, why it stayed, its notes, whether all that stood in the submodules does)
        for a merged branch, main having moved the submodule on since where <moved>, and <change>(out, out/in) made there."""
        made[0] += 1
        name = "sub%d" % made[0]
        inner, outer = (_repo(tmp, name + part) for part in ("-inner", "-outer"))
        for repo in (inner, outer):
            _git(tmp, repo, "checkout", "-qb", "main")
            _write(os.path.join(repo, "kept.txt"), "as it was\n")
        _commit(tmp, inner, "l.txt", "one\n")
        _git(tmp, outer, *allow, "submodule", "add", "-q", inner, "in")
        _commit(tmp, outer, "l.txt", "one\n")
        first = _out(tmp, outer, "rev-parse", "HEAD")
        for repo in (inner, outer):  # the next commit of each leaves kept.txt alone
            _commit(tmp, repo, "l.txt", "two\n")
        _git(tmp, outer, "update-index", "--cacheinfo", "160000,%s,in" % _out(tmp, inner, "rev-parse", "HEAD"))
        _git(tmp, outer, "commit", "-qm", "in moved on")
        second = _out(tmp, outer, "rev-parse", "HEAD")
        repo = _clone(tmp, name)
        _git(tmp, repo, *allow, "submodule", "add", "-q", outer, "out")
        if ignore:
            _git(tmp, repo, "config", "-f", ".gitmodules", "submodule.out.ignore", ignore)
            _git(tmp, repo, "add", ".gitmodules")

        def pin(commit):
            _git(tmp, repo, "update-index", "--cacheinfo", "160000,%s,out" % commit)
            _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "out")
            return _out(tmp, repo, "rev-parse", "HEAD")

        pin(first)
        _git(tmp, repo, *allow, "submodule", "update", "--init", "--recursive", "-q")
        _git(tmp, repo, "push", "-q", "origin", "main")
        _git(tmp, repo, "checkout", "-qb", FEAT)
        _commit(tmp, repo, "a.txt")
        head = _out(tmp, repo, "rev-parse", "HEAD")
        _git(tmp, repo, "push", "-q", "origin", FEAT, "HEAD:refs/pull/7/head")
        _git(tmp, repo, "push", "-q", "origin", "%s:main" % (pin(second) if moved else head))
        _git(tmp, repo, "update-ref", "refs/heads/" + FEAT, head)
        _git(tmp, repo, "reset", "-q")
        names = [_out(tmp, repo, "rev-parse", ref + ":out") for ref in ("origin/main", FEAT)] + [
            _out(tmp, repo, "ls-files", "-s", "out").split()[1], _out(tmp, os.path.join(repo, "out"), "rev-parse", "HEAD")]
        if names != [second if moved else first, first, first, first]:
            raise AssertionError("the world is not the one meant: %r" % names)
        if on != FEAT:
            _git(tmp, repo, "checkout", "-q", on)
        change(os.path.join(repo, "out"), os.path.join(repo, "out", "in"))
        _git(tmp, repo, "config", "submodule.recurse", recurse)
        was = there(repo)
        s, _, now, _, _ = settle(repo, head)
        return now, s["stayed"], s["notes"], there(repo) == was

    def edit(outer, inner):
        _write(os.path.join(outer, "kept.txt"), "hours of work\n")

    def deep(outer, inner):
        _write(os.path.join(inner, "kept.txt"), "hours of work\n")

    def new(outer, inner):
        _write(os.path.join(outer, "new.txt"), "hours of work\n")

    def commit(outer, inner):
        _git(tmp, outer, "checkout", "-q", "--detach")
        _commit(tmp, outer, "own.txt")

    def deepest(outer, inner):
        _git(tmp, inner, "checkout", "-q", "--detach")
        _commit(tmp, inner, "own.txt")

    def none(outer, inner):
        pass

    def written(at):
        """A file that a filter driver covers is written, and holds other bytes than git has stored: no read tells whether it
        changed, since none runs the filter."""
        _driver(tmp, at)
        folder = _out(tmp, at, "rev-parse", "--absolute-git-dir")
        _write(os.path.join(folder, "info", "attributes"), "kept.txt filter=turn\n")
        _write(os.path.join(at, "kept.txt"), "hours of work\n")

    def untold(outer, inner):
        written(outer)

    def untolddeep(outer, inner):
        written(inner)

    kept = "with submodule.recurse on every file and commit of a submodule is as it was: "
    behind = "out, a submodule, still stands where it stood, and main names another commit"
    for change in (none, new, edit, commit, deep, deepest, untolddeep):
        now, stayed, notes, same = run(change, "all")
        check(same, kept + change.__name__)
        _same((now, stayed, notes), ("main", "", [
            behind + ". What stands there alone could be lost by moving it, so save that first"]), "what that leaves behind is "
            "named, and no command, which could take it: " + change.__name__)
    for change, ignore in ((edit, "dirty"), (new, None)):
        now, _, notes, same = run(change, ignore)
        check((now, len(notes), same) == ("main", 1, True), kept + "%s, ignore = %s" % (change.__name__, ignore))
    now, stayed, _, same = run(edit)
    _same((now, stayed, same), (FEAT, "uncommitted changes on %s: out" % FEAT, True), "and what the repository's own setting "
          "shows stops the switch as ever")
    for change in (untold, untolddeep):
        now, stayed, _, same = run(change)
        _same((now, stayed, same), (
            FEAT, "it cannot be told whether out has changed: it goes through a filter, such as git-lfs, which this run does not "
                  "start", True), "and what no read tells of a submodule, or of one within it, is "
              "not taken for clean: " + change.__name__)
    now, _, notes, same = run(edit, "all", on="main")
    check((now, len(notes), same) == ("main", 1, True), kept + "main itself moved on")
    _same(run(none, "all", moved=False)[2] + run(none, "all", recurse="false")[2], [], "nothing is said where main names the "
          "same commit, or where the user never asked git to move one")
    repo = os.path.join(tmp, "sub%d" % (made[0] - 1))
    got = [_call(tmp, "m._recurses(sg, %r)" % at) for at in (repo, os.path.join(tmp, "sub%d" % made[0]))]
    _same(got, [True, False], "a command that leaves the branch says --no-recurse-submodules in the first alone")


def group_settle(tmp):
    """after-merge.py settle: the switch, the pull and the delete."""
    _tools(tmp)

    def settle(repo, head, *more, patch=None, **kw):
        """(the repo's entry, its first branch's, HEAD's branch, FEAT's tip or "", whether FEAT's record stands)"""
        item = _planning(repo, head, **kw)
        got = _settle(tmp, item, *more, patch=patch)
        if len(got["repos"]) != 1:
            raise AssertionError("no one repository: %r" % got)
        entry = _worded(got["repos"][0])
        return (entry, entry["branches"][0], _out(tmp, repo, "branch", "--show-current"),
                _out(tmp, repo, "rev-parse", "-q", "--verify", "refs/heads/" + FEAT), os.path.exists(item["path"]))

    repo, head = _merged(tmp, "plain")
    _write(os.path.join(repo, "untracked"), "mine\n")
    calls = len(_lines(tmp, "ssh.log"))
    s, b, on, tip, rec = settle(repo, head)
    check((on, s["switched"], s["stayed"], s["pulled"], b["deleted"], tip, rec)
          == ("main", True, "", True, True, "", False)
          and _out(tmp, repo, "rev-parse", "main") == _out(tmp, repo, "rev-parse", "origin/main"),
          "off the merged branch, pulled, deleted, and the record gone; an untracked file does not stop it")
    check(s == {"repo_path": repo, "kind": "code", "switched": True, "stayed": "", "stopped": False, "way": None,
                "default_at": None, "pulled": True, "pull_error": "", "notes": [], "branches": [
                    {"branch": FEAT, "deleted": True, "kept": "", "ahead": 0, "look": None, "record": "removed",
                     "session": False, "at": None, "replaced": False, "refused": False, "first": None, "held": None,
                     "elsewhere": False}]},
          "a repo's entry has its shape")
    check(len(_lines(tmp, "ssh.log")) == calls + 1, "a repository is pulled once, and nothing else is asked of it")
    s, b, on, tip, rec = settle(repo, head)
    check((on, s["switched"], s["pulled"], b["deleted"], b["kept"], rec) == ("main", False, True, False, "", False),
          "a branch already gone takes its record with it, and a checkout on the default is pulled")

    repo, head = _merged(tmp, "later", extra=1)
    s, b, on, tip, rec = settle(repo, head)
    check((on, b["deleted"], b["ahead"], bool(b["kept"]), bool(tip), rec, FEAT in s["stayed"], s["stopped"],
           b["record"]) == (FEAT, False, 1, True, True, False, True, False, "removed"),
          "a commit made after the merge keeps the branch and the checkout on it")
    _git(tmp, repo, "checkout", "-q", "main")
    s, b, on, tip, rec = settle(repo, head)
    check((s["pulled"], b["deleted"], b["ahead"], bool(tip)) == (True, False, 1, True), "and keeps it from main too")

    repo, head = _merged(tmp, "pullref")
    bare = os.path.join(tmp, "remote", "acme", "pullref.git")
    there = _out(tmp, bare, "commit-tree", "-p", head, "-m", "theirs", head + "^{tree}")
    s, b, on, tip, rec = settle(repo, there)
    check((on, b["deleted"], bool(b["kept"]), b["ahead"], bool(tip), rec, s["stopped"], b["record"])
          == (FEAT, False, True, 0, True, True, False, "kept"),
          "a merged head nobody can read keeps the branch, its record and the checkout")
    _git(tmp, bare, "update-ref", "refs/pull/7/head", there)
    _git(tmp, repo, "checkout", "-qb", "feat/other")  # no pull, which writes FETCH_HEAD itself
    s, b, on, tip, rec = settle(repo, there)
    check((b["deleted"], tip) == (True, "") and there not in _out(tmp, repo, "for-each-ref")
          and not os.path.exists(os.path.join(repo, ".git", "FETCH_HEAD")),
          "containment is read from refs/pull/<n>/head, and no ref to it stays")

    repo, head = _merged(tmp, "standing")
    _git(tmp, repo, "checkout", "-qb", "feat/other")
    _write(os.path.join(repo, "a.txt"), "changed\n")
    s, b, on, tip, rec = settle(repo, head)
    check((on, s["switched"], s["pulled"], b["deleted"], "feat/other" in s["stayed"], s["stopped"],
           _read(repo, "a.txt")) == ("feat/other", False, None, True, True, False, "changed\n"),
          "another branch is never left, and nothing pulled")
    _git(tmp, repo, "checkout", "-q", "--detach")
    s = settle(repo, head)[0]
    check((bool(s["stayed"]), s["pulled"], s["stopped"]) == (True, None, False), "nor is a detached HEAD")

    repo, head = _merged(tmp, "dirty")
    for name, how in (("an uncommitted change", ()), ("a staged one", ("add", "a.txt"))):
        _write(os.path.join(repo, "a.txt"), "changed\n")
        if how:
            _git(tmp, repo, *how)
        s, b, on, tip, rec = settle(repo, head)
        check((on, s["pulled"], b["deleted"], bool(tip), rec, "a.txt" in s["stayed"], s["stopped"], b["record"],
               _read(repo, "a.txt")) == (FEAT, None, False, True, True, True, True, "kept", "changed\n"),
              name + " stops the switch, and is named")
        check(s["way"] == "put them aside, or commit them on another branch", "and no commit goes on a merged branch")

    repo, head = _merged(tmp, "busy")
    _git(tmp, repo, "checkout", "-q", "main")
    main = _out(tmp, repo, "rev-parse", "main")
    for start, stop in ((("merge", "-q", "--no-ff", "--no-commit", FEAT), ("merge", "--abort")),
                        (("bisect", "start"), ("bisect", "reset"))):
        _git(tmp, repo, *start)
        s, b, on, tip, rec = settle(repo, head)
        check((s["pulled"], b["deleted"], bool(tip), rec, "in progress" in s["stayed"], s["stopped"],
               _out(tmp, repo, "rev-parse", "main")) == (None, False, True, True, True, True, main),
              "a %s in progress: nothing moves" % start[0])
        _git(tmp, repo, *stop)

    repo, head = _merged(tmp, "trees")
    _git(tmp, repo, "branch", "feat/two", FEAT)
    other = os.path.join(tmp, "trees-main")
    _git(tmp, repo, "worktree", "add", "-q", other, "main")
    gone = _planning(repo, head, branch="feat/gone")
    s, b, on, tip, rec = settle(repo, head, _planning(repo, head, branch="feat/two"), gone)
    check((on, s["switched"], s["pulled"], other in s["stayed"], bool(b["kept"]), bool(tip), rec,
           "main" in s["stayed"], s["stopped"]) == (FEAT, False, False, True, True, True, True, True, True)
          and not s["branches"][1]["deleted"] and os.path.exists(gone["path"]),
          "the default branch in another worktree: that is said, and nothing moved or deleted")
    s, b, on, tip, rec = settle(other, head, slug="acme/trees")
    check((s["pulled"], b["kept"], bool(tip), rec) == (  # the main worktree, which cannot be removed
        True, "it is checked out at %s: once it no longer is, run this command again" % repo, True, True),
          "a branch checked out in another worktree is kept, and the worktree named")

    # A branch made in a linked worktree, the main checkout on the default branch: no run there can ever switch to it. So the
    # report says what to do, and the record goes on to the checkout that stays, from which the next run deletes the branch.
    goes = "with it go the files git ignores there, what git status does not show, what was committed there on no branch and, " \
        "where it has submodules, all that is in it, their repositories too"
    for name, start, off in (("linked", "tree", ("worktree", "remove", "TREE")), ("linked2", "tree", None),
                             ("linked3", "repo", ("worktree", "remove", "TREE"))):
        repo, head = _merged(tmp, name)
        _git(tmp, repo, "checkout", "-q", "main")
        tree = os.path.join(tmp, name + " it's a tree")
        _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
        _write(os.path.join(tree, "mine.txt"), "mine\n")
        shutil.rmtree(_op().folder(), ignore_errors=True)
        item = _planning(tree if start == "tree" else repo, head, slug="acme/" + name)
        _gh_says(tmp, _pr(7, FEAT, repo=name, headRefOid=head))

        def run():
            """The report of a whole run, check and settle, on the records alone; and the checkout that the record names."""
            said = _json(tmp, "check")
            report = "\n".join(_json(tmp, "settle", "--plan", said["plan"])["report"])
            return report, next((r["repo_path"] for r in _op().read_all()[0]), None)

        report, at = run()
        if start == "tree":
            line = "take %s off ~/%s, or remove that worktree, though %s" % (FEAT, os.path.basename(tree), goes)
            check("code  ~/%s \u2014 nothing cleaned up: main is checked out in another worktree, ~/%s; %s\n" % (
                os.path.basename(tree), name, line) in report and "Next: %s, then run /workflows-core:after-merge again" % line
                in report and "To stop hearing" not in report, "what stands in the way is said in words: " + report)
        else:
            check("kept %s: it is checked out at ~/%s: once it no longer is, run this command again. If you remove that worktree, "
                  "%s\n" % (FEAT, os.path.basename(tree), goes) in report, "from the other checkout too: " + report)
        _same((at, _out(tmp, tree, "branch", "--show-current"), os.path.exists(os.path.join(tree, "mine.txt"))), (
            repo, FEAT, True), "nothing there is touched, and the record names the checkout that stays")
        os.unlink(os.path.join(tree, "mine.txt"))
        _git(tmp, repo, *(tree if x == "TREE" else x for x in off)) if off else _git(tmp, tree, "checkout", "-qb", "feat/next")
        report, at = run()
        check("#7  merged \u2014 deleted " + FEAT in report and "~/%s \u2014 on main, up to date" % name in report, "and the next "
              "run deletes the branch itself, %s: %s" % ("the worktree removed" if off else "on another branch there", report))
        _same((_out(tmp, repo, "branch", "--list", FEAT), at), ("", None), "which is gone, its record too")

    # Each record that names the worktree goes on, whatever became of its branch or its request.
    second = "feat/A-2-y"
    for name, state in (("both", "MERGED"), ("waits", "OPEN")):
        repo, head = _merged(tmp, name)
        _git(tmp, repo, "checkout", "-q", "main")
        tree = repo + "-3"
        _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
        shutil.rmtree(_op().folder(), ignore_errors=True)
        for pr, branch in ((7, FEAT), (8, second)):
            _op().write(_rec(repo_path=tree, slug="acme/" + name, branch=branch, pr=pr, url=URL % (name, pr), head=head))
        _gh_says(tmp, _pr(7, FEAT, repo=name, headRefOid=head), _pr(8, second, state, repo=name, headRefOid=head))
        report, _ = run()
        _same((sorted((r["branch"], r["repo_path"]) for r in _op().read_all()[0]), "removed: " in report), (
            [(FEAT, repo), (second, repo)], False), "two pushed from one worktree, the second %s: %s" % (
                state.lower(), report))
        _git(tmp, repo, "worktree", "remove", tree)
        report, _ = run()
        check("deleted " + FEAT in report and "Not here" not in report, "and the next run finds them: " + report)
    # A bare repository, which holds no checkout, with a worktree of each branch.
    repo, head = _merged(tmp, "hull")
    url, bare = _out(tmp, repo, "remote", "get-url", "origin"), os.path.join(tmp, "hull-bare")
    _git(tmp, tmp, "clone", "-q", "--bare", url, bare)
    _git(tmp, bare, "config", "remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*")
    _git(tmp, bare, "fetch", "-q", "origin")
    _git(tmp, bare, "remote", "set-head", "origin", "main")
    for end, branch in (("-m", "main"), ("-f", FEAT)):
        _git(tmp, bare, "worktree", "add", "-q", bare + end, branch)
    _git(tmp, bare + "-f", "commit", "-q", "--allow-empty", "-m", "nothing")  # which keeps the branch for a look
    shutil.rmtree(_op().folder(), ignore_errors=True)
    _op().write(_rec(repo_path=bare + "-f", slug="acme/hull", pr=7, url=URL % ("hull", 7), head=head))
    _gh_says(tmp, _pr(7, FEAT, repo="hull", headRefOid=head))
    report, at = run()
    check("Look at it: git -C " in report and at == bare + "-m", "the record goes on to a worktree that is one, not to the bare "
          "repository: %s, %s" % (at, report))
    shutil.rmtree(_op().folder(), ignore_errors=True)

    _submodules_kept(tmp, settle)
    repo, head = _merged(tmp, "mainaway")
    _git(tmp, repo, "worktree", "add", "-q", os.path.join(tmp, "mainaway-main"), "main")
    s = settle(repo, head)[0]
    _same(s["way"], "take main off ~/mainaway-main", "the main worktree is not removed")

    def rebasing(where, base):
        _out(tmp, where, "rebase", "--exec", "false", base)  # stops there, HEAD detached

    def bisecting(where, _):
        _git(tmp, where, "bisect", "start")
        _git(tmp, where, "checkout", "-q", "--detach")

    for how, over in ((rebasing, ("rebase", "--continue")), (bisecting, ("bisect", "reset"))):
        repo, head = _merged(tmp, how.__name__)
        _git(tmp, repo, "config", "fetch.prune", "true")
        other = os.path.join(tmp, how.__name__ + "-other")
        _git(tmp, repo, "worktree", "add", "-q", other, "main")
        main = _out(tmp, repo, "rev-parse", "main")
        how(other, "--root")
        s, b, on, tip, rec = settle(repo, head)
        check((_out(tmp, repo, "rev-parse", "main"), on, s["pulled"], bool(s["pull_error"]), bool(s["stayed"]),
               b["deleted"], rec) == (main, FEAT, False, True, True, False, True)
              and not raises(subprocess.CalledProcessError, _git, tmp, other, *over),
              "a default another worktree is %s is not moved, and that goes on" % how.__name__)
        _git(tmp, repo, "worktree", "remove", "--force", other)
        _git(tmp, repo, "branch", "-qf", "main", main)
        _git(tmp, repo, "checkout", "-q", "main")
        _git(tmp, repo, "worktree", "add", "-q", other, FEAT)
        how(other, "main")
        s, b, on, tip, rec = settle(repo, head)
        check((s["pulled"], b["deleted"], bool(b["kept"]), tip, rec) == (True, False, True, head, True)
              and not raises(subprocess.CalledProcessError, _git, tmp, other, *over),
              "nor is a merged branch another worktree is %s deleted" % how.__name__)

    repo, head = _merged(tmp, "nomain")
    _git(tmp, repo, "branch", "-qD", "main")
    _write(os.path.join(repo, "squash.txt"), "")
    there = _out(tmp, repo, "rev-parse", "refs/remotes/origin/main")
    bare = os.path.join(tmp, "remote", "acme", "nomain.git")
    theirs = os.path.join(tmp, "nomain-theirs")
    _git(tmp, tmp, "clone", "-q", bare, theirs)
    _commit(tmp, theirs, "squash.txt")
    _git(tmp, theirs, "push", "-q", "origin", "main")
    s, b, on, tip, rec = settle(repo, head)
    check((on, bool(s["stayed"]), s["pulled"], [n for n in s["notes"] if "created" in n and "forwarded" not in n])
          == (FEAT, True, True, s["notes"]) and len(s["notes"]) == 1
          and _out(tmp, repo, "rev-parse", "main") != there, "a default created for a refused switch is said to be")

    repo, head = _merged(tmp, "options")
    _git(tmp, repo, "checkout", "-q", "main")
    for key, value in (("branch.main.mergeOptions", "--squash"), ("branch.main.mergeOptions", "-s ours"),
                       ("pull.twohead", "ours")):
        _git(tmp, repo, "config", key, value)
        s, b, on, tip, rec = settle(repo, "b" * 40)
        check((s["pulled"], _out(tmp, repo, "status", "--short")) == (True, "")
              and _out(tmp, repo, "rev-parse", "main") == _out(tmp, repo, "rev-parse", "origin/main"),
              "%s = %s makes no pull anything but a fast-forward" % (key, value))
        _git(tmp, repo, "config", "--unset", key)
        _git(tmp, repo, "reset", "-q", "--hard", head + "~1")

    repo, head = _merged(tmp, "tags")
    for tag in ("main", FEAT, "origin/main"):
        _git(tmp, repo, "tag", tag, "main")
    s, b, on, tip, rec = settle(repo, head)
    check((s["switched"], s["stayed"], s["pulled"], b["deleted"], tip, _out(tmp, repo, "symbolic-ref", "HEAD"))
          == (True, "", True, True, "", "refs/heads/main")
          and _out(tmp, repo, "rev-parse", "HEAD") == _out(tmp, repo, "rev-parse", "refs/remotes/origin/main"),
          "a tag of a branch's name is never taken for the branch")
    link = os.path.join(tmp, "link")
    os.symlink(repo, link)
    check(settle(link, head, slug="acme/tags")[0]["repo_path"] == link,
          "a repo is named as the plan names it")
    _git(tmp, repo, "checkout", "-qb", FEAT, head)
    got = _settle(tmp, dict(_planning(repo, head, branch="feat/two"), path=None),
                  _planning(link, head, slug="acme/tags"))["repos"]
    check([(g["repo_path"], g["switched"], [b["record"] for b in g["branches"]]) for g in got]
          == [(repo, True, [None, "removed"])],
          "a checkout spelled two ways is one repo, named as first spelled; an item with no record has none removed")


def _filtered(tmp, name):
    """_merged's checkout, its work a file that a filter driver of the repository's own configuration covers: as git-lfs's
    does, it stores something else than the file holds. Each run of it leaves a line in filter.log."""
    repo = os.path.join(tmp, name)

    def work():
        _driver(tmp, repo)
        _write(os.path.join(repo, ".gitattributes"), "*.bin filter=turn\n")
        _write(os.path.join(repo, "a.txt"), "x\n")
        _commit(tmp, repo, "big.bin", "abc\n")

    repo, head = _merged(tmp, name, work=work)
    _seen(tmp, repo, "big.bin")
    return repo, head


def _seen(tmp, repo, path):
    """git looks at <path> once more, at a time when it was written long before, as it is where nobody was in a hurry."""
    os.utime(os.path.join(repo, path), ns=(10 ** 18 - 10 ** 10 + 1,) * 2)
    _git(tmp, repo, "status")


def _in_one_tick(repo, path):
    """Have git's index at <repo> hold <path>'s time and size as they are, and be as old as the file itself: so it stands
    where a file is written again within the tick of the disk's clock in which git wrote it and its index."""
    full, at = os.path.join(repo, path), os.path.join(repo, ".git", "index")
    os.utime(full, ns=(10 ** 18 + 1,) * 2)
    seen = os.lstat(full)
    with open(at, "rb") as fh:
        held = bytearray(fh.read()[:-20])  # the rest is the sum of it all
    entry = re.search(b"[\0\x80]" + re.escape(b"%c%s\0" % (len(path), path.encode())), held).start() + 2 - 62  # x80: assume-unchanged
    held[entry:entry + 16] = struct.pack(">4I", *divmod(seen.st_ctime_ns, 10 ** 9), *divmod(seen.st_mtime_ns, 10 ** 9))
    with open(at, "wb") as fh:
        fh.write(bytes(held) + hashlib.sha1(held).digest())
    os.utime(at, ns=(10 ** 18 + 1,) * 2)


def _driver(tmp, repo):
    for verb, turn in (("clean", "a-y b-z"), ("smudge", "b-z a-y")):
        _git(tmp, repo, "config", "filter.turn." + verb, "echo %s >> '%s/filter.log'; tr %s" % (verb, tmp, turn))


def group_settle_unread(tmp):
    """after-merge.py where a read cannot tell whether a file changed: a filter driver, git-lfs's say, covers it, and no
    read runs one. Such a file is never taken for unchanged."""
    _tools(tmp)
    ran = lambda: len(_lines(tmp, "filter.log")) if os.path.exists(os.path.join(tmp, "filter.log")) else 0

    def settle(repo, head, patch=None, **kw):
        before = ran()
        item = _planning(repo, head, **kw)
        entry = _worded(_settle(tmp, item, patch=patch)["repos"][0])
        return entry, (_out(tmp, repo, "branch", "--show-current"), entry["stopped"], entry["branches"][0]["deleted"],
                       os.path.exists(item["path"])), ran() - before

    done, held = ("main", False, True, False), (FEAT, True, False, True)
    told = ("it cannot be told whether big.bin has changed: it goes through a filter, such as git-lfs, which this run does not "
            "start",
            "run git -C ~/%s status, which tells whether big.bin has changed, and put it aside, or commit it on another branch, "
            "if it has changed")
    repo, head = _filtered(tmp, "lfs")
    check(_out(tmp, repo, "show", "HEAD:big.bin") == "bcd" and _read(repo, "big.bin") == "abc\n", "the filter does its work, "
          "or this shows nothing")
    _same(settle(repo, head)[1], done, "a covered file as git left it is in nobody's way")

    repo, head = _filtered(tmp, "again")
    _write(os.path.join(repo, "big.bin"), "abc\n")
    # Not in the second in which git wrote it: git status compares whole seconds, and would leave its own time of it recorded.
    os.utime(os.path.join(repo, "big.bin"), ns=(10 ** 18 + 1, 10 ** 18 + 1))
    s, now, runs = settle(repo, head)
    _same((now, runs, s["stayed"], s["way"]), (held, 0, told[0], told[1] % "again"), "one written again with what it held stops "
          "the clean-up, which says that it was not told, and runs no filter to tell")
    subprocess.run(["sh", "-ec", "git -C ~/again status"], check=True, capture_output=True, env=_env(tmp))
    _same(settle(repo, head)[1], done, "and the command it names settles it")

    repo, head = _filtered(tmp, "mine")
    _write(os.path.join(repo, "big.bin"), "new\n")
    s, now, _ = settle(repo, head)
    _same((now, s["way"], _read(repo, "big.bin")), (held, told[1] % "mine", "new\n"), "so does one that did change")
    _git(tmp, repo, "status")
    s, now, _ = settle(repo, head)
    _same((now, _read(repo, "big.bin")), (held, "new\n"), "after that command too")
    _write(os.path.join(repo, "a.txt"), "mine\n")
    s, now, _ = settle(repo, head)
    _same((now, s["stayed"], s["way"]), (held, "uncommitted changes on %s: a.txt, big.bin" % FEAT,
                                         "put them aside, or commit them on another branch"), "beside a file that changed for "
          "certain it is named with it")

    # Written within one tick of the disk's clock after git: its time and size are those git holds, whether it changed or not.
    for name, text, after in (("tick", "new\n", held), ("tock", "abc\n", done)):
        repo, head = _filtered(tmp, name)
        _write(os.path.join(repo, "big.bin"), text)
        _in_one_tick(repo, "big.bin")
        s, now, runs = settle(repo, head)
        _same((now, runs, s["stayed"], s["way"]), (held, 0, told[0], told[1] % name), "a covered file whose time is not older than "
              "git's index stops the clean-up, %r in it" % text)
        _git(tmp, repo, "status")
        _same((settle(repo, head)[1], _read(repo, "big.bin")), (after, text), "and the command it names tells which it is")

    # On main, which brings a version of its own: git looks into the file, refuses, and has begun nothing.
    repo, head = _filtered(tmp, "onmain")
    theirs = repo + "-theirs"
    _git(tmp, tmp, "clone", "-q", os.path.join(tmp, "remote", "acme", "onmain.git"), theirs)
    _driver(tmp, theirs)
    _commit(tmp, theirs, "big.bin", "xyz\n")
    _git(tmp, theirs, "push", "-q", "origin", "main")
    _git(tmp, repo, "checkout", "-q", "main")
    _git(tmp, repo, "merge", "-q", "--ff-only", "origin/main")
    _write(os.path.join(repo, "big.bin"), "new\n")
    _in_one_tick(repo, "big.bin")
    s, now, _ = settle(repo, head)
    _same((now[0], "big.bin" in s["pull_error"], s["notes"], _read(repo, "big.bin")), ("main", True, [], "new\n"), "one that did "
          "change is never written over: " + s["pull_error"])

    # In a linked worktree, which no run can switch to main: the way on is that one first.
    repo, head = _filtered(tmp, "side")
    _git(tmp, repo, "checkout", "-q", "main")
    tree = os.path.join(tmp, "side-3")
    _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
    _seen(tmp, tree, "big.bin")
    way = "take %s off ~/side-3, or remove that worktree" % FEAT
    check(settle(tree, head, slug="acme/side")[0]["way"].startswith(way), "a worktree whose covered files are as git left them")
    _write(os.path.join(tree, "big.bin"), "abc\n")
    _same(settle(tree, head, slug="acme/side")[0]["way"], told[1] % "side-3", "one with such a file written again")

    # What git was told to pass over, which no status names.
    repo, _ = _merged(tmp, "marked")
    marked = lambda: _call(tmp, "m._marked(sg, %r)" % repo)
    for mark in ("assume-unchanged", "skip-worktree"):
        _git(tmp, repo, "update-index", "--" + mark, "a.txt")
        _same(marked(), {}, mark + ": a file that holds what it did is none")
        _write(os.path.join(repo, "a.txt"), "mine\n")
        _same(marked(), {mark: ["a.txt"]}, "one that holds other lines is")
        if mark == "assume-unchanged":
            _write(os.path.join(repo, "a.txt"), "y\n")
            _in_one_tick(repo, "a.txt")
            _same(marked(), {mark: ["a.txt"]}, "also where it was written within one tick after git, at the same size")
        _git(tmp, repo, "update-index", "--no-" + mark, "a.txt")
        _git(tmp, repo, "checkout", "-q", "--", "a.txt")
    for mark in ("assume-unchanged", "skip-worktree"):
        _git(tmp, repo, "update-index", "--" + mark, "a.txt")
    _write(os.path.join(repo, "a.txt"), "mine\n")
    _same(marked(), {"assume-unchanged": ["a.txt"], "skip-worktree": ["a.txt"]}, "with both marks it is named by both")
    os.unlink(os.path.join(repo, "a.txt"))
    _same(marked(), {}, "one that is not there, as in a sparse checkout, holds nothing")

    # Many marked files, as core.ignoreStat has git mark all it writes: one look tells of those that stand as git saw them.
    repo = _clone(tmp, "many")
    for n in range(60):
        _write(os.path.join(repo, "f", "%d.txt" % n), "%d\n" % n)
    _git(tmp, repo, "add", "-A")
    _git(tmp, repo, "commit", "-qm", "many")
    _git(tmp, repo, "status")
    _git(tmp, repo, "update-index", "--assume-unchanged", *("f/%d.txt" % n for n in range(60)))
    _write(os.path.join(repo, "f", "7.txt"), "mine\n")
    count = """
sb, ran = sg.sb, []
real = sb.git
def git(*args, **kw):
    ran.append(1)
    return real(*args, **kw)
sb.git = git
"""
    marked, calls = _call(tmp, "[m._marked(sg, %r), len(ran)]" % repo, patch=count.replace("sg.sb", "m._sg().sb"))
    check((marked, calls < 12) == ({"assume-unchanged": ["f/7.txt"]}, True), "of 60 marked files the one that changed is found, "
          "with few calls of git's: %r, %d" % (marked, calls))

    # A read that cannot be made at all.
    repo, head = _merged(tmp, "blind")
    s, now, _ = settle(repo, head, patch="""
sb = m._sg().sb
def blind(*args, **kw):
    raise sb.NotRun("no read can be made")
sb.status_records = blind
""")
    _same((now, s["stayed"]), (held, "no read can be made"), "where git's changes cannot be read, nothing moves and nothing is "
          "deleted")
    _same(settle(repo, head, patch="""
sb = m._sg().sb
sb.status_records = lambda *args, **kw: [sb.Status("odd", "??", "", None, True, False)]
""")[1], held, "nor where git lists one in a form of its own")

    # What a repository's own configuration names is run by no read, a whole check's and a stopped clean-up's.
    repo, head = _filtered(tmp, "hostile")
    _write(os.path.join(tmp, "spy"), "#!/bin/sh\necho spy >> '%s/filter.log'\nexit 1\n" % tmp, 0o755)
    for key in ("core.fsmonitor", "gpg.program", "diff.external"):
        _git(tmp, repo, "config", key, os.path.join(tmp, "spy"))
    _git(tmp, repo, "config", "log.showSignature", "true")
    before = ran()
    _write(os.path.join(repo, "big.bin"), "abc\n")
    _git(tmp, repo, "status")
    check(ran() > before, "plain git runs them, or this shows nothing")
    _write(os.path.join(repo, "a.txt"), "mine\n")
    _write(os.path.join(repo, "big.bin"), "new\n")
    _planning(repo, head)
    _gh_says(tmp, _pr(7, FEAT, repo="hostile", headRefOid=head))
    before = ran()
    items = [i["state"] for i in _check(tmp)["items"] if i["repo_path"] == repo]
    _same((items, settle(repo, head)[1:], ran() - before), (["merged"], (held, 0), 0), "check and a clean-up that stops run none "
          "of them")


def group_settle_folders(tmp):
    """after-merge.py where a folder stands in the way: git removes one for a file of the default branch's, or with a worktree,
    and asks about none of what it does not track itself. Each state is a row: where the checkout stands after it, FEAT where
    it was stopped, and in every one all that is not git's own is there as it was."""
    _tools(tmp)
    allow, made = ("-c", "protocol.file.allow=always"), [0]
    lib = _repo(tmp, "lib")
    _git(tmp, lib, "checkout", "-qb", "main")
    _write(os.path.join(lib, ".gitignore"), "*.ign\n")
    _write(os.path.join(lib, "x", "t.txt"), "one\n")
    _commit(tmp, lib, "l.txt", "one\n")

    def held(root):
        """What stands at <root> beside its own git directory, but the files git tracks there."""
        out, own = {}, set(_out(tmp, root, "ls-files").splitlines())
        for folder, folders, names in os.walk(root):
            if folder == root and ".git" in folders:
                folders.remove(".git")
            for name in names:
                full = os.path.join(folder, name)
                if os.path.relpath(full, root) not in own and full != os.path.join(root, ".git") and name != "index":
                    with open(full, "rb") as fh:
                        out[os.path.relpath(full, root)] = fh.read()
        return out

    def own_repository(at):
        _git(tmp, _made(at), "init", "-q")
        _git(tmp, at, "add", "-A")
        _git(tmp, at, "commit", "-q", "--allow-empty", "-m", "own")

    def _made(at):
        os.makedirs(at, exist_ok=True)
        return at

    # What the user has there: each a function of the folder.
    def nothing(at):
        pass

    def new(at):
        _write(os.path.join(at, "mine.txt"), "mine\n")

    def ignored(at):
        _write(os.path.join(at, "mine.ign"), "mine\n")

    def edited(at):
        _write(os.path.join(at, "l.txt"), "mine\n")
        _git(tmp, os.path.dirname(at), "config", "submodule.p.ignore", "all")

    def deeper(at):
        own_repository(os.path.join(at, "deep"))
        new(os.path.join(at, "deep"))

    def with_repository(at):
        new(at)
        own_repository(at)

    def ignored_repository(at):
        with_repository(at)
        _write(os.path.join(os.path.dirname(at), ".git", "info", "exclude"), "p\n")

    def new_within(at):
        new(os.path.join(at, "x"))  # a folder of the submodule's own

    def ignored_within(at):
        ignored(os.path.join(at, "y"))  # and one of the user's

    def not_checked_out_within(at):
        emptied(at)
        new(os.path.join(at, "y"))

    def emptied(at):
        shutil.rmtree(at)
        os.makedirs(at)

    def not_checked_out(at):
        emptied(at)
        new(at)

    def ignored_folder(at):
        ignored(at)
        _write(os.path.join(os.path.dirname(at), ".git", "info", "exclude"), "p\n")

    def put(root, kind, path):
        """Track <kind> at <path>, in place of what is there, and of a submodule above it."""
        for link in _out(tmp, root, "ls-files", "-s").splitlines():
            if link.startswith("160000 ") and path.startswith(link.split("\t")[1] + "/"):
                _git(tmp, root, "rm", "-rqf", link.split("\t")[1])
        if os.path.lexists(os.path.join(root, path)):
            _git(tmp, root, "rm", "-rqf", path)
            shutil.rmtree(os.path.join(root, path), ignore_errors=True)
        if kind == "file":
            _write(os.path.join(root, path), "main's\n")
        elif kind == "link":
            os.symlink("README", os.path.join(_made(os.path.dirname(os.path.join(root, path))), os.path.basename(path)))
        elif kind == "folder":
            _write(os.path.join(root, path, "t.txt"), "main's\n")
        elif kind == "names":
            _write(os.path.join(root, path, "mine.txt"), "main's\n")
        elif kind == "submodule":
            _git(tmp, root, *allow, "submodule", "add", "-q", lib, path)
        _git(tmp, root, "add", "-Af")

    def world(here, there, path, mine, on=FEAT, main=None, after=0):
        """(the checkout, the merged head): <here> tracked at <path>, <mine> made there, and on origin's main, which merged
        FEAT, <there> at <main> or <path>; with <after> commits made on FEAT since, which change nothing."""
        made[0] += 1
        repo = _clone(tmp, "f%d" % made[0])
        put(repo, here, path)
        _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "here")
        _git(tmp, repo, "push", "-q", "origin", "main")
        _git(tmp, repo, "checkout", "-qb", FEAT)
        _commit(tmp, repo, "a.txt")
        head = _out(tmp, repo, "rev-parse", "HEAD")
        _git(tmp, repo, "push", "-q", "origin", FEAT, "HEAD:refs/pull/7/head")
        theirs = repo + "-theirs"
        _git(tmp, tmp, "clone", "-q", os.path.join(tmp, "remote", "acme", os.path.basename(repo) + ".git"), theirs)
        _git(tmp, theirs, "merge", "-q", "--squash", "origin/" + FEAT)
        put(theirs, there, main or path)
        _git(tmp, theirs, "commit", "-qm", "squash")
        _git(tmp, theirs, "push", "-q", "origin", "main")
        for _ in range(after):
            _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "nothing")
        if on != FEAT:
            _git(tmp, repo, "checkout", "-q", on)
        mine(os.path.join(repo, path))
        return repo, head

    def settle(repo, head, patch=None, **kw):
        said = []
        entry = _settle(tmp, _planning(repo, head, **kw), said=said, patch=patch)["repos"][0]
        return entry, said

    S, F = "submodule", "folder"
    for name, here, there, path, mine, on, main, want in (
            ("a new file in a submodule", S, "file", "p", new, FEAT, None, FEAT),
            ("the same, a link", S, "link", "p", new, FEAT, None, FEAT),
            ("the same, from main itself", S, "file", "p", new, "main", None, None),
            ("a file the submodule ignores", S, "file", "p", ignored, FEAT, None, FEAT),
            ("an edit in it, which a setting hides", S, "link", "p", edited, FEAT, None, FEAT),
            ("a new file deeper in it", S, "file", "p", deeper, FEAT, None, FEAT),
            ("a submodule under a folder that is a file now", S, "file", "p/q", new, FEAT, "p", FEAT),
            ("under one that is a link now, from main itself", S, "link", "p/q", ignored, "main", "p", None),
            ("files in the folder of a submodule not checked out", S, "file", "p", not_checked_out, FEAT, None, FEAT),
            ("a submodule not checked out, its folder empty", S, "file", "p", emptied, FEAT, None, "main"),
            ("a submodule that main dropped", S, None, "p", new, FEAT, None, "main"),
            ("one that is a folder of other files now", S, F, "p", new, FEAT, None, FEAT),
            ("one not checked out, its folder empty, that is a folder of files now", S, F, "p", emptied, FEAT, None, "main"),
            ("a new file in a folder of a submodule, a file on main", S, "file", "p", new_within, FEAT, "p/x", FEAT),
            ("the same, from main itself", S, "file", "p", new_within, "main", "p/x", None),
            ("ignored files in a folder within one, a link on main", S, "link", "p", ignored_within, FEAT, "p/y", FEAT),
            ("the same, from main itself", S, "link", "p", ignored_within, "main", "p/y", None),
            ("a repository within one, a file on main", S, "file", "p", deeper, FEAT, "p/deep", FEAT),
            ("the same, a submodule on main", S, S, "p", deeper, "main", "p/deep", None),
            ("a folder in one not checked out, a file on main", S, "file", "p", not_checked_out_within, FEAT, "p/y", FEAT),
            ("a submodule, one on main above it", S, S, "p/q", new, FEAT, "p", FEAT),
            ("a submodule that main moved on beside other files", S, "file", "p/q", new, FEAT, "p/z", "main"),
            ("one that is a folder of files of the same name", S, "names", "p", new, FEAT, None, FEAT),
            ("a tracked folder that is a repository of its own", F, "file", "p", own_repository, FEAT, None, FEAT),
            ("the same deeper in, from main itself", F, "link", "p/q", own_repository, "main", "p", None),
            ("one in which main has another file", F, "file", "p", own_repository, FEAT, "p/z", "main"),
            ("a repository of its own that git does not track", None, "file", "p", with_repository, FEAT, None, FEAT),
            ("the same, ignored", None, "file", "p", ignored_repository, FEAT, None, FEAT),
            ("the same, ignored, from main itself", None, "link", "p", ignored_repository, "main", None, None),
            ("a new folder of files", None, "file", "p", new, FEAT, None, FEAT),
            ("an ignored folder of files", None, "file", "p", ignored_folder, FEAT, None, FEAT),
            ("the same, from main itself", None, "link", "p", ignored_folder, "main", None, None)):
        repo, head = world(here, there, path, mine, on, main)
        was, old = held(repo), _out(tmp, repo, "rev-parse", "HEAD")
        s, said = settle(repo, head)
        now, stands = held(repo), _out(tmp, repo, "branch", "--show-current")
        lost = sorted(set(was) - set(now)) + sorted(k for k in was if k in now and was[k] != now[k])
        check(not lost, "%s: all is there: %r" % (name, lost[:3]) if lost else name + ": all is there")
        moved = _out(tmp, repo, "rev-parse", "HEAD") != old
        _same((stands, moved), (want or "main", want == "main"), name + ": the checkout is " + (
            "moved" if want == "main" else "left where it stands"))

    def unnamed_within(at):
        """A submodule within that no .gitmodules names, at which git submodule stops."""
        own_repository(os.path.join(at, "in"))
        _git(tmp, at, "add", "in")
        _git(tmp, at, "commit", "-qm", "in")
        _git(tmp, os.path.dirname(at), "config", "submodule.p.ignore", "all")

    # The way on, for each kind of folder.
    repo, head = world(S, "file", "p", new)
    s, said = settle(repo, head)
    name = os.path.basename(repo)
    _same((s["stayed"], s["way"], s["branches"][0]["record"]), (
        "main has a file at p, where the submodule p stands, and git would remove that folder with all in it",
        "save what you need of it, the files git ignores there too, then run git -C ~/%s submodule deinit -- p" % name, "kept"),
        "what stands in the way is named, with the way on")
    command = ["sh", "-ec", s["way"].partition("then run ")[2]]
    check(subprocess.run(command, capture_output=True, env=_env(tmp)).returncode and _read(repo, "p", "mine.txt") == "mine\n",
          "git refuses that command while a new file is there")
    os.unlink(os.path.join(repo, "p", "mine.txt"))
    subprocess.run(command, check=True, capture_output=True, env=_env(tmp))
    s, said = settle(repo, head)
    _same((_out(tmp, repo, "branch", "--show-current"), s["branches"][0]["deleted"], _read(repo, "p")), (
        "main", True, "main's\n"), "and after it the clean-up is made")
    for here, there, path, main, want in (
            (S, "link", "p", "p", "a link at p, where the submodule p stands, and git would remove that folder with all in it"),
            (S, "link", "p/q", "p", "a link at p, where the submodule p/q stands, and git would remove that folder with all in it"),
            (S, S, "p/q", "p", "a submodule at p, where the submodule p/q stands, and git can remove what is yours there without "
                               "asking"),
            (S, "file", "p", "p/x", "a file at p/x, in the folder of the submodule p, where git can remove what is yours without "
                                    "asking"),
            (S, S, "p", "p/z", "a submodule at p/z, in the folder of the submodule p, where git can remove what is yours without "
                               "asking"),
            (F, "link", "p", "p", "a link at p, where p, a repository of its own, stands, and git would remove that folder with "
                                  "all in it")):
        repo, head = world(here, there, path, own_repository if here == F else nothing, main=main)
        s, said = settle(repo, head)
        _same((s["stayed"], "Next: " + s["way"] in "\n".join(said) or s["way"] in "\n".join(said)), ("main has " + want, True),
              "what main has there is said as it is: " + want.partition(",")[0])
    for mine, here, path, stayed, way in (
            (not_checked_out, S, "p", "the submodule p", "move all that ~/%s/p holds to a place outside ~/%s"),
            (unnamed_within, S, "p", "the submodule p", "move all that ~/%s/p holds to a place outside ~/%s"),
            (own_repository, F, "p/q", "p/q, a repository of its own,", "move ~/%s/p/q/.git to a place outside ~/%s")):
        repo, head = world(here, "file", path, mine, main="p")
        name = os.path.basename(repo)
        s, _ = settle(repo, head)
        _same((s["stayed"], s["way"]), ("main has a file at p, where %s stands, and git would remove that folder with all in it"
                                        % stayed, way % (name, name)), "the way on is another for " + mine.__name__)
        os.makedirs(os.path.join(tmp, name + "-saved"))
        for file in os.listdir(os.path.join(repo, path)) if here == S else [".git"]:
            os.rename(os.path.join(repo, path, file), os.path.join(tmp, name + "-saved", file))
        _same(settle(repo, head)[0]["stayed"], None, "and it is one")
    repo, head = world(S, "file", "p", new)
    _git(tmp, repo, "checkout", "-q", "main")
    _commit(tmp, repo, "unpushed")
    _git(tmp, repo, "checkout", "-q", FEAT)
    s, _ = settle(repo, head)
    _same((s["stayed"], _read(repo, "p", "mine.txt")), (None, "mine\n"), "what counts is the commit the checkout goes to: a "
          "local main that cannot follow origin's still has the submodule")

    # Leaving a branch that stays, which is the user's to do: the same look, before they do.
    repo, head = world(S, "file", "p", new, after=1)
    _git(tmp, repo, "fetch", "-q", "origin", "main:main")
    s, said = settle(repo, head)
    line = next(x for x in said if "kept " + FEAT in x)
    check(not s["branches"][0]["deleted"] and line.endswith(
        "main has a file at p, where the submodule p stands, and git would remove that folder with all in it. Before you leave "
        "%s, save what you need of it, the files git ignores there too, then run git -C ~/%s submodule deinit -- p, then run "
        "this command again" % (FEAT, os.path.basename(repo))), "what git would remove on the way off it is said first: " + line)
    s, said = settle(repo, head, patch="""
sb, ls_tree = m._sg().sb, m._sg().sb.git
def git(root, *args, **kw):
    if args[0] == "ls-tree":
        raise sb.NotRun("no tree")
    return ls_tree(root, *args, **kw)
sb.git = git
""")
    line = next(x for x in said if "kept " + FEAT in x)
    check("git would remove a folder on the way to main cannot be told: no tree" in line,
          "nor where the look cannot be made: " + line)
    item = _planning(repo, head)
    entry = _settle(tmp, item)["repos"][0]["branches"][0]
    _same((entry["record"], os.path.exists(item["path"])), ("kept", True), "and the record stays, for the next run")
    os.unlink(os.path.join(repo, "p", "mine.txt"))
    _git(tmp, repo, "submodule", "deinit", "-q", "--", "p")
    entry, said = settle(repo, head)
    line = next(x for x in said if "kept " + FEAT in x)
    _same((entry["branches"][0]["record"], line.endswith("it is checked out at ~/%s: once it no longer is, run this command again"
                                                         % os.path.basename(repo))), ("kept", True), "which then says to leave it")
    _git(tmp, repo, "switch", "-q", "main")
    entry, said = settle(repo, head)
    line = next(x for x in said if "kept " + FEAT in x)
    _same((entry["branches"][0]["record"], "Look at it: git -C " in line and line.endswith("here yourself (not named again)")),
          ("removed", True), "and the run after that how to read it: " + line)

    # The files that git submodule deinit asks about no more than about those it ignores.
    def marked(at):
        for mark, file in (("assume-unchanged", "l.txt"), ("skip-worktree", "x/t.txt")):
            _git(tmp, at, "update-index", "--" + mark, file)
            _write(os.path.join(at, file), "mine\n")

    repo, head = world(S, "file", "p", marked)
    _same(settle(repo, head)[0]["way"], "save what you need of it, the files git ignores there too, and l.txt, marked "
          "assume-unchanged, and x/t.txt, marked skip-worktree, then run git -C ~/%s submodule deinit -- p" % (
              os.path.basename(repo)), "marked files that differ are named before the submodule goes")

    # Nor does it ask about what no status shows: a tracked folder that is a repository of its own, and further down what
    # stands in the folder of a submodule that is not checked out.
    def veiled(at):
        own_repository(os.path.join(at, "x"))

    repo, head = world(S, "file", "p", veiled)
    _same(settle(repo, head)[0]["way"], "save what you need of it, the files git ignores there too, and x/.git, of which git "
          "shows nothing, then run git -C ~/%s submodule deinit -- p" % os.path.basename(repo), "a repository in a tracked "
          "folder of the submodule is named before it goes")

    # What stands in the folder of one within it that is not checked out.
    more = _repo(tmp, "more")
    _git(tmp, more, "checkout", "-qb", "main")
    _commit(tmp, more, "l.txt", "more\n")
    _git(tmp, lib, *allow, "submodule", "add", "-q", more, "n")
    _git(tmp, lib, "commit", "-qm", "n")
    repo, head = world(S, "file", "p", lambda at: _write(os.path.join(at, "n", "mine.txt"), "mine\n"))
    way = settle(repo, head)[0]["way"]
    subprocess.run(["sh", "-ec", way.partition("then run ")[2]], check=True, capture_output=True, env=_env(tmp))
    check(", and n/, of which git shows nothing, then run " in way and not os.path.exists(os.path.join(repo, "p", "n")), "what "
          "stands in the folder of one within it that is not checked out is named too, since that command takes it: " + way)


def group_settle_random(tmp):
    """after-merge.py settle in worlds nobody thought of, beside the rows of group_settle_folders: random trees of files, links,
    submodules and repositories, with files of the user's in every kind of place, on a branch, on main and in a linked
    worktree, and a random tree on origin's main; in some a filter or a hook breaks the move off half way, of which git's work
    is taken back in every third world alone, and the user goes on saving files while the run is at it and after. After the
    clean-up, and after each command it prints, run as printed, all the user's files are there, but those that the command's
    own sentence names ahead of it. A number is a world, the same on each run; AFTER_MERGE_WORLDS has it make others: how many, or
    <first>-<last>. It is a search, made for some hundreds of them. The few that a run of the self-test takes show only some
    kinds of loss: the rows of the other groups are what guards the script."""
    _tools(tmp)
    wanted = re.fullmatch(r"(?:(\d+)-)?(\d+)", os.environ.get("AFTER_MERGE_WORLDS") or "36")
    first, last = int(wanted.group(1) or 1), int(wanted.group(2))
    lib, holder = (_repo(tmp, name) for name in ("lib", "holder"))
    for repo in (lib, holder):
        _git(tmp, repo, "checkout", "-qb", "main")
        _write(os.path.join(repo, ".gitignore"), "*.ign\n")
        _write(os.path.join(repo, "b", "c"), "lib\n")
    _commit(tmp, lib, "a", "lib\n")
    _git(tmp, holder, "clone", "-q", lib, os.path.join(holder, "n"))
    _write(os.path.join(holder, ".gitmodules"), '[submodule "n"]\n\tpath = n\n\turl = %s\n' % lib)
    _commit(tmp, holder, "a", "lib\n")
    named = {repo: [_out(tmp, repo, "rev-parse", "HEAD")] for repo in (lib, holder)}
    for repo in (lib, holder):
        if repo == holder:  # its next commit has a file where a folder, and where an ignored file can stand
            _git(tmp, repo, "rm", "-rq", "b")
            _write(os.path.join(repo, "b"), "lib\n")
            _write(os.path.join(repo, "x.ign"), "lib\n")
        _write(os.path.join(repo, "a"), "next\n")
        _git(tmp, repo, "add", "-Af")
        _git(tmp, repo, "commit", "-qm", "next")
        named[repo].append(_out(tmp, repo, "rev-parse", "HEAD"))
    clones = {repo: repo + "-clone" for repo in (lib, holder)}
    for repo, clone in clones.items():
        _git(tmp, tmp, "clone", "-q", repo, clone)
        _git(tmp, clone, "checkout", "-q", "--detach", named[repo][0])
    empty, saves = _repo(tmp, "empty"), {}
    tally = collections.Counter()
    refuses = "#!/bin/sh\nread a b ref\n[ \"$1 $ref\" != \"prepared HEAD\" ]\n"
    BREAKS = (("nosuch", None), ("echo mine, while git was at it > k0.txt; exit 1", None),
              ("test -e .git/once && exit 1; : > .git/once; cat", None), ("touch .git/HEAD.lock; cat", None), ("cat", refuses))

    def checked_out(source, at):
        """A clone of <source> at <at>, whose folder may stand there empty, HEAD on no branch."""
        shutil.copytree(clones[source], at, symlinks=True, dirs_exist_ok=True)

    def tried(at, *args, **kw):
        return subprocess.run(["git", "-C", at, "-c", "protocol.file.allow=always", *args], capture_output=True, text=True,
                              env=dict(_env(tmp), **kw))

    def mine(roots):
        """{path: what it holds} of the user's files under <roots>."""
        out = {}
        for root in roots:
            for folder, folders, names in os.walk(root):
                if ".git" in folders:
                    folders.remove(".git")
                for full in (os.path.join(folder, name) for name in names):
                    if not os.path.islink(full) and os.path.getsize(full) < 100 and _read(full).startswith("mine"):
                        out[full] = _read(full)
        return out

    def passed_over(root, paths):
        """Those of <paths> that git ignores, in the repository at <root> or in one between it and the file."""
        out, held = set(), {}
        for path in paths:
            at = os.path.dirname(path)
            while at.startswith(root):
                held.setdefault(at, []).append(path)
                at = os.path.dirname(at)
        for at in held:
            for path in held[at] if os.path.lexists(os.path.join(at, ".git")) else []:
                if not tried(at, "check-ignore", "-q", os.path.relpath(path, at)).returncode:
                    out.add(path)
        return out

    def world(n):
        """(the checkout, the merged head, every root of the user's files) of the world <n>."""
        r = random.Random(n)
        repo, links, lone = _clone(tmp, "w%d" % n), {}, r.random() < .2  # with a submodule that main alone has, seen here once
        breaks = r.choice(BREAKS) if not lone and r.random() < .3 else None  # what breaks the move off

        def path(up=False):
            return "/".join(x.upper() if up and r.random() < .2 else x for x in r.choices("abc", k=r.choice((1, 1, 2, 2, 3))))

        def free(root, path):
            """Whether nothing stands at <path>, nor anything but a folder above it."""
            above, clear = os.path.dirname(path), not os.path.lexists(os.path.join(root, path))
            while above:
                full, above = os.path.join(root, above), os.path.dirname(above)
                clear = clear and (not os.path.lexists(full) or os.path.isdir(full) and not os.path.islink(full))
            return clear

        def put(root, path):
            """A file of the user's, where nothing stands."""
            if free(root, path):
                put.count += 1
                _write(os.path.join(root, path), "mine %d of %d\n" % (put.count, n))
        put.count = 0

        for _ in range(r.randint(1, 4)):
            at, kind = path(), r.choice(("file", "file", "link", "submodule", "submodule", "holder")[:3 if lone else 6])
            if not free(repo, at) or any(at.startswith(link + "/") for link in links):
                continue
            full = os.path.join(repo, at)
            if kind == "file":
                _write(full, "tracked\n")
            elif kind == "link":
                os.makedirs(os.path.dirname(full), exist_ok=True)
                os.symlink("README", full)
            else:
                links[at] = lib if kind == "submodule" else holder
                checked_out(links[at], full)
        if breaks:
            _write(os.path.join(repo, ".gitattributes"), "*.bin filter=turn\n")
            for file in ("k%d.txt" % x for x in range(r.choice((2, 8)))):
                _write(os.path.join(repo, file), "tracked\n")
            for file in ("keep.cfg", "later.txt", "z.bin", "p.bin"):
                _write(os.path.join(repo, file), "tracked\n")
        known = links if r.random() < .7 else {}
        if known:
            _write(os.path.join(repo, ".gitmodules"), "".join('[submodule "%s"]\n\tpath = %s\n\turl = %s\n' % (
                at, at, source) for at, source in known.items()))
        _git(tmp, repo, "add", "-Af")
        _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "base")
        _git(tmp, repo, "push", "-q", "origin", "main")
        base = _out(tmp, repo, "rev-parse", "HEAD")
        _git(tmp, repo, "checkout", "-qb", FEAT)
        _commit(tmp, repo, "feat.txt")
        head = _out(tmp, repo, "rev-parse", "HEAD")
        _git(tmp, repo, "push", "-q", "origin", FEAT, "HEAD:refs/pull/7/head")

        # Origin's main: the merged tree with some paths changed, in an index of its own.
        tree = {x.split("\t")[1]: x.split("\t")[0] for x in _out(tmp, repo, "ls-files", "-s").splitlines()}
        file = tree["README"]

        def entry(at):
            """An entry of main's at <at>, in place of what it had there, above it and below."""
            for x in list(tree):
                if (x.lower() + "/").startswith(at.lower() + "/") or (at.lower() + "/").startswith(x.lower() + "/"):
                    del tree[x]
            tree[at] = r.choice((file, file, file.replace("100644", "120000"), "160000 %s 0" % named[lib][0]))

        for at, source in links.items():
            if r.random() < .45:
                tree[at] = "160000 %s 0" % named[source][1]
            elif r.random() < .45 and not breaks:  # which would be stopped before it is broken off
                entry(at + "/" + r.choice(("b", "b", "c", "n", "n/b", "new", "x.ign")))
        alone = next((at for at in (path() for _ in range(20)) if free(repo, at)), None) if lone else None
        if alone:
            entry(alone)
            tree[alone] = "160000 %s 0" % named[lib][0]
            seen = os.path.join(repo, ".git", "modules", *alone.split("/"))
            shutil.copytree(os.path.join(clones[lib], ".git"), seen)
            _git(tmp, seen, "config", "core.worktree", os.path.relpath(os.path.join(repo, alone), seen))
            about = '[submodule "%s"]\n\tpath = %s\n\turl = %s\n' % (alone, alone, lib)
            _write(os.path.join(tmp, "gitmodules"), about)
            tree[".gitmodules"] = "100644 %s 0" % _out(tmp, repo, "hash-object", "-w", os.path.join(tmp, "gitmodules"))
            with open(os.path.join(repo, ".git", "config"), "a", encoding="utf-8") as fh:
                fh.write(about.replace("path = %s\n\t" % alone, "active = true\n\t"))
        for _ in range(0 if alone or breaks else r.choice((0, 0, 0, 1, 2, 3))):
            gone = r.choice(sorted(tree))
            if r.random() < .4 and gone[0] in "abcABC":
                del tree[gone]
            entry(path(True))
        for at in [x for x in tree if re.fullmatch(r"k\d\.txt|[pz]\.bin", x)] + ["k-new.txt", "o-new.bin"] * bool(breaks):
            tree[at] = file
        index = {"GIT_INDEX_FILE": os.path.join(tmp, "index%d" % n)}
        subprocess.run(["git", "-C", repo, "update-index", "--add", "--index-info"], check=True, capture_output=True, text=True,
                       input="".join("%s\t%s\n" % (about, at) for at, about in tree.items()), env=dict(_env(tmp), **index))
        to = _out(tmp, repo, "commit-tree", tried(repo, "write-tree", **index).stdout.strip(), "-p", base, "-m", "squash")
        _git(tmp, repo, "push", "-q", "origin", to + ":main")

        # Where the run stands.
        where, at = "branch" if alone else r.choice(("branch", "main", "main") if breaks else (
            "branch", "branch", "main", "worktree")), repo
        if alone or r.random() < .3:  # which the merged pull request lacks, though they change nothing
            _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "nothing")
            _git(tmp, repo, "fetch", "-q", "origin")
            if where != "main" and r.random() < .7:
                _git(tmp, repo, "update-ref", "refs/heads/main", to)
        if where != "branch":
            moved = tried(repo, "checkout", "-q", base if where == "worktree" else "main")
            if where == "worktree" and not moved.returncode:
                at = os.path.join(tmp, "w%d-3" % n)
                _git(tmp, repo, "update-ref", "refs/heads/main", base)
                _git(tmp, repo, "symbolic-ref", "HEAD", "refs/heads/main")
                _git(tmp, repo, "worktree", "add", "-q", at, FEAT)
                for link, source in links.items():
                    if link in known and r.random() < .7:
                        tried(at, "submodule", "update", "--init", "-q", "--", link)
                    elif r.random() < .5:
                        checked_out(source, os.path.join(at, link))

        # What is the user's.
        if alone:
            for file in ("a", r.choice(("b/c", "new"))):
                put(at, alone + "/" + file)
        for link, source in links.items():
            full = os.path.join(at, link)
            if source == holder and os.path.lexists(os.path.join(full, ".git")) and r.random() < .7:
                checked_out(lib, os.path.join(full, "n"))
            if r.random() < .2 and os.path.isdir(full):
                shutil.rmtree(full)
                os.makedirs(full)
            if r.random() < .3 and os.path.lexists(os.path.join(full, ".git")) and os.path.isfile(os.path.join(full, "a")):
                _git(tmp, full, "update-index", r.choice(("--assume-unchanged", "--skip-worktree")), "a")
                _write(os.path.join(full, "a"), "mine, marked, in %d\n" % n)
            elif breaks and r.random() < .5 and os.path.isfile(os.path.join(full, "a")):
                _write(os.path.join(full, "a"), "mine, edited, in %d\n" % n)
            for _ in range(r.choice((0, 0, 1, 2, 3))):
                put(at, link + "/" + r.choice((path(), "new", "x.ign", "b/x.ign", "b/new", "c/new", "n/new", "n/b/x.ign",
                                               "n/x.ign")))
            if r.random() < .2 and free(at, link + "/c"):
                shutil.copytree(empty, os.path.join(full, "c"))
                put(at, link + "/c/a")
        for _ in range(r.randint(1, 4)):
            put(at, path() + r.choice(("", "/new", "/x.ign")))
        for folder in sorted({x for p in list(mine([at])) + [os.path.join(at, x) for x in _out(
                tmp, at, "ls-files").splitlines()] for x in [os.path.dirname(p)] if x != at and os.path.isdir(x)}):
            if r.random() < .25 and not os.path.lexists(os.path.join(folder, ".git")):
                shutil.copytree(os.path.join(empty, ".git"), os.path.join(folder, ".git"))
                if r.random() < .5:
                    tried(folder, "add", "-A")
                    tried(folder, "commit", "-qm", "own")
        _write(os.path.join(repo, ".git", "info", "exclude"), "".join(
            x + "\n" for x in ("a", "b", "c", "*.ign", "a/b", "/b/", "new") if r.random() < .25))
        with open(os.path.join(repo, ".git", "config"), "a", encoding="utf-8") as fh:
            fh.write("[submodule]\n\trecurse = true\n" * (bool(alone) or r.random() < .5) + "".join(
                '[submodule "%s"]\n\tignore = %s\n' % (link, "all" if breaks else r.choice(("all", "dirty", "untracked")))
                for link in known if breaks or r.random() < .5))
        if breaks:
            for file in ("k0.txt", "z.bin", "p.bin"):  # an older time, so that git asks no filter whether they changed
                os.utime(os.path.join(repo, file), ns=(10 ** 18 + 1, 10 ** 18 + 1))
            if r.random() < .5:
                _git(tmp, repo, "update-index", r.choice(("--assume-unchanged", "--skip-worktree")), "keep.cfg")
                _write(os.path.join(repo, "keep.cfg"), "mine, kept, in %d\n" % n)
            if r.random() < .4:  # one that main changed, as it was
                _git(tmp, repo, "update-index", r.choice(("--assume-unchanged", "--skip-worktree")), r.choice(("k1.txt", "z.bin")))
            tried(repo, "status")
            smudge, hook = breaks
            with open(os.path.join(repo, ".git", "config"), "a", encoding="utf-8") as fh:
                fh.write('[filter "turn"]\n\tclean = cat\n\trequired = true\n\tsmudge = "%s"\n' % smudge)
            if hook:
                _write(os.path.join(repo, ".git", "hooks", "reference-transaction"), hook, 0o755)
            # What the user saves while the run is at it: a file that main changed, or one that it has anew.
            saves[n] = r.choice((None,) * 8 + ("k0.txt", "k-new.txt", "p.bin", "o-new.bin"))
        tally["a submodule on main alone" if alone else "broken off" if breaks else where] += 1
        return at, head, [repo] + [at] * (at != repo)

    def mend(repo):
        """What broke the move off is put right."""
        _git(tmp, repo, "config", "filter.turn.smudge", "cat")
        for name in ("HEAD.lock", "index.lock", os.path.join("hooks", "reference-transaction")):
            with contextlib.suppress(FileNotFoundError):
                os.unlink(os.path.join(repo, ".git", name))

    # What the report prints no command for, since in some state each took what was the user's: its words are followed instead.
    def follow(at, entry, said, was):
        """What <said> asks for, done as a user does it who knows which files are theirs; whether anything was."""
        told, did = "\n".join([entry["way"] or "", *said]), False
        for names, more in re.findall(r"changed or missing: (.*?)(?: and (\d+) more)?(?: \(git .*?\))*\. Once", told):
            names = names.split(", ") + [x[3:] for x in tried(at, "status", "--porcelain", "-z", "--no-renames").stdout.split("\0")
                                         if more and x[:2] not in ("??", "")]
            theirs = [x for x in names if any((p + "/").startswith(os.path.join(at, x) + "/") for p in was)]
            if theirs and not more:
                raise AssertionError("a file of the user's is named as git's: %r, %s" % (theirs, told))
            _git(tmp, at, "-c", "submodule.recurse=false", "restore", "--ignore-skip-worktree-bits", "--staged", "--worktree", "--",
                 *sorted(set(names) - set(theirs)))
            tally["brought back"], did = tally["brought back"] + 1, True
        for names in re.findall(r"version staged of (.*?)(?: and \d+ more \(git .*?\))?, with no file of it written", told):
            _git(tmp, at, "reset", "-q", "--", *names.split(", "))
            tally["unstaged"], did = tally["unstaged"] + 1, True
        for names in re.findall(r"left new files of main's there: (.*?)(?: and \d+ more)?\. git ", told):
            for name in names.split(", "):
                if os.path.join(at, name) in was:
                    raise AssertionError("a file of the user's is named as git's: " + name)
                os.unlink(os.path.join(at, name))
            tally["new ones deleted"], did = tally["new ones deleted"] + 1, True
        if not did and re.search(r"\btake %s off |once it no longer is, run this command again" % re.escape(FEAT), told):
            _git(tmp, at, "checkout", "-q", "--detach")  # which moves no file
            tally["the branch left"], did = tally["the branch left"] + 1, True
        return did

    def marked(command, told, paths):
        """Those of <paths> that each sentence of <told> which gives <command> names ahead of it, by their paths in the
        submodule at hand, or by a folder they are in. What another line names does not count."""
        given, start, out = re.escape(command) + r"(?![^\s,;])", "save what you need of it", []
        ahead = re.findall(r"%s((?:(?!%s).)*?), then run %s" % (start, start, given), told)
        for sentence in ahead if len(ahead) == len(re.findall(given, told)) else []:
            listed = re.findall(r"and ([^:]*?), (?:marked (?:assume-unchanged|skip-worktree)|of which git shows nothing)", sentence)
            out.append({path for path in paths for x in ", ".join(listed).split(", ")
                        if path.endswith("/" + x) or x.endswith("/") and "/" + x in path})
        return set.intersection(*out) if out else set()

    def lost_in(n):
        """What is gone in the world <n> that no line named: [the step, a path...], [] where nothing."""
        at, head, roots = world(n)
        was = mine(roots)
        tally["files of the user's"] += len(was)
        for turn in range(5):
            said, patch, mid = [], GAVE_UP if n % 3 != 1 else "", saves.pop(n, None)
            if mid:
                mid = os.path.join(at, mid)
                patch += "real = m._pull\ndef pull(*args):\n    with open(%r, 'w') as fh:\n        fh.write(%r)\n" \
                        "    return real(*args)\nm._pull = pull" % (mid, "mine, meanwhile, in %d\n" % n)
            got = _settle(tmp, _planning(at, head, slug="acme/w%d" % n, loose=False), said=said, patch=patch)["repos"]
            if not got:
                return ["the run skipped it", *said]
            entry, now = got[0], mine(roots)
            if any(now.get(path) != text for path, text in was.items()):
                return ["the run"] + [x for x in was if now.get(x) != was[x]] + said
            was.update(now)  # what the user saved while the run was at it
            broken = os.path.exists(os.path.join(at, "z.bin")) or "z.bin" in " ".join(entry["notes"])
            if broken and turn == 0:
                mend(at)
                if not entry["switched"] and not entry["pulled"]:  # and what the user goes on to change after the report
                    was[os.path.join(at, "later.txt")] = "mine, later, in %d\n" % n
                    _write(os.path.join(at, "later.txt"), "mine, later, in %d\n" % n)
            tally["stopped" if entry["stopped"] else "moved" if entry["switched"] or entry["pulled"] else "left"] += 1
            tally["by the look"] += "git can remove" in (entry["stayed"] or "") or "git would" in (entry["stayed"] or "")
            tally["by git"] += "git refused" in (entry["stayed"] or "")
            told = "\n".join([entry["way"] or "", *said])
            ran = list(dict.fromkeys(re.findall(r"run (git -C \S+ submodule deinit -- [^\s,;]+)", told)))
            for command in ran:
                goes = passed_over(at, was) | marked(command, told, was)
                local = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "protocol.file.allow", "GIT_CONFIG_VALUE_0": "always"}
                shell = lambda: subprocess.run(["sh", "-ec", command], capture_output=True, env=dict(_env(tmp), **local),
                                               cwd=tmp).returncode
                refused = shell()
                tally["deinit: %s" % ("refused" if refused else "done")] += 1
                now = mine(roots)
                gone = [x for x in was if now.get(x) != was[x]]
                if set(gone) - goes:
                    return [command] + sorted(set(gone) - goes) + said
                was = {path: text for path, text in was.items() if path not in gone}
                if refused:  # as the line says: the user saves what is theirs first
                    folder = os.path.join(at, command.rpartition(" -- ")[2])
                    for path in [x for x in was if x.startswith(folder + "/")]:
                        os.unlink(path)
                        del was[path]
                    tried(folder, "clean", "-ffdxq")
                    tried(folder, "checkout", "-q", "--", ".")
                    tally["deinit: done once saved"] += not shell()
            done = follow(at, entry, said, was)
            now = mine(roots)
            if any(now.get(path) != text for path, text in was.items()):
                return ["what the words ask for"] + [x for x in was if now.get(x) != was[x]] + said
            if not ran and not done:
                break
        tally["the branch gone"] += entry["branches"][0]["deleted"]
        for root in roots + [os.path.join(tmp, "remote", "acme", "w%d.git" % n)]:
            shutil.rmtree(root, ignore_errors=True)
        return []

    for n in range(first, last + 1):
        _no_records()
        gone = lost_in(n)
        check(not gone, "world %d: nothing of the user's is gone that no line named%s" % (n, ": %r" % gone if gone else ""))
    print("     " + ", ".join("%s %d" % x for x in sorted(tally.items()) if x[1]))
    missed = [x for x in ("branch", "main", "worktree", "a submodule on main alone", "broken off", "moved", "by the look",
                          "by git", "brought back", "new ones deleted", "the branch left", "deinit: done once saved",
                          "the branch gone") if not tally[x]]
    check(not missed or last - first < 35, "the worlds reach each outcome and each way on: %r" % missed)


def group_secrets(tmp):
    """after-merge.py where git, a shell or a hook prints a command of the user's configuration with a password on it: it is
    nowhere in what the run prints, nor in the plan, a record or any other file it writes."""
    _tools(tmp)
    word, made = "hunter2", [0]

    def world(on, settings=(), hooks=(), body="exit 1", files=()):
        """(a checkout on <on>, FEAT merged, the merged head): origin's main has moved on since, with a file that the filter
        turn covers changed, one before it changed, one gone and one new, and <files>; <settings> and <hooks> are set last."""
        made[0] += 1
        name = "s%d" % made[0]

        def work():
            _write(os.path.join(tmp, name, ".gitattributes"), "*.bin filter=turn merge=turn\n")
            for file in ("aa.txt", "c.txt", "mid.bin", *files):
                _write(os.path.join(tmp, name, file), "one\n")
            _commit(tmp, os.path.join(tmp, name), "a.txt")

        repo, head = _merged(tmp, name, work=work)
        theirs = repo + "-theirs"
        _git(tmp, tmp, "clone", "-q", os.path.join(tmp, "remote", "acme", name + ".git"), theirs)
        _git(tmp, theirs, "rm", "-q", "c.txt")
        for file in ("aa.txt", "b-new.txt", "mid.bin", "z.txt"):
            _write(os.path.join(theirs, file), "two\n")
        _git(tmp, theirs, "add", "-A")
        _git(tmp, theirs, "commit", "-qm", "on")
        _git(tmp, theirs, "push", "-q", "origin", "main")
        _git(tmp, repo, "checkout", "-q", on)
        if on == "main":
            _git(tmp, repo, "fetch", "-q", "origin")
            _git(tmp, repo, "reset", "-q", "--hard", "origin/main~1")
        for file in ("aa.txt", "c.txt", "mid.bin"):  # an older time, so that git asks no filter whether they changed
            os.utime(os.path.join(repo, file), ns=(10 ** 18 + 1, 10 ** 18 + 1))
        _git(tmp, repo, "status")
        for key, value in settings:
            _git(tmp, repo, "config", key, value)
        for hook in hooks:
            _write(os.path.join(repo, ".git", "hooks", hook), "#!/bin/sh\nset -x\ntrue -pass %s\n%s\n" % (word, body), 0o755)
        return repo, head

    def run(repo, head, *without, specs=None, **env):
        """(settle's report, all it printed and every file it can have written); <specs>: the specs repository, as which it runs."""
        path = os.path.join(tmp, "plan.json")
        origin = _origin_of(_sg(), repo)[1]
        item = dict({"folder": None, "unit_folder": None}, **_planning(
            repo, head, host=origin["host"], slug=origin["slug"], url=None, loose=False, kind="specs" if specs else "code"))
        _write(path, json.dumps({"items": [item], "specs": dict(EMPTY["specs"], path=specs)}))
        env = {k: v for k, v in dict(_env(tmp), **env).items() if k not in without}
        r = subprocess.run([sys.executable, os.path.join(HERE, "after-merge.py"), "settle", "--plan", path], env=env,
                           capture_output=True, text=True, timeout=60)
        _hold(r.stdout)
        texts = [r.stdout, r.stderr, _read(path)]
        for folder, _, names in os.walk(os.path.join(tmp, ".claude")):
            texts += [_read(folder, name) for name in names]
        return "\n".join(json.loads(r.stdout)["report"]) if r.returncode == 0 else r.stderr, "\n".join(texts)

    required = ("filter.turn.required", "true")
    for name, settings, hooks, said in (
            ("a smudge filter that fails", (("filter.turn.smudge", "false -pass " + word), required), (), "failed"),
            ("one that is not there", (("filter.turn.smudge", "nosuch -pass " + word), required), (),
             "error: the program git ran was not found: nosuch"),
            ("a process filter that does not start", (("filter.turn.process", "nosuch -pass " + word), required), (), ""),
            ("one that ends at once", (("filter.turn.process", "false -pass " + word), required), (), ""),
            ("a clean filter that fails", (("filter.turn.clean", "false -pass " + word), ("filter.turn.smudge", "cat"),
                                           required), (), ""),
            ("a hook beside a filter", (("filter.turn.smudge", "false -pass " + word), required),
             ("post-checkout", "post-merge", "reference-transaction"), "failed"),
            ("a merge driver", (("merge.turn.driver", "false -pass " + word), ("merge.default", "turn")), (), "")):
        for on in (FEAT, "main"):
            repo, head = world(on, settings, hooks, body="exit 0")
            report, everything = run(repo, head)
            check(word not in everything and said in report, "%s, from %s: its command is nowhere%s" % (
                name, on, ": " + report if word in everything or said not in report else ""))
    repo, head = world(FEAT, hooks=["reference-transaction"])
    report, everything = run(repo, head)
    check(word not in everything and "hook" in report, "a hook that refuses: what it printed is nowhere: " + report)

    # In session-branch mode git's words come through session-branch.py's exceptions: where a hook refuses the commit of the
    # session files, where one cannot be lifted, and where those a filter covers cannot be put back, which is noted, and the
    # clean-up goes through all the same. git runs the last hook after each restore; before the switch it would spoil the lift.
    session = "specifications/PRD-A-1-x/dev-workflows/cost/s1.md"
    covered = (("filter.turn.clean", "cat"), ("filter.turn.smudge", "cat"), ("filter.turn.required", "true"))
    for name, hook, body, done, settings, said in (
            ("a hook that refuses the session branch", "reference-transaction", "grep -q session && exit 1\nexit 0", False, (),
             "session-branch: not run (git update-ref refs/heads/session/me: fatal: "),
            ("a hook beside a file that cannot be written", "post-index-change", "exit 0", True, (),
             "session-branch: not run (git restore --source=HEAD: error: "),
            ("a hook that refuses once the checkout stands on main", "post-checkout", "exit 1", True, covered,
             "%s could not be put back through the filter that applies to it: git restore: git exited 1; nor could 1 more)" % session)):
        other = os.path.join(os.path.dirname(session), "s2.md")
        repo, head = world(FEAT, (("user.initials", "me"), ("workflows.sessionBranch", "true"), *settings), files=(session, other))
        _write(os.path.join(repo, ".git", "info", "attributes"), "specifications/** filter=turn\n" if settings else "")
        for file in (session, other):
            _write(os.path.join(repo, file), "mine\n")
        _write(os.path.join(repo, ".git", "hooks", hook), "#!/bin/sh\n%sset -x\ntrue -pass %s\n%s\n" % (
            "grep -q refs/heads/main .git/HEAD || exit 0\n" if settings else "", word, body), 0o755)
        locked = os.path.dirname(os.path.join(repo, session))
        os.chmod(locked, 0o555 if hook == "post-index-change" else 0o755)
        report, everything = run(repo, head, specs=repo)
        os.chmod(locked, 0o755)
        if hook == "post-index-change" and os.geteuid() == 0:  # root writes it all the same
            continue
        check((word in everything, said in report, "deleted " + FEAT in report) == (False, True, done),
              "session-branch mode, %s: what it printed is nowhere, and git's word is there: %s" % (name, report))

    # A line that opens as git's own do, by a hook or by the command that reaches origin: in the fetch, in the reason of any
    # call that failed, in what is asked of origin and in the push.
    as_gits = "echo 'error: with %s' >&2; exit 1" % word
    reason = """
def said(call, *args):
    try:
        call(*args)
    except Exception as e:
        return m._reason(e)
"""
    for on, said in ((FEAT, "git refused the switch to main: fatal: "), ("main", "not brought up to date: fatal: ")):
        repo, head = world(on, hooks=["reference-transaction", "pre-push"], body=as_gits)
        report, everything = run(repo, head)
        check(word not in everything, "a hook, from %s: its line is nowhere" % on)
        # git 2.43 asks that hook about no switch, so the one after it is refused, in that git's own words for it.
        check(said in report and "hook" in report or "main was not moved: fatal: ref updates aborted by hook" in report,
              "a hook, from %s: git's reason is told: %s" % (on, report))
    got = _call(tmp, "said(sg.sb.git, %r, 'branch', '-D', %r)" % (repo, FEAT), patch=reason)
    check(got.startswith("git branch -D: fatal: ") and "hook" in got and word not in got, "a call that a hook refused: %r" % got)
    got = _call(tmp, "said(m._push_new, sg, %r, %r)" % (repo, head), patch=reason)
    check("was not pushed: error: failed to push some refs" in got and word not in got, "a hook at the push: %r" % got)
    repo, head = world(FEAT, (("core.sshCommand", as_gits),))
    report, everything = run(repo, head, "GIT_SSH_COMMAND")
    check(word not in everything and "not brought up to date: fatal: " in report, "the ssh command at the fetch: " + report)
    got = _call(tmp, "said(m._push_new, sg, %r, %r)" % (repo, head), patch="os.environ.pop('GIT_SSH_COMMAND')\n" + reason)
    check("cannot be read: fatal: " in got and word not in got, "and where origin's branches are asked: %r" % got)
    for usual in ("git@github.com: Permission denied (publickey).", "ERROR: Repository not found.",
                  "ssh: Could not resolve hostname github.com: Name or service not known"):
        repo, head = world("main", (("core.sshCommand", "echo '%s' >&2; echo with %s >&2; exit 255" % (usual, word)),))
        report, everything = run(repo, head, "GIT_SSH_COMMAND")
        check(word not in everything and "not brought up to date: %s fatal: Could not read from remote repository." % usual in report,
              "ssh's and a forge's usual messages say why: " + report)

    # What the limit ends says so: the push, and what is asked of origin.
    repo, head = world(FEAT, hooks=["pre-push"], body="sleep 20")
    got = _call(tmp, "said(m._push_new, sg, %r, %r)" % (repo, head), patch="sg.CAP = 1\n" + reason)
    check(got.endswith(" was not pushed: the push did not finish within 1 s"), "a push that takes too long: %r" % got)
    got = _call(tmp, "said(m._push_new, sg, %r, %r)" % (repo, head),
                patch="sg.LS_REMOTE_CAP = 1\nos.environ['GIT_SSH_COMMAND'] = 'sleep 20; false'\n" + reason)
    _same(got, "origin's branches cannot be read: the ls-remote did not finish within 1 s", "and an answer that does")

    repo, head = world(FEAT)
    _write(os.path.join(tmp, "remote", "acme", os.path.basename(repo) + ".git", "hooks", "pre-receive"),
           "#!/bin/sh\necho not on a Friday\nexit 1\n", 0o755)
    got = _call(tmp, "said(m._push_new, sg, %r, %r)" % (repo, head), patch=reason)
    check(re.search(r"was not pushed: ! \[remote rejected\] \S+ -> \S+ \(pre-receive hook declined\) error: failed to push", got),
          "a push that origin refuses still says why: %r" % got)

    def restored(repo, head, report):
        """What the line on a move broken off names is done, and the run made again: the status between them, the report."""
        for names in re.findall(r"changed or missing: (.*?)(?: \(git status does not show .*?\))?\. Once", report):
            _git(tmp, repo, "restore", "--staged", "--worktree", "--", *names.split(", "))
        for names in re.findall(r"left new files of main's there: (.*?)\. git ", report):
            for file in names.split(", "):
                os.unlink(os.path.join(repo, file))
        _seen(tmp, repo, "mid.bin")
        return _out(tmp, repo, "status", "--porcelain"), run(repo, head)[0]

    # git writes every file and its index, and then cannot move HEAD: session-branch.py's git takes that back
    locks = (("filter.turn.smudge", "touch .git/HEAD.lock; cat"),)
    for on in (FEAT, "main"):
        repo, head = world(on, locks)
        report = run(repo, head)[0]
        check(("broke the move off" in report, _out(tmp, repo, "status", "--porcelain") == "") == (False, True)
              and "HEAD.lock" in report, "from %s: what git had done by then is taken back: %s" % (on, report))
        os.unlink(os.path.join(repo, ".git", "HEAD.lock"))
        _git(tmp, repo, "config", "filter.turn.smudge", "cat")
        status, again = restored(repo, head, report)
        check(status == "" and "on main, up to date" in again, "from %s: and the next run makes the move: %r %s" % (on, status, again))
    hidden = "(git status does not show aa.txt)"
    once = "test -e .git/once || { : > .git/once; exit 1; }; cat"  # a filter that a network failed, say
    for smudge, want in ((once, "changed or missing: aa.txt " + hidden), ("nosuch", " aa.txt, mid.bin " + hidden),
                         (locks[0][1], "changed or missing: aa.txt. Once")):
        repo, head = world(FEAT, (("filter.turn.smudge", smudge), required, ("filter.turn.clean", "cat")))
        _git(tmp, repo, "update-index", "--assume-unchanged", "aa.txt")
        report = run(repo, head)[0]
        check(_read(repo, "aa.txt") == "two\n" and want in report and "part-way" not in report, "a file that git status hides, left "
              "as git wrote it, is "
              "named (%s): %s" % (smudge, report))
    for on in (FEAT, "main"):
        repo, head = world(on, (("filter.turn.smudge", "nosuch"), required))
        _write(os.path.join(repo, "mine.txt"), "mine\n")
        if on == "main":
            _write(os.path.join(repo, "a.txt"), "mine\n")  # an edit that the move does not touch
        report = run(repo, head)[0]
        said = ("git broke the move off and left these files changed or missing: %s. Once what stopped it works again, a filter most "
                "often, look whether anything of yours stands in their place by now, and bring them back\n")
        check(said % "mid.bin" in report and report.count("mid.bin") == 2 and "part-way" not in report,
              "a move broken off half way, from %s: what is left there is named once, and nothing of the user's: %s" % (on, report))
        _git(tmp, repo, "config", "filter.turn.smudge", "cat")
        _git(tmp, repo, "config", "filter.turn.clean", "cat")
        status, again = restored(repo, head, report)
        check((status, _read(repo, "mine.txt"), _read(repo, "mid.bin")) == (
            "M a.txt\n?? mine.txt" if on == "main" else "?? mine.txt", "mine\n", "two\n") and "on main, up to date" in again,
              "and done as named, the next run makes the move: %r %s" % (status, again))
    repo, head = world(FEAT)
    _write(os.path.join(repo, "z.txt"), "mine\n")
    report = run(repo, head)[0]
    check("git refused the switch" in report and "broke the move off" not in report and _read(repo, "z.txt") == "mine\n",
          "a move git refused before it began left nothing: " + report)

    # What reaches origin: ssh by a setting and by the environment, and over http a credential helper and an askpass program.
    repo, head = world(FEAT, (("core.sshCommand", "nosuch -pass " + word),))
    for name, (report, everything) in (("core.sshCommand", run(repo, head, "GIT_SSH_COMMAND")),
                                       ("GIT_SSH_COMMAND", run(repo, head, GIT_SSH_COMMAND="nosuch -pass " + word))):
        check(word not in everything and "not brought up to date: fatal: " in report, name + ": its command is nowhere: " + report)

    class Asks(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(401)
            self.send_header("WWW-Authenticate", 'Basic realm="x"')
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Asks)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        for name, setting in (("a credential helper", ("credential.helper", "!f() { : %s; echo quit=1; }; f" % word)),
                              ("one over several lines", ("credential.helper", "!f() {\nfatal: %s\necho quit=1\n}; f" % word)),
                              ("an askpass program", ("core.askPass", "nosuch -pass " + word))):
            repo, head = world(FEAT, (setting,))
            _git(tmp, repo, "remote", "set-url", "origin", "http://127.0.0.1:%d/acme/%s.git" % (
                server.server_address[1], os.path.basename(repo)))
            report, everything = run(repo, head, "http_proxy", "HTTP_PROXY", "all_proxy", "ALL_PROXY")
            check(word not in everything and "not brought up to date: " in report, name + ": its command is nowhere: " + report)
    finally:
        server.shutdown()
        server.server_close()

    # What session-branch.py's own message lets through, where a process filter does not start.
    repo, head = world(FEAT, (("filter.turn.process", "nosuch -pass " + word), required))
    os.unlink(os.path.join(repo, "mid.bin"))
    got = _call(tmp, "said()", patch="""
def said():
    try:
        m._sg().sb.git(%r, "restore", "--", "mid.bin")
    except Exception as e:
        return m._reason(e)
""" % repo)
    check(got.startswith("git restore --: ") and word not in got, "nor in the reason of a call that failed: %r" % got)
    with open(os.path.join(HERE, "session-branch.py"), encoding="utf-8") as fh:
        source = fh.read()
    # Each exception made of a call's words or of another exception's carries the call: by _refused and by _within. Of the two
    # besides them the one names a signal, and the other is the replay's, which no run of this command makes.
    found = {part.split("(")[0] for part in source[:source.index("\ndef selftest():")].split("\ndef ")[1:]
             if re.search(r"NotRun\([^\n]*(\bquoted\(r\b|\bstr\(e\)|, e\b|\bfailed\[)|= failed\[0\]", part)}
    _same(found, {"_refused", "_within", "_pulled", "_undo_partial"}, "and each exception that quotes one carries the call")

    # The clean-up pull request's push, and forge.py's.
    repo, head = world(FEAT, hooks=["pre-push"])
    said = """
def said(*args):
    try:
        return m._push_new(sg, *args)
    except Exception as e:
        return m._reason(e)
"""
    got = _call(tmp, "said(%r, %r)" % (repo, head), patch=said)
    check(word not in str(got) and "was not pushed" in got, "a hook before the push: what it printed is nowhere: %r" % got)
    _git(tmp, repo, "config", "core.sshCommand", "nosuch -pass " + word)
    got = _call(tmp, "said(%r, %r)" % (repo, head), patch="os.environ.pop('GIT_SSH_COMMAND')\n" + said)
    check(word not in str(got) and "cannot be read" in got, "nor ssh's command there: %r" % got)
    repo, _ = _on_gitlab(tmp, "lab")
    _git(tmp, repo, "checkout", "-qb", FEAT)
    _commit(tmp, repo, "a.txt")
    _write(os.path.join(tmp, "body.md"), "text\n")
    _write(os.path.join(repo, ".git", "hooks", "pre-push"), "#!/bin/sh\nset -x\necho 'error: with %s'\nexit 1\n" % word, 0o755)
    r = subprocess.run([sys.executable, os.path.join(HERE, "forge.py"), "push", "--repo", repo, "--branch", FEAT, "--target",
                        "main", "--title", "t", "--body-file", os.path.join(tmp, "body.md")], env=_env(tmp), capture_output=True,
                       text=True)
    got = json.loads(r.stdout)
    check(word not in r.stdout + r.stderr and got["pushed"] is False and "failed to push some refs" in got["why"],
          "and forge.py says no more: %s%s" % (r.stdout, r.stderr))


def group_settle_held(tmp):
    """after-merge.py settle: what became of a merged branch's later commits, by its pull request's head and origin's
    default branch."""
    _tools(tmp)
    seen = []

    def world(*later, how=("--no-ff", "--no-commit")):
        """A checkout standing on FEAT, merged into origin's main by <how>, with one commit there since and <later>
        ones on FEAT; the local main holds origin's. And the merged head."""
        seen.append("held%d" % len(seen))
        repo = _clone(tmp, seen[-1])
        _git(tmp, repo, "checkout", "-qb", FEAT)
        _commit(tmp, repo, "a.txt")
        _git(tmp, repo, "push", "-q", "origin", FEAT, "HEAD:refs/pull/7/head")
        head = _out(tmp, repo, "rev-parse", "HEAD")
        land(repo, *how)
        _commit(tmp, repo, "news")
        _git(tmp, repo, "push", "-q", "origin", "main")
        _git(tmp, repo, "checkout", "-q", FEAT)
        for name in later:
            _commit(tmp, repo, name)
        return repo, head

    def land(repo, *how, push=True):
        """FEAT merged into main by <how>, or its last commit picked there, and HEAD on main."""
        _git(tmp, repo, "checkout", "-q", "main")
        if how == ("pick",):
            _git(tmp, repo, "cherry-pick", "-x", FEAT)
        else:
            _git(tmp, repo, "merge", "-q", *how, FEAT)
            _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "take " + FEAT)
        if push:
            _git(tmp, repo, "push", "-q", "origin", "main")

    def settle(repo, head, patch=None, **kw):
        """(deleted, ahead, record, HEAD's branch) of FEAT's entry, and why it was kept. Every commit the branch lost is
        in the merged head or on the main that origin has."""
        tip = _out(tmp, repo, "rev-parse", FEAT)
        entry = _settle(tmp, _planning(repo, head, **kw), patch=patch)["repos"][0]
        b = entry["branches"][0]
        bare = os.path.join(tmp, "remote", "acme", os.path.basename(repo) + ".git")
        main = _out(tmp, bare, "rev-parse", "main")
        if b["deleted"] and (_out(tmp, repo, "rev-list", tip, "--not", *([head] if head else []), main)
                             or _out(tmp, repo, "rev-parse", "-q", "--verify", FEAT)):
            raise AssertionError("a commit was lost: %r" % entry)
        if bool(b["look"]) != ("change nothing" in (b["kept"] or "")):
            raise AssertionError("not said to be read: %r" % entry)
        return (b["deleted"], b["ahead"], b["record"], _out(tmp, repo, "branch", "--show-current")), b["kept"] or ""

    def rewrite(repo):
        """origin's main moved back to before what FEAT took in, unknown to <repo>."""
        bare = os.path.join(tmp, "remote", "acme", os.path.basename(repo) + ".git")
        _git(tmp, bare, "update-ref", "refs/heads/main", _out(tmp, repo, "rev-parse", "origin/main~2"))

    gone, squash = (True, 0, "removed", "main"), ("--squash",)
    repo, head = world()
    _git(tmp, repo, "merge", "-q", "--ff-only", "origin/main")
    check(settle(repo, head) == (gone, ""),
          "a branch that took main in by a fast-forward goes, and the checkout leaves it")
    repo, head = world(how=squash)
    _git(tmp, repo, "rebase", "-q", "origin/main")
    check(settle(repo, head) == (gone, ""), "so does one rebased onto main")
    repo, head = world(how=squash)
    _git(tmp, repo, "merge", "-q", "--no-edit", "origin/main")
    said, kept = settle(repo, head)
    check((said, kept) == ((False, 0, "kept", FEAT), "commits on it that neither the merged pull request nor main holds: 1, "
                           "though together they change nothing that main lacks"),
          "a merge commit of its own with no work in it keeps it, and asks for no pull request")
    repo, head = world("more")
    _git(tmp, repo, "revert", "--no-edit", "HEAD")
    said, kept = settle(repo, head)
    check((said, kept) == ((False, 0, "kept", FEAT), "commits on it that neither the merged pull request nor main "
                           "holds: 2, though together they change nothing that main lacks"),
          "so do a commit and its revert, whose content main never held")
    # An idea taken back is no work of the sum, and it stands nowhere else: the user is shown it, and the run deletes nothing.
    for tag in (False, True):
        repo, head = world("idea.txt")
        _git(tmp, repo, *(("tag", "idea") if tag else ("status",)))
        _git(tmp, repo, "revert", "--no-edit", "HEAD")
        _git(tmp, repo, "checkout", "-q", "main")
        lines = []
        _settle(tmp, _planning(repo, head, loose=False), said=lines)
        line = next(x for x in lines if "kept " + FEAT in x)
        check("2 later commits on it, which together change nothing that main lacks. No other branch or tag holds %s. Look at them: "
              % ("1 of them" if tag else "them") in line and line.endswith("\u2014 and if you need none of them, delete %s here "
                                                                           "yourself (not named again)" % FEAT),
              "an idea and its revert are said to be there: " + line)
        shown = subprocess.run(["sh", "-ec", re.search(r"Look at them: (.*?) \u2014", line)[1]], check=True, capture_output=True,
                               text=True, env=_env(tmp)).stdout
        check(shown.count("\ncommit ") == 1 and "+++ b/idea.txt" in shown, "and the command shows both, and none that merged")
    repo, head = world(how=squash)
    _git(tmp, repo, "merge", "-q", "--no-edit", "origin/main")
    _commit(tmp, repo, "more")
    said, kept = settle(repo, head)
    check((said, "holds: 2" in kept, "change nothing" in kept) == ((False, 2, "removed", FEAT), True, False),
          "with one more commit it is unmerged work, and both are counted")
    stays = (False, 0, "removed", "main")
    for how, want in ((("--no-ff", "--no-commit"), gone), (("--ff-only",), gone), (squash, stays), (("pick",), stays)):
        repo, head = world("more", how=squash if how != ("--ff-only",) else ("--ff-only",))
        if how == ("--ff-only",):
            _git(tmp, repo, "rebase", "-q", "origin/main")
        land(repo, *how)
        said, kept = settle(repo, head)
        check((said, "together they change nothing" in kept) == (want, not want[0]),
              "a later commit merged by hand, or by a second pull request, is held by its own commit alone: " + how[0])
    repo, head = world("more")
    check(settle(repo, head)[0] == (False, 1, "removed", FEAT),
          "one that is not merged keeps the branch, and is counted")
    repo, head = world("more")
    land(repo, "--no-ff", "--no-commit", push=False)
    check(settle(repo, head)[0] == (False, 1, "removed", "main"), "so does one that is on the local main alone")

    repo, head = world()
    _git(tmp, repo, "merge", "-q", "--ff-only", "origin/main")
    said, kept = settle(repo, head, offline=True)
    check((said, "origin's main could not be fetched" in kept) == ((False, 0, "kept", FEAT), True),
          "where check could not fetch main, what it holds decides nothing, and the record stays")
    repo, head = world()
    check(settle(repo, head, offline=True) == (gone, ""), "but a branch the merged head holds goes all the same")
    def beside():
        """world, FEAT having taken main in, the checkout on a branch it does not leave, so that nothing is pulled."""
        repo, head = world()
        _git(tmp, repo, "merge", "-q", "--ff-only", "origin/main")
        _git(tmp, repo, "checkout", "-qb", "feat/other", "main~2")
        return repo, head

    for name, start in (("standing on it", world), ("standing on another branch", beside)):
        repo, head = start()
        if start is world:
            _git(tmp, repo, "merge", "-q", "--ff-only", "origin/main")
        rewrite(repo)
        said, kept = settle(repo, head)
        check((said[0], said[2], "rewritten" in kept) == (False, "kept", True),
              "a main rewritten on origin since check keeps the branch, " + name)
    repo, head = beside()
    rewrite(repo)
    _write(os.path.join(tmp, "ssh-down"), "")
    said, kept = settle(repo, head)
    os.unlink(os.path.join(tmp, "ssh-down"))
    check((said[0], said[2], "origin/main could not be fetched" in kept, "TOKEN" in kept)
          == (False, "kept", True, False), "and so does one that cannot be fetched again")
    repo, head = world()
    _git(tmp, repo, "branch", "-q", "-u", "origin/" + FEAT, FEAT)  # by which branch -d takes it for merged
    _git(tmp, repo, "checkout", "-qb", "feat/other", "main~2")
    rewrite(repo)
    said, kept = settle(repo, None)
    check((said[0], said[2], "rewritten" in kept) == (False, "kept", True), "on git's word alone too")
    repo, head = beside()
    _git(tmp, repo, "branch", "feat/two", FEAT)
    calls = len(_lines(tmp, "ssh.log"))
    got = _settle(tmp, _planning(repo, head), _planning(repo, head, branch="feat/two"))["repos"][0]
    check(([b["deleted"] for b in got["branches"]], got["pulled"], len(_lines(tmp, "ssh.log")) - calls)
          == ([True, True], None, 1), "one fetch serves every branch of the repository")
    repo, head = world()
    _git(tmp, repo, "checkout", "-qb", "feat/other", "main~2")
    calls = len(_lines(tmp, "ssh.log"))
    check(settle(repo, head)[0] == (True, 0, "removed", "feat/other") and len(_lines(tmp, "ssh.log")) == calls,
          "and none is made for a branch the merged head holds")

    repo, head = world()
    _git(tmp, repo, "merge", "-q", "--ff-only", "origin/main")
    late = _out(tmp, repo, "commit-tree", "-p", FEAT, "-m", "late", FEAT + "^{tree}")
    said, kept = settle(repo, head, patch="""
real, calls = m._count, []
def count(sg, root, *args):
    n = real(sg, root, *args)
    calls.append(n)
    if len(calls) == 2:
        sg.sb.git(root, "update-ref", "refs/heads/%s", "%s")
    return n
m._count = count
""" % (FEAT, late))
    check((said[0], said[2], _out(tmp, repo, "rev-parse", FEAT)) == (False, "kept", late),
          "a commit made on the branch while it is looked at a second time is not deleted with it")


def group_fetches(tmp):
    """after-merge.py's fetches: they move no local ref whatever mapping is configured, and drop no ref but one settle
    is done with."""
    _tools(tmp)
    repo, head = _merged(tmp, "mapped")
    bare = os.path.join(tmp, "remote", "acme", "mapped.git")
    for branch, at in (("main", "main"), ("bystander", "main"), ("mine", FEAT), ("pr/7", "main")):
        _git(tmp, repo, "update-ref", "refs/heads/" + branch,
             _out(tmp, repo, "commit-tree", "-p", at, "-m", "unpushed", at + "^{tree}"))
    _git(tmp, repo, "tag", "mine", "main")
    _git(tmp, repo, "tag", "both", "main")
    _git(tmp, bare, "tag", "both", "main")
    _git(tmp, repo, "update-ref", "refs/remotes/origin/gone", "main")
    for key, value in (("remote.origin.fetch", "+refs/heads/*:refs/heads/*"),
                       ("remote.origin.fetch", "+refs/pull/*/head:refs/heads/pr/*"),
                       ("remote...fetch", "+refs/remotes/origin/main:refs/heads/bystander"),
                       ("remote.origin.tagOpt", "--tags"), ("fetch.prune", "true"), ("fetch.pruneTags", "true")):
        _git(tmp, repo, "config", "--add", key, value)

    def refs():
        return set(_out(tmp, repo, "for-each-ref", "refs/heads", "refs/tags").splitlines())

    before, item = refs(), _planning(repo, head)
    _gh_says(tmp, _pr(7, FEAT, repo="mapped", headRefOid=head))
    got = _check(tmp)["items"][0]
    check((got["state"], got["offline"], refs()) == ("merged", False, before),
          "check's fetch moves and prunes no local branch or tag, whatever mapping is configured")
    there = set(_out(tmp, repo, "for-each-ref", "--format=%(refname)", "refs/remotes").splitlines())
    check(there == {"refs/remotes/origin/" + x for x in ("HEAD", "main", "gone", FEAT)},
          "nor any ref of a branch origin deleted")

    unread = _out(tmp, bare, "commit-tree", "-p", head, "-m", "theirs", head + "^{tree}")
    _git(tmp, bare, "update-ref", "refs/pull/7/head", unread)
    s = _settle(tmp, dict(item, merged_head=unread))["repos"][0]
    feat = "%s commit\trefs/heads/%s" % (head, FEAT)
    check(("diverged" in (s["pull_error"] or ""), before - refs(), refs() - before) == (True, {feat}, set()),
          "nor do settle's, which delete the merged branch alone")
    _git(tmp, repo, "reset", "-q", "--hard", "refs/remotes/origin/main~1")
    _git(tmp, repo, "checkout", "-qb", FEAT, head)
    before = refs()
    s = _settle(tmp, _planning(repo, head))["repos"][0]
    moved = {line.split("\t")[1] for line in before ^ refs()}
    check((s["switched"], s["pulled"], moved) == (True, True, {"refs/heads/main", "refs/heads/" + FEAT}),
          "and bringing the default branch forward moves that branch alone")

    repo, head = _merged(tmp, "ended")
    asked, path = os.path.join(tmp, "asked"), os.path.join(tmp, "plan.json")
    _write(path, json.dumps({"items": [_planning(repo, head, folder=None, unit_folder=None)], "specs": EMPTY["specs"]}))
    p = subprocess.Popen([sys.executable, os.path.join(HERE, "after-merge.py"), "settle", "--plan", path], stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, env=dict(_env(tmp), GIT_SSH_COMMAND="touch '%s'; sleep 20; false" % asked))
    while p.poll() is None and not os.path.exists(asked):
        time.sleep(0.05)
    p.terminate()
    said = p.communicate(timeout=50)
    check((p.returncode, *said, _out(tmp, repo, "branch", "--show-current"), "settled" in json.loads(_read(path)))
          == (-signal.SIGTERM, b"", b"", FEAT, False), "a signal that comes while origin is asked ends the run there, with nothing moved "
          "after it: %s %s" % (p.returncode, said))

    _no_records()
    outer = _clone(tmp, "outer")
    _clone(tmp, "inner")
    _git(tmp, outer, "submodule", "--quiet", "add", "git@github.com:acme/inner.git", "inner")
    _git(tmp, outer, "config", "fetch.recurseSubmodules", "true")
    _op().write(_rec(repo_path=outer, slug="acme/outer"))
    bare = os.path.join(tmp, "remote", "acme", "outer.git")
    _git(tmp, bare, "update-ref", "refs/heads/main", _out(tmp, bare, "commit-tree", "-p", "main", "-m", "x", "main^{tree}"))
    calls = len(_lines(tmp, "ssh.log"))
    _check(tmp)
    check(len(_lines(tmp, "ssh.log")) == calls + 2, "no fetch reaches into a submodule")


def group_foreign_refs(tmp):
    """No call drops or adds a tracking ref that is not its own: a teammate's deleted branch can be the last name of a
    commit. settle drops one alone, that of a branch it is done with, where nothing is lost."""
    _tools(tmp)
    specs, api = _clone(tmp, "specs"), _clone(tmp, "api")
    folder = "specifications/PRD-PRD-12-orders"
    _write(os.path.join(specs, folder, "prd.md"), "---\nkind: prd\nkey: PRD-12\n---\n")
    for n in range(21):
        _write(os.path.join(specs, folder, "dev-workflows", "resume", "%02d.md" % n),
               _pointer("%02d.md" % (n - 1) if n else "none"))
    _commit(tmp, specs, "notes")
    _git(tmp, specs, "push", "-q", "origin", "main")
    _branch(tmp, specs, "design/PRD-12-x", merged=True)
    _branch(tmp, api, "feat/PRD-12-x", merged=True)
    foreign = ("spike/idea", "design/PRD-99-z", "feat/theirs")
    for repo in (specs, api):
        _git(tmp, repo, "config", "fetch.prune", "true")
        for name in foreign:
            _branch(tmp, repo, name)
            _git(tmp, repo, "branch", "-qD", name)
            _git(tmp, os.path.join(tmp, "remote", "acme", os.path.basename(repo) + ".git"), "branch", "-D", name)

    def refs():
        return {(repo, line) for repo in (specs, api) for line in _out(
            tmp, repo, "for-each-ref", "refs/remotes").splitlines() if line.endswith(foreign)}

    before = refs()
    heads = {name: _out(tmp, repo, "rev-parse", name) for repo, name in ((specs, "design/PRD-12-x"), (api, "feat/PRD-12-x"))}
    _gh_says(tmp, _pr(1, "design/PRD-12-x", repo="specs", headRefOid=heads["design/PRD-12-x"]),
             _pr(2, "feat/PRD-12-x", headRefOid=heads["feat/PRD-12-x"]))
    got = _check(tmp, "--specs", specs, "--cwd", api)
    check((got["fallback"], len(before), refs()) == (True, 6, before), "a teammate's deleted branch keeps its ref through "
          "a check of the known sets")
    for repo, kind, branch in ((specs, "specs", "design/PRD-12-x"), (api, "code", "feat/PRD-12-x")):
        name = os.path.basename(repo)
        _op().write(_rec(repo_path=repo, slug="acme/" + name, branch=branch, kind=kind, key="PRD-12", pr=None, url=None))
    path = _json(tmp, "check", "--specs", specs)["plan"]
    check((len(json.loads(_read(path))["looked"]["checks"]), refs()) == (1, before), "through a check of the records")
    got = _json(tmp, "settle", "--plan", path)
    check((sum("deleted" in line for line in got["report"]), refs()) == (2, before), "through settle")
    _json(tmp, "prune", "--plan", path)
    check((json.loads(_read(path))["cleanup"]["opened"]["error"], refs()) == (None, before), "and through prune")

    one = os.path.join(tmp, "one")
    _git(tmp, tmp, "clone", "-q", "--single-branch", "git@github.com:acme/api.git", one)
    _branch(tmp, api, "feat/other")
    _no_records()
    _op().write(_rec(repo_path=one, branch="feat/PRD-12-x", pr=None, url=None))
    _check(tmp)
    check(set(_out(tmp, one, "for-each-ref", "--format=%(refname:lstrip=3)", "refs/remotes").splitlines())
          == {"HEAD", "main", "feat/PRD-12-x"}, "a clone of one branch gains the recorded one and no other")

    def tracked(name, gone=True, beyond=False):
        """Whether origin/FEAT stands after settle, FEAT deleted on origin where <gone>, its ref one commit further
        where <beyond>."""
        repo, head = _merged(tmp, name)
        if beyond:
            at = _out(tmp, repo, "commit-tree", "-p", head, "-m", "theirs", head + "^{tree}")
            _git(tmp, repo, "push", "-q", "origin", at + ":refs/heads/" + FEAT)
        if gone:
            _git(tmp, os.path.join(tmp, "remote", "acme", name + ".git"), "branch", "-D", FEAT)
        _no_records()
        _op().write(_rec(repo_path=repo, slug="acme/" + name, pr=7, url=None))
        _gh_says(tmp, _pr(7, FEAT, repo=name, headRefOid=head))
        got = _settle(tmp, *_check(tmp)["items"])["repos"][0]["branches"][0]
        if not got["deleted"]:
            raise AssertionError(got)
        return bool(_out(tmp, repo, "rev-parse", "-q", "--verify", "refs/remotes/origin/" + FEAT))

    check(not tracked("gone"), "settle drops the ref of the branch it is done with, where origin deleted it")
    check(tracked("stands", gone=False), "not where origin still has the branch")
    check(tracked("further", beyond=True), "nor where the ref holds a commit nothing merged")


def group_settle_broken(tmp):
    """after-merge.py where a move is broken off half way: what is said of it, done as a user does it. session-branch.py's git
    takes back what it can of it; under GAVE_UP all of it is left to the user."""
    _tools(tmp)
    allow, made = ("-c", "protocol.file.allow=always"), [0]
    lib = _repo(tmp, "lib")
    _git(tmp, lib, "checkout", "-qb", "main")
    _commit(tmp, lib, "l.txt", "one\n")
    first = _out(tmp, lib, "rev-parse", "HEAD")
    _commit(tmp, lib, "l.txt", "two\n")
    second = _out(tmp, lib, "rev-parse", "HEAD")
    breaks, locks = "nosuch", "touch .git/HEAD.lock; cat"

    def world(on="main", many=1, smudge=breaks, more=0, mine=lambda repo: None, main=lambda repo: None):
        """(a checkout on <on>, the merged head): origin's main changes <many> files, two of odd names, and the submodule p,
        and has <more> new ones and z.bin, which a filter covers, last; then <mine>."""
        made[0] += 1
        name = "b%d" % made[0]
        repo = _clone(tmp, name)
        _git(tmp, repo, *allow, "submodule", "add", "-q", lib, "p")
        _git(tmp, os.path.join(repo, "p"), "checkout", "-q", "--detach", first)
        _write(os.path.join(repo, ".gitattributes"), "*.bin filter=turn\n")
        files = ["f%d.txt" % n for n in range(many)] + ["a*.txt", ":(x) y.txt", "z.bin"]
        for file in files + ["ab.txt", "keep.cfg", "README", "k/in.txt"]:
            _write(os.path.join(repo, file), "one\n")
        _git(tmp, repo, "add", "-A")
        _git(tmp, repo, "commit", "-qm", "base")
        _git(tmp, repo, "push", "-q", "origin", "main")
        _git(tmp, repo, "checkout", "-qb", FEAT)
        _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "a")
        head = _out(tmp, repo, "rev-parse", "HEAD")
        _git(tmp, repo, "push", "-q", "origin", FEAT, "HEAD:refs/pull/7/head")
        theirs = repo + "-theirs"
        _git(tmp, tmp, "clone", "-q", os.path.join(tmp, "remote", "acme", name + ".git"), theirs)
        for file in files + ["new/" + "n" * 40 + "%d.txt" % n for n in range(more)]:
            _write(os.path.join(theirs, file), "two\n")
        main(theirs)
        _git(tmp, theirs, "add", "-Af")
        _git(tmp, theirs, "update-index", "--cacheinfo", "160000,%s,p" % second)
        _git(tmp, theirs, "commit", "-qm", "on")
        _git(tmp, theirs, "push", "-q", "origin", "main")
        _git(tmp, repo, "checkout", "-q", on)
        for file in files:  # an older time, so that git asks no filter whether they changed
            os.utime(os.path.join(repo, file), ns=(10 ** 18 + 1, 10 ** 18 + 1))
        _git(tmp, repo, "status")
        for key, value in (("smudge", smudge), ("clean", "cat"), ("required", "true")):
            _git(tmp, repo, "config", "filter.turn." + key, value)
        mine(repo)
        return repo, head

    def settle(repo, head, patch=None):
        """(settle's entry, its notes on a move broken off)."""
        entry = _settle(tmp, _planning(repo, head, loose=False), patch=patch)["repos"][0]
        return entry, [x for x in entry["notes"] if any(y in x for y in ("broke the move off", "cannot be told", "while git was"))]

    def follow(repo, notes):
        """The files that <notes> name as changed or missing brought back, once what broke the move off is mended."""
        _git(tmp, repo, "config", "filter.turn.smudge", "cat")
        with contextlib.suppress(FileNotFoundError):
            os.unlink(os.path.join(repo, ".git", "HEAD.lock"))
        for names in re.findall(r"changed or missing: (.*?)(?: \(git status does not show .*?\))?\. Once", " ".join(notes)):
            _git(tmp, repo, "--literal-pathspecs", "-c", "submodule.recurse=false", "restore", "--ignore-skip-worktree-bits",
                 "--staged", "--worktree", "--", *names.split(", "))
        for names in re.findall(r"version staged of (.*?), with no file of it written", " ".join(notes)):
            _git(tmp, repo, "reset", "-q", "--", *names.split(", "))

    def recurse(ignore):
        def mine(repo):
            _git(tmp, repo, "config", "submodule.recurse", "true")
            _git(tmp, repo, "config", "submodule.p.ignore", ignore)
            _git(tmp, os.path.join(repo, "p"), "fetch", "-q")
            _write(os.path.join(repo, "p", "l.txt"), "mine\n")
        return mine

    def marked(repo):
        _git(tmp, repo, "update-index", "--assume-unchanged", "keep.cfg")
        _write(os.path.join(repo, "keep.cfg"), "mine\n")

    def later(file):
        return lambda repo: _write(os.path.join(repo, file), "mine\n")

    nothing = lambda repo: None
    for on in (FEAT, "main"):
        repo, head = world(on, many=1, mine=marked, smudge="echo again > keep.cfg; exit 1")
        entry, notes = settle(repo, head)
        check(any(x.startswith("keep.cfg changed while git was at it") for x in notes) and _read(repo, "keep.cfg") == "again\n",
              "from %s: a marked file that somebody wrote meanwhile is named, and left: %s" % (on, notes))
    for name, on, smudge, mine, after, file in (
            ("an edit in a marked file", "main", breaks, marked, nothing, "keep.cfg"),
            ("an edit in a submodule, which a setting hides", "main", breaks, recurse("all"), nothing, "p/l.txt"),
            ("the same, git's index written", "main", locks, recurse("all"), nothing, "p/l.txt"),
            ("the same, hidden in part", "main", locks, recurse("dirty"), nothing, "p/l.txt"),
            ("the same, from the branch", FEAT, locks, recurse("all"), nothing, "p/l.txt"),
            ("an edit made after the report", "main", breaks, nothing, later("keep.cfg"), "keep.cfg"),
            ("one in a file that a name of the list matches as a pattern", "main", breaks, nothing, later("ab.txt"), "ab.txt")):
        for patch in (None, GAVE_UP):
            kw = name + (", nothing taken back" if patch else "")
            repo, head = world(on, smudge=smudge, mine=mine)
            entry, notes = settle(repo, head, patch)
            after(repo)
            follow(repo, notes)
            _same((_read(repo, file), [_read(repo, x) for x in ("f0.txt", "a*.txt", ":(x) y.txt", "z.bin")]),
                  ("mine\n", ["one\n"] * 4), "%s: what git left is named, and nothing of the user's: %s" % (kw, notes))
            index = [x for x in _out(tmp, repo, "ls-files", "-s", "p").split() if len(x) == 40]
            _same(index, [first], kw + ": and what git's index had of the submodule is taken back, hidden or not")
            if smudge == breaks:
                _same(notes, ["git broke the move off and left these files changed or missing: %s. Once what stopped it works again, a "
                              "filter most often, look whether anything of yours stands in their place by now, and bring them back" %
                              (":(x) y.txt, a*.txt, f0.txt, z.bin" if patch else "z.bin")], kw + ": each file that is left, no "
                      "other, and no command")

    # More files than a line names.
    for many, more in ((3, 0), (300, 60)):
        repo, head = world(many=many, more=more)
        entry, notes = settle(repo, head, GAVE_UP)
        at, names = "~/" + os.path.basename(repo), [":(x) y.txt", "a*.txt"] + sorted("f%d.txt" % n for n in range(many))[:3]
        fresh = sorted("new/" + "n" * 40 + "%d.txt" % n for n in range(more))
        want = ["git broke the move off and left these files changed or missing: %s and %d more (git -C %s status lists them, beside "
                "anything you changed yourself). Once what stopped it works again, a filter most often, look whether anything of "
                "yours stands in their place by now, and bring them back" % (", ".join(names), many - 2, at)]
        want += ["git broke the move off and left new files of main's there: %s and %d more. git -C %s status -u lists them, beside "
                 "any of your own, and the next move is refused while they stand" % (", ".join(fresh[:5]), more - 5, at)] * bool(more)
        _same(notes, want, "more than five files: the first five, how many more, and what lists them")
        _same([x for x in os.listdir(tmp) if x.startswith("plan.json")], ["plan.json"], "and no file beside the plan")
    listed = _out(tmp, repo, "status", "--porcelain", "-u", "-z").split("\0")
    check(len(listed) == 364 and all(name in "\n".join(listed) for name in fresh), "and git status lists them all: %d" % len(listed))
    follow(repo, [])
    _git(tmp, repo, "restore", ".")
    for name in fresh[1:]:
        os.unlink(os.path.join(repo, name))
    entry, _ = settle(repo, head)
    check(fresh[0] in entry["pull_error"] and _read(repo, "z.bin") == "one\n", "while one new file stands the next move is "
          "refused: " + entry["pull_error"])
    os.unlink(os.path.join(repo, fresh[0]))
    _git(tmp, repo, "config", "filter.turn.smudge", breaks)
    _in_one_tick(repo, "z.bin")  # as the restore above leaves it on a fast machine
    entry, notes = settle(repo, head)
    check(len(notes) == 1 and "changed or missing: z.bin. Once" in notes[0], "where git's work can be taken back, all but the one "
          "file is, also where it was not told before the move whether that had changed: %s" % notes)
    follow(repo, notes)
    settle(repo, head)
    _same((_read(repo, "z.bin"), _read(repo, fresh[0])), ("two\n", "two\n"), "and is made once none does")
    repo, head = world(more=1, main=lambda repo: _write(os.path.join(repo, "b.ign"), "two\n"), mine=lambda repo: _write(
        os.path.join(repo, ".git", "info", "exclude"), "*.ign\n"))
    note, at = settle(repo, head, GAVE_UP)[1][1], os.path.basename(repo)
    check(note.endswith("there: b.ign, new/%s0.txt. git -C ~/%s status -u lists them, but not b.ign, which you have git ignore, "
                        "beside any of your own, and the next move is refused while they stand" % ("n" * 40, at)), "one that git "
          "ignores is said to be in no status: " + note)

    # Files that git rewrote, or took away, and that a mark hides from every status: named and brought back like the others.
    for on in (FEAT, "main"):
        for mark in ("assume-unchanged", "skip-worktree"):
            repo, head = world(on, many=2, mine=lambda repo: _git(tmp, repo, "update-index", "--" + mark, "f0.txt", "z.bin"),
                               main=lambda repo: None)
            entry, notes = settle(repo, head)
            check(_read(repo, "f0.txt") == "two\n" and not os.path.exists(os.path.join(repo, "z.bin")) and "f0.txt" not in _out(
                tmp, repo, "status", "--porcelain"), "%s, %s: git wrote one, took one away, and shows neither" % (on, mark))
            check(len(notes) and "(git status does not show f0.txt, z.bin)" in notes[0], "both are named: %s" % notes)
            follow(repo, notes)
            tags = [x[:1] for x in _out(tmp, repo, "ls-files", "-v", "f0.txt", "z.bin").splitlines()]
            _same(([_read(repo, x) for x in ("f0.txt", "f1.txt", "z.bin")], tags), (["one\n"] * 3, [
                "h" if mark[0] == "a" else "S"] * 2), "%s, %s: and what is named can be brought back, the marks kept" % (on, mark))
    hidden = ["f%d.txt" % n for n in range(9)]
    repo, head = world(many=9, mine=lambda repo: _git(tmp, repo, "update-index", "--assume-unchanged", *hidden))
    notes = settle(repo, head)[1]
    check(len(notes) == 1 and "(git status does not show %s)" % ", ".join(hidden) in notes[0],
          "each that no status shows is named, however many: %s" % notes)

    # A file that main turned into a folder, or into a submodule: git restore would take the folder with all in it.
    def turned(repo):
        os.unlink(os.path.join(repo, "ab.txt"))
        _write(os.path.join(repo, "ab.txt", "in.txt"), "two\n")

    def linked(repo):
        os.unlink(os.path.join(repo, "ab.txt"))
        _git(tmp, repo, "clone", "-q", lib, "ab.txt")

    for main in (turned, linked):
        repo, head = world(main=main)
        entry, notes = settle(repo, head, GAVE_UP)
        check(os.path.isdir(os.path.join(repo, "ab.txt")) and "git broke the move off, and %s stands in the place of ab.txt: %sbring "
              "back what stood there" % (("a folder", "move what is yours out of there first, then ") if main is turned else (
                  "an empty folder", "")) in notes and " ab.txt" not in notes[0], "a folder in a file's place is said to be there, "
              "by a line of its own: %s" % notes)
        later("ab.txt/mine.txt")(repo)
        follow(repo, notes)
        _same((_read(repo, "ab.txt", "mine.txt"), _read(repo, "f0.txt")), ("mine\n", "one\n"), "and what the others name is "
              "beside it")

    # The other way round: a folder that main turned into a file, or a link, which git wrote where the folder stood.
    for kind in (lambda at: _write(at, "two\n"), lambda at: os.symlink("README", at)):
        repo, head = world(main=lambda repo: (shutil.rmtree(os.path.join(repo, "k")), kind(os.path.join(repo, "k"))))
        notes = settle(repo, head, GAVE_UP)[1]
        check(not os.path.isdir(os.path.join(repo, "k")) and len(notes) == 2 and "k/in.txt" in notes[0] and "left new files of "
              "main's there: k. git " in notes[1], "what stands where the folder stood is named too: %s" % notes)
        follow(repo, [])
        os.unlink(os.path.join(repo, "k"))
        follow(repo, notes)
        entry = settle(repo, head)[0]
        _same((entry["pulled"], os.path.isdir(os.path.join(repo, "k"))), (True, False), "and once it is gone, and the files are "
              "back, the next run makes the move")
        for on in (FEAT, "main"):
            repo, head = world(on, main=lambda repo: (shutil.rmtree(os.path.join(repo, "k")), kind(os.path.join(repo, "k"))))
            notes = [x for x in settle(repo, head)[1] if "fast-forwarded" not in x]
            _same((_read(repo, "k", "in.txt"), len(notes), "changed or missing: z.bin. Once" in notes[0]), ("one\n", 1, True),
                  "from %s: where git's work is taken back the folder stands again, and nothing is said of it" % on)

    # git's index written, and a file that a sparse checkout leaves out.
    def sparse(repo):
        _git(tmp, repo, "sparse-checkout", "set", "--no-cone", "/*", "!/f0.txt")

    for on, patch in ((FEAT, None), ("main", None), (FEAT, GAVE_UP), ("main", GAVE_UP)):
        repo, head = world(on, smudge=locks, mine=sparse)
        entry, notes = settle(repo, head, patch)
        check("git broke the move off and left main's version staged of f0.txt, p, with no file of it written. Put each back with "
              "git -C ~/%s reset -- <file>, which touches no file, only what is staged of that one" % os.path.basename(repo)
              in notes and len(notes) == 1 + bool(patch), "%s: what git staged is named though no file of it is here: %s" % (
                  on, notes))
        follow(repo, notes)
        _seen(tmp, repo, "z.bin")
        status = _out(tmp, repo, "status", "--porcelain")
        entry, notes = settle(repo, head)
        _same((status, notes, _read(repo, "a*.txt"), os.path.exists(os.path.join(repo, "f0.txt"))), ("", [], "two\n", False),
              "%s: and with that done the next run makes the move" % on)

    # A mark hides a file from every status, but not each such file is git's work.
    def as_main_has_it(repo):
        _git(tmp, repo, "update-index", "--assume-unchanged", "f0.txt")
        _write(os.path.join(repo, "f0.txt"), "two\n")

    for on in (FEAT, "main"):
        repo, head = world(on, smudge="cat", mine=as_main_has_it)
        entry, notes = settle(repo, head)
        _same((notes, _read(repo, "f0.txt")), ([], "two\n"), "%s: a marked file that the user had changed to what main has now is "
              "theirs: git refused" % on)
        check("would be overwritten" in (entry["stayed"] or "") + (entry["pull_error"] or ""), "by its own words")
        repo, head = world(on, many=1, mine=lambda repo: _git(tmp, repo, "update-index", "--skip-worktree", "z.bin", "a*.txt"),
                           main=later("0.txt"), smudge="cat")
        _write(os.path.join(repo, "0.txt"), "mine\n")  # over which git refuses
        entry, notes = settle(repo, head)
        _same(notes, [], "%s: nor is one that a filter covers and nobody touched" % on)

    # What stood there, or was saved while the run was at it, is not git's: git refuses, and wrote nothing.
    at_work = """
real = m._pull
def pull(*args):
    with open(%r, "w") as fh:
        fh.write("mine\\n")
    return real(*args)
m._pull = pull
m.time.time_ns = lambda: 0  # as where a disk's clock runs ahead: each file on it is younger than the move
"""

    def folder(repo):
        _write(os.path.join(repo, ".git", "info", "exclude"), "build\n")
        _write(os.path.join(repo, "build", "a.o"), "mine\n")

    link = lambda repo: os.symlink("README", os.path.join(repo, "build"))
    for name, mine, main, file in (
            ("an ignored folder that a program writes to, a link on main", folder, link, "build/b.o"),
            ("a new file that a filter covers, still being written", later("model.bin"), later("model.bin"), "model.bin"),
            ("a new one that none covers", later("model.txt"), later("model.txt"), "model.txt"),
            ("one that a filter covers, made between the look and the move", nothing, later("model.bin"), "model.bin"),
            ("a tracked file, saved meanwhile", nothing, lambda repo: _write(os.path.join(repo, "README"), "two\n"), "README")):
        for on in (FEAT, "main"):
            repo, head = world(on, smudge="cat", mine=mine, main=main)
            entry, notes = settle(repo, head, patch=at_work % os.path.join(repo, file))
            if not os.path.exists(os.path.join(repo, file)):
                raise AssertionError("not at work: %r" % entry)
            _same((notes, _read(repo, file), _read(repo, "f0.txt")), ([], "mine\n", "one\n"), "%s, from %s: git refused, and "
                  "nothing is said of it" % (name, on))
            check("would" in (entry["stayed"] or "") + (entry["pull_error"] or ""), "by git's own words: %s %s" % (
                entry["stayed"], entry["pull_error"]))
    # One saved while git had begun: of a file that a filter covers no read tells whose it is, so it is in no command.
    saves = "nosuch=1; test $(cat) = two && printf 'mine\\n' > f0.txt; exit 1"
    repo, head = world(smudge=saves, many=2)
    entry, notes = settle(repo, head, GAVE_UP)
    follow(repo, notes)
    check(_read(repo, "f0.txt") == "mine\n" and "f1.txt" in notes[0] and "f0.txt" not in " ".join(notes), "a file saved while git "
          "had begun is no longer git's: %s" % notes)
    repo, head = world(main=lambda repo: _write(os.path.join(repo, "a-new.bin"), "two\n"),
                       smudge="test -e .git/once && exit 1; : > .git/once; cat")
    entry, notes = settle(repo, head)
    check(len(notes) == 2 and "whether git or you wrote what stands there now cannot be told of a-new.bin: look at them first"
          == notes[1] and "a-new.bin" not in notes[0], "nor is one that no read tells of: %s" % notes)
    # The same where a filter fails once, as a download does, and all else is taken back: it is the one thing left.
    for on in (FEAT, "main"):
        repo, head = world(on, main=lambda repo: _write(os.path.join(repo, "a-new.bin"), "two\n"), smudge=(
            "n=$(cat .git/n 2>/dev/null || echo 0); echo $((n+1)) > .git/n; test $n != 1 || exit 1; cat"))
        notes = [x for x in settle(repo, head)[1] if "fast-forwarded" not in x]
        _same((notes, _out(tmp, repo, "status", "--porcelain")), ([
            "whether git or you wrote what stands there now cannot be told of a-new.bin: look at them first"], "?? a-new.bin"),
              "from %s: and it is named where nothing else is left" % on)
    # Names that git reads otherwise in a list: a quote at the start, a carriage return at the end, as in a Mac's Icon file.
    repo, head = world(main=lambda repo: [_write(os.path.join(repo, x), "two\n") for x in ('"f', "Icon\r", "plain")])
    notes = settle(repo, head, GAVE_UP)[1]
    check(len(notes) == 2 and "f0.txt, z.bin. Once" in notes[0] and "left new files of main's there: \"f, Icon\r, plain. git " in
          notes[1], "a file of such a name hides nothing of what git left: %s" % notes)
    def words(repo, **got):
        return _call(tmp, "m._broken_off(dict(dict.fromkeys(%r, []), blocked={}, **%r), %r, 'main')" % (
            ("left", "folder", "new", "index", "theirs", "unsure", "hidden", "veiled"), got, repo))

    # What session-branch.py's git left since it cannot be told for git's: each by name, and all that no status shows.
    many = ["%d.txt" % n for n in range(7)]
    _same([words(repo, theirs=many[:n], veiled=many[:n][-1:]) for n in (1, 7)], [["git broke the move off, and these stay as they "
          "are, since somebody may have written or staged them meanwhile: %s (git status does not show %s). Look at them before you "
          "run this command again" % x]
          for x in (("0.txt", "0.txt"), ("0.txt, 1.txt, 2.txt, 3.txt, 4.txt and 2 more (git -C ~/%s status lists them, beside "
                                         "anything you changed yourself)" % os.path.basename(repo), "6.txt"))], "what is left since it "
          "may be somebody's is named, up to five of it")
    # A folder that git made and could put nothing into: nothing of anybody's is in it.
    for full in (False, True):
        repo, head = world(main=lambda repo: (os.unlink(os.path.join(repo, "ab.txt")), _write(os.path.join(
            repo, "ab.txt", "a", "in.bin"), "two\n")))
        notes = [x for x in settle(repo, head)[1] if "ab.txt" in x]
        _same(notes, ["git broke the move off, and an empty folder stands in the place of ab.txt: bring back what stood there"],
              "it is said to be empty")
        if full:
            _write(os.path.join(repo, "ab.txt", "a", "mine.txt"), "mine\n")
            _same(words(repo, folder=["ab.txt"]), ["git broke the move off, and a folder stands in the place of ab.txt: move what is yours out of there first, "
                        "then bring back what stood there"], "one that holds something, however deep, is not")
        _git(tmp, repo, "config", "filter.turn.smudge", "cat")
        if not full:
            _git(tmp, repo, "restore", "--staged", "--worktree", "--", "ab.txt")
            _same(_read(repo, "ab.txt"), "one\n", "and git brings the file back over it")


def group_settle_meanwhile(tmp):
    """after-merge.py where a move is broken off half way and somebody writes a file while the run is at it."""
    _tools(tmp)

    def world(name, on, before, main, smudge, mine=lambda repo: None, link=False, modes=(), new=None):
        """(a checkout on <on>, the merged head): origin's main has <main>, {path: text or None}, over <before>, each a link
        where <link>, may be run where it did not before for <modes>, has the file <new> too, and changes z.bin last, where
        the filter <smudge>, shell lines run at the checkout's top level, stops git."""
        repo = _clone(tmp, name)
        _write(os.path.join(repo, ".gitattributes"), "*.bin filter=turn\n")
        for file in before + ("z.bin",):
            _write(os.path.join(repo, file), "one\n")
        _git(tmp, repo, "add", "-A")
        _git(tmp, repo, "commit", "-qm", "base")
        _git(tmp, repo, "push", "-q", "origin", "main")
        _git(tmp, repo, "checkout", "-qb", FEAT)
        _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "a")
        head = _out(tmp, repo, "rev-parse", "HEAD")
        _git(tmp, repo, "push", "-q", "origin", FEAT, "HEAD:refs/pull/7/head")
        theirs = repo + "-theirs"
        _git(tmp, tmp, "clone", "-q", os.path.join(tmp, "remote", "acme", name + ".git"), theirs)
        for file, text in dict(main, **{"z.bin": "two\n"}).items():
            full = os.path.join(theirs, file)
            if os.path.isdir(full):
                shutil.rmtree(full)
            if text is None or link and os.path.lexists(full):
                os.unlink(full)
            if text is not None:
                os.symlink("two", full) if link and file != "z.bin" else _write(full, text)
        if new:
            _write(os.path.join(theirs, new), "two\n")
        _git(tmp, theirs, "-c", "core.autocrlf=false", "add", "-A")
        for file in modes:
            _git(tmp, theirs, "update-index", "--chmod=+x", file)
        _git(tmp, theirs, "commit", "-qm", "on")
        _git(tmp, theirs, "push", "-q", "origin", "main")
        _git(tmp, repo, "checkout", "-q", on)
        os.utime(os.path.join(repo, "z.bin"), ns=(10 ** 18 + 1, 10 ** 18 + 1))  # so that git asks no filter whether it changed
        _git(tmp, repo, "status")
        for key, value in (("smudge", smudge), ("clean", "cat"), ("required", "true")):
            _git(tmp, repo, "config", "filter.turn." + key, value)
        mine(repo)
        return repo, head

    def ignored(repo):
        _write(os.path.join(repo, ".git", "info", "exclude"), "*.ign\n/s\n")

    once = "test -e .git/once || { : > .git/once; %s; }; exit 1"
    broke = "git broke the move off and left these files changed or missing: %s. Once what stopped it works again, a filter most " \
        "often, look whether anything of yours stands in their place by now, and bring them back"
    stays = "git broke the move off, and these stay as they are, since somebody may have written or staged them meanwhile: %s. " \
        "Look at them before you run this command again"
    for n, on in enumerate((FEAT, "main")):
        for m, (what, main, mine, unseen) in enumerate((
                ("made a file of", {"s/in.txt": None, "s": "two\n"}, lambda repo: None, ""),
                ("dropped", {"s/in.txt": None}, lambda repo: None, ""),
                ("dropped, which git ignores", {"s/in.txt": None}, ignored, " (git status does not show s)"))):
            repo, head = world("way%d%d" % (n, m), on, ("s/in.txt", "f.txt"), dict(main, **{"f.txt": "two\n"}),
                               once % "rm -rf s; echo mine > s", mine)
            entry = _settle(tmp, _planning(repo, head, loose=False))["repos"][0]
            _same((_read(repo, "s") if os.path.isfile(os.path.join(repo, "s")) else "taken away", _read(repo, "f.txt")),
                  ("mine\n", "one\n"), "from %s: a file somebody made where the folder was that main %s stays, and the rest is put "
                  "back: %s" % (on, what, entry["notes"]))
            _same([x for x in entry["notes"] if "fast-forwarded" not in x], [broke % "z.bin", "git broke the move off, and s stands "
                  "now where there was a folder%s: move it out of there first, if you need it, and then bring back what is missing "
                  "of that folder: s/in.txt" % unseen], "from %s, main %s: and it is named, ahead of what was in that folder" % (on, what))
        # What somebody saved or staged is named by its path, a file that git ignores among it.
        repo, head = world("saved%d" % n, on, ("f.txt", "g.txt"), {"f.txt": "two\n", "g.txt": "two\n", "n.ign": "two\n"},
                           once % "echo mine | tee f.txt n.ign > /dev/null", ignored)
        entry = _settle(tmp, _planning(repo, head, loose=False))["repos"][0]
        _same(([_read(repo, x) for x in ("f.txt", "g.txt", "n.ign")], [x for x in entry["notes"] if "fast-forwarded" not in x]), (
            ["mine\n", "one\n", "mine\n"], [broke % "z.bin", stays % "f.txt, n.ign (git status does not show n.ign)"]), "from %s: what was saved stays and is named, each "
              "once, and what git status does not show is said so" % on)
        # All is put back, and what stands otherwise no git status shows.
        def marked(repo):
            _git(tmp, repo, "update-index", "--assume-unchanged", "keep.cfg")

        repo, head = world("seen%d" % n, on, ("keep.cfg", "f.txt"), {"f.txt": "two\n"},
                           "touch .git/HEAD.lock; echo again > keep.cfg; cat", marked)
        entry = _settle(tmp, _planning(repo, head, loose=False))["repos"][0]
        said = [x for x in entry["notes"] if "fast-forwarded" not in x]
        _same((_out(tmp, repo, "status", "--porcelain"), _read(repo, "keep.cfg"), said), ("", "again\n", [
            "keep.cfg changed while git was at it, which no git status shows: look there first"]), "from %s, all put back: a "
              "file that a mark hides and somebody wrote is named, and nothing else" % on)
        # Nobody writes, and what git wrote does not read back as main's commit holds it: it is git's all the same.
        for m, (what, setting, attributes, text) in enumerate((
                ("line ends that main's commit holds as they are", None, "*.txt text\n", "two\r\n"),
                ("an $Id$ that it holds expanded", None, "*.txt ident\n", "$Id: two $\n"),
                ("a link, where links are switched off", "core.symlinks", "", None))):
            def own(repo):
                _write(os.path.join(repo, ".git", "info", "attributes"), attributes)
                if setting:
                    _git(tmp, repo, "config", setting, "false")

            repo, head = world("read%d%d" % (n, m), on, ("f.txt",), {x: "two\n" if text is None else text for x in ("f.txt", "n.txt")},
                               "exit 1", own, link=text is None)
            entry = _settle(tmp, _planning(repo, head, loose=False), patch=GAVE_UP if text is None else None)["repos"][0]
            check(not any("somebody" in x for x in entry["notes"]) and broke % "f.txt, z.bin" in entry["notes"]
                  and any("left new files of main's there: n.txt. " in x for x in entry["notes"]), "from %s, %s: git's own is not "
                  "called somebody's: %s" % (on, what, entry["notes"]))
        # git refuses before it begins, and main changes no more than the mode of a file that a mark hides.
        for mark in ("--assume-unchanged", "--skip-worktree"):
            repo, head = world("mode%d%s" % (n, mark[2:3]), on, ("x.sh", "f.txt"), {"f.txt": "two\n"}, "exit 1", lambda repo: (
                _git(tmp, repo, "update-index", mark, "x.sh"), _write(os.path.join(repo, "n.txt"), "mine\n")), modes=("x.sh",), new="n.txt")
            entry = _settle(tmp, _planning(repo, head, loose=False))["repos"][0]
            check("n.txt" in (entry["stayed"] or entry["pull_error"]) and not any("broke the move off" in x for x in entry["notes"]),
                  "from %s, %s: a move that git refused is not told as broken off: %s" % (on, mark, entry["notes"]))


def group_settle_beside(tmp):
    """after-merge.py settle beside another worktree, another run and another clone, and with an older git."""
    _tools(tmp)

    def settle(repo, head, patch=None, **kw):
        """(the repo's entry, its first branch's, what the report says of the pull request)"""
        said = []
        entry = _settle(tmp, _planning(repo, head, **kw), patch=patch, said=said)["repos"][0]
        return entry, entry["branches"][0], next((x for x in said if x.startswith("  #7  ")), "")

    # git 2.34, Ubuntu 22.04's: -z of git worktree list came with 2.36.
    real, own = shutil.which("git"), os.path.join(tmp, "bin", "git")
    _write(own, """#!/bin/sh
case " $* " in *" worktree list "*" -z "*) echo "error: unknown switch \\`z'" >&2; exit 129;; esac
exec '%s' "$@"
""" % real, 0o755)
    r = subprocess.run([own, "-C", tmp, "worktree", "list", "--porcelain", "-z"], env=_env(tmp), capture_output=True, text=True)
    _same((r.returncode, r.stderr), (129, "error: unknown switch `z'\n"), "the stand-in for an older git refuses it, or this shows "
          "nothing")
    repo, head = _merged(tmp, "older")
    s, b, _ = settle(repo, head)
    _same((s["switched"], s["stayed"], b["deleted"], b["record"], s["notes"]), (True, None, True, "removed", []), "with a git before "
          "2.36 the clean-up is made")
    repo, head = _merged(tmp, "olderhad")
    _git(tmp, repo, "checkout", "-q", "main")
    tree = os.path.join(tmp, "a tree")
    _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
    _git(tmp, repo, "worktree", "add", "-q", "--detach", os.path.join(tmp, "a last"))
    s, b, _ = settle(repo, head)
    _same((s["stayed"], b["deleted"], b["at"], b["record"]), (None, False, tree, "kept"), "and a worktree that has the branch is "
          "found, a blank in its path and another after it")
    os.unlink(own)

    # In a linked worktree, with the main checkout on work of its own.
    repo, head = _merged(tmp, "linked")
    _git(tmp, repo, "checkout", "-qb", "feat/other", "main")
    tree = os.path.join(tmp, "linked-tree")
    _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
    s, b, _ = settle(tree, head, slug="acme/linked")
    _same((_out(tmp, tree, "branch", "--show-current"), b["deleted"], s["notes"]), ("main", True, [
        "main is checked out in this linked worktree now, so no other checkout of the repository can switch to it: once you need it "
        "there, remove this worktree or check out another branch in it"]), "the worktree takes the name main, which is said")

    # Two runs at once: the other one deletes the branch between this one's look at it and its own delete.
    repo, head = _merged(tmp, "race")
    _git(tmp, repo, "checkout", "-q", "main")
    s, b, said = settle(repo, head, patch="""
real = m._count
def count(sg, root, *args):
    sg.sb.git(root, "update-ref", "-d", "refs/heads/%s", check=False)
    return real(sg, root, *args)
m._count = count
""" % FEAT)
    _same((b["deleted"], b["kept"], b["record"], said), (True, None, "removed", "  #7  merged \u2014 deleted " + FEAT), "a branch that "
          "is gone by then is not said to stay")

    # Two containers share the records, and each has a clone of its own at one path.
    repo, head = _merged(tmp, "apart")
    _git(tmp, repo, "checkout", "-q", "main")
    _git(tmp, repo, "branch", "-qD", FEAT)
    s, b, said = settle(repo, head, pushed="d" * 40, loose=False)
    _same((b["record"], said), ("kept", "  #7  merged \u2014 not in this clone, nor the commit that was pushed: another clone at this "
                                "path, as another container's, may have it"), "a record of a branch that never was in this clone stays "
          "for the other one")
    s, b, said = settle(repo, head)
    _same((b["record"], said), ("removed", "  #7  merged \u2014 %s is gone here already" % FEAT), "and goes where the pushed commit is "
          "here")


def group_settle_mounted(tmp):
    """after-merge.py settle where something is mounted in a linked worktree, or in the folder where git keeps it, as a
    container's launcher does to hold what git runs: git worktree remove then deletes the files there and fails, and the branch
    stays. So the report never names it, and what it names instead is done here as printed."""
    _tools(tmp)
    table = os.path.join(tmp, "mountinfo")
    _write(table, "22 1 0:21 / / rw - overlay overlay rw\n"
                  "30 22 0:4 /r/a /w/it\\040is\\134a/.git ro,relatime master:1 - virtiofs x rw\n"
                  "31 22 0:4 /r/b /w/caf\u00e9\rx rw - ext4 /dev/sda1 rw\n")
    _same(_call(tmp, "[m._mounts(%r), m._mounts(%r)]" % (table, table + "-none")), [
        ["/", "/w/it is\\a/.git", "/w/caf\u00e9\rx"], []], "the kernel's list is read as it writes it, and a system without one has none")
    if os.path.exists("/proc/self/mountinfo"):
        check("/" in _call(tmp, "m._mounts()"), "and it is this system's own that a run reads")

    def mounts(*paths):
        return "m._mounts = lambda: %r" % (["/", "/proc", *paths],)

    busy = "something is mounted in it, as in a container, and git would delete its files and then fail"
    for n, start, at in ((0, "repo", "TREE/.git"), (1, "tree", "TREE/.git"), (2, "repo", "ENTRY/hooks"), (3, "repo", "TREE"),
                         (4, "tree", "TREE/a/node_modules")):
        repo, head = _merged(tmp, "held%d" % n)
        _git(tmp, repo, "checkout", "-q", "main")
        tree = os.path.join(tmp, "held%d it's a tree" % n)
        _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
        _write(os.path.join(tree, "mine.txt"), "mine\n")
        entry = os.path.join(repo, ".git", "worktrees", os.listdir(os.path.join(repo, ".git", "worktrees"))[0])
        shutil.rmtree(_op().folder(), ignore_errors=True)
        item, said = _planning(tree if start == "tree" else repo, head, slug="acme/held%d" % n, loose=False), []
        patch = mounts(at.replace("TREE", os.path.realpath(tree)).replace("ENTRY", os.path.realpath(entry)))
        _settle(tmp, item, said=said, patch=patch)
        text, word = "\n".join(said), "~/" + shlex.quote(os.path.basename(tree))
        if start == "tree":
            way = "run git -C %s switch --detach, which takes %s off it and changes no file (do not remove that worktree: %s)" % (
                word, FEAT, busy)
            check("nothing cleaned up: main is checked out in another worktree, ~/held%d; %s\n" % (n, way) in text
                  and "Next: %s, then run /workflows-core:after-merge again" % way in text, "with a mount at %s, from the "
                  "worktree itself: %s" % (at, text))
        else:
            check("kept %s: it is checked out at ~/%s: run git -C %s switch --detach, which takes it off there and changes no file, "
                  "then run this command again. Do not remove that worktree: %s" % (FEAT, os.path.basename(tree), word, busy) in text,
                  "with a mount at %s, from the other checkout: %s" % (at, text))
        check("If you remove" not in text and "or remove" not in text, "and no line speaks of its removal as a way")
        _same([r["repo_path"] for r in _op().read_all()[0]], [repo], "the record names the checkout that stays")
        subprocess.run(["sh", "-ec", re.search(r"run (git -C .*? switch --detach),", text)[1]], check=True, env=_env(tmp),
                       capture_output=True)
        _same((_read(tree, "mine.txt"), _out(tmp, tree, "status", "--porcelain")), ("mine\n", "?? mine.txt"), "done as printed, "
              "each file there is as it was")
        said = []
        _settle(tmp, _planning(repo, head, slug="acme/held%d" % n, loose=False), said=said, patch=patch)
        check("deleted " + FEAT in "\n".join(said) and _out(tmp, repo, "branch", "--list", FEAT) == "", "and the next run deletes "
              "the branch: " + "\n".join(said))

    # Mounts that keep nobody from removing it: beside it, above it, and in the repository's own git directory.
    repo, head = _merged(tmp, "beside")
    _git(tmp, repo, "checkout", "-q", "main")
    tree, said = repo + "-b", []
    _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
    _git(tmp, repo, "worktree", "add", "-q", "--detach", tree + "2")
    real = os.path.realpath
    _settle(tmp, _planning(repo, head, loose=False), said=said, patch=mounts(
        real(tree) + "2/.git", real(os.path.join(repo, ".git", "worktrees", os.path.basename(tree) + "2", "hooks")), real(tmp),
        real(repo), real(os.path.join(repo, ".git", "config"))))
    check("once it no longer is, run this command again. If you remove that worktree, with it go" in "\n".join(said)
          and "mounted" not in "\n".join(said), "a mount in no part of it changes nothing: " + "\n".join(said))

    for name, made in (("a0", b"\0" * 40), ("zz", b"\0" * 40), ("a1", None), ("zy", None)):  # read before the others, and after
        at = os.path.join(repo, ".git", "worktrees", name)
        os.mkdir(at)
        if made is None:
            os.mkdir(os.path.join(at, "gitdir"))
        else:
            with open(os.path.join(at, "gitdir"), "wb") as fh:
                fh.write(made)
    seen = "[x['mounted'] for x in m._worktrees(sg, %r) if x['path'].endswith(('-b', '-b2'))]" % repo  # git lists some of those
    _same(_call(tmp, seen, mounts(real(tree) + "2/.git")), [False, True],
          "nor does a damaged entry beside them stop the look at them")
    said = []
    _settle(tmp, _planning(repo, head, loose=False), said=said, patch=mounts(real(tree) + "/.git"))
    check("switch --detach" in "\n".join(said), "nor the clean-up: " + "\n".join(said))
    _same(_call(tmp, seen, mounts(real(tree) + "/.git") + """
def closed(*_):
    raise PermissionError(13, "no")
os.listdir = closed"""), [True, False], "nor one that cannot be read")

    # One whose folder is not here: from a container, most often one that was made outside it. And one that looks for this
    # repository at its old place, or whose place something else has.
    why = "(something is mounted in a worktree here or where git keeps it, as in a container, and git can neither remove nor repair " \
        "such a one)"
    for name, has, state in (("away", FEAT, "gone"), ("awaymain", "main", "gone"), ("awaymoved", FEAT, "moved"),
                             ("awaytaken", FEAT, "taken")):
        repo, head = _merged(tmp, name)
        if has == FEAT:
            _git(tmp, repo, "checkout", "-q", "main")
        tree, said = repo + "-b", []
        _git(tmp, repo, "worktree", "add", "-q", tree, has)
        _git(tmp, repo, "worktree", "add", "-q", "--detach", repo + "-c")  # beside it, one that is gone and not mounted
        shutil.rmtree(repo + "-c")
        entry = os.path.join(repo, ".git", "worktrees", os.path.basename(tree))
        if state == "moved":
            _write(os.path.join(tree, ".git"), "gitdir: /nowhere/.git/worktrees/%s\n" % os.path.basename(tree))
        else:
            shutil.rmtree(tree)
        if state == "taken":
            _git(tmp, tmp, "init", "-q", tree)
        patch = mounts(os.path.join(real(entry), "config"), *[os.path.join(real(tree), ".git")] * (state != "gone"))
        item = _planning(repo, head, loose=False)
        _same(_call(tmp, "[x['state'] for x in m._worktrees(sg, %r)][1:]" % repo, patch), [state, "gone"], name + ": what it is")
        entry_said = _settle(tmp, item, said=said, patch=patch)["repos"][0]
        way, text = "run git --git-dir ~/%s update-ref --no-deref HEAD HEAD, which takes %s off that worktree, so that it stands " \
            "on no branch, and changes no file %s" % (
            os.path.relpath(entry, tmp), has, why), "\n".join(said)
        check(("kept %s: git still lists a worktree for it at ~/%s, %s: %s; then run this command again" % (
            FEAT, os.path.basename(tree), _call(tmp, "m.STATES[%r]" % state), way) if has == FEAT else
               "Next: %s, then run /workflows-core:after-merge again" % way) in text and "worktree remove" not in text
              and "worktree repair" not in text and entry_said["branches"][0]["record"] == "kept", "one that is not here, with %s: "
              "the one command that works is named: %s" % (has, text))
        # An entry that git does not take for a repository: the command fails, and the main checkout stays on its branch.
        command, common, on = re.search(r"run (git --git-dir .*? HEAD HEAD),", text)[1], os.path.join(entry, "commondir"), \
            _out(tmp, repo, "symbolic-ref", "HEAD")
        kept = _read(common)
        for broken in (lambda: _write(common, "./\n"), lambda: os.unlink(common)):
            broken()
            r = subprocess.run(["sh", "-c", command], env=_env(tmp), capture_output=True)
            _same((r.returncode != 0, _out(tmp, repo, "symbolic-ref", "HEAD")), (True, on), name + ": nor is another HEAD moved")
        _write(common, kept)
        subprocess.run(["sh", "-ec", command], check=True, capture_output=True, env=dict(
            _env(tmp), GIT_DIR=os.path.join(repo, ".git")))
        _same(_out(tmp, repo, "symbolic-ref", "HEAD"), on, name + ": the main checkout stays on its branch")
        said = []
        _settle(tmp, item, said=said, patch=patch)
        check("deleted " + FEAT in "\n".join(said), "and done as printed, the next run cleans up (%s): %s" % (name, "\n".join(said)))
    # Beside one that is mounted, a worktree that is not: no repair, which would write into that one too.
    repo, head = _merged(tmp, "awaybeside")
    _git(tmp, repo, "checkout", "-q", "main")
    for end, args in (("-b", (FEAT,)), ("-m", ("--detach",))):
        _git(tmp, repo, "worktree", "add", "-q", repo + end, *args[::-1])
    shutil.rmtree(repo + "-b")
    _write(repo + "-m/.git", "gitdir: /nowhere/.git/worktrees/awaybeside-m\n")
    for held in (False, True):
        said = []
        _settle(tmp, _planning(repo, head, loose=False), said=said, patch=mounts(*[real(repo) + "-m/.git"] * held))
        text = "\n".join(said)
        check(("worktree repair" in text, "update-ref" in text, "worktree remove" in text) == (not held, held, False),
              "beside a moved one that is%s mounted: %s" % ("" if held else " not", text))
    # Each state beside each other one, mounted or not: an answer that names no command which has to fail there.
    answers = _call(tmp, "made", """
import itertools
made = []
one = lambda name, state, mounted: {"path": "/w/" + name, "branch": "refs/heads/x", "locked": False, "own": False, "state": state,
                                    "entry": "/r/.git/worktrees/" + name, "mounted": mounted}
for a, am, b, bm in itertools.product(("gone", "moved", "taken", "lost"), (0, 1), (None, "gone", "moved", "taken", "other"), (0, 1)):
    main = dict(one("r", None, False), own=True)
    tree = one("a", a, bool(am))
    made.append([a, am, b, bm, m._not_here("/r", [main, tree, one("b", b, bool(bm))], tree)])""")
    for a, am, b, bm, way in answers:
        fixed = bm and b in ("moved", "taken", "other")
        right = "update-ref" in way if am or a == "lost" or fixed and a in ("moved", "gone") else "update-ref" not in way
        clear = not re.search(r"take  ?off|at  |take /w/b off", way) if bm else "  " not in way
        check(right and clear and way and not ("worktree re" in way and (am or fixed)), "%s%s beside %s%s: %s" % (
            a, ", mounted," if am else "", b, ", mounted" if bm else "", way))

    # In the middle of something, git switch --detach refuses, or leaves the branch held.
    for what, sign in (("merge", "MERGE_HEAD"), ("bisect", "BISECT_LOG")):
        repo, head = _merged(tmp, "amid" + what)
        _git(tmp, repo, "checkout", "-q", "main")
        tree, said = repo + "-b", []
        _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
        _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "more")
        _git(tmp, tree, *(("merge", "-q", "--no-ff", "--no-commit", "main") if what == "merge" else ("bisect", "start")))
        _settle(tmp, _planning(repo, head, loose=False), said=said, patch=mounts(real(tree) + "/.git"))
        text = "\n".join(said)
        check(re.search(r"it is checked out at ~/%s, and a git operation is in progress there \(\S*%s\): finish it or abort it, then "
                        r"run git -C ~/%s switch --detach, which" % (os.path.basename(tree), sign, os.path.basename(tree)), text),
              "a %s there comes first: %s" % (what, text))

    # A rebase, or a bisect past its first step, holds the branch though git lists the worktree on none.
    for what in ("rebase", "bisect"):
        repo, head = _merged(tmp, "half" + what)
        _git(tmp, repo, "checkout", "-q", "main")
        tree, said = repo + "-b", []
        _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
        if what == "rebase":
            _out(tmp, tree, "rebase", "--exec", "false", "--root")
        else:
            _git(tmp, tree, "bisect", "start")
            _git(tmp, tree, "checkout", "-q", "--detach")
        _settle(tmp, _planning(repo, head, loose=False), said=said, patch=mounts(real(tree) + "/.git"))
        check("kept %s: a rebase or a bisect of it is half done at ~/%s: finish it or abort it there, then run this command again" % (
            FEAT, os.path.basename(tree)) in "\n".join(said), "a %s half done there is named: %s" % (what, "\n".join(said)))
    repo, head = _merged(tmp, "halfgone")
    _git(tmp, repo, "checkout", "-q", "main")
    tree, said = repo + "-b", []
    _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
    _git(tmp, tree, "bisect", "start")
    shutil.rmtree(tree)
    _settle(tmp, _planning(repo, head, loose=False), said=said, patch=mounts(os.path.join(
        real(repo), ".git", "worktrees", os.path.basename(tree), "config")))
    check("which is not here: a bisect is half done in that worktree: end it where the worktree stands; then run" in "\n".join(said)
          and "update-ref" not in "\n".join(said), "one in a worktree that is not here: " + "\n".join(said))

    # A worktree whose index nobody can read keeps its line, also where its branch has commits to look at.
    for after in (0, 1):
        repo, head = _merged(tmp, "torn%d" % after)
        for _ in range(after):
            _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "nothing")
        _git(tmp, repo, "checkout", "-q", "main")
        tree, said = repo + "-b", []
        _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
        _write(os.path.join(repo, ".git", "worktrees", os.path.basename(tree), "index"), "no index")
        _settle(tmp, _planning(repo, head, loose=False), said=said, patch=mounts(real(tree) + "/.git"))
        check("it is checked out at ~/%s: run git -C ~/%s switch --detach, which" % ((os.path.basename(tree),) * 2) in "\n".join(said)
              and "could not be worded" not in "\n".join(said), "a damaged index costs no line (%d later): %s" % (after, "\n".join(said)))

    # An entry that lost the path to its worktree, which git then lists by the entry's own.
    repo, head = _merged(tmp, "lost")
    _git(tmp, repo, "checkout", "-q", "main")
    tree, said = repo + "-b", []
    _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
    entry = os.path.join(repo, ".git", "worktrees", os.path.basename(tree))
    with open(os.path.join(entry, "gitdir"), "wb") as fh:
        fh.write(b"\0" * 40)
    if entry in _out(tmp, repo, "worktree", "list", "--porcelain"):
        _settle(tmp, _planning(repo, head, loose=False), said=said)
        command = re.search(r"no longer where it stands: run (git --git-dir .*? HEAD HEAD), which", "\n".join(said))
        check(bool(command) and "mounted" not in "\n".join(said), "one that lost its path: " + "\n".join(said))
        subprocess.run(["sh", "-ec", command[1]], check=True, env=_env(tmp), capture_output=True)
        said = []
        _settle(tmp, _planning(repo, head, loose=False), said=said)
        check("deleted " + FEAT in "\n".join(said), "and the next run deletes the branch: " + "\n".join(said))

    # The default branch in a mounted worktree that is here.
    for amid in (False, True):
        repo, head = _merged(tmp, "mainheld%d" % amid)
        tree, said = repo + "-m", []
        _git(tmp, repo, "worktree", "add", "-q", tree, "main")
        if amid:
            _git(tmp, tree, "bisect", "start")
        _settle(tmp, _planning(repo, head, loose=False), said=said, patch=mounts(real(tree) + "/.git"))
        way, text = "run git -C ~/%s switch --detach, which takes main off it and changes no file (do not remove that worktree: %s)" % (
            os.path.basename(tree), busy), "\n".join(said)
        check(("BISECT_LOG): finish it or abort it, then " + way if amid else "Next: " + way) in text, "main in a mounted worktree%s: "
              "%s" % (" in the middle of a bisect" if amid else "", text))

    # In the worktree itself, which takes the default branch.
    repo, head = _merged(tmp, "taker")
    _git(tmp, repo, "checkout", "-qb", "feat/other", "main")
    tree = repo + "-b"
    _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
    s = _settle(tmp, _planning(tree, head, slug="acme/taker"), patch=mounts(real(tree) + "/.git"))["repos"][0]
    _same((_out(tmp, tree, "branch", "--show-current"), s["notes"]), ("main", [
        "main is checked out in this linked worktree now, so no other checkout of the repository can switch to it: once you need it "
        "there, check out another branch in it. Do not remove this worktree: " + busy]), "nor is its removal named where it takes main")
    # What is said of the worktree at hand goes by its own mounts, not by another's.
    for name, work in (("mineown", "feat/other"), ("minemain", "main")):
        repo, head = _merged(tmp, name)
        _git(tmp, repo, "checkout", "-q", *(["-b", work, "main"] if work != "main" else ["main"]))
        tree = repo + "-b"
        _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
        _git(tmp, repo, "worktree", "add", "-q", "--detach", repo + "-c")
        s = _settle(tmp, _planning(tree, head, slug="acme/" + name), patch=mounts(real(repo) + "-c/.git"))["repos"][0]
        text = "\n".join([s["way"] or "", *s["notes"]])
        check("mounted" not in text and ("or remove that worktree" if work == "main" else "remove this worktree or") in text,
              "another's mount changes nothing of it (%s): %s" % (work, text))


def group_settle_gone(tmp):
    """after-merge.py settle where git lists a worktree whose folder is not there: it holds its branch for ever, so the line
    says how to end that, as printed, for one that was deleted and for one that was moved, locked or not."""
    _tools(tmp)

    def on(repo):
        return _out(tmp, repo, "branch", "--show-current")

    def follow(said, tree, moved):
        """What <said> says to do about one that was <moved>, or else deleted, done as printed."""
        end = re.search(r"%s, run (.*?)(?:; if you|; then|, then run|$)" % (
            "if it was moved, or this repository was" if moved else "if you need none of that"), said)
        for command in end[1].replace("<where it is now>", shlex.quote(tree + "-moved")).split(", since it is locked, and then "):
            subprocess.run(["sh", "-ec", command], check=True, capture_output=True, env=_env(tmp))

    n = 0
    for after in (0, 1):  # a branch that goes, and one that the user has to delete
        for locked in (False, True):
            for moved in (False, True):
                n += 1
                repo, head = _merged(tmp, "gone%d" % n)
                for _ in range(after):
                    _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "nothing")
                _git(tmp, repo, "checkout", "-q", "main")
                tree, said, kw = repo + "-b", [], "%s, %s, %d later" % (
                    "locked" if locked else "not locked", "moved" if moved else "deleted", after)
                _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
                if locked:
                    _git(tmp, repo, "worktree", "lock", tree)
                os.rename(tree, tree + "-moved") if moved else shutil.rmtree(tree)
                item = _planning(repo, head, loose=False)
                _settle(tmp, item, said=said)
                line, at = next(x for x in said if "kept " + FEAT in x), "~/" + os.path.basename(tree)
                check("git still lists a worktree for it at %s, which is not here: if it was moved, or this repository was, run " % at in line
                      and "; if you deleted it, git still has what was staged there, its commits on no branch and its submodules' "
                      "commits: if you need none of that, run " in line
                      and line.endswith("; then run this command again") and ("unlock " + at in line) == locked
                      and os.path.exists(item["path"]), "a worktree that is not there is said to be (%s): %s" % (kw, line))
                follow(line, tree, moved)
                if moved:
                    _git(tmp, tree + "-moved", "checkout", "-q", "--detach")
                said = []
                _settle(tmp, item, said=said)
                line = next(x for x in said if "#7" in x)
                check(line.endswith("deleted " + FEAT) if not after else "Look at it: git -C " in line, "and done as it says, "
                      "the next run ends it, or says how to (%s): %s" % (kw, line))
    # The default branch in such a worktree: no switch can be made, and nothing there is to be removed.
    for locked in (False, True):
        repo, head = _merged(tmp, "gonemain%d" % locked)
        tree = repo + "-main"
        _git(tmp, repo, "worktree", "add", "-q", tree, "main")
        if locked:
            _git(tmp, repo, "worktree", "lock", tree)
        shutil.rmtree(tree)
        said = []
        entry = _settle(tmp, _planning(repo, head, loose=False), said=said)["repos"][0]
        check((on(repo), entry["stayed"]) == (FEAT, "main is checked out in another worktree, %s, which is not here" % tree)
              and "Next: put right what the line on ~/%s names" % os.path.basename(repo) in "\n".join(said), "nor where it has "
              "main: %s" % entry["way"])
        follow(entry["way"], tree, False)
        _settle(tmp, _planning(repo, head))
        check(on(repo) == "main", "and done as it says, the next run makes the switch")

    # Beside the one that was deleted, another that is not here either: its index, and commits that no branch has, are git's.
    repo, head = _merged(tmp, "gonetwo")
    _git(tmp, repo, "checkout", "-q", "main")
    tree, away, said = repo + "-b", repo + "-c", []
    _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
    _git(tmp, repo, "worktree", "add", "-q", "--detach", away)
    _commit(tmp, away, "own.txt")
    _write(os.path.join(away, "staged.txt"), "mine\n")
    _git(tmp, away, "add", "staged.txt")
    shutil.rmtree(tree)
    os.rename(away, away + "-moved")
    _settle(tmp, _planning(repo, head, loose=False), said=said)
    follow(next(x for x in said if "kept " + FEAT in x), tree, False)
    _git(tmp, repo, "worktree", "repair", away + "-moved")
    _same((_out(tmp, away + "-moved", "show", "--format=", "--name-only", "HEAD"), _out(tmp, away + "-moved", "show", ":staged.txt"),
           _out(tmp, repo, "worktree", "list").count("\n")), ("own.txt", "mine", 1), "what git holds of another that was moved is "
          "still there after the command, and the one that was deleted is not")

    # What is left of the folder, as where a file in it could not be deleted.
    repo, head = _merged(tmp, "goneleft")
    tree, said = repo + "-b", []
    _git(tmp, repo, "worktree", "add", "-q", tree, "main")
    shutil.rmtree(tree)
    _write(os.path.join(tree, "build", "a.o"), "x\n")
    way = _settle(tmp, _planning(repo, head))["repos"][0]["way"]
    _same(way, "move what stands at ~/goneleft-b to another place, since it is not the worktree that git lists there", "what is left of "
          "it goes first, since git refuses while it stands")
    os.rename(tree, tree + "-left")
    follow(_settle(tmp, _planning(repo, head))["repos"][0]["way"], tree, False)
    check(_out(tmp, repo, "worktree", "list").count("\n") == 0, "and then the next run has the command")

    # The main worktree that git lists by its git directory, since that stands elsewhere: a submodule's, and a clone's that was
    # made so. It is here, and a linked worktree beside it is told how it goes.
    def in_another(name, origin, at):
        outer = _repo(tmp, name + "-outer")
        _git(tmp, outer, "-c", "protocol.file.allow=always", "submodule", "add", "-q", origin, "deps/" + name)
        return os.path.join(outer, "deps", name)

    def set_apart(name, origin, at):
        _git(tmp, tmp, "clone", "-q", "--separate-git-dir", at + ".git", origin, at)
        return at

    for made, name in ((in_another, "inside"), (set_apart, "apart")):
        for after in (0, 1):  # a branch that goes, and one with a commit of no work, whose delete is the user's
            slug = "%s%d" % (name, after)
            repo = made(slug, _out(tmp, _clone(tmp, slug), "remote", "get-url", "origin"), os.path.join(tmp, slug + "-work"))
            _git(tmp, repo, "checkout", "-qb", FEAT)
            _commit(tmp, repo, "a.txt")
            head = _out(tmp, repo, "rev-parse", "HEAD")
            _git(tmp, repo, "push", "-q", "origin", FEAT, "HEAD:refs/pull/7/head", "HEAD:main")
            for _ in range(after):
                _git(tmp, repo, "commit", "-q", "--allow-empty", "-m", "nothing")
            check(not os.path.exists(os.path.join(_out(tmp, repo, "worktree", "list", "--porcelain").split("\n")[0].partition(" ")[2],
                                                  ".git")), "%s: git lists no checkout for it" % slug)
            said = []
            if after:  # the checkout itself, on the branch
                _settle(tmp, _planning(repo, head, slug="acme/" + slug, loose=False), said=said)
                line = next(x for x in said if "#7" in x)
                check("not here" not in "\n".join(said) and line.endswith("it is checked out at ~/%s: once it no longer is, run "
                      "this command again" % os.path.relpath(repo, tmp)), slug + ": the checkout one stands in is here: " + line)
                continue
            _git(tmp, repo, "checkout", "-q", "main")
            tree = os.path.join(tmp, slug + "-3")
            _git(tmp, repo, "worktree", "add", "-q", tree, FEAT)
            _settle(tmp, _planning(tree, head, slug="acme/" + slug, loose=False), said=said)
            text, at = "\n".join(said), next(r["repo_path"] for r in _op().read_all()[0] if r["slug"] == "acme/" + slug)
            check("not here" not in text and "Next: take %s off ~/%s-3, or remove that worktree" % (FEAT, slug) in text, slug +
                  ": the worktree beside it is told how it goes: " + text)
            # git gives no way from there to the checkout of one whose git directory was set apart: its record stays as it was
            _same(at, repo if made is in_another else tree, slug + ": and the record names the checkout that stays")
            _git(tmp, repo, "worktree", "remove", tree)
            _settle(tmp, _planning(repo, head, slug="acme/" + slug))
            _same(_out(tmp, repo, "branch", "--list", FEAT), "", slug + ": from which the next run deletes the branch")

    # A listed worktree is there only where the .git at its path and git's own entry for it lead to one another.
    def listed(at):
        return [(os.path.basename(x["path"]), (x["branch"] or "").rpartition("/")[2], x["state"], x["own"])
                for x in _call(tmp, "m._worktrees(sg, %r)" % at)]

    def three(name, *how):
        """A checkout off every branch, and two linked worktrees beside it: -m on main, -f on FEAT."""
        repo, head = _merged(tmp, name)
        _git(tmp, repo, "checkout", "-q", "--detach")
        for end, branch in (("-m", "main"), ("-f", FEAT)):
            _git(tmp, repo, *how, "worktree", "add", "-q", repo + end, branch)
        return repo, head

    short = FEAT.rpartition("/")[2]
    for name, how in (("plain", ()), ("relative", ("-c", "worktree.useRelativePaths=true"))):
        repo, _ = three(name, *how)
        for at, own in ((repo, 0), (repo + "-m", 1), (repo + "-f", 2)):
            _same(listed(at), [(name + end, branch, None, n == own) for n, end, branch in (
                (0, "", ""), (2, "-f", short), (1, "-m", "main"))], "%s: all three are here, and one of them is the checkout itself" % name)
    away = os.path.join(tmp, "through")
    os.symlink(tmp, away)
    repo, _ = three("linked2")
    _same([listed(os.path.join(away, "linked2" + end)) == listed(repo + end) for end in ("", "-m", "-f")], [True] * 3, "and so "
          "they are by a path through a link")

    # A new clone at the path of one that was deleted, with work of its own on a branch of the same name.
    def cloned(name, end):
        repo, head = three(name)
        shutil.rmtree(repo + end)
        at = repo + end
        _git(tmp, tmp, "clone", "-q", _out(tmp, repo, "remote", "get-url", "origin"), at)
        _git(tmp, at, "checkout", "-qb", FEAT, "origin/" + FEAT)
        _commit(tmp, at, "mine.txt", "mine\n")
        _git(tmp, at, "checkout", "-q", "main")
        return repo, head, at

    for name, end, on_it, start in (("newmain", "-m", "main", "-f"), ("newfeat", "-f", FEAT, "")):
        repo, head, at = cloned(name, end)
        if not start:
            _git(tmp, repo, "worktree", "remove", repo + "-m")
        was, said = _out(tmp, at, "for-each-ref"), []
        _settle(tmp, _planning(repo + start, head, slug="acme/" + name, loose=False), said=said)
        text = "\n".join(said)
        check("which is not here" in text and "since it is not the worktree that git lists there" in text and "is checked out at"
              not in text, "%s: a clone at the path "
              "of the worktree that had %s is not taken for it: %s" % (name, on_it, text))
        check("~/%s " % os.path.basename(at) not in " ".join(re.findall(r"git -C [^;]*", text)), name + ": no command goes there")
        _same(_out(tmp, at, "for-each-ref"), was, name + ": nor does the run")
        os.rename(at, at + "-clone")
        said = []
        _settle(tmp, _planning(repo + start, head, slug="acme/" + name, loose=False), said=said)
        check("worktree remove ~/" + os.path.basename(at) in "\n".join(said), name + ": and once it is moved the next run has the "
              "way on: " + "\n".join(said))

    # The folder of one worktree at the path of another, which was deleted: as git's entry stood, and once git put it right.
    for right in (False, True):
        repo, head = three("swap%d" % right)
        shutil.rmtree(repo + "-m")
        os.rename(repo + "-f", repo + "-m")
        _write(os.path.join(repo + "-m", "staged.txt"), "mine\n")
        _git(tmp, repo + "-m", "add", "staged.txt")
        if right:  # as git does by itself, once a day
            _write(os.path.join(_out(tmp, repo + "-m", "rev-parse", "--absolute-git-dir"), "gitdir"), repo + "-m/.git\n")
        name, f = os.path.basename(repo), "-m" if right else "-f"
        _same({x[1]: x for x in listed(repo)}, {"": (name, "", None, True), "main": (name + "-m", "main", "taken", False), short: (
            name + f, short, None if right else "gone", False)}, "swap, %s: which stands there is told by "
              "git's entry, not by the path" % right)
        _same([x for x in listed(repo + "-m") if x[3]], [(name + "-m", short, None, True)], "and seen from there it is "
              "the checkout itself")
        said = []
        _settle(tmp, _planning(repo, head, loose=False), said=said)
        text = "\n".join(said)
        check(right or "move what stands at ~/%s-m to another place" % name in text and "repair" not in text, "no repair is named while it "
              "stands there, which would hand it the other one's branch: " + text)
        _same((_out(tmp, repo + "-m", "branch", "--show-current"), _out(tmp, repo + "-m", "show", ":staged.txt")), (FEAT, "mine"),
              "and it is as it was")
    # git lists both at one path now, and the one that lives is moved again: a removal by that path could end either.
    os.rename(repo + "-m", repo + "-x")
    said = []
    _settle(tmp, _planning(repo, head, loose=False), said=said)
    line = next(x for x in said if "kept " + FEAT in x)
    check("worktree remove" not in line and "if it was moved, or this repository was, run git -C ~/swap1 worktree repair <where it "
          "is now>; if you deleted it, first run that for the other one that git lists at that path; then run this command again"
          in line, "of two at one path none is named for removal: " + line)
    _git(tmp, repo, "worktree", "repair", repo + "-x")
    _same((_out(tmp, repo + "-x", "branch", "--show-current"), _out(tmp, repo + "-x", "show", ":staged.txt"), listed(repo)), (
        FEAT, "mine", [("swap1", "", None, True), ("swap1-m", "main", "gone", False), ("swap1-x", short, None, False)]), "and with "
        "that done each has a path of its own")

    # The repository's own folder moved, or copied: the linked worktrees stand where they stood, and are live.
    def lines(root, head, slug):
        said = []
        _settle(tmp, _planning(root, head, slug="acme/" + slug, loose=False), said=said)
        text = "\n".join(said)
        return text, next((x for x in said if "kept " + FEAT in x), "")

    def standing(repo, *ends):
        """What each of these worktrees holds: where its .git leads, its branch, what is staged there alone."""
        return [(_read(repo + end, ".git"), _out(tmp, repo + end, "status", "--porcelain", "-b"), _out(
            tmp, repo + end, "show", ":staged.txt")) for end in ends]

    def staged(name, ends, *how):
        repo, head = three(name, *how)
        for end in ends:
            _write(os.path.join(repo + end, "staged.txt"), "mine\n")
            _git(tmp, repo + end, "add", "staged.txt")
        os.mkdir(os.path.join(tmp, name + "-new"))
        return repo, head, os.path.join(tmp, name + "-new", "api")  # a folder further down, which a relative link tells

    false = ("move what stands", "if you deleted", "worktree remove", "not the worktree")
    for name, how in (("shift", ()), ("slide", ("-c", "worktree.useRelativePaths=true"))):
        repo, head, new = staged(name, ("-m", "-f"), *how)
        os.rename(repo, new)
        text, line = lines(new, head, name)
        if _read(repo + "-f", ".git").startswith("gitdir: /"):  # as before git 2.48 it always is
            check("~/%s-f, which looks for this repository at its old place: run git -C ~/%s-new/api worktree repair; then run "
                  "this command again" % (name, name) in line and not any(x in text for x in false), "moved: the worktree is no other, "
                  "and one command puts it right: " + line)
            subprocess.run(["sh", "-ec", re.search(r"run (git -C .*? worktree repair);", line)[1]], check=True, env=_env(tmp),
                           capture_output=True)
        else:  # git lists them where they never stood
            check("which is not here: if it was moved, or this repository was, run git -C ~/%s-new/api worktree repair <where it is now>;"
                  % name in line, "moved, with relative lines: the command that finds it is there: " + line)
            _git(tmp, new, "worktree", "repair", repo + "-m", repo + "-f")
        _same(([x[2:] for x in listed(new)], [x[1:] for x in standing(repo, "-m", "-f")]), (
            [(None, True), (None, False), (None, False)], [("## main\nA  staged.txt", "mine"), (
                "## %s\nA  staged.txt" % FEAT, "mine")]), name + ": after which each is here, with what was staged in it")
        check("it is checked out at ~/%s-f: once" % name in lines(new, head, name)[1], "and the next run goes on")
    # Beside one that was deleted: the live one is not offered as gone, nor the other way round.
    for end in ("-m", "-f"):
        repo, head, new = staged("beside" + end, ("-m", "-f"))
        shutil.rmtree(repo + end)
        os.rename(repo, new)
        text, line = lines(new, head, "beside" + end)
        check("run git -C ~/beside%s-new/api worktree repair; then" % end in line and not any(x in text for x in false), "with %s deleted "
              "first the same, and nothing else: %s" % (end, line))
    # main in a linked worktree, where no switch can be made.
    for copied in (False, True):
        name = "far%d" % copied
        repo, head = _merged(tmp, name)
        _git(tmp, repo, "worktree", "add", "-q", repo + "-m", "main")
        new = repo + "-new"
        shutil.copytree(repo, new, symlinks=True) if copied else os.rename(repo, new)
        text = lines(new, head, name)[0]
        check(("Next: use the repository that ~/%s-new was copied from, or a new clone, in its place, then run " if copied else
               "Next: run git -C ~/%s-new worktree repair, then run ") % name in text and not any(x in text for x in false),
              "%s, main in a linked worktree: %s" % ("copied" if copied else "moved", text))
    # The copy lists the original's worktrees, which stay as they are.
    repo, head, copy = staged("twin", ("-m", "-f"))
    shutil.copytree(repo, copy, symlinks=True)
    was = standing(repo, "-m", "-f"), listed(repo)
    text, line = lines(copy, head, "twin")
    check("~/twin-f, which is another repository's worktree, most often of the one that this was copied from: " in line and "To stop "
          "hearing" in text and not any(x in text for x in (*false, "repair")), "a copy: the original's worktree is said to be that, "
          "and nothing is asked for: " + text)
    shutil.rmtree(repo + "-f")
    line = lines(copy, head, "twin")[1]
    check("if you deleted it, git still has" in line and "repair" not in line, "one that is gone is offered for removal alone, since "
          "a repair would write into the original's other one: " + line)
    subprocess.run(["sh", "-ec", re.search(r"run (git -C .*? worktree remove \S+);", line)[1]], check=True, env=_env(tmp),
                   capture_output=True)
    _same((standing(repo, "-m"), [x[0] for x in listed(repo)], [x[2] for x in listed(copy)]), (
        was[0][:1], [x[0] for x in was[1]], [None, "other"]), "which leaves the original as it was")

    # One whose .git, or whose folder, cannot be read: it is not told, so it counts as here, and stops nothing.
    for shut in (("x", ".git"), ()):
        name = "shut%d" % len(shut)
        repo, head = _merged(tmp, name)
        _git(tmp, repo, "worktree", "add", "-q", "--detach", os.path.join(tmp, name + "-of", "x"))
        at = os.path.join(tmp, name + "-of", *shut)
        os.chmod(at, 0)
        try:
            text = lines(repo, head, name)[0]
        finally:
            os.chmod(at, 0o755)
        check("deleted " + FEAT in text, "a worktree that cannot be read, and has nothing to do with it %r: %s" % (shut, text))


def group_english(tmp):
    """after-merge.py under a locale that is not English: git's messages are read, so they come in English, and a filter
    keeps its character set and its sort order."""
    _tools(tmp)
    real, own = shutil.which("git"), os.path.join(tmp, "bin", "git")
    # A git that is translated, as far as the start of a message goes, by the rule gettext has.
    _write(own, """#!/bin/sh
lang=${LC_ALL:-${LC_MESSAGES:-$LANG}}
case "$lang" in C|POSIX|"") exec %s "$@";; esac
case "${LANGUAGE:-$lang}" in de*) ;; *) exec %s "$@";; esac
said=$(mktemp "%s/said.XXXXXX"); %s "$@" 2> "$said"; code=$?
sed 's/^fatal: /Schwerwiegend: /; s/^error: /Fehler: /' "$said" >&2; rm -f "$said"; exit $code
""" % (real, real, tmp, real), 0o755)
    kinds = ("CTYPE", "COLLATE", "NUMERIC", "TIME")
    locales = ({"LC_ALL": "de_DE.UTF-8"}, {"LANG": "de_DE.UTF-8"}, {"LC_MESSAGES": "de_DE.UTF-8", "LANG": "en_US.UTF-8"},
               {"LC_ALL": "de_DE.UTF-8", "LANGUAGE": "de:en"})
    # Of the caller's own locale nothing counts: a LANGUAGE stands above every other. Where this machine lacks the locale, as
    # most lack a German one, Python would put another character set in its place.
    clear = dict.fromkeys(("LC_ALL", "LANG", "LANGUAGE", "LC_MESSAGES", *("LC_" + x for x in kinds)), "")
    r = subprocess.run([own, "-C", tmp, "log"], env=dict(_env(tmp), **dict(clear, LC_ALL="de_DE.UTF-8")), capture_output=True,
                       text=True)
    check(r.stderr.startswith("Schwerwiegend: "), "the stand-in is translated, or this shows nothing: " + r.stderr)
    for n, locale in enumerate(locales):
        for on in (FEAT, "main"):
            name = "de%d%s" % (n, on[:4])

            def work():
                _write(os.path.join(tmp, name, ".gitattributes"), "*.bin filter=turn\n")
                _commit(tmp, os.path.join(tmp, name), "x.bin", "one\n")

            repo, head = _merged(tmp, name, work=work)
            theirs = repo + "-theirs"
            _git(tmp, tmp, "clone", "-q", os.path.join(tmp, "remote", "acme", name + ".git"), theirs)
            _commit(tmp, theirs, "x.bin", "two\n")
            _git(tmp, theirs, "push", "-q", "origin", "main")
            if on == "main":
                _git(tmp, repo, "checkout", "-q", "main")
                _git(tmp, repo, "fetch", "-q", "origin")
                _git(tmp, repo, "reset", "-q", "--hard", "origin/main~1")
            log = os.path.join(tmp, "locale.log")
            with contextlib.suppress(FileNotFoundError):
                os.unlink(log)
            os.utime(os.path.join(repo, "x.bin"), ns=(10 ** 18 + 1, 10 ** 18 + 1))  # so that git asks no filter first
            _git(tmp, repo, "status")
            _git(tmp, repo, "config", "filter.turn.smudge", "for x in %s; do eval \"echo \\${LC_ALL:-\\${LC_$x:-\\$LANG}}\"; done > '%s'; "
                 "exit 1" % (" ".join(kinds), log))
            _git(tmp, repo, "config", "filter.turn.required", "true")
            entry = _settle(tmp, _planning(repo, head, loose=False), **dict(clear, PYTHONCOERCECLOCALE="0", **locale))["repos"][0]
            why = (entry["stayed"] or "") + (entry["pull_error"] or "")
            check("smudge filter turn failed" in why, "%s, from %s: git's reason is there: %s" % (locale, on, why))
            _same(_read(log).split(), [locale.get("LC_ALL") or locale["LANG"]] * len(kinds), "%s, from %s: and a filter has the "
                  "character set and the sort order it had" % (locale, on))


def group_settle_trouble(tmp):
    """after-merge.py settle: pulls that fail, git's word alone, what git refuses, and a plan not to be trusted."""
    _tools(tmp)
    op = _op()

    def run(repo, head, *more, patch=None, **kw):
        item = _planning(repo, head, **kw)
        got = _settle(tmp, item, *more, patch=patch)
        if len(got["repos"]) != 1:
            raise AssertionError("no one repository: %r" % got)
        entry = _worded(got["repos"][0])
        return entry, entry["branches"][0], os.path.exists(item["path"])

    def on(repo):
        return _out(tmp, repo, "branch", "--show-current")

    def stands(repo, branch=FEAT):
        return bool(_out(tmp, repo, "rev-parse", "-q", "--verify", "refs/heads/" + branch))

    # Two clones, one configuration: "two" includes a file that "one" tracks, and main of "one" got one git cannot read.
    def shared():
        _write(os.path.join(tmp, "one", "shared.cfg"), "[alias]\n\tx = status\n")
        _commit(tmp, os.path.join(tmp, "one"), "a.txt")

    one, head = _merged(tmp, "one", work=shared)
    two, other = _merged(tmp, "two")
    _git(tmp, one, "checkout", "-q", "main")
    _git(tmp, one, "pull", "-q", "--ff-only", "origin", "main")
    _commit(tmp, one, "shared.cfg", "[[broken\n")
    _git(tmp, one, "push", "-q", "origin", "main")
    _git(tmp, one, "checkout", "-q", FEAT)
    _git(tmp, two, "config", "include.path", os.path.join(one, "shared.cfg"))
    items, said = [_planning(one, head), _planning(two, other)], []
    got = _settle(tmp, *items, said=said)
    check([(r["repo_path"], r["switched"], r["branches"][0]["deleted"]) for r in got["repos"]] == [(one, True, True)]
          and [s["path"] for s in got["skipped"]] == [items[1]["path"]] and os.path.exists(items[1]["path"]),
          "a repository whose configuration cannot be read any more is skipped, and what was done to the others is on file: %r"
          % got)
    # git names a command of its own where another user owns the repository, as in a container.
    _gh_says(tmp, _pr(7, FEAT, repo="two", headRefOid=other))
    owned = "\n".join(_json(tmp, "settle", "--plan", _json(tmp, "check", GIT_TEST_ASSUME_DIFFERENT_OWNER="1")["plan"],
                            GIT_TEST_ASSUME_DIFFERENT_OWNER="1")["report"])
    check("detected dubious ownership" in owned and "safe.directory" not in owned, "that a repository is another user's is said, "
          "in one line and with no command: " + owned)
    check(any(x.startswith("Skipped: %s in ~/two: " % FEAT) for x in said) and any("deleted " + FEAT in x for x in said),
          "and in the report: %r" % said)
    os.unlink(os.path.join(one, "shared.cfg"))
    check((on(two), stands(two)) == (FEAT, True), "it stands as it was")
    _no_records()

    repo, head = _merged(tmp, "diverged")
    _git(tmp, repo, "checkout", "-q", "main")
    _commit(tmp, repo, "mine")
    main = _out(tmp, repo, "rev-parse", "main")
    _git(tmp, repo, "checkout", "-q", FEAT)
    s, b, rec = run(repo, head)
    _same((on(repo), s["switched"], s["pulled"], s["pull_error"], _out(tmp, repo, "rev-parse", "main")), (
        "main", True, False, "main has diverged from origin's: 1 commit here is not there; rebase main onto origin/main, or move it to a "
        "branch of its own", main), "a diverged default is left alone, and the line names the way on")
    check(b["deleted"] and not rec, "and the branch goes all the same, held by the merged head")
    _git(tmp, repo, "rebase", "-q", "origin/main")
    check(_call(tmp, "m._pull(sg, %r, m._default(sg, %r), True)" % (repo, repo)) == [None, None, None], "which is one: rebased, it "
          "holds all of origin's")

    def stashing(name):
        """_merged's checkout on main, with every autoStash of git's on."""
        repo, head = _merged(tmp, name)
        _git(tmp, repo, "checkout", "-q", "main")
        for key in ("merge", "rebase", "pull"):
            _git(tmp, repo, "config", key + ".autoStash", "true")
        return repo, head

    repo, head = stashing("stash")
    _write(os.path.join(repo, "README"), "changed\n")
    s, b, rec = run(repo, head)
    check((s["pulled"], b["deleted"], _read(repo, "README")) == (True, True, "changed\n"),
          "a change the pull does not touch is left as it is")
    repo, head = stashing("stash2")
    _write(os.path.join(repo, "a.txt"), "mine\n")
    _git(tmp, repo, "add", "a.txt")
    s, b, rec = run(repo, head)
    check((s["pulled"], "a.txt" in s["pull_error"], _read(repo, "a.txt"), _out(tmp, repo, "status", "--short"),
           _out(tmp, repo, "stash", "list")) == (False, True, "mine\n", "A  a.txt", ""),
          "one it would touch fails the pull, and nothing is stashed whatever the user's autoStash")

    for start in ("main", FEAT):
        repo, head = _merged(tmp, "hidden" + start[:4])
        theirs = os.path.join(tmp, "theirs" + start[:4])
        _git(tmp, tmp, "clone", "-q", os.path.join(tmp, "remote", "acme", os.path.basename(repo) + ".git"), theirs)
        _commit(tmp, theirs, "local/s1.md", "THEIRS\n")
        _git(tmp, theirs, "push", "-q", "origin", "main")
        _write(os.path.join(repo, ".git", "info", "exclude"), "local/\n")
        _write(os.path.join(repo, "local", "s1.md"), "MINE\n")
        _git(tmp, repo, "checkout", "-q", start)
        s, b, rec = run(repo, head)
        check((on(repo), _read(repo, "local", "s1.md"), "s1.md" in s["pull_error"] + s["stayed"], s["switched"])
              == (start, "MINE\n", True, False), "an ignored file the pull would overwrite stops it, from " + start)

    repo, head = _merged(tmp, "down")
    _write(os.path.join(tmp, "ssh-down"), "")
    s, b, rec = run(repo, head)
    os.unlink(os.path.join(tmp, "ssh-down"))
    check((s["pulled"], b["deleted"], "TOKEN" in json.dumps(s)) == (False, True, False),
          "a pull that fails is said, with no credential")

    repo, head = _merged(tmp, "gitsaid")
    s, b, rec = run(repo, None)
    check((on(repo), b["deleted"], stands(repo), rec) == ("main", False, True, True)
          and b["look"] == [1, 1], "git's evidence never force-deletes: the commit is the user's to read")
    _git(tmp, repo, "merge", "-q", "--no-ff", "-m", "merge", FEAT)
    _git(tmp, repo, "push", "-q", "origin", "main")
    s, b, rec = run(repo, None)
    check((b["deleted"], stands(repo), rec) == (True, False, False), "what branch -d takes is deleted")
    repo, head = _merged(tmp, "githeld")
    _git(tmp, repo, "checkout", "-q", "main")
    _git(tmp, repo, "pull", "-q", "--ff-only", "origin", "main")
    _git(tmp, repo, "merge", "-q", "--no-ff", "-m", "merge", FEAT)
    _git(tmp, repo, "push", "-q", "origin", "main")
    _git(tmp, repo, "checkout", "-qb", "feat/other", "main~1")
    s, b, rec = run(repo, None)
    check((on(repo), b["deleted"], stands(repo), rec) == ("feat/other", True, False, False), "and what it refuses, since HEAD "
          "lacks it, though origin's main has each commit of it")
    repo, head = _merged(tmp, "gitlater", extra=1)
    _git(tmp, repo, "push", "-qu", "origin", FEAT)  # branch -d alone would take it: its upstream holds it
    _git(tmp, repo, "checkout", "-q", "main")
    s, b, rec = run(repo, None)
    check((b["deleted"], stands(repo), rec, b["look"]) == (False, True, True, None) and b["ahead"] == 2,
          "a branch git no longer shows merged is kept, though its upstream holds it")

    repo, head = _merged(tmp, "config")
    _git(tmp, repo, "branch", "-q", "-D", "main")
    _git(tmp, repo, "branch", "-q", "--set-upstream-to=origin/" + FEAT)
    _write(os.path.join(repo, ".git", "hooks", "post-checkout"), "#!/bin/sh\nexit 1\n", 0o755)
    _write(os.path.join(repo, ".git", "config.lock"), "")
    s, b, rec = run(repo, head)
    check((on(repo), s["switched"], s["pulled"]) == ("main", True, True) and _out(tmp, repo, "status", "-s") == "",
          "a missing local default is made without a config, and a hook's exit code is no refusal")
    check((b["deleted"], stands(repo), rec) == (True, False, False) and "--remove-section" in "".join(s["notes"]),
          "a config git could not write is no failed delete, and what it left is said")

    repo, head = _merged(tmp, "moving")
    s, b, rec = run(repo, head, patch="""
real = m._bring_back
def then(sg, root, *a):
    go = real(sg, root, *a)
    new = sg.sb.text(sg.sb.git(root, "commit-tree", "-p", "%s", "-m", "new", "%s^{tree}"))
    sg.sb.git(root, "update-ref", "refs/heads/%s", new)
    return go
m._bring_back = then
""" % (head, head, FEAT))
    check((on(repo), b["deleted"], stands(repo), rec) == ("main", False, True, True),
          "a commit made while the run went on keeps the branch")

    _no_records()
    good, head = _merged(tmp, "good")
    locked, at = _merged(tmp, "locked")
    _write(os.path.join(locked, ".git", "index.lock"), "")
    _git(tmp, good, "branch", "session/me", FEAT)
    _git(tmp, good, "branch", "develop", FEAT)
    outside = os.path.join(tmp, "outside.json")
    _write(outside, "{}")
    fine = _planning(good, head)
    replaced = dict(_planning(good, head, branch="feat/again"), at="2026-12-20T10:00:00Z")
    bare = dict(fine, path=None)
    bad = [dict(bare, branch="--upload-pack=x"), dict(bare, branch="main"), dict(bare, branch="session/me"),
           dict(bare, branch="main", default="develop", default_ref="origin/develop", merged_into="develop"),
           dict(bare, default_ref="refs/heads/" + FEAT), dict(bare, merged_head=None),
           dict(bare, merged_head="--all"), dict(bare, head="--all"),
           dict(bare, evidence="guess"), dict(bare, pr=None), dict(bare, merged_into="--all"),
           dict(bare, merged_into=None), dict(bare, evidence="git", merged_into="develop"), dict(bare, path=3),
           dict(bare, repo_path="/nowhere"), dict(bare, slug="acme/other"), dict(bare, path=outside), replaced]
    got = _settle(tmp, *bad, _planning(locked, at), "text", {"state": "merged"}, fine)
    check(len(got["skipped"]) == len(bad) + 1 and all(x["reason"] for x in got["skipped"])
          and got["skipped"][-2]["reason"].startswith("feat/again in %s: " % good)
          and "upload-pack" not in json.dumps(got["skipped"]) and os.path.exists(outside)
          and os.path.exists(replaced["path"]) and all(stands(good, x) for x in ("main", "session/me", "develop")),
          "an item check would not print, or whose record is another now, is skipped and named")
    check([(r["repo_path"], bool(r["stayed"]), r["stopped"], r["branches"][0]["deleted"], r["branches"][0]["record"])
           for r in got["repos"]] == [(locked, True, True, False, "kept"), (good, False, False, True, "removed")],
          "one repository's trouble stops no other")

    _no_records()
    _git(tmp, good, "branch", FEAT, head)
    calls = len(_lines(tmp, "ssh.log"))
    states = [_planning(good, None, branch="feat/%s" % n, state=n, evidence="host")
              for n in ("open", "none", "merged-elsewhere")]
    closed = _planning(good, None, state="closed", evidence="host", merged_into=None)
    got = _settle(tmp, closed, *states)
    check([(r["stopped"], b["branch"], b["deleted"], bool(b["kept"]), b["record"]) for r in got["repos"]
           for b in r["branches"]] == [(False, FEAT, False, True, "removed")] and stands(good)
          and not os.path.exists(closed["path"]), "closed: the record gone, the branch kept")
    closed = _planning(good, None, state="closed", evidence="host", merged_into=None)
    got = _settle(tmp, closed, patch="""
def remove(path):
    raise ValueError("the record could not be removed: no")
m._op().remove = remove
""")["repos"][0]
    check((got["branches"][0]["record"], len(got["notes"]), os.path.exists(closed["path"])) == ("kept", 1, True),
          "and one that cannot be removed is said to be kept")
    got = _settle(tmp, closed, patch="""
real = m._sg().sb.rev
def rev(root, ref):
    if ref.startswith("refs/heads/feat/"):
        raise m._sg().NotRun("git failed")
    return real(root, ref)
m._sg().sb.rev = rev
""")["repos"][0]
    check((got["branches"][0]["record"], got["branches"][0]["kept"], got["notes"]) == ("kept", "git failed", []),
          "so is one whose branch git could not read")
    os.unlink(closed["path"])
    check(all(os.path.exists(i["path"]) for i in states) and len(_lines(tmp, "ssh.log")) == calls,
          "any other state changes nothing, and none of them pulls")

    repo, head = _merged(tmp, "whole")
    op.write(_rec(repo_path=repo, slug="acme/whole", pr=7))
    _gh_says(tmp, _pr(7, FEAT, repo="whole", headRefOid=head))
    got = _settle(tmp, *[i for i in _check(tmp)["items"] if i["branch"] == FEAT])
    check(got["repos"][0]["branches"][0]["deleted"] and got["skipped"] == [], "check's own items are settled")
    repo, head = _merged(tmp, "loggedout")
    _no_records()
    op.write(_rec(repo_path=repo, slug="acme/loggedout", pr=7))
    _gh_says(tmp, fail=True)
    got = _settle(tmp, *_check(tmp)["items"])["repos"][0]
    check((got["switched"], got["branches"][0]["deleted"], stands(repo)) == (True, False, True),
          "with gh logged out nothing is force-deleted")
    for text in ("[", "[]", "{}"):
        _write(outside, text)
        r = _cli(tmp, "settle", "--plan", outside)
        check((r.returncode, r.stdout, r.stderr.count("\n")) == (2, "", 1), "a plan of %s is refused" % text)


def group_settle_specs(tmp):
    """after-merge.py settle in the specs repository: session files, an open run, session-branch mode."""
    _tools(tmp)
    folder = "specifications/PRD-A-1-x/dev-workflows/"
    cost, new = folder + "cost/s1.md", folder + "resume/r1.md"
    ours, theirs = ("## 2026-12-2%dT10:00:00Z \u2014 /specify \u2014 spec\n\nx: %d\n" % (n, n) for n in (1, 2))

    def specs_repo(name, conflict=False):
        """_merged's checkout, the local main behind, with a session file changed and another untracked; with
        <conflict>, origin's version of the first differs from the branch's, so git refuses to carry it."""
        repo = os.path.join(tmp, name)

        def work():
            _commit(tmp, repo, cost, "# Cost\n\n")

        _merged(tmp, name, work=work)
        if conflict:
            _git(tmp, repo, "checkout", "-q", "main")
            _git(tmp, repo, "pull", "-q", "--ff-only", "origin", "main")
            _commit(tmp, repo, cost, "# Cost\n\n" + theirs)
            _git(tmp, repo, "push", "-q", "origin", "main")
            _git(tmp, repo, "checkout", "-q", FEAT)
            _git(tmp, repo, "branch", "-qf", "main", "main~2")
        _write(os.path.join(repo, cost), "# Cost\n\n" + ours)
        _write(os.path.join(repo, new), "pointer\n")
        return repo, _out(tmp, repo, "rev-parse", FEAT)

    def run(repo, head, **kw):
        item = _planning(repo, head, kind="specs")
        entry = _worded(_settle(tmp, item, specs=repo, **kw)["repos"][0])
        return entry, _out(tmp, repo, "branch", "--show-current"), os.path.exists(item["path"])

    def kept(repo):
        return ours in _read(repo, cost) and _read(repo, new) == "pointer\n"

    repo, head = specs_repo("carried")
    s, on, rec = run(repo, head)
    check((on, s["kind"], s["branches"][0]["deleted"], kept(repo), rec) == ("main", "specs", True, True, False)
          and _out(tmp, repo, "log", "--format=%s", "-1") == "squash", "session files are carried, uncommitted")

    repo, head = specs_repo("refused", conflict=True)
    s, on, rec = run(repo, head)
    check((on, cost in s["stayed"], s["branches"][0]["deleted"], kept(repo), rec) == (FEAT, True, False, True, True),
          "where git cannot carry one, the checkout stays and the file is named")
    check((s["switched"], s["pulled"], len(s["notes"])) == (False, True, 1)
          and _out(tmp, repo, "rev-parse", "main") == _out(tmp, repo, "rev-parse", "origin/main"),
          "and the default branch, brought up to date all the same, is said to be")
    _write(os.path.join(repo, "README"), "changed\n")
    s, on, rec = run(repo, head)
    check(on == FEAT and "README" in s["stayed"] and cost not in s["stayed"], "another file's change still stops it")
    _git(tmp, repo, "checkout", "-q", "README")

    state = _sg()._load_module("specs_git_state")
    time.sleep(1.02 - time.time() % 1)  # a run counts as over once HEAD leaves its branch in or after the second it began in, and specs_repo has just left it
    state.save("session-1", "/specify", state.new("/specify", session="session-1", top=repo, branch=FEAT, stage="done",
                                                  started_by_script=True))
    _git(tmp, repo, "restore", cost)  # nothing else in the way
    s, on, rec = run(repo, head)
    check((on, "/specify" in s["stayed"], s["branches"][0]["deleted"], rec) == (FEAT, True, False, True),
          "an open run's checkout is not moved")
    check(s["way"] == "let it finish, or, where it is over, run this in a new session", "and the way on is said")
    s, on, rec = run(repo, head, CLAUDE_CODE_SESSION_ID="session-2")
    check((on, s["branches"][0]["deleted"]) == ("main", True), "another session's run is not this one's")

    for name, more, want in (("late", {}, True), ("lateother", {"notes.md": "x"}, False)):
        repo, head = specs_repo(name)
        for path, text in more.items():
            _write(os.path.join(repo, path), text)
        _git(tmp, repo, "add", "-A")
        _git(tmp, repo, "commit", "-qm", "chore: session files")
        s, on, rec = run(repo, head)
        b = s["branches"][0]
        check((on, b["ahead"], b["session"], b["at"], rec) == (FEAT, 1, want, repo, False),
              "a commit made while the pull request merged is known to hold session files alone, or not: " + name)

    def session_mode(repo):
        _git(tmp, repo, "config", "user.initials", "me")
        _git(tmp, repo, "config", "workflows.sessionBranch", "true")

    repo, head = specs_repo("mode", conflict=True)
    session_mode(repo)
    s, on, rec = run(repo, head)
    check((on, s["pulled"], s["branches"][0]["deleted"], kept(repo), theirs in _read(repo, cost))
          == ("main", True, True, True, True), "session-branch mode lifts the overlay and puts it back")
    check(ours.strip() in _out(tmp, repo, "show", "session/me:" + cost), "the session branch stands and holds it")
    dies = "def dies(*a):\n    raise m._sg().NotRun('signal 9 ended it')\nm._move = dies"
    for how, patch in (("moved", None), ("died", dies)):
        repo, head = specs_repo("left-out-" + how)
        session_mode(repo)
        made = "Zx9" + "kQ7vRt2m" * 2  # looks like a password, put together here so that no line of a file holds one
        with open(os.path.join(repo, cost), "a", encoding="utf-8") as fh:
            fh.write("DB_PASS" + "WORD=" + made + "\n")
        s, on, rec = run(repo, head, patch=patch)
        held = _out(tmp, repo, "show", "session/me:" + cost)
        check((on, made in held, made in _read(repo, cost), ours.strip() in held, "signal 9" in s["stayed"])
              == (FEAT if patch else "main", False, False, True, bool(patch))
              and len([n for n in s["notes"] if n.startswith("Left out of ") and cost in n]) == 1 and made not in json.dumps(s),
              "what looks like a password is taken out of a session file that the lift commits, and a note says so: the switch " + how)
    for name, hook, settings in (
            ("a hook that refuses the session branch", "#!/bin/sh\ngrep -q session && exit 1\nexit 0\n", ()),
            ("a filter that does not run", None, (("filter.turn.clean", "nosuch"), ("filter.turn.required", "true")))):
        repo, head = specs_repo("lift%d" % bool(hook))
        session_mode(repo)
        _git(tmp, repo, "fetch", "-q", "origin")
        _git(tmp, repo, "branch", "-qf", "main", "origin/main")
        _git(tmp, repo, "checkout", "-q", "main")
        theirs = repo + "-theirs"
        _git(tmp, tmp, "clone", "-q", os.path.join(tmp, "remote", "acme", os.path.basename(repo) + ".git"), theirs)
        _commit(tmp, theirs, "on.txt")
        _git(tmp, theirs, "push", "-q", "origin", "main")
        if hook:
            _write(os.path.join(repo, ".git", "hooks", "reference-transaction"), hook, 0o755)
        else:
            _write(os.path.join(repo, ".git", "info", "attributes"), "*.md filter=turn\n")
        for key, value in settings:
            _git(tmp, repo, "config", key, value)
        s, on, rec = run(repo, head)
        check((on, s["default_at"], s["way"], kept(repo), rec) == ("main", None, "put right what that names", True, True)
              and "another worktree" not in s["stayed"] and s["stayed"], "from main, %s: the reason is said, and the checkout "
              "is not called another worktree: %r" % (name, s["stayed"]))
    repo, head = specs_repo("modestays", conflict=True)
    session_mode(repo)
    _git(tmp, repo, "worktree", "add", "-q", os.path.join(tmp, "modestays-main"), "main")
    s, on, rec = run(repo, head)
    check((on, bool(s["stayed"]), s["branches"][0]["deleted"], kept(repo)) == (FEAT, True, False, True),
          "and puts it back where git refuses the switch")
    repo, head = specs_repo("modefails", conflict=True)
    session_mode(repo)
    _write(os.path.join(tmp, "ssh-down"), "")
    s, on, rec = run(repo, head, patch="""
sb = m._sg().sb
sb.lift = lambda root, branch: {"lifted": [], "unpreserved": ["%s"]}
def commit(*a):
    raise sb.NotRun("https://user:TOKEN@github.com/acme/x failed")
sb.commit = commit
""" % cost)
    os.unlink(os.path.join(tmp, "ssh-down"))
    check((s["pulled"], bool(s["pull_error"]), "not moved" in s["pull_error"]) == (False, True, False),
          "and a fetch that failed before it is said")
    check("TOKEN" not in json.dumps(s) and "github.com" in "".join(s["notes"]), "no note holds a credential")
    check((on, cost in s["stayed"], s["branches"][0]["deleted"], kept(repo)) == (FEAT, True, False, True),
          "a session file not yet safe on the session branch stops the switch")


def _pointer(read="none", without=None, twice=None, at="2026-12-20T10:00:00Z"):
    """A resume pointer as session-hygiene §1 writes it, one template line left out or written twice."""
    lines = [("Last completed", "/specify PRD-1-2 (again) \u2014 command complete (%s)" % at),
             ("Artifact", "none (read-only)"), ("Next step", "/dev-workflows:design PRD-1-2"),
             ("Carry-forward decisions", "none"), ("Read", read)]
    return "# Resume \u2014 PRD-1 (pe)\n\n" + "".join(
        "- **%s:** %s\n" % line * (2 if line[0] == twice else 1) for line in lines if line[0] != without)


def _random_folder(rng):
    """(files, legacy, age, [(name, whether it is readable, what grep shows its Read lines list)], the legacy file's
    datetime): what classify is given, and the facts it was written from, which _still_open reads in place of the
    text."""
    names = ["%02d.md" % n for n in range(rng.randint(1, 9))]
    old, now = "2026-12-01T10:00:00Z", "2026-12-09T10:00:00+01:00"
    date = rng.choice([old, now, None])
    files, facts = {}, []
    for n, name in enumerate(names):
        listed = [x for x in names[:n] if rng.random() < 0.4]  # chains, and forks where two list one
        listed += [x for x in ("gone.md", "../" + names[0], "resume.md", name) if rng.random() < 0.1]
        listed += ["resume.md (%s)" % d for d in (old, now) if rng.random() < 0.2]
        how = rng.choice(["", "", "", "", "no next step", "no read", "two reads"])
        parts = (listed[::2], listed[1::2]) if how == "two reads" else (listed,)
        lines = [", ".join(part) or "none" for part in parts]
        files[name] = _pointer("\n- **Read:** ".join(lines),
                               {"no next step": "Next step", "no read": "Read"}.get(how))
        facts.append((name, not how, [] if how == "no read" else listed))
    legacy = rng.choice([None, _pointer(at=date) if date else _pointer(without="Last completed")])
    return files, legacy, rng.choice([None, 0, 13, 14, 40]), facts, date


def _still_open(facts, legacy, date):
    """The files session-hygiene §1's two steps end up taking as open. Every Read line grep shows counts, until its
    pointer is itself taken as open, read, and found unreadable."""
    lapsed = set()
    while True:
        listed = [(name, entry) for name, _, entries in facts if name not in lapsed for entry in entries]
        out = {name for name, _, _ in facts if not any(entry == name and by != name for by, entry in listed)}
        unread = {name for name, readable, _ in facts if name in out and not readable}
        if unread == lapsed:
            return out | ({"resume.md"} if legacy and "resume.md (%s)" % date not in [e for _, e in listed] else set())
        lapsed = unread


def group_settle_project(tmp):
    """after-merge.py on a branch that watchbill_project.py pushed: no branch of its name was ever here, and it is no unit's."""
    _tools(tmp)
    name = "watchbill/project-1a2b3c4d"
    for how in ("kept", "deleted"):
        _no_records()
        repo, other, bare = _clone(tmp, how), os.path.join(tmp, how + "-other"), os.path.join(tmp, "remote", "acme", how + ".git")
        _git(tmp, tmp, "clone", "-q", bare, other)
        _git(tmp, other, "checkout", "-qb", name)
        _commit(tmp, other, ".dev-workflows/project.yml", "name: Lantern\n")
        _git(tmp, other, "push", "-q", "origin", name)
        head = _out(tmp, other, "rev-parse", "HEAD")
        _git(tmp, repo, "fetch", "-q", "origin")
        r = _cli(tmp, "record", "--repo", repo, "--branch", name, "--kind", "specs", "--command", "/workflows-core:project", "--pr", "7",
                 "--url", URL % (how, 7), SPECS_PATH=repo)
        _same((r.returncode, r.stderr, [(x["branch"], x["head"], x["key"], x["pr"]) for x in _op().read_all()[0]]), (0, "", [(name, head, None, 7)]),
              "the project's branch is recorded with its commit")
        _gh_says(tmp, _pr(7, name, "OPEN", repo=how, headRefOid=head))
        got = _check(tmp, "--specs", repo)
        _same(([(i["state"], i["evidence"], i["folder"]) for i in got["items"]], got["skipped"]), ([("open", "host", None)], []), "it is open")
        _git(tmp, other, "checkout", "-q", "main")
        _git(tmp, other, "merge", "-q", "--squash", name)
        _git(tmp, other, "commit", "-qm", "squash")
        _git(tmp, other, "push", "-q", "origin", "main", *([":" + name] if how == "deleted" else []))
        _gh_says(tmp, _pr(7, name, repo=how, headRefOid=head))
        got, said = _check(tmp, "--specs", repo), []
        _same([(i["state"], i["evidence"], i["merged_head"]) for i in got["items"]], [("merged", "host", head)], "then merged")
        entry = _settle(tmp, *got["items"], specs=repo, said=said)["repos"][0]
        b = entry["branches"][0]
        _same((entry["pulled"], entry["stayed"], entry["notes"], b["deleted"], b["kept"], b["record"], b["elsewhere"], _op().read_all(),
               os.path.exists(os.path.join(repo, ".dev-workflows", "project.yml"))), (True, None, [], False, None, "removed", False, ([], []), True),
              "the checkout has the file, and the record is gone, the branch %s at origin" % how)
        _same(said[-1:], ["  #7  merged \u2014 %s is gone here already" % name], "and the report says so")


def group_pointers(tmp):
    """resume_pointers.py: which pointers are open, and which can go."""
    classify = _rp().classify
    c = classify({"1.md": _pointer(), "2.md": _pointer("1.md"), "3.md": _pointer("2.md")}, None, None)
    check(c == {"open": ["3.md"], "removable": ["1.md", "2.md"], "unreadable": [], "legacy": "none"},
          "the chain's newest stays")
    for how in ({"without": "Read"}, {"without": "Next step"}, {"without": "Last completed"}, {"twice": "Read"},
                {"without": "Carry-forward decisions"}, {"twice": "Next step"}):
        c = classify({"1.md": _pointer(), "2.md": _pointer("1.md", **how)}, None, None)
        check((c["open"], c["removable"], c["unreadable"]) == (["1.md"], [], ["2.md"]),
              "an unreadable pointer supersedes nothing: %s" % how)
    c = classify({"1.md": _pointer(without="Read"), "2.md": _pointer("1.md")}, None, None)
    check((c["removable"], c["unreadable"]) == (["1.md"], []), "a listed pointer goes with its lister's word")
    c = classify({"1.md": _pointer(), "2.md": _pointer(" `1.md` ,2.md, ../1.md").replace("\n", "\r\n")}, None, None)
    check((c["open"], c["removable"]) == (["2.md"], ["1.md"]),
          "a name in backticks or before a CRLF is read, and a pointer that lists itself stays")

    held = "# Resume \u2014 PRD-1 (pe)\n\n- **Next step:** x\n- **Carry-forward decisions:** %s\n- **Read:** none\n"
    for items, want in (("none", 0), ("`none`.", 0), ("", 0), ("hold the release note back", 1),
                        ("one decision\nanother one", 2), ("\n  - a\n    and more of it\n  - b", 2), ("two:\n  1. a\n  2) b", 2),
                        ("a decision above\n  - a\n  - b", 3)):
        got = _rp().about(held % items, set())["items"]
        check(got == want, "%r holds %d note(s)" % (items, want) + ("" if got == want else ", not %d" % got))
    for last, want in (("/dev-workflows:design PRD-1-2 \u2014 done", "design"), ("`/design PRD-1-2` \u2014 done", "design"),
                       ("the design \u2014 done", None)):
        check(_rp().about(_pointer().replace("/specify PRD-1-2 (again) \u2014 command complete", last), set())["last"] == want,
              "the command that wrote it: " + last)
    for ahead, want in (("/a:b PRD-1 (Dev), once merged", True), ("`/a:b PRD-1` (Dev)", True), ("merge, then /a:b PRD-1", False),
                        ("/c:d first, then /a:b PRD-1", False), ("PRD fully processed", False), ("/a:bc PRD-1", False)):
        check(_rp().about(_pointer().replace("/dev-workflows:design PRD-1-2", ahead), {"/a:b"})["opens"] is want,
              "a step that %s with a command of the family: %s" % ("opens" if want else "does not open", ahead))

    known = {"/s:scan", "/d:fix"}
    for ahead, want in (("/s:scan PRD-1-2 --triage, no merge before it", "--triage"), ("`/s:scan PRD-1-2` `--import` x", "--import"),
                        ("/s:scan PRD-1-2 --effort high", None), ("/s:scan PRD-1-2 --skip-costs", None), ("/s:scan PRD-1-2", None),
                        ("/s:scan /a/b --triage", None), ("merge, then /s:scan PRD-1-2 --triage", None)):
        got = _rp().about(_pointer().replace("/dev-workflows:design PRD-1-2", ahead), known)["mode"]
        _same(got, want, "the flag that makes another run of the step: " + ahead)
    fix, triage = ("/d:fix", "PRD-1-2", None), ("/s:scan", "PRD-1-2", "--triage")
    for items, want in (("\n  - /d:fix PRD-1-2 (Dev), from api,\n    since HIGH (waiting since 2026-12-01T10:00:00Z)\n  - b", [(*fix, True)]),
                        ("\n  - b\n    `/d:fix PRD-1-2` did not hold", [(*fix, False)]),
                        ("/s:scan PRD-1-2 --triage (waiting since x)\n/d:fix PRD-1-2", [(*triage, True), (*fix, False)]),
                        ("/d:fix the window; /x:y PRD-1-2", []), ("none", [])):
        _same(_rp().about(held % items, known)["carried"], want, "the runs that the notes name: %r" % items)

    dated, old = "resume.md (2026-12-01T10:00:00Z)", _pointer(at="2026-12-01T10:00:00Z")
    # A pointer a counted line lists is never opened, so nobody finds it unreadable and its own Read lines count.
    chain = {"1.md": _pointer(), "2.md": _pointer("1.md", "Next step"), "3.md": _pointer("2.md")}
    c = classify(chain, None, None)
    check((c["open"], c["removable"]) == (["3.md"], ["1.md", "2.md"]), "what a listed unreadable pointer lists goes too")
    c = classify({"1.md": _pointer(dated, "Next step"), "2.md": _pointer("1.md")}, old, 40)
    check((c["open"], c["removable"], c["legacy"]) == (["2.md"], ["1.md"], "removable"), "the legacy file with it")
    c = classify(dict(chain, **{"2.md": _pointer("none\n- **Read:** 1.md"), "4.md": _pointer("3.md")}), None, None)
    check((c["open"], c["removable"]) == (["4.md"], ["1.md", "2.md", "3.md"]), "and each of its two Read lines counts")

    two = {"1.md": _pointer(dated), "2.md": _pointer("1.md")}

    def of(legacy, age):
        c = classify(two, legacy, age)
        return c["legacy"], c["removable"]

    check(of(old, 14) == ("removable", ["1.md"]), "a listed legacy file goes after 14 days")
    check(of(old, 13) == of(old, None) == ("waiting", []), "before that, or at an unknown age, the folder waits")
    check(of(_pointer(at="2026-12-09T10:00:00Z"), 99) == ("open", ["1.md"]), "a rewritten legacy file is open")
    check(of(old.replace("Last completed", "Done"), 99) == ("open", ["1.md"]), "so is one with no datetime")
    check(of(_pointer(at="2026-12-01T10:00:00Z", twice="Last completed"), 99) == ("open", ["1.md"]), "or with two")
    check(of(None, None) == ("none", ["1.md"]), "without one the rest goes")

    seed = random.SystemRandom().randrange(1 << 32)
    rng, seen, bad = random.Random(seed), set(), None
    for n in range(500):
        files, legacy, age, facts, date = _random_folder(rng)
        c = classify(files, legacy, age)
        gone = set(c["removable"])
        kept = [f for f in facts if f[0] not in gone]
        before, after = _still_open(facts, legacy, date), _still_open(kept, legacy and c["legacy"] != "removable", date)
        said = set(c["open"]) | set(c["unreadable"]) | ({"resume.md"} if c["legacy"] == "open" else set())
        seen |= {(c["legacy"], bool(gone))}
        if before != after or (c["legacy"] != "waiting" and before != said):
            bad = bad or ": folder %d of seed %d: %r" % (n, seed, (files, legacy, age, c))
    check(bad is None, "pruning reopens nothing and deletes nothing open, over 500 random folders" + (bad or ""))
    check(seen >= {("none", True), ("open", True), ("removable", True), ("waiting", False)},
          "the random folders reach each state of the legacy file (seed %d)" % seed)


def group_prune(tmp):
    """after-merge.py prune, and what makes it due, on real repositories."""
    _tools(tmp)
    specs, bare = _clone(tmp, "specs"), os.path.join(tmp, "remote", "acme", "specs.git")
    one, two = "specifications/PRD-PRD-1-x", "specifications/BRD-B-2-y"
    names = ["%02d \u00e9.md" % n for n in range(20)]
    for folder in (one, two):
        for n, name in enumerate(names):
            read = ", ".join(names[max(n - 2, 0):n]) or "resume.md (2026-12-01T10:00:00Z)"
            _write(os.path.join(specs, folder, "dev-workflows", "resume", name), _pointer(read))
    os.unlink(os.path.join(specs, two, "dev-workflows", "resume", names[3]))
    os.symlink("nowhere", os.path.join(specs, two, "dev-workflows", "resume", names[3]))
    _write(os.path.join(specs, two, "dev-workflows", "resume", "folder.md", "x"), "")
    _write(os.path.join(specs, one, "dev-workflows", "resume.md"), _pointer(at="2026-12-01T10:00:00Z"))
    # Committed long before the default branch got it, by a merge.
    _git(tmp, specs, "checkout", "-qb", "side")
    _git(tmp, specs, "add", "-A")
    subprocess.run(["git", "-C", specs, "commit", "-qm", "notes"], check=True,
                   env=dict(_env(tmp), GIT_COMMITTER_DATE="2020-01-01T00:00:00Z"))
    _git(tmp, specs, "checkout", "-q", "main")
    _git(tmp, specs, "merge", "-q", "--no-ff", "-m", "merge", "side")
    _git(tmp, specs, "push", "-q", "origin", "main")
    _git(tmp, specs, "tag", "-am", "v1", "v1", "main")
    _git(tmp, specs, "config", "push.followTags", "true")
    tip = _out(tmp, specs, "rev-parse", "main")
    # A checkout with work in it, whose own pointers must not be read.
    _git(tmp, specs, "checkout", "-qb", "feat/mine", "main~1")
    _write(os.path.join(specs, "README"), "changed\n")
    _write(os.path.join(specs, "staged"), "")
    _git(tmp, specs, "add", "staged")
    _write(os.path.join(specs, one, "dev-workflows", "resume", "zz.md"), _pointer(names[-1]))
    temp = os.path.join(tmp, "temp")
    os.makedirs(temp)
    later = "import os; os.environ['TMPDIR'] = %r; m._now = lambda: %s + %d * 86400\n"
    born = int(_out(tmp, specs, "log", "-1", "--format=%ct", "main"))
    day = "cleanup/resume-pointers-" + time.strftime("%Y-%m-%d", time.gmtime(born + 14 * 86400))

    def pointers(age=14):
        return _call(tmp, "dict(m._cleanup(sg, plan), found=m._found(sg, *m._specs_of(sg, specs, folders)[::2], folders)[1])",
                     later % (temp, born, age) + """
specs, folders = %r, %r
plan = {"specs": {"path": specs}, "items": [{"state": "merged", "folder": folder} for folder in folders]}
""" % (specs, (one, two, "specifications/no")))

    def planned(*folders):
        path = os.path.join(tmp, "plan.json")
        _write(path, json.dumps({"items": [], "specs": dict(EMPTY["specs"], path=specs), "settled": {
            "repos": [], "skipped": []}, "cleanup": {"failed": None, "due": dict.fromkeys(folders, 20), "pending": None,
                                                    "host_answer": "answered", "opened": None}}))
        return path

    def state():
        """What prune may not touch, and the temporary directory it must leave empty."""
        # First, since it can refresh the index, and with no hook, since a hook's run is prune's to answer for.
        status = _out(tmp, specs, "-c", "core.hooksPath=/dev/null", "status", "--porcelain")
        with open(os.path.join(specs, ".git", "index"), "rb") as fh:
            index = fh.read()
        return (_out(tmp, specs, "symbolic-ref", "HEAD"), _out(tmp, specs, "for-each-ref", "refs/heads"), index,
                status, os.listdir(temp),
                [n for n in os.listdir(os.path.join(specs, ".git")) if n.startswith("sharedindex")])

    def remote():
        return dict(line.split() for line in _out(tmp, bare, "for-each-ref",
                                                  "--format=%(refname:lstrip=2) %(objectname)").splitlines())

    def prune(patch="", *folders):
        """What prune did, off the plan it saved, and what it pushed; the checkout must be as it was."""
        before, held = state(), remote()
        path = planned(*(folders or (one, two)))
        _json(tmp, "prune", "--plan", path, patch=later % (temp, born, 14) + patch)
        got = json.loads(_read(path))["cleanup"]["opened"]
        if state() != before:
            raise AssertionError("prune touched the checkout: %r" % (got,))
        return got, {k: v for k, v in remote().items() if held.get(k) != v}

    _gh_says(tmp)
    got = pointers()
    gone = {f: ["%s/dev-workflows/resume/%s" % (f, n) for n in names[:-1]] for f in (one, two)}
    gone[one].append(one + "/dev-workflows/resume.md")
    check({folder: sorted(paths) for folder, paths in got["found"].items()}
          == {one: sorted(gone[one]), two: sorted(gone[two]), "specifications/no": []},
          "the default branch's pointers are read, a listed link among them, never the checkout's")
    check((got["due"], got["pending"], got["host_answer"]) == ({one: 20}, None, "answered"), "the threshold is 20")
    was = len(_lines(tmp, "gh.log"))
    got = pointers(13)
    check(([len(paths) for paths in got["found"].values()], got["due"], len(_lines(tmp, "gh.log")))
          == ([0, 19, 0], {}, was), "a legacy file of 13 days holds its folder back, and nothing due asks nothing")

    # HEAD's hooks and a sharing index must make no difference.
    for name in ("pre-commit", "commit-msg", "post-index-change"):
        hook = os.path.join(specs, ".git", "hooks", name)
        _write(hook, "#!/bin/sh\necho ran >> \"$HOME/hooks.log\"\nexit 1\n", 0o755)
    _git(tmp, specs, "-c", "core.hooksPath=/dev/null", "config", "core.splitIndex", "true")
    got, pushed = prune()
    check(got == {"branch": day, "pr": 77, "url": URL % ("specs", 77), "folders": [{"folder": one, "count": 20},
                                                                                  {"folder": two, "count": 19}],
                  "error": None} and list(pushed) == [day], "one branch is pushed and its pull request opened")
    check(_lines(tmp, "hooks.log") == [], "no commit hook runs")
    sha = pushed[day]
    changed = _out(tmp, specs, "-c", "core.quotePath=false", "diff", "--name-status", "--no-renames", tip, sha)
    check(sorted(changed.splitlines()) == sorted("D\t" + p for p in gone[one] + gone[two]),
          "it holds the deletions of the removable pointers alone")
    check(_out(tmp, specs, "log", "-1", "--format=%P|%s|%an|%cn", sha)
          == tip + "|chore: remove 39 superseded resume pointers|Tester|Tester", "on the default's tip, as the user")
    log = json.loads(_lines(tmp, "gh.log")[-1])
    check(log[0][:10] == ["pr", "create", "-R", "acme/specs", "--base", "main", "--head", day, "--title",
                          "chore: remove 39 superseded resume pointers"] and log[1:] == ["1", "github.com"],
          "gh is told everything it would ask")
    adds = os.path.join(tmp, "adds")
    _git(tmp, tmp, "clone", "-q", bare, adds)
    _write(os.path.join(adds, one, "dev-workflows", "resume", "new.md"), _pointer(names[-1]))
    _commit(tmp, adds, "more")
    check(not raises(subprocess.CalledProcessError, _git, tmp, adds, "merge-tree", "--write-tree", "HEAD",
                     "refs/remotes/origin/" + day), "it merges cleanly beside an added pointer")

    race = """
real = m._capped
def run(sg, root, seconds, *args):
    if "push" in args and not os.path.exists(%r):
        open(%r, "w").close()
        sg.sb.git(%r, "update-ref", "refs/heads/%s-2", "main")
    return real(sg, root, seconds, *args)
m._capped = run
""" % (os.path.join(tmp, "raced"), os.path.join(tmp, "raced"), bare, day)
    got, pushed = prune(race)
    check(got["branch"] == day + "-3" and set(pushed) == {day + "-2", day + "-3"} and pushed[day + "-2"] == tip,
          "a taken name is passed over, and so is one taken while it pushes")
    _git(tmp, specs, "config", "remote.origin.fetch", "+refs/heads/*:refs/heads/*")
    _git(tmp, specs, "branch", day + "-4", "main")
    check(prune()[0]["branch"] == day + "-5", "a local branch keeps its name, and a mirror's mapping makes none")
    lost = """
real = m._capped
def run(sg, root, seconds, *args):
    r = real(sg, root, seconds, *args)
    r.returncode = 124 if "push" in args else r.returncode
    return r
m._capped = run
"""
    got = prune(lost)[0]
    check((got["branch"], got["error"]) == (day + "-6", None), "a push that landed though its call was cut off is known")

    _gh_says(tmp, refuse=True)
    got, pushed = prune()
    check((got["branch"], got["pr"], got["url"], list(pushed)) == (day + "-7", None, None, [day + "-7"])
          and "no access" in got["error"] and "TOKEN" not in got["error"],
          "a pull request that cannot be opened is an error, and the branch is named")
    # From here nothing may be pushed.
    head = "cleanup/resume-pointers-2026-01-01"
    _gh_says(tmp, _pr(5, head, "OPEN", repo="specs"))
    check(pointers()["pending"] == URL % ("specs", 5), "an open cleanup pull request is pending")
    got, pushed = prune()
    check((got["branch"], pushed) == (None, {}) and URL % ("specs", 5) in got["error"], "and no second one is opened")
    _gh_says(tmp, _pr(5, head, "CLOSED", repo="specs"), _pr(6, "cleanup/other", "OPEN", repo="specs"),
             _pr(7, head, "OPEN", repo="specs", isCrossRepository=True))
    got = pointers()
    check((got["pending"], got["host_answer"]) == (None, "answered"), "a closed one, another's or a fork's is not")
    for say, why in (({"fail": True}, "no-answer"), ({"raw": "[3]"}, "malformed"), ({"raw": "{}"}, "malformed")):
        _gh_says(tmp, **say)
        got = pointers()
        check((got["due"], got["pending"], got["host_answer"]) == ({one: 20}, None, why), "gh %s: that is said" % why)
        got, pushed = prune()
        check((got["branch"], pushed) == (None, {}) and why in got["error"], "and prune pushes nothing")
    _gh_says(tmp)
    got, pushed = prune("", "specifications/no")
    check((got["branch"], pushed, bool(got["error"]), got["folders"]) == (None, {}, True, []),
          "nothing removable, nothing pushed")
    _git(tmp, specs, "-c", "core.hooksPath=/dev/null", "config", "commit.gpgSign", "true")
    _git(tmp, specs, "config", "gpg.program", "false")
    got, pushed = prune()
    check((got["branch"], pushed, bool(got["error"])) == (None, {}, True), "a commit it cannot sign is not pushed")
    _git(tmp, specs, "config", "commit.gpgSign", "false")
    refusal = os.path.join(bare, "hooks", "pre-receive")
    _write(refusal, "#!/bin/sh\nexit 1\n", 0o755)
    got = prune()[0]
    check(got["branch"] is None and "pre-receive hook declined" in got["error"], "a push origin refuses says why")
    os.unlink(refusal)
    _write(os.path.join(tmp, "ssh-down"), "")
    got = prune()[0]
    check(got["branch"] is None and "could not be fetched" in got["error"] and "TOKEN" not in got["error"],
          "where the default branch cannot be fetched, nothing is pushed")
    os.unlink(os.path.join(tmp, "ssh-down"))
    _git(tmp, adds, "rm", "-qr", one, two)
    _git(tmp, adds, "commit", "-qm", "cleaned up")
    _git(tmp, adds, "push", "-q", "origin", "main")
    got, pushed = prune()
    check((pushed, "can be deleted" in got["error"]) == ({}, True), "a cleanup merged since the last fetch is not redone")
    for folder in ("../x", "/etc", "a", "specifications/../..", ""):
        r = _cli(tmp, "prune", "--plan", planned(folder))
        check((r.returncode, r.stdout, r.stderr.count("\n")) == (2, "", 1), "the folder %r is refused" % folder)


PRD = "specifications/PRD-PRD-12-orders"
UNIT, RESUME = PRD + "/EPIC-PRD-12-3-intake", PRD + "/dev-workflows/resume/"


class _Next:
    """A specs and an api checkout, and api's history: the unit's branch FEAT, its recorded commit
    and a review commit, both squashed onto a main that had moved."""

    def __init__(self, tmp):
        _tools(tmp)
        self.tmp, self.specs, self.api = tmp, _clone(tmp, "specs"), _clone(tmp, "api")
        self.before = _out(tmp, self.api, "rev-parse", "HEAD")
        self.on(FEAT, "-b")
        self.impl, self.review = self.made("a.txt", "b.txt"), self.made("c.txt")
        self.on("main")
        self.beside = self.made("other")
        _git(tmp, self.api, "merge", "-q", "--squash", FEAT)
        self.squash = self.made("a.txt")

    def on(self, branch, *how):
        _git(self.tmp, self.api, "checkout", "-q", *how, branch)

    def made(self, *names, text="x\n"):
        """A commit on api's HEAD that writes <text> to each of <names>, or an empty one."""
        for name in names:
            _write(os.path.join(self.api, name), text)
        _git(self.tmp, self.api, "add", "-A")
        _git(self.tmp, self.api, "commit", "-q", "--allow-empty", "-m", "work")
        return _out(self.tmp, self.api, "rev-parse", "HEAD")

    def put(self, files, *push):
        """Make <files>, {path: text or None}, all the checked-out specs branch holds of the tree, commit, and push."""
        for folder in ("specifications", "security"):
            shutil.rmtree(os.path.join(self.specs, folder), ignore_errors=True)
        for path, text in files.items():
            if text is not None:
                _write(os.path.join(self.specs, path), text)
        _git(self.tmp, self.specs, "add", "-A")
        _git(self.tmp, self.specs, "commit", "-q", "--allow-empty", "-m", "records")
        if push != (None,):
            _git(self.tmp, self.specs, "push", "-q", "origin", *(push or ("main",)))

    def ask(self, *merged, specs=None, api=None, heads=None):
        """What the unit left open: _checks' answers on its work in <api>, <merged> being its merged branch and the
        merge commit, and the folder's open pointers; <heads> is what origin says of its branches (_heads)."""
        return _call(self.tmp, "dict(zip(('conformance', 'scan'), said), open_pointers=found)", """
specs, at = %r, m._default(sg, %r)
with m._environment(m.OFFLINE):
    commits, session, lost = m._branches(sg, specs, at, %r)
    said = m._checks(sg, specs, %r, "api", commits, lost, %r, *%r)
    found = m._open_pointers(sg, specs, commits[0], session, %r)[0]
""" % (specs or self.specs, specs or self.specs, heads, UNIT, api or self.api, merged or (None, None), PRD))

    def said(self, *merged, **kw):
        got = self.ask(*merged, **kw)
        return got["conformance"], got["scan"]

    def nxt(self, conf=None, scan=None, record=None, merged=None, **files):
        """The two answers for records on the default branch alone, told of the pull request merged at <merged>."""
        self.put({UNIT + "/implementation.md": _built_at(self.impl) if record is None else record,
                  UNIT + "/_conformance.md": conf, UNIT + "/_security.md": scan, **files.get("more", {})})
        return self.said(*((FEAT, merged) if merged else ()))


def _built_at(commit, repo="api", at=None, day="2026-12-10", by="implement", branch=FEAT, pushed="true"):
    return ("## %s \u2014 /%s\n- repo:    %s\n  branch:  %s\n  base:    main\n  commit:  %s\n"
            "  pushed:  %s            # as the run left it\n%s\n"
            % (day, by, repo, branch, commit[:7], pushed, "  at:      %s\n" % at if at else ""))


def _scanned(commit, kind="scan", repo="api", folder="20261210T090000Z-0123abc"):
    return ("## 2026-12-10 \u2014 /security-workflows:scan\n- repo:     %s\n  commit:   %s\n"
            "  scan:     codebase scan, effort medium \u2014 security/%s/scans/%s/\n"
            "  kind:     %s, role dev\n  raised:   none\n\n" % (repo, commit[:7], repo, folder, kind))


def _checked(*lines):
    return ("---\nkey: PRD-12-3\n---\n# Conformance: PRD-12-3\n\n- **Not traced:** api at main @ abcdef1\n"
            "- **Code checked:** %s\n\n## Satisfied\n\n- api at main @ abcdef1\n" % "\n  ".join(lines))


def _at(commit):
    return _checked("api at origin/main @ " + commit)


def _run(commit, kind="scan", unit=None, mode="scan", scope=(), base=None, folder="another", verified=True, **more):
    return json.dumps({"seq": 1, "kind": kind, "unit": unit, "scan": commit and dict(
        more, folder=folder, commit=commit, mode=mode, scope=list(scope), base=base, verified=verified)})


def group_next(tmp):
    """What a unit left open: how each file is read."""
    t = _Next(tmp)
    api, specs, nxt = t.api, t.specs, t.nxt
    impl, before = t.impl, t.before
    _git(tmp, api, "tag", "deadbee", t.squash)

    def state(repo):
        return (_out(tmp, repo, "for-each-ref"), _out(tmp, repo, "count-objects", "-v"),
                _files(os.path.join(repo, ".git")))

    untouched = state(api)
    check(nxt() == ("not-run", "not-run"), "no record: not run")
    check(nxt(_at(impl), _scanned(impl)) == ("run", "run"), "checked at the implementation commit")
    check(nxt(_at(t.review), _scanned(before) + _scanned(t.review)) == ("run", "run"), "or after it, by any scan")
    check(nxt(_at(before), _scanned(before)) == ("not-run", "not-run"), "a check of older code does not count")
    check(nxt(_at("0123456"), _scanned("0123456")) == ("unknown", "unknown"), "a commit this clone lacks is unknown")
    check(nxt(None, _scanned("deadbee") + _scanned(before))[1] == "unknown", "a tag named like a commit is none")
    check(nxt(None, _scanned(before) + _scanned(impl, "import"))[1] == "run", "an import is a scan")
    check(nxt(None, _scanned(impl, "verify") + _scanned(impl, "triage"))[1] == "not-run", "a verify or triage is not")
    check(nxt(_checked("web at feat/api @ " + impl), _scanned(impl, repo="web")) == ("not-run", "not-run"),
          "nor is a check of another repository, or a commit named outside Code checked")
    check(nxt(_checked("web at feat/api @ " + before, "api at %s @ %s" % (FEAT, impl)))[0] == "run",
          "one line per repository")
    check(nxt(_checked("api, by hand"))[0] == "unknown", "a line that names the repository and no commit is unknown")
    check(nxt(more={PRD + "/_conformance.md": _at(impl)})[0] == "run", "the PRD's record covers its Epics")

    late, early = _built_at(impl, at="2026-12-09T12:00:00Z  # UTC"), _built_at(before)
    check(nxt(_at(before), None, late + early)[0] == "not-run", "the latest block is the one of the latest instant")
    check(nxt(_at(before), None, late.replace("T12", "T25") + early)[0] == "run", "an impossible instant is none")
    check(nxt(_at(before), None, early + _built_at(impl, "web", day="2026-12-11"))[0] == "run",
          "another repository's is not it")
    for name, record in (("no block names the repository", _built_at(impl, "web")), ("no block", "# Implementation\n"),
                         ("a block's date is none", _built_at(impl, day="2026-12-99"))):
        check(nxt(_at(impl), None, record) == ("unknown", "unknown"), "unknown where " + name)
    check(nxt(_at(impl), None, _built_at("--all")) == ("unknown", "not-run"),
          "a recorded commit of no commit's shape is none")
    check(_named(None, api, "--all") is None, "and git is never given it")

    runs = "security/api/runs/0001-20261211T100000Z-0123abcd.json"
    for name, run, want in (
            ("a repository scan's run record counts", _run(impl), "run"),
            ("so does an import's", _run(impl, "import", scope=["."]), "run"),
            ("a verify's does not", _run(impl, "verify"), "not-run"),
            ("nor a triage's", _run(None, "triage"), "not-run"),
            ("one of older code does not", _run(before), "not-run"),
            ("one of part of the repository leaves it unknown", _run(impl, scope=["src"]), "unknown"),
            ("one that cannot be read does too", "{", "unknown"),
            ("the unit's own change scan counts", _run(t.review, unit="PRD-12-3", mode="changes", base=before), "run"),
            ("another unit's does where its change holds the work",
             _run(t.review, unit="PRD-12-33", mode="changes", base=before), "run"),
            ("not where its base holds it", _run(t.review, unit="PRD-12-4", mode="changes", base=impl), "not-run"),
            ("nor on a commit not here", _run("0" * 40, unit="PRD-12", mode="changes", base=before), "not-run"),
            ("and one with no base leaves it unknown", _run(t.review, unit="PRD-12-4", mode="changes"), "unknown"),
            ("a whole scan by its newer name counts, on the default branch too", _run(impl, mode="scan.full", base=impl), "run"),
            ("one of part does not", _run(impl, unit="PRD-12-3", mode="scan.full", scope=["src"]), "unknown"),
            ("a change scan by its newer name is one", _run(t.review, unit="PRD-12-4", mode="scan.changes", base=impl), "not-run"),
            ("and one of a kind not known here leaves it unknown", _run(impl, unit="PRD-12-3", mode="scan.new"), "unknown"),
            ("a scan of one commit read that commit alone, the branch's last or not",
             _run(t.review, "import", "PRD-12-3", "scan.commit", base=before), "unknown"),
            ("by its older name too", _run(t.review, "import", "PRD-12-3", "commit", base=before), "unknown"),
            ("and by a path, for no unit", _run(t.review, "import", None, "scan.commit", base=before), "unknown"),
            ("one of older code is none", _run(before, "import", "PRD-12-3", "scan.commit", base=before), "not-run"),
            ("a change scan of one folder leaves it unknown", _run(t.review, unit="PRD-12-3", mode="scan.changes", scope=["docs"],
                                                                    base=before), "unknown"),
            ("one with the whole for its scope does not", _run(t.review, unit="PRD-12-3", mode="scan.changes", scope=["./"],
                                                               base=before), "run"),
            ("nor does one of a folder where its base holds the work", _run(t.review, unit="PRD-12-4", mode="scan.changes",
                                                                            scope=["docs"], base=impl), "not-run"),
            ("an unverified scan leaves it unknown, a whole one", _run(impl, mode="scan.full", verified=False), "unknown"),
            ("and a change scan", _run(t.review, unit="PRD-12-3", mode="scan.changes", base=before, verified=False), "unknown"),
            ("one that did not reach each file still counts", _run(impl, mode="scan.full", complete=False), "run")):
        check(nxt(more={runs: run, "security/api/runs/old.json/x": "a folder is no record"})[1] == want, name)
    same = "20261210T090000Z-0123abc"
    for name, run, want in (
            ("the run record of the scan a block names decides: a scoped import is unknown",
             _run(impl, "import", "PRD-12-3", scope=["src"], folder=same), "unknown"),
            ("one that names its folder apart does too", _run(impl, "import", "PRD-12-3", scope=["src"], folder="a sentence",
                                                              kept_in=same), "unknown"),
            ("a whole one counts", _run(impl, "import", "PRD-12-3", folder=same), "run"),
            ("so does a change scan recorded under another key", _run(t.review, unit="OLD-3", mode="changes",
                                                                      folder=same), "run"),
            ("a verify does not", _run(impl, "verify", "PRD-12-3", folder=same), "not-run"),
            ("one of another scan leaves the block its word", _run(before, folder="another"), "run"),
            ("and so does one with no scan", _run(None, "triage"), "run")):
        check(nxt(None, _scanned(impl, "import"), more={runs: run})[1] == want, name)

    legacy = _pointer(at="2026-12-01T10:00:00Z")
    records = {UNIT + "/implementation.md": _built_at(before) + _built_at(impl),
               PRD + "/dev-workflows/resume.md": legacy,
               RESUME + "1.md": _pointer(), RESUME + "2.md": _pointer("1.md"),
               RESUME + "3.md": _pointer(without="Read")}
    t.put(records)
    got = t.ask()["open_pointers"]
    check(got == [["resume.md", legacy], ["2.md", _pointer("1.md")]], "the default branch's open pointers")
    _git(tmp, specs, "checkout", "-qb", "session/tt")
    rewritten = _pointer(at="2026-12-22T10:00:00Z")
    more = {RESUME + "2.md": _pointer("1.md", at="2026-12-21T10:00:00Z"),
            RESUME + "4.md": _pointer("resume.md (2026-12-01T10:00:00Z)"),
            PRD + "/dev-workflows/resume.md": rewritten,
            UNIT + "/implementation.md": _built_at(before), UNIT + "/_conformance.md": _at(impl),
            UNIT + "/_security.md": _scanned(before)}
    t.put(dict(records, **more), "session/tt")
    # Another clone's commit, which only origin's copy of the session branch holds.
    more.update({RESUME + "5.md": _pointer("4.md"),
                 PRD + "/dev-workflows/resume.md": _pointer(at="2026-12-23T10:00:00Z")})
    t.put(dict(records, **more), "session/tt")
    _git(tmp, specs, "reset", "-q", "--hard", "HEAD~1")
    _git(tmp, specs, "checkout", "-q", "main")
    check(t.ask()["open_pointers"] == got, "a session branch is not read where the mode is off")
    _git(tmp, specs, "config", "workflows.sessionBranch", "true")
    check(t.said() == ("unknown", "unknown"), "with it on and no identity, no record is no answer")
    _git(tmp, specs, "config", "user.initials", "nn")
    check(t.said() == ("unknown", "unknown"), "nor is it where the session branch is not here")
    _git(tmp, specs, "config", "user.initials", "tt")
    got = t.ask()
    check(got["open_pointers"] == [["resume.md", rewritten], ["2.md", _pointer("1.md")], ["5.md", _pointer("4.md")]],
          "its pointers are read beside the default's, whose files come first, the legacy one's aside")
    check((got["conformance"], got["scan"]) == ("run", "not-run"),
          "and so are its records, a block both branches hold being one")
    _git(tmp, specs, "update-ref", "-d", "refs/remotes/origin/session/tt")
    check([name for name, _ in t.ask()["open_pointers"]] == ["resume.md", "2.md", "4.md"],
          "origin's copy may be missing")
    _git(tmp, specs, "config", "workflows.sessionBranch", "false")

    # Outside that mode the records travel on whatever plugin branch the checkout stood on.
    held = {UNIT + "/implementation.md": _built_at(impl)}
    t.put(held)
    for branch, where, want in (("conformance/PRD-12-3-x", "origin", "run"), ("ready/PRD-12-3-x", "local", "run"),
                                ("feat/PRD-12-3-x", "local", "not-run"), ("main", "local", "run")):
        if branch != "main":
            _git(tmp, specs, "checkout", "-qb", branch)
        t.put(dict(held, **{UNIT + "/_conformance.md": _at(impl), UNIT + "/_security.md": _scanned(impl)}),
              branch if where == "origin" else None)
        _git(tmp, specs, "checkout", "-q", "main")
        if where == "origin":
            _git(tmp, specs, "branch", "-qD", branch)
        check(t.said() == (want, want), "records on %s's %s: %s" % (where, branch, want))
        if where == "origin":
            check([t.said(heads=heads) for heads in ({}, {branch: OID})] == [("not-run",) * 2, ("run",) * 2],
                  "but not where origin has that branch no more")
        _git(tmp, specs, "update-ref", "-d", "refs/remotes/origin/" + branch) if where == "origin" else None
        _git(tmp, specs, "reset", "-q", "--hard", "origin/main")
        if branch != "main" and where == "local":
            _git(tmp, specs, "branch", "-qD", branch)
    _git(tmp, specs, "checkout", "-qb", "design/PRD-12-4-y")
    t.put({UNIT + "/implementation.md": _built_at(impl) + _built_at(t.review, by="fix", day="2026-12-12")}, None)
    _git(tmp, specs, "checkout", "-q", "main")
    t.put(dict(held, **{UNIT + "/_conformance.md": _at(impl)}))
    check(t.said()[0] == "not-run", "a newer block on an unmerged design/ branch is the latest")
    _git(tmp, specs, "checkout", "-q", "design/PRD-12-4-y")
    t.put({UNIT + "/implementation.md": _built_at(t.review, by="fix")}, None)
    _git(tmp, specs, "checkout", "-q", "main")
    check(t.said()[0] == "unknown", "which of two branches' blocks of one day is the latest cannot be told")
    _git(tmp, specs, "branch", "-qD", "design/PRD-12-4-y")

    _git(tmp, specs, "remote", "set-head", "origin", "-d")
    was = len(_lines(tmp, "ssh.log"))
    check((t.said()[0], len(_lines(tmp, "ssh.log")) - was) == ("run", 1),
          "origin is asked which its default is where origin/HEAD is unset, by one call")
    _git(tmp, specs, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")

    was = state(specs), _lines(tmp, "ssh.log")
    check(t.said()[0] == "run" and (state(specs), _lines(tmp, "ssh.log")) == was and state(api) == untouched,
          "that writes nothing and reaches no remote")


def group_waits(tmp):
    """What after-merge.py knows of the request that a pointer's step waits for: never another one's merge."""
    _tools(tmp)
    op, when, made = _op(), "2026-12-20T10:00:00Z", [0]
    path = PRD + "/dev-workflows/resume/1.md"
    text = _pointer(at=when).replace("/specify PRD-1-2 (again)", "/dev-workflows:design PRD-12-3").replace(
        "# Resume \u2014 PRD-1 (pe)", "# Resume \u2014 PRD-12 / PRD-12-3 (dev)").replace(
        "/dev-workflows:design PRD-1-2", "/dev-workflows:implement PRD-12-3 (once the pull request above is merged)")

    def at(date, repo, *args):
        subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, env=dict(
            _env(tmp), GIT_COMMITTER_DATE=date, GIT_AUTHOR_DATE=date))

    def request(gitlab=False, how="--squash", session=False, merged="2026-12-21T09:00:00Z", record=True, landed=True,
                also=None, path=path, **kw):
        """The request check names for the pointer: a design handed off at 09:50 on its branch, its run's pointer written at
        <when> behind it, or with <session> on the session branch; merged by <how> at <merged>. <kw> goes into the record;
        <also> is a second record; not <landed>, the session branch's own request has merged and the design's has not."""
        made[0] += 1
        name = "w%d" % made[0]
        repo, bare = _on_gitlab(tmp, name) if gitlab else (_clone(tmp, name), os.path.join(tmp, "remote", "acme", name + ".git"))
        _git(tmp, repo, "commit", "-q", "--amend", "--reset-author", "--allow-empty", "--date", "2026-12-01T10:00:00Z", "-m", "x")
        for file, body in ((PRD + "/prd.md", "---\nkind: prd\nkey: PRD-12\n---\n"),
                           (UNIT + "/epic.md", "---\nkind: epic\nkey: PRD-12-3\n---\n")):
            _write(os.path.join(repo, file), body)
        _git(tmp, repo, "add", "-A")
        at("2026-12-01T10:00:00Z", repo, "commit", "-q", "--amend", "-m", "first")
        _git(tmp, repo, "push", "-qf", "origin", "main")
        branch = "design/PRD-12-3-x"
        _git(tmp, repo, "checkout", "-qb", branch)
        _write(os.path.join(repo, UNIT, "design.md"), "design\n")
        _git(tmp, repo, "add", "-A")
        at("2026-12-20T09:50:00Z", repo, "commit", "-qm", "design")
        head = _out(tmp, repo, "rev-parse", "HEAD")
        _git(tmp, repo, "push", "-qu", *(["-o", "merge_request.create"] if gitlab else []), "origin", branch)
        if session:
            _git(tmp, repo, "config", "workflows.sessionBranch", "true")
            _git(tmp, repo, "config", "user.initials", "tt")
            _git(tmp, repo, "checkout", "-qb", "session/tt", "main")
        _write(os.path.join(repo, path), text)
        _git(tmp, repo, "add", "-A")
        at(when, repo, "commit", "-qm", "pointer")
        _git(tmp, repo, "push", "-q", "origin", "HEAD")
        last = _out(tmp, repo, "rev-parse", branch)
        there = os.path.join(tmp, name + "-there")
        _git(tmp, tmp, "clone", "-q", bare, there)
        for merging in ([branch] if landed else []) + (["session/tt"] if not landed else []):
            if how == "--ff-only":
                _git(tmp, there, "merge", "-q", how, "origin/" + merging)
            else:
                at(merged, there, "merge", "-q", how, *(["-m", "merge"] if how == "--no-ff" else []), "origin/" + merging)
            at(merged, there, "commit", "-qm", "squash") if how == "--squash" else None
        _git(tmp, there, "push", "-q", "origin", "main")
        host = "git.example.com" if gitlab else "github.com"
        _git(tmp, repo, "checkout", "-q", "main")
        _no_records()
        for rec in ([dict(dict(head=head, at="2026-12-20T09:50:00Z", pr=1), **kw)] if record else []) + ([also] if also else []):
            op.write(_rec(**dict(dict(repo_path=repo, host=host, slug="acme/" + name, branch=branch, kind="specs", url=None,
                                      key="PRD-12-3", specs="%s/acme/%s" % (host, name), command="/dev-workflows:design"), **rec)))
        _gh_says(tmp, *([] if gitlab else [_pr(1, branch, "MERGED" if landed else "OPEN", repo=name, headRefOid=last,
                                               closedAt=merged if landed else None)]))
        plan = _check(tmp, "--key", "PRD-12-3", SPECS_PATH=repo)
        pointers = plan["looked"]["folders"].get(PRD, {"pointers": []})["pointers"]
        return pointers[0]["request"] if pointers else "no pointer"

    byway, own = {"branch": None, "merged": True}, {"branch": "design/PRD-12-3-x", "merged": True}
    for gitlab in (False, True):
        for how in ("--squash", "--no-ff"):
            check(request(gitlab, how) == byway, "the merge that brought the pointer brought its run's work: that is the request "
                  "(%s, %s)" % ("GitLab" if gitlab else "GitHub", how))
        check(request(gitlab, record=False) == byway, "with no record as well")
    check(request(how="--ff-only") == own, "commit by commit it is not to be seen there: the record and the times say it")
    old = PRD + "/dev-workflows/resume.md"
    check((request(path=old), request(path=old, record=False)) == (own, None), "nor is it said by the one file every run once "
          "wrote over, whose text can be a later one")
    check(request(True, "--ff-only") is None, "and on a GitLab nothing does")
    check(request(session=True) == request(True, session=True) == own, "a pointer of the session branch: the record, and the "
          "merge that came after it")
    early = dict(merged="2026-12-20T09:55:00Z")
    check(request(session=True, **early) is None and request(True, session=True, **early) is None,
          "one that merged before the pointer was written is not the one it waits for")
    check(request(session=True, command="/product-workflows:specify") is None, "nor one that another command opened")
    check(request(session=True, at="2026-12-20T12:00:00Z") is None, "nor one opened since")
    newer = dict(branch="design/PRD-12-3-refine", pr=490, head=OID, at="2026-12-20T09:58:00Z", repo_path="/elsewhere/specs")
    check(request(session=True, also=newer) is None and request(also=newer) is None, "nor where another of the unit's is recorded "
          "that this run does not know to have merged")
    check(request(session=True, landed=False) == dict(own, merged=False), "one that is still open is told from one that merged, "
          "though the default branch has the pointer by the session branch")
    check(request(session=True, landed=False, record=False) is None, "and with no record nothing says so: a session branch's own "
          "request brings no work")


def group_next_merges(tmp):
    """What a unit left open: which commits hold its work, by how it was merged."""
    t = _Next(tmp)
    api, nxt = t.api, t.nxt
    impl, squash = t.impl, t.squash
    _git(tmp, api, "push", "-q", "origin", "main", FEAT)
    t.on("alone", "--orphan")
    alone = t.made("alone")
    # What a run after the first did: undo part of it, then nothing at all, or what main has already.
    t.on(FEAT)
    _git(tmp, api, "rm", "-q", "b.txt")
    undo, empty = t.made(), t.made()
    _git(tmp, api, "reset", "-q", "--hard", undo)
    same = t.made("other")
    _git(tmp, api, "reset", "-q", "--hard", t.before)
    t.made("z", text="z\n")
    _git(tmp, api, "rm", "-q", "z")
    cancelled = t.made()
    t.on("main")
    # A /fix cut from main once the first pull request merged, and merged by a squash.
    t.on("fix/x", "-b")
    nothing, fixed = t.made(), t.made("a.txt", text="fixed\n")
    t.on("main")
    _git(tmp, api, "merge", "-q", "--squash", "fix/x")
    fix_squash = t.made("late")
    rewritten = t.made("b.txt", "c.txt", text="y\n")
    # A rebase merge of two commits, one main had moved past.
    t.on("feat/r", "-b")
    r1, r2 = t.made("r1"), t.made("r2")
    t.on("main")
    t.made("other2")
    _git(tmp, api, "cherry-pick", r1, r2)
    rebased = _out(tmp, api, "rev-parse", "HEAD")
    # A true merge, whose branch was itself rebased and rewritten in review after the recorded commit.
    t.on("feat/m", "-b")
    old = t.made("m", text="1\n")
    _git(tmp, api, "reset", "-q", "--hard", "HEAD~1")
    t.made("m0")
    reviewed = t.made("m", text="2\n")
    t.on("main")
    side = t.made("other3")
    _git(tmp, api, "merge", "-q", "--no-ff", "-m", "merge", "feat/m")
    true = _out(tmp, api, "rev-parse", "HEAD")
    _git(tmp, api, "revert", "--no-edit", "-m", "1", true)
    undone = _out(tmp, api, "rev-parse", "HEAD")
    _git(tmp, api, "branch", "-qD", FEAT, "fix/x", "feat/r", "feat/m")

    def of(built, checked, merged=None, **kw):
        return nxt(_at(checked), None, _built_at(built, **kw), merged)[0]

    for name, built, checked, bare, told in (
            ("the squash itself", impl, squash, "run", "run"),
            ("main before it", impl, t.beside, "unknown", "not-run"),
            ("main after its lines were rewritten", impl, rewritten, "unknown", "run"),
            ("no history in common", impl, alone, "unknown", "unknown"),
            ("the branch's review commit", impl, t.review, "run", "run")):
        check((of(built, checked), of(built, checked, squash)) == (bare, told),
              "%s: %s, and %s told of the merge" % (name, bare, told))
    for name, built in (("undid part of it", undo), ("then did nothing", empty), ("then what main has", same)):
        check(of(built, squash) != "run", "a squash made before the unit %s does not hold it" % name)

    check(of(cancelled, t.beside) == "unknown", "work that came to nothing is held by no other commit")

    check(nxt(_at(impl), _scanned(t.review), _built_at(impl) + _built_at(fixed, by="fix", day="2026-12-12"))
          == ("not-run", "not-run"), "a check before the first merge is older than a /fix after it")
    check(of(nothing, t.review, by="fix") == "unknown", "but not than one that changed nothing")
    check(of(fixed, fix_squash, by="fix") == "run", "a check of the /fix's squash ran on it")
    check((of(r2, rebased), of(r2, rebased, rebased)) == ("run", "run"), "a rebase merge holds the work")
    check(of(r2, _out(tmp, api, "rev-parse", rebased + "~1"), rebased) == "not-run", "its last commit but one does not")
    check((of(reviewed, true), of(reviewed, side, true)) == ("run", "not-run"), "a true merge does, main before it not")
    check(of(old, reviewed, true) != "not-run", "a check of the rebased branch that merged is never not run")
    check((of(r2, undone), of(reviewed, undone)) == ("run", "run"), "a revert leaves the commit in the history")

    later = "2099-01-01T00:00:00Z"
    check(of(impl, rewritten, squash, at=later) == "unknown", "a block written after the merge is not what merged")
    check(of(impl, rewritten, squash, pushed="false") == "unknown", "nor is one never pushed")
    check(of(impl, rewritten, squash, branch="feat/other") == "unknown", "nor one of another branch")
    check(of(impl, rewritten, OID) == "unknown", "a merge commit not here tells nothing")

    bare = os.path.join(tmp, "remote", "acme", "api.git")
    _git(tmp, api, "push", "-q", "origin", "main")
    _git(tmp, bare, "config", "uploadpack.allowFilter", "true")
    _git(tmp, os.path.join(tmp, "remote", "acme", "specs.git"), "config", "uploadpack.allowFilter", "true")
    part, shallow, specs = (os.path.join(tmp, name) for name in ("part", "shallow", "part-specs"))
    _git(tmp, tmp, "clone", "-q", "--filter=blob:none", "--no-checkout", "git@github.com:acme/api.git", part)
    _git(tmp, tmp, "clone", "-q", "--depth=1", "git@github.com:acme/api.git", shallow)
    nxt(_at(rewritten))  # to compare the two takes the text of a file each side wrote
    was = _lines(tmp, "ssh.log")
    check((t.said(api=part)[0], _lines(tmp, "ssh.log") == was) == ("unknown", True),
          "a partial clone's missing objects are not fetched")
    check(t.said(FEAT, squash, api=part)[0] == "run", "its commits answer all the same")
    nxt(_at(undone), None, _built_at(impl, at="2026-12-10T10:00:00Z"))
    check((t.said(api=shallow)[0], t.said(FEAT, undone, api=shallow)[0])
          == ("unknown", "run"), "a shallow clone answers only what it holds")

    def pushed(branch, **files):
        """<branch> of specs, on origin alone, holding what main does and <files> of the unit's."""
        _git(tmp, t.specs, "checkout", "-qb", branch)
        for name, text in files.items():
            _write(os.path.join(t.specs, UNIT, name + ".md"), text)
        _git(tmp, t.specs, "add", "-A")
        _git(tmp, t.specs, "commit", "-qm", "records")
        _git(tmp, t.specs, "push", "-q", "origin", branch)
        _git(tmp, t.specs, "checkout", "-q", "main")

    # A clone that holds main's files and no other branch's.
    nxt(None, _scanned(impl))
    pushed("conformance/PRD-12-3-x", _conformance=_at(impl))
    _git(tmp, tmp, "clone", "-q", "--filter=blob:none", "git@github.com:acme/specs.git", specs)
    was = _lines(tmp, "ssh.log")
    check((t.said(specs=specs), _lines(tmp, "ssh.log") == was) == (("unknown", "run"), True),
          "a record a partial clone lacks leaves its answer unknown, and is not fetched")
    pushed("ready/PRD-12-3-x", implementation=_built_at(impl) + _built_at(t.review, day="2026-12-12"))
    _git(tmp, specs, "fetch", "-q")
    check(t.said(specs=specs) == ("unknown", "unknown"), "and so does an implementation.md, both")


def group_to_merge(tmp):
    """One Epic's code through whole runs, with no key typed: its pull request open, merged and cleaned up, and a later run."""
    t, dev = _Next(tmp), "\nContext: staying Dev \u2192 /compact"
    _git(tmp, t.api, "push", "-q", "origin", FEAT)
    t.on(FEAT)
    files = {PRD + "/prd.md": "---\nkind: prd\nkey: PRD-12\n---\n", UNIT + "/epic.md": "---\nkind: epic\nkey: PRD-12-3\n---\n",
             UNIT + "/implementation.md": _built_at(t.impl, at="2026-12-20T09:00:00Z")}

    def pointer(name, key, last, at, ahead, read="none", notes="none"):
        files[RESUME + name] = "# Resume \u2014 PRD-12 / %s (dev)\n\n- **Last completed:** %s %s \u2014 command complete (%s)\n- **Next " \
            "step:** %s\n- **Carry-forward decisions:** %s\n- **Read:** %s\n" % (key, last, key, at, ahead, notes, read)

    def record(**kw):
        _op().write(_rec(**dict(dict(repo_path=t.api, branch=FEAT, pr=97, url=URL % ("api", 97), key="PRD-12-3", head=t.review,
                                     at="2026-12-20T09:50:00Z"), **kw)))

    def run(*prs, settled=True, **say):
        """The blocks of a run's report, its first two aside; not <settled>, as check's plan gives it, which settle leaves as it
        is where nothing has merged."""
        t.put(files)
        _gh_says(tmp, *prs, **say)
        plan = _json(tmp, "check", SPECS_PATH=t.specs)["plan"]
        got = _json(tmp, "settle", "--plan", plan)["report"] if settled else _ar().report(_load_plan(plan))
        os.unlink(plan)
        return "\n".join(got).split("\n\n")[2:]

    record()
    pointer("1.md", "PRD-12-3", "/dev-workflows:implement", "2026-12-20T10:00:00Z", "/dev-workflows:conformance PRD-12-3 (Dev)")
    said, opened = "/dev-workflows:conformance PRD-12-3 (Dev), before you merge #97", _pr(97, FEAT, "OPEN")
    scan = "/security-workflows:scan PRD-12-3 (Dev), from ~/api, before you merge #97"
    where = "Open resume pointers in %s/dev-workflows:\n  resume/" % PRD
    _same(run(opened), ["Run /workflows-core:after-merge again once #97 has merged.", "Not run on PRD-12-3's latest recorded work:\n  " + said
                        + "\n  " + scan, where + "1.md \u2014 PRD-12 / PRD-12-3 (dev), 2026-12-20: next step: "
                        "/dev-workflows:conformance PRD-12-3 (Dev)", "Next: " + said + dev], "a check that has not run comes before the merge")
    _same(run(fail=True, settled=False)[-1], "Next: " + said + ", if it is still open" + dev, "as it does where nobody could say that it is open")
    files[UNIT + "/_conformance.md"] = _at(t.review)
    _same(run(opened, settled=False)[-1], "Next: " + scan + " (without the security-workflows plugin, pass over it)" + dev, "then the "
          "scan")
    files[UNIT + "/_security.md"] = _scanned(t.review)
    _same(run(opened, settled=False)[-1], "Next: merge #97, then run /workflows-core:after-merge again", "and then the merge")
    pointer("2.md", "PRD-12-3", "/security-workflows:scan", "2026-12-20T11:00:00Z", "/dev-workflows:fix PRD-12-3 (Dev), from api", "1.md")
    _same(run(opened, settled=False)[-1], "Next: /dev-workflows:fix PRD-12-3 (Dev), from api \u2014 from the resume pointer of 2026-12-20" + dev,
          "but not before a fix that its scan queued")

    pointer("2b.md", "PRD-12-4", "/product-workflows:specify", "2026-12-20T11:20:00Z", "/dev-workflows:design PRD-12-4", "2.md",
            "/dev-workflows:fix PRD-12-3 (Dev), from api (waiting since 2026-12-20T11:00:00Z)")
    _same(run(opened, settled=False)[-1], "Next: /dev-workflows:fix PRD-12-3 (Dev), which resume/2b.md above still asks for, before you "
          "merge #97" + dev, "also where a run on the Epic beside it took that pointer over")
    del files[RESUME + "2b.md"]

    # Merged. Its own pointer sent to the Epic beside it, where that command has run since, its record gone with its merge.
    _git(tmp, t.api, "push", "-q", "origin", "main")
    pointer("3.md", "PRD-12-3", "/dev-workflows:conformance", "2026-12-20T12:00:00Z", "/product-workflows:specify PRD-12-4", "2.md")
    merged = _pr(97, FEAT, headRefOid=t.review)
    pointer("4.md", "PRD-12-4", "/product-workflows:specify", "2026-12-20T11:30:00Z", "/dev-workflows:design PRD-12-4")
    pointer("5.md", "PRD-12-4", "/dev-workflows:design", "2026-12-20T11:40:00Z", "/dev-workflows:implement PRD-12-4", "4.md")
    _same(run(merged)[-1], "Next: /product-workflows:specify PRD-12-4 \u2014 from the resume pointer of 2026-12-20\nContext: handing to "
          "the PE \u2192 /clear", "a step that was run before the pointer that names it stands")
    record()
    t.on("feat/again", "-b")
    pointer("4.md", "PRD-12-4", "/product-workflows:specify", "2026-12-20T13:00:00Z", "/dev-workflows:design PRD-12-4")
    pointer("5.md", "PRD-12-4", "/dev-workflows:design", "2026-12-20T14:00:00Z", "/dev-workflows:implement PRD-12-4", "4.md")
    got = run(merged)
    _same((got[-1], "3.md \u2014 PRD-12 / PRD-12-3 (dev), 2026-12-20: its next step has run since: /product-workflows:specify PRD-12-4"
           in got[-2]), ("Next: the resume pointers above say where the work stands", True), "one that has run since is not named "
          "again, though only a pointer that another has superseded says so")

    record(repo_path=t.specs, slug="acme/specs", kind="specs", command="/dev-workflows:conformance", pr=98, url=URL % ("specs", 98),
           branch="conformance/PRD-12-3-x", head=_out(tmp, t.specs, "rev-parse", "HEAD"))
    _same(run(_pr(98, "conformance/PRD-12-3-x", repo="specs"))[0], "The code of PRD-12-3 is in api: no pull request of it is recorded "
          "here, as after a clean-up, so its checks, conformance and the security scan, were not looked at. Where a merged branch of it "
          "still stands in that repository's checkout, run /workflows-core:after-merge PRD-12-3 there.", "a run after the clean-up "
          "sends nobody to a checkout where nothing stands")


def _same(got, want, name):
    """A check that shows what it got where that is not <want>."""
    check(got == want, name if got == want else "%s: %r" % (name, got))


def _worded_item(state="merged", **kw):
    """An item as check gives one: pull request 97 of acme/api's feat/x, for the Epic PRD-12-3."""
    home = os.path.expanduser("~")
    item = dict(_rec(repo_path=home + "/api", branch="feat/x", pr=97, url=URL % ("api", 97), key="PRD-12-3"),
                path=home + "/r/97.json", state=state, evidence="host", host_answer="answered", merged_head=None, later=0,
                merged_into="main" if state == "merged" else None, merge_commit=None, merged_at=None, on_origin=True, draft=False,
                default="main", default_ref="origin/main", above=False, offline=False, loose=False,
                dropped=False, replaced=False, folder=PRD, unit_folder=UNIT)
    item.update({"gitlab": kw.get("host_answer") == "gitlab"}, **kw)
    if not item["pr"] and "url" not in kw:
        item["url"] = None
    return item


def _worded_plan(*items, repo=None, branch=None, ran=None, **kw):
    """check's plan of <items>; with <repo> or <branch>, settled: what they say differs from a clean one; with <ran>, the two
    checks' answers for each code item."""
    folders = {PRD: {"failed": None, "pointers": [], "ran": {}, "built": True, "key": "PRD-12"}}
    plan = json.loads(json.dumps(dict(EMPTY, key="PRD-12-3", recorded=True, items=items, specs={
        "path": "/specs", "why": None, "default": "main", "ref": "origin/main"})))
    plan["looked"]["folders"] = folders
    plan["looked"]["checks"] = {"%s %s" % (i["key"], i["slug"]): dict(zip(("conformance", "scan"), ran))
                                for i in items if ran and i["kind"] == "code"}
    if repo is not None or branch is not None:
        plan["settled"] = {"repos": [], "skipped": []}
        for path in dict.fromkeys(i["repo_path"] for i in items if i["state"] in ("merged", "closed")):
            plan["settled"]["repos"].append(dict({
                "repo_path": path, "kind": "code", "switched": True, "stayed": None, "stopped": False, "way": None,
                "default_at": None, "pulled": True, "pull_error": None, "notes": [],
                "branches": [
                    dict({"branch": i["branch"], "deleted": i["state"] == "merged", "kept": None, "ahead": 0,
                          "look": None, "record": "removed", "session": False, "at": None, "replaced": False, "refused": False, "first": None,
                          "held": None, "elsewhere": False},
                         **(branch or {}))
                    for i in items if i["repo_path"] == path]}, **(repo or {})))
    plan.update(kw)
    return plan


def group_report_items(tmp):
    """after_merge_report.py: the words for a repository and for each state of an item, exactly."""
    report, home = _ar().report, os.path.expanduser("~")

    def said(plan):
        """The block of the repositories."""
        text = "\n".join(report(plan)).split("\n\n")
        return text[1].split("\n")

    def one(want, item, name, repo=None, header="code  ~/api \u2014 on main, up to date", **branch):
        settled = item["state"] in ("merged", "closed")
        _same(said(_worded_plan(item, **(dict(repo=repo or {}, branch=branch) if settled else {}))),
              [header if item["state"] == "merged" else "code  ~/api", "  " + want], name)

    i = _worded_item
    by_hand, kept = dict(pr=None, evidence="git"), dict(deleted=False, kept="x")
    one("#97  merged \u2014 deleted feat/x", i(), "merged and deleted")
    one("#97  merged \u2014 feat/x is gone here already", i(), "merged, its branch gone", deleted=False)
    one("#97  merged into develop, and its work is on main \u2014 deleted feat/x", i(merged_into="develop"),
        "merged into another branch whose work the default has")
    one("#97  merged \u2014 kept feat/x: 2 later commits on it, not merged \u2014 push it and open a pull request for them "
        "(not named again)", i(), "later commits are told once", ahead=2, **kept)
    one("#97  merged \u2014 kept feat/x: 1 later commit on it, session files only \u2014 push it and open a pull request to "
        "keep them (not named again)", i(), "and called session files where that is all they are", ahead=1, session=True,
        **kept)
    read = ". Look at %s: git -C ~/api log -p --cc origin/main..feat/x%s \u2014 and if you need none of %s, delete feat/x here " \
        "yourself"
    late, other = " --not " + "a" * 12, "its pull request got other commits before it merged"
    host, lab = i(merged_head="a" * 40), i(evidence="git", host_answer="gitlab")
    for want, item, name, kw in (
            ("1 later commit on it, which changes nothing that main lacks" + read % ("it", late, "it"), host, "a commit of no "
             "work: what it is, how to read it, and no command that deletes it", dict(look=[1, 0])),
            ("2 later commits on it, which together change nothing that main lacks. No other branch or tag holds them" + read % (
                "them", late, "them") + " (not named again)", host, "two, which nothing else holds, an idea taken back, say",
             dict(look=[2, 2], record="removed")),
            ("3 later commits on it, which together change nothing that main lacks. No other branch or tag holds 1 of them"
             + read % ("them", late, "them"), host, "or one of them", dict(look=[3, 1])),
            (other + ", and 2 commits here are not on main by name" + read % ("them", "", "them"), host, "commits that a reviewer "
             "replaced", dict(look=[2, 0], replaced=True)),
            (other + ", and 2 commits here are not on main as you pushed them" + read % ("them", "", "them"), host, "which main "
             "lacks as they were pushed: how many", dict(look=[2, 0], ahead=2, replaced=True)),
            (other + ", and 1 commit here is not on main as you pushed it. No other branch or tag holds it" + read % (
                "it", "", "it"), lab, "one of them, on a GitLab", dict(look=[1, 1], ahead=1, replaced=True)),
            ("git shows it merged but would not delete it, and 1 commit here is not on main by name" + read % ("it", "", "it"), lab,
             "a delete git refused, and how many it is about", dict(look=[1, 0]))):
        one("%s \u2014 kept feat/x: %s" % ("!97  merged, as git shows it" if item is lab else "#97  merged", want), item, name,
            **dict(kept, **dict({"record": "kept"}, **kw)))
    held = "it is checked out at %s/b: once it no longer is, run this command again" % home
    now = "#97  merged \u2014 kept feat/x: 1 later commit on it, which changes nothing that main lacks. Look at it: git -C ~/api log " \
        "-p --cc origin/main..feat/x%s \u2014 " % late
    one(now + "it is checked out at ~/b: once it no longer is, run this command again", host, "where it is checked out, what the "
        "next run needs", look=[1, 0], at=home + "/b", held=held, record="kept", **kept)
    one(now + "main has a file at p. Before you leave feat/x, move it, then run this command again", host, "and what git would "
        "take on the way off it", look=[1, 0], at=home + "/api", first=["main has a file at p", "move it"], record="kept", **kept)
    one("#97  merged \u2014 kept feat/x: it is checked out at ~/b", i(), "any other reason as settle gives it", deleted=False,
        kept="it is checked out at %s/b" % home, record="kept")
    one("feat/x  merged, as git shows it: there is no pull request \u2014 deleted", i(**by_hand), "merged by hand")
    one("#97  merged \u2014 not in this clone, nor the commit that was pushed: another clone at this path, as another container's, may "
        "have it", i(), "a record that another clone may need", deleted=False, elsewhere=True, record="kept")
    one("feat/x  merged, as git shows it: there is no pull request \u2014 kept it: 1 later commit on it, not merged \u2014 "
        "push it and open a pull request for it", i(later=1, **by_hand), "with a commit since", ahead=2, record="kept", **kept)
    one("feat/x  merged, as git shows it: there is no pull request \u2014 gone here already; 1 later commit on it, on "
        "origin, not merged: open a pull request for it (not named again)", i(later=1, **by_hand), "which is on origin "
        "alone", deleted=False)
    one("#97  merged, as git shows it, on refs as last fetched \u2014 deleted feat/x", i(
        evidence="git", host_answer="no-answer", offline=True), "merged, on git's word and old refs")
    one("#97  OPEN \u2014 " + URL % ("api", 97), i("open"), "open")
    one("#97  OPEN, a draft \u2014 " + URL % ("api", 97), i("open", draft=True), "open, and held back")
    shut = "#97  closed without merging \u2014 %s%%s. If its work is still wanted, reopen it or open a new one, and once that " \
        "has merged delete feat/x here yourself; if not, delete feat/x here and on origin" % (URL % ("api", 97))
    left = "feat/x  stands neither here nor on origin, and has no pull request: nothing is left to check"
    one(shut % " (not named again)", i("closed"), "closed")
    one(left + " (not named again)", i("closed", pr=None), "given up")
    one(shut % "", i("closed"), "closed, its record left", record="kept")
    for want, item in ((shut % "", i("closed")), (left, i("closed", pr=None))):
        check(said(_worded_plan(item))[1] == "  " + want, "and before a clean-up, which is what removes it: " + want[:30])
    # V13
    one("#97  closed without merging, and whether another pull request replaced it could not be told \u2014 " + URL % ("api", 97),
        i("none", host_answer="no-answer"), "closed, and the second question had no answer")
    one("#97  merged into develop, but its work is not on main yet \u2014 " + URL % ("api", 97),
        i("merged-elsewhere", merged_into="develop"), "merged into another branch")
    one("#97  merged into develop; whether its work is on main by now is not known, since origin did not answer \u2014 "
        + URL % ("api", 97), i("merged-elsewhere", merged_into="develop", offline=True), "the same, offline")
    one("feat/x  no pull request, and no commit that main lacks: git cannot tell whether its work was merged or given up. "
        "Delete it here and on origin, which loses no commit", i("none", pr=None), "nothing to merge, nothing to see")
    one("feat/x  no pull request \u2014 open one and merge it, or delete the branch here and on origin where its work is not "
        "wanted", i("none", pr=None, later=3), "no pull request")
    for answer in ("no-answer", "capped", "malformed", "cut"):
        one("#97  git does not show it merged \u2014 look at " + URL % ("api", 97), i("none", host_answer=answer,
            evidence="git"), "no merge shown, with the link: " + answer)
    one("feat/x  git does not show it merged, on refs as last fetched", i("none", pr=None, host_answer="no-answer",
        evidence="git", offline=True), "and with none")
    one("#97  its pull request goes into a branch whose name this command does not handle \u2014 look at " + URL % ("api", 97),
        i("none", host_answer="unsafe-base", evidence="git"), "a base no command may name")
    lab = dict(evidence="git", host_answer="gitlab")
    one("!97  merged, as git shows it \u2014 deleted feat/x", i(**lab), "merged on a GitLab")
    one("!97  git does not show its work on main \u2014 look at %s: merge it; or, where it merged with all your commits, or "
        "was closed and you no longer need them, delete feat/x here and on origin" % (URL % ("api", 97)), i("none", **lab),
        "not on main there: the link, and each case that git cannot tell from the others, a delete where it is safe alone")
    one("!97  git does not show its work on main, on refs as last fetched \u2014 look at %s: merge it; or, where it merged with "
        "all your commits, or was closed and you no longer need them, delete feat/x here and on origin" % (URL % ("api", 97)),
        i("none", offline=True, **lab),
        "with what its refs are worth")
    one("feat/x  git does not show its work on main, and shows no merge request for it \u2014 open one and merge it; or, where "
        "it merged with all your commits, or you no longer need them, delete the branch here and on origin", i("none", pr=None, **lab),
        "with no request to show")
    one("feat/x  git does not show its work on main, on refs as last fetched", i("none", pr=None, offline=True, **lab),
        "and where origin did not say")
    adr = said(_worded_plan(i("closed", kind="architecture", command="/product-workflows:promote-decisions"), branch={}))[1]
    check(adr.endswith("delete feat/x here and on origin; then, once its kb/ pull request has merged, run "
                       "/product-workflows:promote-decisions --outcomes, which unmarks its team records"),
          "a closed ADR pull request says how its records are unmarked")
    got = said(_worded_plan(i("open", key="PRD-12", above=True)))[1]
    check(got == "  #97  OPEN \u2014 %s \u2014 for PRD-12, above PRD-12-3" % (URL % ("api", 97)), "one of a folder above says so")

    def header(want, name, more=(), **repo):
        got = said(_worded_plan(i(), repo=repo, branch=dict(deleted=False, kept="x", record="kept") if repo.get("stopped") else {}))
        _same([got[0]] + got[2:], ["code  ~/api \u2014 " + want, *more], name)
        return got[1]

    header("on main, not brought up to date: main has diverged from origin's", "a default that was not pulled", pulled=False,
           pull_error="main has diverged from origin's")
    header("left on feat/other, which is not a merged branch", "a checkout left where it stands", pulled=None,
           stayed="left on feat/other, which is not a merged branch")
    for why, way in (("uncommitted changes on feat/x: a.txt", "put them aside, or commit them on another branch"),
                     ("a git operation is in progress there (MERGE_HEAD)", "finish it or abort it"),
                     ("another git command holds .git/index.lock", "wait until it has finished"),
                     ("another run of this session is still open there: /design, started now",
                      "let it finish, or, where it is over, run this in a new session"),
                     ("git refused the switch to main: error: x", "put right what that names")):
        line = header("nothing cleaned up: %s; %s" % (why, way), "stopped, with its own way on: " + why, stayed=why, way=way,
                      stopped=True, pulled=None)
        check(line == "  #97  merged", "and the item says no more: " + why)
    header("nothing cleaned up: main is checked out in another worktree, ~/api-main; take main off ~/api-main",
           "main in another worktree", stayed="main is checked out in another worktree, %s/api-main" % home, stopped=True,
           way="take main off ~/api-main", default_at=home + "/api-main")
    header("on main, up to date", "a note stands under its repository", ["  the local main was created all the same"],
           notes=["the local main was created all the same"])
    two = said(_worded_plan(i(), i(branch="feat/y", pr=98), i("open", repo_path=home + "/web", slug="acme/web"), repo={}))
    check(two == ["code  ~/api \u2014 on main, up to date", "  #97  merged \u2014 deleted feat/x",
                  "  #98  merged \u2014 deleted feat/y", "code  ~/web", "  #97  OPEN \u2014 " + URL % ("api", 97)],
          "a repository is said once, with its items under it")
    check(said(_worded_plan(i()))[1] == "  #97  merged", "before the clean-up nothing is said of it")
    for line, off in (
            ("run git -C ~/a status, which tells", 0), ("(git -C ~/a status lists them)", 0), ("git status -u lists them", 0),
            ("Look at it: git -C ~/'a b' log -p --cc origin/main..feat/x --not %s \u2014 and" % ("a" * 12), 0),
            ("git can remove what is yours, and git shows it", 0), ("git -C ~/a branch -D feat/x", 1), ("git branch -d x", 1),
            ("run git -C ~/a worktree repair, then", 0), ("run git -C ~/a worktree repair ~/b", 1), ("rm -rf ~/a", 1),
            ("run mv ~/a ~/b", 1), ("glab mr close 1", 1), ("git rev-parse --verify x: fatal: bad", 0),
            ("git would not delete it. Run git -C ~/a branch -D feat/x: error: no", 1),
            ("save what you need of it, the files git ignores there too, and n/, of which git shows nothing, then run git -C ~/a "
             "submodule deinit -- p, then", 0),
            ("save what you need of it, the files git ignores there too, and run git -C ~/a stash drop, then run git -C ~/a "
             "submodule deinit -- p", 2),
            ("git -C ~/a switch main && git -C ~/a branch -D x", 2), ("git -C ~/a worktree remove ~/b", 1), ("git stash pop", 1),
            ("git -c a=b restore -- x", 1), ("git -C ~/a worktree prune", 1), ("git -C ~/a worktree unlock ~/b", 1),
            ("git -C ~/a submodule deinit -- p", 1),
            ("run git -C ~/a switch --detach, which takes it", 0), ("run git -C ~/a switch --detach x", 1),
            ("run git -C ~/a switch --detach -f, which", 1),
            ("run git --git-dir ~/a/.git/worktrees/b update-ref --no-deref HEAD HEAD, which takes x", 0),
            ("run git -C ~/a/.git/worktrees/b update-ref --no-deref HEAD HEAD, which takes x", 1),
            ("run git --git-dir ~/a update-ref --no-deref HEAD main, which takes x", 1), ("git --git-dir ~/a branch -D x", 1),
            ("git --git-dir=~/a branch -D x", 1), ("git -C ~/a update-ref -d HEAD", 1), ("git -C ~/a log -p origin/main..x", 1), ("gh pr close 1", 1)):
        check(len(_off_list(line)) == off, "the check of the commands finds %d there: %s" % (off, line))
    check(_ar().word(home + "/it's") == "~/'it'\"'\"'s'" and _ar().word("/x y") == "'/x y'", "a path is one shell word")


def group_report_rest(tmp):
    """after_merge_report.py: the title, what is left, the questions and the next step, exactly."""
    report, home, i = _ar().report, os.path.expanduser("~"), _worded_item

    def blocks(plan, *args):
        return "\n".join(report(plan, *args)).split("\n\n")

    def has(plan, want, name):
        got = blocks(plan)
        _same(want if want in got else got, want, name)

    check(blocks(dict(EMPTY)) == [
        "After merge \u2014 every unit",
        "No pull request is recorded on this machine, and no merged branch was found: nothing to clean up.",
        "Next: nothing newly merged was found, so no next step is named"], "nothing recorded at all")
    has(dict(EMPTY, key="PRD-12"), "No pull request is recorded on this machine for PRD-12, and no merged branch was found: "
        "nothing to clean up.", "nothing recorded for a key")
    gone = {"path": home + "/r/1.json", "reason": "x", "gone": True, "branch": "feat/x", "repo_path": home + "/old"}
    odd = {"path": home + "/r/2.json", "reason": "key is not a unit's key"}
    alone = dict(EMPTY, recorded=True, skipped=[gone, dict(gone, branch="feat/y"), odd], elsewhere=[
        {"specs": "github.com/acme/theirs", "records": [{"branch": "a", "path": "b"}, {"branch": "c", "path": "d"}]}])
    check(blocks(alone)[1:3] == [
        "No recorded pull request could be checked, and no merged branch was found: nothing to clean up.",
        "Not here, so not checked: most often another container's, which cleans up its own. Where a clone is gone for good, "
        "delete the record:\n  feat/x in ~/old \u2014 ~/r/1.json\n  feat/y in ~/old \u2014 ~/r/1.json\n"
        "Skipped: key is not a unit's key (~/r/2.json)\nLeft for another project, github.com/acme/theirs: 2 recorded "
        "branches \u2014 run /workflows-core:after-merge where $SPECS_PATH is its specs repository."],
          "what was left alone, one line for each project")
    check("\u2014 run /workflows-core:after-merge PRD-12 where $SPECS_PATH is its" in blocks(dict(alone, key="PRD-12"))[2],
          "by the key that was typed, since those records are its")
    check(blocks(_worded_plan(i(), fallback=True, key=None))[0] == "After merge \u2014 merged branches found without a "
          "record", "the title says where the items come from")
    check(blocks(_worded_plan(i(), fallback=True))[0] == "After merge \u2014 PRD-12-3, merged branches found without a record",
          "with a key too")

    again = "Run /workflows-core:after-merge PRD-12-3 again once "
    done, away = {"repo": {}}, dict(repo_path=home + "/web")
    has(_worded_plan(i(), i("open", **away), **done), again + "#97 has merged.", "what is open is waited for")
    has(_worded_plan(i(), i("open", **away), i("open", pr=98, **away), **done), again + "#97 and #98 have merged.", "each of it")
    has(_worded_plan(i(), i("none", pr=None, **away), **done), again + "what stands above is settled.", "and anything else")
    has(_worded_plan(i(), i("open", **away), key=None, **done), "Run /workflows-core:after-merge again once #97 has merged.",
        "with no key where none was typed")

    # A clean-up that was stopped everywhere: the way on, and nothing that the run after it says.
    def held(*items, **repo):
        got = _worded_plan(*items, repo=dict({"stopped": True, "pulled": None}, **repo),
                           branch={"kept": "z", "deleted": False, "record": "kept"})
        got["looked"].update(repos={"PRD-12-3": ["web"]}, checks={"PRD-12-3 acme/api": {"conformance": "not-run",
                                                                                      "scan": "not-run"}})
        got["looked"]["folders"][PRD]["pointers"] = [dict(_rp().about(_pointer(), set()), name="resume/1.md")]
        return got

    dirty = dict(stayed="uncommitted changes on feat/x: a.txt", way="put them aside, or commit them on another branch")
    for kw, want in (
            (dirty, "put the uncommitted changes in ~/api aside, or commit them on another branch"),
            (dict(stayed="a", way="finish it or abort it"), "finish or abort the git operation in progress in ~/api"),
            (dict(stayed="a", way="wait until it has finished"), "wait until the other git command in ~/api has finished"),
            (dict(stayed="a", way="let it finish, or, where it is over, run this in a new session"),
             "let the other run in ~/api finish, or, where it is over, start a new session"),
            (dict(stayed="a", way="put right what that names"), "put right what the line on ~/api names"),
            (dict(stayed="a", way="take main off ~/m", default_at=home + "/m"), "take main off ~/m"),
            (dict(stayed="a", way="if you moved it, run git -C ~/api worktree repair <where it is now>"),
             "put right what the line on ~/api names")):
        p = held(i(), i("open", pr=98, **away), **kw)
        _same((blocks(p)[1:], _ar().next_step(p)), ([
            "code  ~/api \u2014 nothing cleaned up: %s; %s\n  #97  merged\ncode  ~/web\n  #98  OPEN \u2014 %s" % (
                kw["stayed"], kw["way"], URL % ("api", 97)),
            "Next: %s, then run /workflows-core:after-merge PRD-12-3 again" % want], None),
            "nothing was cleaned up: what unblocks it, in words of its own: " + kw["way"])
    p["cleanup"] = {"failed": None, "due": {PRD: 22}, "pending": None, "host_answer": "answered", "opened": None}
    check((_ar().asked(p), [b for b in blocks(p) if "superseded" in b]) == ([], []), "nor is it asked about anything else")
    tell = "run git -C ~/api status, which tells whether big.bin has changed, and put it aside, or commit it on another branch, " \
        "where it has"
    _same(blocks(held(i(), stayed="x", way=tell))[-1], "Next: %s, then run /workflows-core:after-merge PRD-12-3 again" % tell,
          "a way that is a command already stands as it is")
    p = held(i(), **dirty)
    p["looked"]["folders"][PRD]["pointers"] = []
    check(_ar().next_step(p) is None and _ar().next_step(dict(p, settled=None)), "and the routing graph is not read for it")
    p = held(i(), i(pr=98, **away), **dirty)
    check(blocks(p)[-1].startswith("Next: put the uncommitted changes in ~/api aside"), "the first of two")
    p["settled"]["repos"][1].update(stopped=False, stayed=None, way=None, pulled=True)
    got = blocks(p)
    check(again + "what stands above is settled." in got and any(b.startswith("Open resume") for b in got)
          and "put the unc" not in got[-1], "one of two cleaned up: checks, pointers and the next step stand")
    ran = dict(ran=("run", "run"))
    ready = "settle what holds #97 back, mark it ready and merge it"
    for state, kw, want in (("open", {}, "merge #97"), ("open", {"draft": True}, ready),
                            ("none", {"pr": None}, "delete feat/x here and on origin"),
                            ("none", {"pr": None, "later": 1}, "open a pull request for feat/x and merge it"),
                            ("none", {"host_answer": "capped"}, "look at #97"),
                            ("merged-elsewhere", {"merged_into": "develop"}, "bring develop into main")):
        got = blocks(_worded_plan(i(state, **kw), **ran))
        check((got[-1], any(b.startswith(again) for b in got)) == (
            "Next: %s, then run /workflows-core:after-merge PRD-12-3 again" % want, False), "with nothing merged that is Next: "
              + want)
    _same(blocks(_worded_plan(i("open", kind="docs", draft=True), i("open", kind="specs", pr=5)))[-1], "Next: merge #5, then run "
          "/workflows-core:after-merge PRD-12-3 again", "a draft is not among those to merge")
    has(_worded_plan(i(), i("open", draft=True, **away), **done), again + "#97 has merged.", "but it is waited for")
    has(_worded_plan(i(host_answer="no-answer", evidence="git"), i("none", host_answer="no-answer"), **done),
        "The hosting service did not answer, so git alone was asked. Where gh serves it: gh auth status", "said once")
    has(_worded_plan(i(), i("none", host_answer="no-answer", lacks="origin/main...feat/x"), **done),
        "~/api is a partial clone, and this run fetched none of the files it lacks, so git could not tell whether the work of "
        "feat/x is on main. Run this, then the command again:\n  git -C ~/api log -p --output=/dev/null origin/main...feat/x",
        "what a partial clone could not compare, and the command that brings it")
    has(_worded_plan(i(), i("none", pr=None, evidence="git", host_answer="cut"), **done), "There are 100 or more pull requests "
        "from branches of that name, forks' among them, and the newest 100 do not settle it, so git alone was asked.", "and "
        "why, where a list was too long")
    lab = dict(evidence="git", host_answer="gitlab")
    has(_worded_plan(i(**lab), i("none", **lab), **done), "GitLab gave no answer that settles it, so git alone was asked: it shows what has "
        "reached the default branch, not whether a merge request is open or closed. GitLab answers through glab, its own client, "
        "logged in there: glab auth status", "what a GitLab's lines rest on, once")
    said = []
    for token in (None, "OAUTH_TOKEN"):
        os.environ.update({token: "x"} if token else {})
        said += ["set GITLAB_HOST beside it." in "\n".join(_ar().report(_worded_plan(one, **done))) for one in (i(**lab), i())]
        os.environ.pop(token or "", None)
    _same(said, [False, False, True, False], "and that a token of the environment is for one server, where there is one")
    _same(blocks(_worded_plan(i("none", **lab), **ran))[-1], "Next: merge !97; or, where it merged with all your commits, or was closed "
          "and you no longer need them, delete feat/x here and on origin, then run /workflows-core:after-merge PRD-12-3 again", "with nothing merged there, Next "
          "goes no further than git")
    _same(blocks(_worded_plan(i("closed", **lab)))[-1], "Next: cannot be told for PRD-12-3: nothing shows that feat/x was "
          "merged", "nor where the branch is gone everywhere")
    got = blocks(_worded_plan(i("none", host_answer="no-answer"), **ran))
    check(got[-1] == "Next: look at #97, then run /workflows-core:after-merge PRD-12-3 again" and not any(
        b.startswith(("The hosting", "To stop")) for b in got), "a second question with no answer: git was not asked in its "
          "place, and a later run asks again")
    has(_worded_plan(i(), i("none", pr=None, branch="feat/y", **away), i(branch="feat/z", pr=98), **done),
        "To stop hearing of one, delete its record:\n  feat/y \u2014 ~/r/97.json", "the way out, for what no run may finish")
    kept, stop = {"kept": "z", "deleted": False, "record": "kept"}, "To stop hearing of one, delete its record:"
    for name, repo, said in (("a delete that is the user's", {}, {"look": [1, 1]}), ("a branch a worktree has", {}, {"at": "/b"}),
                             ("one where nothing was cleaned up", {"stopped": True, "stayed": "x", "way": "y"}, {})):
        check(not any(b.startswith(stop) for b in blocks(_worded_plan(i(merged_head=OID), repo=repo, branch=dict(
            kept, **said)))), "not " + name +
              ": a later run finishes that")
    has(_worded_plan(i(), repo={}, branch=kept), stop + "\n  feat/x \u2014 ~/r/97.json", "but any other branch that git keeps")

    # What could not be looked at, and the question about it.
    looked = lambda **kw: dict(EMPTY["looked"], folders={PRD: {"failed": None, "pointers": [], "ran": {}, "built": False, "key": None}}, **kw)
    unset = {"path": None, "why": "$SPECS_PATH is not set", "default": None, "ref": None}
    nowhere = dict(folder=None, unit_folder=None)
    blind = _worded_plan(i(**nowhere), specs=unset, looked=EMPTY["looked"])
    asked = _ar().asked(blind)
    check([(q["ask"], q["text"]) for q in asked] == [("unseen", "Not looked at, and a clean-up can remove the record and the "
          "branch by which a later run would find it:\n  PRD-12-3 (feat/x): missed checks in api and resume pointers \u2014 "
          "$SPECS_PATH is not set")] and asked[0]["stop"][-1] == "Next: set $SPECS_PATH to the top level of "
          "your clone of github.com/acme/specs, then run /workflows-core:after-merge PRD-12-3 again \u2014 nothing was changed"
          and "  #97  merged" in asked[0]["stop"], "no specs repository: stop, and the way on")
    got = blocks(dict(blind, settled=_worded_plan(i(), repo={})["settled"]))
    check(got[2:] == ["PRD-12-3: missed checks in api and resume pointers not looked at \u2014 $SPECS_PATH is not set",
                      "Next: cannot be told: $SPECS_PATH is not set"], "cleaned up anyway: said once, and no advice that fails")
    own = _ar().asked(_worded_plan(i(specs=home + "/notes", **nowhere), specs=unset, looked=EMPTY["looked"]))
    _same(own[0]["stop"][-1], "Next: set $SPECS_PATH to ~/notes, then run /workflows-core:after-merge PRD-12-3 again \u2014 "
          "nothing was changed", "one with no host is named by its path")
    asked = _ar().asked(_worded_plan(i(specs=None, **nowhere)))
    check((asked[0]["ask"], asked[0]["text"].split("\n")[1:]) == ("unseen-for-good", [
        "  PRD-12-3 (feat/x): missed checks in api and resume pointers \u2014 its record does not say which specs repository "
        "PRD-12-3 is in, and no later run can tell", "Stopping would not help: no later run can tell either."]),
          "a record that can never say: the question recommends going on")
    asked = _ar().asked(_worded_plan(i(**nowhere)))
    check(asked[0]["ask"] == "unseen" and asked[0]["text"].endswith("no one folder on the specs repository's default branch "
                                                                    "carries PRD-12-3"), "a folder nobody can place")
    failed = looked(failed={"PRD-12-3 acme/api": "git failed"})
    check(_ar().asked(_worded_plan(i(), looked=failed))[0]["text"].endswith(
        "PRD-12-3 (feat/x): missed checks in api \u2014 git failed"), "a look that failed")
    check(_ar().asked(_worded_plan(i(), looked=looked(checks={"PRD-12-3 acme/api": {"conformance": "run", "scan": "run"}}))) == []
          and _ar().asked(_worded_plan(i(key=None, kind="docs", **nowhere))) == [], "nothing blind, nothing asked")
    found = _worded_plan(i(kind="specs", pr=27, branch="design/a", command=None), i(
        kind="specs", pr=None, evidence="git", branch="spec/b", command=None), i(kind="docs", key=None, command=None, **away),
        fallback=True, key=None)
    none = dict(found, recorded=False)
    check([_ar().asked(p)[0]["text"].split(" These")[0] for p in (none, dict(none, key="PRD-12"))] == [
        "No pull request is recorded on this machine.", "No pull request is recorded on this machine for PRD-12."],
          "the question says so where nothing is recorded")
    check(_ar().asked(found)[0]["text"] == "No recorded pull request could be checked. These branches have merged, and nothing "
          "proves that a workflow command made them:\n  ~/api: #27 design/a, spec/b\n  ~/web: #97 feat/x\nCleaning up brings "
          "each repository to its up-to-date default branch and deletes these branches here."
          and _ar().asked(found)[0]["stop"][-1] == "Next: run /workflows-core:after-merge again to clean these up \u2014 "
          "nothing was changed", "the branches found without a record: numbers, and each repository once")
    above = _worded_plan(i(kind="specs", pr=4, branch="design/a", command=None), i("open", kind="specs", key="PRD-12", pr=5, above=True),
                         fallback=True)
    _same(_ar().asked(above)[0]["text"].split("\n")[:-1], ["No recorded pull request of PRD-12-3 has merged. These branches have "
          "merged, and nothing proves that a workflow command made them:", "  ~/api: #4 design/a"], "an open one of a folder above "
          "is among none of them, though it was checked")
    lab_only = _worded_plan(i(kind="specs", pr=27, branch="design/a", evidence="git", host_answer="gitlab", repo_path=home
                              + "/a\u202epi"), fallback=True, key=None)
    check("\n  ~/a pi: !27 design/a\n" in _ar().asked(lab_only)[0]["text"], "a merge request by its own sign, and no character "
          "that a terminal obeys")
    asked = held(i(command=None), fallback=True)
    asked["settled"] = None
    _same(_ar().asked(dict(asked, fallback=True))[0]["stop"], [
        "After merge \u2014 PRD-12-3, merged branches found without a record", "", "code  ~/api", "  #97  merged", "",
        "Next: run /workflows-core:after-merge PRD-12-3 again to clean these up \u2014 nothing was changed"],
        "a run that stops there names no check, no pointer and no repository of the code")

    # The superseded resume pointers.
    def cleaned(**kw):
        return _worded_plan(i(), repo={}, cleanup=dict({"failed": None, "due": {PRD: 22}, "pending": None,
                                                        "host_answer": "answered", "opened": None}, **kw))

    orders = "PRD-PRD-12-orders"  # a folder is named by its last component
    has(cleaned(), "Resume pointers: 22 superseded ones in %s left for now" % orders, "a clean-up not taken")
    check(_ar().asked(cleaned())[0]["ask"] == "pointers" and "\n  %s: 22\n" % orders in _ar().asked(cleaned())[0]["text"],
          "which is asked about")
    has(cleaned(opened={"url": "U", "error": None, "branch": "b", "folders": [{"folder": PRD, "count": 22}]}),
        "Resume pointers: U deletes 22 superseded ones in %s \u2014 merge it when you like, nothing waits for it" % orders, "taken")
    has(cleaned(opened={"url": None, "error": "no access", "branch": "b", "folders": []}),
        "Resume pointers: not cleaned up: no access (b was pushed)", "failed")
    has(cleaned(pending="U"), "Resume pointers: a cleanup pull request is open already \u2014 U", "open already")
    has(cleaned(host_answer="gitlab"), "Resume pointers: 22 superseded ones in %s left for now" % orders, "on a GitLab too")
    check(_ar().asked(cleaned(host_answer="gitlab"))[0]["ask"] == "pointers", "where it is asked about as well")
    has(cleaned(host_answer="gitlab", pending="cleanup/resume-pointers-2026-12-01 (U)"), "Resume pointers: an earlier cleanup "
        "branch stands on origin, cleanup/resume-pointers-2026-12-01 (U): merge it, or delete it there, before another is "
        "offered", "an earlier branch there, whose request git cannot tell to be open")
    has(cleaned(host_answer="capped"), "Resume pointers: 22 superseded ones in %s could be deleted; none is offered, since "
        "whether a cleanup pull request is open already could not be told" % orders, "not known to be open")
    check(not any("Resume pointers" in b for b in blocks(cleaned(due={}))) and _ar().asked(cleaned(due={})) == []
          and _ar().asked(cleaned(pending="U")) == [], "fewer than are worth it: no line and no question")


def group_report_next(tmp):
    """after_merge_report.py: the checks that did not run, the open pointers, and the next step, exactly."""
    home, i, ar = os.path.expanduser("~"), _worded_item, _ar()
    commands = {"/dev-workflows:%s" % n for n in ("implement", "conformance", "design", "fix")} | {
        "/security-workflows:scan", "/workflows-core:after-merge", "/docs-workflows:release-notes"}

    def pointer(title="PRD-12 / PRD-12-3 (dev)", ahead="/dev-workflows:implement PRD-12-4 (Dev)", at="2026-12-20", items="none",
                name="resume/2.md", request=None):
        text = "# Resume \u2014 %s\n\n- **Last completed:** /x \u2014 command complete (%sT10:00:00Z)\n- **Next step:** %s\n" \
            "- **Carry-forward decisions:** %s\n- **Read:** none\n" % (title, at, ahead, items)
        return dict(_rp().about(text, commands), name=name, request=request)

    def plan(*items, pointers=(), said=("run", "run"), repo=None, **kw):
        got = _worded_plan(*items, **dict({"repo": repo or {}, "ran": said}, **kw))
        got["looked"]["folders"][PRD].update(pointers=list(pointers))
        return got

    def end(p, *after):
        """The blocks after the repositories' and the line that says when to run this again."""
        text = "\n".join(ar.report(p)).split("\n\n")
        return [b for b in text[2:] if not b.startswith(("Run /", "To stop", "The hosting"))]

    where = "Open resume pointers in specifications/PRD-PRD-12-orders/dev-workflows:\n"
    above = "Next: the resume pointer above says where the work stands"
    step = "/dev-workflows:implement PRD-12-4 (Dev)"
    _same(end(plan(i(), pointers=[pointer()])), [
        where + "  resume/2.md \u2014 PRD-12 / PRD-12-3 (dev), 2026-12-20: its next step stands below",
        "Next: %s \u2014 from the resume pointer of 2026-12-20\nContext: staying Dev \u2192 /compact" % step],
          "the next step is the unit's own newest open pointer's")
    long, cut = "decide, " * 40, "decide, " * 80  # 320 and 640 characters
    got = end(plan(i(), pointers=[
        pointer(at="2026-12-18", ahead="/dev-workflows:design PRD-12-9", name="resume/1.md"), pointer(
            items="\n  - merge the ARD (PRD-12-3)\n  - a release note now would describe what has not shipped,\n    so hold "
                  "it back\n  - ask the architect"),
        pointer("PRD-12 (pm)", "/docs-workflows:release-notes PRD-12", "2026-12-19", "the refund window", "resume.md"),
        pointer("PRD-12 / PRD-12-4 (dev)", long, "2026-12-21", name="resume/3.md")]))
    _same(got[0], where + "  resume/3.md \u2014 PRD-12 / PRD-12-4 (dev), 2026-12-21: next step: %s\n" % long.rstrip()
          + "  resume/2.md \u2014 PRD-12 / PRD-12-3 (dev), 2026-12-20: its next step stands below; 3 notes: read them "
          "before you act on it\n  resume.md \u2014 PRD-12 (pm), 2026-12-19: next step: /docs-workflows:release-notes PRD-12; "
          "1 note: read it before you act on it\n"
          "  resume/1.md \u2014 PRD-12 / PRD-12-3 (dev), 2026-12-18: next step: /dev-workflows:design PRD-12-9",
          "each open pointer is named, the PRD's too, the newest first, and its items counted and never copied")
    _same(end(plan(i(), pointers=[pointer("PRD-12 (pm)", cut, items="a note")]))[0].partition("next step: ")[2],
          "decide, " * 74 + "decide,\u2026 (the rest is in the file); 1 note: read it before you act on it",
          "a step is whole up to 600 characters, and cut at a word")
    _same(end(plan(i(), pointers=[pointer("PRD-12 (pm)", "x" * 700)]))[0].partition("next step: ")[2],
          "x" * 600 + "\u2026 (the rest is in the file)", "one with no space to cut at too")
    _same(end(plan(i(), pointers=[pointer(ahead="/dev-workflows:implement PRD-12-4, " + cut)]))[-1].split("\n")[0][-66:],
          "decide,\u2026 (the rest is in the file) \u2014 from the resume pointer of 2026-12-20"[-66:], "after Next: too")
    _same(end(plan(i("open", kind="specs", pr=51), i(), pointers=[pointer(ahead="/dev-workflows:design PRD-12-3")]))[-1],
          "Next: merge #51, then /dev-workflows:design PRD-12-3 \u2014 from the resume pointer of 2026-12-20\n"
          "Context: staying Dev \u2192 /compact", "a merge its key waits for is named first")
    _same(end(plan(i("open", kind="specs", pr=51, draft=True), i(), pointers=[pointer(ahead="/dev-workflows:design PRD-12-3")]))[
        -1].split("\n")[0], "Next: settle what holds #51 back, mark it ready and merge it, then /dev-workflows:design PRD-12-3 "
        "\u2014 from the resume pointer of 2026-12-20", "and what has to come before that one, where it is a draft")
    _same(end(plan(i("open", kind="specs", key="PRD-12", pr=50), i(), pointers=[pointer()]))[-1].split("\n")[0],
          "Next: %s \u2014 merge #50 first where it needs what that carries \u2014 from the resume pointer of 2026-12-20" % step,
          "one a key above it waits for, after it")
    since = [i(), i("open", command="/dev-workflows:design", kind="specs", pr=98, at="2026-12-21T10:00:00Z")]
    p = plan(*since, pointers=[pointer(ahead="/dev-workflows:design PRD-12-3")])
    check(ar.next_step(p) is None and "its next step has run since: /dev-workflows:design PRD-12-3" in end(p)[0]
          and end(p)[-1] == above, "a command that has run since is no step, and the open pointers say where the work stands: "
          "its line has the rest of it")
    check(ar.next_step(plan(i(), i("closed", command="/dev-workflows:design", kind="specs", at="2026-12-21T10:00:00Z"),
                            pointers=[pointer(ahead="/dev-workflows:design PRD-12-3")])) is None, "a closed one has not")
    for name, ran, stands in (
            ("the pointer it left says so, where its record is gone", {"design PRD-12-4": "2026-12-20T10:00:01Z"}, False),
            ("one it left before does not", {"design PRD-12-4": "2026-12-20T10:00:00Z"}, True),
            ("nor one of the same day, where the pointer gives no hour", {"design PRD-12-4": "2026-12-20T08:00:00Z"}, None),
            ("nor does another command's, or one on another unit", {"ready PRD-12-4": "2026-12-22T10:00:00Z",
                                                                    "design PRD-12-5": "2026-12-22T10:00:00Z"}, True)):
        p = plan(i(), pointers=[pointer(ahead="/dev-workflows:design PRD-12-4 (Dev)")])
        p["looked"]["folders"][PRD]["ran"] = ran
        if stands is None:
            p["looked"]["folders"][PRD]["pointers"][0]["at"], stands = "2026-12-20T00:00:00Z", True
        _same((end(p)[-1].split("\n")[0], "its next step has run since: /dev-workflows:design PRD-12-4" in end(p)[0]), (
            "Next: /dev-workflows:design PRD-12-4 (Dev) \u2014 from the resume pointer of 2026-12-20" if stands else above, not stands),
            "a command that has run since: " + name)
    _same(end(plan(i(), pointers=[pointer(ahead="`/workflows-core:after-merge` once #97 has merged")]))[-1], above,
          "nor is this command a step")
    for kw in ({}, dict(command=None, kind="specs")):
        theirs = plan(i(**kw), pointers=[pointer("PRD-12 (pm)", "/docs-workflows:release-notes PRD-12")])
        check((end(theirs)[-1], ar.next_step(theirs)) == (above, None), "a unit with no pointer of its own takes no other's "
              "step, and none from the routing graph beside one that is open: %r" % kw)
    _same(end(plan(i(command=None), pointers=[pointer("PRD-12 (pm)"), pointer("PRD-12 (pa)", name="resume.md")]))[-1],
          "Next: the resume pointers above say where the work stands", "two say it, one says it")

    # A line that opens with no command was written before the merge, and may ask for that very merge.
    free, left = "decide the retry limit, then build", "Next: what the resume pointer above still leaves to do"
    _same(end(plan(i(), pointers=[pointer(ahead=free)])), [
        where + "  resume/2.md \u2014 PRD-12 / PRD-12-3 (dev), 2026-12-20: next step: " + free, left],
          "free text stands in the pointer's own line, and Next: sends there")
    asks = "fix the deferred `MAJOR`, merge PR %s, then `/dev-workflows:implement PRD-12-3` (Dev)"
    named = left + "; #97, which it names, has merged"
    for text, want in (("#97 (%s)" % (URL % ("api", 97)), named), ("#97", named), (URL % ("api", 97), named), ("#970", left),
                       ("#97 (%s)" % (URL % ("web", 97)), left), (URL % ("api", 970), left), ("acme/web#97", left)):
        got = end(plan(i(), pointers=[pointer(ahead=asks % text)]))
        _same(got[-1], want, "a merge it asks for and this run found is said to have happened: " + text)
        check(got[0].endswith("next step: " + (asks % text).replace("`", "")), "and its own line has it whole: " + text)
    twice = dict(slug="acme/web", repo_path=home + "/web", url=URL % ("web", 97))
    _same(end(plan(i(), i("open", kind="docs", **twice), pointers=[pointer(ahead=asks % "#97")]))[-1], left,
          "not by a number that two of this run's pull requests have")
    _same(end(plan(i(), i(pr=98, url=URL % ("web", 98), slug="acme/web", repo_path=home + "/web"), pointers=[
        pointer(ahead="merge #97 and #98, then build")]))[-1], left + "; #97 and #98, which it names, have merged", "each of them")
    _same(end(plan(i(), pointers=[pointer("PRD-12 (pm)", name="resume.md"), pointer(ahead=free)]))[-1],
          "Next: what resume/2.md above still leaves to do", "beside other pointers it is named")
    _same(end(plan(i(), pointers=[pointer(ahead="`/dev-workflows:implement PRD-12-4` (Dev), once #97 has merged")])), [
        where + "  resume/2.md \u2014 PRD-12 / PRD-12-3 (dev), 2026-12-20: its next step stands below",
        "Next: /dev-workflows:implement PRD-12-4 (Dev), once #97 has merged \u2014 from the resume pointer of 2026-12-20\n"
        "Context: staying Dev \u2192 /compact"], "a line that opens with one, as every command of the family writes it, is the "
          "step, a condition behind it and all")
    _same(end(plan(i(), pointers=[pointer(ahead="/dev-workflows:implement a\x1b[31m\u202eb\u200bc")]))[-1].split(" \u2014")[0],
          "Next: /dev-workflows:implement a [31m b c", "with no character that a terminal obeys")
    _same(end(plan(i(), pointers=[pointer(ahead="PRD fully processed")]))[-1], "Next: nothing follows in the pipeline",
          "the pipeline is done")
    # What a command writes behind its step while its pull request is open: next-phase-offer's merge clause.
    table = _read(HERE, os.pardir, "references", "next-phase-offer.md").split("| `<merge-clause>` resolves to |\n|---|---|\n")[1]
    rows = table.split("\n\n", 1)[0].split("\n")
    said = [row.group(1) for row in (re.fullmatch(r"\|[^|]+\| `(\(.+\))` \|", row) for row in rows) if row]
    _same(set(ar.CLAUSES), set(said), "each value that next-phase-offer gives the merge clause is known here, and no other")
    check(len(said) == len(rows) > 9, "and each row of its table was read")
    build, day = "/dev-workflows:implement PRD-12-3 (Dev)", " \u2014 from the resume pointer of 2026-12-20"
    handed = dict(kind="specs", command="/dev-workflows:design", branch="design/PRD-12-3-x")
    done, clause = i(pr=481, merged_at="2026-12-21T09:00:00Z", **handed), "(once the pull request above is merged)"
    behind, named = "written before #481 merged", "(once you open the pull request for %s and it is merged)"

    own = {"branch": "design/PRD-12-3-x", "merged": True}

    def after(ahead, *items, request=own, **kw):
        return end(plan(*items or (done,), pointers=[pointer(ahead=ahead, request=request, **kw)]))[-1].split("\n")[0]

    _same(after("`%s` %s" % (build, clause)), "Next: " + build + day, "a clause that waits for the pull request this run "
          "found merged is left out")
    _same(after("%s %s" % (build, clause), dict(done, merged_at=None, evidence="git", host_answer="gitlab")), "Next: " + build
          + day, "on git's word too")
    _same(after("%s %s" % (build, clause), request=None), "Next: %s %s%s, %s" % (build, clause, day, behind),
          "not where nothing says that the one that merged is the one it waits for")
    _same(after("%s %s, then /dev-workflows:implement PRD-12-4 %s" % (build, clause, clause)),
          "Next: %s %s, then /dev-workflows:implement PRD-12-4 %s%s, %s" % (build, clause, clause, day, behind),
          "nor where it stands twice, once for each of two requests")
    byway = {"branch": None, "merged": True}  # the default branch got the pointer with its run's work
    _same(after("%s %s" % (build, clause), i(at="2026-12-19T10:00:00Z", merged_at="2026-12-21T10:00:00Z"), request=byway),
          "Next: " + build + day, "one that is known without a request of this run")
    _same(after("%s %s" % (build, named % "design/PRD-12-3-x"), request=byway), "Next: " + build + day, "by the branch this run "
          "found merged")
    _same(after("%s %s" % (build, named % "design/PRD-12-3-z"), request=byway), "Next: %s %s%s, %s" % (
        build, named % "design/PRD-12-3-z", day, behind), "and by no other")
    _same(after("%s %s" % (build, named % "design/PRD-12-3-x")), "Next: " + build + day, "one that names the branch, by it")
    _same(after("%s %s" % (build, named % "spec/PRD-12-3-x")), "Next: %s %s%s, %s" % (
        build, named % "spec/PRD-12-3-x", day, behind), "but not another branch's")
    _same(after(build + " (once PR #14 is merged)"), "Next: %s (once PR #14 is merged)%s, %s" % (build, day, behind),
          "any other condition stays, with when it was written")
    _same(after(build + " (once PR #14 is merged)", dict(done, merged_at=None)), "Next: %s (once PR #14 is merged)%s" % (
        build, day), "which is said only where the time of the merge is known")
    _same(after(build + " (once PR #14 is merged)", at="2026-12-22"), "Next: %s (once PR #14 is merged) \u2014 from the resume "
          "pointer of 2026-12-22" % build, "and only of one that is older")
    _same(after("/dev-workflows:design PRD-12-4, or /product-workflows:epics PRD-12 %s" % clause),
          "Next: /dev-workflows:design PRD-12-4, or /product-workflows:epics PRD-12" + day, "behind the second of two steps")
    code = i(at="2026-12-19T10:00:00Z", merged_at="2026-12-21T10:00:00Z")
    still = dict(done, state="open", merged_at=None)
    waiting = dict(own, merged=False)
    for value in ("(once %s is pushed, its pull request opened, and merged)", "(once origin can be reached and %s is pushed, its "
                  "pull request opened, and merged)", "(once %s is pushed \u2014 this identity may not push to origin \u2014 its pull "
                  "request opened, and merged)", "(its inputs sit on %s, unmerged \u2014 it waits until %s reaches the default "
                  "branch)", "(once %s is merged into the default branch \u2014 this specs repo has no remote, so no pull request "
                  "will do it)"):
        text = "%s %s" % (build, value.replace("%s", "design/PRD-12-3-x"))
        got = [after(text, request=own), after(text, still, code, request=waiting), after(text, request=byway)]
        _same([("design/PRD-12-3-x" in x) for x in got], [True, True, False], "a run that pushed nothing opened no request, so "
              "another's of that branch is not the one it waits for: " + value)
    _same(after("%s %s" % (build, clause), still, code, request=waiting), "Next: merge #481, then " + build + day, "one whose pull "
          "request is still to merge: that stands in front")
    _same(after("%s %s" % (build, clause), still, code, request=None), "Next: merge #481, then %s %s%s, written before #97 "
          "merged" % (build, clause, day), "but not one that another waits for")
    _same(after("/dev-workflows:design PRD-12-4 " + clause, still, code, request=waiting), "Next: /dev-workflows:design PRD-12-4 "
          "%s%s, written before #97 merged" % (clause, day), "and where it does not stand in front, the clause stays")
    away = "(once this run's artifacts reach the default branch \u2014 they are written but not there)"
    _same(after("%s %s" % (build, away)), "Next: %s %s%s, %s" % (build, away, day, behind), "one that waits for more than a "
          "pull request stays")
    check("next step: %s %s" % (build, clause) in end(plan(i("open", kind="docs"), pointers=[pointer(ahead=build + " " + clause)]))[0],
          "the pointer's own line shows it whole")
    waits = "/dev-workflows:conformance PRD-12 (PE), once every Epic has merged"
    _same(end(plan(i(), pointers=[pointer(ahead=waits)]))[-1], "Next: %s \u2014 from the resume pointer of 2026-12-20\n"
          "Context: handing to the PE \u2192 /clear" % waits, "a condition stands with its command")

    # The checks.
    conform, scan = "/dev-workflows:conformance PRD-12-3 (Dev)", "/security-workflows:scan "
    neither = dict(said=("not-run", "not-run"))
    head = "Not run on PRD-12-3's latest recorded work:\n  "
    p = plan(i(), pointers=[pointer(ahead="/dev-workflows:conformance PRD-12-3, then merge")], **neither)
    _same(end(p), [head + conform + "\n  " + scan + home + "/api (Security Engineer)", where + "  resume/2.md \u2014 PRD-12 / "
                   "PRD-12-3 (dev), 2026-12-20: its next step is a check, named above", "Next: " + conform + "\nContext: "
                   "staying Dev \u2192 /compact; handing to the Security Engineer \u2192 /clear"],
          "merged work whose own pointer names a check: the first that has not run, in the form that still works")
    _same(end(plan(i("open", kind="specs", pr=51), i(), pointers=[pointer(ahead="/dev-workflows:conformance PRD-12-3")],
                   **neither))[-1].split("\n")[0], "Next: merge #51, then " + conform, "after the merge it waits for")
    _same(end(plan(i(), pointers=[pointer(ahead="/security-workflows:scan PRD-12-3")], said=("run", "not-run")))[-1], "Next: "
          + scan + home + "/api (Security Engineer)\nContext: handing to the Security Engineer \u2192 /clear", "a scan by its key "
          "refuses merged work")
    checked = "/dev-workflows:conformance PRD-12-3, then /dev-workflows:implement PRD-12-4 (Dev)"
    got = end(plan(i(), pointers=[pointer(ahead=checked)]))
    check(got[-1] == above and got[0].endswith("its next step has run since: " + checked), "one that has run since: the rest of "
          "its step stands there")
    _same(end(plan(i(), pointers=[pointer()], **neither))[-1], "Next: %s \u2014 from the resume pointer of 2026-12-20\nContext: "
          "staying Dev \u2192 /compact; handing to the Security Engineer \u2192 /clear" % step, "each role gets its context line")
    _same(end(plan(i(), pointers=[pointer(ahead=free)], said=("run", "not-run")))[-1], left + "\nContext: handing to the "
          "Security Engineer \u2192 /clear", "beside free text it goes by the checks alone")
    unsure = plan(i(), pointers=[pointer()], said=("unknown", "run"), specs_offline=True)
    _same(end(unsure)[0], "Could not tell whether these ran on PRD-12-3's latest recorded work (as last fetched):\n  " + conform,
          "not known is said to be not known")
    _same(end(unsure)[2], "The specs repository could not be fetched: checks and resume pointers are as last fetched.", "once")
    for repo, tail in ((dict(stayed="left", pulled=None), "/api (Security Engineer), once it is on an up-to-date main"),
                       (dict(pulled=False, pull_error="x"), "/api (Security Engineer), once main there is up to date")):
        _same(end(plan(i(), pointers=[pointer()], repo=repo, **neither))[0].split("\n")[2], "  " + scan + home + tail,
              "a scan reads the checkout as it stands: " + tail)
    away = plan(i(), i(repo_path=home + "/web", pr=98), pointers=[pointer()], repo={}, **neither)
    away["settled"]["repos"][1].update(stayed="x", way="y", stopped=True, default_at=home + "/m")
    check("  " + scan + home + "/m (Security Engineer), once main there is up to date" in "\n".join(end(away)), "where main is "
          "checked out in another worktree, one of two repositories, it is that one: %s" % end(away))
    opened = i("open", repo_path=home + "/web", slug="acme/web", pr=98)
    p = plan(i(), opened, pointers=[pointer()], **neither)
    _same(end(p)[::2], [head + conform + " for api and web, before you merge #98\n  " + scan + home + "/api (Security Engineer)"
                        "\n  " + scan + "PRD-12-3 (Dev), from ~/web, before you merge #98",
                        "Next: %s for api and web, before you merge #98\nContext: staying Dev \u2192 /compact; handing to the "
                        "Security Engineer \u2192 /clear" % conform], "an Epic in two repositories: one conformance run, before "
          "the merge that is left")
    _same(end(plan(i(kind="specs", command="/dev-workflows:design"), i("open")))[-1], "Next: merge #97", "checked: the merge")
    # A step on the unit's own key that is work and no check: the code still open is not ready to merge.
    fix = "/dev-workflows:fix PRD-12-3 (Dev), from api: the window is not checked; then /dev-workflows:conformance PRD-12-3"
    found = i(kind="specs", command="/dev-workflows:conformance", pr=5)
    pushed = i("open", at="2026-12-19T10:00:00Z")
    for said in (("run", "run"), ("run", "not-run")):
        p = plan(found, pushed, pointers=[pointer(ahead=fix)], said=said)
        _same((end(p)[-1].split("\n")[0], "\n".join(ar.report(p)).count("merge #97")), (
            "Next: %s \u2014 from the resume pointer of 2026-12-20" % fix, int("not-run" in said)),
            "a fix the unit's own pointer names comes before the merge of its code, which nothing but a check names: %r" % (
                said,))
    p = plan(found, i("open", command="/dev-workflows:fix", at="2026-12-21T10:00:00Z"), pointers=[
        pointer(ahead="/dev-workflows:implement PRD-12-3 (Dev)")])
    _same(end(p)[-1], "Next: merge #97", "a branch's record holds its newest push, so /fix on it says that /implement ran")
    for ahead, since in (("/dev-workflows:conformance PRD-12-3 (Dev)", ()), ("/dev-workflows:implement PRD-12-4 (Dev)", ()), (
            "`/workflows-core:after-merge` PRD-12-3", ()), ("fix the window, then /dev-workflows:fix PRD-12-3", ()), (
            fix, [i("open", command="/dev-workflows:fix", at="2026-12-21T10:00:00Z")])):
        _same(end(plan(found, i("open"), *since, pointers=[pointer(ahead=ahead)]))[-1], "Next: merge #97",
              "not a check, another unit's, this command, free text, or one that has run since: " + ahead[:40])
    _same(end(plan(i(kind="specs", command="/dev-workflows:design"), i("none", pr=None), **neither)), [
        "Next: delete feat/x here and on origin"], "nothing left to merge: no check, and what it needs")
    broad = dict(key="PRD-12", unit_folder=PRD)
    # The code alone, with nothing merged: the same step, since what belongs before a merge does whatever else has merged.
    first = pointer(ahead="/dev-workflows:conformance PRD-12-3 (Dev), then its merge")
    stays, dev = "Run /workflows-core:after-merge PRD-12-3 again once #97 has merged.", "\nContext: staying Dev \u2192 /compact"
    conformance, scanned = conform + ", before you merge #97", scan + "PRD-12-3 (Dev), from ~/api, before you merge #97"
    pass_over = " (without the security-workflows plugin, pass over it)"
    p = plan(i("open"), pointers=[first], **neither)
    _same("\n".join(ar.report(p)).split("\n\n")[2:], [
        stays, head + conformance + "\n  " + scanned, where + "  resume/2.md \u2014 PRD-12 / PRD-12-3 (dev), 2026-12-20: next step: "
        + first["next"], "Next: " + conformance + dev], "the first check, before the merge, with the way back here")
    alone = dict(pointers=[pointer(ahead=fix)])
    for item, kw, want, name in (
            (i("open"), dict(said=("run", "not-run"), pointers=[first]), scanned + pass_over, "then the scan, which a merge refuses for good"),
            (i("open"), dict(said=("run", "not-run")), scanned + pass_over, "with no pointer as well"),
            (pushed, dict(alone, **neither), fix + day, "a fix that the unit's own pointer asks for comes before both"),
            (i("open"), dict(alone, **neither), conformance, "but not one that is older than the code: a run has pushed since"),
            (i("open", command="/dev-workflows:fix"), dict(alone, **neither), conformance, "that fix among them"),
            (i("open"), dict(neither, pointers=[dict(alone["pointers"][0], at="2026-12-22T00:00:00Z", day="2026-12-22")]), fix
             + day[:-2] + "22", "one of the code's day, with no hour, can be the later"),
            (i("open", draft=True), neither, conformance, "a draft has its checks as well"),
            (i("none", evidence="git", host_answer="no-answer"), neither, conformance + ", if it is still open", "where nobody "
             "could say that it is open, the line says so"),
            (i("none", evidence="git", host_answer="capped", pr=None), neither, conform + ", before you merge a pull request of "
             "feat/x, if it is still open", "with no number too"),
            (i("none", evidence="git", host_answer="gitlab"), neither, conform + ", before you merge !97, if it is still open", "on a "
             "GitLab the same"),
            (i("merged-elsewhere", merged_into="develop", offline=True), neither, conform + ", before you bring develop into main",
             "one that waits in another branch"),
            (i("open"), dict(said=("run", "unknown")), "where it has not run yet: " + scanned + pass_over, "one that git cannot tell of is not "
             "said to be owed, and neither is the merge"),
            (i("open"), dict(said=("unknown", "not-run")), scanned + pass_over, "one that has not run comes before it"),
            (i("open", **broad), neither, scan + "PRD-12 (Dev), from ~/api, before you merge #97" + pass_over, "a PRD built whole: "
             "its conformance run traces merged work alone")):
        _same(end(plan(item, **dict({"pointers": []}, **kw)))[-1].split("\n")[0], "Next: " + want, name)
    check(end(plan(i("open"), **neither))[-1].endswith(dev), "with no pointer the role is that of who built it")
    merging = ", then run /workflows-core:after-merge PRD-12-3 again"
    for items, kw, want, name in (
            ([i("open")], {}, "merge #97", "each check has run: the merge"),
            ([i("open", key=None)], neither, "merge #97", "code with no key has no checks"),
            ([i("open", command="/dev-workflows:upgrade")], neither, "merge #97", "nor has an upgrade's"),
            ([i("open", above=True, **broad)], neither, "merge #97", "nor code of a folder above the key: that is another run's"),
            ([i("none", pr=None)], neither, "delete feat/x here and on origin", "nor a branch with nothing left to merge"),
            ([i("none", host_answer="no-answer")], neither, "look at #97", "nor, until that is known, one that was closed and may "
             "have been replaced")):
        _same(end(plan(*items, pointers=[pointer("PRD-12 (pm)")], **kw))[-1], "Next: " + want + merging, name)
    spec = i("open", kind="specs", command="/dev-workflows:implement", pr=51)
    _same([end(plan(spec, i("open"), said=said))[-1].split("\n")[0] for said in (neither["said"], ("run", "not-run"))], [
        "Next: merge #51, then " + conformance, "Next: " + scanned + pass_over], "a conformance run gates its unit's documents, whose own pull "
        "request comes first, and a scan gates none")
    # A check in a mode of its own, which the check itself having run says nothing of.
    late, sec = dict(at="2026-12-23"), "\nContext: handing to the Security Engineer \u2192 /clear"
    again = "/security-workflows:scan PRD-12-3 --triage, and no merge before it"
    for item in (i("open"), i()):
        p = plan(item, pointers=[pointer(ahead=again, **late)])
        p["looked"]["folders"][PRD]["ran"] = {"scan PRD-12-3": "2026-12-24T10:00:00Z"}
        _same(end(p)[-1], "Next: " + again + day[:-2] + "23" + sec, "a fix that did not hold comes before the merge, or after it: "
              + item["state"])
    _same(end(plan(i("open"), pointers=[pointer(ahead="/security-workflows:scan PRD-12-3 --effort high", **late)]))[-1], "Next: merge "
          "#97" + merging, "a flag that makes no other run of it is none")
    verify = "/security-workflows:scan PRD-12-3 --verify-fixes"
    _same([end(plan(item, pointers=[pointer(ahead=verify, items=verify + " (waiting since x)", **late)]))[-1].split("\n")[0]
           for item in (i("open"), i())], ["Next: merge #97" + merging, "Next: " + verify + day[:-2] + "23"], "a look at the default branch "
          "for what was fixed comes after the merge")
    # A run on anything else of that PRD took the unit's own pointer over, and carries what it asked for as a note.
    asks, wait = "/dev-workflows:fix PRD-12-3 (Dev)", " (waiting since 2026-12-22T11:00:00Z)"
    theirs = lambda note, **kw: dict(pointers=[pointer("PRD-12 / PRD-12-4 (pe)", "/dev-workflows:design PRD-12-4", items=note, **dict(
        late, **kw))])
    above, may = ", which resume/2.md above still asks for, before you merge #97", "where resume/2.md above still asks for it: "
    for kw, want, name in (
            (theirs("\n  - " + asks + ", from api" + wait), asks + above + dev, "the fix that a scan queued"),
            (dict(theirs("\n  - " + asks + wait), **neither), asks + above + dev, "which comes before the checks, as in its own pointer"),
            (theirs(again + wait), "/security-workflows:scan PRD-12-3 --triage (Security Engineer)" + above + sec, "or one that did not "
             "hold"),
            (theirs(asks + " did not reach the old clients"), may + asks + ", before you merge #97" + dev, "a note that says no wait can "
             "speak of a run that is over"),
            (dict(theirs(asks + " did not reach the old clients"), said=("run", "not-run")), scanned + pass_over + dev, "so a check that "
             "has not run comes before it"),
            (theirs("/dev-workflows:implement PRD-12-3 (Dev), from web" + wait), may + "/dev-workflows:implement PRD-12-3 (Dev), before "
             "you merge #97" + dev, "and an /implement can be meant for another repository"),
            (theirs(asks + wait, at="2026-12-20"), "merge #97" + merging, "none that is older than the code"),
            (theirs("/dev-workflows:fix PRD-12-4" + wait), "merge #97" + merging, "nor another unit's"),
            (theirs("/dev-workflows:conformance PRD-12-3" + wait), "merge #97" + merging, "nor a plain check, which has run")):
        _same(end(plan(i("open"), **kw))[-1], "Next: " + want, "a note of another unit's pointer: " + name)
    p = plan(i("open"), **theirs(asks + wait))
    p["looked"]["folders"][PRD]["ran"] = {"fix PRD-12-3": "2026-12-24T10:00:00Z"}
    _same(end(p)[-1], "Next: merge #97" + merging, "nor one that has run since")
    _same(end(plan(spec, i("open"), **theirs(asks + wait)))[-1].split("\n")[0], "Next: merge #51, then " + asks + above, "behind the "
          "merge that its key waits for")
    # One unit in two repositories.
    web = dict(repo_path=home + "/web", slug="acme/web", pr=98)
    _same(end(plan(pushed, i("open", **web), pointers=[pointer(ahead=fix)]))[-1].split("\n")[0], "Next: " + fix + day, "a pointer is "
          "older than the unit's code only where it is older than all of it")
    _same(end(plan(found, i("none", pr=None), i("open", **web)))[-1], "Next: merge #98", "a branch with nothing left to merge comes "
          "after one that has")
    _same(end(plan(found, i("none", host_answer="no-answer"), ran=None)), ["Next: look at #97"], "no checks are missed of one that was "
          "closed and may have been replaced")
    # Two Epics side by side.
    beside = dict(key="PRD-12-4", unit_folder=PRD + "/EPIC-PRD-12-4-e", pr=98, branch="feat/y")
    p = plan(i("open", **beside), i("open"), key=None, **neither)
    _same(end(p)[-1].split("\n")[:2], ["Next: " + conformance, "  PRD-12-4: /dev-workflows:conformance PRD-12-4 (Dev), before you merge "
                                       "#98"], "two, each with its own")
    p["looked"]["checks"]["PRD-12-3 acme/api"] = {"conformance": "run", "scan": "run"}
    _same(end(p)[-1].split("\n")[0], "Next: /dev-workflows:conformance PRD-12-4 (Dev), before you merge #98", "one of them ready to "
          "merge: Next: is what comes before the other's merge")
    then = "/dev-workflows:design PRD-12-9"
    p = plan(i("open", **beside), i(), pointers=[pointer(ahead=then)], key=None)
    p["looked"]["checks"]["PRD-12-4 acme/api"] = {"conformance": "not-run", "scan": "run"}
    _same((end(p)[0].split("\n")[0], end(p)[-1].split("\n")[:2]), ("Not run on PRD-12-4's latest recorded work:", [
        "Next: " + then + day, "  PRD-12-4: /dev-workflows:conformance PRD-12-4 (Dev), before you merge #98"]), "and one of them "
        "merged: the other's is not lost")
    p["looked"]["checks"]["PRD-12-4 acme/api"]["conformance"] = "run"
    _same(end(p)[-1], "Next: " + then + day + dev, "which is not said where it is the merge alone")
    p = plan(i(), pointers=[pointer(ahead="/docs-workflows:release-notes PRD-12")])
    p["looked"]["folders"][PRD]["built"] = False
    p["looked"]["folders"]["specifications/PRD-PRD-20-x"] = dict(p["looked"]["folders"][PRD], built=True, key="PRD-20", pointers=[])
    _same(end(p)[-1].split("\n")[1], "Context: handing to the PM \u2192 /clear", "nor does the other's folder say who writes this one's "
          "release notes")
    # What could not be looked at.
    unset = {"path": None, "why": "$SPECS_PATH is not set", "default": None, "ref": None}
    nowhere = dict(folder=None, unit_folder=None)
    unseen = "PRD-12-3: missed checks in api%s not looked at \u2014 "
    for item, kw, why, want in (
            (i("open", **nowhere), dict(specs=unset, looked=EMPTY["looked"]), unseen % " and resume pointers" + unset["why"], "set "
             "$SPECS_PATH to the top level of your clone of github.com/acme/specs%s, before you merge #97" % merging),
            (i("open", specs=None, **nowhere), dict(ran=None), unseen % " and resume pointers" + "its record does not say which specs repository "
             "PRD-12-3 is in, and no later run can tell", "look at the missed checks in api and resume pointers of PRD-12-3 yourself, "
             "before you merge #97"),
            (i("open"), dict(ran=None), unseen % "" + "it could not be read", "put right what the line on PRD-12-3 names%s, before you "
             "merge #97" % merging)):
        p = _worded_plan(item, **dict(dict(repo={}, ran=neither["said"]), **kw))
        _same((end(p), ar.asked(dict(p, settled=None))), ([why, "Next: " + want], []), "no merge is named over checks nobody has looked at, and nothing is "
              "asked, since nothing goes: " + why)
    _same(end(plan(i(**broad), pointers=[pointer("PRD-12 (dev)", free)], **neither))[0].split("\n")[1],
          "  /dev-workflows:conformance PRD-12 (PE)", "a PRD built whole: the PE's")
    _same(end(plan(i(kind="specs", **broad), i("open", **broad), **neither))[0], "Not run on PRD-12's latest recorded work:\n  "
          + scan + "PRD-12 (Dev), from ~/api, before you merge #97", "whose conformance run traces merged work alone")
    p = plan(i(kind="specs", command="/dev-workflows:design"), pointers=[pointer()])
    p["looked"]["repos"] = {"PRD-12-3": ["api", "web"]}
    code = "The code of PRD-12-3 is in api and web: no pull request of it is recorded here, as after a clean-up, so its checks, " \
        "conformance and the security scan, were not looked at."
    look = " Where a merged branch of it still stands in that repository's checkout, run /workflows-core:after-merge PRD-12-3 there."
    _same(end(p)[0], code + look.replace("that repository's checkout", "a checkout of one"), "no code item: a clean-up leaves none, so "
          "nobody is sent to look but for a branch that stands")
    p["here"] = "api"
    _same(end(p)[0], code + look.replace("that repository's checkout", "a checkout of web"), "but not in the one where this run "
          "stands and has looked for them")
    p["looked"]["repos"] = {"PRD-12-3": ["api"]}
    _same(end(p)[0], code.replace("api and web", "api"), "and nowhere, where that is the only one")
    p["here"] = None
    _same(end(p)[0], code.replace("api and web", "api") + look, "but where it is another")
    p["looked"]["repos"] = {"PRD-12-3": ["api", "web"]}
    p["key"] = None
    _same(end(p)[0], code + look.replace("that repository's checkout", "a checkout of one"), "by the unit's key where none "
          "was typed, so that another unit's record is not in the way")
    p["items"].append(i("open", kind="specs", key="PRD-12-4", pr=9))
    check(look[:30] in end(p)[0], "nor one that is still open")
    p["settled"]["repos"][0]["branches"][0]["record"] = "kept"
    _same(end(p)[0], code, "where the unit's own record stays, that would not look")
    p["looked"]["repos"], p["items"] = {"PRD-12-3": ["api"]}, [dict(p["items"][0], state="open")]
    _same(end(p)[0], code.replace("api and web", "api"), "nor with nothing merged")

    # Several units, no key, and a key with nothing merged.
    other = dict(key="PRD-12-2", unit_folder=PRD + "/EPIC-PRD-12-2-e", pr=96, slug="acme/web", repo_path=home + "/web")
    both = [i(**other), i()]
    _same(end(plan(i(command=None, kind="specs"), pointers=[pointer()]))[-1].split("\n")[1:],
          ["Context: staying Dev \u2192 /compact"], "a role no recorded command gives is the pointer's own")
    mine = pointer("PRD-12-2 (dev)", at="2026-12-19", name="resume/1.md")
    _same(end(plan(*both, pointers=[mine, pointer()]))[-1], "Next: %s \u2014 from the resume pointer of 2026-12-20\n"
          "Context: staying Dev \u2192 /compact" % step, "a unit whose step is the lead's is not repeated")
    mine = pointer("PRD-12-2 (dev)", "/dev-workflows:design PRD-12-5", "2026-12-19", name="resume/1.md")
    _same(end(plan(*both, pointers=[mine, pointer()]))[-1].split("\n")[1], "  PRD-12-2: /dev-workflows:design PRD-12-5 \u2014 "
          "from the resume pointer of 2026-12-19", "another step gets one line")
    _same(end(_worded_plan(i(key=None, folder=None, command="/dev-workflows:upgrade"), repo={})), [
        "Next: nothing follows in the pipeline"], "code with no key")
    for command in ("/workflows-core:frames", "/dev-workflows:vuln"):
        _same(end(plan(i(kind="specs", command=command))), ["Next: nothing follows in the pipeline"], "nor after a command that "
              "is no step of it: " + command)
    for kw in (dict(key=None, folder=None), {}):  # and no pointer
        _same(end(plan(i(kind="specs", command=None, **kw)))[-1], "Next: cannot be told: no record names the command this work "
              "came from", "no command recorded: %r" % kw)
    facts = ar.next_step(_worded_plan(i(key=None, folder=None, kind="docs", command="/docs-workflows:docs-write"), i(
        "open", key=None, folder=None, kind="architecture", command="/product-workflows:promote-decisions", pr=3), repo={}))
    _same((facts["units"], facts["keyless"], facts["first"]), ([], [
        {"command": "/docs-workflows:docs-write", "role": "Dev", "repo_path": home + "/api", "adr_here": False}],
        {"/product-workflows:promote-decisions": "merge #3"}), "work with no key goes to the table of its commands")
    facts = ar.next_step(plan(i(kind="specs", command="/dev-workflows:design"), i("open", kind="specs", key="PRD-12-4", pr=50)))
    _same(facts, {"units": [{"key": "PRD-12-3", "step": None, "command": "/dev-workflows:design", "lane": "dev",
                             "role": "Dev", "folder": PRD, "code_merged": None, "ran": []}],
                  "first": {"PRD-12-4": "merge #50"}, "specs": "/specs", "default_ref": "origin/main", "keyless": []},
          "the facts the routing graph is read by, where no pointer is open")
    ran = ar.next_step(plan(i(kind="specs", command="/dev-workflows:design"), i(), i(
        "open", kind="docs", command="/docs-workflows:document")))["units"][0]["ran"]
    _same(ran, ["/docs-workflows:document"], "what ran since the recorded command, and nothing before it")
    p = _worded_plan(i("open"), session_pr="U", ran=("run", "run"))
    p["looked"]["folders"][PRD]["pointers"] = [pointer()]
    _same("\n".join(ar.report(p)).split("\n\n")[2:], [where + "  resume/2.md \u2014 PRD-12 / PRD-12-3 (dev), 2026-12-20: next "
          "step: %s\nNew resume pointers reach main only once U has merged." % step,
          "Next: merge #97, then run /workflows-core:after-merge PRD-12-3 again"], "with nothing merged the key's pointers are "
          "named, and no step is made up")
    p["items"] = []
    _same(ar.report(p)[-1], "Next: nothing newly merged was found; the resume pointer above says where the work stands",
          "and with nothing left to merge either, they are pointed at")


def group_selftest(tmp):
    """after-merge.py --selftest itself: what it takes for a pass of every group, from children that are not the groups."""
    word = "selftest: %d checks, %d failed (partial: %s)"

    def run(said, *args, known=None, **env):
        """--selftest over the groups <said> names, {name: (what its child prints, how it exits)}: (its exit, its lines)."""
        code = """
import sys
m._load_selftest()
said = %r
def group(name):
    def made(tmp):
        m.check(True, "one")
        m.check("bad" not in name, "two of " + name)
    made.__name__ = "group_" + name
    return made
for name in %r:
    vars(m)["group_" + name] = group(name)
for name in [x for x in vars(m) if x.startswith("group_") and x[6:] not in %r]:
    del vars(m)[name]
m.GROUPS = tuple(vars(m)["group_" + name] for name in said)
m._child = lambda name: [sys.executable, "-c", "import sys; print(sys.argv[1]); sys.exit(int(sys.argv[2]))", *map(str, said[name])]
""" % (said, known or list(said), known or list(said))
        r = subprocess.run([sys.executable, "-c", PATCHED, os.path.join(HERE, "after-merge.py"), code, "--selftest", *args],
                           capture_output=True, text=True, env=dict(_env(tmp), GITHUB_ACTIONS="", **env))
        return r.returncode, (r.stdout + r.stderr).splitlines()

    good = {"a": ("ok   one\nok   two\n" + word % (2, 0, "a"), 0), "b": ("ok   one\n" + word % (1, 0, "b"), 0)}
    code, said = run(good)
    _same((code, said[-1]), (0, "selftest: all passed, 3 checks in 2 groups"), "every group passes, and the checks are counted")
    for name, (text, how), want in (
            ("one that fails", ("ok   one\nFAIL two\n" + word % (2, 1, "c"), 1), "FAIL c: two"),
            ("one that dies", ("ok   one", 3), "FAIL c: it did not run to its end (exit 3): ok   one"),
            ("one that ends without its last line", ("ok   one", 0), "FAIL c: it did not run to its end (exit 0): ok   one"),
            ("one that says another group's", ("ok   one\n" + word % (1, 0, "a"), 0), "FAIL c: it did not run to its end"),
            ("one that lost a check on the way", ("ok   one\n" + word % (2, 0, "c"), 0), "FAIL c: it did not run to its end"),
            ("one that says it failed and exits 0", ("FAIL one\n" + word % (1, 1, "c"), 0), "FAIL c: it did not run to its end")):
        code, said = run(dict(good, c=(text, how)))
        check(code == 1 and any(x.startswith(want) for x in said) and said[-1].startswith("selftest: FAILED"),
              "%s fails the run, by its name: %r" % (name, said))
    code, said = run(good, known=["a", "b", "forgotten"])
    check(code == 1 and "FAIL forgotten: it is no group of the list" in said, "nor is a group left out of the list: %r" % said)
    code, said = run(good, "--group", "b", "--group", "a")
    _same((code, said[-1]), (0, word % (4, 0, "a, b")), "--group runs those named, in the list's order, and says that it is "
          "a part")
    code, said = run(dict(good, bad=("", 0)), "--group", "bad")
    _same((code, said[-1]), (1, word % (2, 1, "bad")), "and fails as they do")
    for args, want in ((("--group", "c"), "one of: a, b"), (("--group",), "one of: a, b"), (("a",), "one of: a, b")):
        code, said = run(good, *args)
        check(code == 2 and want in said[-1], "%r is no run: %r" % (args, said))
    r = subprocess.run([sys.executable, os.path.join(HERE, "after-merge.py"), "--selftest", "--group", "skill"], text=True,
                       capture_output=True, env=dict(_env(tmp), GITHUB_ACTIONS="true"))
    check((r.returncode, r.stdout) == (2, "") and "--group is refused in CI" in r.stderr, "in CI a part is refused: %r" % r.stderr)
    ci = os.path.join(HERE, "..", "..", "..", ".github", "workflows", "validate-catalog.yml")
    runs = [line.strip() for line in _read(ci).splitlines() if "after-merge.py" in line]
    _same(runs, ["run: python3 plugins/workflows-core/scripts/after-merge.py --selftest"], "CI runs every group")
    # An installed plugin has no selftest beside it, and one that takes a name of the script's would test another script.
    script = os.path.join(HERE, "after-merge.py")
    for made, want in ((None, "the selftest is not shipped with the plugin; run it from the repository: "),
                       ("_reason = _op = None\n", "the selftest file redefines a name of the script: _op, _reason)"),
                       (os.mkdir, "the selftest could not be read: ")):
        at = os.path.join(tmp, "none.py" if made is None else "a.py" if isinstance(made, str) else "folder.py")
        made(at) if callable(made) else made and _write(at, made)
        r = subprocess.run([sys.executable, "-c", PATCHED, script, "m.SELFTEST_FILE = %r" % at, "--selftest", "--group", "skill"],
                           capture_output=True, text=True, env=dict(_env(tmp), GITHUB_ACTIONS=""))
        check((r.returncode, r.stdout, r.stderr.count("\n")) == (2, "", 1) and r.stderr.startswith("after-merge: not run (" + want),
              "no selftest is run where %s, and one line says so: %r" % (want.split(":")[0], r.stderr))


# Each group_ of this file, the longest first: they run side by side.
GROUPS = (group_settle_folders, group_settle, group_settle_random, group_report_items, group_report_rest,
          group_report_next, group_records, group_record, group_skill, group_check, group_check_trouble, group_check_default,
          group_check_partial, group_check_records, group_check_folders, group_check_specs, group_check_unhosted,
          group_check_reached, group_check_no_pull_request, group_check_reused_name, group_check_replaced, group_gitlab, group_gitlab_says,
          group_gitlab_merges, group_gitlab_specs,
          group_check_fallback, group_settle_unread, group_secrets, group_settle_held, group_settle_gone,
          group_settle_mounted,
          group_settle_beside, group_settle_broken, group_settle_meanwhile, group_english, group_fetches, group_foreign_refs,
          group_settle_trouble, group_settle_specs, group_settle_project, group_pointers, group_prune, group_next, group_waits,
          group_next_merges, group_to_merge, group_selftest)
AT_MOST = 4  # groups side by side: each runs git by the hundred


def _child(name):
    return [sys.executable, os.path.abspath(__file__), "--selftest", "--group", name]


def selftest(args):
    """--selftest, every group in a process of its own, AT_MOST at once and no more than the machine has cores: 0 where each
    ran to its end and passed. A group counts by its own last line, held against its exit code and the checks it printed.
    With --group <name>, each named one here, one after the other: a part, which is no evidence that the selftest passes."""
    names = [group.__name__[len("group_"):] for group in GROUPS]
    if args and (args[::2] != ["--group"] * (len(args) // 2) or len(args) % 2 or set(args[1::2]) - set(names)):
        print("after-merge: not run (usage: --selftest [--group <name>]..., one of: %s)" % ", ".join(names), file=sys.stderr)
        return 2
    if args and os.environ.get("GITHUB_ACTIONS") == "true":
        print("after-merge: not run (--group is refused in CI, where GITHUB_ACTIONS is true: a part of the selftest is no "
              "evidence that it passes)", file=sys.stderr)
        return 2
    return _part([name for name in names if name in args[1::2]]) if args else _whole(names)


def _part(names):
    for name in _fo().TOKENS + _fo().SERVERS:  # the machine's own, which decide what glab is given and what the report says of it
        os.environ.pop(name, None)
    saved = {k: os.environ.get(k) for k in ("HOME", "XDG_CONFIG_HOME")}
    words, report, asked = _ar(), _ar().report, _ar().asked  # those a group words by itself are held against the list too
    words.report = lambda *args: _kept("report", report(*args))
    words.asked = lambda *args: _kept("asks", asked(*args))
    try:
        for group in (group for group in GROUPS if group.__name__[len("group_"):] in names):
            with tempfile.TemporaryDirectory() as tmp:
                tmp = os.path.realpath(tmp)
                os.environ["HOME"] = os.environ["XDG_CONFIG_HOME"] = tmp
                try:
                    group(tmp)
                except (Exception, SystemExit) as e:  # the group failing, and it is named
                    check(False, "%s: %s: %s" % (group.__name__, type(e).__name__, e))
            if HELD[0]:
                check(not OFF, "none of the %d lines printed names a command that the report's list does not have%s" % (
                    HELD[0], ": " + " | ".join(OFF[:3]) if OFF else ""))
            OFF[:], HELD[0] = [], 0
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    print("selftest: %d checks, %d failed (partial: %s)" % (CHECKED[0], len(FAILED), ", ".join(names)))
    return 1 if FAILED else 0


def _kept(field, lines):
    _hold({field: lines})
    return lines


def _whole(names):
    def run(name):
        began = time.monotonic()
        r = subprocess.run(_child(name), capture_output=True, text=True, errors="replace",
                           env=dict(os.environ, GITHUB_ACTIONS=""))  # which refuses a part
        return r, time.monotonic() - began

    checks, bad = 0, []
    for name in sorted({x[len("group_"):] for x in globals() if x.startswith("group_")} - set(names)):
        bad.append("FAIL %s: it is no group of the list" % name)
    cores = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1
    with concurrent.futures.ThreadPoolExecutor(min(AT_MOST, cores)) as pool:
        for name, (r, took) in zip(names, pool.map(run, names)):
            lines = r.stdout.splitlines()
            ok, failed = (sum(line.startswith(word) for line in lines) for word in ("ok   ", "FAIL "))
            whole = lines[-1:] == ["selftest: %d checks, %d failed (partial: %s)" % (ok + failed, failed, name)] and (
                r.returncode == (1 if failed else 0)) and ok + failed > 0
            checks += ok + failed
            bad += ["FAIL %s: %s" % (name, line[len("FAIL "):]) for line in lines if line.startswith("FAIL ")]
            if not whole:
                bad.append("FAIL %s: it did not run to its end (exit %d): %s" % (
                    name, r.returncode, " | ".join(lines[-3:] + r.stderr.splitlines()[-3:])))
            print("%s %-26s %4d checks, %4.0f s" % (
                "ok  " if whole and not failed else "FAIL", name, ok + failed, took), flush=True)
    print("\n".join(bad + ["selftest: %s, %d checks in %d groups" % ("FAILED" if bad else "all passed", checks, len(names))]))
    return 1 if bad else 0
