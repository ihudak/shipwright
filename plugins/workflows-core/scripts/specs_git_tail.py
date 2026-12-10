"""specs_git_tail.py — the end-of-run member calls of `specs-git.py tail <call>` (TAIL-G1), for specs-git.py.

Every command's tail runs its members in one order, MEMBERS: session maintenance, feedback, follow-ups, the cost
entry, the resume pointer, and the commit, which is specs-git.py's end. A tail profile (PROFILES) names the members a
kind of stop runs, in that order; the census, docs/superpowers/specs/2026-12-09-tail-g1-census.md, fixes the set, and
this table is its one definition. SCRIPTED names, for each command, the members it runs through this script, and
missing() the members a stop's profile required that its run made no call for. CALLS maps each call to the member it
records, save that two calls made mid-run record none: tail feedback for emit-block (PD4), and tail followups given
withdrawals and no item; BUILT holds the calls this module runs.

member() is the one entry point. It refuses, as a usage error and before anything is written, a call it cannot run:
an unknown call or command, a stamp that is no started stamp, or an input that is not what the call takes
(_validate). Where the call records a member and the record its --started names stands (state.find), it records the
attempt there before the environment check and any other write, so a call that then fails still counts as made; runs
the environment check (_environment), which can make the call report-only; runs the call; and records the member's
outcome, done or failed, last. A call records nothing where no session id is set, where no --started is given --
<command>.json can be another run's -- or where the stamp names no record, and runs all the same. Past its usage
checks and the attempt, nothing raises: a failure is the error member returns.

Every write into the specs repository goes through _write_entry, which refuses a path whose real path is not under
the repository's, and every other file under ~/.claude/ -- the cost checkpoint and the deferred-cost file -- through
_write_local; both write through _apply, which nothing else calls. The run's state record is written through the
state module (host.state). The run keeps what only it knows -- the maintenance report, which feedback entries to
write, which follow-ups to offer and the user's answer to the preview, the pointer's body, the cost labels -- and
passes it in its input; this module guesses none of it.

It imports nothing from specs-git.py, which hands member() a host (specs-git.py's _tail_host): its state and lines
modules, env_line, gate, carrier, redact_text, redact_env_line, env_values, today, stamp, here, not_run, key_re,
git_config and folder_kinds. Python standard library only; loaded by specs-git.py only for the tail subcommand.
"""

import os
import re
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

# Call -> the member it records; None for a call that records none. tail feedback for emit-block records none either
# (PD4), and nor does tail followups given withdrawals and no item, which member() reads off its input (_member_of).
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
BUILT = frozenset({"maintenance", "feedback", "followups"})

# The input keys every call but maintenance and skip-cost takes, each required (True) or optional (False).
COMMON = {"key": True, "folder": True, "level": False, "source": True, "plugin_version": True, "misrooted": False,
          "misrooted_notice": False}
TAKES_COMMON = frozenset(c for c in CALLS if c not in ("maintenance", "skip-cost"))
# Each call's own input keys beyond the common ones, required (True) or optional (False).
OWN = {"maintenance": {"agent": False},
       "feedback": {"entry": True, "entries": True, "command": False, "docs_repo_slug": False, "repo_slug": False},
       "followups": {"items": True, "unit_folder": False, "unit_level": False, "withdrawals": False}}
AGENTS = ("impl-maintenance", "defect-reporter")
LEVELS = ("brd", "prd", "epic")
SOURCES = ("specs", "directory", "none")
MODES = ("append", "create", "replace", "delete")
VERSION_RE = re.compile(r"[A-Za-z0-9.+_-]+")  # plugin_version, which an entry writes into a field of its own

# feedback-emission §6's five entry points, each with the origin §1 gives its entries.
ORIGINS = {"emit-auto": "auto", "emit-bugs": "auto", "emit-block": "auto", "emit-manual": "manual",
           "emit-prompt": "prompt"}
# feedback-emission §1's category vocabulary, which a run reuses first and may extend with a kebab-case value of its
# own (§1: "controlled, extensible, reuse-first"), so the input is held to its shape and never to this list; and the
# impacts, a closed set. tf_vocab holds both to the reference.
CATEGORIES = ("missing-capability", "wrong-output", "ambiguous-prompt", "missing-reference-doc", "model-routing",
              "manual-workaround", "false-positive", "docs-ux", "environment-defect", "unfollowed-rule", "other")
IMPACTS = ("blocker", "friction", "polish")
# feedback-emission §2 tier 2's documentation branch: the runs it names.
DOCS_COMMANDS = ("/docs-init", "/docs-audit", "/docs-write", "/docs-verify", "/docs-capture", "/docs-brand",
                 "/document")
