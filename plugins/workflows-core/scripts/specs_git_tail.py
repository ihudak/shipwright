"""specs_git_tail.py — the end-of-run member calls of `specs-git.py tail <call>` (TAIL-G1), for specs-git.py.

Every command's tail runs its members in one order, MEMBERS: session maintenance, feedback, follow-ups, the cost
entry, the resume pointer, and the commit, which is specs-git.py's end. A tail profile (PROFILES) names the members a
kind of stop runs, in that order; the census, docs/superpowers/specs/2026-12-09-tail-g1-census.md, fixes the set, and
this table is its one definition. SCRIPTED names, for each command, the members it runs through this script, and
missing() the members a stop's profile required that its run made no call for. CALLS maps each call to the member it
records, save that three calls record none: tail cost-relocate, which moves entries already written, and two made
mid-run, tail feedback for emit-block (PD4) and tail followups given withdrawals and no item; BUILT holds the calls
this module runs.

member() is the one entry point. It refuses, as a usage error and before anything is written, a call it cannot run:
an unknown call or command, a stamp that is no started stamp, or an input that is not what the call takes
(_validate), its message naming the property that failed and never echoing a value (_got). Where the call records a
member and the record its --started names stands (state.find), it records the attempt there before the
environment check and any other write, so a call that then fails still counts as made; runs
the environment check (_environment), which can make the call report-only; runs the call; and records the member's
outcome, done or failed, last. A call records nothing where no session id is set, where no --started is given --
<command>.json can be another run's -- or where the stamp names no record, and runs all the same. Past its usage
checks and the attempt, nothing raises: a failure is the error member returns.

Every write into the specs repository goes through _write_entry, which refuses a path whose real path is not under
the repository's, or that has a link below the repository's top, a directory of it or its own last component, and every other file this module
writes under ~/.claude/ -- the cost checkpoint and the deferred-cost file -- through _write_local; both write through
_apply, which nothing else calls. The run's state
record is written through the state module (host.state), and tail skip-cost's checkpoint by session-cost.py
--advance-only itself, as run-flags §5 step 2 runs it. The run keeps what only it knows -- the maintenance report,
which feedback entries to write, which follow-ups to offer and the user's answer to the preview, the pointer's body,
the cost labels -- and passes it in its input; this module guesses none of it. Where the run passes cost-emission
§7's inferred marker in place of the labels, tail cost applies that section's inference, which its §11 gives the
emitter (labels).

It imports nothing from specs-git.py, which hands member() a host (specs-git.py's _tail_host): its state and lines
modules, env_line, gate, carrier, redact_text, redact_env_line, env_values, today, stamp, here, not_run, key_re,
git_config, folder_kinds and session_cost, which loads session-cost.py as a module for the cost calls to read its
envelope markers and timestamp parser, and tail cost-defer its command-namespace manifest; tail cost and tail
skip-cost also run session-cost.py, as a subprocess. Python standard library only; loaded by
specs-git.py for the tail subcommand and for end --profile.
"""

import datetime
import difflib
import errno
import json
import math
import os
import re
import secrets
import subprocess
import sys
import tempfile
import time

MEMBERS = ("maintenance", "feedback", "followups", "cost", "resume", "commit")

# The census's profile set (its Result, *The profile set*), each profile's members in MEMBERS' order.
PROFILES = {
    "full": ("maintenance", "feedback", "followups", "cost", "resume", "commit"),
    "no-resume": ("maintenance", "feedback", "followups", "cost", "commit"),
    "refusal": ("cost", "commit"),
    "none": (),
}

# Command (/<name>) -> the members it runs through this script, which missing() reads.
# It stays empty until a command's own text names its stop's profile (.claude/rules/workflows-core-tail.md, *What exists*).
# tail finish hands tail resume a list of lines, each redacted by itself; a caller that hands it one text can lose a line of it to
# an address and a later @, an open item among them, so no such caller names "resume" here.
SCRIPTED = {}

# Call -> the member it records; None for a call that records none, tail cost-relocate. tail feedback for emit-block
# records none either (PD4), and nor does tail followups given withdrawals and no item, which member() reads off its
# input (_member_of).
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

# The calls member() runs; a call of CALLS that this does not hold is a usage error naming it, once its input passes.
BUILT = frozenset({"maintenance", "feedback", "followups", "cost", "skip-cost", "cost-defer", "cost-relocate",
                   "resume"})

# The input keys every call but maintenance, skip-cost and cost-relocate takes, each required (True) or optional
# (False).
COMMON = {"key": True, "folder": True, "level": False, "source": True, "plugin_version": True, "misrooted": False,
          "misrooted_notice": False}
TAKES_COMMON = frozenset(c for c in CALLS if c not in ("maintenance", "skip-cost", "cost-relocate"))
# Each call's own input keys beyond the common ones, required (True) or optional (False). cost-relocate's are all its
# own: it moves entries written already, so it takes no source and no plugin_version.
OWN = {"maintenance": {"agent": False},
       "feedback": {"entry": True, "entries": True, "command": False, "docs_repo_slug": False, "repo_slug": False},
       "followups": {"items": True, "unit_folder": False, "unit_level": False, "withdrawals": False},
       "cost": {"invocation": False, "entry_command": False, "phase": True, "role": True, "target_command": False,
                "run_role": False, "report_only": False, "docs_repo_slug": False, "repo_slug": False},
       "resume": {"body": True},
       "skip-cost": {"invocation": False},
       "cost-defer": {"invocation": True, "plugin": True, "target_command": True, "epic": False, "skip": False},
       "cost-relocate": {"files": True, "folder": True, "level": True, "key": True, "misrooted": False,
                         "misrooted_notice": False}}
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
DOCS_COMMANDS = ("/docs-init", "/docs-audit", "/docs-write", "/docs-verify", "/docs-capture", "/docs-drift",
                 "/docs-brand", "/document")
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

# cost-emission §7's attribution table, command (its row name) -> (phase, role), None for a row whose labels §7
# infers, which a caller marks inferred. tc_labels_table holds it to the reference's table.
COST_LABELS = {
    "/specify": ("specification", "pe"), "/update-spec": ("specification", "pe"), "/epics": ("epic-refinement", "pe"),
    "/design": ("planning", "dev"), "/implement": ("implementation", "dev"), "/fix": ("implementation", "dev"), "/ready": ("readiness", "dev"),
    "/document": ("documenting", "dev"), "/release-notes": None, "/idea": ("prd-creation", "pm"),
    "/create-prd": ("prd-creation", "pm"), "/update-prd": ("prd-update", "pm"), "/create-ard": ("architecture", "pa"),
    "/frames": None, "/conformance": None, "/scan": None, "/brd-build": ("brd-to-prd", "pm"), "/brd-intake": ("brd-to-prd", "pm"),
    "/prd-ground": ("brd-to-prd", "pm"), "/brd-split": ("brd-to-prd", "pm"), "/brd-interview": ("brd-to-prd", "pm"),
    "/brd-package": ("brd-to-prd", "pm"), "/brd-reconcile": ("brd-to-prd", "pm"), "/prd-proposal": ("proposal", "pm"),
    "/brd-proposal": ("proposal", "pm"), "/prompt": None, "/feedback": None, "/prompt-brainstorm": None,
    "/prompt-grill-me": None, "/diagnose-session": None, "/docs-brand": ("docs-scaffold", "dev"),
    "/docs-init": ("docs-scaffold", "dev"), "/docs-audit": ("docs-audit", "dev"), "/docs-write": ("documenting", "dev"),
    "/docs-verify": ("documenting", "dev"), "/docs-capture": ("documenting", "dev"),
    "/docs-drift": ("documenting", "dev"),
}
INFERRED = "inferred"  # the marker cost-emission §11 takes in place of an inferred row's phase and role
# §7's inferences, each branch's pair: /release-notes by whether a specification.md or design.md stands under the
# PRD dir; /frames by the kind its folder's carrier asserts, brd alone giving brd-to-prd, every other kind and none
# prd-creation; /conformance's role by where addressing §4.1 places its folder, its phase conformance and its role
# n/a where no folder resolved; /scan's role, its phase security-audit, the run_role passed where it is dev or sec,
# else n/a; and the n/a case, a target of n/a or one with nothing to inherit.
RELEASE_NOTES = {False: ("prd-creation", "pm"), True: ("documenting", "dev")}
FRAMES_BRD, FRAMES_OTHER = ("brd-to-prd", "pm"), ("prd-creation", "pm")
CONFORMANCE_ROLES = {"epic": "dev", "prd": "pe", "brd": "pe"}
SCAN_ROLES = ("dev", "sec")
NO_PHASE = ("plugin-feedback", "n/a")
# The rows whose labels §7 inherits from target_command: the four feedback commands and /diagnose-session.
INHERITING = ("/prompt", "/feedback", "/prompt-brainstorm", "/prompt-grill-me", "/diagnose-session")
# cost-emission §13's two commands that cede the session: each writes a §13.1 record (tail cost-defer) and calls no
# emit-cost, so neither runs tail cost, skip-cost or cost-relocate.
DEFERRING = ("/prompt-brainstorm", "/prompt-grill-me")
SKILL_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]*")  # a command's name as the Skill tool and an envelope give it
ENTRY_COMMAND_RE = re.compile(r"/[a-z][a-z0-9-]*(?: \([a-z0-9][a-z0-9 -]*\))?")  # /document (keyed mode)
SESSION_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")  # a transcript's session id, which a path and a field take
ARGS_OPEN, ARGS_CLOSE = "<command-args>", "</command-args>"  # an envelope's arguments, after its name
MEASURE_TIMEOUT = 120  # seconds session-cost.py may run
CWD_FALLBACK_AGE = 24 * 3600  # seconds: the cwd fallback reads a transcript modified within this long (_project_dirs)
COST_TOKENS = ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens")
# cost-emission §6.1's <reason> for each note it gives words to; unpriced-inference-geo:<value> takes cost.why-geo.
WHY = {"unpriced-model": "cost.why-model", "unpriced-speed:fast": "cost.why-fast",
       "unpriced-long-context": "cost.why-long"}
GEO_NOTE = "unpriced-inference-geo:"
TIER_ORDER = ("prd", "documentation", "security", "pending")  # cost-emission §8's files, in its ladder's order
COST_HEAD_RE = re.compile(r"## [0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z — ")  # §6's entry header
FIELD_RE = re.compile(r"([a-z_]+):[ \t]*(.*?)[ \t]*")  # a top-level key: value line of an entry's yaml block
# A plain YAML scalar an entry writes as it stands: a letter or <, then letters, digits and ._:/@+<>-, never ending in
# ':'; and the words a YAML reader takes for another type. Any other value is written as a JSON string.
PLAIN_RE = re.compile(r"[A-Za-z<](?:[A-Za-z0-9._:/@+<>-]*[A-Za-z0-9._/@+<>-])?")
YAML_WORDS = frozenset(("null", "true", "false", "yes", "no", "on", "off", "y", "n"))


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
        raise _usage(host, "tail takes one of: %s, got %s" % (", ".join(CALLS), _got(call)))
    if not isinstance(command, str) or not state.COMMAND_RE.fullmatch(command):
        raise _usage(host, "--command is /<name>, got %s" % _got(command))
    if started is not None and not state.STARTED_RE.fullmatch(started):
        raise _usage(host, "--started takes the started stamp start returned, got %s" % _got(started))
    data = _validate(host, call, specs, data, command)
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


def _validate(host, call, specs, data, command=None):
    """<data>, <call>'s input for a run of <command> (the --command; None where a test calls this alone), checked
    (PD10) and returned as a copy holding each optional key's default: an unknown key, a missing required key or a
    wrong type is a usage error. A call in TAKES_COMMON takes COMMON's keys: key, a key of addressing §1's grammar or
    null; folder, a path absolute or relative to <specs>, or null, kept as its real path, which must lie under
    realpath(<specs>)/specifications/ (PD6), and at level epic below a folder there, the PRD directory prd_dir gives;
    level, brd, prd, epic or null, required where folder is set; source, specs, directory or none; plugin_version, a
    version of letters, digits, '.', '+', '_' and '-' (VERSION_RE); misrooted, a boolean, false where absent;
    misrooted_notice, a list of lines, [] where absent. maintenance takes agent alone, impl-maintenance or
    defect-reporter; skip-cost takes invocation alone (_skip_input); cost-relocate takes keys of its own alone
    (_relocate_input); feedback, followups, cost, cost-defer and resume take their own keys too (_feedback_input,
    _followups_input, _cost_input, _defer_input, _resume_input)."""
    if not isinstance(data, dict):
        raise _usage(host, "tail's input is one JSON object")
    keys = dict(OWN.get(call, {}), **(COMMON if call in TAKES_COMMON else {}))
    for k in sorted(data):
        if k not in keys:
            raise _usage(host, "tail %s takes no input key but %s, got %s" % (call, ", ".join(keys) or "none",
                                                                             _got(k)))
    for k in keys:
        if keys[k] and k not in data:
            raise _usage(host, "tail %s's input lacks %s" % (call, k))
    out = dict(data)
    if call == "maintenance" and out.get("agent") not in (None,) + AGENTS:
        raise _usage(host, "agent is one of %s, got %s" % (", ".join(AGENTS), _got(out["agent"])))
    if call in TAKES_COMMON:
        out.update(_common(host, specs, out))
    if call == "feedback":
        out.update(_feedback_input(host, out))
    if call == "followups":
        out.update(_followups_input(host, specs, out))
    if call == "cost":
        out.update(_cost_input(host, out, command))
    if call == "resume":
        out.update(_resume_input(host, out))
    if call == "skip-cost":
        out.update(_skip_input(host, out, command))
    if call == "cost-defer":
        out.update(_defer_input(host, out, command))
    if call == "cost-relocate":
        out.update(_relocate_input(host, specs, out, command))
    return out


