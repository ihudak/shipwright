#!/usr/bin/env python3
"""address.py -- what a program can settle of workflows-core:addressing, whose rules these are: which folder of the specs tree
an address names, where that folder stands in it, and what a folder's name may hold.

  address.py resolve  --specs "$SPECS_PATH" --command /<name> --arg='<address>' [--kind brd|prd|epic]
  address.py read-key --specs "$SPECS_PATH" --command /<name> --arg='<token>'
  address.py children --specs "$SPECS_PATH" --under='<folder>' [--ref '<ref>'] [--files]
  address.py key-summary --specs "$SPECS_PATH"
  address.py slug '<title>'...
  address.py class '<name>'...
  address.py --selftest

How a run calls them and what it does with the answer is the address skill's. The first three print one JSON object; the last
three print lines. Exit 0 where the call was answered, whatever the answer; 2 where it was not, with one line saying why; for
slug 1 where no title leaves anything; for class 1 where a name is outside the class, its place printed, and 2 with no name.

resolve and read-key. <address> is what the operator typed: a key, a folder's whole name, a key behind its folder's kind
prefix, or, for resolve alone, @<path>. In both objects:
  status   found, absent, ambiguous, invalid, misrooted or misnamed, the resolution record's (section 3.5); needs-tree, where
           there is no SPECS_PATH, or none that is a directory, to look in; key-disagrees, a folder whose name does not begin
           with the key it asserts (section 4); kind-mismatch, of --kind; and key, for read-key's token that reads as a key
  stop     null, or the whole text of a hard stop: where it is not null the run stops, whatever the status
  print    the lines to show, once a run
  key, prefix, token   the key read, the kind prefix read off the token, and the token as it can be shown
  again    null, or the call that resolves this address once more after the run's start may have moved the checkout: it knows
           what the token named and on which branch, and words section 1's stop where the folder is gone
resolve adds, on found: path, kind, legacy; level, the folder's place by section 4.1, container, prd or epic, null where
nothing places it, with carries, what the folder holds; parent, the unit folder above it; address, what a command printed for
this folder carries in its key's place; and for @<path> directory and tree, whether the path is a directory and whether it
lies in the tree. specs_git is misrooted beside that status.

children lists the folders, or with --files the files, right under a folder, in the checkout and, with --ref, at that ref of the
specs repository: those whose name is in the class, each folder with its carrier's kind and key and its level; in refused, each
other one by its position and its remedy, never by its name; in links, each symbolic link that stands for one, which nothing is
read through; and in there whether the folder is there at all. A path in it is below SPECS_PATH, or whole outside it.

specs-git.py loads this module for the same rules, and this one loads that script for specs-root-check, which needs git. The
lines are templates of specs_git_lines.py. Nothing here writes, fetches or asks. Python 3.9 or newer, standard library only.
"""
import argparse
import importlib.util
import json
import os
import re
import shlex
import stat
import sys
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

HERE = os.path.dirname(os.path.abspath(__file__))
SELFTEST_FILE = os.path.join(HERE, "..", "..", "..", "scripts", "selftests", "address_selftest.py")
KEY = re.compile(r"[A-Z][A-Z0-9_]*(-[0-9]+)+")  # section 1's grammar, its \d spelt [0-9], matched whole
KINDS = {"brd": "BRD", "prd": "PRD", "epic": "EPIC"}  # section 2: a carrier's kind:, and the prefix of a folder's name
# section 2's register of reserved subdirectory names, whole; the selftests hold it against that list
RESERVED = re.compile(r"\A(?:brd|grounding|interview|dev-workflows|design|attachments|revisions"
                      r"|bundle-[0-9]{8}|customer-sent-[0-9]{8}|Doc screenshots)\Z")
CREATES = {"/idea": "PRD", "/create-prd": "PRD", "/brd-intake": "BRD", "/brd-build": "BRD"}  # section 1: the commands that create the folder they do not find
FIELD = re.compile(r"(key|kind|parent)\s*:\s*(.*?)(\s#.*)?")  # section 4: a field, its value, a comment behind it
TREE = "specifications"


class NotRun(Exception):
    """The call was not answered: its one line."""


# ---- section 1 to 4: names, keys and carriers -----------------------------------------------------------------------------

def in_class(name):
    """Section 2's class of a folder's name, on <name>'s bytes read as UTF-8."""
    try:
        n = os.fsencode(name).decode("utf-8")
    except UnicodeError:
        return False
    return n != "" and ".." not in n and (n[0] == "_" or n[0].isalnum()) and all(
        c.isalnum() or c in "._@+-" or unicodedata.category(c).startswith("M") for c in n)


def reserved(name):
    """Whether <name> is one of section 2's reserved subdirectory names, or opens as a customer package's or as the folder of
    what was sent does, however it goes on: a copy a person renamed holds copies of documents, and no unit."""
    return RESERVED.match(name) is not None or name.startswith(("bundle-", "customer-sent-"))


def printable(text):
    """Section 3.4's printable value: UTF-8 with no control character, no U+2028 or U+2029 and no bidirectional control."""
    return not any(map(lines()._unprintable, text))


def fields(data):
    """key:, kind: and parent: off a document's bytes (section 4): UTF-8, a byte-order mark taken off and errors replaced; the
    first line, stripped, ---; then each field of the top level, at the start of its line, the quotes and a comment behind it
    taken off, the last of one written twice, up to the next --- line -- {} where none closes it."""
    lines, found = data.decode("utf-8-sig", "replace").split("\n"), {}
    if lines[0].strip() != "---":
        return {}
    for line in lines[1:]:
        if line.strip() == "---":
            return found
        field = FIELD.fullmatch(line.rstrip())
        if field:
            found[field[1]] = field[2].strip().strip("\"'")
    return {}


