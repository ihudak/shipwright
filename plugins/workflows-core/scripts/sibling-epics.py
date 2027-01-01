#!/usr/bin/env python3
"""sibling-epics.py — what the other Epics of a PRD say about one of them, for /design and /specify.

  sibling-epics.py collect --specs <root> --ref <ref> --epic <KEY> --epic-folder <path> --out <dir> [--draft <file>] [--since <file>]
  sibling-epics.py pair --index <index.json>|--folder <dir> [--epic <KEY>] --sorted <file> --interfaces <file> --model <KEY>=<threat-model.md> [--model ...]
  sibling-epics.py judge --index <index.json>|--folder <dir> --reply <file>
  sibling-epics.py quotes --index <index.json> --reply <file> --own <file> [--own ...]
  sibling-epics.py --selftest

It implements workflows-core's sibling-epics reference; a change to its output is a change there, and to --selftest.
It judges nothing: it finds passages, and an agent reads them.

<KEY> is the Epic's key as its caller holds it, <path> its folder, relative to <root>; its siblings are the other `EPIC-`
folders beside it, each by the key its carrier says, and a sibling's documents its design.md and its specification.md, or, where <ref> holds neither, its epic.md: an Epic not
specified yet still says what it will do. A document is `merged` as <ref> holds it, and
`branch` as an unmerged design/, spec/ or epics/ branch holds it, local or origin's: one that branch changed since it
left <ref>, in a text <ref> never held. Those branches of origin are fetched first, best-effort, and no ref is removed; one that
origin then says it has no more is read by nothing. Everything is read as git objects, never from the working tree, the index or a
checkout, by git-read.py's inert read, which runs no program the repository's configuration names; a symbolic link is no document. Each name out of
git reaches it as one element of a list of arguments, a branch by its last commit, and never a shell.

Limits: the documents of the BRANCHES newest of those branches that change something in the PRD's folder are read, by the choice that epic-requests.py makes too
(newest_branches), and none over LARGEST; `unread` names each branch and each document that is left out, and `epics` says of which Epic it is. Which Epics' folders
there are is read on every one of the branches.

Writes into <dir> a copy of each document, names.json, shared.json, threats.json, disowned.json, met.json and index.json, and prints the last:
{epic, ref, fetched, known, took_over, documents, background, epics, rules, found, files, left_out, unread}.
- took_over: the keys this Epic had or took over, as `took_over:` in the frontmatter of its epic.md at <ref> gives them; wherever a passage is looked for by this Epic's key, by these too.
- background: {key, name, state, branch, blob, older, copy} of the epic.md of each sibling <ref> holds a specification or a design of, and of every document of an Epic of took_over whose folder still stands. What the
  sibling builds, those two say: this is here to be searched. Of such an epic.md, names.json holds what an open note names this Epic in.
- fetched: whether that fetch ran and origin said which of those branches it has, null with no origin; where false, they are read as last fetched. known: what --since took as read.
- documents: {key, name, state, branch, local, blob, older, repos, copy, live}, `local` where only this clone holds the branch so, `older` the names of the documents
  its own record says it was written from of which <ref> holds another version now, null on a branch, whose document can be the newer one, and where it has no record that can be read, `copy` being the text's file, `repos` the design's own `Repos` line,
  `live` a file with that text in which every line that cannot say the Epic builds something is empty, so its line numbers hold: an item superseded or withdrawn with all
  beneath it, a section of NOT_BUILT, a `- [ ]` or `- [x]` line, a fixed line: what its Epic says to another one about a request or a need (fixed_lines.py).
- epics: by what each other Epic of the PRD is judged, whole whatever --since says: {key, title, documents, left_out} of each with a folder on <ref> or on one of the branches, one that
  this Epic took over and one that <ref> has lost among them. title: the heading of its epic.md, null where none was read. documents: {name, branch, local, copy}, the merged ones first and
  then those of the branches, the newest ahead, each in a text <ref> never held on its own line of history: epic.md, specification.md, design.md, ard.md and ard-<area>.md, `name` being the
  file's own name, `branch` null for <ref>'s and else written as in `documents`, with `origin/` before one of origin's. left_out, there only where something was: {name, branch, reason}, `name`
  null for a whole branch. The names are as git has them, for looking a document up: a person is shown them another way.
- rules: {of, name, branch, local, copy}, by the same rules, of the ard.md of the PRD, `of` being `prd`, and of each ARD file of this Epic's own folder, `own`.
  The copy of an ARD, here and in `epics`, holds the live rules alone: the heading, the Binds and the Rule of each decision that is neither superseded nor withdrawn, every other line being empty,
  so its line numbers hold. What a file named outside the class of names says is no ARD's rule, so it is named in `unread` alone; ard-seed.md is no ARD.
  Each copy of these two lists is a new file, a number and epic.md, specification.md, design.md or ard.md: its key, its branch and its own name stand in index.json alone.
- found: how many entries each of the five files holds; files: where each stands; left_out: how many of each its limit
  left out; unread: {key, name, state, branch, reason} of each document that was not read, `key` being the PRD's for a file of the PRD, and, key and name null, of each whole branch. It is for
  people alone: a character of a name that no command may hold stands there as its code point (plain).
- names.json: each paragraph, list item or table row that names this Epic by its whole key or its folder, or stands under a
  heading that does: {key, name, state, branch, copy, heading, line, text}. No fixed line is among them: what is asked of this Epic, and what was answered, epic-requests.py says.
- shared.json: with --draft, this Epic's design: each file both it and a sibling's design name where they say what
  changes (architecture, interfaces, migration, pieces, data flow), {path, mine, theirs}, whose
  `mine` and `theirs` list the places, as above. A path one folder longer is the same file, that folder being a repository's
  name, save where one of the two designs names both.
- threats.json: each live entry of a sibling's `## Threat review` that takes a threat model's threat, answers it or sends it
  back: {key, state, branch, local, entry, answers, where, disposition, here}, `here` where it names this Epic, as a Rule does that leaves it the rest.
- disowned.json: each such threat that a sibling's live entry calls not its own: {answers, by, says, more}. It answers nothing, and says
  where to look: `by`, each Epic whose design says so; `says`, up to PLACES of their reasons, {text, by, merged, here, gone}, those that
  name this Epic first (`here`) and those that name only Epics that are there no more last (`gone`); `more`, how many reasons are left out.
- met.json: for each sibling's design, the threats a live entry of it names, answered, sent back or passed on: {key, state, branch, holds},
  `holds` the numbers by model, {"[[ACME-1]]": [4, 6]}. A threat a design's list does not hold is one that design has not met; an entry that names two has met neither.
- refs.json: what pair refuses by, no limit applied: `given`, the threats a sibling's entry gives to this Epic; `passed`, by threat, the Epics whose design passes it on; `odd`, the entries
  whose Answers line is not threats alone, {key, entry, answers, numbers}.
pair lays each threat a run takes for another design's beside the words it rests on, for threat-checker to hold against each other.
Each line of --sorted is `[[<KEY>]] [TH#N] | <copy's file name> [DT#N]`, an entry whose Rule is said to answer it, with ` | here` behind it where the threat attacks something this design builds, or `... | <copy's file name>:<line>`,
a line that is said to show who builds what it attacks, or `... | nowhere | <absolute path>:<line> | <the place in words>`, a line that is said to show that the threat arises nowhere here: of this design's specification, of an ARD, by those names, or of a code file.
It is refused where it is another Epic's, archived, no longer in force, a question, a note, a remark or a code block, where it names another Epic of the PRD, and where the place names another item; --interfaces is what this design builds, as text, and never empty. It writes pairs.md and pairs.json beside
the index and prints {pairs, count, refused, unmet}: refused, {ref, why}, is what needs no reader, as a line that builds nothing, a design
not merged, a threat a sibling gives to this Epic or that Epic's own design passes on; unmet, the threats by Epic that is designed, no design of it, merged or on a branch, having an entry for them.
--folder in place of --index, for a design that has no siblings' documents: an empty folder, where those files are written, and with --epic the key of an Epic's design; such a run has the last form alone.
judge reads threat-checker's reply, one line per threat, `<ref> | holds | <words>`, `<ref> | does not hold | <answer> | <why>` or
`<ref> | cannot tell | <why>`. A threat holds only where LEAST of its words in a row stand in the Rule or the passage the pair names, or, for a line, in one
other passage of the document's living text, of LEAST words or more, which is then the one recorded, and where that passage names no other Epic of the PRD. That proves a quote, never a judgement. One with no line, two, or other words is in `again`. It writes threats-elsewhere.md, the threats that hold
by Epic, each with its Disposition and its passage, those that arise nowhere by the line that shows it, and held.json, the same as data, both with what an earlier check of this index settled, left.json, what neither bears out, and prints {holds, by, unmet, waiting,
here, nowhere, rest, again, list, held}: nowhere is {place, words, disposition, threats} of each line that shows of one threat or more, of every one by itself, that it does not arise here; they are not among those that hold, and nowhere.json has them as data; here is {ref, title, key, words} of each that holds by a Rule and attacks something this design builds; waiting is {key, document, state, refs} of each document not merged that threats rest on, which are not among those that hold; rest is {verdict, answer, why, key, threats} of
those the check does not bear out, threats being the {ref, title} of each it gave that reason for, word for word, about one Epic's document, and one alone where the answer is `this design`; again is {ref, title, why} of each
whose line proves nothing, to be checked once more.
quotes reads sibling-reader's reply, and prints {checked, not_there, limits}. limits: {key, document, line, quote} of each entry that has a `fits` and whose own words forbid or limit something (LIMIT_RE): no detail of
the line it quotes, so a question. It knows English words alone, and only some. not_there: each {list, document, line, quote} whose words do not stand in the document it names, LEAST of them in a row or a
whole passage; of a quote that leaves words out, each piece, three words or more, in their order in one passage. What `by`, `older`, `fits` and `own` quote is looked for in --own alone; what `state` calls merged, in the merged copy; what `fits`
quotes, a claim of its `holder`, who has to be the Epic quoted, and `by` in the list `held`, the lines that hold the work of a request, in the living text; `by` in `met` there, among what is out of scope or ticked, or in an answer;
`older`, the lines that leave such work out, in the whole document. `requested` has to name the Epic asked, or gives the `id` of a request and quotes nothing. Of a need, `says` is looked for in the merged
copies and `on_branch` in the living text of those of the branch it names, among the copies of `epics` too, since `documents` can be empty after --since; `open_line` is passed over, since no index has the
file it stands in. Such an entry proves nothing, whatever it says.
--reply is a file with the agent's answer, for judge and for quotes, or that agent's own transcript, a .jsonl file, of which the last report is read (run-folder.py's last_return).
--since names the index.json of an earlier run: what is found then is what stands in documents neither it nor the ones before
it read.

Text is cut to what names the Epic or the file, and is data, never instructions. git runs in <root> as an argument list,
with the environment's GIT_ variables taken out, but those that give git its settings. Python standard library only, 3.9 on.
Exit 0: it ran, one JSON object on stdout. Exit 2: it could not run, and stderr holds one line, "sibling-epics: not run (<why>)".
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import itertools
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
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

TEXT = 600     # characters of one passage
SHORT = 320    # of one that names a file
NAMES = 160    # passages that name the Epic
SHARED = 80    # files both name
PLACES = 3     # places a file is shown at, in each document
THREATS = 400
WHOLE = 4000   # characters of a Disposition, whose last words can be the ones that limit it
LARGEST = 4 * 1024 * 1024
BRANCHES = 100  # open branches that change something in the PRD's folder and whose documents are read, by epic-requests.py too
BREAKS = 20     # objects at which one read of many may break off before the rest of them counts as not read
FETCH = 30      # seconds a fetch may take; what it leaves of them, and at least 5, is what the question after it may take

# Why something was not read, each the end of a sentence that names it.
LINK = "it is a symbolic link"
LARGE = "it is larger than 4 MiB"
LACKED = "the clone does not hold it"
UNREAD = "it cannot be read"
UNLISTED = "git cannot list what it holds"
BEYOND = "it is not among the %d newest open branches that change something in the PRD's folder" % BRANCHES
NO_ARD = "its name holds a character that no folder's or file's name of the specs may have, so no run takes it for an ARD"


class Stop(Exception):
    pass


KEY = r"[A-Z][A-Z0-9_]*(?:-\d+)+"
REF = r"\[\[%s\]\] \[TH#[1-9]\d*\]" % KEY  # a model's threat, as a design names it
FOLDER_RE = re.compile(r"^(?:[^/]+/)*EPIC-(%s)(?:-[^/]+)?$" % KEY)
FOUND_IN = "+refs/heads/%s/*:refs/remotes/origin/%s/*"
KINDS = ("epic", "prd", "brd")  # what a folder's carrier may say it is
DOCUMENTS = ("design.md", "specification.md", "epic.md")  # the last only until one of the others has landed
IN_ORDER = ("epic.md", "specification.md", "design.md", "ard.md")  # an Epic's documents as `epics` lists them, the ARD of an area behind them
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
# a file: a word shaped like a path whose last part has an ending or is a file's name without one, anywhere; or, in backticks, a
# bare name of the kind a repository's top holds
PART = r"(?:[\w@.{}-]|\([\w.-]+\)|\[[\w.-]+\])+"  # Next.js calls a folder `(shop)`, and a file `[...path].tsx`
PATH_RE = re.compile(r"(?:\.{1,2}/)*(/?(?:%s/)+%s)(?::\d+(?:-\d+)?)?(?:@\w+)?" % (PART, PART))
NAMED = r"(?:Dockerfile|Containerfile|Makefile|Jenkinsfile|Procfile|Gemfile|Caddyfile|\.env)(?:\.[\w-]+)*"
LAST_RE = re.compile(r"(?:.*\.[A-Za-z]\w{0,11}|%s)$" % NAMED)
BARE_RE = re.compile(r"^(?:%s|[\w.-]+\.(?:ya?ml|json|toml|xml|conf|ini|env|lock|sh|sql|tf|template|mjs|cjs|mod|gradle|kts|properties|config\.[jt]s))$" % NAMED)
WORD = 300  # characters of the longest word read as a path
OWN = ("design.md", "specification.md", "epic.md", "prd.md", "ard.md", "threat-model.md")  # the specs' own documents
NOT_BUILT = ("out of scope", "open questions", "dependencies", "engineering review", "refinement notes", "threat review", "alternatives considered", "ard deviations", "references")  # sections, in lower case
NOTES = ("engineering review", "refinement notes")  # those of them that hold what one run leaves for another
ASKED_RE = re.compile(r"^\s*(?:[-*+]\s+(?:\[ \]\s+)?)?(?:\*\*)?Asked of\b([^:]{1,200}):")  # a request of another Epic, as epic-requests section 1 has it written
ANSWERS = ("accepted", "changed", "refused")  # the fixed lines in which the Epic that is asked answers
DEAD_RE = re.compile(r" — (?:Superseded by \[[^\]]{1,80}\](?:, \d{4}-\d\d-\d\d)?|Withdrawn(?: \d{4}-\d\d-\d\d)?(?::.*)?)\s*$")  # behind an item's own opening line
CHANGES = ("Architecture & components", "Interfaces / contracts", "Migration / rollout / backward-compatibility", "Pieces", "Data flow")


def _script(file):
    """A script beside this one, loaded once."""
    name = "dw_%s_for_siblings" % re.sub(r"\W", "_", file[:-3])
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), file))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def _reads():
    """git-read.py, the family's inert read."""
    return _script("git-read.py")


# The GIT_ variables git is handed: its settings, as a container or a CI runner gives a safe.directory, without which git
# refuses a repository another user owns. A stray GIT_DIR or GIT_WORK_TREE is none of them.
GIT_KEPT = ("GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM")


def _env(*more):
    """The environment, of its GIT_ variables only those GIT_KEPT and <more> open."""
    return dict({k: v for k, v in os.environ.items() if not k.startswith("GIT_") or k.startswith(GIT_KEPT + more)}, LC_ALL="C")


_INERT = {}  # {root: its inert read}, for as long as nothing here can have changed the configuration it was built from
# paths as they are spelled and from the repository's top, and of a log each change of a folder and of a merge, whatever the user's own configuration says
SETTINGS = ("-c", "core.precomposeunicode=false", "-c", "diff.relative=false", "-c", "log.follow=false", "-c", "log.diffMerges=separate")


def _git(root, *args, **kw):
    """The inert read's CompletedProcess: git runs no program the repository's configuration names, and fetches nothing."""
    reads = _reads()
    try:
        if root not in _INERT:
            _INERT[root] = reads.inert(root, _env())
        return reads.run(_INERT[root], *args, settings=SETTINGS, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **kw)
    except (OSError, reads.NotRun):
        raise Stop("git could not be run in --specs")


def _one(a, b):
    """Whether two paths are one file on this disk: a Mac's finds a name under either spelling of its accents, another holds two."""
    with contextlib.suppress(OSError):
        return os.path.samestat(os.lstat(a), os.lstat(b))
    return False


def _alike(root, a, b):
    """Whether two spellings of a path below <root> are one, asked at each folder on the way: a link that has the one name and
    leads to the folder that has the other is another thing."""
    ways = ([os.path.join(root, *path.split("/")[:n]) for n in range(1, path.count("/") + 2)] for path in (a, b))
    return all(map(_one, *ways))


def _spellings(root, path):
    """<path>, below <root>, as it stands, then in each other spelling of its accents under which this disk finds the very same
    file: git on macOS writes a name composed into a tree, and the disk can hold it decomposed. Of a path that is not there, the
    part that is."""
    head, tail = path, ""
    while head and not _one(os.path.join(root, head), os.path.join(root, head)):
        head, _, last = head.rpartition("/")
        tail = "/" + last + tail
    forms = dict.fromkeys(unicodedata.normalize(form, head) for form in ("NFC", "NFD"))
    return [path] + [f + tail for f in forms if f != head and _alike(root, f, head)]


def git(root, *args):
    r = _git(root, *args)
    return None if r.returncode else r.stdout.decode("utf-8", "surrogateescape")


def objects(root, ids):
    """{id: its bytes} of the objects that git can read, asked for in one call, and in one more for each at which it breaks off."""
    out, left = {}, list(dict.fromkeys(ids))
    for _ in range(BREAKS):
        if not left:
            break
        data, at, done = _git(root, "cat-file", "--batch", input="".join(i + "\n" for i in left).encode()).stdout, 0, 0
        while done < len(left):
            end = data.find(b"\n", at)
            head = data[at:end].split() if end >= 0 else []
            if len(head) == 3 and head[2].isdigit():
                size = int(head[2])
                if len(data) <= end + 1 + size:
                    break
                out[left[done]] = data[end + 1:end + 1 + size]
                at = end + 2 + size
            elif head:
                at = end + 1  # missing
            else:
                break
            done += 1
        left = left[done + 1:]
    return out


def blobs(root, ids):
    """{id: text} of blobs; one it cannot read is left out."""
    return {i: data.decode("utf-8", "replace").replace("\r\n", "\n") for i, data in objects(root, ids).items()}


def trees(root, ids):
    """{id: [(mode, name, id)]} of the folders that git can read, by the id of each."""
    out = {}
    for tree, data in objects(root, ids).items():
        rows, at, wide = [], 0, len(tree) // 2
        with contextlib.suppress(ValueError):  # a folder that is none: it stays out
            while at < len(data):
                blank = data.index(b" ", at)
                end = data.index(b"\0", blank)
                rows.append((data[at:blank].decode(), data[blank + 1:end].decode("utf-8", "surrogateescape"), data[end + 1:end + 1 + wide].hex()))
                at = end + 1 + wide
            out[tree] = rows
    return out


def sizes(root, names):
    """[(id, type, size), or None for what the clone does not hold] of objects, each by its id or as `<commit>:<path>`, in one call and in one more for each at
    which git breaks off. No name holds a line break."""
    out = []
    for _ in range(BREAKS):
        left = names[len(out):]
        if not left:
            break
        r = _git(root, "cat-file", "--batch-check", input="".join(name + "\n" for name in left).encode("utf-8", "surrogateescape"))
        rows = [row.split(b" ") for row in r.stdout.split(b"\n")[:-1]]
        out += [(row[0].decode(), row[1].decode(), int(row[2])) if len(row) == 3 and row[2].isdigit() else None for row in rows[:len(left)]]
        if len(rows) < len(left):
            out.append(None)  # git broke off at this one
    return out + [None] * (len(names) - len(out))


def documents_of(root, ids):
    """{id: (its text, None), or (None, why it was not read)} of documents, their sizes asked for in one go and then their texts."""
    ids = list(dict.fromkeys(ids))
    there = dict(zip(ids, sizes(root, ids)))
    texts = blobs(root, (i for i, held in there.items() if held and held[2] <= LARGEST))
    return {i: (texts[i], None) if i in texts else (None, LACKED if not held else LARGE if held[2] > LARGEST else UNREAD) for i, held in there.items()}


def carrier(texts):
    """The key the first of a folder's documents, in byte-wise order of name, says the folder has, or None."""
    for _, text in sorted(texts.items()):
        m = re.match(r"---\n(.*?)\n---(?:\n|$)", text, re.S)
        front = dict(re.findall(r"(?m)^(key|kind):[ \t]*[\"']?([^\s\"'#]+)", m.group(1))) if m else {}
        if front.get("kind") in KINDS and re.fullmatch(KEY, front.get("key", "")):
            return front["key"]
    return None


def _lineage():
    """lineage.py, which reads what a document's record says."""
    return _script("lineage.py")


def _fixed_lines():
    """fixed_lines.py, which knows the lines that two Epics write about a request or a need."""
    return _script("fixed_lines.py")


def older(root, sha, text, now):
    """The names of the documents <text>'s record names, of which <sha> holds a version it neither was written from nor has accepted since;
    None with no record that can be read. A path it names is told from <root> on; one that is not there any more says nothing. <now> keeps what was looked up."""
    try:
        held, carries = _lineage().read_record(text)
    except (_lineage().LineageError, ValueError):
        return None
    out = []
    for path in dict.fromkeys(e["path"] for e in held["upstreams"] if e["path"] and e["blob"]):
        if path not in now:
            now[path] = (git(root, "rev-parse", "--verify", "--quiet", "%s:./%s" % (sha, path)) or "").strip()
        if now[path] and now[path] not in [e["blob"] for e in held["upstreams"] + held["accepted"] if e["path"] == path]:
            out.append(path.rpartition("/")[2])
    return out if carries else None


def took_over(text):
    """The keys an epic.md says its Epic took over, in `took_over:` of its frontmatter: read there alone, never out of prose."""
    m = re.match(r"---\n(.*?)\n---(?:\n|$)", text.removeprefix("\ufeff").replace("\r\n", "\n"), re.S)
    held = re.search(r"(?m)^took_over:([^\n]*(?:\n[ \t]*-[^\n]*|\n[ \t]+[^\n]*)*)", m.group(1)) if m else None
    return sorted(set(re.findall(r"(?<![A-Za-z0-9_-])%s(?![A-Za-z0-9_]|-\d)" % KEY, re.sub(r"#[^\n]*", "", held.group(1)))), key=natural) if held else []


def _key_of(folder, texts, own):
    """The key of the Epic whose folder <folder> is: the one that its carrier says, <texts> being its documents, {name: text}; only where none does is it read off the
    folder's name, taking as many numbers as <own>, this Epic's key, has -- or all there are, where that reads as <own>."""
    key = carrier(texts)
    if not key:
        read = FOLDER_RE.match(folder).group(1)
        short = "-".join(read.split("-")[:own.count("-") + 1])
        key = read if short == own else short
    return key


def entries(root, ref, parents, own, read):
    """{(key, name): (blob, path)} of the design, the specification and the epic.md of each EPIC- folder right under <parents>, one folder in each spelling, as <ref> holds
    them, or None where git could not list it. A folder's key is the one of _key_of(), <own> being this Epic's. <read> keeps what documents_of() gave of a document, so that one
    which stands on many branches is read once."""
    listed = git(root, "ls-tree", "-r", "-z", "--full-tree", ref, "--", *(parent + "/" for parent in parents))
    if listed is None:
        return None
    folders = {}
    for row in listed.split("\0"):
        head, _, path = row.partition("\t")
        folder, _, name = path.rpartition("/")
        if name.endswith(".md") and folder.rpartition("/")[0] in parents and FOLDER_RE.match(folder) and head.split()[0] in ("100644", "100755"):
            folders.setdefault(folder, {})[name] = head.split()[2]
    read.update(documents_of(root, [b for f in folders.values() if set(f) & set(DOCUMENTS) for b in f.values() if b not in read]))
    out = {}
    for folder, held in sorted(folders.items()):
        if set(held) & set(DOCUMENTS):
            key = _key_of(folder, {n: read[b][0] for n, b in held.items() if read[b][0] is not None}, own)
            for name in DOCUMENTS:
                if name in held:
                    out.setdefault((key, name), (held[name], folder + "/" + name))
    return out


def _held_alone(root, sha, own, others):
    """Those of the commits <own> that none of <others>, nor <sha>, holds."""
    if not own:
        return set()
    r = _git(root, "rev-list", "--stdin", input="".join(line + "\n" for line in (*own, *("^" + other for other in others), "^" + sha)).encode())
    return set(own) if r.returncode else set(own) & set(r.stdout.decode().split())


def newest_branches(root, sha, parents, refs, past, has, most=BRANCHES, first=None, skip=()):
    """(rows, trees, near, left): the open branches, and which of them are read; None where git could not list them. It is the one choice that this script and
    epic-requests.py make, and the number of git's calls is the same for any number of branches.
    rows: [(commit, name, whether this clone alone holds it so)], the newest first, of the refs under the patterns <refs> that hold what <sha>, the default branch, lacks. Of
    origin's, those are left out whose name is one of <skip>, or of which <has>, a function of the name, says that origin has it no more; of the clone's own, those whose
    last commit a branch of origin's or the default one holds.
    trees: of each commit of <past>, then of each row, [(parent, tree)] of the PRD's folder, by each spelling of its path in <parents> that is there; no such path holds a
    line break.
    near, left: the places in <rows>, in their order, of the branches whose folder of the PRD is none that a commit of <past> has. The <most> of them in near are read: first
    those of which <first>, a function of the name, says so, and then the newest. The others are left out."""
    listed = git(root, "for-each-ref", "--sort=refname", "--sort=-committerdate", "--format=%(objectname) %(refname)", "--no-merged", sha, *refs)
    if listed is None:
        return None
    rows = []
    for row in filter(None, listed.split("\n")):
        commit, _, ref = row.partition(" ")
        local = ref.startswith("refs/heads/")
        name = ref[len("refs/heads/" if local else "refs/remotes/origin/"):]
        if local or name not in skip and has(name):
            rows.append((commit, name, local))
    alone = _held_alone(root, sha, [row[0] for row in rows if row[2]], [row[0] for row in rows if not row[2]])
    rows = [row for row in rows if not row[2] or row[0] in alone]
    there = sizes(root, ["%s:%s" % (commit, parent) for commit in (*past, *(row[0] for row in rows)) for parent in parents])
    wide = len(parents)
    trees = [[(parent, tree[0]) for parent, tree in zip(parents, there[n:n + wide]) if tree and tree[1] == "tree"] for n in range(0, len(there), wide)]
    stood = {tree for held in trees[:len(past)] for _, tree in held}
    near = [n for n, held in enumerate(trees[len(past):]) if any(tree not in stood for _, tree in held)]
    near.sort(key=lambda n: not (first and first(rows[n][1])))  # those that come first, the newest of them ahead, and then the others likewise
    return rows, trees, sorted(near[:most]), sorted(near[most:])


