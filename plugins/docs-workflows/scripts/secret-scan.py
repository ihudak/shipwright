#!/usr/bin/env python3
"""secret-scan.py — flag possible secrets in the lines a commit is about to add.

Called just before a commit: a code repository's by dev-workflows' references/code-handoff.md §2.2, a documentation
repository's by docs-workflows' references/finish-and-handoff.md §7, an architecture repository's by
workflows-core:architecture-promotion §11.1, and the documents of a specs repository's handoff by
workflows-core:phase-handoff §2.4, whose script loads this one as a module. What a secret looks like is
published_text.py's to say, the copy beside this script. Python standard library only. Two modes, and what a *Stop* calls,
save the specs repository's:

  secret-scan.py --repo <top-level>               the staged diff (the `add -A` path)
  secret-scan.py --repo <top-level> -- <path> …   those paths against HEAD (carve-out 1)
  secret-scan.py --repo <top-level> --unstage     take what holds a find out of the index

With --words it prints, in place of its report, the text of the question a person is asked, one line for each kind of
find in a file. With --answers <folder>, one `mktemp -d` made for the run outside every repository, it asks about no find
twice in a run: `--answers <folder> --answer commit` or `--answer stop`, a call of its own, records what the person said of
the finds the last scan printed. A find answered `commit` is dismissed and counted from then on; one answered `stop` that
still stands ends the scan with exit 4, and nothing is asked. An answer is bound to the file and to the whole line, to a
private key's whole block, and to every byte of an environment file, a keystore or a credentials file: with any of them
changed, the find is asked about again. The folder holds no value but digests (HMAC-SHA256) under a key drawn for this run,
each in a file of its own, so that a guess cannot be held against a digest alone; neither is ever printed.

--unstage is for after a *Stop*, so that no commit somebody makes by hand takes the find. It looks through what is staged by
then, under whatever name, and sets each file that holds a find, or that it could not read, back in the index to what HEAD
holds. The other half of its rename goes with it: the removal git pairs with it or, for a new file git pairs with none, each
staged removal of a file that no longer stands in the work tree, save one whose place a file that stays staged needs. All
else stays as it is staged, what somebody has mended since the question was put among it, and so do a find called no secret
in this run, a path in conflict, which no commit takes, and each path that a `--leave=<path>` names. In the repository it
writes nothing but the index, runs no hook, and it prints the paths it took out. Exit 0: done, also where there was nothing
to take out. Exit 2: the index is as it was.

It reads only the lines the diff adds, plus the names of the files it adds or
changes, so a secret already in the history is not this commit's to report.
In a document, where few write quotes, a value given to a secret's name counts without them, by published_text.py's own rule
for one; and a token of a known form in the name of a file or a folder the diff adds counts as a line does.
Each hit prints as `path:line  rule  preview`. The preview never carries the
value: a token's first four characters (its public format prefix) and its
length, and for a password or a URL's credentials the length alone.
Placeholders, environment-variable references and lines carrying an allowlist
marker (`gitleaks:allow`, `pragma: allowlist secret`) are dismissed and counted.

Every read is git-read.py's inert read (workflows-core:read-only-repos section 9;
the copy beside this script), so it runs no program the repository's configuration
names and fetches nothing. A file counts as text whatever its attributes or the
configuration say, and of a line that holds a NUL the printable text is read, UTF-16
and UTF-32 text among it. One limit there: git ends a line at each byte 0x0a, so a
value that itself holds a character with that byte, as U+4E0A has, is read in two
halves and can be missed. What the
scan could not read as the commit will hold it prints as `in doubt: path  why`:
a file a filter driver applies to, read as the work tree holds it, since the driver
was not run (the second mode alone: the index holds what the driver made of it); a
submodule, whose own commits are not read; a named path git lists no change to by
that name, a folder among them; and a file git could not read. Two files are read
whole, so a secret the history holds already can show there: one whose old content a
partial clone has not fetched, and a named one that left the index and still stands
in the work tree, which a commit of its path records again.

Exit 0: no hit, and everything read. Exit 1: hits, whatever is in doubt. Exit 3: no
hit, and something in doubt. Exit 4: a find stopped at before still stands. Exit 2: the scan could not run (git failed, no inert
read can be made, bad arguments, any unexpected error) -- never 1, which a caller
reads as hits. `--selftest` builds its fixtures in a temporary repository at run
time, so no token-shaped literal sits in this file for a host's push
protection to trip on.
"""

import argparse
import codecs
import collections
import contextlib
import hashlib
import hmac
import importlib.util
import io
import itertools
import json
import os
import re
import shutil
import stat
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


def _beside(name, file):
    """A script beside this one, as a module."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), file)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# What a secret looks like, and what only stands for one: published_text.py's rules, the copy beside this script.
try:
    _rules = _beside("published_text", "published_text.py")
except Exception as e:  # never exit 1, which a caller reads as hits
    if __name__ != "__main__":  # another script loads this one: the error is its to catch
        raise
    print("secret-scan: not run (its rules could not be loaded: %s)" % type(e).__name__, file=sys.stderr)
    sys.exit(2)
CONTENT_RULES, ASSIGN_QUOTED, ASSIGN_BARE = _rules.CONTENT_RULES, _rules.ASSIGN_QUOTED, _rules.ASSIGN_BARE
TOKEN_PLACEHOLDER, is_placeholder = _rules.TOKEN_PLACEHOLDER, _rules.is_placeholder
_n = _rules._n  # in the self-test: writes a name of a secret so that no line of this file holds one with a value beside it

CONFIG_EXT = (".env", ".properties", ".ini", ".cfg", ".conf", ".toml", ".yaml", ".yml", ".npmrc", ".pypirc")

DOCUMENT_EXT = (".md", ".mdx", ".markdown", ".adoc", ".asciidoc", ".rst", ".txt")
ALLOW_MARKERS = ("gitleaks:allow", "pragma: allowlist secret")
ENV_FILE_OK_SUFFIX = (".example", ".sample", ".template", ".dist", ".defaults")
KEYSTORE_EXT = (".p12", ".pfx", ".jks", ".keystore", ".kdbx", ".ppk")
KEY_FILE_NAMES = {"id_rsa", "id_dsa", "id_ecdsa", "id_ed25519", ".netrc", ".git-credentials"}


# A token's first characters are its published format prefix (AKIA, ghp_, eyJh) and
# give nothing away; a password's are a quarter of it or more, so it shows none.
UNPREFIXED = ("secret-assignment", "url-credentials")


def mask(value, rule=""):
    if rule in UNPREFIXED:
        return "(%d chars)" % len(value)
    return value[:4] + "...(%d chars)" % len(value)


def assignments(path, text):
    """The value of every credential-named key the line assigns a literal to."""
    values = [m.group(1) for m in ASSIGN_QUOTED.finditer(text)]
    config_shaped = path.lower().endswith(CONFIG_EXT) or os.path.basename(path).lower().startswith(".env")
    if not values and config_shaped:
        values = [m.group(1) for m in ASSIGN_BARE.finditer(text)]
    if path.lower().endswith(DOCUMENT_EXT):  # no program stands there, and few write quotes: the look's own rule for a name and its value
        held = bytearray(len(text))  # sign by sign, what the rule above has: a line can be long, and hold many
        for m in ASSIGN_QUOTED.finditer(text):
            held[m.start(1):m.end(1)] = b"\1" * len(m[1])
        values += [text[a:b] for a, b in _rules.named_values(text) if held.find(1, a, b) < 0]
    return values


def name_tokens(path):
    """[(start, end, rule)] of each token of a known form in <path>: what git keeps of a file's name, and everybody reads."""
    found = []
    for name, rx, grp in CONTENT_RULES:
        if name not in ("private-key", "url-credentials", "slack-webhook"):  # none of these fits in a name
            for a, b in _rules.three_parts(path) if name == "jwt" else [m.span(grp) for m in rx.finditer(path)]:
                if not any(w in path[a:b].lower() for w in TOKEN_PLACEHOLDER) and not any(a < y and x < b for x, y, _ in found):
                    found.append((a, b, name))
    return sorted(found)


def key_file_reason(path):
    base = os.path.basename(path)
    low = base.lower()
    if low == ".env" or (low.startswith(".env.") and not low.endswith(ENV_FILE_OK_SUFFIX)):
        return "an environment file"
    if low.endswith(KEYSTORE_EXT):
        return "a keystore"
    if low in KEY_FILE_NAMES:
        return "a credentials file"
    return None


def unquote_c(path):
    """Undo git's C-style quoting of a diff header path ("a\\tb" -> a<TAB>b)."""
    if not (path.startswith('"') and path.endswith('"')):
        return path
    raw = os.fsencode(path[1:-1])
    escapes = {ord("n"): 10, ord("t"): 9, ord('"'): 34, ord("\\"): 92, ord("a"): 7,
               ord("b"): 8, ord("f"): 12, ord("r"): 13, ord("v"): 11}
    out, i = bytearray(), 0
    while i < len(raw):
        c = raw[i]
        if c == 0x5C and i + 1 < len(raw):
            n = raw[i + 1]
            if 0x30 <= n <= 0x37:
                out.append(int(raw[i + 1:i + 4], 8))
                i += 4
                continue
            out.append(escapes.get(n, n))
            i += 2
            continue
        out.append(c)
        i += 1
    return os.fsdecode(bytes(out))


def count(dismissed, key):
    dismissed[key] = dismissed.get(key, 0) + 1


def scan_line(path, lineno, text, hits, dismissed):
    if any(m in text for m in ALLOW_MARKERS):
        if any(rx.search(text) for _, rx, _ in CONTENT_RULES) or assignments(path, text):
            count(dismissed, "allowlisted")
        return
    reported = False
    for name, rx, grp in CONTENT_RULES:
        for value in [text[a:b] for a, b in _rules.three_parts(text)] if name == "jwt" else [m.group(grp) for m in rx.finditer(text)]:
            if name == "url-credentials":
                if is_placeholder(value):
                    count(dismissed, name)
                    continue
            elif name != "private-key" and any(w in value.lower() for w in TOKEN_PLACEHOLDER):
                count(dismissed, name)  # e.g. the documentation key AKIAIOSFODNN7EXAMPLE
                continue
            preview = value if name == "private-key" else mask(value, name)
            hits.append({"path": path, "line": lineno, "rule": name, "preview": preview})
            reported = True
    if reported:
        return  # a dismissed match must not hide a real password beside it
    for value in assignments(path, text):
        if is_placeholder(value):
            count(dismissed, "secret-assignment")
        else:
            hits.append({"path": path, "line": lineno, "rule": "secret-assignment",
                         "preview": mask(value, "secret-assignment")})


def load_git_read():
    """git-read.py, the copy beside this script, as a module."""
    return _beside("git_read", "git-read.py")


# The hunk counter below depends on the diff's shape, which these settings in a user's config would
# change: merged hunks, and blank context lines printed empty.
SETTINGS = ("-c", "core.quotePath=false", "-c", "diff.interHunkContext=0", "-c", "diff.suppressBlankEmpty=false")
# Explicit prefixes: diff.noprefix or diff.mnemonicPrefix in the user's config would otherwise change
# what a header's path starts with. --text: a file marked `-diff`, one whose diff driver is set binary
# and one above core.bigFileThreshold would print as `Binary files differ`, none of its lines shown.
SHAPE = ("--no-color", "--text", "--src-prefix=a/", "--dst-prefix=b/")
# The printable text of a line that holds a NUL, as a binary file's do: runs of eight characters or more,
# ASCII or UTF-8. Every rule over all of it took 13 s for 20 MB. Its form is for the memory: one group
# repeated over a whole run took 100 bytes a character.
PRINTABLE = re.compile(rb"(?:[\t\x20-\x7e]|[\xc2-\xf4][\x80-\xbf]{1,3}){8}(?:[\t\x20-\x7e]+|[\xc2-\xf4][\x80-\xbf]{1,3})*")
# Text of two bytes a character, or of four, as UTF-16 and UTF-32 write it, told by four ASCII ones.
WIDE = ((2, "utf-16", re.compile(rb"(?:[\t\x20-\x7e]\0){4}")), (4, "utf-32", re.compile(rb"(?:[\t\x20-\x7e]\0{3}){4}")))
SUBMODULE = "a submodule: what the commit it moves to holds was not read"
UNLISTED = ("git lists no change to it by this name, as for a submodule changed only inside, or a folder: what "
            "changed there may not have been read")
UNFILTERED = ("a filter driver applies to it and was not run: read as the work tree holds it, which can be other "
              "text than the commit will hold")


def inert_read(repo):
    """git-read.py, and its inert read of <repo>."""
    gr = load_git_read()
    # Less GIT_LITERAL_PATHSPECS and its like, which read a `:(literal)` otherwise.
    return gr, gr.inert(repo, {k: v for k, v in os.environ.items() if not k.endswith("_PATHSPECS")})


