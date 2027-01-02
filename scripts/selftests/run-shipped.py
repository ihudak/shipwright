#!/usr/bin/env python3
"""Run the self-test of every script a plugin ships, side by side, and fail where any fails.

  run-shipped.py [--only NAME[,NAME…] | --except NAME[,NAME…]] [--jobs N] [--timeout SECONDS] [--list]
  run-shipped.py --check
  run-shipped.py --selftest

.github/workflows/macos.yml runs it on macOS; .github/workflows/validate-catalog.yml keeps its own step per script on
Linux and does not use it. The scripts are found, never listed: each .py file in a plugin's scripts/ folder, or at any
depth of its references/ folder, whose text holds "--selftest" in quotes, one of each set of byte-identical copies, and
the self-tests beside this file that SHELL and PYTHON name: the shell scripts', and a second one of a script whose own
would take too long with it. So a new script's self-test runs on macOS with no edit here. A
name is a file's base name; one matching no script is a usage error, as is a selection that leaves none, so a renamed
script cannot drop out of a selection unseen.

The Python that runs this file runs the tests, and linux.yml gives it 3.9 as well, the oldest a script may meet: a Mac's
own python3 is one. A script whose docstring says that it needs a newer one ("Python 3.11 or newer") is left out there, with
a line that names it and what it says, and again in the last line; nothing else is left out.

--check runs no test. It fails where a self-test, a shipped script's, one in a file beside that script, or one beside
this file, makes a commit and nowhere switches git's automatic maintenance off. A recent git (2.56.1 was measured)
leaves it running after the commit, the merge, the fetch or the push that started it, and for some milliseconds it
holds objects/maintenance.lock: a test that deletes, copies or lists the repository then fails now and again, over a
file that was there a moment ago (review-diff.py on macOS, 2026-12-24; lineage.py before it). maintenance.auto=false,
given with -c or in the repository's configuration, keeps it from starting; a push starts it in the repository it
reaches, which needs the setting too. The check finds the words, not each repository.

Each test's output is printed whole once it ends, under a line naming it, its time and its exit code. A test that passes
its time limit is killed with everything it started, and one that exits 0 and prints nothing has tested nothing: both
fail. Exit 0 where all passed, 1 where any failed, 2 on a usage error. --selftest runs this script on tests of its own
making and none of the shipped ones; validate-catalog.yml runs it, and --check.
"""
import argparse
import ast
import concurrent.futures
import glob
import hashlib
import os
import re
import signal
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUNNING = []  # the tests under way
SHELL = ("statusline_selftest.sh", "statusline_refresh_selftest.sh", "preload_context_selftest.sh")
PYTHON = ("watchbill_project_selftest.py",)


def shipped(root=ROOT):
    """{base name: command} of every self-test under <root>, a script's copies counted once."""
    found, seen = {}, {}
    for path in sorted(glob.glob(os.path.join(root, "plugins", "*", "scripts", "*.py"))
                       + glob.glob(os.path.join(root, "plugins", "*", "references", "**", "*.py"), recursive=True)):
        with open(path, "rb") as fh:
            data = fh.read()
        name, digest = os.path.basename(path), hashlib.sha256(data).hexdigest()
        if not re.search(rb"""(["'])--selftest\1""", data) or digest in seen:
            continue
        if name in found:
            sys.exit("run-shipped: two different scripts are named %s: %s and %s" % (name, found[name][1], path))
        seen[digest], found[name] = path, [sys.executable, path, "--selftest"]
    for name in SHELL:
        found[name] = ["bash", os.path.join(ROOT, "scripts", "selftests", name)]
    for name in PYTHON:
        found[name] = [sys.executable, os.path.join(ROOT, "scripts", "selftests", name)]
    return found


def needs(path):
    """The (major, minor) of the Python a script's docstring says it needs, or None where it names none."""
    if not path.endswith(".py"):
        return None
    with open(path, encoding="utf-8") as fh:
        found = NEEDS.search(ast.get_docstring(ast.parse(fh.read())) or "")
    return (3, int(found[1])) if found else None


NEEDS = re.compile(r"\bPython\b[^.;:]*?\b3\.(\d+) (?:or newer|on\b)")
COMMITS = re.compile(rb"""["']commit["'],\s*["']-|\bcommit -[a-z]""")  # in a program's list of arguments, or in a shell
OFF = re.compile(rb"""maintenance\.auto(=|["'], ?["'])false|\[maintenance\]\\n\\tauto = false""")


def leaves_it_on(paths):
    """Those of <paths> that make a commit and never switch git's automatic maintenance off."""
    out = []
    for path in paths:
        with open(path, "rb") as fh:
            data = fh.read()
        # A script whose self-test is a file beside this one commits for its user alone, and that file is read by itself.
        if COMMITS.search(data) and not OFF.search(data) and b'"scripts", "selftests", ' not in data:
            out.append(path)
    return out