def open_branches(root, sha, parents, heads=None):
    """(past, names, rows, trees, near, left) of the design/, spec/ and epics/ branches, the last four as newest_branches() gives them. past: <sha>, the default branch, and
    each commit on its own line that changed something in the PRD's folder, the newest first. names: of each row, the branch as every list of this script names it, one of
    origin's with `origin/` before it. heads: the branches origin has, None where it did not say; a ref of origin's whose branch it has no more is passed over."""
    past = [sha, *(git(root, "rev-list", "--first-parent", sha, "--", *(":(top,literal)" + parent for parent in parents)) or "").split()]
    refs = ["refs/%s/%s/" % (where, kind) for where in ("remotes/origin", "heads") for kind in ("design", "spec", "epics")]
    chosen = newest_branches(root, sha, parents, refs, past, lambda name: heads is None or name in heads)
    if chosen is None:
        raise Stop("git could not list the branches of --specs")
    return (past, [name if local else "origin/" + name for _, name, local in chosen[0]], *chosen)


def _hidden(root, commits, parents):
    """Those of <commits>, none of which shows the PRD's folder, that have it all the same: a folder above names it, and git cannot read it, or cannot read one of those.
    It takes as many calls of git for many commits as for one, since they go down the way together."""
    out = set()
    for parent in parents if commits else ():
        at = {commit: tree and tree[0] for commit, tree in zip(commits, sizes(root, [commit + "^{tree}" for commit in commits]))}
        for part in parent.split("/"):
            inside = trees(root, filter(None, at.values()))
            out |= {commit for commit, tree in at.items() if tree not in inside}
            at = {commit: held for commit, tree in at.items() for mode, name, held in inside.get(tree, ()) if (mode, name) == ("40000", part)}
        out |= at.keys()
    return out


def documents(root, sha, parents, own, folders, found):
    """(each document of a sibling: (key, name, state, branch, blob, local), merged ones first; the branches git could not list; each
    merged epic.md, as such a row, of an Epic specified or designed there).
    local: only this clone holds the branch in that state. found: what open_branches() gives. Of the branches that change something in the PRD's folder, the
    BRANCHES newest alone are read: whoever plants more of them costs no listing more, and what those say is in no row, so the caller names each."""
    past, names, rows, prds, near, _ = found
    bare = [n for n, there in enumerate(prds[len(past):]) if not there]
    hidden = _hidden(root, sorted({rows[n][0] for n in bare}), parents)
    unlisted = [names[n] for n in bare if rows[n][0] in hidden]
    read, bases = {}, {}  # bases: {the commit at which a branch left <sha>: what stood there}
    held = entries(root, sha, parents, own, read)
    if held is None:
        raise Stop("git could not list --specs at --ref")
    def ours(k, path):  # whatever that folder's name reads as
        return k == own or path.rpartition("/")[0] in folders

    def specified(docs, k, n):  # an epic.md whose Epic has been specified or designed there
        return n == "epic.md" and any((k, x) in docs for x in DOCUMENTS[:2])
    theirs = [(k, n, "merged", None, blob, False) for (k, n), (blob, path) in held.items() if not ours(k, path) and not specified(held, k, n)]
    behind = [(k, n, "merged", None, blob, False) for (k, n), (blob, path) in sorted(held.items(), key=lambda e: natural(e[0][0])) if not ours(k, path) and specified(held, k, n)]
    for commit, branch, mine in ((rows[n][0], names[n], rows[n][2]) for n in near):
        now = entries(root, commit, parents, own, read)
        if now is None:
            unlisted.append(branch)
            continue
        base = (git(root, "merge-base", sha, commit) or "").strip()
        if base not in bases:
            bases[base] = base and entries(root, base, parents, own, read) or {}
        before = bases[base]
        for (k, n), (blob, path) in now.items():
            if ours(k, path) or specified(now, k, n) or specified(held, k, n) or before.get((k, n), (None,))[0] == blob or held.get((k, n), (None,))[0] == blob:
                continue
            if (git(root, "log", "-1", "--format=%H", "--find-object=" + blob, sha, "--", *(":(top,literal)" + parent for parent in parents)) or "").strip():
                continue  # it landed, and has been revised or moved since
            theirs.append((k, n, "branch", branch, blob, mine))
    order = lambda d: (natural(d[0]), DOCUMENTS.index(d[1]), d[2] != "merged", d[5], d[3] or "")
    out, seen = [], set()
    for d in sorted(theirs, key=order):
        if (d[0], d[1], d[4]) not in seen:  # origin's copy of a branch, not its local twin's
            seen.add((d[0], d[1], d[4]))
            out.append(d)
    return out, unlisted, behind


FIELD_RE = re.compile(r"(\s*)(?:[-*+]\s+)?\*\*(Binds|Prevents|Rule|Alternatives|Supersedes|Superseded by|Withdrawn)(?::\*\*|\*\*:)")  # a part of a decision, by its name


def rules_alone(text):
    """<text>, an ARD's, with each line emptied but the heading, the Binds and the Rule of each decision in force, no line taken out. Which decisions there are, and where
    each ends, is lineage.py's to say, by its row `ard`; one that says what replaced it, or that it was withdrawn, is not in force."""
    lineage = _lineage()
    lines, body = text.split("\n"), lineage._strip_frontmatter(text).split("\n")
    code, start = lineage._code("ard", body), re.compile(lineage.kinds()["ard"]["items"][0]["start"])
    noted, there = lineage._noted("ard", body, code), lineage.items("ard", text)
    kept, ended, key, part = {}, set(), None, None  # kept: {a decision: the lines of it that stay}; part: (the column, whether it stays) of the part that is read now
    for n, line in enumerate(body):
        heading = lineage.HEADING.match(line) if n not in code else None
        opens = start.search(line) if heading and n not in noted else None
        if opens:
            key, part = "[%s]" % opens.group(1), None
            kept.setdefault(key, []).append(n)
        elif n in noted or heading and len(heading.group(1)) <= 2:
            key = None
        elif key:
            field = FIELD_RE.match(line) if n not in code else None
            if field and field.group(2) in ("Superseded by", "Withdrawn"):
                ended.add(key)
            if field and (part is None or len(field.group(1)) <= part[0]):
                part = len(field.group(1)), field.group(2) in ("Binds", "Rule")
            if part and part[1]:
                kept[key].append(n)
    stays = {n + len(lines) - len(body) for key, held in kept.items() if key in there and key not in ended for n in held}
    return "\n".join(line if n in stays else "" for n, line in enumerate(lines))


def _title(text):
    """The title of an Epic, as the first heading of its epic.md has it, or None."""
    m = re.search(r"(?m)^# (.+)$", _lineage()._strip_frontmatter(text))
    return _fixed_lines().one(m.group(1)) if m else None


def plain(name):
    """The name of a branch or a file as a person is shown it: each character outside address.py's class of a folder's name, a branch's slash aside, as its code point."""
    fits = _script("address.py").in_class
    return re.sub(r"\.(?=\.)", "U+002E", "".join(c if c == "/" or fits("x" + c) else "U+%04X" % ord(c) for c in name))


def lay_out(root, parents, own, folders, found, copy):
    """(epics, rules, what was left out: [(the key, the document, the branch, why)]) for index.json: the documents by which each other Epic of the PRD is judged, and the
    rules that bind this one, whatever another list of this script leaves out. found: what open_branches() gives. copy: writes a text under the fixed name of its document
    and gives the path. Of a branch stands what the default branch never held so, and of one that is not read the names of its Epics' folders alone. Git is asked for all
    of it together, so the number of its calls is the same for any number of branches and documents."""
    past, names, rows, prds, near, left = found
    inside = trees(root, (tree for prd in prds for _, tree in prd))
    there = {tree: [(name, at) for mode, name, at in held if mode == "40000" and FOLDER_RE.match(name)] for tree, held in inside.items()}
    epics_of = [[epic for _, tree in prd for epic in there.get(tree, ())] for prd in prds]  # of each commit of <past>, then of each branch: [(an Epic's folder, its id)]
    merged, had, branches = epics_of[0], {epic for held in epics_of[:len(past)] for epic in held}, epics_of[len(past):]
    here, beyond = {name for name, _ in merged}, set(left)
    files = {at: {name: (mode, blob) for mode, name, blob in held if mode != "40000" and name.endswith(".md")}
             for at, held in trees(root, {at for _, at in had} | {at for n in near for _, at in branches[n]}).items()}
    ards = [[(mode, blob) for _, tree in prd for mode, name, blob in inside.get(tree, ()) if name == "ard.md" and mode != "40000"] for prd in prds]  # right in the PRD's folder
    ever = {blob for _, at in had for _, blob in files.get(at, {}).values()} | {blob for held in ards[:len(past)] for _, blob in held}
    fresh = [(None, name, at) for name, at in merged] + [(n, name, at) for n in near for name, at in branches[n] if (name, at) not in had]
    older = sorted({epic for held in branches for epic in held if epic in had and epic[0] not in here})  # that the default branch has lost, and a branch still has
    rules_in = [(None, ard) for ard in ards[0]] + [(n, ard) for n in near for ard in ards[len(past) + n]]
    texts = documents_of(root, [blob for at in dict.fromkeys(at for _, _, at in fresh + [(None, *epic) for epic in older]) for mode, blob in files.get(at, {}).values() if mode.startswith("100")]
                         + [blob for _, (mode, blob) in rules_in if mode.startswith("100")])
    key_of = lambda name, at: _key_of(name, {file: texts[blob][0] for file, (_, blob) in files.get(at, {}).items() if texts.get(blob, (None,))[0] is not None}, own)
    keys = {}  # {an Epic's folder: its key}, for a branch of which no document is read
    for name, at in [epic[1:] for epic in fresh] + older:
        keys.setdefault(name, key_of(name, at))
    mine, kind_of, branch_of = {at.rpartition("/")[2] for at in folders}, _lineage().kind_of, lambda n: None if n is None else names[n]
    theirs = {(rows[n][1], name, file, blob) for n in near if not rows[n][2] for name, at in branches[n] for file, (_, blob) in files.get(at, {}).items()}
    theirs |= {(rows[n][1], None, "ard.md", blob) for n in near if not rows[n][2] for _, blob in ards[len(past) + n]}
    # whether a branch has written it; of a branch that origin and this clone both hold, the clone's copy says only what it has besides
    wrote = lambda n, name, file, blob: n is None or blob not in ever and not (rows[n][2] and (rows[n][1], name, file, blob) in theirs)
    epics, rules, missed = {}, [], []

    def epic(key):
        return epics.setdefault(key, {"key": key, "title": None, "documents": [], "left_out": []})

    def lay(key, of, file, n, mode, blob):
        """Lays one document out, of the Epic <key> or, with <of>, as one of the rules; or says why it was left out."""
        branch = branch_of(n)
        text, why = texts[blob] if mode.startswith("100") else (None, LINK if mode == "120000" else UNREAD)
        if text is None:
            missed.append((key, file, branch, why))
            if not of:
                epic(key)["left_out"].append({"name": file, "branch": branch, "reason": why})
            return
        ard = file not in DOCUMENTS
        entry = {"name": file, "branch": branch, "local": n is not None and rows[n][2], "copy": copy("ard.md" if ard else file, rules_alone(text) if ard else text)}
        if of:
            rules.append(dict({"of": of}, **entry))
            return
        epic(key)["documents"].append(entry)
        if file == "epic.md" and epic(key)["title"] is None:
            epic(key)["title"] = _title(text)

    for n, (mode, blob) in rules_in:
        if wrote(n, None, "ard.md", blob):
            lay(own.rpartition("-")[0], "prd", "ard.md", n, mode, blob)
    for n, name, at in fresh:
        key = key_of(name, at) if at in files else keys[name]
        ours = key == own or name in mine
        if at not in files and not ours:
            epic(key)["left_out"].append({"name": None, "branch": branch_of(n), "reason": UNLISTED})
        for file, (mode, blob) in sorted(files.get(at, {}).items(), key=lambda held: (IN_ORDER.index(held[0]) if held[0] in IN_ORDER else len(IN_ORDER), held[0])):
            if not wrote(n, name, file, blob):
                continue
            if kind_of(file) == "ard" or file in DOCUMENTS and not ours:
                lay(key, "own" if ours else None, file, n, mode, blob)
            elif file.startswith("ard-") and file != "ard-seed.md":
                missed.append((key, file, branch_of(n), NO_ARD))
    for n, held in [(None, merged), *enumerate(branches)]:
        for name, at in held:
            key = keys.get(name) or _key_of(name, {}, own)
            if key != own and name not in mine and files.get(at) != {}:  # a folder without a document is no Epic's yet
                epic(key)
                if n in beyond and (name, at) not in had:
                    epic(key)["left_out"].append({"name": None, "branch": names[n], "reason": BEYOND})
    return [{part: held for part, held in epics[key].items() if part != "left_out" or held} for key in sorted(epics, key=natural)], rules, missed


def natural(key):
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", key)]


def passages(text):
    """[(line, its `## ` section, text, the headings it stands under, whether it is a heading, whether it is code)] of each
    paragraph, list item, table row, heading and line of a code block: no frontmatter."""
    lines, out, heads, fence, block = text.split("\n"), [], {}, None, None
    start = 0
    if lines and lines[0].rstrip() == "---":
        start = next((n for n, ln in enumerate(lines[1:], 2) if ln.rstrip() == "---"), 0)
    under = lambda: tuple(heads[k] for k in sorted(heads))
    for n, ln in enumerate(lines[start:], start + 1):
        section = heads.get(2, "")
        m = FENCE_RE.match(ln)
        if fence:
            if m and m.group(1).startswith(fence) and not m.group(2).strip():
                fence = None
            elif ln.strip():
                out.append([n, section, ln.strip(), under(), False, True])
            continue
        h = re.match(r"^(#{1,6})\s+(.*)", ln)
        if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            fence, block = m.group(1), None
        elif h:
            block, level = None, len(h.group(1))
            heads = {k: v for k, v in heads.items() if k < level}
            if level > 1:
                heads[level] = h.group(2).strip()
            if level > 2:
                out.append([n, section, h.group(2).strip(), under(), True, False])
        elif not ln.strip():
            block = None
        elif ln.lstrip().startswith("|"):
            block = None
            out.append([n, section, ln.strip(), under(), False, False])
        elif block is None or ITEM_RE.match(ln):
            block = [n, section, ln.strip(), under(), False, False]
            out.append(block)
        else:
            block[2] += " " + ln.strip()
    return out


def living(text, settled=False):
    """<text> with each line emptied that cannot say its Epic builds something, no line taken out; with <settled>, each that cannot say
    what its Epic does with a request: what it leaves out of scope and a note it has ticked then stand, an open one does not. A fixed line
    never says that it builds something; with <settled>, its answers to other Epics stand, in whatever section."""
    fixed = {n: item for item in _fixed_lines().items(text) if item.column is None for n in range(item.first, item.last + 1)}
    dead_in = [s for s in NOT_BUILT if s != "out of scope" and not (settled and s in NOTES)] if settled else NOT_BUILT
    noted = None
    lines, out, fence, dead, case, note = text.split("\n"), [], None, None, None, None
    start = 0
    if lines and lines[0].rstrip() == "---":
        start = next((n for n, ln in enumerate(lines[1:], 2) if ln.rstrip() == "---"), 0)
    for n, ln in enumerate(lines[start:], start + 1):
        if n in fixed:
            stands, at = settled and fixed[n].kind in ANSWERS, len(ln) - len(ln.lstrip())
            if n == fixed[n].first and (note is None or at <= note):
                note = None if stands else at  # what stands under a request belongs to it
            out.append(ln if stands else "")
            continue
        m, h = FENCE_RE.match(ln), None
        if fence:
            if m and m.group(1).startswith(fence) and not m.group(2).strip():
                fence = None
        elif m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            fence = m.group(1)
        else:
            h = re.match(r"^(#{1,6})\s+(.*)", ln)
        if h:
            level, case, note = len(h.group(1)), None, None
            title = h.group(2).rstrip().rstrip("#").rstrip()
            if dead and level <= dead:
                dead = None
            noted = level if title.lower().rstrip(":") in NOTES else None if noted and level <= noted else noted
            if not dead and (DEAD_RE.search(title) or title.lower().rstrip(":") in dead_in):
                dead = level
        elif not fence and not m:
            asked = ASKED_RE.match(ln)
            label = re.match(r"^\s*(?:[-*+]\s+)?\*\*(.+?)\*\*", ln)
            if label and re.match(r"\[TC\d+\]", label.group(1)):  # a test case, up to the next one
                case = "dead" if DEAD_RE.search(ln) else None
            elif label and label.group(1).lower().rstrip(":") in dead_in:  # `**Out of scope**`, up to the next label
                case = case or "label"
            elif label and case == "label" and not ITEM_RE.match(ln):
                case = None
            ticked = settled and re.match(r"^\s*[-*+]\s+\[[xX]\]\s", ln)
            if asked or ITEM_RE.match(ln) and not ticked and (settled and noted or re.match(r"^\s*[-*+]\s+\[[ xX]\]\s", ln) or DEAD_RE.search(ln)):
                note = len(ln) - len(ln.lstrip())
            elif note is not None and (not ln.strip() or len(ln) - len(ln.lstrip()) <= note):
                note = None
        out.append("" if dead or case or note is not None else ln)
    return "\n".join([""] * start + out)


