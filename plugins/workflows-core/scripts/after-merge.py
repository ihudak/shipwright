#!/usr/bin/env python3
"""after-merge.py — the script behind /workflows-core:after-merge.

  after-merge.py record --repo <path> --branch <branch> --kind <specs|code|docs|architecture> --command <command>
                        [--base <branch>] [--pr <n>] [--url <url>] [--key <KEY>]
  after-merge.py check [--key <KEY>] [--specs <path>] [--fallback] [--cwd <path>]
  after-merge.py --selftest

record writes the record of one pushed branch (opened_prs.py, which says where and in what shape). A handoff calls
it after its push; a later record of the same branch of the same origin replaces the earlier one. host, slug and
owner_repo are read from <path>'s origin by specs-git.py's owner_repo_of, never its URL; --url is kept through
specs-git.py's redact_url; session is $CLAUDE_CODE_SESSION_ID. An empty --base, --pr, --url or --key counts as not
given.

check asks what became of each recorded pull request, and changes nothing but the refs its fetch updates. It prints
{"items": [...], "skipped": [{"path", "reason"}], "fallback": bool, "session_pr": <url or null>}. An item is a record,
its path included, its pr and url those of the pull request found, and:
  state         merged (into the default branch), merged-elsewhere, open, closed, or none: nothing shows it merged
  evidence      host: the hosting service answered, through gh; git: it could not, and specs-git.py's branch_merged
                did, on the local branch or else origin's. git answers merged or none alone
  host_answer   answered; or why the hosting service's word is missing: no-answer (no gh, a failed call, or an origin
                on no hosting service), capped (a call for this repository reached its time cap, after which it is
                not asked again), malformed (not what was asked for) or unsafe-base (it did answer, but the pull
                request's base is a branch name no command may hold)
  head          the head commit the hosting service merged; null in any other case
  merged_into   the branch it merged into, or null
  default, default_ref   the checkout's default branch, and the ref that stands for it
  above         true for the record of a folder above --key's
  offline       true where the fetch failed, so git's side is as old as the refs held
--key takes the records of that unit and of every unit under it, and the open ones above it. A skipped entry is a
record that cannot be read, whose checkout is not here, or whose default branch neither the checkout's origin/HEAD nor
origin itself names.
A fork's pull request is never taken for the branch's own. --specs names the specs repository: session_pr is its
session branch's open pull request where session-branch mode is on.

--fallback reads no record. Its items, each with a null path, are the merged branches of three known sets:
  specs   --specs' local branches with a plugin prefix
  code    the local branches of --cwd's repository (default: the working directory) that an implementation.md under
          --specs names for it
  docs, architecture   the branch checked out in $DOCS_PATH (default /workspace/docs), in --cwd where it holds a docs
          profile, and in $ARCHITECTURE_REPO_PATH, save the default branch
A branch whose tip is on the default branch is skipped where git alone answered: a merge leaves it so, and so does a
branch with no commit of its own.
Nothing proves Shipwright made one, so the caller asks before it acts on them. base, session and at are null, and so
is command save in the code set.

record exits 0 where the record is written, printing nothing, and check where it printed its JSON. Either exits 2
otherwise, with one line on stderr, "after-merge: the pull request was not recorded (<reason>)" or "after-merge: not
run (<reason>)" -- save on a usage error, a missing or unknown flag, which argparse reports in its own words, exit 2
too. --selftest exits 0 when every check passes and 1 otherwise. Python standard library only.
"""
import argparse
import concurrent.futures
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
_LOADED = {}


def _load(name, filename):
    """The sibling script <filename> as the module <name>, loaded by path once."""
    if name not in _LOADED:
        spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _LOADED[name] = module
    return _LOADED[name]


def _sg():
    return _load("specs_git", "specs-git.py")


def _op():
    return _load("opened_prs", "opened_prs.py")


def _reason(e):
    """<e> as one line, every credential a URL in it can carry stripped: git's own text can print origin's URL."""
    text = str(e)
    if "specs_git" in _LOADED:
        text = _LOADED["specs_git"].redact_text(text)
    return " ".join(text.split())


# ---- record ----

def _origin_of(sg, repo):
    """(the top level of the checkout at <repo>, its origin's {host, slug, owner_repo}); ValueError where there is
    no checkout or origin names no repository."""
    top = sg.sb.text(sg.sb.git(repo, "rev-parse", "--show-toplevel"))
    origin = sg.owner_repo_of(top)
    if not origin["slug"]:
        raise ValueError("origin names no repository")
    return top, {field: origin[field] for field in ("host", "slug", "owner_repo")}


