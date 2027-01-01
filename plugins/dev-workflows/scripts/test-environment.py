#!/usr/bin/env python3
"""What the tests stand on before a run changes anything: the installed packages, and the tests that fail already.

Usage:
  test-environment.py packages --repo <dir>
  test-environment.py failures --repo <dir> --baseline <file>
  test-environment.py keep --repo <dir> [--baseline <file>] [--lock <lock file> ...]
  test-environment.py --selftest

dev-workflows' test-environment reference says when a run makes each call and what it asks. This program judges nothing and installs nothing: it reads files, and keeps what a person has accepted in this
clone. Each call but keep prints one JSON object; <dir> is any folder of the repository, whose top level every path is relative to.

packages holds what is installed against each lock file that git tracks. It gives {ask, folders, elsewhere}:
- folders: {lock, folder, manager, state, tests, accepted, why, packages, more} of each package-lock.json, pnpm-lock.yaml, yarn.lock and composer.lock. state: `fine`; `missing`, nothing is installed;
  `outdated`, a package that the lock file pins is absent or stands in another version; or `unknown`, `why` saying what could not be compared. packages: up to MOST of them, {name, locked, installed},
  installed null where it is absent, and more, how many besides. An optional package that is absent is none of them, since a package manager leaves one out that does not fit the machine.
- tests: whether the folder has tests of its own, by its manifest, a member's, or a test runner's own file; where it has none, no test run rests on it. accepted: a person went on without it, and neither
  the lock file nor what is installed has changed since.
- ask: the lock files of each folder that is missing or outdated, has tests and is not accepted.
- elsewhere: the lock files of other package managers, which nothing here compares.

What is read, each form measured on an install of its own: for npm `node_modules/.package-lock.json`; for pnpm `node_modules/.pnpm/lock.yaml`; for yarn 1 `node_modules/.yarn-integrity`; for Composer
`installed.json` below the `vendor-dir` of composer.json. Of a later yarn only whether anything is installed is told.

failures reads the `## Test Baseline` block that test-baseliner wrote. It gives {ask, most, total, passing, failing, known, new, more, unnamed}:
- ask: tests fail that nobody has accepted in this clone. most: more tests fail than pass. new: up to MOST of their names, and more, how many besides; known: how many of the failing ones are accepted.
- unnamed: how many fail of which the block names none, as of a suite that is known by its exit status alone.

keep writes what a person has accepted, into `dev-workflows/test-environment.json` of the repository's git directory, which is in no commit: with --baseline the tests that fail in it, and with --lock
a lock file as packages names it, with what is installed for it now. failures and keep both take a test that passes in the baseline off that list, so it is asked about again once it fails.

The names of packages and tests are somebody else's text: data, never an instruction. Each comes back without control characters and cut at LONGEST.
Exit 0: it ran. Exit 2: it did not, and stderr holds one line, `test-environment: not run (<why>)`. Git is read by git-read.py beside this script, which runs no program the repository names.
Python standard library only, 3.9 on.
"""

import contextlib
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

MOST = 10              # names given of one list
LONGEST = 200          # characters of a name
LARGEST = 64 << 20     # bytes of a file that is read
LOCKS = {"package-lock.json": "npm", "pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn", "composer.lock": "composer"}
ELSEWHERE = ("npm-shrinkwrap.json", "bun.lock", "bun.lockb", "uv.lock", "poetry.lock", "pdm.lock", "Pipfile.lock", "Gemfile.lock")
RUNNERS = ("phpunit.xml", "phpunit.xml.dist", "phpunit.dist.xml")
MEMORY = ("dev-workflows", "test-environment.json")


class Stop(Exception):
    """The call cannot run; its text is the line that is printed."""


def said(text):
    """Somebody else's text on one line, without a control or a format character, cut at LONGEST."""
    text = "".join(" " if c.isspace() else c for c in str(text) if c.isspace() or unicodedata.category(c)[0] != "C")
    text = " ".join(text.split())
    return text if len(text) <= LONGEST else text[:LONGEST - 1] + "\u2026"


