#!/usr/bin/env python3
"""epic-report.py -- what /workflows-core:epic-report shows of the Epics of a PRD: whose each one is, in which list of the report it stands, and what stands above and below the lists.

  epic-report.py collect --specs <root> --repos <list> --prd <KEY> [--for <me|team|unassigned|a name>] [--no-fetch]
  epic-report.py --selftest

What each Epic needs, its next step, what it waits for, the order, the circles, what is behind and what is not decided, epic-needs.py works out, which this script loads. The docstring there is the
authority for all of it, for what is read and fetched, and for what a run changes, which is nothing but refs under refs/remotes/origin/. This script takes every such value from that answer as it
stands and works none out itself. Its own are who owns an Epic, which list an Epic stands in, what Epics ask of each other for as long as that program gives no states of requests, open
follow-ups, and notes on what was left out. For these it reads git objects by git-read.py's inert read. It writes no file but its result, and asks no hosting service and no tracker.

--repos is a list of folders, joined by colons, that hold the clones of the code; the folder in which the specs repository stands is looked at too. --for says for whose Epics the report is: `me`, the
person whom git knows in the specs, `team`, all of them, `unassigned`, those that nobody owns, or a name or a part of one.

The result is one JSON object. Q, Step, Wait, D, Copy and ID are epic-needs.py's: Q is {quoted}, a text of somebody else, cleaned and cut there, and no other field holds one. In all that is named here
a field that holds nothing is left out; false, `no` and 0 are something. So an answer in `accepted` has neither `of` nor `document` where both are null in the program's answer: it accepts a document that
does not say what it was built from.
  prd, for: the key and the word of the call. me: Q, the person whom git knows in the specs. default_branch: Q, that of the specs.
  notes: [{repo: `specs` or Q, why, last_fetch, names: [Q]}], those of the program first.
  counts: {epics, done, can_start} of the Epics that the report is for, those that another one took over left out.
  above: [{document: `ard` or `specification` of the PRD, behind_of: [{of, document}], step, epics, accepted: [{of, document, in, by}], copies: [Copy], notes: [a sentence]}]: each that is behind, once. epics:
    those of the report whose next step brings it up to date, where they are several. It stands in the row alone where it is the next step of one of them. accepted: the answers by which alone it is not
    behind; notes: the answers about it that count for nothing; one that has any of either stands here for them. copies: its versions beside the default branch's; of one that is not behind, those with notes
    alone.
  shared, circles: the program's, for the Epics of the report.
  start, wait, built: [a row], in the program's order: the Epics whose next step is a command for them, the others, and those that are built, each as long as it is not settled; and in `built`
    each that is done and has open follow-ups. A row: {
    key, title: Q, step: where the Epic stands, `not written`, `drafted`, `specified`, `designed` or, of one that is built, where its code stands, and `built` of one without code that has an implementation
    record all the same, repo: Q, the component that it is for,
    owner: Q, owner_from: `assignee`, `an open branch` or `who wrote its documents`, tracker: Q, the ID that somebody gave it elsewhere, goal: Q, in a report for one person,
    needs: [{run, why: [a sentence], waits: [Wait]}], each command that it needs, waits: what that one waits for beyond the row's own `waits`,
    next: Step, above: true in its place where the step stands above the lists, then: the Step that follows one that brings a document up to date,
    waits: [Wait], what holds it up now, implement_waits: [Wait], what building it waits for beyond all that,
    behind: [{document: D, file, behind_of, step}], copies: [{document, file, branch, by, on, is, why}], every version of its documents beside those that are merged,
    questions: how many its specification leaves open, where its next step is /dev-workflows:implement, accepted: [{document, file, answers: [{of, document, in, by}]}], the answers by which alone a document
    is not behind, changed_waits, notes: [a sentence], follow_ups: {open: how many, first: [Q]}}.
  below: [{key, title, copies, behind, accepted, changed_waits}] of each Epic that no list holds and no other one took over, where it has one of these: copies with notes alone or a change of the user,
    a document that is behind, without a step, a document that is up to date only by an answer, and keys that it waits for since, or no more.
  settled: {without_code: [{key, title, notes}], taken_over: [{key, title, by}]}, the Epics that need nothing.
  points: [{id, case, about, epics, cause, line: Q, repo: Q, step}], what is not decided, one for each cause; the `point` of a Wait names one.
  without_epic: {cause, requirements: [{id, text: Q, planned_for, covered_by, step}], partly: [{id, text, planned_for, step}], metrics: [id]}, each requirement not decided by the one cause.
  asks: [{of, by, document, line, text: Q, step, run, near}], what the Epics of the report ask of another one, or it of them, those asked of a built Epic first.
    - A request is a line `Asked of [[<KEY>]]: ...` of a specification, a design or an epic.md (epic-requests section 1), `of` the Epic asked, also where the line gives a key that it took over; or an open
      note of an epic.md that names another Epic, `of` being the Epic in which it stands. document, line: where it stands. step: where the Epic that is asked stands. run: the command that finds it.
    - near: the passages of that Epic's living documents that share most with it, {document, line, text: Q}: whether one of them meets it, a reader says.
    - One whose line its Epic has ticked is settled and is not here, and nor is what an Epic asks, or has noted, that another one took over. What stands word for word in two documents of one Epic is told once.
    - Once the program gives the states of requests, each such line comes from there, ticked or not, with state, branch, where one alone holds it, and next: Step, in the place of run and near; one for which
      nothing is left to do is not here.
  asks_more: how many more there are. asks_nobody: [{asked, by, document, line, text: Q}], each request of a key that no folder has and no Epic says it took over.
  owners: [{name: Q, epics: how many}], the most first; the one without a name counts those that nobody owns.
  unowned: [{key, title, step, next, repo, goal: Q, depends_on: [KEY], needed_by: [KEY]}] of each Epic of the PRD that is not settled, has no owner and stands in no row; depends_on and needed_by name Epics of the report.

The owner is the first of these that names somebody: `assignee:` in the head of the epic.md; who committed last to an open branch that has changed a specification, a design, a record or a check of the
Epic to a text that the default branch never held; and whoever committed most often to its merged ones. A person's commits under several names count together where they share a name or an address. The owner is
worked out behind the reading, and no value of the program depends on it. No address of a person or a repository is ever written.

Python 3.9 or newer, standard library only. Exit 0: stdout holds the path of the result, a file in the temporary folder that the caller removes. Exit 2: there is none, and stderr holds one line,
"EPIC_REPORT_<WHY>: <what>", <WHY> as epic-needs.py has it, or NO_NAME. The seconds that epic-needs.py gives itself hold for this script's work too; when they are over, that is NO_ANSWER.
"""

from __future__ import annotations

import argparse
import collections
import importlib.util
import itertools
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

KINDS = ("design/", "spec/", "epics/", "conformance/")  # how the branches begin that carry an Epic's documents: only one of these tells who has begun it
OWNED = ("specification", "design", "record", "check")    # and only by one of these: a change to the epic.md alone is nobody's claim
DOCS = ("specification.md", "design.md", "implementation.md", "_conformance.md")
ASKS, NEAR = 40, 3  # requests shown, and passages beside each
MANY = 25           # rows from which on the follow-ups of each are told in short
SHOWN = ("id", "case", "about", "epics", "cause", "line", "repo", "step")  # what the report has of a point
LEFT_OUT = "This folder holds an epic.md and is left out: neither that file nor the folder's name gives a key for an Epic of the PRD."
CUT_OFF = "The specs repository is a shallow clone: who wrote its older documents is not known."
AFTER = {  # what a person can do about a stop of epic-needs.py
    "NOT_FOUND": "Where its pull request is still open, merge it first.", "NO_EPICS": "/product-workflows:epics <KEY> drafts them.",
    "EPIC": "The report is about a whole PRD: /workflows-core:epic-report <PRD>"}


def _script(file):
    """A script beside this one, loaded once."""
    name = "dw_%s_for_report" % re.sub(r"\W", "_", file[:-3])
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), file))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


try:  # the program, and two of the scripts that it is built on: what the family reads of an Epic's documents, and of their open points
    N = _script("epic-needs.py")
    S, L = N.S, N.L
except Exception:
    if __name__ != "__main__":
        raise
    print("EPIC_REPORT_INTERNAL: the report could not be made (a script beside it cannot be loaded).", file=sys.stderr)
    sys.exit(2)

Stop = N.Stop  # there is no report. why: what stands behind EPIC_REPORT_; str(): the rest of the line


# ---- values -----------------------------------------------------------------------------------------------------------------------------

def said(text, cut=None):
    """One line that any file can hold."""
    return " ".join(text.encode("utf-8", "replace").decode("utf-8").split())[:cut]


def quote(text, most=N.TITLE):
    """A text of somebody else as a Q, None for none."""
    return N.quoted(text, most) if text else None


def lean(value):
    """<value> without the fields that hold nothing."""
    if isinstance(value, dict) and set(value) != {"quoted"}:
        held = {name: lean(one) for name, one in value.items()}
        return {name: one for name, one in held.items() if one not in (None, [], {}, "")}
    return [lean(one) for one in value] if isinstance(value, list) else value


def repository(target):
    """The component that an Epic is for, by the `target:` of its epic.md: a repository, and behind a colon a part of it (components section 1). Of anything else, such as an address, which can
    hold a password, the last part alone."""
    return target and quote(target if re.fullmatch(r"[\w.-]+(?::(?!/)[^:@]*)?", target) else N.repo_name(target))


def stands(epic):
    """Where an Epic of the answer stands, None for one that another one took over."""
    return (epic.get("code") or {}).get("step") or epic.get("stands")


def documents(epic):
    """[({document, and the file of an ARD}, its Doc)] of an Epic of the answer, the topmost first."""
    out = []
    for name, held in epic["documents"].items():
        for doc in held if isinstance(held, list) else [held]:
            out.append(({"document": name, "file": doc.get("file")}, doc))
    return out


# ---- whose an Epic is -------------------------------------------------------------------------------------------------------------------

def people(pairs):
    """{(name, address): the person's name}: one person can commit under several names and addresses."""
    groups = []
    for pair in sorted(pairs):
        mine = {("name", pair[0]), ("address", pair[1].lower())}
        near = [g for g in groups if g & mine]
        groups = [g for g in groups if not g & mine] + [mine.union(*near)]
    # the fullest name, and of a name that is an address its first part
    shown = {i: max((re.sub(r"@.*", "", n) for kind, n in g if kind == "name"), key=lambda n: (" " in n, len(n), n)) for i, g in enumerate(groups)}
    return {p: next(shown[i] for i, g in enumerate(groups) if ("name", p[0]) in g) for p in pairs}


def authors(place, folders):
    """({Epic: Counter of (name, address)} over the commits of its documents, every (name, address) of the history)."""
    root, commit, worked = place["root"], place["commit"], collections.defaultdict(collections.Counter)
    for c in (N.git(root, "log", commit, "--no-merges", "-z", "--format=%x01%aN%x09%aE", "--name-only", "--", ":(top,literal)" + place["folder"]) or "").split("\x01")[1:]:
        who, _, files = c.partition("\0")
        who, _, first = who.partition("\n")
        for f in {x.strip("\n") for x in (first + "\0" + files).split("\0")}:
            if os.path.basename(f) in DOCS and os.path.dirname(f) in folders:
                worked[folders[os.path.dirname(f)]][tuple(who.split("\t", 1))] += 1
    everybody = {tuple(l.split("\t", 1)) for l in (N.git(root, "log", commit, "--format=%aN%x09%aE") or "").splitlines() if "\t" in l}
    return worked, everybody


def owner_of(held, begun, worked, person):
    """(the owner of an Epic, what says so), (None, None) for one without. held: its Held; begun: what open branches have changed of it; worked: who committed to its merged documents."""
    claims = [change for change in begun if change["document"] in OWNED]
    if held["assignee"]:
        return said(held["assignee"], 80), "assignee"
    if claims:
        first = min(claims, key=lambda change: change["branch"])
        return person[first["name"], first["email"]], "an open branch"
    if worked:
        total = collections.Counter()
        for pair, n in worked.items():
            total[person.get(pair, pair[0])] += n
        return max(sorted(total), key=total.get), "who wrote its documents"
    return None, None


# ---- what Epics ask of each other -------------------------------------------------------------------------------------------------------