SLUG_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")  # kebab-case: an entry's short slug (§1.1) and its category
SEGMENT_RE = re.compile(r"[A-Za-z0-9._-]+")  # docs_repo_slug and repo_slug: one path segment
ENTRY_HEAD_RE = re.compile(r"## [0-9]{4}-[0-9]{2}-[0-9]{2} — ")  # feedback-emission §1's entry header
YAML_FENCE_RE = re.compile(r"(`{3,})[ \t]*yaml[ \t]*")
ID_LINE_RE = re.compile(r"id:[ \t]*(['\"]?)([^\s'\"#]+)\1[ \t]*(?:#.*)?")
# followup-emission §1's task line as a line of follow-ups.md holds it, open and ticked; and the file it lands in (§2).
OPEN, TICKED = "- [ ] ", "- [x] "
FOLLOW_UPS = "follow-ups.md"
# followup-emission §5's withdrawal suffix, each of its three forms: an overrule's, and a withdrawn or an orphaned
# requirement's. Its key is held to addressing §1's grammar besides.
SUFFIX_RE = re.compile(r"withdrawn: (\S+)/\[DD#[1-9][0-9]*\](?: \((?:requirement withdrawn|orphaned)\))?")


def _usage(host, text):
    return host.not_run("usage: " + text)


def member(host, call, specs, command, started, data):
    """The one entry point: <call> for the run of <command> in this session, on <specs> (SPECS_PATH as set, "" for
    unset), its record the one <started> names (None: no record), <data> its input. A usage error is raised, before
    anything is written, as host.not_run; then, where the call records a member (_member_of), the attempt {at,
    outcome: started, call} is saved in the record, the environment check runs, the call runs, and the member's
    outcome, done or failed, is saved last. Returns {call, member, recorded, report_only, reason, paths, print,
    error} and the call's own fields; from the attempt on, never raises: a failure is error, and the outcome failed.
    Exit 2 only before the first write: a usage error, or a record the attempt could not be saved in."""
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
    name = _member_of(call, data)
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


