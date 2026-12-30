#!/usr/bin/env python3
"""after-merge.py — the script behind /workflows-core:after-merge.

  after-merge.py record --repo <path> --branch <branch> --kind <specs|code|docs|architecture> --command <command>
                        [--pr <n>] [--url <url>] [--key <KEY>]
  after-merge.py check [--key <KEY>] [--specs <path>] [--cwd <path>]
  after-merge.py settle --plan <file>
  after-merge.py prune --plan <file>
  after-merge.py --selftest [--group <name>]...

Every git call but a fetch, a push, an ls-remote and _listed's one in a treeless clone goes through session-branch.py's
git: a read runs no program the repository's configuration names, a filter driver's among them, and fetches nothing that a
partial clone lacks.

record writes the record of one pushed branch (opened_prs.py, which says where and in what shape). A handoff calls
it after its push; a later record of the same branch of the same origin replaces the earlier one. host and slug are read
from <path>'s origin by specs-git.py's owner_repo_of, never its URL; --url is kept through specs-git.py's redact_url. An
empty --pr, --url or --key counts as not given. specs says whose the key is: the specs repository $SPECS_PATH names, as
opened_prs.py's specs_name gives it, or null where that is no repository's top level. head is the commit that was pushed:
the local branch's, which is what a push sends, or origin's where that one holds it, as it does where the handoff pushed
nothing and an earlier push went further. Origin's alone would not do: in a clone of one branch no push moves that ref.
It is null where neither is here. Neither null fails a record. In a specs handoff made by hand that pushed nothing, a
commit of session files that is here alone is taken for the pushed one: merged by hand without it, the branch reads as
not merged.

The other three are one run of the command. check asks what became of each recorded pull request and what the merged work
left open; settle cleans up; prune opens the pull request that deletes superseded resume pointers. What the run knows is
its plan, a file in the temporary directory (TMPDIR's) that check makes and the next calls read and add to; EMPTY names
its fields. after_merge_report.py puts it in words. check prints {"plan": <the file>, "asks"}, the others {"asks",
"report", "next_step"}: the questions to ask now, the whole report so far, and what the caller needs where it has to find
the next step itself, else null.

check changes nothing but the refs its fetch updates: the default branch's and the recorded branches', and in the specs
repository those of the plugin's branches and the session branch, which can hold a unit's records. No call deletes a
tracking ref but settle, and it the ref of a branch it has finished with. --specs names the specs repository,
$SPECS_PATH where it is not given. The plan's items stand oldest at first. An item is a record, its path included, its
pr and url those of the pull request found, null where the hosting service has none, and the fields below. A record that
names a number is asked about by it. Any other is asked about by its branch's name, which can have had a pull request
before. One whose head holds the record's is this push's. Of the others, one whose merge the record's head was cut from
is passed over, and so is one that had closed when the record was written, give or take five minutes for two clocks: of
a clock that is hours behind, one closed without merging can still be taken for this push's. A number that was closed is
asked about again by the branch's name, by the same tests, since an open or a merged one can have replaced it. A number
is the record's own push's: where the record of a later push could not be written, the earlier one stands and speaks for
its own push alone, and settle keeps the branch for the commits that are on no default branch yet.
  state         merged (into the default branch, or into another while the default branch holds the work too),
                merged-elsewhere, open, closed, or none: nothing shows it merged. closed with a null pr, or with host_answer gitlab,
                is a recorded branch that stands neither here nor on origin, as origin itself says, with no pull request
                or none that git can tell of: nothing is left to check, and nothing shows that it was merged. none with
                host as its evidence is a recorded number that was closed, where the question whether another pull
                request replaced it had no answer: host_answer says why
  evidence      host: the hosting service answered, through gh or, on a GitLab, glab; git: it could not, and specs-git.py's
                branch_merged did, on the local branch or else origin's, or, where neither is here, the record's head did. git
                answers merged or none alone. It is git too, with host_answer answered, where there is no pull request
                and a recorded branch was merged by hand: the default branch holds head, or its content, whatever
                stands under the branch's name now; or, for a branch rewritten since, or a head that is not known, it
                holds the tip here and on origin alike, or its content. A tip on the default branch's own first-parent
                line shows nothing by itself: a branch cut again there, with no commit of its own, stands so too.
                Where the hosting service did not answer, it still counts while head is null or not here
  host_answer   answered; or why the hosting service's word is missing: gitlab (origin is one, and glab gave no answer that
                settles it, for whatever reason; below), no-answer (no gh, a failed call, or an origin on no hosting service), capped (a call for this repository reached its time cap, after which it is
                not asked again), malformed (not what was asked for), cut (it has PR_READ or more pull requests from
                branches of that name, forks' among them, and of those it listed none of this repository's is open or
                merged: one can stand behind them) or unsafe-base (it did answer, but the pull request's base is a
                branch name no command may hold)
  gitlab        whether origin is a GitLab: glab was asked then, and a request is !<n> in the report's words
  draft         true on an open pull request that is a draft, which a command opens where something holds its work back; false
                on any other, and where git alone answered
  merged_head   the head commit the hosting service merged; null in any other case
  merged_at     when it merged, by the hosting service; null in any other case
  later         on a branch with no pull request, how many commits it has, here or on origin, that the default branch
                lacks; where it was merged by hand, those whose content is there, and head's own, aside. 0 on any other
  merged_into   the branch it merged into, or null. Where that is not the default branch, state is merged only where
                the merged head is an ancestor of the default branch's tip, or that branch holds its content: merging
                each of its changes there would change nothing, no git attribute read, since one can name a driver
                that keeps a side. merged-elsewhere otherwise
  merge_commit  the commit the merge made on the default branch, as the hosting service names it: the squash, the merge
                commit, or the last commit of a rebase. Null where it does not say, as a GitLab after a fast-forward, where the pull request merged into
                another branch, and in any state but merged
  loose         true where git alone answered on a GitLab and neither the exact content of those commits nor that of the branch as it stands
                shows it merged, and patch ids do: the default branch's history has the change, and its lines are other
                ones by now, as after a later merge that touched them, or a revert. No merge driver of the repository's
                has a say in it. settle keeps such a branch whatever stands on it, and its tracking ref
  replaced      true where git alone answered on a GitLab and the request merged with other commits than the recorded one, which is no later work
                then. Where the hosting service named the merged head, settle sees that itself
  dropped       true where glab gave no answer on a GitLab, origin did, and it no longer has the ref of the request pr names, as from 14 days
                after it merged or closed
  default, default_ref   the checkout's default branch, and the ref that stands for it
  above         true for the record of a folder above --key's
  on_origin     whether origin has the branch, as origin itself says: a tracking ref here can outlive it. Null where
                origin did not answer, and git's side then reads that ref
  offline       true where origin did not answer or the fetch failed, so git's side is as old as the refs held
  lacks         on a partial clone, where the work is not shown on the default branch and git lacks files it takes to tell,
                the two sides it had to compare, as git log takes them; no read here fetches. Null on any other. settle
                sets it on a merged item too, where that is so of the branch as it stands here
  folder, unit_folder   the PRD or BRD folder of the unit key names, and the unit's own, which is the same save for an
                Epic: relative to the specs repository, on its default branch as last fetched. Null without one or a key,
                where the record does not say whose its key is (specs, on a record of any kind but specs), and where the
                unit's folder could not be placed on that branch: no folder asserts the key, or several do, or the one
                that does has a name no command may hold, or is an Epic's under no other folder, or git failed there
On a GitLab the service is asked through glab, GitLab's own client, with the login it has for that host, by forge.py's asked,
and what it says of a merge request counts as what gh says of a pull request, by the same rules. A recorded number whose
request glab gives to another branch, or to a fork, or not at all, is not the branch's, and its name is asked then: a handoff can
have found that number by its commit alone. Once glab is not there, a call of it hung, or it cannot read the project, no more is
asked of that repository. Where a ref
alone says that a host is a GitLab, over https, gh is asked first, and glab where that gives no answer.
Where glab gives none, git alone answers, by the exact tests of a branch with no pull request, and one thing more: a server
keeps a merge request's last commit at refs/merge-requests/<n>/head once its branch is gone, until 14 days after the merge (read
off a real one on 2026-12-23, over about 5,000 requests), so within that time it is read there beside the recorded one,
and shows a merge by the same tests, a tip on the default branch's own line aside. Where neither does, nor the branch as
it stands, patch ids are asked of those two commits: loose. pr is the number the record names, or else of the newest
request on the recorded commit or on a tip of the branch, and url its address. What is not shown merged is none, never
open or closed, since git has no word for either, save where nothing of the branch is left.
Beside the items: a record of another specs repository is none, and nothing is asked or fetched for it; it stays, and
elsewhere names it, by specs, that repository's host/slug, or its path where it has no hosted origin, with its records,
{"branch", "path"}; with --key, that unit's and those under it alone. Two names that differ in case alone are one
repository's; a repository renamed on its host is another by its new name. --key takes the records of that unit and of
every unit under it, and the open ones above it. skipped holds {"path", "reason"} for each record that cannot be read,
whose checkout is not here (gone is true then), or whose default branch neither the checkout's origin/HEAD nor origin
itself names, or only, in the specs repository, by a name that cannot be it (_default_name); fix is what to do about it. A
fork's pull request is never taken for the branch's own. The specs repository is fetched whether or not a record is of it: specs_offline is true where that failed, and null where there is
none, or none with an origin. session_pr is its session branch's open pull request where session-branch mode is on.

Where no record of the run's own can be checked, the items are the merged branches of three known sets instead, in the
order they merged, each with a null path, save a branch whose record is another specs repository's; fallback is true then,
and here the name of --cwd's repository, null where that has no origin:
  specs   the specs repository's local branches with a plugin prefix
  code    the local branches of --cwd's repository (default: the working directory) that an implementation.md in the
          specs repository names for it, on its default branch or in its checkout
  docs, architecture   the branch checked out in $DOCS_PATH (default /workspace/docs), in --cwd where it holds a docs
          profile, and in $ARCHITECTURE_REPO_PATH, save the default branch
A branch whose tip is on the default branch is skipped where git alone answered: a merge leaves it so, and so does a
branch with no commit of its own. Nothing proves Shipwright made one, so the caller asks before it acts on them. A branch
cut again under the name of a merged pull request is among them too, since no record says when it was pushed: settle keeps
it for its commits. at is null, and so is command save in the code set. specs is the specs repository's own name.

looked holds what the units left open, those with merged work and those whose code has still to merge, read before anything is
cleaned up, since settle uses up the records by which a later run would find them: their folders' open resume pointers, and
which checks have not run on a unit's work in one repository. A pointer's request is the one its own run opened in the specs repository, which a condition behind its
step can wait for, {"branch", "merged"}, and null unless something here shows which that is: that the default branch got
the pointer together with work, or else the unit's records, the pointer's command and the times. Another request that
merged is never taken for it. Where there is no such unit it is about the one --key names. It writes nothing and fetches nothing, so an object a partial clone lacks can
make an answer unknown. The records are read where a run can have left them: at the specs repository's default branch, at
the local branch of that name, at every branch with a plugin prefix and, where session-branch mode is set, at the session
branch, each here and on origin where origin still has it. They are the unit's implementation.md; the _conformance.md
(Code checked) of its folder and of each folder above it up to the PRD's, whose record covers its Epics; and, for scans,
the unit's _security.md and the run records under security/<slug>/runs/ (security-register-format §2), in both the kinds
scan and import. A scan of part of the repository settles nothing, nor does one of a single commit or one Claude
Security calls unverified. Where a run record holds the scan a block of _security.md names, by its folder, that record
decides and not the block, which does not say what was scanned. Another unit's change scan counts only where the change
it read holds the work. For each unit and repository, conformance and scan are, of the commits those records name for
the repository, against the commit of the unit's latest implementation.md block there:
  run      one of them holds that commit; or the merge commit; or the unit's work, by content, as a squash or a rebase does
  not-run  none is named, or each is shown to be of older code: an ancestor of that commit, or of what the default branch
           was before the merge commit; or a commit whose work that commit's parent holds and which lacks that commit's own
           change
  unknown  git cannot tell; or no block names the repository, or the latest one cannot be told; or a record cannot be read,
           or session-branch mode is set and its branch is not here, where the answer would be not-run
The merge commit is used where it is here, the latest block's branch is the merged one, and that block was pushed and
written before the merge. A pointer written and not yet committed is not seen.

settle brings each repository with a merged item back. Where the checkout stands on the default branch, or on a merged
branch it can leave, settle fetches, fast-forwards the local default branch and switches to it; then it deletes the merged
branches and removes their records. A closed item loses its record alone, and any other item changes nothing. The plan is
data: an item that check would not have put there, whose record or checkout is no longer the one checked, or whose default
branch origin/HEAD contradicts, is skipped. settled holds {"repos": [...], "skipped": [{"path", "reason"}]}, a repo being:
  repo_path, kind   repo_path is as the plan first spells it; kind is specs for any checkout of the specs repository
  switched      whether the checkout was moved to the default branch
  stayed        why it was not, or null where it stands on the default branch
  stopped       false where it stays by choice, on a branch that is not merged or holds commits the merge did not take,
                or on none: nothing is pulled, and the merged branches beside it still go. True where something
                stopped it (an operation in progress, uncommitted changes, a file of which no read tells whether it
                changed, another run open there, git's refusal):
                nothing there is deleted, and every record of a merged branch stays
  way           where something stopped it, what the user does about that before a later run
  default_at    the other worktree the default branch is checked out in, where that stopped the switch and it is here
  pulled, pull_error   whether the fetch succeeded and the local default branch holds what it brought, whatever became
                of the switch; and why not. Both are null where nothing was to be pulled
  notes         what else the reader should know: a default branch created or moved though the switch was refused, a
                record or configuration left behind, a session file's trouble, a submodule that submodule.recurse would
                have moved, since no call here lets git write into one, and what git left of a move it broke off half way
  branches      {"branch", "deleted", "kept", "ahead", "session", "replaced", "refused", "look", "at", "first", "held",
                "elsewhere", "record"} each:
                kept says why the branch is still here, null where it was deleted or was not here at all; ahead counts the
                commits that keep it: those neither the merged head nor the default branch holds, or that the default branch
                lacks where git alone answered. It is 0 where those together change nothing that branch lacks, as after a
                squash or for a merge commit of no work, and where check could not fetch that branch: kept says which.
                session is true where those commits hold session files alone, replaced where the branch holds nothing but
                what was pushed, and its request got other commits before it merged: ahead then counts its commits where
                the default branch lacks any of their work as it was pushed. look is null, or, for a branch that is replaced,
                that stays though ahead is 0, or that git shows merged and branch -d refused, the counts for a user who reads
                its commits and then deletes it or not (_to_read); refused is true in the last of these. at is the worktree it is checked out in, held what to do
                about that before a later run (_held_there), and first is null, or, where the item's checkout stands on it,
                what git would remove on the way to the default branch and what to do before (_in_the_way); elsewhere is
                true where neither the branch nor the recorded commit is here, so that the record can be of another clone that
                stands at the same path in another container: it stays;
                record is removed or kept, or null where there was none
A branch is force-deleted only where the hosting service named the merged head, and each commit of the branch is in that
head or on the default branch. So none is lost: the hosting service keeps the head of a pull request, a GitLab too, though it drops the ref (_holds), and
origin has the default branch. The local default branch counts for nothing, since it can hold work nobody pushed, and content for
nothing either: a commit goes by its own name. Where check could not fetch the default branch, the merged head alone
counts, and a branch with more on it stays.
A delete that rests on the default branch, as every one does that git alone answers for, waits for one fetch of it by
settle itself, made once for the repository: where that fails, or shows that origin rewrote the branch since it was
judged, the branch stays. The branch's own tip is read last, so that only a commit made as git starts can go with it.
Where git alone answered, one goes only where the default branch holds its lines as they stand on it, and by git branch -d
unless origin's default branch holds each of its commits: a patch id, by which git can call it merged, skips blanks. On a
GitLab that says the request merged, a branch with commits that neither place holds by name goes by that same rule: there the
Rebase button gives the request new commits, and GitLab's word that it merged must not keep a branch that would go without it. A closed
item with a null pr, or with host_answer gitlab, keeps its record where the branch stands here again.
A merged branch's record goes once the branch is deleted, is not here (save where elsewhere is true), or is kept for commits
neither of the two holds, save where the user is to read its commits first and it is checked out: that takes a later run. Where the line has them
take the branch off the worktree at hand, or remove that, each record that names it goes on to another that is here, and the next run starts from there.
No line lets them remove a worktree that something is mounted in, as in a container (_worktrees): git would delete its files and fail. What frees
its branch is named instead: git switch --detach, or, for one that is not here, git update-ref on the HEAD that git keeps for it.
With a branch that is deleted or not here goes its tracking ref, where origin had no such branch when check asked and the
merged head or origin's default branch holds the ref's commit.
In the specs repository session files (specs-repo-git §2.1) are no uncommitted changes: the switch carries them, and in
session-branch mode §8.3's lift and put-back wrap the moves after the fetch.

settle also counts the superseded resume pointers of the merged units' folders, at the tip of the specs repository's
default branch, never in the checkout; resume_pointers.py says which can go, the legacy resume.md among them. cleanup's due
holds the folders with 20 or more, with their counts; pending is the url of an open cleanup pull request, or null; and
host_answer is as an item's: where it is not answered, whether one is open is not known.

prune fetches that branch, finds the files of those folders again and opens a pull request that deletes them, from a new
branch cleanup/resume-pointers-<YYYY-MM-DD>, the UTC day, or that name with -2, -3 and on where it is taken. Only origin
gets the branch: no checkout, index or local branch is touched. The commit is the user's, and signed where commit.gpgSign
is on. cleanup's opened is then {"branch", "pr", "url", "folders": [{"folder", "count"}], "error"}: branch names what was
pushed, null where nothing was; folders, how many files that branch deletes in each folder it deletes any in; error, null
where the pull request is open, says why it is not. It pushes nothing where the default branch cannot be fetched, where
nothing can go, where a cleanup pull request is open, or where the hosting service does not say. On a GitLab the push
itself asks for the merge request, as forge.py asks for one. Where glab does not say whether an earlier one is open, git cannot
tell either: host_answer is gitlab then and pending the CLEANUP branch that stands on origin with work the default branch
lacks, and nothing is offered or pushed beside it.

record exits 0 where the record is written, printing nothing, and the others where they printed their JSON. Each exits
2 otherwise, with one line on stderr, "after-merge: the pull request was not recorded (<reason>)" or "after-merge: not
run (<reason>)" -- save on a usage error, a missing or unknown flag, which argparse reports in its own words, exit 2
too. --selftest runs scripts/selftests/after_merge_selftest.py, which lives outside the plugin and is not shipped with it: it
exits 0 when every check passes, 1 where one fails, and 2 where that file is not there or cannot be read. Python standard
library only.
"""
import argparse
import concurrent.futures
import contextlib
import datetime
import importlib.util
import json
import os
import posixpath
import re
import shlex
import stat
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
SELFTEST_FILE = os.path.join(HERE, "..", "..", "..", "scripts", "selftests", "after_merge_selftest.py")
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


def _fo():
    return _load("forge", "forge.py")


def _ar():
    return _load("after_merge_report", "after_merge_report.py")


def _reason(e):
    """<e> as one line, every credential a URL in it can carry stripped: git's own text can print origin's URL. Of a git call
    that failed, which session-branch.py's NotRun carries (_refused), it says what _said says."""
    text = str(e)
    if "specs_git" in _LOADED:
        sg = _LOADED["specs_git"]
        text = sg.redact_text(_said(sg, e.result).join(e.around) if hasattr(e, "around") else text)
    return " ".join(text.split())


def _head(sg, root):
    """The branch HEAD stands on, None where it is detached or on a name no command may hold. Read as a full ref: git
    shortens main to heads/main where a tag has that name. A run's record holds the same (specs-git.py's _head_branch)."""
    ref = sg.sb.text(sg.sb.git(root, "symbolic-ref", "-q", "HEAD", check=False))
    name = ref[len("refs/heads/"):] if ref.startswith("refs/heads/") else None
    return name if sg.safe_branch(name) else None


def _full(default_ref):
    """A default_ref, origin/<default> or refs/heads/<default> (_default), as a full ref, which no tag or local branch of
    that name can stand in for."""
    return default_ref if default_ref.startswith("refs/heads/") else "refs/remotes/" + default_ref


# How every fetch here opens, each naming its own refspec. --refmap= empties the mapping the user configured: git
# applies it beside a refspec of the command line's, and one onto refs/heads/ would force a local branch, unpushed
# commits and all. Tags and submodules, which such a refspec does not bound, are left alone. Nothing is pruned, whatever
# the user configured: the tracking ref of a branch origin deleted can be the last name of a commit.
FETCH = ("fetch", "--refmap=", "--no-prune", "--no-tags", "--no-recurse-submodules")