def requests(reading, epics, wanted):
    """(the requests between <epics>, {key: Epic} of the whole answer, that concern one of <wanted>, how many are left out, those of a key that no Epic has, {a key: the Epics that say they took it
    over} where several do)."""
    KEYS = r"(?<![A-Za-z0-9_-])%s(?![A-Za-z0-9_]|-\d)" % S.KEY
    texts = {k: {name: reading.text(k, name) for name in S.DOCUMENTS} for k in epics}
    lead, claims = {k: epic.get("by") or k for k, epic in epics.items()}, {}  # lead: who has the work of each Epic now
    for k in epics:
        for old in S.took_over(texts[k]["epic.md"]):
            if old != k and (old not in epics or epics[old]["status"] == "taken over"):  # its folder can stand all the same
                claims.setdefault(old, []).append(k)
    now = {**lead, **{old: lead[ks[-1]] for old, ks in claims.items()}}
    stated = any("requests" in epic for epic in epics.values())  # the program says where each request stands
    keys = lambda text: sorted({now[k] for k in re.findall(KEYS, text) if k in now}, key=S.natural)
    words = lambda text: set(re.findall(r"[^\W\d_]{4,}", re.sub(S.KEY + r"|Asked of|\w+\.md", " ", text).lower()))  # what it is about: no key, no document
    found, held, lost, plain = [], {}, [], lambda t: " ".join(t.split())  # found: [(the Epic asked, who asks, a document, a line, the words, what the program says of it)]
    for k in epics:
        over = epics[k]["status"] == "taken over"  # what it asked and noted itself is over then; what others ask of it goes on to the one that has its place
        for name in S.DOCUMENTS:
            text = texts[k][name]
            held.setdefault(k, []).extend((name, n, t, words(t)) for n, _, t, _, head, code in S.passages(S.living(text, settled=True)) if not head and not code)
            for n, _, t, _, head, code in () if over else S.passages(text):
                asked = None if head or code else S.ASKED_RE.match(t)
                if not stated:  # one that its specification took over from its epic.md is one
                    found += [(of, [k], name, n, t, None) for of in (keys(asked.group(1)) if asked else ()) if of != k and not any((x[0], x[1], plain(x[4])) == (of, [k], plain(t)) for x in found)]
                lost += [{"asked": x, "by": k, "document": name, "line": n, "text": quote(t, N.LINE)} for x in (re.findall(KEYS, asked.group(1)) if asked and k in wanted else ())
                         if x not in now and not any((y["asked"], y["by"], y["text"]) == (x, k, quote(t, N.LINE)) for y in lost)]
        if over:
            continue
        found += [(k, by, "epic.md", n, t, None) for n, t in L.points("epic.md", texts[k]["epic.md"], True) for by in [[x for x in keys(t) if x != k]] if by and not S.ASKED_RE.match(t)]
        for r in epics[k].get("requests", ()):
            if r["state"] != "settled" and (r["state"] != "built" or r["step"]):  # else nothing is left to be done for it
                found.append((k, [r["by"]], r["document"], r["at"], r["words"]["quoted"], {"state": r["state"], "branch": r["branch"], "next": r["step"]}))
    found = [x for x in found if {x[0], *x[1]} & wanted]
    found.sort(key=lambda x: (epics[x[0]].get("built") != "yes", S.natural(x[0]), S.natural(x[1][0]), x[2], x[3]))
    out = []
    for of, by, name, n, t, says in found[:ASKS]:
        if not says:
            there, want = held[of], words(t)
            often = collections.Counter(w for *_, ws in there for w in ws)
            near = sorted(((-sum(1 / often[w] for w in want & ws), d, m, x) for d, m, x, ws in there if want & ws))[:NEAR]
            run = ("/product-workflows:epics" if re.search(r"\bepic\.md\W*$", t) else "/product-workflows:specify" if not texts[of]["specification.md"] else
                   "/dev-workflows:design" if texts[of]["design.md"] and re.search(r"\bdesign\.md\W*$", t) else "/product-workflows:update-spec")
            says = {**N.command(run, of), "near": [{"document": d, "line": m, "text": quote(x, 200)} for _, d, m, x in near]}
        out.append({"of": of, "by": by, "document": name, "line": n, "text": quote(t, N.LINE), "step": stands(epics[of]), **says})
    return out, max(0, len(found) - ASKS), lost, {old: ks for old, ks in claims.items() if len(ks) > 1}


# ---- the report -------------------------------------------------------------------------------------------------------------------------

def left_out(reading, notes):
    """[the path] of each folder right in the PRD's that has an epic.md on the default branch and is no Epic of the answer, less those of which one of the program's <notes> speaks."""
    place, told = reading.place, [name for note in notes for name in note.get("names", ())]
    known = {held["folder"] for held in reading.epics.values()}
    listed = N.git(place["root"], "ls-tree", "-r", "-z", "--name-only", "--full-tree", place["commit"], "--", place["folder"] + "/") or ""
    folders = [path.rpartition("/")[0] for path in listed.split("\0") if path.endswith("/epic.md")]
    return [f for f in folders if f.rpartition("/")[0] == place["folder"] and f.rpartition("/")[2] not in L._RESERVED and f not in known and quote(f, N.LINE) not in told]


def above_the_lists(answer, prd):
    """What stands above the lists: each document of the PRD that is behind and whose next version is the next step of several Epics of the report, or of none; the answers by which alone one is not
    behind, and those about one that count for nothing; and the notes on one that are not merged."""
    out, once = [], {entry["document"]: entry for entry in answer["once"] if entry["of"] == prd}
    alone = {wait["document"] for epic in answer["epics"].values() if epic["asked"] and epic.get("next") for wait in epic["waits"] if wait["epic"] == prd}
    for name, doc in answer["above"].items():
        entry = {}
        if name in once:
            entry = {"behind_of": doc["behind_of"], "step": once[name]["step"], "epics": once[name]["epics"]}
        elif doc["behind"] == "yes" and name not in alone:
            entry = {"behind_of": doc["behind_of"], "step": doc["step"]}
        copies = doc["copies"] if entry else [copy for copy in doc["copies"] if copy["is"] == "notes"]
        out += [{"document": name, **entry, "accepted": doc["accepted"], "copies": copies, "notes": doc["notes"]}] if entry or copies or doc["accepted"] or doc["notes"] else []
    return out


def row(key, epic, held, owner, above, follow, goal):
    """An Epic in one of the lists. epic: that of the answer; held: its Held; above: whether its next step stands above the lists; follow: its open follow-ups; goal: whether its goal is shown."""
    there, waits = documents(epic), epic["waits"]
    told = [*waits, *(wait for need in epic["needs"] for wait in need["waits"])]
    builds = not above and (epic["next"] or {}).get("run", "").startswith("/dev-workflows:implement ")
    return {
        "key": key, "title": epic["title"], "step": stands(epic), "repo": repository(held["target"]), "owner": quote(owner[0]), "owner_from": owner[1], "tracker": quote(held["workitem_key"]),
        "goal": quote(held["goal"], 260) if goal else None, "needs": [{**need, "waits": [wait for wait in need["waits"] if wait not in waits]} for need in epic["needs"]],
        "next": None if above else epic["next"], "above": above or None, "then": epic["then"],
        "waits": [] if above else waits, "implement_waits": [wait for wait in epic["implement_waits"] if wait not in told],
        "behind": [{**name, "behind_of": doc["behind_of"], "step": doc["step"]} for name, doc in there if doc["behind"] == "yes"],
        "copies": [{**name, **copy} for name, doc in there for copy in doc["copies"]],
        "questions": (epic["documents"]["specification"]["questions"] or None) if builds else None,
        "accepted": [{**name, "answers": doc["accepted"]} for name, doc in there if doc["accepted"]],
        "changed_waits": epic["changed_waits"], "notes": epic["notes"], "follow_ups": follow}


def still_to_say(key, epic):
    """What is said below the lists of an Epic in none of them, None for nothing: notes that are not merged, an epic.md that is a change of the user, a document that is behind, as of an Epic without
    code, which needs no command for it, an answer by which alone a document is up to date, and which keys it waits for since, or no more."""
    copies = [{**name, **copy} for name, doc in documents(epic) for copy in doc["copies"] if copy["is"] in ("notes", "change of the user")]
    changed = {name: held for name, held in (epic["changed_waits"] or {}).items() if name != "worded" and held}
    accepted = [{**name, "answers": doc["accepted"]} for name, doc in documents(epic) if doc["accepted"]]
    behind = [{**name, "behind_of": doc["behind_of"]} for name, doc in documents(epic) if doc["behind"] == "yes"]
    return {"key": key, "title": epic["title"], "copies": copies, "behind": behind, "accepted": accepted, "changed_waits": changed} if copies or behind or accepted or changed else None


def follow_ups(text, first):
    """How many follow-ups are open, and the <first> of them; None for none."""
    items = re.findall(r"(?ms)^[-*] \[ \] (.*?)(?=^[-*] |\Z)", text)
    return {"open": len(items), "first": [N.quoted(item, 210) for item in items[:first]]} if items else None


def report(reading, who):
    """What the report says for <who>. The program answers twice from one reading: about the whole PRD, and, once the owners are known, about the Epics that the report is for."""
    place, every = reading.place, reading.answer()
    root, prd, epics = place["root"], every["read"]["prd"], every["epics"]
    begun = {key: [change for change in held["changed_on"] if change["branch"].startswith(KINDS) and not change["held_before"] and change["name"]] for key, held in reading.epics.items()}
    worked, everybody = authors(place, {held["folder"]: key for key, held in reading.epics.items()})
    user = said(N.git(root, "config", "user.name") or ""), (N.git(root, "config", "user.email") or "").strip()
    everybody |= {(change["name"], change["email"]) for changes in begun.values() for change in changes} | ({user} if user[0] else set())
    person = people(everybody)
    me, low = person.get(user, ""), who.lower()
    if low == "me" and not me:
        raise Stop("NO_NAME", "git has no user.name in the specs repository, so this run cannot tell which Epics are yours. Name the person: /workflows-core:epic-report %s <name>." % prd)
    owner = {key: owner_of(held, begun[key], worked[key], person) for key, held in reading.epics.items()}
    pick = {"team": lambda name: True, "unassigned": lambda name: not name, "me": lambda name: name.lower() in (me.lower(), user[0].lower())}.get(low, lambda name: low in name.lower())
    full = {key for key, (name, _) in owner.items() if pick(name or "")}
    active = [key for key, epic in epics.items() if epic["status"] != "taken over"]

    answer = reading.answer(full)
    above = above_the_lists(answer, prd)
    held_up = {key for entry in above for key in entry.get("epics", ())}
    lists, below = {"start": [], "wait": [], "built": []}, []
    first = 2 if len(full) > MANY else 5
    for key in answer["order"]:
        epic = answer["epics"][key]
        if key not in full:
            continue
        follow = follow_ups(reading.text(key, "follow-ups.md"), first)
        if epic["settled"]:
            where = "built" if epic["done"] and follow else None
        else:  # a next step that is a command for the Epic itself leaves it nothing to wait for
            where = "built" if epic["built"] == "yes" else "start" if epic["next"] and not epic["waits"] else "wait"
        if where:
            lists[where].append(row(key, epic, reading.epics[key], owner[key], key in held_up, follow, low not in ("team", "unassigned")))
        else:
            below.append(still_to_say(key, epic))

    asks, more, lost, twice = requests(reading, epics, full)
    own = [("%s say that they took over %s: what is asked of it is told under %s." % (" and ".join(ks), old, ks[-1]), []) for old, ks in sorted(twice.items())]
    own += [(LEFT_OUT, [quote(folder, N.LINE)]) for folder in left_out(reading, every["notes"])]
    own += [(CUT_OFF, [])] if (N.git(root, "rev-parse", "--is-shallow-repository") or "").strip() == "true" else []
    named = lambda key: {"key": key, "title": epics[key]["title"]}
    mine = {key: epic for key, epic in answer["epics"].items() if key in full}
    on = {key: [way["on"] for way in epics[key]["depends"]] for key in active}
    out = {
        "prd": prd, "for": who, "me": quote(me), "default_branch": every["read"]["ref"], "notes": [*every["notes"], *({"repo": "specs", "why": why, "names": names} for why, names in own)],
        "counts": {"epics": len(full.intersection(active)), "done": sum(epic.get("done", False) for epic in mine.values()), "can_start": len(lists["start"])},
        "above": above, "shared": answer["shared"], "circles": answer["circles"], **lists, "below": [entry for entry in below if entry],
        "settled": {"without_code": [{**named(key), "notes": epic["notes"]} for key, epic in mine.items() if epic["status"] == "without code" and epic["settled"]],
                    "taken_over": [{**named(key), "by": epic["by"]} for key, epic in mine.items() if epic["status"] == "taken over"]},
        "points": [{name: point[name] for name in SHOWN} for point in answer["points"] if point["case"] != "no Epic"],
        "without_epic": {"cause": next((point["cause"] for point in answer["points"] if point["case"] == "no Epic"), None), **answer["without_epic"]},
        "asks": asks, "asks_more": more, "asks_nobody": lost,
        "owners": [{"name": quote(name), "epics": n} for name, n in collections.Counter(owner[key][0] for key in active).most_common()],
        "unowned": [{**named(key), "step": stands(epics[key]), "next": epics[key]["next"], "repo": repository(reading.epics[key]["target"]), "goal": quote(reading.epics[key]["goal"], 260),
                     "depends_on": [other for other in on[key] if other in full], "needed_by": [other for other in active if other in full and key in on[other]]}
                    for key in every["order"] if key not in full and not owner[key][0] and not epics[key]["settled"]]}
    return {name: lean(value) for name, value in out.items()}


def collect(specs, repos, key, who, fetching=True):
    """The report on the PRD <key>. A Stop says why there is none."""
    if not specs:
        raise Stop("NO_SPECS", "SPECS_PATH is not set. Set it to your specs repository, then run this command again.")
    if not os.path.isdir(specs) or not N.R._under_git(specs):  # the program reads a plain folder too, in which nothing says whose an Epic is or what is merged
        raise Stop("NO_SPECS", "SPECS_PATH names no git repository: %s." % said(specs))
    reading = N.load(specs, repos, prd=key, fetching=fetching)
    with reading.in_time():
        return report(reading, who)


def line(why, key):
    """The one line of a Stop. <key>: the one that was typed, which stands where the program speaks of a flag that nobody typed."""
    words = str(why).replace("the key of --prd", "the key " + key)
    words = words[:1].upper() + words[1:] + ("" if words.endswith(".") else ".")
    above = re.search(r" is an Epic of (%s)\b" % S.KEY, words)  # the PRD of a key that is an Epic's, where the program names it
    after = AFTER.get(why.why) if why.why != "EPIC" or above else None
    return " ".join(["EPIC_REPORT_%s:" % why.why, words, *([after.replace("<KEY>", key).replace("<PRD>", above[1] if above else "")] if after else [])])


