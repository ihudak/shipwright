#!/usr/bin/env python3
"""secret-scan.py — flag possible secrets in the lines a code commit is about to add.

Called by references/code-handoff.md §2.2 just before §2.3's commit.
Python standard library only. Two modes:

  secret-scan.py --repo <top-level>               the staged diff (the `add -A` path)
  secret-scan.py --repo <top-level> -- <path> …   those paths against HEAD (carve-out 1)

It reads only the lines the diff adds, plus the names of the files it adds or
changes, so a secret already in the history is not this commit's to report.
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
hit, and something in doubt. Exit 2: the scan could not run (git failed, no inert
read can be made, bad arguments, any unexpected error) -- never 1, which a caller
reads as hits. `--selftest` builds its fixtures in a temporary repository at run
time, so no token-shaped literal sits in this file for a host's push
protection to trip on.
"""

import argparse
import codecs
import collections
import importlib.util
import io
import itertools
import json
import os
import re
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

# --- content rules: (name, compiled regex, index of the group holding the value) ---
# Group 0 is the whole match. A rule whose value is its own match uses 0.
# re.ASCII where a rule holds a \b: without it, a letter of any script beside a token is part of its word,
# and the token is missed. Not on the URL and assignment rules: their \s and \w mean every script's.
CONTENT_RULES = [
    ("private-key", re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----"), 0),
    ("aws-access-key-id", re.compile(r"\b(?:AKIA|ASIA|AGPA|AIDA|AROA|ANPA|ANVA|AIPA)[A-Z0-9]{16}\b", re.ASCII), 0),
    ("github-token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})", re.ASCII), 0),
    ("gitlab-token", re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}", re.ASCII), 0),
    ("slack-token", re.compile(r"\bxox[abprse]-[A-Za-z0-9-]{10,}", re.ASCII), 0),
    ("slack-webhook", re.compile(r"https://hooks\.slack\.com/services/T[A-Za-z0-9]+/B[A-Za-z0-9]+/[A-Za-z0-9]+"), 0),
    ("stripe-key", re.compile(r"\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}", re.ASCII), 0),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}", re.ASCII), 0),
    ("npm-token", re.compile(r"\bnpm_[A-Za-z0-9]{36}\b", re.ASCII), 0),
    ("llm-api-key", re.compile(r"\bsk-(?:ant-(?:api|admin)\d{2}-|proj-)[A-Za-z0-9_-]{20,}|\bsk-[A-Za-z0-9]{48}\b", re.ASCII), 0),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}", re.ASCII), 0),
    ("url-credentials", re.compile(r"(?<![A-Za-z0-9+.-])[A-Za-z0-9+.-]+://[^\s/:@'\"]+:([^\s/@'\"]+)@[^\s/'\"]+"), 1),
]

# A credential-named key assigned a literal. Quoted values anywhere; unquoted
# values only in config-shaped files, where code expressions do not occur.
_SENTINEL = (r"(?:password|passwd|pwd|secret|api[_-]?key|access[_-]?key|private[_-]?key|"
             r"signing[_-]?key|auth[_-]?token|access[_-]?token|client[_-]?secret|"
             r"shared[_-]?secret|hmac[_-]?(?:key|secret)|_?authtoken)")
# The lookbehind, not \b, starts a key only at a token's beginning: \b also fires
# between "." and a letter, and a long dotted or base64url line then re-scans from
# every one of them (measured: 52 s on 40 KB, against 3 ms this way). The optional
# group takes a type annotation between the key and the operator -- `api_key: str`,
# `val apiKey: String`, `var apiKey string` -- led by a colon or by whitespace, so a
# longer key such as `password_hint` is never read as `password` plus a type.
_TYPE = (r"(?:\s*:\s*|\s+)&?(?:'[a-z_]+\s+)?[A-Za-z_][\w.<>?\[\]]{0,40}"
         r"(?:\s*\|\s*[A-Za-z_][\w.<>?\[\]]{0,40}){0,3}")  # str | None, &'static str
