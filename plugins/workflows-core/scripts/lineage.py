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

finish writes the mark of a finished epic.md, by which another program tells it from a draft a run broke off in and from one
changed since. Scripts beside this one load it by its path: for that mark (marked, fingerprint, unsaved), for a document
without its notes (plain, close), and for many checks in one process, which keeping() makes cheap.
"""

import collections
import contextlib
import functools
import hashlib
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
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS_FILE = os.path.join(HERE, "lineage-kinds.json")

WITHDRAWN = "<withdrawn>"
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


def _parted(text):
    """(the frontmatter's lines, the text after it), its byte order mark and its CRs taken off."""
    text = text.removeprefix("\ufeff").replace("\r\n", "\n")
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[4:end].split("\n"), text[end + 5:]
    return [], text


def _strip_frontmatter(text):
    return _parted(text)[1]


_FIELD = re.compile(r"([A-Za-z_][\w-]*):(?:\s+(.*)|\s*)$")


def _scalar(value):
    """A frontmatter value as its text, its quotes and a comment taken off; "" for null."""
    m = re.match(r"\s*([\"'])(.*?)\1\s*(?:#.*)?$", value or "")
    value = m.group(2) if m else re.sub(r"(?:^|\s+)#.*$", "", value or "").strip()
    return "" if value in ("null", "~") else value


def _entries(lines):
    """{id: what else its entry says} of a frontmatter list whose entries each carry an id, as components: does
    (workflows-core:components §5): its kind, code where it names none, and its paths, in no order, the id's own where it names
    none. None where it is written in a form this does not read."""
    out, entry, key = {}, None, None
    for line in lines:
        said, dash = line.strip(), re.match(r"\s*-\s+", line)
        if not said or said.startswith("#"):
            continue
        col = len(line) - len(line.lstrip())
        if dash and (entry is None or col <= entry[0]):
            entry = (col, {})
            out[len(out)] = entry[1]
            said = line[dash.end():].strip()
        elif entry is None:
            return None
        elif dash and key is not None:
            entry[1][key].append(_scalar(line[dash.end():]))
            continue
        m = _FIELD.match(said)
        if not m:
            return None
        key, value = m.group(1), m.group(2) or ""
        flow = re.match(r"\s*\[(.*)\]\s*(?:#.*)?$", value)
        entry[1][key] = [_scalar(v) for v in flow.group(1).split(",") if v.strip()] if flow else [v for v in [_scalar(value)] if v]
    named = {}
    for fields in out.values():
        ident = " ".join(fields.pop("id", []))
        if not ident:
            return None
        own = ident.partition(":")[2]
        said = {"kind": fields.pop("kind", None) or ["code"], "paths": sorted(fields.pop("paths", None) or [own]), **fields}
        named[ident] = "; ".join("%s: %s" % (k, ", ".join(v)) for k, v in said.items())
    return named


def _front(kind, text):
    """§<key> -> its value, of each frontmatter key the kind row counts (front), one with no value left out; of a list of
    entries, §<key>/<id> -> what each says, or the whole of it where its entries cannot be read apart."""
    held, key, out = {}, None, {}
    want = kinds()[kind].get("front") or {}
    for line in _parted(text)[0] if want else ():
        m = _FIELD.match(line)
        if m:
            key = m.group(1)
            held[key] = [m.group(2) or ""]
        elif key is not None:
            held[key].append(line)
    for key, shape in want.items():
        first, *rest = held.get(key) or [""]
        whole = _norm([_scalar(first)] + rest)
        entries = _entries(rest) if shape == "entries" and not _scalar(first) else None
        if entries is not None:
            out.update((f"§{key}/{ident}", said) for ident, said in entries.items())
        elif whole and whole not in ("[]", "none"):
            out["§" + key] = whole
    return out


def _norm(lines):
    return " ".join(" ".join(lines).split())


def items(kind, text, waits=True):
    """Item key -> normalised live content, with the story whose label it stands under after a NUL (_text_of). A not-live
    item maps to WITHDRAWN and its nested items are omitted. Text outside every item is keyed per '## ' section as '§<heading>' ('§header'
    before the first), save a section the kind row drops; an ignored field's lines are left out, and so are a rule
    between two sections and a label, which stand beside items and are no item's text. So are the lines of an epic.md that say what
    its Epic waits for, save with waits=False (_lines_of)."""
    return _items(kind, text, waits)[0]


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


def _code(kind, lines):
    """The indexes of a document's lines inside a code block (_coded), by its kind row: an item, and a section the row names,
    end one left open."""
    row = kinds()[kind]
    starts = [re.compile(it["start"]) for it in row["items"]]
    named = [re.compile(p) for p in [*row["notes"], *(row.get("drop_sections") or []), *("^%s$" % re.escape(n) for n in row.get("section_altitude") or ())]]
    return _coded(lines, lambda ln: any(rx.search(ln) for rx in starts) or any(rx.search(t) for rx in named for t in (ln, ln.lstrip("#").strip())))


_LINES = {}  # {a file's name: its module}


def _lines_module(file, knows):
    """A module beside this script that knows some of the lines of a document, <knows>: loaded at the first document that can hold one."""
    if file not in _LINES:
        path = os.path.join(HERE, file)
        spec = importlib.util.spec_from_file_location(file[:-3], path)
        module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(module)
        except Exception as exc:
            raise LineageError(f"{path}, which knows {knows}, cannot be loaded: {exc}")
        _LINES[file] = module
    return _LINES[file]


def _fixed_lines():
    return _lines_module("fixed_lines.py", "the lines that count in no comparison")


def _dependency_lines():
    return _lines_module("dependency_lines.py", "the lines that say what an Epic waits for")


def blanked(kind, text):
    """A document's text with each line emptied in which its Epic speaks about a request or a need (workflows-core:epic-requests),
    and no line taken out, for a kind whose row says that it holds such lines; the text as it is for any other. The words of such a
    line are repeated from another Epic, or for one, so they are no text of the document's own: no change of it, no note and no id."""
    return _fixed_lines().blank(text) if (kinds().get(kind) or {}).get("fixed_lines") else text


def _noted(kind, lines, code):
    """The indexes of a document's lines in the sections its kind row calls notes, each heading among them. This is the one place
    that finds them: what stands there is beside the document's own text, whoever wrote it, so it is no item of it (_items), and
    an id in it is none the document cites (_own)."""
    notes, out, depth = [re.compile(p) for p in kinds()[kind]["notes"]], set(), None
    for i, line in enumerate(lines):
        h = None if i in code else HEADING.match(line)
        if h and (depth is None or len(h.group(1)) <= depth):
            depth = len(h.group(1)) if any(rx.search(line) for rx in notes) else None
        if depth is not None:
            out.add(i)
    return out


_POINT = re.compile(r"(?P<at>[ \t]*)(?:[-*+]|[0-9]+[.)])[ \t]+(?:\[(?P<box>[ xX])\][ \t]+)?(?P<said>.*)")


def points(path, text, notes):
    """[(line, its words)] of a document's open points: every open `- [ ]` of it or, with <notes>, each in a section of notes, and each
    plain bullet that opens at the margin there. A point takes along what is indented beneath it. A request, an answer or a need of an
    Epic (blanked) is none: epic-requests.py reads those, and epic-report.py the requests among them."""
    kind = kind_of(path)
    text = blanked(kind, text)
    lines = _strip_frontmatter(text).split("\n")
    above = text.replace("\r\n", "\n").count("\n") + 1 - len(lines)
    code = _code(kind, lines) if kind else set()
    among = (_noted(kind, lines, code) if kind else ()) if notes else range(len(lines))
    out, held = [], None  # held: the point the next line can belong to, by its indent
    for i, line in enumerate(lines):
        m = _POINT.match(line) if i in among and i not in code else None
        at = len(line) - len(line.lstrip())
        if m and (m["box"] == " " or notes and not m["box"] and not at):
            held = at
            out.append([above + i + 1, m["said"]])
        elif held is None or not line.strip() or at <= held:
            held = None
        elif not (m and m["box"]):
            out[-1][1] += " " + line.strip()
    return out


def _new_notes(specs, ref, doc, read):
    """[{path, line, text}] of each note (points) that ref's copy of an input holds and the copy the run read, by <read>, {path: its
    blob}, does not: what another run left meanwhile. Of the documents in doc's own folder alone: a note on another folder's is that
    folder's to take up. A copy the clone lacks tells none."""
    folder, out = os.path.dirname(os.path.relpath(os.path.abspath(doc), os.path.abspath(specs))).replace(os.sep, "/"), []
    for path, blob in read.items():
        now = _blob_at(specs, ref, path) if os.path.dirname(path) == folder else None
        old, new = (_cat_blob(specs, b) if now not in (None, blob) else None for b in (blob, now))
        if old is not None and new is not None:
            had = {" ".join(said.split()) for _, said in points(path, old, True)}
            out += [{"path": path, "line": n, "text": said} for n, said in ((n, " ".join(t.split())) for n, t in points(path, new, True)) if said not in had]
    return out


def _own(kind, body):
    """A document's body less its notes (_noted) and the lines in which its Epic speaks with another one (blanked)."""
    lines = blanked(kind, body).split("\n")
    noted = _noted(kind, lines, _code(kind, lines))
    return "\n".join(line for i, line in enumerate(lines) if i not in noted)


def _notes_name(kind, body):
    """The id paths a document's notes (_noted) name, of those written in a form that can be read, less the lines in which its Epic
    speaks with another one (blanked). Whose each is nobody can tell: a note can be the Epic's own open question, or another Epic's
    request."""
    lines = blanked(kind, body).split("\n")
    said = "\n".join(lines[i] for i in sorted(_noted(kind, lines, _code(kind, lines))))
    return {(n,) for n in _named(said)} | {p for c in _CITED.findall(said) for p in _id_paths(c)}


def _key_col(line):
    return len(line) - len(line.lstrip(" -"))


_TICK = re.compile(r"^(\s*[-*]\s+)\[[ xX]\]\s+")
_LINK = re.compile(r"\[[^\[\]]*\]\(([^()\s]*)\)")
_MARKS = r"\0(?:\s*(?:[,;/&]|and\b)?\s*\0)*"  # one link left out, or several and what joins them


def _without_links(line, rx):
    """A line less each link whose address rx matches, and less what joins it to its sentence: `x ([CWE-89](…)).` is `x.`"""
    line = _LINK.sub(lambda m: "\0" if rx.search(m.group(1)) else m.group(0), line)
    if "\0" not in line:
        return line
    line = re.sub(r"\s*\((?:\s*(?:see(?: also)?|cf\.?))?\s*%s\s*\)" % _MARKS, "", line)
    line = re.sub(r"(:\*\*\s*)%s\s*[,;:\u2014\u2013-]?\s*" % _MARKS, r"\1", line)
    return re.sub(r"\s*(?:[,;:\u2014\u2013-]|\band\b)?(?:\s*\b(?:see(?: also)?|cf\.?))?\s*%s" % _MARKS, "", line)


def _items(kind, text, waits=True):
    """items() and, for a kind whose row carries item_altitude, item key -> its altitude ('' for a
    live item carrying none), and the keys of the items every regex of the row's item_quiet matches.
    Both are read only at the column of the item's own id key, so a block-scalar line inside another
    field is never taken for one. The frontmatter keys the row counts stand among the items (_front)."""
    held, under, alts, quiet = _lines_of(kind, text, waits)
    out = {key: val if isinstance(val, str) else _norm(val) + (f"\0{under[key]}" if key in under else "") for key, (val, _) in held.items()}
    return {**{k: v for k, v in out.items() if v != ""}, **_front(kind, text)}, alts, quiet


def _said(kind, text):
    """Item key -> what items() compares it by, in the lines it stands in, the story whose label it stands under above them; of
    an item not live, its own line, which says what became of it."""
    held, under, _, _ = _lines_of(kind, text)
    out = {key: said if val == WITHDRAWN else (f"(listed under {under[key]})\n" if key in under else "") + "\n".join(val).strip("\n")
           for key, (val, said) in held.items()}
    return {**out, **_front(kind, text)}


@functools.lru_cache(maxsize=1024)  # one check compares the same long documents hundreds of times; no caller changes what it is given
def _lines_of(kind, text, waits=True):
    """({item key: (its lines, or WITHDRAWN, and then the line that marks it)}, item key -> the story it stands under, and the
    altitudes and the quiet items of _items). The lines in which two Epics speak with each other are in none of them (blanked), nor, where
    the kind row says that a document holds some, are those that say what an Epic waits for, save with waits=False: what it waits for is
    read from its epic.md each time, and a change there changes no requirement. No other reading of a document leaves the latter out, so
    an id on one stays one that the Epic cites."""
    row = kinds()[kind]
    not_live = re.compile(row["not_live"]) if row.get("not_live") else None  # a marker on an item's own opening line
    unlinked = re.compile(row["ignore_links"]) if row.get("ignore_links") else None
    alt_rx = re.compile(row["item_altitude"]) if row.get("item_altitude") else None
    alts = {}
    quiet_rx = [re.compile(p) for p in row.get("item_quiet") or []]
    met = {}  # item key -> which of quiet_rx a line of it matched
    key_col = None
    starts = [(it["level"], re.compile(it["start"])) for it in row["items"]]
    sec_alt = row.get("section_altitude") or {}
    marked = {}  # item key -> the line that marks it not live
    drop = [re.compile(p) for p in row.get("drop_sections") or []]
    fields = row.get("ignore_fields") or []
    field_rx = re.compile(r"^\s*(?:-\s+)?(?:%s):" % "|".join(map(re.escape, fields))) if fields else None
    skipping = False  # inside an ignored field: its continuation lines run past the key column
    ignore = [re.compile(p) for p in row["ignore_lines"]]
    label_rx = re.compile(row["label"]) if row.get("label") else None
    label, under = None, {}  # the story the last label line named, and item key -> the one it stands under
    buckets = {}
    order = []
    stack = []  # [(level, id)]
    section = "§header"
    current = section
    dead_level = None  # inside a not-live item at this level

    def put(key, line):
        if key is None:  # a dropped section's own text
            return
        if key not in buckets:
            buckets[key] = []
            order.append(key)
        if line is not None and buckets[key] != WITHDRAWN:  # an item marked so stays so where its id opens a line again
            buckets[key].append(_without_links(line, unlinked) if unlinked and key.startswith("[") else line)

    less = [blanked(kind, text)] + ([_dependency_lines().blank(text)] if waits and row.get("waits") else [])  # each reads the text as it stands
    whole, *less = (_strip_frontmatter(t).split("\n") for t in (text, *less))
    emptied = {i for i, line in enumerate(whole) if any(t[i] != line for t in less)}
    lines = ["" if i in emptied else line for i, line in enumerate(whole)]
    code = _code(kind, lines)
    noted = _noted(kind, lines, code)
    for i, line in enumerate(lines):
        if i in noted or i in emptied:
            continue
        h = None if i in code else HEADING.match(line)
        depth = len(h.group(1)) if h else None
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
            if not_live and not_live.search(line):
                buckets[current], marked[current] = WITHDRAWN, line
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
        put(current, _TICK.sub(r"\1", line) if row.get("ticks") else line)
    return {key: (buckets[key], marked.get(key)) for key in order}, under, alts, {k for k, n in met.items() if quiet_rx and len(n) == len(quiet_rx)}


def _in_order(keys):
    """The keys as a person counts them: [CD#9] before [CD#10], which text sorts the other way round."""
    return sorted(keys, key=lambda k: ([int(t[:999]) if n % 2 else t for n, t in enumerate(re.split("([0-9]+)", k))], k))


def _text_of(value):
    """An item's own text, of a value items() gives."""
    return value.split("\0", 1)[0]


def compare(kind, old_text, new_text, altitude=None, skip=frozenset(), waits=True):
    """Which live items were added, changed or withdrawn between two copies of a document. With an
    altitude (the downstream's), an item — or a section the kind row gives an altitude — whose
    every live copy carries another altitude is left out; an item carrying none, and text outside
    every item in a section with none, always count. With an altitude, an item the new copy holds that
    is quiet (the row's item_quiet) in each copy holding it is left out too: it asks nothing of the
    downstream. An item whose key is in skip is left out. With waits=False, a line of an epic.md that says what its Epic waits for
    counts as any other does (_lines_of)."""
    (old, old_alt, old_quiet), (new, new_alt, new_quiet) = _items(kind, old_text, waits), _items(kind, new_text, waits)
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
    return _moved_items(old, new)


def _moved_items(old, new):
    """Which keys were added, changed or withdrawn from one items() to another."""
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


def plain(path, data):
    """A document's bytes without the notes other commands write into it: the sections, lines, ticks and links its kind's
    row leaves out of a comparison, and the lines in which two Epics speak about a request or a need. Its frontmatter is kept as it
    stands, and so are the lines that say what an Epic waits for, and all of a document of no kind. For whoever asks whether two copies
    differ in more than notes (waiting-versions.py), and for the mark of a finished epic.md (fingerprint)."""
    text = data.decode("utf-8", "surrogateescape").removeprefix("\ufeff").replace("\r\n", "\n")
    body, kind = _strip_frontmatter(text), kind_of(path)
    if kind is None:
        return text.encode("utf-8", "surrogateescape")
    row = kinds()[kind]
    notes, ignored, starts = ([re.compile(p) for p in found] for found in (row["notes"], row["ignore_lines"], [i["start"] for i in row["items"]]))
    links = re.compile(row["ignore_links"]) if row.get("ignore_links") else None
    lines = blanked(kind, body).split("\n")
    code = _code(kind, lines)
    kept, inside, item = [], None, False  # inside a section of notes: the level of its heading; item: below an item's first line
    for i, line in enumerate(lines):
        heading = None if i in code else HEADING.match(line)
        level = len(heading.group(1)) if heading else None
        if inside is not None and (level is None or level > inside):
            continue
        inside = level if level is not None and any(rx.search(line) for rx in notes) else None
        if inside is not None or i not in code and RULE.match(line):
            continue
        opens, section = any(rx.search(line) for rx in starts), level is not None and level <= 2
        if not (opens or section) and any(rx.search(line) for rx in ignored):
            continue
        item = opens or item and not section
        line = _without_links(line, links) if links and item else line
        kept.append(_TICK.sub(r"\1", line) if row.get("ticks") else line)
    return (text[:len(text) - len(body)] + "\n".join(kept)).encode("utf-8", "surrogateescape")


def close(data):
    """A text's lines that are not blank: what is left out of one can leave a blank line behind."""
    return [line for line in data.split(b"\n") if line.strip()]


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


_ANSWERS = {}  # {a repository's path: {a call: what git answered}}, while keeping() runs for it
_BY_ID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})(?:[:^].*)?", re.S)  # a revision that opens with an object's full id, which names the same object always


def _settled(sub, *args):
    """Whether git's answer to a call can be no other a moment later: it reads objects, and each revision it names opens with a full id."""
    named = [a for a in (args[:args.index("--")] if "--" in args else args) if not a.startswith("-")]
    return sub in ("cat-file", "log", "ls-tree", "rev-parse") and bool(named) and all(map(_BY_ID.fullmatch, named))


@contextlib.contextmanager
def keeping(specs):
    """Within it, what git answers about objects named by their full ids is kept, for as many calls of this module as are made on the
    repository at <specs>, as it is spelled in them: they never change. For a run that checks the documents of many Epics against the same
    ones above them. What a ref names is asked anew each time, and nothing may be fetched meanwhile."""
    outer = _ANSWERS.get(specs)
    _ANSWERS[specs] = {} if outer is None else outer
    try:
        yield
    finally:
        if outer is None:
            del _ANSWERS[specs]


def _git(specs, *args, data=None, settings=()):
    kept = _ANSWERS.get(specs) if data is None and _settled(*args) else None
    if kept is not None and (args, settings) in kept:
        return kept[args, settings]
    gr, read = _inert(specs)
    r = gr.run(read, *args, settings=settings, input=data, capture_output=True)
    if kept is not None:
        kept[args, settings] = r.returncode, r.stdout
    return r.returncode, r.stdout


_AS_SPELLED = ("-c", "core.precomposeunicode=false")  # git on macOS takes a path as it is given


def _blob_at(specs, ref, path):
    """The blob ref holds at path, or None. git on macOS composes a path it is given, and a tree can hold it decomposed,
    or the reverse: a path is asked for as it stands, then in the other forms, the setting that composes it off.
    LineageError where the clone lacks a folder on the way to it, which rev-parse answers as it does an absent path.
    Where ref is a commit's own id the answer never changes, and is kept."""
    if not _BLOB.match(ref):
        return _look_up(specs, ref, path)
    if (specs, ref, path) not in _LOOKED_UP:
        _LOOKED_UP[specs, ref, path] = _look_up(specs, ref, path)
    return _LOOKED_UP[specs, ref, path]


_LOOKED_UP = {}


def _look_up(specs, ref, path):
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


def _composed(path):
    import unicodedata
    return unicodedata.normalize("NFC", path)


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


def _recorded(specs, ref, path, blob, was=()):
    """The text of a copy of path recorded earlier, or None where no commit of ref's holds it, as working-tree bytes never
    committed or a history this clone was not given; LineageError where one does and the clone has not fetched it. was: the
    paths the document stood at before its folder was renamed (_where_now)."""
    text = _cat_blob(specs, blob)
    if text is None and _partial_clone(specs) and blob in _held(specs, ref, path, was=was):
        raise LineageError(_unfetched(specs, path))
    return text


_ROOT = re.compile(r"[A-Z][A-Z0-9_]*-[0-9]+")  # what every key opens with (addressing §1)
_RESERVED = {"brd", "grounding", "interview", "dev-workflows", "design", "attachments", "revisions", "Doc screenshots"}  # addressing §2
_KEY = r"[A-Z][A-Z0-9_]*(?:-[0-9]+)+"  # addressing §1


def _folder_key(specs, ref, folder):
    """The key a folder's carrier asserts at ref (addressing §4): its first document, by name, that says a folder's kind and a
    key; else brd/brd-inventory.md; None where none does."""
    for form in _forms(folder):  # as _blob_at asks for a path: as it stands, and in another form only where the tree holds none so
        rc, out = _git(specs, "ls-tree", "-z", "--name-only", ref, "--", "./" + form + "/", settings=("--literal-pathspecs", *_AS_SPELLED))
        names = sorted(posixpath.basename(n) for n in os.fsdecode(out).split("\0") if n) if rc == 0 else []
        if names:
            folder = form
            break
    for name in [n for n in names if n.endswith(".md")] + ["brd/brd-inventory.md"]:
        blob = _blob_at(specs, ref, f"{folder}/{name}")
        said = {}
        for line in _parted(_text_at(specs, blob, f"{folder}/{name}"))[0] if blob else ():
            m = _FIELD.match(line)
            if m and m.group(1) in ("kind", "key"):
                said[m.group(1)] = _scalar(m.group(2))
        if said.get("kind") in ("brd", "prd", "epic") and re.fullmatch(_KEY, said.get("key", "")):
            return said["key"]
    return None


def _where_now(specs, ref, path, homes=None):
    """Where ref holds the document a record names by this path, in its class: the path itself where ref holds it, or where
    nothing shows another; else its place in the one folder that asserts the key of the folder it stood in, renamed or moved
    since (_home). homes: what one run has found of folders already."""
    names = path.split("/")
    depth = next((n for n, name in enumerate(names) if n and name in _RESERVED), len(names) - 1)  # the folder a key names
    if names[0] != "specifications" or depth < 2 or _blob_at(specs, ref, path):
        return path
    homes, folder = {} if homes is None else homes, "/".join(names[:depth])
    if folder not in homes:
        homes[folder] = _home(specs, ref, folder, homes)
    return "/".join([homes[folder] or folder, *names[depth:]])


def _home(specs, ref, folder, homes):
    """The one folder that asserts at ref the key this one asserted when ref last held it, or None. Where history does not hold
    it, as in a shallow clone, its name has to tell: no key is read out of a name, whose slug can open with a number, so the keys
    the folders assert are held against it, an Epic's against an Epic's, and the longest it opens with is taken, save where a
    number follows that key, since a longer key could have stood there."""
    if None not in homes:  # every folder that can stand for a key (addressing §3), listed once
        rc, out = _git(specs, "ls-tree", "-r", "-d", "-z", "--name-only", ref, "--", "./specifications/", settings=_AS_SPELLED)
        below = [n.split("/")[n.split("/").index("specifications") + 1:] for n in os.fsdecode(out).split("\0") if "specifications" in n.split("/")] if rc == 0 else []
        homes[None] = ["/".join(["specifications", *b]) for b in below if 0 < len(b) <= 3 and not _RESERVED & set(b)]
    old, key, fits = _from_key(posixpath.basename(folder)) or "", _key_then(specs, ref, folder), {}  # fits: a key -> who asserts it
    root, epic = _ROOT.match(old), folder.count("/EPIC-")
    for other in homes[None]:
        name = posixpath.basename(other)
        here = _ROOT.match(_from_key(name) or "")
        near = re.search("(?:^|[-_])%s(?:[-_]|$)" % re.escape(key), name) if key else root and here and root.group() == here.group() and other.count("/EPIC-") == epic
        said = _folder_key(specs, ref, other) if near and _path_in_class(other) else None
        if said and (said == key if key else re.match(re.escape(said) + "(?=[-_]|$)", old)):
            fits.setdefault(said, []).append(other)
    if key is None:
        key = max(fits, key=len, default="")
        if _NUMBERED.match(old[len(key):]):
            return None
    found = fits.get(key, ())
    return found[0] if len(found) == 1 else None


_NUMBERED = re.compile("[-_][0-9]+(?=[-_]|$)")


def _key_then(specs, ref, folder):
    """The key a folder asserted when ref last held a document in it that says one, or None. The ten newest commits of ref's line
    that touch its documents are asked, each as it left them."""
    rc, out = _git(specs, "log", "-10", "--first-parent", "--format=%H", ref, "--",
                   *(f":(glob){f}/{n}" for f in _forms(folder) for n in ("*.md", "brd/brd-inventory.md")), settings=_AS_SPELLED)
    for commit in out.decode().split() if rc == 0 else ():
        key = _folder_key(specs, commit, folder)
        if key:
            return key
    return None


def _from_key(name):
    """A folder's name from its key on, its kind's prefix taken off; None where no key can stand there."""
    m = re.match("(?:(?:BRD|PRD|EPIC)-)?(?=%s)" % _ROOT.pattern, name)
    return name[m.end():] if m else None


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
        name = _composed(posixpath.normpath(os.fsdecode(prefix.removesuffix(b"\n")) + path))  # git on macOS can answer in the other form
        # By the times and the size the index holds, never by the content, which was stored before a filter covered it where
        # it is the blob's own. diff-files looks inside a file written in the second the index was, which those times tell too.
        if name in _composed(os.fsdecode(written)).split("\0") and name not in map(_composed, gr._unwritten(read, os.fsdecode(top.removesuffix(b"\n")), [spec], None)):
            return None
        for record in out.split(b"\0"):
            head, _, held = record.partition(b"\t")
            fields = head.decode("ascii", "replace").split()
            if _composed(os.fsdecode(held)) == name and len(fields) == 4 and fields[0] == "H" and fields[1] != "160000" and fields[3] == "0":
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
                raise LineageError(f"{path}: a filter driver applies to it, and it was written since git last looked at it, or is not tracked, so the blob a commit would store for it cannot be told without running that driver; a git status of your own there settles a file that did not change; where it lists the file, commit it, and start again")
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
    """Beside the document, then over it in one step, its mode kept: a write cut short leaves it as it was."""
    full = _no_link(specs, os.path.abspath(doc))
    part = os.path.join(os.path.dirname(full), ".%s.%s.part" % (os.path.basename(full), os.urandom(4).hex()))
    fh = open(part, "x", encoding="utf-8", newline="")
    try:
        with fh:
            fh.write(text)
        if os.path.exists(full):
            os.chmod(part, os.stat(full).st_mode & 0o7777)
        os.replace(part, full)
    except BaseException:
        os.unlink(part)
        raise


_UNFINISHED = re.compile(r"unfinished[ \t]*:")  # the mark a command writes with a document's first version (document-lineage §1)


def _unfinished(text):
    """Whether the frontmatter of a document that holds no record says that its run is not over."""
    fm, _, _ = _split_frontmatter(text.lstrip("\ufeff"))
    return any(re.match(r"unfinished[ \t]*:[ \t]*[\"']?true\b", line) for line in fm or [])


FINISHED = "finished"  # the key in the head of an epic.md by which the run that wrote its text says that it got to its end (document-lineage §1)
SAVED = ("accepted",)  # the keys there that hold what a run saves of the user's answers: the one list of what the mark does not cover
_MARK = re.compile(r"%s[ \t]*:(.*)" % FINISHED, re.S)


def _head(text):
    """(the lines of a text, how many of them stand before the fence that closes its frontmatter), 0 where it has none. A line keeps its CR."""
    lines = text.split("\n")
    if lines[0].removeprefix("\ufeff").rstrip("\r") != "---":
        return lines, 0
    return lines, next((n for n, line in enumerate(lines[1:], 1) if line.rstrip("\r") == "---"), 0)


def _marks(text):
    """(_head() of a text, the places of the marks of a finished epic.md in it)."""
    lines, end = _head(text)
    return lines, end, [n for n in range(1, end) if _MARK.match(lines[n])]


def unsaved(text):
    """An epic.md's text without the mark of a finished one and without the answers a run saves in its head (SAVED), each with all that
    is set in beneath its key: two texts that are the same here differ in nothing but these."""
    lines, end, marks = _marks(text)
    out, saved = lines[:1], False
    for n in range(1, end):
        line = lines[n]
        if not saved or line[:1] not in (" ", "\t", "-", "\r", ""):  # the line opens a key of the head, or a comment
            saved = any(re.match(r"%s[ \t]*:" % key, line) for key in SAVED)
        if not saved and n not in marks:
            out.append(line)
    return "\n".join(out + lines[max(end, 1):])


def fingerprint(text):
    """What the mark of a finished epic.md holds: the first 16 hexadecimal digits of a SHA-256 over its whole text, less the mark itself and the
    saved answers (unsaved) and less what counts as notes (plain); line ends, blank lines and trailing blanks are made equal. It says that
    the run which wrote this text got to its end, and nothing of who wrote it: nobody may read it as an approval."""
    kept = close(plain("epic.md", unsaved(text).encode("utf-8", "surrogateescape")))
    return hashlib.sha256(b"\n".join(line.rstrip() for line in kept)).hexdigest()[:16]


def marked(text):
    """Whether an epic.md holds one mark of a finished one, and no second, and it fits its text."""
    lines, _, marks = _marks(text)
    return len(marks) == 1 and _scalar(_MARK.match(lines[marks[0]]).group(1)) == fingerprint(text)


def _write_record(specs, doc, upstreams=None, accepted=None):
    """Rewrite only the upstreams:/accepted: blocks of doc's frontmatter, where the first of them
    stood (at its end where neither did), in the frontmatter's own line ending; every other line and
    the body are kept byte for byte, save that a stamp, which gives upstreams, takes the mark `unfinished:` out. None keeps a
    block as is."""
    text = _read(specs, doc)
    mark = "\ufeff" if text.startswith("\ufeff") else ""
    text = text[len(mark):]
    fm, body, eol = _split_frontmatter(text)
    if fm is None:
        fm, body = [], text
    if upstreams is not None:  # the stamp: the document is finished
        fm = [line for line in fm if not _UNFINISHED.match(line)]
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


