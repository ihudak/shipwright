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
      after the caller's own; every other one is kept, GIT_INDEX_FILE among them. Where core.worktree, or a GIT_DIR or
      GIT_WORK_TREE of the caller's, says where the work tree is, both variables name what git finds. Raises NotRun.
  Inert: repo (an absolute path, a relative one being taken from the working directory at that moment), env, drivers
      (the filter drivers the configuration gives a clean, a smudge or a process)
  run(read, sub, *args, settings=(), **kw)
      subprocess.run of the read, its stdin empty unless `kw` gives one. `settings` are the git options it needs ahead
      of its subcommand: ("-c", "core.quotePath=false"), or ("--literal-pathspecs",). Where one sets a key FIXED sets,
      FIXED wins. A git option as `sub` is a ValueError.
  argv(read, sub, *args, settings=())  the same read's command line, to run under read.env
  flags(sub)                           what that command line adds after `sub`
  filtered(read, paths, timeout=None)  those of the paths a driver in read.drivers applies to. Raises NotRun.
  changes(read, *pathspecs, untracked=None, timeout=None)  what a plain status lists there, as ([(XY, paths)], the paths
      FILTERED is true of), a submodule changed inside among it. Raises NotRun.
  FILTERED                             what to say beside each of those paths
  inside(read, paths, untracked=None, timeout=None)  {path: id} for each path changes() lists that is a submodule, under the
      same `untracked`: another id is another state of what it holds uncommitted, which its one record does not tell. It
      ends in "?" where FILTERED is true of a file in it. Raises NotRun.
  FIXED, ENV                           what every read carries
  NotRun                               no inert read can be made; str() is the reason, one printable line
A script's own arguments and settings are not checked. --ext-diff, --textconv and the others the command refuses run the
program, and so does a setting that gives a filter, a merge driver or a hook one. A -C or a --git-dir among the settings
can read another repository, while the filters, merge drivers and hooks switched off are this one's.

The command makes one of the reads in _READS and becomes git, so its output, exit code and signals are git's own, and so
are git's messages: where the configuration holds a value git cannot read, one can quote it, a URL's credential
included. A line that begins `git-read:` quotes none. A name is printed as the next call has to spell it, one outside
ASCII as it stands, whatever core.quotePath says; without -z, one that holds a ", a \\ or a control character still comes
in double quotes, escaped. The module leaves core.quotePath to its caller.

It refuses an argument that would switch a program back on or write a file, wherever it stands: --help, --ext-diff,
--textconv, --filters, --output, --submodule=diff, --ignore-submodules=<other than all or dirty>, --no-ignore-submodules,
on status -v and on grep -O and --open-files-in-pager, each by any abbreviation. A path so named is written ./--textconv, and a value to search for is attached to its option: grep
-e--help, log -S--textconv, log --grep=--help. hash-object takes -t, -w, --stdin, --path, --no-filters and --literally,
and no other option; where a filter applies to the path it is not run, since the id without the filter is not the one
git records.

One more read is the module's changes(), as a list to read:
  git-read.py -C <repo> changes [--untracked-files=no|normal|all] [--] [<pathspec>...]
      One line for each entry of a plain `status --porcelain`, a submodule changed inside among them, the untracked files
      last; nothing where there is none:
        XY "<path>"                 the two status letters, and the path from the work tree's top level as a JSON string
        XY "<old>" -> "<new>"       in UTF-8, so that no name reads as two; a renamed or copied file has both
      and after the path, on a line that is in doubt:  (in doubt: <what FILTERED says>)
      Without --untracked-files, status.showUntrackedFiles decides, as for a plain status. Exit 0 where it was read.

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
    And an ignore or attributes file that is not in the work tree and was never fetched is passed over, with no error on
    git 2.56: an ignored file is then listed as new.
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
    changes(), and the command's `changes`, give a status that is right in each of these three, or say that they made
    none: only a file written again under a driver that changes content is still listed, and named as in doubt. One
    stored before the driver covered it, which a plain status lists once it is touched, is not listed.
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

What stays outside: a program the caller itself names (a git on PATH, and grep -O<pager> through the module), and git's own programs, which
run under the same settings (git describe for %(describe), git submodule for status.submoduleSummary). A program git
learns to run later is added here, with its row in _Lab.vectors().