def fields_of(folder, rel):
    """fields() of the document <rel> of <folder>, {} where there is none there but through a symbolic link, which nothing here
    reads through; OSError where it is there and cannot be read, a FIFO or another file that is no regular one among them,
    opened without waiting on it."""
    at = folder
    for part in rel.split("/"):
        at = os.path.join(at, part)
        if os.path.islink(at):
            return {}
    try:
        fd = os.open(at, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
    except (FileNotFoundError, NotADirectoryError, IsADirectoryError):
        return {}
    with os.fdopen(fd, "rb") as fh:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError("not a regular file")
        first = fh.readline(4096)
        return fields(first + fh.read()) if first.decode("utf-8-sig", "replace").strip() == "---" else {}


def carrier(folder, lenient=False):
    """Section 4's carrier of <folder>, (kind, key): of its top-level files named in the class, in byte-wise order, the first
    that asserts a folder's kind and a key the grammar holds, else brd/brd-inventory.md; None where none does. OSError where the
    folder cannot be listed, or a file tried before the carrier cannot be read, since that one may be the carrier: with
    <lenient>, such a folder holds no file and such a file is passed over."""
    try:
        with os.scandir(folder) as entries:
            files = sorted((e.name for e in entries if e.is_file(follow_symlinks=False) and in_class(e.name)), key=os.fsencode)
    except OSError:
        if not lenient:
            raise
        files = []
    for name in files + ["brd/brd-inventory.md"]:
        try:
            f = fields_of(folder, name)
        except OSError:
            if not lenient:
                raise
            continue
        if f.get("kind") in KINDS and KEY.fullmatch(f.get("key", "")):
            return f["kind"], f["key"]
    return None


def prefix_of(name, key):
    """Section 4.1's prefix test: the kind token <name> begins with, <KIND>-<key>-, <key> the one its carrier asserts, so that
    nothing is parsed out of the name; None where it begins with none."""
    return next((k for k in KINDS.values() if key and name.startswith("%s-%s-" % (k, key))), None)


def survivors(walk, key, kind, read, unread=()):
    """resolve-key's filter (section 3.3, steps 1 and 2, and section 5's fallback) over <walk>, each folder of a tree as (path,
    name, depth): (kept, doubtful, legacy). <read> gives a folder's carrier, a tuple that opens with its kind and its key, None
    where it has none, or False where it could not be read, which its caller keeps in <unread>. The candidates are the names
    that hold -<key>-; only where none of them is kept, and none was unread, section 5's unprefixed <key>- and <key>_ names, the
    top level first and one level inside it only where the top level kept none, a folder with no carrier among them.
    Of those, one whose name goes on after the key with a number may as well be a longer key's: it is doubtful."""
    kept, doubtful = [], []

    def take(level):
        for rel, name, depth in walk:
            if not ("-%s-" % key in name if level is None else depth == level and re.match(re.escape(key) + "[-_]+.", name)):
                continue
            c = read(rel)
            if c is None and level is not None:
                (doubtful if re.match(re.escape(key) + "-[0-9]+([-_]|$)", name) else kept).append((rel, c))
            elif c and c[1] == key and (not kind or c[0] == kind):
                kept.append((rel, c))

    take(None)
    for level in (1, 2):
        if kept or unread:
            return kept, doubtful, level == 2
        take(level)
    return kept, doubtful, bool(kept)


def slug(title):
    """Section 2's slug of a title, "" where nothing is left of it."""
    s = ""
    for c in unicodedata.normalize("NFC", UNSEEN.sub("", title.lower())):
        kind = unicodedata.category(c)
        if c.isalpha() or c.isdecimal() or kind in ("Mn", "Mc") and s[-1:] not in ("", "-"):
            s += c
        elif kind not in ("Cf", "Me") and s[-1:] != "-":
            s += "-"
    s = s.strip("-")
    cut = s.encode()[:80].decode("utf-8", "ignore")
    whole = cut if s[len(cut):len(cut) + 1] in ("", "-") else cut.rpartition("-")[0]
    return (whole if len(whole.encode()) >= 40 else cut).strip("-")


UNSEEN = re.compile("[\u034f\u115f\u1160\u17b4\u17b5\u180b-\u180f\u2d7f\u3164\ufe00-\ufe0f\uffa0\U0001107f\U00013441\U00013442\U00016fe4\U0001bc9d\U000e0100-\U000e01ef]")


# ---- section 3: resolution ------------------------------------------------------------------------------------------------

def dirs(folder):
    """The names of <folder>'s directories, no symbolic link among them, in byte-wise order; OSError where it cannot be listed."""
    with os.scandir(folder) as entries:
        return sorted((e.name for e in entries if e.is_dir(follow_symlinks=False)), key=os.fsencode)


def there(path):
    """Whether <path> is there; OSError where that cannot be told, which is never an absence."""
    try:
        os.stat(path)
    except (FileNotFoundError, NotADirectoryError):
        return False
    return True


def outside(rel):
    return not all(in_class(c) for c in rel.split("/"))


def misnamed(base, rel, subjects, why):
    """The record of a folder nothing may be read under: the first on <rel>, a path below <base>, whose name is outside the
    class, else <rel>'s own, <why> then the reason; told by its place in one listing of the folder above it, never by its name."""
    comps = rel.split("/")
    d = next((i for i, c in enumerate(comps, 1) if not in_class(c)), None)
    why, d = ("name", d) if d else (why, len(comps))
    parent = "/".join(comps[:d - 1])
    try:
        n = dirs(os.path.join(base, parent) if parent else base).index(comps[d - 1]) + 1
    except (OSError, ValueError):
        n = None
    return {"status": "misnamed", "reason": why, "subject": subjects[0] if d == len(comps) else subjects[1],
            "parent": parent or ".", "entry": n, "depth": d}


def linked(base, rel, subjects):
    """The record of a folder reached through a symbolic link: the first name on <rel>, below <base>, that is one; None where
    none is."""
    comps = rel.split("/")
    for i in range(1, len(comps) + 1):
        if os.path.islink(os.path.join(base, *comps[:i])):
            if outside("/".join(comps[:i - 1]) or "x"):
                return misnamed(base, "/".join(comps[:i]), subjects, "name")
            name = comps[i - 1] if in_class(comps[i - 1]) else "<a name outside the class>"
            return {"status": "misnamed", "reason": "link", "subject": subjects[0], "link": "/".join(comps[:i - 1] + [name])}
    return None


def tree_of(specs):
    """The folders of the specs tree, at most three levels below specifications/, no reserved or hidden one and nothing under
    one: (each as (path below <specs>, name, depth), the directories that could not be listed, each symbolic link beside them)."""
    walk, blind, links = [], [], []

    def descend(rel, depth):
        folder = os.path.join(specs, rel)
        try:
            with os.scandir(folder) as entries:
                here = sorted(((e.name, e.is_symlink(), e.is_dir(follow_symlinks=False)) for e in entries), key=lambda e: os.fsencode(e[0]))
        except OSError:
            blind.append(rel)
            return
        links.extend((rel + "/" + name, name) for name, link, _ in here if link)
        for name, _, folder_ in here:
            if folder_ and not reserved(name) and not name.startswith("."):
                walk.append((rel + "/" + name, name, depth))
                if depth < 3:
                    descend(rel + "/" + name, depth + 1)

    try:
        if there(os.path.join(specs, TREE)) and os.path.isdir(os.path.join(specs, TREE)):
            descend(TREE, 1)
    except OSError:
        blind.append(TREE)
    return walk, blind, links


def found(specs, rel, c, key, legacy=False):
    return {"status": "found", "path": specs + "/" + rel, "rel": rel, "kind": c[0] if c else "", "key": c[1] if c else key, "legacy": legacy}


def by_key(specs, key, kind=""):
    """Section 3.3's resolve-key in the working tree."""
    subject = "A folder the search for %s matched" % key
    named = subject, "A folder above one the search for %s matched" % key
    record = linked(specs, TREE, ("The tree the search for %s reads" % key,) * 2)
    if record:
        return record
    (walk, blind, links), unread = tree_of(specs), []

    def read(rel):
        try:
            return carrier(os.path.join(specs, rel))
        except OSError:
            unread.append(rel)
            return False

    kept, doubtful, legacy = survivors(walk, key, kind, read, unread)
    bad = next((rel for rel, _ in kept or doubtful if outside(rel)), None)
    if bad:
        return misnamed(specs, bad, named, "name")
    if unread:
        return misnamed(specs, unread[0], named, "unreadable")
    if len(kept) == 1:
        return found(specs, *kept[0], key, legacy)
    if kept or doubtful:
        return {"status": "ambiguous", "bare": not kept, "matches": [specs + "/" + rel for rel, _ in kept or doubtful]}
    if blind:
        return misnamed(specs, blind[0], ("A folder the search for %s had to look inside" % key,
                                          "A folder above one the search for %s had to look inside" % key), "unreadable")
    # a link in the folder's place, by its name alone, or, in a folder of that name, in the place of the document that would
    # assert the key
    its_name = named_for(key)
    hop = next((rel for rel, name in links if its_name.match(name)), None)
    if hop:
        return at_link(specs, hop, named)
    hop = next((rel + "/" + name for rel, folder, _ in walk if "-%s-" % key in folder and its_name.match(folder)
                for name in links_in(os.path.join(specs, rel))), None)
    return at_link(specs, hop, ("The document of a folder the search for %s matched" % key, named[1])) if hop else {"status": "absent"}


def named_for(key):
    """What a folder's name opens as where it is <key>'s: a longer key's, PRD-<key>-01-x, is another folder's."""
    return re.compile(r"(?:(?:BRD|PRD|EPIC)-)?%s(?!-[0-9]+(?:[-_]|$))(?:[-_]|$)" % re.escape(key))


def lost(specs, key):
    """The folders of the working tree that may be <key>'s though no key finds them, each as (its path below <specs>, None where
    a name on it is outside the class; how a line names it; the key its carrier asserts, None where it has none, False where that
    could not be read; whether <key> would find its name). One is a folder whose name bears <key> -- in any case, behind any
    word and before any sign, but for a longer key's -- and whose carrier is none, cannot be read, or asserts a key its name does
    not hold as section 3.3 looks for it; or one that asserts <key> under such a name. A folder no file in which is anybody's
    work is none. One that cannot be read and does not bear <key> is not told: nothing says that it is <key>'s."""
    out, bears = [], re.compile(r"(?<!\w)%s(?![^\W_])(?!-[0-9]+(?![^\W_]))" % re.escape(key), re.I)
    for rel, name, depth in tree_of(specs)[0] if not os.path.islink(os.path.join(specs, TREE)) else []:
        folder, bearing = os.path.join(specs, rel), bears.search(name) is not None
        finds = lambda k: "-%s-" % k in name
        old = lambda k: depth < 3 and re.match(re.escape(k) + "[-_]+.", name)  # section 5's form, which needs no carrier
        try:
            c = carrier(folder)
        except OSError:
            c = False
        if c:
            if not bearing and c[1] != key or finds(c[1]) or old(c[1]):
                continue
        elif not bearing or c is None and (old(key) or not worked(folder)):
            continue
        said = rel
        if outside(rel):
            said = whereabouts(misnamed(specs, rel, ("A folder that may be %s's" % key, "A folder above one that may be %s's" % key), "name"), specs)
        out.append((None if outside(rel) else rel, said, c and c[1], finds(key) and in_class(name)))
    return out


def worked(folder):
    """Whether <folder> holds a file, at any depth, that is neither hidden nor a session file, below a dev-workflows/: such a
    folder is left where a document went with its branch. A folder in it that cannot be listed counts as one that does."""
    blind = []
    for at, below_, files in os.walk(folder, onerror=blind.append):
        below_[:] = [d for d in below_ if not d.startswith(".") and d != "dev-workflows"]
        if any(not f.startswith(".") for f in files) or any(os.path.islink(os.path.join(at, d)) for d in below_):
            return True
    return bool(blind)


def at_link(specs, hop, subjects):
    """The record of the link a listing showed at <hop>, or, where nothing may look at it, of a folder that cannot be read."""
    return linked(specs, hop, subjects) or misnamed(specs, hop, subjects, "unreadable")


def links_in(folder):
    """The symbolic links in <folder> where a carrier would stand: a top-level document, brd, or the inventory in it."""
    with os.scandir(folder) as entries:
        got = sorted(e.name for e in entries if e.is_symlink() and (e.name.endswith(".md") or e.name == "brd"))
    return got + ["brd/brd-inventory.md"] * os.path.islink(os.path.join(folder, "brd", "brd-inventory.md"))


def composed(name):
    return unicodedata.normalize("NFC", name)


def by_name(specs, token):
    """Section 1's reading of a folder's whole name: exact, or, where no folder bears it so, with an accent written the other
    way, as one letter or as a letter and a mark."""
    typed = "The folder whose whole name was typed", "A folder above the one whose whole name was typed"
    record = linked(specs, TREE, ("The tree the search for %s reads" % token,) * 2)
    if record:
        return record
    walk, blind, links = tree_of(specs)
    hits = [rel for rel, name, _ in walk if name == token] or [rel for rel, name, _ in walk if composed(name) == composed(token)]
    bad = next((rel for rel in hits if outside(rel)), None)
    if bad:
        return misnamed(specs, bad, typed, "name")
    if len(hits) > 1:
        return {"status": "ambiguous", "matches": [specs + "/" + rel for rel in hits]}
    if hits:
        try:
            return found(specs, hits[0], carrier(os.path.join(specs, hits[0])), "")
        except OSError:
            return misnamed(specs, hits[0], typed, "unreadable")
    if blind:
        return misnamed(specs, blind[0], ("A folder the search for the name %s had to look inside" % token,
                                          "A folder above one the search for the name %s had to look inside" % token), "unreadable")
    hop = next((rel for rel, name in links if composed(name) == composed(token)), None)
    return at_link(specs, hop, typed) if hop else {"status": "absent"}


def same(a, b):
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def below(specs, folder):
    """<folder>'s path below <specs>, however either is spelled -- by another route, or in another case where the file system
    takes both for one --, each of its names as its folder's listing holds it; None where it lies outside."""
    rel, at = [], folder
    while not same(at, specs):
        up, name = os.path.split(at)
        if up == at:
            return None
        rel.insert(0, name)
        at = up
    for i, name in enumerate(rel):
        above = os.path.join(specs, *rel[:i])
        try:
            names = os.listdir(above)
        except OSError:
            continue
        if name not in names:
            rel[i] = next((n for n in names if same(os.path.join(above, n), os.path.join(above, name))), name)
    return "/".join(rel)


def respelled(specs, target):
    """<target>, a path below <specs> with nothing at it, as the tree holds it where a name on it writes an accent the other
    way; None where nothing answers to it so either."""
    if not specs or not target.startswith(specs + "/"):
        return None
    at = specs
    for name in target[len(specs) + 1:].split("/"):
        try:
            names = os.listdir(at)
        except OSError:
            return None
        hit = [n for n in names if n == name] or [n for n in names if composed(n) == composed(name)]
        if len(hit) != 1:
            return None
        at = os.path.join(at, hit[0])
    return at


def by_path(specs, path):
    """Section 3.1 step 1: the folder an @<path> names, its path tested in both its forms before anything of it is read."""
    named = "The folder the address names", "A folder above the one the address names"
    here = os.environ.get("PWD", "")
    try:
        here = here if os.path.isabs(here) and os.path.samefile(here, ".") else os.getcwd()
    except OSError:
        here = os.getcwd()
    base = os.path.normpath(os.path.join(here, specs)) if specs else ""
    real = os.path.realpath(specs) if specs else ""

    def forms(p):  # the path in each form it lies below SPECS_PATH in: (SPECS_PATH in that form, the rest)
        return [(b, q[len(b) + 1:]) for b, q in ((base, p), (real, os.path.realpath(p))) if b and q.startswith(b + "/")]

    def refused(p):
        return next((misnamed(b, rel, named, "name") for b, rel in forms(p) if outside(rel)), None)

    target = os.path.normpath(os.path.join(here, os.path.expanduser(path) if path[:2] in ("~", "~/") else path))
    record = refused(target)
    if record:
        return record
    try:
        if not there(target):
            other = respelled(base, target)
            if other is None:
                return {"status": "absent"}
            target = other
        folder = target if stat.S_ISDIR(os.stat(target).st_mode) else os.path.dirname(target)
    except OSError:
        b, rel = next(iter(forms(target)), (None, ""))
        return misnamed(b, rel, named, "unreadable") if b else {"status": "misnamed", "reason": "unreadable", "subject": named[0]}
    ways = [b for b in (base, real) if b]
    ways += [folder[:i] for i in range(1, len(folder)) if specs and folder[i] == "/" and same(folder[:i], specs)][:1]  # by whatever route it was typed
    for b in ways:
        record = linked(b, folder[len(b) + 1:], named) if folder.startswith(b + "/") else None
        if record:
            return record
    rel = below(specs, folder) if specs else None
    if specs and rel is None and os.path.realpath(folder).startswith(real + "/"):  # by a link of the operator's own, from outside
        rel = os.path.realpath(folder)[len(real) + 1:]
    try:
        c = carrier(folder)
    except OSError:
        return misnamed(specs, rel, named, "unreadable") if rel else {"status": "misnamed", "reason": "unreadable", "subject": named[0]}
    record = found(specs, rel, c, "") if rel else dict(found("", "", c, ""), path=folder, rel=None)
    return dict(record, directory=folder == target, tree=bool(rel) and rel.startswith(TREE + "/"))


# ---- section 4.1: a folder's place ----------------------------------------------------------------------------------------

def level(path, rel, kind, key):
    """Section 4.1's place of a folder: container, prd or epic, by its name's kind prefix, else by positive evidence in the
    order that section takes it; None where nothing places it, and in a reserved subdirectory. OSError where a file that could
    say cannot be read."""
    if any(reserved(c) for c in (rel or "").split("/")[1:]):
        return None
    prefix = prefix_of(os.path.basename(path), key)
    if prefix:
        return {"BRD": "container", "PRD": "prd", "EPIC": "epic"}[prefix]
    parent = fields_of(path, "brd-link.md").get("parent")
    if not parent and any(there(os.path.join(path, n)) for n in ("coverage-ledger.md", "brd/brd-inventory.md")):
        return "container"
    return "epic" if kind == "epic" else "prd" if kind == "prd" or parent else None


def carries(path):
    """What a folder nothing places holds, as its stop names it: its files, then its folders, each name in the class."""
    with os.scandir(path) as entries:
        got = sorted(((not e.is_file(follow_symlinks=False), os.fsencode(e.name), e.name + "/" * e.is_dir(follow_symlinks=False))
                      for e in entries if in_class(e.name) or e.name == "Doc screenshots"))
    return [name for _, _, name in got]


# ---- the answer -------------------------------------------------------------------------------------------------------------

def load(name, file):
    try:
        spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, file))
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        return module
    except (Exception, SystemExit) as e:
        raise NotRun("%s could not be loaded: %s" % (file, " ".join(str(e).split())))