def _member_of(call, data):
    """The member <call> records, None for none: CALLS[call], save that tail feedback for emit-block records none
    (PD4) -- it fires mid-run, at a halt, and counting it would hide a tail's dropped emit-auto -- and so does tail
    followups given withdrawals and no item, for the same reason: /conformance's in-place edit, which its Phase 5 makes
    mid-run, long before the tail's follow-ups."""
    if call == "feedback" and data.get("entry") == "emit-block":
        return None
    if call == "followups" and data.get("withdrawals") and not data.get("items"):
        return None
    return CALLS[call]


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
    directory or none; plugin_version, a version of letters, digits, '.', '+', '_' and '-' (VERSION_RE); misrooted,
    a boolean, false where absent; misrooted_notice, a list of lines, [] where absent. maintenance takes agent alone,
    impl-maintenance or defect-reporter; feedback and followups take their own keys too (_feedback_input,
    _followups_input)."""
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
    if call == "feedback":
        out.update(_feedback_input(host, out))
    if call == "followups":
        out.update(_followups_input(host, specs, out))
    return out


def _common(host, specs, data):
    """COMMON's keys of <data> checked, with their defaults and folder's real path (_validate)."""
    key = data["key"]
    if key is not None and not (isinstance(key, str) and host.key_re.fullmatch(key)):
        raise _usage(host, "key is a key of addressing §1's grammar, or null, got %r" % (key,))
    folder, level = _placed(host, specs, data.get("folder"), data.get("level"), "folder", "level")
    if data["source"] not in SOURCES:
        raise _usage(host, "source is one of %s, got %r" % (", ".join(SOURCES), data["source"]))
    if not (isinstance(data["plugin_version"], str) and VERSION_RE.fullmatch(data["plugin_version"])):
        raise _usage(host, "plugin_version is a version, of letters, digits, '.', '+', '_' and '-', got %r"
                     % (data["plugin_version"],))
    misrooted = data.get("misrooted", False)
    if not isinstance(misrooted, bool):
        raise _usage(host, "misrooted is true or false, got %r" % (misrooted,))
    notice = data.get("misrooted_notice", [])
    if not isinstance(notice, list) or not all(isinstance(n, str) for n in notice):
        raise _usage(host, "misrooted_notice is a list of lines")
    return {"folder": folder, "level": level, "misrooted": misrooted, "misrooted_notice": list(notice)}


def _placed(host, specs, folder, level, name, level_name, required=False):
    """(<folder> as its real path, <level>), checked as _validate checks folder and level, <name> and <level_name> the
    keys a usage error names: <folder>, a path absolute or relative to <specs>, or null where not <required>, which
    must lie under realpath(<specs>)/specifications/ (PD6), and at level epic below a folder there; <level>, brd, prd,
    epic or null, required where <folder> is set."""
    if folder is None and required:
        raise _usage(host, "%s is a path, got None" % name)
    if folder is not None and not (isinstance(folder, str) and folder):
        raise _usage(host, "%s is a path, or null, got %r" % (name, folder))
    if level is not None and level not in LEVELS:
        raise _usage(host, "%s is one of %s, or null, got %r" % (level_name, ", ".join(LEVELS), level))
    if folder is not None and level is None:
        raise _usage(host, "%s is required where %s is set" % (level_name, name))
    if folder is not None:
        if not specs:
            raise _usage(host, "%s %s names no folder under SPECS_PATH, which is unset" % (name, folder))
        under = os.path.join(os.path.realpath(specs), "specifications") + os.sep
        folder = os.path.realpath(os.path.join(specs, folder))
        if not folder.startswith(under):
            raise _usage(host, "%s %s is not under %s" % (name, folder, under))
        if level == "epic" and not os.path.dirname(folder).startswith(under):  # no PRD folder above it (prd_dir)
            raise _usage(host, "%s %s is at level epic with no folder above it under %s" % (name, folder, under))
    return folder, level


def _feedback_input(host, data):
    """tail feedback's own keys of <data> checked (_validate), with their defaults: entry, one of ORIGINS; command,
    the entries' command: field, /<name>, or n/a on emit-manual and emit-prompt, null (the --command) where absent;
    docs_repo_slug and repo_slug, each one path segment of letters, digits, '.', '_' and '-' that is not dots alone,
    null where absent; entries, a list -- of exactly one on emit-block -- each an object holding category (kebab-case:
    feedback-emission §1's vocabulary, CATEGORIES, or a value the run coined), impact (IMPACTS; optional on emit-block,
    which writes blocker),
    slug (kebab-case), friction and suggested_improvement, and, on emit-prompt alone, user_prompt and resolution;
    each of those four a string holding text that encodes as UTF-8 and holds no NUL -- which makes git take the file
    for binary, and session-branch.py's merge of it fail -- returned with its CRLF ends made LF and its surrounding
    whitespace dropped. The run has redacted every one of them (feedback-emission §1.1); nothing here
    redacts."""
    entry = data["entry"]
    if entry not in ORIGINS:
        raise _usage(host, "entry is one of %s, got %r" % (", ".join(ORIGINS), entry))
    named = entry in ("emit-manual", "emit-prompt")  # whose command may be n/a (feedback-emission §6)
    command = data.get("command")
    if command is not None and not (isinstance(command, str) and (host.state.COMMAND_RE.fullmatch(command)
                                                                  or (named and command == "n/a"))):
        raise _usage(host, "command is /<name>%s, got %r" % (", or n/a" if named else "", command))
    for k in ("docs_repo_slug", "repo_slug"):
        v = data.get(k)
        if v is not None and not (isinstance(v, str) and SEGMENT_RE.fullmatch(v) and v.strip(".")):
            raise _usage(host, "%s is one path segment of letters, digits, '.', '_' and '-', not dots alone, or null, "
                               "got %r" % (k, v))
    items = data["entries"]
    if not isinstance(items, list):
        raise _usage(host, "entries is a list, got %r" % (items,))
    if entry == "emit-block" and len(items) != 1:
        raise _usage(host, "emit-block takes one entry, got %d" % len(items))
    prose = ("friction", "suggested_improvement") + (("user_prompt", "resolution") if entry == "emit-prompt" else ())
    keys = ("category", "impact", "slug") + prose
    entries = []
    for n, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise _usage(host, "entry %d of entries is an object, got %r" % (n, item))
        for k in sorted(item):
            if k not in keys:
                raise _usage(host, "entry %d takes no key %s" % (n, k))
        for k in keys:
            if k not in item and not (k == "impact" and entry == "emit-block"):
                raise _usage(host, "entry %d lacks %s" % (n, k))
        if not (isinstance(item["category"], str) and SLUG_RE.fullmatch(item["category"])):
            raise _usage(host, "entry %d's category is kebab-case, got %r" % (n, item["category"]))
        if "impact" in item and item["impact"] not in IMPACTS:
            raise _usage(host, "entry %d's impact is one of %s, got %r" % (n, ", ".join(IMPACTS), item["impact"]))
        if not (isinstance(item["slug"], str) and SLUG_RE.fullmatch(item["slug"])):
            raise _usage(host, "entry %d's slug is kebab-case, got %r" % (n, item["slug"]))
        for k in prose:
            if not (isinstance(item[k], str) and item[k].strip() and _utf8(item[k]) and "\x00" not in item[k]):
                raise _usage(host, "entry %d's %s is a string holding text, in UTF-8, with no NUL, got %r"
                             % (n, k, item[k]))
        entries.append(dict(item, **{k: item[k].replace("\r\n", "\n").strip() for k in prose}))
    return {"command": command, "docs_repo_slug": data.get("docs_repo_slug"), "repo_slug": data.get("repo_slug"),
            "entries": entries}


def _followups_input(host, specs, data):
    """tail followups' own keys of <data> checked (_validate), with their defaults. items, a list -- the items the
    user approved at followup-emission §7's preview, which the run has deduplicated by §5 -- each an object holding
    line, the task line's text after its "- [ ] ", and, optional, note (heading and body, a §3 note), folder and
    level, the item's own folder, placed as _placed checks folder and level, and key (addressing §1's grammar, or
    null), the key the run's §5 dedupe used, checked and never read further, since an item lands by its folder.
    unit_folder and unit_level, optional, placed the same way, are never set beside an item's folder (§8).
    withdrawals, [] where absent, a list of /conformance's in-place edits, each an object holding line, suffix (§5's
    withdrawn: <KEY>/[DD#n], with " (requirement withdrawn)" or " (orphaned)" after it or not), folder and level,
    both required. A line, a heading and a suffix are each one line of text, in UTF-8, with no control character but
    tab (_one_line), returned with its surrounding whitespace dropped; a body is text in UTF-8 holding no NUL,
    returned with its CRLF and CR ends made LF and its surrounding whitespace dropped. The run composed every one of
    them; nothing here rewords one."""
    items = data["items"]
    if not isinstance(items, list):
        raise _usage(host, "items is a list, got %r" % (items,))
    unit_folder, unit_level = _placed(host, specs, data.get("unit_folder"), data.get("unit_level"), "unit_folder",
                                      "unit_level")
    kept = []
    for n, item in enumerate(items, 1):
        what = "item %d" % n
        _keys(host, item, what, ("line",), ("note", "folder", "level", "key"))
        note = item.get("note")
        if note is not None:
            _keys(host, note, what + "'s note", ("heading", "body"), ())
            body = note["body"]
            if not (isinstance(body, str) and body.strip() and _utf8(body) and "\x00" not in body):
                raise _usage(host, "%s's note body is a string holding text, in UTF-8, with no NUL, got %r" % (what, body))
            note = {"heading": _one_line(host, note["heading"], what + "'s note heading"),
                    "body": body.replace("\r\n", "\n").replace("\r", "\n").strip()}
        key = item.get("key")
        if key is not None and not (isinstance(key, str) and host.key_re.fullmatch(key)):
            raise _usage(host, "%s's key is a key of addressing §1's grammar, or null, got %r" % (what, key))
        folder, level = _placed(host, specs, item.get("folder"), item.get("level"), what + "'s folder",
                                what + "'s level")
        if folder is not None and unit_folder is not None:
            raise _usage(host, "unit_folder is never set beside an item's folder (followup-emission §8), and %s names "
                               "folder %s" % (what, folder))
        kept.append({"line": _one_line(host, item["line"], what + "'s line"), "note": note, "folder": folder,
                     "level": level, "key": key})
    withdrawals = data.get("withdrawals", [])
    if not isinstance(withdrawals, list):
        raise _usage(host, "withdrawals is a list, got %r" % (withdrawals,))
    edits = []
    for n, w in enumerate(withdrawals, 1):
        what = "withdrawal %d" % n
        _keys(host, w, what, ("line", "suffix", "folder", "level"), ())
        suffix = _one_line(host, w["suffix"], what + "'s suffix")
        form = SUFFIX_RE.fullmatch(suffix)
        if form is None or not host.key_re.fullmatch(form.group(1)):
            raise _usage(host, "%s's suffix is followup-emission §5's withdrawn: <KEY>/[DD#n], with (requirement "
                               "withdrawn) or (orphaned) after it or not, got %r" % (what, suffix))
        folder, level = _placed(host, specs, w["folder"], w["level"], what + "'s folder", what + "'s level",
                                required=True)
        edits.append({"line": _one_line(host, w["line"], what + "'s line"), "suffix": suffix, "folder": folder,
                      "level": level})
    return {"items": kept, "unit_folder": unit_folder, "unit_level": unit_level, "withdrawals": edits}


def _keys(host, obj, what, required, optional):
    """<obj>, named <what> in a usage error, checked to be an object holding every key of <required> and no key outside
    <required> and <optional>."""
    if not isinstance(obj, dict):
        raise _usage(host, "%s is an object, got %r" % (what, obj))
    for k in sorted(obj):
        if k not in required and k not in optional:
            raise _usage(host, "%s takes no key %s" % (what, k))
    for k in required:
        if k not in obj:
            raise _usage(host, "%s lacks %s" % (what, k))


def _one_line(host, text, what):
    """<text>, named <what> in a usage error, with its surrounding whitespace dropped: a string holding text, in UTF-8,
    with no control character but tab in it -- no line feed or carriage return, so that it cannot open a line of its
    own in the file, and no NUL, which makes git take the file for binary and its union merge refuse it."""
    if not (isinstance(text, str) and text.strip() and _utf8(text) and not any(c < " " and c != "\t" for c in text)):
        raise _usage(host, "%s is one line of text, in UTF-8, with no control character but tab, got %r" % (what, text))
    return text.strip()


def _utf8(text):
    """Whether <text> encodes as UTF-8: a lone surrogate, which a JSON \\u escape can carry, does not."""
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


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


def _feedback(ctx, data):
    """tail feedback: feedback-emission's writer, for every entry point of its §6, of the entries the run composed and
    redacted. emit-bugs drops each polish entry; emit-block writes its one entry with impact blocker. With no entry left
    it writes nothing, and on emit-auto prints fb.no-signal. Report-only, it writes nothing. Else it walks the ladder
    (_ladder), and at each file in turn reads the ids its entries hold (_ids), resolves each entry's id against them and
    the ids of every file read before it (_resolve), so that an entry one file holds is logged in no file below it, and
    appends the entries not skipped -- creating the file, §1's frontmatter first, where none stands -- through
    _write_entry, in the file's own line ends: a read or a write that fails drops to the next file, and past the last
    the call is report-only, as §2's tier 4 is. Where it wrote the unfiled file, it prints fb.unfiled. Returns path (the
    file holding the entries, else null), tier (prd, documentation, security, unfiled or report-only; null where no
    entry was left and the call was not report-only), entries ({id, outcome} each, in order: outcome written or skipped
    -- or, on a call that ended report-only, report-only, save an auto entry a file the ladder read holds, or this call
    repeats, which is skipped), rendered (each entry as rendered, the text a report-only run prints), failed ({path,
    error} of each file whose read or write failed), and paths (the file written, if any). A skipped entry is in the
    file path names, or in a file above it that the ladder read and could not append to."""
    host, entry = ctx["host"], data["entry"]
    origin, key, day = ORIGINS[entry], data["key"], host.today()
    command = data["command"] or ctx["command"]
    items = data["entries"]
    if entry == "emit-bugs":
        items = [e for e in items if e["impact"] != "polish"]
    elif entry == "emit-block":
        items = [dict(items[0], impact="blocker")]
    out = {"path": None, "tier": "report-only" if ctx["report_only"] else None, "entries": [], "rendered": [],
           "failed": [], "paths": []}
    if not items:
        if entry == "emit-auto":
            ctx["print"].append(host.lines.fill("fb.no-signal", {}))
        return out
    author = host.git_config(ctx["specs"], "user.email")
    author = author if author and "\n" not in author and "\r" not in author else "unknown"
    stem = "%s-%s-" % (key or "NOKEY", origin if command == "n/a" else command[1:])

    def rendered(resolved):
        return [_render(day, command, data["plugin_version"], origin, author, eid, e)
                for (eid, _), e in zip(resolved, items)]

    held = set()  # the ids of every file the ladder read
    if not ctx["report_only"]:
        prd = prd_dir(ctx["specs"], data["folder"], data["level"])
        prd = prd if prd is not None and os.path.isdir(prd) else None
        for tier, rel in _ladder(ctx, data, key, prd, day):
            text, why = _read(ctx, rel)
            if why is not None:
                out["failed"].append({"path": _target(ctx, rel)[0], "error": why})
                continue
            found = _ids(text or "")
            resolved = _resolve(stem, origin, items, found | held)
            held |= found  # an entry this file holds is logged: no file below it, nor the output, logs it again
            shown = rendered(resolved)
            done = dict(out, path=_target(ctx, rel)[0], tier=tier, rendered=shown,
                        entries=[{"id": eid, "outcome": outcome} for eid, outcome in resolved])
            new = [t for t, (_, outcome) in zip(shown, resolved) if outcome == "written"]
            if not new:
                return done
            norm = (text or "").replace("\r\n", "\n")
            if not norm:  # no file, or an empty one: feedback-emission §1's frontmatter first
                head = _front(host, key, prd, day) + "\n"
            else:  # one blank line between the file's last entry and the first appended
                head = "" if norm.endswith("\n\n") else "\n" if norm.endswith("\n") else "\n\n"
            body = head + "\n".join(new)
            if text and "\r\n" in text:  # appended in the file's own line ends
                body = body.replace("\n", "\r\n")
            w = _write_entry(ctx, rel, tuple(eid for eid, outcome in resolved if outcome == "written"), body,
                             "create" if text is None else "append")
            if w["ok"]:
                if tier == "unfiled":
                    ctx["print"].append(host.lines.fill("fb.unfiled", {}))
                return dict(done, path=w["path"], paths=[w["path"]])
            out["failed"].append({"path": w["path"], "error": w["error"]})
    resolved = [(eid, "report-only" if outcome == "written" else outcome)
                for eid, outcome in _resolve(stem, origin, items, held)]
    return dict(out, tier="report-only", rendered=rendered(resolved),
                entries=[{"id": eid, "outcome": outcome} for eid, outcome in resolved])


def _ladder(ctx, data, key, prd, day):
    """feedback-emission §2's files for the call, in the order its ladder tries them, each (tier, its path relative to
    SPECS_PATH): tier 1, <PRD-dir>/dev-workflows/<key>-feedback.md, where the run holds a key and <prd>, its PRD
    directory (prd_dir), stands; then tier 2's documentation branch, documentation/<docs_repo_slug>/dev-workflows/
    feedback/<date>.md, where the --command is one of DOCS_COMMANDS and docs_repo_slug is set -- the run passing it
    only where that branch takes the run, /docs-brand on its standalone path and /document in direct mode among
    them; its security branch, security/<repo_slug>/dev-workflows/feedback/<date>.md, where the --command is /scan,
    the run holds no key and repo_slug is set; and the unfiled file, dev-workflows-feedback/<key, else the date>.md,
    always last. The ladder reads SPECS_PATH and never source: tier 3, a passed directory, is not built (PD7)."""
    tiers = []
    if key is not None and prd is not None:
        path = os.path.join(prd, "dev-workflows", key + "-feedback.md")
        tiers.append(("prd", os.path.relpath(path, os.path.realpath(ctx["specs"]))))
    if ctx["command"] in DOCS_COMMANDS and data["docs_repo_slug"] is not None:
        tiers.append(("documentation",
                      "documentation/%s/dev-workflows/feedback/%s.md" % (data["docs_repo_slug"], day)))
    if ctx["command"] == "/scan" and key is None and data["repo_slug"] is not None:
        tiers.append(("security", "security/%s/dev-workflows/feedback/%s.md" % (data["repo_slug"], day)))
    tiers.append(("unfiled", "dev-workflows-feedback/%s.md" % (key or day)))
    return tiers


def _read(ctx, path):
    """The text of <path>, resolved as the seam resolves it (_target), its bytes as UTF-8 with a surrogate-escaped
    byte for any other and its line ends kept: (text, None); (None, None) where no file stands there; (None, why)
    where it lies outside SPECS_PATH or cannot be read, which the ladder takes as a failed write."""
    target, why = _target(ctx, path)
    if why is not None:
        return None, why
    try:
        with open(target, encoding="utf-8", errors="surrogateescape", newline="") as fh:
            return fh.read(), None
    except FileNotFoundError:
        return None, None
    except OSError as e:
        return None, "%s: %s" % (e.strerror or type(e).__name__, target)


def _ids(text):
    """The ids the entries of <text> hold (feedback-emission §3): each id: line inside the fenced yaml block that
    opens an entry -- the first line that is not blank after the entry's header (ENTRY_HEAD_RE), opening a fence whose
    info string is yaml -- up to the fence's close or the next header. An id: line anywhere else, in an entry's prose
    or in a fence after its first, holds no id. Line ends LF or CRLF."""
    lines = [line[:-1] if line.endswith("\r") else line for line in text.split("\n")]
    ids, i = set(), 0
    while i < len(lines):
        if not ENTRY_HEAD_RE.match(lines[i]):
            i += 1
            continue
        i += 1
        while i < len(lines) and not lines[i].strip():
            i += 1
        fence = YAML_FENCE_RE.fullmatch(lines[i]) if i < len(lines) else None
        if fence is None:
            continue
        close = re.compile(r"`{%d,}[ \t]*" % len(fence.group(1)))
        i += 1
        while i < len(lines) and not close.fullmatch(lines[i]) and not ENTRY_HEAD_RE.match(lines[i]):
            found = ID_LINE_RE.fullmatch(lines[i])
            if found:
                ids.add(found.group(2))
            i += 1
    return ids


def _resolve(stem, origin, items, ids):
    """[(id, outcome)] of each of <items>, in order (feedback-emission §3): its id <stem> and its slug, tested
    against <ids>, the ids its file holds, which this extends with each id it gives. An auto (<origin>) entry whose id
    is there, or was given earlier in the call, is skipped; a manual or prompt entry whose id is taken takes the first
    of -2, -3, ... that is free; every entry not skipped is written."""
    resolved = []
    for e in items:
        eid = stem + e["slug"]
        if origin == "auto":
            if eid in ids:  # already logged, so this auto entry is skipped
                resolved.append((eid, "skipped"))
                continue
        else:
            base, n = eid, 2
            while eid in ids:
                eid, n = "%s-%d" % (base, n), n + 1
        ids.add(eid)
        resolved.append((eid, "written"))
    return resolved


def _front(host, key, prd, day):
    """feedback-emission §1's file frontmatter: type dev-workflows-feedback; prd, the run's key, else n/a; slug
    (_file_slug)."""
    return "---\ntype: dev-workflows-feedback\nprd: %s\nslug: %s\n---\n" % (key or "n/a",
                                                                             _file_slug(host, key, prd, day))


def _file_slug(host, key, prd, day):
    """feedback-emission §1's slug: the name of <prd>, the run's PRD directory, with a leading <KIND>-<key>- or
    <key>- removed, <KIND> one of addressing §2's three folder kinds and <key> the key the directory's carrier holds,
    else, where it has none, the key the run holds -- never one read out of the name, and never an Epic run's own key
    before its PRD's, which would cut a PRD folder's name in two places for two runs; the whole name where neither
    begins it; and the date <day> where the run holds no key or no PRD directory stands."""
    if key is None or prd is None:
        return day
    name = os.path.basename(prd)
    carried = host.carrier(prd)
    for k in ([carried[1]] if carried else []) + ([key] if not carried or carried[1] != key else []):
        for prefix in ["%s-%s-" % (kind, k) for kind in host.folder_kinds] + [k + "-"]:
            if name.startswith(prefix) and len(name) > len(prefix):
                return name[len(prefix):]
    return name


def _render(day, command, version, origin, author, eid, e):
    """One entry as feedback-emission §1's example writes it: its header ## <day> — <command> — <category>; the
    fenced yaml block of §1's eight fields, in its order; the Friction and Suggested improvement paragraphs; and, on a
    prompt entry, User prompt and Resolution."""
    text = ("## %s — %s — %s\n\n```yaml\nid: %s\ndate: %s\ncommand: %s\nplugin_version: %s\norigin: %s\nauthor: %s\n"
            "category: %s\nimpact: %s\n```\n\n**Friction:** %s\n\n**Suggested improvement:** %s\n"
            % (day, command, e["category"], eid, day, command, version, origin, author, e["category"], e["impact"],
               e["friction"], e["suggested_improvement"]))
    if "user_prompt" in e:
        text += "\n**User prompt:** %s\n\n**Resolution:** %s\n" % (e["user_prompt"], e["resolution"])
    return text


def _followups(ctx, data):
    """tail followups: followup-emission's writer, of the items the user approved at its §7 preview and of
    /conformance's withdrawals (§5, *Withdrawing a follow-up*). With neither, it writes and prints nothing.
    Report-only, it writes nothing, and prints fu.misrooted for the items where the reason is misrooted, else
    fu.no-folder for those with no folder; it makes no withdrawal. Else each item lands in follow-ups.md in its own
    folder, else in unit_folder, else in folder, each as it stands (§2) -- an item with none of the three is kept in
    the report, and fu.no-folder printed for them -- and each withdrawal in its own folder's. Each file is read,
    edited (_edit) and written once through _write_entry, created where no file stands and replaced whole where one
    does, in its own line ends; an item skipped as the repeat of an open line prints fu.skip. A file an item names
    whose folder is not there, and any file that is a link or cannot be read or written, fails alone, its folder
    never made and the file left as it stood, and the call goes on to the next; a folder that is not there and that
    only withdrawals name holds no line, so each of them is not found. Where any item was written, it prints, last,
    one line of fu.written for each file written into, joined by "; " (§8 Guarded). Returns files ({path, written,
    skipped, withdrawn} of each follow-ups.md it did not fail on, standing or not, in the order the items and then
    the withdrawals first name it: written the number of items placed, skipped and withdrawn the lines), not_found
    (each withdrawal whose open line its file does not hold -- ticked, absent, or no file or folder there), failed
    ({path, error} of each file that failed), paths (each file written), and error (the failures' errors, joined by
    "; ", else null)."""
    host, items, withdrawals = ctx["host"], data["items"], data["withdrawals"]
    out = {"files": [], "not_found": [], "failed": [], "paths": [], "error": None}
    if not items and not withdrawals:
        return out
    default = data["unit_folder"] or data["folder"]
    homeless = [it for it in items if (it["folder"] or default) is None]
    if ctx["report_only"]:
        if items and ctx["reason"] == "misrooted":
            ctx["print"].append(host.lines.fill_count("fu.misrooted", len(items)))
        elif homeless:
            ctx["print"].append(host.lines.fill_count("fu.no-folder", len(homeless)))
        return out
    if homeless:
        ctx["print"].append(host.lines.fill_count("fu.no-folder", len(homeless)))
    groups = {}  # folder -> (its items, its withdrawals), in the order the items and then the withdrawals name it
    for it in items:
        if (it["folder"] or default) is not None:
            groups.setdefault(it["folder"] or default, ([], []))[0].append(it)
    for w in withdrawals:
        groups.setdefault(w["folder"], ([], []))[1].append(w)
    root, done = os.path.realpath(ctx["specs"]), []
    for folder, (its, ws) in groups.items():
        rel = os.path.relpath(os.path.join(folder, FOLLOW_UPS), root)
        path = _target(ctx, rel)[0]
        standing = os.path.isdir(folder)
        why = ("no folder there: %s" % folder if not standing
               else "a link, not a file: %s" % path if os.path.islink(path) else None)
        text = None
        if why is None:
            text, why = _read(ctx, rel)
        if why is not None:
            if not standing:  # a folder that is not there holds no line: each withdrawal is not found
                out["not_found"].extend(ws)
            if its or standing:
                out["failed"].append({"path": path, "error": why})
            continue
        new, placed, skipped, ticked, missing = _edit(text or "", its, ws)
        ctx["print"].extend(host.lines.fill("fu.skip", {}) for _ in skipped)
        out["not_found"].extend(missing)
        entry = {"path": path, "written": len(placed), "skipped": skipped, "withdrawn": [w["line"] for w in ticked]}
        if placed or ticked:
            ids = tuple(OPEN + it["line"] for it in placed) + tuple(_ticked(w) for w in ticked)
            wrote = _write_entry(ctx, rel, ids, new, "create" if text is None else "replace")
            if not wrote["ok"]:
                out["failed"].append({"path": wrote["path"], "error": wrote["error"]})
                continue
            out["paths"].append(wrote["path"])
            if placed:
                done.append((rel, len(placed)))
        out["files"].append(entry)
    if done:
        ctx["print"].append("; ".join(host.lines.fill("fu.written", {"<N>": n, "<file>": rel}) for rel, n in done))
    if out["failed"]:
        out["error"] = "; ".join(f["error"] for f in out["failed"])
    return out


def _ticked(w):
    """Withdrawal <w>'s line as its tick leaves it (followup-emission §5): - [x] <line> — <suffix>."""
    return "%s%s — %s" % (TICKED, w["line"], w["suffix"])