def cmd_record(args):
    try:
        sg, op = _sg(), _op()
        top, origin = _origin_of(sg, args.repo)
        pr = args.pr or None
        if pr is not None:
            if not (pr.isascii() and pr.isdigit()):
                raise ValueError("pr is not a pull request number")
            pr = int(pr)
        op.write(dict(origin, repo_path=top, branch=args.branch, base=args.base or None, pr=pr,
                      url=sg.redact_url(args.url) if args.url else None, kind=args.kind, command=args.command,
                      key=args.key or None, session=os.environ.get("CLAUDE_CODE_SESSION_ID") or None,
                      at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())))
    except Exception as e:  # a handoff never fails on its record: one line says why there is none
        print("after-merge: the pull request was not recorded (%s)" % _reason(e), file=sys.stderr)
        return 2
    return 0


# ---- check ----

GH_CAP = 30  # seconds
AT_ONCE = 8  # repositories checked at the same time
PR_FIELDS = "number,state,url,headRefOid,baseRefName,isCrossRepository"
_OID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
_PR_URL = re.compile(r"https?://([A-Za-z0-9.-]+)(?::[0-9]+)?/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+/pull/([0-9]+)\Z")
_BLOCK = re.compile(r"## [0-9]{4}-[0-9]{2}-[0-9]{2} \u2014 (/implement|/fix)\b")  # implementation-format §1
DOCS_PROFILE = os.path.join(".dev-workflows", "docs-profile.yml")


def _valid_pr(sg, got, host):
    """Whether <got> is one pull request on <host> as gh was asked for it. Its base is any text."""
    if not (isinstance(got, dict) and type(got.get("number")) is int and got["number"] > 0
            and got.get("state") in ("OPEN", "CLOSED", "MERGED") and isinstance(got.get("baseRefName"), str)
            and type(got.get("isCrossRepository")) is bool
            and isinstance(got.get("headRefOid"), str) and _OID.match(got["headRefOid"])
            and isinstance(got.get("url"), str)):
        return False
    url = _PR_URL.match(got["url"])
    return url is not None and url.group(1).lower() == host.lower() and int(url.group(2)) == got["number"]


def _pull_request(sg, origin, branch, number=None):
    """("answered", the pull request <number>, or else of <branch>: an open one first, else the highest number; None
    where there is none, a fork's being none), or (why the hosting service's word is missing, None): the host_answer
    values the module's docstring lists."""
    if not origin["owner_repo"] or not origin["host"]:
        return "no-answer", None
    argv = ["gh", "pr"] + (["view", str(number)] if number else ["list"]) + ["-R", origin["owner_repo"]]
    argv += [] if number else ["--head", branch, "--state", "all", "--limit", "100"]  # forks' count toward the limit
    # owner_repo leaves github.com out, so a GH_HOST of the user's would send the question to another host.
    r = sg._run_capped(GH_CAP, argv + ["--json", PR_FIELDS], {"GH_PROMPT_DISABLED": "1", "GH_HOST": origin["host"]})
    if r.returncode != 0:
        return "capped" if r.returncode == 124 else "no-answer", None
    try:
        got = json.loads(r.stdout.decode("utf-8"))
    except (ValueError, RecursionError):
        return "malformed", None
    found = [got] if number else got
    if not isinstance(found, list) or not all(_valid_pr(sg, p, origin["host"]) for p in found) \
            or (number and got["number"] != number):
        return "malformed", None
    pr = max((p for p in found if not p["isCrossRepository"]), key=lambda p: (p["state"] == "OPEN", p["number"]),
             default=None)
    if pr and not sg.safe_branch(pr["baseRefName"]):
        return "unsafe-base", None
    return "answered", pr


def _git_test(sg, root, branch, default_ref):
    """The number of the family's git test that shows <branch> merged, the local branch or else origin's; None where
    none does."""
    ref = next((r for r in ("refs/heads/" + branch, "refs/remotes/origin/" + branch) if sg.sb.rev(root, r)), None)
    try:
        return sg.branch_merged(root, ref, default_ref)["test"] if ref else None
    except sg.NotRun:  # no common history, or no default ref here: nothing is shown
        return None


def _default(sg, root):
    """{default, default_ref}: the default branch origin/HEAD names here, or else the one origin itself names, where
    origin/<name> resolves here. None where neither gives one. Never resolve_default's further guesses: a main left
    beside the real default, or the branch HEAD stands on, would show a pull request as merged that is not."""
    name = sg._origin_head(root)
    if name is None:
        try:
            r = sg._run_capped(sg.CAP, ["git", "-C", root, "ls-remote", "--symref", "origin", "HEAD"], {})
        except OSError:  # the call could not start
            return None
        said = re.search(r"^ref: refs/heads/(\S+)\tHEAD$", r.stdout.decode("utf-8", "replace"), re.M)
        name = said.group(1) if r.returncode == 0 and said else None
    if not sg.safe_branch(name) or not sg.sb.rev(root, "refs/remotes/origin/" + name):
        return None
    return {"default": name, "default_ref": "origin/" + name}


