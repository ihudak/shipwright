"""specs_git_handoff.py — for specs-git.py, the code of workflows-core:phase-handoff's gates and of the calls that move
the specs checkout.

It holds others_open, the open-run test a call makes before it moves the checkout, and the question that test returns
(workflows-core:specs-repo-git §3.5's *A re-run asks before it moves*); and require_on_main, phase-handoff §3's gate,
which reads the checkout and writes nothing. specs-git.py loads it only for require-on-main and where a start --rerun
reaches one of its moves (_before_move), as specs_git_tail.py is loaded only by tail and end --profile, so a copy of
that script without this module still runs its primitives and every start but a re-run's moves. Its functions take as
host the namespace specs-git.py's _handoff_host() builds, and import nothing from that script. Every line it returns
is a template of specs_git_lines, pinned to the reference that words it, so no wording lives here. Python standard
library only.
"""

import contextlib
import json
import os
import re
import shlex
import shutil
import time

VERSION = 1


def others_open(host, specs, session, own_started, ended, move):
    """specs-repo-git §3.5's *A re-run asks before it moves*, made before one move of the checkout: the open-run test
    (host.open_runs_of) on HEAD's branch in the repository whose top level is <specs>, over every record of the session
    <session> but the run's own -- the one state.find names by <own_started> for move["command"] -- whichever run
    started first. Where every run it finds is named by a stamp of <ended> (the call's --ended), (None, the stamps
    whose protection it ended, host.end_protection -- none where it found none), and the move goes on. Otherwise
    (ask, []), nothing written: ask is the question, kind moving; runs, each run it found that no stamp names, as the
    start's question names them (host.ask_runs); print, ask.open-run.moving, the line above the array; choices, the
    moving array, ask.choice.finished then ask.choice.wait; and on, what each option leads to -- "1" the answer call,
    move["call"] given every stamp of <ended> and then each run of this ask's, each once, in move["timeout_ms"], and
    "2" the wait, ask.wait naming the move, and wait: true. <move> is {command, the move, call, timeout_ms}: the
    command now running, the move's name as ask.wait's <the move> takes it, rendered, and the answer call's builder,
    which takes the stamps, and timeout."""
    state, lines = host.state, host.lines
    head = host.head_branch(specs)
    own = state.find(session, move["command"], own_started)[0]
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
_PLUGIN_REF = re.compile(r"refs/(?:remotes/origin|heads)/(.+)\Z", re.S)


class _Unread(Exception):
    """A read of the gate that answered no question: git exited other than the primitive's two answers, as a diff does
    on a blob a partial clone lacks and will not fetch, or a tree on the way to the path is one such a clone lacks
    (phase-handoff §3.6, *A partial clone*). Its text is git's first line, redacted."""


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
    r = host.sb.git(root, "config", "--get-regexp",
                    r"^(extensions\.partialclone|remote\..*\.(promisor|partialclonefilter))$", check=False)
    return r.returncode == 0 and bool(host.sb.text(r))


def _holds(host, root, ref, path, partial=False):
    """Whether <ref> holds an entry at <path>: §3.2's on-default and branch-scan primitives, read with rev-parse, which
    reads trees and no blob, so a clone that lacks the blob answers as cat-file -e does where it is there (§3.6). Where
    that read finds none in a partial clone (<partial>), each tree on the way to the path is read, from <ref>'s commit
    down -- the repository's top level first, so SPECS_PATH's own prefix too -- and a tree the clone lacks is _Unread,
    git's line its cat-file -t's: a tree-filtered clone answers a path under a tree it lacks as absent, and the gate
    would fall to row F, D or E on a path <ref> may hold."""
    if host.sb.git(root, "rev-parse", "--verify", "--quiet", _obj(ref, path), check=False).returncode == 0:
        return True
    if not partial:
        return False
    sb = host.sb
    dirs = (sb.text(sb.git(root, "rev-parse", "--show-prefix")) + path).split("/")[:-1]
    commit = sb.git(root, "log", "-1", "--format=%T", ref, "--", check=False)
    if commit.returncode != 0:
        raise _Unread(host.first_line(commit, error=True))
    tree = sb.text(commit)
    for k in range(len(dirs) + 1):
        if sb.git(root, "cat-file", "-e", tree, check=False).returncode != 0:
            raise _Unread(host.first_line(sb.git(root, "cat-file", "-t", tree, check=False), error=True))
        if k == len(dirs):
            return False
        r = sb.git(root, "rev-parse", "--verify", "--quiet", "%s:%s" % (ref, "/".join(dirs[:k + 1])), check=False)
        if r.returncode != 0:
            return False  # the tree above is here, and holds no such entry: absent
        tree = sb.text(r)
    return False


