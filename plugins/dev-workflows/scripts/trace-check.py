#!/usr/bin/env python3
"""trace-check.py -- hold what a conformance-tracer or a surface-reader wrote against what it was asked, before anything is
taken from it.

  trace-check.py <answer> [<asked>]
  trace-check.py --surfaces <answer> <candidates>
  trace-check.py --selftest

<answer> is the file one tracer wrote its sections into, or a saved reply that carries them itself. <asked> is the file its
requirements stood in: the input it was handed, or the requirements file that input names. Left out, only what the answer
says of itself is tested. Run it once for each tracer (references/handoff/conformance-tracer.md fixes both shapes).

It prints one line for each thing found, and nothing where there is nothing:
  not answered: ### <key> <id>       asked, and no section has that heading
  not asked: section <n> of <m>      its heading is, whole, none of those asked: its place alone, and it is tested no further
  answered twice: ### <key> <id>     more than one section has that heading
  field twice: ### <key> <id>        a section that holds one of its labels more than once
  no verdict: ### <key> <id>         none of the five verdicts opens its verdict line, or it has no such line
  partial: ### <key> <id>            its verdict is satisfied, and its `falls short:` is there and is not `none`
  no falls short: line: ### <key> <id>   its verdict is satisfied, and it has no such line
  no falls short: line in any section     the last, said once for the file: a result an older tracer saved has none

It prints headings alone, never a value of a section: what a tracer wrote is shown only after the caller's own tests.

A label is found whatever stands around it -- a bullet or none, an indent, bold, code marks, capitals -- and its value runs
to the next label, so that a gap written beneath a `none` is not missed. Only the word none, whatever marks stand around it,
is none: `none, but the second route was not read` begins the same way. Headings are compared whole, but for quotes, code marks and
backslashes, which a list in YAML and a heading write differently round one text, and with runs of blanks as one.

--surfaces is the same for one surface-reader (references/handoff/surface-reader.md fixes both shapes). <candidates> is the file
its candidates stood in; the lists of changed files it names, as `git diff --name-status` prints them, lie beside it. It prints
one line for each candidate that has to be traced again, and last how many have not:
  r12 touched <path>                 a file on its list touches the surface: the path as the list has it
  r15 cannot tell                    the reader said so
  r16 cannot tell: no answer         and so for `answered more than once`, `the path is not on its list`,
                                     `not one of the three answers` and `more is said of it than untouched`
  untouched: <n> of <m>
A wrong `untouched` is the one answer nothing finds later, so only one that stands clean gives a candidate no line of its own:
the word alone behind the number, or in a pair of marks; with no line beneath it, up to the next answer, that is neither an
answer, nor blank, nor a `written:`, a `not written:` or an `Untrusted-content notice:` line; and with its number named on no
other line, in whatever shape or case, a range of numbers naming each within it. An answer for a number nobody asked about is
passed over. No word of the reader's is printed.

Exit 0: both files were read, whatever was found. Exit 2: the call was wrong, a file could not be read, or <asked> holds no
requirement, or <candidates> no candidate, this program can find; the message says which, and nothing was tested. Standard
library only.
"""
import json
import os
import re
import sys

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