def check():
    """--check, over the scripts shipped() finds, every self-test in a file beside one and every self-test beside this file."""
    paths = sorted({c[1] for c in shipped().values()} | set(glob.glob(os.path.join(ROOT, "scripts", "selftests", "*selftest.*")))
                   | set(glob.glob(os.path.join(ROOT, "plugins", "*", "scripts", "*selftest.*"))))
    found = leaves_it_on(paths)
    for path in found:
        print("run-shipped: %s makes a commit and leaves git's automatic maintenance on (maintenance.auto=false switches it off)" % os.path.relpath(path, ROOT))
    if not found:
        print("run-shipped: %d self-tests read, none leaves git's automatic maintenance on" % len(paths))
    return 1 if found else 0


def run(name, command, limit):
    """(name, what is wrong or None, seconds, output)"""
    start = time.monotonic()
    p = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
    RUNNING.append(p)
    try:
        out, _ = p.communicate(timeout=limit)
        bad = "exit %d" % p.returncode if p.returncode else None if out.strip() else "it printed nothing"
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        out, _ = p.communicate()
        bad = "stopped at its limit of %g s" % limit
    RUNNING.remove(p)
    return name, bad, time.monotonic() - start, out


def stop(*_):
    """Ctrl-C reaches this process alone, each test having a session of its own: it stops them all."""
    for p in list(RUNNING):
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    os._exit(130)