def _common(host, specs, data):
    """COMMON's keys of <data> checked, with their defaults and folder's real path (_validate)."""
    key = data["key"]
    if key is not None and not (isinstance(key, str) and host.key_re.fullmatch(key)):
        raise _usage(host, "key is a key of addressing §1's grammar, or null, got %s" % (_got(key),))
    folder, level = _placed(host, specs, data.get("folder"), data.get("level"), "folder", "level")
    if data["source"] not in SOURCES:
        raise _usage(host, "source is one of %s, got %s" % (", ".join(SOURCES), _got(data["source"])))
    if not (isinstance(data["plugin_version"], str) and VERSION_RE.fullmatch(data["plugin_version"])):
        raise _usage(host, "plugin_version is a version, of letters, digits, '.', '+', '_' and '-', got %s"
                     % (_got(data["plugin_version"]),))
    return dict(_flags(host, data), folder=folder, level=level)


def _flags(host, data):
    """<data>'s misrooted, a boolean, false where absent, and misrooted_notice, a list of lines, [] where absent,
    checked (_validate)."""
    misrooted = data.get("misrooted", False)
    if not isinstance(misrooted, bool):
        raise _usage(host, "misrooted is true or false, got %s" % (_got(misrooted),))
    notice = data.get("misrooted_notice", [])
    if not isinstance(notice, list) or not all(isinstance(n, str) for n in notice):
        raise _usage(host, "misrooted_notice is a list of lines")
    return {"misrooted": misrooted, "misrooted_notice": list(notice)}


def _placed(host, specs, folder, level, name, level_name, required=False):
    """(<folder> as its real path, <level>), checked as _validate checks folder and level, <name> and <level_name> the
    keys a usage error names: <folder>, a path absolute or relative to <specs>, or null where not <required>, which
    must lie under realpath(<specs>)/specifications/ (PD6), and at level epic below a folder there; <level>, brd (or
    container, as address.py calls it), prd, epic or null, required where <folder> is set."""
    if folder is None and required:
        raise _usage(host, "%s is a path, got None" % name)
    if folder is not None and not (isinstance(folder, str) and folder):
        raise _usage(host, "%s is a path, or null, got %s" % (name, _got(folder)))
    level = "brd" if level == "container" else level  # address.py's word for a BRD's folder
    if level is not None and level not in LEVELS:
        raise _usage(host, "%s is one of %s, or null, got %s" % (level_name, ", ".join(LEVELS), _got(level)))
    if folder is not None and level is None:
        raise _usage(host, "%s is required where %s is set" % (level_name, name))
    if folder is not None:
        if not specs:
            raise _usage(host, "%s %s names no folder under SPECS_PATH, which is unset" % (name, _got(folder)))
        if "\x00" in folder:
            raise _usage(host, "%s is a path, with no NUL, got %s" % (name, _got(folder)))
        folder, why = _contained(specs, folder, level)
        if why is not None:
            raise _usage(host, "%s %s %s" % (name, _got(folder), why))
    return folder, level


def _contained(specs, folder, level):
    """(<folder>'s real path, None) where it lies under realpath(<specs>)/specifications/ (PD6), and at level epic
    below a folder there, the PRD directory prd_dir gives; else (that path, why). <folder> is absolute or relative to
    <specs>."""
    under = os.path.join(os.path.realpath(specs), "specifications") + os.sep
    real = os.path.realpath(os.path.join(specs, folder))
    if not real.startswith(under):
        return real, "is not under %s" % under
    if level == "epic" and not os.path.dirname(real).startswith(under):  # no PRD folder above it (prd_dir)
        return real, "is at level epic with no folder above it under %s" % under
    return real, None


def _feedback_input(host, data):
    """tail feedback's own keys of <data> checked (_validate), with their defaults: entry, one of ORIGINS; command,
    the entries' command: field, /<name>, a mode in parentheses after it or not, or n/a on emit-manual and emit-prompt, null (the --command) where absent;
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
        raise _usage(host, "entry is one of %s, got %s" % (", ".join(ORIGINS), _got(entry)))
    named = entry in ("emit-manual", "emit-prompt")  # whose command may be n/a (feedback-emission §6)
    command = data.get("command")
    if command is not None and not (isinstance(command, str) and (ENTRY_COMMAND_RE.fullmatch(command)
                                                                  or (named and command == "n/a"))):
        raise _usage(host, "command is /<name>%s, got %s" % (", or n/a" if named else "", _got(command)))
    slugs = _slugs(host, data)
    items = data["entries"]
    if not isinstance(items, list):
        raise _usage(host, "entries is a list, got %s" % (_got(items),))
    if entry == "emit-block" and len(items) != 1:
        raise _usage(host, "emit-block takes one entry, got %d" % len(items))
    prose = ("friction", "suggested_improvement") + (("user_prompt", "resolution") if entry == "emit-prompt" else ())
    keys = ("category", "impact", "slug") + prose
    entries = []
    for n, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise _usage(host, "entry %d of entries is an object, got %s" % (n, _got(item)))
        for k in sorted(item):
            if k not in keys:
                raise _usage(host, "entry %d takes no key but %s, got %s" % (n, ", ".join(keys), _got(k)))
        for k in keys:
            if k not in item and not (k == "impact" and entry == "emit-block"):
                raise _usage(host, "entry %d lacks %s" % (n, k))
        if not (isinstance(item["category"], str) and SLUG_RE.fullmatch(item["category"])):
            raise _usage(host, "entry %d's category is kebab-case, got %s" % (n, _got(item["category"])))
        if "impact" in item and item["impact"] not in IMPACTS:
            raise _usage(host, "entry %d's impact is one of %s, got %s" % (n, ", ".join(IMPACTS), _got(item["impact"])))
        if not (isinstance(item["slug"], str) and SLUG_RE.fullmatch(item["slug"])):
            raise _usage(host, "entry %d's slug is kebab-case, got %s" % (n, _got(item["slug"])))
        for k in prose:
            if not (isinstance(item[k], str) and item[k].strip() and _utf8(item[k]) and "\x00" not in item[k]):
                raise _usage(host, "entry %d's %s is a string holding text, in UTF-8, with no NUL, got %s"
                             % (n, k, _got(item[k])))
        entries.append(dict(item, **{k: item[k].replace("\r\n", "\n").strip() for k in prose}))
    return dict(slugs, command=command, entries=entries)


def _slugs(host, data):
    """<data>'s docs_repo_slug and repo_slug, each checked to be one path segment of letters, digits, '.', '_' and '-'
    that is not dots alone, or null, which it is where absent."""
    for k in ("docs_repo_slug", "repo_slug"):
        v = data.get(k)
        if v is not None and not (isinstance(v, str) and SEGMENT_RE.fullmatch(v) and v.strip(".")):
            raise _usage(host, "%s is one path segment of letters, digits, '.', '_' and '-', not dots alone, or null, "
                               "got %s" % (k, _got(v)))
    return {"docs_repo_slug": data.get("docs_repo_slug"), "repo_slug": data.get("repo_slug")}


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
        raise _usage(host, "items is a list, got %s" % (_got(items),))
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
                raise _usage(host, "%s's note body is a string holding text, in UTF-8, with no NUL, got %s"
                             % (what, _got(body)))
            note = {"heading": _one_line(host, note["heading"], what + "'s note heading"),
                    "body": body.replace("\r\n", "\n").replace("\r", "\n").strip()}
        key = item.get("key")
        if key is not None and not (isinstance(key, str) and host.key_re.fullmatch(key)):
            raise _usage(host, "%s's key is a key of addressing §1's grammar, or null, got %s" % (what, _got(key)))
        folder, level = _placed(host, specs, item.get("folder"), item.get("level"), what + "'s folder",
                                what + "'s level")
        if folder is not None and unit_folder is not None:
            raise _usage(host, "unit_folder is never set beside an item's folder (followup-emission §8), and %s names "
                               "folder %s" % (what, _got(folder)))
        kept.append({"line": _one_line(host, item["line"], what + "'s line"), "note": note, "folder": folder,
                     "level": level, "key": key})
    withdrawals = data.get("withdrawals", [])
    if not isinstance(withdrawals, list):
        raise _usage(host, "withdrawals is a list, got %s" % (_got(withdrawals),))
    edits = []
    for n, w in enumerate(withdrawals, 1):
        what = "withdrawal %d" % n
        _keys(host, w, what, ("line", "suffix", "folder", "level"), ())
        suffix = _one_line(host, w["suffix"], what + "'s suffix")
        form = SUFFIX_RE.fullmatch(suffix)
        if form is None or not host.key_re.fullmatch(form.group(1)):
            raise _usage(host, "%s's suffix is followup-emission §5's withdrawn: <KEY>/[DD#n], with (requirement "
                               "withdrawn) or (orphaned) after it or not, got %s" % (what, _got(suffix)))
        folder, level = _placed(host, specs, w["folder"], w["level"], what + "'s folder", what + "'s level",
                                required=True)
        edits.append({"line": _one_line(host, w["line"], what + "'s line"), "suffix": suffix, "folder": folder,
                      "level": level})
    return {"items": kept, "unit_folder": unit_folder, "unit_level": unit_level, "withdrawals": edits}


RESUME_DIR = "resume"  # under <PRD-dir>/dev-workflows/: one pointer file per run (_resume_name)
RESUME_CAP = 65536  # at most redact_text's own cap (tr_cap), which cuts a longer text, so no body is cut: a longer one is refused
LINES_CAP = 8 << 20  # of a body handed over as lines, each redacted by itself: a pointer can carry on hundreds of open items


def _got(value):
    """What a usage error says of a value it refuses: its type, and its length where it has one, never the value, since
    a field the run composed can hold a credential that main() would print unredacted on the usage line."""
    n = len(value) if isinstance(value, (str, bytes, list, tuple, dict)) else None
    return type(value).__name__ + (" of length %d" % n if n is not None else "")


def _resume_input(host, data):
    """tail resume's own key of <data> checked (_validate): body, the pointer's whole text as the run composed it by
    session-hygiene §1, or a list of its lines, as tail finish hands it over, none holding a line end, each then redacted by itself
    (_redacted): text, in UTF-8, with no NUL, of at most RESUME_CAP characters, or as many in each line and LINES_CAP in all, since
    redact_text would otherwise cut it; returned as it stands, its line ends kept. A usage error names the property that failed and
    never the text (_got)."""
    body = data["body"]
    lines = body if isinstance(body, list) and all(isinstance(x, str) and not re.search(r"[\r\n]", x) for x in body) else None
    if lines is None and not isinstance(body, str):
        raise _usage(host, "body is a string, or a list of lines, got %s" % _got(body))
    text = body if lines is None else "\n".join(lines)
    if not text.strip():
        raise _usage(host, "body holds text, got %s" % _got(body))
    if not _utf8(text):
        raise _usage(host, "body is in UTF-8, got %s" % _got(body))
    if "\x00" in text:
        raise _usage(host, "body holds no NUL, got %s" % _got(body))
    if lines is None and len(body) > RESUME_CAP:
        raise _usage(host, "body is at most %d characters, got %s" % (RESUME_CAP, _got(body)))
    if lines is not None and (len(text) > LINES_CAP or any(len(x) > RESUME_CAP for x in lines)):
        raise _usage(host, "body is at most %d characters, and %d in a line, got %s" % (LINES_CAP, RESUME_CAP, _got(body)))
    return {"body": body if lines is None else list(lines)}


def _cost_input(host, data, command):
    """tail cost's own keys of <data> checked (_validate) for a run of <command>, with their defaults. invocation
    (_invocation), null where absent; phase and role, both inferred or neither, else cost-emission
    §7's labels as the run passes them, each kebab-case, role n/a too; entry_command, the entry's command:, the
    --command with a mode in parentheses after it or not, null (the --command) where absent; target_command, a row
    name, /<name>, or n/a, and run_role, a string, each null where absent and only read by labels; report_only, a
    boolean, false where absent; docs_repo_slug and repo_slug (_slugs). The --command, where given, must be a row of
    §7's table (COST_LABELS) and not one of the two that defer (_emitter), and inferred is taken only by a row §7
    infers for."""
    invocation = _invocation(host, data)
    phase, role = data["phase"], data["role"]
    if (phase == INFERRED) != (role == INFERRED):
        raise _usage(host, "phase and role are both inferred or neither, got %s and %s" % (_got(phase), _got(role)))
    if phase != INFERRED:
        if not (isinstance(phase, str) and SLUG_RE.fullmatch(phase)):
            raise _usage(host, "phase is a cost-emission §7 label, kebab-case, or inferred, got %s" % (_got(phase),))
        if not (isinstance(role, str) and (SLUG_RE.fullmatch(role) or role == "n/a")):
            raise _usage(host, "role is a cost-emission §7 label, kebab-case or n/a, or inferred, got %s"
                         % (_got(role),))
    _emitter(host, "cost", command)
    if command is not None and phase == INFERRED and COST_LABELS[command] is not None:
        raise _usage(host, "phase and role are inferred only for a command cost-emission §7 infers them for, and %s's "
                           "are %s and %s" % ((command,) + COST_LABELS[command]))
    entry_command = data.get("entry_command")
    if entry_command is not None and not (isinstance(entry_command, str) and ENTRY_COMMAND_RE.fullmatch(entry_command)
                                          and (command is None or entry_command.split(" ")[0] == command)):
        raise _usage(host, "entry_command is the --command, with a mode in parentheses after it or not, got %s"
                     % (_got(entry_command),))
    target = _target_command(host, data.get("target_command"))
    run_role = data.get("run_role")
    if run_role is not None and not isinstance(run_role, str):
        raise _usage(host, "run_role is a string, or null, got %s" % (_got(run_role),))
    report_only = data.get("report_only", False)
    if not isinstance(report_only, bool):
        raise _usage(host, "report_only is true or false, got %s" % (_got(report_only),))
    return dict(_slugs(host, data), invocation=invocation, entry_command=entry_command, target_command=target,
                run_role=run_role, report_only=report_only)


def _invocation(host, data):
    """<data>'s invocation, checked and returned as a copy: an object holding skill, the command's name as an envelope
    and the Skill tool give it (SKILL_RE, no slash), and args, a string, both only compared (resolve_transcript); None where
    absent, which tail cost and tail skip-cost take, the session's id naming the transcript then."""
    invocation = data.get("invocation")
    if invocation is None:
        return None
    _keys(host, invocation, "invocation", ("skill", "args"), ())
    if not (isinstance(invocation["skill"], str) and SKILL_RE.fullmatch(invocation["skill"])):
        raise _usage(host, "invocation's skill is a command's name, of letters, digits, '.', '_', ':' and '-', got %s"
                     % (_got(invocation["skill"]),))
    if not isinstance(invocation["args"], str):
        raise _usage(host, "invocation's args is a string, got %s" % (_got(invocation["args"]),))
    return dict(invocation)