# How a git call opens here that writes files of a checkout: with submodule.recurse git would write into the submodules too,
# over an uncommitted edit that the new commit does not touch, and off a commit that nothing else names. So none of them is
# touched, whatever stands in it, and _left_behind says which one that leaves behind. It does not keep git from removing the
# whole folder of one, for a file at its path: _in_the_way looks for that first.
ALONE = ("-c", "submodule.recurse=false")


# ---- record ----

def _origin_of(sg, repo):
    """(the top level of the checkout at <repo>, its origin's {host, slug, owner_repo}); ValueError where there is
    no checkout or origin names no repository."""
    top = sg.sb.text(sg.sb.git(repo, "rev-parse", "--show-toplevel"))
    origin = sg.owner_repo_of(top)
    if not origin["slug"]:
        raise ValueError("origin names no repository")
    return top, {field: origin[field] for field in ("host", "slug", "owner_repo")}


def _specs_name(sg, specs):
    """What a record's field specs holds for the specs repository <specs>: opened_prs.py's specs_name, its path being
    the main worktree's. None where that cannot be told: no path, or one that is not a repository's top level."""
    try:
        top = sg.sb.text(sg.sb.git(specs, "rev-parse", "--show-toplevel")) if specs else None
        if not top or not os.path.samefile(top, specs):
            return None
        return _op().specs_name(sg.owner_repo_of(top), re.sub(r"/\.git\Z", "", _common(sg, top)))
    except Exception:  # a record is written all the same
        return None


def _pushed(sg, top, branch):
    """record's head for <branch> of the checkout at <top>, which was just pushed; None where it cannot be told."""
    try:
        ours, theirs = (sg.sb.rev(top, place + branch) for place in ("refs/heads/", "refs/remotes/origin/"))
        return theirs if theirs and (not ours or sg.sb.is_ancestor(top, ours, theirs)) else ours
    except Exception:  # a record is written all the same
        return None


def cmd_record(args):
    try:
        sg, op = _sg(), _op()
        top, origin = _origin_of(sg, args.repo)
        pr = args.pr or None
        if pr is not None:
            if not (pr.isascii() and pr.isdigit()):
                raise ValueError("pr is not a pull request number")
            pr = int(pr)
        op.write(dict(origin, repo_path=top, branch=args.branch, pr=pr,
                      url=sg.redact_url(args.url) if args.url else None, kind=args.kind, command=args.command,
                      key=args.key or None, specs=_specs_name(sg, os.environ.get("SPECS_PATH")),
                      head=_pushed(sg, top, args.branch), at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())))
    except Exception as e:  # a handoff never fails on its record: one line says why there is none
        print("after-merge: the pull request was not recorded (%s)" % _reason(e), file=sys.stderr)
        return 2
    return 0


# ---- check ----

GH_CAP = 30  # seconds
AT_ONCE = 8  # repositories checked at the same time
PR_READ = 100  # the pull requests read of one branch's name, the newest first
PR_FIELDS = "number,state,url,headRefOid,baseRefName,isCrossRepository,isDraft,mergeCommit,closedAt"
CLOCKS = datetime.timedelta(minutes=5)  # how far this machine's clock and the hosting service's may be apart
_OID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
_PR_URL = re.compile(r"https?://([A-Za-z0-9.-]+)(?::[0-9]+)?/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+/pull/([0-9]+)\Z")
_BLOCK = re.compile(r"## ([0-9]{4}-[0-9]{2}-[0-9]{2}) \u2014 (/implement|/fix)\b")  # implementation-format §1
_FIELD = re.compile(r"(- |\s+)([a-z]+):\s*(.*?)(?:\s+#.*)?\s*$")
# What sets origin/HEAD, and works in a clone of one branch too, where set-head alone finds no such ref. The fetch opens as FETCH
# does, so that it moves no local branch and drops no ref whatever the user configured.
NO_DEFAULT = "run git -C {0} fetch --refmap= --no-prune origin '+refs/heads/*:refs/remotes/origin/*' && git -C {0} remote " \
    "set-head origin -a, or, where origin names none, end that with the branch's own name in place of -a"
HANDED = "give origin another default branch where it is hosted, such as main, pushed first where origin has none"
DOCS_PROFILE = os.path.join(".dev-workflows", "docs-profile.yml")


class Gone(ValueError):
    """The checkout a record names is not here."""


class NoDefault(ValueError):
    """The default branch of a record's repository cannot be told: why, and fix, what to do about it."""

    def __init__(self, why, fix):
        super().__init__(why)
        self.fix = fix


def _valid_pr(sg, got, host):
    """Whether <got> is one pull request on <host> as gh was asked for it. Its base is any text."""
    if not (isinstance(got, dict) and type(got.get("number")) is int and got["number"] > 0
            and got.get("state") in ("OPEN", "CLOSED", "MERGED") and isinstance(got.get("baseRefName"), str)
            and type(got.get("isCrossRepository")) is bool and type(got.get("isDraft")) is bool
            and isinstance(got.get("headRefOid"), str) and _OID.match(got["headRefOid"])
            and isinstance(got.get("url"), str)):
        return False
    if got["state"] != "OPEN" and not (isinstance(got.get("closedAt"), str) and _op()._AT.match(got["closedAt"])):
        return False
    commit = got.get("mergeCommit")  # null where it is not merged, or the host does not say
    if commit is not None and not (isinstance(commit, dict) and isinstance(commit.get("oid"), str)
                                   and _OID.match(commit["oid"])):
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


def _utc(stamp):
    return datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")


def _earlier(sg, root, rec, pr, offline):
    """Whether <pr>, found under the name of <rec>'s branch, is an earlier push's: its head does not hold <rec>'s, and
    either <rec>'s holds its merge or it had closed when <rec> was written, CLOCKS aside. Its head is fetched where the
    times alone would pass it over. A fallback item has no time, so nothing is earlier."""
    head, theirs, merge = rec["head"], pr["headRefOid"], pr.get("mergeCommit")
    if pr["state"] == "OPEN" or not rec["at"] or head and (head == theirs or sg.sb.is_ancestor(root, head, theirs)):
        return False
    if head and merge and sg.sb.is_ancestor(root, merge["oid"], head):
        return True
    if _utc(pr["closedAt"]) > _utc(rec["at"]) + CLOCKS:
        return False
    return not (head and not offline and not sg.sb.rev(root, theirs)
                and _holds(sg, root, {"merged_head": theirs, "pr": pr["number"], "gitlab": pr.get("gitlab")})
                and sg.sb.is_ancestor(root, head, theirs))


def _service(sg, root, origin):
    """<origin>, that of the checkout at <root> as owner_repo_of gives it, with how its hosting service is asked, which _ask
    keeps up to date: gitlab, what _gitlab says of it where glab is asked, None where gh is; sign, what _gitlab says of it at
    all; heard, whether glab has answered once; and capped, whether no more is asked."""
    at = _gitlab(sg, root, origin)
    return dict(origin, gitlab=at if at and at["sure"] else None, sign=at, heard=False, capped=False)


def _ask(sg, service, question):
    """<question>(<service>)'s answer, (host_answer, what it found): glab is asked on a GitLab, and gh anywhere else, first
    also where a ref alone says that it is a GitLab: where gh answers it is none. A call that hangs is made once, whatever
    becomes of what it was made for. On a GitLab whose word is missing, whatever the reason, it is gitlab."""
    said, got = ("capped", None) if service["capped"] else question(service)
    if service["sign"] and not service["gitlab"] and said in ("no-answer", "capped"):
        service["gitlab"] = service["sign"]
        said, got = question(service)
    if said == "answered" and not service["gitlab"]:
        service["sign"] = None
    service["capped"] = said == "capped"
    return "gitlab" if service["gitlab"] and said not in ("answered", "unsafe-base") else said, got


def _by_gh(sg, service, branch, number):
    """("answered", [the pull request <number>], or, with no number, those from branches named <branch>, a fork's among them,
    PR_READ at most; <number>), or (why the hosting service's word is missing, None, None)."""
    which = [] if number else ["--head", branch, "--state", "all", "--limit", str(PR_READ)]
    said, got = _gh_json(sg, service, ["view", str(number)] if number else ["list"], *which, "--json", PR_FIELDS)
    if said != "answered":
        return said, None, None
    found = [got] if number else got
    if not isinstance(found, list) or not all(_valid_pr(sg, p, service["host"]) for p in found) \
            or (number and got["number"] != number):
        return "malformed", None, None
    return said, found, number


def _by_glab(sg, service, branch, number):
    """_by_gh on a GitLab, by glab. A record can hold the number of another branch's request: where the push itself named none,
    it was found by its commit, which two branches can share. So such a one, or a fork's, is not this branch's, nor is one
    that is gone, and the branch's name is asked; the number is None then. Where a number got no answer and the name none of
    the branch's own, nothing says that there is none. Where the name gets no answer, and no call before it did, glab cannot
    read the project, so that it counts as one that hung: no more is asked."""
    at, lost = service["gitlab"], False

    def ask(at, rest):
        said, got = _fo().asked(at, rest)
        service["heard"] = service["heard"] or said == "answered"
        return said, got

    if number:
        said, got = ask(at, "merge_requests/%d" % number)
        pr = _as_pull_request(at, got)
        if said in ("capped", "malformed") or said == "answered" and (not pr or pr["number"] != number):
            return "capped" if said == "capped" else "malformed", None, None
        if pr and got.get("source_branch") == branch and not pr["isCrossRepository"]:
            return said, [pr], number
        lost = said == "no-answer"
    said, got = ask(at, "merge_requests?" + urllib.parse.urlencode([
        ("source_branch", branch), ("state", "all"), ("scope", "all"), ("per_page", PR_READ)]))
    if said != "answered":
        return "capped" if said == "no-answer" and not service["heard"] else said, None, None
    found = [_as_pull_request(at, x) for x in got] if isinstance(got, list) else [None]
    if None in found or any(x.get("source_branch") != branch for x in got):
        return "malformed", None, None
    if lost and all(pr["isCrossRepository"] for pr in found):
        return "no-answer", None, None
    return said, found, None


def _in_utc(stamp):
    """GitLab's <stamp>, an instant to the millisecond in the server's own time zone, as gh writes one; None where it is none."""
    form = isinstance(stamp, str) and re.fullmatch(
        r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2})(?:\.[0-9]+)?(?:Z|([+-][0-9]{2}):?([0-9]{2}))", stamp)
    if not form:
        return None
    try:
        at = datetime.datetime.strptime(form[1] + (form[2] + form[3] if form[2] else "+0000"), "%Y-%m-%dT%H:%M:%S%z")
        return at.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (ValueError, OverflowError):
        return None


def _as_pull_request(at, x):
    """<x>, a merge request of the GitLab <at> as glab printed it, in the fields that gh gives of a pull request (_valid_pr),
    with gitlab true; of a fork's only its number and that it is one. None where it is none. Its address is <at>'s page for
    the number, never the one it was printed with. The merge commit is the one GitLab names, or else its squash. It names
    neither after a fast-forward (gitlab.com, 2026-12-26), and none is made up: what stands before the request's own last
    commit then is not what the default branch was before the merge."""
    if not (isinstance(x, dict) and type(x.get("iid")) is int and x["iid"] > 0):
        return None
    fork, state = not _fo()._inside(x), x.get("state")
    if fork:
        return {"number": x["iid"], "isCrossRepository": True}
    state = _fo().STATES.get(state) if isinstance(state, str) else None
    merged, head = state == "merged", x.get("sha")
    ended = None if state == "open" else _in_utc(x.get("merged_at" if merged else "closed_at"))
    made = (x.get("merge_commit_sha") or x.get("squash_commit_sha")) if merged else None
    if state is None or not (ended or state == "open") or not isinstance(x.get("target_branch"), str) \
            or not all(isinstance(commit, str) and _OID.match(commit) for commit in (head, made or head)):
        return None
    return {"number": x["iid"], "state": state.upper(), "url": _fo()._page(at, x["iid"]), "headRefOid": head,
            "baseRefName": x["target_branch"], "isCrossRepository": False, "isDraft": x.get("draft") is True,
            "mergeCommit": {"oid": made} if made else None, "closedAt": ended, "gitlab": True}


def _pull_request(sg, service, branch, number=None, passed=lambda pr: False):
    """("answered", the pull request <number>, or else of <branch>: an open one first, else the highest number; None
    where there is none, a fork's being none, and one of the branch's that <passed> is true of), or (why the hosting
    service's word is missing, None): the host_answer values the module's docstring lists."""
    said, found, number = (_by_glab if service["gitlab"] else _by_gh)(sg, service, branch, number)
    if said != "answered":
        return said, None
    pr = max((p for p in found if not p["isCrossRepository"] and (number or not passed(p))),
             key=lambda p: (p["state"] == "OPEN", p["number"]), default=None)
    if not number and len(found) >= PR_READ and not (pr and pr["state"] != "CLOSED"):  # forks' count toward the limit
        return "cut", None
    if pr and not sg.safe_branch(pr["baseRefName"]):
        return "unsafe-base", None
    return "answered", pr


def _git_test(sg, root, tip, default_ref):
    """The number of the family's git test that shows the commit <tip> merged; None where none does."""
    try:
        return sg.branch_merged(root, tip, default_ref)["test"] if tip else None
    except sg.NotRun:  # no common history, or no default ref here: nothing is shown
        return None


def _by_patch(sg, root, tip, onto):
    """Whether <onto>'s history has <tip>'s changes by their patch ids, commit by commit or as one: what a later commit on the
    same lines or a revert leaves standing. The family's last test, by a merge of the two, is left out: it obeys the
    repository's merge drivers, and one can keep a side whatever the other says."""
    return _git_test(sg, root, tip, onto) in (2, 3)


def _gitlab(sg, root, origin):
    """What forge.py says of <root>'s origin, whose host and slug <origin> holds, where that is a GitLab. None on github.com,
    on a path, and on a host that is none or cannot be told. Its sure is false where a ref alone says so."""
    if not origin["host"] or origin["host"] == "github.com":
        return None
    try:
        at = _fo()._which(root)
    except Exception:  # not told
        return None
    return at if at["forge"] == "gitlab" else None


def _heads(sg, root, requests=False):
    """(the default branch, None where origin names none, {branch: commit}, {number: commit} of GitLab's merge requests
    where <requests>), asked of origin itself: what a tracking ref here says of a branch can be long out of date. None for
    each where origin does not answer."""
    asked = ["HEAD", "refs/heads/*"] + ["refs/merge-requests/*/head"] * requests
    try:
        r = sg._run_capped(sg.LS_REMOTE_CAP, ["git", "-C", root, "ls-remote", "--symref", "origin", *asked], {})
    except OSError:  # the call could not start
        return None, None, None
    if r.returncode != 0:
        return None, None, None
    name, heads, merging, place = None, {}, {}, "refs/heads/"
    for line in r.stdout.decode("utf-8", "replace").splitlines():
        said, _, ref = line.partition("\t")
        request = re.fullmatch(r"refs/merge-requests/([0-9]+)/head", ref)
        if ref == "HEAD" and said.startswith("ref: " + place):
            name = said[len("ref: " + place):]
        elif ref.startswith(place):
            heads[ref[len(place):]] = said
        elif request:
            merging[int(request.group(1))] = said
    return name, heads, merging


def _as_default(sg, root, name):
    """{default, default_ref} for the branch <name>, or None where it is unsafe or origin/<name> does not resolve here."""
    if not sg.safe_branch(name) or not sg.sb.rev(root, "refs/remotes/origin/" + name):
        return None
    return {"default": name, "default_ref": "origin/" + name}


def _default_name(sg, root, said, heads, specs):
    """The name of <root>'s default branch: the one origin/HEAD gives here, where origin has it by <heads> (_heads) or did not
    answer, or else <said>, the one origin itself gives; None where neither does. In the specs repository (<specs>) it is
    specs-git.py's word whether such a name can be the default one (_may_be_default): a host makes the first branch pushed into
    an empty repository that, a handoff's too, and what merges into it has not landed. Where a name was given that cannot be,
    main stands in for it, or else master, where origin has it, as in resolve_default, so that both work from one branch. With
    no name given nothing does: a main left beside the real default would show a pull request as merged that is not."""
    here = sg._origin_head(root)
    given = [name for name in (here if heads is None or here in heads else None, said) if name]
    if not specs:
        return next(iter(given), None)
    there = lambda name: name in heads if heads is not None else sg.sb.rev(root, "refs/remotes/origin/" + name)
    return next(filter(sg._may_be_default, given), None) or next(filter(there, ("main", "master") if given else ()), None)


def _untold(sg, root, said, specs):
    """The NoDefault of <root>, whose origin names the branch <said>, or None where it did not say."""
    if specs and sg.safe_branch(said) and not sg._may_be_default(said):
        return NoDefault("origin's default branch is %s, a name that only a handoff's branch should have, so nothing on it counts "
                         "as merged" % said, HANDED)
    return NoDefault("its default branch cannot be told", NO_DEFAULT.format(shlex.quote(root)))


def _default(sg, root, specs=True):
    """_as_default of the branch _default_name gives, origin being asked where origin/HEAD gives none that can be it; None where there
    is none. Never resolve_default's further guesses, which its docstring has. A repository with no origin has no pull request,
    so there they do: only a specs repository is asked for its default then, to be read."""
    if sg.sb.git(root, "remote", "get-url", "origin", check=False).returncode != 0:
        own = sg.resolve_default(root, False)
        return {field: own[field] for field in ("default", "default_ref")} \
            if own["remote"] == "none" and sg.safe_branch(own["default"]) and sg.sb.rev(root, own["default_ref"]) else None
    here = sg._origin_head(root)
    if here and (not specs or sg._may_be_default(here)):
        return _as_default(sg, root, here)
    return _as_default(sg, root, _default_name(sg, root, *_heads(sg, root)[:2], specs))


def _reached(sg, root, item):
    """Whether the default branch holds the work of <item>, a pull request merged into another branch: by _holds_work of
    the merged head, fetched where it is not here, and never by patch ids, which skip blanks. False where git cannot
    tell."""
    try:
        here = sg.sb.rev(root, item["merged_head"]) if item["offline"] else _holds(sg, root, item)
        return bool(here and _holds_work(sg, root, _full(item["default_ref"]), item["merged_head"]))
    except (sg.NotRun, OSError):
        return False


def _landed(sg, root, head, onto):
    """Whether <onto> holds <head>, a record's, or its work (_holds_work); None where it is null or not here."""
    return bool(_holds_work(sg, root, onto, head)) if head and sg.sb.rev(root, head) else None


def _on_line(sg, root, tip, onto):
    """Whether <tip> stands on <onto>'s own first-parent line: where a fast-forward leaves it, and a branch cut there."""
    return tip in sg.sb.text(sg.sb.git(root, "rev-list", "--first-parent", onto)).split()


def _later(sg, root, tips, onto, head=None):
    """How many commits of <tips>, where a branch stands here and on origin, <onto> lacks. With <head>, whose work is
    there, its own do not count, nor do those of a tip whose content is there."""
    if head:
        tips = [tip for tip in tips if not sg.sb.is_ancestor(root, tip, head) and not _holds_work(sg, root, onto, tip)]
    return _count(sg, root, tips, onto, *([head] if head else [])) if tips else 0


def _replaced(sg, root, head, merged):
    """Whether <head>, the commit that was pushed for a request, gave way to <merged>, the one it merged at: a reviewer
    amended it or added to it. Not where <head> goes beyond that one, as a later push does."""
    return bool(head and sg.sb.rev(root, head)) and not sg.sb.is_ancestor(root, merged, head)