def lines():
    return sys.modules.get("address_lines") or load("address_lines", "specs_git_lines.py")


def specs_git():
    return sys.modules.get("address_specs_git") or load("address_specs_git", "specs-git.py")


def fill(tid, pick=(), **values):
    """The line <tid> of specs_git_lines.py with <values>, each named as its placeholder, a blank for each _ of one in lower case;
    <pick>, for each alternation, how it opens and which of its alternatives stands."""
    line = {lines().placeholder(tid, "<" + opens): n for opens, n in pick}
    line.update(("<%s>" % (k if k.isupper() else k.replace("_", " ")), v) for k, v in values.items())
    return lines().fill(tid, line)


def as_address(path):
    """A path in the form an address is typed in, in quotes where a blank would end it."""
    return '@"%s"' % path if re.search(r"\s", path) else "@" + path


def whereabouts(record, specs):
    """How a line names the folder of a misnamed record: by its place in a listing, never by its name."""
    if "parent" not in record:
        return record["subject"]
    return fill("addr.at" if record["entry"] else "addr.below", subject=record["subject"], n=record["entry"], P=record["parent"], d=record["depth"], SPECS_PATH=specs)


def stop_of(record, specs, searched, key, token):
    """The hard stop of a record, as section 3.1 and section 3.3 word each; None where its status is none."""
    if record["status"] == "misnamed":
        why = record["reason"]
        if why == "control":
            return fill("addr.control", subject=record["subject"])
        if why == "link":
            whole = "root" if record["link"] == TREE else "search" if searched else "path"
            return fill("addr.link", subject=record["subject"], link=record["link"], SPECS_PATH=specs, remedy=fill("addr.link." + whole))
        return fill("addr." + why, where=whereabouts(record, specs), P=record.get("parent"))
    if record["status"] == "ambiguous":
        folders, paths = ", ".join(record["matches"]), " or ".join("'%s'" % as_address(m) for m in record["matches"])
        if record.get("bare"):
            n = int(len(record["matches"]) > 1)
            return fill("addr.bare", [("holds", n), ("its name", n)], folder_list=folders, KEY=key)
        if key:
            return fill("addr.ambiguous", folder_list=folders, address_list=paths, KEY=key)
        return fill("addr.ambiguous.name", folder_list=folders, address_list=paths, TOKEN=token)
    return None