def stamp(specs, ref, doc, captured, shown=None, go_on=()):
    """Write upstreams: from a capture; carry forward each accepted entry still current at ref, under the path its document
    stands at now. shown: what the run's last moved call wrote. An input it asks about, whose capture still names the copy the run
    had read, is a LineageError with nothing written, unless go_on names it: nobody has answered yet, as where one shell call
    makes both calls, or the answer was to take the change in and that input was never captured again."""
    asked = {m["path"]: m["read"]["blob"] for m in shown["moved"] if not m.get("amended")} if shown else {}
    open_ = [e["path"] for e in captured if asked.get(e["path"]) == e["blob"] and e["path"] not in go_on]
    if open_:
        raise LineageError(f"moved during the run, and not answered for: {', '.join(open_)}; nothing was written: show and ask as document-lineage section 8 step 4 says, "
                           "then stamp with the input captured again, or named by --go-on")
    found, _ = read_record(_read(specs, doc))
    carried, dropped = [], []
    for e in found["accepted"]:  # a path outside its class is dropped unread (document-lineage §1)
        here = _where_now(specs, ref, e["path"]) if e.get("blob") and _path_in_class(e["path"]) else None
        (carried if here and _blob_at(specs, ref, here) == e["blob"] else dropped).append(dict(e, path=here or e["path"]))
    _write_record(specs, doc, upstreams=[{"path": c["path"], "blob": c["blob"], "version": c.get("version")} for c in captured],
                  accepted=carried)
    return {"stamped": doc, "carried": carried, "dropped": dropped}


def finish(specs, docs):
    """Write into the head of each epic.md the mark of a finished one (fingerprint), in the place of the one it had, else as the head's last
    line, in the line ending of the fence that opens it; every other byte is kept. Each text is read and worked out before the first is
    written, so that a document of another kind, or one that cannot be read, leaves every one as it was."""
    texts = {}
    for doc in dict.fromkeys(docs):
        if kind_of(doc) != "epic":
            raise LineageError(f"{doc} is no epic.md, and no other document holds the mark of a finished one; nothing was written")
        try:
            text = _read(specs, doc)
        except UnicodeDecodeError:
            raise LineageError(f"{doc} is no valid UTF-8; nothing was written")
        lines, end, marks = _marks(text)
        if not end:
            raise LineageError(f"{doc} has no frontmatter to hold the mark; nothing was written")
        at, cr = marks[0] if marks else end, "\r" if lines[0].endswith("\r") else ""
        rest = [line for n, line in enumerate(lines) if n not in marks]
        with_mark = lambda held: "\n".join([*rest[:at], f"{FINISHED}: {held}{cr}", *rest[at:]])
        texts[doc] = with_mark(fingerprint(with_mark("")))
    for doc, text in texts.items():
        _write(specs, doc, text)
    return {"finished": list(texts)}


_NAMED = {"implementation.md": ("specification.md", "design.md"), "_conformance.md": ("prd.md", "epic.md", "specification.md", "design.md"),
          "decisions.md": ("grounding/code-grounding.md", "grounding/design-grounding.md")}  # a document that can record no upstreams -> those beside it its run's check names
_UNNAMED = {"design.md": ("epic", "threat-model")}  # a document -> the kinds it records that its run's check does not name (/dev-workflows:design)


def _looked_at(specs, ref, rel):
    """The documents beside rel, which records no upstreams, that its run's check names (_NAMED). A PRD's own design is one of a
    _conformance.md's only where the PRD's threat model stands (/dev-workflows:conformance Phase 0 step 4)."""
    folder, name = posixpath.split(rel)
    names = () if rel.startswith("../") else _NAMED.get(name, ())
    if name == "_conformance.md" and names and not _in_epic(specs, ref, folder) and not _blob_at(specs, ref, folder + "/threat-model.md"):
        names = [n for n in names if n != "design.md"]
    return [posixpath.join(folder, n) for n in names]


def _above(specs, ref, text, now, unnamed=()):
    """The documents a document of this text was built on, up its record's chain at ref -- what an acceptance it holds is
    about -- or None where it carries no record, as implementation.md and _conformance.md, whose acceptances are about the
    documents beside them their run's check names and what those were built on (_looked_at). Each stands under the path ref holds it
    at now. One of a kind in unnamed counts only where another of them was built on it."""
    found, has = read_record(text)
    if not has:
        return None
    seen, todo = set(), [e["path"] for e in found["upstreams"] if not unnamed or kind_of(e["path"] or "") not in unnamed]
    while todo:
        path = todo.pop()
        path = now(path) if _path_in_class(path) else None
        if path is None or path in seen:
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


HOWS = ("added", "changed", "withdrawn")
_NEW = object()  # in place of a recorded copy: the document has none


def check(specs, ref, docs, output=None, accepted_from=(), disk=True):
    """Walk from docs (paths relative to specs) up recorded upstreams through covered kinds. An upstream whose folder was
    renamed since is read where it stands now (_where_now), and named so. A link
    counts as accepted where a document in accepted_from built on the link's downstream (_above), or kept beside one that is
    (_looked_at), or output (speaks), records it accepted — read from disk, or at ref where it is not on disk, or wherever disk is off — and one whose upstream moved again since is
    judged by what moved after the newest copy accepted. An acceptance speaks for the Epic it was given for, as that Epic then
    read (_epic_then): an item that moved before it and concerns the Epic only as the Epic now reads is listed again, and
    `taken` names it. A ref that does not resolve is an error. walked lists
    every document the walk reached: each of docs, and each upstream a record it read names, wherever
    the ref holds that upstream. Each stale link carries `touches` and `unsure` (_Judge), and `unread`, why both are None where the Epic's
    ids cannot be told. recommend is "stop" where any
    link's touches is not empty or cannot be told (None), else "neither" where any's unsure is not empty or there is no Epic to read
    it by (_Judge.nobodys), else "proceed", and None with nothing stale. highest is the topmost document among the links that decided it, or among them all where
    it is "proceed", and top_missing the topmost of missing and arrived (_topmost), or, where missing holds one that a run left marked as
    unfinished, `unfinished` true in its entry, the topmost of those, with `unfinished` too.
    absent lists each document ref does not hold: one of docs (downstream null), or an upstream a record names. An ARD file
    that is gone where its folder holds others is no such upstream: it was split, or two were joined, and its decisions are
    compared with what the others hold (_parts), `now_in` naming them, and an acceptance of any of them with the state of them all it
    was given in (accepted_ards).
    arrived lists each document a document's record does not name and it would have been built from, that came after it (_arrived),
    with the items it holds. One accepted answers for the copy it had then: changed since, it is a stale link like any other, `arrived` in it.
    A key an upstream's frontmatter gained, whose recorded copy carried nothing under it, is no move here while it holds its first value (_first_said).
    no_ard lists what a specification's record says it read of a decision register and that moved at architecture altitude,
    where no ARD stands above it to take that in: no question, since nothing built from the register at that altitude exists.
    epics names each Epic whose ids a link was read by, at the copy read, for accept to record beside what was accepted.
    Each entry of stale and accepted has held_by, the documents that hold the acceptance which counts there, and void, each other one given
    for that link: {by, blob}, the document that holds it and the version it names, which is not the one that stands and none that first stood
    on ref after the recorded one. It counts for nothing: it is an answer to an earlier text, or names a copy that ref never held. One of either that an
    acceptance answers for has idle, True, where the changes since the recorded copy concern the Epic in no way, so that the link would pass without it."""
    _need_ref(specs, ref)
    ref = _commit(specs, ref)
    places, homes = {}, {}  # a recorded path -> where ref holds that document now; what _where_now found of folders

    def now(path):
        if path not in places:
            places[path] = _where_now(specs, ref, path, homes)
        return places[path]

    def was(path):
        return tuple(p for p, here in places.items() if here == path != p)

    landed = {}  # an answer of the document the run rewrites -> the commit that brought it

    def speaks(about, own, doc):
        """Whether an answer speaks for doc: where it is among the documents the answer's own was built on; and, of the document
        the run rewrites where that one records no upstreams (own), where doc stood as it stands now when the answer landed, since
        that run read it then."""
        if doc in about or own is None:
            return doc in about
        key = id(own[2]), own[3]["path"], own[3]["blob"]
        if key not in landed:
            landed[key] = _brought(specs, ref, own)
        if landed[key] is None:  # it stands in this checkout alone
            return True
        blob = next((b for b in (_blob_at(specs, landed[key], p) for p in (doc, *was(doc))) if b), None)
        cur = _blob_at(specs, ref, doc)
        return blob == cur or bool(blob and cur) and read_record(_text_at(specs, blob, doc))[0]["upstreams"] == read_record(_text_at(specs, cur, doc))[0]["upstreams"]

    def on_disk(src):
        """The text of a document as this checkout holds it, or None."""
        if os.path.lexists(src):
            return _read(specs, src)

    acc = []  # (whether the answer speaks for a document, path, blob, what _epic_then reads)
    for src in ([output] if output else []) + list(accepted_from):
        rel, text = os.path.relpath(src, specs).replace(os.sep, "/"), on_disk(src) if disk else None
        if text is None:
            blob = None if rel.startswith("../") else _blob_at(specs, ref, rel)
            text = _text_at(specs, blob, rel) if blob else None
        if text is None:
            continue
        about, own = _above(specs, ref, text, now, _UNNAMED.get(posixpath.basename(rel), ())), False
        if about is None:
            about, own = set(), src == output  # only such a document cannot say itself what its run met
            for beside in _looked_at(specs, ref, rel):
                blob = _blob_at(specs, ref, beside)
                about |= {beside} | (_above(specs, ref, _text_at(specs, blob, beside), now) or set()) if blob else set()
        for run in _accepted_runs(rel, text):
            for a in run:
                if _path_in_class(a.get("path")) and a.get("blob"):
                    giver = rel, text, run, a
                    acc.append((functools.partial(speaks, frozenset(about), giver if own else None), now(a["path"]), a["blob"], giver))

    def accepted(downstream, path, blob, recorded=None):
        """The copy of path accepted for downstream: blob where it is one, else the newest of those that first stood on ref after
        recorded, the copy downstream was built from -- an older one was accepted for an earlier text of downstream, and says
        nothing of this one -- or None; what _epic_then reads of each acceptance of that copy; and each acceptance given for downstream
        that names neither blob nor one of those (void). The order is ref's own line of
        commits, its first parents: a pull request's copy stands
        where it was merged, by a merge commit, a squash or a rebase, not where its commits were written."""
        mine = [(b, giver) for for_, p, b, giver in acc if p == path and for_(downstream)]
        if all(b == blob for b, _ in mine):
            return (blob if mine else None), [giver for _, giver in mine], []
        try:
            held = _held(specs, ref, path, "--first-parent", was=was(path))
        except LineageError:  # a folder this clone has not fetched: the copy that stands needs no history, and of the others nothing can be told
            now_accepted = [giver for b, giver in mine if b == blob]
            if not now_accepted:
                raise
            return blob, now_accepted, []
        since = {b: n for n, b in enumerate(dict.fromkeys(reversed(held)))}  # by first appearance
        after = -1 if recorded is _NEW else since.get(recorded, len(since))
        counts = {b: b == blob or since.get(b, -1) > after for b, _ in mine}
        base = blob if blob in counts else next((b for b in held if counts.get(b)), None)
        return base, [giver for b, giver in mine if b == base], _void((b, giver) for b, giver in mine if not counts[b])

    res = {"stale": [], "missing": [], "absent": [], "accepted": [], "arrived": [], "no_ard": [], "epics": [], "highest": None,
           "top_missing": None, "recommend": None}

    def accepted_ards(doc, folder, gone=()):
        """What an acceptance for doc answers for of a folder's ARD files taken together, since a decision can move from one to
        another: (the commit of ref's line, its decisions, what _epic_then reads of each acceptance, those that count for nothing, as
        accepted has them), or (None, {}, (), those). It is the
        state of the first commit at which the copies written last stood together -- one list can hold several runs', the later
        below, and a copy that never stood beside them is an earlier answer -- and it is newer than the copies doc records of files
        gone since, as accepted has it; of several lists, the newest state counts."""
        runs = {}
        for for_, p, b, giver in acc:
            if kind_of(p) == "ard" and posixpath.dirname(p) == folder and for_(doc):
                runs.setdefault(id(giver[2]), []).append((p, b, giver))
        if not runs:
            return None, {}, (), []
        paths = {q for p in [p for run in runs.values() for p, _, _ in run] + [e["path"] for e in gone] for q in (p, *was(p))}
        folders = {folder} | {posixpath.dirname(q) for q in paths}
        rc, out = _git(specs, "log", "--first-parent", "--reverse", "--format=%H", ref, "--", *(f for d in sorted(folders) for f in _forms(d)), settings=_AS_SPELLED)
        line = out.decode().split() if rc == 0 else []

        def first(copies):
            return next((n for n, c in enumerate(line) if all(any(_blob_at(specs, c, q) == b for q in (p, *was(p))) for p, b in copies)), None)
        after = first([(e["path"], e["blob"]) for e in gone]) if gone else -1

        def counts(p, b):
            n = None if after is None else first([(p, b)])
            return b == _blob_at(specs, ref, p) or n is not None and n > after
        void = _void((b, giver) for run in runs.values() for p, b, giver in run if not counts(p, b))
        at = {}
        for key, run in runs.items():
            held = {}
            for p, b, _ in reversed(run):
                if p not in held and first([*held.items(), (p, b)]) is not None:
                    held[p] = b
            at[key] = first(held.items()) if held else None
        best = max((n for n in at.values() if n is not None and after is not None and n > after), default=None)
        if best is None:
            return None, {}, (), void
        state = {}
        for path, blob in (pair for d in sorted(folders) for pair in _ards(specs, line[best], d).items()):
            state.update(_decisions(_text_at(specs, blob, path)))
        return line[best], state, [giver for key, n in at.items() if n == best for _, _, giver in runs[key]], void

    found = []  # each link that moved, in the walk's order: (link, the copy accepted, who accepted it, its keys that moved after it)
    ways, seen = {}, {}  # each document the walk reached -> those above it; what _first_said read of each upstream

    def walk(doc):
        if doc in ways:
            return
        ways[doc] = []
        kind = kind_of(doc)
        if kind is None or not kinds()[kind]["covered"]:
            return
        blob = _blob_at(specs, ref, doc)
        if blob is None:
            res["absent"].append({"downstream": None, "upstream": doc})
            return
        record, has = read_record(_text_at(specs, blob, doc))
        if not has:
            base, givers, void = accepted(doc, doc, blob)
            if base == blob:
                res["accepted"].append({"missing": doc, "blob": blob, "held_by": _holders(givers), "void": void})
            else:
                res["missing"].append(dict({"doc": doc, "blob": blob}, **({"unfinished": True} if _unfinished(_text_at(specs, blob, doc)) else {})))
            return
        altitude, read, gone = kinds()[kind].get("altitude"), set(), {}
        for n, e in enumerate(record["upstreams"], 1):
            up = e["path"]
            if not _path_in_class(up):  # never read, walked or printed: not checkable, by its place (§6 step 3)
                found.append(({"downstream": doc, "upstream": None, "entry": n, "unchecked": "path",
                               "recorded": {"blob": e.get("blob"), "version": e.get("version")}, "current": None,
                               "added": [], "changed": [], "withdrawn": [], "unavailable": True}, None, (), None))
                continue
            up = now(up)
            read.add(up)
            cur = _blob_at(specs, ref, up)
            if cur is None:
                if kind_of(up) == "ard" and _ards(specs, ref, posixpath.dirname(up)):
                    gone.setdefault(posixpath.dirname(up), []).append(dict(e, path=up))
                else:
                    res["absent"].append({"downstream": doc, "upstream": up})
                continue
            if cur != e["blob"]:
                how = altitude, _skip_set(specs, ref, up)
                link = _first_said(specs, ref, _link(specs, ref, doc, e, up, cur, *how, was=was(up)), was(up), seen)
                if link is not None:
                    base, givers, link["void"] = accepted(doc, up, cur, e["blob"])
                    after = _since(specs, ref, link, base, how, was(up)) if base else None
                    found.append((link, _copy(specs, up, base) if after is not None else None, givers, after))
                if kind == "specification" and kind_of(up) == "decisions":
                    res["no_ard"] += _unheld(specs, ref, doc, e, up, cur, link, was(up))
            ways[doc].append(up)
            walk(up)
        for folder, entries in gone.items():
            parts, link = _parts(specs, ref, doc, folder, entries, read, was)
            if link is not None:
                commit, state, givers, link["void"] = accepted_ards(doc, folder, entries) if not link["unavailable"] else (None, {}, (), [])
                here = {k: v for path, blob in _ards(specs, ref, folder).items() for k, v in _decisions(_text_at(specs, blob, path)).items()}
                after = {k for keys in _moved_items(state, here).values() for k in keys} if commit else None
                found.append((link, {"commit": commit} if commit else None, givers, after))
            for p in parts:
                read.add(p["path"])
                ways[doc].append(p["path"])
                walk(p["path"])
        for up, cur, holds in _arrived(specs, ref, doc, record["upstreams"], read):
            base, givers, void = accepted(doc, up, cur, _NEW)
            commit, state = None, {}
            if base is None and kind_of(up) == "ard":
                commit, state, givers, void = accepted_ards(doc, posixpath.dirname(up))
            if base is None and not (commit and any(k in state for k in _decisions(_text_at(specs, cur, up)))):
                res["arrived"].append({"downstream": doc, "upstream": up, "blob": cur, "holds": holds})
                continue
            if commit:  # it stood in another file of the folder when it was accepted
                held = _decisions(_text_at(specs, cur, up))
                link = {"downstream": doc, "upstream": up, "recorded": {"blob": None, "version": None}, "current": {"blob": cur, "version": None},
                        **_moved_items({k: v for k, v in state.items() if k in held}, held), "unavailable": False}
            else:
                link = _first_said(specs, ref, _link(specs, ref, doc, {"blob": base}, up, cur, altitude, _skip_set(specs, ref, up)), (), seen) if base != cur else None
            if link is None or not link["unavailable"] and not any(link[h] for h in HOWS):
                res["accepted"].append({"downstream": doc, "upstream": up, "blob": cur, "arrived": True, "held_by": _holders(givers), "void": void})
            else:
                found.append((dict(link, arrived=True, accepted_copy={"commit": commit} if commit else _copy(specs, up, base), held_by=_holders(givers), void=void), None, (), None))

    for d in docs:
        walk(d)
    res["walked"] = sorted(ways)
    judge = _Judge(specs, ref, res["walked"], os.path.relpath(output, specs).replace(os.sep, "/") if output else None, now, was)
    for link, copy, givers, after in found:
        _settle(res, judge, link, copy, givers, after)
    res["epics"] = [{"path": path, "blob": _blob_at(specs, ref, path)} for path in sorted(judge.read)]

    def top(names):
        """The topmost of these documents, and the command that revises it."""
        d = _topmost(names, ways)
        return d, kinds()[kind_of(d)]["reviser"]
    if res["stale"]:
        matter = [s for s in res["stale"] if s["touches"] != [] and not judge.nobodys(s)]
        read = [s for s in res["stale"] if s["unsure"] or judge.nobodys(s)]
        res["recommend"] = "stop" if matter else "neither" if read else "proceed"
        matter = matter or read or res["stale"]
        res["highest"] = dict(zip(("downstream", "reviser"), top([s["downstream"] for s in matter])))
    lacks = [m["doc"] for m in res["missing"]] + [a["downstream"] for a in res["arrived"]]
    half = [m["doc"] for m in res["missing"] if m.get("unfinished")]
    if lacks:
        d, reviser = top(half or lacks)
        if half and kind_of(d) == "specification":  # what goes on with one that is unfinished: /update-spec revises a finished one alone
            reviser = "/product-workflows:specify <KEY>"
        res["top_missing"] = {"doc": d, "reviser": reviser, **({"unfinished": True} if half else {}),
                              **next(({"without": a["upstream"]} for a in res["arrived"] if a["downstream"] == d and not half), {})}
    return res


# the kinds from the top of the chain down (document-lineage §4), for two documents of which neither records the other
_CHAIN = ("idea", "inventory", "grounding", "decisions", "prd", "ard", "threat-model", "specification", "epic", "design")


def _chain(path):
    """How high a document stands by its place alone: an outer folder's above an inner one's, then its kind's place in _CHAIN."""
    folder = posixpath.dirname(path)
    return -len(folder.removesuffix("/grounding").split("/")), -_CHAIN.index(kind_of(path)) if kind_of(path) in _CHAIN else 0


def _topmost(names, ways):
    """Of these documents, the one to revise first: none of the others stands above it by the records the walk read (ways), and of
    several such, _chain puts it first."""
    def above(doc):
        seen, todo = set(), list(ways.get(doc, ()))
        while todo:
            up = todo.pop()
            if up not in seen:
                seen.add(up)
                todo += ways.get(up, ())
        return seen - {doc}
    free = [d for d in names if not above(d) & set(names)]
    return max(free or names, key=_chain)


def _copy(specs, up, blob):
    """A copy of an upstream as the JSON names one."""
    return {"blob": blob, "version": _version_any(up, _cat_blob(specs, blob) or "")}


def _since(specs, ref, link, base, how, was):
    """The keys of an upstream that moved between base, a copy accepted, and the one that stands, or None where a copy cannot be
    read, and which they are cannot be told."""
    if base == link["current"]["blob"]:
        return set()
    since = _link(specs, ref, link["downstream"], {"blob": base}, link["upstream"], link["current"]["blob"], *how, was=was)
    if link["unavailable"] or since and since["unavailable"]:
        return None
    return {k for h in HOWS for k in since[h]} if since else set()


def _holders(givers):
    """The documents that hold these acceptances, each once (_epic_then's giver)."""
    return list(dict.fromkeys(rel for rel, _, _, _ in givers))


def _void(answers):
    """[{by, blob}] of acceptances that count for nothing, (the version it names, its giver) each: one that two lists of a document repeat stands once."""
    return [{"by": by, "blob": blob} for by, blob in dict.fromkeys((giver[0], b) for b, giver in answers)]


def _settle(res, judge, link, copy, givers, after):
    """File a link that moved: under accepted where an acceptance answers for all of it, else under stale, its lists read and
    narrowed to what is asked now. copy: the copy of its upstream that acceptance names, or None, and the link then stands as it
    is. after: the keys that moved since. A key is left out where it did not, save one that concerns the Epic only as the Epic
    reads since the acceptance (`taken`); one put back as the recorded copy held it is none of the link's to begin with."""
    for field, none in (("accepted_copy", None), ("held_by", []), ("void", [])):
        link.setdefault(field, none)
    link["taken"] = []
    link["touches"], link["unsure"] = judge.lists(link)
    link["unread"] = judge.unread(link) if link["touches"] is None else None
    idle = {"idle": True} if link["touches"] == [] and link["unsure"] == [] else {}
    taken = judge.taken(link, givers) if copy else None
    if taken is not None:
        keep = (after | taken) & {k for h in HOWS for k in link[h]}
        if not keep:
            res["accepted"].append({"downstream": link["downstream"], "upstream": link["upstream"], "blob": link["current"]["blob"],
                                    **({"now_in": link["now_in"]} if "now_in" in link else {}), "held_by": _holders(givers), "void": link["void"],
                                    **idle})
            return
        for field in (*HOWS, "touches", "unsure"):
            link[field] = [k for k in link[field] if k in keep] if link[field] is not None else None
        link["taken"], link["accepted_copy"], link["held_by"] = _in_order((taken - after) & keep), copy, _holders(givers)
        link.update(idle)
    res["stale"].append(link)


def _epic_then(specs, ref, giver, epic, now, was):
    """The text of an Epic as the run read it that gave an acceptance, or None where nothing tells, as where that run's document is
    in this checkout alone. giver: the document that holds it, by its path and its text; the acceptances written together there;
    and the one. In this order: the copy of the Epic they name, which every run writes beside them; the copy the document's own record says it was built
    on; the copy ref held at the commit that brought ref the acceptance -- an Epic just drafted, which no run had read, among them."""
    rel, text, run, entry = giver
    named = [e["blob"] for e in read_record(text)[0]["upstreams"] + run
             if _path_in_class(e.get("path")) and e.get("blob") and now(e["path"]) == epic]
    if named:
        return _recorded(specs, ref, epic, named[-1], was(epic))
    brought = _brought(specs, ref, giver)
    blob = _blob_at(specs, brought, epic) if brought else None
    return _text_at(specs, blob, epic) if blob else None


def _brought(specs, ref, giver):
    """The commit of ref's own line that brought it an acceptance (_epic_then), or None where ref does not hold it."""
    (rel, _, _, entry), brought = giver, None
    if rel.startswith("../"):
        return None
    rc, out = _git(specs, "log", "--first-parent", "--format=%H", ref, "--", *_forms(rel), settings=_AS_SPELLED)
    for commit in out.decode().split() if rc == 0 else ():
        blob = _blob_at(specs, commit, rel)
        held = [(a.get("path"), a.get("blob")) for r in _accepted_runs(rel, _text_at(specs, blob, rel)) for a in r] if blob else []
        if (entry["path"], entry["blob"]) not in held:
            break
        brought = commit
    return brought


def _ards(specs, ref, folder):
    """{path: blob} of the ARD files ref holds in a folder."""
    names = _names_at(specs, ref, folder)
    return {p: _blob_at(specs, ref, p) for p in sorted(f"{folder}/{n}" for n in names if kind_of(n) == "ard")}


def _parts(specs, ref, doc, folder, gone, read, was):
    """An ARD a document was built on and whose file is gone from its folder, against the ARD files there: ([{path, blob}] of those
    doc's record names none of, the link, or None where no decision moved). Decision by decision, whichever file holds it now:
    a file split in areas, or two joined, or one renamed, changes none; the text outside them is each file's own and is not
    compared."""
    held = _ards(specs, ref, folder)
    parts = [{"path": p, "blob": b} for p, b in held.items() if p not in read]
    olds = [_recorded(specs, ref, e["path"], e["blob"], was(e["path"])) for e in gone]
    link = {"downstream": doc, "upstream": gone[0]["path"], "recorded": {"blob": gone[0]["blob"], "version": None},
            "current": {"blob": None, "version": None}, "added": [], "changed": [], "withdrawn": [], "unavailable": None in olds,
            "now_in": parts or [{"path": p, "blob": b} for p, b in held.items()]}
    if None in olds:
        return link["now_in"], link
    old, new, kept = {}, {}, {}
    for text in olds:
        old.update(_decisions(text))
    for path, blob in held.items():
        (kept if path in read else new).update(_decisions(_text_at(specs, blob, path)))
    link.update(_moved_items(old, {**{k: v for k, v in kept.items() if k in old}, **new}))
    return link["now_in"], link if any(link[h] for h in HOWS) else None


def _decisions(text):
    return {k: v for k, v in items("ard", text).items() if k.startswith("[")}


def _unheld(specs, ref, doc, entry, up, cur, link, was, cur_text=None):
    """What moved in a decision register at architecture altitude since the copy a specification read of it, where neither its
    folder nor the register's holds an ARD, the one document such a decision is taken up in: [] or one entry, its reviser the
    command that writes one. What the specification's own link lists is left out."""
    if _ards(specs, ref, posixpath.dirname(up)) or _ards(specs, ref, posixpath.dirname(doc)):
        return []
    other = _link(specs, ref, doc, entry, up, cur, "architecture", cur_text=cur_text, was=was)
    if other is None or other["unavailable"]:
        return []
    asked = {k for h in HOWS for k in link[h]} if link else set()
    lists = {h: [k for k in other[h] if k.startswith("[") and k not in asked] for h in HOWS}
    return [{"downstream": doc, "upstream": up, **lists, "reviser": kinds()["ard"]["reviser"]}] if any(lists.values()) else []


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


def _epic_of(specs, ref, doc):
    """The epic.md beside doc, or doc itself, as ref holds it, or None."""
    if doc is None:
        return None
    path = posixpath.join(posixpath.dirname(os.path.relpath(os.path.join(specs, doc), specs).replace(os.sep, "/")), "epic.md")
    blob = _blob_at(specs, ref, path) if not path.startswith("../") else None
    return _text_at(specs, blob, path) if blob else None


def _builds_in(epic):
    """The ids of the components an epic.md builds in (workflows-core:components §4): its target:, and each one it says it also
    touches; None where it names no target, and which they are cannot be told."""
    target = _front("epic", epic).get("§target") if epic else None
    return target and {target} | {t.strip("`*_[],;.") for t in re.findall(r"(?m)^\s*[-*]\s+Also touches:\s*(\S+)", epic)}


def _first_said(specs, ref, link, was, seen):
    """A link less what its upstream's frontmatter says under a key its recorded copy did not carry at all, while it says what ref
    first held there: the document that copy was read for is older than the key, and no word of it changed. Another value since
    is a move. A run under way is told all the same (moved), since it can still take it in. seen: what one run has read of each
    upstream: one log of the file, and its copies up to the first that has the key."""
    kind = kind_of(link["upstream"]) if link else None
    if kind is None or link["unavailable"]:
        return link
    up, old, cur = link["upstream"], link["recorded"]["blob"], link["current"]["blob"]
    of = lambda key, said: {k: v for k, v in said.items() if k == "§" + key or k.startswith("§%s/" % key)}
    held, now = _front(kind, _recorded(specs, ref, up, old, was) or ""), _front(kind, _text_at(specs, cur, up))
    for key in kinds()[kind].get("front") or {}:
        new = [k for k in link["added"] if k in of(key, now)]
        if not new or of(key, held):
            continue
        if up not in seen:
            seen[up] = [b for b in dict.fromkeys(reversed(_held(specs, ref, up, "--first-parent", was=was))) if b.strip("0")]
        if (up, key) not in seen:
            copies = (of(key, _front(kind, _recorded(specs, ref, up, b, was) or "")) for b in seen[up])
            seen[up, key] = next((said for said in copies if said), of(key, now))
        link["added"] = [k for k in link["added"] if k not in new or now[k] != seen[up, key].get(k)]
    return link if any(link[h] for h in HOWS) else None


def _asked_of(specs, ref, doc, keys):
    """The keys of an upstream that ask something of doc: not a frontmatter key its kind leaves aside (not_from), and, for a
    document of an Epic, no component the Epic builds nothing in."""
    aside = tuple("§" + key for key in kinds()[kind_of(doc)].get("not_from") or ()) if doc and kind_of(doc) else ()
    keys = [k for k in keys if not (aside and k.startswith(aside))]
    if not any(k.startswith("§components/") for k in keys):
        return keys
    mine = _builds_in(_epic_of(specs, ref, doc))
    return [k for k in keys if not (mine and k.startswith("§components/") and k.partition("/")[2] not in mine)]


def _link(specs, ref, doc, entry, up, cur, altitude=None, skip=frozenset(), cur_text=None, was=()):
    kind = kind_of(up)
    cur_text = _text_at(specs, cur, up) if cur_text is None else cur_text
    old_text = _recorded(specs, ref, up, entry["blob"], was)
    link = {"downstream": doc, "upstream": up,
            "recorded": {"blob": entry["blob"], "version": entry.get("version")},
            "current": {"blob": cur, "version": _version_any(up, cur_text)},
            "added": [], "changed": [], "withdrawn": [], "unavailable": old_text is None}
    if old_text is None:
        return link
    diff = compare(kind, old_text, cur_text, altitude, skip) if kind else _compare_plain(old_text, cur_text)
    diff = {how: _asked_of(specs, ref, doc, keys) for how, keys in diff.items()}
    if not any(diff.values()):
        return None
    link.update(diff)
    return link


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
        if not last and (re.search(r"\u2026|\.{2,}(?!/)", gap) or series[i] == series[i + 1]
                         and (_UP_TO.search(gap) or covers and _BETWEEN.search(parts[i]) or not re.search(r"[,;]", gap) and _RANGE.search(gap))):
            return None
    return [p for ids in found for p in ids]