def _item(sg, rec, at, offline, ask):
    """<rec> as an item of check's; ValueError where there is none. <at> is the repository's _default, and
    <ask>(branch, number) its _pull_request."""
    root, branch = rec["repo_path"], rec["branch"]
    if at is None:
        raise ValueError("its default branch cannot be told; run git remote set-head origin -a there")
    if branch == at["default"]:
        raise ValueError("it is the default branch")
    if rec["kind"] == "specs" and branch.startswith("session/"):
        raise ValueError("it is a session branch, which stays")
    said, pr = ask(branch, rec["pr"])
    item = dict(rec, state="none", evidence="host" if said == "answered" else "git", host_answer=said, head=None,
                merged_into=None, default=at["default"], default_ref=at["default_ref"], above=False, offline=offline)
    if pr:
        item.update(state=pr["state"].lower(), pr=pr["number"], url=pr["url"])
        if pr["state"] == "MERGED":
            item.update(head=pr["headRefOid"], merged_into=pr["baseRefName"],
                        state="merged" if pr["baseRefName"] == at["default"] else "merged-elsewhere")
    elif said != "answered":
        test = _git_test(sg, root, branch, at["default_ref"])
        if test == 1 and rec["path"] is None:  # ancestry, and no record that the branch was ever pushed
            raise ValueError("the hosting service did not answer, and git cannot tell a merged branch from one with "
                             "no commit of its own")
        if test:
            item.update(state="merged", merged_into=at["default"])
    return item


def _checkout_of(sg, rec):
    """(origin, the common git directory) of the checkout <rec> names; ValueError where it is not here."""
    root = rec["repo_path"]
    if not os.path.exists(os.path.join(root, ".git")):
        raise ValueError("no checkout there")
    top, origin = _origin_of(sg, root)
    if not os.path.samefile(top, root):
        raise ValueError("no checkout there")
    if (origin["host"], origin["slug"]) != (rec["host"], rec["slug"]):
        raise ValueError("that checkout's origin is another repository")
    return origin, _common(sg, root)


def _common(sg, root):
    """The git directory the worktrees of the repository at <root> share."""
    return os.path.realpath(os.path.join(root, sg.sb.text(sg.sb.git(root, "rev-parse", "--git-common-dir"))))


def _check_all(sg, recs, capped):
    """(the items of <recs>, in their order; {path, reason} for each that has none). Each repository is fetched once,
    whichever of its worktrees the records name, and one that fails or is slow holds up no other. The set <capped>
    gains the (common git directory, host, slug) of each whose gh call reached its cap."""
    out, groups = [None] * len(recs), {}

    def skipped(rec, e):
        return {"path": rec["path"], "reason": "%s in %s: %s" % (rec["branch"], rec["repo_path"], _reason(e))}

    for n, rec in enumerate(recs):
        try:
            origin, common = _checkout_of(sg, rec)
            groups.setdefault((common, origin["host"], origin["slug"]), (origin, []))[1].append((n, rec))
        except Exception as e:  # one record's trouble is its own
            out[n] = skipped(rec, e)

    def repository(name):
        origin, members = groups[name]
        root = members[0][1]["repo_path"]

        def ask(branch, number):
            """_pull_request, until a call reaches its cap: one that hangs is made once per repository, whatever
            becomes of the record it was made for."""
            said, pr = ("capped", None) if name in capped else _pull_request(sg, origin, branch, number)
            capped.update([name] if said == "capped" else [])
            return said, pr

        try:
            offline = sg._run_capped(sg.CAP, ["git", "-C", root, "fetch", "--prune", "origin"], {}).returncode != 0
        except OSError:  # the call could not start
            offline = True
        try:
            at = _default(sg, root)
        except Exception:  # git could not run: no default is told, and the other repositories go on
            at = None
        for n, rec in members:
            try:
                out[n] = _item(sg, rec, at, offline, ask)
            except Exception as e:  # as above
                out[n] = skipped(rec, e)

    with concurrent.futures.ThreadPoolExecutor(AT_ONCE) as pool:
        list(pool.map(repository, groups))
    return [x for x in out if "state" in x], [x for x in out if "state" not in x]


def _session_pr(sg, specs, capped):
    """The url of the open pull request of <specs>' session branch; None where session-branch mode is off, or where
    there is none or it cannot be told: a repository in <capped> (_check_all) is not asked about again."""
    try:
        top, origin = _origin_of(sg, specs)
        if (_common(sg, top), origin["host"], origin["slug"]) in capped:
            return None
        mode = sg.sb.mode(top, (_default(sg, top) or {"default": ""})["default"])
    except (sg.NotRun, ValueError):
        return None
    if mode["mode"] != "on" or not mode["branch"]:
        return None
    pr = _pull_request(sg, origin, mode["branch"])[1]
    return pr["url"] if pr and pr["state"] == "OPEN" else None


# ---- check --fallback ----

