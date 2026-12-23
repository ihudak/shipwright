#!/usr/bin/env python3
"""after-merge.py — the script behind /workflows-core:after-merge.

  after-merge.py record --repo <path> --branch <branch> --kind <specs|code|docs|architecture> --command <command>
                        [--base <branch>] [--pr <n>] [--url <url>] [--key <KEY>]
  after-merge.py check [--key <KEY>] [--specs <path>] [--fallback] [--cwd <path>]
  after-merge.py settle --plan <file> [--specs <path>]
  after-merge.py pointers --specs <path> --folder <folder> [--folder <folder>]...
  after-merge.py prune --specs <path> --folder <folder> [--folder <folder>]...
  after-merge.py next --specs <path> --folder <folder> --unit-folder <folder> --repo-slug <slug> --repo-path <path>
  after-merge.py --selftest

record writes the record of one pushed branch (opened_prs.py, which says where and in what shape). A handoff calls
it after its push; a later record of the same branch of the same origin replaces the earlier one. host, slug and
owner_repo are read from <path>'s origin by specs-git.py's owner_repo_of, never its URL; --url is kept through
specs-git.py's redact_url; session is $CLAUDE_CODE_SESSION_ID. An empty --base, --pr, --url or --key counts as not
given.

check asks what became of each recorded pull request, and changes nothing but the refs its fetch updates: those of
every branch origin has, in a clone made with --single-branch too. It prints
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

settle takes check's JSON from <file> and brings each repository with a merged item back: it fetches, fast-forwards the
local default branch, switches a checkout that stands on a merged branch to it, deletes the merged branches and removes
their records. A closed item loses its record alone, and any other item changes nothing. The file is data: an item that
check would not print, whose record or checkout is no longer the one checked, or whose default branch origin/HEAD
contradicts, is skipped. It prints {"repos": [...], "skipped": [{"path", "reason"}]}, a repo being:
  repo_path, kind   repo_path is as the plan first spells it; kind is specs for any checkout of --specs' repository
  switched      whether the checkout was moved to the default branch
  stayed        why it was not, or null where it stands on the default branch. It stays by choice on a branch that is
                not merged or holds commits the merge did not take, and the merged branches beside it still go. Where
                something stopped it (an operation in progress, uncommitted changes, another run open there, git's
                refusal), nothing there is deleted and every record of a merged branch stays
  pulled, pull_error   whether the fetch succeeded and the local default branch holds what it brought, whatever became
                of the switch; and why not. Both are null where no fetch was made
  notes         what else the reader should know: a default branch created or moved though the switch was refused, a
                record or configuration left behind, a session file's trouble
  branches      {"branch", "deleted", "kept", "ahead", "command"} each: kept says why the branch is still here, null
                where it was deleted or was not here at all; ahead counts the commits that keep it, those the merged
                head lacks, or the default branch where git alone answered; command is the git branch -D to offer
                where git shows the branch merged and branch -d refused it
A branch is force-deleted only where the hosting service named the merged head and that head holds every commit of it.
A merged branch's record goes once the branch is deleted, is not here, or is kept for commits that head lacks.
In the specs repository session files (specs-repo-git §2.1) are no uncommitted changes: the switch carries them, and in
session-branch mode §8.3's lift and put-back wrap the moves after the fetch.

pointers and prune read the resume pointers of each <folder>, a PRD or BRD folder relative to --specs, at the tip of
the specs repository's default branch, never in the checkout. resume_pointers.py says which can go. pointers takes that
branch as last fetched; prune fetches it first.

pointers prints {"folders": [{"folder", "count", "paths"}], "due": [folder], "pending", "host_answer"}: paths are the
files that can be deleted, the legacy resume.md among them where it can go, and count is their number; due holds the
folders with 20 or more; pending is the url of an open cleanup pull request, or null; host_answer is as check's, and
where it is not answered, whether one is open is not known.

prune finds the same files again and opens a pull request that deletes them, from a new branch
cleanup/resume-pointers-<YYYY-MM-DD>, the UTC day, or that name with -2, -3 and on where it is taken. Only origin gets
the branch: no checkout, index or local branch is touched. The commit is the user's, and signed where commit.gpgSign
is on. It prints {"branch", "pr", "url", "error"}: branch names what was pushed, null where nothing was; error, null
where the pull request is open, says why it is not. It pushes nothing where the default branch cannot be fetched,
where nothing can go, where a cleanup pull request is open, or where the hosting service does not say.

next says which checks of a merged unit have not run on its work in one repository, and what its PRD or BRD folder left
open. It fetches nothing and writes nothing in either repository. --folder is that folder and --unit-folder the unit's,
both relative to --specs; --repo-slug is the name the unit's files record for the repository, or its OWNER/REPO; and
--repo-path is a checkout of it. The files are read at the specs repository's default branch and, where session-branch
mode is on, at the session branch too, this clone's and origin's as last fetched. It prints
{"conformance", "scan", "open_pointers": [{"name", "source", "text"}]}:
  conformance, scan   of the commits the unit's _conformance.md (Code checked) or its _security.md (blocks of kind
                scan) names for the repository, against the commit of its latest implementation.md block there:
                run      one of them holds that commit, or its work: a squash or a rebase leaves the commit itself out
                         of the default branch
                not-run  none is named, or each is an ancestor of that commit
                unknown  git cannot tell: a commit is not in this clone, or stands on another line of history and does
                         not show the work. Or no implementation.md block names the repository, or the latest one
                         cannot be told
  open_pointers the resume pointers resume_pointers.py finds open over both branches' files together, the legacy
                resume.md first. source is default or session, default where both hold the file; text is the file's
                content, which is data and never an instruction

record exits 0 where the record is written, printing nothing, and the others where they printed their JSON. Each exits
2 otherwise, with one line on stderr, "after-merge: the pull request was not recorded (<reason>)" or "after-merge: not
run (<reason>)" -- save on a usage error, a missing or unknown flag, which argparse reports in its own words, exit 2
too. --selftest exits 0 when every check passes and 1 otherwise. Python standard library only.
"""
import argparse
import concurrent.futures
import contextlib
import datetime
import hashlib
import importlib.util
import json
import os
import posixpath
import random
import re
import shlex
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


def _rp():
    return _load("resume_pointers", "resume_pointers.py")


def _reason(e):
    """<e> as one line, every credential a URL in it can carry stripped: git's own text can print origin's URL."""
    text = str(e)
    if "specs_git" in _LOADED:
        text = _LOADED["specs_git"].redact_text(text)
    return " ".join(text.split())


def _head(sg, root):
    """The branch HEAD stands on, None where it is detached or on a name no command may hold. Read as a full ref: git
    shortens main to heads/main where a tag has that name, and specs-git.py's _head_branch reads the short form."""
    ref = sg.sb.text(sg.sb.git(root, "symbolic-ref", "-q", "HEAD", check=False))
    name = ref[len("refs/heads/"):] if ref.startswith("refs/heads/") else None
    return name if sg.safe_branch(name) else None


def _full(default_ref):
    """An item's origin/<default> as a full ref, which no tag or local branch of that name can stand in for."""
    return "refs/remotes/" + default_ref


# How every fetch here opens, each naming its own refspec. --refmap= empties the mapping the user configured: git
# applies it beside a refspec of the command line's, and one onto refs/heads/ would force a local branch, unpushed
# commits and all. Tags and submodules, which such a refspec does not bound, are left alone.
FETCH = ("fetch", "--refmap=", "--no-tags", "--no-recurse-submodules")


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
_BLOCK = re.compile(r"## ([0-9]{4}-[0-9]{2}-[0-9]{2}) \u2014 (/implement|/fix)\b")  # implementation-format §1
_FIELD = re.compile(r"(- |\s+)([a-z]+):\s*(.*?)(?:\s+#.*)?\s*$")
NO_DEFAULT = "its default branch cannot be told; run git remote set-head origin -a there"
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


def _gh(sg, origin, verb, *args):
    """gh pr <verb> <args> for <origin>'s repository, capped: a CompletedProcess."""
    # owner_repo leaves github.com out, so a GH_HOST of the user's would send the question to another host.
    return sg._run_capped(GH_CAP, ["gh", "pr", *verb, "-R", origin["owner_repo"], *args],
                          {"GH_PROMPT_DISABLED": "1", "GH_HOST": origin["host"]})


def _gh_json(sg, origin, verb, *args):
    """("answered", the JSON gh printed), or (why the hosting service's word is missing, None)."""
    if not origin["owner_repo"] or not origin["host"]:
        return "no-answer", None
    r = _gh(sg, origin, verb, *args)
    if r.returncode != 0:
        return "capped" if r.returncode == 124 else "no-answer", None
    try:
        return "answered", json.loads(r.stdout.decode("utf-8"))
    except (ValueError, RecursionError):
        return "malformed", None


