#!/usr/bin/env python3
"""trace-check.py -- hold what a conformance-tracer wrote against what it was asked, before anything is taken from it.

  trace-check.py <answer> [<asked>]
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

Exit 0: both files were read, whatever was found. Exit 2: the call was wrong, a file could not be read, or <asked> holds no
requirement this program can find; the message says which, and nothing was tested. Standard library only.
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


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if not 1 <= len(argv) <= 2 or any(a.startswith("--") or not a for a in argv):
        print("usage: trace-check.py <answer> [<asked>] | --selftest", file=sys.stderr)
        return 2
    try:
        texts = [read(path) for path in argv]
    except OSError as e:
        print("trace-check: %s cannot be read: %s" % (e.filename, e.strerror), file=sys.stderr)
        return 2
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
        for argv in ((), ("--help",), ("",), (paths[0],) * 3):
            eq("usage %d" % len(argv), run(*argv), (2, "", True))
    if bad:
        print("trace-check selftest: FAIL\n  " + "\n  ".join(bad))
        return 1
    print("trace-check selftest: PASS (%d checks)" % n[0])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
