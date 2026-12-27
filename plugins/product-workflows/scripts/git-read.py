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
  noted(read, doubt, untracked=None, timeout=None, content=None)  for the paths changes() has in doubt, what tells at a
      later look whether anything became of them. Raises NotRun.
  settled(read, was, untracked=None, timeout=None, content=None)  of those, by noted()'s answer, the ones that git has looked
      at since and found nothing in, so that they had no change then either. Raises NotRun.
  brings(read, commit, merge=False, timeout=None)  what a switch of the checkout to the commit, or with `merge` a merge of it,
      writes: {path: its mode there}. A merge is tried in a store of its own, so a conflict's second file and a file that goes
      along with a renamed folder count, and one of what HEAD holds already writes nothing. Raises NotRun.
  own_lost(read, paths, ends=None, index=None)  of what such a move writes, {path: Own} for each path where git would take
      away without a word what a repository of its own holds, a submodule's folder first of all. Raises NotRun.
  is_sparse(read), loose_in_sparse(read)  whether the checkout is a sparse one, and one that holds anything git does not track
  written_over(read, paths, index=None)  in a sparse checkout, of what such a move writes, {path: Own} for each file here that git does
      not track and would write over or take away without a word, as it does in no other. Raises NotRun.
  all_lost(read, paths, index=None)    the two together, less what lies in a folder that is named itself. Raises NotRun.
  less_refused(read, lost, index, plain=False)  of such an answer, what git takes and does not refuse by itself. Raises NotRun.
  put_back(read, commit, index=None, start=None)  what git takes away where it refuses a merge of the commit that is no fast-forward, {path: Own}:
      for a merge that somebody makes by hand, since a run makes none but with --ff-only. Raises NotRun.
  staged_lost(read, commit, paths)     what is staged that a switch or a fast-forward to the commit takes away, {path: Own}. Raises NotRun.
  taken_by(read, commit, merge=False, timeout=None, plain=False)  less_refused() of all_lost() of what brings() gives, and staged_lost().
      Raises NotRun, and of its kind MayTake where it cannot read what the commit holds, and something here could be lost.
  Own, HOLDS, INSTEAD, SPARSE, PUT_BACK, LEFT_OUT, STAGED  what own_lost() says of a path, and its words
  told(top, path, own, commit)         of such a path, for a person: why, and the command that brings to safety what stands there
  only_here(read, path)                what goes with the folder of one such repository, as a place in HOLDS, or None
  index_of(read, timeout=None), stands(root, path)  what the index says of each path, and what tells that one was written since
  links_out(folder, within=20.0, index=False)  ([the symbolic links below the folder that lead out of the repository it is in, or
      into a .git, by their paths from it], why there may be more, or "", whether those are links git does not track). The
      real path of each decides, so one that stays inside is not among them, whatever it is reached through, save one that
      leads to another folder of the repository where a link leads out; one that cannot be resolved counts as leading out.
      "." is the folder itself, where it is given through a link that leads out of a repository. The disk is asked and not
      git, so one git tracks, ignores or does not know, and one in a submodule or in another clone there, counts alike. Left
      out are those a Python environment holds to its interpreter, and all of them where the folder is in no repository. It
      ends after `within` seconds. With `index`, for a caller to whom links git tracks alone matter, it takes the whole
      repository, a path beside the folder opening with ../, and names of those that lead out the ones git tracks, here, in a
      submodule or in another clone, with each link by which one is met; the index of this repository and of its submodules
      it reads after that time all the same. Raises NotRun where the folder itself cannot be listed.
  past_end(read, wanted, ref=None, timeout=None)  of `wanted`, {path: [line number]}, {path: (how many lines it has, those numbers
      that are none of its lines)}, a path left out where each is one, and (None, them) where no file could be counted. The
      files are read in the work tree, or at `ref`. Raises NotRun where `ref` names nothing here.
  FIXED, ENV                           what every read carries
  NotRun                               no inert read can be made; str() is the reason, one printable line
  MayTake                              the NotRun of taken_by() alone, `what` naming what could be lost: submodule, sparse, staged or changed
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
      and after the path, on the line of a submodule that is changed inside or stands at another commit,
        (a submodule, which no stash reaches)
      and last, on a line that is in doubt:  (in doubt: <what FILTERED says>)
      Without --untracked-files, status.showUntrackedFiles decides, as for a plain status. Exit 0 where it was read.

Two more answer a question a caller has about names it did not choose:
  git-read.py -C <folder> links-out [--within=<seconds>]
      links_out(): `leads out: "<path>"`, a line for each, its path below <folder> as a JSON string, a name outside the class
      of addressing section 2 with each character that could carry a text escaped; the nearest first, those in a node_modules
      last. After twenty, `leads out: and <n> more, so follow no symbolic link at all below this folder`; and where the look
      is not complete, or ran out of its time, 20 seconds, `leads out: perhaps more, since the look <is not complete | ran out
      of time>, so follow ...`. With --within, for a caller to whom a link git tracks alone matters, the look takes the whole
      repository, a path beside <folder> opening with ../, names only those that git tracks, and each link too that leads to
      a folder where one of them does, and goes by the index of this repository and of each submodule where it is not
      complete; in that line's place stands `not all looked at, since the look <...>: links git does not track. ...`, save
      where an index could not be read. Nothing where there is none, as nearly always, so it can stand in any call beside
      another read.
  git-read.py -C <repo> past-end [<ref>] < <list>
      past_end(), of a list on standard input, `<number>[,<number>...] <path>` a line, the path as it stands, from <repo>, and
      a range `<number>-<number>` read as its two ends. So no name in it is ever part of a command. A line for each path with
      a number that is none of its lines, and nothing where there is none:
        "<path>": <number>, ... of <count> lines
        "<path>": not counted            no file there, or one this clone has not fetched
        "<line>": not understood         not of that form
      Both exit 0 where they were read.

And one stands right before a move of the checkout:
  git-read.py -C <repo> taken-by [--merge] <commit>
      taken_by(): nothing, and exit 0, where the switch to <commit>, or with --merge the merge of it, a fast-forward too, takes
      nothing of what a repository of its own holds here, and, in a sparse checkout, writes over nothing git does not track. Exit 1 where it would: for each path a line that says why the
      move must not be made, and beneath it the command that moves the work out of the repository, after which the move
      can be. git makes such a move without a word, and no option stops it.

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

Standard library only, Python 3.9 or newer. `python3 git-read.py --selftest` builds hostile repositories in a temporary
directory and checks that each program runs under plain git and not under the inert read.
"""
import ast
import collections
import contextlib
import errno
import hashlib
import io
import itertools
import json
import os
import pty
import re
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import unicodedata
from collections.abc import Iterable, Mapping, Sequence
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


class MayTake(NotRun):
    """taken_by() cannot read what the commit holds, and something stands here that the move could take: `what` is the first of "submodule",
    one with work in it, "sparse", files git does not track in a sparse checkout, "staged" and "changed", files that are."""

    def __init__(self, reason, what):
        super().__init__(_line(reason))
        self.what = what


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


MODULE = "a submodule, which no stash reaches"  # what the command's `changes` says behind a submodule's path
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
    return _changes(read, pathspecs, untracked, timeout)[:2]


def _changes(read, pathspecs, untracked, timeout):
    """changes(), and behind its two the submodules among the paths, those whose folder is not as the index has it."""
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
    modules, hidden, inside = _submodules(read, top, pathspecs, untracked, timeout)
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
    return [(xy, paths) for xy, paths in records], doubt, {paths[0] for xy, paths in records if "M" in xy and paths[0] in modules}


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
    """Of the submodules under the pathspecs: ({their paths}, {those the settings hide altogether, at another commit or gone},
    [(path, whether each change in it is in doubt) for each that has a change inside])."""
    entries = _answer(read, "ls-files", "-s", "-v", "-z", "--full-name", "--", *pathspecs, timeout=timeout).split("\0")
    # H: not one marked for git to pass over, as assume-unchanged and skip-worktree do.
    paths = [entry.partition("\t")[2] for entry in entries if entry.startswith("H 160000 ")]
    if not paths:
        return set(), set(), []
    ignore, shown = _ignore_settings(top, timeout)
    inside = []
    for path, sub, env, new in _asked(top, paths, untracked, ignore, shown, timeout):
        with _in_submodule(path):
            records, doubt = changes(inert(sub, env, timeout), timeout=timeout, untracked=None if new else "no")
        if records:
            inside.append((path, all(xy == " M" and inner[0] in doubt for xy, inner in records)))
    return set(paths), {path for path in paths if ignore.get(path, ignore.get(None)) == "all"}, inside


def _of_its_own(read, timeout):
    """The environment of `read` for one of a repository by its own .git: none of what names another repository, all of the
    settings."""
    local = set(_answer(read, "rev-parse", "--local-env-vars", timeout=timeout).split())
    env = {k: v for k, v in read.env.items() if k not in local or k in ("GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT")}
    return {**env, "GIT_DIR": ".git"}


def _asked(top, paths, untracked, ignore, shown, timeout):
    """Of the submodules at these paths, each whose own status git's looks at: (path, where it stands, the environment a
    read of it takes, whether its untracked files count)."""
    without = (untracked or shown).lower() in ("", "no", "false", "off", "0")
    # As git runs its own status there: none of what names this repository, all of the settings, and no search for the
    # repository, which could end at another one or ask who owns it.
    env = _of_its_own(top, timeout)
    for path in paths:
        sub, setting = os.path.join(top.repo, path), ignore.get(path, ignore.get(None))
        if setting not in ("dirty", "all") and _too_long(os.path.join(sub, ".git")):
            raise NotRun(_line("a submodule's path is longer than this system takes: %s" % path))
        # Through a symbolic link it is no submodule, and could be this repository again.
        if setting not in ("dirty", "all") and os.path.exists(os.path.join(sub, ".git")) \
                and os.path.realpath(sub) == os.path.join(os.path.realpath(top.repo), path):
            yield path, sub, env, not (setting == "untracked" or without and path not in ignore)


def _too_long(path):
    """Whether the system refuses the path for its length: whether something is there it does not say, and os.path says no."""
    try:
        os.lstat(path)
    except OSError as e:
        return e.errno == errno.ENAMETOOLONG
    return False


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


def _commit(read, timeout):
    """The commit HEAD names, or "" where it names none yet."""
    try:
        r = run(read, "rev-parse", "-q", "--verify", "HEAD", capture_output=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        raise NotRun("git did not say what HEAD names") from None
    if r.returncode > 1:
        raise NotRun("git could not say what HEAD names")
    return r.stdout.decode()


def _entries(top, paths, timeout):
    """{path: [what the index holds of it, behind the letter that says whether git is told to pass over it, what HEAD holds]}."""
    top = Inert(top.repo, {k: v for k, v in top.env.items() if not k.endswith("_PATHSPECS")}, top.drivers)
    born = _commit(top, timeout)
    out = {path: ["", ""] for path in paths}
    for at in range(0, len(paths), 200):  # as many as an argument list takes anywhere, the longest names among them
        some = paths[at:at + 200]
        for i, said in enumerate((_answer(top, "ls-files", "-s", "-v", "-z", "--", *(":(top,literal)" + p for p in some), timeout=timeout),
                                  _answer(top, "ls-tree", "-z", "--full-tree", "HEAD", "--", *(":(literal)" + p for p in some), timeout=timeout)
                                  if born else "")):
            for entry, _, path in (e.partition("\t") for e in said.split("\0") if e):
                if path in out:  # where a folder stands at one of them now, git lists what is in it
                    out[path][i] += entry + "\n"  # a path in conflict has several
    return out


def _stands(top, path, content):
    """Of a file, what a write, or anything else done to it, changes."""
    try:
        st = os.lstat(os.path.join(top.repo, path))
    except OSError:
        return []
    return [st.st_mtime_ns, st.st_ctime_ns, st.st_ino, st.st_size, st.st_mode, content(path) if content else _held(os.path.join(top.repo, path))]


def _doubtful(read, paths, untracked, timeout, content):
    """For noted() and settled(), of these paths: ({file: all that is asked of it}, {submodule: all that is asked of it but of
    what is in it}, {submodule: (its own read, the `untracked` it is asked under)})."""
    top = Inert(_answer(read, "rev-parse", "--show-toplevel", timeout=timeout).removesuffix("\n"), read.env, read.drivers)
    entries = _entries(top, sorted(paths), timeout)
    subs, own, at = [path for path, (held, _) in entries.items() if " 160000 " in held], {}, {}
    for path, sub, env, new in _asked(top, subs, untracked, *_ignore_settings(top, timeout), timeout) if subs else ():
        with _in_submodule(path):
            its, how = inert(sub, env, timeout), "all" if new else "no"
            commit, index = _commit(its, timeout), _answer(its, "ls-files", "-s", "-v", "-z", timeout=timeout)
        # changes() lists no file git is told to pass over, whatever it holds, so of a submodule with one it is not told; nor an
        # untracked one that a setting hides, so whether they count is asked too.
        if all(entry.startswith("H ") for entry in index.split("\0") if entry):
            own[path], at[path] = (its, how), [entries[path], commit, how, hashlib.sha256(os.fsencode(index)).hexdigest()]
    return {path: [entries[path], _stands(top, path, content)] for path in entries if path not in subs}, at, own


def noted(read: Inert, doubt: "Iterable[str]", untracked: "str | None" = None, timeout: "float | None" = None,
          content: "Callable[[str], str] | None" = None) -> dict[str, list]:
    """For the paths changes() has in doubt under this `untracked`, what settled() is given at a later look, fit for JSON.
    `content` gives a file's sum by its path, for a caller that has made one; otherwise the file is read here."""
    files, at, own = _doubtful(read, doubt, untracked, timeout, content)
    for path, (its, how) in own.items():
        with _in_submodule(path):
            files[path] = [*at[path], noted(its, changes(its, timeout=timeout, untracked=how)[1], how, timeout)]
    return files


def settled(read: Inert, was: "Mapping[str, list]", untracked: "str | None" = None, timeout: "float | None" = None,
            content: "Callable[[str], str] | None" = None) -> set[str]:
    """Of the paths in noted()'s answer, those that had no change in the work tree at that look: nothing has written, staged,
    committed or marked the file since, and the index now holds its times, which git enters only where it has found, by the
    filter, that the file holds what the index does. A submodule is one where that is true of each file that was in doubt in
    it, it stands at its commit with its index and its settings as they were, and changes() lists nothing in it. Of any other
    path it is not told, and a caller counts it as changed. The arguments are those noted() had."""
    top = Inert(_answer(read, "rev-parse", "--show-toplevel", timeout=timeout).removesuffix("\n"), read.env, read.drivers)
    asked, seen = [":(top,literal)" + path for path in was], set()
    for n in range(0, len(asked), 200):  # ahead of the rest, which then tells of what another git writes meanwhile
        seen |= _unwritten(top, top.repo, asked[n:n + 200], timeout)
    files, at, own = _doubtful(read, was, untracked, timeout, content)
    out = {path for path, now in files.items() if now == was[path] and path in seen}
    for path, (its, how) in own.items():
        with _in_submodule(path):
            if at[path] == was[path][:-1] and not changes(its, timeout=timeout, untracked=how)[0] \
                    and settled(its, was[path][-1], how, timeout) == set(was[path][-1]):
                out.add(path)
    return out


# What goes with the folder of a repository of its own, by only_here(); and what own_lost() says of a path: the repository it is or
# stands in, whether that is a submodule, and a place in HOLDS, None for a path in one, and INSTEAD for a file or a link that
# stands where the index has a submodule. SPARSE is written_over()'s: what git does not track, in a sparse checkout. PUT_BACK and
# LEFT_OUT are put_back()'s, and STAGED is staged_lost()'s.
INSTEAD, SPARSE, PUT_BACK, STAGED, LEFT_OUT = -1, -2, -3, -4, -5
HOLDS = ("work no commit holds", "the repository in it, its commits too", "files of yours", "what it holds, which could not be read")
Own = collections.namedtuple("Own", "within module holds")


def index_of(read: Inert, timeout: "float | None" = None) -> "dict[str, tuple[str, str]]":
    """{path: (its tag in ls-files -v, "H" but where the index hides it from git status, its mode)} of the index."""
    out = {}
    for entry in _answer(read, "ls-files", "-s", "-v", "-z", timeout=timeout).split("\0"):  # <tag> <mode> <id> <stage>\t<path>
        meta, tab, p = entry.partition("\t")
        if tab:
            out[p] = (meta[:1], meta[2:8])
    return out


def stands(root: str, path: str):
    """What tells that `path` was written since: its kind, size and time, a folder's kind alone; None where it is gone."""
    try:
        st = os.lstat(os.path.join(root, path))
    except OSError:
        return None
    return st.st_mode if stat.S_ISDIR(st.st_mode) else (st.st_mode, st.st_size, st.st_mtime_ns)


def only_here(read: Inert, path: str, part: "str | None" = None, timeout: "float | None" = None) -> "int | None":
    """What would be lost with the folder of the repository of its own at `path`, a submodule's too, as a place in HOLDS, or, given
    `part`, a path in it, with what stands there; None where nothing would: git keeps a submodule's commits under the outer
    .git, and what stands beside them nowhere. What cannot be read counts, and so does a file git status is told to pass over."""
    at = os.path.join(read.repo, path)
    dot = os.path.join(at, ".git")

    def meant(p):
        p = p.rstrip("/")  # a repository of its own has a slash behind it
        return bool(p) and (part is None or (p + "/").startswith(part + "/") or (part + "/").startswith(p + "/"))
    try:
        if not os.path.lexists(dot):
            return 2 if os.listdir(at) else None
        if part is None and os.path.isdir(dot) and not os.path.islink(dot):
            return 1  # its commits too, and those nobody has
        its = inert(at, _of_its_own(read, timeout), timeout)
        if any(meant(p) for _, paths in changes(its, untracked="all", timeout=timeout)[0] for p in paths):
            return 0
        if any(map(meant, _answer(its, "ls-files", "--others", "--ignored", "--exclude-standard", "-z", timeout=timeout).split("\0"))):
            return 0
        for p, (tag, mode) in index_of(its, timeout).items():
            if meant(p) and os.path.lexists(os.path.join(at, p)) and (only_here(its, p, None, timeout) is not None if mode == "160000" else tag != "H"):
                return 0
    except (NotRun, OSError):
        return 3  # not told is no none
    return None


def own_lost(read: Inert, paths, ends: "Sequence[str] | None" = None, index: "Mapping[str, tuple[str, str]] | None" = None,
             timeout: "float | None" = None) -> "dict[str, Own]":
    """What git takes away without a word where a move of the checkout changes `paths`, relative to read.repo, each one the commit it
    goes to holds something at: {path: its mode there}, or, given `ends`, commits, any paths, and what one of these holds
    counts: {path: Own}. git looks into no repository of its own that stands in the checkout, a submodule or not: for a file
    or a link at its path, or at a folder above it, it removes its folder with all in it, and for a file inside it, writes
    there. Nor does it look at a file or a link somebody has put in the place of a submodule's folder: whatever comes there, or
    beneath, another commit of the submodule too, and a file above it, takes its place. So a path is one of these: a
    repository of its own that holds something nothing else does (only_here); inside one, what stands at a path or in its way
    that neither that repository has committed nor the index here, `index` (index_of's, read where None), holds; or such a
    file. The disk is asked, so a name counts as it takes one, and git only of what stands so."""
    read = Inert(read.repo, {k: v for k, v in read.env.items() if not k.endswith("_PATHSPECS")}, read.drivers)
    index, folders, met = index_of(read, timeout) if index is None else index, {}, []

    def folder(at):
        if at not in folders:
            folders[at] = isinstance(stands(read.repo, at), int)
        return folders[at]

    def own(at):
        return folder(at) and (index.get(at, " ")[1:] == ("160000",) or os.path.lexists(os.path.join(read.repo, at, ".git")))

    for p in paths:
        names = p.split("/")
        above = ["/".join(names[:n]) for n in range(1, len(names))]
        bar = next((n for n, at in enumerate(above) if not folder(at) or own(at)), None)
        there = p if bar is None else above[bar]
        if not folder(there):
            if index.get(there, " ")[1:] == ("160000",) and stands(read.repo, there) is not None:
                met.append((p, there, None))
        elif bar is not None:
            stood = next((at for at in above[bar + 1:] if not folder(at)), p)
            if stood not in index and p not in index and stands(read.repo, stood) is not None:
                met.append((p, stood, there))
        else:
            met += [(p, at, None) for at, (_, mode) in index.items() if mode == "160000" and at.startswith(p + "/")
                    and not folder(at) and stands(read.repo, at) is not None]
            for at, inner, _files in os.walk(os.path.join(read.repo, p)):
                at = os.path.relpath(at, read.repo)
                if own(at):
                    inner.clear()
                    met.append((p, at, at))
    puts = paths if ends is None else {}
    for end in ends or () if met else ():
        for i in range(0, len(met), 500):
            for p, mode in _modes_at(read, end, [p for p, _, _ in met[i:i + 500]], timeout):
                puts[p] = mode if puts.get(p, "160000") == "160000" else puts[p]  # of several, the one that takes more
    out = {}
    for p, stood, within in met:
        if puts.get(p) in (None, "040000") or puts[p] == "160000" and (stood == within or stood.startswith(p + "/")):  # a folder stays for a submodule
            continue
        if within is None:
            out[stood] = Own(stood, True, INSTEAD)
            continue
        inside_ = stood != within
        holds = only_here(read, within, stood[len(within) + 1:] if inside_ else None, timeout)
        if holds is not None:
            out[stood] = Own(within, index.get(within, " ")[1:] == ("160000",), None if inside_ else holds)
    return out