def branch_of(specs):
    """HEAD's branch in the specs repository, "" on a detached HEAD, None where it is no git repository."""
    sb = specs_git().sb
    r = sb.git(specs, "branch", "--show-current", check=False)
    return sb.text(r) if r.returncode == 0 else None


def recall(call, specs, arg, typed=None, **flags):
    """The call that resolves an address again once the run's start is done: <arg>, a key or the folder's own path, with the token
    <typed> that named that folder and the branch it was read on; None where the start can move nothing, the specs tree being
    no git repository."""
    if typed:
        flags = {"typed": typed, "read_on": branch_of(specs)}
        if flags["read_on"] is None:
            return None
    words = ["--%s=%s" % (k.replace("_", "-"), v) for k, v in flags.items()]
    return "python3 %s resolve --command %s %s" % (
        shlex.quote(os.path.join(HERE, "address.py")), call.command, " ".join(shlex.quote(w) for w in ["--specs=" + specs, "--arg=" + arg] + words))


def read_key(call, specs, token):
    """Section 1's read-key: an object whose status is key where the token reads as one; one with a colon behind it, as in
    `ACME-1: the export`, is read without that colon where it reads as nothing with it."""
    out = _read_token(call, specs, token)
    if out["status"] not in ("invalid", "needs-tree") or token[-1:] != ":":
        return out
    bare = _read_token(call, specs, token[:-1])
    if bare["status"] in ("invalid", "needs-tree"):
        return out
    return dict(bare, print=[fill("addr.read.colon", TOKEN=token, bare=token[:-1])] + bare["print"])


