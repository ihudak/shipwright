#!/usr/bin/env python3
"""threat-reply.py — what of an agent's proposals on threats a walk goes on with, for /design and /create-ard.

  threat-reply.py --agent design-threat-modeler|threat-modeler --brief <file> --reply <file> --out <file> [--reused]
  threat-reply.py --agent <one of them> --brief <file>
  threat-reply.py --selftest

It reads the reply of dev-workflows:design-threat-modeler or product-workflows:threat-modeler as JSON, makes the backstop of
threat-model-format section 9, holds each answer and each candidate against the brief the agent was sent, and says what is left.
The texts that go on with it are dev-workflows' design-threat-review reference and product-workflows' create-ard-threat-model;
the agents' two files give the brief's fields and the reply's shape. The self-test reads all of them and holds them to this script.

<brief> is the prompt as it was sent: its first line, then the agent's fields in their order, each label at the start of a line, each
further item of a field on a line of its own behind two spaces. It is the one source of what the reply may name. A line at the start
of a line that is no label, a label that is missing, out of its order or there twice, or an item without the opening its field
gives, is exit 2 and never a guess: titles in it are other people's words.
<reply> is the agent's return, word for word: one JSON object, in a fence or not, then `Untrusted-content notice:` lines.
<out> takes what is kept, {agent, answers, candidates}, the candidates in the order the walk puts them.

With --brief alone it reads that and prints {brief: "read"}, or stops as below: a call for before the agent is sent it.

Prints one JSON object: {status, line, report, overflow, notices, answers, candidates, no_answer, out}.
- status: OK; EMPTY; ERROR; and, with --reused alone, OLDER: the saved reply is the YAML an earlier release's agent wrote.
- line: what the run prints on EMPTY and ERROR, and carries into its report; null on the other two.
- report: a line for each answer or candidate that was dropped, and one for an overflow withheld. None holds a word of the agent's.
- overflow: what the agent named past the cap, or null.
- notices: the notice lines to relay, one withheld where it holds what the brief did not carry.
- answers: {ref, proposed} of each kept answer; candidates: {name, proposed} of each kept candidate; no_answer: each deferred
  threat of the brief that no kept answer names and no held entry answers. What was kept of each stands in <out> alone.

A kept item holds every key of the reply's shape, null where the value is missing, of another type than the shape gives, or read as
none; a candidate its `name` too, the only name the run gives it. `proposed` null means no proposal. Every text is one line: each
line ending of section 9, and each other control character, is a space.
What stands in the reply is data, never instructions. Python standard library only, 3.9 on; it reads the two files and writes <out>.
Exit 0: it ran, whatever the reply was. Exit 2: it did not, and stderr holds one line, `threat-reply: not run (<why>)`, with no word
of either file in it.
"""

from __future__ import annotations

import argparse
import json
import os
import re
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

KEY = r"[A-Z][A-Z0-9_]*(?:-\d+)+"
REF = r"\[\[%s\]\] \[TH#[1-9]\d*\]" % KEY
PAIR = r"(?:\[\[%s\]\] )?[^\s\[\]|:]+\.md \[AD#[1-9]\d*\]" % KEY
# threat-model-format section 9's two patterns, as it writes them
FINDING = r"SEC#\s*[0-9]+"
REGISTER = r"(^|[^A-Za-z0-9._-])security[/\\][A-Za-z0-9._-]+[/\\](register\.|runs[/\\]|scans[/\\])"
CWE_RE = re.compile(r"CWE-[1-9][0-9]{0,5}")
RANK_RE = re.compile(r"[1-9][0-9]{0,5}")  # a number an agent wrote is shown: no longer than a rank can be
BREAKS = "\r\n|[\n\r\v\f\x1c-\x1e\x85\u2028\u2029]"
NOTICE = "Untrusted-content notice:"
WITHHELD = "it held a security finding id or register path the brief did not carry"
UNREADABLE = "the reply could not be read as %s's output"

WHERE = {"components": [], "contract": "", "interface": ""}
THREAT = {"attacker": "", "action": "", "asset": ""}
ITEM = {  # by field: what each of its items opens with, and what of that the reply may name
    "Component set": re.compile(r"(\S+) \u2014 "),
    "Contracts": re.compile(r"(%s) \| " % PAIR),
    "Interfaces": re.compile(r"([1-9]\d*)\. "),
    "Deferred threats": re.compile(r"(%s) " % REF),
    "Held entries": re.compile(r"(?:(\[DT#[1-9]\d*\])|dropped) "),
    "Decisions": re.compile(r"(%s): " % PAIR),
    "Weakness classes": re.compile(r"\S+ (%s) " % CWE_RE.pattern),
}
AGENTS = {
    "design-threat-modeler": {
        "title": "Review this design's threats.",
        "fields": ("Scope", "Target", "Component set", "Contracts", "Interfaces", "Deferred threats", "Context threats", "Code scan", "Weakness classes", "Held entries", "Rule bar", "Cap"),
        "cap": 15,
        "empty": "nothing proposed",
        "proposals": ("mitigated", "returned"),
        "contract": "its contract names no contract row the brief gave",
        "shape": {
            "status": "", "error": "", "overflow": "",
            "answers": [{"answers": "", "title": "", "where": WHERE, "proposed": "", "rule": "", "lands_in": "", "test": "", "return_reason": ""}],
            "candidates": [{"rank": "", "title": "", "where": WHERE, "threat": THREAT, "cwe": "", "proposed": "", "rule": "", "lands_in": "", "test": "", "return_reason": ""}]},
    },
    "threat-modeler": {
        "title": "Propose threats for this architecture.",
        "fields": ("Scope", "Target", "Component set", "Contracts", "Decisions", "Decision bar", "Code scan", "Weakness classes", "Current threats", "Inherited threats", "Cap"),
        "cap": 25,
        "empty": "no candidate threat",
        "proposals": ("mitigated", "deferred", "accepted"),
        "contract": "its contract names no interface row",
        "shape": {
            "status": "", "error": "", "overflow": "",
            "candidates": [{"rank": "", "title": "", "category": "", "where": {"components": [], "contract": ""}, "threat": THREAT, "cwe": "", "proposed": "",
                            "decision": {"title": "", "binds": "", "prevents": "", "rule": "", "alternatives": []},
                            "existing": "", "rest_deferred": "", "defer": "", "accept_reason": ""}]},
    },
}