def _item(sg, rec, at, offline, heads, service, requests=None):
    """<rec> as an item of check's; ValueError where there is none. <at> is the repository's _as_default, <heads> origin's
    branches, None where it did not say, and <service> its _service. On a GitLab, <requests> are its merge requests as origin
    has them, {number: commit}."""
    root, branch = rec["repo_path"], rec["branch"]
    if branch == at["default"]:
        raise ValueError("it is the default branch")
    if rec["kind"] == "specs" and branch.startswith("session/"):
        raise ValueError("it is a session branch, which stays")
    def earlier(pr):
        return _earlier(sg, root, rec, pr, offline)

    def ask(number, passed):
        return _ask(sg, service, lambda s: _pull_request(sg, s, branch, number, passed))

    said, pr = ask(rec["pr"], earlier)
    again = "answered"
    if rec["pr"] and pr and pr["state"] == "CLOSED":  # the branch can have another since, which answers for it
        again, other = ask(None, lambda other: other["state"] == "CLOSED" or earlier(other))
        pr = other or pr
    item = dict(rec, state="none", evidence="host" if said == "answered" else "git", host_answer=said,
                merged_head=None, later=0, merged_into=None, default=at["default"], default_ref=at["default_ref"],
                above=False, offline=offline, merge_commit=None, draft=False,
                on_origin=None if heads is None else branch in heads, merged_at=None, loose=False,
                dropped=False, replaced=False, lacks=None, gitlab=bool(service["gitlab"]))
    if again != "answered":  # gitlab stands for one that said nothing at all
        return dict(item, state="none", host_answer="no-answer" if again == "gitlab" else again, pr=pr["number"], url=pr["url"])
    if pr:
        item.update(state=pr["state"].lower(), pr=pr["number"], url=pr["url"], draft=pr["state"] == "OPEN" and pr["isDraft"])
        if pr["state"] == "MERGED":
            item.update(merged_head=pr["headRefOid"], merged_into=pr["baseRefName"], merged_at=pr["closedAt"])
            if pr["baseRefName"] != at["default"]:
                item["state"] = "merged" if _reached(sg, root, item) else "merged-elsewhere"
            elif pr.get("mergeCommit"):
                item["merge_commit"] = pr["mergeCommit"]["oid"]
        return item
    onto = _full(at["default_ref"])
    places = ("refs/heads/", "refs/remotes/origin/")[:1 if item["on_origin"] is False else 2]
    tips = [sg.sb.rev(root, place + branch) for place in places]
    tips, head, asked = list(dict.fromkeys(filter(None, tips))), rec["head"], None
    if said == "answered":
        item.update(pr=None, url=None)
    elif said == "gitlab":
        n, asked = _request(sg, root, rec, tips, requests or {}, offline)
        item.update(pr=n, url=rec["url"] or _fo()._page(service["gitlab"], n) if n else None, dropped=bool(n) and requests is not None and n not in requests)
        # No record says what was pushed, but its request does; not on the default branch's own line, where a fast-forward
        # leaves it and a branch just cut stands too.
        head = head or (asked if asked in tips and not _on_line(sg, root, asked, onto) else None)
    if said == "answered" or said == "gitlab" and (rec["path"] or head):
        landed = next((c for c in (head, asked) if _landed(sg, root, c, onto)
                       and (c == head or not _on_line(sg, root, c, onto))), None)
        # The branch as it stands now, rewritten since the push or gone on with.
        stands = not landed and rec["path"] and tips and all(
            tip != head and _holds_work(sg, root, onto, tip) and not _on_line(sg, root, tip, onto) for tip in tips)
        if not landed and not stands and said == "gitlab":
            # Nobody else may ever say it there, so the family's own tests do, as for a service that is silent.
            landed = next((c for c in (head, asked) if _by_patch(sg, root, c, onto) and not _on_line(sg, root, c, onto)), None)
            item["loose"] = landed is not None
            tips = [tip for tip in tips if not (landed and _by_patch(sg, root, tip, onto))]
        if landed:
            if landed == asked and _replaced(sg, root, head, asked):
                item["replaced"], tips = True, [tip for tip in tips if not sg.sb.is_ancestor(root, tip, head)]
            item.update(state="merged", evidence="git", merged_into=at["default"],
                        later=_later(sg, root, tips, onto, landed))
        elif stands:
            item.update(state="merged", evidence="git", merged_into=at["default"])
        elif not tips and not offline:  # nothing is left to check
            item["state"] = "closed"
        else:
            item["later"] = _later(sg, root, tips, onto)
        return item
    test = _git_test(sg, root, tips[0] if tips else None, onto)
    if test == 4 and said == "gitlab":  # it obeys the repository's merge drivers, as _by_patch does not
        test = _holds_work(sg, root, onto, tips[0])
    if test == 1 and rec["path"] is None:  # ancestry, and no record that the branch was ever pushed
        raise ValueError("the hosting service did not settle it, and git cannot tell a merged branch from one with no commit "
                         "of its own")
    if not tips or test == 1 and _on_line(sg, root, tips[0], onto):
        landed = _landed(sg, root, head, onto)
        test = landed or test and landed is None
    if test:
        item.update(state="merged", merged_into=at["default"])
    return item


def _lacks(sg, item):
    """The two sides git had to compare to see that the work of <item>'s branch is on the default branch,
    "<default>...<branch>", where the checkout is a partial clone that lacks what it takes; else None. The same log, made as a
    read, says so: it fails there."""
    root, branch = item["repo_path"], item["branch"]
    if not sg.sb.partial(root):
        return None
    side = next((side for side, ref in ((branch, "refs/heads/" + branch), ("origin/" + branch, "refs/remotes/origin/" + branch),
                                        (item["merged_head"] or item["head"],) * 2) if side and sg.sb.rev(root, ref)), None)
    sides = side and "%s...%s" % (item["default_ref"], side)
    read = sides and sg.sb.git(root, "log", "-p", "--output=" + os.devnull, sides, "--", check=False)
    return sides if read and read.returncode else None


def _request(sg, root, rec, tips, requests, offline):
    """(the number of <rec>'s GitLab merge request, its last commit where that can be read here), Nones where there is
    none: the one the record names, else the newest of <requests> on the recorded commit or on one of <tips>. A server
    keeps that commit once the branch is gone, and drops it 14 days after the merge."""
    n = rec["pr"] or max((n for n, commit in requests.items() if commit in {rec["head"], *tips}), default=None)
    commit = requests.get(n)
    if commit and not offline:
        _here(sg, root, commit, "refs/merge-requests/%d/head" % n)
    return n, sg.sb.rev(root, commit) if commit else None


def _checkout_of(sg, rec):
    """(origin, the common git directory) of the checkout <rec> names; ValueError where it is not here."""
    root = rec["repo_path"]
    if not os.path.exists(os.path.join(root, ".git")):
        raise Gone("no checkout there")
    top, origin = _origin_of(sg, root)
    if not os.path.samefile(top, root):
        raise Gone("no checkout there")
    if (origin["host"], origin["slug"]) != (rec["host"], rec["slug"]):
        raise Gone("that checkout's origin is another repository")
    return origin, _common(sg, root)


def _common(sg, root):
    """The git directory the worktrees of the repository at <root> share."""
    return os.path.realpath(os.path.join(root, sg.sb.text(sg.sb.git(root, "rev-parse", "--git-common-dir"))))


def _refresh(sg, root, heads, default, branches, specs):
    """Fetch <default> and those of <branches> that origin has, by <heads> (_heads), and that moved there, and no other:
    a clone can have been made to hold one branch alone. In the specs repository (<specs>) also the plugin's own
    branches, and the session branch in its mode, which can hold a unit's records. Whether that succeeded."""
    wanted = {default, *branches}
    if specs:
        mode = sg.sb.mode(root, default or "")
        wanted |= {b for b in heads if sg.branch_key(b, ())["plugin_branch"]} | {mode["branch"]}
    held = dict(line.split(" ", 1)[::-1] for line in sg.sb.text(sg.sb.git(
        root, "for-each-ref", "--format=%(objectname) %(refname:lstrip=3)", "refs/remotes/origin")).splitlines())
    wanted = [b for b in sorted(filter(sg.safe_branch, wanted)) if b in heads and held.get(b) != heads[b]]
    try:
        return not wanted or sg._run_capped(sg.CAP, ["git", "-C", root, *FETCH, "origin"] + [
            "+refs/heads/%s:refs/remotes/origin/%s" % (b, b) for b in wanted], {}).returncode == 0
    except OSError:  # the call could not start
        return False


def _check_all(sg, recs, services, specs=None):
    """(the items of <recs>, in their order; a skipped entry for each that has none; whether <specs>' repository could
    not be fetched, None where there is nothing to fetch; origin's branches there, None where origin did not say). Each
    repository is fetched once, whichever of its worktrees the records name, <specs>' too where none names it, and one
    that fails or is slow holds up no other. <services> gains each one's _service, by (common git directory, host, slug)."""
    out, groups, offline, there, ours = [None] * len(recs), {}, {}, {}, None

    def skipped(rec, e):
        return dict({"path": rec["path"], "reason": "%s in %s: %s" % (rec["branch"], rec["repo_path"], _reason(e))},
                    **({"gone": True, "branch": rec["branch"], "repo_path": rec["repo_path"]} if isinstance(e, Gone) else
                       {"fix": e.fix} if isinstance(e, NoDefault) else {}))

    for n, rec in enumerate(recs):
        try:
            origin, common = _checkout_of(sg, rec)
            groups.setdefault((common, origin["host"], origin["slug"]),
                              (origin, rec["repo_path"], []))[2].append((n, rec))
        except Exception as e:  # one record's trouble is its own
            out[n] = skipped(rec, e)
    if specs:
        try:
            top, origin = _origin_of(sg, specs)
            ours = (_common(sg, top), origin["host"], origin["slug"])
            groups.setdefault(ours, (origin, top, []))
        except Exception:  # it has no origin, so there is nothing to fetch
            pass

    def repository(name):
        origin, root, members = groups[name]
        if name not in services:
            services[name] = _service(sg, root, origin)
        at, service = None, services[name]
        said, heads, requests = _heads(sg, root, service["sign"] is not None)
        offline[name], there[name] = heads is None, heads
        specs_too = name == ours or any(rec["kind"] == "specs" for _, rec in members)
        try:
            default = _default_name(sg, root, said, heads, specs_too)
            if heads:
                offline[name] = not _refresh(sg, root, heads, default, [rec["branch"] for _, rec in members],
                                             name == ours)
            at = _as_default(sg, root, default)
        except Exception:  # git could not run: no default is told, and the other repositories go on
            pass
        for n, rec in members:
            try:
                if at is None:
                    raise _untold(sg, rec["repo_path"], said, specs_too)
                out[n] = _item(sg, rec, at, offline[name], heads, service, requests)
                if out[n]["state"] in ("none", "merged-elsewhere"):
                    out[n]["lacks"] = _lacks(sg, out[n])
            except Exception as e:  # as above
                out[n] = skipped(rec, e)

    with concurrent.futures.ThreadPoolExecutor(AT_ONCE) as pool:
        list(pool.map(repository, groups))
    return ([x for x in out if "state" in x], [x for x in out if "state" not in x], offline.get(ours), there.get(ours))


def _session_branch(sg, top, at):
    """The session branch of the specs repository at <top>, whose _default is <at>; None where session-branch mode is
    off."""
    mode = sg.sb.mode(top, at["default"] if at else "")
    return mode["branch"] if mode["mode"] == "on" else None


def _session_pr(sg, specs, services):
    """The url of the open pull request of <specs>' session branch; None where session-branch mode is off, or where
    there is none or it cannot be told. Its service is <services>' (_check_all), which knows whether one more call is any use."""
    try:
        top, origin = _origin_of(sg, specs)
        service = services.get((_common(sg, top), origin["host"], origin["slug"])) or _service(sg, top, origin)
        branch = _session_branch(sg, top, _default(sg, top))
    except (sg.NotRun, ValueError):
        return None
    pr = _ask(sg, service, lambda s: _pull_request(sg, s, branch))[1] if branch else None
    return pr["url"] if pr and pr["state"] == "OPEN" else None


def _unit_folders(sg, specs, keys):
    """{key: {"folder": its PRD or BRD folder, "unit_folder": its own}} for each of <keys> that one folder of the specs
    repository <specs> asserts, as addressing §3's resolve-key finds it, but on the default branch as last fetched and
    never in the checkout. {} where that cannot be read."""
    try:
        top, tip = specs, sg.sb.rev(specs, _full(_default(sg, specs)["default_ref"])) if keys else None
        if not tip:
            return {}
        trees = [path.split("/") for path in sg.sb.nul_list(
            sg.sb.git(top, "ls-tree", "-r", "-d", "-z", "--name-only", tip, "--", "specifications/"))]
        trees = [t for t in trees if 2 <= len(t) <= 4 and not any(n.startswith(".") or sg.RESERVED.match(n) for n in t)]
        found = {}
        for key in keys:
            named = ["/".join(t) for t in trees if "-%s-" % key in t[-1]]
            legacy = ["/".join(t) for t in trees if re.match(re.escape(key) + "[-_]+.", t[-1])]
            for candidates in (named, legacy):
                kinds = [(path, _kind_at(sg, top, tip, path, key)) for path in candidates]
                kinds = [(path, kind) for path, kind in kinds if kind]
                if kinds:
                    break
            if len(kinds) != 1:
                continue
            unit, kind = kinds[0]
            folder = posixpath.dirname(unit) if kind == "epic" else unit
            if folder != "specifications" and all(sg._in_class(name) for name in unit.split("/")):
                found[key] = {"folder": folder, "unit_folder": unit}
        return found
    except Exception:  # what became of a pull request does not wait on its unit's folder
        return {}


def _kind_at(sg, root, commit, folder, key):
    """The kind <folder>'s carrier asserts beside <key> at <commit>; None where it asserts another key or none."""
    kind, own = _carrier_at(sg, root, commit, folder) or (None, None)
    return kind if own == key else None


def _carrier_at(sg, root, commit, folder):
    """<folder>'s carrier (addressing §4) at <commit>, (kind, key), or None."""
    with _environment(OFFLINE), _laid_out(sg, root, commit, [folder + "/", folder + "/brd/brd-inventory.md"]) as tree:
        return sg._carrier(os.path.join(tree, folder)) if os.path.isdir(os.path.join(tree, folder)) else None


@contextlib.contextmanager
def _laid_out(sg, root, commit, paths):
    """A temporary directory with the files <paths> name at <commit> (_held), since specs-git.py reads a carrier off the
    disk. A path that would leave it is left out (ordinary), and none is written through a link (_write_file)."""
    with tempfile.TemporaryDirectory(prefix="after-merge-") as tree:
        for path, texts in _held(sg, root, [commit], paths)[0].items():
            if sg.sb.ordinary(path):
                sg.sb._write_file(tree, path, (texts[0] or "").encode("utf-8"))
        yield tree


# ---- check, where no record can be checked ----

def _units(sg, tree):
    """(the keys the folders under <tree>/specifications/ carry, [(implementation.md, its text, its folder's key)], {path,
    reason} for each of those that cannot be read)."""
    keys, records, unread = set(), [], []
    for folder, dirs, files in os.walk(os.path.join(tree, "specifications")):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and not sg.RESERVED.match(d))
        carrier = sg._carrier(folder)
        key = carrier[1] if carrier else None
        keys.update([key] if key else [])
        path = os.path.join(folder, "implementation.md")
        if "implementation.md" in files and os.path.isfile(path):  # never a FIFO, which an open waits on
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    records.append((fh.read(), key))
            except OSError as e:
                unread.append({"path": path, "reason": e.strerror or "unreadable"})
    return keys, records, unread


def _all_units(sg, specs):
    """_units of the checkout at <specs> and of origin's default branch there together: the checkout can stand on the
    merged branch, behind what others landed, and hold what no commit has yet."""
    keys, records, unread = _units(sg, specs)
    with contextlib.suppress(Exception):  # the checkout alone, then
        tip = sg.sb.rev(specs, _full(_default(sg, specs)["default_ref"]))
        paths = [path for path in sg.sb.nul_list(sg.sb.git(specs, "ls-tree", "-r", "-z", "--name-only", tip, "--",
                                                           "specifications/")) if path.endswith(".md")
                 and sg.sb.ordinary(path)]  # for one that is not, git would answer for none of them
        with _laid_out(sg, specs, tip, paths) as tree:
            more = _units(sg, tree)
        return keys | more[0], records + more[1], unread
    return keys, records, unread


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


def _recorded_branches(text, slug):
    """{branch: the command that recorded it} for the repository <slug>, off the blocks of an implementation.md's <text>
    (implementation-format §1). A name outside the safe class is none."""
    blocks = _blocks(text, _BLOCK)
    return {_word(entry, "branch"): "/dev-workflows:" + block.group(2)[1:] for block, entries in blocks
            for entry in entries if _word(entry, "repo") == slug and _op().safe_branch(_word(entry, "branch"))}


def _candidates(sg, specs, cwd, key):
    """(the branches of the three known sets, each in a record's shape with a null path; {path, reason} for each
    implementation.md that cannot be read; the name of <cwd>'s repository, as one of these gives it, or None)."""
    keys, records, unread = _all_units(sg, specs) if specs else (set(), [], [])
    keys |= {key} if key else set()
    found, name = {}, _specs_name(sg, specs)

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
        found.setdefault((top, branch), dict(
            dict.fromkeys(_op().FIELDS), host=origin["host"], slug=origin["slug"], repo_path=top, branch=branch,
            kind=kind, key=unit, specs=name, command=command, path=None))

    where = checkout(specs)
    specs_top = where[0] if where else None
    if where:
        for branch in sg.sb.text(sg.sb.git(specs_top, "for-each-ref", "--format=%(refname:lstrip=2)",
                                           "refs/heads")).splitlines():
            if sg.branch_key(branch, ())["plugin_branch"]:
                add(where, branch, "specs")

    where = checkout(cwd)
    here = where and where[1]["slug"].rpartition("/")[2]
    if where:
        for text, unit in records:
            branches = _recorded_branches(text, here)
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
            if branch and branch != (_default(sg, where[0], False) or {"default": None})["default"]:
                add(where, branch, kind)
    return list(found.values()), unread, here


def _origin_name(origin):
    """<origin>'s repository as one string: host/slug, or a local origin's path."""
    return "/".join(part for part in (origin["host"], origin["slug"]) if part)


def _whose(rec):
    """The specs repository the key of <rec> belongs to, as _origin_name gives it; None where nothing says. Two are one
    where they differ in case alone, as a hosting service takes them."""
    return rec["specs"] or (_origin_name(rec) if rec["kind"] == "specs" else None)


def _specs_top(sg, path):
    """(the top level of the specs repository <path>, None) or (None, why there is none, in words)."""
    if not path:
        return None, "$SPECS_PATH is not set"
    try:
        top = sg.sb.text(sg.sb.git(path, "rev-parse", "--show-toplevel"))
        if os.path.samefile(top, path):
            return top, None
    except (sg.NotRun, OSError):
        pass
    return None, "$SPECS_PATH is not the top level of a git repository"


# ---- the plan ----

# What one run knows, kept in a file of its own between its calls, which after_merge_report.py puts in words. items,
# skipped and elsewhere are check's; looked is _looked's; settled and cleanup are settle's.
EMPTY = {"key": None, "fallback": False, "here": None, "recorded": False, "items": [], "skipped": [], "elsewhere": [],
         "specs": {"path": None, "why": "$SPECS_PATH is not set", "fix": None, "default": None, "ref": None}, "specs_offline": None,
         "session_pr": None, "looked": {"checks": {}, "failed": {}, "repos": {}, "folders": {}}, "settled": None,
         "cleanup": None}


def _load_plan(path):
    with open(path, encoding="utf-8") as fh:
        plan = json.load(fh)
    if not isinstance(plan, dict) or not isinstance(plan.get("items"), list):
        raise ValueError("--plan holds no plan of check's")
    return dict(EMPTY, **plan)


def _save_plan(path, plan):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(plan, fh, indent=2)


def _say(path, plan):
    """Save <plan> and print what the caller needs of it: the questions to ask, the report, the next step's facts. What
    was done is never left unsaid: where the words fail, the report is the bare facts."""
    _save_plan(path, plan)
    try:
        said = {"asks": _ar().asked(plan), "report": _ar().report(plan), "next_step": _ar().next_step(plan)}
    except Exception as e:
        said = {"asks": [], "next_step": None, "report": [
            "After merge \u2014 the report could not be worded (%s: %s). What was done:" % (type(e).__name__, _reason(e)),
            *json.dumps({"settled": plan["settled"], "cleanup": plan["cleanup"]}, indent=2).splitlines()]}
    print(json.dumps(said, indent=2, ensure_ascii=False))