Standard library only, Python 3.11 or newer. `python3 git-read.py --selftest` builds hostile repositories in a temporary
directory and checks that each program runs under plain git and not under the inert read.
"""
import ast
import contextlib
import hashlib
import json
import os
import pty
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Callable, NamedTuple

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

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
    keys = _answer(read, "config", "-z", "--name-only", "--list", timeout=timeout).split("\0")
    # With the work tree set by the configuration or by the caller, a read can begin in one folder and go on in another,
    # and there find another repository, or spell this one's folder otherwise and so meet an includeIf the listing did
    # not. Named here, both are the ones listed, for each read. No other read is given the names: with GIT_DIR absolute,
    # git no longer tries an includeIf against the folder as the shell spells it, through a symbolic link.
    if "core.worktree" in keys or base.get("GIT_DIR") or base.get("GIT_WORK_TREE"):
        named = {}
        for name, flag in (("GIT_DIR", "--absolute-git-dir"), ("GIT_WORK_TREE", "--show-toplevel")):
            with contextlib.suppress(NotRun):  # no repository, or no work tree
                named[name] = _answer(read, "rev-parse", flag, timeout=timeout).removesuffix("\n")
        base.update(named)  # both read before either is set: `read` runs under this same environment
    for key in keys:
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
            raise NotRun(_line("%s did not take the override of %s: update git to 2.31 or newer" % (version.strip(), key)))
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
    _here(read, ".gitattributes", timeout, paths)
    # On stdin, since a work tree can hold more paths than an argument list takes.
    listed = b"".join(os.fsencode(path) + b"\0" for path in paths)
    fields = _answer(read, "check-attr", "-z", "--stdin", "filter", input=listed, timeout=timeout).split("\0")
    # <path> NUL filter NUL <value> NUL for each path, read by position: git may spell the path another way.
    if len(fields) != 3 * len(paths) + 1 or fields[1::3] != ["filter"] * len(paths):
        raise NotRun("git check-attr did not answer for each path")
    return [path for path, value in zip(paths, fields[2::3]) if value in read.drivers]


FILTERED = "a filter driver applies to it and was not run, so it can read as changed though its content did not change"


def changes(read: Inert, *pathspecs: str, untracked: "str | None" = None,
            timeout: "float | None" = None) -> tuple[list[tuple[str, list[str]]], set[str]]:
    """What a plain `status --porcelain` lists under the pathspecs, and which of it is in doubt: ([(XY, paths)], the
    paths FILTERED is true of). A rename's or a copy's paths are the new one and the old one; each is spelled from the
    work tree's top level. `untracked` is an --untracked-files value. Two answers an inert status alone gives otherwise
    are put right: a submodule changed inside has its M, each submodule being asked under an inert read of its own, by
    the `ignore` setting git would hold to; and a file a driver applies to has one only where it has been written since
    git last looked at it, as the times and the size in the index say, or has another mode than the index holds. In the
    first case it is in doubt, as is a submodule in which nothing else changed. NotRun where git makes no status here, where one of the submodules cannot be read, and where an
    ignore file, or with a driver defined an attributes file, is neither here nor fetched."""
    top = Inert(_answer(read, "rev-parse", "--show-toplevel", timeout=timeout).removesuffix("\n"), read.env, read.drivers)
    if not pathspecs:
        read = top  # ls-files, unlike status, lists the folder it is run in
    form = () if untracked is None else ("--untracked-files=" + untracked,)
    fields = iter(_answer(read, "status", "--porcelain", "-z", *form, "--", *pathspecs, timeout=timeout).split("\0"))
    records = [[f[:2], [f[3:]] + ([next(fields)] if "R" in f[:2] or "C" in f[:2] else [])] for f in fields if f]
    if untracked != "no":
        _here(top, ".gitignore", timeout)
    doubt = set(filtered(top, [paths[0] for xy, paths in records if xy[1] == "M"], timeout))
    doubt -= _other_mode(read, pathspecs, timeout) if doubt else set()
    hidden, inside = _submodules(read, top, pathspecs, untracked, timeout)
    unchanged = hidden | (_unwritten(read, top.repo, pathspecs, timeout) & doubt if doubt else set())
    doubt -= unchanged
    for record in records:
        if record[0][1] == "M" and record[1][0] in unchanged or record[0][1] == "D" and record[1][0] in hidden:
            record[0] = record[0][0] + " "
    records = [record for record in records if record[0] != "  "]
    for path, unsure in inside:
        record = next((r for r in records if r[1][0] == path), None)
        if record is None:
            records.append([" M", [path]])
        elif record[0][1] == " ":
            record[0] = record[0][0] + "M"
        else:
            continue  # at another commit: listed for certain
        doubt |= {path} if unsure else set()
    return [(xy, paths) for xy, paths in records], doubt


def _here(read, name, timeout, paths=None):
    """NotRun where the index holds a file of this name that is not in the work tree and whose content the clone has not
    fetched: git reads its rules from the index then, and passes over what it cannot read without a word. They are for
    what its folder holds, so it matters only above one of the paths or, where none are given, in a folder that stands
    in the work tree: a sparse checkout leaves out most of a large repository's."""
    read = Inert(read.repo, {k: v for k, v in read.env.items() if not k.endswith("_PATHSPECS")}, read.drivers)
    entries = _answer(read, "ls-files", "-s", "-z", "--", ":(top,glob)**/" + name, timeout=timeout).split("\0")
    base, above = os.path.realpath(read.repo), set()
    for path in paths or ():
        folder = os.path.dirname(os.path.normpath(os.path.join(base, path)))
        while folder not in above:
            above.add(folder)
            folder = os.path.dirname(folder)
    ids = {}
    for head, _, path in (entry.partition("\t") for entry in entries if entry):
        folder = os.path.dirname(os.path.normpath(os.path.join(base, path)))
        if (os.path.isdir(folder) if paths is None else folder in above) and not os.path.lexists(os.path.join(read.repo, path)):
            ids[path] = head.split(" ")[1]
    said = _answer(read, "cat-file", "--batch-check", timeout=timeout, input="\n".join(ids.values()).encode()) if ids else ""
    lost = [path for path, line in zip(ids, said.split("\n")) if line.endswith(" missing")]
    if lost:
        raise NotRun(_line("this partial clone has not fetched %s, whose rules apply to files here: check that file out, "
                           "or have git show it, and start again" % lost[0]))


def _other_mode(read, pathspecs, timeout):
    """The files whose mode is not the index's, as git compares it (core.fileMode): changed, whatever a filter makes of
    their content."""
    fields = _answer(read, "diff-files", "--raw", "--no-renames", "-z", "--", *pathspecs, timeout=timeout).split("\0")
    return {path for head, path in zip(fields[::2], fields[1::2]) if head[1:7] != head[8:14]}


def _unwritten(read, top, pathspecs, timeout):
    """The files whose times and size are those the index holds: not written since git last found them unchanged. git
    itself looks at such a file again where the index was written in the same second. Where a time has no fraction of a
    second the file system may keep none, and could not tell a write in that second: such a file is not named."""
    listed = _answer(read, "ls-files", "--debug", "-z", "--full-name", "--", *pathspecs, timeout=timeout)
    out = set()
    # A form git does not promise: read any other way, it settles nothing, and the file stays listed.
    for m in re.finditer(r"([^\0]+)\0  ctime: (\d+):(\d+)\n  mtime: (\d+):(\d+)\n  dev: .*\n  uid: .*\n  size: (\d+)\t.*\n", listed):
        path, *held = m.groups()
        try:
            st = os.lstat(os.path.join(top, path))
        except OSError:
            continue
        if st.st_mtime_ns % 10**9 and [int(n) for n in held] == [*divmod(st.st_ctime_ns, 10**9), *divmod(st.st_mtime_ns, 10**9), st.st_size]:
            out.add(path)
    return out


def _submodules(read, top, pathspecs, untracked, timeout):
    """Of the submodules under the pathspecs: ({those the settings hide altogether, at another commit or gone}, [(path,
    whether each change in it is in doubt) for each that has a change inside])."""
    entries = _answer(read, "ls-files", "-s", "-v", "-z", "--full-name", "--", *pathspecs, timeout=timeout).split("\0")
    # H: not one marked for git to pass over, as assume-unchanged and skip-worktree do.
    paths = [entry.partition("\t")[2] for entry in entries if entry.startswith("H 160000 ")]
    if not paths:
        return set(), []
    ignore, shown = _ignore_settings(top, timeout)
    inside = []
    for path, sub, env, new in _asked(top, paths, untracked, ignore, shown, timeout):
        with _in_submodule(path):
            records, doubt = changes(inert(sub, env, timeout), timeout=timeout, untracked=None if new else "no")
        if records:
            inside.append((path, all(xy == " M" and inner[0] in doubt for xy, inner in records)))
    return {path for path in paths if ignore.get(path, ignore.get(None)) == "all"}, inside


def _asked(top, paths, untracked, ignore, shown, timeout):
    """Of the submodules at these paths, each whose own status git's looks at: (path, where it stands, the environment a
    read of it takes, whether its untracked files count)."""
    without = (untracked or shown).lower() in ("", "no", "false", "off", "0")
    # As git runs its own status there: none of what names this repository, all of the settings, and no search for the
    # repository, which could end at another one or ask who owns it.
    local = set(_answer(top, "rev-parse", "--local-env-vars", timeout=timeout).split())
    env = {k: v for k, v in top.env.items() if k not in local or k in ("GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT")}
    env["GIT_DIR"] = ".git"
    for path in paths:
        sub, setting = os.path.join(top.repo, path), ignore.get(path, ignore.get(None))
        # Through a symbolic link it is no submodule, and could be this repository again.
        if setting not in ("dirty", "all") and os.path.exists(os.path.join(sub, ".git")) \
                and os.path.realpath(sub) == os.path.join(os.path.realpath(top.repo), path):
            yield path, sub, env, not (setting == "untracked" or without and path not in ignore)