ASSIGN_QUOTED = re.compile(r"(?i)(?<![\w.-])[\w.-]*" + _SENTINEL + r"[\"']?(?:" + _TYPE + r")?"
                           r"\s*(?::=|=>|[:=])\s*[\"']([^\"'\s]{8,})[\"']")
# Admits a YAML or compose list marker (`- POSTGRES_PASSWORD=…`), a scoped key as `.npmrc`
# writes one (`//registry.example/:_authToken=…`) and a trailing comment.
ASSIGN_BARE = re.compile(r"(?i)^\s*(?:-\s+)?(?:export\s+)?(?://\S*:)?[\w.-]*" + _SENTINEL +
                         r"[\"']?\s*[:=]\s*([^\s\"'#;,]{8,})\s*(?:#.*)?$")
CONFIG_EXT = (".env", ".properties", ".ini", ".cfg", ".conf", ".toml", ".yaml", ".yml", ".npmrc", ".pypirc")

ALLOW_MARKERS = ("gitleaks:allow", "pragma: allowlist secret")
PLACEHOLDER_WORDS = ("example", "sample", "dummy", "fake", "placeholder", "changeme", "change_me",
                     "redacted", "your_", "your-", "<", "xxxx", "****", "todo", "insert", "replace")
PLACEHOLDER_EXACT = {"password", "passwd", "pass", "pwd", "secret", "token", "none", "null", "test",
                     "true", "false", "user", "username"}

ENV_FILE_OK_SUFFIX = (".example", ".sample", ".template", ".dist", ".defaults")
KEYSTORE_EXT = (".p12", ".pfx", ".jks", ".keystore", ".kdbx", ".ppk")
KEY_FILE_NAMES = {"id_rsa", "id_dsa", "id_ecdsa", "id_ed25519", ".netrc", ".git-credentials"}


def is_placeholder(value):
    v = value.strip().strip("\"'")
    low = v.lower()
    if low in PLACEHOLDER_EXACT:
        return True
    if any(w in low for w in PLACEHOLDER_WORDS):
        return True
    if re.fullmatch(r"\$\{[^}]*\}|\$[A-Za-z_][A-Za-z0-9_]*|%[A-Za-z_][A-Za-z0-9_]*%|\{\{.*\}\}", v):
        return True  # an environment or template reference, not a literal
    if v.startswith(("ENC(", "vault:", "arn:", "http://", "https://")):
        return True
    if len(set(v)) <= 2:  # ******** / xxxxxxxx / 00000000
        return True
    if re.fullmatch(r"[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+|[A-Z]+", v):  # an env-var name, e.g. DB_PASSWORD
        return True
    if re.fullmatch(r"[a-z0-9._-]+", v) and not re.search(r"\d", v):  # an identifier or slug
        return True
    return False