def _edit(text, items, withdrawals):
    """<text>, a follow-ups.md's whole text (empty where no file stands), with <withdrawals> made and <items>
    placed, as PD13 places them, in the file's own line ends -- CRLF where it holds one, else LF -- every other byte
    as it stood. A line is compared with its line end and its trailing whitespace dropped (bare), as each line the
    run passes is stripped. First each withdrawal ticks every line equal so to - [ ] <its line>, wherever it stands,
    as _ticked writes the tick, keeping that line's CRLF and dropping its trailing whitespace; a withdrawal that
    finds no such line is missing. Then each item whose - [ ] <line> equals an open line -- of the file once those
    ticks are made, or of an item placed before it -- is skipped; a ticked line is no repeat. The items not skipped
    go in, in order, as - [ ] <line> each: after the last line that is not blank before the file's first line
    opening "## ", or, where the file has no such line, after its last line that is not blank; where it has none of
    those either, at the top, with a blank line between them and a "## " line that follows. Each placed item's note
    then goes at the end, after one blank line, as a section of its own: ## <heading>, a blank line, then its body.
    Returns (the text, the items placed, the item lines skipped, the withdrawals made, the withdrawals missing)."""
    eol = "\r\n" if "\r\n" in text else "\n"
    rows = text.split("\n")  # each row without its "\n", a CRLF row keeping its "\r"

    def bare(row):  # a row as it is compared: its CRLF's "\r" and any trailing whitespace dropped
        return row.rstrip()

    ticked, missing = [], []
    for w in withdrawals:
        hits = [i for i, row in enumerate(rows) if bare(row) == OPEN + w["line"]]
        for i in hits:
            rows[i] = _ticked(w) + ("\r" if rows[i].endswith("\r") else "")
        (ticked if hits else missing).append(w)
    opens = {bare(row)[len(OPEN):] for row in rows if bare(row).startswith(OPEN)}
    placed, skipped = [], []
    for it in items:
        if it["line"] in opens:
            skipped.append(it["line"])
            continue
        opens.add(it["line"])
        placed.append(it)
    text = "\n".join(rows)
    if placed:
        block = "".join(OPEN + it["line"] + eol for it in placed)
        limit = next((i for i, row in enumerate(rows) if row.startswith("## ")), len(rows))
        last = max((i for i in range(limit) if rows[i].strip()), default=None)
        if last is None:  # no line before the first ## line, or none at all
            text = block + (eol if limit < len(rows) else "") + text
        elif last == len(rows) - 1:  # the file's last line, with no line end after it
            text = text + eol + block
        else:
            at = sum(len(row) + 1 for row in rows[:last + 1])
            text = text[:at] + block + text[at:]
        for note in (it["note"] for it in placed if it["note"]):
            norm = text.replace("\r\n", "\n")
            gap = "" if norm.endswith("\n\n") else "\n" if norm.endswith("\n") else "\n\n"
            text += (gap + "## " + note["heading"] + "\n\n" + note["body"] + "\n").replace("\n", eol)
    return text, placed, skipped, ticked, missing


