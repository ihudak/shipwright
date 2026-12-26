#!/usr/bin/env python3
"""frame-pictures.py — the pictures of design frame sets, compared with what git holds, for /workflows-core:frames.

  frame-pictures.py look    --specs <root> --set=<folder> [--set=<folder> ...]
  frame-pictures.py declare --specs <root> --ref <ref> --out <file> --set=<folder> [--set=<folder> ...]
  frame-pictures.py --selftest

<folder> is a frame set's folder, relative to <root>. A picture is a regular file directly in it whose name ends in one of
the frame extensions of workflows-core's grounding-format section 6.2; a symbolic link is none.

look: what a listing of the sets does not show, before anything is described. Prints {"nested", "replaced", "committed"}.
- nested: {"set", "count"} of each set with pictures in folders inside it, which no index lists.
- replaced: {"set", "frame"} of each picture exported again since its row was written: its bytes are not those HEAD holds, and
  its row still reads as the committed index has it. A set whose index was never committed gives none, and neither does a
  picture above "limit" (declare), nor a file that opens as no image: no handoff carries it, so its row goes on describing
  the one everybody else has.
- committed: {"set", "frame"} of each picture HEAD holds as it stands, under a described row written before that: the commit
  that last changed the index holds other bytes. Git cannot tell whether the row was written again for it, so it is named and
  its row kept; so are words a person put back over a new description. A row that says the frame could not be read is none.
Both are null where git could not be read.

declare: what a handoff of the sets' indexes has to carry beside them, each set holding an index.md. Prints
{"offer", "indexes", "declared": {"count", "size"}, "sets": [{"set", "pictures", "declared", "size"}], "left_out", "gone", "behind", "limit"}
and writes the path of each declared picture into <file>, each ended by a NUL byte, over what it held.
- indexes: each set's index.md that <ref> does not hold as it stands. A file this checkout left as it was, that <ref> has
  changed since, is none: there is nothing of it to carry. One put back as <ref> has it, on a branch that changed it, is.
- declared: the pictures of which the same is true, less those left out; offer: whether there is one, or such an index.
- behind: whether <ref> has changed a file of the sets since this checkout left it.
- left_out: {"path", "why"} of each other picture <ref> does not hold as it stands. "earlier" is true where <ref> holds
  another picture under that name. "link": a symbolic link, or a folder on its way is one, since git keeps the link and not
  the picture. "ignored": git ignores it here, "rule" being the rule. "no-image": it opens as none of the frame formats, or
  its row says that the describer found it to be no image; it is not counted among the pictures either. "large": above
  "limit", "size" being its own. git keeps every version of a picture in every clone for good, and a hosting service
  refuses the whole push, the indexes with it, for one file above its own limit (100 MiB on github.com and gitlab.com). An
  export of one screen is far below 10 MiB, so the limit stands there.
- gone: the pictures HEAD holds in a set that somebody removed from its folder, and git still holds: never one that this
  checkout is merely behind on, or a sparse checkout left out.
A picture a filter driver covers, as git-lfs does, that git has not stored as it stands counts as not held.

Every git call is git-read.py's inert read, which runs no program the repository's configuration names, and none of git's
messages is printed. An accent in a name can be saved in two spellings: a path is printed as git here spells it (as_git), save
the set in nested, which is as it was given. A name is data: it goes to git as an argument or on stdin, and is printed inside
a JSON string, each character that does not print, a line break or a bidirectional control, as its escape, so that it can be
shown as it stands.
Exit 0: it ran, one JSON object on stdout. Exit 2: it could not run, or was called wrongly; stderr holds one line,
"frame-pictures: not run (<why>)", and nothing was written. Python standard library only, 3.11 or newer.
"""

import argparse
import importlib.util
import json
import os
import re
import shutil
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

FRAMES = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")
LIMIT = 10 * 1024 * 1024
INDEX = "index.md"
LITERAL = ("--literal-pathspecs", "-c", "core.precomposeunicode=false")
BATCH = 200  # paths in one hash-object call
OLD_LINK = re.compile(r"\A`?(?:[/~]|[A-Za-z]:[\\/])(?:\\.|[^|\\])*\|")  # a row's Linked from that names a path of somebody's machine
UNREAD = "| _could not be read: "  # how the last cell of a frame's row opens where its describer could not read it


class Stop(Exception):
    """It cannot run; str() says why, in one printable line."""


def _reads():
    """git-read.py, the family's inert read, loaded once."""
    name = "dw_git_read_for_frames"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), "git-read.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def size(count):
    if count < 1024 * 1024:
        return "%d KiB" % -(-count // 1024)
    return "%.1f MiB" % (count / (1024 * 1024))


def shown(found):
    """The JSON, with every character that prints as itself and every other as its escape."""
    return "".join(c if c.isprintable() or c == "\n" else json.dumps(c)[1:-1] for c in json.dumps(found, indent=1, ensure_ascii=False))


def is_frame(name):
    return name.lower().endswith(FRAMES)


def is_image(path):
    """Whether a file opens as one of the frame formats does, whatever its name says; an .svg is text that holds an <svg tag."""
    try:
        with open(path, "rb") as fh:
            head = fh.read(65536)
    except OSError:
        return True  # what cannot be read is not known to be none
    if head.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"GIF8")) or head[:4] + head[8:12] == b"RIFFWEBP":
        return True
    return b"<svg" in head.replace(b"\0", b"")