def is_sparse(read: Inert, timeout: "float | None" = None) -> bool:
    """Whether the checkout is a sparse one."""
    r = run(read, "config", "--type=bool", "--get", "core.sparseCheckout", capture_output=True, timeout=timeout)
    return r.stdout.strip() == b"true"


def loose_in_sparse(read: Inert, timeout: "float | None" = None) -> bool:
    """Whether the checkout is a sparse one that holds anything git does not track, an ignored file too: something a move can write
    over there (written_over). For a caller that cannot read what the move writes."""
    return is_sparse(read, timeout) and bool(_answer(read, "ls-files", "--others", "-z", "--", ":/", timeout=timeout))


def written_over(read: Inert, paths: "Mapping[str, str]", index: "Mapping[str, tuple[str, str]] | None" = None,
                 timeout: "float | None" = None) -> "dict[str, Own]":
    """What git writes over or takes away without a word where a move of the checkout writes `paths`, {path: its mode there}, relative to
    read.repo, and the checkout is a sparse one: {path: Own} for each file or link here that the index does not hold, at a
    path or where a folder is needed, and for each folder of such files that stands where a file comes, or, where it holds
    others too, each of them. In any other checkout git refuses such a move, and {} is the answer; here it refuses none,
    --no-overwrite-ignore given or not (git 2.56.1), save where the patterns leave the path out, which it does not write then.
    git tells those from 2.41 on; before, each counts. A path that lies in a repository of its own, a submodule too, is own_lost()'s."""
    return _in_the_place(read, paths, index, timeout, True) if is_sparse(read, timeout) else {}


def _ignores_case(read, timeout):
    """Whether core.ignoreCase is on here, as git sets it where the disk folds case, on macOS and Windows."""
    r = run(read, "config", "--type=bool", "--get", "core.ignoreCase", capture_output=True, timeout=timeout)
    return r.stdout.strip() == b"true"


def _in_the_place(read, paths, index, timeout, sparse):
    """written_over()'s answer, in a checkout that is `sparse` or not."""
    index, met = index_of(read, timeout) if index is None else index, {}  # {what stands in the way: every path that meets it}
    fold = str.casefold if _ignores_case(read, timeout) else str
    held = {fold(p): p for p in index}

    def mine(path):  # by the disk, where the index holds the name in another case: there the two can be one file, elsewhere each stands
        return path not in index and (fold(path) not in held or not _one(read.repo, path, held[fold(path)]))

    def meets(found, p):
        for at in found:
            met.setdefault(at, set()).add(p)

    def own(at):
        return index.get(at, " ")[1:] == ("160000",) or os.path.lexists(os.path.join(read.repo, at, ".git"))

    for p, mode in paths.items():
        names = p.split("/")
        above = ["/".join(names[:n]) for n in range(1, len(names))]
        there = next((at for at in above if not isinstance(stands(read.repo, at), int)), p)
        kind = stands(read.repo, there)
        if kind is None or isinstance(kind, int) and mode in ("160000", "040000") or any(own(at) for at in above if len(at) < len(there)):
            continue
        if not isinstance(kind, int):
            meets([there] if mine(there) else [], p)
            continue
        inner, whole = [], True
        for at, folders, files in os.walk(os.path.join(read.repo, there)):
            if os.path.lexists(os.path.join(at, ".git")):
                folders.clear()
                continue
            files = [os.path.relpath(os.path.join(at, name), read.repo) for name in files + [d for d in folders if os.path.islink(os.path.join(at, d))]]
            inner += filter(mine, files)
            whole = whole and all(map(mine, files))
        meets([there] if inner and whole else inner, p)
        meets([there] if inner and whole else inner, p + "/x")  # git writes it under a pattern for the folder that stands there, `/q/`, too
    inside_ = _let_in(read, set().union(*met.values()), timeout) if met and sparse else None
    return {at: Own(at, False, SPARSE) for at, every in met.items() if inside_ is None or every & inside_}  # one of them is enough


def _let_in(read, paths, timeout):
    """Of the paths, those the patterns of this sparse checkout let in; None where git, one before 2.41, does not tell."""
    listed = b"".join(os.fsencode(p) + b"\0" for p in paths)
    r = run(read, "sparse-checkout", "check-rules", "-z", input=listed, capture_output=True, timeout=timeout)
    return None if r.returncode else set(os.fsdecode(r.stdout).split("\0"))


def all_lost(read: Inert, paths: "Mapping[str, str]", index: "Mapping[str, tuple[str, str]] | None" = None, timeout: "float | None" = None) -> "dict[str, Own]":
    """own_lost() and written_over() of {path: its mode where the move goes}, less what lies in a folder that is named itself: the
    command that brings the folder to safety takes it along."""
    index = index_of(read, timeout) if index is None else index
    return _outermost({**written_over(read, paths, index, timeout), **own_lost(read, paths, index=index, timeout=timeout)})


def less_refused(read: Inert, lost: "Mapping[str, Own]", index: "Mapping[str, tuple[str, str]]", plain: bool = False, timeout: "float | None" = None) -> "dict[str, Own]":
    """`lost` less what git (2.56.1) refuses to take by itself: a repository of its own that is no submodule, and what is in one, in a whole
    checkout, where the outer repository tracks nothing in its folder. With --no-overwrite-ignore, which each move of a run
    carries, it refuses every one of these; a `plain` command takes one that an ignore rule hides, and so does a merge that
    makes a commit, which does not heed that option. Names are compared without
    their case: where the disk folds it, a submodule `n` stands at `N` too, and own_lost() knows it for one by its own name alone."""
    def ours(at):
        return any((q.casefold() + "/").startswith(at.casefold() + "/") for q in index)
    own = [p for p, x in lost.items() if not x.module and (x.holds is None or x.holds >= 0) and not ours(x.within)]
    if not own or is_sparse(read, timeout):
        return dict(lost)
    hidden = set()
    if plain:
        r = run(read, "check-ignore", "-z", "--stdin", input=b"".join(os.fsencode("./" + p) + b"\0" for p in own), capture_output=True, timeout=timeout)
        if r.returncode not in (0, 1):  # 1 is none of them
            raise NotRun(_line("git check-ignore exited %d: %s" % (r.returncode, os.fsdecode(r.stderr).strip())))
        hidden = set(os.fsdecode(r.stdout).split("\0"))
    return {p: x for p, x in lost.items() if p not in own or "./" + p in hidden}


def _outermost(lost):
    return {p: x for p, x in lost.items() if not any(p[:i] in lost for i, c in enumerate(p) if c == "/")}


def put_back(read: Inert, commit: str, index: "Mapping[str, tuple[str, str]] | None" = None, timeout: "float | None" = None,
             start: "str | None" = None) -> "dict[str, Own]":
    """What git takes away without a word where it refuses a merge of `commit` that is no fast-forward, from the work tree's top level: {path:
    Own}. Such a merge begins with a stash of its own, and one that is refused, for any file, ends with a reset to HEAD that writes
    over what git does not track (`read-tree --reset -u`, git 2.38 on), in a whole checkout as in a sparse one. The stash brings
    back a file changed in its place, and nothing of a folder that stands where HEAD holds a file, nor a file where it holds a
    folder: each of these counts, whatever the merge changes, since nothing here tells for certain that git will not refuse it.
    In a sparse checkout with anything staged, for which git refuses each such merge, it brings back no changed file that the
    patterns leave out either: LEFT_OUT. A fast-forward puts nothing back, and neither does a switch. `start` is the commit HEAD names by then,
    where a switch is made ahead of the merge."""
    top = _top(read, timeout)
    to, here, paths, out = _named(top, commit, timeout), _named(top, start, timeout) if start else _commit(top, timeout).strip(), {}, {}
    if not here or _holds(top, to, here, timeout) or _holds(top, here, to, timeout):
        return {}
    for entry in _answer(top, "ls-tree", "-r", "-z", here, timeout=timeout).split("\0"):  # <mode> <type> <id>\t<path>
        meta, tab, p = entry.partition("\t")
        if not tab or not _git_writes(p):  # a tree made on purpose can hold `../x`: nothing outside is looked at, nor told to be moved
            continue
        try:
            if meta[:6] != "160000" and stat.S_ISDIR(os.lstat(os.path.join(top.repo, p)).st_mode):
                paths[p] = meta[:6]
        except NotADirectoryError:
            paths[p] = meta[:6]
        except OSError:
            pass  # nothing stands there
    index, sparse = index_of(top, timeout) if index is None else index, is_sparse(top, timeout)
    if sparse:
        listed = changes(top, untracked="no", timeout=timeout)[0]
        changed = {at[0] for xy, at in listed if xy[1] in "MT" and index.get(at[0], " ")[1:] != ("160000",)}
        if changed and any(xy[0] != " " for xy, _ in listed):
            out = {p: Own(p, False, LEFT_OUT) for p in changed - (_let_in(top, changed, timeout) or set())}
    if paths:
        lost = {**_in_the_place(top, paths, index, timeout, sparse), **own_lost(top, paths, index=index, timeout=timeout)}
        out.update((p, Own(p, False, PUT_BACK)) for p in lost)
    return _outermost(out)


_BLOB_MODES = ("100644", "100755", "120000")


_EMPTY = ("e69de29bb2d1d6434b8b29ae775ad8c2e48c5391", "473a0f4c3be8a93681a267e3b1e9a7dcda1185436fe141f7749120a303721813")  # no text, by SHA-1 and SHA-256
_Staged = collections.namedtuple("_Staged", "here sparse fold new changed turned")


def _staged(read, timeout):
    """What is staged: `here`, HEAD's commit, the empty tree where it has none yet; whether the checkout is a `sparse` one, and core.ignoreCase
    is on, `fold`; {path: the id of its text} of the files HEAD lacks, `new`, those of a `git add -N` with no text among them;
    those it holds with another, `changed`; and {a new path: (the name HEAD has it by in another case, whether its text is the
    same)}, `turned`, of a rename in case, with `fold`. Nothing while an entry is in conflict, since git moves nothing then."""
    here = _commit(read, timeout).strip() or _answer(read, "hash-object", "-t", "tree", "/dev/null", timeout=timeout).strip()
    sparse, fold = is_sparse(read, timeout), _ignores_case(read, timeout)
    said = _answer(read, "diff-index", "--cached", "-z", "--raw", "--no-renames", "--no-abbrev", here, "--", timeout=timeout).split("\0")
    entries = [(meta.split(" "), p) for meta, p in zip(said[::2], said[1::2])]  # :<its mode there> <in the index> <id there> <id> <status>\0<path>
    if any(meta[4] == "U" for meta, _ in entries):
        return _Staged(here, sparse, fold, {}, set(), {})
    files = {p: meta for meta, p in entries if meta[1] in _BLOB_MODES}
    new = {p: meta[3] for p, meta in files.items() if meta[0] == ":000000"}
    left = {p.casefold(): (p, meta[2]) for meta, p in entries if meta[4] == "D"} if fold else {}
    turned = {p: (left[p.casefold()][0], left[p.casefold()][1] == text) for p, text in new.items() if p.casefold() in left}
    return _Staged(here, sparse, fold, new, set(files) - set(new), turned)


def _stash_takes(read, path=None, timeout=None):
    """Whether git can put into a stash what is staged at the path, or, with none, wherever it is, as specs_git_handoff.py asks. It refuses
    on a branch with no commit yet, and while the index holds an entry in conflict or one of a `git add -N`, wherever it is; in a
    sparse checkout it leaves what the patterns leave out; and where the disk folds case it fails on a rename in case with both
    its names there."""
    at = _staged(read, timeout)

    def there(p):
        return path is None or (p + "/").startswith(path + "/")
    return not at.sparse and bool(_commit(read, timeout).strip()) and not any(there(p) and there(old) for p, (old, _) in at.turned.items()) \
        and not _answer(read, "diff-files", "--name-only", "-z", "--diff-filter=AU", timeout=timeout)


def staged_lost(read: Inert, commit: str, paths: "Mapping[str, str]", timeout: "float | None" = None) -> "dict[str, Own]":
    """What is staged that a switch or a fast-forward to `commit` takes away without a word, `paths` being what brings() says it writes, from
    the work tree's top level: {path: Own}. Where the commit has a file at the place of a folder that stands here, and HEAD none, or
    HEAD has one there and the commit none, git (2.56.1) takes the topmost such folder with all that is staged in it, a change
    of a file both hold too, from the disk and from the index. And a new file that is staged and gone from the disk goes from
    the index where a folder comes to its place. In a sparse checkout the first of these leaves both where HEAD has nothing
    there, and else goes by what the index holds last, so it counts; and the last takes one that stands, as staged or not. git
    refuses by itself, and nothing is named, where a file in such a folder is changed since or is none it tracks; one in doubt,
    under a filter that was not run, counts as unchanged. Not told is of a new submodule that is staged: its folder stays, and
    its entry goes.
    With core.ignoreCase on, git holds a file that is as staged for its own, and so the last takes one that stands so too. And
    where the disk folds case, a file gives way to a file or a folder by its name in another case, or with its folder to a file by
    the folder's. What is staged stays in the index alone, where the next `git add` of the tree writes over it, and a change
    that is not staged goes whole. So each place counts where something is staged, changed or in doubt, whether HEAD holds the file
    or not, though git refuses some of these by itself, as where the commit changes that file too. A rename in case alone is
    none, nor a file whose text the commit brings by that name."""
    to, at = _named(read, commit, timeout), _staged(read, timeout)
    staged = {*at.new, *at.changed}
    above = sorted({p[:i] for p in staged for i, c in enumerate(p) if c == "/"})
    alone = staged - {p for p, (_, same) in at.turned.items() if same}  # whose text HEAD does not hold

    def there(end, names, part=0):
        said = dict(x for i in range(0, len(names), 500) for x in _modes_at(read, end, names[i:i + 500], timeout, part))
        return {p: said[p] for p in names if p in said}

    def takes(one, other, p):
        return one.get(p) in _BLOB_MODES and other.get(p) in (None, "040000")

    def found(p):  # {path: its two letters} of each change at the path or in the folder, one in doubt being none
        listed, doubt = changes(read, ":(top,literal)" + p, untracked="all", timeout=timeout)
        return {x[0]: xy[0] + " " if x[0] in doubt else xy for xy, x in listed}
    had, has, out = there(at.here, above), there(to, above), {}
    places = [p for p in above if isinstance(stands(read.repo, p), int) and (takes(had, has, p) or takes(has, had, p) and (p in had or not at.sparse))]
    for p in places:
        said = found(p).values()
        if not any(p.startswith(x + "/") for x in places) and any(xy[0] not in " D?" for xy in said) and not any(xy[1] in "MTAU?" for xy in said) \
                and any(x.startswith(p + "/") for x in alone):
            out[p] = Own(p, False, STAGED)
    folders = {x[:i] for x in paths for i, c in enumerate(x) if c == "/"}
    standing = {p for p in at.new if stands(read.repo, p) is not None and not isinstance(stands(read.repo, p), int)}  # not gone, nor a folder in its place
    for p in folders & set(at.new):
        if at.new[p] not in _EMPTY if p not in standing else at.sparse or at.fold and p in alone and all(xy[1] == " " for xy in found(p).values()):
            # a change of a file HEAD holds in that folder meets its staged deletion, and git refuses
            if not any(mode != "040000" for mode in there(at.here, [x for x in paths if x.startswith(p + "/")]).values()):
                out[p] = Own(p, False, STAGED)
    if at.fold:
        names = {**{x: False for x in folders}, **{x: True for x, mode in paths.items() if mode in _BLOB_MODES}}
        entries = index_of(read, timeout) if names else {}
        kept = {*entries, *(q[:i] for q in entries for i, c in enumerate(q) if c == "/")}
        folded, met = {}, {}  # {a name in small letters: [what comes by it]}, {the place here: [(a file there, what comes by another name)]}
        for x, file in names.items():
            kind = stands(read.repo, x)
            if kind is not None and (x not in kept or file == isinstance(kind, int)):  # the index has the name, and here stands what is no such thing
                folded.setdefault(x.casefold(), []).append(x)
        for p, (_, mode) in entries.items() if folded else ():
            for here in (p, *(p[:i] for i, c in enumerate(p) if c == "/")) if mode != "160000" else ():  # own_lost() tells of a submodule
                for x in folded.get(here.casefold(), ()):
                    if x != here and (here == p or names[x]) and _one(read.repo, here, x):
                        met.setdefault(here, []).append((p, x))
        # each read is one for all, since a folder renamed in case can hold thousands
        said = _changed_here(read, entries, timeout) if met else {}
        text = there(to, [x for each in met.values() for p, x in each if p in alone and p in at.new], 2)
        for here, each in met.items():
            for p, x in each:  # whether git refuses is not worked out: then nothing moves, and the line is one too many
                xy = said.get(p, "  ")
                if xy != "  " and xy[1] != "D" and (xy[1] != " " or xy[0] != "D" and (p not in at.new or p in alone and text.get(x) != at.new[p])):
                    out[here] = Own(here, False, STAGED)
    return out


def _changed_here(read, index, timeout):
    """{path: its two letters} of each file of `index`, index_of()'s, that is staged or changed, one in doubt too. No submodule is asked."""
    files = [":(top)", *(":(top,exclude,literal)" + p for p, (_, mode) in index.items() if mode == "160000")]
    return {paths[0]: xy for xy, paths in changes(read, *files, untracked="no", timeout=timeout)[0]}


def _one(root, a, b):
    """Whether the two paths lead to one place."""
    try:
        return os.path.samestat(os.lstat(os.path.join(root, a)), os.lstat(os.path.join(root, b)))
    except OSError:
        return False


def _holds(read, a, b, timeout):
    """Whether the commit <b> holds the commit <a>."""
    return run(read, "merge-base", "--is-ancestor", a, b, capture_output=True, timeout=timeout).returncode == 0


def _modes_at(read, end, paths, timeout, part=0):
    """(path, mode) of what the commit `end` holds at each of the paths, and at the folders above them; with part=2, (path, id). On macOS
    git composes a path ls-tree is given: a tree can hold it decomposed. So one is asked for as it is spelled, and where that finds nothing as the clone's own setting has it."""
    said, ways = "", [("-c", "core.precomposeunicode=false"), ()]
    for settings in ways[all(p.isascii() for p in paths):]:
        try:
            said = _answer(read, "ls-tree", "-t", "-z", end, "--", *(":(literal)./" + p for p in paths), timeout=timeout, settings=settings)
        except NotRun:
            if settings:
                continue
            raise
        if said:
            break
    return [(x.partition("\t")[2], x.partition("\t")[0].split(" ")[part]) for x in said.split("\0") if x]


def _top(read, timeout):
    """`read` at the work tree's top level."""
    return Inert(_answer(read, "rev-parse", "--show-toplevel", timeout=timeout).removesuffix("\n"), read.env, read.drivers)


def _named(read, commit, timeout):
    """The id of the commit so named; NotRun where there is none."""
    if not commit.startswith("-") and re.fullmatch(r"[^\s\0:]+", commit):
        r = run(read, "rev-parse", "-q", "--verify", commit + "^{commit}", capture_output=True, timeout=timeout)
        if r.returncode == 0:
            return r.stdout.decode().strip()
    raise NotRun("%s names no commit here" % _line(commit))


def brings(read: Inert, commit: str, merge: bool = False, timeout: "float | None" = None) -> dict[str, str]:
    """What a switch of the checkout to `commit`, or with `merge` a merge of it, writes, from the work tree's top level: {path: its mode
    there} for each path that HEAD's commit holds otherwise or lacks. A merge of what HEAD holds already writes nothing; one of a
    commit HEAD is behind of writes what a switch does; and any other is made in a store of its own, which leaves nothing behind,
    so that a file that goes along with a folder one side has renamed is among its paths, and a conflict's second file, by the name
    `git merge <commit>` gives it, `~HEAD` or the branch's behind it, and by git pull's, the commit's id. Where git
    cannot make it, as one before 2.38 cannot, what the switch writes stands for it. NotRun where a side cannot be read."""
    top = _top(read, timeout)
    to, here = _named(top, commit, timeout), _commit(top, timeout).strip()
    here = here or _answer(top, "hash-object", "-t", "tree", "/dev/null", timeout=timeout).strip()

    def between(read, end):
        said = _answer(read, "diff-tree", "-r", "-z", "--raw", "--no-renames", "--no-abbrev", here, end, timeout=timeout).split("\0")
        return {p: meta.split(" ")[1] for meta, p in zip(said[::2], said[1::2]) if meta.split(" ")[1] != "000000" and _git_writes(p)}
    if merge and _holds(top, to, here, timeout):
        return {}
    if merge and not _holds(top, here, to, timeout):
        objects = _answer(top, "rev-parse", "--git-path", "objects", timeout=timeout).removesuffix("\n")
        with tempfile.TemporaryDirectory(prefix="git-read-") as store:
            lent = [os.path.abspath(os.path.join(top.repo, objects)), top.env.get("GIT_ALTERNATE_OBJECT_DIRECTORIES", "")]
            if re.search('[:"\\\\]', lent[0]):  # git reads one in quotes as C writes it
                lent[0] = '"%s"' % re.sub(r'(["\\])', r"\\\1", lent[0])
            apart = Inert(top.repo, {**top.env, "GIT_OBJECT_DIRECTORY": store, "GIT_ALTERNATE_OBJECT_DIRECTORIES": ":".join(filter(None, lent))}, top.drivers)
            r = run(apart, "merge-tree", "--write-tree", here, to, capture_output=True, timeout=timeout)
            tree = r.stdout.split(b"\n")[0].decode("ascii", "replace")
            if r.returncode in (0, 1) and re.fullmatch("[0-9a-f]{40,64}", tree):
                puts = between(apart, tree)
                label = re.sub("^refs/(?:heads|remotes|tags)/", "", commit).replace("/", "_")
                puts.update({p[:-len(oid)] + name: mode for p, mode in list(puts.items()) for oid, name in ((here, "HEAD"), (to, label)) if p.endswith("~" + oid)})
                return puts
    return between(top, to)