# A line of Covers takes a whole set where, in English, it says a quantifier — *all*, *every*, *each*, *any*, *both*, *whole*,
# *entire*, *full*, *complete*, *remaining*, *remainder*, *other*, *the rest*, *everything* — and, at most three words on,
# *stories*, *requirements*, *criteria* or *PRD*; where, before its first id, it names *the PRD* itself, and not as *of*, *in*
# or *from the PRD*; where it says *everything else*, *all others*, *the others* or *the rest*; where *everything*, *anything*
# or *whatever* stands at most three words before an id, or before a comma, a bracket or the list it opens; or where it says
# *all but*, *all except* or the like. A line that names no id and opens a list takes one only where it also words an
# exception — *but*, *except*, *other than*, *without*, *not* or the like; else the list is the set it speaks of, as under
# *All PRD requirements this Epic satisfies:*. So `all stories, [US#1] deferred`, `[US#1] and the rest of the PRD`,
# `everything except [US#1]` and *Every story except:* each take one. It takes none where it says whose the set is — `all
# criteria of [US#1]`, a list of ids and nothing else after it, `all stories: [US#1], [US#2]` — or speaks of the story just
# named, `[US#1] (all criteria)`.
#
# It is a rule of thumb about prose, and errs both ways. A line that takes more than it names in words the rule does not know
# — `Except: [US#1]`, `all features but [US#1]`, `[US#1] and whatever is left`, any other language — is read as its ids alone,
# so a change to an item it does not name can still be recommended as *proceed*. A title that happens to hold such words —
# `Undo everything ([US#1])` — is taken for a set, so a change to the story it names, or to another, is left undecided. An
# Epic's Covers says what it takes by listing ids, as `/product-workflows:epics` writes it.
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


_ADDRESS = re.compile(r"\]\(([^()\s]*(?:\s+\"[^\"()]*\")?)\)")  # a link's address and title, and an id one may hold
_ANY_ID = re.compile(r"%s|%s|\bU\d+\b" % (_HASH_ID.pattern, _DASH_ID.pattern))
_Epic = collections.namedtuple("_Epic", "ids covers out loose wide beside wider", defaults=(frozenset(), frozenset(), frozenset(), False))
_Epic.__doc__ = """The id paths an Epic cites outside its Out of scope, those its Covers cites, and those its Out of scope names; of its
Covers', those on a line that says anything beside its ids (loose), those beside a word such as `all` or `rest` (wide), and those
after a whole set its line takes, or in the list such a line opens (beside); and whether any line of it takes one (wider)."""


def _epic_ids(text, why=None):
    """The _Epic of an epic.md, or None where its ids cannot be told: no `## Covers`, a line of it naming no id, a line
    _line_ids cannot read, a [[link]] holding an id, or a criterion or test case with no story, or no criterion, before it.
    HTML comments, other links and the Epic's notes (_own) are left out, an id in a heading counts, and an indented line goes on
    the one above. why: a list that gains the reason for None, in words."""
    def untold(reason):
        if why is not None:
            why.append(reason)
    lines, section, skip, loose, wide = [], None, None, set(), set()  # lines: [where it stands, text]
    for line in _own("epic", re.sub(r"<!--.*?-->", "", _strip_frontmatter(blanked("epic", text)), flags=re.S)).split("\n"):  # blanked first: what a fixed line repeats opens no comment
        line = re.sub(r"\[\[([^\]]*)\]\]", lambda m: "US#0" if _HASH_ID.search(m.group(1)) else "", line)  # an id no list can hold
        line = _ADDRESS.sub(lambda m: m.group(0) if _ANY_ID.search(m.group(1)) else "]", line)  # its dots are no range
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
            said = line.strip()
            return untold(("an id in a form that cannot be read" if got is None else "a line of its Covers that names no id")
                          + ", in: " + (said if len(said) <= 160 else said[:159] + "\u2026"))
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
    if not ids["covers"]:
        return untold("it has no Covers that names an id")
    alone = sorted("/".join(i) for i in cited if "#" not in i[0] and not i[0].startswith("U") or len(i) == 2 and i[1].startswith("TC"))
    if alone:
        return untold("a criterion or a test case named without what it stands under: " + ", ".join(alone))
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


# Which list of a stale link a moved item is in (document-lineage §6 step 3).
#
# `touches` holds each moved item that is cited, lies beneath a cited one or holds one, save one whose text changed in
# the ids it names alone (_ids_alone), and each PRD criterion of a story the
# Epic covers whole: one its `## Covers` cites beside none of that story's criteria there, and not after a whole set its line
# takes (_takes_a_set), whatever the rest of its text names. A PRD story holds each criterion, or other item, listed under its
# `**For [US#N]**` label.
#
# `unsure` holds what moved that nothing written settles, silence being no evidence: text outside every item; an item
# `touches` would hold whose text changed in the ids it names alone, as where one was superseded and the text now names what
# replaced it, since whether it still says the same is told by reading the two and never by the ids; an item that a note of
# the Epic's, or of a document of its folder, names and nothing else ties to it (_notes_name); a decision not
# cited, since a decision binds a requirement that does not name it; a PRD item in no story whose text names no story, such as
# a metric or a requirement on the whole product; an item new in a PRD story the Epic cites, or in any story it cites a
# criterion of, or moved into one, since no Epic can cite an id made after it — a criterion new in a specification story the
# Epic cites by the story's own id lies beneath a cited one, and is in `touches`; an item whose text names something the Epic
# takes or the story of it, such as a requirement that *Implements* its story — or, where a use case or a requirement it names
# leads only to stories it does not name itself, the text of that one; a story or a use case that a requirement the Epic cites
# names, and, where its Covers cites no story or criterion at all, that story's criteria too; a criterion of a story that the
# Epic's text or its own documents name and its Covers does not; a criterion that its Covers takes with the whole story and
# its Out of scope gives away; a criterion the Epic does not cite, of a story its Covers takes in part, unless every line of
# Covers that names that story or a criterion of it holds ids and separators alone — where only criteria of it are named,
# unless such a line says *all*, *rest*, *story* or the like, or goes on after its last id with *and*, *plus*, *through* or
# *up to* — since `[US#1], [AC#2] deferred` and `[US#1], all but [AC#2]` take the rest of the story; where a line of Covers
# takes a whole set of what the PRD holds, every item no id of the Epic names, and each uncited criterion of a story the line
# names after that set, or in the list it opens, since how the line words what it leaves out is not read — save a PRD item its
# Out of scope names, or all of whose stories that names; every item of an upstream of whose ids the Epic, read as above,
# cites none; and, where the Epic cites both PRD and specification items, a PRD item the specification names nowhere, any PRD
# item but a new story where an item the Epic cites names no PRD id at all, a specification item that names no PRD id, and any
# specification item where a criterion or requirement the Epic takes is named nowhere there.
#
# What is left out of both lists is another Epic's by something written down: a story the Epic's Covers does not take, by its
# own id; an item its Out of scope names; an item the PRD lists under, or whose text names only, stories that its Covers takes
# in part, without it, or not at all; or, for an Epic that cites specification items too, an item the specification gives to a
# story the Epic does not cite — a specification that names some of the criteria an item serves and leaves one out is taken at
# its word.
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


# an id as an item's text names one, of the series the kind table's items open with
_NAMED_ID = re.compile(r"\b(?:US|AC|SMC?|UC|FR|AD|TH|CG|DG|VD|CD|AS|BR)#\d+|(?<=[\[/])(?:U|AC|TC)\d+(?=[\]/])")


def _ids_alone(kind, link, old, new):
    """The keys of a link whose item changed in the ids its text names and in nothing else, the story it is listed under included.
    old: the recorded copy's text; new: the texts of the files that hold the upstream's items now."""
    was, now = items(kind, old), {k: v for text in new for k, v in items(kind, text).items()}

    def bare(value):
        said, _, under = value.partition("\0")
        return _NAMED_ID.sub("#", said), under
    return {k for k in link["changed"] if k.startswith("[") and k in was and k in now and bare(was[k]) == bare(now[k])}


def _same_folder(a, b):
    """Whether two paths stand in one folder, whichever form each writes an accented name in."""
    import unicodedata
    a, b = (unicodedata.normalize("NFC", posixpath.dirname(x)) for x in (a, b))
    return a == b


class _Judge:
    """What a stale link says to the Epic it bears on (document-lineage §6 step 3), by the ids that Epic cites:
    its own downstream where that is an epic.md, else the one Epic the walk reached, a document of whose own folder adds
    the PRD and ARD ids its text cites outside its notes, or, where the walk reached none, output, the epic.md the run rewrites.
    touches: the moved items _bears says yes to; unsure: those it cannot say, those it says yes to that changed in cited ids alone
    (_ids_alone), those it says no to that a note names (_notes_name), and text moved outside every item; a component the Epic builds in is
    among touches, or among unsure where its entry is new (_asked_of leaves every other component out of the link). With several Epics on
    the walk a document is read by the Epic of its own folder. Both are None where no Epic's ids can be read against the link: no Epic, or
    several and the document in the folder of none; an Epic whose ids _epic_ids cannot tell; a copy not comparable; an upstream whose kind
    row has no `epic_ids`, or one in the Epic's own folder, whose ids are its own series, which the Epic does not name."""

    def __init__(self, specs, ref, walked, output, now, was):
        self.specs, self.ref, self.now, self.was = specs, ref, now, was
        self.epics = [d for d in walked if kind_of(d) == "epic"] or [d for d in [output] if d and kind_of(d) == "epic"]
        self.read, self.ids = set(), {}  # the Epics a link was read by; an epic.md's text -> its _Epic, or why there is none

    def text_of(self, path):
        blob = _blob_at(self.specs, self.ref, path)
        return _text_at(self.specs, blob, path) if blob else ""

    def epic_of(self, link):
        """The Epic a link can be read by, or None."""
        down, up = link["downstream"], link["upstream"]
        kind = kind_of(up) if up else None
        doc = down if kind_of(down) == "epic" else self.epics[0] if len(self.epics) == 1 else next((e for e in self.epics if _same_folder(e, down)), None)
        if kind is None or not kinds()[kind].get("epic_ids") or doc is None or link["unavailable"] or _same_folder(up, doc):
            return None
        return doc

    def nobodys(self, link):
        """Whether a link's lists are None for one reason alone, that the run is on no one Epic: nothing says then that what moved
        matters to it, and nothing that it does not, so the run reads it. A design is built from its whole specification, so
        there it does."""
        down, up = link["downstream"], link["upstream"]
        return link["touches"] is None and not link["unavailable"] and len(self.epics) != 1 \
            and not _in_epic(self.specs, self.ref, posixpath.dirname(down)) \
            and not (kind_of(down) == "design" and kind_of(up) == "specification" and _same_folder(up, down))

    def lists(self, link, epic_text=None, notes=True):
        """(touches, unsure) of a link, by its Epic as ref holds it or as epic_text has it, or (None, None). notes: whether an item
        is unsure that a note names and nothing else ties to the Epic."""
        doc = self.epic_of(link)
        if doc is None:
            return None, None
        self.read.add(doc)
        text = self.text_of(doc) if epic_text is None else epic_text
        epic = self.epic(text)
        if isinstance(epic, str):
            return None, None
        down, up = link["downstream"], link["upstream"]
        also = frozenset(_named(_own(kind_of(down), self.text_of(down)))) if down != doc and _same_folder(down, doc) else frozenset()
        noted = _notes_name("epic", _strip_frontmatter(text)) if notes else set()
        if notes and down != doc and _same_folder(down, doc):
            noted |= _notes_name(kind_of(down), _strip_frontmatter(self.text_of(down)))
        copies = _cat_blob(self.specs, link["recorded"]["blob"]) or "", self.text_of(up)
        beside = posixpath.dirname(up)
        says = _says(kind_of(up), copies, self.text_of(posixpath.join(beside, "prd.md")), self.text_of(posixpath.join(beside, "specification.md")), epic)
        touches, unsure, mine, alone = [], [], _builds_in(text) or (), None
        for key in _in_order(link["added"] + link["changed"] + link["withdrawn"]):
            part = key.startswith("§components/") and key.partition("/")[2] in mine and key not in link["added"]
            how = _bears(key, key in link["added"], epic, says, also) if key.startswith("[") else "yes" if part else "unsure"
            if how == "yes" and key in link["changed"]:
                if alone is None:
                    alone = _ids_alone(kind_of(up), link, copies[0], [self.text_of(p["path"]) for p in link["now_in"]] if "now_in" in link else copies[1:])
                how = "unsure" if key in alone else how
            if how == "no" and noted:
                path = _id_path(key)
                if any(path[:len(n)] == n[:len(path)] or n[0] in says.stories.get(path[0], ()) for n in noted):
                    how = "unsure"
            if how != "no":
                (touches if how == "yes" else unsure).append(key)
        return touches, unsure

    def epic(self, text):
        """The _Epic of an epic.md's text, or the reason why its ids cannot be told."""
        if text not in self.ids:
            why = []
            self.ids[text] = _epic_ids(text, why) or why[0]
        return self.ids[text]

    def unread(self, link):
        """Why a link's lists are None though one Epic is there to read it by, or None."""
        doc = self.epic_of(link)
        epic = self.epic(self.text_of(doc)) if doc else None
        return epic if isinstance(epic, str) else None

    def taken(self, link, givers):
        """The keys of a link accepted already that concern its Epic only as the Epic reads since: those each acceptance was given
        without, its lists holding them now and not then. What a note alone names is left out, since adding a note answers nothing anew. None where the Epic's ids can no longer be told and its text is another,
        so that which they are cannot be told either."""
        doc = self.epic_of(link)
        if doc is None or link["touches"] == [] and link["unsure"] == []:
            return set()
        text, out, (touched, unsettled) = self.text_of(doc), None, self.lists(link, notes=False)
        for giver in givers:
            then = _epic_then(self.specs, self.ref, giver, doc, self.now, self.was)
            if then is None or items("epic", then, waits=False) == items("epic", text, waits=False):  # an id can come on a line that says what it waits for
                return set()
            touches, unsure = self.lists(link, then, notes=False)
            if touches is None:
                return set()  # its ids could not be told then either: all that moved was shown, and accepted
            if link["touches"] is None:
                continue
            new = {k for k in touched if k not in touches} | {k for k in unsettled if k not in touches and k not in unsure}
            out = new if out is None else out & new
        return out


def _compare_plain(old, new):
    same = " ".join(_strip_frontmatter(old).split()) == " ".join(_strip_frontmatter(new).split())
    return {"added": [], "changed": [] if same else ["§file"], "withdrawn": []}


# /implement-only, as is _accept_into_block's error: /fix writes a block of its own but never calls accept.
_IMPL_BLOCK = re.compile(r"^## \d{4}-\d{2}-\d{2} \u2014 /implement\b", re.M)


def _is_impl(path):
    return os.path.basename(path) == "implementation.md"


def _impl_accepted(text):
    """The accepted entries recorded inside implementation.md's blocks, one list for each `accepted:` field: an entry's
    `- path:` / `blob:` lines are indented under it."""
    out, indent = [], None
    for line in text.splitlines():
        m = re.match(r"^(\s+)accepted:\s*$", line)
        if m:
            indent = len(m.group(1))
            out.append([])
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
            out[-1].append({})
        if not out[-1]:
            raise LineageError(f"accepted entry without '-': {line!r}")
        out[-1][-1][e.group(1)] = e.group(2)
    return out


def _accepted_runs(path, text):
    """The accepted entries a document of this text records, those written together in one list: its frontmatter's, or one for
    each of implementation.md's blocks."""
    return _impl_accepted(text) if _is_impl(path) else [read_record(text)[0]["accepted"]]


def _accepting(checked, again=True):
    """(path, blob) of everything a check's JSON has the run go on past: each stale link's upstream at its current blob, or each
    file it stands in now; each document with no record, and each that came after one built without it; each link an earlier run
    accepted, which the check did not ask about, where again; and, beside any of them, each Epic whose ids they were read by, as
    it then read, which says whom the acceptance speaks for (document-lineage §6 step 1). A link not checkable names no path,
    and is never accepted (§5 step 2)."""
    out = []
    for s in checked.get("stale", []) + (checked.get("accepted", []) if again else []):
        if s.get("missing"):
            out.append((s["missing"], s["blob"]))
        elif s.get("upstream") is not None:
            out += [(p["path"], p["blob"]) for p in s["now_in"]] if s.get("now_in") else [(s["upstream"], s.get("blob") or s["current"]["blob"])]
    out += [(m["doc"], m["blob"]) for m in checked.get("missing", [])]
    out += [(a["upstream"], a["blob"]) for a in checked.get("arrived", [])]
    return list(dict.fromkeys(out + ([(e["path"], e["blob"]) for e in checked.get("epics", [])] if out else [])))


def _accept_into_block(specs, doc, checked):
    """implementation.md: the run's own block -- the last one, written just before -- gains an
    `accepted:` field listing what this run went on past (_accepting). Links an
    earlier run accepted stay in that run's block, which check reads too."""
    text = _read(specs, doc)
    if not _IMPL_BLOCK.search(text):
        raise LineageError(f"{doc} holds no /implement block to record the acceptance in")
    added = [{"path": path, "blob": blob} for path, blob in _accepting(checked, again=False)]
    if added:
        lines = ["  accepted:"] + [l for a in added for l in (f"    - path: {a['path']}", f"      blob: {a['blob']}")]
        i = text.rstrip("\r\n").rfind("\n")  # the line ending of the file's last line decides
        eol = "\r\n" if i > 0 and text[i - 1] == "\r" else "\n"
        _write(specs, doc, text.rstrip("\r\n") + eol + eol.join(lines) + eol)
    return {"accepted": doc, "added": added}


def accept(specs, doc, checked):
    """Append accepted entries for what the run went on past and what an earlier one had, which the check did not ask about, kept
    so across a rewrite of the document (_accepting), none twice, and all of them last: of two entries for one document the later
    is the newer answer. implementation.md records them in its last block instead (_accept_into_block)."""
    if _is_impl(doc):
        return _accept_into_block(specs, doc, checked)
    found, _ = read_record(_read(specs, doc))
    new = _accepting(checked)
    held = {(e["path"], e["blob"]) for e in found["accepted"]}
    added = [{"path": path, "blob": blob} for path, blob in new if (path, blob) not in held]
    earlier = [e for e in found["accepted"] if (e["path"], e["blob"]) not in new]
    _write_record(specs, doc, accepted=earlier + [{"path": path, "blob": blob} for path, blob in new])
    return {"accepted": doc, "added": added}


def _at_ref(entry):
    """The default branch's blob of a captured path when it was captured; the blob read, in a file with no at_ref."""
    return entry.get("at_ref", entry["blob"])


def _held(specs, ref, path, *flags, was=()):
    """The blobs ref's history holds at <path>, or at one of <was>, the paths it had before, newest first, one put back standing at each of its places, on whichever side of a
    merge: git leaves out by default the side a merge did not take, and what a merge commit alone wrote. -m shows the second
    and, on git 2.54, the first too, so no test fails there without --full-history; it stays because it is the flag git
    documents for the first, and an older git was not tried."""
    rc, out = _git(specs, "log", "--format=", "--raw", "-m", "--full-history", *flags, "--no-abbrev", "--no-renames", ref, "--", *(f for p in (path, *was) for f in _forms(p)), settings=(*_AS_SPELLED, *_EACH_PARENT))
    if rc != 0 and ".." not in path.split("/") and _commit(specs, ref):  # a folder of the history this clone lacks
        raise LineageError(_unfetched(specs, path))
    lines = [line.split() for line in out.decode("utf-8", "replace").splitlines() if line.startswith(":")] if rc == 0 else []
    return [blob for line in lines for blob in (line[3], line[2])]


def _was_at(specs, ref, path, blob):
    """Whether ref held <blob> at <path> in an earlier commit: a copy read from a checkout behind it, never an edit."""
    return blob in _held(specs, ref, path)


def _names_at(specs, at, folder):
    """The names a folder holds at a commit or a ref. --full-tree: without it, git lists of a tree named by its id only what stands
    below the folder it runs in, and in a specs tree below its repository's top level that is nothing."""
    import unicodedata
    tree = _blob_at(specs, at, folder)
    rc, text = _git(specs, "ls-tree", "--full-tree", "-z", "--name-only", tree) if tree else (1, b"")
    return {unicodedata.normalize("NFC", n) for n in text.decode("utf-8", "replace").split("\0") if n}


def _in_epic(specs, ref, folder):
    return bool(posixpath.basename(folder).startswith("EPIC-") or _blob_at(specs, ref, folder + "/epic.md"))


def _beside(specs, at, doc, folders):
    """The documents <at> holds in these folders, and in the grounding/ of each, of a kind <doc> is built from (its row's takes).
    One of doc's own kind beside it is none."""
    kind, own = kind_of(doc), posixpath.dirname(doc)
    return {f"{folder}/{name}" for folder in folders | {f + "/grounding" for f in folders} for name in _names_at(specs, at, folder)
            if kind_of(name) in kinds()[kind]["takes"] and (kind_of(name), folder) != (kind, own)}


def _landed(specs, ref, captured, doc):
    """The documents ref gained since the capture that <doc> would have been built from (_beside): in a folder
    the run reads an input in, its own, the PRD folder above it where its own is an Epic's, or one's grounding/, and none the
    run read. Where the clone lacks the capture's commit, nothing can be told."""
    import unicodedata
    takes = kinds()[kind_of(doc)].get("takes") if doc and kind_of(doc) else None
    then = next((e["ref_commit"] for e in captured if e.get("ref_commit")), None)
    if not takes or then is None or _git(specs, "cat-file", "-e", then + "^{commit}")[0] != 0:
        return []
    doc = unicodedata.normalize("NFC", os.path.relpath(os.path.join(specs, doc), specs).replace(os.sep, "/"))
    own = posixpath.dirname(doc)
    read = {unicodedata.normalize("NFC", p) for p in [doc] + [e["path"] for e in captured]}
    folders = {posixpath.dirname(p).removesuffix("/grounding") for p in read | ({own} if _in_epic(specs, ref, own) else set())} - {""}
    return sorted(_beside(specs, ref, doc, folders) - _beside(specs, then, doc, folders) - read)


def _arrived(specs, ref, doc, upstreams, read):
    """[(path, blob, the items it holds, none that stands under another)] of the documents <doc> would have been built from, that its
    record does not name and that came after it: in its
    own folder, in the PRD folder above an Epic's, or in the grounding/ of either, holding something at the altitude doc takes. One came after
    where a commit of ref's history, on any side of a merge, holds doc with the record and the Version it has now and not that document, or
    where ref did not hold it as the run that wrote doc read its inputs (_read_at), which a squash or a rebase leaves standing. So one
    the run saw and left out, or that an early release read and did not record, is none."""
    row, own = kinds()[kind_of(doc)], posixpath.dirname(doc)
    if not row.get("takes") or doc.startswith("../"):
        return []
    folders = {own} | ({posixpath.dirname(own)} if _in_epic(specs, ref, own) else set())
    seen = {_composed(p) for p in read}
    late = {p for p in _beside(specs, ref, doc, folders) if _composed(p) not in seen}
    out, commits, starts, same = [], None, None, {None: False}
    version = _version_any(doc, _text_at(specs, _blob_at(specs, ref, doc), doc)) if late else None

    def recorded_so(commit):
        blob = _blob_at(specs, commit, doc)
        if blob not in same:
            text = _text_at(specs, blob, doc)
            same[blob] = read_record(text)[0]["upstreams"] == upstreams and _version_any(doc, text) == version
        return same[blob]
    for path in sorted(late):
        blob, kind = _blob_at(specs, ref, path), kind_of(path)
        held = compare(kind, "", _text_at(specs, blob, path), row.get("altitude"), _skip_set(specs, ref, path))["added"]
        if not any(k.startswith("[") for k in held) if kinds()[kind]["items"] else not held:
            continue
        if commits is None:
            rc, text = _git(specs, "log", "--full-history", "--format=%H", ref, "--", *_forms(doc), settings=_AS_SPELLED)
            commits = text.decode().split() if rc == 0 else []
            starts = _read_at(specs, ref, doc, upstreams, read)
        if any(_blob_at(specs, c, path) is None and recorded_so(c) for c in commits) or starts and all(_blob_at(specs, c, path) is None for c in starts):
            out.append((path, blob, _in_order(k for k in held if k.startswith("[") and "/" not in k)))
    return out


_SESSIONS = {"specification": "_session.md", "design": "_design-session.md"}  # handed off beside the document (document-lineage §9)


def _read_at(specs, ref, doc, upstreams, read):
    """The commits the default branch stood at as the run that wrote doc captured the inputs its record names, off the session file
    that run handed off beside it; [] where none stands there, where it keeps another run's inputs, where a folder was renamed
    since, whose documents stood elsewhere then, and where this clone lacks one of the commits."""
    path = posixpath.join(posixpath.dirname(doc), _SESSIONS.get(kind_of(doc), "."))
    blob = _blob_at(specs, ref, path) if kind_of(doc) in _SESSIONS else None
    text = _text_at(specs, blob, path) if blob else ""
    try:
        kept_ = _kept_in(text, path) or []
    except LineageError:
        return []
    held = {(e["path"], e["blob"]) for e in kept_}
    if not upstreams or not all((e["path"], e["blob"]) in held and e["path"] in read for e in upstreams):
        return []
    commits = {e.get("ref_commit") for e in kept_}
    return sorted(commits) if all(c and _commit(specs, c) for c in commits) else []


def _own_moved(specs, ref, captured, doc):
    """What became on ref, since the capture, of the document the run writes: {path, was, current, added, changed, withdrawn}, its blob
    then and now, None where ref held none, and its items that differ, what an Epic waits for among them; {path, untold}, why that cannot be said; or None where nothing did, or
    where this checkout holds ref's copy, on disk or in its history, so that the run's own is built on it."""
    path = os.path.relpath(os.path.join(specs, doc), specs).replace(os.sep, "/")
    cur, then = _blob_at(specs, ref, path), next((e["ref_commit"] for e in captured if e.get("ref_commit")), None)
    if then is None or _git(specs, "cat-file", "-e", then + "^{commit}")[0] != 0:
        return {"path": path, "untold": "the clone lacks the commit this run began at" if then else "the capture names no commit"} if cur else None
    was = _blob_at(specs, then, path)
    if cur == was:
        return None
    disk = os.path.join(specs, path)
    if cur and (os.path.isfile(disk) and _hash_bytes(specs, _read_input(specs, path), path) == cur or _commit(specs, "HEAD") and _was_at(specs, "HEAD", path, cur)):
        return None
    kind, old, new = kind_of(path), *(_text_at(specs, b, path) if b else "" for b in (was, cur))
    return {"path": path, "was": was, "current": cur, **(compare(kind, old, new, waits=False) if kind and was and cur else dict.fromkeys(HOWS, []))}


def moved(specs, ref, captured, doc=None):
    """The captured inputs the default branch has moved since the run read them (document-lineage §8): {moved, gone, landed, noted, own}. An
    input is moved where ref's blob is not the copy the run read and either is not the one it held at the capture or that
    copy is an older one of ref's own, read from a checkout behind it; and a live item differs between that copy -- or,
    where the clone holds no such blob, the capture's default-branch copy -- and ref's. A copy that carried edits of its own
    branch, or that ref did not hold at all, is marked `amended`, and its items are those the default branch changed since
    the capture: read against that copy, its own edits would show as the branch's withdrawals. Where ref held none then, it
    is marked `new_there` too, and no item is listed. gone lists each the branch held then and holds no longer; landed, each
    document it gained that the run would have read (_landed); noted, each note left since beside doc (_new_notes), which is no move; own, what
    another session made of doc itself (_own_moved).
    With doc, the document the run writes, records at an altitude its kind does not consume are left out, as check does."""
    _need_ref(specs, ref)
    altitude = kinds()[kind_of(doc)].get("altitude") if doc and kind_of(doc) else None
    out = {"moved": [], "gone": [], "landed": _landed(specs, ref, captured, doc),
           "noted": _new_notes(specs, ref, doc, {e["path"]: e["blob"] for e in captured}) if doc else [],
           "own": _own_moved(specs, ref, captured, doc) if doc else None}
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
    return _kept_in(_read(specs, session), session)


def _kept_in(text, session):
    m = _KEPT.search(text)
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
    """Write a capture into a session file, over the one it keeps, else at its end; every other byte is kept. dropped: each path
    the file named and this capture does not, as where a run gives its capture files in two calls, not in one."""
    text = _read(specs, session)
    try:
        before = _kept_in(text, session) or []
    except LineageError:
        before = []  # written over, as it was before this said anything of it
    eol = _eol_of(text)
    block = ["## Inputs read", "", _KEPT_NOTE, "", "```json", "[", *("  " + json.dumps(e) + "," * (n < len(captured)) for n, e in enumerate(captured, 1)), "]", "```"]
    m = _KEPT.search(text)
    if m:
        end = m.end() - (m.group(0)[-1:] == "\r")
        text = text[:m.start()] + eol.join(block) + text[end:]
    else:
        text += ("" if text.endswith("\n") or not text else eol) + eol + eol.join(block) + eol
    _write(specs, session, text)
    return {"kept": session, "inputs": len(captured), "dropped": [e["path"] for e in before if e["path"] not in {c["path"] for c in captured}]}


def built(specs, doc):
    """The upstreams a document's own record names, or None where it carries none, and the place in the record, counting from
    1, of each whose path is outside its class, which is never read (document-lineage §1). A blob outside its class stands: no
    call hands it to git, and it compares as a copy the clone lacks (_cat_blob)."""
    found, has = read_record(_read(specs, doc))
    ups = [(n, e, _path_in_class(e["path"])) for n, e in enumerate(found["upstreams"], 1)]
    return [e for _, e, ok in ups if ok] if has else None, [n for n, _, ok in ups if not ok]


def _changes(path, link, old, new):
    """What a link lists of an upstream, in words, from the two copies' texts, each item in the lines it stands in, so that a run
    reads these and neither copy: of a changed one both texts in one, as `git diff --word-diff` marks them; of a withdrawn one what
    it said, and the line that says what became of it where the new copy keeps one."""
    kind = kind_of(path)
    was, now = (_said(kind, text) if kind else {"§file": _strip_frontmatter(text)} for text in (old, new))
    out = [f"# {path}", ""]
    for how, name in (("changed", "changed"), ("added", "new"), ("withdrawn", "withdrawn")):
        for key in link[how]:
            says = _word_diff(was.get(key, ""), now.get(key, "")) if how == "changed" else now.get(key, "") if how == "added" else "\n\n".join(
                [was.get(key, "")] + ([f"Now: {now[key]}"] if key in now else []))
            out += [f"## {name}: {key}", "", says, ""]
    return "\n".join(out)


def _word_diff(old, new):
    """Two texts in one: `[-…-]` stands in the old alone, `{+…+}` in the new alone."""
    import difflib
    a, b = (re.findall(r"\s+|\S+\s*", text) for text in (old, new))
    out = []
    for how, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=len(a) > 2000).get_opcodes():
        gone, come = "".join(a[i:j]), "".join(b[k:m])
        space = (come or gone)[len((come or gone).rstrip()):]  # outside the marks, so that they stand around words
        out.append(gone if how == "equal" else (f"[-{gone.rstrip()}-]" if gone.strip() else "") + (f"{{+{come.rstrip()}+}}" if come.strip() else "") + space)
    return "".join(out)