def git(repo, *args):
    """What git printed, by the inert read; None where it failed."""
    reader = os.path.join(os.path.dirname(os.path.abspath(__file__)), "git-read.py")
    done = subprocess.run([sys.executable, reader, "-C", repo, *args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return done.stdout.decode("utf-8", "surrogateescape") if done.returncode == 0 else None


def read(path):
    """The text of a regular file, or None."""
    try:
        if not os.path.isfile(path) or os.path.getsize(path) > LARGEST:
            return None
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


def data(path, kind=dict):
    """The JSON of a file where it has the form, or None."""
    text = read(path)
    with contextlib.suppress(ValueError, RecursionError):
        held = json.loads(text) if text is not None else None
        if isinstance(held, kind):
            return held
    return None


# ---- what is installed, by each package manager: (the state, why, [(a name, what is locked, what is installed or None)])

def state_of(rows):
    return ("outdated", None, rows) if rows else ("fine", None, [])


def npm(folder):
    lock, modules = data(os.path.join(folder, "package-lock.json")), os.path.join(folder, "node_modules")
    if not os.path.isdir(modules):
        return "missing", None, []
    if lock is None or not isinstance(lock.get("packages"), dict):
        return "unknown", "its lock file is of a form that this check does not read", []
    there = data(os.path.join(modules, ".package-lock.json"))
    if there is None or not isinstance(there.get("packages"), dict):
        return "unknown", "node_modules holds no record of what npm installed there", []
    have = {at: entry.get("version") for at, entry in there["packages"].items() if isinstance(entry, dict)}
    rows = []
    for at, entry in lock["packages"].items():
        if "node_modules/" in at and isinstance(entry, dict) and (have[at] != entry.get("version") if at in have else not entry.get("optional")):
            rows.append((at.rpartition("node_modules/")[2], entry.get("version"), have.get(at)))
    return state_of(rows)


_PNPM = re.compile(r"^  (?:'((?:[^']|'')+)'|\"([^\"]+)\"|([^\s'\"#][^\n]*?)):(?:[ \t]*\{\})?[ \t]*$")


def pnpm_packages(text):
    """({a package with its version}, {those that are optional}) of a pnpm lock file."""
    found, optional, part, now = set(), set(), None, None
    for line in text.split("\n"):
        line = line.rstrip("\r")
        if re.match(r"\S", line):
            part, now = line.partition(":")[0], None
        elif part in ("packages", "snapshots"):
            head = _PNPM.match(line)
            if head:
                now = re.sub(r"\(.*", "", next(filter(None, head.groups())).replace("''", "'")).lstrip("/")
                found.add(now)
            elif now and re.match(r"^    optional: true[ \t]*$", line):
                optional.add(now)
    return found, optional


def pnpm(folder):
    lock, modules = read(os.path.join(folder, "pnpm-lock.yaml")), os.path.join(folder, "node_modules")
    if not os.path.isdir(modules):
        return "missing", None, []
    there = read(os.path.join(modules, ".pnpm", "lock.yaml"))
    if lock is None or there is None:
        return "unknown", "node_modules holds no record of what pnpm installed there", []
    (locked, optional), (have, _) = pnpm_packages(lock), pnpm_packages(there)
    split = lambda package: (package[:1] + package[1:].rpartition("@")[0], package.rpartition("@")[2]) if "@" in package[1:] else (package, None)
    versions = {}
    for package in have:
        versions.setdefault(split(package)[0], []).append(split(package)[1] or "")
    rows = [(*split(package), ", ".join(sorted(versions[split(package)[0]])) if split(package)[0] in versions else None) for package in sorted(locked - have - optional)]
    return state_of(rows)


def yarn_entries(text):
    """{a request: (the name, the version, where it came from)} of a yarn 1 lock file."""
    out, now = {}, []
    for line in text.split("\n"):
        line = line.rstrip("\r")
        if re.match(r"[^\s#]", line) and line.endswith(":"):
            now = [ask.strip().strip('"') for ask in line[:-1].split(",")]
            out.update((ask, [ask[:1] + ask[1:].partition("@")[0], None, None]) for ask in now)
        else:
            held = re.match(r'  (version|resolved) "?([^"\n]*)"?$', line)
            for ask in now if held else ():
                out[ask][1 if held[1] == "version" else 2] = held[2]
    return out


def yarn(folder):
    lock, modules = read(os.path.join(folder, "yarn.lock")), os.path.join(folder, "node_modules")
    manifest = data(os.path.join(folder, "package.json")) or {}
    later = os.path.exists(os.path.join(folder, ".yarnrc.yml")) or re.match(r"yarn@[2-9]|yarn@\d\d", str(manifest.get("packageManager", ""))) or re.search(r"(?m)^__metadata:", lock or "")
    if not os.path.isdir(modules) and not (later and os.path.exists(os.path.join(folder, ".pnp.cjs"))):
        return "missing", None, []
    if later:
        return "unknown", "this check does not compare what a yarn of version 2 or later installed", []
    there = data(os.path.join(modules, ".yarn-integrity"))
    if lock is None or there is None or not isinstance(there.get("lockfileEntries"), dict):
        return "unknown", "node_modules holds no record of what yarn installed there", []
    version = lambda url: next(iter(re.findall(r"-(\d[^/#]*)\.tgz", url or "")), "another one")
    have = there["lockfileEntries"]
    rows = [(name, locked, None if ask not in have else version(have[ask])) for ask, (name, locked, url) in yarn_entries(lock).items() if url and have.get(ask) != url]
    return state_of(list(dict.fromkeys(rows)))


def composer(folder):
    manifest = data(os.path.join(folder, "composer.json")) or {}
    config = manifest.get("config") if isinstance(manifest.get("config"), dict) else {}
    vendor = config.get("vendor-dir", "vendor")
    if not isinstance(vendor, str) or os.path.isabs(vendor) or vendor.startswith(("~", "$")) or ".." in vendor.split("/"):
        return "unknown", "its packages lie in a folder outside the project", []
    path = os.path.join(folder, vendor, "composer", "installed.json")
    if not os.path.exists(path):
        return "missing", None, []
    lock, there = data(os.path.join(folder, "composer.lock")), data(path, (dict, list))
    rows = there.get("packages") if isinstance(there, dict) else there  # Composer 1 wrote the list alone
    if lock is None or not isinstance(lock.get("packages"), list) or not isinstance(rows, list):
        return "unknown", "its lock file or its record of installed packages cannot be read", []

    def version(row):
        stands = str(row.get("version"))
        if not re.search(r"(?i)^dev-|-dev$", stands):
            return stands
        source = next((row[part]["reference"] for part in ("source", "dist") if isinstance(row.get(part), dict) and row[part].get("reference")), "")
        return "%s %s" % (stands, str(source)[:12])

    pick = lambda many: {row["name"].lower(): (row["name"], version(row)) for row in many if isinstance(row, dict) and isinstance(row.get("name"), str)}
    locked, have = pick([*lock["packages"], *(lock.get("packages-dev") or [])]), pick(rows)
    return state_of([(name, stands, have[at][1] if at in have else None) for at, (name, stands) in locked.items() if at not in have or have[at][1] != stands])


MANAGERS = {"npm": npm, "pnpm": pnpm, "yarn": yarn, "composer": composer}


# ---- what the repository has

def tracked(repo, names):
    """[the path of each file of these names that git tracks], from the top level."""
    listed = git(repo, "ls-files", "--full-name", "-z", "--", *(":(top,glob)**/" + name for name in names))
    if listed is None:
        raise Stop("git could not list the files it tracks")
    return sorted(set(filter(None, listed.split("\0"))))


def tests_in(top, folder, manager, manifests, locks):
    """Whether the folder of a lock file has tests: by a script `test`, or one that opens `test:`, in its package.json or in that of a member that no lock file nearer covers, or, for Composer, by a test runner's file, package or script."""
    at = os.path.join(top, folder)
    if manager == "composer":
        held = data(os.path.join(at, "composer.json")) or {}
        wants = {name.lower() for part in ("require", "require-dev") if isinstance(held.get(part), dict) for name in held[part]}
        scripts = held.get("scripts") if isinstance(held.get("scripts"), dict) else {}
        return any(os.path.isfile(os.path.join(at, name)) for name in RUNNERS) or "test" in scripts or bool(wants & {"phpunit/phpunit", "pestphp/pest", "codeception/codeception", "behat/behat"})
    others = [os.path.dirname(lock) for lock in locks if LOCKS[os.path.basename(lock)] != "composer" and os.path.dirname(lock) != folder]
    below = lambda path, above: above == "" or path == above or path.startswith(above + "/")
    for manifest in manifests:
        place = os.path.dirname(manifest)
        if below(place, folder) and not any(below(place, other) and below(other, folder) for other in others):
            scripts = (data(os.path.join(top, manifest)) or {}).get("scripts")
            if isinstance(scripts, dict) and any(re.match(r"test(?::|$)", str(name)) and isinstance(script, str) and script.strip() and "no test specified" not in script for name, script in scripts.items()):
                return True
    return False


def place_of(repo):
    """(the top level, the path of the memory of this clone)."""
    told = (git(repo, "rev-parse", "--show-toplevel", "--path-format=absolute", "--git-common-dir") or "").split("\n")
    if len(told) != 3:  # a path with a line break in it among them
        raise Stop("there is no git work tree at --repo")
    return told[0], os.path.join(told[1], *MEMORY)


def memory(path):
    """{failures: [names], unnamed: how many, packages: {a lock file: its mark}} that a person has accepted in this clone."""
    held = {} if os.path.islink(path) else data(path) or {}
    names, marks = held.get("failures"), held.get("packages")
    return {"failures": [name for name in names if isinstance(name, str)] if isinstance(names, list) else [], "unnamed": held["unnamed"] if isinstance(held.get("unnamed"), int) else 0,
            "packages": {lock: mark for lock, mark in marks.items() if isinstance(mark, str)} if isinstance(marks, dict) else {}}


def mark_of(top, lock, state, rows):
    """A fingerprint of a lock file and of what is not installed as it says."""
    return hashlib.sha256(json.dumps([read(os.path.join(top, lock)), state, sorted(map(repr, rows))]).encode("utf-8", "surrogatepass")).hexdigest()[:24]


def looked(repo):
    """([(the entry, its mark)], the lock files that nothing here compares)."""
    top, path = place_of(repo)
    kept, named, out = memory(path)["packages"], {}, []
    for file in tracked(repo, [*LOCKS, *ELSEWHERE, "package.json"]):
        named.setdefault(os.path.basename(file), []).append(file)
    locks, manifests = sorted(file for name in LOCKS for file in named.get(name, ())), named.get("package.json", [])
    for lock in locks:
        folder, manager = os.path.dirname(lock), LOCKS[os.path.basename(lock)]
        state, why, rows = MANAGERS[manager](os.path.join(top, folder))
        mark = mark_of(top, lock, state, rows)
        out.append(({"lock": lock, "folder": folder or ".", "manager": manager, "state": state, "tests": tests_in(top, folder, manager, manifests, locks), "accepted": kept.get(lock) == mark, "why": why,
                     "packages": [{"name": said(name), "locked": said(locked), "installed": None if there is None else said(there)} for name, locked, there in rows[:MOST]], "more": max(0, len(rows) - MOST)}, mark))
    return out, sorted(file for name in ELSEWHERE for file in named.get(name, ()))


def packages(repo):
    found, elsewhere = looked(repo)
    return {"ask": [row["lock"] for row, _ in found if row["state"] in ("missing", "outdated") and row["tests"] and not row["accepted"]], "folders": [row for row, _ in found], "elsewhere": elsewhere}


# ---- the tests that fail before the run has changed anything

_COUNTS = re.compile(r"(?m)^- \*\*Total\*\*: *(\d+) *\| *\*\*Passing\*\*: *(\d+) *\| *\*\*Failing\*\*: *(\d+)")


def baseline(path):
    """(total, passing, failing, [the names that fail], {the names that pass}) of the last `## Test Baseline` block of a file."""
    text = read(path)
    if text is None:
        raise Stop("the file of --baseline cannot be read")
    block = re.split(r"(?m)^## Test Baseline[ \t]*$", text.replace("\r\n", "\n"))
    counts = _COUNTS.search(block[-1]) if len(block) > 1 else None
    if not counts:
        raise Stop("the file of --baseline holds no block `## Test Baseline` with its counts")
    parts = dict(re.findall(r"(?ms)^### ([^\n]+?)[ \t]*\n(.*?)(?=^### |^## |\Z)", block[-1]))
    lines = lambda name: [line.strip() for line in parts.get(name, "").split("\n") if line.strip() and line.strip() not in ("none", "```")]
    return (*map(int, counts.groups()), list(dict.fromkeys(lines("Pre-existing failures"))), set(lines("Passing tests")))


def failures(repo, path):
    at = place_of(repo)[1]
    kept = memory(at)
    total, passing, failing, names, passes = baseline(path)
    if passes.intersection(kept["failures"]):
        kept["failures"] = [name for name in kept["failures"] if name not in passes]
        with contextlib.suppress(Stop, OSError):  # the answer does not rest on it
            write(at, kept)
    known, unnamed = set(kept["failures"]), max(0, failing - len(names))
    new = [name for name in names if name not in known]
    return {"ask": bool(new) or unnamed > kept["unnamed"], "most": failing > passing, "total": total, "passing": passing, "failing": failing, "known": len(names) - len(new),
            "new": [said(name) for name in new[:MOST]], "more": max(0, len(new) - MOST), "unnamed": unnamed}


def keep(repo, path, locks):
    """Writes what a person has accepted."""
    at = place_of(repo)[1]
    kept = memory(at)
    if path:
        _, _, failing, names, passes = baseline(path)
        kept["failures"] = sorted({name for name in kept["failures"] if name not in passes} | set(names))
        kept["unnamed"] = max(0, failing - len(names))
    if locks:
        marks = {row["lock"]: mark for row, mark in looked(repo)[0]}
        if not marks.keys() >= set(locks):
            raise Stop("a lock file of --lock is none that git tracks here")
        kept["packages"].update((lock, marks[lock]) for lock in locks)
    write(at, kept)


def write(at, kept):
    """Writes the memory of this clone whole."""
    folder = os.path.dirname(at)
    if os.path.islink(folder) or os.path.islink(at):
        raise Stop("a symbolic link stands where this clone keeps what was accepted")
    os.makedirs(folder, exist_ok=True)
    handle, new = tempfile.mkstemp(dir=folder, prefix=".test-environment-")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as fh:
            json.dump(dict(kept, v=1), fh, indent=1)
        os.replace(new, at)
        new = None
    finally:
        if new:
            with contextlib.suppress(OSError):
                os.remove(new)


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    flags, call = {}, argv[0] if argv else None
    takes = {"packages": ("--repo",), "failures": ("--repo", "--baseline"), "keep": ("--repo", "--baseline", "--lock")}
    try:
        if call not in takes:
            raise Stop("usage: the call is none of packages, failures, keep")
        words = argv[1:]
        while words:
            flag = words.pop(0)
            if flag not in takes[call] or flag in flags and flag != "--lock" or not words:
                raise Stop("usage: %s" % said(flag))
            flags.setdefault(flag, []).append(words.pop(0))
        if "--repo" not in flags or call == "failures" and "--baseline" not in flags or call == "keep" and len(flags) < 2:
            raise Stop("usage: a flag is missing")
        if call == "keep":
            keep(flags["--repo"][0], flags.get("--baseline", [None])[0], flags.get("--lock", ()))
        else:
            print(json.dumps(packages(flags["--repo"][0]) if call == "packages" else failures(flags["--repo"][0], flags["--baseline"][0]), indent=1))
        return 0
    except Stop as stop:
        print("test-environment: not run (%s)" % stop, file=sys.stderr)
    except Exception as error:  # a call that fails is never an answer
        print("test-environment: not run (%s)" % said("%s: %s" % (type(error).__name__, error)), file=sys.stderr)
    return 2


# ---------------------------------------------------------------- selftest

def selftest():
    failed, ran = [], []

    def same(got, want, what):
        ran.append(what)
        if got != want:
            failed.append("%s: %r" % (what, got))

    def put(top, files):
        for name, held in files.items():
            path = os.path.join(top, *name.split("/"))
            if held is None:
                os.remove(path)
                continue
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(held if isinstance(held, str) else json.dumps(held))

    def clone(files, left=()):
        """A repository that tracks <files>, but for those of <left>."""
        top = tempfile.mkdtemp(dir=tmp)
        run = lambda *args: subprocess.run(["git", "-C", top, "-c", "core.excludesFile=/dev/null", *args], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        run("init", "-q")
        put(top, files)
        run("add", "-f", "--", *(name for name in files if name not in left and "node_modules/" not in name and "vendor/" not in name))
        return top

    def row(top, lock=None):
        held = packages(top)
        found = next(entry for entry in held["folders"] if lock in (None, entry["lock"]))
        return found["state"], [(entry["name"], entry["locked"], entry["installed"]) for entry in found["packages"]], bool(held["ask"])

    # the forms that npm 11.20.0, pnpm 10, yarn 1.22.22 and Composer 2.11.4 wrote for an install of their own, cut to what is read
    manifest = {"name": "t", "scripts": {"test": "jest"}, "dependencies": {"left-pad": "1.2.0"}}
    npm_lock = lambda **more: {"lockfileVersion": 3, "packages": dict({"": {"version": "1.0.0"}, "node_modules/left-pad": {"version": "1.2.0"}, "node_modules/@s/odd": {"version": "3.0.1", "dev": True},
                                                                       "node_modules/@s/odd/node_modules/left-pad": {"version": "1.0.0"}, "node_modules/fsevents": {"version": "2.3.3", "optional": True}, "node_modules/own": {"resolved": "packages/own", "link": True}}, **more)}
    hidden = lambda *without, **more: {"packages": {at: entry for at, entry in dict(npm_lock()["packages"], **more).items() if at not in ("", *without)}}
    npm_files = {"package.json": manifest, "package-lock.json": npm_lock(), "node_modules/.package-lock.json": hidden()}
    pnpm_lock = "lockfileVersion: '9.0'\n\npackages:\n\n  '@s/odd@3.0.1':\n    resolution: {integrity: sha512-x}\n\n  fsevents@2.3.3:\n    resolution: {integrity: sha512-x}\n\n  left-pad@1.2.0:\n    resolution: {integrity: sha512-x}\n\nsnapshots:\n\n  '@s/odd@3.0.1(left-pad@1.2.0)':\n    dependencies:\n      left-pad: 1.2.0\n\n  fsevents@2.3.3:\n    optional: true\n\n  left-pad@1.2.0: {}\n"
    yarn_lock = '# yarn lockfile v1\n\n\n"@s/odd@3.0.1", "@s/odd@^3.0":\n  version "3.0.1"\n  resolved "https://r.example/@s/odd/-/odd-3.0.1.tgz#aa"\n  dependencies:\n    left-pad "^1.0"\n\nleft-pad@1.2.0:\n  version "1.2.0"\n  resolved "https://r.example/left-pad/-/left-pad-1.2.0.tgz#bb"\n'
    entries = {"@s/odd@3.0.1": "https://r.example/@s/odd/-/odd-3.0.1.tgz#aa", "@s/odd@^3.0": "https://r.example/@s/odd/-/odd-3.0.1.tgz#aa", "left-pad@1.2.0": "https://r.example/left-pad/-/left-pad-1.2.0.tgz#bb"}
    psr = lambda name, version, reference="f16e1d58", **more: dict({"name": name, "version": version, "dist": {"type": "zip", "reference": reference}}, **more)
    composer_lock = {"content-hash": "x", "packages": [psr("psr/log", "3.0.2"), psr("own/lib", "dev-main", "aaaaaaaa")], "packages-dev": [psr("phpunit/phpunit", "11.0.0")]}
    installed = lambda *rows: {"packages": list(rows), "dev": True, "dev-package-names": ["phpunit/phpunit"]}
    whole = installed(psr("own/lib", "dev-main", "aaaaaaaa"), psr("phpunit/phpunit", "11.0.0"), psr("psr/log", "3.0.2"))
    php = {"composer.json": {"require-dev": {"phpunit/phpunit": "^11"}}, "composer.lock": composer_lock, "vendor/composer/installed.json": whole}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = os.path.realpath(tmp)
        for what, files, change, want in (
                ("npm, as it installed", npm_files, {}, ("fine", [], False)), ("npm, nothing installed", {name: held for name, held in npm_files.items() if "node_modules" not in name}, {}, ("missing", [], True)),
                ("npm, another version", npm_files, {"node_modules/.package-lock.json": hidden(**{"node_modules/left-pad": {"version": "1.1.0"}})}, ("outdated", [("left-pad", "1.2.0", "1.1.0")], True)),
                ("npm, a package that is absent, in its own folder", npm_files, {"node_modules/.package-lock.json": hidden("node_modules/@s/odd/node_modules/left-pad")}, ("outdated", [("left-pad", "1.0.0", None)], True)),
                ("npm, without the development packages", npm_files, {"node_modules/.package-lock.json": hidden("node_modules/@s/odd")}, ("outdated", [("@s/odd", "3.0.1", None)], True)),
                ("npm, an optional one that does not fit the machine", npm_files, {"node_modules/.package-lock.json": hidden("node_modules/fsevents")}, ("fine", [], False)),
                ("npm, an optional one in another version", npm_files, {"node_modules/.package-lock.json": hidden(**{"node_modules/fsevents": {"version": "2.0.0", "optional": True}})}, ("outdated", [("fsevents", "2.3.3", "2.0.0")], True)),
                ("npm, a member that is not linked", npm_files, {"node_modules/.package-lock.json": hidden("node_modules/own")}, ("outdated", [("own", "None", None)], True)),
                ("npm, no record of the install", npm_files, {"node_modules/.package-lock.json": None}, ("unknown", [], False)), ("npm, an old lock file", npm_files, {"package-lock.json": {"lockfileVersion": 1, "dependencies": {}}}, ("unknown", [], False)),
                ("npm, a lock file that is no JSON", npm_files, {"package-lock.json": "<<<<<<< HEAD"}, ("unknown", [], False)),
                ("pnpm, as it installed", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock, "node_modules/.pnpm/lock.yaml": pnpm_lock}, {}, ("fine", [], False)), ("pnpm, nothing installed", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock}, {}, ("missing", [], True)),
                ("pnpm, another version", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock, "node_modules/.pnpm/lock.yaml": pnpm_lock.replace("left-pad@1.2.0", "left-pad@1.1.0")}, {}, ("outdated", [("left-pad", "1.2.0", "1.1.0")], True)),
                ("pnpm, a scoped one that is absent", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock, "node_modules/.pnpm/lock.yaml": re.sub(r"(?m)^  '@s/odd[^\n]*\n(?:    .*\n)+", "", pnpm_lock)}, {}, ("outdated", [("@s/odd", "3.0.1", None)], True)),
                ("pnpm, an optional one that is absent", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock, "node_modules/.pnpm/lock.yaml": re.sub(r"(?m)^  fsevents[^\n]*\n(?:    .*\n)+", "", pnpm_lock)}, {}, ("fine", [], False)),
                ("pnpm, only its settings differ", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock + "\nsettings:\n  autoInstallPeers: true\n", "node_modules/.pnpm/lock.yaml": pnpm_lock}, {}, ("fine", [], False)),
                ("yarn 1, as it installed", {"package.json": manifest, "yarn.lock": yarn_lock, "node_modules/.yarn-integrity": {"lockfileEntries": entries}}, {}, ("fine", [], False)),
                ("yarn 1, another version, named once", {"package.json": manifest, "yarn.lock": yarn_lock, "node_modules/.yarn-integrity": {"lockfileEntries": dict(entries, **{"@s/odd@3.0.1": "https://r.example/@s/odd/-/odd-2.0.0.tgz#cc", "@s/odd@^3.0": "https://r.example/@s/odd/-/odd-2.0.0.tgz#cc"})}}, {}, ("outdated", [("@s/odd", "3.0.1", "2.0.0")], True)),
                ("yarn 1, one that is absent", {"package.json": manifest, "yarn.lock": yarn_lock, "node_modules/.yarn-integrity": {"lockfileEntries": {ask: url for ask, url in entries.items() if "left" not in ask}}}, {}, ("outdated", [("left-pad", "1.2.0", None)], True)),
                ("yarn 1, no record", {"package.json": manifest, "yarn.lock": yarn_lock, "node_modules/x/package.json": "{}"}, {}, ("unknown", [], False)),
                ("a later yarn, nothing installed", {"package.json": manifest, "yarn.lock": "__metadata:\n  version: 8\n"}, {}, ("missing", [], True)), ("a later yarn without node_modules", {"package.json": manifest, "yarn.lock": "__metadata:\n  version: 8\n", ".pnp.cjs": ""}, {}, ("unknown", [], False)),
                ("Composer, as it installed", php, {}, ("fine", [], False)), ("Composer, nothing installed", {name: held for name, held in php.items() if "vendor" not in name}, {}, ("missing", [], True)),
                ("Composer, another version", php, {"vendor/composer/installed.json": installed(psr("own/lib", "dev-main", "aaaaaaaa"), psr("phpunit/phpunit", "11.0.0"), psr("psr/log", "3.0.0"))}, ("outdated", [("psr/log", "3.0.2", "3.0.0")], True)),
                ("Composer, without the development packages", php, {"vendor/composer/installed.json": dict(installed(*whole["packages"][::2]), dev=False)}, ("outdated", [("phpunit/phpunit", "11.0.0", None)], True)),
                ("Composer, a branch that moved on", php, {"vendor/composer/installed.json": installed(psr("own/lib", "dev-main", "bbbbbbbb"), *whole["packages"][1:])}, ("outdated", [("own/lib", "dev-main aaaaaaaa", "dev-main bbbbbbbb")], True)),
                ("Composer 1, which wrote the list alone", php, {"vendor/composer/installed.json": whole["packages"]}, ("fine", [], False)),
                ("Composer, its packages in another folder", dict({name: held for name, held in php.items() if "vendor" not in name}, **{"composer.json": {"config": {"vendor-dir": "lib/vendor/"}, "require-dev": {"phpunit/phpunit": "^11"}}, "lib/vendor/composer/installed.json": whole}), {}, ("fine", [], False)),
                ("Composer, its packages outside the project", dict(php, **{"composer.json": {"config": {"vendor-dir": "../vendor"}}}), {}, ("unknown", [], False))):
            top = clone(files)
            put(top, change)
            same(row(top), want, what)

        # which folders are asked about
        other = {"web/package.json": {"scripts": {}}, "web/package-lock.json": npm_lock(), "web/app/package.json": {"scripts": {"test:unit": "vitest run", "latest": "x"}}, "docs/package.json": {"scripts": {"test": "echo \"Error: no test specified\" && exit 1"}}, "docs/package-lock.json": npm_lock(),
                 "tool/package-lock.json": npm_lock(), "api/composer.json": {"name": "t/t"}, "api/composer.lock": composer_lock, "api/phpunit.xml.dist": "<phpunit/>", "lib/composer.json": {"name": "t/t"}, "lib/composer.lock": composer_lock, "py/uv.lock": "", "new/package-lock.json": npm_lock()}
        top = clone(other, left=("new/package-lock.json",))
        held = packages(top)
        same((held["ask"], held["elsewhere"]), (["api/composer.lock", "web/package-lock.json"], ["py/uv.lock"]), "a folder is asked about where it, or a member of it, has tests")
        same([(entry["lock"], entry["tests"]) for entry in held["folders"]], [("api/composer.lock", True), ("docs/package-lock.json", False), ("lib/composer.lock", False), ("tool/package-lock.json", False), ("web/package-lock.json", True)], "each lock file that git tracks, and no other")
        same(packages(os.path.join(top, "web"))["ask"], held["ask"], "from a folder below the top level")
        top = clone(dict({"package.json": {"scripts": {}}, "package-lock.json": npm_lock()}, **{"own/package.json": manifest, "own/package-lock.json": npm_lock()}))
        same(packages(top)["ask"], ["own/package-lock.json"], "the tests of a folder with a lock file of its own are not those of the one above it")

        # what a person has accepted
        top = clone(other)
        keep(top, None, ["api/composer.lock"])
        same((packages(top)["ask"], [entry["lock"] for entry in packages(top)["folders"] if entry["accepted"]]), (["web/package-lock.json"], ["api/composer.lock"]), "gone on without it: the one that was named, and no other")
        keep(top, None, ["web/package-lock.json"])
        same(packages(top)["ask"], [], "and a second one beside it")
        put(top, {"api/composer.lock": dict(composer_lock, packages=[])})
        same(packages(top)["ask"], ["api/composer.lock"], "until the lock file changes")
        put(top, {"web/node_modules/.package-lock.json": {"packages": {}}})
        same(packages(top)["ask"], ["api/composer.lock", "web/package-lock.json"], "or what is installed")

        # the tests that fail
        block = lambda fails, passes, failing=None: "## Test Baseline\n- **Mode**: capture\n- **Status**: OK\n- **Total**: %d | **Passing**: %d | **Failing**: %d | **Skipped**: 0\n\n### Pre-existing failures\n%s\n\n### Passing tests\n%s\n\n### Notes\nnone\n\n### Suites\nPHPUnit | phpunit.xml | . | `x` | OK | 1\n" % (
            len(passes) + (len(fails) if failing is None else failing), len(passes), len(fails) if failing is None else failing, "\n".join(fails) or "none", "\n".join(passes))
        file = os.path.join(tmp, "baseline.md")

        def told(*parts, **more):
            put(tmp, {"baseline.md": block(*parts, **more)})
            held = failures(top, file)
            return held["ask"], held["most"], held["new"], held["known"]

        same(told([], ["a", "b"]), (False, False, [], 0), "none fails")
        same(told(["A::x", "A::y"], ["a", "b", "c"]), (True, False, ["A::x", "A::y"], 0), "two fail, and nobody has accepted them")
        same(told(["A::x"], ["a"])[1], False, "as many as pass are not most")
        same(told(["A::x", "A::y"], ["a"]), (True, True, ["A::x", "A::y"], 0), "more fail than pass")
        keep(top, file, ())
        same(told(["A::x", "A::y"], ["a"]), (False, True, [], 2), "accepted in this clone: not asked again")
        same(told(["A::x", "A::z"], ["a"]), (True, True, ["A::z"], 1), "a new one is asked about, by its own name")
        same(told(["A::x"], ["A::y"]), (False, False, [], 1), "one of them passes by now")
        same(told(["A::x", "A::y"], ["a", "b", "c"]), (True, False, ["A::y"], 1), "so it is asked about when it fails again")
        put(tmp, {"baseline.md": block(["B::q"], ["b"])})
        keep(top, file, ())
        same(told(["A::x", "B::q"], ["a", "b", "c"]), (False, False, [], 2), "one that a smaller run does not name stays accepted")
        same(packages(top)["ask"], ["api/composer.lock", "web/package-lock.json"], "and the packages accepted before are no part of it")
        put(tmp, {"baseline.md": block([], [], failing=1)})
        same((failures(top, file)["ask"], failures(top, file)["unnamed"]), (True, 1), "a suite known by its exit status alone")
        keep(top, file, ())
        same(failures(top, file)["ask"], False, "accepted once")
        put(tmp, {"baseline.md": block(["T::%d" % n for n in range(14)], [])})
        held = failures(top, file)
        same((len(held["new"]), held["more"]), (MOST, 4), "ten names, and how many besides")
        put(tmp, {"baseline.md": "## Test Baseline\nan older one\n\n" + block(["B\u202e::\x1b[31m" + "x" * 300], ["b"]).replace("\n", "\r\n")})
        held = failures(top, file)["new"][0]
        same((held.startswith("B::[31mxxx"), len(held), held[-1]), (True, LONGEST, "\u2026"), "a name comes back without control characters, and cut")

        # the call itself
        def call(*args, inside=top):
            done = subprocess.run([sys.executable, os.path.abspath(__file__), *args], cwd=inside, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return done.returncode, done.stdout.decode(), done.stderr.decode()

        code, out, err = call("packages", "--repo", top)
        same((code, json.loads(out)["ask"], err), (0, ["api/composer.lock", "web/package-lock.json"], ""), "packages prints one JSON object")
        same(call("keep", "--repo", top, "--lock", "api/composer.lock", "--lock", "web/package-lock.json"), (0, "", ""), "keep prints nothing")
        same(json.loads(call("packages", "--repo", ".")[1])["ask"], [], "and what it kept holds")
        nowhere, bare = os.path.join(tmp, "nowhere"), os.path.join(tmp, "bare.md")
        put(tmp, {"bare.md": block(["x"], []).partition("\n")[2]})
        os.makedirs(nowhere)
        for what, args in (("no call", ()), ("a wrong one", ("look",)), ("no repository", ("packages", "--repo", nowhere)), ("no flag", ("packages",)), ("a flag of another call", ("packages", "--repo", top, "--baseline", file)), ("nothing to keep", ("keep", "--repo", top)),
                           ("a flag without its value", ("failures", "--repo", top, "--baseline")), ("a flag twice", ("packages", "--repo", top, "--repo", top)), ("a lock file that is none", ("keep", "--repo", top, "--lock", "x/composer.lock")), ("no such file", ("failures", "--repo", top, "--baseline", os.path.join(tmp, "x"))), ("a file without the block", ("failures", "--repo", top, "--baseline", bare))):
            code, out, err = call(*args)
            same((code, out, bool(re.fullmatch(r"test-environment: not run \([^\n]+\)\n", err))), (2, "", True), "it says in one line why it did not run: " + what)
        at = place_of(top)[1]
        os.replace(at, at + ".away")
        os.symlink(at + ".away", at)
        same((call("keep", "--repo", top, "--lock", "api/composer.lock")[0], packages(top)["ask"] != []), (2, True), "a symbolic link in the place of the memory is neither written through nor read")
        os.remove(at)
        put(os.path.dirname(at), {"test-environment.json": "{broken"})
        same(packages(top)["ask"] != [], True, "a damaged memory counts as none")
        linked = os.path.join(tmp, "linked")
        subprocess.run(["git", "-C", top, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "c"], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["git", "-C", top, "worktree", "add", "-q", linked], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        same(place_of(linked)[1], at, "a second work tree of the clone has the same memory")
    for line in failed:
        print("  " + line)
    print("test-environment selftest: %s (%d checks)" % ("FAIL" if failed else "PASS", len(ran)))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