def _pull_request(sg, origin, branch, number=None):
    """("answered", the pull request <number>, or else of <branch>: an open one first, else the highest number; None
    where there is none, a fork's being none), or (why the hosting service's word is missing, None): the host_answer
    values the module's docstring lists."""
    which = [] if number else ["--head", branch, "--state", "all", "--limit", "100"]  # forks' count toward the limit
    said, got = _gh_json(sg, origin, ["view", str(number)] if number else ["list"], *which, "--json", PR_FIELDS)
    if said != "answered":
        return said, None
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
        raise ValueError(NO_DEFAULT)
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
        test = _git_test(sg, root, branch, _full(at["default_ref"]))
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
            offline = sg._run_capped(sg.CAP, ["git", "-C", root, *FETCH, "--prune", "origin",
                                              "+refs/heads/*:refs/remotes/origin/*"], {}).returncode != 0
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


def _session_branch(sg, top, at):
    """The session branch of the specs repository at <top>, whose _default is <at>; None where session-branch mode is
    off."""
    mode = sg.sb.mode(top, at["default"] if at else "")
    return mode["branch"] if mode["mode"] == "on" else None


def _session_pr(sg, specs, capped):
    """The url of the open pull request of <specs>' session branch; None where session-branch mode is off, or where
    there is none or it cannot be told: a repository in <capped> (_check_all) is not asked about again."""
    try:
        top, origin = _origin_of(sg, specs)
        if (_common(sg, top), origin["host"], origin["slug"]) in capped:
            return None
        branch = _session_branch(sg, top, _default(sg, top))
    except (sg.NotRun, ValueError):
        return None
    pr = _pull_request(sg, origin, branch)[1] if branch else None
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


def _blocks(text, heading):
    """[(the match of its heading, [{field: value} for each entry])] of the blocks <text> holds, a block opening where
    the pattern <heading> matches and closing at the next line that starts with #. A # comment is no part of a value."""
    found, entries = [], None
    for line in text.split("\n"):
        if line.startswith("#"):
            block, entries = heading.match(line), None
            if block:
                entries = []
                found.append((block, entries))
            continue
        field = _FIELD.match(line)
        if field and entries is not None:
            if field.group(1) == "- ":
                entries.append({})
            if entries:
                entries[-1].setdefault(field.group(2), field.group(3))
    return found


def _word(entry, field):
    """The first word of an entry's <field>, "" where it has none."""
    return (entry.get(field, "").split() or [""])[0]


def _recorded_branches(path, slug):
    """{branch: the command that recorded it} for the repository <slug>, off the blocks of the implementation.md at
    <path> (implementation-format §1). A name outside the safe class is none."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        blocks = _blocks(fh.read(), _BLOCK)
    return {_word(entry, "branch"): "/dev-workflows:" + block.group(2)[1:] for block, entries in blocks
            for entry in entries if _word(entry, "repo") == slug and _op().safe_branch(_word(entry, "branch"))}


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
            branch = _head(sg, where[0])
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


# ---- settle ----

def _planned(sg, op, item):
    """Hold a merged or closed <item> of a plan to a record's rules and to what check prints for one; ValueError says
    which it fails, quoting none of it."""
    if not isinstance(item.get("path"), (str, type(None))):
        raise ValueError("path is not text")
    # A fallback item has no record, so no time, and a command only in the code set.
    op._validated(item if item["path"] else dict(item, command=item.get("command") or "none",
                                                 at="1970-01-01T00:00:00Z"))
    branch, default = item["branch"], item.get("default")
    if not sg.safe_branch(default) or item.get("default_ref") != "origin/" + default:
        raise ValueError("default is not a default branch check prints")
    if branch == default or branch.startswith("session/"):
        raise ValueError("branch is one that always stays")
    if item["state"] == "merged":
        head = item.get("head")
        by_host = item.get("evidence") == "host" and item["pr"] and isinstance(head, str) and _OID.match(head)
        if item.get("merged_into") != default or not (by_host or item.get("evidence") == "git"):
            raise ValueError("it does not show the branch merged")


def _still_recorded(op, item):
    """Whether <item>'s record stands as check read it, pr and url aside, which check fills in; False where it has none
    or the file is gone. ValueError where that path holds anything else, such as the record of a later push."""
    if item["path"] is None or not os.path.lexists(item["path"]):
        return False
    rec = next((r for r in op.read_all()[0] if r["path"] == item["path"]), None)
    if rec is None or any(rec[f] != item[f] for f in op.FIELDS if f not in ("pr", "url")):
        raise ValueError("its record is not the one that was checked")
    return True


def _said(sg, r):
    """What git printed on failing, as one line from its first fatal:, error: or refused-ref line on, hints left out."""
    lines = [line.strip() for line in sg.redact_text(r.stderr.decode("utf-8", "replace")).splitlines()]
    lines = [line for line in lines if line and not line.startswith("hint:")]
    first = next((n for n, line in enumerate(lines) if line.startswith(("fatal:", "error:", "! ["))), 0)
    return " ".join(lines[first:])[:500] or "git exited %d" % r.returncode


def _count(sg, root, base, tip):
    """How many commits <tip> holds that <base> does not."""
    return int(sg.sb.text(sg.sb.git(root, "rev-list", "--count", tip, "--not", base)))


def _holds(sg, root, item):
    """Whether <item>'s merged head can be read here, fetched where it is not: the remote may have deleted the branch
    before its last commit was ever fetched. The fetch writes no ref, and what it brought counts only where it holds
    that very commit."""
    if not sg.sb.rev(root, item["head"]):
        sg._run_capped(sg.CAP, ["git", "-C", root, *FETCH, "--no-write-fetch-head", "origin",
                                "refs/pull/%d/head" % item["pr"]], {})
    return sg.sb.rev(root, item["head"]) is not None


def _judge(sg, root, item):
    """{tip, ahead, kept} for <item>'s local branch: its tip, None where it is not here; how many of its commits the
    merge does not show; and why it must stay, None where every commit of it is merged."""
    tip, ahead, kept = None, 0, None
    try:
        tip = sg.sb.rev(root, "refs/heads/" + item["branch"])
        if tip and item["evidence"] == "host":
            if not _holds(sg, root, item):
                kept = "the merged commit %s cannot be read here, so nothing shows what was merged" % item["head"][:7]
            else:
                ahead = _count(sg, root, item["head"], tip)
                kept = "commits on it that the merged pull request lacks: %d" % ahead if ahead else None
        elif tip and not sg.branch_merged(root, tip, _full(item["default_ref"]))["test"]:
            ahead = _count(sg, root, _full(item["default_ref"]), tip)
            kept = "git does not show it merged into %s" % item["default"]
    except Exception as e:
        kept = "it could not be compared with what was merged: %s" % _reason(e)
    return {"tip": tip, "ahead": ahead, "kept": kept}


def _stopped(sg, root, head):
    """Why nothing in the checkout at <root>, HEAD on <head>, may be moved or deleted; None where nothing says so."""
    busy = sg.sb._in_progress(root)
    if busy and busy["reason"] == "locked":
        return "another git command holds %s" % busy["path"]
    bisect, full = sg.sb.git_paths(root, "BISECT_LOG")[0]
    if busy or os.path.lexists(full):
        return "a git operation is in progress there (%s)" % (busy["path"] if busy else bisect)
    state = sg._load_module("specs_git_state")
    try:
        runs = [run for name in {head, sg._head_branch(root)}  # the second is the form a run's record holds
                for run in sg.open_runs_of(state, state.session_id(), name, root, time.time())]
    except state.NoSession:  # no session, so no run of it
        runs = []
    if runs:
        return "another run of this session is still open there: %s, started %s" % (runs[0][1]["command"],
                                                                                    runs[0][1]["started"])
    return None


def _uncommitted(sg, root, specs):
    """The tracked paths with uncommitted changes, staged or not; in the specs repository (<specs>) session files are
    left out."""
    fields = iter(sg.sb.nul_list(sg.sb.git(root, "status", "--porcelain", "-z", "--untracked-files=no")))
    paths = set()
    for field in fields:
        paths.update([field[3:]] + ([next(fields)] if set("RC") & set(field[:2]) else []))
    return sorted(p for p in paths if not (specs and sg.sb.classify(p)))


def _pull(sg, root, at, on):
    """Bring the local default branch up to origin's, already fetched, by a fast-forward alone: ("created" or
    "fast-forwarded" where it moved while HEAD is elsewhere, else None; why it does not hold origin's, or None). Where
    <on>, HEAD stands on it and git merge --ff-only moves it with the checkout. Else the ref alone moves, before the
    switch, so that git carries a changed file over the commits that matter and not over a stale copy of the branch;
    git fetch moves it, never update-ref, since it refuses a branch any worktree has checked out or is rebasing or
    bisecting. Never git pull, which overwrites an ignored file, and stashes where the user's configuration says so."""
    default, theirs, ref = at["default"], _full(at["default_ref"]), "refs/heads/" + at["default"]
    new, old = sg.sb.rev(root, theirs), sg.sb.rev(root, ref)
    if new is None:
        return None, "%s names no commit here" % at["default_ref"]
    if old is not None and sg.sb.is_ancestor(root, new, old):
        return None, None
    if old is not None and not sg.sb.is_ancestor(root, old, new):
        return None, "%s has diverged from origin's" % default
    if on:
        # Emptied, since a strategy named in either makes git merge drop --ff-only, and no option takes it back.
        r = sg.sb.git(root, "-c", "branch.%s.mergeOptions=" % default, "-c", "pull.twohead=ort", "merge", "--ff-only",
                      "--no-squash", "--no-autostash", "--no-overwrite-ignore", new, check=False)
    else:
        r = sg.sb.git(root, *FETCH, "--no-write-fetch-head", "--no-prune", "--no-auto-maintenance", ".",
                      "%s:%s" % (theirs, ref), check=False)
    if sg.sb.rev(root, ref) != new:
        return None, "%s was not moved: %s" % (default, _said(sg, r))
    if on:
        return None, None
    if old is None:  # its upstream is a configuration, which a container can hold read-only
        sg.sb.git(root, "branch", "--set-upstream-to=" + theirs, default, check=False)
    return "created" if old is None else "fast-forwarded", None