def cmd_check(args):
    try:
        sg, op, key = _sg(), _op(), args.key or None
        if key and not sg.KEY_RE.fullmatch(key):
            raise ValueError("--key is not a unit's key")
        specs, why = _specs_top(sg, args.specs)
        ours = {_specs_name(sg, specs), _origin_name(sg.owner_repo_of(specs))} if specs else set()
        ours = {name.lower() for name in ours if name}

        def under(rec):
            return not key or rec["key"] is not None and (rec["key"] + "-").startswith(key + "-")

        def above(rec):
            return key is not None and rec["key"] is not None and key.startswith(rec["key"] + "-")

        recs, skipped = op.read_all()
        others = [r for r in recs if specs and _whose(r) and _whose(r).lower() not in ours]
        theirs = {(r["host"], r["slug"], r["branch"]) for r in others}
        elsewhere = {}
        for rec in filter(under, others):
            elsewhere.setdefault(_whose(rec).lower(), {"specs": _whose(rec), "records": []})["records"].append(
                {"branch": rec["branch"], "path": rec["path"]})

        def look(some):
            return _check_all(sg, [r for r in some if (r["host"], r["slug"], r["branch"]) not in theirs], services, specs)

        services, known = {}, [r for r in recs if r not in others]
        recs = [r for r in known if under(r) or above(r)]
        items, more, offline, heads = look(recs)
        items = [dict(i, above=not under(i)) for i in items if under(i) or i["state"] == "open"]
        fallback, here = all(i["above"] for i in items), None
        if fallback:
            found, unread, here = _candidates(sg, specs, args.cwd or os.getcwd(), key)
            found, missed, offline, heads = look(filter(under, found))
            items += sorted((i for i in found if i["state"] == "merged"), key=lambda i: i["merged_at"] or "")
            more += unread + missed
        # Of the items, one that says whose its key is says it is this specs repository's.
        keys = {i["key"] for i in items if i["key"] and _whose(i)} | ({key} if key else set())
        folders, nowhere = _unit_folders(sg, specs, keys) if specs else {}, {"folder": None, "unit_folder": None}
        items = [dict(i, **(folders if _whose(i) else {}).get(i["key"], nowhere)) for i in items]
        at, untold = _default(sg, specs) if specs else None, None
        if specs and not at and sg.sb.git(specs, "remote", "get-url", "origin", check=False).returncode == 0:
            untold = _untold(sg, specs, _heads(sg, specs)[0], True)
            why = "the specs repository: " + str(untold)
        plan = dict(EMPTY, key=key, fallback=fallback, here=here, recorded=bool(recs or skipped), items=items, skipped=skipped + more,
                    elsewhere=list(elsewhere.values()), specs_offline=offline,
                    specs={"path": specs, "why": why, "fix": untold and untold.fix, "default": at and at["default"],
                           "ref": at and at["default_ref"]},
                    session_pr=_session_pr(sg, specs, services) if specs else None)
        if specs:
            plan["looked"] = _looked(sg, specs, at, heads, items, key, folders.get(key), known)
        fd, path = tempfile.mkstemp(prefix="after-merge-", suffix=".json")
        os.close(fd)
        _save_plan(path, plan)
        print(json.dumps({"plan": path, "asks": _ar().asked(plan)}, indent=2, ensure_ascii=False))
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
    op._validated(item if item["path"] else dict(item, command=item.get("command") or "/none:none",
                                                 at="1970-01-01T00:00:00Z"))
    branch, default = item["branch"], item.get("default")
    if not sg.safe_branch(default) or item.get("default_ref") != "origin/" + default:
        raise ValueError("default is not a default branch check prints")
    if branch == default or branch.startswith("session/"):
        raise ValueError("branch is one that always stays")
    if item["state"] == "merged":
        by_host = item.get("evidence") == "host" and item["pr"] and op.is_commit(item.get("merged_head"))
        by_git = item.get("evidence") == "git" and item.get("merged_into") == default
        if not (by_host and sg.safe_branch(item.get("merged_into")) or by_git):
            raise ValueError("it does not show the branch merged")


def _still_recorded(op, item):
    """<item>'s record, where it stands as check read it, pr and url aside, which check fills in; None where it has none or
    the file is gone. ValueError where that path holds anything else, such as the record of a later push."""
    if item["path"] is None or not os.path.lexists(item["path"]):
        return None
    rec = next((r for r in op.read_all()[0] if r["path"] == item["path"]), None)
    if rec is None or any(rec[f] != item[f] for f in op.FIELDS if f not in ("pr", "url")):
        raise ValueError("its record is not the one that was checked")
    return rec


def _said(sg, r):
    """Why the git call <r> failed, as one line of git's own words (forge.py's git_said), without what session-branch.py's git
    puts before them where it could not take a move back: _half_made says it. Where its limit ended it (_capped), that."""
    return getattr(r, "late", None) or _fo().git_said(sg, getattr(r, "gits", r)) or "git exited %d" % r.returncode


def _count(sg, root, tips, *known):
    """How many commits <tips> hold that none of <known> does."""
    return int(sg.sb.text(sg.sb.git(root, "rev-list", "--count", *tips, "--not", *known)))


def _holds(sg, root, item):
    """Whether <item>'s merged head can be read here, fetched where it is not: the remote may have deleted the branch
    before its last commit was ever fetched. The fetch writes no ref, and what it brought counts only where it holds
    that very commit. A GitLab drops the request's ref 14 days after the merge and keeps its commits (read off gitlab.com on
    2026-12-26, ten weeks after one), so there the commit is asked for by its own name, which a server can refuse once no ref
    has it."""
    return _here(sg, root, item["merged_head"], item["merged_head"] if item.get("gitlab") else "refs/pull/%d/head" % item["pr"])


def _here(sg, root, commit, ref):
    """Whether <commit> can be read here, origin's <ref> fetched where it cannot, onto no ref of this repository."""
    if not sg.sb.rev(root, commit):
        sg._run_capped(sg.CAP, ["git", "-C", root, *FETCH, "--no-write-fetch-head", "origin", ref], {})
    return sg.sb.rev(root, commit) is not None


def _beyond(sg, root, item, tip):
    """(how many commits of <tip> are neither in <item>'s merged head nor on the default branch, that in words). The
    default branch is origin's as check fetched it, never the local one, and counts for nothing where it could not."""
    fetched, default = item.get("offline") is False, item["default"]
    n = _count(sg, root, [tip], item["merged_head"], *([_full(item["default_ref"])] if fetched else []))
    return n, ("commits on it that neither the merged pull request nor %s holds: %d" % (default, n) if fetched else
               "commits on it that the merged pull request lacks: %d; origin's %s could not be fetched, so whether it "
               "holds them is not known" % (n, default))


def _capped(sg, root, seconds, *args):
    """git <args>, a call to origin whose words can be shown, capped at <seconds>: its result, 124 where the cap ended it, which
    `late` says then, with what git says ran in it, by which _said tells git's own words from a hook's. A signal that ends the
    call ends this run too, as it would between two calls: nothing goes on after it."""
    try:
        r = sg.sb.git_bounded(root, seconds, *args)
        r.late = "the %s did not finish within %d s" % (args[0], seconds) if r.returncode == 124 else None
        return r
    except sg.NotRun as e:
        signum = sg._signal_of(e)
        if signum is not None:
            sg._exit_by(signum)
        raise


def _to_read(sg, root, branch, tip, *known):
    """[how many commits of <tip>, <branch>'s, none of <known> holds, how many of these no other branch or tag holds]."""
    others = ("--exclude=" + branch, "--branches", "--tags", "--exclude=origin/" + branch, "--remotes")
    return [_count(sg, root, [tip], *known), _count(sg, root, [tip], *known, *others)]


def _new_work(sg, root, onto, tip):
    """Whether <tip> holds a change whose content <onto> lacks, or git cannot tell."""
    base = sg.sb.text(sg.sb.git(root, "merge-base", tip, onto, check=False))
    if base and not sg.sb.git(root, "diff-tree", "--quiet", base, tip, check=False).returncode:
        return False
    return not _holds_work(sg, root, onto, tip)


def _unlike(sg, root, onto, tip):
    """How many commits <onto>..<tip> holds, where <onto> lacks some of their work as it stands there, else 0."""
    return _count(sg, root, [tip], onto) if _new_work(sg, root, onto, tip) else 0


def _judge(sg, root, item, specs=False):
    """{tip, ahead, kept, look, over, session, replaced} for <item>'s local branch: its tip, None where it is not here; how
    many commits of unmerged work keep it; why it must stay, None where every commit of it is merged; _to_read's counts where
    the user can delete it after a look, None elsewhere; whether it stays for commits made since the merge, which uses its
    record up; whether those hold session files alone, in the specs repository (<specs>); and whether it holds nothing but what
    was pushed, which the request got other commits for before it merged: ahead is then how many of its commits the default
    branch lacks as they were pushed, an amended one looking no other than one that was dropped. Where git alone answered, that
    is by _holds_work: a yes of branch_merged can rest on patch ids, which skip blanks, so it is asked only what to say of a
    branch that stays. Where a partial clone lacks what it takes to tell, nothing is said of the commits, and <item>'s lacks is
    set."""
    tip, ahead, kept, look, over, session, replaced = None, 0, None, None, False, False, False
    pushed = lambda: bool(item["head"] and sg.sb.rev(root, item["head"])) and sg.sb.is_ancestor(root, tip, item["head"])
    try:
        tip = sg.sb.rev(root, "refs/heads/" + item["branch"])
        if tip and item["evidence"] == "host":
            default, onto = item["default"], _full(item["default_ref"])
            # As where git alone answers, by which such a branch would go: a GitLab that merges by fast-forward alone has its
            # users rebase a request there, which leaves the branch here with none of the commits that merged.
            exact = item.get("gitlab") and _holds_work(sg, root, onto, tip)
            if _holds(sg, root, item):
                n, words = _beyond(sg, root, item, tip)
                over = n > 0 and item.get("offline") is False
                replaced = over and pushed() and _replaced(sg, root, item["head"], item["merged_head"])
                if exact:
                    over = False  # nothing keeps it, and where the delete fails a later run needs the record
                elif replaced:
                    ahead, look = _unlike(sg, root, onto, tip), _to_read(sg, root, item["branch"], tip, onto)
                elif over and _new_work(sg, root, onto, tip):
                    ahead = n
                    paths = specs and sg.sb.nul_list(sg.sb.git(root, "log", "--format=", "--name-only", "-z",
                                                               "--no-renames", tip, "--not", item["merged_head"], onto))
                    session = bool(paths) and all(map(sg.sb.classify, paths))
                elif over:
                    look = _to_read(sg, root, item["branch"], tip, item["merged_head"], onto)
                    words += ", though together they change nothing that %s lacks" % default
                kept = words if n and not exact else None
            elif not exact:
                kept = "the merged commit %s cannot be read here, so nothing shows what was merged" \
                    % item["merged_head"][:7]
        elif tip:
            onto, loose = _full(item["default_ref"]), item.get("loose")
            exact = not loose and _holds_work(sg, root, onto, tip)
            shown = exact or sg.branch_merged(root, tip, onto)["test"]
            if exact:
                pass  # nothing keeps it
            elif item.get("replaced") and pushed():
                replaced, kept = True, "the merge request got other commits before it merged"
                ahead = _unlike(sg, root, onto, tip)
                look = _to_read(sg, root, item["branch"], tip, onto) if ahead or not loose else None
            elif loose:
                kept = "%s does not have its lines as they were pushed" % item["default"]
            elif not shown:
                ahead = _count(sg, root, [tip], onto)
                kept = "commits on it that %s lacks: %d" % (item["default"], ahead)
            else:
                kept = "git does not show its lines on %s as they stand on it" % item["default"]
    except Exception as e:
        kept = "it could not be compared with what was merged: %s" % _reason(e)
    if tip and kept and (over or item["evidence"] == "git"):
        with contextlib.suppress(sg.NotRun, OSError):
            sides = _lacks(sg, item)
            item["lacks"] = sides if sides and _holds_work(sg, root, _full(item["default_ref"]), tip) is None else None
        if item.get("lacks"):
            ahead, look, over, session, replaced = 0, None, False, False, False
            kept = "this clone lacks files that it takes to compare it"
    return {"tip": tip, "ahead": ahead, "kept": kept, "look": look, "over": over, "session": session,
            "replaced": replaced}


NAMED = 5  # the paths with uncommitted changes that the report names
GIT_SAYS = "put right what that names"


def _halted(sg, root):
    """(what git is in the middle of in the checkout at <root>, the way on); (None, None) where in nothing."""
    busy = sg.sb._in_progress(root)
    if busy and busy["reason"] == "locked":
        return "another git command holds %s" % busy["path"], "wait until it has finished"
    bisect, full = sg.sb.git_paths(root, "BISECT_LOG")[0]
    if busy or os.path.lexists(full):
        return ("a git operation is in progress there (%s)" % (busy["path"] if busy else bisect),
                "finish it or abort it")
    return None, None


def _stopped(sg, root, head):
    """(why nothing in the checkout at <root>, HEAD on <head>, may be moved or deleted, the way on); (None, None) where
    nothing says so."""
    why, way = _halted(sg, root)
    if why:
        return why, way
    state = sg._load_module("specs_git_state")
    try:
        runs = sg.open_runs_of(state, state.session_id(), head, root, time.time())
    except state.NoSession:  # no session, so no run of it
        runs = []
    if runs:
        return ("another run of this session is still open there: %s, started %s" % (runs[0][1]["command"],
                                                                                     runs[0][1]["started"]),
                "let it finish, or, where it is over, run this in a new session")
    return None, None


def _leads(file, lead=""):
    """The path that git's one line in <file> gives, behind <lead>, taken from the folder <file> is in, as git takes a
    relative one; None where no such file is there."""
    try:
        with open(file, encoding="utf-8", errors="surrogateescape") as fh:
            line = fh.read().rstrip("\n")
    except (FileNotFoundError, NotADirectoryError, IsADirectoryError):
        return None
    return os.path.join(os.path.dirname(file), line[len(lead):]) if line.startswith(lead) else None


def _one(a, b):
    """Whether the paths <a> and <b> lead to one file, by whatever links and letters."""
    with contextlib.suppress(OSError):
        return os.path.samefile(a, b)
    return False


def _mounts(table="/proc/self/mountinfo"):
    """The places where something is mounted, as Linux lists them in <table>; none on a system without that list."""
    try:
        with open(table, encoding="utf-8", errors="surrogateescape", newline="\n") as fh:
            return [re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), line.split(" ")[4]) for line in fh]
    except (OSError, IndexError):
        return []


def _worktrees(sg, root):
    """[{path, branch (its full ref, or None), locked, own, state, entry, mounted}] of the worktrees of <root>'s repository, as git lists
    them, the main one first, by its git directory where that stands elsewhere, as a submodule's does. <own> is the checkout
    at <root>, wherever git takes it to stand. A linked one is here, its state None, where the .git at its path and git's
    entry for it lead to one another, and where that cannot be read. Else git goes on refusing to switch to its branch, and
    nothing here goes into what stands there. Its state is then
      gone    nothing stands at its path: it was deleted or moved, or this repository was, with relative links
      moved   its .git leads to where this repository stood once, and our entry of that name leads to it
      other   its .git and an entry of another repository lead to one another, most often of the one this was copied from
      taken   anything else, such as a new clone or another worktree of this repository
      lost    its path is that of git's own entry for it, which no longer says where it stands, as a crash can leave it
    A linked one is mounted where something is, at or below its path or <entry>, the folder git keeps for it: a container's
    launcher holds its .git and what git runs so. git worktree remove then deletes what it can of the files and fails, and goes
    on listing it where the mount is in the entry. Both are looked for only where the system lists mounts."""
    out, common = [], _common(sg, root)
    got = sg.sb.git(root, "worktree", "list", "--porcelain", "-z", check=False)
    # A git before 2.36 has no -z there: line by line, where only a path that holds a line break reads wrong.
    for field in sg.sb.nul_list(got) if got.returncode == 0 else sg.sb.text(
            sg.sb.git(root, "worktree", "list", "--porcelain")).split("\n"):
        name, _, value = field.partition(" ")
        if name == "worktree":
            out.append({"path": value, "branch": None, "locked": False, "own": False, "state": None,
                        "entry": None, "mounted": False})
        elif name in ("branch", "locked"):
            out[-1][name] = value if name == "branch" else True

    def is_of(x, entry):
        """Whether git lists <x> by <entry>, which gives x's path: with its branch, where it gives that path twice."""
        return sum(y["path"] == x["path"] for y in out) == 1 or x["branch"] == (sg.sb.text(sg.sb.git(
            root, "symbolic-ref", "-q", "worktrees/%s/HEAD" % os.path.basename(entry), check=False)) or None)

    def state(x):
        file, ours = os.path.join(x["path"], ".git"), os.path.join(common, "worktrees")
        entry = _leads(file, "gitdir: ") or ""
        led = lambda entry: _one(_leads(os.path.join(entry, "gitdir")) or "", file)
        if entry and led(entry):
            return "other" if not _one(os.path.dirname(entry), ours) else None if is_of(x, entry) else "taken"
        if entry and not os.path.lexists(entry) and led(os.path.join(ours, os.path.basename(entry))) and is_of(x, entry):
            return "moved"
        return "taken" if os.path.lexists(x["path"]) else "gone"

    mounts, entries, real = _mounts() if out[1:] else [], {}, os.path.realpath
    with contextlib.suppress(OSError):
        for entry in [os.path.join(common, "worktrees", name) for name in (os.listdir(os.path.join(common, "worktrees")) if mounts else ())]:
            with contextlib.suppress(OSError, ValueError):  # one that is damaged, or closed, says nothing of the others
                entries.setdefault(real(_leads(os.path.join(entry, "gitdir")) or common), []).append(entry)
    for x in out[1:]:
        with contextlib.suppress(PermissionError):
            x["state"] = state(x)
        with contextlib.suppress(OSError, ValueError):
            x["entry"] = next((e for e in entries.get(real(os.path.join(x["path"], ".git")), ()) if is_of(x, e)), None)
            if os.path.dirname(real(x["path"])) == real(os.path.join(common, "worktrees")):
                x.update(state="lost", entry=x["path"])
            tops = [real(folder) for folder in (x["path"], x["entry"]) if folder] if mounts else []
            x["mounted"] = any(m == top or m.startswith(top + os.sep) for m in mounts for top in tops)
    mine = os.path.realpath(sg.sb.text(sg.sb.git(root, "rev-parse", "--absolute-git-dir")))
    at = None if mine == common else os.path.realpath(os.path.dirname(_leads(os.path.join(mine, "gitdir")) or ""))
    for x in out[:1] if at is None else [x for x in out[1:] if os.path.realpath(x["path"]) == at and is_of(x, mine)][:1]:
        x.update(path=root, own=True, state=None)
    if not out[0]["own"] and not os.path.lexists(os.path.join(out[0]["path"], ".git")):
        out[0]["path"] = os.path.normpath(os.path.join(out[0]["path"], sg.sb.config(root, "core.worktree") or ""))
    return out


def _elsewhere(listed, branch):
    """The one of <listed>, _worktrees', that has <branch> checked out and is not the checkout at hand; or None."""
    return next((x for x in listed if x["branch"] == "refs/heads/" + branch and not x["own"]), None)


STATES = {"gone": "which is not here", "taken": "which is not here", "moved": "which looks for this repository at its old place",
          "lost": "the folder where git keeps what it knows of that worktree, but no longer where it stands",
          "other": "which is another repository's worktree, most often of the one that this was copied from"}


def _not_here(root, listed, tree):
    """What to do about <tree>, one of <listed>, _worktrees', that has a state. From a container one that stands outside it
    looks gone, so each step has its if. git worktree prune would drop each that is gone; and repair, whatever path it is
    given, leads each .git that stands at a listed path to our entry. That is right for one that is moved, and takes a live
    worktree from its own repository where another is, so it is named beside none of these. Neither works on one that is mounted,
    nor can that be moved away: there its entry leaves the branch, by the one git call that asks for no worktree. It names the
    entry by --git-dir, never by -C: from an entry that git does not take for a repository, -C goes on to the main checkout."""
    words, git = _ar(), "git -C %s worktree " % _ar().word(root)
    at = lambda state: words._and(words.short(x["path"]) for x in listed if x["state"] == state and (
        x is tree or state == "other" or not x["mounted"]))
    held = any(x["mounted"] and x["state"] in ("moved", "taken", "other") for x in listed)
    if tree["state"] == "other":
        return "use the repository that %s was copied from, or a new clone, in its place" % words.short(root)
    if tree["entry"] and (tree["mounted"] or tree["state"] == "lost" or held and tree["state"] in ("moved", "gone")):
        if os.path.lexists(os.path.join(tree["entry"], "BISECT_LOG")):  # which holds the branch too
            return "a bisect is half done in that worktree: end it where the worktree stands"
        return "run git --git-dir %s update-ref --no-deref HEAD HEAD, which takes %s off that worktree, so that it stands on no " \
               "branch, and changes no file%s" % (
                   words.word(tree["entry"]), tree["branch"][len("refs/heads/"):], "" if not (tree["mounted"] or held) else
                   " (something is mounted in a worktree here or where git keeps it, as in a container, and git can neither remove "
                   "nor repair such a one)")
    if at("taken"):
        return "move what stands at %s to another place, since it is not the worktree that git lists there" % at("taken")
    if at("moved") and not at("other") and not held:
        return "run %srepair" % git
    if tree["state"] == "moved":
        return "take %s off git's list first, another repository's worktree, since git's repair would write into it too" % at("other")
    repair = "if it was moved, or this repository was, run %srepair <where it is now>; " % git if not (at("other") or held) else ""
    if sum(x["path"] == tree["path"] for x in listed) > 1:
        return repair + "if you deleted it, first run that for the other one that git lists at that path"
    return "%sif you deleted it, git still has what was staged there, its commits on no branch and its submodules' commits: if " \
           "you need none of that, run %s%sremove %s" % (
               repair, "%sunlock %s, since it is locked, and then " % (git, words.word(tree["path"])) if tree["locked"] else "",
               git, words.word(tree["path"]))