def _target_command(host, target):
    """<target>, a target_command, checked: a cost-emission §7 row name, /<name>, or n/a, or null."""
    if target is not None and not (isinstance(target, str) and (host.state.COMMAND_RE.fullmatch(target)
                                                                or target == "n/a")):
        raise _usage(host, "target_command is a cost-emission §7 row name, /<name>, or n/a, got %s" % (_got(target),))
    return target


def _emitter(host, call, command):
    """<command>, the --command of tail <call>, checked to be a command that runs emit-cost: a row of cost-emission
    §7's table (COST_LABELS), and not one of the two that defer (DEFERRING), which call no emit-cost (§11). None, where
    a test calls _validate alone, is not checked."""
    if command is not None and (command not in COST_LABELS or command in DEFERRING):
        raise _usage(host, "tail %s takes a --command cost-emission §7 gives a row, other than the two that defer "
                           "(§13), got %s" % (call, _got(command)))


def _skip_input(host, data, command):
    """tail skip-cost's input checked (_validate): invocation alone (_invocation), as run-flags §5 takes none but the
    run's own; its --command runs emit-cost (_emitter)."""
    _emitter(host, "skip-cost", command)
    return {"invocation": _invocation(host, data)}


def _defer_input(host, data, command):
    """tail cost-defer's own keys of <data> checked (_validate) for a run of <command>, with their defaults. The
    --command is one of the two commands cost-emission §13 lets defer (DEFERRING). invocation (_invocation); plugin,
    the plugin that ships the --command, which session-cost.py's command-namespaces.json, the §2 manifest, must name as
    shipping it; target_command (_target_command), required, since §11 calls its omission a caller error; epic, the
    key where the folder is at level epic and null otherwise, as a self-measured entry is keyed (§13.1), that value
    where absent; and skip, a boolean, false where absent."""
    if command is not None and command not in DEFERRING:
        raise _usage(host, "tail cost-defer takes a --command cost-emission §13 lets defer, %s, got %s"
                     % (" or ".join(DEFERRING), _got(command)))
    invocation = _invocation(host, data)
    plugin = data["plugin"]
    if command is not None:
        sc = host.session_cost()
        shipped = sc.load_namespace_map(sc.DEFAULT_NAMESPACE_MAP) or {}
        if not (isinstance(plugin, str) and command[1:] in shipped.get(plugin, ())):
            raise _usage(host, "plugin is the plugin command-namespaces.json names as shipping %s, got %s"
                         % (command, _got(plugin)))
    elif not (isinstance(plugin, str) and SLUG_RE.fullmatch(plugin)):
        raise _usage(host, "plugin is a plugin's name, got %s" % (_got(plugin),))
    if data["target_command"] is None:
        raise _usage(host, "target_command is a cost-emission §7 row name, /<name>, or n/a, got None")
    target = _target_command(host, data["target_command"])
    epic = data["key"] if data["level"] == "epic" else None
    if "epic" in data and data["epic"] != epic:
        raise _usage(host, "epic is the key where the folder is at level epic, and null otherwise (cost-emission "
                           "§13.1), so %s here, got %s" % (_got(epic), _got(data["epic"])))
    skip = data.get("skip", False)
    if not isinstance(skip, bool):
        raise _usage(host, "skip is true or false, got %s" % (_got(skip),))
    return {"invocation": invocation, "plugin": plugin, "target_command": target, "epic": epic, "skip": skip}


def _relocate_input(host, specs, data, command):
    """tail cost-relocate's keys of <data> checked (_validate) for a run of <command>, which runs emit-cost
    (_emitter): key, addressing §1's grammar or null; folder and level, the PRD directory's folder as _placed checks
    them, folder required; misrooted and misrooted_notice (_flags); and files, a list of the pending files the user
    chose at cost-emission §9's offer, each absolute or relative to <specs> and named as dev-workflows-cost/
    pending-*.md directly under realpath(<specs>), its last part unresolved, so that a link there is the call's to
    refuse; each kept as that path relative to realpath(<specs>), and none named twice."""
    _emitter(host, "cost-relocate", command)
    key = data["key"]
    if key is not None and not (isinstance(key, str) and host.key_re.fullmatch(key)):
        raise _usage(host, "key is a key of addressing §1's grammar, or null, got %s" % (_got(key),))
    folder, level = _placed(host, specs, data["folder"], data["level"], "folder", "level", required=True)
    files = data["files"]
    if not isinstance(files, list):
        raise _usage(host, "files is a list, got %s" % (_got(files),))
    root = os.path.realpath(specs)
    kept = []
    for n, f in enumerate(files, 1):
        if not (isinstance(f, str) and f and "\x00" not in f):
            raise _usage(host, "file %d of files is a path, got %s" % (n, _got(f)))
        given = os.path.abspath(os.path.join(specs, f))
        name = os.path.basename(given)
        rel = os.path.relpath(os.path.join(os.path.realpath(os.path.dirname(given)), name), root)
        if os.path.dirname(rel) != "dev-workflows-cost" or not (name.startswith("pending-") and name.endswith(".md")):
            raise _usage(host, "file %d of files is a pending file, dev-workflows-cost/pending-*.md under SPECS_PATH, "
                               "got %s" % (n, _got(f)))
        if rel in kept:
            raise _usage(host, "file %d of files names the same file as file %d" % (n, kept.index(rel) + 1))
        kept.append(rel)
    return dict(_flags(host, data), key=key, folder=folder, level=level, files=kept)


def _keys(host, obj, what, required, optional):
    """<obj>, named <what> in a usage error, checked to be an object holding every key of <required> and no key outside
    <required> and <optional>."""
    if not isinstance(obj, dict):
        raise _usage(host, "%s is an object, got %s" % (what, _got(obj)))
    for k in sorted(obj):
        if k not in required and k not in optional:
            raise _usage(host, "%s takes no key but %s, got %s" % (what, ", ".join(required + optional), _got(k)))
    for k in required:
        if k not in obj:
            raise _usage(host, "%s lacks %s" % (what, k))


def _one_line(host, text, what):
    """<text>, named <what> in a usage error, with its surrounding whitespace dropped: a string holding text, in UTF-8,
    with no control character but tab in it -- no line feed or carriage return, so that it cannot open a line of its
    own in the file, and no NUL, which makes git take the file for binary and its union merge refuse it."""
    if not (isinstance(text, str) and text.strip() and _utf8(text) and not any(c < " " and c != "\t" for c in text)):
        raise _usage(host, "%s is one line of text, in UTF-8, with no control character but tab, got %s"
                     % (what, _got(text)))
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
    # the specs repository's user.email, the global one where there is no such repository (host.git_config), else unknown
    author = host.git_config(ctx["specs"], "user.email")
    author = author if author and "\n" not in author and "\r" not in author else "unknown"
    stem = "%s-%s-" % (key or "NOKEY", origin if command == "n/a" else command.split(" ")[0][1:])  # no mode in an id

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
    where it lies outside SPECS_PATH, has a link below SPECS_PATH -- a directory of it or its own last component,
    which would read another file's text as this one's -- or cannot be read, which the ladder takes as a failed
    write."""
    target, why = _target(ctx, path)
    if os.path.islink(target):  # first, so that a link out of SPECS_PATH is named as one too
        return None, "a link, not a file: %s" % target
    if why is not None:
        return None, why
    via = _linked_dir(ctx["specs"], target)
    if via is not None:
        return None, "a link in the path, not a directory: %s" % via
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
    fu.unwritable for each folder of an item and fu.no-folder for those with none; it makes no withdrawal. Else each item lands in follow-ups.md in its own
    folder, else in unit_folder, else in folder, each as it stands (§2) -- an item with none of the three is kept in
    the report, and fu.no-folder printed for them -- and each withdrawal in its own folder's. Each file is read,
    edited (_edit) and written once through _write_entry, created where no file stands and replaced whole where one
    does, in its own line ends, and read and edited again where something else wrote it meanwhile (TRIES); the items of a folder
    that cannot be written (writable) stay in the report, fu.unwritable printed for it; an item
    skipped as the repeat of an open line prints fu.skip. A file an item names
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
            return out
        kept = [it["folder"] or default for it in items if (it["folder"] or default) is not None]
        for folder in dict.fromkeys(kept):
            ctx["print"].append(host.lines.fill("fu.unwritable", {"<folder>": os.path.relpath(folder, os.path.realpath(ctx["specs"])), "<n>": kept.count(folder)}))
        if homeless:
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
        if its and standing and not writable(folder):
            ctx["print"].append(host.lines.fill("fu.unwritable", {"<folder>": os.path.relpath(folder, root), "<n>": len(its)}))
            if not ws:
                continue
            its = []
        why, did, wrote = _edited(ctx, rel, its, ws) if standing else ("no folder there: %s" % folder, None, None)
        if why is not None:
            if not standing:  # a folder that is not there holds no line: each withdrawal is not found
                out["not_found"].extend(ws)
            if its or standing:
                out["failed"].append({"path": path, "error": why})
            continue
        placed, skipped, ticked, missing = did
        ctx["print"].extend(host.lines.fill("fu.skip", {}) for _ in skipped)
        out["not_found"].extend(missing)
        entry = {"path": path, "written": len(placed), "skipped": skipped, "withdrawn": [w["line"] for w in ticked]}
        if wrote is not None:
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


def writable(folder):
    """Whether <folder>'s follow-ups.md can be written (followup-emission §2): the folder can, and the file where it stands."""
    path = os.path.join(folder, FOLLOW_UPS)
    return os.access(folder, os.W_OK) and (not os.path.exists(path) or os.access(path, os.W_OK))


def _edited(ctx, rel, items, withdrawals):
    """The follow-ups.md <rel> read, edited (_edit) and written, all of it again where something else wrote it after it was
    read, TRIES times in all: (why it could not be read, else None; what _edit did, without the text; _write_entry's answer,
    None where there was nothing to write)."""
    for _ in range(TRIES):
        text, why = _read(ctx, rel)
        if why is not None:
            return why, None, None
        new, *did = _edit(text or "", items, withdrawals)
        placed, _skipped, ticked, _missing = did
        if not placed and not ticked:
            return None, did, None
        ids = tuple(OPEN + it["line"] for it in placed) + tuple(_ticked(w) for w in ticked)
        wrote = _write_entry(ctx, rel, ids, new, "create" if text is None else "replace", held=text)
        if not wrote.get("taken"):
            break
    return None, did, wrote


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


def _redacted(host, body):
    """(<body> redacted, the 1-based numbers of the lines of <body> that the redaction changed or removed):
    redact_text over the whole body, the family's one redaction rule, fail-closed -- which strips from a "://" through
    the last "@" before the next run holding another "://", across line breaks, so a later "@" after a URL line -- an
    email address, a name@version package specifier, an scp-like git@host: remote -- removes every line between, a
    "Next step" line among them -- and then a line diff (difflib, autojunk off) of the body's lines against the redacted
    text's, which lists every original line not carried through unchanged: a line the rule changed or removed
    outright, and, for an insertion, the original line at its position, so that nothing is lost silently and the list
    is never empty where the body changed. PD14, as amended. A list of lines is redacted line by line, so that an address in
    one takes nothing of another: a line that holds an open item stands, whatever the redaction cut out of it."""
    if isinstance(body, list):
        kept = [host.redact_text(line) for line in body]
        return "\n".join(kept), [n for n, (a, b) in enumerate(zip(body, kept), 1) if a != b]
    after = host.redact_text(body)
    before_lines, after_lines = body.split("\n"), after.split("\n")
    changed = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, before_lines, after_lines, autojunk=False).get_opcodes():
        if tag != "equal":
            changed.extend(range(i1 + 1, i2 + 1) if i2 > i1 else [min(i1 + 1, len(before_lines))])
    return after, changed