def _units(sg, specs):
    """(the keys the folders under <specs>/specifications/ carry, [(implementation.md, its folder's key)])."""
    keys, records = set(), []
    for folder, dirs, files in os.walk(os.path.join(specs, "specifications")):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and not sg.RESERVED.match(d))
        carrier = sg._carrier(folder)
        key = carrier[1] if carrier else None
        keys.update([key] if key else [])
        path = os.path.join(folder, "implementation.md")
        if "implementation.md" in files and os.path.isfile(path):  # never a FIFO, which an open waits on
            records.append((path, key))
    return keys, records


def _recorded_branches(path, slug):
    """{branch: the command that recorded it} for the repository <slug>, off the blocks of the implementation.md at
    <path> (implementation-format §1). A name outside the safe class is none."""
    found, command, here = {}, None, False
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("#"):
                block = _BLOCK.match(line)
                command, here = "/dev-workflows:" + block.group(1)[1:] if block else None, False
            entry = re.match(r"(- |\s+)(repo|branch):\s*(\S+)", line)
            if entry and entry.group(1) == "- ":
                here = command is not None and entry.group(2) == "repo" and entry.group(3) == slug
            elif entry and here and entry.group(2) == "branch" and _op().safe_branch(entry.group(3)):
                found[entry.group(3)] = command
    return found


def _candidates(sg, specs, cwd, key):
    """(the branches of the three known sets, each in a record's shape with a null path; {path, reason} for each
    implementation.md that cannot be read)."""
    keys, records = _units(sg, specs) if specs else (set(), [])
    keys |= {key} if key else set()
    found, skipped = {}, []

    def checkout(path):
        """(top level, origin) of the checkout at <path>, or None: no checkout, or one with no origin."""
        try:
            return _origin_of(sg, path) if path and os.path.isdir(path) else None
        except (sg.NotRun, ValueError):
            return None

    def add(where, branch, kind, unit=None, command=None):
        top, origin = where
        # specs-git.py's branch_key reads the name past its first /, whatever the prefix, against known keys alone
        unit = unit or sg.branch_key("design/" + branch.partition("/")[2], keys)["key"]
        found.setdefault((top, branch), dict(dict.fromkeys(_op().FIELDS), **origin, repo_path=top, branch=branch,
                                             kind=kind, key=unit, command=command, path=None))

    where = checkout(specs)
    specs_top = where[0] if where else None
    if where:
        for branch in sg.sb.text(sg.sb.git(specs_top, "for-each-ref", "--format=%(refname:lstrip=2)",
                                           "refs/heads")).splitlines():
            if sg.branch_key(branch, ())["plugin_branch"]:
                add(where, branch, "specs")

    where = checkout(cwd)
    if where:
        for path, unit in records:
            try:
                branches = _recorded_branches(path, where[1]["slug"].rpartition("/")[2])
            except OSError as e:
                skipped.append({"path": path, "reason": e.strerror or "unreadable"})
                continue
            for branch, command in branches.items():
                if sg.sb.rev(where[0], "refs/heads/" + branch):
                    add(where, branch, "code", unit, command)

    profiled = cwd if where and os.path.isfile(os.path.join(where[0], DOCS_PROFILE)) else None
    for path, kind in ((os.environ.get("DOCS_PATH") or "/workspace/docs", "docs"), (profiled, "docs"),
                       (os.environ.get("ARCHITECTURE_REPO_PATH"), "architecture")):
        where = checkout(path)
        if where and where[0] != specs_top:
            branch = sg._head_branch(where[0])
            # A default that cannot be told is _item's to report, after the fetch, which can bring its ref here.
            if branch and branch != (_default(sg, where[0]) or {"default": None})["default"]:
                add(where, branch, kind)
    return list(found.values()), skipped


def cmd_check(args):
    try:
        sg, op, key = _sg(), _op(), args.key or None
        if key and not sg.KEY_RE.fullmatch(key):
            raise ValueError("--key is not a unit's key")

        def under(rec):
            return not key or rec["key"] is not None and (rec["key"] + "-").startswith(key + "-")

        def above(rec):
            return key is not None and rec["key"] is not None and key.startswith(rec["key"] + "-")

        recs, skipped = _candidates(sg, args.specs, args.cwd or os.getcwd(), key) if args.fallback else op.read_all()
        capped = set()
        items, more = _check_all(sg, [r for r in recs if under(r) or above(r) and not args.fallback], capped)
        if args.fallback:
            items = [i for i in items if i["state"] == "merged"]
        items = [dict(i, above=not under(i)) for i in items if under(i) or i["state"] == "open"]
        print(json.dumps({"items": items, "skipped": skipped + more, "fallback": args.fallback,
                          "session_pr": _session_pr(sg, args.specs, capped) if args.specs else None}, indent=2))
    except Exception as e:
        print("after-merge: not run (%s)" % _reason(e), file=sys.stderr)
        return 2
    return 0


# ---- the command line ----