def _move(sg, root, at, switch, unfetched, entry):
    """Pull the default branch and, where <switch>, switch the checkout to it, writing what happened into <entry>;
    <unfetched> says why the fetch before it failed, or is None. A switch is judged by where HEAD stands after it: a
    post-checkout hook's failure is its exit code too."""
    default = at["default"]
    moved, why = _pull(sg, root, at, not switch)
    entry["pull_error"] = "; ".join(x for x in (unfetched, why) if x) or None
    entry["pulled"] = entry["pull_error"] is None
    if switch:
        r = sg.sb.git(root, "switch", "--no-guess", "--no-overwrite-ignore", default, check=False)
        if _head(sg, root) == default:
            entry["switched"] = True
        else:
            entry["stayed"] = "git refused the switch to %s: %s" % (default, _said(sg, r))
            if moved:
                entry["notes"].append("the local %s was %s at origin's commit all the same" % (default, moved))


def _fetch(sg, root, at):
    """Fetch the default branch into at's default_ref, capped: why that failed, or None."""
    try:
        r = sg._run_capped(sg.CAP, ["git", "-C", root, *FETCH, "origin",
                                    "+refs/heads/%s:%s" % (at["default"], _full(at["default_ref"]))], {})
    except OSError as e:  # the call could not start
        return _reason(e)
    return None if r.returncode == 0 else "the fetch did not finish within %d s" % sg.CAP if r.returncode == 124 \
        else _said(sg, r)


def _bring_back(sg, root, at, specs, merged, entry):
    """Move the checkout at <root> as settle does, <merged> holding (item, its _judge) pairs. Whether its merged
    branches may be deleted: False where something stopped the move."""
    head = _head(sg, root)
    entry["stayed"] = _stopped(sg, root, head)
    if entry["stayed"]:
        return False
    switch = head != at["default"]
    if switch:
        own = next((judged for item, judged in merged if item["branch"] == head), None)
        if own is None or own["kept"]:
            entry["stayed"] = ("HEAD is on no branch this command can name" if head is None
                               else "it stands on %s, %s" % (head, "which is not a merged branch" if own is None
                                                             else "which is kept: " + own["kept"]))
            return True
        dirty = _uncommitted(sg, root, specs)
        if dirty:
            entry["stayed"] = "uncommitted changes on %s: %s" % (head, ", ".join(dirty))
            return False
    unfetched = _fetch(sg, root, at)
    # What stands where the lift below stops the move.
    new = sg.sb.rev(root, _full(at["default_ref"]))
    behind = new is None or not sg.sb.is_ancestor(root, new, "refs/heads/" + at["default"])
    entry.update(pulled=not (unfetched or behind),
                 pull_error=unfetched or ("%s was not moved" % at["default"] if behind else None))
    mode = sg.sb.mode(root, at["default"]) if specs else {"mode": "off"}
    if mode["mode"] == "on" and mode["branch"]:
        session = sg._Session(
            sg._load_module("specs_git_lines"), root, mode["branch"], at["default"], _full(at["default_ref"]),
            sg.session_subject(None, "/after-merge"), lambda err: entry["notes"].append(_reason(err)),
            lambda base: entry["notes"].append("%s was created at %s for the session files" % (mode["branch"], base)))
        moved, why = session.wrap(lambda: _move(sg, root, at, switch, unfetched, entry))
        if not moved:
            entry["stayed"] = why
    else:
        _move(sg, root, at, switch, unfetched, entry)
    return entry["stayed"] is None


def _delete(sg, root, item, tip, notes):
    """Delete <item>'s branch, judged at <tip>: (why it is still here, None where it is gone; the command to offer)."""
    branch, force = item["branch"], item["evidence"] == "host"
    where = sg.sb.checked_out_at(root, branch)
    if where:
        return "it is checked out at %s" % where[0], None
    if sg.sb.rev(root, "refs/heads/" + branch) != tip:
        return "it changed while it was being settled", None
    r = sg.sb.git(root, "branch", "-D" if force else "-d", branch, check=False)
    if sg.sb.rev(root, "refs/heads/" + branch):  # not its exit code: git reports a config it could not write
        offer = not force and not sg._d_sees(root, branch)
        return ("git refused to delete it: " + _said(sg, r),
                "git -C %s branch -D %s" % (shlex.quote(root), branch) if offer else None)
    sg._remove_refusal(root, branch)
    if sg.sb.config(root, "branch.%s.merge" % branch):
        notes.append("%s left configuration behind; where .git/config can be written, run git -C %s config "
                     "--remove-section branch.%s" % (branch, shlex.quote(root), branch))
    return None, None


def _settle_repo(sg, op, root, specs, items):
    """settle's entry for the checkout at <root>, whose merged and closed items are <items>, all with one default."""
    entry = {"repo_path": items[0]["repo_path"], "kind": "specs" if specs else items[0]["kind"], "switched": False,
             "stayed": None, "pulled": None, "pull_error": None, "notes": [], "branches": []}
    at = {field: items[0][field] for field in ("default", "default_ref")}
    merged = [(item, _judge(sg, root, item)) for item in items if item["state"] == "merged"]
    go = False
    if merged:
        try:
            go = _bring_back(sg, root, at, specs, merged, entry)
        except Exception as e:
            entry["stayed"] = _reason(e)
    judgements = {id(item): judged for item, judged in merged}
    for item in items:
        got = {"branch": item["branch"], "deleted": False, "kept": None, "ahead": 0, "command": None}
        entry["branches"].append(got)
        try:
            if item["state"] == "closed":
                done = True
                if sg.sb.rev(root, "refs/heads/" + item["branch"]):
                    got["kept"] = "its pull request was closed without merging"
            else:
                judged = judgements[id(item)]
                got.update(kept=judged["kept"], ahead=judged["ahead"])
                if judged["tip"] and not judged["kept"]:
                    if go:
                        got["kept"], got["command"] = _delete(sg, root, item, judged["tip"], entry["notes"])
                        got["deleted"] = got["kept"] is None
                    else:
                        got["kept"] = "nothing is deleted while the checkout cannot be settled"
                done = go and (got["kept"] is None or item["evidence"] == "host" and judged["ahead"] > 0)
        except Exception as e:  # one branch's trouble is its own
            got["kept"], done = _reason(e), False
        try:
            if done and _still_recorded(op, item):
                op.remove(item["path"])
        except Exception as e:
            entry["notes"].append("the record of %s was not removed: %s" % (item["branch"], _reason(e)))
    return entry


def cmd_settle(args):
    try:
        sg, op = _sg(), _op()
        with open(args.plan, encoding="utf-8") as fh:
            plan = json.load(fh)
        if not isinstance(plan, dict) or not isinstance(plan.get("items"), list):
            raise ValueError("--plan holds no JSON of check's")
        try:
            specs = _common(sg, args.specs) if args.specs else None
        except (sg.NotRun, OSError):  # no repository there: an item's kind still says which is specs
            specs = None
    except Exception as e:
        print("after-merge: not run (%s)" % _reason(e), file=sys.stderr)
        return 2
    groups, skipped, repos = {}, [], []
    for item in plan["items"]:
        if not isinstance(item, dict) or item.get("state") not in ("merged", "closed"):
            continue
        name = ""  # quoted once the item is known to be fit to print
        try:
            _planned(sg, op, item)
            name = "%s in %s: " % (item["branch"], item["repo_path"])
            common = _checkout_of(sg, item)[1]
            if sg._origin_head(item["repo_path"]) not in (None, item["default"]):
                raise ValueError("its default branch is another one now")
            _still_recorded(op, item)
            groups.setdefault((os.path.realpath(item["repo_path"]), item["default"]), (common, []))[1].append(item)
        except Exception as e:  # one item's trouble is its own
            path = item.get("path")
            skipped.append({"path": path if isinstance(path, str) else None, "reason": name + _reason(e)})
    for (root, _), (common, items) in groups.items():
        is_specs = common == specs or any(item["kind"] == "specs" for item in items)
        repos.append(_settle_repo(sg, op, root, is_specs, items))
    print(json.dumps({"repos": repos, "skipped": skipped}, indent=2))
    return 0