def _read_token(call, specs, token):
    """read_key's three readings of <token> as it stands."""
    out = {"status": "key", "stop": None, "print": [], "key": None, "prefix": "none", "token": token, "again": None}
    if KEY.fullmatch(token):
        return dict(out, key=token)
    rest = next((token[len(k) + 1:] for k in KINDS.values() if token.startswith(k + "-")), "")
    if specs and in_class(token):
        record = by_name(specs, token)
        if record["status"] == "found" and record["key"]:
            key, name = record["key"], os.path.basename(record["path"])
            prefix = prefix_of(name, key)
            if not prefix and not re.match(re.escape(key) + "[-_]", name):
                return dict(out, status="key-disagrees", stop=fill("addr.disagrees", path=record["path"], KEY=key))
            out["print"].append(fill("addr.read.name", TOKEN=token, key=key, **{"path below specifications/": record["rel"].split("/", 1)[1]}))
            return dict(out, key=key, prefix=prefix or "none", again=recall(call, specs, key, token), named=record)
        stop = stop_of(record, specs, True, None, token)
        if stop:
            return dict(out, status=record["status"], stop=stop, **{k: record[k] for k in ("matches",) if k in record})
    if KEY.fullmatch(rest):
        prefix = token[:len(token) - len(rest) - 1]
        out["print"].append(fill("addr.read.prefix", TOKEN=token, key=rest, prefix=prefix))
        return dict(out, key=rest, prefix=prefix, again=recall(call, specs, rest, behind=token) if CREATES.get(call.command, prefix) != prefix else None)
    return dict(out, status="invalid" if specs else "needs-tree")


