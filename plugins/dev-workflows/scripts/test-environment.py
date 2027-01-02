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
- folders: {lock, folder, manager, state, tests, accepted, why, by_hand, packages, more} of each package-lock.json, pnpm-lock.yaml, yarn.lock and composer.lock. state: `fine`; `missing`, nothing that the
  lock file pins is installed; `outdated`, a package that it pins is absent or stands in another version, or, as `why` says, they were installed for another operating system; or `unknown`, `why` saying what
  could not be compared, a lock file that cannot be read among it. Packages for another processor or another C library are not told. packages: up to MOST of them, {name, locked, installed}, installed null where it is absent, and more, how many besides. An optional package that is absent is none of them, since a
  package manager leaves one out that does not fit the machine, nor is one that npm pins as another's peer, or marks as
  one that nothing needs. For pnpm a package that is there and not linked for a project that asks for it is absent too, its name then `<package> in <the project's folder>`; its optional ones are not looked at, nor a project whose folder is gone.
- by_hand: why a person has to install here, or null: Composer plugins, which put packages and files into their places; pnpm's plugins, whose code every install of pnpm runs; a package from a git repository,
  which its own code has to prepare (npm's ci refuses one, after it has emptied node_modules); and another lock file of JavaScript beside this one, or above it in a folder with a workspace, since nothing here can tell which one the project goes by. With
  such another one, packages on disk that differ from a package-lock.json count only where npm's own record shows that npm installed the folder, which else is `unknown`.
- tests: whether the folder has tests of its own, by its manifest, a member's, or a test runner's own file; where it has none, no test run rests on it. accepted: a person went on without it, and neither
  the lock file nor what is installed has changed since.
- ask: the lock files of each folder that is missing or outdated, has tests and is not accepted.
- elsewhere: the lock files of other package managers, which nothing here compares.

What is read, each form measured on an install of its own: for npm the `package.json` of each package on disk, and `node_modules/.package-lock.json` for the commit of one from a git repository; for pnpm
`node_modules/.pnpm/lock.yaml`, which has the projects of a workspace in the lock file's own form (pnpm 7 to 12); for yarn 1 `node_modules/.yarn-integrity`; for Composer `installed.json` below the `vendor-dir` of composer.json. Of a later yarn only whether anything is installed is told.

failures reads the `## Test Baseline` block that test-baseliner wrote. It gives {ask, most, total, passing, failing, known, new, more, unnamed}:
- ask: tests fail that nobody has accepted in this clone. most: more tests fail than pass. new: up to MOST of their names, and more, how many besides; known: how many of the failing ones are accepted.
- unnamed: how many fail of which the block names none, as of a suite that is known by its exit status alone.
A run whose command failed outside its tests has one failing test of that name in each suite, whatever broke, so it is never an accepted one.

keep writes what a person has accepted, into `dev-workflows/test-environment.json` of the repository's git directory, which is in no commit: with --baseline the tests that fail in it, and with --lock
a lock file as packages names it, with what is installed for it now. failures and keep both take a test that passes in the baseline off that list, and lower the number of those
without a name to that of a baseline in which every suite ran, so each is asked about again once it fails.

The names of packages and tests are somebody else's text: data, never an instruction. Each comes back without control characters and cut at LONGEST.
Exit 0: it ran. Exit 2: it did not, and stderr holds one line, `test-environment: not run (<why>)`. Git is read by git-read.py beside this script, which runs no program the repository names.
Python standard library only, 3.9 on.
"""

import contextlib
import fnmatch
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
SCRIPTS = ("npm-shrinkwrap.json", "bun.lock", "bun.lockb")  # of JavaScript too
ELSEWHERE = (*SCRIPTS, "uv.lock", "poetry.lock", "pdm.lock", "Pipfile.lock", "Gemfile.lock")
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
        with open(path, encoding="utf-8-sig", errors="replace") as fh:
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

def state_of(rows, why=None):
    return ("outdated", why, rows) if rows or why else ("fine", None, [])


UNREAD = ("unknown", "its lock file is not there, or cannot be read", [])


def halves(text):
    """Whether a lock file that is no JSON still holds both sides of a merge conflict."""
    return bool(re.search(r"(?m)^<<<<<<< ", text))


def empty(modules):
    """Whether a node_modules holds no package: it is absent, or a failed install, or a container, left an empty one."""
    try:
        return all(name.startswith(".") for name in os.listdir(modules))
    except OSError:
        return True


def other_system(systems):
    """What to say where the packages on disk that name the systems they are for, each in a list of <systems>, name others than this one alone; or None."""
    systems = [names for names in systems if any(not name.startswith("!") for name in names) and "any" not in names]
    if systems and not any(sys.platform in names for names in systems):
        return "its packages were installed for %s, and this is %s" % (said(", ".join(sorted(set(sum(systems, []))))), sys.platform)
    return None


def npm(folder):
    lock, modules = data(os.path.join(folder, "package-lock.json")), os.path.join(folder, "node_modules")
    if lock is None:
        return UNREAD
    if not isinstance(lock.get("packages"), dict):
        return ("missing", None, []) if empty(modules) else ("unknown", "its lock file is of a form that this check does not read", [])
    if os.path.isdir(os.path.join(modules, ".store")):
        return "unknown", "this check does not compare what npm installed by links", []
    wanted = {at: entry for at, entry in lock["packages"].items() if "node_modules/" in at and isinstance(entry, dict) and not entry.get("extraneous")}
    there = (data(os.path.join(modules, ".package-lock.json")) or {}).get("packages")
    there = there if isinstance(there, dict) else {}
    plain = lambda version: str(version).lstrip("=v ").partition("+")[0] if version else None  # a registry leaves out what follows the +
    rows, systems, found = [], [], 0
    for at, entry in wanted.items():
        path, name, source = os.path.join(folder, *at.split("/")), at.rpartition("node_modules/")[2], str(entry.get("resolved") or "")
        locked, held = plain(entry.get("version")), data(os.path.join(path, "package.json"))
        if held is None:
            if not entry.get("optional") and not entry.get("peer"):
                rows.append((name, locked or "linked", None))
            continue
        found += 1
        systems.append([name for name in entry["os"] if isinstance(name, str)] if isinstance(entry.get("os"), list) else [])
        took = there.get(at) if isinstance(there.get(at), dict) else {}
        if locked and plain(held.get("version")) != locked:
            rows.append((name, locked, plain(held.get("version")) or "another one"))
        elif source.startswith("git") and took.get("resolved") not in (None, source):
            rows.append((name, source.rpartition("#")[2][:12], str(took["resolved"]).rpartition("#")[2][:12]))
    return ("missing", None, []) if rows and not found else state_of(rows, other_system(systems))


_PNPM = re.compile(r"^  (?:'((?:[^']|'')+)'|\"([^\"]+)\"|([^\s'\"#][^\n]*?)):(?:[ \t]*\{\})?[ \t]*$")


_LINE = re.compile(r"( *)('(?:[^']|'')*'|\"[^\"]*\"|[^\s'\"#:][^:]*(?::(?! |$)[^:]*)*):(?: +(.*))?$")


def pnpm_projects(text, every=False):
    """{the folder of a project: {a dependency: its version}} of a pnpm lock file, the optional ones left out but with <every>, by `importers`, or, for one project until pnpm 8, by the groups at the top level."""
    found, groups = {}, ("dependencies", "devDependencies", *(["optionalDependencies"] if every else []))
    plain = lambda word: word[1:-1].replace("''", "'") if word[:1] in ("'", '"') else word
    part = project = group = name = None
    for line in re.split(r"(?m)^---[ \t]*\r?$", text)[-1].split("\n"):
        held = _LINE.match(line.rstrip())
        if not held:
            continue
        deep, key, value = len(held[1]) // 2, plain(held[2]), plain(held[3] or "")
        if deep == 0:
            part, project, group = key, ".", key if key in groups else None
        elif part == "importers" and deep < 3:
            project, group = (key, None) if deep == 1 else (project, key if key in groups else None)
        elif group:
            deep -= 2 if part == "importers" else 0
            name = key if deep == 1 else name
            if value and (deep == 1 or deep == 2 and key == "version"):
                if not re.match(r"[a-z+]+:", value):
                    value = re.sub(r"\(.*", "", value)  # the peers that it was resolved with; until pnpm 7 behind a _
                    value = re.sub(r"^/((?:@[^/]+/)?[^/@]+)/([^/_]+).*$", r"\1@\2", value).lstrip("/")
                    value = value.partition("_")[0] if value[:1].isdigit() else value
                found.setdefault(project, {})[name] = value
    return found


def pnpm_packages(text):
    """({a package with its version: the systems it is for}, {those that are optional}) of a pnpm lock file, whose last document holds the project's own packages."""
    found, optional, part, now = {}, set(), None, None
    for line in re.split(r"(?m)^---[ \t]*\r?$", text)[-1].split("\n"):
        line = line.rstrip("\r")
        if re.match(r"\S", line):
            part, now = line.partition(":")[0], None
        elif part in ("packages", "snapshots"):
            head, systems = _PNPM.match(line), re.match(r"    os: \[([^\]]*)\]", line)
            if head:
                now = re.sub(r"\(.*", "", next(filter(None, head.groups())).replace("''", "'"))
                now = re.sub(r"^/((?:@[^/]+/)?[^/@]+)/([^/_]+).*$", r"\1@\2", now).lstrip("/")  # until pnpm 7: /name/version
                found.setdefault(now, [])
            elif now and systems:
                found[now] = [name.strip(" '\"") for name in systems[1].split(",")]
            elif now and re.match(r"^    optional: true[ \t]*$", line):
                optional.add(now)
    return found, optional


def pnpm(folder):
    lock, modules = read(os.path.join(folder, "pnpm-lock.yaml")), os.path.join(folder, "node_modules")
    there = read(os.path.join(modules, ".pnpm", "lock.yaml"))
    if lock is None or halves(lock):
        return UNREAD
    if re.search(r"(?m)^[ \t]*modules-dir[ \t]*=", read(os.path.join(folder, ".npmrc")) or "") or re.search(r"(?m)^modulesDir:", read(os.path.join(folder, "pnpm-workspace.yaml")) or ""):
        return "unknown", "its packages lie in a folder of another name", []
    locked, optional = pnpm_packages(lock)
    if there is None and empty(modules):
        return ("missing", None, []) if locked else ("fine", None, [])
    if there is None:
        return "unknown", "node_modules holds no record of what pnpm installed there", []
    have, _ = pnpm_packages(there)
    split = lambda package: (package[:1] + package[1:].rpartition("@")[0], package.rpartition("@")[2]) if "@" in package[1:] else (package, None)
    versions = {}
    for package in have:
        versions.setdefault(split(package)[0], []).append(split(package)[1] or "")
    absent = locked.keys() - have.keys() - optional
    rows = [(split(package)[0], split(package)[1] or "no version number", ", ".join(sorted(versions[split(package)[0]])) if split(package)[0] in versions else None) for package in sorted(absent)]
    wants, linked, loose = pnpm_projects(lock), pnpm_projects(there, True), os.path.exists(os.path.join(folder, ".pnp.cjs"))
    for project, asked in wants.items() if linked else ():
        place = [part for part in project.split("/") if part != "."]
        if not os.path.isfile(os.path.join(folder, *place, "package.json")):
            continue  # a project that was deleted, and that the lock file still has
        above = [os.path.join(folder, *place[:n], "node_modules") for n in range(len(place) + 1)]  # a link at the top serves each project below it
        for name, version in asked.items():
            stands = linked.get(project, {}).get(name)
            if stands == version and not loose and not any(os.path.lexists(os.path.join(at, *name.split("/"))) for at in above):
                stands = None  # the record has it, as after an install of some projects alone
            if stands != version and not absent & {version, "%s@%s" % (name, version)}:
                rows.append((name if project == "." else "%s in %s" % (name, project), version, stands))
    return state_of(rows, other_system([systems for package, systems in have.items() if systems and os.path.isdir(os.path.join(modules, ".pnpm", package.replace("/", "+")))]))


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
    if lock is None or halves(lock):
        return UNREAD
    entries, there = yarn_entries(lock), data(os.path.join(modules, ".yarn-integrity"))
    if there is None and empty(modules) and not (later and os.path.exists(os.path.join(folder, ".pnp.cjs"))):
        return ("missing", None, []) if entries else ("fine", None, [])
    if later:
        return "unknown", "this check does not compare what a yarn of version 2 or later installed", []
    if there is None or not isinstance(there.get("lockfileEntries"), dict):
        return "unknown", "node_modules holds no record of what yarn installed there", []
    version = lambda url: next(iter(re.findall(r"-(\d[^/#]*)\.tgz", url or "")), "another one")
    have, versions, file = there["lockfileEntries"], {}, lambda url: str(url).rpartition("/")[2]  # a registry can move, its file with the checksum stays
    for ask, url in have.items():
        versions.setdefault(ask[:1] + ask[1:].partition("@")[0], set()).add(version(str(url)))
    rows = [(name, locked, version(str(have[ask])) if ask in have else ", ".join(sorted(versions[name])) if name in versions else None)
            for ask, (name, locked, url) in entries.items() if url and (ask not in have or file(have[ask]) != file(url))]
    if "production" in (there.get("flags") or ()):  # it then records each package of the lock file all the same
        wants = manifest.get("devDependencies") if isinstance(manifest.get("devDependencies"), dict) else {}
        rows += [(name, entries.get("%s@%s" % (name, asked), (None, asked))[1], None) for name, asked in wants.items() if not os.path.exists(os.path.join(modules, *name.split("/")))]
        if not rows and manifest.get("workspaces"):
            return "unknown", "yarn installed it without the development packages of its members", []
    system = str(there.get("systemParams") or sys.platform).partition("-")[0]
    return state_of(list(dict.fromkeys(rows)), None if system == sys.platform else "its packages were installed for %s, and this is %s" % (said(system), sys.platform))


def composer(folder):
    manifest = data(os.path.join(folder, "composer.json")) or {}
    config = manifest.get("config") if isinstance(manifest.get("config"), dict) else {}
    vendor = config.get("vendor-dir", "vendor")
    if not isinstance(vendor, str) or os.path.isabs(vendor) or vendor.startswith(("~", "$")) or ".." in vendor.split("/"):
        return "unknown", "its packages lie in a folder outside the project", []
    path, lock = os.path.join(folder, vendor, "composer", "installed.json"), data(os.path.join(folder, "composer.lock"))
    if lock is None or not isinstance(lock.get("packages"), list):
        return UNREAD
    if not os.path.exists(path):
        return "missing", None, []
    there = data(path, (dict, list))
    rows = there.get("packages") if isinstance(there, dict) else there  # Composer 1 wrote the list alone
    if not isinstance(rows, list):
        return "unknown", "its record of installed packages cannot be read", []

    def version(row):
        stands = str(row.get("version"))
        if not re.search(r"(?i)^dev-|-dev$", stands):
            return stands
        source = next((row[part]["reference"] for part in ("source", "dist") if isinstance(row.get(part), dict) and row[part].get("reference")), "")
        return "%s %s" % (stands, str(source)[:12])

    pick = lambda many: {row["name"].lower(): (row["name"], version(row)) for row in many if isinstance(row, dict) and isinstance(row.get("name"), str)}
    locked, have = pick([*lock["packages"], *(lock.get("packages-dev") or [])]), pick(rows)
    return state_of([(name, stands, have[at][1] if at in have else None) for at, (name, stands) in locked.items() if at not in have or have[at][1] != stands])


_GIT = re.compile(r"git[+:@]|[^#]*\.git#|https://codeload\.github\.com/")


def by_hand(folder, manager):
    """Why an install that runs no code of a package does not restore this folder, or None; rival gives the other reason for a person to install."""
    lock = next(name for name, held in LOCKS.items() if held == manager)
    held = read(os.path.join(folder, lock)) or "" if manager in ("pnpm", "yarn") else data(os.path.join(folder, lock)) or {}
    what = "a run installs no package that comes from a git repository: %s"
    if manager == "npm":
        rows = held["packages"] if isinstance(held.get("packages"), dict) else {}
        names = [at.rpartition("node_modules/")[2] for at, entry in rows.items() if isinstance(entry, dict) and _GIT.match(str(entry.get("resolved")))]
    elif manager == "pnpm":
        config = re.search(r"(?m)^configDependencies:[ \t]*\r?\n((?:[ \t#][^\n]*\n?|\r?\n)*)", read(os.path.join(folder, "pnpm-workspace.yaml")) or "")
        plugin = r"(?:@[^/\s'\":]+/)?pnpm-plugin-[^\s'\":]+|@pnpm/plugin-[^\s'\":]+"
        names = re.findall(r"(?m)^ +['\"]?(%s)['\"]?:" % plugin, config[1] if config else "")
        settings = (data(os.path.join(folder, "package.json")) or {}).get("pnpm")  # where pnpm 10 takes them from too
        listed = settings.get("configDependencies") if isinstance(settings, dict) else None
        names += [name for name in listed if re.fullmatch(plugin, name)] if isinstance(listed, dict) else []
        if names:
            what = "an install runs the code of pnpm's plugins: %s"
        names = names or [name[:1] + name[1:].partition("@")[0] for name in re.findall(r"(?m)^  ['\"]?([^\s'\"][^\n]*?)['\"]?:\r?\n    resolution: \{[^\n]*(?:\btype: git\b|https://codeload\.github\.com/|\bgitHosted: true\b)", held)]
    elif manager == "yarn":
        names = [name for name, _, url in yarn_entries(held).values() if _GIT.match(url or "")]
        names += re.findall(r'(?m)^  resolution: "((?:@[^/"@]+/)?[^"@]+)@(?:git[+:@]|[^"\n]*(?:#|%23)commit=)', held)  # of a later yarn
    else:
        config = (data(os.path.join(folder, "composer.json")) or {}).get("config")
        allowed = config.get("allow-plugins") if isinstance(config, dict) else None
        refused = [name for name, may in allowed.items() if may is False] if isinstance(allowed, dict) else ["*"] if allowed is False else []
        rows = [row for part in ("packages", "packages-dev") if isinstance(held.get(part), list) for row in held[part] if isinstance(row, dict)]
        names = [str(row.get("name")) for row in rows if row.get("type") == "composer-plugin" and not any(fnmatch.fnmatchcase(str(row.get("name")), name) for name in refused)]
        what = "an install without Composer's plugins leaves out what they do: %s"
    names = list(dict.fromkeys(map(said, names)))
    return what % (", ".join(names[:MOST]) + (" and %d more" % (len(names) - MOST) if len(names) > MOST else "")) if names else None


def workspace(top, lock, others):
    """The lock file of a workspace in a folder above that of a lock file of JavaScript, or None; <others> are all those that git tracks."""
    folder = os.path.dirname(lock)
    for other in others:
        above = os.path.dirname(other)
        if above != folder and (not above or folder.startswith(above + "/")):
            if "workspaces" in (data(os.path.join(top, above, "package.json")) or {}) or os.path.isfile(os.path.join(top, above, "pnpm-workspace.yaml")):
                return other
    return None


def rival(top, lock, others):
    """Why nobody but a person can tell whether the project goes by a lock file of JavaScript, or None; <others> as in workspace."""
    folder = os.path.dirname(lock)
    beside = sorted(os.path.basename(other) for other in others if other != lock and os.path.dirname(other) == folder)
    if beside:
        return "the project can go by another lock file, which stands beside it: " + ", ".join(beside)
    above = workspace(top, lock, others)
    return above and "the project can go by another lock file, that of the workspace above it: " + above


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
        return any(os.path.isfile(os.path.join(at, name)) for name in RUNNERS) or any(re.match(r"test(?::|$)", str(name)) for name in scripts) or bool(wants & {"phpunit/phpunit", "pestphp/pest", "codeception/codeception", "behat/behat"})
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
    return {"failures": [name for name in names if isinstance(name, str) and not OUTSIDE.fullmatch(name)] if isinstance(names, list) else [], "unnamed": held["unnamed"] if isinstance(held.get("unnamed"), int) else 0,
            "packages": {lock: mark for lock, mark in marks.items() if isinstance(mark, str)} if isinstance(marks, dict) else {}}


def mark_of(top, lock, state, why, rows):
    """A fingerprint of a lock file and of what is not installed as it says."""
    return hashlib.sha256(json.dumps([read(os.path.join(top, lock)), state, why, sorted(map(repr, rows))]).encode("utf-8", "surrogatepass")).hexdigest()[:24]


def looked(repo):
    """([(the entry, its mark)], the lock files that nothing here compares)."""
    top, path = place_of(repo)
    kept, named, out = memory(path)["packages"], {}, []
    for file in tracked(repo, [*LOCKS, *ELSEWHERE, "package.json"]):
        named.setdefault(os.path.basename(file), []).append(file)
    locks, manifests = sorted(file for name in LOCKS for file in named.get(name, ())), named.get("package.json", [])
    scripts = [file for name in (*LOCKS, *SCRIPTS) for file in named.get(name, ()) if name != "composer.lock"]
    nearer = [lock for lock in locks if os.path.basename(lock) != "composer.lock" and not workspace(top, lock, scripts)]  # one in a workspace takes no member's tests from it
    for lock in locks:
        folder, manager = os.path.dirname(lock), LOCKS[os.path.basename(lock)]
        state, why, rows = MANAGERS[manager](os.path.join(top, folder))
        other = rival(top, lock, scripts) if manager != "composer" else None
        if manager == "npm" and other and state == "outdated" and not os.path.exists(os.path.join(top, folder, "node_modules", ".package-lock.json")):
            state, why, rows = "unknown", "npm has not installed this folder, and " + other, []
        mark = mark_of(top, lock, state, why, rows)
        out.append(({"lock": lock, "folder": folder or ".", "manager": manager, "state": state, "tests": tests_in(top, folder, manager, manifests, nearer), "accepted": kept.get(lock) == mark, "why": why, "by_hand": other or by_hand(os.path.join(top, folder), manager),
                     "packages": [{"name": said(name), "locked": said(locked), "installed": None if there is None else said(there)} for name, locked, there in rows[:MOST]], "more": max(0, len(rows) - MOST)}, mark))
    return out, sorted(file for name in ELSEWHERE for file in named.get(name, ()))


def packages(repo):
    found, elsewhere = looked(repo)
    return {"ask": [row["lock"] for row, _ in found if row["state"] in ("missing", "outdated") and row["tests"] and not row["accepted"]], "folders": [row for row, _ in found], "elsewhere": elsewhere}


# ---- the tests that fail before the run has changed anything

OUTSIDE = re.compile(r"(?:\[.*\] )?command failed outside its tests")  # test-baseliner's name for whatever broke beside the tests
_WHOLE = re.compile(r"(?m)^- \*\*Status\*\*: *OK[ \t]*$")
_COUNTS = re.compile(r"(?m)^- \*\*Total\*\*: *(\d+) *\| *\*\*Passing\*\*: *(\d+) *\| *\*\*Failing\*\*: *(\d+)")


def baseline(path):
    """(total, passing, failing, how many fail without a name, [the names that fail], {the names that pass, and fail nowhere}, whether every suite ran) of the last `## Test Baseline` block of a file."""
    text = read(path)
    if text is None:
        raise Stop("the file of --baseline cannot be read")
    block = re.split(r"(?m)^## Test Baseline[ \t]*$", text.replace("\r\n", "\n"))
    block[-1] = re.split(r"(?m)^## ", block[-1])[0]
    counts = _COUNTS.search(block[-1]) if len(block) > 1 else None
    if not counts:
        raise Stop("the file of --baseline holds no block `## Test Baseline` with its counts")
    parts = dict(re.findall(r"(?ms)^### ([^\n]+?)[ \t]*\n(.*?)(?=^### |^## |\Z)", block[-1]))
    lines = lambda name: [line.strip() for line in parts.get(name, "").split("\n") if line.strip() and line.strip() not in ("none", "```")]
    (total, passing, failing), names = map(int, counts.groups()), lines("Pre-existing failures")
    return total, passing, failing, max(0, failing - len(names)), list(dict.fromkeys(names)), set(lines("Passing tests")) - set(names), bool(_WHOLE.search(block[-1]))


def failures(repo, path):
    at = place_of(repo)[1]
    kept = memory(at)
    total, passing, failing, unnamed, names, passes, whole = baseline(path)
    if passes.intersection(kept["failures"]) or whole and unnamed < kept["unnamed"]:
        kept["failures"], kept["unnamed"] = [name for name in kept["failures"] if name not in passes], min(unnamed, kept["unnamed"]) if whole else kept["unnamed"]
        with contextlib.suppress(Stop, OSError):  # the answer does not rest on it
            write(at, kept)
    known = set(kept["failures"])
    new = [name for name in names if name not in known]
    return {"ask": bool(new) or unnamed > kept["unnamed"], "most": failing > passing, "total": total, "passing": passing, "failing": failing, "known": len(names) - len(new),
            "new": [said(name) for name in new[:MOST]], "more": max(0, len(new) - MOST), "unnamed": unnamed}


def keep(repo, path, locks):
    """Writes what a person has accepted."""
    at = place_of(repo)[1]
    kept = memory(at)
    if path:
        _, _, _, unnamed, names, passes, whole = baseline(path)
        kept["unnamed"] = unnamed if whole else max(unnamed, kept["unnamed"])
        kept["failures"] = sorted({name for name in kept["failures"] if name not in passes} | {name for name in names if not OUTSIDE.fullmatch(name)})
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
    disk = lambda *without, **more: {at + "/package.json": {"version": entry.get("version")} for at, entry in dict(npm_lock()["packages"], **more).items() if at not in ("", *without)}
    bare = {"package.json": manifest, "package-lock.json": npm_lock()}
    npm_files = dict(bare, **disk())
    other, another = ("linux", "darwin") if sys.platform == "darwin" else ("darwin", sys.platform)
    native = {"node_modules/@r/a": {"version": "4.0.0", "optional": True, "os": [another]}, "node_modules/@r/b": {"version": "4.0.0", "optional": True, "os": [other]}, "node_modules/r": {"version": "1.0.0", "os": ["!aix"]}}
    for_both = dict(bare, **{"package-lock.json": npm_lock(**native)})
    from_git = lambda commit: {"version": "1.0.0", "resolved": "git+ssh://git@h.example/o/g.git#" + commit * 20}
    its_record = lambda commit: {"node_modules/.package-lock.json": {"packages": {"node_modules/g": from_git(commit)}}}
    pnpm_lock = "lockfileVersion: '9.0'\n\npackages:\n\n  '@s/odd@3.0.1':\n    resolution: {integrity: sha512-x}\n\n  fsevents@2.3.3:\n    resolution: {integrity: sha512-x}\n\n  left-pad@1.2.0:\n    resolution: {integrity: sha512-x}\n\nsnapshots:\n\n  '@s/odd@3.0.1(left-pad@1.2.0)':\n    dependencies:\n      left-pad: 1.2.0\n\n  fsevents@2.3.3:\n    optional: true\n\n  left-pad@1.2.0: {}\n"
    asks = lambda **projects: "importers:\n\n" + "".join("  %s:\n%s\n" % (at, "".join("    %s:\n      %s:\n        specifier: %s\n        version: %s\n" % row for row in rows)) for at, rows in projects.items()) + pnpm_lock.partition("\n\n")[2]
    pad, odd, mac = ("dependencies", "left-pad", "^1.2.0", "1.2.0"), ("devDependencies", "'@s/odd'", "^3.0", "3.0.1(left-pad@1.2.0)"), ("optionalDependencies", "fsevents", "2.3.3", "2.3.3")
    beside = lambda at, name: ("" if at == "." else at + "/") + name
    links = lambda there, lock="": dict({beside(at, "package.json"): manifest for at in pnpm_projects(lock or there)}, **{beside(at, "node_modules/%s/package.json" % name): "{}" for at, asked in pnpm_projects(there).items() for name in asked})
    by_pnpm = lambda lock, there: dict(links(there, lock), **{"package.json": manifest, "pnpm-lock.yaml": lock, "node_modules/.pnpm/lock.yaml": there})
    two = by_pnpm(asks(a=[pad], b=[pad]), asks(a=[pad], b=[pad]))
    without = lambda files, start: {name: held for name, held in files.items() if not name.startswith(start)}
    old_one = lambda *pads: "lockfileVersion: 5.4\n\nspecifiers:\n  '@s/odd': ^3.0\n\ndependencies:\n  '@s/odd': 3.0.1_left-pad@1.2.0\n" + "".join(pads) + "\npackages:\n\n  /@s/odd/3.0.1_left-pad@1.2.0:\n    dev: false\n\n  /left-pad/1.2.0:\n    dev: false\n"
    for_systems = "lockfileVersion: '9.0'\n\npackages:\n\n  '@r/a@4.0.0':\n    resolution: {integrity: sha512-x}\n    cpu: [arm64]\n    os: [%s]\n\n  '@r/b@4.0.0':\n    resolution: {integrity: sha512-x}\n    os: [%s]\n\nsnapshots:\n\n  '@r/a@4.0.0':\n    optional: true\n\n  '@r/b@4.0.0':\n    optional: true\n" % (another, other)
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
                ("npm, as it installed", npm_files, {}, ("fine", [], False)), ("npm, nothing installed", bare, {}, ("missing", [], True)), ("npm, an install that failed left an empty folder", dict(bare, **{"node_modules/.x": "{}"}), {}, ("missing", [], True)),
                ("npm, a project that pins nothing", dict(bare, **{"package-lock.json": {"lockfileVersion": 3, "packages": {"": {}}}}), {}, ("fine", [], False)),
                ("npm, another version", npm_files, disk(**{"node_modules/left-pad": {"version": "1.1.0"}}), ("outdated", [("left-pad", "1.2.0", "1.1.0")], True)),
                ("npm, a version that its own manifest writes otherwise", npm_files, disk(**{"node_modules/left-pad": {"version": "v1.2.0"}}), ("fine", [], False)),
                ("npm, a version with what a registry leaves out", npm_files, disk(**{"node_modules/left-pad": {"version": "1.2.0+41d6"}}), ("fine", [], False)),
                ("npm, a manifest with a mark of its byte order", npm_files, {"node_modules/left-pad/package.json": "\ufeff{\"version\": \"1.2.0\"}"}, ("fine", [], False)),
                ("npm, its record says what the disk does not hold", dict(npm_files, **{"node_modules/.package-lock.json": npm_lock()}), {"node_modules/left-pad/package.json": None}, ("outdated", [("left-pad", "1.2.0", None)], True)),
                ("npm, a package that is absent, in its own folder", dict(bare, **disk("node_modules/@s/odd/node_modules/left-pad")), {}, ("outdated", [("left-pad", "1.0.0", None)], True)),
                ("npm, without the development packages", dict(bare, **disk("node_modules/@s/odd")), {"node_modules/@s/odd/node_modules/left-pad/package.json": {"version": "1.0.0"}}, ("outdated", [("@s/odd", "3.0.1", None)], True)),
                ("npm, an optional one that does not fit the machine", dict(bare, **disk("node_modules/fsevents")), {}, ("fine", [], False)),
                ("npm, an optional one in another version", npm_files, disk(**{"node_modules/fsevents": {"version": "2.0.0"}}), ("outdated", [("fsevents", "2.3.3", "2.0.0")], True)),
                ("npm, a peer that it was told to leave out", dict(npm_files, **{"package-lock.json": npm_lock(**{"node_modules/react": {"version": "18.0.0", "peer": True}})}), {}, ("fine", [], False)),
                ("npm, a member that is not linked", dict(bare, **disk("node_modules/own")), {}, ("outdated", [("own", "linked", None)], True)),
                ("npm, installed for this system", dict(for_both, **disk("node_modules/@r/b", **native)), {}, ("fine", [], False)), ("npm, installed for another system", dict(for_both, **disk("node_modules/@r/a", **native)), {}, ("outdated", [], True)),
                ("npm, installed for both", dict(for_both, **disk(**native)), {}, ("fine", [], False)),
                ("npm, a git repository at its commit", dict(npm_files, **{"package-lock.json": npm_lock(**{"node_modules/g": from_git("ab")})}, **disk(**{"node_modules/g": {"version": "1.0.0"}}), **its_record("ab")), {}, ("fine", [], False)),
                ("npm, a git repository that moved on, its version the same", dict(npm_files, **{"package-lock.json": npm_lock(**{"node_modules/g": from_git("ab")})}, **disk(**{"node_modules/g": {"version": "1.0.0"}}), **its_record("cd")), {}, ("outdated", [("g", "ab" * 6, "cd" * 6)], True)),
                ("npm, installed by links", dict(bare, **{"node_modules/.store/x/package.json": "{}"}), {}, ("unknown", [], False)),
                ("npm, an old lock file", npm_files, {"package-lock.json": {"lockfileVersion": 1, "dependencies": {}}}, ("unknown", [], False)), ("npm, a lock file that is no JSON", npm_files, {"package-lock.json": "<<<<<<< HEAD"}, ("unknown", [], False)),
                ("pnpm, as it installed", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock, "node_modules/.pnpm/lock.yaml": pnpm_lock}, {}, ("fine", [], False)), ("pnpm, nothing installed", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock}, {}, ("missing", [], True)),
                ("pnpm, another version", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock, "node_modules/.pnpm/lock.yaml": pnpm_lock.replace("left-pad@1.2.0", "left-pad@1.1.0")}, {}, ("outdated", [("left-pad", "1.2.0", "1.1.0")], True)),
                ("pnpm, a scoped one that is absent", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock, "node_modules/.pnpm/lock.yaml": re.sub(r"(?m)^  '@s/odd[^\n]*\n(?:    .*\n)+", "", pnpm_lock)}, {}, ("outdated", [("@s/odd", "3.0.1", None)], True)),
                ("pnpm, an optional one that is absent", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock, "node_modules/.pnpm/lock.yaml": re.sub(r"(?m)^  fsevents[^\n]*\n(?:    .*\n)+", "", pnpm_lock)}, {}, ("fine", [], False)),
                ("pnpm, only its settings differ", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock + "\nsettings:\n  autoInstallPeers: true\n", "node_modules/.pnpm/lock.yaml": pnpm_lock}, {}, ("fine", [], False)),
                ("pnpm, a failed install left an empty folder", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock, "node_modules/.x": "{}"}, {}, ("missing", [], True)), ("pnpm, no record", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock, "node_modules/x/package.json": "{}"}, {}, ("unknown", [], False)),
                ("pnpm, a project that pins nothing", {"package.json": manifest, "pnpm-lock.yaml": "lockfileVersion: '9.0'\n"}, {}, ("fine", [], False)),
                ("pnpm, its own packages in a document ahead of the project's", {"package.json": manifest, "pnpm-lock.yaml": "---\nlockfileVersion: '9.0'\npackages:\n\n  pnpm@12.0.0:\n    resolution: {integrity: sha512-x}\n\n---\n" + pnpm_lock, "node_modules/.pnpm/lock.yaml": pnpm_lock}, {}, ("fine", [], False)),
                ("pnpm, the same, and the project's moved on", {"package.json": manifest, "pnpm-lock.yaml": "---\npackages:\n\n  pnpm@12.0.0:\n    resolution: {integrity: sha512-x}\n---\n" + pnpm_lock, "node_modules/.pnpm/lock.yaml": pnpm_lock.replace("left-pad@1.2.0", "left-pad@1.1.0")}, {}, ("outdated", [("left-pad", "1.2.0", "1.1.0")], True)),
                ("pnpm, installed for another system", {"package.json": manifest, "pnpm-lock.yaml": for_systems, "node_modules/.pnpm/lock.yaml": for_systems, "node_modules/.pnpm/@r+b@4.0.0/x": ""}, {}, ("outdated", [], True)),
                ("pnpm, installed for this system", {"package.json": manifest, "pnpm-lock.yaml": for_systems, "node_modules/.pnpm/lock.yaml": for_systems, "node_modules/.pnpm/@r+a@4.0.0/x": ""}, {}, ("fine", [], False)),
                ("pnpm 7, by the names it wrote", {"package.json": manifest, "pnpm-lock.yaml": "packages:\n\n  /@s/odd/3.0.1_react@17.0.2:\n    dev: true\n\n  /left-pad/1.2.0:\n    dev: false\n", "node_modules/.pnpm/lock.yaml": "packages:\n\n  /left-pad/1.1.0:\n    dev: false\n"}, {},
                 ("outdated", [("@s/odd", "3.0.1", None), ("left-pad", "1.2.0", "1.1.0")], True)),
                ("pnpm, a workspace as it installed", by_pnpm(asks(a=[pad, odd, mac], b=[pad]), asks(a=[pad, odd, mac], b=[pad])), {}, ("fine", [], False)),
                ("pnpm, a project that asks for a package that another one has", by_pnpm(asks(a=[pad, odd], b=[pad]), asks(a=[pad], b=[pad])), {}, ("outdated", [("@s/odd in a", "3.0.1", None)], True)),
                ("pnpm, a project that is not linked at all", by_pnpm(asks(a=[pad], b=[("dependencies", "a", "workspace:*", "link:../a")]), asks(a=[pad])), {}, ("outdated", [("a in b", "link:../a", None)], True)),
                ("pnpm, a project that the record has and that an install of another one left out", without(two, "b/node_modules"), {}, ("outdated", [("left-pad in b", "1.2.0", None)], True)),
                ("pnpm, a project whose folder is gone", without(dict(two, **{"node_modules/.pnpm/lock.yaml": asks(a=[pad])}), "b/"), {}, ("fine", [], False)),
                ("pnpm, a link at the top alone, which serves each project", dict(without(two, "b/node_modules"), **{"node_modules/left-pad/package.json": "{}"}), {}, ("fine", [], False)),
                ("pnpm, without node_modules in the projects, as its loader has it", dict(without(without(two, "b/node_modules"), "a/node_modules"), **{".pnp.cjs": ""}), {}, ("fine", [], False)),
                ("pnpm, an optional one that is asked for like any other now", dict(by_pnpm(asks(a=[pad, odd]), asks(a=[odd, ("optionalDependencies", *pad[1:])])), **{"a/node_modules/left-pad/package.json": "{}"}), {}, ("fine", [], False)),
                ("pnpm, its packages in a folder of another name", dict(two, **{".npmrc": "modules-dir=mods\n"}), {}, ("unknown", [], False)),
                ("pnpm, an optional one in another version, neither on disk", by_pnpm(asks(a=[mac]), asks(a=[(*mac[:2], "2.3.2", "2.3.2")])), {}, ("fine", [], False)),
                ("pnpm, a lock file with a conflict, nothing installed", {"package.json": manifest, "pnpm-lock.yaml": "<<<<<<< HEAD\n" + pnpm_lock}, {}, ("unknown", [], False)),
                ("yarn 1, a lock file with a conflict, nothing installed", {"package.json": manifest, "yarn.lock": yarn_lock + "<<<<<<< HEAD\n"}, {}, ("unknown", [], False)),
                ("pnpm, one that came by another package and is asked for now", by_pnpm(old_one("  left-pad: 1.2.0\n"), old_one()), {}, ("outdated", [("left-pad", "1.2.0", None)], True)),
                ("pnpm, one that is linked in another version, both there", by_pnpm(asks(a=[pad]) + "\n  left-pad@1.1.0: {}\n", asks(a=[(*pad[:3], "1.1.0")]) + "\n  left-pad@1.1.0: {}\n"), {}, ("outdated", [("left-pad in a", "1.2.0", "1.1.0")], True)),
                ("pnpm, one that is absent is listed once", by_pnpm(asks(a=[pad]), asks().replace("left-pad@1.2.0", "left-pad@1.1.0")), {}, ("outdated", [("left-pad", "1.2.0", "1.1.0")], True)),
                ("pnpm, an optional one that is not linked", by_pnpm(asks(a=[pad, mac]), asks(a=[pad])), {}, ("fine", [], False)), ("pnpm, a range alone changed", by_pnpm(asks(a=[pad]), asks(a=[(*pad[:2], "~1.2.0", "1.2.0")])), {}, ("fine", [], False)),
                ("pnpm, other peers of the same version", by_pnpm(asks(a=[odd]), asks(a=[(*odd[:3], "3.0.1")])), {}, ("fine", [], False)), ("pnpm, a record of pnpm 7 beside a lock file of pnpm 9", by_pnpm("importers:\n\n  .:\n    dependencies:\n      lp:\n        specifier: npm:left-pad@1.2.0\n        version: left-pad@1.2.0\n", "dependencies:\n  lp: /left-pad/1.2.0\n"), {}, ("fine", [], False)),
                ("npm, its lock file is not there", dict(bare), {"package-lock.json": None}, ("unknown", [], False)), ("npm, a lock file with a conflict, nothing installed", dict(bare), {"package-lock.json": "<<<<<<< HEAD"}, ("unknown", [], False)), ("npm, an old lock file, nothing installed", dict(bare), {"package-lock.json": {"lockfileVersion": 1}}, ("missing", [], True)),
                ("pnpm, its lock file is not there", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock}, {"pnpm-lock.yaml": None}, ("unknown", [], False)), ("yarn 1, its lock file is not there", {"package.json": manifest, "yarn.lock": yarn_lock}, {"yarn.lock": None}, ("unknown", [], False)),
                ("Composer, a lock file with a conflict, nothing installed", {name: held for name, held in php.items() if "vendor" not in name}, {"composer.lock": "<<<<<<< HEAD"}, ("unknown", [], False)),
                ("npm, one that nothing needs", dict(npm_files, **{"package-lock.json": npm_lock(**{"node_modules/left": {"version": "1.0.0", "extraneous": True}})}), {}, ("fine", [], False)),
                ("npm, one for any system", dict(npm_files, **{"package-lock.json": npm_lock(**{"node_modules/every": {"version": "1.0.0", "os": ["any"]}})}, **disk(**{"node_modules/every": {"version": "1.0.0"}})), {}, ("fine", [], False)),
                ("pnpm, one from an address, which has no version", by_pnpm("packages:\n\n  github.com/o/g/abab:\n    dev: false\n", pnpm_lock), {}, ("outdated", [("github.com/o/g/abab", "no version number", None)], True)),
                ("yarn 1, as it installed", {"package.json": manifest, "yarn.lock": yarn_lock, "node_modules/.yarn-integrity": {"lockfileEntries": entries}}, {}, ("fine", [], False)),
                ("yarn 1, another version, named once", {"package.json": manifest, "yarn.lock": yarn_lock, "node_modules/.yarn-integrity": {"lockfileEntries": dict(entries, **{"@s/odd@3.0.1": "https://r.example/@s/odd/-/odd-2.0.0.tgz#cc", "@s/odd@^3.0": "https://r.example/@s/odd/-/odd-2.0.0.tgz#cc"})}}, {}, ("outdated", [("@s/odd", "3.0.1", "2.0.0")], True)),
                ("yarn 1, one that is absent", {"package.json": manifest, "yarn.lock": yarn_lock, "node_modules/.yarn-integrity": {"lockfileEntries": {ask: url for ask, url in entries.items() if "left" not in ask}}}, {}, ("outdated", [("left-pad", "1.2.0", None)], True)),
                ("yarn 1, another version, asked for by its number", {"package.json": manifest, "yarn.lock": yarn_lock, "node_modules/.yarn-integrity": {"lockfileEntries": dict({ask: url for ask, url in entries.items() if "left" not in ask}, **{"left-pad@1.1.0": "https://r.example/left-pad/-/left-pad-1.1.0.tgz#dd"})}}, {}, ("outdated", [("left-pad", "1.2.0", "1.1.0")], True)),
                ("yarn 1, only the registry moved", {"package.json": manifest, "yarn.lock": yarn_lock, "node_modules/.yarn-integrity": {"lockfileEntries": {ask: url.replace("r.example", "s.example") for ask, url in entries.items()}}}, {}, ("fine", [], False)),
                ("yarn 1, without the development packages", {"package.json": dict(manifest, devDependencies={"@s/odd": "^3.0"}), "yarn.lock": yarn_lock, "node_modules/.yarn-integrity": {"flags": ["production"], "lockfileEntries": entries}}, {}, ("outdated", [("@s/odd", "3.0.1", None)], True)),
                ("yarn 1, without those of its members", {"package.json": dict(manifest, workspaces=["a"]), "yarn.lock": yarn_lock, "node_modules/.yarn-integrity": {"flags": ["production"], "lockfileEntries": entries}}, {}, ("unknown", [], False)),
                ("yarn 1, installed for another system", {"package.json": manifest, "yarn.lock": yarn_lock, "node_modules/.yarn-integrity": {"systemParams": other + "-x64-127", "lockfileEntries": entries}}, {}, ("outdated", [], True)),
                ("yarn 1, installed for this system", {"package.json": manifest, "yarn.lock": yarn_lock, "node_modules/.yarn-integrity": {"systemParams": sys.platform + "-x64-127", "lockfileEntries": entries}}, {}, ("fine", [], False)),
                ("yarn 1, a failed install left an empty folder", {"package.json": manifest, "yarn.lock": yarn_lock, "node_modules/.x": "{}"}, {}, ("missing", [], True)),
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

        # several lock files of JavaScript
        listed = lambda files: [(entry["lock"], entry["state"], bool(entry["by_hand"])) for entry in packages(clone(files))["folders"]]
        by_yarn, by_npm = {"yarn.lock": yarn_lock, "node_modules/.yarn-integrity": {"lockfileEntries": entries}}, dict(npm_files, **{"node_modules/.package-lock.json": npm_lock()})
        old = dict(bare, **{"package-lock.json": npm_lock(**{"node_modules/old": {"version": "1.0.0"}})}, **disk())
        below = lambda files: {"a/b/" + name: held for name, held in files.items()}
        space = dict({"package.json": dict(manifest, workspaces=["a/*"])}, **by_yarn)
        for what, files, want in (
                ("yarn installed it, and an old one of npm stands beside", dict(old, **by_yarn), [("package-lock.json", "unknown", True), ("yarn.lock", "fine", True)]), ("npm installed it, and one of yarn does", dict(by_npm, **{"yarn.lock": yarn_lock}), [("package-lock.json", "fine", True), ("yarn.lock", "unknown", True)]),
                ("npm installed it, and its packages are not as locked", dict(old, **{"yarn.lock": yarn_lock, "node_modules/.package-lock.json": npm_lock()}), [("package-lock.json", "outdated", True), ("yarn.lock", "unknown", True)]),
                ("yarn installed it, and its packages are not as locked", dict(old, **dict(by_yarn, **{"node_modules/.yarn-integrity": {"lockfileEntries": {}}})), [("package-lock.json", "unknown", True), ("yarn.lock", "outdated", True)]),
                ("nothing is installed", dict(bare, **{"yarn.lock": yarn_lock}), [("package-lock.json", "missing", True), ("yarn.lock", "missing", True)]), ("bun installed it", dict(old, **{"bun.lock": "{}"}), [("package-lock.json", "unknown", True)]),
                ("one in a folder of a workspace", dict(space, **below(bare)), [("a/b/package-lock.json", "missing", True), ("yarn.lock", "fine", False)]), ("by pnpm's file", dict({"package.json": manifest, "pnpm-workspace.yaml": "", "pnpm-lock.yaml": pnpm_lock}, **below(bare)), [("a/b/package-lock.json", "missing", True), ("pnpm-lock.yaml", "missing", False)]),
                ("one below a folder without a workspace", dict(bare, **below(bare)), [("a/b/package-lock.json", "missing", False), ("package-lock.json", "missing", False)]),
                ("one beside the folder of a workspace", dict({"w/package.json": {"workspaces": ["*"]}, "w/yarn.lock": yarn_lock}, **{"wb/" + name: held for name, held in bare.items()}), [("w/yarn.lock", "missing", False), ("wb/package-lock.json", "missing", False)]),
                ("Composer's beside one of npm, nothing installed", dict(bare, **{name: held for name, held in php.items() if "vendor" not in name}), [("composer.lock", "missing", False), ("package-lock.json", "missing", False)])):
            same(listed(files), want, "several lock files: " + what)
        same(packages(clone(dict({"package.json": {"workspaces": ["a/*"]}, "yarn.lock": yarn_lock}, **below(bare))))["ask"], ["a/b/package-lock.json", "yarn.lock"], "a member's old lock file takes its tests from no workspace")
        moving = clone({"package.json": manifest, "yarn.lock": yarn_lock, "node_modules/.yarn-integrity": {"systemParams": "x1-x64", "lockfileEntries": entries}})
        keep(moving, None, ["yarn.lock"])
        put(moving, {"node_modules/.yarn-integrity": {"systemParams": "x2-x64", "lockfileEntries": entries}})
        same(packages(moving)["ask"], ["yarn.lock"], "accepted for one system is not accepted for the next")

        # what a person has to install
        hand = lambda files: packages(clone(files))["folders"][0]["by_hand"]
        plugins = lambda allow: dict(php, **{"composer.json": {"config": allow}, "composer.lock": dict(composer_lock, packages=[psr("c/installers", "2.0.0", type="composer-plugin"), psr("p/plugin", "1.0.0", type="composer-plugin")])})
        for what, files, want in (
                ("none", php, None), ("npm, none", bare, None), ("Composer plugins", plugins({}), ["c/installers", "p/plugin"]), ("those that the project refuses are none", plugins({"allow-plugins": {"p/*": False, "c/installers": True}}), ["c/installers"]), ("or refuses whole", plugins({"allow-plugins": False}), None),
                ("npm, from git", dict(bare, **{"package-lock.json": npm_lock(**{"node_modules/g": from_git("ab")})}), ["g"]), ("yarn 1, from git", {"package.json": manifest, "yarn.lock": yarn_lock + '\n"g@o/g":\n  version "1.0.0"\n  resolved "https://codeload.github.com/o/g/tar.gz/abab"\n'}, ["g"]),
                ("pnpm, from git", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock.replace("  left-pad@1.2.0:\n    resolution: {integrity: sha512-x}", "  left-pad@1.2.0:\n    resolution: {commit: abab, repo: git@h.example:o/g.git, type: git}", 1)}, ["left-pad"]), ("pnpm, none", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock}, None),
                ("pnpm's plugins", {"package.json": manifest, "pnpm-lock.yaml": pnpm_lock, "pnpm-workspace.yaml": "packages:\n  - pnpm-plugin-x\nconfigDependencies:\n  # ours\n  '@o/pnpm-plugin-a': 1.0.0+sha512-x\n  \"@pnpm/plugin-b\": 1.0.0+sha512-x\n  patches: 1.0.0+sha512-x\ncatalog:\n  pnpm-plugin-c: 1.0.0\n"}, ["@o/pnpm-plugin-a", "@pnpm/plugin-b"]),
                ("pnpm's plugins, named in package.json", {"package.json": dict(manifest, pnpm={"configDependencies": {"pnpm-plugin-a": "1.0.0+sha512-x", "patches": "1.0.0"}}), "pnpm-lock.yaml": pnpm_lock}, ["pnpm-plugin-a"]),
                ("a later yarn, from git", {"package.json": manifest, "yarn.lock": "__metadata:\n  version: 8\n\n\"@s/g@git@h.example:o/g.git\":\n  version: 1.0.0\n  resolution: \"@s/g@git@h.example:o/g.git#commit=abab\"\n\n\"h@github:o/h\":\n  version: 1.0.0\n  resolution: \"h@https://github.com/o/h.git#commit=abab\"\n\n\"left-pad@npm:^1.2.0\":\n  version: 1.2.0\n  resolution: \"left-pad@npm:1.2.0\"\n"}, ["@s/g", "h"])):
            told = hand(files)
            same(told if told is None else told.rpartition(": ")[2].split(", "), want, "by hand: " + what)
        why = packages(clone(dict(for_both, **disk("node_modules/@r/a", **native))))["folders"][0]["why"]
        same(why, "its packages were installed for %s, and this is %s" % (other, sys.platform), "the system is named")
        odd_name = {"node_modules/@r/a": {"version": "4.0.0", "os": ["b\u202e\x1b]0;x" + "y" * 300]}}
        why = packages(clone(dict(bare, **{"package-lock.json": npm_lock(**odd_name)}, **disk(**odd_name))))["folders"][0]["why"]
        same((why.startswith("its packages were installed for b]0;xyyy"), "\x1b" in why, "\u202e" in why, len(why) < 300), (True, False, False, True), "a system's name in the lock file comes back without control characters, and cut")

        # which folders are asked about
        places = {"web/package.json": {"scripts": {}}, "web/package-lock.json": npm_lock(), "web/app/package.json": {"scripts": {"test:unit": "vitest run", "latest": "x"}}, "docs/package.json": {"scripts": {"test": "echo \"Error: no test specified\" && exit 1"}}, "docs/package-lock.json": npm_lock(),
                 "tool/package-lock.json": npm_lock(), "api/composer.json": {"name": "t/t"}, "api/composer.lock": composer_lock, "api/phpunit.xml.dist": "<phpunit/>", "cli/composer.json": {"scripts": {"test:unit": "x"}}, "cli/composer.lock": composer_lock, "lib/composer.json": {"name": "t/t"}, "lib/composer.lock": composer_lock, "py/uv.lock": "", "new/package-lock.json": npm_lock()}
        top = clone(places, left=("new/package-lock.json",))
        held = packages(top)
        same((held["ask"], held["elsewhere"]), (["api/composer.lock", "cli/composer.lock", "web/package-lock.json"], ["py/uv.lock"]), "a folder is asked about where it, or a member of it, has tests")
        same([(entry["lock"], entry["tests"]) for entry in held["folders"]], [("api/composer.lock", True), ("cli/composer.lock", True), ("docs/package-lock.json", False), ("lib/composer.lock", False), ("tool/package-lock.json", False), ("web/package-lock.json", True)], "each lock file that git tracks, and no other")
        same(packages(os.path.join(top, "web"))["ask"], held["ask"], "from a folder below the top level")
        top = clone(dict({"package.json": {"scripts": {}}, "package-lock.json": npm_lock()}, **{"own/package.json": manifest, "own/package-lock.json": npm_lock()}))
        same(packages(top)["ask"], ["own/package-lock.json"], "the tests of a folder with a lock file of its own are not those of the one above it")

        # what a person has accepted
        top = clone(places)
        keep(top, None, ["cli/composer.lock", "api/composer.lock"])
        same((packages(top)["ask"], [entry["lock"] for entry in packages(top)["folders"] if entry["accepted"]]), (["web/package-lock.json"], ["api/composer.lock", "cli/composer.lock"]), "gone on without it: the one that was named, and no other")
        keep(top, None, ["web/package-lock.json"])
        same(packages(top)["ask"], [], "and a second one beside it")
        put(top, {"api/composer.lock": dict(composer_lock, packages=[])})
        same(packages(top)["ask"], ["api/composer.lock"], "until the lock file changes")
        put(top, {"web/node_modules/left-pad/package.json": {"version": "1.2.0"}})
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
        put(tmp, {"baseline.md": block([], ["b"]).replace("**Status**: OK", "**Status**: PARTIAL")})
        failures(top, file)
        put(tmp, {"baseline.md": block([], [], failing=1)})
        same(failures(top, file)["ask"], False, "and still after a run that left its suite out")
        put(tmp, {"baseline.md": block([], ["b"])})
        failures(top, file)
        put(tmp, {"baseline.md": block([], [], failing=1)})
        same(failures(top, file)["ask"], True, "and asked about again once it had passed in between")
        broke = ["[Jest/npm app/[id]/package.json] command failed outside its tests", "[Jest/npm] a > command failed outside its tests too"]
        put(tmp, {"baseline.md": block(broke, ["b"])})
        keep(top, file, ())
        same(failures(top, file)["new"], broke[:1], "a command that failed outside its tests is asked about each time, whatever broke")
        put(tmp, {"baseline.md": block(["C::a", "C::a"], ["C::a", "c"])})
        keep(top, file, ())
        same((failures(top, file)["ask"], failures(top, file)["unnamed"]), (False, 0), "a name that fails twice, and passes once too, is accepted as one that fails, and each time has its name")
        put(tmp, {"baseline.md": block(["C::a"], ["c"]) + "\n## Regression report\n### Pre-existing failures\nZ::z\n"})
        same(failures(top, file)["known"], 1, "what stands under a later heading is no part of the block")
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
        subprocess.run(["git", "-C", top, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "maintenance.auto=false", "commit", "-q", "-m", "c"], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["git", "-C", top, "worktree", "add", "-q", linked], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        same(place_of(linked)[1], at, "a second work tree of the clone has the same memory")
    for line in failed:
        print("  " + line)
    print("test-environment selftest: %s (%d checks)" % ("FAIL" if failed else "PASS", len(ran)))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
