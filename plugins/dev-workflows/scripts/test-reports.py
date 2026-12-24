#!/usr/bin/env python3
"""Test reports: what one Maven or Gradle run's own JUnit XML says each test did.

Usage:
  test-reports.py mark --dir <run directory> --to <file>
  test-reports.py read --dir <run directory> --since <file>
  test-reports.py --selftest

A green Maven or Gradle run names no passing test on its console, and Gradle, or Maven under -q, prints no count either.
Both write a report per test class: target/surefire-reports/TEST-*.xml and build/test-results/<task>/TEST-*.xml.

mark records in <file> which reports stand under the directory before the run. read prints what the reports written since
say, and leaves out every report that stands as mark found it: one a task that did not run, or a class since deleted, left
behind. The two are told apart by each file's own time, size and inode, never by a clock, which a mounted repository may
not share with this machine.

read prints, one test per line under each heading, a heading with nothing under it left out:
  reports: <n> written by this run, <m> left by an earlier one
  Total <n>, Passing <n>, Failing <n>, Skipped <n>
  passing:                 <classname>#<name>
  failing:                 <classname>#<name> — <the failure's first line, at most 200 characters>
  skipped:                 <classname>#<name>
  printed more than once:  <classname>#<name> (<times>)
  unreadable:              <path>: <why>
The counts are of test cases, the lists of names. A name that failed once is failing, however often it also passed; one
Surefire re-ran until it passed is passing, as Surefire counts it. A line break in a name is one space, and the hash Java
prints for an object that has no text of its own, Foo@1b6d3586, is Foo@*, since each run has another.

Exit codes: 0 done; 3 no report was written since mark, or none that was can be read (what there is to say is printed all
the same); 2 cannot run. Reads only, save mark's <file>. No program is started, and a report that declares a document type
is not read. Standard library only.
"""

import argparse
import json
import os
import re
import sys
import tempfile
from xml.parsers import expat

SKIPPED_DIRS = {".git", ".gradle", ".venv", "venv", "node_modules", "vendor"}
# A build directory is entered for its reports alone: what else it holds is the build's own, copies of test resources too.
REPORTS_IN = {"target": "surefire-reports", "build": "test-results"}
HASH = re.compile(r"(?<=[\w;\]])@[0-9a-f]{5,8}(?![\w.])")


class CannotRun(Exception):
    pass


def reports(top):
    """{path relative to top: [mtime_ns, size, inode]} of every report under it."""
    if not os.path.isdir(top):
        raise CannotRun("not a directory: " + top)
    found = {}

    def take(folder):
        for entry in listing(folder):
            if entry.name.startswith("TEST-") and entry.name.endswith(".xml") and entry.is_file():
                st = entry.stat()
                found[os.path.relpath(entry.path, top)] = [st.st_mtime_ns, st.st_size, st.st_ino]

    for here, dirs, _ in os.walk(top):
        for name in [d for d in dirs if d in REPORTS_IN]:
            folder = os.path.join(here, name, REPORTS_IN[name])
            if name == "target":
                take(folder)
            else:
                for task in listing(folder):
                    if task.is_dir():
                        take(task.path)
        dirs[:] = [d for d in dirs if d not in SKIPPED_DIRS and d not in REPORTS_IN]
    return found


def listing(folder):
    try:
        return sorted(os.scandir(folder), key=lambda e: e.name)
    except (FileNotFoundError, NotADirectoryError):
        return []


def one_line(s):
    return " ".join(HASH.sub("@*", s).split())


def cases(path):
    """[(name, outcome, first failure line)] of one report; raises CannotRun where it cannot be read whole."""
    out, stack, now = [], [], {}

    def start(tag, attrs):
        parent = stack[-1] if stack else None
        stack.append(tag)
        if tag == "testsuite":
            now["suite"] = attrs.get("name", "")
        elif tag == "testcase":
            who = one_line(attrs.get("classname") or now.get("suite", ""))
            what = one_line(attrs.get("name", ""))
            now.update(name=who + "#" + what if who and what else who or what, outcome="passing", line="", body=None)
        elif parent == "testcase" and tag in ("failure", "error"):
            if now["outcome"] != "failing":
                now.update(outcome="failing", line=attrs.get("message", ""), body="")
        elif parent == "testcase" and tag == "skipped" and now["outcome"] == "passing":
            now["outcome"] = "skipped"

    def data(s):
        if stack[-1] in ("failure", "error") and now.get("body") is not None and len(now["body"]) < 4000:
            now["body"] += s

    def end(tag):
        stack.pop()
        if tag in ("failure", "error") and now.get("body") is not None:
            lines = [x for x in (now["line"] + "\n" + now["body"]).splitlines() if x.strip()]
            now.update(line=one_line(lines[0])[:200] if lines else "", body=None)
        elif tag == "testcase":
            out.append((now["name"], now["outcome"], now["line"]))

    def doctype(*_):
        raise CannotRun("it declares a document type, which no test report does")

    p = expat.ParserCreate()
    p.StartElementHandler, p.EndElementHandler, p.CharacterDataHandler = start, end, data
    p.StartDoctypeDeclHandler = doctype
    try:
        with open(path, "rb") as fh:
            p.ParseFile(fh)
    except (OSError, expat.ExpatError) as e:
        raise CannotRun(str(e))
    return out