def resume(specs, ref, session, captured, doc=None, refined=None, texts=None):
    """What differs between the inputs a session file keeps and captured, those the session that goes on from it reads, and the
    capture that session goes on with (document-lineage §9). changed: each input read in another copy than the kept one, with
    the items that differ, by the altitude of doc's kind; new and gone: each only captured, or only the file, names; behind:
    each this checkout holds in an older copy of ref's than the kept one, whose kept entry stands, `taken`, to be read by its
    blob. recorded is false where the file keeps none.
    With refined, a document the run rewrites, in place of the session file, the inputs are those its own record names (§10),
    doc is that document, unchecked holds what built names by its place, and no_ard, for a specification, what check lists under
    that name. An input whose folder was renamed since is the one captured where it stands now (_where_now). texts: a list that
    gains what each changed input's items said and say (_changes)."""
    if refined is None:
        was, res = kept(specs, session), {}
    else:
        (was, unchecked), doc = built(specs, refined), refined
        res = {"unchecked": unchecked, "no_ard": []}
    res = {"recorded": was is not None, "changed": [], "new": [], "gone": [], "behind": [], **res}
    if was is None:
        return res, captured
    read, out, before = {e["path"] for e in captured}, [], {}
    for e in was:
        here = e["path"] if e["path"] in read else _where_now(specs, ref, e["path"])
        before[here] = (dict(e, path=here), () if here == e["path"] else (e["path"],))
    altitude = kinds()[kind_of(doc)].get("altitude") if doc and kind_of(doc) else None
    for e in captured:
        path, (old, stood) = e["path"], before.pop(e["path"], (None, ()))
        out.append(e)
        if old is None:
            res["new"].append(path)
        elif old["blob"] != e["blob"]:
            held = _held(specs, ref, path, was=stood)
            if e["blob"] in held and old["blob"] in held[:held.index(e["blob"])]:
                res["behind"].append(path)
                out[-1] = {**e, **old, "taken": True}  # a document's record holds no at_ref and no ref_commit: this capture's stand
                continue
            text = _cat_blob(specs, e["blob"])
            text = _read_input(specs, path).decode("utf-8", "replace") if text is None else text
            link = _link(specs, ref, doc, old, path, e["blob"], altitude, _skip_set(specs, ref, path), text, was=stood)
            if link is not None:
                if texts is not None and not link["unavailable"]:
                    texts.append(_changes(path, link, _cat_blob(specs, old["blob"]), text))
                res["changed"].append(dict({k: link[k] for k in ("current", "added", "changed", "withdrawn", "unavailable")}, path=path, read=link["recorded"]))
            if refined is not None and kind_of(doc) == "specification" and kind_of(path) == "decisions":
                res["no_ard"] += _unheld(specs, ref, os.path.relpath(os.path.abspath(doc), os.path.abspath(specs)).replace(os.sep, "/"), old, path, e["blob"], link, stood, text)
    res["gone"] = list(before)
    return res, out


_Part = collections.namedtuple("_Part", "path line lines live note")
_Part.__doc__ = """One item of a specification, or one section outside every item: its id path as the text writes it, () for a section; the line it
opens with; the lines that are its own, by their places in the document, open questions among them, and no item's beneath it;
whether it, and each item above it, is live; and whether it is a section of notes (_noted)."""


def _outline(text):
    """The _Parts of a specification.md, in its order. A test case, which opens on a bold line, ends at any heading; an item that is
    a heading, and a section, at one of its own depth or a higher."""
    row = kinds()["specification"]
    starts, dead = [re.compile(it["start"]) for it in row["items"]], re.compile(row["not_live"])
    lines = _strip_frontmatter(text).split("\n")
    code = _code("specification", lines)
    noted = _noted("specification", lines, code)
    out, stack = [_Part((), "", {}, True, False)], []  # stack: (depth, the item's part)
    for i, line in enumerate(lines):
        h = None if i in code else HEADING.match(line)
        item = next((m for m in (rx.search(line) for rx in starts) if m), None)  # in a code block too, as _lines_of has it
        if h or item:
            depth = len(h.group(1)) if h else 7
            stack = [s for s in stack if s[0] < depth]
        if item:
            above = stack[-1][1] if stack else _Part((), "", {}, True, False)
            part = _Part((*above.path, item.group(1)), line, {i: line}, above.live and not dead.search(line), False)
            out.append(part)
            stack.append((depth, part))
        elif h and not stack and (depth <= 2 or out[-1].path or (i in noted) != out[-1].note):
            out.append(_Part((), line, {i: line}, True, i in noted))
        elif i in code or not RULE.match(line):
            (stack[-1][1] if stack else out[-1]).lines[i] = line
    return out


def cited(specs, ref, doc, epic=None, ids=()):
    """(what a run on one Epic reads of a PRD-level specification in place of the whole of it, and that text) (document-lineage §11). doc: that
    specification, at ref, or as this checkout holds it where ref is None; epic: the epic.md, by its path; ids: more items to write
    out. The text holds, in the document's order, each live item the Epic cites outside its notes and its Out of scope, whole, or what
    replaced it, along the chain, and of a story it cites a part of, the story's own lines; the text outside every item, its notes left
    out; each open question, and each plain bullet of a section of notes, elsewhere that names an item written out or none; the line of every item that was replaced or withdrawn; and the
    title of every live story and criterion not written out, so that a run sees what it has not read. The text is None, and why says
    the reason, where the Epic's ids cannot bound what it takes of the document: the run then reads the whole."""
    if kind_of(doc) != "specification":
        raise LineageError(f"{doc} is no specification.md")
    if ref is None:
        text = _read(specs, os.path.join(specs, doc))
    else:
        blob = _blob_at(specs, ref, doc)
        if blob is None:
            raise LineageError(f"{doc} is not on {ref}")
        text = _text_at(specs, blob, doc)
    want = {_id_path(i) for i in ids}
    if () in want:
        raise LineageError("an --id that names no id")
    if epic is not None:
        why = []
        takes = _epic_ids(_read(specs, epic), why)
        if takes is None or takes.wider or all("#" in c[0] for c in takes.covers):
            return {"out": None, "why": why[0] if why else "its Covers takes a whole set in words" if takes.wider else "its Covers names no item of that specification"}, None
        want |= {c for c in takes.ids if "#" not in c[0]}  # a PRD's or an ARD's id is none of that document's
    parts = _outline(text)
    items_, at = [p for p in parts if p.path], {}
    for part in items_:
        at.setdefault(tuple(map(_part, part.path)), part)
    marker = re.compile(kinds()["specification"]["not_live"])
    show = lambda path: "/".join(f"[{x}]" for x in (at[path].path if path in at else path))

    def now(path, seen=()):
        """What stands for a cited item now: [its path] where it is live, those that replaced it or the item it stands under, [] where
        it was withdrawn; None where the document holds no such item, or names what replaced one in a circle."""
        if path not in at or path in seen:
            return None
        gone = next((path[:n] for n in range(1, len(path) + 1) if marker.search(at[path[:n]].line)), None)
        if gone is None:
            return [path]
        m = marker.search(at[gone].line)
        if "Withdrawn" in m.group(0):
            return []
        after = [i if len(gone) == 1 or i[0].startswith("U") else gone[:-1] + i for c in _CITED.findall(at[gone].line[m.start():]) for i in _id_paths(c)]
        found = [f for f in (now(i, (*seen, path)) for i in after) if f is not None]
        return [p for f in found for p in f] if found else None
    stands = {path: now(path) for path in sorted(want)}
    take = {p for found in stands.values() for p in found or ()}

    # 2 for an item written out whole, 1 for one whose own lines alone stand there, above an item written out, else 0
    above, grade = {t[:n] for t in take for n in range(1, len(t))}, {}
    for part in items_:
        path = tuple(map(_part, part.path))
        grade[id(part)] = 0 if not part.live else 2 if any(path[:n] in take for n in range(1, len(path) + 1)) else int(path in above)
    written = lambda part: grade.get(id(part), 0)
    asks = []  # the open points elsewhere that name an item written out, or, outside every item, none at all
    for part in parts:
        if not part.live or written(part) or not part.path and not part.note:  # a section outside every item stands there whole
            continue
        story, question = tuple(map(_part, part.path)), None
        plain = re.match(r"##\s+(?:Refinement notes|Engineering review)\b", part.line)  # there a plain bullet is open too, until it is ticked
        for line in [*part.lines.values(), ""]:
            if question and line.strip() and line[0] in " \t" and not re.match(r"\s*[-*]\s", line):
                question.append(line)
                continue
            if question:
                named = {i if i[0].startswith("U") else story[:_LEVELS.get(re.match("[A-Z]+", i[0]).group(0), 0)] + i
                         for c in _CITED.findall(" ".join(question)) for i in _id_paths(c) if "#" not in i[0]}  # a PRD's id names none of its items
                if not named and not story or any(i[:len(t)] == t or t[:len(i)] == i for n in named for i in now(n) or () for t in take):
                    asks += [f"{'Under ' + show(story) if story else 'In ' + part.line.lstrip('# ').strip()}:", *question]
            question = [line] if re.match(r"\s*[-*]\s+\[ \]\s", line) or plain and re.match(r"\s*[-*]\s+(?!\[[ xX]\])", line) else None
    whole, left = [p for p in items_ if written(p) == 2], [p for p in items_ if p.live and not written(p)]
    counts = lambda found: {name: sum(len(p.path) == n for p in found) for n, name in enumerate(("stories", "criteria", "test_cases"), 1)}
    title = lambda p: f"- {show(tuple(map(_part, p.path)))}{re.sub('^.*?' + re.escape('[' + p.path[-1] + ']'), '', p.line).replace('**', '').rstrip()}"
    body = lambda found: re.sub(r"\n{3,}", "\n\n", "\n".join(line for _, line in sorted(x for p in found for x in p.lines.items()))).strip("\n") + "\n"
    out = [f"# What an Epic takes of {doc}", "", "Written by lineage.py cited. Every other live item stands under *Not written out*, by its title alone.", "",
           "# Outside every item", "", body([p for p in parts if not p.path and not p.note and any(x.strip() for x in p.lines.values() if x != p.line)]),
           "# Written out", "", body([p for p in items_ if written(p)])]
    for name, lines in (("Open questions elsewhere that name one of these, or no item at all", asks), ("Replaced or withdrawn", [title(p) for p in items_ if marker.search(p.line)]),
                        ("Not written out", [title(p) for p in left if len(p.path) < 3])):
        out += [f"# {name}", "", *(lines or ["None."]), ""]
    return {"written": counts(whole), "not_written": counts(left), "replaced": {show(p): [show(x) for x in f] for p, f in stands.items() if f and f != [p]},
            "withdrawn": [show(p) for p, f in stands.items() if f == []], "absent": [show(p) for p, f in stands.items() if f is None]}, "\n".join(out)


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
    """A specs tree below its repository's top level: capture --from-ref reads the path from $SPECS_PATH, a
    check finds the downstream stale when its upstream moves, never absent, a document that lands or came after is named, and a
    renamed folder is found."""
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
        captured = capture(specs, "main", [f"{sub}/prd.md"], [])
        _put(os.path.join(specs, sub, "ard.md"), ARD)
        r.commit()
        got = moved(specs, "main", captured, os.path.join(specs, sub, "specification.md"))["landed"]
        _check("subdir: a document that lands", got == [f"{sub}/ard.md"], str(got))
        got = [a["upstream"] for a in check(specs, "main", [f"{sub}/specification.md"])["arrived"]]
        _check("subdir: one that came after", got == [f"{sub}/ard.md"], str(got))
        r.run("mv", f"specs/{sub}", "specs/specifications/PRD-1-pay")
        r.commit()
        res = check(specs, "main", ["specifications/PRD-1-pay/specification.md"])
        _check("subdir: a renamed folder", res["absent"] == [] and [s["upstream"] for s in res["stale"]] == ["specifications/PRD-1-pay/prd.md"], json.dumps(res))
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


def test_frontmatter_keys_that_count():
    """An Epic's target: and each component of an ARD's components: are compared, however they are written; a component asks
    nothing of a specification, nor of an Epic that builds nothing in it."""
    head = "---\nkind: ard\nkey: PRD-1\n%s---\n# ARD\n"
    web = "components:\n  - id: shop:web\n    paths: [web, ui]\n  - id: shop:api\n"
    same = ("components:\n- id: \"shop:api\"  # the service\n  kind: code\n  paths: [api]\n- id: shop:web\n  paths:\n    - ui\n    - web\n",
            "components:\n  # both\n  - paths: [ui, web]\n    id: shop:web\n  - id: shop:api\n    paths:\n    - api\n")
    for text in same:
        r = compare("ard", head % web, head % text)
        _check("front: one set written two ways", not any(r.values()), str(r))
    for old, new, want in (
            ("paths: [web, ui]", "paths: [web]", ([], ["§components/shop:web"], [])),
            ("  - id: shop:api\n", "", ([], [], ["§components/shop:api"])),
            ("  - id: shop:api\n", "  - id: shop:api\n    kind: deploy\n", ([], ["§components/shop:api"], [])),
            ("  - id: shop:api\n", "  - id: shop:api\n  - id: ops\n", (["§components/ops"], [], []))):
        r = compare("ard", head % web, head % web.replace(old, new))
        _check(f"front: {new!r}", tuple(r[h] for h in HOWS) == want, str(r))
    r = compare("ard", head % web, head % "components: [{id: shop:web}]\n")  # a form it does not read apart
    _check("front: a form not read is one item", r["added"] == ["§components"], str(r))
    r = compare("ard", head % "title: a\n", head % "title: b\nworkitem_key: X-1\n")
    _check("front: no other key counts", not any(r.values()), str(r))
    for a, b, moved_ in (("target: shop:web", "target: 'shop:web'  # the page", False), ("target: shop:web", "target: billing:api", True),
                         ("kept_whole: \"a\"", "kept_whole: \"b\"", False), ("target:", "target: null", False)):
        r = compare("epic", "---\nkind: epic\n%s\n---\n# E\n" % a, "---\nkind: epic\n%s\n---\n# E\n" % b)
        _check(f"front: {a} to {b}", r["changed"] == (["§target"] if moved_ else []) and not r["added"], str(r))

    def body(r):
        epic, ard = _epic_chain(r, EPIC.replace("key: PRD-1-01\n", "key: PRD-1-01\ntarget: shop:web\n").replace("### Out", "- Also touches: shop:k8s — its manifest\n\n### Out"))
        r.write(ard, ARD.replace("upstreams: []\n", web + "  - id: shop:k8s\n    kind: deploy\nupstreams: []\n"))
        r.commit()
        folder = os.path.dirname(epic)
        own, design = folder + "/specification.md", folder + "/design.md"
        for doc, text, ups in ((epic, r.read(epic), [r.prd, r.spec, ard]), (own, SPEC, [r.prd, ard, epic]), (design, "# D\n", [ard, epic]), (r.spec, SPEC, [r.prd, ard])):
            r.write(doc, text)
            stamp(r.root, "main", os.path.join(r.root, doc), capture(r.root, "main", ups, []))
            r.commit()
        captured = capture(r.root, "main", [ard, epic], [])

        def links():
            res = check(r.root, "main", [own, design])
            return [(s["downstream"], s["upstream"], *(s[h] for h in HOWS), s["touches"], s["unsure"]) for s in res["stale"]], res["recommend"]
        _edit(r, epic, "target: shop:web\n", "")
        for doc in (own, design):
            stamp(r.root, "main", os.path.join(r.root, doc), capture(r.root, "main", [e["path"] for e in read_record(r.read(doc))[0]["upstreams"]], []))
        r.commit()
        first = capture(r.root, "main", [epic], [])
        _edit(r, epic, "key: PRD-1-01\n", "key: PRD-1-01\ntarget: shop:web\n")
        _check("front: a first target is no move", links() == ([], None), str(links()))
        got = [(m["path"], m["added"]) for m in moved(r.root, "main", first, os.path.join(r.root, design))["moved"]]
        _check("front: save to a run it arrives in", got == [(epic, ["§target"])], str(got))
        for doc in (own, design):
            stamp(r.root, "main", os.path.join(r.root, doc), capture(r.root, "main", [e["path"] for e in read_record(r.read(doc))[0]["upstreams"]], []))
        r.commit()
        _edit(r, ard, "  - id: shop:api\n", "  - id: shop:api\n    paths: [server]\n  - id: ops\n")
        _check("front: another Epic's component asks nothing", links() == ([], None), str(links()))
        _edit(r, ard, "paths: [web, ui]", "paths: [web]")
        what = ([], ["§components/shop:web"], [], ["§components/shop:web"], [])
        _check("front: its own does, of the Epic and its design", links() == ([(epic, ard, *what), (design, ard, *what)], "stop"), str(links()))
        got = [(m["path"], m["changed"]) for m in moved(r.root, "main", captured, os.path.join(r.root, design))["moved"]]
        _check("front: while a design is written too", got == [(ard, ["§components/shop:web"])], str(got))
        got = moved(r.root, "main", captured, os.path.join(r.root, own))["moved"]
        _check("front: a specification is asked nothing by it", got == [], json.dumps(got))
        _edit(r, ard, "id: shop:k8s\n    kind: deploy", "id: shop:k8s\n    kind: deploy\n    paths: [ops/k8s]")
        _check("front: one it also touches", links()[0][0][3] == ["§components/shop:k8s", "§components/shop:web"], str(links()))
        _edit(r, epic, "target: shop:web", "target: billing:api")
        got = [(s[0], s[3]) for s in links()[0] if s[1] == epic]
        _check("front: an Epic given another component", got == [(own, ["§target"]), (design, ["§target"])], str(links()))
    _with_repo(body)

    def bare(r):
        """An ARD of a release before components: gets its first ones; the next change to one of them is a move for whoever read them."""
        epic, ard = _epic_chain(r, EPIC.replace("key: PRD-1-01\n", "key: PRD-1-01\ntarget: shop:web\n"))
        ask = lambda: [(s["added"], s["changed"], s["withdrawn"]) for s in check(r.root, "main", [epic])["stale"]]
        _edit(r, ard, "key: PRD-1\n", "key: PRD-1\n" + web)
        _check("front: the first components are no move", ask() == [], str(ask()))
        _edit(r, ard, "one gateway.", "two gateways.")
        _check("front: and hide no other", ask() == [([], ["[AD#1]"], [])], str(ask()))
        stamp(r.root, "main", os.path.join(r.root, epic), capture(r.root, "main", [r.prd, r.spec, ard], []))
        r.commit()
        _edit(r, ard, "paths: [web, ui]", "paths: [web]")
        _check("front: a component read before", ask() == [([], ["§components/shop:web"], [])], str(ask()))
    _with_repo(bare)

    def later(r):
        """What changes once a first value stands is told of a document older than both, by a log of the upstream alone."""
        epic, ard = _epic_chain(r)
        own = os.path.dirname(epic) + "/specification.md"
        design = os.path.dirname(epic) + "/design.md"
        _stamped(r, own, SPEC, epic)
        _stamped(r, design, "# D\n", ard)
        ask = lambda *more: [(s["downstream"], s["added"], s["changed"]) for s in check(r.root, "main", [own, *more])["stale"]]
        _edit(r, epic, "key: PRD-1-01\n", "key: PRD-1-01\ntarget: shop:web\n")
        _edit(r, ard, "key: PRD-1\n", "key: PRD-1\n" + web)
        _check("front: a first target and first components", ask() == [], str(ask()))
        _edit(r, ard, "  - id: shop:api\n", "  - id: shop:api\n    paths: [server]\n")
        _check("front: another Epic's component since", ask() == [], str(ask()))
        _edit(r, ard, "paths: [web, ui]", "paths: [web]")
        _check("front: its own since", ask() == [(epic, ["§components/shop:web"], [])], str(ask()))
        _edit(r, epic, "target: shop:web", "target: shop:api")
        _check("front: another target since", (own, ["§target"], []) in ask(), str(ask()))
        _edit(r, epic, "target: shop:api", "target: shop:web")
        _check("front: and the first again", [d for d, *_ in ask()] == [epic], str(ask()))
        logs, real = [], globals()["_git"]
        globals()["_git"] = lambda specs, *a, **k: (logs.append(a[-1]) if a[0] == "log" and "--raw" in a else None, real(specs, *a, **k))[1]
        try:
            told = ask(design)
        finally:
            globals()["_git"] = real
        _check("front: one log of the file for all built on it", len(told) == 2 and len([p for p in logs if p.endswith("ard.md")]) == 1, str(logs) + str(told))
    _with_repo(later)


def test_published_changes_no_item():
    """A person sets it once the ids are contracts (specification-format, Header), and changes no requirement by it."""
    r = compare("specification", SPEC, SPEC.replace("- **Published**: no", "- **Published**: yes"))
    _check("published", not any(r.values()), str(r))


def test_a_marker_in_a_requirement_s_own_words():
    """Only a specification marks an item superseded or withdrawn on its own opening line; anywhere else the words are the item's, and
    a marked id that opens a second line is no crash."""
    for kind, line, new in (("prd", "- [AC#1] A consent reads Given — Withdrawn — Expired.", "- [AC#1] A consent reads Given — Withdrawn — Lapsed."),
                            ("inventory", "| [BR#1] | Closed — Superseded by the new form | p. 1 |", "| [BR#1] | Closed — Superseded by the old form | p. 1 |")):
        r = compare(kind, line + "\n", new + "\n")
        _check(f"marker: {kind}", r["changed"] == [line.split()[1]], str(r))
    twice = "# P\n\n## A\n\n### [US#2]: Pay — Withdrawn\n\n## C\n\n- [US#2] again\n  more\n"
    r = compare("prd", "# P\n\n## A\n\n### [US#2]: Pay\n", twice)
    _check("marker: an id that opens two lines", r["changed"] == ["[US#2]"], str(r))
    twice = SPEC.replace("### [U02]: Pay by invoice", "### [U02]: Pay by invoice — Withdrawn 2026-11-03: gone") + "\n### [U02]: Pay by invoice\n\nAgain.\n"
    r = compare("specification", SPEC, twice)
    _check("marker: and in a specification", r["withdrawn"] == ["[U02]"] and not r["changed"], str(r))


def test_a_cwe_link_is_no_part_of_a_decision():
    """ard-format, Architecture governance: adding the link to a decision's Prevents is no change to it."""
    base = "# A\n\n## Architecture decisions\n\n### [AD#1]: Bind\n\n**Prevents:** injected SQL.\n**Rule:** bind it, [as OWASP says](https://owasp.org/x).\n"
    one, two = ("[CWE-%d](https://cwe.mitre.org/data/definitions/%d.html)" % (n, n) for n in (89, 564))
    for new in (f"injected SQL ({one}).", f"injected SQL — {one}.", f"injected SQL, {one} and {two}.", f"injected SQL ({one}, {two}).", f"{one} — injected SQL.", f"injected SQL {one}.", f"injected SQL (see {one}).", f"injected SQL, cf. {one}."):
        text = base.replace("injected SQL.", new)
        for a, b in ((base, text), (text, base)):
            r = compare("ard", a, b)
            _check(f"cwe: {new}", not any(r.values()), str((r, items("ard", text))))
    for new in (f"injected SQL and drift ({one}).", "injected SQL (CWE-89)."):
        r = compare("ard", base, base.replace("injected SQL.", new))
        _check(f"cwe: {new} is a change", r["changed"] == ["[AD#1]"], str(r))
    r = compare("ard", base, base.replace("owasp.org/x", "owasp.org/y"))
    _check("cwe: another link is the decision's", r["changed"] == ["[AD#1]"], str(r))


def test_an_epic_s_checklist_is_its_text():
    """A criterion people write as a checklist line counts, and its tick does not; a question or a known weakness is a note."""
    epic = "---\nkind: epic\n---\n# E\n\n## Acceptance criteria\n- [ ] Given a cart, when it is paid, then it is empty.\n\n## Covers\n- [US#1]\n"
    for old, new, want in (("then it is empty.", "then it is kept.", ["§Acceptance criteria"]), ("- [ ] Given", "- [x] Given", []), ("- [ ] Given", "- Given", []),
                           ("## Covers", "- [ ] Known weakness: CWE-89 — see the register\n\n## Covers", []), ("## Covers", "## Open questions\n\n- [ ] Which cart?\n\n## Covers", [])):
        r = compare("epic", epic, epic.replace(old, new))
        _check(f"checklist: {new!r}", r["changed"] == want and not r["added"] and not r["withdrawn"], str(r))


def _fixed():
    """[(what it is, a fixed line, the same one ticked, the same one in other words)], a request, a need and each answer and word among them."""
    build, words, a, b = _fixed_lines().build, "Keep the card number", "PRD-1-01", "PRD-1-02"
    held = [("[U02/AC03]", None), (None, "Given a card, when it is kept, then [AC#4] holds")]
    return [(kind, build(kind, **parts), ticked or "- [x] " + build(kind, **parts)[2:], build(kind, **dict(parts, **other))) for kind, parts, ticked, other in (
        ("asked", dict(key=b, words=words, document="design.md"), build("asked", key=b, words=words, document="design.md", box="x", mark=("accepted", b, "design.md", "`[U02/AC03]`")), dict(words="Keep it")),
        ("need", dict(words=words), build("need", words=words, box="x"), dict(fits=("PRD-1-09", "epics/PRD-1-cards"))),
        ("new-epic", dict(words=words), None, dict(words="Keep it")),
        ("accepted", dict(key=a, words=words, requirements=held), None, dict(requirements=held[:1])),
        ("changed", dict(key=a, words=words, change="Keep the last digits", requirements=held), None, dict(change="Keep none")),
        ("refused", dict(key=a, words=words, reason="no card number is stored, as [AD#2] says"), None, dict(reason="nobody pays by card")),
        ("enough", dict(key=b, words=words, change="Keep the last digits"), None, dict(change="Keep none")),
        ("not-enough", dict(key=b, words=words, change="Keep the last digits"), None, dict(change="Keep none")),
        ("settled", dict(key=b, words=words, how="the shop asks for it each time"), None, dict(how="the need is gone")))]


def _in_place(kind, line):
    """A document of <kind> with <line>, whole lines or none, where its Epic writes such a line."""
    line = line and line + "\n"
    if kind == "specification":
        return SPEC.replace("## User stories\n", f"## Scope\n\n### In scope\n\n- Cards\n\n### Out of scope\n\n- Cash\n\n{line}\n## User stories\n", 1)
    if kind == "epic":
        return EPIC + f"\n## Acceptance criteria\n\n- Given a cart, when it is paid, then it is empty.\n\n## Dependencies\n\n- The shop's own.\n{line}\n## Rollout\n\n- None.\n"
    return f"---\nkind: design\n---\n# D\n\n## Risks & mitigations\n\n- The queue fills up: it is drained each night.\n{line}\n## Rollout\n\nIn one step.\n"


def test_a_fixed_line_moves_no_document():
    """[U08/AC01]: a line in which an Epic speaks about a request or a need changes none of the three documents, whether it is added, ticked,
    changed or taken out, on one line or on two."""
    none, lines = {"added": [], "changed": [], "withdrawn": []}, _fixed()
    _check("each of the nine", [what for what, *_ in lines] == list(_fixed_lines().KINDS), str(lines))
    for kind in ("specification", "epic", "design"):
        without = _in_place(kind, "")
        for what, line, ticked, other in lines:
            far = line.replace(": ", ":\n  ", 1)
            for name, old, new in (("added", "", line), ("ticked", line, ticked), ("changed", line, other), ("over two lines", line, far), ("two lines changed", far, other.replace(" ", "\n  ", 3)), ("taken out", far, "")):
                old, new = _in_place(kind, old), _in_place(kind, new)
                r = compare(kind, old, new)
                _check(f"{kind}: {what} {name}", old != new and r == none and _said(kind, old) == _said(kind, new) == _said(kind, without), str(r))
        every = _in_place(kind, "\n".join(line for _, line, _, _ in lines))
        _check(f"{kind}: all nine, with the line ends of Windows", compare(kind, without, every.replace("\n", "\r\n")) == none)
        beside = _in_place(kind, lines[0][1] + "\n- Cards of another bank stay out.")
        _check(f"{kind}: an ordinary line behind one counts", compare(kind, without, beside)["changed"] != [], str(compare(kind, without, beside)))


def test_a_requirement_an_answer_names_still_moves_it():
    """[U08/AC01/TC04], [U08/AC02]: what changes beside a fixed line counts as before, the requirement that an answer names among it."""
    asked = next([line, ticked] for what, line, ticked, _ in _fixed() if what == "asked")
    by_id, by_text = (_fixed_lines().build("accepted", key="PRD-1-01", words="Keep the card number", requirements=[name])
                      for name in (("[U01/AC01]", None), (None, "Given a cart, when it is paid, then it is empty.")))
    for name, spec, epic in (("a tick beside it", asked, asked), ("an answer that names it", [by_id] * 2, [by_text] * 2)):
        r = compare("specification", _in_place("specification", spec[0]), _in_place("specification", spec[1]).replace("shall record the payment", "shall log the payment"))
        _check(f"a criterion and {name}", r == {"added": [], "changed": ["[U01]/[AC01]"], "withdrawn": []}, str(r))
        r = compare("epic", _in_place("epic", epic[0]), _in_place("epic", epic[1]).replace("then it is empty", "then it is kept"))
        _check(f"an Epic's criterion and {name}", r == {"added": [], "changed": ["§Acceptance criteria"], "withdrawn": []}, str(r))
    looks = "- accepted for [[PRD-1-01]]: x"
    _check("a line that only looks like one is text", compare("design", _in_place("design", ""), _in_place("design", looks))["changed"] == ["§Risks & mitigations"])
    _check("a document of another kind has none", compare("prd", PRD, PRD + "\n## Scope\n\n" + asked[0] + "\n")["added"] == ["§Scope"])


def test_a_fixed_line_is_no_point():
    """An open need is no note of another run, and no open question that asked lists; what stands beside it keeps its line."""
    for what, line, _, _ in _fixed():
        text = EPIC + f"\n## Refinement notes\n\n- One.\n{line}\n- [ ] Two,\n  over two lines.\n"
        want = [(n, said) for n, said in enumerate(text.split("\n"), 1) if said in ("- One.", "- [ ] Two,")]
        _check(f"notes beside a line: {what}", points("epic.md", text, True) == [[want[0][0], "One."], [want[1][0], "Two, over two lines."]], str(points("epic.md", text, True)))
        text = _in_place("design", line + "\n- [ ] Which queue?")
        _check(f"open points beside a line: {what}", [said for _, said in points("design.md", text, False)] == ["Which queue?"], str(points("design.md", text, False)))


def test_an_id_in_repeated_words_is_none_the_document_cites():
    """An answer repeats the words of another Epic, and names requirements of its own one: no id in it is one its document cites."""
    for what, line, _, _ in _fixed():
        for text in (EPIC + f"\n## Dependencies\n\n{line}\n", EPIC + f"\n## Dependencies\n\n- Accepted for [[PRD-1-02]]: \"[AC#1] to [AC#9]\" — [U09/AC09], [AC07]\n{line}\n"):
            _check(f"an Epic cites the same: {what}", epic_cites(text) == epic_cites(EPIC), str(epic_cites(text)))
        notes = _strip_frontmatter(EPIC + f"\n## Refinement notes\n\n- [ ] [AC#7] is open.\n{line}\n")
        _check(f"and its notes name none in it: {what}", _notes_name("epic", notes) == _notes_name("epic", notes.replace(line, "")) != set(), str(_notes_name("epic", notes)))
        _check(f"and a design none: {what}", not _named(_own("design", _strip_frontmatter(_in_place("design", line)))), _own("design", _in_place("design", line)))
    _check("while an ordinary line does", _named(_own("design", "- As [AD#2] says.\n")) == {"AD#2"})
    opens = "## Dependencies\n\n" + _fixed_lines().build("accepted", key="PRD-1-02", words="Keep <!-- the card number", requirements=[("[U09/AC09]", None)]) + "\n\n## Covers"
    for name, text in (("a comment at the end", EPIC + "\n<!-- a remark -->\n"), ("one among the ids", EPIC.replace("\n- [U01/AC01]", "\n<!-- a remark -->\n- [U01/AC01]"))):
        _check(f"repeated words that open a comment hide no id behind them: {name}", epic_cites(text.replace("## Covers", opens)) == epic_cites(EPIC), str(epic_cites(text.replace("## Covers", opens))))