class Specs:
    """One specs repository, read by the inert read."""

    def __init__(self, root, sets):
        self.root = os.path.abspath(root)
        reads = _reads()
        try:
            self.read = reads.inert(self.root)
            self.prefix = os.fsdecode(self.git("rev-parse", "--show-prefix")).removesuffix("\n")
            self.sets = sets = self.as_git(sets)
            changed, _ = reads.changes(self.read, *("./" + s for s in sets), untracked="all")
        except (OSError, reads.NotRun):
            raise Stop("git could not read the state of --specs") from None
        # changes() spells a path from the work tree's top level; every other path here is relative to root
        self.changed = {p[len(self.prefix):] for _, paths in changed for p in paths if p.startswith(self.prefix)}
        self.head = self.tree("HEAD")
        self.ids = {}

    def git(self, *args, **kw):
        """What the read prints, as bytes; Stop where git does not answer."""
        r = self.answer(*args, **kw)
        if r.returncode:
            raise Stop("git %s did not answer in --specs" % args[0])
        return r.stdout

    def answer(self, *args, settings=LITERAL, **kw):
        try:
            return _reads().run(self.read, *args, settings=settings, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **kw)
        except OSError:
            raise Stop("git could not be run") from None

    def as_git(self, paths):
        """Each path as git here spells it, so that it equals the one git prints: session-branch.py's as_git, which says why,
        made by the inert read. On a Mac git composes the accents of a name it is given or finds, and the disk opens the file
        by either spelling; elsewhere, and for a path the index holds as given, that is the path as it was given."""
        asked, spelled = [p for p in dict.fromkeys(paths) if not p.isascii()], {}
        for at in range(0, len(asked), BATCH):
            some = asked[at:at + BATCH]
            said = os.fsdecode(self.git("check-attr", "-z", "filter", "--", *some, settings=())).split("\0")[0:-1:3]
            other = {p: q for p, q in zip(some, said) if p != q}
            held = os.fsdecode(self.git("ls-files", "-z", "--", *("./" + p for p in other))).split("\0")[:-1] if other else []
            spelled.update((p, q) for p, q in other.items() if not any((h + "/").startswith(p + "/") for h in held))
        return [spelled.get(p, p) for p in paths]

    def row(self, found, path):
        """A picture's row in what rows() found, or None: the one of its own name, or of the other spelling, unless this disk has
        another file under that, whose row it is then."""
        folder, name = os.path.split(path)
        alike = found.get(_row(name), {})
        if name in alike:
            return alike[name]
        at = {n: os.path.join(self.root, folder, n) for n in alike}
        return next((row for n, row in alike.items() if not os.path.lexists(at[n]) or _one(at[n], os.path.join(self.root, path))), None)

    def tree(self, commit):
        """{path: blob id} of the files directly in the sets at a commit, links left out; {} where it cannot be read."""
        r = self.answer("ls-tree", "-z", commit, "--", *("./%s/" % s for s in self.sets))
        held = {}
        for entry in os.fsdecode(r.stdout).split("\0") if r.returncode == 0 else ():
            kind, _, path = entry.partition("\t")
            if kind.startswith("100"):
                held[path] = kind.split()[2]
        return held

    def link(self, path):
        """The first name of path, from root down, that is a symbolic link, or None."""
        here = ""
        for name in path.split("/"):
            here = here + "/" + name if here else name
            if os.path.islink(os.path.join(self.root, here)):
                return here
        return None

    def learn(self, paths):
        """Fill self.ids: the id git would store each file under, as it stands; None where that cannot be told."""
        ask = []
        for path in paths:
            # a name git holds with its accents apart is listed composed on a Mac, as a new file
            if not {path, unicodedata.normalize("NFC", path)} & self.changed and path in self.head:
                self.ids[path] = self.head[path]  # git reads it as unchanged, whatever filter covers it
            else:
                ask.append(path)
        reads = _reads()
        try:
            covered = set(reads.filtered(self.read, ask))
        except (OSError, reads.NotRun):
            covered = set(ask)
        ask = [p for p in ask if p not in covered]
        self.ids.update(dict.fromkeys(covered))
        for at in range(0, len(ask), BATCH):
            some = ask[at:at + BATCH]
            r = self.answer("hash-object", "--", *("./" + p for p in some))
            found = r.stdout.decode("ascii", "replace").split()
            self.ids.update(zip(some, found) if r.returncode == 0 and len(found) == len(some) else dict.fromkeys(some))

    def pictures(self, folder):
        """(regular pictures, links with a picture's name) of a set, each by its path relative to root."""
        files, links = [], []
        try:
            with os.scandir(os.path.join(self.root, folder)) as entries:
                for e in entries:
                    if is_frame(e.name):
                        (links if e.is_symlink() else files if e.is_file(follow_symlinks=False) else []).append(folder + "/" + e.name)
        except OSError:
            raise Stop("a set's folder could not be listed") from None
        return sorted(self.as_git(files)), sorted(self.as_git(links))


def _row(path):
    """What rows() has a picture's row under: its name, composed, since the row can be written in the other spelling."""
    return unicodedata.normalize("NFC", os.path.basename(path))


def _one(a, b):
    """Whether two paths are one file on this disk: a Mac's finds a name under either spelling of its accents, another holds two."""
    try:
        return os.path.samestat(os.lstat(a), os.lstat(b))
    except OSError:
        return False


def rows(text):
    """{a frame's name, as _row has it: {the name as its row spells it: the rest of that row}} of an index, blanks folded, so that a
    table set out again reads the same, and an absolute path in Linked from read as the dash each writer now puts there
    (grounding-format section 6.2)."""
    found = {}
    for line in text.splitlines():
        m = re.match(r"\s*\|\s*(?:`(.+?)`|((?:\\.|[^|`\\])+?))\s*\|(.*)$", line)  # a hand-written name can have no backticks
        if m:
            name = (m.group(1) or m.group(2)).replace("\\|", "|").replace("<br>", "\n")
            found.setdefault(_row(name), {}).setdefault(name, OLD_LINK.sub("— |", " ".join(m.group(3).split())))
    return found


