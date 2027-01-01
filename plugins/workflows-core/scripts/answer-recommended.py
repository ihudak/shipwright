#!/usr/bin/env python3
"""answer-recommended.py — takes the option marked "(Recommended)" for the user, in a session where that is switched on.

  answer-recommended.py on | threats | off | status   for /workflows-core:answer-recommended; prints one line
  answer-recommended.py level                          for a run: prints on, threats or off
  answer-recommended.py answer                         a PreToolUse hook's JSON on stdin; prints the hook's JSON, or nothing
  answer-recommended.py --selftest

**The levels.** `on` takes every recommended option but those of USERS_OWN. `threats` takes those of THREATS too: a threat
that is given to another Epic or to the architect, that is none, or whose risk is accepted; and to rely on an Epic that holds
work already, which this Epic has asked another one for in vain, or leaves to one that does not hold it.

**What sets one.** First what the user typed in the session: <session id>.on in ~/.claude/dev-workflows/answer-recommended/,
which holds the level (an empty one, of a release before the levels, is `on`), or <session id>.off. /clear, /branch and
--fork-session start a session with an id of its own, which has neither; one resumed keeps its id, and the switch. Then the
environment's WORKFLOWS_ANSWER_RECOMMENDED, for a container or a project in which every session is to run so. The variable
is no place for one session's choice: all background sessions share the environment of the one that started their service, so
one set for that one switched it on in the others (seen on 2026-12-25). So the documents name a container's environment file
and a project's settings, never the shell's profile. A value that is none counts as off, and the hook and level() say so.

It answers a call only where every question in it has exactly one recommended option, that option is not the user's at this
level, and the question has not been answered here LIMIT times already: an answer that brings the same question back would go
round for ever. Everything else is asked as usual, and so is everything where something goes wrong here. Each answer is noted
first, beside the switch, in <session id>.md; what cannot be noted is not answered.

The notes are on one machine, so the end of a run lists them in the specs repository, where they are committed: specs-git.py's
end asks waiting() for the answers no list holds yet, writes the text of listing() and marks them with listed(), by a line
behind them in the notes (workflows-core:specs-repo-git section 4, *The automatic answers*). Notes older than KEEP days go
when a session switches it on or takes its first answer, once each answer in them is listed; the others stay. What a session
said of the switch stays for SWITCH days: without it, the variable would answer in a session that said `off`.

It cannot know what the user answered in person before, so it tells Claude that such an answer wins (on 2026-12-25 it had
replaced two of them in a design run).

Exit 0 always for answer and level; for the others 0, or 2 with one line on stderr. Python standard library only, 3.9 on.
"""

from __future__ import annotations

import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import time

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

RECOMMENDED = re.compile(r"\(Recommended\b")
VARIABLE = "WORKFLOWS_ANSWER_RECOMMENDED"
WORDS = {"on": "on", "threats": "threats", "off": "off", "": "off", "1": "on", "true": "on", "yes": "on", "0": "off", "false": "off", "no": "off"}  # the others as in run-flags
# Recommended options that stay with the user, by how the label opens: approving a plan, starting the next Epic, ending the
# run, whatever throws away, hides, replaces or hands out work, what says that a person did or found something, a
# customer's answers, which a person confirms before they are frozen (/brd-reconcile), a review's verdict set aside or answered by a
# draft that no review reads, a design that gives way to another one, an
# offer's hours and the profile behind them, our answer to a customer, an Epic's answer to what another Epic asks of it
# (workflows-core:epic-requests), what becomes of its own request that was refused and of work that it leaves to nobody (workflows-core:settle-requests), whether a decision of an ARD
# changes, and what confirms a summary of the run's own work, however a run words it:
# every *Confirm…* but the two that TAKEN weighs.
# Anywhere: a text to give (TEXT), which can stand behind the mark too. Anywhere before the mark: something the user does, an
# acceptance recorded in the user's name, a large download. None of the three is read in the mark's reason, whose words are the run's own: `it downloads any address` holds nothing
# back, and `[[KEY]]'s design answers it so` takes nothing. In the mark alone (MARKED), at each level: that it reverses an answer
# the user gave (workflows-core:ard-resolution, "A departure is a person's choice"), or that the agent which checked a threat
# does not bear it out (dev-workflows' design-threat-review, part 10), or that the decision is the user's in a command that has
# every question marked (workflows-core:escalation-rules, "A command can have every question marked"). At `on` alone (THREATS): to rely on an Epic that
# holds the work already, for a refused request or a found need, with its key and nothing behind it; whose a threat is, that it is
# none, that nothing of it is left, and a risk accepted, each of them whole: what would ask for a text next says "for the
# reason above" where the question gives that text.
# LEFT holds those that only their own words tell: worded anew, one drops out in silence, so the self-test looks for each in
# the family's commands, and for a new label with a word of WEIGHTY that stands neither here nor in TAKEN. One that ends in `[[` goes on with the key of an Epic.
LEFT = ("Accept all as recommended", "Accept it", "Accept it with a change", "All correct (Recommended", "Ask [[", "Both have", "Carry it", "Change the decision", "Change this design as proposed", "Confirm the answer", "Depart from it", "Fix it as drafted", "It belongs here", "Keep it — the sibling", "Keep this design", "Go on \u2014 these tests failed", "Leave the request as it is", "Not a threat", "No rest", "Not this design's", "Plan a new Epic", "Proceed as if the verdict", "Proceed — no BLOCKER", "Refuse it", "Rely on", "Replace it", "Same requirement as",
        "Settle it in this Epic", "Take it into this Epic", "Take the correction", "Take the list as it stands", "Use it as shown", "Use these hours", "The decision stands")
# In the question's own text: /brd-interview closes each question of the team's with it, since its options' words are new each time.
TEAMS = "Your answer is recorded as the team's decision."
TEXT = r"you'll (?:be prompted|pick)"
MARKED = re.compile(r"\b(?:reverses your answer|the check does not bear|yours to decide)\b", re.I)
THREATS = re.compile(r"^(?:(?:Accept the risk, for the reason above|Not a threat|Not this design's, for the reason above|Return (?:it|them) to the architect, for the reason above|No rest)\b"
                     r"|\[\[[^]]+\]\](?:'s design answers it| has (?:it|them))\b|Take (?:it|them) as \[\[|Rely on \[\[[A-Z][A-Z0-9_]*(?:-\d+)+\]\] \(Recommended\b)", re.I)
