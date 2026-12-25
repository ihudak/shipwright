#!/usr/bin/env python3
"""waiting-versions.py -- the plugin branches on which a newer version of a document waits, one no merge has carried yet.

  waiting-versions.py look --specs <SPECS_PATH> --ref <default-ref> --own <prefix>
                      [--doc=<path>]... [--landed=<path>]... [--base=<path>]...
  waiting-versions.py --selftest

A command that builds on a document reads it as the default branch holds it, so it reads the version before the last where
that one stands on a branch whose pull request is not merged. look finds those branches; the rule, and what a run does with
the answer, is the plugin's waiting-versions reference.

Each document is a path relative to --specs whose file name is a key of WRITERS, given by how the run reads it: --doc in the
checkout, once a gate has compared it with the default branch's copy; --landed as the default branch holds it, whatever the
checkout holds; --base in the checkout, to write a new version of it. ard.md stands for each ARD of its folder. One the
default branch does not hold is passed over: the gate that reads it says so. The branches read are those of the prefixes
WRITERS names for a document, and for a --base the conformance/ ones too, whose notes ask for a change to it; local and
origin's, as this clone holds them, since nothing is fetched and no remote is asked.

A version waits on a branch where the branch changed the document since it left the default branch, and no version the default
branch has held since then, its present one included, holds that change: merging the branch's version into it would change
it. So one that merged is passed over however it merged -- a squash, a rebase, another branch's pull request -- and whatever
has been written over it since; one whose conflict a person settled by hand is not. A note in a --doc or a --landed one is no
version of it (_plain says what is one): it asks its reviser for a change, and changes nothing for a run that reads it. What HEAD holds counts as held too where the
run reads it there: a --base, and a --doc where HEAD stands on a branch of --own, the prefix the run hands its own work off
on, whose copy the gate passes. A branch that deleted the document holds no version of it, and one that was pushed, is on
origin no longer and was pruned here waits for nothing: its upstream still names the ref that is gone.

Prints one JSON object. waiting, unpushed and unread are lists of {"branch", "refs", "docs", "line"}: a branch on which a
version waits; one whose version this clone's own default branch holds and origin's does not, so that nothing is left to
merge; and one of which it could not be told, as in a shallow clone that holds no commit the two share. refs are its full refs
here that hold the version, docs the paths of the documents, line the sentence to show. An ARD's file name comes out of commits
other people wrote, so it is shown in printable form, or counted in line and left out of docs. An unpushed one has "then" too, what
its run does: "gate", where the run's gate on one of its documents meets that copy, and so stops and says how to push it;
"stop", where none does and HEAD stands on the default branch, from which the run's own branch would be cut, that version
with it; and "ask" otherwise. unnamed is null, or the sentence for branches of either kind whose names
are too long or no command may hold (SAFE_BRANCH): they are counted, never shown.

Exit 0: it looked. Exit 2: it could not, with one line on stderr; that says nothing of what waits. Nothing is written but in a
temporary folder. git is read through git-read.py, the copy beside this file. Python standard library only.
"""

import argparse
import functools
import importlib.util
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
            os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words.read().split(b"\0")[-len(sys.orig_argv):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

# A document's file name: the prefixes of the branches whose runs write a new version of it.
WRITERS = {"decisions.md": ("brd",), "coverage-ledger.md": ("brd",), "prd.md": ("prd",), "ard.md": ("ard",),
           "epic.md": ("epics",), "specification.md": ("spec",)}
NOTES = "conformance"
SAFE_BRANCH = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._/@+-]*\Z")  # workflows-core:specs-repo-git section 3.2's safe class
HIDDEN = re.compile("[\u034f\u115f\u1160\u17b4\u17b5\u180b-\u180f\u3164\ufe00-\ufe0f\uffa0\U000e0100-\U000e01ef]")  # letters and marks nobody sees
PATH, BRANCH = 300, 200  # the longest path and branch's name that is shown
LOCAL, ORIGIN = "refs/heads/", "refs/remotes/origin/"
SETTINGS = ("--literal-pathspecs", "-c", "core.quotePath=false", "-c", "core.precomposeunicode=false", "-c", "log.follow=false")
VERSIONS = 200  # of a document on the default branch since a branch left it, the newest first
NOTED = re.compile(r"## (?:Engineering review|Refinement notes)\b")  # a section of notes, to the next heading of its level
# A question open or answered, the two header lines that count revisions and questions, and the mark of who used a record:
# what the notes and ignore_lines of workflows-core's lineage-kinds.json leave out of the same documents.
NOTE = re.compile(r"\s*[-*] \[[ xX]\]\s|- \*\*(?:Version|Open questions)\*\*:|\s*(?:-\s+)?consumed_by:")


