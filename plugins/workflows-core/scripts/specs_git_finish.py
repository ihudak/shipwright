"""specs_git_finish.py — a run's end in two calls, `specs-git.py tail look` and `tail finish`, for specs-git.py.

The skill run-end makes them for every command that asks the `reference` loader for one of a run's last writes: its feedback,
its follow-ups, its cost entry, its resume pointer. specs_git_tail.py makes each write; this module puts them together
(docs/superpowers/specs/2026-12-27-run-end-design.md).

look() reads and writes nothing in the repository. It says what the run has to judge: each open item of the open resume
pointers, what follow-ups.md holds already, and which steps an earlier session of a run with a run folder made.

finish() takes one input: what the steps share (SHARED) and a part for each step that is due (PARTS), made in that order,
the tail's own. The whole input is checked before anything is written, so a usage error leaves nothing half made: no cost
is measured twice because a pointer was worded wrongly. From the first write on nothing raises: a part that fails is said
in a line, and the next is made. Only a run folder that another session took over ends the call, `stop` then its line.

The pointer is put together here, by session-hygiene §1. The run names the items it knows to be settled; every other open
item goes into the new pointer by itself, so what a run forgets is carried and never lost. Each line is redacted by itself
(specs_git_tail._redacted).

It imports nothing from specs-git.py, which hands it the same host as specs_git_tail.member, that module, and
resume_pointers.py, which tells an open pointer. Python standard library only.
"""

import datetime
import json
import os
import re
import subprocess
import sys

PARTS = ("feedback", "followups", "cost", "resume")
# What the steps share, required (True) or optional (False).
SHARED = {"key": True, "folder": True, "level": False, "source": True, "plugin_root": False, "plugin_version": False,
          "misrooted": False, "misrooted_notice": False, "docs_repo_slug": False, "repo_slug": False, "run_folder": False,
          "entry_command": False}
LOOK = {"key": False, "folder": True, "level": False, "all": False, "misrooted": False, "misrooted_notice": False, "run_folder": False, "folders": False}
# The effect a run folder keeps for each part (the *Guarded* paragraph of each reference); its fact has the same name.
EFFECTS = {"feedback": "tail-emit-auto", "followups": "tail-followups", "cost": "tail-cost", "resume": "tail-resume-pointer"}
ENTRIES = ("emit-auto", "emit-bugs", "emit-block")  # the feedback a pipeline command writes
REDACTED = ("secret", "email", "path", "host")  # feedback-emission §1.1's four rows, as an entry counts what it had taken out
SKIPS = {"flag": "flags.skipped", "env": "flags.skipped-env"}
RESUME = {"role": True, "completed": True, "artifact": True, "next": True, "session_name": False, "carry": False,
          "settled": False, "read": False}
WHY = {"misrooted": "SPECS_PATH is misplaced, or the run's environment changed", "unset": "SPECS_PATH is not set",
       "unwritable": "SPECS_PATH cannot be written", "superseded": "another session holds this tree"}
NO_FILE = "no file here takes it"
STEPS = {"feedback": "feedback", "followups": "follow-ups", "cost": "the cost entry", "resume": "the resume pointer"}
WAITS = re.compile(r"\s*\(waiting since ([^()]*)\)")  # session-hygiene §1's marker
KEYS = re.compile(r"(?<![A-Za-z0-9_-])[A-Z][A-Z0-9_]*(?:-[0-9]+)+(?![A-Za-z0-9_-])")  # addressing §1's grammar, in a text
ASKS = re.compile(r"(?<![\w/.-])/(?:[a-z0-9-]+:)?([a-z][a-z0-9-]*)(?![\w-])")  # a command, as a text names one
DONE = ("prd fully processed", "none")  # a Next step that asks for nothing
ASKED = re.compile(ASKS.pattern + r"`?\s+`?(" + KEYS.pattern[len("(?<![A-Za-z0-9_-])"):] + r")((?:`?\s+`?--[a-z][a-z-]*)*)")  # and the unit and the flags behind it
RAN = re.compile(r"^- \*\*Last completed:\*\* *(`?(/[^\n]*?) \u2014 command complete`? *\(([0-9-]+T[0-9:.]+(?:Z|[+-][0-9:]+))\))$", re.M)
RUN_FLAGS = {"--skip-costs", "--skip-feedback", "--enforce-model", "--checks-first"}  # run-flags: how a run works, never what it makes
MERGED = re.compile(r"Merge pull request #\d+ from [^/\s]+/(\S+)|Merge (?:remote-tracking )?branch '(?:origin/)?([^']+)'.*|Merged in (\S+) \(pull request #\d+\)")
TASK = re.compile(r"\s*[-*+] \[([ xX])\] (.*)")  # a task as a person may have written or ticked one
FIELDS = ("Last completed", "Artifact", "Next step", "Suggested session name", "Carry-forward decisions", "Read")  # a pointer's template lines
BULLET = re.compile(r"\s*(?:[-*+\u2022\u2013]|[0-9]+[.)])\s+(?=\S)")
GUARD_TIMEOUT = 60  # seconds one run-folder.py call may take


class _TakenOver(Exception):
    """Another session holds the run folder (run-folder.py's exit 9), whose line this carries: the run stops and writes nothing more."""


