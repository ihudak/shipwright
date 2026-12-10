"""specs_git_tail.py — the end-of-run member calls of `specs-git.py tail <call>` (TAIL-G1), for specs-git.py.

Every command's tail runs its members in one order, MEMBERS: session maintenance, feedback, follow-ups, the cost
entry, the resume pointer, and the commit, which is specs-git.py's end. A tail profile (PROFILES) names the members a
kind of stop runs, in that order; the census, docs/superpowers/specs/2026-12-09-tail-g1-census.md, fixes the set, and
this table is its one definition. SCRIPTED names, for each command, the members it runs through this script, and
missing() the members a stop's profile required that its run made no call for. CALLS maps each call to the member it
records; BUILT holds the calls this module runs.

member() is the one entry point. It refuses, as a usage error and before anything is written, a call it cannot run:
an unknown call or command, a stamp that is no started stamp, or an input that is not what the call takes
(_validate). Where the record the call's --started names stands (state.find), it records the attempt there before
the environment check and any other write, so a call that then fails still counts as made; runs the environment check
(_environment), which can make the call report-only; runs the call; and records its outcome, done or failed, last. A
call records nothing where no session id is set, where no --started is given -- <command>.json can be another run's --
or where the stamp names no record, and runs all the same. Past its usage checks and the attempt, nothing raises: a
failure is the error member returns.

Every write into the specs repository goes through _write_entry, which refuses a path whose real path is not under
the repository's, and every other file under ~/.claude/ -- the cost checkpoint and the deferred-cost file -- through
_write_local; both write through _apply, which nothing else calls. The run's state record is written through the
state module (host.state). The run keeps what only it knows -- the maintenance report, which feedback entries to
write, which follow-ups to offer and the user's answer to the preview, the pointer's body, the cost labels -- and
passes it in its input; this module guesses none of it.

It imports nothing from specs-git.py, which hands member() a host (specs-git.py's _tail_host): its state and lines
modules, env_line, gate, carrier, redact_text, redact_env_line, env_values, today, stamp, here, not_run and key_re.
Python standard library only; loaded by specs-git.py only for the tail subcommand.
"""

import os
import tempfile

MEMBERS = ("maintenance", "feedback", "followups", "cost", "resume", "commit")

# The census's profile set (its Result, *The profile set*), each profile's members in MEMBERS' order.
PROFILES = {
    "full": ("maintenance", "feedback", "followups", "cost", "resume", "commit"),
    "no-resume": ("maintenance", "feedback", "followups", "cost", "commit"),
    "refusal": ("cost", "commit"),
    "none": (),
}

# Command (/<name>) -> the members it runs through this script, which missing() reads.
SCRIPTED = {}

# Call -> the member it records; None for a call that records none.
CALLS = {
    "maintenance": "maintenance",
    "feedback": "feedback",
    "followups": "followups",
    "cost": "cost",
    "skip-cost": "cost",
    "cost-defer": "cost",
    "cost-relocate": None,
    "resume": "resume",
}

# The calls member() runs; any other call of CALLS is a usage error naming it, once its input passes.
BUILT = frozenset({"maintenance"})

# The input keys every call but maintenance and skip-cost takes, each required (True) or optional (False).
COMMON = {"key": True, "folder": True, "level": False, "source": True, "plugin_version": True, "misrooted": False,
          "misrooted_notice": False}
TAKES_COMMON = frozenset(c for c in CALLS if c not in ("maintenance", "skip-cost"))
# Each call's own input keys beyond the common ones, required (True) or optional (False).
OWN = {"maintenance": {"agent": False}}
AGENTS = ("impl-maintenance", "defect-reporter")
LEVELS = ("brd", "prd", "epic")
SOURCES = ("specs", "directory", "none")
MODES = ("append", "create", "replace", "delete")


def _usage(host, text):
    return host.not_run("usage: " + text)


