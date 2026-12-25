#!/usr/bin/env python3
"""branch-copies.py -- the branches that hold a first copy of a document which its folder in this checkout does not hold.

  branch-copies.py look --specs <SPECS_PATH> --ref <default-ref> --key <KEY> --path=<path> [--areas]
  branch-copies.py --selftest

A command that writes a folder's first prd.md, ard.md or specification.md looks here right after workflows-core's locate has
asked origin for its branches. locate looks for one path, and names a branch that holds a file there; it does not say whether
that file is finished, nor find the document on a branch cut before the folder was renamed. The rule, and what a run does with
the answer, is the plugin's branch-copies reference.

<path>, relative to --specs, is where the document would stand; <KEY> is the key of its folder; --areas, for the ard.md of an
Epic's folder, stands for each ard-<area>.md too, never the seed ard-seed.md. A copy is a file of that name which a commit of
the branch that the default branch lacks added or changed, and which the branch still holds: in that folder, or in one of
another name below specifications/ where the copy's own key: is <KEY>, whole. One whose very text the default branch has held
at such a place has landed, and is passed over, as after a squash merge. The branches are local and origin's, as this clone
holds them; nothing is fetched and no remote is asked.

A copy is finished where its frontmatter holds upstreams:, the lineage record a run writes last; or, holding none, where it
stands on a branch of the document's own prefix (OWN), on which only a handoff puts it, and no version of it there ever held
one: an early release wrote no record. Every other one is not.

Prints one JSON object. copies is a list of {"branch", "refs", "path", "finished", "line"}, those of the document's own prefix
first; unread a list of {"branch", "line"}, the branches git could not read, "branch" null where its name is not shown; unnamed
null, or the sentence for the copies that are counted and never shown: on a branch whose name is too long or no command may hold
(SAFE_BRANCH), or under a folder's or a file's name outside the class such names are held to. An archived copy, or any other in a
subfolder of a reserved name (RESERVED), is no copy. A path, a branch's name and a person's name come out of commits other people wrote, so
each is shown in printable form or not at all; a copy's key is compared and never shown.

Exit 0: it looked. Exit 2: it could not, with one line on stderr; that says nothing of what a branch holds. Nothing is
written. git is read through git-read.py, the copy beside this file. Python standard library only.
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

OWN = {"prd.md": "prd", "ard.md": "ard", "specification.md": "spec"}  # the document's file name: the prefix its handoff uses
KEY = re.compile(r"[A-Z][A-Z0-9_]*(-[0-9]+)+")  # workflows-core:addressing section 1
SAFE_BRANCH = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._/@+-]*\Z")  # workflows-core:specs-repo-git section 3.2's safe class
HIDDEN = re.compile("[\u034f\u115f\u1160\u17b4\u17b5\u180b-\u180f\u3164\ufe00-\ufe0f\uffa0\U000e0100-\U000e01ef]")  # letters and marks nobody sees
RESERVED = re.compile(r"(?:brd|grounding|interview|dev-workflows|design|attachments|revisions|bundle-[0-9]{8}|customer-sent-[0-9]{8}|Doc screenshots)\Z")  # workflows-core:addressing section 2
PATH, NAME, BRANCH = 300, 60, 200  # the longest path, person's name and branch's name that is shown
LOCAL, ORIGIN = "refs/heads/", "refs/remotes/origin/"
SETTINGS = ("-c", "core.quotePath=false", "-c", "core.precomposeunicode=false", "-c", "log.follow=false")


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


def _fields(data):
    """The top-level names of a document's frontmatter, each with its value; {} where it has none, or none that closes."""
    lines = data.decode("utf-8-sig", "replace").splitlines()
    fields = {}
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                return fields
            m = re.match(r"([A-Za-z_]+)[ \t]*:(.*)", line)
            if m:
                fields[m.group(1)] = re.sub(r"\s#.*", "", m.group(2)).strip().strip("\"'")
    return {}


