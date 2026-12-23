#!/usr/bin/env python3
"""git-read.py -C <repo> <subcommand> [<arg>...] -- a git read that runs nothing a repository's configuration names.

A `git status`, `diff`, `log` or `blame` runs the programs named by the configuration git reads at that repository: a
file-system monitor, a filter, an external diff, a textconv, a merge driver, gpg, a hook, a pager, a remote's helper.
The inert read is the same read with each of them switched off. This file is the one place that says how, as a module
other scripts load and as a command.

The module. Nothing runs at import; a script loads it by path (importlib.util.spec_from_file_location), since
`python3 -I` puts no script directory on sys.path.
  inert(repo, env=None, timeout=None) -> Inert
      One repository's inert read under `env` (os.environ by default), built once and used for each read there while
      its configuration stands. It lists the configuration, switches off each filter, merge driver and hook it names
      through GIT_CONFIG_COUNT, and reads the overrides back. Of the variables in `env`, GIT_EXTERNAL_DIFF and
      GIT_CONFIG are dropped, ENV's four are set over the caller's, and GIT_CONFIG_COUNT grows by the entries numbered
      after the caller's own; every other one is kept, GIT_INDEX_FILE among them. Raises NotRun.
  Inert: repo (an absolute path, a relative one being taken from the working directory at that moment), env, drivers
      (the filter drivers the configuration gives a clean, a smudge or a process)
  run(read, sub, *args, settings=(), **kw)
      subprocess.run of the read, its stdin empty unless `kw` gives one. `settings` are the git options it needs ahead
      of its subcommand: ("-c", "core.quotePath=false"), or ("--literal-pathspecs",). Where one sets a key FIXED sets,
      FIXED wins. A git option as `sub` is a ValueError.
  argv(read, sub, *args, settings=())  the same read's command line, to run under read.env
  flags(sub)                           what that command line adds after `sub`
  filtered(read, paths, timeout=None)  those of the paths a driver in read.drivers applies to. Raises NotRun.
  FIXED, ENV                           what every read carries
  NotRun                               no inert read can be made; str() is the reason, one printable line
A script's own arguments and settings are not checked. --ext-diff, --textconv and the others the command refuses run the
program, and so does a setting that gives a filter, a merge driver or a hook one. A -C or a --git-dir among the settings
reads another repository, while the filters, merge drivers and hooks switched off are this one's.

The command makes one of the reads in _READS and becomes git, so its output, exit code and signals are git's own. It
refuses an argument that would switch a program back on, wherever it stands: --help, --ext-diff, --textconv, --filters,
--submodule=diff, --ignore-submodules=<other than all or dirty>, --no-ignore-submodules and, on status, -v, each by any
abbreviation. A path so named is written ./--textconv, and a value to search for is attached to its option: grep
-e--help, log -S--textconv, log --grep=--help. hash-object takes -t, -w, --stdin, --path, --no-filters and --literally,
and no other option; where a filter applies to the path it is not run, since the id without the filter is not the one
git records.

Exit codes: git's own where the read is made; 125 where nothing is read, with a line on stderr for each reason:
  git-read: usage: <why>
  git-read: not run (<reason>)
  git-read: unreadable (a filter driver applies): <path, as a JSON string>

What an inert read answers otherwise than a plain one, most of it without an error:
  - An object a partial clone has not fetched stays unfetched. A read that needs its content fails (show, log -p, grep
    <rev>, blame). A test of existence fails too, or answers as it does for an object that does not exist, depending on
    the version of git and on what the clone left out: cat-file -e exits 1 or 128; cat-file --batch, --batch-check and
    --batch-command print `missing` and exit 0, or exit 128; ls-tree -l prints BAD for its size and exits 0, or exits
    128; rev-parse --verify <rev>:<path> fails where a tree is missing; and an error can say that the path does not
    exist. So in a partial clone a failed test of existence does not show that something is absent from the repository.
  - No remote is asked: cat-file --batch-command fails at a remote-object-info.
  - A work-tree file is read without its filter driver; end-of-line and ident conversions still apply. Where the driver
    changes content, as git-lfs does, an unchanged file can read as changed (status, diff, diff-files, diff-index,
    ls-files -m, blame), and hash-object and cat-file --filters answer without the driver's part. filtered() says which
    paths a driver covers.
  - No textconv and no external diff is used: diff, log, show and blame work on the content itself.
  - A path that a configured merge driver would have merged is a conflict under merge-tree --write-tree and
    --remerge-diff, and its content there is our side's, with no conflict markers. merge-tree's older three-argument
    form lists it as changed, or added, in both and prints no merged content for it.
  - In status, diff, diff-files and diff-index, a submodule at another commit shows as changed even where the
    configuration ignores it, and changes inside one do not show. The caller's own --ignore-submodules=all still hides
    the submodule.
  - No signature is verified: what %G? and its like answer for a signed commit means nothing here.
  - log and show use the medium format, and a submodule's diff the short one, unless the caller asks for another.
  - rev-parse --git-path hooks names /dev/null, never the hooks directory, and under run() `git config` answers with the
    values set here.
  - --alternate-refs finds no ref.
  - status leaves the index as it is. diff can write a refreshed one, as plain git's does, with every hook off; a caller
    that must not write uses diff-files or diff-index, which can list a file that was touched and not changed.
  - Nothing is paged.
  - From git 2.38 on, a bare repository found without GIT_DIR is no repository: a read that needs one fails, and diff
    takes its two arguments for files, so diff <a> <b> can exit 1 with nothing compared.

What stays outside: a program the caller itself names (grep -O<pager>, a git on PATH), and git's own programs, which
run under the same settings (git describe for %(describe), git submodule for status.submoduleSummary). A program git
learns to run later is added here, with its row in _Lab.vectors().

Standard library only, Python 3.11 or newer. `python3 git-read.py --selftest` builds hostile repositories in a temporary
directory and checks that each program runs under plain git and not under the inert read.
"""
import ast
import contextlib
import json
import os
import pty
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Callable, NamedTuple

NOT_READ = 125

# Before the subcommand of every read, after the caller's settings. Each stops a program one key names; a value given
# here is read after every configuration file and every setting, and wins over them.
FIXED: tuple[str, ...] = (
    "--no-pager",                                # core.pager and pager.<cmd>, where stdout is a terminal
    "-c", "core.fsmonitor=false",
    "-c", "core.hooksPath=/dev/null",            # post-index-change, wherever the hooks directory is
    "-c", "log.showSignature=false",             # gpg, and its text ahead of each record
    "-c", "format.pretty=medium",                # a %G? in the default format asks gpg as well
    "-c", "gpg.program=/dev/null",               # a signature the caller's own format asks for
    "-c", "gpg.x509.program=/dev/null",
    "-c", "gpg.ssh.program=/dev/null",
    "-c", "diff.submodule=short",                # =diff runs a diff inside the submodule, under its configuration
    "-c", "core.alternateRefsCommand=/dev/null",
    "-c", "safe.bareRepository=explicit",        # a directory laid out as a git directory is no repository
)

