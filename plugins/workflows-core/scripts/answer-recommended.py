#!/usr/bin/env python3
"""answer-recommended.py — takes the option marked "(Recommended)" for the user, in a session where the user switched that on.

  answer-recommended.py on | off | status    for /workflows-core:answer-recommended; prints one line
  answer-recommended.py answer               a PreToolUse hook's JSON on stdin; prints the hook's JSON, or nothing
  answer-recommended.py --selftest

The switch holds for one session: a file named after the session's id, in ~/.claude/dev-workflows/answer-recommended/. It is
no environment variable, since all background sessions share the environment of the one that started their service: a
variable set for one switched it on in the others (seen on 2026-12-25). /clear, /branch and --fork-session start a session
with an id of its own, so the switch is off there; one resumed keeps its id, and the switch.

It answers a call only where every question in it has exactly one recommended option, that option is none of USERS_OWN, and
the question has not been answered here LIMIT times already: an answer that brings the same question back would go round for
ever. Everything else is asked as usual, and so is everything where something goes wrong here. Each answer is noted first,
beside the switch, in <session id>.md; what cannot be noted is not answered.

The notes are on one machine, so the end of a run lists them in the specs repository, where they are committed: specs-git.py's
end asks waiting() for the answers no list holds yet, writes the text of listing() and marks them with listed(), by a line
behind them in the notes (workflows-core:specs-repo-git section 4, *The automatic answers*). Notes older than KEEP days go
when a session switches it on, once each answer in them is listed; the others stay. Switches of that age go in any case.

It cannot know what the user answered in person before, so it tells Claude that such an answer wins (on 2026-12-25 it had
replaced two of them in a design run).

Exit 0 always for answer; for the others 0, or 2 with one line on stderr. Python standard library only, 3.9 on.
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
# Recommended options that stay with the user, by how the label opens: approving a plan, starting the next Epic, ending the
# run, whatever throws away, hides, replaces or hands out work, what says that a person did or found something, a
# customer's answers, which a person confirms before they are frozen (/brd-reconcile), a review's verdict set aside or answered by a
# draft that no review reads, a design that gives way to another one, an
# offer's hours and the profile behind them, our answer to a customer, an Epic's answer to what another Epic asks of it
# (workflows-core:epic-requests), whether a decision of an ARD changes, and what confirms a summary of the run's own work, however a run words it:
# every *Confirm…* but the two that TAKEN weighs.
# Anywhere in it: a text to give, something the user does, an acceptance recorded in the user's name, a large download, and a
# marker that says it reverses an answer the user gave (workflows-core:ard-resolution, "A departure is a person's choice").
# LEFT holds those that only their own words tell: worded anew, one drops out in silence, so the self-test looks for each in
# the family's commands, and for a new label with a word of WEIGHTY that stands neither here nor in TAKEN.
LEFT = ("Accept all as recommended", "Accept it", "Accept it with a change", "All correct (Recommended", "Both have", "Carry it", "Change the decision", "Change this design as proposed", "Confirm the answer", "Depart from it", "Fix it as drafted", "It belongs here", "Keep it — the sibling", "Keep this design", "Not a threat", "Not this design's", "Proceed as if the verdict", "Proceed — no BLOCKER", "Refuse it", "Replace it", "Same requirement as",
        "Take the correction", "Take the list as it stands", "Use it as shown", "Use these hours", "The decision stands")
# In the question's own text: /brd-interview closes each question of the team's with it, since its options' words are new each time.
TEAMS = "Your answer is recorded as the team's decision."
USERS_OWN = re.compile(
    r"^(?:Approve|Next Epic|Stop|Cancel|Stash|Delete|Discard|Remove|Revert|Restore|Clean|Override|Merge|Start (?:fresh|again)|Archive|Ship|It is|They|Accept the risk"
    r"|Confirm(?! (?:these components|this set)\b)|" + "|".join(map(re.escape, LEFT)) + r")\b"
    r"|you'll (?:be prompted|pick)|\bI'll\b|\bI accepted\b|\bdownloads\b|\(Recommended\b[^)]*\breverses your answer\b"
    r"|'s design answers it\b|^\[\[[^]]+\]\] has (?:it|them)\b|\bto the architect\b|^Take them as\b", re.I)  # whose a threat is
WEIGHTY = re.compile(r"\b(?:risks?|verdict|BLOCKERs?|customer|accept\w*|approv\w*|confirm\w*|dismiss\w*|drop\w*|overrid\w*|replac\w*|supersed\w*|delet\w*|discard\w*"
                     r"|remov\w*|withdraw\w*|revert\w*|reject\w*|refus\w*|publish\w*|send\w*|corrections?|hours|rates?|price\w*)\b", re.I)
TAKEN = ("A changed decision", "Accept all proposed locations", "Accept proposed space mapping", "Accept revised classification",
         "Accept these slices as proposed", "Ask the customer about this", "Confirm these components", "Confirm this set", "It no longer applies",
         "Keep <the customer's word", "Open a pull request that deletes them", "Proceed — I confirm this is a docs repo", "Record it for a human", "Rest nothing on it — settle it here as proposed",
         "Supersede it by a decision", "Use the acceptance criteria")  # weighed: a pull request or a later question shows it
SESSION = re.compile(r"[A-Za-z0-9-]{8,64}")
LISTED = re.compile(r"<!-- listed: the first ([0-9]+), in .* -->")  # a line of the notes, which no answer's lines can be
LIMIT = 2
KEEP = 30


def folder(home):
    return os.path.join(home, ".claude", "dev-workflows", "answer-recommended")


def files(home, session):
    """(the switch, the notes) of a session, or None for an id that is none."""
    if not isinstance(session, str) or not SESSION.fullmatch(session):
        return None
    return tuple(os.path.join(folder(home), session + end) for end in (".on", ".md"))


def line(text):
    return " ".join(text.split())


def choose(questions):
    """The answers by question, or None where the user has to be asked."""
    answers = {}
    for q in questions:
        labels = [o["label"] for o in q["options"] if RECOMMENDED.search(o["label"])]
        if len(labels) != 1 or q.get("multiSelect") or TEAMS.rstrip(".").lower() in line(q["question"].replace("\u2019", "'")).lower() or USERS_OWN.search(labels[0].replace("\u2019", "'")) or q["question"] in answers:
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
            "The user had switched on `/workflows-core:answer-recommended` in this session. It took the option marked `(Recommended)` for "
            "each question below: the user did not answer them in person. The list holds the answers of the session that no earlier "
            "list holds. The times are those of the machine it ran on.\n\n"
            "- Session: %s\n- Listed by: %s\n- Answers: %d\n\n%s\n" % (session, by, len(entries), "\n".join(entries)))


def listed(home, session, count, where):
    """Notes that a list, <where>, holds the first <count> answers of <session>."""
    with open(files(home, session)[1], "a", encoding="utf-8") as fh:
        fh.write("<!-- listed: the first %d, in %s -->\n" % (count, line(where)))


def answer(call, home):
    """The hook's answer to one tool call, or None."""
    if call.get("tool_name") != "AskUserQuestion":
        return None
    held = files(home, call.get("session_id"))
    if not held or not os.path.exists(held[0]):
        return None
    asked = call["tool_input"]
    answers = choose(asked["questions"])
    if not answers:
        return None
    before = noted(held[1])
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
                                 "the recommended option. The user switched it on for this session. Go on with them. Where a "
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