MOUNTED = "something is mounted in it, as in a container, and git would delete its files and then fail"
GOES = "with it go the files git ignores there, what git status does not show, what was committed there on no branch and, where " \
       "it has submodules, all that is in it, their repositories too"


def _amid(tree):
    """_halted's answer for <tree>, a worktree that is here: git switch refuses in the middle of most of it. (None, None) too
    where git cannot say, over a damaged index, say: that must not cost the user the line."""
    with contextlib.suppress(Exception):
        return _halted(_sg(), tree["path"])
    return None, None


def _half_done(sg, listed, branch):
    """The path of the one of <listed>, _worktrees', where a rebase or a bisect of <branch> is half done: git lists it on no
    branch then, and holds the branch all the same. None where there is none."""
    for x in (x for x in listed if not x["state"]):
        with contextlib.suppress(Exception):
            for _, file in sg.sb.git_paths(x["path"], "rebase-merge/head-name", "rebase-apply/head-name", "BISECT_START"):
                if os.path.isfile(file):
                    with open(file, encoding="utf-8", errors="surrogateescape") as fh:
                        if fh.read().strip() in (branch, "refs/heads/" + branch):
                            return x["path"]
    return None


def _held_there(root, listed, tree):
    """That <tree>, one of <listed>, _worktrees', has the branch, and what to do so that a later run can delete it."""
    if tree["state"]:
        return "git still lists a worktree for it at %s, %s: %s" % (
            tree["path"], STATES[tree["state"]], "nothing there is to be moved, and git keeps the branch as long as it lists that one"
            if tree["state"] == "other" else _not_here(root, listed, tree) + "; then run this command again")
    if tree["mounted"]:
        why, way = _amid(tree)
        return "it is checked out at %s%s: %srun git -C %s switch --detach, which takes it off there and changes no file, then run " \
               "this command again. Do not remove that worktree: %s" % (
                   tree["path"], ", and %s" % why if why else "", way + ", then " if why else "", _ar().word(tree["path"]), MOUNTED)
    return "it is checked out at %s: once it no longer is, run this command again%s" % (
        tree["path"], ". If you remove that worktree, " + GOES if tree is not listed[0] else "")


def _index(sg, root):
    """[(ls-files -v's tag, the mode, the blob or commit, the path)] of the index at <root>. In a large repository each
    reading costs, so a function that asks several of those below about one state reads it once and hands it on."""
    out = []
    for entry in sg.sb.nul_list(sg.sb.git(root, "ls-files", "-s", "-v", "-z")):
        about, path = entry.split("\t", 1)
        out.append((*about.split(" ")[:3], path))
    return out


def _folders(sg, root, index=None):
    """{folder: the names in it that git, which tracks the folder or files in it, says nothing of}: that of a submodule,
    checked out or not, which holds anything, and one that is a repository of its own. No status at <root> tells of these."""
    out, seen = {}, set()
    for _, mode, _, path in _index(sg, root) if index is None else index:
        full, folder = os.path.join(root, path), os.path.dirname(path)
        if mode == "160000" and os.path.isdir(full) and not os.path.islink(full) and os.listdir(full):
            out[path] = sorted(os.listdir(full))
        while folder and folder not in seen:
            seen.add(folder)
            if os.path.lexists(os.path.join(root, folder, ".git")):
                out[folder] = [".git"]
            folder = os.path.dirname(folder)
    return out


def _move_out(root, folder, own, outside):
    """What to do with <folder>, one of _folders at <root>, that is no submodule checked out: <own>, a repository of its own
    whose other files git tracks, or a submodule's folder that holds files."""
    at = _ar().short(os.path.join(root, folder))
    return "move %s to a place outside %s" % (at + "/.git" if own else "all that %s holds" % at, outside)


def _apart(sg, root, index):
    """[(folder, whether it is a repository of its own, whose other files git tracks)] for each such folder at <root>: no
    status names what it holds, and git asks about none of it."""
    links, inside = _submodules(sg, root, True, index), _submodules(sg, root, False, index)
    return [(folder, folder not in links) for folder in _folders(sg, root, index) if folder not in inside]


def _listed(sg, root, commit):
    """[(mode and id, path)] of each file, link and submodule of <commit>. A treeless clone has the folders of no new commit,
    and the move this look precedes would fetch them: so git's own ls-tree does it first, one capped call. None where origin
    does not give them."""
    listing = ("ls-tree", "-r", "-z", "--full-tree", commit)
    try:
        got = sg.sb.git(root, *listing)
    except sg.NotRun:
        if not sg.sb.partial(root):
            raise
        sg._run_capped(sg.CAP, ["git", "-C", root, *listing], {})
        try:
            got = sg.sb.git(root, *listing)
        except sg.NotRun:
            return None
    return [tuple(entry.split("\t", 1)) for entry in sg.sb.nul_list(got)]


def _in_the_way(sg, root, commit, default):
    """(what <default>, at <commit>, has where a folder of the checkout at <root> stands that git would not ask about, the way
    on), or None. git looks into no submodule: on the way to a commit with another entry at its path, above or below it, it
    may write there, and it removes a folder that is a file now with all in it. So the rule is about the submodule: with
    anything in its folder, checked out or not, the checkout goes only to a commit with a submodule there, or with nothing at,
    above or below its path. Of the other _folders git takes one for a file or a link at its path, or above. Which folder an
    entry falls in, the disk says, which may not tell two cases of a letter apart."""
    index = _index(sg, root)
    folders, links = _folders(sg, root, index), _submodules(sg, root, True, index)
    if not folders:  # a repository with none reads no more
        return None
    places = {"": os.stat(root)[1:3]}

    def place(path):
        """What identifies the folder at <path>, None where there is none, or a link on the way to it."""
        if path not in places:
            places[path] = None
            with contextlib.suppress(OSError):
                at = os.lstat(os.path.join(root, path))
                if place(os.path.dirname(path)) and stat.S_ISDIR(at.st_mode):
                    places[path] = at[1:3]
        return places[path]

    stands, above, near = {}, {}, set()
    for folder in filter(place, folders):
        stands[place(folder)], up = folder, os.path.dirname(folder)
        near.add(place(up))
        while up:
            above.setdefault(place(up), []).append(folder)
            up = os.path.dirname(up)
            near.add(place(up))
    listed, words = _listed(sg, root, commit), _ar()
    named = lambda folder: "the submodule " + folder if folder in links else folder + ", a repository of its own,"
    if listed is None:
        return ("whether %s has anything else where %s stands is not told: this clone lacks the folders of its last commit, and "
                "origin did not give them" % (default, named(next(iter(folders)))), "see that origin can be reached")
    for about, path in listed:
        link, up = about.startswith("160000 "), os.path.dirname(path)
        kind = "a submodule" if link else "a link" if about.startswith("120000 ") else "a file"
        inside = up
        while inside and stands.get(place(inside)) not in links:
            inside = os.path.dirname(inside)
        if inside:
            folder = stands[place(inside)]
            why = "%s has %s at %s, in the folder of the submodule %s, where git can remove what is yours without asking" % (
                default, kind, path, folder)
        elif place(up) in near and place(path):
            folder = next((x for x in [stands.get(place(path))] * (not link) + above.get(place(path), [])
                           if x and (x in links or not link)), None)
            why = folder and "%s has %s at %s, where %s stands, and git %s" % (default, kind, path, named(folder), (
                "can remove what is yours there without asking" if link else "would remove that folder with all in it"))
        else:
            continue
        if folder:
            break
    else:
        return None
    if folder in _submodules(sg, root) and _mapped(sg, root, folder):
        asked = {}  # what git submodule deinit does not ask about
        for within, found, apart in _unseen(sg, os.path.join(root, folder)):
            for mark, paths in found.items():
                asked.setdefault("marked " + mark, []).extend(within + path for path in paths)
            for path, repository in apart:
                asked.setdefault("of which git shows nothing", []).append(within + path + "/" + ".git" * repository)
        return why, "save what you need of it, the files git ignores there too%s, then run git -C %s submodule deinit -- %s" % (
            "".join(", and %s, %s" % (_some(paths), of) for of, paths in asked.items()), words.word(root), shlex.quote(folder))
    return why, _move_out(root, folder, folder not in links, words.short(root))


def _mapped(sg, root, path):
    """Whether git submodule takes the submodule <path> of <root>: .gitmodules names it, and its own each one within it."""
    known = sg.sb.nul_list(sg.sb.git(root, "config", "-z", "-f", ".gitmodules", "--get-regexp", r"^submodule\..*\.path$",
                                     check=False))
    inside = os.path.join(root, path)
    return path in [x.partition("\n")[2] for x in known] and (path not in _submodules(sg, root) or all(
        _mapped(sg, inside, within) for within in _submodules(sg, inside, True)))


def _on_the_way_off(sg, root, at):
    """[what git would remove, what to do before] for a user who leaves the branch the checkout at <root> stands on for the
    local default branch, or for origin's where there is none; None where nothing. Not told is no yes."""
    try:
        to = sg.sb.rev(root, "refs/heads/" + at["default"]) or sg.sb.rev(root, _full(at["default_ref"]))
        return to and _in_the_way(sg, root, to, at["default"])
    except Exception as e:
        return ["whether git would remove a folder on the way to %s cannot be told: %s" % (at["default"], _reason(e)),
                "save what you need in its submodules"]


def _in_doubt(sg, root):
    """The files at <root> of which the times in git's index cannot tell whether they were written since git looked: such a time
    is not older than the index. The disk's clock goes in ticks, of some milliseconds on Linux, and a file written again
    within one has the time it had, so git looks into it."""
    try:  # ahead of the read: where another git writes the index in between, that names too many and never too few
        written = os.stat(os.path.join(root, sg.sb.text(sg.sb.git(root, "rev-parse", "--git-path", "index")))).st_mtime_ns
    except FileNotFoundError:  # no index yet, and no file in it
        return set()
    return {os.fsdecode(m[2]) for m in sg.sb._DEBUG_RE.finditer(sg.sb.git(root, "ls-files", "--stage", "--debug", "-z").stdout)
            if int(m[5]) * 10 ** 9 + int(m[6]) >= written}


def _changes(sg, root, untracked):
    """({path: what git status says of it} for the uncommitted changes at <root>, staged or not, with <untracked> as git's
    --untracked-files takes it; those of the paths of which it is not told whether they changed). They are a file that a
    filter driver covers, as git-lfs's does, since no read here runs one, where it was written since git last looked at it
    or can have been (_in_doubt), and a submodule in which only files so written stand so. Each is a change to whoever asks. A
    submodule is listed as the repository's settings have it."""
    records, out = sg.sb.status_records(root, untracked=untracked), {}
    for r in records:  # one in a form that is not git's own is a change all the same
        out.update(dict.fromkeys(filter(None, (r.path or r.raw, r.original)), r.xy))
    untold = {r.path for r in records if r.unread}
    if sg.sb._inert(root).drivers:
        more = set(sg.sb.filtered_paths(root, sorted(_in_doubt(sg, root) - set(out))))
        if more:  # but for one that a mark hides, which git status passes over: _marked's
            more &= {path for tag, _, _, path in _index(sg, root) if tag == "H"}
        out.update(dict.fromkeys(more, " M"))
        untold |= more
    return dict(sorted(out.items())), untold


def _marked(sg, root, index=None):
    """{assume-unchanged or skip-worktree: the files at <root> that carry this mark}, by which git status passes over a file
    whatever it holds, and git worktree remove with it: those that stand there, as one that a sparse checkout left out does
    not, and hold something else than the index, or of which no read tells."""
    out, there = {}, {}
    for tag, mode, oid, path in _index(sg, root) if index is None else index:
        marks, full = ["assume-unchanged"] * tag.islower() + ["skip-worktree"] * (tag in "Ss"), os.path.join(root, path)
        if marks and os.path.lexists(os.path.join(full, ".git") if mode == "160000" else full):
            there[path] = marks, mode, oid
    # One look at all, since there can be thousands, with core.ignoreStat by git's own hand; then a read of the others.
    as_seen = sg.sb._stat_equal(root, [path for path, (_, mode, _) in there.items() if mode != "160000"]) - _in_doubt(
        sg, root) if there else ()
    for path in (path for path in there if path not in as_seen):
        marks, mode, oid = there[path]
        try:
            same = (sg.sb.rev(os.path.join(root, path), "HEAD") if mode == "160000" else sg.sb.worktree_blob(root, path)) == oid
        except sg.NotRun:
            same = False
        for mark in [] if same else marks:
            out.setdefault(mark, []).append(path)
    return out


def _submodules(sg, root, every=False, index=None):
    """{path: the commit it names} of the submodules in the index at <root>: those checked out there, or <every> one."""
    return {path: oid for _, mode, oid, path in (_index(sg, root) if index is None else index) if mode == "160000"
            and (every or os.path.lexists(os.path.join(root, path, ".git")))}


def _unseen(sg, root, above=""):
    """[(the path from the first, _marked, _apart)] of the submodule at <root> and of each one checked out in it, at any
    depth: what no status tells of, whatever the repository's settings show."""
    index = _index(sg, root)
    return [(above, _marked(sg, root, index), _apart(sg, root, index))] + [
        x for path in _submodules(sg, root, False, index) for x in _unseen(sg, os.path.join(root, path), above + path + "/")]


def _recurses(sg, root):
    """Whether the user has git write into submodules along with the checkout at <root>."""
    return sg.sb.config(root, "submodule.recurse", as_bool=True) == "true"


def _left_behind(sg, root, default):
    """What to say of the submodules at <root> that stand at another commit than <default>, checked out there, names, for a
    user whose submodule.recurse has git move them (ALONE). git's command for that can overwrite what git ignores, and leaves
    a commit that no branch has, so it is not printed."""
    paths = [path for path, named in _submodules(sg, root).items() if sg.sb.rev(os.path.join(root, path), "HEAD") not in (
        None, named)] if _recurses(sg, root) else []
    many = len(paths) > 1
    return ["%s, %s, still stand%s where %s stood, and %s names %s. What stands there alone could be lost by moving %s, so save "
            "that first" % (_ar()._and(paths), *(("submodules", "", "they") if many else ("a submodule", "s", "it")), default,
                            *(("other commits", "them") if many else ("another commit", "it")))] * bool(paths)


def _tell(root, files):
    """What to do where <files>, at <root>, are written again and nothing tells whether they changed: plain git status runs
    the filter, and records what did not change, so that the next run finds nothing there."""
    many = len(files) > 1
    have, it, has = ("have", "them", "they have changed") if many else ("has", "it", "it has changed")
    return "run git -C %s status, which tells whether %s %s changed, and put %s aside, or commit %s on another branch, if %s" % (
        _ar().word(root), _some(files), have, it, it, has)


def _some(paths):
    paths = list(paths)
    return ", ".join(paths[:NAMED]) + (" and %d more" % (len(paths) - NAMED) if paths[NAMED:] else "")


def _pull(sg, root, at, on):
    """Bring the local default branch up to origin's, already fetched, by a fast-forward alone: (how it
    moved, where that was while HEAD is elsewhere, else None; why it does not hold origin's, or None; git's
    call that failed, or None, as _half_made takes it). Where
    <on>, HEAD stands on it and git merge --ff-only moves it with the checkout. Else the ref alone moves, before the
    switch, so that git carries a changed file over the commits that matter and not over a stale copy of the branch;
    git fetch moves it, never update-ref, since it refuses a branch any worktree has checked out or is rebasing or
    bisecting. Never git pull, which overwrites an ignored file, and stashes where the user's configuration says so."""
    default, theirs, ref = at["default"], _full(at["default_ref"]), "refs/heads/" + at["default"]
    new, old = sg.sb.rev(root, theirs), sg.sb.rev(root, ref)
    if new is None:
        return None, "%s names no commit here" % at["default_ref"], None
    if old is not None and sg.sb.is_ancestor(root, new, old):
        return None, None, None
    if old is not None and not sg.sb.is_ancestor(root, old, new):
        n = _count(sg, root, [old], new)
        return None, "%s has diverged from origin's: %d commit%s here %s not there; rebase %s onto %s, or move %s own" % (
            default, n, *(("", "is") if n == 1 else ("s", "are")), default, at["default_ref"],
            "it to a branch of its" if n == 1 else "them to a branch of their"), None
    if on:
        # Emptied, since a strategy named in either makes git merge drop --ff-only, and no option takes it back.
        r = sg.sb.git(root, "merge", "--ff-only", "--no-squash", "--no-autostash", "--no-overwrite-ignore", new, check=False,
                      settings=(*ALONE, "-c", "branch.%s.mergeOptions=" % default, "-c", "pull.twohead=ort"))
    else:
        r = sg.sb.git(root, *FETCH, "--no-write-fetch-head", "--no-auto-maintenance", ".",
                      "%s:%s" % (theirs, ref), check=False)
    if sg.sb.rev(root, ref) != new:
        return None, "%s was not moved: %s" % (default, _said(sg, r)), r
    if on:
        return None, None, None
    if old is None:  # its upstream is a configuration, which a container can hold read-only
        sg.sb.git(root, "branch", "--set-upstream-to=" + theirs, default, check=False)
    return "%s origin's commit" % ("created at" if old is None else "fast-forwarded to"), None, None


def _move(sg, root, at, switch, unfetched, entry, before):
    """Pull the default branch and, where <switch>, switch the checkout to it, writing what happened into <entry>;
    <unfetched> says why the fetch before it failed, or is None, and <before> are the paths the user has changes at. A
    switch is judged by where HEAD stands after it: a post-checkout hook's failure is its exit code too."""
    default, ahead = at["default"], None if switch else _ahead(sg, root, _full(at["default_ref"]))
    moved, why, failed = _pull(sg, root, at, not switch)
    entry["pull_error"] = "; ".join(x for x in (unfetched, why) if x) or None
    entry["pulled"] = entry["pull_error"] is None
    if switch:
        ahead = _ahead(sg, root, "refs/heads/" + default)  # where the pull left it
        failed = sg.sb.git(root, "switch", "--no-guess", "--no-overwrite-ignore", default, check=False, settings=ALONE)
        if _head(sg, root) == default:
            entry["switched"] = True
        else:
            entry["stayed"], entry["way"] = "git refused the switch to %s: %s" % (default, _said(sg, failed)), GIT_SAYS
            if moved:
                entry["notes"].append("the local %s was %s all the same" % (default, moved))
    if entry["stayed"] or why and not switch:
        try:
            left = _half_made(sg, root, ahead, before, failed)
            entry["notes"] += _broken_off(left, entry["repo_path"], default) if left else []
        except (sg.NotRun, OSError) as e:
            entry["notes"].append("whether git left files changed or missing there cannot be told: " + _reason(e))


def _ahead(sg, root, to):
    """{path: (HEAD's mode of it, its mode and blob at <to>, whether anything but a folder stands there now, which git can make
    a file)} for each path on which HEAD and <to> differ, the only ones that a move to <to> can write. None where it cannot be
    told: a treeless clone lacks the folders it takes, and git cannot begin without them either."""
    try:
        fields = sg.sb.nul_list(sg.sb.git(root, "diff-tree", "-r", "-z", "--raw", "--no-renames", "--no-abbrev",
                                          "--ignore-submodules=none", "HEAD", to))
    except sg.NotRun:
        return None
    out = {}
    for about, path in zip(fields[::2], fields[1::2]):  # :<mode> <mode> <blob> <blob> <letter>
        had, mode, _, blob, _ = about[1:].split(" ")
        full = os.path.join(root, path)
        out[path] = had, mode, blob, os.path.lexists(full) and (os.path.islink(full) or not os.path.isdir(full))
    return out


def _written_for(sg, root, path, mode, blob):
    """Whether the file at <path> holds, byte for byte, what git writes there for <blob>. Read back it can give another blob: a
    commit can hold the line ends of Windows, or an $Id$ written out, where git stores neither; and a link is a file that
    holds where it leads, where links are switched off."""
    how = ("blob",) if mode == "120000" else ("--filters", "--path=" + path)
    r = sg.sb.git(root, "cat-file", *how, blob, check=False)
    return r.returncode == 0 and r.stdout == sg.sb._bytes_of(root, path)