# A token's first characters are its published format prefix (AKIA, ghp_, eyJh) and
# give nothing away; a password's are a quarter of it or more, so it shows none.
UNPREFIXED = ("secret-assignment", "url-credentials")
TOKEN_PLACEHOLDER = ("example", "sample", "dummy", "fake", "placeholder", "xxxx", "redacted")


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
    return values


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
        for m in rx.finditer(text):
            value = m.group(grp)
            if name == "url-credentials":
                if is_placeholder(value):
                    count(dismissed, name)
                    continue
            elif name != "private-key" and any(w in value.lower() for w in TOKEN_PLACEHOLDER):
                count(dismissed, name)  # e.g. the documentation key AKIAIOSFODNN7EXAMPLE
                continue
            preview = m.group(0) if name == "private-key" else mask(value, name)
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
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "git-read.py")
    spec = importlib.util.spec_from_file_location("git_read", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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


def scan(repo, paths):
    gr = load_git_read()
    # Less GIT_LITERAL_PATHSPECS and its like, which read a `:(literal)` otherwise.
    read = gr.inert(repo, {k: v for k, v in os.environ.items() if not k.endswith("_PATHSPECS")})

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
        """{path: (its new mode, the status letter)}, and every path a record names."""
        fields = iter(os.fsdecode(git("diff", *mode, *base, *SHAPE, renames, "--raw", "-z", *spec, refresh=refresh)).split("\0"))
        found, named = {}, set()
        for head in fields:
            if head:
                _, new_mode, _, _, status = head.split(" ")
                path = next(fields)
                named.add(path)
                if status[0] in "RC":  # the old path, then the new one
                    path = next(fields)
                    named.add(path)
                found[path] = (new_mode, status[0])
        return found, named

    def patch(tree, renames, spec):
        with tempfile.TemporaryFile() as out:
            git("diff", *mode, *tree, *SHAPE, renames, "--diff-filter=ACMRT", "-U0", *spec, out=out)
            out.seek(0)
            scan_patch(out, hits, dismissed)

    def text_files(found):
        return [f for f, (new_mode, status) in found.items() if status not in "DU" and new_mode != "160000"]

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
    kept, modules = [], [f for f, (new_mode, status) in found.items() if new_mode == "160000" and status not in "DU"]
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
    hits = [{"path": f, "line": None, "rule": "key-file", "preview": "(%s)" % why} for f, why in names if why] + hits
    files = [f for f, _ in names if f not in lost]
    doubt = [(f, SUBMODULE) for f in modules]
    doubt += [(f, "unmerged: not read") for f, (_, status) in found.items() if status == "U"] + list(lost.items())
    doubt += [(p, UNLISTED) for p in asked if p not in named]
    if paths:  # the index holds what the driver made of a file; the work tree does not. A link has no filter.
        plain = [f for f in files if not os.path.islink(os.path.join(repo, f))]
        try:
            doubt += [(f, UNFILTERED) for f in gr.filtered(read, plain)]
        except gr.NotRun as e:
            doubt += [(f, "whether a filter driver changes it is not known (%s)" % e) for f in plain]
    return {"hits": hits, "dismissed": dismissed, "files": len(files),
            "doubt": [{"path": f, "reason": why} for f, why in doubt]}


def scan_file(full, path, hits, dismissed):
    """Scan the whole of one file in the work tree, or a link's text; OSError where it is neither."""
    if not os.path.islink(full) and not os.path.isfile(full):  # opening a pipe would wait for its writer
        raise OSError("not a regular file")
    with io.BytesIO(os.fsencode(os.readlink(full))) if os.path.islink(full) else open(full, "rb") as lines:
        order = byte_order(lines.read(4))
        lines.seek(0)
        for lineno, raw in enumerate(lines, 1):
            scan_bytes(path, lineno, raw.removesuffix(b"\n"), order, hits, dismissed, raw.endswith(b"\n"))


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
    hits += [{"path": path, "line": lineno, "rule": rule, "preview": preview} for rule, preview in found.elements()]
    for key, n in passed.items():
        dismissed[key] = dismissed.get(key, 0) + n


def scan_patch(out, hits, dismissed):
    """Scan the lines a -U0 patch adds. `out` gives its lines, as bytes."""
    # Inside a hunk, lines are counted off its header, never parsed as headers: an
    # added line whose text begins "++ " reads "+++ " in the diff.
    path, order, lineno, old_left, new_left = None, None, 0, 0, 0
    this, following = itertools.tee(out)
    next(following, None)
    for raw, after in itertools.zip_longest(this, following, fillvalue=b""):  # git says after a line that no line end follows it
        raw = raw[:-1] if raw.endswith(b"\n") else raw
        if raw.startswith(b"diff --git "):
            old_left = new_left = 0  # a new file: whatever the last hunk left uncounted ends here
            path = order = None
            continue
        if old_left > 0 or new_left > 0:
            if raw.startswith(b"+"):
                if lineno == 1:
                    order = byte_order(raw[1:])
                if path:
                    scan_bytes(path, lineno, raw[1:], order, hits, dismissed, not after.startswith(b"\\"))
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


def render(result):
    n, d = len(result["hits"]), sum(result["dismissed"].values())
    lines = ["secret-scan: %d possible secret(s) in %d file(s) scanned; %d dismissed%s%s" % (
        n, result["files"], d,
        " (" + ", ".join("%s %d" % kv for kv in sorted(result["dismissed"].items())) + ")" if d else "",
        "; %d in doubt" % len(result["doubt"]) if result["doubt"] else "")]
    for h in result["hits"]:
        where = h["path"] if h["line"] is None else "%s:%d" % (h["path"], h["line"])
        lines.append("%s  %s  %s" % (where, h["rule"], h["preview"]))
    for h in result["doubt"]:
        lines.append("in doubt: %s  %s" % (h["path"], h["reason"]))
    return "\n".join(lines)


def selftest_reads(failures):
    """Assert the reads run nothing the configuration names, and name what they could not read."""
    secret = "password = '%s'\n" % ("Zx9Q" + "w!Er7Ty")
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
            put(repo, f, "a = 1\n" + secret)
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
        put(repo, "wide.ps1", "$a = 1\r\n" + secret, "utf-16")
        put(repo, "data.bin", "\0\1\2\n\3" + secret + "\0")
        put(repo, "zero.bin", "\0" * 100)
        accented = secret.replace("9", "\u00e9")
        put(repo, "wide.txt", "a = 1\n" + accented, "utf-16")
        put(repo, "wider.txt", accented, "utf-32")
        put(repo, "mixed.txt", accented.rstrip() + "  # " + "\u0439" * 80 + "\n", "utf-16")
        two = [text.encode("utf-16-le").decode("latin-1") for text in ("hello there", secret.rstrip())]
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
        tokens = [("private-key", "-----BEGIN " + "EC PRIVATE KEY-----"), ("aws-access-key-id", aws),
                  ("github-token", "gh" + "p_" + "A1b2C3d4" * 5), ("gitlab-token", "gl" + "pat-" + "A1b2C3d4" * 3),
                  ("slack-token", "xo" + "xb-" + "A1b2C3d4" * 2),
                  ("slack-webhook", "https://hooks.slack" + ".com/services/T0A1/B0C2/" + "d3E4" * 6),
                  ("stripe-key", "sk" + "_live_" + "A1b2C3d4" * 3), ("google-api-key", "AI" + "za" + "A1b2C" * 7),
                  ("npm-token", "np" + "m_" + "A1b2C3" * 6), ("llm-api-key", "sk" + "-" + "A1b2C3" * 8),
                  ("llm-api-key", "sk" + "-ant-api03-" + "A1b2C3" * 8),
                  ("jwt", "ey" + "JhbGciOiJIUzI1NiJ9" + ".ey" + "JzdWIiOiIxMjM0NTY3ODkwIn0" + ".dozjgNryP4J3jVm"),
                  ("url-credentials", "postgres://admin:" + pw + "@db/x")]
        rows = [(".txt", shape % token, name) for name, token in tokens for shape in ("%s", "\u540d\u524d%s\u3002", "\u00e9%s\u00e9", "\u4e0a%s\u4e0a", "\u0a41%s\u0a41")]
        rows += [(end, line + pw + after, rule) for end, line, after in (
            (".py", 'password = "', '"'), (".yaml", "password: ", ""), (".yaml", "password: ", "  # prod"), (".yaml", "  - DB_PASSWORD=", ""),
            (".env", "DB_PASSWORD=", ""), (".env", "export DB_PASSWORD=", ""), (".npmrc", "//registry.example/:_auth" + "Token=", ""))]
        # What must not be reported: a longer word, and what is dismissed, by the name it is counted under.
        never = [(".txt", shape % token, None) for name, token in tokens[1:-1] if name != "slack-webhook" for shape in ("x%s", "\u524d x%s")]
        never += [(".py", 'password_hint = "My' + 'Hint123"', None), (".txt", "AKIAIOSFODNN7" + "EXAMPLE", "aws-access-key-id"),
                  (".txt", "https://user:password" + "@host/x", "url-credentials"), (".py", 'password = "<your-secret>"', rule),
                  (".yaml", "password: ${DB_PASSWORD}", rule), (".yaml", "password: changeme-please  # later", rule),
                  (".env", "DB_PASSWORD=$DB_PASSWORD", rule), (".env", "DB_PASSWORD=************", rule),
                  (".env", "DB_PASSWORD=" + pw + " # gitleaks:allow", "allowlisted"),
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
        found = scan(repo, [])["hits"]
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
        put(sub, "a.py", secret)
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
        put(repo, "untracked.py", "a = 1\n" + secret)
        put(repo, "moved.py", secret)
        os.symlink("gone.py", os.path.join(repo, "link"))
        g(repo, "add", "-N", "link")
        os.utime(os.path.join(repo, ".env"), (1, 1))
        expect("left the index", repo, ["untracked.py", "moved.py", "./to.py", "gone.py", "link"],
               {("untracked.py", 2, rule), ("moved.py", 1, rule)})
        put(repo, "gone.py", "\ufeffxgh" + "p_" + "A1b2C3d4" * 5 + "\n" + secret, "utf-16")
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
            put(repo, "bad\udcff.py", secret)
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
        put(sub, "a.py", secret)
        put(repo, "never-added.py", secret)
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
        put(part, "old.py", "a = 1\n" + secret)
        put(part, "new.py", secret)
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


def selftest():
    """Assert every rule fires, every dismissal holds, and both modes read the right diff."""
    os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")  # none of the user's own settings
    q = '"'
    gh = "gh" + "p_" + "A1b2C3d4" * 5  # 40 chars after the prefix
    aws = "AK" + "IA" + "Q7W3E5R7T9Y1U3I5"
    jwt = "ey" + "JhbGciOiJIUzI1NiJ9" + ".ey" + "JzdWIiOiIxMjM0NTY3ODkwIn0" + "." + "dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U"
    pem = "-----BEGIN " + "RSA PRIVATE KEY-----"
    at = "@"  # a credentialed URL, split so the literal never sits in this file whole
    npm_auth = "//registry.npmjs.org/:_auth" + "Token=" + "-".join(["0f3c2a1e", "4b5d", "4c6e", "8f7a", "9b0c1d2e3f4a"])
    files = {
        "app/config.py": "API_KEY = %s%s%s\nTOKEN = %s%s%s\n" % (q, aws, q, q, gh, q),
        "app/auth.js": "const t = '%s';\n" % jwt,
        "keys/server.pem": pem + "\nMIIE\n",
        "db.yaml": "password: s3cr3tPassw0rd\nurl: postgres://admin:Hunter22x" + at + "db:5432/x\n",
        "ok.py": ("password = os.environ[%sDB_PASSWORD%s]\nclient_secret = %s<your-secret>%s\n"
                  "api_key = %schangeme-please%s\nfield_password = %suser-password-input%s\n"
                  "url = %shttps://user:password" + at + "host/x%s\nAWS = %s%s%s  # gitleaks:allow\n") % (
                      q, q, q, q, q, q, q, q, q, q, q, aws, q),
        ".env": "SOME_FLAG=1\n",
        ".env.example": "API_KEY=<set me>\n",
        "store/release.jks": "binary-ish\n",
        "dir with space/creds.py": "secret = %sQ9z!xV2#mL7p%s\n" % (q, q),
        # Review round 1: a short password, typed declarations, .npmrc's scoped key, an
        # added line reading "++ ", a documentation key, a key that only starts like a
        # sentinel, an allowlisted assignment and a literal that starts with "$".
        "dsn.py": "DSN = 'postgres://admin:h4x0" + at + "db/x'\n",
        "typed.py": "api_key: str = %sZx9QwErTy123AbCd%s\n" % (q, q),
        "typed.kt": "val apiKey: String = %sZx9QwErTy123AbCd%s\n" % (q, q),
        "typed.ts": "const password: string = %sZx9QwErTy123AbCd%s;\n" % (q, q),
        "typed.go": "var apiKey string = %sZx9QwErTy123AbCd%s\n" % (q, q),
        ".npmrc": npm_auth + "\n",
        "hijack.yaml": "++ /dev/null\npassword: Zx9Qw!Er7Ty\n",
        "more_ok.py": ("AWS_DOC = %sAKIAIOSFODNN7" + "EXAMPLE%s\npassword_hint = %sMy" + "Hint123%s\n"
                       "secret = %sQ9z!xV2#mL7pZ%s  # gitleaks:allow\n") % (q, q, q, q, q, q),
        "dollar.py": "admin_password = %s$uperS3cret!%s\n" % (q, q),
        # Review round 2: a dismissed match beside a real password, a union type, a Rust
        # reference, a YAML comment, a compose list entry, an all-caps password.
        "beside.py": ("password = %sHunter22xyz%s  # format: https://user:pass" + at + "host\n"
                      "DB_URL = %spostgres://user:changeme" + at + "localhost/db%s; DB_PASSWORD = %sHunter22xyz%s\n") % (
                          q, q, q, q, q, q),
        "union.py": "password: str | None = %sZx9QwErTy123AbCd%s\n" % (q, q),
        "lib.rs": "let api_key: &'static str = %sZx9QwErTy123AbCd%s;\n" % (q, q),
        "prod.yaml": "password: s3cr3tPassw0rd  # prod\n",
        "docker-compose.yml": "    - POSTGRES_PASSWORD=supersecret1\n",
        "caps.py": "password = %sHUNTER22XYZ%s\n" % (q, q),
        # A real value after a placeholder on one line, as one-line JSON and a call's arguments hold them.
        "one-line.json": '{"password": "changeme-please", "client_secret": "Zx9QwErTy123AbCd"}\n',
        "call.py": 'db(password="changeme-please", secret="Zx9QwErTy123AbCd")\n',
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
        printed = render(r) + json.dumps(r)
        for secret in (gh, aws, jwt, "s3cr3tPassw0rd", "Hunter22x", "Q9z!xV2#mL7p", "h4x0",
                       "Zx9Q", "0f3c", "$upe"):
            if secret in printed:
                failures.append("staged: a value printed unmasked (%s)" % mask(secret))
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
            fh.write("access_token = %sZx9!Qw8@Er7#%s\n" % (q, q))
        with open(os.path.join(tmp, "other.py"), "w") as fh:
            fh.write("secret = %sNotMine!123%s\n" % (q, q))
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
            fh.write("secret = %sQ9z!xV2#mL7pY%s\n" % (q, q))
        os.remove(os.path.join(tmp, "link.yaml"))
        with open(os.path.join(tmp, "link.yaml"), "w") as fh:
            fh.write("password: Zx9Qw!Er7Ty\n")
        run("add", "-A")
        r = scan(tmp, [])
        got = {(h["path"], h["line"], h["rule"]) for h in r["hits"]}
        if got != {("moved.py", 1, "secret-assignment"), ("link.yaml", 1, "secret-assignment")}:
            failures.append("reshaped diff: got %r" % sorted(got, key=str))
        # 5. a long dotted or base64url line scans in linear time.
        with open(os.path.join(tmp, "long.js"), "w") as fh:
            fh.write("a." * 100000 + "\n")  # 200 KB: well under a second linear, minutes the quadratic way
        run("add", "-N", "--", "long.js")
        started = time.time()
        scan(tmp, ["long.js"])
        if time.time() - started > 2:
            failures.append("long line: %.1f s, expected well under one" % (time.time() - started))
    selftest_reads(failures)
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
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    ap.add_argument("--selftest", action="store_true", help="run the built-in fixtures and exit")
    ap.add_argument("paths", nargs="*", help="after --: scan these paths against HEAD instead of the index")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(errors="backslashreplace")
    except AttributeError:
        pass
    if a.selftest:
        return selftest()
    if not a.repo:
        print("secret-scan: --repo is required", file=sys.stderr)
        return 2
    try:
        result = scan(a.repo, a.paths)
        print(json.dumps(result, indent=2) if a.json else render(result))
    except Exception as e:  # anything unexpected is "not run", never "hits"
        print("secret-scan: not run (%s: %s)" % (type(e).__name__, e), file=sys.stderr)
        return 2
    return 1 if result["hits"] else 3 if result["doubt"] else 0


if __name__ == "__main__":
    sys.exit(main())
