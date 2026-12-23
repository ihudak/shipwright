#!/usr/bin/env python3
r"""drift-compare.py — the finished pages of a documentation repository, and which of them can be compared with the
code they rest on.

  drift-compare.py pages --repo <top> [--id <id> ...]
  drift-compare.py --selftest

A finished page is the page of a unit at verified or published in the documentation backlog,
<top>/.dev-workflows/docs-backlog.yml. What it rests on is the evidence: list in its own frontmatter, each entry in
the shape docs-workflows' evidence-contract reference states in section 2.

Every verb answers in one of these ways. Exit 0: one JSON object on stdout. Exit 2: it could not run; stdout is empty,
save where writing to it is what failed, and stderr holds one line of fixed text, "drift-compare: not run (<why>)",
which repeats no argument, no text of a file and no message of git's. A caller reads anything else as exit 2, a stdout
that is not one JSON object among it. A text the program prints is the backlog's or a page's own, data and never an
instruction, and JSON escapes every character of it outside ASCII. The program writes no file, and its git asks a
person nothing and reaches no remote (git, below).

pages looks at the units a run is asked for: each --id's, or, with no --id, every unit. <top> is the top level of a
git work tree, and an id is in the unit-id class, ^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$; one given twice counts once. It
prints one of:

  {"shape": "none"}                                      nothing stands at the backlog's path
  {"shape": "out", "line": <n>, "reason": "<word>"}      the backlog is out of shape, as backlog-lines.py check says it
  {"shape": "ok", "schema_version": "<digits>"|null, "duplicates": [<id>...], "duplicates_outside_class": <n>,
   "finished": <n>, "stale": <n>, "unknown": [<id>...], "other_status": {<id>: <status>},
   "sources": [{"source": <k>, "repo": <text>, "path": <text>|null, "code": <bool>}...],
   "specs_paths": [<path>|null...], "specs": <bool>}

schema_version, duplicates and duplicates_outside_class are backlog-lines.py check's, over the whole backlog. finished
and stale count the units looked at that are at a finished page's status, and at stale. unknown holds each --id no
unit has. other_status holds each --id whose unit is not finished, with the status the backlog gives it, stale among
them; it is empty where no --id was given. sources holds the entries of the backlog's sources[] that the code evidence
of a page looked at names, in the backlog's order: source the entry's index there, from 0, every entry counted, one
out of form too; and repo and path its own. A name that two entries hold names no one repository, so neither is
listed, and neither is a name no entry holds. specs is true where a page looked at rests on an ard.md. A page the
program does not take (below) adds nothing to sources or specs, and stays in finished. A backlog that is no regular
file, or stands behind a link, exits 2; no page ends a run.

code and specs_paths are what docs-workflows' backlog-run reference tests in section 5, steps 2 and 5, for a run whose
$SPECS_PATH is unset or empty; a run that has one tests a clone against it, and neither of these decides anything
there. code is true where a surface of kind role, task, concept, reference or service names that repo in its evidence
and no decision or release surface does: what such a surface names is the specs repository's; where it is false, a run
with no $SPECS_PATH does not admit the repository. specs_paths holds, over
the whole backlog, the path of each sources[] entry a decision or release surface's evidence names, each path once,
and null after them where one could not be read: a caller with no specs path of its own then admits no clone. The
null stands there where the surfaces, or the kind of one, cannot be read, or that kind is none of the seven; where the evidence of
a decision or release surface cannot be read; where an entry one names has no path; and where one names a repo no
entry holds while an entry of sources[] has no repo, being out of form or lacking the key.

What the program reads, by function, for the verbs that build on it:

backlog(top) gives None where nothing stands at the backlog's path, raises BL.Out where the backlog is out of shape
and BL.NotRun where it cannot be read, and otherwise gives a dictionary of schema_version, units, surfaces and
sources, the last three lists of dictionaries in file order. In each, a text is what YAML reads, and None stands for a
key that is absent, null, empty, or no scalar.
  a unit      id, status, page_path, priority, title, type, audience and surface, each a text or None, id and status as
              written; and journey, a list of texts, [] where the unit has none, None where it is in another form than
              [], a flow list of scalars on its line or a block list of them. A null or empty item of it is left out.
  a surface   id and kind, each a text or None; and evidence, a list of {repo, path}, [] where the surface has none,
              None where it is in another form, or an entry of it is. surfaces itself is None where the list, or an
              item of it, is in a form this program does not read, or surfaces: is given twice.
  a source    repo and path, each a text or None. An entry in another form, or with no repo, keeps its place in the list
              and its repo is None. The list is empty where sources: is given twice, or is a flow list on its line.
An entry of sources[] or of an evidence list is in form where it is a flow mapping of scalars, a comma after its last
pair allowed, or a block mapping of scalars, no key twice and no tab or control character in it. In the backlog a flow
mapping stands on its line, or the backlog is out of shape. On a page it may be spread over lines, as Prettier writes
one: its lines are joined with one space, and it is out of form where a blank line, a comment or a line ending in a
backslash stands in it, where its last line does not close it, or where anything but a comment follows the brace.

chosen(units, ids) gives a dictionary: finished, the units at verified or published, of those ids names or, where ids
is empty, of all; stale, unknown and other_status, as pages prints them. finished is in the order a run takes the
pages: the lowest priority first, one that is no number last, then file order.

page(top, unit) gives {"why": <word>} for a page the program does not take, by the first of these that applies, the
words' sentences being SAYS's:
  page-missing       the unit has no page_path, or one outside the page-path class; or no regular file stands there,
                     or a link does, there or on its path
  page-unreadable    what stands there, or a folder on its path, cannot be read, or git does not answer for the page: a
                     clean filter git must run and cannot is one cause
  page-uncommitted   git does not track the page, or git status --porcelain prints a line for it
  page-id            its frontmatter holds no line unit: at column 0, or two, or one that is not this unit's id, as text
Otherwise it gives {"why": None, "data", "blob", "evidence", "review_by", "images"}: data the page's bytes; blob the
object id git gives those bytes, no filter applied; review_by the text of that key, the first where it is given twice,
None where it is absent, null or empty; images the number of Markdown images, ![...](...) or ![...][...], and <img
tags the page's body holds outside fenced blocks; and evidence a list of {entry, kind, repo, path, ref} in the page's
order, entry the entry's position from 1 and the others texts or None. A walkthrough entry is passed over, and counts
in the positions. An entry out of form, or whose kind is none of code, artifact and walkthrough, has kind None and
nothing else; no other test is made of an entry here. An evidence: that is given twice, or that holds anything but []
on its own line, a flow list among them, is one such entry, at position 1; and so is a frontmatter with no evidence:
key this program knows, where a line at column 0 opens with ?, &, !, *, << or a double-quoted key with a backslash in
it, or any line holds a CR that does not end it, since the key may be there in that spelling. evidence and review_by
are read in quotes too, a blank before the colon allowed.

A page's frontmatter runs from a first line --- to the next line --- or ..., blanks after either allowed, a byte order
mark before the first set aside and a CR before a line feed no part of the line. Its evidence: block runs to the next
key at column 0: an item opening - at column 0, a blank line and a comment there continue it, and any other line there
that is no key belongs to the entry above it, which it puts out of form. docs-verify.md's frontmatter program ends the
block at such a comment, where that is safe; here the entries after it would be lost, and the page read as unchanged.

is_ard(entry) is whether an evidence entry is an artifact whose file's name is ard.md.

git(where, *args, data=None) gives (git's exit code, its stdout), or None where git cannot be started or does not
finish in 30 seconds; its stderr is discarded. where is the documentation or the specs repository's path, or
Clone(path) for a source repository's clone, and data the bytes of its stdin, for the first two alone. Every git call
goes through it, and runs with GIT_TERMINAL_PROMPT=0, GIT_ASKPASS empty, SSH_ASKPASS_REQUIRE=never,
GIT_NO_LAZY_FETCH=1, GIT_OPTIONAL_LOCKS=0, GIT_ALLOW_PROTOCOL=none, credential.interactive=false and
core.fsmonitor=false, and with no other GIT_ variable of the environment; so git asks nothing and reaches no remote,
runs no file-system monitor of the repository's, and an object a partial clone lacks is a failed call. Those settings
are BL.GIT_SET, BL._ENV and git()'s own two, BL being backlog-lines.py, which this program loads. Two things in BL
would undo them: BL._hash_blob takes two out of BL._ENV as it ends, so a blob is hashed as page() hashes one; and BL's
git drops every GIT_ variable of the environment, so --selftest puts its own in BL._ENV.

SAYS is the one table from a word to its sentence.
"""

import importlib.util
import os
import sys

sys.dont_write_bytecode = True  # so loading backlog-lines.py leaves no __pycache__ beside it
HERE = os.path.dirname(os.path.abspath(__file__))