def switch(verb, session, home):
    """What on, off or status did, in one line; ValueError where it could do nothing."""
    held = files(home, session)
    if not held:
        raise ValueError("this Claude Code tells its commands no session id (CLAUDE_CODE_SESSION_ID), so there is nothing to switch: update Claude Code")
    if verb == "on":
        os.makedirs(folder(home), exist_ok=True)
        for name in os.listdir(folder(home)):  # its own files alone
            path = os.path.join(folder(home), name)
            stem, end = os.path.splitext(name)
            if end in (".on", ".md") and SESSION.fullmatch(stem) and stem != session and time.time() - os.path.getmtime(path) > KEEP * 86400:
                if end == ".on" or not waiting(home, stem)[1]:
                    os.remove(path)
        with open(held[0], "a"):
            pass
    elif verb == "off" and os.path.exists(held[0]):
        os.remove(held[0])
    n = len(re.findall(r"(?m)^- \[", noted(held[1])))
    return "answer-recommended is %s in this session. Answers taken so far: %d%s" % (
        "ON" if os.path.exists(held[0]) else "OFF", n, ", listed in %s" % held[1].replace(home, "~", 1) if n else "")


def marked(plugins):
    """Each label marked as recommended in a list of options that a command, a reference, a skill or a script of the family holds, with a file that holds it."""
    label = re.compile(r'(?<=[\[ ])"((?:[^"\\\n]|\\.)*?(?:\(Recommended\b|<recommended>)(?:[^"\\\n]|\\.)*)"(?=[,\]])')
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

        def home(on=(ONE,)):
            homes[0] += 1
            path = os.path.join(tmp, str(homes[0]))
            os.mkdir(path)
            for s in on:
                switch("on", s, path)
            return path

        def call(questions, session=ONE, tool="AskUserQuestion"):
            return {"session_id": session, "tool_name": tool, "tool_input": {"questions": questions}}

        def taken(*questions, where=None, **kw):
            said = answer(call(list(questions), **kw), where or home())
            return said and said["hookSpecificOutput"]["updatedInput"]["answers"]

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
        old = [os.path.join(folder(where), name) for name in ("33333333-cccc.md", "44444444-dddd.md", "44444444-dddd.on", "55555555-eeee.md", "mine.txt")]
        for path, text in zip(old, ("- [2026-12-25 01:27] Q?\n  - **A (Recommended)**\n<!-- listed: the first 1, in a.md -->\n",
                                    "- [2026-12-25 01:27] Q?\n  - **A (Recommended)**\n", "", "", "")):
            with open(path, "w") as fh:
                fh.write(text)
            os.utime(path, (1, 1))
        switch("on", TWO, where)
        check("old notes go once a list holds each answer, an old switch goes, and nothing that is not its own", [os.path.exists(p) for p in old] == [False, True, False, False, True], os.listdir(folder(where)))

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
        for text in ("Q3/25 Who approves? " + TEAMS, "Who approves?\nYour answer is recorded as the team\u2019s\ndecision.", "Who approves? (**your answer is recorded as the team's decision**)"):
            check("a decision of the team is left to the user", taken(q(text, "The planner (Recommended — the code asks nobody)", "The driver")) is None)
        for label in ("All correct as listed (Recommended)", "Write it on Fable (Recommended)", "Re-review the edited <artifact> once (Recommended)", "Apply them (Recommended)", "Branch + commit + push + open PR to main (Recommended)", "Resume — skip settled stages (Recommended)", "Defer to design (Recommended)",
                      "Answer it in this design, by a Rule it has to keep (Recommended)", "Leave them out of the commit (Recommended)", "Keep the Rule (Recommended)", "Confirm these components (Recommended)", "Confirm this set (Recommended)", "Install them now (Recommended)", "Leave it open (Recommended)", "fetch + pull default branch (Recommended)", "It no longer applies — withdraw it (Recommended)"):
            check("taken: " + label, taken(q("Q?", label, "Other way")) == {"Q?": label})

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
        env = dict(os.environ, HOME=where, CLAUDE_PLUGIN_ROOT=plugin, CLAUDE_CODE_SESSION_ID=ONE)

        def hook(given):
            return subprocess.run(["bash", os.path.join(plugin, "hooks", "answer-recommended.sh")], input=given.encode(), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        def script(*args, **more):
            return subprocess.run([sys.executable, os.path.abspath(__file__), *args], env=dict(env, **more), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        r = hook(json.dumps(call([plain])))
        check("the hook is silent until it is switched on", (r.returncode, r.stdout, r.stderr) == (0, b"", b""), r)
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
    if argv == ["answer"]:
        try:
            said = answer(json.load(sys.stdin), home)
        except Exception:  # never stand in the way of a question: with no output it is asked as usual
            said = None
        if said:
            print(json.dumps(said))
        return 0
    if len(argv) != 1 or argv[0] not in ("on", "off", "status"):
        print("answer-recommended: usage: answer-recommended.py on | off | status | answer | --selftest", file=sys.stderr)
        return 2
    try:
        print(switch(argv[0], os.environ.get("CLAUDE_CODE_SESSION_ID"), home))
    except (OSError, ValueError) as e:
        print("answer-recommended: nothing was switched: %s" % (e.strerror if isinstance(e, OSError) and e.strerror else e), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