def member(host, call, specs, command, started, data):
    """The one entry point: <call> for the run of <command> in this session, on <specs> (SPECS_PATH as set, "" for
    unset), its record the one <started> names (None: no record), <data> its input. A usage error is raised, before
    anything is written, as host.not_run; then the attempt {at, outcome: started, call} is saved in the record, the
    environment check runs, the call runs, and its outcome, done or failed, is saved last. Returns {call, member,
    recorded, report_only, reason, paths, print, error} and the call's own fields; from the attempt on, never raises:
    a failure is error, and the outcome failed. Exit 2 only before the first write: a usage error, or a record the
    attempt could not be saved in."""
    state = host.state
    if call not in CALLS:
        raise _usage(host, "tail takes one of: %s, got %s" % (", ".join(CALLS), call))
    if not isinstance(command, str) or not state.COMMAND_RE.fullmatch(command):
        raise _usage(host, "--command is /<name>, got %s" % command)
    if started is not None and not state.STARTED_RE.fullmatch(started):
        raise _usage(host, "--started takes the started stamp start returned, got %s" % started)
    data = _validate(host, call, specs, data)
    if call not in BUILT:
        raise _usage(host, "tail %s is not built yet" % call)
    ctx = _context(host, specs, command, started)
    name = CALLS[call]
    out = {"call": call, "member": name, "recorded": False, "report_only": False, "reason": None, "paths": [],
           "print": ctx["print"], "error": None}
    if name is not None and ctx["rec"] is not None:
        attempt = {"at": host.stamp(), "outcome": "started", "call": call}
        out["recorded"] = _save(ctx, lambda rec: _put_member(rec, name, attempt))
    outcome = "failed"
    try:
        _environment(ctx, data)
        out.update(report_only=ctx["report_only"], reason=ctx["reason"])
        out.update(_RUN[call](ctx, data))
        outcome = "failed" if out["error"] else "done"
    except Exception as e:
        said = " ".join(str(e).split())
        out["error"] = said if isinstance(e, host.not_run) else type(e).__name__ + (": " + said if said else "")
    finally:
        if out["recorded"]:
            try:
                _save(ctx, lambda rec: _put_member(rec, name, dict(attempt, outcome=outcome)))
            except Exception:  # the attempt stands, so the call still counts as made
                pass
    return out


def missing(rec, command, profile):
    """The members of PROFILES[<profile>] that a stop of <command> required and its run made no call for: each that
    is not commit, that SCRIPTED lists for <command>, and that <rec>'s tail holds no entry for, in the profile's
    order. A call that failed counts as made."""
    tail = (rec or {}).get("tail")
    tail = tail if isinstance(tail, dict) else {}
    scripted = SCRIPTED.get(command, frozenset())
    return [m for m in PROFILES[profile] if m != "commit" and m in scripted and m not in tail]


def prd_dir(specs, folder, level):
    """The PRD directory of the folder the run resolved (PD6): <folder> at level brd or prd, the folder above it at
    level epic, as feedback-emission §2's tier 1 places it; a relative <folder> is taken under <specs>. None where
    <folder> or <level> is None. On a folder _validate passed, never specifications/ itself."""
    if folder is None or level is None:
        return None
    if level not in LEVELS:
        raise ValueError("prd_dir: level %r" % (level,))
    path = os.path.normpath(os.path.join(specs, folder))
    return os.path.dirname(path) if level == "epic" else path


def _validate(host, call, specs, data):
    """<data>, <call>'s input, checked (PD10) and returned as a copy holding each optional key's default: an unknown
    key, a missing required key or a wrong type is a usage error. A call in TAKES_COMMON takes COMMON's keys: key, a
    key of addressing §1's grammar or null; folder, a path absolute or relative to <specs>, or null, kept as its real
    path, which must lie under realpath(<specs>)/specifications/ (PD6), and at level epic below a folder there, the
    PRD directory prd_dir gives; level, brd, prd, epic or null, required where folder is set; source, specs,
    directory or none; plugin_version, a string; misrooted, a boolean, false where absent; misrooted_notice, a list
    of lines, [] where absent. maintenance takes agent alone, impl-maintenance or
    defect-reporter."""
    if not isinstance(data, dict):
        raise _usage(host, "tail's input is one JSON object")
    keys = dict(OWN.get(call, {}), **(COMMON if call in TAKES_COMMON else {}))
    for k in sorted(data):
        if k not in keys:
            raise _usage(host, "tail %s takes no input key %s" % (call, k))
    for k in keys:
        if keys[k] and k not in data:
            raise _usage(host, "tail %s's input lacks %s" % (call, k))
    out = dict(data)
    if call == "maintenance" and out.get("agent") not in (None,) + AGENTS:
        raise _usage(host, "agent is one of %s, got %r" % (", ".join(AGENTS), out["agent"]))
    if call in TAKES_COMMON:
        out.update(_common(host, specs, out))
    return out


