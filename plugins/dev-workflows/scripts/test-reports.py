#!/usr/bin/env python3
"""Test reports: what one Maven or Gradle run's own JUnit XML says each test did.

Usage:
  test-reports.py mark --dir <run directory> --to <file>
  test-reports.py read --since <file> [--only maven|gradle]
  test-reports.py --selftest

A green Maven or Gradle run names no passing test on its console, and Gradle, or Maven under -q, prints no count either.
Both write a report per test class: target/surefire-reports/TEST-*.xml and build/test-results/<task>/TEST-*.xml, or, where
Gradle's build folder has another name, that folder's test-results/<task>/TEST-*.xml.

mark sets aside the reports an earlier Gradle run left, since a test task whose reports stand is up to date and runs no
test. It moves nothing but a TEST-*.xml file, from build/test-results/<task>/ to build/test-results/.dw-set-aside/<task>/,
never one reached through a symbolic link and none in a folder where git tracks a file, or may; it prints, for each
folder, how many it moved, or why it kept them. Maven's stay: Surefire runs whatever stands. read moves each back, its time
and its bytes untouched, where its task wrote no report since, and deletes it where the task did, as Gradle does; it never
writes over a report that stands. Where a run died between the two, the next mark or read there does that first. Under a
build folder of another name nothing is moved, since a test's own data can bear that name. mark records in <file> the
directory, the time and which reports stood under it, before it moves any.

One mark or read works on a folder at a time, by a lock on a small file it leaves in the temporary directory. That file
names the last mark made there: a read whose mark is not the last says so, reads nothing and moves nothing.

read looks in that same directory, wherever it is called from, and counts only a report it can place in the run. A report
that stands as mark found it was left behind, by a task that did not run or a class since deleted: each file's own time,
size and inode tell, never a clock, which a mounted repository may not share with this machine. Two more are refused, and
named: one whose own timestamp is from before the mark, as a build cache restores it (that is the test's clock, this
machine's; a stamp with no zone is read as the latest it can be, and five seconds are let pass), and one in a folder mark
could not list. The tests that only such a Gradle report holds are listed apart, with its path: whether its task was
skipped, or the test is gone, is the build's output to say.

read prints, one entry per line under each heading, a heading with nothing under it left out:
  reports: <n> written by this run, <m> left by an earlier one
  Total <n>, Passing <n>, Failing <n>, Skipped <n>    (left out where no report can be counted)
  passing:                 <classname>#<name>
  failing:                 <classname>#<name> — <the failure's first line, at most 200 characters>
  skipped:                 <classname>#<name>
  printed more than once:  <classname>#<name> (<times>)
  unreadable:              <path>: <why>
  not this run's:          <path>: <why>
  in an earlier Gradle report alone:  <classname>#<name> (<path>)
  reports set aside before, put back as they were:  <folder>: <n>
  still set aside:         <folder>: <why>
The counts are of test cases, the lists of names. A name that failed once is failing, however often it also passed; one
Surefire re-ran until it passed is passing, as Surefire counts it. A line break in a name is one space; the hash Java
prints for an object that has no text of its own, Foo@1b6d3586, is Foo@*, since each run has another; and a name past 300
characters is cut, a hash of the whole after it. --only reads one build tool's reports, where one run drove both.

Exit codes: 0 done; 3 no report can be placed in the run and read (what there is to say is printed all the same); 2 cannot
run. mark starts git, through git-read.py beside this script, where a report it would move lies in a repository, and so does
read; no other program is started. A report that declares a document type is not read. Standard library only.
"""

import argparse
import calendar
import contextlib
import fcntl
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
import threading
import time
from xml.parsers import expat

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

SKIPPED_DIRS = {".git", ".gradle", ".venv", "venv", "node_modules", "vendor"}
# A build directory is entered for its reports alone: what else it holds is the build's own, copies of test resources too.
REPORTS_IN = {"target": "surefire-reports", "build": "test-results"}
ASIDE = ".dw-set-aside"  # in build/test-results/, so on the reports' own disk: a move keeps a file's time, size and inode
HASH = re.compile(r"(?<=[\w;\]])@[0-9a-f]{5,8}(?![\w.])")
STAMP = re.compile(r"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)(?:[.,]\d+)?(?:(Z)|([+-])(\d\d):?(\d\d))?$")


class CannotRun(Exception):
    pass