_RUN = {"maintenance": _maintenance, "feedback": _feedback, "followups": _followups}


def _apply(target, text, mode):
    """The one place this module writes a file, called by _write_entry and _write_local alone: <text> appended to
    <target> (append), written whole to <target> where no file stands there (create), or in place of it through a
    temporary file beside it and os.replace, keeping the file's mode or, where none stands, giving create's
    (_kept_mode) (replace), or <target> removed (delete); the directories above it made where missing, save on a
    delete. The text is written as UTF-8, a surrogate-escaped byte as the byte it stands for, and its line ends as it
    holds them; a text UTF-8 cannot write, a lone surrogate in it, is refused before anything is made or opened.
    {ok, path, error}, error the OSError's reason and <target>; a replace that fails leaves the file as it stood."""
    if mode != "delete":
        try:
            text.encode("utf-8", "surrogateescape")
        except UnicodeEncodeError:
            return {"ok": False, "path": target, "error": "not writable as UTF-8: %s" % target}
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
    is written by <mode>, as _apply takes it; <entry_id> names the entry written, a tuple of ids where it writes
    several entries -- tail followups' are the lines it placed or ticked, as the file now holds them, even where it
    replaces the file whole to put them in -- and None for a whole file that holds no entries.
    MIDRUN-LATEWRITE's record of which run wrote which entry belongs here; TAIL-G1 records nothing per entry. Refused,
    nothing written, where the call is report-only, where SPECS_PATH is unset, where <path>'s real path, every symlink
    on it followed, is not under SPECS_PATH's, or, by _apply, where UTF-8 cannot write <text>. {ok, path, error}, path
    absolute and normalised where SPECS_PATH is set."""
    if mode not in MODES:
        raise ValueError("_write_entry: mode %r" % (mode,))
    target, why = _target(ctx, path)
    if ctx["report_only"]:
        return {"ok": False, "path": target, "error": "report-only (%s)" % ctx["reason"]}
    if why is not None:
        return {"ok": False, "path": target, "error": why}
    return _apply(target, text, mode)


def _target(ctx, path):
    """<path>, absolute or relative to ctx's specs, as the seam resolves it: (its absolute, normalised path, None) --
    <path> as given where SPECS_PATH is unset -- or (that path, why) where SPECS_PATH is unset, or where its real
    path, every symlink on it followed, is not under SPECS_PATH's."""
    specs = ctx["specs"]
    if not specs:
        return path, "SPECS_PATH is unset"
    target = os.path.abspath(os.path.join(specs, path))
    root = os.path.realpath(specs)
    if not os.path.realpath(target).startswith(root + os.sep):
        return target, "not under %s" % root
    return target, None


def _write_local(path, text, mode):
    """The writer of every file under ~/.claude/ but the run's state record, which the state module writes -- the cost
    checkpoint and the deferred-cost file, outside every repository: <path>, absolute, written by <mode>, as _apply
    takes it. Refused, nothing written, where its real path is not under ~/.claude/'s, or, by _apply, where UTF-8
    cannot write <text>. {ok, path, error}."""
    if mode not in MODES:
        raise ValueError("_write_local: mode %r" % (mode,))
    root = os.path.realpath(os.path.join(os.path.expanduser("~"), ".claude"))
    target = os.path.normpath(path)
    if not os.path.isabs(target) or not os.path.realpath(target).startswith(root + os.sep):
        return {"ok": False, "path": target, "error": "not under %s" % root}
    return _apply(target, text, mode)
