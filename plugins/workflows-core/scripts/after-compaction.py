#!/usr/bin/env python3
"""after-compaction.py — after a compaction, tells Claude where the text of the family command under way stands.

  after-compaction.py note        a SessionStart hook's JSON on stdin; prints one JSON object, or nothing
  after-compaction.py --selftest

A compaction replaces the conversation with a summary and keeps at most the start of a typed command's text: 20,000 to
60,000 characters, or none of it (measured on Claude Code 2.1.358). A skill's text comes back when it is called again; a
typed command is never called again. So the note names the command's file, its sections by line, and what the user typed.

What it prints is one JSON object: additionalContext, the note for Claude, and systemMessage, one line for the user. The
words of both stand in one place, WORDS.

WHICH COMMAND. It reads the session's transcript from its end. A command counts where three things hold:

- its name stands in command-namespaces.json: qualified, or bare where one plugin alone ships it;
- it was typed or called: a user's record that opens with the command envelope (either tag may come first) or with
  /<name> itself, or a call of the Skill tool. session-cost.py's own functions tell the envelope and the call, so there is
  one reader of both;
- the record made for it holds the command's text: the one that names the user's record as its parent, or the call as its
  source, and that Claude Code marked as its own (isMeta). So a pasted transcript, a refused call and a call answered with
  "already loaded" are no command. A bare name typed in a run with no terminal stands there as plain text, and Claude then
  calls the command through the Skill tool (Claude Code 2.1.358): that call counts as typed.

A command whose text is 20,000 characters or shorter comes back whole and is passed over. One has ended where a call
"specs-git.py ... end --command /<name>" follows it and specs-git.py holds no record of it, one started since it was typed,
or where that record says that the user called the run finished or abandoned (protects false). Before one that has ended, or
whose file is not found, an older one counts only where its record says that it is open. A run can go on after its end call,
as /brd-split does with Ground now: its run folder says so by the fact after-end, and then it counts as open too, in the
session that owns the folder, and the note names the section it goes on in. A command called by another, whose
text holds that call, is named beside it. A run the user stopped with no word on it looks like one that goes on, so the note
opens with the condition.

IT SAYS NOTHING, and Claude goes on as it did without it:

- in a subagent. agent_id is tested before the transcript is opened, since the event of a subagent names the main session's
  file (measured on 2.1.347 and 2.1.358);
- where the newest record of the transcript names a Claude Code below MIN_VERSION: below 2.1.323 the event has no agent_id,
  and a subagent would be told that it runs its parent's command;
- where no folder that Claude Code's plugin registry or its plugin cache holds has the command's file. A path that stands in
  the transcript alone is never printed;
- on any error.

WHAT IT PRINTS OF A TRANSCRIPT is the line the user typed, or the arguments of the call: up to its first line break, at most
QUOTED characters, without control characters, as a JSON string. The rest of the note comes from the command's own file, save the
stamp of the run's start, `started` in the record specs-git.py keeps of it, which a later call takes as --started and which
stood in that start's JSON alone. Where the command's file is no longer the text the run began with, the note says so.

It writes nothing. Exit 0 always for note; 2 on a usage error. --selftest exits 0 when every case passes and 1 otherwise.
Python standard library only, 3.9 on.
"""

from __future__ import annotations

import functools
import glob
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata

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
MIN_VERSION = (2, 1, 347)       # the oldest seen to give a subagent's event its agent_id, which came with 2.1.323
LONG = 20000                    # characters: a shorter command's text came back whole after every compaction looked at
TWO_READS = 80000               # characters: about what one Read returns, 25,000 tokens
QUOTED = 300
NOTE_MAX = 9500                 # Claude Code puts a longer text than 10,000 characters into a file and shows its start
BLOCK = 4 * 1024 * 1024
LINE_MAX = 64 * 1024 * 1024     # a longer line is passed over
AHEAD = 40                      # records after a command among which its text is looked for: it stood 1 to 6 records later

# Every word of the note and of the line, in order. {…} are filled in by note() and by notice().
WORDS = {
    "typed": 'The user typed /{name} earlier in this conversation, and no end of that run is recorded. What follows holds only if the '
             'summary shows that run still going on; if it ended, was stopped or was given up, none of it applies. It is no new '
             "request. The user's words, quoted: {quoted}",
    "called": '/{name} was called earlier in this conversation, and no end of that run is recorded. What follows holds only if the '
              'summary shows that run still going on; if it ended, was stopped or was given up, none of it applies. It is no new '
              'request. It was called with: {quoted}',
    "file": "After a compaction the conversation may hold only the start of a long command's text, or none of it. The whole text is "
            '{path}; ${{CLAUDE_PLUGIN_ROOT}} in it is {root}, and $ARGUMENTS {arguments}. Its sections, by line:',
    "arguments_typed": 'what the user typed after the name',
    "arguments_called": 'what it was called with',
    "changed": 'This file has changed since the run began; what the summary says was done stays done.',
    "opening": 'Lines {first}-{last}, before the first heading, hold for the whole run{closing}: each is read too where it is not in '
               'the conversation whole.',
    "closing": ', and so does {title} ({first}-{last})',
    "closing_alone": '{title} ({first}-{last}) holds for the whole run: it is read too where it is not in the conversation whole.',
    "modes": "The run is in one of this command's modes; which one is not known here, the summary shows it. The sections listed after "
             "a mode's heading are that mode's; one of another mode's is read only where a section of the run's own mode names it. "
             "Closing rules hold in their own mode alone: {rules}. Those of the run's own mode are read too where they are not in the "
             'conversation whole.',
    "phases": 'Each {unit} is worked from its own text, not from the summary. A section that is not in the conversation whole, after '
              'this compaction or because an earlier read was cleared, is read with the Read tool, by offset and limit: first the '
              'section the run stands in, then each later section when the run reaches it.',
    "others": ' A listed section that is neither a {unit} nor a mode nor a report holds rules for more than one {unit}; it is read '
              'where a {unit} names it.',
    "references": 'What the run had read before (shared references and their parts, the question rules escalation-rules core, files) '
                  'is gone too, unless it stands here word for word: a step that uses one loads it again first.',
    "started": 'Where a call of that run takes --started, its stamp is {started}, the `started` of its last start JSON.',
    "after_end": 'Its last commit is made. Where it still goes on, it does so in {title} ({first}-{last}), once its final report is out; '
                 'that section reads what is still to do from the run folder {folder} before anything else.',
    "inner": 'That run called /{name}, with: {quoted}. Its text is {path}, ${{CLAUDE_PLUGIN_ROOT}} in it is {root}, its sections:',
    "inner_end": "Where the summary shows that it has returned, only the outer command's text matters.",
    "subagent": 'None of this concerns a subagent.',
    "two_reads": ' (two reads)',
    "cut": ' (cut)',
    "line": 'workflows-core: this conversation was compacted. Claude was told where the full text of /{name} stands, in case its run '
            'goes on.',
}


@functools.lru_cache(maxsize=None)
def load(name):
    """The script <name> beside this one, as a module, with nothing written beside it."""
    kept, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec = importlib.util.spec_from_file_location(re.sub(r"\W", "_", name), os.path.join(HERE, name))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.dont_write_bytecode = kept


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except (OSError, ValueError):
        return None


def family():
    """{plugin: the names of its commands}, the family's own list."""
    with open(os.path.join(HERE, "command-namespaces.json"), encoding="utf-8") as fh:
        return {plugin: frozenset(held) for plugin, held in json.load(fh).items()}


# ==== the transcript ====

def back(fh, needles):
    """(where the line ends, the line) of each line that holds one of <needles>, the last line first."""
    end, parts, size = fh.seek(0, 2), [], 0  # parts: the end of a line that starts further up, its last piece first
    while end > 0:
        start = max(0, end - BLOCK)
        fh.seek(start)
        data = fh.read(end - start)
        cut = data.find(b"\n") + 1 if start else 0
        end = start
        if start and not cut:
            parts.append(data)
            size += len(data)
            if size > LINE_MAX:
                parts, size = [], 0
            continue
        body = data[cut:] + b"".join(reversed(parts))
        parts, size, lines = [data[:cut]], cut, {}
        for needle in needles:
            at = body.find(needle)
            while at >= 0:
                last = body.find(b"\n", at)
                last = len(body) if last < 0 else last
                lines[body.rfind(b"\n", 0, at) + 1] = last
                at = body.find(needle, last)
        for first in sorted(lines, reverse=True):
            yield start + cut + lines[first], body[first:lines[first]]