def reports(top):
    """({path: [mtime_ns, size, inode]} of every report under top, {path: why} of what could not be looked at, the folders
    that hold reports set aside), each path relative to top."""
    if not os.path.isdir(top):
        raise CannotRun("not a directory: " + top)
    found, shut, aside = {}, {}, []

    def closed(e):
        if not isinstance(e, (FileNotFoundError, NotADirectoryError)):
            shut[os.path.relpath(e.filename, top)] = e.strerror or str(e)

    def listing(folder):
        try:
            return sorted(os.scandir(folder), key=lambda e: e.name)
        except OSError as e:
            closed(e)
            return []

    def take(folder):
        for entry in listing(folder):
            try:
                if entry.name.startswith("TEST-") and entry.name.endswith(".xml") and entry.is_file():
                    st = entry.stat()
                    found[os.path.relpath(entry.path, top)] = [st.st_mtime_ns, st.st_size, st.st_ino]
            except OSError as e:
                closed(e)

    for here, dirs, _ in os.walk(top, onerror=closed):
        for name in dirs:
            if name == "target":
                take(os.path.join(here, name, REPORTS_IN[name]))
            if name in REPORTS_IN or name == REPORTS_IN["build"]:  # the last in a build folder of any other name
                results = os.path.join(here, name) if name == REPORTS_IN["build"] else os.path.join(here, name, REPORTS_IN["build"])
                for task in listing(results):
                    if task.name == ASIDE and name == "build":
                        aside.extend(os.path.relpath(t.path, top) for t in listing(task.path))
                    elif task.is_dir():
                        take(task.path)
        dirs[:] = [d for d in dirs if d not in SKIPPED_DIRS and d not in REPORTS_IN]
    return found, shut, aside


def of_maven(path):
    return os.path.basename(os.path.dirname(path)) == REPORTS_IN["target"]


def _one(a, b):
    """Whether two paths are one file on this disk: a Mac's finds a name under either spelling of its accents, another holds two."""
    with contextlib.suppress(OSError):
        return os.path.samestat(os.lstat(a), os.lstat(b))
    return False


def _alike(root, a, b):
    """Whether two spellings of a path below <root> are one, asked at each folder on the way: a link that has the one name and
    leads to the folder that has the other is another thing."""
    ways = ([os.path.join(root, *path.split("/")[:n]) for n in range(1, path.count("/") + 2)] for path in (a, b))
    return all(map(_one, *ways))


def _spellings(root, path):
    """<path>, below <root>, as it stands, then in each other spelling of its accents under which this disk finds the very same
    file: git on macOS writes a name composed into a tree, and the disk can hold it decomposed. Of a path that is not there, the
    part that is."""
    head, tail = path, ""
    while head and not _one(os.path.join(root, head), os.path.join(root, head)):
        head, _, last = head.rpartition("/")
        tail = "/" + last + tail
    forms = dict.fromkeys(unicodedata.normalize(form, head) for form in ("NFC", "NFD"))
    return [path] + [f + tail for f in forms if f != head and _alike(root, f, head)]