def _resume_name(session, now):
    """The file name of one run's pointer, <stamp>-<id8>.md: <stamp> <now>, in UTC, as YYYYMMDDTHHMMSSZ; <id8> the first
    eight characters of <session> (CLAUDE_CODE_SESSION_ID, None where unset) once lowercased and stripped of every
    character outside [a-z0-9], and, where that leaves fewer than eight, eight random hex ones."""
    id8 = re.sub(r"[^a-z0-9]", "", (session or "").lower())[:8]
    if len(id8) < 8:
        id8 = secrets.token_hex(4)
    return "%s-%s.md" % (now.strftime("%Y%m%dT%H%M%SZ"), id8)


def _resume(ctx, data):
    """tail resume: session-hygiene §1's *Location* for the resume pointer, the body the run composed. Report-only, it
    writes nothing, and prints rp.no-specs where SPECS_PATH is unset or not writable (the reasons unset and
    unwritable) and nothing under misrooted, whose notice the environment check printed or the run already holds. Else,
    where the PRD directory (prd_dir) is a directory there, the body -- redact_text over the whole body (_redacted),
    a final line end added where it has none, "\r\n" where the body's first line end is one -- is written through
    _write_entry to a new file, <PRD-dir>/dev-workflows/resume/<_resume_name>, created and never overwritten (create),
    so where the name already stands it is written in the next second, under that one's name, and where that stands too, in the one
    after; then it is a failed write, which prints rp.taken and sets error; no other file there is
    changed or removed, another run's pointer or the legacy resume.md. Where the run resolved no folder, or the folder
    is not a directory there, nothing is written and nothing printed. A write the seam refuses, a link in its path
    among them, and any other write that fails, prints rp.no-specs and sets error. Returns path (the pointer's file,
    null where none was tried), written, paths, error (null, or why the write failed) and redacted_lines (the numbers
    of the lines of the body the redaction changed or removed, [] where none; never their text)."""
    host = ctx["host"]
    out = {"path": None, "written": False, "paths": [], "error": None, "redacted_lines": []}
    if ctx["report_only"]:
        if ctx["reason"] in ("unset", "unwritable"):
            ctx["print"].append(host.lines.fill("rp.no-specs", {}))
        return out
    where = prd_dir(ctx["specs"], data["folder"], data["level"])
    if where is None or not os.path.isdir(where):
        return out
    text, out["redacted_lines"] = _redacted(host, data["body"])
    first = -1 if isinstance(data["body"], list) else data["body"].find("\n")
    if not text.endswith("\n"):
        text += "\r\n" if first > 0 and data["body"][first - 1] == "\r" else "\n"
    for again in range(TRIES):
        if again:
            time.sleep(1 - time.time() % 1)  # the name goes by the second, so the next one brings a name of its own
        name = _resume_name(ctx["session"], datetime.datetime.now(datetime.timezone.utc))
        rel = os.path.relpath(os.path.join(where, "dev-workflows", RESUME_DIR, name), os.path.realpath(ctx["specs"]))
        out["path"] = _target(ctx, rel)[0]
        wrote = _write_entry(ctx, rel, None, text, "create")
        if wrote.get("taken") is not True:
            break
    if not wrote["ok"]:
        return _unwritten(ctx, out, wrote["error"], wrote.get("taken") is True)
    return dict(out, written=True, paths=[wrote["path"]])


def _unwritten(ctx, out, error, taken=False):
    """<out>, tail resume's result, with <error> and a line printed: the pointer was not written. The line is rp.taken
    where the pointer's name already stood (<taken>: _apply's taken, a create that found a file there), and
    rp.no-specs for every other failure."""
    ctx["print"].append(ctx["host"].lines.fill("rp.taken" if taken else "rp.no-specs", {}))
    return dict(out, error=error)


def _cost(ctx, data):
    """tail cost: cost-emission §11's steps. The input's report_only makes the call report-only, its reason superseded,
    where the reason is not misrooted already (§8). The transcript is resolved in the working directory
    (resolve_transcript); where none holds the invocation, it prints cost.no-transcript, measures nothing, advances no
    checkpoint and leaves the §13.1 deferred file (§1). Else it reads that file (_read_deferred) -- one that is not
    §13.1's record list is left as it stands, deferred_unreadable, and claims nothing -- and session-cost.py measures
    (_measure) with one --claim per record, its command and its ceded_at, oldest first by that (_record reads it as a UTC instant); a failure there is the error, nothing written.
    Once measured, this run's entry, the remainder's, is built with labels and render_cost_entry, and so is one entry
    per claim that matched and whose record has no skip (_replay), §6.1's warning printed for each where it holds
    (_lower_bound); a skip record's segment is carved out of the remainder and discarded (§13.1). The entries are
    placed on the ladder together (_cost_tiers, _put_costs), each file written once; where this run's entry landed in
    tier 1, the pending files are listed (_pending_files). Last, and in every tier, even where a step after the
    measurement raised, the checkpoint is written (_checkpoint), then the deferred file deleted (§11 step 7): its
    claims can match no later window. One that cannot be written or deleted is the error. Returns path (the file
    holding this run's entry, else null), tier (prd, documentation, security, pending or report-only; null where
    nothing was measured), entry (its text, the report a report-only run prints; null where nothing was measured),
    measured, checkpoint (written or not-advanced), pending (on tier 1, each pending file _pending_files lists; else
    []), replayed ({command, ceded_at, entry, path, tier} of each entry a claim built, in claim order), unmatched (the
    commands of the claims that matched no boundary, which §13.4 reports), deferred_unreadable, failed ({path, error}
    of each file whose read or write failed) and paths. session-cost.py omits cost_statusline_usd from a window any
    claim matched (§13.4)."""
    host = ctx["host"]
    if data["report_only"] and ctx["reason"] != "misrooted":
        ctx["report_only"], ctx["reason"] = True, "superseded"
    out = {"report_only": ctx["report_only"], "reason": ctx["reason"], "path": None, "tier": None, "entry": None,
           "measured": False, "checkpoint": "not-advanced", "pending": [], "replayed": [], "unmatched": [],
           "deferred_unreadable": False, "failed": [], "paths": []}
    cwd, home = os.getcwd(), os.path.expanduser("~")
    found = resolve_transcript(cwd, home, data.get("invocation"), host, ctx["session"])
    if found is None:
        ctx["print"].append(host.lines.fill("cost.no-transcript", {"<cwd-slug>": cwd_slug(cwd)}))
        return out
    deferred = _deferred_path(home, found["session_id"])
    held, unreadable = _read_deferred(host, deferred)
    out["deferred_unreadable"] = unreadable is not None
    records = sorted((_record(host, obj)[0] for obj in held or []), key=lambda rec: rec["ceded_at"])
    now = host.stamp()
    result, why = _measure(host, found, home, now, records)
    if why is not None:
        return dict(out, error=why)
    out["measured"] = True
    errors = []
    try:
        claims = _pair([rec["command"] for rec in records], result)
        out["unmatched"] = list(result.get("unmatched_claims") or [])
        prd = prd_dir(ctx["specs"], data["folder"], data["level"])
        prd = prd if prd is not None and os.path.isdir(prd) else None
        pair = labels(ctx["command"], data["phase"], data["role"], data, ctx["specs"], host)
        fields = _cost_fields(host, data, result, pair, now, prd, data["entry_command"] or ctx["command"])
        out["entry"] = render_cost_entry(fields, result["models"])
        ctx["print"].extend(_lower_bound(host, result["models"]))
        placements = [{"tiers": _cost_tiers(ctx, ctx["command"], data, prd, found["sid8"], now[:10]),
                       "prd_key": fields["prd"], "eid": fields["id"], "text": out["entry"]}]
        replayed = []
        for rec, claim in zip(records, claims):
            if claim is None or rec["skip"]:  # unmatched, or carved out and discarded (§13.1's skip)
                continue
            placement = _replay(ctx, rec, claim, found["sid8"])
            ctx["print"].extend(_lower_bound(host, claim["models"]))
            placements.append(placement)
            replayed.append({"command": rec["command"], "ceded_at": rec["ceded_at"], "entry": placement["text"]})
        placed, out["failed"], out["paths"] = _put_costs(ctx, placements, found["sid8"])
        out.update(placed[0])
        out["replayed"] = [dict(r, **p) for r, p in zip(replayed, placed[1:])]
        if out["tier"] == "prd":
            out["pending"] = _pending_files(ctx, found["sid8"])
    finally:  # §3: the checkpoint advances in every tier once measured; §11 step 7: then the deferred file goes
        wrote = _checkpoint(home, found["session_id"], result["new_checkpoint"])
        out["checkpoint"] = "written" if wrote["ok"] else "not-advanced"
        if not wrote["ok"]:
            errors.append("the cost checkpoint was not written: %s" % wrote["error"])
        if held is not None:
            gone = _write_local(deferred, "", "delete")
            if not gone["ok"]:
                errors.append("the deferred cost file was not deleted: %s" % gone["error"])
        if errors:
            out["error"] = "; ".join(errors)
    return out


def _deferred_path(home, session_id):
    """cost-emission §13.1's deferred file of session <session_id>, under <home>."""
    return os.path.join(home, ".claude", "dev-workflows", "cost-state", "deferred-%s.json" % session_id)


def _read_deferred(host, path):
    """cost-emission §13.1's deferred file at <path>: (its records, as JSON holds them, None) where it is §13.1's
    record list -- a JSON array in UTF-8, each element a record _record takes; (None, None) where no file stands there;
    else (None, why): a link, a file that cannot be read, or not such a list. A file that is not the list is never
    written over (§13.1: "never overwrite an existing one")."""
    if os.path.islink(path):
        return None, "a link, not a file: %s" % path
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except FileNotFoundError:
        return None, None
    except OSError as e:
        return None, "%s: %s" % (e.strerror or type(e).__name__, path)
    try:
        held = json.loads(raw.decode("utf-8"))
    except ValueError:  # UnicodeDecodeError among them
        return None, "not JSON in UTF-8: %s" % path
    if not isinstance(held, list):
        return None, "not a JSON array: %s" % path
    for n, obj in enumerate(held, 1):
        why = _record(host, obj)[1]
        if why is not None:
            return None, "record %d %s: %s" % (n, why, path)
    return held, None


def _record(host, obj):
    """One cost-emission §13.1 record, <obj>: (its fields, None), each field the replay reads checked by its shape,
    else (None, why). command, one of DEFERRING; ceded_at, an instant with a UTC offset as datetime.fromisoformat reads it (_instant),
    returned as the UTC instant in the form STAMP writes, which §13.1's example shows and the entry takes for its date
    and id, so a record written by hand or by another tool reads as the same instant (the file is never rewritten
    from what this returns: cost-defer writes the records it holds as they stood); plugin_version (VERSION_RE); key and epic, each a key of addressing §1's
    grammar or null; target_command (_target_command's shape); folder, a path or null, and level, one of LEVELS or
    null; and skip, a boolean. Every one but command, ceded_at and plugin_version may be absent: null where absent, and
    skip false, as §13.1 says of skip -- so a record written by hand to §13.1's example, which holds no folder and no
    level, is one. Any other field (plugin, phase, role, source) is carried and never read: §7 resolves the labels from
    target_command, and the ladder reads SPECS_PATH, never source (PD7)."""
    if not isinstance(obj, dict):
        return None, "is not an object"
    rec = {k: obj.get(k) for k in ("command", "ceded_at", "plugin_version", "key", "epic", "target_command", "folder",
                                    "level")}
    rec["skip"] = obj.get("skip", False)
    key_ok = (lambda v: v is None or (isinstance(v, str) and host.key_re.fullmatch(v)))
    rec["ceded_at"] = _instant(host, rec["ceded_at"])
    for k, ok in (("command", rec["command"] in DEFERRING),
                  ("ceded_at", rec["ceded_at"] is not None),
                  ("plugin_version", isinstance(rec["plugin_version"], str)
                   and VERSION_RE.fullmatch(rec["plugin_version"])),
                  ("key", key_ok(rec["key"])), ("epic", key_ok(rec["epic"])),
                  ("target_command", rec["target_command"] is None or rec["target_command"] == "n/a"
                   or (isinstance(rec["target_command"], str)
                       and host.state.COMMAND_RE.fullmatch(rec["target_command"]))),
                  ("folder", rec["folder"] is None or (isinstance(rec["folder"], str) and rec["folder"]
                                                       and "\x00" not in rec["folder"])),
                  ("level", rec["level"] is None or rec["level"] in LEVELS),
                  ("skip", isinstance(rec["skip"], bool))):
        if not ok:
            return None, "holds no %s of §13.1's shape" % k
    return rec, None


def _instant(host, text):
    """<text>, an instant that carries a UTC offset as datetime.fromisoformat reads it, Z taken as +00:00 -- fractions
    of a second, Z, +00:00 and any other offset among them -- as that instant in UTC, in the form STAMP writes (state.STARTED_RE), whole
    seconds; None where <text> is no such string: a time with no offset, which names no instant, among them."""
    if not isinstance(text, str):
        return None
    try:
        at = datetime.datetime.fromisoformat(text[:-1] + "+00:00" if text[-1:] in ("Z", "z") else text)
        if at.utcoffset() is None:
            return None
        stamp = at.astimezone(datetime.timezone.utc).strftime(host.state.STAMP)
    except (ValueError, OverflowError):
        return None
    return stamp if host.state.STARTED_RE.fullmatch(stamp) else None


def _pair(names, result):
    """Each of <names>, the commands claimed in order, paired with its row of <result>'s claims, None where it matched
    no boundary. session-cost.py matches by name, scanning forward from the last match (match_claims), so its rows
    keep the claims' order, and a name it left unmatched leaves every later claim of that name unmatched too: the
    first row whose command is the name is that claim's. [] where no name was claimed."""
    rows, out, j = result.get("claims") or [], [], 0
    for name in names:
        if j < len(rows) and rows[j]["command"] == name:
            out.append(rows[j])
            j += 1
        else:
            out.append(None)
    return out