class _Folder:
    """The run folder at <path>, None where the run keeps none, as run-folder.py answers for it. A call that could not run costs
    the run its folder and nothing else (run-folder §2): <why> is its line then, and no further call is made."""

    def __init__(self, host, path):
        self.host, self.path, self.why = host, path, None

    def ask(self, name, *args):
        """The JSON object run-folder.py <name> prints on this folder for <args>; {} where there is none. _TakenOver where another
        session holds the run, or has finished it, which is what a read says of a folder that is gone."""
        if self.path is None:
            return {}
        argv = [sys.executable, os.path.join(self.host.here, "run-folder.py"), name, self.path] + list(args)
        try:
            r = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=GUARD_TIMEOUT)
            said = " ".join(r.stderr.decode("utf-8", "replace").split())
            if r.returncode == 9 or r.returncode == 2 and "run folder no longer exists" in said:  # run-folder §2: both say the same
                raise _TakenOver(said)
            got = json.loads(r.stdout.decode("utf-8")) if r.returncode == 0 else None
        except (OSError, ValueError, subprocess.TimeoutExpired) as e:
            got, said = None, "run-folder.py: %s" % type(e).__name__
        if not isinstance(got, dict):
            self.path, self.why = None, said or "run-folder.py exited %d" % r.returncode
            return {}
        return got

    def note(self):
        """[the line that says the folder is lost], once, or []."""
        why, self.why = self.why, None
        return [self.host.lines.fill("rf.gone", {"<the script's stderr line>": why})] if why else []


def _options(host, tail, command, started):
    """--command and --started held to the tail's own checks, ahead of everything a call does."""
    if not isinstance(command, str) or not host.state.COMMAND_RE.fullmatch(command):
        raise tail._usage(host, "--command is /<name>, with no plugin, got %s" % tail._got(command))
    if started is not None and not host.state.STARTED_RE.fullmatch(started):
        raise tail._usage(host, "--started takes the started stamp start returned, and is left out where there is none, got %s" % tail._got(started))


def look(host, tail, pointers, specs, command, started, data):
    """`tail look`: what a run judges before its end. <data> holds the run's key, the folder it resolved and its level, `folders`, other
    folders whose follow-ups the run would write, run_folder, and all, true for every item and not only those that concern the run
    (_concerning). Returns print (the lines the environment check prints),
    report_only, items (the open items of the open pointers that concern this run: id, from -- the pointer's next step, or carried --,
    text, waiting, since when, branches: each branch of the specs repository that it names, "merged" or "not merged", where the
    run's start is on record, and done: what speaks for it that it is made since, _prove's), more (how many others are open), read (what `resume` takes back as `read`), unreadable (the pointers that could not be read), followups (each folder's
    file: whether it can be written, its open lines and its ticked ones), made (each part an earlier session of this run made,
    with its line), begun (those one began) and stop, as finish returns it."""
    _options(host, tail, command, started)
    data = _shape(host, tail, data, LOOK, "tail look")
    if not isinstance(data.get("all", False), bool) or data.get("key") is not None and not (isinstance(data["key"], str) and host.key_re.fullmatch(data["key"])):
        raise tail._usage(host, "all is true or false, and key a key of addressing §1's grammar, or null")
    folder, level = tail._placed(host, specs, data["folder"], data.get("level"), "folder", "level")
    more = data.get("folders") or []
    if not isinstance(more, list):
        raise tail._usage(host, "folders is a list, got %s" % tail._got(more))
    more = [tail._placed(host, specs, f, "prd", "folders", "level", True)[0] for f in more]
    ctx = tail._context(host, specs, command, started)
    tail._environment(ctx, dict(data, **tail._flags(host, data)))
    out = {"print": ctx["print"], "report_only": ctx["report_only"], "items": [], "read": [], "unreadable": [], "followups": [],
           "more": 0, "made": {}, "begun": [], "stop": None}
    folder_ = _run_folder(host, tail, data)
    try:
        for part in PARTS:
            state = folder_.ask("effect", EFFECTS[part], "state").get("state")
            if state == "done":
                out["made"][part] = folder_.ask("fact", EFFECTS[part]).get("value") or ""
            elif state == "started":
                out["begun"].append(part)
    except _TakenOver as e:
        return dict(out, stop=str(e))
    out["print"] += folder_.note()
    if ctx["report_only"]:
        return out
    held = _held(ctx, tail, pointers, folder, level)
    default = (ctx["rec"] or {}).get("default_ref")
    _prove(host, specs, default, held)
    out["items"], out["more"] = _concerning(host, specs, default, held["items"], data.get("key"), command, data.get("all"))
    out["read"], out["unreadable"] = held["read"], held["unreadable"]
    for f in dict.fromkeys([folder] * (folder is not None) + more):
        rel = os.path.relpath(os.path.join(f, tail.FOLLOW_UPS), os.path.realpath(specs))
        text, why = tail._read(ctx, rel) if os.path.isdir(f) else (None, "no folder")
        tasks = [(m.group(1) != " ", m.group(2)) for m in (TASK.fullmatch(row.rstrip()) for row in (text or "").split("\n")) if m]
        out["followups"].append({"folder": f, "writable": why is None and tail.writable(f),
                                 "open": [line for ticked, line in tasks if not ticked], "ticked": [line for ticked, line in tasks if ticked]})
    return dict({k: v for k, v in out.items() if k != "items"}, items=out["items"])  # last: a call that prints much is cut at its end


SHOWN = 24000  # characters of items look shows at most, unless it is asked for all: a call that prints more is cut by the harness