# ---- pointers and prune ----

DUE = 20  # the removable files of one folder at which a cleanup is worth a pull request
CLEANUP = "cleanup/resume-pointers-"
PR_LIMIT = 1000  # open pull requests read; a repository with more gives no answer


def _now():
    return time.time()


def _specs_of(sg, specs, folders):
    """(the top level of the specs repository <specs>, its origin, its _default, <folders> normalised, each once);
    ValueError where one is unusable."""
    folders = [posixpath.normpath(folder) for folder in folders]
    for folder in folders:
        if not sg.sb.classify(folder + "/dev-workflows/resume/x.md"):
            raise ValueError("a folder given is not one of the specs tree")
    top, origin = _origin_of(sg, specs)
    if not os.path.samefile(top, specs):
        raise ValueError("--specs is not the top level of a repository")
    at = _default(sg, top)
    if at is None:
        raise ValueError(NO_DEFAULT)
    return top, origin, at, list(dict.fromkeys(folders))


def _found(sg, root, at, folders):
    """(the default branch's tip in the refs held, {folder: the paths that can be deleted there})."""
    tip = sg.sb.rev(root, _full(at["default_ref"]))
    return tip, {folder: _removable(sg, root, tip, folder) for folder in folders}


def _pointers_at(sg, root, commit, folder):
    """({name: content} of <folder>'s per-run pointers at <commit>, the legacy file's content or None). A link's
    content is the path it holds, so it is unreadable."""
    def blobs(tree):
        out = {}
        listed = sg.sb.git(root, "ls-tree", "-z", "%s:%s" % (commit, tree), check=False)  # fails where there is none
        for entry in sg.sb.nul_list(listed) if listed.returncode == 0 else []:
            about, name = entry.split("\t", 1)
            _, kind, oid = about.split(" ")
            if kind == "blob" and name.endswith(".md") and not name.startswith("."):
                out[name] = sg.sb.git(root, "cat-file", "blob", oid).stdout.decode("utf-8", "surrogateescape")
        return out

    return blobs(folder + "/dev-workflows/resume"), blobs(folder + "/dev-workflows").get("resume.md")