def parser():
    ap = argparse.ArgumentParser(prog="after-merge.py", allow_abbrev=False)
    sub = ap.add_subparsers(dest="verb", required=True)
    record = sub.add_parser("record", allow_abbrev=False, help="record a pushed branch")
    for flag in ("--repo", "--branch", "--kind", "--command"):
        record.add_argument(flag, required=True)
    for flag in ("--base", "--pr", "--url", "--key"):
        record.add_argument(flag)
    record.set_defaults(func=cmd_record)
    checking = sub.add_parser("check", allow_abbrev=False, help="what became of the recorded pull requests")
    for flag in ("--key", "--specs", "--cwd"):
        checking.add_argument(flag)
    checking.add_argument("--fallback", action="store_true")
    checking.set_defaults(func=cmd_check)
    return ap


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    args = parser().parse_args(argv)
    return args.func(args)


# ==== selftest ====

FAILED = []


def check(cond, name):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        FAILED.append(name)


def raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return True
    return False


def _env(home):
    """A child's environment: its own HOME, no GIT_ variable of the caller's and none of the user's git config."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(HOME=home, XDG_CONFIG_HOME=home, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_NAME="Tester", GIT_AUTHOR_EMAIL="tester@example.invalid", GIT_COMMITTER_NAME="Tester",
               GIT_COMMITTER_EMAIL="tester@example.invalid", CLAUDE_CODE_SESSION_ID="session-1",
               PATH=os.path.join(home, "bin") + os.pathsep + env.get("PATH", os.defpath), GIT_SSH_VARIANT="ssh",
               GIT_SSH_COMMAND="'%s'" % os.path.join(home, "bin", "fake-ssh"))
    for name in ("DOCS_PATH", "ARCHITECTURE_REPO_PATH", "GIT_USER_INITIALS"):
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
    return subprocess.run([sys.executable, os.path.join(HERE, "after-merge.py")] + list(args), capture_output=True,
                          text=True, env=dict(_env(tmp), **env), cwd=cwd, timeout=60)


def _record_texts():
    out = []
    folder = _op().folder()
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        with open(os.path.join(folder, name), encoding="utf-8") as fh:
            out.append(fh.read())
    return "\n".join(out)


def _rec(**kw):
    r = {"repo_path": "/work/api", "host": "github.com", "slug": "acme/api", "owner_repo": "acme/api",
         "branch": "feat/A-1-x", "base": "main", "pr": 1, "url": "https://github.com/acme/api/pull/1",
         "kind": "code", "command": "/dev-workflows:implement", "key": "A-1", "session": "session-1",
         "at": "2026-12-22T10:00:00Z"}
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
    check(op.write(op.read_all()[0][0]) == p1 and "path" not in json.loads(_record_texts()),
          "a record read back can be written, and its path is not stored")
    for name, kw in (("an unsafe branch", {"branch": "--upload-pack=x"}), ("an unsafe base", {"base": "a;b"}),
                     ("an unknown kind", {"kind": "tests"}), ("a relative repo_path", {"repo_path": "api"}),
                     ("a pr that is a bool", {"pr": True}), ("a pr of 0", {"pr": 0}),
                     ("an empty slug", {"slug": ""}), ("a command of two lines", {"command": "a\nb"}),
                     ("an at that is no UTC time", {"at": "yesterday"}), ("a null branch", {"branch": None})):
        check(raises(ValueError, op.write, _rec(**kw)), name + " is refused")
    missing = _rec()
    del missing["kind"]
    check(raises(ValueError, op.write, missing), "a missing field is refused")
    nulls = op.write(_rec(branch="docs/n", pr=None, url=None, owner_repo=None, base=None, key=None, session=None,
                          host="", slug="/srv/api", at="2026-12-21T10:00:00Z"))
    good, bad = op.read_all()
    check([r["branch"] for r in good] == ["docs/n", "feat/A-1-x"] and bad == [],
          "nullable fields may be null, and the oldest record comes first")
    op.remove(nulls)
    op.remove(nulls)
    check(len(op.read_all()[0]) == 1, "remove takes one record, and a missing file is no error")

    hostile = {"bad.json": '{"branch":', "evil.json": json.dumps(_rec(branch="--upload-pack=x")),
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
                  "owner_repo": "acme/api", "branch": "feat/A-1-x", "base": None, "pr": None, "url": None,
                  "kind": "code", "command": "/dev-workflows:implement", "key": None, "session": "session-1"},
          "record takes the checkout's top level, origin's name and the session")
    r = _cli(tmp, "record", "--repo", ".", "--branch", "feat/A-1-x", "--kind", "code",
             "--command", "/dev-workflows:fix", "--base", "main", "--pr", "7",
             "--url", "https://user:TOKEN@github.com/acme/api/pull/7", "--key", "A-1",
             cwd=token)
    good = op.read_all()[0]
    check(r.returncode == 0 and len(good) == 1
          and (good[0]["base"], good[0]["pr"], good[0]["url"], good[0]["key"], good[0]["repo_path"])
          == ("main", 7, "https://github.com/acme/api/pull/7", "A-1", os.path.realpath(token)),
          "record takes base, pr, url and key, and replaces the earlier record")
    r = _cli(tmp, "record", "--repo", token, "--branch", "b2", "--kind", "docs", "--command", "c",
             "--base", "", "--pr", "", "--url", "", "--key", "")
    check(r.returncode == 0 and [(x["base"], x["pr"], x["url"], x["key"]) for x in op.read_all()[0]
                                 if x["branch"] == "b2"] == [(None, None, None, None)], "an empty value is no value")
    before = _record_texts()
    plain = os.path.join(tmp, "plain")
    os.makedirs(plain)
    refused = {"no origin, no record": (_repo(tmp, "lonely"), "x", []),
               "no repository, no record": (plain, "x", []),
               "an unsafe branch is not recorded": (token, "--upload-pack=x", []),
               "a pr that is no number is not recorded": (token, "b3", ["--pr", "seven"])}
    for name, (repo, branch, more) in refused.items():
        r = _cli(tmp, "record", "--repo", repo, "--branch=" + branch, "--kind", "code", "--command", "c", *more)
        check(r.returncode == 2 and r.stdout == "" and r.stderr.count("\n") == 1
              and r.stderr.startswith("after-merge: the pull request was not recorded (")
              and r.stderr.endswith(")\n") and "Traceback" not in r.stderr, name)
    check(_record_texts() == before, "a refused record writes nothing")


# The fake gh answers from $HOME/gh.json: {"prs": [a pull request with its "head" branch], "fail": bool, "raw": text,
# "hang": the -R value it never answers for}.
FAKE_GH = """
import json, os, sys, time
home, a = os.environ["HOME"], sys.argv[1:]
with open(os.path.join(home, "gh.log"), "a") as fh:
    fh.write(json.dumps([a, os.environ.get("GH_PROMPT_DISABLED"), os.environ.get("GH_HOST")]) + "\\n")
