#!/usr/bin/env python3
"""frame-pictures.py — the pictures of design frame sets, compared with what git holds, for /workflows-core:frames.

  frame-pictures.py look    --specs <root> --set=<folder> [--set=<folder> ...]
  frame-pictures.py declare --specs <root> --ref <ref> --out <file> --set=<folder> [--set=<folder> ...]
  frame-pictures.py pending --specs <root> [--adopted <file>] --set=<folder> [--set=<folder> ...]
  frame-pictures.py index   --specs <root> --key <KEY> --by <command> [--adopted <file>] [--described <file> ...] --set=<folder>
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

pending: the pictures nobody has described yet. Prints {"total", "sets": [{"set", "count", "batches": [[<frame>, ...], ...]}]}:
each picture with no row, with a row that reads "_no description on record_", or exported again since its row was written
("replaced", above), in the order of a listing, cut into batches of at most 40, one for each describing agent. A set whose
index.md is reached through a link, or holds text and no table of frames, has "not_read", why, and no batch; the others go on.

index: writes one set's index.md by the steps of grounding-format section 6.2, whole or not at all, and prints {"set", "index",
"changed", "rows", "added", "described", "adopted", "preserved", "replaced", "waiting", "unreadable", "dropped", "links_cleared",
"notes_added", "notes_dropped", "not_read"}. A row that describes a picture stays as it stands; one that waits, or whose
picture was exported again, takes the description a <described> file gives; a picture with no row gets one; a row whose
picture is gone goes, and one that names no picture at all stays. It can be called after each few agents: what still waits is filled by a later call.
- <described>: an agent's return, {"status", "frames": [{"frame", "read", "description" | "reason"}], "notes": [{"frames",
  "note"}]}, with any text before and after that object passed over. One that holds none, or whose status is not OK, is named
  in not_read, and its pictures wait.
- <adopted>: {<set>: {<frame>: <description>}}, out of an index under another name; it fills only a row that waits, or none, and
  "adopted" lists the pictures it did that for.
- replaced: {"frame", "was", "now"}, was being the words the row held, null where it held none.
- waiting: the pictures left with "_no description on record_". unreadable: {"frame", "reason"} of those an agent opened and
  could not read, which no later run asks for again.
- dropped: {"frame", "was", "now_at"}, was as above, now_at naming up to three files of that name elsewhere in the folder that holds design/.
- The notes stand below the table, under NOTES, a line for each. One stays while every picture it names is in the set and
  none was exported again; one on the whole set, until every picture was. What a person wrote above or below the table stays as it is.
A set that holds no picture gets nothing written: {"set", "index": null}. An index.md that is a link, or that holds text and no
table, is left alone and is exit 2.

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

FRAMES = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")
LIMIT = 10 * 1024 * 1024
INDEX = "index.md"
LITERAL = ("--literal-pathspecs", "-c", "core.precomposeunicode=false")
BATCH = 200  # paths in one hash-object call
OLD_LINK = re.compile(r"\A`?(?:[/~]|[A-Za-z]:[\\/])(?:\\.|[^|\\])*\|")  # a row's Linked from that names a path of somebody's machine
UNREAD = "| _could not be read: "  # how the last cell of a frame's row opens where its describer could not read it
WAITS = "_no description on record_"  # the last cell of a frame nobody has looked at
DISPATCH = 40  # pictures one describing agent is handed
NOTES = "## Notes on the export"
WHOLE = "The whole set: "  # opens a note that names no frame
TOP = """---
kind: frame-set-index
key: %s
frame_set: %s
written_by: %s
---

# Frame set: %s

Every frame this set holds. The set accumulates across runs and across commands, so a row may well predate the run that last wrote this file. Each description is the describing agent's own account of what the frame shows — **context, not evidence**: what somebody drew, not what anything does.

