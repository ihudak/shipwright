#!/usr/bin/env python3
"""review-diff.py [--base <id>] [--deleted-last] [--no-renames] [--name-only -z | --numstat -z] [-- <pathspec>...]

The one capture of a run's uncommitted work for an agent to read: `git diff` against HEAD, or against the empty tree
before a first commit, or, with --base, against the tree of that full id, of every tracked file and every untracked one
git does not ignore. What it shows, what it cannot show and what a caller does where it fails is stated in
../references/context-management.md, *The review-diff capture*.

Run it from anywhere in the repository: it covers the whole of it, and a pathspec counts from the folder it is run in,
as git's own does (`:(top,literal)<path>` counts from the top level). It takes the arguments above and no others, since
some of `git diff`'s run a program, write a file or leave out what is not staged; nor pathspecs that only exclude,
which git's own reads take from different folders.

Standard output is the diff, whole. Ahead of its first `diff --git` stands one line for each thing the diff does not
show, or may show where nothing changed:
  # "<path, as a JSON string>": <what about it>
  # "": <which of these could not be found out, and why>
With --deleted-last each file the change deletes stands behind all the others, below a line that opens
`# Deleted files from here on`, so that a reader of a large removal knows where the rest ends; where the change deletes
nothing, or nothing else, the diff is as it is without the option.
With --name-only -z or --numstat -z it is git's NUL-separated list, a submodule changed inside added to it, and those
lines go to standard error.

Exit 0 alone is a capture. With any other nothing is on standard output, or part of a diff where writing it is what
failed or a signal came then. git's own code where a git call failed, its
message on standard error; 1 where no such read can be made, with a line `git-read: not run (<reason>)`, and where
standard output cannot be written; 2 for an argument it does not take; 128 + N where signal N ended it.

It runs no program the repository's configuration names. Each git call is git-read.py's inert read
(workflows-core:read-only-repos §9), the copy beside this script loaded by its path: its command serves no `add`, and
the capture needs one, `add -N`, so that a new file and a rename show. That `add` runs on a copy of the index, in a
folder of this script's own that it removes however it ends, SIGKILL aside: on the index itself its marks would stay on
the user's untracked files, and a later `git commit -a` of theirs would commit those.

Standard library only, Python 3.9 or newer. `python3 review-diff.py --selftest` builds repositories in a temporary
directory and compares the capture with plain git's in them.
"""
import importlib.util
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

USAGE = "review-diff.py [--base <id>] [--deleted-last] [--no-renames] [--name-only -z | --numstat -z] [-- <pathspec>...]"