@contextlib.contextmanager
def _in_submodule(path):
    """A NotRun of a read made in the submodule at `path` names it."""
    try:
        yield
    except NotRun as e:
        raise NotRun(_line("in the submodule %s: %s" % (path, e))) from None


def inside(read: Inert, paths: Sequence[str], untracked: "str | None" = None, timeout: "float | None" = None) -> dict[str, str]:
    """For each of the paths, spelled as changes() spells them, that is a submodule git's status looks into: one id for
    the commit it stands at, what its index holds otherwise than that commit, what changes() lists in it, every untracked
    file by itself, and what each of those files holds, a submodule of its own by its id. `untracked` is the value the
    paths were listed under. The ids of two reads differ where any of that changed in between, which the submodule's one
    record shows only the first time; an id ends in "?" where one of those files is in doubt, listed perhaps only since
    it was written again. NotRun as changes()."""
    top = Inert(_answer(read, "rev-parse", "--show-toplevel", timeout=timeout).removesuffix("\n"), read.env, read.drivers)
    folders = [p for p in paths if os.path.lexists(os.path.join(top.repo, p, ".git"))]
    if not folders:
        return {}
    listed = _answer(top, "ls-files", "-s", "-z", "--", *(":(top,literal)" + p.rstrip("/") for p in folders), timeout=timeout)
    links = [entry.partition("\t")[2] for entry in listed.split("\0") if entry.startswith("160000 ")]
    out = {}
    for path, sub, env, new in _asked(top, links, untracked, *_ignore_settings(top, timeout), timeout) if links else ():
        with _in_submodule(path):
            own = inert(sub, env, timeout)
            how = "all" if new else "no"
            records, doubt = changes(own, timeout=timeout, untracked=how)
            below = inside(own, [p for _, both in records for p in both], how if untracked else None, timeout)
            base = _answer(own, "rev-parse", "--show-toplevel", timeout=timeout).removesuffix("\n")
        head = run(own, "rev-parse", "-q", "--verify", "HEAD", capture_output=True, timeout=timeout).stdout  # b"" with no commit
        index = run(own, *(("diff-index", "--cached", "--raw", "-z", "--no-abbrev", "HEAD") if head else ("ls-files", "-s", "-z")),
                    capture_output=True, timeout=timeout).stdout
        told = [head, index, [(xy, [(p, below.get(p) or _held(os.path.join(base, p))) for p in both]) for xy, both in records]]
        out[path] = hashlib.sha256(ascii(told).encode()).hexdigest() + "?" * bool(doubt or any(v.endswith("?") for v in below.values()))
    return out


def _held(path):
    """What stands at `path`: a link's text, a file's hash, or what kind of thing it is."""
    try:
        if os.path.islink(path):
            return "link " + os.readlink(path)
        if not os.path.isfile(path):
            return "folder" if os.path.isdir(path) else "-"
        with open(path, "rb") as fh:
            h = hashlib.sha256()
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
            return h.hexdigest()
    except OSError:
        return "-"


def _ignore_settings(top, timeout):
    """({path: submodule.<name>.ignore} for each submodule .gitmodules or the configuration gives one, the
    configuration's winning, and {None: diff.ignoreSubmodules} for the others; status.showUntrackedFiles)"""
    named, default, shown, files = {}, None, "true", []
    if os.path.isfile(os.path.join(top.repo, ".gitmodules")):
        files = [("-f", ".gitmodules")]
    elif _answer(top, "ls-files", "--", ".gitmodules", timeout=timeout):
        files = [("--blob", ":.gitmodules")]
    for source in (*files, ()):
        for entry in _answer(top, "config", "-z", *source, "--list", timeout=timeout).split("\0"):
            key, given, value = entry.partition("\n")
            section, _, rest = key.partition(".")
            name, _, variable = rest.rpartition(".")
            if section == "submodule" and variable in ("path", "ignore"):
                named.setdefault(name, {})[variable] = value
            elif key == "diff.ignoresubmodules" and not source:
                default = value
            elif key == "status.showuntrackedfiles" and not source:
                shown = value if given else "true"
    return {None: default, **{s["path"]: s["ignore"] for s in named.values() if "path" in s and "ignore" in s}}, shown


def _answer(read, sub, *args, timeout, input=None):
    """What a git call this module makes for itself prints; NotRun where it does not exit 0, or where other bytes would
    read as the same text."""
    try:
        r = run(read, sub, *args, input=input, capture_output=True, timeout=timeout)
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
    """The first line of `text`, each character that does not print written as `?`, and each URL without what stands
    before its host. git quotes a value or a key it cannot read, and either can be a URL that holds a credential:
    remote.<url>.promisor, url.<base>.insteadOf. All from the first :// through the last @ goes, over the line breaks
    too, since a credential can hold any character."""
    return "".join(c if c.isprintable() else "?" for c in re.sub("://.*@", "://", text, flags=re.DOTALL).split("\n", 1)[0])


# --- the command -----------------------------------------------------------------------------

_READS = frozenset((
    "status", "diff", "diff-files", "diff-index", "diff-tree", "log", "show", "blame", "grep", "ls-files", "ls-tree",
    "check-attr", "check-ignore", "cat-file", "hash-object", "rev-parse", "rev-list", "merge-base", "for-each-ref",
    "show-ref", "merge-tree"))

# What switches a program back on, asks for the form a filter produces, or writes git's output to a file, and no setting holds.
_REFUSED = ("--help", "--ext-diff", "--textconv", "--filters", "--output")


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
        # Of a cluster of grep's short options, up to one that takes the rest as its value.
        if sub == "grep" and re.match("-[^-efABCmO]*O", arg):
            raise _Usage("grep takes no -O here: it runs the pager it names")
        if not arg.startswith("--") or arg == "--":
            continue
        # Two options of their own, each spelled as the start of a refused one.
        own = name == "--filter" and given or name == "--text" and sub != "cat-file"
        if (any(option.startswith(name) for option in _REFUSED) and not own
                or "--submodule".startswith(name) and value == "diff"
                or "--ignore-submodules".startswith(name) and given and value not in ("all", "dirty")
                or "--no-ignore-submodules".startswith(name)
                or sub == "status" and "--verbose".startswith(name)
                or sub == "grep" and "--open-files-in-pager".startswith(name)):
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


def _quoted(path):
    """The path as a JSON string, its bytes read as UTF-8 whatever the locale: each character that prints as it is, every
    other one escaped, a byte that is no UTF-8 as the surrogate Python gives it."""
    path = os.fsencode(path).decode("utf-8", "surrogateescape")
    return "".join(c if c.isprintable() else json.dumps(c)[1:-1] for c in json.dumps(path, ensure_ascii=False))