def _listed(host, root, path, standard=False):
    """Whether ls-files --others lists <path>: an untracked copy, an ignored one too unless <standard>."""
    args = ["ls-files", "--others", "-z"] + (["--exclude-standard"] if standard else []) + ["--", _spec(path)]
    return bool(host.sb.nul_list(host.sb.git(root, *args)))


def _oid(host, root, *args):
    r = host.sb.git(root, *args, check=False)
    if r.returncode != 0:
        raise _Unread(host.first_line(r, error=True))
    return host.sb.text(r)


def _matches(host, root, ref, path):
    """§3.2's worktree primitive: (identical, untracked). An untracked copy, ignored or not, is compared by
    hash-object, a link always differing; any other by diff against <ref>."""
    if _listed(host, root, path):
        if os.path.islink(os.path.join(root, path)):
            return False, True
        return _oid(host, root, "hash-object", "--", path) == _oid(host, root, "rev-parse", "--verify", "--quiet",
                                                                    _obj(ref, path)), True
    return _answer(host, root, "diff", "--quiet", ref, "--", _spec(path)) == 0, False


def _default_bytes(host, root, ref, path):
    """§2.2's *An untracked copy that holds the default branch's bytes*: no link, and its bytes on disk, unfiltered,
    hashing to <ref>'s blob."""
    if os.path.islink(os.path.join(root, path)):
        return False
    return _oid(host, root, "hash-object", "--no-filters", "--", path) == _oid(
        host, root, "rev-parse", "--verify", "--quiet", _obj(ref, path))