def described(specs, folder):
    """rows() of a set's index.md as it stands; {} where it cannot be read or is reached through a link."""
    index = folder + "/" + INDEX
    try:
        with open(os.path.join(specs.root, index), encoding="utf-8", errors="surrogateescape") as fh:
            return {} if specs.link(index) else rows(fh.read())
    except OSError:
        return {}


def nested(root, sets):
    """The sets with pictures below their own level; no link is followed."""
    found = []
    for folder in sets:
        top = os.path.join(root, folder)
        count = sum(is_frame(n) and not os.path.islink(os.path.join(at, n)) for at, _, names in os.walk(top) if at != top for n in names)
        if count and not os.path.islink(top):
            found.append({"set": folder, "count": count})
    return found


def replaced(specs):
    """(the pictures exported again since their rows were written, those committed again since)."""
    out, again = [], []
    for folder in specs.sets:
        index = folder + "/" + INDEX
        if specs.link(index):
            continue
        commit = specs.answer("log", "-1", "--format=%H", "HEAD", "--", "./" + index).stdout.decode("ascii", "replace").strip()
        if not commit:
            continue
        then = specs.tree(commit)
        if index not in then:
            continue
        blob = specs.answer("cat-file", "blob", then[index])
        now = described(specs, folder)
        before = rows(blob.stdout.decode("utf-8", "surrogateescape")) if blob.returncode == 0 else {}
        files = [p for p in specs.pictures(folder)[0] if p in specs.head and specs.row(now, p) is not None]
        files = [p for p in files if specs.row(now, p) == specs.row(before, p)]
        specs.learn(files)
        for path in files:
            name = os.path.basename(path)
            if specs.ids[path] != specs.head[path]:
                at = os.path.join(specs.root, path)
                if os.lstat(at).st_size <= LIMIT and is_image(at):
                    out.append({"set": folder, "frame": name})
            elif then.get(path, specs.ids[path]) != specs.ids[path] and UNREAD not in specs.row(now, path):
                again.append({"set": folder, "frame": name})
    return out, again


def look(root, sets):
    try:
        new, again = replaced(Specs(root, sets))
    except (Stop, OSError):  # a file that went away while it was read among them
        new = again = None
    return {"nested": nested(root, sets), "replaced": new, "committed": again}


def ignored(specs, paths):
    """{path: the rule that hides it} of the paths git ignores and does not track."""
    # by the clone's own setting: with composing off, git on a Mac lists a picture it tracks by its name on disk, as an untracked one
    listed = os.fsdecode(specs.git("ls-files", "--others", "--ignored", "--exclude-standard", "-z", "--", *("./" + s for s in specs.sets), settings=LITERAL[:1]))
    hidden = sorted(set(listed.split("\0")) & set(paths))
    found = dict.fromkeys(hidden, "")
    if hidden:
        # check-ignore refuses --literal-pathspecs, and reads the names on its stdin as names
        r = specs.answer("check-ignore", "-v", "-z", "--no-index", "--stdin", settings=LITERAL[1:],
                         input=b"".join(os.fsencode("./" + p) + b"\0" for p in hidden))
        fields = os.fsdecode(r.stdout).split("\0")
        for source, line, pattern, path in zip(fields[0::4], fields[1::4], fields[2::4], fields[3::4]):
            found[path.removeprefix("./")] = "%s:%s:%s" % (source, line, pattern)
    return found


def declare(specs, ref, out):
    held = specs.tree(ref)
    fork = specs.tree(specs.answer("merge-base", "HEAD", ref).stdout.decode("ascii", "replace").strip() or ref)

    def carried(path):
        """Whether a handoff has something of this file to carry to ref."""
        now, was, there = specs.ids.get(path), specs.head.get(path), (held.get(path), fork.get(path))
        if now is None:
            return True  # what git would store is not known
        return now not in there if now == was else now != there[0] or was not in there

    indexes, chosen, left, gone, each, no_image = [], [], [], [], [], set()
    for folder in specs.sets:
        index = folder + "/" + INDEX
        through = specs.link(folder)
        if through:  # git stores nothing below a link
            indexes.append(index)
            each.append((folder, 0, []))
            left.append({"path": through, "why": "link"})
            continue
        files, links = specs.pictures(folder)
        specs.learn(files + ([index] if os.path.isfile(os.path.join(specs.root, index)) else []))
        if specs.link(index) or carried(index):
            indexes.append(index)
        left += [{"path": p, "why": "link"} for p in links]
        gone += sorted(p for p in specs.head if os.path.dirname(p) == folder and is_frame(p) and p in specs.changed
                       and (p in held or p not in fork) and not os.path.lexists(os.path.join(specs.root, p)))
        said = described(specs, folder)
        none = {p for p in files if UNREAD + "not_an_image" in (specs.row(said, p) or "") or not is_image(os.path.join(specs.root, p))}
        no_image |= none
        each.append((folder, len(files) - len(none), [p for p in files if carried(p)]))
    hidden = ignored(specs, [p for _, _, wanted in each for p in wanted])
    sets, total = [], 0
    for folder, count, wanted in each:
        mine = carried = 0
        for path in wanted:
            try:
                weight = os.lstat(os.path.join(specs.root, path)).st_size
            except OSError:
                raise Stop("a picture went away while it was read") from None
            if path in hidden:
                left.append({"path": path, "why": "ignored", "rule": hidden[path]})
            elif path in no_image:
                left.append({"path": path, "why": "no-image"})
            elif weight > LIMIT:
                left.append({"path": path, "why": "large", "size": size(weight)})
            else:
                chosen.append(path)
                carried += 1
                mine += weight
        total += mine
        sets.append({"set": folder, "pictures": count, "declared": carried, "size": size(mine)})
    try:
        with open(out, "wb") as fh:
            fh.write(b"".join(os.fsencode(p) + b"\0" for p in chosen))
    except OSError:
        raise Stop("--out could not be written") from None
    once = [e | ({"earlier": True} if e["path"] in held else {}) for i, e in enumerate(left) if e not in left[:i]]
    return {"offer": bool(indexes or chosen), "indexes": indexes, "declared": {"count": len(chosen), "size": size(total)},
            "sets": sets, "left_out": once, "gone": gone, "limit": size(LIMIT),
            "behind": any(held.get(p) not in (fork.get(p), specs.head.get(p)) for p in {**held, **fork})}