with open(os.path.join(home, "gh.json")) as fh:
    say = json.load(fh)
if say.get("hang") == a[a.index("-R") + 1]:
    time.sleep(60)
if say.get("fail"):
    sys.exit("not logged in")
if "raw" in say:
    print(say["raw"])
    sys.exit()
fields = a[a.index("--json") + 1].split(",")
prs = say["prs"]
if a[:2] == ["pr", "view"]:
    prs = [p for p in prs if str(p["number"]) == a[2]]
    if not prs:
        sys.exit("no such pull request")
else:
    prs = [p for p in prs if p["head"] == a[a.index("--head") + 1]]
got = [{f: p[f] for f in fields} for p in prs]
print(json.dumps(got[0] if a[:2] == ["pr", "view"] else got))
"""
# The fake ssh serves $HOME/remote/<path> as git@github.com:<path>; $HOME/ssh-down makes it fail.
FAKE_SSH = """#!/bin/sh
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
    _gh_says(tmp)


def _gh_says(tmp, *prs, **say):
    _write(os.path.join(tmp, "gh.json"), json.dumps(dict(say, prs=prs)))


def _pr(n, branch, state="MERGED", base="main", repo="api", **fields):
    return dict({"number": n, "head": branch, "state": state, "baseRefName": base, "headRefOid": OID,
                 "isCrossRepository": False, "url": URL % (repo, n)}, **fields)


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


# check in a child of its own with one name of the script's replaced first: argv holds the script and python code
# that reads it as m.
PATCHED = """
import importlib.util, sys
spec = importlib.util.spec_from_file_location("after_merge", sys.argv[1])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
exec(sys.argv[2])
sys.exit(m.main(["check"] + sys.argv[3:]))
"""