def _depends(*lines, epic=None):
    """The Epic of these tests with a line about another team, and then these, under its `## Dependencies`."""
    return (epic or EPIC) + "\n## Dependencies\n\n" + "".join(line + "\n" for line in ("- The shop's own.", *lines)) + "\n## Rollout\n\n- In one step.\n"


def test_a_line_on_what_an_epic_waits_for_moves_no_document():
    """[U04/AC13]: a list item under `## Dependencies` that names an Epic of the PRD, or says that the Epic waits for no other, changes no
    document, however it is worded; every other line there does, and the same words in another section do."""
    none, D, save = {"added": [], "changed": [], "withdrawn": []}, _dependency_lines(), "- [[PRD-1-02]]: the alerts"
    asked = _fixed()[0][1]
    for name, was, now in (
            ("one reworded", "- The list of alerts, which [[PRD-1-02]] saves", D.build("waits", ["PRD-1-02"], "the list of alerts")),
            ("a wrong key corrected", "- [[PRD-1-44]]: the alerts", "- [[PRD-1-04]]: the alerts"),
            ("the first one in the place of none", "- No other Epic of this PRD.", save),
            ("one not waited for any more", save, D.build("named", ["PRD-1-02"], "the alerts")),
            ("the words of an earlier release", save, "- PRD-1-02 \u2014 the alerts; this Epic does not wait for it"),
            ("one with a box and over three lines", save, "- [x] [[PRD-1-02]]:\n  the alerts\nand their list"),
            ("one taken out", save, ""), ("a second one", save, "- [[PRD-1-02]] and [[PRD-1-03]]: the alerts\n- [[PRD-1-03]]: the mail"),
            ("one set in beneath another", save, save + "\n    - [[PRD-1-03]]: the mail"),
            ("one set in beneath a request", asked, asked + "\n    - [[PRD-1-03]]: the mail"),
            ("a request set in beneath one", save, save + " and their list\n    " + asked),
            *((f"a period behind {said!r}", "- " + said, f"- {said}.") for said in D.NOTHING)):
        was, now = _depends(was), _depends(now)
        for a, b in ((was, now), (now, was), (was, now.replace("\n", "\r\n")), ("\ufeff" + was, now)):
            _check(f"waits: {name}", a != b and compare("epic", a, b) == none and _said("epic", a) == _said("epic", b), str(compare("epic", a, b)))
        _check(f"waits: {name}: a change of the text all the same", compare("epic", was, now, waits=False) == dict(none, changed=["§Dependencies"]), str(compare("epic", was, now, waits=False)))
    for name, more in (("a line about a team", "- The team of the web shop: the new font"), ("other words for no wait", "- Nothing to wait for."), ("one that only opens as none", "- None of the shops waits."),
                       ("a key of another PRD", "- [[PRD-2-01]]: the accounts"), ("a longer key", "- [[PRD-1-02-03]]: the accounts"),
                       ("an item without a key set in beneath one", save + "\n  - The font changes too."), ("a second paragraph of one", save + "\n\n  The font changes too."),
                       ("a paragraph", "\nThe alerts of [[PRD-1-02]] come first."), ("a quotation", "\n> [[PRD-1-02]] saves the alerts"), ("one in a code block", "\n```\n" + save + "\n```"),
                       ("a key that a comment alone names", "- The mail <!-- [[PRD-1-02]] -->")):
        got = compare("epic", _depends(), _depends(more))
        _check(f"waits: {name} counts", got == dict(none, changed=["§Dependencies"]), str(got))
    got = compare("epic", _depends(), _depends().replace("- In one step.\n", "- In one step.\n" + save + "\n"))
    _check("waits: the same line in another section counts", got == dict(none, changed=["§Rollout"]), str(got))
    lost = EPIC.replace("key: PRD-1-01\n", "")
    got = compare("epic", _depends(epic=lost), _depends(save, epic=lost))
    _check("waits: without a key in the head, whose PRD it is cannot be told, and each counts", got == dict(none, changed=["§Dependencies"]), str(got))
    _check("waits: in a specification a line counts as ever", compare("specification", SPEC + "\n## Dependencies\n\n- One.\n", SPEC + "\n## Dependencies\n\n- One.\n" + save + "\n")["changed"] == ["§Dependencies"])

    def body(r):
        old = "- The list of alerts, which [[PRD-1-02]] saves"
        epic, ard = _epic_chain(r, _depends(old))
        spec = os.path.dirname(epic) + "/specification.md"
        _stamped(r, spec, SPEC, r.prd, ard, epic)
        ask = lambda **kw: [(s["downstream"], s["upstream"], s["changed"]) for s in check(r.root, "main", [spec], **kw)["stale"]]
        read = capture(r.root, "main", [epic], [])
        for a, b in ((old, "- [[PRD-1-44]]: the list of alerts"), ("[[PRD-1-44]]", "[[PRD-1-02]]"), ("[[PRD-1-02]]: the list of alerts", "[[PRD-1-02]]: the list of alerts ([AD#9])")):
            _edit(r, epic, a, b)
            _check(f"waits: a check says nothing of {b!r}", ask() == ask(disk=False) == [], str(ask()))
            _check(f"waits: nor does a run that read the Epic before {b!r}", moved(r.root, "main", read, os.path.join(r.root, spec))["moved"] == [])
        _edit(r, ard, "invoices are mailed", "invoices are posted")
        link = next(s for s in check(r.root, "main", [epic])["stale"] if s["upstream"] == ard)
        _check("waits: a decision that such a line alone cites is one the Epic cites", (link["touches"], link["unsure"]) == (["[AD#9]"], []), json.dumps(link))
        _edit(r, ard, "invoices are posted", "invoices are mailed")
        _edit(r, epic, "- The shop's own.", "- The shop's own.\n- The team of the web shop: the new font")
        _check("waits: another line there is a move", ask() == ask(disk=False) == [(spec, epic, ["§Dependencies"])], str(ask()))
    _with_repo(body)


def test_a_wait_that_brings_an_id_asks_again():
    """A line about waiting that comes to cite a decision whose change was accepted for the Epic before asks about it again; and what another
    session made of the Epic a run writes names its waits, which are none of its requirements."""
    def body(r):
        epic, ard = _epic_chain(r, _depends("- [[PRD-1-02]]: the alerts"))
        spec = os.path.dirname(epic) + "/specification.md"
        doc = os.path.join(r.root, spec)
        _edit(r, ard, "invoices are mailed", "invoices are posted")
        r.write(spec, SPEC)
        stamp(r.root, "main", doc, capture(r.root, "main", [epic], []))
        accept(r.root, doc, check(r.root, "main", [epic]))
        r.commit()
        ask = lambda: check(r.root, "main", [epic], accepted_from=[doc])
        _check("waits: accepted", ask()["stale"] == [] and [(a["upstream"], a["held_by"], a["void"]) for a in ask()["accepted"] if a["downstream"] == epic] == [(ard, [spec], [])], json.dumps(ask()))
        _edit(r, epic, "[[PRD-1-02]]: the alerts", "[[PRD-1-02]] and [[PRD-1-03]]: the alerts")
        _check("waits: one that cites nothing new asks nothing", ask()["stale"] == [], json.dumps(ask()["stale"]))
        _edit(r, epic, "[[PRD-1-03]]: the alerts", "[[PRD-1-03]]: the alerts ([AD#9])")
        got = [(s["upstream"], s["taken"], s["touches"], s["held_by"], s["void"]) for s in ask()["stale"]]
        _check("waits: one that cites the decision asks again", got == [(ard, ["[AD#9]"], ["[AD#9]"], [spec], [])], json.dumps(ask()["stale"]))
    _with_repo(body)

    def written(r):
        epic, _ = _epic_chain(r, _depends("- [[PRD-1-02]]: the alerts"))
        read = capture(r.root, "main", [r.prd], [])
        r.run("branch", "mine")
        _edit(r, epic, "[[PRD-1-02]]: the alerts", "[[PRD-1-03]]: the alerts")
        r.run("switch", "-q", "mine")
        got = moved(r.root, "main", read, os.path.join(r.root, epic))["own"]
        _check("waits: what became of the Epic the run writes", got and (got["path"], got["changed"], got["added"], got["withdrawn"]) == (epic, ["§Dependencies"], [], []), json.dumps(got))
    _with_repo(written)


def test_whose_answer_counts_and_which_count_for_nothing():
    """Each link that check names has the document that holds the answer by which it counts as up to date, and each answer that counts for nothing:
    one on the copy a document was built from or an earlier one, one on a copy that stands on a branch alone, and one on none that ever was.
    With disk off, an answer is read at the ref alone."""
    def body(r):
        r.chain()
        doc, at = os.path.join(r.root, r.design), lambda ref: r.run("rev-parse", f"{ref}:{r.prd}")
        built, made = at("main"), "e" * 40
        _edit(r, r.prd, "within one minute", "within two minutes")
        two = at("main")
        r.run("switch", "-q", "-c", "other")
        _edit(r, r.prd, "within two minutes", "within nine minutes")
        lone = at("other")
        r.run("switch", "-q", "main")
        ask = lambda **kw: check(r.root, "main", [r.spec], accepted_from=[doc], **kw)
        answer = lambda *blobs: _write_record(r.root, doc, accepted=[{"path": r.prd, "blob": b} for b in blobs])
        void = lambda *blobs: [{"by": r.design, "blob": b} for b in blobs]
        said = lambda res: [(how, e["upstream"], e["held_by"], e["void"]) for how in ("accepted", "stale") for e in res[how]]
        _check("answers: none", said(ask()) == [("stale", r.prd, [], [])], json.dumps(ask()))
        answer(two)
        _check("answers: one in this checkout", said(ask()) == [("accepted", r.prd, [r.design], [])], json.dumps(ask()))
        _check("answers: which the ref does not hold", said(ask(disk=False)) == [("stale", r.prd, [], [])], json.dumps(ask(disk=False)))
        r.commit()
        _check("answers: and holds now", said(ask(disk=False)) == said(ask()) == [("accepted", r.prd, [r.design], [])], json.dumps(ask(disk=False)))
        answer(made, built, lone, two)
        r.commit()
        _check("answers: beside three that count for nothing", said(ask()) == [("accepted", r.prd, [r.design], void(made, built, lone))], json.dumps(ask()))
        answer(made, lone)
        r.commit()
        _check("answers: only such ones", said(ask()) == [("stale", r.prd, [], void(made, lone))] and ask()["stale"][0]["accepted_copy"] is None, json.dumps(ask()))
        answer(made, two)
        _edit(r, r.prd, "within two minutes", "within three minutes")
        got = ask()
        _check("answers: one that a later move outran", said(got) == [("stale", r.prd, [r.design], void(made))] and got["stale"][0]["accepted_copy"]["blob"] == two, json.dumps(got))
    _with_repo(body)


def test_kept_answers_change_no_check():
    """check says the same with what git answered kept and without, and asks git less; what a ref names is asked each time, and nothing is kept
    beyond the block."""
    def body(r):
        epic, ard = _epic_chain(r)
        _edit(r, ard, "one gateway.", "two gateways.")
        ask, gr, calls = lambda: check(r.root, "main", [epic, r.design]), _git_read(), []
        real = gr.run

        def counted(read, *args, **kw):
            calls.append(args[0])
            return real(read, *args, **kw)
        gr.run = counted
        try:
            without = ask()
            calls.clear()
            _check("kept: the same without", ask() == without and without["stale"] != [], json.dumps(without))
            asked = len(calls)
            with keeping(r.root):
                first = ask()
                calls.clear()
                _check("kept: the same with it, and again", first == ask() == without, json.dumps(first))
                _check("kept: git is asked less", len(calls) < asked, f"{len(calls)} of {asked}")
                _edit(r, ard, "two gateways.", "one gateway.")
                _check("kept: what a ref names is asked again", ask()["stale"] == [], json.dumps(ask()))
        finally:
            gr.run = real
        _check("kept: nothing beyond it", _ANSWERS == {}, str(list(_ANSWERS)))
    _with_repo(body)


def test_the_mark_of_a_finished_epic():
    """[U06/AC11]: finish writes a mark into the head of an epic.md that fits its text less its notes and the saved answers. A second call writes the
    same bytes, and no file is written where one of them is no epic.md or cannot be read."""
    line = f"finished: {fingerprint(EPIC)}\n"
    whole = EPIC.replace("key: PRD-1-01\n", "key: PRD-1-01\n" + line)
    in_head = lambda more: whole.replace("key: PRD-1-01\n", "key: PRD-1-01\n" + more)
    for name, text, fits in (
            ("as it was written", whole, True), ("a review note since", whole + "\n## Engineering review\n\n- [ ] A gap.\n", True), ("an open question since", whole + "\n### Open questions\n\n- [ ] Which card?\n", True),
            ("a request since", whole.replace("- Paying by card ([AD#2]).\n", "- Paying by card ([AD#2]).\n" + _fixed()[0][1] + "\n"), True), ("the line ends of Windows", whole.replace("\n", "\r\n"), True),
            ("a byte order mark", "\ufeff" + whole, True), ("trailing blanks and a blank line", whole.replace("## Scope\n", "## Scope  \n\n"), True),
            ("a saved answer", in_head("accepted:\n  - path: a/prd.md\n    blob: %s\n" % ("a" * 40)), True), ("another line of the head behind it", in_head("accepted:\n  - path: a/prd.md\ncode: none\n"), False),
            ("a sentence of its scope", whole.replace("Paying by card", "Paying by cash"), False), ("a line on what it waits for", whole + "\n## Dependencies\n\n- [[PRD-1-02]]: the alerts\n", False),
            ("a takeover", in_head("took_over: [PRD-1-02]\n"), False), ("an owner", in_head("assignee: Ada\n"), False), ("its record", in_head("upstreams: []\n"), False),
            ("two marks", in_head(line), False), ("another text's mark", whole.replace(line, "finished: 0123456789abcdef\n"), False), ("no mark", EPIC, False), ("one in its text alone", EPIC + "\n" + line, False)):
        _check(f"mark: {name}", marked(text) is fits, text[:200])
    _check("mark: no change of a requirement", compare("epic", EPIC, whole) == {"added": [], "changed": [], "withdrawn": []})
    _check("mark: a saved answer is no text of its own", unsaved(in_head("accepted:\n  - path: a/prd.md\n")) == unsaved(whole) == EPIC)

    def body(r):
        one, two = f"{r.dir}/EPIC-PRD-1-01-cards/epic.md", f"{r.dir}/EPIC-PRD-1-02-mail/epic.md"
        doc, other = (os.path.join(r.root, p) for p in (one, two))
        for path in (doc, other):
            os.makedirs(os.path.dirname(path))
        for start, eol in (("", "\n"), ("", "\r\n"), ("\ufeff", "\n"), ("\ufeff", "\r\n")):
            _put(doc, start + EPIC.replace("\n", eol))
            _check(f"finish: {start!r} {eol!r}", finish(r.root, [doc]) == {"finished": [doc]} and _see(doc) == start + whole.replace("\n", eol) and marked(_see(doc)), repr(_see(doc)[:80]))
            finish(r.root, [doc])
            _check(f"finish: {start!r} {eol!r}, again", _see(doc) == start + whole.replace("\n", eol), repr(_see(doc)[:80]))
        accept(r.root, doc, {"stale": [{"upstream": r.prd, "current": {"blob": "c" * 40}}], "missing": []})
        _check("finish: an answer that a run saves leaves the mark fitting", "accepted:" in _see(doc) and marked(_see(doc)), _see(doc)[:200])
        _put(doc, EPIC.replace("kind: epic\n", "kind: epic\nfinished: 0123456789abcdef\n").replace("key: PRD-1-01\n", "key: PRD-1-01\nfinished:\n"))
        finish(r.root, [doc])
        _check("finish: old marks make place for the one", _see(doc) == EPIC.replace("kind: epic\n", "kind: epic\n" + line) and marked(_see(doc)), _see(doc)[:200])
        p = _cli("finish", "--specs", r.root, doc)
        _check("finish: the call", p.returncode == 0 and json.loads(p.stdout) == {"finished": [doc]} and marked(_see(doc)), p.stderr + p.stdout)

        r.write(r.prd, PRD)
        _put(doc, EPIC)
        link = os.path.join(r.root, r.dir, "epic.md")
        os.symlink(doc, link)
        bad = {"a PRD": (os.path.join(r.root, r.prd), None), "one that is not there": (other + ".md/epic.md", None), "a link": (link, None),
               "one without a head": (other, b"# Mail\n"), "one that is no text": (other, b"---\nkind: epic\n---\n\xff\n")}
        for name, (path, data) in bad.items():
            if data is not None:
                _write_bytes(r, two, data)
            p = _cli("finish", "--specs", r.root, doc, path)
            _check(f"finish: beside {name}", (p.returncode, p.stdout, p.stderr.count("\n")) == (1, "", 1) and p.stderr.startswith("lineage.py finish: ") and _see(doc) == EPIC, p.stderr + p.stdout)
        _check("finish: and nothing of it", _see(os.path.join(r.root, r.prd)) == PRD)
    _with_repo(body)


def test_a_write_cut_short_leaves_the_document():
    """A stamp is one step: cut short, the document is as it was, and nothing is left beside it; whole, its mode is kept."""
    def body(r):
        r.chain()
        doc = os.path.join(r.root, r.spec)
        os.chmod(doc, 0o640)
        before, names, real = _see(doc), sorted(os.listdir(os.path.dirname(doc))), os.replace

        def cut_short(src, dst):
            raise KeyboardInterrupt
        os.replace = cut_short
        try:
            stamp(r.root, "main", doc, [])
            _check("a write cut short is passed on", False)
        except KeyboardInterrupt:
            pass
        finally:
            os.replace = real
        _check("a write cut short", (_see(doc), sorted(os.listdir(os.path.dirname(doc)))) == (before, names), str(os.listdir(os.path.dirname(doc))))
        stamp(r.root, "main", doc, [])
        _check("a whole one", "upstreams: []" in _see(doc) and os.stat(doc).st_mode & 0o777 == 0o640, oct(os.stat(doc).st_mode))
    _with_repo(body)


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
        got = _accepted_runs(doc, _see(doc))
        _check("read back past at:", got == [[{"path": r.prd, "blob": "c" * 40}]], json.dumps(got))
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
    # The dots of a relative address between two ids were read as a range of them, so nothing of the Epic could be told.
    for where, old in (("Covers", "[US#1], [AC#1] (page side)"), ("the text", EPIC.split("## Covers")[0].strip().splitlines()[-1])):
        for why, new, same in (
                ("a relative link between two ids", "[US#1] by the [ARD](../ard.md), [AC#1] (page side)", True),
                ("a link on each id", "[US#1](../prd.md#one), [AC#1](../../prd.md#two)", True),
                ("a link with a title", "[US#1] by the [ARD](../ard.md \"The ARD\"), [AC#1] (page side)", True),
                ("a relative path in code", "[US#1] by `../ard.md`, [AC#1] (page side)", True),
                ("a range of two linked ids", "[AC#1](../prd.md)–[AC#3](../prd.md)", False),
                ("a link whose address holds an id", "[US#1], [AC#1], [more](../prd.md#AC#4)", False)):
            out = epic_cites(EPIC.replace(old, new if where == "Covers" else old + "\n- " + new, 1))
            _check(f"cites: {why}, in {where}", out == (got if same else None), str(out))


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


def test_what_a_note_names_is_not_the_epics():
    """Requests other Epics leave under `## Refinement notes`, and every other section the kind table calls notes, cite ids of
    their own: none is the Epic's, none leaves its ids unreadable, and none in a specification's notes counts as one that specification
    cites. The one function that finds such sections is the one the items are read by."""
    asked = ("PRD-1-02 asks: read [AC04] of its specification", "PRD-1-02 needs [U02]/[AC01] to [U02]/[AC04]", "as AD#9 says", "[AD#9] and [AC#4] are PRD-1-02's")
    for heading in ("## Refinement notes", "## Engineering review", "## Open questions", "### Open questions"):
        for note in asked:
            for text in (EPIC + f"\n{heading}\n\n- {note}\n", EPIC.replace("## Contract\n", f"{heading}\n\n- {note}\n\n## Contract\n")):
                _check(f"{heading}, {note}", epic_cites(text) == epic_cites(EPIC), str(epic_cites(text)))
    _check("a comment that holds the heading hides nothing after it", epic_cites(EPIC.replace("## Contract", "<!--\n## Refinement notes\n-->\n## Contract")) == epic_cites(EPIC))
    for kind, text in (("epic", EPIC), ("specification", SPEC), ("prd", PRD), ("ard", ARD)):
        body = _strip_frontmatter(text) + "\n## Engineering review\n\n- [ ] one\n\n### deeper\n\ntwo\n\n## After\n\nthree\n"
        _check(f"the notes of a {kind}", _own(kind, body) == body.replace("## Engineering review\n\n- [ ] one\n\n### deeper\n\ntwo\n\n", "")
               and items(kind, _own(kind, body)) == items(kind, body))

    for name, note, unsure in (
            ("no note", "", []), ("one whose ids cannot be read", "## Refinement notes\n\n- PRD-1-02 asks for AC-4 and its own [AC04]\n", []), ("another item", "## Refinement notes\n\n- [AC#5] is late\n", []),
            ("the Epic's own word", "## Refinement notes\n\n- Decided: this Epic builds [AC#4] too\n", ["[AC#4]"]), ("its story", "## Refinement notes\n\n- [US#2] is half ours\n", ["[AC#4]"]),
            ("an open question", "## Open questions\n\n- [ ] Does [AC#4] hold here?\n", ["[AC#4]"]), ("beside ids that cannot be read", "## Engineering review\n\n- [ ] [AC04] of theirs, and [AC#4]\n", ["[AC#4]"])):
        def body(r):
            epic, _ = _epic_chain(r, EPIC.replace("- [U01/AC01] (API side), [U03]/[AC02]\n", "") + "\n" + note)
            _edit(r, r.prd, "within one minute", "within two minutes")
            got = check(r.root, "main", [epic])
            link = next(s for s in got["stale"] if s["downstream"] == epic)
            _check(f"what a note alone names is not settled by its id: {name}", (link["touches"], link["unsure"], link["unread"], got["recommend"]) == ([], unsure, None, "neither" if unsure else "proceed"), json.dumps(got))
        _with_repo(body)

    def body(r):
        """An answered question does not come back because somebody adds a note, and does once the Epic's text takes the item up."""
        epic, _ = _epic_chain(r)
        _edit(r, r.prd, "within one minute", "within two minutes")
        own = f"{os.path.dirname(epic)}/specification.md"
        r.write(own, SPEC)
        stamp(r.root, "main", os.path.join(r.root, own), capture(r.root, "main", [epic], []))
        accept(r.root, os.path.join(r.root, own), check(r.root, "main", [epic]))
        r.commit()
        answered = lambda: check(r.root, "main", [epic], accepted_from=[os.path.join(r.root, own)])["stale"]
        _check("answered", answered() == [])
        r.write(epic, r.read(epic) + "\n## Refinement notes\n\n- [AC#4] is asked for by PRD-1-02\n")
        r.commit()
        _check("a note brings nothing back", answered() == [], json.dumps(answered()))
        _edit(r, epic, "- [US#1], [AC#1] (page side)", "- [US#1], [AC#1] (page side)\n- [AC#4]")
        _check("a new id under Covers does", [s["taken"] for s in answered() if s["downstream"] == epic] == [["[AC#4]"]], json.dumps(answered()))
    _with_repo(body)

    def body(r):
        epic, _ = _epic_chain(r)
        own = f"{os.path.dirname(epic)}/specification.md"
        note = "\n## Refinement notes\n\n- [AC#4] is another Epic's\n"
        for tail, lists in ((note, ([], ["[AC#4]"])), ("\nIt answers [AC#4].\n" + note, (["[AC#4]"], []))):
            r.write(own, SPEC + tail)
            stamp(r.root, "main", os.path.join(r.root, own), capture(r.root, "main", [epic, r.prd], []))
            r.commit()
            _edit(r, r.prd, "An invoice is issued", "An invoice is now issued")
            got = next(s for s in check(r.root, "main", [own])["stale"] if (s["downstream"], s["upstream"]) == (own, r.prd))
            _check("what a specification's note names, and what its text does", (got["touches"], got["unsure"]) == lists, json.dumps(got))
            _edit(r, r.prd, "An invoice is now issued", "An invoice is issued")
    _with_repo(body)


def test_why_an_epics_ids_cannot_be_told():
    """Each stale link says why it could not be read by the Epic's ids: the line of the Epic to mend."""
    first = "- [US#1], [AC#1] (page side)"
    for old, new, said in ((first, "- [US#1], [AC#1]–[AC#3]", "an id in a form that cannot be read, in: - [US#1], [AC#1]–[AC#3]"),
                           (first, "- everything about cards", "a line of its Covers that names no id, in: - everything about cards"),
                           ("## Covers", "## Covered", "it has no Covers that names an id"),
                           ("[U03]/[AC02]", "[AC02]", "a criterion or a test case named without what it stands under: AC2"),
                           (first, "- US#1 " + "x" * 300, "an id in a form that cannot be read, in: - US#1 " + "x" * 152 + "\u2026")):
        why = []
        _check(f"why: {said[:60]}", _epic_ids(EPIC.replace(old, new), why) is None and why == [said], str(why))
    why = []
    _check("why: nothing", _epic_ids(EPIC, why) is not None and not why)

    def body(r):
        epic, ard = _epic_chain(r, EPIC.replace(first, "- [US#1], [AC#1]–[AC#3]"))
        _edit(r, ard, "one gateway.", "two gateways.")
        got = check(r.root, "main", [epic])["stale"][0]
        _check("the link says it", got["touches"] is None and got["unread"].endswith("in: - [US#1], [AC#1]–[AC#3]"), json.dumps(got))
        r.write(f"{r.dir}/grounding.md", "x")
        got = check(r.root, "main", [r.design])["stale"]
        _check("no Epic, no reason", not got, json.dumps(got))
        _edit(r, r.spec, "record the payment.", "log the payment.")
        got = check(r.root, "main", [r.design])["stale"][0]
        _check("no Epic, no reason", got["touches"] is None and got["unread"] is None, json.dumps(got))
    _with_repo(body)


def test_an_item_that_changed_in_the_ids_it_names_alone():
    """A cited item whose text now names what replaced an id, and says nothing else anew, is left to be read: it recommends neither.
    Any other word, a mark that is no id, or another story it is listed under, still touches."""
    ids = {s for row in kinds().values() for it in row["items"] for s in re.findall("[A-Z]+", it["start"])}
    named = {s: f"[{s}7]" if s in _LEVELS else f"{s}#7" for s in ids}
    _check("each series the kind table reads", all(_NAMED_ID.search(n) for n in named.values()), str(named))
    rule = "**Rule:** one gateway"
    for name, old, new, touches in (
            ("an id replaced", f"{rule}, as [AD#2] says.", f"{rule}, as [AD#9] says.", False),
            ("two of them, one a path", f"{rule}: [U01/AC01], AD#2.", f"{rule}: [U01/AC03], AD#9.", False),
            ("a word beside it", f"{rule}, as [AD#2] says.", f"{rule}, as [AD#9] states.", True),
            ("one id more", f"{rule}, as [AD#2] says.", f"{rule}, as [AD#2], [AD#9] says.", True),
            ("a language's version", f"{rule} in C#12.", f"{rule} in C#13.", True),
            ("a cipher", f"{rule} with [AES128].", f"{rule} with [AES256].", True)):
        def body(r):
            epic, ard = _epic_chain(r)
            _edit(r, ard, f"{rule}.", old)
            stamp(r.root, "main", os.path.join(r.root, epic), capture(r.root, "main", [r.prd, r.spec, ard], []))
            r.commit()
            _edit(r, ard, old, new)
            got = check(r.root, "main", [epic])
            _check(f"ids alone: {name}", (got["stale"][0]["touches"], got["stale"][0]["unsure"], got["recommend"])
                   == ((["[AD#1]"], [], "stop") if touches else ([], ["[AD#1]"], "neither")), json.dumps(got))
            text = r.read(ard)  # the same where the decisions were split between two files since
            os.unlink(os.path.join(r.root, ard))
            cut = text.index("### [AD#2]")
            r.write(f"{r.dir}/ard-a.md", text[:cut])
            r.write(f"{r.dir}/ard-b.md", text[:text.index("### [AD#1]")] + text[cut:])
            r.commit()
            got = next(s for s in check(r.root, "main", [epic])["stale"] if "now_in" in s)
            _check(f"ids alone, split: {name}", ("[AD#1]" in got["touches"], "[AD#1]" in got["unsure"]) == (touches, not touches), json.dumps(got))
        _with_repo(body)

    def body(r):
        r.write(r.prd, PRD)
        _put(os.path.join(r.root, r.prd), PRD.replace("**For [US#2] — Pay by invoice**", "**For [US#1] — Pay by card**"))
        link = {"changed": ["[AC#4]"]}
        _check("a story it is listed under is no id it names", _ids_alone("prd", link, PRD, [r.read(r.prd)]) == set())
    _with_repo(body)


def test_links_above_an_epic_read_by_its_ids():
    """A stale link above the one Epic a check reaches -- the PRD-level specification behind the PRD -- is read
    by the same ids; with no Epic on the walk nothing can be told, and no option is recommended."""
    def body(r):
        epic, _ = _epic_chain(r)
        _edit(r, r.prd, "within one minute", "within two minutes")
        res = check(r.root, "main", [epic])
        _check("both links are stale, neither touched",
               sorted((s["downstream"], tuple(s["touches"])) for s in res["stale"]) == sorted([(epic, ()), (r.spec, ())]),
               json.dumps(res))
        _check("both links: proceed", res["recommend"] == "proceed", json.dumps(res))
        res = check(r.root, "main", [r.design])
        _check("no Epic: neither", res["stale"][0]["touches"] is None and res["recommend"] == "neither" and res["highest"]["downstream"] == r.spec, json.dumps(res))
        _check("nothing stale: no recommendation", check(r.root, "main", [r.prd])["recommend"] is None)
    _with_repo(body)