def _removable(sg, root, tip, folder):
    """The paths of <folder>'s superseded pointers at the commit <tip>, the legacy file among them where it can go."""
    base, age = folder + "/dev-workflows/", None
    files, legacy = _pointers_at(sg, root, tip, folder)
    if legacy is not None:
        # --first-parent: a merge dates what it brought by when the default branch got it.
        dated = sg.sb.text(sg.sb.git(root, "rev-list", "-1", "--first-parent", "--timestamp", tip, "--",
                                     ":(literal)%sresume.md" % base))
        age = int((_now() - int(dated.split()[0])) // 86400) if dated else None
    got = _rp().classify(files, legacy, age)
    return [base + "resume/" + name for name in got["removable"]] + (
        [base + "resume.md"] if got["legacy"] == "removable" else [])


def _pending(sg, origin):
    """(host_answer, the url of an open pull request from a CLEANUP branch of origin's own, or None)."""
    said, got = _gh_json(sg, origin, ["list"], "--state", "open", "--limit", str(PR_LIMIT), "--json",
                         PR_FIELDS + ",headRefName")
    if said != "answered":
        return said, None
    if not isinstance(got, list) or len(got) >= PR_LIMIT or not all(
            _valid_pr(sg, pr, origin["host"]) and isinstance(pr.get("headRefName"), str) for pr in got):
        return "malformed", None
    return said, next((pr["url"] for pr in got if pr["headRefName"].startswith(CLEANUP)
                       and not pr["isCrossRepository"]), None)


def cmd_pointers(args):
    try:
        sg = _sg()
        root, origin, at, folders = _specs_of(sg, args.specs, args.folder)
        _, found = _found(sg, root, at, folders)
        said, url = _pending(sg, origin)
        print(json.dumps({"folders": [{"folder": folder, "count": len(paths), "paths": paths}
                                      for folder, paths in found.items()],
                          "due": [folder for folder, paths in found.items() if len(paths) >= DUE],
                          "pending": url, "host_answer": said}, indent=2))
    except Exception as e:
        print("after-merge: not run (%s)" % _reason(e), file=sys.stderr)
        return 2
    return 0


def _deleting(sg, root, tip, paths, message):
    """A commit on <tip> that deletes <paths> and changes nothing else, on no ref. Its index is a file of its own
    outside the repository, so no checkout is touched; the user's settings may neither split that index into a shared
    part, which would stand in the git directory, nor run a hook on it."""
    alone = ("-c", "core.splitIndex=false", "-c", "core.hooksPath=" + os.devnull)
    with tempfile.TemporaryDirectory(prefix="after-merge-") as folder:
        env = {"GIT_INDEX_FILE": os.path.join(folder, "index")}
        sg.sb.git(root, *alone, "read-tree", tip, env=env)
        sg.sb.git(root, *alone, "update-index", "--force-remove", "-z", "--stdin", env=env,
                  data="".join(path + "\0" for path in paths).encode("utf-8", "surrogateescape"))
        tree = sg.sb.text(sg.sb.git(root, *alone, "write-tree", env=env))
    return sg.sb.commit_tree(root, tree, [tip], message + "\n")


def _cleanup_branches(sg, root):
    """{name: commit} of origin's CLEANUP branches, asked of origin itself."""
    r = sg._run_capped(sg.LS_REMOTE_CAP, ["git", "-C", root, "ls-remote", "origin", "refs/heads/%s*" % CLEANUP], {})
    if r.returncode != 0:
        raise ValueError("origin's branches cannot be read: " + _said(sg, r))
    lines = [line.split("\t") for line in r.stdout.decode("utf-8", "replace").splitlines()]
    return {ref[len("refs/heads/"):]: oid for oid, ref in lines}


def _push_new(sg, root, sha):
    """Push <sha> to origin as a new branch and return its name: today's, or the first -2, -3 after it that neither
    origin nor this repository has. The lease says the branch must not exist, so one made meanwhile is never moved."""
    today = CLEANUP + time.strftime("%Y-%m-%d", time.gmtime(_now()))
    held = _cleanup_branches(sg, root)
    for name in [today] + ["%s-%d" % (today, n) for n in range(2, 100)]:
        if name in held or sg.sb.rev(root, "refs/heads/" + name):
            continue
        r = sg._run_capped(sg.CAP, ["git", "-C", root, "push", "--no-follow-tags", "--recurse-submodules=no",
                                    "--force-with-lease=refs/heads/%s:" % name, "origin",
                                    "%s:refs/heads/%s" % (sha, name)], {})
        if r.returncode != 0:  # the lease lost, or a push cut off after it landed: origin says which
            try:
                held = _cleanup_branches(sg, root)
            except ValueError:
                raise ValueError("whether the push of %s landed cannot be told: %s" % (name, _said(sg, r)))
            if name not in held:
                raise ValueError("%s was not pushed: %s" % (name, _said(sg, r)))
            if held[name] != sha:
                continue
        if sg.sb.rev(root, "refs/heads/" + name):  # git's record of the push, where a mirror's mapping puts it there
            sg.sb.git(root, "update-ref", "-d", "refs/heads/" + name, sha)
        return name
    raise ValueError("no name is free for the branch")


def _open(sg, origin, base, branch, title, body):
    """(number, url) of the pull request opened from <branch>, or one that stands though gh's call failed."""
    r = _gh(sg, origin, ["create"], "--base", base, "--head", branch, "--title", title, "--body", body)
    for line in r.stdout.decode("utf-8", "replace").splitlines() if r.returncode == 0 else []:
        url = _PR_URL.match(line.strip())
        if url:
            return int(url.group(2)), line.strip()
    pr = _pull_request(sg, origin, branch)[1]
    if pr and pr["state"] == "OPEN":
        return pr["number"], pr["url"]
    raise ValueError("%s was pushed, but its pull request was not opened: %s" % (branch, _said(sg, r)))


def cmd_prune(args):
    try:
        sg = _sg()
        root, origin, at, folders = _specs_of(sg, args.specs, args.folder)
    except Exception as e:
        print("after-merge: not run (%s)" % _reason(e), file=sys.stderr)
        return 2
    got = {"branch": None, "pr": None, "url": None, "error": None}
    try:
        unfetched = _fetch(sg, root, at)
        if unfetched:
            raise ValueError("%s could not be fetched, so nothing was pushed: %s" % (at["default"], unfetched))
        tip, found = _found(sg, root, at, folders)
        paths = [path for some in found.values() for path in some]
        if not paths:
            raise ValueError("no resume pointer there can be deleted")
        said, url = _pending(sg, origin)
        if said != "answered":
            raise ValueError("whether a cleanup pull request is open cannot be told: %s" % said)
        if url:
            raise ValueError("a cleanup pull request is open already: %s" % url)
        title = "chore: remove %d superseded resume pointers" % len(paths)
        body = "Each file was read by a later resume pointer of its folder, which carries what was still open.\n\n"
        body += "".join("- `%s`: %d\n" % (folder, len(some)) for folder, some in found.items() if some)
        got["branch"] = _push_new(sg, root, _deleting(sg, root, tip, paths, title))
        got["pr"], got["url"] = _open(sg, origin, at["default"], got["branch"], title, body)
    except Exception as e:
        got["error"] = _reason(e)
    print(json.dumps(got, indent=2))
    return 0


# ---- next ----

_SCAN = re.compile(r"## [0-9]{4}-[0-9]{2}-[0-9]{2} \u2014 /security-workflows:scan\b")  # that command's step 7.3


def _texts(sg, root, commits, path):
    """What the file <path> holds at each of <commits> that has it."""
    blobs = [sg.sb.blob(root, commit, path) for commit in commits]
    return [sg.sb.git(root, "cat-file", "blob", blob).stdout.decode("utf-8", "replace") for blob in blobs if blob]


def _all_blocks(texts, heading):
    """_blocks of <texts> as one append-only file, a block that several of them hold taken once."""
    found = []
    for text in texts:
        for block, entries in _blocks(text, heading):
            if not any(block.string == b.string and entries == e for b, e in found):
                found.append((block, entries))
    return found


def _stands_at(block, entries):
    """Where implementation-format §5 (Latest, earlier and earliest) puts a block: at the at: its entries share, else
    at the earliest instant its heading's date can name anywhere. ValueError where that date is none."""
    said = {entry.get("at", "") for entry in entries}
    if len(said) == 1 and _op()._AT.match(min(said)):
        try:
            return datetime.datetime.strptime(min(said), "%Y-%m-%dT%H:%M:%SZ")
        except ValueError:  # it names no real time, so the block has no instant
            pass
    return datetime.datetime.strptime(block.group(1), "%Y-%m-%d") - datetime.timedelta(hours=14)


def _built(texts, slug):
    """The commit the latest implementation.md block naming <slug> records, as it is written; None where no block
    does, or where the latest cannot be told."""
    blocks = [(block, entries) for block, entries in _all_blocks(texts, _BLOCK)
              if any(_word(entry, "repo") == slug for entry in entries)]
    try:
        at = [_stands_at(block, entries) for block, entries in blocks]
    except (ValueError, OverflowError):
        return None
    if not blocks:
        return None
    last = max(range(len(blocks)), key=lambda n: (at[n], n))  # of two at one point, the one further down
    return [_word(entry, "commit") for entry in blocks[last][1] if _word(entry, "repo") == slug][-1]


def _conformed(text, slug):
    """The commits a _conformance.md's Code checked names for <slug> (conformance-format §2: <slug> at <ref> @
    <commit>, a line per repository), "" standing for one that a line naming <slug> does not give so."""
    found, here = [], False
    for line in text.split("\n"):
        if line.startswith("## "):
            break
        field = re.match(r"- \*\*([^*]+):\*\*", line)
        if field:
            here = field.group(1) == "Code checked"
        if here and slug in (word.strip("`,;:") for word in line.split()):
            commit = re.search(r"(?:^|[\s`])%s`? at \S+ @ `?([0-9a-f]+)\b" % re.escape(slug), line)
            found.append(commit.group(1) if commit else "")
    return found


@contextlib.contextmanager
def _writing_nowhere(sg, root):
    """While this stands, what git writes goes to a scratch object store beside <root>'s own, which it still reads: a
    merge-tree writes the objects of its merge (implementation-format §5, On a read-only mount)."""
    own = sg.sb.text(sg.sb.git(root, "rev-parse", "--path-format=absolute", "--git-path", "objects"))
    names = ("GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES")
    saved = {name: os.environ.get(name) for name in names}
    with tempfile.TemporaryDirectory(prefix="after-merge-") as scratch:
        # Quoted, since git splits the list of alternates at each colon.
        os.environ.update(zip(names, (scratch, '"%s"' % own.replace("\\", "\\\\").replace('"', '\\"'))))
        try:
            yield
        finally:
            for name, value in saved.items():
                if value is None:
                    os.environ.pop(name, None)
                else:
                    os.environ[name] = value


def _named(sg, root, commit):
    """The commit a file records as <commit>, or None: it is outside a commit's shape (implementation-format §5, A
    recorded branch name), not here, or short for several. A ref can bear such a name, and is none."""
    found = sg.sb.rev(root, commit) if re.fullmatch(r"[0-9a-f]{4,64}", commit) else None
    return found if found and found.startswith(commit) else None


def _ran_on(sg, root, built, checked):
    """True where the commit <checked> holds the work of the commit <built>, False where it is an ancestor of it, so
    older code, None where git shows neither."""
    built, checked = _named(sg, root, built), _named(sg, root, checked)
    if not built or not checked:
        return None
    if sg.sb.is_ancestor(root, built, checked):
        return True
    if sg.sb.is_ancestor(root, checked, built):
        return False
    try:
        test = sg.branch_merged(root, built, checked)["test"]
    except sg.NotRun:  # no common history
        return None
    if test in (3, 4):
        # Both compare the branch's net change, which hides a commit that undid part of an earlier one: a squash made
        # before it then seems to hold it. So <built>'s own change must add nothing either.
        own = sg.sb.git(root, "merge-tree", "--write-tree", "--merge-base=%s^" % built, checked, built, check=False)
        tree = sg.sb.text(sg.sb.git(root, "rev-parse", checked + "^{tree}"))
        return True if own.returncode == 0 and sg.sb.text(own).splitlines()[:1] == [tree] else None
    return True if test else None


def _answer(sg, root, built, checked):
    """run, not-run or unknown for the commits <checked> that a check's record names, against _built's."""
    if built is None:
        return "unknown"
    ran = [_ran_on(sg, root, built, commit) for commit in checked]
    return "run" if True in ran else "unknown" if None in ran else "not-run"


def _open_pointers(sg, root, commits, folder):
    """next's open_pointers for <folder>, at the default branch's commit and then the session branch's."""
    files, legacy = {}, None
    for n, commit in enumerate(commits):
        source = "session" if n else "default"
        here, old = _pointers_at(sg, root, commit, folder)
        for name, text in here.items():
            files.setdefault(name, (source, text))
        if legacy is None and old is not None:
            legacy = (source, old)
    got = _rp().classify({name: text for name, (_, text) in files.items()}, legacy and legacy[1], None)
    found = [("resume.md", legacy)] if got["legacy"] == "open" else []
    return [{"name": name, "source": source, "text": text}
            for name, (source, text) in found + [(name, files[name]) for name in got["open"]]]


def cmd_next(args):
    try:
        sg = _sg()
        specs, _, at, folders = _specs_of(sg, args.specs, [args.folder, args.unit_folder])
        folder, unit = folders[0], folders[-1]
        session = _session_branch(sg, specs, at)
        refs = [_full(at["default_ref"])]
        refs += ["refs/heads/" + session, "refs/remotes/origin/" + session] if session else []
        commits = [commit for commit in (sg.sb.rev(specs, ref) for ref in refs) if commit]
        slug = args.repo_slug.rpartition("/")[2]  # what the files record: components §1's repo-slug
        if not slug:
            raise ValueError("--repo-slug names no repository")
        built = _built(_texts(sg, specs, commits, unit + "/implementation.md"), slug)
        conformed = [commit for text in _texts(sg, specs, commits, unit + "/_conformance.md")
                     for commit in _conformed(text, slug)]
        scanned = [_word(entry, "commit")
                   for _, entries in _all_blocks(_texts(sg, specs, commits, unit + "/_security.md"), _SCAN)
                   for entry in entries if _word(entry, "repo") == slug and _word(entry, "kind").rstrip(",") == "scan"]
        with _writing_nowhere(sg, args.repo_path):
            got = {"conformance": _answer(sg, args.repo_path, built, conformed),
                   "scan": _answer(sg, args.repo_path, built, scanned)}
        print(json.dumps(dict(got, open_pointers=_open_pointers(sg, specs, commits, folder)), indent=2))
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
    settling = sub.add_parser("settle", allow_abbrev=False, help="bring the repositories of merged pull requests back")
    settling.add_argument("--plan", required=True)
    settling.add_argument("--specs")
    settling.set_defaults(func=cmd_settle)
    for verb, func, what in (("pointers", cmd_pointers, "count the superseded resume pointers"),
                             ("prune", cmd_prune, "open a pull request that deletes them")):
        pointing = sub.add_parser(verb, allow_abbrev=False, help=what)
        pointing.add_argument("--specs", required=True)
        pointing.add_argument("--folder", action="append", required=True)
        pointing.set_defaults(func=func)
    following = sub.add_parser("next", allow_abbrev=False, help="the checks a merged unit missed, and what is open")
    for flag in ("--specs", "--folder", "--unit-folder", "--repo-slug", "--repo-path"):
        following.add_argument(flag, required=True)
    following.set_defaults(func=cmd_next)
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
if say.get("fail"):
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
    else:
        r = _cli(tmp, *args, **kw)
    if r.returncode != 0:
        raise AssertionError("%s exited %d: %s" % (args[0], r.returncode, r.stderr))
    return json.loads(r.stdout)


def _check(tmp, *args, **kw):
    return _json(tmp, "check", *args, **kw)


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

    _git(tmp, api, "tag", "origin/main", branch)
    check(state(fail=True) == ("none", "git"), "a tag of the default ref's name shows nothing merged")
    _git(tmp, api, "tag", "-d", "origin/main")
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


def _planning(repo, head, **kw):
    """The item check prints for pull request 7 of FEAT merged at <head>, or by git's word alone where that is None,
    <kw> laid over it; its record is written."""
    name = os.path.basename(repo)
    rec = _rec(repo_path=repo, slug="acme/" + name, owner_repo="acme/" + name, pr=7, url=URL % (name, 7))
    rec.update({k: v for k, v in kw.items() if k in rec})
    return dict(rec, **dict({"path": _op().write(rec), "state": "merged", "evidence": "host" if head else "git",
                             "host_answer": "answered" if head else "no-answer", "head": head, "merged_into": "main",
                             "default": "main", "default_ref": "origin/main", "above": False, "offline": False}, **kw))


def _settle(tmp, *items, specs=None, **kw):
    _write(os.path.join(tmp, "plan.json"), json.dumps({"items": items}))
    return _json(tmp, "settle", "--plan", os.path.join(tmp, "plan.json"), *(["--specs", specs] if specs else []), **kw)


def _worded(entry):
    """A repo's entry with "" for each reason that is null, so that a check can look for a word in it."""
    return dict(entry, stayed=entry["stayed"] or "", pull_error=entry["pull_error"] or "",
                branches=[dict(b, kept=b["kept"] or "") for b in entry["branches"]])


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
    check(s == {"repo_path": repo, "kind": "code", "switched": True, "stayed": "", "pulled": True, "pull_error": "",
                "notes": [], "branches": [{"branch": FEAT, "deleted": True, "kept": "", "ahead": 0,
                                           "command": None}]}, "a repo's entry has its shape")
    check(len(_lines(tmp, "ssh.log")) == calls + 1, "a repository is pulled once, and nothing else is asked of it")
    s, b, on, tip, rec = settle(repo, head)
    check((on, s["switched"], s["pulled"], b["deleted"], b["kept"], rec) == ("main", False, True, False, "", False),
          "a branch already gone takes its record with it, and a checkout on the default is pulled")

    repo, head = _merged(tmp, "later", extra=1)
    s, b, on, tip, rec = settle(repo, head)
    check((on, b["deleted"], b["ahead"], bool(b["kept"]), bool(tip), rec, FEAT in s["stayed"])
          == (FEAT, False, 1, True, True, False, True),
          "a commit made after the merge keeps the branch and the checkout on it")
    _git(tmp, repo, "checkout", "-q", "main")
    s, b, on, tip, rec = settle(repo, head)
    check((s["pulled"], b["deleted"], b["ahead"], bool(tip)) == (True, False, 1, True), "and keeps it from main too")

    repo, head = _merged(tmp, "pullref")
    bare = os.path.join(tmp, "remote", "acme", "pullref.git")
    there = _out(tmp, bare, "commit-tree", "-p", head, "-m", "theirs", head + "^{tree}")
    s, b, on, tip, rec = settle(repo, there)
    check((on, b["deleted"], bool(b["kept"]), b["ahead"], bool(tip), rec) == (FEAT, False, True, 0, True, True),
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
    check((on, s["switched"], s["pulled"], b["deleted"], "feat/other" in s["stayed"], _read(repo, "a.txt"))
          == ("feat/other", False, None, True, True, "changed\n"), "another branch is never left, and nothing pulled")
    _git(tmp, repo, "checkout", "-q", "--detach")
    s = settle(repo, head)[0]
    check(bool(s["stayed"]) and s["pulled"] is None, "nor is a detached HEAD")

    repo, head = _merged(tmp, "dirty")
    for name, how in (("an uncommitted change", ()), ("a staged one", ("add", "a.txt"))):
        _write(os.path.join(repo, "a.txt"), "changed\n")
        if how:
            _git(tmp, repo, *how)
        s, b, on, tip, rec = settle(repo, head)
        check((on, s["pulled"], b["deleted"], bool(tip), rec, "a.txt" in s["stayed"], _read(repo, "a.txt"))
              == (FEAT, None, False, True, True, True, "changed\n"), name + " stops the switch, and is named")

    repo, head = _merged(tmp, "busy")
    _git(tmp, repo, "checkout", "-q", "main")
    main = _out(tmp, repo, "rev-parse", "main")
    for start, stop in ((("merge", "-q", "--no-ff", "--no-commit", FEAT), ("merge", "--abort")),
                        (("bisect", "start"), ("bisect", "reset"))):
        _git(tmp, repo, *start)
        s, b, on, tip, rec = settle(repo, head)
        check((s["pulled"], b["deleted"], bool(tip), rec, "in progress" in s["stayed"],
               _out(tmp, repo, "rev-parse", "main")) == (None, False, True, True, True, main),
              "a %s in progress: nothing moves" % start[0])
        _git(tmp, repo, *stop)

    repo, head = _merged(tmp, "trees")
    _git(tmp, repo, "branch", "feat/two", FEAT)
    other = os.path.join(tmp, "trees-main")
    _git(tmp, repo, "worktree", "add", "-q", other, "main")
    gone = _planning(repo, head, branch="feat/gone")
    s, b, on, tip, rec = settle(repo, head, _planning(repo, head, branch="feat/two"), gone)
    check((on, s["switched"], s["pulled"], other in s["pull_error"], bool(b["kept"]), bool(tip), rec,
           "main" in s["stayed"]) == (FEAT, False, False, True, True, True, True, True)
          and not s["branches"][1]["deleted"] and os.path.exists(gone["path"]),
          "the default branch in another worktree: git's refusal is reported, and nothing deleted")
    s, b, on, tip, rec = settle(other, head, slug="acme/trees", owner_repo="acme/trees")
    check((s["pulled"], b["kept"], bool(tip), rec) == (True, "it is checked out at " + repo, True, True),
          "a branch checked out in another worktree is kept, and the worktree named")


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
    check(settle(link, head, slug="acme/tags", owner_repo="acme/tags")[0]["repo_path"] == link,
          "a repo is named as the plan names it")
    _git(tmp, repo, "checkout", "-qb", FEAT, head)
    got = _settle(tmp, dict(_planning(repo, head, branch="feat/two"), path=None),
                  _planning(link, head, slug="acme/tags", owner_repo="acme/tags"))["repos"]
    check([(g["repo_path"], g["switched"], len(g["branches"])) for g in got] == [(repo, True, 2)],
          "a checkout spelled two ways is one repo, named as first spelled")


def group_fetches(tmp):
    """after-merge.py's fetches: a configured mapping moves no local ref, and pruning spares local ones."""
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
    check(there == {"refs/remotes/origin/" + x for x in ("HEAD", "main", FEAT)},
          "and prunes the refs of branches origin deleted")

    unread = _out(tmp, bare, "commit-tree", "-p", head, "-m", "theirs", head + "^{tree}")
    _git(tmp, bare, "update-ref", "refs/pull/7/head", unread)
    s = _settle(tmp, dict(item, head=unread))["repos"][0]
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

    _no_records()
    outer = _clone(tmp, "outer")
    _clone(tmp, "inner")
    _git(tmp, outer, "submodule", "--quiet", "add", "git@github.com:acme/inner.git", "inner")
    _git(tmp, outer, "config", "fetch.recurseSubmodules", "true")
    _op().write(_rec(repo_path=outer, slug="acme/outer", owner_repo="acme/outer"))
    calls = len(_lines(tmp, "ssh.log"))
    _check(tmp)
    check(len(_lines(tmp, "ssh.log")) == calls + 1, "no fetch reaches into a submodule")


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

    repo, head = _merged(tmp, "diverged")
    _git(tmp, repo, "checkout", "-q", "main")
    _commit(tmp, repo, "mine")
    main = _out(tmp, repo, "rev-parse", "main")
    _git(tmp, repo, "checkout", "-q", FEAT)
    s, b, rec = run(repo, head)
    check((on(repo), s["switched"], s["pulled"], bool(s["pull_error"]), _out(tmp, repo, "rev-parse", "main"))
          == ("main", True, False, True, main), "a diverged default is left alone")
    check(b["deleted"] and not rec, "and the branch goes all the same, held by the merged head")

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
          and b["command"] == "git -C %s branch -D %s" % (shlex.quote(repo), FEAT),
          "git's evidence never force-deletes: the command is offered")
    _git(tmp, repo, "merge", "-q", "--no-ff", "-m", "merge", FEAT)
    _git(tmp, repo, "push", "-q", "origin", "main")
    s, b, rec = run(repo, None)
    check((b["deleted"], stands(repo), rec) == (True, False, False), "what branch -d takes is deleted")
    repo, head = _merged(tmp, "gitlater", extra=1)
    _git(tmp, repo, "push", "-qu", "origin", FEAT)  # branch -d alone would take it: its upstream holds it
    _git(tmp, repo, "checkout", "-q", "main")
    s, b, rec = run(repo, None)
    check((b["deleted"], stands(repo), rec, b["command"]) == (False, True, True, None) and b["ahead"] == 2,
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
           dict(bare, default_ref="refs/heads/" + FEAT), dict(bare, head=None), dict(bare, head="--all"),
           dict(bare, evidence="guess"), dict(bare, pr=None), dict(bare, merged_into="develop"), dict(bare, path=3),
           dict(bare, repo_path="/nowhere"), dict(bare, slug="acme/other"), dict(bare, path=outside), replaced]
    got = _settle(tmp, *bad, _planning(locked, at), "text", {"state": "merged"}, fine)
    check(len(got["skipped"]) == len(bad) + 1 and all(x["reason"] for x in got["skipped"])
          and got["skipped"][-2]["reason"].startswith("feat/again in %s: " % good)
          and "upload-pack" not in json.dumps(got["skipped"]) and os.path.exists(outside)
          and os.path.exists(replaced["path"]) and all(stands(good, x) for x in ("main", "session/me", "develop")),
          "an item check would not print, or whose record is another now, is skipped and named")
    check([(r["repo_path"], bool(r["stayed"]), r["branches"][0]["deleted"]) for r in got["repos"]]
          == [(locked, True, False), (good, False, True)], "one repository's trouble stops no other")

    _no_records()
    _git(tmp, good, "branch", FEAT, head)
    calls = len(_lines(tmp, "ssh.log"))
    states = [_planning(good, None, branch="feat/%s" % n, state=n, evidence="host")
              for n in ("open", "none", "merged-elsewhere")]
    closed = _planning(good, None, state="closed", evidence="host", merged_into=None)
    got = _settle(tmp, closed, *states)
    check([(b["branch"], b["deleted"], bool(b["kept"])) for r in got["repos"] for b in r["branches"]]
          == [(FEAT, False, True)] and stands(good) and not os.path.exists(closed["path"]),
          "closed: the record gone, the branch kept")
    check(all(os.path.exists(i["path"]) for i in states) and len(_lines(tmp, "ssh.log")) == calls,
          "any other state changes nothing, and none of them pulls")

    repo, head = _merged(tmp, "whole")
    op.write(_rec(repo_path=repo, slug="acme/whole", owner_repo="acme/whole", pr=7))
    _gh_says(tmp, _pr(7, FEAT, repo="whole", headRefOid=head))
    got = _settle(tmp, *[i for i in _check(tmp)["items"] if i["branch"] == FEAT])
    check(got["repos"][0]["branches"][0]["deleted"] and got["skipped"] == [], "check's own items are settled")
    repo, head = _merged(tmp, "loggedout")
    _no_records()
    op.write(_rec(repo_path=repo, slug="acme/loggedout", owner_repo="acme/loggedout", pr=7))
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
    state.save("session-1", "/specify", state.new("/specify", session="session-1", top=repo, branch=FEAT, stage="done",
                                                  started_by_script=True))
    _git(tmp, repo, "restore", cost)  # nothing else in the way
    s, on, rec = run(repo, head)
    check((on, "/specify" in s["stayed"], s["branches"][0]["deleted"], rec) == (FEAT, True, False, True),
          "an open run's checkout is not moved")
    s, on, rec = run(repo, head, CLAUDE_CODE_SESSION_ID="session-2")
    check((on, s["branches"][0]["deleted"]) == ("main", True), "another session's run is not this one's")

    def session_mode(repo):
        _git(tmp, repo, "config", "user.initials", "me")
        _git(tmp, repo, "config", "workflows.sessionBranch", "true")

    repo, head = specs_repo("mode", conflict=True)
    session_mode(repo)
    s, on, rec = run(repo, head)
    check((on, s["pulled"], s["branches"][0]["deleted"], kept(repo), theirs in _read(repo, cost))
          == ("main", True, True, True, True), "session-branch mode lifts the overlay and puts it back")
    check(ours.strip() in _out(tmp, repo, "show", "session/me:" + cost), "the session branch stands and holds it")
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
    """after-merge.py pointers and prune, on real repositories."""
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
        return _json(tmp, "pointers", "--specs", specs, *[x for f in (one, two, "specifications/no")
                                                          for x in ("--folder", f)], patch=later % (temp, born, age))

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
        """prune's JSON, and what it pushed; the checkout must be as it was."""
        before, held = state(), remote()
        got = _json(tmp, "prune", "--specs", specs, *[x for f in folders or (one, two) for x in ("--folder", f)],
                    patch=later % (temp, born, 14) + patch)
        if state() != before:
            raise AssertionError("prune touched the checkout: %r" % (got,))
        return got, {k: v for k, v in remote().items() if held.get(k) != v}

    _gh_says(tmp)
    got = pointers()
    gone = {f: ["%s/dev-workflows/resume/%s" % (f, n) for n in names[:-1]] for f in (one, two)}
    gone[one].append(one + "/dev-workflows/resume.md")
    check([(f["folder"], f["count"], sorted(f["paths"])) for f in got["folders"]]
          == [(one, 20, sorted(gone[one])), (two, 19, sorted(gone[two])), ("specifications/no", 0, [])],
          "the default branch's pointers are read, a listed link among them, never the checkout's")
    check((got["due"], got["pending"], got["host_answer"]) == ([one], None, "answered"), "the threshold is 20")
    check([f["count"] for f in pointers(13)["folders"]] == [0, 19, 0], "a legacy file of 13 days holds its folder back")

    # HEAD's hooks and a sharing index must make no difference.
    for name in ("pre-commit", "commit-msg", "post-index-change"):
        hook = os.path.join(specs, ".git", "hooks", name)
        _write(hook, "#!/bin/sh\necho ran >> \"$HOME/hooks.log\"\nexit 1\n", 0o755)
    _git(tmp, specs, "-c", "core.hooksPath=/dev/null", "config", "core.splitIndex", "true")
    got, pushed = prune()
    check(got == {"branch": day, "pr": 77, "url": URL % ("specs", 77), "error": None} and list(pushed) == [day],
          "one branch is pushed and its pull request opened")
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
real = m._sg()._run_capped
def run(seconds, argv, env):
    if "push" in argv and not os.path.exists(%r):
        open(%r, "w").close()
        real(9, ["git", "-C", %r, "update-ref", "refs/heads/%s-2", "main"], {})
    return real(seconds, argv, env)
m._sg()._run_capped = run
""" % (os.path.join(tmp, "raced"), os.path.join(tmp, "raced"), bare, day)
    got, pushed = prune(race)
    check(got["branch"] == day + "-3" and set(pushed) == {day + "-2", day + "-3"} and pushed[day + "-2"] == tip,
          "a taken name is passed over, and so is one taken while it pushes")
    _git(tmp, specs, "config", "remote.origin.fetch", "+refs/heads/*:refs/heads/*")
    _git(tmp, specs, "branch", day + "-4", "main")
    check(prune()[0]["branch"] == day + "-5", "a local branch keeps its name, and a mirror's mapping makes none")
    lost = """
real = m._sg()._run_capped
def run(seconds, argv, env):
    r = real(seconds, argv, env)
    r.returncode = 124 if "push" in argv else r.returncode
    return r
m._sg()._run_capped = run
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
        check((got["due"], got["pending"], got["host_answer"]) == ([one], None, why), "gh %s: pointers says so" % why)
        got, pushed = prune()
        check((got["branch"], pushed) == (None, {}) and why in got["error"], "and prune pushes nothing")
    _gh_says(tmp)
    got, pushed = prune("", "specifications/no")
    check((got["branch"], pushed, bool(got["error"])) == (None, {}, True), "nothing removable, nothing pushed")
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
        r = _cli(tmp, "prune", "--specs", specs, "--folder", folder)
        check((r.returncode, r.stdout, r.stderr.count("\n")) == (2, "", 1), "the folder %r is refused" % folder)


def group_next(tmp):
    """after-merge.py next, on real repositories."""
    _tools(tmp)
    specs, api = _clone(tmp, "specs"), _clone(tmp, "api")
    prd = "specifications/PRD-PRD-12-orders"
    unit, resume = prd + "/EPIC-PRD-12-3-intake", prd + "/dev-workflows/resume/"

    def made(*names, text="x\n"):
        for name in names:
            _write(os.path.join(api, name), text)
        _git(tmp, api, "add", "-A")
        _git(tmp, api, "commit", "-qm", "work")
        return _out(tmp, api, "rev-parse", "HEAD")

    # The unit's branch: the recorded commit, then a review commit; both are squashed onto a main that has moved.
    before = _out(tmp, api, "rev-parse", "HEAD")
    _git(tmp, api, "checkout", "-qb", FEAT)
    impl, review = made("a.txt", "b.txt"), made("c.txt")
    _git(tmp, api, "checkout", "-qb", "undo", impl)
    _git(tmp, api, "rm", "-q", "b.txt")
    _git(tmp, api, "commit", "-qm", "undo")
    undo = _out(tmp, api, "rev-parse", "HEAD")
    _git(tmp, api, "checkout", "-q", "main")
    beside = made("other")
    _git(tmp, api, "merge", "-q", "--squash", FEAT)
    squash, rewritten = made("a.txt"), made("a.txt", text="y\n")
    _git(tmp, api, "checkout", "-q", "--orphan", "alone")
    alone = made("alone")
    _git(tmp, api, "checkout", "-q", "main")
    _git(tmp, api, "branch", "-q", "-D", FEAT, "undo")
    _git(tmp, api, "tag", "deadbee", squash)

    def state(repo):
        return (_out(tmp, repo, "for-each-ref"), _out(tmp, repo, "count-objects", "-v"),
                _files(os.path.join(repo, ".git")))

    untouched = state(api)

    def block(commit, repo="api", at=None, day="2026-12-10"):
        return ("## %s \u2014 /implement\n- repo:    %s\n  branch:  %s\n  base:    main\n  commit:  %s\n"
                "  pushed:  false            # local only\n%s\n"
                % (day, repo, FEAT, commit[:7], "  at:      %s\n" % at if at else ""))

    def scanned(commit, kind="scan", repo="api"):
        return ("## 2026-12-10 \u2014 /security-workflows:scan\n- repo:     %s\n  commit:   %s\n"
                "  kind:     %s, role dev\n  raised:   none\n\n" % (repo, commit[:7], kind))

    def checked(*lines):
        return ("---\nkey: PRD-12-3\n---\n# Conformance: PRD-12-3\n\n- **Not traced:** api at main @ %s\n"
                "- **Code checked:** %s\n\n## Satisfied\n\n- api at main @ %s\n"
                % (squash, "\n  ".join(lines), squash))

    def put(files, *push):
        """Make <files>, {path: text or None}, what the checked-out branch holds of the unit, and push it."""
        shutil.rmtree(os.path.join(specs, "specifications"), ignore_errors=True)
        for path, text in files.items():
            if text is not None:
                _write(os.path.join(specs, path), text)
        _git(tmp, specs, "add", "-A")
        _git(tmp, specs, "commit", "-q", "--allow-empty", "-m", "records")
        _git(tmp, specs, "push", "-q", "origin", *(push or ("main",)))

    def ask(slug="acme/api"):
        return _json(tmp, "next", "--specs", specs, "--folder", prd, "--unit-folder", unit, "--repo-slug", slug,
                     "--repo-path", api)

    def nxt(conf=None, scan=None, record=None):
        put({unit + "/implementation.md": block(impl) if record is None else record,
             unit + "/_conformance.md": conf, unit + "/_security.md": scan})
        got = ask()
        return got["conformance"], got["scan"]

    def at(commit):
        return checked("api at origin/main @ " + commit)

    check(nxt() == ("not-run", "not-run"), "no record: not run")
    check(ask() == ask("api") == {"conformance": "not-run", "scan": "not-run", "open_pointers": []},
          "the slug is the recorded name or OWNER/REPO")
    check(nxt(at(impl), scanned(impl)) == ("run", "run"), "checked at the implementation commit")
    check(nxt(at(review), scanned(before) + scanned(review)) == ("run", "run"), "or after it, by any scan")
    check(nxt(at(before), scanned(before)) == ("not-run", "not-run"), "a check of older code does not count")
    check(nxt(at("0123456"), scanned("0123456")) == ("unknown", "unknown"), "a commit this clone lacks is unknown")
    check(nxt(None, scanned("deadbee") + scanned(before))[1] == "unknown", "a tag named like a commit is none")
    check(nxt(None, scanned(impl, "import") + scanned(impl, "verify"))[1] == "not-run", "an import is not a scan")
    check(nxt(checked("web at feat/api @ " + impl), scanned(impl, repo="web")) == ("not-run", "not-run"),
          "nor is a check of another repository, or a commit named outside Code checked")
    check(nxt(checked("web at feat/api @ " + before, "api at %s @ %s" % (FEAT, impl)))[0] == "run",
          "one line per repository")
    check(nxt(checked("api, by hand"))[0] == "unknown", "a line that names the repository and no commit is unknown")

    check(nxt(at(squash), scanned(squash)) == ("run", "run"), "a check of the squash commit ran on the work")
    check(nxt(at(beside), scanned(rewritten)) == ("unknown", "unknown"),
          "one of main before the squash, or after a rewrite of its lines, is unknown")
    check(nxt(at(alone))[0] == "unknown", "so is one with no history in common")
    check(nxt(at(squash), None, block(undo))[0] == "unknown", "main without the unit's last change does not hold it")

    late, early = block(impl, at="2026-12-09T12:00:00Z  # UTC"), block(before)
    check(nxt(at(before), None, late + early)[0] == "not-run", "the latest block is the one of the latest instant")
    check(nxt(at(before), None, late.replace("T12", "T25") + early)[0] == "run", "an impossible instant is none")
    check(nxt(at(before), None, early + block(impl, "web", day="2026-12-11"))[0] == "run",
          "another repository's is not it")
    for name, record in (("no block names the repository", block(impl, "web")), ("no block", "# Implementation\n"),
                         ("a block's date is none", block(impl, day="2026-12-99"))):
        check(nxt(at(impl), None, record) == ("unknown", "unknown"), "unknown where " + name)
    check(nxt(at(impl), None, block("--all")) == ("unknown", "not-run"),
          "a recorded commit of no commit's shape is none")
    check(_named(None, api, "--all") is None, "and git is never given it")

    legacy = _pointer(at="2026-12-01T10:00:00Z")
    records = {unit + "/implementation.md": block(before) + block(impl), prd + "/dev-workflows/resume.md": legacy,
               resume + "1.md": _pointer(), resume + "2.md": _pointer("1.md"),
               resume + "3.md": _pointer(without="Read")}
    put(records)
    got = ask()["open_pointers"]
    check(got == [{"name": "resume.md", "source": "default", "text": legacy},
                  {"name": "2.md", "source": "default", "text": _pointer("1.md")}],
          "the default branch's open pointers")
    _git(tmp, specs, "checkout", "-qb", "session/tt")
    more = {resume + "2.md": _pointer("1.md", at="2026-12-21T10:00:00Z"),
            resume + "4.md": _pointer("resume.md (2026-12-01T10:00:00Z)"),
            prd + "/dev-workflows/resume.md": _pointer(at="2026-12-22T10:00:00Z"),
            unit + "/implementation.md": block(before), unit + "/_conformance.md": at(impl),
            unit + "/_security.md": scanned(before)}
    put(dict(records, **more), "session/tt")
    # Another clone's commit, which only origin's copy of the session branch holds.
    put(dict(records, **more, **{resume + "5.md": _pointer("4.md")}), "session/tt")
    _git(tmp, specs, "reset", "-q", "--hard", "HEAD~1")
    _git(tmp, specs, "checkout", "-q", "main")
    check(ask()["open_pointers"] == got, "a session branch is not read where the mode is off")
    _git(tmp, specs, "config", "user.initials", "tt")
    _git(tmp, specs, "config", "workflows.sessionBranch", "true")
    got = ask()
    check([(p["name"], p["source"], p["text"]) for p in got["open_pointers"]]
          == [("2.md", "default", _pointer("1.md")), ("5.md", "session", _pointer("4.md"))],
          "with it on, its pointers are read beside the default's, whose files come first")
    check((got["conformance"], got["scan"]) == ("run", "not-run"),
          "and so are its records, a block both branches hold being one")
    _git(tmp, specs, "update-ref", "-d", "refs/remotes/origin/session/tt")
    check([p["name"] for p in ask()["open_pointers"]] == ["2.md", "4.md"], "origin's copy may be missing")

    _git(tmp, specs, "config", "workflows.sessionBranch", "false")
    put({unit + "/implementation.md": block(impl), unit + "/_security.md": scanned(rewritten)})
    was = state(specs), _lines(tmp, "ssh.log")
    check(ask()["scan"] == "unknown" and (state(specs), _lines(tmp, "ssh.log")) == was and state(api) == untouched,
          "next writes nothing and reaches no remote")
    for name, bad in (("an absolute folder", {"--folder": "/etc"}), ("one that climbs out", {"--folder": "../x"}),
                      ("an absolute unit folder", {"--unit-folder": "/etc"}),
                      ("an empty slug", {"--repo-slug": "acme/"}),
                      ("one that climbs out", {"--unit-folder": "specifications/../../x"}),
                      ("a path that is no repository", {"--repo-path": tmp})):
        flags = dict({"--specs": specs, "--folder": prd, "--unit-folder": unit, "--repo-slug": "api",
                      "--repo-path": api}, **bad)
        r = _cli(tmp, "next", *[x for flag in flags.items() for x in flag])
        check((r.returncode, r.stdout, r.stderr.count("\n")) == (2, "", 1), name + " is refused")


GROUPS = (group_records, group_record, group_check, group_check_trouble, group_check_records, group_check_fallback,
          group_settle, group_fetches, group_settle_trouble, group_settle_specs,
          group_pointers, group_prune, group_next)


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