def _load():
    """backlog-lines.py, beside this file, as a module."""
    spec = importlib.util.spec_from_file_location("backlog_lines", os.path.join(HERE, "backlog-lines.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


try:
    BL = _load()
except Exception:
    if __name__ != "__main__":
        raise
    sys.stderr.write("drift-compare: not run (backlog-lines.py, beside this script, could not be loaded)\n")
    sys.exit(2)

if __name__ == "__main__":  # backlog-lines.py's own start: UTF-8 mode, whatever the locale (_utf8_restart_argv)
    _restart = BL._utf8_restart_argv(sys.argv, getattr(sys, "orig_argv", None), sys.executable, sys.flags.utf8_mode,
                                     getattr(sys, "_xoptions", {}), sys.getfilesystemencoding(), os.name)
    if _restart is not None:
        try:
            os.execv(_restart[0], _restart)
        except OSError:  # not started again: the script runs as it is
            pass

import collections
import contextlib
import errno
import hashlib
import io
import json
import re
import shutil
import subprocess
import tempfile

# ---- git ----

# With BL.GIT_SET, the settings under which git asks a person nothing and reaches no remote, on a git too old to know
# GIT_NO_LAZY_FETCH among them. Nothing here may take one out again (git(), in the docstring).
BL._ENV.update(BL.NO_ASK, GIT_ALLOW_PROTOCOL="none")


class Clone(str):
    """The path of a source repository's clone, which git() reads by BL._xgit."""


def git(where, *args, data=None):
    """(git's exit code, its stdout) for git's `args` in `where`, a Clone or the path of the documentation or the specs
    repository; None where git cannot be started or does not finish."""
    run, more = BL._xgit if isinstance(where, Clone) else BL._git, {} if data is None else {"data": data}
    return run(where, "-c", "credential.interactive=false", "-c", "core.fsmonitor=false", *args, **more)


# ---- the backlog ----

FINISHED = ("verified", "published")  # the statuses of a finished page


def _text(value):
    """The text YAML reads a scalar on its line as; None where it is empty or null, or no scalar this reader reads."""
    if value.kind == "plain":
        return None if value.text in BL.NULL_WORDS else value.text
    return (BL._yaml_text(value.kind, value.text) or None) if value.kind in ("squote", "dquote") else None


def _readable(value):
    """Whether a value is a scalar on its line, any escape in it one YAML defines."""
    return BL._scalar_value(value) and (value.kind != "dquote" or BL._yaml_text(value.kind, value.text) is not None)


def _indent(line):
    return len(line) - len(line.lstrip(" "))


def _dash(line, at):
    """Whether a list item opens at line[at]: a - before a blank or the line's end."""
    return line[at:at + 1] == "-" and line[at + 1:at + 2] in ("", " ", "\t")


def _bare(text):
    """A line of a backlog in shape, without the CR that ends it."""
    return text[:-1] if text.endswith("\r") else text


def _said(lines):
    """`lines` less each that is blank or a comment."""
    return [line for line in lines if line.strip(" \t") and (line.lstrip(" \t")[0] != "#" or "\r" in line)]


def _items(lines):
    """The items of the block list `lines` hold, each its lines, the blank ones and the comments after it among them:
    one opens at each - at the first item's indent, and any other line belongs to the item before it."""
    said = _said(lines)
    out, at = [], _indent(said[0]) if said else 0
    for line in lines:
        if _said([line]) and (not out or (_indent(line) == at and _dash(line, at))):
            out.append([line])
        elif out:
            out[-1].append(line)
    return out


def _joined(lines, said):
    """One line for the flow mapping an item spreads over the lines `said`, `lines` less its blank ones and comments:
    those joined with one space, as YAML folds a line's end. None where it closes before its last line; or where a blank
    line, a comment or a line's end after a backslash stands in it, which YAML may read as text, or as none."""
    parts = [said[0].rstrip(" ")] + [line.strip(" ") for line in said[1:]]
    if lines[:len(said)] != said or any(part.endswith("\\") for part in parts[:-1]):
        return None
    try:
        BL._seq(0, " ".join(parts[:-1]), _indent(said[0]))
    except BL.Out:  # not closed yet: its last line closes it, or nothing does, and then BL says so
        return " ".join(parts)
    return None


def _flow_mapping(text):
    """BL._flow_pairs of a flow mapping, the comma YAML allows after its last pair, and Prettier writes, left out."""
    inner = text[:-1].rstrip(" ")
    return BL._flow_pairs(inner[:-1] + "}" if inner.endswith(",") else text)


def _mapping(lines):
    """{key: its text, or None where it is empty or null} of one item of a block list, `lines`: a flow mapping, on its
    line or spread over lines, or a block mapping of scalars. None where the item is in another form, a key given twice
    among them."""
    said = _said(lines)
    at = _indent(said[0])
    if not _dash(said[0], at):
        return None
    if len(said) > 1 and said[0][at + 1:].lstrip(" ").startswith("{"):
        said = [_joined(lines, said)]
        if said[0] is None:
            return None
    try:
        for line in said:
            BL._chars(0, line)
        got = BL._seq(0, said[0], at)
        if got[0] == "map":
            rest = [BL._mapping(0, line, got[3]) if _indent(line) == got[3] else None for line in said[1:]]
            pairs = None if None in rest else [got[1:3]] + rest
        else:
            pairs = _flow_mapping(got[1].text) if got[1].kind == "flow" and len(said) == 1 else None
    except BL.Out:
        return None
    if pairs is None or len(dict(pairs)) < len(pairs) or not all(_readable(v) for _, v in pairs):
        return None
    return {key: _text(v) for key, v in pairs}


def _rows(lines):
    """[{repo, path}] of a surface's evidence, the block list `lines`; None where an entry of it is in another form."""
    got = [_mapping(item) for item in _items(lines)]
    return None if None in got else [{"repo": e.get("repo"), "path": e.get("path")} for e in got]


def _names(values):
    """The texts of a journey's scalars, less each that is null; None where one is no scalar this reader reads."""
    return [t for t in map(_text, values) if t is not None] if all(map(_readable, values)) else None


def _names_below(lines):
    """_names of the block list `lines`; None where an item of it is no scalar on its line."""
    got = [BL._seq(0, item[0], _indent(item[0])) if len(item) == 1 and _dash(item[0], _indent(item[0])) else None
           for item in _items(lines)]
    return None if any(g is None or g[0] != "value" for g in got) else _names([g[1] for g in got])


def _names_beside(text):
    """_names of `text`, a flow list on its key's line; None where it holds anything but scalars. Each is read as the
    one value of a flow mapping, by BL's own reader of one."""
    values, i = [], 1
    if not text[1:-1].strip(" "):
        return values
    while True:
        while text[i] == " ":
            i += 1
        j = BL._quoted(text, i) if text[i] in "'\"" else i
        while text[j] not in ",[]{}":
            j += 1
        got = BL._flow_pairs("{k: " + text[i:j] + "}")
        if got is None or len(got) != 1 or got[0][1].kind == "empty":
            return None
        values.append(got[0][1])
        if text[j] != ",":
            return _names(values) if j == len(text) - 1 else None
        i = j + 1


def _under(texts, n, col):
    """The lines of the block under line n's key, which stands at column `col`: those below it indented deeper, to the
    first that is not, each blank line and comment left out."""
    out = []
    for k in range(n, len(texts)):
        said = _said([_bare(texts[k])])
        if said and _indent(texts[k]) <= col:
            break
        out += said
    return out


def _unset(value):
    return value.kind in ("empty", "plain") and _text(value) is None


def _listed(texts, entry, key, below, beside=lambda text: None):
    """The list `entry` holds at `key`: [] where the key is absent, null or [], `below` of the block under it, or
    `beside` of a flow list on its line; None where it is in another form, the key given twice among them."""
    if key not in entry.keys:
        return []
    item = entry.keys[key]
    if item is None:
        return None
    if item.had_child:
        line = _bare(texts[item.line - 1])
        at = _indent(line)
        return below(_under(texts, item.line, BL._seq(item.line, line, at)[3] if _dash(line, at) else at))
    if _unset(item.value) or BL._empty_seq(item.value):
        return []
    return beside(item.value.text) if item.value.kind == "flow" and item.value.text[0] == "[" else None


def _top_level(texts, key):
    """[(the value, the lines under it)] of each top-level `key:` of a backlog in shape."""
    out = []
    for n, line in enumerate(map(_bare, texts), 1):
        m = BL.KEY_RE.match(line)
        if m and m.group(1) == key:
            out.append((BL._value(n, line, m.end()), _under(texts, n, 0)))
    return out


def _sources(texts):
    """[{repo, path}] of sources[], an entry in another form keeping its place, both None."""
    got = _top_level(texts, "sources")
    entries = [_mapping(item) or {} for item in _items(got[0][1])] if len(got) == 1 else []
    return [{"repo": e.get("repo"), "path": e.get("path")} for e in entries]


def _surfaces(texts, shape):
    """[{id, kind, evidence}] of surfaces[]; None where the list, or an item of it, is in a form shape.surfaces does
    not hold."""
    got = _top_level(texts, "surfaces")
    if len(got) > 1 or (got and len(_items(got[0][1])) != len(shape.surfaces)) or (
            got and not got[0][1] and not (_unset(got[0][0]) or BL._empty_seq(got[0][0]))):
        return None
    return [{"id": _scalar(e, "id"), "kind": _scalar(e, "kind"), "evidence": _listed(texts, e, "evidence", _rows)}
            for e in shape.surfaces]


UNIT_KEYS = ("page_path", "priority", "title", "type", "audience", "surface")


def _scalar(entry, key):
    """The text of the scalar `entry` holds at `key`; None where the key is absent, null or given twice."""
    item = entry.keys.get(key)
    return None if item is None else _text(item.value)


def _unit_row(texts, entry):
    return dict({key: _scalar(entry, key) for key in UNIT_KEYS}, id=entry.id, status=entry.keys["status"].value.text,
                journey=_listed(texts, entry, "journey", _names_below, _names_beside))


def _absent(path):
    """Whether nothing stands at `path`; where that cannot be told, False."""
    try:
        os.lstat(path)
    except FileNotFoundError:
        return True
    except OSError:
        pass
    return False


def backlog(top):
    """The backlog at <top>, or None where nothing stands at its path. BL.Out where it is out of shape, and BL.NotRun
    where it cannot be read, a link or no regular file at its path among the causes."""
    folder = os.path.join(top, BL.BACKLOG_DIR)
    if _absent(folder) or (os.path.isdir(folder) and not os.path.islink(folder)
                           and _absent(os.path.join(top, BL.BACKLOG_PATH))):
        return None
    data, _ = BL._read_backlog(top)
    shape = BL.read_shape(data)
    return {"schema_version": shape.schema_version, "units": [_unit_row(shape.texts, e) for e in shape.entries],
            "surfaces": _surfaces(shape.texts, shape), "sources": _sources(shape.texts)}


NUMBER_RE = re.compile(r"[-+]?[0-9]+(\.[0-9]+)?", re.ASCII)  # a priority that is compared as a number


def _priority(unit):
    """What a unit is ordered by: its priority where that is a number, and otherwise after every number."""
    text = unit["priority"]
    return (0, float(text)) if text is not None and NUMBER_RE.fullmatch(text) else (1, 0.0)


def chosen(units, ids):
    """The units a run looks at: every one, or, where `ids` holds any, the ones it names. finished, those at a finished
    page's status, in the order a run takes them; stale, how many are at stale; unknown, each id no unit holds; and
    other_status, {id: status} of each named unit that is not finished."""
    named = [u for u in units if not ids or u["id"] in ids]
    held = {u["id"] for u in units}
    return {"finished": sorted((u for u in named if u["status"] in FINISHED), key=_priority),
            "stale": sum(1 for u in named if u["status"] == "stale"),
            "unknown": [i for i in ids if i not in held],
            "other_status": {u["id"]: u["status"] for u in named if ids and u["status"] not in FINISHED}}


# ---- a page ----

KINDS = ("code", "artifact", "walkthrough")  # evidence-contract.md section 2's kinds of an entry
# A key at column 0: unit: as written, the one spelling the commands find a page by, and the two others in quotes too, a
# blank before the colon allowed.
UNIT_RE = re.compile(r"unit:(?=[ \t]|\Z)")
REVIEW_BY_RE = re.compile(r"""(["']?)review_by\1[ \t]*:(?=[ \t]|\Z)""")
EVIDENCE_RE = re.compile(r"""(["']?)evidence\1[ \t]*:(?=[ \t]|\Z)""")
# A line at column 0 that can hold a key this program does not read: a ? key, an anchor, a tag, an alias, a merge, or a
# double-quoted key with an escape in it.
OTHER_KEY_RE = re.compile(r'[?&!*]|<<|"[^"]*\\')
COLON_RE = re.compile(r":(?=[ \t]|\Z)")  # what makes a line at column 0 a key
# A Markdown image, inline or by reference, its alt text holding one level of brackets, and an <img tag.
IMAGE_RE = re.compile(r"(?<!\\)!\[[^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*\][(\[]|<img(?=[\s/>]|\Z)", re.IGNORECASE)


def _front(data):
    """(the lines of a page's frontmatter, its body's lines), the two delimiters in neither, each line decoded and
    without its CR; None where the page opens with no frontmatter or never closes it."""
    lines = data.split(b"\n")
    if BL.PAGE_OPEN_RE.fullmatch(lines[0]) is None:
        return None
    for k in range(1, len(lines)):
        if BL.PAGE_CLOSE_RE.fullmatch(lines[k]):
            text = [(line[:-1] if line.endswith(b"\r") else line).decode("utf-8", "surrogateescape") for line in lines]
            return text[1:k], text[k + 1:]
    return None


def _evidence_block(front, k):
    """(end, value) of the evidence: block whose key is line k of a page's frontmatter: the line past the block, and
    what the key's own line holds, None where that is no value the backlog's line rules admit. A line at column 0 that
    is no key, no item, no comment and not blank belongs to the entry above it, which it puts out of form."""
    end = k + 1
    while end < len(front) and (front[end][:1] in ("", " ", "\t", "#") or _dash(front[end], 0)
                                or COLON_RE.search(front[end]) is None):
        end += 1
    try:
        return end, BL._value(0, front[k], EVIDENCE_RE.match(front[k]).end())
    except BL.Out:
        return end, None


def _evidence(front):
    """A page's evidence entries, less its walkthroughs, each at its position from 1. One entry out of form stands for
    an evidence: this program cannot read, and for one that may be there in a spelling it does not know."""
    at = [k for k, line in enumerate(front) if EVIDENCE_RE.match(line)]
    if not at:
        entries = [None] if any(OTHER_KEY_RE.match(line) or "\r" in line for line in front) else []
    else:
        end, value = _evidence_block(front, at[0])
        whole = len(at) == 1 and value is not None and BL._empty_seq(value)
        entries = [_mapping(item) for item in _items(front[at[0] + 1:end])] if whole else [None]
    out = []
    for n, entry in enumerate(entries, 1):
        entry = entry if entry is not None and entry.get("kind") in KINDS else {}
        if entry.get("kind") != "walkthrough":
            out.append(dict({key: entry.get(key) for key in ("kind", "repo", "path", "ref")}, entry=n))
    return out


def _front_values(front, key_re):
    """Each value the frontmatter gives the key `key_re` finds, as text: a scalar's own, null and all; what the line
    holds where it is no scalar."""
    out = []
    for line, m in ((line, key_re.match(line)) for line in front):
        if m:
            try:
                value = BL._value(0, line, m.end())
                out.append(BL._yaml_text(value.kind, value.text) if _readable(value) and value.kind != "empty"
                           else value.text)
            except BL.Out:
                out.append(line[m.end():].strip())
    return out


def _images(body):
    """How many images the lines of a page's body hold outside fenced blocks."""
    fence, kept = None, []
    for line in body:
        if fence is not None:
            m = BL.RN_FENCE_END_RE.fullmatch(line)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            continue
        m = BL.RN_FENCE_RE.fullmatch(line)
        if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            fence = m.group(1)
        else:
            kept.append(line)
    return sum(1 for _ in IMAGE_RE.finditer("\n".join(kept)))


def _page_bytes(top, rel):
    """The bytes of the regular file at <top>/<rel>, each folder opened from the one above it and no link followed.
    NotRun, whose reason is the page's word, where none stands there, or a link stands there or on its path
    (page-missing), and where what stands there cannot be read (page-unreadable)."""
    fd, segs = None, rel.split("/")
    try:
        fd = os.open(top, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        for seg in segs[:-1]:
            below = os.open(seg, BL._DIR_FLAGS, dir_fd=fd)
            os.close(fd)
            fd = below
        os.stat(segs[-1], dir_fd=fd, follow_symlinks=False)  # a folder that can be listed and not entered: no "missing"
        return BL._read_file_at(fd, segs[-1], sys.maxsize - 1, "page-missing", "page-unreadable")[0]
    except OSError as e:
        gone = e.errno in (errno.ENOENT, errno.ENOTDIR, errno.ELOOP, errno.ENAMETOOLONG)
        raise BL.NotRun("page-missing" if gone else "page-unreadable")
    finally:
        if fd is not None:
            os.close(fd)


def _printed(top, *args, data=None):
    """What git prints for `args` in the documentation repository; NotRun(page-unreadable) where it does not exit 0."""
    r = git(top, *args, data=data)
    if r is None or r[0] != 0:
        raise BL.NotRun("page-unreadable")
    return r[1]


def page(top, unit):
    """A finished page as the working tree holds it: {"why": <a word of SAYS>} for one the program does not take, by the
    first that applies; else why None, data, blob, evidence, review_by and images."""
    rel = unit["page_path"]
    if rel is None or not BL._page_path(rel):
        return {"why": "page-missing"}
    try:
        data = _page_bytes(top, rel)
        tracked = _printed(top, "ls-files", "-z", "--", ":(literal)" + rel)
        changed = _printed(top, "status", "--porcelain", "-z", "--", ":(literal)" + rel)
        blob = BL._oid((0, _printed(top, "hash-object", "--no-filters", "--stdin", data=data)))
    except BL.NotRun as e:  # this page's own state, never the run's end
        return {"why": e.args[0]}
    if blob is None:
        return {"why": "page-unreadable"}
    if not tracked or changed:
        return {"why": "page-uncommitted"}
    front, body = _front(data) or ([], [])
    if _front_values(front, UNIT_RE) != [unit["id"]]:
        return {"why": "page-id"}
    dates = [None if d in ("",) + BL.NULL_WORDS else d for d in _front_values(front, REVIEW_BY_RE)]
    return {"why": None, "data": data, "blob": blob, "evidence": _evidence(front),
            "review_by": dates[0] if dates else None, "images": _images(body)}


def _require_top(top):
    """NotRun unless `top` is the top level of a git work tree."""
    r = git(top, "rev-parse", "--is-inside-work-tree", "--show-prefix")
    if r is None:
        raise BL.NotRun(BL.WHY_NO_GIT)
    if r != (0, b"true\n\n"):
        raise BL.NotRun(BL.WHY_NOT_TOP)


# The kinds of a surface: those the audit derives from a code repository, and those it reads in the specs repository
# (backlog-run.md section 5, step 5).
CODE_KINDS = ("role", "task", "concept", "reference", "service")
SPECS_KINDS = ("decision", "release")


def _named(surfaces, kinds):
    """The repositories the evidence of the surfaces[] of `kinds` names, as far as it can be read."""
    return {e["repo"] for s in surfaces or () if s["kind"] in kinds for e in s["evidence"] or ()} - {None}


def _specs_paths(held):
    """The path of each sources[] entry a decision or release surface names, each once; and None after them where one
    could not be told: the surfaces, or a surface's kind, or such a surface's evidence, cannot be read; an entry named
    has no path; or a name is no entry's while an entry has no repo, and so may be the one it means."""
    surfaces, sources, named = held["surfaces"], held["sources"], _named(held["surfaces"], SPECS_KINDS)
    paths = [s["path"] for s in sources if s["repo"] in named]
    repos = {s["repo"] for s in sources}
    untold = (surfaces is None or any(s["kind"] not in CODE_KINDS + SPECS_KINDS for s in surfaces)
              or any(s["kind"] in SPECS_KINDS and s["evidence"] is None for s in surfaces)
              or None in paths or (None in repos and not named <= repos))
    return list(dict.fromkeys(p for p in paths if p is not None)) + [None] * untold


def is_ard(entry):
    """Whether a page's evidence entry is an architecture decision record, the one document a run compares."""
    return entry["kind"] == "artifact" and entry["path"] is not None and entry["path"].split("/")[-1] == "ard.md"


def cmd_pages(top, ids):
    _require_top(top)
    try:
        held = backlog(top)
    except BL.Out as o:
        return 0, {"shape": "out", "line": o.line, "reason": o.reason}
    if held is None:
        return 0, {"shape": "none"}
    got = chosen(held["units"], ids)
    counts = collections.Counter(u["id"] for u in held["units"])
    twice = [i for i, n in counts.items() if n > 1]
    evidence = [e for unit in got["finished"] for e in page(top, unit).get("evidence", ())]
    wanted = {e["repo"] for e in evidence if e["kind"] == "code"} - {None}
    holds = collections.Counter(s["repo"] for s in held["sources"])
    code = _named(held["surfaces"], CODE_KINDS) - _named(held["surfaces"], SPECS_KINDS)
    return 0, {"shape": "ok", "schema_version": held["schema_version"],
               "duplicates": [i for i in twice if BL._unit_id(i)],
               "duplicates_outside_class": sum(1 for i in twice if not BL._unit_id(i)),
               "finished": len(got["finished"]), "stale": got["stale"], "unknown": got["unknown"],
               "other_status": got["other_status"],
               "sources": [{"source": k, "repo": s["repo"], "path": s["path"], "code": s["repo"] in code}
                           for k, s in enumerate(held["sources"]) if s["repo"] in wanted and holds[s["repo"]] == 1],
               "specs_paths": _specs_paths(held), "specs": any(map(is_ard, evidence))}


def _args(argv):
    """(the verb's function, its arguments), every flag checked; NotRun names the first that fails, and nothing is
    read or run before every flag has passed."""
    if any(t.startswith("--") and "=" in t for t in argv) or argv.count("--repo") > 1:
        raise BL.NotRun(BL.WHY_USAGE)
    ap = BL._Parser(prog="drift-compare.py", add_help=False, allow_abbrev=False)
    sub = ap.add_subparsers(dest="verb")
    pp = sub.add_parser("pages", add_help=False, allow_abbrev=False)
    pp.add_argument("--repo")
    pp.add_argument("--id", action="append")
    a = ap.parse_args(argv)
    if a.verb is None or not a.repo:
        raise BL.NotRun(BL.WHY_USAGE)
    ids = list(dict.fromkeys(a.id or ()))
    for ok, why in ((all(map(BL._unit_id, ids)), BL.WHY_ID), (os.path.isdir(a.repo), BL.WHY_REPO)):
        if not ok:
            raise BL.NotRun(why)
    return cmd_pages, (a.repo, ids)


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    try:
        verb, args = _args(argv)
        code, obj = verb(*args)
        text = json.dumps(obj, indent=2, ensure_ascii=True) + "\n"
    except BL.NotRun as e:
        sys.stderr.write("drift-compare: not run (%s)\n" % e.args[0])
        return 2
    except Exception:  # anything else is a defect here; its text could carry a page's, so it is never printed
        sys.stderr.write("drift-compare: not run (%s)\n" % BL.WHY_INTERNAL)
        return 2
    try:
        sys.stdout.write(text)
        sys.stdout.flush()
    except BrokenPipeError:  # the reader closed stdout first: nobody is left to read it
        BL._drop_stdout()
    except Exception:  # a full disk, an I/O error: stdout may hold part of the object, and the line says so
        BL._drop_stdout()
        sys.stderr.write("drift-compare: not run (%s)\n" % BL.WHY_INTERNAL)
        return 2
    return code


# The one table from a word this program prints to the sentence it means.
SAYS = {
    "page-missing": "no file stands at its page_path",
    "page-unreadable": "the page could not be read, or git did not answer for it",
    "page-uncommitted": "the page is not committed as it stands",
    "page-id": "the page does not carry this unit's id",
}


# ==== selftest ====

_Fail, _eq, _true = BL._Fail, BL._eq, BL._true
OID_A, OID_B = "a" * 40, "b" * 40


def _fx(where, *args):
    """A fixture's git command in `where`, its stdout: the program's own settings, so it asks nothing, save that it may
    reach a repository named by a path on this machine."""
    r = subprocess.run(["git", "-C", where, "-c", "credential.interactive=false", "-c", "user.name=selftest", "-c",
                        "user.email=selftest@example.invalid", "-c", "init.defaultBranch=main", "-c",
                        "commit.gpgsign=false", "-c", "core.autocrlf=false", "-c", "gc.auto=0", "-c",
                        "maintenance.auto=false", *args], env=dict(BL._git_env(), GIT_ALLOW_PROTOCOL="file"),
                       check=True, stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
    return r.stdout.decode("utf-8", "replace")


def _put(top, rel, data):
    path = os.path.join(top, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def _docs(tmp, files, name="docs"):
    """A documentation repository at <tmp>/<name> whose one commit holds `files`, {path: its text or bytes}."""
    top = os.path.join(tmp, name)
    os.makedirs(top)
    _fx(top, "init", "-q")
    for rel, data in files.items():
        _put(top, rel, data)
    _fx(top, "add", "-A")
    _fx(top, "commit", "-q", "--allow-empty", "-m", "docs")
    return top


def _unit(uid, status="published", page=None, **keys):
    """A unit entry of a backlog; a key's value is written as given."""
    keys = dict({"status": status, "page_path": page or "null"}, **keys)
    return "  - id: %s\n" % uid + "".join("    %s: %s\n" % kv for kv in keys.items())


def _backlog(*units, sources="", surfaces=""):
    """A backlog holding `units`, each _unit's; `sources` and `surfaces` the lines under those keys."""
    return ("schema_version: 1\nsources:%s\nsurfaces:%s\nunits:%s\n" % tuple(
        "\n" + text.rstrip("\n") if text else " []" for text in (sources, surfaces, "".join(units))))


def _call(*argv):
    """(exit code, stdout, stderr) of main(argv), run in this process with BL's counts of what it did reset first."""
    for k in BL._IO:
        BL._IO[k] = 0
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


def _pages(top, *ids):
    """The object `pages` prints, its exit 0 and its silent stderr held."""
    code, out, err = _call("pages", "--repo", top, *(w for i in ids for w in ("--id", i)))
    _eq((code, err, out.isascii()), (0, "", True), "pages' exit, its stderr, and stdout in ASCII")
    return json.loads(out)


def _ok(**keys):
    """What `pages` prints of a backlog in shape with nothing to report, less what `keys` says."""
    return dict({"shape": "ok", "schema_version": "1", "duplicates": [], "duplicates_outside_class": 0, "finished": 0,
                 "stale": 0, "unknown": [], "other_status": {}, "sources": [], "specs_paths": [], "specs": False},
                **keys)


def case_pages_finished_only(tmp):
    """A finished page is a unit at verified or published, and no other status is one, a word no release knows among
    them."""
    top = _docs(tmp, {BL.BACKLOG_PATH: _backlog(*(_unit("U-%d" % k, s) for k, s in enumerate(
        ("missing", "captured", "drafted", "verified", "published", "Published", "retired"))))})
    _eq(_pages(top), _ok(finished=2), "pages")
    _eq([u["id"] for u in chosen(backlog(top)["units"], [])["finished"]], ["U-3", "U-4"], "the finished units")


def case_pages_stale_counted(tmp):
    """The units at stale are counted, and none of them is a finished page; of named units, the named ones alone."""
    top = _docs(tmp, {BL.BACKLOG_PATH: _backlog(_unit("U-1", "stale"), _unit("U-2"), _unit("U-3", "stale"))})
    _eq(_pages(top), _ok(finished=1, stale=2), "every unit")
    _eq(_pages(top, "U-2"), _ok(finished=1), "the finished one named")
    _eq(_pages(top, "U-3"), _ok(stale=1, other_status={"U-3": "stale"}), "a stale one named")


def case_pages_named(tmp):
    """--id takes the units it names, each once; an id no unit holds is unknown, and a named unit that is not finished
    is in other_status with the status the backlog holds."""
    top = _docs(tmp, {BL.BACKLOG_PATH: _backlog(_unit("U-1"), _unit("U-2", "drafted"), _unit("U-3", "verified"),
                                                _unit("010"), _unit("U-5", "retired"))})
    _eq(_pages(top, "U-3", "U-3"), _ok(finished=1), "one, named twice")
    _eq(_pages(top, "U-9", "U-5", "10", "U-2", "U-1"), _ok(
        finished=1, unknown=["U-9", "10"], other_status={"U-5": "retired", "U-2": "drafted"}), "a mixture")
    _eq(_pages(top, "U-9", "U-9"), _ok(unknown=["U-9"]), "an unknown one alone, named twice, looks at no page")
    _eq([u["id"] for u in chosen(backlog(top)["units"], ["010", "U-1"])["finished"]], ["U-1", "010"], "file order")


def case_pages_order(tmp):
    """The lowest priority first, one that is no number last, and file order within one priority; a priority is
    compared as a number, never as text."""
    top = _docs(tmp, {BL.BACKLOG_PATH: _backlog(
        _unit("none"), _unit("word", priority="high"), _unit("ten", priority="10"), _unit("two", priority="2"),
        _unit("null", priority="null"), _unit("half", priority="1.5"), _unit("quoted", priority='"1"'),
        _unit("one", priority="1"), _unit("nan", priority="nan"), _unit("below", priority="-3"),
        _unit("again", priority="2 # raised"))})
    _eq([u["id"] for u in chosen(backlog(top)["units"], [])["finished"]],
        ["below", "quoted", "one", "half", "two", "again", "ten", "none", "word", "null", "nan"], "the order")


def case_pages_shape_and_schema(tmp):
    """Nothing at the backlog's path is `none`; a line out of shape is `out`, with BL's line and reason; and in shape,
    schema_version and the ids held twice are what `backlog-lines.py check` prints. What stands there and is no regular
    file, or cannot be reached but through a link, is not run, and never `none`."""
    top = _docs(tmp, {"docs/a.md": "text\n"})
    _eq(_pages(top), {"shape": "none"}, "no .dev-workflows")
    os.mkdir(os.path.join(top, BL.BACKLOG_DIR))
    _eq(_pages(top), {"shape": "none"}, "no backlog in it")
    good = _backlog(_unit("U-1"), _unit("U-1", "drafted"), _unit("x y"), _unit("x y"), _unit("U-2"))
    for text in (good, good.replace("schema_version: 1", "schema_version: 7"), good.replace("schema_version: 1\n", ""),
                 good.replace("schema_version: 1", 'schema_version: "1"'), good + "schema_version: 1\n",
                 good.replace("    page_path: null\n", "    page_path: |\n", 1),
                 good.replace("units:\n", "units:\n\t\n")):
        _put(top, BL.BACKLOG_PATH, text)
        want = BL.cmd_check(top)[1]
        got = _pages(top)
        _eq({k: got.get(k) for k in want if k not in ("units", "ids_outside_class")},
            {k: v for k, v in want.items() if k not in ("units", "ids_outside_class")}, "check's answer")
        _eq(set(got) == {"shape", "line", "reason"}, want["shape"] == "out", "an answer out of shape says no more")
    path = os.path.join(top, *BL.BACKLOG_PATH.split("/"))
    os.remove(path)
    for make, undo in ((lambda: os.symlink("nowhere", path), lambda: os.remove(path)),
                       (lambda: os.mkdir(path), lambda: os.rmdir(path))):
        make()
        _eq(_call("pages", "--repo", top), (2, "", "drift-compare: not run (%s)\n" % BL.WHY_FILE), "no regular file")
        undo()
    os.rmdir(os.path.dirname(path))
    os.mkdir(os.path.join(top, "empty"))
    for target in ("nowhere", "empty"):
        os.symlink(target, os.path.dirname(path))
        _eq(_call("pages", "--repo", top), (2, "", "drift-compare: not run (%s)\n" % BL.WHY_DIR), "a link to " + target)
        os.remove(os.path.dirname(path))


def case_backlog_blocks(tmp):
    """The nested blocks backlog() reads. A sources[] entry is a flow mapping on its line or a block mapping of
    scalars, and one in another form, or with no repo, keeps its place and names no repository. A surface's evidence is
    such a list, a unit's journey a list of scalars on its line or below it, and either in another form is None, as the
    surfaces are where one of them cannot be read."""
    top = os.path.join(tmp, "docs")

    def held(sources="", surfaces="", unit=""):
        text = _backlog(_unit("U-1") + unit, sources=sources, surfaces=surfaces)
        _put(top, BL.BACKLOG_PATH, text.replace("\n", "\r\n"))
        crlf = backlog(top)
        _put(top, BL.BACKLOG_PATH, text)
        _eq(crlf, backlog(top), "the same backlog with CRLF line endings")
        return crlf
    _eq(held(sources="""
  # the repositories
  - { repo: example-webapp, path: /w/web app, ref: abc, scanned_at: 2026-01-01T00:00:00Z }  # a comment
  - repo: "example-api"
    # its path

    path: '/w/it''s'
  - { repo: nested, path: [a] }
  - path: /w/nameless
  - plain
  - { repo: twice, repo: twice, path: /w/t }
  - repo: block
    path:
      - /w/b
  - [repo, listed]
  - { repo: null, path: /w/null }
  - { repo: "bad\\q", path: /w/q }
  - { repo: last }
""")["sources"], [
        {"repo": "example-webapp", "path": "/w/web app"}, {"repo": "example-api", "path": "/w/it's"},
        {"repo": None, "path": None}, {"repo": None, "path": "/w/nameless"}, {"repo": None, "path": None},
        {"repo": None, "path": None}, {"repo": None, "path": None}, {"repo": None, "path": None},
        {"repo": None, "path": "/w/null"}, {"repo": None, "path": None}, {"repo": "last", "path": None}], "sources")
    for text in ("[]", "[{ repo: a, path: /w/a }]", "null", "\n  repo: a\n  path: /w/a"):
        _put(top, BL.BACKLOG_PATH, _backlog(_unit("U-1")).replace("sources: []", "sources: " + text))
        _eq(backlog(top)["sources"], [] if text[0] in "[n" else [{"repo": None, "path": None}], "sources: %s" % text)
    _put(top, BL.BACKLOG_PATH, _backlog(_unit("U-1"), sources="  - { repo: a, path: /w/a }")
         + "sources:\n  - { repo: b, path: /w/b }\n")
    _eq(backlog(top)["sources"], [], "sources: twice")
    _eq(held(surfaces="""
  - id: flow
    kind: task                        # role|task
    evidence:
      - { repo: a, path: x.py }
      - repo: b
        path: y.py
    volatility: high
  - evidence: []
    kind: "decision"
    id: none
  - id: absent
    kind: task
    kind: release
  - id: listed
    evidence: [{ repo: a, path: x.py }]
  - id: one-bad
    kind: concept
    evidence:
      - { repo: a, path: x.py }
      - x.py
  - id: again
    evidence: []
    evidence: []
  - evidence:
      - { repo: c, path: z.py }
    id: first
""")["surfaces"], [
        {"id": "flow", "kind": "task", "evidence": [{"repo": "a", "path": "x.py"}, {"repo": "b", "path": "y.py"}]},
        {"id": "none", "kind": "decision", "evidence": []}, {"id": "absent", "kind": None, "evidence": []},
        {"id": "listed", "kind": None, "evidence": None}, {"id": "one-bad", "kind": "concept", "evidence": None},
        {"id": "again", "kind": None, "evidence": None},
        {"id": "first", "kind": None, "evidence": [{"repo": "c", "path": "z.py"}]}], "surfaces")
    row = "  - id: a\n    kind: task\n"
    for text, want in ((row, 1), (row + "  - { id: b, kind: task }\n", None), (row + "  - b\n", None),
                       ("  id: a\n  kind: task\n", None)):
        got = held(surfaces=text)["surfaces"]
        _eq(got if got is None else len(got), want, "surfaces: %r" % text)
    whole = _backlog(_unit("U-1"))
    for text, want in (("surfaces: []", []), ("surfaces:", []), ("surfaces: null", []), ("other: []", []),
                       ("surfaces: [{ id: a }]", None), ("surfaces: a", None),
                       ("surfaces: []\nsurfaces: []", None)):
        _put(top, BL.BACKLOG_PATH, whole.replace("surfaces: []", text))
        _eq(backlog(top)["surfaces"], want, text)
    for text, want in (("[]", []), ("[ a, 'b c' , \"d\" ]  # in order", ["a", "b c", "d"]), ("null", []), ("", []),
                       ("[a, null]", ["a"]), ("\n      - a   # the first\n\n      - \"b\"\n", ["a", "b"]),
                       ("a", None), ("{ a: b }", None), ("[a, [b]]", None), ("[a: b]", None), ("[a, , b]", None),
                       ('["a\\q"]', None), ("\n      - { a: b }", None), ("\n      - a: b", None),
                       ("\n      a: b", None), ("\n      - a\n      - [b]", None)):
        _eq(held(unit="    journey: %s\n" % text)["units"][0]["journey"], want, "journey: %r" % text)
    _eq(held()["units"][0]["journey"], [], "no journey")
    _eq({k: v for k, v in held(unit="    title: \"Place an \\u006frder\"\n    type: how-to # a kind\n"
                                    "    audience: 'user'\n    surface: ~\n    priority: 1\n")["units"][0].items()
         if k != "journey"},
        {"id": "U-1", "status": "published", "page_path": None, "priority": "1", "title": "Place an order",
         "type": "how-to", "audience": "user", "surface": None}, "a unit's scalars, as YAML reads them")


CODE = {"kind": "code", "repo": "example-webapp", "path": "src/a b.tsx", "ref": OID_A}
ARD = {"kind": "artifact", "repo": None, "path": "specifications/PRD-1/ard.md", "ref": OID_B}
FLOW_CODE = "{ kind: code, repo: example-webapp, path: src/a b.tsx, ref: %s }" % OID_A
FLOW_ARD = "{ kind: artifact, path: specifications/PRD-1/ard.md, ref: %s }" % OID_B
BLOCK_CODE = "kind: code\n    repo: example-webapp\n    path: src/a b.tsx\n    ref: %s" % OID_A
BLOCK_ARD = "path: specifications/PRD-1/ard.md\n    ref: %s\n    kind: artifact" % OID_B


def _page(evidence=" []", unit="U-1", start="---", close="---", eol="\n", body="# Title\n\nText.\n", after=True):
    """A page's text: `evidence` is what follows that key, and two keys stand after its block where `after` says so."""
    text = "%s\ntitle: \"A page\"\nunit: %s\nevidence:%s\n%s%s\n\n%s" % (
        start, unit, evidence, "visibility: public\nreview_by: 2027-01-31\n" if after else "", close, body)
    return text.replace("\n", eol)


def _spread(entry, comma=","):
    """A flow mapping spread over lines as Prettier writes one past its line width, in an item at column 2."""
    return "{\n      " + entry[2:-2].replace(", ", ",\n      ") + comma + "\n    }"


# {name: a page} -- each holds CODE, then ARD, in one of the forms a page's evidence takes.
FRONT_FORMS = {
    "flow": _page("\n  - %s\n  - %s" % (FLOW_CODE, FLOW_ARD)),
    "block": _page("\n  - %s\n  - %s" % (BLOCK_CODE, BLOCK_ARD)),
    "mixed": _page(" # what it rests on\n  - %s\n  - %s  # its decision" % (BLOCK_CODE, FLOW_ARD)),
    "column-0-flow": _page("\n- %s\n- %s" % (FLOW_CODE, FLOW_ARD)),
    "column-0-block": _page("\n- %s\n- %s" % (BLOCK_CODE.replace("    ", "  "), BLOCK_ARD.replace("    ", "  "))),
    "quoted": _page("\n  - { kind: \"code\", repo: 'example-webapp', path: \"src/a\\u0020b.tsx\", ref: \"%s\" }"
                    "\n  - kind: 'artifact'\n    path: \"specifications/PRD-1/ard.md\"\n    ref: '%s'  # read"
                    % (OID_A, OID_B)),
    "comment-and-blank": _page("\n  # the form\n  - %s\n\n  # its decision\n\n  - %s\n" % (FLOW_CODE, FLOW_ARD)),
    "tab-comment": _page("\n  - %s\n\t# its decision: accepted\n  - %s" % (FLOW_CODE, FLOW_ARD)),
    "prettier": _page("\n  - %s\n  # its decision: accepted\n  - %s # read" % (_spread(FLOW_CODE), _spread(FLOW_ARD))),
    "prettier-crlf": _page("\n  - %s\n  - %s" % (_spread(FLOW_CODE), _spread(FLOW_ARD)), eol="\r\n"),
    "prettier-no-comma": _page("\n  - %s\n  - %s" % (_spread(FLOW_CODE, ""), _spread(FLOW_ARD, ""))),
    "spread-by-hand": _page("\n- { kind: code, repo:\n    example-webapp, path: src/a\n  b.tsx,\n    ref: %s }\n"
                            "- {\n  %s" % (OID_A, FLOW_ARD[1:])),
    "last-comma": _page("\n  - %s\n  - %s" % (FLOW_CODE.replace(" }", ", }"), FLOW_ARD.replace(" }", ",}"))),
    "column-0-comment": _page("\n- %s\n# its decision: accepted\n- %s" % (FLOW_CODE, FLOW_ARD)),
    "crlf": _page("\n  - %s\n\n  - %s" % (BLOCK_CODE, FLOW_ARD), eol="\r\n"),
    "byte-order-mark": "\ufeff" + _page("\n  - %s\n  - %s" % (FLOW_CODE, FLOW_ARD)),
    "dots-close": _page("\n  - %s\n  - %s" % (FLOW_CODE, FLOW_ARD), close="..."),
    "blanks-after": _page("\n  - %s\n  - %s" % (FLOW_CODE, FLOW_ARD), start="--- ", close="---\t "),
    "last-key": _page("\n  - %s\n  - %s" % (FLOW_CODE, FLOW_ARD), after=False)}


def _entries(*fields):
    """page()'s evidence, each of `fields` an entry at its position; None one out of form."""
    return [dict({"kind": None, "repo": None, "path": None, "ref": None}, **(f or {}), entry=k)
            for k, f in enumerate(fields, 1)]


def _paged(tmp, pages):
    """{name: page()'s answer} of `pages`, {name: its text}, each committed as docs/<name>.md and asked for as U-1's."""
    top = _docs(tmp, {"docs/%s.md" % name: text for name, text in pages.items()})
    return {name: page(top, {"id": "U-1", "page_path": "docs/%s.md" % name}) for name in pages}


def case_front_forms(tmp):
    """Every form a page's evidence takes gives the same entries, each at its position; and with them the page's bytes,
    the blob git gives those bytes, its review_by and its images outside fenced blocks."""
    for name, got in _paged(tmp, FRONT_FORMS).items():
        data = FRONT_FORMS[name].encode("utf-8")
        _eq(got, {"why": None, "data": data, "blob": hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest(),
                  "evidence": _entries(CODE, ARD), "review_by": None if name == "last-key" else "2027-01-31",
                  "images": 0}, name)
    walk = "{ kind: walkthrough, id: W-001 }"
    images = ("![a](a.png) and ![b [c] d][ref], [no](b.png)\n\n![over\ntwo lines](c.png) \\![no](d.png)\n"
              "<img src=\"e.png\">\n<IMG\n src=f.png> <image>\n\n```md\n![no](g.png)\n~~~\n```\n~~~~ `x`\n<img src=h>\n"
              "```\n~~~\n~~~~~\n![last](i.png)\n``` a`b\n![past](j.png)\n")
    rows = {"walk": (_page("\n  - %s\n  - %s" % (walk, FLOW_CODE)), [e for e in _entries({}, CODE) if e["kind"]]),
            "walk-alone": (_page("\n  - " + walk), []), "none": (_page(), []), "none-said": (_page(" [ ]  # none"), []),
            "nothing": (_page(""), []), "no-key": (_page().replace("evidence: []\n", ""), []),
            "images": (_page(body=images), []), "fence-open": (_page(body="![a](a.png)\n```\n![no](b.png)\n"), []),
            "other-tags": (_page("\n  - " + FLOW_CODE + "\ntags:\n- { kind: code }"), _entries(CODE)),
            "extra-key": (_page("\n  - " + FLOW_CODE.replace(" }", ", note: x }")), _entries(CODE)),
            "after-prettier": (_page("\n  - " + _spread(walk) + "\n  - " + FLOW_CODE), [
                e for e in _entries({}, CODE) if e["kind"]]),
            "not-utf8": (_page("\n  - " + FLOW_CODE).encode() + b"\xff\n", _entries(CODE)),
            "nulls": (_page("\n  - { kind: code, repo: null, path: ~, ref: \"\" }"), _entries({"kind": "code"}))}
    got = _paged(tmp + "/more", {name: text for name, (text, _) in rows.items()})
    _eq({name: got[name]["evidence"] for name in rows}, {name: want for name, (_, want) in rows.items()}, "entries")
    _eq({name: got[name]["images"] for name in rows if got[name]["images"]}, {"images": 7, "fence-open": 1}, "images")
    dates = {"quoted": '"2027-01-31"  # soon', "word": "soon", "list": "[2027-01-31]", "none": "null", "empty": "",
             "two": "2027-01-31\nreview_by: 2020-01-01"}
    got = _paged(tmp + "/dates", {k: _page().replace("2027-01-31", v) for k, v in dates.items()})
    _eq({k: got[k]["review_by"] for k in dates}, {"quoted": "2027-01-31", "word": "soon", "list": "[2027-01-31]",
                                                  "none": None, "empty": None, "two": "2027-01-31"}, "review_by")
    got = _paged(tmp + "/keys", {"key-%d" % k: _page().replace("review_by:", key) for k, key in enumerate(
        ('"review_by":', "'review_by' :", "x:"))})
    _eq([g["review_by"] for g in got.values()], ["2027-01-31"] * 2 + [None], "the review_by key spelled another way")


def case_front_out_of_form(tmp):
    """An entry in no form of an entry, or of no kind there is, is out of form at its position, and the entries beside
    it are read; an evidence: that holds anything but [] on its own line, or is given twice, is one entry out of form,
    never a page with no evidence."""
    good, bad = "\n  - " + FLOW_CODE, None
    rows = {"a-flow-list": (" [%s]" % FLOW_CODE, [bad]), "flow-list-in-lines": (" [\n  %s\n  ]" % FLOW_CODE, [bad]),
            "null": (" null", [bad]), "text": (" none", [bad]), "mapping": (" {}", [bad]), "quoted": (' "[]"', [bad]),
            "unclosed": (" [", [bad]), "tab": ("\t[]", [bad]),
            "value-and-block": (" x" + good, [bad]),
            "no-list": ("\n  kind: code\n  path: x\n  ref: %s" % OID_A, [bad]),
            "twice": (good + "\nevidence: []", [bad]), "twice-later": (" []\nevidence:" + good, [bad])}
    for name, item in (("no-kind", FLOW_ARD.replace("kind: artifact, ", "")),
                       ("other-kind", "{ kind: screenshot, path: x }"),
                       ("kind-in-capitals", FLOW_CODE.replace("code", "Code")), ("empty", "{}"), ("text", "src/a.tsx"),
                       ("nothing", ""), ("nested-value", FLOW_CODE.replace("src/a b.tsx", "[src/a.tsx]")),
                       ("key-twice", FLOW_CODE.replace(" }", ", path: src/b.tsx }")),
                       ("bad-escape", FLOW_CODE.replace("src/a b.tsx", '"src/\\q"')),
                       ("more-below", FLOW_CODE + "\n    note: x"), ("tabbed", FLOW_CODE + "\t# read"),
                       ("alias", "*code"), ("list", "- " + FLOW_CODE),
                       ("deeper-key", BLOCK_CODE.replace("    ref", "      ref")),
                       ("shallower-key", BLOCK_CODE.replace("    ref", "   ref")),
                       ("block-value", BLOCK_CODE.replace("path: src/a b.tsx", "path:\n      - src/a.tsx")),
                       ("block-scalar", BLOCK_CODE.replace("path: src/a b.tsx", "path: >\n      src/a.tsx")),
                       ("block-key-twice", BLOCK_CODE + "\n    kind: code"),
                       ("spread-comment", _spread(FLOW_CODE).replace("code,", "code, # why")),
                       ("spread-comment-line", _spread(FLOW_CODE).replace("code,", "code,\n      # why")),
                       ("spread-comment-in-text", _spread(FLOW_CODE.replace("src/a b", '"src/a\n      # b"'))),
                       ("spread-blank", _spread(FLOW_CODE).replace("src/a b.tsx", '"src/a\n\n      b.tsx"')),
                       ("spread-never-closed", _spread(FLOW_CODE)[:-6]),
                       ("spread-text-after", _spread(FLOW_CODE) + " more"),
                       ("spread-line-after", _spread(FLOW_CODE) + " # read\n    more"),
                       ("spread-line-after-one", FLOW_CODE + " # read\n    more"),
                       ("spread-two", _spread(FLOW_CODE) + "\n    " + FLOW_CODE),
                       ("spread-escape", _spread(FLOW_CODE).replace("src/a b.tsx", '"src/a\\\n      b.tsx"')),
                       ("spread-list", _spread(FLOW_CODE).replace("src/a b.tsx", "[src/a.tsx]")),
                       ("cr-inside", FLOW_CODE.replace("a b", "a\rb")),
                       ("tab-inside", BLOCK_CODE.replace("a b", "a\tb")),
                       ("spread-tab-inside", _spread(FLOW_CODE).replace("a b", "a\tb")),
                       ("two-commas", FLOW_CODE.replace(" }", ",, }")), ("comma-first", "{ , kind: code }")):
        rows["entry-" + name] = ("%s\n  - %s\n  - %s" % (good, item, FLOW_ARD), [CODE, bad, ARD])
    rows["comment-with-cr"] = ("%s\n  # note\r  - %s" % (good, FLOW_ARD), [bad])
    rows["stray-line"] = ("\n- %s\nstray\n- %s" % (FLOW_CODE, FLOW_ARD), [bad, ARD])
    rows["entry-column-0-tab"] = ("\n- %s\n-\t%s\n- %s" % (FLOW_CODE, FLOW_CODE, FLOW_ARD), [CODE, bad, ARD])
    got = _paged(tmp, {name: _page(text) for name, (text, _) in rows.items()})
    for name, (_, want) in rows.items():
        _eq(got[name].get("evidence"), _entries(*want), name)
    keys = ("evidence :", '"evidence":', "'evidence':", "? evidence\n:", "&a evidence:", "!!str evidence:",
            '"evid\\u0065nce":', "<<: *base\nmore:", "*evidence :", "title: x\revidence:")
    got = _paged(tmp + "/keys", {"key-%d" % k: _page().replace("evidence: []", key + " [x]")
                                 for k, key in enumerate(keys)})
    _eq({key: g.get("evidence") for key, g in zip(keys, got.values())}, {key: _entries(bad) for key in keys},
        "the key spelled another way, or perhaps there in a spelling this program does not read")
    others = ("evidenced:", '"tags":', "'note':", "x-evidence:")
    got = _paged(tmp + "/others", {"key-%d" % k: _page().replace("evidence: []", key + ' "a\\\\b"')
                                   for k, key in enumerate(others)})
    _eq([g.get("evidence") for g in got.values()], [[]] * 4, "another key")


def case_page_states(tmp):
    """Each page the program does not take, by the first word that applies, and the word's sentence. One that cannot be
    read, or git does not answer for, is that page's own state: the run goes on, and the pages beside it are read."""
    _eq(SAYS, {"page-missing": "no file stands at its page_path",
               "page-unreadable": "the page could not be read, or git did not answer for it",
               "page-uncommitted": "the page is not committed as it stands",
               "page-id": "the page does not carry this unit's id"}, "SAYS")
    top = _docs(tmp, dict({"docs/%s.md" % name: _page() for name in (
        "good", "changed", "staged", "unlisted", "gone", "in/folder", "shut/page", "filtered")}, **{
        ".gitignore": "docs/ignored.md\n", ".gitattributes": "docs/filtered.md filter=tool\n",
        "docs/folder.md/x": "", "docs/.hidden/a.md": _page(), "docs/a.txt": _page(),
        "docs/quoted-key.md": _page().replace("unit:", '"unit":'),
        "docs/plain.md": "# No frontmatter\n\nunit: U-1\n", "docs/open.md": "---\nunit: U-1\n",
        "docs/no-unit.md": _page().replace("unit: U-1\n", ""), "docs/other.md": _page(unit="U-10"),
        "docs/twice.md": _page(unit="U-1\nunit: U-1"), "docs/below.md": _page(unit="U-2\nmore:\n  unit: U-1"),
        "docs/case.md": _page(unit="u-1"), "docs/list.md": _page(unit="[U-1]"), "docs/double.md": _page(unit='"U-1"'),
        "docs/single.md": _page(unit="'U-1'   # the unit", eol="\r\n"), "docs/other-gone.md": _page(unit="U-10")}))
    docs = os.path.join(top, "docs")
    for name in ("changed", "other"):
        _put(top, "docs/%s.md" % name, _page(unit="U-1" if name == "changed" else "U-10", body="Changed.\n"))
    for name in ("untracked", "ignored", "staged-new"):
        _put(top, "docs/%s.md" % name, _page())
    _put(top, "docs/staged.md", _page(body="Staged.\n"))
    _fx(top, "add", "docs/staged.md", "docs/staged-new.md")
    _fx(top, "rm", "-q", "--cached", "docs/unlisted.md")
    os.remove(os.path.join(docs, "gone.md"))
    os.symlink("good.md", os.path.join(docs, "link.md"))
    os.symlink("in", os.path.join(docs, "way"))
    os.symlink("nowhere.md", os.path.join(docs, "dangling.md"))
    os.mkfifo(os.path.join(docs, "pipe.md"))

    def why(rel, uid="U-1"):
        return page(top, {"id": uid, "page_path": rel})["why"]
    for word, rels in (
            ("page-missing", (None, "docs/../docs/good.md", "/docs/good.md", "docs//good.md", "docs/.hidden/a.md",
                              "docs/a.txt", "good.md", "docs/gone.md", "docs/none/good.md", "docs/good.md/x.md",
                              "docs/folder.md", "docs/link.md", "docs/way/folder.md", "docs/dangling.md",
                              "docs/pipe.md", "docs/" + "x" * 300 + ".md")),
            ("page-uncommitted", ("docs/changed.md", "docs/staged.md", "docs/staged-new.md", "docs/unlisted.md",
                                  "docs/untracked.md", "docs/ignored.md", "docs/other.md")),
            ("page-id", ("docs/plain.md", "docs/open.md", "docs/no-unit.md", "docs/other-gone.md", "docs/twice.md",
                         "docs/below.md", "docs/case.md", "docs/list.md", "docs/quoted-key.md")),
            (None, ("docs/good.md", "docs/in/folder.md", "docs/double.md", "docs/single.md"))):
        for rel in rels:
            _eq(why(rel), word, "%s" % rel)
    _eq(page(top, {"id": "U-1", "page_path": None}), {"why": "page-missing"}, "a page not taken has its word alone")
    _put(top, "docs/null.md", _page(unit="null"))
    _fx(top, "add", "docs/null.md")
    _fx(top, "commit", "-qm", "null")
    _eq(why("docs/null.md", "null"), None, "an id is compared as it is written")
    for rel, mode, shut in (("good.md", 0o644, 0), ("shut", 0o755, 0), ("shut", 0o755, 0o444)):
        path = os.path.join(docs, rel)
        os.chmod(path, shut)
        try:
            if os.access(path, os.X_OK if shut else os.R_OK):
                print("     page_states: this user passes mode %o, so docs/%s is not tested as unreadable" % (shut, rel))
            else:
                _eq(why("docs/good.md" if rel == "good.md" else "docs/shut/page.md"), "page-unreadable",
                    "docs/%s, mode %o" % (rel, shut))
        finally:
            os.chmod(path, mode)
    # A clean filter git must run and cannot, over a page whose time of its last write is not the index's.
    _fx(top, "config", "filter.tool.clean", os.path.join(tmp, "no-such-tool"))
    _fx(top, "config", "filter.tool.required", "true")
    os.utime(os.path.join(docs, "filtered.md"), (1, 1))
    _put(top, BL.BACKLOG_PATH, _backlog(_unit("U-0", page="docs/filtered.md"), _unit("U-1", page="docs/good.md"),
                                        sources="  - { repo: example-webapp, path: /w/a }"))
    _eq(why("docs/filtered.md"), "page-unreadable", "a page whose filter git cannot run")
    _eq(why("docs/good.md"), None, "the page beside it")
    _eq(_pages(top), _ok(finished=2), "a run over both")
    _put(top, ".git/index", "no index")
    _eq((why("docs/good.md"), why("docs/gone.md"), why("docs/other.md")),
        ("page-unreadable", "page-missing", "page-unreadable"), "where git answers for no page")
    _eq(_pages(top), _ok(finished=2), "a run where git answers for no page")


def case_pages_needs(tmp):
    """What a run needs of the source repositories and the specs repository: the sources[] entries a chosen page's code
    evidence names, each by its index in the whole list, with whether its repository is a code one; the path of each
    entry a decision or release surface names; and whether a chosen page rests on an ard.md. A page not taken, or not
    chosen, needs nothing, and neither does a name that two entries hold, or none."""
    def ev(repo, path="x.py"):
        return "\n  - { kind: code, repo: %s, path: %s, ref: %s }" % (repo, path, OID_A)
    doc = "\n  - { kind: artifact, path: specifications/PRD-1/%s, ref: " + OID_B + " }"

    def rows(*pairs):
        return "".join("  - { repo: %s, path: %s }\n" % pair for pair in pairs)
    sources = "  - out of form\n" + rows(
        ("web", "/w/web"), ("api", "/w/api"), ("twice", "/w/t1"), ("specs", "/w/specs"), ("twice", "/w/t2"),
        ("unused", "/w/unused"), ("only-decision", "/w/od"), ("no-path", "null"), ("specs-too", "/w/specs"),
        ("caf\u00e9", "/w/caf\u00e9"))

    def surface(uid, kind, *repos):
        return "  - id: %s\n%s    evidence:%s\n" % (uid, "    kind: %s\n" % kind if kind else "", "".join(
            "\n      - { repo: %s, path: x }" % r for r in repos) or " []")
    surfaces = (surface("s1", "task", "web", "unused", "api")
                + surface("s2", "decision", "specs", "api", "only-decision")
                + surface("s3", "release", "specs", "specs-too")
                + "  - id: s4\n    kind: concept\n    evidence: no-path\n" + surface("s5", "service", "caf\u00e9"))
    pages = {"both": ev("web") + ev("api") + ev("web", "y.py"), "ard": doc % "ard.md",
             "notes": doc % "release-notes.md",
             "names": ev("twice") + ev("nowhere") + ev("null") + ev("only-decision") + ev("no-path"),
             "accent": ev("caf\u00e9"), "dashboard": doc % "dashboard.md", "code-ard": ev("web", "x/ard.md"),
             "not-taken": ev("unused") + doc % "ard.md", "drafted": ev("unused") + doc % "ard.md", "none": " []",
             "bad": "\n  - { kind: artifact, repo: unused, path: x/ard.md, path: y }\n  - " + FLOW_CODE.replace(
                 "example-webapp", "web").replace(OID_A, "main")}
    files = {"docs/%s.md" % k: _page(text, unit="U-x" if k == "not-taken" else k) for k, text in pages.items()}
    units = [_unit(k, "drafted" if k == "drafted" else "published", "docs/%s.md" % k) for k in pages]
    top = _docs(tmp, dict(files, **{BL.BACKLOG_PATH: _backlog(*units, sources=sources, surfaces=surfaces)}))
    specs = ["/w/api", "/w/specs", "/w/od"]
    web, api = ({"source": 1, "repo": "web", "path": "/w/web", "code": True},
                {"source": 2, "repo": "api", "path": "/w/api", "code": False})
    odd = [{"source": 7, "repo": "only-decision", "path": "/w/od", "code": False},
           {"source": 8, "repo": "no-path", "path": None, "code": False}]
    accent = {"source": 10, "repo": "caf\u00e9", "path": "/w/caf\u00e9", "code": True}
    for ids, want in (([], _ok(finished=10, sources=[web, api] + odd + [accent], specs_paths=specs, specs=True)),
                      (["accent"], _ok(finished=1, sources=[accent], specs_paths=specs)),
                      (["dashboard"], _ok(finished=1, specs_paths=specs)),
                      (["code-ard"], _ok(finished=1, sources=[web], specs_paths=specs)),
                      (["both"], _ok(finished=1, sources=[web, api], specs_paths=specs)),
                      (["ard"], _ok(finished=1, specs_paths=specs, specs=True)),
                      (["notes", "none", "not-taken"], _ok(finished=3, specs_paths=specs)),
                      (["names"], _ok(finished=1, sources=odd, specs_paths=specs)),
                      (["bad"], _ok(finished=1, sources=[web], specs_paths=specs)),
                      (["drafted"], _ok(specs_paths=specs, other_status={"drafted": "drafted"}))):
        _eq(_pages(top, *ids), want, "pages of %s" % (ids or "every unit"))


def case_pages_specs_untold(tmp):
    """specs_paths holds null, once and last, wherever the path of the specs repository's entry could not be told, so
    that a caller with no specs path of its own admits no clone; and code is true for a repository the five code kinds
    name and no decision or release surface does (backlog-run.md section 5, steps 2 and 5)."""
    text = _page("".join("\n  - { kind: code, repo: %s, path: x, ref: %s }" % (r, OID_A) for r in ("web", "api")))
    top = _docs(tmp, {"docs/a.md": text})
    task = "  - id: t\n    kind: task\n    evidence:\n      - { repo: web, path: x }\n"
    base = "  - { repo: web, path: /w/web }\n  - { repo: api, path: /w/api }\n  - { repo: specs, path: /w/specs }\n"

    def told(sources, *surfaces):
        _put(top, BL.BACKLOG_PATH, _backlog(_unit("U-1", page="docs/a.md"), sources=sources,
                                            surfaces="".join(surfaces)))
        got = _pages(top)
        return got["specs_paths"], [s["repo"] for s in got["sources"] if s["code"]]

    def surface(kind, evidence="\n      - { repo: specs, path: x }"):
        return "  - id: d\n%s    evidence:%s\n" % (kind and "    kind: %s\n" % kind, evidence)
    nowhere = "\n      - { repo: nowhere, path: x }"
    for what, got, want in (
            ("nothing amiss", told(base, task, surface("decision")), (["/w/specs"], ["web"])),
            ("no specs surface", told(base, task), ([], ["web"])),
            ("a named entry with no path", told(base.replace(", path: /w/specs", ""), task, surface("release")),
             ([None], ["web"])),
            ("one path told and one not", told(base.replace("/w/api", "null"), surface(
                "decision", "\n      - { repo: api, path: x }\n      - { repo: specs, path: x }")),
             (["/w/specs", None], [])),
            ("evidence in another form", told(base, task, surface("decision", " [{ repo: specs, path: x }]")),
             ([None], ["web"])),
            ("an entry of it in another form", told(base, task, surface(
                "release", "\n      - { repo: specs, path: x }\n      - x")), ([None], ["web"])),
            ("a task's evidence in another form", told(base, task, surface("task", " specs")), ([], ["web"])),
            ("no kind", told(base, task, surface("")), ([None], ["web"])),
            ("a kind twice", told(base, task, surface("decision\n    kind: decision")), ([None], ["web"])),
            ("no kind there is", told(base, task, surface("Decision")), ([None], ["web"])),
            ("a name no entry holds", told(base, task, surface("decision", nowhere)), ([], ["web"])),
            ("the same, an entry out of form", told(base + "  - x\n", task, surface("decision", nowhere)),
             ([None], ["web"])),
            ("the same, an entry with no repo", told(base + "  - { path: /w/x }\n", task, surface("decision", nowhere)),
             ([None], ["web"])),
            ("an entry out of form, each name held", told(base + "  - x\n", task, surface("decision")),
             (["/w/specs"], ["web"])),
            ("surfaces that cannot be read", told(base, task, "  - s\n"), ([None], [])),
            ("a repository of both", told(base, task, surface("decision", "\n      - { repo: web, path: x }")),
             (["/w/web"], [])),
            ("a kind of no code", told(base, task.replace("task", "tutorial")), ([None], []))):
        _eq(got, want, what)
    for kind in ("role", "task", "concept", "reference", "service"):
        _eq(told(base, task.replace("task", kind)), ([], ["web"]), kind)


def case_bad_args(tmp):
    """Every argument the program cannot take: exit 2, stdout empty, one fixed line that repeats none of it, and no git
    call. A --repo that is no repository's top level is told by git, and is not run either."""
    top = _docs(tmp, {BL.BACKLOG_PATH: _backlog(_unit("U-1")), "docs/a.md": "x\n"})
    for argv, why in (((), BL.WHY_USAGE), (("page", "--repo", top), BL.WHY_USAGE), (("pages",), BL.WHY_USAGE),
                      (("pages", "--repo"), BL.WHY_USAGE), (("pages", "--repo", ""), BL.WHY_USAGE),
                      (("pages", "--repo=" + top), BL.WHY_USAGE), (("--repo", top, "pages"), BL.WHY_USAGE),
                      (("pages", "--repo", top, "--repo", top), BL.WHY_USAGE),
                      (("pages", "--repo", top, "--id"), BL.WHY_USAGE), (("pages", "--repo", top, "U-1"), BL.WHY_USAGE),
                      (("pages", "--repo", top, "--id=U-1"), BL.WHY_USAGE),
                      (("pages", "--repo", top, "--id", "-x"), BL.WHY_USAGE),
                      (("pages", "--repo", top, "--work", tmp), BL.WHY_USAGE), (("--selftest", "x"), BL.WHY_USAGE),
                      (("pages", "--repo", top, "--id", "../x"), BL.WHY_ID),
                      (("pages", "--repo", top, "--id", "-1"), BL.WHY_ID),
                      (("pages", "--repo", top, "--id", "U-1", "--id", "U-1\n"), BL.WHY_ID),
                      (("pages", "--repo", os.path.join(tmp, "none"), "--id", "U 1"), BL.WHY_ID),
                      (("pages", "--repo", os.path.join(tmp, "none")), BL.WHY_REPO),
                      (("pages", "--repo", os.path.join(top, "docs", "a.md")), BL.WHY_REPO),
                      (("pages", "--repo", os.path.join(top, "docs")), BL.WHY_NOT_TOP),
                      (("pages", "--repo", tmp), BL.WHY_NOT_TOP)):
        _eq(_call(*argv), (2, "", "drift-compare: not run (%s)\n" % why), "%r" % (argv,))
        _eq(BL._IO["git"], 1 if why == BL.WHY_NOT_TOP else 0, "%r: git calls" % (argv,))
    read = BL._read_backlog
    BL._read_backlog = lambda top: {}["a page's own text"]
    try:
        _eq(_call("pages", "--repo", top), (2, "", "drift-compare: not run (%s)\n" % BL.WHY_INTERNAL), "a defect here")
    finally:
        BL._read_backlog = read


def _tree(top):
    """{path: (mode, time of its last write, bytes)} of everything under `top`, the .git folder in it too."""
    out = {}
    for folder, dirs, files in os.walk(top):
        for path in [os.path.join(folder, name) for name in dirs + files]:
            st = os.lstat(path)
            data = b""
            if os.path.isfile(path):
                with open(path, "rb") as fh:
                    data = fh.read()
            out[os.path.relpath(path, top)] = (st.st_mode, st.st_mtime_ns, data)
    return out


def case_writes_nothing(tmp):
    """Run as a command runs it, `pages` answers and writes nothing: nothing in the documentation repository, its git
    index of stale times among it, nothing beside the program, and nothing in the working folder."""
    top = _docs(tmp, {"docs/a.md": _page("\n  - " + FLOW_CODE), BL.BACKLOG_PATH: _backlog(
        _unit("U-1", page="docs/a.md"), sources="  - { repo: example-webapp, path: /w/a }")})
    os.utime(os.path.join(top, "docs", "a.md"), (1, 1))  # git status would write its index again, to hold this time
    here = os.path.join(tmp, "scripts")
    os.mkdir(here)
    for name in ("drift-compare.py", "backlog-lines.py"):
        shutil.copyfile(os.path.join(HERE, name), os.path.join(here, name))
    before = _tree(tmp)
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
    ran = subprocess.run([sys.executable, os.path.join(here, "drift-compare.py"), "pages", "--repo", top], cwd=tmp,
                         env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
    _eq((ran.returncode, ran.stderr), (0, b""), "run as a command runs it")
    _eq(json.loads(ran.stdout), _ok(finished=1, sources=[{"source": 0, "repo": "example-webapp", "path": "/w/a",
                                                          "code": False}]), "its answer")
    after = _tree(tmp)
    _eq(sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k)), [], "what the run changed")
    os.remove(os.path.join(here, "backlog-lines.py"))
    ran = subprocess.run([sys.executable, os.path.join(here, "drift-compare.py"), "pages", "--repo", top], cwd=tmp,
                         env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
    _eq((ran.returncode, ran.stdout, ran.stderr.count(b"\n"), ran.stderr.startswith(b"drift-compare: not run (")),
        (2, b"", 1, True), "without backlog-lines.py")


def case_front_same_as_verify(tmp):
    """docs-verify.md's frontmatter program, run from that file's own bytes, bounds a page's evidence where this one
    does: against each page of FRONT_FORMS it passes a copy whose block, as this program bounds it, is evidence: [], and
    one whose block is gone, which a bound a line too early or too late would fail; and it fails a copy with a new key
    after that block. A comment at column 0 is left out, where the two differ by intent: there
    that program ends the block, which is safe for it, and here the entries after it would be lost."""
    with open(BL.DV_PATH, encoding="utf-8") as fh:
        text = fh.read()
    close = "' '<copy>' '<top>/<page path>' '<visibility>'"
    _eq(text.count(close), 1, "docs-verify.md holds one program given a copy, a page and a visibility")
    program = text.split(close, 1)[0].rsplit(BL.INLINE_LEAD, 1)[1]
    live, copy = os.path.join(tmp, "page.md"), os.path.join(tmp, "copy.md")
    for name in [n for n in FRONT_FORMS if n != "column-0-comment"]:
        data = FRONT_FORMS[name].encode("utf-8")
        lines = data.split(b"\n")
        front = _front(data)[0]  # its lines counted from the one after the opening ---
        k = next(k for k, line in enumerate(front) if line.startswith("evidence:"))
        end = _evidence_block(front, k)[0]
        for want, held in ((0, lines[:k + 1] + [b"evidence: []"] + lines[end + 1:]),
                           (0, lines[:k + 1] + lines[end + 1:]),
                           (1, lines[:end + 1] + [b"extra: 1"] + lines[end + 1:])):
            _put(tmp, "page.md", data)
            _put(tmp, "copy.md", b"\n".join(held))
            ran = subprocess.run([sys.executable, *BL.INLINE_FLAGS, "-c", program, copy, live, "public"],
                                 stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
            _eq((ran.returncode, ran.stderr), (want, b""), "%s, a copy that should %s" % (
                name, "differ" if want else "pass"))


def case_git_asks_nothing(tmp):
    """Every git call of a run, and one git() makes in a source clone, holds the settings under which git asks a person
    nothing and reaches no remote: a git of the case's own, first on PATH, records each call's and hands it on."""
    top = _docs(tmp, {"docs/a.md": _page("\n  - " + FLOW_CODE), BL.BACKLOG_PATH: _backlog(_unit(
        "U-1", page="docs/a.md"))})
    names = ("GIT_TERMINAL_PROMPT", "GIT_ASKPASS", "SSH_ASKPASS_REQUIRE", "GIT_NO_LAZY_FETCH", "GIT_OPTIONAL_LOCKS",
             "GIT_ALLOW_PROTOCOL")
    _put(tmp, "watch", "#!/bin/sh\n: >'%s'\n" % os.path.join(tmp, "watched"))
    os.chmod(os.path.join(tmp, "watch"), 0o755)
    _fx(top, "config", "core.fsmonitor", os.path.join(tmp, "watch"))
    with contextlib.suppress(FileNotFoundError):
        os.remove(os.path.join(tmp, "watched"))
    log, path = os.path.join(tmp, "log"), os.environ["PATH"]
    _put(tmp, "bin/git", "#!/bin/sh\n{ printf '%%s|' %s; printf '%%s ' \"$@\"; echo; } >>'%s'\nexec '%s' \"$@\"\n" % (
        " ".join('"${%s-unset}"' % n for n in names), log, shutil.which("git")))
    os.chmod(os.path.join(tmp, "bin", "git"), 0o755)
    os.environ["PATH"] = os.path.join(tmp, "bin") + os.pathsep + path
    try:
        _eq(_pages(top)["finished"], 1, "a run")
        _true(git(Clone(top), "rev-parse", "HEAD")[0] == 0, "a call in a source clone")
    finally:
        os.environ["PATH"] = path
    with open(log, encoding="utf-8") as fh:
        calls = fh.read().splitlines()
    _true(len(calls) > 4 and all(c.startswith("0||never|1|0|none|") for c in calls), "each call's settings: %r" % calls)
    asks = [c.split("|")[-1] for c in calls if " -c credential.interactive=false -c core.fsmonitor=false " not in c]
    _eq(asks, [], "calls without credential.interactive=false and core.fsmonitor=false")
    _true(not os.path.exists(os.path.join(tmp, "watched")), "the repository's own core.fsmonitor program did not run")
    _eq([c.split("|")[-1] for c in calls if "safe.bareRepository=explicit" in c],
        ["-c safe.bareRepository=explicit -C %s -c credential.interactive=false -c core.fsmonitor=false rev-parse HEAD "
         % top], "a clone's")


def case_started_in_utf8(tmp):
    """Run as a command runs it, under a locale whose codec is not UTF-8, the program starts itself again in Python's
    UTF-8 mode: a copy of backlog-lines.py that says the mode it is loaded in is loaded in both, and last in that one.
    Under the C locale, and the first single-byte locale this machine has; a leg is skipped, and said so, where
    Python's own file names are UTF-8 there already."""
    for name in ("drift-compare.py", "backlog-lines.py"):
        shutil.copyfile(os.path.join(HERE, name), os.path.join(tmp, name))
    with open(os.path.join(tmp, "backlog-lines.py"), "a", encoding="utf-8") as fh:
        fh.write("\nos.write(2, b'%d ' % sys.flags.utf8_mode)\n")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("LC_", "LANG", "PYTHON"))}
    env.update(PYTHONCOERCECLOCALE="0", PYTHONUTF8="0")
    single = BL._single_byte_locale(env)
    if single is None:
        print("     started_in_utf8: this machine has no single-byte locale, so the leg under one is skipped")
    for name in ["C"] + [n for n in (single,) if n]:
        leg = dict(env, LC_ALL=name, LANG=name)
        mode, codec = subprocess.run([sys.executable, "-c", BL.UTF8_PROBE], env=leg, stdin=subprocess.DEVNULL,
                                     capture_output=True, timeout=60).stdout.split()
        ran = subprocess.run([sys.executable, os.path.join(tmp, "drift-compare.py"), "pages"], cwd=tmp, env=leg,
                             stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
        if mode != b"0" or codec.lower().replace(b"-", b"") == b"utf8":
            print("     started_in_utf8: under %s Python reads file names as UTF-8, so that leg is skipped" % name)
            continue
        _eq((ran.returncode, ran.stdout, ran.stderr[:4]), (2, b"", b"0 1 "), "started under %s" % name)


CASES = (case_pages_finished_only, case_pages_stale_counted, case_pages_named, case_pages_order, case_pages_needs,
         case_pages_specs_untold, case_pages_shape_and_schema, case_backlog_blocks, case_front_forms,
         case_front_out_of_form,
         case_front_same_as_verify, case_page_states, case_bad_args, case_writes_nothing, case_git_asks_nothing,
         case_started_in_utf8)


def selftest():
    # Each case has a directory of its own, which is its HOME and holds its git configuration; no git call of it asks
    # anything, reads the machine's configuration or a credential helper, or finds a repository above that directory.
    # The program's git drops every GIT_ variable of the environment, so these settings stand in BL._ENV.
    saved = {k: os.environ.pop(k, None) for k in ("HOME", "XDG_CONFIG_HOME", "DISPLAY", "WAYLAND_DISPLAY",
                                                  "SSH_ASKPASS")}
    own, failed = dict(BL._ENV), []
    try:
        for fn in CASES:
            name = fn.__name__[len("case_"):]
            with tempfile.TemporaryDirectory() as tmp:
                tmp = os.path.realpath(tmp)
                os.environ["HOME"] = os.environ["XDG_CONFIG_HOME"] = tmp
                BL._ENV.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.path.join(tmp, "gitconfig"),
                               GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="credential.helper", GIT_CONFIG_VALUE_0="",
                               GIT_CEILING_DIRECTORIES=tmp)
                try:
                    fn(tmp)
                    print("ok   " + name)
                except (Exception, SystemExit) as e:  # an argparse exit too is that case failing, and it is named
                    failed.append(name)
                    print("FAIL %s: %s: %s" % (name, type(e).__name__, e))
    finally:
        BL._ENV.clear()
        BL._ENV.update(own)
        for k, v in saved.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v
    if failed:
        print("selftest: FAIL, %d of %d cases, the first %s" % (len(failed), len(CASES), failed[0]))
        return 1
    print("selftest: %d passed" % len(CASES))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
