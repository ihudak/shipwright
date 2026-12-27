#!/usr/bin/env python3
"""open-copies.py -- where a document is changed by work that is not merged, seen from the branch a checkout stands on.

  open-copies.py look --specs <SPECS_PATH> --default-ref <default-ref> --path=<path> [--gone=<ref>]...
  open-copies.py reach --specs <SPECS_PATH> --path=<path> --branch=<branch>
  open-copies.py --selftest

A correction belongs on the copy whose pull request is open. look says whether that is the copy that stands here, and what
to run where it is not; the rule, and what a run does with the answer, is the prompt-corrections reference.

A branch holds an open copy of <path>, relative to --specs, where it changed the file since it left the default branch and
neither the default branch nor HEAD has held that change: merging the branch's version into any version either has held since
would change it, and no such merge made one of the version before. So a branch that merged is passed over however it merged --
a squash, a rebase, another branch's pull request -- and whatever was written over it since, and so is one that only carries
another's version along, as a branch stacked on it does; one whose conflict a person settled by hand is not. A note counts,
since a correction is a new version of the document. The document is followed where its folder was renamed: over the renames
git sees, on the default branch or on the branch itself, and by its own key: to a file of its name below specifications/ whose
frontmatter holds that key, whole. It is never followed over a copy, nor to a file under another key: that is another
document, written after the same template.
<path> is found in either spelling of an accented letter, one character or two, as this checkout's commit or the default branch
holds it, else a branch, save where this disk has two files under the two: on a Mac, git holds the one and a folder on disk can
have the other.
Local branches and origin's are read as this clone holds them, less those whose every ref a --gone names, which origin has no
longer: nothing is fetched and no remote is asked. A local branch that was pushed, is on origin no longer and was pruned here
is passed over: its pull request was closed.

waiting-versions.py asks the same of the documents a run builds on, and of a first document that another branch holds. Its reader
of the branches, its test of what has landed and its classes of names are used here, on the whole text of the document, blank
lines too. The two say one state in one sentence: change it in both.

reach prints the commands, before and the name below alone, for a branch known to hold <path>, a file or a folder this checkout lacks.

look prints one JSON object:
  state     edit: the copy to edit stands here. behind: origin holds a newer copy of the branch HEAD stands on. elsewhere:
            another branch holds an open copy, and HEAD's own changed nothing in the file.
  also      on edit, the other branches that hold an open copy, which this one does not
  branch    on behind and elsewhere, the branch; others, on elsewhere, each further one
  lines     the sentence to show for each branch of also, or of branch and others
  at        on elsewhere, where the document stands on the branch, if not at <path>
  commands  on behind and elsewhere, what brings the open copy into this checkout, in order
  before    the lines to print ahead of those: what one of them would take away of what stands here without a word, each with the command
            that keeps it (specs-git.py's own_named)
  name      on elsewhere, the folder whose whole name, typed in the request, keeps the next run on that branch; "" where any
            run stays on it, no plugin having made it; null where no folder there has the branch's name, and no run would
  dirty     whether the file has uncommitted changes here
  notes     what to print whatever the state: a branch of which it could not be told, one that removed the document, one whose
            version this clone's default branch holds and origin's does not, and a count of those that are not shown

A branch's name and a folder's come out of commits other people pushed. Each is shown, or put in a command, only where its
letters are seen and it lies in the class such names are held to; the rest are counted.

Exit 0: it looked. Exit 2: it could not, with one line on stderr; that says nothing of what is open. Nothing is written but
in a temporary folder. git is read through git-read.py, the copy beside this file. Python standard library only, 3.9 on.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import json
import os
import re
import shlex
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


def _load(name):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # a dataclass in it asks for its module
    spec.loader.exec_module(mod)
    return mod


wv = _load("waiting-versions")  # its reader of the branches, its test of what has landed, and its classes of names
NotRun, Unread = wv.NotRun, wv.Unread
LOCAL, ORIGIN = wv.LOCAL, wv.ORIGIN
UNBORN = "SPECS_PATH is no git repository, its default branch or this checkout holds no commit yet, or git could not read one of them"


class Copies(wv.Versions):
    """The copies of one document in one repository, each read from <specs>, which can lie below its top level."""
    lines = staticmethod(lambda data: data.split(b"\n"))  # a blank line is a change too

    def __init__(self, specs, ref, path):
        try:
            super().__init__(wv.Repo(specs, ref))
        except (NotRun, wv.NoBranch) as e:
            raise NotRun("git is not run at SPECS_PATH" if str(e).startswith("git is not run") else str(e) if "branch" in str(e) else UNBORN) from e
        self.asked = wv._forms(specs, path)  # in each spelling that is this very file
        # names: each path the document has had, or has on a branch; the first one a commit holds is its place there. key: its own;
        # a file at another of those paths under another key is another document
        self.doc = wv.Doc(path, "whole")
        self.tips = {}  # {commit: its wv.Tip} of each branch that is read

    @property
    def path(self):
        return self.doc.path

    def spell(self, *revs):
        """Takes the document's path as the first of <revs> that holds it spells it; as it was given, where none does, or it has one
        spelling."""
        if len(self.asked) > 1:
            self.repo.look_up([(rev, form) for rev in revs for form in self.asked])
            path = next((form for rev in revs for form in self.asked if self.repo.at[rev, form]), self.path)
            self.doc = wv.Doc(path, "whole")

    def held(self, rev):
        """The document's blob on <rev>, or None."""
        return self._at(rev, self.doc)[1]

    def place(self, rev):
        return self._at(rev, self.doc)[0]

    def has(self, reader, oid):
        """Whether <reader> has held the version of <oid>, or <oid> changed nothing in it since the two parted."""
        t = wv.Tip("", oid)
        t.place[self.doc] = self._at(oid, self.doc)
        return t.place[self.doc][1] is None or self._has(reader, t, self.doc)

    def follow(self, *revs):
        """Takes in each path git's renames gave the document on <revs>. --follow goes on over a copy too, to the file a new
        one was written after, which is another document and can stand yet: nothing is taken from there on."""
        for rev in revs:
            words = iter(self.repo.said("log", "--follow", "--name-status", "--format=", "--relative", "-z", rev, "--", "./" + self.path).split("\0"))
            for what in words:
                what = what.lstrip("\n")
                if what.startswith("C") or not what:
                    break
                self._also([next(words, "")])
                if what.startswith("R"):
                    next(words, "")

    def _also(self, paths):
        self.doc.names = tuple(dict.fromkeys([*self.doc.names, *(p for p in paths if p)]))

    def read(self, there):
        """Reads what the branches of <there>, {name: {ref: commit}}, changed in a file of one of the document's names."""
        self.files = {os.path.basename(p) for p in self.doc.names}
        self.repo.history.cache_clear()
        self.repo.rows.clear()
        self.tips = self.tips or {oid: wv.Tip(name, oid) for name, held in there.items() for oid in held.values()}
        self.repo.read_branches(sorted(self.files), {"": list(self.tips.values())})
        self.repo.look_up([(oid, n) for oid, t in self.tips.items() if t.touched for n in self.doc.names])

    def touched(self, oid):
        """The files of one of the document's names that the branch at <oid> changed since it left the default branch."""
        if oid in self.repo.lost:
            raise Unread()
        return self.tips[oid].touched

    def changed(self, oid):
        """Whether the document is one of them."""
        return not self.touched(oid).isdisjoint(self.doc.names)

    def read_ahead(self):
        """Reads in a few calls, for every branch at once, what has() would else read branch by branch. What git cannot read here is
        said where the branch itself is looked at."""
        repo, names = self.repo, self.doc.names
        with contextlib.suppress(Unread):
            near = {oid: repo.fork(repo.tip, oid) for oid in self.tips if oid not in repo.lost and self.changed(oid)}
            repo.look_up([(rev, n) for rev in dict.fromkeys([repo.tip, *near, *(f for f in near.values() if f)]) for n in names])
            blobs = {b for b in (repo.at.get((rev, n)) for rev in [*near, *near.values()] for n in names) if b}
            rows = [row[3] for row in repo.history(repo.tip) if not row[3].keys().isdisjoint(names)] if near else []
            repo.load(sorted(blobs | {row[n] for row in rows[:wv.VERSIONS] for n in names if row.get(n)}))

    def moved(self, oid):
        """Whether the branch at <oid>, which holds the document at none of its paths, holds it at another, which is taken in: a
        path, "" where it does not and once did, None where it never held it."""
        repo, since = self.repo, self.repo.fork(self.repo.tip, oid)
        was = since and self.place(since)
        if was:
            rows = repo.said("diff", "--name-status", "-z", "-M", "--diff-filter=R", "--relative", since, oid).split("\0")
            for old, new in zip(rows[1::3], rows[2::3]):
                if old == was and self._at(oid, self.doc, (new,))[1]:
                    self._also([new])
                    return new
        for path in sorted(p for p in self.tips[oid].touched if self.doc.key and p.startswith("specifications/") and not wv._aside(p)):
            blob = os.path.basename(path) == os.path.basename(self.path) and repo.blob(oid, path)
            if blob and self._key(blob) == self.doc.key:
                self._also([path])
                return path
        return "" if was else None

    def folder(self, oid, name):
        """The name to type for a run to stay on branch <name>: that of a folder on it, the branch named after it, in ASCII
        where the folder's name is not (specs_git_handoff.py's _bc_ascii, which puts `folder` behind a key left bare)."""
        prefix, _, rest = name.partition("/")
        if prefix not in wv.PREFIXES or not rest:
            return ""
        top = self.path.partition("/")[0]
        own_path = {part for form in self.asked for part in form.split("/")}
        folders = sorted({os.path.basename(p) for p in self.repo.said("ls-tree", "-r", "-d", "-z", "--name-only", oid, "--", "./" + top + "/").split("\0") if p})
        for wanted in (rest, re.sub(r"-[0-9]+\Z", "", rest)):  # phase-handoff section 2.2 adds -<n> where a name is taken
            key = wanted[:-len("-folder")] if wanted.endswith("-folder") else None
            for folder in sorted(folders, key=lambda f: f not in own_path):
                own = re.sub(r"\A(?:BRD|PRD|EPIC)-", "", folder)
                if own == wanted or not own.isascii() and wv._fit(folder) and _load("specs_git_handoff")._bc_ascii(own, key) == wanted:
                    return folder
        return None