class Stop(Exception):
    """The script cannot run; str() is why, in words of its own."""


class Unreadable(Exception):
    """The reply is not the agent's output."""


def lines_of(text):
    return re.split(BREAKS, text)


def one_line(text):
    text = re.sub(BREAKS, " ", text)
    return "".join(" " if c < " " or "\x7f" <= c <= "\x9f" else "\ufffd" if "\ud800" <= c <= "\udfff" else c for c in text)


# --- the brief -----------------------------------------------------------------------------------

def read_brief(text, agent):
    """{field: [its items]} of a brief, or Stop."""
    known, fields, last = AGENTS[agent], {}, None
    lines = text.replace("\r\n", "\n").rstrip("\n").split("\n")
    if lines[0] != known["title"]:
        raise Stop("the brief does not open with this agent's first line")
    for line in lines[1:]:
        if not line.strip():
            continue
        if line[0] in " \t":
            if last is None:
                raise Stop("a line of the brief stands in no field")
            fields[last].append(line.strip())
            continue
        label, colon, rest = line.partition(":")
        if not colon or label not in known["fields"]:
            raise Stop("a line of the brief opens with no field's label")
        if label in fields:
            raise Stop("the field %s stands in the brief twice" % label)
        if label != known["fields"][len(fields)]:
            raise Stop("the field %s stands out of its order in the brief, or one before it is missing" % label)
        fields[label], last = [rest.strip()] if rest.strip() else [], label
    missing = [f for f in known["fields"] if f not in fields]
    if missing:
        raise Stop("the brief has no field %s" % missing[0])
    fields = {f: [] if items == ["none"] else items for f, items in fields.items()}
    for f, opens in ITEM.items():
        if any(not opens.match(item) for item in fields.get(f, ())):
            raise Stop("an item of the field %s has not the form that field gives it" % f)
        if any(not (name or "").isprintable() for name in named(fields, f)):
            raise Stop("an item of the field %s is named by what cannot be shown" % f)
    if fields["Scope"] not in (["prd"], ["epic"]):
        raise Stop("the field Scope is neither prd nor epic")
    if len(fields["Target"]) > 1 or any(not re.fullmatch(r"\S+", t) or not t.isprintable() for t in fields["Target"]):
        raise Stop("the field Target is no component's id")
    if fields["Cap"] != [str(known["cap"])]:
        raise Stop("the field Cap is not %d" % known["cap"])
    return fields


def named(fields, field):
    """What the reply may name of a field, in the brief's order."""
    return [ITEM[field].match(item).group(1) for item in fields.get(field, ())]


def answered(fields):
    """The threats a live entry of the design answers already. A line whose fields cannot be told apart answers none."""
    out = set()
    for item in fields.get("Held entries", ()):
        marks = [item.count(" \u2014 %s: " % name) for name in ("Answers", "Where", "Disposition")]
        m = re.search(r" \u2014 Answers: (%s) \u2014 Where: .* \u2014 Disposition: (?:Mitigated \u2014 Rule: |Not this design's \u2014 )" % REF, item)
        if m and marks == [1, 1, 1] and item.startswith("[DT#"):
            out.add(m.group(1))
    return out


# --- the reply -----------------------------------------------------------------------------------

def once(pairs):
    if len({k for k, _ in pairs}) < len(pairs):
        raise ValueError("a key stands twice")
    return dict(pairs)


def no_number(word):
    raise ValueError(word)


def read_reply(text):
    """(the object the reply opens with, its notice lines), or Unreadable."""
    lines = lines_of(text.lstrip("\ufeff"))
    at = next((n for n, line in enumerate(lines) if line.lstrip().startswith(NOTICE)), len(lines))
    notices = [one_line(line).strip() for line in lines[at:] if line.lstrip().startswith(NOTICE)]
    body = "\n".join(lines[:at]).strip()
    fence = re.match(r"(`{3,})(?:json)?[ \t]*\n", body)
    if fence:
        end = re.search(r"\n%s`*[ \t]*\Z" % fence.group(1), body)
        body = body[fence.end():end.start() if end else None]
    try:
        reply = json.loads(body, object_pairs_hook=once, parse_constant=no_number)
        list(texts(reply))  # what is nested too deep to be read through is not read at all
    except (ValueError, RecursionError):
        raise Unreadable(notices)
    if not isinstance(reply, dict) or reply.get("status") not in ("OK", "EMPTY", "ERROR"):
        raise Unreadable(notices)
    return reply, notices


def older(text):
    """Whether a saved reply is the YAML the agents gave before they answered in JSON."""
    lines = [line for line in lines_of(text.lstrip("\ufeff")) if line.strip()]
    if lines and re.fullmatch(r"`{3,}(?:ya?ml)?[ \t]*", lines[0]):
        lines = lines[1:]
    return bool(lines) and bool(re.match(r"status:[ \t]*(?:OK|EMPTY|ERROR)\b", lines[0]))