def _git_writes(path):
    """Whether git writes at a path a tree holds: not where a part of it is empty, `.`, `..` or `.git`."""
    return not any(name in ("", ".", "..") or name.lower() == ".git" for name in path.split("/"))


def taken_by(read: Inert, commit: str, merge: bool = False, timeout: "float | None" = None, plain: bool = False) -> "dict[str, Own]":
    """less_refused() of all_lost() of what brings() gives: what a switch to the commit, or with `merge` a merge of it, would take away
    without a word, with staged_lost(), but of a merge that can be no fast-forward: a run's, with --ff-only, git refuses then by itself,
    and with `plain` one that makes a commit where anything is staged. `plain` is for a command that a person is given, a merge that
    makes a commit among them (less_refused).
    Where a side cannot be read, as in a clone that lacks the folders of the commit, nothing is lost where no submodule here
    holds a thing, nor a sparse checkout a file git does not track, and nothing is staged, nor, with core.ignoreCase on, changed; and
    else MayTake, a NotRun, since nothing says then that no file comes in its place."""
    top = _top(read, timeout)
    index = index_of(top, timeout)
    _named(top, commit, timeout)  # a commit nobody has here is no side that cannot be read
    try:
        paths = brings(top, commit, merge, timeout)
    except NotRun as e:
        for p, (_, mode) in index.items():
            if mode == "160000" and stands(top.repo, p) is not None:
                holds = only_here(top, p, None, timeout) if isinstance(stands(top.repo, p), int) else INSTEAD
                if holds is not None:
                    raise MayTake("%s, and %s, a submodule, holds %s" % (e, p, "a file in its place" if holds == INSTEAD else HOLDS[holds]), "submodule") from None
        if loose_in_sparse(top, timeout):
            raise MayTake("%s, and this sparse checkout holds files git does not track" % e, "sparse") from None
        if (at := _staged(top, timeout)).new or at.changed:
            raise MayTake("%s, and files are staged here" % e, "staged") from None
        if at.fold and any(xy[1] not in " D" for xy in _changed_here(top, index, timeout).values()):
            raise MayTake("%s, and files are changed here, where core.ignoreCase is on" % e, "changed") from None
        return {}
    refused = merge and _commit(top, timeout).strip() and not _holds(top, "HEAD", commit, timeout)
    if refused and plain:  # one that makes a commit git refuses with anything staged, and not for a change nobody staged
        at = _staged(top, timeout)
        refused = at.new or at.changed
    lost = less_refused(top, all_lost(top, paths, index, timeout), index, plain, timeout)
    return _outermost({**({} if refused else staged_lost(top, commit, paths, timeout)), **lost})


_LOOK = 20.0  # the seconds one look takes, unless its caller gives it others: it must not outlast the call it stands in
_INDEX = 40.0  # and the seconds the index has after it


def links_out(folder: str, within: float = _LOOK, index: bool = False) -> "tuple[list[str], str, bool]":
    """(the symbolic links below `folder` that lead out of the repository it is in, or into a .git, by their paths from it,
    why there may be more: "" where the look is complete, whether those are links git does not track). The nearest come
    first, and last those in a node_modules, which a package manager made. One that leads to another folder of the repository
    is among them where a link there leads out, and so is one that cannot be resolved. ["."] where a link inside a repository,
    on the way to the folder as it is given, leads out of that one. The look is not complete where a folder cannot be listed
    for another reason than that it is gone or that this user may not, and where it took `within` seconds, as on a slow disk:
    the nearest folders are listed first. NotRun where `folder` itself cannot be listed. It asks the disk and not git, so that
    what git does not track, ignores or holds as a submodule counts as the rest does. With `index`, for a caller to whom a
    tracked link alone matters, the look takes the whole repository, what lies beside the folder under ../. It names a link
    that leads out where git tracks it, or cannot say, and each link by which such a one is met. Each link this repository and
    its submodules track is looked at even where the look is not complete, and the last is True then."""
    if not folder:
        raise NotRun("no folder is named")  # the working folder is ".", and an empty name is a caller's mistake
    here = top = os.path.realpath(folder)
    if not os.path.isdir(here):
        raise NotRun(_line("%s is no folder" % folder))
    known = {}
    if _given_through_a_link_out(folder, known):
        return ["."], "", False
    while not os.path.lexists(os.path.join(top, ".git")):
        if top == os.path.dirname(top):
            return [], "", False  # in no repository, so every link is the user's own
        top = os.path.dirname(top)
    missed, until = [], time.monotonic() + within
    if index:  # an install fills a workspace member's folder too, which can lie, and be reached, anywhere in the repository
        clones, unread, lost = [top], [], []
        walked = [*_links(here, missed, until, clones), *(_links(top, missed, until, clones, here) if top != here else ())]
        until = time.monotonic() + _INDEX
        tracked = _tracked(clones, unread, until)
        # Those git tracks come first: where the time ends behind them, only links that nobody committed are left out.
        links = itertools.chain(_in_time(tracked, lost, until), _in_time(sorted({*walked}.difference(tracked)), missed, until))
        held = {*tracked}
        out = _reaching_out(links, here, top, known, lambda path: path in held or any(_below(path, repo) for repo in unread))
        index = not lost and not unread
        missed += lost
    else:
        out = _leading_out(here, top, known, lambda below: _links(below, missed, until))
    if here in missed and not out:
        raise NotRun(_line("%s cannot be listed" % here))
    why = "the look ran out of time" if None in missed else "the look is not complete" if missed else ""
    out = sorted(out, key=lambda path: ("node_modules" in path.split(os.sep)[:-1], path.count(os.sep), os.fsencode(path)))
    return out, why, bool(why) and index


def _reaching_out(links, here, top, known, counts):
    """{the path from `here` of each of these links of the repository at `top` that leads out of it, and `counts(link)` is true
    of, or that leads to a folder of it where one such does}: whoever goes on by that link meets that one."""
    leads_to, met, seen, left = {}, set(), set(), []
    for path in links:
        target = _leads_to(path, known)
        if target and _inside(target, top):
            leads_to.setdefault(_id(target), []).append(path)
        elif not (target and _interpreter(path, target)) and counts(path):
            left.append(path)
    while left:
        path = left.pop()
        met.add(path)
        folder = os.path.dirname(path)
        while folder not in seen and _below(folder, top):  # above a folder seen, each was
            seen.add(folder)
            left += leads_to.get(_id(folder), ())
            folder = os.path.dirname(folder)
    return {os.path.relpath(path, here) for path in met}


def _id(path):
    """What the disk knows the file by, since some file systems take one name in two spellings; its path where nothing is there."""
    try:
        st = os.stat(path)
    except OSError:
        return path
    return st.st_dev, st.st_ino


def _leading_out(here, top, known, links_below):
    """{the path from `here` of each link below it that leads out of `top`}; `links_below(folder)` gives the links below one."""
    # {a folder: [(each link below it, where it leads, or None where that is out)]}: of `here`, and of each folder of the
    # repository that its links, and theirs, lead on to.
    held, left = {}, [here]
    while left:
        below = left.pop()
        if below in held:
            continue
        held[below] = links = []
        for path in links_below(below) if os.path.isdir(below) else ():
            target = _leads_to(path, known)
            if target and _inside(target, top):
                links.append((path, target))
                if not _below(target, below):
                    left.append(target)
            elif not (target and _interpreter(path, target)):
                links.append((path, None))
    # Whoever goes on by a link that stays in the repository meets the links of the folder it leads to, so it leads out as
    # they do. Told from the far end, each folder once: a chain of links is looked through as fast as a row of them.
    met_from = {}
    for below, links in held.items():
        for _, target in links:
            met_from.setdefault(target, []).append(below)
    leads_out, left = {None}, [None]
    while left:
        for below in met_from.get(left.pop(), ()):
            if below not in leads_out:
                leads_out.add(below)
                left.append(below)
    return {os.path.relpath(path, here) for path, target in held[here]
            if target in leads_out and not (target and _below(target, here))}


def _tracked(repos, lost, until):
    """Each symbolic link the index of one of the repositories holds, or that of a submodule checked out in one, a real path but
    for its last name. `lost` gets each repository whose index could not be read, or not before the clock reached `until`."""
    out, left, seen = [], list(repos), set()
    while left:
        repo = left.pop()
        if repo in seen:
            continue
        seen.add(repo)
        try:
            limit = max(until - time.monotonic(), 0.01)
            read = inert(repo, _of_its_own(Inert(repo, {**os.environ, **ENV}, frozenset()), limit), limit)
            entries = _answer(read, "ls-files", "-s", "-z", timeout=limit).split("\0")
        except NotRun:
            lost.append(repo)
            continue
        for mode, path in ((entry[:7], os.path.join(repo, entry.partition("\t")[2])) for entry in entries if entry):
            if mode == "120000 ":
                out.append(path)
            elif mode == "160000 " and _too_long(os.path.join(path, ".git")):
                lost.append(path)
            # Reached through a link it is no submodule, and one that is not checked out holds nothing.
            elif mode == "160000 " and os.path.lexists(os.path.join(path, ".git")) and os.path.realpath(path) == path:
                left.append(path)
    return sorted(set(out))


def _in_time(paths, lost, until):
    """The paths in turn, till the clock reaches `until`: `lost` then gets None."""
    for path in paths:
        if time.monotonic() >= until:
            lost.append(None)
            return
        yield path


def _given_through_a_link_out(folder, known):
    """Whether a part of the path, as it is given, is a link that stands in a repository and leads out of it. One that stands
    in none is the user's own way to the folder."""
    at = os.sep
    for name in os.path.join(os.getcwd(), folder).split(os.sep):
        if name == "..":
            at = os.path.dirname(at)
        elif name not in ("", "."):
            step = os.path.join(at, name)
            if os.path.islink(step):
                top = at
                while not os.path.lexists(os.path.join(top, ".git")) and top != os.path.dirname(top):
                    top = os.path.dirname(top)
                target = _leads_to(step, known)
                if os.path.lexists(os.path.join(top, ".git")) and not (target and _inside(target, top)):
                    return True
                step = os.path.realpath(step)
            at = step
    return False


def _below(path, folder):
    """Whether the real path is the folder or one below it, by its text."""
    return (path + os.sep).startswith(folder.rstrip(os.sep) + os.sep)


def _leads_to(path, known):
    """os.path.realpath(path), or None where the system would not go that way to its end: more links than it follows, a name or
    a path longer than it takes, a folder closed to this user. What is not there ends no way. The folder the link stands in is
    real. `known` keeps what stands at each step, since a package manager's folder holds thousands of links, and most of them
    lead through the same few folders."""
    at, left, followed = os.path.dirname(path), [os.path.basename(path)], 0
    while left:
        name = left.pop()
        if name == "..":
            at = os.path.dirname(at)
        elif name not in ("", "."):
            step = os.path.join(at, name)
            if step not in known:
                try:
                    known[step] = os.readlink(step) if stat.S_ISLNK(os.lstat(step).st_mode) else ""
                except (FileNotFoundError, NotADirectoryError):
                    known[step] = ""
                except OSError:
                    known[step] = None
            text = known[step]
            if text:
                followed += 1
                at = os.sep if text.startswith(os.sep) else at
                left += reversed(text.split(os.sep))
            else:
                at = step
            if text is None or followed > _FOLLOWED:
                return None
    return at


_FOLLOWED = 40  # the links Linux goes through on one path; macOS stops at 32


_PYTHON = re.compile(r"(?:python|pypy|\U0001d70bthon)\d*(?:\.\d+)*t?")  # the last is one more name Python 3.14 gives its link


def _interpreter(path, target):
    """Whether the link is one a Python environment holds to the interpreter that made it: most Python projects have three of
    them, and nobody loses by reading an interpreter. Its name, its folder, the environment's own file above and the file it
    leads to all have to say so."""
    folder, name = os.path.split(path)
    return bool(_PYTHON.fullmatch(name) and _PYTHON.fullmatch(os.path.basename(target)) and os.path.basename(folder) in ("bin", "Scripts")
                and os.path.isfile(os.path.join(os.path.dirname(folder), "pyvenv.cfg")) and os.path.isfile(target))


def _links(top, missed, until, clones=None, but=None):
    """Each symbolic link below `top`, none followed, the nearest folders first. What a .git holds is left out: git tracks
    nothing of that name. `missed` gets each folder that could not be listed, save one below `top` that is gone or that this
    user may not list: no agent and no program of theirs can list it either. It gets None where the clock reached `until`.
    `clones` gets each folder that holds a .git, and the folder `but` is passed over."""
    left = collections.deque([top])
    while left:
        folder = left.popleft()
        if time.monotonic() >= until:  # before it is opened, too: a caller asks for the links of many folders, one by one
            missed.append(None)
            return
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    if time.monotonic() >= until:  # at each entry: some file systems are asked about each by itself
                        missed.append(None)
                        return
                    if entry.name == ".git":
                        if clones is not None:
                            clones.append(folder)
                        continue
                    if entry.is_symlink():
                        yield entry.path
                    elif entry.is_dir(follow_symlinks=False) and entry.path != but:
                        left.append(entry.path)
        except OSError as e:
            if folder == top or e.errno not in (errno.EACCES, errno.EPERM, errno.ENOENT, errno.ENOTDIR):
                missed.append(folder)


def _inside(target, top):
    """Whether `target`, a real path, is in the folder `top` and in no .git. Folders are compared as files, since a file system
    can take one name in two spellings. The text settles it alone where each part below `top` is one no file system does that
    with but by its case: plain ASCII, without the ~ of a short name."""
    below = target[len(top):] if (target + os.sep).startswith(top.rstrip(os.sep) + os.sep) else "~"
    if below.isascii() and "~" not in below and ".git" not in below.lower().split(os.sep):
        return True
    while True:
        above = os.path.dirname(target)
        try:
            if os.path.samefile(target, os.path.join(above, ".git")):
                return False
        except (FileNotFoundError, NotADirectoryError):  # nothing stands there
            pass
        except OSError:
            return False
        with contextlib.suppress(OSError):
            if os.path.samefile(target, top):
                return True
        if target == above:
            return False
        target = above


def past_end(read: Inert, wanted: "Mapping[str, Sequence[int]]", ref: "str | None" = None,
             timeout: "float | None" = None) -> "dict[str, tuple[int | None, list[int]]]":
    """Which of the line numbers lie outside their file, and how many lines it has: {path: (count, numbers)}, the count None and
    each number given where no file was read. NotRun where `ref` names no commit or tree here."""
    held = {}
    if ref is None:
        for path in wanted:
            with contextlib.suppress(OSError):
                full = os.path.join(read.repo, path)
                if os.path.isfile(full):  # a FIFO would be waited on
                    with open(full, "rb") as fh:
                        held[path] = fh.read()
    else:
        if ref.startswith("-") or not re.fullmatch(r"[^\s\0:]+", ref):
            raise NotRun("%s is no ref" % _line(ref))
        tree = _answer(read, "rev-parse", "--verify", ref + "^{tree}", timeout=timeout).removesuffix("\n")
        asked = [path for path in wanted if "\n" not in path]
        out = io.BytesIO(run(read, "cat-file", "--batch", input=b"".join(b"%s:./%s\n" % (tree.encode(), os.fsencode(path))
                                                                        for path in asked), capture_output=True, timeout=timeout).stdout)
        for path in asked:  # git answers in the order asked, and ends early where it cannot go on
            kind = re.fullmatch(rb"[0-9a-f]+ (\w+) (\d+)\n", out.readline())
            data = out.read(int(kind[2]) + 1)[:-1] if kind else b""
            if kind and kind[1] == b"blob":
                held[path] = data
    counts = {path: data.count(b"\n") + (data[-1:] not in (b"", b"\n")) for path, data in held.items()}
    outside = {path: [n for n in numbers if path not in counts or not 1 <= n <= counts[path]] for path, numbers in wanted.items()}
    return {path: (counts.get(path), numbers) for path, numbers in outside.items() if numbers}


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


def _answer(read, sub, *args, timeout, input=None, settings=()):
    """What a git call this module makes for itself prints; NotRun where it does not exit 0, or where other bytes would
    read as the same text."""
    try:
        r = run(read, sub, *args, input=input, capture_output=True, timeout=timeout, settings=settings)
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
    listed, doubt, modules = _changes(inert(repo), pathspecs, untracked, None)
    # git's order: changes() has a submodule changed inside after the untracked files.
    listed.sort(key=lambda entry: (entry[0] == "??", os.fsencode(entry[1][0])))
    return _print("%s %s%s%s\n" % (xy, " -> ".join(map(_quoted, reversed(paths))), " (%s)" % MODULE if paths[0] in modules else "",
                                  " (in doubt: %s)" % FILTERED if paths[0] in doubt else "")
                  for xy, paths in listed)


def _print(lines):
    """The lines on standard output, and 0; NotRun where they cannot all be written."""
    left = "".join(lines).encode()
    try:
        while left:
            left = left[os.write(1, left):]
    except OSError as e:
        raise NotRun("standard output cannot be written: %s" % (e.strerror or e)) from None
    return 0


def _print_links_out(folder, args):
    """The command's `links-out`."""
    given = re.fullmatch(r"--within=(\d{1,6})", args[0], re.ASCII) if len(args) == 1 else None
    if args and not given:
        raise _Usage("links-out takes --within=<seconds> and nothing else after it: name the folder with -C")
    found, why, untracked = links_out(folder, float(given[1]), index=True) if given else links_out(folder)
    follow = "so follow no symbolic link at all below this folder\n"
    last = ("not all looked at, since %s: links git does not track. Each one that this repository or a submodule of it tracks was.\n"
            if untracked else "leads out: perhaps more, since %s, " + follow)
    return _print(['leads out: "%s"\n' % "/".join(map(_shown, path.split(os.sep))) for path in found[:_MOST]]
                  + ["leads out: and %d more, %s" % (len(found) - _MOST, follow)] * (len(found) > _MOST) + [last % why] * bool(why))


_MOST = 20  # the links one links-out names


def _shown(name):
    """The name where it is in the class of workflows-core's addressing, section 2, a dot in front of it or not. Any other could
    carry a text to whoever reads the list: of it, all but ASCII letters, digits and . _ @ + - is escaped, as JSON escapes it."""
    rest = name[1:] if name.startswith(".") else name
    held = (rest and ".." not in name and (rest[0] == "_" or rest[0].isalnum())
            and all(c.isalnum() or c in "._@+-" or unicodedata.category(c).startswith("M") for c in rest))
    return name if held else "".join(c if c.isascii() and (c.isalnum() or c in "._@+-") else "".join(
        "\\u%04x" % int.from_bytes(pair, "big") for pair in _pairs(c)) for c in name)


def _pairs(c):
    """The character's UTF-16 units, two bytes each; a byte that was no UTF-8 is the lone surrogate Python gives it."""
    units = c.encode("utf-16-be", "surrogatepass")
    return [units[i:i + 2] for i in range(0, len(units), 2)]


def _print_past_end(repo, args):
    """The command's `past-end`, its list read from standard input."""
    if len(args) > 1 or args and args[0].startswith("-"):
        raise _Usage("past-end takes one ref at most, and its list on standard input")
    wanted, other = {}, []
    for line in os.fsdecode(sys.stdin.buffer.read()).split("\n"):
        given = re.fullmatch(r"[ \t]*(\d{1,9}(?:(?:, ?|-)\d{1,9})*) (.+)", line, re.ASCII)
        if given:
            wanted.setdefault(given[2], []).extend(map(int, re.split(", ?|-", given[1])))
        elif line.strip():
            other.append(line)
    found = past_end(inert(repo), wanted, *args)
    return _print(["%s: not counted\n" % _quoted(path) if count is None else "%s: %s of %d line%s\n" % (
        _quoted(path), ", ".join(map(str, numbers)), count, "" if count == 1 else "s") for path, (count, numbers) in found.items()]
        + ["%s: not understood\n" % _quoted(line) for line in other])