class Parser(argparse.ArgumentParser):
    def error(self, message):
        """Python before 3.12 comes here for an argument that is missing, and would print a usage of its own beside our line."""
        raise argparse.ArgumentError(None, message)


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    try:
        p = Parser(add_help=False, allow_abbrev=False, exit_on_error=False)
        p.add_argument("what", choices=("look", "declare"))
        p.add_argument("--specs", required=True)
        p.add_argument("--set", required=True, action="append")
        p.add_argument("--ref")
        p.add_argument("--out")
        try:
            a, more = p.parse_known_args(argv)
        except (argparse.ArgumentError, SystemExit):
            raise Stop("usage: look --specs --set=, or declare --specs --ref --out --set=") from None
        if more or (a.what == "declare") != bool(a.ref and a.out) or (a.what == "look" and (a.ref or a.out)):
            raise Stop("usage: look --specs --set=, or declare --specs --ref --out --set=")
        sets = list(dict.fromkeys(s.rstrip("/") for s in a.set))
        if not a.specs or not os.path.isdir(a.specs):
            raise Stop("usage: --specs names no folder")
        if any(not s or s.startswith("/") or {"", ".", ".."} & set(s.split("/")) for s in sets):
            raise Stop("usage: a --set is a folder's path relative to --specs")
        if a.ref and a.ref.startswith("-"):
            raise Stop("usage: --ref is no ref")
        found = look(a.specs, sets) if a.what == "look" else declare(Specs(a.specs, sets), a.ref, a.out)
    except Stop as why:
        print("frame-pictures: not run (%s)" % why, file=sys.stderr)
        return 2
    print(shown(found))
    return 0


# --- the self-test ---------------------------------------------------------------------------

HEAD = "---\nkind: frame-set-index\n---\n\n| Frame | Linked from | What the frame shows |\n|---|---|---|\n"
F = "specifications/PRD-ACME-1-shop"
SET = F + "/design/checkout"