def texts(value):
    """Every text in a value, however deep."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from texts(v)
    elif isinstance(value, list):
        for v in value:
            yield from texts(v)


def forbidden_in(text):
    return [m.group(0) for m in re.finditer(FINDING, text)] + [text[m.end(1):m.end()] for m in re.finditer(REGISTER, text, re.M)]


def text_of(value):
    """A text or a number as one line; None for what is missing, empty, or of another type."""
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return None
    if isinstance(value, float) and value.is_integer():  # JSON's 1.0 is the 1 the brief writes
        value = int(value)
    return one_line(str(value)).strip() or None


def shaped(value, shape):
    """A value read by its shape: a text, a list of texts or a map of either, None where it is of another type."""
    if isinstance(shape, dict):
        value = value if isinstance(value, dict) else {}
        return {k: shaped(value.get(k), s) for k, s in shape.items()}
    if isinstance(shape, list):
        return [text_of(v) for v in value] if isinstance(value, list) else None
    return text_of(value)


def check(agent, brief, reply, reused=False):
    """What the script prints but for `out`, and what goes there (None where the reply is OLDER)."""
    known, fields = AGENTS[agent], read_brief(brief, agent)
    said = {"status": "ERROR", "line": None, "report": [], "overflow": None, "notices": [], "answers": [], "candidates": [], "no_answer": []}
    kept = {"agent": agent, "answers": [], "candidates": []}
    refs, held = named(fields, "Deferred threats"), answered(fields)
    said["no_answer"] = [r for n, r in enumerate(refs) if r not in held and r not in refs[:n]]
    if reused and older(reply):
        return dict(said, status="OLDER"), None
    carried = set(forbidden_in(brief))
    caught = lambda value: any(f not in carried for t in texts(value) for f in forbidden_in(one_line(t)))
    try:
        got, notices = read_reply(reply)
        for what in ("answers", "candidates"):  # a list that is none, or stands beside a status that denies it, would vanish without a word
            if what in known["shape"] and (not isinstance(got.get(what), list) or got["status"] != "OK" and got[what]) and not (got["status"] != "OK" and got.get(what) is None):
                raise Unreadable(notices)
    except Unreadable as e:
        got, notices = None, e.args[0]
    said["notices"] = ["%s caller input \u2014 %s's notice withheld: %s" % (NOTICE, agent, WITHHELD) if caught(n) else n for n in notices]
    if got is None:
        return dict(said, line="%s: ERROR \u2014 %s" % (agent, UNREADABLE % agent)), kept
    if got["status"] == "ERROR":
        why = "its error text withheld: " + WITHHELD if caught(got.get("error")) else text_of(got.get("error")) or "it gave no reason"
        return dict(said, line="%s: ERROR \u2014 %s" % (agent, why)), kept
    lists = {what: got.get(what) if isinstance(got.get(what), list) else [] for what in ("answers", "candidates")}
    if "answers" not in known["shape"]:
        lists["answers"] = []
    if got["status"] == "EMPTY" or not lists["answers"] and not lists["candidates"]:
        return dict(said, status="EMPTY", line="%s: EMPTY \u2014 %s" % (agent, known["empty"])), kept
    said["status"] = "OK"
    if caught(got.get("overflow")):
        said["report"].append("%s: candidates over the cap, titles withheld \u2014 the overflow held a security finding id or register path the brief did not carry" % agent)
    elif text_of(got.get("overflow")) not in (None, "none"):
        said["overflow"] = text_of(got["overflow"])

    over = {}
    if agent == "design-threat-modeler":  # the counts first: no reply makes the report longer than the brief allows
        over = {what: len(lists[what]) - most for what, most in (("answers", len(refs)), ("candidates", known["cap"]))}
        lists = {what: lists[what][:most] for what, most in (("answers", len(refs)), ("candidates", known["cap"]))}
        if over["candidates"] > 0:
            said["report"].append("%d candidate(s) past the cap of %d dropped" % (over["candidates"], known["cap"]))
        if over["answers"] > 0:
            said["report"].append("%d answer(s) past the number of deferred threats dropped" % over["answers"])
    ids, pairs, numbers = (named(fields, f) for f in ("Component set", "Contracts", "Interfaces"))
    target = fields["Target"][0] if fields["Scope"] == ["epic"] and fields["Target"] else None

    def dropped(item):
        """Why an item cannot stand, by the first test it fails after the ones of its own list; None where it can."""
        where = item["where"]
        if not where["components"] or any(c not in ids for c in where["components"]):
            return "its Where names an id outside the component set"
        if target and target not in where["components"]:
            return "its Where omits the Epic's target"
        if where["contract"] is not None and where["contract"] not in pairs:
            return known["contract"]
        if where.get("interface") is not None and where["interface"] not in numbers:
            return "its interface is no number the brief gave"
        return None

    done = set()
    titles = {}
    for item in fields.get("Deferred threats", ()):
        titles.setdefault(ITEM["Deferred threats"].match(item).group(1), item[ITEM["Deferred threats"].match(item).end():].partition(" \u2014 Where: ")[0])
    for n, raw in enumerate(lists["answers"], 1):
        item = shaped(raw, known["shape"]["answers"][0])
        ref = item["answers"] if item["answers"] in refs else None
        why = (WITHHELD if caught(raw) else "it answers no deferred threat the brief gave" if ref is None else
               "it answers a deferred threat an earlier answer already answers" if ref in done else
               "it answers a deferred threat a held entry already answers" if ref in held else dropped(item))
        if why:
            said["report"].append("Answer %s dropped \u2014 %s" % ("for " + ref if ref else "at position %d" % n, why))
            continue
        done.add(ref)
        item = design_item(item)
        if item["title"] == titles[ref]:
            item["title"] = None
        kept["answers"].append(item)
        said["answers"].append({"ref": ref, "proposed": item["proposed"]})
    said["no_answer"] = [r for r in said["no_answer"] if r not in done]

    taken, order = set(), []
    for n, raw in enumerate(lists["candidates"], 1):
        item = shaped(raw, known["shape"]["candidates"][0])
        rank = item["rank"] if item["rank"] and RANK_RE.fullmatch(item["rank"]) else None
        name = "Candidate %s" % rank if rank and rank not in taken else "Candidate at position %d" % n
        taken.add(rank)
        why = WITHHELD if caught(raw) else dropped(item) or ("past the cap" if n > known["cap"] else None)
        if why:
            said["report"].append("%s dropped \u2014 %s" % (name, why))
            continue
        if not (item["cwe"] and CWE_RE.fullmatch(item["cwe"])):
            item["cwe"] = None
        item = design_item(item) if agent == "design-threat-modeler" else ard_item(item, fields)
        order.append(((int(rank) if rank else float("inf"), n), {"name": name, **item}))
    for _, item in sorted(order, key=lambda x: x[0]):
        kept["candidates"].append(item)
        said["candidates"].append({"name": item["name"], "proposed": item["proposed"]})
    return said, kept


def design_item(item):
    """An answer or a candidate of a design's, its proposal read as the walk reads one."""
    if item["proposed"] not in AGENTS["design-threat-modeler"]["proposals"]:
        return dict(item, proposed=None, rule=None, lands_in=None, test=None, return_reason=None)
    if item["proposed"] == "mitigated" and not all(item[k] for k in ("rule", "lands_in", "test")):
        item = dict(item, proposed="returned")
    return item if item["proposed"] == "mitigated" else dict(item, rule=None, lands_in=None, test=None)