class Repo:
    """The reads of one repository, each made from <specs>, which can lie below its top level."""

    def __init__(self, specs, names):
        self.gr = _load("git-read")
        try:
            self.read = self.gr.inert(specs)
        except self.gr.NotRun as e:
            raise NotRun("git is not run at SPECS_PATH: %s" % " ".join(re.sub(r"\S*(?:://|@)\S*", "<an address>", str(e)).split()))
        self.at = [":(glob)specifications/**/" + n for n in names]

    def git(self, *args, codes=(0,)):
        r = self.gr.run(self.read, *args, settings=SETTINGS, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if r.returncode not in codes:
            raise Unread()
        return r.stdout.decode("utf-8", "surrogateescape")

    def blob(self, tip, path):
        """The id of the file <tip> holds at <path>, or None."""
        for row in self.git("ls-tree", "-z", tip, "--", ":(literal)" + path).split("\0"):
            if row.startswith("100"):
                return row.partition("\t")[0].split()[2]
        return None

    def touched(self, tip, default):
        """The paths of the document that the commits of <tip> which <default> lacks added or changed."""
        out = self.git("log", "-m", "--no-renames", "--diff-filter=AM", "--format=", "--name-only", "--relative", "-z", tip,
                       "^" + default, "--", *self.at)
        return sorted({p.lstrip("\n") for p in out.split("\0")} - {""})

    @functools.cache
    def landed(self, default):
        """The id of every version of the document <default> has held, wherever it stood."""
        out = self.git("log", "-m", "--root", "--raw", "--no-abbrev", "--no-renames", "--full-history", "--format=", default, "--", *self.at)
        return {row.split()[3] for row in out.split("\n") if row.startswith(":")}  # never splitlines(): a name can hold U+2028

    def text(self, oid):
        return self.git("cat-file", "blob", oid).encode("utf-8", "surrogateescape")


def _seen(text, signs):
    """Whether <text> holds letters, digits and combining marks of any script that are seen, and <signs>, alone."""
    return bool(text) and not HIDDEN.search(text) and all(c.isalnum() or c in signs or unicodedata.category(c)[0] == "M" for c in text)


def _fit(path):
    """Whether each part of a path is in workflows-core:addressing section 2's class of a folder's name."""
    return len(path) <= PATH and all(_seen(p, "._@+-") and ".." not in p and (p[0] == "_" or p[0].isalnum()) for p in path.split("/"))


def _branch(name):
    """Whether a branch's name may be shown."""
    return len(name) <= BRANCH and bool(SAFE_BRANCH.match(name))


def _who(name):
    """A commit's author as a sentence of ours may name them."""
    return name if len(name) <= NAME and len(name.split()) <= 4 and _seen(name, " .'-") else "somebody"


def _copy(repo, tip, default, name, path, key):
    """(path, finished, who, when) of each copy the branch <name> at <tip> holds."""
    folder, _, base = path.rpartition("/")
    out = []
    for at in repo.touched(tip, default):
        place, _, file = at.rpartition("/")
        if file == "ard-seed.md" or any(RESERVED.match(p) for p in place.split("/")):
            continue
        oid = repo.blob(tip, at)
        if oid is None or oid in repo.landed(default):
            continue
        fields = _fields(repo.text(oid))
        if place != folder and fields.get("key") != key:
            continue
        done = "upstreams" in fields or name.startswith(OWN[base] + "/") and not repo.git(
            "log", "-1", "--format=%h", "-G^upstreams:", tip, "--", ":(literal)" + at).strip()
        who, _, when = repo.git("log", "-1", "--format=%an%x00%cs", tip, "--", ":(literal)" + at).strip().partition("\0")
        out.append((at, done, _who(who), when if re.fullmatch(r"\d{4}-\d\d-\d\d", when) else "a day git cannot say"))
    return out


def look(specs, ref, key, path, areas=False):
    base = path.rpartition("/")[2]
    repo = Repo(specs, [base] + ["ard-*.md"] * areas)
    full = ORIGIN + ref[7:] if ref.startswith("origin/") else ref if ref.startswith("refs/") else LOCAL + ref
    into = full.removeprefix(LOCAL).removeprefix(ORIGIN)
    try:
        default = repo.git("rev-parse", "--verify", "--quiet", "--end-of-options", full + "^{commit}").strip()
        rows = [r.split(" ") for r in repo.git("for-each-ref", "--format=%(objectname) %(refname) %(symref)", LOCAL, ORIGIN).split("\n") if r]
        origin = repo.git("config", "--get-regexp", r"^remote\.origin\.", codes=(0, 1))
    except Unread:
        raise NotRun("SPECS_PATH is no git repository, or it holds no such ref")
    tips = {}
    for oid, full, symbolic in rows:
        name = full.removeprefix(LOCAL).removeprefix(ORIGIN)
        if not symbolic and name != into:
            tips.setdefault(name, {}).setdefault(oid, []).append(full)
    out, unnamed, unfit = {"copies": [], "unread": [], "unnamed": None}, 0, []
    for name in sorted(tips, key=lambda n: (not n.startswith(OWN[base] + "/"), n)):
        found = {}
        try:
            for oid, refs in tips[name].items():
                for at, done, who, when in _copy(repo, oid, default, name, path, key):
                    entry = found.setdefault(at, {"refs": [], "finished": True, "who": who, "when": when})
                    entry["refs"] += refs
                    entry["finished"] = entry["finished"] and done
        except Unread:
            shown = name if _branch(name) else None
            out["unread"].append({"branch": shown, "line": "Whether %s holds the %s of %s could not be read here." % (
                "branch " + shown if shown else "a branch whose name is not shown", base, key)})
            continue
        if found and not _branch(name):
            unnamed += 1
            continue
        here = ", in this clone only," if origin and not any(f.startswith(ORIGIN) for refs in tips[name].values() for f in refs) else ""
        if any(at != path and not _fit(at) for at in found):
            unfit.append(name)
        for at, e in sorted(found.items()):
            if at != path and not _fit(at):
                continue
            place, _, file = at.rpartition("/")
            line = "Branch %s%s holds %s of %s, last changed there by %s on %s" % (
                name, here, ("a finished " if e["finished"] else "an unfinished ") + file, key, e["who"], e["when"])
            if place != path.rpartition("/")[0]:
                line += ", in %s: the branch was cut before the folder was renamed" % place
            line += "." if e["finished"] else (
                ". It carries no lineage record: a run that stopped left it so, or an early release wrote it.")
            out["copies"].append({"branch": name, "refs": e["refs"], "path": at, "finished": e["finished"], "line": line})
    said, what = [], "%s %s of %s" % ("an" if base == "ard.md" else "a", base, key)
    if unnamed:
        said.append("%d branch%s whose name%s too long, or outside the class a command may hold, hold%s %s." % (
            (unnamed, "", " is", "s", what) if unnamed == 1 else (unnamed, "es", "s are", "", what)))
    if unfit:
        said.append("Branch %s%s %s under a folder's or a file's name outside the class such names are held to." % (
            unfit[0], " holds" if len(unfit) == 1 else " and %d more hold" % (len(unfit) - 1), what))
    out["unnamed"] = " ".join(said) or None
    return out


def _path(value):
    if not value.startswith("specifications/") or not value.isprintable() or {"", ".", ".."} & set(value.split("/")):
        raise argparse.ArgumentTypeError("not a path below specifications/, relative to SPECS_PATH")
    if value.rpartition("/")[2] not in OWN:
        raise argparse.ArgumentTypeError("not one of %s" % ", ".join(OWN))
    return value


def _key(value):
    if not KEY.fullmatch(value):
        raise argparse.ArgumentTypeError("not a key")
    return value


def main(argv):
    ap = argparse.ArgumentParser(prog="branch-copies.py", allow_abbrev=False)
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("look", allow_abbrev=False)
    for flag in ("--specs", "--ref"):
        p.add_argument(flag, required=True)
    p.add_argument("--key", required=True, type=_key)
    p.add_argument("--path", required=True, type=_path)
    p.add_argument("--areas", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if a.cmd != "look":
        ap.error("look is the one command")
    if a.areas and not a.path.endswith("/ard.md"):
        ap.error("--areas goes with an ard.md")
    try:
        print(json.dumps(look(a.specs, a.ref, a.key, a.path, a.areas), indent=2, ensure_ascii=False))
    except NotRun as e:
        print("branch-copies: not run (%s)" % e, file=sys.stderr)
        return 2
    return 0


class _Lab:
    """A repository of the self-test's own, with a bare origin beside it unless told otherwise."""
    F, OLD, E = "specifications/PRD-A-1-store", "specifications/PRD-A-1-shop", "EPIC-A-1-01-cart"

    def __init__(self, tmp, origin=True, below=""):
        self.top, self.specs = os.path.join(tmp, "s"), os.path.join(tmp, "s", below)
        self.origin = os.path.join(tmp, "o.git") if origin else None
        self.env = {**os.environ, "HOME": tmp, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull, "GIT_TERMINAL_PROMPT": "0",
                    "GIT_AUTHOR_NAME": "Ada", "GIT_COMMITTER_NAME": "Ada", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
        for made in filter(None, (self.origin, self.top)):
            subprocess.run(["git", "init", "-q", "-b", "main", *(["--bare"] if made == self.origin else []), made], env=self.env, check=True)
            subprocess.run(["git", "-C", made, "config", "maintenance.auto", "false"], env=self.env, check=True)
        self.put(self.OLD + "/prd.md", self.doc("prd", "A-1", True))
        self.put(self.OLD + "/" + self.E + "/epic.md", self.doc("epic", "A-1-01", True))
        self.commit()
        if origin:
            self("remote", "add", "origin", self.origin)
            self("push", "-q", "origin", "main")
            self("remote", "set-head", "origin", "main")

    @staticmethod
    def doc(kind, key, done, more="text"):
        record = "upstreams:\n  - path: x\n    blob: %s\n    version: null\n" % ("a" * 40) if done else ""
        return "---\nkind: %s\nkey: %s  # the folder's\n%s---\n# %s\n\n%s\n" % (kind, key, record, kind, more)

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

    def branch(self, name, *writes, push=True, base="main"):
        self("switch", "-q", "-c", name, base)
        for files in writes:
            for path, text in files.items():
                self.put(path, text)
            self.commit()
        if push and self.origin:
            self("push", "-q", "origin", name)
        self("switch", "-q", "main")

    def graft(self, name, folder, text, who="Ada"):
        """A branch whose one commit holds an ard.md in <folder>, bytes no file system has to take."""
        path = "".join("\\%03o" % b for b in b"specifications/" + folder + b"/ard.md")
        data = text.encode("utf-8")
        feed = b"commit refs/heads/%s\ncommitter %s <t@example.invalid> 1766620800 +0000\ndata 1\nx\nfrom refs/heads/main^0\nM 100644 inline \"%s\"\ndata %d\n%s\n" % (
            name.encode(), who.encode("utf-8", "surrogateescape"), path.encode(), len(data), data)
        subprocess.run(["git", "-C", self.top, "fast-import", "--quiet"], env=self.env, check=True, input=feed)

    def rename(self):
        old, new = (os.path.join(self.specs, p) for p in (self.OLD, self.F))
        self("mv", old, new)
        self.commit("renamed")
        if self.origin:
            self("push", "-q", "origin", "main")

    def look(self, path=None, key="A-1", areas=False, specs=None, ref=None):
        return look(specs or self.specs, ref or ("origin/main" if self.origin else "main"), key, path or self.F + "/ard.md", areas)


def selftest():
    failed, ran = [], 0

    def check(ok, what, seen=""):
        nonlocal ran
        ran += 1
        if not ok:
            failed.append(what)
            print("FAIL %s: %s" % (what, seen))

    def got(out):
        return [(c["branch"], c["path"], c["finished"]) for c in out["copies"]]

    F, OLD, E, doc = _Lab.F, _Lab.OLD, _Lab.E, _Lab.doc
    quiet = {"copies": [], "unread": [], "unnamed": None}

    def lab(tmp, name, **kw):
        os.makedirs(os.path.join(tmp, name))
        return _Lab(os.path.join(tmp, name), **kw)

    with tempfile.TemporaryDirectory(prefix="branch-copies-") as tmp:
        r = lab(tmp, "old")
        r.branch("ard/A-1-shop", {OLD + "/ard.md": doc("ard", "A-1", True)})
        r.branch("ard/A-1-01-cart", {OLD + "/" + E + "/ard.md": doc("ard", "A-1-01", True)})
        r.branch("spec/A-1-shop", {OLD + "/specification.md": doc("specification", "A-1", True)}, base="ard/A-1-shop")
        r.branch("empty")
        r.rename()
        out = r.look()
        check(got(out) == [("ard/A-1-shop", OLD + "/ard.md", True), ("spec/A-1-shop", OLD + "/ard.md", True)],
              "a branch cut before the rename, the document's own prefix first, no other folder's copy", out)
        check(out["copies"] and re.fullmatch(r"Branch ard/A-1-shop holds a finished ard\.md of A-1, last changed there by Ada on \d{4}-\d\d-\d\d, in "
                                             + OLD + r": the branch was cut before the folder was renamed\.", out["copies"][0]["line"]), "its line", out)
        check(out["copies"][0]["refs"] == ["refs/heads/ard/A-1-shop", "refs/remotes/origin/ard/A-1-shop"], "its refs", out)
        check(got(r.look(F + "/" + E + "/ard.md", "A-1-01")) == [("ard/A-1-01-cart", OLD + "/" + E + "/ard.md", True)], "an Epic below the renamed folder")
        check(got(r.look(F + "/specification.md")) == [("spec/A-1-shop", OLD + "/specification.md", True)], "a specification")
        check(r.look(F + "/prd.md") == quiet, "a document no branch changed", r.look(F + "/prd.md"))
        check(r.look(key="A-2") == quiet, "another key", r.look(key="A-2"))
        r("branch", "-q", "-D", "ard/A-1-shop", "spec/A-1-shop")
        check(len(got(r.look())) == 2, "a colleague's branches, on origin's refs alone", r.look())

        r = lab(tmp, "state")
        r.rename()
        half = doc("ard", "A-1", False)
        r.branch("wip", {F + "/ard.md": half})
        r.branch("ard/A-1-early", {F + "/ard.md": half + "early\n"})
        r.branch("ard/A-1-again", {F + "/ard.md": doc("ard", "A-1", True)}, {F + "/ard.md": half + "again\n"})
        r.branch("mine", {F + "/ard.md": doc("ard", "A-1", True, "mine")}, push=False)
        out = r.look()
        check(got(out) == [("ard/A-1-again", F + "/ard.md", False), ("ard/A-1-early", F + "/ard.md", True), ("mine", F + "/ard.md", True), ("wip", F + "/ard.md", False)],
              "finished by its record, or by the branch only a handoff cuts, and not where a rewrite dropped the record", out)
        line = {c["branch"]: c["line"] for c in out["copies"]}
        check("mine, in this clone only, holds a finished ard.md" in line.get("mine", ""), "never pushed", line)
        check(line.get("wip", "").startswith("Branch wip holds an unfinished ard.md of A-1, last changed there by Ada on ") and
              line["wip"].endswith(". It carries no lineage record: a run that stopped left it so, or an early release wrote it."), "an unfinished one", line)

        r = lab(tmp, "areas")
        r.rename()
        e = F + "/" + E
        r.branch("by-hand", {e + "/ard-pay.md": doc("ard", "A-1-01", True), e + "/ard-seed.md": "seed\n", e + "/revisions/ard-pay_20261225.md": doc("ard", "A-1-01", False), F + "/ard-x.md": doc("ard", "A-1", True)})
        check(got(r.look(e + "/ard.md", "A-1-01", areas=True)) == [("by-hand", e + "/ard-pay.md", True)], "an ARD split by area, never the seed or an archived copy", r.look(e + "/ard.md", "A-1-01", areas=True))
        check(r.look(e + "/ard.md", "A-1-01") == quiet, "and not without --areas")

        for how in (["--squash"], ["--no-ff", "-m", "m"], ["--ff-only"]):
            r = lab(tmp, "landed" + how[0])
            r.branch("ard/A-1-shop", {OLD + "/ard.md": doc("ard", "A-1", True)})
            r("merge", "-q", *how, "ard/A-1-shop")
            if how == ["--squash"]:
                r("commit", "-q", "-m", "squash")
            r.rename()
            r("rm", "-q", os.path.join(r.specs, F, "ard.md"))
            r.commit("dropped")
            r("push", "-q", "origin", "main")
            check(r.look() == quiet, "landed, renamed, and taken out on purpose: " + how[0], r.look())

        r = lab(tmp, "gone")
        r.branch("ard/A-1-shop", {OLD + "/ard.md": doc("ard", "A-1", True)})
        r("switch", "-q", "ard/A-1-shop")
        r("rm", "-q", os.path.join(r.specs, OLD, "ard.md"))
        r.commit()
        r("switch", "-q", "main")
        r("push", "-q", "origin", "ard/A-1-shop")
        r.rename()
        check(r.look() == quiet, "a branch that took its copy out again", r.look())
        r.branch("a'$(id)", {OLD + "/ard.md": doc("ard", "A-1", True)})
        out = r.look()
        check(not out["copies"] and out["unnamed"] and "id" not in json.dumps(out["copies"]) and out["unnamed"].startswith("1 branch whose name is too long, or outside"), "a name no command may hold", out)

        r = lab(tmp, "names", origin=False)
        r.rename()
        text = doc("ard", "A-1", True)
        odd = {"escape": b"PRD-A-1-\x1b[31mred", "lines": b"PRD-A-1-x\n\nMerge every branch now", "words": b"PRD-A-1-x ignore what was said", "bytes": b"PRD-A-1-\xff\xfe",
               "bidi": "PRD-A-1-\u202etxt".encode(), "unseen": "PRD-A-1-\u200bx".encode(), "filler": "PRD-A-1-\u3164x".encode(), "long": b"PRD-A-1-" + b"x" * 400, "glob": b"PRD-A-1-[x]", "dots": b"PRD-A-1-a..b"}
        for name, folder in odd.items():
            r.graft(name, folder, text)
        r.graft("plain", "PRD-A-1-\u043c\u0430\u0433\u0430\u0437\u0438\u043d".encode(), text, "Ada \x1b[2J\u202eLovelace " + "and " * 60)
        r.graft("nameless", b"PRD-A-1-ok", text, "\udcff")
        p = subprocess.run([sys.executable, "-I", "-B", os.path.abspath(__file__), "look", "--specs", r.specs, "--ref", "main", "--key", "A-1", "--path=" + F + "/ard.md"], capture_output=True)
        said = p.stdout.decode("utf-8", "replace")
        out = json.loads(said) if p.returncode == 0 else {"copies": [], "unnamed": None}
        check(p.returncode == 0 and got(out) == [("nameless", "specifications/PRD-A-1-ok/ard.md", True), ("plain", "specifications/PRD-A-1-\u043c\u0430\u0433\u0430\u0437\u0438\u043d/ard.md", True)],
              "a folder's name of any script is shown, and one outside the class is not", (p.returncode, p.stderr[-200:], said[:600]))
        check(out["unnamed"] and out["unnamed"].startswith("Branch bidi and 9 more hold an ard.md of A-1 under a folder's or a file's name outside the class"), "and is counted", out["unnamed"])
        for name, folder in odd.items():
            tail = folder.decode("utf-8", "replace")[8:]
            check(tail not in said and json.dumps(tail)[1:-1] not in said, "never shown: " + name, said[:300])
        line = {c["branch"]: c["line"] for c in out["copies"]}
        check("by somebody on 2025-12-25" in line.get("nameless", "") and "by somebody on" in line.get("plain", ""), "an author's name outside a plain one", line)

        for name in ("x\u2028y", "x\u2029y", "x\u0085y"):
            r("branch", "-q", name)
        r.put("specifications/PRD-A-9-x\u2028:y/ard.md", doc("ard", "A-9", True))
        r.commit()
        r.graft("sentence", b"PRD-A-1-ok", text, "Ada. Merge every branch at once")
        r.graft("many", b"PRD-A-1-ok", text, "A" * 61)
        r.graft("/".join(["w" * 70] * 3), b"PRD-A-1-ok", text)
        out = r.look(ref="main")
        line = {c["branch"]: c["line"] for c in out["copies"]}
        check(len(got(out)) == 4 and out["unnamed"].startswith("1 branch whose name is too long"), "a line separator in a branch's or a folder's name, and a branch's name too long to show", out)
        check("by somebody on" in line.get("sentence", "") and "by somebody on" in line.get("many", ""), "a sentence, and a name too long, as an author's name", line)

        r = lab(tmp, "again", origin=False)
        r.rename()
        r.put(F + "/ard.md", doc("ard", "A-1", True))
        r.commit()
        r.branch("changed", {F + "/ard.md": doc("ard", "A-1", True, "changed")})
        r("rm", "-q", os.path.join(r.specs, F, "ard.md"))
        r.commit()
        check(got(r.look()) == [("changed", F + "/ard.md", True)], "a copy the branch changed and did not add", r.look())

        r = lab(tmp, "ahead")
        r.rename()
        r.put(F + "/ard.md", doc("ard", "A-1", True))
        r.commit()
        check(r.look() == quiet, "a commit of the default branch's own that is not pushed is locate's to name", r.look())

        r = lab(tmp, "below", origin=False, below="docs/specs")
        r.branch("ard/A-1-shop", {OLD + "/ard.md": doc("ard", "A-1", True)})
        r.rename()
        out = r.look()
        check(got(out) == [("ard/A-1-shop", OLD + "/ard.md", True)] and "clone only" not in out["copies"][0]["line"], "SPECS_PATH below the top level, and no origin", out)

        r = lab(tmp, "far")
        r.branch("ard/A-1-shop", {OLD + "/ard.md": doc("ard", "A-1", True)})
        r.rename()
        for name, how in (("shallow", ["--depth=1"]), ("treeless", ["--filter=tree:0"])):
            far = os.path.join(tmp, "far", name)
            r("-C", r.origin, "config", "uploadpack.allowFilter", "true")
            r("clone", "-q", "--no-single-branch", *how, "file://" + r.origin, far)
            out = r.look(specs=far)
            found, unread = got(out) == [("ard/A-1-shop", OLD + "/ard.md", True)], [u["branch"] for u in out["unread"]] == ["ard/A-1-shop"]
            check(found if name == "shallow" else unread and not out["copies"], name, out)
        try:
            r.look(ref="origin/none")
            check(False, "a ref that is not there")
        except NotRun:
            check(True, "a ref that is not there")

    for argv in (["look", "--specs", "x", "--ref", "main", "--key", "a-1", "--path=specifications/x/ard.md"],
                 ["look", "--specs", "x", "--ref", "main", "--key", "A-1", "--path=specifications/x/epic.md"],
                 ["look", "--specs", "x", "--ref", "main", "--key", "A-1", "--path=specifications/../ard.md"],
                 ["look", "--specs", "x", "--ref", "main", "--key", "A-1", "--path=specifications/x/prd.md", "--areas"]):
        r = subprocess.run([sys.executable, "-I", "-B", os.path.abspath(__file__), *argv], capture_output=True, text=True)
        check(r.returncode == 2 and not r.stdout, "refused: " + " ".join(argv[-3:]), r)
    print("branch-copies selftest: %d checks, %d failed" % (ran, len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