def _concerning(host, specs, default, items, key, command, every):
    """(the items of <items> that a run of <command> on <key> has to judge, as look shows them, how many others there are). A folder's
    pointers can carry hundreds, of every Epic and lane, and what the run does not name is carried anyway. It judges an earlier *next
    step*; an item that names <key>; one that names <command> and no key; one whose branches in the specs repository have all
    landed; and one that names branches, each of them merged, and no command (_prove). What it judges for its own sake stands first, and
    the two last have a room of their own. With <every>, all of them. The branches of an item it judges are each tested in full, those of another only by git's own
    list of what the default branch holds, which one call gives."""
    landed = [None] * len(items)
    texts = [item["text"] for item in items]
    try:
        quick = host.landed_in(specs, default, texts, True) if default else [{}] * len(items)
    except host.not_run:
        default, quick = None, [{}] * len(items)
    mine = [bool(every) or item["from"] == "next step" or key is not None and key in KEYS.findall(text)
            or not KEYS.search(text) and command[1:] in [m.group(1) for m in ASKS.finditer(text)]
            for item, text in zip(items, texts)]
    if default and any(mine):
        try:
            full = iter(host.landed_in(specs, default, [text for text, yes in zip(texts, mine) if yes]))
            landed = [next(full) if yes else None for yes in mine]
        except host.not_run:
            pass  # the run makes the check by hand
    out, others = [], []
    for item, yes, whole, fast in zip(items, mine, landed, quick):
        if yes or fast and all(fast.values()) or item["merges"]:
            named = whole if whole is not None else fast if not yes else None
            shown = dict({k: item[k] for k in ("id", "from", "text", "waiting")}, **(
                {"branches": {name: "merged" if ok else "not merged" for name, ok in named.items()}} if named else {}))
            (out if yes else others).append(dict(shown, done=item["done"]) if item["done"] else shown)
    shown = []
    for some, room in ((out, SHOWN), (others, SHOWN // 4)):  # another unit's leave the run's own their place
        for item in some:
            room -= len(json.dumps(item, indent=2, ensure_ascii=False)) + 6 * len(item)  # set in deeper, as it is printed
            if room < 0 and not every:
                break
            shown.append(item)
    return shown, len(items) - len(shown)


def _prove(host, specs, default, held):
    """Marks each of <held>'s items with done, what speaks for it that what it asks for is made, each a line for the run to compare
    with the text, and with merges, whether it names branches of the specs repository, each of them merged, and no command. For a command
    of the family with the unit behind it that is the *Last completed* line, as it stands, of each run of that command on that unit, with
    the same flags but those that say how a run works (RUN_FLAGS), later than the item waits: one that says `command complete` and
    nothing else, with a time that has an offset, since any other reading can take a run for later or for whole. Of runs whose line
    reads the same but for the time the last is given, and five of them at most, the latest.
    For a branch with no ref here it is a merge that the default branch names, later than the item was written down: in the first of the
    pointers that carried it on, in the same words on a line of its own, each to one that read it (_written), and later than any pointer that names that branch as the
    place of its artifact, since a name, and an item, can come again. A branch's name comes from those merges and is looked for in the text, never read out of it; one that has a ref
    is landed_in's to tell. Whether the text asks for more, another unit, a repository, a correction in words, no program tells."""
    ran, family, same, chain, raised = [], _family(host), {}, {}, {}  # same: a line as it reads, and what it says; most stand in many pointers
    for name, text in held.pop("texts").items():
        lines = [line for line in text.split("\n") if line]
        same.update((line, _same(_plain(line))) for line in lines if line not in same)
        reads = re.findall(r"^- \*\*Read:\*\* (.*)$", text, re.M)
        ended = _moment(_ended(text))
        says = {same[line] for line in lines} | {_same(_plain(x)) for x in re.findall(r"^- \*\*Next step:\*\*(.*)$", text, re.M)}
        chain[name] = (ended, says, [x.split(" ")[0] for x in reads[0].split(", ")] if len(reads) == 1 else [])
        for branch in host.branches_named(" ".join(re.findall(r"^- \*\*Artifact:\*\*(.*)$", text, re.M))) if ended != NEVER else ():
            raised[branch] = max(ended, raised.get(branch, ended))
        for said, args, when in RAN.findall(text):
            m = ASKED.match(args)
            if m and _moment(when) != NEVER:
                ran.append(((m.group(1), m.group(2), frozenset(re.findall(r"--[a-z-]+", args)) - RUN_FLAGS), _moment(when), said))
    ran.sort(key=lambda run: run[1])
    written = [_written(chain, item["id"].rpartition("#")[0] + ".md", _same(item["text"])) for item in held["items"]]
    merged = _merges(host, specs, default, min(written, default=NEVER))
    for item, start in zip(held["items"], written):
        done = []
        for m in ASKED.finditer(item["text"]):
            if m.group(1) in family:
                asked = (m.group(1), m.group(2), frozenset(re.findall(r"--[a-z-]+", m.group(3))) - RUN_FLAGS)
                later = [said for run, when, said in ran if run == asked and when > _moment(item["waiting"])]
                words = [said.rpartition(" (")[0] for said in later]
                done += [said for n, said in enumerate(later) if words[n] not in words[n + 1:]]
        named = host.branches_named(item["text"])
        gone = [b for b in sorted(named) if b in merged and merged[b] > max(start, raised.get(b, start))]
        item["done"] = list(dict.fromkeys(done))[-5:] + ["%s was merged on %s" % (b, merged[b].date().isoformat()) for b in gone]
        item["merges"] = bool(gone) and len(gone) == len(named) and not any(m.group(1) in family for m in ASKS.finditer(item["text"]))


def _written(chain, name, line):
    """When <line> was written down: the earliest time among the pointer <name> and those it came through, each of which holds it and was read by
    one after it; <chain> holds {name: (its time, what its lines say, the pointers it read)}."""
    seen, ahead = set(), [name]
    while ahead:
        at = ahead.pop()
        if at in chain and at not in seen and (at == name or line in chain[at][1]):
            seen.add(at)
            ahead += chain[at][2]
    return min((chain[at][0] for at in seen), default=NEVER)


def _merges(host, specs, default, since):
    """{branch: when it was last merged} of the branches that merge commits on the default branch name in their first line, as GitHub, GitLab,
    Bitbucket and git word it, those alone that have no ref in this clone, since <since>, before which nothing here waits."""
    if not default or since == NEVER:
        return {}
    try:
        here = host.refs_here(specs)
        rows = host.merge_subjects(specs, default, since)
    except host.not_run:
        return {}
    out = {}
    for when, subject in rows:
        m = MERGED.fullmatch(subject)
        name = m and next(filter(None, m.groups()))
        if name and name not in here:
            out[name] = max(_moment(when), out.get(name, _moment(when)))
    return out


def finish(host, tail, pointers, specs, command, started, data):
    """`tail finish`: each part of <data> made, in PARTS' order. Returns print, the lines to print, in order; report, the texts
    that stand nowhere but in the run's own output, where a part could not be written; ask, null or §9's question about this
    session's pending cost file; path, the pointer's file, or null; failed, {part, error} of each that failed; and stop, null, or
    run-folder.py's line where another session took the run folder over, after which the run ends as run-folder §2 says."""
    _options(host, tail, command, started)
    data, calls = _checked(host, tail, pointers, specs, command, data)
    folder = _run_folder(host, tail, data)
    out = {"print": [], "report": [], "ask": None, "path": None, "failed": [], "stop": None}
    for part, call, given, own in calls:
        guarded = folder.path is not None and call != "skip-cost" and given.get("entry") != "emit-block"
        try:
            line = _made_before(host, folder, part) if guarded else None
            out["print"] += folder.note()
            if line is not None:
                out["print"] += [line] if line else []
                continue
            if part == "resume":
                out["print"] += [host.lines.fill("rp.unreadable", {"<file>": name}) for name in own["unreadable"]]
            try:
                got = tail.member(host, call, specs, command, started, given) if not (part == "resume" and own["error"]) else {
                    "print": [], "error": own["error"], "report_only": False, "reason": None}
            except host.not_run as e:  # the record could not be saved: said, and never the end of the call
                got = {"print": [], "error": " ".join(str(e).split()), "report_only": False, "reason": None}
            line = _said(host, tail, specs, part, call, given, own, dict(got, noted=tail._write_local), out)
            if guarded:
                folder.ask("fact", EFFECTS[part], "--set", line)
                folder.ask("effect", EFFECTS[part], "done")
                out["print"] += folder.note()
        except _TakenOver as e:
            out["stop"] = str(e)
            break
    return out


def _shape(host, tail, data, keys, what):
    """<data>, checked to be an object with every required key of <keys> and no other key."""
    tail._keys(host, data, what + "'s input", tuple(k for k in keys if keys[k]), tuple(k for k in keys if not keys[k]))
    return dict(data)


def _checked(host, tail, pointers, specs, command, data):
    """(<data> with its defaults, [(part, the tail call that makes it, that call's input, what of the part is this module's
    own)]): the whole input held to each call's own checks before any of them runs. A usage error names the part it is in."""
    data = _shape(host, tail, data, dict(SHARED, **{p: False for p in PARTS}), "tail finish")
    due = [p for p in PARTS if data.get(p) is not None]
    if not due:
        raise tail._usage(host, "tail finish takes a part that is due, one of: %s" % ", ".join(PARTS))
    if (data.get("plugin_root") is None) == (data.get("plugin_version") is None):
        raise tail._usage(host, "tail finish takes plugin_root or plugin_version, one of the two")
    if data.get("plugin_root") is not None:
        data["plugin_version"] = _version(host, tail, data["plugin_root"])
    common = {k: data[k] for k in tail.COMMON if k in data}
    named = common
    if isinstance(data["key"], str) and data["folder"] is None:  # feedback-emission §2 tier 1 and cost-emission §8 tier 1, and no other rule
        named = dict(common, **dict(zip(("folder", "level"), host.folder_of(specs, data["key"]))))
    slugs = {k: data.get(k) for k in ("docs_repo_slug", "repo_slug")}
    mode = data.get("entry_command")
    if mode is not None and not (isinstance(mode, str) and tail.ENTRY_COMMAND_RE.fullmatch(mode) and mode.split(" ")[0] == command):
        raise tail._usage(host, "entry_command is the --command with a mode in parentheses after it, got %s" % tail._got(mode))
    calls = []
    for part in due:
        try:
            call, given, own = _part(host, tail, part, data[part], named if part in ("feedback", "cost") else common, slugs, mode)
            if part == "resume":
                given["body"], own = _pointer(host, tail, pointers, specs, command, own, given)
                if max(map(len, given["body"])) > tail.RESUME_CAP or sum(map(len, given["body"])) + len(given["body"]) > tail.LINES_CAP:
                    given["body"], own = ["-"], dict(own, error="what earlier runs left open is too long to write again; every pointer stays "
                                                                "open")  # it fails alone
            tail._validate(host, call, specs, given, command)
            if part == "cost" and given.get("invocation") is None and tail.resolve_transcript(
                    os.getcwd(), os.path.expanduser("~"), None, host, tail._context(host, specs, command, None)["session"]) is None:
                raise tail._usage(host, "this session's transcript is not found by CLAUDE_CODE_SESSION_ID: add invocation, "
                                        "{\"skill\": \"<plugin>:<name>\", \"args\": \"<the arguments as typed>\"}")
        except host.not_run as e:
            text = str(e)
            raise tail._usage(host, "%s: %s" % (part, text[len("usage: "):] if text.startswith("usage: ") else text)) from None
        calls.append((part, call, given, own))
    return data, calls


def _version(host, tail, root):
    """The version in <root>/.claude-plugin/plugin.json, <root> the root of the plugin whose command runs."""
    try:
        with open(os.path.join(root, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
            return json.load(fh)["version"]
    except (OSError, ValueError, KeyError, TypeError):
        raise tail._usage(host, "plugin_root is the root of the plugin whose command runs, with a .claude-plugin/plugin.json "
                                "that names its version, got %s" % tail._got(root)) from None


def _part(host, tail, part, given, common, slugs, mode):
    """(the tail call that makes <part>, its input, what of <given> is this module's own: feedback's counts of what each entry had
    taken out, whether the user cancelled the preview of the follow-ups, what set --skip-costs, the pointer's words). <mode> is the
    command with its mode, as both entries name it, or None."""
    if not isinstance(given, dict):
        raise tail._usage(host, "a part is an object, got %s" % tail._got(given))
    if part == "resume":
        return "resume", dict(common), given
    if part == "followups":
        cancelled = given.get("cancelled", False)
        if not isinstance(cancelled, bool) or cancelled and given.get("items"):
            raise tail._usage(host, "cancelled is true where the user cancelled the preview, and items is empty then")
        return "followups", dict(common, **dict({"items": []}, **{k: v for k, v in given.items() if k != "cancelled"})), cancelled
    if part == "cost":
        if "skip" not in given:
            return "cost", dict(common, **dict(slugs, **dict({"entry_command": mode}, **given))), None
        if given["skip"] not in SKIPS:
            raise tail._usage(host, "skip is flag or env, whichever set it, got %s" % tail._got(given["skip"]))
        return "skip-cost", {k: v for k, v in given.items() if k != "skip"}, given["skip"]
    if given.get("entry") not in ENTRIES:
        raise tail._usage(host, "entry is one of %s, got %s" % (", ".join(ENTRIES), tail._got(given.get("entry"))))
    entries, counts = given.get("entries"), []
    for n, e in enumerate(entries if isinstance(entries, list) else [], 1):
        got = e.get("redacted", {}) if isinstance(e, dict) else {}
        if not (isinstance(got, dict) and all(k in REDACTED and type(v) is int and v >= 0 for k, v in got.items())):
            raise tail._usage(host, "entry %d's redacted counts %s, got %s" % (n, ", ".join(REDACTED), tail._got(got)))
        counts.append(got)
    if isinstance(entries, list):
        given = dict(given, entries=[{k: v for k, v in e.items() if k != "redacted"} if isinstance(e, dict) else e for e in entries])
        if given["entry"] == "emit-bugs":  # tail feedback leaves these out, so their counts go too
            counts = [c for c, e in zip(counts, entries) if not (isinstance(e, dict) and e.get("impact") == "polish")]
    return "feedback", dict(common, **dict(slugs, **dict({"command": mode}, **given))), counts


# ---- a run folder ----------------------------------------------------------------------------------------------------

def _run_folder(host, tail, data):
    """The _Folder of <data>'s run_folder, an absolute path, or null."""
    path = data.get("run_folder")
    if path is not None and not (isinstance(path, str) and os.path.isabs(path)):
        raise tail._usage(host, "run_folder is the absolute path of the run's folder, or null, got %s" % tail._got(path))
    return _Folder(host, path)


def _made_before(host, folder, part):
    """The line of <part> where an earlier session of this run made it, "" where that has none, and None where it is to be made
    now, its start recorded. A cost step that an earlier session began is not made again (cost-emission §11, *Guarded*)."""
    state = folder.ask("effect", EFFECTS[part], "state").get("state")
    if state == "done":
        return folder.ask("fact", EFFECTS[part]).get("value") or ""
    if state == "started" and part == "cost":
        line = host.lines.fill("cost.begun", {})
        folder.ask("fact", EFFECTS[part], "--set", line)
        folder.ask("effect", EFFECTS[part], "done")
        return line
    folder.ask("effect", EFFECTS[part], "start")
    return None


# ---- what a part says ------------------------------------------------------------------------------------------------

def _why(got):
    return WHY.get(got.get("reason"), NO_FILE)


def _rel(specs, path):
    """<path> from the top of <specs>, each by its real folder: SPECS_PATH can lead through a link, and <path> as it was given."""
    return os.path.relpath(_real(path), os.path.realpath(specs))


def _real(path):
    """<path> by the real folder it is in; the file itself is not followed."""
    return os.path.join(os.path.realpath(os.path.dirname(path)), os.path.basename(path))


def _said(host, tail, specs, part, call, given, own, got, out):
    """<got>, what the tail call made of <part>, put into <out>: its lines, what the report has to hold, §9's question, its
    error. Returns the part's one line, which a run folder keeps for a session that resumes the run."""
    fill, lines = host.lines.fill, list(got["print"])
    if part == "feedback":
        notice = [line for line in lines if line == fill("fb.unfiled", {})]  # it speaks of the file the line before it names
        lines = [line for line in lines if line not in notice] + _feedback_lines(host, specs, given, own, got, out) + notice
    elif part == "followups":
        out["report"].extend(_kept(tail, specs, given, got))
        if own or given["items"] and not got.get("paths"):
            lines.append(fill("fu.cancelled" if own else "fu.none", {}))
    elif call == "skip-cost":
        lines.append(fill(SKIPS[own], {}))
    elif part == "cost":
        lines += _cost_lines(host, specs, given, got, out)
    else:
        out["path"] = got.get("path") if got.get("written") else None
    if got.get("error"):
        out["failed"].append({"part": part, "error": got["error"]})
        if part != "resume" or not lines:  # a pointer's failed write has its own line
            lines.append(fill("fb.step-failed", {"<step>": STEPS[part], "<reason>": got["error"]}))
    out["print"].extend(lines)
    return " ".join(" ".join(line.split()) for line in lines)


def _kept(tail, specs, given, got):
    """The follow-ups that no file took, as the report shows them: the lines the notices speak of."""
    took, root = {_real(f["path"]) for f in got.get("files") or []}, os.path.realpath(specs or os.sep)
    out = []
    for item in given["items"]:
        folder = item.get("folder") or given.get("unit_folder") or given.get("folder")
        if folder is None or os.path.join(os.path.realpath(os.path.join(root, folder)), tail.FOLLOW_UPS) not in took:
            note = item.get("note")
            out.append(tail.OPEN + item["line"].strip() + ("\n\n## %s\n\n%s" % (note["heading"].strip(), note["body"].strip()) if note else ""))
    return out


def _feedback_lines(host, specs, given, counts, got, out):
    fill, entries = host.lines.fill, got.get("entries") or []
    wrote = [n for n, e in enumerate(entries) if e["outcome"] == "written"]
    lines = [host.lines.fill_count("flags.bugs", len(wrote))] if given["entry"] == "emit-bugs" else []
    if got.get("tier") == "report-only":
        kept = [text for text, e in zip(got["rendered"], entries) if e["outcome"] == "report-only"]
        out["report"].extend(kept)
        return lines + ([fill("fb.kept", {"<reason>": _why(got), "<n>": len(kept)})] if kept else [])
    if got.get("path"):
        lines.append(fill("fb.logged", {"<n>": len(wrote), "<m>": len(entries) - len(wrote) or None, "<file>": _rel(specs, got["path"])}))
        taken = [(k, sum(counts[n].get(k, 0) for n in wrote)) for k in REDACTED]
        if any(n for _, n in taken):
            lines[-1] += "; redacted %d value(s): %s" % (sum(n for _, n in taken), ", ".join("%s ×%d" % x for x in taken if x[1]))
    return lines


def _cost_lines(host, specs, given, got, out):
    fill, lines = host.lines.fill, []
    lines += [fill("cost.lost", {"<command>": name}) for name in got.get("unmatched") or []]
    if got.get("deferred_unreadable"):
        lines.append(fill("cost.unreadable", {}))
    if got.get("path"):
        lines.append(fill("cost.wrote", {"<file>": _rel(specs, got["path"])}))
    elif got.get("entry"):
        out["report"].append(got["entry"])
        lines.append(fill("cost.kept", {"<reason>": _why(got)}))
    out["report"].extend(r["entry"] for r in got.get("replayed") or [] if not r.get("path"))
    mine, others = _pending(host, got)
    if mine:
        out["ask"] = {"print": [fill("cost.pending", {"<date>": p["date"] or "no date", "<commands>": ", ".join(c for c in p["commands"] if c),
                                                      "<total>": "%.2f" % p["total"]}) for p in mine],
                      "choices": ["Move it to %s (Recommended)" % given["key"], "Leave it pending"],
                      "move": {"files": [p["file"] for p in mine], "folder": given["folder"], "level": given["level"], "key": given["key"]}}
    if others:
        lines.append(fill("cost.others", {"<n>": len(others), "<SPECS_PATH>": specs}))
    return lines


def _pending(host, got):
    """cost-emission §9's two kinds of the pending files tail cost listed: this session's own to offer, no entry of it charged to
    plugin-feedback, and none where this session was asked already, which is noted beside the checkpoint as the offer is made;
    and every other."""
    files = got.get("pending") or []
    mine = [p for p in files if p["preselected"]]
    if mine:
        note = os.path.join(os.path.expanduser("~"), ".claude", "dev-workflows", "cost-state", "asked-%s.json" % mine[0]["session"])
        if os.path.exists(note) or not got["noted"](note, json.dumps({"asked": host.stamp()}), "replace")["ok"]:
            mine = []
    return mine, [p for p in files if p not in mine]


# ---- the resume pointer ----------------------------------------------------------------------------------------------

def _family(host):
    """The bare names of the family's commands, by command-namespaces.json."""
    sc = host.session_cost()
    return {name for names in (sc.load_namespace_map(sc.DEFAULT_NAMESPACE_MAP) or {}).values() for name in names}


def _items(text):
    """[(its place, its text)] of what a pointer's <text> leaves open: 0 for its *Next step*, then 1 on, in order: each item of its
    *Carry-forward decisions*, and whatever else stands in it beside the template's own lines (FIELDS), a bold line, a section or a
    sentence a person or a run added, since a pointer that is read is closed and nothing of it may go unread. A field's own line is
    what stands behind its name and is set in below it, up to a bullet, a heading, a blank line or a line at the margin (_field)."""
    blocks, name = [[None, []]], None
    for line in text.split("\n"):
        name = next((f for f in FIELDS if line.startswith("- **%s:**" % f)), None)
        if name is not None:
            blocks.append([name, [line[len("- **%s:**" % name):]]])
        else:
            blocks[-1][1].append(line)
    ahead, first, loose = "", [], []
    for name, rows in blocks:
        if name == "Carry-forward decisions":
            lead = _plain(rows[0])
            first += _listed_items(rows[1:], lead) if lead.endswith(":") else _listed_items(rows)
        elif name is None:
            loose += _listed_items([row for row in rows if not row.startswith("# Resume ")])
        else:
            own, more = _field(rows)
            if name == "Next step":  # a second one stands beside the first
                loose += [ahead] if ahead else []
                ahead = own
            loose += _listed_items(more)
    return [(0, ahead)] * (ahead.strip(" .`*").lower() not in DONE + ("",)) + list(enumerate(first + loose, 1))


def _field(rows):
    """(what a field's own line says, the lines after it), <rows> the text behind its name and every line down to the next field."""
    n = 1
    while n < len(rows) and rows[n].strip() and rows[n][0] in " \t" and not BULLET.match(rows[n]) and rows[n].lstrip()[0] != "#":
        n += 1
    return _plain(" ".join(rows[:n])), rows[n:]


def _listed_items(rows, lead=None):
    """The items of <rows>, each one line of text, <lead> the words that introduce them, or None. A bullet is one, with the lines set in deeper below it; so is every other line, of
    a paragraph, a table or a heading, since one that is joined to another goes when that is settled. A bullet below a bullet is an
    item of its own behind the words of the one above it, which is none itself where it only introduces what follows (it ends in a
    colon). A line without a letter or a digit, a fence or a table's rule, is none."""
    items, above = [], []  # above: the bullets this line can stand below, outermost first, each [indent, its item]
    if lead is not None:
        items.append({"text": lead, "lead": None, "below": False})
        above.append([-1, items[0]])
    for row in rows:
        if not re.search(r"\w", row):
            continue
        m, indent = BULLET.match(row), len(row.expandtabs()) - len(row.expandtabs().lstrip())
        while above and indent <= above[-1][0]:
            above.pop()
        if m:
            item = {"text": _plain(row), "lead": above[-1][1] if above else None, "below": False}
            if above:
                above[-1][1]["below"] = True
            items.append(item)
            above.append([indent, item])
        elif above and above[-1][0] >= 0:
            above[-1][1]["text"] += " " + _plain(row)
        else:
            items.append({"text": _plain(row), "lead": None, "below": False})

    def whole(item):
        return (whole(item["lead"]) + " " if item["lead"] else "") + item["text"]
    out = [whole(item) for item in items if not (item["below"] and item["text"].endswith(":"))]
    return [text for text in out if text.strip(" .`*").lower() != "none"]


def _held(ctx, tail, pointers, folder, level, read=None):
    """What pointers of the run's PRD directory hold (session-hygiene §1, *Read the folder's open pointers first*), those that are
    open, or, where <read> is given, those that it names, open still or not: read, the entries of a new pointer's *Read* line;
    items, each {id, from, text, waiting, asks}: from "next step" or "carried", waiting the datetime the item has waited since, as
    its pointer writes it, the latest where it holds several, marks how many it holds, asks whether it names a command of the family;
    unreadable, the files that could not be read; texts, {name: text} of every pointer there, open or not; and legacy, the entry of the one an earlier release writes, or None."""
    out = {"read": [], "items": [], "unreadable": [], "legacy": None, "texts": {}}
    prd = tail.prd_dir(ctx["specs"], folder, level)
    if prd is None or not os.path.isdir(prd):
        return out
    base = os.path.relpath(os.path.join(prd, "dev-workflows"), os.path.realpath(ctx["specs"]))
    files = {}
    for name in tail._listing(os.path.join(prd, "dev-workflows", tail.RESUME_DIR)):
        if name.endswith(".md") and not name.startswith("."):
            text, why = tail._read(ctx, "%s/%s/%s" % (base, tail.RESUME_DIR, name))
            files[name] = "" if why is not None or text is None else text  # an unreadable one lists nothing and stays
    legacy = tail._read(ctx, base + "/resume.md")[0]
    got, family = pointers.classify(files, legacy, None), _family(ctx["host"])
    out["texts"] = {name: text.replace("\r\n", "\n") for name, text in [*files.items(), ("resume.md", legacy)] if text}
    out["unreadable"] = ["%s/%s/%s" % (base, tail.RESUME_DIR, name) for name in got["unreadable"]]
    old = "resume.md (%s)" % (_ended(legacy.replace("\r\n", "\n")) or "no datetime") if legacy is not None else None
    out["legacy"] = old
    for entry in [old] * (got["legacy"] == "open") + got["open"] if read is None else read:
        if entry != old and entry not in files:
            continue
        text, stem = (legacy, "resume") if entry == old else (files[entry], entry[:-len(".md")])
        text = text.replace("\r\n", "\n")
        ended = _ended(text)
        out["read"].append(entry)
        for n, item in _items(text):
            since = WAITS.findall(item)
            out["items"].append({"id": "%s#%d" % (stem, n), "from": "next step" if n == 0 else "carried", "text": item,
                                 "waiting": max(since, key=_moment) if since else ended, "marks": len(since),
                                 "asks": bool(since) or any(m.group(1) in family for m in ASKS.finditer(item))})
    return out


def _plain(text):
    """An item as one line of text that can be written: its list mark, line breaks, control characters and bytes that are no
    UTF-8 gone."""
    text = text.encode("utf-8", "surrogateescape").decode("utf-8", "replace")
    return re.sub(r"^(?:[-*+\u2022\u2013]|[0-9]+[.)])\s+", "", " ".join(re.sub("[\x00-\x1f]", " ", text).split()))


def _ended(text):
    """The datetime a pointer's *Last completed* line ends with, as it reads, or None."""
    found = re.findall(r"^- \*\*Last completed:\*\*.*\(([^()]*)\)", text, re.M)
    return found[0] if len(found) == 1 else None


NEVER = datetime.datetime.max.replace(tzinfo=datetime.timezone.utc)  # a time no program can read: nothing is later


def _moment(stamp):
    """A waiting datetime to compare by, as session-hygiene §1 reads one: without an offset in UTC, without a time the end of its day."""
    text = (stamp or "").strip()
    try:
        when = datetime.datetime.fromisoformat(text + "T23:59:59" if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text) else text.replace("Z", "+00:00"))
    except ValueError:
        return NEVER
    return when if when.tzinfo else when.replace(tzinfo=datetime.timezone.utc)


def _same(text):
    """What two copies of one item share: the text without its waiting time, code marks and closing full stop."""
    return " ".join(WAITS.sub("", text).replace("`", "").split()).rstrip(" .")


def _own(host, tail, pointers, specs, command, given, common):
    """The run's own words for its pointer (RESUME), checked: each one line of text that redact_text leaves as it is, since a
    line it cuts would say something else; `read` as look gave it; and `settled`, ids of items the pointers in `read` hold."""
    given = _shape(host, tail, given, RESUME, "resume")
    if not (isinstance(given["role"], str) and tail.SLUG_RE.fullmatch(given["role"])):
        raise tail._usage(host, "role is the run's lane, pm, pa, pe, dev or sec, got %s" % tail._got(given["role"]))
    for k in ("carry", "settled", "read"):
        if not isinstance(given.get(k, []), list):
            raise tail._usage(host, "%s is a list, got %s" % (k, tail._got(given[k])))
    named = [(k, given[k]) for k in ("completed", "artifact", "next", "session_name") if given.get(k) is not None or k != "session_name"]
    named += [("item %d of carry" % n, t) for n, t in enumerate(given.get("carry", []), 1)]
    own = {what: tail._one_line(host, text, what) for what, text in named}
    for what, text in own.items():
        if host.redact_text(text) != text:
            raise tail._usage(host, "%s holds an address of which the redaction cuts a part, what follows it up to an @ included: "
                                    "word it without a login name, a query, or an @ behind the address" % what)
    ctx = tail._context(host, specs, command, None)
    folder, level = tail._placed(host, specs, common["folder"], common.get("level"), "folder", "level")
    none, read = {"read": [], "items": [], "unreadable": [], "legacy": None}, given.get("read")
    opened = _held(ctx, tail, pointers, folder, level) if specs else none
    if read is None and opened["read"]:
        raise tail._usage(host, "read is missing: an earlier run's pointer is open here, so call tail look first, and hand its read back")
    listed = (_listed(ctx, tail, folder, level) if specs else set()) - {os.path.basename(name) for name in opened["unreadable"]}
    if not all(isinstance(name, str) and (name in listed or name == opened["legacy"]) for name in read or []):
        raise tail._usage(host, "read holds an entry tail look did not give")
    held = _held(ctx, tail, pointers, folder, level, list(dict.fromkeys(read))) if read else none
    ids = {item["id"] for item in held["items"]}
    for n, one in enumerate(given.get("settled", []), 1):
        if not isinstance(one, str) or one not in ids:
            raise tail._usage(host, "entry %d of settled is no id of an item tail look gave" % n)
    return dict(own, role=given["role"], carry=[own["item %d of carry" % n] for n in range(1, len(given.get("carry", [])) + 1)],
                settled=set(given.get("settled", [])), folder=folder, level=level, held=held, unreadable=opened["unreadable"])


def _listed(ctx, tail, folder, level):
    """The names of the pointer files beside the run's PRD, open or not."""
    prd = tail.prd_dir(ctx["specs"], folder, level)
    return {n for n in tail._listing(os.path.join(prd, "dev-workflows", tail.RESUME_DIR)) if n.endswith(".md")} if prd else set()


def _pointer(host, tail, pointers, specs, command, given, common):
    """(the new pointer's lines, {unreadable: the pointers left as they are because they could not be read, error: None}): session-hygiene §1's template, its
    items the run's own first, then each item of the pointers in `read` that the run did not name as settled, whether or not
    another session has closed one meanwhile; of a *Next step* none that this run's says in the same words. Equal items stand
    once; one that asks for a command keeps since when it waits: the latest time the copies bring with them, a marker's or a *Next step*'s,
    since what is asked for again waits since then, and the earliest pointer's where none does."""
    own = _own(host, tail, pointers, specs, command, given, common)
    ahead, carried = _same(own["next"]), {}
    for text in own["carry"]:
        carried.setdefault(_same(text), [text, None, False])
    for item in own["held"]["items"]:
        same = _same(item["text"])
        if item["id"] in own["settled"] or item["from"] == "next step" and same == ahead:
            continue
        mine = carried.setdefault(same, [WAITS.sub("", item["text"]) if item["marks"] < 2 else item["text"], None, False])
        if item["marks"] < 2 and item["asks"] and item["waiting"]:
            asked = item["marks"] == 1 or item["from"] == "next step"  # by a time of its own; a copy without one is an older release's
            if mine[1] is None or asked > mine[2] or asked == mine[2] and (_moment(item["waiting"]) > _moment(mine[1])) == asked:
                mine[1:] = [item["waiting"], asked]
    items = [text + (" (waiting since %s)" % since if since else "") for text, since, _ in carried.values()]
    prd = tail.prd_dir(specs, own["folder"], own["level"]) if specs else None
    key = common["key"]
    prd_key = tail._prd_key(host, prd, key, own["level"]) if prd else None
    title = "%s / %s" % (prd_key, key) if own["level"] == "epic" and prd_key and prd_key != key else key or prd_key or "no key"
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    rows = ["# Resume — %s (%s)" % (title, own["role"]), "", "- **Last completed:** %s (%s)" % (own["completed"], now),
            "- **Artifact:** %s" % own["artifact"], "- **Next step:** %s" % own["next"]]
    rows += ["- **Suggested session name:** %s" % own["session_name"]] if "session_name" in own else []
    rows += ["- **Carry-forward decisions:**%s" % ("" if items else " none")] + ["  - " + text for text in items]
    return rows + ["- **Read:** %s" % (", ".join(own["held"]["read"]) or "none")], {"unreadable": own["unreadable"], "error": None}
