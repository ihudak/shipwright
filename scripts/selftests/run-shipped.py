#!/usr/bin/env python3
"""Run the self-test of every script a plugin ships, side by side, and fail where any fails.

  run-shipped.py [--only NAME[,NAME…] | --except NAME[,NAME…]] [--jobs N] [--timeout SECONDS] [--list]

.github/workflows/macos.yml runs it on macOS; .github/workflows/validate-catalog.yml keeps its own step per script on
Linux and does not use it. The scripts are found, never listed: each plugins/*/scripts/*.py whose text holds
"--selftest", one of each set of byte-identical copies, and the shell self-tests beside this file that SHELL names. So
a new script's self-test runs on macOS with no edit here. A name is a file's base name; one matching no script is a
usage error, as is a selection that leaves none, so a renamed script cannot drop out of a selection unseen.

Each test's output is printed whole once it ends, under a line naming it, its time and its exit code. A test that passes
its time limit is killed with everything it started, and one that exits 0 and prints nothing has tested nothing: both
fail. Exit 0 where all passed, 1 where any failed, 2 on a usage error.
"""
import argparse
import concurrent.futures
import glob
import hashlib
import os
import signal
import subprocess
import sys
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


def main():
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