def test_with_no_epic_on_the_walk_the_run_reads_what_moved():
    """On a run on no one Epic no id says whether a move matters, so no option is recommended, and the run reads it: for a grounding file behind
    its PRD as for the specification. Two cases keep Stop: a design behind the specification it stands beside, whole
    and part of which it was built from, and a copy that cannot be compared, of which there is nothing to read."""
    def body(r):
        r.chain()
        ground = f"{r.dir}/grounding/code-grounding.md"
        os.makedirs(os.path.join(r.root, os.path.dirname(ground)))
        r.write(ground, "---\nkind: grounding\n---\n\n- id: [CG#1]\n  claim: x\n")
        stamp(r.root, "main", os.path.join(r.root, ground), capture(r.root, "main", [r.prd], []))
        r.commit()
        _edit(r, r.prd, "within one minute", "within two minutes")
        res = check(r.root, "main", [r.prd, ground])
        _check("the grounding behind the PRD", (res["recommend"], res["highest"]["downstream"], [(s["touches"], s["unsure"], s["unread"], s["changed"] != []) for s in res["stale"]])
               == ("neither", ground, [(None, None, None, True)]), json.dumps(res))
        res = check(r.root, "main", [r.prd, ground, r.design])
        _check("with the specification behind it too", (res["recommend"], len(res["stale"])) == ("neither", 2), json.dumps(res))
        _edit(r, r.spec, "shall record the payment.", "shall log the payment.")
        res = check(r.root, "main", [r.prd, ground, r.design])
        _check("the design behind its specification", (res["recommend"], res["highest"]["downstream"]) == ("stop", r.design), json.dumps(res))
        epic = f"{r.dir}/EPIC-1-03-x/specification.md"  # an Epic's, whose record names no epic.md
        os.makedirs(os.path.join(r.root, os.path.dirname(epic)))
        r.write(epic, SPEC)
        stamp(r.root, "main", os.path.join(r.root, epic), capture(r.root, "main", [r.prd], []))
        r.commit()
        _edit(r, r.prd, "within two minutes", "within three minutes")
        res = check(r.root, "main", [epic])
        _check("a document of an Epic's folder", (res["recommend"], res["stale"][0]["touches"]) == ("stop", None), json.dumps(res))
        text = r.read(ground)
        r.write(ground, re.sub(r"(blob: )[0-9a-f]{40}", r"\g<1>" + "0" * 40, text))
        r.commit()
        res = check(r.root, "main", [r.prd, ground])
        _check("a copy that cannot be compared", (res["recommend"], res["stale"][0]["unavailable"]) == ("stop", True), json.dumps(res))
    _with_repo(body)


def test_with_several_epics_each_document_is_read_by_the_epic_of_its_folder():
    """A run on a whole PRD walks each Epic's documents. A change that no Epic cites is no reason to stop at the specification beside an
    epic.md that is clear of it, and one that an Epic does cite still is."""
    def body(r):
        first, ard = _epic_chain(r)
        second = f"{r.dir}/EPIC-PRD-1-02-names/epic.md"
        os.makedirs(os.path.join(r.root, os.path.dirname(second)))
        r.write(second, EPIC.replace("PRD-1-01", "PRD-1-02").replace("- [US#1], [AC#1] (page side)\n- [U01/AC01] (API side), [U03]/[AC02]", "- [AC#2]").replace("[[PRD-1-02]]", "[[PRD-1-01]]"))
        docs = [first, second]
        for epic, cites in ((first, "AC#1"), (second, "AC#2")):
            spec = f"{os.path.dirname(epic)}/specification.md"
            r.write(spec, "---\nkind: specification\n---\n# S\n\n## User stories\n\n### [U01]: Pay\n\nIt meets [%s].\n" % cites)
            docs.append(spec)
        r.commit()
        for doc in docs:
            stamp(r.root, "main", os.path.join(r.root, doc), capture(r.root, "main", [r.prd], []))
        r.commit()
        _edit(r, r.prd, "within one minute", "within two minutes")  # neither cites it
        res = check(r.root, "main", docs)
        got = {s["downstream"]: (s["touches"], s["unsure"]) for s in res["stale"]}
        _check("cited by neither", (res["recommend"], [got.get(d) for d in docs]) == ("proceed", [([], [])] * 4), json.dumps(res))
        _edit(r, r.prd, "### [US#1]: Pay by card", "### [US#1]: Pay by any card")
        res = check(r.root, "main", docs)
        got = {s["downstream"]: s["touches"] for s in res["stale"]}
        _check("cited by one", (res["recommend"], bool(got[docs[2]]), got[docs[3]]) == ("stop", True, []), json.dumps(res))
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
        _check("no Epic, nothing told", check(r.root, "main", [r.prd, r.spec])["recommend"] == "neither")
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

    def other(r):
        """What a run asks for in the one form where the tree holds the other: the folder's key, a document that landed
        after the one built from it, and the blob of one a filter covers."""
        forms = [unicodedata.normalize(form, "specifications/PRD-4-l\u00f6sung") for form in ("NFC", "NFD")]
        r.write("README.md", "x")
        r.commit()
        for held, asked in (forms, forms[::-1]):
            os.makedirs(os.path.join(r.root, held), exist_ok=True)
            r.write(held + "/prd.md", PRD.replace("PRD-1", "PRD-4"))
            r.write(held + "/specification.md", SPEC)
            stamp(r.root, "main", os.path.join(r.root, held, "specification.md"), capture(r.root, "main", [], [held + "/prd.md"]))
            r.run("add", "--", held + "/specification.md")
            r.run("commit", "-q", "-m", "the specification first")
            r.commit()  # what it was built from, after it
            held = r.run("-c", "core.quotePath=false", "ls-files", "--", held).split("/prd.md")[0]  # on macOS git composes it
            key = [_folder_key(r.root, "main", folder) for folder in (held, asked)]
            _check("a folder's key, asked for in the other form", key[0] and key[0] == key[1], str(key))
            spec, read = _blob_at(r.root, "main", held + "/specification.md"), {held + "/prd.md"}
            ups = read_record(_text_at(r.root, spec, ""))[0]["upstreams"]
            got = [_arrived(r.root, "main", folder + "/specification.md", ups, read) for folder in (held, asked)]
            _check("a document that was read has not arrived", got == [[], []], str(got))
            got = [[p for p, *_ in _arrived(r.root, "main", folder + "/specification.md", ups, set())] for folder in (held, asked)]
            _check("one that has is named as the document is", got == [[held + "/prd.md"], [asked + "/prd.md"]], str(got))
            r.run("rm", "-q", "-r", held)
            r.commit()
        composed = forms[0] + "/prd.md"
        os.makedirs(os.path.join(r.root, forms[0]), exist_ok=True)
        r.write(composed, PRD)
        r.commit()
        real = globals()["_git"]
        globals()["_git"] = lambda specs, *a, **k: real(specs, *(unicodedata.normalize("NFC", x) for x in a), **k)  # as git on macOS does
        try:
            got = [_Adder(r.root)._unwritten(form + "/prd.md") for form in forms]
        finally:
            globals()["_git"] = real
        _check("a file nothing wrote since git looked at it, in either form", got == [_blob_at(r.root, "main", composed)] * 2, str(got))
    _with_repo(other)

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
    says nothing of a design built on the old decision. A record of acceptances alone (_conformance.md) is about the unit's
    specification and design, and the chain above those."""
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
               [a["downstream"] for a in res["accepted"] if not a.get("arrived")] == [epic] and [x["downstream"] for x in res["stale"]] == [design],
               json.dumps(res))
        r.write(f"{folder}/_conformance.md", "---\nkind: conformance\n---\n# C\n")
        accept(r.root, os.path.join(r.root, folder, "_conformance.md"), check(r.root, "main", [design]))
        res = check(r.root, "main", [own, design], accepted_from=[os.path.join(r.root, folder, "_conformance.md")])
        _check("a record of acceptances alone", res["stale"] == [], json.dumps(res))
    _with_repo(body)


def _unit(r, with_ard=True):
    """An Epic's unit under PRD2, each document stamped against what its command reads: (the unit's folder, the PRD folder's
    ard.md, a function of the documents that asks as a command of the unit does)."""
    folder, ard = f"{r.dir}/EPIC-PRD-1-01-cards", f"{r.dir}/ard.md"
    r.write(r.prd, PRD2)
    r.commit()
    above = [ard] if with_ard else []
    if with_ard:
        _stamped(r, ard, ARD, r.prd)
    _stamped(r, folder + "/epic.md", _epic2("- [US#1], [AC#1], [AC#2]"), r.prd, *above)
    _stamped(r, folder + "/specification.md", SPEC, r.prd, folder + "/epic.md", *above)
    _stamped(r, folder + "/design.md", "# D\n\n## Approach\n\nCards.\n", folder + "/specification.md", folder + "/epic.md", *above)

    def ask(docs, giver, how="accepted_from"):
        there = os.path.join(r.root, giver)
        return check(r.root, "main", docs, **({"output": there} if how == "output" else {"accepted_from": [there]}))
    return folder, ard, ask


def _asked(res):
    """(the links a check asks about, as (downstream, upstream); the documents it names as come after, likewise)."""
    return sorted((s["downstream"], s["upstream"]) for s in res["stale"]), sorted((a["downstream"], a["upstream"]) for a in res["arrived"])


def test_an_answer_kept_beside_a_unit_s_documents():
    """An answer in implementation.md or _conformance.md, which record nothing they were built on, speaks for the unit's
    specification and design and for what those two were built on: a document that is not among them is asked about, once."""
    for name, text in (("implementation.md", "# I\n\n## 2026-01-01 \u2014 /implement\n- repo:    a\n"), ("_conformance.md", "---\nkind: x\n---\n")):
        def late(r):
            folder, ard, ask = _unit(r, with_ard=False)
            spec, design, epic, giver = (f"{folder}/{n}" for n in ("specification.md", "design.md", "epic.md", name))
            _stamped(r, ard, ARD, r.prd)
            _edit(r, r.prd, "shows the reason", "shows why")
            r.write(giver, text)
            res = check(r.root, "main", [spec, design], output=os.path.join(r.root, giver))
            _check(f"answer in {name}: asked", _asked(res) == ([(epic, r.prd), (spec, r.prd)], [(design, ard), (spec, ard)]), json.dumps(res))
            accept(r.root, os.path.join(r.root, giver), res)
            r.commit()
            for how in ("output", "accepted_from"):
                _check(f"answer in {name}: holds, {how}", _asked(ask([spec, design], giver, how)) == ([], []), json.dumps(ask([spec, design], giver, how)))
            res = ask([spec, design, ard], giver)
            _check(f"answer in {name}: a late ARD behind its PRD", _asked(res) == ([(ard, r.prd)], []), json.dumps(res))
            r.write(design, r.read(design) + "\nMore.\n")
            stamp(r.root, "main", os.path.join(r.root, design), capture(r.root, "main", [spec, epic, ard], []))
            accept(r.root, os.path.join(r.root, design), res)
            r.commit()
            _check(f"answer in {name}: and once", _asked(ask([spec, design, ard], giver)) == ([], []), json.dumps(ask([spec, design, ard], giver)))
        _with_repo(late)

    def whole(r):
        """What a PRD's own _conformance.md accepted of an Epic holds for its next run, until that Epic's document is built on others."""
        folder, ard, ask = _unit(r)
        spec, giver = folder + "/specification.md", f"{r.dir}/_conformance.md"
        _edit(r, r.prd, "shows the reason", "shows why")
        r.write(giver, "---\nkind: x\n---\n")
        accept(r.root, os.path.join(r.root, giver), check(r.root, "main", [spec]))
        _check("answer of a PRD's run: before it lands", _asked(ask([spec], giver, "output")) == ([], []), json.dumps(ask([spec], giver, "output")))
        r.commit()
        _check("answer of a PRD's run: holds for its next", _asked(ask([spec], giver, "output")) == ([], []), json.dumps(ask([spec], giver, "output")))
        _check("answer of a PRD's run: and for no other", _asked(ask([spec], giver))[0] != [], json.dumps(ask([spec], giver)))
        _edit(r, spec, "- **Open questions**: 0", "- **Open questions**: 1")
        _check("answer of a PRD's run: a document edited since", _asked(ask([spec], giver, "output")) == ([], []), json.dumps(ask([spec], giver, "output")))
        area = f"{r.dir}/ard-web.md"
        r.write(area, ARD.replace("[AD#", "[AD#3"))
        stamp(r.root, "main", os.path.join(r.root, area), [{"path": r.prd, "blob": r.run("rev-parse", "main~3:" + r.prd)}])
        r.commit()
        _check("answer of a PRD's run: a document that came since", (area, r.prd) in _asked(ask([spec, area], giver, "output"))[0], json.dumps(ask([spec, area], giver, "output")))
    _with_repo(whole)


def test_an_answer_in_an_epic_or_an_ard():
    """An answer /product-workflows:epics or /product-workflows:create-ard took stands in epic.md or in an ARD file, and holds for
    the unit's other commands: the same link is asked about once, one of a document that was not among its inputs, or that moved
    again, is asked about."""
    def epic(r):
        folder, ard, ask = _unit(r)
        doc, spec = folder + "/epic.md", folder + "/specification.md"
        _edit(r, r.prd, "shows the reason", "shows why")
        res = check(r.root, "main", [r.prd, ard], output=os.path.join(r.root, doc))
        _check("answer in epic.md: asked", _asked(res)[0] == [(ard, r.prd)], json.dumps(res))
        stamp(r.root, "main", os.path.join(r.root, doc), capture(r.root, "main", [r.prd, ard], []))
        accept(r.root, os.path.join(r.root, doc), res)
        r.commit()
        docs = [r.prd, ard, doc]
        _check("answer in epic.md: asked again where it is not passed", _asked(check(r.root, "main", docs))[0] == [(ard, r.prd)])
        _check("answer in epic.md: and not where it is", _asked(ask(docs, doc))[0] == [], json.dumps(ask(docs, doc)))
        _check("answer in epic.md: nothing of the specification", _asked(ask([spec], doc))[0] == [(spec, r.prd)], json.dumps(ask([spec], doc)))
        _edit(r, r.prd, "shows why", "shows the cause")
        _check("answer in epic.md: another change since", {(ard, r.prd), (doc, r.prd)} == set(_asked(ask(docs, doc))[0]), json.dumps(ask(docs, doc)))
    _with_repo(epic)

    def own_ard(r):
        folder, ard, ask = _unit(r)
        doc, own = folder + "/epic.md", folder + "/ard.md"
        _stamped(r, r.spec, SPEC2, r.prd)
        _edit(r, r.prd, "shows the reason", "shows why")
        res = check(r.root, "main", [r.prd, doc, ard])
        _check("answer in an ARD: asked", _asked(res)[0] == sorted([(doc, r.prd), (ard, r.prd)]), json.dumps(res))
        r.write(own, ARD.replace("[AD#", "[AD#4"))
        stamp(r.root, "main", os.path.join(r.root, own), capture(r.root, "main", [r.prd, doc, ard], []))
        accept(r.root, os.path.join(r.root, own), res)
        r.commit()
        _check("answer in an ARD: holds for what it was built on", _asked(ask([r.prd, doc, ard, own], own))[0] == [], json.dumps(ask([r.prd, doc, ard, own], own)))
        _check("answer in an ARD: and for nothing else", _asked(ask([r.prd, ard, r.spec], own))[0] == [(r.spec, r.prd)], json.dumps(ask([r.prd, ard, r.spec], own)))
    _with_repo(own_ard)


def test_an_answer_in_the_document_a_run_rewrites():
    """A document that records what it was built on speaks for that alone also in the run that rewrites it: one that landed while
    its answer waited in a pull request, or was still on its branch, was met by no run and is asked about, once."""
    def body(r, name, landed):
        folder, ard, _ = _unit(r)
        doc, own, epic = (f"{folder}/{n}" for n in (name, "ard.md", "epic.md"))
        older = capture(r.root, "main", [r.prd, ard, epic], [])
        docs = [r.prd, ard, epic] if name == "specification.md" else [folder + "/specification.md", ard]
        _edit(r, r.prd, "shows the reason", "shows why")
        there = os.path.join(r.root, doc)

        def go_on():
            res = check(r.root, "main", docs, output=there)
            stamp(r.root, "main", there, capture(r.root, "main", docs + [epic] * (epic not in docs), []))
            accept(r.root, there, res)
            if r.run("status", "--porcelain"):
                r.commit()
            return _asked(res)
        r.run("switch", "-q", "-c", "waits")
        first = go_on()
        r.run("switch", "-q", "main")
        r.write(own, ARD.replace("[AD#", "[AD#4"))
        stamp(r.root, "main", os.path.join(r.root, own), older)
        r.commit()
        if landed:
            r.run("merge", "-q", "--no-ff", "-m", "m", "waits")
        else:
            r.run("switch", "-q", "waits")
        docs.append(own)
        res = go_on()
        what = f"answer in its own {name}, {'landed' if landed else 'on its branch'}"
        _check(what + ": asked first", (ard, r.prd) in first[0], str(first))
        _check(what + ": an ARD that landed meanwhile", res == ([(own, r.prd)], [(folder + "/specification.md", own)] if name == "design.md" else []), str(res))
        _check(what + ": and once", go_on() == ([], []))
    for name in ("specification.md", "design.md"):
        for landed in (True, False):
            _with_repo(lambda r: body(r, name, landed))


def test_an_answer_of_a_register_and_a_conformance_record():
    """The register, as /product-workflows:brd-reconcile creates it, records no upstreams: its answer is about the grounding its run
    named. A _conformance.md's is about the prd.md or the epic.md its run named too, recorded by no specification."""
    def register(r):
        inv, ground, reg = (f"{r.dir}/{n}" for n in ("brd/brd-inventory.md", "grounding/code-grounding.md", "decisions.md"))
        os.makedirs(os.path.join(r.root, r.dir, "brd"))
        r.write(inv, "| [BR#1] | one |\n")
        r.commit()
        _stamped(r, ground, "- id: [CG#1]\n  claim: a\n", inv)
        _edit(r, inv, "one", "two")
        res = check(r.root, "main", [ground])
        r.write(reg, "- id: [CD#1]\n  chosen: A\n")
        accept(r.root, os.path.join(r.root, reg), res)
        r.write(r.prd, PRD)
        r.commit()
        ask = lambda *givers: _asked(check(r.root, "main", [r.prd, ground], accepted_from=[os.path.join(r.root, g) for g in givers]))[0]
        _check("answer in a register with no record", (ask(), ask(reg)) == ([(ground, inv)], []), str(ask(reg)))
    _with_repo(register)

    def conformance(r, name):
        folder, ard, _ = _unit(r)
        folder, doc = (r.dir, r.prd) if name == "prd.md" else (folder, folder + "/epic.md")
        spec, giver = folder + "/specification.md", os.path.join(r.root, folder, "_conformance.md")
        for d, text in ((doc, r.read(doc)), (spec, SPEC)):
            r.write(d, re.sub(r"(?m)^upstreams:.*\n(?:  .*\n)*", "", text, count=1))
        r.write(os.path.relpath(giver, r.root), "---\nkind: x\n---\n")
        r.run("rm", "-q", "-f", "--ignore-unmatch", folder + "/design.md")
        r.commit()
        accept(r.root, giver, check(r.root, "main", [doc, spec]))
        r.commit()
        ask = lambda **kw: [m["doc"] for m in check(r.root, "main", [doc, ard], **kw)["missing"]]
        _check(f"answer in _conformance.md: {name} with no record", (ask(), ask(accepted_from=[giver])) == ([doc], []), str(ask(accepted_from=[giver])))
    for name in ("prd.md", "epic.md"):
        _with_repo(lambda r: conformance(r, name))


def test_an_answer_speaks_for_what_its_run_looked_at():
    """A PRD's own design is named to /dev-workflows:conformance only where the PRD's threat model stands, and an Epic's epic.md or
    a threat model to /dev-workflows:design never: what the answer's run was not shown is asked about by the next command, once."""
    def own_design(r, case):
        r.write(r.prd, PRD2)
        r.commit()
        ard, epic, giver = (f"{r.dir}/{n}" for n in ("ard.md", "EPIC-PRD-1-01-cards/epic.md", "_conformance.md"))
        _stamped(r, ard, ARD, r.prd)
        _stamped(r, r.spec, SPEC, r.prd, ard)
        _stamped(r, epic, _epic2("- [US#1], [AC#1]"), r.prd, ard, r.spec)
        if case == "a threat model":
            _stamped(r, f"{r.dir}/threat-model.md", "---\nkind: threat-model\nkey: PRD-1\n---\n# T\n", ard)
        _stamped(r, r.design, "# D\n\n## Approach\n\nCards.\n", r.spec, ard)
        if case == "an older specification":
            _edit(r, r.spec, "Card accepted", "A card is accepted")
        else:
            _edit(r, ard, "one gateway.", "two gateways.")
        up = r.spec if case == "an older specification" else ard
        r.write(giver, "---\nkind: x\n---\n")
        there = os.path.join(r.root, giver)
        res = check(r.root, "main", [r.prd, r.spec, epic] + [r.design] * (case == "a threat model"), output=there)
        accept(r.root, there, res)
        r.commit()
        _check(f"a PRD's design, {case}: the check record's run", up in {u for _, u in _asked(res)[0]} and ((r.design, up) in _asked(res)[0]) == (case == "a threat model"), str(_asked(res)))
        got = _asked(check(r.root, "main", [r.spec, r.design], accepted_from=[there]))[0]
        _check(f"a PRD's design, {case}: the next command", [x for x in got if x[0] == r.design] == ([] if case == "a threat model" else [(r.design, up)]) and not [x for x in got if x[0] == r.spec], str(got))
    for case in ("no threat model", "an older specification", "a threat model"):
        _with_repo(lambda r: own_design(r, case))

    def epic(r):
        """A specification of an early release records nothing, so no check of the design's run reaches the Epic."""
        folder, ard, ask = _unit(r)
        doc, spec, design = (f"{folder}/{n}" for n in ("epic.md", "specification.md", "design.md"))
        r.write(spec, SPEC)
        r.commit()
        _edit(r, r.prd, "shows the reason", "shows why")
        res = check(r.root, "main", [spec, ard], output=os.path.join(r.root, design))
        accept(r.root, os.path.join(r.root, design), res)
        r.commit()
        _check("a design's epic.md: its run", _asked(res)[0] == [(ard, r.prd)] and [m["doc"] for m in res["missing"]] == [spec], json.dumps(res))
        _check("a design's epic.md: the next command", _asked(ask([doc, spec, design], design))[0] == [(doc, r.prd)], str(_asked(ask([doc, spec, design], design))))
        _stamped(r, spec, SPEC, r.prd, doc, ard)
        _edit(r, r.prd, "shows why", "shows the cause")
        accept(r.root, os.path.join(r.root, design), check(r.root, "main", [spec, ard]))
        r.commit()
        _check("a design's epic.md: one its specification was built on", (doc, r.prd) not in _asked(ask([doc, spec, design], design))[0], str(_asked(ask([doc, spec, design], design))))
    _with_repo(epic)

    def threats(r):
        folder, ard, ask = _unit(r)
        model, spec, design, giver = (f"{folder}/{n}" for n in ("threat-model.md", "specification.md", "design.md", "implementation.md"))
        _stamped(r, model, "---\nkind: threat-model\nkey: PRD-1-01\n---\n# T\n", ard)
        _stamped(r, design, r.read(design), spec, folder + "/epic.md", ard, model)
        _edit(r, ard, "one gateway.", "two gateways.")
        res = check(r.root, "main", [spec, ard], output=os.path.join(r.root, design))
        stamp(r.root, "main", os.path.join(r.root, design), capture(r.root, "main", [spec, folder + "/epic.md", ard, model], []))
        accept(r.root, os.path.join(r.root, design), res)
        r.commit()
        got = ask([spec, design], design)
        _check("a design's threat model: the next command", (model, ard) not in _asked(res)[0] and _asked(got)[0] == [(model, ard)], str(_asked(got)))
        r.write(giver, "# I\n\n## 2026-01-01 \u2014 /implement\n- repo:    a\n")
        accept(r.root, os.path.join(r.root, giver), got)
        r.commit()
        _check("a design's threat model: once", _asked(ask([spec, design], giver))[0] == [], str(_asked(ask([spec, design], giver))))
    _with_repo(threats)


def test_an_answer_in_a_prd():
    """What /product-workflows:create-prd went on past stands in prd.md and holds for the PRD's own later documents, for what the PRD
    was built on alone: a source that changed again is asked about, and so is another slice's document behind the same source."""
    def slices(r):
        inv = "specifications/BRD-7-shop/brd/brd-inventory.md"
        os.makedirs(os.path.join(r.root, os.path.dirname(inv)))
        r.write(inv, "| [BR#1] | one |\n")
        r.commit()
        made = []
        for n, area in (("1", "pay"), ("2", "ship")):
            d = f"specifications/BRD-7-shop/PRD-7-0{n}-{area}"
            reg, ground, prd = (f"{d}/{x}" for x in ("decisions.md", "grounding/code-grounding.md", "prd.md"))
            _stamped(r, ground, "- id: [CG#1]\n  altitude: product\n  claim: a\n- id: [CG#2]\n  altitude: product\n  claim: a\n", inv)
            _stamped(r, reg, "- id: [CD#1]\n  altitude: product\n  chosen: A\n", ground, inv)
            made.append((reg, ground, prd))
        first = capture(r.root, "main", [inv], [])
        _edit(r, inv, "one", "two")
        return inv, first, made

    def create(r, reg, prd):
        """As /product-workflows:create-prd, *Proceed*: what it asked about."""
        res = check(r.root, "main", [reg])
        r.write(prd, PRD)
        stamp(r.root, "main", os.path.join(r.root, prd), capture(r.root, "main", [reg], []))
        accept(r.root, os.path.join(r.root, prd), res)
        r.commit()
        return _asked(res)[0]

    def body(r):
        inv, first, ((reg, ground, prd), (reg2, ground2, prd2)) = slices(r)
        ard = os.path.dirname(prd) + "/ard.md"
        ask = lambda docs, *givers: check(r.root, "main", docs, accepted_from=[os.path.join(r.root, g) for g in givers])
        links = sorted([(ground, inv), (reg, inv)])
        _check("answer in a PRD: asked", create(r, reg, prd) == links)
        _check("answer in a PRD: asked again where it is not passed", _asked(ask([prd, reg]))[0] == links)
        _check("answer in a PRD: and not where it is", _asked(ask([prd, reg], prd)) == ([], []), json.dumps(ask([prd, reg], prd)))
        others = sorted([(ground2, inv), (reg2, inv)])
        _check("answer in a PRD: nothing of another slice", _asked(ask([reg2], prd))[0] == others and create(r, reg2, prd2) == others, json.dumps(ask([reg2], prd)))
        r.write(ard, ARD)
        stamp(r.root, "main", os.path.join(r.root, ard), first + capture(r.root, "main", [prd], []))
        r.commit()
        _check("answer in a PRD: nor of an ARD it was not built on", _asked(ask([prd, reg, ard], prd))[0] == [(ard, inv)], json.dumps(ask([prd, reg, ard], prd)))
        _edit(r, ground, "[CG#2]\n  altitude: product\n  claim: a", "[CG#2]\n  altitude: product\n  claim: b")
        res = ask([prd, reg], prd)
        _check("answer in a PRD: a source it did not answer for", [(s["downstream"], s["upstream"], s["changed"]) for s in res["stale"]] == [(reg, ground, ["[CG#2]"])], json.dumps(res["stale"]))
        _edit(r, inv, "two", "three")
        res = ask([prd, reg], prd)
        _check("answer in a PRD: its source changed again", {(ground, inv), (reg, inv), (reg, ground)} == set(_asked(res)[0])
               and all(s["accepted_copy"] for s in res["stale"] if s["upstream"] == inv), json.dumps(res["stale"]))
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
            stamp(r.root, "main", os.path.join(r.root, doc), capture(r.root, "main", [*docs[:n], epic], []))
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


def _stamped(r, doc, text, *ups):
    """doc written with this text, stamped against ups as main holds them, and committed."""
    os.makedirs(os.path.dirname(os.path.join(r.root, doc)), exist_ok=True)
    r.write(doc, text)
    stamp(r.root, "main", os.path.join(r.root, doc), capture(r.root, "main", list(ups), []))
    r.commit()


def test_an_acceptance_speaks_for_the_epic_as_it_then_read():
    """An acceptance answers for the Epic it was given for while that Epic holds what it then held: an item that moved before
    it, and that the Epic takes only afterwards, is asked about, alone and once. Whichever document holds the acceptance, and
    whichever release wrote it: a record that does not name the Epic is read by the copy the document was built on, or by the
    one that stood beside it where it landed."""
    STORY = ("## Acceptance Criteria\n", "### [US#3]: Pay by gift card\n\nAs a buyer, I pay by gift card.\n\n## Acceptance Criteria\n\n**For [US#3] — Gift card**\n\n- [AC#9] A card is taken once.\n\n")
    COVERS, MORE, LESS = "- [US#2], [AC#3], [AC#4]", "- [US#2], [AC#3], [AC#4]\n- [US#3]", "- [US#2], [AC#3]"

    def world(name, how, old):
        def body(r):
            folder = f"{r.dir}/EPIC-PRD-1-01-payments"
            epic, ard, giver = f"{folder}/epic.md", f"{r.dir}/ard.md", f"{folder}/{name}"
            here = {d: os.path.join(r.root, d) for d in (epic, giver)}
            r.write(r.prd, PRD2)
            r.commit()
            _stamped(r, ard, ARD, r.prd)
            if name != "epic.md" or how != "drafted":
                _stamped(r, epic, _epic2(COVERS), r.prd, ard)
            _edit(r, r.prd, *STORY)

            def ask():
                kw = {"output": here[giver]} if name in ("epic.md", "implementation.md", "_conformance.md") else {"accepted_from": [here[giver]]}
                return check(r.root, "main", [r.prd, ard] if name == "epic.md" else [epic, ard], **kw)

            def go_on(res):
                """The run writes its document past what the check found, by this release or by the one before it."""
                if not os.path.exists(here[epic]):  # a run on the PRD drafts it, and read no Epic
                    res = dict(res, epics=[])
                if old:
                    res = {k: v for k, v in res.items() if k != "epics"}
                if name == "implementation.md":
                    r.write(giver, (r.read(giver) if os.path.exists(here[giver]) else "# Implementation\n") + "\n## 2026-01-01 — /implement\n- repo:    orders\n  commit:  a3f91c2\n  pushed:  true\n")
                elif name == "_conformance.md":
                    r.write(giver, "---\nkind: conformance\n---\n# C\n")
                else:
                    if not os.path.exists(here[giver]):
                        os.makedirs(os.path.join(r.root, folder), exist_ok=True)
                        r.write(giver, _epic2(COVERS) if name == "epic.md" else "---\nkind: x\n---\n# X\n")
                    stamp(r.root, "main", here[giver], capture(r.root, "main", [r.prd, ard] + ([epic] if name != "epic.md" else []), []))
                accept(r.root, here[giver], res)
                r.commit()
            asked = [(s["downstream"], s["touches"], s["unsure"], s["taken"]) for s in ask()["stale"] if s["upstream"] == r.prd]
            _check(f"for its Epic: {name} {how}: asked first", asked and all(not t and not u and not k for _, t, u, k in asked), str(asked))
            go_on(ask())
            _check(f"for its Epic: {name} {how}: accepted", ask()["stale"] == [], json.dumps(ask()))
            _edit(r, epic, "# [[PRD-1-01]]: Payments", "# [[PRD-1-01]]: Payments, reworded")
            _check(f"for its Epic: {name} {how}: an edit that takes nothing", ask()["stale"] == [], json.dumps(ask()))
            _edit(r, epic, COVERS, LESS)
            _check(f"for its Epic: {name} {how}: an Epic that takes less", ask()["stale"] == [], json.dumps(ask()))
            _edit(r, epic, LESS, MORE)
            res = ask()
            asked = [s for s in res["stale"] if s["upstream"] == r.prd]
            _check(f"for its Epic: {name} {how}: an Epic that takes it since", asked and res["recommend"] == "stop" and all(
                (s["added"], s["changed"], s["taken"]) == (["[AC#9]", "[US#3]"], [], ["[AC#9]", "[US#3]"]) and "[US#3]" in s["touches"]
                and s["accepted_copy"]["blob"] == s["current"]["blob"] for s in asked), json.dumps(asked))
            go_on(res)
            _check(f"for its Epic: {name} {how}: accepted again, and settled", ask()["stale"] == [], json.dumps(ask()))
            _edit(r, r.prd, "A card is taken once.", "A card is taken twice.")
            res = ask()
            _check(f"for its Epic: {name} {how}: a later move of it alone", [(s["added"], s["changed"], s["taken"]) for s in res["stale"] if s["upstream"] == r.prd][:1] == [(["[AC#9]"], [], [])], json.dumps(res["stale"]))
        _with_repo(body)
    for name in ("epic.md", "specification.md", "implementation.md"):
        world(name, "refined", False)
    world("specification.md", "refined", True)  # an earlier release's second acceptance leaves no trace in the other two
    world("epic.md", "drafted", False)