def _bring(specs, name):
    """Merges origin's copy of <name> in. A fast-forward where it can be one: this run's own end can have committed here."""
    return "git -C %s merge --no-edit %s%s" % (shlex.quote(specs), ORIGIN, name)


def _reach(copies, specs, name, local, remote):
    """The commands that check branch <name> out as origin has it, and the folder name that keeps the next run on it.
    <local> and <remote> are its commits here and on origin's ref, None where there is no such ref."""
    git = "git -C %s switch " % shlex.quote(specs)
    if local is None:
        commands = [git + "--no-track --no-overwrite-ignore -c %s %s%s" % (name, ORIGIN, name)]
    else:
        commands = [git + "--no-overwrite-ignore " + name]
        if remote and copies.repo.words("merge-base", remote, local, codes=(0, 1))[:1] != [remote]:
            commands.append(_bring(specs, name))
    return {"commands": commands, "name": copies.folder(remote or local, name)}


def reach(specs, path, name):
    why = ""
    for side in (LOCAL, ORIGIN):
        try:
            copies = Copies(specs, side + name, path)
        except NotRun as e:
            why = str(e) if "not run" in str(e) else "this clone holds no such branch" if "no such ref" in str(e.__cause__) else ""
            continue
        return _reach(copies, specs, name, *(copies.repo.oids.get(side + name) for side in (LOCAL, ORIGIN)))
    raise NotRun(why)