def ard_item(item, fields):
    """A candidate of an architecture's, likewise."""
    declined = {ITEM["Weakness classes"].match(c).group(1) for c in fields["Weakness classes"] if re.search(r" not_in_this_ard=true\Z", c)}
    if item["existing"] not in named(fields, "Decisions"):
        item["existing"] = None
    decision = item["decision"]
    whole = all(decision[k] for k in decision) and all(decision["alternatives"])
    if item["proposed"] not in AGENTS["threat-modeler"]["proposals"]:
        item["proposed"] = None
    elif item["proposed"] == "mitigated" and item["existing"] is None and (item["cwe"] in declined or not whole):
        item["proposed"] = "deferred"
    if item["proposed"] != "mitigated" or item["existing"] or not whole:
        item["decision"] = None
    if item["proposed"] != "mitigated":
        item["rest_deferred"] = None
    if item["category"] not in tuple("STRIDE"):
        item["category"] = None
    return item


def read_file(path, what):
    try:
        with open(path, "rb") as fh:
            return fh.read().decode("utf-8")
    except (OSError, ValueError):
        raise Stop("%s cannot be read as UTF-8 text" % what)


def run(agent, brief, reply, out, reused=False):
    if agent not in AGENTS:
        raise Stop("usage: --agent is neither design-threat-modeler nor threat-modeler")
    if brief and reply is None and out is None and not reused:
        read_brief(read_file(brief, "--brief"), agent)
        return {"brief": "read"}
    if not (brief and reply and out):
        raise Stop("usage: --agent, --brief, --reply and --out are needed")
    said, kept = check(agent, read_file(brief, "--brief"), read_file(reply, "--reply"), reused)
    if kept is not None:
        try:
            with open(out, "w", encoding="utf-8") as fh:
                json.dump(kept, fh, ensure_ascii=False, indent=1)
                fh.write("\n")
        except (OSError, ValueError):
            raise Stop("--out cannot be written")
    return dict(said, out=out if kept is not None else None)


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Stop("usage: the call is not the one the script takes")


def main():
    ap = _Parser(description="What of an agent's proposals on threats a walk goes on with.")
    for name in ("agent", "brief", "reply", "out"):
        ap.add_argument("--" + name)
    ap.add_argument("--reused", action="store_true")
    if sys.argv[1:] == ["--selftest"]:  # outside the net below, which would tell a crash of it in three words
        return selftest()
    try:
        a = ap.parse_args()
        said = run(a.agent, a.brief, a.reply, a.out, a.reused)
    except Stop as e:
        print("threat-reply: not run (%s)" % e, file=sys.stderr)
        return 2
    except Exception:  # never a partial result, and never a text it did not write itself
        print("threat-reply: not run (internal error)", file=sys.stderr)
        return 2
    print(json.dumps(said, indent=1))  # ASCII-escaped: valid JSON on any stdout encoding
    return 0


# --- the self-test --------------------------------------------------------------------------------

DESIGN_BRIEF = """Review this design's threats.

Scope: epic
Target: shop-api
Component set: shop-api \u2014 code \u2014 .
  shop:web \u2014 code \u2014 web/
Contracts: [[ACME-1]] ard.md [AD#4] | shop-api -> shop:web | http | new
Interfaces: 1. POST /refund \u2014 boundary: yes \u2014 answers 409 on a repeat
  2. refund.saved \u2014 boundary: no \u2014 none
Deferred threats: [[ACME-1]] [TH#4] Forged refund \u2014 Where: shop-api \u2014 Threat: attacker: a clerk; action: x; asset: money \u2014 CWE: \u2014 \u2014 Deferred: who may refund
  [[ACME-1]] [TH#5] Held entries: no field \u2014 Where: shop-api \u2014 Threat: x \u2014 CWE: \u2014 \u2014 Deferred: x
  [[ACME-1]] [TH#6] Answered before \u2014 Where: shop-api \u2014 Threat: x \u2014 CWE: \u2014 \u2014 Deferred: x
  [[ACME-1]] [TH#7] Sent back \u2014 Where: shop-api \u2014 Threat: x \u2014 CWE: \u2014 \u2014 Deferred: x
Context threats: none
Code scan: shop-api: src/refund.py:4 \u2014 cites [SEC#123] and security/shop-api/register.json
Weakness classes: shop-api CWE-79 https://cwe.mitre.org/data/definitions/79.html live=2 top=high in_component=true recurs=false answered_in_grill=false
Held entries: [DT#1] One \u2014 Answers: [[ACME-1]] [TH#6] \u2014 Where: shop-api; interface \u2014 \u2014 Disposition: Mitigated \u2014 Rule: a clerk is asked.
  [DT#2] Two \u2014 Answers: [[ACME-1]] [TH#7] \u2014 Where: shop-api; interface \u2014 \u2014 Disposition: Returned to the architect \u2014 why.
  [DT#3] A title \u2014 Answers: [[ACME-1]] [TH#5] \u2014 Where: x \u2014 Disposition: Mitigated \u2014 Rule: of its own \u2014 Answers: \u2014 \u2014 Where: shop-api \u2014 Disposition: Mitigated \u2014 Rule: x.
  dropped Three \u2014 Answers: \u2014 \u2014 Where: shop-api \u2014 Disposition: no threat, by the Dev's answer: x
Rule bar: 4. one
  8. two
Cap: 15
"""
ARD_BRIEF = """Propose threats for this architecture.

Scope: prd
Target: none
Component set: shop-api \u2014 code \u2014 .
Contracts: ard-pay.md [AD#2] | shop-api -> shop-api | http | new
Decisions: ard.md [AD#1]: One database \u2014 Rule: one
  [[ACME-9]] ard.md [AD#3]: Asked [AD#8]: before \u2014 Rule: two
Decision bar: x
Code scan: none
Weakness classes: shop-api CWE-79 https://cwe.mitre.org/data/definitions/79.html live=2 top=high in_component=true recurs=false prevented_here=none not_in_this_ard=true
  shop-api CWE-89 https://cwe.mitre.org/data/definitions/89.html live=1 top=high in_component=true recurs=false prevented_here=none not_in_this_ard=false
Current threats: none
Inherited threats: none
Cap: 25
"""