def record(line):
    try:
        found = json.loads(line)
    except (ValueError, RecursionError):
        return {}
    return found if isinstance(found, dict) else {}


def blocks(rec):
    """The content blocks of a record's message; a plain string is one block of text."""
    message = rec.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []


def words(rec):
    return "".join(b["text"] for b in blocks(rec) if b.get("type") == "text" and isinstance(b.get("text"), str))


def version(fh):
    """The version of Claude Code the newest record names, or None."""
    for _, line in back(fh, (b'"version"',)):
        found = record(line).get("version")
        if isinstance(found, str):
            numbers = re.match(r"(\d+)\.(\d+)\.(\d+)", found)
            return tuple(int(n) for n in numbers.groups()) if numbers else None
    return None


# What follows specs-git.py in a call that ends a run, in the form workflows-core:specs-git gives it: the options before the
# subcommand, then its own.
END = re.compile(r"""["']?(?:\s+--specs(?:\s+|=)(?:"[^"\n]*"|'[^'\n]*'|[^\s"']+))?\s+end\s(?:[^\n]*?\s)?--command[\s=]+["']?/([a-z][a-z0-9-]*)""")


def ended_by(rec):
    """The commands whose run a call in this record ends."""
    if rec.get("type") != "assistant":
        return []
    calls = [b["input"].get("command") for b in blocks(rec) if b.get("type") == "tool_use" and b.get("name") == "Bash" and isinstance(b.get("input"), dict)]
    parts = [part for call in calls if isinstance(call, str) for part in call.replace("\\\n", " ").split("specs-git.py")[1:]]
    return [found[1] for found in (END.match(part) for part in parts) if found]  # each by itself: a call can name hundreds


def text_after(fh, at, made):
    """The text Claude Code loaded for the command whose record ends at <at>: that of its own record <made> says is the one."""
    fh.seek(at)
    fh.readline()
    for _ in range(AHEAD):
        line = fh.readline(LINE_MAX)
        if not line:
            break
        rec = record(line)
        if rec.get("type") == "user" and rec.get("isMeta") and made(rec):
            return words(rec)
    return None


class Command:
    """One command of the family: plugin and name, what was typed or passed, the text it was loaded with -- None for a name
    typed as plain text that Claude Code put no text beside -- whether it was called, and when, as the transcript writes it.
    after: (its run folder, a heading) where the run goes on after its end call, else None. started: the stamp of the run's start, or
    None where no record of an open run says one."""

    after = started = None

    def __init__(self, plugin, name, shown, given, text, called, since):
        self.plugin, self.name, self.shown, self.given, self.text, self.called, self.since = plugin, name, shown, given, text, called, since


def commands(fh, names):
    """Each family command that ran, the newest first, with the names of the runs that ended after it."""
    every = "|".join(re.escape(n) for held in names.values() for n in held)
    # a quick look at a line, before anything is parsed or loaded for it: most name another skill, or a path
    ours = re.compile((r"specs-git\.py|(?:<command-name>/|\"skill\":\"|\"(?:content|text)\":\"\s*/)(?:[a-z-]+:)?(?:%s)(?![\w-])" % every).encode())
    ended = set()
    for at, line in back(fh, (b"<command-name>/", b'"skill":"', b"specs-git.py", b'"content":"/', b'"text":"/')):
        rec = record(line) if ours.search(line) else {}
        if not rec or rec.get("isSidechain"):
            continue
        ended.update(ended_by(rec))
        cost = load("session-cost.py")
        shown = None if rec.get("isMeta") else cost.command_envelope(rec, names)
        plain = None
        if not shown and rec.get("type") == "user" and not rec.get("isMeta"):
            plain = re.match(r"\s*/([a-z0-9:-]+)(?:\s+(.*))?$", words(rec), re.S)
            shown = plain and plain[1]
        if not shown:
            continue
        name = cost.claimable_command(shown, names)
        owners = [shown.split(":")[0]] if name else [p for p in names if shown in names[p]]
        if len(owners) != 1:
            continue
        if rec["type"] == "assistant":
            call = next(b for b in blocks(rec) if b.get("name") == "Skill" and isinstance(b.get("input"), dict) and b["input"].get("skill") == shown)
            given, own, key = call["input"].get("args"), call.get("id"), "sourceToolUseID"
        else:
            given = plain and plain[2] or re.search(r"<command-args>(.*)</command-args>", words(rec), re.S)
            given, own, key = given if isinstance(given, str) else given[1] if given else "", rec.get("uuid"), "parentUuid"
        text = text_after(fh, at, lambda r: r.get(key) == own) if own else None
        if plain and not text or text and len(text) > LONG:
            given, since = given if isinstance(given, str) else "", str(rec.get("timestamp") or "")
            yield Command(owners[0], name or shown, shown, given, text, rec["type"] == "assistant", since), ended


def under_way(fh, names, open_run, goes_on, home):
    """(the command whose run goes on as far as the transcript shows, the one it called) — each a (Command, Home) or None."""
    inner, older = None, False  # older: a later run has been passed, so one before it must be recorded as open
    for command, ended in commands(fh, names):
        if command.text is None:
            if inner and inner[0].name == command.name:  # the user typed its name, and Claude called it for them
                inner[0].called, inner[0].shown, inner[0].given = False, command.shown, command.given
                return inner, None
            continue
        stands = open_run(command)
        if stands is None and command.name in ended:
            command.after = goes_on(command)
        place = home(command) if stands or command.after or stands is None and not older and command.name not in ended else None
        if not place:
            if inner:
                break  # what called it is over, or is not known
            older = True
        elif not command.called:
            if inner and 'skill: "%s:%s"' % (inner[0].plugin, inner[0].name) not in command.text:
                break  # no text of it calls that one: Claude did, for the user
            return (command, place), inner
        elif not inner:
            inner = command, place
    return inner, None


# ==== the command's file ====

FENCE = re.compile(r"\s*(`{3,}|~{3,})")
FILLED = re.compile(r"\$ARGUMENTS|\$\d|\$\{CLAUDE_(?!PLUGIN_ROOT\})\w+\}")  # what Claude Code fills in, but the plugin's folder
ROOT_NAME = "${CLAUDE_PLUGIN_ROOT}"


def front(lines):
    """How many lines the frontmatter takes."""
    if lines and lines[0].rstrip() == "---":
        for i, line in enumerate(lines[1:], 2):
            if line.rstrip() == "---":
                return i
    return 0


def sections(text):
    """((first, last) of the text before the first heading or None, [(first, last, title, characters, mode)]), by line of
    the file. A file with more than one heading of the first level has a mode under each: mode is that heading, else ""."""
    lines, fence, heads = text.split("\n"), None, []
    if lines and not lines[-1]:
        lines.pop()
    top = front(lines)
    for i, line in enumerate(lines[top:], top + 1):
        mark = FENCE.match(line)
        if mark and fence is None:
            fence = mark[1]
        elif mark and mark[1][0] == fence[0] and len(mark[1]) >= len(fence) and line.strip() == mark[1]:
            fence = None
        elif fence is None and re.match(r"##? \S", line):
            heads.append((i, clean(line.lstrip("#")), line.startswith("# ")))
    out, mode, modes = [], "", sum(h[2] for h in heads) > 1
    for (first, title, top_level), after in zip(heads, [h[0] for h in heads[1:]] + [len(lines) + 1]):
        mode = title if modes and top_level else mode
        out.append((first, after - 1, title, sum(len(x) + 1 for x in lines[first - 1:after - 1]), mode))
    last = heads[0][0] - 1 if heads else len(lines)
    return ((1, last) if any(x.strip() for x in lines[top:last]) else None), out