def selftest():
    failures, ran, tick = [], [0], itertools.count(1)

    def check(ok, what, got=None):
        ran[0] += 1
        if not ok:
            failures.append(what if got is None else "%s: %r" % (what, got))

    def same(got, want, what):
        check(got == want, what, got)

    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", LC_ALL="C")
    ANA, BEA, BEA2, CEM = ("Ana Ruiz", "ana@example.invalid"), ("bea", "bea@example.invalid"), ("Bea Holm", "bea@example.invalid"), ("Cem Aksu", "cem@example.invalid")

    def run(root, *args, who=ANA):
        """What git printed; each call is made a minute after the one before it."""
        hours, minute = divmod(next(tick), 60)
        at = "2026-01-%02dT%02d:%02d:00Z" % (1 + hours // 24, hours % 24, minute)  # all of them before the February of the records
        as_who = {"GIT_AUTHOR_NAME": who[0], "GIT_AUTHOR_EMAIL": who[1], "GIT_COMMITTER_NAME": who[0], "GIT_COMMITTER_EMAIL": who[1], "GIT_AUTHOR_DATE": at, "GIT_COMMITTER_DATE": at}
        return subprocess.run(["git", "-C", root, *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=dict(env, **as_who)).stdout.decode().strip()

    def a_clone(path, name="Ana Ruiz", address="ana@example.invalid"):
        """A clone with an origin of its own beside it."""
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", path + ".git"], check=True, env=env)
        subprocess.run(["git", "init", "-q", "-b", "main", path], check=True, env=env)
        for k, v in (("user.name", name), ("user.email", address), ("commit.gpgsign", "false"), ("maintenance.auto", "false"), ("core.autocrlf", "false"), ("remote.origin.url", path + ".git"),
                     ("remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*")):
            run(path, "config", k, v)
        return path

    def write(root, files):
        for rel, body in files.items():
            path = os.path.join(root, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)

    def commit(root, files, message="c", push="main", **kw):
        write(root, files)
        run(root, "add", "-A")
        run(root, "commit", "-q", "--allow-empty", "-m", message, **kw)
        if push:
            run(root, "push", "-q", "origin", "HEAD:refs/heads/" + push)
        return run(root, "rev-parse", "HEAD")

    def on_a_branch(root, branch, files, **kw):
        """A commit on a branch that is cut from main and pushed; the clone stands on main again afterwards."""
        run(root, "checkout", "-q", "-b", branch, "main")
        commit(root, files, push=branch, **kw)
        run(root, "checkout", "-q", "main")

    HOME, NOTE = "specifications/PRD-ACME-1-shop/", "\n## Engineering review\n\n- [ ] Is a page enough?\n"
    folder, key = lambda n: HOME + "EPIC-ACME-1-%s-x/" % n, lambda n: "ACME-1-" + n
    Q = lambda text: {"quoted": text}
    runs = lambda name, *keys: {"run": " ".join([name, *keys])}

    def sources(*ups):
        """The record of what a document was built from: each (path, blob)."""
        return "upstreams:%s\n" % "".join("\n  - path: %s\n    blob: %s\n    version: null" % up for up in ups) if ups else "upstreams: []\n"

    def prd(cart="The cart opens."):
        return "---\nkind: prd\nkey: ACME-1\n---\n\n# Shop\n\n## User Stories\n\n### [US#1] Buy\n\nAs a user, I want to buy, so that I have it.\n\n- [AC#1] %s\n- [AC#2] A card pays.\n" % cart

    def epic(n, *head, needs="- No other Epic of this PRD.", title="Orders", goal="A goal.", ups=(), repo="shop-api"):
        """An epic.md that covers everything but [AC#2]. head: more lines of its head; needs: what stands under its Dependencies."""
        return "---\nkind: epic\nkey: ACME-1-%s\ntarget: %s\n%s%s---\n\n# %s\n\n## Goal\n\n%s\n\n## Dependencies\n\n%s\n\n## Covers\n\n- [US#1]\n- [AC#1]\n" % (
            n, repo, sources(*ups), "".join(more + "\n" for more in head), title, goal, needs)

    def spec(n, words="One", ups=(), head="", asks=0, below=""):
        return "---\nkind: specification\nkey: ACME-1-%s\n%s%s---\n\n# Specification\n\n- **Version**: 1\n\n## Scope\n\n- %s for each order\n%s%s" % (
            n, sources(*ups), head, words, "\n### Open questions\n\n%s" % ("- [ ] Which one?\n" * asks) if asks else "", below)

    def design(n):
        return "---\nkind: design\nkey: ACME-1-%s\n%s---\n\n# Design\n\n- **Repos**: shop-api\n- **Version**: 1\n\n## Interfaces / contracts\n\n- One call\n" % (n, sources())

    def built(commit, branch="main", repo="shop-api"):
        return "# Implementation\n\n## 2026-02-01 \u2014 /implement\n- repo:    %s\n  branch:  %s\n  base:    main\n  commit:  %s\n  pushed:  true\n  at:      2026-02-01T10:00:00Z\n" % (repo, branch, commit)

    def checked(n):
        return "---\nkind: conformance-record\nkey: ACME-1-%s\n---\n\n# Conformance: ACME-1-%s\n\n- **Run:** Epic \u2014 role `dev` \u2014 2026-02-02\n- **At:** 2026-02-02T00:00:00Z\n- **Verdicts:** 3 satisfied \u00b7 0 partial \u00b7 0 missing \u00b7 0 contradicts\n" % (n, n)

    def done(n, commit, **kw):
        """The documents of an Epic that is built, checked and merged, by a commit of the default branch of the code."""
        return {folder(n) + "specification.md": spec(n, **kw), folder(n) + "design.md": design(n), folder(n) + "implementation.md": built(commit), folder(n) + "_conformance.md": checked(n)}

    def ask(who="team", prd="ACME-1", specs="", repos="", **kw):
        """The report, or the one line of the stop in its place."""
        try:
            return collect(specs, repos, prd, who, **kw)
        except Stop as why:
            return line(why, prd)

    def rows(o, *names):
        """{an Epic by its last number: its row} of the lists <names>, of all three without any."""
        return {one["key"][-2:]: one for name in names or ("start", "wait", "built") for one in o[name]}

    def listed(o):
        return [list(rows(o, name)) for name in ("start", "wait", "built")]

    def finished(text):
        """An epic.md with the mark by which the run that wrote it says that it got to its end."""
        return text.replace("\n---\n", "\nfinished: %s\n---\n" % L.fingerprint(text), 1)

    def source(root, path):
        """(the path, the blob) of a document as the commit that the clone stands on holds it."""
        return path, run(root, "rev-parse", "HEAD:" + path)

    def built_in(n, sha, repo, branch="main", **kw):
        """The documents of an Epic whose code is in the repository <repo>, built and checked."""
        return {folder(n) + "specification.md": spec(n, **kw), folder(n) + "design.md": design(n).replace("shop-api", repo), folder(n) + "implementation.md": built(sha, branch, repo),
                folder(n) + "_conformance.md": checked(n)}

    def below_of(o):
        """{an Epic by its last number: its entry below the lists}."""
        return {one["key"][-2:]: one for one in o["below"]}

    def commands(value):
        """Each command that a report holds, wherever it stands."""
        if isinstance(value, dict):
            yield from [value["run"]] if "run" in value else ()
        for one in value.values() if isinstance(value, dict) else value if isinstance(value, list) else ():
            yield from commands(one)

    def waits_of(one):
        """Each wait that a row says: its own, those of its commands, and what building waits for beyond them."""
        return [*one.get("waits", ()), *(wait for need in one.get("needs", ()) for wait in need.get("waits", ())), *one.get("implement_waits", ())]

    def parts(value):
        """Each value in a value, as a text that can be compared."""
        yield json.dumps(value, sort_keys=True)
        for one in value.values() if isinstance(value, dict) else value if isinstance(value, list) else ():
            yield from parts(one)

    def added(o, specs):
        """Each step, reason, wait and command of a report that the program's own answer does not hold, read with a fetch as the report was."""
        held = set(parts(lean(N.load(specs, "", prd="ACME-1").answer())))
        said_ = []
        for one in [*rows(o).values(), *o["unowned"], *o["above"]]:
            said_ += [one.get("next"), one.get("then"), one.get("step"), *one.get("waits", ()), *one.get("implement_waits", ()), *(late["step"] for late in one.get("behind", ()) if "step" in late)]
            for need in one.get("needs", ()):
                said_ += [need["run"], *need["why"], *need.get("waits", ())]
        said_ += [*o["circles"], *(point.get("step") for point in o["points"]), *(one.get("step") for one in o["without_epic"].get("requirements", ()))]
        said_ += o["shared"] if o["for"] == "team" else []  # for one person the command holds their keys alone
        return [one for one in said_ if one is not None and json.dumps(one, sort_keys=True) not in held]

    with tempfile.TemporaryDirectory() as tmp:
        tmp = os.path.realpath(tmp)
        place = lambda name: a_clone(os.path.join(tmp, name))
        code, specs = place("shop"), place("specs")
        run(code, "config", "remote.origin.url", os.path.join(tmp, "shop-api.git"))
        os.rename(code + ".git", os.path.join(tmp, "shop-api.git"))
        commit(code, {"a": "1"}, "chore: begin")
        landed, six = commit(code, {"a": "2"}, "feat: x [ACME-1-01]"), commit(code, {"a": "3"}, "feat: w [ACME-1-06]")
        run(code, "checkout", "-q", "-b", "feat/y")
        loose = commit(code, {"b": "1"}, "feat: y [ACME-1-05]", push="feat/y")
        run(code, "checkout", "-q", "main")

        # one Epic of each kind: 01 done, 02 to 04 on the way, 05 not merged, 06 not checked, 07 without code, 08 took 09 over, 10 a draft on a branch, 11 with a specification on one
        commit(specs, {HOME + "prd.md": prd(), HOME + "drafts/epic.md": "# No key\n", HOME + "revisions/epic.md": epic("03"), **{folder(n) + "epic.md": epic(n) for n in ("01", "05", "06", "09", "11")},
                       HOME + "_coverage.md": "# Requirement coverage\n\n| Req | Type | Text (short) | Covered by | Status |\n|---|---|---|---|---|\n| [AC#2] | criterion | A card pays | to add by refining [[ACME-1-03]] | \u274c gap |\n",
                       folder("02") + "epic.md": epic("02", "assignee: Cem Aksu  # since May", "workitem_key: \"T-17\"", title="The cart"), folder("03") + "epic.md": epic("03", needs="- [[ACME-1-02]]: the cart"),
                       folder("04") + "epic.md": epic("04", needs="- [[ACME-1-01]]: the page"), folder("07") + "epic.md": epic("07", "code: none", goal="It waits for [[ACME-1-04]]."),
                       folder("08") + "epic.md": epic("08", "took_over: [ACME-1-09]"),
                       "specifications/PRD-ACME-2-other/prd.md": "---\nkind: prd\nkey: ACME-2\n---\n\n# Other\n", "specifications/PRD-ACME-9-idea/idea.md": "x"})
        commit(specs, {**done("01", landed), folder("02") + "specification.md": spec("02", asks=1), folder("05") + "specification.md": spec("05"), folder("05") + "design.md": design("05"),
                       folder("05") + "implementation.md": built(loose, "feat/y"), folder("05") + "_conformance.md": checked("05"), folder("06") + "specification.md": spec("06"), folder("06") + "design.md": design("06"),
                       folder("06") + "implementation.md": built(six), folder("06") + "follow-ups.md": "- [ ] One more\n- [x] Settled\n"})
        commit(specs, {folder("03") + "specification.md": spec("03")}, who=BEA)
        commit(specs, {folder("04") + "specification.md": spec("04", asks=1), folder("04") + "design.md": design("04")}, who=BEA2)
        on_a_branch(specs, "epics/ACME-1-10", {folder("10") + "epic.md": epic("10", title="A till")}, who=BEA2)
        on_a_branch(specs, "spec/ACME-1-11", {folder("11") + "specification.md": spec("11")}, who=BEA2)
        other = os.path.join(tmp, "elsewhere")  # another computer
        subprocess.run(["git", "clone", "-q", specs + ".git", other], check=True, env=env)
        run(other, "config", "maintenance.auto", "false")
        on_a_branch(other, "design/deleted", {folder("08") + "design.md": design("08")}, who=BEA2)
        run(specs, "fetch", "-q", "origin")
        run(specs + ".git", "branch", "-D", "design/deleted")
        write(specs, {"mine.txt": "not committed"})
        state = lambda: [run(specs, *call) for call in (("status", "--porcelain"), ("rev-parse", "HEAD"), ("symbolic-ref", "HEAD"), ("for-each-ref", "refs/heads"), ("stash", "list"))]
        before = state()

        o = ask(specs=specs)
        check(isinstance(o, dict), "it runs", o if isinstance(o, str) else None)
        same(listed(o), [["02", "04", "08"], ["03", "10", "11"], ["05", "06"]], "the three lists, each in the order of the program")
        same(o["counts"], {"epics": 10, "done": 1, "can_start": 3}, "how many, how many are done, and how many can start")
        got = rows(o)
        same({n: (one["step"], one.get("next"), one.get("owner"), one.get("owner_from")) for n, one in got.items()}, {
            "02": ("specified", runs("/product-workflows:update-spec", key("02")), Q("Cem Aksu"), "assignee"), "03": ("specified", None, Q("Bea Holm"), "who wrote its documents"),
            "04": ("designed", runs("/dev-workflows:implement", key("04")), Q("Bea Holm"), "who wrote its documents"), "08": ("drafted", runs("/product-workflows:specify", key("08")), None, None),
            "05": ("checked, code not merged", {"merge": Q("feat/y"), "in": Q("shop-api")}, Q("Ana Ruiz"), "who wrote its documents"), "06": ("code merged, not checked", runs("/dev-workflows:conformance", key("06")), Q("Ana Ruiz"), "who wrote its documents"),
            "10": ("not written", {"do": N.TO_SETTLE, "name": Q("epics/ACME-1-10")}, None, None), "11": ("specified", {"merge": Q("spec/ACME-1-11"), "in": "specs"}, Q("Bea Holm"), "an open branch")}, "where each Epic stands, its next step, and its owner")
        same((got["02"]["title"], got["02"]["repo"], got["02"]["tracker"], got["02"]["needs"]), (Q("The cart"), Q("shop-api"), Q("T-17"), [
            {**runs("/product-workflows:update-spec", key("02")), "why": ["Its specification has an open question."]}, {**runs("/dev-workflows:design", key("02")), "why": ["It has no design."]}]), "a row: the title, the repository, the ID in a tracker, and each command with its reason")
        same([(wait["for"], wait["epic"], wait["merge"], wait["step"]) for name in ("waits", "implement_waits") for wait in got["03"][name]],
             [("design", key("02"), False, runs("/product-workflows:update-spec", key("02"))), ("code", key("02"), True, runs("/product-workflows:update-spec", key("02")))],
             "U02/AC10/TC02: what it waits for now, a design that does not have to be merged, and what building it waits for beyond that, code that does")
        same([(wait["for"], wait["merge"]) for wait in got["11"]["waits"]], [("branch", True)], "U02/AC15/TC03: only a merge is missing, so it has to wait with the branch")
        check("needs" not in got["11"] and "11" in rows(o, "wait"), "U02/AC15/TC03: and it needs no command", got["11"])
        check("06" in rows(o, "built"), "U02/AC15/TC05: a built Epic that nobody has checked is under Built", listed(o))
        check("01" not in got, "U01/AC35/TC02: a done Epic with nothing left stands in no list", listed(o))
        same((got["10"]["title"], got["10"]["step"], got["10"]["next"]), (Q("A till"), "not written", {"do": N.TO_SETTLE, "name": Q("epics/ACME-1-10")}), "U01/AC35/TC03: no finished epic.md: not written, and the branch to merge or settle")
        same(o["above"], [], "U04/AC09/TC02: no document of the PRD is named")
        same(got["03"]["needs"], [{**runs("/dev-workflows:design", key("03")), "why": ["It has no design."]}], "what the row says that it waits for does not stand at the command again")
        same((got["04"].get("questions"), got["02"].get("questions")), (1, None), "open questions of a specification, where the next step builds")
        same(got["11"]["copies"], [{"document": "specification", "branch": Q("spec/ACME-1-11"), "by": Q("Bea Holm"), "on": "server", "is": "waits"}], "a branch on which a document waits, and who committed last to it")
        same((got["10"]["title"], got["10"]["copies"][0]["is"]), (Q("A till"), "unfinished"), "an Epic that is not written yet")
        same(got["06"]["follow_ups"], {"open": 1, "first": [Q("One more")]}, "what is still to do")
        check("copies" not in got["08"], "a branch that origin has deleted counts for nothing", got["08"])
        same(o["settled"], {"without_code": [{"key": key("07"), "title": Q("Orders")}], "taken_over": [{"key": key("09"), "title": Q("Orders"), "by": key("08")}]}, "U02/AC12/TC01: the Epics that need nothing, by the two reasons")
        same((o["points"], o["above"], o["below"], o["shared"], o["circles"], o["unowned"]), ([],) * 6, "nothing is open, and nothing stands above or below the lists")
        same((o["without_epic"].get("cause"), [(row_["id"], row_["planned_for"], row_["step"]) for row_ in o["without_epic"]["requirements"]]), ("No merged epic.md covers it.", [("[AC#2]", key("03"), runs("/product-workflows:epics", key("03")))]), "a requirement that no Epic covers")
        same(o["notes"], [{"repo": "specs", "why": LEFT_OUT, "names": [Q(HOME + "drafts")]}], "a folder with an epic.md that is no Epic's is named, and a copy in revisions/ is none")
        same((o["owners"], o["me"], o["default_branch"]), ([{"name": Q("Ana Ruiz"), "epics": 3}, {"name": Q("Bea Holm"), "epics": 3}, {"epics": 3}, {"name": Q("Cem Aksu"), "epics": 1}], Q("Ana Ruiz"), Q("origin/main")), "one person under two names is one")
        same((o["asks"], o["asks_more"], o["asks_nobody"]), ([], 0, []), "nobody asks anything")
        check("@" not in json.dumps(o) and tmp not in json.dumps(o), "no address is written")
        check("goal" not in got["02"], "the goal stands in a report for one person alone")
        same(state(), before, "the checkout, its branches and its stashes are as they were")
        check(run(specs, "for-each-ref", "--format=%(refname)", "refs/remotes/origin/design/deleted") != "", "no ref is removed")
        same(added(o, specs), [], "U01/AC15/TC01: each step, reason, wait and command stands in the program's answer")

        o = ask("bea", specs=specs)
        same((listed(o), o["counts"], rows(o)["03"]["goal"]), ([["04"], ["03", "11"], []], {"epics": 3, "done": 0, "can_start": 1}, Q("A goal.")), "a person, by a part of the name")
        same([one["key"] for one in o["unowned"]], [key("08"), key("10")], "the Epics that nobody owns, less those that are settled")
        same(added(o, specs), [], "and nothing is added there either")
        o = ask("me", specs=specs)
        same((listed(o), o["counts"], o["settled"], o["below"]), ([[], [], ["05", "06"]], {"epics": 3, "done": 1, "can_start": 0}, {}, []), "me: a done Epic is counted, and stands in no list")
        o = ask("unassigned", specs=specs)
        same((listed(o), o["counts"]["epics"], o["unowned"], [one["key"] for one in o["settled"]["taken_over"]]), ([["08"], ["10"], []], 3, [], [key("09")]), "nobody's")
        o = ask("nobody of this name", specs=specs)
        same((listed(o), o["counts"], len(o["owners"])), ([[], [], []], {"epics": 0, "done": 0, "can_start": 0}, 4), "a name that owns nothing: whom to name in its place is there")
        run(specs, "config", "user.name", "Cem Aksu")
        run(specs, "config", "user.email", "cem@example.invalid")
        same(list(rows(ask("me", specs=specs))), ["02"], "me, by an assignee's name alone")
        run(specs, "config", "user.name", "")
        check(ask("me", specs=specs).startswith("EPIC_REPORT_NO_NAME: Git has no user.name"), "me, whom git does not know")
        run(specs, "config", "user.name", "Ana Ruiz")

        # a commit made elsewhere arrives, and with --no-fetch it does not
        commit(other, {folder("03") + "design.md": design("03")}, who=BEA2)
        same([rows(ask(specs=specs, **how))["03"]["step"] for how in ({"fetching": False}, {})], ["specified", "designed"], "without a fetch as fetched last, and with one as origin has it")
        old = int(N.time.time()) - 3 * 86400  # the last fetch is three days old
        os.utime(os.path.join(specs, ".git", "FETCH_HEAD"), (old, old))
        os.rename(specs + ".git", os.path.join(tmp, "away.git"))
        o, stop = ask(specs=specs), ask(prd="ACME-7", specs=specs)
        same((o["notes"][0]["repo"], o["notes"][0]["why"], o["notes"][0].get("last_fetch")), ("specs", N.NOT_FETCHED, N._stamp(old)), "origin away: said ahead of all else, with the time of the last fetch")
        check(stop.startswith("EPIC_REPORT_NOT_FOUND: No PRD ACME-7 was found") and "fetched last at %s." % N._stamp(old) in stop and "\n" not in stop,
              "U01/AC20/TC04: not found and not fetched: one line, with the time of the last fetch three days ago", stop)
        kept, N.Reading.left = N.Reading.left, lambda self: 0
        try:
            stop = ask(specs=specs)
        finally:
            N.Reading.left = kept
        check(stop.startswith("EPIC_REPORT_NO_ANSWER: ") and stop.endswith("fetched last at %s." % N._stamp(old)), "U01/AC20: the same where the time ends in the report's own work", stop)
        os.rename(os.path.join(tmp, "away.git"), specs + ".git")

        # the stops
        plain = os.path.join(tmp, "plain")
        write(plain, {HOME + "prd.md": prd(), folder("01") + "epic.md": epic("01")})
        for what, how, want in (("an Epic's key", {"prd": key("03")}, "EPIC_REPORT_EPIC: No PRD of the specs has the key ACME-1-03: ACME-1-03 is an Epic of ACME-1. The report is about a whole PRD: /workflows-core:epic-report ACME-1"), ("U01/AC20/TC01: a key that nobody has", {"prd": "ACME-99"}, "EPIC_REPORT_NOT_FOUND: No PRD ACME-99 was found"),
                                ("an idea without a PRD", {"prd": "ACME-9"}, "EPIC_REPORT_NOT_FOUND:"), ("U01/AC20/TC02: a PRD without Epics", {"prd": "ACME-2"}, "EPIC_REPORT_NO_EPICS: ACME-2 has no Epic yet. /product-workflows:epics ACME-2 drafts them."),
                                ("no specs path", {"specs": ""}, "EPIC_REPORT_NO_SPECS: SPECS_PATH is not set."), ("U01/AC20/TC03: a folder that is no repository", {"specs": plain}, "EPIC_REPORT_NO_SPECS: SPECS_PATH names no git"),
                                ("one that does not hold the PRD either", {"specs": plain, "prd": "ACME-7"}, "EPIC_REPORT_NO_SPECS: SPECS_PATH names no git"), ("a path that is not there", {"specs": tmp + "/none"}, "EPIC_REPORT_NO_SPECS: SPECS_PATH names no git")):
            got = ask(**{"specs": specs, **how})
            check(isinstance(got, str) and got.startswith(want) and "\n" not in got, what, got if isinstance(got, str) else "it ran")
        root = place("twice")
        commit(root, {"specifications/PRD-ACME-1-%s/prd.md" % name: prd() for name in ("shop", "store")})
        same(ask(specs=root), "EPIC_REPORT_AMBIGUOUS: More than one PRD has the key ACME-1.", "two PRDs with one key: the key that was typed")
        for what, place_, name, value in (("U01/AC20/TC05: the program does not end", N, "WHOLE", 0), ("its time is over before the report's own work", N.Reading, "left", lambda self: 0)):
            kept = getattr(place_, name)
            setattr(place_, name, value)
            try:
                got = ask(specs=specs, fetching=False)
            finally:
                setattr(place_, name, kept)
            check(isinstance(got, str) and got.startswith("EPIC_REPORT_NO_ANSWER: "), what, got if isinstance(got, str) else "it ran")
        same(people({("a", "x@e"), ("Ann B", "x@e"), ("Ann B", "y@e"), ("c", "z@e"), ("d@e", "d@e")}),
             {("a", "x@e"): "Ann B", ("Ann B", "x@e"): "Ann B", ("Ann B", "y@e"): "Ann B", ("c", "z@e"): "c", ("d@e", "d@e"): "d"}, "one person's names")
        same([(repository(target) or Q(None))["quoted"] for target in ("shop-api", "shop:.github/workflows", "https://t:p@h.example/o/shop.git", "git@h.example:o/shop", None)], ["shop-api", "shop:.github/workflows", "shop", "shop", None], "the repository of an Epic, never by its address")

        # one document that holds several Epics up is said once above the lists, and in the row where it holds up one
        def moved(name, ard):
            """A PRD that has changed since the epic.md of three of its four Epics, and its ARD if it has one, were built from it."""
            root, up = place(name), HOME + "prd.md"
            commit(root, {up: prd()})
            ups = (up, run(root, "rev-parse", "HEAD:" + up)),
            files = {folder(n) + "epic.md": epic(n, "assignee: " + who, ups=ups if n != "04" else ()) for n, who in (("01", "Ana Ruiz"), ("02", "Bea Holm"), ("03", "Bea Holm"), ("04", "Cem Aksu"))}
            text = "---\nkind: ard\nkey: ACME-1\n%s---\n\n# Shop: architecture\n\n## Decisions\n\n### [AD#1]: One cart\n\n- **Rule**: There is one cart.\n" % sources(*ups)
            commit(root, {**files, **({HOME + "ard.md": text} if ard else {})})
            return root, text, lambda: commit(root, {up: prd("The cart opens at once.")})
        root, text, change = moved("arch", True)
        on_a_branch(root, "ard/notes", {HOME + "ard.md": text + NOTE}, who=BEA2)
        note = [{"branch": Q("ard/notes"), "by": Q("Bea Holm"), "on": "server", "is": "notes"}]
        same(ask(specs=root)["above"], [{"document": "ard", "copies": note}], "U01/AC33/TC07: notes on the ARD of the PRD stand above the lists, also where it is not behind")
        change()
        revise, behind = runs("/product-workflows:create-ard", "ACME-1"), [{"of": "ACME-1", "document": "prd"}]
        o = ask(specs=root)
        same(o["above"], [{"document": "ard", "behind_of": behind, "step": revise, "epics": [key("01"), key("02"), key("03")], "copies": note}], "U04/AC05/TC01: one ARD holds up three Epics")
        same((listed(o), [(one["above"], one["then"], "next" in one, "waits" in one) for one in o["wait"]]), ([["04"], ["01", "02", "03"], []], [(True, runs("/product-workflows:epics", key(n)), False, False) for n in ("01", "02", "03")]),
             "U04/AC05/TC03: their rows have the step that follows")
        same([(late["document"], late["behind_of"], late["step"]) for late in rows(o)["01"]["behind"]], [("epic.md", behind, runs("/product-workflows:epics", key("01")))], "and what is behind what")
        same(added(o, root), [], "nothing is added")
        o = ask("ana", specs=root)
        same((o["above"], rows(o)["01"]["next"], [(wait["for"], wait["epic"], wait["document"]) for wait in rows(o)["01"]["waits"]]), ([{"document": "ard", "copies": note}], revise, [("document", "ACME-1", "ard")]), "U04/AC05/TC05: one Epic alone: in its row")
        check("01" in rows(o, "wait"), "U02/AC15/TC08: a command for the PRD is no start for an Epic, which has to wait with the ARD", listed(o))
        o = ask("cem", specs=root)
        same((o["above"], listed(o)), ([{"document": "ard", "behind_of": behind, "step": revise, "copies": note}], [["04"], [], []]), "an ARD that is the next step of no Epic of the report")
        on_a_branch(root, "spec/ACME-1-02", {folder("02") + "specification.md": spec("02")}, who=BEA2)
        o = ask(specs=root)
        same(([entry.get("epics") for entry in o["above"]], rows(o)["02"]["next"], "above" in rows(o)["02"]), ([[key("01"), key("03")]], {"merge": Q("spec/ACME-1-02"), "in": "specs"}, False),
             "U04/AC05/TC04: another step comes first for one of them: the entry holds the other two, and its row the merge")
        root, _, change = moved("sources", False)
        change()
        o = ask(specs=root)
        same((o["shared"], listed(o), o["above"]), ([{**runs("/product-workflows:epics", key("01"), key("02"), key("03")), "epics": [key("01"), key("02"), key("03")]}], [["01", "02", "03", "04"], [], []], []), "U01/AC30/TC01 and TC03: one command for three Epics, without the one of which nothing is behind")
        same([ask(who, specs=root)["shared"] for who in ("bea", "ana")], [[{**runs("/product-workflows:epics", key("02"), key("03")), "epics": [key("02"), key("03")]}], []],
             "U01/AC30/TC02: for a person their own Epics alone, and none for one Epic")
        same(added(o, root), [], "U01/AC15/TC01: and the one command stands in the program's answer")

        # an answer about a document of the PRD that names a version which never was
        root, _, change = moved("answer", True)
        ups = [source(root, HOME + name) for name in ("prd.md", "ard.md")]
        commit(root, {HOME + "specification.md": "---\nkind: specification\nkey: ACME-1\n%saccepted:\n  - path: %sprd.md\n    blob: %s\n---\n\n# Specification\n\n## Scope\n\n- One cart\n" % (sources(*ups), HOME, "e" * 40)})
        change()
        void = "An answer in its specification accepts a version of the PRD for its ARD that the default branch did not come to after the one from which that was built, so it counts for nothing."
        same([[(entry["document"], "step" in entry, entry.get("notes")) for entry in ask(who, specs=root)["above"]] for who in ("team", "ana")],
             [[("ard", True, [void]), ("specification", True, None)], [("ard", False, [void]), ("specification", True, None)]],
             "[DT#11]: an answer for the ARD of the PRD that counts for nothing is named above the lists, also where the row of one Epic has the step")

        # specs in a folder of a larger repository, with two folders that have one key; and a clone without an origin
        root = place("large")
        under = lambda files: {"docs/" + path: text for path, text in files.items()}
        commit(root, under({HOME + "prd.md": prd(), HOME + "drafts/epic.md": "# No key\n", folder("01") + "epic.md": epic("01"), folder("01") + "follow-ups.md": "- [ ] One more\n",
                            folder("02") + "epic.md": epic("02"), HOME + "EPIC-ACME-1-02-y/epic.md": epic("02")}))
        commit(root, under({folder("01") + "specification.md": spec("01")}), who=BEA2)
        o = ask(specs=os.path.join(root, "docs"))
        same([(one["key"], one["owner"], one["owner_from"], one["follow_ups"]) for one in rows(o).values()], [(key("01"), Q("Bea Holm"), "who wrote its documents", {"open": 1, "first": [Q("One more")]})],
             "specs in a folder of a larger repository: who wrote an Epic's documents, and its follow-ups")
        same(o["notes"], [{"repo": "specs", "why": N.TWICE % key("02"), "names": [Q("docs/" + folder("02")[:-1]), Q("docs/" + HOME + "EPIC-ACME-1-02-y")]}, {"repo": "specs", "why": LEFT_OUT, "names": [Q("docs/" + HOME + "drafts")]}],
             "two folders with one key are named once, as that, and only the folder without a key as left out")
        root = place("alone")
        run(root, "config", "--remove-section", "remote.origin")
        commit(root, {HOME + "prd.md": prd(), folder("01") + "epic.md": epic("01")}, push=None)
        commit(root, {folder("01") + "specification.md": spec("01")}, push=None, who=BEA2)
        o = ask(specs=root)
        same((o["default_branch"], [(one["key"], one["owner"], one["owner_from"]) for one in rows(o).values()], o["notes"]), (Q("main"), [(key("01"), Q("Bea Holm"), "who wrote its documents")], []),
             "a clone without an origin: its own default branch, and who wrote the documents there")

        # what stands below the lists, and a done Epic that has something left
        root = place("done")
        needs = {"01": "- No other Epic of this PRD.", "02": "- No other Epic of this PRD.", "03": "- [[ACME-1-02]]: the mail", "04": "- No other Epic of this PRD.", "05": "- No other Epic of this PRD."}
        commit(root, {HOME + "prd.md": prd(), **{folder(n) + "epic.md": epic(n, needs=lines) for n, lines in needs.items()}})
        ups = {n: ((folder(n) + "epic.md", run(root, "rev-parse", "HEAD:" + folder(n) + "epic.md")),) for n in needs}
        commit(root, {**{path: text for n in ("01", "03", "04", "05") for path, text in done(n, landed, ups=ups[n]).items()}, folder("05") + "follow-ups.md": "- [ ] One more\n"})
        commit(root, {folder("01") + "epic.md": epic("01", needs="- [[ACME-1-02]]: the mail"), folder("03") + "epic.md": epic("03", needs="- [[ACME-1-02]]: the mail to the user")})
        on_a_branch(root, "design/ACME-1-04-stop", {folder("04") + "specification.md": spec("04", ups=ups["04"], below=NOTE)}, who=BEA2)
        write(root, {folder("04") + "epic.md": epic("04", goal="Another goal.")})
        o = ask(specs=root)
        same((listed(o), o["counts"]["done"], rows(o)["05"]["follow_ups"], rows(o)["05"]["step"]), ([["02"], [], ["05"]], 4, {"open": 1, "first": [Q("One more")]}, "done"), "U02/AC15/TC07: a done Epic with open follow-ups is listed, and one without is not")
        same(o["below"], [{"key": key("01"), "title": Q("Orders"), "changed_waits": {"came": [{"key": key("02"), "line": Q("[[ACME-1-02]]: the mail")}]}},
                          {"key": key("04"), "title": Q("Orders"), "copies": [{"document": "epic.md", "on": "checkout", "is": "change of the user", "why": N.UNFINISHED},
                                                                             {"document": "specification", "branch": Q("design/ACME-1-04-stop"), "by": Q("Bea Holm"), "on": "server", "is": "notes"}]}],
             "U04/AC14/TC08 and TC09, U01/AC33/TC06, U01/AC34/TC05: a key that came, a change of the user and notes that are not merged; a line that was only worded anew is not said")

        # a circle, and a line that nobody can tell
        root = place("ring")
        commit(root, {HOME + "prd.md": prd(), folder("01") + "epic.md": epic("01", needs="- [[ACME-1-02]]: the cart"), folder("02") + "epic.md": epic("02", needs="- [[ACME-1-01]]: the page"),
                      folder("03") + "epic.md": epic("03", needs="- The cart, which [[ACME-1-01]] fills")})
        o = ask(specs=root)
        same([(ring["epics"], [(line_["epic"], line_["line"]) for line_ in ring["lines"]], ring["opens"]) for ring in o["circles"]], [
            ([key("01"), key("02")], [(key("01"), Q("[[ACME-1-02]]: the cart")), (key("02"), Q("[[ACME-1-01]]: the page"))], [{"run": '/product-workflows:epics ACME-1-01 ACME-1-02 "%s"' % N.SENTENCES[0]}])], "U02/AC13/TC01: a circle, the lines that close it, and what opens it")
        same([(point["case"], point["about"], point["epics"], point["line"], point["step"]) for point in o["points"]],
             [("named elsewhere", "whether ACME-1-03 waits for ACME-1-01", [key("03")], Q("The cart, which [[ACME-1-01]] fills"), runs("/product-workflows:epics", key("03")))], "a point that is not decided")
        same((listed(o)[0], [wait["point"] for wait in rows(o)["03"]["implement_waits"]]), (["01", "02", "03"], [o["points"][0]["id"]]), "a circle and an open line hold up no specification, and the wait names the point")

        # who has begun an Epic, and that nothing but the owner hangs on it
        def begun(branch, files, who=CEM, after=()):
            root = place("begun-%d" % next(tick))
            commit(root, {HOME + "prd.md": prd(), folder("01") + "epic.md": epic("01")})
            on_a_branch(root, branch, files, who=who)
            for more in after:
                commit(root, more)
            return ask(specs=root)
        spec_md, whose = folder("01") + "specification.md", lambda o: [(one.get("owner"), one.get("owner_from")) for one in rows(o).values()]

        def bare(value):
            """A report less whose the Epics are, and who committed."""
            if isinstance(value, dict):
                return {name: bare(one) for name, one in value.items() if name not in ("owner", "owner_from", "owners", "by")}
            return [bare(one) for one in value] if isinstance(value, list) else value
        one, two = (begun("spec/ACME-1-01", {spec_md: spec("01")}, who) for who in (ANA, CEM))
        same((whose(one), whose(two)), ([(Q("Ana Ruiz"), "an open branch")], [(Q("Cem Aksu"), "an open branch")]), "another committer's name: each owner, with where the name comes from")
        same(bare(one), bare(two), "and nothing else of the report differs")
        for what, branch, files, after, want in (
                ("an unfinished specification", "spec/ACME-1-01", {spec_md: spec("01", head="unfinished: true\n")}, (), (Q("Cem Aksu"), "an open branch")), ("a check", "conformance/ACME-1-01", {folder("01") + "_conformance.md": checked("01")}, (), (Q("Cem Aksu"), "an open branch")),
                ("a change to the epic.md alone", "epics/ACME-1-01", {folder("01") + "epic.md": epic("01", goal="Another goal.")}, (), (None, None)), ("a branch with another prefix", "feat/ACME-1-01", {spec_md: spec("01")}, (), (None, None)),
                ("a branch that was squashed and still stands", "spec/ACME-1-01", {spec_md: spec("01")}, ({spec_md: spec("01")}, {spec_md: spec("01", "Two")}), (Q("Ana Ruiz"), "who wrote its documents"))):
            same(whose(begun(branch, files, after=after)), [want], "who has begun an Epic: " + what)

        # Epics without an owner: one that depends on mine, one on which mine depends, and one of another repository
        root = place("free")
        commit(root, {HOME + "prd.md": prd(), folder("01") + "epic.md": epic("01", "assignee: Ana Ruiz", needs="- [[ACME-1-03]]: the till"), folder("02") + "epic.md": epic("02", needs="- [[ACME-1-01]]: the cart", goal="Pay."),
                      folder("03") + "epic.md": epic("03"), folder("04") + "epic.md": epic("04", repo="other")})
        o = ask("ana", specs=root)
        same([(one["key"], one.get("depends_on"), one.get("needed_by"), one["repo"]) for one in o["unowned"]],
             [(key("03"), None, [key("01")], Q("shop-api")), (key("02"), [key("01")], None, Q("shop-api")), (key("04"), None, None, Q("other"))], "Epics without an owner, and what each has to do with mine")
        same([(one["step"], one["next"], one["goal"]) for one in o["unowned"] if one["key"] == key("02")], [("drafted", runs("/product-workflows:specify", key("02")), Q("Pay."))], "and where one stands")
        o = ask(specs=root)
        same((o["unowned"], listed(o)[0]), ([], ["03", "01", "02", "04"]), "for the team they stand in the rows, each behind what it depends on")

        # what Epics ask of each other, by a key that one took over too, those of one that is built first
        asking = place("asking")
        commit(asking, {HOME + "prd.md": prd(), folder("01") + "epic.md": epic("01"), folder("01") + "specification.md": "# S\n\n## Scope\n\n- Asked of [[ACME-1-07]]: the receipt shows the refund, in its specification.md.\n- Asked of [[ACME-1-03]]: a till, in its epic.md.\n- Asked of [[ACME-1-99]]: nobody.\n",
                        folder("02") + "epic.md": epic("02", "took_over: [ACME-1-07]") + "\n## Refinement notes\n\n- ACME-1-01 waits for the opening hours.\n- [x] ACME-1-03 waited.\n- ACME-1-02's own.\n",
                        folder("02") + "specification.md": "# S\n\n## Stories\n\n- A receipt names every refund by its number.\n- A till opens.\n\n## Out of scope\n\n- The refund on a receipt.\n", folder("02") + "design.md": "# D\n\n## Risks & mitigations\n\n- Asked of [[ACME-1-01]]: the name of the shop, in its design.md.\n",
                        folder("02") + "implementation.md": built("abcdef1", repo="gone"), folder("03") + "epic.md": epic("03")})
        got = ask(specs=asking)
        same([(a["of"], a["by"], a["document"], a["run"], a["text"]["quoted"][:34]) for a in got["asks"]], [
            (key("02"), [key("01")], "epic.md", "/product-workflows:update-spec ACME-1-02", "ACME-1-01 waits for the opening ho"), (key("02"), [key("01")], "specification.md", "/product-workflows:update-spec ACME-1-02", "- Asked of [[ACME-1-07]]: the rece"),
            (key("01"), [key("02")], "design.md", "/product-workflows:update-spec ACME-1-01", "- Asked of [[ACME-1-01]]: the name"), (key("03"), [key("01")], "specification.md", "/product-workflows:epics ACME-1-03", "- Asked of [[ACME-1-03]]: a till, ")], "what is asked, and of whom")
        same([(n["document"], n["line"], n["text"]) for n in got["asks"][1]["near"]], [("specification.md", 5, Q("- A receipt names every refund by its number.")), ("specification.md", 10, Q("- The refund on a receipt."))],
             "the passages that share most with it, one that leaves it out of scope among them")
        same([(n["asked"], n["by"], n["document"], n["line"]) for n in got["asks_nobody"]], [(key("99"), key("01"), "specification.md", 7)], "what is asked of an Epic that has no folder")
        same(([a["of"] for a in ask("unassigned", specs=asking)["asks"]], got["asks"][0]["step"]), ([key("03")], rows(got)["02"]["step"]), "of the Epics the report is for, each with where the one stands that is asked")
        # each way a request can go: twice in one Epic's documents, declined, ticked, on a branch, to a key nobody has, to one that two Epics took over whose folder stands
        ways, asks = place("ways"), "- %sAsked of [[ACME-1-%s]]: %s.\n"
        both = asks % ("", "02", "the parcel carries a tracking label") + asks % ("", "98", "a drone lands")
        commit(ways, {HOME + "prd.md": prd(), folder("01") + "epic.md": epic("01", needs="- none\n" + both), folder("02") + "epic.md": epic("02", "took_over: [ACME-1-04]"), folder("03") + "epic.md": epic("03", "took_over: [ACME-1-04]"), folder("04") + "epic.md": epic("04"),
                      folder("01") + "specification.md": "# S\n\n## Scope\n\n" + both + asks % ("[x] ", "02", "the parcel is weighed") + asks % ("[ ] ", "04", "the courier rings twice") + asks % ("", "03", "gloves, in its design.md"),
                      folder("02") + "specification.md": "# S\n\n## Scope\n\n- A parcel leaves the same day.\n- A label is printed for each shelf.\n\n## Out of scope\n\n- A tracking label on the parcel, asked by [[ACME-1-01]]: no courier reads one.\n"})
        on_a_branch(ways, "design/ACME-1-01", {folder("01") + "design.md": "# D\n\n" + asks % ("", "02", "the parcel floats")})
        got = ask(specs=ways)
        same(sorted((a["of"], a["text"]["quoted"].partition(": ")[2]) for a in got["asks"]), [(key("02"), "the parcel carries a tracking label."), (key("03"), "gloves, in its design.md."), (key("03"), "the courier rings twice.")],
             "once, by the Epic that is there now, and neither one that is ticked nor one on a branch")
        same(["Out" if "no courier" in n["text"]["quoted"] else "in" for a in got["asks"] if a["of"] == key("02") for n in a["near"]][:1], ["Out"], "what declines it stands first")
        same([(n["asked"], n["by"]) for n in got["asks_nobody"]], [(key("98"), key("01"))], "a key that no folder has, once")
        same([n["why"] for n in got["notes"]], ["ACME-1-02 and ACME-1-03 say that they took over ACME-1-04: what is asked of it is told under ACME-1-03."], "two that took over one")
        # an Epic that another one took over, whose folder stands still with an open note and a request of its own
        root = place("over")
        commit(root, {HOME + "prd.md": prd(), folder("01") + "epic.md": epic("01", "took_over: [ACME-1-02]"), folder("03") + "epic.md": epic("03", needs="- none\n" + asks % ("", "02", "the gate opens")),
                      folder("02") + "epic.md": epic("02", needs="- none\n" + asks % ("", "03", "a bell rings") + asks % ("", "98", "a drone lands")) + "\n## Refinement notes\n\n- ACME-1-03 waits for the opening hours.\n"})
        got = ask(specs=root)
        same(([(a["of"], a["by"], a["text"]["quoted"].partition(": ")[2]) for a in got["asks"]], got["asks_nobody"]), ([(key("01"), [key("03")], "the gate opens.")], []),
             "U01/AC26 and AC35: nothing that it asked or noted itself is told, and what is asked of it goes to the one that has its place")
        # a refusal that stands among the lines of the other Epic is held against the request
        F, label, near = N.F, "the parcel carries a tracking label", []
        refusal = F.build("refused", key("01"), label, reason="no courier reads the tracking label")
        for name, theirs in (("before", ""), ("beside", refusal.replace("courier reads", "courier\n  reads"))):
            root = place("fixed-" + name)
            commit(root, {HOME + "prd.md": prd(), folder("01") + "epic.md": epic("01", needs=F.build("asked", key("02"), label, "epic.md")), folder("02") + "epic.md": epic("02", needs="- [[ACME-1-03]]: the till\n" + theirs), folder("03") + "epic.md": epic("03")})
            near.append([n["text"]["quoted"] for a in ask(specs=root)["asks"] if a["of"] == key("02") for n in a.get("near", ())])
        same((near[0], near[1][:1]), ([], [refusal]), "a refusal that stands there is held against the request")
        # once the program gives the states of requests, they come from it, ticked or not, and one that is settled is gone
        root = place("stated")
        asked = lambda what: F.build("asked", key("02"), what, "specification.md")
        commit(root, {HOME + "prd.md": prd(), folder("01") + "epic.md": epic("01"), folder("02") + "epic.md": epic("02"), folder("02") + "specification.md": spec("02"),
                      folder("01") + "specification.md": spec("01", below="\n".join(["", asked("a label"), "- [x] " + asked("a bell")[2:], asked("a stamp"), F.build("settled", key("02"), "a stamp", how="nobody needs one"),
                                                                                    "- [x] " + asked("a horn")[2:], ""])),
                      folder("02") + "design.md": design("02") + "\n" + F.build("accepted", key("01"), "a horn", work="the row carries it") + "\n"})
        got = ask(specs=root)["asks"]
        same([(a["of"], a["by"], [what for what in ("label", "bell", "stamp", "horn") if what in a["text"]["quoted"]], "state" in a) for a in got],
             [(key("02"), [key("01")], ["label"], False), (key("02"), [key("01")], ["stamp"], False)],
             "U01/AC21/TC01 and TC02: without states: each request that is not ticked, with both Epics, and no ticked one")
        N.R.STATES_SHOWN = True
        try:
            got = ask(specs=root)["asks"]
        finally:
            N.R.STATES_SHOWN = False
        same([([what for what in ("label", "bell", "stamp", "horn") if what in a["text"]["quoted"]], a["state"], "near" in a) for a in got], [(["label"], "open", False), (["bell"], "open", False), (["horn"], "accepted", False)],
             "U01/AC21/TC03 to TC05: with states: each with its state, a ticked one that is not built too, and none that is settled")

        # no form that a command does not take yet, a sentence that only sounds like a dependency, and every field of a row
        root = place("forms")
        commit(root, {HOME + "prd.md": prd(), **{folder(n) + "epic.md": epic(n) for n in ("01", "03", "04", "05", "06", "07")}, folder("02") + "epic.md": epic("02", goal="It has to wait for [[ACME-1-01]]."),
                      folder("08") + "epic.md": epic("08", title="Send the alert"), folder("08") + "specification.md": spec("08"),
                      **{folder(n) + name: text for n in ("05", "06", "07") for name, text in (("specification.md", spec(n)), ("design.md", design(n)))}})
        o = ask(specs=root)
        same([rows(o)[n]["next"] for n in ("01", "02", "03", "04")], [runs("/product-workflows:specify", key(n)) for n in ("01", "02", "03", "04")], "U01/AC13/TC01: four Epics without a specification, four commands with one key each")
        same([rows(o)[n]["next"] for n in ("05", "06", "07")], [runs("/dev-workflows:implement", key(n)) for n in ("05", "06", "07")], "U01/AC13/TC02: three ready Epics, one command for each")
        check(all(re.fullmatch(r"/[a-z-]+:[a-z-]+ ACME-1(-[0-9]{2})?", one) for one in commands(o)), "U01/AC13/TC02: no command with --all, with --mine, or with a range", sorted(set(commands(o))))
        check(not waits_of(rows(o)["02"]) and "02" in rows(o, "start") and not o["circles"], "U01/AC15/TC02: a sentence of the Goal is no dependency", rows(o)["02"])
        same({name: rows(o)["08"].get(name) for name in ("key", "title", "step", "needs", "next")},
             {"key": key("08"), "title": Q("Send the alert"), "step": "specified", "needs": [{**runs("/dev-workflows:design", key("08")), "why": ["It has no design."]}], "next": runs("/dev-workflows:design", key("08"))},
             "U01/AC35/TC01: every field of a row is shown")

        # one command for several Epics, and what it leaves out
        root = place("together")
        up = HOME + "prd.md"
        commit(root, {up: prd()})
        ups = (source(root, up),)
        commit(root, {**{folder(n) + "epic.md": epic(n, ups=ups) for n in ("01", "02", "03", "04")}, folder("06") + "epic.md": epic("06", "code: none", ups=ups)})
        on_a_branch(root, "spec/ACME-1-03", {folder("03") + "specification.md": spec("03")}, who=BEA2)
        on_a_branch(root, "epics/ACME-1-04", {folder("04") + "epic.md": epic("04", goal="A draft.", ups=ups)}, who=BEA2)
        commit(root, {up: prd("The cart opens at once.")})
        write(root, {folder("05") + "epic.md": finished(epic("05"))})
        o = ask(specs=root)
        three = [key("01"), key("02"), key("06")]
        same(o["shared"], [{**runs("/product-workflows:epics", *three), "epics": three}],
             "U01/AC30/TC04 to TC06: one command, without the Epic for which a merge comes first, the one that only lacks its handoff, and the one of which a branch holds a draft")
        same((rows(o)["03"]["next"], rows(o)["05"]["next"]), ({"merge": Q("spec/ACME-1-03"), "in": "specs"}, runs("/product-workflows:epics", "ACME-1")), "U01/AC30/TC04 and TC05: what each of the two has in its place")
        check("05" in rows(o, "start"), "U02/AC15/TC10: an Epic of which only the epic.md has to be handed off can start", listed(o))
        check("06" in rows(o, "start") and rows(o)["06"]["next"] == runs("/product-workflows:epics", key("06")) and not o["settled"].get("without_code"),
              "U02/AC12/TC02: without code, and its epic.md is behind: it can start, and is not in the line without code", (listed(o), o["settled"]))
        draft = {"do": N.TO_SETTLE, "name": Q("epics/ACME-1-04")}
        same(([(late["document"], late["behind_of"], late["step"]) for late in rows(o)["04"]["behind"]], rows(o)["04"]["next"], "04" in rows(o, "wait")),
             ([("epic.md", [{"of": "ACME-1", "document": "prd"}], draft)], draft, True), "U04/AC10/TC05 and U02/AC15/TC12: a draft of the epic.md on a branch: it has to wait with this branch")
        check("/product-workflows:epics " + key("04") not in list(commands(o)), "U04/AC10/TC05: and no command for epics holds this key", sorted(set(commands(o))))
        same(([late["document"] for late in rows(o)["01"]["behind"]], o["above"]), (["epic.md"], []), "U04/AC05/TC02: a document of one Epic stands in its row and in no entry above the lists")
        same(added(o, root), [], "U01/AC15/TC01: nothing is added")

        # notes that are not merged
        root = place("noted")
        note = lambda words: "\n## Engineering review\n\n" + "".join("- [ ] %s\n" % word for word in words)
        commit(root, {HOME + "prd.md": prd(), **{folder(n) + "epic.md": epic(n) for n in ("01", "02", "03", "05", "06", "07", "08", "09", "11")},
                      folder("10") + "epic.md": epic("10", "took_over: [ACME-1-02]"), **done("01", landed),
                      **{folder(n) + "specification.md": spec(n) for n in ("02", "03", "05", "06", "08", "09")}, folder("07") + "specification.md": spec("07", asks=1)})
        ups = (source(root, folder("11") + "epic.md"),)
        commit(root, {folder("11") + "specification.md": spec("11", ups=ups)})
        commit(root, {folder("11") + "epic.md": epic("11", goal="Another goal.")})
        for n in ("01", "02", "03"):
            on_a_branch(root, "design/ACME-1-%s-stop" % n, {folder(n) + "specification.md": spec(n) + NOTE}, who=BEA2)
        on_a_branch(root, "design/ACME-1-11-stop", {folder("11") + "specification.md": spec("11", ups=ups) + NOTE}, who=BEA2)
        on_a_branch(root, "spec/ACME-1-07", {folder("07") + "specification.md": spec("07", asks=1).replace("- [ ] Which one?", "- [x] Which one?")}, who=BEA2)
        on_a_branch(root, "spec/ACME-1-08-list", {HOME + "list.md": "A list.\n"}, who=BEA2)  # cut before the notes were merged
        commit(root, {folder("08") + "specification.md": spec("08") + NOTE})
        on_a_branch(root, "design/ACME-1-09-stop", {folder("09") + "specification.md": spec("09") + note(["Mine?"])}, who=BEA2)
        commit(root, {folder("09") + "specification.md": spec("09") + note(["Theirs?"])})
        commit(root, {folder("09") + "specification.md": spec("09") + note(["Theirs?", "Mine?"])})  # squashed
        write(root, {folder("05") + "specification.md": spec("05") + NOTE, folder("06") + "specification.md": spec("06") + NOTE, folder("06") + "design.md": design("06")})
        o = ask(specs=root)
        noted = lambda n: {"document": "specification", "branch": Q("design/ACME-1-%s-stop" % n), "by": Q("Bea Holm"), "on": "server", "is": "notes"}
        same(rows(o)["03"].get("copies"), [noted("03")], "U01/AC33/TC01: notes on a branch are named with the merge of the branch")
        same(rows(o)["05"].get("copies"), [{"document": "specification", "on": "checkout", "is": "notes"}], "U01/AC33/TC02: notes that only this clone holds are not handed off")
        same(rows(o)["06"].get("copies"), [{"document": "design", "on": "checkout", "is": "not handed off"}], "U01/AC33/TC03: beside the design that wrote them, the design alone is named")
        same(([(copy["branch"], copy["is"]) for copy in rows(o)["07"]["copies"]], rows(o)["07"]["next"]), ([(Q("spec/ACME-1-07"), "waits")], {"merge": Q("spec/ACME-1-07"), "in": "specs"}),
             "U01/AC33/TC04: a closed open question is a revision that waits for its merge")
        check("copies" not in rows(o)["08"], "U01/AC33/TC05: a branch that has not touched the notes has none", rows(o)["08"])
        same(below_of(o).get("01"), {"key": key("01"), "title": Q("Orders"), "copies": [noted("01")]}, "U01/AC33/TC06: the notes of a done Epic stand below the lists")
        check("02" not in rows(o) and "02" not in below_of(o) and "design/ACME-1-02-stop" not in json.dumps(o), "U01/AC33/TC08: no notes of an Epic that was taken over", (o["below"], listed(o)))
        check("copies" not in rows(o)["09"], "U01/AC33/TC09: a branch that was squashed beside another note has none", rows(o)["09"])
        same(("11" in rows(o, "start"), rows(o)["11"]["next"], rows(o)["11"].get("copies")), (True, runs("/product-workflows:update-spec", key("11")), [noted("11")]),
             "U02/AC15/TC11: notes hold nothing up: it can start, with the notes and the merge of their branch")

        # an epic.md that is a change of the user
        root = place("changed")
        said_here = lambda n, head=(), **kw: finished(epic(n, *head, **kw))
        commit(root, {HOME + "prd.md": prd(), folder("02") + "epic.md": epic("02"), folder("04") + "epic.md": said_here("04", head=("took_over: [ACME-1-02]",)),
                      folder("06") + "epic.md": epic("06"), folder("07") + "epic.md": epic("07")})
        second = os.path.join(tmp, "second")
        subprocess.run(["git", "clone", "-q", root + ".git", second], check=True, env=env)
        run(second, "config", "maintenance.auto", "false")
        commit(second, {folder("06") + "epic.md": epic("06", goal="Theirs.")}, who=BEA2)
        on_a_branch(root, "epics/ACME-1-07", {folder("07") + "epic.md": said_here("07", goal="Theirs.")}, who=BEA2)
        write(root, {folder("04") + "epic.md": said_here("04", head=("took_over: [ACME-1-02]",)).replace("A goal.", "Another goal."), folder("02") + "epic.md": epic("02", goal="Another goal."),
                     folder("06") + "epic.md": said_here("06", goal="Mine."), folder("07") + "epic.md": said_here("07", goal="Mine."), folder("08") + "epic.md": epic("08", title="Stop an alert")})
        o = ask(specs=root)
        mine = lambda why: {"document": "epic.md", "on": "checkout", "is": "change of the user", "why": why}
        same(rows(o)["04"].get("copies"), [mine(N.UNFINISHED)], "U01/AC34/TC01: edited after the run")
        same(rows(o)["06"].get("copies"), [mine(N.MOVED)], "U01/AC34/TC02: another version was merged meanwhile")
        same([(copy["is"], copy.get("why")) for copy in rows(o)["07"].get("copies", ())], [("waits", None), ("change of the user", N.OTHER)], "U01/AC34/TC03: another version waits on a branch")
        same((rows(o)["08"].get("copies"), rows(o)["08"]["step"], "08" in rows(o, "wait")), ([mine(N.UNFINISHED)], "not written", True), "U01/AC34/TC04: never finished")
        check(runs("/product-workflows:epics", "ACME-1")["run"] not in list(commands(o)), "U01/AC34/TC02 to TC04: and no command hands one of them off", sorted(set(commands(o))))
        same(([one["key"] for one in o["settled"].get("taken_over", ())], "02" in rows(o), "02" in below_of(o)), ([key("02")], False, False), "U01/AC34/TC06: no change of an Epic that was taken over")

        # who can start and who has to wait, the order, and a point that is not decided
        root = place("order")
        commit(root, {HOME + "prd.md": prd(), folder("02") + "epic.md": epic("02", needs="- [[ACME-1-04]]: the mail"), **{folder(n) + "epic.md": epic(n) for n in ("03", "04", "06")},
                      folder("05") + "epic.md": epic("05", needs="- The list, which [[ACME-1-06]] saves"), folder("05") + "specification.md": spec("05")})
        o = ask(specs=root)
        same(listed(o)[0], ["03", "04", "02", "06"], "U02/AC15/TC09: under Can start now, each Epic behind what it depends on")
        same((rows(o)["02"]["next"], rows(o)["02"].get("waits")), (runs("/product-workflows:specify", key("02")), None), "U02/AC11/TC01: a specification before the other Epic has one")
        same(([one["case"] for one in o["points"]], "05" in rows(o, "wait"), {wait.get("point") for wait in waits_of(rows(o)["05"])}),
             (["named elsewhere"], True, {one["id"] for one in o["points"]}), "U02/AC15/TC04: a point that is not decided has it wait")

        # waiting for code: before the merge, after it, and a built Epic that waits
        gate = place("gate")
        commit(gate, {"a": "1"}, "chore: begin")
        landed_here = commit(gate, {"b": "1"}, "feat: six [ACME-1-06]")
        run(gate, "checkout", "-q", "-b", "feat/g")
        open_here = commit(gate, {"g": "1"}, "feat: g [ACME-1-01]", push="feat/g")
        run(gate, "checkout", "-q", "main")
        root = place("waiting")
        needs_one = "- [[ACME-1-01]]: the gate"
        commit(root, {HOME + "prd.md": prd(), folder("01") + "epic.md": epic("01", repo="gate"), folder("02") + "epic.md": epic("02"), folder("05") + "epic.md": epic("05", needs=needs_one, repo="gate"),
                      folder("06") + "epic.md": epic("06", needs=needs_one, repo="gate"), **built_in("01", open_here, "gate", "feat/g"),
                      **{folder(n) + "specification.md": spec(n) for n in ("05", "06")}, **{folder(n) + "design.md": design(n).replace("shop-api", "gate") for n in ("05", "06")}})
        commit(root, {folder("06") + "implementation.md": built(landed_here, repo="gate")})
        commit(root, {folder("06") + "design.md": design("06").replace("shop-api", "gate").replace("One call", "Two calls")})
        o = ask(specs=root)
        same((listed(o)[0], "05" in rows(o, "wait"), [(wait["for"], wait["epic"], wait["merge"], wait["branch"]) for wait in waits_of(rows(o)["05"])]), (["02"], True, [("code", key("01"), True, Q("feat/g"))]),
             "U02/AC10/TC01 and U02/AC15/TC01: the code of 01 has to be merged: 02 can start, and 05 has to wait with 01")
        check("06" in rows(o, "built") and ("code", key("01")) in [(wait["for"], wait.get("epic")) for wait in waits_of(rows(o)["06"])],
              "U02/AC15/TC06: a built Epic that waits stands under Built, and says that it waits for the code", (listed(o), rows(o).get("06")))
        same(added(o, root), [], "U01/AC15/TC01: nothing is added")
        run(gate, "merge", "-q", "--no-ff", "-m", "Merge feat/g", "feat/g")
        run(gate, "push", "-q", "origin", "HEAD:refs/heads/main")
        o = ask(specs=root)
        same(("05" in rows(o, "start"), rows(o)["05"]["next"]), (True, runs("/dev-workflows:implement", key("05"))), "U02/AC15/TC02: after the merge it can start")

        # circles
        cart, page, alone = "- [[ACME-1-02]]: the cart", "- [[ACME-1-01]]: the page", "- No other Epic of this PRD."
        root = place("three")
        links = {"01": "02", "02": "03", "03": "01", "05": "04", "06": "05"}
        commit(root, {HOME + "prd.md": prd(), folder("04") + "epic.md": epic("04"), **{folder(n) + "epic.md": epic(n, needs="- [[ACME-1-%s]]: it" % to) for n, to in links.items()}})
        ups = (source(root, folder("01") + "epic.md"),)
        commit(root, {folder("01") + "specification.md": spec("01", ups=ups)})
        commit(root, {folder("01") + "epic.md": epic("01", needs=cart, goal="Another goal.")})
        o = ask(specs=root)
        same([ring["epics"] for ring in o["circles"]], [[key("01"), key("02"), key("03")]], "U02/AC13/TC02 and TC03: one circle through a third Epic, and a chain is none")
        same(("01" in rows(o, "start"), rows(o)["01"]["next"]), (True, runs("/product-workflows:update-spec", key("01"))), "U02/AC11/TC02: inside a circle an Epic can start with its specification")

        def ring(name, then):
            """Two Epics that wait for each other, and what <then> puts beside that."""
            root = place(name)
            commit(root, {HOME + "prd.md": prd(), folder("01") + "epic.md": epic("01", needs=cart), folder("02") + "epic.md": epic("02", needs=page)})
            then(root)
            o = ask(specs=root)
            return o, [(circle["epics"], circle["opens"]) for circle in o["circles"]]
        both_ = [key("01"), key("02")]
        o, got = ring("ring-branch", lambda root: on_a_branch(root, "epics/ACME-1-01-open", {folder("01") + "epic.md": finished(epic("01", needs=alone))}, who=BEA2))
        same(got, [(both_, [{"merge": Q("epics/ACME-1-01-open"), "in": "specs"}])], "U02/AC13/TC04: the change that opens it waits for its merge")
        _, got = ring("ring-here", lambda root: write(root, {folder("01") + "epic.md": finished(epic("01", needs=alone))}))
        same(got, [(both_, [runs("/product-workflows:epics", "ACME-1")])], "U02/AC13/TC05: the change that opens it is only here: the handoff")
        _, got = ring("ring-built", lambda root: commit(root, done("01", landed)))
        same(got, [], "U02/AC13/TC06: one of them is built and merged: no circle")
        _, got = ring("ring-draft", lambda root: on_a_branch(root, "epics/ACME-1-02-draft", {folder("02") + "epic.md": epic("02", needs=page, goal="A draft.")}, who=BEA2))
        same(got, [(both_, [{"run": '/product-workflows:epics ACME-1-01 "%s"' % N.SENTENCES[0]}])], "U02/AC13/TC07: a draft of one of them on a branch: the command holds the other key alone")

        # a document of the PRD that no Epic of the report waits for
        root = place("cause")
        up = HOME + "prd.md"
        commit(root, {up: prd()})
        ups = (source(root, up),)
        architecture = "---\nkind: ard\nkey: ACME-1\n%s---\n\n# Shop: architecture\n\n## Decisions\n\n### [AD#902]: One cart\n\n- **Rule**: There is one cart.\n" % sources(*ups)
        commit(root, {HOME + "ard.md": architecture, folder("01") + "epic.md": epic("01", "assignee: Cem Aksu"), **done("01", landed)})
        commit(root, {up: prd("The cart opens at once.")})
        late = {"document": "ard", "behind_of": [{"of": "ACME-1", "document": "prd"}], "step": runs("/product-workflows:create-ard", "ACME-1")}
        o = ask(specs=root)
        same((o["above"], listed(o), o["counts"]["done"]), ([late], [[], [], []], 1), "U04/AC09/TC01: every Epic is done, and the ARD that is behind is named above the lists")
        commit(root, {folder("02") + "epic.md": epic("02", "assignee: Ana Ruiz", ups=ups)})
        o = ask("cem", specs=root)
        same((o["above"], "02" in rows(o)), ([late], False), "U04/AC09/TC03: only another person's Epic waits for it")

        # answers by which alone a document counts as up to date: of the PRD's ARD above the lists, of an Epic's document in its row
        accepts = lambda held: "accepted:\n  - path: %s\n    blob: %s\n" % held
        root, ard_md, whole_spec = place("accepted"), HOME + "ard.md", HOME + "specification.md"
        commit(root, {up: prd()})
        ups = (source(root, up),)
        commit(root, {ard_md: "---\nkind: ard\nkey: ACME-1\n%s---\n\n# Shop: architecture\n\n## Decisions\n\n### [AD#902]: One cart\n\n- **Rule**: There is one cart.\n" % sources(*ups), folder("01") + "epic.md": epic("01")})
        built_from = sources(*ups, source(root, ard_md))
        whole = lambda head: "---\nkind: specification\nkey: ACME-1\n%s---\n\n# Specification\n\n## Scope\n\n- One list\n" % head
        commit(root, {whole_spec: whole(built_from)})
        commit(root, {up: prd("The cart opens at once.")})
        commit(root, {whole_spec: whole(built_from + accepts(source(root, up)))})
        same([one for one in ask(specs=root)["above"] if one["document"] == "ard"], [{"document": "ard", "accepted": [{"of": "ACME-1", "document": "prd", "in": "specification", "by": Q("Ana Ruiz")}]}],
             "[DT#11]: the ARD of the PRD is not behind by an answer alone: above the lists, with the document that holds it and who committed it")
        root, own_md, own_spec = place("accepted-row"), folder("02") + "epic.md", folder("02") + "specification.md"
        commit(root, {up: prd(), own_md: epic("02")})
        commit(root, {own_spec: spec("02", ups=(source(root, own_md),))})
        commit(root, {own_md: epic("02", goal="Another goal.")})
        commit(root, {folder("02") + "design.md": design("02").replace("upstreams: []\n", sources(source(root, own_spec)) + accepts(source(root, own_md)))})
        same(rows(ask(specs=root))["02"].get("accepted"), [{"document": "specification", "answers": [{"of": key("02"), "document": "epic.md", "in": "design", "by": Q("Ana Ruiz")}]}], "[DT#11]: the same of an Epic's specification, in its row")
        held = done("02", landed)
        commit(root, {path: held[path] for path in (folder("02") + "implementation.md", folder("02") + "_conformance.md")})
        o = ask(specs=root)
        same(("02" in rows(o), below_of(o).get("02", {}).get("accepted")), (False, [{"document": "specification", "answers": [{"of": key("02"), "document": "epic.md", "in": "design", "by": Q("Ana Ruiz")}]}]), "[DT#11]: and below the lists, once the Epic is done")

        # an Epic without code needs no command, also where its design from earlier is behind
        root, own_spec = place("behind-below"), folder("07") + "specification.md"
        commit(root, {up: prd(), folder("07") + "epic.md": epic("07", "code: none")})
        commit(root, {own_spec: spec("07", ups=(source(root, folder("07") + "epic.md"),))})
        commit(root, {folder("07") + "design.md": design("07").replace("upstreams: []\n", sources(source(root, own_spec)))})
        ups = (source(root, folder("07") + "epic.md"),)
        commit(root, {own_spec: spec("07", "Two", ups=ups)})
        o = ask(specs=root)
        same((listed(o), below_of(o).get("07")), ([[], [], []], {"key": key("07"), "title": Q("Orders"), "behind": [{"document": "design", "behind_of": [{"of": key("07"), "document": "specification"}]}]}),
             "U04/AC10/TC06: below the lists, what is behind what, and no command for it")

        # every requirement has its Epic, and nothing is open
        root = place("decided")
        commit(root, {up: prd(), folder("01") + "epic.md": epic("01").replace("- [AC#1]\n", "- [AC#1]\n- [AC#2]\n"), folder("02") + "epic.md": epic("02", needs="- [[ACME-1-01]]: the page")})
        o = ask(specs=root)
        same((o["points"], o["without_epic"]), ([], {}), "U05/AC02/TC02: everything is decided, and each requirement has its Epic")

        # what is behind, by name
        root = place("behind")
        up, above_ = HOME + "prd.md", HOME + "ard.md"
        commit(root, {up: prd()})
        architecture = "---\nkind: ard\nkey: ACME-1\n%s---\n\n# Shop: architecture\n\n## Decisions\n\n### [AD#902]: One cart\n\n- **Rule**: There is one cart.\n" % sources(source(root, up))
        commit(root, {above_: architecture})
        ups = (source(root, above_),)
        own = "---\nkind: ard\nkey: ACME-1-01\n%s---\n\n# Orders: architecture\n\n## Decisions\n\n### [AD#1]: Orders\n\n- **Rule**: As [AD#902] says.\n" % sources(*ups)
        commit(root, {**{folder(n) + "epic.md": epic(n) for n in ("01", "03")}, folder("06") + "epic.md": epic("06", "code: none"), **done("01", landed), folder("01") + "ard.md": own,
                      folder("03") + "specification.md": spec("03", "One cart, as [AD#902] says,", ups=ups), folder("06") + "specification.md": spec("06")})
        design_ups = sources(source(root, folder("06") + "specification.md"))
        commit(root, {folder("06") + "design.md": design("06").replace("upstreams: []\n", design_ups)})
        commit(root, {above_: architecture.replace("There is one cart.", "There are two carts."), folder("06") + "specification.md": spec("06", "Two")})
        o = ask(specs=root)
        decided = [{"of": "ACME-1", "document": "ard"}]
        update = runs("/product-workflows:update-spec", key("03"))
        same(([(one["document"], one["behind_of"], one["step"]) for one in rows(o)["03"].get("behind", ())], rows(o)["03"]["next"]), ([("specification", decided, update)], update),
             "U04/AC10/TC01: the Epic, its specification, the ARD, and what brings it up to date")
        check("/dev-workflows:design " + key("06") not in list(commands(o)), "U04/AC10/TC03: an Epic without code gets no command for its design", sorted(set(commands(o))))
        revise = runs("/product-workflows:create-ard", key("01"))
        same(([(one["document"], one.get("file"), one["behind_of"], one["step"]) for one in rows(o).get("01", {}).get("behind", ())], rows(o).get("01", {}).get("next")),
             ([("ard", Q("ard.md"), decided, revise)], revise), "U04/AC10/TC04: the ARD of a built Epic")
        check(o["counts"]["done"] == 1, "U04/AC12: and it stays done", o["counts"])
        newer = source(root, above_)
        on_a_branch(root, "spec/ACME-1-03", {folder("03") + "specification.md": spec("03", "Two carts, as [AD#902] says,", ups=(newer,))}, who=BEA2)
        o = ask(specs=root)
        same((rows(o)["03"]["next"], update["run"] in list(commands(o))), ({"merge": Q("spec/ACME-1-03"), "in": "specs"}, False), "U04/AC10/TC02: a revision waits for its merge, and no update is named")

        # done stays done
        till = place("till")
        commit(till, {"a": "1"}, "chore: begin")
        shas = {n: commit(till, {"e" + n: "1"}, "feat: e%s [ACME-1-%s]" % (n, n)) for n in ("01", "02", "03", "04", "05")}
        for n in ("06", "07"):
            run(till, "checkout", "-q", "-b", "feat/e" + n, "main")
            shas[n] = commit(till, {"e" + n: "1"}, "feat: e%s [ACME-1-%s]" % (n, n), push="feat/e" + n)
            run(till, "checkout", "-q", "main")
        commit(till, {"c": "1"}, "Prepare the list for [ACME-1-07]", who=BEA2)
        root = place("finished")
        commit(root, {HOME + "prd.md": prd(), **{folder(n) + "epic.md": epic(n, repo="till") for n in shas}})
        ups = (source(root, folder("01") + "epic.md"),)
        files = {path: text for n, sha in shas.items() for path, text in built_in(n, sha, "till", "feat/e" + n, **({"ups": ups} if n == "01" else {})).items()}
        files[folder("02") + "design.md"] = files[folder("02") + "design.md"].replace("upstreams: []\n", "")  # nothing says what it was built from
        commit(root, files)
        commit(root, {folder("01") + "epic.md": epic("01", goal="Another goal.", repo="till")})
        o = ask(specs=root)
        same((o["counts"]["done"], [late["document"] for late in rows(o).get("01", {}).get("behind", ())]), (5, ["specification"]), "U04/AC12/TC01: five are done, one with a specification that is behind")
        check(any(point["case"] == "no sources" and key("02") in point["epics"] for point in o["points"]), "U04/AC12/TC02: one done Epic has a point that is not decided, and it counts", o["points"])
        same([rows(o).get(n, {}).get("step") for n in ("06", "07")], ["checked, code not merged"] * 2, "U04/AC12/TC03 and TC04: not merged yet, also where a commit of a colleague names the key: not counted")
        run(till, "revert", "--no-edit", shas["05"])
        run(till, "push", "-q", "origin", "HEAD:refs/heads/main")
        o = ask(specs=root)
        same(o["counts"]["done"], 4, "U04/AC12/TC05: the code of one was taken back: four are done")

        # changed lines about waiting
        root = place("lines")
        one_, two_ = "- [[ACME-1-01]]: the list", "- [[ACME-1-02]]: the mail"
        before = {"01": alone, "02": alone, "03": one_, "04": alone, "05": alone, "06": alone, "07": alone, "08": alone, "09": one_, "10": "- The list of alerts, which [[ACME-1-01]] saves"}
        commit(root, {HOME + "prd.md": prd(), **{folder(n) + "epic.md": epic(n, *(["code: none"] if n == "06" else []), needs=lines) for n, lines in before.items()}})
        ups = {n: (source(root, folder(n) + "epic.md"),) for n in before}
        commit(root, {folder(n) + "specification.md": spec(n, ups=ups[n]) for n in ("03", "04", "05", "06", "07", "08", "09", "10")})
        after = {"03": one_ + " of alerts", "04": two_, "05": two_, "06": alone, "07": alone, "09": "- Not waited for: [[ACME-1-01]] \u2014 the list", "10": one_ + " of alerts"}
        commit(root, {folder(n) + "epic.md": epic(n, *(["code: none"] if n == "07" else []), needs=lines) for n, lines in after.items()})
        commit(root, {folder("04") + "specification.md": spec("04", "Two", ups=(source(root, folder("04") + "epic.md"),))})
        on_a_branch(root, "epics/ACME-1-08", {folder("08") + "epic.md": epic("08", needs=two_)}, who=BEA2)
        o = ask(specs=root)
        said_of = lambda n: (rows(o).get(n) or below_of(o).get(n) or {}).get("changed_waits") or {}
        same((said_of("05").get("came"), said_of("05").get("went"), "05" in rows(o)), ([{"key": key("02"), "line": Q(two_[2:])}], None, True), "U04/AC14/TC01: a key that came, with its line")
        same(said_of("03"), {"worded": [Q(one_[2:] + " of alerts")]}, "U04/AC14/TC02: the same key: the new line, and no key that came or went")
        same(said_of("04"), {}, "U04/AC14/TC03: the specification was built after the change")
        same(said_of("06"), {"code_none": "went"}, "U04/AC14/TC04: code: none went")
        same(said_of("08"), {}, "U04/AC14/TC05: a change on a branch alone is not said")
        same(said_of("09"), {"went": [{"key": key("01"), "line": Q("Not waited for: [[ACME-1-01]] \u2014 the list")}]}, "U04/AC14/TC06: not waited for any more")
        same(said_of("07"), {"code_none": "came"}, "U04/AC14/TC07: code: none came")
        same(said_of("10"), {"worded": [Q(one_[2:] + " of alerts")]}, "U04/AC14/TC10: not decided before: the new line, and no key that came or went")

        # what is not decided
        root = place("unsure")
        commit(root, {HOME + "prd.md": prd(), folder("01") + "epic.md": epic("01", repo="app"), **built_in("01", "abcdef1", "app"),
                      folder("02") + "epic.md": epic("02", needs="- The list of alerts, which [[ACME-1-01]] saves"), folder("02") + "specification.md": spec("02")})
        o = ask(specs=root)
        lost = [point for point in o["points"] if point["case"] == "no clone"]
        same([(point["epics"][:1], point["about"], point["cause"], point["step"]) for point in lost],
             [([key("01")], "whether the code of ACME-1-01 is merged", N.MERGED_OR_NOT["no clone", "none"], {"do": N.TO_CLONE, "name": Q("app")})],
             "U05/AC02/TC01: the point, its Epic, its cause, and the step that settles it")
        same([point["case"] for point in o["points"]], ["named elsewhere", "no clone"], "U05/AC04/TC02: two causes, two entries")
        root = place("dozen")
        twelve = [str(n) for n in range(11, 23)]
        commit(root, {HOME + "prd.md": prd(), **{folder(n) + "epic.md": epic(n) for n in twelve}, **{folder(n) + "specification.md": spec(n).replace("upstreams: []\n", "") for n in twelve}})
        o = ask(specs=root)
        same([(point["case"], point["epics"]) for point in o["points"]], [("no sources", [key(n) for n in twelve])], "U05/AC04/TC01: twelve old specifications, one entry with the twelve keys")

        # as the command calls it
        call = lambda *a: subprocess.run([sys.executable, os.path.abspath(__file__), *a], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=dict(env, TMPDIR=tmp))
        r = call("collect", "--specs", specs, "--repos", "/workspace", "--prd", "acme-1", "--for", "Bea Holm")
        path = r.stdout.decode().strip()
        check(r.returncode == 0 and os.path.dirname(path) == tmp and r.stderr == b"", "the call", (r.returncode, r.stdout, r.stderr))
        with open(path, encoding="utf-8") as fh:
            check(json.load(fh)["for"] == "Bea Holm", "its file")
        for args, want in ((("collect", "--specs", specs, "--prd", "x;y"), b"EPIC_REPORT_BAD_KEY: 'x;y'"), (("collect", "--specs", specs, "--prd", "ACME-7"), b"EPIC_REPORT_NOT_FOUND"), ((), b"EPIC_REPORT_USAGE")):
            r = call(*args)
            check(r.returncode == 2 and r.stdout == b"" and r.stderr.startswith(want) and r.stderr.count(b"\n") == 1, "a call that cannot run: %r" % (args,), r.stderr)

    for f in failures:
        print("FAIL " + f)
    print("epic-report selftest: %d/%d passed" % (ran[0] - len(failures), ran[0]))
    return 1 if failures else 0


def main():
    ap = argparse.ArgumentParser(description="Where the Epics of a PRD stand and whose they are.")
    ap.add_argument("verb", nargs="?", choices=("collect",))
    ap.add_argument("--specs", default="")
    ap.add_argument("--repos", default="")
    ap.add_argument("--prd")
    ap.add_argument("--for", dest="who", default="me")
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    key = re.sub(r"^PRD-(?=[A-Z])", "", (a.prd or "").strip().upper())
    try:
        if not (a.verb and a.prd):
            raise Stop("USAGE", "collect needs --specs, --repos and --prd.")
        if not re.fullmatch(S.KEY, key):
            raise Stop("BAD_KEY", "'%s' is not the key of a PRD, such as ACME-7. Run /workflows-core:epic-report <PRD-KEY>." % said(a.prd, 80))
        facts = collect(a.specs, a.repos, key, said(a.who, 80) or "me", not a.no_fetch)
        fd, path = tempfile.mkstemp(prefix="dw-epic-report-", suffix=".json")
        with open(fd, "w", encoding="utf-8", errors="replace") as fh:
            json.dump(facts, fh, ensure_ascii=False, indent=1)
    except Stop as why:
        print(line(why, key), file=sys.stderr)
        return 2
    except Exception as e:  # never a partial result, and never a text it did not write itself
        print("EPIC_REPORT_INTERNAL: the report could not be made (%s)." % type(e).__name__, file=sys.stderr)
        return 2
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