def read(top, before):
    """(lines to print, exit code)"""
    now = reports(top)
    new = [p for p in sorted(now) if now[p] != before.get(p)]
    lines = ["reports: %d written by this run, %d left by an earlier one" % (len(new), len(now) - len(new))]
    if not new:
        return lines, 3
    count = {"passing": 0, "failing": 0, "skipped": 0}
    times, outcome, why, unread = {}, {}, {}, []
    rank = ("skipped", "passing", "failing")
    for path in new:
        try:
            found = cases(os.path.join(top, path))
        except CannotRun as e:
            unread.append("%s: %s" % (one_line(path), e))
            continue
        for name, result, line in found:
            count[result] += 1
            times[name] = times.get(name, 0) + 1
            if rank.index(result) > rank.index(outcome.get(name, "skipped")) or name not in outcome:
                outcome[name], why[name] = result, line
    lines.append("Total %d, Passing %d, Failing %d, Skipped %d"
                 % (sum(count.values()), count["passing"], count["failing"], count["skipped"]))
    for kind in ("passing", "failing", "skipped"):
        names = sorted(n for n in outcome if outcome[n] == kind)
        lines += [kind + ":"] * bool(names)
        lines += [n + (" — " + (why[n] or "(no failure line)") if kind == "failing" else "") for n in names]
    twice = sorted(n for n in times if times[n] > 1)
    lines += ["printed more than once:"] * bool(twice) + ["%s (%d)" % (n, times[n]) for n in twice]
    lines += ["unreadable:"] * bool(unread) + unread
    return lines, 3 if len(unread) == len(new) else 0


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            before = json.load(fh)
    except (OSError, ValueError) as e:
        raise CannotRun("the mark cannot be read: %s" % e)
    if not isinstance(before, dict):
        raise CannotRun("the mark is not one this script wrote: " + path)
    return before


# ---------------------------------------------------------------- selftest