def test_an_acceptance_of_an_earlier_release():
    """A record with no word of the Epic: silent where the Epic stands, and where it took nothing that moved; asked about what the
    Epic took since the acceptance landed; and silent where the acceptance stands in this checkout alone."""
    for name in ("implementation.md", "_conformance.md", "epic.md"):
        def body(r):
            folder = f"{r.dir}/EPIC-PRD-1-01-payments"
            epic, ard, giver = f"{folder}/epic.md", f"{r.dir}/ard.md", f"{folder}/{name}"
            r.write(r.prd, PRD2)
            r.commit()
            _stamped(r, ard, ARD, r.prd)
            _stamped(r, epic, _epic2("- [US#1], [AC#1]"), r.prd, ard)
            _edit(r, r.prd, "within one minute", "within two minutes")
            res = {k: v for k, v in check(r.root, "main", [ard]).items() if k != "epics"}
            if name == "implementation.md":
                r.write(giver, "# I\n\n## 2026-01-01 — /implement\n- repo:    a\n")
            elif name != "epic.md":
                r.write(giver, "---\nkind: x\n---\n")
            accept(r.root, os.path.join(r.root, giver), res)
            asked = lambda: [(s["changed"], s["taken"]) for s in check(r.root, "main", [ard], output=os.path.join(r.root, giver))["stale"]]
            if name != "epic.md":
                was = r.read(epic)
                r.write(epic, was.replace("- [US#1], [AC#1]", "- [US#1], [AC#1], [AC#3]"))
                r.run("add", epic)
                r.run("commit", "-q", "-m", "c")
                _check(f"earlier release: {name}, not landed", asked() == [], str(asked()))
                r.write(epic, was)
            r.commit()
            _check(f"earlier release: {name}", asked() == [], str(asked()))
            _edit(r, epic, "- [US#1], [AC#1]", "- [US#1], [AC#1], [AC#2]")
            _check(f"earlier release: {name}, an item that never moved", asked() == [], str(asked()))
            _edit(r, epic, "[AC#2]", "[AC#3]")
        _with_repo(body)

        def later(r):
            body(r)
            folder = f"{r.dir}/EPIC-PRD-1-01-payments"
            res = check(r.root, "main", [f"{folder}/epic.md"] if name != "epic.md" else [f"{r.dir}/ard.md"], output=os.path.join(r.root, folder, name))
            got = [(s["changed"], s["taken"]) for s in res["stale"] if s["downstream"].endswith("ard.md")]
            _check(f"earlier release: {name}, one that did", got == [(["[AC#3]"], ["[AC#3]"])], json.dumps(res["stale"]))
        _with_repo(later)


def test_a_renamed_folder_is_found_by_its_key():
    """A recorded path whose folder was renamed, moved, or stands in one renamed, is read where the one folder that asserts its key
    stands now: a note asks nothing, a change is listed, an acceptance under the old path holds, and a stamp writes the new
    one. The name alone settles nothing: no folder that asserts another key, or two that assert one, is taken."""
    def body(r):
        epic, ard = _epic_chain(r)
        folder = os.path.dirname(epic)
        own, ground = folder + "/specification.md", f"{r.dir}/grounding/code-grounding.md"
        _stamped(r, ground, "- id: [CG#1]\n  altitude: implementation\n  claim: a\n", r.prd)
        _stamped(r, own, SPEC, r.prd, epic, ard, ground)
        _edit(r, r.prd, "within one minute", "within two minutes")
        accept(r.root, os.path.join(r.root, own), check(r.root, "main", [epic]))
        r.commit()
        before = check(r.root, "main", [own], accepted_from=[os.path.join(r.root, own)])
        r.run("mv", folder, f"{r.dir}/EPIC-PRD-1-01-paying")
        r.run("mv", r.dir, "specifications/PRD-1-shop-2")
        r.commit()
        new = lambda path: path.replace("EPIC-PRD-1-01-cards", "EPIC-PRD-1-01-paying").replace(r.dir, "specifications/PRD-1-shop-2")
        res = check(r.root, "main", [new(own)], accepted_from=[os.path.join(r.root, new(own))])
        same = lambda res: {k: [a for a in v if not a.get("arrived")] if k == "accepted" else v for k, v in res.items() if k != "epics"}
        _check("renamed: it reads as it did", same(json.loads(new(json.dumps(before)))) == same(res) and res["absent"] == [] and same(res)["accepted"], json.dumps([before, res]))
        _edit(r, new(ground), "claim: a", "claim: b")
        _edit(r, new(r.prd), "within two minutes", "within three minutes")
        res = check(r.root, "main", [new(own)], accepted_from=[os.path.join(r.root, new(own))])
        got = {(s["downstream"], s["upstream"]): (s["changed"], bool(s["accepted_copy"])) for s in res["stale"]}
        _check("renamed: what moved since", got[new(own), new(ground)] == (["[CG#1]"], False) and got[new(epic), new(r.prd)] == (["[AC#4]"], True), json.dumps(res["stale"]))
        doc = os.path.join(r.root, new(own))
        out = os.path.join(r.root, "c.json")
        got, _ = resume(r.root, "main", None, capture(r.root, "main", [], [new(r.prd), new(ground)]), refined=doc)
        _check("renamed: a refine compares it", ([c["path"] for c in got["changed"]], got["new"], got["gone"]) == ([new(r.prd), new(ground)], [], [new(epic), new(ard)]), json.dumps(got))
        r.write(new(own), re.sub(r"(accepted:\n  - path: .*\n    blob: ).*", r"\g<1>" + r.run("rev-parse", "main:" + new(r.prd)), r.read(new(own))))
        got = stamp(r.root, "main", doc, capture(r.root, "main", [new(epic)], []))
        _check("renamed: a stamp writes the new path", [e["path"] for e in got["carried"]][:1] == [new(r.prd)] and r.dir not in _see(doc).split("\n---\n")[0], json.dumps(got) + out)
    _with_repo(body)

    def none(r, *steps):
        r.chain()
        old = r.dir
        r.run("mv", old, "specifications/PRD-1-pay")
        for step in steps:
            step(r)
        r.commit()
        _edit(r, "specifications/PRD-1-pay/prd.md", "within one minute", "within two minutes")
        return check(r.root, "main", ["specifications/PRD-1-pay/specification.md"])

    def beside(name, key):
        def step(r):
            os.makedirs(os.path.join(r.root, "specifications", name))
            r.write(f"specifications/{name}/prd.md", PRD.replace("key: PRD-1", "key: " + key))
        return step

    def another_key(r):
        r.write("specifications/PRD-1-pay/prd.md", PRD.replace("key: PRD-1", "key: PRD-2"))
        r.write("specifications/PRD-1-pay/specification.md", r.read("specifications/PRD-1-pay/specification.md"))
    def numbered(r, *folders):
        """A slug that opens with a number, ACME-1's `2024-checkout`: its name alone could hold the key ACME-1-2024."""
        d = "specifications/PRD-ACME-1-2024-checkout"
        r.run("mv", r.dir, d) if os.path.exists(os.path.join(r.root, r.prd)) else os.makedirs(os.path.join(r.root, d))
        for name, key in folders:
            os.makedirs(os.path.join(r.root, "specifications", name), exist_ok=True)
            r.write(f"specifications/{name}/prd.md", PRD.replace("key: PRD-1", "key: " + key))
        r.commit()
        _stamped(r, d + "/specification.md", SPEC, d + "/prd.md")
        return d
    for what, key, others, found in (("and another key extends it", "ACME-1", (("PRD-ACME-1-02-x", "ACME-1-02"),), True), ("whose key was the longer one", "ACME-1-2024", (("PRD-ACME-1-x", "ACME-1"),), False)):
        def body(r):
            d = numbered(r, ("PRD-ACME-1-2024-checkout", key), *others)
            r.write("specifications/x.md", r.read(d + "/specification.md"))
            r.run("rm", "-q", "-r", "-f", d)
            if found:
                os.makedirs(os.path.join(r.root, "specifications/PRD-ACME-1-checkout"))
                r.write("specifications/PRD-ACME-1-checkout/prd.md", PRD.replace("key: PRD-1", "key: ACME-1").replace("one minute", "two minutes"))
            here = "specifications/PRD-ACME-1-%s/specification.md" % ("checkout" if found else "x")
            os.replace(os.path.join(r.root, "specifications/x.md"), os.path.join(r.root, here))
            r.commit()
            res = check(r.root, "main", [here])
            _check(f"renamed: a slug that opens with a number, {what}", ([s["changed"] for s in res["stale"]], len(res["absent"])) == (([["[AC#4]"]], 0) if found else ([], 1)), json.dumps(res))
        _with_repo(body)
    for what, steps, found in (("alone", (), True), ("beside a longer key", (beside("PRD-1-02-pay", "PRD-1-02"),), True), ("beside a folder of its name", (beside("PRD-3-PRD-1-x", "PRD-3"),), True),
                               ("two that assert it", (beside("PRD-1-other", "PRD-1"),), False), ("one that asserts another", (another_key,), False)):
        def body(r):
            res = none(r, *steps)
            _check(f"renamed: {what}", ([s["changed"] for s in res["stale"]], len(res["absent"])) == (([["[AC#4]"]], 0) if found else ([], 1)), json.dumps(res))
        _with_repo(body)

    def in_history(r, other, key, shallow):
        """A folder of the key ACME-7 whose slug opens with a number, renamed, where another folder asserts the longer key that number
        makes: what the folder asserted when the branch last held it tells, and in a clone without that history nothing does."""
        import tempfile
        old, new, spec = "specifications/PRD-ACME-7-01-orders", "specifications/PRD-ACME-7-shop", "specifications/PRD-ZED-9-x/specification.md"
        os.makedirs(os.path.join(r.root, old))
        r.write(old + "/prd.md", PRD.replace("key: PRD-1", "key: ACME-7"))
        r.commit()
        _stamped(r, spec, SPEC, old + "/prd.md")
        r.run("mv", old, new)
        os.makedirs(os.path.join(r.root, other))
        r.write(other + "/epic.md", EPIC.replace("key: PRD-1-01", "key: " + key))
        r.commit()
        _edit(r, new + "/prd.md", "within one minute", "within two minutes")
        with tempfile.TemporaryDirectory() as tmp:
            clone = os.path.join(tmp, "c")
            r.run("clone", "-q", "-c", "maintenance.auto=false", *(["--depth=1"] if shallow else []), "file://" + r.root, clone)
            res = check(clone, "origin/main", [spec])
        return [s["upstream"] for s in res["stale"]], [a["upstream"] for a in res["absent"]], new + "/prd.md", old + "/prd.md"
    for other, key in (("specifications/PRD-ACME-7-shop/EPIC-ACME-7-01-pay", "ACME-7-01"), ("specifications/PRD-ACME-7-shop/EPIC-ACME-7-02-pay", "ACME-7-02")):
        for shallow in (False, True):
            def body(r):
                stale, absent, new, old = in_history(r, other, key, shallow)
                _check(f"renamed: a number in the slug, beside {key}, {'a shallow clone' if shallow else 'the whole'}", (stale, absent) == (([], [old]) if shallow else ([new], [])), json.dumps([stale, absent]))
            _with_repo(body)


def test_an_ard_split_or_joined():
    """An ARD whose file is gone from its folder is read decision by decision in the files that hold them now, so a split, a
    joining or another name asks nothing, and a decision that changed is listed, `now_in` naming the files; one accepted is
    accepted in each."""
    heads = "---\nkind: ard\nkey: PRD-1\nupstreams: []\n---\n# ARD %s\n\n## Architecture decisions\n\n"
    one, two, nine = ("### [AD#1]" + ARD.split("### [AD#1]")[1].split("### [AD#2]")[0], "### [AD#2]" + ARD.split("### [AD#2]")[1].split("### [AD#9]")[0], "### [AD#9]" + ARD.split("### [AD#9]")[1])

    def body(r):
        epic, ard = _epic_chain(r)
        api, web, both = (f"{r.dir}/ard{n}.md" for n in ("-api", "-web", "-both"))
        _stamped(r, r.spec, SPEC, r.prd, ard)
        _stamped(r, epic, EPIC, r.prd, r.spec, ard)
        ask = lambda **kw: check(r.root, "main", [epic], **kw)
        links = lambda res: [(s["downstream"], s["upstream"], [p["path"] for p in s["now_in"]], *(s[h] for h in HOWS)) for s in res["stale"]]
        r.run("mv", ard, both)
        r.commit()
        _check("ard: another name", links(ask()) == [] and ask()["absent"] == ask()["arrived"] == [] and both in ask()["walked"], json.dumps(ask()))
        r.run("rm", "-q", both)
        r.write(api, heads % "API" + one)
        r.write(web, heads % "web" + two + "\n" + nine)
        r.commit()
        _check("ard: split", links(ask()) == [] and ask()["absent"] == ask()["arrived"] == [], json.dumps(ask()))
        _edit(r, web, "invoices are mailed", "invoices are posted")
        _edit(r, api, "one gateway.\n", "one gateway.\n\n### [AD#10]: Retries\n\n**Rule:** retry twice.\n")
        want = [(d, ard, [api, web], ["[AD#10]"], ["[AD#9]"], []) for d in (epic, r.spec)]
        _check("ard: split, and changed", sorted(links(ask())) == sorted(want) and ask()["recommend"] == "neither", json.dumps(ask()))
        r.write(f"{r.dir}/_conformance.md", "---\nkind: x\n---\n")
        doc = os.path.join(r.root, r.dir, "_conformance.md")
        accept(r.root, doc, ask())
        _check("ard: accepted in each file", links(ask(output=doc)) == [] and f"path: {api}" in _see(doc) and f"path: {web}" in _see(doc), _see(doc))
        r.commit()
        for old, new in (("posted", "couriered"), ("couriered", "posted")):  # there and back: the last answer is the one that holds
            _edit(r, web, f"invoices are {old}", f"invoices are {new}")
            _check(f"ard: {new}, asked", [s["changed"] for s in ask(output=doc)["stale"]] == [["[AD#9]"]] * 2, json.dumps(ask(output=doc)))
            accept(r.root, doc, ask(output=doc))
            r.commit()
            _check(f"ard: {new}, accepted", links(ask(output=doc)) == [], json.dumps(ask(output=doc)))
        for path in (web, api):
            r.write(path, r.read(path) + "\n## Engineering review\n\n- [ ] a note\n")
            r.commit()
            _check("ard: a note in one file since", links(ask(output=doc)) == [] and len(ask(output=doc)["accepted"]) == 2, json.dumps(ask(output=doc)))
        _edit(r, web, "no card number is stored", "a card number is stored")
        res = ask(output=doc)
        _check("ard: another decision since, alone", sorted(links(res)) == sorted((d, ard, [api, web], [], ["[AD#2]"], []) for d in (epic, r.spec))
               and all(s["accepted_copy"]["commit"] and s["taken"] == [] for s in res["stale"]) and res["recommend"] == "stop", json.dumps(res))
        accept(r.root, doc, res)
        r.commit()
        _edit(r, epic, "- [US#1], [AC#1] (page side)", "- [US#1], [AC#1] (page side), [AD#9]")
        res = ask(output=doc)
        _check("ard: one the Epic takes since, alone", sorted((s["downstream"], s["changed"], s["taken"], s["touches"]) for s in res["stale"]) == sorted((d, ["[AD#9]"], ["[AD#9]"], ["[AD#9]"]) for d in (epic, r.spec)), json.dumps(res))
        accept(r.root, doc, res)
        r.commit()
        _check("ard: and that accepted", links(ask(output=doc)) == [], json.dumps(ask(output=doc)))
        _stamped(r, r.spec, SPEC, r.prd, api, web)
        _stamped(r, epic, EPIC, r.prd, r.spec, api, web)
        r.write(ard, heads % "" + "\n".join(r.read(p).split("decisions\n\n")[1].split("## Engineering review")[0] for p in (api, web)))
        r.run("rm", "-q", "-f", api, web)
        r.commit()
        _check("ard: joined", links(ask()) == [] and ask()["arrived"] == [], json.dumps(ask()))
        r.run("rm", "-q", ard)
        r.commit()
        res = ask()
        _check("ard: gone, with none in its place", res["stale"] == [] and [a["upstream"] for a in res["absent"]] == [api, web, api, web], json.dumps(res))
    _with_repo(body)

    def before(r, how):
        """What one ARD's change was answered with, once the ARD is split: an acceptance of the copy the Epic was then revised at says nothing."""
        epic, ard = _epic_chain(r)
        _stamped(r, epic, EPIC, r.prd, ard)
        doc = os.path.join(r.root, r.dir, "_conformance.md")
        r.write(f"{r.dir}/_conformance.md", "---\nkind: x\n---\n")
        ask = lambda: check(r.root, "main", [epic], output=doc)
        _edit(r, ard, "one gateway.", "two gateways.")
        accept(r.root, doc, ask())
        r.commit()
        if how == "outrun":
            _edit(r, ard, "two gateways.", "three gateways.")
            _stamped(r, epic, EPIC, r.prd, ard)
            _edit(r, ard, "three gateways.", "two gateways.")
        text = r.read(ard)
        r.run("rm", "-q", ard)
        r.write(f"{r.dir}/ard-api.md", text.split("### [AD#2]")[0])
        r.write(f"{r.dir}/ard-web.md", heads % "" + "### [AD#2]" + text.split("### [AD#2]")[1])
        r.commit()
        return links_of(ask())
    links_of = lambda res: [s["changed"] for s in res["stale"]]
    for how, want in (("accepted", []), ("outrun", [["[AD#1]"]])):
        _with_repo(lambda r: _check(f"ard: split after its change was {how}", before(r, how) == want, how))


def test_a_document_that_came_after():
    """A document that one would have been built from, that stands in no record of it and came after it, is named, accepted at
    its copy, and named again only where that copy changes; one the run saw and left out, one with nothing at the altitude its
    reader takes, and one of a record a later run stamped with it, are not."""
    GROUND = "- id: [CG#1]\n  altitude: %s\n  claim: a\n"
    TM = "# T\n\n## Threats\n\n### [TH#1]: A\n\n- **Threat:** a\n"
    CD = "- id: [CD#1]\n  altitude: implementation\n  chosen: A\n"

    def world(late, text, docs=("specification.md", "design.md"), first=False, up=False):
        """What a check of an Epic's specification and design says of <late>, which lands after them, or first; up: in the PRD folder."""
        out = {}

        def body(r):
            folder = f"{r.dir}/EPIC-PRD-1-01-cards"
            epic, own, design = (f"{folder}/{n}" for n in ("epic.md", "specification.md", "design.md"))
            path = f"{r.dir if up else folder}/{late}"
            r.write(r.prd, PRD)
            r.commit()

            def lands():
                _stamped(r, path, text, r.prd)
            _stamped(r, epic, EPIC, r.prd)
            if first:
                lands()
            _stamped(r, own, SPEC, r.prd, epic)
            _stamped(r, design, "# D\n", own, epic)
            if not first:
                lands()
            _edit(r, own, "- **Open questions**: 0", "- **Open questions**: 1")  # a note, after it landed
            here = os.path.join(r.root, folder, "_conformance.md")
            r.write(f"{folder}/_conformance.md", "---\nkind: x\n---\n")
            ask = lambda: check(r.root, "main", [own, design], output=here)
            res = ask()
            out["said"] = sorted(posixpath.basename(a["downstream"]) for a in res["arrived"] if a["upstream"] == path)
            out["rest"] = (res["stale"], res["missing"], res["absent"])
            if not out["said"]:
                return
            _check(f"came after: {late}: what it holds", [a["holds"] for a in res["arrived"]] == [{"ard": ["[AD#1]", "[AD#2]", "[AD#9]"], "threat-model": ["[TH#1]"], "specification": ["[U01]", "[U02]"],
                   "decisions": ["[CD#1]"], "grounding": ["[CG#1]"]}[kind_of(path)]] * len(out["said"]), json.dumps(res["arrived"]))
            _check(f"came after: {late}: the reviser", res["top_missing"]["without"] == path and res["top_missing"]["doc"] == f"{folder}/{out['said'][-1]}" and res["recommend"] is None, json.dumps(res["top_missing"]))
            accept(r.root, here, res)
            res = ask()
            _check(f"came after: {late}: accepted", res["arrived"] == [] and [a["upstream"] for a in res["accepted"]] == [path] * len(out["said"]), json.dumps(res))
            r.commit()
            r.write(path, r.read(path) + "\n## Engineering review\n\n- [ ] a note\n")
            r.commit()
            _check(f"came after: {late}: a note in it", ask()["arrived"] == [] or not late.startswith(("ard", "threat")), json.dumps(ask()))
            r.write(path, r.read(path).replace("one gateway.", "two gateways.").replace("claim: a", "claim: b").replace("**Threat:** a", "**Threat:** b").replace("chosen: A", "chosen: B").replace("record the payment", "refuse it"))
            r.commit()
            res = ask()
            _check(f"came after: {late}: changed since, a move like any other", res["arrived"] == [] and [posixpath.basename(s["downstream"]) for s in sorted(res["stale"], key=lambda s: s["downstream"])] == out["said"]
                   and all(s["arrived"] and s["changed"] and s["accepted_copy"] for s in res["stale"]) and res["recommend"] and res["highest"], json.dumps(res))
            doc = {"specification.md": own, "design.md": design}[out["said"][-1]]
            stamp(r.root, "main", os.path.join(r.root, doc), capture(r.root, "main", [e["path"] for e in read_record(r.read(doc))[0]["upstreams"]] + [path], []))
            r.commit()
            _check(f"came after: {late}: taken in", doc not in [a["downstream"] for a in ask()["arrived"] + ask()["stale"]], json.dumps(ask()))
        _with_repo(body)
        _check(f"came after: {late}: nothing else", out["rest"] == ([], [], []), str(out["rest"]))
        return out["said"]
    both, spec, design = ["design.md", "specification.md"], ["specification.md"], ["design.md"]
    for late, text, up, want in (
            ("ard.md", ARD, True, both), ("ard-web.md", ARD, False, both), ("threat-model.md", TM, True, design),
            ("specification.md", SPEC, True, spec), ("decisions.md", CD, True, spec), ("grounding/code-grounding.md", GROUND % "implementation", True, spec),
            ("grounding/code-grounding.md", GROUND % "product", True, []), ("ard.md", ARD.split("### [AD#1]")[0], True, []), ("idea.md", "# I\n", True, []), ("ard-seed.md", ARD, True, [])):
        got = world(late, text, up=up)
        _check(f"came after: {late}, {'PRD' if up else 'Epic'} folder", got == want, str(got))
        if up and want:
            got = world(late, text, up=up, first=True)
            _check(f"came after: {late}, there before and left out", got == [], str(got))

    def sides(r, way):
        """The ARD lands while the specification's pull request waits."""
        r.write(r.prd, PRD)
        r.commit()
        r.run("switch", "-q", "-c", "spec")
        _stamped(r, r.spec, SPEC, r.prd)
        r.run("switch", "-q", "main")
        _stamped(r, f"{r.dir}/ard.md", ARD, r.prd)
        for step in way:
            r.run(*step)
        return [a["upstream"] for a in check(r.root, "main", [r.spec])["arrived"]]
    for name, way, want in (("merge", [("merge", "-q", "--no-ff", "-m", "m", "spec")], 1), ("squash", [("merge", "-q", "--squash", "spec"), ("commit", "-q", "-m", "m")], 0)):
        def body(r):
            got = sides(r, way)
            _check(f"came after: merged first, the other by a {name}", got == [f"{r.dir}/ard.md"] * want, str(got))
        _with_repo(body)

    def revised(r):
        """Built before it, then again after it by a run that recorded other copies, and not that document."""
        r.chain()
        _stamped(r, f"{r.dir}/ard.md", ARD, r.prd)
        _edit(r, r.prd, "within one minute", "within two minutes")
        _stamped(r, r.spec, SPEC, r.prd)
        res = check(r.root, "main", [r.spec])
        _check("came after: a later run left it out", res["arrived"] == res["stale"] == [], json.dumps(res))
    _with_repo(revised)

    def reread(r):
        """/design run again on the same inputs, its review of a late threat model declined: only its Version says that it ran."""
        r.chain()
        model, text = f"{r.dir}/threat-model.md", r.read(r.design)
        _stamped(r, model, TM, r.prd)
        ask = lambda: [a["upstream"] for a in check(r.root, "main", [r.design])["arrived"]]
        _check("came after: a threat model below a finished design", ask() == [model], str(ask()))
        r.write(r.design, text.replace("- **Version**: 1", "- **Version**: 2"))
        r.commit()
        _check("came after: a run that saw the model and records none", ask() == [], str(ask()))
    _with_repo(reread)

    def session(r, how):
        """The ARD lands between a specification's read of its inputs and its squash onto the default branch: no commit shows the
        one without the other, and the session file handed off beside it does."""
        ard, file, here = f"{r.dir}/ard.md", f"{r.dir}/_session.md", lambda p: os.path.join(r.root, p)
        r.write(r.prd, PRD)
        r.commit()
        if how == "seen and left out":
            _stamped(r, ard, ARD, r.prd)
        captured = capture(r.root, "main", [r.prd], [])
        if how != "seen and left out":
            _stamped(r, ard, ARD, r.prd)
        r.write(file, "# Session\n")
        keep(r.root, here(file), captured if how != "another run's" else [dict(captured[0], blob="e" * 40)])
        if how == "a commit the clone lacks":
            r.write(file, r.read(file).replace(captured[0]["ref_commit"], "d" * 40))
        r.write(r.spec, SPEC)
        stamp(r.root, "main", here(r.spec), captured)
        r.commit()
        spec = r.spec
        if how == "a folder renamed since":
            r.run("mv", r.dir, "specifications/PRD-1-pay")
            r.commit()
            spec = "specifications/PRD-1-pay/specification.md"
        return [a["upstream"] for a in check(r.root, "main", [spec])["arrived"]] == ([ard] if how == "landed meanwhile" else [])
    for how in ("landed meanwhile", "seen and left out", "another run's", "a commit the clone lacks", "a folder renamed since"):
        _with_repo(lambda r: _check(f"came after: by the session file, {how}", session(r, how), how))

    def later_split(r):
        """A late ARD accepted, then split: what was accepted holds in whichever file it stands, and a decision changed since is asked about."""
        r.chain()
        ard, api, web = (f"{r.dir}/ard{n}.md" for n in ("", "-api", "-web"))
        head = ARD.split("### [AD#1]")[0]
        _stamped(r, ard, ARD, r.prd)
        r.write(f"{r.dir}/_conformance.md", "---\nkind: x\n---\n")
        doc = os.path.join(r.root, r.dir, "_conformance.md")
        ask = lambda: check(r.root, "main", [r.spec], output=doc)
        accept(r.root, doc, ask())
        r.run("rm", "-q", "-f", ard)
        r.write(api, ARD.split("### [AD#2]")[0])
        r.write(web, head + "### [AD#2]" + ARD.split("### [AD#2]")[1])
        r.commit()
        res = ask()
        _check("came after: accepted, then split", res["arrived"] == res["stale"] == [] and sorted(a["upstream"] for a in res["accepted"]) == [api, web], json.dumps(res))
        _edit(r, api, "one gateway.", "two gateways.")
        res = ask()
        _check("came after: accepted, split, then changed", res["arrived"] == [] and [(s["upstream"], s["changed"], "commit" in s["accepted_copy"]) for s in res["stale"]] == [(api, ["[AD#1]"], True)], json.dumps(res))
        accept(r.root, doc, res)
        _check("came after: and accepted again", ask()["stale"] == ask()["arrived"] == [], json.dumps(ask()))
    _with_repo(later_split)

    def another_area(r):
        """A first file of another area, after an answer about the folder's ARD: it came after, and no decision of it changed."""
        r.chain()
        ard, area, doc = f"{r.dir}/ard.md", f"{r.dir}/ard-refund.md", os.path.join(r.root, r.dir, "_conformance.md")
        _stamped(r, ard, ARD, r.prd)
        _stamped(r, r.spec, SPEC, r.prd, ard)
        r.write(f"{r.dir}/_conformance.md", "---\nkind: x\n---\n")
        _edit(r, ard, "one gateway.", "two gateways.")
        accept(r.root, doc, check(r.root, "main", [r.spec], output=doc))
        r.commit()
        _stamped(r, area, ARD.split("### [AD#1]")[0] + "### [AD#30]: Refunds\n\n**Rule:** one refund.\n", r.prd)
        res = check(r.root, "main", [r.spec], output=doc)
        _check("came after: a file of another area", _asked(res) == ([], [(r.spec, area)]) and res["recommend"] is None, json.dumps(res))
    _with_repo(another_area)

    def renamed(r):
        r.chain()
        _stamped(r, f"{r.dir}/ard.md", ARD, r.prd)
        _stamped(r, r.spec, SPEC, r.prd, f"{r.dir}/ard.md")
        r.run("mv", r.dir, "specifications/PRD-1-pay")
        r.commit()
        res = check(r.root, "main", ["specifications/PRD-1-pay/specification.md"])
        _check("came after: a folder renamed makes none", res["arrived"] == res["absent"] == res["stale"] == [], json.dumps(res))
    _with_repo(renamed)


def test_an_older_copy_the_check_needs_and_a_clone_lacks():
    """Whether a document came after another, and what an Epic held when an acceptance was given, are read off older copies; one a
    partial clone never fetched is an error naming the command, never an answer, and one a shallow clone was not given leaves
    the question unasked."""
    import tempfile

    def body(r):
        epic, ard, giver = (f"{r.dir}/{n}" for n in ("EPIC-PRD-1-01-pay/epic.md", "ard.md", "_conformance.md"))
        r.write(r.prd, PRD2)
        r.commit()
        _stamped(r, epic, _epic2("- [US#1], [AC#1]"), r.prd)
        _stamped(r, r.spec, SPEC, r.prd)
        _stamped(r, ard, ARD, r.prd)
        _edit(r, r.spec, "- **Open questions**: 0", "- **Open questions**: 1")
        _edit(r, r.prd, "within one minute", "within two minutes")
        r.write(giver, "---\nkind: x\n---\n")
        accept(r.root, os.path.join(r.root, giver), check(r.root, "main", [epic]))
        r.commit()
        _edit(r, epic, "- [US#1], [AC#1]", "- [US#1], [AC#1], [AC#3]")
        with tempfile.TemporaryDirectory() as tmp:
            part, shallow, whole = _partial(r, tmp, "partial", "blob:none"), os.path.join(tmp, "shallow"), os.path.join(tmp, "whole")
            for clone, how in ((shallow, ["--depth=1"]), (whole, [])):
                r.run("clone", "-q", "-c", "maintenance.auto=false", *how, "file://" + r.root, clone)
            asks = {r.spec: lambda c: check(c, "origin/main", [r.spec])["arrived"], epic: lambda c: check(c, "origin/main", [epic], output=os.path.join(c, giver))["stale"]}
            for doc, ask in asks.items():
                _refused(f"an older copy: {doc}", lambda: ask(part), "this clone has not fetched it", "lineage.py fetch")
                _check(f"an older copy: {doc}, a shallow clone", ask(shallow) == [], json.dumps(ask(shallow)))
                _check(f"an older copy: {doc}, the whole", len(ask(whole)) == 1, json.dumps(ask(whole)))
    _with_repo(body)