def about(record, specs):
    """What a resolved folder's own place adds to its record."""
    path, rel = record["path"], record["rel"]
    out = {"path": path, "kind": record["kind"], "legacy": record["legacy"], "key": record["key"]}
    out["level"] = level(path, rel, record["kind"], record["key"])
    if out["level"] is None:
        out["carries"] = carries(path)
    out["parent"], up, above = None, path, rel
    while True:  # the unit folder above, past the reserved subdirectory one stands in
        up, above = os.path.dirname(up), above and os.path.dirname(above)
        if not above or not any(reserved(c) for c in above.split("/")[1:]):
            break
    if "/" in above if rel else out["level"] == "epic":
        out["parent"] = {"path": up, "kind": "", "key": "", "level": None}
        try:
            c = carrier(up) or ("", "")
            out["parent"].update(kind=c[0], key=c[1], level=level(up, above, *c))
        except OSError:
            out["parent"]["unread"] = True
    return out


def resolve(call):
    """Section 3.1's resolve-address, or, with <call>'s only_key, section 1's read-key, which makes no check of SPECS_PATH: the
    first word of a sentence may be what it reads."""
    specs, token = call.specs.rstrip("/") or call.specs[:1], call.arg
    out = {"status": None, "stop": None, "print": [], "form": "path" if token.startswith("@") else "key", "key": None, "prefix": "none", "token": token, "again": None}
    try:
        if specs and not (there(specs) and os.path.isdir(specs)):
            out["print"].append(fill("addr.no-directory", value=lines().shown_path(specs)))
            specs = ""
    except OSError:
        if not call.only_key:
            return dict(out, status="misnamed", stop=fill("addr.unreadable", where="The tree the address is looked up in"))
        specs = ""
    if specs and not os.path.isabs(specs):
        specs = os.path.join(os.getcwd(), specs)
    if specs and not printable(specs):
        return dict(out, status="misnamed", stop=fill("addr.control", subject="The tree the address is looked up in"))
    if specs and not call.only_key:
        root = specs_git().specs_root_check(specs)["lines"]
        if root:
            return dict(out, status="misrooted", stop="\n".join(root), specs_git="misrooted")
    if token.startswith("@"):
        if call.only_key:
            raise NotRun("usage: read-key reads no path: call resolve for an @<path>")
        record, searched, key = by_path(specs, token[1:]), False, None
        if record["status"] == "found" and call.kind and record["kind"] and record["kind"] != call.kind:
            record = {"status": "kind-mismatch", "stop": fill("addr.kind", path=record["path"], kind=record["kind"], KIND=call.kind)}
        elif record["status"] == "found" and record["tree"] and not call.typed:
            out["again"] = recall(call, specs, "@" + record["path"], token)
    else:
        read = read_key(call, specs, token)
        named = read.pop("named", None)
        if read["status"] != "key" or call.only_key:
            return dict(read, print=out["print"] + read["print"])
        key = read["key"]
        out.update({k: read[k] for k in ("key", "prefix", "again")}, print=out["print"] + read["print"])
        if not specs:
            return dict(out, status="needs-tree")
        if call.typed:
            named = by_name(specs, call.typed)
        record, searched = by_name_too(by_key(specs, key, call.kind), named, key), True
    if record["status"] == "found":
        try:
            place = about(record, specs)
        except OSError:
            record = misnamed(specs, record["rel"], ("The folder the address names",) * 2, "unreadable") if record["rel"] else {"status": "misnamed", "reason": "unreadable", "subject": "The folder the address names"}
        else:
            if place["legacy"]:
                out["print"].append(fill("addr.legacy", folder=place["path"]))
            typed = place["key"] if out["form"] == "key" else as_address((call.typed or token)[1:])
            return dict(out, **place, **{k: record[k] for k in ("directory", "tree") if k in record}, status="found", address=typed)
    out["status"] = record["status"]
    out["stop"] = record.get("stop") or stop_of(record, specs, searched, key, token)
    if "matches" in record:
        out["matches"] = record["matches"]
    if record["status"] == "absent":
        gone = call.typed
        prefix = next((k for k in KINDS.values() if (call.behind or "").startswith(k + "-")), out["prefix"])
        if gone:
            now = branch_of(specs)
            out["stop"] = fill("addr.gone", [("the branch", int(not call.read_on)), ("this checkout", int(not now))], TOKEN=gone,
                               branch=[b for b in (call.read_on, now) if b])
        elif prefix != "none" and CREATES.get(call.command, prefix) != prefix:
            out["stop"] = fill("addr.prefix", TOKEN=call.behind or token, prefix=prefix, its_kind=CREATES[call.command], key=key)
    return out