def _check(tmp, *args, patch=None, **kw):
    if patch:
        r = subprocess.run([sys.executable, "-c", PATCHED, os.path.join(HERE, "after-merge.py"), patch, *args],
                           capture_output=True, text=True, env=_env(tmp), timeout=50)
    else:
        r = _cli(tmp, "check", *args, **kw)
    if r.returncode != 0:
        raise AssertionError("check exited %d: %s" % (r.returncode, r.stderr))
    return json.loads(r.stdout)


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
                       head=OID, merged_into="main", default="main", default_ref="origin/main", above=False,
                       offline=False, host_answer="answered"),
          "an item holds the whole record, the pull request found and its state")
    check(state(_pr(3, branch, base="design/x")) == ("merged-elsewhere", "host")
          and _check(tmp)["items"][0]["merged_into"] == "design/x", "merged into another branch, which is named")
    check(state(_pr(3, branch, "OPEN")) == ("open", "host") and state(_pr(3, branch, "CLOSED")) == ("closed", "host")
          and _check(tmp)["items"][0]["head"] is None, "open and closed")
    check(state() == ("none", "host"), "no pull request found")
    check(state(_pr(9, branch), _pr(4, branch, "OPEN")) == ("open", "host"), "an open pull request comes first")
    check(state(_pr(4, branch, "CLOSED"), _pr(9, branch)) == ("merged", "host"), "else the highest number does")
    log = json.loads(_lines(tmp, "gh.log")[-1])
    check(log == [["pr", "list", "-R", "acme/api", "--head", branch, "--state", "all", "--limit", "100",
                   "--json", "number,state,url,headRefOid,baseRefName,isCrossRepository"], "1", "github.com"],
          "gh is asked by head branch, without a prompt, on origin's host")
    check(state(fail=True) == ("none", "git"), "git not showing it merged claims nothing")
    for name, kw in (("a head that is no commit", {"headRefOid": "--force"}),
                     ("a number that is text", {"number": "3"}),
                     ("a base that is no text", {"baseRefName": None}),
                     ("a fork mark that is no boolean", {"isCrossRepository": "no"}),
                     ("an unknown state", {"state": "DONE"}),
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

    op.write(_rec(repo_path=api, pr=7))
    check(state(_pr(7, "renamed"), _pr(9, branch, "OPEN")) == ("merged", "host")
          and json.loads(_lines(tmp, "gh.log")[-1])[0][:5] == ["pr", "view", "7", "-R", "acme/api"],
          "a recorded number is asked by number")
    check(state(raw=json.dumps(_pr(8, branch))) == ("none", "git"), "another pull request's answer is no answer")
    check(state(_pr(7, branch, isCrossRepository=True)) == ("none", "host"), "a fork's by number is not ours either")

    _git(tmp, api, "merge", "-q", "--squash", branch)
    _git(tmp, api, "commit", "-qm", "squash")
    _git(tmp, api, "push", "-q", "origin", "main")
    check(state(fail=True) == ("merged", "git"), "gh cannot answer: git's tests do")
    item = _check(tmp)["items"][0]
    check((item["head"], item["merged_into"], item["pr"], item.get("host_answer")) == (None, "main", 7, "no-answer"),
          "git's evidence names no merged head")
    _git(tmp, api, "branch", "-qD", branch)
    check(state(fail=True) == ("merged", "git"), "without the local branch git's tests read origin's")
    _write(os.path.join(tmp, "ssh-down"), "")
    out = _cli(tmp, "check")
    item = json.loads(out.stdout)["items"][0]
    check((item["state"], item["offline"]) == ("merged", True) and "TOKEN" not in out.stdout + out.stderr,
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
    op.write(_rec(repo_path=dev, slug="acme/dev", owner_repo="acme/dev", branch="feat/a", pr=None))
    deaf = """
real = m._sg()._run_capped
m._sg()._run_capped = lambda seconds, argv, env: real(seconds, ["false"] if "ls-remote" in argv else argv, env)
"""

    def of(base, patch=None, **say):
        """(the state, the default) of feat/a's item, its pull request merged into <base>; else the skip reasons."""
        _gh_says(tmp, _pr(1, "feat/a", base=base, repo="dev"), **say)
        got = _check(tmp, patch=patch)
        return [(i["state"], i["default"]) for i in got["items"]] or [x["reason"] for x in got["skipped"]]

    check(of("main") == [("merged-elsewhere", "develop")], "a main left beside the real default is not the default")
    check(of("develop") == [("merged", "develop")], "origin is asked which its default is")
    check(of("feat/b") == [("merged-elsewhere", "develop")], "HEAD's branch is never taken for the default")
    for name, say in (("gh's", {}), ("git's", {"fail": True})):
        got = [of(base, deaf, **say) for base in ("main", "develop", "feat/b")]
        check(all(len(x) == 1 and "remote set-head origin -a" in x[0] for x in got),
              "where origin does not say, the record is skipped, on %s word" % name)
    _git(tmp, dev, "remote", "set-head", "origin", "-a")
    check(of("main", deaf) == [("merged-elsewhere", "develop")],
          "origin/HEAD answers with no call, as the remedy sets it")

    _no_records()
    api, web = _clone(tmp, "api"), _clone(tmp, "web")
    for branch in ("feat/one", "feat/two"):
        op.write(_rec(repo_path=api, branch=branch, pr=None))
    op.write(_rec(repo_path=web, slug="acme/web", owner_repo="acme/web", branch="feat/three", pr=None))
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
    got = _check(tmp, "--fallback", "--specs", specs, "--cwd", tmp, patch="m.GH_CAP = 1")
    check((got["items"], len(got["skipped"]), len(_lines(tmp, "gh.log"))) == ([], 3, before + 1),
          "nor is it where the capped call's own branch was skipped")

    _gh_says(tmp, _pr(3, "feat/three", repo="web"))
    try:
        got = {i["branch"]: i["offline"] for i in _check(tmp, patch="""
real = m._sg()._run_capped
def run(seconds, argv, env):
    if "fetch" in argv and argv[2].endswith("api"):
        raise OSError("no more processes")
    return real(seconds, argv, env)
m._sg()._run_capped = run
""")["items"]}
    except AssertionError as e:
        got = str(e)
    check(got == {"feat/one": True, "feat/two": True, "feat/three": False}, "a fetch that cannot start stops nothing")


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
    check(len(_lines(tmp, "ssh.log")) == before + 1, "one repository is fetched once")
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
    op.write(_rec(repo_path=local, host="", slug=os.path.join(tmp, "remote", "acme", "api"), owner_repo=None,
                  branch="feat/local", pr=None, url=None))
    _gh_says(tmp)
    got = _check(tmp)
    check({paths[s["path"]] for s in got["skipped"]} == set(want) | {"evil"}
          and all(s["reason"] for s in got["skipped"]),
          "a record of another container, another origin, the default or the session branch is skipped, and named")
    check(sorted((i["branch"], i["state"], i["evidence"]) for i in got["items"])
          == [("feat/good", "none", "host"), ("feat/local", "none", "git")],
          "the other records are still checked, a local origin by git alone")
    check(got["fallback"] is False and got["session_pr"] is None, "no fallback and no session pull request unasked")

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
    check(_check(tmp, "--specs", plain)["session_pr"] is None, "nor is one of a specs folder that is no repository")
    op.write(_rec(repo_path=specs, slug="acme/specs", owner_repo="acme/specs", kind="specs", branch="design/A-1",
                  pr=None))
    _gh_says(tmp, hang="acme/specs")
    before = len(_lines(tmp, "gh.log"))
    got = _check(tmp, "--specs", specs, patch="m.GH_CAP = 1")
    check((got["items"][0]["host_answer"], got["session_pr"], len(_lines(tmp, "gh.log")))
          == ("capped", None, before + 1),
          "nor is it asked for where a call for that repository reached its cap")


def group_check_fallback(tmp):
    """after-merge.py check --fallback: the known sets, and nothing else."""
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
    _op().write(_rec(repo_path=api, branch="feat/recorded"))
    env = {"DOCS_PATH": docs, "ARCHITECTURE_REPO_PATH": arch}

    def found(*args, **kw):
        got = _check(tmp, "--fallback", "--specs", specs, *args, **kw)
        return {i["branch"]: i for i in got["items"]}, got

    items, got = found("--cwd", api, **env)
    check(sorted(items) == ["adr/proposal", "ard/PRD-9-z", "design/PRD-12-x", "docs/PRD-12-page", "feat/PRD-12-3-x"]
          and got["fallback"] is True and got["skipped"] == [],
          "only merged branches of the three known sets; an unknown feat/ branch is never a candidate")
    check({b: (i["kind"], i["key"], i["command"]) for b, i in items.items()} == {
        "adr/proposal": ("architecture", None, None), "ard/PRD-9-z": ("specs", None, None),
        "design/PRD-12-x": ("specs", "PRD-12", None), "docs/PRD-12-page": ("docs", "PRD-12", None),
        "feat/PRD-12-3-x": ("code", "PRD-12-3", "/dev-workflows:implement")},
          "each with its kind and the key it is known by")
    check(all(set(i) == set(_op().FIELDS) | {"path", "state", "evidence", "head", "merged_into", "default",
                                             "default_ref", "above", "offline", "host_answer"} and i["path"] is None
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
    _git(tmp, docs, "checkout", "-q", "main")
    items, got = found("--cwd", docs)
    check("main" not in items and got["skipped"] == [], "the default branch is no candidate")

    dev = _develop(tmp, "dev")
    _git(tmp, dev, "checkout", "-qb", "docs/page")
    _git(tmp, os.path.join(tmp, "remote", "acme", "dev.git"), "symbolic-ref", "HEAD", "refs/heads/nowhere")
    _gh_says(tmp, _pr(30, "docs/page", base="develop", repo="dev"))
    items, got = found("--cwd", tmp, DOCS_PATH=dev)
    check(items == {} and [dev in x["reason"] and "set-head" in x["reason"] for x in got["skipped"]] == [True],
          "a checkout whose default cannot be told is named")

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


GROUPS = (group_records, group_record, group_check, group_check_trouble, group_check_records, group_check_fallback)


def selftest():
    saved = {k: os.environ.get(k) for k in ("HOME", "XDG_CONFIG_HOME")}
    try:
        for group in GROUPS:
            with tempfile.TemporaryDirectory() as tmp:
                tmp = os.path.realpath(tmp)
                os.environ["HOME"] = os.environ["XDG_CONFIG_HOME"] = tmp
                try:
                    group(tmp)
                except (Exception, SystemExit) as e:  # the group failing, and it is named
                    check(False, "%s: %s: %s" % (group.__name__, type(e).__name__, e))
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    print("selftest: %s" % ("%d FAILED" % len(FAILED) if FAILED else "all passed"))
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