def look(specs, default_ref, path, gone=()):
    copies = Copies(specs, default_ref, path)
    repo, default = copies.repo, copies.repo.into
    tip, here, head, refs, ours = repo.tip, repo.here, repo.head, repo.oids, repo.ours
    if not here:
        raise NotRun(UNBORN)
    try:
        copies.spell(here, tip, *refs.values())
        path = copies.path
        dirty = bool(repo.gr.changes(repo.read, ":(literal)" + path)[0])
        copies.follow(*dict.fromkeys((here, tip)))
    except Unread:
        raise NotRun(UNBORN)
    except repo.gr.NotRun:
        raise NotRun("git could not read the state of the file")
    there = {}  # each other branch: its refs, less one that was pushed, is on origin no longer and was pruned here
    for oid, full, upstream, symbolic in repo.refs:
        name = full[len(LOCAL):] if full.startswith(LOCAL) else full[len(ORIGIN):]
        if not (symbolic or name in (default, head) or full.startswith(LOCAL) and upstream == ORIGIN + name and upstream not in refs):
            there.setdefault(name, {})[full] = oid
    there = {name: held for name, held in there.items() if not set(held) <= set(gone)}
    mine = {head: {ORIGIN + head: refs[ORIGIN + head]}} if head and ORIGIN + head in refs else {}  # read too, or it would pass for merged
    copies.read({**there, **mine})
    out = {"state": "edit", "also": [], "branch": None, "others": [], "lines": [], "at": None, "commands": [], "name": None, "dirty": dirty, "notes": []}
    what, uncounted, unfit = os.path.basename(path), set(), []

    def note(line):
        if line not in out["notes"]:
            out["notes"].append(line)

    def unread(name):
        if wv._branch(name):
            note("Whether branch %s holds a newer %s that no merge has carried into %s could not be read here." % (name, what, default))
        else:
            uncounted.add(name)

    if head and ORIGIN + head in refs and ORIGIN + head not in gone:
        try:
            if not copies.has(here, refs[ORIGIN + head]):
                if wv._branch(head):
                    keep = ["git -C %s commit -m 'Keep what stood uncommitted' -- %s" % (shlex.quote(specs), shlex.quote(":(literal)" + path))] if dirty else []
                    return {**out, "state": "behind", "branch": head, "commands": keep + [_bring(specs, head)]}
                uncounted.add(head)
        except Unread:
            unread(head)
    try:
        text = next((b for b in (copies.held(here), copies.held(tip)) if b), None)
        copies.doc.key = text and copies._key(text)
    except Unread:
        pass
    # first where the document stands on each branch, since a path one of them gives it is read on all
    for name, held in there.items():
        try:
            for oid in held.values():
                if copies.touched(oid) and copies.held(oid) is None:
                    at = copies.moved(oid)
                    if at == "" and not wv._branch(name):
                        uncounted.add(name)
                    elif at == "":
                        note("Branch %s removed %s, or holds it where it cannot be found from here, and no merge has carried that into %s." % (name, what, default))
        except Unread:
            unread(name)
    if not {os.path.basename(p) for p in copies.doc.names} <= copies.files:
        copies.read(there)  # a branch gave the file itself another name
    copies.read_ahead()
    found, unpushed = {}, {}
    for name, held in there.items():
        for full, oid in held.items():
            try:
                if not copies.changed(oid) or copies.has(tip, oid):
                    continue
                if ours and copies.has(ours, oid):
                    if head == default or not copies.has(here, oid):
                        unpushed.setdefault(name, {})[full] = oid
                elif not copies.has(here, oid):
                    found.setdefault(name, {})[full] = oid
            except Unread:
                unread(name)
    for group in (found, unpushed):
        for name in list(group):
            places = {copies.place(oid) for oid in group[name].values()}
            if not wv._branch(name):
                uncounted.add(name)
                del group[name]
            elif not all(at == path or wv._fit(at) for at in places):
                unfit.append(name)
                del group[name]
    if uncounted:
        n = len(uncounted)
        note("%d branch%s whose name%s too long, or outside the class a command may hold, may carry a newer version of a document this run reads: look at %s by hand." % (
            (n, "", " is", "it") if n == 1 else (n, "es", "s are", "them")))
    if unfit:
        note("Branch %s%s a newer %s under a folder's or a file's name outside the class such names are held to." % (
            unfit[0], " holds" if len(unfit) == 1 else " and %d more hold" % (len(unfit) - 1), what))

    def when(oids):
        try:
            days = [repo.words("log", "-1", "--format=%cs", oid, "--", "./" + copies.place(oid)) for oid in oids]
            return max(d[0] for d in days if d and re.fullmatch(r"\d{4}-\d\d-\d\d", d[0]))
        except (Unread, ValueError):
            return "a date git could not read"

    def line(name, group):
        oids = list(group[name].values())
        if group is unpushed:
            return "Branch %s holds a newer %s, last changed there on %s, that is merged into %s in this clone and is not on origin's %s yet." % (
                name, what, when(oids), default, default)
        if name == default:
            return "Branch %s holds a newer %s, last changed there on %s, in this clone only: it is not on origin's %s yet." % (name, what, when(oids), default)
        only = ", in this clone only," if repo.origin and ORIGIN + name not in refs else ""
        said = "Branch %s%s holds a newer %s, last changed there on %s, that no merge has carried into %s" % (name, only, what, when(oids), default)
        at = next((p for p in map(copies.place, oids) if p != path), None)
        if at:
            since = repo.fork(tip, oids[0])
            said += ", in %s: %s" % (os.path.dirname(at), "the branch was cut before the folder was renamed" if since and copies.place(since) == at else "the branch moved it")
        return said + "."

    try:
        if head == default:
            for name in unpushed:
                note(line(name, unpushed))
        elif ours and not copies.has(tip, ours) and not copies.has(here, ours):
            found[default] = {LOCAL + default: ours}
    except Unread:
        unread(default)
    # a branch cut from one that is open carries its version along: the pull request to correct is the first one's
    carried = {b for b, theirs in found.items() for a, held in found.items() if a != b and any(
        x != y and copies.held(x) == copies.held(y) and x in repo.before(y) for x in held.values() for y in theirs.values())}
    ahead = {name: len(frozenset().union(*map(repo.beyond, held.values()))) for name, held in found.items()}
    names = sorted(set(found) - carried, key=lambda name: (ahead[name], name))
    if not names:
        return out
    lines = [said for name in names for said in ([line(n, unpushed) for n in unpushed] if name == default and unpushed else [line(name, found)])]
    try:
        own = not copies.has(tip, here)
    except Unread:
        own = True
    if own:
        return {**out, "also": names, "lines": lines}
    name = names[0]
    at = copies.place(list(found[name].values())[-1])
    return {**out, "state": "elsewhere", "branch": name, "others": names[1:], "lines": lines, "at": None if at == path else at,
            **_reach(copies, specs, name, refs.get(LOCAL + name), refs.get(ORIGIN + name))}


def _path(value):
    if not value or value.startswith("/") or {"", ".", ".."} & set(value.split("/")):
        raise argparse.ArgumentTypeError("not a path relative to SPECS_PATH")
    return value


def _name(value):
    if not wv._branch(value):
        raise argparse.ArgumentTypeError("not a branch name a command may hold")
    return value


def main(argv):
    ap = argparse.ArgumentParser(prog="open-copies.py", allow_abbrev=False)
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    for cmd in ("look", "reach"):
        p = sub.add_parser(cmd, allow_abbrev=False)
        p.add_argument("--specs", required=True)
        p.add_argument("--path", required=True, type=_path)
        if cmd == "look":
            p.add_argument("--default-ref", required=True)
            p.add_argument("--gone", action="append", default=[])
        else:
            p.add_argument("--branch", required=True, type=_name)
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.cmd:
        ap.error("a call is look or reach")
    try:
        if len(a.path) > wv.PATH or not a.path.isprintable() or wv.HIDDEN.search(a.path):
            raise NotRun("the document's path is too long, or holds a character nobody sees")
        said = look(a.specs, a.default_ref, a.path, a.gone) if a.cmd == "look" else reach(a.specs, a.path, a.branch)
        said["before"] = _load("specs-git").own_named(a.specs, said["commands"]) if said["commands"] else []
        print(json.dumps(said, indent=2, ensure_ascii=False))
    except (NotRun, Unread) as e:
        print("open-copies: not run (%s)" % (str(e) or "git could not read a branch"), file=sys.stderr)
        return 2
    return 0


# ==== selftest ====

ROOT = "specifications/BRD-BOOK-2-shop"
DOC = ROOT + "/PRD-BOOK-2-1-orders/prd.md"