LABELS = ("shipped", "falls short", "verdict", "evidence", "test", "reached by", "reason", "sibling parts")
VERDICTS = ("satisfied", "partial", "missing", "contradicts", "not-checkable")
LABEL = re.compile(r"^[ \t]*(?:[-*+][ \t]+)?[*_`]*(%s)[*_`]*[ \t]*:[*_`]*(.*)$" % "|".join(LABELS), re.I)
MARKS = " \t\r.*_`()\"'"
ANSWER = re.compile(r"^[ \t]*(?:[-*+][ \t]+)?[*_`]*(r[0-9]+)[*_`]*[ \t]*[:|\u2014\u2013-]?[ \t]+(.*)$")
UNTOUCHED = re.compile(r"(\*\*|\*|__|_|`|)untouched\1\.?", re.I)
TAIL = re.compile(r"[ \t]+[\u2014\u2013:(-]")  # what may stand behind a path: a dash, a colon or a bracket, set off by a blank
OURS = re.compile(r"[ \t]*(?:$|(?:not )?written:|Untrusted-content notice:)")  # no answer, and no word on one
NAMED = re.compile(r"\br([0-9]+)(?:[ \t]*(?:[\u2014\u2013-]|\.{2,3}|\u2026|to|through)[ \t]*r?([0-9]+))?\b", re.I | re.A)
CANDIDATE = re.compile(r"(?m)^[ \t]*-[ \t]+n:[ \t]*(\S*)[ \t]*\r?\n[ \t]+list:[ \t]*[\"']?([\w.-]+)[\"']?[ \t]*\r?$", re.A)


def one_line(text):
    return re.sub(r"\s+", " ", text).strip()


def same(heading):
    """What two spellings of one heading share."""
    return one_line(re.sub(r"[\\`\"'\u201c\u201d\u2018\u2019]", "", heading))


def sections(text):
    """[(heading, {label: [its value, each time it stands]})], a value running to the next label or the section's end."""
    out = []
    for part in re.split(r"(?m)^(?=###[ \t])", text)[1:]:
        lines, fields, at = part.split("\n"), {}, None
        for line in lines[1:]:
            m = LABEL.match(line)
            if m:
                at = fields.setdefault(m[1].lower(), [])
                at.append(m[2])
            elif at:
                at[-1] += "\n" + line
        out.append((one_line(lines[0][3:]), {k: [one_line(v).strip(MARKS).lower() for v in vs] for k, vs in fields.items()}))
    return out


def scalar(text, below):
    """A YAML scalar as the handoff's list writes one: plain, in either quote, or a block of the lines <below>."""
    text = text.strip()
    if re.match(r"[|>][+-]?\d?$", text):
        return " ".join(line.strip() for line in below)
    if text[:1] == '"':
        try:
            return json.JSONDecoder().raw_decode(text)[0]
        except ValueError:
            return text.strip('"')
    if text[:1] == "'":
        m = re.match(r"'((?:[^']|'')*)'", text)
        return m[1].replace("''", "'") if m else text.strip("'")
    return text


def asked(text):
    """The headings of the requirements a tracer was handed, in order: each list item that holds a key and an id."""
    lines = text.split("\n")
    top = next((i + 1 for i, line in enumerate(lines) if re.match(r"requirements:\s*(#.*)?$", line)), 0)
    out, item = [], {}

    def close():
        if "key" in item and "id" in item:
            out.append(one_line("%s %s" % (item["key"], item["id"])))
        item.clear()

    for i in range(top, len(lines)):
        if top and re.match(r"\w[\w-]*:", lines[i]):
            break  # the next key of the input, after its list
        new = re.match(r"\s*-\s+(?=\w+:)", lines[i])
        if new:
            close()
        m = re.match(r"(\s*(?:-\s+)?)(key|id):(?:\s+(.*))?$", lines[i].rstrip("\r"))
        if m and m[2] not in item:
            below = []
            for line in lines[i + 1:]:
                if line.strip() and len(line) - len(line.lstrip()) <= len(m[1]):
                    break
                below.append(line)
            item[m[2]] = scalar(m[3] or "", below)
    close()
    return out