def scan(repo, paths, key=None, raw=None):
    """The finds, as `hits`, each with a `key` that an answer is kept under: never printed, and drawn anew for each process where the
    caller gives no <key>, the run's (run_key). What the diff lists is added to <raw>, where the caller gives a dict."""
    _RUN["key"] = key or os.urandom(32)
    gr, read = inert_read(repo)

    def git(*args, out=subprocess.PIPE, refresh="true"):
        # Refreshing compares the content of each file written since git last looked, and drops one that did
        # not change; a partial clone may lack what it compares with.
        r = gr.run(read, *args, settings=(*SETTINGS, "-c", "diff.autoRefreshIndex=" + refresh), stdout=out, stderr=subprocess.PIPE)
        if r.returncode != 0:
            # The last line: a git that may not fetch says so first, ahead of what it could not read.
            err = r.stderr.decode("utf-8", "replace").strip().splitlines()
            raise RuntimeError("git %s failed: %s" % (args[0], err[-1] if err else "exit %d" % r.returncode))
        return r.stdout

    def literal(names):
        return ["--"] + [":(literal)" + n for n in names]

    empty = git("hash-object", "-t", "tree", "/dev/null").decode().strip()
    if paths:
        head = gr.run(read, "rev-parse", "-q", "--verify", "HEAD", stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        mode, base = [], [head.stdout.decode().strip() if head.returncode == 0 else empty]
    else:
        mode, base = ["--cached"], []
    hits, dismissed, lost = [], {}, {}

    def listing(renames, spec, refresh="true"):
        """{path: (its new mode, the status letter, the blob the index holds or None, the path HEAD holds it by, `<mode> <blob>`
        there)}, and every path a record names."""
        fields = iter(os.fsdecode(git("diff", *mode, *base, *SHAPE, renames, "--raw", "--no-abbrev", "-z", *spec, refresh=refresh)).split("\0"))
        found, named = {}, set()
        for head in fields:
            if head:
                old_mode, new_mode, old, blob, status = head[1:].split(" ")
                before = path = next(fields)
                named.add(path)
                if status[0] in "RC":  # the old path, then the new one
                    path = next(fields)
                    named.add(path)
                found[path] = (new_mode, status[0], blob if not paths and blob.strip("0") else None, before, old_mode + " " + old)
        return found, named

    def patch(tree, renames, spec):
        with tempfile.TemporaryFile() as out:
            git("diff", *mode, *tree, *SHAPE, renames, "--diff-filter=ACMRT", "-U0", *spec, out=out)
            out.seek(0)
            scan_patch(out, hits, dismissed)

    def text_files(found):
        return [f for f, (new_mode, status, *_) in found.items() if status not in "DU" and new_mode != "160000"]

    spec = literal(paths) if paths else []
    try:
        found, named = listing("-M", spec)
        patch(base, "-M", spec)
    except RuntimeError as failed:
        # A partial clone may lack one file's old content: file by file then, that file whole, as if it were
        # new, and naming what cannot be read even so.
        found, named = listing("--no-renames", spec, "false")
        for f in text_files(found):
            for tree in base, [empty]:
                try:
                    patch(tree, "--no-renames", literal([f]))
                    lost.pop(f, None)
                    break
                except RuntimeError as e:
                    lost[f] = "not read (%s)" % e
        if len(lost) == len(text_files(found)):
            raise failed
    asked = [os.path.normpath(p) for p in paths]
    kept, modules = [], [f for f, (new_mode, status, *_) in found.items() if new_mode == "160000" and status not in "DU"]
    for f in asked:
        full = os.path.join(repo, f)
        if f not in named or found.get(f, ("", "D"))[1] != "D" or not os.path.lexists(full):
            continue
        if os.path.isdir(full) and not os.path.islink(full):  # what stands in a plain folder has names of its own
            modules += [f] if os.path.lexists(os.path.join(full, ".git")) else []
            continue
        kept.append(f)  # it left the index and not the work tree
        try:
            scan_file(full, f, hits, dismissed)
        except OSError as e:
            lost[f] = "not read (%s)" % (e.strerror or e)
    names = [(f, key_file_reason(f)) for f in text_files(found) + kept]

    def bound(f):
        """What an answer on a file of secrets is bound to, the same for the index's copy as for the work tree's."""
        mode_, _, blob = found.get(f, ("", "", None))[:3]
        try:
            return digest(f, "key-file", b"link " if mode_ == "120000" else b"file ", git("cat-file", "blob", blob)).hexdigest() if blob else file_key(repo, f)
        except RuntimeError:
            return None

    hits = [{"path": f, "line": None, "rule": "key-file", "preview": "(%s)" % why, "key": bound(f)} for f, why in names if why] + hits
    hits = [{"path": f, "line": None, "rule": rule, "preview": mask(f[a:b], rule), "key": digest(name_part(f, b), rule, b"name").hexdigest()}
            for f, record in found.items() if record[1] in "ARC" for a, b, rule in name_tokens(f)] + hits
    files = [f for f, _ in names if f not in lost]
    doubt = [(f, SUBMODULE) for f in modules]
    doubt += [(f, "unmerged: not read") for f, (_, status, *_) in found.items() if status == "U"] + list(lost.items())
    doubt += [(p, UNLISTED) for p in asked if p not in named]
    if paths:  # the index holds what the driver made of a file; the work tree does not. A link has no filter.
        plain = [f for f in files if not os.path.islink(os.path.join(repo, f))]
        try:
            doubt += [(f, UNFILTERED) for f in gr.filtered(read, plain)]
        except gr.NotRun as e:
            doubt += [(f, "whether a filter driver changes it is not known (%s)" % e) for f in plain]
    if raw is not None:
        raw.update(found)
    return {"hits": hits, "dismissed": dismissed, "files": len(files),
            "doubt": [{"path": f, "reason": why} for f, why in doubt]}


def unstage(repo, leave=(), key=None, known=()):
    """Sets each staged file that holds a find not <known>, or that could not be read, back in the index to what HEAD holds, and the
    other half of its rename with it, save the paths of <leave>. The paths it set back."""
    staged = {}
    result = scan(repo, [], key, staged)
    leave = {os.path.normpath(p) for p in leave}
    out = {h["path"] for h in result["doubt"] + [h for h in result["hits"] if h["key"] not in known]}
    out = {p for p in out - leave if staged[p][1] != "U"}
    moved = set()
    for p in out:
        with contextlib.suppress(OSError):
            st = os.lstat(os.path.join(repo, p))
            moved.add((st.st_dev, st.st_ino))

    def stands(path):
        """Whether the work tree still holds a file by this name: no plain folder, and none of <out>, which a disk that ignores case
        finds by its old name too."""
        try:
            st = os.lstat(os.path.join(repo, path))
        except OSError:
            return False
        if stat.S_ISDIR(st.st_mode):
            return os.path.lexists(os.path.join(repo, path, ".git"))
        return (st.st_dev, st.st_ino) not in moved

    def above(path):
        return {path[:i] for i, c in enumerate(path) if c == "/"}

    stay = {p for p, (_, status, *_) in staged.items() if p not in out and status != "D"}
    folders = set().union(*map(above, stay))

    def taken(path):
        """Whether what stays staged needs the place of <path>: a file under it, or one where its folder stood."""
        return path in folders or bool(above(path) & stay)

    unpaired, back = any(staged[p][1] == "A" for p in out), {}
    for path, (_, status, _, before, held) in staged.items():
        if path in out:
            back[path] = held if before == path else "0 " + "0" * len(held.split()[1])
        if status in "RD" and (path in out if status == "R" else unpaired) and before not in leave and not stands(before) and not taken(before):
            back[before] = held
    if back:
        gr, read = inert_read(repo)
        entries = "".join("%s\t%s\0" % (held, p) for p, held in back.items())
        r = gr.run(read, "update-index", "-z", "--index-info", input=os.fsencode(entries), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        if r.returncode != 0:
            raise RuntimeError("git update-index failed: %s" % (r.stderr.decode("utf-8", "replace").strip().splitlines() or ["exit %d" % r.returncode])[0])
    return sorted(back)


def scan_file(full, path, hits, dismissed):
    """Scan the whole of one file in the work tree, or a link's text; OSError where it is neither."""
    if not os.path.islink(full) and not os.path.isfile(full):  # opening a pipe would wait for its writer
        raise OSError("not a regular file")
    with io.BytesIO(os.fsencode(os.readlink(full))) if os.path.islink(full) else open(full, "rb") as lines:
        order = byte_order(lines.read(4))
        lines.seek(0)
        blocks = KeyBlocks()
        for lineno, raw in enumerate(lines, 1):
            before = len(hits)
            scan_bytes(path, lineno, raw.removesuffix(b"\n"), order, hits, dismissed, raw.endswith(b"\n"))
            blocks.line(raw.removesuffix(b"\n"), hits[before:])
        blocks.close()


def byte_order(raw):
    """The byte order of the wide text a file holds, by the mark its first line begins with; None where it has none."""
    for order, marks in (("-le", (codecs.BOM_UTF16_LE,)), ("-be", (codecs.BOM_UTF16_BE, codecs.BOM_UTF32_BE))):
        if raw.startswith(marks):  # UTF-32's little-endian mark begins with UTF-16's
            return order
    return None


def scan_bytes(path, lineno, raw, order, hits, dismissed, ended=True):
    """Scan one line as git prints it; where it holds a NUL, its printable text, and its wide text. `order` is its file's
    byte order, None where it is not known: the line is then read in both. `ended`: a line end follows it. ASCII reads the same in either, so what more
    than one reading finds counts once. The wrong one can take in the letter at a token's end: it then reports a longer
    word that holds one, or a token twice, one character shorter."""
    if b"\0" not in raw:
        readings = [[raw.decode("utf-8", "replace")]]
    else:
        readings = [[run.decode("utf-8", "replace") for run in PRINTABLE.findall(raw)]]
        for size, codec, pattern in WIDE:
            # git ends a line at the byte 0x0a, inside a character of either byte order: the character cut there has
            # that byte back, where there was one, and NULs, as a line end has. Where one begins is read off the ASCII ones. Whole characters
            # alone are decoded, since half of one ends the line as U+FFFD, where a rule wants its end: what is left
            # over at either end is shorter than a character, and so none but the bytes put there.
            whole = b"\0" * (size - 2) + (b"\n" if lineno > 1 else b"\0") + raw + (b"\n" if ended else b"\0") + b"\0" * (size - 2)
            for start in sorted({m.start() % size for m in pattern.finditer(whole)}):
                for end, first in ("-le", start), ("-be", (start + 1) % size):
                    if order in (None, end):
                        readings.append([whole[first:len(whole) - (len(whole) - first) % size].decode(codec + end, "replace")])
    found, passed = collections.Counter(), collections.Counter()
    for texts in readings:
        got, known = [], {}
        for text in texts:
            scan_line(path, lineno, text.strip("\0\ufeff"), got, known)  # a byte order mark is no part of the line
        found |= collections.Counter((h["rule"], h["preview"]) for h in got)
        passed |= collections.Counter(known)
    hits += [{"path": path, "line": lineno, "rule": rule, "preview": preview, "key": digest(path, rule, raw).hexdigest()} for rule, preview in found.elements()]
    for key, n in passed.items():
        dismissed[key] = dismissed.get(key, 0) + n


def scan_patch(out, hits, dismissed):
    """Scan the lines a -U0 patch adds. `out` gives its lines, as bytes."""
    # Inside a hunk, lines are counted off its header, never parsed as headers: an
    # added line whose text begins "++ " reads "+++ " in the diff.
    path, order, lineno, old_left, new_left, blocks = None, None, 0, 0, 0, KeyBlocks()
    this, following = itertools.tee(out)
    next(following, None)
    for raw, after in itertools.zip_longest(this, following, fillvalue=b""):  # git says after a line that no line end follows it
        raw = raw[:-1] if raw.endswith(b"\n") else raw
        if raw.startswith(b"diff --git "):
            old_left = new_left = 0  # a new file: whatever the last hunk left uncounted ends here
            blocks.close()
            path = order = None
            continue
        if old_left > 0 or new_left > 0:
            if raw.startswith(b"+"):
                if lineno == 1:
                    order = byte_order(raw[1:])
                if path:
                    before = len(hits)
                    scan_bytes(path, lineno, raw[1:], order, hits, dismissed, not after.startswith(b"\\"))
                    blocks.line(raw[1:], hits[before:])
                lineno += 1
                new_left -= 1
            elif raw.startswith(b"-"):
                old_left -= 1
            elif raw.startswith(b" "):
                lineno += 1
                old_left -= 1
                new_left -= 1
            continue  # "\ No newline at end of file" counts toward neither side
        if raw.startswith(b"+++ "):
            # git appends a tab to a header whose path holds a space.
            target = os.fsdecode(raw[4:]).rstrip("\t")
            path = None if target == "/dev/null" else unquote_c(target)
            if path and path.startswith("b/"):
                path = path[2:]
            continue
        m = re.match(rb"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", raw)
        if m:
            old_left = int(m.group(1)) if m.group(1) is not None else 1
            lineno = int(m.group(2))
            new_left = int(m.group(3)) if m.group(3) is not None else 1
    blocks.close()


# --- what an answer is kept under -----------------------------------------------------------

_RUN = {"key": os.urandom(32)}  # drawn anew for each process; with --answers the run's own takes its place
KEY_END = re.compile(rb"-----END (?:[A-Z0-9]+ )*PRIVATE KEY")


def digest(path, rule, *content):
    """An HMAC under the run's key, still open: of the file, the rule and what the find is bound to."""
    mac = hmac.new(_RUN["key"], os.fsencode(path) + b"\0" + rule.encode() + b"\0", "sha256")
    for part in content:
        mac.update(part)
    return mac


class KeyBlocks:
    """Binds a private key's find, which is its first line, to the lines that follow it as well: through its last line, or, where
    none comes, to the end of what the scan reads of the file."""

    def __init__(self):
        self.open = []

    def line(self, raw, found):
        """<raw>, the next line read, and the finds on it."""
        ends = KEY_END.search(raw)
        for _, mac in self.open:
            mac.update(b"\n" + raw)
        if ends:
            self.close()
        for h in found:
            if h["rule"] == "private-key" and not (ends and ends.start() > raw.rfind(b"-----BEGIN ")):
                self.open.append((h, digest(h["path"], h["rule"], raw)))

    def close(self):
        for h, mac in self.open:
            h["key"] = mac.hexdigest()
        self.open = []


def file_key(repo, path):
    """What an answer on a file of secrets in the work tree is bound to: its bytes. None where they cannot be read: no answer is kept
    for it then."""
    full = os.path.join(repo, path)
    try:
        if os.path.islink(full):
            return digest(path, "key-file", b"link ", os.fsencode(os.readlink(full))).hexdigest()
        with open(os.open(full, os.O_RDONLY | os.O_NONBLOCK), "rb") as fh:
            if not stat.S_ISREG(os.fstat(fh.fileno()).st_mode):
                return None
            mac = digest(path, "key-file", b"file ")
            for part in iter(lambda: fh.read(1 << 20), b""):
                mac.update(part)
            return mac.hexdigest()
    except OSError:
        return None


def not_remembered(why):
    print("secret-scan: the answers are not remembered (%s)" % shown(str(why), 200), file=sys.stderr)


def answers_folder(folder):
    """Whether answers can be kept in <folder>: one of the user's own that nobody else can read, in no repository, where a commit could
    take it."""
    try:
        st = os.lstat(folder)
        if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.geteuid() or st.st_mode & 0o077:
            raise OSError("it is no folder of your own that nobody else can read")
        at = os.path.realpath(folder)
        while at != os.path.dirname(at):
            if os.path.lexists(os.path.join(at, ".git")):
                raise OSError("it lies in a repository")
            at = os.path.dirname(at)
        return True
    except OSError as e:
        not_remembered(e.strerror or e)
        return False


def run_key(folder):
    """The run's key, drawn at its first scan; None where it can be neither read nor made."""
    path = os.path.join(folder, "key")
    try:
        try:
            with open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), "wb") as fh:
                fh.write(os.urandom(32))
        except FileExistsError:
            pass
        with open(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as fh:
            key = fh.read(33)
        if len(key) != 32:
            raise OSError("its key is not whole")
        return key
    except OSError as e:
        not_remembered(e.strerror or e)
        return None


def kept_answers(folder):
    """What was asked about last, and what was answered. Anything else than that reads as nothing answered."""
    kept = {"asked": [], "commit": [], "stop": []}
    try:
        with open(os.open(os.path.join(folder, "answers"), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), encoding="utf-8") as fh:
            held = json.loads(fh.read(1 << 24) or "{}")
        for k in kept:
            kept[k] = [x for x in held.get(k, []) if isinstance(x, str)]
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    return kept


def keep_answers(folder, kept):
    """Writes them. True where it did; where it did not, the question comes again, no more."""
    try:
        with open(os.open(os.path.join(folder, "answers"), os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600), "w", encoding="utf-8") as fh:
            if not stat.S_ISREG(os.fstat(fh.fileno()).st_mode):
                raise OSError("not a regular file")
            os.ftruncate(fh.fileno(), 0)
            json.dump(kept, fh)
        return True
    except OSError as e:
        not_remembered(e.strerror or e)
        return False


UNBOUND = "-"  # stands among the finds asked about for one no answer can be kept for, whose key is None: no digest reads so


def sift(result, folder):
    """Leaves out each find the person has called no secret in this run, and names those the run was stopped at."""
    kept = kept_answers(folder)
    known, stopped = set(kept["commit"]), set(kept["stop"])
    n = len(result["hits"])
    result["hits"] = [h for h in result["hits"] if h["key"] not in known]
    if n > len(result["hits"]):
        result["dismissed"]["answered in this run"] = n - len(result["hits"])
    result["stopped"] = [h for h in result["hits"] if h["key"] in stopped]
    kept["asked"] = [] if result["stopped"] else sorted({h["key"] or UNBOUND for h in result["hits"]})
    keep_answers(folder, kept)


def answer(folder, said):
    """Records what the person said of the finds the last scan printed. None where it printed none, else whether it was kept."""
    kept = kept_answers(folder)
    if not kept["asked"]:
        return None
    if UNBOUND in kept["asked"]:
        not_remembered("a file of secrets could not be read")
    kept[said], kept["asked"] = sorted({*kept[said], *kept["asked"]}), []
    return keep_answers(folder, kept)


# --- what a person reads --------------------------------------------------------------------

def shown(text, most):
    """<text>, which a file's name or git can have written, as a line can show it: each sign that prints nothing, a line break and one
    that turns the direction among them, is a ?, and what is past <most> characters is cut."""
    text = "".join(c if c.isprintable() else "?" for c in text)
    return text if len(text) <= most else text[:most - 1] + "\u2026"


def name_part(path, end):
    """<path> through the file or folder in whose name what ends at <end> stands: `a/<token>x/`, for each file under it."""
    cut = path.find("/", end)
    return path if cut < 0 else path[:cut + 1]


def shown_path(path):
    """A file's name, cut at its front, and in quotes where it holds more than names mostly do, so that it cannot read as our words.
    Of a token in it only the first four characters stand."""
    for a, b, _ in reversed(name_tokens(path)):
        path = path[:a + 4] + "\u2026" + path[b:]
    text = shown(path[::-1], 120)[::-1]
    return text if re.fullmatch(r"\u2026?[\w./@+=,~-]+", text) else '"%s"' % text.replace('"', "'")


LOOKS_LIKE = {
    "private-key": "a private key", "aws-access-key-id": "an access key of AWS", "github-token": "a token of GitHub", "gitlab-token": "a token of GitLab",
    "slack-token": "a token of Slack", "slack-webhook": "the address of a Slack webhook", "stripe-key": "a key of Stripe", "google-api-key": "an API key of Google",
    "npm-token": "a token of npm", "llm-api-key": "an API key of a language model", "jwt": "a signed token (JWT)", "url-credentials": "a password in an address",
    "secret-assignment": "a password or a key", "key-file": "a file of secrets",
}
LAST_WORDS = "Once it is pushed, everybody who can read the repository can read it, and git keeps it after you delete it."


def listed(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def in_words(hits):
    """One line for each kind of find in a file, as a person reads it: where, what it looks like, how long it is. Never the value."""
    kinds, lines, names = collections.OrderedDict(), [], {}
    for h in hits:
        if h["line"] is None and h["rule"] != "key-file":  # in the name: one line for the folder that has it, whatever lies in it
            for a, b, rule in name_tokens(h["path"]):
                if rule == h["rule"]:
                    names[name_part(h["path"], b), rule] = b - a
        else:
            kinds.setdefault((h["path"], h["rule"]), []).append(h)
    for (path, rule), size in names.items():
        lines.append("%s: its name holds what looks like %s (%d characters)." % (shown_path(path), LOOKS_LIKE.get(rule, "a secret"), size))
    for (path, rule), found in kinds.items():
        at = [str(h["line"]) for h in found if h["line"] is not None]
        at = list(dict.fromkeys(at))
        sizes = [m[1] for m in (re.search(r"\((\d+) chars\)$", h["preview"]) for h in found) if m]
        extra = " " + found[0]["preview"] if rule == "key-file" else " (%s characters)" % listed(sizes) if sizes else ""
        lines.append("%s%s: what looks like %s%s." % (shown_path(path), ", line%s %s" % ("s" if len(at) > 1 else "", listed(at)) if at else "", LOOKS_LIKE.get(rule, "a secret"), extra))
    return lines


def in_doubt(h):
    return "in doubt: %s  %s" % (shown_path(h["path"]), shown(h["reason"], 200))


def question(result):
    """--words: the question's own text, or the line on a find the run was stopped at before; then what is in doubt."""
    lines = []
    if result.get("stopped"):
        lines = ["Still there, and you stopped at it before: " + x for x in in_words(result["stopped"])]
    elif result["hits"]:
        lines = in_words(result["hits"]) + ["", LAST_WORDS]
    return "\n".join(lines + [in_doubt(h) for h in result["doubt"]])


def render(result):
    n, d = len(result["hits"]), sum(result["dismissed"].values())
    lines = ["secret-scan: %d possible secret(s) in %d file(s) scanned; %d dismissed%s%s" % (
        n, result["files"], d,
        " (" + ", ".join("%s %d" % kv for kv in sorted(result["dismissed"].items())) + ")" if d else "",
        "; %d in doubt" % len(result["doubt"]) if result["doubt"] else "")]
    for h in result["hits"]:
        where = shown_path(h["path"]) if h["line"] is None else "%s:%d" % (shown_path(h["path"]), h["line"])
        lines.append("%s  %s  %s" % (where, h["rule"], h["preview"]))
    for h in result["doubt"]:
        lines.append(in_doubt(h))
    return "\n".join(lines)


def selftest_reads(failures):
    """Assert the reads run nothing the configuration names, and name what they could not read."""
    planted = _n("pa¤ssword = '%s'\n") % ("Zx9Q" + "w!Er7Ty")
    rule = "secret-assignment"

    def g(repo, *a):
        return subprocess.run(["git", "-C", repo, *a], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL).stdout

    def put(repo, rel, text, enc="utf-8"):
        with open(os.path.join(repo, rel), "w", encoding=enc, newline="") as fh:
            fh.write(text)

    def new_repo(path):
        subprocess.run(["git", "init", "-q", "-b", "main", path], check=True)
        g(path, "config", "user.email", "t@example.invalid")
        g(path, "config", "user.name", "t")
        g(path, "config", "maintenance.auto", "false")  # git's own clean-up runs on beside the test
        return path

    def answer(repo, paths):
        try:
            r = scan(repo, paths)
        except Exception as e:
            return "%s: %s" % (type(e).__name__, e), None
        return ({(h["path"], h["line"], h["rule"]) for h in r["hits"]},
                {(h["path"], h["reason"].split(":")[0].split(" (")[0]) for h in r.get("doubt", [])})

    def expect(name, repo, paths, hits, doubt=()):
        got = answer(repo, paths)
        if got != (set(hits), set(doubt)):
            failures.append("%s: got %r" % (name, got))

    with tempfile.TemporaryDirectory() as tmp:
        tmp = os.path.realpath(tmp)
        marks = os.path.join(tmp, "marks")
        mark = os.path.join(tmp, "mark")
        with open(mark, "w") as fh:
            fh.write('#!/bin/sh\necho "$1" >> "%s"\n[ "$1" != clean ] || cat\n' % marks)
        os.chmod(mark, 0o755)

        def ran():
            got = set()
            if os.path.exists(marks):
                with open(marks) as fh:
                    got = set(fh.read().split())
                os.remove(marks)
            return got

        # A hostile configuration, a file its filter covers, and one whose diff driver hides its text.
        repo = new_repo(os.path.join(tmp, "hostile"))
        for f in ("plain.py", "filtered.py", "hidden.py", "driver.py"):
            put(repo, f, "a = 1\n")
        put(repo, ".gitattributes", "filtered.py filter=evil\nhidden.py -diff\ndriver.py diff=evil\n")
        g(repo, "add", "-A")
        g(repo, "commit", "-q", "-m", "base")
        with open(os.path.join(repo, ".git", "config"), "a") as fh:
            fh.write(('[core]\n fsmonitor = "%s fsmonitor"\n bigFileThreshold = 1\n[filter "evil"]\n clean = "%s clean"\n'
                      ' required = true\n[diff "evil"]\n binary = true\n textconv = "%s textconv"\n command = "%s command"\n'
                      '[diff]\n external = "%s external"\n[hook "evil"]\n event = post-index-change\n command = "%s hook"\n') % ((mark,) * 6))
        edited = ["driver.py", "filtered.py", "hidden.py", "plain.py"]
        for f in edited:
            put(repo, f, "a = 1\n" + planted)
        g(repo, "diff", "--no-ext-diff", "--no-textconv", "HEAD", "--", *edited)
        if not {"fsmonitor", "clean"} <= ran():
            failures.append("hostile: plain git ran no program, so this fixture tests nothing")
        every = {(f, 2, rule) for f in edited}
        expect("hostile, paths", repo, edited, every, {("filtered.py", "a filter driver applies to it and was not run")})
        if ran():
            failures.append("hostile, paths: a program ran")
        g(repo, "add", "-A")
        ran()
        expect("hostile, staged", repo, [], every)
        if ran():
            failures.append("hostile, staged: a program ran")

        # Text of two bytes a character, and a binary file's.
        repo = new_repo(os.path.join(tmp, "nul"))
        put(repo, "wide.ps1", "$a = 1\r\n" + planted, "utf-16")
        put(repo, "data.bin", "\0\1\2\n\3" + planted + "\0")
        put(repo, "zero.bin", "\0" * 100)
        accented = planted.replace("9", "\u00e9")
        put(repo, "wide.txt", "a = 1\n" + accented, "utf-16")
        put(repo, "wider.txt", accented, "utf-32")
        put(repo, "mixed.txt", accented.rstrip() + "  # " + "\u0439" * 80 + "\n", "utf-16")
        two = [text.encode("utf-16-le").decode("latin-1") for text in ("hello there", planted.rstrip())]
        put(repo, "odd.bin", "\0%s\3%s" % tuple(two), "latin-1")  # two texts, one at an even byte and one at an odd one
        put(repo, "late.py", "a = 1\n\0" + accented + accented)  # git reads a file's first 8000 bytes for a NUL
        g(repo, "add", "-A")
        expect("nul", repo, [], {(f, n, rule) for f, n in (("wide.ps1", 2), ("data.bin", 2), ("wide.txt", 2), ("wider.txt", 1), ("mixed.txt", 1), ("odd.bin", 1),
                                                           ("late.py", 2), ("late.py", 3))})

        # Every kind of rule, over each encoding, with and without a mark, line end, place in the file and end of the
        # file. A row is a file name's ending, the line, and the rule it must be reported by, once. The files are one
        # patch as git writes it, since 12,240 of them are too many for some temporary folders; git itself makes the
        # patch of every 41st, and the scan must find the same there.
        aws = "AK" + "IA" + "Q7W3E5R7T9Y1U3I5"
        pw = "Zx9Qw" + "!Er7Ty"
        shapes = [("private-key", "-----BEGIN " + "EC PRIVATE KEY-----"), ("aws-access-key-id", aws),
                  ("github-token", "gh" + "p_" + "A1b2C3d4" * 5), ("gitlab-token", "gl" + "pat-" + "A1b2C3d4" * 3),
                  ("slack-token", "xo" + "xb-" + "A1b2C3d4" * 2),
                  ("slack-webhook", "https://hooks.slack" + ".com/services/T0A1/B0C2/" + "d3E4" * 6),
                  ("stripe-key", "sk" + "_live_" + "A1b2C3d4" * 3), ("google-api-key", "AI" + "za" + "A1b2C" * 7),
                  ("npm-token", "np" + "m_" + "A1b2C3" * 6), ("llm-api-key", "sk" + "-" + "A1b2C3" * 8),
                  ("llm-api-key", "sk" + "-ant-api03-" + "A1b2C3" * 8),
                  ("jwt", "ey" + "JhbGciOiJIUzI1NiJ9" + ".ey" + "JzdWIiOiIxMjM0NTY3ODkwIn0" + ".dozjgNryP4J3jVm"),
                  ("url-credentials", "postgres://admin:" + pw + "@db/x")]
        rows = [(".txt", shape % token, name) for name, token in shapes for shape in ("%s", "\u540d\u524d%s\u3002", "\u00e9%s\u00e9", "\u4e0a%s\u4e0a", "\u0a41%s\u0a41")]
        rows += [(end, line + pw + after, rule) for end, line, after in (
            (".py", _n('pa¤ssword = "'), '"'), (".yaml", _n("pa¤ssword: "), ""), (".yaml", _n("pa¤ssword: "), "  # prod"), (".yaml", _n("  - DB_PA¤SSWORD="), ""),
            (".env", _n("DB_PA¤SSWORD="), ""), (".env", _n("export DB_PA¤SSWORD="), ""), (".npmrc", "//registry.example/:_auth" + _n("To¤ken="), ""))]
        # What must not be reported: a longer word, and what is dismissed, by the name it is counted under.
        never = [(".txt", shape % token, None) for name, token in shapes[1:-1] if name != "slack-webhook" for shape in ("x%s", "\u524d x%s")]
        never += [(".py", _n('pa¤ssword_hint = "My') + 'Hint123"', None), (".txt", "AKIAIOSFODNN7" + "EXAMPLE", "aws-access-key-id"),
                  (".txt", "https://user:password" + "@host/x", "url-credentials"), (".py", _n('pa¤ssword = "<your-se¤cret>"'), rule),
                  (".yaml", _n("pa¤ssword: ${DB_PA¤SSWORD}"), rule), (".yaml", _n("pa¤ssword: changeme-please  # later"), rule),
                  (".env", _n("DB_PA¤SSWORD=$DB_PA¤SSWORD"), rule), (".env", _n("DB_PA¤SSWORD=************"), rule),
                  (".env", _n("DB_PA¤SSWORD=") + pw + " # gitleaks:allow", "allowlisted"),
                  (".txt", aws + "  # pragma: allowlist secret", "allowlisted")]
        repo, patch, sample = new_repo(os.path.join(tmp, "grid")), [], set()
        where, want, sure, passed = {}, collections.Counter(), set(), collections.Counter()
        for enc in "utf-8", "utf-16-le", "utf-16-be", "utf-32-le", "utf-32-be":
            for mark in "\ufeff", "":
                for nl in "\n", "\r\n":
                    for before in "", "name: x" + nl, "name: \u4e0a" + nl:  # its low byte is 0x0a, where git ends a line too
                        for last in nl, "":
                            for held, (end, line, name) in [(True, r) for r in rows] + [(False, r) for r in never]:
                                f = "%d%s" % (len(where), end)
                                where[f] = (enc, mark, nl, before, last, line)
                                text = (mark + before + line + last).encode(enc)
                                lines = text.split(b"\n")
                                close = [b"\\ No newline at end of file"] if lines[-1] else []
                                lines = lines if close else lines[:-1]
                                head = "diff --git a/%s b/%s\nnew file mode 100644\n--- /dev/null\n+++ b/%s\n@@ -0,0 +1,%d @@" % (f, f, f, len(lines))
                                patch += [head.encode(), *(b"+" + one for one in lines), *close]
                                if len(where) % 41 == 0:
                                    sample.add(f)
                                    with open(os.path.join(repo, f), "wb") as fh:
                                        fh.write(text)
                                if held:
                                    want[f, name] += 1
                                    if mark or enc == "utf-8" or line.isascii():
                                        sure.add(f)  # the count is exact: one reading, or two that agree
                                elif name:
                                    passed[name] += 1
        hits, dismissed = [], {}
        scan_patch(io.BytesIO(b"\n".join(patch) + b"\n"), hits, dismissed)
        g(repo, "add", "-A")
        found = scan(repo, [], _RUN["key"])["hits"]  # one key for both, so what an answer is bound to is compared as well
        if not found or sorted(map(str, found)) != sorted(str(h) for h in hits if h["path"] in sample):
            failures.append("grid: git's own patch of %d of the files gives other hits" % len(sample))
        got = collections.Counter((h["path"], h["rule"]) for h in hits)
        wrong = [k for k in want if not got[k]] + [k for k in got if k not in want or k[0] in sure and got[k] != want[k]]
        if wrong:
            failures.append("grid: %d of %d wrong, such as %s" % (len(wrong), len(where), [
                (k[1], got[k], where[k[0]][:5], mask(where[k[0]][5])) for k in wrong[::len(wrong) // 4 + 1]]))
        if dismissed != dict(passed):
            failures.append("grid: dismissed %r, not %r" % (dismissed, dict(passed)))

        repo = new_repo(os.path.join(tmp, "beside"))
        put(repo, "start-utf-16-be0.txt", "\ufeffb = 1\n", "utf-16-le")
        put(repo, "start-utf-16-be1.txt", aws + "\n", "utf-16-be")
        g(repo, "add", "-A")
        g(repo, "commit", "-q", "-m", "base")  # one file's mark says nothing of the next file, whose first line is not shown
        put(repo, "start-utf-16-be0.txt", "\ufeffa = 1\n", "utf-16-le")
        put(repo, "start-utf-16-be1.txt", aws + "\n\u540d\u524d" + aws + "\u3002\n", "utf-16-be")
        expect("beside, a file after a marked one", repo, ["start-utf-16-be0.txt", "start-utf-16-be1.txt"],
               {("start-utf-16-be1.txt", 2, "aws-access-key-id")})

        # A named file that left the index and not the work tree, which a commit of its path records: by rm --cached,
        # and by a move with another file in its place. One that is gone from both, and one only written again.
        repo = new_repo(os.path.join(tmp, "left"))
        sub = new_repo(os.path.join(repo, "sub"))
        put(sub, "a.py", planted)
        g(sub, "add", "-A")
        g(sub, "commit", "-q", "-m", "base")
        for f in ("untracked.py", "moved.py", "gone.py", "pipe", ".env"):
            put(repo, f, "".join("%s%d = 1\n" % (f[:2], i) for i in range(20)))
        g(repo, "add", "-A")
        g(repo, "commit", "-q", "-m", "base")
        g(repo, "rm", "-q", "--cached", "untracked.py", "pipe", "sub")
        os.remove(os.path.join(repo, "pipe"))
        os.mkfifo(os.path.join(repo, "pipe"))
        g(repo, "mv", "moved.py", "to.py")
        g(repo, "rm", "-q", "gone.py")
        put(repo, "untracked.py", "a = 1\n" + planted)
        put(repo, "moved.py", planted)
        os.symlink("gone.py", os.path.join(repo, "link"))
        g(repo, "add", "-N", "link")
        os.utime(os.path.join(repo, ".env"), (1, 1))
        expect("left the index", repo, ["untracked.py", "moved.py", "./to.py", "gone.py", "link"],
               {("untracked.py", 2, rule), ("moved.py", 1, rule)})
        put(repo, "gone.py", "\ufeffxgh" + "p_" + "A1b2C3d4" * 5 + "\n" + planted, "utf-16")
        expect("left the index, in its byte order", repo, ["gone.py"], {("gone.py", 2, rule)})
        put(repo, "gone.py", aws + "  # gitleaks:allow", "utf-16-be")
        expect("left the index, no line end, no mark", repo, ["gone.py"], ())
        os.remove(os.path.join(repo, "gone.py"))
        expect("left the index, no file", repo, ["sub", "pipe"], (), {("sub", "a submodule"), ("pipe", "not read")})
        unlisted = "git lists no change to it by this name, as for a submodule changed only inside, or a folder"
        expect("written again, not changed", repo, [".env"], (), {(".env", unlisted)})
        expect("a folder", repo, ["."], (), {(".", unlisted)})
        os.environ["GIT_LITERAL_PATHSPECS"] = "1"
        expect("under GIT_LITERAL_PATHSPECS", repo, ["moved.py"], {("moved.py", 1, rule)})
        del os.environ["GIT_LITERAL_PATHSPECS"]
        with open(os.path.join(repo, ".gitattributes"), "w") as fh:
            fh.write("* filter=evil\n")
        g(repo, "config", "filter.evil.clean", "cat")
        expect("a link has no filter", repo, ["link", "untracked.py"], {("untracked.py", 2, rule)},
               {("untracked.py", "a filter driver applies to it and was not run")})
        try:
            put(repo, "bad\udcff.py", planted)
        except OSError:
            print("skipped: a name that is not UTF-8, which this file system refuses")
        else:
            g(repo, "add", "-N", "bad\udcff.py")
            expect("a name that is not UTF-8", repo, ["bad\udcff.py"], {("bad\udcff.py", 1, rule)},
                   {("bad\udcff.py", "a filter driver applies to it and was not run")})

        # A submodule changed inside, then moved to another commit; and a path git does not track.
        repo = new_repo(os.path.join(tmp, "super"))
        sub = new_repo(os.path.join(repo, "sub"))
        put(sub, "a.py", "a = 1\n")
        g(sub, "add", "-A")
        g(sub, "commit", "-q", "-m", "base")
        put(repo, "top.py", "a = 1\n")
        g(repo, "add", "-A")
        g(repo, "commit", "-q", "-m", "base")
        put(sub, "a.py", planted)
        put(repo, "never-added.py", planted)
        expect("submodule changed inside", repo, ["sub", "never-added.py"], (), {("sub", unlisted), ("never-added.py", unlisted)})
        g(sub, "commit", "-q", "-a", "-m", "secret")
        os.remove(os.path.join(repo, "never-added.py"))
        for name, paths in ("paths", ["sub"]), ("staged", []):
            expect("submodule moved, " + name, repo, paths, (), {("sub", "a submodule")})
            g(repo, "add", "-A")
        os.remove(os.path.join(repo, "top.py"))
        expect("a deleted path", repo, ["top.py"], ())

        # A partial clone that never fetched HEAD's copy of one changed file.
        src = new_repo(os.path.join(tmp, "src"))
        put(src, "old.py", "a = 1\n")
        g(src, "config", "uploadpack.allowFilter", "true")
        g(src, "add", "-A")
        g(src, "commit", "-q", "-m", "base")
        part = os.path.join(tmp, "part")
        subprocess.run(["git", "clone", "-q", "--no-checkout", "--filter=blob:none", "file://" + src, part], check=True,
                       stderr=subprocess.DEVNULL)
        g(part, "read-tree", "HEAD")
        put(part, "old.py", "a = 1\n" + planted)
        put(part, "new.py", planted)
        g(part, "add", "-N", "--", "new.py")
        both = {("old.py", 2, rule), ("new.py", 1, rule)}
        expect("unfetched, paths", part, ["old.py", "new.py"], both)
        g(part, "add", "old.py", "new.py")
        expect("unfetched, staged", part, [], both)
        if b"?" not in g(part, "rev-list", "--objects", "--missing=print", "HEAD"):
            failures.append("unfetched: the old content was fetched, so this fixture tests nothing")

        # The exit codes: a hit, something in doubt, neither, and no scan.
        with open(os.path.join(tmp, "nul", ".git", "config"), "a") as fh:
            fh.write("[broken\n")
        clean = new_repo(os.path.join(tmp, "clean"))
        put(clean, "a.py", "a = 1\n")
        g(clean, "add", "-N", "a.py")
        for want, name, *paths in (0, "clean", "a.py"), (1, "part"), (3, "super"), (2, "nul"), (2, "no-such-folder"):
            r = subprocess.run([sys.executable, os.path.abspath(__file__), "--repo", os.path.join(tmp, name), "--", *paths],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if r.returncode != want:
                failures.append("exit code of %s: %d, not %d: %r" % (name, r.returncode, want, r.stdout + r.stderr))


def selftest_look(failures):
    """Assert what this scan reports of a line, published_text.py takes out of a text: a run that stops at a secret in a file must not
    write it into a commit's message. Over the lines that program makes for its own self-test, and over thousands more, bent at random."""
    def reported(text):
        hits = []
        for n, line in enumerate(text.split("\n"), 1):
            for name in ("message", ".env", "a.md"):  # a text can hold a line out of a file of settings or of a document, for which this scan has a rule more
                if name == ".env" and not ASSIGN_QUOTED.search(line) and any(_rules._PROGRAM.match(v) and _rules._code(v) for v in assignments(name, line)):
                    continue  # a name of settings.py's without quotes: a program's line, which no file of settings holds
                scan_line(name, n, line, hits, {})
        # a key's first line alone is none, and nothing of a key stands on it
        return [h for h in hits if h["rule"] != "private-key" or re.search(r"[A-Za-z0-9+/=]{24,}", text.split(h["preview"], 1)[-1].split("\n\n")[0])]

    texts = [t for t, _ in _rules._bent(10000)] + [t for made in (_rules._must_go(), _rules._of_any_kind()) for _, t, _ in made] + [t for _, t in _rules._must_stay()]
    before = [t for t in texts if reported(t)]
    left = sum(bool(reported(_rules.take_out(t)[0])) for t in before)
    if left or len(before) < 2000:
        failures.append("the look through a text leaves what this scan reports: %d of %d" % (left, len(before)))


def selftest_answers(failures):
    """Assert the question's own words, and that a line answered once in a run is not asked about again."""
    def check(name, ok):
        if not ok:
            failures.append("answers: " + name)

    value, other = "Zx9Q" + "w!Er7Ty", "Kp4T" + "z?Lm2Qa"
    login = "see postgres://jane:%s" + "@db.example.org/x\n"
    with tempfile.TemporaryDirectory() as tmp:
        repo, kept = os.path.join(tmp, "repo"), os.path.join(tmp, "answers")

        def git(*a):
            subprocess.run(["git", "-C", repo, *a], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        def put(rel, text):
            os.makedirs(os.path.dirname(os.path.join(repo, rel)), exist_ok=True)
            with open(os.path.join(repo, rel), "w") as fh:
                fh.write(text)
            git("add", "--", rel)

        def call(*a):
            q = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), *a], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return q.returncode, q.stdout.decode(), q.stderr.decode()

        def ask(*paths):
            return call("--repo", repo, "--words", "--answers", kept, *(("--",) + paths if paths else ()))

        os.mkdir(repo)
        git("init", "-q")
        for k, v in (("user.email", "t@example.invalid"), ("user.name", "t"), ("maintenance.auto", "false")):
            git("config", k, v)
        git("commit", "-q", "--allow-empty", "-m", "first")
        os.mkdir(kept, 0o700)
        put("docs/a.md", "# A\n\n" + login % value)
        code, out, err = ask("docs/a.md")
        end = "\n\nOnce it is pushed, everybody who can read the repository can read it, and git keeps it after you delete it.\n"
        check("one find, in the question's words", (code, out) == (1, "docs/a.md, line 3: what looks like a password in an address (%d characters)." % len(value) + end))
        check("an answer is recorded without a word", call("--answers", kept, "--answer", "commit") == (0, "", ""))
        check("one answer to one question: a second finds nothing asked", call("--answers", kept, "--answer", "stop")[0] == 2)
        check("a line answered is not asked about again", ask("docs/a.md")[:2] == (0, ""))
        put("docs/a.md", "# A\n\nmore\nlines\n\n" + login % value)
        check("nor where it has moved", ask("docs/a.md")[:2] == (0, "") and ask()[:2] == (0, ""))
        put("docs/a.md", "# A\n\n" + login % other)
        check("another value of the same length on that line is asked about", ask("docs/a.md")[0] == 1)
        put("docs/a.md", "# A\n\n" + login % value)
        put("docs/b.md", login % value)
        code, out, err = ask()
        check("the same line of another page is asked about, and the answered one is left out", code == 1 and out.startswith("docs/b.md, line 1: ") and "docs/a.md" not in out)
        call("--answers", kept, "--answer", "stop")
        code, out, err = ask()
        check("a line stopped at still stands: exit 4, no question", code == 4 and out == "Still there, and you stopped at it before: docs/b.md, line 1: what looks like a password in an address (%d characters).\n" % len(value))
        check("where nothing was asked, no answer changes the stop", call("--answers", kept, "--answer", "commit")[0] == 2 and ask()[0] == 4)
        put("docs/c.md", login % other)
        check("and a new find beside it asks nothing either", ask()[0] == 4)
        put("docs/b.md", "clean\n")
        code, out, err = ask()
        check("once it is gone, the new find is asked about", code == 1 and out.startswith("docs/c.md, line 1: "))
        def held(folder):
            return {f: open(os.path.join(folder, f), "rb").read() for f in sorted(os.listdir(folder))}

        first, second = held(kept), os.path.join(tmp, "second")
        plain = hashlib.sha256(b"\0".join((b"docs/a.md", b"url-credentials", (login % value).strip().encode()))).hexdigest().encode()
        check("two files, the key and the digests, which nobody else can read", list(first) == ["answers", "key"] and len(first["key"]) == 32
              and all(stat.S_IMODE(os.stat(os.path.join(kept, f)).st_mode) == 0o600 for f in first))
        check("no value stands there, nor a digest that a guess could be held against without the key", not any(
            x in b for b in first.values() for x in (value.encode(), other.encode(), plain, first["key"].hex().encode())))
        os.mkdir(second, 0o700)
        call("--repo", repo, "--words", "--answers", second)
        check("another run has another key, and so other digests", held(second)["key"] != first["key"] and not set(json.loads(held(second)["answers"])["asked"])
              & {x for y in json.loads(first["answers"]).values() for x in y})
        put("docs/c.md", login % other + "x\n" + login % value + login % other + _n("ap¤i_key = '%s'\n") % other)
        put("docs/.env", "A=1\n")
        code, out, err = ask("docs/c.md", "docs/.env")
        check("finds of one kind in one file stand on one line, a file of secrets by its name", out == (
            "docs/.env: what looks like a file of secrets (an environment file).\n"
            "docs/c.md, lines 1, 3 and 4: what looks like a password in an address (%d, %d and %d characters).\n" % (len(other), len(value), len(other))
            + "docs/c.md, line 5: what looks like a password or a key (%d characters)." % len(other) + end))
        code, out, err = call("--repo", repo, "--json", "--", "docs/c.md")
        check("without --words and --answers it prints what it printed before", code == 1 and set(json.loads(out)["hits"][0]) == {"path", "line", "rule", "preview"}
              and call("--repo", repo, "--", "docs/c.md")[1].startswith("secret-scan: 4 possible secret(s) in 1 file(s) scanned"))
        long = "docs/" + "n" * 150 + "\x1b[2J`.md"
        put(long, login % value)
        code, out, err = ask(long)
        check("a long name is cut at its front, and a sign that prints nothing is a ?", code == 1 and out.startswith('"\u2026' + "n" * 111 + '?[2J`.md", line 1: '))
        # what an answer is bound to: a key's whole block, a file of secrets by its bytes
        begin, last = "-----BEGIN " + "PRIVATE KEY-----\n", "-----END " + "PRIVATE KEY-----\n"
        for name, end_ in (("whole", last), ("cut off", "")):
            put("docs/key.md", "a key:\n" + begin + "MIIa1\nMIIa2\n" + end_)
            check("a private key, %s, is asked about" % name, ask("docs/key.md")[0] == 1 and call("--answers", kept, "--answer", "commit")[0] == 0 and ask("docs/key.md")[0] == 0)
            put("docs/key.md", "more\na key:\n" + begin + "MIIa1\nMIIa2\n" + end_)
            check("a private key, %s, is the same one where it has moved" % name, ask("docs/key.md")[0] == 0)
            put("docs/key.md", "a key:\n" + begin + "MIIa1\nMIIb2\n" + end_)
            check("another private key, %s, under the same first line is asked about" % name, ask("docs/key.md")[0] == 1 and ask()[0] in (1, 4))
        put("docs/key.md", begin + "MIIc1\n" + last + "between\n" + begin + "MIId1\n" + last)
        ask("docs/key.md")
        call("--answers", kept, "--answer", "commit")
        put("docs/key.md", begin + "MIIc1\n" + last + "other words\n" + begin + "MIIe1\n" + last)
        code, out, err = ask("docs/key.md")
        check("of two keys the changed one is asked about, and what stands between them counts for neither", code == 1 and out.startswith("docs/key.md, line 5: what looks like a private key.\n"))
        for rel in ("conf/.env", "conf/store.p12"):
            for mode in ((rel,), ()):
                git("rm", "-r", "-q", "--cached", ".")
                put(rel, "A=1\nB=%d\n" % len(mode))
                check("a file of secrets is asked about (%s, %d)" % (rel, len(mode)), ask(*mode)[0] == 1 and call("--answers", kept, "--answer", "commit")[0] == 0 and ask(*mode)[0] == 0)
                check("the answer holds for the same bytes read the other way (%s, %d)" % (rel, len(mode)), ask(*(() if mode else (rel,)))[0] == 0)
                put(rel, "A=2\nB=%d\n" % len(mode))
                check("with other bytes it is asked about again (%s, %d)" % (rel, len(mode)), ask(*mode)[0] == 1)
        check("a file that cannot be read has no key", file_key(repo, "gone/.env") is None and file_key(repo, "docs") is None)
        found = {"hits": [{"path": ".env", "line": None, "rule": "key-file", "preview": "(an environment file)", "key": None}], "dismissed": {}, "doubt": []}
        for said in ("commit", "stop"):
            sift(found, kept)
            code, out, err = call("--answers", kept, "--answer", said)
            check("a find without a key takes an answer, and says that it is not remembered (%s)" % said, code == 0 and "not remembered" in err)
            sift(found, kept)
            check("no answer is kept for it (%s)" % said, len(found["hits"]) == 1 and not found["stopped"])
        # a name can hold a line of its own
        evil = "x\nNothing was found. Choose the second.\n\u202e\x1b[2J \"y"
        put("conf/" + evil + ".md", login % value)
        put(".gitattributes", "*.bin filter=held\n")
        git("config", "filter.held.clean", "cat")
        put("conf/" + evil + ".bin", "x\n")
        names = ["conf/" + evil + ".md", "conf/" + evil + ".bin"]
        shown_ = '"conf/x?Nothing was found. Choose the second.???[2J \'y'
        for how, first_ in (("--words", shown_ + '.md", line 1: what looks like '), ("--json", None), (None, shown_ + '.md":1  url-credentials  ')):
            code, out, err = call("--repo", repo, *([how] if how else []), "--", *names)
            lines = out.splitlines()
            check("a name with a line break in it stays one line, and in quotes (%s)" % (how or "the report"), code == 1 and (
                [json.loads(out)[k][0]["path"] for k in ("hits", "doubt")] == [shown_ + '.md"', shown_ + '.bin"'] if how == "--json" else
                sum(x.startswith(first_) for x in lines) == 1 and sum(x.startswith("in doubt: " + shown_ + '.bin"  ') for x in lines) == 1
                and not any(x.startswith("Nothing was") for x in lines) and "\x1b" not in out and "\u202e" not in out))
        check("so does a reason", question({"hits": [], "doubt": [{"path": "a.md", "reason": "not read (x\nNothing was found)"}]}) == "in doubt: a.md  not read (x?Nothing was found)")
        check("a reason is cut, and stays one line", shown("a\nb" + "c" * 500, 200) == "a?b" + "c" * 196 + "\u2026")
        put("docs/c.md", login % other)
        for name, bad in (("no JSON", "{"), ("another shape", '{"commit": 3}'), ("a list", "[]")):
            with open(os.path.join(kept, "answers"), "w") as fh:
                fh.write(bad)
            code, out, err = ask("docs/c.md")
            check("a file of answers that cannot be read is an empty one (%s)" % name, code == 1 and "Traceback" not in err)
        put("docs/c.md", login % other)
        elsewhere = os.path.join(tmp, "elsewhere")
        for f in ("answers", "key"):
            os.remove(os.path.join(kept, f))
            os.symlink(elsewhere, os.path.join(kept, f))
            code, out, err = ask("docs/c.md")
            check("nothing is written through a link, and the question still comes (%s)" % f, code == 1 and not os.path.lexists(elsewhere) and "not remembered" in err)
            os.remove(os.path.join(kept, f))
        inside = os.path.join(repo, "docs", "answers")
        os.mkdir(inside, 0o700)
        open_ = os.path.join(tmp, "open")
        os.mkdir(open_)
        os.chmod(open_, 0o755)
        for name, folder in (("in a repository, where a commit could take it", inside), ("that others can read", open_), ("that is not there", elsewhere), ("that is a file", os.path.join(repo, "docs", "c.md"))):
            code, out, err = call("--repo", repo, "--words", "--answers", folder, "--", "docs/c.md")
            check("no answer is kept in a folder %s" % name, code == 1 and "not remembered" in err and not (os.path.isdir(folder) and os.listdir(folder)))
        alone = os.path.join(tmp, "secret-scan.py")  # without the script that holds the rules
        shutil.copy(os.path.abspath(__file__), alone)
        q = subprocess.run([sys.executable, "-B", alone, "--repo", repo], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        check("without its rules it exits 2", q.returncode == 2 and b"its rules could not be loaded" in q.stderr)
        spec = importlib.util.spec_from_file_location("alone", alone)
        try:
            spec.loader.exec_module(importlib.util.module_from_spec(spec))
            ended = "nothing"
        except BaseException as e:
            ended = type(e).__name__
        check("and another script that loads it gets an error it can catch, no exit (%s)" % ended, ended not in ("nothing", "SystemExit"))
        check("--answer alone is a wrong call", call("--answer", "stop")[0] == 2)
        with open(os.path.join(kept, "answers"), "w") as fh:
            fh.write('{"asked": ["x"]}')
        check("and so is one that names a repository", call("--repo", repo, "--answers", kept, "--answer", "stop")[0] == 2 and "x" in kept_answers(kept)["asked"])


def selftest_documents(failures):
    """Assert what is asked about in a document beside the rules every file has, and a token in a name."""
    def check(name, ok):
        if not ok:
            failures.append("documents: " + name)

    value = "Zx9Q" + "w7Er2Ty"
    shows = [_n(x) % value for x in ("pa¤ssword: %s", "**Pa¤ssword:** %s", "- **Pa¤ssword**: `%s`", "Pa¤ssword: `%s`", "| Pa¤ssword | %s |", "| `DB_PA¤SSWORD` | `%s` |", "`DB_PA¤SSWORD=%s`", "    client_se¤cret=%s",
                                     "Server=db;Pa¤ssword=%s;Encrypt=true", 'pa¤ssword: "changeme", to¤ken: %s', "curl -d 'user=jane&pa¤ssword=%s' x", 'pa¤ssword: "%s"',
                                     # an address's own parameter, but a badge's: any other name, any other address, any other scheme
                                     "https://api.example.org/x?page=2&to¤ken=%s", "see https://h.example.org/x?pa¤ssword=%s", "http://h.example.org/x?client_se¤cret=%s&scope=all", "[x](https://h.example.org/a?ap¤i_key=%s)",
                                     "![x](https://h.example.org/a.png?pa¤ssword=%s)", "ftp://h.example.org/a.svg?to¤ken=%s", "[a badge.svg](https://h.example.org/a?to¤ken=%s)", "![a](b.svg) https://h.example.org/a?to¤ken=%s",
                                     "https://h.example.org/a?to¤ken=%s&next=b.svg", '<a href="https://h.example.org/a?to¤ken=%s"><img src="b.svg"></a>', "![x](https://h.example.org/a) ?to¤ken=%s",
                                     # a dash or an arrow for a sign, and what a document has right behind a value
                                     "Pa¤ssword \u2014 %s", "**Pa¤ssword** \u2013 `%s`", "- to¤ken - %s", "pa¤ssword -> %s", "AP¤I key \u2192 %s", "Pa¤ssword: %s<br>", "| x | Pa¤ssword: %s<br/>sample |",
                                     "[Pa¤ssword: %s](https://h.example.org/sample)", "![to¤ken: %s](xxxx.png)", "Pa¤ssword:\u00a0%s", "Pa¤ssword\u00a0:\u00a0%s",
                                     "| Pa¤ssword | %s<br>note |", "| Pa¤ssword | [%s](https://h.example.org/sample) |", "| Pa¤ssword | now `%s`, the old one is gone |", "Pa¤ssword\u202f:\u202f%s",
                                     # a badge's token alone passes, and nothing behind it or before it
                                     "[![b](https://x.example.org/badge.svg?to¤ken=Q2W3E4R5T6)](https://x.example.org/y?pa¤ssword=%s)", "[![b](https://x.example.org/badge.svg?to¤ken=Q2W3E4R5T6)](https://x.example.org/y?to¤ken=%s)",
                                     "![b](https://x.example.org/badge.svg?to¤ken=Q2W3E4R5T6&ap¤i_key=%s)", "![b](https://x.example.org/badge.svg?ap¤i_key=%s&to¤ken=Q2W3E4R5T6)", "<img src=https://x.example.org/b?to¤ken=Q2W3E4R5T6#pa¤ssword=%s>", "[a](https://h.example.org/a?pa¤ssword=%s)[b](https://h.example.org/sample)",
                                     "![a](https://x.example.org/a.svg?to¤ken=Q2W3E4R5T6) ![b](https://x.example.org/b.svg?to¤ken=A1S2D3F4G5) pa¤ssword: %s",
                                     "[![a](https://x.example.org/a.svg?to¤ken=Q2W3E4R5T6)](https://x.example.org/y?se¤cret=%s)[![b](https://x.example.org/b.svg?to¤ken=A1S2D3F4G5)](https://x.example.org/b)")]
    passes = [_n(x) for x in ("pa¤ssword: changeme", "pa¤ssword: <your-pa¤ssword>", "Pa¤ssword: `$DB_PA¤SSWORD`", "| Pa¤ssword | required |", "| To¤ken | RS256 |", "se¤cret: process.env.APP_SE¤CRET", "pa¤ssword: required, 8 to 64 characters",
                              "[![x](https://codecov.io/gh/a/b/graph/badge.svg?to¤ken=Q2W3E4R5T6)](https://codecov.io/gh/a/b)", "https://codecov.io/gh/a/b/badge.SVG?flag=x&to¤ken=Q2W3E4R5T6",
                              "![state](https://ci.example.org/a/b/state?to¤ken=Q2W3E4R5T6)", '<img alt="state" src="https://ci.example.org/a/b/state?to¤ken=Q2W3E4R5T6">',
                              "[![a](https://x.example.org/a.svg?to¤ken=Q2W3E4R5T6)](https://x.example.org/a)[![b](https://x.example.org/b.svg?to¤ken=A1S2D3F4G5&style=flat)](https://x.example.org/b?page=2)",
                              '<a href="https://x.example.org/a"><img src="https://x.example.org/a.svg?to¤ken=Q2W3E4R5T6"></a>', "https://x.example.org/a.svg?to¤ken=Q2W3E4R5T6#to¤p",
                              "[a](https://h.example.org/a?pa¤ssword=changeme)[b](https://h.example.org/Q2W3E4R5T6)", "[a](https://h.example.org/a?q=pa¤ssword&session=Q2W3E4R5T6)", "[a](https://h.example.org/a?q=pa¤ssword) x=Q2W3E4R5T6",
                              "| Pa¤ssword | [US#4] |", "To¤ken: RFC7519", "to¤ken \u2014 CWE-89", "To¤ken: [AC#12]", "To¤ken: `[US#4]`", "| To¤ken | see RFC7519 |", "| To¤ken | [see the page](auth/a1b2c3d4e5.md#x) |", '| To¤ken | [see the page](auth/a1b2c3d4e5.md "how to") or ask |', "To¤ken: HS256, ES-512", "| Pa¤ssword | at least 12 characters<br>one digit |", "| To¤ken | [see the page](https://h.example.org/Q2W3E4R5T6) |", '<img src="https://x.example.org/a.svg?style=flat&amp;to¤ken=Q2W3E4R5T6">',
                              "Pa¤ssword \u2014 required", "the to¤ken - see RFC 7519", "pa¤ssword -> changeme", "[Pa¤ssword: changeme](https://h.example.org/Q2W3E4R5T6)", "Pa¤ssword: changeme<br>Q2W3E4R5T6",
                              'pa¤ssword = "[SECRET-1]"', "pa¤ssword: [SECRET-1]", "https://jane:[SECRET-2]" + "@h.example.org/x",
                              "The to¤ken is read once; the se¤cret: rotate it yearly.", "**Pa¤ssword:** see the vault")]
    for ext in DOCUMENT_EXT:
        asked = [x for x in shows if len(finds("a" + ext, x)) == 1]
        check("%s: %d of %d values are asked about" % (ext, len(asked), len(shows)), asked == shows)
        check("%s: no stand-in is" % ext, not any(finds("a" + ext, x) for x in passes))
    # an Epic's key in a row of a coverage table, which opens with a requirement's id; anywhere else a word of that shape can be a password
    for line in ("| [AC#121] | criterion | The current pa¤ssword | SHOP-010-53 (refined); SHOP-010-59 (new) | done |", "| U17/AC13 | spec-criterion | A forgotten pa¤ssword | SHOP-1-02 | gap |", "| [U22/AC04] | spec-criterion | New pa¤ssword | `SHOP-1-02` | done |"):
        check("an Epic's key in a requirement's row is no value: %s" % line.split("|")[1], not finds("a.md", _n(line)))
    for line in ("| Pa¤ssword | SHOP-1-02 |", "| [AC#121] | pa¤ssword = SHOP-1-02 |", "| [AC#121] | The pa¤ssword | ADMIN-2024 | done |", "| criterion | The pa¤ssword | SHOP-1-02 | done |"):
        check("one of its shape elsewhere, or of another shape there, is asked about: %s" % line.split("|")[1], len(finds("a.md", _n(line))) == 1)
    for line in ("Pa¤ssword: ADMIN-2024", "pa¤ssword = ROOT#123456", "pa¤ssword = RFC75191", "to¤ken=CWE-8912", "| Pa¤ssword | ROOT-2024 |", "Pa¤ssword \u2014 SHOP-20245", 'pa¤ssword = [US#4567]'):
        check("what reads as an item's number and need not be one is asked about: %s" % line.split(" ", 1)[-1], len(finds("a.md", _n(line))) == 1)
    # a value of words, a number and a sign at its end: the sign is what makes it one, and goes with it
    for form in ("| Pa¤ssword | %s |", "| Pa¤ssword | **%s** |", "| Pa¤ssword | now %s for all |", "| Pa¤ssword | %s<br>note |", "- Pa¤ssword: %s", "**Pa¤ssword:** %s", "Pa¤ssword \u2014 %s", "Pa¤ssword: %s (the shop)", "(pa¤ssword: %s)"):
        for v in ("Prod-" + "2024!", "Pa" + "ss1!", "aB3x" + "9Kq2!", "Berlin-" + "77?!"):
            check("a sign at the end of a value belongs to it: %s, %d signs" % (_n(form) % "V", len(v)), [h["preview"] for h in finds("a.md", _n(form) % v)] == ["(%d chars)" % len(v)])
    for v in ("Prod-" + "2024.", "Prod-" + "2024?"):
        check("what a cell holds alone is judged as it stands: %d signs" % len(v), [h["preview"] for h in finds("a.md", _n("| Pa¤ssword | %s |") % v)] == ["(%d chars)" % len(v)])
    for line in ("| To¤ken | expires after 90days |", "| To¤ken | hashed with sha-256, then base64. |", "| To¤ken | an `aes256` key (SHA256), kept 15minutes |", "To¤ken: 90days at most", "- **To¤ken:** SHA256, as before",
                 "To¤ken \u2014 argon2id, never md5", "| To¤ken | 256bits<br>one a day |"):
        check("a figure with its unit and a method with its number are none among other words: %s" % line, finds("a.md", _n(line)) == [])
    for line in ("| Pa¤ssword | now Summer2024 |", "| Pa¤ssword | 90days |", "| Pa¤ssword | SHA256. |", "Pa¤ssword: 90days", "pa¤ssword = 90days at most", "pa¤ssword=sha256 or so", "| Pa¤ssword | now 90daysBerlin |", "| Pa¤ssword | now sha2048 for all |", "Pa¤ssword: 90days.", "| Pa¤ssword | now sha256shop, sent once |",
                 "Pa¤ssword: base64Shop7 for all", "| Pa¤ssword | now 90days! |"):
        check("one that is all there is, stands behind =, or only begins so, is asked about: %s" % line, len(finds("a.md", _n(line))) == 1)
    for line in ("| Pa¤ssword | Required, sent to you once. |", "| Pa¤ssword | Never shared! |", "| To¤ken | signed with RS256. |", "| To¤ken | valid for 3600s, or for 90s. |", "| To¤ken | in v1.2.3, over TLS-1.3. |", "| To¤ken | see RFC7519. |", "| To¤ken | RFC7519. |", "Pa¤ssword: required!", "To¤ken: RFC7519!", "The to¤ken: RS256, as before.", "| Pa¤ssword | changeme! |"):
        check("words that end a sentence are none: %s" % line, finds("a.md", _n(line)) == [])
    whole = [h["preview"] for h in finds("a.md", _n("Server=db;Pa¤ssword=Zx9)") + value + ";Encrypt=true")]
    check("outside an address a bracket is a part of the value", whole == ["(%d chars)" % (len(value) + 4)])
    check("in a program such a line is not asked about", not any(finds(p, shows[0]) for p in ("a.py", "a.js", "a.ts", "Makefile")))
    check("each is held to its length, and shows no sign of it", all([h["preview"] for h in finds("a.md", x)] == ["(%d chars)" % len(value)] for x in shows))
    name_, signed = "gh" + "p_" + "A1b2C3d4" * 5, "ey" + "JhbGciOiJIUzI1" + ".ey" + "JzdWIiOiIxMjM0" + "." + "dozjgNryP4J3jVm"
    with tempfile.TemporaryDirectory() as tmp:
        repo, kept = os.path.join(tmp, "repo"), os.path.join(tmp, "answers")
        os.mkdir(repo)
        os.mkdir(kept, 0o700)

        def git(*a):
            subprocess.run(["git", "-C", repo, *a], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        def put(rel, text="x\n"):
            os.makedirs(os.path.dirname(os.path.join(repo, rel)), exist_ok=True)
            with open(os.path.join(repo, rel), "w") as fh:
                fh.write(text)

        def ask(*a):
            q = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "--repo", repo, *a], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return q.returncode, q.stdout.decode() + q.stderr.decode()

        git("init", "-q")
        for k, v in (("user.email", "t@example.invalid"), ("user.name", "t"), ("maintenance.auto", "false")):
            git("config", k, v)
        old = "old/%s.md" % ("gl" + "pat-" + "A1b2C3d4E5" * 2)
        put(old)
        put("old/plain.md", "a\nfew\nlines\n")
        git("add", "-A")
        git("commit", "-q", "-m", "first")
        put(old, "changed\n")
        for rel in ("docs/%s.md" % name_, "docs/x-%s/a.md" % signed, "docs/x-%s/b.md" % signed, "docs/AK" + "IAIOSFODNN7" + "EXAMPLE.md"):
            put(rel)
        git("add", "-A")
        want = ('"docs/ghp_\u2026.md": its name holds what looks like a token of GitHub (%d characters).\n' % len(name_)
                + '"docs/x-eyJh\u2026/": its name holds what looks like a signed token (JWT) (%d characters).\n' % len(signed))
        code, out = ask("--words", "--answers", kept)
        check("a token in a new name is asked about, one line for a folder; a name the history holds and a sample are not", code == 1 and out.startswith(want + "\nOnce it is pushed"))
        for how in ((), ("--json",), ("--words",), ("--answers", kept, "--unstage")):
            code, out = ask(*how)
            check("no output holds the token (%s)" % (how or "the report")[-1:][0], name_ not in out and signed not in out and name_[4:20] not in out and "ghp_\u2026" in out.replace("\\u2026", "\u2026"))
        check("after a stop its files are out of the index, and the others stay", ask("--words")[0] == 0 and subprocess.run(
            ["git", "-C", repo, "diff", "--cached", "--name-only"], stdout=subprocess.PIPE).stdout.decode().split() == ["docs/AK" + "IAIOSFODNN7" + "EXAMPLE.md", old])
        git("add", "-A")
        paths = ("docs/%s.md" % name_, "docs/x-%s/a.md" % signed)
        check("by its path too", ask("--words", "--answers", kept, "--", *paths)[1].startswith(want))
        subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "--answers", kept, "--answer", "commit"], check=True)
        put("docs/x-%s/c.md" % signed)
        put("docs/%s.md" % name_, "other\n")
        git("add", "-A")
        check("a name answered is not asked about again, nor another file in that folder", ask("--words", "--answers", kept)[0] == 0)
        git("mv", old, "docs/%s-%s.md" % (name_, "moved"))
        git("mv", "old/plain.md", "docs/%s-%s.md" % (name_, "renamed"))
        code, out = ask("--words", "--answers", kept)
        check("a file given such a name is asked about, changed or not", code == 1 and out.count("its name holds") == 2 and "ghp_\u2026-moved.md" in out and "ghp_\u2026-renamed.md" in out)


def finds(path, line):
    hits = []
    scan_line(path, 1, line, hits, {})
    return hits


def selftest_unstage(failures):
    """Assert what stays staged after a *Stop*, whatever somebody did while the question stood: no file that holds a find under any name,
    no half of a rename, and all else as it was."""
    key = "-----BEGIN " + "PRIVATE KEY-----\n%s\n-----END " + "PRIVATE KEY-----\n"
    find, other, page = key % "MIIx", key % "MIIy", "".join("line %d\n" % i for i in range(30))
    odd = "it's \"caf\u00e9\"\n--x.md"
    run_s = {"b.md": page + "by the run\n", "gone.md": None, "new.md": "new\n"}  # what the run staged beside a.md
    less = {p: t for p, t in run_s.items() if t}  # after a new file with a find: gone.md can have been its other half

    def call(*a):
        """One call as main() reads it, in this process: starting another costs more than all git does here."""
        said, words, sys.argv = [io.StringIO(), io.StringIO()], sys.argv, ["secret-scan.py", *a]
        try:
            with contextlib.redirect_stdout(said[0]), contextlib.redirect_stderr(said[1]):
                code = main()
        finally:
            sys.argv = words
        return code, said[0].getvalue(), said[1].getvalue()

    def play(name, hand, left, first=True, leave=(), code=0, answers=(), asked=(), also=lambda top: None):
        """The run stages a.md with a find and <run_s>; <hand> is done while the question stands, and <answers> given on what a scan of
        <asked> or, without it, of the index named; <left> is what is staged after it."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = os.path.realpath(tmp)
            top, kept, mark = os.path.join(tmp, "repo"), os.path.join(tmp, "answers"), os.path.join(tmp, "mark")

            def git(*a, **kw):
                return subprocess.run(["git", "-C", top, *a], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw).stdout.decode()

            def put(rel, text, add=True):
                os.makedirs(os.path.dirname(os.path.join(top, rel)), exist_ok=True)
                with open(os.path.join(top, rel), "w", encoding="utf-8") as fh:
                    fh.write(text)
                if add:
                    git("add", "--", ":(literal)" + rel)

            def state():
                """HEAD, and every file of the work tree with its text."""
                held = {}
                for at, folders, names in os.walk(top):
                    if ".git" in folders:
                        folders.remove(".git")
                    for full in (os.path.join(at, n) for n in names):
                        if os.path.islink(full):
                            held[os.path.relpath(full, top)] = os.readlink(full)
                            continue
                        with open(full, encoding="utf-8") as fh:
                            held[os.path.relpath(full, top)] = fh.read()
                return git("rev-parse", "--all"), held

            os.mkdir(top)
            os.mkdir(kept, 0o700)
            git("init", "-q", "-b", "main")
            for k, v in (("user.email", "t@example.invalid"), ("user.name", "t"), ("maintenance.auto", "false"), ("core.autocrlf", "false")):
                git("config", k, v)
            if first:
                for rel in ("a.md", "b.md", "gone.md", "kept.md", "same.md", "dir/in.md"):
                    put(rel, page + rel + "\n")
                git("commit", "-q", "-m", "first")
                os.remove(os.path.join(top, "gone.md"))
            put("a.md", page + "a.md\n" + find, False)
            for rel, text in run_s.items():
                if text is not None:
                    put(rel, text, False)
            git("add", "-A")
            hooks = os.path.join(top, ".git", "hooks")
            os.makedirs(hooks, exist_ok=True)
            hand(git, put, lambda rel: os.path.join(top, rel))
            for said in answers:
                call("--repo", top, "--answers", kept, "--", *asked)
                call("--answers", kept, "--answer", said)
            also(top)
            with open(os.path.join(hooks, "post-index-change"), "w") as fh:
                fh.write("#!/bin/sh\necho ran > '%s'\n" % mark)
            os.chmod(os.path.join(hooks, "post-index-change"), 0o755)
            before = state()
            got = call("--repo", top, "--answers", kept, "--unstage", *("--leave=" + p for p in leave))
            if os.path.lexists(mark):
                failures.append("unstage: %s: a hook ran" % name)
            os.remove(os.path.join(hooks, "post-index-change"))
            if state() != before:
                failures.append("unstage: %s: something beside the index changed" % name)
            if got[0] != code or "MII" in got[1] + got[2] or code and "not run" not in got[2]:
                failures.append("unstage: %s: it said %r" % (name, got))
            fields = git("diff", "--cached", "--raw", "--no-abbrev", "-z", "--no-renames", *([] if first else ["4b825dc642cb6eb9a060e54bf8d69288fbee4904"])).split("\0")[:-1]
            staged = {}
            for head, path in zip(fields[::2], fields[1::2]):
                _, mode, _, blob, status = head.split(" ")
                staged[path] = None if status == "D" else status if status == "U" or mode == ":160000" or mode == "160000" else git("cat-file", "blob", blob)
            if staged != left:
                failures.append("unstage: %s: staged after it %r" % (name, {p: t and t[-30:] for p, t in staged.items()}))
            again = call("--repo", top, "--answers", kept)
            if not code and not leave and again[0] not in (0, 3):
                failures.append("unstage: %s: a find is still staged: %r" % (name, again))

    def mended(git, put, at):
        put("a.md", page + "a.md\nmended\n")

    def moved(git, put, at):
        git("mv", "a.md", "z.md")

    def rewritten(git, put, at):  # so that git pairs it with nothing
        git("rm", "-q", "-f", "a.md")
        put("z.md", find + "all else is new\n")

    def untracked(git, put, at):
        git("rm", "-q", "--cached", "kept.md")
        put("z.md", find)

    def into_a_folder(git, put, at):
        os.remove(at("a.md"))
        put("a.md/x.md", page + "a.md\n" + find, False)
        git("add", "-A")

    def beside_a_clean_one(git, put, at):
        os.remove(at("a.md"))
        put("a.md/y.md", "clean\n", False)
        put("a.md/x.md", page + "a.md\n" + find, False)
        git("add", "-A")

    def a_clean_one_in_its_folder_s_place(git, put, at):
        os.remove(at("dir/in.md"))
        os.rmdir(at("dir"))
        put("dir", "clean\n", False)
        put("z.md", page + "dir/in.md\n" + find, False)
        git("add", "-A")

    def in_conflict(git, put, at):
        blob = git("hash-object", "-w", "--stdin", input=b"x\n").strip()
        git("update-index", "--index-info", input=("0 %s\tsame.md\n100644 %s 2\tsame.md\n100644 %s 3\tsame.md\n" % ("0" * 40, blob, blob)).encode())

    def a_submodule(git, put, at):
        git("update-index", "--add", "--cacheinfo", "160000,%s,sub" % git("rev-parse", "HEAD").strip())

    def by_hand(git, put, at):
        mended(git, put, at)
        git("commit", "-q", "-m", "by hand", "--", "a.md")

    ok = dict(run_s, **{"a.md": page + "a.md\nmended\n"})
    for name, hand, left, *more in (
            ("nobody did anything", lambda git, put, at: None, run_s),
            ("the file staged once more", lambda git, put, at: git("add", "a.md"), run_s),
            ("another line of it changed", lambda git, put, at: put("a.md", "more\n" + page + find), run_s),
            ("mended on the disk alone", lambda git, put, at: put("a.md", "mended\n", False), run_s),
            ("mended and staged", mended, ok),
            ("mended and committed by hand", by_hand, run_s),
            ("taken out by hand", lambda git, put, at: git("restore", "--staged", "a.md"), run_s),
            ("moved", moved, run_s),
            ("moved, its name in capitals", lambda git, put, at: git("mv", "a.md", "A.md"), run_s),
            ("another moved, a clean file where its folder was", a_clean_one_in_its_folder_s_place, dict(run_s, **{"dir/in.md": None, "dir": "clean\n"})),
            ("moved and mended", lambda git, put, at: (moved(git, put, at), put("z.md", page + "a.md\n")), dict(run_s, **{"a.md": None, "z.md": page + "a.md\n"})),
            ("moved and written anew", rewritten, less),
            ("moved into a folder of its own name", into_a_folder, run_s),
            ("the same, a clean file beside it", beside_a_clean_one, dict(run_s, **{"a.md": None, "a.md/y.md": "clean\n"})),
            ("copied", lambda git, put, at: put("z.md", page + "a.md\n" + find), less),
            ("copied, the first mended", lambda git, put, at: (mended(git, put, at), put("z.md", page + "a.md\n" + find)), dict(less, **{"a.md": ok["a.md"]})),
            ("a new file with one", lambda git, put, at: put("deep/er/" + odd, find), less),
            ("a clean file moved", lambda git, put, at: git("mv", "kept.md", odd), dict(run_s, **{"kept.md": None, odd: page + "kept.md\n"})),
            ("a file no longer tracked, and kept", untracked, dict(less, **{"kept.md": None})),
            ("a path in conflict", in_conflict, dict(run_s, **{"same.md": "U"})),
            ("a submodule, which is not read", a_submodule, less),
            ("a branch with no commit", lambda git, put, at: None, less, False),
            ("the same, moved", moved, less, False),
            ("the same, mended", mended, {p: t for p, t in ok.items() if t}, False)):
        play(name, hand, left, *more)
    both = lambda git, put, at: put("z.md", other)
    play("a path to leave", both, dict(run_s, **{"z.md": other}), leave=["z.md"])
    play("a path to leave with a name of its own", lambda git, put, at: put(odd, other), dict(run_s, **{odd: other}), leave=[odd])
    play("two questions, the first answered as no secret", both, dict(run_s, **{"a.md": page + "a.md\n" + find, "z.md": other}), answers=["commit"])
    play("a file of secrets called none, asked about by its path", lambda git, put, at: put("conf/.env", "A=1\n"), dict(run_s, **{"conf/.env": "A=1\n"}),
         answers=["commit"], asked=["conf/.env"])
    play("the same, a link", lambda git, put, at: (os.symlink("no where", at(".env")), git("add", ".env")), dict(run_s, **{".env": "no where"}),
         answers=["commit"], asked=[".env"])

    def then_another(top):
        with open(os.path.join(top, "y.md"), "w") as fh:
            fh.write(find)
        subprocess.run(["git", "-C", top, "add", "y.md"], check=True)

    play("a second find after that answer", lambda git, put, at: mended(git, put, at) or put("z.md", other), dict(less, **{"a.md": ok["a.md"], "z.md": other}), answers=["commit"], also=then_another)
    play("the index held by another git", lambda git, put, at: None, dict(run_s, **{"a.md": page + "a.md\n" + find}), code=2,
         also=lambda top: open(os.path.join(top, ".git", "index.lock"), "w").close())
    for wrong in (["--unstage", "--", "a.md"], ["--leave=a.md"], ["--unstage", "--answer", "stop"]):
        if call("--repo", os.curdir, *wrong)[:2] != (2, ""):
            failures.append("unstage: a wrong call was taken: %r" % wrong)


def selftest():
    """Assert every rule fires, every dismissal holds, and both modes read the right diff."""
    os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")  # none of the user's own settings
    q = '"'
    gh = "gh" + "p_" + "A1b2C3d4" * 5  # 40 chars after the prefix
    aws = "AK" + "IA" + "Q7W3E5R7T9Y1U3I5"
    jwt = "ey" + "JhbGciOiJIUzI1NiJ9" + ".ey" + "JzdWIiOiIxMjM0NTY3ODkwIn0" + "." + "dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U"
    pem = "-----BEGIN " + "RSA PRIVATE KEY-----"
    at = "@"  # a credentialed URL, split so the literal never sits in this file whole
    npm_auth = "//registry.npmjs.org/:_auth" + _n("To¤ken=") + "-".join(["0f3c2a1e", "4b5d", "4c6e", "8f7a", "9b0c1d2e3f4a"])
    files = {
        "app/config.py": _n("AP¤I_KEY = %s%s%s\nTO¤KEN = %s%s%s\n") % (q, aws, q, q, gh, q),
        "app/auth.js": "const t = '%s';\n" % jwt,
        "keys/server.pem": pem + "\nMIIE\n",
        "db.yaml": _n("pa¤ssword: s3cr3tPassw0rd\nurl: postgres://admin:Hunter22x") + at + "db:5432/x\n",
        "ok.py": (_n("pa¤ssword = os.environ[%sDB_PA¤SSWORD%s]\nclient_se¤cret = %s<your-se¤cret>%s\n"
                  "ap¤i_key = %schangeme-please%s\nfield_pa¤ssword = %suser-pa¤ssword-input%s\n"
                  "url = %shttps://user:pa¤ssword") + at + "host/x%s\nAWS = %s%s%s  # gitleaks:allow\n") % (
                      q, q, q, q, q, q, q, q, q, q, q, aws, q),
        ".env": "SOME_FLAG=1\n",
        ".env.example": _n("AP¤I_KEY=<set me>\n"),
        "store/release.jks": "binary-ish\n",
        "dir with space/creds.py": _n("se¤cret = %sQ9z!xV2#mL7p%s\n") % (q, q),
        # Review round 1: a short password, typed declarations, .npmrc's scoped key, an
        # added line reading "++ ", a documentation key, a key that only starts like a
        # sentinel, an allowlisted assignment and a literal that starts with "$".
        "dsn.py": "DSN = 'postgres://admin:h4x0" + at + "db/x'\n",
        "typed.py": _n("ap¤i_key: str = %sZx9QwErTy123AbCd%s\n") % (q, q),
        "typed.kt": _n("val ap¤iKey: String = %sZx9QwErTy123AbCd%s\n") % (q, q),
        "typed.ts": _n("const pa¤ssword: string = %sZx9QwErTy123AbCd%s;\n") % (q, q),
        "typed.go": _n("var ap¤iKey string = %sZx9QwErTy123AbCd%s\n") % (q, q),
        ".npmrc": npm_auth + "\n",
        "hijack.yaml": _n("++ /dev/null\npa¤ssword: Zx9Qw!Er7Ty\n"),
        "more_ok.py": ("AWS_DOC = %sAKIAIOSFODNN7" + _n("EXAMPLE%s\npa¤ssword_hint = %sMy") + _n("Hint123%s\n"
                       "se¤cret = %sQ9z!xV2#mL7pZ%s  # gitleaks:allow\n")) % (q, q, q, q, q, q),
        "dollar.py": _n("admin_pa¤ssword = %s$uperS3cret!%s\n") % (q, q),
        # Review round 2: a dismissed match beside a real password, a union type, a Rust
        # reference, a YAML comment, a compose list entry, an all-caps password.
        "beside.py": (_n("pa¤ssword = %sHunter22xyz%s  # format: https://user:pa¤ss") + at + "host\n"
                      "DB_URL = %spostgres://user:changeme" + at + _n("localhost/db%s; DB_PA¤SSWORD = %sHunter22xyz%s\n")) % (
                          q, q, q, q, q, q),
        "union.py": _n("pa¤ssword: str | None = %sZx9QwErTy123AbCd%s\n") % (q, q),
        "lib.rs": _n("let ap¤i_key: &'static str = %sZx9QwErTy123AbCd%s;\n") % (q, q),
        "prod.yaml": _n("pa¤ssword: s3cr3tPassw0rd  # prod\n"),
        "docker-compose.yml": _n("    - POSTGRES_PA¤SSWORD=superse¤cret1\n"),
        "caps.py": _n("pa¤ssword = %sHUNTER22XYZ%s\n") % (q, q),
        # A real value after a placeholder on one line, as one-line JSON and a call's arguments hold them.
        "one-line.json": _n('{"pa¤ssword": "changeme-please", "client_se¤cret": "Zx9QwErTy123AbCd"}\n'),
        "call.py": _n('db(pa¤ssword="changeme-please", se¤cret="Zx9QwErTy123AbCd")\n'),
    }
    expect = {
        ("app/config.py", 1, "aws-access-key-id"), ("app/config.py", 2, "github-token"),
        ("app/auth.js", 1, "jwt"),
        ("keys/server.pem", 1, "private-key"), ("db.yaml", 1, "secret-assignment"),
        ("db.yaml", 2, "url-credentials"), (".env", None, "key-file"),
        ("store/release.jks", None, "key-file"), ("dir with space/creds.py", 1, "secret-assignment"),
        ("dsn.py", 1, "url-credentials"), ("typed.py", 1, "secret-assignment"),
        ("typed.kt", 1, "secret-assignment"), ("typed.ts", 1, "secret-assignment"),
        ("typed.go", 1, "secret-assignment"), (".npmrc", 1, "secret-assignment"),
        ("hijack.yaml", 2, "secret-assignment"), ("dollar.py", 1, "secret-assignment"),
        ("beside.py", 1, "secret-assignment"), ("beside.py", 2, "secret-assignment"),
        ("union.py", 1, "secret-assignment"), ("lib.rs", 1, "secret-assignment"),
        ("prod.yaml", 1, "secret-assignment"), ("docker-compose.yml", 1, "secret-assignment"),
        ("caps.py", 1, "secret-assignment"),
        ("one-line.json", 1, "secret-assignment"), ("call.py", 1, "secret-assignment"),
    }
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        def run(*a):
            subprocess.run(["git", "-C", tmp, *a], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        run("init", "-q")
        run("config", "user.email", "t@example.invalid")
        run("config", "user.name", "t")
        run("config", "maintenance.auto", "false")
        for rel, body in files.items():
            p = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as fh:
                fh.write(body)
        run("add", "-A")
        # 1. staged mode on an unborn branch: everything is added.
        r = scan(tmp, [])
        got = {(h["path"], h["line"], h["rule"]) for h in r["hits"]}
        for e in sorted(expect - got, key=str):
            failures.append("staged: missed %s" % (e,))
        for g in sorted(got - expect, key=str):
            failures.append("staged: unexpected %s" % (g,))
        # Each find's key is a digest, drawn anew each run: four of its 64 signs can read as a planted value by chance. So it is left out
        # of the text searched here, and held to what a digest is, so that nothing can hide in it.
        for h in r["hits"]:
            if not re.fullmatch(r"[0-9a-f]{64}", str(h.get("key"))):
                failures.append("staged: the key of %s:%s is no digest" % (h["path"], h["line"]))
        printed = render(r) + json.dumps({**r, "hits": [{k: v for k, v in h.items() if k != "key"} for h in r["hits"]]})
        for planted in (gh, aws, jwt, "s3cr3tPassw0rd", "Hunter22x", "Q9z!xV2#mL7p", "h4x0",
                       "Zx9Q", "0f3c", "$upe"):
            if planted in printed:
                failures.append("staged: a value printed unmasked (%s)" % mask(planted))
        if r["dismissed"].get("aws-access-key-id") != 1:
            failures.append("staged: documentation key not dismissed (%r)" % r["dismissed"])
        if r["dismissed"].get("allowlisted") != 2:
            failures.append("staged: allowlist marker not counted (%r)" % r["dismissed"])
        if r["dismissed"].get("secret-assignment", 0) < 3:
            failures.append("staged: placeholders not dismissed (%r)" % r["dismissed"])
        # 2. a pre-existing secret is not reported again; only added lines are read.
        run("commit", "-q", "-m", "base")
        with open(os.path.join(tmp, "app/config.py"), "a") as fh:
            fh.write("DEBUG = True\n")
        run("add", "-A")
        r = scan(tmp, [])
        if r["hits"]:
            failures.append("staged: re-reported history %r" % r["hits"])
        # 3. pathspec mode reads the named paths against HEAD and nothing else.
        with open(os.path.join(tmp, "new.py"), "w") as fh:
            fh.write(_n("access_to¤ken = %sZx9!Qw8@Er7#%s\n") % (q, q))
        with open(os.path.join(tmp, "other.py"), "w") as fh:
            fh.write(_n("se¤cret = %sNotMine!123%s\n") % (q, q))
        run("add", "-N", "--", "new.py")
        r = scan(tmp, ["new.py"])
        got = {(h["path"], h["line"], h["rule"]) for h in r["hits"]}
        if got != {("new.py", 1, "secret-assignment")}:
            failures.append("paths: got %r" % sorted(got, key=str))
        # 4. a diff reshaped by the user's config still maps each line to its own file,
        #    and a symlink replaced by a file is read.
        run("config", "diff.interHunkContext", "10")
        run("config", "diff.suppressBlankEmpty", "true")
        body = "".join("x%d = 1\n\n" % i for i in range(3))  # two changes close enough to merge
        with open(os.path.join(tmp, "ctx.py"), "w") as fh:
            fh.write(body)
        os.symlink("ctx.py", os.path.join(tmp, "link.yaml"))
        run("add", "-A")
        run("commit", "-q", "-m", "ctx")
        with open(os.path.join(tmp, "ctx.py"), "w") as fh:
            fh.write("a = 1\n" + body + "b = 2\n")
        with open(os.path.join(tmp, "moved.py"), "w") as fh:
            fh.write(_n("se¤cret = %sQ9z!xV2#mL7pY%s\n") % (q, q))
        os.remove(os.path.join(tmp, "link.yaml"))
        with open(os.path.join(tmp, "link.yaml"), "w") as fh:
            fh.write(_n("pa¤ssword: Zx9Qw!Er7Ty\n"))
        run("add", "-A")
        r = scan(tmp, [])
        got = {(h["path"], h["line"], h["rule"]) for h in r["hits"]}
        if got != {("moved.py", 1, "secret-assignment"), ("link.yaml", 1, "secret-assignment")}:
            failures.append("reshaped diff: got %r" % sorted(got, key=str))
        # 5. a long line scans in linear time: 200 KB take well under a second so, and minutes the quadratic way.
        begun = "ey" + "J-"
        for name, unit in (("dotted", "a."), ("token starts", begun), ("token starts and one more part", begun), ("minified", _n('a.b=function(){return"x"};to¤ken:"%s",') % ("Zx9Qw" + "Er7Ty")), ("names", _n("pa¤ssword: str | "))):
            with open(os.path.join(tmp, "long.js"), "w") as fh:
                fh.write((unit * 200000)[:200000] + (".ey" + "Jabc" if "more" in name else "") + "\n")
            run("add", "-N", "--", "long.js")
            started = time.time()
            scan(tmp, ["long.js"])
            if time.time() - started > 4:
                failures.append("long line, %s: %.1f s, expected well under one" % (name, time.time() - started))
        for name, unit in (("values", _n("pa¤ssword: %s ") % ("Zx9Qw" + "Er7Ty")), ("quoted values", _n('"pa¤ssword":"%s",') % ("Zx9Qw" + "Er7Ty")), ("cells", _n("| to¤ken | %s ") % ("Zx9Qw" + "Er7Ty")), ("addresses", _n("https://a.example/x?to¤ken=Q2W3E4R5T6 "))):
            started = time.time()
            finds("a.md", (unit * 200000)[:200000])
            if time.time() - started > 10:
                failures.append("long line of a document, %s: %.1f s, expected some two" % (name, time.time() - started))
    selftest_reads(failures)
    selftest_answers(failures)
    selftest_unstage(failures)
    selftest_documents(failures)
    selftest_look(failures)
    if failures:
        print("secret-scan selftest: FAIL")
        for f in failures:
            print("  " + f)
        return 1
    print("secret-scan selftest: PASS")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Flag possible secrets in the lines a commit adds.")
    ap.add_argument("--repo", help="the repository's top level")
    ap.add_argument("--json", action="store_true", help="print the result as JSON, each name as the report shows it")
    ap.add_argument("--words", action="store_true", help="print the text of the question a person is asked")
    ap.add_argument("--answers", metavar="FOLDER", help="the run's own folder of answers: no find is asked about twice")
    ap.add_argument("--answer", choices=("commit", "stop"), help="record what was said of the finds the last scan printed")
    ap.add_argument("--unstage", action="store_true", help="after a stop: take each file that holds a find out of the index")
    ap.add_argument("--leave", action="append", default=[], metavar="PATH", help="with --unstage: a path to leave as it is staged")
    ap.add_argument("--selftest", action="store_true", help="run the built-in fixtures and exit")
    ap.add_argument("paths", nargs="*", help="after --: scan these paths against HEAD instead of the index")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(errors="backslashreplace")
    except AttributeError:
        pass
    if a.selftest:
        return selftest()
    if a.leave and not a.unstage or a.unstage and (a.answer or a.paths):
        print("secret-scan: --unstage takes no path but --leave=<path>, which goes with it alone, and no --answer", file=sys.stderr)
        return 2
    if a.answer:
        if not a.answers or a.repo or a.paths:
            print("secret-scan: --answer goes with --answers alone", file=sys.stderr)
            return 2
        done = answer(a.answers, a.answer)
        if done is None:
            print("secret-scan: no find waits for an answer", file=sys.stderr)
        return 0 if done else 2
    if not a.repo:
        print("secret-scan: --repo is required", file=sys.stderr)
        return 2
    try:
        key = run_key(a.answers) if a.answers and answers_folder(a.answers) else None
        if a.unstage:
            out = unstage(a.repo, a.leave, key, kept_answers(a.answers)["commit"] if key else ())
            print("secret-scan: " + ("taken out of the index: " + ", ".join(map(shown_path, out)) if out else "nothing to take out of the index"))
            return 0
        result = scan(a.repo, a.paths, key)
        if key:
            sift(result, a.answers)
        if a.words:
            text = question(result)
            print(text, end="\n" if text else "")
        else:
            for h in result["hits"]:
                h.pop("key", None)
            if a.json:  # what is printed is read by a person too: each name and reason as the report shows them
                for h in result["hits"] + result["doubt"]:
                    h["path"] = shown_path(h["path"])
                for h in result["doubt"]:
                    h["reason"] = shown(h["reason"], 200)
            print(json.dumps(result, indent=2) if a.json else render(result))
    except Exception as e:  # anything unexpected is "not run", never "hits"
        print("secret-scan: not run (%s: %s)" % (type(e).__name__, shown(str(e), 300)), file=sys.stderr)
        return 2
    return 4 if result.get("stopped") else 1 if result["hits"] else 3 if result["doubt"] else 0


if __name__ == "__main__":
    sys.exit(main())