def selftest():
    """The runner on commands made for it, through main: what passes, what fails and why, and that a test stopped at its
    limit leaves nothing running."""
    failures, ran = [], [0]

    def check(ok, what):
        ran[0] += 1
        if not ok:
            failures.append(what)

    with tempfile.TemporaryDirectory() as tmp:
        texts = {"on.py": 'g("commit", "-q")', "on.sh": "git commit -q -m x", "wrapped.py": "g('commit',\n  '-m', 'x')",
                 "off.py": 'g("commit", "-q")  # -c maintenance.auto=false', "set.py": 'g("commit", "-q")\ng("config", "maintenance.auto", "false")',
                 "file.py": 'g("commit", "-q")\nfh.write("[maintenance]\\n\\tauto = false\\n")', "true.py": 'g("commit", "-q")  # maintenance.auto=true',
                 "none.py": 'd["commit"] = 1  # the commit -- in words', "moved.py": 'g("commit", "-q")\nT = os.path.join(HERE, "scripts", "selftests", "t.py")'}
        for name, text in texts.items():
            with open(os.path.join(tmp, name), "w") as fh:
                fh.write(text)
        got = [os.path.basename(p) for p in leaves_it_on(sorted(os.path.join(tmp, name) for name in texts))]
        check(got == ["on.py", "on.sh", "true.py", "wrapped.py"], "which of them leave the maintenance on: %r" % got)
        for rel, text in (("a/scripts/one.py", "'--selftest'"), ("a/references/deep/two.py", '"--selftest"'), ("a/references/three.py", "# --selftest"),
                          ("a/tests/four.py", '"--selftest"'), ("b/scripts/one.py", "'--selftest'")):
            os.makedirs(os.path.dirname(os.path.join(tmp, "plugins", rel)), exist_ok=True)
            with open(os.path.join(tmp, "plugins", rel), "w") as fh:
                fh.write(text)
        got = {name: os.path.relpath(c[1], os.path.join(tmp, "plugins")) for name, c in shipped(tmp).items() if name not in SHELL + PYTHON}
        check(got == {"one.py": os.path.join("a", "scripts", "one.py"), "two.py": os.path.join("a", "references", "deep", "two.py")}, "which scripts are found: %r" % got)
        beat = os.path.join(tmp, "beat")
        child = "import time\nwhile True:\n    open(%r, 'a').write('x'); time.sleep(0.05)" % beat
        slow = "import subprocess, sys, time\nprint('begun', flush=True)\nsubprocess.Popen([sys.executable, '-c', %r])\ntime.sleep(60)" % child
        py = lambda code: [sys.executable, "-c", code]
        tests = {"good.py": py("print('fine')"), "bad.py": py("print('no'); raise SystemExit(3)"), "silent.py": py("pass"), "blank.py": py("print(' ')"), "slow.py": py(slow)}

        def run_main(*args):
            """(exit code, output) of this script over those tests: in a process of its own, since main sets signal handlers."""
            code = ("import importlib.util, sys\nspec = importlib.util.spec_from_file_location('m', %r)\nm = importlib.util.module_from_spec(spec)\nspec.loader.exec_module(m)\n"
                    "m.shipped = lambda: %r\nsys.argv = ['run-shipped.py'] + sys.argv[1:]\nsys.exit(m.main())" % (os.path.abspath(__file__), tests))
            r = subprocess.run([sys.executable, "-B", "-c", code, *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
            return r.returncode, r.stdout.decode("utf-8", "replace")

        start = time.monotonic()
        code, out = run_main("--timeout", "10")
        check(code == 1 and time.monotonic() - start < 55, "a run with failures exits 1, and soon: %r in %.0f s" % (code, time.monotonic() - start))
        for name, want in (("good.py", "ok"), ("bad.py", "FAILED, exit 3"), ("silent.py", "FAILED, it printed nothing"), ("blank.py", "FAILED, it printed nothing"), ("slow.py", "FAILED, stopped at its limit of 10 s")):
            check("==== %s: %s, " % (name, want) in out, "%s: %s: %r" % (name, want, out))
        check("begun" in out and "run-shipped: 1 of 5 self-tests passed; failed: bad.py, blank.py, silent.py, slow.py" in out, "what a stopped test had printed, and the last line: %r" % out)
        size = os.path.getsize(beat) if os.path.exists(beat) else -1
        time.sleep(1)
        check(size > 0 and os.path.getsize(beat) == size, "what a stopped test started is stopped too: %d" % size)
        code, out = run_main("--only", "good.py")
        check(code == 0 and "run-shipped: 1 of 1 self-tests passed\n" in out and "bad.py" not in out, "all passed exits 0: %r %r" % (code, out))
        check(run_main("--except", "slow.py,bad.py,silent.py,blank.py", "--list") == (0, "good.py\n"), "--except and --list")
        said = {"new.py": '"%s"', "stated.py": '"Standard library only, Python 3.%d or newer."', "list.py": '"Python standard library only, 3.%d on."',
                "other.py": '"Taken on Python 3.%d, where it failed."', "far.py": '"Runs Python. 3.%d or newer git."'}
        for name, text in said.items():
            with open(os.path.join(tmp, name), "w") as fh:
                fh.write((text % 99 if "%d" in text else text) + "\nprint('ran')\n")
        got = {name: needs(os.path.join(tmp, name)) for name in said}
        check(got == {"new.py": None, "stated.py": (3, 99), "list.py": (3, 99), "other.py": None, "far.py": None}, "what a docstring says of the Python it needs: %r" % got)
        check(needs(os.path.join(tmp, "on.sh")) is None, "a shell test names no Python")
        tests.clear()
        tests.update({name: [sys.executable, os.path.join(tmp, name)] for name in ("new.py", "stated.py")})
        code, out = run_main()
        check(code == 0 and "==== new.py: ok, " in out and "==== stated.py: left out, it says that it needs Python 3.99 or newer, and this is %d.%d\n" % sys.version_info[:2] in out
              and "run-shipped: 1 of 1 self-tests passed; left out, by the Python they need: stated.py\n" in out, "a script that needs a newer Python is left out by name: %r %r" % (code, out))
        check(run_main("--only", "stated.py")[0] == 2, "a selection that leaves none for this Python is a usage error")
        for args in (("--only", "nope.py"), ("--except", ",".join(tests)), ("--jobs", "0")):
            check(run_main(*args)[0] == 2, "a usage error exits 2: %r" % (args,))
    if failures:
        print("run-shipped selftest: FAIL")
        for f in failures:
            print("  " + f)
        return 1
    print("run-shipped selftest: PASS (%d checks)" % ran[0])
    return 0


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    if sys.argv[1:] == ["--check"]:
        return check()
    p = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    g = p.add_mutually_exclusive_group()
    g.add_argument("--only", default="")
    g.add_argument("--except", dest="leave", default="")
    p.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    p.add_argument("--timeout", type=float, default=5400, help="seconds each test may take (5400, below the 7200 a Linux job may take; macos.yml gives a hosted Mac 9000)")
    p.add_argument("--list", action="store_true")
    a = p.parse_args()
    found = shipped()
    only, leave = ([n for n in v.split(",") if n] for v in (a.only, a.leave))
    unknown = sorted(set(only + leave) - set(found))
    chosen = [n for n in found if (n in only if only else n not in leave)]
    if unknown or not chosen or a.jobs < 1:
        p.error("no self-test is named %s" % ", ".join(unknown) if unknown else "nothing to run")
    if a.list:
        print("\n".join(chosen))
        return 0
    failed, left = [], []
    for name in list(chosen):
        least = needs(found[name][1])
        if least and least > sys.version_info[:2]:
            print("==== %s: left out, it says that it needs Python %d.%d or newer, and this is %d.%d" % (name, *least, *sys.version_info[:2]), flush=True)
            left.append(name)
            chosen.remove(name)
    if not chosen:
        p.error("nothing to run: each of these needs a newer Python")
    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as pool:
        for done in concurrent.futures.as_completed([pool.submit(run, n, found[n], a.timeout) for n in chosen]):
            name, bad, took, out = done.result()
            print("==== %s: %s, %.0f s" % (name, "FAILED, " + bad if bad else "ok", took), flush=True)
            sys.stdout.buffer.write(out + b"\n")
            sys.stdout.flush()
            if bad:
                failed.append(name)
    print("run-shipped: %d of %d self-tests passed%s%s" % (
        len(chosen) - len(failed), len(chosen), "; failed: " + ", ".join(sorted(failed)) if failed else "",
        "; left out, by the Python they need: " + ", ".join(sorted(left)) if left else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