def by_name_too(record, named, key):
    """The record of the search for <key>, held against the folder a whole name typed names: where the search found none, that
    folder; where it found another, both, since each asserts the key and one was named."""
    if not named or named["status"] != "found" or named["key"] != key:
        return record
    if record["status"] == "absent":
        return dict(named, legacy=not prefix_of(os.path.basename(named["path"]), key))
    if record["status"] == "found" and record["path"] != named["path"]:
        return {"status": "ambiguous", "matches": sorted([record["path"], named["path"]], key=os.fsencode)}
    return record


def shown(value):
    """<value> with every text of it that is no printable value written with escapes."""
    if isinstance(value, dict):
        return {k: shown(v) for k, v in value.items()}
    if isinstance(value, list):
        return [shown(v) for v in value]
    return lines().shown_path(value) if isinstance(value, str) and not printable(value) else value


def answer(call):
    out = resolve(call)
    if not all(printable(v) for v in (out.get("path"), out.get("address"), out.get("again"), *(out.get("matches") or []), *(out["stop"] or "").split("\n")) if v):
        out = {k: v for k, v in out.items() if k not in ("path", "address", "matches", "parent", "carries")}
        out.update(status="misnamed", again=None, print=[], stop=fill("addr.control", subject="The folder the address names" if out["form"] == "path" else "A folder the search for %s matched" % out["key"]))
    stop = out["stop"]
    return dict(shown(dict(out, stop=None)), stop=stop)


# ---- section 2: the folders and files under a folder ------------------------------------------------------------------------

def children(call):
    specs = call.specs.rstrip("/") or call.specs[:1]
    at = os.path.normpath(os.path.join(specs or os.getcwd(), call.under))
    rel = below(specs, at) if specs else None
    if rel is not None and outside(rel) or rel is None and (call.ref or not os.path.isabs(call.under)) or not printable(at):
        raise NotRun("usage: --under takes a folder's path, below SPECS_PATH with each name on it in the class, or whole outside it, where --ref has nothing to read")
    if rel is not None and linked(specs, rel, ("", "")):
        raise NotRun("a name on --under's path is a symbolic link, and nothing is read through one")
    kind, under = "files" if call.files else "folders", at if rel is None else rel
    out = {"under": under, "there": False, kind: [], "refused": [], "links": [], "unread": [], "print": []}
    seen, refused = {}, set()

    def take(names, where, held):
        for n, name in enumerate(names, 1):
            if not call.files and reserved(name) or name in refused:
                continue
            if not in_class(name):
                refused.add(name)
                spot = fill("addr.position", [("checkout", int(where != "checkout")), ("folders", int(call.files))], n=n, P=under)
                one = {"position": spot, "remedy": fill("addr.remedy", P=under)}
                if not call.files:
                    one.update(may_be_epic=held(name, "epic.md"), may_be_slice=held(name, "brd-link.md"))
                out["refused"].append(one)
            elif name in seen:
                seen[name]["on"].append(where)
            else:
                seen[name] = {"name": name, "path": under + "/" + name, "on": [where]}
                out[kind].append(seen[name])

    def link(name):
        name = name if in_class(name) else "<a name outside the class>"
        if name not in out["links"] and not reserved(name):
            out["links"].append(name)

    def leads_here(name):  # a link that stands for one of what is listed: to a folder, or with --files to none; or to nothing
        to = os.path.join(at, name)
        return not os.path.exists(to) or os.path.isdir(to) != call.files

    try:
        out["there"] = there(at) and os.path.isdir(at)
        if out["there"]:
            with os.scandir(at) as entries:
                here = sorted(((e.name, e.is_symlink(), (e.is_file if call.files else e.is_dir)(follow_symlinks=False)) for e in entries), key=lambda e: os.fsencode(e[0]))
            take([name for name, _, one in here if one], "checkout", lambda name, doc: os.path.isfile(os.path.join(at, name, doc)))
            for name in (name for name, is_link, _ in here if is_link and leads_here(name)):
                link(name)
    except OSError:
        out["there"] = True
        out["unread"].append("checkout")
        out["print"].append(fill("addr.unlisted", P=under, kind=kind))
    if call.ref:
        sg = specs_git()
        r = sg.sb.git(specs, "ls-tree", "-r", "-t", "-z", call.ref, "--", "./%s/" % rel, check=False)
        if r.returncode:
            out["unread"].append(call.ref)
            out["print"].append(fill("addr.unlisted.ref", P=rel, kind=kind, ref=call.ref))
        else:
            entries = [(m.split(" ")[0], m.split(" ")[1], p[len(rel) + 1:]) for m, _, p in (x.partition("\t") for x in sg.sb.nul_list(r)) if p.startswith(rel + "/")]
            out["there"] = out["there"] or bool(entries)
            files = {p for m, t, p in entries if t == "blob" and m != "120000"}
            take([p for m, t, p in entries if "/" not in p and (p in files if call.files else t == "tree")], "ref", lambda name, doc: "%s/%s" % (name, doc) in files)
            for name in (p for m, t, p in entries if "/" not in p and m == "120000"):
                link(name)
            commit = sg.sb.rev(specs, call.ref)
            for one in (o for o in out[kind] if not call.files and o["on"] == ["ref"]):
                try:
                    c = at_commit(sg, specs, commit, one["path"])
                    one.update(kind=c[0] if c else "", key=c[1] if c else "", level={"BRD": "container", "PRD": "prd", "EPIC": "epic"}.get(prefix_of(one["name"], c and c[1])))
                except sg.NotRun:
                    one["unread"] = True
    for one in (o for o in out[kind] if not call.files and "checkout" in o["on"]):
        folder = os.path.join(at, one["name"])
        try:
            c = carrier(folder)
            one.update(kind=c[0] if c else "", key=c[1] if c else "", level=level(folder, rel and one["path"], *(c or ("", ""))))
        except OSError:
            one["unread"] = True
    return shown(out)