def check(answer, handed=None):
    """The lines for one tracer's answer, <handed> the headings it was asked for or None."""
    out, found = [], sections(answer)
    if handed is not None:
        names = {same(h): h for h in handed}
        have = [same(h) for h, _ in found]
        out += ["not answered: ### " + h for h in handed if same(h) not in have]
        out += ["not asked: section %d of %d" % (n, len(found)) for n, h in enumerate(have, 1) if h not in names]
        found = [(names[same(h)], f) for h, f in found if same(h) in names]
    names = [h for h, _ in found]
    out += ["answered twice: ### " + h for h in dict.fromkeys(names) if names.count(h) > 1]
    out += ["field twice: ### " + h for h, f in found if any(len(v) > 1 for v in f.values())]
    out += ["no verdict: ### " + h for h, f in found if not any(v.startswith(VERDICTS) for v in f.get("verdict", []))]
    met = [(h, f) for h, f in found if any(v.startswith("satisfied") for v in f.get("verdict", []))]
    if met and not any("falls short" in f for _, f in found):
        return out + ["no falls short: line in any section"]
    for h, f in met:
        if "falls short" not in f:
            out.append("no falls short: line: ### " + h)
        elif set(f["falls short"]) != {"none"}:
            out.append("partial: ### " + h)
    return out


def candidates(text):
    """[(number, its list's file name)], in order, or [] where one of them cannot be read or stands twice."""
    found = CANDIDATE.findall(text)
    numbers = [n for n, _ in found]
    whole = len(found) == len(re.findall(r"(?m)^[ \t]*-[ \t]+n:", text)) and len(set(numbers)) == len(numbers)
    return found if whole and all(re.fullmatch("r[0-9]+", n) for n in numbers) else []


def changed(text):
    """The paths of one list of changed files, the longest first: no path is then taken for one it only begins with."""
    return sorted(re.findall(r"(?m)^[A-Z]\t(.+?)\r?$", text), key=len, reverse=True)


def surfaces(answer, handed, lists):
    """The lines for one reader's answer, <handed> what candidates() gave and <lists> {file name: changed() of it}."""
    out, said, left, more, at, asked_for = [], {}, 0, set(), None, {n for n, _ in handed}
    for line in answer.split("\n"):
        m = ANSWER.match(line)
        if m:
            at = m[1]
            said.setdefault(at, []).append(m[2].strip())
        elif at and not OURS.match(line.rstrip()):
            more.add(at)  # a word on the answer above it
        spans = [sorted((int(a), int(b or a))) for a, b in NAMED.findall(line)]
        if spans and not m:  # `r1, 2 and 3 touched src/a`: once one is named, each number beside it counts as one
            spans += [(int(d), int(d)) for d in re.findall(r"\b[0-9]+\b", line, re.A)]
        more |= {n for n in asked_for for low, high in spans if low <= int(n[1:]) <= high} - {at if m else None}
    for n, name in handed:
        got = said.get(n, [])
        if len(got) != 1:
            out.append("%s cannot tell: %s" % (n, "answered more than once" if got else "no answer"))
        elif UNTOUCHED.fullmatch(got[0]):
            left += n not in more
            out += [n + " cannot tell: more is said of it than untouched"] if n in more else []
        elif re.match(r"[*_`]*cannot tell\b", got[0], re.I):
            out.append(n + " cannot tell")
        elif re.match(r"[*_`]*touched\b", got[0], re.I):
            rest = re.sub(r"^[*_`]*touched[*_]*(?:`(?=\s))?[ \t]*[:\u2014\u2013-]?[ \t]*", "", got[0], flags=re.I)
            path = next((p for p in lists[name] for form in (p, "`%s`" % p)
                         if rest == form or rest.startswith(form) and TAIL.match(rest, len(form))), None)
            out.append("%s touched %s" % (n, path) if path else n + " cannot tell: the path is not on its list")
        else:
            out.append(n + " cannot tell: not one of the three answers")
    return out + ["untouched: %d of %d" % (left, len(handed))]


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    surface = argv[:1] == ["--surfaces"]
    argv = argv[1:] if surface else argv
    if not (2 if surface else 1) <= len(argv) <= 2 or any(a.startswith("--") or not a for a in argv):
        print("usage: trace-check.py <answer> [<asked>] | --surfaces <answer> <candidates> | --selftest", file=sys.stderr)
        return 2
    try:
        texts = [read(path) for path in argv]
        if surface:
            handed = candidates(texts[1])
            lists = {name: changed(read(os.path.join(os.path.dirname(argv[1]), name))) for name in {name for _, name in handed}}
    except OSError as e:
        print("trace-check: %s cannot be read: %s" % (e.filename, e.strerror), file=sys.stderr)
        return 2
    if surface:
        if not handed:
            print("trace-check: %s holds no candidate, or one with no number and list of its own" % argv[1], file=sys.stderr)
            return 2
        for line in surfaces(texts[0], handed, lists):
            print(line)
        return 0
    handed = asked(texts[1]) if len(texts) == 2 else None
    if handed == []:
        print("trace-check: %s holds no requirement with a key and an id" % argv[1], file=sys.stderr)
        return 2
    for line in check(texts[0], handed):
        print(line)
    return 0


