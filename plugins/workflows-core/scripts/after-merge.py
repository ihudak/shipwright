#!/usr/bin/env python3
"""after-merge.py — the script behind /workflows-core:after-merge.

  after-merge.py record --repo <path> --branch <branch> --kind <specs|code|docs|architecture> --command <command>
                        [--base <branch>] [--pr <n>] [--url <url>] [--key <KEY>]
  after-merge.py --selftest

record writes the record of one pushed branch (opened_prs.py, which says where and in what shape). A handoff calls
it after its push; a later record of the same branch of the same origin replaces the earlier one. host, slug and
owner_repo are read from <path>'s origin by specs-git.py's owner_repo_of, never its URL; --url is kept through
specs-git.py's redact_url; session is $CLAUDE_CODE_SESSION_ID. An empty --base, --pr, --url or --key counts as not
given.

Exit 0: the record is written, and nothing is printed. Exit 2: stderr holds one line,
"after-merge: the pull request was not recorded (<reason>)" -- save on a usage error, a missing or unknown
flag, which argparse reports in its own words, exit 2 too. --selftest exits 0 when every check passes and 1
otherwise. Python standard library only.
"""
import argparse
import hashlib
import importlib.util
import json
import os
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
        reason = str(e)
        if "specs_git" in _LOADED:  # git's own text can print origin's URL
            reason = _LOADED["specs_git"].redact_text(reason)
        print("after-merge: the pull request was not recorded (%s)" % " ".join(reason.split()), file=sys.stderr)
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
               GIT_COMMITTER_EMAIL="tester@example.invalid", CLAUDE_CODE_SESSION_ID="session-1")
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


def _cli(tmp, *args, cwd=None):
    return subprocess.run([sys.executable, os.path.join(HERE, "after-merge.py")] + list(args), capture_output=True,
                          text=True, env=_env(tmp), cwd=cwd, timeout=60)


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
    r = _cli(tmp, "record", "--repo", ".", "--branch", "feat/A-1-x", "--kind", "code", "--command", "/dev-workflows:fix",
             "--base", "main", "--pr", "7", "--url", "https://user:TOKEN@github.com/acme/api/pull/7", "--key", "A-1",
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


GROUPS = (group_records, group_record)  # a later subcommand adds its group here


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