def told(top: Inert, path: str, lost: Own, commit: str) -> "tuple[str, str | None]":
    """For a person, of one path own_lost() names for a move to `commit`: why the move takes work away, and the command that brings
    what stands there to safety, all of it, in a folder of its own; None for one whose name no line can show."""
    to = re.sub("^refs/(?:heads|remotes)/", "", commit)
    to = to[:7] if re.fullmatch("[0-9a-f]{40,64}", to) else _line(to)
    kind, folder = "a submodule" if lost.module else "a repository of its own", lost.holds not in (None, SPARSE, PUT_BACK, LEFT_OUT, STAGED)
    if lost.holds == SPARSE:
        why = "%s puts a file where %s stands, which git does not track, and in a sparse checkout git writes over it without a word" % (to, _quoted(path))
    elif lost.holds == PUT_BACK:
        why = "where git refuses the merge of %s, it puts back what HEAD holds at %s, and takes away without a word what stands there, which git does not track" % (
            to, _quoted(path))
    elif lost.holds == LEFT_OUT:
        why = "where git refuses the merge of %s, it takes %s off the disk without a word, which is changed here and which the patterns of this sparse checkout leave out" % (
            to, _quoted(path))
    elif lost.holds == STAGED:
        why = "%s changes what lies at %s, where something is staged or changed that no commit holds: git removes it without a word, or refuses" % (to, _quoted(path))
    elif lost.holds == INSTEAD:
        why = "%s changes the submodule %s, in whose place a file or a link stands here, and git would write over that without a word" % (to, _quoted(path))
    elif folder:
        why = "%s has a file or a link where %s stands, %s, and git would remove its folder without a word, with %s" % (
            to, _quoted(path), kind, HOLDS[lost.holds])
    else:
        why = "%s has a file that takes the place of %s in the folder of %s, %s, and git would write over it or remove it without a word" % (
            to, _quoted(path), _quoted(lost.within), kind)
    at = shlex.quote(os.path.join(top.repo, path))
    if lost.holds == STAGED:  # git's own stash takes it as it stands and as it is staged
        return why, None if not at.isprintable() or not _stash_takes(top, path) else "git -C %s stash push -- %s" % (shlex.quote(top.repo), shlex.quote(":(literal)" + path))
    return why, "d=$(mktemp -d ~/kept-XXXXXX) && mv -n -- %s \"$d\"/ &&%s printf 'kept in %%s\\n' \"$d\"" % (
        at, " mkdir -- %s &&" % at if folder else "") if at.isprintable() else None


def _print_taken_by(repo, args):
    """The command's `taken-by`: 0 and nothing, or 1 and told() of each path."""
    merge = args[:1] == ["--merge"]
    if len(args) != 1 + merge or args[-1].startswith("-"):
        raise _Usage("taken-by takes --merge, where the move is a merge or a fast-forward, and one commit")
    top = _top(inert(repo), None)
    lost, lines = taken_by(top, args[-1], merge), []
    for path in sorted(lost, key=os.fsencode)[:_MOST]:
        why, way = told(top, path, lost[path], args[-1])
        says = (("Commit it, or move it out by hand.", "The command beneath puts it into a stash, and nothing of it is lost.") if lost[path].holds == STAGED else
                ("Move it out by hand: its name holds a character that no line can show.", "The command beneath moves it out of the repository, and nothing of it is lost."))
        lines += ["Not moved: %s. %s\n" % (why, says[bool(way)])] + [line + "\n" for line in [way] if line]
    _print(lines + ["Not moved: and %d more of this kind.\n" % (len(lost) - _MOST)] * (len(lost) > _MOST))
    return 1 if lost else 0


def main(args: list[str]) -> int:
    """The command: becomes the git read, or prints what `changes`, `links-out`, `past-end` or `taken-by` asks for; NOT_READ, its
    reasons on stderr, where it does neither."""
    try:
        if len(args) < 3 or args[0] != "-C":
            raise _Usage("git-read.py -C <repo> <subcommand> [<arg>...]")
        repo, sub, rest = args[1], args[2], args[3:]
        if sub == "changes":
            return _print_changes(repo, rest)
        if sub == "links-out":
            return _print_links_out(repo, rest)
        if sub == "past-end":
            return _print_past_end(repo, rest)
        if sub == "taken-by":
            return _print_taken_by(repo, rest)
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