def _git_read():
    """git-read.py, the copy beside this script, as a module."""
    spec = importlib.util.spec_from_file_location(
        "git_read", os.path.join(os.path.dirname(os.path.abspath(__file__)), "git-read.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


GR = _git_read()
INSIDE = "a submodule with uncommitted changes inside it, which this diff does not show"
ON_DISK = GR.FILTERED + "; what stands below is the file as it is on disk, so read the file itself"
UNKNOWN = "which other files a filter covers, or which other submodules hold uncommitted changes, could not all be read: %s"


def deleted_last(diff):
    """<diff>, git's own bytes, with the files it deletes behind the others. A line of a file's content opens with a
    blank, +, - or \\, so `diff --git ` at a line's start opens a file's part and nothing else."""
    parts = re.split(rb"(?m)^(?=diff --git )", diff)
    gone = [part for part in parts if re.match(rb"diff --git [^\n]*\ndeleted file mode ", part)]
    kept = [part for part in parts if part not in gone]
    if not gone or not b"".join(kept):
        return diff
    return b"".join(kept) + b"# Deleted files from here on, %d in %d lines: search them, there is nothing to read on.\n" % (
        len(gone), sum(part.count(b"\n") for part in gone)) + b"".join(gone)


class Failed(Exception):
    """A git call failed; `code` is what this script then exits with."""

    def __init__(self, code):
        super().__init__(code)
        self.code = 128 - code if code < 0 else code


class Usage(Exception):
    """This script takes no such arguments; str() says why."""


def form(args):
    """(whether it is a list and of which kind: "--name-only", "--numstat" or None, the pathspecs, the id --base names or
    None, whether --deleted-last stands there, the arguments without those two). Usage otherwise."""
    options, paths = (args[:args.index("--")], args[args.index("--") + 1:]) if "--" in args else (args, [])
    given = None
    if "--base" in options:
        at = options.index("--base")
        given = options[at + 1] if at + 1 < len(options) else ""
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", given):
            raise Usage("--base takes the full id of a tree")
        options, args = options[:at] + options[at + 2:], args[:at] + args[at + 2:]
    last = "--deleted-last" in options
    if last:
        at = options.index("--deleted-last")  # as in args, which the options open
        options, args = options[:at] + options[at + 1:], args[:at] + args[at + 1:]
    for option in options:
        if option not in ("--no-renames", "--name-only", "--numstat", "-z"):
            raise Usage("no %s here" % json.dumps(option))
    kinds = [kind for kind in ("--name-only", "--numstat") if kind in options]
    if len(kinds) > 1 or bool(kinds) != ("-z" in options):
        raise Usage("-z goes with one of --name-only and --numstat, and each of them with -z")
    if last and kinds:
        raise Usage("--deleted-last goes with no list")
    if paths and all(re.match(r":(/*[!^]|\((?:[^)]*,)?exclude[,)])", path) for path in paths):
        raise Usage("a pathspec that excludes stands beside one that does not")
    return (kinds[0] if kinds else None), paths, given, last, args


def capture(args, folder, repo=".", env=None, stderr=None):
    """(what goes to standard output, the lines about what it does not show), both bytes. <folder> is an empty one of the
    caller's, for the index copy; git's messages go to <stderr>, the process's own by default. Raises Failed, Usage and GR.NotRun."""
    kind, paths, given, last, args = form(args)
    env = os.environ if env is None else env
    read = GR.inert(repo, env)

    def git(*command, none=(), **kw):
        r = GR.run(read, *command, stdout=subprocess.PIPE, stderr=stderr, **kw)
        if r.returncode and r.returncode not in none:
            raise Failed(r.returncode)
        return r.stdout

    def line(*command, **kw):
        return os.fsdecode(git(*command, **kw)).removesuffix("\n")

    def items(*command):
        return [os.fsdecode(name) for name in git(*command).split(b"\0") if name]

    index, top = line("rev-parse", "--git-path", "index"), line("rev-parse", "--show-toplevel")
    local = set(line("rev-parse", "--local-env-vars").split("\n")) - {"GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT"}

    def under(name):
        return os.path.join(top, name)

    def here(name):
        """Whether the folder above it is in this work tree, not one a symbolic link leads to."""
        return os.path.realpath(os.path.dirname(under(name))) == os.path.normpath(
            os.path.join(os.path.realpath(top), os.path.dirname(name)))

    index, copy = os.path.join(read.repo, index), os.path.join(os.path.abspath(folder), "index")
    if os.path.exists(index):
        shutil.copy2(index, copy)  # with its time, by which git tells an edit made in the second it was written
    seen, inner, unread = [], set(), []
    try:
        seen, inner = GR.changes(read, *paths, untracked="no")  # by the user's own index, before the add writes the copy
    except GR.NotRun as e:
        unread.append(e)
    read.env["GIT_INDEX_FILE"] = copy
    def modes(*pathspecs):
        """{path: mode} of what the index holds."""
        return {name: head[:6] for head, _, name in (
            entry.partition("\t") for entry in items("ls-files", "-s", "-z", "--full-name", "--", *pathspecs))}

    tracked = modes(":/")
    subs = [name for name, mode in tracked.items() if mode == "160000"]
    # The add would look into each submodule it is given by git's own status there, under that repository's configuration;
    # and a temporary directory in the work tree is no work of the run's.
    left_out = [name for name in subs if here(name)]
    own_folder = os.path.relpath(os.path.realpath(folder), os.path.realpath(top))
    left_out += [] if own_folder.split(os.sep)[0] == os.pardir else [own_folder]
    git("add", "-N", "--ignore-removal", "--", ":/", *(":(top,exclude,literal)" + name for name in left_out))
    base = line("rev-parse", "--verify", given + "^{tree}") if given else (
        line("rev-parse", "-q", "--verify", "HEAD", none=(1,)) or line("hash-object", "-t", "tree", "--stdin"))
    nests = set()  # the user's repositories inside this one, read against a tree that holds them
    if given:
        # The add above leaves out what git ignores. A path that tree holds and the index lacks, though it stands on disk, is
        # one a rule written since ignores, not one the run deleted: the copy takes that tree's own entry for it, and git
        # compares the file. One that HEAD holds is out of the index by somebody's hand, and it stays a deletion. A nested
        # repository takes that entry too, since git lists one the add has marked even where nothing in it changed; what is
        # uncommitted inside one is asked for below, since git no longer lists it for that.
        held = modes(":/")
        old = nests = {name for name, mode in held.items() if mode == "160000" and name not in tracked}
        gone = {name for name in items("diff", "--no-relative", "--name-only", "--no-renames", "--diff-filter=D", "-z", base)
                if name not in held and os.path.lexists(under(name))
                and not any(name[:at] in held for at, c in enumerate(name) if c == "/")}  # in what is a repository now
        head = gone and line("rev-parse", "-q", "--verify", "HEAD", none=(1,))
        old = nests | gone.difference(items("ls-tree", "-r", "-z", "--name-only", "--full-tree", head) if head else ())
        entries = [entry for entry in items("ls-tree", "-r", "-z", "--full-tree", base) if (name := entry.partition("\t")[2]) in old
                   and (os.path.lexists(under(name + "/.git")) if entry.startswith("160000") else os.path.islink(under(name))
                        or not os.path.isdir(under(name)))] if old else []
        nests |= {entry.partition("\t")[2] for entry in entries if entry.startswith("160000")}
        if entries:
            git("update-index", "-z", "--index-info", input=b"".join(os.fsencode(entry) + b"\0" for entry in entries))
    asked = ("diff", "--no-relative", "--name-only", "--no-renames", "-z", base, "--", *paths)
    names, notes, covered, ignore = items(*asked), [], set(), {}

    try:
        whole = GR.Inert(top, read.env, read.drivers)
        covered = set(GR.filtered(whole, [name for name in names
                                             if os.path.isfile(under(name)) and not os.path.islink(under(name))]))
        # A file written in the second the index was is one whose content git compares, and without its filter that reads
        # as changed. Where nothing has written it since, by its times, size and mode, git is told so, on the copy.
        written = {entry[0] for xy, entry in seen if xy[1] != " "}
        still = [] if unread else [name for name in names if name in covered and name in tracked and name not in written]
        if still:
            r = GR.run(whole, "update-index", "--assume-unchanged", "-z", "--stdin",
                       input=b"".join(os.fsencode(name) + b"\0" for name in still), stderr=stderr)
            if r.returncode:
                raise Failed(r.returncode)
            names, covered = items(*asked), covered - set(still)
        ignore = GR._ignore_settings(whole, None)[0]
    except GR.NotRun as e:
        unread.append(e)
    diff = git("diff", "--no-relative", "--no-color", base, *args)

    def hidden(name, unsure):
        return name, INSIDE + ("; " + GR.FILTERED if unsure else "")

    listed = set(names)
    inside = [entry[0] for xy, entry in seen
              if xy[1] == "M" and entry[0] not in listed and os.path.isdir(under(entry[0]))]
    notes += [hidden(name, name in inner) for name in inside]
    notes += [(name, ON_DISK) for name in names if name in covered]
    own = {**{key: value for key, value in env.items() if key not in local}, "GIT_DIR": ".git"}
    # A submodule at another commit, or a new one, can hold uncommitted changes as well. The others are asked where the read
    # above could not say: at one submodule git cannot read it ends, and it leaves out the untracked files that
    # diff.ignoreSubmodules=none has git count.
    rest = [name for name in (modes(*paths) if paths else [*subs, *sorted(nests)]) if name not in listed and (
        name in nests or tracked.get(name) == "160000" and name not in inside
        and (unread or ignore.get(name, ignore.get(None)) == "none"))]
    for name in names + rest:
        if os.path.lexists(under(name + "/.git")) and here(name) and not os.path.islink(under(name)):
            # That tree cannot say which untracked files in a nested repository the run wrote: that there are any is said.
            untracked = "normal" if name in nests or ignore.get(name, ignore.get(None)) == "none" else "no"
            try:
                edits, unsure = GR.changes(GR.inert(under(name), own), untracked=untracked)
            except GR.NotRun as e:
                unread.append("%s: %s" % (json.dumps(name), e))
                continue
            if edits:
                notes.append(hidden(name, all(entry[0] in unsure for xy, entry in edits)))
                inside += [] if name in listed else [name]
    notes += [("", UNKNOWN % "; ".join(map(str, unread)))] if unread else []
    said = b"".join(b"# %s: %s\n" % (os.fsencode(json.dumps(name, ensure_ascii=False)),
                                     why.encode("utf-8", "surrogateescape")) for name, why in notes)
    if kind:
        added = b"%s\0" if kind == "--name-only" else b"0\t0\t%s\0"  # as plain git lists a submodule changed inside
        return diff + b"".join(added % os.fsencode(name) for name in inside), said
    return said + (deleted_last(diff) if last else diff), b""


def main(args):
    def end(signum, frame):
        for other in SIGNALS:
            signal.signal(other, signal.SIG_IGN)  # the folder is on its way out
        sys.exit(128 + signum)

    for signum in SIGNALS:
        if signal.getsignal(signum) is not signal.SIG_IGN:
            signal.signal(signum, end)
    try:
        with tempfile.TemporaryDirectory(prefix="dw-index-") as folder:
            out, said = capture(args, folder)
    except Usage as e:
        print("review-diff: usage: %s (%s)" % (USAGE, e), file=sys.stderr)
        return 2
    except GR.NotRun as e:
        print("git-read: not run (%s)" % e, file=sys.stderr)
        return 1
    except Failed as e:
        return e.code
    except OSError as e:
        print("review-diff: %s" % (e.strerror or e), file=sys.stderr)
        return 1
    try:
        sys.stderr.buffer.write(said)
        sys.stderr.flush()
        while out:
            out = out[os.write(1, out):]
    except OSError as e:
        print("review-diff: standard output cannot be written: %s" % (e.strerror or e), file=sys.stderr)
        return 1
    return 0


SIGNALS = (signal.SIGTERM, signal.SIGHUP, signal.SIGINT)


# --- the self-test ---------------------------------------------------------------------------


class _Repos:
    """The self-test's repositories, in one temporary directory, and git and this script run in them."""

    def __init__(self, tmp):
        self.tmp, self.count = tmp, 0
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "XDG_CONFIG_HOME"}
        self.env.update(HOME=tmp, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_ATTR_NOSYSTEM="1",
                        GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t")

    def git(self, repo, *args, check=True, env=None, **kw):
        kw = {"stdin": subprocess.DEVNULL, **({} if "input" not in kw else {"stdin": None}), **kw}
        if kw["stdin"] is None:
            del kw["stdin"]
        r = subprocess.run(["git", "-C", repo, "-c", "protocol.file.allow=always", "-c", "maintenance.auto=false", *args], env=env or self.env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw)
        if check and r.returncode:
            raise RuntimeError("git %s: %r" % (" ".join(args), r.stderr))
        return r

    def put(self, *parts, data=b"new\n", mode="wb"):
        path = os.path.join(*parts)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, mode) as fh:
            fh.write(data)
        return path

    def folder(self):
        self.count += 1
        path = os.path.join(self.tmp, "t%d" % self.count)
        os.mkdir(path)
        return path

    def tree(self, repo):
        """The working tree as a git tree, as code-handoff section 6.1 records one."""
        copy = os.path.join(self.folder(), "index")
        shutil.copy2(os.path.join(repo, ".git", "index"), copy)
        env = {**self.env, "GIT_INDEX_FILE": copy}
        self.git(repo, "add", "-A", "--", ":/", env=env)
        return self.git(repo, "write-tree", env=env).stdout.decode().strip()

    def commit(self, repo, message="c"):
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-q", "-m", message)

    def make(self, name="re po"):
        """One repository with a commit: text, a binary file, a link, a script, and names a shell or git would quote."""
        repo = os.path.join(self.folder(), name)
        os.mkdir(repo)
        self.git(repo, "init", "-q", "-b", "main")
        for k in range(9):
            self.put(repo, "f%d.txt" % k, data=b"".join(b"line %d %d\n" % (k, n) for n in range(20)))
        self.put(repo, "sub dir", "a.md", data=b"one\ntwo\n")
        self.put(repo, "sub dir", "deep", "x.md", data=b"x\n" * 9)
        self.put(repo, "bin.dat", data=bytes(range(256)) * 4)
        self.put(repo, "gr\u00f6\u00dfe.txt")
        self.put(repo, ODD)
        self.put(repo, "run.sh", data=b"echo\n")
        self.put(repo, ".gitignore", data=b"ign/\n*.o\n")
        os.symlink("f0.txt", os.path.join(repo, "link"))
        self.commit(repo)
        return repo

    def library(self, repo, path="lib mod"):
        """<repo> with a submodule at <path>, committed."""
        source = os.path.join(self.folder(), "lib")
        os.mkdir(source)
        self.git(source, "init", "-q", "-b", "main")
        self.put(source, "l.txt", data=b"l\n")
        self.commit(source)
        self.git(repo, "submodule", "--quiet", "add", source, path)
        self.git(repo, "commit", "-q", "-m", "sub")
        return os.path.join(repo, path)

    def plain(self, repo, *args, keep_time=True):
        """The same diff by plain git: the oracle. (exit code, output)"""
        copy = os.path.join(self.folder(), "index")
        index = os.path.join(repo, self.git(repo, "rev-parse", "--git-path", "index").stdout.decode().rstrip("\n"))
        if os.path.exists(index):
            (shutil.copy2 if keep_time else shutil.copyfile)(index, copy)
        env = {**self.env, "GIT_INDEX_FILE": copy}
        base = self.git(repo, "rev-parse", "-q", "--verify", "HEAD", check=False).stdout.decode().strip() or \
            self.git(repo, "hash-object", "-t", "tree", "--stdin").stdout.decode().strip()
        made = self.git(repo, "add", "-N", "--ignore-removal", ":/", env=env, check=False)
        if made.returncode:
            return made.returncode, b""
        r = self.git(repo, "-c", "diff.relative=false", "diff", "--no-ext-diff", "--no-textconv", "--no-color", base,
                     *args, env=env, check=False)
        return r.returncode, r.stdout

    def mine(self, repo, *args, env=None):
        """(exit code, output, the lines about what it does not show), without a new process."""
        try:
            return (0, *capture(list(args), self.folder(), repo, env or self.env, subprocess.DEVNULL))
        except Failed as e:
            return e.code, b"", b""

    def script(self, repo, *args, env=None, **kw):
        """The command, run as its callers run it."""
        return subprocess.run([sys.executable, os.path.abspath(__file__), *args], cwd=repo, env=env or self.env,
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw)


ODD = "a \"quote\"\nand a break.txt"
LISTS = (("--no-renames", "--name-only", "-z"), ("--numstat", "-z"))
FORMS = ((), *LISTS, ("--", ":(top,literal)f1.txt", ":(top,literal)" + ODD, ":(top,literal)sub dir/a.md"))
SETTINGS = ("diff.relative=true", "diff.noprefix=true", "diff.mnemonicPrefix=true", "core.quotePath=false",
            "diff.renames=copies", "diff.renames=false", "color.ui=always", "core.autocrlf=true", "diff.context=0",
            "status.showUntrackedFiles=no", "diff.orderFile=.gitignore")


def _edited(t, repo):
    t.put(repo, "f1.txt", data=b"more\n", mode="ab")
    t.put(repo, "sub dir", "a.md", data=b"three\n", mode="ab")


def _everything(t, repo):
    _edited(t, repo)
    os.rename(os.path.join(repo, "f2.txt"), os.path.join(repo, "moved 2.txt"))
    os.remove(os.path.join(repo, "f3.txt"))
    t.put(repo, "sub dir", "n\u00e9w.txt")
    t.put(repo, "empty", data=b"")
    t.put(repo, "new dir", "in", "y.txt")
    t.put(repo, "ign", "z")
    t.put(repo, "bin.dat", data=b"\0\1", mode="ab")
    t.put(repo, "new.bin", data=b"\0" * 30)
    t.put(repo, ODD, data=b"z\n", mode="ab")
    os.chmod(os.path.join(repo, "run.sh"), 0o755)
    os.remove(os.path.join(repo, "link"))
    os.symlink("f4.txt", os.path.join(repo, "link"))


def _staged(t, repo):
    _everything(t, repo)
    t.git(repo, "add", "f1.txt")
    t.put(repo, "f1.txt", data=b"again\n", mode="ab")
    t.git(repo, "mv", "f5.txt", "f5 b.txt")
    t.git(repo, "rm", "-q", "f6.txt")
    t.git(repo, "rm", "-q", "--cached", "f7.txt")
    t.git(repo, "add", "-N", "empty")
    # One that stands nowhere but in the index, so that every file system takes the name.
    blob = t.git(repo, "hash-object", "-w", "--stdin", input=b"x\n").stdout.decode().strip().encode()
    t.git(repo, "update-index", "-z", "--index-info", input=b"100644 %s\tn\xffot utf8\0" % blob)


def _unborn(t, repo):
    shutil.rmtree(os.path.join(repo, ".git"))
    t.git(repo, "init", "-q", "-b", "main")


def _unborn_staged(t, repo):
    _unborn(t, repo)
    t.git(repo, "add", "f1.txt", "f2.txt")
    t.put(repo, "f1.txt", data=b"k\n", mode="ab")


def _sparse(t, repo):
    t.git(repo, "sparse-checkout", "set", "sub dir")
    t.put(repo, "sub dir", "a.md", data=b"three\n", mode="ab")


def _nested(t, repo):
    _edited(t, repo)
    nest = os.path.join(repo, "nest")
    os.mkdir(nest)
    t.git(nest, "init", "-q")
    t.put(nest, "a")
    t.commit(nest)


def _submodule(t, repo):
    _edited(t, repo)
    t.library(repo)


def _submodule_moved(t, repo):
    t.git(t.library(repo), "commit", "-q", "--allow-empty", "-m", "on")


def _submodule_gone(t, repo):
    shutil.rmtree(t.library(repo))


def _submodule_untracked(t, repo):
    t.put(t.library(repo), "u.txt")


def _submodule_linked(t, repo):
    """The folder above a submodule replaced by a symbolic link to where it went, with a change in the submodule."""
    t.library(repo, "sub dir/lib")
    away = os.path.join(t.folder(), "away")
    os.rename(os.path.join(repo, "sub dir"), away)
    os.symlink(away, os.path.join(repo, "sub dir"))
    t.put(away, "lib", "l.txt", data=b"in\n", mode="ab")


STATES = (lambda t, repo: None, _edited, _everything, _staged, _unborn, _unborn_staged, _sparse, _nested, _submodule,
          _submodule_moved, _submodule_gone, _submodule_untracked, _submodule_linked)


def case_as_plain_git(t):
    """Each state, in each form, from the top level and from a subfolder: plain git's own bytes, and nothing left out."""
    for state in STATES:
        repo = t.make()
        state(t, repo)
        before = _index(t, repo)
        for args in FORMS:
            for where in (repo, os.path.join(repo, "sub dir")):
                if os.path.islink(where):
                    continue  # it leads out of the repository
                yield "%s %s %s" % (state.__name__, args, where[-7:]), (*t.plain(repo, *args), b""), t.mine(where, *args)
        yield state.__name__ + ": the index as it was", before, _index(t, repo)


def case_deleted_last(t):
    """--deleted-last: the deleted files behind the others, each part as git gives it, and refused beside a list."""
    repo = t.make()
    _edited(t, repo)
    t.put(repo, "f0.txt", data=b"diff --git a/x b/x\ndeleted file mode 100644\n")
    whole = t.mine(repo)[1]
    yield "nothing deleted: the same bytes", whole, t.mine(repo, "--deleted-last")[1]
    for name in ("f2.txt", "f3.txt"):
        os.remove(os.path.join(repo, name))
    whole, last = t.mine(repo)[1], t.mine(repo, "--deleted-last")[1]
    head, mark, tail = last.partition(b"# Deleted files from here on, 2 in ")
    line, _, tail = tail.partition(b"\n")
    yield "the same parts, the deleted ones last", (sorted(re.split(rb"(?m)^(?=diff --git )", whole)), 0, 2), (
        sorted(re.split(rb"(?m)^(?=diff --git )", head + tail)), len(re.findall(rb"(?m)^deleted file mode", head)),
        len(re.findall(rb"(?m)^deleted file mode", tail)))
    yield "it counts their lines", str(tail.count(b"\n")).encode(), line.split(b" ")[0]
    yield "with --base too", True, b"\n# Deleted files from here on, 2 in " in t.mine(
        repo, "--base", t.git(repo, "rev-parse", "HEAD^{tree}").stdout.decode().strip(), "--deleted-last")[1]
    for name in ("f1.txt", "f0.txt", "sub dir/a.md"):
        os.remove(os.path.join(repo, *name.split("/")))
    only = (":(top)*.txt",)
    yield "nothing else but deletions: the same bytes", t.mine(repo, "--", *only)[1], t.mine(repo, "--deleted-last", "--", *only)[1]
    yield "beside a list it is refused", 2, t.script(repo, "--deleted-last", "--name-only", "-z").returncode


def case_settings(t):
    """Each setting that changes what a diff prints, or could leave a file out of it."""
    repo = t.make()
    _staged(t, repo)
    for setting in SETTINGS:
        key, value = setting.split("=")
        t.git(repo, "config", key, value)
        for args in FORMS:
            yield "%s %s" % (setting, args), (*t.plain(repo, *args), b""), t.mine(os.path.join(repo, "sub dir"), *args)
        t.git(repo, "config", "--unset", key)


def _index(t, repo):
    path = os.path.join(repo, t.git(repo, "rev-parse", "--git-path", "index").stdout.decode().rstrip("\n"))
    if not os.path.exists(path):
        return None
    with open(path, "rb") as fh:
        return fh.read(), os.stat(path).st_mtime_ns


def case_command(t):
    """The command prints what capture() gives, from a linked worktree too, and leaves nothing behind."""
    repo = t.make()
    linked = os.path.join(t.folder(), "linked wt")
    t.git(repo, "worktree", "add", "-q", "--detach", linked)
    _everything(t, linked)
    left = t.folder()
    # An encoding of one byte a character, as a locale can give: the bytes are the same.
    for env in ({}, {"LC_ALL": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}):
        for args in FORMS:
            r = t.script(os.path.join(linked, "sub dir"), *args, env={**t.env, "TMPDIR": left, **env})
            yield "%s %s" % (args, env), (0, t.plain(linked, *args)[1], b""), (r.returncode, r.stdout, r.stderr)
    yield "nothing left behind", [], os.listdir(left)


def case_submodules(t):
    """What plain git marks -dirty is named: a submodule changed inside, at its commit, at another, new, or a nested one."""
    note = b"# \"%s\": " + INSIDE.encode() + b"\n"

    def undirty(text):
        return text.replace(b"-dirty\n", b"\n")

    for what in ("at its commit", "at another commit", "new", "nested"):
        repo = t.make()
        _edited(t, repo)
        name = "nest" if what == "nested" else "lib mod"
        if what == "nested":
            _nested(t, repo)
            t.put(repo, "nest", "a", data=b"in\n", mode="ab")
        else:
            lib = t.library(repo)
            if what == "at another commit":
                t.git(lib, "commit", "-q", "--allow-empty", "-m", "on")
            if what == "new":
                t.git(repo, "reset", "-q", "--soft", "HEAD^")
            t.put(lib, "l.txt", data=b"in\n", mode="ab")
        code, plain = t.plain(repo)
        yield what + ": plain git marks it", True, code == 0 and plain.count(b"-dirty\n") == 1
        got, listed = t.mine(repo), what != "at its commit"
        # At its own commit, all plain git has of it is that mark, in a block of its own.
        expected = undirty(plain) if listed else plain.replace(plain[plain.index(b"diff --git a/lib mod"):plain.index(
            b"-dirty\n") + 7], b"")
        yield what, (0, note % name.encode() + expected, b""), got
        for args in LISTS:
            code, out, said = t.mine(repo, *args)
            yield "%s %s" % (what, args), (0, sorted(t.plain(repo, *args)[1].split(b"\0")), note % name.encode()), (
                code, sorted(out.split(b"\0")), said)
        yield what + ", asked of another file", (*t.plain(repo, "--", "f1.txt"), b""), t.mine(repo, "--", "f1.txt")
    repo = t.make()
    t.put(t.library(repo, "well"), "l.txt", data=b"in\n", mode="ab")
    t.put(t.library(repo), ".git", data=b"gitdir: nowhere\n")
    _edited(t, repo)
    code, out, said = t.mine(repo)
    yield "one git cannot read, beside one it can", (0, True, True), (
        code, out.startswith(note % b"well" + b'# "": which other files'), b"b/f1.txt" in out)
    yield "and the list", (0, b"f1.txt\0sub dir/a.md\0well\0"), t.mine(repo, *LISTS[0])[:2]
    yield "and a list of others", (0, b"f1.txt\0"), t.mine(repo, *LISTS[0], "--", "lib mod", "f1.txt")[:2]
    t.git(repo, "config", "filter.x.clean", "cat")
    t.put(repo, ".gitattributes", data=b"f1.txt filter=x\n")
    code, out, said = t.mine(repo)
    yield "a file a filter covers beside it", (0, True, True), (
        code, b'# "f1.txt": ' + ON_DISK.encode() + b"\n" in out, b"b/f1.txt" in out)


def case_submodule_settings(t):
    """Where the configuration has git count a submodule's untracked files, it is named for them; one asked of from a caller
    that names a repository of its own is still read as itself; and a filter in one is said to leave it in doubt."""
    note = b"# \"lib mod\": " + INSIDE.encode()
    for setting in ("submodule.lib mod.ignore=none", "diff.ignoreSubmodules=none"):
        for moved in (False, True):
            repo = t.make()
            lib = t.library(repo)
            if moved:
                t.git(lib, "commit", "-q", "--allow-empty", "-m", "on")
            t.put(lib, "u.txt")
            key, value = setting.split("=")
            t.git(repo, "config", key, value)
            yield "%s, moved: %s" % (setting, moved), (True, note + b"\n", b"lib mod\0"), (
                t.plain(repo)[1].count(b"-dirty\n") == 1, t.mine(repo)[1][:len(note) + 1], t.mine(repo, *LISTS[0])[1])
    repo = t.make()
    lib = t.library(repo)
    t.git(lib, "config", "filter.x.clean", "tr l L")
    t.put(repo, ".git", "modules", "lib mod", "info", "attributes", data=b"* filter=x\n")
    t.put(lib, "l.txt", data=b"l l\n")
    t.commit(lib)
    os.utime(os.path.join(lib, "l.txt"), (5, 5))
    env = {**t.env, "GIT_DIR": os.path.join(repo, ".git"), "GIT_WORK_TREE": repo}
    yield "in doubt, with a repository the caller names", (0, True), (
        t.mine(repo, env=env)[0], t.mine(repo, env=env)[1].startswith(note + b"; " + GR.FILTERED.encode() + b"\ndiff "))
    t.git(repo, "add", "lib mod")
    t.git(repo, "commit", "-q", "-m", "on")
    yield "in doubt, at its commit", (0, note + b"; " + GR.FILTERED.encode() + b"\n", b""), t.mine(repo)


def case_filter(t):
    """What a filter covers is listed wherever it was written, and named; the filter is not run."""
    repo, ran = t.make(), os.path.join(t.folder(), "ran")
    filter_ = t.put(t.folder(), "clean", data=b"#!/bin/sh\necho x >> '%s'\nprintf 'pointer '; wc -c\n" % ran.encode())
    os.chmod(filter_, 0o755)
    t.git(repo, "config", "filter.big.clean", "'%s'" % filter_)
    t.put(repo, ".gitattributes", data=b"*.big filter=big\nlink filter=big\n")  # a link has no filter, whatever covers it
    for name in ("touched", "edited", "gone", "left"):
        os.utime(t.put(repo, name + ".big", data=name.encode() * 9 + b"\n"), (7, 7))
    t.commit(repo)
    os.utime(os.path.join(repo, "touched.big"), (9, 9))
    t.put(repo, "edited.big", data=b"more\n", mode="ab")
    t.put(repo, "new.big")
    os.remove(os.path.join(repo, "gone.big"))
    os.remove(os.path.join(repo, "link"))
    os.symlink("f4.txt", os.path.join(repo, "link"))
    _edited(t, repo)
    os.remove(ran)
    code, out, said = t.mine(repo)
    names = t.mine(repo, *LISTS[0])[1]
    yield "the filter ran", False, os.path.exists(ran)
    line = b"# \"%s.big\": " + ON_DISK.encode() + b"\n"
    yield "each is named", (0, True), (code, out.startswith(line % b"edited" + line % b"new" + line % b"touched" + b"diff --git"))
    yield "the list", t.plain(repo, *LISTS[0])[1].split(b"\0"), [name for name in names.split(b"\0") if name != b"touched.big"]
    yield "each edit is shown", True, b"\n+more\n" in out and b"\n+new\n" in out
    # What git lists by more than a changed content: a mode the index alone was given, a conflict, a link or a folder in a
    # file's place, and a new file the index knows by name alone. Each is in the list, as plain git has it.
    repo = t.make()
    t.git(repo, "config", "filter.big.clean", "cat")
    t.put(repo, ".gitattributes", data=b"*.big filter=big\n")
    for name in ("mode", "both", "linked", "folder"):
        t.put(repo, name + ".big", data=name.encode() + b"\n")
    os.chmod(os.path.join(repo, "mode.big"), 0o755)
    t.commit(repo)
    t.git(repo, "add", "--chmod=-x", "mode.big")
    t.git(repo, "commit", "-q", "-m", "mode")
    blob = t.git(repo, "rev-parse", "HEAD:both.big").stdout.decode().strip().encode()
    t.git(repo, "update-index", "-z", "--index-info", input=b"0 %s\tboth.big\0" % (b"0" * len(blob)) + b"".join(
        b"100644 %s %d\tboth.big\0" % (blob, stage) for stage in (1, 2, 3)))
    for name in ("linked.big", "folder.big"):
        os.remove(os.path.join(repo, name))
    os.symlink("f1.txt", os.path.join(repo, "linked.big"))
    t.put(repo, "folder.big", "in.txt")
    t.put(repo, "named.big")
    t.git(repo, "add", "-N", "named.big")
    for args in LISTS:
        yield "by more than content %s" % (args,), t.plain(repo, *args), t.mine(repo, *args)[:2]
    yield "the mode is shown", True, b"old mode 100644\nnew mode 100755\n" in t.mine(repo)[1]
    # Written in the second the index was, as a checkout can leave them: git compares what the filter makes of each and
    # lists none that is the same. The capture has no such output, and lists none that nothing has written since.
    for new in (False, True):
        repo = t.make()
        t.git(repo, "config", "filter.big.clean", "'%s'" % filter_)
        t.put(repo, ".gitattributes", data=b"*.big filter=big\n")
        for name in ("one.big", "two.big", "staged.big"):
            t.put(repo, name, data=name.encode() * 9 + b"\n")
        t.commit(repo)
        t.put(repo, "staged.big", data=b"another\n")
        t.git(repo, "add", "staged.big")
        when = 1_700_000_000_500_000_000  # half past a second: git-read.py trusts no time without a fraction
        for name in ("one.big", "two.big", "staged.big"):
            os.utime(os.path.join(repo, name), ns=(when, when))
        if os.stat(os.path.join(repo, "one.big")).st_mtime_ns != when:
            print("     filter: this file system keeps no fraction of a second, so that leg is skipped")
            break
        t.git(repo, "update-index", "-q", "--refresh")
        if new:
            t.put(repo, "new.txt")
        _edited(t, repo)
        t.git(repo, "config", "core.trustctime", "false")
        for args in FORMS:
            os.utime(os.path.join(repo, ".git", "index"), ns=(when + 4 * 10**8,) * 2)
            got = t.mine(repo, *args)
            yield "in the index's second%s %s" % (", with a new file" if new else "", args), (*t.plain(repo, *args), b""), got


def case_folder_inside(t):
    """A temporary directory in the work tree: the index copy in it is no part of the capture."""
    repo = t.make()
    _edited(t, repo)
    inside = os.path.join(repo, "tmp dir")
    os.mkdir(inside)
    r = t.script(repo, *LISTS[0], env={**t.env, "TMPDIR": inside})
    yield "not listed", (0, t.plain(repo, *LISTS[0])[1], b""), (r.returncode, r.stdout, r.stderr)


def case_same_second(t):
    """An edit that keeps the size, made in the second git wrote its index, is shown: with a newer time on the copy it is
    missed, as the capture missed it until 4.77.0."""
    repo = t.make()
    t.git(repo, "config", "core.trustctime", "false")  # what no test can set on a file, and one second would hide
    when = (1_700_000_000, 1_700_000_000)
    path = t.put(repo, "f1.txt", data=b"A" * 40 + b"\n")
    os.utime(path, when)
    t.commit(repo)
    t.put(repo, "f1.txt", data=b"B" * 40 + b"\n")
    os.utime(path, when)
    os.utime(os.path.join(repo, ".git", "index"), when)
    yield "a copy with a new time misses it", (0, b""), t.plain(repo, keep_time=False)
    yield "the capture shows it", (True, True), (b"\n+BBBB" in t.plain(repo)[1], t.mine(repo) == (*t.plain(repo), b""))


def case_partial_clone(t):
    """In a clone without contents, what is checked out is enough, and the remote is not asked."""
    source, ran = t.make(), os.path.join(t.folder(), "asked")
    t.git(source, "config", "uploadpack.allowFilter", "true")
    repo = os.path.join(t.folder(), "clone")
    t.git(t.tmp, "clone", "-q", "--filter=blob:none", "file://" + source, repo)
    t.git(repo, "config", "remote.origin.uploadpack", "echo x >> '%s'; false" % ran)
    _everything(t, repo)
    for args in FORMS:
        yield str(args), (*t.plain(repo, *args), b""), t.mine(repo, *args)
    yield "the remote was asked", False, os.path.exists(ran)


def case_base(t):
    """--base: what changed since a tree recorded earlier, and nothing of what was there before it."""
    repo = t.make()

    def lines(first, last):
        return b"".join(b"line 1 %d\n" % n for n in range(1, 19)).join((first, last))

    t.put(repo, "f1.txt", data=lines(b"the user's\n", b"line 1 19\n"))
    t.put(repo, "f2.txt", data=b"the user's\n")
    t.put(repo, "notes.md", data=b"the user's\n")
    os.remove(os.path.join(repo, "f3.txt"))
    before = t.tree(repo)
    for args in FORMS:
        yield "nothing since %s" % (args,), (0, b"", b""), t.mine(repo, "--base", before, *args)
    t.put(repo, "f1.txt", data=lines(b"the user's\n", b"the fix\n"))
    t.put(repo, "f4.txt", data=b"the fix\n")
    t.put(repo, "sub dir", "new.md", data=b"the fix\n")
    os.remove(os.path.join(repo, "f5.txt"))
    after = t.tree(repo)
    for args in FORMS:
        want = t.git(repo, "diff", "--no-color", before, after, *args).stdout
        yield "since %s" % (args,), (0, want, b""), t.mine(repo, "--base", before, *args)
    out = t.mine(repo, "--base", before)[1]
    yield "the fix alone", (True, False, False, False), (
        b"\n+the fix\n" in out, b"+the user's" in out, b"notes.md" in out, b"f3.txt" in out)
    r = t.script(os.path.join(repo, "sub dir"), "--base", before)
    yield "the command", (0, out, b""), (r.returncode, r.stdout, r.stderr)
    head = t.git(repo, "rev-parse", "HEAD").stdout.decode().strip()
    yield "a commit is its tree", t.mine(repo), t.mine(repo, "--base", head)
    for what, name in (("no object", "0" * 40), ("no tree", t.git(repo, "rev-parse", "HEAD:f1.txt").stdout.decode().strip())):
        r = t.script(repo, "--base", name)
        yield what, (128, b"", True), (r.returncode, r.stdout, bool(r.stderr))


def case_base_ignored(t):
    """--base, and a path no commit held that a rule written since ignores: it stands on disk, so it was not deleted."""
    repo = t.make()
    t.put(repo, "se cret.env", data=b"KEY=the user's\n")
    t.put(repo, "left", "a.txt", data=b"left\n")
    t.put(repo, "left", "b.txt", data=b"left\n")
    t.put(repo, "left", "gone.txt", data=b"left\n")
    os.symlink("a.txt", os.path.join(repo, "left", "to a"))
    nested = os.path.join(repo, "nest")
    os.mkdir(nested)
    t.git(nested, "init", "-q", "-b", "main")
    t.put(nested, "n.txt")
    t.commit(nested)
    before = t.tree(repo)
    t.put(repo, ".gitignore", data=b"*.env\nleft/\nnest/\nf6.txt\n", mode="ab")
    want = t.git(repo, "diff", "--no-color", before, "--", ".gitignore").stdout
    yield "a rule alone", (0, want, b""), t.mine(repo, "--base", before)
    yield "a rule alone, listed", (0, b".gitignore\0", b""), t.mine(repo, "--base", before, "--name-only", "-z")
    t.put(repo, "left", "b.txt", data=b"the run's\n")
    os.remove(os.path.join(repo, "left", "gone.txt"))
    t.git(repo, "rm", "-q", "--cached", "f6.txt")  # a commit holds it and the next will not: a deletion, though it stands
    out = t.mine(repo, "--base", before)[1]
    yield "what the run did there", (0, b".gitignore\0f6.txt\0left/b.txt\0left/gone.txt\0", b""), t.mine(
        repo, "--base", before, "--no-renames", "--name-only", "-z")
    yield "a changed line, not a deleted file", (True, False, 2), (
        b"-left\n+the run's\n" in out, b"the user's" in out, out.count(b"\ndeleted file mode"))
    yield "one of them by its name", (0, b"left/b.txt\0", b""), t.mine(repo, "--base", before, "--name-only", "-z", "--", "left/b.txt")
    t.put(repo, "swap", data=b"a file\n")
    before = t.tree(repo)
    os.remove(os.path.join(repo, "swap"))
    t.put(repo, "swap", "in.txt")
    yield "a folder in a file's place", (0, b"swap\0swap/in.txt\0", b""), t.mine(repo, "--base", before, "--no-renames", "--name-only", "-z")
    t.put(repo, "lib", "l.txt")
    before = t.tree(repo)
    t.git(os.path.join(repo, "lib"), "init", "-q", "-b", "main")
    t.commit(os.path.join(repo, "lib"))
    yield "a folder that is a repository now", (0, b"lib\0lib/l.txt\0", b""), t.mine(repo, "--base", before, "--no-renames", "--name-only", "-z")
    shutil.rmtree(os.path.join(repo, "sub dir"))
    t.put(repo, "sub dir", data=b"the user's file, where a commit holds a folder\n")
    before = t.tree(repo)
    t.put(repo, ".gitignore", data=b"sub dir\n", mode="ab")
    yield "a file in a folder's place", (0, b".gitignore\0", b""), t.mine(repo, "--base", before, "--name-only", "-z")
    t.put(repo, "lib", "l.txt", data=b"moved\n")
    t.commit(os.path.join(repo, "lib"))
    yield "a commit in a nested repository", True, b"\n+Subproject commit " in t.mine(repo, "--base", before)[1]
    yield "nothing staged for the user", b"", t.git(repo, "diff", "--cached", "--name-only", "--", "left", "nest", "*.env").stdout


def case_base_nested(t):
    """--base, and a repository of the user's inside this one: what the run changed in it, committed or not, is said."""
    repo = t.make()
    nest = os.path.join(repo, "ne st")
    os.mkdir(nest)
    t.git(nest, "init", "-q", "-b", "main")
    t.put(nest, "n.txt")
    t.commit(nest)
    t.put(repo, "zz.txt")
    before = t.tree(repo)
    line = b'# "ne st": ' + INSIDE.encode() + b"\n"
    kinds = (("a file edited", lambda: t.put(nest, "n.txt", data=b"the run's\n")),
             ("a file added", lambda: (t.git(nest, "checkout", "-q", "--", "."), t.put(nest, "new.txt"))))
    for hidden in (False, True):
        rule = [b".gitignore\0", t.git(repo, "diff", "--no-color", before, "--", ".gitignore").stdout] if hidden else [b"", b""]
        for form, clean in (((), rule[1]), (("--name-only", "-z"), rule[0])):
            yield "nothing in it, hidden %s %s" % (hidden, form), (0, clean, b""), t.mine(repo, "--base", before, *form)
        for what, write in kinds:
            write()
            for spec in ((), ("--", "ne st"), ("--", "ne st", "f1.txt")):
                name = "%s, hidden %s %s" % (what, hidden, spec)
                yield name, (0, line + (b"" if spec else rule[1]), b""), t.mine(repo, "--base", before, *spec)
                for form, entry in ((("--name-only", "-z"), b"ne st\0"), (("--numstat", "-z"), b"0\t0\tne st\0")):
                    code, out, said = t.mine(repo, "--base", before, *form, *spec)
                    yield "%s %s" % (name, form), (0, True, line), (code, out.endswith(entry), said)
            yield "%s, hidden %s, elsewhere" % (what, hidden), (0, b"", b""), t.mine(repo, "--base", before, "--name-only", "-z", "--", "f1.txt")
        os.remove(os.path.join(nest, "new.txt"))
        t.put(repo, ".gitignore", data=b"ne st/\n", mode="ab")
    t.put(nest, "n.txt", data=b"the run's\n")
    t.commit(nest)
    t.put(nest, "new.txt")
    out = t.mine(repo, "--base", before)[1]
    yield "a commit there, and a file beside it", (True, True), (line in out, b"\n+Subproject commit " in out)
    shutil.rmtree(os.path.join(nest, ".git"))
    t.git(repo, "checkout", "-q", "--", ".gitignore")
    yield "no repository any more", (0, b"ne st\0ne st/n.txt\0ne st/new.txt\0", b""), t.mine(
        repo, "--base", before, "--no-renames", "--name-only", "-z")


def case_fails(t):
    """Where it cannot be made, nothing is printed and the code is not 0."""
    repo, outside = t.make(), t.folder()
    _edited(t, repo)
    r = t.script(outside, env={**t.env, "GIT_CEILING_DIRECTORIES": t.tmp})
    yield "no repository", (128, b"", True), (r.returncode, r.stdout, b"not a git repository" in r.stderr)
    for args in (("--cached",), ("--output=x",), ("--ext-diff",), ("--name-only",), ("-z",), ("HEAD",), ("--name-only", "--numstat", "-z"),
                 ("--base",), ("--base", "HEAD"), ("--base", "--output=x"), ("--base", "0" * 40, "--base", "0" * 40),
                 ("--", ":!f1.txt"), ("--", ":/!f1.txt", ":(top,exclude)x")):
        r = t.script(repo, *args)
        yield "%s" % (args,), (2, b"", True), (r.returncode, r.stdout, r.stderr.startswith(b"review-diff: usage: "))
    unread = t.put(repo, "unread")
    os.chmod(unread, 0)
    if os.access(unread, os.R_OK):
        print("     fails: this user reads a file of mode 0, so that leg is skipped")
    else:
        r = t.script(repo)
        yield "a file git cannot read", (128, b"", True), (r.returncode, r.stdout, b"unread" in r.stderr)
    os.remove(unread)
    index = os.path.join(repo, ".git", "index")
    os.chmod(index, 0)
    if not os.access(index, os.R_OK):
        r = t.script(repo)
        yield "an index it cannot read", (1, b"", True), (r.returncode, r.stdout, r.stderr.startswith(b"review-diff: "))
    os.chmod(index, 0o644)
    with open(os.path.join(repo, ".git", "config"), "ab") as fh:
        fh.write(b"[broken\n")
    r = t.script(repo)
    yield "a configuration git cannot read", (1, b"", True), (r.returncode, r.stdout, r.stderr.startswith(b"git-read: not run ("))


def case_signalled(t):
    """A signal while git runs: the folder with the index copy goes, and the code says which signal."""
    repo, real = t.make(), shutil.which("git", path=t.env.get("PATH", os.defpath))
    for signum in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        left, stub = t.folder(), t.folder()
        ready = os.path.join(stub, "ready")
        os.chmod(t.put(stub, "git", data=b"#!/bin/sh\ncase \" $* \" in *' add '*) echo x > '%s'; exec sleep 30;; esac\n"
                       b"exec '%s' \"$@\"\n" % (ready.encode(), real.encode())), 0o755)
        env = {**t.env, "TMPDIR": left, "PATH": stub + os.pathsep + t.env.get("PATH", os.defpath)}
        p = subprocess.Popen([sys.executable, os.path.abspath(__file__)], cwd=repo, env=env, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             # One this test was started with ignored, as nohup has it, stays so in what it starts.
                             preexec_fn=lambda: [signal.signal(each, signal.SIG_DFL) for each in SIGNALS])
        limit = time.monotonic() + 20
        while not os.path.exists(ready) and time.monotonic() < limit:
            time.sleep(0.02)
        held = os.listdir(left)
        p.send_signal(signum)
        out, _ = p.communicate(timeout=20)
        yield signum.name, (1, 128 + signum, b"", []), (len(held), p.returncode, out, os.listdir(left))


def case_runs_no_program(t):
    """git-read.py's own hostile repositories, each vector's settings in each: plain git runs their programs on this
    capture, and the script none. A submodule's own filter, which no setting of the outer repository's reaches, is one."""
    tmp = os.path.realpath(t.folder())
    lab = GR._Lab(tmp)
    more = b"".join(v.config for v in lab.vectors() if not v.skip)
    for name in ("r", "sup"):
        lab.put(name + "/.git/config", more, "ab")
        lab.put(name + "/new.txt", b"new\n")
        t.env, kept = lab.env, t.env
        try:
            lab.before(name)
            t.plain(lab.path(name))
            expected = {"r": {"fsmonitor", "clean", "process", "hook-dir"}, "sup": {"sub-clean"}}[name]
            yield name + ": plain git runs them", set(), expected - set(lab.marks())
            for args in FORMS[:3]:
                lab.before(name)
                code, out, said = t.mine(lab.path(name), *args)
                yield "%s %s" % (name, args), (0, True, []), (code, b"new.txt" in out, lab.marks())
            lab.before(name)
            r = t.script(lab.path(name))
            yield name + ": the command", (0, True, []), (r.returncode, b"b/new.txt" in r.stdout, lab.marks())
        finally:
            t.env = kept
    r = t.script(lab.path("holder/laid-out"), env=lab.env)
    yield "a folder laid out as a git directory", (True, b"", []), (r.returncode != 0, r.stdout, lab.marks())


CASES = (case_as_plain_git, case_deleted_last, case_settings, case_command, case_submodules, case_submodule_settings, case_filter,
         case_folder_inside, case_same_second,
         case_partial_clone, case_base, case_base_ignored, case_base_nested, case_fails, case_signalled, case_runs_no_program)


def selftest():
    done = failed = 0
    for case in CASES:
        name, checks, bad, start = case.__name__.removeprefix("case_"), 0, 0, time.monotonic()
        with tempfile.TemporaryDirectory(prefix="review-diff-") as tmp:
            try:
                for what, expected, got in case(_Repos(os.path.realpath(tmp))):
                    checks += 1
                    if expected != got:
                        bad += 1
                        print("FAIL %s: %s\n     expected %.1500r\n     got      %.1500r" % (name, what, expected, got))
            except Exception as e:  # a case that cannot finish is a failure of that case alone
                bad += 1
                print("FAIL %s: %s: %s" % (name, type(e).__name__, e))
        print("%s %s (%d checks, %.1f s)" % ("FAIL" if bad else "ok  ", name, checks, time.monotonic() - start))
        done, failed = done + checks, failed + bad
    print("review-diff selftest: %s" % ("FAIL (%d of %d checks)" % (failed, done) if failed else "PASS (%d checks)" % done))
    return 1 if failed else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    sys.exit(main(sys.argv[1:]))