| Frame | Linked from | What the frame shows |
|---|---|---|
"""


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
            name = m.group(1).replace("\\|", "|").replace("<br>", "\n") if m.group(1) else os.path.basename(named("|%s|" % m.group(2)) or "")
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


def listing(root, folder):
    """The pictures directly in a set, by name; no link is one."""
    try:
        with os.scandir(os.path.join(root, folder)) as entries:
            return sorted(e.name for e in entries if is_frame(e.name) and e.is_file(follow_symlinks=False))
    except OSError:
        raise Stop("a set's folder could not be listed") from None


def table(text):
    """(the text down to the line under the table's head, its rows, the text below them) of an index; Stop where it has none."""
    lines = text.splitlines(keepends=True)
    for at, line in enumerate(lines):
        if at and re.match(r"\s*\|(\s*:?-+:?\s*\|){3,}\s*\Z", line) and lines[at - 1].lstrip().startswith("|"):
            end = at + 1
            while end < len(lines) and lines[end].lstrip().startswith("|"):
                end += 1
            return "".join(lines[:at + 1]), [r.rstrip("\r\n") for r in lines[at + 1:end]], "".join(lines[end:])
    raise Stop("index.md of a set holds text and no table of frames; it was left as it is")


def cell(text):
    """A text as a table's cell holds it (section 6.2): a | as \\|, a line break as <br>, and nothing else changed."""
    return "<br>".join(line.strip() for line in str(text).strip().splitlines()).replace("|", "\\|")


def cells(row):
    """A row's cells, blanks at their ends left out; a | behind a backslash ends none."""
    return [c.strip() for c in re.split(r"(?<!\\)\|", re.sub(r"(?<!\\)\|\Z", "", row.strip()[1:]))]


def named(row):
    """The frame a row names, or None: as code, in bold, as a link or plain, however a person set it."""
    name = (cells(row) or [""])[0]
    while not is_frame(name):
        m = re.match(r"`(.+)`\Z|!?\[(.*)\]\((.+?)(?:\s+[\"'].*)?\)\Z|(\*\*|__|\*|_)(.+)\4\Z", name)
        if not m:
            break
        name = m.group(1) or m.group(5) or (m.group(2) if is_frame(m.group(2).strip("`*_")) else urllib.parse.unquote(m.group(3)))
    return name.replace("\\|", "|").replace("<br>", "\n") or None


def returned(path):
    """The JSON object an agent's return holds, whatever stands before and after it; Stop where it holds none."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        raise Stop("the file could not be read") from None
    at = text.find("{")
    while at >= 0:
        try:
            found = json.JSONDecoder().raw_decode(text, at)[0]
            if isinstance(found, dict):
                return found
        except ValueError:
            pass
        at = text.find("{", at + 1)
    raise Stop("it holds no JSON object")


def adoptions(path, folder):
    """{frame: description} that an index under another name gives this set."""
    if not path:
        return {}
    given = returned(path).get(folder)
    return {k: v for k, v in given.items() if isinstance(v, str) and v.strip()} if isinstance(given, dict) else {}


def exported_again(root, folder):
    """The set's pictures replaced() names; none where git does not answer."""
    try:
        return {f["frame"] for f in replaced(Specs(root, [folder]))[0]}
    except (Stop, OSError):
        return set()


def spelled(name, among):
    """The name in among that this one is, its accents spelled the one way or the other, or None."""
    if name in among:
        return name
    alike = [n for n in among if _row(n) == _row(name or "")]
    return alike[0] if len(alike) == 1 else None


def standing(root, folder):
    """(the text above the rows, the rows, the text below) of a set's index.md, or (None, [], "") where there is none."""
    index = os.path.join(root, folder, INDEX)
    if any(os.path.islink(os.path.join(root, *folder.split("/")[:n + 1])) for n in range(len(folder.split("/")))) or os.path.islink(index):
        raise Stop("a set, or its index.md, is reached through a link")
    try:
        with open(index, encoding="utf-8", errors="surrogateescape", newline="") as fh:
            text = fh.read()
    except FileNotFoundError:
        return None, [], ""
    except OSError:
        raise Stop("index.md of a set could not be read") from None
    return table(text) if text.strip() else (None, [], "")


def pending(root, sets, adopted):
    found = []
    for folder in sets:
        try:
            names, old = listing(root, folder), standing(root, folder)[1]
        except Stop as why:
            found.append({"set": folder, "count": 0, "batches": [], "not_read": str(why)})
            continue
        again, given = exported_again(root, folder), adoptions(adopted, folder)
        has = {spelled(named(r), names): (cells(r) + [""] * 3)[2] or WAITS for r in old}
        ask = [n for n in names if n in again or has.get(n, WAITS) == WAITS and not spelled(n, given)]
        found.append({"set": folder, "count": len(ask), "batches": [ask[i:i + DISPATCH] for i in range(0, len(ask), DISPATCH)]})
    return {"total": sum(s["count"] for s in found), "sets": found}


def elsewhere(root, folder, name):
    """Up to three files of this name in the folder that holds design/, outside the set."""
    found, top, own = [], os.path.dirname(os.path.dirname(folder)), os.path.join(root, folder)
    for at, dirs, names in os.walk(os.path.join(root, top)):
        dirs[:] = sorted(d for d in dirs if d != ".git" and os.path.join(at, d) != own)
        found += [os.path.relpath(os.path.join(at, n), root) for n in sorted(names) if _row(n) == _row(name)]
    return found[:3]


def write_index(root, folder, key, by, described_files, adopted):
    names = listing(root, folder)
    if not names:
        return {"set": folder, "index": None}
    above, old, below = standing(root, folder)
    again, given = exported_again(root, folder), adoptions(adopted, folder)
    said, noted, not_read = {}, [], []
    for path in described_files:
        try:
            back = returned(path)
            if back.get("status") != "OK" or not isinstance(back.get("frames"), list):
                raise Stop("its status is %s" % json.dumps(back.get("status")))
        except Stop as why:
            not_read.append({"file": path, "why": str(why)})
            continue
        for f in back["frames"]:
            name = spelled(f.get("frame"), names) if isinstance(f, dict) and isinstance(f.get("frame"), str) else None
            if name and f.get("read") is True and isinstance(f.get("description"), str) and f["description"].strip():
                said[name] = cell(f["description"])
            elif name and f.get("reason") in ("unreadable", "not_an_image"):
                said[name] = "_could not be read: %s_" % f["reason"]
        for n in back.get("notes") if isinstance(back.get("notes"), list) else ():
            if isinstance(n, dict) and isinstance(n.get("note"), str) and n["note"].strip():
                about = [spelled(f, names) for f in n.get("frames") or () if isinstance(f, str)]
                noted.append((", ".join("`%s`" % cell(f) for f in about if f), " ".join(n["note"].split())))
    out = {"set": folder, "index": folder + "/" + INDEX, "changed": False, "rows": 0, "added": [], "described": [], "adopted": [], "preserved": 0,
           "replaced": [], "waiting": [], "unreadable": [], "dropped": [], "links_cleared": 0, "notes_added": [], "notes_dropped": [], "not_read": not_read}
    made, seen = [], set()

    def new(name, waits=True):
        """The description a row takes now, and the note of it in what is printed."""
        text = said.get(name) or (cell(given[spelled(name, given)]) if waits and spelled(name, given) else WAITS)
        if text == WAITS:
            out["waiting"].append(name)
        elif text.startswith(UNREAD[2:]):
            out["unreadable"].append({"frame": name, "reason": text[len(UNREAD) - 2:-1]})
        else:
            out["described" if name in said else "adopted"].append(name)
        return text

    for row in old:
        its, name = cells(row), spelled(named(row), names)
        if name is None:
            if is_frame(named(row) or "") and (its[0].startswith("`") or not re.search(r"[\s,]", named(row))):
                held = (cells(row) + [""] * 3)[2]
                out["dropped"].append({"frame": named(row), "was": None if held in ("", WAITS) else held, "now_at": elsewhere(root, folder, named(row))})
            else:
                made.append(row)  # a line of a person's that names no one picture
            continue
        seen.add(name)
        its += ["—"] * (2 - len(its)) + [WAITS] * (3 - max(2, len(its)))
        its[2] = its[2] or WAITS
        cleared = OLD_LINK.match(its[1] + " |") is not None
        out["links_cleared"] += cleared
        its[1] = "—" if cleared else its[1]
        if name in again or its[2] == WAITS:
            was, its[2] = its[2], new(name, waits=name not in again)
            if name in again:
                out["replaced"].append({"frame": name, "was": None if was == WAITS else was, "now": its[2]})
            row = None
        else:
            out["preserved"] += 1
            if its[2].startswith(UNREAD[2:]):
                out["unreadable"].append({"frame": name, "reason": its[2][len(UNREAD) - 2:-1]})
        made.append(row if row is not None and not cleared else "| " + " | ".join(its) + " |")
    for name in names:
        if name not in seen:
            out["added"].append(name)
            made.append("| `%s` | — | %s |" % (cell(name), new(name)))
    out["rows"] = len(made)

    before_notes, _, after = below.partition(NOTES)
    lines, more, after = after.partition("\n## ")
    kept = []
    for line in (each.strip() for each in lines.splitlines() if each.strip()):
        about = re.findall(r"`([^`]+)`", line.partition("`: ")[0] + "`") if "`: " in line else []
        about = [spelled(n.replace("\\|", "|"), names) for n in about if is_frame(n)]
        old_set = line.startswith("- " + WHOLE) and again >= set(names)
        (out["notes_dropped"] if old_set or {None, *again} & set(about) else kept).append(line)
    for about, note in noted:
        line = "- %s: %s" % (about, note) if about else "- " + WHOLE + note
        if line not in kept:
            kept.append(line)
            out["notes_added"].append(line)
    if out["notes_added"] or out["notes_dropped"]:
        parts = [before_notes.strip("\r\n"), NOTES + "\n\n" + "\n".join(kept) if kept else "", ("## " + after).strip("\r\n") if more else ""]
        below = "".join("\n%s\n" % part for part in parts if part)

    own = os.path.basename(folder)
    top = TOP % (key, own, by, own) if above is None else re.sub(r"(?m)^(written_by:)[^\r\n]*", lambda m: m.group(1) + " " + by, above, count=1)
    text = top + "".join(r + "\n" for r in made) + below
    text = (re.sub(r"\r?\n", "\r\n", text) if "\r\n" in top else text).encode("utf-8", "surrogateescape")
    index = os.path.join(root, folder, INDEX)
    try:
        with open(index, "rb") as fh:
            before = fh.read()
    except OSError:
        before = None
    if text != before:
        try:
            fd, new_file = tempfile.mkstemp(dir=os.path.dirname(index), prefix=".index-")
            with os.fdopen(fd, "wb") as fh:
                fh.write(text)
            mask = os.umask(0)
            os.umask(mask)
            os.chmod(new_file, 0o666 & ~mask)
            os.replace(new_file, index)
        except OSError:
            raise Stop("index.md of a set could not be written") from None
        out["changed"] = True
    return out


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


USAGE = ("usage: look --specs --set=, declare --specs --ref --out --set=, pending --specs [--adopted] --set=, "
         "or index --specs --key --by [--adopted] [--described ...] --set=")


class Parser(argparse.ArgumentParser):
    def error(self, message):
        """Python before 3.12 comes here for an argument that is missing, and would print a usage of its own beside our line."""
        raise argparse.ArgumentError(None, message)


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    try:
        p = Parser(add_help=False, allow_abbrev=False, exit_on_error=False)
        p.add_argument("what", choices=("look", "declare", "pending", "index"))
        p.add_argument("--specs", required=True)
        p.add_argument("--set", required=True, action="append")
        p.add_argument("--ref")
        p.add_argument("--out")
        p.add_argument("--key")
        p.add_argument("--by")
        p.add_argument("--adopted")
        p.add_argument("--described", action="append")
        try:
            a, more = p.parse_known_args(argv)
        except (argparse.ArgumentError, SystemExit):
            raise Stop(USAGE) from None
        wants = {"look": ((), ()), "declare": (("ref", "out"), ()), "pending": ((), ("adopted",)), "index": (("key", "by"), ("adopted", "described"))}[a.what]
        if more or any(bool(getattr(a, k)) != (k in wants[0]) for k in ("ref", "out", "key", "by", "adopted", "described") if k not in wants[1]):
            raise Stop(USAGE)
        sets = list(dict.fromkeys(s.rstrip("/") for s in a.set))
        if not a.specs or not os.path.isdir(a.specs):
            raise Stop("usage: --specs names no folder")
        if any(not s or s.startswith("/") or {"", ".", ".."} & set(s.split("/")) for s in sets):
            raise Stop("usage: a --set is a folder's path relative to --specs")
        if a.ref and a.ref.startswith("-"):
            raise Stop("usage: --ref is no ref")
        if a.what == "index" and (len(sets) != 1 or not re.match(r"[A-Za-z0-9_.-]+\Z", a.key) or not re.match(r"/[a-z:-]+\Z", a.by)):
            raise Stop("usage: index takes one --set, a key, and the command that writes, as /frames")
        root = os.path.abspath(a.specs)
        if a.what == "look":
            found = look(a.specs, sets)
        elif a.what == "declare":
            found = declare(Specs(a.specs, sets), a.ref, a.out)
        elif a.what == "pending":
            found = pending(root, sets, a.adopted)
        else:
            found = write_index(root, sets[0], a.key, a.by, a.described or [], a.adopted)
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
        # pending and index: one set, described in two calls
        v = World(tmp, "described")

        def call(what, *more, sets=(SET,), root=None):
            r = subprocess.run([sys.executable, os.path.abspath(__file__), what, "--specs", root or v.root, *more, *("--set=" + s for s in sets)],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=CLEAN, cwd="/")
            return (r.returncode, r.stderr.decode()) if r.returncode else json.loads(r.stdout)

        def back(name, frames, notes=(), status="OK", around=("Here it is.\n```json\n", "\n```\nUntrusted-content notice: x {")):
            path = os.path.join(tmp, "returned-" + name)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(around[0] + json.dumps({"status": status, "frames": frames, "notes": list(notes)}, ensure_ascii=False) + around[1])
            return path

        def is_seen(name, words):
            return {"frame": name, "read": True, "description": words}

        def text(folder=SET):
            with open(os.path.join(v.root, folder, INDEX), encoding="utf-8", newline="") as fh:
                return fh.read()

        def write(*more, sets=(SET,)):
            return call("index", "--key", "ACME-1", "--by", "/frames", *more, sets=sets)

        big = F + "/design/big"
        for n in range(95):
            v.put(big + "/s%02d.png" % n, str(n))
        os.symlink("s00.png", os.path.join(v.root, big, "link.png"))
        got = call("pending", sets=(SET, big))
        check("a described set has nothing pending", got["sets"][0], {"set": SET, "count": 0, "batches": []})
        check("a set of 95 goes out in three", (got["total"], [len(b) for b in got["sets"][1]["batches"]], got["sets"][1]["batches"][2][-1]), (95, [40, 40, 15], "s94.png"))
        first = back("one", [is_seen("s00.png", "A tab bar: All | New.\nA & B &amp; C"), {"frame": "s01.png", "read": False, "reason": "unreadable"},
                             {"frame": "s02.png", "read": False, "reason": "missing"}, is_seen("other.png", "not in the set")],
                     [{"frames": ["s00.png", "s03.png"], "note": "look the\nsame"}, {"frames": [], "note": "two exports in one"}])
        got = write("--described", first, "--described", back("bad", [], status="FRAME_SET_MISSING"), "--described", os.path.join(tmp, "absent"), sets=(big,))
        check("a first call writes a whole index", (got["rows"], got["described"], len(got["waiting"]), got["unreadable"], len(got["not_read"])),
              (95, ["s00.png"], 93, [{"frame": "s01.png", "reason": "unreadable"}], 2))
        lines = text(big).splitlines()
        check("its key and its set", ("key: ACME-1" in lines, "frame_set: big" in lines, "written_by: /frames" in lines, "# Frame set: big" in lines), (True,) * 4)
        check("a cell holds a | and a break, and every other sign as it came", "| `s00.png` | — | A tab bar: All \\| New.<br>A & B &amp; C |" in lines, True)
        check("the notes stand below", lines[-4:], [NOTES, "", "- `s00.png`, `s03.png`: look the same", "- The whole set: two exports in one"])
        check("what waits is asked for again, what could not be read is not", [call("pending", sets=(big,))["total"], call("pending", sets=(big,))["sets"][0]["batches"][0][0]], [93, "s02.png"])
        v.put(big + "/" + INDEX, text(big).replace("written_by: /frames", "written_by: /idea").replace("two exports in one\n", "two exports in one\n\n## Mine\n\nKept.\n"))
        got = write("--described", back("two", [is_seen("s%02d.png" % n, "S%d." % n) for n in range(2, 95)]), sets=(big,))
        check("a second call fills the rest", (len(got["described"]), got["preserved"], got["added"], got["waiting"], got["notes_added"]), (93, 2, [], [], []))
        check("what a person wrote below stands, and the writer is named", ("## Mine\n\nKept.\n" in text(big), "written_by: /frames" in text(big)), (True, True))
        was = text(big)
        check("a third call changes nothing", (write(sets=(big,))["changed"], text(big) == was), (False, True))
        v.commit("indexes")
        os.remove(os.path.join(v.root, big, "s03.png"))
        v.put(F + "/attachments/s03.png", "3")
        v.put(big + "/s04.png", "again")
        check("a picture exported again is pending", call("pending", sets=(big,))["sets"][0]["batches"], [["s04.png"]])
        got = write("--described", back("three", [is_seen("s04.png", "Newer.")]), sets=(big,))
        check("its row is written afresh, the old words named", got["replaced"], [{"frame": "s04.png", "was": "S4.", "now": "Newer."}])
        check("a dropped row says where its picture went", got["dropped"], [{"frame": "s03.png", "was": "S3.", "now_at": [F + "/attachments/s03.png"]}])
        check("and a note on it goes", (got["notes_dropped"], "look the same" in text(big), "## Mine" in text(big)), (["- `s00.png`, `s03.png`: look the same"], False, True))
        with open(os.path.join(tmp, "adopted"), "w", encoding="utf-8") as fh:
            json.dump({SET: {"c.png": "From the manifest.", "a.png": "Not this."}}, fh)
        v.put(SET + "/c.png", "3")
        v.put(SET + "/" + INDEX, HEAD + "| `a.png` | `/home/x/idea.md` | A. |\n| b c'$(x).PNG | — | B.   |\n")
        check("an adopted row is not asked for", call("pending", "--adopted", os.path.join(tmp, "adopted"))["total"], 0)
        got = write("--adopted", os.path.join(tmp, "adopted"))
        check("rows a person set out stand, a path of a machine goes", (text().splitlines()[6:], got["links_cleared"], got["preserved"], got["adopted"]),
              (["| `a.png` | — | A. |", "| b c'$(x).PNG | — | B.   |", "| `c.png` | — | From the manifest. |"], 1, 2, ["c.png"]))
        v.put(SET + "/" + INDEX, text().replace("\n", "\r\n"))
        os.remove(os.path.join(v.root, SET, "c.png"))
        write()
        check("line ends stay as they were", (text().count("\r\n"), text().count("\n")), (8, 8))
        v.put(F + "/design/none/notes.txt", "x")
        check("a set with no picture gets no index", write(sets=(F + "/design/none",)), {"set": F + "/design/none", "index": None})
        v.put(F + "/design/prose/a.png", "x")
        v.put(F + "/design/prose/" + INDEX, "Some words.\n")
        got = write(sets=(F + "/design/prose",))
        check("an index without a table is left alone", (got[0], "no table" in got[1], text(F + "/design/prose")), (2, True, "Some words.\n"))
        v.put(F + "/design/hand/a.png", "1")
        v.put(F + "/design/hand/b.png", "2")
        v.put(F + "/design/hand/c.png", "3")
        hand = ["| a.png | — | No bar at the end", "| [B](./b.png \"B\") | — | By its link. |", "| All, a.png too | — | Exported in May. |", "| **c.png** | — | |"]
        v.put(F + "/design/hand/" + INDEX, HEAD + "\n".join(hand) + "\n\n" + NOTES + "\n\n- `Home / New`: my own words\n")
        got = call("pending", sets=(F + "/design/prose", F + "/design/hand", big))["sets"]
        check("one index without a table keeps no other set from being asked about", (got[0]["count"], "no table" in got[0]["not_read"], got[1]["batches"], "not_read" in got[1]),
              (0, True, [["c.png"]], False))
        got = write("--described", back("hand", [is_seen("c.png", "Seen.")], [{"frames": ["c.png"], "note": "small"}]), sets=(F + "/design/hand",))
        lines = text(F + "/design/hand").splitlines()
        check("no line a person wrote is written over", (lines[6:9], got["dropped"], got["notes_dropped"], lines[-2:]),
              (hand[:3], [], [], ["- `Home / New`: my own words", "- `c.png`: small"]))
        check("an empty description is one that waits", lines[9], "| **c.png** | — | Seen. |")
        v.commit("hand")
        v.put(F + "/design/hand/b.png", "20")
        check("a picture whose row is a link is seen to be exported again", call("pending", sets=(F + "/design/hand",))["sets"][0]["batches"], [["b.png"]])
        v.put(F + "/design/whole/a.png", "1")
        write("--described", back("whole", [is_seen("a.png", "A.")], [{"frames": [], "note": "two exports in one"}]), sets=(F + "/design/whole",))
        v.commit("whole")
        v.put(F + "/design/whole/a.png", "2")
        got = write("--described", back("whole2", [is_seen("a.png", "B.")]), sets=(F + "/design/whole",))
        check("a note on the whole set goes once all of it was exported again", (got["notes_dropped"], NOTES in text(F + "/design/whole")), (["- The whole set: two exports in one"], False))
        os.symlink("checkout", os.path.join(v.root, F, "design", "way"))
        check("no index is written through a link", write(sets=(F + "/design/way",))[0], 2)
        for more in (("--key", "A B", "--by", "/frames"), ("--key", "A-1"), ("--key", "A-1", "--by", "frames"), ("--key", "A-1", "--by", "/frames", "--ref", "x")):
            check("index with %r is a usage error" % (more,), call("index", *more)[0], 2)
        plain = os.path.join(tmp, "plain")
        os.makedirs(os.path.join(plain, "design", "set"))
        with open(os.path.join(plain, "design", "set", "a.png"), "wb") as fh:
            fh.write(b"GIF89a")
        got = call("index", "--key", "ACME-1", "--by", "/frames", sets=("design/set",), root=plain)
        check("a specs tree that is no repository gets its index", (got["rows"], got["waiting"]), (1, ["a.png"]))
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