def _replay(ctx, rec, claim, sid8):
    """The placement of the entry §13.3 builds for <rec>, a §13.1 record whose claim matched, from <claim>, its
    segment: {tiers, prd_key, eid, text}. The record's own fields build it, never this run's: its command and
    plugin_version; its labels resolved from its target_command through §7 (labels); its date and id from ceded_at;
    its key, epic, folder and level, the folder taken where it lies under specifications/ (_contained) -- else, and
    where the record holds none, the entry has no folder and no level, and goes to tier 2's pending (PD6) -- and its
    target through the ladder from those (_cost_tiers)."""
    host, specs = ctx["host"], ctx["specs"]
    folder, level = rec["folder"], rec["level"]
    usable = specs and folder is not None and level is not None and _contained(specs, folder, level)[1] is None
    folder, level = (_contained(specs, folder, level)[0], level) if usable else (None, None)
    data = {"key": rec["key"], "folder": folder, "level": level, "plugin_version": rec["plugin_version"],
            "target_command": rec["target_command"], "run_role": None, "docs_repo_slug": None, "repo_slug": None}
    prd = prd_dir(specs, folder, level)
    prd = prd if prd is not None and os.path.isdir(prd) else None
    pair = labels(rec["command"], INFERRED, INFERRED, data, specs, host)
    fields = dict(_cost_fields(host, data, dict(claim, cost_statusline_usd=None), pair, rec["ceded_at"], prd,
                               rec["command"]), epic=rec["epic"])
    return {"tiers": _cost_tiers(ctx, rec["command"], data, prd, sid8, rec["ceded_at"][:10]), "prd_key": fields["prd"],
            "eid": fields["id"], "text": render_cost_entry(fields, claim["models"])}


def cwd_slug(cwd):
    """cost-emission §1's <cwd-slug>: <cwd> with every character outside [A-Za-z0-9] written -."""
    return re.sub(r"[^A-Za-z0-9]", "-", cwd)


def resolve_transcript(cwd, home, invocation, host, session=None):
    """cost-emission §1's session artifacts of this run in the absolute <cwd>, under <home>: {main, session_id, sid8,
    subagents}, or None where there is none. Where <session>, the session's id as Claude Code tells it, names a transcript in any
    project directory, the cwd's own first, that is the one, whatever it holds. Else it is told by <invocation> ({skill, args}),
    and there is none where no transcript holds it, or where <invocation> is None. The project
    directory is <cwd_slug(cwd)>/ under _projects where it stands, else each there holding a transcript,
    modified within the last CWD_FALLBACK_AGE seconds, a record of which names <cwd> as its cwd (_project_dirs). Among the *.jsonl directly in it, each named by a session id (SESSION_RE), main is the one
    whose newest record invoking this run (_invokes) is the newest by its timestamp -- not the newest file, nor the
    one written last -- the first in name order on a tie; session_id is its name less .jsonl, sid8 that id's first 8
    characters, and subagents <project>/<session_id>/subagents/. session-cost.py, loaded through host.session_cost,
    gives the envelope's markers and the timestamp parser; nothing here copies them."""
    projects = _projects(home)
    named = os.path.join(projects, cwd_slug(cwd))
    if session and SESSION_RE.fullmatch(session):
        for folder in [named] + [os.path.join(projects, n) for n in _listing(projects)]:
            if os.path.isfile(os.path.join(folder, session + ".jsonl")):
                return _artifacts(folder, session)
    if invocation is None:
        return None
    sc = host.session_cost()
    best = None
    for folder in ([named] if os.path.isdir(named) else _project_dirs(projects, cwd)):
        for name in _listing(folder):
            sid = name[:-len(".jsonl")] if name.endswith(".jsonl") else ""
            if not SESSION_RE.fullmatch(sid) or not os.path.isfile(os.path.join(folder, name)):
                continue
            at = _newest_invocation(os.path.join(folder, name), invocation, sc)
            if at is not None and (best is None or at > best[0]):
                best = (at, folder, sid)
    if best is None:
        return None
    return _artifacts(*best[1:])


def _artifacts(folder, sid):
    """resolve_transcript's answer for session <sid>, its transcript in project directory <folder>."""
    return {"main": os.path.join(folder, sid + ".jsonl"), "session_id": sid, "sid8": sid[:8],
            "subagents": os.path.join(folder, sid, "subagents")}


def _projects(home):
    """Where Claude Code keeps its transcripts: projects/ in the folder CLAUDE_CONFIG_DIR names, where it is set, else
    in <home>/.claude (cost-emission §1). The family's own files under <home>/.claude/dev-workflows/ never move with it."""
    return os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(home, ".claude"), "projects")


def _listing(folder):
    """The names in directory <folder>, sorted; [] where it cannot be listed."""
    try:
        return sorted(os.listdir(folder))
    except OSError:
        return []


def _project_dirs(projects, cwd):
    """cost-emission §1's fallback where no directory takes the cwd's slug: each directory under <projects>, in name
    order, holding a *.jsonl, modified within the last CWD_FALLBACK_AGE seconds (_recent), one of whose records' cwd
    field is <cwd>, or an absolute path to the same directory (_names_cwd). The bound keeps the scan off every other
    project's old transcripts: the run's own is being written while it runs, so its modification time is always
    recent. A record's cwd follows the session's cd, while its project directory stays its start's, so any record's
    counts, not only the first's; the invocation still decides among the files (resolve_transcript)."""
    same = {}  # each cwd value read, whether it names <cwd>
    now = time.time()
    return [folder for folder in (os.path.join(projects, n) for n in _listing(projects))
            if os.path.isdir(folder) and any(_recent(os.path.join(folder, n), now)
                                             and _names_cwd(os.path.join(folder, n), cwd, same)
                                             for n in _listing(folder) if n.endswith(".jsonl"))]


def _recent(path, now):
    """Whether <path> was modified at most CWD_FALLBACK_AGE seconds before <now>, a modification time in the future
    counting as recent; False where it cannot be read."""
    try:
        return now - os.stat(path).st_mtime <= CWD_FALLBACK_AGE
    except OSError:
        return False


def _names_cwd(path, cwd, same):
    """Whether a record of transcript <path> holds, as its cwd field, <cwd> or an absolute path to the same directory
    (_same_dir), each value's answer kept in <same>; the file is read only as far as its first such record."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for raw in fh:
                if '"cwd"' not in raw:
                    continue
                try:
                    obj = json.loads(raw)
                except ValueError:
                    continue
                given = obj.get("cwd") if isinstance(obj, dict) else None
                if isinstance(given, str):
                    if given not in same:
                        same[given] = _same_dir(given, cwd)
                    if same[given]:
                        return True
    except OSError:
        pass
    return False


def _same_dir(given, cwd):
    """Whether <given>, a transcript's cwd, is <cwd>, or an absolute path to the same directory."""
    if given is None or not os.path.isabs(given):
        return False
    try:
        return given == cwd or os.path.samefile(given, cwd)
    except OSError:
        return False


def _newest_invocation(path, invocation, sc):
    """The newest timestamp, by session-cost.py's parse_ts, of a record of transcript <path> that invokes
    <invocation> (_invokes), else None: a record with no timestamp it reads orders nothing, and a line that does not
    name the skill is not parsed."""
    newest = None
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for raw in fh:
                if invocation["skill"] not in raw:
                    continue
                try:
                    obj = json.loads(raw)
                except ValueError:
                    continue
                if _invokes(obj, invocation, sc):
                    at = sc.parse_ts(obj.get("timestamp"))
                    if at is not None and (newest is None or at > newest):
                        newest = at
    except OSError:
        return None
    return newest


def _invokes(obj, invocation, sc):
    """Whether transcript record <obj> invokes <invocation> (cost-emission §1): a user record whose text -- its string
    content, or its text blocks joined -- opens, past leading whitespace, with session-cost.py's MARKER_OPEN or
    MARKER_MSG, whose first <command-name> holds /<skill>, and whose <command-args>, from the first ARGS_OPEN to the
    last ARGS_CLOSE, equals <args> once both are stripped -- an envelope with no ARGS_OPEN, as Claude Code writes a
    plugin command typed with no arguments, invoking only empty <args>; or an assistant record holding a tool_use block
    named Skill whose input's skill is <skill> and whose args, "" where absent, equal <args> once both are stripped.
    An envelope quoted anywhere but at the start of a user record's text is none."""
    if not isinstance(obj, dict):
        return False
    msg = obj.get("message")
    content = msg.get("content") if isinstance(msg, dict) else None
    skill, args = invocation["skill"], invocation["args"].strip()
    if obj.get("type") == "user":
        if isinstance(content, list):
            content = "".join(c["text"] for c in content
                              if isinstance(c, dict) and c.get("type") == "text" and isinstance(c.get("text"), str))
        if not isinstance(content, str):
            return False
        text = content.lstrip()
        if not text.startswith((sc.MARKER_OPEN, sc.MARKER_MSG)):
            return False
        at = text.find(sc.MARKER_OPEN)
        end = text.find(sc.MARKER_CLOSE, at + len(sc.MARKER_OPEN)) if at >= 0 else -1
        if end < 0 or text[at + len(sc.MARKER_OPEN):end].strip() != "/" + skill:
            return False
        a, b = text.find(ARGS_OPEN), text.rfind(ARGS_CLOSE)
        if a < 0:  # a plugin command typed bare: Claude Code writes no <command-args> element
            return args == ""
        return a + len(ARGS_OPEN) <= b and text[a + len(ARGS_OPEN):b].strip() == args
    if obj.get("type") == "assistant" and isinstance(content, list):
        for block in content:
            if not (isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") == "Skill"):
                continue
            given = block.get("input")
            if isinstance(given, dict) and given.get("skill") == skill:
                got = "" if given.get("args") is None else given["args"]
                if isinstance(got, str) and got.strip() == args:
                    return True
    return False


def _measure(host, found, home, now, claims=()):
    """session-cost.py (cost-emission §2), run by _session_cost on <found>'s transcript and subagents directory, with
    the price table (_prices), this session's checkpoint and status-line snapshot under <home>/.claude/dev-workflows/,
    <now> as --now-ts, and one --claim <command>@<ceded_at> per record of <claims>, in order (§13.3): (its JSON, None), or (None, why)
    where it could not run, did not finish, exited non-zero, or printed no JSON of the shape tail cost reads
    (_measured)."""
    sid = found["session_id"]
    local = os.path.join(home, ".claude", "dev-workflows")
    args = ["--transcript", found["main"], "--subagents-dir", found["subagents"], "--prices", _prices(host),
            "--checkpoint", os.path.join(local, "cost-state", sid + ".json"),
            "--snapshot", os.path.join(local, "cost-snapshots", sid + ".json"), "--now-ts", now]
    for rec in claims:
        args += ["--claim", "%s@%s" % (rec["command"], rec["ceded_at"])]
    stdout, why = _session_cost(host, args)
    if why is not None:
        return None, why
    try:
        result = json.loads(stdout.decode("utf-8"))
    except ValueError:
        return None, "session-cost.py printed no JSON object"
    why = _measured(result, [rec["command"] for rec in claims])
    return (None, "session-cost.py's output " + why) if why else (result, None)


def _session_cost(host, args):
    """session-cost.py, host.here's, run by the interpreter running this, as a subprocess with no stdin, with <args>,
    within MEASURE_TIMEOUT seconds: (its stdout, None), or (None, why) where it could not run, did not finish or exited
    non-zero, why naming the first line it wrote on stderr."""
    argv = [sys.executable, os.path.join(host.here, "session-cost.py")] + list(args)
    try:
        r = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=MEASURE_TIMEOUT)
    except subprocess.TimeoutExpired:
        return None, "session-cost.py did not finish within %d s" % MEASURE_TIMEOUT
    except OSError as e:
        return None, "session-cost.py could not run: %s" % (e.strerror or type(e).__name__)
    if r.returncode != 0:
        said = r.stderr.decode("utf-8", "replace").strip().splitlines()
        return None, "session-cost.py exited %d%s" % (r.returncode, ": " + " ".join(said[0].split()) if said else "")
    return r.stdout, None


def _prices(host):
    """cost-emission §4's price table, the first that is a readable file: $DEV_WORKFLOWS_COST_PRICES, else the shipped
    one, references/cost-prices.yaml beside host.here's directory."""
    given = os.environ.get("DEV_WORKFLOWS_COST_PRICES")
    if given and os.path.isfile(given) and os.access(given, os.R_OK):
        return given
    return os.path.normpath(os.path.join(host.here, "..", "references", "cost-prices.yaml"))


def _number(v):
    """A finite number, or None, as an entry writes it: as JSON writes it, null for None."""
    return json.dumps(v)