def _stands_as(sg, root, wanted):
    """{path: whether what stands there is what <wanted>, {path: (mode, blob)}, says} by its content and, as far as the disk
    keeps it, by whether it can be run; None where a filter covers a file, so that no read tells."""
    out, files, kept = {}, [], sg.sb.config(root, "core.fileMode", as_bool=True) != "false"
    for path, (mode, blob) in wanted.items():
        full = os.path.join(root, path)
        if mode == "120000" and os.path.islink(full):
            out[path] = blob == sg.sb.text(sg.sb.git(root, "hash-object", "--stdin", data=os.fsencode(os.readlink(full))))
        elif os.path.islink(full) or not os.path.isfile(full):
            out[path] = False
        elif mode == "120000":
            out[path] = _written_for(sg, root, path, mode, blob)
        elif kept and (os.stat(full).st_mode & 0o100 != 0) != (mode == "100755"):
            out[path] = False
        else:
            files.append(path)
    covered = set(sg.sb.filtered_paths(root, files)) if files else set()
    same = sg.sb._written_as(root, {path: wanted[path][1] for path in files if path not in covered})  # one call for thousands
    for path in files:
        try:
            out[path] = path in same or sg.sb.worktree_blob(root, path) == wanted[path][1] or _written_for(
                sg, root, path, *wanted[path])
        except sg.NotRun:
            out[path] = None
    return out


def _half_made(sg, root, ahead, before, failed):
    """What git left of a move it broke off, the call <failed>, or None: it writes the files one by one and takes none back
    where a required filter fails, say. session-branch.py's git has then taken back what it could. Where that was not all,
    its result has `gits`, in `left` each path that is left, with the reason, and in `hidden` those of them that no status
    shows. All but these are told by content, never by a time, out of <ahead>, looked at before the move, less <before>, where
    the user has changes. As {
      left      the files HEAD has that are gone since, or hold the other commit's version
      folder    those in whose place a folder stands, which goes with all in it where the file is brought back
      new       the files HEAD has not, where nothing stood, or a folder that git made way with
      index     those of which the other commit's version is staged alone: a submodule, into which no call here lets git
                write, and a file that a sparse checkout leaves out
      theirs    those of its `left` that are none of the others: what stands or is staged there can be somebody's
      blocked   {what stands where a folder was, and is not git's: the files that are gone from that folder}, each here alone
      veiled    those of left, of theirs and of what stands so that no git status shows, and those of new that git ignores
      unsure    those of which no read tells whether git wrote them or the user, who can have saved one meanwhile
      hidden    those that changed and that no git status shows
    }. None where git refused before it wrote anything or all is taken back."""
    begun = hasattr(failed, "gits")
    ours = {path: x for path, x in (ahead or {}).items() if path not in before}
    if not ours and not begun:
        return None
    now = _changes(sg, root, "no")[0]
    fields = sg.sb.nul_list(sg.sb.git(root, "diff-index", "--cached", "--raw", "-z", "--no-renames", "--no-abbrev",
                                      "--ignore-submodules=none", "HEAD"))
    index = {path: tuple(about.split(" ")[1::2][:2]) for about, path in zip(fields[::2], fields[1::2])}
    staged = {path for path, (_, mode, blob, _) in ours.items() if index.get(path) == (mode, blob)}
    marked = {path: tag for tag, _, _, path in _index(sg, root) if tag in "Ss" or tag.islower()}
    here = {path for path in ours if os.path.lexists(os.path.join(root, path))}
    none = "000000"
    asked = _stands_as(sg, root, {path: (mode, blob) for path, (had, mode, blob, stood) in ours.items() if path in here
                              and mode not in (none, "160000")
                              and (path in staged or path in now or path in marked or had == none and not stood)})
    untouched = sg.sb._stat_equal(root, [path for path in asked if path in marked and asked[path] is None])
    got = {"left": [], "folder": [], "new": [], "index": [], "theirs": [], "unsure": [], "hidden": []}
    for path, (had, mode, _, stood) in ours.items():
        same = asked.get(path, False)
        if mode == "160000" and had in (none, mode):
            kind = "index" if path in staged else None
        elif path not in here:
            kind = "left" if had != none and stood else "index" if path in staged else None
        elif had not in (none, "160000") and os.path.isdir(os.path.join(root, path)) \
                and not os.path.islink(os.path.join(root, path)):
            kind = "folder"
        elif same:
            kind = "left" if had != none or path in staged else "new"
        elif same is None and path in marked:
            kind = "hidden" if path not in untouched else None
        else:
            kind = "unsure" if path in staged or same is None else None
        if kind:
            got[kind].append(path)
    if not (begun or got["left"] or got["folder"] or got["new"] or got["index"]):  # another alone is no sign that git had begun
        return None
    for kind, paths in (("hidden", failed.hidden), ("theirs", [path for path, _ in failed.left if path])) if begun else ():
        named = set(sum(got.values(), []))  # each once
        got[kind] += [path for path in paths if path not in named]
    blocked = {}
    for path in got["left"]:
        at = sg.sb._folder_link(root, path)
        if at and at not in got["new"]:
            blocked.setdefault(at, []).append(path)
    told = set(blocked).union(*blocked.values())
    got = {kind: [path for path in paths if path not in told] for kind, paths in got.items()}
    seen = set(now).union(sg.sb.nul_list(sg.sb.git(root, "ls-files", "-o", "--exclude-standard", "-z")))
    return dict(got, blocked=blocked, veiled=[path for path in [*got["left"], *got["new"], *got["theirs"], *blocked]
                                              if path not in seen])


def _empty(folder):
    """Whether <folder> holds nothing but folders, at any depth; no where that cannot be read."""
    try:
        return all(x.is_dir(follow_symlinks=False) and _empty(x.path) for x in os.scandir(folder))
    except OSError:
        return False


def _broken_off(got, root, default):
    """The lines on _half_made's <got>, each with what to do, in words. What git status does not show is named all, however
    many; of the rest NAMED are, and git status lists them."""
    words, status = _ar(), "git -C %s status" % _ar().word(root)
    named = lambda paths: _some(paths) + " (%s lists them, beside anything you changed yourself)" % status * (len(paths) > NAMED)
    veiled = lambda kind: ", ".join(path for path in got[kind] if path in got["veiled"])
    unseen = lambda kind: " (git status does not show %s)" % veiled(kind) if veiled(kind) else ""
    out = []
    if got["left"]:
        out.append("git broke the move off and left these files changed or missing: %s%s. Once what stopped it works again, a "
                   "filter most often, look whether anything of yours stands in their place by now, and bring them back" % (
                       named(got["left"]), unseen("left")))
    if got["new"]:
        out.append("git broke the move off and left new files of %s's there: %s. %s -u lists them%s, beside any of your own, "
                   "and the next move is refused while they stand" % (
                       default, _some(got["new"]), status,
                       ", but not %s, which you have git ignore" % veiled("new") if veiled("new") else ""))
    empty = [path for path in got["folder"] if _empty(os.path.join(root, path))]
    for paths, what, first in (([path for path in got["folder"] if path not in empty], "a", "move what is yours out of there first, "
                                "then "), (empty, "an empty", "")):
        if paths:
            out.append("git broke the move off, and %s folder stands in the place of %s: %sbring back what stood there" % (
                what, named(paths), first))
    if got["index"]:
        out.append("git broke the move off and left %s's version staged of %s, with no file of it written. Put each back with git "
                   "-C %s reset -- <file>, which touches no file, only what is staged of that one" % (
                       default, named(got["index"]), words.word(root)))
    for at, paths in got["blocked"].items():
        out.append("git broke the move off, and %s stands now where there was a folder%s: move it out of there first, if you need "
                   "it, and then bring back what is missing of that folder: %s" % (
                       at, " (git status does not show %s)" % at if at in got["veiled"] else "", named(paths)))
    if got["theirs"]:
        out.append("git broke the move off, and these stay as they are, since somebody may have written or staged them meanwhile: "
                   "%s%s. Look at them before you run this command again" % (named(got["theirs"]), unseen("theirs")))
    if got["unsure"]:
        out.append("whether git or you wrote what stands there now cannot be told of %s: look at them first" % named(
            got["unsure"]))
    if got["hidden"]:
        out.append("%s changed while git was at it, which no git status shows: look there first" % ", ".join(got["hidden"]))
    return out


def _fetch(sg, root, at):
    """Fetch the default branch into at's default_ref, capped: why that failed, or None."""
    try:
        r = _capped(sg, root, sg.CAP, *FETCH, "origin", "+refs/heads/%s:%s" % (at["default"], _full(at["default_ref"])))
    except OSError as e:  # the call could not start
        return _reason(e)
    return None if r.returncode == 0 else _said(sg, r)


def _bring_back(sg, root, at, specs, merged, entry, fetch):
    """Move the checkout at <root> as settle does, <merged> holding (item, its _judge) pairs and <fetch>() being _fetch,
    made once. Whether its merged branches may be deleted: False where something stopped the move."""
    head, was = _head(sg, root), sg.sb.rev(root, "HEAD")
    entry["stayed"], entry["way"] = _stopped(sg, root, head)
    if entry["stayed"]:
        return False
    switch = head != at["default"]
    if switch:
        own = next((judged for item, judged in merged if item["branch"] == head), None)
        if own is None or own["kept"]:
            entry["stayed"] = ("left as it is: HEAD is on no branch this command can name" if head is None
                               else "left on %s, which is %s" % (head, "not a merged branch" if own is None else "kept"))
            return True
        # In the specs repository a session file is none. A submodule's own work is the repository's setting to show.
        found, untold = _changes(sg, root, "no")
        dirty = [path for path in found if not (specs and sg.sb.classify(path))]
        if dirty and untold.issuperset(dirty):
            entry["stayed"] = "it cannot be told whether %s %s changed: %s through a filter, such as git-lfs, which this run " \
                              "does not start" % (_some(dirty), *(("have", "they go") if len(dirty) > 1 else ("has", "it goes")))
            entry["way"] = _tell(root, dirty)
            return False
        if dirty:
            entry["stayed"] = "uncommitted changes on %s: %s" % (head, _some(dirty))
            entry["way"] = "put them aside, or commit them on another branch"
            return False
    unfetched = fetch()
    listed = _worktrees(sg, root) if switch else []
    other = _elsewhere(listed, at["default"])
    # What stands where one of the stops below keeps the checkout where it is.
    new, old = sg.sb.rev(root, _full(at["default_ref"])), sg.sb.rev(root, "refs/heads/" + at["default"])
    behind = new is None or not sg.sb.is_ancestor(root, new, "refs/heads/" + at["default"])
    entry.update(pulled=not (unfetched or behind),
                 pull_error=unfetched or ("%s was not moved" % at["default"] if behind else None))
    # The commit the checkout is about to stand on: origin's, or the local one that cannot follow it.
    to = new if new and (old is None or sg.sb.is_ancestor(root, old, new)) else old
    if other:  # git refuses the switch, now and in any later run, so it is not tried
        entry["stayed"] = "%s is checked out in another worktree, %s%s" % (
            at["default"], other["path"], ", " + STATES[other["state"]] if other["state"] else "")
        entry["way"] = _not_here(root, listed, other) if other["state"] else (
            "take %s off %s" % (at["default"], _ar().short(other["path"])) if listed[0]["own"] else
            "take %s off %s, or remove that worktree, though %s" % (head, _ar().short(root), GOES))
        tree = other if listed[0]["own"] else next((x for x in listed if x["own"]), other)  # the one to take its branch off
        if not other["state"] and tree["mounted"]:
            why, way = _amid(tree)
            entry["way"] = "%srun git -C %s switch --detach, which takes %s off it and changes no file (do not remove that " \
                           "worktree: %s)" % ("%s: %s, then " % (why, way) if why else "", _ar().word(tree["path"]),
                                              at["default"] if tree is other else head, MOUNTED)
        entry["default_at"] = None if other["state"] else other["path"]
        return False
    if to and to != was:
        stuck = _in_the_way(sg, root, to, at["default"])
        if stuck:
            entry["stayed"], entry["way"] = stuck
            return False
    before = set()  # where the user has changes, those a mark hides among them
    if to and to != was:
        found, untold = (found, untold) if switch else _changes(sg, root, "no")
        # Not one of which that is not told: git looks into it, and where it changed refuses before it writes anything.
        before.update(set(found) - untold, *_marked(sg, root).values())
    mode = sg.sb.mode(root, at["default"]) if specs else {"mode": "off"}
    if mode["mode"] == "on" and mode["branch"]:
        session = sg._Session(
            sg._load_module("specs_git_lines"), root, mode["branch"], at["default"], _full(at["default_ref"]),
            sg.session_subject(None, "/after-merge"),
            lambda _: entry["notes"].append("session-branch: not run (%s)" % _reason(session.raised)),
            lambda base: entry["notes"].append("%s was created at %s for the session files" % (mode["branch"], base)))
        try:
            moved, why = session.wrap(lambda: _move(sg, root, at, switch, unfetched, entry, before))
        finally:  # of the commit a lift makes, which stands also where the move raised
            entry["notes"] += [said.rstrip(".") for said in sg.looked_lines()]
        if not moved:
            entry["stayed"], entry["way"] = why, GIT_SAYS
    else:
        _move(sg, root, at, switch, unfetched, entry, before)
    if entry["switched"] and not listed[0]["own"]:
        entry["notes"].append("%s is checked out in this linked worktree now, so no other checkout of the repository can switch to "
                              "it: once you need it there, %s" % (at["default"], (
                                  "check out another branch in it. Do not remove this worktree: " + MOUNTED)
                                  if any(x["own"] and x["mounted"] for x in listed) else
                                  "remove this worktree or check out another branch in it"))
    if entry["stayed"] is None:
        with contextlib.suppress(Exception):  # the checkout has moved, whatever can be said of it
            entry["notes"] += _left_behind(sg, root, at["default"]) if sg.sb.rev(root, "HEAD") != was else []
    return entry["stayed"] is None


def _delete(sg, root, item, tip, seen, fetch, notes):
    """Delete <item>'s branch, judged at <tip>, with the default branch at <seen>, <fetch>() being _fetch, made once:
    (why it is still here, None where it is gone; _to_read's counts, where git shows it merged and refused all the same)."""
    branch, onto = item["branch"], _full(item["default_ref"])
    merged = [item["merged_head"]] if item["evidence"] == "host" and sg.sb.rev(root, item["merged_head"]) else []
    listed = _worktrees(sg, root)
    where = next((x for x in listed if x["branch"] == "refs/heads/" + branch), None)
    if where:
        return _held_there(root, listed, where), None
    if not merged or _count(sg, root, [tip], *merged):  # it rests on the default branch
        unfetched = fetch()
        if unfetched:
            return "%s could not be fetched again before the delete: %s" % (item["default_ref"], unfetched), None
        if not sg.sb.is_ancestor(root, seen, onto):
            return "%s was rewritten since it was judged" % item["default_ref"], None
    now = sg.sb.rev(root, "refs/heads/" + branch)  # last, with nothing between it and the delete
    if now != tip:  # gone is what another run of this command, going on at the same time, leaves of it
        return "it changed while it was being settled" if now else None, None
    force = not _count(sg, root, [tip], *merged, onto)  # each commit of it is in the merged head, or origin has it there
    r = sg.sb.git(root, "branch", "-D" if force else "-d", branch, check=False)
    if sg.sb.rev(root, "refs/heads/" + branch):  # not its exit code: git reports a config it could not write
        there = _half_done(sg, listed, branch)
        if there:
            return "a rebase or a bisect of it is half done at %s: finish it or abort it there, then run this command again" % there, None
        return ("git refused to delete it: " + _said(sg, r),
                None if force or sg._d_sees(root, branch) else _to_read(sg, root, branch, tip, onto))
    sg._remove_refusal(root, branch)
    if sg.sb.config(root, "branch.%s.merge" % branch):
        notes.append("%s left configuration behind; where .git/config can be written, run git -C %s config "
                     "--remove-section branch.%s" % (branch, shlex.quote(root), branch))
    return None, None


def _untrack(sg, root, item):
    """Delete the tracking ref of <item>'s branch, which settle is done with, where origin had no such branch when check
    asked, and the merged head or origin's default branch holds its commit, so that nothing loses its last name."""
    ref = "refs/remotes/origin/" + item["branch"]
    tip = sg.sb.rev(root, ref) if item.get("on_origin") is False and not item.get("loose") else None
    if tip and any(sg.sb.is_ancestor(root, tip, held) for held in (item["merged_head"], _full(item["default_ref"]))
                   if held and sg.sb.rev(root, held)):
        sg.sb.git(root, "update-ref", "-d", ref, tip, check=False)


def _settle_repo(sg, op, root, specs, items, seen, known):
    """settle's entry for the checkout at <root>, whose merged and closed items are <items>, all with one default, which
    origin had at <seen>; <known> are all of the plan's."""
    entry = {"repo_path": items[0]["repo_path"], "kind": "specs" if specs else items[0]["kind"], "switched": False,
             "stayed": None, "stopped": False, "way": None, "default_at": None, "pulled": None, "pull_error": None,
             "notes": [], "branches": []}
    at = {field: items[0][field] for field in ("default", "default_ref")}
    said = []  # what the one fetch of this repository gave

    def fetch():
        said.extend([] if said else [_fetch(sg, root, at)])
        return said[0]

    merged = [(item, _judge(sg, root, item, specs)) for item in items if item["state"] == "merged"]
    go = False
    if merged:
        try:
            go = _bring_back(sg, root, at, specs, merged, entry, fetch)
        except Exception as e:
            entry["stayed"], entry["way"] = _reason(e), GIT_SAYS
        entry["stopped"] = not go
    judgements = {id(item): judged for item, judged in merged}
    for item in items:
        got = {"branch": item["branch"], "deleted": False, "kept": None, "ahead": 0, "look": None, "record": None,
               "session": False, "at": None, "replaced": False, "refused": False, "first": None, "held": None,
               "elsewhere": False}
        entry["branches"].append(got)
        try:
            if item["state"] == "closed":
                here, done = sg.sb.rev(root, "refs/heads/" + item["branch"]), True
                if here:
                    done = item["pr"] is not None and item["host_answer"] != "gitlab"  # else check found the branch nowhere
                    got["kept"] = "its pull request was closed without merging" if done else "it stands here again"
            else:
                judged = judgements[id(item)]
                got.update({field: judged[field] for field in ("kept", "ahead", "look", "session", "replaced")})
                if judged["tip"] and not judged["kept"]:
                    if go:
                        got["kept"], got["look"] = _delete(sg, root, item, judged["tip"], seen, fetch, entry["notes"])
                        got["deleted"], got["refused"] = got["kept"] is None, got["look"] is not None
                    else:
                        got["kept"] = "nothing is deleted while the checkout cannot be settled"
                # Where the commit that was pushed is not here either, the branch never was: the record is another clone's at
                # the same path, which still needs it.
                got["elsewhere"] = bool(judged["tip"] is None and got["kept"] is None and item["path"] and item["head"]
                                        and not sg.sb.rev(root, item["head"]))
                done = go and (got["kept"] is None or judged["over"]) and not got["elsewhere"]
                if go and got["kept"] is None:
                    _untrack(sg, root, item)
        except Exception as e:  # one branch's trouble is its own
            got["kept"], done = _reason(e), False
        try:
            got["record"] = "kept" if item["path"] and os.path.lexists(item["path"]) else None
            listed = _worktrees(sg, root) if got["kept"] else []
            held = next((x for x in listed if x["branch"] == "refs/heads/" + item["branch"] and x["state"] != "other"), None)
            got["at"] = held and held["path"]  # no later run finds another repository's gone
            if held and held["own"] and not _elsewhere(listed, at["default"]):
                got["first"] = _on_the_way_off(sg, root, at)
            got["held"] = _held_there(root, listed, held) if held else None
            # A branch to look at that is checked out waits for the run after this one, which has to find it again.
            if done and not (got["look"] and got["at"]) and _still_recorded(op, item):
                op.remove(item["path"])
                got["record"] = "removed"
        except Exception as e:
            entry["notes"].append("the record of %s was not removed: %s" % (item["branch"], _reason(e)))
    if entry["default_at"] or any(got["look"] and got["at"] for got in entry["branches"]):
        _go_on(sg, op, root, known, entry["notes"])
    return entry


