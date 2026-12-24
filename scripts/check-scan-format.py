#!/usr/bin/env python3
"""Check that register.py still reads the report the current Claude Security writes.

`/security-workflows:scan` records what Claude Security reports, and
`plugins/security-workflows/scripts/register.py` reads that report by its form: the revision stamp,
and one JSON line for each finding. Claude Security is another marketplace's plugin, updated on its
own, and nobody here follows its releases. Between 0.12.0 and 0.13.1 it renamed the mode of a scan
and wrote file names another way, and no fix was closed by a scan of that release until
`security-workflows` 0.14.0. `.github/workflows/scan-format.yml` runs this script weekly against the
latest release, and `.github/workflows/validate-catalog.yml` runs its `--selftest` on every push.

No model and no network is needed. The scripts that write the report take the scan's own records as
files, so this makes a small repository and the record of one finding in it, has the release's
`write_scan_meta.py` and `render_report.py` write the report, for a whole-repository scan and for a
scan of a branch's changes, and reads each with register.py. The finding's file has a name with a
space, a letter outside ASCII, brackets and a percent sign.

What fails (exit 1, one line per finding): register.py refuses the report, or its folder's name;
the stamp's mode is none it takes for that kind of scan, so no scan would close a fix, or a change
scan would; the commit, the effort or the clean tree reads as another; the finding is not there, or
its file, line, severity or CWE reads as another; or its ID is not made as register.py makes one
again, so a judged finding a scan only lists would be asked about again. An unverified report is
expected: the record holds no votes.

Exit 0: the report reads as it should. Exit 1: it does not. Exit 2: the check could not run -- no
such plugin, no git, or its two scripts no longer take the records this makes, whose form is Claude
Security's own business: bring this script up to date by hand, and look at the report's form then.

Usage:
  python3 scripts/check-scan-format.py --plugin DIR
  python3 scripts/check-scan-format.py --selftest

DIR is Claude Security's own folder, the one holding .claude-plugin/ and scripts/. Its two scripts
are run, and nothing else of it. The self-test runs neither: it makes a stand-in for them at run
time, and has it write the report of 0.13.1 and forms that differ from it.
"""

import argparse
import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTER = os.path.join(ROOT, "plugins", "security-workflows", "scripts", "register.py")
NAME = "src/a b/caf\u00e9 [1] 100%.py"
CODE = 'import db\n\n\ndef find(q):\n    return db.execute("select " + q)\n'
FINDING = {"id": "F1", "title": "SQL injection", "impact": "reads any row", "file": NAME, "line": 5, "symbol": "find",
           "description": "The query is joined from the caller's text.", "exploit_scenario": "", "preconditions": [],
           "severity": "HIGH", "confidence": "high", "cwe_id": "CWE-89", "recommendation": "Bind the value.",
           "snippet": 'return db.execute("select " + q)'}


class Unrunnable(Exception):
    """The check could not run; main() prints the message and exits 2."""