def _finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _measured(result, claims=()):
    """Why <result> is not session-cost.py's §2 JSON as tail cost reads it, else None: models (_rows_why);
    cost_computed_usd, duration_s and compactions, finite numbers; cost_statusline_usd, a finite number or null;
    new_checkpoint, an object; and, where <claims>, the commands claimed in order, are not empty, claims, a list of
    objects each holding command (a string), models, cost_computed_usd, duration_s and compactions as above, and
    unmatched_claims, a list of strings, the two accounting for <claims> as _pair pairs them: each row paired, and the
    commands left unpaired unmatched_claims, in order."""
    if not isinstance(result, dict):
        return "is not an object"
    why = _rows_why(result.get("models"), "models")
    if why is not None:
        return why
    for k in ("cost_computed_usd", "duration_s", "compactions"):
        if not _finite(result.get(k)):
            return "lacks %s, a finite number" % k
    if not (result.get("cost_statusline_usd") is None or _finite(result["cost_statusline_usd"])):
        return "holds a cost_statusline_usd that is neither a finite number nor null"
    if not isinstance(result.get("new_checkpoint"), dict):
        return "lacks new_checkpoint, an object"
    if not claims:
        return None
    rows, lost = result.get("claims"), result.get("unmatched_claims")
    if not isinstance(rows, list) or not isinstance(lost, list) or not all(isinstance(x, str) for x in lost):
        return "lacks claims and unmatched_claims, two lists"
    for n, row in enumerate(rows, 1):
        if not (isinstance(row, dict) and isinstance(row.get("command"), str)):
            return "holds claims row %d, not a claim's row" % n
        why = _rows_why(row.get("models"), "claims row %d's models" % n)
        if why is not None:
            return why
        for k in ("cost_computed_usd", "duration_s", "compactions"):
            if not _finite(row.get(k)):
                return "holds claims row %d, lacking %s, a finite number" % (n, k)
    paired = _pair(claims, result)
    if sum(c is not None for c in paired) != len(rows) or [n for n, c in zip(claims, paired) if c is None] != lost:
        return "holds claims and unmatched_claims that do not account for the claims passed"
    return None


def _rows_why(models, what):
    """Why <models>, named <what>, is not session-cost.py's list of model rows, else None: a list of objects each
    holding model (a string), cost_usd (a finite number, or null with a note, as §6 says a null row carries), the four
    token counts (finite numbers), and, where present, note (a string) and modifiers (a list of strings)."""
    if not isinstance(models, list):
        return "lacks %s, a list" % what
    for n, m in enumerate(models, 1):
        if not (isinstance(m, dict) and isinstance(m.get("model"), str) and all(_finite(m.get(k)) for k in COST_TOKENS)
                and (m.get("note") is None or isinstance(m["note"], str))
                and (_finite(m.get("cost_usd")) or (m.get("cost_usd") is None and isinstance(m.get("note"), str)))
                and (m.get("modifiers") is None or (isinstance(m["modifiers"], list)
                                                    and all(isinstance(x, str) for x in m["modifiers"])))):
            return "holds %s row %d, not a model's row whose null cost carries its note" % (what, n)
    return None


def labels(row, phase, role, data, specs, host):
    """cost-emission §7's (phase, role) for a run of <row>, a row name: <phase> and <role> as passed where they are a
    fixed pair; else <row>'s inference, read off <data>, the validated input, and the tree under <specs> (_infer) --
    the four feedback commands and /diagnose-session inheriting target_command's (_inherit). ValueError where <row>
    has no inference."""
    if (phase, role) != (INFERRED, INFERRED):
        return phase, role
    if row in INHERITING:
        return _inherit(data.get("target_command"), data, specs, host)
    return _infer(row, data, specs, host)


def _infer(row, data, specs, host):
    """§7's inference for <row>, an inferred row that inherits nothing: /release-notes by whether a specification.md or
    design.md stands anywhere under the run's PRD dir (prd_dir) -- none, on a run with none; /frames by the kind the
    carrier of the run's folder asserts (host.carrier), brd giving brd-to-prd, and every other kind, a folder with no
    carrier and a run with no folder -- the refused run's branch -- prd-creation; /conformance by the run's level, the
    folder's placement (CONFORMANCE_ROLES), its role n/a on a run with no folder; /scan by run_role, n/a where it is
    neither dev nor sec."""
    folder, level = data.get("folder"), data.get("level")
    if row == "/release-notes":
        prd = prd_dir(specs, folder, level)
        return RELEASE_NOTES[prd is not None and _engineered(prd)]
    if row == "/frames":
        carried = host.carrier(folder) if folder is not None and os.path.isdir(folder) else None
        return FRAMES_BRD if carried and carried[0] == "brd" else FRAMES_OTHER
    if row == "/conformance":
        return "conformance", (CONFORMANCE_ROLES.get(level) if folder is not None else None) or "n/a"
    if row == "/scan":
        return "security-audit", data.get("run_role") if data.get("run_role") in SCAN_ROLES else "n/a"
    raise ValueError("labels: %s has no inference" % row)


def _engineered(prd):
    """Whether a specification.md or a design.md stands anywhere under directory <prd>: §7's /release-notes
    discriminator."""
    return any("specification.md" in files or "design.md" in files for _, _, files in os.walk(prd))


def _inherit(target, data, specs, host):
    """§7's labels a feedback command or /diagnose-session inherits from <target>, its target_command, one level
    only: a fixed row's pair; /release-notes', /frames' and /conformance's inference (_infer) -- the n/a case for
    /release-notes on a run whose PRD dir does not stand, and for /conformance on one with no folder, the refused run's
    branch for /frames with none; security-audit and n/a for /scan, whose run_role no feedback command holds; and the
    n/a case, plugin-feedback and n/a, for n/a, a command with no row, an inheriting row, and no target at all."""
    if COST_LABELS.get(target) is not None:
        return COST_LABELS[target]
    if target == "/release-notes":
        prd = prd_dir(specs, data.get("folder"), data.get("level"))
        return _infer(target, data, specs, host) if prd is not None and os.path.isdir(prd) else NO_PHASE
    if target == "/frames":
        return _infer(target, data, specs, host)
    if target == "/conformance":
        return _infer(target, data, specs, host) if data.get("folder") is not None else NO_PHASE
    if target == "/scan":
        return "security-audit", "n/a"
    return NO_PHASE


def _cost_fields(host, data, result, pair, now, prd, command):
    """The fields of an entry (render_cost_entry) for <data>, the input of the run it measures: date, the UTC instant
    <now>; command, <command>, the entry's (the run passes its entry_command, else its --command); phase and role,
    <pair>; prd, the key the carrier of <prd>, the standing PRD dir, holds (host.carrier), else data's key where its
    folder is at level brd or prd, else n/a; epic, data's key at level epic; id, PD12's <the Epic key, else the PRD
    key, else NOKEY>-<the command's first word, slash dropped>-<date>, the first being data's key, else that PRD key;
    data's plugin_version; and <result>'s duration_s, cost_computed_usd, cost_statusline_usd and compactions. Nothing
    is read off the --command, so a replay passes its record's own command."""
    key, level = data["key"], data["level"]
    prd_key = _prd_key(host, prd, key, level)
    return {"id": "%s-%s-%s" % (key or prd_key or "NOKEY", command.split(" ")[0][1:], now), "date": now,
            "command": command, "phase": pair[0], "role": pair[1], "prd": prd_key or "n/a",
            "epic": key if level == "epic" else None, "plugin_version": data["plugin_version"],
            "duration_s": result["duration_s"], "cost_computed_usd": result["cost_computed_usd"],
            "cost_statusline_usd": result["cost_statusline_usd"], "compactions": result["compactions"]}


def _prd_key(host, prd, key, level):
    """The PRD key of an entry, or of a cost file's frontmatter: the key the carrier of <prd>, the standing PRD dir,
    holds (host.carrier), else <key> where its folder is at <level> brd or prd, else None."""
    carried = host.carrier(prd) if prd is not None else None
    return carried[1] if carried else key if level in ("brd", "prd") else None


def render_cost_entry(fields, models):
    """One entry as cost-emission §6's example lays it out: its header ## <date> — <command> — <phase>, then the
    fenced yaml block of id, date, command, phase, role, prd, epic (only where <fields>' epic is not null),
    plugin_version, duration_s, cost_computed_usd, cost_statusline_usd (only where not null), compactions (only where
    above 0), and models, one row per model of <models> (_model_row), or [] where there is none. A number is written
    as JSON writes it, null for a null; every other field as it stands, the input's shape checked, save a model's id,
    note and modifiers, which come from a transcript (_scalar)."""
    rows = ["id: %s" % fields["id"], "date: %s" % fields["date"], "command: %s" % fields["command"],
            "phase: %s" % fields["phase"], "role: %s" % fields["role"], "prd: %s" % fields["prd"]]
    if fields.get("epic") is not None:
        rows.append("epic: %s" % fields["epic"])
    rows += ["plugin_version: %s" % fields["plugin_version"], "duration_s: %s" % _number(fields["duration_s"]),
             "cost_computed_usd: %s" % _number(fields["cost_computed_usd"])]
    if fields.get("cost_statusline_usd") is not None:
        rows.append("cost_statusline_usd: %s" % _number(fields["cost_statusline_usd"]))
    if (fields.get("compactions") or 0) > 0:
        rows.append("compactions: %s" % _number(fields["compactions"]))
    rows += (["models:"] + ["  - {%s}" % _model_row(m) for m in models]) if models else ["models: []"]
    return "## %s — %s — %s\n\n```yaml\n%s\n```\n" % (fields["date"], fields["command"], fields["phase"],
                                                      "\n".join(rows))


def _model_row(m):
    """One model's row of §6's models, inside its braces: model, cost_usd, input_tokens, output_tokens,
    cache_read_tokens and cache_write_tokens, then modifiers where the list is not empty, then note where there is
    one."""
    parts = ["model: " + _scalar(m["model"]), "cost_usd: " + _number(m["cost_usd"])]
    parts += ["%s: %s" % (k, _number(m[k])) for k in COST_TOKENS]
    if m.get("modifiers"):
        parts.append("modifiers: [%s]" % ", ".join(_scalar(x) for x in m["modifiers"]))
    if m.get("note") is not None:
        parts.append("note: " + _scalar(m["note"]))
    return ", ".join(parts)


def _scalar(text):
    """<text> as a YAML scalar: as it stands where PLAIN_RE holds it whole and it is none of YAML_WORDS, else a JSON
    string, which a YAML reader takes as the same text -- so a comma, a brace, a line break or a word like null in a
    value a transcript gave cannot change an entry's structure, nor a printed line's."""
    return text if PLAIN_RE.fullmatch(text) and text.lower() not in YAML_WORDS else json.dumps(text)


def _lower_bound(host, models):
    """cost-emission §6.1's warning, the three lines cost.lower-bound holds, where a model of <models> priced null has
    the largest token total of them all, a tie included, and that total is above 0: it names the first such model and
    the reason its note gives (_reason). Else []."""
    totals = [sum(m[k] for k in COST_TOKENS) for m in models]
    top = max(totals, default=0)
    for m, total in zip(models, totals):
        if m["cost_usd"] is None and total == top and total > 0:
            return host.lines.fill("cost.lower-bound", {"<model-id>": _scalar(m["model"]),
                                                        "<reason>": _reason(host, m["note"])}).split("\n")
    return []


def _reason(host, note):
    """§6.1's <reason> for a null row's <note>: the words §6.1 gives that note (WHY; cost.why-geo, with the residency,
    for unpriced-inference-geo:<value>), else the note itself, which §6.1 gives none."""
    if note in WHY:
        return host.lines.fill(WHY[note], {})
    if note.startswith(GEO_NOTE):
        return host.lines.fill("cost.why-geo", {"<value>": _scalar(note[len(GEO_NOTE):])})
    return _scalar(note)


def _cost_tiers(ctx, row, data, prd, sid8, day):
    """cost-emission §8's files for an entry of a run of <row>, a row name, with input <data>, in the order its ladder
    tries them, each (tier, its path relative to SPECS_PATH): tier 1, <prd>/dev-workflows/cost/<sid8>.md, where
    <prd>, the PRD dir, stands; then tier 2's one branch for the run -- documentation/<docs_repo_slug>/dev-workflows/
    cost/<sid8>.md where <row> is one of DOCS_COMMANDS and docs_repo_slug is set; for /scan with no key,
    security/<repo_slug>/dev-workflows/cost/<sid8>.md where repo_slug is set, and no file where it is not, which
    leaves report-only; else the pending file, dev-workflows-cost/pending-<day>-<sid8>.md (§9). Neither named branch
    falls to pending, whose entry would never leave it. <row> decides, never the --command, so a replay passes its
    record's command. The ladder reads SPECS_PATH and never source: tier 3, a passed directory, is not built (PD7)."""
    tiers = []
    if prd is not None:
        tiers.append(("prd", os.path.relpath(os.path.join(prd, "dev-workflows", "cost", sid8 + ".md"),
                                             os.path.realpath(ctx["specs"]))))
    if row in DOCS_COMMANDS and data["docs_repo_slug"] is not None:
        tiers.append(("documentation", "documentation/%s/dev-workflows/cost/%s.md" % (data["docs_repo_slug"], sid8)))
    elif row == "/scan" and data["key"] is None:
        if data["repo_slug"] is not None:
            tiers.append(("security", "security/%s/dev-workflows/cost/%s.md" % (data["repo_slug"], sid8)))
    else:
        tiers.append(("pending", "dev-workflows-cost/pending-%s-%s.md" % (day, sid8)))
    return tiers