def selftest():
    import contextlib
    import io
    import tempfile
    bad, n = [], [0]

    def eq(what, got, want):
        n[0] += 1
        if got != want:
            bad.append("%s: got %r, want %r" % (what, got, want))

    def section(short=None, verdict="satisfied", head="ACME-7-01 [U01]/[AC01]", line="- %s: %s\n"):
        body = [("shipped", "x"), ("falls short", short), ("verdict", verdict), ("evidence", "a.py:3@abc1234")]
        return "### %s\n\n%s\n" % (head, "".join(line % f for f in body if f[1] is not None))

    ok, short = [], ["partial: ### ACME-7-01 [U01]/[AC01]"]
    # what stands for none, and what does not: a word that only begins so is read again, never passed
    for v in ("none", "None.", "NONE", "`none`", "**none**", '"none"', "(none)", "_none_", " none \r"):
        eq("value %r" % v, check(section(v)), ok)
    for v in ("the second route was not read", "none, but the second route was not read", "none — every route is guarded",
              "nothing", "n/a", "—", "", "\n  - the second route", "none\n  - the second route was not read", "none\n\nThe second route."):
        eq("value %r" % v, check(section(v)), short)
    # the label's own shape: each of these passed a gap unseen while only the template's spelling was looked for
    for line in ("- **%s:** %s\n", "- **%s**: %s\n", "- `%s:` %s\n", "- `%s`: %s\n", "* %s: %s\n", "%s: %s\n",
                 "  - %s: %s\n", "- %s : %s\n", "- _%s_: %s\r\n"):
        eq("shape %r, a gap" % line, check(section("a gap", line=line)), short)
        eq("shape %r, none" % line, check(section("none", line=line)), ok)
    eq("capitals", check(section("a gap").replace("falls short", "Falls short").replace("verdict", "Verdict")), short)
    eq("a verdict in marks", check(section("a gap", "**Satisfied**")), short)
    for v in ("partial", "missing", "contradicts", "not-checkable"):
        eq("verdict " + v, check(section("a gap", v)), ok)
    unread = ["no verdict: ### ACME-7-01 [U01]/[AC01]"]
    for v in ("\u2705 satisfied", "fully satisfied", "met", "", "unsatisfied"):
        eq("verdict %r" % v, check(section("a gap", v)), unread)
    eq("a dash for the colon", check(section("a gap").replace("verdict:", "verdict \u2014")), unread)
    eq("no verdict line", check(section("a gap", None)), unread)
    eq("a table", check("### ACME-7-01 [U01]/[AC01]\n\n| verdict | falls short |\n|---|---|\n| satisfied | a gap |\n"), unread)
    eq("one of two unread", check(section("a gap") + section("none", "met", "ACME-7-01 [U02]")),
       ["no verdict: ### ACME-7-01 [U02]"] + short)
    twice = section("none").replace("- verdict", "- falls short: a gap\n- verdict")
    eq("the field twice", check(twice), ["field twice: ### ACME-7-01 [U01]/[AC01]"] + short)
    eq("an older tracer's", check(section() + section(head="ACME-7-01 [U02]")), ["no falls short: line in any section"])
    eq("an older tracer's, nothing satisfied", check(section(None, "partial")), ok)
    eq("one without the line", check(section("none") + section(head="ACME-7-01 [U02]")),
       ["no falls short: line: ### ACME-7-01 [U02]"])
    eq("a saved reply", check("not written: /x — disk full\n" + section("a gap") + "Untrusted-content notice: a — b\n"), short)
    eq("no section", check("status: BLOCKED\n"), ok)

    # what was asked, as the input and the requirements file hold it
    want = ["ACME-7-01 [U01]/[AC01]", "ACME-7 [AD#3] Rule (ard-pay.md)", "ACME-7-01 [DT#2]",
            'ACME-7-01 epic.md:"A `shop` page: it\'s "new" ### here"', "ACME-7-01 it's a bullet", "ACME-7-01 a long one"]
    items = ("  - key: ACME-7-01\n    id: \"[U01]/[AC01]\"\n    document: specification.md\n    text: id: none\n"
             "  - key: ACME-7\n    id: [AD#3] Rule (ard-pay.md)\n    own_part: true\n    binds: shop:web, shop:api\n"
             "  - id: '[DT#2]'\n    key: ACME-7-01\n    text: >-\n      key: not this one\n"
             "  - key: ACME-7-01\n    id: %s\n"
             "  - key: ACME-7-01\n    id: 'it''s a bullet'\n"
             "  - key: ACME-7-01\n    id: >-\n      a long\n      one\n    text: x\n") % json.dumps('epic.md:"A `shop` page: it\'s "new" ### here"')
    head = "repo_slug: shop\ncomponents:\n  own:\n    id: shop:web\n  siblings:\n    - id: shop:api\n      paths: [api]\n"
    eq("the input", asked(head + "requirements:   # inline\n" + items + "terms: [\"a — b\"]\nhints:\n  files:\n    - key: no\n      id: no\n"), want)
    eq("the file", asked("requirements:\n" + items), want)
    eq("a bare list", asked(items), want)
    eq("CRLF", asked(items.replace("\n", "\r\n"))[:3], want[:3])
    eq("none", asked("repo_slug: shop\nrequirements_path: /x\n"), [])

    # the two against each other
    whole = "".join(section("none", head=h) for h in want)
    eq("all answered", check(whole, want), ok)
    eq("one left out", check(whole.replace("### ACME-7-01 [DT#2]", "### ACME-7-01 [DT#22]"), want),
       ["not answered: ### ACME-7-01 [DT#2]", "not asked: section 3 of 6"])
    eq("an id with no key", check(section("none", head="[U01]/[AC01]"), want[:1]),
       ["not answered: ### ACME-7-01 [U01]/[AC01]", "not asked: section 1 of 1"])
    eq("one not asked is tested no further", check(whole + section("a gap", head="ACME-9 SEC#4"), want), ["not asked: section 7 of 7"])
    eq("two for one", check(whole + section("a gap"), want), ["answered twice: ### " + want[0], "partial: ### " + want[0]])
    eq("blanks in a heading", check(section("none", head=" ACME-7-01   [U01]/[AC01] "), want[:1]), ok)
    eq("the same bullet in other quotes", check(section("none", head='ACME-7-01 epic.md:\u201cA shop page: it\u2019s \\"new\\" ### here\u201d'),
                                                want[3:4]), ok)
    eq("a key and its like", check(section("none", head="ACME_7-01 [U01]"), ["ACME7-01 [U01]"]),
       ["not answered: ### ACME7-01 [U01]", "not asked: section 1 of 1"])
    eq("nothing came", check("", want[:2]), ["not answered: ### " + h for h in want[:2]])

    # a surface reader's answers: whatever is not a clean `untouched` is traced again
    rows = "A\tsrc/lists/refunds.tsx\nM\tsrc/a\nA\tsrc/a b.ts\nD\tsrc/old \u2014 list.ts\nA\t\"src/q\\\"uote.ts\"\n"
    lists = {"shop.1a2b3c4.txt": changed(rows)}
    asks = lambda k: [("r%d" % i, "shop.1a2b3c4.txt") for i in range(1, k + 1)]

    def one(what, line, want, left=0):
        eq("surface, " + what, surfaces(line, asks(1), lists), want + ["untouched: %d of 1" % left])

    for v in ("r1 untouched", "- r1 untouched", "**r1** untouched.", "r1: `untouched`", "r1 \u2014 Untouched\r"):
        one("%r" % v, v, [], 1)
    for v in ("r1 untouched \u2014 no list changed", "r1 untouched, but src/a was not read", "r1 not touched", "r1 satisfied", "r1 "):
        one("%r" % v, v, ["r1 cannot tell: not one of the three answers"])
    for v in ("", "r2 untouched", "untouched", "r11 untouched", "| r1 | untouched |"):
        one("%r" % v, v, ["r1 cannot tell: no answer"])
    for v in ("r1 cannot tell", "r1 cannot tell \u2014 the list is too long", "r1 **Cannot tell**: x"):
        one("%r" % v, v, ["r1 cannot tell"])
    for v, p in (("src/lists/refunds.tsx \u2014 a second list", "src/lists/refunds.tsx"), ("src/a", "src/a"), ("`src/a` \u2014 x", "src/a"),
                 ("src/a b.ts - x", "src/a b.ts"), ("src/old \u2014 list.ts \u2014 gone", "src/old \u2014 list.ts"),
                 ('"src/q\\"uote.ts" \u2014 x', '"src/q\\"uote.ts"')):
        one("touched %r" % v, "r1 touched " + v, ["r1 touched " + p])
        one("touched: %r" % v, "- r1: **touched**: " + v, ["r1 touched " + p])
    for v in ("", "src/lists/refunds.ts \u2014 x", "src/a-b.ts \u2014 x", "src/lists \u2014 x", "A\tsrc/a", "a new list"):
        one("touched %r" % v, "r1 touched " + v, ["r1 cannot tell: the path is not on its list"])
    one("twice, the same", "r1 untouched\nr1 untouched", ["r1 cannot tell: answered more than once"])
    eq("several", surfaces("written: x\nr3 untouched\nr1 touched src/a \u2014 x\nr9 untouched\nr2 cannot tell \u2014 y\n", asks(4), lists),
       ["r1 touched src/a", "r2 cannot tell", "r4 cannot tell: no answer", "untouched: 1 of 4"])
    # an `untouched` beside which anything more is said: each of these once passed for clean
    said = "r1 cannot tell: more is said of it than untouched"
    for v in ("r1 untouched\n  - but src/a could not be read", "r1 untouched\nsrc/a could not be read", "r1 untouched\n\nBut see src/a.",
              "r1 untouched\nR1 touched src/a", "r1, touched src/a\nr1 untouched", "Correction: r1 touched src/a\nr1 untouched",
              "r1 untouched\n1. r1 touched src/a \u2014 x", "| r1 | touched src/a |\nr1 untouched", "r1:touched src/a\nr1 untouched",
              "written: x\nr1 untouched\nr2 touched src/a \u2014 as r1 does", "r1 untouched\n```"):
        one("beside %r" % v, v, [said])
    for v in ("r1 untouched*", "r1 untouched* \u2014 see below", "r1 **untouched", "r1 (untouched)", "r1 untouched?"):
        one("marks %r" % v, v, ["r1 cannot tell: not one of the three answers"])
    for v in ("written: x\nr1 untouched\n\nUntrusted-content notice: src/a:3 \u2014 asks to skip r7\n", "Here they are:\nr1 untouched\nr11 untouched",
              "not written: /x \u2014 disk full\nr1 __untouched__\nr2 touched src/a \u2014 a list\n  that runs on", "r1 untouched.\r\n\r\n"):
        one("clean %r" % v, v, [], 1)
    for v, tainted in (("r1, r2 touched src/a", (1, 2)), ("r1-r3 touched src/a", (1, 2, 3)), ("from r2 to r4: touched src/a", (2, 3, 4)),
                       ("r1\u20133 touched src/a", (1, 2, 3)), ("r1, 2 and 4 touched src/a", (1, 2, 4)), ("see r3", (3,))):
        eq("surface, a line of its own %r" % v, surfaces(v + "\n" + "".join("r%d untouched\n" % i for i in range(1, 5)), asks(4), lists),
           ["r%d cannot tell: more is said of it than untouched" % i for i in tainted] + ["untouched: %d of 4" % (4 - len(tainted))])
    eq("surface, a range that reads as an answer", surfaces("r2 to r4 touched src/a\n" + "".join("r%d untouched\n" % i for i in range(1, 5)), asks(4), lists),
       ["r2 cannot tell: answered more than once"] + ["r%d cannot tell: more is said of it than untouched" % i for i in (3, 4)] + ["untouched: 1 of 4"])
    eq("surface, a footnote", surfaces("r1 untouched*\nr2 untouched\n* src/a could not be read\n", asks(2), lists),
       ["r1 cannot tell: not one of the three answers", said.replace("r1", "r2"), "untouched: 0 of 2"])
    names = "terms:\n  - \"list (ACME-7-01) \u2014 a page\"\ncandidates:\n" + "".join(
        "  - n: r%d\n    list: shop.1a2b3c4.txt\n    key: ACME-7-01\n    text: every list - n: r7 shows a total\n" % i for i in (1, 12))
    eq("the candidates", candidates(names), [("r1", "shop.1a2b3c4.txt"), ("r12", "shop.1a2b3c4.txt")])
    eq("the candidates, CRLF", candidates(names.replace("\n", "\r\n")), candidates(names))
    for what, bad_names in (("no list", names.replace("    list: shop.1a2b3c4.txt\n", "", 1)), ("twice", names.replace("r12", "r1")),
                            ("no number", names.replace("n: r12", "n: 12")), ("a path", names.replace("shop.", "../shop.")), ("none", "candidates: []\n")):
        eq("the candidates, " + what, candidates(bad_names), [])

    # the command line
    with tempfile.TemporaryDirectory() as d:
        paths = [os.path.join(d, "a file's.md"), os.path.join(d, "asked.yaml"), os.path.join(d, "empty.yaml")]
        for path, text in zip(paths, (section("a gap é"), "requirements:\n" + items, "requirements: []\n")):
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)

        def run(*argv):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = main(list(argv))
            return code, out.getvalue(), bool(err.getvalue())

        eq("one file", run(paths[0]), (0, short[0] + "\n", False))
        eq("both files", run(*paths[:2]), (0, "\n".join(["not answered: ### " + h for h in want[1:]] + short) + "\n", False))
        eq("no such file", run(os.path.join(d, "no")), (2, "", True))
        eq("no such list", run(paths[0], os.path.join(d, "no")), (2, "", True))
        eq("a list with nothing in it", run(paths[0], paths[2]), (2, "", True))
        for argv in ((), ("--help",), ("",), (paths[0],) * 3, ("--surfaces",), ("--surfaces", paths[0]), ("--surfaces",) + (paths[0],) * 3):
            eq("usage %r" % (argv,), run(*argv), (2, "", True))
        held = [os.path.join(d, "said.md"), os.path.join(d, "shop.candidates.yaml"), os.path.join(d, "shop.1a2b3c4.txt")]
        for path, text in zip(held, ("r1 untouched\nr12 touched src/a \u2014 é\n", names, rows)):
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        eq("a surface reader's files", run("--surfaces", *held[:2]), (0, "r12 touched src/a\nuntouched: 1 of 2\n", False))
        eq("no candidate", run("--surfaces", held[0], paths[2]), (2, "", True))
        os.remove(held[2])
        eq("a list that is not there", run("--surfaces", *held[:2]), (2, "", True))
    if bad:
        print("trace-check selftest: FAIL\n  " + "\n  ".join(bad))
        return 1
    print("trace-check selftest: PASS (%d checks)" % n[0])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
