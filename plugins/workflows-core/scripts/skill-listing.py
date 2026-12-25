#!/usr/bin/env python3
"""skill-listing.py — tells the user once a day that Claude Code left skill descriptions out of the list Claude chooses from.

  skill-listing.py notice      a Stop hook's JSON on stdin; prints one JSON object with a systemMessage, or nothing
  skill-listing.py --selftest

Claude Code shows the model one list of every installed skill, inside a limit of characters. Past the limit Claude picks
skills by names, not by what they do, and nothing on screen says so: the one line about it goes to the debug log. The
transcript holds the list as the model got it, in an attachment of type skill_listing, and shows it left out in two ways
(measured on Claude Code 2.1.358):

- a little over the limit, descriptions are cut, each ending in "…", and the list says "This list is shortened to save room";
- far over it, every plugin's description is gone, the names alone are left, and the list says nothing.

So a "…" counts only beside that sentence, since a description may end in one by itself. A bare name counts only where a
plugin's skill (<plugin>:<name>) stands bare too: a skill's own user can list it by name (skillOverrides), but that setting
does not reach a plugin's.

It reads the first full list of the transcript, in its first lines, and only one written today: a session resumed on
another day still holds the list of its first day, which a limit raised since does not change. It says the same numbers
once a day, over all sessions: ~/.claude/dev-workflows/skill-listing-told holds today's. Where that file cannot be
written it says nothing, since it would say it after every turn. A run with no person before it (claude -p, the SDK) is
passed over. No name or description of a skill is printed.

The advice names what sets the limit here: SLASH_COMMAND_TOOL_CHAR_BUDGET where it holds a positive whole number, as it
overrides the setting, and skillListingBudgetFraction in the user's settings.json otherwise.

Exit 0 always for notice, whatever it reads; 2 on a usage error. --selftest exits 0 when every case passes and 1 otherwise.
Python standard library only, 3.9 on.
"""

from __future__ import annotations

import datetime
import json
import os
import re
import subprocess
import sys
import tempfile

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

SHORTENED = "This list is shortened to save room"
HEAD_LINES = 200                # the first list stood in lines 14 to 28 of the transcripts looked at
HEAD_BYTES = 16 * 1024 * 1024   # of all of them together: a transcript can grow to hundreds of megabytes, and this runs every turn
FRACTION = 0.1                  # 300,000 characters on a 1M window, 60,000 on 200K: a list of 99 skills took 39,756
CHARS = 80000


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except (OSError, ValueError):
        return ""


def listing(path):
    """The record of the first full list among the transcript's first lines, or None."""
    if not isinstance(path, str) or not os.path.isfile(path):
        return None
    left = HEAD_BYTES
    with open(path, "rb") as fh:
        for _ in range(HEAD_LINES):
            line = fh.readline(left)
            left -= len(line)
            if left <= 0:
                break
            if b'"skill_listing"' not in line:
                continue
            try:
                record = json.loads(line)
            except ValueError:
                continue
            at = record.get("attachment") if isinstance(record, dict) else None
            if isinstance(at, dict) and at.get("type") == "skill_listing" and at.get("isInitial") is True:
                return record
    return None


def left_out(at):
    """(descriptions cut or gone, skills listed) of a list."""
    text, names = at.get("content"), at.get("names")
    if not isinstance(text, str) or not isinstance(names, list) or not names or not all(isinstance(n, str) for n in names):
        return 0, 0
    text, shortened, _ = text.partition(SHORTENED)
    # an entry starts at the name of a listed skill, since a description can hold lines of its own that open with "- "
    known = "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True))
    starts = list(re.finditer(r"^- (%s)(?: \([^)\n]*\))?(?=:|$)" % known, text, re.M))
    entries = [(m[1], text[m.end():end].strip()) for m, end in zip(starts, [m.start() for m in starts[1:]] + [len(text)])]
    # the end of any line, since a heading of the list can follow an entry
    cut = [name for name, rest in entries if shortened and re.search(r"…$", rest, re.M)]
    bare = [name for name, rest in entries if not rest]
    if not shortened and not any(":" in name for name in bare):
        bare = []
    return len(cut) + len(bare), len(names)


def told(home, today, numbers):
    """Whether today's note already holds these numbers; where not, it holds them now. True where it cannot be written."""
    folder = os.path.join(home, ".claude", "dev-workflows")
    path = os.path.join(folder, "skill-listing-told")
    kept = [line for line in read(path).splitlines() if line.startswith(today + " ")]
    line = "%s %s" % (today, numbers)
    if line in kept:
        return True
    try:
        os.makedirs(folder, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(kept + [line]) + "\n")
    except OSError:
        return True
    return False