def _put_costs(ctx, placements, sid8):
    """The entries of <placements>, each {tiers (_cost_tiers), prd_key, eid, text}, in order, each appended to the
    first file of its tiers that takes it, through _write_entry -- every entry bound for one file in one write, in the
    file's own line ends (_cost_body), the file created where none stands. It goes tier by tier, in §8's order
    (TIER_ORDER): each round writes the files of its tier that entries are bound for next, and an entry whose file
    fails falls to its next file, of a later tier, which a later round takes; a file is of one tier, so none is written
    twice. A file that is a link, or that cannot be read or written, gives way, for every entry bound for it, to each
    one's next file; past the last, and on a report-only call, an entry is in the report alone. Returns
    ([{path, tier} of each placement: path null and tier report-only where none took it], failed ({path, error} of
    each file that failed), paths (each file written))."""
    placed = [{"path": None, "tier": "report-only"} for _ in placements]
    failed, paths = [], []
    if ctx["report_only"]:
        return placed, failed, paths
    gone, left = set(), list(range(len(placements)))
    for level in TIER_ORDER:  # an entry's tiers run in this order, so each waits for the round of its next file
        groups = {}  # (tier, rel) -> the placements bound for it, in order
        for i in left:
            bound = next(((tier, rel) for tier, rel in placements[i]["tiers"] if rel not in gone), None)
            if bound is not None and bound[0] == level:
                groups.setdefault(bound, []).append(i)
        for (tier, rel), idx in groups.items():
            path = _target(ctx, rel)[0]
            cur, why = _read(ctx, rel)
            if why is None:
                ids = tuple(placements[i]["eid"] for i in idx)
                body = _cost_body(cur, [placements[i]["text"] for i in idx],
                                  placements[idx[0]]["prd_key"] if tier == "prd" else None, sid8)
                wrote = _write_entry(ctx, rel, ids[0] if len(ids) == 1 else ids, body,
                                     "create" if cur is None else "append")
                if wrote["ok"]:
                    for i in idx:
                        placed[i] = {"path": wrote["path"], "tier": tier}
                        left.remove(i)
                    paths.append(wrote["path"])
                    continue
                path, why = wrote["path"], wrote["error"]
            failed.append({"path": path, "error": why})
            gone.add(rel)
    return placed, failed, paths


def _cost_body(cur, texts, prd_key, sid8):
    """What is appended to a cost file whose text is <cur> (None: no file there): the entries <texts>, one blank line
    between each and one between what the file holds and the first -- §6's frontmatter first where the file holds
    nothing: type dev-workflows-cost, prd (<prd_key>, n/a where it is None) and session <sid8> -- in the file's own
    line ends, CRLF where it holds one."""
    norm = (cur or "").replace("\r\n", "\n")
    entries = "\n".join(texts)
    if not norm:  # no file, or an empty one: §6's frontmatter first
        body = "---\ntype: dev-workflows-cost\nprd: %s\nsession: %s\n---\n\n%s" % (prd_key or "n/a", sid8, entries)
    else:  # one blank line between what the file holds and the entries
        body = ("" if norm.endswith("\n\n") else "\n" if norm.endswith("\n") else "\n\n") + entries
    if cur and "\r\n" in cur:  # appended in the file's own line ends
        body = body.replace("\n", "\r\n")
    return body


def _pending_files(ctx, sid8):
    """cost-emission §9's pending files, each dev-workflows-cost/pending-*.md under SPECS_PATH that is no link and can
    be read, in name order, as {file, date, session, commands, total, preselected}: file, its path; date, its first
    entry's; session, its frontmatter's; commands, each entry's command, in order; total, the sum of their finite
    cost_computed_usd; and preselected, where its session is <sid8> and no entry of it is charged to plugin-feedback,
    which a later keyed run in the session does not make that PRD's spend (§9)."""
    out = []
    for name in _listing(os.path.join(os.path.realpath(ctx["specs"]), "dev-workflows-cost")):
        if not (name.startswith("pending-") and name.endswith(".md")):
            continue
        rel = "dev-workflows-cost/" + name
        path = _target(ctx, rel)[0]
        text = _read(ctx, rel)[0]
        if text is None:
            continue
        entries, session, total = _cost_entries(text), _front_field(text, "session"), 0.0
        for e in entries:
            try:
                spent = float(e.get("cost_computed_usd", ""))
            except ValueError:
                continue
            total += spent if math.isfinite(spent) else 0.0
        out.append({"file": path, "date": entries[0].get("date") if entries else None, "session": session,
                    "commands": [e.get("command") for e in entries], "total": round(total, 4),
                    "preselected": session == sid8 and not any(e.get("phase") == NO_PHASE[0] for e in entries)})
    return out


def _front_field(text, name):
    """The value of <name> in the frontmatter that opens <text>, the block between its first two --- lines, else
    None. Line ends LF or CRLF."""
    rows = [row[:-1] if row.endswith("\r") else row for row in text.split("\n")]
    if not rows or rows[0] != "---":
        return None
    for row in rows[1:]:
        if row == "---":
            break
        found = FIELD_RE.fullmatch(row)
        if found and found.group(1) == name:
            return found.group(2)
    return None


def _cost_entries(text):
    """The entries of a cost file's <text> (cost-emission §6), each a dict of the top-level key: value lines of the
    yaml block that opens it -- the first line that is not blank after its header (COST_HEAD_RE), opening a fence
    whose info string is yaml -- up to the fence's close or the next header, a key's first value kept. Line ends LF
    or CRLF."""
    rows = [row[:-1] if row.endswith("\r") else row for row in text.split("\n")]
    entries, i = [], 0
    while i < len(rows):
        if not COST_HEAD_RE.match(rows[i]):
            i += 1
            continue
        i += 1
        while i < len(rows) and not rows[i].strip():
            i += 1
        fence = YAML_FENCE_RE.fullmatch(rows[i]) if i < len(rows) else None
        if fence is None:
            continue
        close = re.compile(r"`{%d,}[ \t]*" % len(fence.group(1)))
        fields, i = {}, i + 1
        while i < len(rows) and not close.fullmatch(rows[i]) and not COST_HEAD_RE.match(rows[i]):
            found = FIELD_RE.fullmatch(rows[i])
            if found:
                fields.setdefault(found.group(1), found.group(2))
            i += 1
        entries.append(fields)
    return entries


def _checkpoint(home, session_id, new):
    """cost-emission §3's checkpoint: <new>, session-cost.py's new_checkpoint, written whole as JSON over
    <home>/.claude/dev-workflows/cost-state/<session_id>.json through _write_local. Its {ok, path, error}."""
    return _write_local(os.path.join(home, ".claude", "dev-workflows", "cost-state", session_id + ".json"),
                        json.dumps(new), "replace")


def _skip_cost(ctx, data):
    """tail skip-cost: run-flags §5's entry point, under --skip-costs. The transcript is resolved in the working
    directory (resolve_transcript); where none holds the invocation it prints flags.no-transcript and, as §5 step 1
    says, skips steps 2 and 3: no checkpoint, and the deferred file left. Else session-cost.py advances the checkpoint
    and nothing else (_advance) -- a failure there is the error -- and every record of the §13.1 deferred file is
    dropped, flags.dropped printed once for each, then the file deleted; a file that is not §13.1's record list
    (_read_deferred) prints flags.unreadable once and is deleted where it can be. Nothing is written into SPECS_PATH,
    report-only or not (§5 step 4). A deferred file that stands after the call is deferred_kept; where it held the
    record list that is the error too ("then delete the file"), and where it did not, it is not ("delete the file if
    it can be deleted, and continue"): a link to a file outside ~/.claude/, which _write_local refuses, or a
    directory. Returns checkpoint (written or not-advanced), dropped (each record's command), deferred_unreadable,
    deferred_kept, and paths, always []."""
    host = ctx["host"]
    out = {"checkpoint": "not-advanced", "dropped": [], "deferred_unreadable": False, "deferred_kept": False,
           "paths": []}
    cwd, home = os.getcwd(), os.path.expanduser("~")
    found = resolve_transcript(cwd, home, data.get("invocation"), host, ctx["session"])
    if found is None:
        ctx["print"].append(host.lines.fill("flags.no-transcript", {}))
        return out
    errors = []
    why = _advance(host, found, home, host.stamp())
    if why is None:
        out["checkpoint"] = "written"
    else:
        errors.append(why)
    deferred = _deferred_path(home, found["session_id"])
    held, unreadable = _read_deferred(host, deferred)
    if unreadable is not None:
        ctx["print"].append(host.lines.fill("flags.unreadable", {}))
        out["deferred_unreadable"] = True
    for obj in held or []:
        ctx["print"].append(host.lines.fill("flags.dropped", {"<command>": obj["command"]}))
        out["dropped"].append(obj["command"])
    if held is not None or unreadable is not None:
        gone = _write_local(deferred, "", "delete")
        out["deferred_kept"] = not gone["ok"]
        if not gone["ok"] and held is not None:  # §5 step 3 tolerates it only where the file is not the list
            errors.append("the deferred cost file was not deleted: %s" % gone["error"])
    if errors:
        out["error"] = "; ".join(errors)
    return out


def _advance(host, found, home, now):
    """run-flags §5 step 2: session-cost.py --advance-only on <found>'s transcript and subagents directory, with this
    session's checkpoint and status-line snapshot under <home>/.claude/dev-workflows/ and <now> as --now-ts, which
    writes the checkpoint itself and prices nothing. None, else why it failed (_session_cost)."""
    sid = found["session_id"]
    local = os.path.join(home, ".claude", "dev-workflows")
    return _session_cost(host, ["--transcript", found["main"], "--subagents-dir", found["subagents"],
                                "--checkpoint", os.path.join(local, "cost-state", sid + ".json"),
                                "--snapshot", os.path.join(local, "cost-snapshots", sid + ".json"),
                                "--now-ts", now, "--advance-only"])[1]


def _cost_defer(ctx, data):
    """tail cost-defer: cost-emission §13.1's record of a run that cedes the session, written by the ceding run before
    its terminal commit-artifacts. The transcript is resolved in the working directory (resolve_transcript), since its
    session id names the deferred file; where none holds the invocation, nothing is written and that is the error. The
    record -- command (the --command), plugin, phase and role (both inferred), target_command, key, epic, folder (its
    real path) and level, source, plugin_version, ceded_at (UTC now) and skip -- is appended to the file's list
    through _write_local, the file created with a list of the one record where none stands. A file that is not §13.1's
    record list (_read_deferred) is never written: it is left as it stands, and that is the error. The file lies
    outside the repository, so report-only writes it all the same. Returns path (the deferred file, null where no
    transcript named it) and record (null likewise)."""
    host = ctx["host"]
    cwd, home = os.getcwd(), os.path.expanduser("~")
    found = resolve_transcript(cwd, home, data.get("invocation"), host, ctx["session"])
    if found is None:
        return {"path": None, "record": None,
                "error": "no transcript under ~/.claude/projects/%s/ holds this run's invocation, so no session id "
                         "names its deferred file; no record written" % cwd_slug(cwd)}
    path = _deferred_path(home, found["session_id"])
    record = {"command": ctx["command"], "plugin": data["plugin"], "phase": INFERRED, "role": INFERRED,
              "target_command": data["target_command"], "key": data["key"], "epic": data["epic"],
              "folder": data["folder"], "level": data["level"], "source": data["source"],
              "plugin_version": data["plugin_version"], "ceded_at": host.stamp(), "skip": data["skip"]}
    out = {"path": path, "record": record}
    held, why = _read_deferred(host, path)
    if why is not None:  # never overwritten (cost-emission §13.1)
        return dict(out, error="the deferred cost file is not cost-emission §13.1's record list, and is left as it "
                               "stands: %s" % why)
    wrote = _write_local(path, json.dumps((held or []) + [record], indent=2) + "\n", "replace")
    return out if wrote["ok"] else dict(out, error=wrote["error"])


def _cost_relocate(ctx, data):
    """tail cost-relocate: cost-emission §9's relocation of the pending files the user chose, into the PRD directory
    of the folder the run resolved (prd_dir). Each file's entries (_pending_entries) are appended to
    <PRD-dir>/dev-workflows/cost/<its session>.md, its session the one its frontmatter names -- the files bound for
    one cost file in one write, created where none stands with §6's frontmatter, its prd the PRD directory's key
    (_prd_key) -- and each file is then deleted, through _write_entry: moved, never copied. An entry whose id the cost
    file holds already is not appended again, so a retry after a delete that failed moves nothing twice. An entry added
    to a file while it is moved goes with the rest (_relocate_group). A file that
    does not stand, that is a link or cannot be read, that holds no entry or no session, or whose cost file cannot be
    read or written, is kept, as one that could not be deleted is, and the others relocate all the same; report-only,
    every file is kept and nothing written. It records no member. Returns relocated ({file, path, entries, skipped} of
    each file moved and deleted: path its cost file, entries the number appended, skipped the ids already there), kept
    ({file, error} of each file not relocated: left in place, or not there),
    paths (each cost file written and each pending file deleted) and error (the kept files' errors, joined by "; ",
    else null)."""
    host = ctx["host"]
    out = {"relocated": [], "kept": [], "paths": []}
    files = [(_target(ctx, rel)[0], rel) for rel in data["files"]]
    prd = prd_dir(ctx["specs"], data["folder"], data["level"])
    if ctx["report_only"] or not os.path.isdir(prd):
        why = "report-only (%s)" % ctx["reason"] if ctx["report_only"] else "no PRD directory there: %s" % prd
        out["kept"] = [{"file": f, "error": why} for f, _ in files]
    else:
        root, prd_key = os.path.realpath(ctx["specs"]), _prd_key(host, prd, data["key"], data["level"])
        groups = {}  # (cost file, session) -> [(file, rel, entries, text)]
        for f, rel in files:
            text, why = _read(ctx, rel)
            if why is None and text is None:  # moved by an earlier call, or never there
                why = "no file there: %s" % f
            session, entries = (None, None) if why is not None else _pending_entries(text, f)
            if why is None and session is None:
                why = entries  # _pending_entries' why
            if why is not None:
                out["kept"].append({"file": f, "error": why})
                continue
            target = os.path.relpath(os.path.join(prd, "dev-workflows", "cost", session + ".md"), root)
            groups.setdefault((target, session), []).append((f, rel, entries, text))
        for (target, session), members in groups.items():
            _relocate_group(ctx, out, target, session, prd_key, members)
    if out["kept"]:
        out["error"] = "; ".join(k["error"] for k in out["kept"])
    return out