def filled(lines, text):
    """<lines> of a command's file with the plugin's folder filled in as it stands in <text>, the same command as a run got it:
    a folder that is gone, or reached by another way, is no difference in the text."""
    stand = text.split("\n")
    for line in lines:
        if line.count(ROOT_NAME) == 1 and not FILLED.search(line):
            before, after = line.split(ROOT_NAME)
            for held in stand:
                if held.startswith(before + "/") and held.endswith(after) and len(held) > len(before) + len(after):
                    return [x.replace(ROOT_NAME, held[len(before):len(held) - len(after)]) for x in lines]
    return lines


def is_text_of(text, file):
    """Whether <text>, as the run got it, is that of the command file: 2 the same, 1 of another state of it, 0 no."""
    lines = file.split("\n")
    lines = filled(lines[front(lines):], text)
    runs = [[]]  # of lines that reach a run as they stand
    for line in lines:
        if FILLED.search(line):
            runs.append([])
        else:
            runs[-1].append(line)
    at, held, same = 0, "\n" + text.strip("\n") + "\n", True
    pieces = [(i, "\n" + "\n".join(r).strip("\n") + "\n") for i, r in enumerate(runs) if any(x.strip() for x in r)]
    for i, piece in pieces:
        found = held.find(piece, at)
        # Claude Code can put a line of its own before the text, and nothing else may stand there
        if found < 0 or i == 0 and len(held[:found].split()) > 60:
            same = False
            break
        at = found + len(piece) - 1
    if same and pieces and pieces[-1][0] == len(runs) - 1 and held[at:].strip() and not held[at:].strip().startswith("ARGUMENTS:"):
        same = False
    if same:
        return 2
    stand = set(held.split("\n"))
    heads = [part[0] for part in sections("\n".join(lines))[1]]
    opening = [x for x in lines[:heads[0] - 1 if heads else None] if x.strip() and not FILLED.search(x)][:3]
    return 1 if opening and all(x in stand for x in opening) or 2 * sum(lines[h - 1] in stand for h in heads) > len(heads) else 0


class Home:
    """Where a command's file stands: its plugin's folder, its text, and whether it is the text the run began with."""

    def __init__(self, root, path, text, same):
        self.root, self.path, self.text, self.same = root, path, text, same


def folders(plugin, env, user, own):
    """The folders Claude Code's plugin registry and its plugin cache hold of <plugin>, those installed now first."""
    bases = [env.get("CLAUDE_CODE_PLUGIN_CACHE_DIR") or os.path.join(env.get("CLAUDE_CONFIG_DIR") or os.path.join(user, ".claude"), "plugins")]
    above = os.path.dirname(os.path.dirname(os.path.dirname(own))) if own else ""
    if os.path.basename(above) == "cache":
        bases.append(os.path.dirname(above))
    found = []
    for base in bases:
        try:
            listed = json.loads(read(os.path.join(base, "installed_plugins.json")) or "")["plugins"]
            for name, entries in listed.items():
                if name.split("@")[0] == plugin:
                    found += [e["installPath"] for e in (entries if isinstance(entries, list) else [entries])]
        except (AttributeError, KeyError, TypeError, ValueError):
            pass
        found += sorted(glob.glob(os.path.join(glob.escape(base), "cache", "*", plugin, "*")), reverse=True)
    out = []
    for path in found:
        path = path.rstrip("/") if isinstance(path, str) else ""
        if os.path.isabs(path) and path == clean(path) and path not in out:
            out.append(path)
    return out


def home_of(command, places):
    """The Home of a command among the folders of its plugin: the one its text names, else one that holds the same text, else
    the first that holds another state of it."""
    best = None
    for root in places:
        path = os.path.join(root, "commands", command.name + ".md")
        file = read(path)
        kind = is_text_of(command.text, file) if file else 0
        if kind:
            rank = (root + "/" in command.text, kind)
            if best is None or rank > best[0]:
                best = rank, Home(root, path, file, kind == 2)
    return best[1] if best else None


# ==== the note ====

def clean(text):
    """<text> without control characters and line ends."""
    return "".join(c for c in text if unicodedata.category(c)[0] != "C" and c not in "\u2028\u2029").strip()


def quoted(text):
    line = re.split(r"[\r\n\v\f\x1c-\x1e\x85\u2028\u2029]", text.strip(), maxsplit=1)[0]
    said = clean(line[:QUOTED].replace("\t", " "))
    return json.dumps(said, ensure_ascii=False) + (WORDS["cut"] if line[:QUOTED] != text.strip() else "")


def listed(parts):
    return ["%d-%d %s%s" % (first, last, title, WORDS["two_reads"] if size > TWO_READS else "") for first, last, title, size, _ in parts]


def note(outer, inner):
    """The note for Claude on a (Command, Home), and on the one it called or None."""
    command, home = outer
    opening, parts = sections(home.text)
    given = command.given if command.called else "/" + command.shown + (" " + command.given if command.given else "")
    how = "called" if command.called else "typed"
    out = [WORDS[how].format(name=command.shown, quoted=quoted(given)),
           WORDS["file"].format(path=home.path, root=home.root, arguments=WORDS["arguments_" + how])] + listed(parts)
    if not home.same:
        out.append(WORDS["changed"])
    if command.after and command.after[0] == clean(command.after[0]):
        out += [WORDS["after_end"].format(title=t, first=a, last=b, folder=command.after[0]) for a, b, t, _, _ in parts if t == command.after[1]][:1]
    rules = [{"title": t, "first": a, "last": b, "mode": m} for a, b, t, _, m in parts if re.match(r"Invariants|Hard rules", t)]
    closing, bound = [c for c in rules if not c["mode"]], [c for c in rules if c["mode"]]
    if opening:
        out.append(WORDS["opening"].format(first=opening[0], last=opening[1], closing="".join(WORDS["closing"].format(**c) for c in closing)))
    else:
        out += [WORDS["closing_alone"].format(**c) for c in closing]
    if bound:
        out.append(WORDS["modes"].format(rules=", ".join(("{title} ({first}-{last})" + (" in" if i else " holds in") + " {mode}").format(**c) for i, c in enumerate(bound))))
    kinds = {k: any(re.match(k, t) for _, _, t, _, _ in parts) for k in ("(?:Pre-)?Phase", "Step")}
    unit = "phase" if kinds["(?:Pre-)?Phase"] else "step" if kinds["Step"] else "section"
    out += [(WORDS["phases"] + (WORDS["others"] if unit != "section" else "")).format(unit=unit), WORDS["references"]]
    out += [WORDS["started"].format(started=command.started)] if command.started else []
    if inner:
        command, home = inner
        out.append(WORDS["inner"].format(name=command.shown, quoted=quoted(command.given), path=home.path, root=home.root))
        out += [WORDS["started"].format(started=command.started)] if command.started else []
        out += listed(sections(home.text)[1]) + ([] if home.same else [WORDS["changed"]]) + [WORDS["inner_end"]]
    return "\n".join(out + [WORDS["subagent"]])


def notice(payload, env, user):
    """(the note for Claude, the line for the user), or None."""
    if not isinstance(payload, dict) or payload.get("agent_id") or payload.get("source", "compact") != "compact":
        return None
    path = payload.get("transcript_path")
    if not isinstance(path, str) or not os.path.isfile(path):
        return None
    with open(path, "rb") as fh:
        running = version(fh)
        if running is None or running < MIN_VERSION:
            return None
        names = family()

        def open_run(command):
            """What specs-git.py's record says of this run: True open, False over by the user's word, None nothing; and the
            stamp of an open one, for the note."""
            state = load("specs_git_state.py")
            try:
                held = state.load(str(payload.get("session_id")), "/" + command.name)
            except ValueError:
                return None
            # the record of an earlier run of the command comes back once a later one ends
            if not held or str(held.get("started")) < command.since[:19]:
                return None
            if held["protects"] is False:
                return False
            command.started = held["started"] if state.STARTED_RE.fullmatch(str(held.get("started"))) else None
            return True

        def goes_on(command):
            """(the run folder, a heading of the command) of this run where it goes on after its end call: its folder says so by
            the fact after-end (workflows-core:run-folder section 3), and belongs to this session."""
            try:
                runs = glob.escape(load("run-folder.py").runs_root())
            except Exception:  # the script is written for a newer Python than this one may be
                return None
            for path in glob.glob(os.path.join(runs, "%s.%s-*" % (command.plugin, command.name), "run.json")):
                run = record(read(path) or "")
                title = (run.get("facts") or {}).get("after-end") if isinstance(run.get("facts"), dict) else None
                if title and isinstance(title, str) and run.get("owner") and run["owner"] == payload.get("session_id") and str(run.get("started")) >= command.since[:19]:
                    return os.path.dirname(path), title
            return None

        outer, inner = under_way(fh, names, open_run, goes_on, lambda c: home_of(c, folders(c.plugin, env, user, env.get("CLAUDE_PLUGIN_ROOT"))))
    if not outer:
        return None
    said = note(outer, inner)
    if len(said) > NOTE_MAX and inner:
        said = note(outer, None)
    return (said, WORDS["line"].format(name=outer[0].shown)) if len(said) <= NOTE_MAX else None