USERS_OWN = re.compile(
    r"^(?:Approve|Next Epic|Stop|Cancel|Stash|Delete|Discard|Remove|Revert|Restore|Clean|Override|Merge|Start (?:fresh|again)|Archive|Ship|It is|They|Accept the risk"
    r"|Confirm(?! (?:these components|this set)\b)|" + "|".join(map(re.escape, LEFT)) + r")\b"
    r"|\bI'll\b|\bI accepted\b|\bdownloads\b|\bto the architect\b|" + TEXT + "|" + THREATS.pattern, re.I)
TEXT = re.compile(TEXT, re.I)
WEIGHTY = re.compile(r"\b(?:risks?|verdict|BLOCKERs?|customer|accept\w*|approv\w*|confirm\w*|dismiss\w*|drop\w*|overrid\w*|replac\w*|supersed\w*|delet\w*|discard\w*"
                     r"|remov\w*|withdraw\w*|revert\w*|reject\w*|refus\w*|publish\w*|send\w*|corrections?|hours|rates?|price\w*)\b", re.I)
TAKEN = ("A changed decision", "Accept all proposed locations", "Accept proposed space mapping", "Accept revised classification",
         "Accept these slices as proposed", "Ask the customer about this", "Confirm these components", "Confirm this set", "It no longer applies",
         "Keep <the customer's word", "Open a pull request that deletes them", "Proceed — I confirm this is a docs repo", "Record it for a human", "Rest nothing on it — settle it here as proposed",
         "Supersede it by a decision", "Use the acceptance criteria")  # weighed: a pull request or a later question shows it
SESSION = re.compile(r"[A-Za-z0-9-]{8,64}")
LISTED = re.compile(r"<!-- listed: the first ([0-9]+), in .* -->")  # a line of the notes, which no answer's lines can be
LIMIT = 2
KEEP = 30  # days: the notes of a session, once a list holds them
SWITCH = 365  # days: what a session said of the switch, since without it the variable would answer in its place


def folder(home):
    return os.path.join(home, ".claude", "dev-workflows", "answer-recommended")


def files(home, session):
    """(the switch, the notes, what says that it is off) of a session, or None for an id that is none."""
    if not isinstance(session, str) or not SESSION.fullmatch(session):
        return None
    return tuple(os.path.join(folder(home), session + end) for end in (".on", ".md", ".off"))


def line(text):
    return " ".join(text.split())


def level(home, session, value):
    """(on, threats or off; what sets it: command, variable or ""; a line on the variable's value where that is none)."""
    held = files(home, session)
    if held and os.path.exists(held[2]):
        return "off", "command", ""
    if held and os.path.exists(held[0]):
        return "threats" if noted(held[0]).strip() == "threats" else "on", "command", ""
    given = (value or "").strip(" \t\r\n\"'").lower()  # an environment file can keep the quotes round a value
    word = WORDS.get(given, "off")
    return word, "variable" if word != "off" else "", "" if given in WORDS else (
        "%s holds `%s`, which is none of on, threats and off: it counts as off, and every question is asked." % (VARIABLE, line(value)[:40]))


def theirs(label, threats):
    """Whether a recommended option stays with the user."""
    label = label.replace("\u2019", "'")
    mark = RECOMMENDED.search(label)
    head, reason = (label[:mark.end()], label[mark.end():]) if mark else (label, "")
    return bool(TEXT.search(label) or MARKED.search(reason) or USERS_OWN.search(head) and not (threats and THREATS.search(head)))


def choose(questions, threats=False):
    """The answers by question, or None where the user has to be asked."""
    answers = {}
    for q in questions:
        labels = [o["label"] for o in q["options"] if RECOMMENDED.search(o["label"])]
        if len(labels) != 1 or q.get("multiSelect") or TEAMS.rstrip(".").lower() in line(q["question"].replace("\u2019", "'")).lower() or theirs(labels[0], threats) or q["question"] in answers:
            return None
        answers[q["question"]] = labels[0]
    return answers or None