def _owned(host, root, head, rec, prefixes, own_branch, ref):
    """§3.3 row B's test of HEAD's branch <head>: its prefix one of <prefixes>, branch-key resolving it to a key of the
    record's run key set or its commit key, branch-merged not reading it merged -- where it cannot answer, unmerged,
    as specs-repo-git §3.3 reads it -- and one of three ways the run's own: --own-branch names it (own); the record's
    guard null and its branch <head>, the state B3 kept it in (b3); its guard G1 and its branch <head>, G1 having
    ended the preflight there (g1, [M1]). That way, or None."""
    if head is None or host.branch_key(head, [])["prefix"] not in prefixes:
        return None
    rec = rec or {}
    keys = [k for k in (rec.get("keys") or []) if k] + ([rec["commit_key"]] if rec.get("commit_key") else [])
    if not host.branch_key(head, keys)["key"]:
        return None
    way = ("own" if own_branch == head else "b3" if rec.get("guard") is None and rec.get("branch") == head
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


def _blocking(host, root, default, ref, remote, mode):
    """§3.3 row C′'s dirt: the paths dirty here -- a change to a tracked one against HEAD, staged or not, and an
    untracked one no ignore rule hides; in session-branch mode not the session files, which the repair lifts -- that
    the switch to <default> or the pull --ff-only after it changes: those git refuses to carry, or the pull to
    overwrite. Read from SPECS_PATH (--relative), sorted."""
    dirty = (_names(host, root, "diff", "--name-only", "-z", "--relative", "--no-renames", "HEAD")
             | _names(host, root, "ls-files", "--others", "--exclude-standard", "-z"))
    if mode == "on":
        dirty = {p for p in dirty if not host.sb.classify(p)}
    target = "refs/heads/" + default if host.sb.rev(root, "refs/heads/" + default) else ref
    moves = _names(host, root, "diff", "--name-only", "-z", "--relative", "--no-renames", "HEAD", target)
    if remote == "origin" and target != ref:
        moves |= _names(host, root, "diff", "--name-only", "-z", "--relative", "--no-renames", target, ref)
    return sorted(dirty & moves)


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


def _pr(host, root, branch):
    """§3.5's probe for <branch>: (number, True) where a pull request is open from it, (None, True) where none is,
    (None, False) where it cannot be checked -- the derivation does not validate, gh is not installed, or gh fails
    or prints what this cannot read. gh runs capped (GH_CAP), with GH_PROMPT_DISABLED=1 and -R."""
    slug = host.owner_repo_of(root)["owner_repo"]
    if not slug or shutil.which("gh") is None:
        return None, False
    r = host.run_capped(GH_CAP, ["gh", "pr", "list", "-R", slug, "--head", branch, "--state", "open", "--json",
                                 "number,url"], {"GH_PROMPT_DISABLED": "1"})
    if r.returncode != 0:
        return None, False
    try:
        got = json.loads(r.stdout.decode("utf-8"))
    except ValueError:
        return None, False
    if not isinstance(got, list):
        return None, False
    if not got:
        return None, True
    n = got[0].get("number") if isinstance(got[0], dict) else None
    return (n, True) if isinstance(n, int) and not isinstance(n, bool) else (None, False)


def _carrier(host, root, path, partial=False):
    """§3.2's plugin-branch scan: the bare name of the plugin branch whose ref holds <path> -- the remote-tracking ref
    and the local one each scanned, a name outside the safe class or the eleven prefixes skipped (branch_key) -- the
    remote ref preferred, so a branch a remote-tracking ref carries the path on comes before one only a local ref
    does, then the first by name; or None."""
    refs = host.sb.text(host.sb.git(root, "for-each-ref", "--format=%(refname)", "refs/remotes/origin",
                                    "refs/heads")).split("\n")
    names, remote = set(), set()
    for ref in refs:
        m = _PLUGIN_REF.match(ref)
        if m and host.branch_key(m.group(1), [])["plugin_branch"] and _holds(host, root, ref, path, partial):
            names.add(m.group(1))
            if ref.startswith("refs/remotes/origin/"):
                remote.add(m.group(1))
    return min(names, key=lambda name: (name not in remote, name)) if names else None


def _call(host, root, command, path, prefixes, started, own_branch, ended, flag):
    """The require-on-main call that answers row C's question, <flag> --repair or --repair-declined: the asking call's
    --specs, --command, --started, --path=, every --prefix and --own-branch, and its --ended stamps, every value
    quoted, as the skill runs it."""
    parts = ["--specs", root, "require-on-main", "--command", command]
    parts += ["--started", started] if started else []
    parts += ["--path=" + path]
    for p in prefixes:
        parts += ["--prefix", p]
    parts += ["--own-branch", own_branch] if own_branch else []
    for s in ended:
        parts += ["--ended", s]
    return " ".join(["python3", shlex.quote(host.script)] + [shlex.quote(p) for p in parts + [flag]])


def require_on_main(host, root, command, path, prefixes, started, own_branch=None, no_repair=False,
                    misrooted_notice=None, ended=()):
    """phase-handoff §3's require-on-main for the run of this session and <command>, on the specs tree at <root>
    (SPECS_PATH as set, "" meaning unset) and its gated <path>, relative to it: §3.3's rows in their order, the first
    that holds deciding, every read made with GIT_NO_LAZY_FETCH=1 (§3.6) and nothing written. The run's record is the
    one <started> names (state.find), none without it. Returns {row, stopped, on_main, branch, pr, degraded, files,
    finding, remedy, rerun, print, ask, repair}: on_main only on the four rows that do not stop (§3.7); branch the
    carrying plugin branch on D and E, HEAD's on B and B′; pr row D's; degraded §3.6's clause where origin exists and
    the preflight could not fetch (the record's offline) or the mount is read-only; files the paths the stop names;
    finding the stop's, pinned (PH_T); remedy and rerun the stop's commands and its re-run clause, apart, which
    phase-handoff §4.4 words (empty here); print the lines to print, degraded last; ask row C's question, kind
    repair, §3.3's array by remote, its on-calls --repair and --repair-declined -- none under --no-repair
    (<no_repair>), on a read-only mount, or under misrooted from any source (_misrooted); repair null."""
    with _no_lazy_fetch():
        return _require_on_main(host, root, command, path, prefixes, started, own_branch, no_repair,
                                misrooted_notice, list(ended))


def _require_on_main(host, root, command, path, prefixes, started, own_branch, no_repair, misrooted_notice, ended):
    state, lines = host.state, host.lines
    out = {"row": None, "stopped": True, "on_main": None, "branch": None, "pr": None, "degraded": None, "files": [],
           "finding": None, "remedy": [], "rerun": None, "print": [], "ask": None, "repair": None}

    def done(row, finding=None, files=(), on_main=None, shown=None, **kw):
        out.update(row=row, stopped=on_main is None, on_main=on_main, finding=finding, files=list(files), **kw)
        out["print"] = list(shown if shown is not None else [finding] if finding else [])
        if out["degraded"] and row != "H":
            out["print"].append(out["degraded"])
        return out

    rec = state.find(state.session_id(), command, started)[1] if started else None
    g = host.gate(root, notices=False)
    if g["state"] in ("unset", "not-a-repo"):  # H: the gate of §3.1 fails
        return done("H", on_main="unmanaged")
    read_only = g["state"] == "read-only"
    head = host.head_branch(root)
    if rec and rec.get("default"):
        d = {k: rec.get(k) for k in ("default", "default_ref", "remote")}
    else:
        d = host.resolve_default(root, False)
    default, ref, remote = d["default"], d["default_ref"], d["remote"]
    if remote == "origin" and ((rec or {}).get("offline") or read_only):
        out["degraded"] = lines.PH_T["rom.degraded"]
    blocked = (rec or {}).get("specs_git") == "blocked"
    if blocked or head is None:  # I: the flag, its notice re-emitted, or the state with none
        finding = lines.fill("rom.finding.i", {"<path>": path})
        notice = [rec["guard_block"]] if blocked and rec.get("guard_block") else []
        return done("I", finding, [path], shown=[finding] + notice)
    values = {"<path>": path, "<default>": default, "<default-ref>": ref, "<branch>": head}
    if not ref or host.sb.git(root, "rev-parse", "--verify", "--quiet", ref, check=False).returncode != 0:
        return done("G", lines.fill("rom.finding.g", values), [path])
    try:
        partial = _partial(host, root)
        if _holds(host, root, ref, path, partial):
            return _on_ref(host, root, out, done, values, rec, prefixes, own_branch, no_repair, misrooted_notice,
                           ended, command, started, read_only, remote, d)
        carrier = _carrier(host, root, path, partial)
    except _Unread as e:  # G: a read failed in a partial clone -- a copy compared, or a tree on the way (§3.6)
        return done("G", lines.fill("rom.finding.g.unread", dict(values, **{"<git's first line>": str(e)})), [path])
    if carrier is None:  # F
        return done("F", on_main="absent")
    on = dict(values, **{"<branch>": carrier})
    if remote != "origin":  # no origin, so no pull request can be open
        return done("E", lines.fill("rom.finding.e", on), [path], branch=carrier)
    n, checked = _pr(host, root, carrier)
    if n is not None:
        return done("D", lines.fill("rom.finding.d", dict(on, **{"<n>": n})), [path], branch=carrier, pr=n)
    return done("E", lines.fill("rom.finding.e" if checked else "rom.finding.e.unchecked", on), [path], branch=carrier)


def _on_ref(host, root, out, done, values, rec, prefixes, own_branch, no_repair, notice, ended, command, started,
            read_only, remote, d):
    """§3.3's rows for a path <default-ref> holds: A, then B′, B, C′, C″ and C, the first that holds deciding."""
    lines, sb = host.lines, host.sb
    default, ref, head, path = d["default"], d["default_ref"], values["<branch>"], values["<path>"]
    identical, untracked = _matches(host, root, ref, path)
    if identical:  # A, and its line where an untracked copy no ignore rule hides stands there
        if not (untracked and _listed(host, root, path, standard=True)):
            return done("A", on_main="pass")
        form = 0 if _default_bytes(host, root, ref, path) else 1
        quoted = [lines.AsIs(lines.sq_path(path))] * (4 if form == 0 else 3)
        line = lines.fill("rom.untracked", {"<path>": [path, path] + quoted, "<default>": default, "<SPECS_PATH>": root,
                                            lines.placeholder("rom.untracked", "<remove it"): form})
        return done("A", on_main="pass", shown=[line])
    way = _owned(host, root, head, rec, prefixes, own_branch, ref)
    if way is not None:  # B′, then B
        mb = sb.git(root, "merge-base", "HEAD", ref, check=False)
        if mb.returncode not in (0, 1):
            raise _Unread(host.first_line(mb, error=True))
        base = sb.text(mb) if mb.returncode == 0 else None
        if base is None:
            return done("B′", lines.fill("rom.finding.bprime.no-base", values), [path], branch=head)
        if _answer(host, root, "diff", "--quiet", base, ref, "--", _spec(path)) == 1:
            first = (_answer(host, root, "diff", "--quiet", base, "--", _spec(path)) == 0
                     and not _listed(host, root, path))
            tid = "rom.finding.bprime.first" if first else "rom.finding.bprime.last"
            return done("B′", lines.fill(tid, values), [path], branch=head)
        dirty = _answer(host, root, "diff", "--quiet", "HEAD", "--", _spec(path)) == 1 or _listed(host, root, path)
        tid = "rom.pass.amending-g1" if way == "g1" and dirty else "rom.pass.amending"
        return done("B", on_main="pass_amending", shown=[lines.fill(tid, values)], branch=head)
    on_default = head == default
    gated = _answer(host, root, "diff", "--quiet", "HEAD", "--", _spec(path)) == 1 or _listed(host, root, path)
    files = _blocking(host, root, default, ref, remote, (rec or {}).get("mode") or sb.mode(root, default)["mode"])
    if gated and not on_default and path not in files:
        files.append(path)
    if files:  # C′
        return done("C′", lines.fill("rom.finding.cprime", dict(values, **{"<path list>": lines.shown_list(files)})),
                    files)
    if on_default and (gated or sb.text(sb.git(root, "rev-list", "--count", "%s..HEAD" % ref, "--",
                                               _spec(path))) != "0"):  # C″
        return done("C″", lines.fill("rom.finding.cdoubleprime", values), [path])
    # C: the repair offer, or its stop where none can be made
    flag = _misrooted(host, root, rec, notice)
    if flag is not None:
        first = next((n for n in flag if n.strip()), "")
        return done("C", lines.fill("rom.finding.c.misrooted", dict(values, **{"<that notice's first line>": first})),
                    [path])
    if read_only:
        return done("C", lines.fill("rom.finding.c.read-only", values), [path])
    finding = lines.fill("rom.finding.c", values)
    if no_repair:
        return done("C", finding, [path])
    prefixes = list(prefixes)
    choice = "rom.choice.repair" if remote == "origin" else "rom.choice.repair.no-remote"
    ask = {"kind": "repair", "print": [finding],
           "choices": [lines.fill(lines.PH_T[choice], {"<default>": default}), lines.PH_T["rom.choice.cancel"]],
           "on": {str(k): {"run": _call(host, root, command, path, prefixes, started, own_branch, ended, flag_),
                           "timeout_ms": GATE_TIMEOUT_MS}
                  for k, flag_ in ((1, "--repair"), (2, "--repair-declined"))}}
    return done("C", finding, [path], shown=[], ask=ask)