def _go_on(sg, op, root, known, notes):
    """Where the report has the user take the branch off the linked worktree at <root>, or remove that: the record of each of <known> that names it names
    another worktree now that is here, so that the next run starts from there."""
    try:
        listed = _worktrees(sg, root)
        stays = None if listed[0]["own"] else next((x["path"] for x in listed if not (x["own"] or x["state"])
                                                    and os.path.lexists(os.path.join(x["path"], ".git"))), None)
        for item in known if stays else ():
            rec = _still_recorded(op, item) if item.get("path") and os.path.realpath(item["repo_path"]) == root else None
            if rec:
                op.write(dict({field: rec[field] for field in op.FIELDS}, repo_path=stays))
    except Exception as e:
        notes.append("a record goes on naming %s: %s" % (_ar().short(root), _reason(e)))


def _settled(sg, op, plan):
    """What settle did, {repos, skipped}, for the merged and closed items of <plan>, which loses any that check would not
    have put there."""
    specs = None
    with contextlib.suppress(sg.NotRun, OSError):  # an item's kind says all the same which is specs
        specs = _common(sg, plan["specs"]["path"]) if plan["specs"]["path"] else None
    groups, skipped, repos, items = {}, [], [], plan["items"]
    plan["items"] = []  # those fit to print
    for item in items:
        if not isinstance(item, dict) or item.get("state") not in ("merged", "closed"):
            plan["items"] += [item] if isinstance(item, dict) and "state" in item else []
            continue
        name = ""  # quoted once the item is known to be fit to print
        try:
            _planned(sg, op, item)
            plan["items"].append(item)
            name = "%s in %s: " % (item["branch"], item["repo_path"])
            common = _checkout_of(sg, item)[1]
            now = sg._origin_head(item["repo_path"])
            if now not in (None, item["default"]) and (sg._may_be_default(now) or common != specs and item["kind"] != "specs"):
                raise ValueError("its default branch is another one now")
            _still_recorded(op, item)
            groups.setdefault((os.path.realpath(item["repo_path"]), item["default"]), (common, []))[1].append(item)
        except Exception as e:  # one item's trouble is its own
            path = item.get("path")
            skipped.append({"path": path if isinstance(path, str) else None, "reason": name + _reason(e)})
    for (root, _), (common, members) in groups.items():
        is_specs = common == specs or any(item["kind"] == "specs" for item in members)
        try:
            seen = sg.sb.rev(root, _full(members[0]["default_ref"]))
        except Exception as e:  # its configuration can be a file of a repository just moved, and nothing here was touched
            skipped += [{"path": item["path"], "reason": "%s in %s: %s" % (item["branch"], item["repo_path"], _reason(e))}
                        for item in members]
            continue
        repos.append(_settle_repo(sg, op, root, is_specs, members, seen, plan["items"]))
    return {"repos": repos, "skipped": skipped}


def cmd_settle(args):
    try:
        sg, op, plan = _sg(), _op(), _load_plan(args.plan)
        if plan["settled"]:
            raise ValueError("this plan is settled already")
    except Exception as e:
        print("after-merge: not run (%s)" % _reason(e), file=sys.stderr)
        return 2
    plan["settled"] = _settled(sg, op, plan)
    _save_plan(args.plan, plan)  # what was done is on file whatever becomes of its words
    plan["cleanup"] = _cleanup(sg, plan)
    _say(args.plan, plan)
    return 0


# ---- the superseded resume pointers ----

DUE = 20  # the removable files of one folder at which a cleanup is worth a pull request
CLEANUP = "cleanup/resume-pointers-"
PR_LIMIT = 1000  # open pull requests read; a repository with more gives no answer


def _now():
    return time.time()


def _specs_of(sg, specs, folders):
    """(the top level of the specs repository <specs>, its origin, all null where it has none, its _default, <folders>
    normalised, each once); ValueError where one is unusable."""
    folders = [posixpath.normpath(folder) for folder in folders]
    for folder in folders:
        if not sg.sb.classify(folder + "/dev-workflows/resume/x.md"):
            raise ValueError("a folder given is not one of the specs tree")
    top, why = _specs_top(sg, specs)
    if why:
        raise ValueError(why)
    origin = sg.owner_repo_of(top)
    at = _default(sg, top)
    if at is None:
        untold = _untold(sg, top, _heads(sg, top)[0], True)
        raise ValueError("%s: %s" % (untold, untold.fix))
    return top, origin, at, list(dict.fromkeys(folders))


def _found(sg, root, at, folders):
    """(the default branch's tip in the refs held, {folder: the paths that can be deleted there})."""
    tip = sg.sb.rev(root, _full(at["default_ref"]))
    return tip, {folder: _removable(sg, root, tip, folder) for folder in folders}


def _pointers_at(sg, root, commit, folder):
    """({name: content} of <folder>'s per-run pointers at <commit>, the legacy file's content or None). A link's
    content is the path it holds, so it is unreadable. NotRun where a partial clone lacks what it takes to tell."""
    def blobs(tree):
        out = {}
        there = sg.sb.blob(root, commit, tree)  # its id, None where there is none
        for entry in sg.sb.nul_list(sg.sb.git(root, "ls-tree", "-z", there)) if there else []:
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


def _pending(sg, root, service, at):
    """(host_answer, the url of an open pull request from a CLEANUP branch of origin's own, or None), <service> being its
    _service. On a GitLab whose word is missing, where git cannot tell a request to be open: such a branch that stands on
    origin and whose work <at>, the _default, lacks."""
    said, url = _ask(sg, service, lambda s: _open_cleanup(sg, s))
    if said != "gitlab":
        return said, url
    _, heads, requests = _heads(sg, root, True)
    if heads is None:
        return "no-answer", None
    for name, commit in heads.items():
        if name.startswith(CLEANUP) and not (sg.safe_branch(name) and _here(sg, root, commit, "refs/heads/" + name)
                                             and _landed(sg, root, commit, _full(at["default_ref"]))):
            n = max((n for n, last in requests.items() if last == commit), default=None)
            return said, name + (" (%s)" % _fo()._page(service["gitlab"], n) if n else "")
    return said, None


def _open_cleanup(sg, service):
    """_pending where the hosting service can say."""
    at = service["gitlab"]
    if at:
        limit = PR_READ
        said, got = _fo().asked(at, "merge_requests?" + urllib.parse.urlencode([
            ("state", "opened"), ("scope", "all"), ("per_page", limit)]))
    else:
        limit = PR_LIMIT
        said, got = _gh_json(sg, service, ["list"], "--state", "open", "--limit", str(limit), "--json",
                             PR_FIELDS + ",headRefName")
    if said != "answered":
        return said, None
    if not isinstance(got, list) or len(got) >= limit:
        return "malformed", None
    found = [_as_pull_request(at, x) for x in got] if at else [x if _valid_pr(sg, x, service["host"]) else None for x in got]
    names = [x and got[n].get("source_branch" if at else "headRefName") for n, x in enumerate(found)]
    if not all(isinstance(name, str) for name in names):
        return "malformed", None
    return said, next((pr["url"] for pr, name in zip(found, names) if name.startswith(CLEANUP)
                       and not pr["isCrossRepository"]), None)


def _cleanup(sg, plan):
    """{failed, due, pending, host_answer, opened} for the folders of <plan>'s merged items: due counts the superseded
    pointers of each folder that has DUE or more, and pending and host_answer are _pending's, asked where due holds any.
    None where there is no folder."""
    folders = [i["folder"] for i in plan["items"] if i["state"] == "merged" and i["folder"]]
    if not folders:
        return None
    got = {"failed": None, "due": {}, "pending": None, "host_answer": "answered", "opened": None}
    try:
        root, origin, at, folders = _specs_of(sg, plan["specs"]["path"], folders)
        got["due"] = {folder: len(paths) for folder, paths in _found(sg, root, at, folders)[1].items()
                      if len(paths) >= DUE}
        if got["due"]:
            got["host_answer"], got["pending"] = _pending(sg, root, _service(sg, root, origin), at)
    except Exception as e:
        got["failed"] = _reason(e)
    return got


def _deleting(sg, root, tip, paths, message):
    """A commit on <tip> that deletes <paths> and changes nothing else, on no ref. Its index is a file of its own
    outside the repository, so no checkout is touched, and none of the user's hooks runs on it (session-branch.py's
    _command); nor may the user's settings split that index into a shared part, which would stand in the git directory."""
    alone = {"settings": ("-c", "core.splitIndex=false")}
    with tempfile.TemporaryDirectory(prefix="after-merge-") as folder:
        env = {"GIT_INDEX_FILE": os.path.join(folder, "index")}
        sg.sb.git(root, "read-tree", tip, env=env, **alone)
        sg.sb.git(root, "update-index", "--force-remove", "-z", "--stdin", env=env, **alone,
                  data="".join(path + "\0" for path in paths).encode("utf-8", "surrogateescape"))
        tree = sg.sb.text(sg.sb.git(root, "write-tree", env=env, **alone))
    return sg.sb.commit_tree(root, tree, [tip], message + "\n")


def _cleanup_branches(sg, root):
    """{name: commit} of origin's CLEANUP branches, asked of origin itself."""
    r = _capped(sg, root, sg.LS_REMOTE_CAP, "ls-remote", "origin", "refs/heads/%s*" % CLEANUP)
    if r.returncode != 0:
        raise ValueError("origin's branches cannot be read: " + _said(sg, r))
    lines = [line.split("\t") for line in r.stdout.decode("utf-8", "replace").splitlines()]
    return {ref[len("refs/heads/"):]: oid for oid, ref in lines}


def _push_new(sg, root, sha, options=()):
    """Push <sha> to origin as a new branch, with the push options <options>: (its name, what git and the server printed).
    The name is today's, or the first -2, -3 after it that neither origin nor this repository has. The lease says the
    branch must not exist, so one made meanwhile is never moved."""
    today = CLEANUP + time.strftime("%Y-%m-%d", time.gmtime(_now()))
    held = _cleanup_branches(sg, root)
    for name in [today] + ["%s-%d" % (today, n) for n in range(2, 100)]:
        if name in held or sg.sb.rev(root, "refs/heads/" + name):
            continue
        r = _capped(sg, root, sg.CAP, "push", *[x for option in options for x in ("-o", option)], "--no-follow-tags",
                    "--recurse-submodules=no", "--force-with-lease=refs/heads/%s:" % name, "origin",
                    "%s:refs/heads/%s" % (sha, name))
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
        return name, (r.stderr + b"\n" + r.stdout).decode("utf-8", "replace")
    raise ValueError("no name is free for the branch")


def _open(sg, service, base, branch, title, body):
    """(number, url) of the pull request opened from <branch>, or one that stands though gh's call failed."""
    r = _gh(sg, service, ["create"], "--base", base, "--head", branch, "--title", title, "--body", body)
    for line in r.stdout.decode("utf-8", "replace").splitlines() if r.returncode == 0 else []:
        url = _PR_URL.match(line.strip())
        if url:
            return int(url.group(2)), line.strip()
    pr = _pull_request(sg, service, branch)[1]
    if pr and pr["state"] == "OPEN":
        return pr["number"], pr["url"]
    raise ValueError("%s was pushed, but its pull request was not opened: %s" % (
        branch, " ".join(sg.sb.quoted(r.stderr, ()).split()) or "gh exited %d" % r.returncode))


def _open_by_push(sg, root, gitlab, base, sha, title, body):
    """(branch, number, url, why there is no merge request) of <sha> pushed as _push_new does, a merge request into <base>
    asked for in that push, as forge.py asks for one."""
    fo = _fo()
    asked, bare = fo.plan(root, CLEANUP + "new", base, title, body), False
    try:
        branch, said = _push_new(sg, root, sha, asked["options"])
    except ValueError as e:
        if fo.NO_OPTIONS not in str(e):
            raise
        (branch, said), bare = _push_new(sg, root, sha), True
    got = fo.answer(root, dict(asked, branch=branch), said, gitlab)
    if bare and not got["request"]:
        return branch, None, None, "origin takes no push options, so open the merge request by hand: " + (
            got["new"] or fo._new(gitlab, branch, base, title))
    request = got["request"] or {"number": None, "url": None}
    why = None if got["request"] else "; ".join(x for x in (got["note"] or "GitLab did not say that it opened a merge request",
                                                            got["new"] and got["new"] + " opens one") if x)
    return branch, request["number"], request["url"], why


def cmd_prune(args):
    try:
        sg, plan = _sg(), _load_plan(args.plan)
        if not (plan["cleanup"] or {}).get("due"):
            raise ValueError("no folder of this plan is due")
        root, origin, at, folders = _specs_of(sg, plan["specs"]["path"], plan["cleanup"]["due"])
    except Exception as e:
        print("after-merge: not run (%s)" % _reason(e), file=sys.stderr)
        return 2
    got = {"branch": None, "pr": None, "url": None, "folders": [], "error": None}
    try:
        unfetched = _fetch(sg, root, at)
        if unfetched:
            raise ValueError("%s could not be fetched, so nothing was pushed: %s" % (at["default"], unfetched))
        tip, found = _found(sg, root, at, folders)
        paths = [path for some in found.values() for path in some]
        if not paths:
            raise ValueError("no resume pointer there can be deleted")
        service = _service(sg, root, origin)
        said, url = _pending(sg, root, service, at)
        if said not in _ar().ASKABLE:
            raise ValueError("whether a cleanup pull request is open cannot be told: %s" % said)
        if url:
            raise ValueError(("an earlier cleanup branch stands on origin: %s" if said == "gitlab" else
                              "a cleanup pull request is open already: %s") % url)
        title = "chore: remove %d superseded resume pointers" % len(paths)
        body = "Each file was read by a later resume pointer of its folder, which carries what was still open.\n\n"
        body += "".join("- `%s`: %d\n" % (folder, len(some)) for folder, some in found.items() if some)
        sha = _deleting(sg, root, tip, paths, title)
        if service["gitlab"]:
            got["branch"], got["pr"], got["url"], got["error"] = _open_by_push(
                sg, root, service["gitlab"], at["default"], sha, title, body)
        else:
            got["branch"] = _push_new(sg, root, sha)[0]
        got["folders"] = [{"folder": folder, "count": len(some)} for folder, some in found.items() if some]
        if not service["gitlab"]:
            got["pr"], got["url"] = _open(sg, service, at["default"], got["branch"], title, body)
    except Exception as e:
        got["error"] = _reason(e)
    plan["cleanup"]["opened"] = got
    _say(args.plan, plan)
    return 0


# ---- the checks and the open pointers of the units ----

_SCAN = re.compile(r"## [0-9]{4}-[0-9]{2}-[0-9]{2} \u2014 /security-workflows:scan\b")  # that command's step 7.3
SCANS = ("scan", "import")  # the kinds that record a scan of a unit's work; a verify reads the files of findings alone
FULL_SCAN = ("scan.full", "scan")  # a scan's mode, by Claude Security's name now and before: register.py's two lists
CHANGE_SCAN = ("scan.changes", "scan.commit", "changes", "commit")
ONE_COMMIT = ("scan.commit", "commit")  # those of them that read the change of one commit, whatever the base is
STEPS = 50  # a branch's commits read to tell whether another commit holds its work
TRACKED = "refs/remotes/origin/"
OFFLINE = {"GIT_ALLOW_PROTOCOL": "none", "GIT_NO_LAZY_FETCH": "1"}  # the second is not known to every git 2.43


@contextlib.contextmanager
def _environment(values):
    """While this stands, every git call inherits <values>, {name: value}."""
    saved = {name: os.environ.get(name) for name in values}
    os.environ.update(values)
    try:
        yield
    finally:
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


def _branches(sg, specs, at, heads=None):
    """The commits that can hold a unit's records in the specs repository <specs>, whose _default is <at>: (all of them,
    the default branch's first; those of the session branch, for the pointers; whether session-branch mode is set and
    its branch is not here). A tracking ref counts where origin has its branch, by <heads> (_heads), or did not say."""
    def there(ref):
        return heads is None or not ref.startswith(TRACKED) or ref[len(TRACKED):] in heads

    mode = sg.sb.mode(specs, at["default"])
    session = [] if mode["mode"] == "off" or not mode["branch"] else [
        "refs/heads/" + mode["branch"], "refs/remotes/origin/" + mode["branch"]]
    session = [commit for commit in (sg.sb.rev(specs, ref) for ref in session if there(ref)) if commit]
    commits = [sg.sb.rev(specs, _full(at["default_ref"])), sg.sb.rev(specs, "refs/heads/" + at["default"])]
    for line in sg.sb.text(sg.sb.git(specs, "for-each-ref", "--format=%(objectname) %(refname)", "refs/heads",
                                     "refs/remotes/origin")).splitlines():
        commit, ref = line.split(" ", 1)
        if there(ref) and sg.branch_key(re.sub(r"\Arefs/(heads|remotes/origin)/", "", ref), ())["plugin_branch"]:
            commits.append(commit)
    return (list(dict.fromkeys(commit for commit in commits + session if commit)),
            session if mode["mode"] == "on" else [], mode["mode"] != "off" and not session)


def _held(sg, root, commits, paths):
    """({path: [each content it has at <commits>, None for one that cannot be read]}, whether every commit could be
    listed), for the files <paths> name, a path that ends in / naming a directory's."""
    found, whole = {}, True
    for commit in commits:
        listed = sg.sb.git(root, "ls-tree", "-z", commit, "--", *paths, check=False)
        whole = whole and listed.returncode == 0
        for entry in sg.sb.nul_list(listed) if listed.returncode == 0 else []:
            about, path = entry.split("\t", 1)
            mode, _, oid = about.split(" ")
            if mode.startswith("100"):  # a regular file
                found.setdefault(path, {})[oid] = None
    oids = list(dict.fromkeys(oid for held in found.values() for oid in held))
    out = sg.sb.git(root, "cat-file", "--batch", data="".join(oid + "\n" for oid in oids).encode(),
                    check=False).stdout if oids else b""
    texts, at = {}, 0
    while b"\n" in out[at:]:  # git stops part way where it may not fetch an object, so what is missing is unread
        end = out.index(b"\n", at)
        head, at = out[at:end].split(), end + 1
        if len(head) == 3:
            size = int(head[2])
            if at + size <= len(out):
                texts[head[0].decode()] = out[at:at + size].decode("utf-8", "replace")
            at += size + 1
    return {path: [texts.get(oid) for oid in held] for path, held in found.items()}, whole


def _all_blocks(texts, heading):
    """_blocks of <texts> as one append-only file, a block that several of them hold taken once."""
    found = []
    for text in texts:
        for block, entries in _blocks(text, heading):
            if not any(block.string == b.string and entries == e for b, e in found):
                found.append((block, entries))
    return found


def _instant(entries):
    """The instant a block's entries share as their at: (implementation-format §1), or None."""
    said = {entry.get("at", "") for entry in entries}
    if len(said) == 1 and _op()._AT.match(min(said)):
        try:
            return datetime.datetime.strptime(min(said), "%Y-%m-%dT%H:%M:%SZ")
        except ValueError:  # it names no real time
            pass
    return None


def _latest(texts, slug):
    """{commit, branch, pushed, at} of the latest implementation.md block naming <slug>, by implementation-format §5's
    Latest, earlier and earliest, at being its _instant; None where no block does, or the latest cannot be told."""
    blocks = [(block, entries) for block, entries in _all_blocks(texts, _BLOCK)
              if any(_word(entry, "repo") == slug for entry in entries)]
    try:  # with no instant a block stands at the earliest one its heading's date can name anywhere
        stands = [_instant(entries) or datetime.datetime.strptime(block.group(1), "%Y-%m-%d")
                  - datetime.timedelta(hours=14) for block, entries in blocks]
    except (ValueError, OverflowError):
        return None
    last = [(block.string, entries) for (block, entries), at in zip(blocks, stands) if at == max(stands)]
    if len(last) > 1:  # the one further down, in a file that holds them all: two files give them no order
        for text in texts:
            here = [(block.string, entries) for block, entries in _blocks(text, _BLOCK)]
            if all(block in here for block in last):
                last = [max(last, key=here.index)]
                break
    if len(last) != 1:
        return None
    entries = last[0][1]
    entry = [entry for entry in entries if _word(entry, "repo") == slug][-1]
    return dict({field: _word(entry, field) for field in ("commit", "branch", "pushed")}, at=_instant(entries))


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


def _named(sg, root, commit):
    """The commit a file records as <commit>, or None: it is outside a commit's shape (implementation-format §5, A
    recorded branch name), not here, or short for several. A ref can bear such a name, and is none."""
    found = sg.sb.rev(root, commit) if re.fullmatch(r"[0-9a-f]{4,64}", commit) else None
    return found if found and found.startswith(commit) else None


def _date(sg, root, commit):
    """The time <commit> was committed, in seconds."""
    return int(sg.sb.text(sg.sb.git(root, "rev-list", "-1", "--timestamp", commit)).split()[0])