def advice(env, home):
    held = env.get("SLASH_COMMAND_TOOL_CHAR_BUDGET", "")
    if re.fullmatch(r"[0-9]{1,9}", held) and int(held):
        return ("set SLASH_COMMAND_TOOL_CHAR_BUDGET=%d where you set it to %d now (for a container, on the host)" % (max(CHARS, 2 * int(held)), int(held)))
    config = env.get("CLAUDE_CONFIG_DIR") or ""
    try:
        now = json.loads(read(os.path.join(config or os.path.join(home, ".claude"), "settings.json"))).get("skillListingBudgetFraction")
    except (ValueError, AttributeError):
        now = None
    value = FRACTION
    if isinstance(now, (int, float)) and now >= FRACTION:
        value = min(1, 2 * now)
    return 'put "skillListingBudgetFraction": %g in %s' % (value, os.path.join(config or "~/.claude", "settings.json"))


def notice(payload, env, home, now):
    """The text to show the user, or None."""
    record = listing(payload.get("transcript_path") if isinstance(payload, dict) else None)
    if record is None or str(record.get("entrypoint", "")).startswith("sdk"):
        return None
    missing, skills = left_out(record["attachment"])
    today = now.date().isoformat()
    try:
        written = datetime.datetime.fromisoformat(str(record.get("timestamp")).replace("Z", "+00:00")).astimezone(now.tzinfo).date().isoformat()
    except ValueError:
        return None
    if not missing or written != today or told(home, today, "%d/%d" % (missing, skills)):
        return None
    return ("workflows-core: Claude Code cut or left out %d of %d skill descriptions to save room, so Claude can miss the skill that fits. "
            "Commands you type work as before. To fix it, %s and start a new session." % (missing, skills, advice(env, home)))


# ==== selftest ====

