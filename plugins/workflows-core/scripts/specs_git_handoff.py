"""specs_git_handoff.py — for specs-git.py, the code of workflows-core:phase-handoff's gates and of the calls that move
the specs checkout.

It holds others_open, the open-run test a call makes before it moves the checkout, and the question that test returns
(workflows-core:specs-repo-git §3.5's *A re-run asks before it moves*, phase-handoff §3.3's *Row C's repair*, §6.2's
*Switch* and §2.2's *The move asks first*); require_on_main, phase-handoff §3's gate, which reads the checkout and writes nothing, save its --repair
call, row C's repair, which moves the checkout and records the path in the run's record (_repair); branch_check,
phase-handoff §6's check, which writes nothing but its fetch of origin's branches and that fetch's outcome in the run's record, and branch_switch, its --switch call, §6.2's switch; open_runs, the
open-run read a stop a caller words itself makes (§4.4), which writes nothing; ignored, the one
read of a copy an ignore rule hides (§4.4's *An ignored copy before a switch, a merge or a pull*); and locate,
workflows-core:addressing §3's *A not-found stop looks on the refs first*, which writes nothing but its fetch of the
default branch; resolve_branch, phase-handoff §2.2's branch read without a move, which branch-check's reuse and the
handoff's act call share; handoff_prepare and handoff_answer, §4.3's consent step and its recorded answer,
which move nothing and ask nothing about another open run -- the answer, on a decline, §4.1's Declined by the user line and the paths recorded for the run's
terminal commit, which an answer recorded again, or the choice asked again, takes off (§4.1's *A consent choice asked
again*), save under --later, which marks the entry later and leaves both to the call made again without it, or, where
the run stops first, to specs-git.py end; and handoff_act, §2's handoff-to-main on that answer -- §2.1's gate, §2.2's branch and the move
onto it, asking first where another run of the session is open on HEAD's branch (§2.2's *The move asks first*), and
the branch recorded in the run's record; then §2.3's stage (an ignored declared path staged with add -f [M7]), §2.4's
commit and §2.5's push, or §2.3's *Nothing staged*, and §4.1's line of the row it ends on, naming handoff pr in its
next where §2.6 runs; and handoff_pr, §2.6's pull request for the branch act left -- B78's probe, the open, §4.1's
line of the row it reaches, and the record of the branch it leaves to merge. specs-git.py loads it only for require-on-main, branch-check, open-runs, ask-origin, ignored, locate and handoff,
and where a start that is not its run's first, or a start's replay of HEAD's branch, reaches a move
(_moving_question), as specs_git_tail.py is loaded only by tail and end --profile, so a copy of that script without
this module still runs its primitives and every first start. Its functions take as host the namespace specs-git.py's _handoff_host() builds, and import nothing from that script. Every line it returns is a template of
specs_git_lines, pinned to the reference that words it, so no wording lives here. Python standard library only.
"""

import collections
import contextlib
import hashlib
import io
import json
import os
import posixpath
import re
import shlex
import shutil
import stat
import tempfile
import time
import types
import unicodedata

VERSION = 1


def others_open(host, specs, session, own_started, ended, move):
    """specs-repo-git §3.5's *A re-run asks before it moves*, made before one move of the checkout -- a re-run's or a
    continuation's, row C's repair (phase-handoff §3.3's *Row C's repair*), branch-check's switch or its fast-forward of the run's own branch (§6.2), or the
    handoff's switch or cut -- in its act call, before the move itself (§2.2's *The move asks first*), its consent step asking nothing
    (§4.3's *The consent step asks no question about another open run*): the open-run
    test (host.open_runs_of) on HEAD's branch in the repository whose top level is <specs>, over every record of the
    session <session> but the run's own -- the one state.find names by <own_started> for move["command"], none where
    <own_started> is None, a run with no record -- whichever run started first. Where every run it finds is named by a
    stamp of <ended> (the call's --ended), (None, the stamps whose protection it ended, host.end_protection -- none
    where it found none), and the move goes on. Otherwise (ask, []), nothing written: ask is the question, kind moving;
    runs, each run it found that no stamp names, as the start's question names them (host.ask_runs); print,
    ask.open-run.moving, the line above the array; choices, the moving array, ask.choice.finished then ask.choice.wait;
    and on, what each option leads to -- "1" the answer call, move["call"] given every stamp of <ended> and then each
    run of this ask's, each once, in move["timeout_ms"], and "2" the wait, ask.wait naming the move, and wait: true.
    <move> is {command, the move, call, timeout_ms}: the command now running, the move's name as ask.wait's <the move>
    takes it, rendered, and the answer call's builder, which takes the stamps, and timeout."""
    state, lines = host.state, host.lines
    head = host.head_branch(specs)
    own = state.find(session, move["command"], own_started)[0] if own_started else None
    found = host.open_runs_of(state, session, head, specs, time.time(), own=own)
    unnamed = [(full, rec) for full, rec in found if rec.get("started") not in ended]
    if not unnamed:
        return None, host.end_protection(state, session, move["command"], found, ended)
    runs, shown = host.ask_runs(lines, head, unnamed)
    pins = {"<branch>": head, "<runs>": shown, "<this command>": move["command"]}
    stamps = list(dict.fromkeys(list(ended) + [r["started"] for r in runs]))
    wait = lines.fill("ask.wait", {"<runs>": shown, "<branch>": head, "<the move>": move["the move"]})
    return {"kind": "moving", "runs": runs, "print": [lines.fill("ask.open-run.moving", pins)],
            "choices": [lines.T["ask.choice.finished"], lines.T["ask.choice.wait"]],
            "on": {"1": {"run": move["call"](stamps), "timeout_ms": move["timeout_ms"]},
                   "2": {"print": [wait], "wait": True}}}, []


# The Bash call's timeout for a gate call the skill makes, an answer call among them (row C's --repair and
# --repair-declined): a capped pull and a capped gh probe fit in it many times over.
GATE_TIMEOUT_MS = 600000
GH_CAP = 30  # seconds: a gh call's cap, as an ls-remote's (the global constraints' bounded calls)
PULL_CAP = 60  # seconds: row C's repair's pull, and branch-check's fast-forward, as the preflight caps a pull
_PLUGIN_REF = re.compile(r"refs/(?:remotes/origin|heads)/(.+)\Z", re.S)


class _Unread(Exception):
    """A read of the gate that answered no question: git exited other than the primitive's two answers, as a diff does
    on a blob a partial clone lacks and will not fetch, or a tree on the way to the path is one such a clone lacks
    (phase-handoff §3.6, *A partial clone*). Its text is git's first line, redacted."""


class _Filtered(_Unread):
    """A copy the gate did not read because a filter driver applies to it: row G, in that form of its Fix."""


@contextlib.contextmanager
def _no_lazy_fetch():
    """GIT_NO_LAZY_FETCH=1 in the environment every git call inherits, for the gate's reads: a partial clone fetches
    nothing outside the capped calls (§3.6). The value before it is put back after."""
    before = os.environ.get("GIT_NO_LAZY_FETCH")
    os.environ["GIT_NO_LAZY_FETCH"] = "1"
    try:
        yield
    finally:
        if before is None:
            os.environ.pop("GIT_NO_LAZY_FETCH", None)
        else:
            os.environ["GIT_NO_LAZY_FETCH"] = before


def _answer(host, root, *args):
    """The exit of a read whose two answers are 0 and 1; _Unread on any other exit."""
    r = host.sb.git(root, *args, check=False)
    if r.returncode not in (0, 1):
        raise _Unread(host.first_line(r, error=True))
    return r.returncode


def _obj(ref, path):
    """§3.2's object name, read from SPECS_PATH: <ref>:./<path>, the ./ required."""
    return "%s:./%s" % (ref, path)


def _spec(path):
    """<path> as the one pathspec a read takes: literal, from SPECS_PATH."""
    return ":(literal)./" + path


def _partial(host, root):
    """Whether the repository at <root> is a partial clone, which fetches an object only when a read needs it:
    extensions.partialClone set, or a remote's promisor or partialclonefilter key (§3.6)."""
    return host.sb.partial(root)


def _holds(host, root, ref, path, partial=False):
    """Whether <ref> holds an entry at <path>: §3.2's on-default and branch-scan primitives, read with rev-parse, which
    reads trees and no blob, so a clone that lacks the blob answers as cat-file -e does where it is there (§3.6). Where
    that read finds none in a partial clone (<partial>), each tree on the way to the path is read (session-branch.py's
    missing_tree), from <ref>'s commit
    down -- the repository's top level first, so SPECS_PATH's own prefix too -- and a tree the clone lacks is _Unread,
    git's line its cat-file -t's: a tree-filtered clone answers a path under a tree it lacks as absent, and the gate
    would fall to row F, D or E on a path <ref> may hold."""
    if host.sb.git(root, "rev-parse", "--verify", "--quiet", _obj(ref, path), check=False).returncode == 0:
        return True
    if not partial:
        return False
    sb = host.sb
    failed = sb.missing_tree(root, ref, sb.text(sb.git(root, "rev-parse", "--show-prefix")) + path)
    if failed is not None:
        raise _Unread(host.first_line(failed, error=True))
    return False


def _listed(host, root, path):
    """Whether ls-files --others lists <path>: an untracked copy, an ignored one too."""
    return bool(host.sb.nul_list(host.sb.git(root, "ls-files", "--others", "-z", "--", _spec(path))))


def ignored(host, root, paths):
    """phase-handoff §4.4's *An ignored copy before a switch, a merge or a pull*, read in the checkout whose top level
    is <root>: {path: "<source>:<line>:<pattern>"} for each of <paths> -- relative to <root>, each a file -- a copy of
    which stands there, untracked, and an ignore rule hides (ls-files --others --ignored --exclude-standard, each path a
    :(literal) pathspec), the rule check-ignore -v --no-index names for it, each path handed to it NUL-terminated on
    stdin (--stdin -z) as ./<path>: check-ignore takes no :(literal), and reads a path opening with ./ as that name,
    where it would read one opening with : as pathspec magic -- :foo.md as foo.md, :!b.md as an exclusion it refuses
    (git 2.56.1, measured); it reads no path as a pattern. Its fourth field echoes the ./, which is taken off. A path no
    rule hides, a tracked one and an absent one are not keys. The ls-files read takes the paths in batches
    (_ignored_listed), so no argument list outgrows what the system passes, however many paths a move writes. Both
    reads run with GIT_NO_LAZY_FETCH=1, as every read of a gate does (§3.6); it reads and writes nothing else; a git
    failure is NotRun."""
    sb = host.sb
    want = list(dict.fromkeys(p for p in paths if p))
    if not want:
        return {}
    hidden = [p for batch in _batches(want) for p in _ignored_listed(sb, root, batch)]
    if not hidden:
        return {}
    with _no_lazy_fetch():
        r = sb.git(root, "check-ignore", "-v", "-z", "--no-index", "--stdin", check=False,
                   data="".join("./" + p + "\0" for p in hidden).encode("utf-8", "surrogateescape"))
    if r.returncode not in (0, 1):
        raise host.not_run("git check-ignore: %s" % host.first_line(r, error=True))
    f = r.stdout.decode("utf-8", "surrogateescape").split("\0")
    rules = {f[i + 3][2:] if f[i + 3].startswith("./") else f[i + 3]: "%s:%s:%s" % (f[i], f[i + 1], f[i + 2])
             for i in range(0, len(f) - 3, 4)}
    return {p: rules.get(p, "") for p in hidden}


def _keeps(host, root, path, ends):
    """Whether a move of the checkout at <root> that ends at each commit of <ends> leaves the repository of its own that
    stands at <path> as it is, as git does where the commit holds a submodule there. False where none stands there, a link
    or a file in its place, where a commit holds anything else or nothing there -- it can hold a file at a folder above --
    and where git cannot tell."""
    full = os.path.join(root, path)
    if os.path.islink(full) or not os.path.lexists(os.path.join(full, ".git")):
        return False
    for end in ends:
        r = host.sb.git(root, "ls-tree", "-z", end, "--", _spec(path), check=False)
        if r.returncode != 0 or [x[:7] for x in host.sb.nul_list(r)] != ["160000 "]:
            return False
    return True


def _fold(host, root):
    """What two names of one file come to the same by, on the disk under <root>: as they are, or in no case, as git's own note has it."""
    return str.casefold if host.sb.config(root, "core.ignorecase", as_bool=True) == "true" else str


def _met(host, root, moves, *how):
    """Of the files, links and repositories of their own that ls-files --others <how> lists here, those a move that changes the
    paths <moves> meets: ([those at one of them, in their order], {those where it needs a folder, or in one where it needs a
    file}). The disk is asked first, so git lists nothing where nothing stands there, however many files an ignore rule hides,
    and a name counts as the disk takes it: where core.ignorecase is set, git is asked for it in any case, and each is named as
    it stands."""
    folders, at, rest = {}, [], []

    def stands(p):
        if p not in folders:
            try:
                folders[p] = stat.S_ISDIR(os.lstat(os.path.join(root, p)).st_mode)
            except OSError:
                folders[p] = None
        return folders[p]
    for m in moves:
        names = m.split("/")
        bar = next((p for p in ("/".join(names[:n]) for n in range(1, len(names))) if not stands(p)), m)
        if stands(bar) is not None:
            (at if bar == m and not stands(m) else rest).append(bar)
    if not at and not rest:
        return [], set()
    fold, listed = _fold(host, root), []
    magic = ":(literal)./" if fold is str else ":(icase,literal)./"
    for batch in _batches(list(dict.fromkeys(at + rest))):
        listed += host.sb.nul_list(host.sb.git(root, "ls-files", "--others", *how, "-z", "--", *[magic + p for p in batch]))
    named = {}
    for p in listed:
        named.setdefault(fold(p), []).append(p)
    first = [p for m in dict.fromkeys(map(fold, at)) for p in named.pop(m, [])]
    return first, set().union(*named.values())


def _whole(host, root, hidden, moves, fold=str):
    """<hidden>, {path: rule}, with one entry, the folder's, for the files in a folder that stands where a move of the paths
    <moves> needs a file, where it holds more than one and no file that is not hidden: it is moved away whole."""
    for top in sorted({m for p in hidden for m in (p.rsplit("/", n)[0] for n in range(1, p.count("/") + 1)) if fold(m) in moves}):
        inside = [p for p in hidden if p.startswith(top + "/")]
        if len(inside) > 1 and not any(p.startswith(top + "/") for how in ((), ("--others", "--exclude-standard")) for p in host.sb.nul_list(
                host.sb.git(root, "ls-files", *how, "-z", "--", _spec(top)))):
            hidden = {**{p: r for p, r in hidden.items() if p not in inside}, top: hidden[inside[0]]}
    return hidden


def in_the_way(host, root, paths, ends):
    """ignored's answer for each file an ignore rule hides here that a move writing <paths> would write over or take away:
    one at such a path, one where the move needs a folder, and one in a folder where it needs a file, that folder itself
    where all it holds is hidden (_whole), each by its name on disk (_met) -- not a repository of its own the move leaves, <ends> the commits it ends at
    (_keeps). Those at a path come first, in <paths>' order. Read as ignored reads."""
    with _no_lazy_fetch():
        first, rest = _met(host, root, [p for p in paths if p], "--ignored", "--exclude-standard")
    rest -= {p for p in rest if p.endswith("/") and _keeps(host, root, p[:-1], ends)}
    if not first and not rest:
        return {}
    fold = _fold(host, root)
    return _whole(host, root, ignored(host, root, first + sorted(rest)), {fold(p) for p in paths}, fold)


ARGV_BATCH = 65536  # bytes: the most pathspec bytes one call's argument list carries (ignored's ls-files read)


def _batches(paths):
    """<paths> in runs whose :(literal) pathspecs together hold at most ARGV_BATCH bytes -- a path longer than that
    alone -- in order."""
    out, cur, size = [], [], 0
    for p in paths:
        n = len(_spec(p).encode("utf-8", "surrogateescape")) + 1
        if cur and size + n > ARGV_BATCH:
            out.append(cur)
            cur, size = [], 0
        cur.append(p)
        size += n
    return out + ([cur] if cur else [])


def _ignored_listed(sb, root, want):
    """The paths of <want> that ls-files --others --ignored --exclude-standard lists -- each a :(literal) pathspec --
    in <want>'s order: an untracked copy an ignore rule hides. One call; ignored hands it a batch."""
    with _no_lazy_fetch():
        listed = set(sb.nul_list(sb.git(root, "ls-files", "--others", "--ignored", "--exclude-standard", "-z", "--",
                                        *[_spec(p) for p in want])))
    return [p for p in want if p in listed]


def _oid(host, root, *args):
    r = host.sb.git(root, *args, check=False)
    if r.returncode != 0:
        raise _Unread(host.first_line(r, error=True))
    return host.sb.text(r)


def _changed(host, root, ref, paths, relative=False):
    """session-branch.py's changed_paths of the working tree against <ref>, a failed read _Unread with git's first
    line, as every read of a gate that cannot answer."""
    try:
        return host.sb.changed_paths(root, ref, paths, relative=relative)
    except host.not_run as e:
        r = getattr(e, "result", None)
        raise _Unread(host.first_line(r, error=True) if r is not None else host.redact_text(str(e))) from None


def _matches(host, root, ref, path):
    """§3.2's worktree primitive: (identical, untracked). An untracked copy, ignored or not, is compared by
    hash-object, a link always differing; any other by changed_paths against <ref>. A copy a filter driver applies to
    that no read can compare -- an untracked one, or a tracked one unread -- is _Unread: no filter is run."""
    if _listed(host, root, path):
        if os.path.islink(os.path.join(root, path)):
            return False, True
        if host.sb.filtered_paths(root, [path]):
            raise _Filtered(host.redact_text(host.sb.UNREAD % path))
        return _oid(host, root, "hash-object", "--", path) == _oid(host, root, "rev-parse", "--verify", "--quiet",
                                                                    _obj(ref, path)), True
    changed, unread = _changed(host, root, ref, [_spec(path)])
    if unread:
        raise _Filtered(host.redact_text(host.sb.UNREAD % path))
    return not changed, False


def _default_bytes(host, root, ref, path):
    """§2.2's *An untracked copy that holds the default branch's bytes*: no link, and its bytes on disk, unfiltered,
    hashing to <ref>'s blob."""
    if os.path.islink(os.path.join(root, path)):
        return False
    return _oid(host, root, "hash-object", "--no-filters", "--", path) == _oid(
        host, root, "rev-parse", "--verify", "--quiet", _obj(ref, path))


def _copy_blob(ctx, path):
    """<default-ref>'s blob at <path>, which the rm printed for an untracked copy of it tests that copy against."""
    return _oid(ctx.host, ctx.root, "rev-parse", "--verify", "--quiet", _obj(ctx.ref, path))


def _owned(host, root, head, rec, prefixes, ref):
    """§3.3 row B's test of HEAD's branch <head>: its prefix one of <prefixes>, branch-key resolving it to a key of the
    record's run key set or its commit key, branch-merged not reading it merged -- where it cannot answer, unmerged,
    as specs-repo-git §3.3 reads it -- and one of four ways the run's own: an entry of the record's handoff_branches,
    under any label, names it, a handoff handoff_act ran for this run having stood on it (handoff, _ha_record); its
    gate_switched holds it, branch-check's --switch having moved this run onto it (switched, _bc_switch); the
    record's guard null and its branch <head>, the state B3 kept it in (b3); its guard G1 and its branch <head>, G1
    having ended the preflight there (g1, [M1]). That way, or None: none where no record stands, which holds no key."""
    if head is None or host.branch_key(head, [])["prefix"] not in prefixes:
        return None
    rec = rec or {}
    keys = [k for k in (rec.get("keys") or []) if k] + ([rec["commit_key"]] if rec.get("commit_key") else [])
    if not host.branch_key(head, keys)["key"]:
        return None
    handoffs = [e.get("branch") for e in rec.get("handoff_branches") or [] if isinstance(e, dict)]
    way = ("handoff" if head in handoffs else "switched" if head in (rec.get("gate_switched") or [])
           else "b3" if rec.get("guard") is None and rec.get("branch") == head
           else "g1" if rec.get("guard") == "G1" and rec.get("branch") == head else None)
    if way is None:
        return None
    try:
        merged = host.branch_merged(root, "refs/heads/" + head, ref)["merged"]
    except host.not_run:
        merged = False
    return None if merged else way


def _names(host, root, *args):
    return set(host.sb.nul_list(host.sb.git(root, *args)))


def _moves_to(host, root, default, ref, remote):
    """(the paths, from <root>, that the switch to <default> or the pull --ff-only after it changes, the commits the two end at)."""
    target = "refs/heads/" + default if host.sb.rev(root, "refs/heads/" + default) else ref
    moves = _names(host, root, "diff", "--name-only", "-z", "--relative", "--no-renames", "HEAD", target)
    behind = remote == "origin" and target != ref and not host.sb.is_ancestor(root, ref, target)  # else a pull has nothing to bring
    if behind:
        moves |= _names(host, root, "diff", "--name-only", "-z", "--relative", "--no-renames", target, ref)
    return moves, [target] + [ref] * behind


def _blocking(host, root, default, ref, remote, mode, path):
    """§3.3 row C′'s dirt: the paths dirty here that the switch to <default> or the pull --ff-only after it changes, those git
    refuses to carry, or to overwrite -- a change to a tracked one against HEAD, staged or not; an untracked one; and one an
    ignore rule hides, save the gated <path>, which the rows read for themselves -- and any of these that
    stands where the move needs a folder, or in one where it needs a file, since git removes a staged one there without a word;
    and what a repository of its own holds that one of them would take away (git-read.py's own_lost). In session-branch mode not the session files,
    which the repair lifts, save the hidden ones. A path a filter driver applies to that no read could tell was changed is not counted, unless what is staged
    there differs from HEAD: git, which runs the filter, refuses a changed one. Read from SPECS_PATH (--relative), sorted."""
    changed, unread = _changed(host, root, "HEAD", [], relative=True)
    staged = _names(host, root, "diff", "--cached", "--name-only", "-z", "--relative", "--no-renames", "HEAD") if unread else set()
    # an unread path may be unchanged: left out, since git's switch or pull, which runs the filter, refuses a changed
    # one and that refusal is reported
    new = _names(host, root, "diff", "--cached", "--name-only", "-z", "--relative", "--no-renames", "--diff-filter=A", "HEAD")
    dirty = set(changed) - (set(unread) - staged) | _off_disk(root, new)
    moves, ends = _moves_to(host, root, default, ref, remote)
    at, rest = _met(host, root, sorted(moves), "--exclude-standard")
    way = rest.union(at)
    if mode == "on":
        dirty, way = ({p for p in x if not host.sb.classify(p) or host.sb.linked(root, p)} for x in (dirty, way))
    at, rest = _met(host, root, sorted(moves), "--ignored", "--exclude-standard")  # no lift takes one
    way |= rest.union(at) - {path}
    aside = {p for p in way if p.endswith("/") and _keeps(host, root, p[:-1], ends)}
    way |= {p for p in dirty if any(p[:i] in moves for i, c in enumerate(p) if c == "/")} | dirty & {m[:i] for m in moves for i, c in enumerate(m) if c == "/"}
    if dirty & moves:  # a submodule that only stands at another commit stops no switch and no pull, which leave it as it is
        links = {e.partition("\t")[2] for e in host.sb.nul_list(host.sb.git(root, "ls-files", "-s", "-z")) if e.startswith("160000 ")}
        links -= _names(host, root, "diff", "--cached", "--name-only", "-z", "--relative", "--no-renames", "HEAD") if links else set()
        aside |= {p for p in dirty & moves & links if _keeps(host, root, p, ends)}
    own = {p for p in host.sb.own_lost(root, sorted(moves), ends) if p + "/" not in way}
    return sorted((dirty & moves | way) - aside | own)


def _off_disk(root, new):
    """Those of <new>, files staged that HEAD lacks, of which the disk has no copy: the index alone holds them."""
    return {p for p in new if not os.path.lexists(os.path.join(root, p))}


def _left_out(ctx, files):
    """Those of <files> that the patterns of this checkout leave out, where it is a sparse one; all where git does not tell."""
    read = ctx.sb.git_read
    if not files or not ctx.sb._from_git_read(ctx.root, read.is_sparse):
        return set()
    prefix = ctx.sb.text(ctx.sb.git(ctx.root, "rev-parse", "--show-prefix"))
    let_in = ctx.sb._from_git_read(ctx.root, read._let_in, [prefix + f.rstrip("/") for f in files], None) or set()
    return {f for f in files if prefix + f.rstrip("/") not in let_in}


def _stash_takes(ctx, files):
    """Whether git stash push -a takes <files>, as C′ prints it: not on a branch with no commit yet, nor beside an entry in conflict or
    of a git add -N, nor, on a disk that folds case, a file renamed in case alone, and in a sparse checkout only what its patterns let
    in, which a git before 2.41 does not tell. Each file is asked for alone only where one here, whichever, stands in the way."""
    read = ctx.sb.git_read
    if ctx.sb._from_git_read(ctx.root, read._stash_takes):
        return True
    prefix = ctx.sb.text(ctx.sb.git(ctx.root, "rev-parse", "--show-prefix"))
    if all(ctx.sb._from_git_read(ctx.root, read._stash_takes, prefix + f.rstrip("/")) for f in files):
        return True
    if not ctx.sb._from_git_read(ctx.root, read.is_sparse) or ctx.sb.git(ctx.root, "diff-files", "--name-only", "--diff-filter=AU").stdout.strip():
        return False
    return not _left_out(ctx, files)


def _misrooted(host, root, rec, notice):
    """specs_git: misrooted from any source, as end reads it: the record's flag and notice; else a notice the run
    carries (--misrooted-stdin); else the environment changed -- the SPECS_PATH half of a fresh Environment: line not
    the record's (Part 2a's D4), named by env.changed. The notice's lines, or None where none sets it."""
    rec = rec or {}
    if rec.get("specs_git") == "misrooted":
        return [host.redact_text(n) for n in rec.get("misrooted_notice") or []]
    if notice is not None:
        return list(notice)
    if rec.get("env_line"):
        now = host.env_line(root)
        if host.specs_half(now) != host.specs_half(rec["env_line"]):
            return [host.lines.fill("env.changed", {"<the values the line recorded>": host.env_values(rec["env_line"]),
                                                    "<the values printed now>": host.env_values(now)})]
    return None


PR_LIMIT = 100  # rows: gh pr list gives 30 unless told otherwise, and forks' pull requests take their place among them


def _own_prs(got):
    """Of the pull requests <got>, as gh pr list --limit PR_LIMIT --json printed them, those whose head branch is in the
    repository itself: --head matches a branch of that name in any fork too, and anybody can push one there. None where <got>
    is no list of pull requests that each say which they are (isCrossRepository). Whether the list is whole (_full) is the
    caller's to ask."""
    if not isinstance(got, list) or not all(isinstance(p, dict) and isinstance(p.get("isCrossRepository"), bool) for p in got):
        return None
    return [p for p in got if not p["isCrossRepository"]]


def _full(got):
    """Whether the list <got> can lack a pull request: it has as many rows as were asked for."""
    return isinstance(got, list) and len(got) >= PR_LIMIT


def _pr(host, root, branch):
    """§3.5's probe for <branch>: (number, True) where a pull request is open from it, (None, True) where none is, one from
    a fork aside (_own_prs), whatever a full list lacks, since a branch has one open at most, (None, False) where none of a
    full list is the repository's own (_full), and where it cannot be checked -- the derivation does not validate, gh is not installed, or gh fails
    or prints what this cannot read. gh runs capped (GH_CAP), with GH_PROMPT_DISABLED=1 and -R."""
    slug = host.owner_repo_of(root)["owner_repo"]
    if not slug or shutil.which("gh") is None:
        return None, False
    r = host.run_capped(GH_CAP, ["gh", "pr", "list", "-R", slug, "--head", branch, "--state", "open", "--limit",
                                 str(PR_LIMIT), "--json", "number,url,isCrossRepository"], {"GH_PROMPT_DISABLED": "1"})
    if r.returncode != 0:
        return None, False
    try:
        listed = json.loads(r.stdout.decode("utf-8"))
    except ValueError:
        return None, False
    got = _own_prs(listed)
    if not got:
        return None, got is not None and not _full(listed)
    n = got[0].get("number")
    return (n, True) if isinstance(n, int) and not isinstance(n, bool) else (None, False)


# --- addressing §3's *When a run may say that something is not there*: what origin holds now, and what a ref only
# inherited -- shared by locate and by the gate's rows D, E and F ---------------------------------------------------

ASK_CAP = 30  # seconds: the ls-remote that asks origin for its branches, capped as every ls-remote is
ASK_FETCH_CAP = 60  # seconds: the fetch of what it named and this clone lacks, capped as the preflight caps its own
_OID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?\Z")
# What no name of a ref may hold (git check-ref-format): git's own fetch passes over a ref so named, and ls-remote prints
# it, so one the server made up never reaches a refspec, where a ":" would name a ref of this clone to write.
_NO_REF = re.compile(r"[\x00-\x20\x7f~^:?*\[\\]|\.\.|@\{")


def _plugin_prefixed(host, name):
    """Whether <name> opens with one of specs-repo-git §2.2's eleven prefixes and a /, whatever the rest of it holds."""
    head, slash, _ = name.partition("/")
    return bool(slash) and head in host.prefixes


def _origin_heads(host, root):
    """Origin's branches as it names them now, {name: commit}, asked of it (ls-remote --heads, capped at ASK_CAP), which
    writes nothing; None where it does not answer. A name no ref can have and a value that is no object id are passed
    over."""
    r = host.sb.git_bounded(root, ASK_CAP, "ls-remote", "--heads", "origin")
    return _heads_of(r) if r.returncode == 0 else None


def _heads_of(r):
    """{branch: commit} of the ls-remote --heads <r>."""
    heads = {}
    for line in r.stdout.decode("utf-8", "surrogateescape").split("\n"):
        oid, _, ref = line.partition("\t")
        name = ref[len("refs/heads/"):] if ref.startswith("refs/heads/") else ""
        if name and _OID.match(oid) and not _NO_REF.search(name):
            heads[name] = oid
    return heads


def _lacked(sb, root, oids):
    """Those of the object ids <oids> this clone holds no commit for (cat-file --batch-check, one call; no read fetches)."""
    want = list(dict.fromkeys(oids))
    if not want:
        return set()
    r = sb.git(root, "cat-file", "--batch-check=%(objectname) %(objecttype)", check=False,
               data="".join(o + "\n" for o in want).encode())  # one that fails shows none of them held
    held = {line.split(" ")[0] for line in sb.text(r).split("\n") if line.endswith(" commit")}
    return {o for o in want if o not in held}


def _ask_origin(host, root, default, wanted=None, named=lambda name: False):
    """What origin's branches hold now, brought into this clone: heads, every branch origin has ({name: commit});
    unfetched, those a caller reads that this clone still lacks -- of <default> and the names <wanted> takes, every one
    where None; and kept, whether each of those stands at its commit on a remote-tracking ref here, so that a later read
    of this clone's refs alone sees what origin named; and whole, the same of every branch origin has, whoever reads it, and
    never in a partial clone, where only what a caller read was brought. None where origin does not answer. Two calls: the ls-remote, and, only where one of them names a
    commit this clone lacks or <default> has moved, one fetch of those, capped at ASK_FETCH_CAP in all; so a clone that
    is up to date pays for one connection, as the fetch of <default> alone did. <default> is written to its
    remote-tracking ref by name, as resolve_default writes it, whatever the clone's refspecs say, and so is each that
    <named> takes, the branches a caller can switch to; with no <default>, none being known, those alone are; each other is asked for
    by its name alone, so git moves the remote-tracking ref the clone's own refspecs give it and makes none in a clone
    narrowed to some branches. None is pruned: a ref whose branch origin no longer has may be the only copy there is.
    In a partial clone the fetch is made whatever is lacked, and brings the documents those branches changed, <default>'s
    first (_ask_bring). Where the fetch leaves one out, origin is asked once more, and where its branches have changed since,
    what it names now is fetched: a branch deleted in between fails a fetch for every other one. git's words are never read: what is lacked after it is what it did not bring."""
    sb = host.sb
    heads = _origin_heads(host, root)
    if heads is None:
        return None
    mine, theirs = ("refs/heads/%s" % default, "refs/remotes/origin/%s" % default) if default else ("HEAD", "HEAD")
    refs, until = ("HEAD", mine, theirs), None

    def spec(n):
        return "+refs/heads/%s:refs/remotes/origin/%s" % (n, n) if n == default or named(n) else "refs/heads/" + n
    for again in (False, True):
        read = {n: o for n, o in heads.items() if n == default or wanted is None or wanted(n)}

        def lacks():
            absent = _lacked(sb, root, read.values())
            return [n for n, o in read.items() if o in absent or (n == default or named(n)) and sb.rev(
                root, "refs/remotes/origin/" + n) != o]
        want = lacks()
        if want or read and sb.partial(root) and not again:
            until = until or time.monotonic() + ASK_FETCH_CAP
            specs = [spec(n) for n in want] or ([spec(default)] if default in read else [])
            for batch in _batches(specs) if specs else []:
                left = until - time.monotonic()
                if left > 0:
                    sb.fetch(root, left, "--no-prune", "--no-tags", "origin", *batch, refs=refs)
            want = lacks()
        if again or not want or until - time.monotonic() <= 0:
            break
        now = _origin_heads(host, root)  # a branch deleted since it was named fails the fetch for every other one
        if now is None or now == heads:
            break
        heads = now
    if default in want and len(want) > 1 and until - time.monotonic() > 0:  # one that cannot be fetched fails them all
        sb.fetch(root, until - time.monotonic(), "--no-prune", "--no-tags", "origin", spec(default), refs=refs)
        want = lacks()
    if read and sb.partial(root):
        _ask_bring(sb, root, theirs, [o for n, o in read.items() if n != default and n not in want], until)
    at = sb.text(sb.git(root, "for-each-ref", "--format=%(objectname) %(refname)", "refs/remotes/origin", check=False))
    held = {ref: oid for oid, _, ref in (line.partition(" ") for line in at.split("\n"))}
    here = {n for n, o in heads.items() if held.get("refs/remotes/origin/" + n) == o}
    return types.SimpleNamespace(heads=heads, unfetched=sorted(want), kept=not want and here.issuperset(read),
                                 whole=len(here) == len(heads) and not sb.partial(root))


def _ask_bring(sb, root, default, tips, until):
    """In a partial clone, what a read of the commits <tips>, branches of origin's, needs, brought until the time <until>:
    the files each changed since it left <default> (session-branch.py's bring_changed), and, of a branch that shares no
    commit with it here, an unrelated one or one a shallow clone cuts short, its folders and what differs from <default>'s
    under specifications/, by two reads git may fetch for. Best effort, as that is."""
    tips = list(dict.fromkeys(tips))[:sb.BRING]
    apart = [t for t in tips if sb.git(root, "merge-base", default, t, check=False).returncode != 0]
    sb.bring_changed(root, until - time.monotonic(), (default, *(t for t in tips if t not in apart)))
    under = ("--", ":(literal)./specifications/")
    for step in [s for tip in apart for s in (("ls-tree", "-r", "-d", "--name-only", tip, *under),
                                              ("diff", "-p", "--output=/dev/null", default, tip, *under))]:
        left = until - time.monotonic()
        if left <= 0:
            break
        sb.git_bounded(root, left, *step, bring=True)


def _maps_other(sb, root):
    """Whether a ref under refs/remotes/origin/ is, by the clone's own refspecs, something else than origin's branch of
    its name -- a pull request's head fetched into refs/remotes/origin/pr/, say: a function of the ref."""
    specs = []
    for s in sb.text(sb.git(root, "config", "--get-all", "remote.origin.fetch", check=False)).split("\n"):
        source, _, target = s.lstrip("+").partition(":")
        if target:
            specs.append((source, *target.partition("*")))

    def other(ref):
        for source, before, star, after in specs:
            if not star and ref == before:
                got = source
            elif star and len(ref) >= len(before + after) and ref.startswith(before) and ref.endswith(after):
                got = source.replace("*", ref[len(before):len(ref) - len(after)], 1)
            else:
                continue
            if got != "refs/heads/" + ref[len("refs/remotes/origin/"):]:
                return True
        return False
    return other


def _branches(host, root, default, asked=None):
    """Every branch this clone can read but <default>: [(name, commit, where, full)], <where> "origin" for one of
    origin's, "local" for one of this clone's own, "gone" for either where origin had the branch and has it no longer --
    this clone holds its remote-tracking ref and <asked>, _ask_origin's answer, names no such branch -- "stale" for one
    of origin's read as this clone last held it, though origin has moved it, and for a ref that is no branch of origin's
    (_maps_other), of which <asked> says nothing -- and <full> the
    ref that names it here, None for one origin has that no ref here names. Where origin answered, one of its branches is
    read at the commit it named, or, where that could not be fetched, at the one this clone's ref holds; else each at the
    ref's. origin's HEAD and any symbolic ref are left out. _Unread where git cannot list the refs."""
    sb, prefix = host.sb, {"refs/remotes/origin/": "origin", "refs/heads/": "local"}
    r = sb.git(root, "for-each-ref", "--format=%(objectname)%00%(refname)%00%(symref)", "refs/heads",
               "refs/remotes/origin", check=False)
    if r.returncode != 0:
        raise _Unread(host.first_line(r, error=True))
    held = {"origin": {}, "local": {}}
    for line in r.stdout.decode("utf-8", "surrogateescape").split("\n"):
        parts = line.split("\0")
        if len(parts) == 3 and not parts[2]:
            for p in prefix:  # a ref under neither, refs/remotes/origin itself, is no branch
                if parts[1].startswith(p):
                    held[prefix[p]][parts[1][len(p):]] = parts[0]
    heads = asked.heads if asked else held["origin"]
    unfetched = set(asked.unfetched) if asked else set()
    out = []
    for name, oid in heads.items():
        here = held["origin"].get(name)
        if name not in unfetched or here:
            out.append((name, here if name in unfetched else oid, "stale" if name in unfetched else "origin",
                        "refs/remotes/origin/" + name if here else None))
    rest = {n for n in held["origin"] if n not in heads}
    other = _maps_other(sb, root) if rest else None
    gone = {n for n in rest if not other("refs/remotes/origin/" + n)}
    out += [(n, held["origin"][n], "gone" if n in gone else "stale", "refs/remotes/origin/" + n) for n in rest]
    out += [(n, oid, "gone" if n in gone else "local", "refs/heads/" + n) for n, oid in held["local"].items()]
    return [b for b in out if b[0] != default and b[0] != "HEAD"]


def _inherited(host, root, ref, commit, path):
    """Whether <commit>, a branch's, holds <path>, which <ref> -- the default branch -- does not, by nothing the branch
    did: the entry there is the one it was cut with (the commit it shares with <ref> holds the very same), so <ref> has
    removed it since, or the branch is merged into <ref> (branch-merged). Merging such a branch brings nothing. False
    where the two share no commit, or git cannot tell; None where they share none in a shallow clone, whose history may
    stop short of it, so that it cannot be told: the caller's line says so."""
    sb = host.sb

    def entry(c):
        r = sb.git(root, "rev-parse", "--verify", "--quiet", _obj(c, path), check=False)
        return sb.text(r) if r.returncode == 0 else None
    base = sb.git(root, "merge-base", ref, commit, check=False)
    if base.returncode != 0:
        return None if base.returncode == 1 and _is_shallow(host, root) else False
    cut = entry(sb.text(base))
    if cut is not None and cut == entry(commit):
        return True
    try:
        return host.branch_merged(root, commit, ref)["merged"]
    except host.not_run:
        return False


def _carrier(host, root, path, default, ref, partial=False, asked=None):
    """§3.2's plugin-branch scan: the plugin branch that holds <path>, (name, where, full, commit) as _branches gives
    one, and whether _inherited could not tell, or None. Each branch of the eleven prefixes is read, origin's and this clone's
    own, save one that only inherited its copy (_inherited). One that holds the document comes before one that holds a
    symbolic link in its place; one whose name is in the safe class before one whose name is not, whose name is then None,
    since no command may hold it; one origin has, or this clone alone, before one origin has no longer; one
    known to hold it by its own work before one a shallow clone cannot tell of; for a prd.md
    the PRD's own, one under prd/ (_own_prd); then one origin's ref carries it on before one only a local ref does; then the
    first by name."""
    found = []
    for name, commit, where, full in _branches(host, root, default, asked):
        if _plugin_prefixed(host, name) and _holds(host, root, commit, path, partial):
            only = _inherited(host, root, ref, commit, path)
            if only:
                continue
            safe = host.branch_key(name, [])["plugin_branch"]
            local = full is not None and full.startswith("refs/heads/")
            found.append(((not safe, where == "gone", only is None, not _own_prd(path, name), local, name), (name if safe else None, where, full, commit, only is None)))
    return min(found, key=lambda f: (_held_as_link(host, root, f[1][3], path), f[0]))[1] if found else None


def _own_prd(path, name):
    """Whether the branch <name> is the PRD's own for the file <path>, a prd.md: one under prd/. One cut from it, ard/ say,
    holds that file too, and a merge of it lands its own document with the PRD."""
    return path is not None and posixpath.basename(path) == "prd.md" and name.startswith("prd/")


def _call(host, root, command, path, prefixes, started, ended, flag):
    """The require-on-main call that answers row C's question, <flag> --repair or --repair-declined: the asking call's
    --specs, --command, --started, --path= and every --prefix, and its --ended stamps, every value quoted, as the skill
    runs it."""
    parts = ["--specs", root, "require-on-main", "--command", command]
    parts += ["--started", started] if started else []
    parts += ["--path=" + path]
    for p in prefixes:
        parts += ["--prefix", p]
    for s in ended:
        parts += ["--ended", s]
    return " ".join(["python3", shlex.quote(host.script)] + [shlex.quote(p) for p in parts + [flag]])


def _note_unrecorded(out, line):
    """phase-handoff §3.7's and §6.3's *A --started that names no record*: <line> opening the call's print -- or, where
    it returns a question, that question's print, so it is read before the answer. <out>, changed."""
    if out.get("ask"):
        out["ask"]["print"] = [line] + list(out["ask"].get("print") or [])
    else:
        out["print"] = [line] + list(out.get("print") or [])
    return out


def require_on_main(host, root, command, path, prefixes, started, no_repair=False, misrooted_notice=None, ended=(),
                    repair=None):
    """phase-handoff §3's require-on-main for the run of this session and <command>, on the specs tree at <root>
    (SPECS_PATH as set, "" meaning unset) and its gated <path>, relative to it: §3.3's rows in their order, the first
    that holds deciding, every read made with GIT_NO_LAZY_FETCH=1 (§3.6) and nothing written, save by the --repair call
    (_repair), whose moves run as the call found that variable (_as_called). The run's record is the one <started> names
    (state.find), none without it -- and none where <started> names none, the call then reading as one with no record
    does, rom.started-none opening its print, or row C's question's, on every row but H and on no --repair or
    --repair-declined call (§3.7's *A --started that names no record*). Returns {row, stopped, on_main, branch, pr,
    degraded, files, finding, remedy, rerun, print, ask, repair, open_runs, default_held}: on_main only on the four rows that do not stop (§3.7);
    branch the carrying plugin branch on D and E, HEAD's on B and B′; pr row D's; degraded §3.6's clause where origin
    exists and the preflight could not fetch (the record's offline) or the mount is read-only; files the paths the stop
    names; finding the stop's, pinned (PH_T); print the lines to print -- on a stopping row §4.4's frame (_stop), the
    notice row I re-emits under it, the degraded clause last; remedy every command the frame's Fix: names, in its order
    -- none under another run of the session open on HEAD's branch, whose Fix: is the mid-run form, and first, where a
    switch, a merge or a pull it names would meet a copy of the path an ignore rule hides, that copy's commit -- and
    rerun its re-run clause, apart (§4.4); ask row C's question, kind repair, §3.3's array by remote, its on-calls
    --repair and --repair-declined -- none under --no-repair (<no_repair>), on a read-only mount, under misrooted from
    any source (_misrooted), for a path the run's record holds in gate_repaired, or while another worktree has <default>
    checked out, whose switch git would refuse (_held) -- whose call prints nothing yet;
    repair null; open_runs the mid-run line of each other run of the session open on HEAD's branch, whatever the row,
    none on H (_midrun_lines); default_held the line naming a worktree that has <default> checked out, for a switch onto it
    that a caller's own text names (_held_lines), none on H and G. <repair> "repair" is the --repair call (_repair), "declined" the --repair-declined call: the gate read
    as --no-repair reads it, its return carrying repair "declined" (§3.3's *Row C's repair*, §3.7)."""
    lazy = os.environ.get("GIT_NO_LAZY_FETCH")
    ctx = types.SimpleNamespace(
        host=host, sb=host.sb, lines=host.lines, root=root, command=command, path=path, prefixes=list(prefixes),
        started=started, no_repair=no_repair or repair == "declined",
        notice=misrooted_notice, ended=list(ended), repair=repair, lazy=lazy, switched=False, notes=[])
    with _no_lazy_fetch():
        out = _require_on_main(ctx)
    if repair == "declined":
        out["repair"] = "declined"
    if repair is None and out["row"] != "H" and started and ctx.rec is None:  # the record ctx read, as branch-check's
        _note_unrecorded(out, host.lines.fill("rom.started-none", {"<stamp>": started, "<command>": command}))
    return out


def _require_on_main(ctx):
    host, lines = ctx.host, ctx.lines
    out = {"row": None, "stopped": True, "on_main": None, "branch": None, "pr": None, "degraded": None, "files": [],
           "finding": None, "remedy": [], "rerun": None, "print": [], "ask": None, "repair": None, "open_runs": [], "default_held": []}

    def done(row, finding=None, files=(), on_main=None, shown=None, form=None, below=(), **kw):
        """The return: a row that passes prints <shown>; a stopping row prints §4.4's frame, its Fix: the commands
        <form> builds (_stop), and <below> under it -- save where <shown> is given, row C's question, which prints
        nothing yet; the degraded clause last on every row but H."""
        runs = [] if row == "H" else _midrun_lines(ctx)  # H's gate failed before HEAD was read
        kw["open_runs"] = [line.text for line in runs]
        kw["default_held"] = [] if row in "HG" else [line.text for line in _held_lines(ctx, _held(ctx, ctx.default))]
        if on_main is None and shown is None:  # built before out changes: a read the form makes may fail (_Unread)
            ctx.values["<branch>"] = kw.get("branch") or getattr(ctx, "that", None) or ctx.head
            shown = _stop(ctx, row, finding, form or (lambda: []), kw, runs) + list(below)
        out.update(row=row, stopped=on_main is None, on_main=on_main, finding=finding, files=list(files), **kw)
        out["print"] = list(shown or [])
        if out["degraded"] and row != "H":
            out["print"].append(out["degraded"])
        return out

    ctx.done = done
    ctx.rec = host.state.find(host.state.session_id(), ctx.command, ctx.started)[1] if ctx.started else None
    rec = ctx.rec or {}
    g = host.gate(ctx.root, notices=False)
    if g["state"] in ("unset", "not-a-repo"):  # H: the gate of §3.1 fails
        return done("H", on_main="unmanaged")
    ctx.read_only = g["state"] == "read-only"
    ctx.top = g["top"]
    ctx.head = host.head_branch(ctx.root)
    d = ({k: rec.get(k) for k in ("default", "default_ref", "remote")} if rec.get("default")
         else host.resolve_default(ctx.root, False))
    ctx.default, ctx.ref, ctx.remote = d["default"], d["default_ref"], d["remote"]
    ctx.values = {"<path>": ctx.path, "<default>": ctx.default, "<default-ref>": ctx.ref, "<branch>": ctx.head,
                  "<command>": ctx.command}
    if ctx.remote == "origin" and (rec.get("offline") or ctx.read_only):
        out["degraded"] = lines.PH_T["rom.degraded"]
    blocked = rec.get("specs_git") == "blocked"
    if blocked or ctx.head is None:  # I: the flag, its notice re-emitted, or the state with none
        notice = [rec["guard_block"]] if blocked and rec.get("guard_block") else []
        return done("I", lines.fill("rom.finding.i", ctx.values), [ctx.path], form=lambda: _form_i(ctx), below=notice)
    if ctx.default is None:  # no default branch is known (specs-repo-git §3.2), and none stands in for it
        ctx.values["<default>"] = "origin's default branch" if ctx.remote == "origin" else "your default branch"
        return done("G", lines.fill("rom.finding.g.unknown", ctx.values), [ctx.path], form=lambda: _form_g(ctx))
    if ctx.sb.git(ctx.root, "rev-parse", "--verify", "--quiet", ctx.ref, check=False).returncode != 0:
        return done("G", lines.fill("rom.finding.g", ctx.values), [ctx.path], form=lambda: _form_g(ctx))
    link = ctx.sb.link_on(ctx.root, ctx.path)
    if link is not None:
        return _linked(ctx, link)
    if ctx.repair == "repair":  # the repository's rows read, row C's repair is made, or not, here (_repair)
        return _repair(ctx)
    try:
        partial = _partial(host, ctx.root)
        if _holds(host, ctx.root, ctx.ref, ctx.path, partial):
            return _on_ref(ctx)
        found = _carrier(host, ctx.root, ctx.path, ctx.default, ctx.ref, partial)
        asked = _gate_ask(ctx, out, found)
        if asked:  # origin answered: <default> and the plugin branches read again, as it holds them now
            if _holds(host, ctx.root, ctx.ref, ctx.path, partial):
                return _on_ref(ctx)
            found = _carrier(host, ctx.root, ctx.path, ctx.default, ctx.ref, partial, asked)
    except _Unread as e:  # G: a read failed in a partial clone, or a filter driver applies to the copy (§3.6)
        return _unread(ctx, e)
    if found is None:  # F
        return done("F", on_main="absent")
    carrier, where, full, commit, untold = found
    try:
        if _held_as_link(host, ctx.root, commit, ctx.path):  # no merge of it brings the document
            return _linked(ctx, ctx.path, carrier or commit)
    except _Unread as e:
        return _unread(ctx, e)
    late = lines.fill("rom.finding.shallow", ctx.values) if untold else ""
    if carrier is None:  # E, on a branch whose name no command may hold
        ctx.values["<commit>"], ctx.that = commit, "that branch"
        return done("E", lines.fill("rom.finding.e.unnamed", ctx.values) + late, [ctx.path],
                    form=lambda: _form_unnamed(ctx, where, full))
    on = dict(ctx.values, **{"<branch>": carrier})
    if where == "gone":  # E, on a branch origin had and has no longer: no pull request can be open from it
        return done("E", lines.fill("rom.finding.e.gone", on) + late, [ctx.path], branch=carrier,
                    form=lambda: _form_gone(ctx))
    if ctx.remote != "origin":  # no origin, so no pull request can be open
        return done("E", lines.fill("rom.finding.e", on) + late, [ctx.path], branch=carrier,
                    form=lambda: _form_de(ctx, "E"))
    n, checked = _pr(host, ctx.root, carrier)
    if n is not None:
        ctx.values["<n>"] = n
        return done("D", lines.fill("rom.finding.d", dict(on, **{"<n>": n})) + late, [ctx.path], branch=carrier, pr=n,
                    form=lambda: _form_de(ctx, "D"))
    return done("E", lines.fill("rom.finding.e" if checked else "rom.finding.e.unchecked", on) + late, [ctx.path],
                branch=carrier, form=lambda: _form_de(ctx, "E"))


def _gate_ask(ctx, out, found):
    """_ask_origin's answer for a path <default-ref> does not hold, over <default> and the plugin branches, before the
    gate says that no branch holds it (row F) or names one for landing (rows D and E); None where origin was not asked
    or did not answer. Not asked with no origin, on a read-only mount, under misrooted from any source, where the run's
    start could not fetch (its record's offline), or, where this clone finds no branch (<found> None), by a run that has
    asked before (its record's origin_asked, written here): what came of it stands for the run, as its start's fetch does.
    Where origin did not answer, or a branch it named could not be fetched, <out> carries §3.6's degraded clause."""
    rec = ctx.rec or {}
    if ctx.remote != "origin" or ctx.read_only or rec.get("offline") or _misrooted_of(ctx) is not None:
        return None
    if found is None and rec.get("origin_asked"):
        if rec["origin_asked"] != "answered":
            out["degraded"] = ctx.lines.PH_T["rom.degraded"]
        return None
    asked = _ask_marked(ctx)
    if asked is None or asked.unfetched:
        out["degraded"] = ctx.lines.PH_T["rom.degraded"]
    return asked


def _ask_marked(ctx, named=lambda name: False):
    """_ask_origin's answer over <default> and the plugin branches, and what came of it in the run's record, as its
    origin_asked: null where this clone's refs do not hold what origin named, so that the run's next read asks again."""
    with _as_called(ctx):
        asked = _ask_origin(ctx.host, ctx.root, ctx.default, lambda name: _plugin_prefixed(ctx.host, name), named)
    _mark(ctx, origin_asked="short" if asked is None or asked.unfetched else "answered" if asked.kept else None)
    return asked


def _unread(ctx, e):
    """Row G on a read that failed in a partial clone (§3.6), its finding naming git's line, or on a copy a filter
    driver applies to, its finding naming that."""
    finding = ctx.lines.fill("rom.finding.g.unread", dict(ctx.values, **{"<git's first line>": str(e)}))
    unread = "filtered" if isinstance(e, _Filtered) else "partial"
    return ctx.done("G", finding, [ctx.path], form=lambda: _form_g(ctx, unread=unread))


def _held_as_link(host, root, ref, path):
    """Whether <path>'s entry on <ref>, which holds one, is a symbolic link; _Unread where git cannot tell."""
    r = host.sb.git(root, "ls-tree", "-z", ref, "--", _spec(path), check=False)
    if r.returncode != 0:
        raise _Unread(host.first_line(r, error=True))
    return r.stdout.startswith(b"120000 ")


def _linked(ctx, link, ref=None):
    """Row G on a path reached through a symbolic link: <link>, a path under SPECS_PATH, is one in this checkout, or, given
    <ref>, the path's entry there: on <default-ref>, or on the branch, or at the commit, that holds the document in its place.
    git compares a link's text, never what it points to, so a landed link would pass as the document, and the run would then
    read whatever file of this machine its maker chose."""
    values = dict(ctx.values, **{"<link>": ctx.lines.Shown(ctx.lines.shown_path(link)), "<ref>": ref,
                                 ctx.lines.placeholder("rom.finding.g.link", "<in this checkout"): 0 if ref is None else 1,
                                 ctx.lines.placeholder("rom.stop.g.link", "<, or bring"): 0 if ref is None else 1})
    return ctx.done("G", ctx.lines.fill("rom.finding.g.link", values), [ctx.path],
                    form=lambda: [_say(ctx, "rom.stop.g.link", values)])


def _on_ref(ctx):
    """§3.3's rows for a path <default-ref> holds: G where its entry there is a symbolic link, then A, B′, B, C′, C″ and C,
    the first that holds deciding."""
    host, lines, sb, done = ctx.host, ctx.lines, ctx.sb, ctx.done
    root, ref, path, values = ctx.root, ctx.ref, ctx.path, ctx.values
    rec = ctx.rec or {}
    if _held_as_link(host, root, ref, path):
        return _linked(ctx, path, ref)
    identical, untracked = _matches(host, root, ref, path)
    if identical:  # A, and its line where an untracked copy stands there, an ignored one too, since git switches over neither
        if not untracked:
            return done("A", on_main="pass")
        form = 0 if _default_bytes(host, root, ref, path) else 1
        quoted = [lines.AsIs(lines.sq_path(path))] * 5
        line = lines.fill("rom.untracked", {"<path>": [path, path] + quoted, "<default>": ctx.default,
                                            "<SPECS_PATH>": root, "<blob>": _copy_blob(ctx, path),
                                            lines.placeholder("rom.untracked", "<remove it"): form})
        return done("A", on_main="pass", shown=[line])
    way = _owned(host, root, ctx.head, rec, ctx.prefixes, ref)
    if way is not None:  # B′, then B
        mb = sb.git(root, "merge-base", "HEAD", ref, check=False)
        if mb.returncode not in (0, 1):
            raise _Unread(host.first_line(mb, error=True))
        base = sb.text(mb) if mb.returncode == 0 else None
        if base is None:
            return done("B′", lines.fill("rom.finding.bprime.no-base", values), [path], branch=ctx.head,
                        form=lambda: _form_bprime(ctx, "no-base"))
        if _answer(host, root, "diff", "--quiet", base, ref, "--", _spec(path)) == 1:
            first = (not _changed(host, root, base, [_spec(path)])[0]
                     and not _listed(host, root, path))
            tid = "rom.finding.bprime.first" if first else "rom.finding.bprime.last"
            return done("B′", lines.fill(tid, values), [path], branch=ctx.head,
                        form=lambda: _form_bprime(ctx, "first" if first else "last"))
        dirty = _dirty(ctx)
        tid = "rom.pass.amending-g1" if way == "g1" and dirty else "rom.pass.amending"
        return done("B", on_main="pass_amending", shown=[lines.fill(tid, values)], branch=ctx.head)
    on_default = ctx.head == ctx.default
    gated = _dirty(ctx)
    files = _blocking(host, root, ctx.default, ref, ctx.remote, _mode(ctx)[0], path)
    if gated and not on_default and path not in files:
        files.append(path)
    if files:  # C′
        return done("C′", lines.fill("rom.finding.cprime", dict(values, **{"<path list>": lines.shown_list(files)})),
                    files, form=lambda: _form_cprime(ctx, files))
    if on_default:  # C″: a change to the path made here, or a <default> holding commits <default-ref> lacks
        mine = gated or sb.text(sb.git(root, "rev-list", "--count", "%s..HEAD" % ref, "--", _spec(path))) != "0"
        if mine or sb.text(sb.git(root, "rev-list", "--count", "%s..HEAD" % ref)) != "0":
            tid = "rom.finding.cdoubleprime" if mine else "rom.finding.cdoubleprime.diverged"
            ctx.diverged = not mine
            return done("C″", lines.fill(tid, values), [path], form=lambda: _form_cdoubleprime(ctx))
    # C: the repair offer, or its stop where none can be made
    flag = _misrooted_of(ctx)
    if flag is not None:
        first = next((n for n in flag if n.strip()), "")
        return done("C", lines.fill("rom.finding.c.misrooted", dict(values, **{"<that notice's first line>": first})),
                    [path], form=lambda: _form_c(ctx))
    if ctx.read_only:
        return done("C", lines.fill("rom.finding.c.read-only", values), [path], form=lambda: _form_c(ctx))
    finding = lines.fill("rom.finding.c", values)
    if (ctx.no_repair or path in (rec.get("gate_repaired") or [])  # once per gated path (§3.3's *Row C's repair*)
            or _held(ctx, ctx.default) is not None):  # and never a switch git refuses
        return done("C", finding, [path], form=lambda: _form_c(ctx))
    choice = "rom.choice.repair" if ctx.remote == "origin" else "rom.choice.repair.no-remote"
    ask = {"kind": "repair", "print": [finding],
           "choices": [lines.fill(lines.PH_T[choice], {"<default>": ctx.default}), lines.PH_T["rom.choice.cancel"]],
           "on": {str(k): {"run": _call(host, root, ctx.command, path, ctx.prefixes, ctx.started, ctx.ended, flag_),
                           "timeout_ms": GATE_TIMEOUT_MS}
                  for k, flag_ in ((1, "--repair"), (2, "--repair-declined"))}}
    return done("C", finding, [path], shown=[], ask=ask)


def _dirty(ctx):
    """Whether the gated path holds an uncommitted change here: a working copy that is not HEAD's, staged or not, or an
    untracked copy, an ignored one included (§3.3, row B's and C′'s reads)."""
    return (bool(_changed(ctx.host, ctx.root, "HEAD", [_spec(ctx.path)])[0])
            or _listed(ctx.host, ctx.root, ctx.path))


def _mode(ctx):
    """The run's session-branch mode and its session branch: the record's, else session-branch.py's reading now."""
    if not hasattr(ctx, "mode"):
        rec, now = ctx.rec or {}, None
        mode, branch = rec.get("mode"), rec.get("session_branch")
        if not mode or (mode == "on" and not branch):
            now = ctx.sb.mode(ctx.root, ctx.default)
        ctx.mode = (mode or now["mode"], branch or (now["branch"] if now else None))
    return ctx.mode


def _misrooted_of(ctx):
    if not hasattr(ctx, "misrooted"):
        ctx.misrooted = _misrooted(ctx.host, ctx.root, ctx.rec, ctx.notice)
    return ctx.misrooted


# --- §3.3's *Row C's repair*: the --repair call ---------------------------------------------------------------------

def _repair(ctx):
    """phase-handoff §3.3's *Row C's repair*, the --repair call row C's question names in ask.on["1"], once rows H, I
    and G are read (_require_on_main). On a read-only mount or under misrooted from any source (_misrooted_of) it makes
    no repair and returns the gate's read (_again, repair null). Otherwise, in this order: D15's read of a copy of the
    gated path an ignore rule hides (_hidden), and the reads its stop needs, made before anything is written, so a
    failure of them exits 2 with nothing done; others_open, specs-repo-git §3.5's open-run test over every record of the
    session but the run's own, whichever started first -- the moving question (kind moving, <the move> rom.repair.move,
    its answer call this call with cumulative --ended) returned where a run it finds is named by none of the call's
    --ended stamps, row C's JSON around it, print empty, nothing moved or written; where every one is, their protection
    ended there, the call's first write, after which it exits 2 only where a signal ends it -- save that a call carrying
    no --ended makes no open-run test where D15's read found a copy, so it asks nothing for a move it will not make.
    Then a copy D15 read stops it on row C, moving nothing (repair failed), the copy's commit opening the Fix: -- or,
    under a run still open on HEAD's branch, the mid-run form, naming nothing (_stop); else gate_repaired records
    the path (_mark), the moves run (_moves), and: a switch refused, or skipped by a second unpreserved, or a pull its
    cap ended or that failed with the local <default> holding no commit <default-ref> lacks, row C's stop with no
    re-test, its finding rom.finding.c.refused or .pull naming git's line, the copies §2.2 names first where git refused
    (ctx.copies); otherwise -- a pull failed, its cap aside, with the local <default> holding commits <default-ref>
    lacks, or refused over a file of the work tree (_blocking), among them -- the re-test (_again), its row returned, repair made where it does not stop and failed where it
    does -- row G's, its Fix: the re-run clause alone, where a read of the re-test raises (a partial clone's that fails
    is its own row G, _unread). Each line a lift, its commit or a put-back that could not run printed
    (rom.repair.session-not-run) opens print; every stop after a switch off another branch says so in its Not done
    (ctx.switched, _stop), and in the line rom.repair.moved after those lines, above its frame, which a caller that
    withholds the frame (phase-handoff §3.7's sites that go on past a stopping row) still prints."""
    host, lines, done = ctx.host, ctx.lines, ctx.done
    if ctx.read_only or _misrooted_of(ctx) is not None:
        return _again(ctx, None)
    _hidden(ctx)
    _mode(ctx)
    finding = lines.fill("rom.finding.c", ctx.values)
    move = {"command": ctx.command, "the move": lines.PH_T["rom.repair.move"],
            "call": lambda stamps: _call(host, ctx.root, ctx.command, ctx.path, ctx.prefixes, ctx.started, stamps,
                                         "--repair"),
            "timeout_ms": GATE_TIMEOUT_MS}
    # D15's copy stops the repair before any move, so a call carrying no answer asks nothing where one stands; an
    # answer call (--ended) honours its answer first, the protection it named ended before that stop
    held = not ctx.ended and _hidden(ctx) is not None
    ask = None if held else others_open(host, ctx.top, host.state.session_id(), ctx.started, ctx.ended, move)[0]
    if ask is not None:
        return done("C", finding, [ctx.path], shown=[], ask=ask)
    if _hidden(ctx) is not None:  # D15: git refuses the switch and the pull over it
        return done("C", finding, [ctx.path], form=lambda: _form_c(ctx), repair="failed")
    _mark(ctx, gate_repaired=ctx.path)
    why = _moves(ctx)
    behind = why[1] if why is not None and why[0] != "switch" else None  # git's line of a pull that failed
    if why is not None and why[0] == "diverged":  # no fast-forward can bring <default> level: the re-test names it
        why = None
    if why is not None and why[0] == "pull" and why[2] and _blocking(host, ctx.root, ctx.default, ctx.ref, ctx.remote, _mode(ctx)[0], ctx.path):
        why = None  # its fetch brought <default-ref> up to date: the re-test names the file in the way, on row C′
    if why is not None:
        stage, line, refused = why
        if refused:
            ctx.copies = _default_copies(ctx)
        tid = "rom.finding.c.refused" if stage == "switch" else "rom.finding.c.pull"
        out = done("C", lines.fill(tid, dict(ctx.values, **{"<git's first line>": line})), [ctx.path],
                   form=lambda: _form_c(ctx), repair="failed")
    else:
        try:
            out = _again(ctx, "made")
        except Exception as e:  # past the first write no read exits 2: the re-test's read raised, row G's finding
            if host.signal_of(e) is not None:  # a signal ends the call, as it ends a capped one
                raise
            first = next((x.strip() for x in host.redact_text(str(e)).splitlines() if x.strip()), type(e).__name__)
            out = done("G", lines.fill("rom.finding.g.unread", dict(ctx.values, **{"<git's first line>": first})),
                       [ctx.path], form=lambda: [], repair="failed")
    if behind and not out.get("stopped"):  # the gated path is <default-ref>'s all the same, and <default> stays behind
        out["print"] = [lines.fill("pre.pull-failed", {"<default>": ctx.default, "<git's first error line>": behind})] + out["print"]
    if getattr(ctx, "switched", False) and out.get("stopped"):
        out["print"] = [lines.fill("rom.repair.moved", ctx.values)] + out["print"]
    out["print"] = list(ctx.notes) + out["print"]
    return out


def _again(ctx, repair):
    """§3.3's rows read once more, as a call with --no-repair reads them -- row C stopping with no second offer -- on a
    context of its own that keeps ctx's inputs and whether the repair switched HEAD: the --repair call's re-test, and
    its return where it makes no repair. Its JSON, repair <repair> -- "made" becoming "failed" where the row stops."""
    keep = ("host", "sb", "lines", "root", "command", "path", "prefixes", "started", "notice", "ended", "lazy",
            "switched", "notes")
    out = _require_on_main(types.SimpleNamespace(no_repair=True, repair=None,
                                                 **{k: getattr(ctx, k) for k in keep}))
    out["repair"] = "failed" if repair == "made" and out["stopped"] else repair
    return out


@contextlib.contextmanager
def _as_called(ctx):
    """GIT_NO_LAZY_FETCH as the call found it, for the repair's moves: they write, and a partial clone's switch must
    fetch what its checkout needs, which with the gate's setting it cannot, and leaves the work tree part-switched.
    Put back after."""
    now = os.environ.get("GIT_NO_LAZY_FETCH")
    _env("GIT_NO_LAZY_FETCH", ctx.lazy)
    try:
        yield
    finally:
        _env("GIT_NO_LAZY_FETCH", now)


def _env(name, value):
    if value is None:
        os.environ.pop(name, None)
    else:
        os.environ[name] = value


def _moves(ctx):
    """§3.3's *Row C's repair*, its moves: where no local <default> exists and <default-ref> names a commit, branch
    --no-track, which writes no configuration, then --set-upstream-to=<default-ref>, best-effort; switch --no-guess;
    with origin, pull --ff-only --no-rebase origin <default>, capped (PULL_CAP); in session-branch mode wrapped in lift
    and put-back (_session_of, specs-git.py's _Session.wrap). None where all went through; else (stage, line, refused):
    stage "switch" -- git refused it (refused true), or a second unpreserved skipped it, line then its lift found line
    -- or "pull" -- git refused it, or its cap ended it (refused false, line text.pull-capped) -- line git's first error
    line, redacted; or "diverged" where the pull failed, its cap aside, and the local <default> holds commits
    <default-ref> lacks (merge-base --is-ancestor exits 1, a read of refs, never of git's words, whatever git's reason),
    which no fast-forward can bring level. Its reads run with GIT_NO_LAZY_FETCH=1, its moves as the call found it.
    ctx.switched is set where the switch went through from another branch, never on a switch onto the branch HEAD
    already stood on. A pull that failed, at its cap too, while <default-ref>, as last fetched, is ahead of the local <default>, is
    followed by the fast-forward to that (_brought_as_fetched): where that goes through, so did the moves, rom.repair.as-fetched
    among the notes."""
    host, sb, lines, root, default, ref = ctx.host, ctx.sb, ctx.lines, ctx.root, ctx.default, ctx.ref
    origin = ctx.remote == "origin"

    def move():
        with _no_lazy_fetch():  # its reads, of refs and commits, as every read of the gate (phase-handoff §3.6)
            known = ref and sb.rev(root, ref)
            make = not sb.rev(root, "refs/heads/" + default) and known
            before = host.head_branch(root)
        if make:
            sb.git(root, "branch", "--no-track", default, ref, check=False)
            if origin:
                sb.git(root, "branch", "--set-upstream-to=" + ref, default, check=False)
        r = sb.git(root, "switch", "--no-guess", default, check=False)
        if r.returncode != 0:
            return "switch", _refused_over(ctx, r), True
        ctx.switched = before != default
        if origin:
            named = "refs/heads/" + default if known else default  # in full: origin can hold a tag of the plain name
            p = sb.git_bounded(root, PULL_CAP, "pull", "--ff-only", "--no-rebase", "origin", named)
            if p.returncode != 0 and _brought_as_fetched(ctx):
                ctx.notes.append(lines.fill("rom.repair.as-fetched", {
                    "<default>": default, "<why>": lines.T["text.pull-capped"] if p.returncode == 124 else host.first_line(p, error=True)}))
                return None
            if p.returncode == 124:
                return "pull", lines.T["text.pull-capped"], False
            if p.returncode != 0:
                with _no_lazy_fetch():
                    ahead = sb.git(root, "merge-base", "--is-ancestor", "refs/heads/" + default, ref, check=False)
                if ahead.returncode == 1:
                    return "diverged", _refused_over(ctx, p), False
                return "pull", _refused_over(ctx, p), True
        return None

    with _as_called(ctx):
        sess = _session_of(ctx)
        if sess is None:
            return move()
        moved, got = sess.wrap(move)
    return got if moved else ("switch", got, False)


def _brought_as_fetched(ctx):
    """Whether <default>, which HEAD stands on, was behind <default-ref> and a fast-forward has brought it there, after a pull that
    failed: without a network a pull fails in its fetch, and the ref this clone last fetched can be ahead all the same. git makes
    the fast-forward only where nothing is in its way."""
    sb, root, local = ctx.sb, ctx.root, "refs/heads/" + ctx.default
    with _no_lazy_fetch():
        here, there = sb.rev(root, local), ctx.ref and sb.rev(root, ctx.ref)
        if not here or not there or here == there or not sb.is_ancestor(root, here, there):
            return False
    return sb.git_bounded(root, PULL_CAP, "merge", "--ff-only", "--no-overwrite-ignore", "--no-stat", ctx.ref,
                          settings=("-c", "merge.autoStash=false")).returncode == 0


def _refused_over(ctx, r):
    """git's first error line of the refused switch or pull <r>, redacted, and, where it opens a list of files, those of
    them that are changed or untracked here: none is taken out of git's words alone."""
    host, root = ctx.host, ctx.root
    line = host.first_line(r, error=True)
    said = {x[1:] for x in r.stderr.decode("utf-8", "surrogateescape").splitlines() if x.startswith("\t")}
    if not said or not line.endswith(":"):
        return line
    try:
        with _no_lazy_fetch():
            here = (set(_changed(host, root, "HEAD", [])[0])
                    | _names(host, root, "ls-files", "--others", "--full-name", "-z", "--", ":/"))  # an ignored one too
    except (_Unread, host.not_run, OSError):
        return line
    return "%s %s" % (line, ctx.lines.shown_list(sorted(here & said))) if here & said else line


def _session_of(ctx, tid="rom.repair.session-not-run"):
    """specs-git.py's _Session for a move of the checkout -- row C's repair's, or branch-check's switch (tid
    bc.session-not-run) -- where the run carries session_branch (_mode), else None: its commit's message §4 step 4's
    (host.session_subject); a lift or put-back that cannot run reported as <tid>, kept in ctx.notes; a creation of the
    session branch by the commit a lift's unpreserved makes recorded in the run's record as session_branch_created
    (§8.2), and that commit in its session_commits, for the run's end to report and push (§8.3)."""
    mode, branch = _mode(ctx)
    if mode != "on" or not branch:
        return None

    def report(err):
        ctx.notes.append(ctx.lines.fill(tid, {"<the first line of its stderr>": err}))

    def created(base):
        _mark(ctx, session_branch_created=base)

    sess = ctx.host.session(ctx.lines, ctx.root, branch, ctx.default, ctx.ref,
                            ctx.host.session_subject((ctx.rec or {}).get("commit_key"), ctx.command), report, created)
    sess.committed = lambda got: _mark(ctx, session_commits={"sha": got["committed"], "paths": got.get("paths") or []})
    return sess


def _mark(ctx, gate_repaired=None, gate_switched=None, session_commits=None, **fields):
    """The run's record, the one --started names, written with <fields>, <gate_repaired> added to its gate_repaired,
    <gate_switched> to its gate_switched and <session_commits>, one commit, to its session_commits, where each is not
    there yet; nothing where the run has none. Best effort: a
    record that cannot be written is left as it stands, and the repair or the switch goes on. None, or, where the record
    could not be read or written, the reason, as _ha_save words it."""
    state = ctx.host.state
    if not ctx.started:
        return None
    try:
        session = state.session_id()
        at, rec = state.find(session, ctx.command, ctx.started)
        if rec is None:
            return None
        for field, value in (("gate_repaired", gate_repaired), ("gate_switched", gate_switched),
                             ("session_commits", session_commits)):
            if value is not None and value not in (rec.get(field) or []):
                rec[field] = list(rec.get(field) or []) + [value]
        rec.update(fields)
        state.save(session, ctx.command, rec, at=at)
    except (OSError, ValueError, state.NoSession) as e:
        return "the run's record could not be saved: %s" % (getattr(e, "strerror", None) or type(e).__name__)
    return None


def _default_copies(ctx, target=None):
    """§2.2's *An untracked copy that holds the default branch's bytes*, the one reading of it -- row C's repair's
    switch or pull, its target <default-ref>; branch-check's switch and the handoff's (§2.2 rule 3), their target
    <target>, the ref each named; the handoff's cut git refused at <default-ref>, taken once §2.3 has staged, so a
    deliverable that was such a copy is tracked by then and never named -- once git refused the move: each path
    ls-files --others --exclude-standard lists that the target holds (_holds) and whose bytes on disk, no link, are
    <default-ref>'s (_default_bytes), each judged alone: a path <default-ref> holds no blob at, or whose read fails, is
    no such copy, and the others are still named (ruling R-Y). Read with GIT_NO_LAZY_FETCH=1; none where the listing
    fails, the stop or the line then naming none."""
    host, root, ref = ctx.host, ctx.root, ctx.ref
    found = []
    with _no_lazy_fetch():
        try:
            listed = host.sb.nul_list(host.sb.git(root, "ls-files", "--others", "--exclude-standard", "-z"))
        except (host.not_run, OSError):
            return []
        for p in listed:
            try:
                if _holds(host, root, target or ref, p) and _default_bytes(host, root, ref, p):
                    found.append(p)
            except (host.not_run, _Unread, OSError):
                continue  # this path read as no copy: <default-ref> holds no blob there, or its read failed
    return found


# --- §4.4's stops: the frame, and each stopping row's commands in the form the run's state selects ---------------

WRITABLE = "<writable path>"  # §4.4: printed as it stands, in place of "$SPECS_PATH", for the operator to replace
_ROW_KEY = {"I": "i", "G": "g", "B′": "bprime", "C′": "cprime", "C″": "cdoubleprime", "C": "c", "D": "de", "E": "de"}


def _quoted(text, span):
    """For each occurrence of <span> in <text>, in order: None where it stands outside a command's single quotes, else
    what stands between the quote and it -- "", "./", ":(literal)" or ":(literal)./" -- as B78 writes a path there,
    a pathspec with :(literal) inside the quotes (phase-handoff §3.2)."""
    out, i = [], text.find(span)
    while i >= 0:
        pre = next((q for q in ("':(literal)./", "':(literal)", "'./", "'") if text[:i].endswith(q)), None)
        out.append(None if pre is None else pre[1:])
        i = text.find(span, i + len(span))
    return out


def _render(ctx, tid, extra=None, tree=None):
    """PH_T[<tid>] filled for the stop with the run's values and <extra>: each "$SPECS_PATH" the resolved path, or on a
    read-only mount <writable path>, double-quoted (§4.4) -- or, given <tree>, another worktree a command runs in,
    '<worktree>' in its place, that tree; each <path>, <file> or <worktree> inside a command's single quotes in B78's
    form (sq_path; a list of files each quoted, one's quotes closed before the next's open, each opening as the first
    does -- with :(literal) where the template's pathspec carries it), any other shown (shown_path). A command that
    removes a copy names the content it rests on, <blob>, read here (_copy_blob)."""
    lines = ctx.lines
    t = lines.PH_T[tid].replace('"$SPECS_PATH"', '"<SPECS_PATH>"')
    values = dict(ctx.values, **(extra or {}))
    if tree is not None:
        t = t.replace('"<SPECS_PATH>"', "'<worktree>'")
        values["<worktree>"] = tree
    values["<SPECS_PATH>"] = WRITABLE if ctx.read_only else ctx.root
    if "<blob>" in t:
        values["<blob>"] = _copy_blob(ctx, values["<path>"])
    for span in ("<path>", "<file>", "<worktree>", "<folder>"):
        if span in t and values.get(span) is not None:
            v = values[span]
            many = list(v) if isinstance(v, (list, tuple)) else [v]
            values[span] = [lines.shown_list(many) if q is None
                            else lines.AsIs(("' '" + q).join(lines.sq_path(p) for p in many))
                            for q in _quoted(t, span)]
    return lines.fill(t, values)


# A Fix: line: its text, a finished line with its commands beneath it (specs_git_lines.joined) or a command alone, those
# commands (remedy's), and the PH_T ids it was rendered from, its own and its commands' -- which WARNS reads, and which _stop drops a row's own commit of an ignored copy by.
_Line = collections.namedtuple("_Line", "text cmds tids")

# A row's own commit of the uncommitted copy at <path> -- B′'s on its last finding, C″'s -- which the ignored copy's
# line takes the place of, where it opens the Fix: (§4.4).
_OWN_COMMIT = frozenset(("rom.stop.bprime.keep", "rom.stop.add", "rom.stop.bprime.commit",
                         "rom.stop.cdoubleprime.commit"))


def _cmd(ctx, tid, extra=None, tree=None):
    """A Fix: line that is a command: its text, and itself in remedy."""
    text = _render(ctx, tid, extra, tree)
    return _Line(text, [text], (tid,))


def _say(ctx, tid, extra=None, quotes=(), tree=None):
    """A Fix: line of prose, with the commands its template names beneath it, for remedy; <quotes> the PH_T id of each."""
    text = _render(ctx, tid, extra, tree)
    return _Line(text, ctx.lines.parted(text)[1], (tid,) + tuple(quotes))


def _others_open(ctx):
    """§4.4's *Under an open run* (R4): the runs of this session open on HEAD's branch -- specs-repo-git §3.5's open-run
    test (host.open_runs_of) over every record of the session but the gate's own run's, the one state.find names by
    --started, whichever run started first, each record's top level held to the repository's (ctx.top, the gate's),
    never to SPECS_PATH as set, which in a specs tree below that top level is not one -- as (path, record), oldest
    first; none where HEAD is on no branch a command may name, which no run is open on. A read: it ends no run's
    protection and writes nothing."""
    if ctx.head is None:
        return []
    state = ctx.host.state
    session = state.session_id()
    own = state.find(session, ctx.command, ctx.started)[0] if ctx.started else None
    return ctx.host.open_runs_of(state, session, ctx.head, ctx.top, time.time(), own=own)


def _hidden(ctx, tree=None):
    """The rule hiding a copy of the gated path in the checkout at <tree> -- SPECS_PATH's where None -- that stands
    there untracked (ignored), else None; read once per tree. In another worktree a read that fails finds none: git
    lists a locked worktree whose folder is not there, and never marks it prunable, and no copy stands in a folder that
    is not there, so the stop prints its form with no ignored copy's line, where the read's failure would have stopped
    the gate."""
    tree = tree or ctx.root
    seen = ctx.__dict__.setdefault("hidden", {})
    if tree not in seen:
        try:
            seen[tree] = ignored(ctx.host, tree, [ctx.path]).get(ctx.path)
        except ctx.host.not_run:
            if tree == ctx.root:
                raise
            seen[tree] = None
    return seen[tree]


# The two sides of each merge a stop names that can make a commit, by its line's tid: the branch it runs on, and what it
# merges. git keeps a file an ignore rule hides from a switch and a fast-forward alone. Not C″'s pull, which row C′ stops
# ahead of on any file in its way (_blocking).
_MERGES = {"rom.stop.merge": ("HEAD", "<default-ref>"),
           "rom.stop.d.pull": ("refs/heads/<branch>", "refs/remotes/origin/<branch>"),
           "rom.stop.d.wt.pull": ("refs/heads/<branch>", "refs/remotes/origin/<branch>"),
           "rom.stop.e.merge": ("refs/heads/<default>", "refs/heads/<branch>")}


def _keep_out(ctx, path, rule, tree=None):
    """The line for a file at <path> that <rule>, an ignore rule, hides in a move's way, in the checkout at <tree> --
    SPECS_PATH's where None -- and that is not the gated document (rom.hidden): another branch chose the path, by what it
    holds there, so the file can be a .env or a key, and the line has it moved out of the repository, never committed or
    stashed, whose commit the handoff would push. Its command is the move."""
    return _say(ctx, "rom.hidden", {"<path>": path, "<rule>": ctx.lines.Shown(ctx.lines.shown_path(rule))},
                ("rom.hidden.move",), tree)


def _own_line(ctx, path, own, tree=None):
    """The line for <path>, which git-read.py's own_lost says a move takes away without a word, as <own> has it, in the
    checkout at <tree> -- SPECS_PATH's where None --: rom.own for a repository of its own, whose folder git removes, rom.own.in
    for a path inside one, rom.own.instead for a file in a submodule's place, rom.own.sparse for what git does not track in a
    sparse checkout, rom.own.refused for what git takes where it refuses a merge, and rom.own.staged for what is staged, .gone
    where the disk has no copy of it, which a stash asks for, and .hand where git can put it into no stash. It keeps all of it: the command moves it out, or into a stash, and
    leaves a folder where a submodule stood, so that git status shows nothing of it."""
    read = ctx.sb.git_read
    if own.holds == read.STAGED:
        at, names = tree or ctx.root, path.split("/")
        gone = not os.path.lexists(os.path.join(at, path))
        barred = gone and any(os.path.lexists(p) and not os.path.isdir(p) for p in (os.path.join(at, *names[:n]) for n in range(1, len(names))))
        way = None if barred else read.told(ctx.sb._inert(at), path, own, "HEAD")[1]  # a file above it: it cannot be written to the disk
        tid = "rom.own.staged.hand" if not way else "rom.own.staged.gone" if gone else "rom.own.staged"
        return _say(ctx, tid, {"<path>": path}, (tid + ".stash",) if way else (), tree)
    if own.holds in (read.PUT_BACK, read.LEFT_OUT):
        pick = {ctx.lines.placeholder("rom.own.refused", "<which git"): int(own.holds == read.LEFT_OUT)}
        return _say(ctx, "rom.own.refused", dict(pick, **{"<path>": path}), ("rom.hidden.move",), tree)
    if own.holds == read.SPARSE:
        return _say(ctx, "rom.own.sparse", {"<path>": path}, ("rom.hidden.move",), tree)
    if own.holds == ctx.sb.INSTEAD:
        return _say(ctx, "rom.own.instead", {"<path>": path}, ("rom.own.move",), tree)
    tid = "rom.own.in" if own.holds is None else "rom.own"
    values = {"<path>": path, "<folder>": own.within, ctx.lines.placeholder(tid, "<a submodule"): 0 if own.module else 1}
    if own.holds is not None:
        values[ctx.lines.placeholder(tid, "<work no")] = own.holds
    return _say(ctx, tid, values, ("rom.hidden.move" if own.holds is None else "rom.own.move",), tree)


def _merge_meets(ctx, fix, tree):
    """The lines that open a stop's <fix> for what its merge would write over at any path but the gated one, whose own
    read is _hidden's: _keep_out's for each file an ignore rule hides, in the checkout at <tree> -- SPECS_PATH's where
    None -- in the way of a path the merge brings (in_the_way; what its other side changed since the two parted, or, where
    they share no commit here, every path they differ on); or loc.ignored.unread where that cannot be read. [] where <fix> names no merge of
    _MERGES, and where <tree>'s folder is not there, as _hidden finds none."""
    sides = next((_MERGES[t] for line in fix for t in line.tids if t in _MERGES), None)
    if sides is None or not os.path.isdir(tree or ctx.root):
        return []
    ours, theirs = (re.sub("<[a-z-]+>", lambda m: ctx.values[m.group()], side) for side in sides)
    try:
        with _no_lazy_fetch():
            base = ctx.sb.git(ctx.root, "merge-base", ours, theirs, check=False)
            paths = _bc_diff(ctx, *((ours + "..." + theirs,) if base.returncode == 0 else (ours, theirs)))
        hidden = in_the_way(ctx.host, tree or ctx.root, paths, [theirs])
    except ctx.host.not_run as e:
        return [_say(ctx, "loc.ignored.unread", {"<git's first line>": _first_said(ctx.host, e)}, (), tree)]
    return [_keep_out(ctx, p, rule, tree) for p, rule in hidden.items() if p != ctx.path]


def _midrun_lines(ctx):
    """§4.4's *Under an open run*: one rom.midrun line for each run _others_open finds, oldest first, naming no command
    -- what stands in a stop's Fix: in place of the row's own, and, as a return's open_runs, in place of what a caller's
    own stop would name."""
    return [_say(ctx, "rom.midrun", {"<command>": rec.get("command"), "<branch>": ctx.head,
                                     "<keys>": " and ".join(k for k in rec.get("keys") or [] if k) or None})
            for _, rec in _others_open(ctx)]


def open_runs(host, root, command, started):
    """phase-handoff §4.4's *A stop or a landing a caller words itself*: that read apart from a gate, for the run of
    this session and <command> whose record <started> names, on the specs tree at <root> (SPECS_PATH as set, "" meaning
    unset): {"open_runs": the lines of _midrun_lines}, empty where §3.1's gate fails on <root>, since a tree that is no
    git repository holds no checkout to move. Nothing is written."""
    g = host.gate(root, notices=False)
    if g["state"] in ("unset", "not-a-repo"):
        return {"open_runs": []}
    ctx = types.SimpleNamespace(host=host, lines=host.lines, root=root, command=command, started=started, top=g["top"],
                                read_only=g["state"] == "read-only", head=host.head_branch(root), values={})
    return {"open_runs": [line.text for line in _midrun_lines(ctx)]}


def _stop(ctx, row, finding, form, out, runs):
    """§4.4's frame for stopping row <row>: the heading; Found:, the finding; Not done:, the row's; Fix:, the lines
    <form>() builds -- or, where another run of the session is open on HEAD's branch, the mid-run form, <runs>
    (_midrun_lines); else opened, where a line of them is a WARNS template and a copy of the
    gated path an ignore rule hides stands in the checkout it runs in (_hidden: SPECS_PATH's, or the worktree row D's
    form names), by that copy's line (rom.ignored), the row's own commit of it dropped (_OWN_COMMIT), then the lines for
    each other copy a merge it names would write over (_merge_meets), and before them, on
    a read-only mount where they name a command, the read-only line -- then the re-run clause, each line after the
    first and each command indented under it, the label alone on its line where a command comes first (specs_git_lines.part); If ignored:, the row's -- Not done: rom.stop.not-done.moved on every row, in place of the
    row's own, where row C's repair switched HEAD off another branch (ctx.switched). Sets out's remedy, every command the Fix: part names in its order,
    and rerun, the re-run clause, in <out>. The frame's lines, in order."""
    lines = ctx.lines
    T = lines.PH_T
    fix = list(runs)
    if not fix:
        fix = list(form())
        tree = getattr(ctx, "moved", None)
        if any(set(line.tids) & lines.WARNS for line in fix):
            rule = _hidden(ctx, tree)
            fix = _merge_meets(ctx, fix, tree) + fix
            if rule is not None:
                fix = [line for line in fix if not set(line.tids) & _OWN_COMMIT]
                fix.insert(0, _say(ctx, "rom.ignored", {"<rule>": lines.Shown(lines.shown_path(rule))},
                                   ("rom.ignored.add", "rom.ignored.commit"), tree))
        if ctx.read_only and any(line.cmds for line in fix):
            fix.insert(0, _say(ctx, "rom.stop.read-only"))
    rerun = _render(ctx, "rom.stop.rerun")
    out["remedy"] = [c for line in fix for c in line.cmds]
    out["rerun"] = rerun
    key = _ROW_KEY[row]
    not_done = "rom.stop.not-done.moved" if getattr(ctx, "switched", False) else "rom.stop.not-done." + key
    label = {tid: T["rom.stop." + tid].partition(":")[0] + ":" for tid in ("found", "not-done", "fix", "if-ignored")}
    return ([T["rom.stop.heading"]] + lines.part(label["found"], finding)
            + lines.part(label["not-done"], _render(ctx, not_done))
            + lines.part(label["fix"], *[line.text for line in fix], rerun)
            + lines.part(label["if-ignored"], _render(ctx, "rom.stop.if-ignored." + {"D": "d", "E": "e"}.get(row, key))))


def _free(ctx, base):
    """<base>, else <base>-<m>, <m> the lowest from 2, where neither refs/heads/ nor refs/remotes/origin/ holds that name
    (specs-repo-git §5's *The Fix names a free branch*; §4.4's C″)."""
    name, m = base, 2
    while any(ctx.sb.git(ctx.root, "show-ref", "--verify", "--quiet", r + name, check=False).returncode == 0
              for r in ("refs/heads/", "refs/remotes/origin/")):
        name, m = "%s-%d" % (base, m), m + 1
    return name


def _lines_of(ctx, *args):
    return [x for x in ctx.sb.text(ctx.sb.git(ctx.root, *args, check=False)).split("\n") if x]


def _worktrees(ctx):
    """git worktree list (sb.worktree_fields), read once per call with GIT_NO_LAZY_FETCH=1, as every read of a gate is
    (phase-handoff §3.3's *Another worktree that holds <default>*): [(folder, ref, prunable)] for each record but this
    checkout's, in git's order -- folder its worktree line's, ref its branch line's (None where it carries none: a
    detached HEAD, a bare repository), prunable whether it carries a prunable line. A record is this checkout's where
    its folder is, by sb.same_folder, the one rev-parse --show-toplevel prints. [] where either read fails: the stop then
    names its switch alone, and git's refusal names the worktree."""
    if "worktrees" not in ctx.__dict__:
        sb, out = ctx.sb, []
        with _no_lazy_fetch():
            try:
                fields = sb.worktree_fields(ctx.root)
            except sb.NotRun:
                fields = []
            top = sb.git(ctx.root, "rev-parse", "--show-toplevel", check=False)
        if fields and top.returncode == 0:
            here, cur = sb.text(top), None
            for field in fields:
                if field.startswith("worktree "):
                    cur = [field[len("worktree "):], None, False]
                    out.append(cur)
                elif cur is not None and field.startswith("branch "):
                    cur[1] = field[len("branch "):]
                elif cur is not None and (field == "prunable" or field.startswith("prunable ")):
                    cur[2] = True
            out = [tuple(w) for w in out if not sb.same_folder(w[0], here)]
        ctx.worktrees = out
    return ctx.worktrees


def _held(ctx, branch):
    """A worktree other than this checkout that holds refs/heads/<branch> (_worktrees) -- its branch line that ref,
    compared whole, never a name read out of other text: ("held", its folder) for the first that carries no prunable
    line, git refusing a switch to <branch> while it does; else ("prunable", its folder) for the first that carries
    one, which git cannot find from here -- its folder gone, or on a path a mount moved -- and refuses the switch for
    until git worktree prune drops it; else None. None where HEAD here is on <branch>: git refuses no switch onto the
    branch the checkout stands on, whatever other worktree is listed with it, this one's own former place among them."""
    if getattr(ctx, "head", None) == branch:
        return None
    want = "refs/heads/" + branch
    found = [(folder, prunable) for folder, ref, prunable in _worktrees(ctx) if ref == want]
    live = [folder for folder, prunable in found if not prunable]
    return ("held", live[0]) if live else ("prunable", found[0][0]) if found else None


def held_by(sb, root, branch):
    """_held for a call that is no gate's: ("held" or "prunable", the folder), or None."""
    return _held(types.SimpleNamespace(sb=sb, root=root), branch)


def _held_lines(ctx, held, branch=None):
    """The Fix: line §3.3's *Another worktree that holds <default>* puts before a switch for <held> (_held):
    rom.stop.switch.held for a worktree that holds <default>; rom.stop.switch.prunable, <the branch> <branch> --
    <default> where None -- for a prunable one, rom.stop.switch.prune-dry and rom.stop.switch.prune beneath
    it and in remedy; [] where None.
    <worktree> single-quoted in B78's form (_render)."""
    if held is None:
        return []
    kind, folder = held
    if kind == "held":
        return [_say(ctx, "rom.stop.switch.held", {"<worktree>": folder})]
    return [_say(ctx, "rom.stop.switch.prunable", {"<worktree>": folder, "<the branch>": branch or ctx.default},
                 ("rom.stop.switch.prune-dry", "rom.stop.switch.prune"))]


def _switch(ctx):
    """The switch onto <default> a stop names, in the form §3.3's *A switch onto <default> that a stop names* selects:
    (its _Line -- as it stands where a local <default> exists; where none does and <default-ref> names a commit, the
    line that makes the branch first -- and the worktree that holds <default>, _held's, that the line naming it goes
    before the switch for: _held_lines in a stop or a locate line, bc.held or bc.prunable in §6.1's words); (None,
    None) where neither form, no worktree read then."""
    if ctx.sb.rev(ctx.root, "refs/heads/" + ctx.default):
        return _cmd(ctx, "rom.stop.switch"), _held(ctx, ctx.default)
    if ctx.ref and ctx.sb.rev(ctx.root, ctx.ref):
        return _cmd(ctx, "rom.stop.switch.make"), _held(ctx, ctx.default)
    return None, None


def _lift(ctx):
    """The session files' lift, where the run carries session_branch (*Row B′'s remedy*); else None."""
    mode, branch = _mode(ctx)
    if mode != "on" or not branch:
        return None
    return _cmd(ctx, "rom.stop.lift", {"<script>": ctx.host.session_branch_script, "<session branch>": branch})


def _form_i(ctx):
    """§4.4's I: the rescue where the detached HEAD holds commits no branch or remote-tracking ref holds, or where the
    commit of an ignored copy opens the Fix: (_hidden), one no ref holds, and always on a branch outside the safe
    class; then the switch onto <default>, the line naming a worktree that holds it before it (_held_lines)."""
    sb, root = ctx.sb, ctx.root
    unsafe = sb.git(root, "symbolic-ref", "-q", "HEAD", check=False).returncode == 0 and ctx.head is None
    keep = not _lines_of(ctx, "for-each-ref", "--contains", "HEAD", "--format=%(refname)", "refs/heads",
                         "refs/remotes")
    fix = []
    if unsafe or keep or _hidden(ctx) is not None:
        name = _free(ctx, "rescue/" + ctx.host.today())
        fix.append(_cmd(ctx, "rom.stop.i.rescue", {"<YYYY-MM-DD>": name[len("rescue/"):]}))
    if ctx.default:
        sw, held = _switch(ctx)
        fix += _held_lines(ctx, held) + [sw] if sw else []
    return fix


def _form_g(ctx, unread=None):
    """§4.4's G, save on a symbolic link (_linked): on a copy a filter driver applies to (<unread> "filtered"), the status
    that runs it; on a read that failed in a partial clone ("partial"), the read that fetches what it lacks, over every ref the gate
    reads -- every branch, local and origin's, and HEAD -- since the read that failed may be the plugin-branch scan's;
    else, where no default branch is known, the two commands that record origin's -- with no origin, the switch the person
    makes, HEAD standing on a branch a handoff made, or, where no branch here can be the default one, the command that makes it --
    and where <default-ref> does not
    exist, the first cause that holds -- <default> with no commit here (an empty commit, --only, so it takes nothing the
    index holds); origin never fetched, or the start's fetch failed, the fetch naming every branch where the clone's
    refspecs leave <default> out; origin not holding <default>."""
    if unread == "filtered":
        return [_say(ctx, "rom.stop.g.filter.say"), _cmd(ctx, "rom.stop.g.filter")]
    if unread:
        folder = ctx.path.split("/")[0] if ctx.path.startswith("specifications/") else posixpath.dirname(ctx.path) or "."
        extra = {"<folder>": folder, "<script dir>": os.path.dirname(ctx.host.session_branch_script)}
        return [_say(ctx, "rom.stop.g.read.say", extra), _cmd(ctx, "rom.stop.g.read", extra)]
    sb, root, origin = ctx.sb, ctx.root, ctx.remote == "origin"
    on = sb.git(root, "symbolic-ref", "-q", "HEAD", check=False)
    if (on.returncode == 0 and sb.text(on) == "refs/heads/%s" % ctx.default
            and sb.git(root, "rev-parse", "--verify", "--quiet", "HEAD", check=False).returncode != 0):
        return [_cmd(ctx, "rom.stop.g.commit")] + ([_cmd(ctx, "rom.stop.g.push")] if origin else [])
    if not origin:
        if ctx.default is not None:
            return []
        there = ctx.host.default_elsewhere(root)
        say = _say(ctx, "rom.stop.g.switch.say", {ctx.lines.placeholder("rom.stop.g.switch.say", "<switch"): 0 if there else 1})
        return [say] if there else [say, _cmd(ctx, "rom.stop.g.make-main")]
    if ctx.default is None:
        return [_cmd(ctx, "rom.stop.g.fetch-all"), _cmd(ctx, "rom.stop.g.set-head"), _say(ctx, "rom.stop.g.set-head.say")]
    if not _lines_of(ctx, "for-each-ref", "--count=1", "refs/remotes/origin") or (ctx.rec or {}).get("offline"):
        follows = any("refs/heads/*:" in s or s.endswith(":refs/remotes/origin/" + ctx.default)
                      for s in _lines_of(ctx, "config", "--get-all", "remote.origin.fetch"))
        return [_cmd(ctx, "rom.stop.g.fetch" if follows else "rom.stop.g.fetch-all")]
    return [_cmd(ctx, "rom.stop.g.push")]


def _shallow(ctx, root):
    """Whether the clone whose top level is <root> is shallow -- rev-parse --is-shallow-repository printing true --
    the one clone in which No fork point's deepening (rom.stop.bprime.deepen) can reach the fork point: git refuses
    fetch --unshallow on a complete clone, whose branch and <default> share no history at any depth."""
    return _is_shallow(ctx.host, root)


def _unrelated(ctx, words, reads, extra=None):
    """*Row B′'s remedy*'s forms for histories that share no commit (phase-handoff §3.3's *No merge is named where the
    histories share no commit*), which name no merge and no deepening: (the opening, rom.stop.bprime.unrelated; the
    words after it -- off a read-only mount, where the run carries session_branch, rom.stop.bprime.unrelated.lift and
    a space first -- then <words>' (rom.stop.bprime.unrelated.switch, bc.unrelated.switch), filled with <extra> and
    naming the switch onto <default> in the form §3.3 selects (_switch) and <reads>, [(placeholder, the read
    rendered)], the reads of what HEAD's branch holds, its commands beneath it: the lift's, the switch's, each read's; the
    switch's _Line, whose tid puts the move in WARNS' reach; and the worktree that holds
    <default>, _switch's)."""
    lines = ctx.lines
    sw, held = _switch(ctx)
    lift = None if ctx.read_only else _lift(ctx)
    first = ()
    if lift:
        first = (_render(ctx, "rom.stop.bprime.unrelated.lift", {"<script>": ctx.host.session_branch_script,
                                                                 "<session branch>": _mode(ctx)[1]}), " ")
    fill = dict(extra or {}, **{"<the switch>": lines.AsIs(sw.text)})
    fill.update((slot, lines.AsIs(text)) for slot, text in reads)
    return _render(ctx, "rom.stop.bprime.unrelated"), lines.joined(*first, _render(ctx, words, fill)), sw, held


def _form_bprime(ctx, finding):
    """§4.4's B′: *Row B′'s remedy* in the form the run's state selects -- misrooted, lift or plain -- its text after
    `<finding> — ` one line, its commands beneath it and in remedy; on No fork point (<finding> no-base) in a complete clone
    (_shallow false), the remedy's form for histories that share no commit in their place (_unrelated), one line, the
    reads rom.stop.bprime.list and rom.stop.bprime.read, the line naming a worktree that holds <default> before it
    (_held_lines); else before it, on a form that names a merge, the deepening on No fork point -- a shallow clone,
    given the test above -- and, on the last finding where <path> holds an uncommitted copy, that copy's commit; after
    it, on the last finding, the line on a merge that stops on <path> itself."""
    if _misrooted_of(ctx) is not None:
        return [_say(ctx, "rom.stop.bprime.misrooted")]
    unrelated = finding == "no-base" and not _shallow(ctx, ctx.root)
    if unrelated:  # git refuses the merge and the deepening alike: the switch, and the read of what HEAD's branch holds
        reads = [("<the list>", _render(ctx, "rom.stop.bprime.list")),
                 ("<the read>", _render(ctx, "rom.stop.bprime.read"))]
        opening, body, sw, held = _unrelated(ctx, "rom.stop.bprime.unrelated.switch", reads)
        tids = ("rom.stop.bprime.unrelated",) + sw.tids + ("rom.stop.bprime.list", "rom.stop.bprime.read")
        text = ctx.lines.joined(opening, " ", body)
        return _held_lines(ctx, held) + [_Line(text, ctx.lines.parted(text)[1], tids)]
    fix = []
    if finding == "no-base":
        fix.append(_cmd(ctx, "rom.stop.bprime.deepen"))
    if finding == "last" and _dirty(ctx):
        fix += [_say(ctx, "rom.stop.bprime.keep"), _cmd(ctx, "rom.stop.add"), _cmd(ctx, "rom.stop.bprime.commit")]
    lift = _lift(ctx)
    if lift:
        extra = {"<script>": ctx.host.session_branch_script, "<session branch>": _mode(ctx)[1]}
        fix.append(_say(ctx, "rom.stop.bprime.lift", extra, ("rom.stop.lift", "rom.stop.merge", "rom.stop.push-merge")))
    else:
        fix.append(_say(ctx, "rom.stop.bprime.plain", None, ("rom.stop.merge", "rom.stop.push-merge")))
    if finding == "last":
        fix.append(_say(ctx, "rom.stop.bprime.settle"))
    return fix


def _form_cprime(ctx, files):
    """§4.4's C′: each untracked file among <files> that holds <default-ref>'s bytes named first in §2.2's words;
    then the three ways, all printed -- commit, set aside, discard (restore over the tracked ones, an rm for each
    untracked one) -- over <files> less those an ignore rule hides, the gated path aside, and less a tracked file in whose
    place a folder with one of those stands: the first two ways put what they hold into a git object, and the third can
    delete it, so each hidden one takes _keep_out's line alone, after them. Less, too, what a repository of its own holds,
    none of which the three ways reach, and a file staged that the disk has no copy of, at which each of the three fails:
    _own_line's for each, that file's first, since a way that names what stands in its place takes it out of the index, and the others last.
    A tracked file whose place a folder with others of <files> has taken comes back with a discard alone, which takes those out by
    itself, and a commit of them takes it along. No add names a file whose deletion is staged, nor one that is staged where the
    patterns of a sparse checkout leave it out: git refuses it there. And there is no second way where git can make no such stash
    (_stash_takes), as of a staged deletion with nothing in its place."""
    host, root, ref = ctx.host, ctx.root, ctx.ref
    moves, ends = _moves_to(host, root, ctx.default, ref, ctx.remote)
    own = {p: x for p, x in ctx.sb.own_lost(root, sorted(moves), ends).items() if p in files}
    new = _names(host, root, "diff", "--cached", "--name-only", "-z", "--relative", "--no-renames", "--diff-filter=A", "HEAD")
    own.update((p, ctx.sb.Own(p, False, ctx.sb.git_read.STAGED)) for p in _off_disk(root, new & set(files)))
    files = [f for f in files if f not in own]
    untracked = set(ctx.sb.nul_list(ctx.sb.git(root, "ls-files", "--others", "-z", "--",
                                               *[_spec(f) for f in files])))
    fix, same = [], []
    for f in files:
        if f in untracked and _holds(host, root, ref, f) and _default_bytes(host, root, ref, f):
            same.append(f)
            fix.append(_say(ctx, "rom.stop.default-copy", {"<path>": f}, ("rom.stop.rm-copy",)))
    hidden = _whole(host, root, ignored(host, root, [f for f in files if f in untracked and f != ctx.path]), set(files))
    staged = [p for p, x in own.items() if x.holds == ctx.sb.git_read.STAGED]
    fix = [_own_line(ctx, p, own[p]) for p in staged] + fix
    apart = [_keep_out(ctx, f, rule) for f, rule in hidden.items() if f not in same] + [_own_line(ctx, p, x) for p, x in own.items() if p not in staged]
    files = [f for f in files if not any(h == f or h.startswith(f + "/") or f.startswith(h + "/") for h in hidden)]
    if not files:
        return fix + apart
    above = {f for f in files if any(g.startswith(f + "/") for g in files)}
    taken = {f for f in above if os.path.isdir(os.path.join(root, f)) and not os.path.islink(os.path.join(root, f))}  # by a folder that stands there
    bars, under = above - taken, {f for f in files if any(f.startswith(g + "/") for g in taken)}  # bars: files that stand in a folder's place
    held = set(files) & set(ctx.sb.nul_list(ctx.sb.git(root, "ls-files", "-z", "--", *[_spec(f) for f in files])))
    dropped = {f for f in files if f not in held | untracked | taken}  # its deletion is staged
    out = _left_out(ctx, held)
    adds = [f for f in files if f not in taken | dropped | out]
    fix.append(_say(ctx, "rom.stop.cprime.commit.say"))
    fix += [_cmd(ctx, "rom.stop.cprime.add", {"<file>": adds})] if adds else []
    fix.append(_cmd(ctx, "rom.stop.cprime.commit", {"<file>": [f for f in files if f not in taken]}))
    if all(any(f.startswith(g + "/") for g in bars) for f in dropped) and _stash_takes(ctx, files):
        fix += [_say(ctx, "rom.stop.cprime.stash.say"), _cmd(ctx, "rom.stop.cprime.stash", {"<file>": [f for f in files if f not in dropped]})]
    fix.append(_say(ctx, "rom.stop.cprime.discard.say"))
    first = [f for f in files if f in untracked and f in under | bars]  # git restores nothing where one of these stands
    fix += [_cmd(ctx, "rom.stop.rm", {"<file>": [f]}) for f in first]
    tracked = [f for f in files if f not in untracked | under]
    fix += [_cmd(ctx, "rom.stop.cprime.restore", {"<file>": tracked})] if tracked else []
    fix += [_cmd(ctx, "rom.stop.rm", {"<file>": [f]}) for f in files if f in untracked and f not in first]
    return fix + apart


def _form_cdoubleprime(ctx):
    """§4.4's C″: on its second finding (ctx.diverged, ruling R-AB), the merge alone -- the session files lifted first,
    the line naming it, the pull, and the line leaving the operator's own commits theirs, never pushed or put in a pull
    request by this stop; on its first, the change's commit where it is not committed; with origin, the pull where origin
    holds a commit the local <default> lacks (the session files lifted first), the note on the other commits the push
    publishes, each subject redacted and shown, the push, and the protected branch's alternative on a free
    update/<YYYY-MM-DD>."""
    root, default, ref, lines = ctx.root, ctx.default, ctx.ref, ctx.lines
    if getattr(ctx, "diverged", False):
        lift = _lift(ctx)
        return ([lift] if lift else []) + [_say(ctx, "rom.stop.cdoubleprime.merge.say"),
                                           _cmd(ctx, "rom.stop.cdoubleprime.pull"),
                                           _say(ctx, "rom.stop.cdoubleprime.own")]
    fix = [_cmd(ctx, "rom.stop.add"), _cmd(ctx, "rom.stop.cdoubleprime.commit")] if _dirty(ctx) else []
    if ctx.remote != "origin":
        return fix
    local = "refs/heads/" + default
    if _lines_of(ctx, "rev-list", "%s..%s" % (local, ref)):
        lift = _lift(ctx)
        fix += ([lift] if lift else []) + [_say(ctx, "rom.stop.cdoubleprime.pull.say"),
                                           _cmd(ctx, "rom.stop.cdoubleprime.pull")]
    mine = set(_lines_of(ctx, "rev-list", "%s..%s" % (ref, local), "--", _spec(ctx.path)))
    others = [c for c in _lines_of(ctx, "rev-list", "%s..%s" % (ref, local)) if c not in mine]
    if others:
        fix.append(_say(ctx, "rom.stop.cdoubleprime.publishes", {"<commits>": _shown_commits(ctx, others)}))
    new = _free(ctx, "update/" + ctx.host.today())
    fix += [_cmd(ctx, "rom.stop.cdoubleprime.push"), _say(ctx, "rom.stop.cdoubleprime.protected.say"),
            _cmd(ctx, "rom.stop.cdoubleprime.branch", {"<new-branch>": new}),
            _cmd(ctx, "rom.stop.cdoubleprime.push-new", {"<new-branch>": new})]
    return fix + _once_merged(ctx)


def _form_c(ctx):
    """§4.4's C, where the offer was not made or did not hold: under misrooted, no command; else the repair the run did
    not make -- where git refused the repair's switch or its pull, first each copy §2.2's paragraph names (ctx.copies,
    _default_copies), in its words, its rm beneath them; then the lift where the run carries session_branch, the switch onto
    <default> -- the line naming a worktree that holds it before it (_held_lines) -- and the pull where origin
    exists."""
    if _misrooted_of(ctx) is not None:
        return [_say(ctx, "rom.stop.c.misrooted")]
    fix = [_say(ctx, "rom.stop.default-copy", {"<path>": f}, ("rom.stop.rm-copy",)) for f in getattr(ctx, "copies", ())]
    lift = _lift(ctx)
    fix += [lift] if lift else []
    sw, held = _switch(ctx)
    fix += _held_lines(ctx, held) + [sw] if sw else []
    return fix + ([_cmd(ctx, "rom.stop.c.pull")] if ctx.remote == "origin" else [])


def _once_merged(ctx):
    """§4.4's *On a read-only specs mount*, after a landing that goes through a pull request: the line that says a run on
    the mount fetches nothing, then the switch and the pull row C names too (_form_c), without which the re-run meets the same stop, the merge
    in the forge having changed nothing the mount shows. None off a mount, nor under misrooted, which names no switch or
    pull."""
    if not ctx.read_only or _misrooted_of(ctx) is not None:
        return []
    return [_say(ctx, "rom.stop.once-merged")] + _form_c(ctx)


def _unfinished(ctx, branch, ref=None):
    """Whether <branch>'s copy of the gated path, or the one of <ref>, carries the mark its command writes with the first
    version, and no lineage record, which it writes last (document-lineage §1): this clone's where its branch holds commits origin's
    lacks, which the stop has pushed, else origin's. False where git cannot read it."""
    sb, root, mine, theirs = ctx.sb, ctx.root, "refs/heads/" + branch, "refs/remotes/origin/" + branch
    if ref is None:
        here, there = sb.rev(root, mine), sb.rev(root, theirs)
        ref = mine if here and (not there or sb.git(root, "merge-base", "--is-ancestor", here, there, check=False).returncode != 0) else theirs if there else None
    r = ref and sb.git(root, "cat-file", "blob", _obj(ref, ctx.path), check=False)
    if not r or r.returncode != 0:
        return False
    front = re.match(r"\ufeff?---[ \t]*\r?\n(.*?)^---[ \t]*$", r.stdout.decode("utf-8", "replace").replace("\r\n", "\n"), re.M | re.S)
    return bool(front and re.search(r"^unfinished[ \t]*:[ \t]*true\b", front[1], re.M) and not re.search(r"^upstreams[ \t]*:", front[1], re.M))


def _form_de(ctx, row):
    """§4.4's D and E, a line ahead of the rest where the branch's copy is marked unfinished: with origin, the push D's ref test and two lists select -- pushed where origin lacks the branch
    or the local one is ahead alone; on diverged branches the merge of origin's commits first, on <branch>, or in the
    worktree that has it checked out (_held), or, where each worktree that holds it is prunable, on <branch> after the
    prune's line (_held_lines); nothing where the local branch is behind or in sync, or there is none -- then the
    forge's step, and on a read-only mount what follows it (_once_merged); with no origin (E), the switch onto
    <default> in §3.3's form, the line naming a worktree that holds it before it (_switch, _held_lines), and the
    merge."""
    fix = [_say(ctx, "rom.stop.de.unfinished")] if _unfinished(ctx, ctx.values["<branch>"]) else []
    if ctx.remote != "origin":
        sw, held = _switch(ctx)
        return fix + _held_lines(ctx, held) + ([sw] if sw else []) + [_cmd(ctx, "rom.stop.e.merge")]
    sb, root, branch = ctx.sb, ctx.root, ctx.values["<branch>"]
    if sb.rev(root, "refs/heads/" + branch):
        mine, theirs = "refs/heads/" + branch, "refs/remotes/origin/" + branch
        ahead = sb.rev(root, theirs) is None or _lines_of(ctx, "rev-list", "%s..%s" % (theirs, mine))
        behind = sb.rev(root, theirs) is not None and _lines_of(ctx, "rev-list", "%s..%s" % (mine, theirs))
        if ahead and not behind:
            fix.append(_cmd(ctx, "rom.stop.push-branch"))
        elif ahead and behind:
            held = _held(ctx, branch)
            if held and held[0] == "held":
                ctx.moved = held[1]  # the pull runs there: the ignored copy's read is made there (_stop)
                wt = {"<worktree>": held[1]}
                fix += [_cmd(ctx, "rom.stop.d.wt.pull", wt), _say(ctx, "rom.stop.d.settle"),
                        _cmd(ctx, "rom.stop.d.wt.push", wt)]
            else:
                fix += _held_lines(ctx, held, branch)  # a prunable worktree's: git refuses the switch until the prune
                away = ctx.head != branch
                lift = _lift(ctx) if away else None
                fix += ([lift] if lift else []) + ([_cmd(ctx, "rom.stop.d.switch")] if away else [])
                fix += [_cmd(ctx, "rom.stop.d.pull"), _say(ctx, "rom.stop.d.settle"),
                        _cmd(ctx, "rom.stop.push-branch")]
                fix += [_cmd(ctx, "rom.stop.d.back", {"<the branch the run stands on>": ctx.head})] if away else []
    return fix + [_say(ctx, "rom.stop.d.forge" if row == "D" else "rom.stop.e.forge")] + _once_merged(ctx)


def _form_unnamed(ctx, where, full):
    """§4.4's E for a branch whose name is outside the safe class: how to find it, by its commit, the name in no command
    -- among this clone's branches where a ref here names it (<full>), else among origin's -- and what to do with it,
    which for one origin has no longer (<where> gone) is no merge in the forge."""
    say = "rom.stop.e.unnamed.gone.say" if where == "gone" else "rom.stop.e.unnamed.say"
    return [_say(ctx, say), _cmd(ctx, "rom.stop.e.unnamed" if full else "rom.stop.e.unnamed.origin")]


def _gone(ctx, branch, entry):
    """What a stop or a line names for <branch>, which origin had and has no longer and which holds <entry> here: ref, the
    copy the push takes, None where no push is named; ahead, whether the local branch holds commits this clone's copy of
    origin's lacks, which no command that deletes it may be named beside; and drops, the commands that delete both, the
    local branch's only while it stands on the commit read here -- none of them where it is ahead, or where HEAD or another worktree stands on it, since git refuses. The push takes the
    newest copy that holds <entry>: the local branch where it lacks nothing of the other, else the other -- which leaves
    the local one's own commits here. Where each holds commits the other lacks, or the other, which is ahead, holds no
    <entry>, no push is named: git moves the remote-tracking ref with a push of the local branch, and what that ref
    alone held would be on no ref."""
    sb, root = ctx.sb, ctx.root
    mine, theirs = "refs/heads/" + branch, "refs/remotes/origin/" + branch
    here, there = sb.rev(root, mine), sb.rev(root, theirs)

    def lacks(a, b):  # whether <a> holds commits <b> lacks; where git cannot tell, it is taken to
        return sb.git(root, "merge-base", "--is-ancestor", a, b, check=False).returncode != 0

    def holds(c):
        return c is not None and sb.git(root, "rev-parse", "--verify", "--quiet", _obj(c, entry), check=False).returncode == 0
    both = here is not None and there is not None and here != there
    ahead = both and lacks(here, there)
    behind = both and lacks(there, here)
    stands = here is not None and (ctx.head == branch or _held(ctx, branch) is not None)
    drops = [] if ahead or stands else [_cmd(ctx, tid, {"<branch>": branch, "<tip>": here}) for tid, at in (
        ("rom.stop.e.gone.local", here), ("rom.stop.e.gone.tracking", there)) if at is not None]
    ref = (None if ahead and behind else mine if here is not None and not behind and holds(here)
           else theirs if holds(there) else None)
    return types.SimpleNamespace(ref=ref, ahead=ahead, drops=drops)


def _form_gone(ctx):
    """§4.4's E for a branch origin has no longer: the push that brings it back and the forge's step, then, for a branch
    dropped on purpose, the commands that delete this clone's copies, or what the local one holds that they would lose;
    where no push is named (_gone), that alone and what to do first."""
    g = _gone(ctx, ctx.values["<branch>"], ctx.path)
    look = _cmd(ctx, "rom.stop.e.gone.look")
    if g.ref is None:
        return [_say(ctx, "rom.stop.e.gone.apart"), look]
    fix = ([_say(ctx, "rom.stop.de.unfinished")] if _unfinished(ctx, ctx.values["<branch>"], g.ref) else []) + [
           _say(ctx, "rom.stop.e.gone.say"), _cmd(ctx, "rom.stop.e.gone.push", {"<ref>": g.ref}),
           _say(ctx, "rom.stop.e.forge")]
    if g.ahead:
        return fix + [_say(ctx, "rom.stop.e.gone.look.say"), look]
    return fix + ([_say(ctx, "rom.stop.e.gone.drop.say")] + g.drops if g.drops else [])


# --- phase-handoff §6's branch-check: behind (§6.1), reuse (§6.2), and §6.2's switch -------------------------------

LS_REMOTE_CAP = 30  # seconds: §2.2 rule 1's ls-remote, capped as an ls-remote is (the global constraints' bounded calls)


def _bc_out(**kw):
    """branch-check's JSON: §6.3's four fields and, where the script runs it, print, ask, remedy and rerun."""
    out = {"stopped": False, "finding": None, "state": None, "switched": None, "remedy": [], "rerun": None,
           "print": [], "ask": None}
    out.update(kw)
    return out


def _bc_rel(sb, specs, folder):
    """<folder> -- absolute, or relative to SPECS_PATH <specs> -- as a path relative to <specs>, as git there spells it
    (session-branch.py's as_git), or None where it lies outside it."""
    if os.path.isabs(folder):
        at, below = os.path.realpath(folder), []
        while not sb.same_folder(at, specs):  # by the folder, not by its text: one typed in another case is the same
            up, name = os.path.split(at)
            if up == at:
                return None
            at, below = up, [name] + below
        rel = "/".join(below) or "."
    else:
        rel = posixpath.normpath(folder)
    return None if rel in (".", "..") or rel.startswith(("../", "/")) else sb.as_git(specs, [rel])[0]


def _bc_root(rel):
    """§6's *The root*: specifications/<the folder at the top of <rel>'s path under specifications/>, or None."""
    parts = (rel or "").split("/")
    return "/".join(parts[:2]) if len(parts) >= 2 and parts[0] == "specifications" and parts[1] else None


def _bc_ks(host, specs, rel):
    """§2.2's <KEY>-<slug> of the folder at <rel>: its name after its kind prefix where workflows-core:addressing §4.1
    reads it prefixed -- the name beginning <KIND>-<key>-, <key> the one off its carrier (host.carrier), so nothing is
    parsed out of the name -- else its whole name, a legacy folder's. As a branch may hold it (_bc_ascii)."""
    name = posixpath.basename(rel)
    found = host.carrier(os.path.join(specs, rel))
    for kind in (host.folder_kinds if found else ()):
        if name.startswith("%s-%s-" % (kind, found[1])):
            return _bc_ascii(name[len(kind) + 1:], found[1])
    return _bc_ascii(name, found[1] if found else None)


_BC_PLAIN = str.maketrans({"ß": "ss", "æ": "ae", "Æ": "AE", "œ": "oe", "Œ": "OE", "ø": "o", "Ø": "O", "ł": "l", "Ł": "L", "đ": "d",
                           "Đ": "D", "ı": "i"})  # Latin letters that no mark can be taken off


def _bc_ascii(name, key):
    """<name>, a folder's <KEY>-<slug>, in the ASCII a branch's name is held to (specs-repo-git §3.2), where a folder's may
    hold any script's letters (workflows-core:addressing §2): a letter without its marks, so zahlungsauslösung, composed or
    not, is zahlungsauslosung; then each run of what is still outside ASCII one hyphen, none at the end. Where that leaves
    nothing behind <key>, or of the name, `folder` stands behind the key, since rule 4's -<n> on a bare key could be another
    folder's key. An ASCII name comes back as it is, and one with an ASCII character outside the class stays outside it, as
    does one of which nothing is left and whose key no carrier tells."""
    if name.isascii():
        return name
    plain = "".join(c for c in unicodedata.normalize("NFD", name).translate(_BC_PLAIN) if unicodedata.category(c)[0] != "M")
    out = re.sub(r"[^\x00-\x7f]+", "-", plain).rstrip("-.")
    return key + "-folder" if key and out in ("", key) else out or name


def _bc_chain(ctx, root):
    """The run's chain under <root>: each of its folders there and every folder above it, up to the root."""
    chain = set()
    for rel in ctx.folders:
        if rel is not None and _bc_root(rel) == root:
            parts = rel.split("/")
            chain.update("/".join(parts[:k]) for k in range(2, len(parts) + 1))
    return chain


def _bc_on_chain(ctx, path, root, chain):
    """Whether <path>, under <root>, lies in no other unit's folder off the chain (§6.1's stack test): no folder on its
    way down from the root, outside <chain>, whose name opens EPIC- or PRD-; nor, in a tree written before the
    prefixes (workflows-core:addressing §5), an unprefixed one outside §2's register of reserved names
    (host.reserved) in which §4 finds a carrier (host.carrier) -- the positive evidence §4.1 places such a folder by."""
    parts = path.split("/")
    for k in range(len(root.split("/")), len(parts) - 1):
        folder = "/".join(parts[:k + 1])
        if folder in chain:
            continue
        if parts[k].startswith(("EPIC-", "PRD-")):  # another unit's folder, by its kind prefix
            return False
        if not ctx.host.reserved(parts[k]) and ctx.host.carrier(os.path.join(ctx.root, folder)):  # a legacy one
            return False
    return True


def _bc_paths(ctx, root, *revs):
    """The paths git diff --name-only <revs> prints under <root>, its pathspec literal and the paths relative to
    SPECS_PATH, renames as two paths, in git's order."""
    return ctx.sb.nul_list(ctx.sb.git(ctx.root, "diff", "--name-only", "-z", "--no-renames", "--relative", *revs, "--",
                                      ":(literal)./" + root + "/"))


def _bc_suffixed(name, base):
    """Whether <name> is <base> with phase-handoff §2.2 rule 4's -<n> suffix: <base>, a hyphen, then the digits 0 to 9
    alone (str.isdigit takes other scripts' digits too) -- rule 4's grammar read on a name already known, the name
    test's and the stack test's (_bc_builds), never a key read out of <name>."""
    tail = name[len(base) + 1:]
    return name.startswith(base + "-") and tail != "" and tail.strip("0123456789") == ""


def _bc_builds(ctx, root, no_base=False):
    """§6.1's *It does*: a prefix was passed, and HEAD is the name §2.2 gives it and the first folder, or that name with
    rule 4's -<n> suffix (_bc_suffixed) where branch-key resolves HEAD to a key of the run key set -- the record's keys,
    the record --started names, so none on a call with no record, which takes no suffix (the name test); or an earlier
    phase's branch of the run's chain under <root> that changed a file of it since it forked (the stack
    test): another prefix's, named for a folder of the chain, with or without rule 4's -<n> suffix, and of the paths
    <default-ref>...HEAD prints there, less the session files, one in no off-chain unit's folder (_bc_on_chain). On
    *No fork point* (<no_base>) that diff cannot be read, and a branch named so counts as one the run builds on."""
    host, head, prefix = ctx.host, ctx.head, ctx.prefix
    if not prefix:
        return False
    first = ctx.folders[0] if ctx.folders else None
    if first is not None:
        name = "%s/%s" % (prefix, _bc_ks(host, ctx.root, first))
        if head == name:
            return True
        keys = [k for k in ((ctx.rec or {}).get("keys") or []) if k]  # the run key set: none without a record
        suffixed = _bc_suffixed(head, name)
        if suffixed and host.branch_key(head, keys)["key"] is not None:  # resolved against the set, never read
            return True
    other = host.branch_key(head, [])["prefix"]
    if other is None or other == prefix:
        return False
    rest = head[len(other) + 1:]
    chain = _bc_chain(ctx, root)
    names = [_bc_ks(host, ctx.root, f) for f in chain]
    named = any(rest == ks or _bc_suffixed(rest, ks) for ks in names)
    if not named:
        return False
    if no_base:
        return True
    return any(not ctx.sb.classify(p) and _bc_on_chain(ctx, p, root, chain)
               for p in _bc_paths(ctx, root, "%s...HEAD" % ctx.ref))


def _bc_diff(ctx, *revs):
    """The paths git diff --name-only <revs> prints, every path in the repository, relative to SPECS_PATH, renames as
    two paths, NUL-terminated, in git's order."""
    return ctx.sb.nul_list(ctx.sb.git(ctx.root, "diff", "--name-only", "-z", "--no-renames", "--relative", *revs))


def _bc_writes(ctx, builds, base):
    """§6.1's *An ignored copy the merge or the switch would meet*, its read set: the paths the move a stop names
    writes, under the root or not, the session files among them. The merge's (<builds>): every path <default-ref>
    changed since the fork <base>; on *No fork point* (<base> None), every path HEAD and <default-ref> differ on, which
    holds every path a merge can write. The switch's: every path HEAD and <default-ref> differ on, then, where a local
    <default> stands at another commit, each further path HEAD and it differ on -- the switch writes the paths HEAD and
    <default> differ on, the re-run's catch-up those <default> and <default-ref> differ on, and the two diffs hold them
    between them."""
    if builds and base:
        return _bc_diff(ctx, base, ctx.ref)  # the merge: every path <default-ref> changed since the fork
    if builds:
        return _bc_diff(ctx, "HEAD", ctx.ref)  # *No fork point*: every path a merge can write
    out = _bc_diff(ctx, "HEAD", ctx.ref)
    local = ctx.sb.rev(ctx.root, "refs/heads/" + ctx.default)
    if local and local != ctx.sb.rev(ctx.root, ctx.ref):
        seen = set(out)
        out += [p for p in _bc_diff(ctx, "HEAD", "refs/heads/" + ctx.default) if p not in seen]
    return out


def _bc_stop(ctx, root, changed, left, base=None):
    """§6.1's stop for <root>, its paths <changed> and, of them, <left> outside the session files -- both None on *No
    fork point*, <base> the fork point otherwise: (its words, from the finding to the form's last word, the commands it
    names, and the finding alone, which §6.3's state holds) -- the mid-run form
    where another run of the session is open on HEAD's branch (_others_open, a read); else misrooted; else the form
    naming a merge (Row B′'s remedy) or a switch, read-only, lift or plain -- on *No fork point* in a complete clone, a
    form that would name the merge being the remedy's for histories that share no commit (_unrelated), which names the
    switch and bc.read in bc.unrelated.switch's words -- opened, where an ignored copy stands at a path that move
    writes (_bc_writes, ignored), by _keep_out's words for each copy, and on *No fork point* a merge's, before those,
    by the deepening (bc.deepen) where the clone is shallow (_shallow); a form naming the switch, after the ignored
    copies' words, by bc.held or bc.prunable where a worktree other than this checkout holds <default> (_switch,
    _bc_held), its prune's dry run and the prune in remedy before the form's own commands."""
    host, lines = ctx.host, ctx.lines
    no_base = changed is None
    root_shown = lines.Shown(lines.shown_path(root))
    if no_base:
        finding = lines.fill("bc.finding.no-base", {"<branch>": ctx.head, "<default>": ctx.default,
                                                    "<root>": root_shown})
    else:
        finding = lines.fill("bc.finding", {
            "<n>": len(left), "<root>": root_shown, "<default>": ctx.default, "<branch>": ctx.head,
            "<path list>": lines.shown_list(left[:10]), "<m>": len(left) - 10 if len(left) > 10 else None})
    builds = _bc_builds(ctx, root, no_base)
    runs = _others_open(ctx)  # §6.1's mid-run read, the call's own open-run test: it writes nothing
    if runs:
        tid = "bc.midrun.merge" if builds else "bc.midrun.switch"
        return finding + " — " + " ".join(lines.fill(tid, {
            "<command>": rec.get("command"), "<branch>": ctx.head,
            "<keys>": " and ".join(k for k in rec.get("keys") or [] if k) or None}) for _, rec in runs), [], finding
    if _misrooted_of(ctx) is not None:
        return (finding + " — " + _render(ctx, "rom.stop.bprime.misrooted" if builds else "bc.nobuild.misrooted"), [],
                finding)
    lift = None if ctx.read_only else _lift(ctx)
    held = None  # the worktree that holds <default>, where the form names the switch onto it (_switch)
    unrelated = no_base and builds and not _shallow(ctx, ctx.root)
    if unrelated:  # §3.3's form for histories that share no commit: no merge, no deepening; the switch and the read
        read = _render(ctx, "bc.read", {"<root>": lines.AsIs(lines.sq_path(root))})
        opening, body, _sw, held = _unrelated(ctx, "bc.unrelated.switch", [("<the read>", read)],
                                              {"<root>": root_shown})
        opening = (_render(ctx, "rom.stop.read-only") + " " if ctx.read_only else "") + opening + " "
    elif builds:
        opening = _render(ctx, "rom.stop.read-only") + " " if ctx.read_only else ""
        if lift:
            extra = {"<script>": host.session_branch_script, "<session branch>": _mode(ctx)[1]}
            body = _render(ctx, "rom.stop.bprime.lift", extra)
        else:
            body = _render(ctx, "rom.stop.bprime.plain")
    else:
        sw, held = _switch(ctx)
        the = {"<the switch>": lines.AsIs(sw.text)}
        if ctx.read_only:
            opening, body = _render(ctx, "bc.nobuild.read-only") + " ", _render(ctx, "bc.nobuild.read-only.switch", the)
        elif lift:
            opening = _render(ctx, "bc.nobuild") + " "
            body = _render(ctx, "bc.nobuild.lift", dict(the, **{"<script>": host.session_branch_script,
                                                                 "<session branch>": _mode(ctx)[1]}))
        else:
            opening, body = _render(ctx, "bc.nobuild") + " ", _render(ctx, "bc.nobuild.switch", the)
    words = _bc_warn(ctx, _bc_writes(ctx, builds and not unrelated, base), [ctx.ref] + (
        [] if builds and not unrelated or not ctx.sb.rev(ctx.root, "refs/heads/" + ctx.default) else ["refs/heads/" + ctx.default]))
    if no_base and builds and not unrelated:  # a shallow clone, given the test above: the deepening first
        deepen = lines.AsIs(_render(ctx, "rom.stop.bprime.deepen"))
        words = lines.joined(_render(ctx, "bc.deepen", {"<the deepening>": deepen}), words, sep="; then ")
    said = lines.joined(finding + " — " + opening, lines.joined(words, _bc_held(ctx, held), body, sep="; then "))
    return said, lines.parted(said)[1], finding


def _bc_held(ctx, held):
    """§6.1's *Another worktree that holds <default>*: for <held> (_held), the words a form naming the switch onto
    <default> puts after its opening and the ignored copies' words -- bc.held, or, for a prunable worktree, bc.prunable
    -- with its commands beneath them; "" where None."""
    if held is None:
        return ""
    kind, folder = held
    return _render(ctx, "bc.held" if kind == "held" else "bc.prunable", {"<worktree>": folder})


def _bc_warn(ctx, paths, ends):
    """§6.1's *An ignored copy the merge or the switch would meet*: for each file an ignore rule hides here in the way of
    <paths>, a move that ends at the commits <ends> (in_the_way, §4.4's read), in its order, _keep_out's words, joined by
    "; ", with its command, the move, beneath them -- "" where none stands."""
    return ctx.lines.joined(*[_keep_out(ctx, p, rule).text for p, rule in in_the_way(ctx.host, ctx.root, paths, ends).items()],
                            sep="; ")


def _bc_behind(ctx):
    """§6.1 on HEAD's branch, once for each root in the order the folders were given: [(the stop's words, its
    commands, its finding)] for each root behind <default-ref>, or where merge-base HEAD <default-ref> finds no fork point (*No fork
    point*, which cannot be told) -- none where HEAD is no plugin branch, and none for a root where no path is left once
    the session files are taken out."""
    host, sb = ctx.host, ctx.sb
    ctx.head = host.head_branch(ctx.root)
    ctx.values["<branch>"] = ctx.head
    if ctx.head is None or not host.branch_key(ctx.head, [])["plugin_branch"]:
        return []
    stops = []
    for root in ctx.roots:
        mb = sb.git(ctx.root, "merge-base", "HEAD", ctx.ref, check=False)
        if mb.returncode == 1 or (mb.returncode == 0 and not sb.text(mb)):
            stops.append(_bc_stop(ctx, root, None, None))  # *No fork point* (§3.6's *A shallow clone*): no diff to read
            continue
        if mb.returncode != 0:
            raise host.not_run("git merge-base: %s" % host.first_line(mb, error=True))
        changed = _bc_paths(ctx, root, sb.text(mb), ctx.ref)
        left = [p for p in changed if not sb.classify(p)]
        if left:
            stops.append(_bc_stop(ctx, root, changed, left, sb.text(mb)))
    return stops


def _bc_result(ctx, stops, lead=(), switched=None):
    """The JSON for §6.1's <stops> (_bc_behind), printed under the lines <lead>: each stop's words and the re-run
    clause, after bc.stop's lead, one line per root, its commands beneath it; and state, each stop's finding alone, one line per root -- no
    remedy and no re-run clause, so a caller that goes on past the stop can record what it found (§6.3)."""
    rerun = _render(ctx, "rom.stop.rerun")
    texts = [ctx.lines.joined(words, " ", rerun) for words, _, _ in stops]
    return _bc_out(stopped=bool(stops), finding="\n".join(texts) or None,
                   state="\n".join(found for _, _, found in stops) or None, switched=switched,
                   remedy=[c for _, cmds, _ in stops for c in cmds], rerun=rerun if stops else None,
                   print=list(lead) + [ctx.lines.fill("bc.stop", {"<the stop>": ctx.lines.AsIs(t)}) for t in texts])


def _bc_ctx(host, root, command, folders, started, prefix, reuse_later, notice, ended):
    """§6's gate and what the check reads of the run, or None where the gate fails and the check passes silently:
    SPECS_PATH <root> set, an existing directory and a repository (host.gate); <default-ref>, the record's -- the one
    <started> names -- or §3.2's resolved now, naming a commit; no specs_git: blocked; HEAD on a branch a command may
    name (host.head_branch). The folders relative to <root> (_bc_rel; None for one outside it) and their distinct
    roots, in the order given."""
    sb = host.sb
    rec = host.state.find(host.state.session_id(), command, started)[1] if started else None
    g = host.gate(root, notices=False)
    if g["state"] in ("unset", "not-a-repo"):
        return None
    r = rec or {}
    d = ({k: r.get(k) for k in ("default", "default_ref", "remote")} if r.get("default")
         else host.resolve_default(root, False))
    if not d["default_ref"] or sb.git(root, "rev-parse", "--verify", "--quiet", d["default_ref"],
                                      check=False).returncode != 0:
        return None
    head = host.head_branch(root)
    if r.get("specs_git") == "blocked" or head is None:
        return None
    rels = [_bc_rel(sb, root, f) for f in folders]
    roots = list(dict.fromkeys(x for x in (_bc_root(rel) for rel in rels) if x))
    return types.SimpleNamespace(
        host=host, sb=sb, lines=host.lines, root=root, top=g["top"], read_only=g["state"] == "read-only",
        command=command, started=started, rec=rec, prefix=prefix, reuse_later=reuse_later, notice=notice,
        ended=list(ended), given=list(folders), folders=rels, roots=roots, head=head, default=d["default"],
        ref=d["default_ref"], remote=d["remote"], notes=[], switched=False, own=None, switches=False,
        values={"<default>": d["default"], "<default-ref>": d["default_ref"], "<branch>": head, "<command>": command})


def _bc_call(ctx, stamps, branch):
    """The branch-check call §6.2's question's first option -- and its switch's moving question's -- runs: the asking
    call's --specs, --command, --started, every --folder= and --prefix, the --ended stamps <stamps>, and --switch
    <branch>, every value quoted, as the skill runs it; with no <branch>, the check's own call again, the answer to the
    moving question before the run's own branch is brought up to origin's (_bc_own)."""
    parts = ["--specs", ctx.root, "branch-check", "--command", ctx.command]
    parts += ["--started", ctx.started] if ctx.started else []
    parts += ["--folder=" + f for f in ctx.given] + ["--prefix", ctx.prefix]
    for s in stamps:
        parts += ["--ended", s]
    parts += ["--switch", branch] if branch else []
    return " ".join(["python3", shlex.quote(ctx.host.script), *(shlex.quote(p) for p in parts)])


def _bc_reuse(ctx):
    """§6.2: where a prefix was passed, no --reuse-later, no misrooted from any source and no read-only mount -- the
    branch the handoff would reuse for the prefix and the first folder, resolved as §2.2 resolves it where the record
    holds a run key set with a key in it (resolve_branch: rule 3 on the name, its ownership test reading that set, else
    rule 4's walk to the first suffixed name of the run's own, R-P), and on the name alone otherwise, as before rule 4
    reused (_rb_ref, then _rb_own with no key test) -- that branch existing, one rule 3 may reuse (*Never a branch that
    shares no commit*: none where merge-base <ref> <default-ref> finds no fork point in a complete clone, a read made
    before the merge test; unmerged by branch_merged, where it cannot answer, unmerged), not HEAD, and holding open
    work under the first folder's root -- none to list where there is no fork point, in a shallow clone too: the
    question, kind reuse, its on["1"] the --switch call (_bc_call), its on["2"] the Stop line, stop: true. None
    otherwise. origin is asked first (_bc_ask), so a branch pushed from another clone is one of them, and so is what
    origin's copy of HEAD's own branch holds: where HEAD's is the one, ctx.own is set, (origin's answer, why it is
    short), for _bc_own to bring it up. Returns (the question or None, the
    lines on what origin did not say, which the question's print holds where there is one): bc.unfetched for a branch of
    the run's own name origin has and this clone could not fetch; bc.gone for one origin has no longer; bc.shallow in
    place of the question where a shallow clone holds no fork point; and, origin not fetched at the run's start or not
    answering, bc.offline above the question, bc.unasked where there is none."""
    host, lines = ctx.host, ctx.lines
    if not ctx.prefix or ctx.reuse_later or ctx.read_only or _misrooted_of(ctx) is not None:
        return None, []
    first = ctx.folders[0] if ctx.folders else None
    root = _bc_root(first)
    if root is None:
        return None, []
    own = "%s/%s" % (ctx.prefix, _bc_ks(host, ctx.root, first))
    if not host.branch_key(own, [])["plugin_branch"]:
        return None, []
    keys = [k for k in ((ctx.rec or {}).get("keys") or []) if k]  # the run key set: none without a record

    def settled(remote, heads=None):  # the branch the handoff would reuse and its ref, or (None, None)
        if keys:
            got = resolve_branch(host, ctx.root, ctx.prefix, folder=first, keys=keys, remote=remote,
                                 default_ref=ctx.ref, heads=heads)
            return (got["name"], got["ref"]) if got["how"] == "reuse" else (None, None)
        ref = _rb_ref(host, ctx.root, own, remote, heads)
        return (own, ref) if ref and _rb_own(host, ctx.root, own, ref, ctx.prefix, None, ctx.ref) else (None, None)

    def named(name):
        return name == own or _bc_suffixed(name, own)

    asked, short = _bc_ask(ctx, named)
    name, ref = settled("unreachable" if short == 1 else ctx.remote, asked.heads if asked else None)
    lead = [lines.fill("bc.unfetched", {"<branch>": n}) for n in (asked.unfetched if asked else ()) if named(n)][:1]

    def unsaid(tid, branch):
        if short is None:
            return lead
        return lead + [lines.fill(tid, {"<branch>": branch, lines.placeholder(tid, "<could not be"): short})]

    if name is None or name == ctx.head:
        ctx.own = None if name is None else (asked, short)
        return None, unsaid("bc.unasked", own)
    mb = ctx.sb.git(ctx.root, "merge-base", ref, ctx.ref, check=False)
    if mb.returncode not in (0, 1):
        raise host.not_run("git merge-base: %s" % host.first_line(mb, error=True))
    fork = ctx.sb.text(mb) if mb.returncode == 0 else ""
    if fork and not _bc_paths(ctx, root, fork, ref):
        return None, unsaid("bc.unasked", own)
    if asked and name not in asked.heads and ctx.sb.rev(ctx.root, "refs/remotes/origin/" + name):  # origin had it
        lead.append(lines.fill("bc.gone", {"<branch>": name}))
    if not fork:  # a shallow clone's, given _rb_own's test: nothing to list, and the handoff would meet the branch
        return None, unsaid("bc.unasked", own) + [_render(ctx, "bc.shallow", {"<branch>": name, "<the deepening>": (
            lines.AsIs(_render(ctx, "rom.stop.bprime.deepen")))})]
    v = {"<branch>": name}
    stop = lines.fill("bc.reuse.stop", dict(v, **{"<root>": lines.Shown(lines.shown_path(root)),
                                                  "<default>": ctx.default}))
    lead = unsaid("bc.offline", name)
    return {"kind": "reuse", "print": lead,
            "choices": [lines.fill("bc.choice.switch", v), lines.fill("bc.choice.stop", v)],
            "on": {"1": {"run": _bc_call(ctx, ctx.ended, name), "timeout_ms": GATE_TIMEOUT_MS},
                   "2": {"print": [stop], "stop": True}}}, lead


def _bc_ask(ctx, named):
    """§6.2's *Origin is asked first*, once a run: (_ask_origin's answer, by _ask_marked, or None; and why the refs of
    this clone may lack what origin has: 0 where the run's start could not fetch (its record's offline), 1 where origin
    did not answer this call, or did not in full an earlier one of the run (origin_asked), else None). What came of an
    earlier asking, a gate's (_gate_ask) or this check's, stands, so a run asks no more. The branches <named> takes are
    each written to a remote-tracking ref, whatever the clone's refspecs bring, so that the switch the question offers
    finds one. Not asked with no origin."""
    rec = ctx.rec or {}
    if ctx.remote != "origin":
        return None, None
    if rec.get("offline"):
        return None, 0
    if rec.get("origin_asked"):
        return None, None if rec["origin_asked"] == "answered" else 1
    asked = _ask_marked(ctx, named)
    return asked, 1 if asked is None else None


def _bc_own(ctx, lead, asked, short):
    """§6.2's *The run's own branch, behind `origin`'s*: HEAD's branch, the one the handoff would reuse, brought up to
    origin's copy of it, <asked> and <short> _bc_ask's. None where the check goes on from it, its lines added to <lead>:
    where this clone has no ref of origin's copy, origin has the branch no longer (said by <asked>, or, where an earlier
    call of the run asked, by one ls-remote), or HEAD's holds all of origin's commits; and bc.parted, where origin did not
    say that it has the branch, and each holds commits the other lacks or no fast-forward went through. Else what the call
    returns: the moving question, where another run of the session is open here (others_open, its answer this call again
    with --ended, which ends their protection as the call's first write) -- save where a file stands in the merge's way
    (_bc_in_way), which stops it unasked, naming nothing to run; bc.apart, where each holds commits the other lacks or git
    refuses the merge; or §6.1's read under bc.brought (_bc_moved). The merge is the switch's (_bc_merge), of the one
    commit read here."""
    host, lines, sb, root, head = ctx.host, ctx.lines, ctx.sb, ctx.root, ctx.head
    ctx.theirs = sb.rev(root, "refs/remotes/origin/" + head) if ctx.remote == "origin" else None
    ctx.lags = _bc_lags(ctx, "refs/heads/" + head)
    if not ctx.lags:
        return None
    has = head in asked.heads if asked else None
    if asked is None and short is None:
        said = sb.git_bounded(root, LS_REMOTE_CAP, "ls-remote", "--exit-code", "--heads", "origin", "refs/heads/" + head)
        has = {0: True, 2: False}.get(said.returncode)
    if has is False:
        return None

    def behind(why):  # origin did not say that it has the branch, so nothing stops a run for it
        lead.append(lines.fill("bc.parted", {"<branch>": head, "<the reason>": why, lines.placeholder(
            "bc.parted", "<your <branch>"): 1}))

    if ctx.lags == "apart":
        if has:
            return _bc_apart(ctx, None, lead, None, _others_open(ctx))
        lead.append(lines.fill("bc.parted", {"<branch>": head, lines.placeholder("bc.parted", "<your <branch>"): 0}))
        return None
    _mode(ctx)  # read, with what follows, before the call's first write
    runs = [r for r in _others_open(ctx) if r[1].get("started") not in ctx.ended]
    if not has:
        _bc_behind(ctx)  # where the merge then fails, the check goes on to this read: one that raises does so unanswered
    if runs:  # nobody is asked to end a run's protection for a move git then refuses
        try:
            way = _bc_in_way(ctx, _bc_diff(ctx, "HEAD", ctx.theirs), _lift(ctx))[1]
        except (host.not_run, _Unread) as e:
            if has or host.signal_of(e) is not None:
                raise
            behind(_first_said(host, e))  # a partial clone that cannot fetch what the read needs
            return None
        if way and has:
            return _bc_apart(ctx, None, lead, None, runs, way)
        if way:
            behind(_render(ctx, "bc.own.way", {"<path list>": lines.shown_list(way)}))
            return None
    what = lines.fill("bc.own.move", {"<branch>": head})
    move = {"command": ctx.command, "the move": what, "call": lambda stamps: _bc_call(ctx, stamps, None),
            "timeout_ms": GATE_TIMEOUT_MS}
    ask = others_open(host, ctx.top, host.state.session_id(), ctx.started, ctx.ended, move)[0]
    if ask is not None:
        return _bc_out(ask=ask)
    with _as_called(ctx):
        sess = _session_of(ctx, "bc.session-not-run")
        moved, merged = (True, _bc_merge(ctx)) if sess is None else sess.wrap(lambda: _bc_merge(ctx))
    lead += ctx.notes
    if not moved:
        text = lines.fill("bc.switch.skipped", {lines.placeholder("bc.switch.skipped", "<the switch"): 1, "<branch>": head,
                                                "<the lift's line>": merged})
        return _bc_out(stopped=True, finding=text, print=lead + [lines.fill("bc.stop", {"<the stop>": lines.AsIs(text)})])
    if merged.returncode != 0 and not has:
        behind(_render(ctx, "bc.apart.capped") if merged.returncode == 124 else _refused_over(ctx, merged))
        return None
    if merged.returncode != 0:
        return _bc_apart(ctx, merged, lead, None)
    return _bc_moved(ctx, lead + _bc_brought(ctx, head), None)


def _bc_merge(ctx):
    """The fast-forward of HEAD's branch to the commit of origin's copy this call read (ctx.theirs), capped (PULL_CAP):
    nothing is fetched again, so nothing is written that was not read, and a file an ignore rule hides is refused, never
    written over."""
    return ctx.sb.git_bounded(ctx.root, PULL_CAP, "merge", "--ff-only", "--no-overwrite-ignore", "--no-stat", ctx.theirs,
                              settings=("-c", "merge.autoStash=false"))


def _bc_brought(ctx, branch):
    """The line after a fast-forward that went through (_bc_merge)."""
    return [ctx.lines.fill("bc.brought", {"<branch>": branch, "<sha7>": ctx.theirs[:7]})]


def _first_said(host, e):
    """The first line of what <e> says, redacted, else its type."""
    return next((x.strip() for x in host.redact_text(str(e)).splitlines() if x.strip()), type(e).__name__)


def _bc_moved(ctx, lead, switched):
    """§6.1 on HEAD's branch after a move this call made, printed under <lead>: past the first write no read exits 2, so
    one that raises stops with bc.unread, its opening the switch's where <switched>, else the fast-forward's."""
    host, lines = ctx.host, ctx.lines
    branch = host.head_branch(ctx.root)
    try:
        with _no_lazy_fetch():
            stops = _bc_behind(ctx)
    except Exception as e:  # past the first write no read exits 2: the stop says the check could not be read
        if host.signal_of(e) is not None:
            raise
        first = _first_said(host, e)
        rerun = _render(ctx, "rom.stop.rerun")
        text = lines.fill("bc.unread", {lines.placeholder("bc.unread", "<switched to"): 0 if ctx.switches else 1,
                                        "<branch>": branch, "<default>": ctx.default, "<git's first line>": first,
                                        "<root>": lines.Shown(lines.shown_path(_bc_root(ctx.folders[0])))}) + " " + rerun
        return _bc_out(stopped=True, finding=text, rerun=rerun, switched=switched,
                       print=lead + [lines.fill("bc.stop", {"<the stop>": lines.AsIs(text)})])
    return _bc_result(ctx, stops, lead, switched)


def branch_check(host, root, command, folders, started, prefix=None, reuse_later=False, misrooted_notice=None,
                 ended=()):
    """phase-handoff §6's branch-check for the run of this session and <command>, on the specs tree at <root> (SPECS_PATH
    as set, "" meaning unset) and its <folders>, each absolute or relative to it: §6's gate, passing silently where it
    fails (a detached HEAD among them); §6.2 first (_bc_reuse), its question returned where it asks; else §6.1 on
    HEAD's branch per distinct root (_bc_behind), under the lines on what origin did not say. Every read with
    GIT_NO_LAZY_FETCH=1, and nothing written but what §6.2's asking fetches and its record (_ask_marked). Returns
    {stopped, finding, state, switched, remedy, rerun, print, ask} (phase-handoff §6.3): finding each stop's words and
    the re-run clause, one line per root; state the finding of each stop §6.1 made, alone, with no remedy and no re-run
    clause, one line per root that stops, or None where §6.1 made none; remedy every command the stops name, in order;
    rerun that clause where a stop is made; print bc.stop's line for each; ask §6.2's question, kind reuse, which
    prints nothing yet. <ended>, the call's --ended stamps, goes on into the question's --switch call. Where <started>
    names no record of <command> in this session, the check reads as a call with no record does, and, past §6's gate,
    bc.started-none opens its print, or its question's (§6.3's *A --started that names no record*); the --switch call
    (branch_switch) prints no such line."""
    lazy = os.environ.get("GIT_NO_LAZY_FETCH")
    with _no_lazy_fetch():
        ctx = _bc_ctx(host, root, command, folders, started, prefix, reuse_later, misrooted_notice, ended)
        if ctx is None:
            return _bc_out()
        ctx.lazy = lazy
        ask, lead = _bc_reuse(ctx)
        own = _bc_own(ctx, lead, *ctx.own) if ctx.own is not None else None
        out = _bc_out(ask=ask) if ask is not None else own or _bc_result(ctx, _bc_behind(ctx), lead)
        if started and ctx.rec is None:  # GATE-STARTED-NONE: read as with no record, and said
            _note_unrecorded(out, ctx.lines.fill("bc.started-none", {"<stamp>": started, "<command>": command}))
        return out


def branch_switch(host, root, command, folders, started, prefix, branch, misrooted_notice=None, ended=()):
    """phase-handoff §6.2's *Switch*, the --switch call §6.2's question's first option names. §6's gate first, passing
    silently where it fails; on a read-only mount or under misrooted from any source no switch, and §6.1's read
    returned (_bc_behind). <branch> is the one the question named, which the CLI holds to a plugin branch of <prefix>
    in the safe class; a first folder with no root (_bc_root), for which §6.2 asks nothing, is a usage error
    (host.not_run). Where HEAD is <branch> already nothing moves: bc.already, then §6.1. Otherwise, before anything is
    written -- so a failure of them exits 2 with nothing done -- D15's read over the paths the switch writes (diff
    HEAD <target>, ignored), and those the merge after it writes where the branch here is behind origin's, and the run's
    mode. A copy that read found stops a call carrying no --ended there, before
    the open-run test that asks, so the operator is never asked to end a run's protection for a switch the copy stops
    (_bc_switch_ignored): the plain stop, or, where another run of the session is open on HEAD's branch (_others_open,
    a read that ends nothing), the mid-run form, naming nothing. Otherwise others_open, specs-repo-git §3.5's open-run
    test over every record of the session but the run's own, whichever started first: the moving question (kind
    moving, <the move> bc.switch.move, its answer call this call with cumulative --ended) returned where a run it finds
    is named by none of the call's --ended stamps, nothing moved or written; where every one is, their protection ended
    there, the call's first write, after which it exits 2 only where a signal ends it (_bc_switch, which stops an
    answer call on that copy in the plain form, the protection its answer named ended first)."""
    lazy = os.environ.get("GIT_NO_LAZY_FETCH")
    with _no_lazy_fetch():
        ctx = _bc_ctx(host, root, command, folders, started, prefix, False, misrooted_notice, ended)
        if ctx is None:
            return _bc_out()
        if ctx.read_only or _misrooted_of(ctx) is not None:
            return _bc_result(ctx, _bc_behind(ctx))
        if _bc_root(ctx.folders[0] if ctx.folders else None) is None:
            raise host.not_run("usage: --switch needs a first --folder= under SPECS_PATH/specifications/, for which "
                               "§6.2 asks (workflows-core:phase-handoff §6.2)")
        lines = ctx.lines
        if ctx.head == branch:
            return _bc_result(ctx, _bc_behind(ctx), [lines.fill("bc.already", {"<branch>": branch})])
        sb = ctx.sb
        mine, theirs = "refs/heads/" + branch, "refs/remotes/origin/" + branch
        ctx.theirs = sb.rev(root, theirs)  # the one commit of origin's this call reads, and merges
        target = mine if sb.rev(root, mine) else theirs if ctx.theirs else None
        brings = _bc_diff(ctx, "HEAD", target) if target else []
        ctx.lags = target == mine and ctx.remote == "origin" and _bc_lags(ctx, mine)
        if ctx.lags == "apart":  # a stop only where origin says that it has the branch, whose push it then refuses
            said = 1 if (ctx.rec or {}).get("offline") else sb.git_bounded(
                root, LS_REMOTE_CAP, "ls-remote", "--exit-code", "--heads", "origin", "refs/heads/" + branch).returncode
            ctx.lags = {0: "apart", 2: None}.get(said, "parted")
        if ctx.lags == "behind":
            brings = list(dict.fromkeys(brings + _bc_diff(ctx, mine, ctx.theirs)))
        words = _bc_warn(ctx, brings, [target] * bool(target) + [ctx.theirs] * (ctx.lags == "behind"))
        _mode(ctx)
        if words and not ctx.ended:  # D15's copy stops the switch before any move: a call with no answer asks nothing
            return _bc_switch_ignored(ctx, branch, words, _others_open(ctx))
        move = {"command": command, "the move": lines.fill("bc.switch.move", {"<branch>": branch}),
                "call": lambda stamps: _bc_call(ctx, stamps, branch), "timeout_ms": GATE_TIMEOUT_MS}
        ask = others_open(host, ctx.top, host.state.session_id(), started, ctx.ended, move)[0]
        if ask is not None:
            return _bc_out(ask=ask)
        return _bc_switch(ctx, branch, target, words, lazy)


def _bc_lags(ctx, mine):
    """How the branch <mine> stands to origin's copy of it as this call read it (ctx.theirs): "behind" where a
    fast-forward brings it up to that commit, "apart" where each holds commits the other lacks, or git cannot tell; None
    where <mine> holds every one of its commits, or this clone has no ref of it."""
    if not ctx.theirs:
        return None
    lacks, behind = (ctx.sb.git(ctx.root, "merge-base", "--is-ancestor", a, b, check=False).returncode
                     for a, b in ((ctx.theirs, mine), (mine, ctx.theirs)))
    return None if lacks == 0 else "behind" if behind == 0 else "apart"


def _bc_switch_ignored(ctx, branch, words, runs):
    """§6.2's *Switch*, its stop on a copy an ignore rule hides at a path the switch writes (D15's read: <words>,
    _bc_warn's), nothing moved: bc.switch.ignored, each copy's _keep_out words, ".", then the re-run clause,
    the copies' commands in remedy -- or, where <runs> (_others_open's (path, record) for each other run of the session
    open on HEAD's branch, oldest first) holds any, the mid-run form, naming nothing, since the move
    would take a file out of the checkout those runs work in: the same opening, then bc.midrun.switch for each run, <branch> HEAD's, and the
    re-run clause, remedy empty."""
    lines = ctx.lines
    rerun = _render(ctx, "rom.stop.rerun")
    opening = lines.fill("bc.switch.ignored", {"<branch>": branch})
    if runs:
        text = opening + " " + " ".join(lines.fill("bc.midrun.switch", {
            "<command>": rec.get("command"), "<branch>": ctx.head,
            "<keys>": " and ".join(k for k in rec.get("keys") or [] if k) or None}) for _, rec in runs) + " " + rerun
    else:
        text = lines.joined(opening + " ", words, ". ", rerun)
    return _bc_out(stopped=True, finding=text, remedy=lines.parted(text)[1], rerun=rerun,
                   print=list(ctx.notes) + [lines.fill("bc.stop", {"<the stop>": lines.AsIs(text)})])


def _bc_switch(ctx, branch, target, words, lazy):
    """The --switch call past its first write: where D15's read found a copy (<words>) -- on an answer call,
    the protection its --ended named ended first -- the plain stop naming its move out, nothing moved
    (_bc_switch_ignored); else the switch -- switch <branch>, or switch --no-track -c <branch> refs/remotes/origin/<branch> where
    only origin's ref exists -- with GIT_NO_LAZY_FETCH as the call found it (<lazy>), uncapped, as row C's repair's
    switch, then, where the branch here is behind origin's (ctx.lags), a fast-forward merge of the commit D15's read was
    made on (ctx.theirs), capped (PULL_CAP), since the question was asked of origin's copy: nothing is fetched again, so
    nothing is written that was not read, and a file ignored since is refused, not written over; in session-branch mode inside lift and put-back (_session_of, bc.session-not-run). A second unpreserved
    skipping it: bc.switch.skipped. git's refusal: bc.refused, the clause naming what to commit or remove where git
    named files it would overwrite (a stderr line opening with a tab), each copy holding <default-ref>'s bytes that the
    target holds named after it (_default_copies), its rm in remedy. Where it went through from another branch:
    bc.switched; the branch recorded in the run's record's gate_switched (_mark), which require-on-main's row B reads
    as the run's own -- where the disk refuses that record, bc.record.refused after bc.switched; then bc.brought where
    that merge went through, or, where origin's copy still holds what the one here lacks, the stop bc.apart (_bc_apart),
    since the handoff's push would be refused, and bc.parted alone where origin did not say that it has the branch; then §6.1 on the new HEAD; a read of it that raises stops with bc.unread, never exit 2."""
    host, lines, sb, root = ctx.host, ctx.lines, ctx.sb, ctx.root
    v = {"<branch>": branch}
    rerun = _render(ctx, "rom.stop.rerun")

    def stopped(text):
        return _bc_out(stopped=True, finding=text, remedy=lines.parted(text)[1],
                       print=list(ctx.notes) + [lines.fill("bc.stop", {"<the stop>": lines.AsIs(text)})])

    if words:
        return _bc_switch_ignored(ctx, branch, words, [])

    def move():
        with _no_lazy_fetch():
            before = host.head_branch(root)
        args = (["switch", "--no-track", "-c", branch, target]
                if target == "refs/remotes/origin/" + branch else ["switch", branch])
        r = sb.git(root, *args, check=False)
        return before, r, r.returncode == 0 and ctx.lags == "behind" and _bc_merge(ctx)

    ctx.lazy, ctx.switches = lazy, True
    with _as_called(ctx):
        sess = _session_of(ctx, "bc.session-not-run")
        moved, got = (True, move()) if sess is None else sess.wrap(move)
    if not moved:
        return stopped(lines.fill("bc.switch.skipped", dict(v, **{
            "<the lift's line>": got, lines.placeholder("bc.switch.skipped", "<the switch"): 0})))
    before, r, merged = got
    if r.returncode != 0:
        named = any(x.startswith("\t") for x in r.stderr.decode("utf-8", "replace").splitlines())
        copies = _default_copies(ctx, target) if target else []
        text = lines.fill("bc.refused", dict(v, **{"<git's first line>": host.first_line(r, error=True),
                                                   lines.placeholder("bc.refused", "<: clear"): 0 if named else 1}))
        return stopped(lines.joined(text, *_ha_copy_clauses(ctx, copies), stop=True))
    root_ = _bc_root(ctx.folders[0])
    lead = list(ctx.notes)
    switched = None
    if before != branch:
        lead.append(lines.fill("bc.switched", dict(v, **{"<root>": lines.Shown(lines.shown_path(root_))})))
        switched = branch
        why = _mark(ctx, gate_switched=branch)  # row B's provenance: the script moved the run here (§6.2, §3.3)
        if why is not None:
            lead.append(lines.fill("bc.record.refused", dict(v, **{"<the reason>": why})))
    if merged and merged.returncode == 0:
        lead += _bc_brought(ctx, branch)
    elif ctx.lags == "parted":
        lead.append(lines.fill("bc.parted", dict(v, **{lines.placeholder("bc.parted", "<your <branch>"): 0})))
    elif ctx.lags:
        ctx.values["<branch>"] = branch
        with _no_lazy_fetch():
            return _bc_apart(ctx, merged, lead, switched)
    return _bc_moved(ctx, lead, switched)


def _bc_in_way(ctx, paths, lift):
    """What stands at <paths>, those a merge writes, that git refuses to write over, or that a person's own pull would
    without a word: the words for each copy an ignore rule hides (_bc_warn), and every such path, those
    first, then each other file that stands uncommitted -- less, where a lift takes them back first (<lift>), the session
    files."""
    words = _bc_warn(ctx, paths, [ctx.theirs])
    hidden = in_the_way(ctx.host, ctx.root, paths, [ctx.theirs]) if words else {}
    mine = set(_changed(ctx.host, ctx.root, "HEAD", [], relative=True)[0]) | _names(
        ctx.host, ctx.root, "ls-files", "--others", "--exclude-standard", "-z")
    return words, list(hidden) + [
        p for p in paths if p in mine and p not in hidden and not (lift and ctx.sb.classify(p) and not ctx.sb.linked(ctx.root, p))]


def _bc_apart(ctx, merged, lead, switched, runs=(), way=()):
    """§6.2's stop on a branch HEAD now stands on whose copy at origin holds commits the one here lacks: bc.apart, its
    opening the switch's or the run's own branch's; where <runs>, the runs open there, holds any, bc.apart.midrun, by
    <way> where files stand in the merge's way, and bc.midrun.merge for each run, with nothing to run, as §6.1's stop has
    it; else its
    reason bc.apart.each where each holds commits the other lacks, read again where a merge was made (<merged>), since
    another session can have committed meanwhile, else bc.apart.capped or git's line and the files it names; the lift
    first in session-branch mode; then what has to go out of that merge's way first: the move of each ignored file the
    pull it names would write over (_bc_warn), since a person's own does that without a word, and bc.apart.dirty for the
    other files that stand uncommitted at a path it writes, bc.apart.unread where these cannot be read, or, where git
    stopped for another reason, bc.apart.cause; then the re-run clause, printed under <lead>. Made after the switch, so
    no read it makes ends the call."""
    lines, host = ctx.lines, ctx.host
    opening = {lines.placeholder("bc.apart", "<switched to"): 0 if ctx.switches else 1}
    if runs:
        rerun = _render(ctx, "rom.stop.rerun")
        text = " ".join([_render(ctx, "bc.apart.midrun", {
            lines.placeholder("bc.apart.midrun", "<it and origin's"): 1 if way else 0,
            "<path list>": lines.shown_list(way) if way else None})] + [lines.fill("bc.midrun.merge", {
            "<command>": rec.get("command"), "<branch>": ctx.head,
            "<keys>": " and ".join(k for k in rec.get("keys") or [] if k) or None}) for _, rec in runs] + [rerun])
        return _bc_out(stopped=True, finding=text, rerun=rerun,
                       print=lead + [lines.fill("bc.stop", {"<the stop>": lines.AsIs(text)})])
    each, words, lift = not merged, "", _lift(ctx)
    try:
        each = each or merged.returncode != 124 and _bc_lags(ctx, "HEAD") == "apart"
        paths = _bc_diff(ctx, "HEAD", ctx.theirs)
        words, found = _bc_in_way(ctx, paths, lift)
        hidden = in_the_way(host, ctx.root, paths, [ctx.theirs]) if words else {}
        dirty = [p for p in found if p not in hidden]
        if dirty:
            words = lines.joined(words, _render(ctx, "bc.apart.dirty", {"<path list>": lines.shown_list(dirty)}), sep="; ")
        elif not words and not each and merged.returncode != 124:
            words = _render(ctx, "bc.apart.cause")
    except (host.not_run, _Unread) as e:
        if host.signal_of(e) is not None:
            raise
        words = _render(ctx, "bc.apart.unread")
    why = (_render(ctx, "bc.apart.each") if each else _render(ctx, "bc.apart.capped") if merged.returncode == 124
           else _refused_over(ctx, merged))
    merge = _render(ctx, "rom.stop.d.pull")
    rerun = _render(ctx, "rom.stop.rerun")
    text = lines.joined(_render(ctx, "bc.apart", dict(opening, **{
        "<the reason>": why, "<the merge>": lines.AsIs(merge), "<the lift>": lines.AsIs(lift.text) if lift else None,
        "<the copies>": lines.AsIs(words) if words else None})), " ", rerun)
    return _bc_out(stopped=True, finding=text, rerun=rerun, switched=switched, remedy=lines.parted(text)[1],
                   print=lead + [lines.fill("bc.stop", {"<the stop>": lines.AsIs(text)})])


# --- workflows-core:addressing §3's *A not-found stop looks on the refs first*: locate -------------------------------

def _loc_bytes(name):
    return name.encode("utf-8", "surrogateescape")


def _loc_entries(ctx, obj):
    """The entries of the tree the object name <obj> names, as git ls-tree -z prints them: [(mode, type, name)];
    _Unread, git's first line, where it cannot be read -- in a partial clone, a tree the clone lacks."""
    r = ctx.sb.git(ctx.root, "ls-tree", "-z", obj, check=False)
    if r.returncode != 0:
        raise _Unread(ctx.host.first_line(r, error=True))
    out = []
    for rec in ctx.sb.nul_list(r):
        meta, _, name = rec.partition("\t")
        mode, kind = (meta.split(" ") + ["", ""])[:2]
        out.append((mode, kind, name))
    return out


def _loc_carrier(ctx, commit, folder):
    """addressing §4's carrier of <folder>, relative to SPECS_PATH, on the commit <commit>, read as the resolution
    program reads one: the first of its top-level regular files named in §2's class (host.in_class), in byte-wise order
    of name, then brd/brd-inventory.md, whose frontmatter holds a kind: of brd, prd or epic and a key: §1's grammar
    holds (host.key_re) -- (kind, key, the file's name), or None. The files are listed off the commit's tree and each read with git
    cat-file -p '<commit>:./<folder>/<file>'; a listing or a file listed that cannot be read is _Unread, never a folder
    with no carrier, since that file may be the carrier."""
    host = ctx.host
    entries = _loc_entries(ctx, "%s:./%s" % (commit, folder))
    files = sorted((n for m, t, n in entries if t == "blob" and m != "120000" and host.in_class(n)), key=_loc_bytes)
    if any(t == "tree" and n == "brd" for m, t, n in entries):
        inner = _loc_entries(ctx, "%s:./%s/brd" % (commit, folder))
        if any(t == "blob" and m != "120000" and n == "brd-inventory.md" for m, t, n in inner):
            files.append("brd/brd-inventory.md")
    for name in files:
        r = ctx.sb.git(ctx.root, "cat-file", "-p", "%s:./%s/%s" % (commit, folder, name), check=False)
        if r.returncode != 0:
            raise _Unread(host.first_line(r, error=True))
        f = host.carrier_fields(r.stdout)
        if f.get("kind") in ("brd", "prd", "epic") and host.key_re.fullmatch(f.get("key", "")):
            return f["kind"], f["key"], name
    return None


def _loc_find(ctx, commit):
    """addressing §3.3's filter, address.py's survivors (host.survivors), on the tree of the commit <commit> in place
    of the working tree: the folder, relative to SPECS_PATH, that survives -- the first in the listing's order where
    several do -- or None. Its directories are those git ls-tree -r -d lists under specifications/ (a :(literal)
    pathspec), at most three levels below it, passing over §2's reserved names (host.reserved) and hidden ones with
    everything under them, in address.py's order. A folder the filter calls doubtful, ACME-7-01-child for ACME-7, is left
    out wherever another survives, on this commit or on another (_locate). So
    the key is compared as a member of the set of keys the carriers assert, never matched against a name. _Unread where the listing or a candidate's carrier cannot be read. Where the call was given a path
    in place of a key (ctx.path), that path as the commit's tree spells it, where it holds a file there; a symbolic link is none,
    and that spelling is kept in ctx.links under its commit.
    The folder comes with the entry its key stands on, (folder, entry, sure): its carrier -- itself
    where it has none -- or the path; sure is False for that doubtful name alone."""
    sb, key, kind = ctx.sb, ctx.key, ctx.kind
    if ctx.path is not None:
        r = sb.git(ctx.root, "ls-tree", "-z", commit, "--", _spec(ctx.path), check=False)
        if r.returncode != 0:
            raise _Unread(ctx.host.first_line(r, error=True))
        entry, _, at = (sb.nul_list(r) or [""])[0].partition("\t")
        entry = entry.split(" ")
        if entry[0] == "120000":  # no file to merge, to pull or to bring back
            ctx.links[commit] = at
        return (at, at, True) if entry[1:2] == ["blob"] and entry[0] != "120000" else None
    r = sb.git(ctx.root, "ls-tree", "-r", "-d", "-z", "--name-only", commit, "--", ":(literal)./specifications/",
               check=False)
    if r.returncode != 0:
        raise _Unread(ctx.host.first_line(r, error=True))
    walk = []
    for rel in sb.nul_list(r):
        comps = rel.split("/")
        if comps[0] != "specifications" or not 2 <= len(comps) <= 4:
            continue
        if any(ctx.host.reserved(c) or c.startswith(".") for c in comps[1:]):
            continue
        walk.append((rel, comps[-1], len(comps) - 1))
    walk.sort(key=lambda w: [_loc_bytes(c) for c in w[0].split("/")])
    kept, doubtful, _ = ctx.host.survivors(walk, key, kind, lambda rel: _loc_carrier(ctx, commit, rel))
    for rel, c in kept[:1] or doubtful[:1]:
        return (rel, rel if c is None else "%s/%s" % (rel, c[2]), bool(kept))
    return None


def _loc_rank(ctx, name, where):
    """What puts one branch before another whatever their dates: one origin still has before one it has no longer, and
    the PRD's own before any other (_own_prd)."""
    return (where == "gone", not _own_prd(ctx.path, name))


def _loc_refs(ctx):
    """The branches locate reads after HEAD, the local <default> and <default-ref>, every one but <default> (_branches),
    as origin holds them where it was asked: [(shown, commit, name, where, full)], by _loc_rank, then newest commit
    first, one of origin's before a local one of the same date, then by name. <shown> is
    origin/<name> where origin's ref names it, <name> for a local one. _Unread where git cannot list them."""
    sb = ctx.sb
    got = _branches(ctx.host, ctx.root, ctx.default, ctx.asked)
    r = sb.git(ctx.root, "rev-list", "--no-walk=unsorted", "--timestamp", "--stdin", check=False,
               data="".join(b[1] + "\n" for b in got).encode()) if got else None
    if r is not None and r.returncode != 0:
        raise _Unread(ctx.host.first_line(r, error=True))
    when = {oid: int(t) for t, oid in (x.split(" ") for x in sb.text(r).split("\n") if x)} if got else {}
    out = []
    for name, oid, where, full in got:
        local = full is not None and full.startswith("refs/heads/")
        out.append(((_loc_rank(ctx, name, where), -when.get(oid, 0), local, _loc_bytes(name)),
                    (name if local else "origin/" + name, oid, name, where, full)))
    return [b for _, b in sorted(out, key=lambda x: x[0])]


def _loc_runs(ctx):
    """The runs of this session open on HEAD's branch (_others_open, a read), none with no session id."""
    try:
        return _others_open(ctx)
    except ctx.host.state.NoSession:
        return []


def _loc_ancestor(ctx, a, b):
    """Whether commit <a> is an ancestor of <b> (merge-base --is-ancestor): True on 0, False on 1, _Unread else."""
    r = ctx.sb.git(ctx.root, "merge-base", "--is-ancestor", a, b, check=False)
    if r.returncode not in (0, 1):
        raise _Unread(ctx.host.first_line(r, error=True))
    return r.returncode == 0


def _loc_move(ctx, here, shown):
    """The print of a where: default line (addressing §3's *Its lines* and *A line by the run's state*). <here>: the
    local <default> holds the folder -- loc.default.here; else <default-ref> does, and the line is chosen by how the
    local <default> stands to it (_loc_ancestor, each way): behind it, or no local <default>, loc.default with HEAD on
    <default> and loc.default.switch with it off; ahead of it, loc.default.removed, which names no command but a change
    to that <default>; neither, loc.default.merge. Where another run of the session is open on HEAD's branch, every one
    of these lines is held as phase-handoff §4.4 holds a move -- the removal's, its first sentence
    loc.default.removed.found, and the line where the ancestry read fails among them, those reads made before the
    open-run test: its first sentence and one mid-run line per run, naming nothing to run. Else a line that names a
    move takes loc.misrooted in place of its second sentence under misrooted; else,
    above it, the read-only line on a read-only mount, an ignored copy's line (rom.ignored) for each copy an ignore rule
    hides at a path the switch or the pull writes -- the paths git diff --name-only gives between HEAD and each ref it
    moves onto, every path of that ref where HEAD names no commit -- or loc.ignored.unread where those reads fail, and,
    in session-branch mode, loc.lift, and, where it names a switch and a worktree other than this checkout holds
    <default> (_switch), the line naming that worktree (_held_lines) last. Where the ancestry read fails, the first
    sentence and loc.move.unread. No read here raises past it: the call has fetched."""
    lines, sb, root, host = ctx.lines, ctx.sb, ctx.root, ctx.host
    v = {"<folder>": shown}
    found = "loc.default.here.found" if here else "loc.default.found"
    local = "refs/heads/" + ctx.default
    has_local = sb.rev(root, local) is not None
    on = ctx.head is not None and ctx.head == ctx.default
    tid, behind, ahead, unread = "loc.default.here", False, False, None
    if not here:
        try:
            behind = not has_local or _loc_ancestor(ctx, local, ctx.ref)
            ahead = has_local and not behind and _loc_ancestor(ctx, ctx.ref, local)
        except _Unread as e:
            unread = str(e)
    runs = _loc_runs(ctx)
    if runs:  # each line here moves or changes the checkout's <default>: held, the removal's and unread's too
        first = "loc.default.removed.found" if ahead else found
        return [" ".join([_render(ctx, first, v)] + [_say(ctx, "rom.midrun", {
            "<command>": rec.get("command"), "<branch>": ctx.head,
            "<keys>": " and ".join(k for k in rec.get("keys") or [] if k) or None}).text for _, rec in runs])]
    if unread is not None:
        return [_render(ctx, found, v) + " " + _render(ctx, "loc.move.unread", {"<git's first line>": unread})]
    if ahead:
        return [_render(ctx, "loc.default.removed", v)]
    if not here:
        tid = ("loc.default" if on else "loc.default.switch") if behind else "loc.default.merge"
    if ctx.misrooted is not None:
        return [_render(ctx, found, v) + " " + lines.PH_T["loc.misrooted"]]
    sw, held = (None, None) if on else _switch(ctx)
    text = _render(ctx, tid, dict(v, **{"<the switch>": lines.AsIs(sw.text) if sw else None}))
    targets = [local] if here else [ctx.ref] + ([local] if has_local and not on else [])
    lead = [lines.PH_T["rom.stop.read-only"]] if ctx.read_only else []
    try:
        head = sb.rev(root, "HEAD")
        paths = []
        for t in targets:
            args = (["diff", "--name-only", "-z", "--no-renames", "--relative", "HEAD", t] if head
                    else ["ls-tree", "-r", "-z", "--name-only", t])
            r = sb.git(root, *args, check=False)
            if r.returncode != 0:
                raise _Unread(host.first_line(r, error=True))
            paths += sb.nul_list(r)
        paths = list(dict.fromkeys(paths))
        hidden = in_the_way(host, root, paths, targets)
        asked = ctx.path and sb.as_git(root, [ctx.path])[0]
        warn = [_render(ctx, "rom.ignored", {"<rule>": lines.Shown(lines.shown_path(hidden[p])), "<path>": p})
                if p == asked else _keep_out(ctx, p, hidden[p]).text for p in hidden]
    except (_Unread, host.not_run, OSError) as e:
        first = next((x.strip() for x in host.redact_text(str(e)).splitlines() if x.strip()), type(e).__name__)
        warn = [_render(ctx, "loc.ignored.unread", {"<git's first line>": first})]
    lift = None if ctx.read_only else _lift(ctx)
    lifted = [_render(ctx, "loc.lift", {"<the lift>": lines.AsIs(lift.text)})] if lift else []
    named = [line.text for line in _held_lines(ctx, held)]  # the line naming a worktree that holds <default>
    return lead + warn + lifted + named + [text]


def _loc_branch_line(ctx, tid, values, far=False, untold=False):
    """loc.branch, loc.branch.mount or one of loc.branch.gone's: its two brackets that hold no placeholder kept where
    origin did not say what the branch holds now (<far>) and where a shallow clone cannot tell whether <default> has
    removed the folder since the branch was cut (<untold>), else dropped, before the rest is rendered."""
    t = ctx.lines.PH_T[tid].replace('"$SPECS_PATH"', '"<SPECS_PATH>"')
    for seg, keep in ((_LOC_FAR, far), (_LOC_SHALLOW, untold)):
        t = t.replace(seg, seg[1:-1] if keep else "")
    return ctx.lines.fill(t, dict({"<default>": ctx.default, "<SPECS_PATH>": WRITABLE if ctx.read_only else ctx.root},
                                  **values))


_LOC_FAR = "[ (as far as this clone knows)]"
_LOC_SHALLOW = "[ — this clone is shallow, so whether <default> has removed it since that branch was cut cannot be told]"


def _loc_gone(ctx, shown, name, entry, untold):
    """The line for a folder on a branch origin has no longer, <entry> what it is read by there: the push that brings it
    back, then the commands that delete this clone's copies, or the look at what the local one holds beside the other;
    or, where no push is named (_gone), the look and what to do first -- and in words alone where its name is outside
    the safe class, which no command may hold."""
    lines = ctx.lines
    v = {"<folder>": shown, "<branch>": lines.Shown(lines.shown_path(name))}
    if not ctx.host.safe_branch(name):
        return _loc_branch_line(ctx, "loc.branch.gone.unnamed", v, untold=untold)
    g = _gone(ctx, name, entry)
    look = lines.AsIs(_cmd(ctx, "rom.stop.e.gone.look", {"<branch>": name}).text)
    if g.ref is None:
        return _loc_branch_line(ctx, "loc.branch.gone.apart", dict(v, **{"<the look>": look}), untold=untold)
    v.update({"<the push>": lines.AsIs(_cmd(ctx, "rom.stop.e.gone.push", {"<ref>": g.ref, "<branch>": name}).text),
              "<the delete>": [x.text for x in g.drops] or None,
              "<the look>": look if g.ahead else None})
    return _loc_branch_line(ctx, "loc.branch.gone", v, untold=untold)


def _loc_what(ctx):
    """What locate looks for, as its lines say it: a folder for the key, of the kind given, or the path."""
    lines = ctx.lines
    if ctx.path is not None:
        return lines.Shown(lines.shown_path(ctx.path))
    return lines.AsIs("a folder for %s%s" % (ctx.key, " of kind %s" % ctx.kind if ctx.kind else ""))


def _loc_none(ctx, out, unread):
    """The print of a where: none line: loc.unread where a ref was unread (<unread>, [(shown, git's first line)]), else
    loc.unfetched where origin named a branch this clone could not fetch (each in unread too, as origin/<name>), else
    loc.none where origin was asked, loc.none.unasked where it was not or did not answer, or loc.none.no-origin with no
    origin; under misrooted a line that names a command keeps its first
    sentence and takes loc.misrooted in place of the rest; on a read-only mount, one that names a command stands under
    the read-only line. A call for a run that creates what it does not find (ctx.create) prints nothing where nothing is
    left to say: every branch read, or no origin to ask."""
    lines = ctx.lines
    unfetched = list(ctx.asked.unfetched) if ctx.asked else []
    v = {"<what>": _loc_what(ctx), "<script dir>": os.path.dirname(ctx.host.session_branch_script)}
    out["unread"] = [s for s, _ in unread] + ["origin/" + n for n in unfetched]
    if unread:
        v.update({"<ref list>": lines.Shown(", ".join(lines.shown_path(s) for s, _ in unread)),
                  "<git's first line>": unread[0][1]})
        tid = "loc.unread"
    elif unfetched:
        v.update({"<n>": len(unfetched), "<branch>": lines.Shown(lines.shown_path(unfetched[0]))})
        tid = "loc.unfetched"
    elif ctx.remote != "origin":
        tid = "loc.none.no-origin"
    else:
        tid = "loc.none" if ctx.asked else "loc.none.unasked"
    if ctx.create and tid in ("loc.none", "loc.none.no-origin"):
        return out
    if tid in ("loc.none.unasked", "loc.unread") and ctx.misrooted is not None:
        goes_on = ctx.create and tid == "loc.none.unasked"  # nothing was found, so the run that creates it does
        out["print"] = [_render(ctx, tid + ".found", v) + " " + lines.PH_T["loc.misrooted" + ".create" * goes_on]]
    else:
        lead = ctx.read_only and tid in ("loc.none.unasked", "loc.unread")
        out["print"] = ([lines.PH_T["rom.stop.read-only"]] if lead else []) + [_render(ctx, tid, v)]
    return out


def _loc_here(host, root, key, out):
    """<out>, a look that found no folder for <key> on any ref and could read them all, with each folder of this checkout that
    may be <key>'s though no key finds it (address.py's lost): where here, folder the first, its line behind what <out>
    prints: loc.here.keyless, its bracket where the name fails too, loc.here.name, loc.here.key or loc.here.unread. A run that made <key>'s folder would else put a second one beside it."""
    lines = host.lines
    found = host.lost(root, key)
    for _, said, own, fits in found:
        tid = "loc.here." + ("unread" if own is False else "keyless" if own is None else "name" if own == key else "key")
        out["print"].append(lines.fill(tid, {"<folder>": lines.Shown(said), "<KEY>": key, "<key>": own or None,
                                             "<slug>": None if fits else "<slug>"}))  # the slug is the person's to put in
    if found:
        out.update(where="here", folder=next((rel for rel, *_ in found if rel), None))
    return out


def _loc_linked(lines, out, path, link, ref=None):
    """locate's answer for a <path> a symbolic link, <link>, stands on in this checkout, or, given <ref>, is the entry of there."""
    shown = {k: lines.Shown(lines.shown_path(v)) for k, v in (("<folder>", path), ("<link>", link), ("<ref>", ref or ""))}
    return dict(out, where="link", folder=path, print=[lines.fill("loc.link", dict(shown, **{
        lines.placeholder("loc.link", "<in this checkout"): 0 if ref is None else 1}))])


def _locate(ctx, out):
    """The refs in their order, the first whose tree holds the folder deciding (_loc_find): HEAD's commit (loc.head);
    the local <default>, where origin exists and HEAD is not on it (loc.default.here); <default-ref> (_loc_move --
    loc.default.here where there is no origin, <default-ref> then being the local <default>); then every other branch
    (_loc_refs, read only once those three hold nothing; loc.branch, loc.branch.mount on a read-only mount,
    or _loc_gone for one origin has no longer), save one
    that only inherited what is looked for (_inherited), which is passed over, as a local <default> behind
    <default-ref> is where <default-ref> removed it. A ref read once per commit. A ref that cannot be
    read is unread: HEAD, the local <default> or <default-ref> ends the search there, since a later ref's line would
    assert what it could not read; any other is passed over, and a listing of the others that fails is unread as
    "the other branches". Where a second branch of the same rank holds the file a path names, the line names that one too
    (loc.branch.also): which to merge first is not the date's to say. A folder with no carrier whose name may be a longer
    key's (_loc_find) is named only where no ref holds another. Where none holds it: _loc_none -- or, where every ref
    was read and one holds a symbolic link at the path a call names, that link, by the first such ref (loc.link)."""
    sb, root, lines = ctx.sb, ctx.root, ctx.lines
    seen, unread, untold, others, doubted = {}, [], [], [], []
    steps = [("HEAD", sb.rev(root, "HEAD"), "head", None)]
    if ctx.remote == "origin":
        if ctx.head != ctx.default:
            steps.append((ctx.default, sb.rev(root, "refs/heads/" + ctx.default), "here", None))
        steps.append((ctx.ref, sb.rev(root, ctx.ref), "default", None))
    else:
        steps.append((ctx.ref, sb.rev(root, ctx.ref), "here", None))

    def search(steps):
        for shown, commit, kind, name in steps:
            if commit is None:
                continue
            if commit not in seen:
                try:
                    seen[commit] = (_loc_find(ctx, commit), None)
                except _Unread as e:
                    seen[commit] = (None, str(e))
            held, failed = seen[commit]
            if failed is not None:
                unread.append((shown, failed))
                if kind != "branch":
                    return None, True
                continue
            only = held is not None and kind in ("here", "branch") and only_inherited(commit, held[1])
            if held is not None and not only:
                hit = (kind, held[0], name and (*name, only is None, held[1]))
                if not held[2]:
                    doubted.append(hit)  # a folder that may be a longer key's: named only where nothing else is
                    continue
                if kind != "branch" or only is not None:
                    return hit, False
                untold.append(hit)  # named only where no branch known to hold it by its own work is found
        return (untold[0] if untold else None), False

    def only_inherited(commit, entry):
        """_inherited, for a branch <default-ref> does not hold the folder beside: where it holds it too, or cannot be
        read, the branch's line stands. Read of the carrier, <entry>, and not of the folder: a branch that added files to
        a folder <default> removed, a session branch say, brings no folder back for the key when it is merged."""
        tip = sb.rev(root, ctx.ref)
        if tip is None or tip == commit:
            return False
        if tip not in seen:
            try:
                seen[tip] = (_loc_find(ctx, tip), None)
            except _Unread as e:
                seen[tip] = (None, str(e))
        return _inherited(ctx.host, root, ctx.ref, commit, entry) if seen[tip] == (None, None) else False

    hit, blocked = search(steps)
    if hit is None and not blocked:
        try:
            others = _loc_refs(ctx)
        except _Unread as e:
            unread.append(("the other branches", str(e)))
        else:
            hit, blocked = search([(shown, oid, "branch", (name, where, full)) for shown, oid, name, where, full in others])
    if hit is None and doubted and not blocked:
        hit = doubted[0]
    if hit is None and not unread:
        for shown, commit in [s[:2] for s in steps] + [b[:2] for b in others]:
            if commit in ctx.links and (commit == sb.rev(root, ctx.ref) or shown == "HEAD"
                                        or not _inherited(ctx.host, root, ctx.ref, commit, ctx.links[commit])):
                return _loc_linked(lines, out, ctx.path, ctx.path, shown)
    if hit is None:
        return _loc_none(ctx, out, unread)
    kind, folder, name = hit
    sh = lines.Shown(lines.shown_path(folder))
    out["folder"] = folder
    if kind == "head":
        out.update(where="head", branch=ctx.head, print=[lines.fill("loc.head", {"<folder>": sh})])
    elif kind == "branch" and name[1] == "gone":
        out.update(where="branch", branch=name[0], print=[_loc_gone(ctx, sh, name[0], name[4], name[3])])
    elif kind == "branch":
        name, at, _, late, _ = name
        n = _pr(ctx.host, root, name)[0] if ctx.remote == "origin" else None
        # on a mount the merge alone changes nothing the next run reads, so the move that run cannot make is named
        mount = ctx.read_only and ctx.remote == "origin" and ctx.misrooted is None
        sw, held = _switch(ctx) if mount else (None, None)
        mount = mount and sw is not None
        rest = others[[b[2] for b in others].index(name) + 1:] if ctx.path is not None else []
        also = search([(shown, oid, "branch", (other, where, full)) for shown, oid, other, where, full in rest
                       if other != name and _loc_rank(ctx, other, where) == _loc_rank(ctx, name, at)])[0]
        also = also if also and also[2][0] != name else None  # a search that finds none gives the first untold again
        out.update(where="branch", branch=name, pr=n, print=[lines.PH_T["rom.stop.read-only"]] * mount + [
            line.text for line in (_held_lines(ctx, held) if mount else [])] + [lines.joined(_loc_branch_line(
                ctx, "loc.branch.mount" if mount else "loc.branch", {
                    "<folder>": sh, "<branch>": lines.Shown(lines.shown_path(name)), "<n>": n,
                    "<the switch>": lines.AsIs(sw.text) if mount else None}, not ctx.asked or at == "stale", late),
                " " + _render(ctx, "loc.branch.also", {
                    "<folder>": sh, "<branch>": lines.Shown(lines.shown_path(also[2][0]))}) if also else "")])
    else:
        out.update(where="default", print=_loc_move(ctx, kind == "here", sh))
    return out


def _asked_before(host, root, rec):
    """What the run's ask-origin was told, in _ask_origin's form, for a locate of the same run that creates what it does
    not find: heads, origin's branches as this clone's refs hold them, less those that call found gone. None, so that
    origin is asked, where the run made no such call or it had no answer, or where a branch origin named did not stand on
    a ref here at its commit (the record's origin_whole), as one outside the plugin's prefixes that nothing has fetched
    does not, nor any in a clone narrowed to one branch: locate reads every branch, and ask-origin brings the plugin's."""
    if not rec or not rec.get("origin_whole"):
        return None
    sb, gone = host.sb, set(rec.get("origin_gone") or ())
    r = sb.git(root, "for-each-ref", "--format=%(objectname) %(symref) %(refname)", "refs/remotes/origin", check=False)
    if r.returncode != 0:
        return None
    other, heads, at = _maps_other(sb, root), {}, "refs/remotes/origin/"
    for line in r.stdout.decode("utf-8", "surrogateescape").split("\n"):
        oid, _, rest = line.partition(" ")
        symbolic, _, ref = rest.partition(" ")
        if ref.startswith(at) and not symbolic and ref not in gone and not other(ref):
            heads[ref[len(at):]] = oid
    return types.SimpleNamespace(heads=heads, unfetched=[], kept=True, whole=True)


def locate(host, root, command, key, kind=None, fetch=True, started=None, misrooted_notice=None, path=None,
           create=False):
    """workflows-core:addressing §3's *A not-found stop looks on the refs first*, for the not-found stop of <command> on
    the key <key>, of the kind <kind> where the stop knows one: where the folder is, on the refs of the specs tree at
    <root> (SPECS_PATH as set, "" meaning unset), and the one line to print. In a tree that is no git repository it
    reads that tree alone (_loc_here), and with SPECS_PATH unset nothing. With <path>, a file relative to that root, it is that file it looks
    for, in place of a key's folder; <create> says that the run creates what is not found, and leaves a look that read
    everything and found nothing unprinted (_loc_none). A <path> a symbolic link stands on in this checkout is looked for
    nowhere, and origin is not asked (loc.link): what a commit holds there, restored, is that link again, and a run that
    creates what it does not find would write where the link points. Otherwise origin is asked first which branches it has, and
    what this clone lacks of them is fetched (_ask_origin) -- with <create>, what the run's own ask-origin was told stands,
    where this clone's refs hold all of it (_asked_before), and nothing is asked a second time -- not with <fetch> false, with no origin, on a read-only mount, or under misrooted from any
    source (_misrooted: the record <started> names, <misrooted_notice>, or that record's Environment: line) -- and that
    fetch is all it writes; then every read runs with GIT_NO_LAZY_FETCH=1 (_locate), and none ends the call: a read that
    fails is reported in what it prints (_locate's unread refs, _loc_move's lines), and a git failure no read names,
    past the fetch, is unread as "this clone's refs" -- so a call that has fetched never exits 2, save where a signal
    ends it. Where no ref holds a key's folder and each could be read, this checkout is looked over for one that may be it though
    no key finds it (_loc_here), also in a tree that is no git repository. The record <started> names, where it is given and a session id is set, is the run's own: read for its
    misrooted flag, its Environment: line and its session-branch mode, and left out of the open-run test; none is read
    without it -- nor where it names none, the call then reading as one given none, loc.started-none opening its print
    (addressing §3's *What it reads*). Returns {where, folder, branch, pr, fetched, unread, print}: where head, default,
    branch, link, here or none; folder the folder relative to SPECS_PATH; branch HEAD's on head, the branch's on branch; pr the pull
    request gh found open from it; fetched whether origin answered and this clone holds all its branches named; unread
    the refs it could not read, a branch it could not fetch among them; print
    the lines to print, in order."""
    out = {"where": "none", "folder": None, "branch": None, "pr": None, "fetched": False, "unread": [], "print": []}
    g = host.gate(root, notices=False)
    if g["state"] in ("unset", "not-a-repo"):
        return _loc_here(host, root, key, out) if g["state"] == "not-a-repo" and path is None else out
    link = host.sb.link_on(root, path) if path is not None else None
    if link is not None:
        return _loc_linked(host.lines, out, path, link)
    state = host.state
    try:
        session = state.session_id()
    except state.NoSession:
        session = None
    rec = state.find(session, command, started)[1] if session and started else None
    read_only = g["state"] == "read-only"
    notice = _misrooted(host, root, rec, misrooted_notice)
    want = bool(fetch) and not read_only and notice is None
    d = rec if rec and rec.get("default") else host.resolve_default(root, False)
    if d["default"] is None and want and not rec:  # origin is asked, as no start of the run has
        d = host.resolve_default(root, True)
    if d["default"] is None:
        raise host.not_run("no default branch is known here: origin/HEAD, main and master name none, and no other branch "
                           "stands in for it; this run's start, or the next one's, says what to do about it")
    asked = None
    if want and d["remote"] == "origin":
        asked = (_asked_before(host, root, rec) if create else None) or _ask_origin(host, root, d["default"])
    out["fetched"] = asked is not None and not asked.unfetched
    head = host.head_branch(root)
    ctx = types.SimpleNamespace(
        host=host, sb=host.sb, lines=host.lines, root=root, top=g["top"], read_only=read_only, command=command, links={},
        started=started, rec=rec, misrooted=notice, key=key, kind=kind, path=path, create=create, asked=asked, head=head,
        default=d["default"],
        ref=d["default_ref"], remote=d["remote"], notes=[],
        values={"<default>": d["default"], "<default-ref>": d["default_ref"], "<branch>": head, "<command>": command})
    with _no_lazy_fetch():
        try:
            out = _locate(ctx, out)
        except (host.not_run, OSError) as e:
            if host.signal_of(e) is not None:
                raise
            first = next((x.strip() for x in host.redact_text(str(e)).splitlines() if x.strip()), type(e).__name__)
            out.update(where="none", folder=None, branch=None, pr=None)
            out = _loc_none(ctx, out, [("this clone's refs", first)])
    if out["where"] == "none" and not out["unread"] and path is None:
        out = _loc_here(host, root, key, out)
    if session and started and rec is None:  # GATE-STARTED-NONE's class: read as with no record, and said
        _note_unrecorded(out, host.lines.fill("loc.started-none", {"<stamp>": started, "<command>": command}))
    return out


# --- phase-handoff §2.2's branch, read without a move, and §4.3's consent step: resolve_branch (read by handoff act and
# branch-check, never by the consent step), handoff_prepare and handoff_answer -----------------------------------------

HANDOFF_CLASSES = ("gated-stopping", "gated-fallback", "advisory", "unread")  # §4.3's four arrays, by --class
KEYLESS = ("harvest", "promote")  # §2.2's keyless form: kb/harvest-<YYYY-MM-DD> and kb/promote-<YYYY-MM-DD>
FETCH_CAP = 60  # seconds: §2.1's repeated fetch, capped as the preflight caps its own
SUFFIX_LIMIT = 10000  # §2.2 rule 4's walk: a name past this many suffixes is NotRun, never a loop without end


def ask_origin(host, root, command, prefixes, started=None, misrooted_notice=None):
    """workflows-core:addressing §3's *A scan for an open branch asks first*, for a run of <command> about to list this
    clone's refs for an open branch of one of <prefixes>, on the specs tree at <root> (SPECS_PATH as set, "" meaning
    unset): origin is asked which branches it has (_ask_marked, so what came of it stands for the run <started> names,
    and a later gate asks no more), and each branch of <prefixes> is written to its remote-tracking ref, whatever the
    clone's refspecs bring, so that the scan sees it. Returns {gone, print}: gone, the full refs the scan leaves out --
    the remote-tracking ref of a branch origin has no longer, and this clone's own branch of that name where that ref
    holds all of it -- [] where origin did not say. The run's record keeps the same of every prefix, and of none, as its
    origin_gone, null where origin did not say, and as its origin_whole whether this clone's refs hold every branch origin
    named (specs_git_state.py), which spares a locate --create of the run its own asking (_asked_before). print, loc.scan.unasked where it was not asked or did not answer,
    loc.scan.unfetched where it has a branch of <prefixes> this clone could not fetch. Nothing is asked, and nothing
    said, where the tree is no git repository or has no origin; nothing is asked on a read-only mount, under misrooted
    from any source, or where the run's start could not fetch. It needs no session id."""
    lines, state, out = host.lines, host.state, {"gone": [], "print": []}
    g = host.gate(root, notices=False)
    if g["state"] in ("unset", "not-a-repo"):
        return out
    try:
        session = state.session_id()
    except state.NoSession:
        session = None
    rec = state.find(session, command, started)[1] if session and started else None
    d = rec if rec and rec.get("default") else host.resolve_default(root, False)
    if d["remote"] != "origin":
        return out
    lazy = os.environ.get("GIT_NO_LAZY_FETCH")
    ctx = types.SimpleNamespace(host=host, root=root, default=d["default"], command=command, lazy=lazy,
                                started=started if rec else None)

    def named(name):
        return name.partition("/")[0] in prefixes

    if _misrooted(host, root, rec, misrooted_notice) is not None:
        asked, why = None, 3
    elif g["state"] == "read-only":
        asked, why = None, 2
    elif rec and rec.get("offline"):
        asked, why = None, 0
    else:
        asked, why = _ask_marked(ctx, named), 1
    if asked is None:
        _mark(ctx, origin_gone=None, origin_whole=False)
        out["print"] = [lines.fill("loc.scan.unasked", {lines.placeholder("loc.scan.unasked", "<could not be"): why})]
        return out
    short = [n if host.branch_key(n, [])["plugin_branch"] else None for n in asked.unfetched if named(n)]
    if short:
        shown = [n for n in short if n] + (["%d whose name is outside the safe class" % short.count(None)] if None in short else [])
        out["print"] = [lines.fill("loc.scan.unfetched", {"<branch list>": lines.Shown(", ".join(shown))})]
    with _no_lazy_fetch():
        gone = {full: (name, commit) for name, commit, where, full in _branches(host, root, d["default"], asked) if where == "gone"}
        for full, (name, commit) in list(gone.items()):
            theirs = "refs/remotes/origin/" + name
            if not (full == theirs or commit == gone[theirs][1] or host.sb.is_ancestor(root, commit, theirs)):
                del gone[full]
    _mark(ctx, origin_gone=sorted(gone), origin_whole=asked.whole)
    out["gone"] = sorted(full for full, (name, _) in gone.items() if named(name))
    return out


def _is_shallow(host, root):
    """Whether the clone whose top level is <root> is shallow: rev-parse --is-shallow-repository printing true."""
    r = host.sb.git(root, "rev-parse", "--is-shallow-repository", check=False)
    return r.returncode == 0 and host.sb.text(r) == "true"


def _rb_ref(host, root, name, remote, heads=None):
    """§2.2 rule 1's refs of <name>: the ref rule 3 resolves -- refs/remotes/origin/<name> where it exists, else
    refs/heads/<name> -- or None where neither does. A remote-tracking ref alone is confirmed with the host
    (ls-remote --exit-code, capped at LS_REMOTE_CAP, its output captured and never read) and is absent where that exits
    2; any other exit leaves it counted, and where <remote> is not origin -- unreachable, as §2.1's probe set it, or
    none -- no such call is made, the ref staying counted. <heads>, origin's branches as it has just named them
    (_ask_origin, _rb_heads), answers in place of that call, and for each name: origin's ref here of one it has no more is left
    out, whatever else stands here, and "" is a name that origin alone holds, which is taken, by a branch this clone has not
    seen."""
    sb = host.sb
    local, rem = sb.rev(root, "refs/heads/" + name), sb.rev(root, "refs/remotes/origin/" + name)
    if heads is not None and remote == "origin":
        rem = rem if name in heads else None
    elif rem and not local and remote == "origin" and sb.git_bounded(
            root, LS_REMOTE_CAP, "ls-remote", "--exit-code", "--heads", "origin", "refs/heads/" + name).returncode == 2:
        rem = None
    return ("refs/remotes/origin/" + name if rem else "refs/heads/" + name if local
            else "" if remote == "origin" and name in (heads or ()) else None)


def _rb_heads(host, root, name, recorded):
    """Origin's branches of the names a handoff can settle on, <name>, <name>-2 and on, and <recorded>, as it names them now, {name:
    commit}: one ls-remote for all of them, capped at LS_REMOTE_CAP, since a branch can have been pushed there, or deleted,
    while the run worked. None where it does not answer."""
    want = ["refs/heads/" + name, "refs/heads/%s-*" % name] + (["refs/heads/" + recorded] if recorded else [])
    r = host.sb.git_bounded(root, LS_REMOTE_CAP, "ls-remote", "--heads", "origin", *want)
    return _heads_of(r) if r.returncode == 0 else None


def _rb_suffixes(host, root, name):
    """(number, name) of each name rule 4 gives <name> a suffix by, <name>-2 and on, that a ref of this clone holds, its
    own or origin's, the lowest number first."""
    r = host.sb.git(root, "for-each-ref", "--format=%(refname)", "refs/heads/" + name.split("/")[0] + "/",
                    "refs/remotes/origin/" + name.split("/")[0] + "/")
    found = set()
    for line in host.sb.text(r).split("\n"):
        tail = line.partition("/" + name + "-")[2] if line.startswith(("refs/heads/" + name + "-",
                                                                       "refs/remotes/origin/" + name + "-")) else ""
        if re.fullmatch(r"[1-9][0-9]*", tail, re.ASCII) and 1 < int(tail) < SUFFIX_LIMIT:
            found.add(int(tail))
    return [(n, "%s-%d" % (name, n)) for n in sorted(found)]


def _rb_open(host, root, name, ref, folder, remote, default_ref, heads):
    """Whether a suffixed branch that stands past a free name is this document's open one, <ref> its ref here: it changed
    something under the folder's root since it forked, since a number after a name can be anything a person typed; and
    origin, where it was pushed there -- its remote-tracking ref stands here, or, once that one is pruned, its upstream
    still names it -- and can be asked, has it still, since one deleted there was closed or merged. False where no fork
    point tells what it changed."""
    top = _bc_root(_bc_rel(host.sb, root, folder)) if folder else None
    mb = host.sb.git(root, "merge-base", ref, default_ref, check=False)
    if top is None or mb.returncode != 0 or not host.sb.nul_list(host.sb.git(
            root, "diff", "--name-only", "-z", "--no-renames", "--relative", host.sb.text(mb), ref, "--",
            ":(literal)./" + top + "/")):
        return False
    there = "refs/remotes/origin/" + name
    if remote != "origin" or not host.sb.rev(root, there) and host.sb.text(host.sb.git(
            root, "for-each-ref", "--format=%(upstream)", "refs/heads/" + name)) != there:
        return True
    return name in heads if heads is not None else host.sb.git_bounded(
        root, LS_REMOTE_CAP, "ls-remote", "--exit-code", "--heads", "origin", "refs/heads/" + name).returncode != 2


def _rb_own(host, root, name, ref, prefix, keys, default_ref):
    """§2.2 rule 3's test of a branch either ref holds, <ref> the one rule 1 resolved: its prefix <prefix> and
    branch-key resolving <name> to a key of the run key set <keys> -- the test left out where <keys> is None, as
    branch-check's §6.2 makes it on a call that holds no such set; then, read before the merge test, not a branch that
    shares no commit with <default_ref> in a complete clone (*Never a branch that shares no commit*: merge-base exiting
    1, an exit other than 0 and 1 being NotRun, never read as no fork point); then not merged (branch_merged against
    <ref>; where it cannot answer, unmerged, as specs-repo-git §3.3 reads it). A read: it writes nothing."""
    if keys is not None:
        got = host.branch_key(name, list(keys))
        if got["prefix"] != prefix or got["key"] is None:
            return False
    if not default_ref:
        raise host.not_run("no <default-ref> to test %s against" % name)
    mb = host.sb.git(root, "merge-base", ref, default_ref, check=False)
    if mb.returncode not in (0, 1):
        raise host.not_run("git merge-base: %s" % host.first_line(mb, error=True))
    fork = host.sb.text(mb) if mb.returncode == 0 else ""
    if not fork and not _is_shallow(host, root):  # §2.2 rule 3 never reuses a branch sharing no commit with <default>
        return False
    try:
        if host.branch_merged(root, ref, default_ref)["merged"]:
            return False
    except host.not_run:
        pass
    return True


def intended_name(host, root, prefix, folder=None, keyless=None):
    """§2.2's intended name: <prefix>/<KEY>-<slug>, <KEY>-<slug> the resolved folder's own (_bc_ks, off its carrier,
    never re-derived from a title), <folder> absolute or relative to SPECS_PATH <root>; or, keyless, kb/<keyless>-<today>
    (host.today, UTC). NotRun where the folder lies outside <root>, or the name is outside specs-repo-git §3.2's safe
    class or the eleven prefixes, so no command ever names it."""
    if keyless is not None:
        name = "%s/%s-%s" % (prefix, keyless, host.today())
    else:
        rel = _bc_rel(host.sb, root, folder) if folder else None
        if rel is None:
            raise host.not_run("the handoff's folder lies outside SPECS_PATH")
        name = "%s/%s" % (prefix, _bc_ks(host, root, rel))
    if not host.branch_key(name, [])["plugin_branch"]:
        raise host.not_run("the handoff's intended branch name is outside specs-repo-git §3.2's safe class")
    return name


def resolve_branch(host, root, prefix, folder=None, keyless=None, keys=(), recorded=None, remote="origin",
                   default_ref=None, heads=None, now=False):
    """phase-handoff §2.2's branch for a handoff of <prefix> and <folder> (or <keyless>), read without a move: {name,
    how, ref, substituted} -- how create (rule 2, <name> free), reuse (rule 3's own branch, or a suffixed one of the
    run's own rule 4's walk meets, or <recorded>) or suffix (rule 4's first suffixed name neither ref holds); ref the
    ref rule 1 resolved for a reused branch, else None; substituted whether the name is not the intended one, with free
    beside it, true, where that one is free and the run's own open branch stands under a suffix. <recorded>
    -- the branch an earlier session of the run settled (§2.2's *The branch an earlier session cut, on a resumed run*)
    -- is tested first where it is another name (R1), and reused where rule 1 finds it and rule 3's test passes; then the
    intended name (intended_name): rule 3's test passes (_rb_own, <keys> the run key set) -> reuse; else the lowest
    suffixed name a ref here holds (_rb_suffixes) that passes it -> reuse, so the run's own open branch is never passed
    over (R-P) -- past a free name, only one that _rb_open shows to be this document's and open; else the intended name where neither ref holds it (_rb_ref) ->
    create, or the lowest free suffix, <name>-2, -3 and on.
    <remote> is §2.1's probe's: no ls-remote is made where it is not origin, nor with <heads>. With <now>, as right before a
    branch is cut, one is made for all the names (_rb_heads), and where origin does not answer it, none more, each ref here
    counted; else one for each name that origin's ref alone holds here (_rb_ref). <default_ref>
    is §3.2's, resolved here
    where None. Every read with GIT_NO_LAZY_FETCH=1; it moves and writes nothing. NotRun where a read it needs fails."""
    if default_ref is None:
        default_ref = host.resolve_default(root, False)["default_ref"]
    name = intended_name(host, root, prefix, folder, keyless)
    keys = [k for k in keys if k]
    with _no_lazy_fetch():
        recorded = recorded if recorded and recorded != name and host.branch_key(recorded, [])["plugin_branch"] else None
        if now and heads is None and remote == "origin":
            heads = _rb_heads(host, root, name, recorded)
            remote = "unreachable" if heads is None else remote
        if recorded:
            ref = _rb_ref(host, root, recorded, remote, heads)
            if ref and _rb_own(host, root, recorded, ref, prefix, keys, default_ref):
                return dict({"name": recorded, "how": "reuse", "ref": ref, "substituted": True},
                            **({"free": True} if _rb_ref(host, root, name, remote, heads) is None else {}))
        ref = _rb_ref(host, root, name, remote, heads)
        if ref and _rb_own(host, root, name, ref, prefix, keys, default_ref):
            return {"name": name, "how": "reuse", "ref": ref, "substituted": False}
        free, due = ref is None, 2  # whether a free name stands below the candidate, and the number due next
        for n, candidate in _rb_suffixes(host, root, name):  # rule 4 reuses the run's own (R-P)
            free, due = free or n != due, n + 1
            held = _rb_ref(host, root, candidate, "none" if free else remote, heads)  # past a free one _rb_open asks origin
            if held is None:
                free = True
            elif held and _rb_own(host, root, candidate, held, prefix, keys, default_ref) and (
                    not free or _rb_open(host, root, candidate, held, folder, remote, default_ref, heads)):
                return dict({"name": candidate, "how": "reuse", "ref": held, "substituted": True},
                            **({"free": True} if ref is None else {}))
        if ref is None:
            return {"name": name, "how": "create", "ref": None, "substituted": False}
        for n in range(2, SUFFIX_LIMIT):
            candidate = "%s-%d" % (name, n)
            if _rb_ref(host, root, candidate, remote, heads) is None:
                return {"name": candidate, "how": "suffix", "ref": None, "substituted": True}
    raise host.not_run("rule 4 found no free suffix for %s below -%d" % (name, SUFFIX_LIMIT))


def _hp_out(**kw):
    """handoff prepare's JSON: print, ask, offered, settled, remote, noted, forge, label and error."""
    out = {"print": [], "ask": None, "offered": True, "settled": None, "remote": None, "noted": None, "forge": None, "label": None, "error": None}
    out.update(kw)
    return out


def _hp_probe(host, root, rec, default, flagged):
    """§2.1's push-target probe, as §4.3 runs it before the array: (remote, noted). remote: origin where `remote
    get-url origin` prints a URL -- read for that alone, never printed, kept or passed on, since it can carry a
    credential -- else none. Where origin stands and the run's start said offline, and no flag stands (<flagged>), the
    fetch of <default> again, capped at FETCH_CAP, its output captured and never read; on any exit but 0, ls-remote
    --heads origin refs/heads/<default>, capped at LS_REMOTE_CAP, its exit read only for 0 and its output for a line
    whose ref is exactly refs/heads/<default>: any other exit sets unreachable; such a line notes fetch-failed (origin
    answers, the fetch failed); none notes no-default (origin holds no <default>)."""
    sb = host.sb
    url = sb.git(root, "remote", "get-url", "origin", check=False)
    if url.returncode != 0 or not sb.text(url):
        return "none", None
    if flagged or not (rec or {}).get("offline") or not default:
        return "origin", None
    theirs = "refs/remotes/origin/" + default  # the fetch names the ref it writes, as the start's does (host.resolve_default)
    if sb.fetch(root, FETCH_CAP, "--no-tags", "origin", "+refs/heads/%s:%s" % (default, theirs), refs=("HEAD", theirs)).returncode == 0:
        return "origin", None
    ls = sb.git_bounded(root, LS_REMOTE_CAP, "ls-remote", "--heads", "origin", "refs/heads/" + default)
    if ls.returncode != 0:
        return "unreachable", None
    want = "refs/heads/" + default
    answered = any(line.partition("\t")[2] == want for line in sb.text(ls).splitlines())
    return "origin", "fetch-failed" if answered else "no-default"


def _hp_line(host, root, remote, noted, default, forge=None):
    """§4.3's no-remote line: the notices that apply, in its order, each after the one before and a space -- none,
    unreachable, then, beside origin, fetch-failed or no-default, then the forge's, no-slug where owner-repo gives a
    null owner_repo, else not-github where its host is other than github.com, none where the call fails. None where no
    notice applies."""
    lines = host.lines
    v = {"<default>": default or "", "<SPECS_PATH>": root}
    found = []
    if remote == "none":
        found.append("hand.no-remote.none")
    elif remote == "unreachable":
        found.append("hand.no-remote.unreachable")
    else:
        if noted:
            found.append("hand.no-remote." + noted)
        try:
            got = host.owner_repo_of(root)
        except host.not_run:
            got = None
        if forge == "gitlab":  # the push opens its merge request: nothing to warn of (§2.6.2)
            pass
        elif got is not None and got.get("owner_repo") is None:
            found.append("hand.no-remote.no-slug")
        elif got is not None and got.get("host") != "github.com":
            found.append("hand.no-remote.not-github")
    return lines.joined(*[lines.fill(tid, v) for tid in found], sep=" ") or None


def _hp_own(host, root, rec, d, remote, prefix, folder, keyless, recorded, declared, inputs):
    """§4.3's notice on the user's own commits (hand.own), the last of the no-remote line's: where the handoff would cut a
    branch -- not reuse one -- from a HEAD that is the default branch, or one the plugin does not manage, and that holds
    commits of the user's <default-ref> lacks, or where whether it does cannot be read (_ha_own) -- or from another plugin
    branch, on what that one holds and this clone's copy of origin's lacks (_ha_held). The first option's cut is
    then the one act makes of the declared paths known now, <declared>, and <inputs> (_ha_cut_at): at HEAD, its first form,
    which says why; else, and where no path was handed over, its second, since git can still refuse the cut at <default-ref>
    and a path declared later can be one of theirs. None where there is nothing to say, a HEAD that shares no commit with
    <default-ref> among them, from which no cut at HEAD is made. A read of the branch the handoff settles that fails says
    nothing against a cut, so the notice stands. Where the handoff goes on from a branch that is there, whatever HEAD stands on,
    hand.held.notice instead, on what that one holds and origin lacks (_ha_held): a cut from the user's commits that a handoff
    did not finish is such a branch."""
    sb, lines, head = host.sb, host.lines, host.head_branch(root)
    if head is None:
        return None
    mine = head == d["default"] or not host.branch_key(head, [])["plugin_branch"]
    ctx = types.SimpleNamespace(host=host, sb=sb, lines=lines, root=root, default=d["default"], ref=d["default_ref"],
                                declared=list(declared), inputs=list(inputs))

    def held(there):
        """The branch the handoff would go on from, and _ha_held's answer for it; None where it would cut one, or cannot tell."""
        try:
            got = resolve_branch(host, root, prefix, folder, keyless, [k for k in rec.get("keys") or [] if k], recorded=recorded,
                                 remote=there, default_ref=ctx.ref)
        except (host.not_run, OSError):
            return None
        return (got["name"], _ha_held(ctx, got["name"], remote)) if got["how"] == "reuse" else None

    own, why, session = _ha_own(ctx) if mine else (*_ha_held(ctx, head, "none" if remote == "none" else "unreachable"), 0)
    ctx.own = own
    with _no_lazy_fetch():
        there = held("unreachable")  # nobody is asked for a branch the notice may not concern
        if own == [] and (there is None or there[1] == ([], None)):
            return None
        there = held(remote)
        if there is not None:
            name, (theirs, unread) = there
            return None if theirs == [] else lines.fill("hand.held.notice", {
                "<branch>": name, "<commits>": _first_commits(ctx, theirs), "<why>": unread,
                lines.placeholder("hand.held.notice", "<This run's"): 1 if theirs is None else 0})
        if own == []:
            return None
        _at, stacked, orphan = _ha_cut_at(ctx, head) if ctx.declared else (None, {"why": why} if own is None else None, False)
        if orphan:
            return None
        v = {"<branch>": head, "<default-ref>": ctx.ref or "the default branch", "<commits>": _first_commits(ctx, own), "<why>": why, "<n>": session or None,
             lines.placeholder("hand.own", "<Your"): 1 if own is None else 0,
             lines.placeholder("hand.own", "<cuts this run's branch from <branch>"): 0 if stacked else 1}
    if stacked:
        v.update({lines.placeholder("hand.own", "<it changed"): 0 if "path" in stacked else 1, "<path>": stacked.get("path"),
                  "<why not>": stacked.get("why")})
    return lines.fill("hand.own", v)


def _hp_ask(lines, cls, line):
    """§4.3's consent question: kind consent, the line above the array where one applies, the array of class <cls>
    verbatim (lines.consent_choices), and what each option leads to -- 1 the handoff, act (its call the skill builds
    from the handoff's parameters), 2 and 3 a decline."""
    return {"kind": "consent", "print": [line] if line else [], "choices": lines.consent_choices(cls),
            "on": {"1": {"act": True}, "2": {"declined": True}, "3": {"declined": True}}}


def handoff_prepare(host, root, command, started, cls, prefix, folder=None, keyless=None, label=None, not_offered=None,
                    misrooted_notice=None, recorded=None, declared=(), inputs=(), said=None, words=None):
    """phase-handoff §4.3's consent step for a handoff of the run of this session and <command> whose record <started>
    names, on the specs tree at <root> (SPECS_PATH as set, "" meaning unset): the three steps above the array, in
    order, then the array of class <cls>. Where <not_offered> is given -- a reason the producer's text names to make no
    offer -- only §4.1's Not offered line, its prefix naming <label> where it is set (lines.labelled), nothing probed,
    resolved or recorded, offered false. Otherwise the run's flags
    first, on any tree -- the record's specs_git blocked, or misrooted from the record, <misrooted_notice> or the
    environment comparison (_misrooted) -- the flag line (hand.flags) and nothing of the probe past its get-url read,
    none on a tree that is no repository (remote none there); else, on a tree that is no repository, nothing probed
    and no line (remote none); else §2.1's probe (_hp_probe) and the no-remote line (_hp_line). Then the handoff's
    entry in the record's handoff_consent under <label> ("" where none) -- {class, remote, noted, answer: null, acted:
    false, at}, written afresh -- and the consent question (_hp_ask). It asks no question about another open run of
    the session: handoff act asks before its move (§4.3's *The consent step asks no
    question about another open run*), save, on a HEAD that holds commits of the user's own, the branch it would settle and
    where it would cut it, for the notice on them (_hp_own), from <prefix>, <folder>, <keyless> and <recorded> -- the
    handoff's --prefix, --folder= or --keyless and --recorded-branch, which handoff_cli refuses built wrong, as on act --
    and <declared> and <inputs>, its paths as the run knows them now. <said>, one of SAID, is what the user has said already in
    <words>: the question is not put then (_finish_prepare), save where a step above the array found what they could not know and
    what changes that answer: for a push or a commit, a flag, no repository, no default branch; for a push, whatever else the
    line above the array says, the forge's notice apart. Returns _hp_out's fields; error where the record could not be saved, the question returned all the same. It
    moves nothing; its writes are the repeated fetch's remote-tracking ref and the record."""
    lines, state = host.lines, host.state
    if not_offered is not None:  # its line names a labelled handoff in its prefix, as every handoff line does (§4.1)
        return _hp_out(print=[lines.labelled(lines.fill("hand.not-offered", {"<reason>": not_offered}), label)],
                       offered=False, label=label)
    session = state.session_id()
    rec = state.find(session, command, started)[1] if started else None
    rec = rec or {}
    g = host.gate(root, notices=False)
    repo = g["state"] not in ("unset", "not-a-repo")
    blocked = rec.get("specs_git") == "blocked"
    misrooted = None if blocked else _misrooted(host, root, rec, misrooted_notice)
    flagged = blocked or misrooted is not None
    said = {"said": said, "words": words}
    if not repo and not flagged:  # PH §4.3: no repository to probe, and no flag to name
        return _finish_prepare(host, session, command, started, cls, label, "none", None, None, **said)
    if flagged:  # PH §4.3's *Before anything else*: the flag line, whatever the tree
        remote = _hp_probe(host, root, rec, None, True)[0] if repo else "none"
        which = 0 if blocked else 1
        flag = lines.fill("hand.flags", {lines.placeholder("hand.flags", "<blocked"): which,
                                         lines.placeholder("hand.flags", "<a detached"): which})
        return _finish_prepare(host, session, command, started, cls, label, remote, None, flag, **said)
    d = rec if rec.get("default") else host.resolve_default(root, False)
    default = d["default"]
    remote, noted = _hp_probe(host, root, rec, default, False)
    if default is None and g["state"] == "pass" and host.head_branch(root) is not None:  # act refuses it (hand.gate.no-default)
        v, tid = {"<SPECS_PATH>": lines.sq_path(root), "<branch>": host.head_branch(root)}, "hand.no-default"
        if remote == "none":
            tid += ".local"
            v[lines.placeholder(tid, "<switched")] = 0 if host.default_elsewhere(root) else 1
        return _finish_prepare(host, session, command, started, cls, label, remote, None, lines.fill(tid, v), **said)
    forge = _forge_of(host, root) if remote == "origin" else None
    line, own = _hp_line(host, root, remote, noted, default, forge), None
    if default is not None and g["state"] == "pass":
        own = _hp_own(host, root, rec, d, remote, prefix, folder, keyless, recorded, declared, inputs)
        line = lines.joined(line, own, sep=" ") or None
    free = {"commit", "push"} if remote == "origin" and noted is None and own is None else {"commit"}
    return _finish_prepare(host, session, command, started, cls, label, remote, noted, line, forge, free, **said)


def _forge_of(host, root):
    """§2.6.2's test: gitlab where origin's server says it is one, github for github.com, else other -- other too where
    the test could not run."""
    try:
        return host.forge().which(root)["forge"]
    except Exception:  # what the forge is only adds to a handoff, and never stops one
        return "other"


def _forge_sure(host, root):
    """Whether origin is a GitLab by its server's own word, no push having been answered (§2.6.2)."""
    try:
        at = host.forge().which(root)
    except Exception:
        return False
    return at["forge"] == "gitlab" and at["sure"]


# What a user can have said of a handoff before its choice is put (§4.3), as handoff prepare's --said takes it: the option of the
# array it stands for. commit is the first option's branch and commit and no more, an end that is none of the three.
SAID = {"push": 1, "commit": 1, "files": 2, "cancel": 3}


def _finish_prepare(host, session, command, started, cls, label, remote, noted, line, forge=None, free=(), said=None, words=None):
    """The end of handoff_prepare: the handoff's handoff_consent entry under <label> written afresh in the record
    <started> names -- the choice asked again, so the decline an earlier answer for the label recorded is taken off
    first (_hd_undecline) -- then the consent question (_hp_ask) with <line> above it. A record the disk will not take
    leaves error set, the question returned all the same. Where <said> settles it, in the user's <words> -- <free> those of SAID that
    no finding stands against, and a no, which none does -- the line hand.said and settled, {option, said}, take the question's
    place, once the entry is saved: a commit and no more has the entry's remote kept, where there is one to push to, and probed
    what the probe found."""
    state = host.state
    error, settled, probed, found = None, False, {}, remote
    path, rec = state.find(session, command, started) if started else (None, None)
    if rec is not None:
        _hd_undecline(rec, label or "")  # the choice asked again: the earlier answer's decline is void (§4.1)
        consent = dict(rec.get("handoff_consent") or {})
        was = consent.get(label or "")
        forget_answers_of(was)
        named = isinstance(was, dict) and (was.get("look") or {}).get("named")
        settled = said in ("files", "cancel") or said in free
        if settled and said == "commit" and remote in ("origin", "unreachable"):
            probed, remote = {"probed": remote}, "kept"
        consent[label or ""] = {"class": cls, "remote": remote, "noted": noted, "forge": forge, "answer": None, "acted": False, **probed,
                                "at": time.strftime(state.STAMP, time.gmtime()),
                                **({"look": {"named": named}} if named else {})}  # §2.4's question stands until it is answered
        rec["handoff_consent"] = consent
        try:
            state.save(session, command, rec, at=path)
        except OSError as e:
            error = "the run's record could not be saved: %s" % (e.strerror or type(e).__name__)
    if settled and error is None:
        lines = host.lines
        return _hp_out(print=[lines.fill("hand.said", {"<label>": label, "<words>": lines.AsIs(words), lines.placeholder(
            "hand.said", "<Branch + commit + push"): list(SAID).index(said)})], settled={"option": SAID[said], "said": said},
                       remote=remote, noted=noted, forge=forge, label=label)
    return _hp_out(ask=_hp_ask(host.lines, cls, line), remote=found, noted=noted, forge=forge, label=label, error=error)


def _hd_undecline(rec, key):
    """§4.1's *A consent choice asked again*: the paths the answer <rec>'s handoff_consent entry under <key> recorded as
    declined taken off the record's declined list -- save each another label's entry declares in its own declined, a
    decline that stands -- and that entry's declined emptied. The paths taken off, in the list's order."""
    consent = dict(rec.get("handoff_consent") or {})
    entry = consent.get(key)
    earlier = list(entry.get("declined") or []) if isinstance(entry, dict) else []
    if not earlier:
        return []
    standing = {p for k, e in consent.items() if k != key and isinstance(e, dict) for p in e.get("declined") or []}
    off = [p for p in rec.get("declined") or [] if p in earlier and p not in standing]
    rec["declined"] = [p for p in rec.get("declined") or [] if p not in off]
    consent[key] = dict(entry, declined=[])
    rec["handoff_consent"] = consent
    return off


def _hd_out(**kw):
    """handoff answer's JSON: label; answer, the option recorded; replaced, the answer it replaced, or null; print, the
    lines to print; declined, the paths this call recorded as declined; undeclined, the paths an earlier answer's
    decline recorded that the declined list no longer holds."""
    out = {"label": None, "answer": None, "replaced": None, "print": [], "declined": [], "undeclined": []}
    out.update(kw)
    return out


def handoff_answer(host, root, command, started, label, option, declared=(), later=False, not_run=None):
    """phase-handoff §4.3's answer to a handoff's consent choice (*Where the script records the answer*), for the run of
    this session and <command> whose record <started> names: <option> (1, 2 or 3), the stamp of this call and the
    handoff's declared paths <declared> written into that record's handoff_consent entry under <label> ("" where none)
    as answer, at, paths and later (whether the call was given <later>, true or false on every option), an answer
    given again for the label replacing the earlier one -- whose decline, where it recorded one, is taken off first
    (_hd_undecline, §4.1's *A consent choice asked again*). On option 2 or 3, save with <later> (a handoff whose
    execution comes phases after its consent, which makes the call again there; where the run stops before that call,
    end prints the line and records the paths, specs-git.py _owed_lines), §4.1's Declined by the user line --
    <artifacts> the declared paths (lines.artifacts), <default> the record's default, or main where the run's start
    resolved none, <next-phase-clause> the hand.next. value of the class the prepare call recorded, the prefix naming
    <label> where it is set (lines.labelled) -- and the declared paths added to the record's declined list as
    specs-git.py's declined adds them (state.add_declined), the entry's declined naming them.
    With <not_run> (option 1 only, the CLI holds it so) -- a reason the run's text names to close an answer 1 it will
    not act on (§4.3's *Where the script records the answer*) -- §4.1's Gate failed line, <reason> <not_run>, labelled
    as above, and the entry marked acted and closed, so end prints no Stopped before the handoff ran line for it [M4];
    an answer recorded again without it after such a close reopens the entry (acted and closed false), the close and
    its line void, as §4.1's *A consent choice asked again* voids an answer's.
    It reads no repository and writes the record alone, in one save, after the line is rendered; <root> is not read.
    NotRun (a usage error) where no prepare call recorded that label. Returns {label, answer, replaced, print,
    declined, undeclined}: replaced the answer it replaced, or null; print the Declined by the user line, the Gate
    failed line of a closed answer, or nothing;
    declined the paths this call recorded as declined; undeclined the paths an earlier answer's decline recorded that
    the declined list no longer holds."""
    state, lines = host.state, host.lines
    session = state.session_id()
    path, rec = state.find(session, command, started)
    key = label or ""
    consent = dict((rec or {}).get("handoff_consent") or {})
    if key not in consent:
        raise host.not_run("usage: handoff answer: no handoff prepare call of this run recorded that label; make the "
                           "prepare call first (workflows-core:phase-handoff §4.3)")
    entry = dict(consent[key])
    replaced = entry.get("answer")
    paths = list(declared)
    printed, declining = [], int(option) in (2, 3) and not later
    if declining:  # rendered before the save, so a line that cannot be rendered writes nothing
        printed = [lines.labelled(lines.fill("hand.declined", {
            "<artifacts>": lines.artifacts(paths), "<default>": rec.get("default") or "main",
            "<next-phase-clause>": lines.PH_T["hand.next." + entry.get("class", "")]}), label)]
    if not_run is not None:  # the run closes an answer 1 it will not act on: the offer's one line is this Gate failed
        printed = [lines.labelled(lines.fill("hand.gate.failed", {"<reason>": not_run}), label)]
    off = _hd_undecline(rec, key)
    added = state.add_declined(rec, paths) if declining else []
    undeclined = [p for p in off if p not in added]
    consent = dict(rec.get("handoff_consent") or {})
    entry.update(answer=int(option), at=time.strftime(state.STAMP, time.gmtime()), paths=paths, declined=added,
                 later=bool(later))
    if not_run is not None:
        entry.update(acted=True)  # closed: no handoff act will act on it, and end prints no [M4] line for it
        entry.update(closed=True)
    elif entry.get("closed"):  # an answer recorded again after a close reopens it: the close and its line are void
        entry.update(acted=False, closed=False)
    consent[key] = entry
    rec["handoff_consent"] = consent
    state.save(session, command, rec, at=path)
    return _hd_out(label=label, answer=int(option), replaced=replaced, print=printed, declined=added,
                   undeclined=undeclined)


# --- phase-handoff §2's handoff-to-main, as the script runs it: handoff_act -- §2.1's gate, §2.2's branch and the move
# that asks first (*The move asks first*), and the record of the branch; then _ha_finish -- §2.3's stage, §2.4's commit,
# §2.5's push, §2.3's *Nothing staged* and §4.1's line, §2.6 handed to handoff pr
# ---------------------------------------------------------------------------------------------------------------------

def _ha_out(**kw):
    """handoff act's JSON: row -- gate-failed or switch-refused where the handoff ended before the move or at it, stopped where
    the person stopped it at the scan (§2.4), before the move or past it; past
    it, §4.1's row §2.3 to §2.5 reached: pushed, nothing, commit-failed, push-failed, push-refused, no-remote,
    unreachable, commit-only where the user wanted no push, or gate-failed where §2.3's stage could not run or git refused it; null only beside an ask -- print,
    the lines to print where the handoff ended here (session-branch.py's could-not-run lines, then the row's line, the
    clauses before the period its sentences end in, then the paths the commit carried, two spaces in), none of the row's where next
    names handoff pr, which prints it; ask; label, branch, intended, how, substituted, head (HEAD's branch before the
    move, §2.2's noted branch), moved, cut_at (head or default-ref, for a cut), stacked; clauses, §4.1's clauses the
    row's line carries, each opening "; ", in *Where the appended clauses go*'s order; remote and noted (the consent
    step's probe, carried); acted and error; committed and pushed; sha, the commit §2.4 made, or the tip a re-publish
    pushed; paths, the paths the commit carried, in the order §2.3 staged them; hook_paths, those a commit hook of the
    repository added to it; nothing_at, where nothing was
    committed, where §2.3's two tests place the deliverable -- default, branch-unmerged, changed-after-cut, behind, or
    unplaced where a test could not run; unaccounted and unreadable, §2.3 step 4's; asked, what a GitLab server answered the push (§2.6.2), else null; ignored, {path, rule, staged} for
    each declared path an ignore rule hides [M7]; next, {run, timeout_ms, line, reason}, the handoff pr call that runs
    §2.6 (_ha_pr_call) -- run null and reason set where the disk refused the record of the branch -- or null."""
    out = {"row": None, "print": [], "ask": None, "label": None, "branch": None, "intended": None, "how": None,
           "substituted": False, "head": None, "moved": False, "cut_at": None, "stacked": None, "clauses": [],
           "remote": None, "noted": None, "acted": False, "error": None, "committed": False, "pushed": False,
           "sha": None, "paths": [], "hook_paths": [], "nothing_at": None, "unaccounted": [], "unreadable": [], "ignored": [], "asked": None,
           "next": None}
    out.update(kw)
    return out


def _ha_call(ctx, stamps, *more):
    """The handoff act call the moving question's first option runs, and, with <more>, the flags of an answer, one the scan's
    question leads to: the asking call's --specs, --command, --started,
    --prefix, --folder= or --keyless, --label=, --recorded-branch and --effect-started, its --path=, --paths-from=,
    --inputs-from= and --message-file= values as the CLI took them (each file's path absolute), the --ended stamps
    <stamps>, and what the scan's question was answered (_Scan.carried), every value quoted, as the skill runs it. Its --misrooted-stdin never reaches a call that asks: a run
    carrying the flag fails §2.1's gate before the question."""
    g = ctx.given
    parts = ["--specs", ctx.root, "handoff", "act", "--command", ctx.command]
    parts += ["--started", ctx.started] if ctx.started else []
    parts += ["--prefix", ctx.prefix]
    parts += ["--folder=" + ctx.folder] if ctx.folder is not None else ["--keyless", ctx.keyless]
    parts += ["--label=" + ctx.label] if ctx.label is not None else []
    parts += ["--recorded-branch", ctx.recorded] if ctx.recorded else []
    parts += ["--effect-started"] if ctx.effect_started else []
    parts += ["--path=" + p for p in g.get("path") or []]
    parts += ["--paths-from=" + f for f in g.get("paths_from") or []]
    parts += ["--inputs-from=" + g["inputs_from"]] if g.get("inputs_from") else []
    parts += ["--message-file=" + g["message_file"]] if g.get("message_file") else []
    parts += ["--body-file=" + g["body_file"]] if g.get("body_file") else []
    for s in stamps:
        parts += ["--ended", s]
    parts += more or ctx.scan.carried()
    return " ".join(["python3", shlex.quote(ctx.host.script)] + [shlex.quote(p) for p in parts])


def _ha_save(ctx, update):
    """The run's record, the one --started names, read afresh and written with <update>(rec) applied: None, or the
    reason where it could not be read or the disk refused it."""
    state = ctx.host.state
    try:
        path, rec = state.find(ctx.session, ctx.command, ctx.started)
        if rec is None:
            return "the run's record could not be read"
        update(rec)
        state.save(ctx.session, ctx.command, rec, at=path)
    except (OSError, ValueError, state.NoSession) as e:
        return "the run's record could not be saved: %s" % (getattr(e, "strerror", None) or type(e).__name__)
    return None


# --- §2.4's *The scan before the commit*: what a handoff's commit adds is read for passwords and tokens by secret-scan.py, twice,
# before anything has moved and right before the commit, and a find is a question ----------------------------------------------

ANSWERS = "dw-scan-answers-"  # how the name of the folder begins that _Scan makes for the answers of one handoff
_DIGEST = re.compile(r"text:[0-9a-f]{64}\Z")


def answers_named(value):
    """Whether <value>, a call's --answers, is of the two kinds a question's own calls carry (_Scan): the folder it made, known by
    its name, or the digest of a question's text."""
    return _DIGEST.match(value) is not None or os.path.isabs(value) and os.path.basename(value).startswith(ANSWERS)


def forget_answers(folder):
    """The folder of a handoff's answers taken away: the two files secret-scan.py keeps in it, and the folder. One that is gone, is
    a link or holds anything else is left, without a word."""
    if os.path.islink(folder):
        return
    for remove, path in ((os.unlink, os.path.join(folder, "key")), (os.unlink, os.path.join(folder, "answers")), (os.rmdir, folder)):
        try:
            remove(path)
        except OSError:
            pass


def forget_answers_of(entry):
    """The folder that a handoff's consent entry names for its answers, taken away: at the run's end, or as the choice is asked
    anew, where the question it was made for was never answered."""
    look = entry.get("look") if isinstance(entry, dict) else None
    folder = look.get("answers") if isinstance(look, dict) else None
    if isinstance(folder, str) and answers_named(folder):
        forget_answers(folder)


def _read_unfiltered(host, doubt):
    """Whether the file that <doubt> names was read all the same, as the working tree holds it and without its filter: a find in it
    was read so too, and is gone where it is not found again."""
    return doubt["reason"] == host.scan().UNFILTERED or doubt["reason"].startswith("whether a filter driver")


class _Scan:
    """The scan of one handoff act call. <said>, the call's --secret, is what the person answered: commit, stop, or look, that the
    find is gone or changed, so that the question stands open until a look has been made; None on a call that comes from no
    question. <answers>, its --answers: the folder, outside every repository and nobody else's to read, in which secret-scan.py
    keeps what was answered in this handoff, made at the first find and taken away by the call that ends the handoff
    (forget_answers) or by the run's end; or, where none can be made or an answer cannot be kept there, `text:` and the digest
    of the question's own text, so that a question that reads word for word as the one just answered is not put again.
    unread, answered and why are of the last look: what could not be read, the finds the person has called no secret, and the
    reason where the scan did not run. named: the files a question of this handoff was about, None where that is not known.
    **What was found, or asked about, stays so until a look has shown that it is gone, or the person has answered for it**: open
    says that something is neither, and a handoff that is open commits nothing. look() alone sets it, at its end, whatever way it
    ends. A find holds its key: none is ever printed or kept whole."""

    def __init__(self, host, said, answers, declared):
        self.host, self.said, self.declared = host, said, declared
        self.digest = answers if answers and _DIGEST.match(answers) else None
        self.folder = answers if answers and not self.digest else None
        self.unread, self.answered, self.why, self.open, self.named = [], [], None, said == "look", None
        if self.folder and said == "commit":
            with contextlib.redirect_stderr(io.StringIO()):  # its words to a caller that reads them there
                try:
                    host.scan().answer(self.folder, said)
                except Exception:  # not kept: the question comes again
                    pass

    def carried(self):
        """The flags by which a later call of this handoff knows what was answered."""
        if self.folder:
            return ["--secret=look"] * self.open + ["--answers=" + self.folder]
        return ["--secret=look"] if self.open else ["--secret=commit", "--answers=" + self.digest] if self.digest and self.said == "commit" else []

    def look(self, root, paths, index=None, stored=None):
        """The finds that nobody has answered for in what a commit of <paths> adds to HEAD, in the order the handoff declares its
        paths, which is the same at both looks. The working tree is read, by the index that <index>, a context manager, gives, the
        first look's index_ahead, or by the one here; right before the commit, with <stored>, staged_entries' map, what index_of
        holds of it, which is the commit's own index, so that what is committed is what was looked at. [] where the scan did not run, which is no
        reason not to commit, save while something stands open (above). A signal alone is raised."""
        self.unread, self.why, seen, hits = [], None, [], None
        before = os.environ.get("GIT_INDEX_FILE")
        try:
            with index or contextlib.nullcontext() as at:
                _env("GIT_INDEX_FILE", at or before)
                with contextlib.redirect_stderr(io.StringIO()):
                    hits = self._looked(self.host.scan(), root, paths, seen, stored) if paths else []
                _env("GIT_INDEX_FILE", before)
            blind = [d for d in self.unread if (self.open or self.said == "stop") and (self.named is None or d["path"] in self.named) and not _read_unfiltered(self.host, d)]
            if blind:  # what the question named cannot be said to be gone
                self.why = _hr_printable(self.host.lines, self.host.redact_text("%s: %s" % (self.shown(blind[0]["path"]), blind[0]["reason"])))
            self.open = bool(blind)
            self.named = sorted({h["path"] for h in hits} | {d["path"] for d in blind}) or self.named
            return hits
        except Exception as e:
            if self.host.signal_of(e) is not None:
                raise
            # its own words are shown only where they are git's or the system's, never what a rule read
            said = _ha_first(self.host.redact_text(str(e))) if isinstance(e, (self.host.not_run, RuntimeError, OSError)) else ""
            self.why = _hr_printable(self.host.lines, said or type(e).__name__)
            self.open = self.open or bool(seen) and hits is None  # found by a look that then failed, so nobody can be asked about it
            return hits or []
        finally:
            _env("GIT_INDEX_FILE", before)

    def _looked(self, scan, root, paths, seen, stored):
        """look()'s finds; <seen> takes each find as soon as there is one."""
        def look(key):
            found = scan.scan(root, paths if stored is None else [], key)
            seen.extend(found["hits"])
            if stored is None:
                return found
            for h in found["hits"]:
                h["key"] = self._as_copied(scan, root, h, stored)
            # What a filter driver keeps elsewhere, as git-lfs does, goes out beside the commit: the copy it was made from is read too.
            apart = self.host.sb.filtered_paths(root, [p for p, e in stored.items() if e])
            if apart:
                more, known = scan.scan(root, apart, key), {h["key"] for h in found["hits"]}
                found["hits"] += [h for h in more["hits"] if h["key"] not in known]
                found["doubt"] += [d for d in more["doubt"] if not _read_unfiltered(self.host, d)]
            return found
        key = scan.run_key(self.folder) if self.folder and scan.answers_folder(self.folder) else None
        self.folder = self.folder if key else None  # one that is gone: the question comes again
        found = look(key)
        if found["hits"] and not key and not self.digest:
            key = self._made(scan)
            found = look(key) if key else found
        place = {posixpath.normpath(p): i for i, p in enumerate(self.declared)}
        found["hits"].sort(key=lambda h: (place.get(h["path"], len(place)), h["line"] or 0, h["rule"]))
        self.answered, hits = [], found["hits"]
        # A file git lists no change to is as HEAD has it, or gone, and the commit takes nothing of it; only a folder can hold more.
        self.unread = [d for d in found["doubt"] if d["reason"] != scan.UNLISTED or os.path.isdir(os.path.join(root, d["path"]))]
        if self.folder:
            known = set(scan.kept_answers(self.folder)["commit"])
            self.answered = [h for h in hits if h["key"] in known]
            scan.sift(found, self.folder)
            hits = found["hits"]
            if {h["key"] for h in hits} != set(scan.kept_answers(self.folder)["asked"]):  # no answer to these can be kept
                forget_answers(self.folder)
                self.folder = None
        if hits and not self.folder:
            text = "text:" + hashlib.sha256(self.text(hits).encode("utf-8", "surrogateescape")).hexdigest()
            if self.said == "commit" and text == self.digest:
                self.answered, hits = hits, []
            else:
                self.digest, self.said = text, None
        return hits

    def _as_copied(self, scan, root, hit, stored):
        """<hit>'s key. An answer on a file of secrets is bound to its whole content, and where git converts it on its way in, by a
        filter or its line ends, the blob's is another than the copy's: the copy's key, by which the first look asked, where the
        blob is what git makes of the copy."""
        entry = stored.get(hit["path"])
        if hit["rule"] != "key-file" or not entry:
            return hit["key"]
        sb = self.host.sb
        try:
            with open(os.path.join(root, hit["path"]), "rb") as fh:
                held = fh.read()
            same = sb.text(sb.git(root, "hash-object", "--stdin", "--path", hit["path"], data=held)) == entry[1]  # as git stores these bytes
        except (OSError, self.host.not_run):
            return hit["key"]
        return scan.digest(hit["path"], "key-file", b"file ", held).hexdigest() if same else hit["key"]

    def _made(self, scan):
        """The folder made, its key; None where answers cannot be kept in one."""
        try:
            self.folder = tempfile.mkdtemp(prefix=ANSWERS)
        except OSError:
            return None
        key = scan.run_key(self.folder) if scan.answers_folder(self.folder) else None
        if key is None:
            forget_answers(self.folder)
            self.folder = None
        return key

    def text(self, hits):
        """The question's own text, secret-scan.py's: each find's file, line, kind and length, never its value."""
        return self.host.scan().question({"hits": hits, "doubt": []})

    def shown(self, path):
        """<path> as a line of ours on the scan names it: secret-scan.py's own form of it, what looks like a secret in the name left out."""
        return self.host.scan().shown_path(self.host.look.name(path))

    def said_of(self, hits, text):
        """<text>, secret-scan.py's words on <hits>, each file in it named as shown() does."""
        for p in {h["path"] for h in hits}:
            text = text.replace(self.host.scan().shown_path(p), self.shown(p))
        return text

    def words(self, hits):
        """The finds as a line of ours names them."""
        return self.said_of(hits, "; ".join(x.rstrip(".") for x in self.host.scan().in_words(hits)))


def _ha_ask(ctx, hits):
    """The scan's question over <hits> (kind secret): its text; §2.4's two options; on, for each, the act call that carries the
    answer; and again, the call that answers nothing and looks again, for a person who says that the find is gone."""
    scan, lines = ctx.scan, ctx.lines
    folder = ["--answers=" + scan.folder] if scan.folder else []

    def call(*more):
        return {"run": _ha_call(ctx, ctx.ended, *more), "timeout_ms": GATE_TIMEOUT_MS}
    return {"kind": "secret", "print": [scan.said_of(hits, scan.text(hits))], "choices": [lines.PH_T["hand.secret.stop"], lines.PH_T["hand.secret.commit"]],
            "on": {"1": call("--secret=stop", *folder), "2": call("--secret=commit", *(folder or ["--answers=" + scan.digest]))},
            "again": call("--secret=look", *folder)}


def _ha_asked(ctx, **held):
    """What stands while the scan's question does, saved in the handoff's consent entry: the files it is about; its answers'
    folder, for the run's end to take away where no answer comes; and, for a question right before the commit, <held>, what the
    call has done by then, for the call that brings the answer to go on from, the entry no longer marked acted. None, or why it
    was not saved."""
    def put(rec):
        consent = dict(rec.get("handoff_consent") or {})
        was = consent.get(ctx.label or "") or {}
        if ((was.get("look") or {}).get("answers") or ctx.scan.folder) != ctx.scan.folder:
            forget_answers_of(was)
        consent[ctx.label or ""] = dict(was, look=dict(held, answers=ctx.scan.folder, named=ctx.scan.named),
                                        **({"acted": False} if held else {}))
        rec["handoff_consent"] = consent
    return _ha_save(ctx, put)


def _ha_lines_of_scan(ctx):
    """The lines on a commit that was made: what went into it after the person's answer, what the scan could not read, up to three
    files by name and else their number, and that it did not run."""
    lines, scan, out = ctx.lines, ctx.scan, []
    if scan.answered:
        places = list(dict.fromkeys((h["path"], h["line"]) for h in scan.answered))
        shown = [lines.fill("hand.scan.place", {"<path>": lines.AsIs(scan.shown(p)), "<n>": n}) for p, n in places[:8]]
        shown += [lines.fill("hand.more", {"<n>": len(places) - 8})] if len(places) > 8 else []
        out.append(lines.fill("hand.scan.answered", {"<finds>": lines.Shown("; ".join(shown))}))
    if scan.unread:
        whys = [_hr_printable(lines, ctx.host.redact_text(d["reason"])) for d in scan.unread]
        shown = ([lines.fill("hand.scan.file", {"<path>": lines.AsIs(scan.shown(d["path"])), "<why>": why}) for d, why in zip(scan.unread, whys)] if len(whys) < 4 else
                 [lines.fill("hand.scan.count", {"<n>": len(whys), "<why>": "; ".join(list(dict.fromkeys(whys))[:3])})])
        out.append(lines.fill("hand.scan.unread", {"<finds>": lines.Shown("; ".join(shown))}))
    if scan.why:
        out.append(lines.fill("hand.scan.not-run", {"<why>": scan.why}))
    return out


def _ha_first_look(ctx):
    """§2.4's first look, before anything has moved: (the paths this handoff would stage as they stand, the finds nobody has
    answered for). Where it cannot be made nothing is asked here, since the second look comes right before the commit."""
    takes, hits = [], []
    try:
        takes = ctx.host.handoff_stage(ctx.root, ctx.declared, _ha_hidden(ctx), only_look=True)["staged"]
        hits = ctx.scan.look(ctx.root, takes, ctx.sb.index_ahead(ctx.root, takes))
    except (ctx.host.not_run, OSError) as e:
        if ctx.host.signal_of(e) is not None:
            raise
        ctx.scan.why = _ha_error(ctx.host, ctx.lines, e)
    return takes, hits


def _ha_stopped(ctx, out, takes, hits, switch=None, staged=None, about=()):
    """*Stop*, whose handoff ends as a decline does: the consent entry acted, the declared paths recorded as declined, and §4.1's
    *Stopped at the scan* row over <hits>, what is still to be found of what the question named, with the commands that bring
    <takes> to origin once it is taken out, or is no secret: <switch>, a line that brings the checkout to the handoff's branch,
    None where it stands there, the commit and, where there is an origin, the push. <staged>: the question came right before
    the commit, so the paths are staged on that branch, as {path: the blob there} says; each that the question was <about>, or
    whose name is a find, is taken out of the index again, where any later commit would take it along, save one that somebody
    has staged anew since. A new file whose own name holds what looks like a secret stands in no command, NAME in its place,
    since a command would show it."""
    lines, state, root = ctx.lines, ctx.host.state, ctx.root
    title, takes = "", takes or ctx.declared
    try:
        with open(ctx.given["message_file"], encoding="utf-8", errors="replace") as fh:
            title = ctx.host.look.through(fh.readline().strip())[0]
    except (KeyError, OSError):
        pass
    lift = _lift(ctx) if switch else None
    blind = lines.fill("hand.secret.unread", {"<why>": ctx.scan.why}) if ctx.scan.why else ""  # with finds: what stands open beside them
    where = lines.placeholder("hand.secret.stopped", "<written")
    folder = [p for p in takes if os.path.isdir(os.path.join(root, p)) and not os.path.islink(os.path.join(root, p))]
    named, loose, error = [p for p in takes if ctx.host.look.name(p) != p], [], None
    try:
        named = [p for p in named if ctx.sb.blob(root, "HEAD", p) is None]
        now = ctx.host.staged_entries(root, list(staged or ()))
        loose = [p for p, e in now.items() if (p in about or p in named) and (e and e[1]) == staged[p]]
        if loose:
            ctx.sb.git(root, "restore", "--staged", "--", *[":(literal)" + p for p in loose])
    except (ctx.host.not_run, OSError) as e:
        if ctx.host.signal_of(e) is not None:
            raise
        loose, error = [], _ha_error(ctx.host, lines, e)  # the row says then that all of them are staged
    takes, name = [p for p in takes if p not in named], ["NAME"] * bool(named)
    v = {"<SPECS_PATH>": root, "<branch>": out["branch"], "<current>": out["head"], "<default>": ctx.default,
         "<finds>": lines.Shown(lines.joined(ctx.scan.words(hits), blind if hits else "", sep="; ")) if hits else None,
         lines.placeholder("hand.secret.stopped", "<: "): 0 if hits else 2 if ctx.scan.why else 1, where: 0 if staged is None else 2 if loose else 1, "<why>": ctx.scan.why,
         **{lines.placeholder("hand.secret.stopped", x): 1 if named else 0 for x in ("<take it", "< | , once")}, "<files>": lines.AsIs("; ".join(map(ctx.scan.shown, named))),
         "<the lift>": lines.AsIs(lift.text) if lift else None, "<the switch>": lines.AsIs(switch) if switch else None,
         "<path list>": [lines.shell_paths(takes + name), lines.pathspecs([p for p in takes if p not in folder] + name)],
         "<title>": lines.sq_path(title or "NOISSUE Add the documents"),
         "<the push>": lines.AsIs(lines.fill("hand.secret.push", {"<SPECS_PATH>": root, "<branch>": out["branch"]}))
         if (out.get("remote") or (ctx.rec or {}).get("remote") or "origin") not in ("none", "kept") else None}  # kept: commit only was asked for

    def close(rec):
        consent = dict(rec.get("handoff_consent") or {})
        entry = dict(consent.get(ctx.label or "") or {}, acted=True, at=time.strftime(state.STAMP, time.gmtime()))
        entry.pop("look", None)
        entry["declined"] = list(dict.fromkeys(list(entry.get("declined") or []) + state.add_declined(rec, ctx.declared)))
        rec["handoff_consent"] = dict(consent, **{ctx.label or "": entry})
    error = _ha_save(ctx, close) or error
    return _ha_out(**dict(out, row="stopped", print=list(ctx.notes) + [lines.fill("hand.secret.stopped", v)], acted=True, error=error or out.get("error")))


def _ha_acted(ctx):
    """The handoff's handoff_consent entry under its label marked acted, its at the stamp of this call: the mark every
    outcome of handoff act's own follows, so the run's end prints its Stopped before the handoff ran line only for an
    answer 1 -- an answer the run did not close with --not-run -- that no act call acted on [M4] (specs-git.py
    _owed_lines)."""
    def mark(rec):
        consent = dict(rec.get("handoff_consent") or {})
        entry = dict(consent.get(ctx.label or "") or {})
        entry.update(acted=True, at=time.strftime(ctx.host.state.STAMP, time.gmtime()))
        entry.pop("look", None)
        consent[ctx.label or ""] = entry
        rec["handoff_consent"] = consent
    ctx.acted = True
    return _ha_save(ctx, mark)


def _ha_record(ctx, branch, how):
    """The branch the handoff stands on, recorded in the record's handoff_branches -- {label, branch, how, prefix, at},
    replacing an entry of the same label -- once the call stands on it."""
    def put(rec):
        label = ctx.label or ""
        keep = [e for e in rec.get("handoff_branches") or [] if not (isinstance(e, dict) and e.get("label") == label)]
        rec["handoff_branches"] = keep + [{"label": label, "branch": branch, "how": how, "prefix": ctx.prefix,
                                           "at": time.strftime(ctx.host.state.STAMP, time.gmtime())}]
    return _ha_save(ctx, put)


def _ha_recorded(ctx, branch, how):
    """_ha_record, and, where the disk refuses that record, hand.record.refused added to the lines the call prints
    before its row's line (ctx.notes): no later require-on-main of the run can read <branch> as the run's own, so the
    run runs each of them by hand (phase-handoff §2.2's *Where the script runs the handoff*, §3.3 row B); and
    ctx.unrecorded set to the reason, so a next naming handoff pr -- which reads the branch and its outcome from that
    record, and would refuse the call -- names no call (_ha_pr_call). The reason, or None."""
    why = _ha_record(ctx, branch, how)
    if why is not None:
        ctx.notes.append(ctx.lines.fill("hand.record.refused", {"<branch>": branch, "<the reason>": why}))
        ctx.unrecorded = why
    return why


def _ha_first(text):
    """The first line of <text> that is not blank, or the empty string."""
    return next((x.strip() for x in (text or "").splitlines() if x.strip()), "")


class _ActStopped(Exception):
    """A failure handoff act met past its consent check and before its move (R-AC), raised by _ha_read and carried to
    _ha_act's one handler, which returns §4.1's Gate failed row for it; <cause> the failure itself."""

    def __init__(self, cause):
        super().__init__(str(cause))
        self.cause = cause


def _ha_read(fn, *args, **kw):
    """One step handoff act takes before its move -- a read, the intended name's test, the gate, the open-run test --:
    <fn>(*args, **kw), any failure of it raised as _ActStopped, which _ha_act turns into §4.1's Gate failed row (R-AC).
    Every such step is called through here, so a step called otherwise fails the call (exit 2), as the per-step checks
    hact_stopped_* hold."""
    try:
        return fn(*args, **kw)
    except Exception as e:
        raise _ActStopped(e)


def _ha_error(host, lines, e):
    """The <the first line of its error> of a failure handoff act met before its move (hand.act.stopped): <e>'s first
    line that is not blank, read through redact_text, opened with its type's name where it is no NotRun, and each
    character that keeps it from being a printable value escaped (_hr_printable)."""
    first = _ha_first(host.redact_text(str(e)))
    if not isinstance(e, host.not_run):
        first = type(e).__name__ + (": " + first if first else "")
    return _hr_printable(lines, first or type(e).__name__)


def _ha_gate(ctx, notice):
    """phase-handoff §2.1's gate, read for the run's record: (the lines that set the flag, its Gate failed line) where
    it fails, else None -- blocked first, the notice re-emitted (the G0 block the record holds, else one rendered now
    on a repository); then misrooted from any source (_misrooted: the record, --misrooted-stdin <notice>, or the
    environment comparison), its notice repeated; then SPECS_PATH unset, no repository there, and a .git directory
    that is not writable, in that order (host.gate). Sets ctx.top."""
    host, lines, rec = ctx.host, ctx.lines, ctx.rec
    g = host.gate(ctx.root, notices=False)
    ctx.top = g["top"]
    if rec.get("specs_git") == "blocked":
        block = rec.get("guard_block")
        if not block and g["state"] in ("pass", "read-only"):
            block = host.g0_block(ctx.root, rec.get("default"))
        return ([block] if block else []), lines.fill("hand.gate.blocked", {
            "<that notice's first line>": _ha_first(block) or "specs_git: blocked"})
    misrooted = _misrooted(host, ctx.root, rec, notice)
    if misrooted is not None:
        first = next((x.strip() for x in misrooted if x.strip()), "specs_git: misrooted")
        return list(misrooted), lines.fill("hand.gate.misrooted", {"<that notice's first line>": first})
    shown = lines.AsIs(lines.shown_path(ctx.root))
    if g["state"] == "unset":
        return [], lines.PH_T["hand.gate.unset"]
    if g["state"] == "not-a-repo":
        return [], lines.fill("hand.gate.not-a-repo", {"<SPECS_PATH>": shown})
    if g["state"] == "read-only":
        return [], lines.fill("hand.gate.read-only", {"<SPECS_PATH>": shown})
    return None


def _ha_cut_at(ctx, head):
    """§2.2's *Where a new branch is cut*, read before any move: (at, stacked, orphan) -- at None for a cut at HEAD,
    else <default-ref>; stacked the Stacked clause's facts where the cut is at HEAD on purpose; orphan whether HEAD's
    branch shares no commit with <default-ref>, where a refused cut there takes no cut at HEAD in its place. At HEAD,
    unstacked, where HEAD is the default branch or a branch the plugin does not manage (G2) and holds no commit of the
    user's that <default-ref> lacks (_ha_own, whose answer is left in ctx.own, None on a plugin branch). On any other branch:
    at <default-ref>, untested, orphan, where it shares no commit with <default-ref> in a complete clone (merge-base
    HEAD <default-ref> exiting 1, the clone not shallow); else the three-dot test over the declared paths and the
    inputs read (host.handoff_diff, --fork), at HEAD stacked where it differs -- {from, path}, the first path it names
    -- or where it could not run -- {from, why}, the reason it gave -- and at <default-ref> where it does not."""
    host, sb, root = ctx.host, ctx.sb, ctx.root
    ctx.own = None
    if head == ctx.default or not host.branch_key(head, [])["plugin_branch"]:
        ctx.own = _ha_own(ctx)[0]
        if ctx.own == []:
            return None, None, False
    mb = sb.git(root, "merge-base", "HEAD", ctx.ref, check=False) if ctx.ref else None
    if mb is not None and mb.returncode == 1 and not _is_shallow(host, root):
        return ctx.ref, None, True  # an orphan HEAD: no pull request opens from a stack on it
    try:
        got = host.handoff_diff(root, list(dict.fromkeys(ctx.declared + ctx.inputs)), ctx.ref or "", True)
    except (host.not_run, OSError) as e:
        return None, {"from": head, "why": _ha_first(host.redact_text(str(e))) or type(e).__name__}, False
    if got["differ"]:
        return None, {"from": head, "path": got["paths"][0]}, False
    return ctx.ref, None, False


def _ha_own(ctx):
    """The commits HEAD holds that <default-ref> lacks, newest first, those left out that are session-file commits, as
    _ha_republish tests one, which are the plugin's: (them, None, how many were left out), or (None, why, 0) where they cannot be
    read, which no caller takes for none -- as in a shallow clone that holds no commit the two share. [] on a HEAD with no
    commit. Read once for <ctx>."""
    if "own_read" not in ctx.__dict__:
        sb, root = ctx.sb, ctx.root
        with _no_lazy_fetch():
            try:
                if sb.rev(root, "HEAD") is None:
                    ctx.own_read = [], None, 0
                elif not ctx.ref or sb.rev(root, ctx.ref) is None:
                    ctx.own_read = None, "%s names no commit here" % (ctx.ref or "the default branch"), 0
                else:
                    ahead = sb.text(sb.git(root, "rev-list", "HEAD", "--not", ctx.ref)).split()
                    own = _not_session(sb, root, ahead)
                    ctx.own_read = own, None, len(ahead) - len(own)
                    if own and _is_shallow(ctx.host, root) and sb.git(root, "merge-base", "HEAD", ctx.ref, check=False).returncode == 1:
                        ctx.own_read = None, "this clone is shallow and holds no commit the two share", 0
            except (ctx.host.not_run, OSError) as e:
                ctx.own_read = None, _ha_first(ctx.host.redact_text(str(e))) or type(e).__name__, 0
    return ctx.own_read


def _not_session(sb, root, commits):
    """Those of <commits>, in their order, that are no session-file commit as specs-repo-git §4 step 5's push-scope tests
    one: one parent, and every path a session file, at least one. One diff-tree for all of them: it names each commit that
    has one parent and changed a path, then the paths, and says nothing of any other, a merge and a first commit included."""
    if not commits:
        return []
    files, at, known = {}, None, set(commits)
    for field in sb.nul_list(sb.git(root, "diff-tree", "--stdin", "-r", "-z", "--name-only", "--no-renames",
                                    data="".join(c + "\n" for c in commits).encode())):
        if field in known:
            at = field
        else:
            files.setdefault(at, []).append(field)
    return [c for c in commits if not files.get(c) or not all(sb.classify(f) for f in files[c])]


def _shown_commits(ctx, commits):
    """<commits> as a line names them, joined by "; ": each its short name and its subject, whatever the user's configuration
    adds to a log, a credential a URL in the subject holds stripped and each character that keeps it from being a printable
    value escaped, since a subject is any text. A Shown."""
    lines, sb = ctx.lines, ctx.sb
    return lines.Shown("; ".join(lines.shown_path(ctx.host.redact_text(sb.text(sb.git(
        ctx.root, "log", "-1", "--no-color", "--no-show-signature", "--format=%h %s", c)))) for c in commits))


def _first_commits(ctx, commits):
    """<commits> as a line names them (_shown_commits), the first eight, then hand.more; None where there are none to name, or
    they could not be read."""
    if not commits:
        return None
    more = "; " + ctx.lines.fill("hand.more", {"<n>": len(commits) - 8}) if len(commits) > 8 else ""
    return ctx.lines.Shown(_shown_commits(ctx, commits[:8]) + more)


def _ha_held(ctx, name, remote):
    """The commits refs/heads/<name>, a branch the handoff goes on from, holds that neither <default-ref> nor origin's copy of
    it does, newest first, less each session-file commit (_not_session): (them, None), or (None, why) where they cannot be read,
    which no caller takes for none. A push of the branch carries them, whoever made them: a deliverable an earlier handoff
    could not push, a commit the user made there, or one of theirs the branch was cut on. [] where <remote> is none, since
    nothing is pushed, and where only origin has the branch. Where the clone's copy of origin's branch would leave some out,
    origin is asked at which commit it has the branch now (_ha_origin_holds), since a branch deleted there keeps its copy here;
    with <remote> unreachable that copy is what there is."""
    sb, root = ctx.sb, ctx.root
    with _no_lazy_fetch():
        try:
            if remote not in ("origin", "unreachable") or sb.rev(root, "refs/heads/" + name) is None:
                return [], None

            def lacked(*refs):
                nots = [r for r in refs if r and sb.rev(root, r)]
                args = ["refs/heads/" + name] + (["--not"] + nots if nots else [])
                return _not_session(sb, root, sb.text(sb.git(root, "rev-list", *args)).split())
            theirs = sb.rev(root, "refs/remotes/origin/" + name)
            held = lacked(ctx.ref, theirs)
            if remote == "origin" and theirs and held != lacked(ctx.ref):
                now = _ha_origin_holds(ctx, name)
                if now is None:
                    return None, "origin did not say at which commit it has the branch"
                if now and sb.rev(root, now + "^{commit}") is None:
                    return None, "origin has the branch at a commit this clone has not fetched"
                held = lacked(ctx.ref, now)
            return held, None
        except (ctx.host.not_run, OSError) as e:
            return None, _ha_first(ctx.host.redact_text(str(e))) or type(e).__name__


def _ha_cut(sb, root, name, at):
    """§2.2's cut of <name> at <at>, <default-ref>, or at HEAD where <at> is None: switch --no-track -c, which writes
    no upstream into .git/config, whatever branch.autoSetupMerge says, so a read-only config refuses nothing."""
    return sb.git(root, *(["switch", "--no-track", "-c", name] + ([at] if at else [])), check=False)


def _ha_way(ctx, name, how, at):
    """The command by which a person brings the checkout onto <name> as this handoff would have (rule 3's switch, or the cut at
    <at>), for a line that gives them the rest to do."""
    here = ctx.sb.rev(ctx.root, "refs/heads/" + name)
    tid = "hand.secret.switch.cut" if how != "reuse" else "hand.secret.switch" if here else "hand.secret.switch.origin"
    return ctx.lines.fill(tid, {"<SPECS_PATH>": ctx.root, "<branch>": name, "<default-ref>": at})


def _ha_stacked(ctx, stacked):
    """§4.1's Stacked on another branch clause for <stacked>: its form by what it holds -- the path the branch
    changed, git's refusal of the cut at <default-ref>, or why the test could not run -- the user's own commits named, where
    the branch is the default one or one the plugin does not manage (ctx.own)."""
    lines = ctx.lines
    alt = lines.placeholder("hand.stacked", "<it changed")
    if "path" in stacked:
        k, v = 0, {"<path>": stacked["path"]}
    elif "refused" in stacked:
        k, v = 1, {"<default-ref>": ctx.ref, "<git's first line>": stacked["refused"]}
    else:
        k, v = 2, {"<why>": stacked["why"]}
    with _no_lazy_fetch():
        v["<commits>"] = _first_commits(ctx, ctx.own)
    return lines.fill("hand.stacked", dict(v, **{"<HEAD's branch>": stacked["from"], alt: k}))


def _ha_copy_clauses(ctx, copies):
    """§4.1's Untracked default copy clause for each of <copies>, each opening "; ": §2.2's words, the path shown, and
    single-quoted in the rm beneath it, "<SPECS_PATH>" the resolved path, double-quoted (B78's form)."""
    return [ctx.lines.joined("; ", _render(ctx, "rom.stop.default-copy", {"<path>": p})) for p in copies]


def _ha_listed(ctx, r, target):
    """The paths git's refusal <r> of the switch onto <target> lists as files it would overwrite, resolved against the
    known set -- the paths dirty here (a change to a tracked one against HEAD, staged or not, and an untracked one no
    ignore rule hides; in session-branch mode not the session files, which the lift takes and puts back) that <target>
    changes against HEAD -- each kept where a line of git's opening with a tab names it, so no path is taken out of
    git's words alone. A path a filter driver applies to is changed where git names it, since git ran the filter first. Sorted; none where git named no file, or a read fails."""
    host, sb, root = ctx.host, ctx.sb, ctx.root
    said = {x[1:] for x in r.stderr.decode("utf-8", "surrogateescape").splitlines() if x.startswith("\t")}
    if not said:
        return []
    try:
        with _no_lazy_fetch():
            changed, _untold = _changed(host, root, "HEAD", [])
            dirty = set(changed) | _names(host, root, "ls-files", "--others", "--exclude-standard", "-z")
            moves = _names(host, root, "diff", "--name-only", "-z", "--no-renames", "HEAD", target)
    except (_Unread, host.not_run, OSError):
        return []
    if _mode(ctx)[0] == "on":
        dirty = {p for p in dirty if not sb.classify(p) or sb.linked(root, p)}
    return sorted(p for p in dirty & moves if p in said)


def _ha_switch_refused(ctx, branch, head, why, listed=(), copies=()):
    """§4.1's Switch refused line: git's first line <why> (or the lift's line), the paths git listed (<listed>) less
    the copies the Untracked default copy clause names, up to eight shown and joined by ", ", hand.more after them
    where more are left -- the slot's empty alternative where none is left -- then what to do: the branch's pull request
    merged or closed, only where a file of the user's or the run's stands in the way (<listed>, <copies>); else the
    worktree that has the branch checked out (_held), read only then; else what stopped the switch put right -- and each
    copy's clause (<copies>) before the period its sentences end in."""
    lines = ctx.lines
    shown = [p for p in listed if p not in copies]
    alt = lines.placeholder("hand.switch.refused", "<, naming")
    v = {"<branch>": branch, "<git's first line>": why, "<current>": head, "<default>": ctx.default,
         alt: 0 if shown else 1}
    if shown:
        more = len(shown) - 8
        v["<paths>"] = lines.Shown(", ".join(lines.shown_path(p) for p in shown[:8])
                                   + (", " + lines.fill("hand.more", {"<n>": more}) if more > 0 else ""))
    held = None if listed or copies else _held(ctx, branch)
    v[lines.placeholder("hand.switch.refused", "<Merge")] = (
        0 if listed or copies else 3 if held is None else 1 if held[0] == "held" else 2)
    if held:
        v["<worktree>"] = held[1]
    text = _render(ctx, "hand.switch.refused", v)
    return lines.joined(text, *_ha_copy_clauses(ctx, copies), stop=True)


# seconds: §2.5's push, as the script runs it, the same as forge.py's own: a branch with pictures, or a slow line, takes longer
# than the session files a start and an end push, whose cap stays at 60 (specs-git.py's CAP), since the next run makes theirs again.
PUSH_CAP = 300
# §2.5's *A push refused for access*: the words of git's error that say this identity may not write to origin.
_ACCESS = re.compile(r"Permission denied|Permission to \S+ denied|denied to |(?:returned error|HTTP)[: ]+403\b"
                     r"|\b403 Forbidden")


def _ha_beneath(ctx, line, paths, hooked=()):
    """§4.1's committed paths beneath the line: each shown, two spaces in, the first eight and hand.more after them; then
    the paths a commit hook added (<hooked>), marked so, the first eight of them and hand.more, so that no long list of the
    run's own hides that there are any; hand.in-commit above them where <line> names a command, so that none reads as a part
    of it. What looks like a secret in a name is left out."""
    lines = ctx.lines
    out = [lines.PH_T["hand.in-commit"]] if paths and lines.parted(line)[1] else []
    for listed, form in ((paths, "<path>"), (hooked, "hand.hook-path")):
        out += ["  " + lines.fill(form, {"<path>": ctx.host.look.name(p)}) for p in listed[:8]]
        out += ["  " + lines.fill("hand.more", {"<n>": len(listed) - 8})] if len(listed) > 8 else []
    return out


def _ha_hidden(ctx):
    """§2.3 step 4's read of the rules that hide a declared path [M7]: ignored, as the gates make it; where it fails,
    no rule, each such path then unaccounted, as before step 4 staged one."""
    def read(root, paths):
        try:
            return ignored(ctx.host, root, paths)
        except ctx.host.not_run:
            return {}
    return read


def _ha_push(ctx, branch, options=(), none_taken=None):
    """§2.5's push as the script runs it: a fetch of <default>, capped at FETCH_CAP, its exit and output never read --
    origin's <default> may have moved since the run's last fetch, and git, holding none of the commits origin names, would
    then send the whole history -- and push -u origin refs/heads/<branch>, capped at PUSH_CAP, with GIT_NO_LAZY_FETCH as the call
    found it, its exit status the outcome -- (pushed, None) on 0; (failed, hand.push.capped) where the cap ended it;
    (refused, the first line holding _ACCESS's words, or that it is not shown) where all it printed holds them, read raw; what is
    given back only through sb.said and redact_text; else (failed,
    the first line opening !, error: or fatal:, in any case -- a rejection's ! [rejected] line where git prints one
    -- or the first line where none does). A non-fast-forward rejection is one more failure: nothing more is fetched, or
    pulled, merged or pushed again (PH §1 rule 4). A signal that ends either (git_bounded raising, the harness
    stopping the call) is read from refs/remotes/origin/<branch>: (pushed, None) where it names refs/heads/<branch>'s
    commit, the push having landed, else (failed, the error's text, "git push ended by signal <n>", or "git fetch …") -- so the call goes
    on to its JSON past its first write (§2.5's *Where the script runs the push*). A push git ended by a signal of its
    own, as SIGPIPE ends one, is judged by what origin holds (_ha_origin_holds, else refs/remotes/origin/<branch>):
    (pushed, None) where that is our commit, else (failed, "git push ended by signal <n>"). <options>, §2.6.2's push options: where
    git says, in the words <none_taken>, that origin takes none, the push is made once more without them. ctx.push_said:
    what a push that landed printed, as git printed it, never shown so; None where a signal ended it. ctx.push_apart: whether
    git gave a ref's own refusal, a line opening !, and origin, asked then (_ha_origin_holds), has <branch> at a commit
    <branch> here does not hold: the push is refused until that is merged in. Git's words are not read for it, since they
    are translated. ctx.push_asked: whether the push that was read last carried <options>."""
    ctx.push_said, ctx.push_apart, ctx.push_asked = None, False, bool(options)
    host, sb, lines = ctx.host, ctx.sb, ctx.lines
    with _as_called(ctx):
        try:
            if ctx.default:
                sb.git_bounded(ctx.root, FETCH_CAP, "fetch", "--no-tags", "origin", "+refs/heads/%s:refs/remotes/origin/%s" % ((ctx.default,) * 2))
            was, ours = (sb.rev(ctx.root, r + branch) for r in ("refs/remotes/origin/", "refs/heads/"))  # as it is pushed
            full = "refs/heads/" + branch  # git refuses the plain name beside a tag of it
            p = sb.git_bounded(ctx.root, PUSH_CAP, "push", "-u", "origin", full, *options)
            if options and p.returncode not in (0, 124) and none_taken.encode() in (p.stderr or b""):
                ctx.push_asked = False
                p = sb.git_bounded(ctx.root, PUSH_CAP, "push", "-u", "origin", full)
        except host.not_run as e:
            with _no_lazy_fetch():
                landed = sb.rev(ctx.root, "refs/remotes/origin/" + branch)
                ours = sb.rev(ctx.root, "refs/heads/" + branch)
            return ("pushed", None) if landed and landed == ours else ("failed", _ha_first(str(e)) or "git push")
    if p.returncode < 0:  # git ended by a signal of its own: the exit says nothing about what origin took
        with _as_called(ctx):
            seen = _ha_origin_holds(ctx, branch)
            if seen is None:
                seen = sb.rev(ctx.root, "refs/remotes/origin/" + branch) or ""
            ours = sb.rev(ctx.root, "refs/heads/" + branch)
        return ("pushed", None) if ours and seen == ours else ("failed", "git push ended by signal %d" % -p.returncode)
    if p.returncode == 0:
        if ours and was != ours:  # git moves no ref the clone's refspecs leave out, one §6.2 fetched among them, and makes none
            sb.git(ctx.root, "update-ref", "refs/remotes/origin/" + branch, ours, was or "", check=False)  # not one git moved
        ctx.push_said = b"\n".join((p.stderr or b"", p.stdout or b"")).decode("utf-8", "replace")
        return "pushed", None
    if p.returncode == 124:
        return "failed", lines.PH_T["hand.push.capped"]
    raw = b"\n".join((p.stderr or b"", p.stdout or b"")).decode("utf-8", "replace")
    said = [_hr_printable(lines, x.strip()) for x in host.redact_text(sb.said(p)).splitlines() if x.strip()]
    # The outcome is read off all that was printed, save where a program could not even be run, which a shell words alike:
    # there, off what may be shown, which holds no shell's line.
    access = next((x for x in said if _ACCESS.search(x)), None)
    if access or _ACCESS.search(raw) and not (getattr(p, "ran", None) and p.ran.ours):
        return "refused", access or "access was refused; the words it came with can hold a command line, so they are not shown"
    why = next((x for x in said if x.startswith("!")), None) or next((x for x in said if x.lower().startswith(("error:", "fatal:"))), None)
    if why and why.startswith("!"):
        with _as_called(ctx):
            theirs = _ha_origin_holds(ctx, branch)
        with _no_lazy_fetch():
            ctx.push_apart = bool(theirs) and not sb.is_ancestor(ctx.root, theirs, "refs/heads/" + branch)
    return "failed", why or (said[0] if said else "git exited %d" % p.returncode)


def _ha_origin_holds(ctx, branch):
    """The commit origin's <branch> names now, asked of origin (ls-remote, capped at LS_REMOTE_CAP): "" where origin has
    no such branch, None where that could not be read."""
    ref = "refs/heads/" + branch
    try:
        r = ctx.sb.git_bounded(ctx.root, LS_REMOTE_CAP, "ls-remote", "--exit-code", "--heads", "origin", ref)
    except ctx.host.not_run:
        return None
    if r.returncode == 2:
        return ""
    found = [x.split("\t")[0] for x in r.stdout.decode("utf-8", "replace").splitlines() if x.split("\t")[1:] == [ref]]
    return found[0] if r.returncode == 0 and found else None


def _texts(title, body):
    """What tells one title and body of a pull request from others, as the run wrote them."""
    return hashlib.sha256((title.strip() + "\0" + body.replace("\r", "").strip()).encode("utf-8", "surrogateescape")).hexdigest()


def _ha_push_asking(ctx, branch):
    """_ha_push on a GitLab origin the consent step found, the merge request asked for in the push itself (§2.6.2): the
    commit message's first line its title, the run's body file its text, <default> its target, by the options forge.py's plan
    makes, each looked through for passwords first (host.look, §2.7). (outcome, reason, asked), asked what its answer read in the server's words, for handoff pr and for act's JSON:
    {forge, request, note, new}. Where no options could be made, the plain push. The person's lines on what was taken out go
    into ctx.notes where the push carried the two and its answer names an open request; where it names none, they stand in
    asked's left_out, for handoff pr, which can find one."""
    forge, look = ctx.host.forge(), ctx.host.look
    try:
        with open(ctx.given["message_file"], encoding="utf-8") as fh:
            given = fh.readline(), forge.read(ctx.given["body_file"])
        title, *of_title = look.through(given[0].strip())
        body, *of_body = look.through(given[1])
        with _as_called(ctx):
            plan = forge.plan(ctx.root, branch, ctx.default, title, body)
    except (forge.Stop, OSError, ValueError):
        return _ha_push(ctx, branch) + (None,)
    was = {k: os.environ.get(k) for k in ("LC_ALL", "LANGUAGE")}
    os.environ.update(LC_ALL="C", LANGUAGE="")  # git's own words are read: NO_OPTIONS, and that nothing was new
    try:
        outcome, reason = _ha_push(ctx, branch, [x for o in plan["options"] for x in ("-o", o)], forge.NO_OPTIONS)
    finally:
        for k, v in was.items():
            os.environ.pop(k, None) if v is None else os.environ.update({k: v})
    if outcome != "pushed":
        return outcome, reason, None
    carried = ctx.push_asked and any(o.startswith("merge_request.description=") for o in plan["options"])
    said = [x for x in (look.line("title", *of_title), look.line("pull-request", *of_body)) if x] if carried else []
    if ctx.push_said is None:
        return "pushed", None, {"forge": "gitlab", "request": None, "new": None, "note": "the push was ended before the server's answer was read",
                                **({"left_out": said} if said else {})}
    got = forge.answer(ctx.root, plan, ctx.push_said)
    asked = {k: got[k] for k in ("forge", "request", "note", "new")}
    if (got["request"] or {}).get("open"):
        ctx.notes += said
        ctx.texts = _texts(*given) if carried and not got["request"].get("existed") else None  # for handoff pr, which can be given others
    elif said:
        asked["left_out"] = said
    return "pushed", None, asked


def _ha_switch_back(ctx, name, head):
    """§2.3's *Nothing staged*, for a branch this run cut: the switch back to <head>, §2.2's noted branch -- in
    session-branch mode inside lift and put-back (_session_of, rom.repair.session-not-run) -- then branch -d <name>,
    never -D; with GIT_NO_LAZY_FETCH as the call found it. (form, git's first line): 0, removed (a -d that exits 0 and
    then cannot write .git/config removed it all the same); 1, kept, git refusing the -d; 2, the switch back refused,
    or skipped by a lift, its lift found line in git's place, the run left on <name>."""
    sb, host, root = ctx.sb, ctx.host, ctx.root

    def back():
        return sb.git(root, "switch", head, check=False)

    with _as_called(ctx):
        sess = _session_of(ctx, "rom.repair.session-not-run")
        moved, r = (True, back()) if sess is None else sess.wrap(back)
        if not moved:
            return 2, r
        if r.returncode != 0:
            return 2, host.first_line(r, error=True)
        d = sb.git(root, "branch", "-d", name, check=False)
    if d.returncode != 0:
        return 1, host.first_line(d, error=True)
    return 0, None


_PLACES = ("default", "branch-unmerged", "changed-after-cut", "behind", "unplaced")  # hand.nothing's second alternation


def _ha_place(ctx):
    """§2.3's two tests over the declared paths on the branch the run now stands on (host.handoff_diff, read with
    GIT_NO_LAZY_FETCH=1): (default, None) where the working tree differs in none of them from <default-ref>, an unread
    path counting as differing; (branch-unmerged, None) where diff --quiet <default-ref>...HEAD finds one; otherwise
    (behind, None) on <default> itself, and (changed-after-cut, None) on any other branch -- or (unplaced, the reason)
    where a symbolic link stands in every one's place, no such path being in either test, or where either test could not run, and is read as passing neither."""
    host, root = ctx.host, ctx.root
    paths = [p for p in ctx.declared if host.sb.link_on(root, posixpath.normpath(p)) is None]
    if not paths:
        return "unplaced", "a symbolic link stands in its place"
    with _no_lazy_fetch():
        try:
            if not host.handoff_diff(root, paths, ctx.ref or "", False)["differ"]:
                return "default", None
            if host.handoff_diff(root, paths, ctx.ref or "", True)["differ"]:
                return "branch-unmerged", None
            return ("behind" if host.head_branch(root) == ctx.default else "changed-after-cut"), None
        except (host.not_run, OSError) as e:
            return "unplaced", _ha_first(host.redact_text(str(e))) or type(e).__name__


def _ha_republish(ctx, name, remote):
    """§2.3's re-publish test for a reused branch: where <remote> is origin or unreachable, the commits
    refs/heads/<name> holds that <default-ref> lacks and that origin's copy of the branch lacks too --
    refs/remotes/origin/<name> where it exists, which §2.2 rule 1 counted for a branch rule 3 or 4 reused -- that are
    not session-file commits as specs-repo-git §4 step 5's push-scope tests one (one parent, and every path a session
    file, at least one). Read with GIT_NO_LAZY_FETCH=1; none where <remote> is none, or a read fails."""
    sb, root = ctx.sb, ctx.root
    if remote not in ("origin", "unreachable") or not ctx.ref:
        return []
    with _no_lazy_fetch():
        try:
            nots = [ctx.ref] + (["refs/remotes/origin/" + name] if sb.rev(root, "refs/remotes/origin/" + name) else [])
            return _not_session(sb, root, sb.text(sb.git(root, "rev-list", "refs/heads/" + name, "--not", *nots)).split())
        except (ctx.host.not_run, OSError):
            return []


def _ha_pr_call(ctx, branch, mode, line=None):
    """next: the handoff pr call that runs §2.6 for <branch> in <mode> -- new after a push, earlier and reused for
    §2.6's *An earlier session's push* and *A reused branch with no pull request* -- as one line of shell words, every
    value quoted, this call's --specs, --command, --started and --label= carried; the run adds the title and the body
    file (§2.7), which the script never writes. line: for those two cases, <line>, §2.3's Nothing to commit line with
    its clauses, which the run prints, with §2.6's could-not-be-checked clause, where that call exits other than 0 or
    is never made (§2.6's *Where handoff pr exits other than 0*); null after a push. reason: null -- save where the
    disk refused the record of <branch> (ctx.unrecorded, _ha_recorded), which handoff pr reads its branch and its
    outcome from: there run and timeout_ms are null, the call never made, and reason is hand.pr.unrecorded, the
    <reason> of the line the run prints for it (§2.2's *Where the disk refuses that record*)."""
    if getattr(ctx, "unrecorded", None):
        return {"run": None, "timeout_ms": None, "line": line, "reason": ctx.lines.PH_T["hand.pr.unrecorded"]}
    parts = ["--specs", ctx.root, "handoff", "pr", "--command", ctx.command]
    parts += ["--started", ctx.started] if ctx.started else []
    parts += ["--branch", branch, "--mode", mode]
    parts += ["--label=" + ctx.label] if ctx.label is not None else []
    return {"run": " ".join(["python3", shlex.quote(ctx.host.script)] + [shlex.quote(p) for p in parts]),
            "timeout_ms": GATE_TIMEOUT_MS, "line": line, "reason": None}


def _ha_outcome(ctx, fields):
    """<fields> -- row, sha, paths, hook_paths, clauses, line, nothing_at -- written into the run's record, on its handoff_branches
    entry for the handoff's label, beside the branch: what handoff pr's line carries. None, or the reason the record
    could not be saved -- the call's error then, and its next naming no handoff pr call, which reads that outcome: run
    and timeout_ms null and reason hand.pr.outcome-unrecorded (§2.2's *Where the disk refuses that record of its
    outcome*)."""
    def put(rec):
        for e in rec.get("handoff_branches") or []:
            if isinstance(e, dict) and e.get("label") == (ctx.label or ""):
                e.update(fields)
    return _ha_save(ctx, put)


def _ha_finish(ctx, done, created, refused, hidden=()):
    """phase-handoff §2.3 to §2.5 on the branch the handoff stands on, in the act call that reached it (§2.2's *Where
    the script runs the handoff*), <done> the JSON so far, <created> whether the call cut that branch, <refused>
    whether git refused its cut at <default-ref>. §2.3's stage (host.handoff_stage, the declared paths, an ignored
    one staged with add -f [M7], _ha_hidden), with GIT_NO_LAZY_FETCH as the call found it -- where it cannot run, or
    git refuses its update-index, Gate failed (hand.gate.failed, hand.stage.not-run or hand.stage.refused, which
    names the branch), the branch left as it stands, *Nothing staged* never run; then, where the cut was refused, the Untracked default copy clauses, the copies read now
    (_default_copies at <default-ref>), so a deliverable §2.3 staged is tracked and never named. Where it staged a
    path, §2.4's second look (ctx.scan): a find nobody has answered for is returned as the question, what the call has done by
    then saved for the call that brings its answer (_ha_asked; <hidden>, the declared paths an ignore rule hid as that one
    staged them), and where something stands open, or that save fails, the handoff ends as on Stop (_ha_stopped); then §2.4's
    commit (host.handoff_commit, the run's message file): where it cannot run, or git or a hook refuses
    it, Commit failed. A commit, or a reused branch's commits to re-publish (_ha_republish), goes to §2.5: remote kept, where the
    user said a commit and no more, Committed only; none, No remote; unreachable, Origin unreachable, the push to run later in its line; origin, the push (_ha_push) --
    pushed, which prints no row and names handoff pr --mode new in next (no call where the disk refused the branch's
    record, _ha_pr_call, or its outcome's, _ha_outcome); refused, Push refused for access; failed,
    Push failed. Nothing to commit and nothing to re-publish: a branch the call cut is left by the switch back and
    branch -d (_ha_switch_back), then §2.3's two tests (_ha_place) on the branch the run stands on; where the branch
    was reused, origin holds it, and remote is origin, B78's two cases name handoff pr in next and print no row --
    earlier where the caller found the effect started, else reused where the deliverable sits on the branch unmerged
    -- otherwise hand.nothing is the line. Each row's line carries §4.1's clauses before the period its sentences end in, in *Where
    the appended clauses go*'s order: Branch name substituted (never where the branch was removed), Stacked and
    Untracked default copy (never on Nothing to commit or Gate failed, which leave nothing this run committed or
    staged on the branch), Commits of a reused branch (only on a row whose push carries them, _ha_held), Reused unfetched (its before-you-push form on Origin
    unreachable), Ignored declaration, Declaration unaccounted for and Record unreadable, each path escaped (§2.3);
    the paths the commit carried beneath it, those a commit hook added marked. The outcome -- row, sha, paths, hook_paths,
    clauses, and, for B78's two cases, the
    Nothing to commit line, which next carries as line too -- is recorded beside the branch (_ha_outcome), for
    handoff pr."""
    host, sb, lines, root = ctx.host, ctx.sb, ctx.lines, ctx.root
    name, head, how = done["branch"], done["head"], done["how"]
    remote = done.get("remote") or (ctx.rec or {}).get("remote") or "origin"
    kept = remote == "kept"  # the user wants a commit and no push: what an origin that does not answer leaves, and no failure
    reach = "unreachable" if kept else remote
    stacked = list(done.get("clauses") or [])
    subst = ([lines.fill("hand.substituted.open" if ctx.free else "hand.substituted",
                         {"<intended>": done["intended"], "<actual>": name})]
             if done.get("substituted") else [])
    held, unread = _ha_held(ctx, name, reach) if how == "reuse" else ([], None)  # before this run commits there
    probed = (((ctx.rec or {}).get("handoff_consent") or {}).get(ctx.label or "") or {}).get("probed") if kept else remote
    unfetched = how == "reuse" and (probed == "unreachable" or done.get("noted") == "fetch-failed")
    st, why = None, None
    with _as_called(ctx):
        try:
            st = host.handoff_stage(root, ctx.declared, _ha_hidden(ctx))
        except (host.not_run, OSError) as e:
            why = _ha_first(host.redact_text(str(e))) or type(e).__name__
    copies = _ha_copy_clauses(ctx, _default_copies(ctx, ctx.ref)) if refused else []  # once §2.3 has staged (R-Y)
    st = st or {"staged": [], "unaccounted": [], "unreadable": [], "ignored": [], "ignored_error": None, "error": None}
    err = st.get("ignored_error")
    hidden = [dict(e, staged=err is None) for e in st.get("ignored") or []] + list(hidden)  # one that is staged by now is hidden no more

    def clauses_for(row, branch, removed=False):  # Stacked and the copies where this run committed or staged
        out = ([] if removed else list(subst)) + ([] if row in ("nothing", "gate-failed") else stacked + copies)
        if held != [] and row not in ("nothing", "gate-failed", "commit-failed"):
            out.append(lines.fill("hand.held", {"<branch>": name, "<commits>": _first_commits(ctx, held), "<why>": unread,
                                                lines.placeholder("hand.held", "<this branch"): 1 if held is None else 0}))
        if unfetched:
            out.append(lines.fill("hand.unfetched", {"<branch>": name, "<default>": ctx.default, lines.placeholder(
                "hand.unfetched", "< before"): 0 if row in ("unreachable", "commit-only") else 1}))
        for e in hidden:
            v = {"<rule>": lines.Shown(lines.shown_path(e["rule"])), "<path>": e["path"],
                 lines.placeholder("hand.ignored", "<this run"): 0 if err is None else 1}
            if err is not None:
                v.update({"<git's first line>": err, "<branch>": branch})
            out.append(lines.fill("hand.ignored", v))
        out += [lines.fill("hand.unaccounted", {"<path>": p, "<branch>": branch}) for p in st["unaccounted"]]
        out += [lines.fill("hand.unreadable", {"<record>": lines.Shown(lines.shown_path(x))})
                for x in st["unreadable"]]
        return out

    hooked = []  # the paths the commit carries that a hook of the repository added to it

    def end(row, line, clauses, paths=(), record_line=None, asked=None, **more):
        whole = lines.joined(line, *clauses, stop=True) if line is not None else None
        printed = list(ctx.notes) + ([whole] + _ha_beneath(ctx, whole, list(paths), hooked) if whole is not None else [])
        error = _ha_outcome(ctx, {"row": row, "sha": more.get("sha"), "paths": list(paths), "hook_paths": list(hooked), "clauses": clauses,
                                  "line": record_line, "nothing_at": more.get("nothing_at"), "asked": asked,
                                  **({"texts": ctx.texts} if getattr(ctx, "texts", None) else {})})
        if error is not None and (more.get("next") or {}).get("run"):  # pr reads that outcome: name no call (§2.2)
            more["next"] = dict(more["next"], run=None, timeout_ms=None, reason=lines.PH_T["hand.pr.outcome-unrecorded"])
        out = dict(done, row=row, print=printed, clauses=clauses, paths=list(paths), hook_paths=list(hooked), unaccounted=st["unaccounted"],
                   unreadable=st["unreadable"], ignored=hidden, error=error or done.get("error"), asked=asked, **more)
        return _ha_out(**out)

    def gate(tid, slot, text):
        reason = lines.fill(tid, {slot: text, "<branch>": name})
        return end("gate-failed", lines.fill("hand.gate.failed", {"<reason>": reason}), clauses_for("gate-failed", name))

    if why is not None:  # §2.3: the staging could not run
        return gate("hand.stage.not-run", "<the first line of its stderr>", why)
    if st.get("error"):  # git refused step 3's update-index: nothing staged, and *Nothing staged* never runs
        return gate("hand.stage.refused", "<git's first line>", st["error"])

    def publish(sha, paths, committed):
        v = {"<sha7>": (sha or "")[:7], "<branch>": name}
        if kept:
            return end("commit-only", _render(ctx, "hand.remote.kept", v), clauses_for("commit-only", name), paths,
                       sha=sha, committed=committed)
        if remote == "none":
            return end("no-remote", _render(ctx, "hand.remote.none", v), clauses_for("no-remote", name), paths,
                       sha=sha, committed=committed)
        if remote == "unreachable":
            return end("unreachable", _render(ctx, "hand.remote.unreachable", v), clauses_for("unreachable", name),
                       paths, sha=sha, committed=committed)
        consent = ((ctx.rec or {}).get("handoff_consent") or {}).get(ctx.label or "") or {}
        asked = None
        if consent.get("forge") == "gitlab" and ctx.given.get("body_file") and ctx.default:
            outcome, reason, asked = _ha_push_asking(ctx, name)
        else:
            outcome, reason = _ha_push(ctx, name)
        if outcome == "pushed":
            gone = (ctx.rec or {}).get("origin_gone")
            if gone:  # origin has it again
                _mark(ctx, origin_gone=[ref for ref in gone if ref not in ("refs/heads/" + name, "refs/remotes/origin/" + name)])
            return end("pushed", None, clauses_for("pushed", name), paths, sha=sha, committed=committed, pushed=True, asked=asked,
                       next=_ha_pr_call(ctx, name, "new"))
        if outcome == "refused":
            return end("push-refused", _render(ctx, "hand.push.refused", dict(v, **{"<git's first error line>": reason})),
                       clauses_for("push-refused", name), paths, sha=sha, committed=committed)
        return end("push-failed", _render(ctx, "hand.push.failed", dict(v, **{
            "<reason>": reason, lines.placeholder("hand.push.failed", "<Origin's"): 0 if ctx.push_apart else 1})),
                   clauses_for("push-failed", name), paths, sha=sha, committed=committed)

    commit = None
    try:
        with _as_called(ctx):
            entries = host.staged_entries(root, ctx.declared) if st["staged"] else {}
    except (host.not_run, OSError) as e:
        return gate("hand.stage.not-run", "<the first line of its stderr>", _ha_first(host.redact_text(str(e))) or type(e).__name__)
    found = []

    def passes(some):  # whether nothing is to be asked, and nothing stands open, over what a commit of <some> holds
        found[:] = ctx.scan.look(root, list(some), host.index_of(root, some), some)
        return not found and not ctx.scan.open

    def stop():  # §2.4's question, or the end that *Stop* gives, the paths staged on the branch
        try:
            stood = {p: e and e[1] for p, e in host.staged_entries(root, ctx.declared).items()} if st["staged"] else None
        except (host.not_run, OSError) as e:
            if host.signal_of(e) is not None:
                raise
            stood = {}
        about = ctx.scan.named or ()
        if ctx.scan.open:  # as before the move
            return _ha_stopped(ctx, done, st["staged"], found, staged=stood, about=about)
        error = _ha_asked(ctx, done=dict(done), created=created, refused=refused, hidden=hidden, free=ctx.free, staged=stood)
        if error is None:
            return _ha_out(**dict(done, ask=_ha_ask(ctx, found), print=list(ctx.notes), acted=False))
        return _ha_stopped(ctx, dict(done, error=error), st["staged"], found, staged=stood, about=about)  # the answer would find nothing to go on from

    if not passes(entries):
        return stop()
    if st["staged"]:
        with _as_called(ctx):
            try:
                commit = host.handoff_commit(root, ctx.declared, ctx.given.get("message_file") or "", entries, passes)
            except (host.not_run, OSError) as e:
                commit = {"status": "failed", "error": _ha_first(host.redact_text(str(e))) or type(e).__name__}
        if commit["status"] == "unlooked":
            return stop()
        if commit["status"] == "failed":
            return end("commit-failed", lines.fill("hand.commit.failed", {
                "<the first line of git's error or the hook's output>": commit["error"], "<branch>": name}),
                clauses_for("commit-failed", name))
    if commit is not None and commit["status"] == "committed":
        ctx.notes += commit["left_out"] + _ha_lines_of_scan(ctx)
        carried = set(commit["paths"])
        hooked += [p for p in commit["hook_paths"] if p not in st["staged"]]
        return publish(commit["sha"], [p for p in st["staged"] if p in carried], True)
    # §2.3's *Nothing staged*: nothing to commit
    if created and done.get("moved"):
        form, git_line = _ha_switch_back(ctx, name, head)
        current = name if form == 2 else head
    else:
        form, git_line, current = 3, None, name
        if how == "reuse" and _ha_republish(ctx, name, reach):
            return publish(sb.rev(root, "refs/heads/" + name), [], False)
    place, failed = _ha_place(ctx)
    clauses = clauses_for("nothing", current, removed=form == 0)
    v = {"<branch>": name, lines.placeholder("hand.nothing", "<, which"): form, "<default>": ctx.default,
         "<current>": current, lines.placeholder("hand.nothing", "<is already"): _PLACES.index(place),
         "<default-ref>": ctx.ref}
    if git_line is not None:
        v["<git's first line>"] = git_line
    if failed is not None:
        v["<the first line of its stderr>"] = failed
    line = lines.fill("hand.nothing", v)
    if how == "reuse" and remote == "origin" and sb.rev(root, "refs/remotes/origin/" + name):
        mode = "earlier" if ctx.effect_started else "reused" if place == "branch-unmerged" else None
        if mode is not None:  # §2.6's B78 cases: handoff pr prints the row
            recorded = lines.joined(line, *clauses, stop=True)
            return end("nothing", None, clauses, record_line=recorded, nothing_at=place,
                       next=_ha_pr_call(ctx, name, mode, recorded))
    return end("nothing", line, clauses, nothing_at=place)


def handoff_act(host, root, command, started, prefix, folder=None, keyless=None, label=None, recorded=None,
                effect_started=False, declared=(), inputs=(), given=None, misrooted_notice=None, ended=(), secret=None, answers=None):
    """phase-handoff §2's handoff-to-main for the run of this session and <command> whose record <started> names, on
    the specs tree at <root> (SPECS_PATH as set, "" meaning unset), for a handoff of <prefix> and <folder> (or
    <keyless>) under <label>, its declared deliverable paths <declared> and the inputs the run read <inputs>: run only
    on the answer 1 that handoff answer recorded in that record's handoff_consent entry for <label>, else NotRun (a
    usage error, PH §1 rule 7), before anything is read. In order, its first half: §2.1's gate (_ha_gate), its failure
    §4.1's Gate failed row after the notice that set a flag; HEAD's test -- a detached HEAD, or a name outside §3.2's
    safe class, refused as a run carrying blocked is, naming no branch (the G0 block rendered now); §2.2's rules 1 to
    4 (resolve_branch, the record's keys, <recorded> -- the branch an earlier session settled, which the CLI takes only
    with <effect_started> -- tested first, the consent step's remote carried, so no ls-remote where it was not origin, and else one for all the names);
    where the branch settled is HEAD's, no move and no question about one; otherwise, for a cut, where it is cut (_ha_cut_at),
    then §2.4's first look for secrets (_ha_first_look), whose finds are returned as a question (kind secret, _ha_ask), nothing
    moved and acted left false, its answer this call again with <secret> and <answers> (_Scan); then others_open (kind moving, <the move> hand.switch.move, its answer call this call with cumulative --ended
    stamps, _ha_call) -- its question returned, nothing moved and acted left false, where it finds a run that no stamp
    names (*The move asks first*). Every one of those reads runs with GIT_NO_LAZY_FETCH=1. Once the consent check has
    passed, every failure before the move -- a read that fails, an intended name outside §3.2's safe class, anything
    that fails after an answer to the moving question ended a protection -- is an outcome of its own (R-AC): the
    consent entry marked acted, then §4.1's Gate failed row, its reason hand.act.stopped naming the failure's first
    line, redacted and escaped, exit 0. Then the handoff's consent entry marked acted (_ha_acted), before every outcome
    of its own -- the gate's or HEAD's refusal, such a failure, and the move or git's refusal of it -- and the move,
    with GIT_NO_LAZY_FETCH as the call found it, in session-branch mode inside lift and put-back (_session_of,
    rom.repair.session-not-run): rule 3's switch, switch <branch>, or switch --no-track -c <branch> refs/remotes/origin/<branch>
    where only origin's ref exists, git's refusal §4.1's Switch refused row (_ha_switch_refused: the paths it listed,
    each copy holding <default-ref>'s bytes that the branch's ref holds); or the cut (_ha_cut), at <default-ref> or
    HEAD, a refusal at <default-ref> cut at HEAD instead, stacked, the Untracked default copy clause for each copy still
    untracked when the line prints, read once §2.3 has staged (_ha_finish) -- save from an orphan HEAD, whose refused
    cut at <default-ref> is cut nowhere else -- and a refusal with no cut left to fall back to §4.1's Gate failed row
    (hand.cut.refused). A lift that skips the move is the Switch refused row, the lift's line in git's place. Once on
    the branch -- moved there, or HEAD's already -- the record's handoff_branches gains it (_ha_record), and the call
    goes on past the move (_ha_finish): §2.3's stage, §2.4's commit and §2.5's push, or §2.3's *Nothing staged*, the
    row's line, and handoff pr in next where §2.6 runs. Every line it prints, and next's line, takes §4.1's prefix of a
    producer that offers more than one handoff where <label> is set (_ha_labelled). Returns _ha_out's fields; error
    where the record could not be saved, the call going on. Past its acted mark it exits 0, a signal during §2.5's push
    among its outcomes (_ha_push), save where a failure it did not foresee, or a signal outside its push, ends it past
    that mark (§2.2: the run's Gate failed line then says it stopped part-way)."""
    scan = _Scan(host, secret, answers, declared)
    out = _ha_labelled(host.lines, _ha_act(host, root, command, started, prefix, folder, keyless, label, recorded,
                                           effect_started, declared, inputs, given, misrooted_notice, ended, scan), label)
    if out["ask"] is None:  # the handoff has ended: so has the use of its answers
        for left in {scan.folder, answers if answers and not _DIGEST.match(answers) else None} - {None}:
            forget_answers(left)
    return out


def _ha_labelled(lines, out, label):
    """<out>, a handoff act or a handoff pr JSON, its print lines, and its next's line where it holds one, given §4.1's
    prefix of a producer that offers more than one handoff where <label> is set (lines.labelled, which rewrites only a
    line opening "Phase handoff: "); every other line and field as it stands."""
    out["print"] = [lines.labelled(x, label) for x in out.get("print") or []]
    if isinstance(out.get("next"), dict) and isinstance(out["next"].get("line"), str):
        out["next"] = dict(out["next"], line=lines.labelled(out["next"]["line"], label))
    return out


def _ha_act(host, root, command, started, prefix, folder, keyless, label, recorded, effect_started, declared, inputs,
            given, misrooted_notice, ended, scan):
    """handoff_act's body: its JSON, before _ha_labelled gives its lines a labelled handoff's prefix."""
    lines, state, sb = host.lines, host.state, host.sb
    session = state.session_id()
    rec = state.find(session, command, started)[1] or {}
    entry = (rec.get("handoff_consent") or {}).get(label or "")
    if not isinstance(entry, dict) or entry.get("answer") != 1:
        raise host.not_run("usage: handoff act runs only on the answer 1 that handoff answer recorded for this "
                           "handoff's --label; present the consent choice and record its answer first "
                           "(workflows-core:phase-handoff §1 rule 7)")
    ctx = types.SimpleNamespace(
        host=host, sb=sb, lines=lines, root=root, command=command, started=started, rec=rec, session=session,
        prefix=prefix, folder=folder, keyless=keyless, label=label, recorded=recorded, effect_started=effect_started,
        declared=list(declared), inputs=list(inputs), given=dict(given or {}), notes=[], read_only=False, scan=scan, ended=list(ended), free=False,
        lazy=os.environ.get("GIT_NO_LAZY_FETCH"), acted=False, top=None, default=None, ref=None, values={})
    base = {"label": label, "remote": entry.get("remote"), "noted": entry.get("noted")}

    def refuse(row, notices, line, **more):
        error = _ha_acted(ctx)
        return _ha_out(row=row, print=list(ctx.notes) + list(notices) + [line], acted=True, error=error,
                       **dict(base, **more))

    try:  # R-AC: past the consent check, every failure before the move is an outcome, the Gate failed row
        with _no_lazy_fetch():
            failed = _ha_read(_ha_gate, ctx, misrooted_notice)
            if failed is not None:
                return refuse("gate-failed", *failed)
            d = ({k: rec.get(k) for k in ("default", "default_ref")} if rec.get("default")
                 else _ha_read(host.resolve_default, root, False))
            ctx.default, ctx.ref = d["default"], d["default_ref"]
            ctx.values = {"<default>": ctx.default, "<default-ref>": ctx.ref}
            head = _ha_read(host.head_branch, root)
            if head is None:  # §2.2: a HEAD a command may not name counts as detached, refused as blocked is
                block = _ha_read(host.g0_block, root, ctx.default)
                return refuse("gate-failed", [block], lines.fill("hand.gate.blocked", {
                    "<that notice's first line>": _ha_first(block)}))
            if ctx.default is None:  # nothing to cut a branch from, or to aim a pull request at
                return refuse("gate-failed", [], lines.PH_T["hand.gate.no-default"])
            _ha_read(host.refuse_links, root, ctx.declared)
            held = entry.get("look") if isinstance(entry.get("look"), dict) else {}
            scan.named = held.get("named")
            if held and scan.said is None and not (scan.folder or scan.digest):  # act called anew, as after a compaction: the question stands
                scan.open, scan.folder = True, held.get("answers")
            if isinstance(held.get("done"), dict) and held["done"].get("branch") == head:  # the answer to the question before the commit
                ctx.free, done = held.get("free", False), dict(held["done"], ask=None)
                if scan.said == "stop":
                    staged = _ha_read(host.handoff_stage, root, ctx.declared, _ha_hidden(ctx), only_look=True)["staged"]
                    about = scan.named or ()
                    return _ha_stopped(ctx, done, staged, scan.look(root, staged), staged=held.get("staged") or {}, about=about)
                done["error"] = _ha_acted(ctx) or done.get("error")
                return _ha_finish(ctx, done, held.get("created"), held.get("refused"), held.get("hidden") or ())
            intended = _ha_read(intended_name, host, root, prefix, folder, keyless)
            got = _ha_read(resolve_branch, host, root, prefix, folder, keyless,
                           [k for k in rec.get("keys") or [] if k], recorded=recorded,
                           remote=entry.get("probed") or base["remote"] or rec.get("remote") or "origin", default_ref=ctx.ref, now=True)
            name, how = got["name"], got["how"]
            ctx.free = got.get("free", False)
            out = dict(base, branch=name, intended=intended, how=how, substituted=got["substituted"], head=head)
            stay = name == head  # the branch settled is HEAD's: nothing moves, nothing is asked
            if not stay:
                at, stacked, orphan = (None, None, False) if how == "reuse" else _ha_read(_ha_cut_at, ctx, head)
                _ha_read(_mode, ctx)  # read before the move, so a failure of it is the Gate failed row, nothing moved
                move = {"command": command, "the move": lines.fill("hand.switch.move", {"<branch>": name}),
                        "call": lambda stamps: _ha_call(ctx, stamps), "timeout_ms": GATE_TIMEOUT_MS}
            takes, hits = _ha_first_look(ctx)
            if scan.said == "stop" or scan.open:
                return _ha_stopped(ctx, out, takes, hits, None if stay else _ha_way(ctx, name, how, at))
            if hits:
                _ha_asked(ctx)
                return _ha_out(ask=_ha_ask(ctx, hits), **out)
            if not stay:
                ask = _ha_read(others_open, host, ctx.top, session, started, list(ended), move)[0]
                if ask is not None:
                    _ha_asked(ctx) if scan.folder else None
                    return _ha_out(ask=ask, **out)
            error = _ha_acted(ctx)  # the handoff's own outcome follows: mark it before the move
    except _ActStopped as e:  # a read that failed, a name outside the safe class, a failure after an ended protection
        return refuse("gate-failed", [], lines.fill("hand.gate.failed", {"<reason>": lines.fill("hand.act.stopped", {
            "<the first line of its error>": _ha_error(host, lines, e.cause)})}))
    if stay:
        error = _ha_recorded(ctx, name, how) or error
        return _ha_finish(ctx, dict(out, acted=True, error=error), False, False)

    def go():
        if how == "reuse":
            local = sb.rev(root, "refs/heads/" + name)
            args = ["switch", name] if local else ["switch", "--no-track", "-c", name, "refs/remotes/origin/" + name]
            return "refs/heads/" + name if local else "refs/remotes/origin/" + name, sb.git(root, *args, check=False), None
        r = _ha_cut(sb, root, name, at)
        if r.returncode == 0 or at is None or orphan:  # an orphan HEAD: no stack on it, git's refusal the outcome
            return at, r, None
        return None, _ha_cut(sb, root, name, None), host.first_line(r, error=True)  # refused at <default-ref>

    with _as_called(ctx):
        sess = _session_of(ctx, "rom.repair.session-not-run")
        moved, result = (True, go()) if sess is None else sess.wrap(go)
    done = dict(out, acted=True, error=error)
    if not moved:  # a second unpreserved skipped the move: refused as a failed switch is
        return _ha_out(row="switch-refused", print=list(ctx.notes) + [_ha_switch_refused(ctx, name, head, result)],
                       **done)
    target, r, first = result
    if r.returncode != 0:
        why = host.first_line(r, error=True)
        if how == "reuse":
            with _no_lazy_fetch():
                listed = _ha_listed(ctx, r, target)
            line = _ha_switch_refused(ctx, name, head, why, listed, _default_copies(ctx, target))
            return _ha_out(row="switch-refused", print=list(ctx.notes) + [line], **done)
        return _ha_out(row="gate-failed", print=list(ctx.notes) + [lines.fill("hand.cut.refused", {
            "<branch>": name, "<git's first line>": why})], **done)
    clauses = []
    if how != "reuse":
        if first is not None:  # git refused the cut at <default-ref>: cut at HEAD, stacked; the copies once staged
            stacked = {"from": head, "refused": first}
            done["cut_at"] = "head"
            clauses = [_ha_stacked(ctx, stacked)]  # each copy's clause follows, read after §2.3's stage (_ha_finish)
        else:
            done["cut_at"] = "default-ref" if at else "head"
            clauses = [_ha_stacked(ctx, stacked)] if stacked else []
    done.update(moved=True, stacked=stacked if how != "reuse" else None, clauses=clauses)
    done["error"] = _ha_recorded(ctx, name, how) or done["error"]
    return _ha_finish(ctx, done, how != "reuse", first is not None)


# --- phase-handoff §2.6's pull request, as the script runs it: handoff_pr (*Where the script runs §2.6*) ------------

_PR_STATES = ("OPEN", "CLOSED", "MERGED")
# §4.1's <downstream-clause>, by the class the consent step recorded: the two gated arrays share one clause.
_DOWNSTREAM = {"gated-stopping": "gated", "gated-fallback": "gated", "advisory": "advisory", "unread": "unread"}


def _hr_out(**kw):
    """handoff pr's JSON: row -- pr-opened, pr-existed or pr-not-opened, §4.1's row it reached, or nothing where its
    line is the Nothing to commit line handoff act recorded (§2.6's two cases); pr and url, the pull request the line
    names, else null; print, the lines to print."""
    out = {"row": None, "pr": None, "url": None, "print": []}
    out.update(kw)
    return out


def _hr_printable(lines, text):
    """<text>, a line gh printed, with each character that keeps it from being a printable value written as its \\u
    escape, as shown_path writes one, so it cannot break the line it is quoted in."""
    return lines.AsIs("".join("\\u%04x" % ord(c) if lines._unprintable(c) else c for c in text))


def _hr_gh(ctx, *args):
    """One gh call, capped at GH_CAP with GH_PROMPT_DISABLED=1: (its CompletedProcess, None) where it exits 0; else
    (None, the reason) -- hand.pr.capped where the cap ended it; its first error line, read through redact_text (the
    stderr's first line, else the stdout's; bounded.py's where no gh is installed); hand.pr.unread where it printed
    nothing."""
    host, lines = ctx.host, ctx.lines
    r = host.run_capped(GH_CAP, ["gh"] + list(args), {"GH_PROMPT_DISABLED": "1"})
    if r.returncode == 0:
        return r, None
    if r.returncode == 124:
        return None, lines.PH_T["hand.pr.capped"]
    said = (_ha_first(host.redact_text((r.stderr or b"").decode("utf-8", "replace")))
            or _ha_first(host.redact_text((r.stdout or b"").decode("utf-8", "replace"))))
    return None, (_hr_printable(lines, said) if said else lines.PH_T["hand.pr.unread"])


def _hr_valid(p):
    """Whether <p> is one pull request as the probe asks gh for it: number an int, state OPEN, CLOSED or MERGED, url
    and headRefOid strings."""
    return (isinstance(p, dict) and isinstance(p.get("number"), int) and not isinstance(p.get("number"), bool)
            and p.get("state") in _PR_STATES and isinstance(p.get("url"), str)
            and isinstance(p.get("headRefOid"), str))


def _hr_probe(ctx, slug, branch, commit):
    """§2.6's probe, B78's: gh pr list -R <slug> --head <branch> --state all --limit 100 --json
    number,state,url,headRefOid,isCrossRepository. (the pull requests it lists, those from a fork aside (_own_prs), None), or (None, the reason) where it cannot answer --
    the call failed (_hr_gh), printed no list of pull requests (hand.pr.unread), or a full one (_full, hand.pr.full), save
    where one of the repository's own in it has <commit>, the one this run pushed or origin holds, as its head."""
    r, why = _hr_gh(ctx, "pr", "list", "-R", slug, "--head", branch, "--state", "all", "--limit",
                    str(PR_LIMIT), "--json", "number,state,url,headRefOid,isCrossRepository")
    if r is None:
        return None, why
    try:
        listed = json.loads(r.stdout.decode("utf-8"))
    except ValueError:
        listed = None
    got = _own_prs(listed)
    if got is None or not all(_hr_valid(p) for p in got):
        return None, ctx.lines.PH_T["hand.pr.unread"]
    if _full(listed) and not any(commit and p["headRefOid"] == commit for p in got):
        return None, ctx.lines.PH_T["hand.pr.full"]
    return got, None


# A pull request's URL as gh gives one: a host, a port of its own at most, the owner and the repository, its number; no
# user, so no credential.
_PR_URL = re.compile(r"https?://[A-Za-z0-9.-]+(?::[0-9]+)?/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+/pull/([0-9]+)")


def _hr_confirm(ctx, slug, branch, commit, n):
    """The pull request <n>, which gh pr create named under another host or repository than origin's -- one renamed or
    transferred since the clone was made, or served on a port of its own -- asked for in <slug>, origin's: gh pr view <n>
    -R <slug> --json url,headRefName,headRefOid. (n, its URL, None) only where its head is <branch> at <commit>, what
    this run pushed or origin holds, so another pull request is never taken for it; else (None, None, the reason,
    hand.pr.unconfirmed), a call that failed among them. Nothing gh printed is in it but that URL, held to _PR_URL."""
    r = _hr_gh(ctx, "pr", "view", str(n), "-R", slug, "--json", "url,headRefName,headRefOid")[0]
    try:
        got = json.loads(r.stdout.decode("utf-8")) if r is not None else None
    except ValueError:
        got = None
    if (isinstance(got, dict) and commit and got.get("headRefName") == branch and got.get("headRefOid") == commit
            and isinstance(got.get("url"), str)):
        m = _PR_URL.fullmatch(got["url"])
        if m and int(m.group(1)) == n:
            return n, got["url"], None
    return None, None, ctx.lines.fill("hand.pr.unconfirmed", {"<n>": n})


def _hr_create(ctx, forge, branch, commit):
    """§2.6's open: gh auth status, then gh pr create -R <forge's owner_repo> --base <default> --head <branch> --title
    <ctx.title> --body-file <ctx.body_file>, _hr_looked's two, each in an argument list. (number, url, None),
    the pull request the last line it prints names -- only where that line is https://<host>/<owner>/<repo>/pull/<n>
    for <forge>'s host and slug, compared without regard to case, or, where it names another, the one _hr_confirm finds
    to be of <branch> at <commit> -- or (None, None, the reason): a call failed (_hr_gh), it printed no such line
    (hand.pr.no-url), or that one is not confirmed."""
    r, why = _hr_gh(ctx, "auth", "status")
    if r is None:
        return None, None, why
    r, why = _hr_gh(ctx, "pr", "create", "-R", forge["owner_repo"], "--base", ctx.default, "--head", branch,
                    "--title", ctx.title, "--body-file", ctx.body_file)
    if r is None:
        return None, None, why
    said = [x.strip() for x in r.stdout.decode("utf-8", "replace").splitlines() if x.strip()]
    m = re.fullmatch(r"https?://([^/\s]+)/([^/\s]+/[^/\s]+)/pull/([0-9]+)", said[-1]) if said else None
    if m is None:
        return None, None, ctx.lines.PH_T["hand.pr.no-url"]
    if m.group(1).lower() != (forge.get("host") or "").lower() or m.group(2).lower() != (forge.get("slug") or "").lower():
        return _hr_confirm(ctx, forge["owner_repo"], branch, commit, int(m.group(3)))
    return int(m.group(3)), said[-1], None


def _hr_looked(ctx, title, body_file):
    """The title and the body file as they go out, looked through for passwords (host.look, §2.7), into ctx.title and
    ctx.body_file, and the person's lines: ctx.sent for a pull request that was opened, a line for each of the two, and
    ctx.draft for one a person opens with them. <body_file> stays as it is: where something was taken out, the body goes
    into a file of its own, ctx.own, beside it or else in the system's folder for such files; a pull request that was opened
    needs it no more. Where neither takes one, ctx.unwritten says why: gh is handed nothing then, for what was found would go out."""
    look, own = ctx.host.look, None
    title, of_title, no_title = look.through(title)
    try:
        with open(body_file, "rb") as fh:
            body = fh.read().decode("utf-8", "surrogateescape")
    except OSError as e:
        kept, of_body, no_body, unwritten = None, {}, "its file cannot be read: %s" % type(e).__name__, None
    else:
        kept, of_body, no_body = look.through(body)
        own, unwritten = (None, None) if kept == body else _hr_own(kept, os.path.dirname(os.path.abspath(body_file)))
    ctx.title, ctx.body_file, ctx.own, ctx.unwritten = title, own or body_file, own, unwritten
    ctx.sent = [x for x in (look.line("title", of_title, no_title), look.line("pull-request", of_body, no_body)) if x]
    gone = [of_title] + [of_body] * (unwritten is None)
    both = {k: sum(of.get(k, 0) for of in gone) for of in gone for k in of}
    unread = next((w for w in (no_body, no_title) if w is not None), None)
    ctx.draft = [x for x in (
        look.line("draft", both), unread is not None and look.line("draft", {}, unread), unwritten is not None and ctx.lines.fill(
            "hand.look.kept", {"<body-path>": ctx.lines.AsIs(ctx.lines.shown_path(body_file)), "<reason>": unwritten})) if x]


def _hr_own(text, beside):
    """(a new file that holds <text>, None), in the folder <beside> or the system's own for such files; (None, the kind of the
    error) where neither takes it."""
    for folder in (beside, None):
        path = None
        try:
            fd, path = tempfile.mkstemp(prefix="dw-handoff-body-", dir=folder)
            with os.fdopen(fd, "wb") as fh:
                fh.write(text.encode("utf-8", "surrogateescape"))
            return path, None
        except OSError as e:
            _hr_unlink(path)
            why = type(e).__name__
    return None, why


def _hr_other_texts(sent, title, body_file):
    """Whether <title> and what <body_file> holds are others than those _texts gave <sent> for; not where the file cannot be read."""
    try:
        with open(body_file, "rb") as fh:
            return _texts(title, fh.read().decode("utf-8", "surrogateescape")) != sent
    except OSError:
        return False


def _hr_unlink(path):
    if path is not None:
        with contextlib.suppress(OSError):
            os.unlink(path)


def handoff_pr(host, root, command, started, branch, mode, title, body_file, label=None, misrooted_notice=None):
    """phase-handoff §2.6 as the script runs it (*Where the script runs §2.6*), for the run of this session and
    <command> whose record <started> names, in the repository at <root> where handoff act ran: <branch> the branch the
    record's handoff_branches entry for <label> holds, and <mode> one the row act recorded there names -- new beside
    pushed, earlier and reused beside a recorded Nothing to commit line -- else NotRun (a usage error), as for an entry
    or a consent class the record lacks; nothing is read before. Under misrooted (_misrooted: the record,
    <misrooted_notice>, or the environment comparison) no gh is called: the notice, then the line of a probe that cannot
    answer, its reason hand.pr.misrooted. Otherwise owner-repo's slug test (host.owner_repo_of) -- none, no gh called,
    the probe cannot answer, hand.pr.no-target -- then B78's probe (_hr_probe), in every mode: one open -- new and
    earlier, PR already existed; reused, act's line unchanged; none open, in earlier and reused, one whose headRefOid is
    refs/remotes/origin/<branch>'s commit, closed or merged, left as it is, act's line with hand.pr.closed appended,
    and each listed with another head named (hand.pr.other-head) -- after it, or after the row the open reaches where
    none has that head; otherwise the open (_hr_create), <title> and <body_file> handed to gh without what looks like a
    password (_hr_looked), a line saying so: Committed, pushed, PR opened, or PR not opened, whose text names the same two. The probe that cannot answer: in new and earlier, PR not opened; in reused,
    act's line with hand.pr.unchecked and no §4.2 text. Every row's line carries act's recorded clauses before the
    period its sentences end in, §2.6's appends after them, and its <downstream-clause> from the consent step's class (_DOWNSTREAM;
    gated's not-opened form on PR not opened); on new, the paths act's commit carried beneath it; PR not opened in its
    no-default form where the consent step noted no-default, then §4.2's text (hand.nogh.*, the same form). Every line
    it prints takes §4.1's prefix of a producer that offers more than one handoff where <label> is set (_ha_labelled).
    Where the row leaves a pull request to merge or to open -- every one but a closed or merged one left as it is, and
    none under misrooted; on a GitLab origin (§2.6.2) with the number and address of a merge request whose state nothing
    says too, and with neither where the request was merged or closed and the row names the page that opens another -- the branch is recorded for /workflows-core:after-merge (host.record_opened), a record that
    could not be written being one line, hand.pr.not-recorded, and never a change to the row; in reused, which pushed
    nothing, a probe that cannot answer keeps the number a record of the same commit already held. The record's head is the
    commit act's entry names, on new, else the one refs/remotes/origin/<branch> does. And hand.pr.after-merge is
    the last line printed. It moves and commits nothing and writes nothing in the run's record; its writes are gh pr
    create's, that record and a body file without what was taken out of the run's, which stays where a printed line names it. Returns _hr_out's fields."""
    return _ha_labelled(host.lines, _hr_pr(host, root, command, started, branch, mode, title, body_file, label,
                                           misrooted_notice), label)


def _hr_pr(host, root, command, started, branch, mode, title, body_file, label, misrooted_notice):
    """handoff_pr's body: its JSON, before _ha_labelled gives its lines a labelled handoff's prefix."""
    lines, state, sb = host.lines, host.state, host.sb
    session = state.session_id()
    rec = state.find(session, command, started)[1] or {}
    key = label or ""
    entry = next((e for e in rec.get("handoff_branches") or [] if isinstance(e, dict) and e.get("label") == key), None)
    consent = (rec.get("handoff_consent") or {}).get(key)
    if entry is None or not isinstance(consent, dict):
        raise host.not_run("usage: handoff pr: no handoff act call of this run stands on a branch for that --label; "
                           "run the next handoff act returned (workflows-core:phase-handoff §2.6)")
    if entry.get("branch") != branch:
        raise host.not_run("usage: handoff pr: --branch is not the branch handoff act recorded for that --label; run "
                           "the next handoff act returned (workflows-core:phase-handoff §2.6)")
    if (entry.get("row") != ("pushed" if mode == "new" else "nothing")
            or (mode != "new" and not isinstance(entry.get("line"), str))):
        raise host.not_run("usage: handoff pr: --mode %s does not name the row handoff act recorded for that --label; "
                           "run the next handoff act returned (workflows-core:phase-handoff §2.6)" % mode)
    cls = _DOWNSTREAM.get(consent.get("class"))
    if cls is None:
        raise host.not_run("usage: handoff pr: the consent step recorded no class for that --label "
                           "(workflows-core:phase-handoff §4.3)")
    d = ({k: rec.get(k) for k in ("default", "default_ref")} if rec.get("default")
         else host.resolve_default(root, False))
    ctx = types.SimpleNamespace(host=host, sb=sb, lines=lines, root=root, default=d["default"], ref=d["default_ref"],
                                values={"<default>": d["default"], "<default-ref>": d["default_ref"]},
                                read_only=False, title=title, body_file=body_file)
    noted = consent.get("noted") == "no-default"
    clauses = [c for c in entry.get("clauses") or [] if isinstance(c, str)]
    carried = [[p for p in entry.get(k) or [] if isinstance(p, str)] for k in ("paths", "hook_paths")]
    recorded = entry.get("line")
    v = {"<branch>": branch, "<default>": ctx.default}
    notes = []

    def downstream(not_opened=False):
        return lines.PH_T["hand.downstream." + cls + (".not-opened" if not_opened and cls == "gated" else "")]

    def told(line):  # <line>, and the paths act's commit carried beneath it
        return [line] + (_ha_beneath(ctx, line, *carried) if mode == "new" else [])

    def row(tid, extra, more=(), not_opened=False):
        text = _render(ctx, tid, dict(v, **dict(extra, **{"<downstream-clause>": downstream(not_opened)})))
        return lines.joined(text, *clauses, *more, stop=True)

    def looked():  # the two texts, looked through once, where the call hands them on
        if not hasattr(ctx, "own"):
            _hr_looked(ctx, title, body_file)
        return ctx

    def not_opened(reason, more=()):  # §4.1's PR not opened, the paths beneath it, then §4.2's text
        looked()
        form = ".no-default" if noted else ""
        line = row("hand.pr.not-opened" + form, {"<reason>": reason}, more, True)
        text = [lines.fill("hand.nogh.lead", {"<reason>": reason})]
        text += [_render(ctx, "hand.nogh.no-default", v)] if noted else []
        text += [lines.fill("hand.nogh.open", v), lines.fill("hand.nogh.title", {"<title>": lines.AsIs(ctx.title)}),
                 lines.fill("hand.nogh.body", {"<body-path>": lines.AsIs(lines.shown_path(ctx.body_file))}),
                 *ctx.draft, downstream(True)]
        return _hr_out(row="pr-not-opened", print=notes + told(line) + text)

    def head():  # the commit left to merge: act's, or, where it pushed nothing, an earlier push's, as origin's ref has it
        try:
            with _no_lazy_fetch():
                return entry.get("sha") if mode == "new" else sb.rev(root, "refs/remotes/origin/" + branch)
        except (host.not_run, OSError):
            return None

    def left(out, keep=False, held=None):  # §2.6's *Record the branch*: <out> leaves a pull request to merge or to
        # open, or <held>, a merge request git shows and not the state of (§2.6.2)
        of = held or out
        why = host.record_opened(root, forge, command, rec, label, keep, branch=branch, pr=of.get("number", of.get("pr")),
                                 url=of["url"], head=head())
        if why is not None:
            out["print"].append(lines.fill("hand.pr.not-recorded", {"<reason>": _hr_printable(lines, why)}))
        out["print"].append(lines.PH_T["hand.pr.after-merge"])
        return out

    def cannot(reason, filled=()):  # the probe cannot answer
        if mode != "reused":
            return not_opened(reason)
        clause = lines.fill("hand.pr.unchecked", dict(v, **{"<reason>": reason}))
        return _hr_out(row="nothing", print=notes + [lines.joined(recorded, clause, stop=True), *filled])

    misrooted = _misrooted(host, root, rec, misrooted_notice)
    if misrooted is not None:
        notes = list(misrooted)
        first = next((x.strip() for x in misrooted if x.strip()), "specs_git: misrooted")
        return cannot(lines.fill("hand.pr.misrooted", {"<that notice's first line>": first}))
    try:
        forge = host.owner_repo_of(root)
    except host.not_run:
        forge = {}
    asked = entry.get("asked") if mode == "new" and isinstance(entry.get("asked"), dict) else {}
    if consent.get("forge") == "gitlab" and (asked.get("forge") == "gitlab" or not asked and _forge_sure(host, root)):  # §2.6.2
        got = asked.get("request")
        if isinstance(got, dict) and got.get("open"):
            url, late = _hr_printable(lines, str(got["url"])), []
            if entry.get("texts") and not got["existed"] and _hr_other_texts(entry["texts"], title, body_file):
                looked()
                late = [lines.fill("hand.mr.texts", {"<title>": lines.AsIs(ctx.title), "<body-path>": lines.AsIs(lines.shown_path(ctx.body_file))}), *ctx.draft]
            return left(_hr_out(row="pr-existed" if got["existed"] else "pr-opened", pr=got["number"], url=str(url),
                                print=told(row("hand.pr.existed" if got["existed"] else "hand.pr.opened", {"<n>": got["number"], "<url>": url}))
                                + ([lines.fill("hand.mr.note", {"<note>": _hr_printable(lines, asked["note"])})] if asked.get("note") else []) + late))
        mod, filled = host.forge(), []  # filled: the line on the title of a page's address this call makes, where nothing else speaks of it
        try:
            held = got if isinstance(got, dict) else mod.find(root, branch)
            new = asked.get("new")
            if not new:
                named, *of_title = host.look.through(title)
                new = mod.page(root, branch, ctx.default, named)
                filled = [x for x in [host.look.line("title", *of_title)] if x and mode == "reused"]
        except (mod.Stop, KeyError):
            held, new = {}, None
        now = held["state"] if "state" in held else {True: "open", False: "ended"}.get(held.get("open"))
        url = _hr_printable(lines, str(held.get("url")))
        if held.get("number") and now == "open":  # as glab says it, or GitLab's own merge commit: the lines gh's answer gives
            return left(_hr_out(row="nothing", pr=held["number"], url=str(url), print=[recorded]) if mode == "reused" else _hr_out(
                row="pr-existed", pr=held["number"], url=str(url), print=told(row("hand.pr.existed", {"<n>": held["number"], "<url>": url}))
                + [x for x in asked.get("left_out") or [] if isinstance(x, str)]))
        if held.get("number") and now in ("merged", "closed"):
            which = lambda tid, start: {lines.placeholder(tid, start): 0 if now == "merged" else 1}
            if mode != "new":
                clause = lines.fill("hand.pr.closed", dict(v, **{"<n>": held["number"]}, **which("hand.pr.closed", "<merged")))
                return _hr_out(row="nothing", pr=held["number"], url=str(url), print=[lines.joined(recorded, clause, stop=True)])
            ended = lines.fill("hand.mr.ended", {"<n>": held["number"], "<url>": url, **which("hand.mr.ended", "<merged")})
            return left(cannot(lines.fill("hand.mr.none", {"<reason>": lines.AsIs(ended), "<url>": _hr_printable(lines, new)}), filled))
        if held.get("number") and now != "ended":
            return left(cannot(lines.fill("hand.mr.held", {"<n>": held["number"], "<url>": url})),
                        held={"number": held["number"], "url": str(url)})
        why = _hr_printable(lines, asked["note"]) if asked.get("note") else lines.PH_T["hand.mr.not-asked"]
        # an earlier record of the commit keeps its number where origin's requests could not be read
        return left(cannot(lines.fill("hand.mr.none", {"<reason>": why, "<url>": _hr_printable(lines, new)}) if new else why, filled if new else ()),
                    mode == "reused" and not held)
    if not forge.get("owner_repo"):
        return left(cannot(lines.PH_T["hand.pr.no-target"]), mode == "reused")
    tip = entry.get("sha")  # the commit act pushed, or, below, the one origin holds
    if mode != "new":
        with _no_lazy_fetch():
            tip = sb.rev(root, "refs/remotes/origin/" + branch)
    listed, why = _hr_probe(ctx, forge["owner_repo"], branch, tip)
    if listed is None:
        return left(cannot(why), mode == "reused")
    opened = [p for p in listed if p["state"] == "OPEN"]
    if opened:
        n, url = opened[0]["number"], _hr_printable(lines, opened[0]["url"])
        if mode == "reused":
            return left(_hr_out(row="nothing", pr=n, url=str(url), print=[recorded]))
        return left(_hr_out(row="pr-existed", pr=n, url=str(url),
                            print=told(row("hand.pr.existed", {"<n>": n, "<url>": url}))))
    more = []
    if mode != "new":
        same = [p for p in listed if tip and p["headRefOid"] == tip]
        more = [lines.fill("hand.pr.other-head", {"<n>": p["number"], "<branch>": branch, lines.placeholder(
            "hand.pr.other-head", "<closed"): 0 if p["state"] == "CLOSED" else 1}) for p in listed if p not in same]
        if same:  # this push's, closed or merged since: left as it is, named with its remedy
            p = same[0]
            clause = lines.fill("hand.pr.closed", dict(v, **{"<n>": p["number"], lines.placeholder(
                "hand.pr.closed", "<merged"): 0 if p["state"] == "MERGED" else 1}))
            return _hr_out(row="nothing", pr=p["number"], url=str(_hr_printable(lines, p["url"])),
                           print=[lines.joined(recorded, clause, *more, stop=True)])
    if looked().unwritten is not None:
        return left(not_opened(lines.fill("hand.look.unwritten", {"<reason>": ctx.unwritten}), more))
    n, url, why = _hr_create(ctx, forge, branch, tip)
    if n is None:
        return left(not_opened(why, more))
    _hr_unlink(ctx.own)
    url = _hr_printable(lines, url)
    return left(_hr_out(row="pr-opened", pr=n, url=str(url),
                        print=told(row("hand.pr.opened", {"<n>": n, "<url>": url}, more)) + ctx.sent))