def _adds_nothing(sg, root, onto, base, work):
    """Whether merging the change from <base> to <work> into <onto> leaves <onto> as it is; None where git could not
    merge. A conflict is a change. git merges by what the files hold alone, since an attribute can name a driver that
    keeps one side: --attr-source passes the files' own attributes over, neither the user's attributes file nor the
    system's is read, and the merge runs in an empty repository that borrows <root>'s objects, where neither
    info/attributes nor a driver of any configuration is known. The objects it writes stay there too."""
    ids = [sg.sb.rev(root, commit) for commit in (base, onto, work)]
    if None in ids:
        return None
    own, form, empty = (sg.sb.text(sg.sb.git(root, *args)) for args in (
        ("rev-parse", "--path-format=absolute", "--git-path", "objects"), ("rev-parse", "--show-object-format"),
        ("hash-object", "-t", "tree", os.devnull)))
    with tempfile.TemporaryDirectory(prefix="after-merge-") as bare:
        env = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        sg.sb.git(root, "init", "-q", "--bare", "--template=", "--object-format=" + form, bare, env=env)
        # Quoted, since git splits the list at each colon.
        own = '"%s"' % own.replace("\\", "\\\\").replace('"', '\\"')
        env.update(GIT_DIR=bare, GIT_ALTERNATE_OBJECT_DIRECTORIES=own, GIT_ATTR_NOSYSTEM="1")
        r = sg.sb.git(root, "merge-tree", "--write-tree", "--merge-base=" + ids[0], *ids[1:], check=False, env=env,
                      settings=("-c", "core.attributesFile=" + os.devnull, "--attr-source=" + empty))
    tree = (sg.sb.text(r).splitlines() or [""])[0]
    if r.returncode not in (0, 1) or not _OID.match(tree):
        return None
    return r.returncode == 0 and tree == sg.sb.text(sg.sb.git(root, "rev-parse", onto + "^{tree}"))


def _holds_work(sg, root, onto, work):
    """Whether the commit <onto> holds the work of the commit <work>: True, False where a part of it changes <onto>, so
    is not there or was written over since, None where git cannot tell. What each commit of the branch and those after
    it changed is read as one: the branch's whole change alone hides a commit that undid part of an earlier one, and
    the last commit's alone may be nothing at all."""
    if sg.sb.is_ancestor(root, work, onto):
        return True
    base = sg.sb.text(sg.sb.git(root, "merge-base", work, onto, check=False))
    if not base or not sg.sb.git(root, "diff-tree", "--quiet", base, work, check=False).returncode:
        return None  # no history in common, or no change to look for
    steps = sg.sb.text(sg.sb.git(root, "rev-list", "--first-parent", "--max-count=%d" % (STEPS + 1), work, "--not",
                                 onto)).split()
    if len(steps) > STEPS:
        return None
    for step in steps:
        said = _adds_nothing(sg, root, onto, step + "^", work)
        if not said:
            return said
    return True


def _merge_of(sg, root, built, branch, commit):
    """The merge commit <commit> of <branch>'s pull request where it merged the work of the block <built> (_latest),
    else None: it is not here, or the block is another branch's, never pushed, or later than the merge."""
    if not commit or built["branch"] != branch or built["pushed"] != "true" or not sg.sb.rev(root, commit):
        return None
    work = _named(sg, root, built["commit"])
    dates = [_date(sg, root, work)] if work else []
    dates += [built["at"].replace(tzinfo=datetime.timezone.utc).timestamp()] if built["at"] else []
    return commit if dates and max(dates) <= _date(sg, root, commit) else None


def _ran_on(sg, root, built, merge, checked):
    """True where the commit <checked> holds the work the commit <built> recorded, False where it is older code, None
    where git shows neither. <merge> is _merge_of's answer."""
    built, checked = _named(sg, root, built), _named(sg, root, checked)
    if not checked:
        return None
    if merge and sg.sb.is_ancestor(root, merge, checked):
        return True
    if not built:
        return None
    if sg.sb.is_ancestor(root, built, checked):
        return True
    if sg.sb.is_ancestor(root, checked, built):
        return False
    held = _holds_work(sg, root, checked, built)
    if held is not False:
        return held
    # Not merely an ancestor of the merge: so is the merged branch, whose review may have rewritten the work.
    if merge and sg.sb.is_ancestor(root, checked, merge + "^"):
        return False
    before = built + "^"
    if sg.sb.rev(root, before) and _holds_work(sg, root, before, checked) \
            and _adds_nothing(sg, root, checked, before, built) is False:
        return False
    return None


def _scan_folder(text):
    """The folder of the scan a run record of the security register recorded, or None: kept_in's where it has one, since
    folder is then a sentence for an older register.py (security-register-format §2)."""
    try:
        scan = json.loads(text)["scan"]
        folder = scan["kept_in"] if "kept_in" in scan else scan["folder"]
    except (ValueError, KeyError, TypeError, RecursionError):
        return None
    return folder if isinstance(folder, str) else None


def _recorded_scan(text, ours, ran, noted):
    """[<ran>'s answer] for a run record of the security register (security-register-format §2), or [] where it says
    nothing of the unit, whose key <ours> knows and whose _security.md names the scan folders <noted>. A change scan
    read what its commit has and its base has not. Whether the work was scanned cannot be told of a scan at a commit that
    holds it where the scan read a part alone, a scope's or one commit's, where Claude Security calls it unverified, as
    where none of its researchers returned, or where its mode is not known here."""
    try:
        record = json.loads(text)
        kind, unit, scan = record["kind"], record["unit"], record["scan"]
        if kind not in SCANS:
            return []
        said, own = ran(scan["commit"]), isinstance(unit, str) and ours(unit) or _scan_folder(text) in noted
        scope = [part.rstrip("/") for part in scan["scope"]]
        told = (not said or scan["verified"] is True and (not scope or "" in scope or "." in scope)
                and scan["mode"] in FULL_SCAN + CHANGE_SCAN and scan["mode"] not in ONE_COMMIT)
        if scan["mode"] not in CHANGE_SCAN:
            return [said if told else None]
        base = ran(scan["base"]) if said and scan["base"] else None
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return [None]
    if base or not (said or own):
        return []
    return [said if told and (own or base is False) else None]


def _answer(ran):
    """run, not-run or unknown for _ran_on's answers on each commit a check's records name."""
    return "run" if True in ran else "unknown" if None in ran else "not-run"


def _checks(sg, specs, unit, slug, commits, lost, root, branch, merge_commit):
    """(conformance, scan) for the unit at <unit>, its records read at <commits> of <specs>, the code in <root>. <lost>
    says that a branch which can hold more of them is not here."""
    above = [unit]
    while not posixpath.basename(above[-1]).startswith("PRD-") and "/" in posixpath.dirname(above[-1]):
        above.append(posixpath.dirname(above[-1]))
    runs = "security/%s/runs/" % slug
    named = re.fullmatch(r"[A-Za-z0-9._-]+", slug) and slug not in (".", "..")  # else it has no register
    files, whole = _held(sg, specs, commits, ["%s/%s" % (unit, name) for name in ("implementation.md", "_security.md")]
                         + [folder + "/_conformance.md" for folder in above] + ([runs] if named else []))
    blocks = files.get(unit + "/implementation.md", [])
    built = _latest(blocks, slug) if whole and None not in blocks else None
    if built is None:
        return "unknown", "unknown"
    merge = _merge_of(sg, root, built, branch, merge_commit)
    seen = {}

    def ran(commit):
        if commit not in seen:
            seen[commit] = _ran_on(sg, root, built["commit"], merge, commit)
        return seen[commit]

    def ours(key):
        """Whether the unit's folder is named for <key> and none above it is: an Epic's key can extend its PRD's."""
        return [folder for folder in above if sg._prefixed(posixpath.basename(folder), key)] == [unit]

    conformed, scanned = [None] if lost else [], [None] if lost else []
    recorded = {_scan_folder(text) for path, texts in files.items() if path.startswith(runs)
                for text in texts if text}
    notes = [(entry, re.search(r"\bsecurity/%s/scans/([^/\s]+)" % re.escape(slug), entry.get("scan", "")))
             for text in files.get(unit + "/_security.md", []) for _, entries in _blocks(text or "", _SCAN)
             for entry in entries if _word(entry, "repo") == slug]
    noted = {folder.group(1) for _, folder in notes if folder}
    # A scan's run record says what the block leaves out, its scope: where there is one, it decides.
    scanned += [ran(_word(entry, "commit")) for entry, folder in notes
                if _word(entry, "kind").rstrip(",") in SCANS and not (folder and folder.group(1) in recorded)]
    for path, texts in files.items():
        for text in texts:
            if path.endswith("/_conformance.md"):
                conformed += [None] if text is None else [ran(commit) for commit in _conformed(text, slug)]
            elif path.startswith(runs) and path.endswith(".json"):
                scanned += [None] if text is None else _recorded_scan(text, ours, ran, noted)
            elif path.endswith("/_security.md") and text is None:
                scanned.append(None)
    return _answer(conformed), _answer(scanned)


def _open_pointers(sg, root, default, session, folder):
    """([(name, text)] of the resume pointers resume_pointers.py finds open in <folder>, the legacy resume.md first, the text of
    each that stands there, open or not), over the files the default branch's commit and the session branch's hold together.
    Where both hold one, it is the default branch's, save the legacy one, which session-branch mode keeps whole on its
    branch."""
    held = {commit: _pointers_at(sg, root, commit, folder) for commit in [default] + session}
    files = {}
    for commit in [default] + session:
        files = {**held[commit][0], **files}
    legacy = next((held[commit][1] for commit in session + [default] if held[commit][1] is not None), None)
    got = _rp().classify(files, legacy, None)
    return ([("resume.md", legacy)] if got["legacy"] == "open" else []) + [(name, files[name]) for name in got["open"]], [
        *files.values(), *([] if legacy is None else [legacy])]


def _folder(sg, specs, commits, session, folder):
    """What the PRD or BRD folder <folder> says at <commits> and <session> (_branches): {failed, pointers: its open ones,
    in resume_pointers.py's words (about), ran: {"<command, without its plugin> <key>": when the newest pointer by it was
    written}, off every pointer there, open or not, since each command leaves one and the record of its pull request goes once
    that has merged, built: whether a specification.md or a design.md stands under it, key: its own}."""
    with open(os.path.join(HERE, "command-namespaces.json"), encoding="utf-8") as fh:
        commands = {"/%s:%s" % (plugin, name) for plugin, names in json.load(fh).items() for name in names}
    found, texts = _open_pointers(sg, specs, commits[0], session, folder)
    pointers = [dict(_rp().about(text, commands), name=name if name == "resume.md" else "resume/" + name)
                for name, text in found]
    ran = {}
    for said in (_rp().about(text, commands) for text in texts):
        if said["last"] and said["key"] and said["at"]:
            name = "%s %s" % (said["last"], said["key"])
            ran[name] = max(ran.get(name, ""), said["at"])
    files = sg.sb.nul_list(sg.sb.git(specs, "ls-tree", "-r", "-z", "--name-only", commits[0], "--", folder + "/"))
    return {"failed": None, "pointers": pointers, "ran": ran, "key": (_carrier_at(sg, specs, commits[0], folder) or (None, None))[1],
            "built": any(posixpath.basename(f) in ("specification.md", "design.md") for f in files)}


def _repos_of(sg, specs, commits, unit):
    """The repositories the implementation.md of the unit at <unit> names, at any of <commits>."""
    texts = _held(sg, specs, commits, [unit + "/implementation.md"])[0].get(unit + "/implementation.md", [])
    return list(dict.fromkeys(_word(entry, "repo") for text in texts if text for _, entries in _blocks(text, _BLOCK)
                              for entry in entries if _word(entry, "repo")))


def _brought(sg, specs, onto, path):
    """Whether the commit by which <onto>, the default branch, got the resume pointer <path> as it stands brought work with
    it. The pointer then came in on the branch its run handed off, and that run's own request has merged. A session
    branch's brings session files alone, and so does the pointer's own commit where each came in as it was."""
    commit = sg.sb.text(sg.sb.git(specs, "log", "-1", "--first-parent", "-m", "--format=%H", onto, "--", path))
    if not commit or not sg.sb.rev(specs, commit + "^"):
        return False
    paths = sg.sb.nul_list(sg.sb.git(specs, "diff-tree", "-r", "-z", "--no-renames", "--name-only", commit + "^", commit))
    return not all(map(sg.sb.classify, paths))


def _merged_since(sg, item, onto, when):
    """Whether <item>, which has merged, did so after the instant <when>: by the hosting service's time, or, where git alone
    answers, since the default branch as it stood then, by its own commits' times, lacks the pushed commit's work that it
    has now. False where neither says."""
    if item["merged_at"]:
        return item["merged_at"] > when
    root, head = item["repo_path"], item["head"]
    then = sg.sb.text(sg.sb.git(root, "rev-list", "-1", "--first-parent", "--before=" + when, onto))
    return bool(then and _landed(sg, root, head, onto)) and not _landed(sg, root, head, then)


def _request_of(sg, specs, onto, folder, pointer, items, known):
    """{branch, merged} of the request that the run which wrote <pointer>, of <folder>, opened for its work in the specs
    repository, the one a merge clause behind its step waits for; None where nothing here says which that is. It has merged,
    with no branch to name, where the pointer reached <onto> with work (_brought). Else it is the newest of the unit's
    records <known> from before the pointer was written, where the same command made it: open, or merged since. No record of
    the unit, or of the key the step is on, may be left that this run does not know to have merged."""
    keys = {pointer["key"], *(key for _, key in pointer["commands"][:1])}
    end = pointer["at"] and (_utc(pointer["at"]) + CLOCKS).strftime("%Y-%m-%dT%H:%M:%SZ")
    mine = sorted((r for r in known if r["kind"] == "specs" and r["key"] in keys and not (end and r["at"] > end)),
                  key=lambda r: r["at"])
    held = {i["path"]: i for i in items if i["path"]}
    left = [r for r in mine if held.get(r["path"], {"state": None})["state"] != "merged"]
    # Not the one file that every run once wrote over: the branch at hand can hold a later text than <onto> does.
    if not left and pointer["name"] != "resume.md" and _brought(sg, specs, onto, "%s/dev-workflows/%s" % (
            folder, pointer["name"])):
        return {"branch": None, "merged": True}
    if not end or not mine or left not in ([], mine[-1:]):
        return None
    item = held.get(mine[-1]["path"])
    if not item or item["key"] != pointer["key"] or item["command"].rpartition(":")[2] != pointer["last"]:
        return None
    if left:
        return {"branch": item["branch"], "merged": False} if item["state"] not in ("closed", "merged") else None
    return {"branch": item["branch"], "merged": True} if _merged_since(sg, item, _full(item["default_ref"]), pointer["at"]) \
        else None


def _looked(sg, specs, at, heads, items, asked, own, known=()):
    """What the units of <items> (after_merge_report.py's) left open, read in the specs repository <specs>, whose _default is <at>
    and origin's branches <heads>, or else in <own>, the {folder, unit_folder} of the key <asked> the run was given: {folders: {folder:
    _folder's}, repos: {key: the repositories its implementation.md names}, checks: {"<key> <slug>": _checks' answers for
    its newest code item there}, failed: {the same: why there are none}}. <known> are this specs repository's records. It
    writes nothing and fetches nothing, so an object a partial clone lacks can leave an answer unknown."""
    out = {"checks": {}, "failed": {}, "repos": {}, "folders": {}}
    units = {key: i for key in _ar().units(items) for i in _ar().placed(items, key) if i["folder"]} or (
        {asked: own} if own else {})
    blank = {"pointers": [], "ran": {}, "built": False, "key": None}
    with _environment(OFFLINE):
        try:
            commits, session, lost = _branches(sg, specs, at, heads)
        except Exception as e:
            commits, trouble = [], _reason(e)
        for folder in dict.fromkeys(unit["folder"] for unit in units.values()):
            try:
                out["folders"][folder] = _folder(sg, specs, commits, session, folder) if commits \
                    else dict(blank, failed=trouble)
            except Exception as e:  # one folder's trouble is its own
                out["folders"][folder] = dict(blank, failed=_reason(e))
            for pointer in out["folders"][folder]["pointers"]:
                pointer["request"] = None
                with contextlib.suppress(Exception):  # not told is not known
                    pointer["request"] = _request_of(sg, specs, commits[0], folder, pointer, items, known)
        for key, unit in units.items():
            for item in _ar().newest_code(items, key) if commits else []:
                name, merged = "%s %s" % (key, item["slug"]), item["state"] == "merged" and item["merge_commit"]
                try:
                    said = _checks(sg, specs, unit["unit_folder"], item["slug"].rpartition("/")[2], commits, lost,
                                   item["repo_path"], *((item["branch"], merged) if merged else (None, None)))
                    out["checks"][name] = dict(zip(("conformance", "scan"), said))
                except Exception as e:  # as above
                    out["failed"][name] = _reason(e)
            with contextlib.suppress(Exception):
                out["repos"][key] = _repos_of(sg, specs, commits, unit["unit_folder"])
    return out


# ---- the command line ----

def parser():
    ap = argparse.ArgumentParser(prog="after-merge.py", allow_abbrev=False)
    sub = ap.add_subparsers(dest="verb", required=True)
    record = sub.add_parser("record", allow_abbrev=False, help="record a pushed branch")
    for flag in ("--repo", "--branch", "--kind", "--command"):
        record.add_argument(flag, required=True)
    for flag in ("--pr", "--url", "--key"):
        record.add_argument(flag)
    record.set_defaults(func=cmd_record)
    checking = sub.add_parser("check", allow_abbrev=False, help="what became of the recorded pull requests")
    checking.add_argument("--key")
    checking.add_argument("--cwd")
    checking.add_argument("--specs", default=os.environ.get("SPECS_PATH"))
    checking.set_defaults(func=cmd_check)
    for verb, func, what in (("settle", cmd_settle, "bring the repositories of merged pull requests back"),
                             ("prune", cmd_prune, "open a pull request that deletes the superseded resume pointers")):
        doing = sub.add_parser(verb, allow_abbrev=False, help=what)
        doing.add_argument("--plan", required=True)
        doing.set_defaults(func=func)
    return ap


def _english(env):
    """What to change of <env> so that git's messages come in English, which forge.py's git_said and other looks at git's
    words read; {name: value, None to unset it}. Nothing else of the user's locale changes for what git runs: a clean filter's
    result decides whether a file counts as changed, and can hang on its character set or its sort order. LC_ALL stands
    above each of the others, so its value goes to those first."""
    out, over = {"LANGUAGE": "", "LC_MESSAGES": "C"}, env.get("LC_ALL")
    if over:
        out.update(dict.fromkeys(CATEGORIES, over))
        out["LC_ALL"] = None
    return out


CATEGORIES = ("LC_CTYPE", "LC_COLLATE", "LC_NUMERIC", "LC_TIME", "LC_MONETARY", "LC_PAPER", "LC_NAME", "LC_ADDRESS",
              "LC_TELEPHONE", "LC_MEASUREMENT", "LC_IDENTIFICATION")  # all but the messages; a Mac has the first five


def main(argv):
    if argv[:1] == ["--selftest"]:
        return _run_selftest(argv[1:])
    for name, value in _english(os.environ).items():
        os.environ.pop(name, None)
        if value is not None:
            os.environ[name] = value
    args = parser().parse_args(argv)
    return args.func(args)


def _load_selftest():
    """The selftest, once: executed in this module's namespace, since its tests reach the script through its own names and
    patch it there. 0, or 2 where the file is not there to run, cannot be read, or rebinds a name this module held, since the
    script's own code would then meet the file's object under that name."""
    path, scope = os.path.normpath(SELFTEST_FILE), globals()
    if "GROUPS" in scope:
        return 0
    try:
        with open(path, encoding="utf-8") as fh:
            source = fh.read()
    except (FileNotFoundError, NotADirectoryError):
        print("after-merge: not run (the selftest is not shipped with the plugin; run it from the repository: %s is not there)" %
              path, file=sys.stderr)
        return 2
    except OSError as e:
        print("after-merge: not run (the selftest could not be read: %s: %s)" % (path, e.strerror), file=sys.stderr)
        return 2
    before = dict(scope)
    exec(compile(source, path, "exec"), scope)
    rebound = sorted(name for name, value in before.items() if scope.get(name, value) is not value)
    if rebound:
        print("after-merge: not run (the selftest file redefines a name of the script: %s)" % ", ".join(rebound), file=sys.stderr)
        return 2
    return 0


def _run_selftest(args):
    return _load_selftest() or globals()["selftest"](args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