def noted(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        return ""


def waiting(home, session):
    """(how many of a session's answers a list in a specs repository holds, the answers behind them, as the notes hold them)."""
    held, entries, done = files(home, session), [], 0
    for row in noted(held[1]).splitlines() if held else []:
        mark = LISTED.fullmatch(row)
        if mark:
            done = max(done, int(mark[1]))
        elif row.startswith("- ["):
            entries.append(row)
        elif entries:
            entries[-1] += "\n" + row
    return done, entries[done:]


def noting(home):
    """The sessions with notes here."""
    try:
        return sorted(stem for stem, end in map(os.path.splitext, os.listdir(folder(home))) if end == ".md" and SESSION.fullmatch(stem))
    except OSError:
        return []


def listing(session, entries, by):
    """The text of a list of <entries>, answers of <session>; <by>: the run that lists them, and when."""
    return ("# Answers taken automatically\n\n"
            "`/workflows-core:answer-recommended` was on in this session, switched on by the user or by `" + VARIABLE + "`. It took the option marked `(Recommended)` for "
            "each question below: the user did not answer them in person. The list holds the answers of the session that no earlier "
            "list holds. The times are those of the machine it ran on.\n\n"
            "- Session: %s\n- Listed by: %s\n- Answers: %d\n\n%s\n" % (session, by, len(entries), "\n".join(entries)))


def listed(home, session, count, where):
    """Notes that a list, <where>, holds the first <count> answers of <session>."""
    with open(files(home, session)[1], "a", encoding="utf-8") as fh:
        fh.write("<!-- listed: the first %d, in %s -->\n" % (count, line(where)))


def clear(home, session):
    """Removes the notes of other sessions that are older than KEEP days, once each answer in them is listed, and their switches after SWITCH days."""
    for name in os.listdir(folder(home)):  # its own files alone
        path = os.path.join(folder(home), name)
        stem, end = os.path.splitext(name)
        if end in (".on", ".off", ".md") and SESSION.fullmatch(stem) and stem != session and time.time() - os.path.getmtime(path) > (KEEP if end == ".md" else SWITCH) * 86400:
            if end != ".md" or not waiting(home, stem)[1]:
                os.remove(path)


def answer(call, home, value=None):
    """The hook's answer to one tool call, or None; <value>: the environment's VARIABLE."""
    held = files(home, call.get("session_id"))
    if call.get("tool_name") != "AskUserQuestion" or not held:
        return None
    word, _, wrong = level(home, call["session_id"], value)
    if wrong:
        return {"systemMessage": "answer-recommended: " + wrong}
    if word == "off":
        return None
    asked = call["tool_input"]
    answers = choose(asked["questions"], word == "threats")
    if not answers:
        return None
    os.makedirs(folder(home), exist_ok=True)
    before = noted(held[1])
    if not before:
        try:
            clear(home, call["session_id"])
        except OSError:
            pass  # what is old goes another time
    entries = ["%s\n  - **%s**\n" % (line(q), label) for q, label in answers.items()]
    if any(before.count("] " + e) >= LIMIT for e in entries):
        return None
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(held[1], "a", encoding="utf-8") as fh:
        fh.write("".join("- [%s] %s" % (now, e) for e in entries))
    return {
        "systemMessage": "answer-recommended took: " + "; ".join(line(label) for label in answers.values()),
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "allow",
            "updatedInput": {**asked, "answers": answers},
            "additionalContext": "These answers were given by the answer-recommended hook, not by the user in person: it takes "
                                 "the recommended option. It is switched on for this session. Go on with them. Where a "
                                 "file of the run records a decision that rests on one of them, a session file above all, "
                                 "write (auto) behind the decision, and say once in that file what the mark means: the "
                                 "recommended option was taken automatically, and the user did not answer in person. Write "
                                 "no mark into a field or a line whose form is fixed, nor into a document for a customer. "
                                 "A question, a summary or a report that names one says that it was taken automatically, "
                                 "never that the user confirmed or decided it. The run's end lists all of them in the specs "
                                 "repository by itself. An answer that the user gave in person wins: where one of these answers would "
                                 "replace, narrow, or contradict one, do not use it. Go on with the user's own answer, or, "
                                 "where it cannot stand, ask the user again at once: quote that answer, say what speaks "
                                 "against it, and write what you recommend now as `(Recommended — reverses your answer: <why>)`, since "
                                 "a mark in these words reaches the user.",
        }}


def switch(verb, session, home, value=None):
    """What on, threats, off or status did, in one line; ValueError where it could do nothing."""
    held = files(home, session)
    if not held and not (verb == "status" and value):
        raise ValueError("this Claude Code tells its commands no session id (CLAUDE_CODE_SESSION_ID), so there is nothing to switch: update Claude Code")
    if verb != "status":
        os.makedirs(folder(home), exist_ok=True)
        clear(home, session)
        with open(held[2 if verb == "off" else 0], "w", encoding="utf-8") as fh:
            fh.write(verb + "\n")
        for path in (held[0],) if verb == "off" else (held[2],):
            if os.path.exists(path):
                os.remove(path)
    word, by, wrong = level(home, session, value)
    n = len(re.findall(r"(?m)^- \[", noted(held[1]))) if held else 0
    if by == "variable":
        by = ", by %s" % VARIABLE
    elif word == "off" and by and level(home, None, value)[0] != "off":
        by = ", whatever %s says" % VARIABLE
    else:
        by = ""
    return "answer-recommended is %s in this session%s%s.%s Answers taken so far: %d%s" % (
        "OFF" if word == "off" else "ON", ", threats too" if word == "threats" else "", by, " " + wrong if wrong else "",
        n, ", listed in %s" % held[1].replace(home, "~", 1) if n else "")


def marked(plugins):
    """Each label marked as recommended in a list of options that a command, a reference, a skill or a script of the family holds, with a file that holds it."""
    label = re.compile(r'(?<=[\[ ])"((?:[^"\\\n]|\\.)*?(?:\(Recommended\b|<recommended>|<how>)(?:[^"\\\n]|\\.)*)"(?=[,\]])')
    found = {}
    for plugin in sorted(os.listdir(plugins)):
        for part in ("commands", "references", "skills", "scripts"):
            for at, _, names in os.walk(os.path.join(plugins, plugin, part)):
                for path in (os.path.join(at, n) for n in sorted(names) if n.endswith((".md", ".py")) and n != os.path.basename(__file__)):
                    with open(path, encoding="utf-8") as fh:
                        for text in label.findall(fh.read()):
                            found.setdefault(text.replace("\\u2014", "—").replace("\u2019", "'"), os.path.relpath(path, plugins))
    return found