def test_an_architecture_decision_no_ard_takes_in():
    """What moves in the register at architecture altitude asks nothing of a specification, and is named where no ARD stands above
    it to take it in."""
    reg = "# Decisions\n\n- id: [CD#1]\n  altitude: architecture\n  chosen: A\n- id: [CD#2]\n  altitude: implementation\n  chosen: A\n- id: [CD#3]\n  altitude: product\n  chosen: A\n"

    def body(r):
        dec = f"{r.dir}/decisions.md"
        r.write(r.prd, PRD)
        r.commit()
        _stamped(r, dec, reg)
        _stamped(r, r.spec, SPEC, r.prd, dec)
        _check("no ARD: nothing moved", check(r.root, "main", [r.spec])["no_ard"] == [])
        r.write(dec, r.read(dec).replace("chosen: A", "chosen: B") + "- id: [VD#4]\n  altitude: architecture\n  chosen: C\n")
        r.commit()
        res = check(r.root, "main", [r.spec])
        _check("no ARD: named, and not asked", [(n["downstream"], n["upstream"], n["added"], n["changed"], n["withdrawn"], n["reviser"]) for n in res["no_ard"]]
               == [(r.spec, dec, ["[VD#4]"], ["[CD#1]"], [], "/product-workflows:create-ard <KEY>")] and [s["changed"] for s in res["stale"]] == [["[CD#2]"]], json.dumps(res))
        built_on = lambda doc: resume(r.root, "main", None, capture(r.root, "main", [r.prd, dec], []), refined=os.path.join(r.root, doc))[0]
        got = built_on(r.spec)
        _check("no ARD: a run that revises the specification is told the same", got["no_ard"] == res["no_ard"] and [c["changed"] for c in got["changed"]] == [["[CD#2]"]], json.dumps(got))
        own = f"{r.dir}/EPIC-PRD-1-01-pay/specification.md"
        _stamped(r, own, SPEC, dec)
        _edit(r, dec, "altitude: architecture\n  chosen: C", "altitude: architecture\n  chosen: D")
        _check("no ARD: for an Epic too", [n["changed"] for n in check(r.root, "main", [own])["no_ard"]] == [["[VD#4]"]])
        r.write(os.path.dirname(own) + "/ard.md", ARD)
        r.commit()
        _check("no ARD: one stands in the Epic's own folder", check(r.root, "main", [own])["no_ard"] == [] and check(r.root, "main", [r.spec])["no_ard"] != [])
        r.write(f"{r.dir}/ard.md", ARD)
        r.commit()
        _check("no ARD: one stands", check(r.root, "main", [r.spec])["no_ard"] == [] == built_on(r.spec)["no_ard"])
    _with_repo(body)


def test_the_topmost_document_is_the_highest_in_the_chain():
    """highest and top_missing name a document none of the others listed stands above by any record, and, of several, the one the
    chain puts first."""
    def body(r):
        inv, ground, dec = f"{r.dir}/brd/brd-inventory.md", f"{r.dir}/grounding/code-grounding.md", f"{r.dir}/decisions.md"
        os.makedirs(os.path.join(r.root, r.dir, "brd"))
        r.write(inv, "| [BR#1] | one |\n")
        r.commit()
        _stamped(r, ground, "- id: [CG#1]\n  claim: x\n", inv)
        _stamped(r, dec, "- id: [CD#1]\n  chosen: A\n", ground, inv)
        _stamped(r, r.prd, PRD, dec)
        _stamped(r, r.spec, SPEC, ground, r.prd)
        _edit(r, inv, "one", "two")
        res = check(r.root, "main", [r.spec])
        _check("highest: whichever way is shorter", len(res["stale"]) == 2 and res["highest"] == {"downstream": ground, "reviser": "/product-workflows:prd-ground <KEY>"}, json.dumps(res))
        for doc in (ground, dec):
            r.write(doc, r.read(doc).replace("upstreams:", "notes:"))
        r.commit()
        _check("highest: of those with no record", check(r.root, "main", [dec, ground])["top_missing"]["doc"] == ground)
    _with_repo(body)

    def tie(r):
        """An Epic that records no ARD, both behind the PRD: neither stands above the other by a record."""
        epic, ard = _epic_chain(r)
        _stamped(r, ard, ARD, r.prd)
        _stamped(r, epic, EPIC, r.prd)
        _edit(r, r.prd, "to pay by card, so", "to use a card, so")
        for docs in ([epic, ard], [ard, epic]):
            res = check(r.root, "main", docs)
            _check("highest: two as high", len(res["stale"]) == 2 and res["highest"]["downstream"] == ard, json.dumps(res["highest"]))
        own = os.path.dirname(epic) + "/specification.md"
        _stamped(r, own, SPEC, epic, ard)
        res = check(r.root, "main", [own])
        _check("highest: an Epic further up than the ARD it does not record", len(res["stale"]) == 2 and res["highest"]["downstream"] == ard, json.dumps(res["highest"]))
    _with_repo(tie)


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


def test_the_document_the_run_writes_changed_meanwhile():
    """moved says what another session made of the document the run writes: its items that differ, a first copy, one taken away. A copy
    this checkout holds, on disk or in its history, is none; a clone without the commit the run began at cannot tell, and says so."""
    def body(r):
        r.chain()
        doc = os.path.join(r.root, r.spec)
        cap = capture(r.root, "main", [r.prd], [])
        own = lambda c=cap, d=doc: moved(r.root, "main", c, d)["own"]
        _check("nothing did", own() is None)
        r.run("branch", "mine")
        _edit(r, r.spec, "shall record the payment.", "shall log the payment.")  # another session's, on main
        theirs = r.read(r.spec)
        r.run("switch", "-q", "mine")
        got = own()
        _check("its items", (got["path"], got["changed"], got["added"], got["withdrawn"], got["was"] != got["current"]) == (r.spec, ["[U01]/[AC01]"], [], [], True), json.dumps(got))
        r.write(r.spec, r.read(r.spec) + "\nA draft of this run.\n")
        _check("whatever stands on disk", own() == got, json.dumps(own()))
        r.write(r.spec, theirs)
        _check("the same text is none", own() is None, json.dumps(own()))
        r.run("checkout", "-q", "--", r.spec)
        r.run("merge", "-q", "--no-edit", "main")
        r.write(r.spec, r.read(r.spec) + "\nMore of this run.\n")
        _check("one merged into this branch is none", own() is None, json.dumps(own()))
        lost = [dict(e, ref_commit="d" * 40) for e in cap]
        _check("a commit the clone lacks", own(lost) == {"path": r.spec, "untold": "the clone lacks the commit this run began at"}, json.dumps(own(lost)))
        _check("no commit named", "names no commit" in own([{k: v for k, v in e.items() if k != "ref_commit"} for e in cap])["untold"])
        r.run("checkout", "-q", "--", r.spec)
        r.run("switch", "-q", "main")
        first = f"{r.dir}/ard.md"
        r.write(first, ARD)
        r.commit()
        r.run("switch", "-q", "mine")
        got = own(d=os.path.join(r.root, first))
        _check("a first copy", (got["was"], bool(got["current"]), got["changed"]) == (None, True, []), json.dumps(got))
        r.run("switch", "-q", "main")
        os.unlink(os.path.join(r.root, r.design))
        r.commit()
        r.run("switch", "-q", "mine")
        got = own(d=os.path.join(r.root, r.design))
        _check("one taken away", (bool(got["was"]), got["current"]) == (True, None), json.dumps(got))
    _with_repo(body)


def test_notes_left_meanwhile():
    """moved names, beside its moves, each note another run left meanwhile in a document of doc's own folder, whole and once, and
    none that stood there, that was ticked, or that stands in another folder's."""
    def body(r):
        r.chain()
        r.write(r.spec, r.read(r.spec) + "\n## Refinement notes\n\n- One that stood there.\n")
        other = f"{r.dir}/EPIC-1-09-x/epic.md"
        os.makedirs(os.path.join(r.root, os.path.dirname(other)))
        r.write(other, "---\nkind: epic\nkey: ACME-1-09\n---\n\n# X\n\n## Engineering review\n\n- [ ] One on another Epic.\n")
        r.commit()
        cap, doc = capture(r.root, "main", [other], [r.spec]), os.path.join(r.root, r.design)
        _check("none left", moved(r.root, "main", cap, doc) == {"moved": [], "gone": [], "landed": [], "noted": [], "own": None}, str(moved(r.root, "main", cap, doc)))
        r.write(r.spec, r.read(r.spec) + "- [[ACME-1-02]] asks for the expiry\n  in the answer.\n- [x] One that is settled.\n")
        r.write(other, r.read(other) + "- [ ] A second.\n")
        r.commit()
        got = moved(r.root, "main", cap, doc)
        _check("the one left meanwhile", got["moved"] == [] and [(n["path"], n["text"]) for n in got["noted"]] == [(r.spec, "[[ACME-1-02]] asks for the expiry in the answer.")]
               and r.read(r.spec).split("\n")[got["noted"][0]["line"] - 1].startswith("- [[ACME-1-02]]"), json.dumps(got))
        _check("without doc", moved(r.root, "main", cap)["noted"] == [])
        lost = [dict(e, blob="0" * 40, at_ref=e["blob"]) for e in cap]
        _check("a copy the clone lacks", moved(r.root, "main", lost, doc)["noted"] == [])
    _with_repo(body)


def test_moved_since_the_capture():
    """moved names each captured input the default branch has moved since the run read it, with its items, and nothing
    else: not a note, not a copy the run read that has since landed as read, not a file a working copy alone changed."""
    def body(r):
        r.chain()
        ard = f"{r.dir}/ard.md"
        r.write(ard, ARD)
        r.commit()
        cap = capture(r.root, "main", [r.prd], [r.spec, ard])
        _check("nothing moved", moved(r.root, "main", cap) == {"moved": [], "gone": [], "landed": [], "noted": [], "own": None}, str(moved(r.root, "main", cap)))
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
        _check("an input gone from the branch", got == {"moved": [], "gone": [ard], "landed": [], "noted": [], "own": None}, json.dumps(got))
    _with_repo(body)

    def local(r):
        r.chain()
        r.write(r.prd, PRD.replace("within one minute", "within two minutes"))  # an edit this run reads, not landed
        new = f"{r.dir}/epic.md"
        r.write(new, EPIC)                                                      # a file no commit holds
        cap = capture(r.root, "main", [], [r.prd, new])
        _check("a working copy that differed when read", moved(r.root, "main", cap) == {"moved": [], "gone": [], "landed": [], "noted": [], "own": None},
               str(moved(r.root, "main", cap)))
        r.commit()
        _check("landed as read", moved(r.root, "main", cap) == {"moved": [], "gone": [], "landed": [], "noted": [], "own": None}, str(moved(r.root, "main", cap)))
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
        _check("for the PRD's specification", got == {"moved": [], "gone": [], "landed": [f"{r.dir}/ard.md", f"{r.dir}/grounding/code-grounding.md"], "noted": [], "own": None}, json.dumps(got))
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
        name, other = [dict(one[0], path=f"{r.dir}/{n}.md") for n in ("ard", "epic")]
        for given, dropped in ((one, []), ([*one, name], []), ([name], [e["path"] for e in one]), ([other], [name["path"]])):
            got = keep(r.root, doc, given)
            _check("what a call left out is named", (got["inputs"], got["dropped"]) == (len(given), dropped), str(got))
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
        _check("nothing changed", got == {"recorded": True, "changed": [], "new": [], "gone": [], "behind": [], "unchecked": [], "no_ard": []} and out == now, json.dumps(got))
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


def test_what_changed_is_written_out():
    """resume --texts: each item its JSON lists, and nothing else, as it was and as it is, less what no document asks about."""
    def body(r):
        r.chain()
        cg, dec = f"{r.dir}/grounding/code-grounding.md", f"{r.dir}/decisions.md"
        os.makedirs(os.path.join(r.root, r.dir, "grounding"))
        finding = "- id: [CG#%d]\n  altitude: %s\n  claim: %s\n  outcome: %s\n"
        r.write(cg, "".join(finding % (n, "implementation" if n < 4 else "product", "one", "kept") for n in range(1, 5)))
        r.write(dec, "- id: [VD#1]\n  altitude: implementation\n  text: a\n")
        r.commit()
        ups = [r.prd, cg, dec]
        stamp(r.root, "main", os.path.join(r.root, r.spec), capture(r.root, "main", ups, []))
        r.commit()
        r.write(cg, "".join(finding % (n, "implementation" if n < 4 else "product", "two" if n != 1 else "one", "new") for n in (1, 2, 4, 5)))
        r.write(r.prd, PRD.replace("within one minute", "within two minutes").replace("**For [US#2] — Pay by invoice**", "**For [US#1] — Pay by card**"))
        r.commit()
        a, b, words = (os.path.join(r.root, n) for n in ("a.json", "b.json", "words.md"))
        _captured(r, a, *ups)
        p = _cli("resume", "--specs", r.root, "--ref", "main", "--built", os.path.join(r.root, r.spec), "--capture", a, "--out", b, "--texts", words)
        want = f"""# {r.prd}

## changed: [AC#4]

(listed under [-US#2)-]{{+US#1)+}}
- [AC#4] An invoice is issued within [-one minute.-]{{+two minutes.+}}

# {cg}

## changed: [CG#2]

- id: [CG#2]
  altitude: implementation
  claim: [-one-]{{+two+}}

## withdrawn: [CG#3]

- id: [CG#3]
  altitude: implementation
  claim: one
"""
        _check("each item, once, and no other", p.returncode == 0 and _see(words) == want, p.stderr + _see(words))
        _check("the JSON is as it was", [c["path"] for c in json.loads(p.stdout)["changed"]] == [r.prd, cg], p.stdout)
        spec = SPEC.replace("#### [AC01]: Invoice issued", "#### [AC01]: Invoice issued — Superseded by [AC02], 2026-02-01")
        old, new = items("specification", SPEC), items("specification", spec)
        got = _changes(r.spec, _moved_items(old, new), SPEC, spec)
        _check("a withdrawn item says what became of it", got.endswith("shall issue an invoice.\n\nNow: #### [AC01]: Invoice issued — Superseded by [AC02], 2026-02-01\n"), got)
        got = _changes("x/brief.md", {"changed": ["§file"], "added": [], "withdrawn": []}, "a b", "a c")
        _check("a file of no kind", got == "# x/brief.md\n\n## changed: §file\n\na [-b-]{+c+}\n", got)
    _with_repo(body)


CITED = """---
kind: specification
---
# Specification

- **Version**: 3

## Problem statement

Carts are abandoned.

### Open questions

- [ ] Does [U01/AC01] hold for guests?
- [ ] Which currency?

## User stories

### [U01]: Pay by card

As a buyer, I pay by card.

#### [AC01]: Accepted — Superseded by [AC03], 2026-02-01

Old words.

**[TC01]: Old — Happy path:** old.

#### [AC02]: Receipt

The system shall mail a receipt.

#### [AC03]: Any scheme — Superseded by [U01/AC04], 2026-03-01

Later words.

#### [AC04]: Every scheme

The system shall record the payment.

##### Test cases

**[TC01]: Card — Happy path:** recorded.

**[TC02]: Dead — Happy path:** — Withdrawn 2026-03-02: no such card

###### Open questions

- [ ] [TC01] With which card?

#### Open questions

- [ ] Card first?

---

### [U02]: Pay later — Superseded by [U03], 2026-02-01

#### [AC01]: Later

Gone with its story.

### [U03]: Pay by invoice

#### [AC01]: Issued

The system shall issue an invoice.

##### Open questions

- [ ] In step with
  [U01]/[AC04]?
- [ ] In step with [AC01]?

#### [AC02]: Copy — Withdrawn 2026-02-02: moved to [U01]/[AC02]

A copy.

## Engineering review

- [ ] [U01/AC04] names no field
- [ ] [U03/AC01] names no field
- [x] [U01/AC04] settled
- [U01]/[AC04] — proposed-change: name the field
  and its length
- [U03]/[AC01] — clarify

## Refinement notes

- [AC#7] is measured twice
- [x] an old one
"""


def test_what_an_epic_cites_of_a_specification():
    """cited writes out, whole and live, what an Epic's Covers and text name of the PRD-level specification, by what replaced it, and
    lists by title all it does not write; where the Epic's ids do not bound that, it writes nothing and says why."""
    def body(r):
        folder = f"{r.dir}/EPIC-PRD-1-01-cards"
        os.makedirs(os.path.join(r.root, folder))
        epic, doc, out = os.path.join(r.root, folder, "epic.md"), f"{r.dir}/specification.md", os.path.join(r.root, "out.md")
        r.write(doc, CITED)
        r.write(f"{folder}/epic.md", "# E\n\n## Covers\n\n- [U01/AC01], [U03]/[AC02]\n- [U09]\n- [US#1]\n\n## Refinement notes\n\n- PRD-1-02 reads [U03/AC01] and [AC07]\n")
        r.commit()
        r.write(doc, "# Specification\n")  # the checkout's copy is not the one read

        def run(*args, ref=("--ref", "main")):
            if os.path.exists(out):
                os.unlink(out)
            p = _cli("cited", "--specs", r.root, *ref, "--doc", doc, "--out", out, *args)
            _check("cited: exit, one line", p.returncode == 0 and p.stdout.count("\n") == 1, p.stderr + p.stdout)
            return json.loads(p.stdout), _see(out) if os.path.exists(out) else None
        got, text = run("--epic", epic)
        _check("counted", got == {"out": out, "written": {"stories": 0, "criteria": 1, "test_cases": 1}, "not_written": {"stories": 1, "criteria": 2, "test_cases": 0},
                                  "replaced": {"[U01]/[AC01]": ["[U01]/[AC04]"]}, "withdrawn": ["[U03]/[AC02]"], "absent": ["[U9]"]}, json.dumps(got))
        parts = dict(re.findall(r"(?ms)^# (Outside every item|Written out|Open questions elsewhere[^\n]*|Replaced or withdrawn|Not written out)\n\n(.*?)(?=^# (?!Spec)|\Z)", text))
        asks = parts.pop("Open questions elsewhere that name one of these, or no item at all", None)
        _check("the sections", sorted(parts) == ["Not written out", "Outside every item", "Replaced or withdrawn", "Written out"], text)
        def cut(first, then):
            return CITED[CITED.index(first):CITED.index(then)]
        _check("the item that holds now, whole, below its story's own lines, in the document's order", parts["Written out"].strip() == (
            cut("### [U01]", "#### [AC01]") + cut("#### [AC04]", "**[TC02]") + cut("###### Open", "---\n\n### [U02]")).strip(), parts["Written out"])
        _check("the text outside every item, less its questions", "Carts are abandoned." in parts["Outside every item"] and "currency" not in parts["Outside every item"], text)
        _check("the open points that name it, by the id it had too, or no item of the document,", asks.strip().split("\n") == [
            "In Open questions:", "- [ ] Does [U01/AC01] hold for guests?", "In Open questions:", "- [ ] Which currency?", "Under [U03]/[AC01]:", "- [ ] In step with", "  [U01]/[AC04]?",
            "In Engineering review:", "- [ ] [U01/AC04] names no field", "In Engineering review:", "- [U01]/[AC04] — proposed-change: name the field", "  and its length",
            "In Refinement notes:", "- [AC#7] is measured twice"], asks)
        _check("what was replaced or withdrawn, whoever cites it", parts["Replaced or withdrawn"].strip().split("\n") == [
            "- [U01]/[AC01]: Accepted — Superseded by [AC03], 2026-02-01", "- [U01]/[AC03]: Any scheme — Superseded by [U01/AC04], 2026-03-01",
            "- [U01]/[AC04]/[TC02]: Dead — Happy path: — Withdrawn 2026-03-02: no such card", "- [U02]: Pay later — Superseded by [U03], 2026-02-01",
            "- [U03]/[AC02]: Copy — Withdrawn 2026-02-02: moved to [U01]/[AC02]"], parts["Replaced or withdrawn"])
        _check("the titles of the rest", parts["Not written out"].strip().split("\n") == ["- [U01]/[AC02]: Receipt", "- [U03]: Pay by invoice", "- [U03]/[AC01]: Issued"], parts["Not written out"])
        got, text = run("--epic", epic, "--id", "[U02/AC01]", "--id", "U01/AC02")
        _check("more ids, one of a story replaced", got["not_written"] == {"stories": 0, "criteria": 0, "test_cases": 0} and got["replaced"]["[U02]/[AC01]"] == ["[U03]"]
               and "The system shall mail a receipt." in text and "issue an invoice" in text and "Gone with its story" not in text, text)
        got, text = run("--id", "[U03]")
        _check("ids alone", got["written"] == {"stories": 1, "criteria": 1, "test_cases": 0}, json.dumps(got))
        got, text = run("--id", "[U03]", ref=())
        _check("this checkout's copy, where no ref is given", got["absent"] == ["[U3]"], json.dumps(got))
        for covers, why in (("- [US#1]", "its Covers names no item of that specification"), ("- every criterion but [U01/AC02]", "its Covers takes a whole set in words"),
                            ("- [U01]/[AC01] to [U01]/[AC04]", "an id in a form that cannot be read, in: - [U01]/[AC01] to [U01]/[AC04]")):
            r.write(f"{folder}/epic.md", f"# E\n\n[U01] is its story.\n\n## Covers\n\n{covers}\n")
            got, text = run("--epic", epic)
            _check(f"nothing written: {why}", got == {"out": None, "why": why} and text is None, json.dumps(got))
        for args, said in ((("--doc", r.prd), "is no specification.md"), (("--doc", "specifications/PRD-2-x/specification.md"), "is not on main"), (("--doc", doc, "--id", "x"), "names no id")):
            p = _cli("cited", "--specs", r.root, "--ref", "main", *args, "--out", out)
            _check(f"refused: {said}", p.returncode == 1 and said in p.stderr, p.stderr)
        circle = CITED.replace("Superseded by [U01/AC04]", "Superseded by [AC01]")
        r.write(doc, circle)
        got, _ = run("--id", "[U01/AC01]", ref=())
        _check("one replaced in a circle", got["absent"] == ["[U01]/[AC01]"], json.dumps(got))
    _with_repo(body)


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
        _check("CRLF field read back", _accepted_runs(doc, _see(doc)) == [[{"path": r.prd, "blob": "c" * 40}]], str(_accepted_runs(doc, _see(doc))))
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


def test_a_stamp_ends_what_is_unfinished():
    """A stamp takes the mark of an unfinished document out of its frontmatter and nothing else; an acceptance leaves it."""
    def body(r):
        for front, want in (("kind: design\nunfinished: true\nkey: A-1\n", "kind: design\nkey: A-1\nupstreams: []\n"),
                            ("kind: design\naccepted: []\nunfinished: true  # by the run\nmine: x\n", "kind: design\nupstreams: []\nmine: x\n"),
                            ("kind: design\nnotes:\n  unfinished: here\nunfinished_parts: 2\n", "kind: design\nnotes:\n  unfinished: here\nunfinished_parts: 2\nupstreams: []\n")):
            r.write("d.md", "---\n" + front + "---\n# D\n\nunfinished: a line of the text\n")
            stamp(r.root, "main", os.path.join(r.root, "d.md"), [])
            got = r.read("d.md")
            _check("unfinished: %r" % front, got == "---\n" + want + "---\n# D\n\nunfinished: a line of the text\n", got)
        for front, want in (("unfinished: true\n", True), ("", None), ("notes: unfinished\n", None)):
            r.write(r.spec, "---\nkind: specification\nkey: X-1\n%s---\n# S\n" % front)
            r.commit()
            res = check(r.root, "main", [r.spec])
            _check("unfinished: on the default branch, %r" % front, ([m.get("unfinished") for m in res["missing"]], res["top_missing"].get("unfinished"), res["top_missing"]["doc"], res["top_missing"]["reviser"]) == (
                [want], want, r.spec, "/product-workflows:%s <KEY>" % ("specify" if want else "update-spec")), json.dumps(res))
        r.write("d.md", "---\nkind: design\nunfinished: true\n---\n# D\n")
        _write_record(r.root, os.path.join(r.root, "d.md"), accepted=[{"path": "x.md", "blob": "a" * 40}])
        _check("unfinished: an acceptance is no stamp", "unfinished: true" in r.read("d.md"), r.read("d.md"))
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


def test_stamp_waits_for_the_answer():
    """Given the file moved wrote, stamp writes nothing while an input it asks about is neither captured again nor gone on past:
    both calls in one shell command stop there. What asks nothing keeps none from being stamped."""
    def body(r):
        r.chain()
        a, b, shown, doc = (os.path.join(r.root, n) for n in ("a.json", "b.json", "shown.json", r.spec))
        base = ("--specs", r.root, "--ref", "main")
        _captured(r, a, r.prd)
        _cli("moved", *base, "--capture", a, "--doc", doc, "--out", shown)
        _check("nothing moved", _cli("stamp", *base, "--doc", doc, "--capture", a, "--moved", shown).returncode == 0)
        _edit(r, r.prd, "within one minute", "within two minutes")
        _cli("moved", *base, "--capture", a, "--doc", doc, "--out", shown)
        before = r.read(r.spec)
        for more in ((), ("--go-on", r.design)):
            p = _cli("stamp", *base, "--doc", doc, "--capture", a, "--moved", shown, *more)
            _check("not answered for", p.returncode == 1 and p.stderr.startswith(f"lineage.py stamp: moved during the run, and not answered for: {r.prd}; nothing was written")
                   and r.read(r.spec) == before, p.stderr)
        _cli("recapture", "--specs", r.root, "--capture", a, "--moved", shown, "--path", r.prd, "--out", b)
        for name, flags in (("gone on past", ("--capture", a, "--moved", shown, "--go-on", r.prd)), ("taken in", ("--capture", b, "--moved", shown)),
                            ("an earlier call, with no --moved", ("--capture", a))):
            p = _cli("stamp", *base, "--doc", doc, *flags)
            _check(name, p.returncode == 0, p.stderr)
        _put(b, "")
        _check("the empty file of a call that failed asks nothing", _cli("stamp", *base, "--doc", doc, "--capture", a, "--moved", b).returncode == 0)
        _check("a file that is not there is an error", _cli("stamp", *base, "--doc", doc, "--capture", a, "--moved", b + "x").returncode == 1)
        amended = dict(_load_json(shown))
        amended["moved"] = [dict(m, amended=True) for m in amended["moved"]]
        _put(shown, json.dumps(amended))
        _check("a copy of this branch's own is never asked about", _cli("stamp", *base, "--doc", doc, "--capture", a, "--moved", shown).returncode == 0)
        _put(b, json.dumps({"stale": []}))
        for ref in ((), ("--ref", "main")):
            p = _cli("accept", "--specs", r.root, *ref, "--doc", doc, "--check", b)
            _check("accept takes stamp's flags", p.returncode == 0, p.stderr)
    _with_repo(body)


def test_a_call_with_its_json_in_a_file_prints_one_line():
    """capture, recapture, check and moved print one line of counts where --out holds the whole; without it, the whole."""
    def body(r):
        r.chain()
        a, b, c, m = (os.path.join(r.root, n) for n in ("a.json", "b.json", "c.json", "m.json"))
        base = ("--specs", r.root, "--ref", "main")
        said = {"capture": _cli("capture", *base, "--from-disk", r.prd, r.spec, "--out", a)}
        _edit(r, r.prd, "within one minute", "within two minutes")
        said["moved"] = _cli("moved", *base, "--capture", a, "--out", m)
        said["recapture"] = _cli("recapture", "--specs", r.root, "--capture", a, "--moved", m, "--path", r.prd, "--out", b)
        said["check"] = _cli("check", *base, "--out", c, r.spec)
        for name, p in said.items():
            _check(f"{name}: one line", p.returncode == 0 and p.stdout.count("\n") == 1, p.stdout + p.stderr)
        got = {name: json.loads(p.stdout) for name, p in said.items()}
        _check("counts", got["capture"] == {"out": a, "inputs": 2} and got["recapture"] == {"out": b, "inputs": 2} and got["moved"] == {"out": m, "moved": 1, "gone": 0, "landed": 0, "noted": 0, "own": None}
               and (got["check"]["stale"], got["check"]["recommend"], got["check"]["highest"]) == (1, "neither", {"downstream": r.spec, "reviser": "/product-workflows:update-spec <KEY>"}), str(got))
        whole = json.loads(_cli("check", *base, r.spec).stdout)
        _check("the file holds what is printed without one", whole == _load_json(c) and [s["changed"] for s in whole["stale"]] == [["[AC#4]"]], str(whole))
    _with_repo(body)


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
    s.add_argument("--moved")
    s.add_argument("--go-on", action="append", default=[])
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
    g.add_argument("--texts")
    f = sub.add_parser("fetch")
    f.add_argument("--specs", required=True)
    f.add_argument("--folder", required=True)
    i = sub.add_parser("finish")
    i.add_argument("--specs", required=True)
    i.add_argument("docs", nargs="+")
    a = sub.add_parser("accept")
    a.add_argument("--specs", required=True)
    a.add_argument("--ref")  # stamp's, which a run gives here too: nothing accept does reads a ref
    a.add_argument("--doc", required=True)
    a.add_argument("--check", required=True)
    e = sub.add_parser("cited")
    e.add_argument("--specs", required=True)
    e.add_argument("--ref")
    e.add_argument("--doc", required=True)
    e.add_argument("--epic")
    e.add_argument("--id", action="append", default=[])
    e.add_argument("--out", required=True)
    args = p.parse_args(argv[1:])
    try:
        if args.cmd == "capture":
            result = capture(args.specs, args.ref, args.from_ref, args.from_disk)
            with open(args.out, "w", encoding="utf-8") as fh:
                json.dump(result, fh, indent=2)
        elif args.cmd == "stamp":
            result = stamp(args.specs, args.ref, args.doc, _captures(args.capture),
                           _load_json(args.moved) if args.moved and os.path.getsize(args.moved) else None, args.go_on)  # empty: that call failed, and asked nothing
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
        elif args.cmd == "finish":
            result = finish(args.specs, args.docs)
        elif args.cmd == "keep":
            result = keep(args.specs, args.session, _captures(args.capture))
        elif args.cmd == "resume":
            if len(args.out) != len(args.capture):
                raise LineageError("one --out for each --capture, in the same order")
            texts = []
            result, out = resume(args.specs, args.ref, args.session, _captures(args.capture), args.doc, args.built, texts)
            now, files = {e["path"]: e for e in out}, [[e["path"] for e in _load_json(f)] for f in args.capture]
            for name, paths in zip(args.out, files):
                with open(name, "w", encoding="utf-8") as fh:
                    json.dump([now[p] for p in paths], fh, indent=2)
            if args.texts:
                with open(args.texts, "w", encoding="utf-8") as fh:
                    fh.write("\n".join(texts))
        elif args.cmd == "cited":
            result, text = cited(args.specs, args.ref, args.doc, args.epic, args.id)
            if text is not None:
                result = {"out": args.out, **result}
                with open(args.out, "w", encoding="utf-8") as fh:
                    fh.write(text)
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
    if args.cmd == "cited":
        print(json.dumps(result, ensure_ascii=False))
    elif args.cmd in ("capture", "recapture", "check", "moved") and args.out:  # the whole of it is in that file
        print(json.dumps({"out": args.out, **({k: len(v) if isinstance(v, list) else v for k, v in result.items()} if isinstance(result, dict) else {"inputs": len(result)})}))
    else:
        print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
