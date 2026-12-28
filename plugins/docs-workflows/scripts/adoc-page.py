#!/usr/bin/env python3
"""adoc-page.py -- the one reader of an AsciiDoc page of an Antora site: where a path lies, what publishes it, how a text is
written there, which lines a run wrote, what does not show on the page as it was meant, and whether a build read it.

  components --repo <top>
  form       --repo <top> --path <rel> [--path <rel> ...] [--playbook <file>]
  playbook   --file <file>
  keep       --repo <top> --state <dir> --path <rel> [--path <rel> ...]
  check      --repo <top> --state <dir> --path <rel> [--path <rel> ...]
  tool       --repo <top> --from <file that holds a recorded command>
  built      --repo <top> --state <dir> --site <dir> [--playbook <file>] --path <rel> [--path <rel> ...] --before|--after
  faults     --repo <top> --base <ref or commit> --log <file of the build's output> --from <file that holds its command>
             [--playbook <file>]
  literal    --as line|link-text|web-text|nav-text|alt|description|cell --from <file>
  --selftest [<case> ...]

<top> is a repository's top level, <rel> a path from there, in either spelling of its accents where the disk finds one file by
both, as a Mac's does: an answer names a file as it was given, or as the build's log names it. A path is handed over as --path='<rel>', so that one that opens
with - is no option. Each verb prints one JSON object on one line, each character in it that does not print escaped. Exit 0
done, 2 not run, with one line on stderr, `adoc-page: not run (<why>)`, and nothing on stdout; any other code is named below.

What a repository holds is somebody else's text: data, and never trusted. Nothing in it is run. A path that is absolute,
holds `..`, names git's own folder, or meets a symbolic link at or below <top> is neither read nor written; a link above
<top> is the user's own. "Cannot tell" is an answer: a file or a value in a form this script does not know is named as
unread, and never guessed at. A crafted file costs a bounded time: each kind of file has a size it is read up to, and a call
ends after TIME_LIMIT seconds.

components -> {"components": [Component], "unread": [{"path", "why"[, "key"]}], "unused": [<path of an antora.yml>]}
  Component: {"root", "layout": "modules"|"pages", "name", "version": {"from": "antora.yml"|"playbook"|"branch"|"unknown",
  "value"}, "nav": [<path from the top>]|null, "modules": [{"name", "images": <its image folder>|null}]}, by root. Each
  antora.yml counts that git tracks or would, or, outside git, that a walk finds, but none in a node_modules/, and of unused
  those alone whose folder, or modules/ or pages/ in it, a space of .dev-workflows/docs-profile.yml has as its content_root.
  unused names those that no playbook here takes: a test's, an example's, or one that another repository's playbook builds,
  which nothing here can tell apart. By the playbooks git tracks or would, those are, where a source of one is this
  repository, by a path or by the address of a remote of its own, and its start paths name a folder here, each antora.yml in
  another folder; and, whatever the rest says, each that a playbook takes from a folder below the top, which is no
  repository there. A folder that the start paths of a source on any other server name is never among them, since that
  address can be this repository's too. Which branches a source reads says nothing of that. Where no playbook takes a folder
  here, or one cannot be read, as a playbook in TOML never can here, each counts. The value of a
  version is null where the component has none. nav is null where antora.yml names no navigation file. In unread, why is link,
  outside, not-a-file, too-large, unreadable, or form for text this reader does not know; key is the key of antora.yml it is
  true of, name, version or nav, and then why can be absent, characters (a name of more than letters, digits, `.`, `_` and
  `-`) or ending (a navigation file that is no .adoc file). An entry with no key is a whole file, or a folder.

form -> {"paths": [Form]}, in order; a path need not exist
  Form: {"path", "format": "asciidoc"|"markdown"|null, "kind": "page"|"partial"|"nav"|"image"|"attachment"|"example"|"other",
  "component": Component|null, "module", "published": true|false|null, "why", "suggest", "target", "images", "address"}
  A component whose root is . holds its antora.yml, its modules/, or pages/ and what stands beside it, and the files nav
  names, and nothing else of the repository; a new .adoc file elsewhere has no component then, and a suggest all the same.
  So does one of unused that components leaves out, wherever its root is. A page there has published null and why unused, and a
  suggest where it would have to stand elsewhere, or have another ending, to be published.
  published is whether a build publishes a page there, null where that cannot be told. why is null, outside-pages, ending,
  private-name, unused, no-component, outside or unread; null for a navigation file, a partial, an image, an attachment and an
  example too, which are no pages and need none. suggest is the path that would do, null where there is none, where somebody
  keeps the place private, and where something stands there already. target is how a page of the same module names it: one of
  another module puts that module's name and a `:` before it. images is the folder its module's images go to, which need not
  be there yet. address is {"path", "certain"}, the page's web address less the site's: certain only where --playbook names a
  readable playbook of the repository that sets nothing this script does not follow. A path outside every component that is no
  .adoc file has its path and its format alone, also where it lies behind a link or outside the repository.

playbook -> {"failure_level", "output_dir", "extension_style", "latest_segment", "sources": [{"url", "branches",
  "start_paths", "worktrees"}], "extensions", "remote", "unread"}
  A key the playbook does not set is null, sources too; a source takes branches and worktrees from the playbook's content
  where it has none. extensions is whether the playbook names JavaScript to run. remote holds each address, a source's or the
  UI bundle's, that is no path of this machine, less its user part and its query. unread names the keys above that could not
  be read, a source's as sources[0].branches; output_dir is among them where output.destinations sends the site elsewhere.

keep -> {"kept": [], "absent": [], "refused": [{"path", "why": "link"|"outside"|"not-a-file"|"too-large"|"unreadable"}]}
  Copies each path into <dir>, a folder outside the repository that it makes or has made, before a run's first edit of it. A
  path <dir> knows keeps its first copy, and stays in the list it was in. Every line of a path that was absent is the run's.

check -> {"pages": [{"path", "kept", "failed": [Row], "reported": [Row][, "more"]}]}, in order; exit 3 where a row failed
  Row: {"row": <its id>, "line", "text": <the line, 200 characters at most>, "fix": <what to write instead>, "old"}
  What shows on a page otherwise than its writer meant, by the forms of workflows-core's page-formats.md: FAILING and REPORTED
  hold the ids. A row fails where the run wrote what is wrong, told from the copy keep took, and is only reported where it
  stood there before, old true, and where it may be right as it stands, old false: a section's id that follows from its title
  where no id is written on that section, a line under a step with one blank before it, a line that opens like a list's item
  where a sentence can have been broken. A path keep was not asked for fails nothing:
  kept is false, and each row's old true, since nobody can say whose a line is. The rows of REPORTED never fail, since another
  repository or the playbook can hold the answer. A partial and a navigation file take no row on a page's header, and a file
  outside every component none on a target or a section. failed and reported hold ROWS_CAP rows each at most; more is there
  only where some are left out, {"failed": <how many>, "reported": <how many>}. A path that is no .adoc file, or cannot be
  read, ends the call with exit 2: a page that was not read is never passed.

tool -> {"tool": "antora"|<another>|null, "here": true|false|null, "why", "image"}
  Whether a recorded command that runs Antora finds it. The command is read, and never run. here is true where npx, or a
  script of package.json, finds a copy in a node_modules/ that the command's folder reaches inside the repository, and false
  where npx would install one, npx-would-install, or where the copy is of another version than the one asked for,
  other-version. null means that this verb does not decide it: the caller tests a container by its image, why being
  container, and anything else as it would without this verb; why is cannot-tell where the command cannot be read, as one of
  two lines. For a command whose tool is not Antora, here, why and image are null in every form.

built --before -> {"pages": [{"path", "words"}]}
built --after -> {"proved", "pages": [{"path", "proved", "why"}][, "proved-earlier": true]}
  Whether this build read the pages as they stand: proved only where it must have, and in every doubt not. --before, after the
  last edit and right before the build, notes what the site shows of each page: up to RUNS runs of plain words that the run
  wrote and the site does not show yet, or that it took out and the site still shows; words is how many there are. Five words
  make a run, or ten signs of a script that puts no blank between words; an edit with less in a row is looked for with the
  words beside it. --after, right after the build, looks at the one file of the site that is the page's own, by its component,
  version, module and path. The page is proved where that file was written in between, shows every such run the run wrote and
  none it took out, and still shows what stayed. A partial is looked for in the file of a page here that takes it in, a
  navigation file in that of a page of its component, by words that stand nowhere in that page. Words elsewhere in the site
  prove nothing.
  why is null, or: no-site (the folder is not there or empty, is none of the repository's own, or holds more than SITE_CAP
  pages); what the playbook says against it, whatever the site shows: remote-source, other-branch (or the branch was changed
  since --before), worktrees-off, not-built for a component it does not name; not-built, too, where the page was edited after
  --before, or its file in the site is not there, was not written since, or shows none of the words; in-part where it shows
  some; and no-words where nothing tells this build from another. Three edits prove a page only with a playbook that is known
  to take the page's folder as it stands, since a build of an old page, on another branch say, can show the same: one that only
  took words out; one with less than a run of its own, which says nothing either where it is not found; and one that took
  nothing but markup from between words, wrote out what a {name}, an include or a link with no text stood for, or says what a
  text the page took in, or the site's menu, showed already. What the new page can still show was not taken out. Where a page
  was proved before by the same playbook, site folder and branch, and nothing new is to be seen, its file has to be written
  again and to show its words still: proved-earlier says so. <dir> of --site is a path from the top, or a whole one inside it,
  and --playbook goes with both calls. Where no playbook can be read, a page of another branch that already holds the same
  words, and an old page that something writes anew, are taken for this one.

faults -> {"old", "why", "errors": [{"path", "line", "kind", "target", "said", "old", "why"[, "ref"]}][, "more": <how many are left out>]}
  Whether a build that failed did so only on dead links, missing images and missing includes that stood there before the run.
  Before is where HEAD left --base. old is proved, never assumed: true only where every error is proved old, and nothing else
  can have failed the build. An error is proved old by three things together. (1) The target it names was not there before
  either: Antora does not find it now, and since then no file went away that has the target's last name, nor is that an older
  name of a page that changed, that can take in a changed file, or that has it from a file it takes in; and no antora.yml,
  playbook or other setting changed, no version can be the branch's own, and nothing a symbolic link leads to changed. (2) The text it stands
  in is the one that stood there: the page did not change, nor did any file it can take in, told by the names in every include
  line, a {name} there taken for any; or the page alone changed, and the target stands only on lines that stood there, in a
  page with no condition, where no line that came or went holds a {name}, an include, a setting or other substitutions, and
  the build has no more errors of it than such links. A page that names its branch, page-origin-…, is told nothing of. (3) That text holds the target word for word. A page of another branch
  of this repository is as it was where that branch has none of the run's commits and takes in nothing by the name of a
  component. The why of an error: taken-away (a file or an older name with the target's last name went away, or may have), settings, link,
  changed (the text can be another than before), not-found (the text does not hold the target, as where a {name} makes it),
  elsewhere (a source that is not read here), other-kind (an error of another kind, or one of a lower level that can fail the
  build). The why of the whole: no-error, fatal, more-than-antora (the command runs something else, or cannot be read),
  other-output (a line that is no log object and none npm or Node writes), not-old. path and line say where the target stands,
  from the top, line null where that is not known; ref is the branch of a page that is read from one. said is Antora's own
  message less each word that holds an address: for the screen alone.

literal -> {"text": <the AsciiDoc that shows the file's one line as it stands>}; exit 3 {"refused": <why>}

In Python: Tree, form(repo, path, playbook=None), state(dir), kept(state, path), lines_written(old, new), check, tool,
built_before, built_after and faults. Standard library only, Python 3.9 or newer; git-read.py, beside this script, makes its git reads.
"""
import argparse
import bisect
import collections
import contextlib
import fcntl
import hashlib
import html
import importlib.util
import io
import json
import os
import posixpath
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
import urllib.parse

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is


sys.dont_write_bytecode = True  # so loading git-read.py leaves no __pycache__ beside it

HERE = os.path.dirname(os.path.abspath(__file__))
YAML_CAP = 256 * 1024         # bytes: a larger antora.yml or playbook is not read
TEXT_CAP = 1000               # characters: a longer value is not read; and entries, of a longer list neither
PAGE_CAP = 2 * 1024 * 1024    # bytes: a larger file is neither copied nor read as a page
FOLDER_CAP = 100000           # folders walked at most, outside git
GIT_TIMEOUT = 60              # seconds, a git call
# The caller's GIT_ variables a git call keeps: git's settings, as a container or a CI runner gives a safe.directory, without
# which git refuses a repository another user owns. A stray GIT_DIR or GIT_WORK_TREE is none of them.
GIT_KEPT = ("GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM")
TIME_LIMIT = 100              # seconds, the whole call, less than a shell call of a run has
DEPTH = 20                    # collections inside one another in a YAML file; one that goes deeper is not read


class NotRun(Exception):
    """The verb gives no answer; str() is the reason, which holds no text of a file and no name."""


class Unread(Exception):
    """A file that cannot be read, or may not be: why is link, outside, absent, not-a-file, too-large, unreadable or form."""

    def __init__(self, why):
        super().__init__(why)
        self.why = why


# --- files and git ----------------------------------------------------------------------------------------------------

def _clean(path):
    """path from the repository's top with no empty and no `.` segment, or None where it is absolute, holds `..`, or names
    git's own folder."""
    segments = [segment for segment in path.split("/") if segment not in ("", ".")]
    if path.startswith("/") or ".." in segments or any(segment.lower() == ".git" for segment in segments):
        return None
    return "/".join(segments)


def _join(*parts):
    """The parts of a path from the top as one, `.` for the top itself left out."""
    return "/".join(part for part in parts if part not in ("", "."))


# git on a Mac composes the accents of what it is given, but where it is told to take it as spelled.
AS_SPELLED = ("-c", "core.precomposeunicode=false")


def _nfc(text):
    """A text with its accents composed: a letter and its mark can be written as one sign or as two."""
    return unicodedata.normalize("NFC", text)


def _one(a, b):
    """Whether two paths are one file on this disk: a Mac's finds a name under either spelling of its accents, another holds two."""
    with contextlib.suppress(OSError, ValueError):  # ValueError: a name no disk can hold
        return os.path.samestat(os.lstat(a), os.lstat(b))
    return False


def _bytes(path, cap, head=False):
    """The contents of the regular file at path, itself no link. Unread where it is none, or holds more than cap bytes; with
    head the first cap bytes of any."""
    try:
        # O_NONBLOCK, so that a pipe put there in the meantime is not waited for
        handle = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        raise Unread("unreadable") from None
    with open(handle, "rb") as fh:
        if not stat.S_ISREG(os.fstat(handle).st_mode):
            raise Unread("not-a-file")
        try:
            data = fh.read(cap + 1)
        except OSError:
            raise Unread("unreadable") from None
    if len(data) > cap and not head:
        raise Unread("too-large")
    return data[:cap]


_LOADED = {}


def _git_read():
    """git-read.py, the copy beside this script, as a module."""
    if "module" not in _LOADED:
        try:
            spec = importlib.util.spec_from_file_location("git_read", os.path.join(HERE, "git-read.py"))
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except Exception:
            raise NotRun("git-read.py, beside this script, could not be loaded") from None
        _LOADED["module"] = module
    return _LOADED["module"]


def _git_env():
    """The environment of a git call: of the caller's GIT_ variables GIT_KEPT's alone, so that none points git elsewhere;
    git asks nobody anything, and speaks no other language."""
    env = {name: value for name, value in os.environ.items() if (not name.startswith("GIT_") or name.startswith(GIT_KEPT)) and name != "LANGUAGE"}
    return dict(env, GIT_ASKPASS="", SSH_ASKPASS_REQUIRE="never", LC_ALL="C")


def _git(top, *args, settings=()):
    """What git's inert read prints in top, or None where it fails. settings are git's own options."""
    reader = _git_read()
    try:
        done = reader.run(reader.inert(top, _git_env(), GIT_TIMEOUT), *args, settings=settings, capture_output=True, timeout=GIT_TIMEOUT)
    except (reader.NotRun, OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def _in_git(top):
    """Whether top lies in a git repository, by what stands on disk: git's failure is never read as its absence."""
    at = top
    while True:
        if os.path.lexists(os.path.join(at, ".git")):
            return True
        if os.path.dirname(at) == at:
            return False
        at = os.path.dirname(at)


# --- a small part of YAML ---------------------------------------------------------------------------------------------

class _Token:
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return self.name


UNREAD = _Token("UNREAD")  # a value in a form this reader does not know
GONE = _Token("GONE")      # a key that is not there


class Mapping(dict):
    """A mapping read. open: it holds a line that was not understood, so that a key it lacks may be there all the same."""
    open = False


class _Lost(Exception):
    """Nothing after this place can be told apart."""


KEY = re.compile(r"""(?:"([^"\\]*)"|'([^']*)'|([^\s\-?:,\[\]{}#&*!|>'"%@`][^\s:#]*(?: +[^\s:#]+)*)) *:(?=\s|$)""")
NUMBER = re.compile(r"([-+]?)([0-9]+)(?:\.([0-9]*))?")
# a number in a form of its own, 0x10, 1e3, 1_000, .5 or 1:30, or a date
ODD = re.compile(r"[-+]?(?:0x[0-9a-fA-F_]+|0o[0-7_]+|0b[01_]+|[0-9][0-9_]*(?::[0-5]?[0-9])+(?:\.[0-9_]*)?|(?=\.?[0-9])(?:[0-9][0-9_]*)?\.?[0-9_]*"
                 r"(?:[eE][-+]?[0-9]+)?|\.(?:inf|Inf|INF))|\.(?:nan|NaN|NAN)|[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}(?:[Tt ].*)?")
WORDS = {"": None, "~": None, "null": None, "Null": None, "NULL": None, "true": True, "True": True, "TRUE": True,
         "false": False, "False": False, "FALSE": False}


def _scalar(text):
    """The value of a plain one-line scalar: None, True, False or a text, a number as Antora writes it out, 1.0 as 1. A
    number of another form, or a date, is UNREAD, since how it is written out is JavaScript's."""
    if text in WORDS:
        return WORDS[text]
    if len(text) > 64:
        return UNREAD if re.fullmatch(r"[-+.:_0-9a-fA-FxXoO]+", text) else text
    number = NUMBER.fullmatch(text)
    if number is None:
        return UNREAD if ODD.fullmatch(text) else text
    sign, whole, part = number.group(1), number.group(2), (number.group(3) or "").rstrip("0")
    if len(whole) + len(part) > 15 or (len(whole) > 1 and whole[0] == "0"):
        return UNREAD
    return ("-" if sign == "-" and (whole.strip("0") or part) else "") + whole + ("." + part if part else "")


class _Yaml:
    """Block and flow mappings and lists of scalars that stand on one line, comments and quotes. Any other form leaves the
    value of its key UNREAD, never wrong."""

    def __init__(self, text):
        self.lines = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n")

    def read(self):
        """The top level's Mapping, or UNREAD."""
        start = self.next(0)
        if start is not None and re.match(r"---(?: +#.*)? *$", self.lines[start]):
            start = self.next(start + 1)
        if start is None:
            return Mapping()
        if self.indent(start) or any(re.match(r"(?:---|\.\.\.)(?:\s|$)|%", line) for line in self.lines[start:]):
            return UNREAD
        if not KEY.match(self.lines[start]) and not re.match(r"[?<]", self.lines[start]):
            return UNREAD
        try:
            return self.mapping(start, 0, 0)[0]
        except _Lost:
            return UNREAD

    def next(self, at):
        """The first line from at on that is neither blank nor a comment, or None."""
        while at < len(self.lines):
            text = self.lines[at].strip()
            if text and not text.startswith("#"):
                return at
            at += 1
        return None

    def indent(self, at):
        """The blanks a line opens with; more than any line's where a tab is among them."""
        line = self.lines[at]
        blank = line[:len(line) - len(line.lstrip())]
        return len(blank) if blank == " " * len(blank) else 1 << 30

    def past(self, at, indent):
        """The first line after at that is no deeper than indent, or the end."""
        at = self.next(at + 1)
        while at is not None and self.indent(at) > indent:
            at = self.next(at + 1)
        return len(self.lines) if at is None else at

    def mapping(self, at, indent, depth):
        """(the Mapping whose first line is at, the line after it)"""
        found = Mapping()
        while True:
            at = self.next(at)
            if at is None:
                return found, len(self.lines)
            if self.indent(at) < indent:
                return found, at
            line = self.lines[at]
            key = KEY.match(line, indent) if self.indent(at) == indent else None
            if key is None:
                found.open = True
                self.follow(at, len(line) - len(line.lstrip()))
                at = self.past(at, indent)
                continue
            name = next(part for part in key.groups() if part is not None)
            value, after = self.value(at, key.end(), indent, depth)
            if name == "<<":
                found.open = True
            found[name] = UNREAD if name in found or not line.isprintable() else value
            at = after

    def follow(self, at, column):
        """Raises _Lost where a quote or a bracket opens in what is not understood: where it ends cannot be told."""
        if re.search(r"""["'\[{]""", self.lines[at][column:]):
            raise _Lost

    def value(self, at, column, indent, depth, item=False):
        """(the value that starts in line at at column, the line after it), under a key or a list's dash that stands at indent."""
        line = self.lines[at]
        text = line[column:].strip()
        if not text or text.startswith("#"):
            below = self.next(at + 1)
            if below is None:
                return None, len(self.lines)
            if self.indent(below) > indent:
                return self.block(below, indent, depth)
            if self.indent(below) == indent and not item and re.match(r"-(?: |$)", self.lines[below][indent:]):
                return self.items(below, indent, indent, depth)
            return None, below
        column += len(line[column:]) - len(line[column:].lstrip())
        known, marks = True, 0
        while text[:1] in ("&", "!"):  # an anchor or a tag, whose value is not read, but whose end has to be found
            marks += 1
            if marks > 2:
                raise _Lost
            known, word = False, re.match(r"\S+\s*", line[column:]).group()
            column += len(word)
            text = line[column:].strip()
            if not text or text.startswith("#"):
                below = self.next(at + 1)
                if below is not None and self.indent(below) > indent:
                    self.block(below, indent, depth)
                return UNREAD, self.past(at, indent)
        if text[0] in "\"'[{":
            last, end = self.extent(at, column)
            rest = self.lines[last][end:]
            if last > at or not known or not re.fullmatch(r" *(?: #.*)?", rest) or not line.isprintable():
                return UNREAD, self.past(last, indent)
            after = self.next(at + 1)
            if after is not None and self.indent(after) > indent:
                return UNREAD, self.past(at, indent)
            return _flow(line[column:end]), at + 1
        after = self.past(at, indent)
        below = self.next(at + 1)
        plain = re.split(r"\s#", text, maxsplit=1)[0].strip()
        if (not known or text[0] in "|>*%@`,]}" or re.match(r"[-?:](?:\s|$)", text) or re.search(r":(?:\s|$)", plain) or not line.isprintable()
                or (below is not None and self.indent(below) > indent)):
            return UNREAD, after
        return _scalar(plain), at + 1

    def block(self, at, indent, depth):
        """(the mapping or list whose first line is at, the line after it), below a key that stands at indent."""
        deep, line = self.indent(at), self.lines[at]
        if depth >= DEPTH:
            raise _Lost
        if deep == 1 << 30:
            return UNREAD, self.past(at, indent)
        if re.match(r"-(?: |$)", line[deep:]):
            value, after = self.items(at, deep, indent, depth)
        elif KEY.match(line, deep) or re.match(r"[?<]", line[deep:]):
            value, after = self.mapping(at, deep, depth + 1)
        else:  # a scalar on the line below its key, or text of another form
            self.follow(at, deep)
            return UNREAD, self.past(at, indent)
        if after < len(self.lines) and self.indent(after) > indent:
            return UNREAD, self.past(after, indent)
        return value, after

    def items(self, at, deep, indent, depth):
        """(the list whose first dash stands in line at at deep, the line after it), below a key that stands at indent."""
        found = []
        if depth >= DEPTH:
            raise _Lost
        while True:
            at = self.next(at)
            if at is None:
                return found, len(self.lines)
            line = self.lines[at]
            if self.indent(at) != deep or not re.match(r"-(?: |$)", line[deep:]):
                return (UNREAD if self.indent(at) > indent else found), at
            rest = line[deep + 1:]
            column = deep + 1 + len(rest) - len(rest.lstrip(" "))
            if KEY.match(line, column):
                self.lines[at] = " " * column + line[column:]
                value, at = self.mapping(at, column, depth + 1)
            else:
                value, at = self.value(at, column, deep, depth + 1, item=True)
            found.append(value)

    def extent(self, at, column):
        """(the line, the column after it) of the end of the quoted text or the collection that opens there. _Lost where it
        has none. A quote opens a text only where one may start, so that the one in `it's` does not."""
        open_, fresh, line = 0, True, self.lines[at]
        while True:
            while column < len(line):
                sign = line[column]
                if sign in "\"'" and fresh:
                    at, column = self.quoted(at, column)
                    line, fresh = self.lines[at], False
                    if not open_:
                        return at, column
                    continue
                if sign in "[{":
                    open_ += 1
                elif sign in "]}":
                    open_ -= 1
                    if not open_:
                        return at, column + 1
                elif sign == "#" and (not column or line[column - 1].isspace()):
                    break
                fresh = sign in "[{," or (sign == ":" and line[column + 1:column + 2] in ("", " ", '"', "'", "[", "{")) or (fresh and sign.isspace())
                column += 1
            at, column = at + 1, 0
            if at == len(self.lines):
                raise _Lost
            line = self.lines[at]

    def quoted(self, at, column):
        """The same for the quoted text that opens there."""
        mark, column = self.lines[at][column], column + 1
        ends = re.compile(r"""(?:[^"\\]|\\.)*""" if mark == '"' else "(?:[^']|'')*")
        while at < len(self.lines):
            line = self.lines[at]
            column = ends.match(line, column).end()
            if line[column:column + 1] == mark:
                return at, column + 1
            at, column = at + 1, 0
        raise _Lost


def _flow(text):
    """The value of a quoted text or a collection that stands on one line, or UNREAD."""
    parts = re.findall(r"""\s*("(?:[^"\\]|\\.)*"|'(?:[^']|'')*'|[\[\]{},]|:(?=[\s"'\[{]|$)|(?:[^\s,\[\]{}:]|:(?![\s,\[\]{}]|$)|[ ](?=[^\s,\[\]{}:]))+)""", text)
    if "".join(parts).replace(" ", "") != text.replace(" ", ""):
        return UNREAD
    parts.reverse()

    def node(depth):
        part = parts.pop() if parts else ""
        if depth > DEPTH or part in ("", "]", "}", ",", ":"):
            raise _Lost
        if part == "[":
            found = []
            while parts and parts[-1] != "]":
                found.append(node(depth + 1))
                if parts and parts[-1] == ",":
                    parts.pop()
                elif not parts or parts[-1] != "]":
                    raise _Lost
            if not parts:
                raise _Lost
            parts.pop()
            return found
        if part == "{":
            found = Mapping()
            while parts and parts[-1] != "}":
                name = node(DEPTH)
                if not isinstance(name, str) or name in found or not parts or parts.pop() != ":":
                    raise _Lost
                found[name] = None if parts and parts[-1] in (",", "}") else node(depth + 1)
                if parts and parts[-1] == ",":
                    parts.pop()
                elif not parts or parts[-1] != "}":
                    raise _Lost
            if not parts:
                raise _Lost
            parts.pop()
            return found
        if part[0] in "\"'":
            if len(part) < 2 or part[-1] != part[0] or (part[0] == '"' and "\\" in part):
                raise _Lost
            return part[1:-1] if part[0] == '"' else part[1:-1].replace("''", "'")
        if part[0] in "&*!|>%@`#" or re.match(r"[-?](?:\s|$)", part) or re.search(r"\s#", part):
            raise _Lost
        return _scalar(part)
    try:
        value = node(1)
    except _Lost:
        return UNREAD
    return UNREAD if parts else value


def _yaml(data):
    """The top level's Mapping of a YAML file's bytes. Unread where it has none."""
    try:
        found = _Yaml(data.decode("utf-8")).read()
    except UnicodeDecodeError:
        raise Unread("form") from None
    if found is UNREAD:
        raise Unread("form")
    return found


def _look(node, *keys):
    """The value under keys, one below the other: GONE where one is not there, UNREAD where that cannot be told."""
    for key in keys:
        if node is None or node is GONE:
            return GONE
        if not isinstance(node, Mapping):
            return UNREAD
        node = node.get(key, UNREAD if node.open else GONE)
    return node


# --- a component, and where a path lies in it -------------------------------------------------------------------------

NAME = re.compile(r"[A-Za-z0-9._-]{1,200}")
FAMILIES = {"images": "image", "attachments": "attachment", "examples": "example", "partials": "partial"}
PASSED_OVER = {"node_modules", ".git"}
MARKDOWN = (".md", ".mdx", ".markdown")
PAGE_ENDINGS = MARKDOWN + (".adoc", ".asciidoc", ".asc", ".ad", "")
STYLES = ("default", "indexify", "drop")
FORM = ("path", "format", "kind", "component", "module", "published", "why", "suggest", "target", "images", "address")


class Tree:
    """One repository, read once: what stands at a path, and the components it holds."""

    def __init__(self, repo):
        self.top = os.path.realpath(repo)
        self.given = os.path.abspath(repo)
        if not os.path.isdir(self.top):
            raise NotRun("--repo is no folder")
        self._stands, self._components, self._playbooks, self._names, self._values = {}, None, {}, {}, {}
        self._sights, self._facts, self._named, self._aliases = {}, {}, None, None
        self._spelled, self._below = {}, {}
        self.menus = None  # what _menus says of this tree

    def spelled(self, path):
        """A clean path as everything here is compared by: with its accents composed where this disk finds the very same file so.
        On a Mac git writes a name composed, whoever made the file may have written it decomposed, and Antora names it as the disk
        does; on another disk the two are two files, and each path stays as it is. Of a path that is not there, the part that is."""
        if path.isascii():
            return path
        if path not in self._spelled:
            at = self.top
            for segment in path.split("/"):  # each by itself: a link under the composed name, to the folder itself, is another thing
                composed = os.path.join(at, _nfc(segment))
                at = composed if _one(composed, os.path.join(at, segment)) else os.path.join(at, segment)
            self._spelled[path] = at[len(self.top.rstrip("/")) + 1:]
        return self._spelled[path]

    def is_top(self, real):
        """Whether a real path is the repository's top, however it spells it."""
        return real == self.top or not (real + self.top).isascii() and _one(real, self.top)

    def at(self, path):
        """What stands at a clean path: absent, folder, file, other, unreadable, or, where it or a folder on the way is a
        symbolic link, link, and outside where that link leaves the repository."""
        full, last = self.top.rstrip("/"), "folder"
        for segment in path.split("/") if path else ():
            if last != "folder":
                return "absent"
            full += "/" + segment
            last = self._stands.get(full)
            if last is None:
                last = self._stands[full] = self._stand(full)
            if last in ("link", "outside", "unreadable"):
                return last
        return last

    def _stand(self, full):
        try:
            mode = os.lstat(full).st_mode
        except (FileNotFoundError, NotADirectoryError):
            return "absent"
        except (OSError, ValueError):
            return "unreadable"
        if stat.S_ISLNK(mode):
            real = os.path.realpath(full)
            return "link" if real == self.top or real.startswith(self.top.rstrip("/") + "/") else "outside"
        return "folder" if stat.S_ISDIR(mode) else "file" if stat.S_ISREG(mode) else "other"

    def read(self, path, cap):
        """The bytes of the file at a clean path. Unread where it is none, or lies behind a link."""
        stands = self.at(path)
        if stands != "file":
            raise Unread("not-a-file" if stands in ("folder", "other") else stands)
        return _bytes(os.path.join(self.top, path), cap)

    def names(self, path):
        """The names in a folder, as spelled() has them, sorted, those that open with a dot left out."""
        try:
            with os.scandir(os.path.join(self.top, path)) as entries:
                return sorted({posixpath.basename(self.spelled(_join(path, entry.name))) for entry in entries if not entry.name.startswith(".")})
        except OSError:
            return []

    def _candidates(self):
        """The path of each antora.yml, sorted: in git those it tracks or would, outside it each one a walk finds."""
        if _in_git(self.top):
            listed = _git(self.top, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", ":(glob)**/antora.yml")
            if listed is None:
                raise NotRun("git could not list the repository's files")
            found = {os.fsdecode(name) for name in listed.split(b"\0") if name}
        else:
            found, folders, walked = set(), [""], 0
            while folders:
                folder, walked = folders.pop(), walked + 1
                if walked > FOLDER_CAP:
                    raise NotRun("the folder is no git repository and holds too many folders")
                try:
                    with os.scandir(os.path.join(self.top, folder)) as entries:
                        for entry in entries:
                            if entry.name == "antora.yml":
                                found.add(_join(folder, entry.name))
                            elif entry.is_dir(follow_symlinks=False) and entry.name not in PASSED_OVER:
                                folders.append(_join(folder, entry.name))
                except OSError:
                    continue
        return sorted({self.spelled(path) for path in found if not PASSED_OVER & set(path.split("/"))})

    def components(self):
        """({root: Component}, [what was not read], {root whose antora.yml was not read}). Those whose root is in aside are none
        that the verb components names, and unread says nothing of them."""
        if self._components is None:
            known, unread, closed, found = {}, [], set(), self._candidates()
            self.unused = _unused(self, {posixpath.dirname(path) or "." for path in found})
            self.aside = self.unused - _recorded(self, self.unused)
            for path in found:
                root = posixpath.dirname(path) or "."
                told = [] if root in self.aside else unread
                try:
                    known[root] = self._component(root, _yaml(self.read(path, YAML_CAP)), told)
                except Unread as problem:
                    if problem.why == "absent":  # git still lists it
                        continue
                    closed.add(root)
                    told.append({"path": path, "why": problem.why})
            self._components = known, unread, closed
        return self._components

    def listed(self):
        """The components that the verb of that name gives, by root."""
        known, _, _ = self.components()
        return [known[root] for root in sorted(known) if root not in self.aside]

    def root_of(self, path):
        """The root of the component a clean path is a part of, or None. One at the top, and one of aside, holds what Antora reads
        of it alone: the rest is somebody else's, a Markdown site's too. An example's own component is a part of the one whose
        examples/ hold it."""
        known, _, closed = self.components()
        aside, root = None, posixpath.dirname(path)
        while True:
            at = root or "."
            if at in known or at in closed:
                if at in self.aside:
                    aside = aside or (at if self._reads(at, path) else None)
                elif root or self._reads(at, path):
                    return at if aside is None or at in known and self._lies(known[at], path, path if at == "." else path[len(at) + 1:])["kind"] != "other" else aside
            if not root:
                return aside
            root = posixpath.dirname(root)

    def _reads(self, root, path):
        """Whether Antora reads the file at a clean path below root as one of the component whose antora.yml stands there."""
        known, _, _ = self.components()
        first = (path if root == "." else path[len(root) + 1:]).split("/")[0]
        flat = known[root]["layout"] == "pages" if root in known else self.at(_join(root, "modules")) != "folder"
        return first in ("antora.yml", "modules") or flat and (first == "pages" or first in FAMILIES) or path in (known.get(root, {}).get("nav") or ())

    def _component(self, root, said, unread):
        def not_read(key, why):
            row = {"path": _join(root, "antora.yml"), "why": why, "key": key}
            if row not in unread[-10:]:
                unread.append(row)

        name = _look(said, "name")
        name = "true" if name is True else "false" if name is False else name
        if not isinstance(name, str) or not NAME.fullmatch(name) or name in (".", ".."):
            not_read("name", "form" if name is UNREAD else "absent" if name is None or name is GONE else "characters")
            name = None
        version = _look(said, "version")
        if version is GONE:
            version = {"from": "playbook", "value": None}
        elif version is True or isinstance(version, Mapping):
            version = {"from": "branch", "value": None}
        elif version is None or (isinstance(version, str) and len(version) <= 200 and "/" not in version and version not in (".", "..")):
            version = {"from": "antora.yml", "value": version or None}
        else:
            not_read("version", "form")
            version = {"from": "unknown", "value": None}
        listed = _look(said, "nav")
        nav = None
        if isinstance(listed, list) and len(listed) > TEXT_CAP:
            not_read("nav", "too-large")
        elif isinstance(listed, list):
            nav = []
            for entry in listed:
                why, path = self._nav_entry(root, entry)
                if why:
                    not_read("nav", why)
                elif path not in nav:
                    nav.append(path)
        elif listed is not GONE and listed is not None:
            not_read("nav", "form")
        set_ = _look(said, "asciidoc", "attributes")
        # a name that ends in ! or stands over nothing is unset
        self._names[root] = {name.rstrip("@").lower() for name, value in set_.items() if "!" not in name and value not in (None, False)} if isinstance(set_, Mapping) else set()
        self._values[root] = {name.lower(): value[:-1] if value.endswith("@") else value for name, value in set_.items() if isinstance(value, str)} if isinstance(set_, Mapping) else {}
        modules = _join(root, "modules")
        layout = self.at(modules)
        if layout in ("link", "outside", "unreadable"):
            unread.append({"path": modules, "why": layout})
        layout = "pages" if layout in ("absent", "file", "other") else "modules"
        if layout == "pages":
            held = [("ROOT", root, ("images",))]
        else:
            held = [(module, _join(modules, module), ("images", "assets/images")) for module in (self.names(modules) if self.at(modules) == "folder" else ())
                    if self.at(_join(modules, module)) == "folder"]
        return {"root": root, "layout": layout, "name": name, "version": version, "nav": nav,
                "modules": [{"name": module, "images": self._image_folder(folder, names, unread)} for module, folder, names in held]}

    def _nav_entry(self, root, entry):
        """(why it is not taken, or None; its path from the top)"""
        if not isinstance(entry, str) or len(entry) > TEXT_CAP:
            return "form", None
        if entry.startswith("/") or ".." in entry.split("/"):
            return "outside", None
        if _clean(entry) != entry or not entry:  # Antora compares it with the paths of its files, letter for letter
            return "form", None
        if not entry.endswith(".adoc"):
            return "ending", None
        path = self.spelled(_join(root, entry))
        stands = self.at(path)
        return {"absent": None, "file": None, "folder": "not-a-file", "other": "not-a-file"}.get(stands, stands), path

    def _image_folder(self, folder, names, unread=None):
        """The first of names that is a folder in folder, or None; a link there is no folder to put a file in."""
        for name in names:
            stands = self.at(_join(folder, name))
            if stands == "folder":
                return _join(folder, name)
            if stands in ("link", "outside"):
                if unread is not None:
                    unread.append({"path": _join(folder, name), "why": stands})
                return None
        return None

    def named(self):
        """{name: [Component]}. One of aside stands there only where no other has its name: a test's is often called as the site's."""
        if self._named is None:
            self._named, aside = {}, {}
            for root, component in self.components()[0].items():
                if component["name"] is not None:
                    (aside if root in self.aside else self._named).setdefault(component["name"], []).append(component)
            self._named = dict(aside, **self._named)
        return self._named

    def attributes(self, component):
        """The names that the antora.yml of a component, or of another part of it here, sets on each page."""
        parts = [component] + [one for one in self.named().get(component["name"], []) if one["version"] == component["version"]]
        return set().union(*(self._names[one["root"]] for one in parts))

    def values(self, component):
        """{name: value} of the texts that the antora.yml of a component sets, and of the two folders Antora names itself."""
        return dict(self._values[component["root"]], partialsdir="partial$", examplesdir="example$")

    def place(self, path):
        """What form says of a path in a component, with name, its path below its family's folder."""
        found, path = self.form(path), self.spelled(path)
        root = found["component"]["root"]
        return dict(found, name=self._lies(found["component"], path, path if root == "." else path[len(root) + 1:])["name"])

    def sight(self, path):
        path = self.spelled(path)
        if path not in self._sights:
            self._sights[path] = _Sight(self, path)
        return self._sights[path]

    def facts(self, path):
        """The _facts of a file here, or None where it cannot be read."""
        if path not in self._facts:
            try:
                self._facts[path] = _facts(_page_lines(self.read(path, PAGE_CAP)))
            except Unread:
                self._facts[path] = None
        return self._facts[path]

    def pages(self, only=None):
        """The path of each page here that a build publishes, FILES_CAP at most, or of the component at only alone."""
        left = FILES_CAP
        for root, component in self.components()[0].items():
            if only not in (None, root):
                continue
            flat = component["layout"] == "pages"
            folders = [root if flat else _join(root, "modules", module["name"]) for module in component["modules"]]
            folders = [_join(folder, "pages") for folder in folders if self.at(_join(folder, "pages")) == "folder"]
            while folders:
                folder = folders.pop()
                for name in self.names(folder):
                    path = _join(folder, name)
                    stands = self.at(path) if name[0] != "_" else None
                    if stands == "folder":
                        folders.append(path)
                    elif stands == "file" and name.endswith(".adoc") and path not in (component["nav"] or ()):
                        yield path
                        left -= 1
                        if not left:
                            return

    def holds(self, component, module, target):
        """Whether a component here has a page of its own at a module and a path below pages/."""
        if component["layout"] == "pages":
            return module == "ROOT" and self.at(_join(component["root"], "pages", target)) == "file"
        return self.at(_join(component["root"], "modules", module, "pages", target)) == "file"

    def aliases(self):
        """{(root, module, path below pages/): the page that gives this as an older name of its own}"""
        if self._aliases is None:
            self._aliases = {}
            for path in self.pages():
                self._older_names(path)
        return self._aliases

    def _older_names(self, path):
        try:
            head = _bytes(os.path.join(self.top, path), HEAD_CAP, True)
        except Unread:
            return
        found = re.search(rb"^:page-aliases:[ \t]+((?:[^\n]*\\[ \t\r]*\n)*[^\n]*)", head, re.M) if b":page-aliases:" in head else None
        if not found:
            return
        sight = self.sight(path)
        for name in re.sub(r"\\\s*\n", " ", found.group(1).decode("utf-8", "replace")).split(",")[:TEXT_CAP]:
            parts = sight.parts(name.strip() if name.strip().endswith(".adoc") else name.strip() + ".adoc", "page")
            if parts:
                for component in sight.components(parts[0], parts[1]):
                    self._aliases.setdefault((component["root"], parts[2], parts[4]), path)

    def form(self, given, playbook=None):
        """The Form of a path from the top."""
        found = dict.fromkeys(FORM)
        path = _clean(given)
        ending = posixpath.splitext(given)[1]
        found.update(path=given if path is None else path, format="asciidoc" if ending == ".adoc" else "markdown" if ending.lower() in MARKDOWN else None)
        if path == "":
            raise NotRun("a path names no file")
        path = path and self.spelled(path)
        stands = "outside" if path is None else self.at(path)
        if stands in ("outside", "link", "unreadable"):
            if found["format"] != "asciidoc" and (path or found["format"]) and not self._by_a_component(path):
                return found  # a Markdown site's own page: a link on its way, or a place elsewhere, is nothing of Antora
            return dict(found, kind="other", why="outside" if stands == "outside" else "unread")
        (known, _, closed), root = self.components(), self.root_of(path)
        if root in closed:
            return dict(found, kind="other", why="unread")
        if root is None:
            if found["format"] != "asciidoc":
                return found
            if "." not in known or "." in self.aside or stands != "absent":
                return dict(found, kind="other", why="no-component")
            lies = self._lies(known["."], path, path)  # a page to be made beside what the component at the top holds
            return dict(found, kind="other", published=False, why="outside-pages", suggest=self._suggest(known["."], lies["below"], lies["rest"]))
        component = found["component"] = known[root]
        inner = path if root == "." else path[len(root) + 1:]
        found.update(self._lies(component, path, inner))
        below, rest, _ = found.pop("below"), found.pop("rest"), found.pop("name")
        if found["published"] is False and found["why"]:
            found["suggest"] = self._suggest(component, below, rest)
        if root in self.aside and (found["published"] or found["suggest"]):
            return dict(found, published=None, why="unused")
        if found["published"]:
            found["address"] = self._address(component, found["module"], found["target"], playbook)
        return found

    def _by_a_component(self, path):
        """Whether a clean path that is not looked at, or the place its links lead to, is a component's here."""
        if path is None:
            return False
        real = os.path.realpath(os.path.join(self.top, path))
        return any(one and self.root_of(one) for one in (path, self.spelled(real[len(self.top.rstrip("/")) + 1:]) if real.startswith(self.top.rstrip("/") + "/") else ""))

    def _lies(self, component, path, inner):
        """What the place says, with below, the folder of the pages it belongs to, rest, its segments there, and name, its path
        below its family's folder."""
        root, flat, segments = component["root"], component["layout"] == "pages", inner.split("/")
        fresh = flat and self.at(_join(root, "pages")) == "absent"  # no page yet: either layout can begin here
        found = {"kind": "other", "module": None, "published": False, "why": "outside-pages", "target": None, "images": None,
                 "below": _join(root, "pages" if flat and not fresh else "modules/ROOT/pages"), "rest": segments, "name": None}
        if self.at(_join(root, "modules")) in ("link", "outside", "unreadable"):
            return dict(found, published=None, why="unread")
        if segments[0] == "modules" and (not flat or fresh):
            if len(segments) < 3:
                return dict(found, rest=segments[1:] or segments)
            folder, module, rest = _join(root, "modules", segments[1]), segments[1], segments[2:]
            old = ("images", "assets/images")
        elif flat and segments[0] != "modules" and (not fresh or segments[0] == "pages" or segments[0] in FAMILIES):
            folder, module, rest, old = root, "ROOT", segments, ("images",)
        elif path in (component["nav"] or ()):
            return dict(found, kind="nav", why=None)
        else:  # a page of one layout where the root has the other: Antora passes it over
            rest = segments[2:] if segments[0] == "modules" else segments
            return dict(found, rest=rest[1:] if rest[:1] == ["pages"] and len(rest) > 1 else rest or segments)
        found.update(module=module, below=_join(folder, "pages"), rest=rest)
        images = self._image_folder(folder, old)
        if images is None and not any(self.at(_join(folder, name)) in ("link", "outside") for name in old):
            images = _join(folder, "images")
        kind, below = None, rest[1:]
        if len(rest) > 2 and rest[:2] == ["pages", "_partials"]:
            kind, below = "partial", rest[2:]
        elif len(rest) > 2 and rest[0] == "assets" and rest[1] in ("images", "attachments") and not flat:
            kind, below = FAMILIES[rest[1]], rest[2:]
        elif len(rest) > 1:
            kind = "page" if rest[0] == "pages" else FAMILIES.get(rest[0])
        if kind == "image" and "." not in below[-1]:
            kind = None
        name = "/".join(below)
        if path in (component["nav"] or ()):
            return dict(found, kind="nav", why=None, images=images)
        if kind is None:
            return found if not flat or len(rest) > 1 else dict(found, module=None)
        if kind != "page":
            return dict(found, kind=kind, why=None, images=images, target=name if kind == "image" else "%s$%s" % (kind, name), name=name)
        found.update(kind=kind, rest=below, images=images, name=name)
        if module.startswith(".") or any(segment[0] in "_." for segment in below):
            return dict(found, why="private-name")
        if not name.endswith(".adoc"):
            return dict(found, why="ending")
        return dict(found, published=True, why=None, target=name)

    def _suggest(self, component, below, rest):
        """The path a build would publish such a page at, or None: a name of a file of another kind, a folder or a file that
        somebody keeps private, or a path where something stands already."""
        stem, ending = posixpath.splitext(rest[-1])
        if ending.lower() not in PAGE_ENDINGS or any(segment[0] in "_." for segment in rest):
            return None
        path = _join(below, *rest[:-1], stem + ".adoc")
        if self.at(path) != "absent":
            return None
        return path if self._lies(component, path, path if component["root"] == "." else path[len(component["root"]) + 1:])["published"] else None

    def _address(self, component, module, target, playbook):
        """The page's web address, less the site's: certain only where the playbook says how addresses are built."""
        version = component["version"]
        if component["name"] is None or version["from"] != "antora.yml":
            return None
        style, certain = self._addresses(playbook)
        name = target[:-len(".adoc")] + ".html"
        if style == "indexify":
            name = name[:-len("index.html")] if posixpath.basename(name) == "index.html" else name[:-len(".html")] + "/"
        elif style == "drop":
            name = name[:-len("index.html")] if posixpath.basename(name) == "index.html" else name[:-len(".html")]
        parts = [component["name"] if component["name"] != "ROOT" else "", version["value"] if version["value"] not in (None, "master") else "",
                 module if module != "ROOT" else ""]
        return {"path": "/".join([part for part in parts if part] + [name]), "certain": certain}

    def _addresses(self, playbook):
        """(the style of the addresses, whether that is all there is to know)"""
        if playbook is None:
            return "default", False
        if playbook not in self._playbooks:
            try:
                said = self.playbook(playbook)
                style = _look(said, "urls", "html_extension_style")
                style = "default" if style in (GONE, None) else style
                more = [_look(said, *keys) for keys in (("urls", "latest_version_segment"), ("urls", "latest_prerelease_version_segment"), ("antora", "extensions"))]
                self._playbooks[playbook] = (style if style in STYLES else "default", style in STYLES and all(one in (GONE, None, []) for one in more))
            except Unread:
                self._playbooks[playbook] = "default", False
        return self._playbooks[playbook]

    def inside(self, given):
        """A path from the top, for one that is given from there or whole."""
        for top in (self.given, self.top):
            if (given + "/").startswith(top.rstrip("/") + "/"):
                return given[len(top.rstrip("/")) + 1:]
        if given.startswith("/") and not (given + self.top).isascii():  # the top itself can be spelled in two ways
            if given not in self._below:
                at = given
                while at.strip("/") and not _one(at, self.top):
                    at = os.path.dirname(at)
                self._below[given] = given[len(at) + 1:] if at.strip("/") else given
            return self._below[given]
        return given

    def playbook(self, given):
        """The Mapping of a playbook of this repository, by its path from the top or its whole path. Unread for any other."""
        path = _clean(self.inside(given))
        if not path:
            raise Unread("outside")
        return _yaml(self.read(path, YAML_CAP))


def form(repo, path, playbook=None):
    """The Form of a path, as the verb prints it. repo is the repository's top, or a Tree of it."""
    return (repo if isinstance(repo, Tree) else Tree(repo)).form(path, playbook)


# --- a playbook -------------------------------------------------------------------------------------------------------

# The one redaction rule, workflows-core's, as its specs-git.py holds it: this plugin cannot reach that script, so it
# carries the text byte for byte, as the self-test checks in a checkout of the repository.
def redact_url(url):
    """<url>, a remote's URL, with every credential it can carry stripped: the one redaction rule. specs-git.py's
    redact-url prints it; run-folder.py applies it to its identity and dev-workflows' run-state.py to what it keeps and
    prints of origin's URL, each script holding this function byte for byte, as their selftests check. A <scheme>://
    URL loses everything after :// through the last @ it holds: its userinfo, and, failing closed as owner-repo does,
    everything before an @ that follows its first / too, since a userinfo holding a raw / cannot be told from a path by
    its text (https://host/acme/repo@v2.git keeps https://v2.git, and so two repositories whose paths end in the same
    text after an @ give one value, the accepted cost) -- save an ssh:// URL (ASCII case aside) whose one @ follows a
    plain login name, letters, digits, ., _ and -, which keeps it, as an scp-like URL keeps its user, and a file:///
    URL, whose authority is empty, kept whole. Everything from its first ? or # goes too, since a query can hold a token
    (?private_token=…), and where an @ follows that, everything after ://, since the @ can be the token's own. A path -- one opening with /, ./ or ../, one holding no :, or one with a
    / before its first : -- carries no credential and is kept whole. A <transport>::<address> keeps its transport and
    redacts its address. An scp-like [<user>@]<host>:<path> keeps its user, an SSH login name, which authenticates
    nothing, where that is a plain login name and no @ follows its first :, and otherwise loses everything through its
    last @. What it returns holds no text before the @ it stripped through, so redacting it again changes nothing: two
    runs, and two releases, compare equal."""
    scheme = re.match(r"[A-Za-z][A-Za-z0-9+.-]*://", url)
    if scheme and url[:8].lower() != "file:///":
        rest, query = re.fullmatch(r"([^?#]*)(.*)", url[scheme.end():], re.DOTALL).groups()
        if "@" in query:
            return url[:scheme.end()]
        user, at, after = rest.partition("@")
        if url[:6].lower() == "ssh://" and at and "@" not in after and re.fullmatch(r"[A-Za-z0-9._-]+", user):
            return url[:scheme.end()] + rest
        return url[:scheme.end()] + rest.rpartition("@")[2]
    transport = re.match(r"[A-Za-z0-9][A-Za-z0-9+.-]*::", url)
    if transport:
        return url[:transport.end()] + redact_url(url[transport.end():])
    head, colon, tail = url.partition(":")
    if scheme or url.startswith(("/", "./", "../")) or not colon or "/" in head:
        return url
    user, at, _host = head.rpartition("@")
    if "@" not in tail and (not at or re.fullmatch(r"[A-Za-z0-9._-]+", user)):
        return url
    return url.rpartition("@")[2]


def _shown(url):
    """url without a credential, and without the login name an SSH address keeps."""
    return re.sub(r"(?i)\A((?:(?:[a-z][a-z0-9+.-]*:)?//)?)[^/]*(?:@|%40)", r"\1", redact_url(url)) if _is_remote(url) else url


def _is_remote(url):
    """Whether Antora clones url, and so reads a copy of its own and no folder of this machine: its own test."""
    return bool(re.search(r":(?://|[^/\\])", url))


def _split(text, by):
    """The parts of a list written in one text, the commas between braces left alone."""
    depth, out, last = 0, [], 0
    for sign in re.finditer(r"[{}]|" + by, text):
        if sign.group() in "{}":
            depth = max(0, depth + (1 if sign.group() == "{" else -1))
        elif not depth:
            out.append(text[last:sign.start()])
            last = sign.end()
    return [part.strip() for part in out + [text[last:]] if part.strip()]


def _texts(value, by=","):
    """A list of texts, given as one or in one text; None where it is not there, UNREAD where it is anything else."""
    if value is GONE or value is UNREAD:
        return None if value is GONE else UNREAD
    if value is None or value is False:
        return []
    if isinstance(value, (str, list)) and len(value) <= TEXT_CAP and all(isinstance(one, str) and len(one) <= TEXT_CAP for one in value):
        return value if isinstance(value, list) else _split(value, by)
    return UNREAD


def playbook_answer(said):
    """What the verb playbook prints of a playbook's Mapping."""
    unread = []

    def one(key, value, wanted):
        if value is GONE or value is None or isinstance(value, wanted) and len(value) <= TEXT_CAP:
            return None if value is GONE else value
        unread.append(key)
        return None

    answer = {"failure_level": one("failure_level", _look(said, "runtime", "log", "failure_level"), str),
              "output_dir": one("output_dir", _look(said, "output", "dir"), str)}
    if _look(said, "output", "destinations") not in (GONE, None, []) and "output_dir" not in unread:
        unread.append("output_dir")  # the site may go somewhere else, or nowhere as a folder
    answer["extension_style"] = one("extension_style", _look(said, "urls", "html_extension_style"), str)
    answer["latest_segment"] = one("latest_segment", _look(said, "urls", "latest_version_segment"), str)
    listed, sources, remote = one("sources", _look(said, "content", "sources"), list), None, []
    if listed is not None:
        sources = [_source(said, source, "sources[%d]" % at, unread) for at, source in enumerate(listed)]
        remote = [source["url"] for source in sources if source["url"] is not None and _is_remote(source["url"])]
    bundle = _look(said, "ui", "bundle", "url")
    if bundle is UNREAD or isinstance(bundle, str) and len(bundle) > TEXT_CAP:
        unread.append("remote")
    elif isinstance(bundle, str) and _is_remote(bundle):
        remote.append(_shown(bundle))
    named = [_look(said, *keys) for keys in (("antora", "extensions"), ("asciidoc", "extensions"), ("antora", "generator"))]
    if UNREAD in named:
        unread.append("extensions")
    return dict(answer, sources=sources, extensions=any(value not in (GONE, None, []) for value in named),
                remote=list(dict.fromkeys(remote)), unread=unread)


def _source(said, source, name, unread):
    """One content source, a value it does not set taken from the playbook's content, as Antora does."""
    if not isinstance(source, Mapping):
        unread.append(name)
        return dict.fromkeys(("url", "branches", "start_paths", "worktrees"))

    def own(key, *others):
        value = _look(source, key)
        for other in others:
            value = _look(source, other) if value is GONE else value
        return value

    url = own("url")
    url = None if url is GONE else _shown(url) if isinstance(url, str) and len(url) <= TEXT_CAP else UNREAD
    found = {"url": url}
    branches, worktrees = own("branches"), own("worktrees")
    found["branches"] = _texts(_look(said, "content", "branches") if branches is GONE else branches)
    paths = _texts(own("start_paths", "startPaths"), r",(?=\s)")
    if paths is None:
        paths = own("start_path", "startPath")
        paths = None if paths in (GONE, None) else [paths] if isinstance(paths, str) and len(paths) <= TEXT_CAP else UNREAD
    found["start_paths"] = paths
    worktrees = _look(said, "content", "worktrees") if worktrees is GONE else worktrees
    # nothing after the colon switches them off, as false does
    if worktrees is GONE or worktrees is None:
        found["worktrees"] = None if worktrees is GONE else False
    else:
        found["worktrees"] = worktrees if isinstance(worktrees, bool) or isinstance(worktrees, str) and len(worktrees) <= TEXT_CAP else _texts(worktrees)
    for key, value in found.items():
        if value is UNREAD:
            unread.append("%s.%s" % (name, key))
            found[key] = None
    return found


# A list of sources under content, in each way TOML has to write it.
TOML_BOOK = re.compile(rb"""^[ \t]*(?: \[\[ [ \t]* content [ \t]* \. [ \t]* sources [ \t]* \]\]
    | (?: content [ \t]* \. [ \t]* | content [ \t]* = [ \t]* \{ [^\n]{0,1000}? \b | \[ [ \t]* content [ \t]* \] [^\n]* \n (?: (?! [ \t]* \[ ) [^\n]* \n ){0,200}? [ \t]* )
      sources [ \t]* = [ \t]* \[ )""", re.M | re.X)


def _json_book(data):
    """The Mapping of a playbook in JSON, or None for any other file. Antora reads JSON5 there: Unread where it is one in a form
    that JSON has not, such as a comment or a name without quotes."""
    def read(value):
        return Mapping((key, read(one)) for key, one in value.items()) if isinstance(value, dict) else [read(one) for one in value] if isinstance(value, list) else value

    try:
        said = read(json.loads(data.decode("utf-8-sig")))
    except (ValueError, RecursionError):
        if re.search(rb"""\bcontent["']?\s{0,99}:\s{0,99}\{""", data) and re.search(rb"""\bsources["']?\s{0,99}:\s{0,99}\[""", data):
            raise Unread("form") from None
        return None
    return said if isinstance(_look(said, "content", "sources"), list) else None


def _playbooks(tree):
    """[(its folder, what playbook_answer says of it)] of each playbook that git tracks or would, or None where one cannot be
    read, or git cannot say."""
    reader, found = _git_read(), []
    try:
        listed = reader.run(reader.inert(tree.top, _git_env(), GIT_TIMEOUT), "grep", "-l", "-z", "-w", "--untracked", "--all-match", "-e", "sources", "-e", "content",
                            "--", "*.yml", "*.yaml", "*.json", "*.toml", settings=AS_SPELLED, capture_output=True, timeout=GIT_TIMEOUT)
    except (reader.NotRun, OSError, subprocess.SubprocessError):
        return None
    if listed.returncode not in (0, 1):  # 1: none holds both words
        return None
    for path in sorted(os.fsdecode(name) for name in listed.stdout.split(b"\0") if name):
        if PASSED_OVER & set(path.split("/")):
            continue
        try:
            data = tree.read(tree.spelled(path), YAML_CAP)
        except Unread as problem:
            if problem.why == "too-large":  # a playbook is written by hand: this is a source map, or a lock file
                continue
            return None
        try:
            if path.endswith(".json"):
                said = _json_book(data)
            elif path.endswith(".toml"):
                if TOML_BOOK.search(data):
                    return None  # what reads TOML came to Python with 3.11
                continue
            else:  # as a playbook has it
                said = _yaml(data) if re.search(rb"^(?:content[ \t]*:|\{)", data, re.M) else None
        except Unread:
            return None
        if said is None:
            continue
        said = playbook_answer(said)
        if any(name.startswith("sources") for name in said["unread"]):
            return None
        if said["sources"]:
            found.append((posixpath.dirname(tree.spelled(path)), said))
    return found


def _is_set(tree, name, *but):
    """Whether a YAML file here, a playbook perhaps, holds the name of a setting; True where git cannot say. but: which are none of these."""
    reader = _git_read()
    try:
        return reader.run(reader.inert(tree.top, _git_env(), GIT_TIMEOUT), "grep", "-q", "-w", "-F", "--untracked", "-e", name, "--", "*.yml", "*.yaml", *but,
                          settings=AS_SPELLED, capture_output=True, timeout=GIT_TIMEOUT).returncode != 1
    except (reader.NotRun, OSError, subprocess.SubprocessError):
        return True


def _place_of(url):
    """A repository's address as host and path alone, by which two ways to write it are told for one."""
    found = re.sub(r"(?i)\A[a-z][a-z0-9+.-]*://", "", _shown(url)).replace(":", "/", 1)
    host, _, path = re.sub(r"(?:\.git)?/*\Z", "", found).partition("/")
    return host.lower(), path.strip("/")


def _named(tree, root, starts):
    """Whether the start paths of a source name a folder of its repository, or None where one is in a form not known here."""
    return _matches(root, [start if start in (".", "") else ("!" if start[0] == "!" else "") + (tree.spelled(_clean(start.lstrip("!").strip("/")) or "") or ".") for start in starts], "[^/]*")


def _recorded(tree, roots):
    """Those of the folders that a space of the docs profile names, by itself or by its modules/ or pages/: somebody said that a
    site has them. All of them where the profile cannot be read."""
    if not roots:
        return set()
    try:
        spaces = _look(_yaml(tree.read(".dev-workflows/docs-profile.yml", YAML_CAP)), "spaces")
    except Unread as problem:
        return set() if problem.why == "absent" else set(roots)
    named = [_look(space, "content_root") for space in spaces] if isinstance(spaces, list) else [spaces]
    if UNREAD in named:
        return set(roots)
    named = {tree.spelled(_clean(one) or ".") for one in named if isinstance(one, str)}
    return {root for root in roots if named & {root, _clean(_join(root, "modules")), _clean(_join(root, "pages"))}}


def _unused(tree, roots):
    """Those of the folders that hold an antora.yml which are no component here, as the docstring says of components."""
    books = _playbooks(tree) if roots and _in_git(tree.top) else None
    if not books:
        return set()
    listed = _git(tree.top, "config", "--get-regexp", r"^remote\..*\.url$")
    own = {_place_of(line.partition(" ")[2]) for line in os.fsdecode(listed or b"").splitlines()}
    taken, apart, perhaps = set(), set(), set()  # perhaps: by a source on a server, whose address can be another one of this repository
    for folder, said in books:
        for source in said["sources"]:
            url, starts = source["url"], source["start_paths"] or ["."]
            if url is None:
                return set()
            here = not _is_remote(url) or _place_of(url) in own
            if _is_remote(url):
                bases = {"."}
            else:  # Antora takes `.` for the playbook's folder, and any other path from where it runs
                near = [os.path.join(tree.top, folder, url)] + ([] if url == "." or url.startswith("./") else [os.path.join(tree.top, url), os.path.expanduser(url)])
                bases = {"." if tree.is_top(one) else _clean(tree.inside(one)) for one in map(os.path.normpath, near) if tree.is_top(one) or (one + "/").startswith(tree.top.rstrip("/") + "/")}
            for base in {"."} if "." in bases else bases:
                for root in roots:
                    below = root if base == "." else posixpath.relpath(root, base)
                    if below.startswith("../") or below == "..":
                        continue
                    named = _named(tree, below, starts)
                    if named is None and here:
                        return set()
                    if named or named is None:
                        (apart if base != "." else taken if here else perhaps).add(root)
    return (roots - taken if taken else apart) - perhaps


def _repository_of(path):
    """The top of the repository a file lies in, by the .git that stands beside or above it: the nearest one that no link
    leads to, else the nearest, else the file's own folder."""
    at, first = os.path.dirname(path), None
    while True:
        if os.path.lexists(os.path.join(at, ".git")):
            if not os.path.islink(at):
                return at
            first = first or at
        if os.path.dirname(at) == at:
            return first or os.path.dirname(path)
        at = os.path.dirname(at)


# --- the text of a person or of the product, so that every character shows --------------------------------------------

# A text needs no mark where each of its signs stands in a place of this list: the whole list, for a sign that is not in it, or
# that has something else beside it, may be one AsciiDoc acts on, in this text, with what a run writes round it, or where two
# such texts meet. An entry is one sign, looked at with the one before it and the ones after. Each was built: a new one goes
# into check-sample.py's p8-signs first, and its case literal-agrees has to pass.
LATIN = "A-Za-z0-9À-ÖØ-öø-ɏ"  # what the program that builds and this one both take for a letter or a digit
SIGNS = r"""
  [^\W_]                                                    # a letter, a digit
| [,?!€£¥°§©®™…–—‘’‚“”„«»×÷±−≤≥≠→←·]
| (?<=[^\s(])[ ](?=[^\s)])                                  # one blank, inside the text
| (?<=[^\W_])[.](?![.]) | (?<=[)%"”’»°/>])[.](?![.])        # the end of a sentence, 1.2, a.b
| (?<![^\s("])[.](?=[^\W_])                                 # .env
| (?<![:/])/(?=[^/]) | (?<=[^:/])/\Z
| (?<=[^\W_])-(?=[^\W_]) | (?<=[ ])-(?=[ ]) | (?<![^\s(])-(?=[^\W_])
| (?<=[LATIN])[_+](?=[LATIN]) | (?<=[ ])[+](?=[ ])          # KEEP_DAYS, Ctrl+S
| (?<=[^;]);(?=[^;])
| (?<=[0-9]):(?=[0-9])
| (?<=[^\W_])% | (?<=[ ])%
| (?<![$])[$](?=[^\W_])
| (?<=[ ])&(?=[ ]) | (?<=[^\W_])&(?=[^\W_]{1,40}(?:_|[^\w;]))  # never R&D alone: `&D` could go on as the name of a character
| [(](?!(?:C|R|TM)[)])(?=[^\s(]) | (?<=\S)[)]
| (?<![^\s(/])<(?=[^\W\d_][^<>]{0,60}>) | (?<=[^\W_])>(?=[ .,;:?!)/]|\Z)   # <name>; `a > b` in double quotes can be a menu
""".replace("LATIN", LATIN)
# "x" inside a text, whose first mark could else open a menu that a run's own ` > "` closes. As the last sign, with the backquote
# or the curved quote a run sets behind it, it could open one of these too
QUOTES = r"""
| (?<![^\s(])"(?=[^\W_][^"]{0,200}") | (?<=[ (])"(?=/[^"]{0,200}") | (?<=[^\W_]|[/.,?!%)>])"(?=[ .,;:?!)])
"""
IN_A_LINE = re.compile(SIGNS + QUOTES + r"""
| (?<=[^\W_A-Z]|[)">]):(?=[ ])                              # not NOTE: and the like
| (?<=[^\W_])=(?=[^\W_]) | (?<=[ ])=(?=[ ])
""", re.X)
IN_BRACKETS = re.compile(SIGNS + QUOTES + r'| (?<=[^\W_]|[)">]):(?=[ ]) | (?<=[%s])"\Z' % LATIN, re.X)  # no backquote opens a curved quote behind a letter
IN_QUOTES = re.compile(SIGNS + r"| (?<=[^\W_]|[)>]):(?=[ ]) | =", re.X)
IN_A_HEADER = re.compile(r"""[^\W_] | [,?!€£¥°§©®™…–—‘’‚“”„«»×÷±−≤≥≠→←·] | (?<=\S)[ ](?=\S) | ["#$%&'()*./:;<=>@\]^_`|}~-] | [+](?!\Z)""", re.X)
CLOSED = re.compile(r"[^()]*(?:[(][^()]*[)][^()]*)*")
# a block's title, `((` behind a run's own bracket, a list's number, and what such brackets make a (C) of
STARTS_A_LINE = re.compile(r"[.(]|(?:[0-9]+|[A-Za-z])[.](?:[ ]|\Z)|(?:C|R|TM)\Z")
# with the next `|` right behind it, a cell's style (`Size m`), a number and that (`2.0+b`), or, behind it the `*` that ends a bold
# text, how often the cell stands there (`Release 2`)
ENDS_A_CELL = re.compile(r"(?:\A|[ ])(?:(?:[0-9]+(?:[.][0-9]*)?|[.][0-9]+)[+])?[a-z]\Z|[ ](?:[0-9]+(?:[.][0-9]*)?|[.][0-9]+)\Z")

TERM = re.compile(r"(?<=:)(?=:{1,3}[ \t])|(?<=;)(?=;[ \t])")  # inside what ends a term of a description list: there a mark ends too
REFERENCE = re.compile(r"\{([A-Za-z0-9_][A-Za-z0-9_-]*)\}")
# what an image's description acts on: {name}, a character by its name or number, and what becomes a typographic sign. A
# backslash before it keeps it, and is lost itself. Where that backslash would show, as behind a letter that is none of LATIN's,
# the signs stand by their numbers, and so do backslashes of the text's own that would be lost: `odd`
IN_AN_IMAGE = re.compile(r"""\{(?=[LATIN_][LATIN_-]*\}) | &(?=(?:[A-Za-z]{2,}[0-9]{0,2}|\#[0-9]{2,6}|\#x[0-9A-Fa-f]{2,5});) | \.\.\. | \((?:C|R|TM)\)
| [-=](?=>) | <(?=[-=]) | `' | (?<![^ \\])--(?![^ ]) | (?<=[LATIN_])--(?=[LATIN_]) | (?<=[LATIN])'(?=[LETTER])
| (?P<odd>(?<!\\)\\*\{(?=(?:set|counter2?):|\w[\w-]*\\?\}) | (?<=\w)\\(?=--\w|'[^\W\d_]) | (?<=\w)--(?=\w) | (?<=[^\W_])'(?=[^\W\d_]))
""".replace("LATIN", LATIN).replace("LETTER", LATIN.replace("0-9", "")), re.X)


def _unacted(text, signs):
    """Whether each sign of text stands in a place signs names, and each bracket is closed."""
    return len(signs.findall(text)) == len(text) and bool(CLOSED.fullmatch(text))


def _passed(text):
    """text in the mark that keeps each sign."""
    return "".join("pass:c[%s]" % part.replace("]", "\\]") for part in TERM.split(text))


def literal(place, text):
    """(the AsciiDoc that shows text in that place, None), or (None, why there is none): the text as it stands where no sign of
    it is acted on there, else with the mark that place takes. The forms are those a build showed: scripts/antora/answers.json
    in the plugin's repository, p1-*, p2-* and p8-signs."""
    if not text.strip():
        return None, "there is no text"
    if re.search(r"[\x00-\x08\x0a-\x1f\x7f-\x9f\u2028\u2029]", text):
        return None, "the text is more than one line, or holds a character that does not print"
    if place in ("line", "cell"):
        if _unacted(text, IN_A_LINE) and not STARTS_A_LINE.match(text) and not (place == "cell" and ENDS_A_CELL.search(text)):
            return text, None
        body = text.rstrip("\\")
        shown = (_passed(body) if body else "") + "{backslash}" * (len(text) - len(body))
        return shown.replace("|", "\\|") if place == "cell" else shown, None
    if place == "alt":
        shown = IN_AN_IMAGE.sub(lambda found: "".join("&#%d;" % ord(sign) for sign in found.group()) if found.group("odd") else "\\" + found.group(), text)
        if not re.search(r"""[,=]|\A\s|\s\Z|\A["']""", text):
            return shown, None
        if text.endswith("\\"):
            return None, "an image's description that needs double quotes cannot end in a backslash"
        return '"%s"' % shown.replace('"', '\\"'), None
    # a {name} is written \{name} here: for the signs beside it, a letter that is none of LATIN's
    bare, shown = REFERENCE.sub("\u03b1", text), REFERENCE.sub(r"\\\g<0>", text)
    if place == "description":
        return (shown if _unacted(bare, IN_A_HEADER) else "pass:c[%s]" % text), None
    if _unacted(bare, IN_BRACKETS):
        return shown, None
    if _unacted(bare, IN_QUOTES):
        return '"%s"' % shown, None
    if text.endswith("\\"):
        return None, "a link's text cannot end in a backslash"
    if re.search(r"\]\\*(?:\+\+|\$\$)", text):
        return None, "`]` before `++` or `$$` breaks a link's text"
    return _passed(text), None


# --- what a run wrote -------------------------------------------------------------------------------------------------

EXACT = 200 * 1000 * 1000  # lines of one text times lines of the other: compared exactly up to here
SLIDE = 100  # lines a piece is moved at most to where it reads as one
STATE = "state.json"
LOCK = "lock"


def _common(old, new):
    """{line of new: line of old}, from 0, of the lines the two texts share, in one order in both: as many as there are,
    but where two long texts have hardly a line in common, where it is a good many."""
    shared, spans = {}, [(0, len(old), 0, len(new), 0)]
    while spans:
        a, b, c, d, depth = spans.pop()
        while a < b and c < d and old[a] == new[c]:
            shared[c] = a
            a, c = a + 1, c + 1
        while a < b and c < d and old[b - 1] == new[d - 1]:
            b, d = b - 1, d - 1
            shared[d] = b
        if a == b or c == d:
            continue
        if (b - a) * (d - c) <= EXACT:
            _longest(old, new, a, b, c, d, shared)
            continue
        ends = _anchors(old[a:b], new[c:d]) if depth < 8 else []
        if not ends:
            _roughly(old, new, a, b, c, d, shared)
            continue
        before = -1, -1
        for at, to in ends + [(b - a, d - c)]:
            spans.append((a + before[0] + 1, a + at, c + before[1] + 1, c + to, depth + 1))
            if at < b - a:
                shared[c + to] = a + at
            before = at, to
    return shared


def _longest(old, new, a, b, c, d, shared):
    """Adds the longest common part of old[a:b] and new[c:d] to shared: a row of bits for each line of new, whose zeros
    stand where one more line of old is matched (Hyyro 2004), read backwards."""
    places = {}
    for at in range(a, b):
        places[old[at]] = places.get(old[at], 0) | 1 << (at - a)
    full = (1 << (b - a)) - 1
    row, rows = full, [full]
    for at in range(c, d):
        hit = row & places.get(new[at], 0)
        row = (row + hit | row - hit) & full
        rows.append(row)
    at, to = b - a, d - c
    while at and to:
        if rows[to] >> (at - 1) & 1:
            at -= 1
        elif not rows[to - 1] >> (at - 1) & 1:
            to -= 1
        else:
            at, to = at - 1, to - 1
            shared[c + to] = a + at


def _anchors(old, new):
    """[(place in old, place in new)] of the lines that stand once in each, the longest run that rises in both."""
    count, where = {}, {}
    for text, step in ((old, 1), (new, 1 << 32)):
        for at, line in enumerate(text):
            count[line] = count.get(line, 0) + step
            if step == 1:
                where[line] = at
    pairs = [(where[line], at) for at, line in enumerate(new) if count[line] == 1 + (1 << 32)]
    ends, links = [], []  # patience: ends[n] is the pair a rising run of n + 1 pairs ends in with the least place in old
    for pair in pairs:
        at = bisect.bisect_left(ends, (pair[0],))
        links.append((pair, links[ends[at - 1][1]] if at else None))
        ends[at:at + 1] = [(pair[0], len(links) - 1)]
    found, link = [], links[ends[-1][1]] if ends else None
    while link:
        found.append(link[0])
        link = link[1]
    return found[::-1]


def _roughly(old, new, a, b, c, d, shared):
    """Adds to shared, for two long texts with nothing to hold on to, each line of new that old has a little further on."""
    places = {}
    for at in range(a, b):
        places.setdefault(old[at], []).append(at)
    for to in range(c, d):
        held = places.get(new[to], ())
        at = bisect.bisect_left(held, a)
        if at < len(held) and held[at] < a + 200:
            shared[to] = held[at]
            a = held[at] + 1


def _slide(text, pairs):
    """Moves each piece that only text has, where its first line is equal to the one below it or its last to the one above,
    to the place where a blank line stands above it and at its end: a block put before a block opens with its own line, not
    with the old one's. pairs, {line of text: line of the other}, is changed in place."""
    ends = [at for at in range(len(text)) if at not in pairs and at + 1 in pairs]
    for last in ends:
        first = last
        while first and first - 1 not in pairs:
            first -= 1
        if first and pairs[last + 1] != pairs[first - 1] + 1:
            continue  # lines of the other went here
        best = None
        for way in (0, -1, 1):
            for step in range(1 if way == 0 else SLIDE):
                move = way * (step + 1)
                if way < 0 and not (first + move >= 0 and first + move in pairs and text[first + move] == text[last + move + 1]):
                    break
                if way > 0 and not (last + move in pairs and text[last + move] == text[first + move - 1]):
                    break
                worth = (first + move == 0 or not text[first + move - 1]) + (not text[last + move])
                if best is None or worth > best[0]:
                    best = worth, move
        move = best[1]
        for at in range(first - 1, first + move - 1, -1):
            pairs[at + last - first + 1] = pairs.pop(at)
        for at in range(last + 1, last + move + 1):
            pairs[at - last + first - 1] = pairs.pop(at)


def _shared(old, new):
    """{line of new: line of old}, from 1, a line's end left out of the comparison."""
    old, new = [line.rstrip("\r\n") for line in old], [line.rstrip("\r\n") for line in new]
    pairs = _common(old, new)
    _slide(new, pairs)
    pairs = {at: to for to, at in pairs.items()}
    _slide(old, pairs)
    return {to + 1: at + 1 for at, to in pairs.items()}


def lines_written(old, new):
    """The lines of new, from 1, that a run wrote where old stood before: all of them where old is None."""
    return set(range(1, len(new) + 1)) - set(_shared(old or [], new))


def state(folder):
    """What keep wrote: {"top", "files": {path: the name of its copy, or None for a path that was not there}, "proofs",
    "folder"}."""
    try:
        said = json.loads(_bytes(os.path.join(folder, STATE), PAGE_CAP).decode("utf-8"))
    except (Unread, ValueError, RecursionError):
        said = None
    if not (isinstance(said, dict) and said.get("adoc-page") == 1 and isinstance(said.get("top"), str) and isinstance(said.get("proofs"), list)
            and isinstance(said.get("files"), dict) and all(name is None or isinstance(name, str) and name.isdigit() for name in said["files"].values())):
        raise NotRun("the state folder is not one this script made")
    return dict(said, folder=folder)


def kept(known, path):
    """The bytes of the first copy of a path in a state, or None where the path was not there."""
    name = known["files"][path]
    try:
        return None if name is None else _bytes(os.path.join(known["folder"], name), PAGE_CAP)
    except Unread:
        raise NotRun("a copy in the state folder could not be read") from None


def _file_of(tree, known, path):
    """The path under which a state holds the first copy of the file at path, or None: it can have been given in another spelling."""
    files = known["files"]
    return path if path in files else next((one for one in files if not one.isascii() and tree.spelled(one) == tree.spelled(path)), None)


def _outside(tree, folder):
    """The real path of a state's folder. NotRun where it lies in the repository, before anything is written there."""
    real = os.path.realpath(folder)
    if tree.is_top(real) or tree.inside(real) != real:
        raise NotRun("the state folder lies in the repository")
    return real


def _state_of(tree, folder):
    """The state in folder for this repository."""
    known = state(_outside(tree, folder))
    if not tree.is_top(known["top"]):
        raise NotRun("the state folder belongs to another repository")
    return known


def _write_state(known):
    path = os.path.join(known["folder"], STATE)
    with open(path + ".new", "w", encoding="ascii") as out:
        json.dump({key: value for key, value in known.items() if key != "folder"}, out)
    os.replace(path + ".new", path)


@contextlib.contextmanager
def _alone(folder):
    """Holds a state's folder for one call that reads and writes it, so that two made at one time lose nothing of either."""
    with open(os.path.join(folder, LOCK), "w") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        yield


def keep(tree, folder, paths):
    """Copies each path into the state before the run's first edit of it. A path the state has keeps its first copy."""
    real = _outside(tree, folder)
    try:
        with contextlib.suppress(FileExistsError):
            os.mkdir(real, 0o700)
        names = set(os.listdir(real))
        if STATE not in names and not names <= {LOCK, STATE + ".new"}:
            raise NotRun("the state folder is not one this script made")
        with _alone(real):
            return _keep(tree, folder, real, paths)
    except OSError:
        raise NotRun("the state folder could not be written") from None


def _keep(tree, folder, real, paths):
    if not os.path.exists(os.path.join(real, STATE)):
        _write_state({"adoc-page": 1, "top": tree.top, "files": {}, "proofs": [], "folder": real})
    known, answer = _state_of(tree, folder), {"kept": [], "absent": [], "refused": []}
    files = known["files"]
    for given in paths:
        path = _clean(given)
        if path == "":
            raise NotRun("a path names no file")
        held = None if path is None else _file_of(tree, known, path)
        stands = "outside" if path is None else "kept" if held is not None else tree.at(path)
        if stands == "absent":
            files[path] = None
        elif stands != "kept":
            try:
                if path is None:
                    raise Unread("outside")
                data = tree.read(path, PAGE_CAP)
            except Unread as problem:
                answer["refused"].append({"path": given if path is None else path, "why": problem.why})
                continue
            with open(os.path.join(real, str(len(files))), "wb") as out:
                out.write(data)
            files[path] = str(len(files))
        answer["absent" if files[held or path] is None else "kept"].append(path)
    _write_state(known)
    return answer


# --- a page, line by line ---------------------------------------------------------------------------------------------

# What a row says to write in place, for a writer who knows the forms of page-formats.md and not this script.
FAILING = {
    "html-comment": "An HTML comment shows as text here. Write a hidden note as a line of its own that opens with `//`, and leave any other out.",
    "markdown-link": "A Markdown link shows as text here. Write `xref:<path from pages/>[<text>]` for a page, `<web address>[<text>]` for the web, "
                     "and `pass:c[<text>]` where it has to show as it stands.",
    "markdown-image": "A Markdown image shows as text here. Write `image::<path in the module's image folder>[<description>]` on a line of its own, "
                      "or a line that opens with `// TODO:` for a picture that is not there yet.",
    "markdown-table": "A Markdown table shows as text here. Put `|===` above and below its rows, open each cell with `|`, close no row with one, "
                      "leave a blank line under the header row, and take this line out.",
    "open-block": "This line opens a block that no line closes. Close it by a line of exactly the same signs, or take this line out.",
    "indented-block": "Indented text under a step or a bullet shows as it is typed, signs and all. Take the blanks away, and put a line with "
                      "nothing but `+` in place of the blank line above it.",
    "comment-in-list": "This `//` line cuts the list in two, or throws the next block out of its step. Put it directly under the step's text, with no "
                       "blank line before it, and above any `+`.",
    "section-text": "A link to a section of another page shows its target where it has no text. Write a text between the brackets.",
    "section-id": "No section there has this id written on it. Link to the page instead, or write `[#<id>]` on the line above the section's title.",
    "bracket-text": "AsciiDoc cuts this text short, at an `=` or a comma, or after a quoted part. Put a link's text into `pass:c[…]`, each `]` in it "
                    "as `\\]`, and an image's description into double quotes, each `\"` in it as `\\\"`. Settings such as `window=_blank` stay outside.",
    "header-text": "Text directly under the title or its settings is taken for the author's name, and is lost. Put a blank line above it.",
    "joined-block": "Directly under a line of text this line is part of that text. Put a blank line above it, or, inside a step, a line with nothing but `+`.",
    "row-bar": "A bar at the end of a row opens one more, empty cell. Take it off this row, and off every other row of the table that ends in one.",
    "header-setting": "A setting of the page is lost below the header's blank line. Move it up, directly under the title or the settings there.",
    "description-pass": "In a description `pass:c[…]` shows unless it stands around the whole text. Put it around the whole, each `]` in it as it is, or "
                        "write each `{name}` as `\\{name}` without it.",
    "component-target": "This names a component as if it were a module, and leads nowhere. Write `::` after its name.",
    "sample-pass": "A code sample shows its text as it stands, `pass:c[…]` too. Write the text alone.",
    "raw-passthrough": "This lets HTML through to the page as it is. Write `pass:c[…]` around a text that has to show as it stands, or a code sample.",
    "frontmatter": "Frontmatter shows as text here. Take its lines away: the title is the first line, `= <title>`, and `:description: <text>` the next. A key "
                   "that has no such form is left out.",
    "html-tag": "An HTML tag shows as text here. For a line break write ` +` at the line's end and go on in the next; for `<b>`, `<i>`, `<sub>` and `<sup>` "
                "`*…*`, `_…_`, `~…~` and `^…^`; for a key or a button `*<its name>*`; for a rule `'''` on a line of its own; for a text that opens "
                "`[%collapsible]`, its title behind a `.`, and `====` above and below it; for a link or a picture the form of page-formats. A tag that is "
                "meant to show stands in backquotes.",
    "include-ring": "By this line a text takes itself in again: the build fails, or never ends. Take this line out, or have it take in only a tagged part "
                    "that holds no such line.",
    "page-link": "`link:` leads to a file of this name on the site, and a page has another there. Write `xref:` in its place.",
}
REPORTED = {
    "target-unseen": "No file here answers this target. Check its module and its spelling; where another repository holds it, it is right.",
    "target-placeholder": "The target holds a `{name}`, so whether a file answers it was not checked.",
    "placeholder-unknown": "Nothing here sets this `{name}`. Where the playbook does, it is right; where the text means it as it stands, write `\\{name}`.",
    "section-unseen": "No such id is written there, but the page takes in text that could not be read. Check that the section is there.",
    "list-restart": "This list starts at 1 again. Attach what stands between the two lists to its step by a line with nothing but `+`, or leave it "
                    "where two lists are meant.",
}
# What is said in place of the row's own words: of a fault with another way out, and of what can be right as it stands.
OTHERWISE = {
    "fence": "An indented fence directly under a step runs into the step's text. Take the blanks away, and put a line with nothing but `+` above it.",
    "ending": "Without `.adoc` this names a section of this page. Write `.adoc` after the page's path.",
    "blank": "One blank before a line under a step makes a code sample of it. For a command that is right; for anything else take the blank away, "
             "and put a line with nothing but `+` in place of the blank line above it.",
    "wrapped": "This line opens as an item of a list does, and is part of the text above it. Where an item is meant, put a blank line above it; where "
               "the sentence goes on, it is right.",
    "title": "This id is not written on the section: it follows from its title, and holds only as long as the title and the site's settings do. "
             "Where the pages beside this one link so, it is right.",
    "pairs": "Each block is closed as the page stands, but the lines that open and close them no longer go together as they did. Check that each "
             "still has its own.",
}
RING_CAP = 200000  # lines of the texts taken in that are looked through for a ring at most
BY_LINE = {"section-text", "section-id", "component-target", "page-link", "include-ring"} | set(REPORTED)  # rows that rest on one line and on other files
ROWS_CAP = 200  # rows of a page at most, failed and reported each; `more` says how many are left out

DELIMITER = re.compile(r"(?:-{4,}|\.{4,}|={4,}|\*{4,}|_{4,}|\+{4,}|/{4,}|--|[|,:!]={3,}|```(?!`).*)\Z")
COMPOUND = "=*_"
VERBATIM = {"source", "listing", "literal", "pass", "stem", "latexmath", "asciimath", "comment", "plantuml", "mermaid", "ditaa", "graphviz", "blockdiag", "vega",
            "vegalite", "svgbob", "d2", "structurizr", "nomnoml", "erd", "bytefield", "wavedrom", "pikchr", "excalidraw", "bpmn", "tikz"}
NOTES = ("NOTE", "TIP", "IMPORTANT", "WARNING", "CAUTION")
SAMPLES = ("source", "listing", "literal")
STARTS = NOTES + SAMPLES + ("quote", "verse", "pass", "example", "sidebar", "comment")
MATHS = ("stem", "latexmath", "asciimath")
ATTRIBUTES = re.compile(r"\[(?:|[\w.#%{,\"'].*|\[(?:|[^\W\d][\w:.-]*(?:, *.+)?|[_:][\w:.-]*(?:, *.+)?)\])\]\Z")
SETTING = re.compile(r":(!?\w[^:]*):(?:[ \t]+(.*))?\Z")
TITLE = re.compile(r"\.\.?[^ \t.]")
HEADING = re.compile(r"(={1,6}|#{1,6})[ \t]+(\S.*)")
NOTE = re.compile(r"(?:NOTE|TIP|IMPORTANT|WARNING|CAUTION):[ \t]")
MARKER = re.compile(r"[ \t]*(-|\*+|\.+|\u2022|[0-9]+\.|[A-Za-z]\.|[IVXivx]+\))[ \t]+\S")
CALLOUT = re.compile(r"<(?:[0-9]+|\.)>[ \t]")
TERMS = re.compile(r"(?::{2,4}|;;)(?:[ \t]|\Z)")
BREAK = re.compile(r"(?:'{3,}|<{3,}|([-*_])( *)\1\2\1)\Z")
INCLUDE = re.compile(r"include::([^\s\[][^\[]*)\[(.*)\]\Z")
CONDITION = re.compile(r"(?:ifdef|ifndef|ifeval|endif)::\S*\[.*\]\Z")
UNDERLINE = re.compile(r"([=\-~^+])\1+\Z")
AUTHOR = re.compile(r"\w[\w.'-]*(?: +\w[\w.'-]*){0,2} +<[^<>\s]+>\Z")
# A command as AsciiDoc's own authors put it under a step, behind a prompt
COMMAND = re.compile(r"[ \t]+(?:\S+ )?\$ \S")
PERSON = re.compile(r"[A-Z][\w'-]*\.?(?: +[A-Z][\w'-]*\.?){1,2}\Z")
LOST_SETTINGS = ("description", "keywords", "navtitle")


def _page_lines(data):
    """The lines of a page as Asciidoctor takes them: one ends at a line feed alone, and the blanks at its end are nothing."""
    lines = data.decode("utf-8", "replace").lstrip("\ufeff").split("\n")
    if lines and not lines[-1]:
        lines.pop()
    return [line.rstrip() for line in lines]


def _mark(marker):
    """The kind and the level of a list a marker is of: `**` and `..` have their own, 3. and 4. have one, and b) and c) too."""
    return marker if marker[0] in "*.-" else marker[-1]


def _comment(line):
    return line.startswith("//") and not line.startswith("///")


def _frontmatter(lines):
    """(the line the frontmatter of a Markdown page opens on, on top of this one, from 0; the line below it), or None."""
    first = next((at for at, line in enumerate(lines) if line), 0)
    if lines[first:first + 1] != ["---"] or not re.match(r"(?!(?:%s):)[\w-]+:(?:\s|\Z)" % "|".join(NOTES), "\n".join(lines[first + 1:first + 2])):
        return None  # a rule, a note and another rule are none
    return next(((first, at + 1) for at, line in enumerate(lines[first + 1:first + 1000], first + 1) if line == "---"), None)


class _List:
    """The list a line may belong to: the markers from the outer level in, its first and last line, and the first line of
    the list that it carries on from 1 again, where there is one."""

    def __init__(self, mark, first, again):
        self.marks, self.first, self.last, self.again = [mark], first, first, again


class _Reading:
    """One pass over the lines of a page: what stands wrong whatever other files hold, and what is to be looked up in them.

    rows      [(row id, line, what to say in place of the row's own words or None, whether it is a fault for certain)]
    restarts  [(first line of the first list, line where a second starts at 1 again, its last line)]
    links     [(line, "xref"|"ref"|"image"|"include", target, whether it has a text)]
    names     [(line, a {name} that is used)]
    roles     {line: "opener"|"closer"|"open"} of the lines that open and close a block

    whole is False for a text that is no page of its own, which has no header. was is, for a page that stood before, the
    pair (line -> its line there, the roles there): by it a block somebody left open before the run is told from the
    run's own, since the lines that open and close a block look alike."""

    def __init__(self, lines, whole=True, was=None, numbers=None, depth=0):
        front = _frontmatter(lines) if numbers is None else None
        self.lines, self.was, self.depth = lines, was, depth
        self.numbers = range(1, len(lines) + 1) if numbers is None else numbers
        if front:
            self.lines = lines = [""] * front[1] + lines[front[1]:]
        self.rows, self.restarts, self.links, self.names, self.roles = [], [], [], [], {}
        self.whole, self.language, self.styled = whole, None, None  # styled: the attributes of the last sample that is a paragraph
        if front:
            self.row("frontmatter", front[0])
        self.signs = {}
        for at, line in enumerate(lines):
            if line and line[0] in "-.=*_+/|,:!`" and DELIMITER.match(line):
                self.signs.setdefault(line, []).append(at)
        self.blocks(self.header() if whole else 0, len(lines))

    def row(self, name, at, say=None, sure=True):
        self.rows.append((name, self.numbers[at], say and OTHERWISE[say], sure))

    # --- the header

    def header(self):
        """Reads the title and the settings around it; the first line of the text."""
        lines, at, text = self.lines, 0, None
        while at < len(lines):  # what may stand above the title
            line = lines[at]
            if HEADING.match(line) and line[1:2] not in ("=", "#"):
                break
            if line and at + 1 < len(lines) and re.match(r"=+\Z", lines[at + 1]) and abs(len(line) - len(lines[at + 1])) < 2 and re.match(r"\w", line):
                self.inline([at])  # a title of two lines
                at += 1
                break
            if line.startswith("////") and DELIMITER.match(line) and self.closer(at, line, len(lines)) is not None:
                at = self.closer(at, line, len(lines)) + 1
                continue
            include = INCLUDE.match(line)
            if include:
                self.include(at, include)
                at += 1
                continue
            if SETTING.match(line):
                at = self.setting(at, True)
                continue
            if line and not _comment(line) and not CONDITION.match(line):
                if not ATTRIBUTES.match(line):
                    return at if text is None else text
                text = at if text is None else text  # a title's own, or the first block's
            at += 1
        else:
            return len(lines) if text is None else text
        if HEADING.match(lines[at]):
            self.inline([at])
        at, author = at + 1, False
        while at < len(lines) and lines[at]:
            line = lines[at]
            include = INCLUDE.match(line)
            if SETTING.match(line):
                at = self.setting(at, True)
                continue
            if include:
                self.include(at, include)
            elif line.startswith("////") and DELIMITER.match(line):
                end = self.closer(at, line, len(lines))
                at = at if end is None else end
            elif not _comment(line) and not CONDITION.match(line):
                if not author and all(AUTHOR.match(name) or PERSON.match(name) for name in re.split(r"; +", line)):
                    author = True
                elif author is True and re.match(r"v?[0-9]", line):
                    author = "with its revision"
                else:
                    self.row("header-text", at)
                    while at < len(lines) and lines[at]:
                        at += 1
                    break
            at += 1
        return at

    def setting(self, at, header):
        """Reads the `:name: value` in line at; the line after it."""
        name, value = SETTING.match(self.lines[at]).groups()
        first, parts = at, [value or ""]
        while parts[-1].endswith((" \\", " +")) and at + 1 < len(self.lines) and self.lines[at + 1]:
            at += 1
            parts[-1] = parts[-1][:-2]
            parts.append(self.lines[at].strip())
        name, value = name.lower(), " ".join(parts)
        if self.whole and not header and self.is_lost(self.lines[first]):
            self.row("header-setting", first)
        if self.whole and name == "description" and not _whole_pass(value):
            self.row("description-pass", first)
        if name == "source-language":
            self.language = value
        passed = re.match(r"pass:([a-z,-]*)\[", value)
        if passed and value.endswith("]"):
            if _lets_through(passed.group(1), value[passed.end():]):
                self.row("raw-passthrough", first)
        else:
            self.used(first, value)
        return at + 1

    @staticmethod
    def is_lost(line):
        """Whether a line is one of the settings that do their work in the header alone."""
        found = line[0] == ":" and SETTING.match(line)
        name = found.group(1).lower().strip("!") if found else ""
        return name in LOST_SETTINGS or name.startswith("page-")

    def used(self, at, value):
        self.names += [(self.numbers[at], name) for _, name in _references(_masked(value)[0])]

    def include(self, at, found):
        self.links.append((self.numbers[at], "include", found.group(1), "optional" in found.group(2)))

    # --- blocks

    def closer(self, at, sign, end):
        """The line that closes the block that line at opens, or None."""
        held = self.signs.get(sign, ())
        place = bisect.bisect_right(held, at)
        first = held[place] if place < len(held) and held[place] < end else None
        if self.was is None or first is None:
            return first
        lines = self.was[0]
        if at + 1 not in lines:
            return None if self.role(first) == "opener" else first
        # An old line, whose own partner may be gone. The run's lines up to the next old one close each other, two by two.
        count = 0
        while place < len(held) and held[place] < end and held[place] + 1 not in lines:
            place, count = place + 1, count + 1
        if place < len(held) and held[place] < end and self.role(held[place]) != "opener":
            return first
        return first if count % 2 else None

    def role(self, at):
        """What line at did in the page that stood before: opener, closer, open, or None."""
        return self.was[1].get(self.was[0].get(at + 1)) if self.was else None

    def blocks(self, at, end):
        """Reads the lines from at to end. An open block whose contents are blocks is read by the same loop."""
        lines, numbers = self.lines, self.numbers
        around = []           # (end, list, ended) of the blocks that hold the one being read
        para, kind = [], None  # the lines of the paragraph being read, and what it is: text, item, literal, sample or none
        attributes = None     # those of the block to come
        items = None          # the _List that is open
        ended = None          # (first line, marker) of a list with nothing after it but what belongs to a step
        blank = plus = False  # whether a blank line, or a `+`, stands above
        gap = cut = astray = None  # a // line below a blank one in a list; whether there is any; one between a + and its block
        fence = None          # the first line of a paragraph that a fence stands open in

        def close():
            if items and items.again is not None:
                self.restarts.append((numbers[items.again], numbers[items.first], numbers[items.last]))

        while True:
            if at >= end:
                self.paragraph(para, kind)
                close()
                if not around:
                    return
                at, (end, items, ended) = end + 1, around.pop()
                para, kind, attributes, blank, plus, gap, cut, astray = [], None, None, False, False, None, None, None
                if items:
                    items.last = at - 1
                continue
            line = lines[at]
            if not line:
                self.paragraph(para, kind)
                para, kind, blank, at = [], None, True, at + 1
                continue
            if items and not blank:
                items.last = at
            if line[0] in "ie" and "::" in line:
                found = INCLUDE.match(line)
                if found:  # what it brings is not known, so nothing below it is part of a text above it
                    if kind != "sample":
                        self.include(at, found)
                        self.paragraph(para, kind)
                        para, kind, attributes, blank, plus = [], None, None, False, False
                    at += 1
                    continue
                if CONDITION.match(line):
                    at += 1
                    continue
            sign = line if line[0] in "-.=*_+/|,:!`" and DELIMITER.match(line) else None
            if para:
                if items and line == "+":
                    self.paragraph(para, kind)
                    para, kind, attributes, blank, plus, astray, at = [], None, None, False, True, None, at + 1
                    continue
                marker = MARKER.match(line)
                sibling = items and marker and _mark(marker.group(1)) in items.marks
                # a sample ends at a blank line, and inside a step at a block or the next step too
                if kind in ("sample", "none") and not (items and (sign or sibling)) or kind == "literal" and not sign and line != "+" and not ATTRIBUTES.match(line):
                    para.append(at)
                    at += 1
                    continue
                if _comment(line):
                    at += 1
                    continue
                if kind == "item" and len(para) == 1 and ATTRIBUTES.match(line) and not sign:
                    attributes, at = _attributes(line, attributes), at + 1  # taken out of the item's text, which goes on,
                    if attributes.get("style") in STARTS:  # but for a paragraph of a kind of its own, which is the step's too
                        self.paragraph(para, kind)
                        para, kind = [], None
                    continue
                if kind == "item":
                    begins = marker or CALLOUT.match(line) or TERMS.search(line.lstrip(), 1)
                else:  # below a paragraph attached to a step, a step of the same list
                    begins = sibling
                if not (sign or begins or ATTRIBUTES.match(line) or kind == "literal"):
                    if kind != "verse" and not (items and items.marks[-1] == "::") and (HEADING.match(line) or NOTE.match(line) or marker or (line.startswith("image::") and line.endswith("]"))):
                        # `200. ` or `B. ` can be where a sentence was broken over two lines
                        sure = not marker or marker.group(1)[0] in "*.-\u2022" or marker.group(1) in ("1.", "a.", "i)")
                        self.row("joined-block", at, None if sure else "wrapped", sure)
                    elif line[0] in " \t" and line.lstrip().startswith("```"):
                        if fence != para[0]:
                            self.row("joined-block", at, "fence")
                        fence = para[0] if fence != para[0] else None
                    elif self.whole and self.is_lost(line):
                        self.row("header-setting", at)
                    para.append(at)
                    at += 1
                    continue
                self.paragraph(para, kind)
                para, kind, attributes = [], None, attributes if sign else None
            # --- the first line of a block
            if line == "+" and items:
                blank, plus, astray, at = False, True, None, at + 1
                continue
            if _comment(line):
                if plus:
                    astray = at if astray is None else astray
                elif items and blank:
                    cut = True
                    gap = at if gap is None and re.search(r"\w", line) else gap
                at += 1
                continue
            if (not items and not around and at + 1 < end and not self.depth and UNDERLINE.match(lines[at + 1]) and not self.role(at + 1) and abs(len(line) - len(lines[at + 1])) < 2
                    and not line.startswith(".") and re.search(r"[^\W_]", line) and not ATTRIBUTES.match(line) and not SETTING.match(line) and not sign):
                self.inline([at])  # a title of two lines
                at, ended, attributes, blank = at + 2, None, None, False
                continue
            if sign:
                if plus and astray is not None:
                    self.row("comment-in-list", astray)
                if items and (not plus or astray is not None):
                    close()
                    ended, items = (items.first, items.marks[0]) if astray is None else None, None
                plus, astray, gap, cut, blank = False, None, None, None, False
                partner = self.closer(at, "```" if sign[0] == "`" else sign, end)
                if partner is None:
                    self.row("open-block", at)
                    self.roles[numbers[at]] = "open"
                    at, attributes = at + 1, None  # what follows is read as if the line were not there
                    continue
                self.roles[numbers[at]], self.roles[numbers[partner]] = "opener", "closer"
                style = (attributes or {}).get("style")
                if not (sign[0] in "-.`|" and (sign != "--" or style in SAMPLES) or sign[0] == "=" and style in NOTES):
                    ended = None
                if style == "pass" or (sign[0] == "+" and style not in MATHS):
                    self.row("raw-passthrough", at)
                elif style == "verse" and sign[0] in "_-":
                    self.inline(range(at + 1, partner))
                elif (sign[0] in COMPOUND or sign == "--") and style not in VERBATIM:
                    around.append((end, items, ended))
                    at, end, items, attributes = at + 1, partner, None, None
                    continue
                elif sign[1:4] == "===":
                    if sign[0] in "|!":
                        self.table(at + 1, partner, sign[0], attributes)
                elif sign[0] in "-.`" and (style not in VERBATIM or style in SAMPLES):
                    self.sample(range(at + 1, partner), attributes, sign[3:] if sign[0] == "`" else None)
                at, attributes = partner + 1, None
                if items:
                    items.last = partner
                continue
            if ATTRIBUTES.match(line) or TITLE.match(line):
                if items and blank and not plus:
                    close()
                    ended, items = (items.first, items.marks[0]), None
                attributes = _attributes(line, attributes) if line[0] == "[" else attributes or {}
                ended, at = ended if line[0] == "[" else None, at + 1
                continue
            if SETTING.match(line):
                if items and blank and not plus:
                    close()
                    items = None
                ended, at = None, self.setting(at, False)
                continue
            style = (attributes or {}).get("style")
            broken = BREAK.match(line)
            marker = None if broken else MARKER.match(line)
            if (style not in VERBATIM or items and marker and _mark(marker.group(1)) in items.marks) and (marker or CALLOUT.match(line) or TERMS.search(line.lstrip(), 1)):
                mark = _mark(marker.group(1)) if marker else "<" if line[0] == "<" else "::"
                if items and cut:
                    if gap is not None and mark != "::" and mark[0] in {known[0] for known in items.marks}:
                        self.row("comment-in-list", gap)
                    close()
                    items = None
                if items is None:
                    items = _List(mark, at, ended[0] if ended and ended[1] == mark == "." and attributes is None else None)
                elif mark in items.marks:
                    del items.marks[items.marks.index(mark) + 1:]
                else:
                    items.marks.append(mark)
                items.last = at
                para, kind, ended, attributes, blank, plus, gap, cut, astray = [at], "item", None, None, False, False, None, None, None
                at += 1
                continue
            if items and cut:  # the comment has ended the list
                close()
                ended, items = (items.first, items.marks[0]), None
            below, attached = items and blank and not plus, plus
            plus, gap, cut, astray = False, None, None, None
            if line[0] in " \t" and style not in VERBATIM:
                if items and items.marks[-1] == "::":
                    para, kind = [at], "item"  # a term's own text
                else:
                    if below and not COMMAND.match(line):
                        one = re.match(r" \S", line)
                        self.row("indented-block", at, "blank" if one else None, not one)
                    para, kind, ended = [at], "literal", None
                blank, at = False, at + 1
                continue
            # inside a block or a step it is text
            heading = HEADING.match(line) if not (around or self.depth or items and attached) or style in ("discrete", "float") else None
            macro = line.endswith("]") and re.match(r"\w[\w-]*::(?=\S|\[)", line)
            if (heading or macro or broken) and style not in VERBATIM:
                if below or (items and heading and not attached):
                    close()
                    ended, items = (items.first, items.marks[0]), None
                if not (macro and line.startswith("image::")):
                    ended = None
                if heading:
                    self.inline([at])
                elif macro and line.startswith("image::"):
                    self.image(at, line[len("image::"):line.index("[")], line[line.index("[") + 1:-1])
                attributes, blank, at = None, False, at + 1
                continue
            if below:
                close()
                ended, items = (items.first, items.marks[0]), None
            if style == "pass":
                self.row("raw-passthrough", at)
            para, kind = [at], "text"
            if style in VERBATIM:
                kind, self.styled = "sample" if style in SAMPLES else "none", attributes
            elif style == "verse":
                kind = "verse"
            attributes, blank, at = None, False, at + 1

    def paragraph(self, para, kind):
        if kind in ("text", "item", "verse"):
            at = para[0] - 1 if para else -1
            while at >= 0 and self.lines[at] and (ATTRIBUTES.match(self.lines[at]) or TITLE.match(self.lines[at])):
                at -= 1
            self.inline(para, None, any(re.search(r"\bsubs\s*=", line) for line in self.lines[at + 1:para[0]] if line[0] == "[") if para else False)
        elif kind == "sample":
            self.sample(para, self.styled, None)

    def sample(self, held, attributes, language):
        """A code sample's lines: the one thing looked for in it is a pass:c[…], which shows there."""
        attributes = attributes or {}
        language = attributes.get("language") or language or (self.language if attributes.get("style") == "source" else None) or ""
        if attributes.get("subs") or re.split(r"[,\s]", language.strip())[0].lower() in ("asciidoc", "adoc"):
            return
        for at in held:
            if "pass:c[" in self.lines[at]:
                self.row("sample-pass", at)

    # --- a table

    def table(self, at, end, bar, attributes):
        """The rows between the two lines of a table: a bar too many, and the text of its cells."""
        raw = (attributes or {}).get("raw", "")
        if re.search(r"\b(?:format|separator)\s*=", raw):
            return
        columns = re.search(r"""\bcols\s*=\s*(?:"([^"]*)"|'([^']*)'|([^,\s\]]*))""", raw)
        styles = _columns(next(part for part in columns.groups() if part is not None)) if columns else []
        cells, count, plain, rows = [], 0, columns is None and bar == "|", []  # cells: [style, [(line, text)]]
        for line in range(at, end):
            text = self.lines[line]
            if not text or _comment(text) or CONDITION.match(text) or INCLUDE.match(text):
                if cells and not text:
                    cells[-1][1].append((line, ""))
                plain = plain and not (text and INCLUDE.match(text))
                continue
            last, bars = 0, 0
            for found in re.finditer(r"[%s]" % re.escape(bar), text):
                place = found.start()
                if place and text[place - 1] == "\\":
                    continue
                before, own, spans = _cell_mark(text[last:place], not last)
                if cells:
                    cells[-1][1].append((line, before))
                plain = plain and own is None and not spans
                cells.append([own or (styles[count % len(styles)] if styles and not spans else None), []])
                count, last, bars = count + 1, place + 1, bars + 1
                if spans:
                    styles = []
            if cells:
                cells[-1][1].append((line, text[last:]))
            plain = plain and text.lstrip().startswith(bar) and "\t" not in text
            rows.append((line, bars, bars and last == len(text)))
        if plain and rows:
            self.bars(rows)
        for style, held in cells:
            held = [(line, text) for line, text in held if text.strip() or style == "a"]
            if style == "a" and held and self.depth < 3:
                inner = _Reading([text if at else text.strip() for at, (_, text) in enumerate(held)], False, None, [self.numbers[line] for line, _ in held], self.depth + 1)
                self.rows += inner.rows
                self.links += inner.links
                self.names += inner.names
            elif style not in ("l", "a") and held:
                self.inline([line for line, _ in held], [text for _, text in held], style == "m")

    def bars(self, rows):
        """A bar that closes a row, in a table whose every row is one line of plain cells."""
        (top, width, closed), rest = rows[0], rows[1:]
        if width > 1 and any(bars == 1 for _, bars, _ in rest):
            return  # a cell on a line of its own
        if closed and any(over or bars < width for _, bars, over in rest):
            self.row("row-bar", top)
        for line, bars, over in rest:
            if over and bars > width:
                self.row("row-bar", line)

    # --- the text of a paragraph, a title or a cell

    def image(self, at, target, text):
        self.links.append((self.numbers[at], "image", target, bool(text)))
        if _cut(text, True) or re.fullmatch(r"\s*\"?pass:[a-z,]*\[.*\]\"?\s*", text):  # no passthrough works here: it shows, and hides no comma
            self.row("bracket-text", at)
        self.used(at, text)

    def inline(self, held, texts=None, code=False):
        """Reads the text of some lines as one. texts stand in for the lines where a cell holds a part of each. code: a cell that is
        shown as code, where a form that would show as typed is meant to, or a paragraph with substitutions of its own."""
        texts = [self.lines[at] for at in held] if texts is None else texts
        starts, place = [], 0
        for text in texts:
            starts.append(place)
            place += len(text) + 1
        whole = "\n".join(texts)

        def line(place):
            return held[bisect.bisect_right(starts, place) - 1]

        for at, text in enumerate(texts):
            if text and text.strip(" |:-") == "" and _is_ruler(text) and (at == 0 or "|" in texts[at - 1] or text.count("---") > 1):
                self.row("markdown-table", held[at])
        if not re.search(r"[\[{<+]", whole):
            return
        text, raws = _masked(whole)
        for place in raws:
            self.row("raw-passthrough", line(place))
        for found in re.finditer("<!--", text) if not code else ():
            self.row("html-comment", line(found.start()))
        for place in _tags(text) if "<" in text and not code else ():
            self.row("html-tag", line(place))
        macros, targets = [], []
        ends = [found.start() for found in re.finditer(r"\]", text) if found.start() and text[found.start() - 1] != "\\"]
        place = 0
        while True:
            found = MACRO.search(text, place)
            if not found:
                break
            place = found.end()
            escaped, name, target, address, bracket, reference = found.groups()
            if escaped:
                continue
            if reference is not None:
                target, _, words = reference.partition(",")
                macros.append((found.start(), place))
                self.links.append((self.numbers[line(found.start())], "ref", target.strip(), bool(words.strip())))
                continue
            if address is not None and (not bracket or not (found.start() == 0 or text[found.start() - 1] in " \t\n<>()[];\"'")):
                continue
            stop = place
            if text[place:place + 1] != "]":
                at = bisect.bisect_left(ends, place + 1)
                if at == len(ends):
                    continue
                stop = ends[at]
            words = text[place:stop]
            macros.append((found.start(), stop + 1))
            targets.append((found.start(), place))
            if name == "xref":
                self.links.append((self.numbers[line(found.start())], "xref", target or "", bool(words.strip()) and not _settings(words, False)))
            elif name == "image":
                self.links.append((self.numbers[line(found.start())], "image", target or "", bool(words)))
            elif name == "link" and re.fullmatch(r"[^{\0]*\.adoc(?:#.*)?", target or "") and "://" not in target:
                self.links.append((self.numbers[line(found.start())], "link", target, bool(words)))
            if name not in ("mailto", "icon") and _cut(words, name == "image"):
                self.row("bracket-text", line(place))
            place = stop + 1
        bare = _blanked(text, macros)
        for found in MARKDOWN_LINK.finditer(bare) if not code else ():
            self.row("markdown-image" if found.group(1) else "markdown-link", line(found.start()))
        self.names += [(self.numbers[line(place)], name) for place, name in _references(_blanked(text, targets))]


TAG = re.compile(r"""<(/?)(br|img|kbd|b|i|u|s|em|strong|sub|sup|small|mark|code|pre|tt|span|div|p|a|center|font|details|summary|ul|ol|li|table|h[1-6]|del|ins|button|blockquote|iframe|video|hr)(?=[\s/>])([^<>]{0,1000})>""", re.I)


def _tags(text):
    """The place of the first tag of HTML of each line that a writer meant to work: a line break, a rule, a picture, one that a later
    one closes, and one of a block alone on its line. Any other, such as a lone <b>, can be the name of something."""
    found, ends, places, line, over, last = list(TAG.finditer(text)), {}, [], 0, -1, -1
    for tag in found:
        if tag.group(1):
            ends[tag.group(2).lower()] = tag.start()
    for tag in found:
        name, place = tag.group(2).lower(), tag.start()
        alone = False
        if place > over:  # the first tag of its line, the one that can stand alone: a line is looked at once, however many it holds
            line, over = text.rfind("\n", 0, place) + 1, text.find("\n", place)
            over, end = len(text) if over < 0 else over, text.find("\n", tag.end())
            alone = not text[line:place].strip() and not text[tag.end():None if end < 0 else end].strip()
        if line <= last:
            continue
        if (name in ("br", "hr") or (name == "img" and re.search(r"\bsrc\s*=", tag.group(3))) or (not tag.group(1) and ends.get(name, -1) > place)
                or (alone and (tag.group(1) or name in ("details", "div", "center")))):
            places.append(place)
            last = line
    return places


MACRO = re.compile(r"(\\?)(?:(xref|link|image|icon|mailto):(?!:)([^\s\[\]][^\[\]\n]{0,400})?\[|((?:https?|file|ftp|irc)://[^\s\[\]<>]+)(\[)?|<<([\w#\"][^<>\n]{0,400})>>)")
MARKDOWN_LINK = re.compile(r"""(?<![^\W_])(?<![:\]\\\x00])(!?)\[[^\[\]\n]{0,400}\]\([^()\s\x00]{1,400}(?:\([^()\s\x00]{0,100}\)[^()\s\x00]{0,100})?(?:[ ]{1,4}(?:"[^"\n]{0,200}"|'[^'\n]{0,200}'))?\)""")
NAMED = re.compile(r"(\\?)\{(?:(?:set|counter2?):([^:}\n]{1,200})(?::[^}\n]{0,200})?|([A-Za-z0-9_][A-Za-z0-9_-]{0,200}))(\\?)\}")
OPENS = re.compile(r"(\\?)pass:([a-z]+(?:,[a-z-]+)*)?\[|(\\?)(\+\+\+|\+\+|\$\$)")
SETTINGS = ("window", "role", "opts", "options", "id", "title", "rel", "xrefstyle")
IMAGE_SETTINGS = SETTINGS + ("alt", "width", "height", "link", "xref", "align", "float", "caption", "scaledwidth", "pdfwidth", "loading", "format", "fallback", "target")
ONE_SETTING = {image: re.compile(r"""\s*(?:(?:%s)\s*=\s*(?:"(?:[^"\\]|\\.)*"\s*|'(?:[^'\\]|\\.)*'\s*|[^,"']*)%s)(?=,|\Z)""" % ("|".join(names), r"""|"?[0-9]+%?"?\s*|\s*""" if image else ""))
               for image, names in ((False, SETTINGS), (True, IMAGE_SETTINGS))}
# After the first comma, whatever its name, where no blank stands before it; and, for an image, a number with its unit
ANY_SETTING = {image: re.compile(r"""[A-Za-z_][\w-]*=(?:"(?:[^"\\]|\\.)*"\s*|'(?:[^'\\]|\\.)*'\s*|[^,"']*)(?=,|\Z)""" + more)
               for image, more in ((False, ""), (True, r"|\s*[0-9]+(?:\.[0-9]+)?(?:%|[a-z]{2,4})?\s*(?=,|\Z)"))}


def _attributes(line, before=None):
    """What a line of attributes says of the block below it, a style and a language given above it kept."""
    raw = line[1:-1]
    found = dict(before or {}, raw=((before or {}).get("raw", "") + "," + raw)[-TEXT_CAP:])
    if raw.startswith("["):
        return found
    parts = raw.split(",", 2)
    style = re.match(r"\s*([\w-]*)", parts[0]).group(1)
    if "=" in parts[0]:
        style = ""
    language = parts[1].strip().strip("\"'") if len(parts) > 1 and "=" not in parts[1] else ""
    if style or (not parts[0].strip() and language):
        found.update(style=style or "source", language=language)
    if re.search(r"\bsubs\s*=", raw):
        found["subs"] = True
    return found


def _escapes(names):
    """Whether a pass macro with these substitutions writes `<` so that it shows."""
    return bool({"c", "v", "n", "specialcharacters", "specialchars", "verbatim", "normal"} & set((names or "").split(",")))


def _lets_through(names, text):
    """Whether HTML can get to the page out of what a passthrough holds: a `<`, or a name whose value may hold one."""
    return not _escapes(names) and ("<" in text or "{" in text and bool({"a", "attributes"} & set((names or "").split(","))))


def _whole_pass(value):
    """Whether no pass:c[…] stands in a part of value alone."""
    if "pass:c[" not in value:
        return True
    if not value.startswith("pass:c[") or not value.endswith("]"):
        return False
    depth, place = 0, value.find("pass:c[", 1)
    if place < 0:
        return True
    for sign in value[len("pass:c"):place]:
        depth += (sign == "[") - (sign == "]")
        if not depth:
            return False  # the first one ends before the next begins
    return True


def _is_ruler(text):
    """Whether a line is the one under the header of a Markdown table."""
    parts = [part.strip() for part in text.strip().strip("|").split("|")]
    return "|" in text and all(re.fullmatch(r":?-+:?", part) for part in parts) and any("--" in part or len(parts) > 1 for part in parts)


def _columns(spec):
    """The style of each column a cols value names, None where it names none, or [] where one is not understood."""
    styles = []
    for part in re.split(r"[,;]", spec):
        found = re.fullmatch(r"\s*(?:([0-9]{1,3})\*)?[<^>.0-9%~]*([a-z])?\s*", part)
        if not found:
            return []
        styles += [found.group(2)] * int(found.group(1) or 1)
        if len(styles) > 1000:
            return []
    return styles


def _cell_mark(before, first):
    """(the text before a bar without the mark of the cell it opens, that cell's own style, whether it spans or repeats)"""
    tail = before[-12:]
    found = re.search(r"(?:\A|[ \t])((?:[0-9.]+[*+])?[<^>.]*([a-z])?)\Z", tail)
    if not found or not found.group(1) or (len(tail) < len(before) and found.start() == 0) or not re.search(r"[*+<^>]|\A[a-z]\Z", found.group(1)):
        return before, None, False
    if found.start() == 0 and not first and tail[:1] not in (" ", "\t"):
        return before, None, False
    return before[:len(before) - len(found.group(1))], found.group(2), bool(re.search(r"[*+]", found.group(1)))


def _blanked(text, spans):
    """text with a NUL for each sign of the spans, which are in order and apart."""
    parts, last = [], 0
    for start, end in spans:
        parts += [text[last:start], "\0" * (end - start)]
        last = end
    return "".join(parts) + text[last:] if spans else text


def _masked(text):
    """(text with a NUL for each sign that a passthrough or a code word shows as it stands, [the place of each passthrough
    that lets HTML through])."""
    text = text.replace("\0", "\ufffd")
    spans, raws, place, none = [], [], 0, set()
    ends = [found.start() for found in re.finditer(r"\]", text) if found.start() and text[found.start() - 1] != "\\"] if "pass:" in text else []
    while True:
        found = OPENS.search(text, place)
        if not found:
            break
        place = found.end()
        if found.group(1) or found.group(3):
            continue
        sign = found.group(4)
        if sign is None:
            if text[place:place + 1] == "]":
                stop = place + 1
            else:
                at = bisect.bisect_left(ends, place + 1)
                if at == len(ends):
                    continue
                stop = ends[at] + 1
            if _lets_through(found.group(2), text[place:stop]):
                raws.append(found.start())
        else:
            stop = -1
            for tried in (sign, "++") if sign == "+++" else (sign,):
                if tried not in none:
                    stop = text.find(tried, found.start() + len(tried))
                    if stop >= 0:
                        sign, stop = tried, stop + len(tried)
                        break
                    none.add(tried)
            if stop < 0:
                continue
            if sign == "+++" and _lets_through(None, text[found.end():stop]):
                raws.append(found.start())
        spans.append((found.start(), stop))
        place = stop
    text = _blanked(text, spans)
    if "+" in text:
        text = _blanked(text, _between(text, "+", r"[\w;:\\]", r"\w"))
    if "`" in text:
        spans, place = [], text.find("``")
        while place >= 0:
            stop = text.find("``", place + 3)
            if stop < 0:
                break
            spans.append((place, stop + 2))
            place = text.find("``", stop + 2)
        text = _blanked(text, spans)
        text = _blanked(text, _between(text, "`", r"[\w&;:\"'`}\\]", r"[\w\"'`]"))
    return text, raws


def _between(text, sign, before, after):
    """The spans from one sign to the next that closes it, each touching what stands inside, with none of before or after
    outside."""
    places = [found.start() for found in re.finditer(re.escape(sign), text)]
    closing = [place for place in places if place and not text[place - 1].isspace() and not re.match(after, text[place + 1:place + 2])]
    spans, last = [], 0
    for place in places:
        if place < last or text[place + 1:place + 2].isspace() or (place and re.match(before, text[place - 1])):
            continue
        at = bisect.bisect_left(closing, place + 2)
        if at == len(closing):
            break
        last = closing[at] + 1
        spans.append((place, last))
    return spans


def _references(text):
    """[(place, name)] of each {name} that is not escaped; one that sets its name is none."""
    return [(found.start(), found.group(3).lower()) for found in NAMED.finditer(text) if found.group(3) and not found.group(1) and not found.group(4)] if "{" in text else []


def _settings(text, image, any_name=False):
    """Whether text is nothing but settings, `<name>=<value>` pairs of the names a link or an image takes. any_name: of
    others too, as they stand after a text's first comma."""
    place, pattern = 0, ONE_SETTING[image]
    while True:
        found = pattern.match(text, place) or (ANY_SETTING[image].match(text, place) if any_name else None)
        if not found:
            return False
        place = found.end()
        if place == len(text):
            return True
        place += 1


def _cut(text, image):
    """Whether AsciiDoc cuts what stands in the brackets of a link or an image, by what a build showed: p2-* in answers.json.
    A sign that a passthrough holds is a NUL here."""
    text = text.strip()
    if not text or (not image and "=" not in text):
        return False
    if text[0] in "\"'":
        quoted = re.match(r"\"(?:[^\"\\]|\\.)*\"" if text[0] == '"' else r"'(?:[^'\\]|\\.)*'", text, re.S)
        if quoted:
            rest = text[quoted.end():].strip()
            return bool(rest) and not (rest[0] == "," and _settings(rest[1:], image, True))
    if _settings(text, image):
        return False
    if re.match(r"\w[\w.-]*\s*=" if image else r"\w(?:[\w.]|-(?!-))*\s*=", text):  # in a link `--` is a dash by then
        return True
    _, comma, rest = text.partition(",")
    return bool(comma) and not _settings(rest, image, True)


# --- what other files hold --------------------------------------------------------------------------------------------

FOLDERS = {"page": ("pages",), "partial": ("partials", "pages/_partials"), "image": ("images", "assets/images"), "attachment": ("attachments", "assets/attachments"),
           "example": ("examples",)}
RESOURCE = re.compile(r"(?:([^@:$]+)@)?(?:(?:([^@:$]+):)?([^@:$]+)?:)?(?:([^@:$]+)\$)?([^:$][^@:$]*)")
FILES_CAP = 20000            # pages read at most for the older names they give
HEAD_CAP = 64 * 1024         # bytes of each
# What Asciidoctor and Antora set on every page.
BUILT_IN = frozenset("""amp apos asterisk backslash backtick blank brvbar caret cpp deg empty endsb gt ldquo lsquo lt nbsp plus pp quot rdquo rsquo sp startsb
tilde two-colons two-semicolons vbar wj zwsp appendix-caption appendix-refsig asciidoctor asciidoctor-version attribute-missing attribute-undefined
attachmentsdir author authorcount authorinitials authors backend basebackend caution-caption chapter-refsig docdate docdatetime docdir docfile docfilesuffix
docname doctime doctitle doctype docyear email embedded env env-site example-caption examplesdir experimental figure-caption filetype firstname htmlsyntax icons
iconsdir idprefix idseparator imagesdir important-caption last-update-label lastname localdate localdatetime localtime localyear middlename note-caption
notitle outfilesuffix page-edit-url page-module page-partial page-relative page-relative-src-path page-version part-refsig partialsdir prewrap relfileprefix
relfilesuffix revdate revnumber revremark safe-mode-level safe-mode-name safe-mode-safe sectanchors sectids section-refsig showtitle site-gen
site-gen-antora site-title site-url source-highlighter stylesdir table-caption tip-caption title toc-placement toc-title untitled-label user-home
version-label warning-caption""".split())


def _facts(lines):
    """What a file says for a link to it and for a page that takes it in: {"ids", "names" it sets, "titles", "free", those of
    them that no id is written on, so that the site makes one of them, "includes":
    [(target, optional)], "vague": whether an id in it is not known}. Read liberally: an id in a code sample counts."""
    ids, names, titles, free, includes, vague = set(), set(), set(), set(), [], False
    own = False  # whether the attributes above the next block give it an id
    for line in lines:
        if not line or _comment(line):
            continue
        if line[0] == "i":
            found = INCLUDE.match(line)
            if found:
                includes.append((found.group(1), "optional" in found.group(2)))
                continue
        if line[0] == ":":
            found = SETTING.match(line)
            if found and "!" not in found.group(1):
                names.add(found.group(1).lower())
        if line[0] in "=#":
            found = HEADING.match(line)
            if found:
                title = re.sub(r"\s*\[\[[^\]]*\]\]\s*", "", found.group(2)).strip()
                titles.add(title)
                if not own and not re.search(r"\s\[\[[^\[\]]+\]\]\Z", line):
                    free.add(title)
        if ATTRIBUTES.match(line):
            own = own or bool(IDS.search(line))
        elif not TITLE.match(line):
            own = False
        if "[" in line:
            for found in IDS.finditer(line):
                name = next(part for part in found.groups() if part is not None)
                vague = vague or "{" in name
                ids.add(name)
        if "{" in line:
            names.update(found.group(2).lower() for found in NAMED.finditer(line) if found.group(2))
    return {"ids": ids, "names": names, "titles": titles, "free": free, "includes": includes, "vague": vague}


IDS = re.compile(r"""\[{2,3}([^\[\],]{1,200})(?:,[^\[\]]{0,200})?\]\]|anchor:([^\s\[\]]{1,200})\[|\[[^\[\]"'#]{0,200}#([^\[\],.%"'\s]{1,200})|[\[,]\s*id\s*=\s*["']?([^"',\]\s]{1,200})""")


def _letters(title):
    """The letters and digits of a title, by which an id made of it is known whatever the site puts between the words."""
    title = re.sub(r"[^\s:\[]{1,100}:[^\s\[]{0,200}\[([^\[\]]{0,200})\]", r"\1", title[:1000])
    return "".join(sign for sign in title.lower() if sign.isalnum())


class _Sight:
    """What the files of a Tree hold for the targets a file of a component names."""

    def __init__(self, tree, path):
        place = tree.place(path)
        self.tree, self.path, self.component = tree, tree.spelled(path), place["component"]
        self.kind, self.module, self.name = place["kind"], place["module"] or "ROOT", place["name"]
        self._found, self._all = {}, None

    def all(self):
        """The facts of the file and of all it takes in, vague where one of those is not here."""
        if self._all is None:
            found, todo, seen = {"ids": set(), "names": set(), "titles": set(), "free": set(), "vague": False}, [self.path], {self.path}
            while todo:
                at = todo.pop()
                facts, sight = self.tree.facts(at), self.tree.sight(at)
                if facts is None:
                    found["vague"] = True
                    continue
                for key in ("ids", "names", "titles", "free"):
                    found[key].update(facts[key])
                found["vague"] = found["vague"] or facts["vague"]
                for target, optional in facts["includes"]:
                    taken = None if "{" in target else sight.include(target)
                    if taken is None:
                        found["vague"] = found["vague"] or not optional
                    elif taken not in seen:
                        seen.add(taken)
                        todo.append(taken)
            found["letters"], found["files"] = {_letters(title) for title in found["free"]}, seen
            self._all = found
        return self._all

    def include(self, target):
        """The file an include line names, or None: a resource, or a path from the file's own folder, as Antora has it."""
        if re.search(r"[$:@]", target):
            return self.resource(target, "page")
        root = self.component["root"]
        inner = posixpath.normpath(posixpath.join(posixpath.dirname(self.path if root == "." else self.path[len(root) + 1:]), target))
        if target.startswith("/") or inner.startswith("../") or inner in ("..", "."):
            return None
        found = _clean(_join(root, inner))
        found = found and self.tree.spelled(found)
        return found if found and self.tree.at(found) == "file" and self.tree.root_of(found) == root else None

    def rings(self, lines):
        """[(line, the files of the ring)] for each include line of this file by which a text takes itself in again, so that a
        build fails, or never ends where one of the ring does so twice."""
        names, left, told, used, anew = self.tree.values(self.component), [RING_CAP], {}, set(), set()
        top, under = next((at for at, line in enumerate(lines) if at and not line and lines[at - 1]), len(lines)), 0
        for at, line in enumerate(lines):
            found = SETTING.match(line)
            if found:  # one name is known where the antora.yml or the page's header sets it, that once, and nothing sets it below
                name = found.group(1).strip("!").lower()
                names[name] = None if name in names or under or at > top else found.group(2)
            elif at < top and CONDITION.match(line):
                under = max(0, under - 1) if line.startswith("endif") else under + line.endswith("[]") + line.startswith("ifeval")

        def filled(target):
            def value(found):
                name = (found.group(3) or "").lower()
                used.add(name)
                return not found.group(1) + found.group(4) and names.get(name) or "{"
            value = NAMED.sub(value, target)
            return None if "{" in value else re.sub(r"\$/+", "$", value)

        def ring(node, above):
            """The files from the first of a ring to that one again, where node leads into one."""
            if node in above:
                return [path for path, _ in above[above.index(node):] + [node]]
            if node not in told:
                told[node] = None
                if len(above) < 64 and node[0].endswith(WITH_INCLUDES):
                    try:
                        text = lines if node[0] == self.path else _page_lines(self.tree.read(node[0], PAGE_CAP))
                    except Unread:
                        return None
                    left[0] -= len(text)
                    if node[0] != self.path:
                        anew.update((found.group(1).strip("!").lower() for found in map(SETTING.match, text) if found))
                    for _, target, words in _at_work(text, node[1]) if left[0] > 0 else ():
                        told[node] = told[node] or follow(self.tree.sight(node[0]), target, words, above + [node])
            return told[node]

        def follow(sight, target, words, above):
            target = filled(target)
            at = target and sight.include(target)
            return ring((at, words), above) if at else None

        while True:  # again without each name that a text on the way sets anew, or that a playbook may set
            found = [(line, follow(self, target, words, [(self.path, "")])) for line, target, words in _at_work(lines, "")]
            found = [one for one in found if one[1]]
            unsure = {name for name in used if names.get(name) and name not in ("partialsdir", "examplesdir") and (name in anew or found and (len(used) > 20 or _is_set(self.tree, name, ":(exclude,glob)**/antora.yml")))}
            if not found or not unsure:
                return found
            names.update(dict.fromkeys(unsure))
            told.clear()

    def parts(self, target, family):
        """(component's name or None, version or None, module, family, path) of a target as Antora writes one,
        version@component:module:family$path, or None where it is none."""
        found = RESOURCE.fullmatch(urllib.parse.unquote(target) if "%" in target else target)
        if not found:
            return None
        version, name, module, own, relative = found.groups()
        module, family = module or ("ROOT" if name else self.module), own or family
        segments, held = relative.split("/"), []
        if segments[0] == "." and self.name:
            segments[:1] = self.name.split("/")[:-1]
        for segment in segments:
            if segment == "..":
                del held[-1:]
            elif segment not in ("", "."):
                held.append(segment)
        if family not in FOLDERS or not held or "\0" in target or "/" in module or module.startswith(".") or (family == "page" and any(one[0] in "_." for one in held)):
            return None
        return name, version, module, family, "/".join(held)

    def components(self, name, version):
        """The components here that may hold a target: the file's own first, with the other parts of it."""
        own, known = self.component, self.tree.named().get(name or self.component["name"], [])
        if version is not None:
            wanted = {"from": "antora.yml", "value": None if version == "_" else version}
            return [one for one in known if one["version"] == wanted]
        if name:
            return known if name != self.component["name"] or own in known else [own] + known
        return [own] + [one for one in known if one is not own and one["version"] == own["version"] and own["version"]["from"] == "antora.yml"]

    def resource(self, target, family):
        """The path of the file a target names, or None where none is here."""
        if (target, family) not in self._found:
            self._found[target, family] = self._resource(target, family)
        return self._found[target, family]

    def _resource(self, target, family):
        parts = self.parts(target, family)
        if parts is None:
            return None
        name, version, module, family, relative = parts
        held = self.components(name, version)
        for component in held:
            for folder in FOLDERS[family]:
                if component["layout"] == "modules":
                    at = _clean(_join(component["root"], "modules", module, folder, relative))
                else:
                    at = _clean(_join(component["root"], folder, relative)) if module == "ROOT" and "/" not in folder else None
                if at and self.tree.at(at) == "file" and (family != "page" or at.endswith(".adoc")):
                    return self.tree.spelled(at)
        if family == "page":
            for component in held:
                at = self.tree.aliases().get((component["root"], module, relative))
                if at:
                    return at
        return None

    def elsewhere(self, target, family):
        """The module of this component that holds what a target that names no module misses in the file's own, or None."""
        if re.search(r"[:@]", target):
            return None
        for module in self.component["modules"]:
            if module["name"] != self.module and NAME.fullmatch(module["name"]) and self.resource("%s:%s" % (module["name"], target), family):
                return module["name"]
        return None

    def rows(self, links):
        """The rows of the targets on the page, each as a _Reading has them."""
        found = [(line, self.link(kind, target, words)) for line, kind, target, words in links]
        return [(told[0], line, told[1] if len(told) > 1 else None, len(told) < 3) for line, told in found if told]

    def link(self, kind, target, words):
        """The row a target gives, with what is said in place of its own words, and a third item where it may be right; or
        None. words: whether a link has a text, or an include is an optional one."""
        if "\0" in target:
            return None
        if kind == "link":
            return ("page-link",)
        if kind == "include":
            if "{" in target:
                return ("target-placeholder",)
            return None if words or self.include(target) else self.unseen(target, "page")
        if kind == "image":
            if "://" in target or target.startswith("data:"):
                return None
            if "{" in target:
                return ("target-placeholder",)
            return None if self.resource(target, "image") else self.unseen(target, "image")
        page, sharp, section = target.partition("#")
        if not sharp and not (page.endswith(".adoc") or kind == "xref" and ("." in posixpath.basename(page) or "$" in page)):
            page, section = "", page  # the id of a section of this page
        elif sharp and page and "." not in posixpath.basename(page) and "$" not in page:
            page += ".adoc"  # as Asciidoctor adds it, where a `#` follows
        if "{" in target:
            return ("target-placeholder",)
        at = self.path
        if page:
            at = self.resource(page, "page")
            if at is None:
                named = re.fullmatch(r"([^@:$]+):[^@:$]+", page)
                if named and named.group(1) in self.tree.named() and not any(
                        module["name"] == named.group(1) for one in self.components(None, None) for module in one["modules"]):
                    return ("component-target",)
                return self.unseen(page, "page")
        if not section or not at.endswith(".adoc"):
            return None
        if at != self.path and not words:
            return ("section-text",)
        held = self.tree.sight(at).all()
        if section in held["ids"] or (not page and section in held["titles"]):
            return None
        letters = _letters(section)
        if letters and (letters in held["letters"] or letters.rstrip("0123456789") in held["letters"]):
            return "section-id", OTHERWISE["title"], "may be right"
        if not page and not sharp and self.resource(section + ".adoc", "page"):
            return "section-id", OTHERWISE["ending"]
        if any("{" in title for title in held["free"]):  # so what id it gives is not known
            return "section-id", OTHERWISE["title"], "may be right"
        return ("section-unseen",) if held["vague"] or (at == self.path and self.kind != "page") else ("section-id",)

    def unseen(self, target, family):
        module = self.elsewhere(target, family)
        if module is None:
            return ("target-unseen",)
        return "target-unseen", "No file of this module answers this target, but the module `%s` holds one: write `%s:` before it." % (module, module)


PART = re.compile(r"""(?:\A|,)[ \t]*(lines|tags?)[ \t]*=[ \t]*(?:"([^"]*)"|'([^']*)'|([^,]*))""")
MARK = re.compile(r"\b(?:tag|(end))::(\S+?)\[\](?= |\Z)")
WITH_INCLUDES = (".adoc", ".asciidoc", ".ad", ".asc", ".txt")  # in a file of any other name Asciidoctor leaves an include line as it stands


def _at_work(lines, words):
    """[(line, target, words)] of the include lines that are followed where a file of these lines is taken in by an include
    line whose brackets hold words. One under a condition, or whose part of the file this cannot tell, is left out."""
    asked = {found.group(1): (found.group(2) or found.group(3) or found.group(4) or "").strip() for found in PART.finditer(words)}
    taken, tags, open_tags = None, asked.get("tag", asked.get("tags")), []
    if asked.get("lines"):
        taken = []
        for one in re.split("[,;]", asked["lines"]):
            found = re.fullmatch(r"(\d{1,9})(?:(\.\.)(\d{1,9}|-1)?)?", one)
            if not found:
                return []
            first, last = int(found.group(1)), found.group(3)
            taken.append((first, first if not found.group(2) else len(lines) if last in (None, "-1") else int(last)))
    elif tags:
        tags = re.split("[,;]", tags)
        if any(not one or re.search(r"[!*{\s]", one) for one in tags):
            return []
    found, under, hidden, noted = [], 0, None, False  # hidden: the line that ends a comment, "" for a blank one; noted: below a [comment]
    for at, line in enumerate(lines, 1):
        if taken is not None:
            if not any(first <= at <= last for first, last in taken):
                continue
        elif tags:
            mark = MARK.search(line) if "[]" in line else None
            if mark and mark.group(2) in tags:
                if not mark.group(1):
                    open_tags.append(mark.group(2))
                elif mark.group(2) in open_tags:
                    open_tags.remove(mark.group(2))
            if mark or not open_tags:
                continue
        if hidden is not None:
            hidden = None if line == hidden else hidden
            continue
        if line.startswith("////") and not line.strip("/"):
            hidden = line
            continue
        if noted and line and not ATTRIBUTES.match(line) and not TITLE.match(line):  # it hides a -- block, and a paragraph but for its first line
            noted, hidden = False, "--" if line == "--" else None if DELIMITER.match(line) else ""
        noted = noted or bool(re.match(r"\[comment[\],#.%]", line))
        if line.startswith(("ifdef::", "ifndef::", "ifeval::")):
            under += line.endswith("[]") or line.startswith("ifeval")
        elif line.startswith("endif::"):
            under = max(0, under - 1)
        elif line.startswith("include::") and not under:
            target = INCLUDE.match(line)
            if target:
                found.append((at, target.group(1), target.group(2)))
    return found


def _read_page(lines, whole, old):
    """(the _Reading of a page, {line: its line in old}, whether a row stood in old, asked by its id and its line there).
    old is None for a new page."""
    now = _Reading(lines, whole)
    if old is None:
        return now, {}, None
    before, shared = _Reading(old, whole), _shared(old, lines)
    # Where the lines that open and close blocks no longer go two by two as they did, the old page says which one is alone.
    odd = any(len(now.signs.get(sign, ())) % 2 != len(before.signs.get(sign, ())) % 2 for sign in set(now.signs) | set(before.signs))
    alone = [row for row in now.rows + before.rows if row[0] == "open-block"]
    if odd or alone:
        told = _Reading(lines, whole, (shared, before.roles))
        if any(row[0] == "open-block" for row in told.rows):
            if any(row[0] == "open-block" for row in now.rows):
                now = told
            else:  # the page by itself has none, so this is no more than a question
                now.rows += [(row[0], row[1], OTHERWISE["pairs"], False) for row in told.rows if row[0] == "open-block"]
    rows = {row[:2] for row in before.rows}
    # Where a block stood open in old, which lines were a sample's hung on what came next, so that a new block below it can
    # bring any old line to light: none is the run's to mend.
    loose = any(name == "open-block" for name, _ in rows) or any(len(places) % 2 for places in before.signs.values())
    return now, shared, lambda name, line: loose or (name, line) in rows


def check(tree, known, paths):
    """What the verb check prints: for each page the rows that fail, on lines the run wrote, and those only reported."""
    pages = []
    for given in paths:
        path = _clean(given)
        place = tree.form(given)
        if not path or place["format"] != "asciidoc":
            raise NotRun("a path is no .adoc file of the repository")
        try:
            lines = _page_lines(tree.read(path, PAGE_CAP))
        except Unread:
            raise NotRun("a page could not be read") from None
        held, whole = _file_of(tree, known, path), place["kind"] not in ("partial", "nav")
        is_kept = held is not None
        old = kept(known, held) if is_kept else None
        reading, shared, stood_there = _read_page(lines, whole, None if old is None else _page_lines(old))
        found = list(reading.rows)
        if found and found[0][0] == "frontmatter" and (not place["component"] or found[0][1] == 1 and ("skip-front-matter" in tree.attributes(place["component"]) or _is_set(tree, "skip-front-matter"))):  # which looks at the first line alone
            del found[0]
        names = BUILT_IN
        if place["component"]:
            sight = tree.sight(path)
            found += sight.rows(reading.links)
            found += [("include-ring", line, "%s The ring: %s." % (FAILING["include-ring"], " -> ".join("`%s`" % one for one in (ring if len(ring) < 9 else ring[:7] + ["…", ring[-1]]))), True)
                      for line, ring in sight.rings(lines)]
            names = names | sight.all()["names"] | tree.attributes(place["component"])
        else:
            names = names | _facts(lines)["names"]
        found += [("placeholder-unknown", line, None, False) for line, name in reading.names
                  if name not in names and not name.startswith(("page-component-", "page-origin-"))]
        for first, line, last in reading.restarts:
            if is_kept and (old is None or any(at not in shared for at in range(first, last + 1))):
                found.append(("list-restart", line, None, False))
        page = {"path": path, "kept": is_kept, "failed": [], "reported": []}
        for name, line, fix, sure in sorted(found, key=lambda one: one[1]):
            stood = not is_kept or (old is not None and line in shared and (name in BY_LINE or stood_there(name, shared[line])))
            page["reported" if stood or not sure or name in REPORTED else "failed"].append(
                {"row": name, "line": line, "text": lines[line - 1][:200], "fix": fix or FAILING.get(name) or REPORTED[name], "old": stood})
        more = {key: max(0, len(page[key]) - ROWS_CAP) for key in ("failed", "reported")}
        if any(more.values()):
            page["more"] = more
            for key in more:
                del page[key][ROWS_CAP:]
        pages.append(page)
    return {"pages": pages}


# --- whether the tool of a recorded command is here -------------------------------------------------------------------

TOOL = re.compile(r"(?:@[A-Za-z0-9][A-Za-z0-9._-]*/)?[A-Za-z0-9][A-Za-z0-9._-]{0,100}")
IMAGE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/:@-]{0,300}")  # it goes into a command of the caller's
JSON_CAP = 1024 * 1024  # bytes of a package.json
COMMAND_CAP = 10000     # characters of a command
INSTALLERS = ("install", "i", "ci", "add")
# The options of `docker run` that take their value as the next word; one named in neither is not guessed at.
WITH_VALUE = set("""-v --volume -w --workdir -u --user -e --env --env-file --name --entrypoint -p --publish --network --net --mount --platform -h --hostname --pull
-l --label --add-host --cpus -m --memory --user-ns --security-opt --tmpfs --ulimit --shm-size --dns --gpus --restart --cap-add --cap-drop --device --ip --volumes-from""".split())
WITHOUT = set("--rm -i -t -d --interactive --tty --detach --init --privileged --read-only -P --publish-all -q --quiet --no-healthcheck".split())


class _CannotTell(Exception):
    """str() holds the texts of the scripts it went through."""


class _Command:
    """What a recorded command would run: it is read, and never run. folder is where it runs, by its path from the top."""

    def __init__(self, tree):
        self.tree, self.left = tree, 200  # calls looked at, at most: a script can name scripts
        self.texts, self.alone = [], True  # each text read, and whether each holds one call and what it changes the folder by

    def tool(self, text, folder="", depth=0, script=False):
        """(tool, here, why, image) of a command. _CannotTell where it cannot be read, or its tool not be told."""
        if "\n" in text or depth > 4:
            raise _CannotTell
        text = re.sub(r"\$\(id -[ugn]{1,2}\)|\$\(pwd\)", "x", text)  # as Antora's own documentation has a container called
        try:
            reader = shlex.shlex(text, posix=True, punctuation_chars=True)
            reader.whitespace_split, reader.commenters = True, ""
            words = list(reader)
        except ValueError:
            raise _CannotTell from None
        calls, first, installs = [[]], None, False
        for word in words:
            if word and not word.strip("();<>|&"):
                if word not in ("&&", "||", ";", "|"):
                    raise _CannotTell
                calls.append([])
            else:
                calls[-1].append(word)
        self.texts.append(text)
        self.alone = self.alone and len([call for call in calls if call and not (call[0] == "cd" and len(call) == 2)]) == 1 and not any(word in ("||", ";", "|") for word in words)
        for call in calls:
            while call and (re.match(r"[A-Za-z_][A-Za-z0-9_]*=", call[0]) or call[0] == "env"):
                call = call[1:]
                while call[:1] == ["-u"]:
                    call = call[2:]
            if not call:
                continue
            if call[0] == "cd" and len(call) == 2:
                there = _clean(_join(folder, call[1]))
                if there is None or call[1].startswith("/") or "$" in call[1] or call[1][:1] in "~-" or self.tree.at(there) != "folder":
                    raise _CannotTell
                folder = there
                continue
            found = self.call(call, folder, depth, script)
            if found[0] == "antora":
                if installs:
                    raise _CannotTell  # what stands here now is not what will
                return found
            first = first or found
            installs = installs or (call[0] in ("npm", "pnpm", "yarn", "bun") and (len(call) == 1 or call[1] in INSTALLERS))
        return first or (None, None, None, None)

    def call(self, words, folder, depth, script):
        name, rest = posixpath.basename(words[0]), words[1:]
        verb, self.left = rest[0] if rest else None, self.left - 1
        if self.left < 0:
            raise _CannotTell
        if name in ("docker", "podman", "nerdctl"):
            return self.container(name, rest, folder, depth)
        if name == "npx" or name == "bunx" or (name == "npm" and verb in ("exec", "x")):
            return self.package(rest if name in ("npx", "bunx") else rest[1:], folder)
        if name in ("pnpm", "yarn") and verb == "dlx":
            found = self.package(rest[1:], folder)
            return ("antora", False, "npx-would-install", None) if found[0] == "antora" else found
        if name in ("npm", "pnpm", "yarn", "bun"):
            return self.script(name, rest, folder, depth)
        if name == "antora":
            if script and "/" not in words[0] and self.holds(folder, ".bin/antora"):
                return "antora", True, None, None  # a package's script finds the copy installed beside it
            return "antora", None, None, None
        return name if TOOL.fullmatch(name) else None, None, None, None

    def script(self, name, rest, folder, depth):
        """`npm run <name>`, and the forms of pnpm, yarn and bun without `run`: the text in package.json, or a program installed."""
        nothing = name, None, None, None
        rest = [word for word in rest if word not in ("-s", "--silent")]
        run = rest[:1] in (["run"], ["run-script"])
        wanted = rest[1:2] if run else rest[:1]
        if not run and name == "npm" and wanted not in (["start"], ["test"]):
            return nothing
        if wanted == ["exec"] and not run:
            wanted = rest[1:2]
        elif wanted and wanted[0] not in INSTALLERS:
            at = folder
            while True:
                stands = self.tree.at(_join(at, "package.json"))
                if stands != "absent" or not at:
                    break
                at = posixpath.dirname(at)
            try:
                said = json.loads(self.tree.read(_join(at, "package.json"), JSON_CAP).decode("utf-8"))
                text = said["scripts"].get(wanted[0]) if isinstance(said, dict) and isinstance(said.get("scripts"), dict) else None
            except (Unread, ValueError, RecursionError):
                text = None
            if isinstance(text, str):
                try:
                    return self.tool(text, at, depth + 1, True)
                except _CannotTell as problem:
                    raise _CannotTell(text + "\n" + str(problem)) from None
        if wanted != ["antora"] or run:
            return nothing
        if not self.holds(folder, ".bin/antora"):
            raise _CannotTell
        return "antora", True, None, None

    def package(self, words, folder):
        """What npx takes: a program that stands in a node_modules/ the folder reaches, else one it installs."""
        packages = []
        while words and words[0].startswith("-"):
            word, words = words[0], words[1:]
            if word == "--":
                break
            if word in ("-p", "--package") and words:
                packages.append(words[0])
                words = words[1:]
            elif word.startswith("--package="):
                packages.append(word.partition("=")[2])
            elif word not in ("-y", "--yes", "--no", "--no-install", "-q", "--quiet", "--offline", "--prefer-offline"):
                raise _CannotTell
        name, version = _spec(words[0]) if words else (None, None)
        if name != "antora":
            return name if name and TOOL.fullmatch(name) else None, None, None, None
        for package, wanted in [_spec(one) for one in packages] or [(name, version)]:
            if not TOOL.fullmatch(package):
                raise _CannotTell
            here = self.holds(folder, package) or (not packages and wanted is None and self.holds(folder, ".bin/antora"))
            if not here or (wanted is not None and re.fullmatch(r"[a-z]+", wanted)):  # a tag's version is the registry's to say
                return name, False, "npx-would-install", None
            if wanted is not None and not self.is_version(_join(here, "package.json"), wanted):
                return name, False, "other-version", None
        return name, True, None, None

    def holds(self, folder, name):
        """The path of name in the nearest node_modules/ that holds it, from the folder up to the top, or None. A link npm
        put there says that it is installed, and is not followed."""
        while True:
            path = _join(folder, "node_modules", name)
            if self.tree.at(path) not in ("absent", "unreadable"):
                return path
            if not folder:
                return None
            folder = posixpath.dirname(folder)

    def is_version(self, path, wanted):
        """Whether the version in the package.json at path is one that wanted, 3.2, ^3.1 or ~3.2.1, takes."""
        try:
            said = json.loads(self.tree.read(path, JSON_CAP).decode("utf-8"))
            held = re.fullmatch(r"([0-9]{1,9})\.([0-9]{1,9})\.([0-9]{1,9})(-[0-9A-Za-z.-]+)?", said["version"])
        except (Unread, ValueError, TypeError, KeyError, RecursionError):
            held = None
        form = re.fullmatch(r"([~^]?)v?([0-9]{1,9})(?:\.([0-9]{1,9}))?(?:\.([0-9]{1,9}))?(?:\.[xX*])*(-[0-9A-Za-z.-]+)?", wanted)
        if held is None or form is None:
            raise _CannotTell
        given = tuple(int(part) for part in form.group(2, 3, 4) if part is not None)
        have = tuple(int(part) for part in held.group(1, 2, 3))
        if held.group(4) or form.group(5):
            return wanted == said["version"]
        if not form.group(1):
            return have[:len(given)] == given
        kept = 1 if form.group(1) == "^" and given[0] else 2
        return have[:len(given[:kept])] == given[:kept] and have >= given

    def container(self, name, rest, folder, depth):
        if rest[:1] != ["run"]:
            if any("antora" in word for word in rest):
                raise _CannotTell  # compose and the rest name a service, not an image
            return name, None, None, None
        at = 1
        while at < len(rest) and rest[at].startswith("-"):
            word = rest[at]
            if word in WITH_VALUE:
                at += 1
            elif not (word in WITHOUT or (word.startswith("--") and "=" in word) or re.fullmatch(r"-[itdP]+|-[vwuepmlh]\S+", word)):
                raise _CannotTell
            at += 1
        image, inner = rest[at] if at < len(rest) else "", rest[at + 1:]
        own = re.split(r"[:@]", posixpath.basename(re.split(r"@", image)[0]))[0] == "antora"
        if not own and not (inner and self.call(inner, folder, depth + 1, False)[0] == "antora"):
            return name, None, None, None
        if not IMAGE.fullmatch(image):
            raise _CannotTell
        return "antora", None, "container", image


def _spec(word):
    """(a package's name, the version asked for or None)"""
    name, at, version = word[1:].partition("@")
    return word[:1] + name, version if at else None


def tool(tree, text):
    """What the verb tool prints. For a command whose tool is not Antora, here, why and image are null in every form."""
    text = text.strip("\r\n \t")
    try:
        if len(text) > COMMAND_CAP:
            raise _CannotTell
        name, here, why, image = _Command(tree).tool(text)
    except _CannotTell as problem:
        name, here, why, image = ("antora", None, "cannot-tell", None) if re.search(r"\bantora\b", text + "\n" + str(problem)) else (None, None, None, None)
    return {"tool": name, "here": here, "why": why, "image": image}


# --- whether a build read the page ------------------------------------------------------------------------------------

SITE_CAP = 20000             # .html files of a site read at most
HTML_CAP = 16 * 1024 * 1024  # bytes of one
RUN_LEAST, RUN_MOST = 5, 10  # words one after the other that are looked for in the site
WEAK_CAP = 200               # runs of an edit too short for one of its own
# The scripts that put no blank between words: Chinese, Japanese, Thai, Lao, Burmese, Khmer. A sign of theirs is half a word here.
UNSPACED = "\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff\u3040-\u30ff\u31f0-\u31ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff66-\uff9f\U00020000-\U0003ffff"
WORD = re.compile(r"(?=[^\W_])[%s]|[^\W_%s]+" % (UNSPACED, UNSPACED))
RUNS = 3                     # such runs a page is proved by at most
LOOKS_CAP = 20               # pages a partial or a navigation file is looked for in at most, and versions of a page


def _words(text):
    return WORD.findall(text)


def _enough(words, at, wanted=2 * RUN_LEAST):
    """Where the words from at on come to as much as wanted, half words; None where they do not."""
    while wanted > 0:
        if at == len(words):
            return None
        wanted -= 1 if "\u0e00" <= words[at][0] and re.match("[%s]" % UNSPACED, words[at]) else 2
        at += 1
    return at


def _grams(lines):
    """Each run of RUN_LEAST words that lines hold."""
    words, found = _words("\n".join(lines)), set()
    for at in range(len(words)):
        end = _enough(words, at)
        if end is None:
            break
        found.add(" ".join(words[at:end]))
    return found


NUMBERED = re.compile(r"\A[ \t]*(?:[0-9]{1,9}\.|[A-Za-z]\.|[ivxIVX]{1,9}\))[ \t]+")  # a step whose number is written out: the site makes its own


def _runs(lines, other, across=False):
    """Runs of plain words out of lines, each as the site shows it whatever becomes of its quotes and dashes, and none that
    other, the _grams of a text, holds: of each line the first. across: each of RUN_LEAST words, from one line into the next too."""
    found, shut, depth, words = [], False, 0, []

    def take():
        for at in range(len(words)):
            end = _enough(words, at)
            if end is None or len(found) == (WEAK_CAP if across else 10 * RUNS):
                break
            if " ".join(words[at:end]) not in other:
                run = " ".join(words[at:end if across else _enough(words, at, 2 * RUN_MOST)])
                if run not in found:
                    found.append(run)
                    if not across:
                        break
        words.clear()

    for line in lines:
        if line.startswith("////") and DELIMITER.match(line):
            shut = not shut
        if CONDITION.match(line):  # what stands on a condition may not show
            depth = max(0, depth - 1) if line.startswith("endif") else depth + line.endswith("[]") + line.startswith("ifeval")
        if (shut or depth or line.startswith(("//", "include::")) or SETTING.match(line) or ATTRIBUTES.match(line) or CONDITION.match(line)
                or re.match(r"\w+::", line) or "(((" in line):  # the last two, a picture's description and a word for the index, are no text of the page
            take()
            continue
        line = NUMBERED.sub("", line)
        for part in re.sub(r"\bimage:[^\s\[]{1,400}\[[^\]]{0,1000}\]", " : ", line).split() + ([] if across else [":"]):
            # A mark such as `*` or a quote stands between words here, and so does the tag in the site. What holds one of
            # these signs can be a target, a name or a sign the site shows as another.
            if not re.search(r"[]:/@{}<>|=+\\&$%[]|\((?:C|R|TM)\)", part):
                words += _words(part)
            else:
                take()
        if len(found) == (WEAK_CAP if across else 10 * RUNS):
            break
    take()
    return found


GAP = 25  # words of one mark, a link's address left out, that can stand between two words a reader sees side by side
WITH_ADDRESS = re.compile(r"(?<![^\s\[\]])[^\s\[\]]+\[")
ADDRESS = re.compile(r"(?:xref|link|https?|ftp|mailto):")
UNTITLED = re.compile(r"xref:([^\s\[\]]{1,400})\[[ \t]*\]|<<([^<>,\n]{1,400})>>")
# What the site puts a text in the place of, or puts one behind: a name, a file taken in, a page's title where a link has no text.
FILLED = re.compile(r"\{[^{}\s]{1,200}\}|^include::[^\n]*|(?:xref|link|https?):[^\s\[\]]{0,400}\[[ \t]*\]|<<[^<>,\n]{1,400}>>", re.M)


def _seen(lines):
    """The lines a reader can see: none that is a comment, a setting, the attributes of a block or a condition, nor what stands in a
    block of comments, nor, as may be, what stands on a condition."""
    found, shut, depth = [], None, 0
    for line in lines:
        if shut or (line.startswith("////") and DELIMITER.match(line)):
            shut = shut if shut and line != shut else None if shut else line
        elif CONDITION.match(line):
            depth = max(0, depth - 1) if line.startswith("endif") else depth + line.endswith("[]") + line.startswith("ifeval")
        elif not (depth or line.startswith("//") or SETTING.match(line) or ATTRIBUTES.match(line)):
            found.append(re.sub(r"\(\(\([^()]{0,1000}\)\)\)", " ", line))
    return found


def _places(text):
    """{word: [each place it stands at]} of a text"""
    found = {}
    for at, word in enumerate(_words(text)):
        found.setdefault(word, []).append(at)
    return found


def _can_show(places, run):
    """Whether a text whose words stand at places shows a run of words where markup between them is not shown."""
    first, *words = _words(run)
    at = places.get(first, ())
    for word in words:
        held, low, after = at, 0, []
        for place in places.get(word, ()):
            while low < len(held) and held[low] < place - GAP:
                low += 1
            if low < len(held) and held[low] < place:
                after.append(place)
        at = after
        if not at:
            return False
    return bool(at)


def _as_it_was(tree, known, path):
    """The lines of a file before the run: those keep took, or, of a file the run was not to change, those that stand there. None is
    there where the file is not; Unread for one that cannot be read, since what it says is then not known."""
    held = _file_of(tree, known, path)
    if held is not None:
        return _page_lines(kept(known, held) or b"")
    try:
        return _page_lines(tree.read(path, PAGE_CAP))
    except Unread as problem:
        if problem.why == "absent":
            return []
        raise


def _as_shown(tree, known, path, lines):
    """Two texts of lines of a file at path: as they stand, and as a reader has them, without what markup alone says, and with the
    title of the page a link leads to where the link has no text. Unread where such a page cannot be read."""
    sight, titles = tree.sight(path), {}

    def title(found):
        target = (found.group(1) or found.group(2)).partition("#")[0]
        if target not in titles:
            page, titles[target] = sight.resource(target, "page") if target and "{" not in target else None, ""
            for line in _as_it_was(tree, known, page)[:200] if page else ():
                if line.startswith(("= ", "# ", ":navtitle:")):  # the last is what a menu shows in place of the title
                    titles[target] += " " + line.lstrip("=# ").replace(":navtitle:", "")
                elif titles[target] and not line:
                    break  # the header's end
        return titles[target]

    text = UNTITLED.sub(title, "\n".join(_seen(lines)))
    return "\n".join(lines), WITH_ADDRESS.sub(lambda found: ADDRESS.split(found.group(), 1)[0] + "[", text)


def _menus(tree, known):
    """The _places of the site's menus as they were before the run, which each page of it can show. Unread where one cannot be read."""
    if tree.menus is None:
        files = sorted({nav for component in tree.components()[0].values() for nav in component["nav"] or ()})
        tree.menus = [_places(text) for path in files for text in _as_shown(tree, known, path, _as_it_was(tree, known, path))]
    return tree.menus


def _sure(tree, known, page, path, runs):
    """Those of runs, words the run wrote into the file at path, that no build of page as it was before the run can show: they
    prove it whatever branch the build has read. Such a build shows what the page and each text it took in said, and the site's
    menu. None is sure where one of them cannot be read, or where the run took something out of one that the site puts a text for
    which is not known here."""
    try:
        return _not_shown(tree, known, page, path, runs)
    except Unread:
        return []


def _not_shown(tree, known, page, path, runs):
    """What _sure says, where each file could be read."""
    if page == path and _file_of(tree, known, path) is not None and kept(known, _file_of(tree, known, path)) is None:
        return list(runs)  # there was no such page
    files, todo, held = {page, path}, [page, path], []
    while todo:
        at = todo.pop()
        old = _as_it_was(tree, known, at)
        gone = collections.Counter(FILLED.findall("\n".join(old)))
        for line in old:
            found = INCLUDE.match(line)
            taken = tree.sight(at).include(found.group(1)) if found and "{" not in line else None
            if taken:
                gone.pop(line, None)
                if taken not in files:
                    files.add(taken)
                    todo.append(taken)
        if _file_of(tree, known, at) is not None and gone:
            try:
                gone -= collections.Counter(FILLED.findall("\n".join(_page_lines(tree.read(at, PAGE_CAP)))))
            except Unread:
                pass
            if gone:
                return []
        held += map(_places, _as_shown(tree, known, at, old))
    held += _menus(tree, known)
    return [run for run in runs if not any(_can_show(places, run) for places in held)]


def _site_files(tree, given):
    """[the path in the site of each .html file it holds], or None where the folder is none of the repository's own, or
    holds too many. A folder that is not there yet holds none. Nothing is opened, and no link is followed."""
    path = _clean(tree.inside(given))
    path = path and tree.spelled(path)
    if not path or tree.at(path) not in ("folder", "absent"):
        return None
    found, folders = [], [""] if tree.at(path) == "folder" else []
    while folders:
        folder = folders.pop()
        try:
            with os.scandir(os.path.join(tree.top, path, folder)) as entries:
                for entry in entries:
                    if entry.is_dir(follow_symlinks=False):
                        folders.append(_join(folder, entry.name))
                    elif entry.name.endswith(".html") and entry.is_file(follow_symlinks=False):
                        found.append(tree.spelled(_join(path, folder, entry.name))[len(path) + 1:])
        except OSError:
            continue
        if len(found) > SITE_CAP or len(folders) > SITE_CAP:
            return None
    return found


def _branch(tree):
    """The branch the repository stands on, the commit where it is on none, or None outside git."""
    if not _in_git(tree.top):
        return None
    named = _git(tree.top, "symbolic-ref", "-q", "HEAD")
    if named is None:
        named = _git(tree.top, "rev-parse", "-q", "--verify", "HEAD")
    if named is None:
        raise NotRun("git could not say which branch the repository stands on")
    name = os.fsdecode(named).strip("\n")
    return name[len("refs/heads/"):] if name.startswith("refs/heads/") else name


def _matches(branch, patterns, star=".*"):
    """Whether Antora takes branch by these patterns, or None where one is in a form not known here. A `*` stands for star:
    for a folder and start paths, for no `/`."""
    taken = False
    for pattern in patterns:
        no, pattern = pattern.startswith("!"), pattern.lstrip("!")
        if star != ".*" and pattern in ("", "."):
            taken = not no if branch == "." else taken
            continue
        if star == ".*" and pattern in ("HEAD", "."):
            taken = not no
            continue
        parts = []
        for part in re.split(r"(\*+|\{[^{}]*\})", pattern):
            span = re.fullmatch(r"\{([0-9]{1,4})\.\.([0-9]{1,4})\}", part)
            if part.startswith("*"):  # of a folder's name the first sign is no dot then
                parts.append(star if star == ".*" or "".join(parts)[-1:] not in ("", "/") else "(?!\\.)" + star)
            elif span:
                parts.append("(?:%s)" % "|".join(str(at) for at in range(int(span.group(1)), int(span.group(2)) + 1)))
            elif part.startswith("{") and ".." not in part:
                parts.append("(?:%s)" % "|".join(re.escape(one) for one in part[1:-1].split(",")))
            elif re.search(r"[{}\[\]?()+@\\]", part):
                return None
            else:
                parts.append(re.escape(part))
        if sum(part.endswith(star) for part in parts) > 3:  # more could take long, on a name made for it
            return None
        if re.fullmatch("".join(parts), branch):
            taken = not no
    return taken


def _reason(tree, playbook, branch, component):
    """What a playbook says of a component's folder as it stands: TAKEN where a source of its takes it; remote-source,
    other-branch, worktrees-off, or not-built for a folder it does not name, where none does; None where that is not known."""
    try:
        path = _clean(tree.inside(playbook)) if playbook is not None else None
        said = playbook_answer(tree.playbook(playbook)) if path else None
    except Unread:
        said = None
    if not said or not said["sources"] or branch is None or component is None or any(name.startswith("sources[") for name in said["unread"]):
        return None
    folder, why = os.path.join(tree.top, posixpath.dirname(path)), set()
    for source in said["sources"]:
        url = source["url"]
        if url is None:
            return None
        if _is_remote(url):
            why.add("remote-source")
            continue
        if not any(map(tree.is_top, (os.path.normpath(os.path.join(folder, url)), os.path.normpath(os.path.join(tree.top, url)), os.path.normpath(os.path.expanduser(url))))):
            continue  # another folder of this machine
        named = _named(tree, component["root"], source["start_paths"] or ["."])
        if named is False:
            continue  # another folder of this repository
        taken = True if source["branches"] is None else _matches(branch, source["branches"])
        if taken is None or named is None:
            return None
        trees = source["worktrees"]
        trees = [trees] if isinstance(trees, str) else trees
        main = "/." if os.path.isdir(os.path.join(tree.top, ".git")) else "."
        if not taken:
            why.add("other-branch")
        elif trees is False or (isinstance(trees, list) and not {".", main} & {part for one in trees for part in _split(one, ",")}):
            why.add("worktrees-off")
        else:
            return TAKEN
    return next((name for name in ("other-branch", "worktrees-off", "remote-source") if name in why), "not-built")


TAKEN = "taken"


def _outputs(files, component, module, target):
    """{the path of an .html file in a site: the version's part of it, or None} of each file that a build can write a page to,
    whichever version it is of: <component>/<version>/<module>/<target>.html, or <target>/index.html, ROOT left out."""
    if component["name"] is None:
        return {}
    stem = ("" if module == "ROOT" else module + "/") + target[:-len(".adoc")]
    ends = [stem + ".html"] + ([stem + "/index.html"] if posixpath.basename(stem) != "index" else [])
    head, found = [] if component["name"] == "ROOT" else [component["name"]], {}
    for path in files:
        for end in ends:
            if path == end or path.endswith("/" + end):
                before = path[:-len(end) - 1].split("/") if len(path) > len(end) else []
                if before[:len(head)] == head and len(before) - len(head) in (0, 1):
                    found[path] = before[len(head)] if len(before) > len(head) else None
    return found


def _versions(tree, component, playbook):
    """The version's parts of an address that a page of a component can stand under, None for no such part; or None where
    that is not known here."""
    version = component["version"]
    if version["from"] != "antora.yml":
        return None
    if version["value"] in (None, "master"):
        return {None}
    found = {version["value"]}
    try:
        said = tree.playbook(playbook) if playbook is not None else None
    except Unread:
        said = None
    for key in ("latest_version_segment", "latest_prerelease_version_segment"):
        segment = _look(said, "urls", key)
        if isinstance(segment, str):
            found.add(segment or None)
    return found


def _own_files(tree, files, page, playbook):
    """Of the outputs of a page, those that are its own by its component's version. Where that is not known and more than one
    could be, none is: which is ours cannot be told."""
    if not tree.form(page)["published"]:  # none, too, where the playbook was changed since the look, and takes its component no more
        return []
    place = tree.place(page)
    component, module, target = place["component"], place["module"], place["target"]
    found, versions = _outputs(files, component, module, target), _versions(tree, component, playbook)
    if versions is None:
        # a page of another module, or of another component beside one named ROOT, is none of this one's versions
        others = {one["name"] for one in component["modules"]} | set(tree.named())
        known = [path for path, version in found.items() if version not in others]
        return known if len(known) == 1 else []
    own = None if component["version"]["value"] == "master" else component["version"]["value"]
    if any(one["version"] != component["version"] and tree.holds(one, module, target) for one in tree.named().get(component["name"], [])):
        versions = {own}  # which of them the site calls its latest cannot be told
    return [path for path, version in found.items() if version in versions]


def _stamp(path):
    """What a file's writing leaves behind, or None where there is none: a build writes each page anew."""
    try:
        held = os.lstat(path)
    except OSError:
        return None
    return [held.st_mtime_ns, held.st_ctime_ns, held.st_size, held.st_ino]


def _shows(tree, path, runs):
    """Those of runs that an .html file shows, in the order of runs."""
    try:
        data = _bytes(os.path.join(tree.top, path), HTML_CAP)
    except Unread:
        return []
    text = " %s " % " ".join(_words(html.unescape(re.sub(r"<[^<>]*>", " ", data.decode("utf-8", "replace")))))
    return [run for run in runs if " %s " % run in text]


def _text_of(tree, path):
    """The words of a file here as one text, a blank around each."""
    try:
        return " %s " % " ".join(_words("\n".join(_page_lines(tree.read(path, PAGE_CAP)))))
    except Unread:
        return " "


def _digest(tree, path):
    """What tells a file as it stands from the same one edited, or why it cannot be read: absent, for one that is not there."""
    try:
        return hashlib.sha256(tree.read(path, PAGE_CAP)).hexdigest()
    except Unread as problem:
        return problem.why


def _looks(tree, known, path, files, site):
    """What to look at for a file the run wrote: [{"page", "wrote", "took", "stays", "files"}]. A page is looked for in the file
    a build writes it to. A partial is, in the file of a page here that takes it in, and a navigation file in that of a page
    of its component, by words that stand nowhere in that page and in what else it takes in: whose words the site shows is
    otherwise not known. wrote, took and stays are runs of words that the run wrote, that it took out, and of lines it left.
    Where the lines of an edit are too short for either, wrote is made of them and the lines beside them, and weak is set.
    sure are those of wrote that no build of the page as it was before can show.
    files holds each file the page can stand in, with its stamp and the runs it shows."""
    place, held, path = tree.form(path), _file_of(tree, known, path), tree.spelled(path)
    if held is None or place["component"] is None or place["kind"] not in ("page", "partial", "nav"):
        return []
    try:
        new = _page_lines(tree.read(path, PAGE_CAP))
    except Unread as problem:
        if problem.why != "absent":
            raise NotRun("a page could not be read") from None
        new = []
    old = _page_lines(kept(known, held) or b"")
    same = _shared(old, new)
    texts, there = [_grams(lines) for lines in (old, new)], set(same.values())
    wrote = _runs([line if at not in same else "" for at, line in enumerate(new, 1)], texts[0])
    took = _runs([line if at not in there else "" for at, line in enumerate(old, 1)], texts[1])
    if took:  # What the new page can still show, with a mark in it or by a text it takes in, was not taken out.
        still = []
        for one in sorted(tree.sight(path).all()["files"] | {path}):
            try:
                still.append(_places(_as_shown(tree, known, one, _page_lines(tree.read(one, PAGE_CAP)))[1]))
            except Unread:  # gone, or out of reach: nothing is said by it
                continue
        took = [run for run in took if not any(_can_show(places, run) for places in still)]
    stays = _runs([line if at in same else "" for at, line in enumerate(new, 1)], ())
    weak = not wrote and not took
    if weak:
        wrote = _runs(new, texts[0] | _grams(_seen(old)), True)
    if place["kind"] == "page":
        pages = [(path, "")]
    else:
        pages = []
        for page in tree.pages(None if place["kind"] == "partial" else place["component"]["root"]) if wrote or took else ():
            facts = tree.sight(page).all()
            taken = facts["files"]
            if not facts["vague"] and (place["kind"] == "nav" or path in taken):  # vague: the words can be those of a file not here
                others = "".join(_text_of(tree, one) for one in taken if one != path)
                if any(" %s " % run not in others for run in wrote + took):
                    pages.append((page, others))
            if len(pages) == LOOKS_CAP:
                break
    looks = []
    for page, others in pages:
        at = tree.place(page)
        sure = [] if weak or not wrote else _sure(tree, known, page, path, wrote)
        wrote.sort(key=lambda run: run not in sure)
        look = {"page": page, "weak": weak, "sure": sure, **{key: [run for run in runs if " %s " % run not in others] for key, runs in (("wrote", wrote), ("took", took), ("stays", stays))}}
        outputs = _outputs(files, at["component"], at["module"], at["target"]) if at["published"] else ()
        look.update(files={}, many=len(outputs) > LOOKS_CAP)
        for name in list(outputs)[:LOOKS_CAP]:
            full = _join(site, name)
            look["files"][name] = [_stamp(os.path.join(tree.top, full)), _shows(tree, full, look["wrote"] + look["took"] + look["stays"])]
        looks.append(look)
    return looks


def _ready(look, shown):
    """(runs the run wrote that the file did not show, runs it took out that the file showed, runs that have to stay)"""
    return ([run for run in look["wrote"] if run not in shown][:WEAK_CAP if look["weak"] else RUNS], [run for run in look["took"] if run in shown][:RUNS],
            [run for run in look["wrote"] + look["stays"] if run in shown][:RUNS])


def _verdict(tree, look, name, site, before, taken):
    """Whether a build since the look has read the page, by the file it stands in: None where it has, "earlier" where nothing
    tells this build from one before that had read it, else why that cannot be said. taken: whether the playbook is known to
    take the page as it stands here."""
    if look["many"] and name not in look["files"]:
        return "no-words"
    stamp, shown = look["files"].get(name, [None, []])
    full = _join(site, name)
    if stamp is not None and _stamp(os.path.join(tree.top, full)) == stamp:
        return "not-built"  # nothing has written it since
    wrote, took, stays = _ready(look, shown)
    now = set(_shows(tree, full, wrote + took + stays))
    changed = [run in now for run in wrote] + [run not in now for run in took]
    kept_all = all(run in now for run in stays)
    if look["weak"] and changed:  # Of a page the playbook is known to take, one that is found is enough. An old page can hold it too, where
        # what stood between two lines was not seen; and none that is not found says anything, since a site can put something there.
        return None if taken and any(changed) and kept_all else "earlier" if before and kept_all and any(run in shown for run in look["wrote"]) else "no-words"
    if not changed:
        return "no-words" if not stays or not before and kept_all else "earlier" if kept_all else "not-built"
    if not any(changed):
        return "not-built"
    if not all(changed) or not kept_all:
        return "in-part"
    # What was taken out is missing from an empty page too, and from another branch's page that never had it. What was written can
    # stand on an old page all the same, where the run took nothing but markup from between its words.
    return None if taken and (wrote or stays) or any(run in look["sure"] for run in wrote) else "no-words"


def built_before(tree, known, site, playbook, paths):
    """What `built --before` prints. It keeps in the state what the site shows of each page before the build."""
    files, folder, answer = _site_files(tree, site), _clean(tree.inside(site)), []
    known["ready"] = {"site": None, "branch": _branch(tree), "pages": {}}
    for given in paths:
        path = _clean(given)
        if not path:
            raise NotRun("a path lies outside the repository")
        looks = []
        if files is not None:
            looks = _looks(tree, known, path, files, folder)
            known["ready"]["site"] = folder
        count = 0
        for look in looks:
            shown = [look["files"][name][1] for name in _own_files(tree, look["files"], look["page"], playbook)] or [[]]
            count = max(count, min(sum(map(len, _ready(look, one)[:2])) for one in shown))
        known["ready"]["pages"][tree.spelled(path)] = {"digest": _digest(tree, path), "looks": looks}
        answer.append({"path": path, "words": min(count, RUNS)})
    _write_state(known)
    return {"pages": answer}


def built_after(tree, known, site, playbook, paths):
    """What `built --after` prints. A page is proved where the file of the site that is its own was written since the look
    before the build, shows each run of words the run wrote, and none that it took out; and only where the playbook does not
    say that the build read another state than the one checked out."""
    ready, folder, files = known.get("ready"), _clean(tree.inside(site)), _site_files(tree, site)
    folder = folder and tree.spelled(folder)
    if not isinstance(ready, dict) or (files is not None and tree.spelled(ready.get("site") or "") != folder):
        raise NotRun("built --before has not looked at this site folder")
    branch, answer, relied, proofs = _branch(tree), [], False, known["proofs"]
    by = None if playbook is None else _clean(tree.inside(playbook))
    by = by and tree.spelled(by)
    for path in dict.fromkeys(_clean(given) for given in paths):
        if not path:
            raise NotRun("a path lies outside the repository")
        proof, said = [folder, branch, tree.spelled(path), by], []
        against = "no-site" if not files else "other-branch" if branch != ready["branch"] else _reason(tree, playbook, branch, tree.form(path)["component"])
        noted = next((page for one, page in ready["pages"].items() if tree.spelled(one) == tree.spelled(path)), None)
        if noted and against in (None, TAKEN) and noted["digest"] != _digest(tree, path):
            against = "not-built"  # edited since, so no build has read it as it stands
        looks = noted["looks"] if noted and against in (None, TAKEN) else []
        for look in looks:
            own = _own_files(tree, files, look["page"], playbook)
            said += [_verdict(tree, look, name, folder, proof in proofs, against == TAKEN) for name in own] or ["not-built" if look["wrote"] or look["took"] else "no-words"]
        why = against if against not in (None, TAKEN) else next((one for one in (None, "earlier", "in-part", "not-built") if one in said), "no-words")
        if why == "earlier":
            why, relied = None, True
        elif why is None:
            proofs.append(proof)
        answer.append({"path": path, "proved": why is None, "why": why})
    _write_state(known)
    return dict({"proved": bool(answer) and all(page["proved"] for page in answer), "pages": answer}, **({"proved-earlier": True} if relied else {}))


# --- whether what a build fails on stood there before ----------------------------------------------------------------

LOG_CAP = 64 * 1024 * 1024  # bytes of a build's output
ERRORS_CAP = 20000          # errors looked at, at most: with more, not all are proved old
CHANGED_CAP = 2000          # files a run changed, at most, before nothing is told of them
LEVELS = {"trace": 10, "debug": 20, "info": 30, "warn": 40, "error": 50, "fatal": 60, "silent": 100}
MISSING = re.compile(r"target of (xref on image|xref|image|include) not found: (.+)")
TAKES_IN = re.compile(r"include::([^\[\n]*)\[")
FAILS_AT = re.compile(r"failure[-_]level[=\s]+[\"']?([a-z]+)", re.I)
ALIASES = re.compile(r"^:page-aliases:[ \t]+((?:[^\n]*[\\+][ \t\r]*\n)*[^\n]*)", re.M | re.I)
CAN_SHOW_OTHERWISE = re.compile(r"\{|include::|\[[^\]]*subs|^:!?\w[^:]*:(?:[ \t]|\Z)", re.I)  # a line by which other lines of its page can come to show something else
ASIDE = re.compile(r"\s*\Z|[>$] |npm (?:warn|error|notice|info|WARN|ERR!)|yarn run |error Command failed|info Visit |\(node:[0-9]+\) |\(Use `node ")  # what npm and Node add
OF_A_TEXT = MARKDOWN + (".adoc", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")  # a changed one of these is no setting


HELD_BY_A_MODULE = re.compile(r"(?:\A|/)_?(?:pages|partials|examples|images|attachments)/")


def _last(target):
    """The last name of a target or a path, in small letters and with its accents composed, so that more is taken for one name
    than is so, and never less."""
    return _nfc(re.split(r"[/:$@]", target)[-1]).lower()


def _stem(target):
    return posixpath.splitext(_last(target))[0]


def _page_of(target, kind):
    """A target as Antora names it in its message, less the section."""
    page, sharp, _ = target.partition("#")
    return page + ".adoc" if sharp and page and kind in ("xref", "ref") and "." not in _last(page) else page


class _Since:
    """What changed in a repository since HEAD left a commit, and what a page that did not change can show of it."""

    def __init__(self, tree, base):
        self.tree, self.logged = tree, {}  # logged: {(page, kind, target): how many errors the build has of it}
        commit = _git(tree.top, "merge-base", base, "HEAD") if not base.startswith("-") else None
        listed = commit and _git(tree.top, "diff", "--name-status", "-z", "--no-renames", "--no-ext-diff", self._name(commit), "--")
        others, held = _git(tree.top, "ls-files", "-z", "--others", "--exclude-standard"), _git(tree.top, "ls-files", "-s", "-z")
        if not commit or None in (listed, others, held):
            raise NotRun("git could not say what changed since --base")
        self.commit, parts = self._name(commit), [os.fsdecode(part) for part in listed.split(b"\0")]
        self.gits = {tree.spelled(path): path for path in parts[1::2]}  # {a path as it is compared by: as git holds it}
        self.changed = {tree.spelled(path): letter for path, letter in zip(parts[1::2], parts[0::2])}  # {path: git's letter}
        self.files, links = set(), []
        for entry in held.split(b"\0"):
            mode, _, path = entry.partition(b"\t")
            if path:
                self.files.add(tree.spelled(os.fsdecode(path)))
                if mode.startswith(b"120000"):
                    links.append(_nfc(os.path.realpath(os.path.join(tree.top, os.fsdecode(path)))))
        # A file that is new to git says nothing by itself but as a file of a component: a built site is thousands of them. And one
        # that git holds decomposed is no new one, though git on a Mac lists it composed as well.
        self.changed.update((path, "M" if path in self.changed else "A") for path in (tree.spelled(os.fsdecode(one)) for one in others.split(b"\0"))
                            if path not in self.files and (path.endswith((".adoc", "antora.yml")) or HELD_BY_A_MODULE.search(path)))
        if len(self.changed) > CHANGED_CAP:
            raise NotRun("too many files changed since --base")
        self.files.update(self.changed)
        whole = [_nfc(os.path.join(tree.top, path)) for path in self.changed]  # composed on every disk: a link too many is a doubt, one too few is none
        self.linked = any(path == link or path.startswith(link + "/") for link in links for path in whole)
        self.settings = any(posixpath.basename(path) == "antora.yml" or letter != "A" and not self._of_a_text(path) for path, letter in self.changed.items())
        # A version that antora.yml does not name can be the branch's, and the run's branch is another: any link can then lead elsewhere.
        self.settings = self.settings or base != "HEAD" and any(one["version"]["from"] != "antora.yml" for one in tree.components()[0].values())
        self._touched, self._stood = None, {}
        self.gone, names = {_stem(path) for path, letter in self.changed.items() if letter not in "AM"}, self._names_in_doubt() if self.changed else set()
        self.any_name = any("{" in name for name in names)
        self.gone.update(_stem(name if name.endswith(".adoc") else name + ".adoc") for name in names)

    def _names_in_doubt(self):
        """Each older name of a page that a build may no longer read: one in a file that changed or can take in one that did,
        and one in a file that is no page of its own, which a changed page may take in no more. Whether the line stands there
        still says nothing, since it counts in a page's header alone and until another line there says otherwise."""
        names, found = set(), self.touched()
        for path, text in self._with_names.items():
            if path in found or self.tree.form(path)["kind"] != "page":
                names |= self._older(text)
        for path, letter in self.changed.items():
            if letter != "A" and path.endswith(".adoc"):
                data = self._shown(path)
                names |= {"{"} if data is None else self._older(data[:PAGE_CAP].decode("utf-8", "replace"))
        return names

    @staticmethod
    def _name(commit):
        return commit.decode("ascii", "replace").strip()

    @staticmethod
    def _older(text):
        """The older names a page's text gives it."""
        return {name.strip() for found in ALIASES.finditer(text) for name in re.sub(r"[\\+]\s*\n", " ", found.group(1)).split(",") if name.strip()}

    def _of_a_text(self, path):
        if path.startswith(".dev-workflows/") or path.lower().endswith(OF_A_TEXT):
            return True
        return self.tree.form(path)["kind"] in ("page", "partial", "nav", "image", "attachment", "example")

    def _shown(self, path, ref=None):
        """The bytes of a file at the commit, or at ref, whose path is then as that branch holds it. Asked for as spelled, which
        git on a Mac would else compose."""
        at = "%s:%s" % ((ref, path) if ref else (self.commit, self.gits.get(path, path)))
        return _git(self.tree.top, "show", at, settings=AS_SPELLED)

    def before(self, path, ref=None):
        """The text of a file at the commit, or at ref; none of a file that git cannot show."""
        data = self._shown(path, ref)
        return "" if data is None else data[:PAGE_CAP].decode("utf-8", "replace")

    def lines(self, path):
        """The lines of a file as it stands, or None."""
        try:
            return _page_lines(self.tree.read(path, PAGE_CAP))
        except Unread:
            return None

    def touched(self):
        """Each file that changed, that went away, that cannot be read, or that can take in one of them at any depth, by the
        last names in include lines alone, so that more is named than is so and never less."""
        if self._touched is None:
            by_name, by_form, found, self._with_names = {}, [], set(self.changed), {}
            for path in self.files:
                if not (path.endswith(".adoc") or re.search(r"(?:\A|/)_?(?:partials|examples)/", path)) or self.changed.get(path) == "D":
                    continue
                try:
                    text = self.tree.read(path, PAGE_CAP).decode("utf-8", "replace")
                except Unread:
                    found.add(path)
                    continue
                if ALIASES.search(text):
                    self._with_names[path] = text
                for target in set(TAKES_IN.findall(text)):
                    name = _last(urllib.parse.unquote(target))
                    if "{" in name or "}" in name:
                        by_form.append((re.compile(".*".join(re.escape(part) for part in re.split(r"\{[^{}]*\}?|\}", name))), path))
                    else:
                        by_name.setdefault(name, set()).add(path)
            todo = [_last(path) for path in found]
            seen = set(todo)
            while todo:
                name = todo.pop()
                for path in by_name.get(name, set()) | {path for form, path in by_form if form.fullmatch(name)}:
                    found.add(path)
                    if _last(path) not in seen:
                        seen.add(_last(path))
                        todo.append(_last(path))
            self._touched = found, seen, by_form
        return self._touched[0]

    def takes_in(self, lines):
        """Whether an include line among lines can name a touched file."""
        self.touched()
        for target in TAKES_IN.findall("\n".join(lines)):
            name = _last(urllib.parse.unquote(target))
            if "{" in name or "}" in name or name in self._touched[1]:
                return True
        return False

    def stood(self, page, kind, target):
        """(why the target is not proved to have stood on the page before, or None; [(path, line) of each place it stands at])"""
        if (page, kind, target) not in self._stood:
            self._stood[page, kind, target] = self._standing(page, kind, target)
        return self._stood[page, kind, target]

    def _standing(self, page, kind, target):
        now, wanted = self.lines(page), _page_of(target, kind)
        if page not in self.files or now is None or self.tree.form(page)["component"] is None:
            return "changed", []
        others = {path: self.lines(path) or [] for path in sorted(self.tree.sight(page).all()["files"] - {page})}  # what the page takes in
        if any("page-origin" in line for lines in (now, *others.values()) for line in lines):
            return "changed", []  # it can show something else on another branch
        if page not in self.changed:
            if page in self.touched():
                return "changed", []
        elif self.changed[page] != "M" or kind == "xref on image":
            return "changed", []
        else:
            whole, old = self.tree.form(page)["kind"] not in ("partial", "nav"), _page_lines(self.before(page).encode("utf-8"))
            kinds, shared = ("xref", "ref") if kind == "xref" else (kind,), _shared(old, now)
            other = [line for at, line in enumerate(now, 1) if at not in shared] + [line for at, line in enumerate(old, 1) if at not in shared.values()]
            if any(CONDITION.match(line) for line in now + old) or self.takes_in(now) or any(CAN_SHOW_OTHERWISE.search(line) for line in other):
                return "changed", []

            def links(lines, whole):
                return [(line, of) for line, of, said, _ in _Reading(lines, whole).links if of in kinds and _page_of(said, of) == wanted]
            stood_there, here = set(links(old, whole)), links(now, whole)
            if any((shared.get(line), of) not in stood_there for line, of in here) or (
                    self.logged.get((page, kind, target), 0) > len(here) + sum(len(links(lines, False)) for lines in others.values())):
                return "changed", [(page, line) for line, _ in here]  # the last: more errors than links that stood there, so one is made another way
            if here:
                return None, [(page, line) for line, _ in here]
        plain, places = wanted[:-len(".adoc")] + "#" if "#" in target and wanted.endswith(".adoc") else wanted, []
        for path, lines in ([] if page in self.changed else [(page, now)]) + list(others.items()):
            places += [(path, at) for at, line in enumerate(lines, 1) if wanted in line or plain in line]
        return (None if places else "not-found"), places

    def of_another_branch(self, ref, path, target):
        """As stood, for a file Antora read from a branch or a tag of this repository."""
        shared, here = _git(self.tree.top, "merge-base", ref, "HEAD"), _git(self.tree.top, "merge-base", ref, self.commit)
        if shared is None or shared != here:
            return "changed", []  # it holds what the run committed, or nobody can say
        if self._finds(ref, "-E", "include::[^[]*([@{]|:[^:[]*:)") is not False:
            return "elsewhere", []
        wanted = target.partition("#")[0]
        lines = _page_lines(self.before(path, ref).encode("utf-8"))
        places = [(path, at) for at, line in enumerate(lines, 1) if wanted in line]
        return (None if places or self._finds(ref, "-F", wanted) else "not-found"), places

    def _finds(self, ref, how, wanted):
        """Whether an .adoc file at ref holds wanted, or None where git cannot say."""
        reader = _git_read()
        try:
            done = reader.run(reader.inert(self.tree.top, _git_env(), GIT_TIMEOUT), "grep", "-q", how, "-e", wanted, ref, "--", "*.adoc", settings=AS_SPELLED, capture_output=True, timeout=GIT_TIMEOUT)
        except (reader.NotRun, OSError, subprocess.SubprocessError):
            return None
        return {0: True, 1: False}.get(done.returncode)


def _origin(tree, said):
    """Where a file that an error names lies: (None, its path from the top) here, (a ref, its path) on a branch or a tag of
    this repository, None anywhere else."""
    place, source = said.get("file"), said.get("source")
    path = place.get("path") if isinstance(place, dict) else None
    if not isinstance(path, str) or not isinstance(source, dict):
        return None
    if isinstance(source.get("worktree"), str):
        path = _clean(tree.inside(path)) if tree.is_top(os.path.realpath(source["worktree"])) else None
        return (None, path) if path else None
    local, name, remote = source.get("local"), source.get("refname"), source.get("remote")
    if not isinstance(local, str) or not isinstance(name, str) or not tree.is_top(re.sub(r"/\.git\Z", "", os.path.realpath(local))) or not _clean(path):
        return None
    kind = "refs/tags/" if source.get("reftype") == "tag" else "refs/remotes/%s/" % remote if isinstance(remote, str) else "refs/heads/"
    return kind + name, _clean(path)


def _page_named(tree, said):
    """The path from the top of the page a build was at when it logged an error, or None where it is none of this work tree."""
    stack = said.get("stack") if isinstance(said.get("stack"), list) else []
    last = stack[-1] if stack else said
    origin = _origin(tree, last) if isinstance(last, dict) else None
    return tree.spelled(origin[1]) if origin and origin[0] is None else None


def _judged(tree, since, said, used):
    """One error as faults prints it."""
    message = said.get("msg") if isinstance(said.get("msg"), str) else ""
    place = said.get("file") if isinstance(said.get("file"), dict) else {}
    line = place.get("line") if isinstance(place.get("line"), int) else None
    found = {"path": None, "line": line, "kind": None, "target": None,
             "said": " ".join(word for word in message.split() if "://" not in word)[:300], "old": False, "why": "other-kind"}
    stack = said.get("stack") if isinstance(said.get("stack"), list) else []
    origins = [_origin(tree, one) if isinstance(one, dict) else None for one in [said] + stack]
    if origins[0]:
        found["path"] = origins[0][1]
        if origins[0][0]:
            found["ref"] = origins[0][0].split("/", 2)[2]
    missing = MISSING.fullmatch(message)
    if not missing or said.get("level") != "error":
        return found
    kind, target = missing.group(1), html.unescape(missing.group(2))
    found.update(kind=kind, target=target[:TEXT_CAP])
    named = {_stem(name) for whole in (target, target.partition("#")[0]) for name in (whole, urllib.parse.unquote(whole))}
    if since.settings or since.linked:
        return dict(found, why="settings" if since.settings else "link")
    if since.any_name or "" in named or named & since.gone:
        return dict(found, why="taken-away")
    if None in origins or len({ref for ref, _ in origins}) > 1 or len(target) > TEXT_CAP:
        return dict(found, why="elsewhere")
    ref, page = origins[-1]
    as_logged = {tree.spelled(path): path for _, path in reversed(origins)} if ref is None else {}
    page = tree.spelled(page) if ref is None else page
    why, places = since.stood(page, kind, target) if ref is None else since.of_another_branch(ref, page, target)
    if why is None and line is None and places:  # Antora names the line only where it is asked to
        at = used[page, target] = used.get((page, target), -1) + 1
        found["path"], found["line"] = places[min(at, len(places) - 1)]
        found["path"] = as_logged.get(found["path"], found["path"])
    return dict(found, old=why is None, why=why)


def faults(tree, base, log, command, playbook=None):
    """What the verb faults prints."""
    if not _in_git(tree.top):
        raise NotRun("only git can say what stood there before")
    objects, other = [], False
    for line in log.decode("utf-8", "replace").splitlines():
        try:
            said = json.loads(line) if line.startswith("{") else None
        except (ValueError, RecursionError):
            said = None
        if isinstance(said, dict) and isinstance(said.get("level"), str):
            objects.append(said)
        else:
            other = other or not ASIDE.match(line)
    read = _Command(tree)
    try:
        alone = len(command) <= COMMAND_CAP and read.tool(command.strip("\r\n \t"))[0] == "antora" and read.alone
    except _CannotTell:
        alone = False
    level = FAILS_AT.search("\n".join([command] + read.texts))
    try:
        if level is None and playbook is not None:
            said = playbook_answer(tree.playbook(playbook))
            level = None if "failure_level" in said["unread"] else said["failure_level"] or "error"
        else:
            level = level and level.group(1).lower()
    except Unread:
        level = None
    least = min(LEVELS.get(level, 0), LEVELS["error"])  # a level nobody can tell may be any
    errors = [said for said in objects if LEVELS.get(said["level"], 100) >= least]
    since, used = _Since(tree, base), {}
    for said in errors[:ERRORS_CAP]:
        page, missing = _page_named(tree, said), MISSING.fullmatch(said["msg"]) if isinstance(said.get("msg"), str) else None
        if page and missing:
            at = page, missing.group(1), html.unescape(missing.group(2))
            since.logged[at] = since.logged.get(at, 0) + 1
    judged = [_judged(tree, since, said, used) for said in errors[:ERRORS_CAP]]
    why = ("no-error" if not errors else "fatal" if any(said["level"] == "fatal" for said in errors) else "more-than-antora" if not alone else
           "other-output" if other else "not-old" if len(errors) > len(judged) or not all(one["old"] for one in judged) else None)
    judged.sort(key=lambda one: one["old"])  # what holds the pull request first
    return dict({"old": why is None, "why": why, "errors": judged[:ROWS_CAP]}, **({"more": len(errors) - ROWS_CAP} if len(errors) > ROWS_CAP else {}))


# --- the verbs --------------------------------------------------------------------------------------------------------

class _Parser(argparse.ArgumentParser):
    def error(self, message):  # argparse's own message can repeat an argument, which can be a name out of the repository
        raise NotRun("a wrong call, whose form the script's first lines give")


def _parser():
    parser = _Parser(prog="adoc-page", add_help=False, allow_abbrev=False)
    verbs = parser.add_subparsers(dest="verb", required=True, parser_class=_Parser)

    def verb(name, *needed, paths=False, optional=()):
        own = verbs.add_parser(name, add_help=False, allow_abbrev=False)
        for flag in needed:
            own.add_argument(flag, required=True)
        for flag in optional:
            own.add_argument(flag)
        if paths:
            own.add_argument("--path", action="append", required=True)
        return own

    verb("components", "--repo")
    verb("form", "--repo", paths=True, optional=("--playbook",))
    verb("playbook", "--file")
    verb("keep", "--repo", "--state", paths=True)
    verb("check", "--repo", "--state", paths=True)
    verb("tool", "--repo", "--from")
    when = verb("built", "--repo", "--state", "--site", paths=True, optional=("--playbook",)).add_mutually_exclusive_group(required=True)
    when.add_argument("--before", action="store_true")
    when.add_argument("--after", action="store_true")
    verb("faults", "--repo", "--base", "--log", "--from", optional=("--playbook",))
    verb("literal", "--from").add_argument("--as", dest="place", required=True, choices=("line", "link-text", "web-text", "nav-text", "alt", "description", "cell"))
    return parser


def _answer(given):
    """(the exit code, the object to print) of a call."""
    if given.verb == "components":
        tree = Tree(given.repo)
        _, unread, _ = tree.components()
        return 0, {"components": tree.listed(), "unread": unread, "unused": [_join(root, "antora.yml") for root in sorted(tree.unused)]}
    if given.verb == "form":
        tree = Tree(given.repo)
        return 0, {"paths": [tree.form(path, given.playbook) for path in given.path]}
    if given.verb == "playbook":
        path = os.path.abspath(given.file)
        top = _repository_of(path)
        try:
            return 0, playbook_answer(_yaml(Tree(top).read(os.path.relpath(path, top), YAML_CAP)))
        except Unread:
            raise NotRun("the playbook could not be read") from None
    if given.verb == "keep":
        return 0, keep(Tree(given.repo), given.state, given.path)
    if given.verb == "check":
        tree = Tree(given.repo)
        answer = check(tree, _state_of(tree, given.state), given.path)
        return 3 if any(page["failed"] for page in answer["pages"]) else 0, answer
    if given.verb == "built":
        tree = Tree(given.repo)
        folder = _outside(tree, given.state)
        state(folder)  # one this script made, before a file is put there
        with _alone(folder):
            known = _state_of(tree, given.state)
            return 0, built_before(tree, known, given.site, given.playbook, given.path) if given.before else built_after(tree, known, given.site, given.playbook, given.path)
    try:
        text = _bytes(getattr(given, "from"), YAML_CAP).decode("utf-8")
    except (Unread, UnicodeDecodeError):
        raise NotRun("the text could not be read") from None
    if given.verb == "tool":
        return 0, tool(Tree(given.repo), text)
    if given.verb == "faults":
        try:
            log = _bytes(given.log, LOG_CAP)
        except Unread:
            raise NotRun("the build's output could not be read") from None
        return 0, faults(Tree(given.repo), given.base, log, text, given.playbook)
    said, why = literal(given.place, re.sub(r"\r?\n\Z", "", text))
    return (3, {"refused": why}) if said is None else (0, {"text": said})


def _printed(answer):
    """The answer as one line of JSON, each character that does not print escaped, so that no name deceives a terminal."""
    line = json.dumps(answer, ensure_ascii=False)
    return line if line.isprintable() else "".join(sign if sign.isprintable() else json.dumps(sign)[1:-1] for sign in line)


def run(argv, out, err):
    """One call: what it prints goes to out, bytes, and err, text. Returns the exit code."""
    try:
        code, answer = _answer(_parser().parse_args(argv))
    except NotRun as problem:
        err.write("adoc-page: not run (%s)\n" % problem)
        return 2
    except Exception as problem:  # its message can quote a file
        err.write("adoc-page: not run (an error of the script's own, %s)\n" % type(problem).__name__)
        return 2
    out.write((_printed(answer) + "\n").encode("utf-8"))
    return code


def _too_long(*_):
    raise NotRun("it took longer than %d seconds" % TIME_LIMIT)


def main(argv):
    signal.signal(signal.SIGALRM, _too_long)
    signal.alarm(TIME_LIMIT)
    code = run(argv, sys.stdout.buffer, sys.stderr)
    signal.alarm(0)
    try:
        sys.stdout.flush()
    except OSError:
        sys.stderr.write("adoc-page: not run (the answer could not be written)\n")
        os.dup2(os.open(os.devnull, os.O_WRONLY), 1)  # or Python tries once more as it ends
        return 2
    return code


# --- its own test ---------------------------------------------------------------------------------------------------

CASES = []
OPENED = []  # what the script opens and lists while _watching, by an audit hook: a path, or a folder's
_WATCH = {"on": False, "set": False}


def case(function):
    CASES.append(function)
    return function


class Failed(Exception):
    pass


def same(got, wanted, what=""):
    if got != wanted:
        raise Failed("%s\n    wanted %r\n    got    %r" % (what, wanted, got))


def true(good, what):
    if not good:
        raise Failed(what)


SHOP = {  # docs/ is the sample site's component, help/ one with pages/ beside its antora.yml
    "docs/antora.yml": "name: shop\nversion: '2.1'\nnav: [modules/ROOT/menu.adoc]\n",
    "docs/modules/ROOT/menu.adoc": "* xref:index.adoc[]\n** xref:orders/cancel.adoc[Cancel an order]\n",
    "docs/modules/ROOT/pages/index.adoc": "= Orders\n:description: What you can do with an order.\n\nYou place orders.\n",
    "docs/modules/ROOT/pages/orders/cancel.adoc": "= Cancel an order\n\n. Open *Orders*.\n",
    "docs/modules/ROOT/partials/help.adoc": "Ask the person who runs your order desk.\n",
    "docs/modules/ROOT/images/form.png": "not a picture\n",
    "docs/modules/reference/pages/limits.adoc": "= Order limits\n\n[#quotas]\n== Quotas\n\nAn order holds 200 items.\n",
    "help/antora.yml": "name: help\nversion: ~\n",
    "help/pages/index.adoc": "= Help\n\nAsk the person who runs your order desk.\n",
    "README.adoc": "= The shop\n\nWords.\n",
    "guide/a.md": "# A\n\nWords.\n",
}


@contextlib.contextmanager
def shop(files=None, git=True, base=SHOP):
    """A new repository that holds base with files over it, {path: text, None for none, or a tuple for a link to its one}."""
    with tempfile.TemporaryDirectory(prefix="adoc-page-") as place:
        top = os.path.join(os.path.realpath(place), "repo")
        os.mkdir(top)
        lay(top, dict(base, **(files or {})))
        if git:
            planted_git(top, "init", "-q", "-b", "main")
        yield top


def lay(top, files):
    for rel, text in files.items():
        path = os.path.join(top, rel)
        if text is None:
            if os.path.lexists(path):
                os.unlink(path)
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if isinstance(text, tuple):
            if os.path.lexists(path):
                os.unlink(path)
            os.symlink(text[0], path)
            continue
        with open(path, "wb") as out:
            out.write(text if isinstance(text, bytes) else text.encode("utf-8"))


def planted_git(top, *args):
    subprocess.run(["git", "-C", top, "-c", "maintenance.auto=false", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                    "-c", "commit.gpgsign=false", *args], stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=60)


def called(*args):
    """(the exit code, the JSON printed or None, stderr) of the script called with args, in this process."""
    out, err = io.BytesIO(), io.StringIO()
    code = run(list(args), out, err)
    text = out.getvalue().decode("utf-8")
    return code, json.loads(text) if text else None, err.getvalue()


@contextlib.contextmanager
def watching():
    """Records in OPENED what is opened or listed."""
    def hook(event, args):
        if _WATCH["on"] and event in ("open", "os.listdir", "os.scandir") and args and isinstance(args[0], (str, bytes)):
            OPENED.append(os.path.join(os.getcwd(), os.fsdecode(args[0])))
    if not _WATCH["set"]:
        sys.addaudithook(hook)
        _WATCH["set"] = True
    del OPENED[:]
    _WATCH["on"] = True
    try:
        yield OPENED
    finally:
        _WATCH["on"] = False


def _of_the_plugin(*path):
    """The text of a file of this plugin, which stands beside scripts/."""
    with open(os.path.join(os.path.dirname(HERE), *path), encoding="utf-8") as fh:
        return fh.read()


def picked(answer, *keys):
    return {key: answer[key] for key in keys}


@case
def case_new_page():
    path = "docs/modules/ROOT/pages/orders/place.adoc"
    with shop() as top:
        code, said, _ = called("form", "--repo", top, "--path", path)
        same(code, 0)
        found = said["paths"][0]
        same(list(found), ["path", "format", "kind", "component", "module", "published", "why", "suggest", "target", "images", "address"])
        same({key: value for key, value in found.items() if key not in ("component", "address")},
             {"path": path, "format": "asciidoc", "kind": "page", "module": "ROOT", "published": True, "why": None, "suggest": None,
              "target": "orders/place.adoc", "images": "docs/modules/ROOT/images"})
        same(found["component"], {"root": "docs", "layout": "modules", "name": "shop", "version": {"from": "antora.yml", "value": "2.1"},
                                  "nav": ["docs/modules/ROOT/menu.adoc"],
                                  "modules": [{"name": "ROOT", "images": "docs/modules/ROOT/images"}, {"name": "reference", "images": None}]})
        same(called("components", "--repo", top)[1]["components"][0], found["component"])
        same(picked(form(top, "docs/modules/reference/pages/new/a.adoc"), "module", "target", "images"),
             {"module": "reference", "target": "new/a.adoc", "images": "docs/modules/reference/images"},
             "the target leaves the module out, and the folder an image goes to need not be there yet")


BARE = ("kind", "component", "module", "published", "why", "suggest", "target", "images", "address")


@case
def case_markdown_repository():
    files = {"mkdocs.yml": "site_name: x\nnav:\n  - index.md\n", "docs/index.md": "# X\n", "docs/a/b.markdown": "# B\n", "docs/c.mdx": "# C\n"}
    with shop(files, base={}) as top:
        same(called("components", "--repo", top), (0, {"components": [], "unread": [], "unused": []}, ""))
        said = called("form", "--repo", top, *("--path=" + rel for rel in files if rel != "mkdocs.yml"), "--path=docs/new.md")[1]
        for found in said["paths"]:
            same(found["format"], "markdown")
            same(picked(found, *BARE), dict.fromkeys(BARE))
        same(len(said["paths"]), 4)
    # a folder of the site that is a link, inside the repository or out of it, and a path that leaves it: nothing of Antora
    bare = dict(dict.fromkeys(BARE), format="markdown")
    linked = {"docs": ("site/docs",), "site/docs/index.md": "# X\n", "far": ("..",)}
    for more in ({}, SHOP):  # alone, and beside a component
        with shop(dict({path: text for path, text in more.items() if not path.startswith("docs/")}, **linked), base={}) as top:
            for path in ("docs/new.md", "docs/index.md", "docs/a/new.md", "far/new.md", "../new.md", top + "/docs/new.md"):
                same(picked(form(top, path), "format", *BARE), bare, path)
            same(picked(form(top, "docs/more.yml"), "format", *BARE), dict(bare, format=None))
    with shop({"more": ("docs",), "help/antora.yml": ("real.yml",), "help/real.yml": SHOP["help/antora.yml"]}) as top:
        for path in ("more/modules/ROOT/pages/new.md", "more/new.md", "help/pages/new.md"):  # a component, seen through a link
            same(picked(form(top, path), "format", "component", "why"), {"format": "markdown", "component": None, "why": "unread"}, path)


@case
def case_unfit_places():
    pages = "docs/modules/ROOT/pages/"
    rows = {  # path: (kind, why, suggest)
        pages + "place.md": ("page", "ending", pages + "place.adoc"),
        pages + "place": ("page", "ending", pages + "place.adoc"),
        pages + "place.asciidoc": ("page", "ending", pages + "place.adoc"),
        pages + "a/b.markdown": ("page", "ending", pages + "a/b.adoc"),
        "docs/modules/ROOT/place.adoc": ("other", "outside-pages", pages + "place.adoc"),
        "docs/modules/ROOT/new/place.md": ("other", "outside-pages", pages + "new/place.adoc"),
        "docs/place.md": ("other", "outside-pages", pages + "place.adoc"),
        "docs/guide/place.adoc": ("other", "outside-pages", pages + "guide/place.adoc"),
        "docs/modules/place.adoc": ("other", "outside-pages", pages + "place.adoc"),
        "docs/modules/reference/place.adoc": ("other", "outside-pages", "docs/modules/reference/pages/place.adoc"),
        pages + "_drafts/a.adoc": ("page", "private-name", None),
        pages + "_a.adoc": ("page", "private-name", None),
        pages + ".e.adoc": ("page", "private-name", None),
        pages + "_drafts/a.md": ("page", "private-name", None),
        "docs/_drafts/a.adoc": ("other", "outside-pages", None),  # a private folder is offered under no public name
        "docs/index.adoc": ("other", "outside-pages", None),      # what is there already is no place for a new page
        "docs/data.json": ("other", "outside-pages", None),
        "docs/antora.yml": ("other", "outside-pages", None),
    }
    with shop() as top:
        for path, (kind, why, suggest) in rows.items():
            found = form(top, path)
            same(picked(found, "kind", "published", "why", "suggest", "target", "address"),
                 {"kind": kind, "published": False, "why": why, "suggest": suggest, "target": None, "address": None}, path)
        same(form(top, "docs/modules/new_one/pages/x_y.adoc")["published"], True, "a module of its own, and an underscore inside a name")


@case
def case_flat_layout():
    with shop() as top:
        found = form(top, "help/pages/a.adoc")
        same(picked(found, "module", "published", "target", "images"),
             {"module": "ROOT", "published": True, "target": "a.adoc", "images": "help/images"})
        same(found["component"], {"root": "help", "layout": "pages", "name": "help", "version": {"from": "antora.yml", "value": None},
                                  "nav": None, "modules": [{"name": "ROOT", "images": None}]})
        same(picked(form(top, "help/a.md"), "why", "suggest"), {"why": "outside-pages", "suggest": "help/pages/a.adoc"})
        same(form(top, "help/partials/x.adoc")["kind"], "partial")
        # modules/ beside pages/ would take every page of pages/ out of the site
        same(picked(form(top, "help/modules/ROOT/pages/a.adoc"), "published", "why", "suggest"),
             {"published": False, "why": "outside-pages", "suggest": "help/pages/a.adoc"})
    with shop({"help/modules/ROOT/pages/b.adoc": "= B\n"}) as top:
        found = form(top, "help/pages/a.adoc")
        same(picked(found, "published", "why", "suggest"),
             {"published": False, "why": "outside-pages", "suggest": "help/modules/ROOT/pages/a.adoc"})
        same(found["component"]["layout"], "modules")
    with shop({"new/antora.yml": "name: new\nversion: '1'\n"}) as top:
        same([form(top, "new/" + path)["published"] for path in ("pages/a.adoc", "modules/ROOT/pages/a.adoc")], [True, True],
             "a component that holds no page yet takes either")
        same(form(top, "new/a.md")["suggest"], "new/modules/ROOT/pages/a.adoc", "the layout every Antora knows")
    with shop({"help/modules": ("../docs/modules",)}) as top:
        same(picked(form(top, "help/pages/a.adoc"), "published", "why", "suggest"), {"published": None, "why": "unread", "suggest": None})


@case
def case_no_component():
    with shop() as top:
        for path in ("README.adoc", "guide/new.adoc"):
            found = form(top, path)
            same(picked(found, "format", *BARE),
                 dict(dict.fromkeys(BARE), format="asciidoc", kind="other", why="no-component"), path)
        same(picked(form(top, "guide/a.md"), "format", *BARE), dict(dict.fromkeys(BARE), format="markdown"))


@case
def case_version_forms():
    rows = {  # what antora.yml says: (from, value, whether antora.yml is in unread)
        "": ("playbook", None, False), "version: true\n": ("branch", None, False),
        "version:\n  main: '2'\n  v/*: $1\n": ("branch", None, False), "version: {main: next}\n": ("branch", None, False),
        "version: ~\n": ("antora.yml", None, False), "version:\n": ("antora.yml", None, False), "version: ''\n": ("antora.yml", None, False),
        "version: '1.0'\n": ("antora.yml", "1.0", False), 'version: "1.0" # quoted\n': ("antora.yml", "1.0", False),
        "version: 1.0\n": ("antora.yml", "1", False), "version: 2.10\n": ("antora.yml", "2.1", False),  # a number, as Antora reads it
        "version: 2.1\n": ("antora.yml", "2.1", False), "version: 7\n": ("antora.yml", "7", False),
        "version: 2.1-beta\n": ("antora.yml", "2.1-beta", False),
        "version: &v '1.0'\n": ("unknown", None, True), "version: !!str 1.0\n": ("unknown", None, True), "version: *v\n": ("unknown", None, True),
        "version: 0x10\n": ("unknown", None, True), "version: 1e3\n": ("unknown", None, True), "version: 2024-01-01\n": ("unknown", None, True),
        "version: false\n": ("unknown", None, True), "version: a/b\n": ("unknown", None, True), "version: [1]\n": ("unknown", None, True),
    }
    for text, (where, value, unread) in rows.items():
        with shop({"docs/antora.yml": "name: shop\n" + text}) as top:
            said = called("components", "--repo", top)[1]
            same(said["components"][0]["version"], {"from": where, "value": value}, text)
            same(["version" == row.get("key") and row["path"] == "docs/antora.yml" for row in said["unread"]], [True] * unread, text)


@case
def case_versions_side_by_side():
    base = {"%s/antora.yml" % at: "name: shop\nversion: '%s'\n" % version for at, version in (("v1", "1.0"), ("v2", "2.0"))}
    base.update({"%s/modules/ROOT/pages/a.adoc" % at: "= A\n" for at in ("v1", "v2")})
    with shop(base=base) as top:
        said = called("components", "--repo", top)[1]["components"]
        same([(found["root"], found["name"], found["version"]["value"]) for found in said], [("v1", "shop", "1.0"), ("v2", "shop", "2.0")])
        same([form(top, at + "/modules/ROOT/pages/b.adoc")["component"]["version"]["value"] for at in ("v1", "v2")], ["1.0", "2.0"])


@case
def case_beside_a_component_at_the_top():
    base = {rel[len("docs/"):]: text for rel, text in SHOP.items() if rel.startswith("docs/")}
    base.update({"antora.yml": SHOP["docs/antora.yml"].replace("]", ", nav.adoc]"), "nav.adoc": "* xref:index.adoc[]\n", "site/a.md": "# A\n", "README.adoc": "= Shop\n\nSee xref:site/a.adoc[x].\n"})
    with shop(base=base) as top:
        for path in ("site/new.md", "site/a.md", "mkdocs.yml", "CHANGELOG.md", "pages/new.md"):
            same(form(top, path), dict(dict.fromkeys(FORM), path=path, format="markdown" if path.endswith(".md") else None))
        same(picked(form(top, "README.adoc"), "component", "kind", "why"), {"component": None, "kind": "other", "why": "no-component"})
        same(picked(form(top, "guide/new.adoc"), "component", "published", "why", "suggest"),
             {"component": None, "published": False, "why": "outside-pages", "suggest": "modules/ROOT/pages/guide/new.adoc"})
        for path, kind in (("nav.adoc", "nav"), ("modules/ROOT/pages/new.adoc", "page"), ("modules/ROOT/pages/new.md", "page"), ("antora.yml", "other")):
            same((form(top, path)["component"]["root"], form(top, path)["kind"]), (".", kind), path)
        same(ids(checked(top, base["README.adoc"], path="README.adoc", keep_it=False)), ([], []))  # its links are no page's
        same(ids(checked(top, "= T\n\ninclude::../../../README.adoc[]\n", path="modules/ROOT/pages/new.adoc")), ([], [("target-unseen", 3)]))
    with shop(base={"antora.yml": "name: help\nversion: ~\n", "pages/index.adoc": "= Help\n", "site/a.md": "# A\n"}) as top:
        same([form(top, path)["component"] is not None for path in ("pages/b.adoc", "images/b.png", "site/b.md", "modules/ROOT/pages/b.adoc")], [True, True, False, True])
    with shop(base={"antora.yml": "\tname: x\n", "site/a.md": "# A\n", "modules/ROOT/pages/a.adoc": "= A\n"}) as top:  # one that cannot be read
        same([form(top, path)["why"] for path in ("site/b.md", "modules/ROOT/pages/b.adoc")], [None, "unread"])


@case
def case_the_page_path_test():
    """The last condition of backlog-run.md's page-path test, on the call it gives: no Markdown page goes into a component."""
    text = _of_the_plugin("references", "docs-iteration", "backlog-run.md")
    call = re.search(r"`python3 '<plugin root>/scripts/(adoc-page\.py' form --repo '<top>' --path='<the path>')` prints a `component` and a `why` that are both `null`", text)
    true(call, "the test makes the call")
    with shop({"site/a.md": "# A\n", "torn/antora.yml": "\tname: x\n", "torn/modules/ROOT/pages/a.adoc": "= A\n", "site.yml": "content:\n  sources:\n  - url: .\n    start_paths: docs, torn\n"}) as top:
        for path, fit in (("site/new.md", True), ("guide/new.md", True), ("docs/modules/ROOT/pages/new.md", False), ("docs/new.md", False),
                          ("help/pages/new.md", False), ("help/new.md", True), ("torn/modules/ROOT/pages/new.md", False)):  # help/ is taken by no playbook, torn/ not read
            line = "'%s' -I -B '%s/%s" % (sys.executable, HERE, call.group(1).replace("<top>", top).replace("<the path>", path))
            done = subprocess.run(["bash", "-c", line], capture_output=True, timeout=60)
            found = json.loads(done.stdout)["paths"][0]
            same((done.returncode, found["component"] is None and found["why"] is None), (0, fit), path)


@case
def case_components_by_the_playbooks():
    more, source = {"tests/a/antora.yml": "name: test\nversion: ~\n", "tests/a/modules/ROOT/pages/a.adoc": "= A\n"}, "content:\n  sources:\n"
    every, ours = ["docs", "help", "tests/a"], ["docs", "help"]

    def roots(files, git=()):
        with shop(dict(more, **files)) as top:
            for line in git:
                planted_git(top, *line)
            code, said, err = called("components", "--repo", top)
            same(code, 0, err)
            found = [one["root"] for one in said["components"]]
            same(sorted(found + [posixpath.dirname(path) for path in said["unused"]]), every)
            same(form(top, "tests/a/modules/ROOT/pages/b.adoc")["why"], None if "tests/a" in found else "unused")
            return found
    same(roots({}), every)
    for starts, wanted in (("start_paths: docs, help", ours), ("start_paths: [docs, help]", ours), ("start_path: docs", ["docs"]), ("start_paths: '{docs,help}'", ours), ("start_paths: '*'", ours),
                           ("start_paths: ['*', '!help']", ["docs"]), ("start_paths: '**'", ours), ("start_paths: tests/*, docs/", ["docs", "tests/a"]), ("start_paths: '@(docs|help)'", every),
                           ("start_path: [", every), ("branches: v1.0\n    start_path: docs", ["docs"]), ("start_path: elsewhere", every)):
        same(roots({"antora-playbook.yml": source + "  - url: .\n    " + starts + "\n"}), wanted, starts)
    # where the source is: by the playbook's folder, from where it runs, and by an address, this repository's own or another's
    for url, wanted in (("./..", ["docs"]), ("..", ["docs"]), ("~/elsewhere", every), ("./docs", every), ("https://git.example.com/org/shop.git", ["docs"]),
                        ("git@git.example.com:org/shop", ["docs"]), ("https://git.example.com/org/other.git", every)):
        said = roots({"build/site.yml": source + "  - url: %s\n    start_path: docs\n" % url}, [("remote", "add", "origin", "https://user:word@GIT.example.com/org/shop")])
        same(said, wanted, url)
    # a test with a playbook of its own, copied out before it is built, says what is a test's; beside a playbook of the site it says nothing more
    same(roots({"tests/site.yml": source + "  - url: .\n    start_path: a\n"}), ours)
    same(roots({"tests/site.yml": source + "  - url: .\n    start_path: a\n", "site.yml": source + "  - url: .\n    start_path: docs\n"}), ["docs"])
    # two playbooks go together; what is none, or is no playbook of a component, says nothing
    one = source + "  - url: .\n    start_path: %s\n"
    same(roots({"a.yml": one % "docs", "b.yaml": one % "help"}), ours)
    same(roots({"a.yml": "sources: x\n", "b.yml": "content:\n  sources: 3\n", "node_modules/x/site.yml": one % "docs"}), every)
    same(roots({"a.yml": one % "docs", "b.yml": "content:\n  sources: &all\n  - url: .\n"}), every)
    same(roots({"a.yml": one % "docs", ".gitignore": "a.yml\n"}), every)
    # the site's own playbook, by an address that is this repository's, as far as anybody can tell from a fork or behind another name of the host
    preview, site = {"preview.yml": one % "docs"}, source + "  - url: https://git.example.com/up/shop.git\n    start_paths: %s\n"
    for remote in ([], [("remote", "add", "origin", "git@git.example.com:me/shop.git")], [("remote", "add", "origin", "https://git.example.com/up/shop.git")]):
        same(roots(dict(preview, **{"site.yml": site % "docs, help"}), remote), ours, str(remote))
        same(roots({"site.yml": site % "help", "tests/site.yml": source + "  - url: .\n    start_path: a\n"}, remote[:1]), ours if not remote or "me" in remote[0][3] else ["help"])
    same(roots(dict(preview, **{"site.yml": site % "'@(help)'"})), every, "a form not known here, on a server that may be this one")
    same(roots(dict(preview, **{"site.yml": site % "elsewhere"})), ["docs"])
    # a playbook in JSON or TOML, and other files that hold its two words
    book = {"content": {"sources": [{"url": ".", "start_paths": ["docs", "help"]}]}}
    for name, text, wanted in (("site.json", json.dumps(book), ours), ("site.json", json.dumps({"content": {"sources": {}}}), ["docs"]),
                               ("site.json", "// the site\n{content: {sources: [{url: '.'}]}}\n", every), ("site.json", '{"content": {"sources": [3]}}', every),
                               ("de.json", '{"content": "Inhalt", "sources": "Quellen"}', ["docs"]), ("de.json", '{"content": {"sources": "Quellen"}}', ["docs"]),
                               ("de.json", '{"content": {"sources": "Quellen",}}', ["docs"]), ("x.map.json", '{"version": 3, "sources": ["a.js"], "content": "%s"}' % ("x" * 300000), ["docs"]),
                               ("x.json", json.dumps(dict(book, more="x" * 300000)), ["docs"]), ("deep.json", '{"content": %s, "sources": 1}' % ("[" * 100000), ["docs"]),
                               ("site.toml", '[[content.sources]]\nurl = "."\n', every), ("site.toml", '[content]\nbranches = "main"\nsources = [ { url = "." } ]\n', every),
                               ("site.toml", 'content.sources = [{url = "."}]\n', every), ("de.toml", '[content]\nother = "Inhalt"\nsources = "Quellen"\n', ["docs"]),
                               ("de.toml", '[content]\nother = "Inhalt"\n[sources]\nother = ["Quellen"]\n', ["docs"])):
        same(roots(dict(preview, **{name: text})), wanted, name + ": " + text[:60])
    with shop(dict(more, **{".x/h/antora.yml": "name: h\nversion: ~\n", "site.yml": source + "  - url: .\n    start_paths: [docs, '*/*']\n"})) as top:
        same(called("components", "--repo", top)[1]["unused"], [".x/h/antora.yml", "help/antora.yml"], "a `*` takes no folder that opens with a dot")


@case
def case_a_component_built_elsewhere():
    """One that no playbook here takes: a place in it is told as such, a Markdown one too, and what its folder holds is still read as a component's.
    One that the docs profile records is a component, and named under unused all the same."""
    base = {"site.yml": "content:\n  sources:\n  - url: .\n    start_path: docs\n", "help/partials/a.adoc": "Words.\n"}
    with shop(base) as top:
        same([one["root"] for one in called("components", "--repo", top)[1]["components"]], ["docs"])
        for path, wanted in (("help/pages/new.adoc", {"component": "help", "kind": "page", "published": None, "why": "unused", "suggest": None, "address": None}),
                             ("help/pages/new.md", {"component": "help", "kind": "page", "published": None, "why": "unused", "suggest": "help/pages/new.adoc", "address": None}),
                             ("help/pages/_new.adoc", {"component": "help", "kind": "page", "published": False, "why": "private-name", "suggest": None, "address": None}),
                             ("help/partials/new.adoc", {"component": "help", "kind": "partial", "published": False, "why": None, "suggest": None, "address": None}),
                             ("help/guide/new.md", dict.fromkeys(("component", "kind", "published", "why", "suggest", "address")))):
            found = form(top, path)
            same(dict(picked(found, *wanted), component=found["component"] and found["component"]["root"]), wanted, path)
        same(ids(checked(top, "= T\n\ninclude::partial$a.adoc[]\n\nSee xref:index.adoc[x], xref:gone.adoc[x] and xref:help::index.adoc[x].\n", path="help/pages/new.adoc")), ([], [("target-unseen", 5)]))
        same(ids(checked(top, "= T\n\nSee xref:help::index.adoc[x] and xref:help:index.adoc[x].\n")), ([("component-target", 3)], []), "one that another names")
        same(form(top, "docs/modules/ROOT/examples/x/a.adoc")["kind"], "example")
    # an example's own antora.yml below a component's examples/ takes nothing from that component
    with shop(dict(base, **{"docs/modules/ROOT/examples/x/antora.yml": "name: x\nversion: ~\n", "docs/modules/ROOT/examples/x/modules/ROOT/pages/a.adoc": "= A\n"})) as top:
        same(picked(form(top, "docs/modules/ROOT/examples/x/modules/ROOT/pages/a.adoc"), "kind", "why"), {"kind": "example", "why": None})
    profile = "schema_version: 1\nspaces:\n- key: help\n  content_root: %s\n  build: npx antora site.yml\n"
    for recorded in ("help", "help/", "./help/pages", "help/modules"):
        with shop(dict(base, **{".dev-workflows/docs-profile.yml": profile % recorded})) as top:
            said = called("components", "--repo", top)[1]
            same(([one["root"] for one in said["components"]], said["unused"]), (["docs", "help"], ["help/antora.yml"]), recorded)
            same(picked(form(top, "help/pages/new.adoc"), "published", "why"), {"published": True, "why": None}, recorded)
    for text, wanted in ((profile % "elsewhere", ["docs"]), ("spaces: &all\n- x\n", ["docs", "help"]), ("schema_version: 1\n", ["docs"])):
        with shop(dict(base, **{".dev-workflows/docs-profile.yml": text})) as top:
            same([one["root"] for one in called("components", "--repo", top)[1]["components"]], wanted, text)
    with shop(dict(base, **{"help/antora.yml": "\tname: x\n"})) as top:  # one that no playbook takes and nobody can read
        same((called("components", "--repo", top)[1]["unread"], form(top, "help/pages/new.md")["why"], form(top, "help/guide/new.md")["why"]), ([], "unread", None))
    with shop({"antora.yml": "name: top\nversion: ~\n", "modules/ROOT/pages/a.adoc": "= A\n", "site.yml": base["site.yml"]}) as top:
        same([form(top, path)["why"] for path in ("modules/ROOT/pages/new.md", "modules/ROOT/pages/new.adoc", "guide/new.md", "guide/new.adoc", "help/pages/new.md")],
             ["unused", "unused", None, "no-component", "unused"], "at the top")


@case
def case_root_is_top():
    base = {rel[len("docs/"):]: text for rel, text in SHOP.items() if rel.startswith("docs/")}
    with shop(base=base) as top:
        found = form(top, "./modules/ROOT/pages/new.adoc")
        same((found["path"], found["component"]["root"], found["component"]["nav"], found["images"]),
             ("modules/ROOT/pages/new.adoc", ".", ["modules/ROOT/menu.adoc"], "modules/ROOT/images"))
        same(form(top, "place.adoc")["suggest"], "modules/ROOT/pages/place.adoc")


@case
def case_nav_by_list():
    with shop({"docs/modules/ROOT/nav.adoc": "* xref:index.adoc[]\n"}) as top:
        same(picked(form(top, "docs/modules/ROOT/nav.adoc"), "kind", "published"), {"kind": "other", "published": False})
        same(picked(form(top, "docs/modules/ROOT/menu.adoc"), "kind", "module", "published", "why", "suggest"),
             {"kind": "nav", "module": "ROOT", "published": False, "why": None, "suggest": None})
    with shop({"docs/antora.yml": "name: shop\nversion: '2.1'\nnav:\n- modules/ROOT/menu.adoc # the first\n- more/nav.adoc\n"
                                  "- modules/ROOT/pages/listed.adoc\n"}) as top:
        same(form(top, "docs/index.adoc")["component"]["nav"],
             ["docs/modules/ROOT/menu.adoc", "docs/more/nav.adoc", "docs/modules/ROOT/pages/listed.adoc"])
        same(picked(form(top, "docs/modules/ROOT/pages/listed.adoc"), "kind", "published"), {"kind": "nav", "published": False},
             "a listed file is no page, wherever it lies")
    for text in ("name: shop\nversion: '2.1'\n", "name: shop\nnav:\nversion: '2.1'\n"):
        with shop({"docs/antora.yml": text}) as top:
            said = called("components", "--repo", top)[1]
            same((said["components"][0]["nav"], said["unread"]), (None, []))


@case
def case_older_folders():
    files = {"docs/modules/old/assets/images/a.png": "x", "docs/modules/old/pages/_partials/a.adoc": "x\n", "docs/modules/old/pages/a.adoc": "= A\n",
             "docs/modules/both/assets/images/a.png": "x", "docs/modules/both/images/b.png": "x"}
    with shop(files) as top:
        images = {module["name"]: module["images"] for module in called("components", "--repo", top)[1]["components"][0]["modules"]}
        same(images, {"ROOT": "docs/modules/ROOT/images", "both": "docs/modules/both/images", "old": "docs/modules/old/assets/images",
                      "reference": None})
        same(picked(form(top, "docs/modules/old/pages/_partials/a.adoc"), "kind", "target", "published", "why"),
             {"kind": "partial", "target": "partial$a.adoc", "published": False, "why": None})
        same(form(top, "docs/modules/old/pages/b.adoc")["images"], "docs/modules/old/assets/images")
        kinds = {"docs/modules/old/assets/images/a.png": ("image", "a.png"), "docs/modules/ROOT/images/x/b.png": ("image", "x/b.png"),
                 "docs/modules/ROOT/attachments/a.md": ("attachment", "attachment$a.md"),
                 "docs/modules/ROOT/examples/a.rb": ("example", "example$a.rb"), "docs/modules/ROOT/partials/a.adoc": ("partial", "partial$a.adoc")}
        for path, (kind, target) in kinds.items():
            same(picked(form(top, path), "kind", "target", "published", "why", "suggest"),
                 {"kind": kind, "target": target, "published": False, "why": None, "suggest": None}, path)


@case
def case_link():
    page = "docs/modules/ROOT/pages/a.adoc"
    with shop({"docs/antora.yml": ("real.yml",), "docs/real.yml": SHOP["docs/antora.yml"]}) as top:
        same(picked(form(top, page), "component", "published", "why"), {"component": None, "published": None, "why": "unread"})
        same(called("components", "--repo", top)[1]["unread"], [{"path": "docs/antora.yml", "why": "link"}])
        same(called("keep", "--repo", top, "--state", top + "-state", "--path", "docs/antora.yml")[1],
             {"kept": [], "absent": [], "refused": [{"path": "docs/antora.yml", "why": "link"}]})
    with shop({"docs/modules/ROOT/pages/linked": ("orders",), "more": ("docs",)}) as top:
        for path in ("docs/modules/ROOT/pages/linked/a.adoc", "more/modules/ROOT/pages/a.adoc", "docs/modules/ROOT/pages/linked"):
            same(picked(form(top, path), "component", "published", "why", "suggest"),
                 {"component": None, "published": None, "why": "unread", "suggest": None}, path)
            same(called("keep", "--repo", top, "--state", top + "-state", "--path", path)[1]["refused"], [{"path": path, "why": "link"}])
    with shop({"docs/modules/ROOT/images/form.png": None, "docs/modules/ROOT/image": "x"}) as top:
        os.symlink("../reference", os.path.join(top, "docs/modules/ROOT/images"))
        said = called("components", "--repo", top)[1]
        same((said["components"][0]["modules"][0]["images"], said["unread"]), (None, [{"path": "docs/modules/ROOT/images", "why": "link"}]))
        same(form(top, page)["images"], None, "no picture is put through a link")
    with tempfile.TemporaryDirectory() as place, shop() as top:  # a link above the top is the user's own
        os.symlink(top, os.path.join(place, "mine"))
        same(form(os.path.join(place, "mine"), page)["published"], True)


@case
def case_paths_that_leave():
    with tempfile.TemporaryDirectory(prefix="adoc-page-out-") as out:
        out = os.path.realpath(out)
        lay(out, {"nav.adoc": "* xref:a.adoc[]\n", "antora.yml": "name: out\n", "pages/a.adoc": "= Outside\n"})
        nav = "name: shop\nversion: '2.1'\nnav:\n- %s\n- modules/ROOT/menu.adoc\n"
        for entry in (os.path.join(out, "nav.adoc"), "../../x.adoc", "modules/../../../x.adoc", "leaves/nav.adoc", "leaving.adoc"):
            with shop({"docs/antora.yml": nav % entry, "docs/leaves": (out,), "docs/leaving.adoc": (os.path.join(out, "nav.adoc"),)}) as top:
                with watching() as opened:
                    code, said, _ = called("components", "--repo", top)
                same((code, said["components"][0]["nav"]), (0, ["docs/modules/ROOT/menu.adoc"]), entry)
                same(said["unread"], [{"path": "docs/antora.yml", "why": "outside", "key": "nav"}], entry)
                asked = [entry if entry.startswith("/") else "docs/" + entry]
                if entry.startswith("leaves"):
                    asked.append("docs/leaves/pages/a.adoc")
                if entry.startswith(".."):
                    asked += ["../x.adoc", "..", "docs/../../x.adoc", "docs/.git/../../../x.adoc"]
                for path in asked:
                    with watching() as more:
                        found = form(top, path)
                        kept = called("keep", "--repo", top, "--state", top + "-state", "--path=" + path)[1]
                    same(picked(found, "component", "published", "why", "suggest", "address"),
                         {"component": None, "published": None, "why": "outside", "suggest": None, "address": None}, path)
                    same(kept, {"kept": [], "absent": [], "refused": [{"path": path, "why": "outside"}]})
                    opened = opened + more
                strangers = [path for path in opened if path.startswith((out, top[:-len("repo")])) and not path.startswith((top + "/", top + "-state"))
                             and path != top]
                same(strangers, [], entry)
    with shop() as top:
        os.mkdir(os.path.join(top, "empty"))
        for folder in (top, os.path.join(top, "docs", "state"), os.path.join(top, ".git", "state"), os.path.join(top, "empty")):
            code, said, err = called("keep", "--repo", top, "--state", folder, "--path", "README.adoc")
            same((code, said, err), (2, None, "adoc-page: not run (the state folder lies in the repository)\n"))
        true(not os.path.exists(os.path.join(top, "docs", "state")) and not os.listdir(os.path.join(top, "empty")), "nothing was made there")


@case
def case_odd_paths():
    pages = "docs/modules/ROOT/pages/"
    names = ["Größe #1.adoc", "$(id).adoc", "a'b.adoc", "-rf.adoc", 'a"b.adoc', "a\nb.adoc", "a\\b.adoc", "\u202egnp.adoc"]
    with shop({pages + name: "= Odd\n\nWörter " + name + "\r\n" for name in names}) as top:
        said = called("form", "--repo", top, *("--path=" + pages + name for name in names))[1]
        same([(found["path"], found["target"], found["published"]) for found in said["paths"]], [(pages + name, name, True) for name in names])
        place = top + "-state"
        same(called("keep", "--repo", top, "--state", place, *("--path=" + pages + name for name in names))[1],
             {"kept": [pages + name for name in names], "absent": [], "refused": []})
        same([kept(state(place), pages + name) for name in names], [("= Odd\n\nWörter " + name + "\r\n").encode() for name in names])
        out = io.BytesIO()
        same(run(["form", "--repo", top, "--path=" + pages + names[-1], "--path=" + pages + names[5]], out, io.StringIO()), 0)
        true(out.getvalue().decode()[:-1].isprintable() and b"\\u202egnp.adoc" in out.getvalue(), "what is printed deceives no terminal")
        same([form(top, "-rf.adoc")["why"], form(top, "docs/-rf.adoc")["suggest"]], ["no-component", None], "-rf.adoc is there already")
        code, said, err = called("form", "--repo", top, "--path", "-rf.adoc")
        same((code, said, err.count("\n")), (2, None, 1))


@case
def case_what_components_passes_over():
    files = {"node_modules/x/antora.yml": "name: x\n", "site/node_modules/y/antora.yml": "name: y\n", "built/antora.yml": "name: built\n",
             ".gitignore": "built/\n"}
    with shop(files) as top:
        lay(top, {".git/antora.yml": "name: in-git\n"})
        same([found["name"] for found in called("components", "--repo", top)[1]["components"]], ["shop", "help"])
        same(form(top, "built/pages/a.adoc")["why"], "no-component")
        planted_git(top, "add", "-f", "docs", "built")
        os.unlink(os.path.join(top, "docs/antora.yml"))
        same([found["name"] for found in called("components", "--repo", top)[1]["components"]], ["built", "help"],
             "one git tracks counts where it stands, and one that is gone from the work tree does not")
    with shop(dict(files, **{".git/antora.yml": "name: in-git\n"}), git=False) as top:
        shutil.rmtree(os.path.join(top, ".git"))
        same([found["name"] for found in called("components", "--repo", top)[1]["components"]], ["built", "shop", "help"])
    with shop(git=False) as top:
        os.mkdir(os.path.join(top, ".git"))
        code, said, err = called("components", "--repo", top)
        same((code, said, err), (2, None, "adoc-page: not run (git could not list the repository's files)\n"),
             "a repository git cannot read is not one without git")
    for name in ("a b", "$(id)", "a/b", "'a;b'", "é", "..", "~", "''", "[a]"):
        with shop({"docs/antora.yml": "name: %s\nversion: '2.1'\n" % name}) as top:
            said = called("components", "--repo", top)[1]
            same((said["components"][0]["root"], said["components"][0]["name"]), ("docs", None), name)
            same([(row["path"], row["key"]) for row in said["unread"]], [("docs/antora.yml", "name")], name)


@case
def case_yaml_we_do_not_know():
    after = "version: '3'\nnav: [modules/ROOT/menu.adoc]\n"
    rows = {  # a text before the rest of antora.yml: the keys left unread
        "name: |\n  shop\n  version: 9\n": ["name"], "name: >-\n  shop\n": ["name"], "name:\tshop\n": ["name"], "name:\n\tshop\n": ["name"],
        "name: a\nname: shop\n": ["name"], "name: shop\n  more\n": ["name"], "name:\n  shop\n": ["name"], "name: a: b\n": ["name"],
        "name: 'a\n  b'\n": ["name"], 'name: "a\nversion: 9\nb"\n': ["name"], 'name: "a\\tb"\n': ["name"], "name: 'a' b\n": ["name"],
        "name: {a: b,\n  version: 9}\n": ["name"], "name: {a: b,\nversion: 9\n}\n": ["name"], "name: [a,\nb] # c\n": ["name"],
        "name: &a {b: c,\nversion: 9}\n": ["name"], "name: shop\u0007\n": ["name"], "name: *shop\n": ["name"], "? name\n: shop\n": ["name"],
        "<<: *base\n": ["name"], "name: shop\ntitle: |\n  version: 9\n\n  nav: x\n": [], "name: shop\nasciidoc:\n  attributes:\n    version: 9\n": [],
        "---\n# a comment\n\nname: 'shop' # it is\n": [], "\ufeffname: shop\n": [], "'name': shop\n": [], "title: it's {a [b\nname: shop\n": [],
        "name: shop\ntitle: 'It''s # one'\n": [], "asciidoc: {attributes: {a: 'b, c', d: [e, {f: g}]}}\nname: shop\n": [],
        "name: shop\nasciidoc: {\n  attributes: {a: \"}\", b: it's} # }\n}\n": [], "name: shop\r\ntitle: x\r\n": [],
    }
    for text, unread in rows.items():
        with shop({"docs/antora.yml": text + after}) as top:
            said = called("components", "--repo", top)[1]
            found = said["components"][0]
            same([row.get("key") for row in said["unread"]], unread, text)
            same((found["name"], found["version"]["value"], found["nav"]), (None if unread else "shop", "3", ["docs/modules/ROOT/menu.adoc"]), text)
    # what stands after a text nobody closes, or in a second document, is not known at all; nor is a list, a word or bytes
    for text in ('title: "a\nname: evil\n', "title: {a: b\nname: evil\n", "name: a\n---\nname: b\n", "- name: shop\n", "shop\n", "%YAML 1.2\n---\nname: a\n",
                 "[" * 100000, "a:\n" + "".join("%sb:\n" % (" " * at) for at in range(1, 30)) + " " * 40 + '"x\nname: evil\n', b"name: \xff\xfe\n", "name: shop\n" + "# x\n" * 200000):
        with shop({"docs/antora.yml": text}) as top:
            said = called("components", "--repo", top)[1]
            same(([found["root"] for found in said["components"]], [row["path"] for row in said["unread"]]), (["help"], ["docs/antora.yml"]), text[:40])
            same(form(top, "docs/modules/ROOT/pages/a.adoc")["why"], "unread", text[:40])
    for text, nav in (("nav: modules/ROOT/menu.adoc\n", None), ("nav:\n  modules/ROOT/menu.adoc\n", None), ("nav: [a.adoc, {b: c}]\n", ["docs/a.adoc"]),
                      ("nav:\n\t- a.adoc\n", None), ("nav:\n  - a.adoc\n - b.adoc\n", None), ("nav:\n- a.adoc\n  more\n- b.adoc\n", ["docs/b.adoc"]),
                      ("nav: [./a.adoc, b.md, c.adoc]\n", ["docs/c.adoc"])):
        with shop({"docs/antora.yml": "name: shop\nversion: '3'\n" + text}) as top:
            said = called("components", "--repo", top)[1]
            same(said["components"][0]["nav"], nav, text)
            same({row["key"] for row in said["unread"]}, {"nav"}, text)


PLAYBOOK = """# Built by check-sample.py
site:
  title: Sample site
content:
  sources:
  - url: .
    branches: HEAD
    start_path: site
  - url: .
    branches: HEAD
    start_path: site-flat
ui:
  bundle:
    url: ./ui
"""


@case
def case_crafted_files():
    """A file made to be slow costs a bounded time, whatever is said of it."""
    long = 250 * 1024
    texts = ["name: a" + " " * long + "b\n", "a" + "  a" * (long // 3) + "\n", "name: " + "'" * long + "\n", "name: [" + "'," * (long // 2) + "\n",
             "name: " + "& " * (long // 2) + "\n", "name: " + "[" * long + "\n", "name: [" + "a, " * (long // 3) + "]\n", "name: " + "1" * long + "\n",
             "nav:\n" + "- a\n" * (long // 4), "nav:\n- " + "a/" * (long // 2) + "a.adoc\n", "name: {" + "a: {" * (long // 4) + "\n",
             "- " * (long // 2) + "\n", "\n" * long, "a:\n" + " " * long + "b: c\n", 'name: "' + "\\" * long + "\n", "x: |\n" + "  y\n" * (long // 4)]
    start = time.monotonic()
    with shop() as top:
        for text in texts:
            lay(top, {"docs/antora.yml": text})
            code, said, _ = called("components", "--repo", top)
            true(code == 0 and len(json.dumps(said)) < 200000, "%r: exit %d, %d characters printed" % (text[:20], code, len(json.dumps(said))))
    with tempfile.TemporaryDirectory(prefix="adoc-page-") as place:
        for text in ("content:\n  sources:\n  - url: a" + " " * long + "b\n    branches: a" + " " * (long // 2) + "b\n", "content:\n  sources:\n  - branches: '" + "{," * (long // 3) + "'\n",
                     "ui: {bundle: {url: https://" + "@" * (long // 2) + "}}\n", "content: {sources: [{url: '" + "a::" * (long // 4) + "'}]}\n"):
            lay(place, {"playbook.yml": text[:YAML_CAP - 1] + "\n"})
            code, said, _ = called("playbook", "--file", os.path.join(place, "playbook.yml"))
            true(code == 0 and len(json.dumps(said)) < 200000, "%r: exit %d, %d characters printed" % (text[:40], code, len(json.dumps(said))))
    true(time.monotonic() - start < 60, "%d seconds" % (time.monotonic() - start))


@case
def case_one_redaction_rule():
    core = os.path.join(HERE, "..", "..", "workflows-core", "scripts", "specs-git.py")
    rows = {"https://u:p@example.com/a.git": "https://example.com/a.git", "https://example.com/a?token=x#y": "https://example.com/a",
            "https://u:p/w@example.com/a": "https://example.com/a", "ssh://git@example.com/a": "ssh://example.com/a", "git@example.com:a/b.git": "example.com:a/b.git",
            "u:p@example.com:a": "example.com:a", "./a@b": "./a@b", "../docs": "../docs", ".": ".", "https://example.com/a?x=u@p": "https://"}
    same({url: _shown(url) for url in rows}, rows)
    if not os.path.isfile(core):
        print("     case_one_redaction_rule: the copies compared: not run (workflows-core does not stand beside this plugin)")
        return
    rule = re.compile(r"^def redact_url\(url\):\n(?:(?:    .*)?\n)+?(?=\n\n)", re.M)
    with open(core, encoding="utf-8") as theirs, open(os.path.abspath(__file__), encoding="utf-8") as ours:
        same(rule.search(ours.read()).group(), rule.search(theirs.read()).group(), "the one redaction rule")


@case
def case_playbook():
    def read(text):
        with tempfile.TemporaryDirectory(prefix="adoc-page-") as place:
            lay(place, {"playbook.yml": text})
            code, said, _ = called("playbook", "--file", os.path.join(place, "playbook.yml"))
            same(code, 0, text)
            return said
    nothing = {"failure_level": None, "output_dir": None, "extension_style": None, "latest_segment": None, "sources": None,
               "extensions": False, "remote": [], "unread": []}
    sources = [{"url": ".", "branches": ["HEAD"], "start_paths": [path], "worktrees": None} for path in ("site", "site-flat")]
    same(read(PLAYBOOK), dict(nothing, sources=sources))
    same(read("site:\n  title: x\n"), nothing)
    said = read("""content:
  branches: main
  worktrees: false
  sources:
    - url: https://user:token@example.com/shop.git?private_token=x
      branches: [main, v*]
      start_paths: docs, more/{a,b}
    - url: git@example.com:shop/docs.git
      branches: v{1..3}, next
      worktrees: ['*', /.]
    - url: ./../docs
      tags: v1
      start_paths: [a, b]
runtime:
  fetch: true
  log:
    failure_level: warn
    level: info
output:
  dir: build/out
urls:
  html_extension_style: indexify
  latest_version_segment: latest
antora:
  extensions:
  - require: ./lib/x.js
    enabled: false
ui:
  bundle:
    url: https://ui:secret@example.com/ui.zip
""")
    same(said, {"failure_level": "warn", "output_dir": "build/out", "extension_style": "indexify", "latest_segment": "latest",
                "sources": [{"url": "https://example.com/shop.git", "branches": ["main", "v*"], "start_paths": ["docs", "more/{a,b}"], "worktrees": False},
                            {"url": "example.com:shop/docs.git", "branches": ["v{1..3}", "next"], "start_paths": None, "worktrees": ["*", "/."]},
                            {"url": "./../docs", "branches": ["main"], "start_paths": ["a", "b"], "worktrees": False}],
                "extensions": True, "remote": ["https://example.com/shop.git", "example.com:shop/docs.git", "https://example.com/ui.zip"], "unread": []})
    said = read("content:\n  sources:\n  - url: .\n    branches: &b main\n  - &x\n    url: y\noutput: {dir: >-\n  x}\nruntime:\n\tlog: x\nurls: *u\n")
    same(said, dict(nothing, sources=[{"url": ".", "branches": None, "start_paths": None, "worktrees": None}, dict.fromkeys(("url", "branches", "start_paths", "worktrees"))],
                    unread=["failure_level", "output_dir", "extension_style", "latest_segment", "sources[0].branches", "sources[1]"]))
    same(read("content:\n  sources:\n  - url: &x y\n  - branches: main\nui: !x\n  bundle: y\n"),
         dict(nothing, sources=[dict.fromkeys(("url", "branches", "start_paths", "worktrees")),
                                {"url": None, "branches": ["main"], "start_paths": None, "worktrees": None}], unread=["sources[0].url", "remote"]))
    for url in ("https://bob:s3cr3t%40example.com/x.git", "//bob:s3cr3t@example.com/x.git"):  # an @ mistyped, no scheme: Antora stops on both
        said = read("content:\n  sources:\n  - url: %s\nui:\n  bundle:\n    url: %s\n" % (url, url))
        kept = url.partition("//")[0] + "//example.com/x.git"
        same((said["sources"][0]["url"], said["remote"]), (kept, [kept]), url)
    same(read("output:\n  destinations:\n  - provider: archive\n")["unread"], ["output_dir"], "the site goes elsewhere")
    same(read("antora:\n  extensions: &e\n  - x\n"), dict(nothing, extensions=True, unread=["extensions"]))
    same(read("asciidoc:\n  extensions: [./x.js]\n")["extensions"], True, "JavaScript the playbook names")
    with tempfile.TemporaryDirectory(prefix="adoc-page-") as place:
        lay(place, {"real.yml": PLAYBOOK, "linked.yml": ("real.yml",)})
        for name in ("linked.yml", "none.yml", ""):
            code, said, err = called("playbook", "--file", os.path.join(place, name))
            same((code, said, err), (2, None, "adoc-page: not run (the playbook could not be read)\n"), name)


@case
def case_address():
    ROWS = {"docs/modules/ROOT/pages/orders/place.adoc": ("shop/2.1/orders/place.html", "shop/2.1/orders/place/", "shop/2.1/orders/place"),
            "docs/modules/ROOT/pages/index.adoc": ("shop/2.1/index.html", "shop/2.1/", "shop/2.1/"),
            "docs/modules/reference/pages/limits.adoc": ("shop/2.1/reference/limits.html", "shop/2.1/reference/limits/", "shop/2.1/reference/limits"),
            "help/pages/a.adoc": ("help/a.html", "help/a/", "help/a")}
    with shop({"site.yml": PLAYBOOK, "indexify.yml": PLAYBOOK + "urls:\n  html_extension_style: indexify\n",
               "drop.yml": PLAYBOOK + "urls: {html_extension_style: drop}\n", "latest.yml": PLAYBOOK + "urls:\n  latest_version_segment: ''\n",
               "tag.yml": PLAYBOOK + "urls:\n  html_extension_style: !x drop\n", "odd.yml": PLAYBOOK + "urls:\n  html_extension_style: other\n",
               "more.yml": PLAYBOOK + "antora:\n  extensions: [./x.js]\n", "early.yml": PLAYBOOK + "urls: {latest_prerelease_version_segment: next}\n",
               "linked.yml": ("site.yml",)}) as top:
        for path, addresses in ROWS.items():
            same(form(top, path)["address"], {"path": addresses[0], "certain": False}, path)
            for name, address in zip(("site.yml", "indexify.yml", "drop.yml"), addresses):
                same(form(top, path, name)["address"], {"path": address, "certain": True}, "%s, %s" % (path, name))
                same(form(top, path, os.path.join(top, name))["address"], {"path": address, "certain": True}, "%s, %s" % (path, name))
            for name in ("latest.yml", "tag.yml", "odd.yml", "more.yml", "early.yml", "linked.yml", "none.yml"):
                same(form(top, path, name)["address"], {"path": addresses[0], "certain": False}, name)
        code, said, _ = called("form", "--repo", top, "--playbook", "site.yml", "--path", "help/pages/a.adoc")
        same((code, said["paths"][0]["address"]), (0, {"path": "help/a.html", "certain": True}))
    for text, address in (("name: ROOT\nversion: ~\n", "a.html"), ("name: shop\nversion: master\n", "shop/a.html"), ("name: shop\n", None),
                          ("name: shop\nversion: true\n", None), ("version: '1'\n", None)):
        with shop({"help/antora.yml": text}) as top:
            found = form(top, "help/pages/a.adoc")
            same((found["published"], found["address"] and found["address"]["path"]), (True, address), text)


ANSWERS = os.path.join(HERE, "..", "..", "..", "scripts", "antora", "answers.json")


def literally(place, text):
    """(the exit code, the form or the refusal) of literal."""
    with tempfile.TemporaryDirectory(prefix="adoc-page-") as folder:
        lay(folder, {"text": text + "\n"})
        code, said, _ = called("literal", "--as", place, "--from", os.path.join(folder, "text"))
        return code, said["text" if code == 0 else "refused"]


@case
def case_literal():
    links = ("link-text", "web-text", "nav-text")
    both, all_places = '*x* a]b {name}=1, "y"', links + ("alt", "description")
    for place in all_places + ("line", "cell"):
        for text in ("Orders", "Add 2 items"):  # the newline the file ends in is no part of it
            same(literally(place, text), (0, text), place)
    rows = {
        "line": {"{name} & *go*": "pass:c[{name} & *go*]", "a]b": "pass:c[a\\]b]", "Open it, then send; is it so? Yes!": None, "It is done.": None,
                 "Größe 12": None, "a.b": None, "a  b": "pass:c[a  b]", " a": "pass:c[ a]", "it's": "pass:c[it's]", "Größe_1": None, "a_": "pass:c[a_]", "a__b":
                 "pass:c[a__b]", "C:\\": "pass:c[C:]{backslash}", "\\\\": "{backslash}{backslash}", "a;;": "pass:c[a;;]", "a;": "pass:c[a;]", "1.": "pass:c[1.]",
                 "a.": "pass:c[a.]", "10. a": "pass:c[10. a]", "No. 1. a": None, "(a": "pass:c[(a]", "a (b": "pass:c[a (b]", "a) b (c": "pass:c[a) b (c]",
                 "a ((b))": "pass:c[a ((b))]", "a (R)": "pass:c[a (R)]", "R": "pass:c[R]", "RD": None, "R&D": "pass:c[R&D]", "a&lt; b": "pass:c[a&lt; b]", "a&b c; d": None,
                 "a &": "pass:c[a &]", "a: b": None, "A: b": "pass:c[A: b]", "a:1": "pass:c[a:1]", "1:1": None, "a//b": "pass:c[a//b]", "/": "pass:c[/]", "$$1": "pass:c[$$1]",
                 "a$": "pass:c[a$]", "a = b": None, "a == b": "pass:c[a == b]", "<a> <b": "pass:c[<a> <b]", "<1> a": "pass:c[<1> a]",
                 "a > b": "pass:c[a > b]", "=a": "pass:c[=a]", "a\"b": "pass:c[a\"b]", "say \"a.\" b": None, "\"a.\"": "pass:c[\"a.\"]",
                 "\"a\"": "pass:c[\"a\"]", "a \"b": "pass:c[a \"b]", "a \"b\" \"c d": "pass:c[a \"b\" \"c d]", "5\" a": None, "•": "pass:c[•]", "a\u00a0b": "pass:c[a\u00a0b]",
                 "a:: b;; c": "pass:c[a:]pass:c[: b;]pass:c[; c]", "a::::\tb": "pass:c[a:]pass:c[:]pass:c[:]pass:c[:\tb]"},
        # what line gives, each bar in it then behind a backslash; with a bar right behind it, or behind the `*` of a bold text, a letter or
        # a number that ends a cell can be its style or how often it stands there
        "cell": {"a|b": "pass:c[a\\|b]", "a | b {name}": "pass:c[a \\| b {name}]", "a \\| *b*": "pass:c[a \\\\| *b*]", "a:: b": "pass:c[a:]pass:c[: b]",
                 "C:\\": "pass:c[C:]{backslash}", "a]b": "pass:c[a\\]b]", "Add item 2": "pass:c[Add item 2]", "m": "pass:c[m]", "Size M": None,
                 "Size mm": None, "a 2.": "pass:c[a 2.]", "a .5": "pass:c[a .5]", "2": None, "a 1.2.3": None, "a 2.0+b": "pass:c[a 2.0+b]", "2+b": "pass:c[2+b]", "x2+b": None},
        "alt": {"Orders, open=yes": '"Orders, open=yes"', "'a' b": '"\'a\' b"', ' "a"': '" \\"a\\""', "a]b": None, "{counter:x} {set:a:b} {a b} {name}":
                "&#123;counter:x} &#123;set:a:b} {a b} \\{name}", "it's -- (C) *go*": "it\\'s \\-- \\(C) *go*", "&amp; & \\-- \\x": "\\&amp; & \\\\-- \\x", "C:\\temp\\": None,
                '"a"=\\"b': '"\\"a\\"=\\\\"b"', "a--b <-> c...": "a\\--b \\<\\-> c\\...", "'a' 1'2 a --b a---b": "\"'a' 1'2 a --b a---b\"", " a": '" a"',
                # where a backslash would show, or the text's own be lost
                "a\\--b a\\'b a-\\'b _'b я--b я'b {я} \\{a\\}": "a&#92;--b a&#92;'b a-\\'b _'b я&#45;&#45;b я&#39;b &#123;я} &#92;&#123;a\\}",
                "\\\\{server}\\share C:\\\\\\{a}": "&#92;&#92;&#123;server}\\share C:&#92;&#92;&#92;&#123;a}"},
        "description": {"a=b, \"c\"": None, "{a} = 1": "\\{a} = 1", "a]b": None, "it's *go* -- a::b...": None, "C:\\temp\\": "pass:c[C:\\temp\\]", "C++": "pass:c[C++]",
                        "a [b]": "pass:c[a [b]]"},
    }
    for place in links:
        rows[place] = {"{name}, \"a\"": "\\{name}, \"a\"", "say \"a.\"": "pass:c[say \"a.\"]", "say \"a.\" b": None, "a \"b": "pass:c[a \"b]", "{name}=1": '"\\{name}=1"', '"a"=b': 'pass:c["a"=b]', "{-x}": "pass:c[{-x}]",
                       "a]b": "pass:c[a\\]b]", "a=b^": "pass:c[a=b^]", "*go*": "pass:c[*go*]", "a\\b]": "pass:c[a\\b\\]]",
                       "/a/{b}.c": "/a/\\{b}.c", "{a}+b+{c}": "pass:c[{a}+b+{c}]", ".env": None, "1. a": None, "a:": "pass:c[a:]", "A: b": None, "a: {b}=1": '"a: \\{b}=1"'}
        for text in ("C:\\temp\\", "a=\\"):
            same(literally(place, text)[0], 3, place)
    for place, texts in rows.items():
        for text, wanted in texts.items():
            same(literally(place, text), (0, text if wanted is None else wanted), "%s: %s" % (place, text))
    for place, text in (("alt", "a, b\\"), ("link-text", "[a]$$"), ("nav-text", "[a]++")):
        same(literally(place, text)[0], 3, "%s: %s" % (place, text))
    for text in ("", "a\nb", "a\x1b[1mb", "a\rb"):
        for place in ("line", "alt", "description", "link-text"):
            same(literally(place, text)[0], 3, "%s: %r" % (place, text))
    if not os.path.isfile(ANSWERS):
        print("     case_literal: answers.json: not run (this script stands outside its repository)")
        return
    with open(ANSWERS, encoding="utf-8") as fh:
        answers = {name: answer.get("form") for name, answer in json.load(fh).items()}
    seen = 0
    for text, found in answers["p8-signs"].items():
        bare = found == text  # the one form of every place, where the answer names none
        for place, wanted in (found if isinstance(found, dict) else dict.fromkeys(("line", "cell") + links + ("description",) * bare, found)).items():
            seen += 1
            same(literally(place, text), (0, wanted), "p8-signs, %s: %s" % (place, text))
    same(seen > 300, True, seen)
    same(literally("line", "C:\\temp\\"), (0, answers["p1-backslash"]))
    same(literally("line", "{name} & *Add* <<x>> a_b_c <b>"), (0, answers["p1-line"]))
    seen = 0
    for name, text in (("p1-places", "{name}"), ("p2-comma", "Orders, open"), ("p2-equals", "a=b"), ("p2-quote", 'say "hi" now'), ("p2-all", both),
                       ("p2-caret", "2^")):
        for place, wanted in (answers[name].get(text) or answers[name]).items():
            seen += 1
            same(literally(place, text), (0, wanted) if wanted is not None else (3, literally(place, text)[1]), "%s, %s" % (name, place))
    same(seen, 5 + 4 + 4 + 4 + 5 + 1)
    for text in ("Orders, open", "a=b", 'say "hi"', '"Send" button'):
        same(literally("alt", text), (0, answers["p2-alt"][text]))


@case
def case_lines_written():
    old = ["= A", "", "One.", "", "Two.", "", "Three."]
    same(lines_written(None, old), set(range(1, 8)))
    same(lines_written(old, old), set())
    same(lines_written([], old), set(range(1, 8)))
    same(lines_written(old, []), set())
    same(lines_written(old, old[:4] + ["New.", ""] + old[4:]) - {4, 6}, {5}, "one paragraph more")
    same(len(lines_written(old, old[:4] + ["New.", ""] + old[4:])), 2)
    same(lines_written(old, old + ["", "New."]), {8, 9})
    two = ["a", "", "----", "x", "----", "", "z"]
    same(lines_written(two, two[:2] + ["----", "y", "----", ""] + two[2:]), {3, 4, 5, 6}, "a block before a block is the run's from its first line on")
    same(lines_written(two[:2] + ["----", "y", "----", ""] + two[2:], two), set())
    same(lines_written(list("abcdef"), list("bcadef")), {3}, "a line moved")
    same(lines_written(old, [line + "\r" for line in old]), set(), "CRLF against LF")
    same(lines_written(["a\r\n", "b\r\n"], ["a\n", "x\n", "b"]), {2})
    same(lines_written(["a", "b"], ["b", "a"]) in ({1}, {2}), True)
    many = ["%d" % (at % 7) for at in range(6000)]
    start = time.monotonic()
    same(lines_written(many, many[:3000] + ["new"] + many[3000:]), {3001})
    odd = lines_written([str(at * 7919 % 101) for at in range(40000)], [str(at * 104729 % 103) for at in range(40000)])
    true(0 < len(odd) < 40000 and time.monotonic() - start < 60, "two texts of 40,000 lines with little in common take a bounded time")


@case
def case_keep():
    with shop() as top:
        place = top + "-state"
        read = lambda *paths: called("keep", "--repo", top, "--state", place, *("--path=" + path for path in paths))
        same(read("README.adoc", "docs/new.adoc", "docs"),
             (0, {"kept": ["README.adoc"], "absent": ["docs/new.adoc"], "refused": [{"path": "docs", "why": "not-a-file"}]}, ""))
        lay(top, {"README.adoc": "= Another\n", "docs/new.adoc": "= New\n"})
        same(read("./README.adoc", "docs//new.adoc", "guide/a.md"), (0, {"kept": ["README.adoc", "guide/a.md"], "absent": ["docs/new.adoc"], "refused": []}, ""))
        same([kept(state(place), path) for path in ("README.adoc", "docs/new.adoc", "guide/a.md")],
             [SHOP["README.adoc"].encode(), None, SHOP["guide/a.md"].encode()], "the first copy stays")
        same(sorted(state(place)["files"]), ["README.adoc", "docs/new.adoc", "guide/a.md"])
        with shop() as other:
            same(called("keep", "--repo", other, "--state", place, "--path", "README.adoc")[0], 2, "another repository's state")
        lay(top + "-mine", {"note.txt": "mine\n"})
        code, _, err = called("keep", "--repo", top, "--state", top + "-mine", "--path", "README.adoc")
        same((code, os.listdir(top + "-mine"), err), (2, ["note.txt"], "adoc-page: not run (the state folder is not one this script made)\n"))
        many = ["many/%d.adoc" % at for at in range(40)]
        lay(top, {path: path + "\n" for path in many})
        script = [sys.executable, "-I", "-B", os.path.abspath(__file__), "keep", "--repo", top, "--state", top + "-both"]
        for _ in range(3):
            shutil.rmtree(top + "-both", ignore_errors=True)
            calls = [subprocess.Popen(script + ["--path=" + path for path in many[at::4]], stdout=subprocess.PIPE) for at in range(4)]
            said = [json.loads(one.communicate(timeout=60)[0])["kept"] for one in calls]
            same([len(one) for one in said], [10] * 4)
            held = state(top + "-both")
            same([kept(held, path) for path in many], [(path + "\n").encode() for path in many], "calls made at one time lose no copy")
        with _alone(top + "-both"):
            calls = [subprocess.Popen(script + ["--path=README.adoc"], stdout=subprocess.DEVNULL),
                     subprocess.Popen([one if one != "keep" else "built" for one in script] + ["--site=x", "--before", "--path=README.adoc"], stdout=subprocess.DEVNULL)]
            for one in calls:
                try:
                    raise Failed("%r did not wait for the call before it: exit %d" % (one.args[4], one.wait(timeout=3)))
                except subprocess.TimeoutExpired:
                    pass
        same([one.wait(timeout=60) for one in calls], [0, 0])
        for broken in ("", "{", "[]", '{"files": 3}', '{"adoc-page": 1, "top": 3, "files": {}, "proofs": []}'):
            lay(place, {"state.json": broken})
            same(called("keep", "--repo", top, "--state", place, "--path", "README.adoc")[0], 2, broken)


# --- the page check

TRAPS = {  # each failing row's page, the text scripts/antora/traps/<id>.adoc holds, and the line it is on
    "html-comment": ("= A trap\n\nWords.\n\n<!-- TODO: add the screenshot here -->\n", 5),
    "markdown-link": ("= A trap\n\nSee [Cancel an order](orders/cancel.md).\n", 3),
    "markdown-image": ("= A trap\n\n![The empty form](images/form.png)\n", 3),
    "markdown-table": ("= A trap\n\n| Order | State |\n|---|---|\n| 1 | open |\n", 4),
    "open-block": ("= A trap\n\nWords.\n\n----\nshop orders\n", 5),
    "indented-block": ("= A trap\n\n. Open *Orders*.\n\n    Wait for the *list* to load.\n\n. Select *Send*.\n", 5),
    "comment-in-list": ("= A trap\n\n. Open *Orders*.\n\n// TODO: add the screenshot here\n. Select *Send*.\n", 5),
    "section-text": ("= A trap\n\nSee xref:reference:limits.adoc#quotas[].\n", 3),
    "section-id": ("= A trap\n\nSee xref:orders/cancel.adoc#nowhere[how to cancel].\n", 3),
    "bracket-text": ("= A trap\n\nSee xref:orders/cancel.adoc[Orders, open=yes].\n", 3),
    "header-text": ("= A trap\nThis text stands directly under the title.\n\nWords.\n", 2),
    "joined-block": ("= A trap\n\nWords.\n== Heading\n", 4),
    "row-bar": ("= A trap\n\n|===\n| Order | State\n\n| 1 | open |\n| 2 | sent\n|===\n", 6),
    "header-setting": ("= A trap\n\n:description: What it is.\n\nWords.\n", 3),
    "description-pass": ("= A trap\n:description: Call pass:c[{name}] now.\n\nWords.\n", 2),
    "component-target": ("= A trap\n\nSee xref:help:index.adoc[the help].\n", 3),
    "sample-pass": ("= A trap\n\n----\npass:c[{name}]\n----\n", 4),
    "raw-passthrough": ("= A trap\n\nWords +++<b>raw</b>+++.\n", 3),
    "frontmatter": ("---\ntitle: A trap\n---\n\nWords.\n", 1),
    "html-tag": ("= A trap\n\nWords and<br>more.\n", 3),
    "include-ring": ("= A trap\n\nWords.\n\ninclude::partial$loop.adoc[]\n", 5),
    "page-link": ("= A trap\n\nSee link:orders/cancel.adoc[how to cancel].\n", 3),
}
LOOP = "Again.\n\ninclude::partial$loop.adoc[]\n"  # what the trap of include-ring takes in
LOOPED = {"docs/modules/ROOT/partials/loop.adoc": LOOP}
TRAP_FILES = os.path.join(HERE, "..", "..", "..", "scripts", "antora", "traps")
PAGE = "docs/modules/ROOT/pages/try.adoc"


def checked(top, text, old=None, path=PAGE, keep_it=True):
    """The answer of check for a page that holds text, and held old when it was kept: None for a page of the run's own."""
    place = tempfile.mkdtemp(prefix="adoc-page-state-")
    try:
        lay(top, {path: old})
        same(called("keep", "--repo", top, "--state", place, "--path", path if keep_it else "docs/other.adoc")[0], 0)
        lay(top, {path: text})
        code, said, err = called("check", "--repo", top, "--state", place, "--path", path)
        true(code in (0, 3), err)
        page = said["pages"][0]
        same((page["path"], page["kept"], code), (path, keep_it, 3 if page["failed"] else 0))
        for row in page["failed"] + page["reported"]:
            same(list(row), ["row", "line", "text", "fix", "old"])
            true(row["fix"] and len(row["text"]) <= 200, row)
        return page
    finally:
        shutil.rmtree(place)


def ids(page):
    """([(id, line)] failed, the same reported)"""
    return tuple([(row["row"], row["line"]) for row in page[key]] for key in ("failed", "reported"))


@case
def case_each_row_fails():
    with shop(LOOPED) as top:
        for name, (text, line) in TRAPS.items():
            page = checked(top, text)
            same(ids(page), ([(name, line)], []), name)
            same((page["failed"][0]["text"], page["failed"][0]["old"]), (text.split("\n")[line - 1], False))
        same(set(TRAPS), set(FAILING), "a trap for each")
        more = {  # further forms of a row: (the text under a title and a blank line, the rows and their lines)
            "Words [a](b.md) and [c](#d).": [("markdown-link", 3)] * 2,
            "See [`x`](https://example.com/a_(b) \"title\").": [("markdown-link", 3)],
            "Words **[a](b.md)** and _[a](b.md)_.": [("markdown-link", 3)] * 2,
            "a | b\n--- | :---:\n1 | 2": [("markdown-table", 4)],
            "<!-- one\ntwo -->\n\nWords.": [("html-comment", 3)],
            "Words pass:[<b>] pass:q[<b>x</b>], pass:a[{x}] and +++<b>+++.": [("raw-passthrough", 3)] * 4,
            ". Step\n   ```bash\n   shop orders\n   ```\n. Next": [("joined-block", 4)], "Words.\n  ```\n  x\n  ```": [("joined-block", 4)],
            "xref:orders/cancel[x]": [("section-id", 3)], "link:orders/cancel.adoc#x[y] and link:../a.adoc[z]": [("page-link", 3)] * 2,
            "image::form.png[Orders, open=yes]": [("bracket-text", 3)], "https://example.com[Orders, open=yes,role=x]": [("bracket-text", 3)],
            "https://example.com[a = b, 1]": [("bracket-text", 3)], "https://example.com[Set a=b, 1]": [("bracket-text", 3)],
            "`pass:[<b>]`": [("raw-passthrough", 3)],  # one works inside backquotes too
            "[pass]\n<b>x</b>": [("raw-passthrough", 4)],
            "++++\n<b>x</b>\n++++": [("raw-passthrough", 3)],
            ":x: pass:[<b>]\n\nWords.": [("raw-passthrough", 3)],
            "Words.\n* Item": [("joined-block", 4)], "Words.\n1. Item": [("joined-block", 4)], "Words.\nNOTE: x": [("joined-block", 4)],
            "Words.\nimage::form.png[x]": [("joined-block", 4)], "* Item\nTIP: x": [("joined-block", 4)], "* Item\nimage::form.png[x]": [("joined-block", 4)],
            "NOTE: You need:\n* x": [("joined-block", 4)], "Words.\n// a note\n== Heading": [("joined-block", 5)], ". Step\n== Heading": [("joined-block", 4)],
            "[source,bash]\n----\nx pass:c[y]\n----": [("sample-pass", 5)], "[source]\npass:c[x]": [("sample-pass", 4)], "....\npass:c[x]\n....": [("sample-pass", 4)],
            "```json\npass:c[x]\n```": [("sample-pass", 4)],
            ". Step.\n+\n// TODO: x\n----\ny\n----\n. Next.": [("comment-in-list", 5)],
            ". Step.\n+\n// TODO: x\n[source,bash]\n----\ny\n----\n. Next.": [("comment-in-list", 5)],
            ". Step.\n+\n----\ny\n----\n\n// TODO: x\n. Next.": [("comment-in-list", 9)],
            "* a\n* b\n\n// TODO: x\n// TODO: y\n\n* c": [("comment-in-list", 6)],
            ". Step.\n\n   Select *Orders* > *New order*.": [("indented-block", 5)], ". Step.\n\n   > **Note:** An order cannot be changed.": [("indented-block", 5)],
            ". Step.\n\n   Enter the $ sign and the *price*.": [("indented-block", 5)], ". Step.\n\n   Select File > Open and wait.": [("indented-block", 5)],
            "- Step.\n\n  More of it.": [("indented-block", 5)], ". Step.\n\n    ```bash\n    x\n    ```": [("indented-block", 5)],
            "|===\n| a | b |\n\n| 1 | 2 |\n| 3 | 4 |\n|===": [("row-bar", 4)], "|===\n| a | b |\n\n| 1 | 2\n| 3 | 4\n|===": [("row-bar", 4)],
            "=====\n====\nx\n=====": [("open-block", 4)], "|===\n| a": [("open-block", 3)], "--\nWords.": [("open-block", 3)],
            "https://example.com[a=b]": [("bracket-text", 3)], "link:x.html[A == B]": [("bracket-text", 3)], "xref:orders/cancel.adoc[\"Send\" x=1]": [("bracket-text", 3)],
            "xref:orders/cancel.adoc[a=b,window=_blank]": [("bracket-text", 3)], "xref:orders/cancel.adoc[Orders, open,window=_blank]": [("bracket-text", 3)],
            "image::form.png[Orders, open]": [("bracket-text", 3)], "image::form.png[a=b]": [("bracket-text", 3)], "image::form.png[\"Send\" button]": [("bracket-text", 3)],
            "image::form.png[pass:c[a, b]]": [("bracket-text", 3)], "image::form.png[pass:c[the form]]": [("bracket-text", 3)],
            "Words image:form.png[Orders, open] words.": [("bracket-text", 3)], "* xref:orders/cancel.adoc[Orders, a=b]": [("bracket-text", 3)],
            "|===\n| <!-- x --> | [a](b)\n|===": [("html-comment", 4), ("markdown-link", 4)],
            "|===\na| Words.\n* Item\n|===": [("joined-block", 5)],
            "xref:reference:limits.adoc#quotas[window=_blank]": [("section-text", 3)], "<<reference:limits.adoc#quotas>>": [("section-text", 3)],
            "xref:reference:limits.adoc#_quota[x]": [("section-id", 3)], "<<_no_such,x>>": [("section-id", 3)], "xref:own[x]": [("section-id", 3)],
            ":page-x: 1\n\nWords.": [("header-setting", 3)], "Words.\n\n:keywords: a": [("header-setting", 5)],
            "Words\nof a paragraph\nwith https://example.com[a\n=b] in it.": [("bracket-text", 5)],
        }
        for text, wanted in more.items():
            same(sorted(ids(checked(top, "= A trap\n\n" + text + "\n"))[0], key=lambda row: row[1]), wanted, text)
        told = lambda text: [(row["row"], row["line"], row["old"]) for row in checked(top, "= A trap\n\n" + text + "\n")["reported"]]
        for text, name in (("Words of at most\n200. The next sentence.", "joined-block"), ("the work of\nB. Smith and others", "joined-block"), ("See chapter\niv) and\nmore.", "joined-block"),
                           ("<<_own_title,x>>\n\n== Own title", "section-id"), ("<<own-title-2,x>>\n\n== Own title\n\n== Own title", "section-id"),
                           ("xref:reference:limits.adoc#order-limits[x]", "section-id"), ("<<a-b,x>>\n\n== The {name}", "section-id")):
            same((told(text)[:1], ids(checked(top, "= A trap\n\n" + text + "\n"))[0]), ([(name, 4 if name == "joined-block" else 3, False)], []), "what may be right is reported: " + text)
        for text in ("shop orders --open", "Wait for the *list* to load.", "NOTE: Words.", "image::form.png[x]", "```bash\n shop orders\n ```"):  # one blank: a command or a slip
            page = checked(top, "= A trap\n\n. Step.\n\n %s\n\n. Next.\n" % text)
            same((ids(page), page["reported"][0]["old"]), (([], [("indented-block", 5)]), False), text)
            true("One blank before a line" in page["reported"][0]["fix"], page["reported"][0]["fix"])
        true("`.adoc`" in checked(top, "= T\n\nxref:orders/cancel[x]\n")["failed"][0]["fix"], "the fix says what is missing")
        for head, wanted in (("= T\n== H\n\nWords.\n", [("header-text", 2)]), ("= T\n:a: b\n// c\nWords.\nMore.\n\nWords.\n", [("header-text", 4)]),
                             ("= T\nDan Allen <dan@example.com>\nThe first version.\n\nWords.\n", [("header-text", 3)]),
                             ("= T\n:description: pass:c[a] and pass:c[b]\n\nWords.\n", [("description-pass", 2)]),
                             ("= T\n:a: x \\\n  y\nWords.\n\nWords.\n", [("header-text", 4)])):
            same(ids(checked(top, head))[0], wanted, head)
    if not os.path.isdir(TRAP_FILES):
        print("     case_each_row_fails: scripts/antora/traps: not run (this script stands outside its repository)")
        return
    held = {}
    for name in os.listdir(TRAP_FILES):
        with open(os.path.join(TRAP_FILES, name), encoding="utf-8") as fh:
            held[name] = fh.read()
    same(held, {name + ".adoc": text for name, (text, _) in TRAPS.items()}, "the pages a real Antora builds")


CLEAN = """= Place an order
:description: Place an order for one or more items, and see what happens after you send it.

You place an order on the *Orders* page.

. Open *Orders*, and select *Add item*.
. Select *Send*.
// TODO: add the screenshot of the sent order here

For how many items an order may hold, see xref:reference:limits.adoc[].

NOTE: An order you have sent cannot be changed.
"""


@case
def case_clean_page():
    with shop() as top:
        same(ids(checked(top, CLEAN)), ([], []))
        same(ids(checked(top, "* xref:index.adoc[]\n** xref:orders/cancel.adoc[Cancel, or not]\n", path="docs/modules/ROOT/menu.adoc")), ([], []))


@case
def case_samples_are_not_prose():
    with shop() as top:
        for name, (text, _) in TRAPS.items():
            body = text.split("\n", 1)[1].strip("\n")
            lines = [line for line in body.split("\n") if line]
            wrapped = {"------": "------\n%s\n------" % body, "......": "......\n%s\n......" % body, "//////": "//////\n%s\n//////" % body,
                       "```": "```\n%s\n```" % body, "[source]": "[source]\nx\n" + "\n".join(lines),
                       "`": "\n\n".join("`%s`" % line for line in lines), "pass:c": "\n\n".join("pass:c[%s]" % line.replace("]", "\\]") for line in lines),
                       "++++++": "++++++\n%s\n++++++" % body}
            for how, sample in wrapped.items():
                failed, reported = ids(checked(top, "= A page\n\nWords.\n\n%s\n\nWords.\n" % sample))
                aside = {"sample-pass"} if how not in ("`", "pass:c", "//////", "++++++") else {"raw-passthrough"} if how in ("`", "++++++") else set()
                same(({row for row, _ in failed} - aside, reported), (set(), []), "%s in %s" % (name, how))
                if how == "++++++":
                    same(failed, [("raw-passthrough", 5)])
        clean = ["[source,asciidoc]\n----\npass:c[{id}] <!-- x -->\n----", "[source,adoc]\n....\npass:c[x]\n....", "```adoc\npass:c[x]\n```", "[source,subs=+macros]\n----\npass:c[x]\n----",
                 "-----\n----\nx\n-----", "....\n----\n....", "[stem]\n++++\nx < y\n++++", "[listing]\n--\n<!-- x -->\n--", "[plantuml]\n<!-- x -->", "[comment]\n<!-- x -->",
                 "+<!-- x -->+ and $$<!-- x -->$$ and ++[a](b)++", "The text pass:c[<!-- [a\\](b) {nope} -->] stands.", "pass:c,q[<b>] pass:n[<b>] pass:v[<b>] \\pass:c[a]"]
        for sample in clean:
            same(ids(checked(top, "= A page\n\nWords.\n\n%s\n\nWords.\n" % sample)), ([], []), sample)
        same(ids(checked(top, "= A page\n\n-----\nx\n----\n"))[0][0], ("open-block", 3), "closed by a shorter line, it stays open")


REAL = """= What real sites use
:toc:
:page-aliases: old-name.adoc, reference:older.adoc
:page-x: 1
ifdef::env-github[]
:icons: font
endif::[]
include::partial$help.adoc[]

[.lead]
A page with [.role]#text# and [#here]#an anchor#, <<own>>, <<own,itself>>, 1 << 4 or 8 >> 2, xref:orders/cancel#[], xref:reference:limits#quotas[limits], xref:#own[], xref:try.adoc#own[] and <<Own title>>.

ifdef::x[]
Words.
endif::[]

[#own]
== Own title

https://example.com[the shop,window=_blank], https://example.com[Set key=value], https://example.com[--flag=x], https://example.com[a--b=c], https://example.com[the shop^],
https://example.com["Orders, open",window=_blank], https://example.com[pass:c[a=b, "c"],role=x], xref:orders/cancel.adoc[Orders, open], <https://example.com>,
xref:orders/cancel.adoc["a=b"], xref:orders/cancel.adoc[Cancel](the order), footnote:[See https://example.com[this\\]], and kbd:[Ctrl+C](or so).

image::form.png[Form,400]

image::form.png[alt="Orders, open",width=400]

image::form.png["Orders, open",50%,300,role=right]

image::form.png[Form,lightbox=true]

image::form.png[Form,400px]

The signs are (`pass:[____]`), `pass:[x++.txt]`, `pass:[{name}]` and pass:macros[https://example.com], in https://example.com[Text,target=_blank].

image::form.png[]

[.left]
image::form.png[Form]

.The form
image::form.png[Form,link=https://example.com]

|===
| Key | Value

| a | ---
| b |
| c | \\|
|===

|===
| Key | Value |

| a | --- | why
| b | - | because
|===

[cols="1,a"]
|===
| Key
| Value

| a
| A list:

* one
* two

----
<!-- code -->
----

2+| both |
|===

[cols="1a,2"]
|===
| ----
[a](b)
----
| text
|===

====
An example.

=====
Another inside it.
=====
====

Term:: What it is.
Another term::
  What that is.

[square]
* one
* two
** deeper
. a step under it

one:: A term, and below it a note that no list is cut by

// a note
two:: Another

. Step one
goes on
    and on, indented.
. Step two

    * a bullet

.. A sub-step
+
NOTE: Under a plus.
+
[source,bash]
----
shop orders --open
----
// TODO: add the screenshot here
. Step three
. Step four, the way AsciiDoc's own authors write a command:

 $ shop orders --open

. Step five
[NOTE]
A note of the step.
. Step six
[source,bash]
shop orders
. Step seven of them

 ~/shop $ shop orders
 No orders.

//-

* a list of its own

// TODO: add the screenshot of the list here

. and one of another kind

[start=4]
. A list that goes on
// a comment

[#more]
=== More

:id: 7

Words with an id of {id}, a {nbsp}, a \\{name} and a `{word}`.

// a comment
== Under a comment

Two lines
=========

A quote's end -- and C++ code, a `code word`, 2 * 3 * 4, and [optional] or [1] text; a[0](x) is code.

[quote,Somebody]
Words.

--
An open block.
--

'''

[%hardbreaks]
One
Two

<<<

[discrete]
== Discrete

video::a.mp4[]

toc::[]

[[last]]Words with an anchor:other[] in them, <<last>> and <<other>>.
"""


MORE_REAL = """////
A licence, with a [link](here) and a <!-- comment -->.
////
= More of what real sites use: a::b
:navtitle: More
:url-repo: https://example.com/repo
:page-layout: home

{url-repo}[The repository](a mirror), link:{attachmentsdir}/a.pdf[the file,role=x] and link:++https://example.org/?q=[a b]++[a query].

A line that ends hard, +
as `"text"` and "`curved`", '`quoted`' text do. (((an, index, term))) ((shown))
C++ and C++ again, a++b, x+y, +literal {text}+, `+{literal}+`, 1 < 2 > 0 << 3, "a" => b, {two-colons} a::b.

ifdef::env-x[Some content of a condition.]

[source,ruby]
----
include::example$x.rb[tag=a]
puts "Hello" # <1>
----
<1> A callout, xref:index.adoc[linked].
<2> Another.

. Step
+
--
A paragraph.

----
code
----

* a list in it
--
. Step
+
.A title
[%collapsible]
====
Hidden.
====
+
|===
| a | b
|===
+
 $ literal under a plus

. Step +
broken by hand
. [ ] not a checklist

* [x] done
* [ ] open
- dashes
- more

[tabs]
====
Tab A::
+
--
Text.
--
Tab B:: More text.
====

[horizontal]
CPU:: Fast
RAM:: Enough

[%header%footer,cols="1h,2*<.^,1m"]
|===
|Name |A |B |C

.2+|x 2+^.>s|spans |c
|1 |2 |3
|===

[cols="1,3",options="header"]
|===
|Name
|What it is

|`a \\| b`
|Some text
on two lines, with [a note] (in brackets)

|b
|xref:index.adoc[Home]
|===

,===
a,b
"c, d",<!-- x -->
,===

[%autowidth.stretch]
|===
|a |b |

|1 |2 |3
|===

[NOTE]
.With a title
====
Words.
====

[TIP]
Words in a paragraph.

[quote,'A, B',C]
____
Words.
____

[source,bash]
. ./env.sh
* not a list

[verse,A poet]
____
A verse
* of lines
== of its own

and more
____

[verse]
A verse
  * with odd lines
== of its own

"I hold it."
-- Somebody

[abstract]
--
Words.
--

kbd:[Ctrl+C], btn:[OK], menu:File[Save > As], footnote:[A note, with a = sign.], footnote:id[], stem:[a = b], icon:tags[role=x], image:form.png[Form,20,20]
and mailto:a@example.com[Write, Subject, a = b], https://example.com/a[A^,role=x], https://example.com?a=b&c=d[A query], https://example.com[].

== A heading with `code` and xref:index.adoc[a link] ==

[[a-term,A term]]
[.x]
A paragraph with an id.

// tag::x[]
* a tag directly under
// end::x[]
* a list

\\* no list, and \\{no-name}

.NET is a title here
"""


@case
def case_what_real_sites_use():
    with shop() as top:
        same(ids(checked(top, REAL)), ([], []))
        same(ids(checked(top, MORE_REAL)), ([], []))
        same(ids(checked(top, "Words, on a page with no title.\n\n== Heading\n")), ([], []))
        same(ids(checked(top, ":page-layout: home\n\n= Title\n:description: x\n\nWords.\n")), ([], []))
        same(ids(checked(top, "= T\n\n---\n\nThe <details> element, a `<br>`, and Map<b>: take xref:orders/cancel.adoc[<name>].\n\n---\n")), ([], []))
        same(ids(checked(top, "= The shop\nDan Allen <dan@example.com>; Sarah White\nv1.0, 2024-01-01\n:toc:\n\nWords.\n")), ([], []))


OLD = "= Old\n\n<!-- x -->\n\nSee [a](b.md).\n\n----\ncode\n"


RINGS = {  # name of a page: (its text, whether a text of it takes itself in); in parts/ what they take in
    "itself": ("= T\n\nWords.\n\ninclude::itself.adoc[lines=3..5]\n", True),
    "twice": ("= T\n\ninclude::partial$plain.adoc[]\n\ninclude::partial$plain.adoc[]\n", False),
    "leads": ("= T\n\ninclude::partial$ring.adoc[]\n", True),
    "sample": ("= T\n\n----\ninclude::example$ring.txt[]\n----\n", True),
    "other": ("= T\n\n----\ninclude::example$ring.yml[]\n----\n", False),
    "tag": ("= T\n\ninclude::partial$tags.adoc[tag=whole]\n", True),
    "tag-free": ("= T\n\ninclude::partial$tags.adoc[tags=free;last]\n", False),
    "tag-not": ("= T\n\ninclude::partial$lines.adoc[lines=\"1..2,4\"]\n", False),
    "lines": ("= T\n\ninclude::partial$lines.adoc[lines=2..-1]\n", True),
    "folder": ("= T\n\ninclude::{partialsdir}/named.adoc[]\n", True),
    "header": ("= T\n:me: partial$header.adoc\n\ninclude::{me}[]\n", True),
    "hidden": ("= T\n\ninclude::partial$hidden.adoc[]\n\n\\include::hidden.adoc[]\n", False),
    "one-way": ("= T\n\ninclude::partial$guard.adoc[]\n", False),
    # a name that a text on the way sets anew, or that is not set there after all
    "renamed": ("= T\n:me: partial$renamed.adoc\n\ninclude::{me}[]\n", False),
    "renamed-in-line": ("= T\n:me: partial$inline.adoc\n\ninclude::{me}[]\n", True),  # that is done long after the texts are taken in
    "set-below": ("= T\n\ninclude::partial$header.adoc[]\n\n:me: partial$header.adoc\n", False),
    "set-by-nobody": ("= T\n\nifdef::nobody[]\n:me: partial$header.adoc\nendif::[]\n\ninclude::partial$header.adoc[]\n", False),
    "set-by-nobody-on-top": ("= T\nifdef::nobody[]\n:me: partial$header.adoc\nendif::[]\n\ninclude::partial$header.adoc[]\n", False),
    "set-in-a-sample": ("= T\n\n----\n:me: partial$header.adoc\n----\n\ninclude::partial$header.adoc[]\n", False),
    "unset": ("= T\n:me: partial$unset.adoc\n\ninclude::{me}[]\n", False),
    # comments
    "wide-comment": ("= T\n\ninclude::partial$wide.adoc[]\n", False),
    "comment-block": ("= T\n\ninclude::partial$aside.adoc[]\n", False),
    "comment-named": ("= T\n\ninclude::partial$named-aside.adoc[]\n", False),
    "after-a-comment": ("= T\n\ninclude::partial$after.adoc[]\n", True),
}
PARTS = {
    "partials/plain.adoc": "Words.\n", "partials/ring.adoc": "x\n\ninclude::partial$back.adoc[]\n", "partials/back.adoc": "y\n\ninclude::ring.adoc[]\n",
    "examples/ring.txt": "x\ninclude::example$ring.txt[]\n", "examples/ring.yml": "x: 1\ninclude::example$ring.yml[]\n",
    "partials/tags.adoc": "// tag::whole[]\nx\n\n// tag::part[]\ninclude::partial$tags.adoc[tag=part]\n// end::part[]\n// end::whole[]\n\n"
                          "// tag::free[]\ny\n\ninclude::partial$tags.adoc[tag=last]\n// end::free[]\n\n// tag::last[]\nz\n// end::last[]\n",
    "partials/lines.adoc": "x\n\ninclude::partial$lines.adoc[lines=2..3]\nz\n", "partials/named.adoc": "x\n\ninclude::{partialsdir}/named.adoc[]\n",
    "partials/header.adoc": "x\n\ninclude::{me}[]\n", "partials/hidden.adoc": "x\n\n////\ninclude::partial$hidden.adoc[]\n////\n",
    "partials/renamed.adoc": "x\n\n:me: partial$plain.adoc\n\ninclude::{me}[]\n", "partials/inline.adoc": "x {set:me:partial$plain.adoc}\n\ninclude::{me}[]\n",
    "partials/unset.adoc": "x\n\n:me!:\n\ninclude::{me}[]\n", "partials/wide.adoc": "x\n\n//////\n////\ninclude::partial$wide.adoc[]\n//////\n",
    "partials/aside.adoc": "x\n\n[comment]\n--\ninclude::partial$aside.adoc[]\n--\n", "partials/named-aside.adoc": "x\n\n[comment]\n[#x]\n.A title\n--\n\ninclude::partial$named-aside.adoc[]\n--\n",
    "partials/after.adoc": "x\n\n[comment]\n--\ny\n--\n\n[comment]\nz\n\ninclude::partial$after.adoc[]\n",
    "partials/guard.adoc": "ifndef::once[]\n:once:\ninclude::partial$guard.adoc[]\nendif::[]\n",
}


@case
def case_frontmatter():
    front, sure = "---\ntitle: T\ndescription: x\n---\n", ([("frontmatter", 1)], [])
    with shop() as top:
        for text, rows in ((front + "\n= T\n:description: y\n\nWords.\n", sure), (front + "= T\n\nWords.\n", sure), ("---\n\nNote: x\n\n---\n\nWords.\n", ([], [])),
                           ("---\nNOTE: x\n\n<!-- y -->\n---\n", ([("html-comment", 4)], [])), ("\n\n" + front + "\n= T\n\nWords.\n", ([("frontmatter", 3)], [])), ("\n= T\n\nWords.\n", ([], [])),
                           ("---\nWords\n---\n", ([], [])), ("= T\n\n[source,yaml]\n----\n%s----\n" % front, ([], [])), ("---\nx: y\n", ([], []))):
            same(ids(checked(top, text)), rows, text)
        same(ids(checked(top, front + "= T\n\nWords.\nMore.\n", old=front + "= T\n\nWords.\n")), ([], [("frontmatter", 1)]), "an old one")
        same(ids(checked(top, front + "= T\n\nWords.\n", old="= T\n\nWords.\n")), sure)
    for where, more in (("docs/antora.yml", SHOP["docs/antora.yml"] + "asciidoc:\n  attributes:\n    skip-front-matter: ''\n"),
                        ("site.yml", "content:\n  sources:\n  - url: .\n    start_paths: docs, help\nasciidoc:\n  attributes:\n    skip-front-matter: ''\n")):
        with shop({where: more}) as top:
            same(ids(checked(top, front + "= T\n\nWords.\n")), ([], []), "%s has the site leave it out" % where)
            same(ids(checked(top, "\n" + front + "\nWords.\n")), ([("frontmatter", 2)], []), "but not below a blank line")


@case
def case_html_tags():
    """scripts/antora/check-sample.py's html-tags has Antora build the same texts."""
    with shop() as top:
        for text, fault in HTML_TAGS.items():
            failed, reported = ids(checked(top, "= T\n\n%s\n" % text))
            same(({name for name, _ in failed}, reported), ({"html-tag"} if fault else set(), []), text)
        same(ids(checked(top, "= T\n\n[cols=\"1m,3\"]\n|===\n| <!-- x --> | [a](b.md)\n| [a](b.md) | <!-- x -->\n|===\n")), ([("markdown-link", 5), ("html-comment", 6)], []), "the forms of Markdown in a column of code")
        begun = time.monotonic()
        checked(top, "= T\n\n" + "<b " * 100000 + "\n\n" + "<b>" * 100000 + "\n\n" + "</b>" * 100000 + "\n")
        true(time.monotonic() - begun < 20, "%.1f s" % (time.monotonic() - begun))


HTML_TAGS = {  # a text: whether it holds a tag that shows as it is typed, and was meant to work
    "Press <kbd>Ctrl</kbd> and <kbd>C</kbd>.": True, "a<br>b": True, "a<BR />b": True, "* a<br/>b": True, "NOTE: a<br>b": True, "== A<br>b": True,
    "|===\n| x\n|===\n\nWords.": False, "<details>\n<summary>More</summary>": True, "</details>": True, "<div align=\"center\">": True, "H<sub>2</sub>O": True,
    "The <b>x</b>.": True, "Words.\n\n<hr>\n\nWords.": True, "Select <button type=\"button\">Send</button>.": True, "<del>x</del> and <ins>y</ins>": True, "<blockquote>x</blockquote>": True,
    "<iframe src=\"x.html\"></iframe>": True, "<video src=\"x.mp4\" controls></video>": True, "[cols=\"1m,3\"]\n|===\n| x | a<br>b\n|===": True,
    "[cols=\"1m,3\"]\n|===\n| <br> | A line break\n| <b>x</b> | Strong\n|===": False, "|===\nm| <br> | A line break\n|===": False, "[subs=none]\n.A title\na<br>b": False, "The <button> and the <hr-x>, a <video> too.": False, "<img src=\"x.png\" width=\"3\">": True, "<a href=\"x.html\">y</a>": True, "xref:index.adoc[<b>x</b>]": True,
    "Use `<br>`, `<b>x</b>` and ``<kbd>a</kbd>``.": False, "Use +<br>+ and pass:c[<br>].": False, "[source,html]\n----\na<br>b\n----": False, "....\na<br>b\n....": False,
    " a<br>b": False, "The <details> element, and <b>.": False, "Map<b> and List<a>.": False, "Write <name> and <code>, or <p>.": False, "If a <b and c> d.": False,
    "<name>x</name> and <br-x> and <kbdx>y</kbdx>": False, "&lt;br&gt;": False, "// a<br>b\n\nWords.": False, "<<orders/cancel.adoc#,b>> a": False, "\"`<b>`\"": False,
}


@case
def case_include_rings():
    """scripts/antora/check-sample.py's rings-agree has Antora build the same pages."""
    where = "docs/modules/ROOT/"
    with shop({where + rel: text for rel, text in PARTS.items()}) as top:
        for name, (text, ring) in RINGS.items():
            page = checked(top, text, path=where + "pages/%s.adoc" % name)
            same(([row["row"] for row in page["failed"]], [row["row"] for row in page["reported"] if row["row"] != "target-placeholder"]),
                 (["include-ring"] if ring else [], []), name)
        fix = checked(top, RINGS["leads"][0], path=where + "pages/leads.adoc")["failed"][0]["fix"]
        true(fix.endswith("The ring: `%sring.adoc` -> `%sback.adoc` -> `%sring.adoc`." % ((where + "partials/",) * 3)), fix)
        same(ids(checked(top, PARTS["partials/back.adoc"], old="y\n", path=where + "partials/back.adoc")), ([("include-ring", 3)], []), "by a partial")
        same(ids(checked(top, RINGS["leads"][0] + "\nMore.\n", old=RINGS["leads"][0], path=where + "pages/leads.adoc")), ([], [("include-ring", 3)]), "an old one")
        lay(top, {"site.yml": "content:\n  sources:\n  - url: .\n    start_path: docs\nasciidoc:\n  attributes:\n    me: partial$plain.adoc\n"})
        same(ids(checked(top, RINGS["header"][0], path=where + "pages/header.adoc"))[0], [], "a playbook's own name wins over the page's")
        lay(top, {"site.yml": None})
        for twice in ("= T\n:me: partial$plain.adoc\n:me: partial$header.adoc\n\ninclude::{me}[]\n", "= T\n\ninclude::{nobody}[]\n"):
            true("include-ring" not in [row["row"] for row in checked(top, twice, path=where + "pages/x.adoc")["failed"]], "cannot tell")


@case
def case_crafted_rings():
    """Texts that take in many others, each many times: looked through once each, and at most so many lines."""
    many = {"docs/modules/ROOT/partials/p%d.adoc" % n: "".join("include::p%d.adoc[leveloffset=%d]\n" % (n + 1, m) for m in range(40)) for n in range(60)}
    with shop(many) as top:
        begun = time.monotonic()
        same(ids(checked(top, "= T\n\ninclude::partial$p0.adoc[]\n"))[0], [])
        true(time.monotonic() - begun < 20, "%.1f s" % (time.monotonic() - begun))


@case
def case_old_lines_are_reported():
    with shop() as top:
        was = [("html-comment", 3), ("markdown-link", 5), ("open-block", 7)]
        for more in ("\nA clean paragraph.\n", "\n[source]\n----\n<!-- code -->\n----\n", "\n== A heading\n\n* and\n* a list\n"):
            page = checked(top, OLD + more, old=OLD)
            same(ids(page), ([], was), more)
            same({row["old"] for row in page["reported"]}, {True})
        same(ids(checked(top, OLD + "\nSee [c](d.md).\n", old=OLD)), ([("markdown-link", 10)], was))
        same(ids(checked(top, OLD.replace("\n----", "\nSee [c](d.md).\n\n----"), old=OLD)), ([("markdown-link", 7)], was[:2] + [("open-block", 9)]))
        for text, old, wanted in (  # an old line at fault since the run's edit of its neighbours
                ("= T\n\nWords.\n== H\n", "= T\n\n== H\n", ("joined-block", 4)),
                ("= T\n:description: x\n\n:keywords: a\n\nWords.\n", "= T\n:keywords: a\n\nWords.\n", ("header-setting", 4)),
                (". a\n\n// c\n. b\n", ". a\n// c\n. b\n", ("comment-in-list", 3))):
            same(ids(checked(top, text, old=old)), ([wanted], []), text)


@case
def case_open_block_whose():
    two = "= T\n\n----\nthe first sample\n----\n\nWords.\n\n----\nthe second sample\n----\n"
    with shop() as top:
        same(ids(checked(top, two + "\n....\nx\n", old=two)), ([("open-block", 13)], []))
        same(ids(checked(top, two.replace("sample\n----\n\nWords", "sample\n\nWords"), old=two)), ([("open-block", 3)], []), "the run took its last line away")
        same(ids(checked(top, two.replace("----\nthe first", "the first"), old=two)), ([("open-block", 4)], []), "or its first")
        same(ids(checked(top, two.replace("Words.", "Words.\n\n----\nnew"), old=two)), ([("open-block", 9)], []), "one before an old block")
        same(ids(checked(top, two.replace("Words.", "Words.\n\n----\nnew\n----"), old=two)), ([], []))
        was = "= T\n\n----\none\n\nWords.\n"
        same(ids(checked(top, was + "\n----\n", old=was)), ([], []), "the run closed an old one")
        same(ids(checked(top, was + "\n----\nnew\n----\n", old=was)), ([], [("open-block", 3)]))
        same(ids(checked(top, was + "\n----\nnew\n", old=was)), ([], []), "what the run opened closes it")
        mended = "= T\n\ncode\nand more\n----\n\nText.\n\n----\nmore\n----\n\nEnd.\n"
        page = checked(top, mended.replace("code\n", "----\ncode\n", 1), old=mended)
        same(([], ["open-block"] * len(page["reported"])), (page["failed"], [row["row"] for row in page["reported"]]), "a page the run has mended")


@case
def case_not_in_state():
    with shop() as top:
        page = checked(top, OLD, old=OLD, keep_it=False)
        same(ids(page), ([], [("html-comment", 3), ("markdown-link", 5), ("open-block", 7)]))
        same(page["kept"], False)
    with shop({PAGE: OLD, "docs/modules/ROOT/pages/linked.adoc": ("try.adoc",), "a.md": "# A\n"}) as top:
        same(called("keep", "--repo", top, "--state", top + "-state", "--path", PAGE)[0], 0)
        for path in ("docs/modules/ROOT/pages/linked.adoc", "docs/modules/ROOT/pages/none.adoc", "../x.adoc", "a.md", "docs/modules"):
            code, said, err = called("check", "--repo", top, "--state", top + "-state", "--path", PAGE, "--path", path)
            same((code, said, err.count("\n")), (2, None, 1), "a page that is not read is never passed: " + path)
        same(called("check", "--repo", top, "--state", top + "-none", "--path", PAGE)[0], 2)


@case
def case_targets():
    more = {"docs/modules/ROOT/attachments/a.pdf": "x", "docs/modules/ROOT/examples/x.rb": "x\n", "docs/modules/ROOT/pages/named.adoc": "= Named\n:page-aliases: old.adoc, \\\n  reference:older.adoc\n\nWords.\n",
            "docs/modules/ROOT/partials/away.adoc": ("/etc/hostname",),
            "docs/modules/ROOT/pages/_private.adoc": "= P\n", "docs/modules/ROOT/pages/Größe 1.adoc": "= G\n",
            "docs/modules/reference/partials/deep.adoc": "Words.\n",
            "v2/antora.yml": "name: shop\nversion: '3.0'\n", "v2/modules/ROOT/pages/newer.adoc": "= N\n",
            "part/antora.yml": "name: shop\nversion: '2.1'\n", "part/modules/extra/pages/spread.adoc": "= S\n"}
    found = ["xref:orders/cancel.adoc[]", "xref:reference:limits.adoc[]", "xref:ROOT:index.adoc[]", "xref:shop:reference:limits.adoc[x]", "xref:shop::index.adoc[x]",
             "xref:2.1@index.adoc[x]", "xref:3.0@newer.adoc[x]", "xref:./orders/cancel.adoc[x]", "xref:orders/../index.adoc[x]", "xref:old.adoc[x]", "xref:reference:older.adoc[x]",
             "xref:attachment$a.pdf[x]", "xref:extra:spread.adoc[x]", "xref:Größe%201.adoc[x]", "<<orders/cancel.adoc#,x>>", "xref:help::index.adoc[]", "xref:try.adoc[x]",
             "image::form.png[]", "image::ROOT:form.png[]", "image::https://example.com/x.png[]", "image:form.png[]", "include::partial$help.adoc[]", "include::example$x.rb[tag=a]",
             "include::reference:partial$deep.adoc[]", "include::orders/cancel.adoc[]", "include::../partials/help.adoc[]",
             "include::partial$gone.adoc[opts=optional]", "image::data:image/png;base64,AAAA[]", "link:x.html[x]"]
    unseen = ["xref:nowhere.adoc[x]", "xref:limits.adoc[x]", "xref:nomodule:limits.adoc[x]", "xref:other::index.adoc[x]", "xref:help::nowhere.adoc[x]", "xref:9@index.adoc[x]",
              "xref:_private.adoc[x]", "xref:form.png[x]", "image::nowhere.png[]", "image:nowhere.png[]", "include::partial$gone.adoc[]", "include::partial$away.adoc[]",
              "include::../../../../../../x.adoc[]", "include::/etc/hostname[]", "include::partial$../../../../x.adoc[]", "xref:a$b$c.adoc[x]"]
    held = ["xref:{page}.adoc[x]", "image::{dir}/x.png[]", "include::{partialsdir}/x.adoc[]", "xref:orders/cancel.adoc#{id}[x]"]
    with shop(more) as top:
        with watching() as opened:
            for texts, rows in ((found, []), (unseen, ["target-unseen"]), (held, ["target-placeholder"])):
                for text in texts:
                    failed, reported = ids(checked(top, "= T\n\n%s\n" % text))
                    same((failed, [row for row, _ in reported if row != "placeholder-unknown"]), ([], rows), text)
        same([path for path in opened if path == "/etc/hostname" or path.endswith("away.adoc")], [])
        for text, module in (("xref:limits.adoc[x]", "reference"), ("include::partial$deep.adoc[]", "reference")):
            fix = checked(top, "= T\n\n%s\n" % text)["reported"][0]["fix"]
            true(module in fix, "the module that holds such a file is named: " + fix)
        same(ids(checked(top, "= T\n\nSee xref:reference:index.adoc[x] and xref:help:index.adoc[x].\n")), ([("component-target", 3)], [("target-unseen", 3)]))
        same(ids(checked(top, "* xref:orders/cancel.adoc[]\n* xref:nowhere.adoc[x]\n", path="docs/modules/ROOT/menu.adoc")), ([], [("target-unseen", 2)]))


@case
def case_sections():
    pages = "docs/modules/ROOT/pages/"
    more = {pages + "ids.adoc": "= Ids\n\n[#one]\n== One\n\n[[two]]\n== Two\n\n[id=three]\n== Three\n\n[id=\"four\",role=x]\n== Four\n\n== Five [[five]]\n\n"
                                "[.x#six%y]\n== Six\n\n[quote#seven,A]\nWords.\n\n* [[eight]]item\n\nWords [#nine]#x# anchor:ten[].\n\n== Only a title\n\ninclude::partial$ids.adoc[]\n",
            "docs/modules/reference/pages/limits.adoc": "= Order limits\n\n[#quotas]\n== Quota limits\n",
            "docs/modules/ROOT/partials/ids.adoc": "[#inside]\n== In\n\ninclude::partial$ids.adoc[]\n",
            pages + "half.adoc": "= Half\n\ninclude::partial$gone.adoc[]\n\n== A title\n",
            pages + "odd.adoc": "= Odd\n\n[#{x}-id]\n== A title\n"}
    with shop(more) as top:
        def rows(text, **how):
            return ids(checked(top, "= T\n\n%s\n" % text, **how))
        for name in ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "inside"):
            same(rows("xref:ids.adoc#%s[x]" % name), ([], []), name)
        for name in ("nowhere", "on", "_only_a", "One"):  # the section titled One has an id of its own
            same(rows("xref:ids.adoc#%s[x]" % name), ([("section-id", 3)], []), name)
        for name in ("_only_a_title", "only-a-title"):  # the site's settings say whether a title gives this id
            same(rows("xref:ids.adoc#%s[x]" % name), ([], [("section-id", 3)]), name)
        same(rows("xref:half.adoc#nowhere[x]"), ([], [("section-unseen", 3)]))
        same(rows("xref:odd.adoc#nowhere[x]"), ([], [("section-unseen", 3)]))
        same(rows("xref:nowhere.adoc#x[x]"), ([], [("target-unseen", 3)]))
        same(rows("<<Own>> <<_own>> xref:#own[]\n\n== Own"), ([], [("section-id", 3)] * 2))
        same(rows("<<own>> xref:#own[]\n\n[#own]\n== Own"), ([], []))
        same(rows("<<half,x>>\n\n== Half"), ([], [("section-id", 3)]), "a title before a page of that name")
        # a title gives no id where one is written, whatever the site's settings are
        same(rows("xref:reference:limits.adoc#_quota_limits[x]"), ([("section-id", 3)], []))
        for own in ("[#own]\n== Order quotas", "[[own]]\n== Order quotas", "[id=own]\n\n// a note\n.T\n[.x]\n== Order quotas", "== Order quotas [[own]]"):
            same(rows("<<_order_quotas,x>>\n\n%s" % own), ([("section-id", 3)], []), own)
            same(rows("<<Order quotas>>\n\n%s" % own), ([], []), own)
        for free in ("[#own]\nWords.\n\n== Order quotas", "== [[own]]Order quotas", "[#own]\n== Order quotas\n\n== Order quotas"):
            same(rows("<<_order_quotas,x>>\n\n%s" % free), ([], [("section-id", 3)]), free)
        same(rows("<<half,x>>"), ([("section-id", 3)], []))
        same(rows("<<there>>\n\ninclude::partial$gone.adoc[]"), ([], [("section-unseen", 3), ("target-unseen", 5)]))
        same(rows("<<there>>", path="docs/modules/ROOT/partials/new.adoc"), ([], [("section-unseen", 3)]), "a partial's page may hold it")


@case
def case_placeholders():
    more = {"docs/antora.yml": SHOP["docs/antora.yml"] + "asciidoc:\n  attributes:\n    product: Shop\n    'level@': '1'\n    gone!: ''\n",
            "docs/modules/ROOT/partials/names.adoc": ":inside: 1\n"}
    known = ["{own}", "{product}", "{level}", "{empty}", "{nbsp}", "{backslash}", "{plus}", "{page-version}", "{attachmentsdir}", "{set:later:1} {later}", "{counter:n} {n}",
             "\\{nope}", "{inside}", "{Own}", "{doctitle}", "{asciidoctor-version}", "{ nope }", "{}", "{site-title}"]
    with shop(more) as top:
        for text in known:
            same(ids(checked(top, "= T\n:own: 1\ninclude::partial$names.adoc[]\n\nWords %s.\n" % text)), ([], []), text)
        for text in ("{nope}", "{no-pe}", "{nope", "xref:index.adoc[{nope}]"):
            same(ids(checked(top, "= T\n\nWords %s.\n" % text)), ([], [("placeholder-unknown", 3)] if "}" in text else []), text)
        same(ids(checked(top, "= T\n:a: {nope}\n\nWords.\n"))[1], [("placeholder-unknown", 2)])
    with shop({"docs/antora.yml": "name: shop\nversion: '2.1'\nasciidoc: &x\n  attributes: {}\n"}) as top:
        row = checked(top, "= T\n\n{nope}\n")["reported"][0]
        same((row["row"], row["old"]), ("placeholder-unknown", False))


@case
def case_partial():
    path = "docs/modules/ROOT/partials/new.adoc"
    with shop(LOOPED) as top:
        for name, (text, line) in TRAPS.items():
            wanted = [] if name in ("header-text", "header-setting", "description-pass") else [(name, line)]
            same(ids(checked(top, text, path=path))[0], wanted, name)


@case
def case_list_restart():
    with shop() as top:
        text = "= T\n\n. one\n. two\n\nWords.\n\n. three\n. four\n"
        same(ids(checked(top, text)), ([], [("list-restart", 8)]))
        same(ids(checked(top, text, old=text)), ([], []))
        same(ids(checked(top, text + ". five\n", old=text)), ([], [("list-restart", 8)]))
        same(ids(checked(top, text, old=text.replace("Words.\n\n", ""))), ([], [("list-restart", 8)]))
        same(ids(checked(top, text + "\nMore.\n", old=text)), ([], []))
        same(ids(checked(top, text.replace("Words.", "// TODO: x\n\nWords."))), ([], [("list-restart", 10)]))
        same(ids(checked(top, text.replace("\nWords.\n", "\nWords.\n\nNOTE: More.\n"))), ([], [("list-restart", 10)]))
        for between in ("[source,bash]\n----\nshop orders\n----", "```\nx\n```", "....\nx\n....", "|===\n| a\n|===", "image::form.png[]", "[NOTE]\n====\nx\n====", "NOTE: x",
                        "Words.\n\n----\nx\n----\n\nMore words.", "// a note\n\n----\nx\n----", "* a\n\n----\nx\n----"):
            failed, reported = ids(checked(top, text.replace("Words.", between)))
            same((failed, [row for row, _ in reported]), ([], ["list-restart"]), between)
        same(ids(checked(top, "= T\n\n. one\n----\na longer sample\n----\n. two\n")), ([], [("list-restart", 7)]), "a block directly under its step")
        same(ids(checked(top, "= T\n\n. one\n+\n----\nx\n----\n\n. two\n")), ([], []))
        for between in ("== Heading", ".Title", "====\nAn example.\n====", "\'\'\'", "include::partial$help.adoc[]", ".A title\n----\nx\n----", "[start=3]", "Words.\n\n.To cancel", "+\nWords.", "* a bullet", "[loweralpha]"):
            same(ids(checked(top, text.replace("Words.\n", between + "\n").replace("\n\n+", "\n+")))[1], [], between)


@case
def case_outside_a_component():
    with shop() as top:
        for name, (text, line) in TRAPS.items():
            wanted = [] if name in ("section-text", "section-id", "component-target", "page-link", "include-ring", "frontmatter") else [(name, line)]
            same(ids(checked(top, text, path="README.adoc")), (wanted, []), name)
        same(ids(checked(top, "= T\n\nxref:nowhere.adoc[x] image:nowhere.png[] include::x[] <<x>>\n", path="new.adoc")), ([], []))
    with shop({"docs/antora.yml": ("real.yml",)}) as top:
        same(ids(checked(top, "= T\n\nxref:nowhere.adoc[x]\n")), ([], []), "what a component holds is not known")


@case
def case_crlf_bom():
    with shop() as top:
        for text in [text for text, _ in TRAPS.values()] + [REAL]:
            windows = b"\xef\xbb\xbf" + text.replace("\n", "\r\n").encode()
            same(ids(checked(top, windows)), ids(checked(top, text)), text[:60])
            same(ids(checked(top, windows, old=text))[0], [], "a file whose line ends changed is not the run's")
        lay(top, {PAGE: b"\xef\xbb\xbf= T\r\n\r\nW\xf6rds.\r\n"})
        same(called("keep", "--repo", top, "--state", top + "-state", "--path", PAGE)[0], 0)
        same(kept(state(top + "-state"), PAGE), b"\xef\xbb\xbf= T\r\n\r\nW\xf6rds.\r\n")
        same(called("check", "--repo", top, "--state", top + "-state", "--path", PAGE)[0], 0, "bytes that are no UTF-8 are read as Antora reads them")


@case
def case_big_page():
    def page(lines):
        part = CLEAN.split("\n\n", 1)[1] + "\n----\nx\n----\n\n|===\n| a | b\n\n| 1 | 2\n|===\n\nSee xref:reference:limits.adoc#quotas[x] and [a](b).\n\n"
        return "= T\n\n" + part * (lines // part.count("\n"))
    with shop() as top:
        took = []
        for lines in (20000, 40000, 20000, 40000):
            text = page(lines)
            begun = time.process_time()
            said = checked(top, text, old=text.replace("Select *Send*.", "Send."))
            same((len(said["failed"]), len(said["reported"]), said["more"]["failed"]), (0, ROWS_CAP, 0))
            true(said["more"]["reported"] > 100, said["more"])
            took.append(time.process_time() - begun)
        said = checked(top, "= T\n\n" + "[a](b)\n\n" * 400)
        same((len(said["failed"]), said["more"]), (ROWS_CAP, {"failed": 200, "reported": 0}))
        true(min(took[1], took[3]) <= 3 * min(took[0], took[2]), "seconds: %s" % took)


@case
def case_crafted_texts():
    long, begun = 250000, time.monotonic()
    for part in ("{set:", "{a", "(", "(a)", "(a", "<a", "<a>", "&a", "&" + "a" * 45, ": ", "a:: ", "a--", "[", "]", "\\", " ", "a.", "'a", "=", "\"a\" "):
        for place in ("cell", "alt"):
            literal(place, part * (long // len(part)) + "a")
    true(time.monotonic() - begun < 40, "%d seconds" % (time.monotonic() - begun))


@case
def case_crafted_pages():
    """A page made to be slow costs a bounded time."""
    long = 100000
    texts = ["[" * long, "[a](" * (long // 4), "`" * long, "` a" * (long // 3), "`a " * (long // 3), "pass:[" * (long // 6), "pass:c[" * (long // 7), "+++" * (long // 3), "+++ a " * (long // 6),
             "xref:a" * (long // 6), "xref:a[" * (long // 7), "https://a[" * (long // 10), "<<" * (long // 2), "<<a " * (long // 4), "{" * long, "{a" * (long // 2), "{set:" * (long // 5),
             "[[a" * (long // 3), "[#" * (long // 2), "image::" + "a" * long + "[", "a " * (long // 2), " " * long + "a", "a" + " " * long + "a", "\\" * long, "a:" * (long // 2), "a:: " * (long // 4),
             "|===\n" + "|" * long + "\n|===", "|===\n" + "a|" * (long // 2) + "\n|===", "[cols=\"" + "1," * (long // 2) + "\"]\n|===\n| a\n|===", "\n".join("=" * (4 + at) for at in range(700)),
             "\n".join("----\n====" for _ in range(8000)), "\n".join("-" * (4 + at % 50) for at in range(10000)), ". a\n\n" * 8000, ". a\n+\n" * 8000, "* " * (long // 2), "\n".join("." * (1 + at % 500) + " a" for at in range(5000)),
             "// x\n" * 20000, ":a: " + "b \\\n" * 20000, "= " * (long // 2), "[a]\n" * 20000, "[" + "a," * (long // 2) + "]\nx", "image:a[" + "a," * (long // 2) + "]", "https://a.b[" + "a=b," * (long // 4) + "]", "\"" * long,
             "https://a.b[\"" + "\\\"" * (long // 2) + "]", "include::partial$help.adoc[]\n" * 10000, "xref:nowhere.adoc[x]\n" * 10000, "a{b}" * (long // 4), "|===\na|\n" * 300, "''''" * (long // 4), "--\n" * 50000]
    with shop() as top:
        for text in texts:
            for old in (None, text[:len(text) // 2]):
                begun = time.monotonic()
                checked(top, "= T\n\n" + text + "\n", old=old)
                true(time.monotonic() - begun < 20, "%r took %.1f s" % (text[:30], time.monotonic() - begun))


# --- whether Antora is here, and whether the build read the page

INSTALLED = {"node_modules/antora/package.json": '{"name": "antora", "version": "3.2.3"}', "node_modules/.bin/antora": ("../antora/bin/antora",)}


def tool_of(top, command):
    with tempfile.TemporaryDirectory(prefix="adoc-page-") as place:
        lay(place, {"command": command})
        code, said, err = called("tool", "--repo", top, "--from", os.path.join(place, "command"))
        same((code, err), (0, ""), command)
        same(list(said), ["tool", "here", "why", "image"])
        return said["tool"], said["here"], said["why"], said["image"]


HERE_IT_IS, WOULD_INSTALL = ("antora", True, None, None), ("antora", False, "npx-would-install", None)


@case
def case_npx_with_a_copy():
    with shop(dict(INSTALLED, **{"site/p.yml": "x: 1\n", "package.json": '{"scripts": {"build": "npx antora p.yml", "docs": "antora p.yml", "deep": "npm run build"}}'})) as top:
        for command in ("npx antora p.yml", "npx antora p.yml\n", "cd site && npx antora p.yml", "npx antora --log-failure-level=error --asciidoc-sourcemap 'p.yml'", "npx --yes antora p.yml",
                        "npx --no-install antora p.yml", "CI=true npx antora p.yml", "env CI=true npx antora p.yml", "npm exec -- antora p.yml", "npx -p antora antora p.yml",
                        "npm run build", "npm run build -- --quiet", "pnpm build", "yarn run docs", "cd site && npm run deep", "npx antora p.yml && echo done", "pnpm exec antora p.yml"):
            same(tool_of(top, command), HERE_IT_IS, command)


@case
def case_npx_without():
    for more in ({}, {"package-lock.json": "{}"}, {"node_modules/other/package.json": "{}"}):
        with shop(dict({"site/p.yml": "x: 1\n", "package.json": '{"scripts": {"build": "npx antora p.yml", "site": "cd site && npx antora p.yml"}}'}, **more)) as top:
            for command in ("npx antora p.yml", "cd site && npx antora p.yml", "npx --yes antora@3.2.3 p.yml", "npx -p antora antora p.yml", "npm run build", "pnpm build", "yarn build", "npm run site",
                            "npm exec antora p.yml", "pnpm dlx antora p.yml"):
                same(tool_of(top, command), WOULD_INSTALL, command)
    with shop(INSTALLED) as top:
        same(tool_of(top, "pnpm dlx antora p.yml"), WOULD_INSTALL, "it installs, whatever is here")
    with tempfile.TemporaryDirectory(prefix="adoc-page-") as place, shop() as top:  # a copy above the repository is not looked for
        os.rename(top, os.path.join(place, "repo"))
        lay(place, INSTALLED)
        same(tool_of(os.path.join(place, "repo"), "npx antora p.yml"), WOULD_INSTALL)
        os.rename(os.path.join(place, "repo"), top)


@case
def case_npx_version():
    with shop(INSTALLED) as top:
        for spec in ("3.2.3", "3.2", "3", "3.x", "^3.1", "~3.2.1", "^3", "3.2.x"):
            same(tool_of(top, "npx antora@%s p.yml" % spec), HERE_IT_IS, spec)
        for spec in ("3.1", "3.2.4", "2", "^4", "~3.1.2", "^3.3", "3.2.3-beta.1"):
            same(tool_of(top, "npx antora@%s p.yml" % spec), ("antora", False, "other-version", None), spec)
        for spec in ("latest", "testing"):  # npx asks the registry which version that is
            same(tool_of(top, "npx antora@%s p.yml" % spec), WOULD_INSTALL, spec)
        same(tool_of(top, "npx antora@'>=3 <4' p.yml"), ("antora", None, "cannot-tell", None))
    with shop({"node_modules/antora": (".store/antora",), "node_modules/.bin/antora": ("../antora/x",)}) as top:
        same(tool_of(top, "npx antora p.yml"), HERE_IT_IS)
        same(tool_of(top, "npx antora@3.2.3 p.yml"), ("antora", None, "cannot-tell", None), "the version stands behind a link")


@case
def case_recorded_command():
    """The command /docs-profile records for a component, as its component-profile.md words it: /docs-write and /docs-verify take it as they
    stand, whose checks a quoted path would stop, and Antora is found in the folder it runs in."""
    text = _of_the_plugin("references", "docs-profiles", "component-profile.md")
    rule = text[text.index("**The command** is the first of these"):]
    commands = [line.strip() for line in rule.split("```\n", 2)[1].splitlines() if line.strip()]
    same(commands, ["npx antora --log-failure-level=error --asciidoc-sourcemap antora-playbook.yml",
                    "cd website && npx antora --log-failure-level=error --asciidoc-sourcemap antora-playbook.yml"])
    classes = _of_the_plugin("references", "docs-iteration", "backlog-run.md")
    program = classes[classes.index("**The class test**"):].split("python3 -I -X utf8 -c '", 1)[1].split("' '<class>' '<value>'", 1)[0]

    def takes(name, value):
        done = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", program, name, value], stdin=subprocess.DEVNULL, timeout=60)
        return "'" not in value and done.returncode == 0  # a value that holds a quote is in no class

    for name in ("docs-write.md", "docs-verify.md"):
        text = _of_the_plugin("commands", name)
        true("holds a ', which no check of this run can take" in text and "to the class test's `command`" in text,
             "%s still stops at a recorded command that holds a quote: the reason component-profile.md gives" % name)
    for command in commands:
        true(takes("command", command), command)
    true(takes("tool", "npx") and takes("rel-path", "website"), "the tool, and the folder the command changes to")
    true(not takes("command", commands[0].replace("antora-playbook.yml", "'antora-playbook.yml'")), "in quotes it would stop them")
    files = {"antora-playbook.yml": "x: 1\n", "website/antora-playbook.yml": "x: 1\n"}
    with shop(dict(INSTALLED, **files)) as top:
        same([tool_of(top, command) for command in commands], [HERE_IT_IS, HERE_IT_IS])
    with shop(dict({"website/" + path: text for path, text in INSTALLED.items()}, **files)) as top:
        same([tool_of(top, command) for command in commands + ["npx antora website/antora-playbook.yml"]],
             [WOULD_INSTALL, HERE_IT_IS, WOULD_INSTALL], "a copy beside the playbook is found from there alone")


@case
def case_playbooks_of_a_profile():
    """The program in component-profile.md that finds the playbooks, which rests on Tree, playbook_answer and Unread."""
    text = _of_the_plugin("references", "docs-profiles", "component-profile.md")
    program = text[text.index("A program finds each Antora playbook"):].split("<<'EOF'\n", 1)[1].split("\nEOF\n", 1)[0]

    def found(top):
        done = subprocess.run([sys.executable, "-I", "-X", "utf8", "-", os.path.join(HERE, "adoc-page.py"), top], input=program.encode("utf-8"),
                              capture_output=True, timeout=60)
        return json.loads(done.stdout) if done.returncode == 0 else done.returncode

    book, odd = "content:\n  sources:\n  - url: .\n", "a;touch x;.yml"
    with shop({"mkdocs.yml": "site_name: x\n", "ci/sources.yml": "sources: [a]\n", "old.yml": "content: |\n  sources: x\n"}) as top:
        planted_git(top, "add", "-A")
        same(found(top), {"playbooks": [], "refused": 0}, "none is a playbook")
    with shop({"site.yml": book, "docs/p.yaml": "antora: {extensions: [./x.js]}\ncontent: {sources: [{url: 'https://u:key@example.org/a/b.git'}]}\n",
               "docs/package.json": '{"devDependencies": {"@antora/cli": "^2.3.4"}}', "package.json": '{"dependencies": {"antora": "3.2.3"}}',
               odd: book, "a b/p.yml": book, "docs/-p.yml": book, "$(touch y).yml": book, "node_modules/x/p.yml": book, "linked.yml": ("site.yml",),
               "new.yml": book}) as top:
        planted_git(top, "add", "-A", "-f", "--", ".", ":(exclude)new.yml")
        same(found(top), {"playbooks": [{"path": "docs/p.yaml", "extensions": True, "remote": ["https://example.org/a/b.git"], "antora": "^2.3.4"},
                                        {"path": "site.yml", "extensions": False, "remote": [], "antora": "3.2.3"}], "refused": 4},
             "one git does not track, one in node_modules/ and one behind a link are none")
        true(not {"x", "y"} & set(os.listdir(top)), "no name is run")
    with shop(git=False) as top:
        same(found(top), 3, "git's failure is no empty list")


@case
def case_other_commands():
    scripts = {"build": "vitepress build docs", "loop": "npm run loop", "two": "npm run a && npx antora p.yml", "odd": 3, "pre": "npm ci && npx antora p.yml", "many": "npm run many && " * 400 + "true"}
    with shop({"package.json": json.dumps({"scripts": scripts})}) as top:
        for command, tool in (("mkdocs build", "mkdocs"), ("npx docusaurus build", "docusaurus"), ("docker run squidfunk/mkdocs-material build", "docker"), ("npm run build", "vitepress"),
                              ("make docs", "make"), ("npx @scope/tool x", "@scope/tool"), ("npm run none", "npm"), ("npm ci", "npm"), ("docker run -v \"$PWD\":/docs --rm -it node:20 npm run build", "docker"),
                              ("hugo --minify | tee log", "hugo"), ("npm run odd", "npm"), ("yarn", "yarn"), ("docker compose run docs", "docker"), ("npm run loop", None), ("npm run many", None), ("$(id) x", None), ("", None),
                              ("npx 'a;b' x", None)):
            same(tool_of(top, command), (tool, None, None, None), command)
        for command in ("antora p.yml", "./node_modules/.bin/antora p.yml", "antora --fetch p.yml", "env -u URL antora p.yml", "env -u URL CI=true antora p.yml"):
            same(tool_of(top, command), ("antora", None, None, None), command)
        for command, image in (("docker run --rm antora/antora:3.2.3 p.yml", "antora/antora:3.2.3"),
                               ("docker run -u $(id -u) -v $PWD:/antora:Z --rm -t antora/antora antora-playbook.yml", "antora/antora"),
                               ("docker run -u \"$(id -u):$(id -g)\" -v \"$(pwd)\":/antora --rm antora/antora:3.2 --stacktrace p.yml", "antora/antora:3.2"), ("docker run -u 1000 -v \"$PWD\":/antora:Z --rm -t antora/antora p.yml", "antora/antora"),
                               ("podman run --name=x --volume a:b registry.example.com:5000/docs/antora@sha256:ab12 p.yml", "registry.example.com:5000/docs/antora@sha256:ab12"),
                               ("docker run --rm node:22 npx antora p.yml", "node:22")):
            same(tool_of(top, command), ("antora", None, "container", image), command)
        for command in ("npx antora p.yml\nrm -rf x", "npm ci && npx antora p.yml", "npm run pre", "npx --weird antora p.yml", "npx antora 'p.yml", "cd ../x && npx antora p.yml", "cd \"$X\" && npx antora p.yml",
                        "docker run --rm '$(id)/antora' p.yml", "docker run --odd x antora/antora p.yml", "docker compose run antora", "npx antora $(cat x) `id`"):
            found = tool_of(top, command)
            same(found[1:], (None, "cannot-tell", None), command)


SITE = "build/site"
OWN = SITE + "/shop/2.1/try.html"  # the page's own file
NEW_PAGE = "= Place an order\n:description: What it is.\n\nYou place an order on the page of all your orders.\n"


def html_of(words):
    return "<html><head><title>T</title></head><body><nav><a href='x'>Home</a></nav><article><p>%s</p></article></body></html>" % words


@contextlib.contextmanager
def built_shop(more=None, git=True):
    """(top, a function that calls built over PAGE) for a repository whose page was kept before the run wrote NEW_PAGE."""
    with shop(dict({"site.yml": PLAYBOOK.replace("start_path: site\n", "start_path: docs\n").replace("site-flat", "help")}, **(more or {})), git=git) as top:
        place = top + "-state"
        same(called("keep", "--repo", top, "--state", place, "--path", PAGE)[0], 0)
        lay(top, {PAGE: NEW_PAGE})

        def call(when, *args, site=SITE, path=PAGE):
            code, said, err = called("built", "--repo", top, "--state", place, "--site", site, "--path", path, when, *args)
            same(code, 0, err)
            return said
        yield top, call


def proof(answer):
    return answer["proved"], [page["why"] for page in answer["pages"]], answer.get("proved-earlier")


@case
def case_proved_by_added_words():
    sentences = {  # the page's one sentence, and how the site shows it
        "You place an order on the page of all your orders.": "You place an order on the <em>page</em> of all your orders.",
        "It's the shop's order -- don't send it twice... ever.": "It&#8217;s the shop&#8217;s order&#8201;&#8212;&#8201;don&#8217;t send it twice&#8230;&#8203; ever.",
        "Öffnen Sie die Seite mit allen Bestellungen (alle).": "Öffnen Sie die\nSeite mit  allen Bestellungen (alle).",
        ". Open *Orders*, then wait for the list of orders to load.": "Open <strong>Orders</strong>, then wait for the list of orders to load.",
        "Order it. A box is sent by i) post or 2. by hand.": "Order it. A box is sent by i) post or 2. by hand.",
        "1. Open *Orders* and wait for the list.\n   a. Take one order.": "Open <strong>Orders</strong> and wait for the list.</p><ol><li><p>Take one order.",
        "| 1 | An order that has not been sent yet": "1</p></td><td><p>An order that has not been sent yet"}
    for source, shown in sentences.items():
        with built_shop() as (top, call):
            lay(top, {PAGE: "= T\n\n%s\n" % source, OWN: html_of("Words of the old site.")})
            same(call("--before"), {"pages": [{"path": PAGE, "words": 1}]}, source)
            lay(top, {OWN: html_of(shown)})
            same(call("--after"), {"proved": True, "pages": [{"path": PAGE, "proved": True, "why": None}]}, source)
    with built_shop() as (top, call):  # no site yet, the first build
        same(call("--before")["pages"][0]["words"], 1)
        lay(top, {OWN: html_of("You place an order on the page of all your orders.")})
        same(proof(call("--after")), (True, [None], None))
    three = "= T\n\nThe first sentence that the run wrote.\n\nThe second sentence that the run wrote.\n\nThe third sentence that ends in an order cancel\n"
    for shown, wanted in (("The first sentence that the run wrote.", "in-part"), ("Nothing of them.", "not-built"),
                          ("The first sentence that the run wrote. The second sentence that the run wrote. The third sentence that ends in an order cancelled", "in-part"),
                          ("The first sentence that the run wrote. The second sentence that the run wrote. The third sentence that ends in an order cancel", None)):
        with built_shop() as (top, call):
            lay(top, {PAGE: three, OWN: html_of("Old.")})
            same(call("--before")["pages"][0]["words"], 3)
            lay(top, {OWN: html_of(shown)})
            same(proof(call("--after")), (wanted is None, [wanted], None), shown)


@case
def case_proved_without_blanks():
    """Chinese and Japanese, whose words no blank parts, and a sentence with a word of another script in it."""
    for source, shown in (("您可以在订单页面上*取消*尚未发货的订单。", "您可以在订单页面上<strong>取消</strong>尚未发货的订单。"),
                          ("注文ページで、まだ発送されていない注文をキャンセルできます。", "注文ページで、まだ発送されていない注文をキャンセルできます。"),
                          ("打开Orders页面，选择要取消的订单，然后点击发送。", "打开Orders页面，选择要取消的订单，然后点击发送。")):
        for site, wanted in ((shown, None), (shown[:4] + shown[-4:], "not-built")):
            with built_shop() as (top, call):
                lay(top, {PAGE: "= T\n\n%s\n" % source, OWN: html_of("旧的页面")})
                same(call("--before")["pages"][0]["words"], 1, source)
                lay(top, {OWN: html_of(site)})
                same(proof(call("--after")), (wanted is None, [wanted], None), source)


@case
def case_proved_by_a_few_words():
    """An edit of less than five words in a row is found by the words beside it, where the playbook takes the page; where it is
    not, or the playbook is not known, nothing is said."""
    long = "As long as the shop has not sent it, an order can be cancelled within %s hours."
    steps = "= T\n\n. Open *Orders*.\n. Select *Cancel*.\n%s. Close it.\n. Go home.\n"
    show = "<ol><li><p>Open <strong>Orders</strong>.</p></li><li><p>Select <strong>Cancel</strong>.</p></li>%s<li><p>Close it.</p></li><li><p>Go home.</p></li></ol>"
    chinese = "= T\n\n您可以在%s小时内取消尚未发货的订单。\n"
    for old, new, before, after, wanted in (
            ("= T\n\n%s\n" % long % 24, "= T\n\n%s\n" % long % 48, long % 24, long % 48, None),
            ("= T\n\n%s\n" % long % 24, "= T\n\n%s\n" % long % 48, long % 24, long % 24, "not-built"),
            (steps % "", steps % ". Wait.\n", show % "", show % "<li><p>Wait.</p></li>", None),
            (steps % "", steps % ". Wait.\n", show % "", show % "", "no-words"), (steps % ". Wait.\n", steps % "", show % "<li><p>Wait.</p></li>", show % "", None),
            (steps % "", steps % ". Wait.\n", show % "", show % "<li><p>Wait. <i>1</i></p></li>", None),
            (chinese % "二十四", chinese % "四十八", chinese % "二十四", chinese % "四十八", None),
            ("= T\n\nWords.\n", "= T\n\nMore words.\n", "Words.", "More words.", "no-words")):
        with built_shop() as (top, call):
            place = top + "-few"
            lay(top, {PAGE: old, OWN: html_of(before)})
            same(called("keep", "--repo", top, "--state", place, "--path", PAGE)[0], 0)
            lay(top, {PAGE: new})
            ask = lambda when, *more: called("built", "--repo", top, "--state", place, "--site", SITE, "--path", PAGE, when, *(more or ("--playbook", "site.yml")))[1]
            ask("--before")
            lay(top, {OWN: html_of(after)})
            if old.startswith("= T\n\n."):
                same(proof(ask("--after", "--playbook", "nowhere.yml")), (False, ["no-words"], None), "no playbook to go by: " + new)
            same(proof(ask("--after")), (wanted is None, [wanted], None), new + after)
            if wanted is None:
                ask("--before")
                lay(top, {OWN: html_of(after + " ")})
                same(proof(ask("--after")), (True, [None], True), "built once more")


OLD_SHOWS = {  # what a run changed, and why a build that read the old page shows it too; in a third place other files of the module, before and after
    "a comment gone": (". Open Orders now.\n// ask legal\n. Select *Cancel*.\n. Close it.", ". Open Orders now.\n. Select *Cancel*.\n. Save it."),
    "a role gone": ("Open Orders now.\n\n[.lead]\nSelect Cancel then.\n\nClose it.", "Open Orders now.\n\nSelect Cancel then.\n\nSave it."),
    "an index term gone": ("Open Orders now.\n(((orders)))\nSelect Cancel then.\n\nClose it.", "Open Orders now.\nSelect Cancel then.\n\nSave it."),
    "a step that the other branch never had": (". Open Orders.\n. Wait.\n. Select *Cancel*.\n. Go home.", ". Open Orders.\n. Select *Cancel*.\n. Go home."),
    "a condition gone": ("Open Orders now.\n\nifdef::nobody[]\nWords.\nendif::[]\n\nSelect Cancel then.", "Open Orders now.\n\nSelect Cancel then."),
    "a link's target gone": ("You see it on xref:orders/cancel.adoc[the page of all orders] of the shop.", "You see it on the page of all orders of the shop."),
    "a role in a line gone": ("Take a look at [.new]#the page of all orders# of the shop.", "Take a look at the page of all orders of the shop."),
    "a name written out": ("You see all of them in the {product} of the shop now.", "You see all of them in the Order Desk of the shop now."),
    "a page's title written out": ("To take an order back again, see xref:orders/cancel.adoc[] for the way.", "To take an order back again, see Cancel an order for the way."),
    "a partial written out": ("Words.\n\ninclude::partial$help.adoc[]", "Words.\n\nAsk the person who runs your order desk."),
    "a partial of an unknown name written out": ("Words.\n\ninclude::{desk}[]", "Words.\n\nAsk the person who runs your order desk."),
    "two lines made one": ("You place an order on\n// the page\nthe page of all orders.", "You place an order on the page of all orders."),
    "a sentence brought in from a partial": ("Words.\n\ninclude::partial$year.adoc[]", "Words.\n\nAn order that was sent stays there for a year.\n\ninclude::partial$year.adoc[]",
                                             {"partials/year.adoc": ("An order that was sent stays there for a year.\n\nMore of it.\n", "More of it.\n")}),
    "a sentence that a partial has too": ("Words.\n\ninclude::partial$help.adoc[]", "Words.\n\ninclude::partial$help.adoc[]\n\nAsk the person who runs your order desk."),
    "a heading in the words of the menu": ("Words.", "Words.\n\n== How to take an order back again\n\nMore."),
    "a heading in a title that the menu has of its own": ("Words.", "Words.\n\n== All that you can do with a box\n\nMore."),
    "a heading in a title that the menu shows": ("Words.", "Words.\n\n== Everything about the orders of a year\n\nMore."),
    "a title that a link of the page shows": ("See xref:year.adoc[].", "See xref:year.adoc[].\n\n== Everything about the orders of a year\n\nMore."),
    "a link with a long address written out": ("You see it on https://example.com/x?%s[the page of all orders] of the shop." % "&".join("a%d=%d" % (at, at) for at in range(20)),
                                               "You see it on the page of all orders of the shop."),
}
OLD_BESIDE = {  # what stands beside them in their module, and is not changed
    "pages/year.adoc": "= Everything about the orders of a year\n\nWords.\n",
    "pages/box.adoc": "= Boxes\n:navtitle: All that you can do with a box\n\nWords.\n",
    "menu.adoc": "* xref:index.adoc[]\n* xref:orders/cancel.adoc[How to take an order back again]\n* xref:year.adoc[]\n* xref:box.adoc[]\n",
}


@case
def case_an_old_page_proves_no_edit():
    """What a build shows that read the page as it was, on another branch say, is no proof, whether a site stood there before or not.
    scripts/antora/check-sample.py's old-page-proves-nothing has Antora build the same texts."""
    where = "docs/modules/ROOT/"
    for name, (old, new, *more) in OLD_SHOWS.items():
        for before in (None, "Another page stood here."):
            with built_shop({where + rel: text for rel, text in OLD_BESIDE.items()}) as (top, call):
                place, files = top + "-old", {where + rel: both for rel, both in dict(*more).items()}
                lay(top, dict({rel: both[0] for rel, both in files.items()}, **{PAGE: "= T\n\n%s\n" % old, OWN: before and html_of(before)}))
                same(called("keep", "--repo", top, "--state", place, "--path", PAGE, *(word for rel in files for word in ("--path", rel)))[0], 0)
                lay(top, dict({rel: both[1] for rel, both in files.items()}, **{PAGE: "= T\n\n%s\n" % new}))
                ask = lambda when: called("built", "--repo", top, "--state", place, "--site", SITE, "--path", PAGE, when)[1]
                ask("--before")
                lay(top, {OWN: html_of(new.replace("Save", "Close").replace("*", "").replace("\n. ", " "))})
                same(proof(ask("--after")), (False, ["no-words"], None), "%s, %s" % (name, before))
    for old, new in (("You see it on xref:orders/cancel.adoc[the page of all orders].", "You see it on xref:orders/cancel.adoc[the page of all orders].\n\nAn order that was sent stays there for a year."),
                     ("You see all of them in the {product} of the shop.", "You see all of them in the {product} of the shop.\n\nTake them off the page of all orders one by one."),
                     ("The orders of the shop are on the page of all orders.", "The orders of a month are all on the page of the shop.")):
        with built_shop() as (top, call):  # and what the old page cannot show does prove one, no playbook given
            place = top + "-new"
            lay(top, {PAGE: "= T\n\n%s\n" % old})
            same(called("keep", "--repo", top, "--state", place, "--path", PAGE)[0], 0)
            lay(top, {PAGE: "= T\n\n%s\n" % new})
            ask = lambda when: called("built", "--repo", top, "--state", place, "--site", SITE, "--path", PAGE, when)[1]
            ask("--before")
            lay(top, {OWN: html_of(new)})
            same(proof(ask("--after")), (True, [None], None), new)


@case
def case_an_old_page_proves_no_partial():
    """A sentence that the run took from the page that takes a partial in, and put into the partial: the old page shows it."""
    part, told = "docs/modules/ROOT/partials/help.adoc", "An order that was sent stays there for a year."
    old = {PAGE: "= T\n\n%s\n\ninclude::partial$help.adoc[]\n" % told, part: "Words.\n"}
    for new, wanted in (({PAGE: "= T\n\ninclude::partial$help.adoc[]\n", part: "Words.\n\n%s\n" % told}, "no-words"),
                        ({PAGE: old[PAGE], part: "Words.\n\nThe desk is open from nine to five.\n"}, None)):
        with built_shop() as (top, call):
            place = top + "-part"
            lay(top, old)
            same(called("keep", "--repo", top, "--state", place, "--path", PAGE, "--path", part)[0], 0)
            lay(top, new)
            ask = lambda when: called("built", "--repo", top, "--state", place, "--site", SITE, "--path", part, when)[1]
            ask("--before")
            lay(top, {OWN: html_of("Words. %s The desk is open from nine to five." % told)})
            same(proof(ask("--after")), (wanted is None, [wanted], None))


@case
def case_a_mark_around_a_word():
    """What the run took out as a run of words and the page still shows, with a mark between them or by a text it takes in, was not taken
    out: such a page is not one that was not built."""
    told = "You place an order on the page of all orders."
    for new, more in (("You place an order on the xref:orders/cancel.adoc[page] of all orders.", {}), ("You place an order on the [.new]#page# of all orders.", {}),
                      ("include::partial$help.adoc[]", {"docs/modules/ROOT/partials/help.adoc": told + "\n"})):
        for playbook in (("--playbook", "site.yml"), ()):
            with built_shop(more) as (top, call):
                place = top + "-mark"
                lay(top, {PAGE: "= T\n\n%s\n" % told, OWN: html_of(told)})
                same(called("keep", "--repo", top, "--state", place, "--path", PAGE)[0], 0)
                lay(top, {PAGE: "= T\n\n%s\n" % new})
                ask = lambda when: called("built", "--repo", top, "--state", place, "--site", SITE, "--path", PAGE, when, *playbook)[1]
                ask("--before")
                lay(top, {OWN: html_of(told + " ")})
                same(proof(ask("--after")), (False, ["no-words"], None), new)


def out_of_reach(top, rel):
    """Makes a file here one that cannot be read, in each way this machine has: too large, and, but for root, of nobody."""
    full = os.path.join(top, rel)
    with open(full, "rb") as fh:
        data = fh.read()
    with open(full, "ab") as out:
        out.write(b"\nWords." * (PAGE_CAP // 7 + 1))
    yield "too large"
    if os.geteuid():
        lay(top, {rel: data})
        os.chmod(full, 0)
        yield "locked"
        os.chmod(full, 0o600)


@case
def case_a_text_that_cannot_be_read():
    """A text of another file that a page shows, and that cannot be read, ends no call. What it says is not known: the old page can have
    shown any words by it."""
    where, told = "docs/modules/ROOT/", "An order that was sent stays there for a year."
    for rel, beside in (("partials/help.adoc", {"partials/help.adoc": told + "\n"}), ("menu.adoc", {"menu.adoc": "* xref:index.adoc[%s]\n" % told}),
                        ("pages/year.adoc", {"pages/year.adoc": "= %s\n\nWords.\n" % told, "menu.adoc": "* xref:year.adoc[]\n"})):
        with shop(dict({where + name: text for name, text in beside.items()}, **{"site.yml": PLAYBOOK.replace("start_path: site\n", "start_path: docs\n")})) as top:
            for way in out_of_reach(top, where + rel):
                text = "= T\n\nWords that stay on the page.%s\n\ninclude::partial$help.adoc[]\n"
                for old, new, playbook, wanted in ((" This sentence is taken out by the run today.", "\n\nThe desk is open from nine to five.", "site.yml", None),
                                                   ("", "\n\n" + told, "site.yml", None), ("", "\n\n" + told, None, "no-words")):
                    place = tempfile.mkdtemp(prefix="adoc-page-state-")
                    try:
                        lay(top, {PAGE: text % old, OWN: None})
                        same(called("keep", "--repo", top, "--state", place, "--path", PAGE)[0], 0)
                        lay(top, {PAGE: text % new})
                        ask = lambda when: called("built", "--repo", top, "--state", place, "--site", SITE, "--path", PAGE, when, *(("--playbook", playbook) if playbook else ()))
                        same(ask("--before")[0], 0, "%s, %s: %r" % (rel, way, old))
                        lay(top, {OWN: html_of("Words that stay on the page. The desk is open from nine to five. " + told)})
                        code, said, err = ask("--after")
                        same((code, err), (0, ""), rel)
                        same(proof(said), (wanted is None, [wanted], None), "%s, %s: %r" % (rel, way, new))
                    finally:
                        shutil.rmtree(place)


@case
def case_the_branch_behind_a_pattern():
    for starts, wanted in (("docs/", "other-branch"), ("'d*'", "other-branch"), ("'{docs,help}'", "other-branch"), ("['*', '!docs']", "not-built"), ("'@(docs)'", None)):
        with built_shop({"main.yml": PLAYBOOK.replace("branches: HEAD\n    start_path: site\n", "branches: main\n    start_paths: %s\n" % starts)}) as (top, call):
            planted_git(top, "symbolic-ref", "HEAD", "refs/heads/work")
            call("--before", "--playbook", "main.yml")
            lay(top, {OWN: html_of("You place an order on the page of all your orders.")})
            same(proof(call("--after", "--playbook", "main.yml"))[1], [wanted], starts)


@case
def case_proved_by_removed_words():
    stays, gone = "Words that stay on the page as they are.", "This sentence is taken out by the run today."
    for text, now, playbook, wanted in (("= T\n\n%s\n" % stays, stays, "site.yml", None), ("= T\n\n%s\n" % stays, stays + gone, "site.yml", "not-built"),
                                        ("= T\n\n%s\n" % stays, "An error in place of the page.", "site.yml", "in-part"), ("= T\n\nFour words, no more.\n", "", "site.yml", "no-words"),
                                        ("= T\n\n%s\n" % stays, stays, None, "no-words")):  # another branch's page may never have held it
        with shop({PAGE: text + "\n%s\n" % gone, OWN: html_of(stays + gone), "site.yml": PLAYBOOK.replace("start_path: site\n", "start_path: docs\n")}) as top:
            place = top + "-state"
            same(called("keep", "--repo", top, "--state", place, "--path", PAGE)[0], 0)
            lay(top, {PAGE: text})
            call = lambda when: called("built", "--repo", top, "--state", place, "--site", SITE, "--path", PAGE, when, *(["--playbook", playbook] if playbook else []))[1]
            same(call("--before")["pages"][0]["words"], 1)
            lay(top, {OWN: html_of(now)})
            same(proof(call("--after")), (wanted is None, [wanted], None), now)


@case
def case_only_the_page_itself_proves():
    """What no build read is not proved, whatever else in the site shows its words."""
    ours, usual = "You place an order on the page of all your orders.", "Before you begin, make sure that you have signed in."
    other = SITE + "/shop/2.1/index.html"
    main = {"main.yml": PLAYBOOK.replace("branches: HEAD", "branches: main").replace("start_path: site\n", "start_path: docs\n")}
    for text, words in ((NEW_PAGE, 1), (NEW_PAGE + "\n%s\n\nA third sentence of the page's own.\n" % usual, 3)):
        with built_shop(main) as (top, call):  # a build of main into a new folder, where an old page holds a sentence of ours
            planted_git(top, "symbolic-ref", "HEAD", "refs/heads/work")
            lay(top, {PAGE: text})
            same(call("--before")["pages"][0]["words"], words)
            lay(top, {other: html_of(ours + usual)})
            same(proof(call("--after", "--playbook", "main.yml")), (False, ["other-branch"], None))
            same(proof(call("--after")), (False, ["not-built"], None))
            lay(top, {OWN: html_of(ours + usual + "A third sentence of the page's own.")})
            same(proof(call("--after", "--playbook", "main.yml")), (False, ["other-branch"], None), "no build of main reads the page that stands on work")
    with built_shop() as (top, call):  # one sentence on two pages, and a playbook that names the component of one alone
        two = "help/pages/try.adoc"
        same(called("keep", "--repo", top, "--state", top + "-state", "--path", two)[0], 0)
        lay(top, {two: NEW_PAGE})
        both = lambda when: called("built", "--repo", top, "--state", top + "-state", "--site", SITE, "--path", PAGE, "--path", two, when)[1]
        same([page["words"] for page in both("--before")["pages"]], [1, 1])
        lay(top, {OWN: html_of(ours)})
        same(proof(both("--after")), (False, [None, "not-built"], None))
        both("--before")
        lay(top, {OWN: html_of(ours), SITE + "/help/try.html": html_of(ours)})
        lay(top, {"shop.yml": "content:\n  sources:\n  - url: .\n    start_path: docs\n"})
        code, said, _ = called("built", "--repo", top, "--state", top + "-state", "--site", SITE, "--path", PAGE, "--path", two, "--after", "--playbook", "shop.yml")
        same(proof(said)[1], ["no-words", "not-built"], "a component the playbook does not name")
        both("--before")
        lay(top, {SITE + "/help/try.html": html_of(ours)})
        same(proof(both("--after"))[1], ["not-built", "no-words"], "a page proved before is not proved by a build that left it as it was")
    with shop({"site.yml": PLAYBOOK.replace("start_path: site\n", "start_path: docs\n")}) as top:  # the one playbook takes the component no more since the look
        ask = lambda verb, *args: called(verb, "--repo", top, "--state", top + "-state", *args, "--path", PAGE)
        same(ask("keep")[0], 0)
        lay(top, {PAGE: NEW_PAGE})
        same(ask("built", "--site", SITE, "--before")[1]["pages"][0]["words"], 1)
        lay(top, {OWN: html_of(ours), "site.yml": PLAYBOOK.replace("start_path: site\n", "start_path: help\n")})
        same(proof(ask("built", "--site", SITE, "--after")[1]), (False, ["not-built"], None))
    stays = "Words that stay on the page as they are."
    for rest in ({OWN: None, other: html_of("x")}, {OWN: None}):  # the page is gone from the site, or the site is empty
        with shop({PAGE: "= T\n\n%s\n\nThis sentence is taken out by the run today.\n" % stays, OWN: html_of(stays + "This sentence is taken out by the run today.")}) as top:
            place = top + "-state"
            same(called("keep", "--repo", top, "--state", place, "--path", PAGE)[0], 0)
            lay(top, {PAGE: "= T\n\n%s\n" % stays})
            call = lambda when: called("built", "--repo", top, "--state", place, "--site", SITE, "--path", PAGE, when)[1]
            same(call("--before")["pages"][0]["words"], 1)
            lay(top, rest)
            same(proof(call("--after")), (False, ["not-built" if other in rest else "no-site"], None))
    with built_shop() as (top, call):  # proved once, then no build after the next edit
        call("--before")
        lay(top, {OWN: html_of(ours)})
        same(proof(call("--after")), (True, [None], None))
        lay(top, {PAGE: NEW_PAGE + "\nOne more sentence that the run wrote.\n"})
        same(call("--before")["pages"][0]["words"], 1)
        same(proof(call("--after")), (False, ["not-built"], None))
        lay(top, {OWN: html_of(ours)})
        same(proof(call("--after")), (False, ["not-built"], None), "written again, and not from the page as it stands")
        planted_git(top, "symbolic-ref", "HEAD", "refs/heads/work")
        lay(top, {OWN: html_of(ours + "One more sentence that the run wrote.")})
        same(proof(call("--after")), (False, ["other-branch"], None), "the branch was changed since the look before the build")


@case
def case_own_file():
    """Where a page's own file stands in the site, by its component's version, its module and the playbook's addresses."""
    shown = html_of("You place an order on the page of all your orders.")
    urls = {"latest.yml": PLAYBOOK + "urls:\n  latest_version_segment: latest\n", "none.yml": PLAYBOOK + "urls:\n  latest_version_segment: ''\n", "tag.yml": PLAYBOOK + "urls:\n  latest_version_segment: &x y\n",
            "next.yml": PLAYBOOK + "urls:\n  latest_prerelease_version_segment: next\n"}
    urls = {name: text.replace("start_path: site\n", "start_path: docs\n") for name, text in urls.items()}
    rows = (("shop/2.1/try.html", "", True), ("shop/2.1/try/index.html", "", True), ("shop/1.0/try.html", "", False), ("shop/latest/try.html", "", False), ("shop/latest/try.html", "latest.yml", True),
            ("shop/2.1/try.html", "latest.yml", True), ("shop/1.0/try.html", "latest.yml", False), ("shop/try.html", "none.yml", True), ("shop/try.html", "", False), ("shop/y/try.html", "tag.yml", False),
            ("shop/next/try.html", "next.yml", True), ("help/try.html", "", False), ("x/shop/2.1/try.html", "", False), ("shop/2.1/reference/try.html", "", False), ("shop/2.1/a/try.html", "", False), ("try.html", "", False))
    for path, playbook, wanted in rows:
        with built_shop(urls) as (top, call):
            call("--before")
            lay(top, {SITE + "/" + path: shown})
            same(proof(call("--after", *(["--playbook", playbook] if playbook else []))), (wanted, [None if wanted else "not-built"], None), "%s %s" % (path, playbook))
    index, deep = "docs/modules/ROOT/pages/a/index.adoc", "docs/modules/reference/pages/b/c.adoc"
    for text, page, path, wanted in (
            ("name: shop\nversion: true\n", PAGE, "shop/main/try.html", True), ("name: shop\nversion: true\n", PAGE, "shop/reference/try.html", False), ("name: shop\nversion: ~\n", PAGE, "shop/try.html", True),
            ("name: shop\nversion: ~\n", PAGE, "shop/2.1/try.html", False), ("name: ROOT\nversion: '1'\n", PAGE, "1/try.html", True), ("name: ROOT\nversion: ~\n", PAGE, "try.html", True),
            ("name: 'a b'\nversion: '1'\n", PAGE, "a b/1/try.html", False), ("name: shop\nversion: '1'\n", index, "shop/1/a/index.html", True), ("name: shop\nversion: '1'\n", index, "shop/1/a/index/index.html", False),
            ("name: shop\nversion: '1'\n", deep, "shop/1/reference/b/c.html", True), ("name: shop\nversion: '1'\n", deep, "shop/1/b/c.html", False)):
        with built_shop({"docs/antora.yml": text}) as (top, call):
            same(called("keep", "--repo", top, "--state", top + "-state", "--path", page)[0], 0)
            lay(top, {page: NEW_PAGE})
            call("--before", path=page)
            lay(top, {SITE + "/" + path: shown})
            same(proof(call("--after", path=page)), (wanted, [None if wanted else "not-built"], None), "%s: %s" % (text, path))
    with built_shop({"docs/antora.yml": "name: shop\n"}) as (top, call):  # the playbook's version: which of two files is ours cannot be told
        call("--before")
        lay(top, {SITE + "/shop/1/try.html": shown, SITE + "/shop/2/try.html": shown})
        same(proof(call("--after")), (False, ["not-built"], None))
    two = {"v3/antora.yml": "name: shop\nversion: '3'\n", "v3/modules/ROOT/pages/try.adoc": "= Try\n", "v3.yml": "content:\n  sources:\n  - url: .\n    start_path: v3\n"}
    for more, wanted in (({}, True), (two, False), (dict(two, **{"v3.yml": None}), True),  # the last: no playbook takes it
                          (dict(two, **{"v3/modules/ROOT/pages/try.adoc": None, "v3/modules/reference/pages/try.adoc": "= Try\n"}), True)):
        with built_shop(dict(urls, **more)) as (top, call):  # latest is another version's, where one here holds that page too
            call("--before")
            lay(top, {SITE + "/shop/latest/try.html": shown})
            same(proof(call("--after", "--playbook", "latest.yml")), (wanted, [None if wanted else "not-built"], None), "%s" % sorted(more))
    with built_shop({"docs/antora.yml": "name: ROOT\n"}) as (top, call):  # a page of the component help is none of ROOT's
        call("--before")
        lay(top, {SITE + "/help/try.html": shown})
        same(proof(call("--after")), (False, ["not-built"], None))
        lay(top, {SITE + "/next/try.html": shown})
        same(proof(call("--after")), (True, [None], None))
    for later in (NEW_PAGE + "\nA new sentence that no build has read.\n", None):  # the page as it stands is not the one the build read
        with built_shop() as (top, call):
            call("--before")
            lay(top, {OWN: shown, PAGE: later})
            same(proof(call("--after")), (False, ["not-built"], None))
    with built_shop(urls) as (top, call):  # the look before the build knew no playbook, and the words were there already
        lay(top, {SITE + "/shop/latest/try.html": shown})
        call("--before")
        lay(top, {SITE + "/shop/latest/try.html": shown})
        same(proof(call("--after", "--playbook", "latest.yml")), (False, ["no-words"], None))


@case
def case_partial_and_navigation():
    partial, menu = "docs/modules/ROOT/partials/help.adoc", "docs/modules/ROOT/menu.adoc"
    index, taker = "docs/modules/ROOT/pages/index.adoc", "docs/modules/reference/pages/limits.adoc"
    line = "One more line of the partial's own."
    vague = {"docs/modules/ROOT/pages/vague.adoc": "= Vague\n\ninclude::partial$help.adoc[]\n\ninclude::partial$gone.adoc[]\n"}
    with shop({**vague, index: "= Orders\n\nWords.\n\ninclude::partial$help.adoc[]\n", taker: "= Limits\n\n%s\n\ninclude::ROOT:partial$help.adoc[]\n" % line}) as top:
        place = top + "-state"
        same(called("keep", "--repo", top, "--state", place, "--path", partial, "--path", menu, "--path", "docs/modules/ROOT/partials/alone.adoc")[0], 0)
        lay(top, {partial: SHOP[partial] + "\n%s\n" % line, menu: SHOP[menu] + "* xref:new.adoc[How to place an order for one or more items]\n",
                  "docs/modules/ROOT/partials/alone.adoc": line + "\n"})
        call = lambda when, path: called("built", "--repo", top, "--state", place, "--site", SITE, "--path", path, when)[1]
        same(call("--before", partial)["pages"][0]["words"], 1)
        lay(top, {SITE + "/shop/2.1/reference/limits.html": html_of(line), SITE + "/shop/2.1/other.html": html_of(line), SITE + "/shop/2.1/vague.html": html_of(line)})
        same(proof(call("--after", partial)), (False, ["not-built"], None), "limits.adoc holds the line itself, and other.html takes no partial")
        lay(top, {SITE + "/shop/2.1/index.html": html_of("Ask the person who runs your order desk. " + line)})
        same(proof(call("--after", partial)), (True, [None], None))
        lay(top, {partial: SHOP[partial] + "\n%s\n\nA second line that the run wrote there.\n" % line})
        os.unlink(os.path.join(top, SITE, "shop/2.1/index.html"))
        same(call("--before", partial)["pages"][0]["words"], 2)
        lay(top, {SITE + "/shop/2.1/reference/limits.html": html_of(line + "New.")})
        same(proof(call("--after", partial)), (False, ["not-built"], None), "of two lines the page holds one itself, and shows no more")
        lay(top, {SITE + "/shop/2.1/reference/limits.html": html_of("A second line that the run wrote there.")})
        same(proof(call("--after", partial)), (True, [None], None))
        same(call("--before", menu)["pages"][0]["words"], 1)
        lay(top, {SITE + "/shop/2.1/index.html": html_of("How to place an order for one or more items")})
        same(proof(call("--after", menu)), (True, [None], None))
        same((call("--before", "docs/modules/ROOT/partials/alone.adoc")["pages"][0]["words"], proof(call("--after", "docs/modules/ROOT/partials/alone.adoc"))), (0, (False, ["no-words"], None)),
             "no page here takes it in")


@case
def case_old_site_is_no_proof():
    with built_shop() as (top, call):
        lay(top, {OWN: html_of("You place an order on the page of all your orders.")})
        same(call("--before")["pages"][0]["words"], 0)
        same(proof(call("--after")), (False, ["not-built"], None), "no build has written the file since")
        lay(top, {OWN: html_of("You place an order on the page of all your orders.")})
        same(proof(call("--after")), (False, ["no-words"], None))
    with built_shop() as (top, call):
        same(call("--before")["pages"][0]["words"], 1)
        same(proof(call("--after")), (False, ["no-site"], None))
    with built_shop() as (top, call):  # too few plain words in a row, a comment, a target: nothing to look for
        lay(top, {PAGE: "= Order\n:description: One that holds more than five plain words.\n\n*a* _b_ c.\n\n// a comment of more than five plain words here\n\n"
                        "////\nmore than five plain words in here too\n////\n\nxref:a-page-with-more-than-five-words.adoc[Go]\n\ninclude::partial$one two three four five six.adoc[]\n\n"
                        "ifdef::never[]\nmore than five plain words on a condition\nendif::[]\n"})
        same(call("--before")["pages"][0]["words"], 0)
        lay(top, {OWN: html_of("x")})
        same(proof(call("--after")), (False, ["no-words"], None))
        same(called("built", "--repo", top, "--state", top + "-none", "--site", SITE, "--path", PAGE, "--after")[0], 2)
        same(proof(call("--after", path="docs/modules/ROOT/pages/index.adoc")), (False, ["no-words"], None), "a page nobody asked for before the build")
        same(called("built", "--repo", top, "--state", top + "-state", "--site", "other", "--path", PAGE, "--after")[0], 2, "another site than before the build")


@case
def case_second_build():
    shown = html_of("You place an order on the page of all your orders.")
    with built_shop() as (top, call):
        call("--before")
        lay(top, {OWN: shown})
        same(proof(call("--after")), (True, [None], None))
        lay(top, {PAGE: NEW_PAGE.replace("What it is.", "What it is now.")})
        same(call("--before")["pages"][0]["words"], 0)
        same(proof(call("--after")), (False, ["not-built"], None), "no build in between")
        lay(top, {OWN: shown})
        same(proof(call("--after")), (True, [None], True))
        same(proof(call("--after", "--playbook", "site.yml")), (False, ["no-words"], None), "another playbook is another build")
        same(proof(call("--after", path="docs/modules/ROOT/pages/index.adoc")), (False, ["no-words"], None), "another page is judged by itself")
        call("--before")
        lay(top, {OWN: html_of("Another page in its place.")})
        same(proof(call("--after")), (False, ["not-built"], None), "its words are gone")
        lay(top, {OWN: shown})
        planted_git(top, "symbolic-ref", "HEAD", "refs/heads/work")
        call("--before")
        lay(top, {OWN: shown})
        same(proof(call("--after")), (False, ["no-words"], None), "another branch is another build")
        planted_git(top, "symbolic-ref", "HEAD", "refs/heads/main")
        shutil.rmtree(os.path.join(top, SITE))
        call("--before")
        same(proof(call("--after")), (False, ["no-site"], None), "a site that is gone is proved by nothing")


@case
def case_site_outside():
    own, words = "/shop/2.1/try.html", "You place an order on the page of all your orders."
    with tempfile.TemporaryDirectory(prefix="adoc-page-out-") as out:
        out = os.path.realpath(out)
        lay(out, {own[1:]: html_of(words), "2.1/try.html": html_of(words), "try.html": html_of(words)})
        with built_shop({"linked": (out,), "in": ("docs",), "real/x.html": "x", "real/shop": (os.path.join(out, "shop"),), "deep/shop/2.1/try.html": (os.path.join(out, "try.html"),)}) as (top, call):
            for site in (out, "/", "linked", "linked/x", "in", "../x", ".", "", top, "docs/../..", ".git"):
                with watching() as opened:
                    before, after = call("--before", site=site), call("--after", site=site)
                same((before["pages"][0]["words"], proof(after)), (0, (False, ["no-site"], None)), site)
                same([path for path in opened if path.startswith(out)], [], site)
            for site, wanted in (("real", "not-built"), ("deep", "no-site")):
                with watching() as opened:
                    same(call("--before", site=site)["pages"][0]["words"], 1)
                    same(proof(call("--after", site=site)), (False, [wanted], None), site)
                same([path for path in opened if path.startswith(out)], [], "a link in the site is not followed")
            same(call("--before", site=os.path.join(top, "real"))["pages"][0]["words"], 1, "a whole path in the repository will do")
            folder, most = os.path.join(top, "many"), SITE_CAP
            globals()["SITE_CAP"] = 30
            try:
                lay(folder, {own[1:]: "x"})
                for at, ready in ((29, 1), (30, 0)):
                    lay(folder, {"%d/x.html" % one: "x" for one in range(at)})
                    with watching() as opened:
                        same(call("--before", site="many")["pages"][0]["words"], ready)
                        same(proof(call("--after", site="many"))[1], ["not-built" if ready else "no-site"])
                    same({path for path in opened if path.endswith(".html")}, {folder + own} if ready else set(), "the page's own file is read, and no other")
            finally:
                globals()["SITE_CAP"] = most
            same(most, 20000)
            same(_bytes(os.path.join(out, "try.html"), 1000)[:6], b"<html>")
            for path in ("deep/shop/2.1/try.html", "real/shop"):
                try:
                    _bytes(os.path.join(top, path), 1000)
                    raise Failed("a link was opened: " + path)
                except Unread as problem:
                    same(problem.why, "unreadable")


@case
def case_build_of_another_branch():
    old = html_of("Words of the old site.")
    with built_shop({"main.yml": PLAYBOOK.replace("branches: HEAD", "branches: main").replace("start_path: site\n", "start_path: docs\n")}) as (top, call):
        planted_git(top, "symbolic-ref", "HEAD", "refs/heads/work")
        lay(top, {SITE + "/index.html": old})
        call("--before")
        same(proof(call("--after", "--playbook", "main.yml")), (False, ["other-branch"], None))
        same(proof(call("--after")), (False, ["not-built"], None))
        planted_git(top, "symbolic-ref", "HEAD", "refs/heads/main")
        call("--before")
        same(proof(call("--after", "--playbook", "main.yml")), (False, ["not-built"], None))


@case
def case_reasons():
    def why(source, branch="main", more=""):
        with built_shop({"p.yml": "content:\n%s  sources:\n%s" % (more, source), "sub/p.yml": "content:\n  sources:\n%s" % source, SITE + "/index.html": html_of("x")}) as (top, call):
            planted_git(top, "symbolic-ref", "HEAD", "refs/heads/" + branch)
            call("--before")
            return proof(call("--after", "--playbook", "p.yml"))[1][0]
    here = "  - url: .\n    start_path: docs\n"
    for source, branch, wanted in (
            ("  - url: https://example.com/a.git\n", "main", "remote-source"), ("  - url: git@example.com:a/b.git\n    worktrees: false\n", "main", "remote-source"),
            (here + "    worktrees: false\n", "main", "worktrees-off"), (here + "    worktrees: ~\n", "main", "worktrees-off"), (here + "    worktrees: ['*']\n", "main", "worktrees-off"),
            (here + "    worktrees: ['*', .]\n", "main", "not-built"), (here + "    worktrees: true\n", "main", "not-built"),
            (here, "main", "not-built"), ("  - url: .\n    start_path: help\n    branches: main\n", "work", "not-built"), (here + "    branches: HEAD\n", "x/y", "not-built"), (here + "    branches: [main, v*]\n", "v1", "not-built"), (here + "    branches: [main, v*]\n", "w1", "other-branch"),
            (here + "    branches: '*'\n", "x/y", "not-built"), (here + "    branches: ['*', '!work']\n", "work", "other-branch"), (here + "    branches: '{main,next}'\n", "next", "not-built"),
            (here + "    branches: v{1..3}\n", "v2", "not-built"), (here + "    branches: ~\n", "main", "other-branch"), (here + "    branches: &x main\n", "work", "not-built"),
            ("  - url: https://example.com/a.git\n" + here + "    branches: main\n", "work", "other-branch"), ("  - url: ./sub\n    branches: main\n", "work", "not-built"),
            (here + "    branches: main\n" + here + "    branches: HEAD\n", "work", "not-built")):
        same(why(source, branch), wanted, source)
    same(why(here, "work", "  branches: main\n"), "other-branch", "what the playbook sets for every source")
    with built_shop({"linked.yml": ("site.yml",), "docs/p.yml": "content:\n  sources:\n  - url: ./..\n    branches: main\n    start_paths: [d*, docs]\n", SITE + "/index.html": html_of("x")}) as (top, call):
        planted_git(top, "symbolic-ref", "HEAD", "refs/heads/work")
        call("--before")
        for playbook, wanted in (("linked.yml", "not-built"), ("none.yml", "not-built"), ("/etc/hostname", "not-built"), ("docs/p.yml", "other-branch")):
            same(proof(call("--after", "--playbook", playbook))[1], [wanted], playbook)
        os.rename(os.path.join(top, ".git"), top + "-git")
        lay(top, {".git": "gitdir: %s-git\n" % top})  # as a linked worktree has it
        same(proof(call("--after", "--playbook", "site.yml"))[1], ["not-built"])
    with built_shop({SITE + "/index.html": html_of("x")}, git=False) as (top, call):  # outside git Antora builds nothing
        call("--before")
        same(proof(call("--after", "--playbook", "site.yml"))[1], ["not-built"])


@case
def case_crafted_sites():
    """A site, a page and a package.json made to be slow cost a bounded time."""
    long, begun = 60000, time.monotonic()
    pages = ["x" * long, "a/" * long, "a:" * long, "image:a[" * (long // 8), "a b c d e f g. " * (long // 15), "((" * long, "////\n" * 20000, "a " * long]
    sites = ["<" * long, "<a" * long, "&" * long, "&#" * long, "You place an order on the " * (long // 26), "<!--" * (long // 4)]
    packages = ["[" * long, '{"scripts": {"build": "' + "npm run build && " * (long // 17) + 'npx antora p.yml"}}', '{"scripts": {"build": "' + "(" * long + '"}}', '{"a":' * (long // 5)]
    with built_shop() as (top, call):
        for text in pages:
            lay(top, {PAGE: "= T\n\nYou place an order on the page of all your orders.\n\n%s\n" % text})
            true(call("--before")["pages"][0]["words"] >= 1, text[:20])
        for text in sites:
            lay(top, {SITE + "/x.html": text + "You place an order on the page of all your orders"})
            call("--before")
            call("--after", "--playbook", "site.yml")
        for text in packages:
            lay(top, {"package.json": text})
            same(tool_of(top, "npm run build")[1], None, text[:20])
        for text in ("npx antora " + "a" * long, "npx " + "-y " * long + "antora", "docker run " + "-v a:b " * (long // 2) + "antora", "cd a && " * (long // 2) + "antora"):
            same(tool_of(top, text[-250000:])[2], "cannot-tell", text[:20])
        lay(top, {"p.yml": "content:\n  sources:\n  - url: .\n    branches: ['%s']\n" % ("*a" * 40)})
        planted_git(top, "symbolic-ref", "HEAD", "refs/heads/" + "a" * 200 + "b")
        same(proof(call("--after", "--playbook", "p.yml"))[0], False)
    true(time.monotonic() - begun < 60, "%d seconds" % (time.monotonic() - begun))


@case
def case_a_call():
    """Calls that are wrong, and what is printed where nothing is answered: one line that holds no text of a file."""
    with shop() as top:
        for args in ([], ["form"], ["form", "--repo", top], ["other"], ["form", "--repo", top, "--path"], ["form", "--repo", top + "x", "--path", "a"],
                     ["components", "--repo", top, "--more", "$(id)"], ["literal", "--as", "other", "--from", top], ["literal", "--as", "line", "--from", top],
                     ["form", "--repo", top, "--path", ""], ["components", "--rep", top]):
            code, said, err = called(*args)
            same((code, said), (2, None), args)
            true(re.fullmatch(r"adoc-page: not run \([^()\n]+\)\n", err) and "$(id)" not in err, err)
        script = os.path.abspath(__file__)
        done = subprocess.run([sys.executable, "-I", "-B", script, "form", "--repo", top, "--path=docs/modules/ROOT/pages/Größe.adoc"], capture_output=True, timeout=60)
        same((done.returncode, json.loads(done.stdout)["paths"][0]["target"], done.stderr), (0, "Größe.adoc", b""))
        out, into = os.pipe()
        os.close(out)
        done = subprocess.run([sys.executable, "-I", "-B", script, "components", "--repo", top], stdout=into, stderr=subprocess.PIPE, timeout=60)
        os.close(into)
        same((done.returncode, done.stderr), (2, b"adoc-page: not run (the answer could not be written)\n"), "nobody reads the answer")
        done = subprocess.run([sys.executable, "-I", "-B", script, "other"], capture_output=True, timeout=60)
        same((done.returncode, done.stdout, done.stderr.count(b"\n")), (2, b"", 1))


WITH_FAULTS = {  # pages of a shop on which something was dead before any run
    "docs/modules/ROOT/pages/index.adoc": "= Orders\n\nSee xref:nowhere.adoc[x].\n\nimage::lost.png[a]\n",
    "docs/modules/ROOT/pages/orders/cancel.adoc": "= Cancel an order\n\ninclude::partial$help.adoc[]\n\n. Open *Orders*.\n",
    "docs/modules/ROOT/pages/orders/sent.adoc": "= Sent\n\nSee xref:orders/cancel.adoc[x] and xref:reference:limits.adoc[y].\n\nimage::form.png[f]\n",
    "docs/modules/ROOT/pages/older.adoc": "= Older\n:page-aliases: before.adoc, \\\n  reference:long-ago.adoc\n\nWords.\n",
    "docs/modules/ROOT/pages/by-name.adoc": "= By name\n:to: nowhere\n\nSee xref:before.adoc[x] and xref:{to}.adoc[y].\n\ninclude::partial${kind}-notes.adoc[]\n",
    "site.yml": "content:\n  sources:\n  - url: .\n    start_paths: docs, help\n"}
INDEX, CANCEL, SENT, BY_NAME = "docs/modules/ROOT/pages/index.adoc", "docs/modules/ROOT/pages/orders/cancel.adoc", "docs/modules/ROOT/pages/orders/sent.adoc", "docs/modules/ROOT/pages/by-name.adoc"


@contextlib.contextmanager
def old_shop(more=None):
    """(top, a function that gives faults of errors, [(path, message[, line[, the page that takes the file in]])]) for a
    committed repository that a run then changes."""
    with shop(dict(WITH_FAULTS, **(more or {}))) as top:
        planted_git(top, "add", "-A")
        planted_git(top, "commit", "-q", "-m", "x")

        def entry(path, line=None, worktree=True, **source):
            here = {"url": "file://" + top, "local": top + "/.git", "worktree": top if worktree else False, "refname": "main", "reftype": "branch", "startPath": "docs"}
            return {"file": dict({"path": os.path.join(top, path) if worktree else path}, **({"line": line} if line else {})), "source": dict(here, **source)}

        def call(errors, command="npx antora site.yml", base="HEAD", level="error", raw="", playbook="site.yml", **source):
            log = raw
            for path, message, *more in errors:
                said = dict({"level": level, "time": 1, "name": "asciidoctor"}, **entry(path, *more[:1], **source), msg=message)
                if more[1:]:
                    said["stack"] = [entry(more[1], 3)]
                log += json.dumps(said) + "\n"
            place = tempfile.mkdtemp(dir=os.path.dirname(top))
            for name, text in (("log", log), ("command", command)):
                with open(os.path.join(place, name), "w", encoding="utf-8") as out:
                    out.write(text)
            code, answer, err = called("faults", "--repo", top, "--base", base, "--log", place + "/log", "--from", place + "/command", *(["--playbook", playbook] if playbook else []))
            same(code, 0, err)
            return answer
        yield top, call


def told(answer):
    """(old, why, [why of each error])"""
    return answer["old"], answer["why"], [one["why"] for one in answer["errors"]]


GONE_LINK, GONE_IMAGE = "target of xref not found: nowhere.adoc", "target of image not found: lost.png"
NEW = "docs/modules/ROOT/pages/new.adoc"


@case
def case_old_faults():
    with old_shop() as (top, call):
        lay(top, {NEW: "= New\n\nWords.\n"})
        answer = call([(INDEX, GONE_LINK), (INDEX, GONE_IMAGE, 5)])
        same(told(answer), (True, None, [None, None]))
        same([picked(one, "path", "line", "kind", "target") for one in answer["errors"]],
             [{"path": INDEX, "line": 3, "kind": "xref", "target": "nowhere.adoc"}, {"path": INDEX, "line": 5, "kind": "image", "target": "lost.png"}])
        # the same beside one of the run's own
        lay(top, {NEW: "= New\n\nSee xref:nowhere.adoc[x].\n"})
        answer = call([(INDEX, GONE_LINK), (NEW, GONE_LINK)])
        same(told(answer), (False, "not-old", ["changed", None]))
        same(answer["errors"][0]["path"], NEW)
    # a page a run moved, committed or not, and an image it gave another name
    for commit in (False, True):
        with old_shop() as (top, call):
            planted_git(top, "switch", "-q", "-c", "work")
            os.makedirs(os.path.join(top, "docs/modules/ROOT/pages/list"))
            os.rename(os.path.join(top, CANCEL), os.path.join(top, "docs/modules/ROOT/pages/list/cancel.adoc"))
            os.rename(os.path.join(top, "docs/modules/ROOT/images/form.png"), os.path.join(top, "docs/modules/ROOT/images/the-form.png"))
            if commit:
                planted_git(top, "add", "-A")
                planted_git(top, "commit", "-q", "-m", "x")
            broken = [(SENT, "target of xref not found: orders/cancel.adoc"), (SENT, "target of image not found: form.png")]
            same(told(call(broken + [(INDEX, GONE_LINK)], base="refs/heads/main")), (False, "not-old", ["taken-away", "taken-away", None]))
    # a page that lost an older name of its own
    with old_shop() as (top, call):
        lay(top, {"docs/modules/ROOT/pages/older.adoc": "= Older\n:page-aliases: reference:long-ago.adoc\n\nWords.\n"})
        same(told(call([(BY_NAME, "target of xref not found: before.adoc")])), (False, "not-old", ["taken-away"]))
        same(told(call([(INDEX, GONE_LINK)])), (True, None, [None]))


def _decomposed(text):
    return unicodedata.normalize("NFD", text)


BOOKS = "b\u00fccher"
SIZE = BOOKS + "/modules/ROOT/pages/gr\u00f6sse.adoc"
OVER = BOOKS + "/modules/ROOT/partials/\u00fcber.adoc"
WITH_ACCENTS = {
    BOOKS + "/antora.yml": "name: shop\nversion: '2.1'\nnav: [modules/ROOT/men\u00fc.adoc]\n",
    BOOKS + "/modules/ROOT/men\u00fc.adoc": "* xref:gr\u00f6sse.adoc[]\n",
    SIZE: "= Size\n\nSee xref:nowhere.adoc[x].\n\ninclude::partial$\u00fcber.adoc[]\n",
    OVER: "Words of old.\n",
    BOOKS + "/modules/ROOT/pages/k\u00fcrzer.adoc": "= Shorter\n\nSee xref:l\u00e4nger.adoc[x].\n\ninclude::../partials/%s[]\n" % _decomposed("\u00fcber.adoc"),
    "site.yml": "site:\n  title: T\ncontent:\n  sources:\n  - url: .\n    start_path: %s\noutput:\n  dir: build\n" % _decomposed(BOOKS),
}


@contextlib.contextmanager
def with_accents(held=_nfc):
    """(top, a function that lays files, a function that gives faults of (path, message)) of a committed site whose names git
    holds composed and the disk decomposed, as on a Mac, or git as held has them, where it lets a file be added so. A disk that
    holds two files under the two spellings holds each file under each here, git knowing the one, and what the disk says of two
    paths is stood in for."""
    global _one
    real = _one
    with shop({_decomposed(path): text for path, text in WITH_ACCENTS.items()}, base={}) as top:
        apart = not os.path.exists(os.path.join(top, SIZE))

        def put(files):
            lay(top, {_decomposed(path): text for path, text in files.items()})
            if apart:
                for path, text in files.items():
                    folder, name = posixpath.split(path)
                    lay(top, {path: text, _join(folder, _decomposed(name)): text, _join(_decomposed(folder), name): text})

        def call(*errors):
            place = tempfile.mkdtemp(dir=os.path.dirname(top))
            source = {"url": "file://" + top, "local": top + "/.git", "worktree": top, "refname": "main", "reftype": "branch", "startPath": BOOKS}
            log = "".join(json.dumps({"level": "error", "msg": message, "file": {"path": os.path.join(top, path)}, "source": source}) + "\n" for path, message in errors)
            lay(place, {"log": log, "command": "npx antora site.yml"})
            code, answer, err = called("faults", "--repo", top, "--base", "HEAD", "--log", place + "/log", "--from", place + "/command", "--playbook", "site.yml")
            same(code, 0, err)
            return answer

        if apart:
            put(WITH_ACCENTS)
            other = _decomposed if held is _nfc else _nfc
            lay(top, {".git/info/exclude": "".join("%s\n" % other(name) for path in WITH_ACCENTS for name in path.split("/") if not name.isascii())})
            _one = lambda a, b: _nfc(os.path.realpath(a)) == _nfc(os.path.realpath(b))
        try:
            planted_git(top, "add", "-A")
            planted_git(top, "commit", "-q", "-m", "x")
            yield top, put, call
        finally:
            _one = real


@case
def case_accents_in_faults():
    gone = "target of xref not found: nowhere.adoc"
    for spell in (_decomposed, _nfc):  # Antora names a page as the disk does; git, and so a caller, composed
        with with_accents() as (top, put, call):
            answer = call((spell(SIZE), gone))
            same(told(answer), (True, None, [None]), "a page the run left alone")
            same(picked(answer["errors"][0], "path", "line"), {"path": spell(SIZE), "line": 3}, "it is named as the log names it")
            put({SIZE: WITH_ACCENTS[SIZE] + "\nMore words.\n"})
            same(told(call((spell(SIZE), gone))), (True, None, [None]), "one it changed, the line left as it was")
            put({SIZE: WITH_ACCENTS[SIZE] + "\nMore xref:nowhere.adoc[y].\n"})
            same(told(call((spell(SIZE), gone))), (False, "not-old", ["changed"]), "one it changed")
        with with_accents() as (top, put, call):
            put({OVER: "Other words.\n"})
            same(told(call((spell(SIZE), gone))), (False, "not-old", ["changed"]), "one that takes in what it changed")
        with with_accents() as (top, put, call):
            put({SIZE: None})
            same(told(call((spell(BOOKS + "/modules/ROOT/pages/k\u00fcrzer.adoc"), "target of xref not found: " + spell("gr\u00f6sse.adoc")))),
                 (False, "not-old", ["taken-away"]), "a target it took away, in either spelling")
        for held in (_nfc, _decomposed):
            with with_accents(held) as (top, put, call):
                put({OVER: "Other words.\n"})
                since = _Since(Tree(top), "HEAD")
                same(since.before(Tree(top).spelled(spell(OVER))), "Words of old.\n", "a file as git held it before")
                there = os.fsencode(spell(OVER)) in _git(top, "ls-tree", "-r", "-z", "--name-only", "HEAD").split(b"\0")
                same(since.before(spell(OVER), "HEAD"), "Words of old.\n" if there else "", "one of another branch, as that holds it")
                same([since._finds("HEAD", "-F", form("\u00fcber.adoc")) for form in (_nfc, _decomposed)], [True, True], "words of a text as spelled")
        with with_accents(_decomposed) as (top, put, call):
            lay(top, {".git/info/exclude": ""})  # git on a Mac lists a file it holds decomposed as a new one too, composed
            same(told(call((spell(SIZE), gone))), (True, None, [None]), "a page git holds decomposed")
            put({SIZE: WITH_ACCENTS[SIZE] + "\nMore xref:nowhere.adoc[y].\n"})
            same(told(call((spell(SIZE), gone))), (False, "not-old", ["changed"]), "and one the run changed")
        with with_accents() as (top, put, call):
            lay(top, {"alias": (_decomposed(BOOKS),)})
            planted_git(top, "add", "alias")
            put({OVER: "Other words.\n"})
            same(told(call((spell(SIZE), gone))), (False, "not-old", ["link"]), "a link that leads to what it changed")


@case
def case_accents_in_a_component():
    with with_accents() as (top, put, call):
        same([one["root"] for one in called("components", "--repo", top)[1]["components"]], [BOOKS], "a component is named as git names it")
        for spell in (_decomposed, _nfc):
            for path, kind in ((SIZE, "page"), (OVER, "partial"), (BOOKS + "/modules/ROOT/men\u00fc.adoc", "nav"), (BOOKS + "/modules/ROOT/pages/new.adoc", "page")):
                found = form(top, spell(path), "site.yml")
                same((found["path"], found["kind"], found["component"] and found["component"]["root"]), (spell(path), kind, BOOKS), "form of %a" % spell(path))
            tree = Tree(top)
            for page, taken in ((SIZE, "partial$"), (BOOKS + "/modules/ROOT/pages/k\u00fcrzer.adoc", "../partials/")):
                same(tree.sight(spell(page)).include(taken + spell("\u00fcber.adoc")), OVER, "what a page takes in")
            lay(top, {"build/" + _decomposed("\u00fcber.html"): "x"})
            same((tree.names("build"), _site_files(tree, "build")), (["\u00fcber.html"], ["\u00fcber.html"]), "a folder's names")
            # the repository's own folder, as a call and as Antora's log name it
            real, other = tree.top, os.path.join(os.path.dirname(top), "gr\u00f6sse")
            os.makedirs(_decomposed(other), exist_ok=True)
            tree.top = tree.given = _decomposed(other)
            same((tree.is_top(spell(other)), tree.inside(spell(other) + "/a.adoc"), tree.inside(os.path.dirname(other) + "/a.adoc")),
                 (True, "a.adoc", os.path.dirname(other) + "/a.adoc"), "the top")
            same((tree.inside("//" + BOOKS), tree.inside("/" + BOOKS)), ("//" + BOOKS, "/" + BOOKS), "a path of another place")
            tree.top = tree.given = real


@case
def case_accents_in_a_state():
    for one, other in ((_decomposed, _nfc), (_nfc, _decomposed)):
        with with_accents() as (top, put, call):
            state_at, built = os.path.join(os.path.dirname(top), "state"), ("built", "--repo", top, "--site", "build", "--playbook", "site.yml")
            same(called("keep", "--repo", top, "--state", state_at, "--path", one(SIZE))[1]["kept"], [one(SIZE)])
            same(called("keep", "--repo", top, "--state", state_at, "--path", other(SIZE))[1]["kept"], [other(SIZE)], "it is kept once")
            same(len([name for name in os.listdir(state_at) if name.isdigit()]), 1)
            put({SIZE: WITH_ACCENTS[SIZE] + "\n[text](http://a.example)\n\nSome quite new words here.\n"})
            page = called("check", "--repo", top, "--state", state_at, "--path", other(SIZE))[1]["pages"][0]
            same((page["path"], page["kept"], [row["row"] for row in page["failed"]]), (other(SIZE), True, ["markdown-link"]), "a row the run wrote fails")
            called(*built, "--state", state_at, "--path", one(SIZE), "--before")
            put({"build/shop/2.1/gr\u00f6sse.html": "<p>Size See x. Words of old. text http a example Some quite new words here.</p>"})
            for spell in (one, other):
                answer = called(*built, "--state", state_at, "--path", spell(SIZE), "--after")
                same(answer[1]["pages"], [{"path": spell(SIZE), "proved": True, "why": None}], "the page in the site is the page here")


@case
def case_accents_of_two_files():
    """On a disk that holds two files under the two spellings, they are two."""
    twin = BOOKS + _decomposed(SIZE[len(BOOKS):])
    with shop(WITH_ACCENTS, base={}) as top:
        same([form(top, BOOKS + "/" + name + ".adoc")["why"] for name in ("\0", "\ud800")], ["unread"] * 2, "a name no disk can hold")
        if os.path.exists(os.path.join(top, twin)):
            return
        planted_git(top, "add", "-A")
        planted_git(top, "commit", "-q", "-m", "x")
        lay(top, {twin: WITH_ACCENTS[SIZE]})
        since = _Since(Tree(top), "HEAD")
        same([since.stood(path, "xref", "nowhere.adoc")[0] for path in (SIZE, twin)], [None, "changed"], "the one git knows is old, the run's own is not")
        state_at = os.path.join(os.path.dirname(top), "state")
        called("keep", "--repo", top, "--state", state_at, "--path", SIZE)
        same(called("check", "--repo", top, "--state", state_at, "--path", twin)[1]["pages"][0]["kept"], False, "a copy of the one is none of the other")
        same(sorted(Tree(top).pages()), sorted([SIZE, twin, BOOKS + "/modules/ROOT/pages/k\u00fcrzer.adoc"]))
    # nor is a link that has the one name the folder that has the other, to which it leads
    for held, other in ((_nfc, _decomposed), (_decomposed, _nfc)):
        root, inner = held(BOOKS), held("gr\u00f6sse")
        page = root + "/modules/ROOT/pages/" + inner + "/p.adoc"
        with shop({root + "/antora.yml": "name: shop\nversion: '2.1'\n", page: "= P\n\nSee xref:nowhere.adoc[x].\n", other(BOOKS): (root,),
                   root + "/modules/ROOT/pages/" + other("gr\u00f6sse"): (inner,)}, base={}) as top:
            planted_git(top, "add", "-A")
            planted_git(top, "commit", "-q", "-m", "x")
            answer = called("components", "--repo", top)[1]
            same(([one["root"] for one in answer["components"]], answer["unread"]), ([root], []), "the component is in the folder")
            through = [page.replace(root, other(BOOKS)), page.replace(inner, other("gr\u00f6sse"))]
            same([(one["kind"], one["why"]) for one in (form(top, path) for path in [page] + through)], [("page", None)] + [("other", "unread")] * 2, "a page there, and through each link")
            same(_Since(Tree(top), "HEAD").stood(page, "xref", "nowhere.adoc")[0], None, "an old dead link there")


@case
def case_faults_by_an_older_name():
    older, gone = "docs/modules/ROOT/pages/older.adoc", (BY_NAME, "target of xref not found: before.adoc")
    head = "= Older\n:page-aliases: before.adoc\n"
    for then, now in ((head, head.replace("\n:", "\n\n:")), (head, head + ":page-aliases: other.adoc\n"), (head, head + ":!page-aliases:\n"), (head, head.replace(":page", "////\n:page") + "////\n"),
                      ("// Ours\n\n" + head, "// Ours\n\n" + head.replace("\n:", "\n\n:")), (head.replace("page-a", "Page-A"), head.replace("page-a", "\nPage-A")),
                      ("= Older\n:to: before\n:page-aliases: {to}.adoc\n", "= Older\n:to: other\n:page-aliases: {to}.adoc\n")):
        with old_shop({older: then + "\nWords.\n"}) as (top, call):
            lay(top, {older: now + "\nWords.\n"})  # the line stands there still, and Antora reads it no more
            same(told(call([gone])), (False, "not-old", ["taken-away"]), now)
    # a file that the page's header takes in: it holds the line, ends the header above the line, or is taken in no more
    names, page = "docs/modules/ROOT/partials/names.adoc", "= Older\ninclude::partial$names.adoc[]\n%s\nWords.\n"
    for held, own, run in ((":page-aliases: before.adoc\n", "", {names: "\n:page-aliases: before.adoc\n"}), (":x: 1\n", ":page-aliases: before.adoc\n", {names: ":x: 1\n\n"}),
                           (":page-aliases: before.adoc\n", "", {older: "// Ours\n\n= Older\n\ninclude::partial$names.adoc[]\n\nWords.\n"})):
        with old_shop({names: held, older: page % own}) as (top, call):
            lay(top, run)
            same(told(call([gone])), (False, "not-old", ["taken-away"]), str(run))
    with old_shop() as (top, call):  # a file git no longer holds, which stands there with other words
        planted_git(top, "rm", "-q", "--cached", older)
        lay(top, {older: "= Older\n\nWords.\n"})
        same(told(call([gone])), (False, "not-old", ["taken-away"]))


@case
def case_faults_a_name_makes():
    text = WITH_FAULTS[INDEX].replace("= Orders\n", "= Orders\n:to: nowhere\n:link: xref:nowhere.adoc[x]\n")
    for new, errors in ((text + "\nSee xref:{to}.adoc[y].\n", 2), (text + "\nSee {link}.\n", 2), (text.replace("See", "{set:to:other}See"), 1),
                        (text.replace(":to: nowhere\n", "") + "\n:to: nowhere\n", 1), (text + "\n[subs=+macros]\n----\nxref:nowhere.adoc[y]\n----\n", 2)):
        with old_shop({INDEX: text}) as (top, call):
            lay(top, {INDEX: new})
            same(told(call([(INDEX, GONE_LINK)] * errors)), (False, "not-old", ["changed"] * errors), new)
    with old_shop({INDEX: text}) as (top, call):  # more errors than links that stood there
        lay(top, {INDEX: text + "\nMore words.\n"})
        same(told(call([(INDEX, GONE_LINK)] * 2)), (False, "not-old", ["changed"] * 2))
        same(told(call([(INDEX, GONE_LINK)])), (True, None, [None]))
    with old_shop({INDEX: text + "\nifeval::[\"{page-origin-branch}\" != \"main\"]\nSee xref:nowhere.adoc[y].\nendif::[]\n"}) as (top, call):
        same(told(call([(INDEX, GONE_LINK)])), (False, "not-old", ["changed"]))  # what a page shows by the branch it is built from


@case
def case_faults_of_a_version_by_the_branch():
    for version, wanted in (("true", "settings"), ("{main: '2.1'}", "settings"), ("'2.1'", None), (None, "settings")):
        targets = ("main@shop::nowhere.adoc", "shop::nowhere.adoc", "nowhere.adoc")  # the last: another repository can hold a part of this version
        with old_shop({"docs/antora.yml": "name: shop\n%snav: [modules/ROOT/menu.adoc]\n" % ("version: %s\n" % version if version else ""),
                       INDEX: "= Orders\n\nSee %s.\n" % ", ".join("xref:%s[x]" % target for target in targets)}) as (top, call):
            planted_git(top, "switch", "-q", "-c", "work")
            for target in targets:
                same(told(call([(INDEX, "target of xref not found: " + target)], base="refs/heads/main")), (wanted is None, "not-old" if wanted else None, [wanted]), "%s %s" % (version, target))
            same(told(call([(INDEX, GONE_LINK)])), (True, None, [None]))  # a run that cut no branch


@case
def case_faults_of_a_partial():
    help_, deep = "docs/modules/ROOT/partials/help.adoc", "docs/modules/ROOT/partials/deep.adoc"
    with old_shop({help_: "include::partial$deep.adoc[]\n", deep: "See xref:nowhere.adoc[x].\n"}) as (top, call):
        for error in ((CANCEL, GONE_LINK), (deep, GONE_LINK, 1, CANCEL)):
            same(told(call([error])), (True, None, [None]))
        same(picked(call([(CANCEL, GONE_LINK)])["errors"][0], "path", "line"), {"path": deep, "line": 1})
        # a partial that the run changed, which a page it never touched takes in
        lay(top, {deep: "Ask. See xref:nowhere.adoc[x].\n"})
        for error in ((CANCEL, GONE_LINK), (deep, GONE_LINK, 1, CANCEL)):
            same(told(call([error])), (False, "not-old", ["changed"]))
        same(told(call([(INDEX, GONE_LINK)])), (True, None, [None]))
    with old_shop() as (top, call):  # a name that a {name} may stand for
        same(told(call([(BY_NAME, "target of xref not found: elsewhere.adoc")])), (False, "not-old", ["not-found"]))
        lay(top, {"docs/modules/ROOT/partials/mac-notes.adoc": "See xref:nowhere.adoc[x].\n"})
        same(told(call([(BY_NAME, "target of xref not found: before.adoc")])), (False, "not-old", ["changed"]))


@case
def case_faults_of_a_page_the_run_extended():
    text = WITH_FAULTS[INDEX]
    for new, wanted in ((text + "\nMore words.\n", None), (text.replace("See", "Now see"), "changed"), (text + "\nSee xref:nowhere.adoc[y] too.\n", "changed"),
                        (text.replace("= Orders\n", "= Orders\n:x: 1\n"), "changed"), (text + "\nifdef::x[]\nWords.\nendif::[]\n", "changed"),
                        (text + "\ninclude::partial$help.adoc[]\n", "changed"), ("= Orders\n\n----\n" + text.partition("\n\n")[2] + "----\n", "changed")):
        with old_shop() as (top, call):
            lay(top, {INDEX: new})
            same(told(call([(INDEX, GONE_LINK)])), (wanted is None, "not-old" if wanted else None, [wanted]), new)
    with old_shop({NEW: "= New\n\ninclude::partial$no.adoc[]\n\nWords.\n"}) as (top, call):  # an include that came into the header, where it is read twice
        for text in ("= New\ninclude::partial$no.adoc[]\n\nWords.\n", "= New\ninclude::partial$no.adoc[]\n"):
            lay(top, {NEW: text})
            same(told(call([(NEW, "target of include not found: partial$no.adoc")] * 2)), (False, "not-old", ["changed", "changed"]))
        lay(top, {NEW: "= New\n\ninclude::partial$no.adoc[]\n\nMore words.\n"})
        same(told(call([(NEW, "target of include not found: partial$no.adoc")])), (True, None, [None]))
    with old_shop({CANCEL: WITH_FAULTS[CANCEL] + "\nSee xref:nowhere.adoc[x].\n"}) as (top, call):  # beside a partial it takes in
        lay(top, {CANCEL: WITH_FAULTS[CANCEL] + "\nSee xref:nowhere.adoc[x].\n\nMore words.\n"})
        same(told(call([(CANCEL, GONE_LINK)])), (True, None, [None]))
        lay(top, {"docs/modules/ROOT/partials/help.adoc": "Ask them, or see xref:nowhere.adoc[x].\n"})
        same(told(call([(CANCEL, GONE_LINK)])), (False, "not-old", ["changed"]))
    hidden = {INDEX: "= Orders\n\n////\nSee xref:nowhere.adoc[x].\n////\n\nWords.\n"}
    with old_shop(hidden) as (top, call):  # a link the run brought to light
        lay(top, {INDEX: hidden[INDEX].replace("////\n", "")})
        same(told(call([(INDEX, GONE_LINK)])), (False, "not-old", ["changed"]))
    with old_shop({"docs/modules/ROOT/menu.adoc": "* xref:index.adoc[]\n* xref:nowhere.adoc[x]\n"}) as (top, call):  # and in the menu
        lay(top, {"docs/modules/ROOT/menu.adoc": "* xref:index.adoc[]\n* xref:new.adoc[New]\n* xref:nowhere.adoc[x]\n", NEW: "= New\n"})
        same(told(call([("docs/modules/ROOT/menu.adoc", GONE_LINK)])), (True, None, [None]))


@case
def case_faults_nobody_can_tell():
    for files, wanted in (({"docs/antora.yml": "name: shop\nversion: '2.2'\nnav: [modules/ROOT/menu.adoc]\n"}, "settings"), ({"site.yml": WITH_FAULTS["site.yml"] + "# x\n"}, "settings"),
                          ({".dev-workflows/docs-profile.yml": "x: 1\n", "guide/b.md": "# B\n"}, None)):
        with old_shop() as (top, call):
            lay(top, files)
            same(told(call([(INDEX, GONE_LINK)])), (wanted is None, "not-old" if wanted else None, [wanted]), str(files))
    with old_shop({"docs/modules/ROOT/partials/there.adoc": ("../../../../guide/x.adoc",), "guide/x.adoc": "Words.\n"}) as (top, call):
        lay(top, {"guide/x.adoc": None})
        same(told(call([(INDEX, GONE_LINK)])), (False, "not-old", ["link"]))
    with old_shop() as (top, call):  # a site that git does not ignore
        lay(top, dict({"build/site/%d/x.html" % at: "x" for at in range(CHANGED_CAP + 1)}, **{"build/site/x.css": "x"}))
        same(told(call([(INDEX, GONE_LINK)])), (True, None, [None]))
        lay(top, {"docs/more/antora.yml": "name: more\nversion: ~\n"})
        same(told(call([(INDEX, GONE_LINK)])), (False, "not-old", ["settings"]))
    with old_shop() as (top, call):
        lay(top, {NEW: "= New\n"})
        error, line = [(INDEX, GONE_LINK)], '{"level":"%s","name":"antora","msg":"x"}\n'
        for given, wanted in (({"command": "npx antora site.yml; linkcheck build"}, "more-than-antora"), ({"command": "npx antora site.yml || true"}, "more-than-antora"),
                              ({"command": "npx mkdocs build"}, "more-than-antora"), ({"command": "cd docs && npx antora ../site.yml"}, None), ({"raw": "npm warn x\n> docs\n\n"}, None),
                              ({"raw": "3 links are broken\n"}, "other-output"), ({"raw": line % "fatal"}, "fatal"), ({"raw": line % "error"}, "not-old"), ({"raw": line % "warn"}, None),
                              ({"raw": line % "warn", "command": "npx antora --log-failure-level=warn site.yml"}, "not-old"), ({"raw": line % "warn", "playbook": None}, "not-old"),
                              ({"raw": line % "warn", "playbook": None, "command": "npx antora --log-failure-level error site.yml"}, None)):
            same(call(error, **given)["why"], wanted, str(given))
        same(call([])["why"], "no-error")
        same(told(call([("/etc/hostname", GONE_LINK)]))[2], ["elsewhere"])
        same(called("faults", "--repo", top, "--base", "nobody", "--log", "/dev/null", "--from", os.path.join(top, "site.yml"))[0], 2)
        same(call([(INDEX, "x (url: https://user:word@example.com/x.git)")])["errors"][0]["said"], "x (url:")
        for odd in ("[]", '{"level": 5}', '{"level":"error"}', '{"level":"error","file":[],"stack":[[]],"msg":3}', '{"level":"error","msg":"%s"}' % GONE_LINK, "{" * 5000):
            same(call(error, raw=odd + "\n")["old"], False, odd[:60])


@case
def case_settings_by_environment():
    """A repository another user owns, which git reads only where safe.directory names it: one given in the environment, as a
    container or a CI runner gives it, reaches each git call, and a GIT_DIR, a GIT_WORK_TREE or a GIT_CONFIG_PARAMETERS beside
    it reaches none."""
    page = "docs/modules/ROOT/pages/then.adoc"
    with old_shop({INDEX: None, page: "= Then\n\nSee xref:nowhere.adoc[x].\n", BY_NAME: None}) as (top, call), old_shop() as (other, _):
        planted_git(top, "branch", "v1")
        planted_git(top, "switch", "-q", "-c", "work")
        lay(top, {NEW: "= New\n"})
        planted_git(top, "add", "-A")
        planted_git(top, "commit", "-q", "-m", "x")

        def asked():
            return called("components", "--repo", top), told(call([(page, GONE_LINK)], base="refs/heads/main", worktree=False, refname="v1"))
        wanted, before = asked(), dict(os.environ)
        same((wanted[0][0], wanted[1]), (0, (True, None, [None])))
        folder = tempfile.mkdtemp(dir=os.path.dirname(top))
        git, config = os.path.join(folder, "git"), os.path.join(folder, "settings")
        lay(folder, {"git": "#!/bin/sh\nGIT_TEST_ASSUME_DIFFERENT_OWNER=1 exec '%s' \"$@\"\n" % shutil.which("git"), "settings": "[safe]\n\tdirectory = *\n"})
        os.chmod(git, 0o755)
        count = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "safe.directory", "GIT_CONFIG_VALUE_0": "*"}
        stray = {"GIT_DIR": other + "/.git", "GIT_WORK_TREE": other, "GIT_CONFIG_PARAMETERS": "no setting at all"}
        try:
            os.environ["PATH"] = folder + os.pathsep + before["PATH"]
            if called("components", "--repo", top)[0] == 0:
                print("     (this git reads a repository another user owns: safe.directory is not checked)")
                return
            for given in (count, {"GIT_CONFIG_GLOBAL": config}, {"GIT_CONFIG_SYSTEM": config, "GIT_CONFIG_NOSYSTEM": "0"}, dict(count, **stray)):
                os.environ.update(given)
                same(asked(), wanted, "under %s" % sorted(given))
                os.environ.clear()
                os.environ.update(before, PATH=folder + os.pathsep + before["PATH"])
        finally:
            os.environ.clear()
            os.environ.update(before)


@case
def case_faults_of_another_branch():
    page = "docs/modules/ROOT/pages/then.adoc"
    for text, wanted in (("= Then\n\nSee xref:nowhere.adoc[x].\n", None), ("= Then\n\ninclude::shop::partial$help.adoc[]\n\nSee xref:nowhere.adoc[x].\n", "elsewhere"), ("= Then\n", "not-found")):
        with old_shop({INDEX: None, page: text, BY_NAME: None}) as (top, call):
            planted_git(top, "branch", "v1")
            planted_git(top, "switch", "-q", "-c", "work")
            lay(top, {NEW: "= New\n"})
            planted_git(top, "add", "-A")
            planted_git(top, "commit", "-q", "-m", "x")
            there = {"worktree": False, "refname": "v1"}
            answer = call([(page, GONE_LINK)], base="refs/heads/main", **there)
            same(told(answer), (wanted is None, "not-old" if wanted else None, [wanted]), text)
            same(answer["errors"][0]["ref"], "v1")
            same(told(call([(page, GONE_LINK)], base="refs/heads/main", worktree=False, refname="work"))[2], ["changed"])
            same(told(call([(page, GONE_LINK)], base="refs/heads/main", worktree=False, refname="v1", local="/tmp"))[2], ["elsewhere"])


def selftest(names):
    """Each case prints a line. HOME and git's variables are the test's own."""
    unknown = [name for name in names if name not in [function.__name__ for function in CASES]]
    if unknown:
        print("adoc-page selftest: no case is named %s" % ", ".join(unknown))
        return 1
    failed, before = 0, dict(os.environ)
    with tempfile.TemporaryDirectory(prefix="adoc-page-home-") as home:
        for name in [name for name in os.environ if name.startswith("GIT_") or name.startswith("XDG_")]:
            del os.environ[name]
        os.environ.update(HOME=home, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        try:
            for function in CASES:
                if names and function.__name__ not in names:
                    continue
                try:
                    function()
                    print("ok   %s" % function.__name__, flush=True)
                except Exception as problem:
                    failed += 1
                    print("FAIL %s: %s: %s" % (function.__name__, type(problem).__name__, problem), flush=True)
        finally:
            os.environ.clear()
            os.environ.update(before)
    print("adoc-page selftest: %s" % ("%d failed" % failed if failed else "all passed"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(selftest(sys.argv[2:]) if sys.argv[1:2] == ["--selftest"] else main(sys.argv[1:]))
