#!/usr/bin/env python3
"""Document lineage: record which upstream bytes a document was built from, and tell whether they moved.

The authority for what this script does is workflows-core:document-lineage; the kind table it reads
is lineage-kinds.json beside it. Standard library only.

stamp takes --capture once or more, and records the entries of every capture file, in the order given:
an entry repeated exactly is recorded once, and one path at two blobs is refused.

Every git call is git-read.py's inert read (workflows-core:read-only-repos section 9; the copy beside this script), the
capture's `add` into a scratch index included: none runs a program the repository's configuration names, save the
remote's transport under the fetch subcommand, the only one that fetches. So of a document git runs a filter driver for, as
git-lfs's, only a copy nothing wrote since git last looked at it is captured from disk, at the blob the index holds: the blob
a commit would store for any other is what the driver makes of it. And in a partial clone, a document at a ref whose
content or folder was never fetched is an error naming the command that fetches it, never a document that is absent,
empty or without a record, and never a recorded copy the clone "does not hold".
"""

import collections
import importlib.util
import json
import os
import posixpath
import re
import shlex
import sys

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words.read().split(b"\0")[-len(sys.orig_argv):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS_FILE = os.path.join(HERE, "lineage-kinds.json")

WITHDRAWN = "<withdrawn>"
NOT_LIVE = re.compile(r" — (?:Superseded by|Withdrawn)\b")
HEADING = re.compile(r"^(#{1,6})\s")
RULE = re.compile(r"^ {0,3}([-*_])(?:[ \t]*\1){2,}[ \t]*$")  # a rule between two sections, no part of either
FENCE_RE = re.compile(r"^\s*(?:(?:[-*+]|\d+[.)])\s+)*(`{3,}|~{3,})(.*)$")  # a code block's first line, as architecture-harvest.py reads one
_KINDS = None


def kinds():
    global _KINDS
    if _KINDS is None:
        with open(KINDS_FILE, encoding="utf-8") as fh:
            _KINDS = json.load(fh)["kinds"]
    return _KINDS


def kind_of(path, text=None):
    """The kind-table row name for a document, by its basename; None for a kind the table lacks."""
    base = os.path.basename(path)
    for name, row in kinds().items():
        if any(re.search(p, base) for p in row["match"]):
            return name
    return None


def _strip_frontmatter(text):
    text = text.removeprefix("\ufeff").replace("\r\n", "\n")
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[end + 5:]
    return text


def _norm(lines):
    return " ".join(" ".join(lines).split())


def items(kind, text):
    """Item key -> normalised live content, with the story whose label it stands under after a NUL (_text_of). A not-live
    item maps to WITHDRAWN and its nested items are omitted. Text outside every item is keyed per '## ' section as '§<heading>' ('§header'
    before the first), save a section the kind row drops; an ignored field's lines are left out, and so are a rule
    between two sections and a label, which stand beside items and are no item's text."""
    return _items(kind, text)[0]


def _coded(lines, starts):
    """The indexes of the lines inside a code block, in which a `#` starts no section and no item. A block never runs over a
    heading for which <starts> holds, an item's or a named section's: it was left open above it, and opens nothing. Over
    another `## ` line it runs where it is closed, unless what closes it is a later block's, or fewer blocks are then left
    open."""
    n = len(lines)
    end, cost, closers = {}, [0] * (n + 1), []  # read from the last line up: the blocks left open from each line on, and
    hard = own = n  # the lines that can close one, with the next heading a block never runs over, and the next `## ` line
    for i in range(n - 1, -1, -1):
        line = lines[i]
        m = FENCE_RE.match(line)
        cost[i] = cost[i + 1]
        if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            mark = m.group(1)
            e = next((k for k, by in reversed(closers) if k >= hard or by.startswith(mark)), n)
            if e >= hard or e > own and (cost[e + 1] > cost[own] or e in (end.get(k) for k in range(own, e))):
                e = None
            end[i] = e
            cost[i] = 1 + cost[own] if e is None else cost[e + 1]
            if line.strip() == mark:
                closers.append((i, mark))
        if HEADING.match(line) and starts(line):
            hard = own = i
        elif line.startswith("## "):
            own = i
    out, i = set(), 0
    while i < n:
        e = end.get(i)
        if e is not None:
            out.update(range(i + 1, e))
        i = i + 1 if e is None else e + 1
    return out


def _key_col(line):
    return len(line) - len(line.lstrip(" -"))


def _items(kind, text):
    """items() and, for a kind whose row carries item_altitude, item key -> its altitude ('' for a
    live item carrying none), and the keys of the items every regex of the row's item_quiet matches.
    Both are read only at the column of the item's own id key, so a block-scalar line inside another
    field is never taken for one."""
    row = kinds()[kind]
    alt_rx = re.compile(row["item_altitude"]) if row.get("item_altitude") else None
    alts = {}
    quiet_rx = [re.compile(p) for p in row.get("item_quiet") or []]
    met = {}  # item key -> which of quiet_rx a line of it matched
    key_col = None
    starts = [(it["level"], re.compile(it["start"])) for it in row["items"]]
    sec_alt = row.get("section_altitude") or {}
    drop = [re.compile(p) for p in row.get("drop_sections") or []]
    fields = row.get("ignore_fields") or []
    field_rx = re.compile(r"^\s*(?:-\s+)?(?:%s):" % "|".join(map(re.escape, fields))) if fields else None
    skipping = False  # inside an ignored field: its continuation lines run past the key column
    notes = [re.compile(p) for p in row["notes"]]
    ignore = [re.compile(p) for p in row["ignore_lines"]]
    label_rx = re.compile(row["label"]) if row.get("label") else None
    label, under = None, {}  # the story the last label line named, and item key -> the one it stands under
    buckets = {}
    order = []
    stack = []  # [(level, id)]
    section = "§header"
    current = section
    dead_level = None  # inside a not-live item at this level
    notes_level = None  # inside a notes section opened by a heading of this depth

    def put(key, line):
        if key is None:  # a dropped section's own text
            return
        if key not in buckets:
            buckets[key] = []
            order.append(key)
        if line is not None:
            buckets[key].append(line)

    lines = _strip_frontmatter(text).split("\n")
    named = notes + drop + [re.compile("^%s$" % re.escape(name)) for name in sec_alt]
    code = _coded(lines, lambda ln: any(rx.search(ln) for _, rx in starts)
                  or any(rx.search(t) for rx in named for t in (ln, ln.lstrip("#").strip())))
    for i, line in enumerate(lines):
        h = None if i in code else HEADING.match(line)
        depth = len(h.group(1)) if h else None
        if notes_level is not None:
            if depth is not None and depth <= notes_level:
                notes_level = None
            else:
                continue
        if depth is not None and any(n.search(line) for n in notes):
            notes_level = depth
            continue
        if i not in code and RULE.match(line):
            continue
        if depth is not None:
            label = None
        lab = label_rx.match(line) if label_rx and i not in code else None
        if lab:  # what follows it is no part of the item above it, and the rest of its line is the section's text
            label, stack, dead_level, skipping, current = ",".join(sorted(_named(lab.group(1)))), [], None, False, section
            line = line[lab.end():]
            if not re.search(r"\w", line):
                continue
        elif label_rx and i not in code and _LIKE_LABEL.match(line):
            label, stack, dead_level, skipping, current = None, [], None, False, section
        matched = None
        for level, rx in starts:
            m = rx.search(line)
            if m:
                matched = (level, m.group(1))
                break
        if matched:
            level, ident = matched
            if dead_level is not None and level > dead_level:
                continue
            dead_level = None
            stack = [s for s in stack if s[0] < level] + [(level, ident)]
            current = "/".join(f"[{s[1]}]" for s in stack)
            if NOT_LIVE.search(line):
                buckets[current] = WITHDRAWN
                order.append(current)
                dead_level = level
                continue
            put(current, line)
            if label:
                under[current] = label
            key_col = _key_col(line)
            skipping = False
            if alt_rx is not None:
                alts[current] = ""
            continue
        if depth is not None and depth <= 2:
            stack = []
            dead_level = None
            skipping = False
            name = line[depth:].strip()
            section = None if any(d.search(name) for d in drop) else "§" + name
            current = section
            put(current, None)
            if section is not None and name in sec_alt:
                alts[section] = sec_alt[name]
            continue
        if dead_level is not None:
            continue
        in_item = current is not None and current.startswith("[")
        if skipping:
            if not line.strip() or _key_col(line) > key_col:
                continue
            skipping = False
        if in_item and field_rx is not None and _key_col(line) == key_col and field_rx.search(line):
            skipping = True
            continue
        if in_item and current in alts and _key_col(line) == key_col:
            m = alt_rx.search(line)
            if m:
                alts[current] = m.group(1)
            met.setdefault(current, set()).update(n for n, rx in enumerate(quiet_rx) if rx.search(line))
        if any(i.search(line) for i in ignore):
            continue
        put(current, line)
    out = {}
    for key in order:
        val = buckets[key]
        out[key] = val if val == WITHDRAWN else _norm(val) + (f"\0{under[key]}" if key in under else "")
    return {k: v for k, v in out.items() if v != ""}, alts, {k for k, n in met.items() if quiet_rx and len(n) == len(quiet_rx)}


def _in_order(keys):
    """The keys as a person counts them: [CD#9] before [CD#10], which text sorts the other way round."""
    return sorted(keys, key=lambda k: ([int(t[:999]) if n % 2 else t for n, t in enumerate(re.split("([0-9]+)", k))], k))


def _text_of(value):
    """An item's own text, of a value items() gives."""
    return value.split("\0", 1)[0]


def compare(kind, old_text, new_text, altitude=None, skip=frozenset()):
    """Which live items were added, changed or withdrawn between two copies of a document. With an
    altitude (the downstream's), an item — or a section the kind row gives an altitude — whose
    every live copy carries another altitude is left out; an item carrying none, and text outside
    every item in a section with none, always count. With an altitude, an item the new copy holds that
    is quiet (the row's item_quiet) in each copy holding it is left out too: it asks nothing of the
    downstream. An item whose key is in skip is left out."""
    (old, old_alt, old_quiet), (new, new_alt, new_quiet) = _items(kind, old_text), _items(kind, new_text)
    if skip:
        old = {k: v for k, v in old.items() if k.split("/")[0] not in skip}
        new = {k: v for k, v in new.items() if k.split("/")[0] not in skip}
    if altitude is not None:
        def other(key):
            if key in new_quiet and (key not in old or key in old_quiet):
                return True
            seen = {a[key] for a in (old_alt, new_alt) if key in a}
            return bool(seen) and "" not in seen and altitude not in seen
        left_out = {k for k in old.keys() | new.keys() if other(k)}
        old = {k: v for k, v in old.items() if k not in left_out}
        new = {k: v for k, v in new.items() if k not in left_out}
    added, changed, withdrawn = [], [], []
    for key, val in new.items():
        if key not in old:
            if val != WITHDRAWN:
                added.append(key)
        elif val != old[key]:
            (withdrawn if val == WITHDRAWN else changed).append(key)
    for key, val in old.items():
        if key in new or val == WITHDRAWN:
            continue
        parts = key.split("/")
        if any(new.get("/".join(parts[:i])) == WITHDRAWN for i in range(1, len(parts))):
            continue  # nested under an item withdrawn in the new copy: reported once, at its parent
        withdrawn.append(key)
    return {"added": _in_order(added), "changed": _in_order(changed), "withdrawn": _in_order(withdrawn)}


def version_of(kind, text):
    """The document's Version where its kind carries one, else None."""
    if kinds()[kind]["version"] != "header":
        return None
    m = re.search(r"^- \*\*Version\*\*:\s*(\S+)", _strip_frontmatter(text), re.M)
    return m.group(1) if m else None


# --------------------------------------------------------------------------- git

class LineageError(Exception):
    pass


_GIT_READ = None
_INERT = {}  # the inert read of each repository this run reads, by its path


def _git_read():
    """git-read.py, the copy beside this script, as a module: loaded at the first git call, so that keep and accept,
    which make none, work without it."""
    global _GIT_READ
    if _GIT_READ is None:
        path = os.path.join(HERE, "git-read.py")
        spec = importlib.util.spec_from_file_location("git_read", path)
        module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(module)
        except Exception as exc:
            raise LineageError(f"{path}, which this script reads git through, cannot be loaded: {exc}")
        _GIT_READ = module
    return _GIT_READ


def _inert(specs):
    """(git-read.py, its inert read of the repository at specs); LineageError where it can make none."""
    gr = _git_read()
    if specs not in _INERT:
        try:
            _INERT[specs] = gr.inert(specs)
        except gr.NotRun as exc:
            raise LineageError(f"cannot read {specs}: {exc}")
    return gr, _INERT[specs]


def _git(specs, *args, data=None, settings=()):
    gr, read = _inert(specs)
    r = gr.run(read, *args, settings=settings, input=data, capture_output=True)
    return r.returncode, r.stdout


_AS_SPELLED = ("-c", "core.precomposeunicode=false")  # git on macOS takes a path as it is given


def _blob_at(specs, ref, path):
    """The blob ref holds at path, or None. git on macOS composes a path it is given, and a tree can hold it decomposed,
    or the reverse: a path is asked for as it stands, then in the other forms, the setting that composes it off.
    LineageError where the clone lacks a folder on the way to it, which rev-parse answers as it does an absent path."""
    for form in _forms(path):
        rc, out = _git(specs, "rev-parse", "--verify", "-q", f"{ref}:./{form}", settings=_AS_SPELLED)  # ./: from $SPECS_PATH, not the top level
        if rc == 0:
            return out.decode().strip()
    # ls-tree tells the two apart: it finds nothing at an absent path, and fails on a folder it cannot read
    if ".." not in path.split("/") and _commit(specs, ref) \
            and _git(specs, "ls-tree", ref, "--", *("./" + form for form in _forms(path)), settings=("--literal-pathspecs", *_AS_SPELLED))[0] != 0:
        raise LineageError(_unfetched(specs, path))
    return None


def _commit(specs, ref):
    """The commit ref names, or None."""
    rc, out = _git(specs, "rev-parse", "--verify", "-q", f"{ref}^{{commit}}")
    return out.decode().strip() if rc == 0 else None


_EACH_PARENT = ("-c", "log.diffMerges=separate")  # what -m shows of a merge, whatever the configuration makes of it


def _unfetched(specs, path):
    """The line for a document this clone holds no copy of though a ref names it, with the command that fetches every
    version of every document: of path's folder alone where path is not under specifications/. Where the clone is no
    partial one the repository has lost it, and no command brings it back."""
    if not _partial_clone(specs):
        return f"{path}: this repository has lost an object it is read from; git fsck names what is missing"
    folder = path.split("/")[0] if path.startswith("specifications/") else posixpath.dirname(path) or "."
    command = shlex.join(["python3", os.path.abspath(__file__), "fetch", "--folder", folder, "--specs"])
    rc, objects = _git(specs, "rev-parse", "--git-path", "objects")
    if rc == 0 and not os.access(os.path.join(specs, os.fsdecode(objects.rstrip(b"\n"))), os.W_OK):  # a read-only mount
        return (f"{path}: this clone has not fetched it, and nothing can be stored here; run this where the clone can be written, "
                f'which fetches every version of the documents, and start again: {command} "<writable path>"')
    return (f"{path}: this clone has not fetched it; run this, which fetches every version of the documents, and start again: "
            f"{command} {shlex.quote(os.path.abspath(specs))}")


def fetch(specs, folder):
    """Have git fetch what a partial clone lacks of the documents under folder: every version on every branch, local and
    origin's, and on HEAD, by a log that reads them all, each merge against each parent, since a merge commit can hold a
    copy no other commit wrote. It is the inert read less what stops a fetch, so the remote's transport alone runs, as a
    fetch made on purpose has it; git's own maintenance, which ends a fetch, is off, since its gc runs
    gc.recentObjectsHook. A git command printed in its place could not switch off a hook the configuration
    defines, which the fetch would run."""
    import subprocess
    gr, read = _inert(specs)
    env = {k: v for k, v in read.env.items() if k not in _STOPS_A_FETCH}
    env.update((k, os.environ[k]) for k in _STOPS_A_FETCH if k in os.environ)
    r = subprocess.run(gr.argv(read, "log", *_ALL_VERSIONS, f":(literal)./{folder}", settings=(*_EACH_PARENT, *_NO_MAINTENANCE)), env=env, capture_output=True)
    if r.returncode != 0:
        raise LineageError(f"git could not fetch them (exit {r.returncode}); what it said is not shown, since it can quote origin's URL with a credential; a plain git fetch there, in your own terminal, shows why")
    return {"fetched": folder}


_NO_MAINTENANCE = ("-c", "maintenance.auto=false", "-c", "gc.auto=0")
_STOPS_A_FETCH = ("GIT_NO_LAZY_FETCH", "GIT_ALLOW_PROTOCOL", "GIT_TERMINAL_PROMPT")
_ALL_VERSIONS = ("-p", "-m", "--format=", "--output=/dev/null", "--branches", "--remotes=origin", "HEAD", "--")


def _forms(path):
    import unicodedata
    return list(dict.fromkeys([path] + ([] if path.isascii() else [unicodedata.normalize(f, path) for f in ("NFC", "NFD")])))


_BLOB = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?\Z")  # a blob id: SHA-1's 40 lowercase hex, or SHA-256's 64


def _path_in_class(path):
    """document-lineage §1: a recorded path is in its class where each component, split at `/`, is in addressing §2's
    class of a folder's name -- not empty, no `..`, first `_` or a letter or digit of any script, then letters, digits,
    combining marks or `. _ @ + -` -- its bytes read as UTF-8. A path outside it is never read."""
    import unicodedata
    if not isinstance(path, str):
        return False
    try:
        text = os.fsencode(path).decode("utf-8")
    except UnicodeError:
        return False

    def ok(n):
        return (n != "" and ".." not in n and (n[0] == "_" or n[0].isalnum())
                and all(c.isalnum() or c in "._@+-" or unicodedata.category(c).startswith("M") for c in n))
    return all(ok(c) for c in text.split("/"))


def _cat_blob(specs, blob):
    """The blob's text, or None where the clone lacks it -- or where blob is not a blob id (_BLOB): a record's blob is
    committed data, so a value that is not one -- an option, a revision expression such as `main:<path>` -- is never
    handed to git, which would read another object as the recorded copy (document-lineage §2 step 5)."""
    if not isinstance(blob, str) or not _BLOB.match(blob):
        return None
    rc, out = _git(specs, "cat-file", "-p", blob)
    return out.decode("utf-8", "replace") if rc == 0 else None


def _text_at(specs, blob, path):
    """The text of blob, the one a ref holds at path; LineageError where the clone lacks it, which is no empty document."""
    text = _cat_blob(specs, blob)
    if text is None:
        raise LineageError(_unfetched(specs, path))
    return text


def _partial_clone(specs):
    """Whether the clone fetches some objects only when a read asks for them."""
    keys = _git(specs, "config", "-z", "--name-only", "--list")[1].split(b"\0")
    return any(k == b"extensions.partialclone" or k.startswith(b"remote.") and k.endswith((b".promisor", b".partialclonefilter")) for k in keys)


def _recorded(specs, ref, path, blob):
    """The text of a copy of path recorded earlier, or None where no commit of ref's holds it, as working-tree bytes never
    committed or a history this clone was not given; LineageError where one does and the clone has not fetched it."""
    text = _cat_blob(specs, blob)
    if text is None and _partial_clone(specs) and blob in _held(specs, ref, path):
        raise LineageError(_unfetched(specs, path))
    return text


def _hash_bytes(specs, data, path=None):
    """The blob id of data: hashed with path (relative to specs) where one is given -- that path's line-ending
    conversion applied, with no index read, and no filter driver, which _Adder.blob has asked about -- else of the bytes
    as they are."""
    rc, out = _git(specs, "hash-object", "--stdin", *(["--path", path] if path else []), data=data)
    if rc != 0:
        raise LineageError("git hash-object failed")
    return out.decode().strip()


class _Adder:
    """`git add -- <path>` run into a scratch index -- a copy of the repository's own, its mtime kept -- and a scratch
    object directory, the repository's object directory an alternate of it, so the repository is left as it was.
    blob(path, data) is then the blob a commit of the working-tree file, which holds data, would store, by git's own
    rules: the path's line-ending conversion, the check that leaves a CRLF copy as it is where the index's blob already
    holds a CR, and a symlink stored as its link text. None where git cannot add the path -- no repository, or a
    path outside its work tree or beyond a symbolic link. Where a filter driver applies to the path the blob is what the
    driver makes of the file, and no driver is run: it is then the one the index holds, where nothing wrote the file since
    git last looked at it (_unwritten), and a LineageError otherwise. A LineageError too where git cannot say whether a
    driver applies, and where that check needs the index's blob and the clone has not fetched it."""

    def __init__(self, specs):
        self.specs = specs
        self.tmp = None
        self.env = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        if self.tmp is not None:
            self.tmp.cleanup()

    def _setup(self):
        import shutil
        import tempfile
        paths = []
        for name in ("index", "objects"):
            rc, out = _git(self.specs, "rev-parse", "--git-path", name)
            if rc != 0:
                return False
            paths.append(os.path.join(self.specs, out.decode().strip()))
        index, objects = paths
        self.tmp = tempfile.TemporaryDirectory(prefix="lineage-capture-")
        scratch_index = os.path.join(self.tmp.name, "index")
        if os.path.exists(index):
            shutil.copy2(index, scratch_index)
        os.mkdir(os.path.join(self.tmp.name, "objects"))
        alternates = [objects] + [a for a in os.environ.get("GIT_ALTERNATE_OBJECT_DIRECTORIES", "").split(os.pathsep) if a]
        self.env = dict(_inert(self.specs)[1].env, GIT_INDEX_FILE=scratch_index, GIT_OBJECT_DIRECTORY=os.path.join(self.tmp.name, "objects"),
                        GIT_ALTERNATE_OBJECT_DIRECTORIES=os.pathsep.join(alternates))
        return True

    def _run(self, *args):
        import subprocess
        gr, read = _inert(self.specs)
        settings = ("--literal-pathspecs", "-c", "core.safecrlf=false", "-c", "core.splitIndex=false")
        return subprocess.run(gr.argv(read, *args, settings=settings), env=self.env, stdin=subprocess.DEVNULL, capture_output=True)

    def _staged(self, path):
        """The blob the scratch index holds at path, or None."""
        r = self._run("ls-files", "-s", "-z", "--", path)
        entries = [rec.split(b"\t", 1)[0].split() for rec in r.stdout.split(b"\0") if rec]
        staged = [e[1].decode() for e in entries if len(e) == 3 and e[2] == b"0"]
        return staged[0] if r.returncode == 0 and len(staged) == 1 else None

    def _unwritten(self, path):
        """The blob the repository's own index holds at path, where the working-tree file is the one git last looked at:
        what it was then stored as, with no filter to ask. None where it was written since, is not tracked, or is one git
        does not look at (assume-unchanged, skip-worktree) or holds in conflict."""
        gr, read = _inert(self.specs)
        spec = "./" + path
        said = [_git(self.specs, *args) for args in (("rev-parse", "--show-prefix"), ("rev-parse", "--show-toplevel"),
                                                     ("ls-files", "-s", "-v", "-z", "--full-name", "--", spec), ("diff-files", "--no-relative", "--name-only", "-z", "--", spec))]
        if any(rc for rc, _ in said):
            return None
        prefix, top, out, written = (answer for _, answer in said)
        name = posixpath.normpath(os.fsdecode(prefix.removesuffix(b"\n")) + path)
        # By the times and the size the index holds, never by the content, which was stored before a filter covered it where
        # it is the blob's own. diff-files looks inside a file written in the second the index was, which those times tell too.
        if name in os.fsdecode(written).split("\0") and name not in gr._unwritten(read, os.fsdecode(top.removesuffix(b"\n")), [spec], None):
            return None
        for record in out.split(b"\0"):
            head, _, held = record.partition(b"\t")
            fields = head.decode("ascii", "replace").split()
            if os.fsdecode(held) == name and len(fields) == 4 and fields[0] == "H" and fields[1] != "160000" and fields[3] == "0":
                return fields[2]
        return None

    def blob(self, path, data):
        if self.env is None and not self._setup():
            return None
        gr, read = _inert(self.specs)
        try:
            covered = gr.filtered(read, [path])
        except gr.NotRun as exc:
            if self._run("add", "-f", "--", path).returncode != 0:
                return None  # outside the work tree, where no commit could store it
            raise LineageError(f"{path}: cannot tell whether a filter driver applies to it: {exc}")
        if covered:
            blob = self._unwritten(path)
            if blob is None:
                raise LineageError(f"{path}: a filter driver applies to it, and it was written since git last looked at it, or is not tracked, so the blob a commit would store for it cannot be told without running that driver; commit it, and start again")
            return blob
        held = self._staged(path) if b"\r" in data else None
        if held and _cat_blob(self.specs, held) is None:
            raise LineageError(_unfetched(self.specs, path))
        return self._staged(path) if self._run("add", "-f", "--", path).returncode == 0 else None


# --------------------------------------------------------------------------- the record

_ENTRY = re.compile(r"^\s*(?:-\s+)?(path|blob|version):\s*(.*?)\s*$")
_TOP = re.compile(r"^(upstreams|accepted):\s*(\[\s*\])?\s*(?:#.*)?$")
_COMMENT = re.compile(r"\s+#.*$")


def _eol_of(text):
    """The line ending the text's first line ends with: CRLF where it does, else LF."""
    i = text.find("\n")
    return "\r\n" if i > 0 and text[i - 1] == "\r" else "\n"


def _split_frontmatter(text):
    """(frontmatter lines or None, body, eol). The lines exclude the two '---' fences and carry no
    line ending; eol is the one the opening fence ends with, and the body is kept byte for byte. A
    closing fence with nothing after it -- not even a line ending -- still closes the frontmatter."""
    eol = _eol_of(text)
    if text.startswith("---" + eol):
        start = 3 + len(eol)
        end = text.find(eol + "---" + eol, start - len(eol))
        if end != -1:
            return text[start:end].split(eol) if end >= start else [], text[end + 2 * len(eol) + 3:], eol
        if text.endswith(eol + "---") and len(text) >= start + 3:
            end = len(text) - 3 - len(eol)
            return text[start:end].split(eol) if end >= start else [], "", eol
    return None, text, eol


def _blocks(fm):
    """{'upstreams': [...], 'accepted': [...]} parsed from frontmatter lines, the other lines, the set
    of the two keys present -- an empty flow list (`upstreams: []`, `[ ]`, with or without a trailing
    comment) is a key present with no entries -- and the index in the other lines where the first of
    them stood. A comment line inside a block, and a trailing comment on a value, are skipped: the
    script writes these blocks, and the next write drops them."""
    found = {"upstreams": [], "accepted": []}
    other = []
    seen = set()
    at = None
    current = None
    for line in fm:
        top = _TOP.match(line)
        if top:
            seen.add(top.group(1))
            if at is None:
                at = len(other)
            current = None if top.group(2) else top.group(1)
            continue
        if current and (line.startswith(" ") or line.startswith("-")) and line.strip():
            if line.strip().startswith("#"):
                continue
            m = _ENTRY.match(line)
            if not m:
                raise LineageError(f"unreadable {current} line: {line!r}")
            if line.lstrip().startswith("-"):
                found[current].append({})
            if not found[current]:
                raise LineageError(f"{current} entry without '-': {line!r}")
            val = m.group(2)
            if not val.startswith('"'):
                val = _COMMENT.sub("", val)
            if m.group(1) == "version":
                val = None if val in ("null", "~", "") else json.loads(val) if val.startswith('"') else val
            found[current][-1][m.group(1)] = val
            continue
        current = None
        other.append(line)
    return found, other, seen, at


def read_record(text):
    """({'upstreams': [...], 'accepted': [...]}, whether the text carries a record): each entry with its path and blob, None
    where a hand edit left one out, which is a link that cannot be checked or compared."""
    fm, _, _ = _split_frontmatter(text.removeprefix("\ufeff"))
    if fm is None:
        return {"upstreams": [], "accepted": []}, False
    found, _, seen, _ = _blocks(fm)
    for e in found["upstreams"] + found["accepted"]:
        e.setdefault("path", None)
        e.setdefault("blob", None)
    return found, "upstreams" in seen


def _render(name, entries, with_version, keep_empty=False):
    """The block's lines; an empty list renders `name: []` where keep_empty, else nothing."""
    if not entries:
        return [f"{name}: []"] if keep_empty else []
    out = [f"{name}:"]
    for e in entries:
        at = [f"{k}: {e[k]}" for k in ("path", "blob") if e.get(k)]  # one a hand edit left without either is kept as it stands
        if not at:
            continue
        out.append("  - " + at[0])
        out += ["    " + line for line in at[1:]]
        if with_version:
            v = e.get("version")
            out.append(f"    version: {json.dumps(v) if v is not None else 'null'}")
    return out


def _no_link(specs, path):
    """<path>, an input's, relative to specs, or a document's, absolute, as an absolute one; LineageError where it, or a folder on the way to it below
    specs, is a symbolic link (workflows-core:read-only-repos section 10): whoever committed that link chose the file a read or a
    write would reach. The message names the link by its own path, never by what it points to. A link in or above specs is the
    user's own and not asked, however path spells the way there; of a path outside specs its last name alone is asked."""
    full = os.path.abspath(os.path.join(specs, path))
    names, top = full.split(os.sep), os.path.realpath(specs)
    here = next((n for n in range(1, len(names)) if os.path.realpath(os.sep.join(names[:n]) or os.sep) == top), None)
    for n in range((here or len(names) - 1) + 1, len(names) + 1):
        if os.path.islink(os.sep.join(names[:n])):
            at = "".join(c if c.isprintable() else "\\u%04x" % ord(c) for c in ("/".join(names[here:n]) if here else full))
            raise LineageError(f"{at} is a symbolic link, so nothing is read or written through it: git keeps a link and never what it points to; put the file or the folder itself in the link's place")
    return full


def _read(specs, doc):
    with open(_no_link(specs, os.path.abspath(doc)), encoding="utf-8", newline="") as fh:
        return fh.read()


def _write(specs, doc, text):
    with open(_no_link(specs, os.path.abspath(doc)), "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def _write_record(specs, doc, upstreams=None, accepted=None):
    """Rewrite only the upstreams:/accepted: blocks of doc's frontmatter, where the first of them
    stood (at its end where neither did), in the frontmatter's own line ending; every other line and
    the body are kept byte for byte. None keeps a block as is."""
    text = _read(specs, doc)
    mark = "\ufeff" if text.startswith("\ufeff") else ""
    text = text[len(mark):]
    fm, body, eol = _split_frontmatter(text)
    if fm is None:
        fm, body = [], text
    found, other, seen, at = _blocks(fm)
    ups = found["upstreams"] if upstreams is None else upstreams
    acc = found["accepted"] if accepted is None else accepted
    # an upstreams: key is a record, even an empty one: written where given or already present
    keep_ups = upstreams is not None or "upstreams" in seen
    block = _render("upstreams", ups, True, keep_ups) + _render("accepted", acc, False)
    if at is None:
        while other and other[-1] == "":
            other.pop()
        at = len(other)
    lines = other[:at] + block + other[at:]
    _write(specs, doc, mark + "---" + eol + eol.join(lines) + eol + "---" + eol + body)


# --------------------------------------------------------------------------- subcommands

def capture(specs, ref, from_ref, from_disk):
    """Each input's path, blob id, Version, at_ref, the blob ref holds at that path now or None (moved), and ref_commit, the
    commit ref stands at now or None (_landed): from_ref, marked `taken`, read at ref; from_disk as the working tree holds it, its blob
    the one `git add` would store for it (_Adder), or, where git cannot add the path, its bytes hashed with the path. One
    behind a symbolic link is a LineageError (_no_link), whatever ref names."""
    out = []
    ref_commit = _commit(specs, ref)
    for path in from_ref:
        blob = _blob_at(specs, ref, path)
        if blob is None:
            raise LineageError(f"{path} is not on {ref}")
        out.append({"path": path, "blob": blob, "version": _version_any(path, _text_at(specs, blob, path)), "at_ref": blob, "ref_commit": ref_commit, "taken": True})
    with _Adder(specs) as adder:
        for path in from_disk:
            data = _read_input(specs, path)
            blob = adder.blob(path, data) or _hash_bytes(specs, data, path)
            if _read_input(specs, path) != data:
                raise LineageError(f"{path} changed while it was captured; capture it again")
            out.append({"path": path, "blob": blob, "version": _version_any(path, data.decode("utf-8", "replace")),
                        "at_ref": _blob_at(specs, ref, path), "ref_commit": ref_commit})
    return out


def _read_input(specs, path):
    try:
        with open(_no_link(specs, path), "rb") as fh:
            return fh.read()
    except OSError as exc:
        raise LineageError(f"cannot read {path}: {exc}")


def _version_any(path, text):
    kind = kind_of(path)
    return version_of(kind, text) if kind else None


def stamp(specs, ref, doc, captured):
    """Write upstreams: from a capture; carry forward each accepted entry still current at ref."""
    found, _ = read_record(_read(specs, doc))
    carried, dropped = [], []
    for e in found["accepted"]:  # a path outside its class is dropped unread (document-lineage §1)
        (carried if e.get("blob") and _path_in_class(e["path"]) and _blob_at(specs, ref, e["path"]) == e["blob"] else dropped).append(e)
    _write_record(specs, doc, upstreams=[{"path": c["path"], "blob": c["blob"], "version": c.get("version")} for c in captured],
                  accepted=carried)
    return {"stamped": doc, "carried": carried, "dropped": dropped}


def _above(specs, ref, text):
    """The documents a document of this text was built on, up its record's chain at ref -- what an acceptance it holds is
    about -- or None where it carries no record, as _conformance.md does, whose acceptances are about all it read."""
    found, has = read_record(text)
    if not has:
        return None
    seen, todo = set(), [e["path"] for e in found["upstreams"]]
    while todo:
        path = todo.pop()
        if path in seen or not _path_in_class(path):
            continue
        seen.add(path)
        kind = kind_of(path)
        blob = _blob_at(specs, ref, path) if kind and kinds()[kind]["covered"] else None
        if blob:
            todo += [e["path"] for e in read_record(_text_at(specs, blob, path))[0]["upstreams"]]
    return seen


def _need_ref(specs, ref):
    if not _commit(specs, ref):
        raise LineageError(f"no {ref} in {specs} to read the documents at")


def check(specs, ref, docs, output=None, accepted_from=()):
    """Walk from docs (paths relative to specs) up recorded upstreams through covered kinds. A link
    counts as accepted where output, or a document in accepted_from built on the link's downstream (_above),
    records it accepted — read from disk, or at ref where it is not on disk — and one whose upstream moved again since is
    judged by what moved after the newest copy accepted (_since). A ref that does not resolve is an error. walked lists
    every document the walk reached: each of docs, and each upstream a record it read names, wherever
    the ref holds that upstream. Each stale link carries `touches` and `unsure` (_judge). recommend is "stop" where any
    link's touches is not empty or cannot be told (None), else "neither" where any's unsure is not empty, else "proceed",
    and None with nothing stale. highest is the topmost document among the links that decided it, or among them all where
    it is "proceed"."""
    _need_ref(specs, ref)
    acc = []  # (the documents the acceptance is about -- None: every one --, path, blob)
    for src in ([output] if output else []) + list(accepted_from):
        rel = os.path.relpath(src, specs).replace(os.sep, "/")
        if os.path.lexists(src):
            text = _read(specs, src)
        else:
            blob = None if rel.startswith("../") else _blob_at(specs, ref, rel)
            text = _text_at(specs, blob, rel) if blob else None
        if text is None:
            continue
        about = None if src == output or _is_impl(src) else _above(specs, ref, text)
        acc += [(about, a["path"], a["blob"]) for a in _accepted_of_text(rel, text) if a.get("path") and a.get("blob")]

    def accepted(downstream, path, blob, recorded=None):
        """The copy of path accepted for downstream: blob where it is one, else the newest of those that first stood on ref after
        recorded, the copy downstream was built from -- an older one was accepted for an earlier text of downstream, and says
        nothing of this one -- or None. The order is ref's own line of commits, its first parents: a pull request's copy stands
        where it was merged, by a merge commit, a squash or a rebase, not where its commits were written."""
        blobs = {b for about, p, b in acc if p == path and (about is None or downstream in about)}
        if not blobs or blob in blobs:
            return blob if blobs else None
        held = _held(specs, ref, path, "--first-parent")
        since = {b: n for n, b in enumerate(dict.fromkeys(reversed(held)))}  # by first appearance
        return next((b for b in held if b in blobs and recorded in since and since[b] > since[recorded]), None)

    res = {"stale": [], "missing": [], "absent": [], "accepted": [], "highest": None, "top_missing": None,
           "recommend": None}
    best = None  # (depth, document) of the topmost missing record
    at = []  # the depth of each stale link, beside res["stale"]
    seen = set()

    def walk(doc, depth):
        nonlocal best
        if doc in seen:
            return
        seen.add(doc)
        kind = kind_of(doc)
        if kind is None or not kinds()[kind]["covered"]:
            return
        blob = _blob_at(specs, ref, doc)
        if blob is None:
            res["absent"].append({"downstream": None, "upstream": doc})
            return
        found, has = read_record(_text_at(specs, blob, doc))
        if not has:
            if accepted(doc, doc, blob) == blob:
                res["accepted"].append({"missing": doc, "blob": blob})
            else:
                res["missing"].append({"doc": doc, "blob": blob})
                if best is None or depth > best[0]:
                    best = (depth, doc)
            return
        for n, e in enumerate(found["upstreams"], 1):
            up = e["path"]
            if not _path_in_class(up):  # never read, walked or printed: not checkable, by its place (§6 step 3)
                res["stale"].append({"downstream": doc, "upstream": None, "entry": n, "unchecked": "path",
                                     "recorded": {"blob": e.get("blob"), "version": e.get("version")}, "current": None,
                                     "added": [], "changed": [], "withdrawn": [], "unavailable": True, "accepted_copy": None})
                at.append(depth)
                continue
            cur = _blob_at(specs, ref, up)
            if cur is None:
                res["absent"].append({"downstream": doc, "upstream": up})
                continue
            if cur != e["blob"]:
                how = kinds()[kind].get("altitude"), _skip_set(specs, ref, up)
                link = _link(specs, ref, doc, e, up, cur, *how)
                if link is not None:
                    if not _since(specs, ref, link, accepted(doc, up, cur, e["blob"]), *how):
                        res["accepted"].append({"downstream": doc, "upstream": up, "blob": cur})
                    else:
                        res["stale"].append(link)
                        at.append(depth)
            walk(up, depth + 1)

    for d in docs:
        walk(d, 0)
    res["walked"] = sorted(seen)
    _judge(specs, ref, res, os.path.relpath(output, specs).replace(os.sep, "/") if output else None)
    if res["stale"]:
        matter = [i for i, s in enumerate(res["stale"]) if s["touches"] != []]
        res["recommend"] = "stop" if matter else "neither" if any(s["unsure"] for s in res["stale"]) else "proceed"
        matter = matter or [i for i, s in enumerate(res["stale"]) if s["unsure"]]
        top = max(matter or range(len(at)), key=lambda i: at[i])  # the first of the topmost
        d = res["stale"][top]["downstream"]
        res["highest"] = {"downstream": d, "reviser": kinds()[kind_of(d)]["reviser"]}
    if best is not None:
        d = best[1]
        res["top_missing"] = {"doc": d, "reviser": kinds()[kind_of(d)]["reviser"]}
    return res


def _skip_set(specs, ref, up):
    """The item keys an upstream's kind row names in a file beside it (`skip_items_in`) — the
    grounding's baseline findings, by id in grounding/baselines.md — read at ref. A missing file
    names none, and a line naming no id adds nothing."""
    kind = kind_of(up)
    spec = kinds()[kind].get("skip_items_in") if kind else None
    if not spec:
        return frozenset()
    beside = posixpath.join(posixpath.dirname(up), spec["file"])
    blob = _blob_at(specs, ref, beside)
    text = _text_at(specs, blob, beside) if blob else ""
    rx = re.compile(r"^\s*(?:-\s+)?%s:\s*\[([A-Z]+#\d+)\]" % re.escape(spec["field"]), re.M)
    return frozenset(f"[{m}]" for m in rx.findall(text))


def _link(specs, ref, doc, entry, up, cur, altitude=None, skip=frozenset(), cur_text=None):
    kind = kind_of(up)
    cur_text = _text_at(specs, cur, up) if cur_text is None else cur_text
    old_text = _recorded(specs, ref, up, entry["blob"])
    link = {"downstream": doc, "upstream": up,
            "recorded": {"blob": entry["blob"], "version": entry.get("version")},
            "current": {"blob": cur, "version": _version_any(up, cur_text)},
            "added": [], "changed": [], "withdrawn": [], "unavailable": old_text is None}
    if old_text is None:
        return link
    diff = compare(kind, old_text, cur_text, altitude, skip) if kind else _compare_plain(old_text, cur_text)
    if not any(diff.values()):
        return None
    link.update(diff)
    return link


def _since(specs, ref, link, base, altitude, skip):
    """Narrow a stale link to what moved after base, the copy of its upstream an acceptance names, and whether anything did.
    An item is left out where that copy and the current one agree on it, and one put back as the recorded copy held it is
    none of the link's to begin with. With no base, or a copy the clone does not hold, the link stands as it is."""
    link["accepted_copy"] = None
    up, cur = link["upstream"], link["current"]["blob"]
    if base == cur:
        return False
    since = _link(specs, ref, link["downstream"], {"blob": base}, up, cur, altitude, skip) if base else None
    if link["unavailable"] or base is None or since and since["unavailable"]:
        return True
    after = {key for how in ("added", "changed", "withdrawn") for key in since[how]} if since else set()
    for how in ("added", "changed", "withdrawn"):
        link[how] = [key for key in link[how] if key in after]
    link["accepted_copy"] = {"blob": base, "version": _version_any(up, _cat_blob(specs, base) or "")}
    return any(link[how] for how in ("added", "changed", "withdrawn"))


_CITED = re.compile(r"\[[A-Z]+#?\d+(?:/[A-Z]+\d+)*\](?:/\[[A-Z]+\d+(?:/[A-Z]+\d+)*\])*")
_DASH = "-‐‑‒–—―−~→⇒"
_RANGE = re.compile(r"(?:^|[\s)])(?:[%s]|->|to|through|thru|until|till)\s*$|^\s*[%s]\s*$" % (_DASH, _DASH))
_UP_TO = re.compile(r"\b(?:up to(?: and including)?|through|thru|until|till)\s*$", re.I)
_DASH_ID = re.compile(r"\b(?:US|AC|SMC?|UC|FR|AD)-\d+")  # the form ids had once: named, and not read
_OPEN_END = re.compile(r"^[\s,;(—–-]*(?:etc\b|\u2026|\.{2,}|(?:&\s*|and\s+)(?:up|following|later|onwards?|above)\b|et\s+seq\b|or\s+(?:later|above|higher)\b|ff?\b|onwards?\b)|^\s*(?:\+|[—–-])\s*$|^\+", re.I)
# what may leave it open there, or open a gloss: the rest of a story beside it is then undecided
_OPEN_LAST = re.compile(r"^[\s,;(—–-]*(?:through\b|to the\b|up to\b|until\b|plus\b|and\b(?!\s+(?:nothing|no\s+other|(?:all\s+)?(?:of\s+)?(?:its|their)\s+(?:acceptance\s+)?criteria\b)))", re.I)
_BETWEEN = re.compile(r"\b(?:between|from)\s*$", re.I)
_BARE_LIST = re.compile(r"^(?:\s*(?:[-*+]|\d+[.)])\s)?(?:[\s,;:/&|()*_`.+—–-]|and\b)*$")  # a line with its ids taken out
_WIDE = re.compile(r"\b(?:all|whole|entire|every\w*|each|rest|remain\w*|other\w*|story|stories)\b", re.I)
# What a Covers line says where it takes a whole set of what a PRD holds (_takes_a_set): a quantifier with a noun for such a set
# at most three words on, the last it reaches there, or the PRD itself; a pronoun for whatever the line does not name; and one
# set right against an id, or against the list a line opens
_SET = re.compile(r"\b(?:(?P<many>all|every|each|any|both|whole|entire|full|complete|remaining|remainder|other|(?-i:the rest))|everything|anything)"
                  r"(?:\s+(?!its\b|their\b)[\w-]+){0,3}\s+(?P<noun>PRD(?!-?\d)|requirements?|criteri(?:a|on)|stories|story)\b"
                  r"|\b(?:(?<!of )(?<!in )(?<!from )the\s+PRD(?!-?\d)|PRD\s+scope)\b", re.I)
_ELSE = re.compile(r"\b(?:everything|anything|all)\s+else\b|\ball\s+(?:of\s+)?(?:the\s+)?(?:rest|others)\b|\bthe\s+others\b"
                   r"|(?-i:\bthe rest\b)(?=\s*(?:[(,;:.\u2014\u2013]|$))|^[\s,(+&]*(?:and|among)\s+others\b", re.I)
# and where the words after the set say whose it is: `of [US#1]`, or `: [US#1], [US#2]`, the ids it is made of
_WHOSE = r"\s+(?:of|in|for|from|under|on)(?:\s+(?:the|this|user))*(?:\s+(?:stor(?:y|ies)|requirements?|criteri(?:a|on)))?\s*[:(*_`]*$"
_AGAINST = re.compile(r"\ball(?:\s+of\s+(?:it|them))?\s+(?:but|except|save|bar|minus|without|not|that)\b|\b(?:everything|anything|whatever)(?!%s)"
                      r"(?:(?:\s+(?:but|except|save|bar|not|for|the|these|those|this|following))*\s*[,;:(]|(?:\s+[\w.'-]+){1,3}\s*$|(?P<next>\s*$))" % _WHOSE, re.I)
_ITS = re.compile(_WHOSE, re.I)
# the words by which a line that opens a list says that the list is what it leaves out
_OPENS_LESS = re.compile(r"\b(?:but|except\w*|excluding|excluded|exclusions?|other than|apart from|aside from|without|minus|save|besides|not)\b", re.I)
_LISTED = re.compile(r"^\s*(?::|[\u2014\u2013]|-\s)?\s*[(*_`]*$")
_HASH_ID = re.compile(r"\b[A-Z]+#\d+")
_LEVELS = {"U": 0, "AC": 1, "TC": 2}


def _part(part):
    """One component of an id, a zero before its number dropped: 'U01' is 'U1', and 'US#01' 'US#1'."""
    return re.sub(r"^([A-Z]+#?)0+(?=\d)", r"\1", part)


def _id_path(cited):
    """An id path as a tuple -- '[U01/AC01]' and '[U01]/[AC01]' alike ('U1', 'AC1'), '[AC#4]' ('AC#4',)."""
    return tuple(_part(x) for x in re.findall(r"[A-Z]+#?\d+", cited))


def _id_paths(cited):
    """The id paths one citation names: '[U01/AC01]/[AC02]' is two criteria of one story, '[U01]/[U02]' two stories."""
    out, path = [], ()
    for part in _id_path(cited):
        level = _LEVELS.get(re.match(r"[A-Z]+", part).group(0)) if "#" not in part else None
        if path and (level is None or level < len(path)):
            out.append(path)
            path = path[:level or 0]
        path += (part,)
    return out + [path]


def _line_ids(line, covers=False):
    """The id paths a line cites, or None where a form it holds can name more than its ids: a range, an id outside brackets
    and, on a line of Covers, a list left open. Whatever else it says beside them is read as a gloss."""
    parts = _CITED.split(line)
    found = [_id_paths(m) for m in _CITED.findall(line)]
    rest = " ".join(parts)
    if _HASH_ID.search(rest) or _DASH_ID.search(rest) or re.search(r"\bU\d+\b", rest):
        return None
    series = [re.match(r"[A-Z]+#?", ids[-1][-1]).group(0) for ids in found]
    for i, gap in enumerate(parts[1:]):
        last = i + 1 == len(found)
        if covers and _OPEN_END.match(gap) and (last or gap.strip() not in "+—–-"):
            return None
        if not last and (re.search(r"\u2026|\.{2,}", gap) or series[i] == series[i + 1]
                         and (_UP_TO.search(gap) or covers and _BETWEEN.search(parts[i]) or not re.search(r"[,;]", gap) and _RANGE.search(gap))):
            return None
    return [p for ids in found for p in ids]


def _takes_a_set(line):
    """Before which of its ids, by number, a line of Covers takes a whole set of what the PRD holds: `all stories, [US#1]
    deferred`, `[US#1] and the rest of the PRD`, `everything except [US#1]`; None where it takes none, or says whose set it is:
    `all criteria of [US#1]`, `all stories: [US#1], [US#2]`, and what is said of the story just named, `[US#1] (all criteria)`.
    How it words what it leaves out is not read, save beside a bare `all`, `everything` or the like, which name no set, and on a
    line with no id, which opens a list: `Every story except:` takes a set, and `All stories below:` means the list."""
    gaps, ids = _CITED.split(line), _CITED.findall(line)
    if not ids and not _OPENS_LESS.search(line):
        return None
    for n, gap in enumerate(gaps):
        alone = n < len(ids) and all(_BARE_LIST.match(g) for g in gaps[n + 1:])  # ids and separators to the end of the line
        for m in _SET.finditer(gap):
            if n and m.group("noun") is None:
                continue  # `[US#1] (see the PRD)`: after an id, the PRD alone is where the reader is sent
            many, noun, tail = m.group("many"), (m.group("noun") or "PRD").lower(), gap[m.end():]
            of_a_story = n and (noun.startswith("criteri") or noun == "story" and not re.match("every|each|any|other", many or "", re.I))
            listed = many and noun != "prd" and _LISTED.match(tail) and (":" in tail or alone)
            if not of_a_story and not listed and not _ITS.match(tail):
                return n
        m = _AGAINST.search(gap) if not n or n < len(ids) and re.match(r"\[(?:US#|U)\d+\]$", ids[n]) else None
        if _ELSE.search(gap) or m and not (alone and m.group("next") is not None):
            return n
    return None


_Epic = collections.namedtuple("_Epic", "ids covers out loose wide beside wider", defaults=(frozenset(), frozenset(), frozenset(), False))
_Epic.__doc__ = """The id paths an Epic cites outside its Out of scope, those its Covers cites, and those its Out of scope names; of its
Covers', those on a line that says anything beside its ids (loose), those beside a word such as `all` or `rest` (wide), and those
after a whole set its line takes, or in the list such a line opens (beside); and whether any line of it takes one (wider)."""


def _epic_ids(text):
    """The _Epic of an epic.md, or None where its ids cannot be told: no `## Covers`, a line of it naming no id, a line
    _line_ids cannot read, a [[link]] holding an id, or a criterion or test case with no story, or no criterion, before it.
    HTML comments and other links are left out, an id in a heading counts, and an indented line goes on the one above."""
    lines, section, skip, loose, wide = [], None, None, set(), set()  # lines: [where it stands, text]
    for line in re.sub(r"<!--.*?-->", "", _strip_frontmatter(text), flags=re.S).split("\n"):
        line = re.sub(r"\[\[([^\]]*)\]\]", lambda m: "US#0" if _HASH_ID.search(m.group(1)) else "", line)  # an id no list can hold
        h = HEADING.match(line)
        if h:
            depth, name = len(h.group(1)), line[len(h.group(1)):].strip()
            if skip is not None and depth <= skip:
                skip = None
            if name.rstrip(":").lower() == "out of scope":
                skip = depth
            if depth <= 2:
                section = name.rstrip(":").lower()
            if not _CITED.search(name):
                lines.append(["head", ""])  # it ends the list a line above it opened
                continue
        elif not line.strip():
            continue
        where = "out" if skip is not None else "covers" if section == "covers" else "text"
        if not h and line[0] in " \t" and not re.match(r"\s*(?:[-*+]|\d+[.)])\s", line) and lines and lines[-1][0] == where:
            lines[-1][1] += " " + line.strip()
        else:
            lines.append([where, line])
    ids, beside, opened, wider = {"out": set(), "covers": set(), "text": set()}, set(), False, False
    for where, line in lines:
        if where == "head":
            opened = False
            continue
        got = _line_ids(line, where == "covers")
        if where == "out":  # what it names in a form that cannot be read is no evidence either way
            ids["out"].update(got or ())
            continue
        if got is None or where == "covers" and not got and not line.rstrip().endswith(":"):
            return None
        ids[where].update(got)
        if where == "covers":
            at = _takes_a_set(line)
            wider = wider or at is not None
            opened = opened and bool(got) or not got and at is not None  # "Every story except:", and the list under it
            if opened or at is not None:
                beside.update(p for c in _CITED.findall(line)[at or 0:] for p in _id_paths(c))
        said = _CITED.sub(" ", line)
        if where == "covers" and not _BARE_LIST.match(said):
            loose.update(got)
            if _WIDE.search(said) or _OPEN_LAST.match(_CITED.split(line)[-1]):
                wide.update(got)
    cited = ids["covers"] | ids["text"]
    if not ids["covers"] or any("#" not in i[0] and not i[0].startswith("U") or len(i) == 2 and i[1].startswith("TC") for i in cited):
        return None
    return _Epic(frozenset(cited), frozenset(ids["covers"]), frozenset(ids["out"]), frozenset(loose), frozenset(wide), frozenset(beside), wider)


def epic_cites(text):
    """The id paths an epic.md cites outside its Out of scope, or None where they cannot be told (_epic_ids)."""
    got = _epic_ids(text)
    return got and set(got.ids)


_UNDER_LABEL = re.compile(r"^\s*[-*]\s+\[([A-Z]+#\d+)\]")


# a bold line that opens with a story's id and is no label the kind table knows: what stands under it is no story's we can tell
_LIKE_LABEL = re.compile(r"^\s*(?:[-*+]\s+)?\*\*(?:For\s+)?(?:(?:the\s+)?stor(?:y|ies)\s+)?\[?US#\d+")


def _stories(*texts):
    """A PRD's criterion, or another item listed so, -> the stories whose `**For [US#n] …**` label it stands under
    (prd-format's Spine), in any of the copies given: one moved to another story concerned both."""
    out, label_rx = {}, re.compile(kinds()["prd"]["label"])
    for text in texts:
        stories = set()
        for line in text.split("\n"):
            label, item = label_rx.match(line), _UNDER_LABEL.match(line)
            if label:
                stories = _named(label.group(1))
            elif HEADING.match(line) or _LIKE_LABEL.match(line):
                stories = set()
            elif item and stories:
                out.setdefault(_part(item.group(1)), set()).update(stories)
    return out


def _named(text):
    """The PRD and ARD ids a text names, those a range of them runs through included."""
    found = list(_HASH_ID.finditer(text))
    out = {_part(m.group(0)) for m in found}
    for a, b in zip(found, found[1:]):
        (x, i), (y, j) = (m.group(0).split("#") for m in (a, b))
        if x == y and 1 < int(j) - int(i) <= 50 and re.fullmatch(r"\]?\s*(?:[-–—~…]|\.{2,3}|to|through|thru)\s*\[?", text[a.end():b.start()]):
            out.update(f"{x}#{n}" for n in range(int(i), int(j)))
    return out


class _Up:
    """What an upstream says of its own items: stories (_stories); joined -- a criterion -> the stories it stands under now and
    did not; names -- item key -> the PRD ids its text names, in either copy; prd -- a PRD item's id -> the ids its text
    names, and those they lead to (_closed) -- and, of a PRD, the ids the specification beside it leads to: linked, those the specification items the Epic
    cites name; near, those a story above a cited criterion names; elsewhere, those only other stories name. said holds
    every PRD id a specification names, whose silence on one is no evidence of whose it is."""

    def __init__(self, stories=None, names=None, linked=(), near=(), elsewhere=(), joined=None, prd=None):
        self.stories, self.names, self.joined, self.prd = stories or {}, names or {}, joined or {}, prd or {}
        self.linked, self.near = set(linked), set(near)
        self.elsewhere = set(elsewhere) - self.linked - self.near
        self.said = set().union(*self.names.values())


def _whole(epic, stories):
    """The PRD stories an Epic covers whole: its Covers cites them beside none of their own criteria, and not after a set its line takes,
    where the line may leave them out."""
    heads = {i[0] for i in epic.covers - epic.beside}
    return {h for h in heads if h.startswith("US#") and not any(h in stories.get(x, ()) for x in heads)}


def _vague(story, epic, stories):
    """Whether what an Epic's Covers takes of a story cannot be told from its ids: it cites the story beside its criteria on a
    line that says more than ids, or criteria of it alone beside a word such as `all` or `rest`."""
    its = {c for c in epic.covers if c[0] == story or story in stories.get(c[0], ())}
    return bool(its & (epic.loose if (story,) in its else epic.wide))


def _bears(key, added, epic, up, also=frozenset()):
    """How a moved item bears on an Epic (_Epic), <also> the ids a document of its folder cites: "yes" where they, or the
    specification items the Epic cites, name the item, one above it or one beneath it -- a PRD story being above each of
    its criteria -- or where the Epic covers its story whole; "no" where something written shows it is another's: the Epic's
    Out of scope, its Covers taking the item's story in part or not at all, a specification story it does not cite; else
    "unsure", an item in no story that names none among them, and every other item where its Covers takes a whole set."""
    path = _id_path(key)
    head = path[0]
    cited = epic.ids | {(x,) for x in up.linked} | {(_part(x),) for x in also}
    heads, stories = {c[0] for c in cited}, up.stories
    if any(path[:len(c)] == c[:len(path)] or head in stories.get(c[0], ()) for c in cited):
        return "yes"
    prd = {h for h in heads if "#" in h and not h.startswith("AD#")}
    both = any("#" not in i[0] for i in epic.ids)  # it cites specification items: what it takes of the PRD is not all in its text
    whole, named = _whole(epic, stories), set(up.names.get(key, ()))
    named = _follow(named, up.prd, stories)
    above = set().union(*(stories.get(h, ()) for h in heads))  # the stories a cited criterion stands under
    leads = set().union(*(up.prd.get(h, ()) for h in prd if not h.startswith(("US#", "AC#"))))  # what a cited requirement implements
    if not any(c[0].startswith(("US#", "AC#")) for c in epic.covers):
        above |= {n for n in leads if n.startswith("US#")}  # it says whom it serves only through its requirements
    of = {n for n in named if n.startswith("US#")}.union(*(stories.get(n, ()) for n in named))
    serves = bool(named & prd or of & (whole | above))
    if head.startswith("AD#"):
        return "unsure"  # a decision binds a requirement that does not name it
    if "#" not in head:
        if not both or epic.wider or added and head in heads:
            return "unsure"
        # a specification names the criteria and requirements it serves, and has no reason to name a use case or a metric
        takes = {h for h in prd if h.startswith(("AC#", "FR#"))} | {c for c, its in stories.items() if its & whole}
        its = {c for c in epic.covers if c[0] == head}
        return "unsure" if its & epic.wide or prd and (serves or not named or takes - up.said) else "no"
    if not prd:
        return "unsure"
    mine, joined = stories.get(head, set()), up.joined.get(head, set())
    if (head,) in epic.out:
        return "unsure" if mine & whole else "no"
    if (mine - joined if not added else set()) & whole:
        return "yes"
    if (mine if added else joined) & (heads | above | whole):
        return "unsure"  # no Epic can cite an id made after it, or name a criterion under a story it joined later
    if mine & {h for h in heads if (h,) not in epic.covers}:
        return "unsure"  # a story its text or its own documents name, and its Covers does not
    if head in leads or mine & leads & above or any(_vague(m, epic, stories) for m in mine):
        return "unsure"
    if mine and not mine & above and all((m,) in epic.out for m in mine):
        return "no"
    if serves or epic.wider:
        return "unsure"
    if not both:
        return "no" if mine or of or head.startswith("US#") else "unsure"
    if not mine and (head.startswith("AC#") or added and not head.startswith("US#")):
        return "unsure"
    if added and head.startswith("US#"):
        return "no"
    others = {n for n in up.elsewhere if n == head or head in stories.get(n, ()) or added and n in mine}
    return "no" if others and head not in up.near else "unsure"


def _leads_to(epic, text):
    """linked, near and elsewhere (_Up) of the PRD-level specification beside a PRD, for an Epic citing its items. Where one
    it cites names no PRD id, itself or beneath it, what the Epic takes of the PRD is not all known, and elsewhere is empty."""
    linked, near, elsewhere = set(), set(), set()
    cited = [c for c in epic.ids if "#" not in c[0]]
    silent = set(cited)
    for key, value in (items("specification", text) if cited and text else {}).items():
        if not key.startswith("[") or value == WITHDRAWN:
            continue
        path = _id_path(key)
        to = (linked if any(path[:len(c)] == c for c in cited) else near if any(c[:len(path)] == path for c in cited) else elsewhere)
        found = {n for n in _named(_text_of(value)) if not n.startswith("AD#")}
        to |= found
        if found:
            silent -= {c for c in cited if path[:len(c)] == c}
    return linked, near, set() if silent else elsewhere


def _names(kind, *texts):
    """Item key -> the PRD ids its text names in any of the copies given, its own left out; an item of a specification that
    names none takes those its whole story names."""
    out = {}
    for text in texts:
        for key, value in items(kind, text).items():
            if key.startswith("[") and value != WITHDRAWN:
                out.setdefault(key, set()).update(n for n in _named(_text_of(value)) if not n.startswith("AD#") and (n,) != _id_path(key))
    if kind == "specification":
        family = {}
        for key, named in out.items():
            family.setdefault(key.split("/")[0], set()).update(named)
        out = {k: v or family[k.split("/")[0]] for k, v in out.items()}
    return out


def _follow(named, closed, stories):
    """These ids and what they lead to: a use case, a requirement or a metric among them adds what it names, save where it
    leads to a story these ids name themselves -- a requirement that names its stories is believed, and one that names a
    use case of another story beside them serves that story too."""
    def told(ids):
        return {n for n in ids if n.startswith("US#")}.union(*(stories.get(n, ()) for n in ids))
    own = told(named)
    return set(named).union(*(closed.get(n, ()) for n in named if not n.startswith(("US#", "AC#")) and not told(closed.get(n, ())) & own))


def _closed(names, stories):
    """A PRD item's id -> the ids its text names, and what they lead to (_follow)."""
    names = {k[1:-1]: set(v) for k, v in names.items()}
    for _ in names:
        after = {k: _follow(v, names, stories) for k, v in names.items()}
        if after == names:
            break
        names = after
    return names


def _says(kind, copies, prd, spec, epic):
    """The _Up of an upstream of this kind, read against an Epic: its two copies, and the texts of the PRD and the PRD-level
    specification it stands beside."""
    if kind == "prd":
        was, now, names = _stories(copies[0]), _stories(copies[1]), _names(kind, *copies)
        return _Up(_stories(*copies), names, *_leads_to(epic, spec), joined={k: v - was[k] for k, v in now.items() if k in was}, prd=_closed(names, _stories(*copies)))
    if kind == "specification":
        return _Up(_stories(prd), _names(kind, *copies), prd=_closed(_names("prd", prd), _stories(prd)))
    return _Up()


def _same_folder(a, b):
    """Whether two paths stand in one folder, whichever form each writes an accented name in."""
    import unicodedata
    a, b = (unicodedata.normalize("NFC", posixpath.dirname(x)) for x in (a, b))
    return a == b


def _judge(specs, ref, res, output=None):
    """Give each stale link `touches` and `unsure` (document-lineage §6 step 3), read by the ids of the Epic it bears on:
    its own downstream where that is an epic.md, else the one Epic the walk reached, a document of whose own folder adds
    the PRD and ARD ids its text cites, or, where the walk reached none, output, the epic.md the run rewrites. touches: the
    moved items _bears says yes to; unsure: those it cannot say, and text moved outside every item. Both are None where no Epic's ids can be read against the link: no Epic or several, an Epic
    whose ids _epic_ids cannot tell, a copy not comparable, an upstream whose kind row has no `epic_ids`, or one in the
    Epic's own folder, whose ids are its own series, which the Epic does not name."""
    def text_of(path):
        blob = _blob_at(specs, ref, path)
        return _text_at(specs, blob, path) if blob else ""

    epics = [d for d in res["walked"] if kind_of(d) == "epic"] or [d for d in [output] if d and kind_of(d) == "epic"]
    cites = {}
    for link in res["stale"]:
        link["touches"] = link["unsure"] = None
        down, up = link["downstream"], link["upstream"]
        kind = kind_of(up) if up else None
        doc = down if kind_of(down) == "epic" else epics[0] if len(epics) == 1 else None
        if kind is None or not kinds()[kind].get("epic_ids") or doc is None or link["unavailable"] \
                or _same_folder(up, doc):
            continue
        if doc not in cites:
            cites[doc] = _epic_ids(text_of(doc))
        epic = cites[doc]
        if epic is None:
            continue
        own = down != doc and _same_folder(down, doc)
        also = frozenset(_named(text_of(down))) if own else frozenset()
        copies = _cat_blob(specs, link["recorded"]["blob"]) or "", text_of(up)
        beside = posixpath.dirname(up)
        says = _says(kind, copies, text_of(posixpath.join(beside, "prd.md")), text_of(posixpath.join(beside, "specification.md")), epic)
        link["touches"], link["unsure"] = [], []
        for key in _in_order(link["added"] + link["changed"] + link["withdrawn"]):
            how = _bears(key, key in link["added"], epic, says, also) if key.startswith("[") else "unsure"
            if how != "no":
                link["touches" if how == "yes" else "unsure"].append(key)


def _compare_plain(old, new):
    same = " ".join(_strip_frontmatter(old).split()) == " ".join(_strip_frontmatter(new).split())
    return {"added": [], "changed": [] if same else ["§file"], "withdrawn": []}


# /implement-only, as is _accept_into_block's error: /fix writes a block of its own but never calls accept.
_IMPL_BLOCK = re.compile(r"^## \d{4}-\d{2}-\d{2} \u2014 /implement\b", re.M)


def _is_impl(path):
    return os.path.basename(path) == "implementation.md"


def _impl_accepted(text):
    """Every accepted entry recorded inside implementation.md's blocks: an entry's `accepted:` field
    and the `- path:` / `blob:` lines indented under it."""
    out, indent = [], None
    for line in text.splitlines():
        m = re.match(r"^(\s+)accepted:\s*$", line)
        if m:
            indent = len(m.group(1))
            continue
        if indent is None:
            continue
        if not line.strip() or len(line) - len(line.lstrip(" ")) <= indent:
            indent = None
            continue
        e = _ENTRY.match(line)
        if not e or e.group(1) == "version":
            raise LineageError(f"unreadable accepted line: {line!r}")
        if line.lstrip().startswith("-"):
            out.append({})
        if not out:
            raise LineageError(f"accepted entry without '-': {line!r}")
        out[-1][e.group(1)] = e.group(2)
    return out


def _accepted_of_text(path, text):
    """The accepted entries a document of this text records: its frontmatter's, or implementation.md's blocks'."""
    return _impl_accepted(text) if _is_impl(path) else read_record(text)[0]["accepted"]


def _accept_into_block(specs, doc, checked):
    """implementation.md: the run's own block -- the last one, written just before -- gains an
    `accepted:` field listing each stale link and missing record this run went on past. Links an
    earlier run accepted stay in that run's block, which check reads too."""
    text = _read(specs, doc)
    if not _IMPL_BLOCK.search(text):
        raise LineageError(f"{doc} holds no /implement block to record the acceptance in")
    new = [(s["upstream"], s["current"]["blob"]) for s in checked.get("stale", []) if s.get("upstream") is not None]
    new += [(m["doc"], m["blob"]) for m in checked.get("missing", [])]
    added, seen = [], set()
    for path, blob in new:
        if (path, blob) not in seen:
            seen.add((path, blob))
            added.append({"path": path, "blob": blob})
    if added:
        lines = ["  accepted:"] + [l for a in added for l in (f"    - path: {a['path']}", f"      blob: {a['blob']}")]
        i = text.rstrip("\r\n").rfind("\n")  # the line ending of the file's last line decides
        eol = "\r\n" if i > 0 and text[i - 1] == "\r" else "\n"
        _write(specs, doc, text.rstrip("\r\n") + eol + eol.join(lines) + eol)
    return {"accepted": doc, "added": added}


def accept(specs, doc, checked):
    """Append accepted entries for each stale link (its upstream at its current blob), each missing
    record (that document at its blob) and each link the check found already accepted, de-duplicated.
    implementation.md records them in its last block instead (_accept_into_block)."""
    if _is_impl(doc):
        return _accept_into_block(specs, doc, checked)
    found, _ = read_record(_read(specs, doc))
    entries = list(found["accepted"])
    keys = {(e["path"], e["blob"]) for e in entries}
    # a link not checkable names no path, and is never accepted (document-lineage §5 step 2)
    new = [(s["upstream"], s["current"]["blob"]) for s in checked.get("stale", []) if s.get("upstream") is not None]
    new += [(m["doc"], m["blob"]) for m in checked.get("missing", [])]
    # links an earlier run accepted, which the check suppressed: kept across a rewrite of the document
    new += [(a.get("upstream") or a.get("missing"), a["blob"]) for a in checked.get("accepted", [])]
    added = []
    for path, blob in new:
        if (path, blob) not in keys:
            keys.add((path, blob))
            entries.append({"path": path, "blob": blob})
            added.append({"path": path, "blob": blob})
    _write_record(specs, doc, accepted=entries)
    return {"accepted": doc, "added": added}


def _at_ref(entry):
    """The default branch's blob of a captured path when it was captured; the blob read, in a file with no at_ref."""
    return entry.get("at_ref", entry["blob"])


def _held(specs, ref, path, *flags):
    """The blobs ref's history holds at <path>, newest first, one put back standing at each of its places, on whichever side of a
    merge: git leaves out by default the side a merge did not take, and what a merge commit alone wrote. -m shows the second
    and, on git 2.54, the first too, so no test fails there without --full-history; it stays because it is the flag git
    documents for the first, and an older git was not tried."""
    rc, out = _git(specs, "log", "--format=", "--raw", "-m", "--full-history", *flags, "--no-abbrev", "--no-renames", ref, "--", *_forms(path), settings=(*_AS_SPELLED, *_EACH_PARENT))
    if rc != 0 and ".." not in path.split("/") and _commit(specs, ref):  # a folder of the history this clone lacks
        raise LineageError(_unfetched(specs, path))
    lines = [line.split() for line in out.decode("utf-8", "replace").splitlines() if line.startswith(":")] if rc == 0 else []
    return [blob for line in lines for blob in (line[3], line[2])]


def _was_at(specs, ref, path, blob):
    """Whether ref held <blob> at <path> in an earlier commit: a copy read from a checkout behind it, never an edit."""
    return blob in _held(specs, ref, path)


def _landed(specs, ref, captured, doc):
    """The documents ref gained since the capture that <doc> would have been built from: of a kind its kind takes, in a folder
    the run reads an input in, its own, the PRD folder above it where its own is an Epic's, or one's grounding/, and none the
    run read. One of doc's own kind beside it is none. Where the clone lacks the capture's commit, nothing can be told."""
    import unicodedata
    takes = kinds()[kind_of(doc)].get("takes") if doc and kind_of(doc) else None
    then = next((e["ref_commit"] for e in captured if e.get("ref_commit")), None)
    if not takes or then is None or _git(specs, "cat-file", "-e", then + "^{commit}")[0] != 0:
        return []
    doc = os.path.relpath(os.path.join(specs, doc), specs).replace(os.sep, "/")
    own = posixpath.dirname(doc)
    epics = posixpath.basename(own).startswith("EPIC-") or _blob_at(specs, ref, own + "/epic.md")
    read = {unicodedata.normalize("NFC", p) for p in [doc] + [e["path"] for e in captured]}
    folders = {posixpath.dirname(p).removesuffix("/grounding") for p in read | ({own} if epics else set())} - {""}
    out = []

    def names(at, folder):
        tree = _blob_at(specs, at, folder)
        rc, text = _git(specs, "ls-tree", "-z", "--name-only", tree) if tree else (1, b"")
        return {unicodedata.normalize("NFC", n) for n in text.decode("utf-8", "replace").split("\0") if n}

    for folder in folders | {f + "/grounding" for f in folders}:
        for name in names(ref, folder) - names(then, folder):
            path = f"{folder}/{name}"
            if kind_of(name) in takes and path not in read and (kind_of(name), folder) != (kind_of(doc), own):
                out.append(path)
    return sorted(out)


def moved(specs, ref, captured, doc=None):
    """The captured inputs the default branch has moved since the run read them (document-lineage §8): {moved, gone, landed}. An
    input is moved where ref's blob is not the copy the run read and either is not the one it held at the capture or that
    copy is an older one of ref's own, read from a checkout behind it; and a live item differs between that copy -- or,
    where the clone holds no such blob, the capture's default-branch copy -- and ref's. A copy that carried edits of its own
    branch, or that ref did not hold at all, is marked `amended`, and its items are those the default branch changed since
    the capture: read against that copy, its own edits would show as the branch's withdrawals. Where ref held none then, it
    is marked `new_there` too, and no item is listed. gone lists each the branch held then and holds no longer; landed, each
    document it gained that the run would have read (_landed).
    With doc, the document the run writes, records at an altitude its kind does not consume are left out, as check does."""
    _need_ref(specs, ref)
    altitude = kinds()[kind_of(doc)].get("altitude") if doc and kind_of(doc) else None
    out = {"moved": [], "gone": [], "landed": _landed(specs, ref, captured, doc)}
    for e in captured:
        cur, was = _blob_at(specs, ref, e["path"]), _at_ref(e)
        if cur == e["blob"]:
            continue
        older = _was_at(specs, ref, e["path"], e["blob"])
        if cur == was and not older:
            continue
        if cur is None:
            out["gone"].append(e["path"])
            continue
        amended = was != e["blob"] and not older
        old = was if was is not None and (amended or _recorded(specs, ref, e["path"], e["blob"]) is None) else e["blob"]
        link = _link(specs, ref, doc, {"blob": old, "version": e.get("version")}, e["path"], cur, altitude,
                     _skip_set(specs, ref, e["path"]))
        if link is not None:
            if was is None and amended:  # there was nothing to compare with: what differs is the two authors', not a move
                link.update(added=[], changed=[], withdrawn=[], unavailable=False)
            out["moved"].append(dict({k: link[k] for k in ("current", "added", "changed", "withdrawn", "unavailable")},
                                     path=e["path"], read={"blob": e["blob"], "version": e.get("version")},
                                     **(dict({"amended": True}, **({"new_there": True} if was is None else {})) if amended else {})))
    return out


def recapture(specs, captured, shown, paths):
    """The capture with each entry of paths replaced by the copy a moved call listed for it -- the copy shown, which the
    run reads by its blob, whatever the branch holds by now -- in its place and marked `taken`, so a session that goes on
    from the file reads that input by its blob too; every other entry as it was."""
    now = {m["path"]: m["current"] for m in shown["moved"] if not m.get("amended")}
    unknown = sorted(p for p in set(paths) if p not in now or p not in {e["path"] for e in captured})
    if unknown or not paths:
        raise LineageError("not a moved input of this capture file: " + ", ".join(unknown) if unknown else "no path to capture again")
    for path in paths:
        if _cat_blob(specs, now[path]["blob"]) is None:
            raise LineageError(f"{path}: this clone does not hold the copy that was listed")
    return [dict(e, blob=now[e["path"]]["blob"], version=now[e["path"]].get("version"), at_ref=now[e["path"]]["blob"], taken=True)
            if e["path"] in paths else e for e in captured]


# the block keep writes and kept reads: its heading, a sentence, and the capture's entries in a fence
_KEPT = re.compile(r"^## Inputs read[ \t]*\r?\n(?:(?!#|```).*\n)*?```json\r?\n(?P<json>(?s:.*?))\r?\n```[ \t]*\r?$", re.M)
_KEPT_NOTE = "The version of each input this session's settled stages were built on. Written by lineage.py, never by hand."


def kept(specs, session):
    """The capture entries a session file keeps (keep), or None where it keeps none. They are committed data: an entry whose
    path or blob is outside its class (document-lineage §1) is an error, and only the fields a capture has are read."""
    m = _KEPT.search(_read(specs, session))
    if m is None:
        return None
    try:
        entries = json.loads(m.group("json"))
    except ValueError:
        entries = None
    ids = ("blob", "at_ref", "ref_commit")
    if not isinstance(entries, list) or not all(
            isinstance(e, dict) and _path_in_class(e.get("path")) and isinstance(e.get("blob"), str)
            and all(e.get(k) is None or isinstance(e[k], str) and _BLOB.match(e[k]) for k in ids) for e in entries):
        raise LineageError(f"{session}: its Inputs read section holds no capture")
    return [{k: e[k] for k in ("path", "blob", "version", "at_ref", "ref_commit", "taken") if k in e} for e in entries]


def keep(specs, session, captured):
    """Write a capture into a session file, over the one it keeps, else at its end; every other byte is kept."""
    text = _read(specs, session)
    eol = _eol_of(text)
    block = ["## Inputs read", "", _KEPT_NOTE, "", "```json", "[", *("  " + json.dumps(e) + "," * (n < len(captured)) for n, e in enumerate(captured, 1)), "]", "```"]
    m = _KEPT.search(text)
    if m:
        end = m.end() - (m.group(0)[-1:] == "\r")
        text = text[:m.start()] + eol.join(block) + text[end:]
    else:
        text += ("" if text.endswith("\n") or not text else eol) + eol + eol.join(block) + eol
    _write(specs, session, text)
    return {"kept": session, "inputs": len(captured)}


def built(specs, doc):
    """The upstreams a document's own record names, or None where it carries none, and the place in the record, counting from
    1, of each whose path is outside its class, which is never read (document-lineage §1). A blob outside its class stands: no
    call hands it to git, and it compares as a copy the clone lacks (_cat_blob)."""
    found, has = read_record(_read(specs, doc))
    ups = [(n, e, _path_in_class(e["path"])) for n, e in enumerate(found["upstreams"], 1)]
    return [e for _, e, ok in ups if ok] if has else None, [n for n, _, ok in ups if not ok]


def resume(specs, ref, session, captured, doc=None, refined=None):
    """What differs between the inputs a session file keeps and captured, those the session that goes on from it reads, and the
    capture that session goes on with (document-lineage §9). changed: each input read in another copy than the kept one, with
    the items that differ, by the altitude of doc's kind; new and gone: each only captured, or only the file, names; behind:
    each this checkout holds in an older copy of ref's than the kept one, whose kept entry stands, `taken`, to be read by its
    blob. recorded is false where the file keeps none.
    With refined, a document the run rewrites, in place of the session file, the inputs are those its own record names (§10),
    doc is that document, and unchecked holds what built names by its place."""
    if refined is None:
        was, res = kept(specs, session), {}
    else:
        (was, unchecked), doc = built(specs, refined), refined
        res = {"unchecked": unchecked}
    res = {"recorded": was is not None, "changed": [], "new": [], "gone": [], "behind": [], **res}
    if was is None:
        return res, captured
    was, out = {e["path"]: e for e in was}, []
    altitude = kinds()[kind_of(doc)].get("altitude") if doc and kind_of(doc) else None
    for e in captured:
        path, old = e["path"], was.pop(e["path"], None)
        out.append(e)
        if old is None:
            res["new"].append(path)
        elif old["blob"] != e["blob"]:
            held = _held(specs, ref, path)
            if e["blob"] in held and old["blob"] in held[:held.index(e["blob"])]:
                res["behind"].append(path)
                out[-1] = {**e, **old, "taken": True}  # a document's record holds no at_ref and no ref_commit: this capture's stand
                continue
            text = _cat_blob(specs, e["blob"])
            link = _link(specs, ref, doc, old, path, e["blob"], altitude, _skip_set(specs, ref, path),
                         _read_input(specs, path).decode("utf-8", "replace") if text is None else text)
            if link is not None:
                res["changed"].append(dict({k: link[k] for k in ("current", "added", "changed", "withdrawn", "unavailable")}, path=path, read=link["recorded"]))
    res["gone"] = list(was)
    return res, out


# --------------------------------------------------------------------------- selftest

SPEC = """---
kind: specification
key: PRD-1
---
# Specification

- **Feature name**: Checkout
- **Version**: 3
- **Created**: 2026-01-01
- **Author**: someone
- **Published**: no
- **Open questions**: 0

## Problem statement

Buyers abandon carts.

## User stories

### [U01]: Pay by card

As a buyer, I want to pay by card, so that I can finish.

#### [AC01]: Card accepted

When the buyer submits a valid card, the system shall record the payment.

##### Test cases

**[TC01]: Valid card — Happy path:** Preconditions: a cart. Steps: 1. pay. Expected result: recorded.

---

### [U02]: Pay by invoice

As a business buyer, I want an invoice, so that I can pay later.

#### [AC01]: Invoice issued

When the buyer chooses invoice, the system shall issue an invoice.
"""

PRD = """---
kind: prd
key: PRD-1
upstreams: []
---
# PRD

## User Stories

### [US#1]: Pay by card

As a buyer, I want to pay by card, so that I can finish.

### [US#2]: Pay by invoice

As a business buyer, I want an invoice, so that I can pay later.

## Acceptance Criteria

**For [US#2] — Pay by invoice**

- [AC#4] An invoice is issued within one minute.
"""


def _see(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


def _put(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def _check(name, cond, detail=""):
    if not cond:
        raise AssertionError(f"{name} failed {detail}")


def selftest():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for t in tests:
        t()
    print(f"selftest: {len(tests)} passed")
    return 0


def test_spec_items_keyed_by_path():
    keys = set(items("specification", SPEC))
    for k in ("[U01]", "[U01]/[AC01]", "[U01]/[AC01]/[TC01]", "[U02]", "[U02]/[AC01]"):
        _check("test_spec_items_keyed_by_path", k in keys, f"missing {k} in {sorted(keys)}")


def test_notes_only_not_moved():
    new = SPEC.replace("- **Open questions**: 0", "- **Open questions**: 1")
    new = new.replace(
        "When the buyer submits a valid card, the system shall record the payment.\n",
        "When the buyer submits a valid card, the system shall record the payment.\n\n"
        "##### Open questions\n\n- [ ] Which card brands?\n"
        "- [x] Engineering proposal (/design): accept the two main brands.\n",
    )
    new += "\n## Engineering review\n\n- The invoice flow needs a tax rule.\n"
    r = compare("specification", SPEC, new)
    _check("test_notes_only_not_moved", r == {"added": [], "changed": [], "withdrawn": []}, str(r))


def test_ids_in_the_order_of_their_numbers():
    ids = ["[CD#%d]" % n for n in (2, 9, 10, 11, 100)]
    _check("test_ids_in_the_order_of_their_numbers", _in_order(reversed(ids)) == ids, str(_in_order(reversed(ids))))
    mixed = ["[AC#10]", "[U01]/[AC02]", "[U01]/[AC10]", "[U02]", "§Scope"]
    _check("test_ids_in_the_order_of_their_numbers", _in_order(reversed(mixed)) == mixed, str(_in_order(reversed(mixed))))
    old = "# Decisions\n\n" + "".join("- id: %s\n  statement: Text.\n\n" % i for i in ids)
    for what, a, b in (("added", "# Decisions\n", old), ("withdrawn", old, "# Decisions\n"), ("changed", old, old.replace("Text.", "Other."))):
        r = compare("decisions", a, b)
        _check("test_ids_in_the_order_of_their_numbers", r[what] == ids, "%s: %s" % (what, r))


def test_ac_text_change():
    new = SPEC.replace("shall record the payment.", "shall record the payment and email a receipt.")
    r = compare("specification", SPEC, new)
    _check("test_ac_text_change", r["changed"] == ["[U01]/[AC01]"] and not r["added"] and not r["withdrawn"], str(r))


def test_marker_reports_once():
    new = SPEC.replace("### [U02]: Pay by invoice", "### [U02]: Pay by invoice — Withdrawn 2026-11-03: gone")
    r = compare("specification", SPEC, new)
    _check("test_marker_reports_once", r == {"added": [], "changed": [], "withdrawn": ["[U02]"]}, str(r))


def test_prd_items():
    keys = set(items("prd", PRD))
    for k in ("[US#1]", "[US#2]", "[AC#4]"):
        _check("test_prd_items", k in keys, f"missing {k} in {sorted(keys)}")
    new = PRD.replace("within one minute", "within two minutes")
    r = compare("prd", PRD, new)
    _check("test_prd_items", r["changed"] == ["[AC#4]"], str(r))


def test_a_heading_in_a_code_block_starts_nothing():
    name = "test_a_heading_in_a_code_block_starts_nothing"
    ard = ("---\nkind: ard\n---\n# ARD\n\n## Decisions\n\n### [AD#1]: The outbox\n\n- **Rule**: every row reads\n\n"
           "```yaml\n# outbox row\nid: 1\n## state\nstate: new\n```\n\n  and nobody deletes one.\n\n"
           "### [AD#2]: The broker\n\n- **Rule**: one broker.\n\n## Consequences\n\nTwo writers.\n")
    got = items("ard", ard)
    _check(name, [k for k in got if k != "§header"] == ["[AD#1]", "[AD#2]", "§Consequences"], str(got))
    for k in ("# outbox row", "state: new", "nobody deletes one"):
        _check(name, k in got["[AD#1]"], str(got))
    r = compare("ard", ard, ard.replace("nobody deletes one", "a job deletes them"))
    _check(name, r == {"added": [], "changed": ["[AD#1]"], "withdrawn": []}, str(r))
    # an engineering review is no change, and a comment in its block does not end it
    note = "\n## Engineering review\n\n- [ ] Which index?\n\n```sql\n# the index\ncreate index x;\n```\n\nAsk the team.\n"
    r = compare("ard", ard, ard + note)
    _check(name + ", a note", r == {"added": [], "changed": [], "withdrawn": []}, str(r))


def test_a_code_block_left_open_hides_no_item():
    name = "test_a_code_block_left_open_hides_no_item"
    top = "# ARD\n\n## Decisions\n\n### [AD#1]: The outbox\n\n```yaml\n# outbox row\nid: 1\n\n"
    for later in ("```yaml\nid: 3\n```\n", "```\nid: 3\n```\n", ""):
        text = top + "### [AD#2]: The broker\n\n- **Rule**: one broker.\n\n### [AD#3]: The key\n\n%s\nOne key.\n" % later
        got = items("ard", text)
        _check(name, {"[AD#1]", "[AD#2]", "[AD#3]"} <= set(got) and "One key." in got["[AD#3]"], repr((later, got)))
        # a section below it stays a section, and a note stays out
        text = top + "## Consequences\n\nTwo writers.\n\n%s\n## Engineering review\n\nWhich index?\n\n%s" % (later, later)
        got = items("ard", text)
        _check(name + ", a section", "Two writers." in got.get("§Consequences", "") and "Which index?" not in str(got), repr((later, got)))


def test_a_code_block_that_holds_items_is_read_as_it_was():
    name = "test_a_code_block_that_holds_items_is_read_as_it_was"
    vd = "```yaml\nid: [VD#%d]\n# settled in the meeting\ndecision: %s\n```\n"
    text = "# Decisions\n\n" + vd % (1, "one") + "\n" + vd % (2, "two") + "\n## Sources\n\nThe minutes.\n\n```\n# a log\n```\n"
    got = items("decisions", text)
    _check(name, [k for k in got if k != "§Decisions"] == ["[VD#1]", "[VD#2]", "§Sources"], str(got))
    _check(name, "decision: one" in got["[VD#1]"] and "decision: two" in got["[VD#2]"] and "# a log" in got["§Sources"], str(got))


def test_prd_traces_line_is_no_text():
    """A story's 'Traces to:' line is no part of a requirement's text (prd-format, § Changing a requirement):
    adding, changing or indenting one moves nothing, and a change of the story beside it still does."""
    traced = PRD.replace("### [US#1]: Pay by card\n", "### [US#1]: Pay by card\n\nTraces to: [BR#4]; [CD#9], [VD#2]\n")
    traced = traced.replace("within one minute.\n", "within one minute.\n  Traces to: [BR#5]\n")
    none = {"added": [], "changed": [], "withdrawn": []}
    r = compare("prd", PRD, traced)
    _check("traces line added", r == none, str(r))
    r = compare("prd", traced, traced.replace("[BR#4]; [CD#9]", "[BR#6]"))
    _check("traces line changed", r == none, str(r))
    r = compare("prd", traced, traced.replace("so that I can finish", "so that I can leave"))
    _check("the story beside it still counts", r["changed"] == ["[US#1]"], str(r))


def test_no_id_kind():
    old = "---\nkind: epic\n---\n# Epic\n\n## Goal\n\nShip it.\n"
    new = old.replace("Ship it.", "Ship it soon.")
    r = compare("epic", old, new)
    _check("test_no_id_kind", r["changed"] != [] and not r["added"], str(r))
    ws = old.replace("Ship it.", "Ship   it.\n")
    r2 = compare("epic", old, ws)
    _check("test_no_id_kind whitespace", r2 == {"added": [], "changed": [], "withdrawn": []}, str(r2))


def test_version_of():
    _check("test_version_of spec", version_of("specification", SPEC) == "3")
    _check("test_version_of prd", version_of("prd", PRD) is None)


def test_kind_of():
    _check("kind spec", kind_of("specifications/PRD-1-x/specification.md") == "specification")
    _check("kind ard", kind_of("specifications/PRD-1-x/ard-server.md") == "ard")
    _check("kind ard plain", kind_of("specifications/PRD-1-x/ard.md") == "ard")
    for area in ("ard-платежі.md", "ard-Cart.md", "ard-v2.api.md", "ard-भुगतान.md", "ard-zahlungsauslo\u0308sung.md"):
        _check("kind ard, an area named in the class: " + area, kind_of("specifications/PRD-1-x/" + area) == "ard")
    for name in ("ard-a b.md", "ard-a..b.md", "ard-$(x).md"):
        _check("kind not ard, a name outside the class: " + name, kind_of("specifications/PRD-1-x/" + name) is None)
    for path in ("specifications/BRD-1-x/ard-seed.md", "specifications/BRD-1-x/PRD-1-01-y/ard-seed.md"):
        _check("kind not ard, the seed /product-workflows:brd-intake writes: " + path, kind_of(path) is None)
    _check("kind ard, an area whose name begins with seed", kind_of("specifications/PRD-1-x/ard-seeds.md") == "ard")
    _check("kind unknown", kind_of("specifications/PRD-1-x/notes.md") is None)


def test_seed_is_an_uncovered_top():
    """ard-seed.md is a slice's input and an uncovered top: the walk compares it whole, as it compares
    prd-seed.md, and never looks for a record of its own (workflows-core:document-lineage §4)."""
    def body(r):
        brd = "specifications/BRD-1-intake"
        os.makedirs(os.path.join(r.root, brd, "PRD-1-01-orders"))
        seed, ard = f"{brd}/ard-seed.md", f"{brd}/PRD-1-01-orders/ard.md"
        r.write(seed, "# Architecture seed\n\n## Architecture decisions\n\n### [AD#1]: One queue\n\n**Rule:** one queue.\n")
        r.commit()
        r.write(ard, "---\nkind: ard\nkey: PRD-1-01\n---\n# Orders ARD\n\n## Architecture decisions\n\n"
                     "### [AD#1]: One queue\n\n**Rule:** one queue.\n")
        stamp(r.root, "main", os.path.join(r.root, ard), capture(r.root, "main", [seed], []))
        r.commit()
        res = check(r.root, "main", [ard])
        _check("seed walked", seed in res["walked"], json.dumps(res["walked"]))
        _check("seed: no record asked of it", res["missing"] == [] and res["top_missing"] is None, json.dumps(res))
        r.write(seed, r.read(seed).replace("one queue.", "two queues."))
        r.commit()
        res = check(r.root, "main", [ard])
        _check("seed moved: compared whole", [(s["upstream"], s["changed"]) for s in res["stale"]] == [(seed, ["§file"])],
               json.dumps(res["stale"]))
    _with_repo(body)


class _Repo:
    """A throwaway specs repository: a PRD folder with prd.md, specification.md and design.md."""

    def __init__(self, tmp):
        import subprocess
        self.root = tmp
        self.sp = subprocess
        self.run("init", "-q", "-b", "main")
        self.run("config", "user.email", "t@example.invalid")
        self.run("config", "user.name", "t")
        # No detached auto-maintenance after a commit: its objects/maintenance.lock comes and goes on its own
        # schedule, under the directory the nothing-written checks list (_repo_state).
        self.run("config", "maintenance.auto", "false")
        self.dir = "specifications/PRD-1-checkout"
        os.makedirs(os.path.join(tmp, self.dir))
        self.prd = f"{self.dir}/prd.md"
        self.spec = f"{self.dir}/specification.md"
        self.design = f"{self.dir}/design.md"

    def run(self, *args):
        _INERT.clear()  # the call may change the configuration, which a run of the script reads once
        r = self.sp.run(["git", "-C", self.root, *args], capture_output=True, text=True)
        if r.returncode != 0:
            raise AssertionError(f"git {args} failed: {r.stderr}")
        return r.stdout.strip()

    def write(self, rel, text):
        with open(os.path.join(self.root, rel), "w", encoding="utf-8") as fh:
            fh.write(text)

    def read(self, rel):
        with open(os.path.join(self.root, rel), encoding="utf-8") as fh:
            return fh.read()

    def commit(self, msg="c"):
        self.run("add", "-A")
        self.run("commit", "-q", "-m", msg)

    def chain(self):
        """prd -> spec -> design, each downstream stamped against its upstream at main; the PRD
        carries an empty record (no idea under the specs repository), as PRD does."""
        self.write(self.prd, PRD)
        self.commit()
        self.write(self.spec, SPEC)
        stamp(self.root, "main", os.path.join(self.root, self.spec), capture(self.root, "main", [self.prd], []))
        self.commit()
        self.write(self.design, "---\nkind: design\nkey: PRD-1\n---\n# Design\n\n- **Version**: 1\n\n## Approach\n\nCards via the gateway.\n")
        stamp(self.root, "main", os.path.join(self.root, self.design), capture(self.root, "main", [self.spec], []))
        self.commit()


def _with_repo(fn):
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        fn(_Repo(tmp))


def test_capture_ref_and_disk():
    def body(r):
        r.write(r.prd, PRD)
        r.commit()
        r.write(f"{r.dir}/code-grounding.md", "- id: [CG#1]\n  claim: x\n")
        got = capture(r.root, "main", [r.prd], [f"{r.dir}/code-grounding.md"])
        _check("capture ref blob", got[0]["blob"] == r.run("rev-parse", f"main:{r.prd}"), str(got))
        disk = r.run("hash-object", os.path.join(r.root, r.dir, "code-grounding.md"))
        _check("capture disk blob", got[1]["blob"] == disk, str(got))
        _check("capture version", got[0]["version"] is None)
    _with_repo(body)


def _crlf_copy(r, rel, text):
    with open(os.path.join(r.root, rel), "w", encoding="utf-8", newline="") as fh:
        fh.write(text.replace("\n", "\r\n"))


def _write_bytes(r, rel, data):
    full = os.path.join(r.root, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "wb") as fh:
        fh.write(data)


def _refused(name, call, *said):
    """That call stops with a LineageError whose line holds each of said."""
    try:
        got = call()
    except LineageError as exc:
        _check(name, all(s in str(exc) for s in said), str(exc))
    else:
        _check(name, False, f"answered {json.dumps(got)}")


def _hostile(r, attributes, **more):
    """Give r's repository a configuration that names programs, each leaving its name in the file returned: a file-system
    monitor, a filter, a textconv and a merge driver for what attributes routes to `evil`, a post-index-change hook, one
    the configuration itself defines, and gpg, asked at each signed commit a log shows, as HEAD then is; `more` is
    configuration besides, a `_` for each dot of its key."""
    git_dir = os.path.join(r.root, ".git")
    marks = os.path.join(git_dir, "marks")

    def program(name, then, path=None):
        path = path or os.path.join(git_dir, "mark-" + name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(f'#!/bin/sh\necho {name} >> "{marks}"\n{then}\n')
        os.chmod(path, 0o755)
        return path
    program("hook", "exit 0", os.path.join(git_dir, "evil-hooks", "post-index-change"))
    signed = r.run("cat-file", "commit", "HEAD").replace("\n\n", "\ngpgsig -----BEGIN PGP SIGNATURE-----\n \n x\n -----END PGP SIGNATURE-----\n\n", 1)
    r.run("update-ref", "refs/heads/main", r.sp.run(["git", "-C", r.root, "hash-object", "-t", "commit", "-w", "--stdin"],
                                                    input=signed + "\n", capture_output=True, text=True).stdout.strip())
    r.write(".git/info/attributes", attributes)
    for key, value in (("core.hooksPath", os.path.join(git_dir, "evil-hooks")), ("log.showSignature", "true"),
                       ("gpg.program", program("gpg", "exit 1")), ("core.fsmonitor", f'"{program("fsmonitor", "exit 1")}"'),
                       ("filter.evil.clean", f'"{program("clean", "cat")}"'), ("merge.evil.driver", f'"{program("merge", "exit 1")}"'),
                       ("diff.evil.textconv", '"%s"' % program("textconv", 'cat "$1"')),
                       ("hook.evil.command", f'"{program("defined-hook", "exit 0")}"'), *((k.replace("_", "."), v) for k, v in more.items())):
        r.run("config", key, value)
    return marks


class _PlainGit:
    """git-read.py with the inert read taken away: the same calls, made by plain git."""
    NotRun = type("NotRun", (Exception,), {})
    inert = staticmethod(lambda repo: collections.namedtuple("Read", "repo env")(repo, dict(os.environ)))
    filtered = staticmethod(lambda read, paths: [])
    argv = staticmethod(lambda read, *args, settings=(): ["git", "-C", read.repo, *settings, *args])

    @classmethod
    def run(cls, read, *args, settings=(), **kw):
        import subprocess
        return subprocess.run(cls.argv(read, *args, settings=settings), **kw)


def test_no_read_runs_what_the_configuration_names():
    """capture, check and moved in a repository whose configuration names a monitor, a filter, a hook and gpg: none runs,
    and each does where the inert read is taken away -- so a repository that would run nothing fails this test. A document
    the filter applies to is refused, and one beside it is captured as git stores it."""
    r_marks = lambda path: sorted(set(open(path).read().split())) if os.path.exists(path) else []

    def body(r):
        global _GIT_READ
        r.chain()
        lfs = f"{r.dir}/big.lfs.md"
        r.write(lfs, "# Big\n")
        r.commit()
        marks = _hostile(r, "*.lfs.md filter=evil\n")
        r.write(lfs, "# Big, edited\n")  # so that git has to look inside it
        r.write(r.prd, PRD.replace("within one minute", "within two minutes"))

        def reads(*from_disk):
            _INERT.clear()
            open(marks, "w").close()
            got = capture(r.root, "main", [lfs], [r.prd, *from_disk])  # lfs: the document the signed commit wrote
            check(r.root, "main", [r.design])
            moved(r.root, "main", [dict(got[0], blob="0" * 40)], r.design)
            return got, r_marks(marks)
        got, ran = reads()
        _check("hostile: nothing runs", ran == [], str(ran))
        _check("hostile: the blob git stores", got[1]["blob"] == r.run("hash-object", "--no-filters", r.prd), str(got))
        _refused("hostile: the filtered document", lambda: reads(lfs), lfs, "a filter driver applies to it")
        _check("hostile: its filter does not run", r_marks(marks) == [], str(r_marks(marks)))
        loaded, _GIT_READ = _GIT_READ, _PlainGit
        try:
            _, ran = reads(lfs)
        finally:
            _GIT_READ = loaded
            _INERT.clear()
        _check("hostile: each runs under plain git", ran == ["clean", "fsmonitor", "gpg", "hook"], str(ran))
    _with_repo(body)


def test_a_driver_elsewhere_changes_no_capture():
    """A driver the operator's own configuration defines, as git-lfs's setup leaves one, with no path here it applies
    to: a document in the repository is captured as before, one outside its work tree by its bytes, and one in a specs
    tree that is no repository."""
    import tempfile

    def body(r):
        r.write(r.prd, PRD)
        r.commit()
        with tempfile.TemporaryDirectory() as tmp:
            home = os.path.join(tmp, "gitconfig")
            with open(home, "w", encoding="utf-8") as fh:
                fh.write('[filter "lfs"]\n\tclean = false\n\trequired = true\n')
            with open(os.path.join(tmp, "prd.md"), "w", encoding="utf-8") as fh:
                fh.write(PRD)
            was = os.environ.get("GIT_CONFIG_GLOBAL")
            os.environ["GIT_CONFIG_GLOBAL"] = home
            _INERT.clear()
            try:
                got = capture(r.root, "main", [], [r.prd, os.path.relpath(os.path.join(tmp, "prd.md"), r.root)]) + capture(tmp, "HEAD", [], ["prd.md"])
                _check("a driver elsewhere", len(_inert(r.root)[1].drivers) == 1)
            finally:
                os.environ.pop("GIT_CONFIG_GLOBAL") if was is None else os.environ.update(GIT_CONFIG_GLOBAL=was)
                _INERT.clear()
        blob = r.run("rev-parse", f"main:{r.prd}")
        _check("a driver elsewhere: every blob", [e["blob"] for e in got] == [blob] * 3, str(got))
    _with_repo(body)


def test_a_filtered_document_nothing_wrote_is_captured():
    """A document a filter changes, as git-lfs and an encrypting filter do: a copy nothing wrote since git last looked is
    captured at the blob git holds for it, at the repository's top level and below it, with no filter run. One written
    since, edited or only touched, one git does not track and one it is told not to look at are refused, and committing
    is the way out the line names."""
    def body(r):
        marks = os.path.join(r.root, ".git", "marks")
        r.write(".git/info/attributes", "*.md filter=up\n")
        r.run("config", "filter.up.clean", f"echo ran >> '{marks}'; tr a-z A-Z")
        r.write(r.prd, PRD)
        r.write(r.spec, SPEC)
        r.commit()

        def capture_of(path, root=r.root, said=()):
            _INERT.clear()
            open(marks, "w").close()
            name = f"filtered: {path}"
            if said:
                _refused(name, lambda: capture(root, "main", [], [path]), path, "a filter driver applies to it", *said)
                got = None
            else:
                got = capture(root, "main", [], [path])[0]
            _check(name + ": no filter ran", open(marks).read() == "", open(marks).read())
            return got
        written = "written since git last looked at it, or is not tracked", "commit it, and start again"
        stored = r.run("rev-parse", f"main:{r.prd}")
        got = capture_of(r.prd)
        _check("filtered: the blob git stores", got["blob"] == got["at_ref"] == stored != r.run("hash-object", "--no-filters", r.prd), str(got))
        below = capture_of("prd.md", os.path.join(r.root, r.dir))
        _check("filtered: from below the top level", below["blob"] == stored, str(below))
        full = os.path.join(r.root, r.prd)
        os.utime(full, (1, 1))
        capture_of(r.prd, said=written)
        r.run("update-index", "-q", "--refresh")  # plain git looks, and runs the filter
        _check("filtered: looked at again", capture_of(r.prd)["blob"] == stored)
        r.write(r.prd, PRD.replace("within one minute", "within two minutes"))
        capture_of(r.prd, said=written)
        r.run("add", "--", r.prd)
        got = capture_of(r.prd)
        _check("filtered: edited and staged", (got["blob"], got["at_ref"]) == (r.run("rev-parse", f":{r.prd}"), stored) and got["blob"] != stored, str(got))
        r.commit()
        _check("filtered: and committed", capture_of(r.prd)["blob"] == r.run("rev-parse", f"main:{r.prd}"))
        r.write(r.design, "# Design\n")
        capture_of(r.design, said=written)
        r.write(".git/info/attributes", "")
        r.commit()
        r.write(".git/info/attributes", "*.md filter=up\n")
        _check("filtered: stored before the filter covered it", capture_of(r.design)["blob"] == r.run("rev-parse", f"main:{r.design}"))
        os.utime(os.path.join(r.root, r.design), (1, 1))  # the blob's own bytes, which the filter would change
        capture_of(r.design, said=written)
        r.run("update-index", "--assume-unchanged", r.spec)
        capture_of(r.spec, said=written)
    _with_repo(body)


def _partial(r, tmp, name, flt, *flags):
    """A clone of r's repository that fetches what flt leaves out only when a plain read asks for it."""
    for key in ("uploadpack.allowFilter", "uploadpack.allowAnySHA1InWant"):
        r.run("config", key, "true")
    r.run("clone", "-q", "-c", "maintenance.auto=false", f"--filter={flt}", *flags, "file://" + r.root, os.path.join(tmp, name))
    return os.path.join(tmp, name)


def test_what_a_partial_clone_lacks_is_never_absent():
    """What a ref names and the clone never fetched is an error with the command that fetches it -- one run of it, whatever
    folder and whichever copy, one only a merge commit holds included -- after which each call answers as in the whole
    repository. A path no ref holds is absent before and after."""
    import subprocess
    import tempfile

    def body(r):
        r.chain()
        r.write(r.design, r.read(r.design))
        r.run("checkout", "-q", "-b", "side")
        r.write(r.prd, PRD.replace("within one minute", "within three minutes"))
        r.commit("one side")
        r.run("checkout", "-q", "main")
        with tempfile.TemporaryDirectory() as tmp:
            clones = {flt: _partial(r, tmp, flt.replace(":", "-"), flt, "--single-branch") for flt in ("blob:none", "tree:0")}
            r.write(r.prd, PRD.replace("within one minute", "within four minutes"))
            r.commit("the other")
            r.sp.run(["git", "-C", r.root, "merge", "-q", "side"], capture_output=True)
            r.write(r.prd, PRD.replace("within one minute", "within two minutes"))
            r.commit("a copy the merge alone holds")
            ref = "origin/main"
            whole = check(r.root, "main", [r.design])
            _check("partial: the PRD moved", [s["changed"] for s in whole["stale"]] == [["[AC#4]"]], json.dumps(whole))
            for flt in ("blob:none", "tree:0"):  # what the ref holds now is here, and the copy recorded is not
                clones[flt + ", at the tip"] = _partial(r, tmp, flt.replace(":", "-") + "-tip", flt, "--single-branch")
            for name, specs in clones.items():
                subprocess.run(["git", "-C", specs, "fetch", "-q"], check=True, capture_output=True)
                _check(f"{name}: absent is absent", _blob_at(specs, "HEAD", f"{r.dir}/nope.md") is None)
                try:
                    res = check(specs, ref, [r.design])
                except LineageError as exc:
                    line = str(exc)
                else:
                    line = json.dumps(res)
                said, _, fix = line.partition(" and start again: ")
                _check(f"{name}: refused", said.startswith(r.design if name == "tree:0" else r.prd) and "has not fetched it" in said, line)
                p = subprocess.run(["sh", "-c", fix], capture_output=True, text=True)
                _check(f"{name}: the command it names", p.returncode == 0, p.stderr)
                _check(f"{name}: then as in the whole", check(specs, ref, [r.design]) == whole)
                _check(f"{name}: and absent is absent", _blob_at(specs, ref, f"{r.dir}/nope.md") is None)
    _with_repo(body)


def test_each_read_of_a_document_never_fetched_is_an_error():
    """One document at a time moved at the origin of a blobless clone, all else fetched: whichever read meets it names it,
    where taking it for an empty one would answer."""
    import subprocess
    import tempfile
    epic, ground = "EPIC-1-1-pay", "grounding"

    def body(r):
        r.chain()
        at = lambda *p: "/".join((r.dir, *p))
        os.makedirs(os.path.join(r.root, at(epic)))
        os.makedirs(os.path.join(r.root, at(ground)))
        r.write(at(epic, "epic.md"), "---\nkind: epic\n---\n# Epic\n\n## Covers\n\n- [US#1]\n")
        r.write(at(ground, "baselines.md"), "- finding: [CG#1]\n")
        r.write(at(ground, "code-grounding.md"), "- id: [CG#1]\n  claim: x\n")
        r.write(at("ard.md"), "---\nkind: ard\n---\n# ARD\n")
        r.commit()
        stamp(r.root, "main", os.path.join(r.root, at("ard.md")), capture(r.root, "main", [r.prd, at(ground, "code-grounding.md")], []))
        r.commit()
        with tempfile.TemporaryDirectory() as tmp:
            def moved_there(path, *also):
                specs = _partial(r, tmp, "c%d" % len(os.listdir(tmp)), "blob:none")
                subprocess.run(["sh", "-c", _unfetched(specs, r.prd).partition(" and start again: ")[2]], check=True, capture_output=True)
                for p in (path, *also):
                    r.write(p, r.read(p) + "\nMore.\n")
                r.commit()
                subprocess.run(["git", "-C", specs, "fetch", "-q"], check=True, capture_output=True)
                for p in also:
                    subprocess.run(["git", "-C", specs, "cat-file", "blob", f"origin/main:{p}"], check=True, capture_output=True)
                return specs
            ref = "origin/main"
            gone = lambda specs, p: os.remove(os.path.join(specs, p))
            for name, path, also, call in (
                    ("the document checked", r.spec, (), lambda c: check(c, ref, [r.spec])),
                    ("its upstream", r.prd, (), lambda c: check(c, ref, [r.spec])),
                    ("a capture at the ref", r.prd, (), lambda c: capture(c, ref, [r.prd], [])),
                    ("an input the run read", r.prd, (), lambda c: moved(c, ref, capture(c, "HEAD", [r.prd], []), r.design)),
                    ("a document that accepts, at the ref", r.design, (),
                     lambda c: (gone(c, r.design), check(c, ref, [r.prd], accepted_from=[os.path.join(c, r.design)]))),
                    ("what that document was built on", r.spec, (),
                     lambda c: check(c, ref, [r.prd], accepted_from=[os.path.join(c, r.design)])),
                    ("the baselines beside a grounding file", at(ground, "baselines.md"), (at(ground, "code-grounding.md"),),
                     lambda c: check(c, ref, [at("ard.md")])),
                    ("the Epic a link is judged by", at(epic, "epic.md"), (r.prd,),
                     lambda c: check(c, ref, [r.spec], output=os.path.join(c, at(epic, "epic.md"))))):
                specs = moved_there(path, *also)
                _refused(name, lambda: call(specs), path + ": this clone has not fetched it")
        blob = r.run("rev-parse", f"main:{r.spec}")
        os.remove(os.path.join(r.root, ".git", "objects", blob[:2], blob[2:]))
        _refused("a whole repository that lost one", lambda: check(r.root, "main", [r.spec]), r.spec, "has lost an object", "git fsck")
    _with_repo(body)


def test_the_command_printed_fetches_and_runs_nothing_else():
    """The command an error prints, run as printed in a partial clone whose configuration names a textconv, a filter, gpg,
    a merge driver for a log that merges again, and a hook: none runs, and the document reads. A folder with a space and
    a quote in its path is the clone's. The same log by plain git runs them."""
    import tempfile

    def body(r):
        r.chain()
        r.run("checkout", "-q", "-b", "side")
        r.write(r.prd, PRD.replace("within one minute", "within three minutes"))
        r.commit()
        r.run("checkout", "-q", "main")
        r.write(r.prd, PRD.replace("within one minute", "within four minutes"))
        r.commit()
        r.sp.run(["git", "-C", r.root, "merge", "-q", "side"], capture_output=True)
        r.write(r.prd, PRD.replace("within one minute", "within two minutes"))
        r.commit()
        whole = check(r.root, "main", [r.design])
        with tempfile.TemporaryDirectory() as tmp:
            for plain in (False, True):
                c = _Repo.__new__(_Repo)
                c.root, c.sp = _partial(r, tmp, f"it's a clone {plain}", "blob:none", "--no-checkout"), r.sp
                marks = _hostile(c, "*.md diff=evil filter=evil merge=evil\n", hook_evil_event="reference-transaction", log_diffMerges="remerge" if plain else "none")
                # and git's own maintenance, whose gc asks a program which old objects to keep
                recent = os.path.join(c.root, ".git", "mark-recent")
                with open(recent, "w", encoding="utf-8") as fh:
                    fh.write(f'#!/bin/sh\necho recent >> "{marks}"\n')
                os.chmod(recent, 0o755)
                for key, value in (("gc.recentObjectsHook", f'"{recent}"'), ("gc.autoPackLimit", "1"), ("maintenance.strategy", "gc"),
                                   ("gc.autoDetach", "false"), ("maintenance.autoDetach", "false")):
                    c.run("config", key, value)
                old = r.sp.run(["git", "-C", c.root, "hash-object", "-w", "--stdin"], input="old\n", capture_output=True, text=True).stdout.strip()
                os.utime(os.path.join(c.root, ".git", "objects", old[:2], old[2:]), (1, 1))
                open(marks, "w").close()
                try:
                    line = json.dumps(check(c.root, "origin/main", [r.design]))
                except LineageError as exc:
                    line = str(exc)
                command = ["git", "-C", c.root, "log", *_ALL_VERSIONS, "specifications"] if plain else ["sh", "-c", line.partition(" and start again: ")[2]]
                p = r.sp.run(command, capture_output=True, text=True)
                with open(marks, encoding="utf-8") as fh:
                    ran = set(fh.read().split())
                _check(f"the command, plain git {plain}: exit", p.returncode == 0, line + p.stderr)
                _check(f"the command, plain git {plain}: what ran", ran >= {"gpg", "merge", "textconv"} if plain else not ran, str(sorted(ran)))
                _check(f"the command, plain git {plain}: the document reads", check(c.root, "origin/main", [r.design]) == whole)
                _check("the copy a merge commit alone wrote is in the history", _held(c.root, "origin/main", r.prd) == _held(r.root, "main", r.prd))
    _with_repo(body)


def test_a_crlf_copy_whose_index_blob_was_never_fetched():
    """git leaves a CRLF copy as it is where the index's blob already holds a CR. Where the clone has not fetched that
    blob the question cannot be answered, and the capture stops; once it is here, it answers as git does."""
    import tempfile

    def body(r):
        _crlf_copy(r, r.prd, PRD)
        r.run("config", "core.autocrlf", "false")
        r.commit()
        with tempfile.TemporaryDirectory() as tmp:
            specs = _partial(r, tmp, "clone", "blob:none", "--no-checkout")
            c = _Repo.__new__(_Repo)
            c.root, c.sp, c.dir, c.prd = specs, r.sp, r.dir, r.prd
            c.run("config", "core.autocrlf", "true")
            c.run("read-tree", "HEAD")
            os.makedirs(os.path.join(specs, r.dir))
            _crlf_copy(c, r.prd, PRD.replace("within one minute", "within two minutes"))
            _refused("CRLF, the index's blob not here", lambda: capture(specs, "HEAD", [], [r.prd]), r.prd, "has not fetched it")
            c.run("cat-file", "blob", f"HEAD:{r.prd}")
            got = capture(specs, "HEAD", [], [r.prd])[0]["blob"]
            _check("CRLF, the index's blob here", got == _git_add_oracle(specs, r.prd), got)
    _with_repo(body)


def test_without_git_read_beside_it():
    """A copy of this script with no git-read.py beside it: a call that reads git fails in one line that names the file,
    and one that reads none runs."""
    import shutil
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        for name in (os.path.basename(__file__), os.path.basename(KINDS_FILE)):
            shutil.copy2(os.path.join(HERE, name), tmp)
        for name, text in (("doc.md", "---\nkind: design\n---\n"), ("check.json", "{}")):
            with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
                fh.write(text)
        for args, want in ((("check", "--specs", tmp, "--ref", "HEAD", "doc.md"), 1),
                           (("accept", "--specs", tmp, "--doc", os.path.join(tmp, "doc.md"), "--check", os.path.join(tmp, "check.json")), 0)):
            p = subprocess.run([sys.executable, os.path.join(tmp, os.path.basename(__file__)), *args], capture_output=True, text=True)
            said = p.stderr.strip().split("\n")
            _check(f"no git-read.py: {args[0]}", p.returncode == want and len(said) == 1
                   and said[0].startswith(f"lineage.py check: {tmp}") == bool(want) and ("git-read.py" in said[0]) == bool(want), p.stderr)


def _git_add_oracle(root, rel):
    """git's own answer to what a commit of rel's working copy would store: `git add` into a copy of the
    repository's index, then `ls-files -s` -- index and objects of the copy only, nothing read off this script."""
    import shutil
    import subprocess
    import tempfile
    idx = os.path.join(root, subprocess.run(["git", "-C", root, "rev-parse", "--git-path", "index"],
                                            capture_output=True, text=True, check=True).stdout.strip())
    with tempfile.TemporaryDirectory() as tmp:
        copy = os.path.join(tmp, "index")
        if os.path.exists(idx):
            shutil.copy2(idx, copy)
        env = dict(os.environ, GIT_INDEX_FILE=copy)
        subprocess.run(["git", "-C", root, "add", "-f", "--", rel], env=env, capture_output=True, check=True)
        out = subprocess.run(["git", "-C", root, "ls-files", "-s", "--", rel], env=env,
                             capture_output=True, text=True, check=True).stdout.split()
    return out[1]


def _repo_state(root):
    """What a capture must leave as it found it: the index's bytes and every file under the object directory."""
    git_dir = os.path.join(root, ".git")
    objs = sorted(os.path.relpath(os.path.join(d, f), git_dir) for d, _, fs in os.walk(os.path.join(git_dir, "objects")) for f in fs)
    with open(os.path.join(git_dir, "index"), "rb") as fh:
        return fh.read(), objs


_BODY = PRD.encode()
_BODY2 = PRD.replace("within one minute", "within two minutes").encode()
_CR = lambda b: b.replace(b"\n", b"\r\n")
# Each setting: (name, the config it sets after the blob is committed, the .gitattributes committed after it).
_SETTINGS = [
    ("core.autocrlf=true", [("core.autocrlf", "true")], None),
    ("core.autocrlf=input", [("core.autocrlf", "input")], None),
    ("core.autocrlf=false", [("core.autocrlf", "false")], None),
    ("* text=auto", [("core.autocrlf", "false")], "* text=auto\n"),
    ("* text eol=crlf", [("core.autocrlf", "false")], "* text eol=crlf\n"),
    ("* eol=lf", [("core.autocrlf", "false")], "* eol=lf\n"),
    ("*.md text", [("core.autocrlf", "false")], "*.md text\n"),
    ("*.md filter=x, a driver no configuration defines", [("core.autocrlf", "true")], "*.md filter=x\n"),
]
# Each working copy: (name, its bytes from the committed blob's, or None to leave the checkout untouched).
_COPIES = [
    ("unchanged", None),
    ("CRLF", lambda blob: _CR(_BODY)),
    ("LF", lambda blob: _BODY),
    ("changed, CRLF", lambda blob: _CR(_BODY2)),
    ("changed, LF", lambda blob: _BODY2),
]


def test_capture_disk_is_what_git_add_stores():
    """document-lineage §5 step 1: a --from-disk input records the blob `git add` would store for it -- the oracle is
    git itself, adding into a copy of the index -- under every line-ending setting and a clean filter, for an LF and a
    CRLF blob, unchanged, converted or changed copies and a path absent from the index; where the copy is the
    default branch's as git compares it, that is the default branch's blob; and the capture writes nothing into the
    repository."""
    for setting, config, attrs in _SETTINGS:
        for blob_name, blob in (("LF blob", _BODY), ("CRLF blob", _CR(_BODY))):
            def body(r, setting=setting, config=config, attrs=attrs, blob_name=blob_name, blob=blob):
                r.run("config", "core.autocrlf", "false")
                rels = [f"{r.dir}/copy-{n}.md" for n in range(len(_COPIES))]
                for rel in rels:
                    _write_bytes(r, rel, blob)
                r.commit()
                for key, val in config:
                    r.run("config", key, val)
                if attrs is not None:
                    r.write(".gitattributes", attrs)
                    r.commit("attributes")
                for rel, (_, make) in zip(rels, _COPIES):
                    if make is not None:
                        _write_bytes(r, rel, make(blob))
                new = f"{r.dir}/new.md"
                _write_bytes(r, new, _CR(_BODY2))
                before = _repo_state(r.root)
                got = {e["path"]: e["blob"] for e in capture(r.root, "main", [], rels + [new])}
                _check(f"{setting}, {blob_name}: nothing written", _repo_state(r.root) == before)
                import subprocess
                for rel, (copy_name, _) in zip(rels + [new], _COPIES + [("absent from the index", None)]):
                    where = f"{setting}, {blob_name}, {copy_name}"
                    want = _git_add_oracle(r.root, rel)
                    _check(f"{where}: what git add stores", got[rel] == want, f"{got[rel]} != {want}")
                    clean = rel != new and subprocess.run(["git", "-C", r.root, "diff", "--quiet", "main", "--", rel], capture_output=True).returncode == 0
                    if clean:
                        _check(f"{where}: the default branch's blob", got[rel] == r.run("rev-parse", f"main:{rel}"), got[rel])
            _with_repo(body)


def test_capture_disk_lands_as_recorded():
    """The record names the blob that lands: a changed CRLF copy of a blob committed with CRLF, under
    core.autocrlf=true, captured, the downstream stamped, then the copy committed as it stood -- the check finds
    the link current, its recorded blob the one the commit stored."""
    def body(r):
        r.run("config", "core.autocrlf", "false")
        _crlf_copy(r, r.prd, PRD)
        r.commit()
        r.run("config", "core.autocrlf", "true")
        _crlf_copy(r, r.prd, PRD.replace("within one minute", "within two minutes"))
        captured = capture(r.root, "main", [], [r.prd])
        r.write(r.spec, SPEC)
        stamp(r.root, "main", os.path.join(r.root, r.spec), captured)
        r.commit("land the copy and the downstream")
        _check("lands: the blob recorded is the blob stored", captured[0]["blob"] == r.run("rev-parse", f"main:{r.prd}"), str(captured))
        res = check(r.root, "main", [r.spec])
        _check("lands: nothing stale", res["stale"] == [], json.dumps(res["stale"]))
    _with_repo(body)


def test_nothing_is_read_or_written_through_a_link():
    """A document that is a symbolic link, or stands in a folder below specs that is one, is refused by every call that would read
    it from disk or write it, one that leads nowhere included, whether or not --ref names a commit; the line names the link by
    its own path, and the file it points to stays as it was (read-only-repos section 10). A specs folder that is a link
    itself, or ends in a slash, is worked in as ever, by whichever way the document's path is spelled."""
    impl = "# x\n\n## 2026-01-01 — /implement\n- repo: a\n"

    def body(r):
        real, up = os.path.join(r.root, "real"), r.root + "-link"
        os.mkdir(real)
        r.write(r.prd, PRD)
        for name, text in (("specification.md", SPEC), ("implementation.md", impl)):
            _put(os.path.join(real, name), text)
        r.commit()
        captured = capture(r.root, "main", [r.prd], [])
        checked = {"missing": [{"doc": r.prd, "blob": captured[0]["blob"]}]}
        os.symlink("../../real", os.path.join(r.root, r.dir, "folder"))
        for name in ("specification.md", "implementation.md", "epic.md"):  # the last leads nowhere
            os.symlink("../../real/" + name, os.path.join(r.root, r.dir, name))
        os.symlink(r.root, up)
        try:
            for name in ("specification.md", "implementation.md", "epic.md", "folder/specification.md", "folder/implementation.md"):
                rel = f"{r.dir}/{name}"
                at = rel if "/" not in name else f"{r.dir}/folder"
                ways = ((up, os.path.join(up, rel)), (up + "/", os.path.join(r.root, rel)), (r.root + "/", os.path.join(up, rel)))
                for specs, doc in ((r.root, os.path.join(r.root, rel)), *(ways if name.endswith("implementation.md") else ())):
                    for ref in ("main", "nowhere"):
                        calls = [("capture", lambda: capture(specs, ref, [], [doc])), ("stamp", lambda: stamp(specs, ref, doc, captured)),
                                 ("accept", lambda: accept(specs, doc, checked)), ("keep", lambda: keep(specs, doc, captured)),
                                 ("kept", lambda: kept(specs, doc)), ("built", lambda: built(specs, doc)), ("write", lambda: _write(specs, doc, "x"))]
                        if ref == "main":
                            calls.append(("check", lambda: check(specs, ref, [r.prd], output=os.path.join(specs, rel))))
                        for what, call in calls:
                            try:
                                said = "done: %s" % (call(),)
                            except LineageError as exc:
                                said = str(exc)
                            _check(f"links: {what} of {name}, --ref {ref}", said.startswith(f"{at} is a symbolic link, so nothing is read or written through it") and "real" not in said, said)
            _check("links: what they point to stays", [_see(os.path.join(real, n)) for n in sorted(os.listdir(real))] == [impl, SPEC], str(os.listdir(real)))
            for specs, doc in ((up, os.path.join(up, r.spec)), (up + "/", os.path.join(r.root, r.spec)), (r.root + "/", os.path.join(up, r.spec))):
                os.remove(os.path.join(r.root, r.spec))
                r.write(r.spec, SPEC)
                stamp(specs, "main", doc, capture(specs, "main", [], [r.prd]))
                _check("links: a specs folder reached through one is worked in as ever", built(specs, doc)[0][0]["blob"] == captured[0]["blob"], _see(os.path.join(r.root, r.spec)))
            os.symlink("nowhere", os.path.join(r.root, r.dir, "a\x1b[7m\nb.md"))
            try:
                said = "done: %s" % capture(r.root, "main", [], [f"{r.dir}/a\x1b[7m\nb.md"])
            except LineageError as exc:
                said = str(exc)
            _check("links: a name that could break or turn a line is escaped", said.startswith(r.dir + "/a\\u001b[7m\\u000ab.md is a symbolic link"), said)
            here = os.getcwd()
            os.chdir(r.root)  # a document's relative path is the caller's own, never one below specs
            try:
                _check("links: a relative document is read from where the call is made", built("..", r.spec)[0] is not None, r.spec)
            finally:
                os.chdir(here)
        finally:
            os.remove(up)
    _with_repo(body)


def test_specs_below_the_top_level():
    """A specs tree below its repository's top level: capture --from-ref reads the path from $SPECS_PATH, and a
    check finds the downstream stale when its upstream moves, never absent."""
    def body(r):
        specs = os.path.join(r.root, "specs")
        sub = "specifications/PRD-1-checkout"
        os.makedirs(os.path.join(specs, sub))
        with open(os.path.join(specs, sub, "prd.md"), "w", encoding="utf-8") as fh:
            fh.write(PRD)
        r.commit()
        captured = capture(specs, "main", [f"{sub}/prd.md"], [])
        _check("subdir: --from-ref names the blob", captured[0]["blob"] == r.run("rev-parse", f"main:specs/{sub}/prd.md"), str(captured))
        with open(os.path.join(specs, sub, "specification.md"), "w", encoding="utf-8") as fh:
            fh.write(SPEC)
        stamp(specs, "main", os.path.join(specs, sub, "specification.md"), captured)
        r.commit()
        with open(os.path.join(specs, sub, "prd.md"), "w", encoding="utf-8") as fh:
            fh.write(PRD.replace("within one minute", "within two minutes"))
        r.commit()
        res = check(specs, "main", [f"{sub}/specification.md"])
        _check("subdir: stale, not absent", res["absent"] == [] and [s["upstream"] for s in res["stale"]] == [f"{sub}/prd.md"], json.dumps(res))
    _with_repo(body)


def test_capture_several_paths_per_flag():
    """document-lineage §5 step 1's form: several paths after one flag, and either flag repeated."""
    import subprocess

    def body(r):
        for name in ("a.md", "b.md", "c.md", "d.md"):
            r.write(name, f"# {name}\n")
        r.commit()
        out = os.path.join(r.root, "capture.json")
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "capture", "--specs", r.root, "--ref", "main",
                            "--from-disk", "a.md", "b.md", "--from-disk", "c.md", "--from-ref", "d.md",
                            "--out", out], capture_output=True, text=True)
        _check("capture several paths exit", p.returncode == 0, p.stderr.strip())
        with open(out, encoding="utf-8") as fh:
            paths = sorted(e["path"] for e in json.load(fh))
        _check("capture several paths recorded once each", paths == ["a.md", "b.md", "c.md", "d.md"], str(paths))
    _with_repo(body)


def test_walk_full_chain():
    def body(r):
        r.chain()
        r.write(r.prd, PRD.replace("within one minute", "within two minutes"))
        r.commit()
        res = check(r.root, "main", [r.design])
        _check("walk stale count", len(res["stale"]) == 1, json.dumps(res))
        link = res["stale"][0]
        _check("walk link", link["downstream"] == r.spec and link["upstream"] == r.prd and link["changed"] == ["[AC#4]"], json.dumps(link))
        _check("walk highest", res["highest"] == {"downstream": r.spec, "reviser": "/product-workflows:update-spec <KEY>"}, json.dumps(res["highest"]))
    _with_repo(body)


def test_notes_commit_not_stale():
    def body(r):
        r.chain()
        r.write(r.spec, r.read(r.spec) + "\n## Engineering review\n\n- A tax rule is needed.\n")
        r.commit()
        res = check(r.root, "main", [r.design])
        _check("notes not stale", res["stale"] == [] and res["missing"] == [], json.dumps(res))
    _with_repo(body)


def test_missing_record():
    def body(r):
        r.write(r.prd, PRD)
        r.write(r.spec, SPEC)
        r.commit()
        res = check(r.root, "main", [r.spec])
        _check("missing listed", [m["doc"] for m in res["missing"]] == [r.spec], json.dumps(res))
        _check("missing top", res["top_missing"]["doc"] == r.spec and res["highest"] is None, json.dumps(res))
        r.write(f"{r.dir}/idea.md", "# Idea\n\n## Problem\n\nCarts.\n")
        r.commit()
        res2 = check(r.root, "main", [f"{r.dir}/idea.md"])
        _check("uncovered top never missing", res2["missing"] == [] and res2["top_missing"] is None, json.dumps(res2))
    _with_repo(body)


def test_accept_suppresses_then_reasks():
    def body(r):
        r.chain()
        r.write(r.prd, PRD.replace("within one minute", "within two minutes"))
        r.commit()
        out = os.path.join(r.root, r.design)
        accept(r.root, out, check(r.root, "main", [r.design]))
        res = check(r.root, "main", [r.design], output=out)
        _check("accepted suppressed", res["stale"] == [] and len(res["accepted"]) == 1, json.dumps(res))
        r.write(r.prd, PRD.replace("within one minute", "within three minutes"))
        r.commit()
        res = check(r.root, "main", [r.design], output=out)
        _check("moved again asks", len(res["stale"]) == 1, json.dumps(res))
    _with_repo(body)


def test_blob_unavailable():
    def body(r):
        r.chain()
        text = r.read(r.spec)
        bogus = "0123456789abcdef0123456789abcdef01234567"
        r.write(r.spec, re.sub(r"blob: [0-9a-f]{40}", f"blob: {bogus}", text))
        r.commit()
        res = check(r.root, "main", [r.spec])
        _check("unavailable", len(res["stale"]) == 1 and res["stale"][0]["unavailable"] is True, json.dumps(res))
    _with_repo(body)


def test_blob_outside_class_never_read():
    """document-lineage §2 step 5: a recorded blob that is not a blob id -- 40 or 64 lowercase hex -- is never handed
    to git, so a revision expression naming the upstream's current copy, or an option, never reads as that copy: the
    link is reported moved, its recorded copy unavailable."""
    def body(r):
        r.chain()
        text = r.read(r.spec)
        for bogus in (f"main:./{r.prd}", "HEAD", "--batch-all-objects", "0123456789ABCDEF0123456789ABCDEF01234567"):
            r.write(r.spec, re.sub(r"blob: \S+", f"blob: {bogus}", text, count=1))
            r.commit()
            res = check(r.root, "main", [r.spec])
            _check(f"blob {bogus!r} unavailable",
                   len(res["stale"]) == 1 and res["stale"][0]["unavailable"] is True, json.dumps(res))
    _with_repo(body)


def test_path_outside_class_not_checkable():
    """document-lineage §1 and §6 step 3: a recorded path holding a component outside addressing §2's class is never
    read, walked or written back: check reports the link stale, not checkable, by its place in the record and with
    no path; accept writes nothing for it; and stamp drops, unread, an accepted entry whose path is outside it."""
    def body(r):
        r.chain()
        bad = f"{r.dir}/$(touch PWN).md"
        r.write(bad, PRD)  # a file the ref holds at that name: still never read
        text = r.read(r.spec)
        r.write(r.spec, re.sub(r"path: \S+", f"path: {bad}", text, count=1))
        r.commit()
        res = check(r.root, "main", [r.spec])
        s = res["stale"]
        _check("one unchecked link", len(s) == 1 and s[0].get("unchecked") == "path" and s[0]["upstream"] is None
               and s[0]["entry"] == 1 and s[0]["downstream"] == r.spec, json.dumps(res))
        _check("never walked", bad not in res["walked"] and not res["absent"], json.dumps(res))
        _check("highest is the document holding it", res["highest"]["downstream"] == r.spec, json.dumps(res))
        out = accept(r.root, os.path.join(r.root, r.design), res)
        _check("accept writes nothing for it", out["added"] == [], json.dumps(out))
        d = r.read(r.design)
        r.write(r.design, d.replace("---\n# Design", f"accepted:\n  - path: {bad}\n    blob: {'0' * 40}\n---\n# Design", 1))
        st = stamp(r.root, "main", os.path.join(r.root, r.design), capture(r.root, "main", [r.spec], []))
        _check("stamp drops it unread", st["carried"] == [] and len(st["dropped"]) == 1, json.dumps(st))
        _check("no PWN", not os.path.exists(os.path.join(r.root, "PWN")))
    _with_repo(body)


def test_stamp_preserves_unknown_keys():
    def body(r):
        r.write(r.prd, PRD)
        r.commit()
        original = "---\nkind: specification\nkey: PRD-1\nteam_field: keep me  # exactly\n---\n" + SPEC.split("---\n", 2)[2]
        r.write(r.spec, original)
        doc = os.path.join(r.root, r.spec)
        stamp(r.root, "main", doc, capture(r.root, "main", [r.prd], []))
        after = r.read(r.spec)
        _check("unknown key kept", "team_field: keep me  # exactly\n" in after)
        _check("body kept", after.split("\n---\n", 1)[1] == original.split("\n---\n", 1)[1])
        accept(r.root, doc, {"stale": [], "missing": [{"doc": r.prd, "blob": "a" * 40}]})
        stamp(r.root, "main", doc, capture(r.root, "main", [r.prd], []))
        again = r.read(r.spec)
        _check("restamp idempotent on other bytes", again.count("upstreams:") == 1 and "team_field: keep me  # exactly\n" in again, again)
    _with_repo(body)


def test_upstream_absent():
    def body(r):
        r.chain()
        r.run("rm", "-q", r.prd)
        r.commit()
        res = check(r.root, "main", [r.spec])
        _check("absent not stale", res["stale"] == [] and res["absent"] == [{"downstream": r.spec, "upstream": r.prd}], json.dumps(res))
    _with_repo(body)


def test_stamp_carry_forward():
    def body(r):
        r.chain()
        doc = os.path.join(r.root, r.spec)
        cur = r.run("rev-parse", f"main:{r.prd}")
        accept(r.root, doc, {"stale": [{"upstream": r.prd, "current": {"blob": cur}}], "missing": [{"doc": r.design, "blob": "b" * 40}]})
        res = stamp(r.root, "main", doc, capture(r.root, "main", [r.prd], []))
        _check("carried", res["carried"] == [{"path": r.prd, "blob": cur}], json.dumps(res))
        _check("dropped", res["dropped"] == [{"path": r.design, "blob": "b" * 40}], json.dumps(res))
    _with_repo(body)


def _load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def test_consumed_by_not_moved():
    old = "- id: [CG#1]\n  claim: x\n  verdict: CONFIRMED\n  consumed_by: none\n"
    new = old.replace("consumed_by: none", "consumed_by: [specification]")
    r = compare("grounding", old, new)
    _check("test_consumed_by_not_moved", r == {"added": [], "changed": [], "withdrawn": []}, str(r))
    r2 = compare("decisions", old.replace("CG#1", "VD#1"), new.replace("CG#1", "VD#1"))
    _check("test_consumed_by_not_moved decisions", r2 == {"added": [], "changed": [], "withdrawn": []}, str(r2))


def test_engineering_review_notes_all_kinds():
    for kind in ("epic", "prd", "ard", "threat-model", "design"):
        old = "---\nkind: x\n---\n# T\n\n## Goal\n\nShip it.\n"
        new = old + "\n## Engineering review\n\n- [ ] A conformance gap.\n"
        r = compare(kind, old, new)
        _check(f"test_engineering_review_notes_all_kinds {kind}", r == {"added": [], "changed": [], "withdrawn": []}, str(r))


def test_refinement_notes_not_a_change():
    """A finding the user deferred, and its tick once an update settles it, change no requirement, in a specification or an
    Epic; the section after the notes still counts."""
    none = {"added": [], "changed": [], "withdrawn": []}
    for kind, old in (("specification", SPEC), ("epic", "---\nkind: epic\n---\n# T\n\n## Goal\n\nShip it.\n")):
        noted = old + "\n## Refinement notes\n\n- [U01] The receipt is not said to be kept.\n"
        ticked = old + "\n## Refinement notes\n\n- [x] [U01] The receipt is not said to be kept. — adopted in Version 2\n"
        for name, a, b in (("added", old, noted), ("ticked", noted, ticked), ("taken out", ticked, old)):
            r = compare(kind, a, b)
            _check(f"test_refinement_notes_not_a_change {kind} {name}", r == none, str(r))
        r = compare(kind, noted + "\n## Risks\n\nOne.\n", ticked + "\n## Risks\n\nTwo.\n")
        _check(f"test_refinement_notes_not_a_change {kind} the section after", r == {"added": [], "changed": ["§Risks"], "withdrawn": []}, str(r))


def test_missing_only_has_no_stale_highest():
    def body(r):
        r.write(r.prd, PRD)
        r.write(r.spec, SPEC)
        r.commit()
        res = check(r.root, "main", [r.spec])
        _check("missing-only highest", res["highest"] is None, json.dumps(res))
        _check("missing-only top_missing", res["top_missing"] == {"doc": r.spec, "reviser": "/product-workflows:update-spec <KEY>"}, json.dumps(res))
    _with_repo(body)


def test_accepted_survive_rewrite():
    def body(r):
        r.chain()
        r.write(r.prd, PRD.replace("within one minute", "within two minutes"))
        r.commit()
        out = os.path.join(r.root, r.design)
        accept(r.root, out, check(r.root, "main", [r.design]))
        first = check(r.root, "main", [r.design], output=out)
        # the consumer rewrites its output from scratch, losing the accepted: block, then stamps and accepts
        r.write(r.design, "---\nkind: design\nkey: PRD-1\n---\n# Design\n\n- **Version**: 2\n\n## Approach\n\nCards.\n")
        stamp(r.root, "main", out, capture(r.root, "main", [r.spec], []))
        accept(r.root, out, first)
        again = check(r.root, "main", [r.design], output=out)
        _check("accepted survive rewrite", again["stale"] == [] and len(again["accepted"]) == 1, json.dumps(again))
    _with_repo(body)




def test_empty_capture_writes_empty_list():
    def body(r):
        r.write(r.spec, SPEC)
        doc = os.path.join(r.root, r.spec)
        stamp(r.root, "main", doc, [])
        text = r.read(r.spec)
        _check("empty list written", "\nupstreams: []\n" in text, text)
        _check("empty list is a record", read_record(text)[1] is True)
        r.commit()
        res = check(r.root, "main", [r.spec])
        _check("empty record not missing", res["missing"] == [] and res["stale"] == [], json.dumps(res))
    _with_repo(body)


def test_flow_empty_list_replaced():
    def body(r):
        r.write(r.prd, PRD)
        r.commit()
        r.write(r.spec, "---\nkind: specification\nupstreams: []\nkey: PRD-1\n---\n# S\n")
        doc = os.path.join(r.root, r.spec)
        stamp(r.root, "main", doc, capture(r.root, "main", [r.prd], []))
        text = r.read(r.spec)
        _check("one upstreams key", text.count("upstreams:") == 1 and f"path: {r.prd}" in text, text)
        _check("other keys kept", "kind: specification\n" in text and "key: PRD-1\n" in text, text)
    _with_repo(body)


IMPL = ("# Implementation — PRD-1 checkout\n\n## 2026-01-01 — /implement\n- repo:    orders\n"
        "  commit:  a3f91c2\n  pushed:  true\n\n## 2026-01-02 — /implement\n- repo:    billing\n"
        "  commit:  7be0d41\n  pushed:  false            # local only\n")


def test_accept_into_implementation_block():
    def body(r):
        rel = f"{r.dir}/implementation.md"
        r.write(rel, IMPL)
        doc = os.path.join(r.root, rel)
        accept(r.root, doc, {"stale": [{"upstream": r.prd, "current": {"blob": "c" * 40}}], "missing": [],
                     "accepted": [{"upstream": r.spec, "blob": "d" * 40}]})
        text = r.read(rel)
        _check("no frontmatter", not text.startswith("---"), text)
        _check("earlier blocks unchanged", text.startswith(IMPL), text)
        _check("last block gains accepted", text[len(IMPL):] == f"  accepted:\n    - path: {r.prd}\n      blob: {'c' * 40}\n", text)
    _with_repo(body)


def test_accept_after_at_field():
    # implementation-format §1: a block's entry carries `at:` after `pushed:`; `accepted:`, which
    # accept appends at the block's end, lands after it, and the reader still finds it there.
    at = "  at:      2026-01-02T10:00:00Z\n"
    def body(r):
        rel = f"{r.dir}/implementation.md"
        r.write(rel, IMPL + at)
        doc = os.path.join(r.root, rel)
        accept(r.root, doc, {"stale": [{"upstream": r.prd, "current": {"blob": "c" * 40}}], "missing": [],
                     "accepted": [{"upstream": r.spec, "blob": "d" * 40}]})
        text = r.read(rel)
        _check("earlier text unchanged", text.startswith(IMPL + at), text)
        _check("accepted after at:", text[len(IMPL):] == at + f"  accepted:\n    - path: {r.prd}\n      blob: {'c' * 40}\n", text)
        got = _accepted_of_text(doc, _see(doc))
        _check("read back past at:", got == [{"path": r.prd, "blob": "c" * 40}], json.dumps(got))
    _with_repo(body)


def test_implementation_acceptances_read():
    def body(r):
        r.chain()
        r.write(r.prd, PRD.replace("within one minute", "within two minutes"))
        r.commit()
        rel = f"{r.dir}/implementation.md"
        r.write(rel, IMPL)
        doc = os.path.join(r.root, rel)
        accept(r.root, doc, check(r.root, "main", [r.design]))
        r.write(rel, r.read(rel) + "\n## 2026-01-03 — /implement\n- repo:    orders\n  commit:  1111111\n  pushed:  true\n")
        res = check(r.root, "main", [r.design], output=doc)
        _check("block acceptance honoured", res["stale"] == [] and len(res["accepted"]) == 1, json.dumps(res))
    _with_repo(body)


def test_accept_implementation_without_block_fails():
    def body(r):
        rel = f"{r.dir}/implementation.md"
        r.write(rel, "# Implementation — PRD-1 checkout\n")
        try:
            accept(r.root, os.path.join(r.root, rel), {"stale": [{"upstream": r.prd, "current": {"blob": "c" * 40}}]})
        except LineageError:
            return
        raise AssertionError("accept into an implementation.md with no block must fail")
    _with_repo(body)


def test_accept_adds_no_upstreams_key():
    def body(r):
        rel = f"{r.dir}/_conformance.md"
        r.write(rel, "---\nkind: conformance-record\nkey: PRD-1\n---\n# C\n")
        doc = os.path.join(r.root, rel)
        accept(r.root, doc, {"stale": [{"upstream": r.prd, "current": {"blob": "c" * 40}}], "missing": []})
        text = r.read(rel)
        _check("keys kept", "kind: conformance-record\nkey: PRD-1\n" in text, text)
        _check("no upstreams key", "upstreams" not in text, text)
    _with_repo(body)


def test_prd_covered_missing():
    def body(r):
        r.write(r.prd, "# PRD\n\n## User Stories\n\n### [US#1]: Pay\n\nAs a buyer, I pay.\n")
        r.commit()
        r.write(r.spec, SPEC)
        stamp(r.root, "main", os.path.join(r.root, r.spec), capture(r.root, "main", [r.prd], []))
        r.commit()
        res = check(r.root, "main", [r.spec])
        _check("prd missing", [m["doc"] for m in res["missing"]] == [r.prd], json.dumps(res))
        _check("prd reviser", res["top_missing"]["reviser"].startswith("/product-workflows:update-prd"), json.dumps(res))
    _with_repo(body)


def test_accepted_from_union():
    def body(r):
        r.chain()
        r.write(r.prd, PRD.replace("within one minute", "within two minutes"))
        r.commit()
        design = os.path.join(r.root, r.design)
        accept(r.root, design, check(r.root, "main", [r.design]))
        other = os.path.join(r.root, r.dir, "other.md")
        r.write(f"{r.dir}/other.md", "---\nkind: design\n---\n# O\n")
        res = check(r.root, "main", [r.spec], accepted_from=[design])
        _check("accepted via union", res["stale"] == [] and len(res["accepted"]) == 1, json.dumps(res))
        res2 = check(r.root, "main", [r.spec], accepted_from=[other])
        _check("other doc does not accept", len(res2["stale"]) == 1, json.dumps(res2))
    _with_repo(body)


EPIC = """---
kind: epic
key: PRD-1-01
---
# Card payments

## Scope

### In scope
- Paying by card ([AD#2]).

### Out of scope
- Invoices ([AC#4]), which are in [[PRD-1-02]].

## Contract
- Produces: [AD#1] — the payment call.

## Covers
- [US#1], [AC#1] (page side)
- [U01/AC01] (API side), [U03]/[AC02]
"""

ARD = """---
kind: ard
key: PRD-1
upstreams: []
---
# ARD

## Stack

Go.

## Architecture decisions

### [AD#1]: One gateway

**Rule:** one gateway.

### [AD#2]: Cards tokenised

**Rule:** no card number is stored.

### [AD#9]: Invoices by mail

**Rule:** invoices are mailed.
"""


def _epic_chain(r, epic=EPIC):
    """The PRD, its specification and its ARD, and an Epic stamped against all three: (epic.md, ard.md)."""
    r.chain()
    ard, folder = f"{r.dir}/ard.md", f"{r.dir}/EPIC-PRD-1-01-cards"
    os.makedirs(os.path.join(r.root, folder))
    r.write(ard, ARD)
    r.commit()
    r.write(f"{folder}/epic.md", epic)
    stamp(r.root, "main", os.path.join(r.root, folder, "epic.md"),
          capture(r.root, "main", [r.prd, r.spec, ard], []))
    r.commit()
    return f"{folder}/epic.md", ard


def _edit(r, rel, old, new):
    text = r.read(rel)
    if text.count(old) != 1:
        raise AssertionError(f"fixture: {old!r} stands {text.count(old)} times in {rel}")
    r.write(rel, text.replace(old, new))
    r.commit()


def test_epic_cites():
    """The ids an Epic cites, read off its text: Out of scope and [[links]] left out, a spec id in either form, and
    None -- cannot be told -- wherever an id may stand in a form the reader does not know."""
    got = epic_cites(EPIC)
    _check("cites", got == {("AD#2",), ("AD#1",), ("US#1",), ("AC#1",), ("U1", "AC1"), ("U3", "AC2")}, str(got))
    for why, old, new in (
            ("a range", "[US#1], [AC#1] (page side)", "[US#1], [AC#1]–[AC#3]"),
            ("a range in words", "[US#1], [AC#1] (page side)", "[AC#1] to [AC#3]"),
            ("two ids in one bracket", "[US#1], [AC#1] (page side)", "[US#1, AC#1]"),
            ("a bare id", "[US#1], [AC#1] (page side)", "US#1"),
            ("a criterion with no story", "[U01/AC01] (API side), [U03]/[AC02]", "[U01/AC01], [AC02]"),
            ("a range with words between", "[US#1], [AC#1] (page side)", "[AC#1] (page side)–[AC#9]"),
            ("a range by up to", "[US#1], [AC#1] (page side)", "[AC#1] up to [AC#9]"),
            ("a Covers line naming no id", "[US#1], [AC#1] (page side)", "everything about cards"),
            ("no Covers", "## Covers", "## Covered")):
        _check(f"cites: {why} is unknown", epic_cites(EPIC.replace(old, new)) is None, str(epic_cites(EPIC.replace(old, new))))


def test_epic_untouched_recommends_proceed():
    """A stale Epic none of whose cited items moved is asked about with Proceed recommended; one that cites a moved
    item, or whose ids cannot be read, with Stop; and one only text outside every item moved under, with neither
    (document-lineage §6 step 3)."""
    CARD = "shall record the payment."
    cases = (  # (what moved, the file, old, new, touches, unsure, recommend)
        # the fixture's specification names no PRD id, so for an Epic that cites both series nothing links the two
        ("a criterion it does not cite", "spec", "shall issue an invoice.", "shall issue two invoices.", [], ["[U02]/[AC01]"], "neither"),
        ("a criterion it cites", "spec", CARD, "shall log the payment.", ["[U01]/[AC01]"], [], "stop"),
        ("a test case beneath one it cites", "spec", "Expected result: recorded.", "Expected result: logged.",
         ["[U01]/[AC01]/[TC01]"], [], "stop"),
        ("the story above one it cites", "spec", "I want to pay by card, so", "I want to use a card, so", ["[U01]"], [], "stop"),
        ("a new criterion of a story it does not cite", "spec", "shall issue an invoice.\n",
         "shall issue an invoice.\n\n#### [AC02]: Copy\n\nThe system shall keep a copy.\n", [], ["[U02]/[AC02]"], "neither"),
        ("an item it names only as out of scope", "prd", "within one minute", "within two minutes", [], [], "proceed"),
        ("a decision it cites", "ard", "**Rule:** one gateway.", "**Rule:** two gateways.", ["[AD#1]"], [], "stop"),
        ("a decision it does not cite", "ard", "invoices are mailed.", "invoices are sent.", [], ["[AD#9]"], "neither"),
        ("a new criterion of a story it covers a criterion of", "spec", "### [U02]: Pay by invoice",
         "#### [AC02]: Receipt\n\nThe system shall email a receipt.\n\n### [U02]: Pay by invoice", [], ["[U01]/[AC02]"],
         "neither"),
        ("a new story", "spec", "shall issue an invoice.\n",
         "shall issue an invoice.\n\n### [U09]: Refunds\n\n#### [AC01]: Refund\n\nIt shall refund.\n", [], ["[U09]", "[U09]/[AC01]"], "neither"),
        ("a new requirement under no story", "prd", "### [US#2]: Pay by invoice", "### [FR#1]: Currency\n\nEuro.\n\n### [US#2]: Pay by invoice",
         [], ["[FR#1]"], "neither"),
        ("a new PRD criterion of a story it covers", "prd", "## Acceptance Criteria\n",
         "## Acceptance Criteria\n\n**For [US#1] — Pay by card**\n\n- [AC#5] A receipt is sent.\n", [], ["[AC#5]"], "neither"),
        ("a new PRD criterion of a story it does not cover", "prd", "within one minute.\n",
         "within one minute.\n- [AC#6] It is numbered.\n", [], ["[AC#6]"], "neither"),
        ("text outside every item", "ard", "Go.", "Rust.", [], ["§Stack"], "neither"),
    )
    for name, which, old, new, touches, unsure, recommend in cases:
        def body(r):
            epic, ard = _epic_chain(r)
            up = {"spec": r.spec, "prd": r.prd, "ard": ard}[which]
            _edit(r, up, old, new)
            res = check(r.root, "main", [epic])
            link = next(s for s in res["stale"] if s["downstream"] == epic)
            _check(f"touches: {name}", link["upstream"] == up and link["touches"] == touches
                   and link["unsure"] == unsure, json.dumps(link))
            _check(f"recommend: {name}", res["recommend"] == recommend, json.dumps(res))
        _with_repo(body)

    def body(r):
        epic, _ = _epic_chain(r, EPIC.replace("[US#1], [AC#1] (page side)", "[AC#1]–[AC#3]"))
        _edit(r, r.spec, "shall issue an invoice.", "shall issue two invoices.")
        res = check(r.root, "main", [epic])
        _check("an Epic whose ids cannot be read stops", res["stale"][0]["touches"] is None and res["recommend"] == "stop",
               json.dumps(res))
    _with_repo(body)


def test_links_above_an_epic_read_by_its_ids():
    """A stale link above the one Epic a check reaches -- the PRD-level specification behind the PRD -- is read
    by the same ids; with no Epic on the walk nothing can be told, and Stop stays recommended."""
    def body(r):
        epic, _ = _epic_chain(r)
        _edit(r, r.prd, "within one minute", "within two minutes")
        res = check(r.root, "main", [epic])
        _check("both links are stale, neither touched",
               sorted((s["downstream"], tuple(s["touches"])) for s in res["stale"]) == sorted([(epic, ()), (r.spec, ())]),
               json.dumps(res))
        _check("both links: proceed", res["recommend"] == "proceed", json.dumps(res))
        res = check(r.root, "main", [r.design])
        _check("no Epic: stop", res["stale"][0]["touches"] is None and res["recommend"] == "stop", json.dumps(res))
        _check("nothing stale: no recommendation", check(r.root, "main", [r.prd])["recommend"] is None)
    _with_repo(body)


def test_highest_is_a_link_that_matters():
    """Stop names the topmost document behind an item the Epic cites, not one above it that no cited item moved."""
    def body(r):
        epic, _ = _epic_chain(r)
        _edit(r, r.prd, "within one minute", "within two minutes")   # the specification's link: not cited
        _edit(r, r.spec, "shall record the payment.", "shall log the payment.")  # the Epic's: cited
        res = check(r.root, "main", [epic])
        _check("highest skips the untouched link", res["recommend"] == "stop" and res["highest"]["downstream"] == epic,
               json.dumps(res))
    _with_repo(body)


def test_the_epic_a_run_rewrites_is_the_epic_it_is_read_for():
    """`/epics <EPIC>` checks what stands above the Epic and passes the Epic as its output: the links are read by that
    Epic's ids, so where the run that sent the user there to revise the Epic did not recommend revising what stands above it, this one does not."""
    def body(r):
        epic, _ = _epic_chain(r)
        _edit(r, r.prd, "within one minute", "within two minutes")   # the specification's link: nothing the Epic cites
        _edit(r, r.spec, "shall record the payment.", "shall log the payment.")  # the Epic's: cited
        sent, out = check(r.root, "main", [epic]), os.path.join(r.root, epic)
        _check("sent to the Epic", (sent["recommend"], sent["highest"]["downstream"]) == ("stop", epic), json.dumps(sent))
        got = check(r.root, "main", [r.prd, r.spec], output=out)
        _check("and not sent back", [(s["downstream"], s["touches"], s["unsure"]) for s in got["stale"]] == [(r.spec, [], [])]
               and got["recommend"] == "proceed", json.dumps(got))
        _check("no Epic, nothing told", check(r.root, "main", [r.prd, r.spec])["recommend"] == "stop")
        _edit(r, r.prd, "### [US#1]: Pay by card", "### [US#1]: Pay by any card")  # now the Epic cites what the specification lags behind
        sent, got = check(r.root, "main", [epic]), check(r.root, "main", [r.prd, r.spec], output=out)
        _check("both send to the specification", [(c["recommend"], c["highest"]["downstream"]) for c in (sent, got)] == [("stop", r.spec)] * 2, json.dumps(got))
        r.write(f"{os.path.dirname(epic)}/ard.md", ARD)
        got = check(r.root, "main", [r.prd, r.spec], output=os.path.join(r.root, os.path.dirname(epic), "ard.md"))
        _check("an output that is no Epic names none", got["stale"][0]["touches"] is None, json.dumps(got))
    _with_repo(body)


def test_cited_story_and_series():
    """A story cited with none of its criteria covers them all; an Epic that cites no id of an upstream's series cannot
    say what of it moved bears on it; and two ids are one only where they are."""
    def result(epic_text, which, old, new):
        out = {}

        def body(r):
            epic, _ = _epic_chain(r, epic_text)
            _edit(r, {"spec": r.spec, "prd": r.prd}[which], old, new)
            res = check(r.root, "main", [epic])
            out.update(next(s for s in res["stale"] if s["downstream"] == epic), recommend=res["recommend"])
        _with_repo(body)
        return out["touches"], out["unsure"], out["recommend"]
    whole = EPIC.replace("[US#1], [AC#1] (page side)", "[US#2] and all its criteria").replace("[AC#4]", "refunds")
    got = result(whole, "prd", "within one minute", "within two minutes")
    _check("a story cited whole", got == (["[AC#4]"], [], "stop"), str(got))
    up = _Up({"AC#4": {"US#2"}, "AC#6": {"US#2"}})

    def bears(key, ids, also=(), covers=None):
        ids = frozenset((x,) for x in ids)
        return _bears(key, False, _Epic(ids, ids if covers is None else frozenset((x,) for x in covers), frozenset()), up, frozenset(also))
    _check("a story shared with another Epic", [bears("[AC#4]", ["US#2", "AC#6"]), bears("[AC#4]", ["US#2", "AC#4"]), bears("[AC#4]", ["US#1"])]
           == ["no", "yes", "no"])
    _check("a story covered whole, a criterion of it named elsewhere", bears("[AC#4]", ["US#2", "AC#6"], covers=["US#2"]) == "yes")
    _check("a story whose cited criterion it holds", [bears("[US#2]", ["AC#4"]), bears("[US#1]", ["AC#4"])] == ["yes", "no"])
    _check("ids the Epic's own document cites list no criteria for the Epic",
           [bears("[AC#6]", ["US#2"], ["AC#4"]), bears("[AC#4]", ["US#1"], ["AC#4"])] == ["yes", "yes"])
    _check("a changed criterion under no story", bears("[AC#9]", ["US#2"]) == "unsure")
    got = result(EPIC.replace("[US#1], [AC#1] (page side)", "[AC#4] (page side)"), "prd",
                 "I want an invoice, so that I can pay later.", "I want no invoice.")
    _check("a rewritten story above a cited criterion", got[0] == ["[US#2]"] and got[2] == "stop", str(got))
    prd_only = EPIC.replace("- [U01/AC01] (API side), [U03]/[AC02]\n", "")
    got = result(prd_only, "spec", "shall record the payment.", "shall refuse the payment.")
    _check("no specification id cited", got == ([], ["[U01]/[AC01]"], "neither"), str(got))
    _check("zeros", [_id_path(x) for x in ("[U01/AC01]", "[U100]", "[U101]", "[AC#10]")]
           == [("U1", "AC1"), ("U100",), ("U101",), ("AC#10",)], str(_id_path("[U100]")))


PRD2 = """---
kind: prd
key: PRD-1
upstreams: []
---
# PRD

## User Stories

### [US#1]: Pay by card

As a buyer, I want to pay by card.

### [US#2]: Pay by invoice

As a business buyer, I want an invoice.

## Acceptance Criteria

**For [US#1] — Pay by card**

- [AC#1] A valid card is charged once.
- [AC#2] A declined card shows the reason.

**For [US#2] — Pay by invoice**

- [AC#3] An invoice is issued within one minute.
- [AC#4] An invoice carries a number.

## Success Metrics

- [SM#1] Nine in ten carts are paid.

## Functional requirements

- [FR#1] Amounts are in euro. *Implements: [US#1]*
- [FR#2] Every page loads in two seconds.
- [FR#3] Paying takes three steps. *Implements: [UC#1]*
- [FR#4] Invoices are kept ten years. *Implements: [US#2]*

## Use cases

- [UC#1] A buyer pays ([US#1]).
"""

SPEC2 = """---
kind: specification
key: PRD-1
---
# Specification

- **Version**: 3

## User stories

### [U01]: Pay by card

As a buyer, I want to pay by card.

#### [AC01]: Card accepted

The system shall record the payment (PRD [AC#1], [AC#2]).

---

### [U02]: Pay by invoice

As a business buyer, I want an invoice.

#### [AC01]: Invoice issued

The system shall issue an invoice (PRD [AC#3]\u2013[AC#4]).
"""


def _epic2(covers, scope="Paying.", rest=""):
    return ("---\nkind: epic\nkey: PRD-1-01\n---\n# [[PRD-1-01]]: Payments\n\n## Scope\n\n### In scope\n- " + scope
            + "\n\n### Out of scope\n- Refunds.\n" + rest + "\n## Covers\n" + covers + "\n\n## Suggested stories\n- One.\n")


def _advice(epic_text, which, *edits):
    """(touches, unsure, recommend) for an Epic of this text once the PRD or the specification is edited."""
    out = {}

    def body(r):
        folder = f"{r.dir}/EPIC-PRD-1-01-payments"
        os.makedirs(os.path.join(r.root, folder))
        r.write(r.prd, PRD2)
        r.write(r.spec, SPEC2 if which in ("prd", "spec") else SPEC2.replace(*edits[0]))
        r.commit()
        r.write(f"{folder}/epic.md", epic_text)
        stamp(r.root, "main", os.path.join(r.root, folder, "epic.md"), capture(r.root, "main", [r.prd, r.spec], []))
        stamp(r.root, "main", os.path.join(r.root, r.spec), capture(r.root, "main", [r.prd], []))
        r.commit()
        for old, new in edits if which in ("prd", "spec") else edits[1:]:  # both, gap: the first edit is the fixture's
            _edit(r, {"spec": r.spec, "gap": r.spec}.get(which, r.prd), old, new)
        res = check(r.root, "main", [f"{folder}/epic.md"])
        link = next((x for x in res["stale"] if x["downstream"].endswith("epic.md")), {"touches": "none", "unsure": "none"})
        out.update(link, recommend=res["recommend"])
    _with_repo(body)
    return out["touches"], out["unsure"], out["recommend"]


def test_advice_is_never_proceed_where_something_covered_moved():
    """Each case decided by hand: what an Epic covers whole stays covered whatever else its text names, a specification
    story leads to the PRD items it names, and a link nothing can show is not taken for none."""
    MINUTE, REASON = ("within one minute", "within two minutes"), ("shows the reason", "shows nothing")
    for name, epic, which, edits, want in (
            ("a story covered whole, one criterion named in scope", _epic2("- [US#1]", "Charged once ([AC#1])."), "prd", [REASON],
             (["[AC#2]"], [], "stop")),
            ("a story covered whole, one criterion another Epic builds", _epic2("- [US#2]", rest="\n## Dependencies\n- [[PRD-1-02]] builds [AC#4].\n"),
             "prd", [MINUTE], (["[AC#3]"], [], "stop")),
            ("part of a story covered", _epic2("- [US#1], [AC#1]"), "prd", [REASON], ([], [], "proceed")),
            ("the criterion behind a cited specification story", _epic2("- [US#1], [AC#1] (page side)\n- [U02/AC01] (API side)"), "prd", [MINUTE],
             (["[AC#3]"], [], "stop")),
            ("the end of a range that story names", _epic2("- [SM#1]\n- [U02/AC01]"), "prd", [("carries a number", "carries a date")],
             (["[AC#4]"], [], "stop")),
            ("a criterion only another story names", _epic2("- [SM#1]\n- [U01/AC01]"), "prd", [MINUTE], ([], [], "proceed")),
            ("a criterion a cited story leads to, no PRD id cited", _epic2("- [U01/AC01]"), "prd", [REASON], (["[AC#2]"], [], "stop")),
            ("a requirement no story names", _epic2("- [SM#1]\n- [U01/AC01]"), "prd", [("in two seconds", "in one second")],
             ([], ["[FR#2]"], "neither")),
            ("the same, for an Epic that cites PRD ids alone", _epic2("- [US#1], [AC#1]"), "prd", [("in two seconds", "in one second")], ([], ["[FR#2]"], "neither")),
            ("a metric no Epic names", _epic2("- [US#1]"), "prd", [("Nine in ten", "Eight in ten")], ([], ["[SM#1]"], "neither")),
            ("a requirement that implements a use case of a covered story", _epic2("- [US#1]"), "prd", [("three steps", "four steps")], ([], ["[FR#3]"], "neither")),
            ("a requirement of a story covered by its criteria", _epic2("- [AC#1], [AC#2]"), "prd", [("in euro", "in dollars")], ([], ["[FR#1]"], "neither")),
            ("a requirement under a covered story's own label", _epic2("- [US#1]"), "prd",
             [("- [FR#2] Every", "**For [US#1] \u2014 Pay by card**\n\n- [FR#2] Every")], (["[FR#2]", "[FR#3]", "[FR#4]"], [], "stop")),
            ("a criterion moved into a story covered by all of its criteria", _epic2("- [US#1], [AC#1], [AC#2]"), "prd",
             [("- [AC#3] An invoice is issued within one minute.\n", ""), ("shows the reason.\n", "shows the reason.\n- [AC#3] An invoice is issued within one minute.\n")],
             ([], ["[AC#3]"], "neither")),
            ("a covered story's criterion its Out of scope gives away", _epic2("- [US#1]").replace("- Refunds.", "- The reason ([AC#2])."), "prd", [REASON],
             ([], ["[AC#2]"], "neither")),
            ("a criterion of a story its text names and its Covers does not", _epic2("- [US#1]", rest="\n## Dependencies\n- [[PRD-1-02]] delivers [US#2].\n"), "prd",
             [MINUTE], ([], ["[AC#3]"], "neither")),
            ("a requirement that implements a covered story", _epic2("- [US#1]"), "prd", [("in euro", "in dollars")], ([], ["[FR#1]"], "neither")),
            ("a criterion moved out of a covered story", _epic2("- [US#1]"), "prd",
             [("- [AC#2] A declined card shows the reason.\n", ""), ("- [AC#3] An", "- [AC#2] A declined card shows the reason.\n- [AC#3] An")],
             (["[AC#2]"], [], "stop")),
            ("a cited specification criterion that names no PRD id", _epic2("- [SM#1]\n- [U01/AC01]"), "both",
             [("(PRD [AC#1], [AC#2])", "(as agreed)"), MINUTE], ([], ["[AC#3]"], "neither")),
            ("a covered criterion the specification names nowhere", _epic2("- [US#1]\n- [U01/AC01]"), "gap",
             [("(PRD [AC#1], [AC#2])", "(PRD [AC#1])"), ("shall issue an invoice", "shall issue two invoices")], ([], ["[U02]/[AC01]"], "neither")),
            ("a specification criterion that serves a covered story", _epic2("- [US#2]\n- [U01/AC01]"), "spec", [("shall issue an invoice", "shall issue two invoices")],
             ([], ["[U02]/[AC01]"], "neither")),
    ):
        got = _advice(epic, which, *edits)
        _check(f"advice: {name}", got == want, f"{got} != {want}")


def test_advice_is_never_stop_for_a_neighbour():
    """A story, a criterion or a title added beside what an Epic covers changes none of it: the label over a story's
    criteria and the rule between two stories are nobody's text."""
    STORY3 = ("\n## Acceptance Criteria", "\n### [US#3]: Refunds\n\nI want refunds.\n\n## Acceptance Criteria")
    AC5 = ("- [AC#4] An invoice carries a number.\n", "- [AC#4] An invoice carries a number.\n\n**For [US#3] — Refunds**\n\n- [AC#5] A refund arrives in a day.\n")
    U03 = ("[AC#4]).\n", "[AC#4]).\n\n---\n\n### [U03]: Refunds\n\nI want refunds.\n\n#### [AC01]: Refund\n\nThe system shall refund (PRD [AC#5]).\n")
    for name, epic, which, edits, want in (
            ("a PRD story appended, its criteria last", _epic2("- [US#2], [AC#3], [AC#4]"), "prd", [STORY3, AC5], ([], [], "proceed")),
            ("a specification story appended after a rule", _epic2("- [U02/AC01]"), "spec", [U03], ([], [], "proceed")),
            ("the same, for an Epic that cites both", _epic2("- [US#2]\n- [U02/AC01]"), "spec", [U03], ([], [], "proceed")),
            ("another specification criterion, beside a metric no specification names", _epic2("- [US#2], [SM#1]\n- [U02/AC01]"), "spec",
             [("shall record the payment", "shall log the payment")], ([], [], "proceed")),
            ("a requirement of another story", _epic2("- [US#1]"), "prd", [("ten years", "nine years")], ([], [], "proceed")),
            ("a criterion its Out of scope gives away, of a story it does not cover", _epic2("- [US#1], [AC#1]").replace("- Refunds.", "- The reason ([AC#2])."), "prd",
             [("shows the reason", "shows nothing")], ([], [], "proceed")),
            ("another story retitled", _epic2("- [US#1], [AC#1], [AC#2]"), "prd",
             [("**For [US#2] — Pay by invoice**", "**For [US#2] — Pay later**"), ("### [US#2]: Pay by invoice", "### [US#2]: Pay later")], ([], [], "proceed")),
            ("a criterion added to a story covered in part", _epic2("- [US#1], [AC#1], [AC#2]"), "prd",
             [("shows the reason.\n", "shows the reason.\n- [AC#5] It is logged.\n")], ([], ["[AC#5]"], "neither")),
            ("only a rule added at the end", _epic2("- [U02/AC01]"), "spec", [("[AC#4]).\n", "[AC#4]).\n\n---\n")], ("none", "none", None)),
    ):
        got = _advice(epic, which, *edits)
        _check(f"neighbour: {name}", got == want, f"{got} != {want}")


def test_epic_cites_the_forms_people_write():
    """What a line cites whichever way it is laid out, and None wherever a form could name more, or less, than its ids."""
    A, B, S = ("AC#1",), ("AC#2",), ("US#1",)
    for covers, want in (
            ("- [US#1] \u2014 Pay by card: [AC#1], [AC#2]", {S, A, B}), ("- [US#1] (card-present) and [AC#1]", {S, A}),
            ("This Epic covers:\n- [US#1]", {S}), ("- [US#1], [AC#1] (the page\n  side of it), [AC#2]\n  and nothing else", {S, A, B}),
            ("- [US#1] <!-- [AC#9] went to PRD-1-02 -->", {S}), ("<!-- none of [AC#9] -->\n- [US#1]", {S}), ("- [US#01]", {S}),
            ("### [US#1] Pay by card\n- [AC#1]", {S, A}), ("- [U01]/[U02]", {("U1",), ("U2",)}),
            ("- [U01/AC01]/[AC02]", {("U1", "AC1"), ("U1", "AC2")}), ("- [US#1] \u2013 [AC#1]", {S, A}),
            ("- [AC#1], \u2026, [AC#4]", None), ("- [AC#1], ... [AC#4]", None), ("- [AC#1] ~ [AC#4]", None), ("- [AC#1] and following", None),
            ("- [AC#1] & up", None), ("- [AC#1]+", None), ("- [US#1], [AC-4]", None),
            ("- all criteria from [AC#1], up to [AC#4]", None), ("- [US#1], [AC#1] up to the refund", {S, A}), ("- [US#1] without [AC#2]", {S, B}),
            ("- [US#1]\n- everything about cards", None), ("- [AC#1] (page side)\u2013[AC#9]", None),
            ("- [AC#1] \u2192 [AC#4]", None), ("- [AC#1] -> [AC#4]", None), ("- [AC#1] up to and including [AC#4]", None), ("- between [AC#1] and [AC#4]", None),
            ("- [AC#1]\u2011[AC#4]", None), ("- [AC#1] \u2212 [AC#4]", None), ("- [US#2], [[prd#US#1|US#1]]", None), ("- [[US#1]]", None), ("- [U01/TC01]", None),
            ("- [AC#1], [AC#2], etc.", None), ("- [AC#1], [AC#2], \u2026", None), ("- [AC#1], [AC#2] ...", None), ("- [AC#1] & following", None), ("- [AC#1] et seq.", None), ("- [AC#1] or later", None),
            ("- [AC#1]\u2013", None), ("- [AC#1] and everything after it", {A}), ("- [US#1] + [AC#1]", {S, A}), ("- [AC#1] \u2014 up to 20 items per page", {A}),
            ("- [AC#1] (up to 3 retries)", {A}), ("- [US#1], [AC#1], [AC#2] and the loading state", {S, A, B}), ("- [AC#1] \u2014 through the public API", {A}),
            ("- [US#1] ([AC#1], [AC#2])", {S, A, B}), ("- [US#1] (page side: [AC#1])", {S, A}), ("- [AC#1] newest first, [AC#2] paged", {A, B}),
            ("- [US#1] (without refunds), [AC#1] (not the footer), [AC#2]", {S, A, B}), ("- [[PRD-1]]: [US#1]", {S}), ("- [US#1]; [AC#1] / [AC#2] & [AC#3]", {S, A, B, ("AC#3",)}),
            ("- [AC#1] \u2014 no duplicate charge on retry", {A}), ("- [AC#2] \u2014 Only the owner can delete", {B}), ("- [AC#1]: After three failures the card is locked", {A}),
            ("- [US#1] \u2014 Save a card for later", {S}), ("- [US#1] \u2014 Show only open orders, [AC#1], [AC#2]", {S, A, B}), ("- [US#1] Pay by card ([AC#1], [AC#2])", {S, A, B}),
            ("- [US#1] \u2014 Pay by card \u2014 [AC#1], [AC#2]", {S, A, B}), ("- [AC#1] and [AC#2], paid and shipped", {A, B}), ("- [US#1] except [AC#2]", {S, B})):
        got = epic_cites(_epic2(covers))
        _check(f"cites: {covers!r}", got == want, str(got))
    text = _epic2("- [US#1]").replace("### Out of scope\n- Refunds.", "### Out of Scope\n- Invoices ([AC#4]).")
    _check("cites: Out of Scope in any case", epic_cites(text) == {S}, str(epic_cites(text)))


def _reads(covers, key, prd=None, kind="prd", spec="", rest=""):
    """How _bears takes a moved item of PRD2 (or of a specification over it) for an Epic of these Covers, with no repository."""
    epic, prd = _epic_ids(_epic2(covers, rest=rest)), prd or PRD2
    if epic is None:
        return None
    return _bears(key, False, epic, _says(kind, (prd, prd) if kind == "prd" else (spec, spec), prd, spec, epic))


def test_a_story_taken_in_part_is_read_from_a_plain_list_alone():
    """Whatever a line of Covers says beside its ids, it is read; and a criterion it does not cite, of a story it takes in
    part, is another's only where the line is ids and separators alone."""
    for covers in ("- [US#1], [AC#2]", "- [AC#2]", "- [US#1]\n- [AC#2]", "- [US#1] ([AC#2])", "* [US#1] & [AC#2]"):
        _check(f"a list: {covers!r}", _reads(covers, "[AC#1]") == "no", str(_reads(covers, "[AC#1]")))
    for covers in ("- [US#1], all but [AC#2]", "- [US#1] except [AC#2]", "- [US#1] (not [AC#2])", "- [US#1], [AC#2] excluded", "- [US#1], [AC#2] deferred",
                   "- [US#1]\n- [AC#2] \u2014 built by [[PRD-1-02]]", "- [US#1], [AC#2] out of scope", "- [US#1] (all criteria), [AC#2] first",
                   "- [US#1] \u2014 all criteria\n- [AC#2] \u2014 first", "- [US#1] \u2014 in full, [AC#2] behind a flag", "- [US#1] \u2014 all criteria, including [AC#2]",
                   "- [AC#2] and the rest of [US#1]", "- [US#1] (page side; [AC#2] is [[PRD-1-02]]'s)", "- every requirement of [US#1] save [AC#2]", "- [AC#2] (the whole story)", "- [AC#2] and everything after it",
                   "- [AC#2] (and the rest of the story)", "- [AC#2] and so on", "- [AC#2] through the end", "- [AC#2], plus the next three"):
        _check(f"no list: {covers!r}", _reads(covers, "[AC#1]") == "unsure", str(_reads(covers, "[AC#1]")))
        _check(f"no list, a neighbour's: {covers!r}", _reads(covers, "[AC#3]") == "no", str(_reads(covers, "[AC#3]")))


# What people write beside an id in a Covers line: words that take a whole set of the PRD, whatever is said of the id; words that
# speak of more than the id and name no such set, which are read as the id alone; and titles
TAKE_A_SET = (
    "- all except [US#1]", "- everything bar [US#1]", "- all of the PRD minus [US#1]", "- all stories save [US#1]", "- The whole PRD except card payments ([US#1])",
    "- The whole PRD except for card payments, which is [US#1]", "- Entire PRD, excluding the card flow: [US#1]", "- all stories but not [US#1]",
    "- everything not covered by [US#1]", "- everything in the PRD not listed in [[PRD-1-02]], i.e. not [US#1]", "- all requirements ([US#1] belongs to [[PRD-1-02]])",
    "- all stories; [US#1] is delivered by [[PRD-1-02]]", "- all stories; [US#1] is another Epic's", "- all stories; [US#1] goes to [[PRD-1-02]]",
    "- all stories ([US#1] is covered by [[PRD-1-02]])", "- the whole PRD ([US#1] deferred)", "- the whole PRD, [US#1] deferred", "- All PRD requirements; not [US#1]",
    "- All PRD requirements. Not [US#1].", "- Full PRD except [US#1]", "- Full PRD scope, minus [US#1]", "- PRD scope without [US#1]", "- PRD scope less [US#1]",
    "- Complete PRD (not [US#1])", "- Complete PRD ([US#1] excluded)", "- The PRD, [US#1] excluded", "- The PRD ([US#1] is out of scope)",
    "- The PRD in full, [US#1] apart", "- The PRD in full. [US#1] is not included.", "- Both PRD halves; [US#1] is not part of this Epic",
    "- All stories; [US#1] is not part of this Epic", "- All stories. [US#1] is not in this Epic", "- All stories. [US#1] is handled in [[PRD-1-02]].",
    "- All stories. [US#1]: see [[PRD-1-02]].", "- All stories (see [[PRD-1-02]] for [US#1])", "- All stories, [US#1] being [[PRD-1-02]]'s",
    "- All stories, with [US#1] left to [[PRD-1-02]]", "- All stories, with the exception of [US#1]", "- All stories, omitting [US#1]",
    "- All stories, leaving out [US#1]", "- All stories, skipping [US#1]", "- All stories, ignoring [US#1]", "- All stories, dropping [US#1]",
    "- All stories, no [US#1]", "- All stories (no [US#1])", "- All stories, never [US#1]", "- All the stories not in [[PRD-1-02]] ([US#1])",
    "- All stories after [US#1]", "- All stories beyond [US#1]", "- All stories following [US#1]", "- Everything after [US#1]",
    "- Everything that [US#1] does not cover", "- Everything [US#1] does not cover", "- All that is not [US#1]", "- Anything but [US#1]",
    "- Every story except [US#1] and [AC#1]", "- All stories unless listed in [[PRD-1-02]]: [US#1]", "- All remaining requirements ([US#1] done already)",
    "- remaining requirements after [US#1]", "- [US#1] excluded, everything else included", "- [US#1] excluded; all other stories",
    "- [US#1] is not covered; all other stories are", "- Not [US#1]; all the others", "- Not covered: [US#1]. Everything else is.", "- all but ~~[US#1]~~",
    "- All stories -[US#1]", "- All stories != [US#1]", "- all PRD ids ≠ [US#1]", "- [US#1] \u2014 and everything else", "- [US#1] and all other stories",
    "- [US#1] and the rest of the PRD", "- [US#1], plus every other story", "- [US#1] (and all the other stories)", "- [US#1] + all of the rest", "- [US#1] and others",
    "- [US#1] among others", "- all stories, including [US#1]", "- all stories (including [US#1])", "- the whole PRD, [US#1] included",
    "- the whole PRD, starting with [US#1]", "- the whole PRD, first [US#1]", "- all requirements, notably [US#1]", "- All stories incl. [US#1]",
    "- everything, e.g. [US#1]", "- the entire PRD: [US#1] first", "- everything except [US#1] and its criteria", "- all but [AC#1]", "- all but [AC#1] of [US#1]",
    "- everything but the card story ([US#1])", "- [FR#4], and every other story but [US#1]", "- every requirement not in [US#1]",
    "- the rest of the PRD ([US#1] is [[PRD-1-02]]'s)", "- everything else ([US#1] goes elsewhere)", "- all functional requirements ([US#1] deferred)",
    "- [US#1]; the others follow", "- both stories ([US#1] partially)", "- the PRD without [US#1]", "Every story except:\n- [US#1]",
    "Everything but these:\n\n- [AC#1]\n- [US#1]", "The whole PRD, without:\n- [US#1]", "### All but [US#1]",
    "- [US#1] and the remainder of the PRD", "Any requirement not listed here:\n- [US#1]", "All PRD requirements other than:\n- [US#1]",
)
NAME_NO_SET = (
    "- What [US#1] leaves open", "- Non-[US#1] requirements", "- Excludes [US#1]", "- Exclusions: [US#1]", "- Exceptions: [US#1]", "- Exception: [US#1]",
    "- Exempt: [US#1]", "- **Except:** [US#1]", "- All \\ [US#1]", "- Alle Anforderungen außer [US#1]", "- alles ausser [US#1]", "- Todas las historias salvo [US#1]",
    "- все истории, кроме [US#1]", "- [US#1], and more", "- [US#1], for example", "- e.g. [US#1]", "- such as [US#1]", "- including [US#1]",
    "- [[PRD-1]] apart from paying by card, [US#1]",
)
TITLES = (
    "- [US#1] \u2014 Pay by card", "- [US#1]: Pay for all items", "- REST API ([US#1])", "- REST endpoint for card payments ([US#1])", "- REST API \u2014 [US#1]",
    "- REST API: [US#1]", "- **REST API** [US#1]", "- The payment API over REST ([US#1])", "- Data at rest is encrypted ([US#1])",
    "- Everything a buyer needs to pay ([US#1])", "- Pay without an account ([US#1])", "- Pay without registering \u2014 [US#1]",
    "- Checkout without signing in ([US#1])", "- All payments except by invoice: [US#1]", "- Every page less than 2 s ([US#1])", "- Less typing at checkout ([US#1])",
    "- Anything but slow: [US#1]", "- Save for later ([US#1])", "- Save [US#1]", "- User story [US#1]", "- User stories [US#1], [US#2]", "- Story [US#1]",
    "- Stories: [US#1]", "- All of [US#1]", "- all criteria under [US#1]", "- everything under [US#1]", "- everything in [US#1] and [AC#1]", "- Everything [US#1]",
    "- All [US#1]", "- Whole story [US#1]", "- The whole of story [US#1]", "- Remaining card work ([US#1])", "- Remaining card work \u2014 [US#1]",
    "- remaining criteria: [US#1]", "- The remainder of [US#1]", "- Notify others ([US#1])", "- Share with others \u2014 [US#1]", "- Sharing with others [US#1]",
    "- Card payment, everything on one page ([US#1])", "- Whatever the card brand ([US#1])", "- Outside opening hours ([US#1])", "- Payments under [US#1]",
    "- criteria not in [US#1]", "- The part of checkout in [US#1]", "- Payment beyond borders ([US#1])", "- Pay other than by card ([US#2])",
    "- Payment apart from shipping ([US#1])", "- [US#1], [US#2] (all but the footer)", "- [US#1] \u2014 all orders but drafts, [US#2]",
    "- [US#1] every order except drafts; [US#2] numbering", "- [US#1] Pay for all but gift items\n- [US#2]", "- [US#1] \u2014 Hide every price but the total, [AC#1]",
    "- [US#1] \u2014 Hide every price but the total, [US#2] \u2014 Print", "- [US#1] \u2014 Lock all accounts except admins; [US#2] \u2014 Unlock",
    "- For all buyers except guests ([US#1])", "- [[PRD-1]] \u2014 [US#1]", "- Not in scope of others ([US#1])", "- Exclude refunds ([US#1])",
    "- Excluding refunds: [US#1]", "- Exceptional payments ([US#1])", "- Exceptions are logged ([US#1])", "- Exclusive offers ([US#1])",
    "- Error handling and exceptions: [US#1]", "- Handle card exceptions ([US#1])", "- Exclude expired cards \u2014 [US#1]",
    "- [US#1] \u2014 List every invoice, [AC#1]", "- PRD: [US#1]", "- REST API requirements, [US#1]", "- PRD requirements: [US#1], [AC#1]", "- [US#1] from the PRD", "- All stories: [US#1], [AC#1]",
    "- All the card stories: [US#1]", "- [US#1] with all its acceptance criteria", "- [US#1], everything but the footer", "- Everything about cards: [US#1]",
    "All of it:\n- [US#1]", "This Epic covers all criteria of:\n- [US#1]",
    "- [US#1] (see the PRD)", "- [US#1] \u2014 as the PRD says", "- [US#1] \u2014 Pay by card (the PRD's first story)", "- [US#1] \u2014 Meet the PRD deadline",
    # a line that opens the list its ids stand in: the list is the set it speaks of
    "PRD requirements this Epic satisfies:\n- [US#1]", "The PRD requirements this Epic satisfies:\n- [US#1]", "The PRD stories this Epic delivers:\n- [US#1]",
    "PRD requirement IDs this Epic satisfies:\n- [US#1]", "All PRD requirements this Epic satisfies:\n- [US#1]",
    "This Epic covers all of the following requirements:\n- [US#1]", "Every requirement below:\n- [US#1]", "All requirements listed below:\n- [US#1]",
    "All stories this Epic delivers:\n- [US#1]", "This Epic delivers all criteria of these stories:\n- [US#1]", "This Epic covers these stories in full:\n- [US#1]",
    "This Epic takes these stories whole:\n- [US#1]", "The following stories, with all their criteria:\n- [US#1]", "Each story below, in full:\n- [US#1]",
    "Stories (each with all of its acceptance criteria):\n- [US#1]", "From the PRD:\n- [US#1]", "The PRD's stories for this Epic:\n- [US#1]",
    "Stories of the PRD covered here:\n- [US#1]", "Requirements (see the PRD for the full text):\n- [US#1]", "Requirements \u2014 full text in the PRD:\n- [US#1]",
    "Everything below:\n- [US#1]", "Everything listed here:\n- [US#1]", "Whole stories:\n- [US#1]", "Complete stories:\n- [US#1]", "Entire stories:\n- [US#1]",
    "This Epic covers both stories:\n- [US#1]", "Requirements not listed here belong to other stories:\n- [US#1]", "Covers the PRD requirements:\n- [US#1]",
    "This Epic implements the PRD requirements below:\n- [US#1]",
)


def test_a_line_that_takes_a_whole_set():
    """A Covers line that takes a whole set of the PRD says nothing of whose any other item is, however it words what it leaves
    out: an item no id names is undecided, and a criterion of a story named after the set too, which may be left out or
    singled out; only an Out of scope that names the item gives it away. A title changes nothing the ids say."""
    for covers in TAKE_A_SET:
        for key in ("[US#2]", "[AC#3]", "[FR#2]", "[SM#1]"):
            _check(f"a set, not named: {covers!r} {key}", _reads(covers, key) == "unsure", str(_reads(covers, key)))
        out = _epic_ids(_epic2(covers).replace("- Refunds.", "- Invoices ([AC#3])."))
        _check(f"a set, given away: {covers!r}", _bears("[AC#3]", False, out, _says("prd", (PRD2, PRD2), PRD2, "", out)) == "no")
    for covers in NAME_NO_SET + TITLES:
        got = _epic_ids(_epic2(covers))
        _check(f"no set: {covers!r}", not got.wider and not got.beside, str(got))
    for covers, want in (("- all but [US#1]", "unsure"), ("- all stories, [US#1] deferred", "unsure"), ("- all stories, including [US#1]", "unsure"), ("Every story except:\n- [US#1]", "unsure"),
                         ("Every story except:\n- [US#2]\n### Also\n- [US#1]", "yes"),
                         ("- [US#1] and all other stories", "yes"), ("- REST API ([US#1])", "yes"), ("The PRD requirements this Epic satisfies:\n- [US#1]", "yes"), ("- Handle card exceptions ([US#1])", "yes"),
                         ("- [US#1] \u2014 Hide every price but the total, [US#2] \u2014 Print", "yes")):
        _check(f"a criterion of the story named: {covers!r}", _reads(covers, "[AC#2]") == want, str(_reads(covers, "[AC#2]")))
    _check("a set, of the specification", _reads("- [US#1], [AC#1]\n- all stories but [U01]", "[U02]/[AC01]", kind="specification", spec=SPEC2) == "unsure")
    for covers, edit, want in (
            ("- All stories ([US#1] is covered by [[PRD-1-02]])", ("within one minute", "within two minutes"), ([], ["[AC#3]"], "neither")),
            ("- [US#1] and the rest of the PRD", ("within one minute", "within two minutes"), ([], ["[AC#3]"], "neither")),
            ("- REST API ([US#1])", ("shows the reason", "shows nothing"), (["[AC#2]"], [], "stop"))):
        got = _advice(_epic2(covers), "prd", edit)
        _check(f"the advice: {covers!r}", got == want, str(got))


def test_prose_beside_an_id_is_no_list():
    """What another line of an Epic says beside an id names no more than the id: only Covers is a list."""
    for line in ("[[PRD-1-02]] delivers [US#2] and its API.", "The gateway interface from [AD#1] and [AD#2].", "Needs [AD#1] plus the sandbox account.",
                 "The receipt of [AC#2] and its email.", "Consumes: [AD#1] \u2014 through a stub", "[AC#2], etc."):
        _check(f"prose: {line}", _reads("- [US#1], [AC#1], [AC#2]", "[FR#4]", rest=f"\n## Dependencies\n- {line}\n") == ("no" if "US#2" not in line else "unsure"),
               str(_reads("- [US#1], [AC#1], [AC#2]", "[FR#4]", rest=f"\n## Dependencies\n- {line}\n")))


def test_a_label_written_another_way_hands_nothing_to_the_story_above():
    for label in ("**For [US#2] Pay by invoice**", "**For [US#2] (Pay by invoice)**", "**For [US#2] | Pay**", "**For [US#2]. Pay**", "**For US#2 \u2014 Pay**", "**[US#2] \u2014 Pay**",
                  "**For story [US#2] \u2014 Pay**", "- **For [US#2] \u2014 Pay**"):
        prd = PRD2.replace("**For [US#2] \u2014 Pay by invoice**", label)
        _check(f"no story's: {label}", _stories(prd).get("AC#3") is None and _stories(prd)["AC#1"] == {"US#1"}, str(_stories(prd)))
        _check(f"covered or not, undecided: {label}", [_reads(f"- [US#{n}]", "[AC#3]", prd=prd) for n in (1, 2)] == ["unsure", "unsure"])
        got = compare("prd", prd, prd.replace(label, ""))
        _check(f"compared: {label}", "\u00a7Acceptance Criteria" in got["changed"] + got["withdrawn"], str(got))


def test_what_a_covered_requirement_implements():
    """A requirement the Epic cites takes the story, or the use case, it implements: neither is another's."""
    _check("its story", _reads("- [FR#1]", "[US#1]") == "unsure" and _reads("- [FR#1]", "[AC#1]") == "unsure" and _reads("- [FR#1]", "[US#2]") == "no",
           str([_reads("- [FR#1]", k) for k in ("[US#1]", "[AC#1]", "[US#2]")]))
    _check("not where it cites stories of its own", _reads("- [US#2], [FR#1]", "[AC#1]") == "no" and _reads("- [US#2], [FR#1]", "[US#1]") == "unsure")
    both = PRD2.replace("## Use cases", "- [FR#5] Receipts are kept. *Implements: [UC#1] / [US#2]*\n\n## Use cases")
    _check("a story of its own hides no use case that leads elsewhere", _reads("- [US#1]", "[FR#5]", prd=both) == "unsure" and _reads("- [FR#5]", "[US#1]", prd=both) == "unsure"
           and _reads("- [US#1], [U01]", "[U02]/[AC01]", kind="specification", prd=both, spec=SPEC2.replace("(PRD [AC#3]\u2013[AC#4])", "(PRD [FR#5])")) == "unsure")
    _check("its use case", _reads("- [FR#3]", "[UC#1]") == "unsure" and _reads("- [FR#3]", "[US#1]") == "unsure", str(_reads("- [FR#3]", "[UC#1]")))
    spec = SPEC2.replace("(PRD [AC#3]\u2013[AC#4])", "(PRD [FR#1])").replace("(PRD [AC#1], [AC#2])", "(PRD [US#1], [AC#1], [AC#2], [FR#3])")
    _check("a specification criterion that serves one", _reads("- [US#1], [U01]", "[U02]/[AC01]", kind="specification", spec=spec) == "unsure")


def test_a_label_line_hides_nothing():
    """Only the bold label is nobody's text: what follows it on its line is compared, and so is every story it names."""
    NFR = "# P\n\n## Non-functional requirements\n\n**For [US#1]:** a payment takes at most %s seconds.\n"
    AC = "# P\n\n## Acceptance Criteria\n\n**For %s\n\n- [AC#1] a.\n"
    for name, old, new, want in (
            ("text after a label", NFR % "two", NFR % "nine", ["\u00a7Non-functional requirements"]),
            ("a condition after a label", AC % "[US#1] \u2014 Pay** (EU cards only)", AC % "[US#1] \u2014 Pay** (any card)", ["\u00a7Acceptance Criteria"]),
            ("the second story of a label", AC % "[US#2] and [US#1]**", AC % "[US#2] and [US#3]**", ["[AC#1]"]),
            ("a sentence that is bold throughout", AC % "[US#1], a payment takes two seconds.**", AC % "[US#1], a payment takes nine seconds.**", ["\u00a7Acceptance Criteria"]),
            ("a label's title alone", AC % "[US#1] \u2014 Pay**", AC % "[US#1] \u2014 Pay *now***", [])):
        got = compare("prd", old, new)
        _check(f"label: {name}", got["changed"] + got["added"] + got["withdrawn"] == want, str(got))


def test_a_label_that_names_two_stories():
    got = _stories("**For [US#1] and [US#2] \u2014 Pay**\n\n- [AC#1] a.\n\n**For [US#3] \u2014 Refund, after [US#1]'s payment**\n\n- [AC#2] b.\n")
    for label in ("[US#1] / [US#2] \u2014 Pay**", "[US#1] + [US#2]**", "[US#1]**, **[US#2]**", "[US#1] or [US#2]:**", "[US#1]\u2013[US#2] \u2014 Pay**"):
        _check(f"joined: {label}", _stories(f"**For {label}\n\n- [AC#1] a.\n") == {"AC#1": {"US#1", "US#2"}}, str(_stories(f"**For {label}\n\n- [AC#1] a.\n")))
    _check("a range", _stories("**For [US#1]\u2013[US#3]**\n\n- [AC#1] a.\n") == {"AC#1": {"US#1", "US#2", "US#3"}})
    _check("the ids it opens with, and none its title names", got == {"AC#1": {"US#1", "US#2"}, "AC#2": {"US#3"}}, str(got))


def test_paths_and_records_as_people_store_them():
    """A folder name git holds decomposed is read by either form; a byte-order mark hides no record and is kept; and an
    entry with no blob is a link that cannot be compared, never a crash."""
    import unicodedata

    def names(r):
        for form in ("NFD", "NFC"):
            folder = unicodedata.normalize("NFD", f"specifications/PRD-2-l\u00f6sung-{form.lower()}")
            blob = r.sp.run(["git", "-C", r.root, "hash-object", "-w", "--stdin"], input=form.encode(), capture_output=True).stdout.decode().strip()
            r.run("-c", "core.precomposeunicode=false", "update-index", "--add", "--cacheinfo", f"100644,{blob},{folder}/prd.md")
            r.run("commit", "-q", "-m", "c")
            _check(f"asked for as {form}", _blob_at(r.root, "main", unicodedata.normalize(form, folder) + "/prd.md") == blob)
        _check("a path that is not there", _blob_at(r.root, "main", "specifications/PRD-3-l\u00f6sung/prd.md") is None)
    _with_repo(names)

    def body(r):
        r.chain()
        r.write(r.spec, "\ufeff" + r.read(r.spec))
        r.commit()
        _check("a record under a byte-order mark", check(r.root, "main", [r.spec])["missing"] == [], str(check(r.root, "main", [r.spec])))
        stamp(r.root, "main", os.path.join(r.root, r.spec), capture(r.root, "main", [r.prd], []))
        _check("stamped where it stands", r.read(r.spec).startswith("\ufeff---") and r.read(r.spec).count("upstreams:") == 1, r.read(r.spec)[:200])
        r.write(r.spec, re.sub(r"\n    blob: .*", "", r.read(r.spec)))
        r.commit()
        got = check(r.root, "main", [r.spec])
        _check("an entry with no blob", [(x["upstream"], x["unavailable"]) for x in got["stale"]] == [(r.prd, True)] and got["recommend"] == "stop", json.dumps(got))
    _with_repo(body)


def test_epics_own_upstreams_cannot_be_told():
    """A design behind its own Epic's specification: that specification numbers its own stories from U01, which the
    Epic's ids do not name, so nothing can be told and Stop stands."""
    def body(r):
        epic, _ = _epic_chain(r)
        folder = os.path.dirname(epic)
        own, design = folder + "/specification.md", folder + "/design.md"
        r.write(own, SPEC)
        stamp(r.root, "main", os.path.join(r.root, own), capture(r.root, "main", [r.prd, epic], []))
        r.commit()
        r.write(design, "---\nkind: design\n---\n# D\n\n## Approach\n\nCards.\n")
        stamp(r.root, "main", os.path.join(r.root, design), capture(r.root, "main", [own], []))
        r.commit()
        for old, new in (("shall issue an invoice.", "shall issue two invoices."),
                         ("shall record the payment.", "shall refuse the payment.")):
            _edit(r, own, old, new)
            res = check(r.root, "main", [own, design])
            _check("design behind its own specification", res["recommend"] == "stop" and res["stale"][0]["touches"] is None
                   and res["stale"][0]["unsure"] is None and res["highest"]["downstream"] == design, json.dumps(res))
    _with_repo(body)


def test_accepted_from_covers_only_what_it_was_built_on():
    """An acceptance a document records is about the chain above that document: a specification rebuilt past a stale Epic
    says nothing of a design built on the old decision. A record of acceptances alone (_conformance.md) covers all."""
    def body(r):
        epic, ard = _epic_chain(r)
        folder = os.path.dirname(epic)
        own, design = folder + "/specification.md", folder + "/design.md"
        r.write(design, "---\nkind: design\n---\n# D\n\n## Approach\n\nCards.\n")
        stamp(r.root, "main", os.path.join(r.root, design), capture(r.root, "main", [ard], []))
        r.commit()
        _edit(r, ard, "**Rule:** one gateway.", "**Rule:** two gateways.")
        r.write(own, SPEC)
        stamp(r.root, "main", os.path.join(r.root, own), capture(r.root, "main", [epic, ard], []))
        accept(r.root, os.path.join(r.root, own), check(r.root, "main", [epic]))
        r.commit()
        res = check(r.root, "main", [own, design], accepted_from=[os.path.join(r.root, own), os.path.join(r.root, design)])
        _check("the Epic's link is accepted, the design's asked",
               [a["downstream"] for a in res["accepted"]] == [epic] and [x["downstream"] for x in res["stale"]] == [design],
               json.dumps(res))
        r.write(f"{folder}/_conformance.md", "---\nkind: conformance\n---\n# C\n")
        accept(r.root, os.path.join(r.root, folder, "_conformance.md"), check(r.root, "main", [design]))
        res = check(r.root, "main", [own, design], accepted_from=[os.path.join(r.root, folder, "_conformance.md")])
        _check("a record of acceptances alone", res["stale"] == [], json.dumps(res))
    _with_repo(body)


def test_a_change_after_an_accepted_one_is_judged_alone():
    """A link whose upstream moved again after an acceptance lists what the accepted copy did not hold yet, and is judged by
    that: the change accepted already asks for nothing, and one accepted and then changed again is reported like any other."""
    MINUTE, HOUR, DAY = "within one minute", "within one hour", "within one day"
    CARD = ("charged once", "charged twice")

    def world(covers, *steps):
        """(changed, added, withdrawn, touches, unsure, recommend, whether an accepted copy is named) of the Epic's link to the
        PRD after each step: an (old, new) edit of the PRD, or "accept", by the Epic's own specification."""
        out = []

        def body(r):
            folder = f"{r.dir}/EPIC-PRD-1-01-payments"
            epic, own = f"{folder}/epic.md", f"{folder}/specification.md"
            os.makedirs(os.path.join(r.root, folder))
            r.write(r.prd, PRD2)
            r.commit()
            r.write(epic, _epic2(covers))
            stamp(r.root, "main", os.path.join(r.root, epic), capture(r.root, "main", [r.prd], []))
            r.commit()
            r.write(own, SPEC)
            stamp(r.root, "main", os.path.join(r.root, own), capture(r.root, "main", [epic], []))
            for step in steps:
                if step == "accept":
                    accept(r.root, os.path.join(r.root, own), check(r.root, "main", [epic], accepted_from=[os.path.join(r.root, own)]))
                    continue
                if step == "forget":  # the accepted blob is one the clone does not hold
                    r.write(own, re.sub(r"(accepted:\n  - path: .*\n    blob: ).*", r"\g<1>" + "e" * 40, r.read(own)))
                    continue
                if step == "lose":  # its history names the accepted blob, and the clone does not hold it
                    blob = r.run("rev-parse", f"main:{r.prd}")
                    os.unlink(os.path.join(r.root, ".git", "objects", blob[:2], blob[2:]))
                    continue
                if step == "strange":  # the Epic was built from a copy that no commit of the default branch held
                    blob = r.sp.run(["git", "-C", r.root, "hash-object", "-w", "--stdin"], input=(PRD2 + "\n").encode(), capture_output=True).stdout.decode().strip()
                    r.write(epic, re.sub(r"(    blob: ).*", r"\g<1>" + blob, r.read(epic)))
                    r.commit()
                    continue
                if step == "restamp":  # the Epic is revised against the PRD as it now stands
                    stamp(r.root, "main", os.path.join(r.root, epic), capture(r.root, "main", [r.prd], []))
                    r.commit()
                    continue
                _edit(r, r.prd, *step)
            res = check(r.root, "main", [epic], accepted_from=[os.path.join(r.root, own)])
            for s in res["stale"]:
                out.append((s["changed"], s["added"], s["withdrawn"], s["touches"], s["unsure"], res["recommend"], bool(s["accepted_copy"])))
            out.append(len(res["accepted"]))
        _with_repo(body)
        return out
    two, one = "- [US#2], [AC#3], [AC#4]", "- [US#1], [AC#1], [AC#2]"
    AC5 = ("shows the reason.\n", "shows the reason.\n- [AC#5] It is logged.\n")
    for name, covers, steps, want in (
            ("accepted", two, [(MINUTE, HOUR), "accept"], [1]),
            ("another Epic's criterion after it", two, [(MINUTE, HOUR), "accept", CARD], [(["[AC#1]"], [], [], [], [], "proceed", True), 0]),
            ("the accepted one, changed again", two, [(MINUTE, HOUR), "accept", (HOUR, DAY), CARD],
             [(["[AC#1]", "[AC#3]"], [], [], ["[AC#3]"], [], "stop", True), 0]),
            ("the accepted one, put back", two, [(MINUTE, HOUR), "accept", (HOUR, MINUTE), CARD], [(["[AC#1]"], [], [], [], [], "proceed", True), 0]),
            ("one of two accepted ones, put back", two, [(MINUTE, HOUR), CARD, "accept", (HOUR, MINUTE)], [1]),
            ("a note after it", two, [(MINUTE, HOUR), "accept", ("## Use cases", "## Engineering review\n\n- [ ] a note\n\n## Use cases")], [1]),
            ("a criterion accepted as new, then changed", one, [AC5, "accept", ("It is logged.", "It is logged twice.")],
             [([], ["[AC#5]"], [], [], ["[AC#5]"], "neither", True), 0]),
            ("two acceptances, the later one counts", two, [(MINUTE, HOUR), "accept", CARD, "accept", ("in euro", "in dollars")], [(["[FR#1]"], [], [], [], [], "proceed", True), 0]),
            ("an accepted copy the clone lacks", two, [(MINUTE, HOUR), "accept", "forget", CARD], [(["[AC#1]", "[AC#3]"], [], [], ["[AC#3]"], [], "stop", False), 0]),
            ("an accepted copy lost from the clone", two, [(MINUTE, HOUR), "accept", "lose", CARD], [(["[AC#1]", "[AC#3]"], [], [], ["[AC#3]"], [], "stop", False), 0]),
            # an acceptance of a copy older than the one the Epic was then revised at says nothing of what moved since
            ("an acceptance the Epic outran", two, [(MINUTE, HOUR), "accept", (HOUR, DAY), "restamp", CARD], [(["[AC#1]"], [], [], [], [], "proceed", False), 0]),
            ("an acceptance the Epic outran, its text put back", two, [(MINUTE, HOUR), "accept", (HOUR, DAY), "restamp", (DAY, HOUR), CARD],
             [(["[AC#1]", "[AC#3]"], [], [], ["[AC#3]"], [], "stop", False), 0]),
            # accepted whatever its age: a second acceptance of one copy leaves the record as it stands, and no run could tell it
            ("the PRD back at the outrun acceptance's very copy", two, [(MINUTE, HOUR), "accept", (HOUR, DAY), "restamp", (DAY, HOUR)], [1]),
            ("and accepted anew", two, [(MINUTE, HOUR), "accept", (HOUR, DAY), "restamp", CARD, "accept", ("in euro", "in dollars")],
             [(["[FR#1]"], [], [], [], [], "proceed", True), 0]),
            ("a recorded copy its history does not show", two, [(MINUTE, HOUR), "accept", "strange", CARD], [(["[AC#1]", "[AC#3]"], [], [], ["[AC#3]"], [], "stop", False), 0]),
            ("nothing accepted", two, [(MINUTE, HOUR), CARD], [(["[AC#1]", "[AC#3]"], [], [], ["[AC#3]"], [], "stop", False), 0])):
        got = world(covers, *steps)
        _check(f"since an acceptance: {name}", got == want, f"{got} != {want}")


def test_the_newest_of_several_acceptances():
    """Two documents of the unit accepted two copies: the newer one is the base, in whichever order they are given; and an
    acceptance by a document not built on the stale one is no base."""
    def body(r):
        epic, _ = _epic_chain(r, _epic2("- [US#2], [AC#4]"))
        folder = os.path.dirname(epic)
        docs = [f"{folder}/specification.md", f"{folder}/design.md"]
        for n, doc in enumerate(docs):
            r.write(doc, "---\nkind: x\n---\n# X\n")
            stamp(r.root, "main", os.path.join(r.root, doc), capture(r.root, "main", [epic], []))
            _edit(r, r.prd, "within one minute" if not n else "within 2 minutes", f"within {n + 2} minutes")
            accept(r.root, os.path.join(r.root, doc), check(r.root, "main", [epic]))
            r.commit()
        _edit(r, r.prd, "to pay by card, so", "to use a card, so")
        for given in (docs, docs[::-1]):
            res = check(r.root, "main", [epic], accepted_from=[os.path.join(r.root, d) for d in given])
            link = next(s for s in res["stale"] if s["downstream"] == epic)
            _check(f"the newer acceptance, given {given[0][-9:]} first", (link["changed"], res["recommend"]) == (["[US#1]"], "proceed"), json.dumps(res))
        other = f"{r.dir}/other.md"
        r.write(other, r.read(docs[1]))
        stamp(r.root, "main", os.path.join(r.root, other), capture(r.root, "main", [r.prd], []))
        accept(r.root, os.path.join(r.root, other), {"stale": [{"upstream": r.prd, "current": {"blob": r.run("rev-parse", f"main~1:{r.prd}")}}]})
        link = check(r.root, "main", [epic], accepted_from=[os.path.join(r.root, other)])["stale"][0]
        _check("not built on it", link["accepted_copy"] is None and "[AC#4]" in link["changed"], json.dumps(link))
    _with_repo(body)


def test_the_order_in_which_copies_stood_on_the_default_branch():
    """Two pull requests change one criterion; the one written first merges last, as a merge commit, a squash or a rebase. The
    order that counts is the one the default branch took them in, never the one their commits were written in: a copy
    accepted before the Epic was revised at the other is spent, and one accepted after it counts."""
    ONE, TWO, THREE = "within one minute", "within two minutes", "within three minutes"
    ways = {"merge": [("merge", "-q", "--no-ff", "-X", "theirs", "-m", "B", "B")],
            "squash": [("merge", "-q", "--squash", "-X", "theirs", "B"), ("commit", "-q", "-m", "B")],
            "rebase": [("cherry-pick", "-X", "theirs", "B")]}

    def world(way, accepted_first):
        out = {}

        def body(r):
            def at(day):
                os.environ["GIT_COMMITTER_DATE"] = os.environ["GIT_AUTHOR_DATE"] = f"2026-01-{day:02d}T00:00:00Z"
            folder = f"{r.dir}/EPIC-PRD-1-01-payments"
            epic, own = f"{folder}/epic.md", f"{folder}/specification.md"
            here = {doc: os.path.join(r.root, doc) for doc in (epic, own)}
            os.makedirs(os.path.join(r.root, folder))

            def revised():
                stamp(r.root, "main", here[epic], capture(r.root, "main", [r.prd], []))
                r.commit()

            def accepted():
                accept(r.root, here[own], check(r.root, "main", [epic], accepted_from=[here[own]]))
                r.commit()
            at(1)
            r.write(r.prd, PRD2)
            r.commit()
            r.write(epic, _epic2("- [US#2], [AC#3], [AC#4]"))
            revised()
            r.write(own, SPEC)
            stamp(r.root, "main", here[own], capture(r.root, "main", [epic], []))
            r.commit()
            for day, name, text in ((5, "B", THREE), (10, "A", TWO)):
                at(day)
                r.run("switch", "-q", "-c", name, "main")
                _edit(r, r.prd, ONE, text)
                r.run("switch", "-q", "main")
            at(12)
            r.run("merge", "-q", "--no-ff", "-m", "A", "A")
            (accepted if accepted_first else revised)()
            at(20)
            for step in ways[way]:
                r.run(*step)
            (revised if accepted_first else accepted)()
            at(25)
            if accepted_first:  # the Epic holds B's text: put back to A's, once accepted, it is behind again
                _edit(r, r.prd, THREE, TWO)
            _edit(r, r.prd, "charged once", "charged twice")
            res = check(r.root, "main", [epic], accepted_from=[here[own]])
            out.update(res["stale"][0], recommend=res["recommend"])
        was = {k: os.environ.get(k) for k in ("GIT_COMMITTER_DATE", "GIT_AUTHOR_DATE")}
        try:
            _with_repo(body)
        finally:
            for k, v in was.items():
                os.environ.pop(k, None) if v is None else os.environ.update({k: v})
        return out["changed"], out["recommend"], bool(out["accepted_copy"])
    for way in ways:
        _check(f"{way}: accepted, then outrun", world(way, True) == (["[AC#1]", "[AC#3]"], "stop", False), str(world(way, True)))
        _check(f"{way}: accepted after the Epic was revised", world(way, False) == (["[AC#1]"], "proceed", True), str(world(way, False)))


def test_specification_behind_a_decision():
    """The PRD-level specification behind the ARD, under an Epic: a decision binds a criterion whether the Epic cites it
    or not, so an uncited one leaves the recommendation open and a cited one keeps Stop."""
    for edit, touches, unsure, recommend in (
            (("invoices are mailed.", "invoices are sent."), [], ["[AD#9]"], "neither"),
            (("**Rule:** one gateway.", "**Rule:** two gateways."), ["[AD#1]"], [], "stop")):
        def body(r):
            epic, ard = _epic_chain(r)
            stamp(r.root, "main", os.path.join(r.root, r.spec), capture(r.root, "main", [r.prd, ard], []))
            r.commit()
            stamp(r.root, "main", os.path.join(r.root, epic), capture(r.root, "main", [r.prd, r.spec], []))
            r.commit()
            _edit(r, ard, *edit)
            res = check(r.root, "main", [epic])
            link = res["stale"][0]
            _check("a decision above the Epic", (link["downstream"], link["touches"], link["unsure"], res["recommend"])
                   == (r.spec, touches, unsure, recommend), json.dumps(res))
        _with_repo(body)


def test_epics_own_documents():
    """The Epic's own specification behind the PRD-level documents: an item neither it nor the Epic cites does not
    touch it, one its own text cites does, and a moved decision binds whether cited or not, so it cannot be told."""
    def world(edit, up_of, cited=""):
        out = {}

        def body(r):
            epic, ard = _epic_chain(r)
            own = os.path.dirname(epic) + "/specification.md"
            r.write(own, SPEC.replace("PRD-1\n", "PRD-1-01\n") + cited)
            stamp(r.root, "main", os.path.join(r.root, own), capture(r.root, "main", [r.prd, ard, epic], []))
            r.commit()
            _edit(r, {"prd": r.prd, "ard": ard}[up_of], *edit)
            res = check(r.root, "main", [own])
            out.update(res, link=next(s for s in res["stale"] if s["downstream"] == own))
        _with_repo(body)
        return out
    minute = ("within one minute", "within two minutes")
    _check("own: not cited", world(minute, "prd")["link"]["touches"] == [])
    got = world(minute, "prd", "\nDerived from [AC#4].\n")
    _check("own: only its text's own ids are added", world(minute, "prd", "\nDerived from [AC#1].\n")["link"]["touches"] == [])
    _check("own: cited by its text", got["link"]["touches"] == ["[AC#4]"] and got["recommend"] == "stop", json.dumps(got))
    got = world(("invoices are mailed.", "invoices are sent."), "ard")
    _check("own: a decision binds uncited", got["link"]["touches"] == [] and got["link"]["unsure"] == ["[AD#9]"]
           and got["recommend"] == "neither", json.dumps(got))


def test_moved_since_the_capture():
    """moved names each captured input the default branch has moved since the run read it, with its items, and nothing
    else: not a note, not a copy the run read that has since landed as read, not a file a working copy alone changed."""
    def body(r):
        r.chain()
        ard = f"{r.dir}/ard.md"
        r.write(ard, ARD)
        r.commit()
        cap = capture(r.root, "main", [r.prd], [r.spec, ard])
        _check("nothing moved", moved(r.root, "main", cap) == {"moved": [], "gone": [], "landed": []}, str(moved(r.root, "main", cap)))
        _edit(r, r.spec, "- **Open questions**: 0", "- **Open questions**: 1")
        _edit(r, ard, "**Rule:** one gateway.", "**Rule:** two gateways.")
        got = moved(r.root, "main", cap)
        _check("the changed decision alone", [(m["path"], m["changed"], m["added"], m["withdrawn"]) for m in got["moved"]]
               == [(ard, ["[AD#1]"], [], [])] and got["gone"] == [], json.dumps(got))
        _check("both copies named", got["moved"][0]["read"]["blob"] == cap[2]["blob"]
               and got["moved"][0]["current"]["blob"] == r.run("rev-parse", f"main:{ard}"), json.dumps(got))
        r.run("rm", "-q", ard)
        r.commit()
        got = moved(r.root, "main", cap)
        _check("an input gone from the branch", got == {"moved": [], "gone": [ard], "landed": []}, json.dumps(got))
    _with_repo(body)

    def local(r):
        r.chain()
        r.write(r.prd, PRD.replace("within one minute", "within two minutes"))  # an edit this run reads, not landed
        new = f"{r.dir}/epic.md"
        r.write(new, EPIC)                                                      # a file no commit holds
        cap = capture(r.root, "main", [], [r.prd, new])
        _check("a working copy that differed when read", moved(r.root, "main", cap) == {"moved": [], "gone": [], "landed": []},
               str(moved(r.root, "main", cap)))
        r.commit()
        _check("landed as read", moved(r.root, "main", cap) == {"moved": [], "gone": [], "landed": []}, str(moved(r.root, "main", cap)))
        _edit(r, r.prd, "within two minutes", "within three minutes")
        got = moved(r.root, "main", cap)
        _check("then moved on", [(m["path"], m["changed"]) for m in got["moved"]] == [(r.prd, ["[AC#4]"])], json.dumps(got))
    _with_repo(local)

    def behind(r):
        r.chain()
        old = r.read(r.prd)
        _edit(r, r.prd, "within one minute", "within two minutes")
        r.write(r.prd, old)  # a checkout behind the branch, captured after the branch was fetched
        cap = capture(r.root, "main", [], [r.prd])
        got = moved(r.root, "main", cap)
        _check("an older copy of the branch's own", [(m["path"], m["changed"]) for m in got["moved"]] == [(r.prd, ["[AC#4]"])],
               json.dumps(got))
        _check("an older copy is no amendment", "amended" not in got["moved"][0], json.dumps(got))
        again = recapture(r.root, cap, got, [r.prd])
        _check("taken in is marked, for a later session", again[0].get("taken") is True and "taken" not in cap[0], str(again))
    _with_repo(behind)


def test_an_older_copy_behind_a_merge():
    """A copy the default branch held is its own older copy whichever side a merge then took: one it dropped for the
    branch's whole, and one only a merge commit ever wrote."""
    def side(r, text, merged):
        """A branch cut here holds <text>, the default branch is edited twice meanwhile, and their merge holds <merged>: the
        copy between the two edits, which no diff against the merge shows."""
        r.run("switch", "-q", "-c", "side")
        r.write(r.prd, text)
        r.commit()
        r.run("switch", "-q", "main")
        _edit(r, r.prd, "within one minute", "within an hour")
        old = r.read(r.prd)
        _edit(r, r.prd, "within an hour", "within a day")
        r.sp.run(["git", "-C", r.root, "merge", "-q", "side"], capture_output=True)
        r.write(r.prd, merged)
        r.commit("m")
        return old

    def told(name, r, old):
        r.write(r.prd, old)
        got = moved(r.root, "main", capture(r.root, "main", [], [r.prd]))["moved"]
        _check(name, [(m["changed"], m.get("amended")) for m in got] == [(["[AC#4]"], None)], json.dumps(got))

    def dropped(r):
        r.chain()
        new = PRD.replace("within one minute", "within two minutes")
        told("the side a merge dropped", r, side(r, new, new))
    _with_repo(dropped)

    def written(r):
        r.chain()
        mine = PRD.replace("within one minute", "within three minutes")
        side(r, PRD.replace("within one minute", "within two minutes"), mine)
        r.run("switch", "-q", "-c", "late", "main^1")
        r.write(r.prd, PRD.replace("within one minute", "within four minutes"))
        r.commit()
        r.run("switch", "-q", "main")
        r.run("merge", "-q", "-s", "ours", "-m", "m", "late")
        r.run("read-tree", "-u", "--reset", "late")
        r.run("commit", "-q", "--amend", "-m", "m")
        told("one a merge alone wrote", r, mine)
    _with_repo(written)


def test_a_document_that_lands_while_the_run_works():
    """moved names each document of a kind the run's own is built from that the default branch gained since the capture in a
    folder the run reads: not one that stood then unread, one the run read from its own branch, one below or beside the
    run's document, nor another Epic's; and, of a capture an earlier release took, none."""
    def land(r, *names):
        for name in names:
            _write_bytes(r, f"{r.dir}/{name}", ARD.encode())
        r.commit()

    def body(r):
        r.chain()
        land(r, "ard-old.md")
        r.write(f"{r.dir}/ard-mine.md", ARD)
        cap = capture(r.root, "main", [], [r.prd, f"{r.dir}/ard-mine.md"])
        own, epics = os.path.join(r.root, r.spec), f"{r.dir}/EPIC-PRD-1-01-cards"
        _check("nothing landed", moved(r.root, "main", cap, own)["landed"] == [])
        land(r, "ard.md", "grounding/code-grounding.md", "threat-model.md", "notes.md", "EPIC-PRD-1-01-cards/ard.md", "EPIC-PRD-1-01-cards/ard-mail.md", "EPIC-PRD-1-01-cards/epic.md")
        got = moved(r.root, "main", cap, own)
        _check("for the PRD's specification", got == {"moved": [], "gone": [], "landed": [f"{r.dir}/ard.md", f"{r.dir}/grounding/code-grounding.md"]}, json.dumps(got))
        got = moved(r.root, "main", cap, os.path.join(r.root, epics, "specification.md"))["landed"]
        _check("for an Epic's, its own folder too", got == [f"{epics}/ard-mail.md", f"{epics}/ard.md", f"{epics}/epic.md", f"{r.dir}/ard.md", f"{r.dir}/grounding/code-grounding.md"], str(got))
        got = moved(r.root, "main", cap, os.path.join(r.root, epics, "ard.md"))["landed"]
        _check("for an Epic's ARD, the PRD's and none beside it", got == [f"{epics}/epic.md", f"{r.dir}/ard.md", f"{r.dir}/grounding/code-grounding.md"], str(got))
        got = moved(r.root, "main", cap, os.path.join(r.root, r.design))["landed"]
        _check("for a design", got == [f"{r.dir}/ard.md", f"{r.dir}/threat-model.md"], str(got))
        _check("with no document", moved(r.root, "main", cap)["landed"] == [])
        _check("an earlier release's capture", moved(r.root, "main", [{k: v for k, v in e.items() if k != "ref_commit"} for e in cap], own)["landed"] == [])
        lost = [dict(e, ref_commit="e" * 40) for e in cap]
        _check("a commit the clone does not hold", moved(r.root, "main", lost, own)["landed"] == [])
        _edit(r, r.prd, "within one minute", "within two minutes")
        again = recapture(r.root, cap, moved(r.root, "main", cap, own), [r.prd])
        _check("still named after a change is taken in", len(moved(r.root, "main", again, own)["landed"]) == 2, str(again))
    _with_repo(body)


def test_a_document_that_lands_above_the_epic():
    """A design of an Epic reads nothing in the PRD folder until that holds an ARD: the first one that lands there is named all
    the same, and no document of a sibling Epic, nor of the BRD a PRD folder stands in."""
    def body(r):
        r.chain()
        mine, other = f"{r.dir}/EPIC-PRD-1-01-cards", f"{r.dir}/EPIC-PRD-1-02-refunds"
        for name, text in (("epic.md", _epic2("- [US#1]")), ("specification.md", SPEC)):
            _write_bytes(r, f"{mine}/{name}", text.encode())
        r.commit()
        cap = capture(r.root, "main", [], [f"{mine}/specification.md", f"{mine}/epic.md"])
        for name in ("ard.md", "threat-model.md", "decisions.md", f"{os.path.basename(other)}/ard.md", f"{os.path.basename(other)}/epic.md"):
            _write_bytes(r, f"{r.dir}/{name}", ARD.encode())
        r.commit()
        got = moved(r.root, "main", cap, os.path.join(r.root, mine, "design.md"))["landed"]
        _check("the PRD folder's first ARD and threat model", got == [f"{r.dir}/ard.md", f"{r.dir}/threat-model.md"], str(got))
        old = "specifications/OLD-1-01-legacy"  # an Epic folder of an earlier release: no prefix, its epic.md says what it is
        _write_bytes(r, f"specifications/OLD-1-x/{os.path.basename(old)}/epic.md", _epic2("- [US#1]").encode())
        r.commit()
        cap = capture(r.root, "main", [], [f"specifications/OLD-1-x/{os.path.basename(old)}/epic.md"])
        _write_bytes(r, "specifications/OLD-1-x/ard.md", ARD.encode())
        r.commit()
        got = moved(r.root, "main", cap, os.path.join(r.root, "specifications/OLD-1-x", os.path.basename(old), "design.md"))["landed"]
        _check("above an Epic folder with no prefix", got == ["specifications/OLD-1-x/ard.md"], str(got))
        brd = "specifications/BRD-2-shop"
        _write_bytes(r, f"{brd}/PRD-2-01-pay/prd.md", PRD.encode())
        r.commit()
        cap = capture(r.root, "main", [], [f"{brd}/PRD-2-01-pay/prd.md"])
        for name in ("decisions.md", "ard.md"):
            _write_bytes(r, f"{brd}/{name}", ARD.encode())
        r.commit()
        got = moved(r.root, "main", cap, os.path.join(r.root, brd, "PRD-2-01-pay/specification.md"))["landed"]
        _check("none of the BRD above a slice", got == [], str(got))
    _with_repo(body)


def test_a_specification_that_lands_above_the_epic():
    """An Epic's specification is built on the PRD-level one: the one that lands while the Epic's run works is named, and no
    specification of the run's own folder or of a sibling Epic; a PRD-level run and a design are named none."""
    def body(r):
        r.write(r.prd, PRD)
        mine, other = f"{r.dir}/EPIC-PRD-1-01-cards", f"{r.dir}/EPIC-PRD-1-02-refunds"
        for folder in (mine, other):
            _write_bytes(r, f"{folder}/epic.md", _epic2("- [US#1]").encode())
        r.commit()
        cap = capture(r.root, "main", [], [r.prd, f"{mine}/epic.md"])
        for folder in (r.dir, mine, other):
            _write_bytes(r, f"{folder}/specification.md", SPEC.encode())
        r.commit()

        def landed(captured, doc):
            return moved(r.root, "main", captured, os.path.join(r.root, doc))["landed"]
        got = landed(cap, f"{mine}/specification.md")
        _check("the PRD-level specification, for an Epic's", got == [f"{r.dir}/specification.md"], str(got))
        got = landed([e for e in cap if e["path"] == r.prd], f"{r.dir}/specification.md")
        _check("none, for the PRD-level one", got == [], str(got))
        got = landed(cap, f"{mine}/design.md")
        _check("none, for a design", got == [], str(got))
    _with_repo(body)


def test_moved_reads_at_the_documents_altitude():
    """With the document the run writes, an upstream's records at another altitude are left out, as check leaves them."""
    def body(r):
        dec = f"{r.dir}/decisions.md"
        text = "- id: [VD#1]\n  altitude: product\n  text: a\n- id: [VD#2]\n  altitude: implementation\n  text: b\n"
        r.write(dec, text)
        r.commit()
        cap = capture(r.root, "main", [dec], [])
        r.write(dec, text.replace("text: a", "text: c"))
        r.commit()
        _check("a product decision, for a specification", moved(r.root, "main", cap, "specification.md")["moved"] == [])
        _check("with no document", moved(r.root, "main", cap)["moved"][0]["changed"] == ["[VD#1]"])
    _with_repo(body)


def test_recapture_takes_the_copy_that_was_shown():
    """recapture takes, for each path it is given, the copy a moved call listed -- the one the run then reads -- whatever
    the branch holds by now, so a change that lands in between is still a move; every other entry is kept as it was."""
    def body(r):
        r.chain()
        ard = f"{r.dir}/ard.md"
        r.write(ard, ARD)
        r.commit()
        cap = capture(r.root, "main", [], [r.prd, r.spec, ard])
        _edit(r, r.prd, "within one minute", "within two minutes")
        _edit(r, ard, "**Rule:** one gateway.", "**Rule:** two gateways.")
        shown = moved(r.root, "main", cap)
        _edit(r, ard, "no card number is stored", "no card number is ever stored")  # lands while the run reads
        got = recapture(r.root, cap, shown, [ard])
        _check("order and the other entries kept", [e["path"] for e in got] == [r.prd, r.spec, ard] and got[:2] == cap[:2], str(got))
        _check("the copy that was shown", got[2]["blob"] == shown["moved"][1]["current"]["blob"] != r.run("rev-parse", f"main:{ard}")
               and got[2].get("taken") is True, str(got))
        _check("what landed since is a move", [(m["path"], m["changed"]) for m in moved(r.root, "main", got)["moved"]]
               == [(r.prd, ["[AC#4]"]), (ard, ["[AD#2]"])], str(moved(r.root, "main", got)))
        for bad in (["specifications/other.md"], [], [r.spec]):
            try:
                recapture(r.root, cap, shown, bad)
            except LineageError:
                continue
            raise AssertionError(f"recapture of {bad} was not refused")
    _with_repo(body)


def test_a_branch_s_own_document_is_never_replaced():
    """An input the default branch did not hold when it was read, and then holds in another copy, is this branch's own."""
    def body(r):
        r.chain()
        r.run("switch", "-q", "-c", "design/x")
        own = f"{r.dir}/EPIC-PRD-1-02-own/epic.md"
        os.makedirs(os.path.join(r.root, os.path.dirname(own)))
        r.write(own, _epic2("- [US#1]", "Mine."))
        cap = capture(r.root, "main", [], [own])
        r.run("switch", "-q", "main")
        r.write(own, _epic2("- [US#1]", "An older one."))
        r.commit()
        got = moved(r.root, "main", cap)["moved"]
        _check("it is said, and marked", [(m.get("amended"), m.get("new_there"), m["added"] + m["changed"] + m["withdrawn"]) for m in got] == [(True, True, [])], str(got))
        try:
            recapture(r.root, cap, {"moved": got}, [own])
            _check("never taken in", False)
        except LineageError:
            pass
    _with_repo(body)


def test_an_entry_with_no_blob_stops_nothing():
    def body(r):
        r.chain()
        doc = os.path.join(r.root, r.spec)
        r.write(r.spec, re.sub(r"\n    blob: .*", "", r.read(r.spec), count=1))
        res = os.path.join(r.root, ".git", "nb-check.json")
        with open(res, "w", encoding="utf-8") as fh:
            json.dump({"stale": [], "missing": [], "accepted": []}, fh)
        accept(r.root, doc, _load_json(res))
        _check("accept keeps the entry as it stands", "path:" in r.read(r.spec) and "None" not in r.read(r.spec), r.read(r.spec)[:300])
        before = r.read(r.spec)
        r.write(r.spec, before.replace("upstreams:\n", "upstreams:\n  - blob: " + "a" * 40 + "\n    version: null\n", 1))
        accept(r.root, doc, _load_json(res))
        _check("an entry with no path is read again", len(read_record(r.read(r.spec))[0]["upstreams"]) == len(read_record(before)[0]["upstreams"]) + 1, r.read(r.spec)[:300])
        r.write(r.spec, before)
        broken = r.read(r.spec).replace("\n---\n", "\naccepted:\n  - path: specifications/PRD-9-gone/prd.md\n---\n", 1)
        r.write(r.spec, broken)
        r.commit()
        check(r.root, "main", [r.spec], doc)
        stamp(r.root, "main", doc, capture(r.root, "main", [r.prd], []))
        _check("stamp carries no acceptance of nothing", "None" not in r.read(r.spec) and "PRD-9" not in r.read(r.spec), r.read(r.spec)[:300])
        os.unlink(res)
    _with_repo(body)


def test_one_folder_in_two_spellings():
    """The Epic's own folder is its own whichever form a record writes its name in."""
    import unicodedata
    _check("composed and decomposed", _same_folder(unicodedata.normalize("NFC", "a/EPIC-1-l\u00f6sch/design.md"), unicodedata.normalize("NFD", "a/EPIC-1-l\u00f6sch/epic.md"))
           and not _same_folder("a/b/design.md", "a/c/epic.md"))


def test_moved_beside_an_amendment():
    """A copy that carries edits of its own branch is not an older copy: what moved is what the branch changed since the
    capture, never this copy's own edits read as the branch's withdrawals, and recapture refuses to replace it."""
    def body(r):
        r.chain()
        r.write(r.prd, PRD.replace("## Acceptance Criteria\n", "### [US#3]: Refunds\n\nAs a buyer, I want refunds.\n\n## Acceptance Criteria\n"))
        cap = capture(r.root, "main", [], [r.prd])
        r.run("stash", "-q")
        _edit(r, r.prd, "within one minute", "within two minutes")
        got = moved(r.root, "main", cap)["moved"]
        _check("the branch's change alone", [(m["changed"], m["added"], m["withdrawn"], m.get("amended")) for m in got]
               == [(["[AC#4]"], [], [], True)], json.dumps(got))
        try:
            recapture(r.root, cap, {"moved": got}, [r.prd])
        except LineageError:
            return
        raise AssertionError("an amended copy was replaced")
    _with_repo(body)


def test_moved_and_recapture_command_line():
    """Both as a command calls them, a capture file an earlier release wrote (no at_ref) read too; and one path in two
    capture files, taken before and after the branch moved, is still one entry to stamp."""
    import contextlib
    import io

    def run(*argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = main(["lineage.py", *argv])
        return code, out.getvalue()

    def body(r):
        r.chain()
        a, b = os.path.join(r.root, "a.json"), os.path.join(r.root, "b.json")
        base = ("--specs", r.root, "--ref", "main")
        run("capture", *base, "--from-disk", r.prd, "--out", a)
        old = [{k: v for k, v in e.items() if k != "at_ref"} for e in _load_json(a)]
        with open(a, "w", encoding="utf-8") as fh:
            json.dump(old, fh)
        _edit(r, r.prd, "within one minute", "within two minutes")
        code, out = run("moved", *base, "--capture", a, "--doc", r.design)
        _check("moved exits 0", code == 0 and [m["path"] for m in json.loads(out)["moved"]] == [r.prd], out)
        shown = os.path.join(r.root, "shown.json")
        code, _ = run("moved", *base, "--capture", a, "--doc", r.design, "--out", shown)
        _check("moved writes --out", code == 0 and _load_json(shown) == json.loads(out))
        code, _ = run("recapture", "--specs", r.root, "--capture", a, "--moved", shown, "--path", r.prd, "--out", b)
        _check("recapture writes --out, not --capture", code == 0 and _load_json(a) == old
               and _load_json(b)[0]["blob"] == r.run("rev-parse", f"main:{r.prd}"))
        code, out = run("moved", *base, "--capture", b)
        _check("nothing moved after", code == 0 and json.loads(out)["moved"] == [], out)
        code, _ = run("moved", "--specs", r.root, "--ref", "nosuch", "--capture", b)
        _check("a ref that does not resolve", code == 1)
        two = os.path.join(r.root, "c.json")
        with open(two, "w", encoding="utf-8") as fh:
            json.dump([dict(e, at_ref=None) for e in _load_json(b)], fh)
        code, _ = run("stamp", *base, "--doc", os.path.join(r.root, r.design), "--capture", b, "--capture", two)
        ups = read_record(r.read(r.design))[0]["upstreams"]
        _check("one entry stamped", code == 0 and [e["path"] for e in ups] == [r.prd], str(ups))
    _with_repo(body)


SESSION = "# Session\n\n## Run environment\n\n- specs_path: /specs\n\n## Decisions\n\n- Stage 1 settled.\n"


def test_a_session_file_keeps_the_versions_it_was_built_on():
    """keep writes the capture into the session file, in place where it stands already, and every other byte is kept: what is
    appended after it, a CRLF file's line ends, and a heading of the same name that holds no such block."""
    def body(r):
        r.chain()
        name = f"{r.dir}/_session.md"
        doc, one = os.path.join(r.root, name), capture(r.root, "main", [r.spec], [r.prd])
        for text in (SESSION, SESSION.replace("\n", "\r\n"), SESSION.rstrip("\n"), "## Inputs read\n\nBy hand.\n"):
            _write_bytes(r, name, text.encode())
            _check("nothing kept", kept(r.root, doc) is None)
            keep(r.root, doc, one)
            held = _see(doc)
            _check("the capture, whole", kept(r.root, doc) == one, held)
            _check("the rest as it was", held.startswith(text) and (("\r\n" in text) == ("\n" not in held.replace("\r\n", ""))), repr(held))
            _put(doc, held + "- Stage 2 settled.\n")
            two = [dict(one[0], blob="b" * 40, taken=True)]
            keep(r.root, doc, two)
            _check("written over in place", kept(r.root, doc) == two and _see(doc).startswith(text) and _see(doc).endswith("```" + _eol_of(text) + "- Stage 2 settled.\n")
                   and _see(doc).count("```json") == 1, _see(doc))
        for bad in ("not json", "{}", '[{"path": "../x", "blob": "%s"}]' % ("a" * 40), '[{"path": "a/prd.md", "blob": "main:x"}]', '[{"path": "a/prd.md", "blob": "%s", "at_ref": "--all"}]' % ("a" * 40)):
            _put(doc, SESSION)
            keep(r.root, doc, one)
            _put(doc, re.sub(r"(```json\n).*?(\n```)", lambda m: m.group(1) + bad + m.group(2), _see(doc), flags=re.S))
            try:
                kept(r.root, doc)
            except LineageError:
                continue
            raise AssertionError(f"an unreadable record was read: {bad}")
    _with_repo(body)


def test_a_resumed_session_compares_with_the_versions_its_stages_were_built_on():
    """resume names each input this session reads in another copy than the kept one, with its items, whoever changed it; each
    it reads and the kept capture lacks, each the other way round; and keeps to the kept copy where this checkout is behind it."""
    def body(r):
        r.chain()
        ard, name = f"{r.dir}/ard.md", f"{r.dir}/_session.md"
        r.write(ard, ARD)
        r.commit()
        r.write(name, SESSION)
        doc, first = os.path.join(r.root, name), capture(r.root, "main", [], [r.prd, ard])

        def again(*paths):
            now = capture(r.root, "main", [], list(paths))
            got, out = resume(r.root, "main", doc, now, "specification.md")
            return now, got, out
        now, got, out = again(r.prd, ard)
        _check("an older session file", got == {"recorded": False, "changed": [], "new": [], "gone": [], "behind": []} and out == now, json.dumps(got))
        keep(r.root, doc, first)
        now, got, out = again(r.prd, ard)
        _check("nothing changed", got == {"recorded": True, "changed": [], "new": [], "gone": [], "behind": []} and out == now, json.dumps(got))
        old = r.read(r.prd)
        _edit(r, r.prd, "within one minute", "within two minutes")
        now, got, out = again(r.prd, ard)
        _check("changed on the default branch, and pulled", [(c["path"], c["changed"], c["unavailable"]) for c in got["changed"]] == [(r.prd, ["[AC#4]"], False)]
               and out == now and got["behind"] == [], json.dumps(got))
        _check("the inputs-check that follows has nothing to add", moved(r.root, "main", out)["moved"] == [])
        r.write(r.prd, r.read(r.prd).replace("Pay by invoice", "Pay later"))
        now, got, out = again(r.prd, ard)
        _check("and an edit no commit holds", [c["changed"] for c in got["changed"]] == [["[AC#4]", "[US#2]"]] and out == now, json.dumps(got))
        keep(r.root, doc, capture(r.root, "main", [r.prd], [ard]))
        r.write(r.prd, old)
        now, got, out = again(r.prd, ard)
        _check("a checkout behind the kept copy", got["behind"] == [r.prd] and got["changed"] == [] and out[0]["blob"] == r.run("rev-parse", f"main:{r.prd}")
               and out[0]["taken"] is True and out[1] == now[1], json.dumps([got, out]))
        r.run("checkout", "-q", "--", r.prd)
        now, got, out = again(r.prd, r.spec)
        _check("one new, one gone", (got["new"], got["gone"], got["changed"]) == ([r.spec], [ard], []) and [e["path"] for e in out] == [r.prd, r.spec], json.dumps(got))
        _edit(r, r.prd, "## Acceptance Criteria\n", "## Acceptance Criteria\n\n## Engineering review\n\n- [ ] a note\n\n## Acceptance criteria\n")
        r.write(r.prd, r.read(r.prd).replace("\n\n## Acceptance criteria\n", ""))
        kept_now = [dict(e, blob="d" * 40) if e["path"] == ard else e for e in first]
        keep(r.root, doc, kept_now)
        now, got, out = again(r.prd, ard)
        _check("a kept copy the clone lacks", [(c["path"], c["unavailable"]) for c in got["changed"] if c["path"] == ard] == [(ard, True)] and out == now, json.dumps(got))
    _with_repo(body)

    def note(r):
        r.chain()
        doc = os.path.join(r.root, r.dir, "_session.md")
        _put(doc, SESSION)
        keep(r.root, doc, capture(r.root, "main", [], [r.spec]))
        _edit(r, r.spec, "- **Open questions**: 0", "- **Open questions**: 1")
        _check("a note is no change", resume(r.root, "main", doc, capture(r.root, "main", [], [r.spec]), None)[0]["changed"] == [])
    _with_repo(note)

    def altitude(r):
        r.chain()
        dec, doc = f"{r.dir}/decisions.md", os.path.join(r.root, r.dir, "_session.md")
        text = "- id: [VD#1]\n  altitude: product\n  text: a\n- id: [VD#2]\n  altitude: implementation\n  text: b\n"
        r.write(dec, text)
        r.commit()
        _put(doc, SESSION)
        keep(r.root, doc, capture(r.root, "main", [], [dec]))
        _edit(r, dec, "text: a", "text: c")
        got = [[c["changed"] for c in resume(r.root, "main", doc, capture(r.root, "main", [], [dec]), d)[0]["changed"]] for d in (os.path.join(r.root, r.spec), None)]
        _check("a product decision is no change for a specification", got == [[], [["[VD#1]"]]], str(got))
        _edit(r, dec, "text: b", "text: d")
        got = resume(r.root, "main", doc, capture(r.root, "main", [], [dec]), os.path.join(r.root, r.spec))[0]["changed"]
        _check("an implementation decision is", [c["changed"] for c in got] == [["[VD#2]"]], str(got))
    _with_repo(altitude)


def test_a_refined_document_compares_with_the_versions_it_was_built_on():
    """resume --built reads the versions out of the record of the document a run rewrites, as it reads a session file's; an upstream
    whose recorded path is outside its class is named by its place alone, and a document with no record says so."""
    def call(r, doc, *paths):
        a, b = os.path.join(r.root, "a.json"), os.path.join(r.root, "b.json")
        base = ("--specs", r.root, "--ref", "main")
        c = _cli("capture", *base, "--from-disk", *paths, "--out", a)
        _check("capture", c.returncode == 0, c.stderr)
        p = _cli("resume", *base, "--built", doc, "--capture", a, "--out", b)
        _check("resume --built", p.returncode == 0, p.stderr)
        return json.loads(p.stdout), _load_json(a), _load_json(b)

    def body(r):
        r.chain()
        ard, dec = f"{r.dir}/ard.md", f"{r.dir}/decisions.md"
        doc = os.path.join(r.root, ard)
        r.write(dec, "- id: [VD#1]\n  altitude: product\n  text: a\n- id: [VD#2]\n  altitude: architecture\n  text: b\n")
        r.write(ard, ARD.replace("upstreams: []\n", ""))
        r.commit()
        got, now, out = call(r, doc, r.prd, dec)
        _check("a draft with no record", got["recorded"] is False and got["changed"] == [] and out == now, json.dumps(got))
        stamp(r.root, "main", doc, capture(r.root, "main", [], [r.prd, dec]))
        r.commit()
        got, now, out = call(r, doc, r.prd, dec)
        _check("nothing changed", got == {"recorded": True, "changed": [], "new": [], "gone": [], "behind": [], "unchecked": []} and out == now, json.dumps(got))
        old = r.read(r.prd)
        _edit(r, r.prd, "within one minute", "within two minutes")
        _edit(r, dec, "text: a", "text: c")
        got, now, out = call(r, doc, r.prd, dec)
        _check("the PRD moved; a product decision is no change for an ARD", [(c["path"], c["changed"]) for c in got["changed"]] == [(r.prd, ["[AC#4]"])] and out == now, json.dumps(got))
        got, now, out = call(r, doc, r.prd, r.spec)
        _check("one new, one gone", (got["new"], got["gone"]) == ([r.spec], [dec]), json.dumps(got))
        stamp(r.root, "main", doc, capture(r.root, "main", [], [r.prd, dec]))
        r.write(r.prd, old)
        got, now, out = call(r, doc, r.prd, dec)
        _check("a checkout behind the copy the ARD took in", got["behind"] == [r.prd] and got["changed"] == [] and out[0]["taken"] is True
               and out[0]["blob"] == r.run("rev-parse", f"main:{r.prd}") and [out[0][k] for k in ("at_ref", "ref_commit")] == [now[0][k] for k in ("at_ref", "ref_commit")]
               and now[0]["ref_commit"] == r.run("rev-parse", "main"), json.dumps([got, out]))
        _check("which the later check does not name again", moved(r.root, "main", out)["moved"] == [])
        r.run("checkout", "-q", "--", r.prd)
        text = r.read(ard)
        r.write(ard, text.replace(f"path: {dec}", "path: $(touch x)/decisions.md"))
        got, now, out = call(r, doc, r.prd, dec)
        _check("a path outside its class is named by its place", got["unchecked"] == [2] and got["new"] == [dec] and got["gone"] == [] and "touch" not in json.dumps(got), json.dumps(got))
        r.write(ard, re.sub(r"(path: %s\n    blob: )[0-9a-f]+" % re.escape(r.prd), r"\1main:x", text))
        got, now, out = call(r, doc, r.prd, dec)
        _check("a blob that is no blob id has no items to list", [(c["path"], c["unavailable"]) for c in got["changed"]] == [(r.prd, True)], json.dumps(got))
    _with_repo(body)

    def two(r):
        """Two documents: the later one's record can put an input back to a newer copy, which the first is then compared with again."""
        r.chain()
        one, other = (os.path.join(r.root, r.dir, n) for n in ("ard-a.md", "ard-b.md"))
        for doc in (one, other):
            _put(doc, ARD)
        old = r.read(r.prd)
        stamp(r.root, "main", one, capture(r.root, "main", [], [r.prd]))
        _edit(r, r.prd, "within one minute", "within two minutes")
        stamp(r.root, "main", other, capture(r.root, "main", [], [r.prd]))
        r.write(r.prd, old)
        x, y, z = (os.path.join(r.root, n) for n in ("x.json", "y.json", "z.json"))
        got, now, _ = call(r, one, r.prd)
        base = ("--specs", r.root, "--ref", "main")
        _check("the first sees no change in the older copy", got["changed"] == [] and got["behind"] == [])
        with open(x, "w", encoding="utf-8") as fh:
            json.dump(now, fh)
        p = _cli("resume", *base, "--built", other, "--capture", x, "--out", y)
        _check("the second is ahead of it", p.returncode == 0 and json.loads(p.stdout)["behind"] == [r.prd], p.stderr + p.stdout)
        p = _cli("resume", *base, "--built", one, "--capture", y, "--out", z)
        got = json.loads(p.stdout)
        _check("the first, made again, names the change", [(c["path"], c["changed"]) for c in got["changed"]] == [(r.prd, ["[AC#4]"])] and _load_json(z) == _load_json(y), p.stderr + p.stdout)
        _check("and lists it as behind no more, though the file it hands on still marks it to be read by its blob", got["behind"] == [] and _load_json(z)[0]["taken"] is True)
        r.run("checkout", "-q", "--", r.prd)
        r.write(r.prd, r.read(r.prd) + "\nnever committed\n")
        stamp(r.root, "main", one, capture(r.root, "main", [], [r.prd]))
        r.run("checkout", "-q", "--", r.prd)
        got, _, _ = call(r, one, r.prd)
        _check("a copy no commit held cannot be compared", [(c["path"], c["unavailable"]) for c in got["changed"]] == [(r.prd, True)], json.dumps(got))
    _with_repo(two)

    def partial(r):
        """An older copy a partial clone never fetched is an error that names the command, never `unavailable`, and writes no file."""
        import tempfile
        r.chain()
        ard = f"{r.dir}/ard.md"
        r.write(ard, ARD)
        stamp(r.root, "main", os.path.join(r.root, ard), capture(r.root, "main", [], [r.prd]))
        r.commit()
        _edit(r, r.prd, "within one minute", "within two minutes")
        with tempfile.TemporaryDirectory() as tmp:
            specs, a, b = _partial(r, tmp, "clone", "blob:none"), os.path.join(tmp, "a.json"), os.path.join(tmp, "b.json")
            base = ("--specs", specs, "--ref", "origin/main")
            _check("capture", _cli("capture", *base, "--from-disk", r.prd, "--out", a).returncode == 0)
            p = _cli("resume", *base, "--built", os.path.join(specs, ard), "--capture", a, "--out", b)
            _check("the older copy was never fetched", p.returncode == 1 and "this clone has not fetched it; run this" in p.stderr and not os.path.exists(b), p.stderr)
            if os.geteuid() != 0:  # root writes a 0555 folder: no mount can be shown read-only here
                objects = [d for d, _, _ in os.walk(os.path.join(specs, ".git", "objects"))]
                for d in objects:
                    os.chmod(d, 0o555)
                p = _cli("resume", *base, "--built", os.path.join(specs, ard), "--capture", a, "--out", b)
                for d in objects:
                    os.chmod(d, 0o755)
                _check("on a read-only mount, a command to run elsewhere", p.returncode == 1 and "nothing can be stored here; run this where the clone can be written" in p.stderr
                       and p.stderr.rstrip().endswith('--specs "<writable path>"'), p.stderr)
    _with_repo(partial)

    def no_git(tmp):
        """On a specs folder that is no git repository, an ARD's own record is still compared, though no items can be listed."""
        prd, doc = os.path.join(tmp, "prd.md"), os.path.join(tmp, "ard.md")
        _put(prd, PRD), _put(doc, ARD)
        stamp(tmp, "HEAD", doc, capture(tmp, "HEAD", [], ["prd.md"]))
        _check("as it was", resume(tmp, "HEAD", None, capture(tmp, "HEAD", [], ["prd.md"]), refined=doc)[0]["changed"] == [])
        _put(prd, PRD.replace("one minute", "two minutes"))
        got = resume(tmp, "HEAD", None, capture(tmp, "HEAD", [], ["prd.md"]), refined=doc)[0]["changed"]
        _check("and changed", [(c["path"], c["unavailable"]) for c in got] == [("prd.md", True)], json.dumps(got))
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        no_git(tmp)

    def empty(r):
        r.chain()
        ard = f"{r.dir}/ard.md"
        r.write(ard, ARD)
        doc = os.path.join(r.root, ard)
        stamp(r.root, "main", doc, [])
        got, _, _ = call(r, doc, r.prd)
        _check("an empty record is a record", got["recorded"] is True and got["new"] == [r.prd], json.dumps(got))
        a = os.path.join(r.root, "a.json")
        for extra in ((), ("--built", doc, "--session", doc)):
            p = _cli("resume", "--specs", r.root, "--ref", "main", *extra, "--capture", a, "--out", a)
            _check("one of --session and --built", p.returncode == 2, p.stderr)
    _with_repo(empty)


def test_session_command_line():
    """Both as a command calls them, on a specs folder that is no git repository too, where a changed input's items cannot be listed."""
    import tempfile

    def body(root, rel, edit):
        doc, a, b = (os.path.join(root, n) for n in ("_session.md", "a.json", "b.json"))
        _put(doc, SESSION)
        base = ("--specs", root, "--ref", "HEAD")
        p = _cli("capture", *base, "--from-disk", rel, "--out", a)
        _check("capture", p.returncode == 0, p.stderr)
        p = _cli("resume", *base, "--session", doc, "--capture", a, "--out", b)
        _check("nothing recorded", p.returncode == 0 and json.loads(p.stdout)["recorded"] is False and _load_json(b) == _load_json(a), p.stderr)
        p = _cli("keep", "--specs", root, "--session", doc, "--capture", a)
        _check("keep", p.returncode == 0 and kept(root, doc) == _load_json(a), p.stderr)
        edit()
        _cli("capture", *base, "--from-disk", rel, "--out", a)
        p = _cli("resume", *base, "--session", doc, "--capture", a, "--doc", os.path.join(root, "specification.md"), "--out", b)
        _put(doc, _see(doc).replace("```json", "```json\nx"))
        bad = _cli("resume", *base, "--session", doc, "--capture", a, "--out", b)
        _check("an unreadable record fails", bad.returncode == 1 and bad.stderr.startswith("lineage.py resume: "), bad.stderr)
        return json.loads(p.stdout)["changed"]

    def repo(r):
        r.chain()
        got = body(r.root, r.prd, lambda: _edit(r, r.prd, "within one minute", "within two minutes"))
        _check("changed", [(c["path"], c["changed"]) for c in got] == [(r.prd, ["[AC#4]"])], json.dumps(got))
    _with_repo(repo)

    def files(r):
        """A run that keeps one input in a capture file of its own, as /design keeps a threat model, gets each file back on its own."""
        r.chain()
        doc, a, b, x, y = (os.path.join(r.root, n) for n in ("_design-session.md", "a.json", "b.json", "x.json", "y.json"))
        _put(doc, SESSION)
        old = r.read(r.prd)
        _edit(r, r.prd, "within one minute", "within two minutes")
        base = ("--specs", r.root, "--ref", "main")
        for path, out in ((r.spec, a), (r.prd, b)):
            _cli("capture", *base, "--from-disk", path, "--out", out)
        _check("both kept", _cli("keep", "--specs", r.root, "--session", doc, "--capture", a, "--capture", b).returncode == 0 and [e["path"] for e in kept(r.root, doc)] == [r.spec, r.prd])
        r.write(r.prd, old)  # a checkout behind the kept copy
        _cli("capture", *base, "--from-disk", r.prd, "--out", b)
        p = _cli("resume", *base, "--session", doc, "--capture", a, "--out", x, "--capture", b, "--out", y)
        _check("one file back for each given", p.returncode == 0 and json.loads(p.stdout)["behind"] == [r.prd] and _load_json(x) == _load_json(a)
               and [(e["path"], e["blob"], e.get("taken")) for e in _load_json(y)] == [(r.prd, r.run("rev-parse", f"main:{r.prd}"), True)], p.stderr + p.stdout)
        p = _cli("resume", *base, "--session", doc, "--capture", a, "--capture", b, "--out", x)
        _check("one --out for two captures", p.returncode == 1 and "one --out for each --capture" in p.stderr, p.stderr)
    _with_repo(files)
    with tempfile.TemporaryDirectory() as tmp:
        _put(os.path.join(tmp, "prd.md"), PRD)
        got = body(tmp, "prd.md", lambda: _put(os.path.join(tmp, "prd.md"), PRD.replace("one minute", "two minutes")))
        _check("no repository", [(c["path"], c["unavailable"]) for c in got] == [("prd.md", True)], json.dumps(got))


def test_flow_empty_spaced_and_commented():
    for form in ("upstreams: [ ]", "upstreams: []  # no idea in the specs repository"):
        _check(f"empty form read: {form}", read_record(f"---\nkind: prd\n{form}\n---\n# P\n")[1] is True)
    def body(r):
        r.write(r.prd, "---\nkind: prd\nupstreams: [ ]\nkey: PRD-1\n---\n# P\n")
        stamp(r.root, "main", os.path.join(r.root, r.prd), [])
        text = r.read(r.prd)
        _check("spaced empty list replaced once", text.count("upstreams:") == 1, text)
    _with_repo(body)


def test_comment_inside_block_tolerated():
    blob = "a" * 40
    text = (f"---\nkind: specification\nupstreams:\n  # read by /specify\n  - path: p/prd.md\n"
            f"    blob: {blob}  # the PRD\n    version: null\n---\n# S\n")
    found, has = read_record(text)
    _check("comment skipped", has and found["upstreams"] == [{"path": "p/prd.md", "blob": blob, "version": None}], str(found))


def test_closing_fence_without_newline():
    def body(r):
        r.write(r.prd, PRD)
        r.commit()
        r.write(r.spec, "---\nkind: specification\nkey: PRD-1\n---")
        stamp(r.root, "main", os.path.join(r.root, r.spec), capture(r.root, "main", [r.prd], []))
        text = r.read(r.spec)
        _check("one frontmatter", text.count("kind: specification") == 1 and text.count("---") == 2, text)
    _with_repo(body)


def test_blocks_keep_position():
    def body(r):
        r.write(r.prd, PRD)
        r.commit()
        r.write(r.spec, "---\nkind: specification\nupstreams: []\nkey: PRD-1\n---\n# S\n")
        stamp(r.root, "main", os.path.join(r.root, r.spec), capture(r.root, "main", [r.prd], []))
        text = r.read(r.spec)
        _check("upstreams stays before key", text.index("upstreams:") < text.index("key: PRD-1"), text)
    _with_repo(body)


def test_crlf_record_read_and_kept():
    def body(r):
        r.write(r.prd, PRD)
        r.commit()
        crlf = SPEC.replace("\n", "\r\n")
        with open(os.path.join(r.root, r.spec), "w", encoding="utf-8", newline="") as fh:
            fh.write(crlf)
        doc = os.path.join(r.root, r.spec)
        stamp(r.root, "main", doc, capture(r.root, "main", [r.prd], []))
        with open(doc, encoding="utf-8", newline="") as fh:
            text = fh.read()
        _check("no bare LF written", "\n" not in text.replace("\r\n", ""), repr(text[:200]))
        _check("body bytes kept", text.endswith(crlf.split("\r\n---\r\n", 1)[1]), repr(text[-200:]))
        r.commit()
        res = check(r.root, "main", [r.spec])
        _check("CRLF record is a record", res["missing"] == [] and res["stale"] == [], json.dumps(res))
    _with_repo(body)


def test_accept_impl_crlf():
    def body(r):
        rel = f"{r.dir}/implementation.md"
        crlf = IMPL.replace("\n", "\r\n")
        with open(os.path.join(r.root, rel), "w", encoding="utf-8", newline="") as fh:
            fh.write(crlf)
        doc = os.path.join(r.root, rel)
        accept(r.root, doc, {"stale": [{"upstream": r.prd, "current": {"blob": "c" * 40}}], "missing": []})
        with open(doc, encoding="utf-8", newline="") as fh:
            text = fh.read()
        _check("CRLF kept in the appended field", text.startswith(crlf) and "\n" not in text.replace("\r\n", ""), repr(text[-160:]))
        _check("CRLF field read back", _accepted_of_text(doc, _see(doc)) == [{"path": r.prd, "blob": "c" * 40}], str(_accepted_of_text(doc, _see(doc))))
    _with_repo(body)


REGISTER = """# Decision register: PRD-1

id: [VD#1]
statement: Buyers pay by card.
options_considered: [card, invoice]
chosen: card
argumentation: |
  The BRD asks for card payment.
evidence: [[CG#1]]
altitude: product
status: decided
consumed_by: none
round: 1

id: [VD#2]
statement: Cards go through the gateway.
options_considered: [gateway, direct]
chosen: gateway
argumentation: |
  altitude: product would be wrong here; this is the ARD's.
evidence: []
altitude: architecture
status: decided
consumed_by: none
round: 1

id: [VD#3]
statement: Receipts are emailed.
options_considered: ["yes", "no"]
chosen: "yes"
argumentation: |
  Written before altitude existed.
evidence: []
status: decided
consumed_by: none
round: 1
"""

GROUNDING = """# Code grounding: PRD-1

- id: [CG#1]
  claim: [BR#1] — the gateway accepts cards
  verdict: CONFIRMED
  evidence:
    - pay/gateway.py:10
  commit: 4f1c9ab0d2e7c35a91b8f6e04c2d7a5b9e13f860
  altitude: implementation
  horizon: current
  consumed_by: none
  outcome: agree
"""

INVENTORY = """---
kind: brd
key: PRD-2
quoted:
  - "[BR#1]"
---

# Inventory: PRD-2

| id | text | source_anchor | defects |
|---|---|---|---|
| [BR#1] | The monthly report lists every invoice. | 2. Monthly report | [DEF#1] |
| [BR#2] | Every monthly report must include the invoice number. | 2. Monthly report | |
"""


def test_altitude_filter_per_downstream():
    vd1 = REGISTER.replace("Buyers pay by card.", "Buyers pay by card or wallet.")
    vd2 = REGISTER.replace("Cards go through the gateway.", "Cards go direct.")
    vd3 = REGISTER.replace("Receipts are emailed.", "Receipts are printed.")
    _check("product ignores architecture", compare("decisions", REGISTER, vd2, "product")["changed"] == [], str(compare("decisions", REGISTER, vd2, "product")))
    _check("architecture sees architecture", compare("decisions", REGISTER, vd2, "architecture")["changed"] == ["[VD#2]"])
    _check("architecture ignores product", compare("decisions", REGISTER, vd1, "architecture")["changed"] == [])
    _check("no altitude counts", compare("decisions", REGISTER, vd3, "product")["changed"] == ["[VD#3]"])
    _check("unfiltered sees all", compare("decisions", REGISTER, vd2)["changed"] == ["[VD#2]"])
    moved = REGISTER.replace("altitude: architecture", "altitude: product")
    _check("moved into product counts", compare("decisions", REGISTER, moved, "product")["changed"] == ["[VD#2]"])
    _check("moved out of architecture counts", compare("decisions", REGISTER, moved, "architecture")["changed"] == ["[VD#2]"])

    def body(r):
        reg = f"{r.dir}/decisions.md"
        r.write(reg, REGISTER)
        stamp(r.root, "main", os.path.join(r.root, reg), [])
        r.commit()
        r.write(r.prd, PRD)
        stamp(r.root, "main", os.path.join(r.root, r.prd), capture(r.root, "main", [reg], []))
        r.commit()
        r.write(reg, r.read(reg).replace("Cards go through the gateway.", "Cards go direct."))
        r.commit()
        res = check(r.root, "main", [r.prd])
        _check("prd not stale on architecture", res["stale"] == [] and res["missing"] == [], json.dumps(res))
        r.write(reg, r.read(reg).replace("Buyers pay by card.", "Buyers pay by card or wallet."))
        r.commit()
        res = check(r.root, "main", [r.prd])
        _check("prd stale on product", [(s["downstream"], s["changed"]) for s in res["stale"]] == [(r.prd, ["[VD#1]"])], json.dumps(res))
        _check("prd reviser", res["highest"]["reviser"].startswith("/product-workflows:update-prd"), json.dumps(res))
    _with_repo(body)


def test_a_finding_that_stands_asks_nothing():
    """A [VD#n] that answers the customer `the finding stands` asks nothing of a document that consumes one altitude: new,
    reworded, or in the place of another such one (decision-register-format §1). Every other answer goes on asking."""
    stands = ('id: [VD#4]\nstatement: Finding [CG#1] stands as written\noptions_considered: ["the finding stands", "the customer is right"]\n'
              "chosen: the finding stands\nargumentation: |\n  The nightly job is the only writer.\nevidence: []\naltitude: architecture\n"
              "status: decided\nconsumed_by: none\nround: 2\n")
    right = stands.replace("chosen: the finding stands", "chosen: the customer is right").replace("stands as written", "does not hold; it runs hourly")
    reopened = stands.replace("status: decided", "status: reopened")
    gone, second = (lambda text: text.replace("status: decided", "status: superseded")), (lambda text: text.replace("[VD#4]", "[VD#5]"))
    pair = '["the finding stands", "the customer is right"]'

    def moved(old, new, altitude="architecture"):
        got = compare("decisions", REGISTER + "\n" + old, REGISTER + "\n" + new, altitude)
        return got["added"] + got["changed"] + got["withdrawn"]
    for name, old, new in (
            ("new", "", stands),
            ("new, its values unquoted", "", stands.replace(pair, "[the finding stands, the customer is right]")),
            ("new, its choice quoted, its keys behind a list's mark", "", "- " + stands.replace("chosen: the finding stands", 'chosen: "the finding stands"').replace("\n", "\n  ").rstrip(" ")),
            ("new, no altitude on it", "", stands.replace("altitude: architecture\n", "")),
            ("a new reason", stands, stands.replace("the only writer", "the only writer there is")),
            ("replaced by another that stands", stands, gone(stands) + "\n" + second(stands))):
        _check("asks nothing: " + name, moved(old, new) == [], str(moved(old, new)))
    for name, old, new, want in (
            ("the customer is right, new", "", right, ["[VD#4]"]),
            ("stands, then right", stands, right, ["[VD#4]"]),
            ("right, then stands", right, stands, ["[VD#4]"]),
            ("right superseded by one that stands", right, gone(right) + "\n" + second(stands), ["[VD#4]"]),
            ("reopened", stands, reopened, ["[VD#4]"]),
            ("decided again after it was reopened", reopened, stands, ["[VD#4]"]),
            ("withdrawn", stands, stands.replace("status: decided", "status: withdrawn"), ["[VD#4]"]),
            ("still not built", "", stands.replace(pair, '["build it", "still not built"]').replace("chosen: the finding stands", "chosen: still not built"), ["[VD#4]"]),
            ("the choice with more words", "", stands.replace("chosen: the finding stands", "chosen: the finding stands for now"), ["[VD#4]"]),
            ("the words with another pair", "", stands.replace(pair, '["the finding stands", "measure it again"]'), ["[VD#4]"]),
            ("the words in a reason alone", "", stands.replace(pair, '["a", "b"]').replace("chosen: the finding stands", "chosen: a")
             .replace("  The nightly job is the only writer.", "  options_considered: " + pair + "\n  chosen: the finding stands"), ["[VD#4]"]),
            ("taken away", stands, "", ["[VD#4]"])):
        _check("asks: " + name, moved(old, new) == want, str(moved(old, new)))
    _check("asks where no altitude is asked for", moved("", stands, None) == ["[VD#4]"], str(moved("", stands, None)))


def test_register_link_unfiltered():
    def body(r):
        gr = f"{r.dir}/grounding/code-grounding.md"
        reg = f"{r.dir}/decisions.md"
        os.makedirs(os.path.join(r.root, r.dir, "grounding"))
        r.write(gr, GROUNDING)
        stamp(r.root, "main", os.path.join(r.root, gr), [])
        r.commit()
        r.write(reg, REGISTER)
        stamp(r.root, "main", os.path.join(r.root, reg), capture(r.root, "main", [gr], []))
        r.commit()
        r.write(r.prd, PRD)
        stamp(r.root, "main", os.path.join(r.root, r.prd), capture(r.root, "main", [reg], []))
        r.commit()
        r.write(gr, r.read(gr).replace("the gateway accepts cards", "the gateway accepts cards and wallets"))
        r.commit()
        res = check(r.root, "main", [r.prd])
        _check("register stale on an implementation finding",
               [(s["downstream"], s["upstream"], s["changed"]) for s in res["stale"]] == [(reg, gr, ["[CG#1]"])], json.dumps(res))
        _check("register reviser", res["highest"] == {"downstream": reg, "reviser": "/product-workflows:brd-interview <KEY>"}, json.dumps(res))
    _with_repo(body)


def test_inventory_rows():
    _check("inventory kind", kind_of("specifications/PRD-2-x/brd/brd-inventory.md") == "inventory")
    _check("inventory uncovered", kinds()["inventory"]["covered"] is False)
    new = INVENTORY.replace("must include the invoice number.", "must include the invoice number and date.")
    r = compare("inventory", INVENTORY, new)
    _check("inventory row changed", r == {"added": [], "changed": ["[BR#2]"], "withdrawn": []}, str(r))
    fm = INVENTORY.replace('  - "[BR#1]"\n', '  - "[BR#1]"\n  - "[BR#2]"\n')
    _check("inventory frontmatter not a move", compare("inventory", INVENTORY, fm) == {"added": [], "changed": [], "withdrawn": []})
    noted = INVENTORY + "\n## Inventory notes\n\n- [BR#2] — restates [BR#1]\n"
    _check("inventory notes not a move", all(compare("inventory", a, b) == {"added": [], "changed": [], "withdrawn": []}
                                             for a, b in ((INVENTORY, noted), (noted, noted + "- [BR#1] — restates [BR#2]\n"),
                                                          (noted, INVENTORY))))


def test_prd_behind_its_inventory():
    """A slice given another requirement leaves its PRD behind; a new source name does not (document-lineage §4)."""
    def body(r):
        inv = f"{r.dir}/brd/brd-inventory.md"
        os.makedirs(os.path.join(r.root, r.dir, "brd"))
        r.write(inv, INVENTORY)
        r.commit()
        r.write(r.prd, PRD)
        stamp(r.root, "main", os.path.join(r.root, r.prd), capture(r.root, "main", [inv], []))
        r.commit()
        r.write(inv, INVENTORY.replace("key: PRD-2\n", 'key: PRD-2\nsource: "brd/source/v2.md"\n'))
        r.commit()
        _check("source renamed is no move", check(r.root, "main", [r.prd])["stale"] == [])
        r.write(inv, INVENTORY + "| [BR#3] | The report can be exported. | 3. Export | |\n")
        r.commit()
        res = check(r.root, "main", [r.prd])
        _check("a requirement given later", [(s["upstream"], s["added"]) for s in res["stale"]] == [(inv, ["[BR#3]"])], json.dumps(res))
        _check("its reviser", res["highest"]["reviser"].startswith("/product-workflows:update-prd"), json.dumps(res))
    _with_repo(body)


def test_a_prd_is_told_which_rows_and_decisions_moved():
    """What /update-prd rests on (document-lineage §10 step 1): of a slice's inventory and register, the rows and the product
    decisions that moved, where git's diff prints their neighbours too, and a stamp of its own run's."""
    def body(r):
        inv, reg, doc = f"{r.dir}/brd/brd-inventory.md", f"{r.dir}/decisions.md", os.path.join(r.root, r.prd)
        os.makedirs(os.path.join(r.root, r.dir, "brd"))
        for rel, text in ((inv, INVENTORY), (reg, REGISTER), (r.prd, PRD)):
            r.write(rel, text)
        r.commit()
        stamp(r.root, "main", doc, capture(r.root, "main", [reg, inv], []))
        r.commit()

        def moved_items():
            r.commit()
            got = resume(r.root, "main", None, capture(r.root, "main", [reg, inv], []), refined=doc)[0]
            _check("compared", got["recorded"] and not got["new"] + got["gone"] + got["behind"] + got["unchecked"], json.dumps(got))
            return {c["path"]: c["added"] + c["changed"] + c["withdrawn"] for c in got["changed"]}
        r.write(inv, INVENTORY + "| [BR#3] | The report can be exported. | 3. Export | |\n")
        shown = r.run("diff", "HEAD", "--", inv)
        _check("git prints the neighbour", "[BR#2]" in shown, shown)
        _check("a neighbour given later", moved_items() == {inv: ["[BR#3]"]})
        r.write(inv, r.read(inv) + "\n## Inventory notes\n\n- [BR#2] — restates [BR#1]\n")
        _check("a note renewed", moved_items() == {inv: ["[BR#3]"]})
        r.write(reg, REGISTER.replace("consumed_by: none", "consumed_by: [PRD]"))
        _check("a stamp was made", r.read(reg) != REGISTER)
        _check("a stamp moves nothing", moved_items() == {inv: ["[BR#3]"]})
        r.write(reg, REGISTER.replace("Cards go through the gateway.", "Cards go direct."))
        _check("an architecture decision is no PRD's", moved_items() == {inv: ["[BR#3]"]})
        r.write(reg, REGISTER.replace("Buyers pay by card.", "Buyers pay by card or wallet."))
        _check("a product decision", moved_items() == {inv: ["[BR#3]"], reg: ["[VD#1]"]})
    _with_repo(body)


def test_stamp_register_without_frontmatter():
    def body(r):
        gr = f"{r.dir}/code-grounding.md"
        reg = f"{r.dir}/decisions.md"
        r.write(gr, GROUNDING)
        r.commit()
        r.write(reg, REGISTER)
        stamp(r.root, "main", os.path.join(r.root, reg), capture(r.root, "main", [gr], []))
        text = r.read(reg)
        _check("register frontmatter created", text.startswith("---\nupstreams:\n"), text[:80])
        fm, body_text, _eol = _split_frontmatter(text)
        _check("register body byte-identical", body_text == REGISTER, repr(body_text[:80]))
        _check("register record read", read_record(text)[1] is True and read_record(text)[0]["upstreams"][0]["path"] == gr)
        _check("register items unchanged", items("decisions", text) == items("decisions", REGISTER))
        _check("grounding kind covered", kinds()["grounding"]["covered"] is True and kinds()["decisions"]["covered"] is True)
        _check("grounding reviser", kinds()["grounding"]["reviser"] == "/product-workflows:prd-ground <KEY>")
    _with_repo(body)


SHA = "4f1c9ab0d2e7c35a91b8f6e04c2d7a5b9e13f860"


def _finding(n, claim, altitude="implementation", verdict="CONFIRMED", extra=""):
    return (f"- id: [CG#{n}]\n  claim: {claim}\n  verdict: {verdict}\n  evidence:\n    - pay/gateway.py:10\n"
            f"  commit: {SHA}\n  altitude: {altitude}\n  horizon: current\n  consumed_by: none\n{extra}  outcome: agree\n")


PIN = "baseline integrity: shop-api is pinned at a verified, unmodified commit"
RUN1 = ("# Code grounding: PRD-1\n\n" + _finding(1, PIN) + "\n" + _finding(2, "[BR#1] — the gateway accepts cards")
        + "\n## Derivation matrix\n\n| element | class | source |\n|---|---|---|\n| invoice number | EXISTS | invoices.number |\n"
        + "\n## Documentation divergences\n\n- docs/pay.md says cards only; [CG#2] shows wallets too.\n")


def _rerun(text=RUN1):
    """What a second /prd-ground run with nothing changed left before product-workflows 3.74.0: the old pin SUPERSEDED with its
    note, the claim finding's outcome re-written, a fresh pin appended after the divergences section,
    a second divergences section appended, the matrix replaced in place with the same rows. A run
    since then replaces the divergences section rather than appending another, but a file an older
    run wrote can still hold two, which is the layout this fixture keeps."""
    t = text.replace("verdict: CONFIRMED\n  evidence:\n    - pay/gateway.py:10\n  commit: " + SHA + "\n  altitude: implementation\n  horizon: current\n  consumed_by: none\n  outcome: agree\n\n- id: [CG#2]",
                     "verdict: SUPERSEDED\n  prior_verdict: CONFIRMED\n  evidence:\n    - pay/gateway.py:10\n  commit: " + SHA + "\n  altitude: implementation\n  horizon: current\n  consumed_by: none\n  outcome: agree\n  notes: superseded by [CG#3]\n\n- id: [CG#2]", 1)
    t = t.replace("[BR#1] — the gateway accepts cards\n  verdict: CONFIRMED\n  evidence:\n    - pay/gateway.py:10\n  commit: " + SHA + "\n  altitude: implementation\n  horizon: current\n  consumed_by: none\n  outcome: agree",
                  "[BR#1] — the gateway accepts cards\n  verdict: CONFIRMED\n  evidence:\n    - pay/gateway.py:10\n  commit: " + SHA + "\n  altitude: implementation\n  horizon: current\n  consumed_by: none\n  outcome: extend")
    assert t != text
    return t + "\n" + _finding(3, PIN) + "\n## Documentation divergences\n\n- docs/pay.md says cards only; [CG#2] shows wallets too.\n"


PINS = frozenset({"[CG#1]", "[CG#3]"})


def _empty(d):
    return not any(d.values())


def test_realistic_rerun_layout():
    re2 = _rerun()
    for alt in ("implementation", "architecture", None):
        _check(f"rerun not moved at {alt}", _empty(compare("grounding", RUN1, re2, alt, PINS)), str(compare("grounding", RUN1, re2, alt, PINS)))
    _check("rerun moved without the pin set", compare("grounding", RUN1, re2) == {"added": ["[CG#3]"], "changed": ["[CG#1]"], "withdrawn": []},
           str(compare("grounding", RUN1, re2)))


def test_claim_change_beside_rerun_reported():
    re2 = _rerun().replace("the gateway accepts cards", "the gateway accepts cards and wallets")
    _check("claim change reported", compare("grounding", RUN1, re2, "implementation", PINS) == {"added": [], "changed": ["[CG#2]"], "withdrawn": []},
           str(compare("grounding", RUN1, re2, "implementation", PINS)))


def test_derivation_matrix_altitude():
    m = RUN1.replace("| invoice number | EXISTS | invoices.number |", "| invoice number | DERIVED | invoices.id |")
    _check("matrix at implementation", compare("grounding", RUN1, m, "implementation")["changed"] == ["§Derivation matrix"], str(compare("grounding", RUN1, m, "implementation")))
    _check("matrix unfiltered", compare("grounding", RUN1, m)["changed"] == ["§Derivation matrix"])
    _check("matrix not architecture", _empty(compare("grounding", RUN1, m, "architecture")))


def test_dropped_sections_not_moved():
    d = RUN1.replace("[CG#2] shows wallets too.", "[CG#2] shows wallets and vouchers.") + "\n## Frame sets covered\n\n- design/checkout — covered\n"
    _check("dropped sections not moved", _empty(compare("grounding", RUN1, d)), str(compare("grounding", RUN1, d)))


def test_finding_after_dropped_section_counts():
    a = RUN1 + "\n" + _finding(4, "[BR#2] — refunds go back to the card")
    _check("finding after dropped section", compare("grounding", RUN1, a) == {"added": ["[CG#4]"], "changed": [], "withdrawn": []}, str(compare("grounding", RUN1, a)))


def test_multiline_notes_ignored():
    base = RUN1.replace("  consumed_by: none\n  outcome: agree\n\n## Derivation", "  consumed_by: none\n  notes: |\n    claim: looks like a key\n    second line\n  outcome: agree\n\n## Derivation")
    n2 = base.replace("    claim: looks like a key\n    second line\n", "    claim: another key\n    third line\n    - a list item\n")
    _check("multi-line notes ignored", _empty(compare("grounding", base, n2)), str(compare("grounding", base, n2)))
    o2 = base.replace("  notes: |\n    claim: looks like a key\n    second line\n  outcome: agree\n\n## Derivation", "  notes: |\n    claim: looks like a key\n    second line\n  outcome: agree\n  horizon: will-change\n\n## Derivation")
    _check("a key after notes is read", compare("grounding", base, o2)["changed"] == ["[CG#2]"], str(compare("grounding", base, o2)))


def test_date_heading_not_moved():
    _check("empty date heading", _empty(compare("grounding", RUN1, RUN1 + "\n## 2026-11-04\n")))


def test_legacy_matrix_moves_once():
    legacy = RUN1.replace("\n## Derivation matrix\n\n", "\n").replace("\n## Documentation divergences\n\n- docs/pay.md says cards only; [CG#2] shows wallets too.\n", "")
    now = legacy.replace("\n| element | class | source |", "\n## Derivation matrix\n\n| element | class | source |")
    _check("legacy matrix moves once", compare("grounding", legacy, now, "implementation") == {"added": ["§Derivation matrix"], "changed": ["[CG#2]"], "withdrawn": []},
           str(compare("grounding", legacy, now, "implementation")))
    _check("then settles", _empty(compare("grounding", now, now + "\n", "implementation")))
    _check("legacy matrix not architecture", _empty(compare("grounding", legacy, now, "architecture")), str(compare("grounding", legacy, now, "architecture")))


def test_baseline_set_is_the_record():
    c = RUN1.replace("the gateway accepts cards", "the gateway accepts wallets")
    _check("a listed id is skipped", _empty(compare("grounding", RUN1, c, None, frozenset({"[CG#2]"}))))


def _grounded_repo(r, baselines):
    gdir = f"{r.dir}/grounding"
    os.makedirs(os.path.join(r.root, gdir))
    gr, reg = f"{gdir}/code-grounding.md", f"{r.dir}/decisions.md"
    r.write(gr, RUN1)
    stamp(r.root, "main", os.path.join(r.root, gr), [])
    if baselines:
        r.write(f"{gdir}/baselines.md", f"- date: 2026-11-01\n  repo: shop-api\n  commit: {SHA}\n  integrity: clean\n  finding: [CG#1]\n")
    r.commit()
    r.write(reg, REGISTER)
    stamp(r.root, "main", os.path.join(r.root, reg), capture(r.root, "main", [gr], []))
    r.write(r.spec, SPEC)
    stamp(r.root, "main", os.path.join(r.root, r.spec), capture(r.root, "main", [gr], []))
    r.commit()
    r.write(gr, _rerun(r.read(gr)))
    if baselines:
        r.write(f"{gdir}/baselines.md", r.read(f"{gdir}/baselines.md") + f"- date: 2026-11-02\n  repo: shop-api\n  commit: {SHA}\n  integrity: clean\n  finding: [CG#3]\n")
    r.commit()
    return gr, reg


def test_unchanged_rerun_not_moved():
    def body(r):
        gr, reg = _grounded_repo(r, baselines=True)
        res = check(r.root, "main", [r.spec, reg])
        _check("rerun: nothing stale", res["stale"] == [], json.dumps(res))
    _with_repo(body)


def test_baselines_absent_counts():
    def body(r):
        gr, reg = _grounded_repo(r, baselines=False)
        res = check(r.root, "main", [r.spec, reg])
        _check("no baselines.md: today's behaviour",
               sorted((s["downstream"], tuple(s["added"]), tuple(s["changed"])) for s in res["stale"])
               == sorted([(r.spec, ("[CG#3]",), ("[CG#1]",)), (reg, ("[CG#3]",), ("[CG#1]",))]), json.dumps(res))
    _with_repo(body)


def test_accepted_from_ref_only():
    def body(r):
        r.chain()
        r.write(r.prd, PRD.replace("within one minute", "within two minutes"))
        r.commit()
        design = os.path.join(r.root, r.design)
        accept(r.root, design, check(r.root, "main", [r.design]))
        r.commit()
        os.remove(design)
        res = check(r.root, "main", [r.spec], accepted_from=[design])
        _check("acceptance read at the ref", res["stale"] == [] and len(res["accepted"]) == 1, json.dumps(res))
    _with_repo(body)


def test_unresolvable_ref_fails():
    import contextlib
    import io

    def body(r):
        r.chain()
        try:
            check(r.root, "nope", [r.spec])
            _check("unresolvable ref raises", False)
        except LineageError as exc:
            _check("names the ref", "nope" in str(exc), str(exc))
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = main(["lineage.py", "check", "--specs", r.root, "--ref", "nope", "--out", os.path.join(r.root, "c.json"), r.spec])
        _check("main exits non-zero", rc not in (0, None) and "nope" in err.getvalue(), f"{rc} {err.getvalue()}")
    _with_repo(body)


def test_run_section_not_moved():
    dg = "# Design grounding: PRD-1\n\n## 2026-10-12 — grounding run\n\nDesign grounding skipped: no `design/` folder.\n"
    re2 = dg + "\n## 2026-11-04 — grounding run\n\nDesign grounding skipped: no `design/` folder in this slice.\n"
    for alt in ("implementation", "architecture", None):
        _check(f"run section not moved at {alt}", _empty(compare("grounding", dg, re2, alt)), str(compare("grounding", dg, re2, alt)))
    f1 = dg + "\n- id: [DG#1]\n  claim: [BR#1] — the checkout frame shows a total\n  verdict: CONFIRMED\n  altitude: implementation\n"
    f2 = f1.replace("shows a total", "shows a total and a tax line")
    _check("finding in a run section counts", compare("grounding", f1, f2)["changed"] == ["[DG#1]"], str(compare("grounding", f1, f2)))


TM = """---
kind: threat-model
key: PRD-1-02
status: reviewed
---
# Checkout — threat model

## Scope

- **Components:** shop:web
- **Contract rows:** none

## Not considered

_None._

## Threats

### [TH#1]: Payment page framed by another site

- **Category:** T
- **Where:** shop:web
- **Threat:** attacker: a third-party site; action: frames the payment page to trick a customer into confirming; asset: the customer's confirmation of the payment
- **CWE:** —
- **Disposition:** Mitigated by ard.md [AD#2]

### [TH#2]: Payment callback replayed

- **Category:** S
- **Where:** shop:web
- **Threat:** attacker: anyone holding an earlier callback; action: sends it again to mark an unpaid order paid; asset: the order's paid state
- **CWE:** —
- **Disposition:** Deferred to design: how the callback handler rejects a callback it has already processed

### [TH#3]: Another customer's receipt read by its id

- **Category:** I
- **Where:** shop:web
- **Threat:** attacker: a signed-in customer; action: requests a receipt id that is not theirs; asset: other customers' receipts
- **CWE:** [CWE-639](https://cwe.mitre.org/data/definitions/639.html)
- **Disposition:** Accepted — the checkout lead; receipt ids are random UUIDs; review by 2027-02-12

## Inherited threats

- [[PRD-1]] [TH#9] Order total forged in the browser — Mitigated by [[PRD-1]] ard.md [AD#2]
"""


def test_threat_model_kind():
    _check("kind threat-model", kind_of("specifications/PRD-1-x/threat-model.md") == "threat-model")
    _check("kind ard-threat-model is an ARD", kind_of("specifications/PRD-1-x/ard-threat-model.md") == "ard")
    keys = {k for k in items("threat-model", TM) if k.startswith("[")}
    _check("threat-model items", keys == {"[TH#1]", "[TH#2]", "[TH#3]"}, str(sorted(keys)))


def test_threat_model_redisposition_is_a_change():
    new = TM.replace("- **Disposition:** Deferred to design: how the callback handler rejects a callback it has already processed",
                     "- **Disposition:** Accepted — the payments lead; the gateway signs each callback; review by 2027-03-01")
    _check("redisposition fixture", new != TM)
    r = compare("threat-model", TM, new)
    _check("test_threat_model_redisposition_is_a_change", r == {"added": [], "changed": ["[TH#2]"], "withdrawn": []}, str(r))


ANSWERED = ("\n## Answered when sent back\n\n"
            "- [TH#2] — answered 2026-11-27 — [[PRD-1-02]] design.md [DT#3] blob 9f2c1e7a4b0d3c5e8f61a2b7c4d9e0f1a3b5c7d9\n")


def test_threat_model_answered_section_not_a_change():
    """format §11: a bullet of ## Answered when sent back is the run's record of an answer, never a
    revision -- the section is the row's notes, so adding it, or changing a bullet, compares unchanged."""
    added = TM + ANSWERED
    _check("answered: section added", _empty(compare("threat-model", TM, added)), str(compare("threat-model", TM, added)))
    redated = added.replace("answered 2026-11-27", "answered 2026-11-28") + \
        "- [TH#3] — answered 2026-11-28 — [[PRD-1]] _conformance.md [DD#4] accept proposed\n"
    _check("answered: bullet changed", _empty(compare("threat-model", added, redated)), str(compare("threat-model", added, redated)))
    threat = added.replace("asset: other customers' receipts", "asset: other customers' invoices")
    _check("answered: a threat beside it still counts", threat != added and
           compare("threat-model", added, threat)["changed"] == ["[TH#3]"], str(compare("threat-model", added, threat)))

    def body(r):
        tm = f"{r.dir}/threat-model.md"
        r.write(tm, TM)
        r.commit()
        r.write(r.design, "---\nkind: design\nkey: PRD-1\n---\n# Design\n\n- **Version**: 1\n\n## Approach\n\nCards via the gateway.\n")
        stamp(r.root, "main", os.path.join(r.root, r.design), capture(r.root, "main", [tm], []))
        r.commit()
        r.write(tm, TM + ANSWERED)
        r.commit()
        res = check(r.root, "main", [r.design])
        _check("answered: the design that recorded the model reads current", res["stale"] == [], json.dumps(res["stale"]))
        r.write(tm, (TM + ANSWERED).replace("- **Disposition:** Mitigated by ard.md [AD#2]",
                                             "- **Disposition:** Deferred to design: how the page refuses to be framed"))
        r.commit()
        res = check(r.root, "main", [r.design])
        _check("answered: a re-disposition still reads it stale",
               [(s["upstream"], s["changed"]) for s in res["stale"]] == [(tm, ["[TH#1]"])], json.dumps(res["stale"]))
    _with_repo(body)


def test_threat_model_accepted_rest_is_a_change():
    """format §4: a Disposition gaining the accepted rest is a rewritten Disposition -- a changed item."""
    new = TM.replace("- **Disposition:** Mitigated by ard.md [AD#2]",
                     "- **Disposition:** Mitigated by ard.md [AD#2]; the rest accepted — the checkout lead; "
                     "a framed page still shows the gateway's own confirmation; review by 2027-03-01")
    _check("accepted rest fixture", new != TM)
    r = compare("threat-model", TM, new)
    _check("test_threat_model_accepted_rest_is_a_change", r == {"added": [], "changed": ["[TH#1]"], "withdrawn": []}, str(r))


def test_threat_model_records_ard():
    def body(r):
        ard, tm = f"{r.dir}/ard.md", f"{r.dir}/threat-model.md"
        r.write(ard, "---\nkind: ard\nkey: PRD-1\n---\n# ARD\n\n## Architecture decisions\n\n"
                     "### [AD#1]: x\n\n- **Rule:** the gateway signs each callback\n")
        r.commit()
        r.write(tm, TM)
        stamp(r.root, "main", os.path.join(r.root, tm), capture(r.root, "main", [], [ard]))
        r.commit()
        r.write(ard, r.read(ard).replace("signs each callback", "signs and timestamps each callback"))
        r.commit()
        res = check(r.root, "main", [tm])
        _check("threat model stale on its ARD", res["highest"] == {"downstream": tm, "reviser": "/product-workflows:create-ard <KEY>"}, json.dumps(res))
        _check("threat model link", [(s["upstream"], s["changed"]) for s in res["stale"]] == [(ard, ["[AD#1]"])], json.dumps(res["stale"]))
    _with_repo(body)


def test_stamp_two_captures():
    """stamp's --capture repeated: every capture file's entries, in the order given; one flag as before."""
    import subprocess

    def body(r):
        for name in ("a.md", "m.md", "z.md"):
            r.write(name, f"# {name}\n")
        for name in ("one.md", "two.md"):
            r.write(name, "---\nkind: threat-model\n---\n# Doc\n")
        r.commit()
        script = os.path.abspath(__file__)
        first, second = os.path.join(r.root, "first.json"), os.path.join(r.root, "second.json")
        for out, paths in ((first, ["z.md"]), (second, ["a.md", "m.md"])):
            p = subprocess.run([sys.executable, script, "capture", "--specs", r.root, "--ref", "main",
                                "--from-disk", *paths, "--out", out], capture_output=True, text=True)
            _check("two captures: capture exit", p.returncode == 0, p.stderr.strip())

        def stamped(doc, *captures):
            flags = [a for c in captures for a in ("--capture", c)]
            p = subprocess.run([sys.executable, script, "stamp", "--specs", r.root, "--ref", "main",
                                "--doc", os.path.join(r.root, doc), *flags], capture_output=True, text=True)
            _check("two captures: stamp exit", p.returncode == 0, p.stderr.strip())
            return [(e["path"], e["blob"]) for e in read_record(r.read(doc))[0]["upstreams"]]

        want = [(e["path"], e["blob"]) for e in _load_json(first) + _load_json(second)]
        got = stamped("two.md", first, second)
        _check("two captures: both files' entries, in order", got == want and [p for p, _ in got] == ["z.md", "a.md", "m.md"], str(got))
        one = stamped("one.md", first)
        _check("one capture as before", one == [(e["path"], e["blob"]) for e in _load_json(first)], str(one))
    _with_repo(body)


def _cli(*args):
    import subprocess
    return subprocess.run([sys.executable, os.path.abspath(__file__), *args], capture_output=True, text=True)


def _captured(r, out, *paths):
    p = _cli("capture", "--specs", r.root, "--ref", "main", "--from-disk", *paths, "--out", out)
    _check("capture exit", p.returncode == 0, p.stderr.strip())


def test_stamp_capture_two_blobs_refused():
    """One path in two capture files at two blobs is refused, and the document is left as it was."""
    def body(r):
        r.write("a.md", "# a\n")
        r.write("doc.md", "---\nkind: threat-model\n---\n# Doc\n")
        r.commit()
        early, late = os.path.join(r.root, "early.json"), os.path.join(r.root, "late.json")
        _captured(r, early, "a.md")
        r.write("a.md", "# a, edited\n")
        _captured(r, late, "a.md")
        before = r.read("doc.md")
        p = _cli("stamp", "--specs", r.root, "--ref", "main", "--doc", os.path.join(r.root, "doc.md"),
                 "--capture", early, "--capture", late)
        _check("two blobs: exit 1", p.returncode == 1, f"{p.returncode} {p.stderr.strip()}")
        _check("two blobs: the fixed error", p.stderr.startswith("lineage.py stamp: one path in two capture files at two blobs; capture each input once: a.md"), p.stderr.strip())
        _check("two blobs: document untouched", r.read("doc.md") == before)
    _with_repo(body)


def test_stamp_capture_repeat_recorded_once():
    """An entry in two capture files at one blob, or one file passed twice, is recorded once, in first-seen order."""
    def body(r):
        for name in ("a.md", "b.md", "c.md"):
            r.write(name, f"# {name}\n")
        r.write("doc.md", "---\nkind: threat-model\n---\n# Doc\n")
        r.commit()
        ab, bc = os.path.join(r.root, "ab.json"), os.path.join(r.root, "bc.json")
        _captured(r, ab, "a.md", "b.md")
        _captured(r, bc, "b.md", "c.md")
        doc = os.path.join(r.root, "doc.md")
        for flags, want in ((("--capture", ab, "--capture", bc), ["a.md", "b.md", "c.md"]),
                            (("--capture", ab, "--capture", ab), ["a.md", "b.md"])):
            p = _cli("stamp", "--specs", r.root, "--ref", "main", "--doc", doc, *flags)
            _check("repeat: stamp exit", p.returncode == 0, p.stderr.strip())
            got = [e["path"] for e in read_record(r.read("doc.md"))[0]["upstreams"]]
            _check("repeat: recorded once", got == want, str(got))
    _with_repo(body)


def test_check_lists_walked():
    """check's walked: the docs and every upstream a record it read names, wherever the ref holds it --
    never a document beside them that no record names."""
    def body(r):
        r.chain()
        tm = f"{r.dir}/threat-model.md"
        r.write(tm, TM)
        r.commit()
        res = check(r.root, "main", [r.spec])
        _check("walked: the chain", r.spec in res["walked"] and r.prd in res["walked"], json.dumps(res["walked"]))
        _check("walked: no unrecorded neighbour", tm not in res["walked"], json.dumps(res["walked"]))
    _with_repo(body)


def _captures(files):
    """The entries of every capture file, in the order given, one per path; one path at two blobs is refused."""
    out = {}
    for e in (e for f in files for e in _load_json(f)):
        if out.setdefault(e["path"], e)["blob"] != e["blob"]:
            raise LineageError(f"one path in two capture files at two blobs; capture each input once: {e['path']}")
    return list(out.values())


def main(argv):
    import argparse
    if argv[1:2] == ["--selftest"]:
        return selftest()
    p = argparse.ArgumentParser(prog="lineage.py", description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("capture")
    c.add_argument("--specs", required=True)
    c.add_argument("--ref", required=True)
    c.add_argument("--from-ref", action="extend", nargs="+", default=[])
    c.add_argument("--from-disk", action="extend", nargs="+", default=[])
    c.add_argument("--out", required=True)
    s = sub.add_parser("stamp")
    s.add_argument("--specs", required=True)
    s.add_argument("--ref", required=True)
    s.add_argument("--doc", required=True)
    s.add_argument("--capture", required=True, action="append")
    k = sub.add_parser("check")
    k.add_argument("--specs", required=True)
    k.add_argument("--ref", required=True)
    k.add_argument("--output")
    k.add_argument("--accepted-from", action="append", default=[])
    k.add_argument("--out")
    k.add_argument("docs", nargs="+")
    m = sub.add_parser("moved")
    m.add_argument("--specs", required=True)
    m.add_argument("--ref", required=True)
    m.add_argument("--capture", required=True, action="append")
    m.add_argument("--doc")
    m.add_argument("--out")
    n = sub.add_parser("recapture")
    n.add_argument("--specs", required=True)
    n.add_argument("--capture", required=True)
    n.add_argument("--moved", required=True)
    n.add_argument("--path", required=True, action="append")
    n.add_argument("--out", required=True)
    w = sub.add_parser("keep")
    w.add_argument("--specs", required=True)
    w.add_argument("--session", required=True)
    w.add_argument("--capture", required=True, action="append")
    g = sub.add_parser("resume")
    g.add_argument("--specs", required=True)
    g.add_argument("--ref", required=True)
    b = g.add_mutually_exclusive_group(required=True)
    b.add_argument("--session")
    b.add_argument("--built")
    g.add_argument("--capture", required=True, action="append")
    g.add_argument("--doc")
    g.add_argument("--out", required=True, action="append")
    f = sub.add_parser("fetch")
    f.add_argument("--specs", required=True)
    f.add_argument("--folder", required=True)
    a = sub.add_parser("accept")
    a.add_argument("--specs", required=True)
    a.add_argument("--doc", required=True)
    a.add_argument("--check", required=True)
    args = p.parse_args(argv[1:])
    try:
        if args.cmd == "capture":
            result = capture(args.specs, args.ref, args.from_ref, args.from_disk)
            with open(args.out, "w", encoding="utf-8") as fh:
                json.dump(result, fh, indent=2)
        elif args.cmd == "stamp":
            result = stamp(args.specs, args.ref, args.doc, _captures(args.capture))
        elif args.cmd == "moved":
            result = moved(args.specs, args.ref, _captures(args.capture), args.doc)
            if args.out:
                with open(args.out, "w", encoding="utf-8") as fh:
                    json.dump(result, fh, indent=2)
        elif args.cmd == "recapture":
            result = recapture(args.specs, _load_json(args.capture), _load_json(args.moved), args.path)
            with open(args.out, "w", encoding="utf-8") as fh:
                json.dump(result, fh, indent=2)
        elif args.cmd == "fetch":
            result = fetch(args.specs, args.folder)
        elif args.cmd == "keep":
            result = keep(args.specs, args.session, _captures(args.capture))
        elif args.cmd == "resume":
            if len(args.out) != len(args.capture):
                raise LineageError("one --out for each --capture, in the same order")
            result, out = resume(args.specs, args.ref, args.session, _captures(args.capture), args.doc, args.built)
            now, files = {e["path"]: e for e in out}, [[e["path"] for e in _load_json(f)] for f in args.capture]
            for name, paths in zip(args.out, files):
                with open(name, "w", encoding="utf-8") as fh:
                    json.dump([now[p] for p in paths], fh, indent=2)
        elif args.cmd == "check":
            result = check(args.specs, args.ref, args.docs, output=args.output,
                           accepted_from=args.accepted_from)
            if args.out:
                with open(args.out, "w", encoding="utf-8") as fh:
                    json.dump(result, fh, indent=2)
        else:
            result = accept(args.specs, args.doc, _load_json(args.check))
    except (LineageError, OSError, ValueError, KeyError) as exc:
        print(f"lineage.py {args.cmd}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