class _Lab:
    """A clone of the self-test's own, its origin a bare repository beside it."""

    def __init__(self, tmp, name):
        self.top, self.origin = os.path.join(tmp, name), os.path.join(tmp, name + ".git")
        self.env = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "HOME": tmp, "GIT_CONFIG_GLOBAL": os.devnull,
                    "GIT_CONFIG_SYSTEM": os.devnull, "GIT_TERMINAL_PROMPT": "0",
                    **{"GIT_%s_%s" % (who, what): "t@example.invalid" for who in ("AUTHOR", "COMMITTER") for what in ("NAME", "EMAIL")}}
        for made, how in ((self.origin, ["--bare"]), (self.top, [])):
            subprocess.run(["git", "init", "-q", *how, made], env=self.env, check=True)
            subprocess.run(["git", "-C", made, "symbolic-ref", "HEAD", "refs/heads/main"], env=self.env, check=True)
            subprocess.run(["git", "-C", made, "config", "maintenance.auto", "false"], env=self.env, check=True)
        self("remote", "add", "origin", self.origin)
        self.write(self.lines())
        self.push("main")

    @staticmethod
    def lines(**changed):
        return "".join(changed.get("l%d" % n, "line %d" % n) + "\n" for n in range(1, 31))

    def __call__(self, *args, ok=True):
        r = subprocess.run(["git", "-C", self.top, *args], env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if ok and r.returncode:
            raise RuntimeError("%r: %s" % (args, r.stderr.decode("utf-8", "replace")))
        return r

    def write(self, text, path=DOC, commit=True):
        at = os.path.join(self.top, path)
        os.makedirs(os.path.dirname(at), exist_ok=True)
        with open(at, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        if commit:
            self("add", "-A")
            self("commit", "-q", "-m", "work")

    def push(self, name):
        self("push", "-q", "origin", name)

    def branch(self, name, text, off="main", push=True):
        self("switch", "-q", "-c", name, off)
        self.write(text)
        if push:
            self.push(name)
        self("switch", "-q", "main")

    def squash(self, name, then=None):
        self("switch", "-q", "main")
        self("merge", "-q", "--squash", name)
        self("commit", "-q", "-m", "squash")
        if then:
            self.write(then)
        self.push("main")

    def move(self, new, text=None):
        """Renames the document's folder on the branch that is checked out, and writes <text> there."""
        self("mv", os.path.dirname(DOC), new)
        if text:
            self.write(text, new + "/prd.md", commit=False)
        self("add", "-A")
        self("commit", "-q", "-m", "moved")

    def held(self, name):
        """A folder's name as git here holds it once it is committed: composed on a Mac."""
        on = self("config", "--default", "false", "core.precomposeunicode").stdout.strip() == b"true"
        return unicodedata.normalize("NFC", name) if on else name

    def look(self, path=DOC, **kw):
        return look(self.top, "origin/main", path, **kw)

    def follow(self, out, path=DOC):
        """Runs the commands an answer gives, as a person would, and looks again."""
        for command in out["commands"]:
            r = subprocess.run(["bash", "-c", command], env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if r.returncode:
                return {"state": "failed", "said": command + ": " + r.stderr.decode("utf-8", "replace")}
        return self.look(path)


def selftest():
    failed, ran = [], [0]

    def check(what, ok, seen=""):
        ran[0] += 1
        if not ok:
            failed.append(what)
            print("FAIL %s: %s" % (what, json.dumps(seen, ensure_ascii=False, default=str)))

    def is_(out, state, **fields):
        return out["state"] == state and all(out[k] == v for k, v in fields.items())

    lines, count = _Lab.lines, [0]
    with tempfile.TemporaryDirectory(prefix="open-copies-") as tmp:
        tmp = os.path.realpath(tmp)

        def lab():
            count[0] += 1
            return _Lab(tmp, "s%d" % count[0])

        r = lab()
        check("nothing open: the copy here is the one", is_(r.look(), "edit", also=[], notes=[], dirty=False), r.look())
        r.write("x\n", ROOT + "/PRD-BOOK-2-1-orders/other.md")
        r("push", "-q", "origin", "main:refs/heads/spec/BOOK-2-1-orders")
        check("a branch that changed another file", is_(r.look(), "edit", also=[]), r.look())

        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        out = r.look()
        check("open on one branch", is_(out, "elsewhere", branch="prd/BOOK-2-1-orders", others=[], name="PRD-BOOK-2-1-orders")
              and len(out["commands"]) == 1, out)
        check("and its command leads to it", is_(r.follow(out), "edit", also=[]), r.follow(out))
        r("switch", "-q", "main")
        r("branch", "-q", "-D", "prd/BOOK-2-1-orders")
        out = r.look()
        check("open on origin's branch alone", is_(out, "elsewhere", branch="prd/BOOK-2-1-orders") and "--no-track" in out["commands"][0], out)
        check("and its command makes the branch here", is_(r.follow(out), "edit", also=[]), out)

        # origin's copy of a branch has moved on: a reviewer's commit
        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        r("switch", "-q", "prd/BOOK-2-1-orders")
        r.write(lines(l5="theirs", l20="a reviewer's"))
        r.push("prd/BOOK-2-1-orders")
        r("reset", "-q", "--hard", "HEAD~1")
        out = r.look()
        check("HEAD's own branch behind origin's", is_(out, "behind", branch="prd/BOOK-2-1-orders") and len(out["commands"]) == 1, out)
        r("switch", "-q", "main")
        out = r.look()
        check("the same from the default branch: a switch, and the merge", is_(out, "elsewhere", branch="prd/BOOK-2-1-orders") and len(out["commands"]) == 2, out)
        check("and they lead to the reviewer's copy", is_(r.follow(out), "edit", also=[]), out)
        # what is staged where the branch has a file for its folder goes with the switch: the line stands ahead, and its command keeps it
        own = lab()
        own("switch", "-q", "-c", "prd/BOOK-2-1-orders")
        own.write(lines(l5="theirs"))
        own.write("a file\n", "n")
        own.push("prd/BOOK-2-1-orders")
        own("switch", "-q", "main")
        for name, holds in (("n/s.md", True), ("m/s.md", False)):
            own.write("mine\n", name, commit=False)
            own("add", name)
            for how in ("look", "reach"):
                done = subprocess.run([sys.executable, os.path.abspath(__file__), how, "--specs", own.top, "--path=" + DOC]
                                      + (["--default-ref", "refs/remotes/origin/main"] if how == "look" else ["--branch=prd/BOOK-2-1-orders"]), env=own.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                out = json.loads(done.stdout) if done.returncode == 0 else {"before": done.stderr.decode()}
                check("%s says first what the switch would take of %s" % (how, name), len(out["before"]) == holds and all("stash push" in x for x in out["before"]), out)
            own("rm", "-q", "-f", name)
        r("reset", "-q", "--hard", "HEAD~1")
        r.write("a cost entry\n", ROOT + "/dev-workflows/cost/1.md")
        out = r.look()
        check("behind with a commit of its own, as this run's end can make one", is_(out, "behind") and is_(r.follow(out), "edit", also=[]), out)
        r("reset", "-q", "--hard", "HEAD~1^" if r("rev-parse", "-q", "--verify", "HEAD^2", ok=False).returncode == 0 else "HEAD~2")
        r.write(lines(l5="theirs", l28="mine"), commit=False)
        out = r.look()
        check("behind with the file changed here", is_(out, "behind", dirty=True) and len(out["commands"]) == 2, out)
        check("and the change is kept, merged", is_(r.follow(out), "edit", dirty=False) and "mine" in r("show", "HEAD:" + DOC).stdout.decode()
              and "a reviewer's" in r("show", "HEAD:" + DOC).stdout.decode(), out)

        r = lab()
        r.write(lines(l9="newer"))
        r.push("main")
        r("reset", "-q", "--hard", "HEAD~1")
        out = r.look()
        check("the default branch behind origin's", is_(out, "behind", branch="main") and is_(r.follow(out), "edit"), out)

        # two open branches that both changed it
        r = lab()
        r.branch("brd/BOOK-2-shop", lines(l5="one"))
        r.branch("prd/BOOK-2-1-orders", lines(l25="two"))
        out = r.look()
        check("two open branches: one is named, and the other beside it", is_(out, "elsewhere", branch="brd/BOOK-2-shop", others=["prd/BOOK-2-1-orders"]), out)
        check("a branch of the folder above is kept by that folder's name", out["name"] == "BRD-BOOK-2-shop", out)
        for own, other in (("brd/BOOK-2-shop", "prd/BOOK-2-1-orders"), ("prd/BOOK-2-1-orders", "brd/BOOK-2-shop")):
            r("switch", "-q", own)
            check("on %s it is edited, and the other named" % own, is_(r.look(), "edit", also=[other]), r.look())

        # a branch named in ASCII after a folder that is not
        for name, rest in (("ausl\u00f6sung", "auslosung"), ("auslo\u0308sung", "auslosung-2"), ("gr\u00f6\u00dfe", "grosse"),
                           ("\u8ba2\u5355", "folder"), ("\u0939\u093f\u0928\u094d\u0926\u0940", "folder-3"), ("\u8ba2\u5355", "orders"), ("a\u200bb", "a-b")):
            r = lab()
            r.move(ROOT + "/PRD-BOOK-2-1-" + name)
            r.push("main")
            there, branch = "%s/PRD-BOOK-2-1-%s/prd.md" % (ROOT, name), "prd/BOOK-2-1-" + rest
            r("switch", "-q", "-c", branch)
            r.write(lines(l5="theirs"), there)
            r("switch", "-q", "main")
            out = r.look(there)
            check("the folder %a of branch %s" % (name, branch), is_(out, "elsewhere", branch=branch, name=None if rest in ("orders", "a-b") else r.held("PRD-BOOK-2-1-" + name)), out)

        # a path spelled composed where git holds it decomposed, and the reverse: git on a Mac composes what it commits
        for held, asked in (("NFC", "NFD"), ("NFD", "NFC")):
            r = lab()
            name = "PRD-BOOK-2-1-ausl\u00f6sung"
            folder, typed = (unicodedata.normalize(form, ROOT + "/" + name) for form in (held, asked))
            branch, doc = "prd/BOOK-2-1-auslosung", typed + "/prd.md"
            r("config", "core.precomposeunicode", "false")  # else a Mac's git holds no decomposed name
            r.move(folder)
            r.push("main")
            out = r.look(doc)
            check("asked for as %s, nothing open" % asked, is_(out, "edit", also=[], notes=[], dirty=False), out)
            r("switch", "-q", "-c", branch)
            r.write(lines(l5="theirs"), folder + "/prd.md")
            r("switch", "-q", "main")
            out = r.look(doc)
            check("asked for as %s, held as %s" % (asked, held), is_(out, "elsewhere", branch=branch, at=None, name=os.path.basename(folder))
                  and "renamed" not in out["lines"][0], out)
            out = r.follow(out, doc)  # on the branch now
            check("and its command leads to it", is_(out, "edit", also=[], dirty=False), out)
            other = unicodedata.normalize(held, ROOT + "/PRD-BOOK-2-1-ausl\u00f3sung")  # its branch would have the same name, and it sorts first
            r.write("another\n", other + "/prd.md")
            r("switch", "-q", "main")
            out = reach(r.top, doc, branch)
            check("reached as %s: of two such folders its own is named" % asked, out["name"] == os.path.basename(folder), out)

            r = lab()
            there, keyed = folder + "/prd.md", lambda **changed: "---\nkey: BOOK-2-1\n---\n" + lines(**changed)
            r("config", "core.precomposeunicode", "false")
            r("branch", "-q", "by-hand")  # cut before the folder has its name
            r("rm", "-q", "-r", os.path.dirname(DOC))
            r.write(keyed(), there)
            r.push("main")
            r("switch", "-q", "-c", branch)
            r.write(keyed(l5="theirs", l20="a reviewer's"), there)
            r.push(branch)
            r("reset", "-q", "--hard", "HEAD~1")
            r.write(keyed(l5="theirs", l28="mine"), there, commit=False)
            out = r.look(doc)
            check("held as %s: changed here, behind origin's" % held, is_(out, "behind", dirty=True) and is_(r.follow(out, doc), "edit", dirty=False), out)
            r("switch", "-q", "-c", "prd/BOOK-2-1-moved", "main")
            r.write(keyed(l9="moved"), there)
            r("mv", folder, ROOT + "/PRD-BOOK-2-1-moved")
            r("commit", "-q", "-m", "moved")
            r("switch", "-q", "main")
            out = r.look(doc)
            check("held as %s: moved on another branch" % held, "prd/BOOK-2-1-moved" in [out["branch"], *out["others"]] and any("the branch moved it" in x for x in out["lines"]), out)
            r("switch", "-q", "by-hand")
            out = r.look(doc)
            check("held as %s: from a checkout that lacks it" % held, branch in [out["branch"], *out["others"], *out["also"]], out)
            r("switch", "-q", "-c", "prd/BOOK-2-8-new", "main")
            r.write(keyed().replace("2-1", "2-8"), folder.replace("2-1", "2-8") + "/prd.md")
            r("switch", "-q", "main")
            out = r.look(typed.replace("2-1", "2-8") + "/prd.md")
            check("held as %s: a document that a branch alone holds" % held, is_(out, "elsewhere", branch="prd/BOOK-2-8-new", at=None), out)
            lost = r("commit-tree", "-p", "main", "-m", "lost", "main^{tree}").stdout.decode().strip()
            r("update-ref", "refs/heads/a/lost", lost)
            os.remove(os.path.join(r.top, ".git", "objects", lost[:2], lost[2:]))
            out = r.look(typed.replace("2-1", "2-8") + "/prd.md")
            check("held as %s: beside a branch git cannot read, which has a line of its own" % held, is_(out, "elsewhere", branch="prd/BOOK-2-8-new") and "branch a/lost" in str(out["notes"]), out)

        # what stands on this disk under both spellings: one file, as on a Mac and here by a second name of it, or two
        one, two = (unicodedata.normalize(form, os.path.dirname(DOC) + "/gr\u00f6\u00dfe.md") for form in ("NFC", "NFD"))
        r = lab()
        r("config", "core.precomposeunicode", "false")
        r.write(lines(), one)
        r.push("main")
        r("switch", "-q", "-c", "prd/BOOK-2-1-theirs")
        r.write(lines(l5="theirs"), one)
        r("switch", "-q", "main")
        first, second = (os.path.join(r.top, path) for path in (one, two))
        if not os.path.exists(second):
            os.link(first, second)
        check("one file under both spellings is one document", [r.look(path)["state"] for path in (one, two)] == ["elsewhere"] * 2, r.look(two))
        os.remove(second)
        if os.path.exists(first):
            r.write("another\n", two, commit=False)
            check("two files are two", [r.look(path)["state"] for path in (one, two)] == ["elsewhere", "edit"], r.look(two))
            for held, asked in (("NFC", "NFD"), ("NFD", "NFC")):
                folder, link = (ROOT + "/" + unicodedata.normalize(form, "PRD-BOOK-2-1-l\u00f6sung") for form in (held, asked))
                r = lab()
                r("config", "core.precomposeunicode", "false")
                r.write(lines(), folder + "/prd.md")
                r.push("main")
                r("switch", "-q", "-c", "prd/BOOK-2-1-theirs")
                r.write(lines(l5="theirs"), folder + "/prd.md")
                r("switch", "-q", "main")
                os.symlink(os.path.basename(folder), os.path.join(r.top, link))
                got = [r.look(at + "/prd.md")["state"] for at in (folder, link)]
                check("held as %s: a link to a folder, under the other spelling, is not that folder" % held, got == ["elsewhere", "edit"], got)

        # two folders whose branches would have one name: the document's own is named, though the other sorts before it
        r = lab()
        own, other = (ROOT + "/PRD-BOOK-2-1-" + name for name in ("ausl\u00f6sung", "ausl\u00f3sung"))
        r.move(own)
        r.write("another\n", other + "/prd.md")
        r.push("main")
        r("switch", "-q", "-c", "prd/BOOK-2-1-auslosung")
        r.write(lines(l5="theirs"), own + "/prd.md")
        r("switch", "-q", "main")
        out = r.look(own + "/prd.md")
        check("the document's own folder first", is_(out, "elsewhere", branch="prd/BOOK-2-1-auslosung", name=os.path.basename(own)), out)

        # a branch that merged last hides no older one that is open
        r = lab()
        r.branch("brd/BOOK-2-shop", lines(l5="open"))
        r.branch("prd/BOOK-2-1-orders", lines(l25="merged"))
        r.squash("prd/BOOK-2-1-orders")
        check("a squash-merged branch, and an older open one", is_(r.look(), "elsewhere", branch="brd/BOOK-2-shop", others=[]), r.look())

        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        r.squash("prd/BOOK-2-1-orders", then=lines(l5="written over since", l6="and beside it"))
        check("squash-merged and written over since", is_(r.look(), "edit", also=[]), r.look())

        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        r.write(lines(l25="the default branch's own"))
        r.squash("prd/BOOK-2-1-orders", then=lines(l5="written over since", l25="the default branch's own"))
        check("squash-merged into a copy that had moved on, and written over since", is_(r.look(), "edit", also=[]), r.look())

        # a register, whose records are alike but for their ids: a line that changed in one stands in another too
        def register(*status):
            return "# Decisions\n\n" + "".join("- id: [VD#%d]\n  statement: Line %d.\n  status: %s\n  round: 1\n\n" % (n, n, what) for n, what in enumerate(status, 1))
        for how in ("--squash", "--no-ff"):
            r = lab()
            r.write(register("open"))
            r.push("main")
            r.branch("brd/BOOK-2-1-orders", register("decided"))
            r.write(register("open", "open"))
            r("merge", "-q", how, "brd/BOOK-2-1-orders")
            if how == "--squash":
                r("commit", "-q", "-m", "squash")
            r.push("main")
            check("a record decided there and merged by %s, while another was added" % how, is_(r.look(), "edit", also=[], notes=[]), r.look())
            r.branch("brd/BOOK-2-1-more", register("decided", "decided"))
            check("and one that did not merge is open", is_(r.look(), "elsewhere", branch="brd/BOOK-2-1-more", others=[]), r.look())
            r.squash("brd/BOOK-2-1-more", then=register("superseded", "superseded"))
            check("and both once they were written over since, by %s" % how, is_(r.look(), "edit", also=[], notes=[]), r.look())

        # a branch stacked on another carries its version along
        r = lab()
        r.branch("spec/BOOK-2-1-orders", lines(l5="the lower one's"))
        r("switch", "-q", "-c", "design/BOOK-2-1-orders", "spec/BOOK-2-1-orders")
        r.write("a design\n", ROOT + "/PRD-BOOK-2-1-orders/design.md")
        r.push("design/BOOK-2-1-orders")
        check("on the stacked branch it is edited", is_(r.look(), "edit", also=[]), r.look())
        r("switch", "-q", "main")
        check("from the default branch the lower one is named, alone", is_(r.look(), "elsewhere", branch="spec/BOOK-2-1-orders", others=[]), r.look())
        r.squash("spec/BOOK-2-1-orders")
        check("the lower one squash-merged: nothing is open", is_(r.look(), "edit", also=[]), r.look())

        # which name keeps the next run there
        r = lab()
        r.branch("wip", lines(l5="a person's"), push=False)
        check("a branch no plugin made", is_(r.look(), "elsewhere", branch="wip", name=""), r.look())
        r("branch", "-q", "-m", "wip", "prd/BOOK-2-1-renamed")
        check("a branch no folder has the name of", is_(r.look(), "elsewhere", name=None), r.look())
        r("branch", "-q", "-m", "prd/BOOK-2-1-renamed", "prd/BOOK-2-1-orders-2")
        check("a name with the suffix a taken one gets", is_(r.look(), "elsewhere", name="PRD-BOOK-2-1-orders"), r.look())
        r("branch", "-q", "-m", "prd/BOOK-2-1-orders-2", "prd/x$(id)")
        out = r.look()
        check("a name no command may hold is counted, never shown", is_(out, "edit") and len(out["notes"]) == 1 and "id" not in "".join(out["notes"]).split(), out)

        # names other people chose
        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        for mark in ("\u2028", "\u2029", "\u0085"):  # git takes each in a name, and splitlines() ends a line at it
            r("branch", "-q", "x%sy" % mark, "main")
            check("U+%04X in a branch's name" % ord(mark), is_(r.look(), "elsewhere", branch="prd/BOOK-2-1-orders", notes=[]), r.look())
            r("branch", "-q", "-D", "x%sy" % mark)
        r.branch("spec/" + "/".join(["w" * 70] * 3), lines(l9="long"))
        r.branch("spec/b\u202ex", lines(l9="bidi"))
        out = r.look()
        check("a name too long, and one with a sign nobody sees, are counted once each", out["notes"] == [
            "2 branches whose names are too long, or outside the class a command may hold, may carry a newer version of a document this run reads: look at them by hand."]
            and "w" * 9 not in json.dumps(out) and "\u202e" not in json.dumps(out, ensure_ascii=False), out)
        r("switch", "-q", "-c", "spec/BOOK\u00a0x", "main")
        r("branch", "-q", "spec/BOOK", "main")
        r("push", "-q", "origin", "prd/BOOK-2-1-orders:refs/heads/spec/BOOK")
        r("fetch", "-q")
        check("HEAD's name is read whole", r.look()["state"] == "elsewhere" and "spec/BOOK" in [r.look()["branch"], *r.look()["others"]], r.look())

        # the document under another folder's name
        keyed = "---\nkey: BOOK-2-1\n---\n"
        new = ROOT + "/PRD-BOOK-2-1-purchases"
        r = lab()
        r("switch", "-q", "-c", "prd/BOOK-2-1-purchases")
        r.move(new, lines(l5="theirs"))
        r.push("prd/BOOK-2-1-purchases")
        r("switch", "-q", "main")
        out = r.look()
        check("a branch that renamed the folder and changed the document", is_(out, "elsewhere", branch="prd/BOOK-2-1-purchases", at=new + "/prd.md", name="PRD-BOOK-2-1-purchases")
              and out["lines"][0].endswith("into main, in %s: the branch moved it." % new), out)
        r.follow(out)
        check("and there it is edited", is_(r.look(new + "/prd.md"), "edit", also=[]), r.look(new + "/prd.md"))
        r.squash("prd/BOOK-2-1-purchases")
        check("and once it is squash-merged, nothing is open", is_(r.look(new + "/prd.md"), "edit", also=[], notes=[]), r.look(new + "/prd.md"))

        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        r.move(new)
        r.push("main")
        out = r.look(new + "/prd.md")
        check("a branch cut before the default branch renamed the folder", is_(out, "elsewhere", branch="prd/BOOK-2-1-orders", at=DOC, name="PRD-BOOK-2-1-orders")
              and out["lines"][0].endswith(": the branch was cut before the folder was renamed."), out)

        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        r.squash("prd/BOOK-2-1-orders")
        r.move(new)
        r.push("main")
        check("one squash-merged before the rename", is_(r.look(new + "/prd.md"), "edit", also=[], notes=[]), r.look(new + "/prd.md"))

        r = lab()
        r.write(keyed + lines())
        r.push("main")
        r.branch("prd/BOOK-2-1-orders", keyed + lines(l5="theirs"))
        r.move(new, keyed + "".join("another line %d\n" % n for n in range(40)))
        r.push("main")
        out = r.look(new + "/prd.md")
        check("a rename git cannot see, by the document's own key", is_(out, "elsewhere", branch="prd/BOOK-2-1-orders", at=DOC), out)
        r("switch", "-q", "-c", "prd/BOOK-2-9-other", "main~2")
        r.write("---\nkey: BOOK-2-9\n---\nx\n", ROOT + "/PRD-BOOK-2-9-other/prd.md")
        r("switch", "-q", "main")
        check("and a document with another key is another document", "prd/BOOK-2-9-other" not in json.dumps(r.look(new + "/prd.md")), r.look(new + "/prd.md"))

        # a document written after another one is another document, though git calls it that one copied, or renamed
        other = ROOT + "/PRD-BOOK-2-2-returns"
        for keys in (("---\nkey: BOOK-2-1\n---\n", "---\nkey: BOOK-2-2\n---\n"), ("", "")):
            kind = "with a key" if keys[0] else "with no key"
            r = lab()
            if keys[0]:
                r.write(keys[0] + lines())
                r.push("main")
            r.branch("prd/BOOK-2-1-orders", keys[0] + lines(l5="theirs"))
            r.write(keys[1] + lines(l2="the second one's"), other + "/prd.md")
            r.push("main")
            out = r.look(other + "/prd.md")
            check("a second document from the same template, %s: the first one's branch is not its own" % kind, is_(out, "edit", also=[], notes=[]), out)
            check("and the first one's is still found, " + kind, is_(r.look(), "elsewhere", branch="prd/BOOK-2-1-orders", at=None), r.look())
            r("mv", other, other + "-new")
            r("commit", "-q", "-m", "renamed")
            r.push("main")
            out = r.look(other + "-new/prd.md")
            check("nor where its folder was renamed since, " + kind, is_(out, "edit", also=[], notes=[]), out)
        r = lab()
        r.write(keyed + lines())
        r.push("main")
        r("switch", "-q", "-c", "epics/BOOK-2-shop")
        r("rm", "-q", DOC)
        r.write("---\nkey: BOOK-2-2\n---\n" + lines(l2="the second one's"), other + "/prd.md")
        r.push("epics/BOOK-2-shop")
        r("switch", "-q", "main")
        out = r.look()
        check("a branch that dropped the document and added a like one removed it", is_(out, "edit", also=[]) and len(out["notes"]) == 1
              and out["notes"][0].startswith("Branch epics/BOOK-2-shop removed prd.md,"), out)

        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        r.move(new)
        for n in range(3):
            r.write(lines(l28="after the rename, %d" % n), new + "/prd.md")
        r.push("main")
        out = r.look(new + "/prd.md")
        check("a folder renamed, and the document changed again since", is_(out, "elsewhere", branch="prd/BOOK-2-1-orders", at=DOC), out)

        r = lab()
        r("switch", "-q", "-c", "prd/gone")
        r("rm", "-q", DOC)
        r("commit", "-q", "-m", "removed")
        r.push("prd/gone")
        r("switch", "-q", "main")
        out = r.look()
        check("a branch that removed the document is named", is_(out, "edit") and out["notes"] == [
            "Branch prd/gone removed prd.md, or holds it where it cannot be found from here, and no merge has carried that into main."], out)
        r("switch", "-q", "-c", "prd/odd", "main")
        r.move(ROOT + "/PRD-BOOK-2-1-$(id)", lines(l5="theirs"))
        r("switch", "-q", "main")
        out = r.look()
        check("a folder's name outside its class is not shown", is_(out, "edit") and "$(" not in json.dumps(out)
              and "Branch prd/odd holds a newer prd.md under a folder's or a file's name outside the class such names are held to." in out["notes"], out)

        # what this clone's default branch holds and origin's does not
        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        r("switch", "-q", "-c", "spec/BOOK-2-1-orders", "main")
        r("switch", "-q", "main")
        r("merge", "-q", "--squash", "prd/BOOK-2-1-orders")
        r("commit", "-q", "-m", "squash")
        out = r.look()
        check("merged here and not pushed, on the default branch", is_(out, "edit", also=[]) and len(out["notes"]) == 1
              and out["notes"][0].endswith(" that is merged into main in this clone and is not on origin's main yet."), out)
        r("switch", "-q", "spec/BOOK-2-1-orders")
        out = r.look()
        check("and from another branch, whose copy is older", is_(out, "elsewhere", branch="main", name="", others=[]) and len(out["lines"]) == 1
              and out["lines"][0].startswith("Branch prd/BOOK-2-1-orders holds a newer prd.md,") and is_(r.follow(out), "edit"), out)

        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        both = [LOCAL + "prd/BOOK-2-1-orders", ORIGIN + "prd/BOOK-2-1-orders"]
        check("a branch origin has no longer is left out", is_(r.look(gone=both), "edit") and is_(r.look(gone=both[1:]), "elsewhere"), r.look(gone=both))
        out = r.look()
        check("its sentence", re.fullmatch(r"Branch prd/BOOK-2-1-orders holds a newer prd\.md, last changed there on \d{4}-\d\d-\d\d, that no merge has carried into main\.", out["lines"][0]), out)

        # a pathspec is a pattern
        r = lab()
        for name in ("a[1].md", "a1.md"):
            r.write("x\n", ROOT + "/" + name)
        r.push("main")
        r("switch", "-q", "-c", "prd/BOOK-2-1-orders")
        r.write("theirs\n", ROOT + "/a[1].md")
        r.push("prd/BOOK-2-1-orders")
        r("reset", "-q", "--hard", "main")
        for name in ("a[1].md", "a1.md"):
            r.write("x\nmine\n", ROOT + "/" + name, commit=False)
        out = r.look(ROOT + "/a[1].md")
        subprocess.run(["bash", "-c", out["commands"][0]], env=r.env, check=True, stdout=subprocess.PIPE)
        check("the commit takes the one file", r("show", "--name-only", "--format=", "HEAD").stdout.decode().split() == [ROOT + "/a[1].md"], out)

        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        r("push", "-q", "-u", "origin", "prd/BOOK-2-1-orders")
        r("push", "-q", "origin", "--delete", "prd/BOOK-2-1-orders")
        check("pushed, and on origin no longer", is_(r.look(), "edit", also=[]), r.look())
        r("switch", "-q", "--detach", "main")
        check("no branch checked out", is_(r.look(), "edit"), r.look())

        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        r.branch("prd/x$(id)", lines(l7="odd"))
        r.write("x\n", "other.md")
        r.push("main")
        shallow = os.path.join(tmp, "shallow")
        subprocess.run(["git", "clone", "-q", "--no-single-branch", "--depth=1", "-b", "main", "file://" + r.origin, shallow], env=r.env, check=True, stderr=subprocess.PIPE)
        out = look(shallow, "origin/main", DOC)
        check("a shallow clone says what it cannot tell", is_(out, "edit") and out["notes"] == ["Whether branch prd/BOOK-2-1-orders holds a newer prd.md that no merge has carried into main could not be read here.",
            "1 branch whose name is too long, or outside the class a command may hold, may carry a newer version of a document this run reads: look at it by hand."], out)

        # what stood on the side line of a merge alone, or in another document, was never held by the default branch
        r = lab()
        r("branch", "-q", "early")
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        r("switch", "-q", "prd/BOOK-2-1-orders")
        r.write(lines())
        r.write("x\n", ROOT + "/PRD-BOOK-2-1-orders/other.md")
        r("switch", "-q", "-c", "prd/BOOK-2-1-own", "early")
        r.write("x\n", ROOT + "/PRD-BOOK-2-1-orders/own.md", commit=False)  # else git makes the very commit of the other branch, within one second
        r.write(lines(l5="theirs"))
        r.push("prd/BOOK-2-1-own")
        r("switch", "-q", "main")
        r("merge", "-q", "--no-ff", "-m", "merged", "prd/BOOK-2-1-orders")
        r.push("main")
        check("a change taken out of a merged pull request into one of its own", is_(r.look(), "elsewhere", branch="prd/BOOK-2-1-own", others=[]), r.look())

        r = lab()
        r("switch", "-q", "-c", "prd/BOOK-2-1-orders")
        r.write("x\n", ROOT + "/PRD-BOOK-2-1-orders/other.md")
        r.branch("prd/BOOK-2-1-own", lines(l5="theirs"), off="prd/BOOK-2-1-orders")
        r("switch", "-q", "prd/BOOK-2-1-orders")
        r.write(lines(l5="theirs", l9="more"))
        r.write(lines(l5="theirs"))
        r.write(lines())
        r("switch", "-q", "main")
        r("merge", "-q", "--no-ff", "-m", "merged", "prd/BOOK-2-1-orders")
        r.push("main")
        check("the same, its own one cut from the first one's branch", is_(r.look(), "elsewhere", branch="prd/BOOK-2-1-own", others=[]), r.look())

        r = lab()
        keyed, moved = lambda key, **changed: "---\nkey: %s\n---\n" % key + lines(**changed), ROOT + "/PRD-BOOK-2-1-moved"
        r.write(keyed("BOOK-2-1"))
        r.push("main")
        r.branch("prd/BOOK-2-1-orders", keyed("BOOK-2-1", l5="theirs"))
        r.move(moved)
        r.write(keyed("BOOK-2-9", l5="theirs"))
        r.push("main")
        out = r.look(moved + "/prd.md")
        check("a change that only the document now at its old path holds", is_(out, "elsewhere", branch="prd/BOOK-2-1-orders", others=[]), out)

        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        lost = r("commit-tree", "-p", "main", "-m", "lost", "main^{tree}").stdout.decode().strip()
        r("update-ref", "refs/heads/a/lost", lost)
        os.remove(os.path.join(r.top, ".git", "objects", lost[:2], lost[2:]))
        r("switch", "-q", "prd/BOOK-2-1-orders")
        r("reset", "-q", "--hard", "main")
        check("behind origin's with nothing of its own, beside a branch git cannot read", is_(r.look(), "behind", branch="prd/BOOK-2-1-orders"), r.look())

        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="line 5\n"))
        check("a blank line alone", is_(r.look(), "elsewhere", branch="prd/BOOK-2-1-orders"), r.look())

        r = lab()
        late = ROOT + "/PRD-BOOK-2-2-late/"
        r("switch", "-q", "-c", "prd/BOOK-2-2-second")
        r.write("---\nkey: BOOK-2-2\n---\ntheirs\n", late + "needs.md", commit=False)
        r.write(lines(l7="other"))
        r("switch", "-q", "main")
        r.write("---\nkey: BOOK-2-2\n---\n" + lines(), late + "prd.md")
        r.push("main")
        r("switch", "-q", "-c", "prd/BOOK-2-2-first")
        r("mv", late + "prd.md", late + "needs.md")
        r.write("---\nkey: BOOK-2-2\n---\n" + lines(l5="theirs"), late + "needs.md")
        r("switch", "-q", "main")
        out = r.look(late + "prd.md")
        check("a branch that holds it under the name another branch gave the file", is_(out, "elsewhere", branch="prd/BOOK-2-2-first", others=["prd/BOOK-2-2-second"]), out)

        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))
        r.branch("prd/x$(id)", lines(l7="odd"))
        blob = r("rev-parse", "prd/BOOK-2-1-orders:" + DOC).stdout.decode().strip()
        os.remove(os.path.join(r.top, ".git", "objects", blob[:2], blob[2:]))
        out = r.look()
        check("nor is a document removed whose text git lacks", is_(out, "edit") and out["notes"][0].startswith("Whether branch prd/BOOK-2-1-orders holds a newer prd.md"), out)
        r = lab()
        r.branch("prd/BOOK-2-1-orders", lines(l5="theirs"))

        def run(*args):
            return subprocess.run([sys.executable, "-I", "-B", os.path.abspath(__file__), *args], env=r.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        base = ("look", "--specs", r.top, "--default-ref", "origin/main")
        done = run(*base, "--path=" + DOC)
        r("branch", "-q", "-D", "prd/BOOK-2-1-orders")
        new = ROOT + "/PRD-BOOK-2-2-new"
        r("switch", "-q", "-c", "brd/BOOK-2-shop")
        r.write("a slice\n", new + "/brd-link.md")
        r.push("brd/BOOK-2-shop")
        r("switch", "-q", "main")
        said = json.loads(run("reach", "--specs", r.top, "--path=" + new, "--branch=brd/BOOK-2-shop").stdout)
        check("the way to a folder that is on a branch alone", said["name"] == "BRD-BOOK-2-shop" and len(said["commands"]) == 1
              and r.follow(said)["state"] != "failed" and os.path.isdir(os.path.join(r.top, new)), said)
        lack = [run("reach", "--specs", at, "--path=" + new, "--branch=brd/none") for at in (r.top, tmp)]
        check("reach: a branch this clone lacks, and no repository", [d.returncode for d in lack] == [2, 2] and b"(this clone holds no such branch)" in lack[0].stderr
              and b"(git could not read a branch)" in lack[1].stderr, lack)
        check("reach: a name no command may hold", run("reach", "--specs", r.top, "--path=" + new, "--branch=$(id)").returncode == 2)
        check("the command line", done.returncode == 0 and json.loads(done.stdout)["branch"] == "prd/BOOK-2-1-orders", done)
        for sign in ("\u3164", "\u202e", "\u00a0", "w" * 300):
            done = run(*base, "--path=specifications/x%s/prd.md" % sign)
            check("a path that cannot be shown: %a" % sign[:2], done.returncode == 2 and done.stderr.startswith(b"open-copies: not run (the document's path"), done)
        for args in ((), ("--path=/x/prd.md",), ("--path=../prd.md",)):
            check("a usage error: %s" % (args,), run(*base, *args).returncode == 2)
        for args in (("--specs", tmp), ("--default-ref", "origin/none")):
            done = run(*base, "--path=" + DOC, *args)
            check("not run: %s" % args[0], done.returncode == 2 and re.fullmatch(rb"open-copies: not run \([^\n]+\)\n", done.stderr) and not done.stdout, done)
        r("push", "-q", "origin", "main:refs/heads/main$(id)")
        r("fetch", "-q", "origin")
        done = run(*base, "--path=" + DOC, "--default-ref", "origin/main$(id)")
        check("a default branch whose name no command may hold", done.returncode == 2 and b"name" in done.stderr and b"$(id)" not in done.stdout + done.stderr, done)
        subprocess.run(["git", "init", "-q", os.path.join(tmp, "new")], check=True, env=r.env)
        done = run(*base, "--path=" + DOC, "--specs", os.path.join(tmp, "new"), "--default-ref", "main")
        check("a new repository's line says that no commit is there yet", done.returncode == 2 and b" holds no commit yet" in done.stderr, done)
    print("open-copies selftest: %d/%d passed" % (ran[0] - len(failed), ran[0]))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