def selftest():
    failed, ran = [], [0]
    now = datetime.datetime(2026, 12, 24, 18, 30).astimezone()

    def check(name, ok, said=""):
        ran[0] += 1
        if not ok:
            failed.append("%s: %r" % (name, said))

    def record(skills, note=False, initial=True, at=now, entrypoint="cli"):
        """One transcript line, as Claude Code writes the list. skills: (name, what follows the name)."""
        text = "\n".join("- " + name + rest for name, rest in skills) + ("\n\n%s: a description that ends in … is cut there." % SHORTENED if note else "")
        stamp = at.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.123Z")
        return json.dumps({"type": "attachment", "timestamp": stamp, "entrypoint": entrypoint, "attachment": {
            "type": "skill_listing", "content": text, "isInitial": initial, "skillCount": len(skills), "names": [n for n, _ in skills]}}, ensure_ascii=False)

    CUT = [("a:one", ": Does one…"), ("a:two", ": Does two…"), ("a:three", ": Does three."), ("mine", ": Mine.")]
    BARE = [("a:one", ""), ("a:two", ""), ("init", ""), ("loop", ": Runs a prompt again.")]
    WHOLE = [("a:one", ": Does one."), ("a:two", ": Does two."), ("mine", ": Mine.")]

    with tempfile.TemporaryDirectory(prefix="skill-listing-") as tmp:
        count = [0]

        def home(settings=None):
            count[0] += 1
            path = os.path.join(tmp, "home%d" % count[0])
            os.makedirs(os.path.join(path, ".claude"))
            if settings is not None:
                with open(os.path.join(path, ".claude", "settings.json"), "w", encoding="utf-8") as fh:
                    fh.write(settings)
            return path

        def transcript(*lines):
            count[0] += 1
            path = os.path.join(tmp, "t%d.jsonl" % count[0])
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("".join(line + "\n" for line in ('{"type":"user"}',) + lines))
            return path

        def say(lines, where=None, env=None, at=now):
            path = lines if isinstance(lines, str) else transcript(*lines)
            return notice({"transcript_path": path}, env or {}, where or home(), at)

        said = say([record(CUT, note=True)])
        check("cut descriptions are counted", said and " 2 of 4 " in said, said)
        check("the setting is named, with its value and file", said and '"skillListingBudgetFraction": 0.1' in said and "~/.claude/settings.json" in said, said)
        check("no skill is named", said and "a:one" not in said and "Does" not in said, said)
        said = say([record(BARE)])
        check("descriptions gone without a word are counted, a built-in skill's too", said and " 3 of 4 " in said, said)
        check("a whole list says nothing", say([record(WHOLE)]) is None)
        check("a user's own skill listed by name says nothing", say([record([("mine", ""), ("a:one", ": Does one.")])]) is None)
        check("a description that ends in … by itself says nothing", say([record([("a:one", ": And so on…"), ("mine", ": Mine.")])]) is None)
        check("a later, partial list is passed over", say([record(CUT, note=True, initial=False)]) is None)
        said = say([record(CUT, note=True, initial=False), record(BARE)])
        check("the first full list is the one read", said and " 3 of 4 " in said, said)
        said = say([record([("a:one", ": Steps:\n- first\n- a:none\n- last…"), ("a:one-more", ": x"), ("b (c)", ": y…")], note=True)])
        check("a description with lines of its own is one", said and " 2 of 3 " in said, said)

        said = say([record([("a:one", ": x…\n\nThe skills below are served by MCP servers."), ("b:two", ": y…"), ("c", ": z")], note=True)])
        check("a cut description before a heading of the list is counted", said and " 2 of 3 " in said, said)

        where, path = home(), transcript(record(CUT, note=True))
        first, again = say(path, where), say(path, where)
        check("the same numbers are said once a day", first and again is None, again)
        other = say([record(BARE)], where)
        check("other numbers are said the same day", other and " 3 of 4 " in other, other)
        check("and take nothing from what was said", say(path, where) is None)
        later = now + datetime.timedelta(days=1)
        check("a list of another day says nothing", say(path, where, at=later) is None)
        check("the next day it is said again", say([record(CUT, note=True, at=later)], where, at=later))
        told = read(os.path.join(where, ".claude", "dev-workflows", "skill-listing-told"))
        check("only today's numbers are kept", told == "2026-12-25 2/4\n", told)
        check("and nothing else is left beside them", os.listdir(os.path.join(where, ".claude", "dev-workflows")) == ["skill-listing-told"])

        where = home()
        check("a run with no person before it says nothing", say([record(CUT, note=True, entrypoint="sdk-cli")], where) is None)
        check("and leaves the day's message to one who reads it", say(path, where))
        where = home()
        with open(os.path.join(where, ".claude", "dev-workflows"), "w"):
            pass
        check("nothing is said where it cannot be noted", say(path, where) is None)

        for value, want in (("40000", "SLASH_COMMAND_TOOL_CHAR_BUDGET=80000"), ("60000", "SLASH_COMMAND_TOOL_CHAR_BUDGET=120000")):
            said = say(path, env={"SLASH_COMMAND_TOOL_CHAR_BUDGET": value})
            check("the variable is named where it sets the limit, " + value, said and want in said and value in said and "skillListing" not in said, said)
        for value in ("", "0", "-5", "many"):
            said = say(path, env={"SLASH_COMMAND_TOOL_CHAR_BUDGET": value})
            check("a variable that sets no limit is not named, %r" % value, said and "SLASH" not in said, said)
        for settings, want in (('{"skillListingBudgetFraction": 0.025}', "0.1"), ('{"skillListingBudgetFraction": 0.1}', "0.2"),
                               ('{"skillListingBudgetFraction": 0.8}', "1"), ('{"skillListingBudgetFraction": "x"}', "0.1"), ("{", "0.1"), ("[]", "0.1")):
            said = say(path, home(settings))
            check("the value follows the settings, " + settings, said and '"skillListingBudgetFraction": %s ' % want in said, said)
        place = os.path.join(home('{"skillListingBudgetFraction": 0.2}'), ".claude")
        said = say(path, env={"CLAUDE_CONFIG_DIR": place})
        check("another configuration folder is read and named", said and ": 0.4 " in said and place in said, said)

        for name, lines in (("a missing transcript", os.path.join(tmp, "none")), ("a folder", tmp), ("no list", ["{}"]),
                            ("a damaged line", ['{"skill_listing"', "[1]", '"skill_listing"']),
                            ("a list of another shape", ['{"type":"attachment","attachment":{"type":"skill_listing","isInitial":true}}']),
                            ("a list far down", ["{}"] * HEAD_LINES + [record(CUT, note=True)]),
                            ("a list behind more bytes than are read", ['"%s"' % ("x" * HEAD_BYTES), record(CUT, note=True)])):
            check(name + " says nothing", say(lines) is None)
        for payload in ({}, [], None, {"transcript_path": 3}, {"transcript_path": ""}):
            check("a hook input of another shape, %r" % (payload,), notice(payload, {}, home(), now) is None)

        # the hook itself, as Claude Code runs it: today's list, by this machine's clock
        plugin = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        live = transcript(record(BARE, at=datetime.datetime.now().astimezone()))
        env = {k: v for k, v in os.environ.items() if k not in ("SLASH_COMMAND_TOOL_CHAR_BUDGET", "CLAUDE_CONFIG_DIR")}
        env.update(HOME=home(), CLAUDE_PLUGIN_ROOT=plugin)
        for name, given, speaks in (("speaks", json.dumps({"transcript_path": live}), True), ("then holds its tongue", json.dumps({"transcript_path": live}), False),
                                    ("takes no input", "", False), ("takes another input", "x", False)):
            r = subprocess.run(["bash", os.path.join(plugin, "hooks", "skill-listing.sh")], input=given.encode(), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                ok = list(json.loads(r.stdout)) == ["systemMessage"] if speaks else r.stdout == b""
            except ValueError:
                ok = False
            check("the hook " + name, ok and r.returncode == 0 and r.stderr == b"", (r.returncode, r.stdout, r.stderr))

    for line in failed:
        print("FAIL " + line)
    print("skill-listing selftest: %d/%d passed" % (ran[0] - len(failed), ran[0]))
    return 1 if failed else 0


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if argv != ["notice"]:
        print("usage: skill-listing.py notice | --selftest", file=sys.stderr)
        return 2
    try:
        said = notice(json.load(sys.stdin), os.environ, os.path.expanduser("~"), datetime.datetime.now().astimezone())
    except (OSError, ValueError, RecursionError):
        said = None
    if said:
        print(json.dumps({"systemMessage": said}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