def selftest():
    failed, ran = [], [0]

    def check(what, ok, got=None):
        ran[0] += 1
        if not ok:
            failed.append("%s: %r" % (what, got))

    def q(text, *labels, multi=False):
        return {"question": text, "header": "H", "multiSelect": multi, "options": [{"label": x, "description": "d"} for x in labels]}

    ONE, TWO = "11111111-aaaa", "22222222-bbbb"
    with tempfile.TemporaryDirectory() as tmp:
        homes = [0]

        def home(on=(ONE,), verb="on"):
            homes[0] += 1
            path = os.path.join(tmp, str(homes[0]))
            os.mkdir(path)
            for s in on:
                switch(verb, s, path)
            return path

        def call(questions, session=ONE, tool="AskUserQuestion"):
            return {"session_id": session, "tool_name": tool, "tool_input": {"questions": questions}}

        def taken(*questions, where=None, value=None, **kw):
            said = answer(call(list(questions), **kw), where or home(), value)
            return said and said.get("hookSpecificOutput", {}).get("updatedInput", {}).get("answers")

        plain = q("Q?", "A", "B (Recommended)")
        out = answer(call([plain]), home())
        spec = out["hookSpecificOutput"]
        check("the recommended option is taken", spec["updatedInput"] == {"questions": [plain], "answers": {"Q?": "B (Recommended)"}} and spec["permissionDecision"] == "allow" and spec["hookEventName"] == "PreToolUse", out)
        check("the user is told", out["systemMessage"] == "answer-recommended took: B (Recommended)", out["systemMessage"])
        for words in ("not by the user in person", "write (auto) behind the decision", "never that the user confirmed or decided it", "An answer that the user gave in person wins", "(Recommended — reverses your answer: <why>)"):
            check("Claude is told: " + words, words in spec["additionalContext"])
        check("a marker with a reason", taken(q("Q?", "A (Recommended — why)", "B")) == {"Q?": "A (Recommended — why)"})
        check("several questions", taken(q("1?", "A (Recommended)", "B"), q("2?", "C", "D (Recommended)")) == {"1?": "A (Recommended)", "2?": "D (Recommended)"})

        # the switch: one session's
        for name, where, session in (("a session that did not switch it on", home(on=()), ONE), ("another session", home(), TWO), ("no session id", home(), None), ("an id that is a path", home(), "../" + ONE)):
            check(name + " is asked", taken(plain, where=where, session=session) is None)
        where = home(on=(ONE, TWO))
        said = switch("off", ONE, where)
        check("off", said == "answer-recommended is OFF in this session. Answers taken so far: 0" and taken(plain, where=where) is None, said)
        check("and not in another session", taken(plain, where=where, session=TWO))
        said = switch("status", TWO, where)
        check("status counts and names the notes", said == "answer-recommended is ON in this session. Answers taken so far: 1, listed in ~/.claude/dev-workflows/answer-recommended/%s.md" % TWO, said)
        check("on twice is on", switch("on", TWO, where) == said and switch("off", ONE, where).startswith("answer-recommended is OFF"))
        old = [os.path.join(folder(where), name) for name in ("33333333-cccc.md", "44444444-dddd.md", "44444444-dddd.on", "55555555-eeee.md", "mine.txt", "66666666-ffff.off")]
        for path, text in zip(old, ("- [2026-12-25 01:27] Q?\n  - **A (Recommended)**\n<!-- listed: the first 1, in a.md -->\n",
                                    "- [2026-12-25 01:27] Q?\n  - **A (Recommended)**\n", "", "", "", "")):
            with open(path, "w") as fh:
                fh.write(text)
            os.utime(path, (time.time() - (KEEP + 1) * 86400,) * 2)
        switch("on", TWO, where)
        check("old notes go once a list holds each answer, and nothing that is not its own", [os.path.exists(p) for p in old] == [False, True, True, False, True, True], os.listdir(folder(where)))
        for path in old[2:3] + old[5:]:
            os.utime(path, (time.time() - (SWITCH - 1) * 86400,) * 2)
        switch("on", TWO, where)
        check("a switch outlives the notes: without it the variable would answer a session that said off", [os.path.exists(p) for p in old[2:3] + old[5:]] == [True, True])
        for path in old[2:3] + old[5:]:
            os.utime(path, (time.time() - (SWITCH + 1) * 86400,) * 2)
        switch("on", TWO, where)
        check("until nobody can come back to that session", [os.path.exists(p) for p in old[2:3] + old[5:]] == [False, False])

        # the levels, and the variable that sets one where the session said nothing
        away = q("T?", "Return it to the architect, for the reason above (Recommended — the check says so too)", "Answer it")
        for value, want in ((None, "off"), ("", "off"), (" ", "off"), ("off", "off"), ("0", "off"), ("false", "off"), ("no", "off"), ("on", "on"), (" On ", "on"), ("1", "on"), ("true", "on"), ("YES", "on"), ("threats", "threats"), ("Threats", "threats"), ("\"threats\"", "threats"), ("'on'", "on")):
            got = level(home(on=()), ONE, value)
            check("the variable alone: %r" % (value,), got == (want, "variable" if want != "off" else "", ""), got)
        check("its answers", [bool(taken(x, where=home(on=()), value=v)) for v in ("on", "threats", "off", None) for x in (plain, away)] == [True, False, True, True, False, False, False, False])
        for value in ("thraets", "always", "on threats", "o'n\nx"):
            got = level(home(on=()), ONE, value)
            check("a value that is none is off, and is named in one line: %r" % value, got[:2] == ("off", "") and got[2].startswith("WORKFLOWS_ANSWER_RECOMMENDED holds ") and "\n" not in got[2] and "on, threats" in got[2], got)
            said = answer(call([plain]), home(on=()), value)
            check("the hook says so and answers nothing: %r" % value, said == {"systemMessage": "answer-recommended: " + got[2]}, said)
            check("a session that said something itself does not hear of it: %r" % value, taken(plain, value=value) and answer(call([plain]), home(verb="off"), value) is None)
        check("another tool's call hears nothing", answer(call([plain], tool="Bash"), home(on=()), "x") is None)
        for verb in ("on", "threats", "off"):
            for value in (None, "on", "threats", "off"):
                got = level(home(verb=verb), ONE, value)
                check("the session's own word wins: %s against %r" % (verb, value), got == (verb, "command", ""), got)
        where = home(verb="threats")
        check("on after threats is on alone", switch("on", ONE, where) and level(where, ONE, "threats") == ("on", "command", ""))
        with open(files(where, ONE)[0], "w"):
            pass
        check("a switch of an older release, an empty file, is on", level(where, ONE, None) == ("on", "command", ""), level(where, ONE, None))
        for verb, value, want in (("on", None, "is ON in this session."), ("threats", None, "is ON in this session, threats too."), ("off", None, "is OFF in this session."),
                                  ("off", "threats", "is OFF in this session, whatever WORKFLOWS_ANSWER_RECOMMENDED says."), ("on", "threats", "is ON in this session."), ("status", "threats", "is ON in this session, threats too, by WORKFLOWS_ANSWER_RECOMMENDED."),
                                  ("status", "1", "is ON in this session, by WORKFLOWS_ANSWER_RECOMMENDED."), ("status", None, "is OFF in this session."), ("status", "of", "is OFF in this session. WORKFLOWS_ANSWER_RECOMMENDED holds `of`, ")):
            said = switch(verb, ONE, home(on=()), value)
            check("%s says it, with the variable at %r" % (verb, value), said.startswith("answer-recommended " + want) and "Answers taken so far: 0" in said, said)
        said = switch("status", None, home(on=()), "on")
        check("the variable needs no session id to be told", said.startswith("answer-recommended is ON in this session, by WORKFLOWS_ANSWER_RECOMMENDED."), said)
        where = home(on=())
        taken(plain, where=where, value="on")
        check("the variable alone notes its answers too", noting(where) == [ONE] and not os.path.exists(files(where, ONE)[0]), os.listdir(where))
        gone = os.path.join(folder(where), "77777777-abcd.on")
        open(gone, "w").close()
        os.utime(gone, (1, 1))
        taken(plain, where=where, value="on", session=TWO)
        check("and its first answer in a session clears what is old, which nobody's *on* would", not os.path.exists(gone), os.listdir(folder(where)))

        # what is left to the user
        for name, questions in (("no recommendation", [q("Q?", "A", "B")]), ("two of them", [q("Q?", "A (Recommended)", "B (Recommended)")]), ("several choices", [q("Q?", "A (Recommended)", "B", multi=True)]),
                                ("one question of two", [plain, q("2?", "C", "D")]), ("one text twice", [q("S?", "A (Recommended)", "B"), q("S?", "C (Recommended)", "D")]), ("no question", [])):
            check(name + " is asked", taken(*questions) is None)
        for label in ("Approve & continue (Recommended)", "Next Epic (Recommended)", "Stop — revise prd.md first (Recommended)", "Stop — leave it uncommitted so I can remove it (Recommended)", "Cancel — rerun after /model opus (Recommended)", "Stash changes and continue (Recommended)",
                      "Delete them (Recommended)", "Remove them (Recommended)", "Revert the changes (Recommended)", "Restore the files to how they were before and write again (Recommended)", "Clean these up (Recommended)",
                      "Override and accept the finding (Recommended)", "Merge it now (Recommended)", "Start fresh — discard the prior session (Recommended)", "Start again — archive this file and author the PRD afresh (Recommended)",
                      "Archive the existing design and continue (Recommended)", "Ship anyway — name them in the Final report (Recommended)", "Both have run — look again (Recommended)", "It is out of the folder — check again (Recommended)",
                      "They hold no obligation — record that (Recommended)", "Revise this design (you'll be prompted for the change) (Recommended)", "Yes — I have new screenshots to add (you\u2019ll pick the sources in Phase 5.6) (Recommended)",
                      "Confirm (Recommended)", "Confirm — write it (Recommended)", "Confirm it (Recommended)", "Confirm all (Recommended)", "Confirm the summary (Recommended)", "Confirm the specification — go on (Recommended)",
                      "Confirm version 2 (Recommended)", "Confirm this summary (Recommended)", "Confirm as shown (Recommended)", "Confirm and go on (Recommended)", "Confirm the answer and every answer applied from it (Recommended)", "Proceed as if the verdict were PASS — every disposition is recorded (Recommended)",
                      "Proceed — no BLOCKER survived triage, and every disposition is recorded (Recommended)", "Take the list as it stands (Recommended)", "Use it as shown (Recommended)",
                      "Accept it (Recommended)", "Accept it (Recommended — the price list is this Epic's)", "Accept it with a change (you'll be prompted for what this Epic does instead) (Recommended)", "Refuse it (Recommended)", "Refuse it (you'll be prompted for the reason) (Recommended)",
                      "Accept all as recommended (Recommended)", "All correct (Recommended)", "Same requirement as [BR#7] (Recommended)", "Not a threat — drop it (Recommended)", "It belongs here — take it in (Recommended — its scope has the same screen)", "Keep it — the sibling still has to provide it (Recommended — its scope names it)", "Keep this design — the sibling's has to change (Recommended)", "Change the decision — a new [AD#M] allows it (Recommended — two Epics depart from it)", "The decision stands — the departure is [[ACME-1-03]]'s alone (Recommended)", "Not this design's (Recommended)", "Not this design\u2019s (Recommended)", "[[ACME-1-03]]'s design answers it (Recommended)", "[[ACME-1-03]]\u2019s design answers it (Recommended)",
                      "[[ACME-1-03]] has it (Recommended)", "[[ACME-1-03]] has them (Recommended)", "Return them to the architect (Recommended)", "Return it to the architect (Recommended)", "Take them as [[ACME-1-03]]'s (Recommended)",
                      "Use these hours (Recommended)", "Take the correction (Recommended)", "Take the correction for each, as listed (Recommended)", "Carry it — a new [AD#M] with the condition supersedes the decision (Recommended)", "Replace it — mark the earlier note superseded (Recommended)", "Accept the risk (Recommended)",
                      "I'll relaunch /dev-workflows:design on Opus (Recommended)", "Mount the missing repo(s) now — I'll wait, then re-scan (Recommended)", "Proceed — record that I accepted these documents as they stand (Recommended)",
                      "Build the docs index now — one-time, 90 markdown files, downloads a ~1.3 GB model on first use (Recommended — faster)"):
            check("left to the user: " + label, taken(q("Q?", label, "Other way")) is None)
        for label in ("Fix it as drafted (Recommended)", "Change this design as proposed (Recommended — theirs is merged)", "Rest nothing on it — settle it here (you'll be prompted) (Recommended — it is one line)"):
            check("a verdict that blocks, a design that gives way, and a text stay with the user: " + label, taken(q("Q?", label, "Other way")) is None)
        check("what this document settles by itself is taken", taken(q("Q?", "Rest nothing on it — settle it here as proposed (Recommended — it is one line)", "Keep it — the sibling still has to provide it")))
        check("accepting a request stays with the user, and so do the two other answers to it", {"Accept it", "Accept it with a change", "Refuse it"} <= set(LEFT), LEFT)
        for label in ("Keep the Rule (Recommended — reverses your answer: the Rule covers this case)", "Keep the Rule (Recommended \u2014 Reverses your answer of 2026-01-02)", "Depart from it — recorded for the architect (you'll be prompted for why) (Recommended — the Rule does not know this case)", "Depart from it for the reason above — recorded for the architect (Recommended — the Rule does not know this case)"):
            check("what reverses an answer of the user is left to the user: " + label, taken(q("Q?", label, "Other way")) is None)
        check("a marker's reason that only speaks of an answer", taken(q("Q?", "Keep it (Recommended — as your answer says)", "B")) == {"Q?": "Keep it (Recommended — as your answer says)"})
        # whose a threat is, and what becomes of it: the user's, save where threats are switched on too
        away = ("Not a threat — drop it (Recommended)", "Not a threat — drop it (Recommended — [AD#3] stops it)", "Not a threat — withdraw it, for the reason above (Recommended — the decision ended it)",
                "Not this design's, for the reason above (Recommended — [[ACME-1-03]] builds it)", "Not this design\u2019s, for the reason above (Recommended)", "[[ACME-1-03]] has it (Recommended — its own review puts it again)",
                "[[ACME-1-03]] has them (Recommended)", "[[ACME-1-03]]'s design answers it (Recommended)", "[[ACME-1-03]]\u2019s design answers it (Recommended)", "Take them as [[ACME-1-03]]'s (Recommended)", "Take it as [[ACME-1-03]]'s (Recommended)",
                "Return it to the architect, for the reason above (Recommended)", "Return them to the architect, for the reason above (Recommended — the check says so too)",
                "Accept the risk, for the reason above — in your name, review in 90 days (Recommended — the PRD takes it on purpose)", "No rest — the decisions answer the whole threat (Recommended)")
        for label in away:
            check("a threat's answer is the user's: " + label, taken(q("Q?", label, "Other way")) is None)
            check("and is taken with threats switched on: " + label, taken(q("Q?", label, "Other way"), where=home(verb="threats")) == {"Q?": label})
        for label in ("Not this design's (Recommended)", "Return it to the architect (Recommended)", "Return it to the architect (you'll be prompted for the reason) (Recommended)", "Accept the risk (Recommended)",
                      "Accept the risk (you'll be prompted for the owner) (Recommended)", "Accept the risk, for the reason above (you'll be prompted for the owner) (Recommended)", "Not a threat — withdraw it (you'll be prompted for the reason) (Recommended)",
                      "[[ACME-1-03]] has it (Recommended — the check does not bear it out: its review puts it again)", "Return it to the architect, for the reason above (Recommended — The check does not bear it out: no design can answer it)",
                      "Answer it in this design, by a Rule it has to keep (Recommended — the check does not bear it out: it is built here)", "Not a threat — drop it (Recommended — reverses your answer: [AD#3] stops it)",
                      "Approve & continue (Recommended)", "Stop here — a later run goes on from this point (Recommended)", "Accept it (Recommended)", "Refuse it (Recommended)", "Confirm — write it (Recommended)", "Override and accept the finding (Recommended)"):
            check("the user's with threats too: " + label, taken(q("Q?", label, "Other way"), where=home(verb="threats")) is None)
        because = " (Recommended — [[ACME-1-03]]'s design answers it so: not a threat, nothing to give to the architect, and it downloads what I accepted)"
        for opens in LEFT + ("Approve & continue", "Stop here", "Confirm — write it", "Override and accept the finding"):
            opens += "ACME-1-04]]" if opens.endswith("[[") else ""  # a mark never stands right behind the brackets that open a key
            if not THREATS.search(opens):
                check("a mark's reason takes nothing from the user: " + opens, [taken(q("Q?", opens + because, "Other way"), where=home(verb=v)) for v in ("on", "threats")] == [None, None])
        for opens in ("Answer it in this design, by a Rule it has to keep", "Defer to design", "B"):
            check("and keeps nothing back: " + opens, all(taken(q("Q?", opens + because, "Other way"), where=home(verb=v)) for v in ("on", "threats")))
        check("a text asked for behind the mark is one all the same", taken(q("Q?", "B (Recommended) (you'll be prompted for it)", "A")) is None)
        check("and so is a decision of the team", taken(q("Who? " + TEAMS, "Not a threat (Recommended)", "B"), where=home(verb="threats")) is None)
        for label in ("Skip and continue without this repo's scan (Recommended — yours to decide: no item of the list touches it)", "Leave it open (Recommended \u2014 Yours to decide: nothing read speaks for one)", "Rely on [[ACME-1-04]] (Recommended — yours to decide: it holds the work)"):
            check("a mark that gives the decision to the user is taken at no level: " + label, [taken(q("Q?", label, "Other way"), where=home(verb=v)) for v in ("on", "threats")] == [None, None])
        for label in ("Answer it in this design, by a Rule it has to keep (Recommended)", "Record an [AD#N] for it (Recommended)", "Defer to design (Recommended — the store is chosen there)", "It does not arise here (Recommended)", "B (Recommended)"):
            check("taken at either level: " + label, all(taken(q("Q?", label, "Other way"), where=home(verb=v)) for v in ("on", "threats")))
        for text in ("Q3/25 Who approves? " + TEAMS, "Who approves?\nYour answer is recorded as the team\u2019s\ndecision.", "Who approves? (**your answer is recorded as the team's decision**)"):
            check("a decision of the team is left to the user", taken(q(text, "The planner (Recommended — the code asks nobody)", "The driver")) is None)
        for label in ("All correct as listed (Recommended)", "Write it on Fable (Recommended)", "Re-review the edited <artifact> once (Recommended)", "Apply them (Recommended)", "Branch + commit + push + open PR to main (Recommended)", "Resume — skip settled stages (Recommended)", "Defer to design (Recommended)",
                      "Answer it in this design, by a Rule it has to keep (Recommended)", "Leave them out of the commit (Recommended)", "Keep the Rule (Recommended)", "Confirm these components (Recommended)", "Confirm this set (Recommended)", "Install them now (Recommended)", "Leave it open (Recommended)", "fetch + pull default branch (Recommended)", "It no longer applies — withdraw it (Recommended)"):
            check("taken: " + label, taken(q("Q?", label, "Other way")) == {"Q?": label})

        # The labels by which a run on an Epic settles its own requests, and the work that it leaves to nobody: a person's to answer, every one, save at the level threats to rely on an Epic (workflows-core:settle-requests)
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references", "settle-requests.md"), encoding="utf-8") as fh:
            offered = {label for array in re.findall(r"`choices: (\[[^`\n]*\])`", fh.read()) for label in json.loads(array)}
        may = {"Rely on [[C]]", "Ask [[C]] instead", "Take it into this Epic", "Find a way without it (you'll be prompted)", "Plan a new Epic", "Leave the request as it is", "Ask [[B]] for it", "Settle it in this Epic as proposed"}
        never = {"Ask [[D]] instead", "It is enough", "It is not enough", "I cannot say yet", "Yes, the work was done", "No, it was not done", "I cannot tell", "Nothing more is needed (you'll be prompted for why)", "It is still needed", "It was done before the takeover",
                  "Another one of these (you'll be prompted for which)", "Yes, write it so", "No, ask me again", "Settle it in this Epic in another way (you'll be prompted)", "Leave the text as it is"}
        bare = {label for label in offered if not label.endswith("<recommended>")} - may
        got = {label[:-len("<recommended>")] for label in offered if label.endswith("<recommended>")}
        check("the labels that can be marked there: a new one is weighed here first", got == may, sorted(got ^ may))
        check("and those that never are", bare == never, sorted(bare ^ never))
        for label in sorted(got):
            check("nothing in a label comes out of a document but the key of an Epic: " + label, not re.search(r"[<>`]", label) and set(re.findall(r"\[\[([^\]]*)\]\]", label)) <= {"B", "C", "D"}, label)
            # what stands in the place of the key, or behind the label, can look like an option that is taken
            for key in ("ACME-1-04", "Leave it open", "Keep the Rule", "B", "Record an [AD#3] for it") if "[[" in label else ("",):
                for behind in ("", " — Defer to design", " [[ACME-1-03]]'s design answers it", ": rest nothing on it, settle it here as proposed"):
                    shown_ = re.sub(r"(?<=\[\[)[BCD](?=\]\])", lambda _: key, label) + behind + " (Recommended — it fits, and no rule speaks against it)"
                    relies = shown_.startswith("Rely on [[ACME-1-04]] (")  # the one answer of these that the level threats takes, and only with a key and nothing behind it
                    check("left to the user at `on`, and at `threats` save one: " + shown_, [taken(q("Q?", shown_, "Other way"), where=home(verb=v)) for v in ("on", "threats")] == [None, {"Q?": shown_} if relies else None])

        # the labels the family's commands show today, where this script stands in its repository beside them
        plugins = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        if os.path.exists(os.path.join(os.path.dirname(plugins), "scripts", "reference-parts.py")):
            shown = marked(plugins)
            check("the family's marked labels are found", len(shown) > 200, len(shown))
            for opens in LEFT + TAKEN:
                check("no list holds a marked label that opens \"%s\" any more: worded anew, it is no longer weighed here" % opens, any(x.startswith(opens) for x in shown))
            with open(os.path.join(plugins, "product-workflows", "commands", "brd-interview.md"), encoding="utf-8") as fh:
                check("/brd-interview closes its three questions that are a person's with the sentence the hook knows", fh.read().count(TEAMS) == 3)
            for text, file in shown.items():
                if WEIGHTY.search(text) and not USERS_OWN.search(text):
                    check("%s marks \"%s\": may the hook take it? Put its opening words into TAKEN, or into LEFT where a person answers" % (file, text), text.startswith(TAKEN))

            # the question about missing code: whether an Epic is built on a basis that is not there is a person's to say
            with open(os.path.join(plugins, "dev-workflows", "commands", "implement.md"), encoding="utf-8") as fh:
                part = re.search(r"(?ms)^\*\*Then, on [^\n]*, the question about missing code\.\*\*(.*?)^\*\*Then, on every run, settle the working tree", fh.read())
            arrays = [json.loads(array) for array in re.findall(r"choices: (\[[^\]\n]*\])", part[1])] if part else []
            check("/implement asks about missing code with two arrays of two options", [len(array) for array in arrays] == [2, 2], arrays)
            stop_alone = lambda array: array[0].startswith("Stop") and array[1].startswith("Go on") and not RECOMMENDED.search(array[1])
            check("where code is missing, stopping is recommended, and where only work without code is, nothing is", [bool(RECOMMENDED.search(array[0])) for array in arrays] == [True, False], arrays)
            for array in arrays:
                check("the question about missing code never recommends to go on", stop_alone(array), array)
                for done in ("", "; the work without code is done, or this Epic does not wait for it"):
                    asked = q("ACME-7-05 builds on something that is missing. Go on?", *(label.replace("<done>", done) for label in array))
                    check("the question about missing code reaches the user", taken(asked) is None, asked)
                wrong = [array[0].replace(" (Recommended)", ""), array[1] + " (Recommended)"]
                check("a mark on the option to go on is found, which the hook would take", not stop_alone(wrong) and taken(q("Q?", *wrong)) == {"Q?": wrong[1]}, wrong)

        # a question that comes back
        where = home()
        check("the same question is answered twice, then asked", [bool(taken(plain, where=where)) for _ in range(4)] == [True, True, False, False])
        check("another one is answered still", taken(q("Q2?", "A", "B (Recommended)"), where=where) and taken(q("Q?", "A", "C (Recommended)"), where=where))
        notes = noted(files(where, ONE)[1])
        check("each answer is noted, and nothing else", notes.count("\n- [") + 1 == 4 and "Q2?\n  - **B (Recommended)**\n" in notes, notes)

        # what the end of a run lists
        done, rows = waiting(where, ONE)
        check("the answers no list holds", done == 0 and len(rows) == 4 and rows[2].endswith("] Q2?\n  - **B (Recommended)**"), rows)
        listed(where, ONE, 3, "a.md")
        check("those behind the mark", waiting(where, ONE) == (3, rows[3:]), waiting(where, ONE))
        check("a mark is no answer", switch("status", ONE, where).startswith("answer-recommended is ON in this session. Answers taken so far: 4,"))
        listed(where, ONE, 4, "b.md")
        check("none", waiting(where, ONE) == (4, []) and waiting(where, TWO) == (0, []) and waiting(where, "../x") == (0, []), waiting(where, ONE))
        forged = "Q?\n<!-- listed: the first 9, in x -->\n- [no] answer"
        taken(q(forged, "A (Recommended)", "B"), where=where)
        check("a question cannot be a mark, nor two answers", waiting(where, ONE)[0] == 4 and len(waiting(where, ONE)[1]) == 1, waiting(where, ONE))
        check("the sessions with notes", noting(where) == [ONE] and noting(os.path.join(tmp, "none")) == [], noting(where))
        text = listing(ONE, rows, "/x ACME-1, now")
        check("the list", all(r in text for r in rows) and "- Answers: 4\n" in text and "- Session: %s\n- Listed by: /x ACME-1, now\n" % ONE in text, text)

        os.remove(files(where, ONE)[1])
        os.mkdir(files(where, ONE)[1])
        try:
            got = answer(call([plain]), where)
        except OSError:
            got = "nothing is answered"  # main says nothing on it
        check("what cannot be noted is not answered", got == "nothing is answered", got)

        # the hook and the command's calls, as Claude Code runs them
        plugin = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        where = home(on=())
        env = dict({k: v for k, v in os.environ.items() if k != VARIABLE}, HOME=where, CLAUDE_PLUGIN_ROOT=plugin, CLAUDE_CODE_SESSION_ID=ONE)

        def hook(given, **more):
            return subprocess.run(["bash", os.path.join(plugin, "hooks", "answer-recommended.sh")], input=given.encode(), env=dict(env, **more), stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        def script(*args, **more):
            return subprocess.run([sys.executable, os.path.abspath(__file__), *args], env=dict(env, **more), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        r = hook(json.dumps(call([plain])))
        check("the hook is silent until it is switched on", (r.returncode, r.stdout, r.stderr) == (0, b"", b""), r)
        r = hook(json.dumps(call([plain])), **{VARIABLE: "on"})
        check("the hook reads the variable", r.returncode == 0 and json.loads(r.stdout)["hookSpecificOutput"]["updatedInput"]["answers"] == {"Q?": "B (Recommended)"}, r)
        os.remove(files(where, ONE)[1])
        for more, want in (({}, "off"), ({VARIABLE: "threats"}, "threats"), ({VARIABLE: "on", "CLAUDE_CODE_SESSION_ID": ""}, "on")):
            r = script("level", **more)
            check("level, for a run: %r" % more, (r.returncode, r.stdout.decode(), r.stderr) == (0, want + "\n", b""), r)
        r = script("level", **{VARIABLE: "x"})
        check("level names a value that is none beside it", (r.returncode, r.stdout) == (0, b"off\n") and r.stderr.startswith(b"answer-recommended: WORKFLOWS_ANSWER_RECOMMENDED holds `x`") and r.stderr.count(b"\n") == 1, r)
        r = script("threats")
        check("the command's call for threats", r.returncode == 0 and r.stdout.decode() == "answer-recommended is ON in this session, threats too. Answers taken so far: 0\n" and script("level").stdout == b"threats\n", r)
        r = script("off", **{VARIABLE: "threats"})
        check("off wins over the variable", r.returncode == 0 and script("level", **{VARIABLE: "threats"}).stdout == b"off\n", r)
        r = script("on")
        check("the command's call", r.returncode == 0 and r.stdout.decode() == "answer-recommended is ON in this session. Answers taken so far: 0\n", r)
        r = hook(json.dumps(call([plain])))
        check("then it answers", r.returncode == 0 and json.loads(r.stdout)["hookSpecificOutput"]["updatedInput"]["answers"] == {"Q?": "B (Recommended)"}, r)
        for given in ("", "x", "[]", "{}", json.dumps(call([{}])), json.dumps(call(None)), json.dumps(call([plain], tool="Bash"))):
            r = hook(given)
            check("nothing stands in a question's way: %r" % given[:40], (r.returncode, r.stdout, r.stderr) == (0, b"", b""), r)
        for args, more in ((("on",), {"CLAUDE_CODE_SESSION_ID": ""}), (("maybe",), {}), ((), {})):
            r = script(*args, **more)
            check("a call that can do nothing says why: %r" % (args,), r.returncode == 2 and r.stdout == b"" and r.stderr.count(b"\n") == 1, r)

    for f in failed:
        print("FAIL " + f)
    print("answer-recommended selftest: %d/%d passed" % (ran[0] - len(failed), ran[0]))
    return 1 if failed else 0


def main(argv):
    home = os.path.expanduser("~")
    if argv == ["--selftest"]:
        return selftest()
    value = os.environ.get(VARIABLE)
    if argv == ["answer"]:
        try:
            said = answer(json.load(sys.stdin), home, value)
        except Exception:  # never stand in the way of a question: with no output it is asked as usual
            said = None
        if said:
            print(json.dumps(said))
        return 0
    session = os.environ.get("CLAUDE_CODE_SESSION_ID")
    if argv == ["level"]:
        try:
            word, _, wrong = level(home, session, value)
        except OSError:
            word, wrong = "off", ""  # a switch that cannot be read takes nothing
        print(word)
        if wrong:
            print("answer-recommended: " + wrong, file=sys.stderr)
        return 0
    if len(argv) != 1 or argv[0] not in ("on", "threats", "off", "status"):
        print("answer-recommended: usage: answer-recommended.py on | threats | off | status | level | answer | --selftest", file=sys.stderr)
        return 2
    try:
        print(switch(argv[0], session, home, value))
    except (OSError, ValueError) as e:
        print("answer-recommended: nothing was switched: %s" % (e.strerror if isinstance(e, OSError) and e.strerror else e), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