def _common(host, specs, data):
    """COMMON's keys of <data> checked, with their defaults and folder's real path (_validate)."""
    key, folder, level = data["key"], data["folder"], data.get("level")
    if key is not None and not (isinstance(key, str) and host.key_re.fullmatch(key)):
        raise _usage(host, "key is a key of addressing §1's grammar, or null, got %r" % (key,))
    if folder is not None and not (isinstance(folder, str) and folder):
        raise _usage(host, "folder is a path, or null, got %r" % (folder,))
    if level is not None and level not in LEVELS:
        raise _usage(host, "level is one of %s, or null, got %r" % (", ".join(LEVELS), level))
    if folder is not None and level is None:
        raise _usage(host, "level is required where folder is set")
    if data["source"] not in SOURCES:
        raise _usage(host, "source is one of %s, got %r" % (", ".join(SOURCES), data["source"]))
    if not isinstance(data["plugin_version"], str) or not data["plugin_version"]:
        raise _usage(host, "plugin_version is a string, got %r" % (data["plugin_version"],))
    misrooted = data.get("misrooted", False)
    if not isinstance(misrooted, bool):
        raise _usage(host, "misrooted is true or false, got %r" % (misrooted,))
    notice = data.get("misrooted_notice", [])
    if not isinstance(notice, list) or not all(isinstance(n, str) for n in notice):
        raise _usage(host, "misrooted_notice is a list of lines")
    if folder is not None:
        if not specs:
            raise _usage(host, "folder %s names no folder under SPECS_PATH, which is unset" % folder)
        under = os.path.join(os.path.realpath(specs), "specifications") + os.sep
        folder = os.path.realpath(os.path.join(specs, folder))
        if not folder.startswith(under):
            raise _usage(host, "folder %s is not under %s" % (folder, under))
        if level == "epic" and not os.path.dirname(folder).startswith(under):  # no PRD folder above it (prd_dir)
            raise _usage(host, "folder %s is at level epic with no folder above it under %s" % (folder, under))
    return {"folder": folder, "level": level, "misrooted": misrooted, "misrooted_notice": list(notice)}


def _context(host, specs, command, started):
    """The call's context (ctx): host, specs, command, started; session, the session id or None where none is set;
    record_path and rec, the record <started> names and its path (state.find), each None where no session id is set,
    no <started> is given -- <command>.json can be another run's (PD5) -- or the stamp names no record; report_only
    and reason, which _environment sets; print, the lines the call prints."""
    state = host.state
    try:
        session = state.session_id()
    except state.NoSession:
        session = None
    at = rec = None
    if session is not None:
        at = state.find(session, command, started)[0] if started is not None else None
        rec = state.load(session, command, at=at) if at is not None else None
    return {"host": host, "specs": specs, "command": command, "started": started, "session": session,
            "record_path": at if rec is not None else None, "rec": rec, "report_only": False, "reason": None,
            "print": []}


def _save(ctx, change):
    """<change>(record) applied to the run's record as it stands at record_path now, and saved: True; False where no
    record stands there."""
    if ctx["record_path"] is None:
        return False
    state = ctx["host"].state
    rec = state.load(ctx["session"], ctx["command"], at=ctx["record_path"])
    if rec is None:
        return False
    change(rec)
    state.save(ctx["session"], ctx["command"], rec, at=ctx["record_path"])
    ctx["rec"] = rec
    return True


def _put_member(rec, name, entry):
    tail = rec.get("tail")
    if not isinstance(tail, dict):
        tail = rec["tail"] = {}
    tail[name] = entry


def _misrooted(ctx, notice):
    """specs_git: misrooted and <notice> saved in the run's record, so later calls and end act on it: the environment
    check's own finding of a changed Environment: line (PD16)."""
    _save(ctx, lambda rec: rec.update(specs_git="misrooted", misrooted_notice=list(notice)))


def _environment(ctx, data):
    """session-hygiene §7's environment check, before any write into the specs repository (PD16), setting ctx's
    report_only and reason. The input's misrooted (misrooted), the record left as it stands: the run carries that flag
    from outside the script, and hands its notice to end on --misrooted-stdin, which a record marked misrooted would
    keep end from reading. Else, where the record stands: its specs_git misrooted; else an Environment: line that
    differs, whole and in _redact_env_line's form, from the one the run's start recorded -- the env.changed notice
    printed, and saved there with specs_git misrooted, so it is printed once a run -- each reason misrooted. Then
    SPECS_PATH unset (unset), not a directory or not writable (unwritable); then, where no record a start made stands
    -- none, or one only declined wrote, which holds no placement test, as end reads it -- gate's misrooted
    (misrooted). specs_git: blocked changes nothing here: the files are written, and end refuses the commit."""
    host, rec, specs = ctx["host"], ctx["rec"], ctx["specs"]
    reason = None
    # the run's own flag: its notice goes to end on --misrooted-stdin, so the record stays as it stands
    if data.get("misrooted"):
        reason = "misrooted"
    elif rec is not None:
        recorded = rec.get("env_line")
        if rec.get("specs_git") == "misrooted":
            reason = "misrooted"
        elif isinstance(recorded, str) and recorded:
            now = host.env_line(specs)
            if host.redact_env_line(now) != host.redact_env_line(recorded):
                reason = "misrooted"
                line = host.lines.fill("env.changed", {"<the values the line recorded>": host.env_values(recorded),
                                                       "<the values printed now>": host.env_values(now)})
                ctx["print"].append(line)
                _misrooted(ctx, [line])
    if reason is None and not specs:
        reason = "unset"
    elif reason is None and not (os.path.isdir(specs) and os.access(specs, os.W_OK)):
        reason = "unwritable"
    started = rec is not None and rec.get("started_by_script") is not False
    if reason is None and not started and host.gate(specs)["misrooted"]:
        reason = "misrooted"
    ctx["report_only"], ctx["reason"] = reason is not None, reason