def at_commit(sg, specs, commit, folder):
    """The carrier of <folder> on <commit>, as locate reads one."""
    host = sg._handoff_host()
    handoff = sg._load_module("specs_git_handoff")
    try:
        return handoff._loc_carrier(argparse.Namespace(sb=sg.sb, root=specs, host=host), commit, folder)
    except handoff._Unread as e:
        raise sg.NotRun(str(e))


# ---- section 1: the keys a tree holds -------------------------------------------------------------------------------------

def key_summary(specs):
    """The lines a missing-key stop prints beneath itself (section 1): each leading token's highest top-level key, its numbers
    compared as numbers, and how many there are; a folder that cannot be read is passed over."""
    if not specs or not os.path.isdir(os.path.join(specs, TREE)):
        return ["No specs tree to list keys from — $SPECS_PATH is unset or holds no specifications/."]
    top, nested, best = {}, {}, {}
    for rel, _, depth in tree_of(specs)[0]:
        c = carrier(os.path.join(specs, rel), lenient=True)
        if not c:
            continue
        token, numbers = c[1].split("-")[0], tuple(int(n) for n in c[1].split("-")[1:])
        count = top if depth == 1 else nested
        count[token] = count.get(token, 0) + 1
        if depth == 1 and (token not in best or numbers > best[token][0]):
            best[token] = (numbers, c[1])
    tokens = sorted(set(top) | set(nested), key=lambda t: (-top.get(t, 0), -nested.get(t, 0), t))
    if not tokens:
        return ["No key is in this specs tree yet."]
    out = ["Keys already in this specs tree, by prefix — this checkout as it stands; another branch may hold more:"]
    for t in tokens[:10]:
        out.append("  %s — %s (%d top-level, %d nested)" % (t, "highest " + best[t][1] if t in best else "no top-level key", top.get(t, 0), nested.get(t, 0)))
    return out + (["  …and %d more prefixes" % (len(tokens) - 10)] if len(tokens) > 10 else [])


# ---- the calls --------------------------------------------------------------------------------------------------------------

class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise NotRun("usage: " + message)


def call_of(argv):
    p = _Parser(prog="address.py", add_help=False, allow_abbrev=False)
    sub = p.add_subparsers(dest="mode", required=True, parser_class=_Parser)
    for mode in ("resolve", "read-key"):
        s = sub.add_parser(mode, add_help=False, allow_abbrev=False)
        for flag in ("--specs", "--command", "--arg"):
            s.add_argument(flag, required=True)
        s.set_defaults(kind="", typed=None, read_on=None, behind=None, only_key=mode == "read-key")
        if mode == "resolve":
            s.add_argument("--kind", choices=list(KINDS))
            for flag in ("--typed", "--read-on", "--behind"):  # what `again` carries
                s.add_argument(flag)
    s = sub.add_parser("children", add_help=False, allow_abbrev=False)
    s.add_argument("--specs", required=True)
    s.add_argument("--under", required=True)
    s.add_argument("--ref")
    s.add_argument("--files", action="store_true")
    s = sub.add_parser("key-summary", add_help=False, allow_abbrev=False)
    s.add_argument("--specs", required=True)
    call = p.parse_args(argv)
    if "command" in call:
        name = re.fullmatch(r"/(?:[a-z][a-z-]*:)?([a-z][a-z-]*)", call.command)  # its plugin before it does no harm
        if not name:
            raise NotRun("usage: --command takes the command's own name, as /design")
        call.command = "/" + name[1]
    return call


def main(argv):
    if argv[:1] == ["--selftest"]:  # outside the plugin, so that it is not shipped
        if not os.path.isfile(SELFTEST_FILE):
            print("address: not run (the selftest is not shipped with the plugin: run it from a checkout of its repository)", file=sys.stderr)
            return 2
        os.execv(sys.executable, [sys.executable, SELFTEST_FILE, *argv[1:]])
    words = argv[2 if argv[1:2] == ["--"] else 1:]
    if argv[:1] == ["slug"]:  # its words are other people's: none is an option
        made = next((s for s in map(slug, words) if s), None)
        if made:
            print(made)
        return 0 if made else 1
    if argv[:1] == ["class"]:
        bad = next((i for i, name in enumerate(words, 1) if not in_class(name)), None)
        if bad:
            print(bad)
        return 1 if bad else 0 if words else 2
    try:
        call = call_of(argv)
        if call.mode == "key-summary":
            text = "\n".join(key_summary(call.specs.rstrip("/")))
        else:
            text = json.dumps(children(call) if call.mode == "children" else answer(call), indent=1, ensure_ascii=False)
    except NotRun as e:
        print("address: not run (%s)" % (lines().shown_path(str(e))), file=sys.stderr)
        return 2
    sys.stdout.buffer.write((text + "\n").encode("utf-8", "backslashreplace"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
