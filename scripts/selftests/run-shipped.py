#!/usr/bin/env python3
"""Run the self-test of every script a plugin ships, side by side, and fail where any fails.

  run-shipped.py [--only NAME[,NAME…] | --except NAME[,NAME…]] [--jobs N] [--timeout SECONDS] [--list]
  run-shipped.py --selftest

.github/workflows/macos.yml runs it on macOS; .github/workflows/validate-catalog.yml keeps its own step per script on
Linux and does not use it. The scripts are found, never listed: each plugins/*/scripts/*.py whose text holds
"--selftest", one of each set of byte-identical copies, and the shell self-tests beside this file that SHELL names. So
a new script's self-test runs on macOS with no edit here. A name is a file's base name; one matching no script is a
usage error, as is a selection that leaves none, so a renamed script cannot drop out of a selection unseen.

Each test's output is printed whole once it ends, under a line naming it, its time and its exit code. A test that passes
its time limit is killed with everything it started, and one that exits 0 and prints nothing has tested nothing: both
fail. Exit 0 where all passed, 1 where any failed, 2 on a usage error. --selftest runs this script on tests of its own
making and none of the shipped ones; validate-catalog.yml runs it.
"""
import argparse
import concurrent.futures
import glob
import hashlib
import os
import signal
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUNNING = []  # the tests under way
SHELL = ("statusline_selftest.sh", "statusline_refresh_selftest.sh", "preload_context_selftest.sh")


def shipped():
    """{base name: command} of every self-test, a script's copies counted once."""
    found, seen = {}, {}
    for path in sorted(glob.glob(os.path.join(ROOT, "plugins", "*", "scripts", "*.py"))):
        with open(path, "rb") as fh:
            data = fh.read()
        name, digest = os.path.basename(path), hashlib.sha256(data).hexdigest()
        if b'"--selftest"' not in data or digest in seen:
            continue
        if name in found:
            sys.exit("run-shipped: two different scripts are named %s: %s and %s" % (name, found[name][1], path))
        seen[digest], found[name] = path, [sys.executable, path, "--selftest"]
    for name in SHELL:
        found[name] = ["bash", os.path.join(ROOT, "scripts", "selftests", name)]
    return found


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
    p = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    g = p.add_mutually_exclusive_group()
    g.add_argument("--only", default="")
    g.add_argument("--except", dest="leave", default="")
    p.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    p.add_argument("--timeout", type=float, default=5400, help="seconds each test may take (5400; the longest took 1813 on a hosted Mac, whose job ends at 7200)")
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
    failed = []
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
    print("run-shipped: %d of %d self-tests passed%s" % (
        len(chosen) - len(failed), len(chosen), "; failed: " + ", ".join(sorted(failed)) if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