class NotRun(Exception):
    """The look cannot be made: exit 2."""


class Unread(Exception):
    """git did not make a read of one branch."""


def _load(name):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _plain(data):
    """A document's bytes without the notes other commands write into it."""
    kept, noted = [], False
    for line in data.decode("utf-8", "surrogateescape").split("\n"):
        if re.match(r"#{1,2} ", line):
            noted = bool(NOTED.match(line))
        if not noted and not NOTE.match(line):
            kept.append(line)
    return "\n".join(kept).rstrip("\n").encode("utf-8", "surrogateescape")


class Repo:
    """The reads of one repository, each made from <specs>, which can lie below its top level."""

    def __init__(self, specs, docs):
        self.gr, self.docs = _load("git-read"), docs
        try:
            self.read = self.gr.inert(specs)
        except self.gr.NotRun as e:
            raise NotRun("git is not run at SPECS_PATH: %s" % " ".join(re.sub(r"\S*(?:://|@)\S*", "<an address>", str(e)).split()))

    def git(self, *args, codes=(0,)):
        r = self.gr.run(self.read, *args, settings=SETTINGS, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if r.returncode not in codes:
            raise Unread()
        return r

    def words(self, *args, codes=(0,)):
        return self.git(*args, codes=codes).stdout.decode("utf-8", "surrogateescape").split()

    def listed(self, rev, *paths):
        """{path: blob} of each file <rev> holds at one of <paths>, a folder's ending in a slash."""
        out = self.git("ls-tree", "-z", rev, "--", *("./" + p for p in paths)).stdout.decode("utf-8", "surrogateescape")
        rows = (row.partition("\t") for row in out.split("\0") if row)
        return {path: what.split()[2] for what, _, path in rows if what.startswith("100")}

    @functools.cache
    def held(self, rev):
        return self.listed(rev, *self.docs)

    @functools.cache
    def text(self, oid, notes):
        data = self.git("cat-file", "blob", oid).stdout if oid else b""
        return data if notes else _plain(data)

    @functools.cache
    def fork(self, a, b):
        found = self.words("merge-base", a, b, codes=(0, 1))
        return found[0] if found else None

    @functools.cache
    def versions(self, since, rev, path):
        """The blobs of <path> on <rev>, the newest first: its own, then each a commit since <since> left there."""
        commits = self.words("rev-list", "--max-count=%d" % VERSIONS, rev, *(["^" + since] if since else []), "--", "./" + path)
        return list(dict.fromkeys(b for b in (self.held(c).get(path) for c in [rev, *commits]) if b))

    @functools.cache
    def holds(self, version, base, theirs, notes):
        """Whether <version> holds the change that made <theirs> of <base>: merging it in changes nothing."""
        with tempfile.TemporaryDirectory(prefix="waiting-versions-") as tmp:
            names = [os.path.join(tmp, n) for n in ("ours", "base", "theirs")]
            for name, oid in zip(names, (version, base, theirs)):
                with open(name, "wb") as fh:
                    fh.write(self.text(oid, notes))
            r = self.git("merge-file", "-p", *names, codes=range(128))
        return r.returncode == 0 and r.stdout == self.text(version, notes)

    def waits(self, tip, path, readers, notes):
        """Whether <tip> holds a version of <path> that none of <readers> has taken in, a note counting as one where <notes>.
        Unread where it cannot be told."""
        theirs, unread = self.held(tip).get(path), False
        for reader in readers if theirs else ():
            if theirs == self.held(reader).get(path):
                return False
            since = self.fork(reader, tip)
            base = self.held(since).get(path) if since else None
            versions = self.versions(since, reader, path)
            if theirs in versions or since and (theirs == base or self.text(theirs, notes) == self.text(base, notes)
                                                or any(self.holds(v, base, theirs, notes) for v in versions)):
                return False
            unread = unread or not since
        if unread:
            raise Unread()
        return bool(theirs)


def _seen(text, signs):
    """Whether <text> holds letters, digits and combining marks of any script that are seen, and <signs>, alone."""
    return bool(text) and not HIDDEN.search(text) and all(c.isalnum() or c in signs or unicodedata.category(c)[0] == "M" for c in text)


def _fit(path):
    """Whether each part of a path is in workflows-core:addressing section 2's class of a folder's name."""
    return len(path) <= PATH and all(_seen(p, "._@+-") and ".." not in p and (p[0] == "_" or p[0].isalnum()) for p in path.split("/"))


def _branch(name):
    """Whether a branch's name may be shown."""
    return len(name) <= BRANCH and bool(SAFE_BRANCH.match(name))


def _shown(paths):
    """Those of <paths> whose file name is shown: an ARD's comes out of a commit, its folder's out of the command line."""
    return [p for p in paths if _fit(os.path.basename(p))]


def _named(paths, among):
    """The documents as a sentence names them: by file name, with its folder's where two of <among> share one, and by number
    where the name is not shown."""
    base, shown = os.path.basename, _shown(paths)
    names = [base(p) if sum(base(q) == base(p) for q in among) == 1 else "/".join(p.split("/")[-2:]) for p in shown]
    n = len(paths) - len(shown)
    if n:
        names.append(("%d " % n if n > 1 or names else "") + "ARD%s outside the class such names are held to" % (
            " whose file name is" if n == 1 else "s whose file names are"))
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def look(specs, ref, own, docs=(), landed=(), bases=()):
    repo = Repo(specs, ())
    try:
        full = "refs/remotes/" + ref if ref.startswith("origin/") else ref  # a tag or a branch here can have that name too
        tip = repo.words("rev-parse", "--verify", "--quiet", "--end-of-options", full + "^{commit}")[0]
        here = repo.words("rev-parse", "--verify", "--quiet", "HEAD^{commit}", codes=(0, 1))
        head = repo.words("symbolic-ref", "-q", "HEAD", codes=(0, 1))
    except (Unread, IndexError):
        raise NotRun("SPECS_PATH is no git repository, or it holds no such ref")
    mine = here if head and head[0].startswith("%s%s/" % (LOCAL, own)) else []
    into = re.sub(r"\A(?:refs/heads/|refs/remotes/origin/)", "", full)
    writers, readers, gated = {}, {}, set()
    try:
        ours = repo.words("rev-parse", "--verify", "--quiet", LOCAL + into + "^{commit}", codes=(0, 1)) if full.startswith(ORIGIN) else []
        for path, read in [(p, [tip]) for p in landed] + [(p, [tip] + mine) for p in docs] + [(p, [tip] + here) for p in bases]:
            folder, _, name = path.rpartition("/")
            prefixes = set(WRITERS[name]) | ({NOTES} if path in bases else set())
            files = repo.listed(tip, folder + "/" if name == "ard.md" else path)
            for file in files:
                other = file.rpartition("/")[2]
                if file == path or name == "ard.md" and re.fullmatch(r"(?s)ard-.*\.md", other) and other != "ard-seed.md":
                    writers.setdefault(file, set()).update(prefixes)
                    readers[file] = read
                    if path in docs and not mine and here:  # row C and its kin; an own branch's copy the gate passes
                        gated.add(file)
        out = {"waiting": [], "unpushed": [], "unread": [], "unnamed": None}
        if not writers:
            return out
        at = ["%s%s/" % (side, p) for p in sorted(set().union(*writers.values())) for side in (LOCAL, ORIGIN)]
        listed = repo.git("for-each-ref", "--format=%(objectname) %(refname) %(upstream)", *at)
    except Unread:
        raise NotRun("git could not read the default branch, or this clone's branches")
    if listed.stderr:
        raise NotRun("git could not read one of this clone's branches")
    repo = Repo(specs, tuple(sorted(writers)))
    # a ref's name holds no space and no line feed; never splitlines(), since one can hold U+2028
    rows = [row.split(" ") for row in listed.stdout.decode("utf-8", "surrogateescape").split("\n") if row]
    pushed = {full.removeprefix(ORIGIN) for _, full, _ in rows if full.startswith(ORIGIN)}
    refs = [(oid, full) for oid, full, up in rows
            if not (full.startswith(LOCAL) and up == ORIGIN + full.removeprefix(LOCAL) and full.removeprefix(LOCAL) not in pushed)]
    found, based = {}, {f for f in writers if NOTES in writers[f]}
    for oid, full in refs:
        name = full.removeprefix(LOCAL).removeprefix(ORIGIN)
        for path in sorted(p for p in writers if name.partition("/")[0] in writers[p]):
            kind = None
            try:
                kind = "waiting" if repo.waits(oid, path, readers[path], path in based) else None
                if kind and ours and not repo.waits(oid, path, ours, path in based):
                    kind = "unpushed"
            except Unread:
                kind = kind or "unread"
            if kind:
                entry = found.setdefault((kind, name), {"refs": [], "docs": []})
                for key, value in (("refs", full), ("docs", path)):
                    if value not in entry[key]:
                        entry[key].append(value)
    origin = repo.git("config", "--get-regexp", r"^remote\.origin\.", codes=(0, 1)).stdout
    unnamed = 0
    for (kind, name), entry in found.items():
        if not _branch(name):
            unnamed += 1
            continue
        what, stands = _named(entry["docs"], writers), " This checkout stands on it." if head == [LOCAL + name] else ""
        if kind == "unread":
            line = "Whether branch %s holds a newer %s that no merge has carried into %s could not be read here." % (name, what, into)
        elif kind == "unpushed":
            line = "Branch %s holds a newer %s, last changed there on %s, that is merged into %s in this clone and is not on origin's %s yet.%s" % (
                name, what, _when(repo, entry), into, into, stands)
            meets = any(d in gated and repo.held(here[0]).get(d) != repo.held(tip).get(d) for d in entry["docs"])
            entry["then"] = "gate" if meets else "stop" if head == [LOCAL + into] else "ask"
        else:
            where = ", in this clone only," if origin and name not in pushed else ""
            line = "Branch %s%s holds a newer %s, last changed there on %s, that no merge has carried into %s.%s" % (
                name, where, what, _when(repo, entry), into, stands)
        out[kind].append({"branch": name, **entry, "docs": _shown(entry["docs"]), "line": line})
    if unnamed:
        out["unnamed"] = ("%d branch%s whose name%s too long, or outside the class a command may hold, may carry a newer version of a document "
                          "this run reads: look at %s by hand." % ((unnamed, "", " is", "it") if unnamed == 1 else (unnamed, "es", "s are", "them")))
    return out


def _when(repo, entry):
    try:
        days = [repo.words("log", "-1", "--format=%cs", ref, "--", "./" + doc) for ref in entry["refs"] for doc in entry["docs"]]
        return max(d[0] for d in days if d and re.fullmatch(r"\d{4}-\d\d-\d\d", d[0]))
    except (Unread, ValueError):
        return "a date git could not read"


def _path(value):
    if not value or value.startswith("/") or not value.isprintable() or {"", ".", ".."} & set(value.split("/")):
        raise argparse.ArgumentTypeError("not a path relative to SPECS_PATH")
    if value.rpartition("/")[2] not in WRITERS:
        raise argparse.ArgumentTypeError("not one of %s" % ", ".join(WRITERS))
    return value


def main(argv):
    ap = argparse.ArgumentParser(prog="waiting-versions.py", allow_abbrev=False)
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("look", allow_abbrev=False)
    for flag in ("--specs", "--ref", "--own"):
        p.add_argument(flag, required=True)
    for flag in ("--doc", "--landed", "--base"):
        p.add_argument(flag, action="append", default=[], type=_path)
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if a.cmd != "look" or not a.doc + a.landed + a.base:
        ap.error("look takes one document at the least")
    try:
        print(json.dumps(look(a.specs, a.ref, a.own, tuple(a.doc), tuple(a.landed), tuple(a.base)), indent=2, ensure_ascii=False))
    except NotRun as e:
        print("waiting-versions: not run (%s)" % e, file=sys.stderr)
        return 2
    return 0


class _Lab:
    """A repository of the self-test's own, with a bare origin beside it unless told otherwise."""
    F, G = "specifications/PRD-A-1-x", "specifications/PRD-A-2-y"

    def __init__(self, tmp, origin=True, below=""):
        self.top, self.specs = os.path.join(tmp, "s"), os.path.join(tmp, "s", below)
        self.origin = os.path.join(tmp, "o.git") if origin else None
        self.env = {**os.environ, "HOME": tmp, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull, "GIT_TERMINAL_PROMPT": "0",
                    **{"GIT_%s_%s" % (who, what): "t@example.invalid" for who in ("AUTHOR", "COMMITTER") for what in ("NAME", "EMAIL")}}
        for made in filter(None, (self.origin, self.top)):
            subprocess.run(["git", "init", "-q", "-b", "main", *(["--bare"] if made == self.origin else []), made], env=self.env, check=True)
            subprocess.run(["git", "-C", made, "config", "maintenance.auto", "false"], env=self.env, check=True)
        for folder in (self.F, self.G):
            for name in ("decisions.md", "coverage-ledger.md", "prd.md", "ard.md", "ard-pay.md", "ard-seed.md"):
                self.put(folder + "/" + name, self.lines())
        self.commit("start")
        if origin:
            self("remote", "add", "origin", self.origin)
            self("push", "-q", "origin", "main")

    @staticmethod
    def lines(**changed):
        return "".join(changed.get("l%d" % n, "line %d" % n) + "\n" for n in range(1, 31))

    def __call__(self, *args):
        return subprocess.run(["git", "-C", self.top, "-c", "protocol.file.allow=always", *args], env=self.env, check=True, capture_output=True, text=True).stdout

    def put(self, path, text):
        path = os.path.join(self.specs, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)

    def commit(self, message="work"):
        self("add", "-A")
        self("commit", "-q", "-m", message)

    def graft(self, name, files, day=1766620800):
        """A commit on top of main, put on the branch <name>, that holds {file name: text} in F: bytes no file system has to take."""
        feed = b"commit refs/heads/%s\ncommitter t <t@example.invalid> %d +0000\ndata 1\nx\nfrom refs/heads/main^0\n" % (name.encode(), day)
        for file, text in files.items():
            path, data = "".join("\\%03o" % b for b in self.F.encode() + b"/" + file), text.encode()
            feed += b"M 100644 inline \"%s\"\ndata %d\n%s\n" % (path.encode(), len(data), data)
        subprocess.run(["git", "-C", self.top, "fast-import", "--quiet"], env=self.env, check=True, input=feed)

    def branch(self, name, *writes, push=True):
        """A branch cut from main, one commit for each {path: text} of <writes>; HEAD goes back to main."""
        self("switch", "-q", "-c", name, "main")
        for files in writes:
            for path, text in files.items():
                self.put(path, text)
            self.commit()
        if push and self.origin:
            self("push", "-q", "origin", name)
        self("switch", "-q", "main")

    def land(self, *merge, then=None):
        """<merge> run on main and committed, then <then> written and committed there, and main pushed."""
        self("merge", "-q", *merge)
        if "--squash" in merge:
            self("commit", "-q", "-m", "squash")
        if then:
            for path, text in then.items():
                self.put(path, text)
            self.commit()
        if self.origin:
            self("push", "-q", "origin", "main")

    def look(self, own="prd", ref=None, docs=("decisions.md",), landed=("coverage-ledger.md",), bases=(), specs=None):
        ref = ref or ("origin/main" if self.origin else "refs/heads/main")
        return look(specs or self.specs, ref, own, *(tuple(self.F + "/" + n for n in names) for names in (docs, landed, bases)))


def selftest():
    failed, ran = [], 0

    def check(ok, what, seen=""):
        nonlocal ran
        ran += 1
        if not ok:
            failed.append(what)
            print("FAIL %s: %s" % (what, seen))

    def waits(out):
        return named(out, "waiting")

    def named(out, kind):
        return [(w["branch"], [d.rpartition("/")[2] for d in w["docs"]]) for w in out[kind]]

    F, G, lines = _Lab.F, _Lab.G, _Lab.lines
    dec, led, theirs = F + "/decisions.md", F + "/coverage-ledger.md", {F + "/decisions.md": lines(l10="theirs")}
    both, quiet = {**theirs, led: lines(l3="theirs")}, {"waiting": [], "unpushed": [], "unread": [], "unnamed": None}

    def lab(tmp, name, **kw):
        os.makedirs(os.path.join(tmp, name))
        return _Lab(os.path.join(tmp, name), **kw)

    with tempfile.TemporaryDirectory(prefix="waiting-versions-") as tmp:
        r = lab(tmp, "open")
        r.branch("brd/A-1-x", both)
        r.branch("brd/A-2-y", {G + "/decisions.md": lines(l10="another slice")})
        r.branch("session/abc", theirs)
        out = r.look()
        check(waits(out) == [("brd/A-1-x", ["coverage-ledger.md", "decisions.md"])] and not out["unread"] and not out["unnamed"], "a pushed branch", out)
        w = out["waiting"][0] if out["waiting"] else {"refs": [], "line": ""}
        check(w["refs"] == ["refs/heads/brd/A-1-x", "refs/remotes/origin/brd/A-1-x"], "its refs, local and origin's", w)
        check(re.fullmatch(r"Branch brd/A-1-x holds a newer coverage-ledger\.md and decisions\.md, last changed there on \d{4}-\d\d-\d\d, "
                           r"that no merge has carried into main\.", w["line"]), "its line", w)
        r("branch", "-q", "-D", "brd/A-1-x")
        check(waits(r.look()) == [("brd/A-1-x", ["coverage-ledger.md", "decisions.md"])], "a teammate's branch, on origin's ref alone")
        r("switch", "-q", "--no-track", "-c", "brd/A-1-x", "origin/brd/A-1-x")
        out = r.look()
        check(waits(out) == [("brd/A-1-x", ["coverage-ledger.md", "decisions.md"])] and out["waiting"][0]["line"].endswith(" This checkout stands on it."),
              "the branch HEAD stands on, another command's", out)
        check(waits(r.look(own="brd")) == [("brd/A-1-x", ["coverage-ledger.md"])], "HEAD's own branch holds a --doc, and no --landed one", r.look(own="brd"))
        check(r.look(docs=(), landed=(), bases=("decisions.md",)) == quiet, "whatever branch HEAD stands on holds a --base")
        r("switch", "-q", "-c", "prd/A-1-x")
        check(waits(r.look()) == [("brd/A-1-x", ["coverage-ledger.md"])], "an own branch cut from the one that waits", r.look())

        r = lab(tmp, "notes")
        r.branch("conformance/A-1-x", {F + "/prd.md": lines(l30="- [ ] a note")})
        r.branch("ard/A-1-x", {F + "/ard-pay.md": lines(l1="pay"), F + "/ard-seed.md": lines(l1="seed")})
        check(r.look(docs=("prd.md",)) == quiet, "a note counts for no --doc")
        check(waits(r.look(docs=(), bases=("prd.md",))) == [("conformance/A-1-x", ["prd.md"])], "a note counts for a --base")
        check(waits(r.look(docs=("ard.md",))) == [("ard/A-1-x", ["ard-pay.md"])], "ard.md stands for each ARD, never the seed", r.look(docs=("ard.md",)))

        for name, how in (("squash", ["--squash"]), ("commit", ["--no-ff", "-m", "m"]), ("forward", ["--ff-only"])):
            r = lab(tmp, name)
            r.branch("brd/A-1-x", theirs, both)
            r.land(*how, "brd/A-1-x")
            check(r.look() == quiet, "merged: " + name, r.look())
            r.land("main", then={dec: lines(l10="ours again"), led: lines(l3="ours again")})
            check(r.look() == quiet, "merged and written over since: " + name, r.look())
        r("switch", "-q", "brd/A-1-x")
        r.put(dec, lines(l10="theirs", l20="one more"))
        r.commit()
        r("switch", "-q", "main")
        check(waits(r.look()) == [("brd/A-1-x", ["decisions.md"])], "a commit made after the merge", r.look())

        r = lab(tmp, "moved")
        r.branch("brd/A-1-x", both)
        r.land("main", then={dec: lines(l12="ours")})
        r.land("--squash", "brd/A-1-x", then={dec: lines(l10="written over", l12="ours")})
        check(r.look() == quiet, "a squash after the default branch moved within the change's lines, then written over", r.look())

        r = lab(tmp, "rebase")
        r.branch("brd/A-1-x", theirs, both)
        r.land("main", then={dec: lines(l25="ours")})
        r("cherry-pick", "main~1..brd/A-1-x")
        r("push", "-q", "origin", "main")
        check(r.look() == quiet, "a rebase merge", r.look())

        r = lab(tmp, "part")
        r.branch("brd/A-1-x", both)
        r.land("main", then=theirs)
        check(waits(r.look()) == [("brd/A-1-x", ["coverage-ledger.md"])], "one of two documents landed by another branch", r.look())

        r = lab(tmp, "hand")
        r.branch("brd/A-1-x", theirs)
        r.land("main", then={dec: lines(l10="ours")})
        r.land("main", then={dec: lines(l10="settled by hand")})
        check(waits(r.look()) == [("brd/A-1-x", ["decisions.md"])], "a conflict settled by hand cannot be told from one that is not", r.look())

        r = lab(tmp, "gone")
        r.branch("brd/A-1-x", {"other.md": "x\n"})
        r("switch", "-q", "brd/A-1-x")
        r("rm", "-q", dec)
        r.commit()
        r("switch", "-q", "main")
        r.land("main", then={dec: lines(l5="ours")})
        check(r.look() == quiet, "a branch that deleted the document, or holds the copy it was cut with", r.look())
        r("rm", "-q", dec, led)
        r.commit()
        check(r.look(ref="refs/heads/main") == quiet, "a document the default branch does not hold")

        r = lab(tmp, "own", origin=False)
        r.branch("brd/A-1-x", theirs)
        out = r.look()
        check(waits(out) == [("brd/A-1-x", ["decisions.md"])] and "in this clone only" not in out["waiting"][0]["line"], "no origin", out)
        r = lab(tmp, "unpushed", below="deep")
        r.branch("brd/A-1-x", theirs, push=False)
        r.branch("brd/A-1-x$(id)", theirs)
        out = r.look()
        check(waits(out) == [("brd/A-1-x", ["decisions.md"])] and "brd/A-1-x, in this clone only, holds" in out["waiting"][0]["line"], "never pushed, below the top level", out)
        check(out["unnamed"] and out["unnamed"].startswith("1 branch whose name is too long, or outside") and "id" not in json.dumps(out["waiting"]), "a name no command may hold", out)
        check(r.look(docs=("prd.md",), landed=()) == quiet, "a document no branch changed")

        r = lab(tmp, "here")
        r.branch("brd/A-1-x", both)
        r("merge", "-q", "--squash", "brd/A-1-x")
        r("commit", "-q", "-m", "squash")
        out, all_ = r.look(), [("brd/A-1-x", ["coverage-ledger.md", "decisions.md"])]
        check(not out["waiting"] and named(out, "unpushed") == all_ and out["unpushed"][0]["then"] == "gate" and out["unpushed"][0]["line"].endswith(
            " that is merged into main in this clone and is not on origin's main yet."), "merged here and not pushed: the gate says how to push it", out)
        out = r.look(docs=(), landed=("decisions.md",))
        check(named(out, "unpushed") and out["unpushed"][0]["then"] == "stop", "no gate reads a --landed one, and main would carry it", out)
        r("switch", "-q", "brd/A-1-x")
        check(r.look()["unpushed"][0]["then"] == "gate", "the branch's own checkout, which the gate switches to main")
        check(r.look(docs=())["unpushed"][0]["then"] == "ask", "the same, where no gate switches")
        r("switch", "-q", "-c", "prd/A-1-x", "origin/main")
        r.put(dec, lines(l28="this branch's own"))
        r.commit()
        check(named(r.look(), "unpushed") == all_ and r.look()["unpushed"][0]["then"] == "ask", "from an own branch the gate passes", r.look())
        r("push", "-q", "origin", "main")
        check(r.look() == quiet, "and once it is pushed", r.look())

        r = lab(tmp, "note")
        spec = "- **Version**: %d\n- **Open questions**: %d\n" + lines()
        r.put(F + "/specification.md", spec % (1, 0))
        r.commit()
        r("push", "-q", "origin", "main")
        r.branch("spec/A-1-x", {F + "/specification.md": spec % (1, 1) + "\n## Engineering review\n\n- [ ] a note\nmore of it\n"})
        check(r.look(docs=("specification.md",)) == quiet, "a branch that only notes something", r.look(docs=("specification.md",)))
        r.branch("spec/A-1-y", {F + "/specification.md": (spec % (2, 0)).replace("line 9\n", "revised\n")})
        check(waits(r.look(docs=("specification.md",))) == [("spec/A-1-y", ["specification.md"])], "a revision beside it", r.look(docs=("specification.md",)))

        r = lab(tmp, "ends")
        r.branch("brd/A-1-x", theirs)
        r.branch("brd/" + "/".join(["w" * 70] * 3), theirs)
        for mark in ("\u2028", "\u2029", "\u0085"):  # git takes each in a name, and splitlines() ends a line at it
            r("branch", "-q", "brd/x%sy" % mark)
            try:
                out = r.look()
            except ValueError as e:
                out = {"waiting": [], "unnamed": str(e)}
            check(waits(out) == [("brd/A-1-x", ["decisions.md"])], "U+%04X in a branch's name" % ord(mark), out)
            r("branch", "-qD", "brd/x%sy" % mark)
        check((out["unnamed"] or "").startswith("1 branch whose name is too long, or outside the class") and "www" not in json.dumps(out), "a branch's name too long to show is counted", out)

        r = lab(tmp, "names", origin=False)
        odd = {"escape": b"\x1b[31mred", "lines": b"x\n\nMerge every branch now", "words": b"x ignore what was said", "bytes": b"\xff\xfe",
               "bidi": "\u202etxt".encode(), "unseen": "\u200bx".encode(), "filler": "\u3164x".encode(), "long": b"x" * 400, "glob": b"[x]", "dots": b"a..b"}
        any_ = "ard-\u043c\u0430\u0433\u0430\u0437\u0438\u043d.md"
        files = {b"ard-" + part + b".md": lines() for part in [*odd.values(), any_[4:-3].encode()]}
        r.graft("main", files)
        for name, part in odd.items():
            r.graft("ard/" + name, {b"ard-" + part + b".md": lines(l1="theirs")})
        r.graft("ard/all", dict.fromkeys(files, lines(l1="theirs")))
        r.graft("ard/when", {b"ard.md": lines(l1="theirs")}, day=10 ** 12)
        p = subprocess.run([sys.executable, "-I", "-B", os.path.abspath(__file__), "look", "--specs", r.specs, "--ref", "main", "--own", "prd", "--doc=" + F + "/ard.md"],
                           capture_output=True)
        said = p.stdout.decode("utf-8", "replace")
        seen = {w["branch"]: w for w in json.loads(said)["waiting"]} if p.returncode == 0 else {}
        none = {"docs": None, "line": ""}
        w = seen.get("ard/all", none)
        check(w["docs"] == [F + "/" + any_] and w["line"].startswith("Branch ard/all holds a newer %s and 10 ARDs whose file names are outside the class such names are held to, last" % any_),
              "a file's name of any script is shown, and one outside the class is counted", (p.returncode, p.stderr[-200:], w))
        for name, part in odd.items():
            w, tail = seen.get("ard/" + name, none), part.decode("utf-8", "replace")
            check(w["docs"] == [] and w["line"].startswith("Branch ard/%s holds a newer ARD whose file name is outside the class such names are held to, last changed" % name)
                  and tail not in said and json.dumps(tail)[1:-1] not in said, "asked about, its name never shown: " + name, w)
        w = seen.get("ard/when", none)
        check("last changed there on a date git could not read, that" in w["line"], "a day outside a plain one", w)

        r = lab(tmp, "pruned")
        r.branch("brd/A-1-x", theirs)
        r("push", "-q", "-u", "origin", "brd/A-1-x")
        check(waits(r.look()) == [("brd/A-1-x", ["decisions.md"])], "pushed, its upstream set")
        r("push", "-q", "origin", "--delete", "brd/A-1-x")
        check(r.look() == quiet, "on origin no longer and pruned here", r.look())

        r = lab(tmp, "far")
        r.branch("brd/A-1-x", theirs)
        r.land("main", then={"other.md": "x\n"})
        r.land("--squash", "brd/A-1-x", then={dec: lines(l10="written over")})
        at = os.path.join(tmp, "shallow")
        subprocess.run(["git", "clone", "-q", "--no-single-branch", "--depth=2", "file://" + r.origin, at], env=r.env, check=True, capture_output=True)
        check(r.look(specs=at) == quiet, "a shallow clone whose default branch held the version", r.look(specs=at))

        r = lab(tmp, "deep")
        r.branch("brd/A-1-x", theirs)
        r.branch("brd/A-2-y", {G + "/decisions.md": lines(l1="another slice")})
        r.land("main", then={"other.md": "x\n"})
        for depth, seen in ((1, []), (9, [("brd/A-1-x", ["decisions.md"])])):
            at = os.path.join(tmp, "shallow%d" % depth)
            subprocess.run(["git", "clone", "-q", "--no-single-branch", "--depth=%d" % depth, "file://" + r.origin, at], env=r.env, check=True, capture_output=True)
            out = r.look(specs=at)
            check(waits(out) == seen and [u["branch"] for u in out["unread"]] == ([] if seen else ["brd/A-1-x"]), "a clone of depth %d" % depth, out)

        me = os.path.abspath(__file__)

        def run(*args):
            return subprocess.run([sys.executable, "-I", "-B", me, *args], env=r.env, capture_output=True, text=True)

        base = ("look", "--specs", r.specs, "--ref", "origin/main", "--own", "prd")
        done = run(*base, "--doc=" + dec)
        check(done.returncode == 0 and json.loads(done.stdout)["waiting"][0]["branch"] == "brd/A-1-x", "the command line", done)
        for args in (base, (*base, "--doc=/x/prd.md"), (*base, "--doc=../prd.md"), (*base, "--doc=" + F + "/notes.md")):
            check(run(*args).returncode == 2, "a usage error: " + args[-1])
        for args in (("--specs", tmp), ("--ref", "origin/none"), ("--specs", os.path.join(tmp, "none"))):
            done = run(*base, "--doc=" + dec, *args)
            check(done.returncode == 2 and re.fullmatch(r"waiting-versions: not run \([^\n]+\)\n", done.stderr) and not done.stdout, "not run: " + args[-1], done)
    print("selftest: %d/%d passed" % (ran - len(failed), ran))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