def _as_seen(root, path):
    """For a self-test: git's index at `root` holds the file's times and size as they are, whatever the file holds, as where a
    program wrote it again within the tick of the disk's clock in which git wrote it."""
    index = os.path.join(root, os.fsdecode(subprocess.run(["git", "-C", root, "rev-parse", "--git-path", "index"], check=True, capture_output=True).stdout).rstrip("\n"))
    st = os.lstat(os.path.join(root, path))
    with open(index, "rb") as fh:
        held = bytearray(fh.read()[:-20])  # the rest is the sum of it all
    at = held.index(b"\0" + bytes([len(path)]) + path.encode() + b"\0") - 60  # where the entry of a file of that name begins
    held[at:at + 16] = b"".join(n.to_bytes(4, "big") for ns in (st.st_ctime_ns, st.st_mtime_ns) for n in divmod(ns, 10**9))
    held[at + 36:at + 40] = st.st_size.to_bytes(4, "big")
    with open(index, "wb") as fh:
        fh.write(bytes(held) + hashlib.sha1(held).digest())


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
        self.folds = self.ignores = os.path.exists(self.path("BIN"))  # whether this disk folds case, and core.ignoreCase is on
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

    def long_link(self, step, end, name):
        """A symbolic link of as many steps as the system lets its text hold, and how many: Linux takes 4,095 bytes of text and
        macOS 1,023, and neither says so in advance."""
        for n in range(4095 // len(step), 0, -1):
            try:
                os.symlink(step * n + end, self.path(name))
                return n
            except OSError as e:
                if e.errno != errno.ENAMETOOLONG:
                    raise
        raise RuntimeError("no link can be made here")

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

    def what_became_of_a_file_in_doubt():
        """noted() and settled(): of a file that was only touched, once plain git has looked at it; not before that, and of none
        that was written, staged, committed, or put out of git's sight since, whose record is gone too. In a submodule alike,
        and by a read that runs nothing."""
        def in_place(at):  # put back, and edited again before the disk's clock moved on
            lab.git(at, "checkout", "--", "a.bin")
            lab.put(at + "/a.bin", b"two\n")
            _as_seen(lab.path(at), "a.bin")

        edit, touch = (lambda at: lab.put(at + "/a.bin", b"two\n")), (lambda at: os.utime(lab.path(at, "a.bin"), ns=(2 * 10**9 + 1,) * 2))
        look = lambda at: lab.git(at, "status")
        acts = [("touched", touch, look, True), ("touched, not looked at", touch, lambda at: None, False), ("touched twice", touch, lambda at: (
                    os.utime(lab.path(at, "a.bin"), ns=(3 * 10**9 + 1,) * 2), look(at)), False),
                ("staged, then committed", lambda at: (edit(at), lab.git(at, "add", "a.bin"), touch(at)), lambda at: lab.git(at, "commit", "-q", "-m", "two"), False),
                ("committed", edit, lambda at: lab.git(at, "commit", "-q", "-m", "two", "a.bin"), False), ("put back", edit, lambda at: lab.git(at, "checkout", "--", "a.bin"), False),
                ("in one instant", edit, in_place, False), *((mark, edit, lambda at, mark=mark: lab.git(at, "update-index", "--" + mark, "a.bin"), False)
                                                             for mark in ("assume-unchanged", "skip-worktree"))]
        wrong = []
        for n, (name, before, between, want) in enumerate(acts):
            top = "became%d" % n
            for root in (top, top + "/sub"):
                lab.git(lab.tmp, "init", "-q", root)
                lab.git(root, "config", "filter.up.clean", "mark-clean | tr a-z A-Z")
                lab.git(root, "config", "filter.up.smudge", "tr A-Z a-z")
                lab.put(root + "/.gitattributes", b"*.bin filter=up\n")
                lab.put(root + "/a.bin", b"one\n")
                os.utime(lab.path(root, "a.bin"), ns=(1, 1))
            for root in (top + "/sub", top):
                lab.commit(root, "one")
            read = inert(lab.path(top), lab.env)
            for at, path in ((top + "/sub", "sub"), (top, "a.bin")):
                before(at)
                lab.before("none")
                doubt = changes(read, untracked="all")[1]
                was = json.loads(json.dumps(noted(read, doubt, "all")))
                between(at)
                ran = lab.marks() if want else []
                lab.before("none")
                got = settled(read, was, "all")
                if (path in got) != want or (path not in was) != (at != top and name.startswith("staged")) or lab.marks() or want and not ran:
                    wrong.append((at, name, doubt, sorted(was), got, ran, lab.marks()))
        # An edit that another git stages while settled() asks: what is read of the file afterwards tells.
        read, real = inert(lab.path("became0"), lab.env), _unwritten
        touch("became0")
        was = noted(read, {"a.bin"}, "all")
        look("became0")
        globals()["_unwritten"] = lambda *args: (edit("became0"), lab.git("became0", "add", "a.bin"), real(*args))[-1]
        try:
            wrong += [("staged meanwhile", got)] if (got := settled(read, was, "all")) else []
        finally:
            globals()["_unwritten"] = real
        return _problem(not wrong, wrong)

    def a_move_that_takes_work_away():
        """own_lost(), brings() and taken_by(), and the command's `taken-by`: a submodule's folder with work in it is named where the
        commit has a file or a link in its place or above it, for each kind of work, and by nothing else; plain git takes that
        work, so the row is no dead letter; the command printed keeps all of it, and the move goes through after it."""
        wrong, sub = [], "d/it's caf\u00e9"
        lab.git(lab.tmp, "init", "-q", "in-lib")
        lab.put("in-lib/x", b"theirs\n")
        lab.put("in-lib/.gitignore", b"*.log\n")
        lab.commit("in-lib", "lib")
        base = "way0"
        lab.git(lab.tmp, "init", "-q", "-b", "main", base)
        lab.put(base + "/a", b"a\n")
        lab.git(base, "-c", "protocol.file.allow=always", "submodule", "--quiet", "add", lab.path("in-lib"), sub)
        lab.commit(base, "main")
        text = lab.git(base, "hash-object", "-w", "a").stdout.decode().strip()
        targets = {"file": ({sub: "100644"}, True), "link": ({sub: "120000"}, True), "above": ({"d": "100644"}, True), "gone": ({}, False),
                   "folder": ({sub + "/z": "100644"}, False), "module": ({sub: "160000"}, False), "beside": ({"b": "100644"}, False)}
        env = {**lab.env, "GIT_INDEX_FILE": lab.path(base, ".git", "next")}
        for name, (puts, _) in targets.items():
            lab.git(base, "read-tree", "HEAD", env=env)
            if name != "beside":
                lab.git(base, "rm", "-q", "--cached", sub, env=env)
            for p, mode in puts.items():
                lab.git(base, "update-index", "--add", "--cacheinfo", "%s,%s,%s" % (mode, "1" * 40 if mode == "160000" else text, p), env=env)
            tree = lab.git(base, "write-tree", env=env).stdout.decode().strip()
            lab.git(base, "update-ref", "refs/heads/" + name, lab.git(base, "commit-tree", tree, "-p", "HEAD", "-m", name).stdout.decode().strip())
        made = [0]

        def world():
            made[0] += 1
            shutil.copytree(lab.path(base), lab.path("way%d" % made[0]), symlinks=True)
            for config in (".git/config", ".git/modules/%s/config" % sub):  # no program runs, here or there
                lab.put("way%d/%s" % (made[0], config), b"[core]\n\tfsmonitor = mark-fsmonitor\n", "ab")
            return "way%d" % made[0]

        def edited(r):
            lab.put("%s/%s/x" % (r, sub), b"mine\n")

        def passed_over(r):
            edited(r)
            lab.git(r + "/" + sub, "update-index", "--assume-unchanged", "x")

        def setting(r):
            edited(r)
            lab.git(r, "config", "submodule.%s.ignore" % sub, "all")
        works = {"changed": (edited, "x"), "untracked": (lambda r: lab.put("%s/%s/new" % (r, sub), b"mine\n"), "new"),
                 "ignored": (lambda r: lab.put("%s/%s/i.log" % (r, sub), b"mine\n"), "i.log"), "passed over": (passed_over, "x"),
                 "its setting ignores all": (setting, "x")}

        def told(r, *args):
            lab.before("none")
            got = lab.cli("-C", lab.path(r), "taken-by", *args, env={**lab.env, "LC_ALL": "C.UTF-8"})
            return got.returncode, os.fsdecode(got.stdout).splitlines(), lab.marks()

        def kept(at, name):
            with contextlib.suppress(OSError):
                with open(os.path.join(at, name), "rb") as fh:
                    return fh.read() == b"mine\n"
            return False

        def seen(r, *args):
            return taken_by(inert(lab.path(r), lab.env), *args)
        for target, (_, takes) in targets.items():
            for work, (do, name) in works.items():
                if work != "ignored" and target in ("above", "link", "module", "beside"):
                    continue
                r = world()
                do(r)
                want = {sub: Own(sub, True, 0)} if takes else {}
                got = [seen(r, "refs/heads/" + target, merge) for merge in (False, True)]
                code, lines, ran = told(r, "refs/heads/" + target)
                if got != [want] * 2 or code != takes or ran or len(lines) != 2 * takes or takes and not lines[0].startswith(
                        'Not moved: %s has a file or a link where "%s" stands, a submodule, and git would remove its folder without a word, with work no commit holds. ' % (target, sub)):
                    wrong.append((target, work, got, code, lines, ran))
                again = r
                if takes and lines:  # what the printed command does, and plain git without it
                    again = world()
                    do(again)
                    done = lab.start(["sh", "-c", lines[1]])
                    where = done.stdout.decode().strip().replace("kept in ", "")
                    if not kept(os.path.join(where, os.path.basename(sub)), name) or told(r, "refs/heads/" + target) != (0, [], []) \
                            or target != "above" and lab.git(r, "status", "--porcelain").stdout:  # an empty folder is what git has of one nobody checked out
                        wrong.append((target, work, "the command", done))
                    if lab.git(r, "switch", "-q", "--no-overwrite-ignore", target, check=False).returncode:
                        wrong.append((target, work, "the switch after it"))
                gone = lab.git(again, "switch", "-q", "--no-overwrite-ignore", target, check=False)
                if kept(lab.path(again, sub), name) == takes or gone.returncode:
                    wrong.append((target, work, "plain git", gone))
        # what holds nothing is in nothing's way; a file in a submodule's place, one that cannot be read and a clone are
        r = world()
        if (got := [told(r, "file"), told(r, "--merge", "file")]) != [(0, [], [])] * 2:
            wrong.append(("clean", got))
        shutil.rmtree(lab.path(r, sub))
        lab.put(r + "/" + sub, b"mine\n")
        if (got := seen(r, "module")) != {sub: Own(sub, True, INSTEAD)} or "in whose place" not in told(r, "module")[1][0]:
            wrong.append(("a file in its place", got))
        r = world()
        lab.put("%s/%s/.git" % (r, sub), b"gitdir: ../nowhere\n")
        if (got := seen(r, "file")) != {sub: Own(sub, True, 3)}:
            wrong.append(("unreadable", got))
        if lab.folds:  # a file by the submodule's name in another case takes its folder too
            other = sub.replace("it's", "IT'S")
            lab.git(base, "read-tree", "HEAD", env=env)
            lab.git(base, "update-index", "--force-remove", sub, env=env)
            lab.git(base, "update-index", "--add", "--cacheinfo", "100644,%s,%s" % (text, other), env=env)
            tree = lab.git(base, "write-tree", env=env).stdout.decode().strip()
            lab.git(base, "update-ref", "refs/heads/capitals", lab.git(base, "commit-tree", tree, "-p", "HEAD", "-m", "capitals").stdout.decode().strip())
            r = world()
            works["changed"][0](r)
            got = seen(r, "capitals"), lab.git(r, "switch", "-q", "--no-overwrite-ignore", "capitals", check=False).returncode, kept(lab.path(r, sub), "x")
            if got != ({other: Own(other, False, 0)}, 0, False):
                wrong.append(("its name in capitals", got))
        r = world()
        lab.git(lab.tmp, "init", "-q", r + "/b")
        # git refuses to take a clone by itself, save in a sparse checkout, where the outer repository tracks a file of its folder, and with
        # a command without --no-overwrite-ignore where a rule hides it
        read, clone, got = inert(lab.path(r), lab.env), {"b": Own("b", False, 1)}, []
        for rule in (b"", b"/b/\n"):
            lab.put(r + "/.git/info/exclude", rule)
            got += [own_lost(read, {"b": "100644"}), seen(r, "beside"), taken_by(read, "refs/heads/beside", plain=True)]
            lab.git(r, "switch", "-q", "--no-overwrite-ignore", "beside", check=False)
            got.append(os.path.isdir(lab.path(r, "b/.git")))
        shutil.copytree(lab.path(r), lab.path(r + "-merged"), symlinks=True)
        lab.git(r, "switch", "-q", "beside", check=False)
        got.append(os.path.isdir(lab.path(r, "b/.git")))
        r += "-merged"  # a merge that makes a commit takes it with the option too
        lab.git(r, "commit", "-q", "--allow-empty", "-m", "ours")
        got.append(taken_by(inert(lab.path(r), lab.env), "refs/heads/beside", True, plain=True))
        lab.git(r, "merge", "-q", "--no-edit", "--no-overwrite-ignore", "beside", check=False)
        got.append(os.path.isdir(lab.path(r, "b/.git")))
        for tracks in (False, True):
            r = "way-clone-%d" % tracks
            lab.git(lab.tmp, "init", "-q", "-b", "main", r)
            lab.put(r + "/a", b"a\n")
            lab.commit(r, "one")
            lab.git(r, "switch", "-q", "-c", "other")
            lab.put(r + "/b", b"theirs\n")
            lab.commit(r, "two")
            lab.git(r, "switch", "-q", "main")
            if tracks:
                lab.put(r + "/b/x", b"x\n")
                lab.commit(r, "three")
            else:
                lab.git(r, "sparse-checkout", "set", "--no-cone", "/*")
            lab.git(lab.tmp, "init", "-q", r + "/b")
            got.append(seen(r, "other"))
            lab.git(r, "switch", "-q", "--no-overwrite-ignore", "other")
            got.append(os.path.isdir(lab.path(r, "b/.git")))
        if got != [clone, {}, {}, True, clone, {}, clone, True, False, clone, False, clone, False, clone, False]:
            wrong.append(("a clone", got))
        # by a caller whose environment names the outer repository, and with a filter in the submodule's own configuration, which is not run
        r = world()
        lab.put("%s/.git/modules/%s/config" % (r, sub), b'[filter "evil"]\n\tclean = mark-clean\n', "ab")
        lab.put("%s/.git/modules/%s/info/attributes" % (r, sub), b"* filter=evil\n")
        works["changed"][0](r)
        lab.before("none")
        got = taken_by(inert(lab.path(r), {**lab.env, "GIT_DIR": lab.path(r, ".git"), "GIT_WORK_TREE": lab.path(r)}), "file"), lab.marks()
        works["ignored"][0](again := world())
        got += (taken_by(inert(lab.path(again), {**lab.env, "GIT_DIR": lab.path(again, ".git"), "GIT_WORK_TREE": lab.path(again)}), "file"),)
        if got != ({sub: Own(sub, True, 0)}, [], {sub: Own(sub, True, 0)}):
            wrong.append(("a caller's own environment, and a filter", got))
        # a tree somebody made by hand, with a name git writes nowhere: nothing outside the repository is looked at
        made_by_hand = lab.git(r, "mktree", input=b"100644 blob %s\t..\n100644 blob %s\t.git\n" % ((text.encode(),) * 2)).stdout.decode().strip()
        lab.git(r, "update-ref", "refs/heads/by-hand", lab.git(r, "commit-tree", made_by_hand, "-p", "HEAD", "-m", "by hand").stdout.decode().strip())
        if (got := (brings(inert(lab.path(r), lab.env), "by-hand"), seen(r, "by-hand"))) != ({}, {}):
            wrong.append(("by hand", got))
        # a merge: what HEAD holds already, what it has parted from, a folder renamed on one side, a conflict's second file, and its store
        r = world()
        works["ignored"][0](r)
        lab.git(r, "commit", "-q", "--allow-empty", "-m", "on")
        if (got := [seen(r, rev, True) for rev in ("main~1", "file", "beside")]) != [{}, {sub: Own(sub, True, 0)}, {}]:
            wrong.append(("merges", got))
        lab.git(lab.tmp, "init", "-q", "-b", "main", "way-moved")
        for n in range(4):
            lab.put("way-moved/old/f%d" % n, b"text %d\n" % n * 9)
        lab.commit("way-moved", "one")
        lab.git("way-moved", "switch", "-q", "-c", "theirs")
        lab.put("way-moved/old/more", b"theirs\n")
        lab.put("way-moved/two", b"theirs\n")
        lab.commit("way-moved", "theirs")
        lab.git("way-moved", "switch", "-q", "main")
        lab.git("way-moved", "mv", "old", "new")
        lab.put("way-moved/two/x", b"ours\n")
        lab.commit("way-moved", "ours")
        store = lab.path("way-moved/.git/objects")
        lab.git("way-moved", "update-ref", "refs/remotes/origin/theirs", "theirs")
        objects, got = sorted(os.listdir(store)), [brings(inert(lab.path("way-moved"), lab.env), rev, True) for rev in ("refs/remotes/origin/theirs", "refs/heads/theirs")]
        lab.git("way-moved", "switch", "-q", "theirs")
        got.append(brings(inert(lab.path("way-moved"), lab.env), "refs/heads/main", True))
        both = {rev: "two~" + lab.id("way-moved", rev) for rev in ("main", "theirs")}  # a pull's name for it
        want = [["new/more", both["theirs"], "two~origin_theirs"], ["new/more", both["theirs"], "two~theirs"]]
        if lab.version >= (2, 38) and ([sorted(x) for x in got[:2]] != [sorted(x) for x in want] or not {"two/x", both["theirs"], "two~HEAD"} <= set(got[2])
                                       or sorted(os.listdir(store)) != objects):
            wrong.append(("a renamed folder and a second file", got))
        # a clone that lacks the folders of the commit: nothing where nothing is held, and no answer where something is
        lab.git(base, "config", "uploadpack.allowFilter", "true")
        lab.git(lab.tmp, "clone", "-q", "--filter=tree:0", "file://" + lab.path(base), "way-treeless")
        lab.git("way-treeless", "-c", "protocol.file.allow=always", "submodule", "--quiet", "update", "--init")
        got = [told("way-treeless", "origin/file")[:2]]
        works["ignored"][0]("way-treeless")
        got.append(told("way-treeless", "origin/file")[:2])
        if got != [(0, []), (NOT_READ, [])]:
            wrong.append(("treeless", got))
        for args in ((), ("--merge",), ("file", "main"), ("--file",), ("nowhere",), ("main:a",)):
            if told(base, *args)[:2] != (NOT_READ, []):
                wrong.append(("usage", args, told(base, *args)))
        return _problem(not wrong, *wrong)

    def a_move_in_a_sparse_checkout():
        """There git writes over what it does not track, where it refuses to in any other checkout: taken_by() names each such file, an
        ignored one too, and a folder, by its own path; none the sparse patterns leave out, which git leaves alone, and none where
        the checkout is whole. The command printed keeps it, and the move goes through after it."""
        wrong = []
        shapes = {"q/new.md": ("q/new.md", "q/new.md"), "q/n.log": ("q/n.log", "q/n.log"), "top.md": ("top.md", "top.md"), "q/fold": ("q/fold/mine.md", "q/fold"),
                  "q/build": ("q/build/deep/mine.log", "q/build"), "q/a/b.md": ("q/a", "q/a"), "q/mixed": ("q/mixed/mine.md", "q/mixed/mine.md"),
                  "z/new.md": ("z/new.md", None), "q/f.md": ("q/f.md", None)}
        for theirs, (mine, named) in shapes.items():
            for how in ((), ("set", "q"), ("set", "--no-cone", "/q/", "/*.md", "/.gitignore")):
                r = "sparse-%d" % len(os.listdir(lab.tmp))
                lab.git(lab.tmp, "init", "-q", "-b", "main", r)
                for name in ("q/f.md", "z/f.md", "t.md", *(("q/mixed/kept.md",) if theirs == "q/mixed" else ())):
                    lab.put(r + "/" + name, b"x\n")
                lab.put(r + "/.gitignore", b"*.log\nbuild/\n")
                lab.commit(r, "one")
                lab.git(r, "switch", "-q", "-c", "other")
                if theirs == "q/mixed":
                    lab.git(r, "rm", "-q", "-r", theirs)
                lab.put(r + "/" + theirs, b"theirs\n")
                lab.git(r, "add", "-A", "-f")
                lab.git(r, "commit", "-q", "-m", "two")
                lab.git(r, "switch", "-q", "main")
                if how:
                    lab.git(r, "sparse-checkout", *how)
                lab.put(r + "/" + mine, b"mine\n")
                want = {named: Own(named, False, SPARSE)} if how and named else {}
                got = [taken_by(inert(lab.path(r), lab.env), "refs/heads/other", merge) for merge in (False, True)]
                if got != [want] * 2 and (named or lab.version >= (2, 41)):  # before it git does not tell what the patterns leave out
                    wrong.append((theirs, how, got))
                if how and named:
                    said = os.fsdecode(lab.cli("-C", lab.path(r), "taken-by", "refs/heads/other").stdout).splitlines()
                    done = lab.start(["sh", "-c", said[1]]) if len(said) == 2 else None
                    where = done.stdout.decode().strip().replace("kept in ", "") if done else "nowhere"
                    held = os.path.join(where, os.path.basename(named), os.path.relpath(mine, named)) if mine != named else os.path.join(where, os.path.basename(named))
                    if not os.path.isfile(held) or lab.git(r, "switch", "-q", "--no-overwrite-ignore", "other", check=False).returncode or not os.path.isfile(lab.path(r, theirs)):
                        wrong.append((theirs, how, said, done))
        # with core.ignoreCase git hides a file beside a tracked one whose name differs in case alone, and writes over it here all the same
        if not lab.folds:
            r = "sparse-twins"
            lab.git(lab.tmp, "init", "-q", "-b", "main", r)
            lab.put(r + "/q/f.md", b"x\n")
            lab.commit(r, "one")
            lab.git(r, "switch", "-q", "-c", "other")
            lab.put(r + "/q/F.md", b"theirs\n")
            lab.git(r, "-c", "core.ignoreCase=false", "add", "-A")
            lab.git(r, "commit", "-q", "-m", "two")
            lab.git(r, "switch", "-q", "main")
            lab.git(r, "sparse-checkout", "set", "--no-cone", "/*")
            lab.put(r + "/q/F.md", b"mine\n")
            if (got := taken_by(inert(lab.path(r), lab.env), "refs/heads/other")) != {"q/F.md": Own("q/F.md", False, SPARSE)}:
                wrong.append(("beside one in another case", got))
        # a clone in such a folder is own_lost's to name; a submodule that comes to a folder takes nothing in it; and a tracked file that
        # goes to capitals is none git does not track, on a disk that finds it by both names
        r = "sparse-more"
        lab.git(lab.tmp, "init", "-q", "-b", "main", r)
        lab.put(r + "/t.md", b"x\n")
        lab.commit(r, "one")
        blob, env = lab.git(r, "hash-object", "-w", "t.md").stdout.decode().strip(), {**lab.env, "GIT_INDEX_FILE": lab.path(r, ".git", "next")}
        for name, entry in (("file", "100644,%s,d" % blob), ("module", "160000,%s,d" % ("1" * 40)), ("capitals", "100644,%s,T.md" % blob)):
            lab.git(r, "read-tree", "HEAD", env=env)
            lab.git(r, "-c", "core.ignorecase=false", *(("rm", "-q", "--cached", "t.md") if name == "capitals" else ("status",)), env=env)
            lab.git(r, "-c", "core.ignorecase=false", "update-index", "--add", "--cacheinfo", entry, env=env)
            tree = lab.git(r, "write-tree", env=env).stdout.decode().strip()
            lab.git(r, "update-ref", "refs/heads/" + name, lab.git(r, "commit-tree", tree, "-p", "HEAD", "-m", name).stdout.decode().strip())
        lab.git(r, "sparse-checkout", "set", "--no-cone", "/*")
        lab.git(lab.tmp, "init", "-q", r + "/d/clone")
        lab.put(r + "/d/clone/mine", b"mine\n")
        got = [taken_by(inert(lab.path(r), lab.env), "refs/heads/" + name) for name in ("file", "module", "capitals")]
        if got != [{"d/clone": Own("d/clone", False, 1)}, {}, {}]:
            wrong.append(("a clone, a submodule, capitals", got))
        lab.put(r + "/d/mine", b"mine\n")
        if (got := taken_by(inert(lab.path(r), lab.env), "refs/heads/module")) != {} or lab.git(r, "switch", "-q", "module", check=False).returncode or not os.path.isfile(lab.path(r, "d/mine")):
            wrong.append(("a submodule comes to a folder", got))
        # a file that comes where a folder stands is written under a pattern for that folder too, `/q/`, which `check-rules` says leaves a file out
        for n, (pattern, mine) in enumerate((("/q/", "q/sub/mine.md"), ("q/", "q/i.log"), ("/q/", None))):
            r = "sparse-slash-%d" % n
            lab.git(lab.tmp, "init", "-q", "-b", "main", r)
            lab.put(r + "/q/f.md", b"x\n")
            lab.put(r + "/t.md", b"x\n")
            lab.put(r + "/.gitignore", b"*.log\n")
            lab.commit(r, "one")
            lab.git(r, "switch", "-q", "-c", "other")
            lab.git(r, "rm", "-q", "-r", "q")
            lab.put(r + "/q", b"theirs\n")
            lab.commit(r, "two")
            lab.git(r, "switch", "-q", "main")
            lab.git(r, "sparse-checkout", "set", "--no-cone", pattern, "/*.md", "/.gitignore")
            if mine:
                lab.put(r + "/" + mine, b"mine\n")
            if (got := taken_by(inert(lab.path(r), lab.env), "refs/heads/other")) != ({mine: Own(mine, False, SPARSE)} if mine else {}):
                wrong.append(("a folder's own pattern", pattern, mine, got))
        # a clean submodule whose files the commit holds itself: nothing is lost with it; a changed file in it is own_lost's to name
        r = "sparse-vendored"
        lab.git(lab.tmp, "init", "-q", r + "-lib")
        lab.put(r + "-lib/x", b"one\n")
        lab.commit(r + "-lib", "one")
        lab.git(lab.tmp, "init", "-q", "-b", "main", r)
        lab.git(r, "-c", "protocol.file.allow=always", "submodule", "--quiet", "add", lab.path(r + "-lib"), "s")
        lab.commit(r, "one")
        lab.git(r, "switch", "-q", "-c", "other")
        lab.git(r, "rm", "-q", "-f", "s")
        lab.put(r + "/s/x", b"vendored\n")
        lab.commit(r, "two")
        shutil.rmtree(lab.path(r, "s"))
        lab.git(r, "switch", "-q", "-f", "main")
        lab.git(r, "-c", "protocol.file.allow=always", "submodule", "--quiet", "update", "--init")
        lab.git(r, "sparse-checkout", "set", "--no-cone", "/*")
        got = [taken_by(inert(lab.path(r), lab.env), "refs/heads/other")]
        lab.put(r + "/s/x", b"mine\n")
        got.append(taken_by(inert(lab.path(r), lab.env), "refs/heads/other"))
        if got != [{}, {"s/x": Own("s", True, None)}]:
            wrong.append(("a submodule's files", got))
        # a loose folder with a clone in it: the one command moves both, so there is one
        r = "sparse-more"
        lab.git(r, "switch", "-q", "main")
        lab.put(r + "/d/mine", b"mine\n")
        got = lab.cli("-C", lab.path(r), "taken-by", "refs/heads/file")
        if (got.returncode, got.stdout.count(b"Not moved: "), got.stdout.count(b"mv -n -- ")) != (1, 1, 1):
            wrong.append(("a clone in a loose folder", got))
        # a name no line can show: the reason stands all the same, and says to move it by hand
        shutil.rmtree(lab.path(r, "d"))
        odd = "my\u00a0notes.md"
        lab.git(r, "update-ref", "refs/heads/odd", lab.git(r, "commit-tree", lab.git(r, "mktree", input=("100644 blob %s\t%s\n" % (blob, odd)).encode()).stdout.decode().strip(),
                                                          "-p", "HEAD", "-m", "odd").stdout.decode().strip())
        lab.put(r + "/" + odd, b"mine\n")
        got = lab.cli("-C", lab.path(r), "taken-by", "refs/heads/odd")
        if (got.returncode, got.stderr, got.stdout.count(b"\n")) != (1, b"", 1) or not got.stdout.startswith(b"Not moved: odd puts a file where ") or b"Move it out by hand" not in got.stdout:
            wrong.append(("a name no line can show", got))
        # one file in the way of several paths, of which the patterns leave some out: it counts where one of them is written, whichever is last
        for n, (patterns, names) in enumerate(((("/*", "!/a/z.md"), ["a/b.md", "a/z.md"]), (("/*", "!/a/b.md"), ["a/b.md", "a/z.md"]), (("/*", "!/a/"), ["a/b.md", "a/z.md"]))):
            r = "sparse-several-%d" % n
            lab.git(lab.tmp, "init", "-q", "-b", "main", r)
            lab.put(r + "/t.md", b"x\n")
            lab.commit(r, "one")
            lab.git(r, "switch", "-q", "-c", "other")
            for name in names:
                lab.put(r + "/" + name, b"theirs\n")
            lab.commit(r, "two")
            lab.git(r, "switch", "-q", "main")
            lab.git(r, "sparse-checkout", "set", "--no-cone", *patterns)
            lab.put(r + "/a", b"mine\n")
            got = taken_by(inert(lab.path(r), lab.env), "refs/heads/other")
            if got != ({} if n == 2 else {"a": Own("a", False, SPARSE)}) and (n < 2 or lab.version >= (2, 41)):
                wrong.append(("several", patterns, got))
        # a clone that lacks the folders of the commit: no answer where it holds what git does not track, an ignored file too, and nothing where it does not
        lab.git(r, "config", "uploadpack.allowFilter", "true")
        lab.git(lab.tmp, "clone", "-q", "--filter=tree:0", "--sparse", "-b", "main", "--single-branch", "file://" + lab.path(r), "sparse-treeless")
        lab.git("sparse-treeless", "fetch", "-q", "--filter=tree:0", "origin", "+refs/heads/other:refs/remotes/origin/other")
        for held in (None, "a", "i.log"):
            if held:
                lab.put("sparse-treeless/" + held, b"mine\n")
                lab.put("sparse-treeless/.git/info/exclude", b"*.log\n")
            code = lab.cli("-C", lab.path("sparse-treeless"), "taken-by", "origin/other")
            if (code.returncode, code.stdout) != (NOT_READ if held else 0, b""):
                wrong.append(("treeless", held, code))
            if held:
                os.remove(lab.path("sparse-treeless", held))
        lab.put("sparse-treeless/a", b"mine\n")
        lab.git("sparse-treeless", "sparse-checkout", "disable")
        if (code := lab.cli("-C", lab.path("sparse-treeless"), "taken-by", "origin/other").returncode) != 0:  # git refuses there by itself
            wrong.append(("treeless, a whole checkout", code))
        lab.git("sparse-treeless", "add", "a")
        if (code := lab.cli("-C", lab.path("sparse-treeless"), "taken-by", "origin/other")).returncode != NOT_READ or b"files are staged" not in code.stderr:
            wrong.append(("treeless, a staged file", code))
        lab.git("sparse-treeless", "reset", "-q")
        lab.git("sparse-treeless", "sparse-checkout", "set", "--no-cone", "/*")
        lab.git("sparse-treeless", "add", "-N", "--sparse", "a")
        if (code := lab.cli("-C", lab.path("sparse-treeless"), "taken-by", "origin/other")).returncode != NOT_READ or b"files are staged" not in code.stderr:
            wrong.append(("treeless, git add -N in a sparse checkout", code))
        lab.git("sparse-treeless", "sparse-checkout", "disable")
        lab.git("sparse-treeless", "add", "a")
        lab.git("sparse-treeless", "symbolic-ref", "HEAD", "refs/heads/unborn")
        if (code := lab.cli("-C", lab.path("sparse-treeless"), "taken-by", "origin/other")).returncode != NOT_READ or b"files are staged" not in code.stderr:
            wrong.append(("treeless, a branch with no commit", code))
        return _problem(not wrong, *wrong)

    def a_refused_merge_puts_back():
        """Where git refuses a merge that is no fast-forward it puts back each file HEAD holds, over what stands in its place: put_back()
        names that, touched by the other side or not, in a sparse checkout and a whole one, a clone too; not for a fast-forward,
        which puts nothing back, nor what the patterns leave out, nor a file changed or untracked in its own place, which git
        keeps -- save, with anything staged, one the patterns leave out. The command told() gives keeps it, and the merge
        refused then takes nothing. `taken-by --merge` is silent on all of it: the merges it stands ahead of are --ff-only."""
        wrong = []
        slash, out = ("/a", "/in/", "/q/", "/d/"), ("/a", "/in/")

        def folder(r):
            with contextlib.suppress(FileNotFoundError):
                os.remove(lab.path(r, "q"))
            lab.put(r + "/q/c/mine", b"mine\n")

        def ignored(r):
            os.remove(lab.path(r, "q"))
            lab.put(r + "/q/i.log", b"mine\n")

        def clone(r):
            os.remove(lab.path(r, "q"))
            lab.git(lab.tmp, "init", "-q", r + "/q")
            lab.put(r + "/q/mine", b"mine\n")

        def file(r):
            shutil.rmtree(lab.path(r, "d"))
            lab.put(r + "/d", b"mine\n")

        def same(r):
            lab.git(r, "rm", "-q", "--cached", "q")
            lab.put(r + "/q", b"mine\n")

        def empty(r):
            os.remove(lab.path(r, "q"))
            os.mkdir(lab.path(r, "q"))

        def left_out(*staged):
            def do(r):
                lab.put(r + "/q", b"mine\n")
                for at in staged:
                    lab.put(r + "/" + at, b"staged\n")
                    lab.git(r, "add", "--sparse", at)
            return do

        def deletion(r):
            left_out()(r)
            lab.git(r, "rm", "-q", "in/x")

        def let_in(r):
            lab.put(r + "/d/y", b"mine\n")
            lab.put(r + "/new", b"staged\n")
            lab.git(r, "add", "new")
        worlds = (("changed and left out, one staged", "a", out, left_out("in/new"), "q", "q"), ("changed and left out, a deletion staged", "a", out, deletion, "q", "q"),
                  ("staged, changed again and left out", "a", out, lambda r: (left_out("q")(r), lab.put(r + "/q", b"mine\n")), "q", "q"),
                  ("changed and left out, nothing staged", "a", out, left_out(), None, "q"), ("changed and let in, one staged", "a", slash + ("/new",), let_in, None, "d/y"),
                  ("deleted there", "q", None, folder, "q", "q/c/mine"), ("deleted there, sparse", "q", slash, folder, "q", "q/c/mine"),
                  ("untouched", "a", None, folder, "q", "q/c/mine"), ("untouched, sparse", "a", slash, folder, "q", "q/c/mine"),
                  ("ignored files", "a", None, ignored, "q", "q/i.log"), ("a clone", "a", None, clone, "q", "q/mine"),
                  ("a file for a folder", "a", None, file, "d", "d"), ("left out", "a", out, folder, None, "q/c/mine"),
                  ("a file in its place", "a", None, same, None, "q"), ("an empty folder", "a", None, empty, None, None), ("nothing", "a", slash, None, None, None))
        for what, theirs, patterns, do, named, mine in worlds:
            for ahead in (True, False):
                r = "back-%d" % len(os.listdir(lab.tmp))
                lab.git(lab.tmp, "init", "-q", "-b", "main", r)
                for name in ("a", "q", "in/x", "d/y"):
                    lab.put(r + "/" + name, b"x\n")
                lab.put(r + "/.git/info/exclude", b"*.log\n")
                lab.commit(r, "one")
                lab.git(r, "switch", "-q", "-c", "other")
                if theirs == "q":
                    lab.git(r, "rm", "-q", "q")
                else:
                    lab.put(r + "/a", b"theirs\n")
                lab.commit(r, "two")
                lab.git(r, "switch", "-q", "main")
                if ahead:
                    lab.put(r + "/in/x", b"ours\n")
                    lab.commit(r, "three")
                if patterns:
                    lab.git(r, "sparse-checkout", "set", "--no-cone", *patterns)
                if do:
                    do(r)
                lab.put(r + "/a", b"changed\n")
                read, leaves = inert(lab.path(r), lab.env), "left out, " in what or what.endswith("again and left out")
                want = {named: Own(named, False, LEFT_OUT if leaves else PUT_BACK)} if named and ahead else {}
                got = put_back(read, "refs/heads/other"), taken_by(read, "refs/heads/other", True), taken_by(read, "refs/heads/other")
                if got != (want, {}, {}):
                    wrong.append((what, ahead, got))
                    continue
                if lab.version < (2, 38) or not mine:  # git before it puts nothing back
                    continue
                where = lab.path(r)
                if want:
                    shutil.copytree(where, where + "-plain", symlinks=True)
                    lab.git(r + "-plain", "merge", "-q", "--no-edit", "other", check=False)
                    said = globals()["told"](read, named, want[named], "refs/heads/other")  # this function has another told()
                    done = lab.start(["sh", "-c", said[1]])
                    if os.path.isfile(where + "-plain/" + mine) or (" leave out" if leaves else " puts back ") not in said[0]:
                        wrong.append((what, "plain git keeps it, or the words", said))
                    where = done.stdout.decode().strip().replace("kept in ", "") or "nowhere"
                lab.git(r, "merge", "-q", "--no-edit", *([] if ahead else ["--ff-only"]), "other", check=False)
                try:
                    with open(os.path.join(where, mine), "rb") as fh:
                        kept = fh.read() == b"mine\n"
                except OSError:
                    kept = False
                if not kept:
                    wrong.append((what, ahead, "is lost"))
        # a tree made by hand holds paths git writes nowhere, one that leads out of the repository first: none is looked at or named
        r = "back-made"
        lab.git(lab.tmp, "init", "-q", "-b", "main", r)
        lab.put(r + "/a", b"x\n")
        lab.commit(r, "one")
        lab.git(r, "branch", "other")
        lab.git(r, "commit", "-q", "--allow-empty", "-m", "two")
        lab.git(r, "update-ref", "refs/heads/other", lab.git(r, "commit-tree", "HEAD^{tree}", "-p", "other", "-m", "theirs").stdout.decode().strip())
        text = lab.git(r, "hash-object", "-w", "a").stdout.decode().strip()

        def tree(*entries):
            return lab.git(r, "mktree", input="".join("%s %s\t%s\n" % ("040000 tree" if len(e) > 2 else "100644 blob", e[1], e[0]) for e in entries).encode()).stdout.decode().strip()
        out, inner = tree(("back-out", text), ("back-file", text)), tree(("x", text))
        beyond = tree(("back-file", inner, 1))
        lab.put("back-out/mine", b"mine\n")
        lab.put("back-file", b"mine\n")
        lab.put(r + "/q/mine", b"mine\n")
        for entries, want in (((("..", out, 1),), []), ((("..", beyond, 1),), []), ((("..", text), (".git", text)), []), (((".GIT", inner, 1), ("a", tree(("..", out, 1)), 1)), []),
                              ((("..", out, 1), (".git", text), ("q", text)), ["q"])):
            lab.git(r, "update-ref", "HEAD", lab.git(r, "commit-tree", tree(*entries), "-p", "HEAD", "-m", "made").stdout.decode().strip())
            got = sorted(put_back(inert(lab.path(r), lab.env), "refs/heads/other"))
            if got != want:
                wrong.append(("a tree made by hand", entries, got))
        # behind a switch, what HEAD names by then counts, and not what it names here
        lab.git(r, "branch", "start")
        lab.git(r, "symbolic-ref", "HEAD", "refs/heads/other")
        got = [sorted(put_back(inert(lab.path(r), lab.env), "refs/heads/other", start=start)) for start in (None, "refs/heads/start", "refs/heads/other")]
        if got != [[], ["q"], []]:
            wrong.append(("behind a switch", got))
        return _problem(not wrong, *wrong)

    def what_is_staged_goes_too():
        """A switch and a fast-forward take away what is staged, and unchanged since, where the commit has a file at a folder above it, or
        lacks the file HEAD has there, and what is staged and gone from the disk where a folder comes: `taken-by` names the place.
        It says nothing where git refuses by itself, for a file changed again, one git add -N, an untracked one beside it or the
        same path with other content, nor where it keeps it. The command printed keeps what is staged, and the move goes through."""
        wrong = []

        def write(r, *paths, text=b"mine\n"):
            for p in paths:
                lab.put(r + "/" + p, text)

        def staged(*paths):
            def do(r):
                write(r, *paths)
                lab.git(r, "add", "--sparse", *paths)
            return do

        def then(first, *more):
            def do(r):
                first(r)
                for step in more:
                    step(r)
            return do

        def gone(p):
            return lambda r: os.remove(lab.path(r, p))

        def bare(p):
            return lambda r: shutil.rmtree(lab.path(r, p))

        def git(*args):
            return lambda r: lab.git(r, *args)
        def filtered_(r):  # its file on the disk is not what the index holds, as with git-lfs
            lab.git(r, "config", "filter.first.clean", "sed 1q")
            lab.put(r + "/.git/info/attributes", b"*.bin filter=first\n")
            write(r, "f/new.bin", text=b"mine\nmore\n")
            lab.git(r, "add", "f/new.bin")

        def conflict(r):
            for at, text in (("theirs", b"1\n"), ("main", b"2\n")):
                lab.git(r, "switch", "-q", *(["-c"] if at == "theirs" else []), at)
                write(r, "a", text=text)
                lab.git(r, "commit", "-q", "-a", "-m", at)
            lab.git(r, "merge", "-q", "theirs", check=False)
            staged("n/s")(r)
        new, folded = staged("n/s"), then(gone("q"), staged("q/s"), git("add", "-A"))
        filed = then(bare("f"), staged("f"), git("add", "-A"))
        theirs = {"file n": lambda r: write(r, "n", text=b"theirs\n"), "file f": then(bare("f"), lambda r: write(r, "f", text=b"theirs\n")), "no q": gone("q"),
                  "q/x": then(gone("q"), lambda r: write(r, "q/x", text=b"theirs\n")), "q/s": then(gone("q"), lambda r: write(r, "q/s", text=b"theirs\n")),
                  "other q": lambda r: write(r, "q", text=b"theirs\n"), "n/x": lambda r: write(r, "n/x", text=b"theirs\n"), "n/s": lambda r: write(r, "n/s", text=b"theirs\n"),
                  "the same n/s": lambda r: write(r, "n/s"), "no f": bare("f"), "no f/g": gone("f/g"), "f/x": lambda r: write(r, "f/x", text=b"theirs\n"), "a": lambda r: write(r, "a", text=b"theirs\n"),
                  "d/m": then(bare("d/m"), lambda r: write(r, "d/m", text=b"theirs\n")), "the same N": lambda r: write(r, "N"), "Q/x": then(gone("q"), lambda r: write(r, "Q/x", text=b"theirs\n")),
                  "N": lambda r: write(r, "N", text=b"theirs\n"), "N/x": lambda r: write(r, "N/x", text=b"theirs\n"), "q/m": then(gone("q"), lambda r: write(r, "q/m", text=b"theirs\n")), "f/g": lambda r: write(r, "f/g", "f/x", text=b"theirs\n")}
        worlds = (("saved again under a filter", filtered_, "file f", None, "f"), ("git add -N elsewhere", then(new, lambda r: write(r, "z"), git("add", "-N", "z")), "file n", None, "n"),
                  ("a conflict", conflict, "file n", None, None), ("a new file", new, "file n", None, "n"), ("a rename", then(git("mv", "q", "moved"), staged("n/s")), "file n", None, "n"),
                  ("two of them", staged("n/s", "n/m/t"), "file n", None, "n"), ("one of a folder's", staged("f/new"), "file f", None, "f"),
                  ("a change", staged("f/g"), "file f", None, "f"), ("q made a folder, q gone there", folded, "no q", None, "q"),
                  ("q made a folder, one there", folded, "q/x", None, "q"), ("q made a folder, the same path", folded, "q/s", None, "q"),
                  ("q made a folder, sparse", folded, "no q", ("/*",), "q"), ("gone from the disk", then(staged("n"), gone("n")), "n/x", None, "n"),
                  ("f made a file, gone from the disk", then(filed, gone("f")), "f/x", None, "f"),
                  ("f made a file, gone, and f/g changed there", then(filed, gone("f")), "f/g", None, None),
                  ("gone from a folder of HEAD's", then(staged("f/new"), gone("f/new")), "file f", None, "f"),
                  ("one there, one gone", then(staged("f/new", "f/k/two"), gone("f/new")), "file f", None, "f"),
                  ("q made a folder, one gone", then(folded, staged("q/t"), gone("q/t")), "no q", None, "q"),
                  ("q made a folder, gone", then(folded, bare("q")), "no q", None, None), ("a change, gone", then(staged("f/g"), gone("f/g")), "file f", None, "f"),
                  ("gone, its folder there", then(new, gone("n/s")), "file n", None, "n"),
                  ("changed again", then(new, lambda r: write(r, "n/s", text=b"mine\nmore\n")), "file n", None, None), ("git add -N", then(lambda r: write(r, "n/s"), git("add", "-N", "n/s")), "file n", None, None),
                  ("an untracked one beside it", then(new, lambda r: write(r, "n/u")), "file n", None, None), ("one beside it changed", then(staged("n/s", "n/t"), lambda r: write(r, "n/t", text=b"mine\nmore\n")), "file n", None, None),
                  ("one of a folder's, sparse", staged("f/new"), "file f", ("/*",), "f"), ("a file for a folder, sparse", staged("n"), "n/x", ("/*",), "n"),
                  ("a file for a folder, left out", staged("n"), "n/x", ("/a",), "n"),
                  ("a link in its place, sparse", then(staged("n"), gone("n"), lambda r: os.symlink("a", lab.path(r, "n"))), "n/x", ("/*",), "n"),
                  ("a link in its place", then(staged("n"), gone("n"), lambda r: os.symlink("a", lab.path(r, "n"))), "n/x", None, None), ("git add -N, sparse", then(lambda r: write(r, "n"), git("add", "-N", "--sparse", "n")), "n/x", ("/*",), "n"),
                  ("changed again, sparse", then(staged("n"), lambda r: write(r, "n", text=b"mine\nmore\n")), "n/x", ("/*",), "n"),
                  ("changed again, left out", then(staged("n"), lambda r: write(r, "n", text=b"mine\nmore\n")), "n/x", ("/a",), "n"),
                  ("an untracked one beside it, sparse", then(folded, lambda r: write(r, "q/u")), "no q", ("/*",), None),
                  ("two places, and an untracked one", then(gone("q"), staged("q/m/s"), git("add", "-A"), lambda r: write(r, "q/u")), "q/m", None, None),
                  ("one two folders down, sparse", staged("f/r/new"), "file f", ("/*",), "f"),
                  ("git add -N, and gone", then(lambda r: write(r, "n"), git("add", "-N", "n"), gone("n")), "n/x", None, None),
                  ("the same path", new, "n/s", None, None), ("the same path and content", new, "the same n/s", None, None), ("a new file, sparse", new, "file n", ("/*",), None),
                  ("gone, a file comes", then(new, bare("n")), "file n", None, None), ("a file for a folder", staged("n"), "n/x", None, "n" if lab.ignores else None),
                  ("a file for a folder, changed again", then(staged("n"), lambda r: write(r, "n", text=b"mine\nmore\n")), "n/x", None, None), ("f made a file, a folder there", filed, "f/x", None, "f" if lab.ignores else None),
                  ("as staged, its folder in capitals there", new, "N", None, "n" if lab.folds else None), ("as staged, in capitals there", staged("n"), "N", None, "n" if lab.folds else None),
                  ("as staged, a folder in capitals there", staged("n"), "N/x", None, "n" if lab.folds else None), ("the same text in capitals there", staged("n"), "the same N", None, None),
                  ("changed since, in capitals there", then(staged("n"), lambda r: write(r, "n", text=b"mine\nmore\n")), "N", None, "n" if lab.folds else None),
                  ("gone from the disk, a folder there since", then(staged("n"), gone("n"), lambda r: write(r, "n/u", text=b"other\n")), "n/x", None, "n"),
                  ("renamed in case", git("mv", "q", "Q"), "a", None, None), ("renamed in case, a folder there", git("mv", "q", "Q"), "Q/x", None, None),
                  ("renamed in case and changed, a folder there", then(git("mv", "q", "Q"), staged("Q")), "Q/x", None, "Q" if lab.ignores else None),
                  ("renamed in case beside it", then(git("mv", "f/g", "f/G"), staged("f/s")), "file f", None, "f"),
                  ("d made a file, one in it there", then(bare("d"), staged("d"), git("add", "-A")), "d/m", None, "d" if lab.ignores else None),
                  ("d made a file and gone, one in it there", then(bare("d"), staged("d"), git("add", "-A"), gone("d")), "d/m", None, "d"), ("git add -N, in capitals there", then(lambda r: write(r, "n/s"), git("add", "-N", "n/s")), "N", None, "n" if lab.folds else None),
                  ("changed again, sparse, in capitals there", then(staged("n"), lambda r: write(r, "n", text=b"mine\nmore\n")), "N", ("/*",), "n" if lab.folds else None),
                  ("git add -N, sparse, in capitals there", then(lambda r: write(r, "n"), git("add", "-N", "--sparse", "n")), "N/x", ("/*",), "n" if lab.folds else None),
                  ("changed again, in capitals there", then(new, lambda r: write(r, "n/s", text=b"mine\nmore\n")), "N", None, "n" if lab.folds else None),
                  ("f gone from the disk, F a new file, one in f there", then(bare("f"), staged("F")), "f/x", None, "F" if lab.folds else None),
                  ("changed since: q gone from the disk, one in Q new, q changed there", then(gone("q"), staged("Q/s")), "other q", None, "Q" if lab.folds else None),
                  ("q made a folder, q changed there", folded, "other q", None, None), ("a staged deletion", git("rm", "-q", "f/g"), "file f", None, None), ("q made a folder, untouched", folded, "a", None, None), ("a change, deleted there", staged("f/g"), "no f/g", None, None),
                  ("a folder's, deleted there", staged("f/new"), "no f", None, None), ("f made a file", filed, "no f", None, None), ("elsewhere", staged("a2", "f/g", "z/y"), "n/x", None, None))
        for what, do, other, patterns, named in worlds:
            base = "staged-%d" % len(os.listdir(lab.tmp))
            lab.git(lab.tmp, "init", "-q", "-b", "main", base)
            write(base, "a", "q", "f/g", "f/h", "d/m/s", "d/t", text=b"base\n")
            lab.commit(base, "one")
            lab.git(base, "switch", "-q", "-c", "other")
            theirs[other](base)
            lab.git(base, "add", "-A")
            lab.git(base, "commit", "-q", "-m", "two")
            lab.git(base, "switch", "-q", "main")
            if patterns:
                lab.git(base, "sparse-checkout", "set", "--no-cone", *patterns)
            do(base)
            for n, move in enumerate((("switch", "-q", "--no-overwrite-ignore", "other"), ("merge", "-q", "--ff-only", "--no-overwrite-ignore", "other"))):
                if n and lab.ignores and not lab.folds:
                    continue  # the second pass of in_both_cases: git takes the same way for both, and the row is a long one
                r = "%s-%d" % (base, n)
                shutil.copytree(lab.path(base), lab.path(r), symlinks=True)
                lab.git(r, "status", check=False)  # the copies' times into the index, as a person's git status brings them there

                def contents(r):
                    on = {(p, open(lab.path(r, p), "rb").read()) for p in mine(r)[0]}
                    return on | {(p, lab.git(r, "show", ":" + p).stdout) for p in mine(r)[1]}

                def mine(r):
                    on = [os.path.relpath(os.path.join(at, p), lab.path(r)) for at, _, names in os.walk(lab.path(r)) if ".git" not in at.split(os.sep)
                          for p in names if open(os.path.join(at, p), "rb").read(5) == b"mine\n"]
                    return on, [p for p in lab.git(r, "ls-files", "-z").stdout.decode().split("\0") if p and lab.git(r, "show", ":" + p, check=False).stdout[:5] == b"mine\n"]
                again_ = [at for at in ("f/new.bin",) if what.startswith("saved again")]
                for at in again_:
                    os.utime(lab.path(r, at), (2e9, 2e9))
                before = mine(r)
                got = taken_by(inert(lab.path(r), lab.env), "refs/heads/other", bool(n))
                if got != ({named: Own(named, False, STAGED)} if named else {}):
                    wrong.append((what, move[0], got))
                    continue
                if not named:
                    held = contents(r)
                    lab.git(r, *move, check=False)
                    if held - contents(r):
                        wrong.append((what, move[0], "plain git takes it, unnamed", before, mine(r)))
                    continue
                plain = r + "-plain"
                shutil.copytree(lab.path(r), lab.path(plain), symlinks=True)
                lab.git(plain, "status", check=False)
                for at in again_:
                    os.utime(lab.path(plain, at), (2e9, 2e9))
                if (lab.git(plain, *move, check=False).returncode or mine(plain) == before) and not what.startswith("changed since") and not (patterns and named == "f"):  # which q, behind it, saves there
                    wrong.append((what, move[0], "plain git takes nothing", mine(plain)))
                look = ["-C", lab.path(r), "taken-by", *(["--merge"] if n else []), "refs/heads/other"]
                said = os.fsdecode(lab.cli(*look).stdout).splitlines()
                if patterns or what.startswith("git add -N") or what == "renamed in case beside it" and lab.ignores:
                    if len(said) != 1 or "Commit it, or move it out by hand." not in said[0]:
                        wrong.append((what, move[0], "no stash takes it", said))
                    continue
                if what == "a new file" and not _stash_takes(inert(lab.path(r), lab.env)):
                    wrong.append((what, move[0], "asked with no path, as specs_git_handoff.py asks"))
                had = {at + "/" + p for at, ps in zip(("stash", "stash^2"), before) for p in ps if (p + "/").startswith(named + "/")}
                lab.start(["sh", "-c", said[-1]])  # whose exit is 128 for a file gone from the disk, though the stash then holds it
                held = {at + "/" + p for at in ("stash", "stash^2") for p in {*before[0], *before[1]} if lab.git(r, "show", at + ":" + p, check=False).stdout[:5] == b"mine\n"}
                again = lab.cli(*look)
                if not had or not had <= held or again.returncode or lab.git(r, *move, check=False).returncode or lab.git(r, "diff", "--quiet", "HEAD", "other", check=False).returncode:
                    wrong.append((what, move[0], "the command, or the move after it", said, had - held, again, lab.git(r, "status", "--short").stdout))
        # a file HEAD holds, changed and not staged, or staged: git refuses where the commit does not leave it as it is, and takes it where the
        # commit does and brings its name, or its folder's, in another case beside it. The look names it in both, and does not work out which
        # and one in doubt, under a filter nobody ran, counts as changed: git, which looks at no file there, does not run it either
        for what, held, brought, patterns, stages, named, refuses in (
                ("changed: its folder a file there, it is gone", "n/s", {"N": 1}, None, False, "n", True), ("changed: its folder a file there, beside it", "n/s", {"N": 1, "n/s": 0}, None, False, "n", False),
                ("changed: beside it, and changed there", "n/s", {"N": 1, "n/s": 1}, None, False, "n", True), ("changed: renamed there", "n/s", {"N/s": 0}, None, False, "n/s", True),
                ("changed: its folder a file there, beside it, sparse", "n/s", {"N": 1, "n/s": 0}, ("/*",), False, "n", False), ("changed: a file there beside it, sparse", "n", {"N": 1, "n": 0}, ("/*",), False, "n", False),
                ("changed: a folder there beside it, sparse", "n", {"N/x": 1, "n": 0}, ("/*",), False, "n", False), ("changed: gone there, sparse", "n", {"N/x": 1}, ("/*",), False, "n", True),
                ("changed: a file there beside it", "n", {"N": 1, "n": 0}, None, False, "n", True), ("staged: its folder a file there, beside it", "n/s", {"N": 1, "n/s": 0}, None, True, "n", False),
                ("staged: a file there beside it", "n", {"N": 1, "n": 0}, None, True, "n", False), ("filtered, changed: its folder a file there, beside it", "n/s", {"N": 1, "n/s": 0}, None, False, "n", False),
                ("filtered, written again: its folder a file there, beside it", "n/s", {"N": 1, "n/s": 0}, None, False, "n", False),
                ("filtered, changed: a file there beside it, sparse", "n", {"N": 1, "n": 0}, ("/*",), False, "n", False), ("filtered, changed: a file there beside it", "n", {"N": 1, "n": 0}, None, False, "n", True),
                ("changed, and one beside it filtered, written again and gone there", "n/s", {"N": 1, "n/s": 0}, None, False, "n", False),
                ("unchanged: its folder a file there", "n/s", {"N": 1}, None, False, None, False), ("unchanged: renamed there", "n/s", {"N/s": 0}, None, False, None, False)) if lab.folds else ():
            r = "changed-%d" % len(os.listdir(lab.tmp))
            lab.git(lab.tmp, "init", "-q", "-b", "main", r)
            more, again = b"more\n" if what.startswith("filtered") else b"", "written again" in what
            if more:  # a file on the disk is not what the index holds, as with git-lfs
                lab.git(r, "config", "filter.first.clean", "sed 1q")
                lab.put(r + "/.git/info/attributes", b"n filter=first\nn/* filter=first\n")
            write(r, "a", text=b"base\n")
            write(r, held, text=b"base\n" + more)
            beside = [held + ".bin"] if "one beside it filtered" in what else []
            if beside:
                lab.git(r, "config", "filter.first.clean", "sed 1q")
                lab.put(r + "/.git/info/attributes", b"*.bin filter=first\n")
                write(r, *beside, text=b"base\nmore\n")
            lab.commit(r, "one")
            texts = [lab.git(r, "hash-object", "-w", "--stdin", input=text).stdout.decode().strip() for text in (b"base\n", b"theirs\n")]
            env = {**lab.env, "GIT_INDEX_FILE": lab.path(r, ".git", "next")}
            for p, which in {"a": 0, **brought}.items():
                lab.git(r, "-c", "core.ignoreCase=false", "update-index", "--add", "--cacheinfo", "100644,%s,%s" % (texts[which], p), env=env)
            tree = lab.git(r, "write-tree", env=env).stdout.decode().strip()
            lab.git(r, "update-ref", "refs/heads/other", lab.git(r, "commit-tree", tree, "-p", "HEAD", "-m", "two").stdout.decode().strip())
            if patterns:
                lab.git(r, "sparse-checkout", "set", "--no-cone", *patterns)
            write(r, held, text=(b"base\n" if again or what.startswith("unchanged") else b"mine\n") + more)
            if stages:
                lab.git(r, "add", held)
            for n, move in enumerate((("switch", "-q", "--no-overwrite-ignore", "other"), ("merge", "-q", "--ff-only", "--no-overwrite-ignore", "other"))):
                shutil.copytree(lab.path(r), lab.path(r + str(n)), symlinks=True)
                for p in (held, *beside):
                    os.utime(lab.path(r + str(n), p), (2e9, 2e9))
                read = inert(lab.path(r + str(n)), lab.env)
                got = taken_by(read, "refs/heads/other", bool(n))
                left = lab.git(r + str(n), *move, check=False).returncode
                there = b"mine\n" + more in [open(os.path.join(at, p), "rb").read() for at, _, names in os.walk(read.repo) if ".git" not in at.split(os.sep) for p in names]
                if got != ({named: Own(named, False, STAGED)} if named else {}) or bool(left) != refuses or there != refuses:
                    wrong.append((what, move[0], got, left, there))
            if named and not patterns:  # the stash the line prints holds the change, and the move goes through
                for p in (held, *beside):  # a time of its own: git asks a file of the index's own second each time anew
                    os.utime(lab.path(r, p), (1e9, 1e9))
                read = inert(lab.path(r), lab.env)
                lab.start(["sh", "-c", globals()["told"](read, named, Own(named, False, STAGED), "refs/heads/other")[1]])
                if not again and lab.git(r, "show", "stash:" + held, check=False).stdout != b"mine\n" or taken_by(read, "refs/heads/other") or lab.git(r, "switch", "-q", "other", check=False).returncode:
                    wrong.append((what, "the command", lab.git(r, "status", "--short").stdout))
        # a merge that makes a commit: git refuses it with anything staged, and else takes a change nobody staged. The look names that in one a
        # person is given; a run's own is --ff-only, which git refuses
        for stages in ((), ("n/s",), ("new",)) if lab.folds else ():
            r = "ahead-%d" % len(os.listdir(lab.tmp))
            lab.git(lab.tmp, "init", "-q", "-b", "main", r)
            write(r, "a", "n/s", text=b"base\n")
            lab.commit(r, "one")
            lab.git(r, "branch", "other")
            write(r, "own")
            lab.commit(r, "own")
            env = {**lab.env, "GIT_INDEX_FILE": lab.path(r, ".git", "next")}
            lab.git(r, "read-tree", "other", env=env)
            lab.git(r, "-c", "core.ignoreCase=false", "update-index", "--add", "--cacheinfo", "100644,%s,N" % lab.git(r, "rev-parse", "HEAD:a").stdout.decode().strip(), env=env)
            tree = lab.git(r, "write-tree", env=env).stdout.decode().strip()
            lab.git(r, "update-ref", "refs/heads/other", lab.git(r, "commit-tree", tree, "-p", "other", "-m", "two").stdout.decode().strip())
            write(r, "n/s", *stages)
            if stages:
                lab.git(r, "add", *stages)
            read = inert(lab.path(r), lab.env)
            got = [taken_by(read, "refs/heads/other", True, plain=plain) for plain in (True, False)]
            left = lab.git(r, "merge", "-q", "--no-edit", "other", check=False).returncode
            if got != [{} if stages else {"n": Own("n", False, STAGED)}, {}] or bool(left) != bool(stages) or os.path.lexists(lab.path(r, "n/s")) != bool(stages):
                wrong.append(("a merge that makes a commit", stages, got, left))
        # a folder renamed in case, its files edited or not: as many calls of git with many files in it as with few
        for edited in (False, True) if lab.folds else ():
            calls = []
            for many in (3, 300):
                r = "many-%d-%d" % (edited, many)
                lab.git(lab.tmp, "init", "-q", "-b", "main", r)
                write(r, *("d/%d" % i for i in range(many)), text=b"base\n")
                lab.commit(r, "one")
                lab.git(r, "switch", "-q", "-c", "other")
                write(r, *("d/%d" % i for i in range(many)), text=b"theirs\n")
                lab.git(r, "commit", "-q", "-a", "-m", "two")
                lab.git(r, "switch", "-q", "main")
                lab.git(r, "mv", "d", "between")  # git moves no folder to its own name in capitals in one step
                lab.git(r, "mv", "between", "D")
                if edited:
                    write(r, *("D/%d" % i for i in range(many)))
                    lab.git(r, "add", "D")
                asked, real = [], globals()["run"]
                globals()["run"] = lambda read, sub, *args, **kw: (asked.append(sub), real(read, sub, *args, **kw))[1]
                try:
                    got = taken_by(inert(lab.path(r), lab.env), "refs/heads/other")
                finally:
                    globals()["run"] = real
                calls.append(len(asked))
                if set(got) != {"D/%d" % i for i in range(many) if edited}:
                    wrong.append(("many files", edited, many, sorted(got)[:3], len(got)))
            if calls[0] != calls[1]:
                wrong.append(("calls of git with 3 files and with 300", edited, calls))
        # a clone that lacks the folders of the commit: no answer where a file is changed and git may take two names for one, and nothing for a file
        # that is gone or that git does not track. Once the folders are here the look answers
        r = "folders"
        lab.git(lab.tmp, "init", "-q", "-b", "main", r)
        lab.git(r, "config", "uploadpack.allowFilter", "true")
        write(r, "a", "k", "n/s", text=b"base\n")
        lab.commit(r, "one")
        lab.git(lab.tmp, "clone", "-q", "--filter=tree:0", "file://" + lab.path(r), "folders-not-here")
        env = {**lab.env, "GIT_INDEX_FILE": lab.path(r, ".git", "next")}
        lab.git(r, "read-tree", "HEAD", env=env)
        lab.git(r, "-c", "core.ignoreCase=false", "update-index", "--add", "--cacheinfo", "100644,%s,N" % lab.git(r, "rev-parse", "HEAD:a").stdout.decode().strip(), env=env)
        tree = lab.git(r, "write-tree", env=env).stdout.decode().strip()
        lab.git(r, "update-ref", "refs/heads/main", lab.git(r, "commit-tree", tree, "-p", "HEAD", "-m", "two").stdout.decode().strip())
        r = "folders-not-here"
        lab.git(r, "fetch", "-q", "origin")
        look = "-C", lab.path(r), "taken-by", "--merge", "origin/main"
        for what, do, told_ in (("nothing", lambda r: None, True), ("a file gone", gone("k"), True), ("one git does not track", lambda r: write(r, "n/u"), True),
                                ("a file changed", then(gone("n/u"), lambda r: write(r, "n/s")), not lab.ignores)):
            do(r)
            code = lab.cli(*look)
            if (code.returncode, code.stdout) != (0 if told_ else NOT_READ, b"") or not told_ and b"files are changed here" not in code.stderr:
                wrong.append(("without the folders of the commit", what, code))
        lab.git(r, "diff-tree", "-r", "HEAD", "origin/main")
        if (got := taken_by(inert(lab.path(r), lab.env), "origin/main", True)) != ({"n": Own("n", False, STAGED)} if lab.folds else {}):
            wrong.append(("the folders of the commit brought", got))
        # a branch with no commit yet
        r = "staged-unborn"
        lab.git(lab.tmp, "init", "-q", "-b", "main", r)
        lab.git(r, "fetch", "-q", lab.path(base), "other:other")
        write(r, "a/s")
        lab.git(r, "add", "a/s")
        for merge in (False, True):
            got = taken_by(inert(lab.path(r), lab.env), "refs/heads/other", merge)
            if got != {"a": Own("a", False, STAGED)} or globals()["told"](inert(lab.path(r), lab.env), "a", got["a"], "refs/heads/other")[1]:
                wrong.append(("a branch with no commit", merge, got))
        return _problem(not wrong, *wrong)

    def a_submodule_is_marked():
        """`changes` says of a submodule that no stash reaches it: changed inside, at another commit, and staged at one."""
        lab.git(lab.tmp, "init", "-q", "mark-lib")
        lab.put("mark-lib/x", b"one\n")
        lab.commit("mark-lib", "one")
        lab.git(lab.tmp, "init", "-q", "-b", "main", "marked")
        lab.git("marked", "-c", "protocol.file.allow=always", "submodule", "--quiet", "add", lab.path("mark-lib"), "s")
        lab.commit("marked", "one")
        seen, step = [], lambda: seen.append(os.fsdecode(lab.cli("-C", lab.path("marked"), "changes").stdout))
        step()
        lab.git("marked/s", "commit", "-q", "--allow-empty", "-m", "two")
        step()
        lab.git("marked", "add", "s")
        step()
        lab.put("marked/s/x", b"mine\n")
        step()
        want = ["", *('%s "s" (%s)\n' % (xy, "a submodule, which no stash reaches") for xy in (" M", "M ", "MM"))]
        return _problem(seen == want, seen)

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

    @contextlib.contextmanager
    def standing_in(folder):  # contextlib.chdir, which Python 3.9 has not
        was = os.getcwd()
        os.chdir(folder)
        try:
            yield
        finally:
            os.chdir(was)

    def repo_held_absolute():
        """A read made from another directory, where the relative name it was built with leads to the hostile clone; and
        a name that goes through a link's `..`, which git follows and a path folded by its spelling does not."""
        os.makedirs(lab.path("elsewhere/deep"))
        os.symlink(r, lab.path("elsewhere/clean"))
        os.symlink(lab.path("elsewhere/deep"), lab.path("way"))
        with standing_in(lab.tmp):
            reads = inert("clean", lab.env), inert("way/../clean", lab.env)
        lab.before("r")
        tops = []
        for read in reads:
            run(read, "diff", "--quiet", cwd=lab.path("elsewhere"), capture_output=True)
            top = run(read, "rev-parse", "--show-toplevel", cwd=lab.path("elsewhere"), capture_output=True)
            tops.append(os.fsdecode(top.stdout).strip())
        os.mkdir(lab.path("gone"))
        with standing_in(lab.path("gone")):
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
            mark = " (%s)" % MODULE  # on a submodule's line, and on no other
            if any(rest.startswith(mark) != (line[1][0] == "sub") for line, rest in lines):
                wrong.append((asked, "the mark of a submodule", lines))
            lines = [(line, rest.replace(mark, "")) for line, rest in lines]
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

    def cli_links_out():
        """`led`: each symbolic link on the disk that leads out of the repository, whether git tracks it, ignores it or knows
        nothing of it, and none that stays inside, by whatever way it is reached. A name that could carry a text is shown escaped."""
        lab.git(lab.tmp, "init", "-q", "led")
        os.symlink(lab.path("led"), lab.path("led-way"))
        lab.put("led/in/f.txt", b"one\n")
        lab.put("led/.gitignore", b"ignored/\n")
        lab.put("beside/f.txt", b"one\n")
        lab.put("beside/python3.11", b"#!/bin/sh\n")
        os.makedirs(lab.path("beside/python3"))
        os.symlink("/", lab.path("beside/mine"))
        links = {"in/ok": "f.txt", "ok": "in", "whole": lab.path("led/in"), "by-way": lab.path("led-way/in/f.txt"),
                 "gone-in": "in/none", "up-and-back": "in/../in/f.txt", "through": "ok/f.txt", "slash": "in/", "here": ".",
                 "ignored/env/bin/python3": lab.path("beside/python3.11"), "ignored/env/bin/python": "python3",
                 "ignored/env/bin/\U0001d70bthon": "python"}
        out = {"file": "../beside/f.txt", "in/folder": "../../beside", "gone": "/no/such/file", "over": "in/folder/f.txt", "own": ".git/config",
               "climbs": "in/folder/../led.txt", "sub/\u00e9": "/", "ignored/x": lab.path("beside"), "untracked": "../beside", "top": "..",
               "ignored/python3": lab.path("beside/python3"), "ignored/env/bin/python3.9": "/", "ignored/env/bin/other": lab.path("beside/python3.11"),
               "ignored/env/python3": lab.path("beside/python3.11"), "ignored/env/lib/python3": lab.path("beside/python3.11"), "ignored/bin/python3": lab.path("beside/python3.11"),
               "ignored/env/bin/python3.10": lab.path("beside/f.txt")}
        lab.put("led/ignored/env/pyvenv.cfg", b"home = /usr/bin\n")
        for name, to in {**links, **out, "in/a 'b\n\u202e": "../../beside", "sub/-x": "/", "sub/a..b": "/"}.items():
            os.makedirs(os.path.dirname(lab.path("led", name)), exist_ok=True)
            os.symlink(to, lab.path("led", name))
        lab.git("led", "add", "-A", "--", ".gitignore", "in", "file", "over", "ok", "sub")
        os.makedirs(lab.path("led/closed/in"))
        os.chmod(lab.path("led/closed"), 0)
        utf8, odd = {**lab.env, "PYTHONUTF8": "1"}, "a\\u0020\\u0027b\\u000a\\u202e"
        want = [*out, "in/" + odd, "sub/-x", "sub/a..b"]
        other = {**utf8, "GIT_DIR": lab.path("clean/.git"), "GIT_WORK_TREE": clean, "GIT_INDEX_FILE": lab.path("clean/.git/index"), "GIT_CEILING_DIRECTORIES": lab.tmp}
        got, by_way, moved = (lab.cli("-C", at, "links-out", env=env) for at, env in ((lab.path("led"), utf8), (lab.path("led-way"), utf8), (lab.path("led"), other)))
        below = lab.cli("-C", lab.path("led/in"), "links-out", env=utf8)
        ascii_ = lab.cli("-C", lab.path("led"), "links-out", env={**lab.env, "LC_ALL": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"})
        os.chmod(lab.path("led/closed"), 0o700)
        # No repository holds it, so whatever links stand there are the user's own.
        none = [lab.cli("-C", at, "links-out") for at in (clean, lab.path("beside"))]
        for i in range(30):
            os.symlink("/", lab.path("led/in/many%02d" % i))
        lab.put("led/in/node_modules/f.txt", b"")
        os.symlink("/", lab.path("led/in/node_modules/dep"))
        lab.put("led/in/d/e/f.txt", b"")
        os.symlink("/", lab.path("led/in/d/e/node_modules"))
        last = links_out(lab.path("led/in"))[0][-2:]
        many = lab.cli("-C", lab.path("led/in"), "links-out").stdout.decode().split("\n")
        bad = [lab.cli("-C", *args) for args in (("", "links-out"), (lab.path("led"), "links-out", "-z"), (lab.path("led"), "links-out", "in"), (lab.path("absent"), "links-out"),
                                                 (lab.path("led/in/f.txt"), "links-out"))]
        return _problem(sorted(got.stdout.decode().split("\n")) == sorted(['leads out: "%s"' % name for name in want] + [""])
                        and by_way.stdout == ascii_.stdout == moved.stdout == got.stdout and below.stdout.decode() == 'leads out: "%s"\nleads out: "folder"\n' % odd and json.loads('"%s"' % odd) == "a 'b\n\u202e"
                        and all((g.returncode, g.stdout, g.stderr) == (0, b"", b"") for g in none) and not any(g.returncode for g in (got, by_way, below, ascii_, moved))
                        and len(many) == 22 and many[19:] == ['leads out: "many17"', "leads out: and 14 more, so follow no symbolic link at all below this folder", ""] and last == ["d/e/node_modules", "node_modules/dep"]
                        and all(g.returncode == 125 and not g.stdout and g.stderr.startswith(b"git-read: ") for g in bad), got, by_way, below, moved, none, many, last, bad)

    def links_of_a_repository_inside():
        """`outer`: the links of each repository that stands in the folder, a submodule, one under node_modules, one its index
        holds as a commit alone, one git does not track, one it ignores, one inside another and one git cannot read, each
        judged by the outer repository. No git runs in any of them."""
        lab.git(lab.tmp, "init", "-q", "inner")
        lab.put("inner/f.txt", b"one\n")
        lab.put("away/f.txt", b"one\n")
        for name, to in {"in": "f.txt", "up": lab.path("outer/f.txt"), "out": lab.path("away"), "own": lab.path("outer/.git/config"),
                         "its-own": ".git"}.items():
            os.symlink(to, lab.path("inner", name))
        lab.commit("inner", "all")
        lab.git(lab.tmp, "init", "-q", "outer")
        lab.put("outer/f.txt", b"one\n")
        lab.put("outer/.gitignore", b"ignored/\n")
        for name in ("sub", "lib/node_modules/sub"):
            lab.git("outer", "-c", "protocol.file.allow=always", "submodule", "--quiet", "add", "-f", lab.path("inner"), name)
        names = ("alone", "d/untracked", "ignored/one", "sub/deeper", "lost")
        for name in names:
            lab.git(lab.tmp, "clone", "-q", lab.path("inner"), lab.path("outer", name))
        lab.git("outer", "add", "--", "f.txt", ".gitignore", "alone")
        lab.git("outer", "commit", "-q", "-m", "all")
        for name in ("alone", "sub"):
            lab.git("outer/" + name, "config", "core.fsmonitor", "mark-fsmonitor")
        os.rename(lab.path("outer/lost/.git"), lab.path("outer/lost/was"))
        lab.put("outer/lost/.git", b"gitdir: nowhere\n")
        lab.before("outer")
        want = sorted("%s/%s" % (name, link) for name in (*names, "sub", "lib/node_modules/sub") for link in ("its-own", "out", "own"))
        read, why, _ = links_out(lab.path("outer"))
        lab.put("inner/in-folder/f.txt", b"one\n")
        lab.long_link("in-folder/../", "f.txt", "inner/deep")
        lab.long_link("../", "etc/hosts", "inner/deep-out")
        for name, to in {"a": "b/x", "b": "a/x", "none": "gone/../../away/f.txt"}.items():
            os.symlink(to, lab.path("inner", name))
        steps = links_out(lab.path("inner"))[0]
        got = lab.cli("-C", lab.path("outer"), "links-out")
        below = lab.cli("-C", lab.path("outer/d"), "links-out")
        return _problem(sorted(read) == want and not why and steps == ["a", "b", "deep-out", "its-own", "none", "out", "own", "up"] and got.stdout.count(b"\n") == 21 and got.stdout.endswith(b"and 1 more, so follow no symbolic link at all below this folder\n") and not lab.marks()
                        and below.stdout == b'leads out: "untracked/its-own"\nleads out: "untracked/out"\nleads out: "untracked/own"\n', read, steps, got, below, lab.marks(), want)

    def a_link_that_leads_out_in_two_steps():
        """`steps`: a link that stays in the repository and leaves the folder is named where a link at the place it leads to
        leads out, by however many more; one whose places all stay inside is not."""
        def linked(links):
            for name, to in links.items():
                os.makedirs(os.path.dirname(lab.path("steps", name)), exist_ok=True)
                os.symlink(to, lab.path("steps", name))

        def looked(at, **kw):
            return lab.cli("-C", lab.path("steps", at), "links-out", **kw).stdout.decode().replace("leads out: ", "")

        lab.git(lab.tmp, "init", "-q", "steps")
        lab.put("off/f.txt", b"one\n")
        for name in ("docs/f.txt", "stuff/f.txt", "calm/f.txt", "one/f.txt", "two/f.txt", "far/f.txt", "still/f.txt"):
            lab.put("steps/" + name, b"one\n")
        linked({"docs/more": "../stuff", "stuff/page.txt": lab.path("off/f.txt"), "docs/calm": "../calm", "calm/f": "f.txt",
                "docs/file": "../calm/f.txt", "calm/round": "../calm", "calm/still": "../still", "still/back": "../calm"})
        # Each of two folders leads to the other, and one of them out.
        linked({"both/a": "../one", "both/b": "../two", "one/other": "../two", "two/other": "../one", "two/out": lab.path("off")})
        front, top, both = looked("docs"), looked("."), looked("both")
        # The folder is such a link itself, stands behind one, or is reached by a link of the user's own, above the repository.
        linked({"itself": lab.path("off"), "far/itself": lab.path("off")})
        lab.put("off/below/f.txt", b"one\n")
        os.symlink(lab.path("steps"), lab.path("steps-way"))
        itself, behind = looked("itself"), looked("far/itself/below")
        by_way = lab.cli("-C", lab.path("steps-way/calm"), "links-out")
        # What such a link leads to can be a repository itself, and what stands there one of its folders. A link that stays in
        # its own repository is gone through, and a path that climbs back out of a link was still reached through it.
        lab.git(lab.tmp, "init", "-q", "other")
        lab.put("other/sub/f.txt", b"one\n")
        linked({"to-other": lab.path("other"), "to-both": "both"})
        given = [looked(at) for at in ("to-other", "to-other/sub", "far/itself/..", "to-both/a")]
        given.append(lab.cli("-C", "steps-way/to-other/sub", "links-out", cwd=lab.tmp).stdout.decode().replace("leads out: ", ""))
        # A look that begins anew at each link of a chain takes minutes here.
        linked({"chain/%d/on" % i: "../%d" % (i + 1) for i in range(3000)})
        linked({"chain/3000/out": lab.path("off"), "start/on": "../chain/0"})
        chain = looked("start", timeout=30)
        return _problem(given == ['"."\n', '"."\n', '"."\n', '"other"\n', '"."\n'] and (front, top, both) == ('"more"\n', '"stuff/page.txt"\n"two/out"\n', '"a"\n"b"\n') and itself == behind == '"."\n'
                        and (by_way.returncode, by_way.stdout) == (0, b"") and chain == '"on"\n', given, front, top, both, itself, behind, by_way, chain)

    def a_look_that_is_not_complete():
        """A folder the system does not list for the length of its path is no folder without links: what was found is named all
        the same, and the list says that there may be more."""
        lab.git(lab.tmp, "init", "-q", "long")
        os.symlink("/", lab.path("long/found"))
        lab.put("long/z/f.txt", b"one\n")
        os.symlink("/", lab.path("long/z/found-too"))
        at, name = os.open(lab.path("long"), os.O_RDONLY), "d" * 200
        try:
            for _ in range(25):
                os.mkdir(name, dir_fd=at)
                at, was = os.open(name, os.O_RDONLY, dir_fd=at), at
                os.close(was)
            os.symlink("/", "out", dir_fd=at)
        finally:
            os.close(at)
        got = lab.cli("-C", lab.path("long"), "links-out")
        whole = lab.cli("-C", lab.path("long/z"), "links-out")
        # Held as a submodule, it is not passed over as one that is not checked out.
        lab.git("long", "update-index", "--add", "--cacheinfo", "160000,%s,%s" % ("1" * 40, "/".join([name] * 25)))
        listed, all_ = lab.cli("-C", lab.path("long"), "changes"), lab.cli("-C", lab.path("long"), "links-out", "--within=600")
        return _problem((got.returncode, got.stdout, got.stderr) == (0, b'leads out: "found"\nleads out: "z/found-too"\nleads out: perhaps more, since'
                                                                    b' the look is not complete, so follow no symbolic link at all below this folder\n', b"")
                        and whole.stdout == b'leads out: "found-too"\n' and all_.stdout.endswith(got.stdout.splitlines(True)[-1])
                        and listed.returncode == 125 and b"a submodule's path is longer than this system takes: " in listed.stderr,
                        got, whole, all_, listed)

    def a_look_that_runs_out_of_time():
        """A tree a slow disk gives folder by folder: the look ends at its limit, names what it found, the nearest folders
        having come first in whatever order the disk gives them, and says why there may be more. The limit is the caller's to
        set."""
        lab.git(lab.tmp, "init", "-q", "slow")
        for i in range(30):
            lab.put("slow/a%02d/b/c/f.txt" % i, b"one\n")
        os.symlink("/", lab.path("slow/a00/b/c/far"))
        os.symlink("/", lab.path("slow/a29/near"))
        for i in range(30):
            os.makedirs(lab.path("slow/links"), exist_ok=True)
            os.symlink("../a%02d" % i, lab.path("slow/links/on%02d" % i))
        lab.git("slow", "add", "-A")
        named = '"a29/near"\n"links/on00"\n"links/on29"\n"a00/b/c/far"\n'
        at, late = lab.path("slow"), (b"not all looked at, since the look ran out of time: links git does not track. Each one that this"
                                      b" repository or a submodule of it tracks was.\n")
        none, all_ = lab.cli("-C", at, "links-out", "--within=0"), lab.cli("-C", at, "links-out", "--within=600")
        # The clock goes on an eighth of a second each time it is asked, before a folder is opened and at each entry: up to 125
        # times for the top and the 31 folders in it, near's among them, and 185 before the first folder that far can stand in. So
        # each limit between those, the 20 seconds a look has of itself too, gives one answer, whatever comes first.
        clock, listing, answers = time.monotonic, os.scandir, []
        for turned in (False, True):
            opened, ticks = [], iter(range(10**6))

            @contextlib.contextmanager
            def in_order(folder):
                opened.append(folder)
                with listing(folder) as entries:
                    yield iter(sorted(entries, key=lambda entry: entry.name, reverse=turned))

            time.monotonic, os.scandir = lambda: next(ticks) / 8, in_order
            try:
                looks = [links_out(at, 17), links_out(at), links_out(at, 10**5), links_out(at, 17, index=True)]
                # Time is up once the links are read: none of the folders they lead on to is opened any more.
                opened.clear()
                looks.append((links_out(lab.path("slow/links"), 4)[1:], len(opened)))
            finally:
                time.monotonic, os.scandir = clock, listing
            answers.append(looks)
        why, tracked = "the look ran out of time", ["a29/near", "links/on00", "links/on29", "a00/b/c/far"]
        want = [(["a29/near"], why, False), (["a29/near"], why, False), (["a29/near", "a00/b/c/far"], "", False), (tracked, why, True), ((why, False), 1)]
        bad = [lab.cli("-C", at, "links-out", option) for option in ("--within", "--within=", "--within=x", "--within=-1", "--within=1e3", "--in=3")]
        return _problem((none.returncode, none.stdout.decode().replace("leads out: ", ""), none.stderr) == (0, named + late.decode(), b"")
                        and all_.stdout.decode().replace("leads out: ", "") == named
                        and answers == [want, want]
                        and all(g.returncode == 125 and not g.stdout for g in bad), none, all_, answers, bad)

    def a_look_that_goes_on_by_the_index():
        """A caller that gives a limit has the whole repository looked at, what lies beside its folder under ../. Where the limit
        runs out, each link this repository and its submodules track is looked at all the same, whatever repository the environment names, and the list says that the others were not. Where no index can be
        read, the look is not complete."""
        lab.git(lab.tmp, "init", "-q", "part")
        lab.put("part/f.txt", b"one\n")
        os.symlink("/", lab.path("part/tracked"))
        os.symlink("f.txt", lab.path("part/stays"))
        lab.commit("part", "all")
        lab.git(lab.tmp, "init", "-q", "whole")
        lab.put("whole/front/f.txt", b"one\n")
        lab.put("whole/lib/a/f.txt", b"one\n")
        os.symlink("../front", lab.path("whole/lib/stays"))
        lab.commit("whole", "all")
        os.symlink("/", lab.path("whole/untracked"))
        other = {**lab.env, "GIT_DIR": lab.path("clean/.git"), "GIT_WORK_TREE": clean, "GIT_INDEX_FILE": lab.path("clean/.git/index")}

        def late(at="whole"):
            got = lab.cli("-C", lab.path(at), "links-out", "--within=0", env=other)
            return got.stdout.decode().replace("leads out: ", "") if (got.returncode, got.stderr) == (0, b"") else got

        said = ("not all looked at, since the look ran out of time: links git does not track. Each one that this repository or a"
                " submodule of it tracks was.\n")
        lab.before("whole")
        none = late()  # the untracked one is named by nobody, and the line says so
        lab.git("whole", "-c", "protocol.file.allow=always", "submodule", "--quiet", "add", lab.path("part"), "lib/part")
        lab.git("whole/lib/part", "config", "core.fsmonitor", "mark-fsmonitor")
        inner, front = late(), late("whole/front")
        os.symlink("../lib/part", lab.path("whole/front/by-two"))
        os.symlink("/", lab.path("whole/lib/a/own"))
        lab.git("whole", "add", "--", "front", "lib/a")
        own, two = late(), late("whole/front")
        disk = lab.cli("-C", lab.path("whole/front"), "links-out", "--within=600").stdout.decode().replace("leads out: ", "")
        alone = lab.cli("-C", lab.path("whole/front"), "links-out").stdout.decode().replace("leads out: ", "")
        os.rename(lab.path("whole/lib/part/.git"), lab.path("whole/lib/part/was"))
        lab.put("whole/lib/part/.git", b"gitdir: nowhere\n")
        lost = late()
        return _problem(none == said and inner == '"lib/part/tracked"\n' + said and front == '"../lib/part/tracked"\n' + said
                        and disk == '"by-two"\n"../lib/stays"\n"../lib/a/own"\n"../lib/part/tracked"\n' and alone == '"by-two"\n' and own == '"front/by-two"\n"lib/stays"\n"lib/a/own"\n"lib/part/tracked"\n' + said
                        and two == '"by-two"\n"../lib/stays"\n"../lib/a/own"\n"../lib/part/tracked"\n' + said and not lab.marks() and lost == '"lib/a/own"\n' + "perhaps more, since the look ran out of time, so follow no"
                        " symbolic link at all below this folder\n", none, inner, front, disk, alone, own, two, lost, lab.marks())

    def a_link_before_an_install():
        """A workspace member can be reached by any link of the repository. So with a limit each link is named that leads out,
        and each by which one that does is met, however many links lie between, on the disk and by the index alike; one
        whose folder holds none that leads out is not."""
        def linked(links):
            for name, to in links.items():
                os.makedirs(os.path.dirname(lab.path("mono", name)), exist_ok=True)
                os.symlink(to, lab.path("mono", name))

        lab.git(lab.tmp, "init", "-q", "mono")
        for name in ("front/f.txt", "real/a/f.txt", "real/b/f.txt", "far/deep/f.txt", "calm/f.txt"):
            lab.put("mono/" + name, b"one\n")
        linked({"real/a/node_modules": "/", "pkgs/a": "../real/a", "pkgs/b": "../real/b", "ways": "pkgs", "front/lib": "../calm",
                "far/deep/on": "../../ways", "front/in/far": "../../far", "calm/round": "../calm"})
        want = ["../ways", "in/far", "../pkgs/a", "../far/deep/on", "../real/a/node_modules"]
        lab.git("mono", "add", "-A")
        said = "not all looked at, since the look ran out of time: links git does not track. Each one that this repository or a submodule of it tracks was."
        disk, late = (lab.cli("-C", lab.path("mono/front"), "links-out", "--within=%d" % n).stdout.decode().replace("leads out: ", "").splitlines() for n in (600, 0))
        return _problem(disk == ['"%s"' % name for name in want] and late == [*disk, said], disk, late)

    def a_link_nobody_committed_before_an_install():
        """A link that leads out and that git does not track, as `npm link` leaves one, is the user's own: before an install neither
        it is named nor a tracked link that leads to its folder. One that a clone in the repository tracks is named, and so is an
        untracked one where no index can say."""
        lab.git(lab.tmp, "init", "-q", "own")
        lab.put("own/shared/f.txt", b"one\n")
        for name, to in {"packages/shared": "../shared", "packages/app/node_modules": "../../node_modules"}.items():
            os.makedirs(os.path.dirname(lab.path("own", name)), exist_ok=True)
            os.symlink(to, lab.path("own", name))
        lab.git("own", "add", "-A")
        for name in ("shared/node_modules/tool", "shared/result", "node_modules/tool"):
            os.makedirs(os.path.dirname(lab.path("own", name)), exist_ok=True)
            os.symlink("/", lab.path("own", name))

        def named():
            return links_out(lab.path("own"), 600, index=True)

        none = named()
        lab.git(lab.tmp, "init", "-q", "own/clones/c")
        os.symlink("/", lab.path("own/clones/c/node_modules"))
        lab.git("own/clones/c", "add", "-A")
        os.symlink("/", lab.path("own/clones/c/own"))
        clone = named()
        os.rename(lab.path("own/.git/index"), lab.path("own/.git/was"))
        os.mkdir(lab.path("own/.git/index"))
        unread = named()
        return _problem(none == ([], "", False) and clone == (["clones/c/node_modules"], "", False)
                        and unread == (["packages/shared", "shared/result", "clones/c/node_modules", "clones/c/own",
                                        "packages/app/node_modules", "node_modules/tool", "shared/node_modules/tool"], "", False), none, clone, unread)

    def a_target_in_another_case():
        """On a file system that ignores case a link can spell the folder it leads to otherwise than the disk does. It leads
        there all the same, and is named for the link out that is met there."""
        lab.git(lab.tmp, "init", "-q", "cases")
        for name in ("front/f.txt", "real/a/f.txt", "calm/f.txt", "pkgs/f.txt"):
            lab.put("cases/" + name, b"one\n")
        for name, to in {"real/a/node_modules": "/", "pkgs/a": "../REAL/A", "pkgs/b": "../Calm", "ways": "PKGS"}.items():
            os.symlink(to, lab.path("cases", name))
        lab.git("cases", "add", "-A")
        top, stat_, lstat_ = os.path.realpath(lab.path("cases")), os.stat, os.lstat

        def there(call):  # as if the disk took each name below the repository in any case
            return lambda path, *a, **k: call(top + path[len(top):].lower() if isinstance(path, str) and path.startswith(top) else path, *a, **k)

        os.stat, os.lstat = there(stat_), there(lstat_)
        try:
            named = links_out(os.path.join(top, "front"), 600, index=True)
        finally:
            os.stat, os.lstat = stat_, lstat_
        return _problem(named == (["../ways", "../pkgs/a", "../real/a/node_modules"], "", False), named)

    def a_link_that_cannot_be_resolved():
        """A link whose way the system does not go to its end, for its length or its number of links, counts as one that leads
        out; one that leads to nothing, or through many plain folders, does not."""
        lab.git(lab.tmp, "init", "-q", "knots")
        lab.put("knots/d/f.txt", b"one\n")
        links = {"itself": "itself", "a": "b/x", "b": "a/x", "name": "d/" + "n" * 300, "name-2": "n" * 300 + "/../d", "gone": "d/none/f.txt",
                 "file": "d/f.txt/x", "c0": "d", **{"c%d" % i: "c%d" % (i - 1) for i in range(1, 45)}}
        for name, to in links.items():
            os.symlink(to, lab.path("knots", name))
        steps = lab.long_link("d/../", "d/f.txt", "knots/many")
        got = {json.loads(line[11:]) for line in lab.cli("-C", lab.path("knots"), "links-out").stdout.decode().splitlines() if '"' in line}
        ends = {name for name in links if name[0] == "c" and int(name[1:]) < 35}
        return _problem({"itself", "a", "b", "name", "name-2"} <= got and not got & (ends | {"gone", "file", "many"}) and any(name[0] == "c" for name in got)
                        and steps > _FOLLOWED, got, steps)  # "many" is one where it holds more folders than links are followed

    def a_name_a_file_system_takes_for_another():
        """Text alone settles that a path stays inside only where each part of it below the top is plain ASCII without a ~: a
        file system can take GIT~1, or a .git with a sign nobody sees in it, for .git. Any other is compared as a file."""
        same, asked = os.path.samefile, []

        def as_there(one, other):
            asked.append(one)
            return os.path.dirname(one) == os.path.dirname(other) and other.endswith("/.git") and os.path.basename(one) in odd or same(one, other)

        top, odd = os.path.realpath(clean), ("GIT~1", ".g\u200cit", ".GIT")
        os.path.samefile = as_there
        try:
            into = [_inside("%s/%s/config" % (top, name), top) for name in odd] + [_inside("%s/%s" % (top, name), top) for name in odd]
            compared, stays = bool(asked), [_inside(os.path.join(top, name), top) for name in ("\u00e9/f.txt", "a~b/f.txt", "none/f.txt")]
            asked.clear()
            plain = _inside(top + "/d/plain.txt", top)
        finally:
            os.path.samefile = same
        return _problem(not any(into) and compared and all(stays) and plain and not asked, into, compared, stays, plain, asked)

    def cli_past_end():
        """Line numbers past the end of their file, in the work tree and at a ref, under names a shell would read."""
        lab.git(lab.tmp, "init", "-q", "ends")
        odd, held = "a'$(mark-ext)'`mark-ext` \\ b.txt", {}
        held.update({odd: b"1\n2\n3", "four.txt": b"1\n2\n3\n4\n", "empty": b"", "LINES": b"1\n", "\u00e9.txt": b"1\n"})
        for name, data in held.items():
            lab.put("ends/" + name, data)
        at = lab.commit("ends", "all")
        lab.put("ends/four.txt", b"1\n")
        os.mkfifo(lab.path("ends/pipe"))
        given = "".join("%s\n" % line for line in (
            "1,3 " + odd, "   3, 4,0-2 " + odd, "", "4 four.txt", "1 empty", "1 LINES", "1,2 \u00e9.txt", "2 none.txt", "1 pipe", "x four.txt")).encode()
        want = ('"%s": 4, 0 of 3 lines\n' % json.dumps(odd)[1:-1] + '"four.txt": 4 of %d line%s\n"empty": 1 of 0 lines\n"\u00e9.txt": 2 of 1 line\n'
                '"none.txt": not counted\n"pipe": not counted\n"x four.txt": not understood\n').encode()
        lab.before("ends")
        tree, ref = (lab.cli("-C", lab.path("ends"), "past-end", *more, input=given, env={**lab.env, "PYTHONUTF8": "1"}) for more in ((), (at,)))
        whole = lab.cli("-C", lab.path("ends"), "past-end", at, input=b"4 four.txt\n1 LINES\n")
        lab.put("ends/d/four.txt", b"1\n2\n")
        below = [lab.cli("-C", lab.path("ends/d"), "past-end", *more, input=b"3 four.txt\n").stdout for more in ((), (lab.commit("ends", "d"),))]
        bad = [lab.cli("-C", lab.path("ends"), "past-end", *more, input=b"1 four.txt\n") for more in (("no-such-ref",), ("--help",), (at, "x"))]
        return _problem(tree.stdout == want.replace(b"%d line%s", b"1 line") and ref.stdout == want.replace(b'"four.txt": 4 of %d line%s\n', b"")
                        and (whole.returncode, whole.stdout) == (0, b"") and not tree.returncode and not ref.returncode and not lab.marks()
                        and below == [b'"four.txt": 3 of 2 lines\n'] * 2
                        and all(g.returncode == 125 and not g.stdout and g.stderr.startswith(b"git-read: ") for g in bad), tree, ref, whole, bad)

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

    def a_look_that_cannot_tell():
        """Where taken_by() cannot read what the commit holds, and something stands here that the move could take, it raises MayTake, which
        says what, the first of the four; and a NotRun that is none for a commit nobody has here."""
        for r in ("cannot-tell-inner", "cannot-tell"):
            lab.git(lab.tmp, "init", "-q", "-b", "main", r)
            lab.put(r + "/a", b"one\n")
            lab.commit(r, "one")
        lab.git(r, "-c", "protocol.file.allow=always", "submodule", "--quiet", "add", "file://" + lab.path("cannot-tell-inner"), "module")
        lab.commit(r, "module")
        lab.git(r, "config", "uploadpack.allowFilter", "true")
        here = r + "-here"
        lab.git(lab.tmp, "clone", "-q", "--filter=tree:0", "file://" + lab.path(r), here)
        lab.git(here, "-c", "protocol.file.allow=always", "submodule", "--quiet", "update", "--init")
        lab.git(here, "config", "core.ignoreCase", "true")
        lab.put(r + "/a", b"two\n")
        lab.commit(r, "two")
        lab.git(here, "fetch", "-q", "--no-recurse-submodules", "origin")  # else git brings the folders, to look for the submodule's commits
        seen, want = [], [{}, "changed", "staged", "sparse", "submodule", None]
        for do in (lambda: None, lambda: lab.put(here + "/a", b"mine\n"), lambda: lab.git(here, "add", "a"),
                   lambda: (lab.git(here, "sparse-checkout", "set", "--no-cone", "/*"), lab.put(here + "/new", b"mine\n")), lambda: lab.put(here + "/module/new", b"mine\n"), None):
            if do:
                do()
            try:
                seen.append(taken_by(inert(lab.path(here), lab.env), "origin/main" if do else "nowhere"))
            except MayTake as e:
                seen.append(e.what if isinstance(e, NotRun) and str(e).startswith("git diff-tree exited ") else repr(e))
            except NotRun:
                seen.append(None)
        return _problem(seen == want, seen)

    def in_both_cases(row):
        """`row`, and once more in a folder of its own with core.ignoreCase on, as git sets it by itself where the disk folds case, and
        there alone: so on such a disk once is enough, and elsewhere a move is seen as macOS and Windows make it."""
        def both():
            problem = row()
            if problem or lab.folds:
                return problem
            was = lab.tmp, lab.env
            lab.put("ignoring/config", b"[core]\n\tignoreCase = true\n")
            lab.tmp, lab.env, lab.ignores = lab.path("ignoring", row.__name__), {**lab.env, "GIT_CONFIG_GLOBAL": lab.path("ignoring/config")}, True
            os.mkdir(lab.tmp)
            try:
                problem = row()
            finally:
                (lab.tmp, lab.env), lab.ignores = was, lab.folds
            return problem and "with core.ignoreCase: " + problem
        both.__name__ = row.__name__
        return both

    cases = [(f.__name__, "", f) for f in (
        settings_ahead, starts_on_python_3_9, plain_answers, index_unwritten, index_written_by_diff, env_set,
        caller_count_kept, caller_parameters_refused, odd_names, no_keys, config_unreadable, git_not_answering,
        old_git_refused, old_git_runs, repo_held_absolute, changes_in_submodules, inside_a_submodule,
        changes_with_the_work_tree_elsewhere, an_include_the_listing_misses, a_moved_work_tree_answers_as_plain_git,
        changes_under_a_filter, what_became_of_a_file_in_doubt, a_submodule_is_marked,
        *map(in_both_cases, (a_move_that_takes_work_away, a_move_in_a_sparse_checkout, a_refused_merge_puts_back, what_is_staged_goes_too)),
        a_look_that_cannot_tell, changes_of_a_mode,
        rules_never_fetched, module_by_path, cli_names, cli_hash_object, cli_refused, cli_accepted,
        cli_becomes_git, cli_changes, cli_links_out, links_of_a_repository_inside, a_link_that_leads_out_in_two_steps,
        a_look_that_is_not_complete, a_look_that_runs_out_of_time, a_look_that_goes_on_by_the_index, a_link_before_an_install,
        a_link_nobody_committed_before_an_install, a_target_in_another_case, a_link_that_cannot_be_resolved,
        a_name_a_file_system_takes_for_another, cli_past_end, no_credential_in_a_reason)]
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