def _print_changes(repo, args):
    """The command's `changes`: changes() on standard output, a line an entry. All of it is read before any is printed."""
    untracked, pathspecs, rest = None, [], iter(args)
    for arg in rest:
        name, _, value = arg.partition("=")
        if arg == "--":
            pathspecs += rest
        elif not arg.startswith("-"):
            pathspecs.append(arg)
        elif name == "--untracked-files" and value in ("no", "normal", "all"):
            untracked = value
        else:
            raise _Usage("changes takes no %s here" % _line(arg))
    listed, doubt = changes(inert(repo), *pathspecs, untracked=untracked)
    # git's order: changes() has a submodule changed inside after the untracked files.
    listed.sort(key=lambda entry: (entry[0] == "??", os.fsencode(entry[1][0])))
    left = "".join("%s %s%s\n" % (xy, " -> ".join(map(_quoted, reversed(paths))),
                                              " (in doubt: %s)" % FILTERED if paths[0] in doubt else "") for xy, paths in listed).encode()
    try:
        while left:
            left = left[os.write(1, left):]
    except OSError as e:
        raise NotRun("standard output cannot be written: %s" % (e.strerror or e)) from None
    return 0


def main(args: list[str]) -> int:
    """The command: becomes the git read, or prints what `changes` asks for; NOT_READ, its reasons on stderr, where it does
    neither."""
    try:
        if len(args) < 3 or args[0] != "-C":
            raise _Usage("git-read.py -C <repo> <subcommand> [<arg>...]")
        repo, sub, rest = args[1], args[2], args[3:]
        if sub == "changes":
            return _print_changes(repo, rest)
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
            os.execvpe("git", argv(read, sub, *rest, settings=("-c", "core.quotePath=false")), read.env)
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
        r = self.start(["git", "-C", self.path(repo), "-c", "maintenance.auto=false", *args], **kw)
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

    def cli_names():
        """A name outside ASCII comes out as the next call has to spell it, whatever the configuration says: the listing's
        own line, put back into `show`, reads the file."""
        lab.git(lab.tmp, "init", "-q", "named")
        blob = lab.git("named", "hash-object", "-w", "--stdin", input=b"word\n").stdout.strip()
        # Into the index alone: a file system can store the name in another form.
        lab.git("named", "update-index", "--index-info", input=b"100644 %s\td/\xc3\xa9.txt\n100644 %s\td/a\\b.txt\n" % (blob, blob))
        lab.git("named", "commit", "-q", "-m", "all")
        lab.git("named", "config", "core.quotePath", "true")
        listed, hits = (lab.cli("-C", lab.path("named"), *asked).stdout for asked in (
            ("ls-tree", "-r", "--name-only", "HEAD"), ("grep", "-e", "word", "HEAD")))
        read = [lab.cli("-C", lab.path("named"), "show", os.fsdecode(b"HEAD:" + name)).stdout for name in listed.split(b"\n")[1:2]]
        return _problem((listed, hits, read) == (b'"d/a\\\\b.txt"\nd/\xc3\xa9.txt\n', b'HEAD:"d/a\\\\b.txt":word\nHEAD:d/\xc3\xa9.txt:word\n',
                                                 [b"word\n"]), listed, hits, read)

    big5 = {**lab.env, "LC_ALL": "zh_TW", "PYTHONUTF8": "0"}
    installed = "import locale; locale.setlocale(locale.LC_ALL, '')"
    no_big5 = lab.start([sys.executable, "-c", installed], env=big5).returncode

    def two_codes_one_character():
        """Where Python reads a driver's name as the text of another name, no read is made: its override would switch
        the other one off. Big5 has such names, and git takes any byte in one. Run by its path the script starts again in
        UTF-8 mode, which has none, and the read is made; under -X utf8=0, which it keeps, it is not."""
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
        asked = (os.path.abspath(__file__), "-C", lab.path("big5"), "status", "--porcelain")
        kept, got = (lab.start([sys.executable, *flags, *asked], env=big5) for flags in (("-X", "utf8=0"), ()))
        want = (0, b"") if same else (125, b"git-read: not run (what git config prints cannot be read back in this "
                                           b"locale's encoding)\n")
        return _problem(plain == ["odd-clean"] and not lab.marks() and (kept.returncode, kept.stderr) == want
                        and (got.returncode, got.stderr) == (0, b""), plain, same, kept, got, lab.marks())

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
        # More paths than an argument list takes, as untracked ones can be.
        many = filtered(read, ["untracked/%070d" % n for n in range(40000)] + [covered])
        return _problem(got == ["process.txt", covered] and none == answered == [] and many == [covered],
                        got, none, answered, many)

    def nested():
        """`nest`, a repository in a repository in a repository, each with a file and a filter for it, and two index
        entries that are no submodule here: one with no work tree, one through a link that leads back to `nest`."""
        shutil.rmtree(lab.path("nest"), ignore_errors=True)
        for root in ("nest/outer/inner", "nest/outer", "nest"):
            lab.git(lab.tmp, "init", "-q", root)
            lab.put(root + "/f.txt", b"one\n")
            lab.put(root + "/g.txt", b"one\n")
            if root == "nest":
                lab.put("nest/dir/f.txt", b"one\n")
                lab.put("nest/.gitmodules", b'[submodule "s"]\n\tpath = outer\n\turl = ./x\n')
            lab.commit(root, "one")
            lab.git(root, "config", "filter.sub.clean", "mark-sub-clean")
            lab.put(root + "/.git/info/attributes", b"f.txt filter=sub\n")
        os.symlink("..", lab.path("nest", "loop"))
        for path in ("gone", "loop/nest"):
            lab.git("nest", "update-index", "--add", "--cacheinfo", "160000,%s,%s" % (lab.id("nest", "HEAD"), path))
        lab.git("nest", "commit", "-q", "-m", "two")

    def plainly(repo, *args, env=None):
        """What a plain status lists there, in changes()' form."""
        raw = lab.git(repo, "--no-optional-locks", "status", "--porcelain", "-z", *args, env=env)
        fields = iter(raw.stdout.decode().split("\0"))
        return [(f[:2], [f[3:]] + ([next(fields)] if "R" in f[:2] else [])) for f in fields if f]

    def changes_in_submodules():
        nested()
        own = {**lab.env, "GIT_INDEX_FILE": lab.path("nest", ".git", "index")}  # the caller's, and no submodule's
        theirs = {**lab.env, "GIT_TEST_ASSUME_DIFFERENT_OWNER": "1", "GIT_CONFIG_COUNT": "1",
                  "GIT_CONFIG_KEY_0": "safe.directory", "GIT_CONFIG_VALUE_0": lab.path("nest")}
        tracked = {**lab.env, "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "status.showUntrackedFiles", "GIT_CONFIG_VALUE_0": "no"}
        outer, index = lab.path("nest", "outer"), ("update-index", "--skip-worktree")
        wrong, listed = [], 0
        for state, setup, env, spec in (
                ("clean", None, own, ()),
                ("a file edited in the inner one", lambda: lab.put("nest/outer/inner/g.txt", b"two\n"), own, ()),
                ("and hidden by .gitmodules", lambda: lab.git("nest", "config", "-f", ".gitmodules", "submodule.s.ignore", "dirty"), None, ()),
                ("the configuration's setting wins", lambda: lab.git("nest", "config", "submodule.s.ignore", "none"), None, ()),
                ("asked for alone", None, None, ("outer",)),
                ("not asked for", None, None, ("f.txt",)),
                ("with no .gitmodules in the work tree", lambda: (lab.git("nest", "config", "--unset", "submodule.s.ignore"), lab.git("nest", "add", ".gitmodules"),
                                                                  os.rename(lab.path("nest", ".gitmodules"), lab.path("kept"))), None, ()),
                ("and with it back", lambda: (os.rename(lab.path("kept"), lab.path("nest", ".gitmodules")), lab.git("nest", "reset", "-q"),
                                              lab.git("nest", "config", "submodule.s.ignore", "none")), None, ()),
                ("another owner's, the outermost named safe", None, theirs, ()),
                ("untracked ones passed over", lambda: (lab.git("nest", "config", "submodule.s.ignore", "untracked"),
                                                        lab.put("nest/outer/inner/g.txt", b"one\n"), lab.put("nest/outer/new", b"")), None, ()),
                ("a new file", lambda: lab.git("nest", "config", "submodule.s.ignore", "none"), None, ()),
                ("a new file, and a setting of the caller's that hides it", None, tracked, ()),
                ("a new file, hidden by the superproject's own setting", lambda: lab.git("nest", "config", "status.showUntrackedFiles", "no"), None, ()),
                ("and shown again", lambda: lab.git("nest", "config", "--unset", "status.showUntrackedFiles"), None, ()),
                ("a new file, and no setting for that submodule", lambda: lab.git("nest", "config", "--unset", "submodule.s.ignore"), None, ("outer",)),
                ("and no .gitmodules with one", lambda: lab.git("nest", "config", "-f", ".gitmodules", "--unset", "submodule.s.ignore"), None, ()),
                ("the same, hidden by the superproject's own setting", lambda: lab.git("nest", "config", "status.showUntrackedFiles",
                                                                                     "False" if lab.version >= (2, 56) else "no"), None, ()),
                ("diff.ignoreSubmodules", lambda: (lab.git("nest", "config", "--unset", "status.showUntrackedFiles"), lab.git("nest", "checkout", "--", ".gitmodules"),
                                                   lab.git("nest", "config", "diff.ignoreSubmodules", "dirty")), None, ()),
                ("at another commit, and a new file", lambda: (lab.git("nest", "config", "--unset", "diff.ignoreSubmodules"),
                                                               lab.git("nest/outer", "commit", "-q", "--allow-empty", "-m", "three")), None, ()),
                ("the same, and hidden altogether", lambda: lab.git("nest", "config", "diff.ignoreSubmodules", "all"), None, ()),
                ("that commit staged, and hidden", lambda: lab.git("nest", "add", "outer"), None, ()),
                ("and not hidden", lambda: lab.git("nest", "config", "--unset", "diff.ignoreSubmodules"), None, ()),
                ("moved", lambda: (lab.git("nest", "reset", "-q"), lab.git("nest", "mv", "outer", "outer2"),
                                   lab.git("nest", "mv", "outer2", "outer"), lab.git("nest", "add", "outer")), None, ()),
                ("marked to be passed over", lambda: (lab.git("nest", "reset", "-q"), lab.git("nest", *index, "outer")), None, ())):
            if setup:
                setup()
            want = plainly("nest", "--untracked-files=all", "--", *spec, env=env)
            lab.before("nest")
            got, doubt = changes(inert(lab.path("nest"), env or lab.env), *spec, untracked="all")
            listed += any("outer" in p for _, p in got)
            if sorted(got) != sorted(want) or doubt or lab.marks():
                wrong.append((state, got, doubt, want, lab.marks()))
            for asked in (None, "no"):  # with no flag, and with it
                flag = ["--untracked-files=" + asked] if asked else []
                plain = plainly("nest", *flag, "--", *spec, env=env)
                if sorted(changes(inert(lab.path("nest"), env or lab.env), *spec, untracked=asked)[0]) != sorted(plain):
                    wrong.append((state, "untracked=%s" % asked, plain))
            if not spec and changes(inert(lab.path("nest", "dir"), env or lab.env), untracked="all") != (got, doubt):
                wrong.append((state, "asked from a folder below"))
        os.rename(outer + "/.git", outer + "/was")
        lab.git("nest", "update-index", "--no-skip-worktree", "outer")
        os.symlink("nowhere", outer + "/.git")  # no repository: git's search would find `nest` again
        got, _ = changes(inert(lab.path("nest"), lab.env))
        os.remove(outer + "/.git")
        lab.put("nest/outer/.git", b"gitdir: nowhere\n")
        try:
            wrong.append(("a submodule whose repository is gone", changes(inert(lab.path("nest"), lab.env))))
        except NotRun as e:
            wrong += [] if str(e).startswith("in the submodule outer: ") else [str(e)]
        return _problem(not wrong and listed >= 7 and not any("outer" in p for _, p in got), wrong, listed, got)

    def inside_a_submodule():
        """The id is another one after each change in a submodule that had changes before, in one of its own too, and the
        same one where nothing changed, though the superproject's record is the same throughout; nothing runs."""
        nested()
        lab.put("nest/outer/inner/g.txt", b"two\n")
        lab.put("nest/outer/new/a", b"a\n")
        nest, outer = lab.path("nest"), lab.path("nest", "outer")

        def told(paths=("outer", "f.txt", "gone")):
            lab.before("nest")
            read = inert(nest, lab.env)
            return sorted(changes(read, untracked="all")[0]), inside(read, paths, "all"), lab.marks()
        records, first, ran = told()
        wrong = [] if set(first) == {"outer"} and not ran and told() == (records, first, []) else [(records, first, ran)]
        for state, change in (
                ("a file edited again", lambda: lab.put("nest/outer/inner/g.txt", b"three\n")),
                ("a second file in a new folder", lambda: lab.put("nest/outer/new/b", b"b\n")),
                ("a new file written again", lambda: lab.put("nest/outer/new/b", b"c\n")),
                ("a link in place of a file", lambda: (os.remove(outer + "/new/b"), os.symlink("a", outer + "/new/b"))),
                ("a link to elsewhere", lambda: (os.remove(outer + "/new/b"), os.symlink("../f.txt", outer + "/new/b"))),
                ("a change staged", lambda: lab.git("nest/outer", "add", "new/a")),
                ("a file staged and changed since", lambda: lab.put("nest/outer/new/a", b"a2\n")),
                ("another content of it staged, the file as it was", lambda: lab.git("nest/outer", "update-index", "--cacheinfo",
                                                                                    "100644,%s,new/a" % lab.id("nest/outer", "HEAD:g.txt"))),
                ("a commit made in it", lambda: lab.git("nest/outer", "commit", "-q", "-m", "a", "new/a"))):
            change()
            now, ids, ran = told()
            if now != records or ids == first or set(ids) != {"outer"} or ran:
                wrong.append((state, now, ids, ran))
            first = ids
        lab.git("nest", "config", "status.showUntrackedFiles", "no")
        lab.put("nest/outer/new/c", b"c\n")
        now, ids, ran = told()
        lab.git("nest", "config", "--unset", "status.showUntrackedFiles")
        if ids == first or ran or any(v.endswith("?") for v in ids.values()):
            wrong.append(("a new file, under the setting that hides one and a caller that lists it", ids, ran))
        lab.git("nest/outer/inner", "config", "filter.sub.clean", "tr a-z A-Z")
        os.utime(outer + "/inner/f.txt", (5, 5))
        lab.git("nest/outer/inner", "commit", "-q", "-m", "filtered", "f.txt")
        os.utime(outer + "/inner/f.txt", (6, 6))
        now, ids, ran = told()
        if not ids["outer"].endswith("?") or ran:
            wrong.append(("a file a filter covers written again in one of its own", ids, ran))
        other = lab.id("nest/outer", "HEAD:new/a")
        lab.git("nest/outer", "symbolic-ref", "HEAD", "refs/heads/none")  # no commit yet: the index as it is, not against one
        unborn = told()[1]
        lab.git("nest/outer", "update-index", "--cacheinfo", "100644,%s,f.txt" % other)
        if told()[1] == unborn:
            wrong.append(("another content staged, on a branch with no commit", unborn))
        lab.put("nest/other/.git/HEAD", b"ref: refs/heads/main\n")
        lab.git("nest", "config", "submodule.s.ignore", "dirty")
        if told()[1] or told(("other", "f.txt"))[1]:
            wrong.append(("one its setting hides, or a folder that is no submodule", told()[1], told(("other",))[1]))
        return _problem(not wrong, wrong)

    def changes_with_the_work_tree_elsewhere():
        """core.worktree sets the top level inside another repository, whose own configuration names a filter: the read
        is still of the repository asked about, as plain git's is, and runs nothing. So too for a submodule's."""
        for root in ("other", "moved", "holds/sub", "holds"):
            lab.git(lab.tmp, "init", "-q", root)
            lab.put(root + "/.gitattributes", b"*.txt filter=there\n")
            lab.put(root + "/f.txt", b"one\n")
            lab.commit(root, "one")
        lab.git("other", "config", "filter.there.clean", "mark-clean")
        lab.put("other/f.txt", b"two\n")
        lab.git("moved", "config", "core.worktree", lab.path("other"))
        lab.git("holds/sub", "config", "core.worktree", lab.path("other"))
        seen = []
        for root in ("other", "moved", "holds"):
            os.utime(lab.path("other/f.txt"), (len(seen) + 1,) * 2)  # written again, so git compares the contents
            lab.before(root)
            want = plainly(root)
            plain = lab.marks()
            lab.before(root)
            seen.append((root, changes(inert(lab.path(root), lab.env))[0] == want, want != [], plain, lab.marks()))
        return _problem(seen == [("other", True, True, ["clean"], []), ("moved", True, True, [], []), ("holds", True, True, [], [])], seen)

    def an_include_the_listing_misses():
        """core.worktree makes the work tree the git directory itself. A read goes there before it reads the
        configuration, and an includeIf matches that did not where `config --list` ran."""
        lab.git(lab.tmp, "init", "-q", "within")
        for text in (b"one\n", b"two\n"):
            lab.put("within/.git/.gitattributes", b"f.txt filter=in\n")
            lab.put("within/.git/f.txt", text)
            if text == b"one\n":
                lab.git("within/.git", "--git-dir=.", "--work-tree=.", "add", "-f", ".gitattributes", "f.txt")
        lab.git("within", "config", "includeIf.gitdir:.git/.path", "more")
        lab.git("within", "config", "-f", ".git/more", "filter.in.clean", "mark-clean")
        lab.git("within", "config", "core.worktree", ".")
        listed, ran, clock = b"filter.in" in lab.git("within", "config", "--list").stdout, [], 0
        for ask in (lambda: lab.git("within", "status"), lambda: run(inert(lab.path("within"), lab.env), "status", capture_output=True, check=True),
                    lambda: run(inert(lab.path("within"), lab.env), "diff-files", "-p", capture_output=True, check=True),
                    lambda: changes(inert(lab.path("within"), lab.env)), lambda: changes(inert(lab.path("within"), lab.env), ":(literal)."),
                    lambda: lab.cli("-C", lab.path("within"), "status")):
            clock += 1
            os.utime(lab.path("within/.git/f.txt"), (clock, clock))
            lab.marks() and os.remove(lab.marker)
            ask()
            ran.append(lab.marks())
        return _problem(not listed and ran == [["clean"], [], [], [], [], []], listed, ran)

    def a_moved_work_tree_answers_as_plain_git():
        """What naming the repository must not change: a user's own includeIf on a folder the shell reaches through a
        symbolic link, and a caller's relative GIT_DIR and GIT_WORK_TREE from a subfolder."""
        lab.git(lab.tmp, "init", "-q", "real/r")
        lab.put("real/r/d/f.txt", b"one\n")
        lab.commit("real/r", "one")
        lab.put("real/r/d/x.log", b"")
        os.symlink("real", lab.path("work"))
        lab.put("ignored", b"*.log\n")
        lab.put("more", b"[core]\n\texcludesFile = %s\n" % os.fsencode(lab.path("ignored")))
        lab.put("global", b'[includeIf "gitdir:%s/"]\n\tpath = more\n' % os.fsencode(lab.path("work")))
        link = {**lab.env, "GIT_CONFIG_GLOBAL": lab.path("global"), "PWD": lab.path("work/r")}
        lab.put("real/r/d/f.txt", b"two\n")
        given = {**lab.env, "GIT_DIR": "../.git", "GIT_WORK_TREE": ".."}
        seen = [(changes(inert(lab.path(at), env))[0], plainly(at, env=env)) for at, env in (("work/r", link), ("real/r", lab.env), ("real/r/d", given))]
        f, x = (" M", ["d/f.txt"]), ("??", ["d/x.log"])
        return _problem(seen == [([f], [f]), ([f, x], [f, x]), ([f, x], [f, x])], seen)

    def changes_under_a_filter():
        """A file the filter changes: git writes it in the second it writes the index, and plain git runs the filter to
        see that it holds nothing new. changes() lists it once it is written again, in doubt; a submodule holding only
        such a file is in doubt too, and one that holds another change as well is not."""
        lab.git(lab.tmp, "init", "-q", "lfs/sub")
        lab.git(lab.tmp, "init", "-q", "lfs")
        ahead = int(time.time()) + 1000.5
        for root in ("lfs/sub", "lfs"):
            lab.git(root, "config", "filter.up.clean", "tr a-z A-Z")
            lab.put(root + "/.git/info/attributes", b"*.bin filter=up\n")
            lab.put(root + "/a.bin", b"one\n")
            lab.put(root + "/f.txt", b"one\n")
            os.utime(lab.path(root, "a.bin"), (ahead, ahead))  # no older than the index, so git looks again
            lab.commit(root, "one")
        read = inert(lab.path("lfs"), lab.env)
        alone = run(read, "status", "--porcelain", capture_output=True).stdout
        seen = [changes(read)]
        for change in (lambda: os.utime(lab.path("lfs/sub/a.bin"), (1, 1)), lambda: lab.put("lfs/sub/f.txt", b"two\n"),
                       lambda: os.utime(lab.path("lfs/a.bin"), (1, 1))):
            change()
            seen.append(changes(read))
        sub, own = (" M", ["sub"]), (" M", ["a.bin"])
        # Another content, staged, a new one and none: each is certain, in the submodule too.
        lab.put("lfs/sub/f.txt", b"one\n")
        for name, rest in (("n.bin", None), ("sub/n.bin", None), ("s.bin", "add")):
            lab.put("lfs/" + name, b"new\n")
            if rest:
                lab.git("lfs", rest, name)
        os.remove(lab.path("lfs/a.bin"))
        certain = changes(read)
        want = [(" D", ["a.bin"]), ("??", ["n.bin"]), ("A ", ["s.bin"]), sub]
        return _problem(alone == b" M a.bin\n" and seen == [([], set()), ([sub], {"sub"}), ([sub], set()), ([own, sub], {"a.bin"})]
                        and (sorted(certain[0]), certain[1]) == (sorted(want), set()), alone, seen, certain)

    def changes_of_a_mode():
        """A file under a filter whose times and size are the index's and whose mode is not, as `git add --chmod` leaves
        one: changed, for certain, and not where git is told to pass over modes."""
        lab.git(lab.tmp, "init", "-q", "modes")
        lab.git("modes", "config", "filter.up.clean", "tr a-z A-Z")
        lab.put("modes/.git/info/attributes", b"*.bin filter=up\n")
        lab.put("modes/a.bin", b"one\n")
        lab.commit("modes", "one")
        os.chmod(lab.path("modes/a.bin"), 0o755)
        lab.git("modes", "add", "a.bin")
        lab.git("modes", "commit", "-q", "-m", "executable")
        lab.git("modes", "add", "--chmod=-x", "a.bin")
        got = [changes(inert(lab.path("modes"), lab.env))]
        lab.git("modes", "config", "core.fileMode", "false")
        got.append(changes(inert(lab.path("modes"), lab.env)))
        return _problem(got == [([("MM", ["a.bin"])], set()), ([("M ", ["a.bin"])], set())], got)

    def rules_never_fetched():
        """An ignore or an attributes file that is not in the work tree and was never fetched: git passes over it, so an
        ignored file would be listed as new, one it takes back from another's rule would not be listed, and a filtered
        one would not be known for one."""
        for name in (".gitignore", ".gitattributes", "x"):
            lab.put("rules/d/" + name, b"secret\n!keep.log\n*.bin filter=up\n")
        lab.git(lab.tmp, "init", "-q", "rules")
        lab.commit("rules", "one")
        lab.git("rules", "config", "uploadpack.allowFilter", "true")
        lab.git(lab.tmp, "clone", "-q", "--filter=blob:none", "--no-checkout", "file://" + lab.path("rules"), lab.path("sparse"))
        lab.git("sparse", "read-tree", "HEAD")
        lab.git("sparse", "update-index", "--skip-worktree", "d/.gitignore", "d/.gitattributes", "d/x")
        read, said = inert(lab.path("sparse"), {**lab.env, "GIT_LITERAL_PATHSPECS": "1"}), []
        lab.git("sparse", "config", "filter.up.clean", "cat")
        elsewhere = changes(read, untracked="all"), filtered(inert(lab.path("sparse"), lab.env), ["x", "e/y"])
        lab.git("sparse", "config", "--unset", "filter.up.clean")
        lab.put("sparse/.git/info/exclude", b"*.log\n")
        lab.put("sparse/d/keep.log", b"")
        try:
            said.append(changes(read, untracked="all"))
        except NotRun as e:
            said.append(str(e))
        lab.put("sparse/d/secret", b"")
        lab.git("sparse", "config", "filter.up.clean", "cat")
        for ask in (lambda: changes(read, untracked="all"), lambda: filtered(inert(lab.path("sparse"), lab.env), ["d/a.bin"])):
            try:
                said.append(ask())
            except NotRun as e:
                said.append(str(e))
        for name in (".gitignore", ".gitattributes"):
            lab.git("sparse", "cat-file", "blob", "HEAD:d/" + name)
        then = changes(read, untracked="all"), filtered(inert(lab.path("sparse"), lab.env), ["d/a.bin"])
        return _problem(elsewhere == (([], set()), []) and all(isinstance(s, str) for s in said) and then == (([("??", ["d/keep.log"])], set()), ["d/a.bin"]), elsewhere, said, then)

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
        got = lab.start([sys.executable, "-I", "-B", "-c", script, os.path.abspath(__file__), clean], input=b"HEAD\n")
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
        out = lab.path("written")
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
                # a file git would write its output to, and grep's pager
                *((sub, "--output=" + out, *rest) for sub, rest in (("diff", ()), ("log", ("-p",)), ("show", ("HEAD",)),
                  ("diff-tree", ("-p", "HEAD")), ("diff-index", ("-p", "HEAD")), ("diff-files", ("-p",)), ("blame", ("plain.txt",)))),
                ("diff", "--output", out), ("diff", "--outp=" + out), ("grep", "-Omark-pager", "x"), ("grep", "-inO", "x"),
                ("grep", "--open-files-in-pager=mark-pager", "x"), ("grep", "--open", "x"),
                ("log", "--decorate-refs", "--", "--textconv", "-p"),  # the -- is an option's value
                *((sub,) for sub in ("commit", "config", "update-index", "fetch", "symbolic-ref", "reflog"))]
        for args in ((), ("status",), ("-C", r), *(("-C", r, *a) for a in in_r)):
            got = lab.cli(*args)
            if got.returncode != 125 or not got.stderr.startswith(b"git-read: usage: ") or lab.marks() or os.path.exists(out):
                return _problem(False, args, got, lab.marks())
        return None

    def cli_accepted():
        lab.put("order", b"plain.txt\n")
        for args in (("ls-files", "--", "./--textconv"), ("grep", "%GOPATH%"), ("diff", "--text"),
                     ("rev-list", "--objects", "--filter=blob:none", "HEAD"), ("status", "--ignore-submodules=all"),
                     ("grep", "-v", "x"), ("log", "-p", "-O" + lab.path("order")),
                     ("grep", "-e--help"), ("log", "-S--textconv"), ("log", "--grep=--help"), ("grep", "-ieO"),
                     ("diff", "--output-indicator-new=>", "HEAD"), ("log", "--oneline")):  # a value, attached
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

    def told():
        """`told`: one entry of each kind, under names a list could be misread by, and a submodule changed inside. The
        name that is no UTF-8 stands in the index alone, which every file system lets it."""
        lab.git(lab.tmp, "init", "-q", "told/sub")
        lab.put("told/sub/f.txt", b"one\n")
        lab.commit("told/sub", "one")
        lab.git(lab.tmp, "init", "-q", "told")
        for name in ("plain.txt", 'a "quoted" one', "two\n M lines", "gone.txt", "from.txt", "\u00e9.txt", "a.bin"):
            lab.put("told/" + name, name.encode() * 9)
        lab.put("told/.git/info/attributes", b"*.bin filter=up\n")
        lab.git("told", "config", "filter.up.clean", "tr a-z A-Z")
        lab.commit("told", "one")
        lab.git("told", "config", "filter.up.clean", "mark-clean")
        lab.git("told", "mv", "from.txt", "to -> there.txt")
        for name in ("plain.txt", 'a "quoted" one', "two\n M lines", "\u00e9.txt", "sub/f.txt", "new/a.txt", "new/b.txt"):
            lab.put("told/" + name, b"changed\n")
        os.remove(lab.path("told/gone.txt"))
        blob = lab.git("told", "hash-object", "-w", "--stdin", input=b"x").stdout.strip()
        lab.git("told", "update-index", "--index-info", input=b"100644 %s\tbyte-\xff\n" % blob)

    def cli_changes():
        """The command's `changes` lists what a plain status lists, a line an entry, each line read back to the same
        letters and paths; runs no program; and prints nothing for a clean tree and nothing for one it cannot read."""
        told()
        utf8, wrong = {**lab.env, "LC_ALL": "C.UTF-8"}, []

        def back(line):
            decode, paths = json.JSONDecoder().raw_decode, []
            path, end = decode(line, 3)
            paths.append(path)
            if line[end:].startswith(" -> "):
                path, end = decode(line, end + 4)
                paths.insert(0, path)
            return (line[:2], paths), line[end:]

        def plain(*args):
            raw = lab.git("told", "--no-optional-locks", "-c", "filter.up.clean=tr a-z A-Z", "status", "--porcelain", "-z", *args)
            fields = iter(os.fsdecode(raw.stdout).split("\0"))
            return [(f[:2], [f[3:]] + ([next(fields)] if "R" in f[:2] else [])) for f in fields if f]

        whole, part = [(" M", ["a.bin"])], []
        for asked, unsure in (((), whole), (("--untracked-files=all",), whole), (("--untracked-files=no",), whole),
                              (("--untracked-files=normal", "--", "new", ":/plain.txt"), part), (("--untracked-files=all", "sub"), part),
                              (("--", "no-such-path"), part), (("a.bin",), whole)):
            want = plain(*asked)
            lab.before("told")
            got = lab.cli("-C", lab.path("told"), "changes", *asked, env=utf8)
            lines = [back(line) for line in os.fsdecode(got.stdout).split("\n")[:-1]]
            # Touched, the file under the filter is listed, in doubt; plain git runs the filter and does not list it.
            if (got.returncode, got.stderr) != (0, b"") or [line for line, rest in lines if not rest] != want or lab.marks() \
                    or [line for line, rest in lines if rest == " (in doubt: %s)" % FILTERED] != unsure or len(lines) != len(want + unsure):
                wrong.append((asked, got, want))
        # The list is UTF-8 whatever the locale, one that decodes no byte above 127 among them.
        ascii_ = {**lab.env, "LC_ALL": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}
        lists = [lab.cli("-C", lab.path("told"), "changes", env=env).stdout for env in (utf8, ascii_)]
        if lists[0] != lists[1] or b"\xc3\xa9" not in lists[0]:
            wrong.append(("another locale", lists))
        quiet = lab.cli("-C", clean, "changes", "--untracked-files=all")
        below = lab.cli("-C", lab.path("told/new"), "changes", "--untracked-files=no", env=utf8), lab.cli(
            "-C", lab.path("told"), "changes", "--untracked-files=no", env=utf8)
        full = [] if not os.path.exists("/dev/full") else [lab.start(
            ["sh", "-c", '"$@" > /dev/full', "sh", sys.executable, os.path.abspath(__file__), "-C", lab.path("told"), "changes"]).returncode]
        os.rename(lab.path("told/sub/.git"), lab.path("told/sub/was"))
        lab.put("told/sub/.git", b"gitdir: nowhere\n")
        for args in ((lab.path("told"), "changes"), (clean, "changes", ""), (lab.path("holder/laid-out"), "changes"), (lab.path("absent"), "changes"),
                     *((clean, "changes", option) for option in ("-z", "--porcelain", "--untracked-files", "--untracked-files=some", "-uno", "--ignored"))):
            got = lab.cli("-C", *args)
            if (got.returncode, got.stdout) != (125, b"") or not got.stderr.startswith(b"git-read: "):
                wrong.append((args, got))
        return _problem(not wrong and (quiet.returncode, quiet.stdout, quiet.stderr) == (0, b"", b"") and below[0].stdout == below[1].stdout != b""
                        and full in ([], [125]), wrong, quiet, below, full)

    def no_credential_in_a_reason():
        """git quotes the key or the value of a setting it cannot read. The reasons are the module's own, so they hold no
        credential; the messages of the git the command has become are git's."""
        url, seen = "https://user:s@cr et@example.invalid/r.git", []
        for config, held in (('[remote "%s"]\n\tpromisor = maybe\n', url), ("[core]\n\tbare = %s\n", url),
                             ("[core]\n\trepositoryFormatVersion = 0\n\tworktree = %s\n", url),
                             ('[core]\n\tbare = "%s"\n', url.replace("cr ", "cr\\n"))):  # with a line break in it
            lab.git(lab.tmp, "init", "-q", "odd-url")
            lab.put("odd-url/.git/config", (config % held).encode())
            seen.append(lab.cli("-C", lab.path("odd-url"), "changes"))
            shutil.rmtree(lab.path("odd-url"))
        return _problem(all(g.returncode == 125 and b"://example.invalid" in g.stderr and b"cr" not in g.stderr and b"user" not in g.stderr
                            for g in seen), seen)

    cases = [(f.__name__, "", f) for f in (
        settings_ahead, starts_on_python_3_9, plain_answers, index_unwritten, index_written_by_diff, env_set,
        caller_count_kept, caller_parameters_refused, odd_names, no_keys, config_unreadable, git_not_answering,
        old_git_refused, old_git_runs, repo_held_absolute, changes_in_submodules, inside_a_submodule,
        changes_with_the_work_tree_elsewhere, an_include_the_listing_misses, a_moved_work_tree_answers_as_plain_git,
        changes_under_a_filter, changes_of_a_mode,
        rules_never_fetched, module_by_path, cli_names, cli_hash_object, cli_refused, cli_accepted,
        cli_becomes_git, cli_changes, no_credential_in_a_reason)]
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