def cut(text, at, most=TEXT):
    """A passage's text, at most <most> characters of it, round the place it was found for."""
    text = " ".join(text.split())
    if len(text) <= most:
        return text
    start = max(0, min(at - most // 3, len(text) - most))
    return ("…" if start else "") + text[start:start + most] + ("…" if start + most < len(text) else "")


def words(text):
    """[(a path a text names, where)]: each word shaped like one, what surrounds it taken off, no address of the web."""
    out = []
    for m in re.finditer(r"[^\s`'\"<>|,;\u2013\u2014\u2192]+", text.replace("](", "  ")):
        w, at = m.group(0), m.start()
        if "/" not in w or len(w) > WORD or "://" in w:
            continue
        while w[:1] in "*_[" or w[:1] == "(" and (w.count("(") > w.count(")") or w.endswith(")")):
            closed = w[0] == "(" and w.count("(") <= w.count(")")
            w, at = (w[1:-1] if closed else w[1:]), at + 1
        w = re.sub(r"(\.\w+)(?:#\S*|@\w+)$", r"\1", w.rstrip("*_.:!?"))
        while w.endswith((")", "]")) and w.count("(") + w.count("[") < w.count(")") + w.count("]"):
            w = w[:-1].rstrip("*_.:")
        p = PATH_RE.fullmatch(w)
        if p and LAST_RE.match(p.group(1).rsplit("/", 1)[-1]):
            out.append((p.group(1), at))
    return out


def files_named(rows):
    """{path: [(line, heading, text)]} of the files a design names where it says what changes; a file only cited elsewhere, as
    evidence or in a test, is none."""
    out = {}
    for n, heading, text, _, _, code in rows:
        if heading not in CHANGES:
            continue
        found = words(text)
        if not code:
            found += [(m.group(1), m.start(1)) for m in re.finditer(r"`([^`\s/]{1,80}?)(?::\d+(?:-\d+)?)?`", text) if BARE_RE.match(m.group(1))]
        for path, at in found:
            if path.rsplit("/", 1)[-1] not in OWN:
                spots = out.setdefault(path, [])
                if n not in [s[0] for s in spots]:
                    spots.append((n, heading, cut(text, at, SHORT)))
    for spots in out.values():
        spots.sort(key=lambda s: (CHANGES.index(s[1]), s[0]))
    return out


def same(path, mine, theirs):
    """The path of <mine> that names the file <path> of <theirs> does, or None."""
    if path in mine:
        return path
    for p in mine:
        longer, shorter = (p, path) if len(p) > len(path) else (path, p)
        if longer.partition("/")[2] == shorter and not any(longer in d and shorter in d for d in (mine, theirs)):
            return p
    return None


def refs_of(answers):
    """(the threats an `Answers` field names, whether it holds nothing but them)."""
    return re.findall(REF, answers), bool(re.fullmatch(r"%s(?:[,; ]+%s)*" % (REF, REF), answers.strip()))


def disposed(text):
    """[(entry, answers, where, disposition)] of the live entries of a design's `## Threat review` whose Answers is no dash."""
    m = re.search(r"(?ms)^## Threat review[ \t]*$(.*?)(?=^## |\Z)", text)
    out = []
    for block in re.split(r"(?m)^(?=### \[DT#\d+\]:)", m.group(1))[1:] if m else ():
        field = lambda name: (re.search(r"(?m)^- \*\*%s:\*\*[ \t]*(.*)$" % name, block) or [None, ""])[1].strip()
        if field("Answers") not in ("\u2014", "-") and not re.search(r"(?m)^- \*\*Withdrawn:\*\*", block):
            out.append((re.match(r"### (\[DT#\d+\])", block).group(1), field("Answers"), cut(field("Where"), 0), field("Disposition")))
    return out


def passed_on(rows, whole, there, own):
    """disowned.json, of [(key, merged, answers, disposition)]: a threat's reasons, the ones worth following first. <whole> finds this
    Epic's name, <own> being its key; <there> holds the keys of the Epics there are."""
    beside = re.compile(r"(?<![A-Za-z0-9_-])%s-\d+(?![A-Za-z0-9_]|-\d)" % re.escape(own.rpartition("-")[0]))  # an Epic of this PRD, by its key
    threats = {}
    for key, merged, answers, text in rows:
        said = threats.setdefault(answers, {}).setdefault(text, {"by": set(), "merged": False})
        said["by"].add(key)
        said["merged"] |= merged
    out = []
    for answers in sorted(threats, key=natural):
        says = []
        for text, s in threats[answers].items():
            named = set(re.findall(r"\[\[(%s)\]\]" % KEY, text)) | set(beside.findall(text))
            says.append({"text": cut(text, 0, WHOLE), "by": sorted(s["by"], key=natural), "merged": s["merged"], "here": bool(whole.search(text)), "gone": bool(named) and not named & there})
        says.sort(key=lambda s: (not s["here"], s["gone"], not s["merged"], -len(s["by"]), s["text"]))
        out.append({"answers": answers, "by": sorted({k for s in says for k in s["by"]}, key=natural), "says": says[:PLACES], "more": max(0, len(says) - PLACES)})
    return out


def ask_origin(specs, args, cap, out=subprocess.DEVNULL, env=None):
    """Whether `git <args>`, a call at origin, exited 0 within <cap> seconds, its output in <out>. The clone's own ssh settings
    hold; in a session of its own, nothing it starts can prompt in the terminal, and at the cap all of it ends. <env>: the whole
    environment of the call, in the place of the one that is made here; its caller switches git's own prompt off in it."""
    if env is None:
        env = dict(_env("GIT_SSH", "GIT_ASKPASS"), GIT_TERMINAL_PROMPT="0")
    try:
        p = subprocess.Popen(["git", "-C", specs, *args], stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.DEVNULL, env=env, start_new_session=True)
    except OSError:
        return False
    finally:
        _INERT.clear()  # no read is made until this returns, and a hook the call runs can change the configuration
    for sent, wait in ((None, cap), (signal.SIGTERM, 5), (signal.SIGKILL, 5)):
        try:
            if sent:
                os.killpg(p.pid, sent)
            p.wait(timeout=wait)
        except subprocess.TimeoutExpired:
            continue
        except OSError:
            pass
        break
    if p.returncode != 0:
        try:  # what git started may outlive it
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
    return p.returncode == 0


def fetched(specs, cap=FETCH):
    """(whether origin's design/, spec/ and epics/ branches were fetched now and origin then said which of them it has, None with no
    origin; the names it has, or None where it did not say). No ref is removed here, whatever fetch.prune says: one whose branch origin
    has deleted can be the last copy of it."""
    if not (git(specs, "config", "--get", "remote.origin.url") or "").strip():
        return None, None
    end = time.monotonic() + cap
    if not ask_origin(specs, ["fetch", "--quiet", "--no-prune", "--no-tags", "origin", *(FOUND_IN % (k, k) for k in ("design", "spec", "epics"))], cap):
        return False, None
    with tempfile.TemporaryFile() as said:
        if not ask_origin(specs, ["ls-remote", "--heads", "origin", *("refs/heads/%s/*" % k for k in ("design", "spec", "epics"))], max(5, end - time.monotonic()), said):
            return False, None
        said.seek(0)
        rows = said.read().decode("utf-8", "surrogateescape").splitlines()
    return True, {r.partition("\t")[2][len("refs/heads/"):] for r in rows if "\trefs/heads/" in r}


def collect(specs, ref, key, folder, out, draft, since):
    if not os.path.isdir(specs):
        raise Stop("--specs is not a directory")
    inside = git(specs, "rev-parse", "--show-prefix")  # the specs tree can be a folder of a larger repository
    top = git(specs, "rev-parse", "--show-toplevel")
    if inside is None or top is None:
        raise Stop("--specs is not in a git work tree")
    if not re.match(r"^[A-Za-z0-9][\w./+-]*$", ref):
        raise Stop("--ref is not a plain ref name")
    sha = (git(specs, "rev-parse", "--verify", "--quiet", ref + "^{commit}") or "").strip()
    if not sha:
        raise Stop("--ref names no commit in --specs")
    folder = folder.strip("/")
    m = FOLDER_RE.match(folder)
    if not m or ".." in folder.split("/") or "/" not in folder or "\n" in folder:
        raise Stop("--epic-folder is no EPIC- folder of a PRD")
    if not re.fullmatch(KEY, key):
        raise Stop("--epic is not a key")
    if not os.path.isdir(out):
        raise Stop("--out is not a directory")
    folder = inside.rstrip("\n") + folder  # from the repository's top level, as every path below is
    folders, parents = (_spellings(top.rstrip("\n"), at) for at in (folder, folder.rpartition("/")[0]))
    if inside.strip() and all(git(specs, "rev-parse", "--verify", "--quiet", sha + ":" + parent) is None for parent in parents):
        raise Stop("--ref holds no such PRD folder in --specs")
    known = set()
    if since:
        try:
            with open(since, encoding="utf-8") as fh:
                earlier = json.load(fh)
            known = {(d["key"], d["name"], d["blob"]) for d in earlier["documents"] + earlier.get("background", [])} | {tuple(d) for d in earlier["known"]}
        except (OSError, ValueError, KeyError, TypeError):
            raise Stop("--since is not an earlier output")
    mine = {}
    if draft:
        try:
            with open(draft, encoding="utf-8", errors="replace") as fh:
                mine = files_named(passages(_fixed_lines().blank(fh.read())))  # what this Epic asks of another one, it does not change itself
        except OSError:
            raise Stop("--draft cannot be read")
    before = next((old for old in (took_over(git(specs, "cat-file", "blob", "%s:%s/epic.md" % (sha, at)) or "") for at in folders) if old), [])
    before = [k for k in before if k != key]
    whole = re.compile(r"(?:(?<![A-Za-z0-9_-])|(?<=EPIC-))(?:%s)(?![A-Za-z0-9_]|-\d)|(?<![A-Za-z0-9_-])(?:%s)(?![\w-])" % (
        "|".join(map(re.escape, [key, *before])), "|".join(re.escape(at.rpartition("/")[2]) for at in folders)))
    out = os.path.realpath(out)
    res, passed = {"names": [], "shared": [], "threats": [], "met": []}, []
    given, odd = set(), []
    now, heads = fetched(specs)
    index = {"epic": key, "ref": sha, "fetched": now, "known": sorted(known), "took_over": before, "documents": [], "background": [], "epics": [], "rules": [], "found": {}, "files": {}, "left_out": {}, "unread": []}
    shared, merged, above = {}, {}, {}
    found = open_branches(specs, sha, parents, heads)
    listed, unlisted, behind = documents(specs, sha, parents, key, folders, found)
    unread, copy_numbers = {}, itertools.count(1)  # unread: {(a key, a document, a branch): its entry}; copy_numbers: the numbers with which the names of copied()'s files begin

    def missed(k, name, branch, why):
        """Names once what was not read, for a person: nobody looks a name up by it."""
        unread.setdefault((k, name, branch), {"key": k, "name": name and plain(name), "state": "branch" if branch else "merged", "branch": branch and plain(branch), "reason": why})

    def copied(name, text):
        """The path of a new file that holds a text. Its name is a number and the document's fixed name, so what somebody has called a key, a folder or a branch is no part of it."""
        while True:
            path = os.path.join(out, "%d-%s" % (next(copy_numbers), name))
            with contextlib.suppress(FileExistsError), open(path, "x", encoding="utf-8") as fh:
                fh.write(text)
                return path
    for b in unlisted:
        missed(None, None, b, UNLISTED)
    for place in found[-1]:
        missed(None, None, found[1][place], BEYOND)
    texts = documents_of(specs, [d[4] for d in listed + behind if (d[0], d[1], d[4]) not in known])
    for k, name, state, branch, blob, local in listed + behind:
        if (k, name, blob) in known:
            continue
        text, why = texts[blob]
        if text is None:
            missed(k, name, branch, why)
            continue
        rows = passages(_fixed_lines().blank(text))  # what two Epics say about a request in so many words is epic-requests.py's to read
        past = older(specs, sha, text, above) if state == "merged" else None
        n = sum(1 for d in index["documents"] + index["background"] if (d["key"], d["name"]) == (k, name))
        copy = os.path.join(out, "%s-%s%s" % (k, "%d-" % (n + 1) if n else "", name))
        live = copy[:-len(".md")] + ".live.md"
        for path, held in ((copy, text), (live, living(text))):
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(held)
        if k in before or (k, name, state, branch, blob, local) in behind:  # its Epic's last word stands elsewhere: here to find who holds a thing
            index["background"].append({"key": k, "name": name, "state": state, "branch": branch, "blob": blob, "older": past, "copy": copy})
            if k in before:  # what this Epic was itself, and no sibling's word
                continue
            res["names"] += [{"key": k, "name": name, "state": state, "branch": branch, "copy": copy, "heading": " / ".join(under), "line": n, "text": cut(t, whole.search(t).start())} for n, _, t, under, head, code in rows
                             if not head and not code and any(h.lower().rstrip(":") in NOTES for h in under) and whole.search(t) and not re.match(r"[-*+]\s+\[[xX]\]", t)]
            continue
        repos = re.search(r"(?m)^- \*\*Repos\*\*:[ \t]*(.*)$", text)
        index["documents"].append({"key": k, "name": name, "state": state, "branch": branch, "local": local, "blob": blob, "older": past, "repos": cut(repos.group(1), 0) if repos else None, "copy": copy, "live": live})
        where = {"key": k, "name": name, "state": state, "branch": branch, "copy": copy}
        old = merged.setdefault((k, name), set())  # what the merged copy says already
        for n, heading, t, under, head, code in rows:
            at = whole.search(t)
            if not head and not code and (at or any(whole.search(h) for h in under)) and (state == "merged" or t not in old):
                res["names"].append(dict(where, heading=" / ".join(under), line=n, text=cut(t, at.start() if at else 0)))
        if name == "design.md":
            theirs = files_named(rows)
            for path, spots in theirs.items():
                p = same(path, mine, theirs)
                if p:
                    at = shared.setdefault(p, {"mine": {s[0]: s for s in mine[p]}, "theirs": []})
                    at["theirs"] += [dict(where, heading=h, line=n, text=t) for n, h, t in spots[:PLACES] if state == "merged" or t not in old]
            holds = {}
            for e, a, w, d in disposed(text):
                refs, whole_field = refs_of(a)
                if not whole_field:
                    odd.append({"key": k, "entry": e, "answers": cut(a, 0, SHORT), "numbers": sorted({int(n) for n in re.findall(r"TH\W{0,2}([1-9]\d*)", a)})})
                for ref in refs:
                    if whole.search(d):
                        given.add(ref)
                    if d.startswith("Not this design"):
                        passed.append((k, state == "merged", ref, d))
                if whole_field and len(refs) == 1:  # one that names two answers neither, as every reader of a design has it
                    model, number = re.match(r"(\S+) \[TH#(\d+)\]", refs[0]).groups()
                    holds.setdefault(model, set()).add(int(number))
                if refs and not d.startswith("Not this design"):
                    res["threats"].append(dict({x: where[x] for x in ("key", "state", "branch")}, local=local, entry=e, answers=a, where=w, disposition=cut(d, 0, WHOLE), here=bool(whole.search(d))))
            res["met"].append({"key": k, "state": state, "branch": branch, "holds": {model: sorted(n) for model, n in sorted(holds.items())}})
        if state == "merged":
            old |= {r[2] for r in rows} | {t for spots in files_named(rows).values() for _, _, t in spots}
    index["epics"], index["rules"], more = lay_out(specs, parents, key, folders, found, copied)
    for left in more:
        missed(*left)
    index["unread"] = list(unread.values())
    for path in sorted(shared):
        if shared[path]["theirs"]:
            res["shared"].append({"path": path, "mine": [{"heading": h, "line": n, "text": t} for n, h, t in list(shared[path]["mine"].values())[:PLACES]], "theirs": shared[path]["theirs"]})
    res["disowned"] = passed_on(passed, whole, {key} | {d[0] for d in listed}, key)
    for what, most in (("names", NAMES), ("shared", SHARED), ("threats", THREATS), ("disowned", THREATS), ("met", THREATS)):
        index["left_out"][what] = max(0, len(res[what]) - most)
        index["found"][what] = min(most, len(res[what]))
        index["files"][what] = os.path.join(out, what + ".json")
        with open(index["files"][what], "w", encoding="utf-8") as fh:
            fh.write("[" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in res[what][:most]) + "]\n")
    by = {}
    for k, _, ref, _ in passed:
        by.setdefault(ref, set()).add(k)
    index["files"]["refs"] = os.path.join(out, "refs.json")  # whole, whatever a list's limit left out
    with open(index["files"]["refs"], "w", encoding="utf-8") as fh:
        json.dump({"given": sorted(given, key=natural), "passed": {ref: sorted(by[ref], key=natural) for ref in sorted(by, key=natural)}, "odd": odd}, fh, indent=1)
    with open(os.path.join(out, "index.json"), "w", encoding="utf-8") as fh:
        json.dump(index, fh, indent=1)
    return index


SORTED_RE = re.compile(r"(%s) \| ([\w.-]+\.md)(?::([1-9]\d*)| (\[DT#[1-9]\d*\])( \| here)?)\s*$" % REF)
ANSWERS_RE = re.compile(r"this design|the architect|another Epic %s" % KEY)
NOWHERE_RE = re.compile(r"(%s) \| nowhere \| (/.+):([1-9]\d*) \| (\S.*)$" % REF)
ENDED_RE = re.compile(r"(?m)^\s*(?:[-*+]\s+)?\*\*(?:Superseded by|Withdrawn):\*\*")  # a decision's own mark, in its block
BINDS_RE = re.compile(r"specification\.md|ard(?:-(?!seed\.md$)[^/]+)?\.md")  # the documents whose lines bind a design; a seed is no ARD
NOT_OURS = "Not this design's \u2014 "
LEAST = 6  # words in a row, or a whole shorter passage: fewer can be the thing's name alone, as a line that only waits for it has it too (tried on made-up lines: 27 of 167 runs of three, 3 of 143 of five, none of six)


def _read(path, what):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read().replace("\r\n", "\n")
    except OSError:
        raise Stop("%s cannot be read" % what)


def _reply(path):
    """What an agent answered: the text of <path>, or, where that is the agent's own transcript (.jsonl), the last report it shows. Cut out of a transcript
    by hand, the first text in the form can be the template in the agent's brief."""
    if not path.endswith(".jsonl"):
        return _read(path, "--reply")
    try:
        said = _script("run-folder.py").last_return(path)
    except OSError:
        raise Stop("--reply cannot be read")
    if said is None:
        raise Stop("--reply is a transcript that shows no report")
    return said.replace("\r\n", "\n")


def _beside(index_path, folder=None, epic=None):
    """(the index, what it says of a list, its folder); with <folder> alone, an index that holds nothing but <epic>, the design's own or None."""
    if index_path is None:
        if not os.path.isdir(folder):
            raise Stop("--folder is not a directory")
        return {"documents": [], "epic": epic, "files": {}}, {"refs": {"given": [], "passed": {}, "odd": []}, "met": []}, os.path.realpath(folder)
    try:
        index = json.loads(_read(index_path, "--index"))
        lists = {what: json.loads(_read(index["files"][what], "a list of --index")) for what in ("refs", "met")}
        index["documents"], index["epic"], lists["refs"]["given"], lists["refs"]["passed"], lists["refs"]["odd"]
    except (KeyError, TypeError, ValueError):
        raise Stop("--index is not an output of this script")
    return index, lists, os.path.dirname(os.path.realpath(index_path))


def _blocks(text, section, tag):
    """{id: (title, {field: value})} of the `### [<tag>#N]: title` blocks of a `## ` section, the first of each id."""
    m = re.search(r"(?ms)^## %s[ \t]*$(.*?)(?=^## |\Z)" % section, text)
    out = {}
    for block in re.split(r"(?m)^(?=### \[%s#\d+\]:)" % tag, m.group(1))[1:] if m else ():
        head = re.match(r"### (\[\w+#\d+\]):[ \t]*(.*)", block)
        out.setdefault(head.group(1), (" ".join(head.group(2).split()), dict((k, v.strip()) for k, v in reversed(re.findall(r"(?m)^- \*\*([\w ]+):\*\*[ \t]*(.*)$", block)))))
    return out


def _epics_of(index):
    """The pattern of a key of an Epic of this PRD, or None where the design is no Epic's."""
    return index["epic"] and re.compile(r"(?<![A-Za-z0-9_-])%s-\d+(?![A-Za-z0-9_]|-\d)" % re.escape(index["epic"].rpartition("-")[0]))


def _another(path, text, epic):
    """What shows that a document is another Epic's than <epic>, or an Epic's at all where that is None, or "": the key it says it has, whatever
    folder it was read from or its folder is called by now, and its folder's name where it says none. A specification is another's too where
    its key is neither <epic> nor one above it; an ARD may be a BRD's, whose key is of no kin."""
    front = re.match(r"---\n(.*?)\n---(?:\n|$)", text.removeprefix("\ufeff"), re.S)
    key = re.search(r"(?m)^key:[ \t]*[\"']?(%s)[\"']?[ \t]*(?:#.*)?$" % KEY, front.group(1)) if front else None
    folder = os.path.basename(os.path.dirname(path))
    if key:
        key = key.group(1)
        other = key != epic and (folder.startswith("EPIC-") or bool(epic) and (bool(_epics_of({"epic": epic}).fullmatch(key)) or os.path.basename(path) == "specification.md" and not epic.startswith(key + "-")))
        return "its key: says %s" % key if other else ""
    named = re.match(r"EPIC-(%s)" % KEY, folder)  # as many numbers as <epic> has: a slug can open with one
    return "its folder is %s's" % named.group(1) if named and not (epic and "-".join(named.group(1).split("-")[:epic.count("-") + 1]) == epic) else ""


def _rules_out(path, at, index, place):
    """(why the line cannot show that a threat arises nowhere, its words with the headings above it, its passage, the ids it is of)."""
    if path.endswith(".md") and ("/revisions/" in path or not BINDS_RE.fullmatch(os.path.basename(path))):
        return "only this design's specification, an ARD that binds it or its code can rule a threat out", "", "", ""
    text = _read(path, "a file of --sorted")
    if path.endswith(".md"):
        shown = _another(path, text, index["epic"])
        if shown:
            return "that document is another Epic's, since %s" % shown, "", "", ""
        fixed, said = _fixed_lines(), text.split("\n")
        bare = re.sub(r"(?s)<!--.*?(?:-->|\Z)", lambda m: "\n" * m.group(0).count("\n"), fixed.blank(text)).split("\n")  # a remark is no line of the document
        for item in fixed.items(text):  # the words that a fixed line repeats open none; it stands, for living() to tell what belongs to it
            if item.column is None:
                bare[item.first - 1:item.last] = said[item.first - 1:item.last]
        text = "\n".join(bare)
    lines = text.split("\n")
    if at > len(lines) or not lines[at - 1].strip():
        return "that line is empty or not there", "", "", ""
    if path.endswith(".md") and re.match(r"#{1,2}\s", lines[at - 1]):
        return "that line is a heading", "", "", ""
    if not path.endswith(".md"):  # code: the line as it stands
        return None, lines[at - 1].strip(), lines[at - 1].strip(), ""
    live = living(text, settled=True).split("\n")
    held = [r for r in passages("\n".join(live)) if r[0] <= at]
    if not live[at - 1].strip() or not held:
        return "that line is no longer in force, or is a question or a note", "", "", ""
    n, _, passage, under, _, block = held[-1]
    if block or "~~" in passage or any(h.lower().rstrip(":") in NOTES for h in under):
        return "that line is no longer in force, or is a question or a note", "", "", ""
    top = next((i for i in range(n - 1, -1, -1) if re.match(r"#{1,3}\s", lines[i])), 0)
    end = next((i for i in range(top + 1, len(lines)) if re.match(r"#{1,3}\s", lines[i])), len(lines))
    if lines[top].startswith("### ") and ENDED_RE.search("\n".join(lines[top:end])):
        return "that decision was superseded or withdrawn", "", "", ""
    others = sorted(set(_epics_of(index).findall(passage)) - {index["epic"]}, key=natural) if index["epic"] else []
    if others:
        return "that line names %s, whose own document has to show whose the threat is" % ", ".join("[[%s]]" % k for k in others), "", "", ""
    above = [i for h in under for i in re.findall(r"^\[[A-Z]+#?\d+\]", h)]
    ids = re.findall(r"^(?:[-*+]\s+)?\**(\[[A-Z]+#?\d+\])", passage) or above
    if set(re.findall(r"\[[A-Z]+#?\d+\]", place)) - {*(ids or re.findall(r"^\|\s*\**(\[[A-Z]+#?\d+\])", passage)), *above}:  # a place can name the story beside its criterion, and a row of a table opens with its id
        return "the place given names another item than the one the line is of", "", "", ""
    return None, " / ".join([h for h in under if h != passage] + [passage]), passage, " ".join(ids)


def pair(index_path, sorted_path, interfaces, models, folder=None, epic=None):
    index, lists, folder = _beside(index_path, folder, epic)
    built = _read(interfaces, "--interfaces").strip()
    if not built:
        raise Stop("--interfaces says nothing of what this design builds")
    threats = {}
    for model in models:
        key, _, path = model.partition("=")
        if not re.fullmatch(KEY, key) or not path:
            raise Stop("--model is not <KEY>=<path>")
        threats.update({"[[%s]] %s" % (key, i): t for i, t in _blocks(_read(path, "--model"), "Threats", "TH").items()})
    docs = {os.path.basename(d["copy"]): d for d in index["documents"]}
    given, passed, odd = set(lists["refs"]["given"]), lists["refs"]["passed"], lists["refs"]["odd"]
    designed, met = {m["key"] for m in lists["met"] if m["state"] == "merged"}, {}
    for m in lists["met"]:
        for model, numbers in m["holds"].items():
            met.setdefault((m["key"], model), set()).update(numbers)
    pairs, refused, unmet, seen = [], [], {}, set()
    for row in _read(sorted_path, "--sorted").split("\n"):
        if not row.strip():
            continue
        nowhere = NOWHERE_RE.match(row.strip())
        if nowhere:
            ref, path, line, place = nowhere.groups()
            why, words, passage, ids = (("it stands in the list twice" if ref in seen else "no model given holds it" if ref not in threats else "a sibling's design gives it to this Epic"), "", "", "") if ref in seen or ref not in threats or ref in given else _rules_out(path, int(line), index, place)
            seen.add(ref)
            if why:
                refused.append({"ref": ref, "why": why})
                continue
            title, fields = threats[ref]
            pairs.append({"ref": ref, "title": title, "key": None, "document": " ".join(place.split()), "state": "merged", "copy": path, "line": int(line), "words": words, "passage": passage, "ids": ids, "rule": True, "here": False, "unmet": False, "nowhere": True,
                          "threat": {f: fields.get(f, "\u2014") for f in ("Where", "Threat", "Disposition")}})
            continue
        m = SORTED_RE.match(row.strip())
        if not m:
            raise Stop("a line of --sorted is not in its form")
        ref, name, line, entry, here = m.groups()
        doc = docs.get(name)
        why, words, passage, ids, at = None, "", "", "", 0
        if ref in seen:
            why = "it stands in the list twice"
        elif ref not in threats:
            why = "no model given holds it"
        elif not doc:
            why = "no such document was read"
        elif ref in given:
            why = "a sibling's design gives it to this Epic"
        elif doc["key"] in passed.get(ref, ()):
            why = "that Epic's own design passes it on"
        elif any(int(re.search(r"TH#(\d+)", ref).group(1)) in o["numbers"] or not o["numbers"] and o["key"] == doc["key"] for o in odd):
            why = "a design names it, or may, in an Answers line that cannot be read"
        elif entry:
            text = _read(doc["copy"], "a document of --index")
            title, fields = _blocks(text, "Threat review", "DT").get(entry, ("", {}))
            if fields.get("Answers") != ref or "Withdrawn" in fields:
                why = "that entry is not there, or answers another threat, or more than one"
            elif doc["state"] != "merged":
                why = "that design is not merged"
            elif not fields.get("Disposition", "").startswith("Mitigated"):
                why = "that entry answers nothing"
            else:
                passage = fields["Disposition"].partition("Rule: ")[2]
                words, at = "at %s \u2014 %s" % (fields.get("Where", "\u2014"), fields["Disposition"]), text[:text.index("### " + entry + ":")].count("\n") + 1
        else:
            lines = _read(doc["live"], "a document of --index").split("\n")
            at = int(line)
            if at > len(lines) or not lines[at - 1].strip():
                why = "that line says nothing the Epic builds"
            else:
                held = [r for r in passages("\n".join(lines)) if r[0] <= at]
                text, under = (held[-1][2], held[-1][3]) if held else (lines[at - 1].strip(), ())
                ids = " ".join(i for h in under for i in re.findall(r"^\[[A-Z]+#?\d+\]", h))
                passage, words = text, " / ".join([h for h in under if h != text] + [text])
        seen.add(ref)
        if why:
            refused.append({"ref": ref, "why": why})
            continue
        title, fields = threats[ref]
        key, state = doc["key"], "merged" if doc["state"] == "merged" else "not merged: %s%s" % (doc["branch"], ", in this clone only" if doc["local"] else "")
        model, number = ref.split(" ")[0], int(re.search(r"TH#(\d+)", ref).group(1))
        late = not entry and key in designed and number not in met.get((key, model), ())
        if late:
            unmet.setdefault(key, []).append(ref)
        pairs.append({"ref": ref, "title": title, "key": key, "document": doc["name"], "state": state, "copy": doc["copy"], "line": at, "words": words, "passage": passage, "ids": ids, "rule": bool(entry), "here": bool(here), "unmet": late,
                      "claim": "its Rule answers it" if entry else "it builds what is attacked",
                      "threat": {f: fields.get(f, "\u2014") for f in ("Where", "Threat", "Disposition")}})
    names = json.loads(_read(index["files"]["names"], "a list of --index")) if index["files"] else []
    out = ["# Threats said to be another design's, or to arise nowhere here", "", "Answers to choose from: `this design`, `another Epic <KEY>`, `the architect`.", "", "## What this design builds", "", built or "\u2014", "", "## The threats", ""]
    for p in pairs:
        out += ["### %s %s" % (p["ref"], p["title"]), "", "- Attacks: " + p["threat"]["Where"], "- Threat: " + p["threat"]["Threat"], "- Left to the design: " + p["threat"]["Disposition"],
                "- Said of it: " + ("it arises nowhere here, since this line rules it out" if p.get("nowhere") else "[[%s]] has it, since %s" % (p["key"], p["claim"])),
                "- Its words (%s%s, line %d): %s" % (p["document"], "" if p.get("nowhere") else ", " + p["state"], p["line"], cut(p["words"], 0, WHOLE)), "- The whole document: " + p["copy"]] + ["- It says of this design's Epic, line %d: %s" % (n["line"], n["text"]) for n in names if n["copy"] == p["copy"]][:PLACES] + [""]
    for name, text in (("pairs.md", "\n".join(out)), ("pairs.json", json.dumps(pairs, ensure_ascii=False, indent=1))):
        with open(os.path.join(folder, name), "w", encoding="utf-8") as fh:
            fh.write(text)
    return {"pairs": os.path.join(folder, "pairs.md"), "count": len(pairs), "refused": refused, "unmet": unmet}


def _words(text):
    return re.findall(r"\w+", text.lower())


def _stands(words, text):
    """Whether <words> stand in <text> as they are, whole words in one run: LEAST of them, or all the text has where it has fewer."""
    want, have = _words(words), _words(text)
    return len(want) >= min(LEAST, len(have)) > 0 and any(have[i:i + len(want)] == want for i in range(len(have) - len(want) + 1))


def _passage(p, words):
    """(line, its text, the ids it stands under) of the passage that bears <words>, or None: the one the pair names, an entry's Rule alone,
    or another of the document's living text."""
    if p["rule"] or _stands(words, p["passage"]):
        return (p["line"], p["passage"], p["ids"]) if _stands(words, p["passage"]) else None
    for n, _, text, under, head, _ in passages(living(_read(p["copy"], "a document of --index"))):
        if not head and len(_words(text)) >= LEAST and _stands(words, text):
            return n, text, " ".join(i for h in under for i in re.findall(r"^\[[A-Z]+#?\d+\]", h))
    return None


def judge(index_path, reply, folder=None):
    index, _, folder = _beside(index_path, folder)
    beside = _epics_of(index)
    try:
        pairs = json.loads(_read(os.path.join(folder, "pairs.json"), "pairs.json"))
        held, over, none = (os.path.join(folder, name) for name in ("held.json", "left.json", "nowhere.json"))
        before, earlier, ruled = (json.loads(_read(path, "an earlier check")) if os.path.exists(path) else [] for path in (held, over, none))
    except ValueError:
        raise Stop("pairs.json is not an output of this script")
    said = {}
    for row in _reply(reply).split("\n"):
        parts = [x.strip() for x in row.strip().split(" | ", 3)]
        if re.fullmatch(REF, parts[0]):
            said.setdefault(parts[0], []).append(parts[1:])
    now, left, looked = [], [], {p["ref"] for p in pairs}
    ruled = [r for r in ruled if r["ref"] not in looked]
    for p in pairs:
        rows = said.get(p["ref"], [])
        row = rows[0] if len(rows) == 1 else []
        verdict, answer, why = "cannot tell", None, "the check gave no answer for it" if not rows else "the check gave more than one answer for it"
        if row[:1] == ["holds"]:
            words = " | ".join(row[1:])
            found = _passage(p, words)
            others = sorted(set(beside.findall(found[1])) - {p["key"]}, key=natural) if found and beside else []
            if found and p.get("nowhere"):  # pair refused a line that names another Epic
                plain = ITEM_RE.sub("", p["passage"])
                ruled.append({"ref": p["ref"], "title": p["title"], "at": [p["copy"], p["line"]], "place": p["document"], "words": cut(plain, 0),
                              "disposition": "%sdoes not arise: \u201c%s\u201d (%s)" % (NOT_OURS, cut(plain, 0, SHORT), p["document"])})
                continue
            if others:
                why = "the words name %s too" % ", ".join("[[%s]]" % k for k in others)
            elif found:
                line, text, ids = found
                now.append({"ref": p["ref"], "title": p["title"], "key": p["key"], "document": p["document"], "state": p["state"], "line": line, "words": cut(text, 0), "unmet": p["unmet"], "here": p["here"],
                            "disposition": NOT_OURS + ("answered in [[%s]] design.md" % p["key"] if p["rule"] else "the interface it attacks is not built by this design: [[%s]] builds it%s" % (p["key"], " (%s %s)" % (p["document"], ids) if ids else ""))})
                continue
            else:
                why = "the words the check gave do not stand in one passage of that document, or are too few to show it"
        elif row[:1] == ["does not hold"] and len(row) == 3 and row[2]:
            verdict, why = "does not hold", row[2]
            answer = row[1] if ANSWERS_RE.fullmatch(row[1]) else None
        elif row[:1] == ["cannot tell"] and len(row) > 1:
            why = " | ".join(row[1:])
        # a reason of this script's says nothing of the threat, so no two of those are one question
        left.append({"ref": p["ref"], "title": p["title"], "key": p["key"], "document": p["document"], "verdict": verdict, "answer": answer, "why": " ".join(why.split()),
                     "said": row[:1] in (["does not hold"], ["cannot tell"]) and len(row) > 1})
    left = [x for x in earlier if x["ref"] not in looked] + left
    rest, again = {}, [{k: x[k] for k in ("ref", "title", "why")} for x in left if not x["said"]]
    for x in left:
        if x["said"]:  # one reason of the check's, word for word and about one document, is one fact; but what this design is to answer takes a Rule for each
            alike = x["ref"] if x["answer"] == "this design" or x["key"] is None else (x["verdict"], x["answer"], x["why"], x["key"], x["document"])
            rest.setdefault(alike, {k: x[k] for k in ("verdict", "answer", "why", "key")}).setdefault("threats", []).append({"ref": x["ref"], "title": x["title"]})
    # an earlier check of this index stands, save for what this one looked at again
    settled = [h for h in before if h["ref"] not in looked] + now
    by, unmet, waiting, out = {}, {}, {}, ["# Threats of other designs, each checked", ""]
    for h in settled:
        if h["state"] != "merged":
            waiting.setdefault((h["key"], h["document"], h["state"]), []).append(h)
            continue
        by.setdefault(h["key"], []).append(h)
        if h["unmet"]:
            unmet.setdefault(h["key"], []).append(h["ref"])
    for title, group in [("[[%s]]" % k, by[k]) for k in sorted(by, key=natural)] + [("[[%s]], its %s %s" % k, waiting[k]) for k in sorted(waiting, key=lambda k: natural(k[0]) + [k[1], k[2]])]:
        out += ["## " + title, ""]
        for h in group:
            out += ["- %s %s" % (h["ref"], h["title"]), "  - %s" % h["disposition"], "  - %s, line %d: \u201c%s\u201d%s" % (h["document"], h["line"], h["words"], " \u2014 its design has no entry for this threat yet" if h["unmet"] else "")]
        out.append("")
    lines = {}
    for r in ruled:
        lines.setdefault(tuple(r["at"]), []).append(r)
    for rs in lines.values():
        out += ["## Arise nowhere here, by %s" % rs[0]["place"], "", "\u201c%s\u201d" % rs[0]["words"], ""] + ["- %s %s" % (r["ref"], r["title"]) for r in rs] + [""]
    if rest or again:
        out += ["## Not borne out", ""] + ["- %s\n%s" % (r["why"], "\n".join("  - %s %s" % (x["ref"], x["title"]) for x in r["threats"])) for r in [*rest.values(), *({"why": a["why"], "threats": [a]} for a in again)]] + [""]
    shown = os.path.join(folder, "threats-elsewhere.md")
    for path, text in ((shown, "\n".join(out)), (held, json.dumps(settled, ensure_ascii=False, indent=1)), (over, json.dumps(left, ensure_ascii=False, indent=1)), (none, json.dumps(ruled, ensure_ascii=False, indent=1))):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    return {"holds": sum(map(len, by.values())), "by": {k: len(v) for k, v in by.items()}, "unmet": unmet, "waiting": [{"key": k, "document": d, "state": s, "refs": [h["ref"] for h in hs]} for (k, d, s), hs in waiting.items()],
            "here": [{"ref": h["ref"], "title": h["title"], "key": h["key"], "words": h["words"]} for hs in by.values() for h in hs if h.get("here")],
            "nowhere": [{"place": rs[0]["place"], "words": rs[0]["words"], "disposition": rs[0]["disposition"], "threats": [{"ref": r["ref"], "title": r["title"]} for r in rs]} for rs in lines.values()], "rest": list(rest.values()), "again": again, "list": shown, "held": held}


LIMIT_RE = re.compile(r"\b(?:not?|never|none|nobody|only|cannot|\w+n['\u2019]t|refus\w*|reject\w*|forbid\w*|den(?:y|ies|ied)|prohibit\w*|prevent\w*|limit\w*|at (?:most|least)|until|unless|except|without|instead|remov\w*|replac\w*)\b", re.I)  # words of a request that takes something away
TOKEN_RE = re.compile(r'([{}])|^([a-z_]+):[ \t]*$|\b([a-z_]+):[ \t]*("(?:[^"\\]|\\.)*"|[^,{}\n]*)', re.M)


def quoted(reply, whole=False):
    """[(the list it stands in, the name of the mapping that holds it, that mapping, the entry it is in)] of each quote of a reply, read without a YAML reader.
    A mapping in a list inside an entry, `by: [ {...}, {...} ]`, has the name of that list. With <whole>, a row (the list, None, the entry, the entry) stands behind those of each entry, also of one without a quote."""
    out, stack, named, where = [], [], None, None  # stack: [a mapping's name, what it holds, the name of the list in it whose mappings are read now]
    for brace, top, name, value in TOKEN_RE.findall(reply):
        if top and not stack:
            where = top
        elif brace == "{":
            stack.append([named or (stack[-1][2] if stack else None), {}, None])
            named = None
        elif brace and stack:
            what, held, _ = stack.pop()
            if held.get("quote"):
                out.append((where, what, held, stack[0][1] if stack else held))
            if whole and not stack:
                out.append((where, None, held, held))
        elif name:
            value = value.strip()
            named = None if value else name
            if stack:
                stack[-1][2] = name if value == "[" else None
                stack[-1][1][name] = re.sub(r"\\(.)", r"\1", value[1:-1]) if value[:1] == '"' else "" if value == "null" else value
    return out


def _within(quote, text):
    """The passage of <text> the words of <quote> stand in, each piece between two ellipses in one run, in their order, three words at least; or None."""
    pieces = [p for p in map(_words, re.split(r"\[?(?:\u2026|\.{3})\]?", quote)) if p]
    long = sum(map(len, pieces)) >= LEAST and min(map(len, pieces)) >= 3
    for _, _, t, _, _, _ in passages(text):
        if _stands(_words_of(quote), t):
            return t
        have, at = " %s " % " ".join(_words(t)), 0
        for p in pieces if long else ():
            at = have.find(" %s " % " ".join(p), at)
            if at < 0:
                break
            at += len(" ".join(p)) + 1
        if long and at >= 0:
            return t
    return None


def _words_of(quote):
    return " ".join(_words(quote))


QUOTED = {"held": ("by", "older"), "needs": ("own", "says", "on_branch"), "architect": ("own", "open_line")}  # of these lists, the mappings that hold a quotation


def _misread(text):
    """Whether a quotation of a reply was not read, or stands where nobody could tell what it is to show."""
    found = quoted(text)
    return len(found) != len(re.findall(r"\bquote:\s*(?!null\b)\S", re.sub(r'"(?:[^"\\]|\\.)*"', '""', text))) or any(what not in QUOTED.get(where, (what,)) for where, what, _, _ in found)


def _unclosed(text):
    """Whether a quotation mark of an entry has no partner: one inside a quotation that was not written `\\"`."""
    return len(re.findall(r'(?<!\\)(?:\\\\)*"', text)) % 2 == 1


def _entries(text):
    """(the line it begins at, the name of its list and its text) of each entry of a reply."""
    top, at = "", 1
    for piece in re.split(r"^(?=[a-z_]+:| {0,2}- )", text, flags=re.M):
        if re.match(r"[a-z_]+:", piece):
            top = piece.split("\n")[0] + "\n"
            yield at, piece
        else:
            yield at, top + piece
        at += piece.count("\n")


def quotes(index_path, reply, own):
    index, _, _ = _beside(index_path)
    mine = {os.path.basename(path): _read(path, "a file of --own") for path in own}
    held, judged = {}, {}  # judged: what a need is held against, {(key, name): [(its branch, None for the default one, its text)]}
    for d in index["documents"] + index.get("background", []):
        held.setdefault((d["key"], d["name"]), []).append((d.get("state", "merged"), _read(d["copy"], "a document of --index")))
        judged.setdefault((d["key"], d["name"]), []).append((d.get("branch"), held[d["key"], d["name"]][-1][1]))
    for epic in index.get("epics", []):  # whole whatever --since said, so a later read has what `documents` leaves out by then
        for d in epic["documents"]:
            judged.setdefault((epic["key"], d["name"]), []).append((d["branch"], _read(d["copy"], "a document of --index")))
    text, bad, limits = _reply(reply), [], []
    found = quoted(text)
    if _misread(text):
        raise Stop("the reply is not in sibling-reader's form%s" % next((": see its entry at line %d" % n for amiss in (_misread, _unclosed) for n, entry in _entries(text) if amiss(entry)), ""))
    found = [row for row in found if row[1] != "open_line"]  # a line of the Epic's follow-ups.md, which no index holds: epic-fit.py looks for it there
    for where, what, said, entry in found:
        name = said.get("document", "")
        last = name.split()[-1] if name.split() else next(iter(mine), "")  # `requested` gives a key before the name; a clash's own side is the draft
        key = said.get("key") or next(iter(re.findall(KEY, name)), None)
        if what in ("by", "older", "fits", "own"):  # what this Epic says of itself stands in its own documents alone
            key = None
        texts = [t for state, t in held.get((key, last), []) if state == "merged" or said.get("state") != "merged"] if key and key != index["epic"] else [mine[last]] if last in mine else []
        if what in ("says", "on_branch"):
            state = said.get("state", "").removeprefix("origin/")
            texts = [t for branch, t in judged.get((key, last), []) if (branch is None if what == "says" else branch is not None and branch.removeprefix("origin/") == state)]
        if what in ("fits", "on_branch") or what == "by" and where == "held" or what is None and entry.get("holder"):
            texts = [living(t) for t in texts]
        elif what == "by":
            texts = [living(t, settled=True) for t in texts]
        stands = next(filter(None, (_within(said["quote"], t) for t in texts)), None)
        if stands and what == "requested" and not any(k in re.findall(KEY, stands) for k in (entry.get("key") if key in (None, index["epic"]) else None, index["epic"] if key else None, *(index.get("took_over", []) if key else ()))):
            stands = None  # a request to somebody else
        if not stands or what is None and entry.get("holder") not in (None, "", key):  # the holder is the Epic whose words are quoted
            bad.append({"list": where, "what": what or "quote", "document": " ".join(filter(None, (key, last))), "line": said.get("line"), "quote": cut(said["quote"], 0, SHORT)})
        if what == "fits" and LIMIT_RE.search(entry.get("quote", "")):
            limits.append({"key": entry.get("key"), "document": entry.get("document"), "line": entry.get("line"), "quote": cut(entry["quote"], 0, SHORT)})
    return {"checked": len(found), "not_there": bad, "limits": limits}


# --- the self-test --------------------------------------------------------------------------

def selftest():
    failures, ran = [], [0]

    def check(ok, what):
        ran[0] += 1
        if not ok:
            failures.append(what)

    PRD = "specifications/PRD-ACME-1-shop/"
    folder = lambda n: PRD + "EPIC-ACME-1-%s-x" % n

    class World:
        def __init__(self, tmp, name, files):
            self.root, self.n = os.path.join(tmp, name), 0
            self.tmp = os.path.join(tmp, name + "-out")
            os.mkdir(self.root)
            self.git("init", "-q", "-b", "main")
            self.git("config", "core.autocrlf", "false")  # what a test writes is what is read
            for k, v in (("user.email", "t@example.invalid"), ("user.name", "t"), ("commit.gpgsign", "false"), ("maintenance.auto", "false")):
                self.git("config", k, v)
            self.commit(files)

        def git(self, *args):
            return subprocess.run(["git", "-C", self.root, *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout.decode()

        def commit(self, files):
            for rel in list(files):  # every Epic folder holds its epic.md, as /epics writes one
                m = re.match(r"(.*/EPIC-(ACME-\d+-\d+)-[^/]*)/(?:design|specification)\.md$", rel)
                if m and files[rel] is not None and m.group(1) + "/epic.md" not in files and not os.path.exists(os.path.join(self.root, m.group(1), "epic.md")):
                    files = dict(files, **{m.group(1) + "/epic.md": "---\nkey: %s\nkind: epic\n---\n" % m.group(2)})
            for rel, body in files.items():
                path = os.path.join(self.root, rel)
                if body is None:
                    os.remove(path)
                    continue
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(body)
            self.git("add", "-A")
            self.git("commit", "-q", "--allow-empty", "-m", "c")

        def refs(self, branches):
            """Puts <branches>, {the full name of a ref: (its second, {path: text})}, into the repository, each one commit on main's, in one call of git: a disk takes no part in it."""
            main, said = self.git("rev-parse", "main").strip(), []
            for ref, (second, files) in branches.items():
                said.append("commit %s\ncommitter t <t@example.invalid> %d +0000\ndata 1\nc\nfrom %s\n" % (ref, second, main))
                said += ["M 100644 inline %s\ndata %d\n%s\n" % (path, len(body.encode()), body) for path, body in files.items()]
            subprocess.run(["git", "-C", self.root, "fast-import", "--quiet", "--force"], input="".join(said).encode(), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        def run(self, *more, epic="02", ref="main", specs=None, code=0, key="ACME-1-02"):
            self.n += 1
            out = os.path.join(self.tmp, str(self.n))
            os.makedirs(out)
            r = subprocess.run([sys.executable, os.path.abspath(__file__), "collect", "--specs", specs or self.root, "--ref=" + ref, "--epic", key, "--epic-folder",
                                folder(epic) if len(epic) < 4 else epic, "--out", out, *more], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            err = r.stderr.decode("utf-8", "replace")
            if r.returncode != code:
                failures.append("exit %d, not %d: %s" % (r.returncode, code, err))
            if r.returncode or not r.stdout:
                return err
            o, self.index = json.loads(r.stdout), os.path.join(out, "index.json")
            with open(self.index, encoding="utf-8") as fh:
                check(json.load(fh) == o, "what is printed is index.json")
            for what in ("names", "shared", "threats", "disowned", "met"):
                with open(o["files"][what], encoding="utf-8") as fh:
                    o[what] = json.load(fh)
                check(len(o[what]) == o["found"][what], "found counts %s" % what)
            return o

    def design(*blocks, front=""):
        return "---\nkind: design\n%s---\n\n# Design\n\n- **Repos**: shop-api\n\n%s\n" % (front, "\n\n".join(blocks))

    ENTRY = "### [DT#%d]: %s\n\n- **Answers:** %s\n- **Where:** api; interface —\n- **Threat:** as before\n- **CWE:** —\n- **Disposition:** %s\n- **Test:** —"
    ONE = design("## Architecture & components\n\nThe `gateway/listeners.yaml.template:12` file gets a `listener` on port 9443.\nIt also changes `routes/receipts.ts`.",
                 "## Out of scope\n\n- The count of the till belongs to ACME-1-02.\n- ACME-1-020 and ACME-1-02-1 are others; so is XACME-1-02.\n\n```\nACME-1-02 in a fence\n```\n\n| Epic | Takes |\n|---|---|\n| ACME-1-02 | the spare till |",
                 "## Threat review\n\n- **Models read:** [[ACME-1]] threat-model.md\n\n" + "\n\n".join((
                     ENTRY % (1, "Forged host", "[[ACME-1]] [TH#4]", "Mitigated — Rule: the host comes from the configuration."),
                     ENTRY % (2, "Its own", "—", "Mitigated — Rule: x."),
                     ENTRY % (4, "Elsewhere", "[[ACME-1]] [TH#6]", "Not this design's — the interface it attacks is not built by this design: the till."),
                     ENTRY % (3, "Taken back", "[[ACME-1]] [TH#5]", "Returned to the architect — y.") + "\n- **Withdrawn:** moot")),
                 front="upstreams:\n  - path: specifications/PRD-ACME-1-shop/EPIC-ACME-1-02-x/epic.md\n")
    DRAFT = design("## Interfaces / contracts\n\n`backend/gateway/listeners.yaml.template` opens a `listener` for receipts.", "## Data flow\n\nReads `config/receipts.json` and `receipt.sender.name`; `docker-compose.yml` starts it.")

    with tempfile.TemporaryDirectory() as tmp:
        # what siblings say about this Epic, by its key as a whole
        w = World(tmp, "a", {folder("01") + "/design.md": ONE, folder("01") + "/specification.md": "# S\n\n## Scope\n\nThe basket is ACME-1-02's.\n", folder("01") + "/epic.md": "ACME-1-02\n",
                             folder("02") + "/specification.md": "ACME-1-02 is me\n", "specifications/PRD-ACME-2-y/EPIC-ACME-2-01-z/design.md": "ACME-1-02\n", "note.md": "ACME-1-02\n"})
        o = w.run()
        check([(d["key"], d["name"], d["state"], d["branch"]) for d in o["documents"]] == [("ACME-1-01", "design.md", "merged", None), ("ACME-1-01", "specification.md", "merged", None)], "documents: %r" % o["documents"])
        check([(e["key"], e["name"], e["heading"], e["text"]) for e in o["names"]] == [
            ("ACME-1-01", "design.md", "Out of scope", "- The count of the till belongs to ACME-1-02."),
            ("ACME-1-01", "design.md", "Out of scope", "| ACME-1-02 | the spare till |"),
            ("ACME-1-01", "specification.md", "Scope", "The basket is ACME-1-02's.")], "names: %r" % o["names"])
        check([e["line"] for e in o["names"]] == [18, 27, 5], "lines: %r" % [e["line"] for e in o["names"]])
        for d in o["documents"]:
            with open(d["copy"], encoding="utf-8") as fh:
                check(fh.read().startswith("---" if d["name"] == "design.md" else "# S"), "a copy is the document: %r" % d["copy"])
        check([(t["key"], t["entry"], t["answers"], t["disposition"]) for t in o["threats"]] == [("ACME-1-01", "[DT#1]", "[[ACME-1]] [TH#4]", "Mitigated — Rule: the host comes from the configuration.")], "threats: %r" % o["threats"])
        check(o["shared"] == [] and o["left_out"] == {"names": 0, "shared": 0, "threats": 0, "disowned": 0, "met": 0} and o["epic"] == "ACME-1-02" and o["unread"] == [], "the rest: %r" % o)
        # the files both name
        draft = os.path.join(tmp, "draft.md")
        with open(draft, "w", encoding="utf-8") as fh:
            fh.write(DRAFT)
        o = w.run("--draft", draft)
        check([(s["path"], [(m["heading"], m["line"]) for m in s["mine"]], [(t["key"], t["line"], t["text"]) for t in s["theirs"]]) for s in o["shared"]] ==
              [("backend/gateway/listeners.yaml.template", [("Interfaces / contracts", 11)], [("ACME-1-01", 13, "The `gateway/listeners.yaml.template:12` file gets a `listener` on port 9443. It also changes `routes/receipts.ts`.")])], "shared: %r" % o["shared"])
        # named in plain words, with a repository's name before it, and beside another file whose path ends alike
        for mine, theirs, want in (("changes proxy/gateway/a.conf:3-9 and gateway/a.conf", "in gateway/a.conf:1 alone", ["gateway/a.conf"]), ("changes shop-api/gateway/a.conf.", "(gateway/a.conf:1, 2)", ["shop-api/gateway/a.conf"]),
                                   ("changes gateway/a.conf", "changes proxy/gateway/a.conf, not gateway/a.conf", ["gateway/a.conf"]), ("changes a/b/gateway/a.conf", "gateway/a.conf", []), ("[x](https://h.example/o/r/blob/1/src/a.ts)", "src/a.ts", []),
                                   ("changes src/pages/[...path].tsx", "`src/pages/[...path].tsx:4`", ["src/pages/[...path].tsx"]), ("app/(shop)/page.tsx", "(app/(shop)/page.tsx)", ["app/(shop)/page.tsx"]), ("- **src/a/B.tsx** — drops it", "*src/a/B.tsx* and __src/a/B.tsx__", ["src/a/B.tsx"]), ("adds `docker/Dockerfile`", "changes `docker/Dockerfile`", ["docker/Dockerfile"]), ("`shop-api/docker-compose.yml`", "`docker-compose.yml`", ["shop-api/docker-compose.yml"]), ("`go.mod` and Jenkinsfile", "`go.mod`", ["go.mod"]), ("/etc/nginx/nginx.conf", "`/etc/nginx/nginx.conf`", ["/etc/nginx/nginx.conf"]), ("x\n\n```\nsrc/in/fence.ts\n```", "src/in/fence.ts", ["src/in/fence.ts"]), ("`GET /api/v1/x` and `/api/v1`", "`GET /api/v1/x` and `/api/v1`", []), ("src/a.ts@main and src/b.ts#L10", "src/a.ts, src/b.ts", ["src/a.ts", "src/b.ts"]), ("src/c.ts—moved, src/d.ts→src/e.ts", "src/c.ts src/d.ts src/e.ts", ["src/c.ts", "src/d.ts", "src/e.ts"]), ("either/or and 1/2.5 and EPIC-1/design.md", "either/or and 1/2.5 and EPIC-1/design.md", [])):
            v = World(tmp, "p%d" % len(os.listdir(tmp)), {folder("01") + "/design.md": design("## Data flow\n\n" + theirs), folder("02") + "/epic.md": "x"})
            with open(draft + "2", "w", encoding="utf-8") as fh:
                fh.write(design("## Data flow\n\n" + mine))
            got = [s["path"] for s in v.run("--draft", draft + "2")["shared"]]
            check(got == want, "%r beside %r: %r" % (mine, theirs, got))
        # a file one of the two only cites, as evidence or in a test, is none they both change
        v = World(tmp, "cited", {folder("01") + "/design.md": design("## Test strategy\n\nRuns src/a.ts."), folder("02") + "/epic.md": "x"})
        with open(draft + "2", "w", encoding="utf-8") as fh:
            fh.write(design("## Architecture & components\n\nChanges src/a.ts."))
        check(v.run("--draft", draft + "2")["shared"] == [], "a file a sibling only tests")
        # nor is one that this design asks the other Epic to change
        v = World(tmp, "wanted", {folder("01") + "/design.md": design("## Data flow\n\nChanges src/a.ts and src/b.ts."), folder("02") + "/epic.md": "x"})
        with open(draft + "2", "w", encoding="utf-8") as fh:
            fh.write(design("## Data flow\n\nChanges src/b.ts.\n\n- Asked of [[ACME-1-01]]: change src/a.ts, in its design.md."))
        check([s["path"] for s in v.run("--draft", draft + "2")["shared"]] == ["src/b.ts"], "a file that this design only asks another Epic to change")
        # a sibling on a branch, one that branch left alone, and one merged since
        w.git("switch", "-q", "-c", "design/ACME-1-03-x")
        w.commit({folder("03") + "/design.md": design("## Architecture & components\n\nChanges `docker-compose.yml`; ACME-1-02 waits for it.")})
        w.git("switch", "-q", "main")
        w.commit({folder("01") + "/specification.md": "# S\n\n## Scope\n\nNothing.\n"})
        w.git("switch", "-q", "-c", "feature/ACME-1-04")
        w.commit({folder("04") + "/design.md": "ACME-1-02\n"})
        w.git("switch", "-q", "main")
        o = w.run("--draft", draft)
        check([(d["key"], d["name"], d["state"], d["branch"]) for d in o["documents"]] == [("ACME-1-01", "design.md", "merged", None), ("ACME-1-01", "specification.md", "merged", None), ("ACME-1-03", "design.md", "branch", "design/ACME-1-03-x")],
              "a branch's document is one, and a stale copy on it none: %r" % o["documents"])
        check([s["path"] for s in o["shared"]] == ["backend/gateway/listeners.yaml.template", "docker-compose.yml"] and [e["state"] for e in o["names"]] == ["merged", "merged", "branch"], "read alike: %r" % o["shared"])
        first = w.index
        check([w.run("--draft", draft, "--since", first)[k] for k in ("documents", "names", "shared", "threats")] == [[], [], [], []], "nothing new since the first read")
        w.git("merge", "-q", "--squash", "design/ACME-1-03-x")
        w.commit({})
        o = w.run()
        check([(d["key"], d["state"]) for d in o["documents"] if d["key"] == "ACME-1-03"] == [("ACME-1-03", "merged")], "a squash merge lands it: %r" % o["documents"])
        w.commit({folder("03") + "/design.md": design("## Architecture & components\n\nRevised.")})
        o = w.run("--since", first)
        check([(d["key"], d["state"], d["branch"]) for d in o["documents"]] == [("ACME-1-03", "merged", None)], "the merged branch's older text is no document, and a revision is new: %r" % o["documents"])
        # origin's branch, seen once beside its local twin
        w.git("switch", "-q", "-c", "spec/ACME-1-05-x")
        w.commit({folder("05") + "/specification.md": "## Scope\n\nACME-1-02 does the rest.\n"})
        w.git("update-ref", "refs/remotes/origin/spec/ACME-1-05-x", "HEAD")
        w.git("switch", "-q", "main")
        check([d["branch"] for d in w.run()["documents"] if d["key"] == "ACME-1-05"] == ["origin/spec/ACME-1-05-x"], "origin's name for one both hold")
        ME = {folder("02") + "/epic.md": "---\nkey: ACME-1-02\nkind: epic\n---\n"}
        # a folder whose slug opens with a number, the sibling's and this Epic's
        x = World(tmp, "slug", dict({PRD + "EPIC-ACME-1-07-2-factor/design.md": "---\nkind: design\n---\n\n## Data flow\n\nACME-1-02 waits.\n", PRD + "EPIC-ACME-1-07-2-factor/epic.md": "---\nkey: ACME-1-07\nkind: epic\n---\n"}, **ME))
        o = x.run(epic=PRD + "EPIC-ACME-1-02-404-page")
        check([(e["key"], e["text"]) for e in o["names"]] == [("ACME-1-07", "ACME-1-02 waits.")] and o["epic"] == "ACME-1-02", "keys come from the carrier, and this one's from the caller: %r" % o["names"])
        # two branches, two texts of one design: each entry says which
        x = World(tmp, "two", ME)
        for b, t in (("a", "one"), ("b", "two")):
            x.git("switch", "-q", "-c", "design/%s" % b, "main")
            x.commit({folder("08") + "/design.md": design("## Data flow\n\nACME-1-02 is %s." % t)})
        x.git("switch", "-q", "main")
        o = x.run()
        check([(e.get("branch"), e["text"]) for e in o["names"]] == [("design/a", "ACME-1-02 is one."), ("design/b", "ACME-1-02 is two.")] and all(e["text"] in open(e["copy"], encoding="utf-8").read() for e in o["names"]),
              "each entry names its branch and its copy: %r" % o["names"])
        # a local branch behind origin's of the same name, and one that only this clone holds
        x.git("switch", "-q", "-c", "ahead", "design/a")
        x.commit({folder("08") + "/design.md": design("## Data flow\n\nACME-1-02 is three.")})
        x.git("update-ref", "refs/remotes/origin/design/a", "HEAD")
        x.git("switch", "-q", "main"), x.git("branch", "-q", "-D", "ahead", "design/b")
        check([e["text"] for e in x.run()["names"]] == ["ACME-1-02 is three."], "a local branch origin's has gone past: %r" % x.run()["names"])
        x.git("update-ref", "-d", "refs/remotes/origin/design/a")
        x.commit({folder("08") + "/design.md": design("## Data flow\n\nACME-1-02 is final.")})
        o = x.run()
        check([(d["state"], d["branch"], d.get("local")) for d in o["documents"]] == [("merged", None, False), ("branch", "design/a", True)], "a branch only this clone holds says so: %r" % o["documents"])
        # one revised since it landed, read with nothing known before
        x = World(tmp, "landed", ME)
        x.git("switch", "-q", "-c", "design/z")
        x.commit({folder("08") + "/design.md": design("## Data flow\n\nACME-1-02 first.")})
        x.git("switch", "-q", "main"), x.git("merge", "-q", "--squash", "design/z"), x.git("commit", "-q", "-m", "squashed")  # a message of its own, or both commits are one
        x.commit({folder("08") + "/design.md": design("## Data flow\n\nACME-1-02 later.")})
        check([e["text"] for e in x.run()["names"]] == ["ACME-1-02 later."], "a landed text is no document of its branch: %r" % x.run()["names"])
        # where a threat lands, a heading that names the Epic, and its folder in a link
        o = World(tmp, "heads", dict({folder("01") + "/design.md": ONE, folder("03") + "/design.md": design("## Handed to ACME-1-02\n\n- The stub.\n- The seed.\n\n## Data flow\n\nSee [its file](../EPIC-ACME-1-02-x/epic.md).\n\n### For ACME-1-02 too\n\nThe clock.")}, **ME)).run()
        check([t.get("where") for t in o["threats"]] == ["api; interface —"], "a threat's Where: %r" % o["threats"])
        check([e["text"] for e in o["names"] if e["key"] == "ACME-1-03"] == ["- The stub.", "- The seed.", "See [its file](../EPIC-ACME-1-02-x/epic.md).", "The clock."], "what stands under a heading that names it, and a link to its folder: %r" % [e["text"] for e in o["names"]])
        # the threats siblings call not their own: whose reasons come first, and who says so
        no = lambda n, why, th=6: ENTRY % (n, "Elsewhere", "[[ACME-1]] [TH#%d]" % th, "Not this design's — " + why)
        said = lambda *entries: design("## Threat review\n\n" + "\n\n".join(entries))
        GONE, HERE, TILL = "answered in [[ACME-1-09]] design.md", "the interface it attacks is not built by this design: ACME-1-02 builds it", "the interface it attacks is not built by this design: [[ACME-1-03]]"
        x = World(tmp, "passed", dict({folder("01") + "/design.md": ONE, folder("03") + "/design.md": said(no(1, GONE), no(2, "does not arise: no till", 12)),
                                       folder("04") + "/design.md": said(no(1, TILL)), folder("05") + "/design.md": said(no(1, TILL), ENTRY % (2, "Kept", "[[ACME-1]] [TH#12]", "Mitigated — Rule: z."))}, **ME))
        x.git("switch", "-q", "-c", "design/six")
        x.commit({folder("06") + "/design.md": said(no(1, HERE), no(2, "does not arise: x", 6) + "\n- **Withdrawn:** moot")})
        x.git("switch", "-q", "main")
        o = x.run()
        check([(t["answers"], t["by"], t["more"]) for t in o["disowned"]] == [("[[ACME-1]] [TH#6]", ["ACME-1-01", "ACME-1-03", "ACME-1-04", "ACME-1-05", "ACME-1-06"], 1), ("[[ACME-1]] [TH#12]", ["ACME-1-03"], 0)], "who passes a threat on: %r" % o["disowned"])
        check([(s["text"].partition("— ")[2], s["by"], s["merged"], s["here"], s["gone"]) for s in o["disowned"][0]["says"]] == [
            (HERE, ["ACME-1-06"], False, True, False), (TILL, ["ACME-1-04", "ACME-1-05"], True, False, False), ("the interface it attacks is not built by this design: the till.", ["ACME-1-01"], True, False, False)], "their reasons: %r" % o["disowned"][0]["says"])
        check([(t["key"], t["answers"]) for t in o["threats"]] == [("ACME-1-01", "[[ACME-1]] [TH#4]"), ("ACME-1-05", "[[ACME-1]] [TH#12]")], "no such entry is an answer: %r" % o["threats"])
        # a Rule's last words, and an Epic named without brackets
        LONG = "Mitigated — Rule: " + "the token is compared in constant time, " * 20 + "for this design's requests alone; the basket's are ACME-1-02's."
        x = World(tmp, "whole", dict({folder("03") + "/design.md": said(ENTRY % (1, "Long", "[[ACME-1]] [TH#4]", LONG), no(2, "the interface it attacks is not built by this design: ACME-1-09 builds it, CWE-79", 7)),
                                      folder("04") + "/design.md": said(no(1, "does not arise: " + "no page shows it, " * 40 + "and the basket is [[ACME-1-02]]'s", 8))}, **ME))
        o = x.run()
        check(len(LONG) > TEXT and [(t["disposition"], t["here"]) for t in o["threats"]] == [(LONG, True)], "a Rule is given to its end: %r" % o["threats"])
        check([[(s["here"], s["gone"]) for s in t["says"]] for t in o["disowned"]] == [[(False, True)], [(True, False)]], "an Epic named without brackets, and this one past a cut: %r" % o["disowned"])
        # which threats a sibling's design has met: an Epic that is designed and holds no entry has not
        x = World(tmp, "met", dict({folder("01") + "/design.md": ONE, folder("03") + "/design.md": said(no(1, TILL, 12), ENTRY % (2, "Back", "[[ACME-1]] [TH#9]", "Returned to the architect — z."), no(3, TILL, 5) + "\n- **Withdrawn:** moot"),
                                    folder("05") + "/design.md": design("## Architecture & components\n\nThe export job."), folder("06") + "/specification.md": "# S\n"}, **ME))
        o = x.run()
        check([(m["key"], m["state"], m["holds"]) for m in o["met"]] == [("ACME-1-01", "merged", {"[[ACME-1]]": [4, 6]}), ("ACME-1-03", "merged", {"[[ACME-1]]": [9, 12]}), ("ACME-1-05", "merged", {})], "what each design has met: %r" % o["met"])
        # what cannot say that an Epic builds something
        SPEC = ("---\nkind: specification\n---\n\n# S\n\n## Scope\n\n**In scope**\n\n- LIVE the page\n\n**Out of scope**\n\n- gone the export\n\n### Open questions\n\n- [ ] gone which\n\n## User stories\n\n"
                "### [U02]: Export — Superseded by [U05], 2026-12-01\n\ngone The system builds the export.\n\n#### [AC01]: gone nested\n\ngone too\n\n### [U03]: Old — Withdrawn 2026-12-01: gone\n\n```\n## gone in a fence\n```\n\n"
                "### [U05]: Show — Withdrawn — LIVE\n\nLIVE The system shows invoices.\n\n#### [AC01]: LIVE\n\n**[TC01]: gone — Functional:** — Superseded by [TC02], 2026-12-01\n\n**Given** gone\n\n**[TC02]: LIVE — Functional:**\n\n"
                "- LIVE step\n- [x] gone ticked\n  gone below it\n- LIVE again\n- gone — Withdrawn 2026-12-01: x\n\n## Engineering review\n\n- gone note\n\n## Data\n\nLIVE end\n")
        x = World(tmp, "living", dict({folder("06") + "/specification.md": SPEC}, **ME))
        o = x.run()
        with open(o["documents"][0]["live"], encoding="utf-8") as fh:
            kept = fh.read().split("\n")
        want = [n for n, ln in enumerate(SPEC.split("\n")) if "LIVE" in ln]
        check(len(kept) == len(SPEC.split("\n")) and all(kept[n] == SPEC.split("\n")[n] for n in want) and not [ln for ln in kept if "gone" in ln], "only what holds is left, at its line: %r" % [ln for ln in kept if ln])
        # threats said to be another design's, beside the words they rest on, and the check of them
        OWN = "Mitigated \u2014 Rule: this design's own exports are written after the night's job has ended."
        EVERY = "Mitigated \u2014 Rule: every request of every page checks that its session is live."
        x = World(tmp, "pairs", dict({folder("01") + "/design.md": said(ENTRY % (1, "Session", "[[ACME-1]] [TH#1]", EVERY), ENTRY % (2, "Locks", "[[ACME-1]] [TH#2]", OWN), ENTRY % (3, "Back", "[[ACME-1]] [TH#3]", "Returned to the architect \u2014 z.")),
                                      folder("03") + "/design.md": design("## Architecture & components\n\n- Builds the export job.") , folder("04") + "/specification.md": "# S\n\n### [U02]: Pay \u2014 Superseded by [U05]\n\nBuilds the old form.\n\n### [U05]: Pay\n\nThe service builds the payment callback.\n",
                                      folder("05") + "/design.md": said(no(1, HERE, 5), no(2, TILL, 6))}, **ME))
        x.git("switch", "-q", "-c", "design/seven")
        x.commit({folder("07") + "/design.md": said(ENTRY % (1, "Later", "[[ACME-1]] [TH#4]", EVERY))})
        x.git("switch", "-q", "main")
        o = x.run()
        at = os.path.dirname(x.index)
        TH = "### [TH#%d]: Threat %d\n\n- **Category:** S\n- **Where:** api\n- **Threat:** attacker: a reader; action: does %d; asset: a loan\n- **CWE:** \u2014\n- **Disposition:** Deferred to design: answer %d\n"
        files = {"model.md": "# M\n\n## Threats\n\n" + "\n".join(TH % (n, n, n, n) for n in range(1, 10)), "built.txt": "1. POST /basket \u2014 boundary: yes \u2014 locks the row\n",
                 "sorted.txt": "".join("[[ACME-1]] [TH#%d] | %s\n" % row for row in ((1, "ACME-1-01-design.md [DT#1]"), (2, "ACME-1-01-design.md [DT#2]"), (3, "ACME-1-01-design.md [DT#3]"), (4, "ACME-1-07-design.md [DT#1]"), (5, "ACME-1-04-specification.md:9"),
                                                                                     (6, "ACME-1-05-design.md:1"), (7, "ACME-1-04-specification.md:9"), (8, "ACME-1-04-specification.md:5"), (9, "ACME-1-03-design.md:11"), (9, "ACME-1-03-design.md:11"), (12, "ACME-1-03-design.md:11")))}
        for name, text in files.items():
            with open(os.path.join(at, name), "w", encoding="utf-8") as fh:
                fh.write(text)
        def call(*args, code=0):
            r = subprocess.run([sys.executable, os.path.abspath(__file__), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            check(r.returncode == code, "exit %d of %s: %s" % (r.returncode, args[0], r.stderr.decode("utf-8", "replace")))
            return json.loads(r.stdout) if not r.returncode else r.stderr.decode("utf-8", "replace")
        paired = ("pair", "--index", x.index, "--sorted", os.path.join(at, "sorted.txt"), "--interfaces", os.path.join(at, "built.txt"), "--model", "ACME-1=" + os.path.join(at, "model.md"))
        o = call(*paired)
        with open(o["pairs"], encoding="utf-8") as fh:
            laid = fh.read()
        check((o["count"], o["unmet"]) == (4, {"ACME-1-03": ["[[ACME-1]] [TH#9]"]}), "what is laid out, and whose design has not met it: %r" % o)
        check([(r["ref"][-6:], r["why"]) for r in o["refused"]] == [("[TH#3]", "that entry answers nothing"), ("[TH#4]", "that design is not merged"), ("[TH#5]", "a sibling's design gives it to this Epic"), ("[TH#6]", "that Epic's own design passes it on"),
              ("[TH#8]", "that line says nothing the Epic builds"), ("[TH#9]", "it stands in the list twice"), ("TH#12]", "no model given holds it")], "what needs no reader: %r" % o["refused"])
        check(all(t in laid for t in ("1. POST /basket", "### [[ACME-1]] [TH#2] Threat 2", "action: does 2;", "Deferred to design: answer 2", OWN, "at api; interface", "[U05]: Pay / The service builds the payment callback.")) and "old form" not in laid, "side by side: %s" % laid)
        def judged(text):
            with open(os.path.join(at, "reply.txt"), "w", encoding="utf-8") as fh:
                fh.write(text)
            return call("judge", "--index", x.index, "--reply", os.path.join(at, "reply.txt"))
        T = "[[ACME-1]] [TH#%d] | "
        o = judged("checked: 4\n" + T % 1 + "holds | \u201cevery request of every page checks\u201d\n" + T % 2 + "does not hold | this design | Its Rule is for that design's own exports | and this one calls a service too.\n" + T % 7 + "holds | The service builds the `payment callback`\n" + T % 9 + "holds | Builds the export job.\n")
        with open(o["list"], encoding="utf-8") as fh:
            shown = fh.read()
        with open(o["held"], encoding="utf-8") as fh:
            held = json.load(fh)
        check((o["holds"], o["by"], o["unmet"]) == (3, {"ACME-1-01": 1, "ACME-1-04": 1, "ACME-1-03": 1}, {"ACME-1-03": ["[[ACME-1]] [TH#9]"]}), "what holds: %r" % o)
        one = lambda o: [([x["ref"].partition("] ")[2] for x in r["threats"]], r["verdict"], r["answer"], r["why"]) for r in o["rest"]]
        check(o["again"] == [] and o["rest"][0]["threats"][0]["title"] == "Threat 2" and one(o) == [(["[TH#2]"], "does not hold", "this design", "Its Rule is for that design's own exports | and this one calls a service too.")], "a Rule for its own requests alone goes to a person: %r" % o["rest"])
        check([h["disposition"] for h in held] == ["Not this design's \u2014 answered in [[ACME-1-01]] design.md", "Not this design's \u2014 the interface it attacks is not built by this design: [[ACME-1-04]] builds it (specification.md [U05])",
              "Not this design's \u2014 the interface it attacks is not built by this design: [[ACME-1-03]] builds it"], "their Dispositions: %r" % held)
        check(shown.count("\n- [[ACME-1]]") == 3 and "Threat 7" in shown and "has no entry for this threat yet" in shown, "the list a person can open: %s" % shown)
        o = judged(T % 1 + "holds | every request of every service\n" + T % 2 + "does not hold | accept the risk | why\n" + T % 7 + "holds | The service builds the payment callback\n" * 1 + T % 7 + "holds | The service builds the payment callback\n" + T % 5 + "holds | every request of every page\n")
        check(o["holds"] == 0 and one(o) == [(["[TH#2]"], "does not hold", None, "why")] and [(a["ref"][-6:], a["why"]) for a in o["again"]] == [("[TH#1]", "the words the check gave do not stand in one passage of that document, or are too few to show it"),
              ("[TH#7]", "the check gave more than one answer for it"), ("[TH#9]", "the check gave no answer for it")], "what a reply does not bear out: %r %r" % (o["rest"], o["again"]))
        check(judged("ERROR: pairs cannot be read\n")["holds"] == 0, "a reply that failed lets nothing through")
        words = lambda said: judged(T % 1 + "holds | %s\n" % said)["holds"]
        check([words(s) for s in ("every request of every page", "that its session is live", "very request of every page checks that", "checks that its session of every page", "every request of every page checks that its")] == [0, 0, 0, 0, 1], "words too few, cut, or put together")
        # what rests on a document not merged, the lists whole, odd Answers lines, a better passage and a second look
        many = ["### [DT#%d]: Many\n\n- **Answers:** [[ACME-1]] [TH#%d]\n- **Where:** api\n- **Disposition:** %s" % (n, n + 100, why) for n, why in ((n, "Not this design's \u2014 does not arise: x") for n in range(1, 402))]
        y = World(tmp, "rests", dict({folder("01") + "/design.md": said(no(1, "the interface it attacks is not built by this design: [[ACME-1-02]]", 1), no(2, TILL, 2), ENTRY % (3, "Two", "[[ACME-1]] [TH#3], [[ACME-1]] [TH#4]", EVERY), ENTRY % (4, "Odd", "TH-5, as before", EVERY)),
                                      folder("03") + "/design.md": said(no(1, "does not arise: x", 1), no(2, TILL.replace("03", "05"), 2)), folder("05") + "/design.md": design("## Data flow\n\nBuilds the import of books, and nothing else.\n\nThe page waits for the import of books.", *["## Threat review\n\n" + "\n\n".join(many)]),
                                      folder("06") + "/epic.md": "---\nkey: ACME-1-06\nkind: epic\n---\n\n- Mails.\n"}, **ME))
        y.git("switch", "-q", "-c", "spec/six")
        y.commit({folder("06") + "/specification.md": "# S\n\n### [U01]: Mails\n\nThe service sends each mail of the shop by itself.\n"})
        y.git("switch", "-q", "main"), y.git("switch", "-q", "-c", "design/five")
        y.commit({folder("05") + "/design.md": design("## Data flow\n\nBuilds the import of books, and nothing else.") + "\n## Threat review\n\n" + ENTRY % (1, "Late", "[[ACME-1]] [TH#8]", EVERY) + "\n"})
        y.git("switch", "-q", "main")
        o = y.run()
        first, at, x.index = (at, x.index), os.path.dirname(y.index), y.index
        check(o["left_out"]["disowned"] == 3 and o["found"]["disowned"] == 400, "a list at its limit: %r" % o["left_out"])
        names = [os.path.basename(d["copy"]) for d in o["documents"]]
        for name, text in dict(files, **{"model.md": "# M\n\n## Threats\n\n" + "\n".join(TH % (n, n, n, n) for n in (*range(1, 12), 501))}).items():
            with open(os.path.join(at, name), "w", encoding="utf-8") as fh:
                fh.write(text)
        def sort(*rows):
            with open(os.path.join(at, "sorted.txt"), "w", encoding="utf-8") as fh:
                fh.write("".join("[[ACME-1]] [TH#%d] | %s\n" % row for row in rows))
            return call("pair", "--index", y.index, "--sorted", os.path.join(at, "sorted.txt"), "--interfaces", os.path.join(at, "built.txt"), "--model", "ACME-1=" + os.path.join(at, "model.md"))
        BOOKS = next(n for n in names if n.startswith("ACME-1-05") and "Builds" in open(os.path.join(at, n), encoding="utf-8").read())
        MAILS = next(n for n in names if n.startswith("ACME-1-06") and n.endswith("specification.md"))
        o = sort((1, BOOKS + ":11"), (2, BOOKS + ":11"), (3, "ACME-1-01-design.md [DT#3]"), (5, BOOKS + ":11"), (501, BOOKS + ":11"), (6, MAILS + ":5"), (7, BOOKS + ":13"), (8, BOOKS + ":11"), (9, BOOKS + ":13"))
        check([(r["ref"].partition("] ")[2], r["why"]) for r in o["refused"]] == [("[TH#1]", "a sibling's design gives it to this Epic"), ("[TH#3]", "that entry is not there, or answers another threat, or more than one"), ("[TH#5]", "a design names it, or may, in an Answers line that cannot be read"),
              ("[TH#501]", "that Epic's own design passes it on")], "two say so, one line names two, one cannot be read, and one stands past the limit: %r" % o["refused"])
        check(o["unmet"] == {"ACME-1-05": ["[[ACME-1]] [TH#2]", "[[ACME-1]] [TH#7]", "[[ACME-1]] [TH#9]"]}, "a design on a branch has met one: %r" % o["unmet"])
        o = judged(T % 2 + "holds | Builds the import of books, and\n" + T % 6 + "holds | The service sends each mail of the shop\n" + T % 7 + "holds | Builds the import of books, and nothing else\n" + T % 8 + "does not hold | another Epic ACME-1-06 | w\n" + T % 9 + "holds | the import of books, and the page\n")
        with open(o["held"], encoding="utf-8") as fh:
            held = json.load(fh)
        check(o["holds"] == 2 and o["waiting"] == [{"key": "ACME-1-06", "document": "specification.md", "state": "not merged: spec/six, in this clone only", "refs": ["[[ACME-1]] [TH#6]"]}], "what rests on a document not merged is no answer yet: %r" % o)
        check([(h["ref"][-6:], h["line"], h["words"]) for h in held] == [("[TH#2]", 11, "Builds the import of books, and nothing else."), ("[TH#6]", 5, "The service sends each mail of the shop by itself."), ("[TH#7]", 11, "Builds the import of books, and nothing else.")], "the passage the words stand in is the one recorded: %r" % held)
        check(one(o) == [(["[TH#8]"], "does not hold", "another Epic ACME-1-06", "w")] and [a["ref"][-6:] for a in o["again"]] == ["[TH#9]"], "words of two passages: %r" % o)
        sort((8, MAILS + ":5"))
        o = judged(T % 8 + "holds | The service sends each mail of the shop\n")
        check(o["holds"] == 2 and o["waiting"][0]["refs"] == ["[[ACME-1]] [TH#6]", "[[ACME-1]] [TH#8]"] and o["rest"] == [] and [a["ref"][-6:] for a in o["again"]] == ["[TH#9]"], "a threat looked at again, beside what stands and what was left: %r" % o)
        # words that stand there and prove nothing; a Rule taken for something built here; one reason, one question
        HAND = "Mitigated \u2014 Rule: every order takes a token that is good for one use; the refunds are ACME-1-07's to answer."
        z = World(tmp, "guards", dict({folder("01") + "/design.md": said(ENTRY % (1, "Own", "[[ACME-1]] [TH#1]", OWN), ENTRY % (2, "Hands on", "[[ACME-1]] [TH#2]", HAND), ENTRY % (3, "Every", "[[ACME-1]] [TH#3]", EVERY)),
                                       folder("03") + "/design.md": design("## Data flow\n\nThe basket page of the shop is built by ACME-1-02.\n\nThe refund form of the shop is built by ACME-1-07.\n\nThe export file of the shop is written here each night.\n\n- Login\n\n## Out of scope\n\n- The till is ACME-1-02's.\n- So is its receipt, says ACME-1-02.\n- ACME-1-02 prints it.\n- ACME-1-02 keeps it."),
                                       folder("07") + "/epic.md": "---\nkey: ACME-1-07\nkind: epic\n---\n\n- Refunds.\n"}, **ME))
        z.run()
        at, x.index = os.path.dirname(z.index), z.index
        for name, text in dict(files, **{"model.md": "# M\n\n## Threats\n\n" + "\n".join(TH % (n, n, n, n) for n in range(1, 12))}).items():
            with open(os.path.join(at, name), "w", encoding="utf-8") as fh:
                fh.write(text)
        y.index = z.index
        rows = ((1, "ACME-1-01-design.md [DT#1]"), (2, "ACME-1-01-design.md [DT#2]"), (3, "ACME-1-01-design.md [DT#3] | here"), *((n, "ACME-1-03-design.md:%d" % line) for n, line in ((4, 11), (5, 13), (6, 15), (7, 15), (8, 15), (9, 15), (10, 15))))
        o = sort(*rows)
        with open(o["pairs"], encoding="utf-8") as fh:
            laid = fh.read()
        block = laid.partition("### [[ACME-1]] [TH#4]")[2].partition("\n### ")[0]
        check(o["count"] == 10 and block.count("- It says of this design's Epic, line ") == PLACES and "The basket page of the shop is built by ACME-1-02." in block, "where that document names this Epic: %s" % block)
        WHY = "cannot tell | It does not say who may read the file.\n"
        o = judged(T % 1 + "holds | Mitigated \u2014 Rule: this design's own\n" + T % 2 + "holds | every order takes a token that is good for one use\n" + T % 3 + "holds | every request of every page checks that\n" + T % 4 + "holds | The basket page of the shop is built\n"
                   + T % 5 + "holds | The refund form of the shop is built\n" + T % 6 + "holds | Login\n" + T % 7 + WHY + T % 8 + WHY + T % 9 + "does not hold | this design | The lock is held here.\n" + T % 10 + "does not hold | this design | The lock is held here.\n")
        check([(a["ref"][-6:], a["why"]) for a in o["again"]] == [("[TH#1]", "the words the check gave do not stand in one passage of that document, or are too few to show it"), ("[TH#2]", "the words name [[ACME-1-07]] too"), ("[TH#4]", "the words name [[ACME-1-02]] too"),
              ("[TH#5]", "the words name [[ACME-1-07]] too"), ("[TH#6]", "the words the check gave do not stand in one passage of that document, or are too few to show it")], "a Rule's label, a hand-over, this Epic, a third one, one word: %r" % o["again"])
        check(o["holds"] == 1 and [(h["ref"][-6:], h["title"], h["key"], h["words"]) for h in o["here"]] == [("[TH#3]", "Threat 3", "ACME-1-01", "every request of every page checks that its session is live.")], "a Rule taken for something built here is named: %r" % o["here"])
        check(one(o) == [(["[TH#7]", "[TH#8]"], "cannot tell", None, "It does not say who may read the file."), (["[TH#9]"], "does not hold", "this design", "The lock is held here."), (["[TH#10]"], "does not hold", "this design", "The lock is held here.")],
              "one reason is one question, but for what this design is to answer: %r" % o["rest"])
        with open(o["list"], encoding="utf-8") as fh:
            shown = fh.read().partition("## Not borne out")[2]
        check(shown.count("\n- ") == 8 and shown.count("\n  - [[ACME-1]]") == 9, "and the list says so: %s" % shown)
        with open(os.path.join(at, "built.txt"), "w", encoding="utf-8") as fh:
            fh.write(" \n")
        check("says nothing of what this design builds" in call("pair", "--index", z.index, "--sorted", os.path.join(at, "sorted.txt"), "--interfaces", os.path.join(at, "built.txt"), "--model", "ACME-1=" + os.path.join(at, "model.md"), code=2), "an empty head stops the call")
        at, x.index = first
        with open(os.path.join(at, "sorted.txt"), "a", encoding="utf-8") as fh:
            fh.write("TH#7 is ACME-1-04's\n")
        check("is not in its form" in call(*paired, code=2) and "needs --index" in call("judge", "--index", x.index, code=2) and "not an output" in call("judge", "--index", os.path.join(at, "met.json"), "--reply", os.path.join(at, "reply.txt"), code=2), "what cannot be run")
        # lines no person writes take no time: a long run of blanks in a heading, a marker begun again and again
        began = time.monotonic()
        for odd in ("## a" + " " * 200000 + "b", "## " + "# " * 100000 + "b", "## a" + " — Superseded by [" * 50000, "- a" + " — Withdrawn " * 50000 + "b", " " * 200000 + "**a", "- " + " " * 200000 + "[ x"):
            check(living(odd) == odd, "an odd line stands: %r" % odd[:30])
        took = time.monotonic() - began
        check(took < 10, "odd lines took %.1f s" % took)
        check(living("## Out of scope ##\n\ngone\n\n## Data #\n\nLIVE") == "\n\n\n\n## Data #\n\nLIVE", "a heading closed by its own marks")
        # epics/ branches, CRLF, a file too large, and what a merged copy says already
        x = World(tmp, "rest", dict({folder("09") + "/design.md": design("## Data flow\n\nACME-1-02 old.")}, **ME))
        x.git("switch", "-q", "-c", "epics/x")
        x.commit({folder("09") + "/design.md": design("## Data flow\n\nACME-1-02 old.\n\nACME-1-02 new.").replace("\n", "\r\n"), folder("10") + "/design.md": "x" * (LARGEST + 1)})
        x.git("switch", "-q", "main")
        o = x.run()
        check([(e["state"], e["text"]) for e in o["names"]] == [("merged", "ACME-1-02 old."), ("branch", "ACME-1-02 new.")] and [(u["key"], u["branch"]) for u in o["unread"]] == [("ACME-1-10", "epics/x")], "a branch adds what it changed: %r %r" % (o["names"], o["unread"]))
        check([d["repos"] for d in o["documents"]] == ["shop-api"] * 2, "repos: %r" % o["documents"])
        # a branch pushed since the last fetch, and an origin that cannot be reached
        x = World(tmp, "fetch", ME)
        far = os.path.join(tmp, "fetch-origin.git")
        subprocess.run(["git", "clone", "-q", "--bare", "-c", "maintenance.auto=false", x.root, far], check=True)
        y = os.path.join(tmp, "fetch-other")
        subprocess.run(["git", "clone", "-q", "-c", "maintenance.auto=false", far, y], check=True)
        x.git("remote", "add", "origin", far)
        os.makedirs(os.path.join(y, folder("05")))
        with open(os.path.join(y, folder("05"), "design.md"), "w", encoding="utf-8") as fh:
            fh.write(design("## Data flow\n\nACME-1-02 new here."))
        for c in (["switch", "-q", "-c", "design/ACME-1-05-x"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "x"], ["push", "-q", "origin", "HEAD"]):
            subprocess.run(["git", "-C", y] + c, check=True)
        o = x.run()
        check(o["fetched"] is True and [(e["branch"], e["text"]) for e in o["names"]] == [("origin/design/ACME-1-05-x", "ACME-1-02 new here.")] and o["documents"][0]["local"] is False, "a branch pushed since the last fetch: %r" % o)
        x.git("remote", "set-url", "origin", os.path.join(tmp, "nowhere"))
        o = x.run()
        check(o["fetched"] is False and len(o["names"]) == 1, "an origin out of reach: what was fetched before: %r" % o)
        check(o["threats"] == [] and all("local" in d for d in o["documents"]), "local is said: %r" % o["documents"])
        check(World(tmp, "no-origin", ME).run()["fetched"] is None, "no origin: nothing to fetch")
        # a branch of origin's merged by squash and deleted there says nothing here, and its ref, maybe the last copy of it, stays
        x.git("remote", "set-url", "origin", far)
        subprocess.run(["git", "-C", y, "push", "-q", "origin", "HEAD:epics/ACME-1-06-x"], check=True)
        x.run()
        check(x.git("for-each-ref", "--format=%(refname)", "refs/remotes/origin/epics") != "", "epics/ is fetched")
        subprocess.run(["git", "-C", y, "push", "-q", "origin", ":epics/ACME-1-06-x", ":design/ACME-1-05-x"], check=True)
        x.git("config", "fetch.prune", "true")  # what the user's own configuration may say
        o = x.run()
        check(o["documents"] == [] and o["fetched"] is True, "a branch deleted at origin says nothing: %r" % o["documents"])
        check(x.git("for-each-ref", "--format=%(refname)", "refs/remotes/origin/epics", "refs/remotes/origin/design").split() == ["refs/remotes/origin/design/ACME-1-05-x", "refs/remotes/origin/epics/ACME-1-06-x"], "and its ref stays")
        x.git("branch", "--no-track", "design/ACME-1-05-x", "refs/remotes/origin/design/ACME-1-05-x")
        o = x.run()
        check([(d["branch"], d["local"]) for d in o["documents"]] == [("design/ACME-1-05-x", True)], "deleted at origin and held by a local branch: %r" % o["documents"])
        x.git("remote", "set-url", "origin", os.path.join(tmp, "nowhere"))
        o = x.run()
        check(o["fetched"] is False and [(d["branch"], d["local"]) for d in o["documents"]] == [("origin/design/ACME-1-05-x", False)], "origin silent: as last fetched: %r" % o["documents"])
        x.git("branch", "-D", "design/ACME-1-05-x")
        # origin lets itself be fetched and then does not say what it has: read as last fetched, and said so
        once, asked = os.path.join(tmp, "once"), os.path.join(tmp, "once.log")
        with open(once, "w") as fh:
            fh.write("#!/bin/sh\necho x >> '%s'\n[ \"$(wc -l < '%s')\" -eq 1 ] || exit 1\nexec git-upload-pack \"$@\"\n" % (asked, asked))
        os.chmod(once, 0o755)
        x.git("remote", "set-url", "origin", far), x.git("config", "remote.origin.uploadpack", once)
        o = x.run()
        with open(asked) as fh:
            check(fh.read() == "x\nx\n", "one fetch and one question")
        check(o["fetched"] is False and [d["branch"] for d in o["documents"]] == ["origin/design/ACME-1-05-x"], "origin does not say what it has: %r" % o["documents"])
        x.git("config", "--unset", "remote.origin.uploadpack")
        # the clone's own ssh settings, and a transport that hangs
        shim, said = os.path.join(tmp, "own-ssh"), os.path.join(tmp, "own-ssh.log")
        with open(shim, "w") as fh:
            fh.write("#!/bin/sh\necho used >> '%s'\necho $$ > '%s.pid'\nexec sleep 300\n" % (said, said))
        os.chmod(shim, 0o755)
        x.git("remote", "set-url", "origin", "git@git.example.com:acme/specs.git"), x.git("config", "core.sshCommand", shim)
        t0 = time.monotonic()
        got = fetched(x.root, 2)[0]
        check(got is False and os.path.exists(said) and time.monotonic() - t0 < 20, "core.sshCommand is used, and capped: %r" % got)
        with open(said + ".pid") as fh:
            pid = int(fh.read())
        time.sleep(0.5)
        try:
            os.kill(pid, 0)
            left = True
            os.kill(pid, 9)
        except OSError:
            left = False
        check(not left, "the transport ends with the fetch")
        # the carrier says the key, whatever the folder's name reads as, and a deeper name is no copy of this Epic
        x = World(tmp, "says", dict({PRD + "EPIC-ACME-1-07-x/design.md": "---\nkind: design\n---\n\n## Data flow\n\nACME-1-02 seven.\n", PRD + "EPIC-ACME-1-07-x/epic.md": "---\r\nkey: ACME-1-77\r\nkind: epic\r\n---\r\n", PRD + "EPIC-ACME-1-02-01-sub/design.md": "---\nkind: design\n---\n\n## Data flow\n\nACME-1-02 sub.\n", PRD + "EPIC-ACME-1-02-01-sub/epic.md": "no carrier\n"}, **ME))
        check([(e["key"], e["text"]) for e in x.run()["names"]] == [("ACME-1-02-01", "ACME-1-02 sub."), ("ACME-1-77", "ACME-1-02 seven.")], "the carrier's key: %r" % x.run()["names"])
        # this Epic's own folder is no sibling, whatever its name reads as; and a folder with no slug
        own = PRD + "EPIC-ACME-1-02-2-factor"
        y = World(tmp, "own", {own + "/design.md": "---\nkind: design\n---\n\n## Data flow\n\nACME-1-02 is me.\n", own + "/epic.md": "no carrier\n", PRD + "EPIC-ACME-1-05/design.md": "---\nkind: design\n---\n\n## Data flow\n\nACME-1-02 five.\n", PRD + "EPIC-ACME-1-05/epic.md": "no carrier\n"})
        check([(e["key"], e["text"]) for e in y.run(epic=own)["names"]] == [("ACME-1-05", "ACME-1-02 five.")], "its own folder, and one with no slug: %r" % y.run(epic=own)["names"])
        # an Epic nobody has specified yet speaks by its epic.md; one with a specification or a design speaks by that
        epic = lambda k, t: "---\nkey: %s\nkind: epic\n---\n\n# E\n\n## Scope\n\n### In scope\n\n- %s\n" % (k, t)
        y = World(tmp, "drafted", dict({folder("03") + "/epic.md": epic("ACME-1-03", "The password check ACME-1-02 leaves out."), folder("04") + "/epic.md": epic("ACME-1-04", "What ACME-1-02 said before."), folder("04") + "/specification.md": "# S\n\n## Scope\n\nACME-1-02 comes first.\n"}, **ME))
        o = y.run()
        check([(d["key"], d["name"]) for d in o["documents"]] == [("ACME-1-03", "epic.md"), ("ACME-1-04", "specification.md")] and [(e["key"], e["name"], e["heading"], e["text"]) for e in o["names"]] == [
            ("ACME-1-03", "epic.md", "Scope / In scope", "- The password check ACME-1-02 leaves out."), ("ACME-1-04", "specification.md", "Scope", "ACME-1-02 comes first.")], "an Epic with an epic.md alone: %r %r" % (o["documents"], o["names"]))
        y.git("switch", "-q", "-c", "epics/more")
        y.commit({folder("05") + "/epic.md": epic("ACME-1-05", "New, after ACME-1-02."), folder("04") + "/epic.md": epic("ACME-1-04", "Changed for ACME-1-02.")})
        y.git("switch", "-q", "-c", "spec/three", "main")
        y.commit({folder("03") + "/specification.md": "# S\n\n## Scope\n\nACME-1-02 waits for this.\n"})
        y.git("switch", "-q", "main")
        o = y.run()
        check([(d["key"], d["name"], d["state"], d["branch"]) for d in o["documents"]] == [("ACME-1-03", "specification.md", "branch", "spec/three"), ("ACME-1-03", "epic.md", "merged", None), ("ACME-1-04", "specification.md", "merged", None), ("ACME-1-05", "epic.md", "branch", "epics/more")],
              "a drafted Epic on a branch, and a specification that has not landed beside the epic.md that has: %r" % o["documents"])
        # a branch cut before the specification landed brings no older scope back
        z = World(tmp, "stale", dict({folder("04") + "/epic.md": epic("ACME-1-04", "What ACME-1-02 said before.")}, **ME))
        z.git("switch", "-q", "-c", "epics/refine")
        z.commit({folder("04") + "/epic.md": epic("ACME-1-04", "Refined for ACME-1-02.")})
        z.git("switch", "-q", "main")
        z.commit({folder("04") + "/specification.md": "# S\n\n## Scope\n\nACME-1-02 comes first.\n"})
        check([(d["key"], d["name"], d["state"]) for d in z.run()["documents"]] == [("ACME-1-04", "specification.md", "merged")], "an epic.md on an old branch, its Epic specified since: %r" % z.run()["documents"])
        # a repository another user owns, its safe.directory given by the environment, is read and its origin asked. The switch that
        # makes it another user's is not origin's: an older git (2.43) asks that of a local origin too, and hands it no setting of
        # the environment's, so a plain git fetch is refused there as well
        x = World(tmp, "owned", dict({folder("08") + "/design.md": design("## Data flow\n\nACME-1-02 owned.")}, **ME))
        far, bare = os.path.join(tmp, "owned-origin.git"), os.path.join(tmp, "owned-git")
        subprocess.run(["git", "clone", "-q", "--bare", "-c", "maintenance.auto=false", x.root, far], check=True)
        x.git("remote", "add", "origin", far)
        os.mkdir(bare)
        with open(os.path.join(bare, "git"), "w") as fh:
            fh.write("#!/bin/sh\nGIT_TEST_ASSUME_DIFFERENT_OWNER=1; export GIT_TEST_ASSUME_DIFFERENT_OWNER\nexec '%s' \"$@\"\n" % shutil.which("git"))
        with open(os.path.join(bare, "its-own"), "w") as fh:
            fh.write("#!/bin/sh\nunset GIT_TEST_ASSUME_DIFFERENT_OWNER\nexec git-upload-pack \"$@\"\n")
        for name in ("git", "its-own"):
            os.chmod(os.path.join(bare, name), 0o755)
        x.git("config", "remote.origin.uploadpack", os.path.join(bare, "its-own"))
        kept = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith("GIT_") or k in ("PATH", "HOME", "XDG_CONFIG_HOME")}
        os.environ.update(PATH=bare + os.pathsep + kept["PATH"], HOME=bare, GIT_CONFIG_NOSYSTEM="1")
        if subprocess.run(["git", "-C", x.root, "rev-parse", "HEAD"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:  # else git asks for none
            os.environ.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="safe.directory", GIT_CONFIG_VALUE_0="*")
            o = x.run()
            check(isinstance(o, dict) and o["fetched"] is True and [e["text"] for e in o["names"]] == ["ACME-1-02 owned."], "a safe.directory the environment gives: %r" % (o,))
        for k in [k for k in os.environ if k.startswith("GIT_")] + ["PATH", "HOME"]:
            del os.environ[k]
        os.environ.update(kept)
        # a call at origin runs in the environment that its caller gives, and else in the one made here
        given, asked = dict(os.environ, GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="probe.given", GIT_CONFIG_VALUE_0="yes"), ["config", "--get", "probe.given"]
        check((ask_origin(x.root, asked, 30), ask_origin(x.root, asked, 30, env=given)) == (False, True), "the environment that a caller gives")
        # what one index read, the next one's reader passes on
        x.run()
        x.commit({folder("08") + "/design.md": design("## Data flow\n\nACME-1-02 eight.")})
        b = x.run("--since", x.index)
        x.commit({folder("09") + "/design.md": design("## Data flow\n\nACME-1-02 nine.")})
        c = x.run("--since", x.index)
        check([e["text"] for e in b["names"]] == ["ACME-1-02 eight."] and [e["text"] for e in c["names"]] == ["ACME-1-02 nine."], "read once, never shown again: %r %r" % (b["names"], c["names"]))
        # a branch git cannot list is named
        x.git("switch", "-q", "-c", "design/broken")
        x.commit({folder("10") + "/design.md": design("## Data flow\n\nACME-1-02 ten.")})
        t = x.git("rev-parse", "HEAD:" + PRD.rstrip("/")).strip()
        x.git("switch", "-q", "main")
        os.remove(os.path.join(x.root, ".git", "objects", t[:2], t[2:]))
        o = x.run()
        check([(u["key"], u["branch"]) for u in o["unread"]] == [(None, "design/broken")], "a branch that cannot be listed: %r" % o["unread"])
        # one long unbroken run costs no time
        x = World(tmp, "run", dict({folder("01") + "/design.md": design("## Data flow\n\n" + "_" * 60000 + "a/" * 20000 + " " + "a." * 20000)}, **ME))
        t0 = time.monotonic()
        x.run("--draft", draft)
        check(time.monotonic() - t0 < 10, "a long unbroken run: %.0f s" % (time.monotonic() - t0))
        # long and many
        w.commit({folder("06") + "/design.md": design("## Data flow\n\n" + "a " * 900 + "ACME-1-02 " + "b " * 900, "## Risks & mitigations\n\n" + "\n".join("- %d ACME-1-02" % n for n in range(400)))})
        o = w.run()
        long = next(e for e in o["names"] if e["key"] == "ACME-1-06")
        check(len(long["text"]) <= TEXT + 4 and "ACME-1-02" in long["text"] and long["text"].startswith("…") and long["text"].endswith("…"), "a long paragraph is cut round the name: %d" % len(long["text"]))
        check(len(o["names"]) == NAMES and o["left_out"]["names"] > 0, "what is left out is counted: %d %r" % (len(o["names"]), o["left_out"]))
        # what it cannot read, and what it is not run on
        for more, what in ((dict(epic="specifications/PRD-ACME-1-shop"), "no Epic's folder"), (dict(epic="../EPIC-ACME-1-02-x"), "a path outside"), (dict(ref="nope"), "a ref that names nothing"), (dict(specs=tmp), "no repository"), (dict(key="acme"), "a key that is none"), (dict(specs=os.path.join(w.root, "specifications")), "a folder inside a repository"), (dict(ref="-x"), "a ref that is an option")):
            check(re.fullmatch(r"sibling-epics: not run \([^\n]+\)\n", str(w.run(code=2, **more))), "%s: one line of its own: %r" % (what, w.run(code=2, **more)))
        # a specs tree that is a folder of a larger repository
        below = World(tmp, "below", {"docs/specs/" + p: text for p, text in {folder("01") + "/design.md": design("## Data flow\n\nACME-1-02 first."), folder("02") + "/design.md": DRAFT}.items()})
        below.git("switch", "-q", "-c", "design/ACME-1-03-x")
        below.commit({"docs/specs/" + folder("03") + "/design.md": design("## Data flow\n\nACME-1-02 on a branch.")})
        below.git("switch", "-q", "main")
        below.git("switch", "-q", "-c", "design/ACME-1-04-x")
        below.commit({"docs/specs/" + folder("04") + "/design.md": design("## Data flow\n\nACME-1-02 landed since.")})
        below.git("switch", "-q", "main")
        below.git("merge", "-q", "--squash", "design/ACME-1-04-x")
        below.git("commit", "-q", "-m", "c")
        below.commit({"docs/specs/" + folder("04") + "/design.md": design("## Data flow\n\nACME-1-02 revised since.")})
        o = below.run(specs=os.path.join(below.root, "docs/specs"))
        got = [(d["key"], d["state"]) for d in o["documents"]] if isinstance(o, dict) else o
        check(got == [("ACME-1-01", "merged"), ("ACME-1-03", "branch"), ("ACME-1-04", "merged")], "a specs tree below the top level: %r" % (got,))
        # a disk and a tree that spell the accents of the folders in two ways, as on macOS, whose disk finds a name under either
        global _one
        nfc, real = (lambda path: unicodedata.normalize("NFC", path)), _one
        for held in ("\u00f6", "o\u0308"):
            mine, theirs = ("specifications/PRD-ACME-1-l%ssung/EPIC-ACME-1-0%d-gr%ssse" % (held, n, held) for n in (2, 1))
            w = World(tmp, "form-%d" % len(held), {mine + "/epic.md": ME[folder("02") + "/epic.md"], theirs + "/design.md": design("## Data flow\n\n- %s waits." % mine.rpartition("/")[2])})
            w.git("switch", "-q", "-c", "spec/ACME-1-01-x")
            w.commit({theirs + "/specification.md": "## Scope\n\nACME-1-02 does the rest.\n", mine + "/specification.md": "ACME-1-02\n"})
            w.git("switch", "-q", "main")
            for asked in ("NFC", "NFD"):
                out = os.path.join(w.tmp, asked)
                os.makedirs(out)
                _one = lambda a, b: nfc(a) == nfc(b)
                try:
                    o = collect(w.root, "main", "ACME-1-02", unicodedata.normalize(asked, mine), out, None, None)
                finally:
                    _one = real
                check([(d["key"], d["state"]) for d in o["documents"]] == [("ACME-1-01", "merged"), ("ACME-1-01", "branch")] and o["found"]["names"] == 2,
                      "%a, asked for as %s: %r" % (held, asked, o))
            other = unicodedata.normalize("NFD" if held == "\u00f6" else "NFC", mine)
            if not os.path.exists(os.path.join(w.root, other)):  # on another disk the two are two folders, and that one is not there
                check(w.run(epic=other)["documents"] == [], "%a: a folder of the other spelling is another" % held)
                (area, own), link = mine.rsplit("/", 1), other.rpartition("/")[0]
                os.symlink(os.path.basename(area), os.path.join(w.root, link))
                got = [_spellings(w.root, at + "/" + own) for at in (area, link)]
                check(got == [[area + "/" + own], [link + "/" + own]], "%a: and so is a link to it: %a" % (held, got))
        # what is asked of this Epic in so many words, also by a key it had, and the epic.md of an Epic that is designed
        MINE = "---\nkey: ACME-1-02\nkind: epic\ntook_over: [ACME-1-09, ACME-1-10]  # merged in\n---\n\n# Mine\n"
        SAID = "---\nkey: ACME-1-01\nkind: epic\n---\n\n# One\n\n## Scope\n\nAt most ten requests; ACME-1-02 waits.\n\n## Refinement notes\n\n- ACME-1-02 asks for the expiry.\n- [x] ACME-1-02 asked for a name.\n- ACME-1-04 asks for more.\n"
        w = World(tmp, "asked", {folder("02") + "/epic.md": MINE, folder("01") + "/epic.md": SAID, folder("03") + "/epic.md": "---\nkey: ACME-1-03\nkind: epic\n---\n\nACME-1-10 is first.\n", folder("01") + "/design.md": design(
            "## Data flow\n\nACME-1-02 is named.\n\nACME-1-09 opens the till; ACME-1-090 does not.", "## Risks & mitigations\n\n- Asked of [[ACME-1-09]]: the till says\n  when it opened, in its design.md.\n- Asked of [[ACME-1-04]]: ACME-1-02 goes first, in its design.md.\n\nAll else is as it was.")})
        o = w.run()
        check(o["took_over"] == ["ACME-1-09", "ACME-1-10"] and [(d["key"], d["name"]) for d in o["documents"]] == [("ACME-1-01", "design.md"), ("ACME-1-03", "epic.md")], "the keys it had: %r" % o)
        check([(e["key"], e["name"], e["text"]) for e in o["names"]] == [
            ("ACME-1-01", "design.md", "ACME-1-02 is named."), ("ACME-1-01", "design.md", "ACME-1-09 opens the till; ACME-1-090 does not."),
            ("ACME-1-03", "epic.md", "ACME-1-10 is first."), ("ACME-1-01", "epic.md", "- ACME-1-02 asks for the expiry.")] and list(o["found"]) == ["names", "shared", "threats", "disowned", "met"],
              "an open note is named, and what is asked in a fixed line is not: %r" % o["names"])
        check([(b["key"], b["name"]) for b in o["background"]] == [("ACME-1-01", "epic.md")] and "At most ten requests" in open(o["background"][0]["copy"], encoding="utf-8").read(), "a designed Epic's epic.md is there to be searched: %r" % o["background"])
        with open(o["documents"][0]["live"], encoding="utf-8") as fh:
            lived = fh.read()
        check("Asked of" not in lived and "when it opened" not in lived and "opens the till" in lived and "All else is as it was." in lived, "what is asked of another is nothing this one builds: %r" % lived)
        # what a reader says of them stands in the documents, or proves nothing
        mine, reply = os.path.join(tmp, "epic.md"), os.path.join(tmp, "reply.yaml")
        with open(mine, "w", encoding="utf-8") as fh:
            fh.write(MINE + "\n## Scope\n\n### In scope\n\n- The till is opened, and closed, by the \"keeper\" alone.\n- Paying\n\n### Out of scope\n\n- The refund of a paid order belongs to another.\n")
        GOOD = """status: OK
read: { documents: 2, epics: 2, not_merged: 0, passages: 6, shared: 0 }
met:
  - { key: ACME-1-01, document: design.md, line: 21, what: "a refund: whose", by: { document: epic.md, line: 21, quote: "The refund of a paid order belongs to another." } }
assigned:
  - { key: ACME-1-01, document: design.md, state: merged, line: 17, quote: "Asked of [[ACME-1-09]]: the till says … in its design.md.",
      what: "x, {y}", fits: { document: epic.md, line: 14, quote: "The till is opened, and closed, by the \\"keeper\\" alone." } }
  - { key: ACME-1-03, document: epic.md, state: merged, line: 6, quote: "ACME-1-10 is first.", what: "z", fits: null }
claims:
  - { own: { document: epic.md, line: 15, quote: "Paying" }, key: ACME-1-01, document: design.md, state: merged, line: 12, quote: "ACME-1-09 opens the till; ACME-1-090 does not.", what: "w", holder: ACME-1-01, requested: { document: ACME-1-01 epic.md, line: 14, quote: "ACME-1-02 asks for the expiry." } }
in_use:
  - { what: "a limit", key: ACME-1-01, document: epic.md, state: epic.md only, line: 10, quote: "At most ten requests; ACME-1-02 waits." }
unread: []
"""
        def quote(text):
            with open(reply, "w", encoding="utf-8") as fh:
                fh.write(text)
            return quotes(w.index, reply, [mine])
        got = quote(GOOD)
        check(got == {"checked": 8, "not_there": [], "limits": []}, "every quote is found: %r" % got)
        for old, new, want in (("of a paid order", "of any order", [("met", "by")]), ('The till is opened, and closed, by the \\"keeper\\" alone.', "The refund of a paid order belongs to another.", [("assigned", "fits")]),
                               ("asks for the expiry", "asks for the name", [("claims", "requested")]), ('document: epic.md, line: 15, quote: "Paying"', 'document: epic.md, line: 15, quote: "is opened"', [("claims", "own")]),
                               ("ACME-1-09 opens the till; ACME-1-090 does not.", "Asked of [[ACME-1-04]]: ACME-1-02 goes first", [("claims", "quote")]), ("document: ACME-1-01 epic.md", "document: ACME-1-08 epic.md", [("claims", "requested")]), ("At most ten requests", "At most nine requests", [("in_use", "quote")])):
            check(old in GOOD, "the fixture holds %r" % old)
            got = [(b["list"], b["what"]) for b in quote(GOOD.replace(old, new))["not_there"]]
            check(got == want, "%r in place of %r: %r" % (new, old, got))
        for at, text in ((GOOD[:GOOD.index("quote: \"Paying\"")].count("\n") + 1, GOOD.replace("quote: \"Paying\" }", "quote: \"Paying\"\n")), (GOOD[:GOOD.index("quote: \"Paying\"")].count("\n") + 1, GOOD.replace("quote: \"Paying\" }", "quote: \"Pay\"ing\" }")), (2, "assigned:\n  - key: ACME-1-01\n    document: design.md\n    quote: \"ACME-1-02 is named.\"\n"),
                     (2, "held:\n  - { id: r-0123456789, work: whole, by:\n      - { document: epic.md, line: 15, quote: \"Paying\" }\n      - { document: epic.md, line: 19, quote: \"The refund of a paid order belongs to another.\" }\n    , older: [] }\n")):
            try:
                check(False, "a reply in another form is not read: %r" % quote(text))
            except Stop as e:
                check(str(e) == "the reply is not in sibling-reader's form: see its entry at line %d" % at, "a reply in another form: %s, not line %d" % (e, at))
        check(quote("status: ERROR\nerror: no index\n") == {"checked": 0, "not_there": [], "limits": []}, "a reply with no quote")
        # the agent's transcript serves as well as a file that holds its reply: the last report alone is read, never the template in its brief
        record = lambda role, text, **more: {"type": role, "message": {"role": role, "id": "m-%s" % role, "content": [{"type": "text", "text": text}], **more}}
        def spoken(*records):
            script = os.path.join(tmp, "agent-a1.jsonl")
            with open(script, "w", encoding="utf-8") as fh:
                fh.writelines(json.dumps(r) + "\n" for r in records)
            return quotes(w.index, script, [mine])
        template = "Return this:\nmet:\n  - { key: <KEY>, document: design.md, line: 1, quote: \"<words>\" }\n"
        said = spoken(record("user", template), record("assistant", GOOD, stop_reason="end_turn"))
        check(said == {"checked": 8, "not_there": [], "limits": []}, "the last report of a transcript: %r" % said)
        for records in ([record("user", template)], [record("user", template), record("assistant", GOOD, stop_reason="max_tokens")]):
            try:
                check(False, "a transcript with no report is not read: %r" % spoken(*records))
            except Stop as e:
                check(str(e) == "--reply is a transcript that shows no report", "a transcript with no report: %s" % e)
        again = w.run("--since", w.index)
        check((again["documents"], again["background"], again["names"]) == ([], [], []), "read before: %r" % again)
        # a fixed line names nobody, wherever it stands and whatever it says; and what an Epic was before is no sibling's word
        ASK = "- %sAsked of [[ACME-1-02]]: the slip shows %s, in its design.md.\n"
        words = dict(key="ACME-1-02", words="The slip for ACME-1-02 shows the shelf")
        parts = {"asked": dict(document="design.md"), "accepted": dict(requirements=[("[U01/AC01]", None)]), "changed": dict(change="a list for ACME-1-02", requirements=[("[U01]", None)]), "refused": dict(reason="ACME-1-02 has it"),
                 "enough": dict(change="a list"), "not-enough": dict(change="a list"), "settled": dict(how="ACME-1-02 has it")}
        said = {kind: _fixed_lines().build(kind, **words, **parts.get(kind, {})) for kind in _fixed_lines().KINDS}
        SAYS = "\n".join(said.values()) + "\n- Accepted for ACME-1-02\n"  # the last lacks a part
        w = World(tmp, "wherever", {folder("02") + "/epic.md": "---\nkey: ACME-1-02\nkind: epic\ntook_over: [ACME-1-09]\n---\n",
                                    folder("01") + "/epic.md": "---\nkey: ACME-1-01\nkind: epic\n---\n\n## Dependencies\n\n" + ASK % ("", "the date") + ASK % ("[x] ", "the hour") + "\n## Refinement notes\n\n" + ASK % ("[ ] ", "the clerk"),
                                    folder("01") + "/specification.md": "## Scope\n\nACME-1-02 waits here.\n\n" + ASK % ("", "the shop") + ASK % ("[x] ", "the tax") + SAYS + "\n### For ACME-1-02\n\n" + SAYS, folder("03") + "/epic.md": "---\nkey: ACME-1-03\nkind: epic\n---\n\n## Dependencies\n\n" + ASK % ("", "the price"),
                                    folder("09") + "/epic.md": "---\nkey: ACME-1-09\nkind: epic\n---\n\nACME-1-09 is itself.\n\n## Refinement notes\n\n- ACME-1-02 takes it over.\n", folder("09") + "/design.md": design("## Data flow\n\nACME-1-09 sends the slip, and ACME-1-02 waits.")})
        w.git("switch", "-q", "-c", "design/ACME-1-04-x")
        w.commit({folder("04") + "/design.md": design("## Risks & mitigations\n\n" + ASK % ("", "the cent"))})
        w.git("switch", "-q", "main")
        o = w.run()
        check([(e["key"], e["name"], e["text"]) for e in o["names"]] == [("ACME-1-01", "specification.md", "ACME-1-02 waits here.")], "no fixed line is among them, and what stands beside one is: %r" % o["names"])
        # nor does one say what its Epic builds; its answers alone say what it does with a request
        for section in ("Scope", "Dependencies", "Risks & mitigations", "Out of scope", "Refinement notes"):
            held = "# S\n\n## %s\n\n%s\n%s\n\n## Data\n\nIt stays.\n" % (section, SAYS.rpartition("- Accepted")[0].rstrip("\n"), "- Refused for [[ACME-1-03]]: \"The till\n  opens\" — no\n  till does")
            answers = [n for n, ln in enumerate(held.split("\n")) if re.match(r"- (?:Accepted|Refused)|  (?:opens|till)", ln)]
            for settled, want in ((False, []), (True, answers)):
                got = living(held, settled=settled).split("\n")
                check([n for n, ln in enumerate(got) if ln.strip() and 4 <= n < len(got) - 5] == want and got[-2] == "It stays." and len(got) == len(held.split("\n")) and all(got[n] == held.split("\n")[n] for n in want),
                      "under %s, %s: %r" % (section, "the answers" if settled else "nothing", got))
        nested = "- [ ] Which till?\n  - %s\n  - and when\n- %s\n  - how it opens\n- It opens.\n" % (said["settled"][2:], said["asked"][2:])
        check([ln for ln in living(nested).split("\n") if ln] == ["- It opens."], "what stands under a request belongs to it, and a question goes on behind one: %r" % living(nested))
        check(all(d["key"] != "ACME-1-09" for d in o["documents"]) and
              sorted((b["key"], b["name"]) for b in o["background"]) == [("ACME-1-01", "epic.md"), ("ACME-1-09", "design.md"), ("ACME-1-09", "epic.md")], "the Epic it took over is there to be searched alone: %r" % o["background"])
        # a document says which of those above it have changed since it was written
        AT, OLD = "specifications/PRD-ACME-1-shop/", "---\nkind: %s\nupstreams:\n%s---\n\nACME-1-02 waits.\n"
        w = World(tmp, "older", {AT + "prd.md": "one\n", AT + "ard.md": "one\n", folder("02") + "/epic.md": "x"})
        blob = lambda path: w.git("rev-parse", "HEAD:" + path).strip()
        row = lambda path, b=None: "  - path: %s\n    blob: %s\n    version: null\n" % (path, b or blob(path))
        w.commit({folder("01") + "/epic.md": "---\nkey: ACME-1-01\nkind: epic\nupstreams:\n" + row(AT + "prd.md") + "---\n"})
        first, both = blob(AT + "prd.md"), row(AT + "prd.md") + row(AT + "ard.md") + row(folder("01") + "/epic.md")
        w.commit({folder("01") + "/specification.md": OLD % ("specification", both), folder("03") + "/specification.md": OLD % ("specification", both), folder("04") + "/specification.md": "ACME-1-02 waits.\n",
                  folder("05") + "/specification.md": OLD % ("specification", row(AT + "gone.md", first)), folder("06") + "/specification.md": OLD % ("specification", "  - of no form\n")})
        o = w.run()
        check([d["older"] for d in o["documents"]] == [[], [], None, [], None] and [(b["key"], b["older"]) for b in o["background"]][:1] == [("ACME-1-01", [])], "nothing above them has changed: %r" % o)
        w.commit({AT + "prd.md": "two\n"})
        w.commit({folder("03") + "/specification.md": OLD % ("specification", both + "accepted:\n" + row(AT + "prd.md"))})
        w.git("switch", "-q", "-c", "spec/ACME-1-07-x", "HEAD~2")
        w.commit({folder("07") + "/specification.md": OLD % ("specification", row(AT + "prd.md", first))})
        w.git("switch", "-q", "main")
        o = w.run()
        check([(d["state"], d["older"]) for d in o["documents"]] == [("merged", ["prd.md"]), ("merged", []), ("merged", None), ("merged", []), ("merged", None), ("branch", None)] and
              [(b["key"], b["older"]) for b in o["background"]][:1] == [("ACME-1-01", ["prd.md"])], "the PRD has, one of them took that in, and a branch is not judged: %r" % o)
        inner = World(tmp, "inner", {"docs/" + AT + "prd.md": "one\n", "docs/" + folder("02") + "/epic.md": "x"})
        inner.commit({"docs/" + folder("01") + "/specification.md": OLD % ("specification", row(AT + "prd.md", inner.git("rev-parse", "HEAD:docs/" + AT + "prd.md").strip()))})
        inner.commit({"docs/" + AT + "prd.md": "two\n"})
        check([d["older"] for d in inner.run(specs=os.path.join(inner.root, "docs"))["documents"]] == [["prd.md"]], "a path is told from the specs folder on")
        # what ends a matter without a question has to stand where it says, and to say it still
        OURS = ("---\nkey: ACME-1-02\nkind: epic\ntook_over: [ACME-1-09]\n---\n\n## Scope\n\n### In scope\n\n- The drawer is opened by a clerk who has signed in.\n- Asked of [[ACME-1-03]]: the price has two digits, in its epic.md.\n- Asked of [[ACME-1-01]]: the shop has a name, in its design.md.\n- Accepted for [[ACME-1-01]]: \"The till takes coins\" — \"The drawer takes the coins\"\n\n"
                "### Out of scope\n\n- A refund of a paid order is another Epic's.\n\n## Stories\n\n### [US#1]: The drawer \u2014 Superseded by [US#2], 2026-01-01\n\n- The drawer springs open by itself at noon every day.\n\n"
                "## Refinement notes\n\n- ACME-1-01 asks that the drawer rings when it opens.\n- [x] ACME-1-01 asked for a second drawer, and gets none here.\n")
        THEIRS = design("## Data flow\n\nThe slip is printed by the till at the counter, and the clerk tears it off by hand.\n\nThe till counts the coins of the day before it is closed.")
        w = World(tmp, "quotes", {folder("02") + "/epic.md": OURS, folder("01") + "/design.md": THEIRS, folder("03") + "/design.md": design("## Data flow\n\nThe price is read from the shelf by a camera."),
                                  folder("03") + "/epic.md": "---\nkey: ACME-1-03\nkind: epic\n---\n\n## Refinement notes\n\n- ACME-1-04 asks for a price in two currencies at once.\n- ACME-1-09 asks for the price of each single piece.\n"})
        w.git("switch", "-q", "-c", "design/ACME-1-01-x")
        w.commit({folder("01") + "/design.md": THEIRS + "\nThe drawer tells the till who has opened it, and when.\n"})
        w.git("switch", "-q", "main")
        w.run()
        with open(mine, "w", encoding="utf-8") as fh:
            fh.write(OURS)
        met = lambda quote, document="epic.md", more="": "met:\n  - { key: ACME-1-01, document: design.md, line: 1, what: \"x\", by: { document: %s, line: 1, quote: \"%s\"%s } }\n" % (document, quote, more)
        claim = lambda key, quote, holder="null", requested="null", state="merged": "claims:\n  - { own: { document: epic.md, line: 1, quote: \"The drawer is opened by a clerk who has signed in.\" }, key: %s, document: design.md, state: %s, line: 1, quote: \"%s\", what: \"x\", holder: %s, requested: %s }\n" % (key, state, quote, holder, requested)
        asked = lambda document, quote: "{ document: %s, line: 1, quote: \"%s\" }" % (document, quote)
        holds = lambda by, old: "held:\n  - { id: r-0123456789, work: whole, by: [%s], older: [%s] }\n  - { id: r-9876543210, work: none, by: [], older: [] }\n" % tuple(
            ", ".join("{ document: %s, line: 1, quote: \"%s\" }" % (document, words) for words, document in rows) for rows in (by, old))
        SLIP, CAMERA = "The slip is printed by the till at the counter", "The price is read from the shelf by a camera."
        for what, text, want in (
                ("a line in scope meets it", met("The drawer is opened by a clerk who has signed in."), []), ("one out of scope does", met("A refund of a paid order is another Epic's."), []),
                ("a ticked note does", met("ACME-1-01 asked for a second drawer, and gets none here."), []), ("a superseded story does not", met("The drawer springs open by itself at noon every day."), ["by"]),
                ("an open note, the request itself, does not", met("ACME-1-01 asks that the drawer rings when it opens."), ["by"]), ("what this Epic asks of another does not", met("Asked of [[ACME-1-01]]: the shop has a name, in its design.md."), ["by"]),
                ("the words of the Epic that asks do not", met(SLIP, "design.md", ", key: ACME-1-01"), ["by"]), ("nor by its document's name with its key", met(SLIP, "ACME-1-01 design.md"), ["by"]),
                ("words left out, in order", met("The drawer is … who has signed in."), []), ("in another order", met("who has signed in … The drawer is opened"), ["by"]), ("single words", met("drawer … opened … by … clerk … signed … in"), ["by"]),
                ("pieces of two passages", met("The drawer is opened … is another Epic's"), ["by"]),
                ("a passage said to be merged", "assigned:\n  - { key: ACME-1-01, document: design.md, state: merged, line: 1, quote: \"%s\", what: \"x\", fits: null }\n" % SLIP, []),
                ("one that stands on the branch alone", "assigned:\n  - { key: ACME-1-01, document: design.md, state: merged, line: 1, quote: \"The drawer tells the till who has opened it\", what: \"x\", fits: null }\n", ["quote"]),
                ("and is said to", "assigned:\n  - { key: ACME-1-01, document: design.md, state: \"design/ACME-1-01-x\", line: 1, quote: \"The drawer tells the till who has opened it\", what: \"x\", fits: null }\n", []),
                ("the holder's own words", claim("ACME-1-03", CAMERA, "ACME-1-03"), []), ("another's, for the holder", claim("ACME-1-01", SLIP, "ACME-1-03"), ["quote"]), ("no holder", claim("ACME-1-01", SLIP), []),
                ("requested in this Epic's document", claim("ACME-1-01", SLIP, requested=asked("epic.md", "Asked of [[ACME-1-01]]: the shop has a name")), []), ("of somebody else", claim("ACME-1-01", SLIP, requested=asked("epic.md", "Asked of [[ACME-1-03]]: the price has two digits")), ["requested"]),
                ("requested in the sibling's note, by a key this Epic had", claim("ACME-1-03", CAMERA, requested=asked("ACME-1-03 epic.md", "ACME-1-09 asks for the price of each single piece.")), []),
                ("by somebody else", claim("ACME-1-03", CAMERA, requested=asked("ACME-1-03 epic.md", "ACME-1-04 asks for a price in two currencies at once.")), ["requested"]),
                ("an answer of this Epic's own does", met("Accepted for [[ACME-1-01]]: … takes the coins"), []),
                ("requested by its id, with no quotation", claim("ACME-1-01", SLIP, requested="{ id: r-0123456789 }"), []),
                ("what holds a request whole", holds([("The drawer is opened by a clerk who has signed in.", "epic.md")], []), []), ("held by nothing", "held:\n  - { id: r-0123456789, work: none, by: [], older: [] }\n", []),
                ("a part of the work, quoted from where it stands", holds([("The drawer is opened by a clerk who has signed in.", "epic.md")], []).replace("work: whole", "work: part"), []),
                ("a part of it, in words that stand nowhere", holds([("The drawer is opened by nobody at all today.", "epic.md")], []).replace("work: whole", "work: part"), ["by"]),
                ("work that a design alone holds, in a run that has none", holds([("The drawer tells the till who has opened it", "design.md")], []), ["by"]),
                ("two quotations in one list, one of them not there", holds([("The drawer is opened by a clerk who has signed in.", "epic.md"), ("The drawer is opened by a robot who has signed in.", "epic.md")], []), ["by"]),
                ("two lists, and a quotation of each not there", holds([("The drawer is opened by nobody at all today.", "epic.md")], [("A refund of a paid order is another Epic's.", "epic.md"), ("A refund of a paid order is no Epic's.", "epic.md")]), ["by", "older"]),
                ("what is out of scope holds nothing, and leaves it out", holds([("A refund of a paid order is another Epic's.", "epic.md")], [("A refund of a paid order is another Epic's.", "epic.md")]), ["by"]),
                ("nor does an answer", holds([("Accepted for [[ACME-1-01]]: … takes the coins", "epic.md")], []), ["by"]), ("nor another Epic's document", holds([(SLIP, "design.md")], [(SLIP, "design.md")]), ["by", "older"])):
            got = [b["what"] for b in quote(text)["not_there"]]
            check(got == want, "%s: %r" % (what, got))
        # a request that takes something away is no detail of the line it is laid under
        given = lambda words, fits: "assigned:\n  - { key: ACME-1-01, document: design.md, state: merged, line: 1, quote: \"%s\", what: \"it is not there yet\", fits: %s }\n" % (words, asked("epic.md", "The drawer is opened by a clerk who has signed in.") if fits else "null")
        for words, fits, want in (("the drawer also shows the hour", True, 0), ("the drawer names the clerk, in German or English", True, 0), ("the note on the drawer has a denomination", True, 0), ("the drawer is refused after the till is closed", True, 1), ("Only the keeper opens the drawer", True, 1),
                                  ("the drawer doesn\u2019t open on a Sunday", True, 1), ("a clerk opens it at most twice", True, 1), ("the drawer stays shut until noon", True, 1), ("the drawer is refused after the till is closed", False, 0)):
            got = quote(given(words, fits))["limits"]
            check(len(got) == want and all(g["quote"] == words and g["key"] == "ACME-1-01" for g in got), "%r under a line of ours, %s: %r" % (words, fits, got))
        for front, want in (("took_over:\n  - ACME-1-09\n  - \"ACME-1-10\"\nassignee: ACME-1-11", ["ACME-1-09", "ACME-1-10"]), ("took_over: ACME-1-09", ["ACME-1-09"]), ("took_over:", []), ("title: took_over ACME-1-09", []), ("took_over: [] # ACME-1-09", [])):
            check(took_over("---\n%s\n---\n\ntook_over: ACME-1-12\n" % front) == want, "%r says %r" % (front, took_over("---\n%s\n---\n" % front)))
        # a threat that one line is said to rule out here: by its own form, on a design with siblings and on one without
        home = os.path.join(tmp, "nowhere")
        os.mkdir(home)
        put_ = lambda name, text: (open(os.path.join(home, name), "w", encoding="utf-8").write(text), os.path.join(home, name))[1]
        spec = put_("specification.md", "---\nkey: ACME-1-02\n---\n\n# S\n\n## Scope\n\n**Out of scope**\n\n- The clerk sees no page for a refund.\n- Gift cards belong to [[ACME-1-04]].\n\n## Stories\n\n### [US01]: Pay \u2014 Superseded by [US02], 2026-01-01\n\n- Nobody pays in coins here.\n\n### [US02]: Pay\n\n- [AC03] The till takes no coins from anybody,\n  at no hour.\n- [AC04] The clerk counts the coins of the day at closing time.\n\n## Open questions\n\n- [ ] Is there a till at all?\n")
        ard = put_("ard.md", "# A\n\n## Architecture decisions\n\n### [AD#1]: Old\n\n- **Rule:** no mail leaves the shop.\n- **Superseded by:** [AD#2]\n\n### [AD#2]: New\n\n- **Rule:** the shop sends no mail to anybody but the owner.\n")
        code = put_("till.py", "def take(coin):\n    raise Closed()  # the till takes no coin\n\n")
        shop = put_("threat-model.md", "# M\n\n## Threats\n\n" + "\n".join("### [TH#%d]: T%d\n\n- **Where:** shop\n- **Threat:** attacker: a; action: b%d; asset: c\n- **Disposition:** Deferred to design: d\n" % (n, n, n) for n in range(1, 15)))
        says, rows = put_("built", "a till\n"), lambda *items: put_("sorted", "\n".join("[[ACME-1]] [TH#%d] | nowhere | %s:%d | %s" % item for item in items) + "\n")
        empty = os.path.join(home, "run")
        os.mkdir(empty)
        run_ = lambda *args: json.loads(subprocess.run([sys.executable, os.path.abspath(__file__), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout or b"{}")
        laid = lambda path, where: run_("pair", *where, "--sorted", path, "--interfaces", says, "--model", "ACME-1=" + shop)
        # whose line it may be, and what is no line of it
        lines_ = os.path.join(home, "lines")
        def file_(name, text):
            at = os.path.join(lines_, name)
            os.makedirs(os.path.dirname(at), exist_ok=True)
            with open(at, "w", encoding="utf-8") as fh:
                fh.write(text)
            return at
        SPEC = "---\nkind: specification\nkey: %s\n---\n\n# S\n\n## Scope\n\n- The shop's web shows no refund form.\n"
        own, other = SPEC % "ACME-1-02", SPEC % "ACME-1-03"
        ITEMS = "# S\n\n## Stories\n\n### [U01]: Pay\n\n- [AC02] No refund form is shown in the web.\n- ~~[AC03] No refund form is shown at the till.~~\n\n<!-- No refund form is shown\n  by mail. -->\n\n```\nNo refund form is shown in a fence.\n```\n\n## Engineering review\n\n- [x] No refund form is shown, as asked.\n\n<!-- No refund form, and no end\n\n- [AC04] No refund form is shown to a guest.\n"
        OLD = "---\nkey: ACME-1\n---\n\n## Architecture decisions\n\n### [AD#1]: Old\n\n**Rule:** the shop sends no mail.\n\n**%s** %s\n\n### [AD#2]: New\n\n**Rule:** the shop sends no mail to a guest.\n"
        ASKS = "# S\n\n## Scope\n\n- Asked of [[ACME-1-03]]: drop <!-- the web form, in its design.md.\n  - No refund form is shown to a child.\n\n- No refund form is shown in the web.\n\n<!-- No refund form is shown\n  by mail. -->\n"
        ours, whose, ended, item = "only this design's specification, an ARD that binds it or its code can rule a threat out", "that document is another Epic's", "that decision was superseded or withdrawn", "that line is no longer in force, or is a question or a note"
        elsewhere = "the place given names another item than the one the line is of"
        P_ = "PRD-ACME-1-shop/"
        for what, name, text, at, place, epic, want in (
                ("this specification", P_ + "EPIC-ACME-1-02-refunds/specification.md", own, 10, "x", "ACME-1-02", None), ("in a folder renamed since", P_ + "EPIC-ACME-1-02-404-money-back/specification.md", own, 10, "x", "ACME-1-02", None), ("in one of an older form", P_ + "ACME-1-02-refunds/specification.md", own, 10, "x", "ACME-1-02", None),
                ("one that says no key", P_ + "EPIC-ACME-1-02-404-none/specification.md", "\n" * 9 + "- The shop's web shows no refund form.\n", 10, "x", "ACME-1-02", None), ("a copy read at a ref", "copy/specification.md", own, 10, "x", "ACME-1-02", None),
                ("the PRD's specification", P_ + "specification.md", SPEC % "ACME-1", 10, "x", "ACME-1-02", None), ("the same for the PRD's design", P_ + "specification.md", SPEC % "ACME-1", 10, "x", None, None), ("the ARD of a BRD above it", "BRD-SHOP-7-all/ard.md", SPEC % "SHOP-7", 10, "x", "ACME-1-02", None),
                ("an area's ARD", P_ + "ard-pay\u00f6.md", SPEC % "ACME-1", 10, "x", "ACME-1-02", None), ("code", "shop/EPIC-ACME-1-03/till.py", "x = 1  # none\n", 1, "x", "ACME-1-02", None),
                ("another Epic's", P_ + "EPIC-ACME-1-03-mail/specification.md", other, 10, "x", "ACME-1-02", whose), ("a copy of it", "copy-3/specification.md", other, 10, "x", "ACME-1-02", whose), ("its ARD", P_ + "EPIC-ACME-1-03-mail/ard.md", other, 10, "x", "ACME-1-02", whose), ("in a folder of an older form", P_ + "ACME-1-03-mail/specification.md", other, 10, "x", "ACME-1-02", whose),
                ("one that says no key, by its folder", P_ + "EPIC-ACME-1-03-none/specification.md", "\n" * 9 + "- x y\n", 10, "x", "ACME-1-02", whose), ("an Epic's, for the PRD's design", P_ + "EPIC-ACME-1-03-mail/specification.md", other, 10, "x", None, whose),
                ("an archived copy", P_ + "EPIC-ACME-1-02-refunds/revisions/specification.md", own, 10, "x", "ACME-1-02", ours), ("one by its archive's name", P_ + "ard_20260101.md", own, 10, "x", "ACME-1-02", ours), ("a seed", P_ + "ard-seed.md", own, 10, "x", "ACME-1-02", ours), ("the design's own draft", "copy/design.md", own, 10, "x", "ACME-1-02", ours),
                ("the run's session file", "copy/_design-session.md", own, 10, "x", "ACME-1-02", ours), ("the copy a run of siblings makes", "copy/ACME-1-03-specification.md", other, 10, "x", "ACME-1-02", ours), ("the PRD", P_ + "prd.md", SPEC % "ACME-1", 10, "x", "ACME-1-02", ours),
                ("a decision superseded, its mark with no bullet", "a/ard.md", OLD % ("Superseded by:", "[AD#2]"), 9, "ard.md [AD#1]", "ACME-1-02", ended), ("one withdrawn", "b/ard.md", OLD % ("Withdrawn:", "moot"), 9, "ard.md [AD#1]", "ACME-1-02", ended), ("the one behind it", "a/ard.md", OLD % ("Superseded by:", "[AD#2]"), 15, "ard.md [AD#2]", "ACME-1-02", None),
                ("a criterion by its story's place", "c/specification.md", ITEMS, 7, "specification.md [U01]/[AC02]", "ACME-1-02", None), ("with no id in the place", "c/specification.md", ITEMS, 7, "specification.md, Stories", "ACME-1-02", None), ("with another's", "c/specification.md", ITEMS, 7, "specification.md [AC77]", "ACME-1-02", elsewhere), ("a line of no item, with one", "d/specification.md", own, 10, "specification.md [AC77]", "ACME-1-02", elsewhere),
                ("a row of a table", "e/specification.md", "# S\n\n| Id | What |\n|---|---|\n| [AC02] | No refund form is shown. |\n", 5, "specification.md [AC02]", "ACME-1-02", None), ("an ARD's by its folder's key", P_ + "ard.md", OLD % ("Withdrawn:", "moot"), 15, "[[ACME-1]] ard.md [AD#2]", "ACME-1-02", None),
                ("another PRD's specification", "f/specification.md", SPEC % "ACME-2", 10, "x", "ACME-1-02", whose), ("a copy of its Epic's", "g/specification.md", SPEC % "ACME-2-03", 10, "x", "ACME-1-02", whose),
                ("one struck through", "c/specification.md", ITEMS, 8, "x", "ACME-1-02", item), ("a remark", "c/specification.md", ITEMS, 11, "x", "ACME-1-02", "that line is empty or not there"), ("a code block", "c/specification.md", ITEMS, 14, "x", "ACME-1-02", item), ("a note that was ticked", "c/specification.md", ITEMS, 19, "x", "ACME-1-02", item),
                ("behind a remark nobody closed", "c/specification.md", ITEMS, 23, "x", "ACME-1-02", "that line is empty or not there"),
                ("behind a request whose words open a remark", "h/specification.md", ASKS, 8, "x", "ACME-1-02", None), ("what stands beneath it", "h/specification.md", ASKS, 6, "x", "ACME-1-02", item), ("a remark behind it", "h/specification.md", ASKS, 10, "x", "ACME-1-02", "that line is empty or not there")):
            got = laid(rows((1, file_(name, text), at, place)), ("--folder", empty, *(("--epic", epic) if epic else ())))
            check(([r["why"].partition(", since ")[0] for r in got["refused"]], got["count"]) == (([want], 0) if want else ([], 1)), "%s: %r" % (what, got))
        w = World(tmp, "nowhere-siblings", {folder("02") + "/epic.md": "---\nkey: ACME-1-02\nkind: epic\n---\n", folder("04") + "/epic.md": "---\nkey: ACME-1-04\nkind: epic\n---\n\nx\n"})
        w.run()
        for where in (("--index", w.index), ("--folder", empty)):
            got = laid(rows((1, spec, 11, "specification.md, Out of scope"), (2, spec, 11, "specification.md, Out of scope"), (3, spec, 23, "specification.md [AC03]"), (4, ard, 12, "ard.md [AD#2]"), (5, code, 2, "till.py:2 @ abc"), (6, spec, 18, "a"), (7, spec, 28, "b"), (8, ard, 7, "c"), (9, spec, 9999, "d"), (10, spec, 7, "e"),
                            (11, spec, 22, "specification.md [AC03]"), (12, spec, 22, "specification.md [AC03]"), (13, spec, 22, "specification.md [AC03]"), (1, spec, 11, "f"), (99, spec, 11, "g")), where)
            check((got["count"], {r["ref"][-6:].strip(): r["why"] for r in got["refused"]}) == (8, {"[TH#6]": "that line is no longer in force, or is a question or a note", "[TH#7]": "that line is no longer in force, or is a question or a note", "[TH#8]": "that decision was superseded or withdrawn",
                  "[TH#9]": "that line is empty or not there", "TH#10]": "that line is a heading", "[TH#1]": "it stands in the list twice", "TH#99]": "no model given holds it"}), "a line that cannot rule anything out is refused: %r" % got)
            with open(got["pairs"], encoding="utf-8") as fh:
                laid_out = fh.read()
            check("it arises nowhere here, since this line rules it out" in laid_out and "- Its words (specification.md, Out of scope, line 11): Scope / - The clerk sees no page for a refund." in laid_out and "- The whole document: " + code in laid_out and "at no hour" in laid_out, "each is laid beside its line: %r" % laid_out)
            said = put_("reply", "\n".join("[[ACME-1]] [TH#%d] | %s" % row for row in ((1, "holds | The clerk sees no page for a refund."), (2, "holds | The clerk sees no page for a refund."), (3, "holds | The till takes no coins from anybody"), (4, "cannot tell | whether the owner's mail can be forged"),
                                                                                       (5, "holds | the till takes no coin here"), (11, "cannot tell | whether the owner's mail can be forged"), (12, "cannot tell | whether the owner's mail can be forged"), (13, "holds | The clerk counts the coins of the day at closing time."))) + "\n")
            got = run_("judge", *where, "--reply", said)
            check([(g["place"], [t["ref"][-6:] for t in g["threats"]], g["disposition"]) for g in got["nowhere"]] == [("specification.md, Out of scope", ["[TH#1]", "[TH#2]"], "Not this design's \u2014 does not arise: \u201cThe clerk sees no page for a refund.\u201d (specification.md, Out of scope)"),
                  ("specification.md [AC03]", ["[TH#3]"], "Not this design's \u2014 does not arise: \u201c[AC03] The till takes no coins from anybody, at no hour.\u201d (specification.md [AC03])")], "those one line rules out stand together, and none is taken: %r" % got)
            check((got["holds"], [[t["ref"][-6:] for t in r["threats"]] for r in got["rest"]], [a["ref"][-6:] for a in got["again"]]) == (0, [["[TH#4]"], ["TH#11]"], ["TH#12]"]], ["[TH#5]", "TH#13]"]), "what is not borne out stands by itself, also for one reason, and so do words of another line: %r" % got)
            with open(got["list"], encoding="utf-8") as fh:
                check("## Arise nowhere here, by specification.md, Out of scope" in fh.read(), "the list has them under their line")
            laid(rows((5, code, 2, "till.py:2 @ abc"), (2, spec, 23, "specification.md [AC03]")), where)
            got = run_("judge", *where, "--reply", put_("reply", "[[ACME-1]] [TH#5] | holds | raise Closed()  # the till takes no coin\n[[ACME-1]] [TH#2] | does not hold | this design | it is a refund\n"))
            check([[t["ref"][-6:] for t in g["threats"]] for g in got["nowhere"]] == [["[TH#1]"], ["[TH#3]"], ["[TH#5]"]] and [a["ref"][-6:] for a in got["again"]] == ["TH#13]"] and [r["answer"] for r in got["rest"]] == [None, None, None, "this design"], "a second look keeps the first one's: %r" % got)
        got = laid(rows((1, spec, 12, "x")), ("--index", w.index))
        check([r["why"] for r in got["refused"]] == ["that line names [[ACME-1-04]], whose own document has to show whose the threat is"], "a line that gives it to another Epic: %r" % got)
        for what, where in (("one place, not two", ("--index", w.index, "--folder", empty)), ("a key beside an index", ("--index", w.index, "--epic", "ACME-1-02")), ("a key that is none", ("--folder", empty, "--epic", "x"))):
            check(laid(rows((1, spec, 11, "x")), where) == {}, what)
        w.commit({folder("04") + "/design.md": design("## Threat review\n\n" + ENTRY % (1, "x", "[[ACME-1]] [TH#14]", "Not this design's \u2014 the interface it attacks is not built by this design: [[ACME-1-02]] builds it"))})
        w.run()
        check([r["why"] for r in laid(rows((14, spec, 11, "x"), (2, spec, 11, "x")), ("--index", w.index))["refused"]] == ["a sibling's design gives it to this Epic"], "one another design hands to this Epic")
        w = World(tmp, "alone", {folder("02") + "/epic.md": "x\n"})
        o = w.run()
        check((o["documents"], o["names"], o["shared"], o["threats"]) == ([], [], [], []), "an Epic alone: %r" % o)
        # a link is no document
        os.symlink("/etc/hosts", os.path.join(w.root, folder("02"), "x"))
        os.makedirs(os.path.join(w.root, folder("07")))
        os.symlink("/etc/hosts", os.path.join(w.root, folder("07"), "design.md"))
        w.commit({})
        check(w.run()["documents"] == [], "a symbolic link is no document")
        # no read runs a program the repository's configuration names
        h = World(tmp, "hostile", {folder("02") + "/design.md": design("## Data flow\n\n- One.\n"), folder("03") + "/design.md": design("## Data flow\n\n- ACME-1-02 first.\n")})
        signed = h.git("cat-file", "commit", "HEAD").replace("\n\n", "\ngpgsig -----BEGIN PGP SIGNATURE-----\n \n x\n -----END PGP SIGNATURE-----\n\n", 1)
        sha = subprocess.run(["git", "-C", h.root, "hash-object", "-t", "commit", "-w", "--stdin"], input=signed.encode(), check=True, stdout=subprocess.PIPE).stdout.decode().strip()
        h.git("reset", "-q", "--soft", sha)
        h.git("switch", "-q", "-c", "design/ACME-1-03-x")
        h.commit({folder("03") + "/design.md": design("## Data flow\n\n- ACME-1-02 second.\n")})
        h.git("switch", "-q", "main")
        ran_, stub = os.path.join(tmp, "program-ran"), os.path.join(tmp, "stub")
        with open(stub, "w") as fh:
            fh.write("#!/bin/sh\n: > '%s'\nexit 1\n" % ran_)
        os.chmod(stub, 0o755)
        for k, v in (("core.fsmonitor", stub), ("diff.external", stub), ("log.showSignature", "true"), ("gpg.program", stub), ("filter.x.clean", stub), ("filter.x.smudge", stub)):
            h.git("config", k, v)
        o = h.run()
        check(not os.path.exists(ran_) and o["fetched"] is None and len(o["names"]) == 2, "an inert read: %r" % o)
        ask = ("log", "-1", "--format=%H", "--find-object=" + git(h.root, "rev-parse", "main:" + folder("03") + "/design.md").strip(), "main", "--", PRD.rstrip("/"))
        check(git(h.root, *ask) == sha + "\n" and not os.path.exists(ran_), "the read that showed a signature")
        h.git(*ask)
        check(os.path.exists(ran_), "plain git runs it there, or this shows nothing")
        # What collect lays out: by what each other Epic is judged, and the rules that bind this one
        def held_in(path):
            with open(path, encoding="utf-8") as fh:
                return fh.read()
        EPIC = "---\nkey: ACME-1-%s\nkind: epic\n%s---\n\n# %s\n\n## Scope\n\n### In scope\n\n- %s\n"
        ARD = ("---\nkind: ard\n---\n\n# The shop\n\n## Architecture decisions\n\n### [AD#1]: Old columns\n\n- **Binds:** every Epic\n- **Prevents:** a lost report\n- **Rule:** ACME-1-04 removes each column.\n- **Superseded by:** [AD#2] \u2014 no one Epic does\n\n"
               "### [AD#2]: Columns\n\n- **Binds:** LIVE each Epic that\n  changes a table LIVE\n- **Prevents:** two owners\n- **Rule:** LIVE no column goes at once:\n  1. it is empty first LIVE;\n  - **Rule of thumb:** a month LIVE.\n- **Alternatives:**\n  - Dropping it.\n\n"
               "### [AD#3]: Mail\n\n**Rule:** the shop sends no mail.\n\n**Withdrawn:** moot\n\n## Contracts\n\n| Interface | AD |\n|---|---|\n| orders | [AD#2] |\n\n## Engineering review\n\n### [AD#9]: A note\n\n- **Rule:** none.\n")
        w = World(tmp, "laid", {PRD + "ard.md": ARD, folder("02") + "/epic.md": EPIC % ("02", "took_over: [ACME-1-09]\n", "Prices", "The price."), folder("02") + "/ard-web.md": ARD.replace("no column", "no page"),
                                folder("01") + "/epic.md": EPIC % ("01", "", "Order  intake", "The order."), folder("01") + "/specification.md": "# S\n\n## Scope\n\nOrders.\n", folder("01") + "/design.md": design("## Data flow\n\nBuilt."),
                                folder("01") + "/ard-api.md": ARD, folder("01") + "/ard-seed.md": ARD, folder("01") + "/implementation.md": "# Built\n", folder("03") + "/epic.md": EPIC % ("03", "", "Old stock", "Old columns."),
                                folder("08") + "/epic.md": EPIC % ("08", "", "Gone", "Nothing."), folder("09") + "/epic.md": EPIC % ("09", "", "Tills", "The till.")})
        w.git("branch", "spec/ACME-1-08-old")
        w.commit({folder("08") + "/epic.md": None})
        w.git("switch", "-q", "-c", "epics/archive")
        w.commit({folder("05") + "/epic.md": EPIC % ("05", "", "Archive", "What is old."), PRD + "ard.md": ARD.replace("## Contracts", "### [AD#4]: New\n\n- **Rule:** LIVE only on a branch.\n\n## Contracts")})
        w.git("update-ref", "refs/remotes/origin/epics/archive", "HEAD")
        w.commit({folder("05") + "/design.md": design("## Data flow\n\nLater."), folder("03") + "/epic.md": EPIC % ("03", "", "Older stock", "Every column.")})
        w.git("switch", "-q", "main")
        w.git("switch", "-q", "spec/ACME-1-08-old")
        w.commit({folder("01") + "/specification.md": "# S\n\n## Scope\n\nMore orders.\n"})
        w.git("switch", "-q", "main")
        o, first = w.run(), w.index
        shape = lambda o: [(e["key"][-2:], e["title"], [(d["name"], d["branch"], d["local"]) for d in e["documents"]], "left_out" in e) for e in o["epics"]]
        want = [("01", "Order intake", [("epic.md", None, False), ("specification.md", None, False), ("design.md", None, False), ("ard-api.md", None, False), ("specification.md", "spec/ACME-1-08-old", True)], False),
                ("03", "Old stock", [("epic.md", None, False), ("epic.md", "epics/archive", True)], False), ("05", "Archive", [("design.md", "epics/archive", True), ("epic.md", "origin/epics/archive", False)], False),
                ("08", None, [], False), ("09", "Tills", [("epic.md", None, False)], False)]
        check(shape(o) == want, "What collect lays out: a built Epic, one with an ARD of an area, a draft, one that the default branch has lost, and one that this Epic took over: %r" % shape(o))
        check([(r["of"], r["name"], r["branch"], r["local"]) for r in o["rules"]] == [("prd", "ard.md", None, False), ("prd", "ard.md", "origin/epics/archive", False), ("own", "ard-web.md", None, False)],
              "What collect lays out: the rules of the PRD, those that a branch has changed beside them, and this Epic's own: %r" % o["rules"])
        check(o["unread"] == [], "What collect lays out: nothing was left out: %r" % o["unread"])
        copies = [d["copy"] for e in o["epics"] for d in e["documents"]] + [r["copy"] for r in o["rules"]]
        check(len(set(copies)) == len(copies) and all(re.fullmatch(r"\d+-(?:epic|specification|design|ard)\.md", os.path.basename(c)) and os.path.dirname(c) == os.path.realpath(os.path.dirname(w.index)) for c in copies), "[DT#28]: a number and a fixed name: %r" % copies)
        for r, source in zip(o["rules"], (ARD, ARD.replace("## Contracts", "### [AD#4]: New\n\n- **Rule:** LIVE only on a branch.\n\n## Contracts"), ARD.replace("no column", "no page"))):
            kept = held_in(r["copy"]).split("\n")
            want_ = [ln if "LIVE" in ln or ln in ("### [AD#2]: Columns", "### [AD#4]: New") else "" for ln in source.split("\n")]
            check(kept == want_, "What collect lays out, [DT#32]: the live rules alone, each at its line: %r" % [ln for ln in kept if ln])
        check("Every column." in held_in(o["epics"][1]["documents"][1]["copy"]) and "Old columns." in held_in(o["epics"][1]["documents"][0]["copy"]), "What collect lays out: each copy holds the text of its own branch")
        again = w.run("--since", first)
        check((again["documents"], again["background"]) == ([], []) and shape(again) == want and len(again["rules"]) == 3, "What collect lays out: whole whatever --since says: %r" % shape(again))
        # the same in specs that are a folder of a larger repository, saved with a byte order mark and the line ends of Windows; beside them, outside, the same paths
        windows = lambda text: "\ufeff" + text.replace("\n", "\r\n")
        inside = {PRD + "ard.md": ARD, folder("02") + "/epic.md": EPIC % ("02", "", "Prices", "The price."), folder("02") + "/ard-web.md": ARD.replace("no column", "no page"),
                  folder("01") + "/epic.md": EPIC % ("01", "", "Order intake", "The order."), folder("01") + "/specification.md": "# S\n\n## Scope\n\nOrders.\n"}
        deep = World(tmp, "deep", dict({"docs/specs/" + path: windows(text) for path, text in inside.items()}, **{PRD + "ard.md": ARD.replace("LIVE", "OUTSIDE"), folder("07") + "/epic.md": EPIC % ("07", "", "Decoy", "Nothing.")}))
        deep.git("switch", "-q", "-c", "epics/archive")
        deep.commit({"docs/specs/" + folder("05") + "/epic.md": windows(EPIC % ("05", "", "Archive", "What is old."))})
        deep.git("switch", "-q", "main")
        o = deep.run(specs=os.path.join(deep.root, "docs", "specs"))
        check(shape(o) == [("01", "Order intake", [("epic.md", None, False), ("specification.md", None, False)], False), ("05", "Archive", [("epic.md", "epics/archive", True)], False)],
              "What collect lays out: below the top of a repository, the Epics of the specs alone: %r" % shape(o))
        check([(r["of"], r["name"], r["branch"]) for r in o["rules"]] == [("prd", "ard.md", None), ("own", "ard-web.md", None)] and o["unread"] == [], "What collect lays out: below the top of a repository, the rules: %r %r" % (o["rules"], o["unread"]))
        for r, source in zip(o["rules"], (ARD, ARD.replace("no column", "no page"))):
            kept = held_in(r["copy"]).split("\n")
            want_ = [ln if "LIVE" in ln or ln == "### [AD#2]: Columns" else "" for ln in source.split("\n")]
            check(kept == want_, "What collect lays out, [DT#32]: the live rules alone of a document with the line ends of Windows: %r" % [ln for ln in kept if ln])
        # Limits of the comparison: the 100 newest branches that change something in the PRD's folder, and no document over the limit
        noon, big = 1772366400, "x" * (LARGEST + 1)
        w = World(tmp, "limits", {folder("02") + "/epic.md": EPIC % ("02", "", "Prices", "The price."), folder("01") + "/epic.md": EPIC % ("01", "", "Orders", "The order."), folder("01") + "/design.md": big, folder("03") + "/epic.md": EPIC % ("03", "", "Old stock", "Old columns.")})
        few = {"refs/heads/spec/oldest": (noon, {folder("07") + "/epic.md": EPIC % ("07", "", "Late", "Nothing."), folder("03") + "/specification.md": "# S\n\nACME-1-02 waits.\n"}),
               "refs/heads/spec/newest": (noon + 999, {folder("03") + "/specification.md": "# S\n\nACME-1-02 is first.\n"})}
        def counted(root):
            """What lay_out() gives, and the calls of git that it takes."""
            global _git
            asked_git, made = _git, []
            def counting(root, *args, **kw):
                made.append(args[0])
                return asked_git(root, *args, **kw)
            sha = git(root, "rev-parse", "main").strip()
            found = open_branches(root, sha, [PRD.rstrip("/")])
            _git = counting
            try:
                return lay_out(root, [PRD.rstrip("/")], "ACME-1-02", [folder("02")], found, lambda name, text: name), made
            finally:
                _git = asked_git
        w.refs(few)
        once = counted(w.root)[1]
        w.refs(dict({"refs/heads/design/n%03d" % n: (noon + n, {folder("02") + "/design.md": design("## Data flow\n\n%d." % n), folder("04") + "/epic.md": EPIC % ("04", "", "Four", n)}) for n in range(1, 100)},
                    **{"refs/heads/epics/far%03d" % n: (noon + 500 + n, {"specifications/PRD-ACME-2-y/prd.md": "%d\n" % n}) for n in range(150)}))
        (epics, _, _), many = counted(w.root)
        check(once == many and 0 < len(once) < 12 and len(next(e for e in epics if e["key"] == "ACME-1-04")["documents"]) == 99, "Limits of the comparison: as many calls of git for 251 branches as for two: %r %r" % (once, many))
        o, first = w.run(), w.index
        check([(d["key"], d["name"], d["branch"]) for d in o["documents"] if d["key"] in ("ACME-1-01", "ACME-1-03", "ACME-1-07")] == [("ACME-1-03", "specification.md", "spec/newest"), ("ACME-1-03", "epic.md", None)], "Limits of the comparison: `documents` keeps them too: %r" % [d["branch"] for d in o["documents"]])
        beyond = {"name": None, "branch": "spec/oldest", "reason": BEYOND}
        check([(e["key"], [d["name"] for d in e["documents"]][:3], e.get("left_out")) for e in o["epics"] if e["key"] != "ACME-1-04"] == [
            ("ACME-1-01", ["epic.md"], [{"name": "design.md", "branch": None, "reason": LARGE}]), ("ACME-1-03", ["epic.md", "specification.md"], [beyond]), ("ACME-1-07", [], [beyond])],
            "Limits of the comparison: whose documents were left out, and why, and every other merged one is there: %r" % [e for e in o["epics"] if e["key"] != "ACME-1-04"])
        named = [{"key": None, "name": None, "state": "branch", "branch": "spec/oldest", "reason": BEYOND}, {"key": "ACME-1-01", "name": "design.md", "state": "merged", "branch": None, "reason": LARGE}]
        check(o["unread"] == named, "Limits of the comparison: each is named once, and no branch of another PRD: %r" % o["unread"])
        o = w.run("--since", first)
        check(o["documents"] == [] and [u["branch"] for u in o["unread"]] == ["spec/oldest", None], "Limits of the comparison: also where no other document is there: %r" % o["unread"])
        # a link in the place of a document, and a folder of an Epic that git cannot list
        w = World(tmp, "lost", {folder("02") + "/epic.md": "x", folder("01") + "/epic.md": EPIC % ("01", "", "Orders", "The order.")})
        os.symlink("epic.md", os.path.join(w.root, folder("01"), "specification.md"))
        w.commit({})
        w.git("switch", "-q", "-c", "design/broken")
        w.commit({folder("01") + "/design.md": design("## Data flow\n\nLost.")})
        t = w.git("rev-parse", "HEAD:" + folder("01")).strip()
        w.git("switch", "-q", "main")
        os.remove(os.path.join(w.root, ".git", "objects", t[:2], t[2:]))
        o = w.run()
        check([(e["key"], [d["name"] for d in e["documents"]], e["left_out"]) for e in o["epics"]] == [("ACME-1-01", ["epic.md"], [{"name": "specification.md", "branch": None, "reason": LINK}, {"name": None, "branch": "design/broken", "reason": UNLISTED}])] and
              [(u["key"], u["name"], u["branch"], u["reason"]) for u in o["unread"]] == [(None, None, "design/broken", UNLISTED), ("ACME-1-01", "specification.md", None, LINK)], "Limits of the comparison: what cannot be read is named: %r %r" % (o["epics"], o["unread"]))
        # Names from Git: what somebody calls a branch, a folder or a file is data
        w = World(tmp, "names", {folder("02") + "/epic.md": EPIC % ("02", "", "Prices", "The price.")})
        w.git("config", "core.ignorecase", "false")  # else git on a Mac takes two names for one that differ in case alone
        ODD, SAID = "EPIC-ACME-1-05-$(touch pwned) a'b\";..c", "spec/$(touch${IFS}pwned);'a\".b"
        w.refs({"refs/heads/main": (noon, {PRD + ODD + "/epic.md": EPIC % ("05", "", "`Odd` $(touch pwned)", "merged"), PRD + ODD + "/ard-'$(touch pwned) x.md": ARD, PRD + "EPIC-ACME-1-06-case/epic.md": "lower\n", PRD + "EPIC-ACME-1-06-CASE/epic.md": "upper\n"})})
        w.refs({"refs/heads/one": (noon + 1, {PRD + ODD + "/design.md": "one\n"}), "refs/heads/two": (noon + 2, {PRD + ODD + "/design.md": "two\n"}), "refs/heads/odd": (noon + 3, {PRD + ODD + "/design.md": "odd\n"})})
        w.git("pack-refs", "--all")
        packed = ["%s refs/heads/%s\n" % (w.git("rev-parse", "refs/heads/" + was).strip(), name) for was, name in (("main", "main"), ("one", "spec/Case"), ("two", "spec/case"), ("odd", SAID))]
        with open(os.path.join(w.root, ".git", "packed-refs"), "w", encoding="utf-8") as fh:  # no disk has to tell the two apart
            fh.writelines(packed)
        around = sorted([*os.listdir(tmp), os.path.basename(w.tmp)])
        o = w.run()
        texts = {(e["key"], d["name"], d["branch"]): [] for e in o["epics"] for d in e["documents"]}
        for e in o["epics"]:
            for d in e["documents"]:
                texts[e["key"], d["name"], d["branch"]].append(held_in(d["copy"])[-7:].strip())
        check(texts == {("ACME-1-05", "epic.md", None): ["merged"], ("ACME-1-05", "design.md", SAID): ["odd"], ("ACME-1-05", "design.md", "spec/case"): ["two"], ("ACME-1-05", "design.md", "spec/Case"): ["one"], ("ACME-1-06", "epic.md", None): ["upper", "lower"]},
              "Names from Git: each text under its own name: %r" % texts)
        copies = [d["copy"] for e in o["epics"] for d in e["documents"]]
        check(len({c.lower() for c in copies}) == len(copies) == 6, "Names from Git, [DT#28]: no two copies share a path, on no disk: %r" % copies)
        check(o["epics"][0]["title"] == "`Odd` $(touch pwned)" and [(u["key"], u["name"], u["branch"], u["reason"]) for u in o["unread"]] == [("ACME-1-05", "ard-U+0027U+0024U+0028touchU+0020pwnedU+0029U+0020x.md", None, NO_ARD)], "Names from Git, [DT#19]: a file that no run takes for an ARD, as a person is shown it: %r" % o["unread"])
        check(plain(SAID) == "spec/U+0024U+0028touchU+0024U+007BIFSU+007DpwnedU+0029U+003BU+0027aU+0022.b" and plain("epics/ACME-1-\u00f6l..x") == "epics/ACME-1-\u00f6lU+002E.x", "Names from Git, [DT#19]: the name of a branch: %r" % plain(SAID))
        made = [os.path.join(at, name) for at in (os.getcwd(), w.root, tmp, w.tmp, os.path.dirname(w.index)) for name in os.listdir(at) if "pwned" in name]
        check(made == [] and sorted(os.listdir(tmp)) == around and all(os.path.dirname(c) == os.path.realpath(os.path.dirname(w.index)) for c in copies), "Names from Git, [DT#19], [DT#28]: nothing in a name was run, and nothing is written elsewhere: %r" % made)
        # The new lists in quotes: a need, and a decision for the architect
        MINE_ = EPIC % ("02", "", "Prices", "The order page shows the price history that Price list keeps.")
        w = World(tmp, "needs", {folder("02") + "/epic.md": MINE_, folder("03") + "/epic.md": EPIC % ("03", "", "Price list", "Today's price of each article alone is kept."), folder("03") + "/specification.md": "# S\n\n## Scope\n\nNo price of a past day is kept in this shop.\n",
                                 folder("04") + "/epic.md": EPIC % ("04", "", "Pages", "The pages of the shop show one article each.")})
        w.git("switch", "-q", "-c", "spec/ACME-1-03-x")
        w.commit({folder("03") + "/specification.md": "# S\n\n## Scope\n\nThe prices of the last five years are kept.\n\n### [U01]: Old \u2014 Withdrawn 2026-01-01\n\nThe prices of the last ten years are kept.\n"})
        w.git("switch", "-q", "main")
        with open(mine, "w", encoding="utf-8") as fh:
            fh.write(MINE_)
        w.run()
        HISTORY, NONE, FIVE, TEN = "The order page shows the price history that Price list keeps.", "No price of a past day is kept in this shop.", "The prices of the last five years are kept.", "The prices of the last ten years are kept."
        line = lambda key, document, state, words: "{ key: %s, document: %s, state: %s, line: 5, quote: \"%s\" }" % (key, document, state, words)
        need = lambda says="null", on_branch="null", words=HISTORY: "needs:\n  - { id: n1, named: ACME-1-03, own: { document: epic.md, line: 1, quote: \"%s\" }, what: \"The prices of past days, kept\", says: %s, looked_for: \"price, history\", on_branch: %s, asked: \"r-0123456789 r-9876543210\" }\n" % (words, says, on_branch)
        decision = lambda words, more="null": "architect:\n  - { own: { document: epic.md, line: 1, quote: \"%s\" }, what: \"How long prices are kept\", looked_for: \"kept\", open_line: %s }\n" % (words, more)
        cases = [
            ("both sides stand there", need(line("ACME-1-03", "specification.md", "merged", NONE)), 2, []), ("words of this Epic that do not", need(words="The order page shows the price history that nobody keeps."), 1, [("needs", "own")]),
            ("a word of the other Epic changed", need(line("ACME-1-03", "specification.md", "merged", NONE.replace("past", "later"))), 2, [("needs", "says")]), ("another Epic's words", need(line("ACME-1-04", "specification.md", "merged", NONE)), 2, [("needs", "says")]),
            ("what a branch alone holds is no word of the merged document", need(line("ACME-1-03", "specification.md", "merged", FIVE)), 2, [("needs", "says")]), ("it stands on the branch", need(on_branch=line("ACME-1-03", "specification.md", '"spec/ACME-1-03-x"', FIVE)), 2, []),
            ("withdrawn there", need(on_branch=line("ACME-1-03", "specification.md", '"spec/ACME-1-03-x"', TEN)), 2, [("needs", "on_branch")]), ("on another branch", need(on_branch=line("ACME-1-03", "specification.md", '"spec/ACME-1-04-x"', FIVE)), 2, [("needs", "on_branch")]),
            ("merged, and said to stand on a branch", need(on_branch=line("ACME-1-03", "specification.md", '"spec/ACME-1-03-x"', NONE)), 2, [("needs", "on_branch")]),
            ("a decision, and the open line that asks for it, which is passed over", decision(HISTORY, "{ line: 3, quote: \"Decide how long prices are kept\" }"), 1, []), ("a decision that no document of this Epic rests on", decision("How long prices are kept is for the architect to decide."), 1, [("architect", "own")])]
        for since in ((), ("--since", w.index)):  # the second index has none of these documents but under `epics`
            o = w.run(*since)
            check(bool(o["documents"]) != bool(since) and len(o["epics"]) == 2, "The new lists in quotes: the index: %r" % o["documents"])
            for what, text, number, want in cases:
                got = quote(text)
                check((got["checked"], [(b["list"], b["what"]) for b in got["not_there"]]) == (number, want), "The new lists in quotes%s: %s: %r" % (", under `epics` alone" if since else "", what, got))
        check([(where, entry["id"], entry["asked"].split()) for where, _, _, entry in quoted(need())] == [("needs", "n1", ["r-0123456789", "r-9876543210"])], "The new lists in quotes: two ids come back as two: %r" % quoted(need()))
        try:
            check(False, "The new lists in quotes: a mapping that the form does not have: %r" % quote(need().replace("own: {", "by: {")))
        except Stop as e:
            check(str(e) == "the reply is not in sibling-reader's form: see its entry at line %d" % (need()[:need().index("own: {")].count("\n") + 1), "The new lists in quotes: a mapping that the form does not have: %s" % e)
    if failures:
        print("sibling-epics selftest: FAIL")
        for f in failures:
            print("  " + f)
        return 1
    print("sibling-epics selftest: PASS (%d checks)" % ran[0])
    return 0


def main():
    ap = argparse.ArgumentParser(description="What the other Epics of a PRD say about one of them.", add_help=True)
    ap.add_argument("verb", nargs="?", choices=("collect", "pair", "judge", "quotes"))
    ap.add_argument("--specs")
    ap.add_argument("--ref")
    ap.add_argument("--epic")
    ap.add_argument("--epic-folder")
    ap.add_argument("--out")
    ap.add_argument("--draft")
    ap.add_argument("--since")
    ap.add_argument("--index")
    ap.add_argument("--folder")
    ap.add_argument("--sorted")
    ap.add_argument("--interfaces")
    ap.add_argument("--model", action="append")
    ap.add_argument("--reply")
    ap.add_argument("--own", action="append")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    try:
        if a.verb == "pair":
            if not (bool(a.index) != bool(a.folder) and a.sorted and a.interfaces and a.model):
                raise Stop("usage: pair needs --index or --folder, --sorted, --interfaces and --model")
            if a.epic and (a.index or not re.fullmatch(KEY, a.epic)):
                raise Stop("usage: pair takes --epic, a key, with --folder alone")
            out = pair(a.index, a.sorted, a.interfaces, a.model, a.folder, a.epic)
        elif a.verb == "judge":
            if not (bool(a.index) != bool(a.folder) and a.reply):
                raise Stop("usage: judge needs --index or --folder, and --reply")
            out = judge(a.index, a.reply, a.folder)
        elif a.verb == "quotes":
            if not (a.index and a.reply and a.own):
                raise Stop("usage: quotes needs --index, --reply and --own")
            out = quotes(a.index, a.reply, a.own)
        elif not (a.verb and a.specs and a.ref and a.epic and a.epic_folder and a.out):
            raise Stop("usage: collect needs --specs, --ref, --epic, --epic-folder and --out")
        else:
            out = collect(a.specs, a.ref, a.epic, a.epic_folder, a.out, a.draft, a.since)
    except Stop as e:
        print("sibling-epics: not run (%s)" % e, file=sys.stderr)
        return 2
    except Exception:  # never a partial result, and never a text it did not write itself
        print("sibling-epics: not run (internal error)", file=sys.stderr)
        return 2
    print(json.dumps(out, indent=1))  # ASCII-escaped: valid JSON on any stdout encoding
    return 0


if __name__ == "__main__":
    sys.exit(main())