def selftest():
    failures = []

    def check(what, ok, got=None):
        if not ok:
            failures.append("%s: %r" % (what, got))

    def put(top, path, body):
        full = os.path.join(top, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(body)

    def suite(*rows):
        return '<?xml version="1.0" encoding="UTF-8"?>\n<testsuite name="s">%s</testsuite>\n' % "".join(rows)

    def case(name, inner="", cls="a.FooTest"):
        return '<testcase name="%s" classname="%s" time="0.1">%s</testcase>' % (name, cls, inner)

    with tempfile.TemporaryDirectory() as top:
        gradle, maven = "books/build/test-results/test/", "m/target/surefire-reports/"
        put(top, gradle + "TEST-old.xml", suite(case("gone")))
        put(top, maven + "TEST-a.FooTest.xml", suite(case("one"), case("two")))
        put(top, "node_modules/x/target/surefire-reports/TEST-n.xml", suite(case("n")))
        before = reports(top)
        check("both layouts are found, a dependency's is not", sorted(before) == [gradle + "TEST-old.xml", maven + "TEST-a.FooTest.xml"], before)
        check("nothing written since", read(top, before) == (["reports: 0 written by this run, 2 left by an earlier one"], 3), read(top, before))

        put(top, "build/resources/test/target/surefire-reports/TEST-copy.xml", suite(case("copy")))
        put(top, "build/test-results/TEST-astray.xml", suite(case("astray")))
        check("a copy of a test resource is no report", read(top, before)[1] == 3, read(top, before))

        put(top, gradle + "TEST-a.xml", suite(
            case("adds()"),
            case("fails()", '<failure message="expected: 1&#10;but was: 2" type="x">trace</failure>'),
            case("no message", "<error>\n  boom\n  at a.b</error>"),
            case("silent", "<failure/>"), '<testcase name="no class"/>',
            case("fails twice", "<failure message='first'/><failure message='second'/><skipped/>"),
            case("off()", "<skipped/>"),
            case("flaky", '<flakyFailure message="m">t</flakyFailure><system-out><![CDATA[<!DOCTYPE html>]]></system-out>'),
            case("[1] a&#10;b, a.Foo@1b6d3586"), case("mail a@bad.com x@12345678901"),
            case("both", "<failure message='f'/>"), case("both"), case("twice"), case("twice"),
            case("", cls="a.Bar"), case("", "<error message='init'/>", cls="a.Baz")))
        lines, code = read(top, before)
        want = ["reports: 1 written by this run, 2 left by an earlier one", "Total 16, Passing 9, Failing 6, Skipped 1",
                "passing:", "a.Bar", "a.FooTest#[1] a b, a.Foo@*", "a.FooTest#adds()", "a.FooTest#flaky",
                "a.FooTest#mail a@bad.com x@12345678901", "a.FooTest#twice", "s#no class",
                "failing:", "a.Baz — init", "a.FooTest#both — f", "a.FooTest#fails twice — first", "a.FooTest#fails() — expected: 1",
                "a.FooTest#no message — boom", "a.FooTest#silent — (no failure line)",
                "skipped:", "a.FooTest#off()", "printed more than once:", "a.FooTest#both (2)", "a.FooTest#twice (2)"]
        check("each outcome", (lines, code) == (want, 0), (lines, code))

        # Written again with the same bytes is written by this run: the time tells, whatever the clocks say.
        again = reports(top)
        st = os.stat(os.path.join(top, maven, "TEST-a.FooTest.xml"))
        os.utime(os.path.join(top, maven, "TEST-a.FooTest.xml"), ns=(st.st_atime_ns, st.st_mtime_ns - 10 ** 12))
        lines, code = read(top, again)
        check("a rewritten report under an older time", code == 0 and lines[0].startswith("reports: 1 written") and "a.FooTest#two" in lines, lines)

        again = reports(top)
        put(top, maven + "TEST-cut.xml", suite(case("one"))[:60])
        put(top, maven + "TEST-dtd.xml", '<!DOCTYPE x [<!ENTITY e "v">]>\n' + suite(case("&e;"))[39:])
        lines, code = read(top, again)
        check("a report that cannot be read is named", code == 3 and lines[1].startswith("Total 0,") and lines[2] == "unreadable:"
              and [x.split(":")[0] for x in lines[3:]] == [maven + "TEST-cut.xml", maven + "TEST-dtd.xml"]
              and "document type" in lines[4], lines)
        put(top, maven + "TEST-none.xml", suite())
        check("a report of no test beside them is read", read(top, again)[1] == 0, read(top, again))

        mark = os.path.join(top, "mark")
        check("mark", main(["mark", "--dir", top, "--to", mark]) == 0 and load(mark) == reports(top))
        sys.stderr.flush()
        keep, sys.stderr = sys.stderr, open(os.devnull, "w")
        try:
            check("no mark", main(["read", "--dir", top, "--since", mark + "x"]) == 2)
            check("no directory", main(["mark", "--dir", top + "x", "--to", mark]) == 2)
        finally:
            sys.stderr.close()
            sys.stderr = keep

    if failures:
        for f in failures:
            print("FAIL " + f, file=sys.stderr)
        return 1
    print("PASS")
    return 0


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    ap = argparse.ArgumentParser(prog="test-reports.py", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, other in (("mark", "--to"), ("read", "--since")):
        s = sub.add_parser(name)
        s.add_argument("--dir", required=True)
        s.add_argument(other, required=True, dest="file")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "mark":
            found = reports(args.dir)
            with open(args.file, "w", encoding="utf-8") as fh:
                json.dump(found, fh)
            return 0
        lines, code = read(args.dir, load(args.file))
        sys.stdout.flush()
        sys.stdout.buffer.write(("\n".join(lines) + "\n").encode("utf-8", errors="backslashreplace"))
        sys.stdout.buffer.flush()
        return code
    except CannotRun as e:
        print("test-reports: %s" % e, file=sys.stderr)
    except Exception as e:
        # Every other failure is "cannot run" too: exit 1 would read as a failing suite.
        print("test-reports: %s: %s" % (type(e).__name__, e), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