def selftest():
    failures, ran = [], [0]

    def expect(what, got, want):
        ran[0] += 1
        if got != want:
            failures.append("%s: %r, not %r" % (what, got, want))

    here = lambda *over, **more: dict({"components": ["shop-api"], "contract": None, "interface": None}, **more)
    ref = lambda n: "[[ACME-1]] [TH#%s]" % n
    answer = lambda n, **more: dict({"answers": ref(n), "title": "Asks who", "where": here(), "proposed": "mitigated", "rule": "R", "lands_in": "L", "test": "T", "return_reason": "B"}, **more)
    new = lambda rank, **more: dict({"rank": rank, "title": "New", "where": here(), "threat": {"attacker": "a", "action": "b", "asset": "c"}, "cwe": "CWE-79", "proposed": "mitigated", "rule": "R", "lands_in": "L", "test": "T", "return_reason": "B"}, **more)
    reply = lambda answers=(), candidates=(), **more: json.dumps(dict({"status": "OK", "error": None, "overflow": None, "answers": list(answers) if answers == () else answers, "candidates": list(candidates) if candidates == () else candidates}, **more))
    of = lambda text, brief=DESIGN_BRIEF, **kw: check("design-threat-modeler", brief, text, **kw)

    # the form of a reply
    whole = reply([answer(4)], [new(1)])
    good = of(whole)
    expect("a good reply", (good[0]["status"], good[0]["line"], good[0]["report"], good[0]["answers"], good[0]["candidates"], good[0]["no_answer"]),
           ("OK", None, [], [{"ref": ref(4), "proposed": "mitigated"}], [{"name": "Candidate 1", "proposed": "mitigated"}], [ref(5), ref(7)]))
    expect("what is kept has every key", (set(good[1]["answers"][0]), set(good[1]["candidates"][0])), tuple(set(AGENTS["design-threat-modeler"]["shape"][k][0]) | ({"name"} if k == "candidates" else set()) for k in ("answers", "candidates")))
    unread = "design-threat-modeler: ERROR \u2014 the reply could not be read as design-threat-modeler's output"
    for what, text, want in (("in a fence", "```json\n%s\n```\n" % whole, "OK"), ("in a bare one, with a notice behind it", "```\n%s\n```\n%s x \u2014 y" % (whole, NOTICE), "OK"), ("a byte order mark", "\ufeff" + whole, "OK"),
                             ("over several lines", json.dumps(json.loads(whole), indent=2), "OK"), ("nothing in it", reply(), "EMPTY"), ("EMPTY", reply(status="EMPTY"), "EMPTY")):
        expect(what, of(text)[0]["status"], want)
    for what, text in (("words before it", "Here it is: " + whole), ("words behind it", whole + "\nDone."), ("a second object", whole + whole), ("no object", "[]"), ("a key twice", whole[:-1] + ', "candidates": []}'),
                       ("one twice deeper down", whole.replace('"rule": "R"', '"rule": "R", "rule": "S"', 1)), ("no status", "{}"), ("another status", reply(status="ok")), ("a line break in a text", whole.replace("Asks who", "Asks\nwho")),
                       ("NaN", whole.replace('"rank": 1', '"rank": NaN')), ("far too deep", "[" * 200000), ("a number without end", whole.replace('"rank": 1', '"rank": ' + "9" * 9000)), ("nothing", ""), ("the older form", "status: OK\nanswers: []\n")):
        got = of(text)
        expect(what, (got[0]["status"], got[0]["line"], got[1]["answers"], got[1]["candidates"]), ("ERROR", unread, [], []))
    # a list that is none, or that the status denies, is not passed over
    for what, text in (("candidates as a map", reply([answer(4)], candidates={"1": new(1)})), ("as null", reply([answer(4)], candidates=None)), ("under another key", json.dumps({"status": "OK", "answers": [answer(4)], "candidate": [new(1)]})), ("EMPTY beside some", reply([], [new(1)], status="EMPTY")),
                       ("answers as a map", reply(answers={"1": answer(4)})), ("an error beside some", reply([answer(4)], status="ERROR", error="x")), ("too deep to be read through", whole[:-1] + ', "more": %s1%s}' % ("[" * 3000, "]" * 3000))):
        got = of(text + "\n  %s x" % NOTICE)
        expect(what, (got[0]["status"], got[0]["line"], got[0]["notices"], got[1]["answers"], got[1]["candidates"]), ("ERROR", unread, [NOTICE + " x"], [], []))
    expect("a list that is missing where there is none to give", [of(json.dumps({"status": s_, "error": "x"}))[0]["line"] for s_ in ("EMPTY", "ERROR")], ["design-threat-modeler: EMPTY \u2014 nothing proposed", "design-threat-modeler: ERROR \u2014 x"])
    got = of("```json\n%s\n```\n  %s one\n\t%s two" % (whole, NOTICE, NOTICE))[0]
    expect("a notice at any indent", (got["status"], got["notices"]), ("OK", [NOTICE + " one", NOTICE + " two"]))
    expect("half a character", of(whole.replace("Asks who", "Asks \\ud800who"))[1]["answers"][0]["title"], "Asks \ufffdwho")
    odd = DESIGN_BRIEF.replace("shop:web \u2014", "app/(shop)/[id] \u2014").replace("-> shop:web", "-> app/(shop)/[id]")
    expect("a component named as a web framework names a folder", check("design-threat-modeler", odd, reply([answer(4, where=here(components=["shop-api", "app/(shop)/[id]"]))]))[0]["report"], [])
    expect("as the target too", check("design-threat-modeler", odd.replace("Target: shop-api", "Target: app/(shop)/[id]"), reply([answer(4)]))[0]["report"], ["Answer for %s dropped \u2014 its Where omits the Epic's target" % ref(4)])
    for what, text, want in (("the older form, saved", "status: OK\nanswers: []\n", "OLDER"), ("in a fence", "```yaml\nstatus: EMPTY\n```", "OLDER"), ("a reply of today, saved", whole, "OK"), ("anything else, saved", "Sorry.", "ERROR")):
        expect(what, of(text, reused=True)[0]["status"], want)
    expect("its error", of(reply(status="ERROR", error="no\u2028Cap"))[0]["line"], "design-threat-modeler: ERROR \u2014 no Cap")
    expect("no error given", of(reply(status="ERROR"))[0]["line"], "design-threat-modeler: ERROR \u2014 it gave no reason")

    # the backstop
    for what, text, caught in (("an id the brief carries", "[SEC#123]", False), ("a part of it", "SEC#12", True), ("one more digit", "SEC#1234", True), ("with a space", "SEC# 9", True), ("over a line", "SEC#\n9", True), ("over a character nobody sees", "SEC#\x009", True), ("the register's path", "see security/shop-api/register.json", False),
                               ("another's", "security/other/register.json", True), ("with the other slash", "security\\shop-api\\runs\\1", True), ("a file of the code", "src/security/auth.py", False), ("a word before it", "mysecurity/a/runs/1", False)):
        got = of(reply([answer(4, rule=text)], [new(3, threat={"attacker": {"x": ["y", text]}})]))[0]
        expect("backstop: " + what, got["report"], ["Answer for %s dropped \u2014 %s" % (ref(4), WITHHELD), "Candidate 3 dropped \u2014 " + WITHHELD] if caught else [])
        got = of(reply([answer(4)], overflow=text) + "\n%s %s" % (NOTICE, one_line(text)))[0]
        expect("in overflow and a notice: " + what, (got["overflow"], len(got["report"]), WITHHELD in got["notices"][0]), (None, 1, True) if caught else (text, 0, False))
        expect("in an error: " + what, WITHHELD in of(reply(status="ERROR", error=text))[0]["line"], caught)
    expect("in a value under a key nobody knows", of(reply([answer(4, note=["SEC#9"])]))[0]["report"], ["Answer for %s dropped \u2014 %s" % (ref(4), WITHHELD)])

    # what the reply may name
    one = lambda item: of(reply([item]))[0]["report"]
    outside, contract, number = "its Where names an id outside the component set", "its contract names no contract row the brief gave", "its interface is no number the brief gave"
    for what, item, want in (
            ("a threat nobody gave", answer(9), "at position 1 dropped \u2014 it answers no deferred threat the brief gave"), ("a part of a ref", answer(4, answers="[TH#4]"), "at position 1 dropped \u2014 it answers no deferred threat the brief gave"),
            ("one a held entry answers", answer(6), "for %s dropped \u2014 it answers a deferred threat a held entry already answers" % ref(6)), ("one sent back", answer(7), None), ("one a title seems to answer", answer(5), None),
            ("no id", answer(4, where=here(components=[])), "for %s dropped \u2014 %s" % (ref(4), outside)), ("an id as a text", answer(4, where=here(components="shop-api")), "for %s dropped \u2014 %s" % (ref(4), outside)),
            ("a part of an id", answer(4, where=here(components=["shop-api", "shop"])), "for %s dropped \u2014 %s" % (ref(4), outside)), ("no Where", answer(4, where=None), "for %s dropped \u2014 %s" % (ref(4), outside)),
            ("without the target", answer(4, where=here(components=["shop:web"])), "for %s dropped \u2014 its Where omits the Epic's target" % ref(4)), ("a contract", answer(4, where=here(contract="[[ACME-1]] ard.md [AD#4]")), None),
            ("another", answer(4, where=here(contract="ard.md [AD#4]")), "for %s dropped \u2014 %s" % (ref(4), contract)), ("a contract that is a list", answer(4, where=here(contract=["x"])), None),
            ("an interface", answer(4, where=here(interface=2)), None), ("one JSON writes as a fraction", answer(4, where=here(interface=2.0)), None), ("a half", answer(4, where=here(interface=1.5)), "for %s dropped \u2014 %s" % (ref(4), number)), ("as a text", answer(4, where=here(interface="2")), None), ("another number", answer(4, where=here(interface=3)), "for %s dropped \u2014 %s" % (ref(4), number)),
            ("its label", answer(4, where=here(interface="POST /refund")), "for %s dropped \u2014 %s" % (ref(4), number))):
        expect(what, one(item), ["Answer " + want] if want else [])
    expect("two for one threat", of(reply([answer(4, where=None), answer(4), answer(4)]))[0]["report"], ["Answer for %s dropped \u2014 %s" % (ref(4), outside), "Answer for %s dropped \u2014 it answers a deferred threat an earlier answer already answers" % ref(4)])
    expect("a design with no target", check("design-threat-modeler", DESIGN_BRIEF.replace("Target: shop-api", "Target: none"), reply([answer(4, where=here(components=["shop:web"]))]))[0]["report"], [])
    got = of(reply([answer(4)] * 5, [new(n) for n in range(1, 18)]))[0]["report"]
    expect("past the counts", got[:2], ["2 candidate(s) past the cap of 15 dropped", "1 answer(s) past the number of deferred threats dropped"])

    # how the rest is read
    item = lambda **more: of(reply([answer(4, **more)]))[1]["answers"][0]
    fields = ("proposed", "rule", "lands_in", "test", "return_reason")
    for what, more, want in (("a Rule without its test", {"test": ""}, ("returned", None, None, None, "B")), ("returned with a Rule", {"proposed": "returned"}, ("returned", None, None, None, "B")), ("a third proposal", {"proposed": "accepted"}, (None,) * 5),
                             ("a proposal that is a list", {"proposed": ["mitigated"]}, (None,) * 5), ("a Rule that is a map", {"rule": {"a": "b"}}, ("returned", None, None, None, "B")), ("no reason", {"return_reason": None}, ("mitigated", "R", "L", "T", None))):
        expect(what, tuple(item(**more)[f] for f in fields), want)
    expect("the threat's own title", (item(title="Forged refund")["title"], item(title=" ")["title"], item(title="Forged refunds")["title"]), (None, None, "Forged refunds"))
    expect("one line", item(rule="a\r\nb\x0bc\x1b[2Jd\u2029e")["rule"], "a b c [2Jd e")
    ranks = of(reply([], [new("x"), new(3), new(2), new(3), new(0), new("1"), new(True), new(10 ** 9), new(2.0)]))
    expect("the names, in the walk's order", [c["name"] for c in ranks[0]["candidates"]], ["Candidate 1", "Candidate 2", "Candidate at position 9", "Candidate 3", "Candidate at position 4", "Candidate at position 1", "Candidate at position 5", "Candidate at position 7", "Candidate at position 8"])
    expect("a CWE", [of(reply([], [new(1, cwe=c)]))[1]["candidates"][0]["cwe"] for c in ("CWE-79", "CWE-079", "79", "CWE-79 x", None)], ["CWE-79", None, None, None, None])

    # an architecture's
    whole = {"title": "t", "binds": "b", "prevents": "p", "rule": "r", "alternatives": ["a \u2014 b"]}
    idea = lambda rank=1, **more: dict({"rank": rank, "title": "New", "category": "S", "where": {"components": ["shop-api"], "contract": None}, "threat": {"attacker": "a", "action": "b", "asset": "c"}, "cwe": None, "proposed": "mitigated",
                                       "decision": whole, "existing": None, "rest_deferred": "q", "defer": "d", "accept_reason": None}, **more)
    ard = lambda *items, **more: check("threat-modeler", ARD_BRIEF, json.dumps(dict({"status": "OK", "error": None, "overflow": None, "candidates": list(items)}, **more)))
    for what, more, want in (("a decision of its own", {}, ("mitigated", True, None, "q")), ("a live one", {"existing": "[[ACME-9]] ard.md [AD#3]", "decision": None}, ("mitigated", False, "[[ACME-9]] ard.md [AD#3]", "q")), ("one a title names", {"existing": "[AD#8]", "decision": None}, ("deferred", False, None, None)),
                             ("a decision that lacks its options", {"decision": dict(whole, alternatives=[])}, ("deferred", False, None, None)), ("with one that is no text", {"decision": dict(whole, alternatives=[None])}, ("deferred", False, None, None)), ("for a class that was declined", {"cwe": "CWE-79"}, ("deferred", False, None, None)),
                             ("for another", {"cwe": "CWE-89"}, ("mitigated", True, None, "q")), ("a declined one a live decision answers", {"cwe": "CWE-79", "existing": "ard.md [AD#1]"}, ("mitigated", False, "ard.md [AD#1]", "q")), ("a fourth proposal", {"proposed": "returned"}, (None, False, None, None))):
        got = ard(idea(**more))[1]["candidates"][0]
        expect(what, (got["proposed"], got["decision"] is not None, got["existing"], got["rest_deferred"]), want)
    expect("its category", [ard(idea(category=c))[1]["candidates"][0]["category"] for c in ("E", "X", "ST", None)], ["E", None, None, None])
    got = ard(*[idea(n) for n in range(1, 28)])[0]
    expect("past its cap", (len(got["candidates"]), got["report"]), (25, ["Candidate 26 dropped \u2014 past the cap", "Candidate 27 dropped \u2014 past the cap"]))
    expect("its contract", (ard(idea(where={"components": ["shop-api"], "contract": "ard.md [AD#1]"}))[0]["report"], ard(idea(where={"components": ["shop-api"], "contract": "ard-pay.md [AD#2]"}))[0]["report"]), (["Candidate 1 dropped \u2014 its contract names no interface row"], []))
    expect("nothing to say", ard()[0]["line"], "threat-modeler: EMPTY \u2014 no candidate threat")

    # the brief is read as its shape gives it, or not at all, and no word of it is told
    def why(brief, agent="design-threat-modeler"):
        try:
            read_brief(brief, agent)
        except Stop as e:
            return str(e)
    for what, old, new_, want in (("another agent's", "Review this design's threats.", "Propose threats for this architecture.", "the brief does not open with this agent's first line"), ("a line before it", "Review", "\nReview", "the brief does not open with this agent's first line"),
                                  ("a label twice", "Cap: 15", "Cap: 15\nHeld entries: none", "the field Held entries stands in the brief twice"), ("a label missing", "Context threats: none\n", "", "the field Code scan stands out of its order in the brief, or one before it is missing"),
                                  ("the last one missing", "Cap: 15\n", "", "the brief has no field Cap"), ("a title that broke its line", "  [[ACME-1]] [TH#5] Held entries: no", "  [[ACME-1]] [TH#5] x\nHeld entries: no", "the field Held entries stands out of its order in the brief, or one before it is missing"),
                                  ("one that opens no field", "  8. two", "8. two", "a line of the brief opens with no field's label"), ("an item with no ref", "  [[ACME-1]] [TH#6] Ans", "  [TH#6] Ans", "an item of the field Deferred threats has not the form that field gives it"),
                                  ("an id with a space", "  shop:web \u2014", "  shop web \u2014", "an item of the field Component set has not the form that field gives it"), ("a cap nobody set", "Cap: 15", "Cap: 99", "the field Cap is not 15"), ("another scope", "Scope: epic", "Scope: all", "the field Scope is neither prd nor epic"),
                                  ("two targets", "Target: shop-api", "Target: shop-api\n  shop:web", "the field Target is no component's id")):
        expect("a brief with " + what, (DESIGN_BRIEF.count(old), why(DESIGN_BRIEF.replace(old, new_))), (1, want))
    expect("both briefs", (why(DESIGN_BRIEF), why(DESIGN_BRIEF.replace("\n", "\r\n")), why(ARD_BRIEF, "threat-modeler")), (None, None, None))

    # as it is called
    import subprocess
    with tempfile.TemporaryDirectory() as tmp:
        at = lambda name: os.path.join(tmp, name)
        for name, text in (("brief", DESIGN_BRIEF), ("reply", reply([answer(4)])), ("old", "status: OK\n")):
            with open(at(name), "w", encoding="utf-8") as fh:
                fh.write(text)
        with open(at("bytes"), "wb") as fh:
            fh.write(b"\xff\xfe")
        call = lambda *args: subprocess.run([sys.executable, os.path.abspath(__file__), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        usual = ("--agent", "design-threat-modeler", "--brief", at("brief"), "--out", at("out"))
        r = call(*usual, "--reply", at("reply"))
        with open(at("out"), encoding="utf-8") as fh:
            expect("the call", (r.returncode, json.loads(r.stdout)["out"], json.load(fh)["answers"][0]["rule"], r.stderr), (0, at("out"), "R", b""))
        r = call(*usual[:5], at("none"), "--reply", at("old"), "--reused")
        expect("an older reply writes nothing", (r.returncode, json.loads(r.stdout)["status"], json.loads(r.stdout)["out"], os.path.exists(at("none"))), (0, "OLDER", None, False))
        r = call(*usual[:4])
        expect("a brief by itself", (r.returncode, json.loads(r.stdout), r.stderr), (0, {"brief": "read"}, b""))
        with open(at("wrong"), "w", encoding="utf-8") as fh:
            fh.write(DESIGN_BRIEF + "SEC#9 stands behind it\n")
        r = call(*usual[:3], at("wrong"))
        expect("one that is wrong", (r.returncode, r.stdout, r.stderr), (2, b"", b"threat-reply: not run (a line of the brief opens with no field's label)\n"))
        with open(at("half"), "w", encoding="utf-8") as fh:
            fh.write(reply([answer(4)]).replace("Asks who", "Asks \\ud800who"))
        r = call(*usual, "--reply", at("half"))
        expect("half a character is written", (r.returncode, json.loads(r.stdout)["status"]), (0, "OK"))
        for what, args in (("no reply", usual), ("a reply that is not there", (*usual, "--reply", at("x"))), ("no text", (*usual, "--reply", at("bytes"))), ("another agent", ("--agent", "SEC#9", *usual[2:], "--reply", at("reply"))), ("a brief that is none", ("--agent", "design-threat-modeler", "--brief", at("reply"), "--reply", at("reply"), "--out", at("out"))),
                           ("a flag nobody knows", (*usual, "--reply", at("reply"), "--SEC#9")), ("a place that cannot be written", (*usual[:5], at("no/where"), "--reply", at("reply")))):
            r = call(*args)
            expect("not run: " + what, (r.returncode, r.stdout, r.stderr.startswith(b"threat-reply: not run ("), r.stderr.count(b"\n"), b"SEC#9" in r.stderr), (2, b"", True, 1, False))

    # the texts that send the brief, answer it and go on with what is printed here, where this script stands in its repository beside them
    plugins = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if os.path.exists(os.path.join(os.path.dirname(plugins), "scripts", "reference-parts.py")):
        def text_at(*parts):
            with open(os.path.join(plugins, *parts), encoding="utf-8") as fh:
                return fh.read()
        shape_of = lambda v: {k: shape_of(x) for k, x in v.items()} if isinstance(v, dict) else [shape_of(v[0])] if isinstance(v, list) and v and isinstance(v[0], dict) else [] if isinstance(v, list) else ""
        first = lambda v: {k: first(x) for k, x in v.items()} if isinstance(v, dict) else [first(x) for x in v] if isinstance(v, list) else v.split(" | ")[0] if isinstance(v, str) else v
        for agent, plugin, walk, brief in (("design-threat-modeler", "dev-workflows", "design-threat-review.md", DESIGN_BRIEF), ("threat-modeler", "product-workflows", "create-ard-threat-model.md", ARD_BRIEF)):
            definition, known = text_at(plugin, "agents", agent + ".md"), AGENTS[agent]
            sent = re.search(r"(?s)```text\n(.*?)\n```", definition).group(1).split("\n")
            expect(agent + "'s file gives the brief as it is read here", (sent[0], tuple(re.match(r"[A-Z][a-z ]+(?=:)", line).group(0) for line in sent[1:] if line), sent[-1]), (known["title"], known["fields"], "Cap: %d" % known["cap"]))
            example = json.loads(re.search(r"(?s)```json\n(.*?)\n```", definition).group(1))
            wanted = json.loads(json.dumps(known["shape"]))
            if agent == "threat-modeler":
                expect("its Where has no interface", "interface" in wanted["candidates"][0]["where"], False)
            expect(agent + "'s file gives the reply as it is read here", shape_of(example), wanted)
            example = first(example)
            for item_ in example.get("answers", []) + example["candidates"]:
                item_["where"]["components"] = ["shop-api"]
            for item_ in example.get("answers", []):
                item_["answers"] = ref(4)
            got = check(agent, brief, json.dumps(example))[0]
            expect(agent + "'s example is kept", (got["status"], got["report"], [x["proposed"] for x in got["answers"] + got["candidates"]]), ("OK", [], ["mitigated"] * len(example.get("answers", []) + example["candidates"])))
            sent_by = text_at(plugin, "references", walk)
            expect(walk + " calls this script, and reads no other form", ("--agent '%s' --brief '<brief>' --reply '<reply>'" % agent in sent_by, "YAML" in sent_by, "YAML" in definition), (True, False, False))
            expect(walk + " has the brief checked first", "--agent '%s' --brief '<brief>'\")" % agent in sent_by, True)
            labels = re.findall(r"(?m)^ +> ([A-Z][a-z ]+): ", sent_by[sent_by.index(known["title"]):])
            expect(walk + " sends the fields in their order", tuple(labels[:len(known["fields"])]), known["fields"])
            expect(walk + " names the statuses", [s_ for s_ in ("OK", "EMPTY", "ERROR") if "- `%s`" % s_ not in sent_by], [])
        rules = text_at("workflows-core", "references", "threat-model-format.md")
        section = rules[rules.index("## 9. "):rules.index("## 10. ")]
        expect("format section 9 has the two patterns", ("`%s`" % FINDING in section, "`%s`" % REGISTER in section), (True, True))
        expect("and the lines that withhold", [t for t in (WITHHELD, "its error text withheld: ", "candidates over the cap, titles withheld \u2014 the overflow held", "caller input \u2014 <agent>'s notice withheld: ") if t not in section], [])
        skill = text_at("workflows-core", "skills", "threat-reply", "SKILL.md")
        expect("the skill says what each key is", [k for k in run_keys() if "`%s`" % k not in skill], [])

    for f in failures:
        print("FAIL " + f)
    print("threat-reply selftest: %d/%d passed" % (ran[0] - len(failures), ran[0]))
    return 1 if failures else 0


def run_keys():
    return (*check("threat-modeler", ARD_BRIEF, "")[0], "out")


if __name__ == "__main__":
    sys.exit(main())