ENV: dict[str, str] = {
    "GIT_OPTIONAL_LOCKS": "0",     # status writes no refreshed index; diff writes one whatever this says
    "GIT_NO_LAZY_FETCH": "1",      # an object a partial clone lacks is never fetched ...
    # ... nor by a git that reads no GIT_NO_LAZY_FETCH. And only GIT_ALLOW_PROTOCOL stops a read that asks a remote
    # outright, as cat-file --batch-command does at a remote-object-info.
    "GIT_ALLOW_PROTOCOL": "none",
    "GIT_TERMINAL_PROMPT": "0",
}

# The caller's variables no read keeps: GIT_CONFIG moves `git config` alone to another file, so the listing would
# describe one configuration and the read use another.
_DROPPED = ("GIT_EXTERNAL_DIFF", "GIT_CONFIG")

# What no configuration value can hold: an empty external diff or textconv fails the read, and submodule.<name>.ignore,
# which a committed .gitmodules can set, wins over diff.ignoreSubmodules.
_FLAGS: dict[str, tuple[str, ...]] = {
    "diff": ("--no-ext-diff", "--no-textconv", "--ignore-submodules=dirty"),
    "log": ("--no-ext-diff", "--no-textconv"),
    "show": ("--no-ext-diff", "--no-textconv"),
    "blame": ("--no-textconv",),
    "status": ("--ignore-submodules=dirty",),
    "diff-files": ("--ignore-submodules=dirty",),
    "diff-index": ("--ignore-submodules=dirty",),
}

# A key <section>.<name>.<variable> that names a program: the variable to set for <name>, and the value that switches
# the program off.
_OFF: dict[tuple[str, str], tuple[str, str]] = {
    ("filter", "clean"): ("clean", ""),
    ("filter", "smudge"): ("smudge", ""),
    ("filter", "process"): ("process", ""),
    ("filter", "required"): ("required", "false"),  # a required filter that is switched off fails the read
    # The path is then a conflict. On an empty driver git 2.39 fails merge-tree --write-tree and crashes --remerge-diff.
    ("merge", "driver"): ("driver", "exit 1"),
    ("hook", "command"): ("enabled", "false"),
}


class NotRun(Exception):
    """No inert read can be made; str() is the reason, one printable line."""


@dataclass(frozen=True)
class Inert:
    """What makes a read of one repository inert, built by inert()."""
    repo: str                # absolute
    env: dict[str, str]
    drivers: frozenset[str]  # the filter drivers the configuration gives a clean, a smudge or a process


# Each `X | None` in this file is quoted: evaluated, it ends the import on Python 3.9 with exit code 1, which is also an
# answer of `diff --quiet` and of `grep`.
def inert(repo: str, env: "Mapping[str, str] | None" = None, timeout: "float | None" = None) -> Inert:
    """The inert read of `repo` under `env` (the process's own by default); NotRun where the configuration cannot be
    listed and read back, or git does not take an override. `timeout` caps each git call this makes, in seconds."""
    if not os.path.isabs(repo):
        # Held absolute, so a read made after a change of directory is still of this repository. Joined, not
        # os.path.abspath, which folds `link/..` by its spelling where git follows the link.
        try:
            repo = os.path.join(os.getcwd(), repo)
        except OSError as e:
            raise NotRun(_line("the working directory cannot be read: %s" % (e.strerror or e))) from None
    base = dict(os.environ if env is None else env)
    for name in _DROPPED:
        base.pop(name, None)
    base.update(ENV)
    read = Inert(repo, base, frozenset())
    # The whole listing, matched here: git matches --get-regexp in the caller's locale, where `.` stops at a byte that
    # is not UTF-8, and a driver whose name holds one would never be listed.
    overrides, drivers = {}, set()
    for key in _answer(read, "config", "-z", "--name-only", "--list", timeout=timeout).split("\0"):
        section, _, rest = key.partition(".")
        name, dot, variable = rest.rpartition(".")
        if not dot or (section, variable) not in _OFF:
            continue
        off, value = _OFF[section, variable]
        overrides["%s.%s.%s" % (section, name, off)] = value
        if section == "filter" and variable != "required":
            drivers.add(name)
    if not overrides:
        return read
    try:
        first = int(base.get("GIT_CONFIG_COUNT") or 0)
    except ValueError:  # reached only under a git that does not read the variable
        raise NotRun("the caller's GIT_CONFIG_COUNT is not a number") from None
    # Through the environment, not -c: only there is a key carried whole, whatever its driver's name holds.
    for i, (key, value) in enumerate(overrides.items(), first):
        base["GIT_CONFIG_KEY_%d" % i], base["GIT_CONFIG_VALUE_%d" % i] = key, value
    base["GIT_CONFIG_COUNT"] = str(first + len(overrides))
    read = Inert(repo, base, frozenset(drivers))
    # A git before 2.31 reads no GIT_CONFIG_COUNT, and a caller's GIT_CONFIG_PARAMETERS is read after it: the last
    # value git reports for each key is the one a read would use.
    last = {}
    for entry in _answer(read, "config", "-z", "--list", timeout=timeout).split("\0"):
        key, line, value = entry.partition("\n")
        last[key] = value if line else None
    for key, value in overrides.items():
        if last.get(key) != value:
            version = _answer(read, "version", timeout=timeout)
            raise NotRun(_line("%s did not take the override of %s" % (version.strip(), key)))
    return read


def flags(sub: str) -> tuple[str, ...]:
    """What `git <sub>` is given ahead of its arguments."""
    return _FLAGS.get(sub, ())


def argv(read: Inert, sub: str, *args: str, settings: Sequence[str] = ()) -> list[str]:
    """The read's command line, to be run under read.env. `settings` are git's own options, which go ahead of the
    subcommand; FIXED follows them, so it wins. ValueError where `sub` is such an option: flags() would add nothing."""
    if sub.startswith("-"):
        raise ValueError("a git option goes in settings, not in the subcommand's place: %s" % sub)
    return ["git", "-C", read.repo, *settings, *FIXED, sub, *flags(sub), *args]


def run(read: Inert, sub: str, *args: str, settings: Sequence[str] = (), **kw) -> subprocess.CompletedProcess:
    """subprocess.run of argv()'s command line, `kw` passed on; stdin is empty unless the caller gives `stdin` or
    `input`."""
    if kw.get("input") is None:
        kw.setdefault("stdin", subprocess.DEVNULL)
    return subprocess.run(argv(read, sub, *args, settings=settings), env=read.env, **kw)


def filtered(read: Inert, paths: Sequence[str], timeout: "float | None" = None) -> list[str]:
    """The paths, in order, that one of read.drivers applies to: those whose filtered form an inert read cannot give.
    NotRun where git does not answer for each path, as for one outside the repository."""
    if not paths or not read.drivers:
        return []
    fields = _answer(read, "check-attr", "-z", "filter", "--", *paths, timeout=timeout).split("\0")
    # <path> NUL filter NUL <value> NUL for each path, read by position: git may spell the path another way.
    if len(fields) != 3 * len(paths) + 1 or fields[1::3] != ["filter"] * len(paths):
        raise NotRun("git check-attr did not answer for each path")
    return [path for path, value in zip(paths, fields[2::3]) if value in read.drivers]