def held_by_git(folders):
    """{folder: why nothing in it may be moved} of those where git tracks a file, or cannot be asked."""
    roots, why = {}, {}
    unsaid = "git could not say whether it tracks a file there"  # and never git's own message, which can quote a URL
    for folder in folders:
        root = folder
        while not os.path.lexists(os.path.join(root, ".git")) and os.path.dirname(root) != root:
            root = os.path.dirname(root)
        if os.path.lexists(os.path.join(root, ".git")):
            roots.setdefault(root, []).append(folder)
    if not roots:
        return why
    try:
        spec = importlib.util.spec_from_file_location("git_read", os.path.join(os.path.dirname(os.path.abspath(__file__)), "git-read.py"))
        gr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gr)
    except Exception:
        return dict.fromkeys((f for inside in roots.values() for f in inside), unsaid)
    for root, inside in roots.items():
        inert = None
        for folder in inside:
            try:
                inert = inert or gr.inert(root)
                r = gr.run(inert, "ls-files", "-z", "--", *(at + "/" for at in _spellings(root, os.path.relpath(folder, root))),
                           settings=("--literal-pathspecs", "-c", "core.precomposeunicode=false"), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
                if r.returncode or r.stdout:
                    why[folder] = unsaid if r.returncode else "git tracks a file there"
            except Exception:
                why[folder] = unsaid
    return why


def barred(top, folders):
    """{folder: why nothing in it may be moved}, each folder relative to top."""
    linked = {f: "it is reached through a symbolic link" for f in folders if os.path.realpath(os.path.join(top, f)) != os.path.join(top, f)}
    held = held_by_git([os.path.join(top, f) for f in folders if f not in linked])
    return dict(linked, **{os.path.relpath(f, top): why for f, why in held.items()})


def tally(heading, counts):
    return [heading] * bool(counts) + ["%s: %s" % (one_line(folder), n) for folder, n in counts.items()]


def set_aside(top, found):
    """Moves the Gradle reports among `found` that may be moved; returns the lines that say so."""
    folders = {}
    for path in sorted(found):
        if path.split(os.sep)[-4:-2] == ["build", REPORTS_IN["build"]]:
            folders.setdefault(os.path.dirname(path), []).append(path)
    kept, moved = barred(top, folders), {}
    for folder, paths in folders.items():
        if folder not in kept and any(os.path.islink(os.path.join(top, path)) for path in paths):
            kept[folder] = "a report there is a symbolic link"
        away = os.path.join(top, os.path.dirname(folder), ASIDE, os.path.basename(folder))
        if folder not in kept and os.path.realpath(away) != away:
            kept[folder] = "the place it would be set aside in is reached through a symbolic link"
        for path in [] if folder in kept else paths:
            full = os.path.join(top, path)
            try:
                os.makedirs(away, exist_ok=True)
                os.rename(full, os.path.join(away, os.path.basename(path)))
                moved[folder] = moved.get(folder, 0) + 1
            except OSError as e:
                kept[folder] = e.strerror or str(e)
    return tally("reports of an earlier Gradle run set aside:", moved) + tally("and kept:", dict(sorted(kept.items())))


def put_back(top, aside):
    """Each report set aside goes back, or, where its task has written one since, away; returns the lines that say so."""
    kept, back = barred(top, aside), {}
    for folder in sorted(aside):
        away = os.path.join(top, folder)
        name = os.path.join(os.path.dirname(os.path.dirname(folder)), os.path.basename(folder))
        home = os.path.join(top, name)
        if os.path.realpath(home) != home:
            kept[folder] = "its place is reached through a symbolic link"
        if folder in kept:
            continue
        try:
            since = os.stat(away).st_mtime_ns  # when the last report was moved in, by the clock of the reports' own disk
            wrote = os.path.isdir(home) and any(
                e.stat(follow_symlinks=False).st_mtime_ns >= since for e in os.scandir(home) if e.name.startswith("TEST-") and e.name.endswith(".xml"))
            for entry in list(os.scandir(away)):
                place = os.path.join(home, entry.name)
                if wrote or os.path.lexists(place):
                    os.unlink(entry.path)
                else:
                    os.makedirs(home, exist_ok=True)
                    os.rename(entry.path, place)
                    back[name] = back.get(name, 0) + 1
            os.rmdir(away)
            os.rmdir(os.path.dirname(away))
        except OSError as e:
            if os.path.lexists(away):
                kept[folder] = e.strerror or str(e)
    return tally("reports set aside before, put back as they were:", back) + tally("still set aside:", dict(sorted(kept.items())))


@contextlib.contextmanager
def turn(top):
    """One call at a time on a folder; what is yielded holds the id of the last mark made there."""
    path = os.path.join(tempfile.gettempdir(), "dw-reports-turn-%d-%s" % (os.getuid(), hashlib.sha256(os.fsencode(top)).hexdigest()[:16]))
    with os.fdopen(os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600), "r+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        yield fh


def mark(top, save=lambda made: None):
    """(what read is given, the lines to print). save has it before anything moves, so a mark that cannot be kept moves nothing."""
    top = os.path.realpath(top)
    with turn(top) as last:
        lines = put_back(top, reports(top)[2])
        at = time.time()
        found, shut, _ = reports(top)
        made = {"dir": top, "at": at, "reports": found, "shut": sorted(shut), "id": os.urandom(8).hex()}
        save(made)
        last.truncate(0)
        last.write(made["id"])
        last.flush()
        return made, lines + set_aside(top, found)


def one_line(s):
    return " ".join(HASH.sub("@*", s).split())


def named(who, what):
    """Always with its #, so that no name reads as one of read's headings."""
    name = one_line(who) + "#" + one_line(what)
    if len(name) > 300:
        name = name[:300] + "…" + hashlib.sha256(name.encode("utf-8", "surrogatepass")).hexdigest()[:8]
    return name


def latest(stamp):
    """The latest time an ISO timestamp can mean, in seconds since the epoch; None where it is none."""
    m = STAMP.match(stamp)
    if not m:
        return None
    try:
        t = calendar.timegm(tuple(int(x) for x in m.groups()[:6]) + (0, 0, 0))
    except ValueError:
        return None
    if m.group(7):
        return t
    if m.group(8):
        away = int(m.group(9)) * 3600 + int(m.group(10)) * 60
        return t - away if m.group(8) == "+" else t + away
    return t + 12 * 3600


def cases(path):
    """([(name, outcome, first failure line)], the latest time its suites say they began or None) of one report; raises
    CannotRun where it cannot be read whole."""
    out, stack, now, stamps = [], [], {}, []

    def start(tag, attrs):
        parent = stack[-1] if stack else None
        stack.append(tag)
        if tag == "testsuite":
            now["suite"] = attrs.get("name", "")
            stamps.append(latest(attrs.get("timestamp", "")))
        elif tag == "testcase":
            now.update(name=named(attrs.get("classname") or now.get("suite", ""), attrs.get("name", "")),
                       outcome="passing", line="", body=None)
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
    except (OSError, ValueError, LookupError, expat.ExpatError) as e:  # the middle two: an encoding expat does not know
        raise CannotRun(str(e))
    return out, max((s for s in stamps if s is not None), default=None)


def read(before, only=None):
    """(lines to print, exit code)"""
    top = before["dir"]
    if not os.path.isdir(top):
        raise CannotRun("not a directory: " + top)
    with turn(top) as last:
        if last.read() != before["id"]:
            raise CannotRun("another call marked this folder after this one did: whose reports stand there cannot be told")
        now, shut, aside = reports(top)
        returned = put_back(top, aside)  # first, so that nothing below can keep it from being done; `now` is without them
    if only:
        now = {p: v for p, v in now.items() if of_maven(p) == (only == "maven")}
    new = [p for p in sorted(now) if now[p] != before["reports"].get(p)]
    count = {"passing": 0, "failing": 0, "skipped": 0}
    times, outcome, why, refused, earlier = {}, {}, {}, [], {}
    unread = ["%s: %s" % (one_line(p), shut[p]) for p in sorted(shut)]
    rank = ("skipped", "passing", "failing")
    placed = 0

    def an_earlier(path, found):
        if not of_maven(path):
            for name, _, _ in found:
                earlier.setdefault(name, one_line(path))

    for path in sorted(set(now) - set(new)):
        if not of_maven(path):
            try:
                an_earlier(path, cases(os.path.join(top, path))[0])
            except CannotRun:
                pass  # left behind and unreadable: it says nothing of this run
    for path in new:
        if any(path.startswith(folder + os.sep) for folder in before["shut"]):
            refused.append("%s: its folder could not be read before the run" % one_line(path))
            continue
        try:
            found, began = cases(os.path.join(top, path))
        except CannotRun as e:
            unread.append("%s: %s" % (one_line(path), one_line(str(e))))
            continue
        if began is not None and began + 5 < before["at"]:
            refused.append("%s: its own timestamp is from before the run" % one_line(path))
            an_earlier(path, found)
            continue
        placed += 1
        for name, result, line in found:
            count[result] += 1
            times[name] = times.get(name, 0) + 1
            if name not in outcome or rank.index(result) > rank.index(outcome[name]):
                outcome[name], why[name] = result, line
    lines = ["reports: %d written by this run, %d left by an earlier one" % (len(new) - len(refused), len(now) - len(new) + len(refused))]
    if placed:
        lines.append("Total %d, Passing %d, Failing %d, Skipped %d"
                     % (sum(count.values()), count["passing"], count["failing"], count["skipped"]))
    for kind in ("passing", "failing", "skipped"):
        names = sorted(n for n in outcome if outcome[n] == kind)
        lines += [kind + ":"] * bool(names)
        lines += [n + (" — " + (why[n] or "(no failure line)") if kind == "failing" else "") for n in names]
    twice = sorted(n for n in times if times[n] > 1)
    lines += ["printed more than once:"] * bool(twice) + ["%s (%d)" % (n, times[n]) for n in twice]
    lines += ["unreadable:"] * bool(unread) + unread
    lines += ["not this run's:"] * bool(refused) + refused
    alone = sorted(n for n in earlier if n not in outcome)
    lines += ["in an earlier Gradle report alone:"] * bool(alone) + ["%s (%s)" % (n, earlier[n]) for n in alone]
    lines += returned
    return lines, 0 if placed else 3


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            before = json.load(fh)
    except (OSError, ValueError) as e:
        raise CannotRun("the mark cannot be read: %s" % e)
    if not isinstance(before, dict) or set(before) != {"dir", "at", "reports", "shut", "id"}:
        raise CannotRun("the mark is not one this script wrote: " + path)
    return before


# ---------------------------------------------------------------- selftest

def selftest():
    failures = []

    def check(what, ok, got=None):
        if not ok:
            failures.append("%s: %r" % (what, got))

    def less(answer):
        """What read answers, without the lines on what it put back."""
        lines, code = answer
        return lines[:next((i for i, x in enumerate(lines) if x.startswith("reports set aside before")), len(lines))], code

    def put(top, path, body, encoding="utf-8"):
        full = os.path.join(top, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding=encoding) as fh:
            fh.write(body)

    def suite(*rows, attrs=""):
        return '<?xml version="1.0" encoding="UTF-8"?>\n<testsuite name="s"%s>%s</testsuite>\n' % (attrs, "".join(rows))

    def case(name, inner="", cls="a.FooTest"):
        return '<testcase name="%s" classname="%s" time="0.1">%s</testcase>' % (name, cls, inner)

    with tempfile.TemporaryDirectory() as locks, tempfile.TemporaryDirectory() as top:
        tempfile.tempdir = locks  # what turn() leaves goes with it
        top = os.path.realpath(top)
        gradle, maven = "books/build/test-results/test/", "m/target/surefire-reports/"
        put(top, gradle + "TEST-old.xml", suite(case("gone")))
        put(top, maven + "TEST-a.FooTest.xml", suite(case("one"), case("two")))
        put(top, "node_modules/x/target/surefire-reports/TEST-n.xml", suite(case("n")))
        check("both layouts are found, a dependency's is not", sorted(reports(top)[0]) == [gradle + "TEST-old.xml", maven + "TEST-a.FooTest.xml"])
        put(top, gradle + "binary/results.bin", "kept")
        put(top, gradle + "TEST-old.txt", "kept")
        put(top, "books/build/TEST-none.xml", "kept")
        before, said = mark(top)
        check("Gradle's old reports are set aside, Maven's and every other file stay",
              said == ["reports of an earlier Gradle run set aside:", gradle[:-1] + ": 1"] and sorted(reports(top)[0]) == [maven + "TEST-a.FooTest.xml"]
              and sorted(os.listdir(os.path.join(top, gradle))) == ["TEST-old.txt", "binary"] and os.path.exists(os.path.join(top, "books/build/TEST-none.xml")), said)
        lines, code = read(before)
        check("nothing written since", (lines, code) == (["reports: 0 written by this run, 1 left by an earlier one",
                                                          "reports set aside before, put back as they were:", gradle[:-1] + ": 1"], 3), lines)
        os.unlink(os.path.join(top, gradle, "TEST-old.xml"))
        before, said = mark(top)
        check("nothing to set aside says nothing", said == [], said)

        put(top, "build/resources/test/target/surefire-reports/TEST-copy.xml", suite(case("copy")))
        put(top, "build/test-results/TEST-astray.xml", suite(case("astray")))
        check("a copy of a test resource is no report", read(before)[1] == 3, read(before))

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
        lines, code = read(before)
        want = ["reports: 1 written by this run, 1 left by an earlier one", "Total 16, Passing 9, Failing 6, Skipped 1",
                "passing:", "a.Bar#", "a.FooTest#[1] a b, a.Foo@*", "a.FooTest#adds()", "a.FooTest#flaky",
                "a.FooTest#mail a@bad.com x@12345678901", "a.FooTest#twice", "s#no class",
                "failing:", "a.Baz# — init", "a.FooTest#both — f", "a.FooTest#fails twice — first", "a.FooTest#fails() — expected: 1",
                "a.FooTest#no message — boom", "a.FooTest#silent — (no failure line)",
                "skipped:", "a.FooTest#off()", "printed more than once:", "a.FooTest#both (2)", "a.FooTest#twice (2)"]
        check("each outcome", (lines, code) == (want, 0), (lines, code))

        # Written again with the same bytes is written by this run: the file tells, whatever the clocks say.
        again = mark(top)[0]
        st = os.stat(os.path.join(top, maven, "TEST-a.FooTest.xml"))
        os.utime(os.path.join(top, maven, "TEST-a.FooTest.xml"), ns=(st.st_atime_ns, st.st_mtime_ns - 10 ** 12))
        lines, code = read(again)
        check("a rewritten report under an older time", code == 0 and lines[0].startswith("reports: 1 written") and "a.FooTest#two" in lines, lines)

        # One run that drives both build tools: each suite's row takes its own layout.
        both = mark(top)[0]
        put(top, maven + "TEST-m.xml", suite(case("m")))
        put(top, gradle + "TEST-g.xml", suite(case("g")))
        check("each layout alone", [read(both, only)[0][2:] for only in (None, "maven", "gradle")]
              == [["passing:", "a.FooTest#g", "a.FooTest#m"], ["passing:", "a.FooTest#m"], ["passing:", "a.FooTest#g"]], read(both, "maven"))

        # A report that says itself that it is older than the run, as one a build cache restored does.
        def stamped(*stamps):
            m = mark(top)[0]
            for i, stamp in enumerate(stamps):
                put(top, gradle + "TEST-t%d.xml" % i, suite(case("t%d" % i), attrs=' timestamp="%s"' % stamp))
            return less(read(m))
        now = time.time()
        zulu = lambda t: time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(t))
        lines, code = stamped("2020-01-02T03:04:05.678Z", zulu(now) + ".5Z", zulu(now + 7200) + "+02:00", zulu(now - 11 * 3600), zulu(now - 3) + "Z", "2020-13-41T00:00:00Z")
        check("a report of an earlier run is refused", code == 0 and lines[0].startswith("reports: 5 written")
              and lines[3:8] == ["a.FooTest#t%d" % i for i in (1, 2, 3, 4, 5)]
              and lines[-4:] == ["not this run's:", gradle + "TEST-t0.xml: its own timestamp is from before the run",
                                 "in an earlier Gradle report alone:", "a.FooTest#t0 (" + gradle + "TEST-t0.xml)"], lines)
        left = 2 + 3  # m's two; what books holds is set aside meanwhile
        lines, code = stamped(zulu(now - 30) + "Z", "2020-01-02T03:04:05", zulu(now) + "+05:00")
        check("nothing but such reports is no evidence", code == 3 and len(lines) == 9
              and lines[0] == "reports: 0 written by this run, %d left by an earlier one" % left, lines)
        again = mark(top)[0]
        put(top, gradle + "TEST-many.xml", "<testsuites>%s%s</testsuites>" % tuple(
            '<testsuite timestamp="%s"/>' % x for x in (zulu(now) + "Z", "2020-01-02T03:04:05Z")))
        lines, code = read(again)
        check("one suite of a report that began in the run places it", code == 0, lines)

        # Odd files: each is named and the rest is read.
        again = mark(top)[0]
        put(top, maven + "TEST-cut.xml", suite(case("one"))[:60])
        put(top, maven + "TEST-dtd.xml", '<!DOCTYPE x [<!ENTITY e "v">]>\n' + suite(case("&e;"))[39:])
        put(top, maven + "TEST-jis.xml", suite(case("jis")).replace("UTF-8", "Shift_JIS"), "shift_jis")
        put(top, maven + "TEST-enc.xml", suite(case("enc")).replace("UTF-8", "no-such"))
        lines, code = less(read(again))
        check("a report that cannot be read is named", code == 3 and lines[1] == "unreadable:"
              and [x.split(":")[0] for x in lines[2:]] == [maven + "TEST-%s.xml" % n for n in ("cut", "dtd", "enc", "jis")]
              and "document type" in lines[3], lines)
        put(top, maven + "TEST-none.xml", suite())
        check("a report of no test beside them is read", read(again)[1] == 0 and read(again)[0][1].startswith("Total 0,"), read(again))

        long = mark(top)[0]
        put(top, maven + "TEST-long.xml", suite(case("x" * 5000 + "1"), case("x" * 5000 + "2"), '<testcase name="failing:"/>'.replace("<testcase", '<testcase classname=" "')))
        lines, code = less(read(long))
        check("a long name is cut and stays its own", len(lines) == 6 and lines[4] != lines[5] and all(x.startswith("a.FooTest#xxx") and len(x) < 320 for x in lines[4:]), [x[:40] for x in lines])
        check("no name reads as a heading", "#failing:" in lines and "failing:" not in lines, [x[:40] for x in lines])

        if hasattr(os, "geteuid") and os.geteuid() != 0:
            shut = os.path.join(top, "shut/target/surefire-reports")
            put(top, "shut/target/surefire-reports/TEST-s.xml", suite(case("s")))
            for folder in (shut, os.path.join(top, "shut")):
                was = mark(top)[0]
                os.chmod(folder, 0)
                put(top, gradle + "TEST-beside.xml", suite(case("beside")))
                lines, code = less(read(was))
                check("a folder that cannot be listed is named, the rest read", code == 0 and "a.FooTest#beside" in lines and lines[-2] == "unreadable:"
                      and lines[-1].startswith(os.path.relpath(folder, top) + ": "), lines)
                was = mark(top)[0]
                os.chmod(folder, 0o755)
                lines, code = less(read(was))
                check("a report in a folder closed to the mark is refused", code == 3 and lines[-2:] == [
                    "not this run's:", "shut/target/surefire-reports/TEST-s.xml: its folder could not be read before the run"], lines)

        # What mark sets aside comes back as it was where its task wrote nothing, after a call that died too.
        deep = os.path.join(top, "deep")
        unit, slow = ("p/build/test-results/%s/TEST-x.xml" % x for x in ("test", "integrationTest"))
        old = time.time_ns() - 3600 * 10 ** 9

        def put_old(path, name="old"):
            put(deep, path, suite(case(name)))
            os.utime(os.path.join(deep, path), ns=(old, old))

        def state(path):
            with open(os.path.join(deep, path), encoding="utf-8") as fh:
                return re.search('name="([^"]*)" cl', fh.read()).group(1), os.stat(os.path.join(deep, path)).st_mtime_ns == old
        back = ["reports set aside before, put back as they were:", os.path.dirname(slow) + ": 1"]
        put_old(unit)
        put_old(slow)
        made, said = mark(deep)
        check("each task's reports are set aside", reports(deep)[0] == {} and len(said) == 3, said)
        put(deep, unit, suite(case("new")))
        lines, code = read(made)
        check("a task that wrote keeps what it wrote, one that did not has its own back", code == 0 and lines[-2:] == back
              and (state(unit), state(slow)) == (("new", False), ("old", True)) and sorted(os.listdir(os.path.join(deep, "p/build/test-results"))) == ["integrationTest", "test"], lines)
        lines, code = read(made, "gradle")
        check("read again, what came back is not this run's", code == 0 and lines == ["reports: 1 written by this run, 1 left by an earlier one",
              "Total 1, Passing 1, Failing 0, Skipped 0", "passing:", "a.FooTest#new", "in an earlier Gradle report alone:", "a.FooTest#old (%s)" % slow], lines)
        put_old(unit)
        mark(deep)
        put(deep, unit, suite(case("new")))
        made, said = mark(deep)
        check("the next mark first puts back what a dead call left aside", said[:2] == back and len(said) == 5, said)
        read(made)
        check("and what it then set aside too", (state(unit), state(slow)) == (("new", False), ("old", True)) and not reports(deep)[2], reports(deep))
        put_old(unit)
        beside = unit.replace("TEST-x", "TEST-y")
        put_old(beside, "beside")
        made = mark(deep)[0]
        put_old(beside, "stands")  # as where a mark died between two moves, or a file of another time came to stand there
        read(made)
        check("a report that stands is never overwritten, and one of an old time is no run's", (state(unit), state(beside)) == (("old", True), ("stands", True))
              and not reports(deep)[2], reports(deep))

        # Two calls on one folder: the one marked first is told so, and nothing it set aside is lost.
        put_old(unit)
        first = mark(deep)[0]
        second = mark(deep)[0]
        try:
            check("a call another one overtook reads nothing", read(first) is None)
        except CannotRun as e:
            check("a call another one overtook reads nothing", "another call" in str(e), str(e))
        check("and the later one reads its own", read(second)[1] == 3 and state(unit) == ("old", True), state(unit))
        with turn(deep):
            waiting = threading.Thread(target=mark, args=(deep,))
            waiting.start()
            waiting.join(0.3)
            check("a call waits for the one at work", waiting.is_alive())
        waiting.join()
        put_back(deep, reports(deep)[2])
        try:
            mark(deep, lambda made: open(os.path.join(deep, "no/such"), "w"))
        except OSError:
            pass
        check("a mark that cannot be kept moves nothing", state(unit) == ("old", True) and not reports(deep)[2])
        for q in ("q/out", "q/target"):
            put(deep, q + "/test-results/test/TEST-o.xml", suite(case("o")))
            made, said = mark(deep)
            check("a report under a build folder of another name is not moved", not [x for x in said if x.startswith("q/")], said)
            put(deep, q + "/test-results/test/TEST-o2.xml", suite(case("o2" + q[2:])))
            check("and is read", "a.FooTest#o2" + q[2:] in read(made)[0], q)
        link = os.path.join(deep, os.path.dirname(unit), "TEST-link.xml")
        os.symlink("nowhere", link)
        os.utime(link, ns=(old, old), follow_symlinks=False)
        made, said = mark(deep)
        check("the reports beside it are set aside", os.listdir(os.path.dirname(link)) == ["TEST-link.xml"], said)
        read(made)
        check("a link that leads nowhere keeps no report away", state(unit) == ("old", True) and not reports(deep)[2], reports(deep)[2])

        # What mark may not move: a report git tracks, or may track, and one behind a symbolic link.
        def git(*args):
            subprocess.run(["git", "-C", tree, "-c", "user.name=t", "-c", "user.email=t@t"] + list(args), check=True, stdout=subprocess.DEVNULL)
        tree = os.path.join(top, "tree")
        a, b, c, d = ("%s/build/test-results/test" % x for x in "abcd")
        for folder in (a, b, "[b]" + b[1:], "sub/" + c, "bad/" + d):
            put(tree, folder + "/TEST-x.xml", suite(case(folder[0])))
        put(top, "away/test-results/test/TEST-x.xml", suite(case("away")))
        os.makedirs(os.path.join(tree, "c"))
        os.symlink(os.path.join(top, "away"), os.path.join(tree, "c/build"))
        os.makedirs(os.path.join(tree, d))
        os.symlink(os.path.join(top, "away/test-results/test/TEST-x.xml"), os.path.join(tree, d, "TEST-x.xml"))
        put(tree, d + "/TEST-own.xml", suite(case("own")))
        put(tree, ".gitignore", "build/\n")
        put(top, "far/test/TEST-x.xml", suite(case("far")))
        put(tree, "e/build/test-results/" + ASIDE + "/test/TEST-x.xml", suite(case("e")))
        os.makedirs(os.path.join(tree, "f/build/test-results"))
        os.symlink(os.path.join(top, "far"), os.path.join(tree, "f/build/test-results", ASIDE))
        put(tree, "g/build/test-results/" + ASIDE + "/test/TEST-g.xml", suite(case("g")))
        os.symlink(os.path.join(top, "far/test"), os.path.join(tree, "g/build/test-results/test"))
        put(tree, "h/build/test-results/test/TEST-h.xml", suite(case("h")))
        os.mkdir(os.path.join(top, "aside"))
        os.symlink(os.path.join(top, "aside"), os.path.join(tree, "h/build/test-results", ASIDE))
        git("init", "-q")
        git("add", "-f", b + "/TEST-x.xml", "e/build/test-results/" + ASIDE)
        for held, other in (("NFC", "NFD"), ("NFD", "NFC")):  # on macOS the disk and git can spell a folder's accents in two ways
            there, here = (unicodedata.normalize(form, "gr\u00f6sse-%s/build/test-results/test" % held) for form in (held, other))
            put(tree, there + "/TEST-x.xml", suite(case("x")))
            git("add", "-f", there + "/TEST-x.xml")
            nfc, real = (lambda path: unicodedata.normalize("NFC", path)), globals()["_one"]
            globals()["_one"] = lambda a, b: nfc(a) == nfc(b)
            said = held_by_git([os.path.join(tree, at) for at in (there, here)])
            globals()["_one"] = real
            check("a tracked report is found in either spelling, held as " + held, list(said.values()) == ["git tracks a file there"] * 2, said)
            if not os.path.exists(os.path.join(tree, here)):  # on another disk they are two folders
                check("a folder of the other spelling is another, held as " + held, held_by_git([os.path.join(tree, here)]) == {})
                first, last = here.split("/")[0], there.split("/")[0]
                os.symlink(last, os.path.join(tree, first))
                check("and so is a link to it, held as " + held, held_by_git([os.path.join(tree, here)]) == {})
                os.remove(os.path.join(tree, first))
            git("rm", "-q", "-f", there + "/TEST-x.xml")
        put(tree, "sub/.git", "gitdir: nowhere")
        subprocess.run(["git", "init", "-q", os.path.join(tree, "bad")], check=True, stdout=subprocess.DEVNULL)
        put(tree, "bad/.git/index", "no index")
        made, said = mark(tree)
        check("what may not be moved stays, and is said", said == [
            "still set aside:", "e/build/test-results/" + ASIDE + "/test: git tracks a file there",
            "f/build/test-results/" + ASIDE + "/test: it is reached through a symbolic link",
            "g/build/test-results/" + ASIDE + "/test: its place is reached through a symbolic link",
            "reports of an earlier Gradle run set aside:", "[b]" + b[1:] + ": 1", a + ": 1", "and kept:", b + ": git tracks a file there",
            "bad/" + d + ": git could not say whether it tracks a file there",
            c + ": it is reached through a symbolic link", d + ": a report there is a symbolic link", "g" + c[1:] + ": it is reached through a symbolic link",
            "h" + c[1:] + ": the place it would be set aside in is reached through a symbolic link", "sub/" + c + ": git could not say whether it tracks a file there"], said)
        check("and stands", os.listdir(os.path.join(top, "far/test")) == ["TEST-x.xml"] and sorted(reports(tree)[0]) == sorted([d + "/TEST-own.xml"] + ["h" + c[1:] + "/TEST-h.xml"] + [x + "/TEST-x.xml" for x in (b, "bad/" + d, c, d, "g" + c[1:], "sub/" + c)])
              and not os.listdir(os.path.join(top, "aside")) and os.path.exists(os.path.join(top, "away/test-results/test/TEST-x.xml")), made)
        lines, code = read(made)
        check("the tests of a kept report are listed apart", code == 3 and lines[8:11] == ["reports set aside before, put back as they were:", "[b]" + b[1:] + ": 1", a + ": 1"]
              and lines[1:8] == [
            "in an earlier Gradle report alone:", "a.FooTest#away (%s/TEST-x.xml)" % c, "a.FooTest#b (%s/TEST-x.xml)" % b, "a.FooTest#far (g%s/TEST-x.xml)" % c[1:], "a.FooTest#h (h%s/TEST-h.xml)" % c[1:], "a.FooTest#own (%s/TEST-own.xml)" % d,
            "a.FooTest#s (sub/%s/TEST-x.xml)" % c], lines)
        put(tree, b + "/TEST-y.xml", suite(case("b"), case("s")))
        lines, code = read(made)
        check("save one this run holds", code == 0 and "a.FooTest#away (%s/TEST-x.xml)" % c in lines and not [x for x in lines if x.startswith("a.FooTest#b (")], lines)

        # The mark names its folder, so a command that moved the shell moves no reading.
        kept = os.path.join(top, "mark")
        here = os.getcwd()
        try:
            os.chdir(os.path.join(top, "m"))
            check("mark", main(["mark", "--dir", ".", "--to", kept]) == 0
                  and sorted("m/" + p for p in load(kept)["reports"]) == sorted(p for p in reports(top)[0] if p.startswith("m/")))
            os.chdir(os.path.join(top, "books"))
            check("the reading stays where the mark was made", read(load(kept))[1] == 3, read(load(kept)))
        finally:
            os.chdir(here)
        sys.stderr.flush()
        keep, sys.stderr = sys.stderr, open(os.devnull, "w")
        try:
            check("no mark", main(["read", "--since", kept + "x"]) == 2)
            put(top, "listing", '{"a": [1, 2, 3]}')
            check("not a mark", main(["read", "--since", os.path.join(top, "listing")]) == 2)
            check("no directory", main(["mark", "--dir", top + "x", "--to", kept]) == 2)
            with open(kept, "w", encoding="utf-8") as fh:
                json.dump(dict(mark(top)[0], dir=top + "x"), fh)
            check("the folder is gone", main(["read", "--since", kept]) == 2)
        finally:
            sys.stderr.close()
            sys.stderr = keep

    tempfile.tempdir = None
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
    s = sub.add_parser("mark")
    s.add_argument("--dir", required=True)
    s.add_argument("--to", required=True)
    s = sub.add_parser("read")
    s.add_argument("--since", required=True)
    s.add_argument("--only", choices=("maven", "gradle"))
    args = ap.parse_args(argv)
    try:
        if args.cmd == "mark":
            def save(made):
                with open(args.to, "w", encoding="utf-8") as fh:
                    json.dump(made, fh)
            lines, code = mark(args.dir, save)[1], 0
        else:
            lines, code = read(load(args.since), args.only)
        sys.stdout.flush()
        sys.stdout.buffer.write("".join(x + "\n" for x in lines).encode("utf-8", errors="backslashreplace"))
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