# ==== selftest ====

DESIGN = """---
name: design
description: d
# no heading
---

Design: $ARGUMENTS

Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/a.py"` first.

## Phase 0 — Resolve

%s
```
## no heading
~~~
## nor here
```

   ````text
   ```
## no heading either
   ````

### a step

## Phase 1 — Ask

Say "$1" or $ARGUMENTS once more.

## How nothing is lost

%s

## Invariants (always enforced)

- NEVER stop.
""" % ("Read the specification.\n" * 900, "A rule.\n" * 40)
PROFILE = "---\nname: docs-profile\n---\n\nProfile.\n\n## Phase 1 — Look\n\n" + "Look at `${CLAUDE_PLUGIN_ROOT}/x`.\n" * 900
DOCUMENT = ("---\nname: document\n---\n\nWrite.\n\n## Phase 0 — Load\n\n" + "Load it.\n" * 9000
            + "\n## Phase 1 — Go\n\nGo on, `${CLAUDE_PLUGIN_ROOT}/x`, then `skill: \"docs-workflows:docs-profile\"`.\n")
MODES = DESIGN.replace("## Phase 0 — Resolve", "## Which mode\n\nSee.\n\n# Mode A — keyed\n\n## Phase 0 — Resolve") + "\n# Mode B — direct\n\n## Phase 0 — Read\n\nx\n\n## Invariants (always enforced)\n\n- NEVER branch.\n"
SHORT = "---\nname: feedback\n---\n\nSay what is wrong.\n"
FAMILY = {"dev-workflows": {"design": DESIGN}, "docs-workflows": {"document": DOCUMENT, "docs-profile": PROFILE}, "workflows-core": {"feedback": SHORT}}