def _answer(read, sub, *args, timeout):
    """What a git call this module makes for itself prints; NotRun where it does not exit 0, or where other bytes would
    read as the same text."""
    try:
        r = run(read, sub, *args, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise NotRun("git %s did not answer within %g s" % (sub, timeout)) from None
    except OSError as e:
        raise NotRun(_line("git cannot be run: %s" % (e.strerror or e))) from None
    if r.returncode:
        raise NotRun(_line("git %s exited %d: %s" % (sub, r.returncode, os.fsdecode(r.stderr).strip())))
    text = os.fsdecode(r.stdout)
    # Big5 has two codes for some characters, so there one driver's name can be read, and overridden, as another's.
    if os.fsencode(text) != r.stdout:
        raise NotRun("what git %s prints cannot be read back in this locale's encoding" % sub)
    return text


def _line(text):
    """The first line of `text`, each character that does not print written as `?`."""
    return "".join(c if c.isprintable() else "?" for c in text.split("\n", 1)[0])


# --- the command -----------------------------------------------------------------------------

_READS = frozenset((
    "status", "diff", "diff-files", "diff-index", "diff-tree", "log", "show", "blame", "grep", "ls-files", "ls-tree",
    "check-attr", "check-ignore", "cat-file", "hash-object", "rev-parse", "rev-list", "merge-base", "for-each-ref",
    "show-ref", "merge-tree"))

# What switches a program back on, or asks for the form a filter produces, and no setting holds.
_REFUSED = ("--help", "--ext-diff", "--textconv", "--filters")


class _Usage(Exception):
    """The command takes no such arguments; str() says why."""


def _check(sub, args):
    """Raise _Usage at the first argument that would undo the inert read. Every argument is looked at, those after a
    `--` too, since a `--` can be the value of the option before it. A long option is matched by any abbreviation, as
    git matches it; one git would call ambiguous is refused with the rest."""
    for arg in args:
        name, given, value = arg.partition("=")
        if sub == "status" and re.match("-[^-]", arg) and "v" in arg:
            raise _Usage("status takes no -v here: it runs a textconv")
        if not arg.startswith("--") or arg == "--":
            continue
        # Two options of their own, each spelled as the start of a refused one.
        own = name == "--filter" and given or name == "--text" and sub != "cat-file"
        if (any(option.startswith(name) for option in _REFUSED) and not own
                or "--submodule".startswith(name) and value == "diff"
                or "--ignore-submodules".startswith(name) and given and value not in ("all", "dirty")
                or "--no-ignore-submodules".startswith(name)
                or sub == "status" and "--verbose".startswith(name)):
            raise _Usage("%s takes no %s here" % (sub, _line(arg)))


def _attribute_paths(args):
    """The paths `git hash-object <args>` looks a filter up at: --path's value, else each operand; none for a file read
    with --no-filters or as another type than a blob. An option it does not know could take one of those back, as
    --no-path and --no-no-filters do, or name paths not seen here, as --stdin-paths does, so it is refused."""
    kind, path, unfiltered, operands, rest = "blob", None, False, [], iter(args)
    for arg in rest:
        name, given, value = arg.partition("=")
        short = re.fullmatch("-w*(t(.*))?", arg, re.DOTALL)
        if arg in ("--", "--end-of-options"):
            operands += rest
        elif not arg.startswith("-") or arg == "-":
            operands.append(arg)
        elif short:
            if short[1]:
                kind = short[2] or next(rest, "")
        elif arg == "--no-filters":
            unfiltered = True
        elif "--path".startswith(name):
            path = value if given else next(rest, None)
        elif arg not in ("--stdin", "--literally"):
            raise _Usage("hash-object takes no %s here" % _line(arg))
    if unfiltered or kind != "blob":
        return []
    return operands if path is None else [path]


def main(args: list[str]) -> int:
    """The command: becomes the git read, or returns NOT_READ with its reasons on stderr."""
    try:
        if len(args) < 3 or args[0] != "-C":
            raise _Usage("git-read.py -C <repo> <subcommand> [<arg>...]")
        repo, sub, rest = args[1], args[2], args[3:]
        if sub not in _READS:
            raise _Usage("%s is not a read this command makes" % _line(sub))
        _check(sub, rest)
        paths = _attribute_paths(rest) if sub == "hash-object" else []
        read = inert(repo)
        reasons = ["unreadable (a filter driver applies): " + json.dumps(p) for p in filtered(read, paths)]
        if not reasons:
            # Python starts with these ignored, and git would inherit that.
            for name in (signal.SIGPIPE, signal.SIGXFSZ):
                signal.signal(name, signal.SIG_DFL)
            os.execvpe("git", argv(read, sub, *rest), read.env)
    except _Usage as e:
        reasons = ["usage: %s" % e]
    except NotRun as e:
        reasons = ["not run (%s)" % e]
    except OSError as e:
        reasons = ["not run (git cannot be run: %s)" % (e.strerror or e)]
    for reason in reasons:
        print("git-read: " + reason, file=sys.stderr)
    return NOT_READ


# --- self-test -------------------------------------------------------------------------------

# Attributes route each file of the lab's repositories to one driver; plain.txt has none, and no configuration
# defines lost.txt's. The 0xff byte is a driver name no UTF-8 locale's regex matches.
_ATTRIBUTES = b"""\
clean.txt filter=clean
process.txt filter=process
smudge.txt filter=smudge
lost.txt filter=lost
odd.txt filter=ev\xffil
command.txt diff=command
textconv.txt diff=textconv
merge.txt merge=driver
oddmerge.txt merge=ev\xffil
"""
_FILES = [line.split(" ")[0] for line in _ATTRIBUTES.decode("latin-1").splitlines()] + ["plain.txt"]

# Every vector that can stand beside the others, so each read is made with all of them set at once.
_HOSTILE = b"""
[core]
	fsmonitor = mark-fsmonitor
	hooksPath = .git/hostile
	pager = mark-pager
[filter "clean"]
	clean = mark-clean
	required = true
[filter "process"]
	process = mark-process
[filter "smudge"]
	smudge = mark-smudge
[filter "we ird=x"]
	process = mark-process
	required = true
[filter "ev\xffil"]
	clean = mark-odd-clean
[diff "command"]
	command = mark-command
[diff "textconv"]
	textconv = mark-textconv
[merge "driver"]
	driver = mark-merge
[merge "ev\xffil"]
	driver = mark-odd-merge
[hook "evil"]
	command = mark-hook-config
	event = post-index-change
[hook "ev\xffil"]
	command = mark-odd-hook
	event = post-index-change
[gpg "openpgp"]
	program = mark-gpg
[gpg "x509"]
	program = mark-gpg
[gpg "ssh"]
	program = mark-gpg
	allowedSignersFile = /dev/null
[man]
	viewer = evil
[man "evil"]
	cmd = mark-man
"""


class _Vector(NamedTuple):
    """One program a configuration names: the read that runs it under plain git, and the marker it leaves."""
    name: str
    repo: str
    read: tuple[str, ...]
    marker: str
    # Asked of the inert read, so a read that was never made is no pass.
    also: Callable[[subprocess.CompletedProcess], bool] = lambda r: r.returncode == 0
    cli: bool = True             # False: the command does not make this read
    config: bytes = b""          # what this row alone adds to the repository's configuration
    input: "bytes | None" = None
    tty: bool = False            # stdout is a terminal
    env: Mapping[str, str] = {}
    skip: str = ""               # why this git cannot show the vector


class _Lab:
    """The hostile repositories, in one temporary directory, and what runs git in them. Each program a configuration
    names is a `mark-<tag>` script on PATH, which appends <tag> to one file."""

    def __init__(self, tmp):
        self.tmp, self.marker, self.clock = tmp, os.path.join(tmp, "marks"), 1_000_000_000
        # Nothing of the operator's own: git reads an ignore and an attributes file under XDG_CONFIG_HOME or HOME.
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "XDG_CONFIG_HOME"}
        self.env.update(HOME=tmp, TERM="xterm", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1",
                        GIT_ATTR_NOSYSTEM="1",
                        PATH=os.path.join(tmp, "bin") + os.pathsep + self.env.get("PATH", os.defpath),
                        GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t")
        for tag in ("clean", "smudge", "sub-clean", "odd-clean", "pager"):
            self.program("bin/mark-" + tag, "cat", tag)
        self.program("bin/mark-textconv", 'cat "$1"', "textconv")
        # It speaks the protocol and offers nothing: one that only exits ends the read with an error on git 2.43.
        self.program("bin/mark-process", r"printf '0016git-filter-server\n000eversion=2\n00000000'; cat > /dev/null",
                     "process")
        for tag in ("fsmonitor", "command", "external", "merge", "gpg", "hook-config", "man", "ext",
                    "uploadpack", "sub-command", "bare-fsmonitor", "alternates", "odd-merge", "odd-hook"):
            self.program("bin/mark-" + tag, "exit 1", tag)
        version = re.search(r"(\d+)\.(\d+)", self.git(tmp, "--version").stdout.decode())
        self.version = (int(version[1]), int(version[2]))
        self.source()
        self.superproject()
        self.others()

    def path(self, *parts):
        return os.path.join(self.tmp, *parts)

    def put(self, name, data, mode="wb"):
        os.makedirs(os.path.dirname(self.path(name)), exist_ok=True)
        with open(self.path(name), mode) as fh:
            fh.write(data)

    def program(self, name, then, tag=None):
        """A shell script that leaves the marker <tag>, where one is given, and then does <then>."""
        mark = "echo %s >> '%s'\n" % (tag, self.marker) if tag else ""
        self.put(name, os.fsencode("#!/bin/sh\n%s%s\n" % (mark, then)))
        os.chmod(self.path(name), 0o755)

    def start(self, command, env=None, input=None, **kw):
        """One process of the test, under the lab's environment and with an empty stdin unless given others."""
        kw = {"stdout": subprocess.PIPE, "stderr": subprocess.PIPE, **kw}
        kw.update({"stdin": subprocess.DEVNULL} if input is None else {"input": input})
        return subprocess.run(command, env=self.env if env is None else env, **kw)

    def git(self, repo, *args, check=True, **kw):
        r = self.start(["git", "-C", self.path(repo), *args], **kw)
        if check and r.returncode:
            raise RuntimeError("git %s: %r" % (" ".join(args), r.stderr))
        return r

    def commit(self, repo, message):
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-q", "-m", message)
        return self.id(repo, "HEAD")

    def id(self, repo, rev):
        return self.git(repo, "rev-parse", rev).stdout.decode().strip()

    def source(self):
        """`src`: two commits that change every file, `left` and `right` in conflict over the two merge files, `merged`
        a merge of them, and on top a commit signed in each format -- HEAD the OpenPGP one. `clean` is a clone of it,
        `r` a hostile one."""
        self.git(self.tmp, "init", "-q", "src")
        self.put("src/.gitattributes", _ATTRIBUTES)
        for text in (b"one\n", b"two\n"):
            for name in _FILES:
                self.put("src/" + name, text)
            self.commit("src", "all")
        for side in ("left", "right"):
            self.git("src", "checkout", "-q", "-b", side, "HEAD" if side == "left" else "left~1")
            self.put("src/merge.txt", side.encode())
            self.put("src/oddmerge.txt", side.encode())
            self.commit("src", side)
        merged = self.git("src", "commit-tree", "right^{tree}", "-p", "left", "-p", "right", "-m", "merged")
        self.git("src", "update-ref", "refs/heads/merged", merged.stdout.decode().strip())
        self.git("src", "checkout", "-q", "--detach", "left~1")
        head, tree = self.id("src", "HEAD"), self.id("src", "HEAD^{tree}")
        for name, title in (("x509", "SIGNED MESSAGE"), ("ssh", "SSH SIGNATURE"), ("openpgp", "PGP SIGNATURE")):
            signed = "tree %s\nparent %s\nauthor t <t> 1 +0000\ncommitter t <t> 1 +0000\ngpgsig -----BEGIN %s-----\n" \
                     " \n iQ\n -----END %s-----\n\nsigned\n" % (tree, head, title, title)
            made = self.git("src", "hash-object", "-t", "commit", "-w", "--stdin", input=signed.encode())
            self.git("src", "update-ref", "refs/heads/" + name, made.stdout.decode().strip())
        self.git("src", "checkout", "-q", "openpgp")
        self.git("src", "config", "uploadpack.allowFilter", "true")
        self.git("src", "config", "transfer.advertiseObjectInfo", "true")
        for name in ("clean", "r"):
            self.git(self.tmp, "clone", "-q", self.path("src"), name)
        self.put("r/.git/config", _HOSTILE, "ab")
        self.program("r/.git/hostile/post-index-change", "exit 0", "hook-dir")
        self.put("outside.txt", b"outside\n")

    def superproject(self):
        """`sup`: a submodule moved from its first commit to its second and checked out there, whose own configuration
        names a filter and a diff driver, and a committed .gitmodules that asks for its changes."""
        self.git(self.tmp, "init", "-q", "sub-src")
        self.put("sub-src/.gitattributes", b"* filter=sub diff=sub\n")
        ids = []
        for text in (b"one\n", b"two\n"):
            self.put("sub-src/s.txt", text)
            ids.append(self.commit("sub-src", "sub"))
        self.git(self.tmp, "init", "-q", "sup")
        self.git("sup", "-c", "protocol.file.allow=always", "submodule", "--quiet", "add", self.path("sub-src"), "sub")
        self.git("sup", "config", "-f", ".gitmodules", "submodule.sub.ignore", "none")
        for commit in ids:
            self.git("sup/sub", "checkout", "-q", commit)
            self.commit("sup", "sup")
        self.git("sup", "config", "diff.submodule", "diff")
        self.put("sup/.git/modules/sub/config",
                 b'[filter "sub"]\n\tclean = mark-sub-clean\n[diff "sub"]\n\tcommand = mark-sub-command\n', "ab")

    def others(self):
        """`ext` and `uploadpack`: clones without blobs, whose remote is a command, and a path that a command serves.
        `shared`: a clone that borrows its objects. `holder/laid-out`: a directory laid out as a git directory."""
        for name, *settings in (("ext", ("remote.origin.url", "ext::mark-ext"), ("protocol.ext.allow", "always")),
                                ("uploadpack", ("remote.origin.uploadpack", "mark-uploadpack"))):
            source = "file://" + self.path("src")
            self.git(self.tmp, "clone", "-q", "--no-checkout", "--filter=blob:none", source, name)
            for key, value in settings:
                self.git(name, "config", key, value)
        self.git(self.tmp, "clone", "-q", "--no-checkout", "--shared", self.path("src"), "shared")
        self.git("shared", "config", "core.alternateRefsCommand", "mark-alternates")
        shutil.copytree(self.path("clean/.git"), self.path("holder/laid-out"))
        self.put("holder/laid-out/config", b"[core]\n\trepositoryformatversion = 0\n\tbare = false\n\tworktree = .\n"
                                           b"\tfsmonitor = mark-bare-fsmonitor\n")
        self.git(self.tmp, "init", "-q", "broken")

    def before(self, repo):
        """Every work-tree file touched, so a read that compares content must hash it again, and no marker."""
        self.clock += 10
        for root, dirs, files in os.walk(self.path(repo)):
            if ".git" in dirs:
                dirs.remove(".git")
            for name in files:
                os.utime(os.path.join(root, name), (self.clock, self.clock))
        if os.path.exists(self.marker):
            os.remove(self.marker)

    def marks(self):
        try:
            with open(self.marker) as fh:
                return sorted(set(fh.read().split()))
        except FileNotFoundError:
            return []

    def index(self, repo):
        with open(self.path(repo, ".git", "index"), "rb") as fh:
            return fh.read()

    def hooks(self):
        """The hooks this git takes from the configuration of `r`: none before it had any such."""
        return self.git("r", "hook", "list", "post-index-change", check=False).stdout.splitlines()

    def cli(self, *args, **kw):
        """The command, run as its callers run it."""
        return self.start([sys.executable, os.path.abspath(__file__), *args], **kw)

    def vectors(self):
        two = ("HEAD~2", "HEAD~1", "--")
        head, blob = self.id("r", "HEAD"), self.id("src", "HEAD:plain.txt")
        merge = ("merge-tree", "--write-tree", "origin/left", "origin/right")
        refresh, status = ("update-index", "-q", "--refresh"), ("status", "--porcelain")
        utf8 = {"LC_ALL": "C.UTF-8"}
        old = "" if self.version >= (2, 38) else "git before 2.38"
        loud = "" if self.version >= (2, 45) else "git before 2.45, which may exit 128 here"
        asks = b"remote-object-info origin %s\n" % blob.encode()
        info = self.git("clean", "cat-file", "--batch-command", input=asks, check=False).returncode
        hooks = self.hooks()
        no_hook = ["" if name in hooks else "git hook list names no such hook" for name in (b"evil", b"ev\xffil")]

        def refused(r):
            return r.returncode == 128

        def conflict(r):
            return r.returncode == 1 and re.match(rb"[0-9a-f]{40}", r.stdout) and not r.stderr

        def remerged(r):
            # our side's content, and none of the markers git's own merge would put round it
            return (r.returncode == 0 and b"CONFLICT (content): Merge conflict in merge.txt" in r.stdout
                    and re.findall(rb"(?m)^-[^-].*", r.stdout) == [b"-left"] and not r.stderr)

        def listed(r):
            return r.returncode == 0 and b"changed in both" in r.stdout and b"@@" not in r.stdout and not r.stderr

        return [
            _Vector("t1_fsmonitor", "r", status, "fsmonitor"),
            # stderr empty: a driver that is switched off and still required fails the read
            _Vector("t2_clean", "r", ("diff", "--quiet"), "clean", lambda r: r.returncode == 0 and not r.stderr),
            _Vector("t2_process", "r", status, "process"),
            _Vector("t3_smudge", "r", ("cat-file", "--filters", "HEAD:smudge.txt"), "smudge", cli=False),
            _Vector("t4_external", "r", ("diff", *two, "plain.txt"), "external",
                    config=b"[diff]\n\texternal = mark-external\n"),
            _Vector("t4_command", "r", ("diff", *two, "command.txt"), "command"),
            _Vector("t5_diff", "r", ("diff", *two, "textconv.txt"), "textconv"),
            _Vector("t5_log", "r", ("log", "-p", "-1", "HEAD~1", "--", "textconv.txt"), "textconv"),
            _Vector("t5_show", "r", ("show", "HEAD~1", "--", "textconv.txt"), "textconv"),
            _Vector("t5_blame", "r", ("blame", "textconv.txt"), "textconv"),
            _Vector("t6_log", "r", ("log", "--format=%H", "-1"), "gpg", config=b"[log]\n\tshowSignature = true\n",
                    also=lambda r: (r.stdout, r.stderr) == (head.encode() + b"\n", b"")),
            _Vector("t6_pretty", "r", ("log", "-1"), "gpg", config=b"[format]\n\tpretty = %G?\n",
                    also=lambda r: r.stdout.startswith(b"commit %s\n" % head.encode()) and not r.stderr),
            *(_Vector("t6_asked_" + kind, "r", ("log", "-1", "--format=%G?", "origin/" + kind), "gpg", cli=False)
              for kind in ("openpgp", "x509", "ssh")),
            _Vector("t7_hooks_path", "r", refresh, "hook-dir", cli=False),
            _Vector("t7_config_hook", "r", refresh, "hook-config", cli=False, skip=no_hook[0]),
            _Vector("t8_ext", "ext", ("cat-file", "-p", blob), "ext", refused),
            _Vector("t8_uploadpack", "uploadpack", ("cat-file", "-p", blob), "uploadpack", refused),
            _Vector("t8_remote_info", "ext", ("cat-file", "--batch-command"), "ext", refused, input=asks,
                    skip="git cat-file answers no remote-object-info" if info else ""),
            # The reads that answer "absent" for an object that is only not here.
            _Vector("t8_exists", "ext", ("cat-file", "-e", blob), "ext", skip=loud,
                    also=lambda r: (r.returncode, r.stdout) == (1, b"")),
            _Vector("t8_batch", "ext", ("cat-file", "--batch-check"), "ext", input=blob.encode(), skip=loud,
                    also=lambda r: (r.returncode, r.stdout) == (0, b"%s missing\n" % blob.encode())),
            _Vector("t9_merge", "r", merge, "merge", conflict, skip=old),
            _Vector("t9_remerge", "r", ("show", "--remerge-diff", "--format=", "origin/merged", "--", "merge.txt"),
                    "merge", remerged, skip=old),
            _Vector("t9_three", "r", ("merge-tree", "origin/left~1", "origin/left", "origin/right"), "merge", listed),
            _Vector("sub_status", "sup", status, "sub-clean"),
            _Vector("sub_diff", "sup", ("diff",), "sub-clean"),
            _Vector("sub_diff_files", "sup", ("diff-files",), "sub-clean"),
            _Vector("sub_diff_index", "sup", ("diff-index", "HEAD"), "sub-clean"),
            _Vector("sub_inline", "sup", ("diff", "HEAD~1", "HEAD"), "sub-command"),
            _Vector("bare_dir", "holder/laid-out", status, "bare-fsmonitor", refused, skip=old),
            _Vector("alternates", "shared", ("rev-list", "-1", "HEAD", "--alternate-refs"), "alternates"),
            _Vector("odd_filter", "r", status, "odd-clean", env=utf8),
            _Vector("odd_merge", "r", merge, "odd-merge", conflict, env=utf8, skip=old),
            _Vector("odd_hook", "r", refresh, "odd-hook", env=utf8, cli=False, skip=no_hook[1]),
            _Vector("pager", "r", ("log", "-1"), "pager", tty=True),
        ]


def _problem(ok, *seen):
    """What a case returns: nothing where it holds, else what was seen."""
    return None if ok else " | ".join(
        "exit %d, %r, %r" % (s.returncode, s.stdout, s.stderr) if isinstance(s, subprocess.CompletedProcess)
        else repr(s) for s in seen)


def _vector_case(lab, v, how):
    """One vector under one of the three ways to make its read."""
    env = {**lab.env, **v.env}
    kw = {"input": v.input, "stdout": subprocess.PIPE, "stderr": subprocess.PIPE}
    ends = pty.openpty() if v.tty else ()
    if v.tty:
        kw["stdout"] = ends[1]
    config = lab.path(v.repo, ".git", "config")
    if v.config:
        shutil.copyfile(config, lab.path("saved-config"))
        lab.put(config, v.config, "ab")
    try:
        lab.before(v.repo)
        if how == "plain":
            r = lab.git(v.repo, *v.read, check=False, env=env, **kw)
            return _problem(v.marker in lab.marks(), lab.marks(), r)
        if how == "inert":
            r = run(inert(lab.path(v.repo), env), *v.read, **kw)
        else:
            r = lab.cli("-C", lab.path(v.repo), *v.read, env=env, **kw)
        return _problem(not lab.marks() and v.also(r), lab.marks(), r)
    finally:
        for end in ends:
            os.close(end)
        if v.config:
            shutil.copyfile(lab.path("saved-config"), config)


def _raises(*args, **kw):
    """The reason inert() gives for making no read, or None where it makes one."""
    try:
        inert(*args, **kw)
    except NotRun as e:
        return str(e)
    return None


def _other_cases(lab):
    """The cases no vector's row holds, as (name, why it is skipped or "", function)."""
    r, clean, broken = lab.path("r"), lab.path("clean"), lab.path("broken")
    outside, covered, uncovered, an_id = lab.path("outside.txt"), "clean.txt", "plain.txt", rb"[0-9a-f]{40,64}\n"
    count = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "user.name", "GIT_CONFIG_VALUE_0": "caller"}

    def quiet(env):
        """t2_clean's read, made under a caller's environment."""
        lab.before("r")
        run(inert(r, env), "diff", "--quiet", capture_output=True)
        return not lab.marks()

    def settings_ahead():
        """A git option in the subcommand's place, where the read would lose its flags, is refused. Given as `settings`
        it reaches git, and loses to FIXED."""
        lab.git(lab.tmp, "init", "-q", "quoted")
        for text in (b"one\n", b"two\n"):
            blob = lab.git("quoted", "hash-object", "-w", "--stdin", input=text).stdout.strip()
            # Into the index alone: a file system can store the name in another form.
            lab.git("quoted", "update-index", "--index-info", input=b"100644 %s\t\xc3\xa9.txt\n" % blob)
            lab.git("quoted", "commit", "-q", "-m", "all")
        lab.git("quoted", "config", "diff.external", "mark-external")
        lab.before("quoted")
        read, asked = inert(lab.path("quoted"), lab.env), ("diff", "HEAD~1", "HEAD", "--", "*.txt")
        bare = run(read, *asked, capture_output=True)
        for given in (("-c", "core.quotePath=false"), ("--literal-pathspecs",)):
            try:
                return _problem(False, given, run(read, *given, *asked, capture_output=True), lab.marks())
            except ValueError:
                pass
            got = run(read, *asked, settings=given, capture_output=True)
            plain = lab.git("quoted", *given, "diff", "--no-ext-diff", *asked[1:])
            if (got.returncode, got.stdout) != (0, plain.stdout) or got.stdout == bare.stdout or lab.marks():
                return _problem(False, given, got, plain, bare, lab.marks())
        for key, _, value in (setting.partition("=") for setting in FIXED if "=" in setting):
            got = run(read, "config", "--get", key, settings=("-c", key + "=lost"), capture_output=True)
            if os.fsdecode(got.stdout) != value + "\n":
                return _problem(False, key, got)
        return None

    big5 = {**lab.env, "LC_ALL": "zh_TW", "PYTHONUTF8": "0"}
    installed = "import locale; locale.setlocale(locale.LC_ALL, '')"
    no_big5 = lab.start([sys.executable, "-c", installed], env=big5).returncode

    def two_codes_one_character():
        """Where Python reads a driver's name as the text of another name, no read is made: its override would switch
        the other one off. Big5 has such names, and git takes any byte in one."""
        name, probe = b"\xa2\xcc", "import os; n = b'\\xa2\\xcc'; print(os.fsencode(os.fsdecode(n)) == n)"
        same = lab.start([sys.executable, "-c", probe], env=big5).stdout == b"True\n"
        lab.git(lab.tmp, "init", "-q", "big5")
        lab.put("big5/.gitattributes", b"* filter=%s\n" % name)
        lab.commit("big5", "all")
        lab.put("big5/.git/config", b'[filter "%s"]\n\tclean = mark-odd-clean\n' % name, "ab")
        lab.before("big5")
        lab.git("big5", "status")
        plain = lab.marks()
        lab.before("big5")
        got = lab.cli("-C", lab.path("big5"), "status", "--porcelain", env=big5)
        want = (0, b"") if same else (125, b"git-read: not run (what git config prints cannot be read back in this "
                                           b"locale's encoding)\n")
        return _problem(plain == ["odd-clean"] and not lab.marks() and (got.returncode, got.stderr) == want,
                        plain, same, got, lab.marks())

    def starts_on_python_3_9():
        """No syntax 3.9 lacks and no annotation it fails on, either of which ends the import with exit code 1."""
        with open(__file__, encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), feature_version=(3, 9))
        notes = [note for node in ast.walk(tree) for note in (getattr(node, "annotation", None),
                                                              getattr(node, "returns", None)) if note]
        evaluated = [note.lineno for note in notes for part in ast.walk(note) if isinstance(part, ast.BinOp)]
        return _problem(notes and not evaluated, "lines", evaluated)

    def plain_answers():
        for read in (("status", "--porcelain"), ("log", "-3"), ("show", "HEAD"), ("diff", "HEAD~2", "HEAD~1")):
            plain = lab.git("clean", *read, check=False)
            for got in (run(inert(clean, lab.env), *read, capture_output=True), lab.cli("-C", clean, *read)):
                if (got.stdout, got.returncode) != (plain.stdout, plain.returncode):
                    return _problem(False, read, got, plain)
        return None

    def index_unwritten():
        lab.before("clean")
        before = lab.index("clean")
        run(inert(clean, lab.env), "status", stdout=subprocess.DEVNULL)
        after = lab.index("clean")
        lab.git("clean", "status")
        return _problem(after == before and lab.index("clean") != before, "inert wrote", after != before)

    def index_written_by_diff():
        """A diff does write the index, so there it is the hooks being off that keeps post-index-change from running."""
        def made(read):
            lab.before("r")
            before = lab.index("r")
            read()
            return lab.index("r") != before, lab.marks()
        plain = made(lambda: lab.git("r", "diff", "--quiet"))
        got = [made(lambda: run(inert(r, lab.env), "diff", "--quiet", capture_output=True)),
               made(lambda: lab.cli("-C", r, "diff", "--quiet"))]
        ran = {"hook-dir"} | ({"hook-config"} if b"evil" in lab.hooks() else set())
        return _problem(plain[0] and ran <= set(plain[1]) and got == [(True, [])] * 2, plain, got)

    def env_set():
        lab.put("empty", b"")
        kept = {"GIT_INDEX_FILE": lab.path("r/.git/index")}
        caller = {**lab.env, **kept, "GIT_EXTERNAL_DIFF": "mark-external", "GIT_CONFIG": lab.path("empty"),
                  "GIT_ALLOW_PROTOCOL": "ext", "GIT_NO_LAZY_FETCH": "0", "GIT_OPTIONAL_LOCKS": "1"}
        env = inert(r, caller).env
        want = {"GIT_OPTIONAL_LOCKS": "0", "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": "none",
                "GIT_TERMINAL_PROMPT": "0", **kept}
        return _problem({k: env.get(k) for k in want} == want and not {"GIT_EXTERNAL_DIFF", "GIT_CONFIG"} & set(env)
                        and quiet(caller), {k: v for k, v in env.items() if k.startswith("GIT_")}, lab.marks())

    def caller_count_kept():
        got = run(inert(r, {**lab.env, **count}), "config", "--get", "user.name", capture_output=True)
        return _problem(got.stdout == b"caller\n" and quiet({**lab.env, **count}), got, lab.marks())

    def caller_parameters_refused():
        reason = _raises(r, {**lab.env, "GIT_CONFIG_PARAMETERS": "'filter.clean.clean'='mark-clean'"})
        return _problem(reason and "filter.clean.clean" in reason and "mark-clean" not in reason, reason)

    def odd_names():
        env = inert(r, lab.env).env
        n = int(env["GIT_CONFIG_COUNT"])
        got = [(env["GIT_CONFIG_KEY_%d" % i], env["GIT_CONFIG_VALUE_%d" % i]) for i in range(n)]
        return _problem(got.count(("filter.we ird=x.process", "")) == 1
                        and got.count(("filter.we ird=x.required", "false")) == 1 and len(dict(got)) == n, got)

    def no_keys():
        return _problem("GIT_CONFIG_COUNT" not in inert(clean, lab.env).env)

    def config_unreadable():
        # git quotes the second one's value, and leaves in it a control character that is not an ASCII one.
        for config in (b"[core\n", b"[core]\n\tbare = \x9b31m\n"):
            lab.put("broken/.git/config", config)
            reason, got = _raises(broken, lab.env), lab.cli("-C", broken, "log")
            if not (reason and reason.isprintable() and got.returncode == 125
                    and re.fullmatch(rb"git-read: not run \([ -~]*\)\n", got.stderr)):
                return _problem(False, reason, got)
        return None

    def git_not_answering():
        reasons = (_raises(clean, {**lab.env, "PATH": lab.path("holder")}), _raises(clean, lab.env, timeout=0),
                   _raises(clean, {**lab.env, "GIT_CONFIG_COUNT": "many"}))
        return _problem(all(reasons), reasons)

    # A git before 2.31, which reads no GIT_CONFIG_COUNT.
    lab.program("old/git", "unset GIT_CONFIG_COUNT\nexec '%s' \"$@\"" % shutil.which("git", path=lab.env["PATH"]))
    old = {**lab.env, "PATH": lab.path("old") + os.pathsep + lab.env["PATH"]}

    def old_git_refused():
        lab.before("r")
        reason, got = _raises(r, old), lab.cli("-C", r, "status", env=old)
        return _problem(reason and "git version " in reason and got.returncode == 125 and not lab.marks(),
                        reason, got, lab.marks())

    def old_git_runs():
        got = run(inert(clean, old), "log", "-1", capture_output=True), lab.cli("-C", clean, "log", "-1", env=old)
        return _problem(all(g.returncode == 0 and g.stdout for g in got), got)

    def filtered_paths():
        read = inert(r, lab.env)
        got = filtered(read, ["process.txt", "lost.txt", covered, uncovered, "absent.txt"])
        none = filtered(read, []) + filtered(Inert(lab.path("absent"), lab.env, frozenset()), [covered])
        # A path outside the repository, and an answer in another form: each is NotRun, never "no filter".
        lab.program("form/git", "echo 'clean.txt: filter: clean'")
        answered = []
        for asked, path in ((read, outside), (Inert(r, {**lab.env, "PATH": lab.path("form")}, read.drivers), covered)):
            try:
                answered.append(filtered(asked, [path]))
            except NotRun:
                pass
        return _problem(got == ["process.txt", covered] and none == answered == [], got, none, answered)

    def repo_held_absolute():
        """A read made from another directory, where the relative name it was built with leads to the hostile clone; and
        a name that goes through a link's `..`, which git follows and a path folded by its spelling does not."""
        os.makedirs(lab.path("elsewhere/deep"))
        os.symlink(r, lab.path("elsewhere/clean"))
        os.symlink(lab.path("elsewhere/deep"), lab.path("way"))
        with contextlib.chdir(lab.tmp):
            reads = inert("clean", lab.env), inert("way/../clean", lab.env)
        lab.before("r")
        tops = []
        for read in reads:
            run(read, "diff", "--quiet", cwd=lab.path("elsewhere"), capture_output=True)
            top = run(read, "rev-parse", "--show-toplevel", cwd=lab.path("elsewhere"), capture_output=True)
            tops.append(os.fsdecode(top.stdout).strip())
        os.mkdir(lab.path("gone"))
        with contextlib.chdir(lab.path("gone")):
            os.rmdir(lab.path("gone"))
            reasons = _raises("clean", lab.env), _raises(clean, lab.env)
        return _problem(tops == [clean, r] and not lab.marks() and reasons[0] and reasons[1] is None,
                        tops, lab.marks(), reasons)

    def module_by_path():
        """Loaded as a script under `python3 -I` loads it; a read then takes nothing of that script's stdin."""
        script = ("import importlib.util as u, sys; s = u.spec_from_file_location('git_read', sys.argv[1]);"
                  " m = u.module_from_spec(s); s.loader.exec_module(m);"
                  " m.run(m.inert(sys.argv[2]), 'cat-file', '--batch-check', check=True)")
        got = lab.start([sys.executable, "-I", "-c", script, os.path.abspath(__file__), clean], input=b"HEAD\n")
        return _problem((got.returncode, got.stdout, got.stderr) == (0, b"", b""), got)

    def cli_hash_object():
        lab.before("r")
        for args, want in (
                ((covered,), 125), (("--", covered), 125), (("--path=" + covered, "--stdin"), 125),
                (("--path", covered, "--stdin"), 125), (("--pat=" + covered, "--stdin"), 125),
                # --no-filters as an operand or as a value is no option
                (("--", "--no-filters", covered), 125), (("--path", covered, "--", "--no-filters"), 125),
                (("-ttree", "-wtblob", covered), 125),
                ((uncovered,), 0), (("--no-filters", covered), 0), (("--stdin",), 0), (("-t", "blob", "--stdin"), 0),
                (("-t", "tree", "/dev/null"), 0), (("--path=" + uncovered, "--", outside), 0)):
            got = lab.cli("-C", r, "hash-object", *args)
            ok = re.fullmatch(an_id, got.stdout) if want == 0 else (
                got.stderr == b'git-read: unreadable (a filter driver applies): "clean.txt"\n')
            if got.returncode != want or not ok or lab.marks():
                return _problem(False, args, got, lab.marks())
        got = lab.cli("-C", clean, "hash-object", outside)
        return _problem(got.returncode == 0 and re.fullmatch(an_id, got.stdout), got)

    def cli_refused():
        lab.before("r")
        in_r = [("status", "--ignore-submodules=none"), ("status", "--ignore-s=untracked"),
                ("status", "--no-ignore-submodules"), ("status", "--no-ignore-s"),  # status's flag, taken back
                ("diff", "--ignore-submodules=none"), ("status", "--verbose"), ("status", "--verb"), ("status", "-v"),
                ("status", "-sv"), ("diff", "--submodule=diff"), ("log", "--submod=diff"),
                ("diff", "--ext-diff"), ("diff-tree", "--ext-d", "HEAD"),
                ("diff", "--textconv"), ("grep", "--textc", "x"),
                ("cat-file", "--textconv", "HEAD:textconv.txt"), ("cat-file", "--text", "HEAD:textconv.txt"),
                ("cat-file", "--t", "HEAD:textconv.txt"), ("cat-file", "--filters", "HEAD:smudge.txt"),
                ("cat-file", "--filter", "HEAD:smudge.txt"), ("cat-file", "--filt", "HEAD:smudge.txt"),
                ("hash-object", "--stdin-paths"), ("hash-object", "--stdin-p"),
                # what takes hash-object's --no-filters or --path back
                ("hash-object", "--no-filters", "--filters", covered),
                ("hash-object", "--no-filters", "--no-no-filters", covered),
                ("hash-object", "--path=" + uncovered, "--no-path", covered),
                ("ls-files", "--help"), ("ls-files", "--hel"),
                ("log", "--decorate-refs", "--", "--textconv", "-p"),  # the -- is an option's value
                *((sub,) for sub in ("commit", "config", "update-index", "fetch", "symbolic-ref", "reflog"))]
        for args in ((), ("status",), ("-C", r), *(("-C", r, *a) for a in in_r)):
            got = lab.cli(*args)
            if got.returncode != 125 or not got.stderr.startswith(b"git-read: usage: ") or lab.marks():
                return _problem(False, args, got, lab.marks())
        return None

    def cli_accepted():
        lab.put("order", b"plain.txt\n")
        for args in (("ls-files", "--", "./--textconv"), ("grep", "%GOPATH%"), ("diff", "--text"),
                     ("rev-list", "--objects", "--filter=blob:none", "HEAD"), ("status", "--ignore-submodules=all"),
                     ("grep", "-v", "x"), ("log", "-p", "-O" + lab.path("order")),
                     ("grep", "-e--help"), ("log", "-S--textconv"), ("log", "--grep=--help")):  # a value, attached
            got, plain = lab.cli("-C", clean, *args), lab.git("clean", *args, check=False)
            if got.returncode == 125 or (got.returncode, got.stdout) != (plain.returncode, plain.stdout):
                return _problem(False, args, got, plain)
        return None

    def cli_becomes_git():
        absent = lab.cli("-C", clean, "grep", "no-such-word-here")
        blob = lab.id("clean", "HEAD:plain.txt")
        piped = lab.cli("-C", clean, "cat-file", "--batch-check", input=blob.encode() + b"\n")
        # SIGPIPE ends git as it would in the caller's own shell, though Python starts with it ignored.
        lab.program("pipe/git", "case \"$*\" in *' log '*) kill -PIPE $$; echo survived;; *) exec '%s' \"$@\";; esac"
                    % shutil.which("git", path=lab.env["PATH"]))
        ended = lab.cli("-C", clean, "log", env={**lab.env, "PATH": lab.path("pipe") + os.pathsep + lab.env["PATH"]})
        return _problem(absent.returncode == 1 and piped.stdout == b"%s blob 4\n" % blob.encode()
                        and ended.returncode == -signal.SIGPIPE and not ended.stdout, absent, piped, ended)

    cases = [(f.__name__, "", f) for f in (
        settings_ahead, starts_on_python_3_9, plain_answers, index_unwritten, index_written_by_diff, env_set,
        caller_count_kept, caller_parameters_refused, odd_names, no_keys, config_unreadable, git_not_answering,
        old_git_refused, old_git_runs, repo_held_absolute, module_by_path, cli_hash_object, cli_refused, cli_accepted,
        cli_becomes_git)]
    return cases + [("filtered", "", filtered_paths),
                    ("two_codes_one_character", "no zh_TW locale here" if no_big5 else "", two_codes_one_character)]


def selftest() -> int:
    done, failed, skipped = 0, 0, 0
    with tempfile.TemporaryDirectory(prefix="git-read-") as tmp:
        lab = _Lab(os.path.realpath(tmp))
        cases = [("%s.%s" % (v.name, how), v.skip, lambda v=v, how=how: _vector_case(lab, v, how))
                 for v in lab.vectors() for how in ("plain", "inert", "cli") if how != "cli" or v.cli]
        cases += _other_cases(lab)
        for name, skip, test in cases:
            done += 1
            if skip:
                skipped += 1
                print("SKIP %s: %s" % (name, skip))
                continue
            try:
                problem = test()
            except Exception as e:  # a case that cannot finish is a failure of that case alone
                problem = "%s: %s" % (type(e).__name__, e)
            failed += bool(problem)
            print("FAIL %s: %s" % (name, problem) if problem else "ok " + name)
    print("SELFTEST FAIL (%d of %d cases)" % (failed, done) if failed
          else "SELFTEST PASS (%d cases, %d skipped)" % (done, skipped))
    return 1 if failed else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    sys.exit(main(sys.argv[1:]))