def selftest():
    failures, ran = [], [0]

    def check(what, got, want):
        ran[0] += 1
        if got != want:
            failures.append("%s: got %r, want %r" % (what, got, want))

    class World:
        """A specs repository with one frame set, two pictures and an index, none of it committed."""

        def __init__(self, tmp, name, under=""):
            self.top = os.path.join(tmp, name)
            self.root = os.path.join(self.top, under) if under else self.top
            os.makedirs(self.root)
            self.git("init", "-q", "-b", "main", self.top)
            for k, v in (("user.email", "t@example.invalid"), ("user.name", "t"), ("commit.gpgsign", "false"),
                         ("maintenance.auto", "false"), ("core.autocrlf", "false"), ("core.excludesFile", os.devnull)):
                self.git("-C", self.top, "config", k, v)
            self.put(F + "/prd.md", "x")
            self.commit("start")
            self.put(SET + "/a.png", "one")
            self.put(SET + "/b c'$(x).PNG", "two")
            self.index({"a.png": "A.", "b c'$(x).PNG": "B."})

        def git(self, *args):
            return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=CLEAN).stdout.decode()

        def put(self, rel, data):
            if is_frame(rel) and isinstance(data, str):
                data = b"GIF89a" + data.encode()  # what a picture opens with; bytes are written as they stand
            path = os.path.join(self.root, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(data if isinstance(data, bytes) else data.encode())

        def index(self, described, folder=SET):
            self.put(folder + "/" + INDEX, HEAD + "".join("| `%s` | — | %s |\n" % (k.replace("|", "\\|"), v) for k, v in described.items()))

        def commit(self, message, *paths):
            self.git("-C", self.root, "add", "-A", *(("--",) + paths if paths else ()))
            self.git("-C", self.root, "commit", "-q", "-m", message)

        def run(self, what, *more, sets=(SET,)):
            """(declare's JSON, the declared paths), one list of look's, or (exit code, stderr)."""
            out = self.top + ".out"
            if what == "declare" and not more:
                more = ("--ref", "main", "--out", out)
            r = subprocess.run([sys.executable, os.path.abspath(__file__), "declare" if what == "declare" else "look", "--specs", self.root, *more, *("--set=" + s for s in sets)],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=CLEAN, cwd="/")
            if r.returncode:
                return r.returncode, r.stderr.decode()
            if what != "declare":
                return json.loads(r.stdout).get(what)
            with open(out, "rb") as fh:
                return json.loads(r.stdout), [os.path.basename(p) for p in os.fsdecode(fh.read()).split("\0")[:-1]]

    CLEAN = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    CLEAN.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
    both = ["a.png", "b c'$(x).PNG"]
    with tempfile.TemporaryDirectory(prefix="frame-pictures-") as tmp:
        w = World(tmp, "new")
        got, names = w.run("declare")
        check("new pictures are declared", names, both)
        check("a new index is one the ref does not hold", got["indexes"], [SET + "/" + INDEX])
        check("the count and the size", (got["offer"], got["declared"]), (True, {"count": 2, "size": "1 KiB"}))
        check("each set", got["sets"], [{"set": SET, "pictures": 2, "declared": 2, "size": "1 KiB"}])
        check("a set never committed has nothing replaced", w.run("replaced"), [])
        check("a set with no folder in it has nothing nested", w.run("nested"), [])
        w.put(SET + "/Mobile/Home.png", "n")
        w.put(SET + "/Mobile/deep/Cart.JPG", "n")
        w.put(SET + "/Mobile/notes.txt", "n")
        os.symlink("../a.png", os.path.join(w.root, SET, "Mobile", "l.png"))
        os.symlink(tmp, os.path.join(w.root, SET, "away"))
        check("pictures in folders inside a set are counted, no link followed", w.run("nested"), [{"set": SET, "count": 2}])
        check("and none of them is declared", w.run("declare")[1], both)
        shutil.rmtree(os.path.join(w.root, SET, "Mobile"))
        os.remove(os.path.join(w.root, SET, "away"))
        w.git("-C", w.root, "add", "-A")
        check("staged pictures are declared", w.run("declare")[1], both)
        w.git("-C", w.root, "switch", "-q", "-c", "frames/x")
        w.commit("on a branch")
        check("pictures on a branch alone are declared", w.run("declare")[1], both)
        w.git("-C", w.root, "switch", "-q", "main")
        w.git("-C", w.root, "merge", "-q", "--no-ff", "-m", "m", "frames/x")
        got, names = w.run("declare")
        check("merged and unchanged, nothing is offered", (got["offer"], got["indexes"], names), (False, [], []))
        check("merged and unchanged, nothing is replaced", w.run("replaced"), [])
        w.put(SET + "/c.txt", "no picture")
        check("a file that is no picture is not counted", w.run("declare")[0]["sets"][0]["pictures"], 2)
        os.utime(os.path.join(w.root, SET, "a.png"), (1, 1))
        check("a touched picture is held", w.run("declare")[0]["offer"], False)

        w.put(SET + "/a.png", "three")
        got, names = w.run("declare")
        check("an exported-again picture is offered though its index matches", (got["offer"], got["indexes"], names), (True, [], ["a.png"]))
        check("an exported-again picture is replaced", w.run("replaced"), [{"set": SET, "frame": "a.png"}])
        w.commit("the picture alone", SET + "/a.png")
        check("one committed by hand is not replaced, but named", (w.run("replaced"), w.run("committed")), ([], [{"set": SET, "frame": "a.png"}]))
        w.index({"a.png": "Another.", both[1]: "B."})
        check("a row written since is no old description", (w.run("replaced"), w.run("committed")), ([], []))
        w.commit("its new row")
        check("nor once that row is committed", (w.run("replaced"), w.run("committed")), ([], []))
        w.put(SET + "/" + INDEX, HEAD + "| `a.png`   |  —  | Another.   |\n| `%s` | — | B. |\n" % both[1])
        w.put(SET + "/a.png", "four")
        check("a table set out again reads the same", w.run("replaced"), [{"set": SET, "frame": "a.png"}])
        os.remove(os.path.join(w.root, SET, "a.png"))
        got, names = w.run("declare")
        check("a picture that is gone is named, not declared", (got["gone"], names), ([SET + "/a.png"], []))
        check("a picture that is gone is not replaced", (w.run("replaced"), w.run("committed")), ([], []))

        # an accent in a folder's and in a picture's name, saved as one character or as a sign of its own, as the Finder does:
        # git on a Mac composes both names, and the row can be written either way
        for disk, typed in (("NFC", "NFD"), ("NFD", "NFC")):
            place = unicodedata.normalize(disk, "specifications/PRD-ACME-2-ausl\u00f6sung/design/men\u00fc")
            one, two = (unicodedata.normalize(disk, n) for n in ("\u00dcbersicht.png", "Gr\u00f6\u00dfe.png"))

            def said(what):
                """What a run gives, each name in it composed."""
                return json.loads(unicodedata.normalize("NFC", json.dumps(w.run(what, sets=(place,)), ensure_ascii=False)))
            folder, first = unicodedata.normalize("NFC", place), unicodedata.normalize("NFC", one)
            w = World(tmp, "accent-" + disk)
            w.put(place + "/" + one, "one")
            w.index({unicodedata.normalize(typed, one): "A."}, place)
            check("a picture spelled %s is declared" % disk, said("declare")[1], [first])
            w.commit("merged")
            got, names = said("declare")
            check("one spelled %s, merged and unchanged: nothing is offered" % disk, (got["offer"], got["indexes"], names, got["left_out"], got["gone"]), (False, [], [], [], []))
            w.put(place + "/" + one, "three")
            check("one spelled %s, exported again, is replaced" % disk, said("replaced"), [{"set": folder, "frame": first}])
            got, names = said("declare")
            check("and offered, its index not", (got["offer"], got["indexes"], names), (True, [], [first]))
            w.commit("the picture alone")
            check("one spelled %s, committed by hand, is named" % disk, (said("replaced"), said("committed")), ([], [{"set": folder, "frame": first}]))
            w.put(".git/info/exclude", "Gr*.png\n")
            w.put(place + "/" + two, "two")
            check("one spelled %s that git ignores is left out" % disk, [(e["path"], e["why"], e.get("rule")) for e in said("declare")[0]["left_out"]],
                  [(folder + "/" + unicodedata.normalize("NFC", two), "ignored", ".git/info/exclude:1:Gr*.png")])
            os.remove(os.path.join(w.root, place, one))
            check("one spelled %s that is gone is named" % disk, said("declare")[0]["gone"], [folder + "/" + first])
        w = World(tmp, "accent-linux")
        w.put(place + "/" + one, "one")
        w.index({one: "A."}, place)
        w.git("-C", w.root, "-c", "core.precomposeunicode=false", "add", "-A")
        w.git("-C", w.root, "commit", "-q", "-m", "from another system")
        check("two signs in git too, as a commit made on Linux can have them: nothing is offered", said("declare")[0]["offer"], False)
        w.put(place + "/" + one, "three")
        check("and one exported again is replaced", said("replaced"), [{"set": folder, "frame": first}])

        # where the disk holds two files under the two spellings, as Linux does and a Mac never, they are two pictures
        for old, new in (("NFC", "NFD"), ("NFD", "NFC")):
            one, two = (unicodedata.normalize(form, "\u00dcbersicht.png") for form in (old, new))
            w = World(tmp, "twins-" + old)
            w.git("-C", w.top, "config", "core.precomposeunicode", "false")
            w.put(SET + "/" + one, "one")
            w.index({one: "A."})
            w.commit("merged")
            if os.path.exists(os.path.join(w.root, SET, two)):
                break
            os.rename(os.path.join(w.root, SET, one), os.path.join(w.root, SET, two))
            got, names = w.run("declare")
            check("one spelled %s, and another in its place: the old one is gone, the new one offered" % old, (got["gone"], names), ([SET + "/" + one], [two]))
            w.put(SET + "/" + one, "one")
            got, names = w.run("declare")
            check("one spelled %s, and another beside it, which alone is offered" % old, (got["gone"], names), ([], [two]))
            w.index({one: "A.", two: "B."})
            w.commit("both")
            w.put(SET + "/" + two, "three")
            check("the second one exported again", w.run("replaced"), [{"set": SET, "frame": two}])
            w.index({one: "A.", two: "B, described again."})
            check("and described again: each has a row of its own", w.run("replaced"), [])
            os.remove(os.path.join(w.root, SET, one))
            check("and where the first one is gone and its row is not", w.run("replaced"), [])
            w.put(SET + "/" + one, "one")
            w.index({one: "A."})
            w.commit("the second one with no row")
            w.put(SET + "/" + two, "four")
            check("a second one that has no row does not take the first one's", w.run("replaced"), [])

        # a row a person corrected, a new export, and their words put back in the pull request that carried it
        w = World(tmp, "words")
        w.index({"a.png": "A person's words.", both[1]: "B."})
        w.commit("merged")
        w.git("-C", w.root, "switch", "-q", "-c", "frames/y")
        w.put(SET + "/a.png", "new export")
        check("a corrected row's picture exported again is replaced", w.run("replaced"), [{"set": SET, "frame": "a.png"}])
        w.index({"a.png": "The run's words.", both[1]: "B."})
        w.commit("the handoff")
        w.index({"a.png": "A person's words.", both[1]: "B."})
        w.commit("put back")
        w.git("-C", w.root, "switch", "-q", "main")
        w.git("-C", w.root, "merge", "-q", "--no-ff", "-m", "m", "frames/y")
        check("words put back stay, the frame named", (w.run("replaced"), w.run("committed")), ([], [{"set": SET, "frame": "a.png"}]))

        # an index written by workflows-core 1.7.0 or older, its paths of a machine now written as dashes, not yet committed
        w = World(tmp, "paths")
        old = HEAD + "| `a.png` | `/home/me/notes/a \\| b.md` | A. |\n| `%s` | C:\\Users\\me\\b.md | B. |\n" % both[1]
        w.put(SET + "/" + INDEX, old)
        w.commit("merged")
        w.put(SET + "/a.png", "new export")
        check("a row that names a path of a machine is read", w.run("replaced"), [{"set": SET, "frame": "a.png"}])
        w.index({"a.png": "A.", both[1]: "B."})
        check("and is the same row once a dash stands there", w.run("replaced"), [{"set": SET, "frame": "a.png"}])
        w.put(SET + "/" + INDEX, old.replace("/home/me/notes/", "attachments/"))
        check("another link there is another row", w.run("replaced"), [])

        unread = "_could not be read: unreadable_"
        w = World(tmp, "unread")
        w.index({"a.png": unread, both[1]: "B."})
        w.commit("merged")
        w.put(SET + "/a.png", "still unreadable")
        check("an unreadable frame exported again is tried again", w.run("replaced"), [{"set": SET, "frame": "a.png"}])
        w.commit("the handoff")
        check("and once committed it is not, its row's remedy being its own", (w.run("replaced"), w.run("committed")), ([], []))

        w = World(tmp, "older")
        w.commit("the index alone", SET + "/" + INDEX)
        w.commit("the pictures by hand")
        check("a set indexed by an older version, untouched", (w.run("replaced"), w.run("committed")), ([], []))
        w.put(SET + "/a.png", "new export")
        check("and its next export is noticed", w.run("replaced"), [{"set": SET, "frame": "a.png"}])
        w.commit("the handoff")
        check("once", (w.run("replaced"), w.run("committed")), ([], []))

        w = World(tmp, "plain")
        w.put(SET + "/" + INDEX, HEAD + "| a.png | — | Hand written. |\n|b c'$(x).PNG|—|Another.|\n")
        w.commit("merged")
        w.put(SET + "/a.png", "new export")
        w.put(SET + "/" + both[1], "new export")
        check("a hand-written row without backticks is read", w.run("replaced"), [{"set": SET, "frame": n} for n in both])

        w = World(tmp, "false")
        w.put(SET + "/notapic.png", "text")
        w.index({"a.png": "A.", both[1]: "B.", "notapic.png": "_could not be read: not_an_image_"})
        got, names = w.run("declare")
        check("a file found to be no image is not declared", (names, got["left_out"]), (both, [{"path": SET + "/notapic.png", "why": "no-image"}]))
        check("nor counted", (got["declared"]["count"], got["sets"][0]["pictures"]), (2, 2))
        w.put(SET + "/notapic.png", b"text")
        w.index({"a.png": "A.", both[1]: "B.", "notapic.png": "_no description on record_"})
        got, names = w.run("declare")
        check("nor is one no describer looked at, that opens as no image", (names, got["left_out"], got["sets"][0]["pictures"]),
              (both, [{"path": SET + "/notapic.png", "why": "no-image"}], 2))
        os.remove(os.path.join(w.root, SET, "notapic.png"))
        w.index({"a.png": "A.", both[1]: "B."})
        w.commit("merged")
        w.put(SET + "/a.png", b"text")
        check("a picture overwritten by text leaves its row alone", (w.run("replaced"), w.run("committed")), ([], []))
        check("and is left out, the ref keeping the earlier one", w.run("declare")[0]["left_out"], [{"path": SET + "/a.png", "why": "no-image", "earlier": True}])

        # a checkout behind main: a colleague merged a new picture, a newer one and their index
        w = World(tmp, "behind")
        w.commit("merged")
        w.git("-C", w.root, "branch", "mine")
        w.put(SET + "/a.png", "a colleague's")
        w.put(SET + "/c.png", "a colleague's")
        w.index({"a.png": "A.", both[1]: "B.", "c.png": "C."})
        w.commit("a colleague's")
        w.git("-C", w.root, "switch", "-q", "mine")
        got, names = w.run("declare")
        check("a checkout behind that changed nothing carries nothing", (got["offer"], got["indexes"], names, got.get("behind")), (False, [], [], True))
        check("and no colleague's picture is gone", got["gone"], [])
        w.put(SET + "/d.png", "mine")
        got, names = w.run("declare")
        check("one that dropped a picture in carries that one", (names, got["declared"]["count"], got["gone"]), (["d.png"], 1, []))
        w.put(SET + "/c.png", "a colleague's")
        check("a copy of what the ref holds is not carried", w.run("declare")[1], ["d.png"])
        os.remove(os.path.join(w.root, SET, both[1]))
        check("a picture removed here is named still", w.run("declare")[0]["gone"], [SET + "/" + both[1]])

        w = World(tmp, "branch")
        w.commit("merged")
        w.git("-C", w.root, "switch", "-q", "-c", "frames/z")
        w.put(SET + "/a.png", "new export")
        w.put(SET + "/e.png", "new")
        w.commit("the handoff")
        check("up to date, no ref is ahead", w.run("declare")[0].get("behind"), False)
        w.put(SET + "/a.png", "one")
        os.remove(os.path.join(w.root, SET, "e.png"))
        got, names = w.run("declare")
        check("a picture put back as the ref has it is carried to the branch that changed it", names, ["a.png"])
        check("and one the branch alone holds is named when it is gone", got["gone"], [SET + "/e.png"])
        w.git("-C", w.root, "update-index", "--skip-worktree", SET + "/" + both[1])
        os.remove(os.path.join(w.root, SET, both[1]))
        check("a picture a sparse checkout leaves out is not gone", w.run("declare")[0]["gone"], [SET + "/e.png"])

        w = World(tmp, "left")
        w.put(".gitignore", "*.gif\n")
        w.put(SET + "/i.gif", "i")
        w.put(SET + "/big.png", b"GIF89a".ljust(LIMIT + 1, b"\0"))
        w.put(SET + "/edge.png", b"GIF89a".ljust(LIMIT, b"\0"))
        os.symlink("a.png", os.path.join(w.root, SET, "l.png"))
        got, names = w.run("declare")
        check("ignored, large and linked pictures are left out", names, sorted(both + ["edge.png"]))
        check("each with its reason", got["left_out"], [
            {"path": SET + "/l.png", "why": "link"}, {"path": SET + "/big.png", "why": "large", "size": "10.0 MiB"},
            {"path": SET + "/i.gif", "why": "ignored", "rule": ".gitignore:1:*.gif"}])
        check("the size of what is declared alone", got["declared"], {"count": 3, "size": "10.0 MiB"})
        w.git("-C", w.root, "add", "-f", SET + "/i.gif", SET + "/big.png")
        w.commit("forced")
        got, names = w.run("declare")
        check("what the ref holds is not left out", (got["offer"], [e["why"] for e in got["left_out"]]), (False, ["link"]))
        w.put(SET + "/i.gif", "j")
        check("an ignore rule does not hide a tracked picture", w.run("declare")[1], ["i.gif"])
        w.put(SET + "/a.png", b"GIF89a".ljust(LIMIT + 1, b"\0"))
        check("an export too large to hand off leaves its row alone", (w.run("replaced"), w.run("committed")), ([], []))
        check("and is said to have an earlier picture on the ref", [e for e in w.run("declare")[0]["left_out"] if e["why"] == "large"],
              [{"path": SET + "/a.png", "why": "large", "size": "10.0 MiB", "earlier": True}])
        w.put(SET + "/a.png", "smaller")
        check("until it is exported smaller", w.run("replaced"), [{"set": SET, "frame": "a.png"}])

        w = World(tmp, "squash")
        w.commit("merged")
        w.git("-C", w.root, "switch", "-q", "-c", "frames/s")
        w.put(SET + "/a.png", "new export")
        w.commit("the handoff")
        w.git("-C", w.root, "switch", "-q", "main")
        w.git("-C", w.root, "merge", "-q", "--squash", "frames/s")
        w.commit("squashed")
        w.git("-C", w.root, "switch", "-q", "frames/s")
        got = w.run("declare")[0]
        check("a branch merged by a squash has nothing to carry and is not behind", (got["offer"], got["behind"]), (False, False))

        w = World(tmp, "linked")
        os.rename(os.path.join(w.root, F, "design"), os.path.join(tmp, "elsewhere"))
        os.symlink(os.path.join(tmp, "elsewhere"), os.path.join(w.root, F, "design"))
        got, names = w.run("declare")
        check("nothing below a linked folder is declared", (names, got["left_out"]), ([], [{"path": F + "/design", "why": "link"}]))
        check("nor read for a replaced picture", w.run("replaced"), [])
        os.remove(os.path.join(w.root, F, "design"))
        os.makedirs(os.path.join(w.root, F, "design"))
        os.makedirs(os.path.join(tmp, "elsewhere", "checkout", "in"))
        with open(os.path.join(tmp, "elsewhere", "checkout", "in", "n.png"), "w", encoding="utf-8") as fh:
            fh.write("n")
        os.symlink(os.path.join(tmp, "elsewhere", "checkout"), os.path.join(w.root, SET))
        check("a set that is a link holds nothing", (w.run("nested"), w.run("replaced"), w.run("declare")[1]), ([], [], []))

        w = World(tmp, "below", under="specs")
        check("a specs tree below its repository's top", w.run("declare")[1], both)
        w.commit("all")
        check("and once merged there", w.run("declare")[0]["offer"], False)
        w.put(SET + "/a.png", "x")
        check("and an export there", (w.run("declare")[1], w.run("replaced")), (["a.png"], [{"set": SET, "frame": "a.png"}]))

        w = World(tmp, "filter")
        mark = os.path.join(tmp, "ran")
        w.put(".gitattributes", "*.png filter=f\n")
        w.commit("all")
        w.git("-C", w.root, "config", "filter.f.clean", "touch '%s'; cat" % mark)
        check("a stored picture a filter covers is held", w.run("declare")[0]["offer"], False)
        w.put(SET + "/a.png", "longer than it was")
        check("one written since counts as not held", (w.run("declare")[1], w.run("replaced")), (["a.png"], [{"set": SET, "frame": "a.png"}]))
        check("and the filter never ran", os.path.exists(mark), False)

        check("a letter prints as itself", shown({"a": "é\n\u202e"}), '{\n "a": "é\\n\\u202e"\n}')
        w = World(tmp, "names")
        odd = ["p|q.png", "line\nbreak.png", "é.png", "-n.png", os.fsdecode(b"\xff.png")]
        try:
            for n in odd:
                w.put(SET + "/" + n, b"GIF89a" + n.encode("utf-8", "surrogateescape"))
        except OSError:
            odd = odd[:4]  # a file system that takes UTF-8 names alone
        w.index({"p|q.png": "P."})
        check("any name is declared as it is", sorted(w.run("declare")[1]), sorted(both + odd))
        w.commit("all")
        w.put(SET + "/p|q.png", "again")
        check("a bar in a name is read back from its row", w.run("replaced"), [{"set": SET, "frame": "p|q.png"}])
        check("a ref that is not there holds nothing", w.run("declare", "--ref", "origin/main", "--out", w.top + ".out")[0]["declared"]["count"], len(both + odd))

        w.put(SET + "/\u202egnp.gif", b"GIF89a".ljust(LIMIT + 1, b"\0"))
        raw = subprocess.run([sys.executable, os.path.abspath(__file__), "declare", "--specs", w.root, "--ref", "main", "--out", w.top + ".out", "--set=" + SET],
                             stdout=subprocess.PIPE, env=CLEAN).stdout.decode()
        check("what does not print is escaped", ("\u202e" in raw, "\\u202egnp.gif" in raw), (False, True))

        two = F + "/design/cart"
        w = World(tmp, "two")
        w.put(two + "/a.png", "cart")
        w.index({"a.png": "C."}, two)
        got, names = w.run("declare", sets=(two, SET + "/"))
        check("two sets, in the order given", ([s["set"] for s in got["sets"]], names), ([two, SET], ["a.png"] + both))

        bare = os.path.join(tmp, "none")
        os.makedirs(os.path.join(bare, SET))
        w.root = bare
        code, said = w.run("declare", "--ref", "main", "--out", w.top + ".out")
        check("no repository is no answer", (code, said.startswith("frame-pictures: not run (git ")), (2, True))
        w.put(SET + "/Mobile/Home.png", "n")
        check("the nested pictures are counted without git", (w.run("nested"), w.run("replaced")), ([{"set": SET, "count": 1}], None))
        for name, args, sets in (("no ref", ("--out", "x"), (SET,)), ("a set above the root", (), ("../x",)), ("an absolute set", (), ("/x",)),
                                 ("a ref that is an option", ("--ref=-x", "--out", "x"), (SET,)), ("no set", (), ())):
            code, said = w.run("declare", *args, sets=sets)
            check("%s is a usage error" % name, (code, "usage" in said, said.count("\n")), (2, True, 1))
        seen = os.path.join(tmp, "seen")
        for what, data, want in (("png", b"\x89PNG\r\n\x1a\n...", True), ("jpeg", b"\xff\xd8\xff\xe0", True), ("gif", b"GIF87a", True), ("webp", b"RIFF\x24\0\0\0WEBPVP8 ", True),
                                 ("svg", b"<?xml version='1.0'?>\n<!-- x -->\n<svg xmlns=''>", True), ("a UTF-16 svg", "\ufeff<svg/>".encode("utf-16-le"), True),
                                 ("text", b"-----BEGIN", False), ("another RIFF file", b"RIFF\x24\0\0\0WAVEfmt ", False), ("nothing", b"", False)):
            with open(seen, "wb") as fh:
                fh.write(data)
            check("%s opens as %s" % (what, "an image" if want else "none"), is_image(seen), want)
        check("what cannot be read is not known to be none", is_image(os.path.join(tmp, "absent")), True)
    check("sizes", [size(n) for n in (0, 1, 1024, 1025, 1024 * 1024 - 1, 1024 * 1024, 24536678)],
          ["0 KiB", "1 KiB", "1 KiB", "2 KiB", "1024 KiB", "1.0 MiB", "23.4 MiB"])
    for line in failures:
        print("FAIL " + line)
    print("frame-pictures selftest: %d/%d passed" % (ran[0] - len(failures), ran[0]))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