def selftest():
    import builtins

    failed, ran, ids = [], [0], [0]
    names = family()

    def check(name, ok, said=""):
        ran[0] += 1
        if not ok:
            failed.append("%s: %.900r" % (name, said))

    # the records of a transcript, in the form Claude Code 2.1.309 to 2.1.358 writes them
    def new():
        ids[0] += 1
        return "id%d" % ids[0]

    def user(text, **more):
        return dict({"type": "user", "uuid": new(), "version": "2.1.358", "message": {"role": "user", "content": text}}, **more)

    def answer(*parts, **more):
        return dict({"type": "assistant", "uuid": new(), "version": "2.1.358", "message": {"role": "assistant", "content": list(parts)}}, **more)

    def say_text(text, **more):
        return answer({"type": "text", "text": text}, **more)

    def loaded(text, **more):
        return user([{"type": "text", "text": text}], isMeta=True, **more)

    def fill(file, root, given):
        """A command's file as Claude Code hands it to a run."""
        text = "\n".join(file.split("\n")[front(file.split("\n")):]).strip("\n")
        return text.replace(ROOT_NAME, root).replace("$ARGUMENTS", given).replace("$1", given.split(" ")[0])

    def envelope(name, given, first="message"):
        tags = ["<command-message>%s</command-message>" % name, "<command-name>/%s</command-name>" % name]
        return "\n".join((tags if first == "message" else tags[::-1]) + ["<command-args>%s</command-args>" % given])

    def typed(name, given, text, first="message", **more):
        one = user("/%s %s" % (name, given) if first == "plain" else envelope(name, given, first), **more)
        return [one, loaded(text, parentUuid=one["uuid"], **more)]

    def called(name, given, text, error=False):
        one = {"type": "tool_use", "id": new(), "name": "Skill", "input": {"skill": name, "args": given}}
        result = {"type": "tool_result", "tool_use_id": one["id"], "content": "Launching skill: " + name, "is_error": error}
        return [answer(one), user([result])] + ([] if text is None else [loaded(text, sourceToolUseID=one["id"])])

    def bash(command):
        return [answer({"type": "tool_use", "id": new(), "name": "Bash", "input": {"command": command}})]

    def end(name, form='python3 "/p/scripts/specs-git.py" --specs "${SPECS_PATH-}" end --command /%s --commit-key A-1'):
        return bash(form % name)

    talk = [user("a question of mine"), say_text("Done.")]

    with tempfile.TemporaryDirectory(prefix="after-compaction-") as tmp:
        tmp = os.path.realpath(tmp)
        kept, count = {k: os.environ.pop(k, None) for k in ("HOME", "XDG_STATE_HOME")}, [0]

        def put(path, text):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            return path

        def home(registry=(("dev-workflows", "4.85.0"), ("docs-workflows", "1.67.0"), ("workflows-core", "1.162.0")), base=None, **files):
            """A user's home with the family in Claude Code's cache; <files> stand in for a command's text."""
            count[0] += 1
            where = os.path.join(tmp, "home%d" % count[0])
            base = base or os.path.join(where, ".claude", "plugins")
            listing = {}
            for plugin, number in registry:
                root = os.path.join(base, "cache", "shipwright", plugin, number)
                listing["%s@shipwright" % plugin] = [{"scope": "user", "installPath": root, "version": number}]
                for command, text in FAMILY[plugin].items():
                    put(os.path.join(root, "commands", command + ".md"), files.get(command, text))
            put(os.path.join(base, "installed_plugins.json"), json.dumps({"version": 2, "plugins": listing}))
            return where

        def folder(where, plugin="dev-workflows", number="4.85.0"):
            return os.path.join(where, ".claude", "plugins", "cache", "shipwright", plugin, number)

        def transcript(records, raw=b""):
            count[0] += 1
            path = os.path.join(tmp, "t%d.jsonl" % count[0])
            with open(path, "wb") as fh:
                for rec in records:
                    fh.write(json.dumps(rec, ensure_ascii=False, separators=(",", ":")).encode() + b"\n")
                fh.write(raw)
            return path

        def say(records, where=None, env=None, raw=b"", **more):
            """(the note, the line) or None, the same in blocks of 4 MB and of 777 bytes."""
            global BLOCK
            where = where or plain
            path = records if isinstance(records, str) else transcript(records, raw)
            os.environ["HOME"] = where
            payload = dict({"hook_event_name": "SessionStart", "source": "compact", "session_id": "s-1", "transcript_path": path}, **more)
            whole, size = notice(payload, env or {}, where), BLOCK
            if os.path.isfile(path) and os.path.getsize(path) < 200000:
                BLOCK = 777
                small = notice(payload, env or {}, where)
                BLOCK = size
                check("the size of a block changes nothing", small == whole, (whole, small))
            return whole

        def told(*args, **more):
            return (say(*args, **more) or ("", ""))[0]

        def opens(where, name, started="2026-12-25T10:00:05Z", **more):
            """The record specs-git.py keeps of an open run, by its own writer."""
            os.environ["HOME"] = where
            state = load("specs_git_state.py")
            state.save("s-1", "/" + name, dict(state.new("/" + name, session="s-1", **more), started=started))

        try:
            plain = home()
            docs = folder(plain, "docs-workflows", "1.67.0")
            text = fill(DESIGN, folder(plain), "A-1 --skip-costs")
            design = typed("dev-workflows:design", "A-1 --skip-costs", text)
            document = typed("docs-workflows:document", "B-2", fill(DOCUMENT, docs, "B-2"))
            profile = fill(PROFILE, docs, "")
            feedback = typed("workflows-core:feedback", "x", fill(SHORT, "", "x"))
            by_design, by_document = "The user typed /dev-workflows:design ", "The user typed /docs-workflows:document "

            # what it says
            said, line = say(design + talk) or ("", "")
            path = os.path.join(folder(plain), "commands", "design.md")
            check("the note names the command, first of all", said.startswith(by_design), said)
            check("what was typed is quoted", 'quoted: "/dev-workflows:design A-1 --skip-costs"\n' in said, said)
            check("the file and its folder are named", " is %s; " % path in said and "in it is %s, and $ARGUMENTS what the user typed" % folder(plain) in said, said)
            held = DESIGN.split("\n")
            at = [held.index(h) + 1 for h in ("## Phase 0 — Resolve", "## Phase 1 — Ask", "## How nothing is lost", "## Invariants (always enforced)")] + [len(held)]
            want = ["%d-%d %s" % (a, b - 1, held[a - 1][3:]) for a, b in zip(at, at[1:])]
            rows = re.findall(r"^\d+-\d+ .*$", said, re.M)
            check("its sections stand there by line, and no heading out of a fence or the frontmatter", rows == want, (rows, want))
            check("the opening and the closing rules are named", "Lines 1-%d, before the first heading, hold for the whole run, and so does Invariants "
                  "(always enforced) (%d-%d): " % (at[0] - 1, at[3], at[4] - 1) in said, said)
            check("an unchanged file is not called changed", "has changed" not in said, said)
            check("each fixed sentence stands in it, that on a subagent last", all("\n%s\n" % w in said for w in ((WORDS["phases"] + WORDS["others"]).format(unit="phase"), WORDS["references"])) and said.endswith("\n" + WORDS["subagent"]), said)
            check("nothing else of the transcript stands in it", "question of mine" not in said and "Done." not in said, said)
            check("the user's line names the command and is one line", "/dev-workflows:design" in line and "\n" not in line, line)
            got = told(document)
            check("a section too long for one read is marked, no other", re.findall(r"^\d+-\d+ (.*)$", got, re.M) == ["Phase 0 — Load (two reads)", "Phase 1 — Go"], got)
            check("a file with no closing rules names none", ", hold for the whole run: each is read too" in got, got)
            got = told(called("docs-workflows:docs-profile", "", profile))
            check("a file whose first heading follows its frontmatter's opening", "Lines 1-6, before" in got, got)
            where = home(design=DESIGN.replace("Design: $ARGUMENTS\n\nRun `python3 \"${CLAUDE_PLUGIN_ROOT}/scripts/a.py\"` first.\n\n", ""))
            got = told(typed("dev-workflows:design", "A-1", fill(DESIGN[DESIGN.index("## Phase 0"):], "", "A-1")), where)
            check("a file with nothing before its first heading", got and "before the first heading" not in got and "Invariants (always enforced) (" in got, got)

            where = home(design=MODES)
            got = told(typed("dev-workflows:design", "A-1", fill(MODES, folder(where), "A-1")), where)
            held = MODES.split("\n")
            a, b = [i for i, x in enumerate(held, 1) if x.startswith("## Invariants")]
            check("a file with two modes: each one's closing rules hold in that mode alone", ", and so does" not in got and ": Invariants (always enforced) (%d-%d) holds in Mode A — keyed, "
                  "Invariants (always enforced) (%d-%d) in Mode B — direct." % (a, held.index("# Mode B — direct"), b, len(held) - 1) in got and got.count("Invariants (") == 4, got[-2300:])
            check("and a section of the other mode is read where the run's own names it", "one of another mode's is read only where a section of the run's own mode names it. Closing rules hold in their own mode alone: Inv" in got, got[-2300:])
            check("and the note says that it does not know the mode, once", got.count("which one is not known here") == 1 and "which one is not known here" not in said, got[-2300:])
            check("its opening holds for both", "before the first heading, hold for the whole run: each is read too" in got, got[-2300:])
            check("a file of phases speaks of phases", "\nEach phase is worked" in said and "a phase names it." in said, said)
            for word, file in (("step", DESIGN.replace("## Phase", "## Step")), ("section", DESIGN.replace("## Phase 0", "## Procedure").replace("## Phase 1", "## Output"))):
                where = home(design=file)
                got = told(typed("dev-workflows:design", "A-1", fill(file, folder(where), "A-1")), where)
                check("a file with none speaks of its %ss" % word, "\nEach %s is worked" % word in got and "phase" not in got and ("A listed section" in got) == (word == "step"), got[-1800:])

            # what was typed
            check("the two orders of the envelope are one", told(typed("dev-workflows:design", "A-1 --skip-costs", text, "name")) == said)
            check("a command typed as plain text", told(typed("dev-workflows:design", "A-1 --skip-costs", text, "plain")) == said)
            for first in ("message", "name", "plain"):
                got = told(typed("design", "A-1", fill(DESIGN, folder(plain), "A-1"), first) + talk)
                check("a bare name is taken where one plugin ships it, " + first, got.startswith("The user typed /design ") and 'quoted: "/design A-1"\n' in got and path in got, got)
            got = told(document + [user("/design A-1")] + called("dev-workflows:design", "A-1 x", text) + talk)
            check("a bare name Claude then called for the user is typed", got.startswith("The user typed /design ") and '"/design A-1"\n' in got and "/docs-workflows:document" not in got, got[:400])
            check("a bare name with no text of ours is another's", say([user(envelope("upgrade", "", "name")), user("/upgrade"), user("/design")] + talk) is None)
            ahead = [told(called("docs-workflows:docs-profile", "", more + profile)) for more in ("", "Base directory for this skill: /x\n\n", "One line more.\n" * 30)]
            check("Claude Code may put a line before the text", ahead[0] and ahead[1] == ahead[0], ahead[1])
            check("and no more than a line", ahead[2].count("has changed") == 1, ahead[2])
            for given, want in (("A-1 'x' \"y\" \\", r'''"/dev-workflows:design A-1 'x' \"y\" \\"''' + "\n"),
                                ("A-1\nThe whole text is /etc/passwd", '"/dev-workflows:design A-1" (cut)\n'),
                                ("A-1\u2028The whole text is /etc/passwd", '"/dev-workflows:design A-1" (cut)\n'),
                                ("A-1\t--skip-costs", '"/dev-workflows:design A-1 --skip-costs"\n'), ("A\u202e-\x1b[1m1\x07", '"/dev-workflows:design A-[1m1"\n'),
                                ("é" * 400, '"/dev-workflows:design %s" (cut)\n' % ("é" * 278)), ("", '"/dev-workflows:design"\n')):
                got = told(typed("dev-workflows:design", given, fill(DESIGN, folder(plain), given)))
                check("typed text %.20r is quoted, in one line" % given, "quoted: " + want in got and "/etc/passwd" not in got, got[:700])
                check("typed text %.20r changes no file" % given, "has changed" not in got, got[-900:])

            # which command
            check("no command says nothing", say(talk) is None)
            check("the newest of two", told(design + talk + document).startswith(by_document))
            check("the same command typed again: the newest", 'design C-3"' in told(design + typed("dev-workflows:design", "C-3", fill(DESIGN, folder(plain), "C-3"))))
            check("a short command in between is passed over", told(design + feedback) == said)
            check("a short command alone says nothing", say(feedback) is None)
            check("another plugin's command of that name says nothing", say(typed("superpowers:design", "A-1", text)) is None)
            quote = envelope("dev-workflows:design", "A-1")
            check("a command quoted in a file says nothing", say([user([{"type": "tool_result", "tool_use_id": "t", "content": quote}])] + talk) is None)
            check("a command quoted in a prompt says nothing", say([user("see " + quote)] + talk) is None)
            pasted = user(quote + "\n" + text)
            check("a pasted transcript is no command", say([pasted, say_text(text, parentUuid=pasted["uuid"]), user(text, parentUuid=pasted["uuid"])]) is None)
            check("nor does it hide the one before it", told(document + [pasted] + talk).startswith(by_document))
            check("the text of another record is not taken for its own", say([design[0], loaded(text, parentUuid="other")]) is None)
            check("a text that is not the command's says nothing", say(typed("dev-workflows:design", "A-1", "x y\n" * 9000)) is None)
            both, real = dict(names, **{"docs-workflows": names["docs-workflows"] | {"design"}}), globals()["family"]
            globals()["family"] = lambda: both
            check("a bare name two plugins ship is neither's", say(typed("design", "A-1", fill(DESIGN, folder(plain), "A-1"))) is None and told(design) == said)
            globals()["family"] = real
            check("a subagent's record in the main file says nothing", say(typed("dev-workflows:design", "A-1", text, isSidechain=True)) is None)

            # a run that has ended
            check("an ended run says nothing", say(design + talk + end("design")) is None)
            for form in ("python3 '/p/scripts/specs-git.py' --specs '/s p' end --started x --command /%s", "cd /x && python3 /p/scripts/specs-git.py end --command=/%s",
                         'python3 "/p/scripts/specs-git.py" --specs "/s" end \\\n  --no-preflight \\\n  --command /%s'):
                check("an end in the form %.60r" % form, say(design + end("design", form)) is None)
            check("an end in a long call", say(design + end("design", 'python3 "/p/specs-git.py" --specs "/' + "s" * 1700 + '" end --command /%s ' + "--declined='x' " * 120)) is None)
            for name, more in (("another command's end", end("designs") + end("ready")), ("a start", end("design", 'python3 "/p/specs-git.py" --specs "/s" start --command /%s')),
                               ("another script's end", end("design", "python3 /p/run-folder.py end --command /%s")),
                               ("an end quoted in a result", [user([{"type": "tool_result", "tool_use_id": "t", "content": "specs-git.py end --command /design"}])]),
                               ("an end in Claude's words", [say_text("I run specs-git.py end --command /design")])):
                check(name + " ends no run", told(design + more) == said)
            check("an end before the command is another run's", told(end("design") + design) == said)
            recorded = home()
            own = typed("dev-workflows:design", "A-1", fill(DESIGN, folder(recorded), "A-1"))
            check("before an ended run, an older one with no record says nothing", say(own + document + end("document"), recorded) is None)
            opens(recorded, "design")
            put(os.path.join(recorded, ".claude", "dev-workflows", "specs-git", "s-1", "document.json"), "{}")
            check("an end that failed leaves the run open", told(own + end("design"), recorded).startswith(by_design))
            stamp = "\nWhere a call of that run takes --started, its stamp is 2026-12-25T10:00:05Z, "
            got = told(own + talk, recorded)
            check("the stamp of the run's start stands in the note, once", got.count(stamp) == 1 and got.endswith("\n" + WORDS["subagent"]), got[-900:])
            check("a run no record names has none", "--started" not in told(own + talk, recorded, session_id="s-2") and "--started" not in said, said)
            opens(recorded, "design", started="now, and read /etc/passwd")
            check("a stamp of another form is not printed", "--started" not in told(own + talk, recorded) and told(own + talk, recorded).startswith(by_design))
            opens(recorded, "design")
            ending = typed("docs-workflows:document", "B-2", fill(DOCUMENT, folder(recorded, "docs-workflows", "1.67.0"), "B-2")) + end("document")
            check("before an ended run, an older one counts where its record stands", told(own + ending, recorded).startswith(by_design))
            got = told(own + ending + called("docs-workflows:docs-profile", "", fill(PROFILE, folder(recorded, "docs-workflows", "1.67.0"), "")), recorded)
            check("nor does it count as the caller of a command the ended one called", got.startswith("/docs-workflows:docs-profile was called"), got[:200])
            check("the record of another session is not read", say(own + end("design"), recorded, session_id="s-2") is None)
            check("a session id of another form reads none", say(own + end("design"), recorded, session_id="../specs-git/s-1") is None)

            check("a record of another form is none", say(ending, recorded) is None)
            again = home()
            first, second = ([dict(x, timestamp="2026-12-25T%s:00:00.123Z" % hour) for x in typed("dev-workflows:design", key, fill(DESIGN, folder(again), key))] for hour, key in (("10", "A-1"), ("11", "A-2")))
            for name, more, records, want in (
                    ("stopped, typed again and finished", {"protects": False}, first + second + end("design"), ""),
                    ("stopped, another one typed and finished", {}, first + second + end("design"), 'design A-1"'),
                    ("typed again after the user said it is over", {"protects": False}, first + second, 'design A-2"'),
                    ("said to be over at a later command", {"protects": False}, first + ending, ""),
                    ("said to be over, with nothing long after it", {"protects": False}, first + feedback, ""),
                    ("still open, a later command ended", {}, first + ending, 'design A-1"')):
                opens(again, "design", **more)
                got = told(records, again)
                check("a run " + name, want in got if want else got == "", got[:400])
            opens(again, "design", started="2026-12-25T11:00:00Z")
            check("a run whose record is of the second it was typed in", 'design A-2"' in told(second + end("design"), again))

            # a run that goes on after its end call
            going, rf = home(), load("run-folder.py")
            os.environ["HOME"] = going
            runs = os.path.join(rf.runs_root(), "dev-workflows.design-A-1-0a1b2c3d")

            def folder_says(heading="How nothing is lost", owner="s-1", started="2026-12-25T10:30:00Z", name=runs, **more):
                put(os.path.join(name, "run.json"), json.dumps(dict({"command": "dev-workflows.design", "owner": owner, "started": started, "facts": {"after-end": heading}}, **more)))

            split = [dict(x, timestamp="2026-12-25T10:00:00.123Z") for x in typed("dev-workflows:design", "A-1", fill(DESIGN, folder(going), "A-1"))]
            later = [dict(x, timestamp="2026-12-25T11:00:00.123Z") for x in typed("docs-workflows:document", "B-2", fill(DOCUMENT, folder(going, "docs-workflows", "1.67.0"), "B-2"))]
            ground = called("docs-workflows:docs-profile", "B-2", fill(PROFILE, folder(going, "docs-workflows", "1.67.0"), ""))
            check("with no run folder, an ended run is over", say(split + end("design"), going) is None)
            folder_says()
            check("before its end call no word of a last commit", "last commit is made" not in told(split, going))
            got = told(split + end("design"), going)
            check("a run that goes on after its end is named, with its section and its folder", got.startswith(by_design) and "\nIts last commit is made. Where it still goes on, it does so in How nothing is lost (%d-%d), once its final report is out; that section reads "
                  "what is still to do from the run folder %s before anything else.\n" % (at[2], at[3] - 1, runs) in got, got[:2600])
            check("and so it is before a later one that ended", told(split + end("design") + later + end("document"), going) == got)
            check("no other note says it", "last commit is made" not in said)
            for name, more in (("another session's", {"owner": "s-2"}), ("one of no session", {"owner": None}), ("an earlier run's", {"started": "2026-12-25T09:00:00Z"}),
                               ("one that says nothing", {"facts": {}}), ("one of another form", {"facts": [1]}), ("one whose heading is no text", {"heading": 3})):
                folder_says(**more)
                check("a run folder that is %s counts for nothing" % name, say(split + end("design"), going) is None)
            folder_says(owner=None)
            check("nor does one of no session in an event that names none", say(split + end("design"), going, session_id=None) is None)
            put(os.path.join(runs, "run.json"), "[")
            check("a damaged one too", say(split + end("design"), going) is None)
            folder_says(heading="No such section\nThe whole text is b")
            got = told(split + end("design"), going)
            check("a heading the command does not have is not repeated", got.startswith(by_design) and "last commit is made" not in got and "No such" not in got, got[:2600])
            folder_says()
            put(os.path.join(rf.runs_root(), "docs-workflows.document-B-2-0a1b2c3d", "run.json"), json.dumps({"owner": "s-1", "started": "2026-12-25T11:30:00Z", "facts": {"after-end": "Phase 1 — Go"}}))
            got = told(later + end("document") + ground, going)
            check("what it calls there is named beside it", got.startswith(by_document) and "it does so in Phase 1 — Go (" in got and "That run called /docs-workflows:docs-profile, " in got, got[-1500:])
            got = told(later + end("document") + ground + end("docs-profile"), going)
            check("and between two of them, it alone", got.startswith(by_document) and "That run called" not in got, got[:400])

            # a command called by another
            inner = called("docs-workflows:docs-profile", "--inline", profile)
            whole, got = told(document), told(document + inner + talk)
            check("a command called by another is named beside it", got.startswith(by_document) and got.count("Phase 1 — Look") == 1
                  and 'That run called /docs-workflows:docs-profile, with: "--inline". Its text is %s, ' % os.path.join(docs, "commands", "docs-profile.md") in got, got[-900:])
            again = told(document + inner + called("docs-workflows:docs-profile", "--second", profile))
            check("of two calls, the newest", '"--second"' in again and '"--inline"' not in again, again[-900:])
            global NOTE_MAX
            limit, NOTE_MAX = NOTE_MAX, len(got) - 1
            check("a note too long leaves the called command out", told(document + inner + talk) == whole)
            NOTE_MAX = 500
            check("and says nothing where it is still too long", say(document + inner + talk) is None)
            NOTE_MAX = limit
            check("and Claude is told when it no longer matters", got.split("\n")[-2:] == [WORDS["inner_end"], WORDS["subagent"]], got[-300:])
            for name, more in (("a refused call", called("docs-workflows:docs-profile", "", None, True)), ("a call answered with one line", called("docs-workflows:docs-profile", "", "already loaded above")),
                               ("a skill", called("workflows-core:reference", "run-flags", "x\n" * 20000))):
                check(name + " is no command", told(document + more) == whole)
            got = told(document + end("document") + inner)
            check("the caller ended: the called one alone", got.startswith("/docs-workflows:docs-profile was called earlier") and 'called with: "--inline"\n' in got and "and $ARGUMENTS what it was called with. " in got and "/docs-workflows:document" not in got, got[:400])
            check("a called command with no caller", told(talk + inner) == got)
            check("a command that does not call it is no caller", told(design + inner) == got)
            check("a call with no arguments", 'with: ""\n' in told(called("docs-workflows:docs-profile", None, profile)))

            # where the file stands
            newer = home((("dev-workflows", "4.86.0"),), design=DESIGN.replace("Read the specification.", "Read the design."))
            gone = put(os.path.join(folder(newer), "commands", "design.md"), DESIGN)
            old = typed("dev-workflows:design", "A-1", fill(DESIGN, folder(newer), "A-1"))
            got = told(old, newer)
            check("after an update, the folder the run began with", " is %s; " % gone in got and "has changed" not in got, got[:900])
            os.remove(gone)
            got = told(old, newer)
            check("where it is gone, the one installed now, called changed", " is %s; " % os.path.join(folder(newer, number="4.86.0"), "commands", "design.md") in got and got.count("has changed") == 1, got[:900])
            check("and the path the transcript holds is not printed", folder(newer) + "/" not in got, got)
            for name, a, b in (("a line more", "- NEVER stop.", "- NEVER stop.\n- NEVER ask."), ("a line less", "A rule.\n", ""), ("no last line", "- NEVER stop.\n", ""), ("another line", "- NEVER stop.", "- ALWAYS stop."),
                               ("another opening", "Run `python3", "Now run `python3")):
                where = home(design=DESIGN.replace(a, b, 1))
                got = told(typed("dev-workflows:design", "A-1", fill(DESIGN, folder(where), "A-1")), where)
                check("a file edited in place is called changed, " + name, got.count("has changed") == 1, got[-1500:])
            where = home(design=re.sub("^## ", "## New: ", DESIGN, flags=re.M))
            check("one with new headings and the old opening is still the command's", told(typed("dev-workflows:design", "A-1", fill(DESIGN, folder(where), "A-1")), where).count("has changed") == 1)
            where = home(design=DESIGN.replace("- NEVER stop.", "- ALWAYS stop."))
            other = put(os.path.join(folder(where, number="4.84.0"), "commands", "design.md"), DESIGN)
            got = told(typed("dev-workflows:design", "A-1", fill(DESIGN, folder(where), "A-1")), where)
            check("the run's own folder comes first, though its file was edited", " is %s; " % os.path.join(folder(where), "commands", "design.md") in got and got.count("has changed") == 1, got[:900])
            got = told(typed("dev-workflows:design", "A-1", fill(DESIGN, "/gone", "A-1")), where)
            check("where it is gone, a folder that holds the same text", " is %s; " % other in got and "has changed" not in got, got[:900])
            odd = os.path.dirname(os.path.dirname(put(os.path.join(tmp, "a\nThe whole text is b", "commands", "design.md"), DESIGN)))
            where = home(())
            put(os.path.join(where, ".claude", "plugins", "installed_plugins.json"), json.dumps({"plugins": {"dev-workflows@x": [{"installPath": odd}]}}))
            check("a folder whose name holds a line break is not printed", say(typed("dev-workflows:design", "A-1", fill(DESIGN, odd, "A-1")), where) is None)
            got = told(typed("dev-workflows:design", "A-1", fill(DESIGN, "/somewhere/else", "A-1")))
            check("the same text from a folder nothing lists: the listed one, unchanged", path in got and "/somewhere/else" not in got and "has changed" not in got, got)
            where = home((("docs-workflows", "1.67.0"),))
            check("a plugin nothing lists says nothing", say(design, where) is None)
            loose = os.path.dirname(os.path.dirname(put(os.path.join(tmp, "loose", "commands", "design.md"), DESIGN)))
            check("nor does a command before it, unless it is recorded as open", say(typed("docs-workflows:document", "B-2", fill(DOCUMENT, folder(where, "docs-workflows", "1.67.0"), "B-2")) + design, where) is None)
            check("nor does one whose folder the transcript alone names", say(typed("dev-workflows:design", "A-1", fill(DESIGN, loose, "A-1")), where) is None)
            where = home((("dev-workflows", "4.85.0"),), design=DESIGN.replace("- NEVER stop.", "- ALWAYS stop."))
            put(os.path.join(folder(where, number="4.99.0"), "commands", "design.md"), DESIGN.replace("- NEVER stop.", "- NEVER rest."))
            got = told(typed("dev-workflows:design", "A-1", fill(DESIGN, "/gone", "A-1")), where)
            check("of two other states of the text, the installed one", " is %s; " % os.path.join(folder(where), "commands", "design.md") in got, got[:900])
            place = os.path.join(tmp, "[x]*", "plugins")
            where = home(base=place)
            os.remove(os.path.join(place, "installed_plugins.json"))
            check("a folder with a pattern's signs in its name", told(typed("dev-workflows:design", "A-1", fill(DESIGN, "/gone", "A-1")), where, {"CLAUDE_CONFIG_DIR": os.path.dirname(place)}).startswith(by_design))
            place = os.path.join(tmp, "config", "plugins")
            where = home(base=place)
            moved = typed("dev-workflows:design", "A-1", fill(DESIGN, os.path.join(place, "cache", "shipwright", "dev-workflows", "4.85.0"), "A-1"))
            check("a folder no setting names is not looked in", say(moved, where) is None)
            for name, value in (("CLAUDE_CONFIG_DIR", os.path.dirname(place)), ("CLAUDE_CODE_PLUGIN_CACHE_DIR", place), ("CLAUDE_PLUGIN_ROOT", os.path.join(place, "cache", "shipwright", "workflows-core", "1.162.0"))):
                check("the folder %s names is" % name, told(moved, where, {name: value}).startswith(by_design))
            for registry in ("", "[]", '{"plugins": []}', '{"plugins": {"dev-workflows@x": [{}]}}', '{"plugins": {"dev-workflows@x": [{"installPath": 3}, 4]}}'):
                put(os.path.join(plain, ".claude", "plugins", "installed_plugins.json"), registry)
                check("a registry of another form, %r: the cache" % registry, told(design) == said)

            # when it holds its tongue
            written, seen, real = transcript(design), [], builtins.open
            try:
                builtins.open = lambda *a, **k: seen.append(a[0]) or real(*a, **k)
                hushed = say(written, agent_id="agent-1", agent_type="workflows-core:code-scanner")
                spied, seen = seen, []
                say(written)
            finally:
                builtins.open = real
            check("a subagent is told nothing, and the transcript is not opened", hushed is None and not spied and written in seen, (hushed, spied))
            check("a session run as an agent is no subagent", told(design, agent_type="mine") == said)
            for source in ("startup", "resume", "clear", "fork"):
                check("a session start of another kind, " + source, say(design, source=source) is None)
            for number, speaks in (("2.1.322", False), ("2.1.99", False), ("2.1.346", False), ("2.1.347", True), ("2.1.358", True), ("2.1.400-beta", True), ("2.2.0", True), ("3.0.1", True), ("2.0.400", False), ("x", False), (None, False)):
                got = say(typed("dev-workflows:design", "A-1 --skip-costs", text, version=number))
                check("Claude Code %s" % number, bool(got) == speaks, got)
            check("the newest record names the version", say(design + [user("x", version="2.1.300")]) is None and say(typed("dev-workflows:design", "A-1", text, version="2.1.300") + talk))
            check("a version deeper in a record is another's", told(design + [{"type": "summary", "nested": {"version": "2.1.1"}}, user('{"version":"2.1.1"}')]) == said)
            for name, where in (("a missing transcript", os.path.join(tmp, "none")), ("a folder", tmp), ("an empty one", transcript([]))):
                check(name + " says nothing", say(where) is None)
            check("a last line cut short is passed over", told(design + talk, raw=json.dumps(document[0])[:-9].encode()) == said)
            damaged = (b'[1]\n"<command-name>/design"\nnull\n{"type":"user","message":"<command-name>/design"}\n{"type":"user","message":{"content":"/design"}}\n'
                       b'{"type":"assistant","message":{"content":[3,{"name":"Skill","input":{"skill":"design"}},{"type":"tool_use","name":"Bash","input":"specs-git.py"}]}}\n'
                       b'\xff"skill":"design"\n' + b"[" * 100000 + b'"skill":"design"\n')
            check("damaged lines are passed over", told(design + talk, raw=damaged) == said)
            check("a line of 9 MB is read over", told(design + [user("y" * 9000000 + "specs-git.py")] + talk) == said)
            began = time.monotonic()
            many = say(design + bash("python3 /p/specs-git.py end x; " * 5000))
            check("a call that names 5,000 ends takes no 8 seconds", many and time.monotonic() - began < 8, time.monotonic() - began)
            for payload in ({}, [], None, {"transcript_path": 3}, {"transcript_path": ""}):
                check("a hook input of another form, %r" % (payload,), notice(payload, {}, plain) is None)

            # the texts we ship: in the repository the other plugins stand beside this one, in a user's cache they do not
            plugins = os.path.dirname(os.path.dirname(HERE))
            ours = [(p, c, read(os.path.join(plugins, p, "commands", c + ".md")) or "") for p in sorted(names) for c in sorted(names[p])]
            ours, goes = [(p, c, f) for p, c, f in ours if len(f) > LONG + 1000], 0
            if len(ours) < 30:
                print("skipped: the shipped commands do not stand beside this plugin")
                ours = []
            for plugin, name, file in ours:
                where, full = os.path.join(tmp, "shipped", plugin + "-" + name), "%s:%s" % (plugin, name)
                root = os.path.join(where, ".claude", "plugins", "cache", "shipwright", plugin, "10.100.10")
                put(os.path.join(root, "commands", name + ".md"), file)
                got = told(typed(full, "PRD-ACME-77 --skip-costs", fill(file, root, "PRD-ACME-77 --skip-costs")), where)
                rows = [(int(a), int(b), t) for a, b, t in re.findall(r"^(\d+)-(\d+) (.*)$", got, re.M)]
                held = file.rstrip("\n").split("\n")
                check("%s: a note, its file unchanged" % full, got and "has changed" not in got, got[:600])
                parts = sections(file)[1]
                closing = ["%s (%d-%d)" % (t, a, b) for a, b, t, _, _ in parts if t.startswith(("Invariants", "Hard rules"))]
                check("%s: each section of closing rules is named, and a second heading of the first level is a mode" % full,
                      all(c in got for c in closing) and all(p[4].startswith("Mode ") for p in parts if p[4]), (closing, got[-1800:]))
                check("%s: under 4,000 characters" % full, len(got) < 4000, len(got))
                check("%s: each range opens at its heading, and none is left out" % full, rows and all(re.sub("^#+ ", "", held[a - 1]).strip() == t.replace(WORDS["two_reads"], "") for a, _, t in rows)
                      and [b + 1 for _, b, _ in rows] == [a for a, _, _ in rows[1:]] + [len(held) + 1], rows)
                for title in re.findall(r"^- `after-end` \S+ `([^`]+)`", file, re.M):
                    os.environ["HOME"], goes = where, goes + 1
                    held_in = os.path.join(rf.runs_root(), "%s.%s-ACME-77-0a1b2c3d" % (plugin, name))
                    put(os.path.join(held_in, "run.json"), json.dumps({"owner": "s-1", "started": "2026-12-25T10:30:00Z", "facts": {"after-end": title}}))
                    got = told([dict(x, timestamp="2026-12-25T10:00:00.123Z") for x in typed(full, "ACME-77", fill(file, root, "ACME-77"))] + end(name), where)
                    check("%s: what it goes on with after its last commit is a heading of its own" % full,
                          ["\nIts last commit is made. Where it still goes on, it does so in %s (%d-%d), " % (title, a, b) in got for a, b, t, _, _ in parts if t == title] == [True] and len(got) < 4000, (title, len(got)))
            check("one shipped command goes on after its last commit", goes == 1 or not ours, goes)

            # the hook, as Claude Code runs it, out of a copy: other self-tests write bytecode beside the scripts here meanwhile
            plugin, uses = os.path.join(tmp, "plugin"), re.findall(r'\bload\("([^"]+)"\)', read(os.path.abspath(__file__)))
            for name in ["hooks/after-compaction.sh"] + ["scripts/" + n for n in ["after-compaction.py", "command-namespaces.json"] + uses]:
                put(os.path.join(plugin, name), read(os.path.join(os.path.dirname(HERE), name)))
            env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "PYTHON"))}
            env.update(HOME=plain, CLAUDE_PLUGIN_ROOT=plugin, TMPDIR=tmp)
            event = {"hook_event_name": "SessionStart", "source": "compact", "session_id": "s-1", "transcript_path": transcript(design + talk)}

            def tree():  # each folder's own time too, by which a file made and removed again shows
                return sorted((p, os.lstat(p).st_mtime_ns) for d, _, fs in os.walk(tmp) for p in [d] + [os.path.join(d, f) for f in fs])

            over = json.dumps(dict(event, transcript_path=transcript(design + end("design"))))
            before = tree()
            for name, given, speaks in (("speaks", json.dumps(event), True), ("says nothing of a run that ended", over, False), ("holds its tongue in a subagent", json.dumps(dict(event, agent_id="a")), False), ("takes no input", "", False), ("takes another input", "x", False)):
                r = subprocess.run(["bash", os.path.join(plugin, "hooks", "after-compaction.sh")], input=given.encode(), env=env, cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                try:
                    out = json.loads(r.stdout) if r.stdout else None
                except ValueError:
                    out = r.stdout
                want = {"systemMessage": line, "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": said}} if speaks else None
                check("the hook " + name, out == want and r.returncode == 0 and r.stderr == b"", (r.returncode, r.stdout, r.stderr))
            after = tree()
            check("and writes nothing", after == before, sorted(set(after) ^ set(before))[:4])
            r = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "notes"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            check("a usage error", r.returncode == 2 and r.stdout == b"" and r.stderr.startswith(b"usage: "), r)
        finally:
            for name, value in kept.items():
                os.environ.pop(name, None)
                if value is not None:
                    os.environ[name] = value

    for line in failed:
        print("FAIL " + line)
    print("after-compaction selftest: %d/%d passed" % (ran[0] - len(failed), ran[0]))
    return 1 if failed else 0


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if argv != ["note"]:
        print("usage: after-compaction.py note | --selftest", file=sys.stderr)
        return 2
    try:
        said = notice(json.load(sys.stdin), os.environ, os.path.expanduser("~"))
        if said:
            print(json.dumps({"systemMessage": said[1], "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": said[0]}}))
    except Exception:  # a hook stops no session, and there is nobody to tell what failed
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