def _relocate_group(ctx, out, target, session, prd_key, members):
    """The pending files <members> ([(file, rel, entries, text)]), every one bound for cost file <target> of <session>,
    relocated as _cost_relocate says, into <out>. One that something else wrote since its <text> was read is not deleted:
    it is read again, the entries it has gained are appended too, and it is compared once more, TRIES times in all. One in
    which an entry that was appended reads otherwise by now, or is gone where it had no id to tell the two apart, is kept
    as it is, and nothing more of it is appended."""
    path = _target(ctx, target)[0]
    met = {f: ({}, [], []) for f, _, _, _ in members}  # file -> {entry met so far: its id}, the ids appended, those skipped
    for again in range(TRIES):
        cur, why = _read(ctx, target)
        changed = set()
        if why is None:
            held = {e.get("id") for e in _cost_entries(cur or "")}
            new, ids = [], []
            for f, _, entries, _ in members:
                seen, appended, skipped = met[f]
                if again:
                    here = {text for text, _ in entries}
                    if any(eid is None and text not in here for text, eid in seen.items()) or any(
                            eid is not None and eid in held and text not in seen for text, eid in entries):
                        changed.add(f)
                        continue
                for text, eid in entries:
                    if again and text in seen:
                        continue
                    seen[text] = eid
                    if eid is not None and eid in held:  # appended already, by a move whose delete failed
                        skipped.append(eid)
                        continue
                    if eid is not None:
                        held.add(eid)
                    new.append(text)
                    ids.append(eid)
                    appended.append(eid)
            if new:
                wrote = _write_entry(ctx, target, tuple(ids), _cost_body(cur, new, prd_key, session),
                                     "create" if cur is None else "append")
                if not wrote["ok"]:
                    path, why = wrote["path"], wrote["error"]
                elif wrote["path"] not in out["paths"]:
                    out["paths"].append(wrote["path"])
        if why is not None:
            out["kept"].extend({"file": f, "error": "its cost file %s failed: %s" % (path, why)} for f, _, _, _ in members)
            return
        left, members = members, []
        for f, rel, entries, text in left:
            if f in changed:
                gone = {"ok": False, "error": "an entry of it was changed meanwhile: %s" % f}
            else:
                gone = _write_entry(ctx, rel, tuple(eid for _, eid in entries), "", "delete", held=text)
            if gone.get("taken") and again + 1 < TRIES:
                text, why = _read(ctx, rel)
                named, entries = _pending_entries(text, f) if text is not None else (None, why or "no file there: %s" % f)
                if named == session:
                    members.append((f, rel, entries, text))
                    continue
                gone = {"ok": False, "error": "it names another session by now: %s" % f if named else entries}
            if gone["ok"]:
                _, appended, skipped = met[f]
                out["relocated"].append({"file": f, "path": path, "entries": len(appended), "skipped": skipped})
                out["paths"].append(gone["path"])
            else:
                out["kept"].append({"file": f, "error": "its entries are in %s, and it could not be deleted: %s"
                                                        % (path, gone["error"])})
        if not members:
            return


def _pending_entries(text, name):
    """(session, [(entry, its id)]) of pending file <name>'s <text>: session, the one its frontmatter names, a session
    id's shape (SESSION_RE); and each entry, from its header (COST_HEAD_RE) to the next, its blank lines after it
    dropped, its line ends made LF, with the id its yaml block holds (_cost_entries), else None. (None, why) where the
    file opens with no frontmatter naming a session, holds text other than blank lines between its frontmatter and its
    first entry, or holds no entry: nothing of it is moved, so nothing is lost when it is deleted."""
    session = _front_field(text, "session")
    if session is None or not SESSION_RE.fullmatch(session):
        return None, "names no session in its frontmatter: %s" % name
    rows = text.replace("\r\n", "\n").split("\n")
    close = next((i for i, row in enumerate(rows) if i > 0 and row == "---"), None)
    if close is None:
        return None, "holds a frontmatter that never closes: %s" % name
    entries, cur = [], None
    for row in rows[close + 1:]:
        if COST_HEAD_RE.match(row):
            cur = [row]
            entries.append(cur)
        elif cur is not None:
            cur.append(row)
        elif row.strip():
            return None, "holds text before its first entry: %s" % name
    if not entries:
        return None, "holds no cost entry: %s" % name
    out = []
    for e in entries:
        while e and not e[-1].strip():
            e.pop()
        chunk = "\n".join(e) + "\n"
        found = _cost_entries(chunk)
        out.append((chunk, found[0].get("id") if found else None))
    return session, out


_RUN = {"maintenance": _maintenance, "feedback": _feedback, "followups": _followups, "cost": _cost,
        "skip-cost": _skip_cost, "cost-defer": _cost_defer, "cost-relocate": _cost_relocate,
        "resume": _resume}


NO_HARD_LINK = frozenset(getattr(errno, name) for name in ("EPERM", "ENOTSUP", "EOPNOTSUPP", "ENOSYS", "EXDEV")
                         if hasattr(errno, name))  # what os.link raises where the file system makes no hard link here
# The name of every temporary file _apply writes beside its target: specs-repo-git §2.1 step 1 passes such a name over
# (session-branch.py's transient), so one a killed process leaves is never staged and never G1's.
TMP_PREFIX = ".tmp-"
TRIES = 3  # how often a file is read, changed and written before it is left to whatever else keeps writing it, and a pointer named


def _apply(target, text, mode, held=None):
    """The one place this module writes a file, called by _write_entry and _write_local alone: <text> appended to
    <target> (append); written whole to a temporary file beside <target>, then published at <target> by os.link,
    which never replaces a file standing there, and the temporary file removed (create), so a write cut off part way
    leaves no file at <target> and one that stands there is a failed write, taken: true; in place of it through a
    temporary file beside it and os.replace, keeping the file's mode or, where none stands, giving create's
    (_kept_mode) (replace); or <target> removed (delete); the directories above it made where missing, save on a
    delete. Where the file system makes no hard link (NO_HARD_LINK), create opens <target> exclusively instead, and
    removes it again where the write then fails; there a process killed mid-write leaves a part of the text at
    <target>. A process killed before the temporary file is removed or moved leaves it beside <target>, named
    TMP_PREFIX and random characters: nothing removes it, and specs-repo-git §2.1 step 1 passes the name over, so it
    is never staged, nor named among G1's paths. The text is written as UTF-8, a surrogate-escaped byte as the byte it
    stands for, and its line ends as it holds them; a text UTF-8 cannot write, a lone surrogate in it, is refused
    before anything is made or opened. <held>, where given, is the text <target> was read as: a replace or a delete is made
    only where it holds that still, right before (session-branch.py's _Look says what is left of the window). {ok, path,
    error, taken}, error the OSError's reason and <target>, taken true
    only where create found a file standing at <target>, or another text than <held> stands there; a replace that fails
    leaves the file as it stood."""
    def written():  # by something else, since <held> was read
        if held is None:
            return False
        try:
            with open(target, encoding="utf-8", errors="surrogateescape", newline="") as fh:
                return fh.read() != held
        except FileNotFoundError:
            return True
    other = {"ok": False, "path": target, "error": "something else has written it since it was read: %s" % target, "taken": True}
    if mode != "delete":
        try:
            text.encode("utf-8", "surrogateescape")
        except UnicodeEncodeError:
            return {"ok": False, "path": target, "error": "not writable as UTF-8: %s" % target, "taken": False}
    taken = False
    try:
        if mode == "delete":
            if written():
                return other
            os.remove(target)
        else:
            directory = os.path.dirname(target)
            os.makedirs(directory, exist_ok=True)
            if mode == "append":
                with open(target, "a", encoding="utf-8", errors="surrogateescape", newline="") as fh:
                    fh.write(text)
            else:
                fd, tmp = tempfile.mkstemp(dir=directory, prefix=TMP_PREFIX)
                moved = False
                try:
                    with os.fdopen(fd, "w", encoding="utf-8", errors="surrogateescape", newline="") as fh:
                        fh.write(text)
                    os.chmod(tmp, _kept_mode(target))
                    if mode == "replace":
                        if written():
                            return other
                        os.replace(tmp, target)
                        moved = True
                    else:
                        try:
                            os.link(tmp, target)  # create: FileExistsError where any file, or a link, stands there
                        except FileExistsError:
                            taken = True
                            raise
                        except OSError as e:
                            if e.errno not in NO_HARD_LINK:
                                raise
                            try:
                                out = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
                            except FileExistsError:
                                taken = True
                                raise
                            try:
                                with os.fdopen(out, "w", encoding="utf-8", errors="surrogateescape",
                                               newline="") as fh:
                                    fh.write(text)
                            except BaseException:
                                try:
                                    os.remove(target)  # the file this call made, cut off part way
                                except OSError:
                                    pass
                                raise
                finally:
                    if not moved:  # a create's, published or not, and a replace's that failed
                        try:
                            os.unlink(tmp)
                        except OSError:
                            pass
    except OSError as e:
        return {"ok": False, "path": target, "error": "%s: %s" % (e.strerror or type(e).__name__, target),
                "taken": taken}
    return {"ok": True, "path": target, "error": None, "taken": False}


def _kept_mode(target):
    """The mode replace gives <target>: the file's own where one stands there, else the one create gives a new file,
    0o666 less the umask (a temporary file is made 0o600)."""
    try:
        return os.stat(target).st_mode & 0o7777
    except FileNotFoundError:
        umask = os.umask(0)
        os.umask(umask)
        return 0o666 & ~umask


def _write_entry(ctx, path, entry_id, text, mode, held=None):
    """The seam (TAIL-G1 §6.7): every write into the specs repository. <path>, absolute or relative to ctx's specs,
    is written by <mode>, as _apply takes it and <held>; <entry_id> names the entry written, a tuple of ids where it writes
    several entries -- tail followups' are the lines it placed or ticked, as the file now holds them, even where it
    replaces the file whole to put them in; tail cost's, the ids of the entries it appends to one file; tail
    cost-relocate's, the ids it appends, and on a delete the ids the pending file held -- and None for a whole file
    that holds no entries.
    MIDRUN-LATEWRITE's record of which run wrote which entry belongs here; TAIL-G1 records nothing per entry. Refused,
    nothing written, where the call is report-only, where SPECS_PATH is unset, where <path>'s real path, every symlink
    on it followed, is not under SPECS_PATH's, where a directory of it below SPECS_PATH is a link (_linked_dir), where
    <path>'s own last component is a link -- in every mode, a dangling link too: a link, not a file -- or, by _apply,
    where UTF-8 cannot write <text>. {ok, path, error}, path absolute and normalised where SPECS_PATH is set. After a
    write or a removal, and after one that failed, session-branch.py forgets what it keeps of the configuration."""
    if mode not in MODES:
        raise ValueError("_write_entry: mode %r" % (mode,))
    target, why = _target(ctx, path)
    if ctx["report_only"]:
        return {"ok": False, "path": target, "error": "report-only (%s)" % ctx["reason"]}
    if why is not None:
        return {"ok": False, "path": target, "error": why}
    link = _linked_dir(ctx["specs"], target)
    if link is not None:
        return {"ok": False, "path": target, "error": "a link in the path, not a directory: %s" % link}
    if os.path.islink(target):  # the file's own place: a write there lands in the file the link names, or nowhere
        return {"ok": False, "path": target, "error": "a link, not a file: %s" % target}
    try:
        return _apply(target, text, mode, held)
    finally:
        ctx["host"].forget()  # a configuration can include the file written or removed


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


def _linked_dir(specs, target):
    """The first directory above <target> and below SPECS_PATH that is a link, else None -- the real path check of
    _target follows every link, so a link to another place inside SPECS_PATH passes it, and a write through it would
    land in that place's file. The walk starts at SPECS_PATH itself, as it was given or as it resolves, whichever is
    <target>'s lexical prefix, and SPECS_PATH being a link itself is no matter."""
    parent = os.path.dirname(target)
    for base in (os.path.abspath(specs), os.path.realpath(specs)):
        if parent == base or parent.startswith(base + os.sep):
            walk = base
            for part in [p for p in os.path.relpath(parent, base).split(os.sep) if p != "."]:
                walk = os.path.join(walk, part)
                if os.path.islink(walk):
                    return walk
            return None
    return None


def _write_local(path, text, mode):
    """The writer of every file this module writes under ~/.claude/ -- the cost checkpoint and the deferred-cost file,
    outside every repository; the run's state record is the state module's to write, and tail skip-cost's checkpoint
    session-cost.py --advance-only's: <path>, absolute, written by <mode>, as _apply takes it. Refused, nothing
    written, where its real path is not under ~/.claude/'s -- a delete included, so a link there to a file outside is
    never removed -- or, by _apply, where UTF-8 cannot write <text>. {ok, path, error}."""
    if mode not in MODES:
        raise ValueError("_write_local: mode %r" % (mode,))
    root = os.path.realpath(os.path.join(os.path.expanduser("~"), ".claude"))
    target = os.path.normpath(path)
    if not os.path.isabs(target) or not os.path.realpath(target).startswith(root + os.sep):
        return {"ok": False, "path": target, "error": "not under %s" % root}
    return _apply(target, text, mode)