def _maintenance(ctx, data):
    """tail maintenance: records that the run's maintenance step ran, the agent it names, impl-maintenance or
    defect-reporter, returned as agent (null where none is named); writes nothing."""
    return {"agent": data.get("agent")}


_RUN = {"maintenance": _maintenance}


def _apply(target, text, mode):
    """The one place this module writes a file, called by _write_entry and _write_local alone: <text> appended to
    <target> (append), written whole to <target> where no file stands there (create), or in place of it through a
    temporary file beside it and os.replace, keeping the file's mode or, where none stands, giving create's
    (_kept_mode) (replace), or <target> removed (delete); the directories above it made where missing, save on a
    delete. The text is written as UTF-8, a surrogate-escaped byte as the byte it stands for, and its line ends as it
    holds them. {ok, path, error}, error the OSError's reason and <target>; a replace that fails leaves the file as it
    stood."""
    try:
        if mode == "delete":
            os.remove(target)
        else:
            directory = os.path.dirname(target)
            os.makedirs(directory, exist_ok=True)
            if mode == "replace":
                fd, tmp = tempfile.mkstemp(dir=directory, prefix=".tmp-")
                try:
                    with os.fdopen(fd, "w", encoding="utf-8", errors="surrogateescape", newline="") as fh:
                        fh.write(text)
                    os.chmod(tmp, _kept_mode(target))
                    os.replace(tmp, target)
                except BaseException:
                    try:
                        os.unlink(tmp)
                    except OSError:
                        pass
                    raise
            else:
                with open(target, "a" if mode == "append" else "x", encoding="utf-8", errors="surrogateescape",
                          newline="") as fh:
                    fh.write(text)
    except OSError as e:
        return {"ok": False, "path": target, "error": "%s: %s" % (e.strerror or type(e).__name__, target)}
    return {"ok": True, "path": target, "error": None}


def _kept_mode(target):
    """The mode replace gives <target>: the file's own where one stands there, else the one create gives a new file,
    0o666 less the umask (a temporary file is made 0o600)."""
    try:
        return os.stat(target).st_mode & 0o7777
    except FileNotFoundError:
        umask = os.umask(0)
        os.umask(umask)
        return 0o666 & ~umask


def _write_entry(ctx, path, entry_id, text, mode):
    """The seam (TAIL-G1 §6.7): every write into the specs repository. <path>, absolute or relative to ctx's specs,
    is written by <mode>, as _apply takes it; <entry_id> names the entry written (None for a whole file).
    MIDRUN-LATEWRITE's record of which run wrote which entry belongs here; TAIL-G1 records nothing per entry. Refused,
    nothing written, where the call is report-only, where SPECS_PATH is unset, or where <path>'s real path, every
    symlink on it followed, is not under SPECS_PATH's. {ok, path, error}, path absolute and normalised where
    SPECS_PATH is set."""
    if mode not in MODES:
        raise ValueError("_write_entry: mode %r" % (mode,))
    specs = ctx["specs"]
    target = os.path.abspath(os.path.join(specs, path)) if specs else path
    if ctx["report_only"]:
        return {"ok": False, "path": target, "error": "report-only (%s)" % ctx["reason"]}
    if not specs:
        return {"ok": False, "path": target, "error": "SPECS_PATH is unset"}
    root = os.path.realpath(specs)
    if not os.path.realpath(target).startswith(root + os.sep):
        return {"ok": False, "path": target, "error": "not under %s" % root}
    return _apply(target, text, mode)


def _write_local(path, text, mode):
    """The writer of every file under ~/.claude/ but the run's state record, which the state module writes -- the cost
    checkpoint and the deferred-cost file, outside every repository: <path>, absolute, written by <mode>, as _apply
    takes it. Refused, nothing written, where its real path is not under ~/.claude/'s. {ok, path, error}."""
    if mode not in MODES:
        raise ValueError("_write_local: mode %r" % (mode,))
    root = os.path.realpath(os.path.join(os.path.expanduser("~"), ".claude"))
    target = os.path.normpath(path)
    if not os.path.isabs(target) or not os.path.realpath(target).startswith(root + os.sep):
        return {"ok": False, "path": target, "error": "not under %s" % root}
    return _apply(target, text, mode)