def register():
    """register.py as a module, writing no bytecode beside it."""
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("register", REGISTER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _env(home):
    """No configuration of the machine's or of the person's, no clean-up of git's own, and no other session's folder."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "CLAUDE_"))}
    env.update(HOME=home, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_COUNT="2",
               GIT_CONFIG_KEY_0="gc.auto", GIT_CONFIG_VALUE_0="0", GIT_CONFIG_KEY_1="maintenance.auto",
               GIT_CONFIG_VALUE_1="false", PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    for who in ("AUTHOR", "COMMITTER"):
        env.update({"GIT_%s_NAME" % who: "check", "GIT_%s_EMAIL" % who: "check@example.invalid"})
    return env


def _run(argv, cwd, env):
    try:
        ran = subprocess.run(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=300)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise Unrunnable("%s did not run: %s" % (os.path.basename(argv[0]), type(e).__name__))
    if ran.returncode != 0:
        raise Unrunnable("%s exited %d: %s" % (" ".join(os.path.basename(a) for a in argv[:3]), ran.returncode,
                                               (ran.stderr or ran.stdout).strip()[:600]))
    return ran.stdout


def _repository(tmp, env):
    """A repository whose main holds one file, and whose branch, checked out, adds the finding's."""
    repo = os.path.join(tmp, "repo")
    os.makedirs(os.path.join(repo, os.path.dirname(NAME)))
    with open(os.path.join(repo, "README"), "w", encoding="utf-8") as fh:
        fh.write("a repository\n")
    git = lambda *args: _run(["git", "-C", repo, *args], tmp, env)
    git("init", "-q", "-b", "main")
    git("add", "-A")
    git("commit", "-q", "-m", "first")
    git("switch", "-q", "-c", "work")
    with open(os.path.join(repo, NAME), "w", encoding="utf-8") as fh:
        fh.write(CODE)
    git("add", "-A")
    git("commit", "-q", "-m", "second")
    return repo, git("rev-parse", "HEAD").strip()


def _report(plugin, tmp, repo, kind, env):
    """The folder of the report the plugin's own scripts write of the finding, for a scan of `kind`."""
    scripts = os.path.join(plugin, "scripts")
    meta, render = (os.path.join(scripts, n) for n in ("write_scan_meta.py", "render_report.py"))
    for path in (meta, render):
        if not os.path.isfile(path):
            raise Unrunnable("%s is not there: name Claude Security's own folder with --plugin" % path)
    out = os.path.join(tmp, "reports-" + kind)
    os.makedirs(out)
    if kind == "scan":
        folder = os.path.join(out, "CLAUDE-SECURITY-20260101-000000")
        run_dir = os.path.join(folder, ".claude-security-run")
        os.makedirs(run_dir)
        _run([sys.executable, meta, run_dir, repo, "--mode", "scan", "--effort", "high"], repo, env)
    else:  # it makes the report's folder itself, and names it on a line of its own
        said = _run([sys.executable, meta, out, repo, "--mode", "changes", "--effort", "high", "--base", "main"], repo, env)
        made = [n for n in os.listdir(out) if os.path.isdir(os.path.join(out, n))]
        if len(made) != 1:
            raise Unrunnable("write_scan_meta.py made %d report folders where one was looked for: %s" % (len(made), said[:300]))
        folder = os.path.join(out, made[0])
        run_dir = os.path.join(folder, ".claude-security-run")
    for name, held in (("findings.json", json.dumps([FINDING])), ("coverage.json", "{}"), ("coverage.md", "Read src.\n")):
        with open(os.path.join(run_dir, name), "w", encoding="utf-8") as fh:
            fh.write(held)
    _run([sys.executable, render, run_dir, "--products-dir", folder], repo, env)
    return folder


def check(plugin):
    """What register.py reads otherwise than it should, one line each."""
    reg, found = register(), []
    with tempfile.TemporaryDirectory(prefix="scan-format-") as tmp:
        tmp = os.path.realpath(tmp)
        env = _env(tmp)
        repo, head = _repository(tmp, env)
        for kind, modes in (("scan", reg.FULL_SCAN), ("changes", reg.CHANGE_SCAN)):
            folder = _report(os.path.abspath(plugin), tmp, repo, kind, env)
            say = lambda text: found.append("%s: %s" % ("a codebase scan" if kind == "scan" else "a change scan", text))
            try:
                reg.name_folder(folder, repo)
                scan, findings = reg.load_scan(folder)
            except reg.Unrunnable as e:
                say("register.py refuses the report: %s" % str(e).replace(tmp, "<scratch>"))
                continue
            if scan["mode"] not in modes:
                say("the stamp's mode is %r, and register.py knows %s" % (scan["mode"], ", ".join(modes)))
            for key, want in (("commit", head), ("effort", "high"), ("dirty", False), ("verified", False), ("scope", [])):
                if scan[key] != want:
                    say("its %s reads as %r, where it is %r" % (key, scan[key], want))
            if len(findings) != 1:
                say("%d findings read, where the report holds one" % len(findings))
                continue
            f = findings[0]
            for key, want in (("path", NAME), ("line", FINDING["line"]), ("severity", "HIGH"), ("cwe", "CWE-89"),
                              ("confidence", "high"), ("title", FINDING["title"])):
                if f[key] != want:
                    say("the finding's %s reads as %r, where it is %r" % (key, f[key], want))
            if not reg._proven(CODE.encode("utf-8").split(b"\n"), f):
                say("the finding's ID, %s, is not made as register.py makes one again" % f["reported_pid"])
    return found


# ---- the self-test ----

# A stand-in for the plugin's two scripts: what 0.13.1 writes, with one thing of it changed where CHANGE names it.
STAND_IN = '''import hashlib, json, os, subprocess, sys
CHANGE = %r
if os.path.basename(sys.argv[0]) == "write_scan_meta.py":
    folder, repo, mode = sys.argv[1], sys.argv[2], sys.argv[4]
    if mode == "changes":
        folder = os.path.join(folder, "CLAUDE-SECURITY-20260102-000000", ".claude-security-run")
        os.makedirs(folder)
    with open(os.path.join(folder, "scan-meta.json"), "w") as fh:
        json.dump({"mode": mode, "root": repo, "effort": sys.argv[6]}, fh)
    sys.exit(0)
run, out = sys.argv[1], sys.argv[3]
meta = json.load(open(os.path.join(run, "scan-meta.json")))
if CHANGE == "refuses":
    sys.exit("render_report.py: findings.json has another form")
head = subprocess.run(["git", "-C", meta["root"], "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
(f,) = json.load(open(os.path.join(run, "findings.json"), encoding="utf-8"))
text = open(os.path.join(meta["root"], f["file"]), encoding="utf-8").read().split("\\n")
near = "\\n".join(" ".join(x.split()) for x in text[f["line"] - 4:f["line"] + 3])
key = json.dumps(["CWE-89", f["file"], near], separators=(",", ":"))
made = {"id-hash": hashlib.sha1, "": hashlib.sha256}.get(CHANGE, hashlib.sha256)(key.encode()).hexdigest()
made = made.ljust(64, "0")
f["claudeSecurityPluginFindingId"] = ("v4:" if CHANGE == "id-version" else "v3:") + made
f["file"] = f["file"].replace(" ", "%%20") if CHANGE == "file" else f["file"].replace("%%", "%%25")
if CHANGE == "line":
    f["line"] = str(f["line"])
if CHANGE == "severity":
    f["severity"] = "SEVERE"
name = {"scan": "scan.full", "changes": "scan.changes"}[meta["mode"]]
if CHANGE == "modes-swapped":
    name = {"scan.full": "scan.changes", "scan.changes": "scan.full"}[name]
if CHANGE == "shifted":
    f.update(line=f["line"] + 1, cwe_id="CWE-79", title="another")
stamp = {"scan_id": "7ae9d381-2dca-49ca-817f-b00dfdd5cbde", "mode": "review" if CHANGE == "mode" else name,
         "generated_at": "2026-01-01T00:00:00+00:00", "scope": [], "scan_prefix": "", "effort": meta["effort"],
         "revision": {"commit": head, "dirty": False}, "verification": {"status": "unverified"}}
if CHANGE == "revision":
    stamp["revision"]["dirty"], stamp["effort"] = True, "medium"
if CHANGE == "stamp":
    stamp["commit"] = stamp.pop("revision")["commit"]
with open(os.path.join(out, "CLAUDE-SECURITY-REVISION-%%s.json" %% head[:12]), "w") as fh:
    json.dump(stamp, fh)
with open(os.path.join(out, "CLAUDE-SECURITY-RESULTS.jsonl"), "w", encoding="utf-8") as fh:
    fh.write("" if CHANGE == "left-out" else json.dumps(f, ensure_ascii=False) + "\\n")
'''
# Each change, and words of a line the check then prints; None for a check that could not run.
CASES = (("", ""), ("mode", "the stamp's mode is 'review'"), ("file", "the finding's path reads as"),
         ("line", "register.py refuses the report"), ("severity", "register.py refuses the report"),
         ("stamp", "register.py refuses the report"), ("id-version", "is not made as register.py makes one again"),
         ("id-hash", "is not made as register.py makes one again"), ("left-out", "0 findings read"),
         ("modes-swapped", "the stamp's mode is"), ("shifted", "the finding's line reads as"),
         ("shifted", "the finding's cwe reads as"), ("shifted", "the finding's title reads as"),
         ("revision", "its dirty reads as"), ("revision", "its effort reads as"), ("refuses", None))


def selftest():
    failed = 0
    for change, want in CASES:
        with tempfile.TemporaryDirectory(prefix="scan-format-selftest-") as tmp:
            os.makedirs(os.path.join(tmp, "scripts"))
            for name in ("write_scan_meta.py", "render_report.py"):
                with open(os.path.join(tmp, "scripts", name), "w", encoding="utf-8") as fh:
                    fh.write(STAND_IN % change)
            try:
                got = check(tmp)
            except Unrunnable as e:
                got = e
            if change in ("", "mode", "refuses"):  # what the workflow reads: the exit
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    code = main(["--plugin", tmp])
                if code != {"": 0, "mode": 1, "refuses": 2}[change]:
                    got = "exit %s, read as %s" % (code, got)
        if want is None:
            ok = isinstance(got, Unrunnable) and "render_report.py" in str(got)
        elif want == "":
            ok = got == []
        else:  # found in both kinds of scan
            ok = isinstance(got, list) and all(any(g.startswith(k) and want in g for g in got)
                                               for k in ("a codebase scan", "a change scan"))
        print("%s %s" % ("ok  " if ok else "FAIL", change or "the form of 0.13.1"))
        if not ok:
            failed += 1
            print("     got: %s" % (got,))
    try:
        check(os.path.join(ROOT, "no-such-plugin"))
        ok = False
    except Unrunnable as e:
        ok = "--plugin" in str(e)
    print("%s no such plugin" % ("ok  " if ok else "FAIL"))
    return 1 if failed or not ok else 0


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    parser = argparse.ArgumentParser(prog="check-scan-format.py", description=__doc__.splitlines()[0])
    parser.add_argument("--plugin", required=True, metavar="DIR")
    args = parser.parse_args(argv)
    try:
        found = check(args.plugin)
    except Unrunnable as e:
        print("check-scan-format: not run: %s" % e, file=sys.stderr)
        return 2
    for line in found:
        print(line)
    if found:
        print("%d finding(s): register.py does not read this release's report as it should" % len(found))
        return 1
    print("register.py reads this release's report, of a codebase scan and of a change scan")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
