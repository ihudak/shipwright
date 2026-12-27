#!/usr/bin/env python3
"""bundle-scan.py — /brd-package's plugin-free scan (tokens), citation check (citations) and set check (sets), the
same two reads of the self-review's findings (findings), the bundle's copies (place), a prerequisite's package as it
landed (landed), the list of the bundle's files a handoff declares (declare) and the archive of them (pack); and the
home folders' paths a file holds (home-paths), for /brd-intake a document before it is captured, for /idea each file
before it is copied and the idea.md it wrote; and three looks at a document's links for the walk of those two: which
lead to a file (link-test), what an embedded one is recorded as (data-links), and which open with a folder machines
have (machine-folders).

  bundle-scan.py tokens <file-or-directory>... [--prereq-key KEY]... [--captured NAME]...
                        [--captured-path PATH]... [--local-path DIR]... [--record FILE] [--source-dir DIR]
                        [--prereq-copied]
  bundle-scan.py home-paths --list FILE
  bundle-scan.py link-test --list FILE
  bundle-scan.py data-links --list FILE
  bundle-scan.py machine-folders --list FILE
  bundle-scan.py findings <file> --key KEY --source-dir DIR [--corpus FILE]... [--known-key KEY]...
                        [--local-path DIR]...
  bundle-scan.py citations <bundle-dir> --key KEY [--prereq-key KEY]... [--copied-key KEY]...
                        [--prereq-source KEY=DIR]... [--captured NAME]... [--captured-path PATH]...
                        [--source-basename NAME]... [--manifest NAME] [--known-key KEY]...
                        [--prereq-aux NAME]... [--record FILE]
  bundle-scan.py sets <bundle-dir> --key KEY --date YYYYMMDD --manifest NAME --note PATH
                        [--unreviewed-prereq KEY]... [--source FILE]... [--record FILE] [--set FILE]
  bundle-scan.py place <working-dir> --key KEY --source-dir DIR --brd-dir DIR [--plan FILE] [--record FILE]
                        [--prereq KEY=DIR]... [--reserve NAME]... [--dry-run]
  bundle-scan.py landed <folder> --key KEY [--specs DIR --ref REF]
  bundle-scan.py declare <bundle-dir> --specs DIR --set FILE --out FILE
  bundle-scan.py pack <bundle-dir> --set FILE --out ZIP
  bundle-scan.py --selftest

place: Assemble the bundle's rule 1 copies, made by this script, so that no name a customer or a designer gave a file
reaches a shell. It lists <source-dir>/brd/source and source-external itself, following no symbolic link, and takes
every markdown file there, every image the plan's captured_images names (paths relative to brd/), each image the plan's
frames names (paths relative to <brd-dir>), and, for each --prereq KEY=DIR, every file of DIR whose name begins KEY-,
save the prompt and manifest the plan's prereq_aux names for KEY. The plan is a JSON object written as data, never a
shell word. It names each copy by rule 1 -- <KEY>- and the basename; images sharing a basename take the shortest run of
their own trailing folder names that tells them apart; a name that coincides with a --reserve name (a document the run
renders), a prerequisite's name or another copy's takes -2 before its extension, the copy whose path sorts later
byte-wise taking it -- and copies each byte for byte into the empty working directory, refusing to overwrite. A name
that is not a printable value (UTF-8, no control character, no U+2028 or U+2029, no bidirectional control), a symbolic
link and a folder it cannot list are refused by position, never by name, and then nothing is copied; so is everything
under --dry-run, which prints the names it would give. It prints one line of JSON, written to --record as well: copied
(each name, kind, path, prerequisite and whether the manifest maps it), captured_not_bundled, captured_unselected,
system_files (what an operating system or git left in the capture, SYSTEM_FILES and a ._ name, in no other list),
prereq_other, prereq_left_out (a prerequisite's own file that is neither a document nor an image, not copied), prereq_aux, pointers (each file to copy that is a git-lfs pointer here, by its path; nothing is copied then either),
refused, and what tokens and citations read through --record: captured (every customer's
file copied byte for byte, a prerequisite's captured files the plan's prereq_captured names among them),
captured_paths (every captured path relative to brd/, and each prereq_captured path) and source_basenames.

declare: every regular file under <bundle-dir>, as its path relative to --specs, whichever of the two a symbolic link
reaches, each ended by a NUL byte, written to
--out -- the deliverable_paths_file workflows-core:phase-handoff stages, so no bundled name is typed into a command. The
files are those sets --set wrote down. Anything else the folder holds is printed as stray, with commands that move it
out, and nothing is written.

pack: the archive of those same files, each under the folder's own name, whatever else the folder holds. An archive of
that name is never written over: the next free -<n> is taken. It is written to a hidden .part file beside and takes its
name whole, so a killed run leaves none under it, only the .part file. Prints {"archive", "files"}. In declare and pack alike a
file that is gone, or is not the one the set check read, is refused (exit 2), and nothing is left behind.

landed: the latest bundle-<YYYYMMDD> that --ref holds under a prerequisite's <folder>, and how the checkout's copy
differs from it, line endings aside. Prints {"bundle", "later", "changed", "added", "links", "pointers"} (the function landed() says what
each is). The specs repository is read through git-read.py, the copy beside this file.

citations: runs the bundle-packaging reference's section 6 over an assembled bundle. Documents
partition on the key each bundled name begins with, resolved against --key and --prereq-key, never
parsed out; an unkeyed document, and a --copied-key no document answers to, are dead. Each
partition's corpora -- the inventory, the coverage ledger (which keeps the row of a requirement moved to another slice)
and the defect log by their tables' id column, the grounding
files, the decision register and the code-defect log by their records' id keys, padding tolerated --
give the ids its references resolve against: relation 1 (every [PREFIX#n] resolves in its own
partition, save another BRD's key before it, a section 6.2 structured field, [SR#n] and a
placeholder), relation 2 (a class-4 [DG#n] cites a [CG#n] whose claim names the same requirement)
and relation 3 (a bare <name>.md carrying a key, read whole inside backticks where it holds a space, or a
section 1.1 working filename, of any date, bare, with its folder there or at the end of a path into the specs tree,
names a bundle file, save a PRD, ARD, specification or proposal named in a grounding file; a <name>.md:<line> locator only where the name carries a key, an unkeyed one naming a
repository file); the reason of a dead one of the second kind opens "a working filename". unrendered lists what
the de-Obsidianising pass left in a document of --key's own: a frontmatter block, and a [[wikilink]] outside a
code span, a grounding file, the manifest and the customer's words. A captured file is read whatever its encoding.
--key among the prerequisites' keys is refused. A dead reference inside a document of a --copied-key prerequisite's partition,
which is never rewritten, is reported under prerequisite_dead rather than dead; with --prereq-source
KEY=DIR, every file of KEY's in that source bundle, save a --prereq-aux one, must be in the bundle
byte for byte first, a file missing or changed being dead, so what prerequisite_dead names is the
source's own. A corpus file whose
record-shaped content parses to no id is unreadable, and a reference to a class it feeds whose id no
readable file of its partition holds is counted unchecked rather than reported dead. In a
--copied-key prerequisite's partition, which is never rewritten, a relation-2 mismatch is reported
under prerequisite_mismatch rather than mismatch, an unreadable corpus file under
prerequisite_unreadable rather than unreadable, and a prerequisite_dead entry inside such a file is
marked unparsed, since no span could be placed in it. A hit in the customer's own
words or naming is reported under customer, for the operator's ruling. A key-shaped word before an id
counts as a BRD's key only where it is --key, a --prereq-key or a --known-key; any other is reported
under unknown_key. It reads section 1.1's filenames and section 6.2's fields from the reference beside
it each run, and stops (exit 2) where it cannot. Prints one line of JSON: partitions, the resolved,
discharged and unchecked counts, dead, mismatch, ambiguous, unqualified, unknown_key, unreadable,
unrendered, customer with its groups, prerequisite_external, prerequisite_dead, prerequisite_mismatch and
prerequisite_unreadable.

--list FILE: a JSON list of texts, one or more, each an absolute path, or for machine-folders a link's target as written,
which opens with a /. The run writes it into a folder of its own, under a name of its own, so that no name of a
document's is typed into a command. A file that cannot be read, or holds anything else, is refused (exit 2): one line
says why, by the entry's place and never by its text, and nothing was looked at.

home-paths: the home-path tokens of the files the list names, read whole in any encoding. Prints
{"files", "groups": [{file, token, lines}]}.

link-test: for each path of the list, in its order, whether a link that resolves to it leads to a file. The first is
the document the walk began from. "file": a regular file that can be read, reached through no symbolic link below the
deepest folder its path shares with that document's own directory. "link": the file, or a folder on that part of its
path, is a symbolic link. "pointer": the file is a git-lfs pointer, so what it stands for is not in this clone.
"none": nothing is there, it is no regular file, it cannot be opened, or the path holds a line break. Each name is tested without following it, then opened inside the folder opened before it, so a link put
there meanwhile is refused too. Prints {"answers": ["1 file", "2 link", ...]}, each entry's place in the list with its word.

data-links: for each file of the list, each data: text in it, with its line and the short form a walk records it in.
Prints {"files": [{n, links: [{line, form}]}]}, n the file's place in the list.

machine-folders: the places in the list, counting from 1, of the targets whose first folder, with something below it,
stands on this machine or bears a name machines give one. Prints {"places": [...]}.

findings: every token tokens and citations would report of the finished package in <file>, which holds the words of the
self-review's findings under one '## ' heading each, read against each --corpus and the capture under
<source-dir>/brd. Prints {"hits": [{finding, line, token, why, certain, span}]}.

sets: runs the bundle-packaging reference's section 7 over an assembled bundle and the delivery note.
Relation 1 reads six lists of the prompt <KEY>-customer-review-prompt-<DATE>.md under the
sub-headings /brd-package renders (REGIONS), each member an id opening an item, and compares each
with the records of <KEY>-decisions.md or <KEY>-code-defect-log.md its filter selects by their own
fields, --unreviewed-prereq naming the prerequisites part 8's filter reads. Relation 2 compares the
manifest's '## Documents' tables with the bundle's markdown files. Relation 3 pairs the note's
"the `<repo>` repository at commit `<commit>`" clauses, and tests its other commit words, against
<KEY>-baselines.md. Relation 4 looks in the note for the prompt's bundled name and the returned review's. Relation 5
compares the records of <KEY>-<name> with those of each --source <path>/<name> it was rendered from, each with its
status, verdict, disposition or resolution. stray lists what the folder holds that is neither a document nor an
image --record lists (any image, without one), or a second document under one name; it is named, never touched, and
commands are the lines a person pastes to move it out. --set is written once nothing is left to stop on: each file's
name and digest, which is the package declare and pack hold to. A restatement over a source that yields nothing is unreadable; a commit that
prefixes two different baseline commits is ambiguous. A prompt missing a part or a sub-heading, or a
manifest with no Documents table, is refused (exit 2). Prints one line of JSON: relations, each with
where, source, filter, named, held, missing, extra and verdict, and the mismatch, unreadable and
ambiguous hits.

tokens: reads every given file, and every .md or .markdown file under every given directory, and
reports each token of a class the plugin's bundle-packaging reference tabulates in section 1.2 -- a
path rooted at the plugin's install directory, a reference-file citation, a section sign, a slash
command, an agent, subagent type or skill name, the plugin's own name, a path variable or a stop id of its, a bare
decision-row id, a model id, a --local-path by its literal value, a folder of a code clone. It finds tokens;
it never decides whether the package may ship. Each hit carries the span its position places it in,
and the caller rules on the rest:

  captured-file   the file is one of --captured: a customer's own file copied byte for byte
  inventory-text  the text cell of an inventory row (id | text | source_anchor | defects)
  ledger-text     the text cell of a coverage-ledger row (id | text | disposition | defects | evidence)
  anchor          the source_anchor cell of an inventory row
  locator         a --captured-path (a captured file's path relative to brd/) or a --captured name
  locator-tail    what follows a --captured-path's " > " separator (U+203A), segment by segment, up
                  to the end of the line, a delimiting "|", a backtick, ")" or "]" -- save a certain
                  path, citation, command or agent name there, which a customer's heading is taken
                  never to hold, and which is placed as if no tail were there
  none            none of these

--source-dir reads the working documents a bundle is rendered from, before anything is built: DIR/brd holds the
capture, whose files the script finds itself -- each markdown file read whole as a captured-file, by its path relative
to brd/, and every path of it a --captured-path, what it cannot read there listed under refused as place lists it --
and a frontmatter block that opens a file given is not read, since
the rendered copy loses it.

--prereq-copied reads, of a prerequisite's package given as a directory, only the files --record's copied names of it, so
that a place --dry-run and this read what place will copy of it before anything is built, and nothing else there. A
record that holds a refused entry or a pointer names no copy, and is refused (exit 2).

and prerequisite: true where the file's name begins with a --prereq-key key and "-". An inventory
or ledger text hit carries image_row: true where the row's source_anchor names an image before its
first separator, false where it names none, and null on a ledger row, which carries no anchor. A
section sign that opens a source_anchor cell, or that opens the first segment after a captured
path's separator, is no hit (bundle-packaging section 6.3 rule 1): each is counted in
omitted_locator_sections and reported nowhere else.

The family's names are read from the plugins installed beside this one -- every sibling directory
holding .claude-plugin/plugin.json, in the source tree (plugins/<name>/) and in the install cache
(<marketplace>/<name>/<version>/) alike: each plugin's name, its commands, its agents, and every
file and directory under its references/, each by its path there. A
slash command is certain where it is namespaced by a family plugin, or by any *workflows* name a
later split adds, or names a hyphenated family command; a leading-slash name that is one of the
family's one-word commands, /ready among them, is uncertain, since its shape cannot tell the command
from a route the customer's own code serves; any other leading-slash name is no hit. An agent's filename and a
namespaced name are certain; an agent's bare name is uncertain, since some read as ordinary words.
A reference citation's references/ is read first by the path segment before it: after a family
plugin's name, or after a version folder under one -- the installed layout,
<plugin>/<version>/references/, the version digits and dots with an optional pre-release or build
suffix -- it is certain, and after any other name it is uncertain, whatever follows --
src/main/resources/references/Billing.java, docs/references/terminology.md -- since a plugin citation
never carries another segment there. Where no segment stands before it, a . or .. segment counting
as none, it is certain where what follows, an anchor or a link's title never part of it, names a
family reference exactly -- a file's path, extension included (references/cost-prices.yaml); a
file's path with its extension dropped, where what follows carries no extension or a markdown one
(references/brd-format); or a directory's path, with or without its trailing slash
(references/model-routing/) -- a leading directory alone naming nothing. Outside a grounding file's
evidence path it is certain too where what follows carries no extension or a markdown one, or
nothing -- references/<name>.md, references/<name>, references/ alone -- the comparison with the
family made without regard to case. An evidence path is a path: value, or an entry written as a bare
file:line, under a finding's evidence:, the compact list's "- " entries at the key's own indent
among them; it names a file of the customer's repository. Everything else is uncertain -- a path
heading a file of another extension the family does not hold, references/accessibility.json, or, in
an evidence path, one the family does not name exactly -- since its shape cannot tell the plugin's
references from a directory of the customer's own code.
A path rooted at the install directory is the variable's name, any ".claude/plugins/" path, or the
absolute path of the directory the family's plugins sit in. A namespace or a Skill( call that ends
its line is a hit by itself, so a token wrapped onto the next line is still found. The plugin's own
name is a family plugin's that holds "workflows", standing alone, never inside a path; a stop id opens with a brd- or
prd- command's name, so a customer's PRD_DATABASE_URL is none. A model's name and version in words, Claude Opus 4.6 or
Opus 4.6, is uncertain. Case is no bar to a plugin's name, a hyphenated command or a model id; a variable's and a stop
id's is read as written, since $docs_path is anybody's. A home folder's path (home-path) is uncertain, its token the folder
alone. This machine's own is found wherever it stands: its home folder by value, read from the environment and the
password database, save a home of a single folder, /root; and its login name in each form a system writes a home folder
(HOME_FORM), or a drive mounted under that name. Another name's is found only where a link points to a file in it, since a sentence on the customer's
servers names /home/app too; and any file: address a link holds is one. A --local-path is looked for as given and by its real path; one
of a single folder, /specs, is not, since a route can equal it. A clone's folder (clone-path) is uncertain too, since the
customer's own code can name one, its token the folder alone. This machine's are looked for by value, each git repository
directly under a REPOS_PATH entry (/workspace where it is unset), DOCS_PATH, ARCHITECTURE_REPO_PATH and the repository the
run stands in, in the forms ~, $HOME and a drive letter give them too; one of a single folder is not. Where a baselines
document is among the files, a path of any machine that opens like a person's or a container's (CLONE_ROOT) and holds a
folder named as a repository it lists is one as well. Every other class is certain.

Prints one line of JSON: {"files": N, "omitted_locator_sections": N, "groups": [...]}. Each group is
one file, token, span, prerequisite, image_row and certainty, with its class, its count and its
lines, in the order of its first hit -- a certain and an uncertain reading of one token are two groups,
so neither is read under the other's certainty -- the grouping bundle-packaging section 6.3 rule 4
asks of every report. file is the path relative to the directory it was found under, or the file's
own name where a file was given.

Tables split into cells on every delimiting "|" -- one that opens the row or has a space directly
before it -- as the plugin's brd-format reference, section 2.3, fixes; a "|" with no space before it
is inside a cell.

Exit 0: it ran, with hits or without, and place with or without a refusal. Exit 2: an argument names no
file or directory, a file that is not captured cannot be read as UTF-8, or place or declare cannot take an input -- a plan
naming what the tree does not hold, a working directory already holding a file, a copy that fails; the
cause is one line on stderr and nothing is printed on stdout. Python standard library only.
"""

import argparse
import datetime
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.parse
import zipfile

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

LFS_LINE = b"version https://git-lfs.github.com/spec/v1"  # what a git-lfs pointer opens with
HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN_ROOT = os.path.dirname(HERE)
SEP = " › "
SECTION = "§"
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".bmp", ".tif", ".tiff")
DOC_EXT = (".md", ".markdown")
INVENTORY_HEADER = ["id", "text", "source_anchor", "defects"]
LEDGER_HEADER = ["id", "text", "disposition", "defects", "evidence"]
# classes a customer's heading path is taken never to hold where the token is certain
PLUGIN_VOCABULARY = ("plugin-root-path", "reference-citation", "slash-command", "agent-or-skill")
SEPARATOR_RE = re.compile(r"[ \t]*\|(?:[ \t]*:?-+:?[ \t]*\|)+[ \t]*$")


class Refused(Exception):
    """An input cannot be read; main() prints the message and exits 2."""


def _stems(d, dirs=False):
    try:
        names = sorted(os.listdir(d))
    except OSError:
        return []
    if dirs:
        return [n for n in names if os.path.isdir(os.path.join(d, n))]
    return [n[:-3] for n in names if n.endswith(".md")]


def _drop_ext(path):
    """A path with its last segment's extension dropped: model-routing/x.md -> model-routing/x."""
    head, sep, last = path.rpartition("/")
    if "." in last.lstrip("."):
        last = last[:len(last) - len(last.rpartition(".")[2]) - 1]
    return head + sep + last


def _references(d):
    """(files, directories) under a plugin's references/, each by its path there, a file's extension kept."""
    base = os.path.join(d, "references")
    files, folders = set(), set()
    for r, dirs, names in os.walk(base):
        dirs.sort()
        for n in dirs:
            folders.add(os.path.relpath(os.path.join(r, n), base).replace(os.sep, "/"))
        for n in names:
            files.add(os.path.relpath(os.path.join(r, n), base).replace(os.sep, "/"))
    return files, folders


def family(root=PLUGIN_ROOT):
    """The plugins beside this one: {names, commands, agents, reference_files, reference_dirs, homes}."""
    found = {}
    parent = os.path.dirname(root)
    candidates = []
    for base in (parent, os.path.dirname(parent)):
        for e in _stems(base, dirs=True):
            d = os.path.join(base, e)
            candidates.append(d)
            candidates.extend(os.path.join(d, v) for v in _stems(d, dirs=True))
    for d in candidates:
        pj = os.path.join(d, ".claude-plugin", "plugin.json")
        if os.path.isfile(pj):
            found.setdefault(os.path.realpath(d), d)
    fam = {"names": set(), "commands": set(), "agents": set(), "reference_files": set(), "reference_dirs": set(),
           "homes": set()}
    for d in found.values():
        try:
            with open(os.path.join(d, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
                name = json.load(f).get("name") or ""
        except (OSError, ValueError, AttributeError):
            name = ""
        if isinstance(name, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
            fam["names"].add(name)
        fam["commands"].update(_stems(os.path.join(d, "commands")))
        fam["agents"].update(_stems(os.path.join(d, "agents")))
        files, folders = _references(d)
        fam["reference_files"].update(files)
        fam["reference_dirs"].update(folders)
        for home in (os.path.dirname(d), os.path.realpath(os.path.dirname(d))):
            if len(home) > 1:
                fam["homes"].add(home)
    return fam


def _alt(words):
    return "|".join(re.escape(w) for w in sorted(words, key=lambda w: (-len(w), w)))


PATH_CHARS = r"[\w.@+~%-]"
VERSION_SEGMENT_RE = re.compile(r"[0-9]+(?:\.[0-9]+)*(?:[-+][0-9A-Za-z.+-]+)?")


def _ext(rest):
    """The extension of a path's last segment, lowercased, or "" where it carries none."""
    last = rest.rpartition("/")[2].lstrip(".")
    return last.rpartition(".")[2].lower() if "." in last else ""


def _resolves(rest, files, stems, folders, fold=False):
    """Whether the path after references/ names a family reference exactly: a file's path, extension
    included; a file's path with its extension dropped, where the path carries no extension or a
    markdown one, compared without regard to case where fold is set; or a directory's path, with or
    without its trailing slash. A leading directory alone names nothing."""
    if not rest.strip("/"):
        return False
    if rest.rstrip("/") in folders or rest in files:
        return True
    if _ext(rest) not in ("", "md", "markdown"):
        return False
    stem = _drop_ext(rest)
    return stem.lower() in {x.lower() for x in stems} if fold else stem in stems


def _reference_certain(fam):
    """Whether a references/ match is certain: a test over (line, match, in an evidence path), resolved
    against the family.

        A path segment before it decides first: a family plugin's name (<plugin>/references/), or a version
    folder under one, the installed layout (<plugin>/<version>/references/, the version a run of
    digits and dots with an optional pre-release or build suffix), makes it certain, and any other
    makes it uncertain, whatever follows, since a plugin citation never carries
    another segment there. Where none stands before it -- a . or .. segment reads as none -- it is
    certain where what follows names a family reference exactly (_resolves), an anchor or a link's
    title never part of it; and, outside a grounding file's evidence path, which names a file of the
    customer's repository, also where what follows carries no extension or a markdown one, or nothing,
    the comparison against the family set made without regard to case. Everything else is uncertain --
    a path heading a file of another extension the family does not hold, or, in an evidence path, one
    it does not name exactly -- since its shape cannot tell the plugin's references from a directory
    of the customer's own code."""
    names = fam["names"]
    files, folders = fam.get("reference_files", set()), fam.get("reference_dirs", set())
    stems = {_drop_ext(f) for f in files}

    def certain(line, m, in_evidence_path=False):
        rest = re.match(r"[\w.@+~%/-]*", line[m.end():]).group(0).rstrip(".")
        seg = None
        if m.start() > 0 and line[m.start() - 1] == "/":
            found = re.search(PATH_CHARS + "+$", line[:m.start() - 1])
            seg = found.group(0) if found and found.group(0) not in (".", "..") else None
        if seg is not None and VERSION_SEGMENT_RE.fullmatch(seg):
            # the installed layout, <plugin>/<version>/references/: the version stands for its plugin
            slash = found.start() > 0 and line[found.start() - 1] == "/"
            above = re.search(PATH_CHARS + "+$", line[:found.start() - 1]) if slash else None
            return bool(above) and above.group(0) in names
        if seg is not None:
            return seg in names
        if _resolves(rest, files, stems, folders, fold=not in_evidence_path):
            return True
        if in_evidence_path:
            return False
        return _ext(rest) in ("", "md", "markdown")
    return certain


GROUNDING_FILES = ("code-grounding.md", "design-grounding.md")


EVIDENCE_KEY_RE = re.compile(r"^(\s*(?:-\s+)?)evidence\s*:\s*$")
PATH_VALUE_RE = re.compile(r"^\s*(?:-\s*)?path\s*:\s*(\S(?:.*\S)?)\s*$")
BARE_ENTRY_RE = re.compile(r"^\s*-\s+(?![\w-]+\s*:(?:\s|$))(\S+)")


def _evidence_path_spans(lines):
    """{line index: [(start, end)]} for each path a grounding finding's evidence list records: a
    path: value, and an entry written as a bare file:line (workflows-core grounding-format section 2).

    The list is every line after an evidence: key indented deeper than the key, and every "- " entry
    at the key's own indent, as a compact list writes one; it ends at the first other line indented no
    deeper than the key. Indentation is read against the key's own, never as a fixed count."""
    spans, key = {}, None
    for i, line in enumerate(lines):
        m = EVIDENCE_KEY_RE.match(line)
        if m:
            key = len(m.group(1))
            continue
        if key is None or not line.strip():
            continue
        lead = len(line) - len(line.lstrip())
        entry = PATH_VALUE_RE.match(line) or BARE_ENTRY_RE.match(line)
        if lead < key or (lead == key and not (line.lstrip().startswith("- ") and entry)):
            key = None
            continue
        if entry:
            spans.setdefault(i, []).append((entry.start(1), entry.end(1)))
    return spans


def _patterns(fam, local_paths=()):
    """Each class's patterns, as (class, regex, certain); certain is a bool or a test over (line, match)."""
    ns = r"[a-z0-9-]*workflows[a-z0-9-]*"
    if fam["names"]:
        ns = "(?:" + _alt(fam["names"]) + "|" + ns + ")"
    cmd_lb = r"(?<![\w/.:~)\]}<-])"
    pats = [
        ("plugin-root-path", re.compile(r"CLAUDE_PLUGIN_ROOT"), True),
        ("plugin-root-path", re.compile(r"\.claude/plugins/"), True),
        ("reference-citation", re.compile(r"(?<![\w-])references/"), _reference_certain(fam)),
        ("reference-citation", re.compile(r"docs/superpowers/"), True),
        ("reference-citation", re.compile(r"Skill\(\s*(?:skill\s*:|$)"), True),
        ("section-sign", re.compile(SECTION), True),
        ("slash-command", re.compile(cmd_lb + "/" + ns + r":(?:[A-Za-z][\w-]*|$)"), True),
        ("agent-or-skill", re.compile(r"subagent_type"), True),
        ("agent-or-skill", re.compile(r"(?<![\w/:-])" + ns + r":(?:[A-Za-z][\w-]*|$)"), True),
        ("decision-row", re.compile(r"(?<![\w#-])D[0-9]+(?![\w#])"), True),
        ("model-id", re.compile(
            r"(?<![\w-])claude-(?:[a-z]+-[0-9]+(?:[-.][0-9]+)*|[0-9]+(?:[-.][0-9]+)*-[a-z]+"
            r"|[0-9]+\.[0-9]+)(?:-[0-9]{8})?(?:\[[^\]\s]*\])?", re.I), True),
        ("model-id", re.compile(
            r"(?<![\w-])(?:(?i:(?:claude )?(?:opus|sonnet|haiku|fable)) [0-9]+(?:\.[0-9]+)*|Claude [A-Z][a-z]+ [0-9]+(?:\.[0-9]+)*"
            r"|(?i:claude) [0-9]+(?:\.[0-9]+)* (?i:opus|sonnet|haiku|fable))(?!\w)"), False),
        ("plugin-name", re.compile(r"\$\{?(?:SPECS|REPOS|DOCS)_PATH(?!\w)"), True),
    ]
    own = {n for n in fam["names"] if "workflows" in n}
    if own:
        pats.append(("plugin-name", re.compile(r"(?<![\w/.$-])(?:" + _alt(own) + r")(?![\w:-])(?!\.\w)"
                                               r"(?!/(?!(?:agents|commands|hooks|scripts|skills)/))", re.I), True))
    stops = {c.upper().replace("-", "_") for c in fam["commands"] if c.startswith(("brd-", "prd-"))}
    if stops:
        pats.append(("plugin-name", re.compile(r"(?<!\w)(?:" + _alt(stops) + r")(?:_[A-Z]+)+(?!\w)"), True))
    for p in sorted({f(p).rstrip("/") for p in local_paths if p for f in (str, os.path.normpath, os.path.realpath)}):
        if p.count("/") > 1:  # a path of one folder, /specs, reads the same as a route the customer's code serves
            pats.append(("local-path", re.compile(r"(?<![\w.~-])" + re.escape(p) + r"(?![\w-])"), True))
    if fam["homes"]:
        pats.append(("plugin-root-path", re.compile("(?:" + _alt(fam["homes"]) + r")(?=/|$)"), True))
    hyphenated = {c for c in fam["commands"] if "-" in c}
    if hyphenated:
        pats.append(("slash-command", re.compile(
            cmd_lb + "/(?:" + _alt(hyphenated) + r")(?![\w/-])(?!\.\w)", re.I), True))
    one_word = {c for c in fam["commands"] if "-" not in c}
    if one_word:
        pats.append(("slash-command", re.compile(
            cmd_lb + "/(?:" + _alt(one_word) + r")(?![\w/:-])(?!\.\w)"), False))
    if fam["agents"]:
        alt = _alt(fam["agents"])
        pats.append(("agent-or-skill", re.compile(r"(?<![\w-])(?:" + alt + r")\.md(?![\w])"), True))
        pats.append(("agent-or-skill", re.compile(r"(?<![\w/.:-])(?:" + alt + r")(?![\w-])(?!\.md)"), False))
    return pats


def _delimiters(line):
    """Offsets of every delimiting '|' in a table line (brd-format section 2.3, rule 1)."""
    return [i for i, ch in enumerate(line) if ch == "|" and (not line[:i].strip() or line[i - 1] == " ")]


def _cells(line):
    """[(start, end, decoded text)] for each cell of a table line, offsets into the raw line."""
    d = _delimiters(line)
    cells = []
    for a, b in zip(d, d[1:]):
        raw = line[a + 1:b]
        text = raw[1:] if raw.startswith(" ") else raw
        text = text[:-1] if text.endswith(" ") else text
        text = re.sub(r"(\\+)\|", lambda m: "\\" * (len(m.group(1)) // 2) + "|", text)
        cells.append((a + 1, b, text.replace("<br>", "\n")))
    return cells


def _table_kinds(lines):
    """{line index: (kind, cells)} for every row of an inventory or ledger table."""
    rows, kind = {}, None
    for i, line in enumerate(lines):
        if not line.lstrip().startswith("|"):
            kind = None
            continue
        cells = _cells(line)
        names = [c[2].strip() for c in cells]
        if names == INVENTORY_HEADER:
            kind = "inventory"
        elif names == LEDGER_HEADER:
            kind = "ledger"
        elif kind and not SEPARATOR_RE.match(line):
            rows[i] = (kind, cells)
    return rows


def _image_anchor(anchor):
    head = anchor.split(SEP, 1)[0].strip()
    if not (head.startswith("source/") or head.startswith("source-external/")):
        return False
    return head.lower().endswith(IMAGE_EXT)


def _tail_end(line, j):
    """Where a locator's tail starting at j ends: the line's end, a delimiting '|', '`', ')' or ']'."""
    k = j
    while k < len(line):
        ch = line[k]
        if ch in "`)]" or (ch == "|" and line[k - 1] == " "):
            break
        k += 1
    return k


def _locators(line, captured, paths):
    """(locator ranges, tail ranges, rule-1 section offsets) in one line."""
    locs, tails, rule1 = [], [], set()
    for p in paths:
        for m in re.finditer(r"(?<![\w/.-])" + re.escape(p) + r"(?![\w-])", line):
            locs.append((m.start(), m.end()))
            if line.startswith(SEP, m.end()):
                j = m.end() + len(SEP)
                end = _tail_end(line, j)
                tails.append((j, end))
                if line.startswith(SECTION, j):
                    rule1.add(j)
    for name in captured:
        for m in re.finditer(r"(?<![\w.-])" + re.escape(name) + r"(?![\w-])", line):
            locs.append((m.start(), m.end()))
    return locs, tails, rule1


# A home folder's path, up to the name its last folder bears, in the forms macOS, Linux, Windows, WSL and Cygwin give it
_SLASH = r"(?:[\\/]|%5C)+"
HOME_FORM = (r"(?:(?:/(?:mnt|cygdrive)/[A-Za-z]|/[A-Za-z]|/var)?/(?:home|Users)/|(?i:[A-Z]:" + _SLASH + "Users" + _SLASH + "))")
# what a link points to: an inline link or image, a reference definition, an HTML attribute, a wikilink, an autolink
LINK_TARGET_RE = re.compile(r"\]\(\s*(?:<([^>]+)|((?:[^()]|\([^()]*\))+))|^\s{0,3}\[[^\]]+\]:\s*(?:<([^>]+)|([^\s>]+))"
                            r"|(?i:src|href)\s*=\s*(?:\"([^\">]+)|\'([^\'>]+)|([^\s\"\'>]+))|\[\[([^\]|]+)|<((?i:file):[^>]+)>")
FILE_ADDRESS_RE = re.compile(r"(?i:file):(?://localhost(?=/))?[\\/]*")
ANY_HOME_RE = re.compile("(?:" + HOME_FORM + r"[^\\/%]+|/root)(?=[\\/%]|$)")


def machine():
    """(home folders, login names) of whoever runs this, read from the machine: the password database and the
    environment, since a run can have HOME set to another folder."""
    homes, names = {os.path.expanduser("~")}, {os.environ.get(k) for k in ("USER", "LOGNAME", "USERNAME")}
    try:
        import pwd
        entry = pwd.getpwuid(os.getuid())
        homes.add(entry.pw_dir)
        names.add(entry.pw_name)
    except (ImportError, KeyError):  # Windows, or a user the database does not hold
        pass
    homes |= {os.path.realpath(h) for h in homes if h}
    return homes, {n for n in names if n}


def _own_home_re(own):
    """This machine's own home folder, by its value, and one of any form that bears the login name, by its shape. A home of
    a single folder, /root, is not looked for by its value: a customer's text about their servers can name it."""
    homes, names = own
    alts = [re.escape(h.rstrip("\\/")) for h in sorted(homes, key=lambda h: (-len(h), h)) if len(re.findall(r"[\\/]", h.rstrip("\\/"))) > 1]
    if names:
        alts.append("(?:" + HOME_FORM + "|(?:/run)?/media/)(?i:" + _alt(names) + ")")
    return re.compile(r"(?<![\w.~-])(?:" + "|".join(alts) + r")(?![\w-])(?!\.\w)") if alts else None


def _home_paths(line, own_re):
    """[(start, end)] of each home folder's path in a line: this machine's own wherever it stands, and another name's only
    where a link points to a file in it -- a sentence about the customer's servers names /home/app too, and no link of
    theirs points into one. A file: address a link holds is one whatever folder it names."""
    out = [m.span() for m in own_re.finditer(line)] if own_re else []
    for m in LINK_TARGET_RE.finditer(line):
        target, at = m.group(m.lastindex), m.start(m.lastindex)
        address = FILE_ADDRESS_RE.match(target)
        lead = address.end() - target[:address.end()].endswith("/") if address else 0
        home = ANY_HOME_RE.match(target, lead) or (address and ANY_HOME_RE.match(target, address.end()))
        if home and not address and home.group(0).startswith("/") \
                and not re.search(r"[^\\/]\.\w{1,9}$", re.split(r"[?#]|\s[\"\']", target[home.end():], maxsplit=1)[0]):
            home = None  # /home/dashboard or /home/index.html: a page of a site, no file in a home folder
        if home:
            span = (at + home.start(), at + home.end())
        elif address:
            span = (at, at + address.end() + len(re.match(r"[^\\/\s]*", target[address.end():]).group(0)))
        else:
            continue
        if not any(a < span[1] and span[0] < b for a, b in out):
            out.append(span)
    return sorted(out)


# How the path of a clone opens on a person's machine or in a container; a server's /opt, /srv and /var are the customer's
# A home, a drive under /media and /private need a folder before the clone's: /home/shop and /media/shop/logo.png are routes
CLONE_STEP = r"[^\s\\/|`\"'<>()\[\]\x00-\x1f\x7f-\x9f\u061c\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]{1,80}"
CLONE_ROOT = (r"(?:~|\$HOME|\$\{HOME\}|[A-Za-z]:|/(?:root|workspaces?|mnt|Volumes|tmp|cygdrive|host_mnt)(?=/)"
              r"|(?:/var|/run|/host_mnt)?/(?:home|Users|media|private)/+" + CLONE_STEP + r"(?=/))")


def clone_folders(environ=os.environ):
    """The folders of the clones a run of the family reads on this machine, as the environment names them."""
    found = [environ.get(k) for k in ("DOCS_PATH", "ARCHITECTURE_REPO_PATH")]
    for root in (environ.get("REPOS_PATH") or "/workspace").split(os.pathsep):
        try:
            found += [e.path for e in os.scandir(root or os.devnull) if os.path.lexists(os.path.join(e.path, ".git"))]
        except OSError:  # no such folder, or one that cannot be listed: nothing was read from it either
            pass
    try:
        here = os.getcwd()
        while here != os.path.dirname(here) and not os.path.lexists(os.path.join(here, ".git")):
            here = os.path.dirname(here)
        found.append(here)
    except OSError:
        pass
    return [f for f in found if f and os.path.isabs(f)]


def _clone_re(folders, homes, repos):
    """Each folder by its value, as ~ and a drive letter write it too, and any path that opens as CLONE_ROOT does and leads
    to a folder named as one of <repos>; None where there is nothing to look for."""
    def tail(path, slash):
        return "".join(slash + re.escape(x).replace("\\ ", "(?: |%20)") for x in re.split(r"[\\/]+", path) if x)

    alts, homes = [], {h.rstrip("\\/") for h in homes if h}
    for p in sorted({f(p) for p in folders for f in (os.path.normpath, os.path.realpath)}, key=lambda p: (-len(p), p)):
        if len(re.findall(r"[^\\/]+", p)) < 2 or any((h + "/").startswith(p + "/") for h in homes):
            continue  # a single folder reads as a route, and a home folder is home-path's
        drive = re.match(r"(?:/(?:mnt|cygdrive)/([A-Za-z])|/([A-Za-z])|([A-Za-z]):)(?=[\\/])", p)
        if drive:
            d = next(x for x in drive.groups() if x)
            alts.append("(?i:(?:/(?:mnt|cygdrive)/%s|/%s|%s:)%s)" % (d, d, d, tail(p[drive.end():], _SLASH)))
        else:
            alts.append("/" + tail(p, "/+")[2:])  # one slash opens it, so file:///x reads as /x
        alts += [r"(?:~|\$HOME|\$\{HOME\})" + tail(p[len(h):], "/+") for h in sorted(homes) if p.startswith(h + "/")]
    if repos:
        alts.append(CLONE_ROOT + r"(?:[\\/]+" + CLONE_STEP + r"){0,8}?[\\/]+(?:" + _alt(repos) + ")")
    return re.compile(r"(?<![\w.~-])(?:" + "|".join(alts) + r")(?![\w-])(?!\.\w)") if alts else None


def scan_text(name, text, pats, prereq_keys, captured, paths, own_re=None, clone_re=None):
    """(hits, omitted) for one file's text."""
    lines = text.split("\n")
    rows = _table_kinds(lines)
    base = os.path.basename(name)
    whole = base in captured
    prereq = any(base.startswith(k + "-") for k in prereq_keys)
    hits, omitted = [], 0
    evidence = _evidence_path_spans(lines) if base.endswith(GROUNDING_FILES) else {}
    for i, line in enumerate(lines):
        row = rows.get(i)
        locs, tails, rule1 = _locators(line, captured, paths)
        anchor = None
        if row and row[0] == "inventory" and len(row[1]) == 4:
            anchor = row[1][2]
            j = anchor[0]
            while j < anchor[1] and line[j] == " ":
                j += 1
            if line.startswith(SECTION, j):
                rule1.add(j)
        seen, found = set(), []
        for cls, rx, certain in pats:
            for m in rx.finditer(line):
                if (m.start(), m.end()) in seen:
                    continue
                if cls == "section-sign" and m.start() in rule1:
                    omitted += 1
                    continue
                seen.add((m.start(), m.end()))
                in_ev = any(s <= m.start() < e for s, e in evidence.get(i, ()))
                found.append((m.start(), m.end(), cls, certain(line, m, in_ev) if callable(certain) else certain))
        clones = [m.span() for m in clone_re.finditer(line)] if clone_re else []
        found += [(a, b, "clone-path", False) for a, b in clones]
        found += [(a, b, "home-path", False) for a, b in _home_paths(line, own_re) if not any(c < b and a < d for c, d in clones)]
        # a certain reading of a token shadows an uncertain reading inside it
        sure = [(a, b) for a, b, c, k in found if k]
        found = [f for f in found if f[3] or not any(a <= f[0] < b for a, b in sure)]
        for a, b, cls, certain in sorted(found):
            span, image_row = "none", None
            if whole:
                span = "captured-file"
            elif any(s <= a < e for s, e in locs):
                span = "locator"
            elif any(s <= a < e for s, e in tails) and not (certain and cls in PLUGIN_VOCABULARY):
                span = "locator-tail"
            elif row:
                kind, cells = row
                if len(cells) == (4 if kind == "inventory" else 5):
                    if cells[1][0] <= a < cells[1][1]:
                        span = kind + "-text"
                        image_row = _image_anchor(cells[2][2]) if kind == "inventory" else None
                    elif anchor and anchor[0] <= a < anchor[1]:
                        span = "anchor"
            hits.append({"file": name, "line": i + 1, "class": cls, "token": line[a:b], "span": span,
                         "certain": certain, "image_row": image_row, "prerequisite": prereq})
    return hits, omitted


def _files(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, names in os.walk(p):
                dirs.sort()
                for n in sorted(names):
                    if n.lower().endswith(DOC_EXT):
                        full = os.path.join(root, n)
                        out.append((os.path.relpath(full, p), full))
        elif os.path.isfile(p):
            out.append((os.path.basename(p), p))
        else:
            raise Refused("no such file or directory: " + p)
    return out


def _document(name, full, captured):
    """A document's text, read as UTF-8. A captured file is the customer's own, in whatever encoding they wrote it, and
    a hit there is only ever reported: it is read as UTF-16 where it opens with that encoding's mark, and what does not
    decode reads as U+FFFD. Any other file that does not decode is refused."""
    try:
        with open(full, "rb") as f:
            raw = f.read()
        if os.path.basename(name) in captured:
            text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8", "replace")
        else:
            text = raw.decode("utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise Refused("cannot read " + name + " as UTF-8: " + e.__class__.__name__)
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _headless(text):
    """The text with a frontmatter block that opens it blanked, every line keeping its number."""
    lines = text.split("\n")
    end = next((i for i, line in enumerate(lines[1:], 1) if line.rstrip() == "---"), 0) if lines[0].rstrip() == "---" else 0
    return "\n".join([""] * (end + 1) + lines[end + 1:]) if end else text


def home_paths(paths):
    """The home folders' paths in the files <paths> names, markdown the customer or the operator wrote: {files, groups:
    [{file, token, lines}]}, one group a file and token."""
    if not paths:
        raise Refused("the list holds nothing")
    own_re, groups = _own_home_re(machine()), {}
    for n, p in enumerate(paths, 1):
        try:
            text = _document(p, p, {os.path.basename(p)})
        except (Refused, ValueError) as e:  # by its place, since the name is the document's own
            raise Refused("entry %d cannot be read: %s" % (n, str(e).rpartition(": ")[2] if isinstance(e, Refused) else e.__class__.__name__))
        for i, line in enumerate(text.split("\n"), 1):
            for a, b in _home_paths(line, own_re):
                lines = groups.setdefault((p, line[a:b]), [])
                if i not in lines:
                    lines.append(i)
    return {"files": len(paths), "groups": [{"file": p, "token": tok, "lines": n} for (p, tok), n in groups.items()]}


def _list(path):
    """The texts of the JSON list in <path>, each of which opens with a /. Refused, by its place, where one does not."""
    try:
        with open(path, "rb") as fh:
            got = json.loads(fh.read().decode("utf-8"))
    except OSError as e:
        raise Refused("the list cannot be read: " + e.__class__.__name__)
    except (ValueError, RecursionError):
        raise Refused("the list is no JSON")
    if not isinstance(got, list):
        raise Refused("the file holds no list")
    if not got:
        raise Refused("the list holds nothing")
    for i, item in enumerate(got, 1):
        if not isinstance(item, str) or not item:
            raise Refused("entry %d is no text" % i)
        if not item.startswith("/"):
            raise Refused("entry %d is no absolute path" % i)
    return got


def _leads_to(path, top):
    """"file", "link", "pointer" or "none": what a link that resolves to <path> leads to, in a walk begun in the folder <top>."""
    if "\n" in path or "\0" in path:
        return "none"
    path, top = os.path.abspath(path), os.path.abspath(top)
    here = os.path.commonpath([path, top])
    parts = [p for p in os.path.relpath(path, here).split("/") if p != "."]
    fd = None
    try:
        fd = os.open(here, os.O_RDONLY | os.O_DIRECTORY)
        for i, p in enumerate(parts):
            if stat.S_ISLNK(os.stat(p, dir_fd=fd, follow_symlinks=False).st_mode):
                return "link"
            more = getattr(os, "O_NONBLOCK", 0) if i == len(parts) - 1 else os.O_DIRECTORY
            below = os.open(p, os.O_RDONLY | os.O_NOFOLLOW | more, dir_fd=fd)
            os.close(fd)
            fd = below
        if not parts or not stat.S_ISREG(os.fstat(fd).st_mode):
            return "none"
        return "pointer" if _lfs_oid(os.read(fd, 1024)) else "file"
    except (OSError, ValueError):
        return "none"
    finally:
        if fd is not None:
            os.close(fd)


def link_test(paths):
    top = os.path.dirname(os.path.abspath(paths[0]))
    return {"answers": ["%d %s" % (n, _leads_to(p, top)) for n, p in enumerate(paths, 1)]}


# The comma is optional here, and a match without one is passed over: a pattern that asks for it goes back over a long
# text that has none from every data: in it.
_DATA = re.compile(rb"data:([\w.+/-]*)[^\s,<>()\"']*(?:(,)[^\s<>()\"']*)?")
_DATA_END = {b"(": b") \t\r\n", b"<": b">", b'"': b'"', b"'": b"'"}


def data_links(paths):
    """Each data: text of each file: its line and its short form, the length `at least` where the text stops at a raw
    character its link goes on after."""
    files = []
    for i, p in enumerate(paths, 1):
        try:
            with open(p, "rb") as fh:
                text = fh.read()
        except (OSError, ValueError) as e:
            raise Refused("entry %d cannot be read: %s" % (i, e.__class__.__name__))
        found = []
        for m in _DATA.finditer(text):
            if not m[2]:
                continue
            whole = text[m.end():m.end() + 1] in _DATA_END.get(text[m.start() - 1:m.start()], b" \t\r\n")
            found.append({"line": text.count(b"\n", 0, m.start()) + 1, "form": "data:%s (embedded, %s%d bytes)" % (
                m.group(1).decode("ascii", "replace"), "" if whole else "at least ", len(m.group(0)))})
        files.append({"n": i, "links": found})
    return {"files": files}


MACHINE_FOLDERS = "home Users mnt media Volumes tmp private var opt srv root data workspace".split()


def machine_folders(targets):
    places = []
    for n, t in enumerate(targets, 1):
        first, *below = os.path.normpath(urllib.parse.unquote(t.split("#")[0].split("?")[0]) or "/").lstrip("/").split("/")
        try:
            if below and (first in MACHINE_FOLDERS or os.path.isdir("/" + first)):
                places.append(n)
        except ValueError:  # a NUL in the name
            pass
    return {"places": places}


def scan(paths, prereq_keys=(), captured=(), captured_paths=(), fam=None, local_paths=(), source_dir=None, machine=machine, only=None,
         clones=clone_folders):
    pats = _patterns(family() if fam is None else fam, local_paths)
    own = machine() if callable(machine) else machine
    own_re = _own_home_re(own)
    captured, captured_paths = set(captured), list(captured_paths)
    files = [(name, full, captured, source_dir is not None) for name, full in _files(paths) if only is None or name in only]
    if source_dir is not None:
        brd = os.path.join(os.path.abspath(source_dir), "brd")
        held, refused = _captured(brd)
        captured_paths += held
        files += [(n, os.path.join(brd, n), {os.path.basename(n)}, False) for n in held if n.lower().endswith(DOC_EXT)]
    repos = {r for name, full, own_names, _ in files if name.endswith("baselines.md") and os.path.basename(name) not in own_names
             for r, _ in baseline_pairs(_document(name, full, own_names)) if re.fullmatch(r"[\w.-]{2,}", r)}
    clone_re = _clone_re(clones() if callable(clones) else clones, own[0], repos)
    hits, omitted = [], 0
    for name, full, own_names, headless in files:
        text = _document(name, full, own_names)
        h, o = scan_text(name, _headless(text) if headless else text, pats, list(prereq_keys), own_names, captured_paths, own_re, clone_re)
        hits.extend(h)
        omitted += o
    groups, index = [], {}
    for h in hits:
        k = (h["file"], h["token"], h["span"], h["prerequisite"], h["image_row"], h["certain"])
        if k not in index:
            index[k] = {"file": h["file"], "token": h["token"], "class": h["class"], "span": h["span"],
                        "prerequisite": h["prerequisite"], "image_row": h["image_row"],
                        "certain": h["certain"], "count": 0, "lines": []}
            groups.append(index[k])
        index[k]["count"] += 1
        index[k]["lines"].append(h["line"])
    out = {"files": len(files), "omitted_locator_sections": omitted, "groups": groups}
    if source_dir is not None:
        out["refused"] = refused
    return out



# ---------------------------------------------------------------------------------------------------
# citations: bundle-packaging section 6, run over an assembled bundle
# ---------------------------------------------------------------------------------------------------

REFERENCE = os.path.join(PLUGIN_ROOT, "references", "bundle-packaging.md")
ID_RE = re.compile(r"\[(BR|DEF|CG|DG|VD|CDF|CD|AS|SR)#(n|[0-9]+)\]")
KEY_TOKEN = r"[A-Z][A-Z0-9_]*(?:-[0-9]+)+"
PROSE_KEY_RE = re.compile(r"(?<![\w/-])(" + KEY_TOKEN + r") $")
SLASH_KEY_RE = re.compile(r"(?<![\w/-])(" + KEY_TOKEN + r")/$")
KEY_ANY_RE = re.compile(r"(?<![\w/-])(" + KEY_TOKEN + r")(?![\w-])")
REQ_RE = re.compile(r"\[(?:BR|US|AC|FR)#[0-9]+\]")
MD_TOKEN_RE = re.compile(r"(?<![\w/.<>-])((?:\./)?(?:[\w.<>-]+/)*[\w][\w.<>-]*\.md)(?![\w/])")
CODE_RE = re.compile(r"`([^`]*)`")
WIKILINK_RE = re.compile(r"!?\[\[([^\[\]]+)\]\](?!\()")
# Which corpus file each identifier class resolves against (section 6.1's table), by the working
# basename the file's bundled name carries after its key.
CORPUS_FILES = {
    "BR": ("brd-inventory.md", "coverage-ledger.md"),
    "DEF": ("brd-defect-log.md",),
    "CG": ("code-grounding.md", "design-grounding.md"),
    "DG": ("code-grounding.md", "design-grounding.md"),
    "VD": ("decisions.md",), "CD": ("decisions.md",), "AS": ("decisions.md",),
    "CDF": ("code-defect-log.md",),
}
TABLE_CORPORA = {"brd-inventory.md", "coverage-ledger.md", "brd-defect-log.md"}
GROUNDING = ("code-grounding.md", "design-grounding.md")
RECORD_ID_RE = re.compile(r"^\s*-?\s*id\s*:\s*(\S.*?)\s*$")
MARKER_RE = re.compile(r"^\s*(Reopened|Reverted|Withdrawn|Superseded) [0-9]{8}:")
QUOTED_MEMBER_RE = re.compile(r'"(?:[^"\\]|\\.)*"')  # one double-quoted member of a contract_source list
# Section 6.2's structured fields, one entry per row of its table: the marker the row's first cell
# carries, the reading the script gives it, and, for a field written `<name>: <value>` on a line, its
# name. FIELD_RE and FIELD_READING are built from this list, so a named field it gains is matched
# with the reading it names; every reading is one READINGS lists. The selftest holds this list equal
# to the table's rows and every entry to a fixture of its own, so a field an authority adds stops CI
# until it is read here and tested.
STRUCTURED_FIELDS = [
    ("conditional_on:", "slash", "conditional_on"), ("applied_from:", "slash", "applied_from"),
    ("blocked_on:", "slash", "blocked_on"),
    ("`prerequisite`", "keyed-else-report", "prerequisite"), ("rejected:", "slash", "rejected"),
    ("customer-amended", "no-id", None), ("resolved-by:", "slash-else-report", "resolved-by"),
    ("a defect entry is raised against", "defect-log-rows", None),
    ("superseded-by:", "ledger-rows", "superseded-by"), ("*Rows* line", "figures-rows", None),
]
READINGS = ("slash", "keyed-else-report", "slash-else-report", "ledger-rows", "defect-log-rows",
            "figures-rows", "no-id")
FIELD_READING = {name: reading for _, reading, name in STRUCTURED_FIELDS if name}
FIELD_RE = re.compile(r"(?<![\w-])(" + "|".join(re.escape(n) for n in FIELD_READING) + r")\s*:")


def _section(text, start, stop):
    a = text.find(start)
    if a < 0:
        return None
    b = text.find(stop, a + len(start))
    return text[a:b if b >= 0 else len(text)]


def reference_text():
    try:
        with open(REFERENCE, encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise Refused("cannot read the bundle-packaging reference: " + e.__class__.__name__)


def working_names(ref, source_basenames=(), captured_paths=()):
    """Section 1.1's working filenames (relation 3, shape 2), as (names, captured, paths): every backticked .md path the
    section names, in its table and its prose, references/ and commands/ aside -- names a regex over a bare basename
    each, captured one for each captured markdown file's, paths one over a whole path each, for those the section gives
    a folder. A dated name matches any date, with or without a -<suffix>: a register names the earlier files it was
    written from."""
    sec = _section(ref, "### 1.1 ", "### 1.2 ")
    if sec is None:
        raise Refused("bundle-packaging.md has no section 1.1 to read the working filenames from")
    toks = {t for t in re.findall(r"`([^`\s]+\.md)`", sec) if not t.startswith(("references/", "commands/"))}
    if not toks:
        raise Refused("bundle-packaging.md section 1.1 names no working filename")

    def rx(n):
        n = re.escape(n).replace(re.escape("<YYYYMMDD>"), r"[0-9]{8}(?:-[\w.-]+)?").replace(re.escape("<N>"), "[0-9]+")
        return re.compile(n + "$")

    fixed = sorted(t for t in toks if "<file>" not in t and "<basename>" not in t)
    names = [rx(n) for n in sorted({t.rsplit("/", 1)[-1] for t in fixed})]
    own = [rx(b if b.endswith(".md") else b + ".md") for b in source_basenames]
    paths = [rx(t) for t in fixed if "/" in t]
    return names, own, paths + [rx("brd/" + p) for p in captured_paths if p.endswith(".md")]


def structured_rows(ref):
    """The first cells of section 6.2's structured-field table."""
    sec = _section(ref, "### 6.2 ", "### 6.3 ")
    if sec is None:
        raise Refused("bundle-packaging.md has no section 6.2 to read the structured fields from")
    rows, inside = [], False
    for line in sec.split("\n"):
        if line.startswith("| Field | Authority |"):
            inside = True
            continue
        if inside:
            if not line.startswith("|"):
                break
            if SEPARATOR_RE.match(line):
                continue
            cells = _cells(line)
            if cells:
                rows.append(cells[0][2])
    return rows


def _partition(base, keys):
    """The key a bundled filename belongs to, resolved against the run's key set, or None."""
    best = None
    for k in keys:
        if base.startswith(k + "-") and (best is None or len(k) > len(best)):
            best = k
    return best


def _corpus_ids(text, table):
    """(ids, record_shaped) for one corpus file, parsed by its owner's layout (section 6.1)."""
    ids, shaped = set(), False
    lines = text.split("\n")
    if table:
        header = False
        for line in lines:
            if not line.lstrip().startswith("|"):
                header = False
                continue
            cells = _cells(line)
            if not cells:
                continue
            if cells[0][2].strip() == "id":
                header = True
                continue
            if header and not SEPARATOR_RE.match(line):
                shaped = True
                m = re.fullmatch(r"\s*\[([A-Z]+)#([0-9]+)\]\s*", cells[0][2])
                if m:
                    ids.add("[%s#%s]" % (m.group(1), m.group(2)))
    else:
        for line in lines:
            m = RECORD_ID_RE.match(line)
            if m:
                shaped = True
                v = re.fullmatch(r"\[([A-Z]+)#([0-9]+)\]", m.group(1))
                if v:
                    ids.add("[%s#%s]" % (v.group(1), v.group(2)))
    return ids, shaped


def _blocks(text):
    """Grounding finding blocks: [{id, class, cites, claim, line}], read as the id parser reads them,
    a block scalar's indented lines joined to its key."""
    out, cur, key, indent = [], None, None, 0
    for i, line in enumerate(text.split("\n")):
        m = re.match(r"^(\s*)-?\s*id\s*:\s*(\[[A-Z]+#[0-9]+\])", line)
        if m:
            cur, key = {"id": m.group(2), "line": i + 1}, None
            out.append(cur)
            continue
        if cur is None:
            continue
        if line.startswith("#"):
            cur = None
            continue
        f = re.match(r"^(\s*)([a-z_]+)\s*:\s*(.*)$", line)
        if f and (key is None or len(f.group(1)) <= indent):
            key, indent = f.group(2), len(f.group(1))
            cur[key] = f.group(3).strip()
            if cur[key] in ("|", ">", "|-", ">-"):
                cur[key] = ""
        elif key and line.strip():
            cur[key] = (cur.get(key, "") + " " + line.strip()).strip()
    return out


def _evidence_lines(text):
    """Line indexes inside a grounding block's evidence or control field, where relation 3 stays off."""
    out, inside, indent = set(), False, 0
    for i, line in enumerate(text.split("\n")):
        f = re.match(r"^(\s*)-?\s*([a-z_]+)\s*:", line)
        if f and not line.strip().startswith("- path"):
            lead = len(f.group(1))
            if inside and lead <= indent:
                inside = False
            if f.group(2) in ("evidence", "control"):
                inside, indent = True, lead
                out.add(i)
                continue
        if inside:
            out.add(i)
    return out


def _quoted_spans(base, lines):
    """{line index: [(start, end)]} for the customer's words the figures file and the register quote:
    the figures file's Text, the Says column of its Annotations and its Flow; a [CD#n]'s argumentation,
    its plugin-written Reopened, Reverted, Withdrawn and Superseded paragraphs aside, its chosen
    where that quotes an answer outside the options, and the first two members of its contract_source,
    the quoted title or file name and version or date of the contract document an answer taken
    contract was quoted from -- never its third, the place, which is the operator's words (section 6.3)."""
    spans = {}
    if base.endswith("brd-figures.md"):
        section, fence = None, None
        for i, line in enumerate(lines):
            if fence is None and line.startswith("### "):
                section = line[4:].strip()
                continue
            if fence is None and line.startswith("## "):
                section = None
                continue
            if section == "Text":
                f = re.match(r"^(`{3,}|~{3,})(.*)$", line)
                if fence is None:
                    if f:
                        fence = f.group(1)
                    continue
                if f and f.group(1)[0] == fence[0] and len(f.group(1)) >= len(fence) and not f.group(2).strip():
                    fence = None  # a closing fence: the same character, at least as long, no info string
                    continue
                spans.setdefault(i, []).append((0, len(line)))
            elif section == "Flow" and line.lstrip().startswith("- "):
                spans.setdefault(i, []).append((0, len(line)))
            elif section == "Annotations" and line.lstrip().startswith("|") and not SEPARATOR_RE.match(line):
                cells = _cells(line)
                if cells and cells[0][2].strip() != "Says":
                    spans.setdefault(i, []).append((cells[0][0], cells[0][1]))
    if base.endswith("decisions.md"):
        record, block, marker = None, None, False
        for i, line in enumerate(lines):
            m = RECORD_ID_RE.match(line)
            if m:
                record, block, marker = m.group(1), None, False
                continue
            f = re.match(r"^(\s*)([a-z_]+)\s*:\s*(\|[-+]?)?(.*)$", line)
            if f and (block is None or len(f.group(1)) <= block):
                cd = bool(record and record.startswith("[CD#"))
                # a [CD#n]'s argumentation, and its chosen where a block scalar carries an answer outside
                # the options (decision-register-format section 1's form for one spanning lines)
                block = len(f.group(1)) if f.group(3) and f.group(2) in ("argumentation", "chosen") else None
                marker = False
                if cd and f.group(2) == "chosen" and "outside the options:" in line:
                    spans.setdefault(i, []).append((line.index("outside the options:"), len(line)))
                if cd and f.group(2) == "contract_source" and f.group(4).strip():
                    members = list(QUOTED_MEMBER_RE.finditer(line, f.start(4)))
                    end = members[1].end() if len(members) >= 3 else len(line)
                    spans.setdefault(i, []).append((f.start(4), end))
                if not cd:
                    block = None
                continue
            if block is not None:
                if not line.strip():
                    marker = False
                    continue
                if MARKER_RE.match(line):
                    marker = True
                if not marker:
                    spans.setdefault(i, []).append((0, len(line)))
    return spans


def _key_reading(k, own, known):
    """How a key carried before an id reads: 'own', 'other' (a known BRD) or 'unknown'."""
    if k == own:
        return "own"
    return "other" if k in known else "unknown"


def _own_key(key, keys, option):
    """A package is never its own prerequisite: read as one, its own documents' stops would all be left as packaged."""
    if key in keys:
        raise Refused("%s names %s, this package's own key" % (option, key))


# The documents authored from the register, which no grounding exists after: a grounding file that names one names a
# file of the customer's. The selftest holds each to section 1.1.
AUTHORED = ("prd.md", "ard.md", "specification.md", "proposal.md")
# a segment that makes a path one into the specs tree
TREE_SEG_RE = re.compile(r"(?:\.\.|specifications|(?:BRD|PRD|EPIC)-.*)\Z")
# a frontmatter's first field; an id: under a rule opens a register's record
FRONT_KEY_RE = re.compile(r"(?!id:)[a-z_][a-z0-9_-]*:(?:\s|$)")


def _unrendered(lines, placed, grounding):
    """[(line index, token, reason)] for what the de-Obsidianising pass left in a document this package rendered
    (sections 2 and 2.1): a frontmatter block, opening it or standing further down, and a [[wikilink]] or ![[embed]] outside a code span, a
    fence and the customer's quoted words. [[CG#4]] is a list of one id, as the register writes one, and in a grounding
    file a note can quote a shell's [[ -f x ]]."""
    first = next((i for i, line in enumerate(lines) if line.strip("\ufeff \t")), None)
    out = [(i, "---", "frontmatter") for i, line in _unfenced(lines, 0, len(lines)) if line.strip("\ufeff \t") == "---"
           and (i == first or i + 1 < len(lines) and FRONT_KEY_RE.match(lines[i + 1]))]
    if grounding:
        return out
    for i, line in _unfenced(lines, 0, len(lines)):
        code = [m.span() for m in CODE_RE.finditer(line)]
        for m in WIKILINK_RE.finditer(line):
            if not re.fullmatch(r"[A-Z]+#(?:n|[0-9]+)", m.group(1)) and not any(a <= m.start() < b for a, b in code) \
                    and not placed(i, m.start()):
                out.append((i, m.group(0), "a wikilink"))
    return out


def citations(bundle, key, prereq_keys=(), copied_keys=(), captured=(), captured_paths=(),
              source_basenames=(), manifest=None, known_keys=(), prereq_aux=(), ref=None, prereq_sources=()):
    _own_key(key, prereq_keys, "--prereq-key")
    _own_key(key, copied_keys, "--copied-key")
    ref = reference_text() if ref is None else ref
    names_rx, own_rx, paths_rx = working_names(ref, source_basenames, captured_paths)
    keys = [key] + list(prereq_keys)
    known = set(keys) | set(known_keys)
    captured, captured_paths, prereq_aux = set(captured), list(captured_paths), set(prereq_aux)
    files = _files([bundle])
    texts = {name: _document(name, full, captured) for name, full in files}
    try:
        bundle_names = {n for _, _, ns in os.walk(bundle) for n in ns}
    except OSError as e:
        raise Refused("cannot list the bundle: " + e.__class__.__name__)
    out = {"partitions": {}, "resolved": 0, "discharged": 0, "dead": [], "mismatch": [], "ambiguous": [],
           "unqualified": [], "unknown_key": [], "unreadable": [], "customer": [], "groups": [],
           "prerequisite_external": [], "prerequisite_dead": [], "prerequisite_mismatch": [],
           "prerequisite_unreadable": [], "unchecked": 0, "unrendered": []}
    part_of = {}
    for name in texts:
        k = _partition(os.path.basename(name), keys)
        part_of[name] = k
        if k is None:
            out["dead"].append({"file": name, "line": 0, "token": name, "reason": "unkeyed bundle document"})
        else:
            out["partitions"].setdefault(k, []).append(name)
    for k in copied_keys:
        if k not in out["partitions"]:
            out["dead"].append({"file": None, "line": 0, "token": k,
                                "reason": "a prerequisite package copied in answers to no partition"})
    copied = set(copied_keys)
    here = {}
    for root, _, ns in os.walk(bundle):
        for n in ns:
            here.setdefault(n, os.path.join(root, n))
    part_keys = keys + [k for k in known_keys if k not in keys]
    for pk, src in prereq_sources:
        # the copy is held whole first, so a reference prerequisite_dead names is its source's own
        if not os.path.isdir(src):
            out["dead"].append({"file": None, "line": 0, "token": src,
                                "reason": "%s's source bundle cannot be read" % pk})
            continue
        for root, _, ns in sorted(os.walk(src)):
            for n in sorted(ns):
                if n in prereq_aux or _partition(n, part_keys) != pk or not n.lower().endswith(DOC_EXT + IMAGE_EXT):
                    continue
                if n not in here:
                    out["dead"].append({"file": None, "line": 0, "token": n,
                                        "reason": "in %s's source bundle and missing from the copy" % pk})
                    continue
                try:
                    with open(os.path.join(root, n), "rb") as a, open(here[n], "rb") as b:
                        same = a.read() == b.read()
                except OSError as e:
                    raise Refused("cannot read " + n + ": " + e.__class__.__name__)
                if not same:
                    out["dead"].append({"file": None, "line": 0, "token": n,
                                        "reason": "differs from its copy source in %s's bundle" % pk})
    corpus, unchecked, unparsed = {}, {}, set()
    for k, names in out["partitions"].items():
        ids = {}
        for name in names:
            base = os.path.basename(name)[len(k) + 1:]
            classes = [c for c, files_ in CORPUS_FILES.items() if base in files_]
            if not classes:
                continue
            got, shaped = _corpus_ids(texts[name], base in TABLE_CORPORA)
            for cls in classes:
                ids.setdefault(cls, set()).update(g for g in got if g.startswith("[" + cls + "#"))
            if shaped and not got:
                # named once, a copied prerequisite's left as packaged since it is never rewritten
                # (section 5); a reference to a class it feeds is then unchecked, never dead
                out["prerequisite_unreadable" if k in copied else "unreadable"].append(
                    {"file": name, "classes": classes})
                unchecked.setdefault(k, set()).update(classes)
                unparsed.add(name)
        corpus[k] = ids

    def resolve(hit, k, tok, cls, span):
        if tok in corpus.get(k, {}).get(cls, set()):
            out["resolved"] += 1
            return
        if cls in unchecked.get(k, ()):
            out["unchecked"] += 1  # a corpus that could not be read says nothing of whether the id exists
            return
        hit["reason"] = "not in %s's %s corpus" % (k, cls)
        if span:
            hit["span"] = span
            out["customer"].append(hit)
        elif k in copied:
            out["prerequisite_dead"].append(hit)  # a copied prerequisite is never rewritten (section 5)
        else:
            out["dead"].append(hit)

    for name, text in texts.items():
        k = part_of[name]
        if k is None:
            continue
        base = os.path.basename(name)
        working = base[len(k) + 1:]
        lines = text.split("\n")
        rows = _table_kinds(lines)
        quoted = _quoted_spans(working, lines)
        whole = base in captured
        in_prereq = k != key
        defect_table = working == "brd-defect-log.md"
        evidence = _evidence_lines(text) if working in GROUNDING else set()
        found = {i: _locators(line, captured, captured_paths) for i, line in enumerate(lines)}

        def span_at(i, a):
            """(span, image_row) of offset a in line i: section 6.3's positions, or (None, None)."""
            row, (locs, tails, _) = rows.get(i), found[i]
            if whole:
                return "captured-file", None
            if any(s <= a < e for s, e in locs):
                return "locator", None
            if any(s <= a < e for s, e in tails):
                return "locator-tail", None
            if any(s <= a < e for s, e in quoted.get(i, ())):
                return "quoted", None
            if row:
                kind, cells = row
                if len(cells) == (4 if kind == "inventory" else 5):
                    if cells[1][0] <= a < cells[1][1]:
                        return kind + "-text", (_image_anchor(cells[2][2]) if kind == "inventory" else None)
                    if kind == "inventory" and cells[2][0] <= a < cells[2][1]:
                        return "anchor", None
            return None, None

        if not whole and not in_prereq and base != manifest:
            # the manifest quotes the customer's links as written (section 2.1)
            for i, tok, why in _unrendered(lines, lambda i, a: span_at(i, a)[0], working in GROUNDING):
                out["unrendered"].append({"file": name, "line": i + 1, "token": tok, "reason": why})
        for i, line in enumerate(lines):
            defect_row = defect_table and line.lstrip().startswith("|") and not SEPARATOR_RE.match(line)
            discharged_cells = []
            if defect_row:
                cells = _cells(line)
                if len(cells) >= 4:
                    discharged_cells.extend([(cells[2][0], cells[2][1]), (cells[3][0], cells[3][1])])
            figures_rows = working == "brd-figures.md" and re.match(r"^\s*- \*\*Rows:\*\*", line)
            # each structured field's value: (start, end, reading)
            fields = []
            starts = [fm.start() for fm in FIELD_RE.finditer(line)]
            for fm in FIELD_RE.finditer(line):
                end = min([d for d in _delimiters(line) if d > fm.end()] + [s for s in starts if s > fm.start()]
                          + [len(line)])
                fields.append((fm.end(), end, FIELD_READING[fm.group(1)], fm.group(1)))
            for m in ID_RE.finditer(line):
                cls, num = m.group(1), m.group(2)
                if cls == "SR" or num == "n":
                    continue
                tok, a = m.group(0), m.start()
                hit = {"file": name, "line": i + 1, "token": tok}
                span, image_row = span_at(i, a)
                if image_row is not None:
                    hit["image_row"] = image_row
                # the log is its owning BRD's, and so is the numbering of every requirement a row of it names
                if figures_rows or defect_row and cls == "BR" or any(s <= a < e for s, e in discharged_cells):
                    out["discharged"] += 1
                    continue
                field = next((f for f in fields if f[0] <= a < f[1]), None)
                before = line[:a]
                if field and field[2] == "ledger-rows":
                    out["discharged"] += 1
                    continue
                if field and field[2] == "keyed-else-report":
                    carried = [x for x in KEY_ANY_RE.findall(line[field[0]:field[1]]) if x != k]
                    if any(x in known for x in carried):
                        out["discharged"] += 1
                    else:
                        out["unqualified"].append(dict(hit, field=field[3]))
                    continue
                sk = SLASH_KEY_RE.search(before)
                if sk:
                    reading = _key_reading(sk.group(1), k, known)
                    if reading == "own":
                        resolve(hit, k, tok, cls, span)
                    elif not field:
                        out["unqualified"].append(dict(hit, field="a slash form outside a structured field"))
                    elif reading == "other":
                        out["discharged"] += 1
                    else:
                        out["unknown_key"].append(dict(hit, key=sk.group(1)))
                    continue
                if field and field[2] == "slash-else-report":
                    out["unqualified"].append(dict(hit, field=field[3]))
                    continue
                pk = PROSE_KEY_RE.search(before)
                if pk:
                    reading = _key_reading(pk.group(1), k, known)
                    if reading == "other":
                        out["discharged"] += 1
                        continue
                    if reading == "unknown":
                        out["unknown_key"].append(dict(hit, key=pk.group(1)))
                        if in_prereq:
                            # that package is never rewritten (section 5): an id qualified by a key of
                            # its own tree is named, never resolved into its partition
                            out["discharged"] += 1
                            continue
                resolve(hit, k, tok, cls, span)
            if whole:
                continue  # a captured file's own text is outside relation 3 (sections 6.2, 6.3 rule 3)
            if i in evidence:
                continue
            # a bundled name holding a space, whole inside its backticks: read by the word, it would name another file
            spaced = [m for m in CODE_RE.finditer(line) if " " in m.group(1) and m.group(1).count(".md") == 1
                      and m.group(1).endswith(".md") and _partition(m.group(1), keys) is not None]
            for m in sorted(spaced + [m for m in MD_TOKEN_RE.finditer(line)
                                      if not any(s.start() < m.start() < s.end() for s in spaced)],
                            key=lambda m: m.start(1)):
                tok = m.group(1).removeprefix("./")
                if line[m.end(1):m.end(1) + 1] == ":" and line[m.end(1) + 1:m.end(1) + 2].isdigit() \
                        and _partition(tok, keys) is None:
                    continue  # an unkeyed <file>:<line> locator names a repository file
                segs = tok.split("/")
                if segs[-1] in AUTHORED and working in GROUNDING:
                    continue
                shape1 = len(segs) == 1 and _partition(tok, keys) is not None
                shape2 = any(rx.match(tok) for rx in (paths_rx if len(segs) > 1 else names_rx + own_rx))
                if any(TREE_SEG_RE.match(s) for s in segs[:-1]):
                    shape2 = shape2 or any(rx.match(segs[-1]) for rx in names_rx)
                if not (shape1 or shape2):
                    continue
                if manifest and base == manifest and m.start(1) > 0 and line[m.start(1) - 1] in "`\"'" \
                        and m.end(1) < len(line) and line[m.end(1)] in "`\"'":
                    continue  # the manifest's quotation of a target as written
                if tok in bundle_names:
                    continue
                span, image_row = span_at(i, m.start(1))
                hit = {"file": name, "line": i + 1, "token": tok,
                       "reason": "names no file in the bundle" if shape1 else "a working filename, no file in the bundle"}
                if span:
                    hit["span"] = span
                    out["customer"].append(hit)
                elif in_prereq and (tok in prereq_aux or _partition(tok, keys) not in (k, None)):
                    # a file of a package that prerequisite carried, or its own prompt or manifest
                    out["prerequisite_external"].append(hit)
                elif k in copied:
                    out["prerequisite_dead"].append(hit)  # never rewritten (section 5)
                else:
                    out["dead"].append(hit)
    for k, names in out["partitions"].items():
        blocks = []
        for name in names:
            if os.path.basename(name)[len(k) + 1:] in GROUNDING:
                blocks.extend(dict(b, file=name) for b in _blocks(texts[name]))
        by_id = {b["id"]: b for b in blocks}
        for b in blocks:
            if not b["id"].startswith("[DG#") or b.get("class", "").strip() != "4":
                continue
            cites = re.search(r"\[CG#[0-9]+\]", b.get("cites", ""))
            reqs = set(REQ_RE.findall(b.get("claim", "")))
            if not cites:
                out["prerequisite_dead" if k in copied else "dead"].append(
                    {"file": b["file"], "line": b["line"], "token": b.get("cites", ""),
                     "reason": "class-4 cites no [CG#n] in %s" % k})
                continue
            if cites.group(0) not in by_id:
                continue  # relation 1 has reported that id already, on the cites line, or counted it unchecked
            if len(reqs) != 1:
                out["ambiguous"].append({"file": b["file"], "line": b["line"], "token": b["id"],
                                         "requirements": sorted(reqs),
                                         "reason": "its claim names no requirement" if not reqs
                                         else "its claim names more than one requirement"})
                continue
            cited = by_id[cites.group(0)]
            if next(iter(reqs)) not in REQ_RE.findall(cited.get("claim", "")):
                out["prerequisite_mismatch" if k in copied else "mismatch"].append({"file": b["file"], "line": b["line"], "token": b["id"],
                                        "cites": cites.group(0), "claim": b.get("claim", ""),
                                        "cited_claim": cited.get("claim", "")})
    for h in out["prerequisite_dead"]:
        if h["file"] in unparsed:
            h["unparsed"] = True  # its file's records did not parse, so no span of section 6.3 was placed
    index = {}
    for h in out["customer"]:
        g = (h["file"], h["token"], h.get("span"))
        if g not in index:
            index[g] = {"file": h["file"], "token": h["token"], "span": h.get("span"), "count": 0, "lines": []}
            out["groups"].append(index[g])
        index[g]["count"] += 1
        index[g]["lines"].append(h["line"])
    return out


FIELD_FIXTURES = {}  # marker -> the selftest case that exercises it


def citations_selftest(check):
    ref = reference_text()
    rows = structured_rows(ref)
    markers = [m for m, _, _ in STRUCTURED_FIELDS]
    check("section 6.2's table has one row per structured field the script reads",
          len(rows) == len(STRUCTURED_FIELDS) and all(sum(m in r for r in rows) == 1 for m in markers))
    check("every structured field's reading is one citations() branches on",
          {r for _, r, _ in STRUCTURED_FIELDS} <= set(READINGS))
    wn, _, wp = working_names(ref)
    check("section 1.1's working filenames are read from the reference, a dated one of any date and suffix",
          all(any(rx.match(n) for rx in wn) for n in (
              "decisions.md", "self-review-20261029.md", "customer-review-20251004-corrected.md", "prd-seed.md",
              "customer-review-prompt-20261029.md", "customer-delivery-note-20261029.md", "brd-link-log.md") + AUTHORED)
          and not any(rx.match(n) for rx in wn for n in ("self-review-2026.md", "notes.md"))
          and any(rx.match("interview/round-2.md") for rx in wp) and not any(rx.match("docs/decisions.md") for rx in wp))

    def run(files, **kw):
        kw.setdefault("key", "K-1")
        with tempfile.TemporaryDirectory() as d:
            for n, t in files.items():
                with open(os.path.join(d, n), "w", encoding="utf-8") as f:
                    f.write(t)
            return citations(d, ref=ref, **kw)

    def fixture(marker, label, cond):
        FIELD_FIXTURES[marker] = label
        check(label, cond)

    inv = "| id | text | source_anchor | defects |\n|---|---|---|---|\n| [BR#1] | a | 2. x | |\n"
    grd = "- id:       [CG#1]\n  claim: [BR#1] — x\n  verdict: CONFIRMED\n\n- id: [CG#12]\n  claim: [BR#1] — y\n"
    r = run({"K-1-brd-inventory.md": inv, "K-1-code-grounding.md": grd,
             "K-1-prompt.md": "See [CG#1], [CG#12], [BR#1], [SR#3] and [BR#n]; [CG#99] is gone.\n"})
    check("padded and unpadded ids parse; [SR#n] and placeholders are no hit; a missing id is dead",
          [h["token"] for h in r["dead"]] == ["[CG#99]"] and r["resolved"] == 8)
    r = run({"K-1-a.md": "x\n", "Z-a.md": "y\n"}, copied_keys=["P-2"], prereq_keys=["P-2", "P-3"])
    check("an unkeyed document is dead, and so is a copied-in prerequisite with no partition",
          sorted(h["reason"] for h in r["dead"]) == ["a prerequisite package copied in answers to no partition",
                                                    "unkeyed bundle document"])
    r = run({"K-1-code-grounding.md": grd, "P-2-code-grounding.md": "- id: [CG#7]\n  claim: [BR#1] — z\n",
             "K-1-brd-inventory.md": inv, "P-2-brd-inventory.md": inv, "K-10-x.md": "z\n",
             "K-1-prompt.md": "Ours [CG#7] dead; P-2 [CG#7] theirs; K-1 [CG#99] own and dead; Q-5 [CG#1]; "
                              "UTF-8 [CG#98].\n"},
            prereq_keys=["P-2", "K-10"], copied_keys=["P-2", "K-10"], known_keys=["Q-5"])
    check("own ids resolve; a known BRD's qualified id is discharged; an unknown key-shaped word is reported",
          sorted(h["token"] for h in r["dead"]) == ["[CG#7]", "[CG#98]", "[CG#99]"] and r["discharged"] == 2
          and [h["key"] for h in r["unknown_key"]] == ["UTF-8"] and r["partitions"]["K-10"] == ["K-10-x.md"])
    reg = ("id: [CD#1]\nconditional_on: P-2/[CD#2]\nchosen: |\n  outside the options: We want \"both\", as [BR#77] says\n\n"
           "id: [VD#2]\nargumentation: |\n  per [CG#55]\n\n"
           "id: [CD#3]\nargumentation: |\n  their [CG#56] words\n\n  Reopened 20261020: by [CD#1], since the\n"
           "  finding [CG#57] moved\n\n  re-decided, per [CG#58]\n")
    fixture("conditional_on:", "conditional_on: another key's decision is discharged",
            run({"K-1-decisions.md": reg}, prereq_keys=["P-2"])["discharged"] == 1)
    r = run({"K-1-decisions.md": reg})
    check("a [VD#n]'s argumentation and a [CD#n]'s Reopened paragraph are the package's own; a [CD#n]'s quoted words are the customer's",
          sorted(h["token"] for h in r["dead"]) == ["[CG#55]", "[CG#57]"]
          and sorted(h["token"] for h in r["customer"]) == ["[BR#77]", "[CG#56]", "[CG#58]"])
    creg = ("id: [CD#4]\ntaken: contract\ncontract_source: [\"Scope workbook [BR#78]\", \"v3 \\\"[BR#81]\\\"\", \"row [BR#80]\"]\n\n"
            "id: [VD#8]\ncontract_source: [\"x\", \"y\", \"row [BR#79]\"]\n")
    r = run({"K-1-decisions.md": creg})
    check("a [CD#n]'s contract_source title and version are quoted names; its place, and the field on a [VD#n], are the package's own",
          sorted(h["token"] for h in r["customer"]) == ["[BR#78]", "[BR#81]"]
          and sorted(h["token"] for h in r["dead"]) == ["[BR#79]", "[BR#80]"])
    areg = ("id: [VD#5]\ntaken: applied\napplied_from: S-2/[VD#4]\nargumentation: |\n  Applied from S-2 [VD#4]: x\n\n"
            "id: [VD#6]\ntaken: applied\napplied_from: [VD#5]\n\nid: [VD#7]\ntaken: applied\napplied_from: K-1/[VD#99]\n")
    r = run({"K-1-decisions.md": areg}, known_keys=["S-2"])
    fixture("applied_from:", "applied_from: a sibling's decision is discharged, a bare one and its own key resolved",
            r["discharged"] == 2 and [h["token"] for h in r["dead"]] == ["[VD#99]"]
            and not r["unqualified"] and not r["unknown_key"])
    cdl = "id: [CDF#1]\nblocked_on: P-2/[VD#4]\n\nid: [CDF#2]\nblocked_on: K-1/[VD#9]\n"
    r = run({"K-1-code-defect-log.md": cdl}, prereq_keys=["P-2"])
    fixture("blocked_on:", "blocked_on: another key discharged, its own key resolved",
            r["discharged"] == 1 and [h["token"] for h in r["dead"]] == ["[VD#9]"])
    r = run({"K-1-code-grounding.md": "- id: [CG#1]\n  prerequisite: the P-2 decision [VD#1] — x\n"
                                      "- id: [CG#2]\n  prerequisite: switch it, [VD#1]\n",
             "K-1-decisions.md": "id: [VD#1]\n"}, prereq_keys=["P-2"])
    fixture("`prerequisite`", "prerequisite: a value carrying a known key is discharged, a bare one reported, never resolved",
            r["discharged"] == 1 and [h["token"] for h in r["unqualified"]] == ["[VD#1]"] and r["resolved"] == 3)
    led = ("| id | text | disposition | defects | evidence |\n|---|---|---|---|---|\n"
           "| [BR#1] | y | rejected: K-1/[CD#9] | | |\n| [BR#4] | x | rejected: [DEF#1] | | |\n"
           "| [BR#5] | x | superseded-by: [BR#8] | | |\n| [BR#6] | x | covered-here | | |\n")
    r = run({"K-1-coverage-ledger.md": led, "K-1-brd-inventory.md": inv,
             "K-1-brd-defect-log.md": "| id | class | raised on | names | reason | resolution |\n|---|---|---|---|---|---|\n"
                                      "| [DEF#1] | duplicate | [BR#30] | [BR#31] | r | customer-amended K-1 20261020 |\n"})
    fixture("rejected:", "rejected: its own key resolved; an orphan row of any disposition resolves by its own id",
            [h["token"] for h in r["dead"]] == ["[CD#9]"])
    fixture("superseded-by:", "superseded-by: its [BR#n] is discharged",
            r["discharged"] == 3)
    fixture("customer-amended", "customer-amended carries no id: its line yields no entry of any kind",
            not any(h["line"] == 3 and h["file"] == "K-1-brd-defect-log.md"
                    for lst in ("dead", "unqualified", "unknown_key", "customer") for h in r[lst]))
    fixture("a defect entry is raised against", "the parent defect log's raised-on and names cells are discharged",
            not any(h["token"] in ("[BR#30]", "[BR#31]") for h in r["dead"]))
    moved = led + "| [BR#7] | re-cut to a sibling | covered-by: K-3 | | |\n"
    r = run({"K-1-coverage-ledger.md": moved, "K-1-brd-inventory.md": inv,
             "K-1-code-grounding.md": "- id: [CG#1]\n  claim: [BR#7] — x\n- id: [CG#2]\n  claim: [BR#70] — y\n",
             "K-1-customer-questions.md": "## Round 1, question 2\n\nIs [BR#7] monthly, and [BR#70]?\n",
             "K-1-decisions.md": "id: [CD#9]\nstatement: [BR#7] can wait, and [BR#70] too\n"})
    check("a claim, a question and a statement naming a row only the slice's own ledger still holds resolve; a requirement in "
          "neither file is dead",
          sorted((h["file"], h["token"]) for h in r["dead"] if "BR#" in h["token"]) == [("K-1-code-grounding.md", "[BR#70]"),
              ("K-1-customer-questions.md", "[BR#70]"), ("K-1-decisions.md", "[BR#70]")])
    r = run({"K-1-x.md": "resolved-by: K-1/[CD#9]\nresolved-by: [CG#4]\nprose P-2/[CD#5]\n"},
            prereq_keys=["P-2"])
    fixture("resolved-by:", "resolved-by: its own key resolved, a bare one reported; a slash form in prose is reported",
            [h["token"] for h in r["dead"]] == ["[CD#9]"]
            and sorted(h["token"] for h in r["unqualified"]) == ["[CD#5]", "[CG#4]"])
    r = run({"K-1-brd-figures.md": "## source/i.png\n\n- **Rows:** yields [BR#14]; illustrates [BR#6]\n\n"
                                   "### Text\n\n````text\nsee [BR#77]\n```\nstill [BR#79]\n````\n\n### Flow\n\n- a → [BR#80]\n"})
    fixture("*Rows* line", "the figures Rows line is discharged; its Text, nested fences and Flow are the customer's",
            r["discharged"] == 2 and sorted(h["token"] for h in r["customer"]) == ["[BR#77]", "[BR#79]", "[BR#80]"])
    check("every structured field has a fixture of its own", set(FIELD_FIXTURES) == set(markers))
    r = run({"K-1-decisions.md": "header only\n", "K-1-code-grounding.md": "- id: CG-1\n  claim: x\n"})
    check("a header-only register is empty; a grounding file whose ids are malformed is unreadable, once",
          [h["file"] for h in r["unreadable"]] == ["K-1-code-grounding.md"])
    r = run({"K-1-brief.md": "Their [BR#4]; see notes.md and K-1-gone.md.\n", "K-1-brd-inventory.md": inv},
            captured=["K-1-brief.md"])
    check("a captured file's ids go to the ruling, and its links are outside relation 3",
          [h["span"] for h in r["customer"]] == ["captured-file"] and r["dead"] == [] and r["groups"][0]["count"] == 1)
    inv2 = inv + "| [BR#2] | b | 2. Fields (see [DEF#7]) | |\n"
    r = run({"K-1-brd-inventory.md": inv2})
    p = run({"K-1-x.md": "See ../decisions.md, ../grounding/code-grounding.md, PRD-A-1/decisions.md, specifications/BRD-A/"
                         "PRD-A-1/interview/round-2.md; not ../README.md, docs/decisions.md or ../docs/a.md. Per prd.md.\n",
             "K-1-code-grounding.md": "- id: [CG#1]\n  claim: follow proposal.md\n  note: the root specification.md, not ard.md "
                                      "or prd.md; see decisions.md\n"}, source_basenames=["README.md"])
    check("relation 3: a path into the specs tree is a working filename; a PRD, an ARD, a specification or a proposal "
          "named in a grounding file is the customer's",
          [h["token"] for h in p["dead"]] == ["decisions.md", "../decisions.md", "../grounding/code-grounding.md",
                                              "PRD-A-1/decisions.md", "specifications/BRD-A/PRD-A-1/interview/round-2.md",
                                              "prd.md"])
    p = run({"K-1-a.md": "\n---\nupstreams:\n  - path: x\n---\n", "K-1-b.md": "Its frontmatter is left out.\n\n---\nkey: K-1\n",
             "K-1-decisions.md": "text\n\n---\nid: [VD#1]\nstatus: open\n\n---\nNote: a rule\n\n---\n\n```\n---\nkey: x\n```\n"})
    check("a frontmatter block below the first line is unrendered too; a rule before a record or a sentence, and a block "
          "inside a fence, are not",
          [(h["file"], h["line"]) for h in p["unrendered"]] == [("K-1-a.md", 2), ("K-1-b.md", 3)])
    log = ("| id | class | raised on | names | reason | resolution |\n|---|---|---|---|---|---|\n"
           "| [DEF#2] | conflict | [BR#5] | [BR#6] | the first day ([BR#5]) and the last ([BR#6], see [DEF#9]) differ | open |\n")
    d = run({"K-1-brd-defect-log.md": log, "K-1-brd-inventory.md": inv, "K-1-x.md": "ours [BR#5]\n"})
    check("a [BR#n] anywhere in a defect-log row, its reason included, is discharged; any other id there, and the same "
          "one in another document, is not",
          [(h["file"], h["token"]) for h in d["dead"]] == [("K-1-brd-defect-log.md", "[DEF#9]"), ("K-1-x.md", "[BR#5]")])
    front = "---\nupstreams:\n  - path: specifications/x/grounding/code-grounding.md\n---\n\n"
    u = run({"K-1-decisions.md": front + "id: [VD#1]\nevidence: [[CG#4]]\nsettles: [[DEF#1], [DEF#2]]\nstatement: see "
                                 "[[slices]] and ![[board.canvas]], not `[[x]]` or [[BR#n]]\n\n"
                                 "id: [CD#2]\nargumentation: |\n  their [[notes]]\n",
             "K-1-code-grounding.md": "- id: [CG#4]\n  claim: x\n  note: if [[ -f x ]] ran\n",
             "K-1-manifest.md": "linked as [[notes.md]]\n", "K-1-brief.md": front + "[[theirs]]\n",
             "K-1-x.md": "```\n[[ -f y ]]\n```\n---\n", "P-2-decisions.md": front + "[[old]]\n"},
            captured=["K-1-brief.md"], manifest="K-1-manifest.md", prereq_keys=["P-2"], copied_keys=["P-2"])
    check("a rendered document's leading frontmatter and a wikilink left in it are unrendered; a one-element list of ids, a "
          "code span, a grounding file, the manifest, the customer's words and a copied file are not",
          u.get("unrendered") == [
              {"file": "K-1-decisions.md", "line": 1, "token": "---", "reason": "frontmatter"},
              {"file": "K-1-decisions.md", "line": 9, "token": "[[slices]]", "reason": "a wikilink"},
              {"file": "K-1-decisions.md", "line": 9, "token": "![[board.canvas]]", "reason": "a wikilink"}])
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "K-1-old.md"), "wb") as f:
            f.write("Preis in \u20ac: [BR#9]\n".encode("cp1252"))
        try:
            got = [h["token"] for h in citations(d, "K-1", captured=["K-1-old.md"], ref=ref)["customer"]]
        except Refused as e:
            got = str(e)
        check("a captured file that is not UTF-8 is read all the same (%r)" % (got,), got == ["[BR#9]"])
    for kw in ({"prereq_keys": ["K-1"]}, {"copied_keys": ["K-1"]}):
        try:
            run({"K-1-x.md": "x\n"}, **kw)
            got = None
        except Refused as e:
            got = str(e)
        check("the package's own key as a prerequisite's is refused (%r)" % (got,), bool(got) and "own key" in got)
    check("an id inside an inventory row's source_anchor is the customer's naming",
          [h["span"] for h in r["customer"]] == ["anchor"])
    dg = ("- id: [CG#1]\n  claim: [BR#1] — x\n\n- id: [CG#2]\n  claim: [BR#2] — y\n\n"
          "- id: [DG#1]\n  class: 4\n  cites: [CG#1]\n  claim: the export, per [BR#1], runs\n\n"
          "- id: [DG#2]\n  class: 4\n  cites: [CG#2]\n  claim: [BR#1] — z\n\n"
          "- id: [DG#3]\n  class: 4\n  cites: [CG#9]\n  claim: [BR#1] — w\n\n"
          "- id: [DG#4]\n  class: 4\n  cites: [CG#1]\n  claim: [BR#1] and [BR#2]\n\n"
          "id: [DG#5]\nclass: 4\ncites: [CG#2]\nclaim: |\n  multi-line, about [BR#1]\n\n"
          "- id: [DG#6]\n  class: 4\n  cites: none\n  claim: [BR#1] — v\n")
    r = run({"K-1-design-grounding.md": dg, "K-1-brd-inventory.md": inv + "| [BR#2] | b | 2. y | |\n"})
    check("relation 2: matches pass; mismatches — a dashless block and a block-scalar claim among them — are reported",
          sorted(h["token"] for h in r["mismatch"]) == ["[DG#2]", "[DG#5]"]
          and [h["token"] for h in r["ambiguous"]] == ["[DG#4]"]
          and [h["token"] for h in r["dead"]].count("[CG#9]") == 1
          and [h["token"] for h in r["dead"] if "class-4" in h["reason"]] == ["none"])
    r = run({"K-1-decisions.md": "id: [CD#1]\n",
             "K-1-prompt.md": "Open K-1-decisions.md, not K-1-gone.md; not self-review-20261029.md; "
                              "evidence README.md:12; plain notes.md.\n",
             "K-1-code-grounding.md": "- id: [CG#1]\n  claim: x\n  evidence:\n    - path: README.md\n"
                                      "      lines: [3]\n    - path: decisions.md\n  verdict: CONFIRMED\n"},
            source_basenames=["README.md"])
    check("relation 3: an absent or excluded name is dead; grounding evidence, in either form, is no hit",
          sorted(h["token"] for h in r["dead"]) == ["K-1-gone.md", "self-review-20261029.md"])
    r = run({"K-1-decisions.md": "id: [VD#1]\nargumentation: |\n  Reopened 20261012: from customer-review-20261012.md, "
                                 "then customer-review-20261013-corrected.md and customer-review-prompt-20261012.md.\n"})
    check("relation 3: a dated working file of any earlier date, a suffixed one included, is dead, and its reason says "
          "it is a working filename",
          [(h["token"], h["reason"].startswith("a working filename")) for h in r["dead"]]
          == [("customer-review-20261012.md", True), ("customer-review-20261013-corrected.md", True),
              ("customer-review-prompt-20261012.md", True)])
    r = run({"K-1-x.md": "Named grounding/code-grounding.md, ./decisions.md, `interview/round-2.md`, brd/source/a b.md, "
                         "brd/source/ab.md, docs/decisions.md, decisions.md:4 and `K-1-Their BRD v3.md`, not "
                         "`K-1-Their BRD v2.md`, `K-1 Customer Review 20261012.md` or `K-1-x.md and K-1-x.md`.\n",
             "K-1-Their BRD v2.md": "x\n",
             "K-1-code-grounding.md": "- id: [CG#1]\n  claim: x\n  evidence:\n    - path: grounding/code-grounding.md\n"},
            captured=["K-1-Their BRD v2.md"], captured_paths=["source/ab.md"], source_basenames=["ab.md"])
    check("relation 3: a working path of section 1.1's and a bundled name holding a space are tested whole; a path of the "
          "customer's repository is not",
          [h["token"] for h in r["dead"]] == ["grounding/code-grounding.md", "decisions.md", "interview/round-2.md",
                                              "brd/source/ab.md", "K-1-Their BRD v3.md"])
    r = run({"K-1-manifest.md": "brd/source/a.md → K-1-a.md — linked as `notes.md`; see decisions.md\n",
             "K-1-a.md": "x\n"}, manifest="K-1-manifest.md", source_basenames=["notes.md"])
    check("only the target the manifest quotes as written is exempt; its own prose is tested",
          [h["token"] for h in r["dead"]] == ["decisions.md"])
    r = run({"P-2-01-q.md": "the parent's row P-2 [BR#12]\n"}, prereq_keys=["P-2-01"], copied_keys=["P-2-01"])
    check("in a copied prerequisite, an id its own tree's key qualifies is named and discharged, never resolved",
          r["dead"] == [] and [h["key"] for h in r["unknown_key"]] == ["P-2"] and r["discharged"] == 1)
    r = run({"K-1-manifest.md": "decisions.md\n", "K-1-a.md": "x\n"}, manifest="K-1-manifest.md")
    check("a manifest name at a line's edge, unquoted, is tested", [h["token"] for h in r["dead"]] == ["decisions.md"])
    r = run({"P-2-x.md": "see P-2-gone.md, Q-9-other.md and P-2-manifest.md\n"},
            prereq_keys=["P-2", "Q-9"], copied_keys=["P-2"], prereq_aux=["P-2-manifest.md"])
    check("in a copied prerequisite, a file of a package it carried, or its own manifest, is named, never a stop; "
          "its own missing file is left as packaged",
          r["dead"] == [] and [h["token"] for h in r["prerequisite_dead"]] == ["P-2-gone.md"]
          and sorted(h["token"] for h in r["prerequisite_external"]) == ["P-2-manifest.md", "Q-9-other.md"])
    r = run({"P-2-code-grounding.md": "- id: [CG#7]\n  claim: [BR#1] — z\n",
             "P-2-design-grounding.md": "- id: [DG#1]\n  class: 4\n  cites: [CG#42]\n  claim: [BR#1] — y\n\n"
                                        "- id: [DG#2]\n  class: 4\n  cites: none\n  claim: [BR#1] — w\n",
             "P-2-brd-inventory.md": inv, "P-2-q.md": "per [CG#7] and [CG#99]\n", "K-1-x.md": "ours [CG#5]\n"},
            prereq_keys=["P-2"], copied_keys=["P-2"])
    check("a dead id or class-4 cites inside a copied prerequisite is left as packaged; this package's own is dead",
          [h["token"] for h in r["dead"]] == ["[CG#5]"]
          and sorted(h["token"] for h in r["prerequisite_dead"]) == ["[CG#42]", "[CG#99]", "none"]
          and [h["token"] for h in r["prerequisite_dead"] if "class-4" in h["reason"]] == ["none"])
    r = run({"P-2-q.md": "per [CG#9]\n"}, prereq_keys=["P-2"])
    check("a prerequisite's document the run was not told it copied keeps its dead reference a stop",
          [h["token"] for h in r["dead"]] == ["[CG#9]"] and r["prerequisite_dead"] == [])
    with tempfile.TemporaryDirectory() as src:
        for n, t in {"P-2-decisions.md": "id: [VD#3]\n", "P-2-q.md": "per [VD#3] and [VD#9]\n",
                     "P-2-prompt.md": "Package reviewed: x\n", "Q-9-z.md": "z\n", "P-2-q.md.bak": "old\n"}.items():
            with open(os.path.join(src, n), "w", encoding="utf-8") as f:
                f.write(t)
        kw = dict(prereq_keys=["P-2"], copied_keys=["P-2"], prereq_aux=["P-2-prompt.md"],
                  prereq_sources=[("P-2", src)])
        r = run({"P-2-q.md": "per [VD#3]\n"}, **kw)
        check("a copied prerequisite's file its source bundle holds and the copy lacks, or holds otherwise, is dead",
              sorted(h["token"] for h in r["dead"]) == ["P-2-decisions.md", "P-2-q.md"])
        r = run({"P-2-q.md": "per [VD#3] and [VD#9]\n", "P-2-decisions.md": "id: [VD#3]\n"}, **kw)
        check("a whole copy leaves only its source's own dead references as packaged",
              r["dead"] == [] and [h["token"] for h in r["prerequisite_dead"]] == ["[VD#9]"])
    two = "- id: [CG#1]\n  claim: [BR#1] — x\n\n- id: [CG#2]\n  claim: [BR#2] — y\n"
    off = "- id: [DG#1]\n  class: 4\n  cites: [CG#2]\n  claim: [BR#1] — z\n"
    r = run({"P-2-code-grounding.md": two, "P-2-design-grounding.md": off,
             "K-1-code-grounding.md": two, "K-1-design-grounding.md": off},
            prereq_keys=["P-2"], copied_keys=["P-2"])
    check("relation 2: a mismatch inside a copied prerequisite is left as packaged; this package's own is a mismatch",
          [h["file"] for h in r["mismatch"]] == ["K-1-design-grounding.md"]
          and [h["file"] for h in r.get("prerequisite_mismatch", [])] == ["P-2-design-grounding.md"])
    r = run({"P-2-code-grounding.md": "- id: CG-1\n  claim: x\n",
             "P-2-design-grounding.md": "- id: [DG#1]\n  class: 1\n  claim: y\n",
             "P-2-decisions.md": "id: [VD#1]\n", "P-2-q.md": "per [CG#1], [DG#1] and [DG#7]; [VD#4]\n",
             "K-1-code-grounding.md": "- id: CG-1\n  claim: x\n", "K-1-x.md": "ours [CG#1]\n"},
            prereq_keys=["P-2"], copied_keys=["P-2"])
    check("an unreadable corpus is named once — inside a copied prerequisite left as packaged, in this package a stop — "
          "and a reference to a class it feeds whose id no readable file of the partition holds is unchecked, never dead",
          [h["file"] for h in r["unreadable"]] == ["K-1-code-grounding.md"]
          and [h["file"] for h in r.get("prerequisite_unreadable", [])] == ["P-2-code-grounding.md"]
          and r.get("unchecked") == 3 and [h["token"] for h in r["prerequisite_dead"]] == ["[VD#4]"]
          and r["dead"] == [])
    led = "| id | text | disposition | defects | evidence |\n|---|---|---|---|---|\n| [BR#1] | a | covered-here | | |\n"
    r = run({"P-2-brd-inventory.md": "| id | text | source_anchor | defects |\n|---|---|---|---|\n| BR-1 | a | 2. x | |\n",
             "P-2-coverage-ledger.md": led}, prereq_keys=["P-2"], copied_keys=["P-2"])
    check("a ledger row's id over an unreadable inventory resolves in the ledger, and the inventory is still named",
          r["resolved"] == 1 and r.get("unchecked") == 0 and r["prerequisite_dead"] == []
          and [h["file"] for h in r["prerequisite_unreadable"]] == ["P-2-brd-inventory.md"])
    r = run({"P-2-decisions.md": "id: CD-2\nargumentation: |\n  the customer's [BR#9]\n", "P-2-brd-inventory.md": inv,
             "P-2-q.md": "see [BR#8]\n"}, prereq_keys=["P-2"], copied_keys=["P-2"])
    check("a dead reference inside a copied corpus file whose records do not parse is marked unparsed; one elsewhere is not",
          sorted((h["token"], h.get("unparsed", False)) for h in r["prerequisite_dead"])
          == [("[BR#8]", False), ("[BR#9]", True)])
    r = run({"K-1-x.md": "x\n"})
    check("the two left-as-packaged lists and the unchecked count are present when empty",
          r.get("prerequisite_mismatch") == [] and r.get("prerequisite_unreadable") == [] and r.get("unchecked") == 0)
    r = run({"K-1-prompt.md": "see K-1-gone.md:12, K-1-x.md:3 and README.md:12\n", "K-1-x.md": "x\n"},
            source_basenames=["README.md"])
    check("a key-prefixed <name>.md:<line> is a bundle filename and is tested; an unprefixed one is a repository locator",
          [h["token"] for h in r["dead"]] == ["K-1-gone.md"])


# ---------------------------------------------------------------------------------------------------
# sets: bundle-packaging section 7, run over an assembled bundle and the delivery note
# ---------------------------------------------------------------------------------------------------

PART_RE = re.compile(r"^##\s+([0-9]+)\s*[.·:]?\s")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")


def _read(path, name):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        raise Refused("no " + name + " to read")
    except (OSError, UnicodeDecodeError) as e:
        raise Refused("cannot read " + name + " as UTF-8: " + e.__class__.__name__)


def prompt_parts(lines):
    """{part: (heading line index, end index)} for the prompt's eleven parts, each a '## <N>' heading
    with '.', '·' or ':' after the number, outside a code fence. Anything but parts 1 to 11, once each
    and in order, is refused: the relations below cannot be placed in a prompt whose parts are not."""
    heads, fence = [], None
    for i, line in enumerate(lines):
        f = FENCE_RE.match(line)
        if f:
            if fence is None:
                fence = f.group(1)[0]
            elif f.group(1)[0] == fence:
                fence = None
            continue
        if fence is None:
            m = PART_RE.match(line)
            if m:
                heads.append((int(m.group(1)), i))
    found = [n for n, _ in heads]
    if found != list(range(1, 12)):
        raise Refused("the prompt's part headings are not parts 1 to 11, once each and in order: found %s"
                      % found)
    return {n: (i, heads[k + 1][1] if k + 1 < len(heads) else len(lines)) for k, (n, i) in enumerate(heads)}


LIVE_POSITION = ("open", "decided", "reopened")
# Relation 1's enumerations: the part, the sub-heading Phase 6 renders it under, the prefix or prefixes
# its records carry, the working name of its source, the filter as written, and the filter as the records' own
# fields test it (section 7.1, "Resolve the filter against the records' own fields").
REGIONS = [
    (6, "Code defects we will repair", "CDF", "code-defect-log.md", "disposition: in-scope",
     lambda r, u: r.get("disposition") == "in-scope"),
    (7, "Open assumptions", "AS", "decisions.md", "status: open", lambda r, u: r.get("status") == "open"),
    (8, "Positions and assumptions that could still move", ("VD", "CD", "AS"), "decisions.md",
     "conditional_on an unreviewed prerequisite: a position, [VD#n] or [CD#n], open, decided or reopened, "
     "an assumption open",
     lambda r, u: r.get("status") in (LIVE_POSITION if _idkey(r["id"])[0] in ("VD", "CD") else ("open",))
     and r.get("conditional_on", "").split("/", 1)[0].strip() in u),
    (8, "Code defects whose scope is unsettled", "CDF", "code-defect-log.md", "disposition: conditional",
     lambda r, u: r.get("disposition") == "conditional"),
    (9, "Open assumptions", "AS", "decisions.md", "status: open", lambda r, u: r.get("status") == "open"),
    (11, "Code defects we will not repair", "CDF", "code-defect-log.md", "disposition: out-of-scope",
     lambda r, u: r.get("disposition") == "out-of-scope"),
]
SUBHEAD_RE = re.compile(r"^(#{3,6})\s+(?:[0-9]+(?:\.[0-9]+)*\.?\s+)?(.+?)\s*$")
ANY_HEAD_RE = re.compile(r"^(#{1,6})\s")
# an item opens at column 0: a nested bullet is part of the record above it, never a record
ITEM_RE = re.compile(r"^(?:[-*+]\s|[0-9]+[.)]\s|\||#{1,6}\s)")
OPENER_RE = re.compile(r"^[\s*_`]*\[([A-Z]+)#([0-9]+)\]")
RANGE_TAIL_RE = re.compile(r"^[\s*_`]*[–-][\s*_`]*\[([A-Z]+)#([0-9]+)\]")


def _unfenced(lines, start, end):
    """(index, line) for the lines in [start, end) outside a code fence."""
    fence = None
    for i in range(start, end):
        f = FENCE_RE.match(lines[i])
        if f:
            if fence is None:
                fence = f.group(1)[0]
            elif f.group(1)[0] == fence:
                fence = None
            continue
        if fence is None:
            yield i, lines[i]


def regions(lines, parts):
    """{(part, title): (start, end)} for each of REGIONS' sub-headings: from the heading to the next
    heading of its level or higher, or the part's end. A sub-heading Phase 6 renders and the prompt
    lacks is refused: the enumeration under it cannot be placed."""
    out = {}
    for part, title, *_ in REGIONS:
        a, b = parts[part]
        found = None
        for i, line in _unfenced(lines, a + 1, b):
            m = SUBHEAD_RE.match(line)
            if found is None:
                if m and m.group(2) == title:
                    found = (i, len(m.group(1)))
                continue
            h = ANY_HEAD_RE.match(line)
            if h and len(h.group(1)) <= found[1]:
                out[(part, title)] = (found[0], i)
                break
        if found is None:
            raise Refused("part %d of the prompt has no '%s' sub-heading" % (part, title))
        out.setdefault((part, title), (found[0], b))
    return out


def _idkey(rid):
    m = re.match(r"\[([A-Z]+)#([0-9]+)\]", rid)
    return (m.group(1), int(m.group(2)))


def members(lines, prefix):
    """The ids of prefix (one, or a tuple of them) that open an item -- a list item, a table row's first cell, a heading --
    with a range in that position expanded. An id anywhere else in an item is a mention, not a member
    (section 7.1, "Members open an item")."""
    prefixes = (prefix,) if isinstance(prefix, str) else tuple(prefix)
    out = set()
    for _, line in _unfenced(lines, 0, len(lines)):
        m = ITEM_RE.match(line)
        if not m or SEPARATOR_RE.match(line):
            continue
        rest = line[m.end():]
        o = OPENER_RE.match(rest)
        if not o or o.group(1) not in prefixes:
            continue
        lo = hi = int(o.group(2))
        tail = RANGE_TAIL_RE.match(rest[o.end():])
        if tail and tail.group(1) == o.group(1):
            lo, hi = sorted((lo, int(tail.group(2))))
        out.update("[%s#%d]" % (o.group(1), n) for n in range(lo, hi + 1))
    return sorted(out, key=_idkey)


def _records(bundle, name):
    """The records of a register-shaped source, by part 1's reader; an absent file is an empty corpus."""
    path = os.path.join(bundle, name)
    if not os.path.exists(path):
        return []
    return _blocks(_read(path, name))


def _stem(name):
    for ext in DOC_EXT:
        if name.lower().endswith(ext):
            return name[:-len(ext)]
    return name


def manifest_documents(text):
    """The names manifest_names() reads, each with its extension stripped."""
    return [_stem(n) for n in manifest_names(text)]


def manifest_names(text):
    """The first cells of every table under the manifest's '## Documents' heading (Phase 8 rule 6), up
    to the next '## ' heading, each the name inside its backticks; an image row is out of scope (section 7.1)."""
    lines = text.split("\n")
    try:
        a = next(i for i, l in enumerate(lines) if re.match(r"^##\s+Documents\s*$", l))
    except StopIteration:
        raise Refused("the manifest has no '## Documents' heading to read its document list from")
    names, inside, tables = [], False, 0
    for line in lines[a + 1:]:
        if line.startswith("## "):
            break
        if not line.lstrip().startswith("|"):
            inside = False
            continue
        if SEPARATOR_RE.match(line):
            inside, tables = True, tables + 1
            continue
        if not inside:
            continue  # a table's header row
        cells = _cells(line)
        if not cells:
            continue
        cell = cells[0][2].strip()
        q = re.fullmatch(r"`([^`]+)`", cell)
        name = q.group(1) if q else cell
        if not name.lower().endswith(IMAGE_EXT):
            names.append(name)
    if not tables:
        raise Refused("the manifest has no table under '## Documents' to read its document list from")
    return names


CLAUSE_RE = re.compile(r"(?i:the) `([^`]+)` repository at commit `([0-9a-f]{7,40})`")
COMMIT_WORD_RE = re.compile(r"(?<![\w/.\-])([0-9a-f]{7,40})(?![\w/\-]|\.\w)")


def baseline_pairs(text):
    """(repo, commit) for each entry of a baselines document, in order, a repeat recorded once -- read by
    the fields of workflows-core grounding-format section 4's layout, and of the one before it."""
    pairs, repo = [], None
    for line in text.split("\n"):
        if re.match(r"^-\s", line):
            repo = None  # a new entry: section 4's opens '- date:', an older one '- repo:'
        m = re.match(r"^\s*(?:-\s*)?repo\s*:\s*(.+?)\s*$", line)
        if m:
            repo = m.group(1).strip("`")
            continue
        m = re.match(r"^\s*commit\s*:\s*([0-9a-f]{7,40})\s*$", line)
        if m and repo and (repo, m.group(1)) not in pairs:
            pairs.append((repo, m.group(1)))
    return pairs


def _is_pin(word, commits):
    """Section 7.1's commit word: a valid YYYYMMDD date, or a word of hex letters alone, is a pin only
    where it prefixes a baseline commit -- the note is prose, and both read as hex."""
    if any(c.startswith(word) for c in commits):
        return True
    if word.isalpha():
        return False
    if len(word) == 8 and word.isdigit():
        try:
            datetime.datetime.strptime(word, "%Y%m%d")
            return False
        except ValueError:
            pass
    return True


def note_pins(out, note_text, pairs, source):
    """Relation 3: the note's pin clauses and commit words against the baselines' (repo, commit) pairs."""
    text = " ".join(note_text.split())
    base = {}
    for repo, commit in pairs:
        base.setdefault(repo, []).append(commit)
    every = [c for _, c in pairs]
    named, extra, covered, spans = [], [], set(), []
    for m in CLAUSE_RE.finditer(text):
        repo, word = m.group(1), m.group(2)
        spans.append(m.span())
        named.append("%s at %s" % (repo, word))
        hits = sorted({c for c in base.get(repo, []) if c.startswith(word)})
        if hits:
            covered.add(repo)
            if len(hits) > 1:
                out["ambiguous"].append({"relation": 3, "where": "delivery note", "token": word, "commits": hits})
        else:
            extra.append("%s at %s" % (repo, word))
    for m in COMMIT_WORD_RE.finditer(text):
        word = m.group(1)
        if any(a <= m.start() < b for a, b in spans) or not _is_pin(word, every):
            continue
        named.append(word)
        hits = sorted({c for c in every if c.startswith(word)})
        if not hits:
            extra.append(word)
        elif len(hits) > 1:
            out["ambiguous"].append({"relation": 3, "where": "delivery note", "token": word, "commits": hits})
    entry = {"relation": 3, "where": "delivery note", "source": source,
             "filter": "repositories and their pinned commits", "named": named,
             "held": ["%s at %s" % p for p in pairs], "extra": extra,
             "missing": ["%s at %s" % (repo, cs[-1]) for repo, cs in base.items() if repo not in covered]}
    if named and not pairs:
        entry["verdict"] = "unreadable"
        out["unreadable"].append(entry)
    elif entry["missing"] or entry["extra"]:
        entry["verdict"] = "mismatch"
        out["mismatch"].append(entry)
    else:
        entry["verdict"] = "pass"
    out["relations"].append(entry)


def _compare(out, relation, where, source, filter_, named, held, key=_idkey):
    named, held = sorted(set(named), key=key), sorted(set(held), key=key)
    entry = {"relation": relation, "where": where, "source": source, "filter": filter_, "named": named,
             "held": held, "missing": [x for x in held if x not in named],
             "extra": [x for x in named if x not in held]}
    if named and not held:
        entry["verdict"] = "unreadable"
        out["unreadable"].append(entry)
    elif entry["missing"] or entry["extra"]:
        entry["verdict"] = "mismatch"
        out["mismatch"].append(entry)
    else:
        entry["verdict"] = "pass"
    out["relations"].append(entry)


QUESTION_RE = re.compile(r"^##\s+(Round [0-9]+, question [0-9]+)\s*$")


def _rows(text):
    """Each row of a table corpus: its id, and the first word of its disposition or its resolution where it has one."""
    out, head, col = [], False, None
    for line in text.split("\n"):
        if not line.lstrip().startswith("|"):
            head = False
            continue
        cells = [c[2].strip() for c in _cells(line)]
        if cells and cells[0] == "id":
            head, col = True, next((i for i, c in enumerate(cells) if c in ("disposition", "resolution")), None)
        elif head and cells and re.fullmatch(r"\[[A-Z]+#[0-9]+\]", cells[0]):
            word = cells[col].split() if col is not None and col < len(cells) else []
            out.append(" ".join([cells[0]] + [w.rstrip(":") for w in word[:1]]))
    return out


def _held(name, text):
    """The records of one corpus document, by the parsers citations and relation 1 read it with, each with the status,
    verdict, disposition or resolution it carries: what a rendered copy must hold exactly as its source does
    (relation 5)."""
    if name in TABLE_CORPORA:
        return _rows(text)
    if name == "customer-questions.md":
        return [m.group(1) for m in map(QUESTION_RE.match, text.split("\n")) if m]
    return [" ".join([b["id"], b.get("status") or b.get("verdict") or b.get("disposition") or ""]).strip()
            for b in _blocks(text)]


def _stray(bundle, record, documents):
    """What the assembled folder holds that is no part of the package: every entry but a document, which relation 2
    compares with the manifest, and an image the place record copied in -- a hidden file, a folder, which ends in '/', and
    a link among them. Relation 2 reads no extension, so of two documents that differ by theirs alone, one that was not
    copied in is stray too where <documents>, the manifest's names, holds the other and not it. Named, never touched."""
    listed = None if record is None else {c.get("name") for c in _record(record).get("copied", [])}
    out = []
    try:
        for n in _bytewise(os.listdir(bundle)):
            mode = os.lstat(os.path.join(bundle, n)).st_mode
            image = n.lower().endswith(IMAGE_EXT) and (listed is None or n in listed)
            double = n not in documents and n not in (listed or ()) and any(
                d != n and _fold(_stem(d)) == _fold(_stem(n)) for d in documents if os.path.lexists(os.path.join(bundle, d)))
            if not (stat.S_ISREG(mode) and (image or n.lower().endswith(DOC_EXT) and not double)):
                out.append(n + "/" * stat.S_ISDIR(mode))
    except OSError as e:
        raise Refused("cannot list the bundle: " + e.__class__.__name__)
    return out


def _move_out(folder, stray):
    """The commands that move each stray entry out of <folder>, for a person to paste: a new folder beside it, so that
    nothing is written over, and one mv for each, every path quoted whatever it holds."""
    if not stray:
        return []
    base = os.path.abspath(folder) + "-moved-out"
    aside, n = base, 1
    while os.path.lexists(aside):
        n += 1
        aside = "%s-%d" % (base, n)
    return ["mkdir -- " + shlex.quote(aside)] + [
        "mv -- %s %s" % (shlex.quote(os.path.join(os.path.abspath(folder), s.rstrip("/"))), shlex.quote(aside + "/")) for s in stray]


def _digest(path):
    """The SHA-256 of a regular file, in hex, or None where <path> is none."""
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0))
    except OSError:
        return None
    with os.fdopen(fd, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest() if stat.S_ISREG(os.fstat(fh.fileno()).st_mode) else None


def _set_of(kept):
    """{name: digest} of the package's files, as sets --set wrote them down."""
    try:
        with open(kept, encoding="utf-8") as fh:
            files = dict(json.load(fh)["files"])
    except (OSError, UnicodeDecodeError, ValueError, KeyError, TypeError) as e:
        raise Refused("cannot read the package's list of files " + kept + ": " + e.__class__.__name__)
    for n in files:
        if n in ("", ".", "..") or n != os.path.basename(n):
            raise Refused("the package's list of files %s names %r, which is no file of the bundle's own folder" % (kept, n))
    return files


def _package(bundle, kept):
    """({name: digest}, stray): the package's files, and what else <bundle> holds, a folder's name ending in '/'. Where it
    holds nothing else, a file of the package that is gone, or is not the one the set check read, is refused."""
    files = _set_of(kept)
    try:
        here = _bytewise(os.listdir(bundle))
    except OSError as e:
        raise Refused("cannot list " + bundle + ": " + e.__class__.__name__)
    stray = [n + "/" * (os.path.isdir(os.path.join(bundle, n)) and not os.path.islink(os.path.join(bundle, n)))
             for n in here if n not in files]
    if not stray:
        for n, digest in files.items():
            _held_to(n, _digest(os.path.join(bundle, n)), digest, bundle)
    return files, stray


def _held_to(name, got, want, bundle):
    if got != want:
        raise Refused("%r in %s is %s" % (name, bundle, "missing" if got is None else "not the file the set check read"))


def pack(bundle, kept, out):
    """The archive a customer without repository access is sent: the files sets --set wrote down, each under <bundle>'s own
    folder name, and nothing else <bundle> holds. The bytes put in are the ones held to the list. An archive already at
    <out> is never written over: the next free -<n> is taken. Nothing is left behind where a file is refused."""
    files = _set_of(kept)
    out, n = os.path.abspath(out), 1
    top, (stem, ext), path = os.path.basename(os.path.abspath(bundle)), os.path.splitext(out), out
    try:
        fd, part = tempfile.mkstemp(prefix=".", suffix=".part", dir=os.path.dirname(out))
    except OSError as e:
        raise Refused("cannot write beside " + out + ": " + e.__class__.__name__)
    try:
        with os.fdopen(fd, "w+b") as raw:
            with zipfile.ZipFile(raw, "w") as z:
                for name, digest in sorted(files.items()):
                    full = os.path.join(bundle, name)
                    try:
                        with open(full, "rb") as fh:
                            data = None if os.path.islink(full) else fh.read()
                    except OSError:
                        data = None
                    _held_to(name, None if data is None else hashlib.sha256(data).hexdigest(), digest, bundle)
                    info = zipfile.ZipInfo(top + "/" + name, max(time.localtime(os.stat(full).st_mtime)[:6], (1980, 1, 1, 0, 0, 0)))
                    info.external_attr = 0o644 << 16
                    # a picture is compressed already, and deflating it again only takes time
                    info.compress_type = zipfile.ZIP_DEFLATED if name.lower().endswith(DOC_EXT + (".svg", ".bmp")) else zipfile.ZIP_STORED
                    z.writestr(info, data)
            raw.flush()
            os.fsync(raw.fileno())
        os.chmod(part, 0o644)
        while os.path.lexists(path):
            n += 1
            path = "%s-%d%s" % (stem, n, ext)
        os.rename(part, path)  # the archive takes its name whole, so a run cut off leaves none under it
    except BaseException as e:
        os.unlink(part)
        if isinstance(e, OSError):
            raise Refused("cannot write " + path + ": " + e.__class__.__name__)
        raise
    return {"archive": path, "files": len(files)}


def sets(bundle, key, date, manifest, note, unreviewed=(), sources=(), record=None, kept=None):
    prompt_name = "%s-customer-review-prompt-%s.md" % (key, date)
    lines = _read(os.path.join(bundle, prompt_name), prompt_name).split("\n")
    where = regions(lines, prompt_parts(lines))
    listed = [n if n.lower().endswith(DOC_EXT) else n + ".md" for n in manifest_names(_read(os.path.join(bundle, manifest), manifest))]
    stray = _stray(bundle, record, listed)
    out = {"stray": stray, "commands": _move_out(bundle, stray), "relations": [], "mismatch": [], "unreadable": [],
           "ambiguous": []}
    unreviewed = set(unreviewed)
    records = {}
    for part, title, prefix, working, filter_, test in REGIONS:
        source = "%s-%s" % (key, working)
        if source not in records:
            records[source] = _records(bundle, source)
        prefixes = (prefix,) if isinstance(prefix, str) else prefix
        held = [r["id"] for r in records[source] if _idkey(r["id"])[0] in prefixes and test(r, unreviewed)]
        a, b = where[(part, title)]
        _compare(out, 1, "part %d, %s" % (part, title), source, filter_, members(lines[a + 1:b], prefix), held)
    # relation 2: the working directory this run assembled holds no never-sent marker, so a review
    # document is every markdown file but the manifest
    try:
        listing = [n for n in os.listdir(bundle) if n.lower().endswith(DOC_EXT) and n != manifest
                   and os.path.isfile(os.path.join(bundle, n))]
    except OSError as e:
        raise Refused("cannot list the bundle: " + e.__class__.__name__)
    _compare(out, 2, "manifest", "the bundle's listing", "every markdown document but the manifest",
             manifest_documents(_read(os.path.join(bundle, manifest), manifest)), [_stem(n) for n in listing],
             key=str)
    source = "%s-baselines.md" % key
    path = os.path.join(bundle, source)
    pairs = baseline_pairs(_read(path, source)) if os.path.exists(path) else []
    note_text = _read(note, "the delivery note " + os.path.basename(note))
    note_pins(out, note_text, pairs, source)
    # relation 4: the one file to paste and the one to send back, each by its exact name
    flat, back = " ".join(note_text.split()), "%s Customer Review <YYYYMMDD>.md" % key
    named = [prompt_name] if re.search(r"(?<![\w.-])" + re.escape(prompt_name) + r"(?![\w-])", flat) else []
    if re.search(r"(?<![\w.-])" + re.escape(key) + r" Customer Review [^`]{1,40}?\.md(?![\w-])", flat):
        named.append(back)
    _compare(out, 4, "delivery note", prompt_name, "the file to paste and the file to send back", named,
             [prompt_name, back], key=str)
    for path in sources:
        working = os.path.basename(path)
        name = "%s-%s" % (key, working)
        copy = os.path.join(bundle, name)
        _compare(out, 5, name, path, "records, each with its status",
                 _held(working, _read(copy, name)) if os.path.exists(copy) else [], _held(working, _read(path, path)), key=str)
    if kept and not (stray or out["mismatch"] or out["unreadable"] or out["ambiguous"]):
        try:
            with open(kept, "w", encoding="utf-8") as fh:
                json.dump({"files": {n: _digest(os.path.join(bundle, n)) for n in _bytewise(os.listdir(bundle))}}, fh)
        except OSError as e:
            raise Refused("cannot write " + kept + ": " + e.__class__.__name__)
    return out


SETS_DEFAULT_BODIES = {
    6: "### 6.1 Code defects we will repair\n\nNone.\n",
    7: "### 7.3 Open assumptions\n\nNone.\n",
    8: "### 8.1 Positions and assumptions that could still move\n\nNone.\n\n### 8.2 Code defects whose scope is unsettled\n\nNone.\n",
    9: "### 9.1 Open assumptions\n\nNone.\n",
    11: "### 11.1 Code defects we will not repair\n\nNone.\n",
}


def _sets_prompt(bodies=None, sep=".", numbers=range(1, 12)):
    bodies = {**SETS_DEFAULT_BODIES, **(bodies or {})}
    return "# K-1 — customer review prompt\n\n" + "".join(
        "## %d%s Part %d\n\n%s\n" % (n, sep, n, bodies.get(n, "Text.\n")) for n in numbers)


SHA_A = "abcdef1234567890abcdef1234567890abcdef12"
SHA_B = "1234567fedcba0987654321fedcba0987654321f"


def _sets_baselines(pairs):
    """Baselines in workflows-core grounding-format section 4's entry layout."""
    return "# Grounding baselines: K-1\n\n" + "".join(
        "- date: 2026-10-%02d\n  repo: %s\n  commit: %s\n  integrity: clean\n  finding: [CG#%d]\n\n"
        % (i + 1, r, c, i + 1) for i, (r, c) in enumerate(pairs))


def _sets_legacy_baselines(pairs):
    """Baselines in the layout written before section 4 fixed one, a dated heading over '- repo:'."""
    return "# Grounding baselines: K-1\n\n" + "".join(
        "## 2026-10-%02d — %s\n\n- repo: %s\n  commit: %s\n  verification:\n"
        "    - git -C \"<repo>\" rev-parse HEAD → %s\n  result: clean\n\n" % (i + 1, r, r, c, c)
        for i, (r, c) in enumerate(pairs))


def _sets_manifest(names, extra=""):
    return ("# K-1 — bundle manifest\n\nIntro naming `K-1-gone.md` as context not carried.\n\n## Documents\n\n"
            "| File | What it is | For review? |\n|---|---|---|\n"
            + "".join("| `%s` | d | yes |\n" % n for n in names) + extra
            + "\nImage: `K-1-wire.svg`.\n\n## Your files\n\n| Path | In this bundle |\n|---|---|\n"
              "| `source/a.md` | `K-1-a.md` |\n")


def sets_selftest(check):
    def run(files, note="The `app` repository at commit `abcdef1`.\n", **kw):
        kw.setdefault("key", "K-1")
        kw.setdefault("date", "20261029")
        kw.setdefault("manifest", "K-1-manifest.md")
        with tempfile.TemporaryDirectory() as d:
            b = os.path.join(d, "b")
            os.mkdir(b)
            if "K-1-baselines.md" not in files:
                files = dict(files, **{"K-1-baselines.md": _sets_baselines([("app", SHA_A)])})
            if kw["manifest"] not in files:
                files = dict(files, **{kw["manifest"]: _sets_manifest(
                    [n for n in files if n.endswith(".md")])})
            for n, txt in files.items():
                with open(os.path.join(b, n), "w", encoding="utf-8") as fh:
                    fh.write(txt)
            np_ = os.path.join(d, "note.md")
            with open(np_, "w", encoding="utf-8") as fh:
                fh.write(note)
            return sets(b, note=np_, **kw)

    def refused(fn):
        try:
            fn()
        except Refused as e:
            return str(e)
        return None

    pr0 = {"K-1-customer-review-prompt-20261029.md": _sets_prompt()}
    for label, note, missing in (
            ("both names, one wrapped", "Paste `K-1-customer-review-prompt-20261029.md`; send `K-1 Customer\nReview <YYYYMMDD>.md`.\n", []),
            ("the prompt's working name", "Paste customer-review-prompt-20261029.md; send K-1 Customer Review 20261101.md\n",
             ["K-1-customer-review-prompt-20261029.md"]),
            ("no file to send back", "Paste K-1-customer-review-prompt-20261029.md.\n", ["K-1 Customer Review <YYYYMMDD>.md"])):
        got = [x for x in run(pr0, note="The `app` repository at commit `abcdef1`. " + note)["relations"] if x["relation"] == 4]
        check("sets relation 4: the note names the prompt and the returned review by their exact names -- %s" % label,
              len(got) == 1 and got[0]["missing"] == missing and got[0]["verdict"] == ("mismatch" if missing else "pass"))
    with tempfile.TemporaryDirectory() as d:
        led = ("---\nkind: x\n---\n\n| id | text | disposition | defects | evidence |\n|---|---|---|---|---|\n"
               "| [BR#1] | a | covered-here | | |\n| [BR#2] | b | covered-here | | |\n")
        sources = {"decisions.md": "---\nupstreams: []\n---\n\nid: [VD#1]\nstatus: decided\n\nid: [AS#1]\nstatus: withdrawn\n",
                   "coverage-ledger.md": led, "customer-questions.md": "# Q\n\n## Round 1, question 2\n\n## Round 2, question 1\n"}
        for n, txt in sources.items():
            with open(os.path.join(d, n), "w", encoding="utf-8") as fh:
                fh.write(txt)
        kw = {"sources": [os.path.join(d, n) for n in sources]}
        whole = dict(pr0, **{"K-1-" + n: txt.split("---\n\n")[-1] for n, txt in sources.items()})
        r = run(whole, **kw)
        check("sets relation 5: a rendered copy that holds every record of its source passes, its frontmatter aside",
              [(x["where"], x["verdict"]) for x in r["relations"] if x["relation"] == 5]
              == [("K-1-" + n, "pass") for n in sources])
        torn = dict(whole, **{"K-1-decisions.md": "id: [VD#1]\nstatus: superseded\n",
                              "K-1-coverage-ledger.md": whole["K-1-coverage-ledger.md"].replace("| b | covered-here", "| b | rejected: x"),
                              "K-1-customer-questions.md": "# Q\n\n## Round 1, question 2\n"})
        r = run(torn, **kw)
        check("sets relation 5: a record the copy lost, or holds under another status, is a mismatch",
              [(x["missing"], x["extra"]) for x in r["mismatch"] if x["relation"] == 5]
              == [(["[AS#1] withdrawn", "[VD#1] decided"], ["[VD#1] superseded"]), (["[BR#2] covered-here"], ["[BR#2] rejected"]),
                  (["Round 2, question 1"], [])])
        check("sets relation 5: a defect's row is read with its resolution",
              _held("brd-defect-log.md", "| id | class | raised on | names | reason | resolution |\n|---|---|---|---|---|---|\n"
                                         "| [DEF#1] | ambiguity | [BR#1] | | r | resolved-by: K-1/[CD#2] |\n") == ["[DEF#1] resolved-by"])
        del torn["K-1-decisions.md"]
        r = run(torn, **kw)
        check("sets relation 5: a source with no copy in the bundle is a mismatch, every record missing",
              [x["missing"] for x in r["mismatch"] if x["where"] == "K-1-decisions.md"]
              == [["[AS#1] withdrawn", "[VD#1] decided"]])

    with tempfile.TemporaryDirectory() as d:
        b, note, rec = os.path.join(d, "b"), os.path.join(d, "n.md"), os.path.join(d, "r.json")
        os.makedirs(os.path.join(b, "old"))
        put = {"K-1-customer-review-prompt-20261029.md": _sets_prompt(), "K-1-manifest.md": _sets_manifest(
            ["K-1-customer-review-prompt-20261029.md", "K-1-decisions.md"]), "K-1-decisions.md": "", "K-1-a.png": "",
            "K-1-b.png": "", "K-1-decisions.md.bak": "", "K-1-x": "", ".K-1-decisions.md.swp": "", "K-1-y.canvas": ""}
        for n, txt in put.items():
            with open(os.path.join(b, n), "w", encoding="utf-8") as fh:
                fh.write(txt)
        for p, txt in ((note, "x\n"), (rec, json.dumps({"copied": [{"name": "K-1-a.png"}]}))):
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(txt)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            try:
                main(["sets", b, "--key", "K-1", "--date", "20261029", "--manifest", "K-1-manifest.md", "--note", note,
                      "--record", rec])
            except SystemExit:
                pass
        got = json.loads(buf.getvalue() or "{}").get("stray")
        check("sets: whatever the folder holds that is no document and no image the record lists is stray, hidden files "
              "and folders among them (%r)" % (got,),
              got == [".K-1-decisions.md.swp", "K-1-b.png", "K-1-decisions.md.bak", "K-1-x", "K-1-y.canvas", "old/"]
              and len(os.listdir(b)) == 10)

        def call(*more):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                try:
                    main(["sets", b, "--key", "K-1", "--date", "20261029", "--manifest", "K-1-manifest.md", "--note", note,
                          "--record", rec, *more])
                except SystemExit:
                    pass
            return json.loads(buf.getvalue() or "{}")

        kept = os.path.join(d, "set.json")
        with open(note, "w", encoding="utf-8") as fh:
            fh.write("Paste K-1-customer-review-prompt-20261029.md; send K-1 Customer Review <YYYYMMDD>.md\n")
        odd = "K-1-it's $(touch PWN).bak"
        open(os.path.join(b, odd), "w").close()
        got = call("--set", kept)
        check("sets --set: nothing is written while a stray file is there", odd in got.get("stray", []) and not os.path.exists(kept))
        for line in got.get("commands", []):
            subprocess.run(["sh", "-c", line], cwd=d, check=False, capture_output=True)
        left, aside = sorted(os.listdir(b)), sorted(n for n in os.listdir(d) if n.startswith("b-"))
        check("sets: the commands it gives move every stray entry beside the folder, whatever its name (%r)" % (aside,),
              left == ["K-1-a.png", "K-1-customer-review-prompt-20261029.md", "K-1-decisions.md", "K-1-manifest.md"]
              and len(aside) == 1 and odd in os.listdir(os.path.join(d, aside[0])) and "PWN" not in os.listdir(d))
        open(os.path.join(b, "x"), "w").close()
        check("sets: a second time, the folder they name is a new one, so nothing is written over",
              aside and not any(aside[0] + "'" in c or aside[0] + "/" in c or c.endswith(aside[0]) for c in call().get("commands", [aside[0]])))
        os.unlink(os.path.join(b, "x"))
        open(os.path.join(b, "K-1-decisions.markdown"), "w").close()
        check("sets: a second document of one name is stray, and the one the manifest names is not",
              call().get("stray") == ["K-1-decisions.markdown"])
        os.unlink(os.path.join(b, "K-1-decisions.markdown"))
        got = call("--set", kept)
        try:
            with open(kept, encoding="utf-8") as fh:
                files = json.load(fh)["files"]
        except (OSError, KeyError, ValueError):
            files = {}
        check("sets --set: the package's files are written down, each with what it holds, once every relation passes (%r)"
              % (got.get("mismatch"),), sorted(files) == left and all(re.fullmatch("[0-9a-f]{64}", h) for h in files.values()))

    lines = _sets_prompt().split("\n")
    parts = prompt_parts(lines)
    check("sets: '## N.' headings locate parts 1 to 11", sorted(parts) == list(range(1, 12)))
    check("sets: '## N ·' headings locate them too",
          sorted(prompt_parts(_sets_prompt(sep=" ·").split("\n"))) == list(range(1, 12)))
    check("sets: a prompt missing part 8 is refused",
          refused(lambda: prompt_parts(_sets_prompt(numbers=[n for n in range(1, 12) if n != 8]).split("\n"))))
    check("sets: a prompt repeating part 7 is refused",
          refused(lambda: prompt_parts(_sets_prompt(numbers=[1, 2, 3, 4, 5, 6, 7, 7, 8, 9, 10, 11]).split("\n"))))
    l10 = _sets_prompt({10: "### 10.3 The twelve sections\n\nx\n"}).split("\n")
    p10 = prompt_parts(l10)
    at = l10.index("### 10.3 The twelve sections")
    check("sets: a schema heading stays inside part 10", p10[10][0] < at < p10[10][1])
    msg = refused(lambda: run({"K-1-manifest.md": "x\n"}))
    check("sets: an absent prompt is refused, by its name",
          bool(msg) and "K-1-customer-review-prompt-20261029.md" in msg)
    def rec(rid, **fields):
        return "id: %s\n" % rid + "".join("%s: %s\n" % (k, v) for k, v in fields.items()) + "\n"

    def r1(r, part, title):
        return next(x for x in r["relations"] if x["relation"] == 1 and x["where"] == "part %d, %s" % (part, title))

    reg = "# Decision register: K-1\n\n" + rec("[AS#1]", statement="a", status="open") \
        + rec("[AS#2]", statement="b", status="open") + rec("[AS#3]", statement="c", status="withdrawn") \
        + rec("[VD#7]", statement="d", conditional_on="P-2/[CD#3]", status="decided") \
        + rec("[VD#8]", statement="e", conditional_on="P-3/[CD#1]", status="decided") \
        + rec("[VD#9]", statement="f", conditional_on="P-2/[CD#4]", status="superseded") \
        + rec("[VD#11]", statement="g", status="decided") \
        + "id: [AS#4]\nstatement: h\nargumentation: |\n  quoted\n  status: open\nstatus: withdrawn\n\n"
    cdl = rec("[CDF#1]", statement="x", disposition="in-scope") + rec("[CDF#2]", statement="y", disposition="conditional",
                                                                       blocked_on="P-2/[CD#3]") \
        + rec("[CDF#3]", statement="z", disposition="out-of-scope") + rec("[CDF#4]", statement="w", disposition="withdrawn")
    good = {6: "### 6.1 Code defects we will repair\n\n- **[CDF#1]** — x\n",
            7: "### 7.1 Questions held for you\n\n- **Re-puts:** [AS#3]\n\n### 7.3 Open assumptions\n\n"
               "- **[AS#1]** — a, unlike [AS#3]\n- **[AS#2]** — b\n",
            8: "### 8.1 Positions and assumptions that could still move\n\n| Record | Depends on |\n|---|---|\n"
               "| `[VD#7]` — d, as [VD#11] decided | P-2 [CD#3] |\n\n"
               "### 8.2 Code defects whose scope is unsettled\n\n#### [CDF#2]\n\ny\n",
            9: "### 9.1 Open assumptions\n\n- **[AS#1]**–**[AS#2]**: both open\n\n#### [SR#3]\n\nattacks [AS#3]\n",
            11: "### 11.1 Code defects we will not repair\n\n1. [CDF#3] — z\n"}
    base = {"K-1-decisions.md": reg, "K-1-code-defect-log.md": cdl}
    r = run(dict(base, **{"K-1-customer-review-prompt-20261029.md": _sets_prompt(good)}), unreviewed=["P-2"])
    check("sets relation 1: six faithful enumerations pass — openers, a range, mentions and Re-puts read right",
          [x["verdict"] for x in r["relations"] if x["relation"] == 1] == ["pass"] * 6
          and r1(r, 9, "Open assumptions")["named"] == ["[AS#1]", "[AS#2]"])
    check("sets relation 1: a conditional_on a reviewed prerequisite, or a superseded one, is not in part 8's set",
          r1(r, 8, "Positions and assumptions that could still move")["held"] == ["[VD#7]"])
    check("sets relation 1: a status inside an argumentation scalar is not the record's",
          "[AS#4]" not in r1(r, 7, "Open assumptions")["held"])
    creg = "# Decision register: K-1\n\n" + rec("[AS#5]", statement="a", conditional_on="P-2/[CD#3]", status="open") \
        + rec("[AS#6]", statement="b", conditional_on="P-2/[CD#4]", status="withdrawn") \
        + rec("[VD#7]", statement="c", conditional_on="P-2/[CD#3]", status="decided") \
        + rec("[AS#8]", statement="d", conditional_on="P-3/[CD#1]", status="open")
    cond = {7: "### 7.3 Open assumptions\n\n- [AS#5] — a\n- [AS#8] — d\n",
            8: "### 8.1 Positions and assumptions that could still move\n\n- [VD#7] — c\n- [AS#5] — a\n\n"
               "### 8.2 Code defects whose scope is unsettled\n\nNone.\n",
            9: "### 9.1 Open assumptions\n\n- [AS#5] — a\n- [AS#8] — d\n"}
    r = run({"K-1-decisions.md": creg, "K-1-customer-review-prompt-20261029.md": _sets_prompt(cond)}, unreviewed=["P-2"])
    check("sets relation 1: part 8 holds every open assumption resting on an unreviewed prerequisite, beside the positions",
          r1(r, 8, "Positions and assumptions that could still move")["held"] == ["[AS#5]", "[VD#7]"]
          and r1(r, 8, "Positions and assumptions that could still move")["verdict"] == "pass")
    cond[8] = "### 8.1 Positions and assumptions that could still move\n\n- [VD#7] — c\n\n" \
              "### 8.2 Code defects whose scope is unsettled\n\nNone.\n"
    r = run({"K-1-decisions.md": creg, "K-1-customer-review-prompt-20261029.md": _sets_prompt(cond)}, unreviewed=["P-2"])
    check("sets relation 1: a conditional assumption part 8 leaves out is missing",
          r1(r, 8, "Positions and assumptions that could still move")["missing"] == ["[AS#5]"])
    cond[8] = "### 8.1 Positions and assumptions that could still move\n\n- [AS#5]–[VD#7] — both\n\n" \
              "### 8.2 Code defects whose scope is unsettled\n\nNone.\n"
    r = run({"K-1-decisions.md": creg, "K-1-customer-review-prompt-20261029.md": _sets_prompt(cond)}, unreviewed=["P-2"])
    check("sets relation 1: a range whose ends carry different prefixes names its opener alone",
          r1(r, 8, "Positions and assumptions that could still move")["named"] == ["[AS#5]"])
    dreg = "# Decision register: K-1\n\n" + rec("[CD#2]", statement="e", conditional_on="P-2/[VD#3]", status="decided") \
        + rec("[CD#4]", statement="f", conditional_on="P-2/[VD#3]", status="superseded") \
        + rec("[CD#5]", statement="g", conditional_on="P-3/[VD#1]", status="open") \
        + rec("[CD#6]", statement="h", conditional_on="P-2/[VD#4]", status="reopened") \
        + rec("[VD#7]", statement="c", conditional_on="P-2/[VD#3]", status="decided") \
        + rec("[CD#8]", statement="i", conditional_on="P-2/[VD#4]", status="open")
    dcond = {8: "### 8.1 Positions and assumptions that could still move\n\n- [CD#2] — e\n- [CD#6] — h\n- [VD#7] — c\n"
                "- [CD#8] — i\n\n"
                "### 8.2 Code defects whose scope is unsettled\n\nNone.\n"}
    r = run({"K-1-decisions.md": dreg, "K-1-customer-review-prompt-20261029.md": _sets_prompt(dcond)}, unreviewed=["P-2"])
    check("sets relation 1: part 8 holds every live customer decision resting on an unreviewed prerequisite, an open one included",
          r1(r, 8, "Positions and assumptions that could still move")["held"] == ["[CD#2]", "[CD#6]", "[CD#8]", "[VD#7]"]
          and r1(r, 8, "Positions and assumptions that could still move")["verdict"] == "pass")
    dcond[8] = "### 8.1 Positions and assumptions that could still move\n\n- [VD#7] — c\n\n" \
               "### 8.2 Code defects whose scope is unsettled\n\nNone.\n"
    r = run({"K-1-decisions.md": dreg, "K-1-customer-review-prompt-20261029.md": _sets_prompt(dcond)}, unreviewed=["P-2"])
    check("sets relation 1: a conditional customer decision part 8 leaves out is missing",
          r1(r, 8, "Positions and assumptions that could still move")["missing"] == ["[CD#2]", "[CD#6]", "[CD#8]"])
    r = run(dict(base, **{"K-1-customer-review-prompt-20261029.md": _sets_prompt()}), unreviewed=["P-2"])
    check("sets relation 1: sources with members under 'None' bodies are mismatches, by id",
          r1(r, 7, "Open assumptions")["missing"] == ["[AS#1]", "[AS#2]"] and r["mismatch"]
          and r1(r, 11, "Code defects we will not repair")["verdict"] == "mismatch")
    r = run({"K-1-customer-review-prompt-20261029.md": _sets_prompt()})
    check("sets relation 1: both sides empty is the ordinary pass",
          [x["verdict"] for x in r["relations"] if x["relation"] == 1] == ["pass"] * 6)
    inv = dict(good)
    inv[7] = "### 7.3 Open assumptions\n\n- [AS#1] — a\n- [AS#2] — b\n- [AS#5] — invented\n"
    inv[9] = "### 9.1 Open assumptions\n\n- [AS#1]–[AS#4] — four\n"
    r = run(dict(base, **{"K-1-customer-review-prompt-20261029.md": _sets_prompt(inv)}), unreviewed=["P-2"])
    check("sets relation 1: an invention is extra; a range expands to every id it spans",
          r1(r, 7, "Open assumptions")["extra"] == ["[AS#5]"]
          and r1(r, 9, "Open assumptions")["extra"] == ["[AS#3]", "[AS#4]"])
    r = run({"K-1-customer-review-prompt-20261029.md": _sets_prompt(
        {6: "### 6.1 Code defects we will repair\n\n- [CDF#2] — y\n"})})
    check("sets relation 1: a restatement over an absent source is unreadable, not a mismatch",
          r1(r, 6, "Code defects we will repair")["verdict"] == "unreadable" and r["unreadable"])
    msg = refused(lambda: run({"K-1-customer-review-prompt-20261029.md": _sets_prompt({9: "Nothing.\n"})}))
    check("sets relation 1: a missing sub-heading is refused, by part and title",
          bool(msg) and "part 9" in msg and "Open assumptions" in msg)
    def r2(r):
        return next(x for x in r["relations"] if x["relation"] == 2)

    pr = {"K-1-customer-review-prompt-20261029.md": _sets_prompt()}
    docs = ["K-1-customer-review-prompt-20261029.md", "K-1-decisions.md", "K-1-a.md", "K-1-baselines.md"]
    files = dict(pr, **{"K-1-decisions.md": "# Decision register: K-1\n", "K-1-a.md": "x\n", "K-1-wire.svg": "<svg/>",
                        "K-1-baselines.md": _sets_baselines([("app", SHA_A)])})
    r = run(dict(files, **{"K-1-manifest.md": _sets_manifest(docs)}))
    check("sets relation 2: the real manifest's shape passes — its own absence, an image line, the map table",
          r2(r)["verdict"] == "pass" and len(r2(r)["named"]) == 4)
    r = run(dict(files, **{"K-1-manifest.md": _sets_manifest(
        ["K-1-customer-review-prompt-20261029", "K-1-decisions", "K-1-a.md", "K-1-baselines"],
        "| `K-1-wire.svg` | i | yes |\n")}))
    check("sets relation 2: the extension either way matches, and an image row is out of scope",
          r2(r)["verdict"] == "pass")
    r = run(dict(files, **{"K-1-manifest.md": _sets_manifest(
        ["K-1-customer-review-prompt-20261029.md", "K-1-a.md", "K-1-baselines.md", "K-1-ghost.md"])}))
    check("sets relation 2: a document with no row is missing, a row with no document is extra",
          r2(r)["missing"] == ["K-1-decisions"] and r2(r)["extra"] == ["K-1-ghost"] and r2(r) in r["mismatch"])
    msg = refused(lambda: run(dict(files, **{"K-1-manifest.md": "# K-1 — bundle manifest\n\n- `K-1-a.md`\n"})))
    check("sets relation 2: a manifest with no Documents table is refused", bool(msg) and "Documents" in msg)
    def r3(r):
        return next(x for x in r["relations"] if x["relation"] == 3)

    two = {"K-1-baselines.md": _sets_baselines([("app", SHA_A), ("lib", SHA_B), ("app", SHA_A)])}
    wrapped = ("Pull `bundle-20261012/` today, 20261012, as defaced copies are\nnot ours. The `app` repository at commit\n"
               "`abcdef1` and the `lib` repository at commit `1234567`.\n")
    r = run(dict(pr, **two), note=wrapped)
    check("sets relation 3: a wrapped clause, an abbreviation, a commit recorded twice and an all-digit pin pass; "
          "a path, a date and a hex-letter word are no pin",
          r3(r)["verdict"] == "pass" and r["ambiguous"] == [] and len(r3(r)["named"]) == 2)
    r = run(dict(pr, **two), note="The `app` repository at commit `1234567` and the `lib` repository at commit `abcdef1`.\n")
    check("sets relation 3: a swapped pair is a mismatch", r3(r)["verdict"] == "mismatch" and len(r3(r)["extra"]) == 2)
    r = run(dict(pr, **two), note="The `app` repository at commit `abcdef1` and the `web` repository at commit `abcdef1`.\n")
    check("sets relation 3: a repository the baselines lack is extra, and one the note omits is missing",
          r3(r)["verdict"] == "mismatch" and [m.split()[0] for m in r3(r)["missing"]] == ["lib"]
          and [m.split()[0] for m in r3(r)["extra"]] == ["web"])
    amb = {"K-1-baselines.md": _sets_baselines([("app", SHA_A), ("app", "abcdef1999999999999999999999999999999999")])}
    r = run(dict(pr, **amb), note="The `app` repository at commit `abcdef1`.\n")
    check("sets relation 3: an abbreviation prefixing two different commits is ambiguous",
          [a["token"] for a in r["ambiguous"]] == ["abcdef1"])
    r = run(dict(pr, **{"K-1-baselines.md": "# Grounding baselines: K-1\n"}),
            note="The `app` repository at commit `abcdef1`.\n")
    check("sets relation 3: pins over a baselines file that yields none are unreadable", r3(r)["verdict"] == "unreadable")
    r = run(dict(pr, **{"K-1-baselines.md": "# Grounding baselines: K-1\n"}), note="No code was read.\n")
    check("sets relation 3: no pin and no baseline is the ordinary pass", r3(r)["verdict"] == "pass")
    r = run(dict(pr, **two), note="The `app` repository at commit `abcdef1`, the `lib` repository at commit "
                                 "`1234567`; also 9999999.\n")
    check("sets relation 3: a commit word outside a clause that prefixes no baseline is extra",
          r3(r)["extra"] == ["9999999"])
    r = run(dict(pr, **{"K-1-baselines.md": _sets_legacy_baselines([("app", SHA_A), ("lib", SHA_B)])}), note=wrapped)
    check("sets relation 3: baselines written before section 4's layout are read too", r3(r)["verdict"] == "pass")
    check("sets relation 3: an entry with no repo takes no other entry's",
          baseline_pairs("- date: 2026-10-01\n  repo: app\n  commit: %s\n\n- date: 2026-10-02\n  commit: %s\n"
                         % (SHA_A, SHA_B)) == [("app", SHA_A)])
    check("tokens: a TIFF anchor is still an image row", _image_anchor("source/scan.tiff › Figure 2"))
    mk = dict(files, **{"K-1-brief.markdown": "x\n"})
    r = run(dict(mk, **{"K-1-manifest.md": _sets_manifest(docs + ["K-1-brief.markdown"])}))
    check("sets relation 2: a bundled .markdown document matches its row", r2(r)["verdict"] == "pass")
    split = _sets_manifest(docs[:2]).replace(
        "\nImage:", "\nCopied in, not for re-review:\n\n| File | What it is | For review? |\n|---|---|---|\n"
                    + "".join("| `%s` | d | no |\n" % n for n in docs[2:]) + "\nImage:")
    r = run(dict(files, **{"K-1-manifest.md": split}))
    check("sets relation 2: every table under Documents is read, prose between them", r2(r)["verdict"] == "pass")
    nest = dict(good)
    nest[7] = ("### 7.1 Questions held for you\n\n- [AS#3] is re-put by round 1, question 2\n\n"
               "### 7.3 Open assumptions\n\n- **[AS#1]** — a\n  - [AS#3] was its predecessor\n- **[AS#2]** — b\n")
    nest[9] = ("### 9.1 Open assumptions\n\n- **[AS#1]** — a\n- **[AS#2]** — b\n\n"
               "### 9.2 Where our own review found us weakest\n\n- [AS#3] is attacked here\n")
    r = run(dict(base, **{"K-1-customer-review-prompt-20261029.md": _sets_prompt(nest)}), unreviewed=["P-2"])
    check("sets relation 1: an id opening an item outside the sub-heading, or a nested one, is no member",
          r1(r, 7, "Open assumptions")["verdict"] == "pass")
    check("sets relation 1: a list ends at the next sub-heading of its level",
          r1(r, 9, "Open assumptions")["verdict"] == "pass")
    sc = base["K-1-decisions.md"] + ("id: [VD#12]\nstatement: q\nargumentation: |\n  as if\n"
                                     "  conditional_on: P-2/[CD#3]\nstatus: decided\n\n")
    r = run(dict(base, **{"K-1-decisions.md": sc, "K-1-customer-review-prompt-20261029.md": _sets_prompt(good)}),
            unreviewed=["P-2"])
    check("sets relation 1: a field inside an argumentation scalar is not the record's",
          r1(r, 8, "Positions and assumptions that could still move")["held"] == ["[VD#7]"])
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "K-1-customer-review-prompt-20261029.md"), "w", encoding="utf-8") as fh:
            fh.write(_sets_prompt())
        with open(os.path.join(d, "K-1-manifest.md"), "w", encoding="utf-8") as fh:
            fh.write("## Documents\n\n| File | What | For review? |\n|---|---|---|\n"
                     "| `K-1-customer-review-prompt-20261029.md` | p | yes |\n")
        with open(os.path.join(d, "note.md"), "w", encoding="utf-8") as fh:
            fh.write("x\n")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["sets", d, "--key", "K-1", "--date", "20261029", "--manifest", "K-1-manifest.md",
                         "--note", os.path.join(d, "note.md")])
    check("sets: the command line prints one line of JSON and exits 0",
          code == 0 and buf.getvalue().count("\n") == 1 and "relations" in json.loads(buf.getvalue()))


# ---------------------------------------------------------------------------------------------------
# place and declare: the bundle's copies, read from the tree and copied here, never in a shell
# ---------------------------------------------------------------------------------------------------

# A name the customer or a designer gave a file is read back from the tree and holds spaces as a rule, so no class can
# be its test; it is held only to being a printable value -- UTF-8, holding no control character (category Cc), no
# U+2028 or U+2029 and no bidirectional control -- so that it can neither break the line a manifest or a report writes
# it on nor show as another, and it never reaches a shell: this script lists, names and copies itself.
BIDI = set("\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
PLAN_KEYS = ("captured_images", "frames", "prereq_aux", "prereq_captured")
KEY_RE = re.compile(KEY_TOKEN + r"\Z")


def printable(name):
    """A printable value: UTF-8 (a name os.listdir decoded with surrogates is not), no Cc, no U+2028 or U+2029, no
    bidirectional control."""
    try:
        name.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return not any(unicodedata.category(c) == "Cc" or c in "\u2028\u2029" or c in BIDI for c in name)


def _bytewise(names):
    return sorted(names, key=lambda n: os.fsencode(n))


def _readable(path):
    """Whether <path> opens for reading as a regular file, opened without blocking so a FIFO never hangs the read."""
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0))
    except OSError:
        return False
    try:
        return stat.S_ISREG(os.fstat(fd).st_mode)
    finally:
        os.close(fd)


def _entries(full):
    """{kind: [names]} for the entries of folder <full>, each kind in byte-wise order -- file, folder, link, other --
    as workflows-core:addressing section 2's checkout listings count a folder's files and its folders (find -type f,
    -type d), links and anything else counted the same way; None where the folder cannot be listed or an entry in it
    cannot be read (a folder that can be listed and not entered), which is never an empty folder."""
    try:
        names = os.listdir(full)
    except OSError:
        return None
    kinds = {"file": [], "folder": [], "link": [], "other": []}
    for name in names:
        try:
            mode = os.lstat(os.path.join(full, name)).st_mode
        except OSError:
            return None
        kind = ("link" if stat.S_ISLNK(mode) else "folder" if stat.S_ISDIR(mode) else
                "file" if stat.S_ISREG(mode) else "other")
        kinds[kind].append(name)
    return {k: _bytewise(v) for k, v in kinds.items()}


def _captured(brd):
    """(files, refused): every regular file under <brd>/source and <brd>/source-external, as its path relative to
    <brd>, walked with a stack and following no symbolic link -- <brd> itself, source and source-external included.
    Each refused entry is named by position, never by name -- its folder's path relative to <brd>, its kind and its
    place, from 1, among that folder's entries of its kind in byte-wise order (workflows-core:addressing section 2's
    *A file refused by its name*): a name that is not a printable value (section 3), a symbolic link, an entry that is
    neither a file nor a folder, and a file that cannot be read; a folder that cannot be listed or entered is refused
    whole, with no position, and never read as an empty one. A missing source-external is no capture; a missing
    source, or a brd/ that is a symbolic link, is refused (exit 2)."""
    if os.path.islink(brd):
        raise Refused(brd + " is a symbolic link, which is never followed")
    if not os.path.isdir(os.path.join(brd, "source")) or os.path.islink(os.path.join(brd, "source")):
        raise Refused("no brd/source/ folder to read the capture from under " + os.path.dirname(brd))
    files, refused = [], []
    stack = [rel for rel in ("source-external", "source") if os.path.lexists(os.path.join(brd, rel))]
    while stack:
        rel = stack.pop()
        full = os.path.join(brd, rel)
        if os.path.islink(full):
            refused.append({"folder": rel, "kind": "link", "position": None, "reason": "link"})
            continue
        kinds = _entries(full)
        if kinds is None:
            refused.append({"folder": rel, "kind": "folder", "position": None, "reason": "unreadable"})
            continue
        for n, name in enumerate(kinds["link"], 1):
            refused.append({"folder": rel, "kind": "link", "position": n, "reason": "link"})
        for n, name in enumerate(kinds["other"], 1):
            refused.append({"folder": rel, "kind": "other", "position": n, "reason": "kind"})
        subs = []
        for n, name in enumerate(kinds["folder"], 1):
            if printable(name):
                subs.append(rel + "/" + name)
            else:
                refused.append({"folder": rel, "kind": "folder", "position": n, "reason": "name"})
        for n, name in enumerate(kinds["file"], 1):
            if not printable(name):
                refused.append({"folder": rel, "kind": "file", "position": n, "reason": "name"})
            elif not _readable(os.path.join(full, name)):
                refused.append({"folder": rel, "kind": "file", "position": n, "reason": "unreadable"})
            else:
                files.append(rel + "/" + name)
        stack.extend(reversed(subs))
    return _bytewise(files), refused


def _inside(root, rel, what):
    """The path <rel> names under <root>, held there: relative, no empty, '.' or '..' segment, every segment a
    printable value, no segment a symbolic link, and a regular file at its end. Anything else is refused (exit 2)."""
    parts = rel.split("/")
    if not rel or rel.startswith("/") or any(p in ("", ".", "..") for p in parts) or not all(printable(p) for p in parts):
        raise Refused("the plan's %s entry %r is not a plain path below its folder" % (what, rel))
    path = root
    for part in parts:
        path = os.path.join(path, part)
        if os.path.islink(path):
            raise Refused("the plan's %s entry %r passes through a symbolic link" % (what, rel))
    if not os.path.isfile(path):
        raise Refused("the plan's %s entry %r names no file" % (what, rel))
    if not _readable(path):
        raise Refused("the plan's %s entry %r names a file that cannot be read" % (what, rel))
    return path


def _read_plan(plan):
    if plan is None:
        return {}
    try:
        with open(plan, encoding="utf-8") as fh:
            got = json.load(fh)
    except (OSError, UnicodeDecodeError, ValueError) as e:
        raise Refused("cannot read the plan " + plan + ": " + e.__class__.__name__)
    if not isinstance(got, dict) or any(k not in PLAN_KEYS for k in got):
        raise Refused("the plan is a JSON object whose keys are among " + ", ".join(PLAN_KEYS))
    for k in ("captured_images", "frames"):
        if not isinstance(got.get(k, []), list) or not all(isinstance(x, str) for x in got.get(k, [])):
            raise Refused("the plan's %s is a list of paths" % k)
        seen = set()
        for x in got.get(k, []):
            if x in seen:
                raise Refused("the plan's %s names %r twice" % (k, x))
            seen.add(x)
    for k in ("prereq_aux", "prereq_captured"):
        if not isinstance(got.get(k, {}), dict):
            raise Refused("the plan's %s is an object keyed by a prerequisite's key" % k)
    for k, v in got.get("prereq_aux", {}).items():
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v) or len(set(v)) != len(v):
            raise Refused("the plan's prereq_aux for %s is a list of names, each once" % k)
    for k, v in got.get("prereq_captured", {}).items():
        if not isinstance(v, list) or not all(isinstance(e, dict) and isinstance(e.get("path"), str)
                                              and isinstance(e.get("name"), str) for e in v):
            raise Refused("the plan's prereq_captured for %s is a list of {\"path\", \"name\"} objects" % k)
    return got


def _fold(name):
    """A name as a filesystem that folds case and Unicode normalisation -- macOS's, by default, and Windows' -- opens
    it: two names equal here are one file once the bundle is unpacked there, so rule 1 counts them as coinciding."""
    return unicodedata.normalize("NFC", name).casefold()


def _head(path):
    try:
        with open(path, "rb") as fh:
            return fh.read(1024)
    except OSError as e:
        raise Refused("cannot read " + path + ": " + e.__class__.__name__)


def _lfs_oid(data):
    """The SHA-256 a git-lfs pointer names, where <data> is one: the short text git holds, and a clone that never fetched
    the file shows, in the file's place."""
    m = re.match(re.escape(LFS_LINE) + rb"\r?\n(?:.*\n)*?oid sha256:([0-9a-f]{64})\r?\n", data[:1024])
    return m.group(1).decode() if m else None


SYSTEM_FILES = (".ds_store", ".localized", "thumbs.db", "desktop.ini", ".gitattributes", ".gitignore", ".gitkeep")


def _system_file(name):
    """A file an operating system or git leaves in a folder and no customer sent: SYSTEM_FILES, and macOS's ._ copies of
    whatever they stand beside. Any other hidden name can be the customer's, and is captured like the rest."""
    return name.startswith("._") or name.lower() in SYSTEM_FILES


def _suffixed(name):
    stem, ext = os.path.splitext(name)
    return stem + "-2" + ext


def bundle_names(key, own, fixed):
    """Rule 1's names (commands/brd-package.md, Assemble the bundle): own is [(path, folders, basename, image)] --
    the file's path, its folder names from the nearest up, and whether it is an image; fixed is every name the bundle
    carries that is never renamed, a document this run renders and a prerequisite's file. Each own file is
    <key>-<basename>; images sharing a basename each take, between the key and the basename, the shortest run of their
    own trailing folder names that tells them apart, joined by '-'; then, while two names coincide, or one coincides
    with a fixed name, the one whose path sorts later byte-wise -- every own one, against a fixed name -- takes -2
    before its extension. Returns {path: name}."""
    names = {p: key + "-" + b for p, _, b, _ in own}
    by_base = {}
    for p, folders, b, image in own:
        if image:
            by_base.setdefault(b, []).append((p, folders))
    for b, group in by_base.items():
        if len(group) < 2:
            continue
        for p, folders in group:
            others = [f for q, f in group if q != p]
            run = folders
            for k in range(1, len(folders) + 1):
                if all(list(reversed(folders[:k])) != list(reversed(f[:k])) for f in others):
                    run = folders[:k]
                    break
            names[p] = key + "-" + "-".join(reversed(run)) + "-" + b
    order = sorted(names, key=os.fsencode)
    folded = {_fold(n) for n in fixed}
    while True:
        holders = {}
        for p in order:
            holders.setdefault(_fold(names[p]), []).append(p)
        moved = False
        for name, ps in holders.items():
            losers = ps if name in folded else ps[1:]
            for p in losers:
                names[p] = _suffixed(names[p])
                moved = True
        if not moved:
            return names


def place(bundle, key, source_dir, brd_dir, plan=None, prereqs=(), reserve=(), dry_run=False):
    """The bundle's byte-for-byte copies, named by rule 1 and copied by this script: every markdown file and every
    image the plan takes from <source_dir>/brd/source and source-external, each frame the plan names under <brd_dir>,
    and each prerequisite's own files save the prompt and manifest the plan names for it. Everything is decided before
    anything is copied, and nothing is copied where anything is refused or with <dry_run>; the working directory must
    be empty. Returns the record tokens and citations read through --record."""
    if not KEY_RE.match(key):
        raise Refused("--key is no key: " + key)
    got = _read_plan(plan)
    brd = os.path.join(os.path.abspath(source_dir), "brd")  # absolute, so rule 1 compares paths in one tree
    brd_dir = os.path.abspath(brd_dir)
    files, refused = _captured(brd)
    system = [f for f in files if _system_file(f.rpartition("/")[2])]
    files = [f for f in files if f not in system]
    images = {f for f in files if f.lower().endswith(IMAGE_EXT)}
    taken = []
    for n, rel in enumerate(got.get("captured_images", []), 1):
        if rel not in images:
            raise Refused("the plan's captured_images entry %d, %r, names no captured image" % (n, rel))
        taken.append(rel)
    out = {"copied": [], "captured_not_bundled": [], "captured_unselected": [], "prereq_other": [],
           "prereq_left_out": [], "prereq_aux": [],
           "refused": refused, "captured": [], "captured_paths": list(files), "source_basenames": [],
           "system_files": system}
    own = []
    for rel in files:
        parts = rel.split("/")
        if rel.lower().endswith(DOC_EXT):
            own.append((os.path.join(brd, rel), list(reversed(parts[:-1])), parts[-1], False, "captured", rel))
            if parts[-1] not in out["source_basenames"]:
                out["source_basenames"].append(parts[-1])
        elif rel in images:
            if rel in taken:
                own.append((os.path.join(brd, rel), list(reversed(parts[:-1])), parts[-1], True, "captured", rel))
            else:
                out["captured_unselected"].append(rel)
        else:
            out["captured_not_bundled"].append(rel)
    for rel in got.get("frames", []):
        if rel.split("/", 1)[0] == "brd" or not rel.lower().endswith(IMAGE_EXT):
            raise Refused("the plan's frames entry %r is not an image outside brd/" % rel)
        parts = rel.split("/")
        own.append((_inside(brd_dir, rel, "frames"), list(reversed(parts[:-1])), parts[-1], True, "frame", rel))
    aux_plan, cap_plan = got.get("prereq_aux", {}), got.get("prereq_captured", {})
    pre_copies, pre_captured = [], []
    keys = []
    for v in prereqs:
        pk, sep, d = v.partition("=")
        if not sep or not KEY_RE.match(pk) or not d:
            raise Refused("--prereq takes KEY=DIR, not " + v)
        _own_key(key, [pk], "--prereq")
        keys.append(pk)
        aux = aux_plan.get(pk)
        if not isinstance(aux, list) or not all(isinstance(x, str) for x in aux):
            raise Refused("the plan names no prompt and manifest for %s (prereq_aux)" % pk)
        kinds = None if os.path.islink(d) else _entries(d)
        if kinds is None:
            raise Refused("cannot list %s's bundle %s, or it is a symbolic link" % (pk, d))
        mine = []
        for kind in ("link", "folder", "other"):
            for n, name in enumerate(kinds[kind], 1):
                refused.append({"folder": pk, "kind": kind, "position": n, "reason": "link" if kind == "link" else "kind"})
        for n, name in enumerate(kinds["file"], 1):
            path = os.path.join(d, name)
            if not printable(name):
                refused.append({"folder": pk, "kind": "file", "position": n, "reason": "name"})
            elif not _readable(path):
                refused.append({"folder": pk, "kind": "file", "position": n, "reason": "unreadable"})
            elif not name.startswith(pk + "-"):
                out["prereq_other"].append({"key": pk, "name": name})
            elif name in aux:
                out["prereq_aux"].append(name)
            elif not name.lower().endswith(DOC_EXT + IMAGE_EXT):
                out["prereq_left_out"].append({"key": pk, "name": name})
            else:
                mine.append(name)
                pre_copies.append((path, pk, name))
        for name in aux:
            if name not in out["prereq_aux"]:
                raise Refused("the plan's prereq_aux for %s names %r, which its bundle does not hold" % (pk, name))
        for entry in cap_plan.get(pk, []):
            if not (isinstance(entry, dict) and isinstance(entry.get("path"), str)
                    and isinstance(entry.get("name"), str) and entry["name"] in mine and printable(entry["path"])):
                raise Refused("the plan's prereq_captured for %s holds an entry naming none of its copied files" % pk)
            pre_captured.append(entry["name"])
            out["captured_paths"].append(entry["path"])
    for field, named in (("prereq_aux", aux_plan), ("prereq_captured", cap_plan)):
        for pk in named:
            if pk not in keys:
                raise Refused("the plan's %s names %s, which no --prereq names" % (field, pk))
    copies = [(path, rel) for path, _, _, _, _, rel in own] + [(path, name) for path, _, name in pre_copies]
    out["pointers"] = [rel for path, rel in copies if _lfs_oid(_head(path))]
    fixed = set(reserve) | {name for _, _, name in pre_copies}
    names = bundle_names(key, [(p, f, b, img) for p, f, b, img, _, _ in own], fixed)
    own_captured = []
    for path, folders, base, image, kind, rel in own:
        name = names[path]
        out["copied"].append({"name": name, "kind": kind, "path": rel, "prerequisite": None,
                              "map": kind == "captured" or name != key + "-" + base})
        own_captured.append(name)  # a frame is the customer's own file too, copied byte for byte
    out["captured"] = own_captured + pre_captured
    for path, pk, name in pre_copies:
        out["copied"].append({"name": name, "kind": "prerequisite", "path": name, "prerequisite": pk, "map": False})
    if refused or out["pointers"]:
        out["copied"], out["captured"] = [], []
        return out
    if dry_run:
        return out
    try:
        if os.listdir(bundle):
            raise Refused("the working directory " + bundle + " already holds a file; place runs first, on an empty one")
    except OSError as e:
        raise Refused("cannot list the working directory " + bundle + ": " + e.__class__.__name__)
    sources = {names[p]: p for p, _, _, _, _, _ in own}
    sources.update({name: path for path, _, name in pre_copies})
    for c in out["copied"]:
        try:
            with open(sources[c["name"]], "rb") as a:
                fd = os.open(os.path.join(bundle, c["name"]), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
                with os.fdopen(fd, "wb") as b:
                    while True:
                        chunk = a.read(1 << 20)
                        if not chunk:
                            break
                        b.write(chunk)
        except OSError as e:
            raise Refused("cannot copy %s into the bundle: %s" % (c["name"], e.strerror or e.__class__.__name__))
    return out


def declare(bundle, specs, out_path, kept):
    """The files sets --set wrote down, each as its path under <bundle> relative to <specs>, ended by a NUL byte, written
    to <out_path>: phase-handoff's deliverable_paths_file, so no name of the bundle is typed into a command. Where
    <bundle> holds anything else it is named as stray, with the commands that move it out, and nothing is written."""
    for real in (os.path.abspath, os.path.realpath):  # the two can name one folder, one of them through a link
        root = real(specs)
        top = os.path.relpath(real(bundle), root)
        if not (top == os.curdir or top == os.pardir or top.startswith(os.pardir + os.sep)):
            break
    else:
        raise Refused(bundle + " is not below " + specs)
    if not os.path.isdir(bundle):
        raise Refused(bundle + " is no folder")
    files, stray = _package(bundle, kept)
    if stray:
        return {"declared": 0, "stray": stray, "commands": _move_out(bundle, stray)}
    paths = [os.path.join(top, n) for n in _bytewise(files)]
    try:
        with open(out_path, "wb") as fh:
            fh.write(b"".join(os.fsencode(p) + b"\0" for p in paths))
    except OSError as e:
        raise Refused("cannot write " + out_path + ": " + e.__class__.__name__)
    return {"declared": len(paths), "stray": [], "commands": []}


def _git_read():
    """git-read.py, the copy beside this file, loaded by path since python3 -I puts no script directory on sys.path."""
    spec = importlib.util.spec_from_file_location("git_read", os.path.join(HERE, "git-read.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # its dataclass looks its module up there
    spec.loader.exec_module(module)
    return module


def _folded(data):
    """A text's bytes with its line endings folded; a file holding a NUL byte, as git tells a binary one, as it stands."""
    return data if b"\0" in data[:8000] else data.replace(b"\r\n", b"\n")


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


def landed(folder, key, specs=None, ref=None, env=None):
    """A prerequisite's latest package, as <ref> holds it, and whether the checkout's copy, from which its files are
    copied, is that package. Returns bundle, the latest bundle-<YYYYMMDD> the ref holds under <folder>, or None; later,
    a later one only the folder has; changed, each file of the bundle the checkout lacks or holds otherwise; added,
    each document or image named for <key> there that the ref does not hold; links, each entry the ref itself holds as a
    symbolic link; and pointers, each file whose git-lfs pointer stands in its place here, never fetched. Without a ref,
    the folder's latest is it.

    A file is the ref's where its bytes are, line endings folded, where it is the file a git-lfs pointer names, or where
    the index holds the ref's blob and git lists no change to the file since: another filter makes the two forms differ.
    So after `git restore --ignore-skip-worktree-bits --source=<ref> --staged --worktree` no file of the bundle is
    changed, whatever made it differ, a sparse checkout that leaves it out among the causes."""
    dated = re.compile(r"bundle-[0-9]{8}\Z")
    try:
        here = sorted(n for n in os.listdir(folder) if dated.match(n) and os.path.isdir(os.path.join(folder, n)))
    except OSError as e:
        raise Refused("cannot list " + folder + ": " + e.__class__.__name__)
    if ref is None:
        return {"bundle": here[-1] if here else None, "later": None, "changed": [], "added": [], "links": [], "pointers": []}
    gr = _git_read()
    try:
        read = gr.inert(os.path.realpath(specs), env)

        def ask(sub, *args):
            r = gr.run(read, sub, *args, settings=("--literal-pathspecs", "-c", "core.precomposeunicode=false"), capture_output=True)
            if r.returncode:
                raise gr.NotRun(sub)
            return r.stdout

        rel = os.path.relpath(os.path.realpath(folder), read.repo)
        rels = _spellings(read.repo, rel)
        names = [os.fsdecode(p).rpartition("/")[2] for p in ask("ls-tree", "-z", "--name-only", ref, "--", *(r + "/" for r in rels)).split(b"\0")]
        held = max((n for n in names if dated.match(n)), default=None)
        out = {"bundle": held, "later": here[-1] if here and here[-1] > (held or "") else None, "changed": [], "added": [],
               "links": [], "pointers": []}
        if held is None:
            return out
        top = rel + "/" + held
        tree = {p: (h.split()[2], h.startswith(b"120000 ")) for h, _, p in (e.partition(b"\t") for e in ask("ls-tree", "-r", "-z", ref, "--", *("%s/%s/" % (r, held) for r in rels)).split(b"\0")) if p}
        index = {p: h.split()[1] for h, _, p in (e.partition(b"\t") for e in ask("ls-files", "-s", "-z", "--", *(r + "/" + held for r in rels)).split(b"\0")) if p}
        prefix = ask("rev-parse", "--show-prefix").rstrip(b"\n")
        moved = {os.fsencode(p) for xy, paths in gr.changes(read, top, untracked="no")[0] if xy[1] != " " for p in paths}
        for path, (blob, link) in tree.items():
            full = os.path.join(read.repo, os.fsdecode(path))
            if link:
                out["links"].append(os.path.basename(full))
                continue
            try:
                mine = None
                if not os.path.islink(full):
                    with open(full, "rb") as fh:
                        mine = fh.read()
            except OSError:
                pass
            theirs = ask("cat-file", "blob", os.fsdecode(blob)) if mine is not None else b""
            oid = _lfs_oid(theirs)
            if mine is not None and _folded(mine) == _folded(theirs):
                if oid:
                    out["pointers"].append(os.path.basename(full))
            elif mine is None or (hashlib.sha256(mine).hexdigest() != oid if oid
                                  else index.get(path) != blob or prefix + path in moved):
                out["changed"].append(os.path.basename(full))
    except (gr.NotRun, OSError):
        raise Refused("git could not read the specs repository, so whether the package in " + folder
                      + " is the one that ref holds cannot be told")
    nfc = lambda name: unicodedata.normalize("NFC", name)
    known = {os.path.basename(os.fsdecode(p)): os.path.join(read.repo, os.fsdecode(p)) for p in tree}
    alike = {nfc(n): at for n, at in known.items()}
    if os.path.isdir(os.path.join(folder, held)):
        out["added"] = [n for n in _bytewise(os.listdir(os.path.join(folder, held)))
                        if n.startswith(key + "-") and n.lower().endswith(DOC_EXT + IMAGE_EXT) and n not in known
                        and not (nfc(n) in alike and _one(alike[nfc(n)], os.path.join(folder, held, n)))]
    return out


def _record(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, UnicodeDecodeError, ValueError) as e:
        raise Refused("cannot read the place record " + path + ": " + e.__class__.__name__)


def _from_record(path):
    """(captured, captured_paths, source_basenames, prereq_aux) from a place record."""
    if path is None:
        return [], [], [], []
    rec = _record(path)
    return (list(rec.get("captured", [])), list(rec.get("captured_paths", [])),
            list(rec.get("source_basenames", [])), list(rec.get("prereq_aux", [])))



# pack in a process of its own, killed as it takes its second file
KILLED_PACK = """
import importlib.util, os, signal, sys
spec = importlib.util.spec_from_file_location("scan", sys.argv[1])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
seen, held_to = [], m._held_to
def second(*a):
    seen.append(a)
    if len(seen) == 2:
        os.kill(os.getpid(), signal.SIGKILL)
    held_to(*a)
m._held_to = second
m.pack(*sys.argv[2:])
"""


def place_selftest(check):
    """place and declare: the bundle's copies and their names, read from the tree and copied by this script, every
    name handed over as data -- never a shell word (FOLDER-NAME-CLASS (1))."""

    def put(path, data=b"x\n"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(data)

    def call(argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = main(argv)
            except SystemExit as e:  # a usage error
                code = e.code
        try:
            got = json.loads(out.getvalue()) if out.getvalue().strip() else None
        except ValueError:
            got = None
        return code, got, err.getvalue()

    with tempfile.TemporaryDirectory() as t:
        pwn = os.path.join(t, "PWN")  # where a shell run in t would leave it; the names carry the bare word
        parent = os.path.join(t, "specs", "specifications", "BRD-K-1-x")
        slice_ = os.path.join(parent, "PRD-K-1-1-s")
        src = os.path.join(parent, "brd", "source")
        ext = os.path.join(parent, "brd", "source-external")
        odd = ["Customer BRD v2.md", "$(touch PWN).md", "`touch PWN`.md", '"q".md', "it's.md", "-lead.md",
               "decisions.md"]
        for n in odd:
            put(os.path.join(src, n), n.encode("utf-8"))
        put(os.path.join(src, "appendix", "notes.md"), b"appendix notes\n")
        put(os.path.join(ext, "notes.md"), b"external notes\n")
        put(os.path.join(src, "img", "Q3 report.png"), b"\x89PNG q3")
        put(os.path.join(src, "img", "a.png"), b"\x89PNG img-a")
        put(os.path.join(ext, "a.png"), b"\x89PNG ext-a")
        put(os.path.join(src, "img", "unused.png"), b"\x89PNG unused")
        put(os.path.join(src, "pricing.pdf"), b"%PDF")
        for n in (".DS_Store", "img/Thumbs.db", ".gitattributes", "._pricing.md", "._a.png", ".env.example"):
            put(os.path.join(src, n), b"\x00\xff")
        put(os.path.join(slice_, "design", "login", "01.png"), b"\x89PNG login")
        put(os.path.join(slice_, "design", "checkout", "01.png"), b"\x89PNG checkout")
        put(os.path.join(slice_, "design", "x", "login-01.png"), b"\x89PNG x-login")
        pre = os.path.join(t, "specs", "specifications", "BRD-P-2-y", "PRD-P-2-1-z", "bundle-20261001")
        for n in ("P-2-customer-review-prompt-20261001.md", "P-2-manifest.md", "P-2-decisions.md",
                  "P-2-it's brief.md", "Q-9-other.md", "P-2-decisions.md.bak"):
            put(os.path.join(pre, n), n.encode("utf-8"))
        plan = os.path.join(t, "plan.json")
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"captured_images": ["source/img/Q3 report.png", "source/img/a.png", "source-external/a.png"],
                       "frames": ["design/login/01.png", "design/checkout/01.png", "design/x/login-01.png"],
                       "prereq_aux": {"P-2": ["P-2-customer-review-prompt-20261001.md", "P-2-manifest.md"]},
                       "prereq_captured": {"P-2": [{"path": "source/it's brief.md", "name": "P-2-it's brief.md"}]}},
                      fh)
        work = os.path.join(t, "work")
        os.makedirs(work)
        record = os.path.join(t, "record.json")
        argv = ["place", work, "--key", "K-1", "--source-dir", parent, "--brd-dir", slice_, "--plan", plan,
                "--record", record, "--prereq", "P-2=" + pre, "--reserve", "K-1-decisions.md",
                "--reserve", "K-1-brd-inventory.md"]
        code, dry, err = call(argv + ["--dry-run"])
        check("place --dry-run: names every copy and copies nothing (%r)" % err,
              code == 0 and dry and os.listdir(work) == [] and dry["copied"])
        code, got, err = call(argv)
        names = {(c["kind"], c["path"]): c["name"] for c in (got or {}).get("copied", [])}
        want = {("captured", "source/Customer BRD v2.md"): "K-1-Customer BRD v2.md",
                ("captured", "source/$(touch PWN).md"): "K-1-$(touch PWN).md",
                ("captured", "source/`touch PWN`.md"): "K-1-`touch PWN`.md",
                ("captured", 'source/"q".md'): 'K-1-"q".md',
                ("captured", "source/it's.md"): "K-1-it's.md",
                ("captured", "source/-lead.md"): "K-1--lead.md",
                ("captured", "source/decisions.md"): "K-1-decisions-2.md",
                ("captured", "source-external/notes.md"): "K-1-notes.md",
                ("captured", "source/appendix/notes.md"): "K-1-notes-2.md",
                ("captured", "source/img/Q3 report.png"): "K-1-Q3 report.png",
                ("captured", "source/img/a.png"): "K-1-img-a.png",
                ("captured", "source-external/a.png"): "K-1-source-external-a.png",
                ("frame", "design/login/01.png"): "K-1-login-01.png",
                ("frame", "design/checkout/01.png"): "K-1-checkout-01.png",
                ("frame", "design/x/login-01.png"): "K-1-login-01-2.png",
                ("prerequisite", "P-2-decisions.md"): "P-2-decisions.md",
                ("prerequisite", "P-2-it's brief.md"): "P-2-it's brief.md"}
        check("place: rule 1's names -- the key, a folder run for images sharing a basename, -2 against a reserved "
              "name, a prerequisite's name and each other, byte-wise by path (%r)" % (sorted(names.items()),),
              code == 0 and names == want)
        check("place --dry-run: the names it printed are the names place gives",
              dry and {(c["kind"], c["path"]): c["name"] for c in dry["copied"]} == want)
        same = code == 0
        for (kind, rel), name in want.items():
            if kind == "captured":
                origin = os.path.join(parent, "brd", rel)
            elif kind == "frame":
                origin = os.path.join(slice_, rel)
            else:
                origin = os.path.join(pre, rel)
            try:
                with open(origin, "rb") as a, open(os.path.join(work, name), "rb") as b:
                    same = same and a.read() == b.read()
            except OSError:
                same = False
        check("place: every copy holds its source's bytes", same)
        check("place: no name is run as a command",
              not os.path.exists(pwn) and not os.path.exists(os.path.join(os.getcwd(), "PWN")))
        check("place: the prerequisite's prompt and manifest are not copied, a file under another key is named",
              got and not os.path.exists(os.path.join(work, "P-2-manifest.md"))
              and got["prereq_other"] == [{"key": "P-2", "name": "Q-9-other.md"}]
              and sorted(got["prereq_aux"]) == ["P-2-customer-review-prompt-20261001.md", "P-2-manifest.md"])
        check("place: a prerequisite's file that is neither a document nor an image is left out and named (%r)"
              % (got and got.get("prereq_left_out"),),
              got and got.get("prereq_left_out") == [{"key": "P-2", "name": "P-2-decisions.md.bak"}])
        check("place: a captured file that is neither markdown nor an image, and an image the plan does not take, "
              "are named and not copied (%r)" % (got and (got["captured_not_bundled"], got["captured_unselected"]),),
              got and got["captured_not_bundled"] == ["source/.env.example", "source/pricing.pdf"]
              and got["captured_unselected"] == ["source/img/unused.png"])
        check("place: a file the operating system or git left in the capture is neither bundled nor the customer's (%r)"
              % (got and got.get("system_files"),),
              got and got.get("system_files") == ["source/.DS_Store", "source/._a.png", "source/._pricing.md",
                                                  "source/.gitattributes", "source/img/Thumbs.db"])
        maps = {c["name"] for c in (got or {}).get("copied", []) if c["map"]}
        check("place: every captured copy, and every other image whose name took a folder or a -2, is mapped",
              maps == {n for (k, _), n in want.items() if k == "captured"}
              | {"K-1-login-01.png", "K-1-checkout-01.png", "K-1-login-01-2.png"})
        try:
            with open(record, encoding="utf-8") as fh:
                rec = json.load(fh)
        except (OSError, ValueError):
            rec = {}
        check("place: the record carries what tokens and citations read, a prerequisite's captured file among them",
              bool(got) and rec.get("copied") == got["copied"] and "P-2-it's brief.md" in rec.get("captured", [])
              and "source/it's brief.md" in rec.get("captured_paths", [])
              and "source/pricing.pdf" in rec.get("captured_paths", [])
              and "K-1-login-01.png" in rec.get("captured", [])
              and sorted(rec.get("source_basenames", [])) == sorted(
                  [n for n in odd] + ["notes.md"]))
        code, again, err = call(argv)
        check("place: a working directory that already holds a file is refused (exit 2)", code == 2 and again is None)
        # tokens and citations read the record
        put(os.path.join(work, "K-1-brd-inventory.md"), "See source/it's.md › § 2 and K-1-it's.md.\n".encode("utf-8"))
        put(os.path.join(work, "K-1-it's.md"), b"Their D3.\n")
        code, scanned, err = call(["tokens", work, "--record", record, "--prereq-key", "P-2"])
        spans = {(g["file"], g["span"]) for g in (scanned or {}).get("groups", [])}
        check("tokens --record: a captured file is captured-file, and a captured path's tail section is omitted (%r)"
              % (scanned,), code == 0 and ("K-1-it's.md", "captured-file") in spans
              and (scanned or {}).get("omitted_locator_sections", 0) >= 1)
        prereq_copied_selftest(check, call, put, os.path.join(t, "early"))
        # declare: the bundle's files as a NUL-terminated list of paths relative to SPECS_PATH
        out = os.path.join(t, "declared")
        moved = os.path.join(slice_, "bundle-20261127")  # declare runs once the bundle is moved into place
        os.makedirs(moved)
        for n in os.listdir(work):
            os.rename(os.path.join(work, n), os.path.join(moved, n))
        work = moved
        kept = os.path.join(t, "set.json")

        def keep():
            with open(kept, "w", encoding="utf-8") as fh:
                files = {}
                for n in sorted(os.listdir(work)):
                    with open(os.path.join(work, n), "rb") as src_:
                        files[n] = hashlib.sha256(src_.read()).hexdigest()
                json.dump({"files": files}, fh)
            return files

        held = keep()
        code, dec, err = call(["declare", work, "--specs", os.path.join(t, "specs"), "--set", kept, "--out", out])
        try:
            with open(out, "rb") as fh:
                listed = [x.decode("utf-8") for x in fh.read().split(b"\0") if x]
        except OSError:
            listed = []
        rel = os.path.relpath(work, os.path.join(t, "specs"))
        os.symlink(os.path.join(t, "specs"), os.path.join(t, "specs-link"))
        code3, dec3, err3 = call(["declare", work, "--specs", os.path.join(t, "specs-link"), "--set", kept, "--out", out + "3"])
        try:
            with open(out + "3", "rb") as fh:
                linked = [x.decode("utf-8") for x in fh.read().split(b"\0") if x]
        except OSError:
            linked = []
        check("declare: a SPECS_PATH that reaches the bundle through a symbolic link lists the same paths (%r)" % (err3,),
              code3 == 0 and linked == listed)
        code2, _, err2 = call(["declare", os.path.join(t, "work"), "--specs", os.path.join(t, "specs"), "--set", kept,
                               "--out", out])
        check("declare: a folder outside SPECS_PATH is refused (exit 2)", code2 == 2 and "not below" in err2)
        check("declare: every file of the bundle, relative to SPECS_PATH, NUL-terminated (%r)" % (listed[:3],),
              code == 0 and sorted(listed) == sorted(os.path.join(rel, n) for n in os.listdir(work))
              and (dec or {}).get("declared") == len(listed))
        extra = [".DS_Store", "._K-1-decisions.png", "K-1-decisions.md.bak", "K-1-shot.png"]
        for n in extra:
            put(os.path.join(work, n))
        put(os.path.join(work, "old", "K-1-a.md"))
        code, got, err = call(["declare", work, "--specs", os.path.join(t, "specs"), "--set", kept, "--out", out + "4"])
        check("declare: whatever stands in the bundle beside the package's files is named, a picture among it, and nothing is "
              "written (%r)" % (got,),
              code == 0 and bool(got) and got.get("stray") == extra + ["old/"] and got.get("declared") == 0
              and len(got.get("commands", [])) == 6 and not os.path.exists(out + "4"))
        put(os.path.join(slice_, "K-1-bundle-20261127.zip"), b"an earlier one")
        code, got, err = call(["pack", work, "--set", kept, "--out", os.path.join(slice_, "K-1-bundle-20261127.zip")])
        where = (got or {}).get("archive") or ""
        try:
            with zipfile.ZipFile(where) as z:
                inside = {n: z.read(n) for n in z.namelist()}
        except (OSError, zipfile.BadZipFile):
            inside = {}
        check("pack: the archive holds the package's files and nothing else in the folder, under the folder's name (%r)" % (err,),
              code == 0 and {n: hashlib.sha256(b).hexdigest() for n, b in inside.items()}
              == {"bundle-20261127/" + n: h for n, h in held.items()} and (got or {}).get("files") == len(held))
        with open(os.path.join(slice_, "K-1-bundle-20261127.zip"), "rb") as fh:
            first = fh.read()
        check("pack: an archive already there is not written over; the next free name is taken",
              where.endswith("K-1-bundle-20261127-2.zip") and first == b"an earlier one")
        killed = os.path.join(slice_, "K-1-killed.zip")
        done = subprocess.run([sys.executable, "-I", "-B", "-c", KILLED_PACK, os.path.abspath(__file__), work, kept, killed],
                              capture_output=True)
        check("pack: a run killed part-way leaves nothing under the archive's name (%r)" % (done.stderr[-200:],),
              done.returncode == -signal.SIGKILL and not os.path.lexists(killed))
        with open(kept, encoding="utf-8") as fh:
            whole = fh.read()
        with open(kept, "w", encoding="utf-8") as fh:
            json.dump({"files": dict(held, **{"../BRD.md": "0" * 64})}, fh)
        code, _, err = call(["pack", work, "--set", kept, "--out", os.path.join(slice_, "K-1-climb.zip")])
        check("pack: a list naming anything but a file of the folder is refused (exit 2) (%r)" % (err,),
              code == 2 and "list of files" in err and not os.path.exists(os.path.join(slice_, "K-1-climb.zip")))
        with open(kept, "w", encoding="utf-8") as fh:
            fh.write(whole)
        put(os.path.join(work, "K-1-it's.md"), b"edited since\n")
        zips = sorted(n for n in os.listdir(slice_) if n.endswith(".zip"))
        code, _, err = call(["pack", work, "--set", kept, "--out", os.path.join(slice_, "K-1-bundle-20261127.zip")])
        code2, _, err2 = call(["declare", work, "--specs", os.path.join(t, "specs"), "--set", kept, "--out", out + "5"])
        check("pack, declare: a file that is not the one the set check read is refused, and nothing is left behind (exit 2)",
              code == 2 and "it's" in err and sorted(n for n in os.listdir(slice_) if n.endswith(".zip")) == zips
              and (code2 == 0 or "it's" in err2) and not os.path.exists(out + "5"))
        # a git-lfs pointer is no picture, and nothing is copied while one is among the copies
        ptr = os.path.join(t, "ptr")
        put(os.path.join(ptr, "brd", "source", "BRD.md"))
        put(os.path.join(ptr, "design", "s", "01.png"), LFS_LINE + b"\noid sha256:" + b"a" * 64 + b"\nsize 9\n")
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"frames": ["design/s/01.png"]}, fh)
        code, got, err = call(["place", "-", "--key", "K-1", "--source-dir", ptr, "--brd-dir", ptr, "--plan", plan, "--dry-run"])
        check("place: a git-lfs pointer among the copies is named by its path, and nothing is copied (%r)" % (got and got.get("pointers"),),
              code == 0 and bool(got) and got.get("pointers") == ["design/s/01.png"] and got["copied"] == [])
        # refusals: a name that is not a printable value, a symbolic link, a plan naming no captured image
        bad = os.path.join(t, "bad")
        put(os.path.join(bad, "brd", "source", "BRD.md"))
        put(os.path.join(bad, "brd", "source", "line\nfeed.md"))
        os.symlink(os.path.join(bad, "brd", "source", "BRD.md"), os.path.join(bad, "brd", "source", "link.md"))
        work2 = os.path.join(t, "work2")
        os.makedirs(work2)
        code, got, err = call(["place", work2, "--key", "K-1", "--source-dir", bad, "--brd-dir", bad])
        check("place: a captured name that is not a printable value, and a symbolic link, are refused by position "
              "among their folder's files or links, as addressing section 2 counts them, and nothing is copied (%r)"
              % (got,),
              code == 0 and bool(got) and sorted((r["folder"], r.get("kind"), r["position"], r["reason"])
                                                 for r in got["refused"])
              == [("source", "file", 2, "name"), ("source", "link", 1, "link")]
              and got["copied"] == [] and os.listdir(work2) == [])
        # decided before anything is copied: an unreadable file, a FIFO, a folder that cannot be entered
        und = os.path.join(t, "undecided")
        put(os.path.join(und, "brd", "source", "BRD.md"))
        put(os.path.join(und, "brd", "source", "locked.md"))
        os.chmod(os.path.join(und, "brd", "source", "locked.md"), 0)
        os.mkfifo(os.path.join(und, "brd", "source", "pipe.md"))
        os.makedirs(os.path.join(und, "brd", "source", "shut"))
        put(os.path.join(und, "brd", "source", "shut", "x.md"))
        os.chmod(os.path.join(und, "brd", "source", "shut"), 0o600)
        work3 = os.path.join(t, "work3")
        os.makedirs(work3)
        try:
            code, dry, err = call(["place", "-", "--key", "K-1", "--source-dir", und, "--brd-dir", und, "--dry-run"])
            code2, got, err2 = call(["place", work3, "--key", "K-1", "--source-dir", und, "--brd-dir", und])
        finally:
            os.chmod(os.path.join(und, "brd", "source", "locked.md"), 0o644)
            os.chmod(os.path.join(und, "brd", "source", "shut"), 0o755)
        want_ref = [("source", "file", 2, "unreadable"), ("source", "other", 1, "kind"),
                    ("source/shut", "folder", None, "unreadable")]
        check("place: an unreadable file, a FIFO and a folder it cannot enter are refused in the decision, by the dry "
              "run as by the real run, which copies nothing (%r, %r)" % (dry, got),
              code == 0 and code2 == 0 and bool(dry) and bool(got)
              and sorted((r["folder"], r.get("kind"), r["position"], r["reason"]) for r in dry["refused"]) == want_ref
              and sorted((r["folder"], r.get("kind"), r["position"], r["reason"]) for r in got["refused"]) == want_ref
              and os.listdir(work3) == [])
        # a brd/ that is a symbolic link is never followed
        lnk = os.path.join(t, "linked")
        os.makedirs(lnk)
        os.symlink(os.path.join(und, "brd"), os.path.join(lnk, "brd"))
        code, got, err = call(["place", "-", "--key", "K-1", "--source-dir", lnk, "--brd-dir", lnk, "--dry-run"])
        check("place: a brd/ that is a symbolic link is refused (exit 2)", code == 2 and "symbolic link" in err)
        # names equal under case folding or Unicode normalisation coincide, as a folding filesystem opens them
        fold = os.path.join(t, "fold")
        put(os.path.join(fold, "brd", "source", "Notes.md"), b"upper")
        put(os.path.join(fold, "brd", "source", "notes.md"), b"lower")
        put(os.path.join(fold, "brd", "source", "caf\u00e9.md".encode().decode()), b"nfc")
        put(os.path.join(fold, "brd", "source", "cafe\u0301.md".encode().decode()), b"nfd")
        held = len(os.listdir(os.path.join(fold, "brd", "source")))
        if held == 4:
            code, got, err = call(["place", "-", "--key", "K-1", "--source-dir", fold, "--brd-dir", fold, "--dry-run"])
            names = sorted(c["name"] for c in (got or {}).get("copied", []))
            check("place: names equal under case folding or Unicode normalisation take rule 1's -2 (%r)" % (names,),
                  code == 0 and len(names) == 4
                  and len({unicodedata.normalize("NFC", n).casefold() for n in names}) == 4
                  and "K-1-Notes.md" in names and "K-1-notes-2.md" in names)
        else:  # as macOS's does: two such names are one file here, so no source folder can hold the case's pair
            print("      (this file system folds case or Unicode forms, holding %d of the 4 names; case skipped)" % held)
        code, got, err = call(["place", "-", "--key", "K-1", "--source-dir", parent, "--brd-dir", slice_, "--dry-run",
                               "--prereq", "K-1=" + pre])
        check("place: the package's own key as a --prereq is refused (exit 2)", code == 2 and "own key" in err)
        # duplicates in the plan, and a prereq_aux naming no --prereq
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"frames": ["design/login/01.png", "design/login/01.png"]}, fh)
        code, got, err = call(["place", "-", "--key", "K-1", "--source-dir", parent, "--brd-dir", slice_,
                               "--plan", plan, "--dry-run"])
        check("place --dry-run: a frame the plan names twice is refused, as the real run refuses it (exit 2)",
              code == 2 and "twice" in err)
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"captured_images": ["source/img/a.png", "source/img/a.png"]}, fh)
        code, got, err = call(["place", "-", "--key", "K-1", "--source-dir", parent, "--brd-dir", slice_,
                               "--plan", plan, "--dry-run"])
        check("place --dry-run: a captured image the plan names twice is refused (exit 2)", code == 2 and "twice" in err)
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"prereq_aux": {"Q-9": ["Q-9-x.md"]}}, fh)
        code, got, err = call(["place", "-", "--key", "K-1", "--source-dir", parent, "--brd-dir", slice_,
                               "--plan", plan, "--dry-run"])
        check("place: a prereq_aux naming a key no --prereq names is refused, as prereq_captured is (exit 2)",
              code == 2 and "Q-9" in err)
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"frames": "design/login/01.png"}, fh)
        code, got, err = call(["place", "-", "--key", "K-1", "--source-dir", parent, "--brd-dir", slice_,
                               "--plan", plan, "--dry-run"])
        check("place: a plan field of the wrong type is refused (exit 2)", code == 2)
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"captured_images": ["source/img/nope.png"]}, fh)
        code, got, err = call(["place", work2, "--key", "K-1", "--source-dir", parent, "--brd-dir", slice_,
                               "--plan", plan])
        check("place: a plan naming no captured image is refused (exit 2)", code == 2 and "nope.png" in err)
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"frames": ["design/../../BRD-K-1-x/brd/source/pricing.pdf"]}, fh)
        code, got, err = call(["place", work2, "--key", "K-1", "--source-dir", parent, "--brd-dir", slice_,
                               "--plan", plan])
        check("place: a frame path climbing out of the folder is refused (exit 2)", code == 2)
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"prereq_aux": {}}, fh)
        code, got, err = call(["place", work2, "--key", "K-1", "--source-dir", parent, "--brd-dir", slice_,
                               "--plan", plan, "--prereq", "P-2=" + pre])
        check("place: a prerequisite whose prompt and manifest the plan does not name is refused (exit 2)",
              code == 2 and "P-2" in err)
        check("place: no name is run as a command, in any case", not os.path.exists(pwn))


def findings(path, key, source_dir, corpora=(), known_keys=(), local_paths=(), fam=None):
    """The self-review's findings read as the finished package will read them, before anyone disposes of one: a bundle
    of this file and the corpora alone, under bundled names, put through tokens and citations. Returns {"hits": [{
    finding, line, token, why, certain, span}]}: every token either reports, so that nothing in a finding's words can
    hold the package once it is disposed -- a token of a class, certain or not, an id or a filename that resolves to
    nothing, an id written in a field's slash form or after a key no BRD here has, and any of these in the customer's
    own naming, which its span says. finding is the last '## ' heading above its line."""
    text = _read(path, "the findings file " + path)
    captured, _ = _captured(os.path.join(os.path.abspath(source_dir), "brd"))
    name, heads, head = key + "-findings.md", [], None
    for line in text.split("\n"):
        head = line[3:].strip() if line.startswith("## ") else head
        heads.append(head)
    with tempfile.TemporaryDirectory() as d:
        for n, body in [(name, text)] + [(key + "-" + os.path.basename(c), _read(c, c)) for c in corpora]:
            with open(os.path.join(d, n), "w", encoding="utf-8") as fh:
                fh.write(body)
        said = scan([os.path.join(d, name)], captured_paths=captured, fam=fam, local_paths=local_paths)
        cited = citations(d, key, captured_paths=captured, known_keys=known_keys,
                          source_basenames=[c.rpartition("/")[2] for c in captured if c.lower().endswith(DOC_EXT)])
    hits = [(line, g["token"], g["class"], g["certain"], g["span"]) for g in said["groups"] for line in g["lines"]]
    for field in ("dead", "unqualified", "unknown_key", "customer"):
        hits += [(h["line"], h["token"], h.get("reason") or h.get("field") or "no BRD here has the key " + h["key"], True,
                  h.get("span") or "none") for h in cited[field] if h["file"] == name]
    return {"hits": [{"finding": heads[line - 1], "line": line, "token": tok, "why": why, "certain": sure, "span": span}
                     for line, tok, why, sure, span in sorted(set(hits))]}


def prereq_copied_selftest(check, call, put, top):
    """tokens --prereq-copied: of a prerequisite's package, the documents place would copy and no others, before any copy."""
    pre, plan, record = (os.path.join(top, n) for n in ("b/PRD-K-2/bundle-20261001", "plan.json", "record.json"))
    put(os.path.join(top, "b/brd/source/brief.md"), b"theirs\n")
    put(os.path.join(pre, "P-2-brief.md"), "their \u00a7 5\n".encode("utf-16"))
    put(os.path.join(pre, "P-2-decisions.md"), "source/brief.md \u203a \u00a7 4\nread under $SPECS_PATH\n".encode("utf-8"))
    put(os.path.join(pre, "P-2-prompt.md"), b"D12\n")
    put(os.path.join(pre, "Q-9-brief.md"), "their D3\n".encode("utf-16"))
    put(plan, json.dumps({"prereq_aux": {"P-2": ["P-2-prompt.md"]},
                          "prereq_captured": {"P-2": [{"path": "source/brief.md", "name": "P-2-brief.md"}]}}).encode("utf-8"))
    code, dry, err = call(["place", "-", "--key", "K-1", "--source-dir", os.path.join(top, "b"), "--brd-dir", os.path.join(top, "b/PRD-K-2"),
                           "--plan", plan, "--prereq", "P-2=" + pre, "--dry-run", "--record", record])
    code, r, err = call(["tokens", pre, "--prereq-copied", "--prereq-key", "P-2", "--record", record]) if code == 0 else (code, dry, err)
    check("tokens --prereq-copied: only what place copies of the package is read, a file under another key in any encoding aside (%r)"
          % (r or err,), code == 0 and r["files"] == 2 and r["omitted_locator_sections"] == 1
          and sorted((g["file"], g["token"], g["span"]) for g in r["groups"])
          == [("P-2-brief.md", SECTION, "captured-file"), ("P-2-decisions.md", "$SPECS_PATH", "none")])
    code, r, err = call(["tokens", pre, "--prereq-copied"])
    check("tokens --prereq-copied without a record is refused (exit 2)", code == 2 and r is None)
    for what, put_it in (("a folder in the package", lambda: put(os.path.join(pre, "sub/x.md"))),
                         ("a git-lfs pointer in the capture", lambda: put(os.path.join(top, "b/brd/source/p.md"),
                                                                 LFS_LINE + b"\noid sha256:" + b"a" * 64 + b"\nsize 9\n"))):
        put_it()
        code, dry, _ = call(["place", "-", "--key", "K-1", "--source-dir", os.path.join(top, "b"), "--brd-dir", os.path.join(top, "b/PRD-K-2"),
                             "--plan", plan, "--prereq", "P-2=" + pre, "--dry-run", "--record", record])
        copied, (code, r, err) = (dry or {}).get("copied"), call(["tokens", pre, "--prereq-copied", "--prereq-key", "P-2", "--record", record])
        check("tokens --prereq-copied: a record that names no copy, here for %s, is refused and never read as clean (%r)"
              % (what, (code, r or err)), copied == [] and code == 2 and r is None)
        shutil.rmtree(os.path.join(pre, "sub"), ignore_errors=True)


def findings_selftest(check):
    with tempfile.TemporaryDirectory() as t:
        brd, sl = os.path.join(t, "brd", "source"), os.path.join(t, "slice")
        for d in (brd, sl):
            os.makedirs(d)
        for path, text in ((os.path.join(brd, "their.md"), "x\n"),
                           (os.path.join(sl, "decisions.md"), "id: [VD#1]\nstatement: see decisions.md\n"),
                           (os.path.join(sl, "brd-inventory.md"),
                            "| id | text | source_anchor | defects |\n|---|---|---|---|\n| [BR#1] | a | 2. x | |\n"),
                           (os.path.join(t, "f.md"),
                            "## SR#1\n\n[VD#1] and [BR#1], per P-2 [CD#3] and source/their.md › " + SECTION + " 4.2, hold.\n\n"
                            "## SR#2\n\n[BR#12] is delegated; [CD#3]; P-2/[VD#4]; decisions.md; under " + SECTION
                            + "2.1.\nIt ran\non claude-opus-5-5 in /srv/me/specs/x.\n\n## SR#3\n\nThe brd-reader re-read it on Claude "
                            "Sonnet 4.6; run /ready; Q-7 [CD#4]; source/their.md › Fields D3, see [BR#9]\n")):
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["findings", os.path.join(t, "f.md"), "--key", "K-1", "--source-dir", t, "--known-key", "P-2",
                         "--local-path", "/srv/me/specs", "--corpus", os.path.join(sl, "decisions.md"),
                         "--corpus", os.path.join(sl, "brd-inventory.md")])
        got = json.loads(buf.getvalue() or "{}")
    check("findings: what would stop the finished package in a finding's words is named under it; a qualified id, one the "
          "corpora hold and a captured path's own section are not (%r)" % (got,),
          code == 0 and [(h["finding"], h["line"], h["token"]) for h in got.get("hits", []) if h["finding"] != "SR#3"] == [
              ("SR#2", 7, "[BR#12]"), ("SR#2", 7, "[CD#3]"), ("SR#2", 7, "[VD#4]"), ("SR#2", 7, "decisions.md"),
              ("SR#2", 7, SECTION), ("SR#2", 9, "/srv/me/specs"), ("SR#2", 9, "claude-opus-5-5")])
    check("findings: what those checks would put to a ruling is named too, each with its certainty and its span -- an "
          "agent's bare name, a one-word command, a model in words, the customer's own naming -- and so is an unknown key",
          sorted((h["token"], h.get("certain"), h.get("span")) for h in got.get("hits", []) if h["finding"] == "SR#3") == [
              ("/ready", False, "none"), ("Claude Sonnet 4.6", False, "none"), ("D3", True, "locator-tail"),
              ("[BR#9]", True, "locator-tail"), ("[CD#4]", True, "none"), ("[CD#4]", True, "none"),
              ("brd-reader", False, "none")])


def sources_selftest(check):
    """tokens --source-dir: the working documents a bundle is rendered from, scanned before anything is built."""
    with tempfile.TemporaryDirectory() as t:
        brd, sl = os.path.join(t, "brd"), os.path.join(t, "slice")
        for d in (os.path.join(brd, "source", "my notes"), os.path.join(brd, "source-external"), os.path.join(sl, "grounding")):
            os.makedirs(d)
        for path, data in (
                (os.path.join(brd, "source", "orders.md"), "---\ntool: D9\n---\n\nShow D30 retention.\n".encode()),
                (os.path.join(brd, "source", "my notes", "decisions.md"), "Their /brd-split.\n".encode("utf-16")),
                (os.path.join(brd, "source-external", "pic.png"), b"\x89PNG D8"),
                (os.path.join(sl, "decisions.md"), "statement: see \u00a7 3, not source/orders.md \u203a \u00a7 2.\n".encode()),
                (os.path.join(sl, "open.md"), b"---\nD5\n"),
                (os.path.join(sl, "grounding", "code-grounding.md"),
                 b"---\nwritten_by: /brd-package\n---\n\nGround on claude-opus-5-5.\n\n---\nD6\n---\n")):
            with open(path, "wb") as fh:
                fh.write(data)

        def call(*args):
            out, err = io.StringIO(), io.StringIO()
            try:
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = main(["tokens", *args])
            except SystemExit as e:
                code = e.code
            return code, json.loads(out.getvalue() or "{}"), err.getvalue()

        code, r, _ = call(os.path.join(sl, "decisions.md"), os.path.join(sl, "open.md"), os.path.join(sl, "grounding"),
                       "--source-dir", t)
        hits = [(g["file"], g["lines"], g["token"], g["span"]) for g in r.get("groups", [])]
        ours = [h for h in hits if not h[0].startswith("source")]
        check("sources: the capture is read by the scanner itself, whole and in any encoding, each file by its path, its own "
              "frontmatter with it (%r)" % (hits,),
              code == 0 and [h for h in hits if h[0].startswith("source")] == [
                  ("source/my notes/decisions.md", [1], "/brd-split", "captured-file"),
                  ("source/orders.md", [2], "D9", "captured-file"), ("source/orders.md", [5], "D30", "captured-file")])
        check("sources: a working document that bears a captured file's name is no captured file, and a captured path in it "
              "is a locator whose own section is no hit",
              [h for h in ours if h[0] == "decisions.md"] == [("decisions.md", [1], SECTION, "none")]
              and r.get("omitted_locator_sections") == 1)
        check("sources: a working document's opening frontmatter, which its rendered copy loses, is not read, and every line "
              "keeps its number; one that never closes, or stands lower, is read",
              [h for h in ours if h[0] != "decisions.md"] == [
                  ("open.md", [2], "D5", "none"), ("code-grounding.md", [5], "claude-opus-5-5", "none"),
                  ("code-grounding.md", [8], "D6", "none")])
        code, r, _ = call(os.path.join(sl, "grounding"))
        check("sources: without it a bundle's file is read whole, as before",
              code == 0 and [g["token"] for g in r["groups"]] == ["/brd-package", "claude-opus-5-5", "D6"])
        check("sources: a capture it can read whole refuses nothing; without --source-dir there is no such list",
              call(sl, "--source-dir", t)[1].get("refused") == [] and "refused" not in r)
        os.symlink("orders.md", os.path.join(brd, "source", "a.md"))
        os.mkfifo(os.path.join(brd, "source", "my notes", "pipe.md"))
        code, r, _ = call(os.path.join(sl, "decisions.md"), "--source-dir", t)
        check("sources: what it cannot read in the capture is listed as place lists it, by position, and the rest is read",
              code == 0 and r.get("refused") == _captured(brd)[1] and [(e["folder"], e["kind"], e["position"]) for e in r["refused"]]
              == [("source", "link", 1), ("source/my notes", "other", 1)] and r["files"] == 3)
        code, r, err = call(os.path.join(sl, "decisions.md"), "--source-dir", sl)
        check("sources: a folder that holds no capture is refused (exit 2)", code == 2 and r == {} and "no brd/source/" in err)


def homes_selftest(check):
    """A home folder's path: this machine's own wherever it stands, another's where a link points to a file in it."""
    fam = {"names": set(), "commands": set(), "agents": set(), "homes": set()}

    def got(text, name="K-1-doc.md", **kw):
        kw.setdefault("machine", ({"/home/jonas", "/srv/people/jonas", "/root"}, {"jonas"}))
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write(text)
            return scan([d], fam=fam, **kw)["groups"]

    def tokens(text, **kw):
        return [(n, g["token"]) for g in got(text, **kw) for n in g["lines"]]

    own = ["Kept in /home/jonas.", "`/srv/people/jonas/x`", "![a](file:///home/jonas/m/i.png)", "at /Users/jonas/x", "C:\\Users\\jonas\\x",
           "c:/users/Jonas/x", "C:%5CUsers%5Cjonas%5Cx", "/mnt/c/Users/jonas/x", "/var/home/jonas/x", "PATH=/bin:/home/jonas/bin",
           "/run/media/jonas/USB/x", "/media/jonas/USB/x"]
    check("homes: this machine's home folder and its login name are found wherever they stand, in each system's form",
          sorted(tokens("\n".join(own))) == [
              (1, "/home/jonas"), (2, "/srv/people/jonas"), (3, "/home/jonas"), (4, "/Users/jonas"), (5, "C:\\Users\\jonas"),
              (6, "c:/users/Jonas"), (7, "C:%5CUsers%5Cjonas"), (8, "/mnt/c/Users/jonas"), (9, "/var/home/jonas"), (10, "/home/jonas"),
              (11, "/run/media/jonas"), (12, "/media/jonas")])
    check("homes: a longer name, a web address, a relative path and /root in a sentence are none",
          tokens("/home/jonaska/x /home/jonas-2 /home/jonas.old/x https://x.example/home/jonas/a.png data/home/jonas ./home/jonas "
                 "$ROOT/home/jonas as /root/x\n") == [])
    check("homes: another name's home folder in the customer's text about their servers is no hit",
          tokens("Logs go to /home/app/logs/app.log, `C:\\Users\\Public\\x.txt` and file:///home/app/x.png; WORKDIR /home/node/app\n") == [])
    theirs = ["![a](/home/anna/m/i.png)", '<img src="/Users/anna/i.png"', "[r]: /home/anna/i.png", "![[/home/anna/i.png|300]]",
              "[d](<C:\\Users\\Anna Lee\\d.docx>)", "[x](file:///D:/Acme/x.png)", "<file:///opt/x.png>", "![r](/root/m/i.png)",
              "[n](/mnt/d/Users/anna/n.md#top)", "[u](FILE:///home/anna)", '![t](/home/anna/i.png "T")',
              "![p](</home/anna/Orders (final)/i.png>)", "![q](/home/anna/Orders(final)/i.png)", "[b]: </home/anna/my pics/i.png>",
              "<img src=/home/anna/i.png>"]
    check("homes: it is one where a link points to a file in it, and so is any file: address a link holds",
          sorted(tokens("\n".join(theirs))) == [
              (1, "/home/anna"), (2, "/Users/anna"), (3, "/home/anna"), (4, "/home/anna"), (5, "C:\\Users\\Anna Lee"),
              (6, "file:///D:"), (7, "file:///opt"), (8, "/root"), (9, "/mnt/d/Users/anna"), (10, "/home/anna")]
          + [(n, "/home/anna") for n in range(11, 16)])
    check("homes: a page of a site, a relative path and a web address are none",
          tokens("[h](/home/dashboard) [q](/home/list/all?v=1.5) ![l](media/home/anna/i.png) [w](https://x.example/home/anna/i.png) "
                 "[s](/homepage/a.png) [u](/users/list.html) [i](/home/index.html) ![b](/home/banner.png)\n") == [])
    began = time.time()
    check("homes: a line of 400,000 characters, all of it folders, is read in seconds",
          tokens("![a](/home/x/" + "/home/x/" * 50000 + ")\n") == [] and time.time() - began < 20)
    g = got("![a](/home/jonas/m/1.png)\n![b](/home/jonas/m/2.png)\n/home/jonas/specs/x\n", captured=["K-1-doc.md"],
            local_paths=["/home/jonas/specs"])
    check("homes: two pictures in one folder are one group, uncertain, with its span; the specs checkout below it stays certain (%r)" % (g,),
          [(x["class"], x["token"], x["certain"], x["span"], x["lines"]) for x in g] == [
              ("home-path", "/home/jonas", False, "captured-file", [1, 2]),
              ("local-path", "/home/jonas/specs", True, "captured-file", [3])])
    with tempfile.TemporaryDirectory() as d:
        try:
            import pwd
            login = pwd.getpwuid(os.getuid()).pw_name
        except (ImportError, KeyError):
            login = os.environ.get("USERNAME") or "x"
        names = ["it's $(x).md", "b.md"]
        for n, data in zip(names, (("A\nKept in /home/%s/x.\n" % login).encode("utf-16"), b"Nothing here.\n")):
            with open(os.path.join(d, n), "wb") as f:
                f.write(data)
        args = [sys.executable, "-I", "-B", os.path.abspath(__file__), "home-paths"]

        def call(paths):
            with open(os.path.join(d, "1.json"), "w", encoding="utf-8") as f:
                json.dump(paths, f)
            r = subprocess.run(args + ["--list", f.name], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               env={"HOME": d, "PATH": os.environ.get("PATH", "")})
            return r.returncode, json.loads(r.stdout.decode() or "{}"), r.stderr.decode()
        paths = [os.path.join(d, n) for n in names]
        code, r, _ = call(paths)
        check("homes: home-paths reads the files its list names, in any encoding, and finds the login name where HOME is set "
              "elsewhere (%r)" % (r,), code == 0 and r == {"files": 2, "groups": [
                  {"file": paths[0], "token": "/home/" + login, "lines": [2]}]})
        code, r, err = call([os.path.join(d, "gone.md")])
        check("homes: a file it cannot read is refused (exit 2)", code == 2 and r == {} and "entry 1 cannot be read" in err)
        code, r, err = call([])
        check("homes: a list with nothing in it is refused (exit 2)", code == 2 and r == {} and "holds nothing" in err)


def lists_selftest(check):
    """What /brd-intake and /idea hand over of a document's links: a file that holds a list, one call for all of them."""
    with tempfile.TemporaryDirectory() as d:
        d = os.path.realpath(d)
        doc, sub, out = os.path.join(d, "in", "doc.md"), os.path.join(d, "in", "sub"), os.path.join(d, "out")
        for folder in (sub, out):
            os.makedirs(folder)
        for p, data in ((doc, b"x\n![a](data:image/png;base64,QUJD) and [b](<data:text/plain,a>)\n"), (os.path.join(sub, "a page.md"), b"y"),
                        (os.path.join(out, "far.md"), b"far"), (os.path.join(sub, "two\nlines.md"), b"z"),
                        (os.path.join(sub, "shot.png"), LFS_LINE + b"\noid sha256:" + b"a" * 64 + b"\nsize 9\n"),
                        (os.path.join(sub, "about.md"), LFS_LINE + b"\nis how such a file opens\n")):
            with open(p, "wb") as f:
                f.write(data)
        os.symlink(os.path.join(out, "far.md"), os.path.join(sub, "linked.md"))
        os.symlink(out, os.path.join(d, "in", "folder"))
        n = [0]

        def call(cmd, items, raw=None):
            n[0] += 1
            name = os.path.join(d, "%d.json" % n[0])
            with open(name, "wb") as f:
                f.write(json.dumps(items).encode() if raw is None else raw)
            r = subprocess.run([sys.executable, "-I", "-B", os.path.abspath(__file__), cmd, "--list", name], stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, env={"HOME": d, "PATH": os.environ.get("PATH", "")})
            return r.returncode, json.loads(r.stdout.decode() or "{}"), r.stderr.decode()

        paths = [doc, os.path.join(sub, "a page.md"), os.path.join(sub, "linked.md"), os.path.join(d, "in", "folder", "far.md"),
                 os.path.join(sub, "gone.md"), sub, os.path.join(out, "far.md"), os.path.join(d, "in", "sub", "..", "doc.md"),
                 os.path.join(sub, "two\nlines.md"), os.path.join(sub, "nul\0.md"), os.path.join(sub, "shot.png"), os.path.join(sub, "about.md")]
        code, r, err = call("link-test", paths)
        check("lists: link-test answers for each path of one list, with its place there, the starting document first (%r, %r)" % (r, err),
              code == 0 and r == {"answers": ["1 file", "2 file", "3 link", "4 link", "5 none", "6 none", "7 file", "8 file", "9 none", "10 none",
                                               "11 pointer", "12 file"]})
        code, r, _ = call("link-test", [doc])
        check("lists: the starting document alone", code == 0 and r == {"answers": ["1 file"]})
        code, r, _ = call("link-test", [os.path.join(sub, "linked.md"), doc])
        check("lists: a starting document that is a link says so", code == 0 and r.get("answers", [])[:1] == ["1 link"])
        code, r, _ = call("data-links", [doc, os.path.join(out, "far.md")])
        check("lists: data-links gives each embedded text of each file in its short form, with its line (%r)" % (r,),
              code == 0 and r == {"files": [{"n": 1, "links": [{"line": 2, "form": "data:image/png (embedded, 26 bytes)"},
                                                               {"line": 2, "form": "data:text/plain (embedded, 17 bytes)"}]},
                                            {"n": 2, "links": []}]})
        with open(os.path.join(out, "long.md"), "wb") as f:
            f.write(b"data:" * 400000 + b" data:text/plain,a\n")
        began = time.time()
        code, r, _ = call("data-links", [os.path.join(out, "long.md")])
        check("lists: data-links reads a file of 2 MB that never comes to its comma in seconds", code == 0 and time.time() - began < 20
              and r == {"files": [{"n": 1, "links": [{"line": 1, "form": "data:text/plain (embedded, 17 bytes)"}]}]})
        for cmd in ("home-paths", "data-links"):
            code, r, err = call(cmd, [doc, os.path.join(sub, "two\nnames.md")])
            check("lists: %s names a file it cannot read by its place alone, in one line (%r)" % (cmd, err),
                  code == 2 and r == {} and "entry 2 cannot be read" in err and "names" not in err and err.count("\n") == 1)
        code, r, _ = call("machine-folders", ["/home/anna/i.png", "/wiki/terms", "/#top", "/Users/a%20b/i.png", "/opt/x?y#z", "/opt", "/tmp"])
        check("lists: machine-folders gives the places of the targets that open with a folder machines have (%r)" % (r,),
              code == 0 and r == {"places": [1, 4, 5]})
        for raw, why in ((b"", "is no JSON"), (b"/a\n/b\n", "is no JSON"), (b'{"a": 1}', "holds no list"), (b'"/a"', "holds no list"),
                         (b"[]", "holds nothing"), (b'["/a", 3]', "entry 2 is no text"), (b'["/a", ""]', "entry 2 is no text"),
                         (b'["/a", "b.md"]', "entry 2 is no absolute path"), (b'["\xff"]', "is no JSON")):
            for cmd in ("link-test", "data-links", "home-paths"):
                code, r, err = call(cmd, None, raw)
                check("lists: %s: a list that is none is refused by exit 2, with its reason and none of its text (%r: %r)" % (cmd, raw, err),
                      code == 2 and r == {} and why in err and "b.md" not in err and err.count("\n") == 1)
        code, r, err = call("machine-folders", None, b'["wiki/x"]')
        check("lists: machine-folders takes no target that opens without a /", code == 2 and "entry 1 is no absolute path" in err)
        r = subprocess.run([sys.executable, "-I", "-B", os.path.abspath(__file__), "link-test", "--list", os.path.join(d, "none.json")],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        check("lists: a list that is not there is refused by exit 2", r.returncode == 2 and b"cannot be read" in r.stderr)
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir)
    for rel, cmds in (("references/linked-sources.md", ["link-test", "data-links"]), ("commands/brd-intake.md", ["home-paths", "machine-folders"]),
                      ("commands/idea.md", ["home-paths"])):
        with open(os.path.join(root, rel), encoding="utf-8") as f:
            text = f.read()
        check("lists: %s hands no path over on stdin" % rel, not re.search(r"bundle-scan\.py\"? [a-z-]+ <|one (?:absolute path )?to a line", text) and (rel[0] == "c" or "<<" not in text))
        for cmd in cmds:
            check("lists: %s calls %s with a list" % (rel, cmd), 'bundle-scan.py" %s --list ' % cmd in text)


def clones_selftest(check):
    """A clone's folder: this machine's by value, and any machine's where the baselines name its repository."""
    fam = {"names": set(), "commands": set(), "agents": set(), "homes": set()}

    def got(text, clones=("/workspace/shop-api", "/home/jonas/dev/web shop", "/mnt/c/dev/shop", "/specs", "/home/jonas"), repos=(), **kw):
        kw.setdefault("machine", ({"/home/jonas"}, {"jonas"}))
        with tempfile.TemporaryDirectory() as d:
            files = {"K-1-doc.md": text}
            if repos:
                files["K-1-baselines.md"] = _sets_baselines([(r, SHA_A) for r in repos])
            for n, s in files.items():
                with open(os.path.join(d, n), "w", encoding="utf-8") as f:
                    f.write(s)
            return [(n, g["class"], g["token"]) for g in scan([d], fam=fam, clones=clones, **kw)["groups"] for n in g["lines"]
                    if g["file"] == "K-1-doc.md"]

    own = ["Ran in /workspace/shop-api/src.", "![a](file:///workspace/shop-api/i.png)", "/home/jonas/dev/web shop/x", "~/dev/web shop/x",
           "${HOME}/dev/web%20shop", "C:\\dev\\shop\\src", "c:/dev/shop", "/mnt/c/dev/shop/x"]
    check("clones: this machine's are found by value, and as ~, $HOME and a drive letter write them",
          [t for t in got("\n".join(own)) if t[1] == "clone-path"] == [
              (1, "clone-path", "/workspace/shop-api"), (2, "clone-path", "/workspace/shop-api"),
              (3, "clone-path", "/home/jonas/dev/web shop"), (4, "clone-path", "~/dev/web shop"),
              (5, "clone-path", "${HOME}/dev/web%20shop"), (6, "clone-path", "C:\\dev\\shop"), (7, "clone-path", "c:/dev/shop"),
              (8, "clone-path", "/mnt/c/dev/shop")])
    check("clones: a path under the home folder is one hit, not two; another folder there stays a home folder's",
          got("/home/jonas/dev/web shop/x\n/home/jonas/x\n") == [(1, "clone-path", "/home/jonas/dev/web shop"), (2, "home-path", "/home/jonas")])
    check("clones: a longer name, a web address, a relative path, a folder of one name and the parent of the clones are none",
          got("/workspace/shop-api-2 /workspace/shop-api.old https://x.example/workspace/shop-api x/workspace/shop-api /specs /workspace/app\n") == [])
    check("clones: with nothing known nothing is looked for", got("/workspace/shop-api\n", clones=()) == [])
    any_ = ["/home/anna/dev/shop-api/src", "/workspace/shop-api", "D:\\Work\\shop-api\\x", "~/shop-api", "/Volumes/dev/a/shop-api",
            "/root/dev/shop-api", "/var/home/anna/shop-api", "/run/media/anna/usb/shop-api", "/cygdrive/c/dev/shop-api", "/host_mnt/c/dev/shop-api"]
    check("clones: a path of another machine is one where the baselines name its repository",
          [t[2] for t in got("\n".join(any_), clones=(), repos=("shop-api",))] == [
              "/home/anna/dev/shop-api", "/workspace/shop-api", "D:\\Work\\shop-api", "~/shop-api", "/Volumes/dev/a/shop-api",
              "/root/dev/shop-api", "/var/home/anna/shop-api", "/run/media/anna/usb/shop-api", "/cygdrive/c/dev/shop-api",
              "/host_mnt/c/dev/shop-api"])
    check("clones: a route, a server's folder, the repository's own paths and its address are none there",
          got("/gateway/shop-api/orders /shop-api/health /opt/shop-api/bin /srv/shop-api shop-api/src/A.java https://git.example/home/shop-api "
              "/home/anna/dev/shop-api-ui /home/shop-api /media/shop-api/logo.png /private/shop-api/orders /home/a\u202e/shop-api\n",
              clones=(), repos=("shop-api",)) == [])
    check("clones: every one is uncertain, and the specs checkout beside them stays certain",
          [(g["class"], g["certain"]) for g in (lambda d: scan([d.name], fam=fam, clones=("/workspace/specs", "/workspace/shop-api"),
                                                               machine=(set(), set()), local_paths=["/workspace/specs"])["groups"])(
              _one_file("/workspace/specs/a /workspace/shop-api/b\n"))] == [("local-path", True), ("clone-path", False)])
    began = time.time()
    got("/home/x/" * 50000 + "\n", repos=("shop-api",))
    check("clones: a line of 400,000 characters, all of it folders, is read in seconds", time.time() - began < 20)
    with tempfile.TemporaryDirectory() as d:
        d = os.path.realpath(d)
        for n in ("a/one/.git", "a/plain", "b/two"):
            os.makedirs(os.path.join(d, n))
        open(os.path.join(d, "b/two/.git"), "w").close()  # a worktree's
        env = {"REPOS_PATH": os.pathsep.join([d + "/a", d + "/b", d + "/gone", ""]), "DOCS_PATH": d + "/docs"}
        check("clones: each git repository under a REPOS_PATH entry, a worktree's too, and the documentation folder",
              {d + "/a/one", d + "/b/two", d + "/docs"} <= set(clone_folders(env)) and d + "/a/plain" not in clone_folders(env))


def _one_file(text):
    d = tempfile.TemporaryDirectory()
    with open(os.path.join(d.name, "K-1-doc.md"), "w", encoding="utf-8") as f:
        f.write(text)
    return d


def landed_selftest(check):
    """landed: a prerequisite's package as a ref holds it, against the checkout's copy, in the states a checkout is in."""
    with tempfile.TemporaryDirectory() as t:
        repo, pre = os.path.join(t, "r"), "specifications/PRD-P-2"
        new = os.path.join(repo, pre, "bundle-20261005")
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", HOME=t, GIT_CEILING_DIRECTORIES=t)

        def git(*a):
            return subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t", "-c", "maintenance.auto=false", *a], env=env, check=True,
                                  capture_output=True)

        def put(path, data):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(data)

        def ask():
            try:
                r = landed(os.path.join(repo, pre), "P-2", repo, "ref", env=env)
            except (Refused, NameError) as e:
                return str(e)
            if r.get("links") or r.get("pointers"):
                return r["bundle"], r["changed"], r.get("links"), r.get("pointers")
            return r["bundle"], r["later"], r["changed"], r["added"]

        def cure():
            git("restore", "--ignore-skip-worktree-bits", "--source=ref", "--staged", "--worktree", "--", pre + "/bundle-20261005")

        os.mkdir(repo)
        git("init", "-q", "-b", "main")
        put(os.path.join(repo, ".gitattributes"), b"*.png filter=f\n")
        git("config", "filter.f.clean", "sed s/PNG/ptr/")
        git("config", "filter.f.smudge", "sed s/ptr/PNG/")
        for d in ("bundle-20261001", "bundle-20261005", "bundle-2026"):
            put(os.path.join(repo, pre, d, "P-2-a b.md"), b"one\r\ntwo\r\n")
            put(os.path.join(repo, pre, d, "P-2-d.md"), b"plain\n")
        put(os.path.join(new, "P-2-p.bin.png"), b"\x89PNG\r\n\x00")
        os.utime(os.path.join(new, "P-2-p.bin.png"), ns=(10**18 + 1,) * 2)  # long before git's index, so that no clock decides
        put(os.path.join(new, "P-2-j.jpg"), b"\xff\xd8\r\n\x00")
        git("add", "-A")
        git("commit", "-qm", "a")
        git("tag", "ref")
        same = ("bundle-20261005", None, [], [])
        got = ask()
        check("landed: the latest dated package the ref holds, unchanged, a filtered picture in it (%r)" % (got,), got == same)
        put(os.path.join(repo, ".gitattributes"), b"*.md text eol=lf\n*.png filter=f\n")
        os.utime(os.path.join(new, "P-2-a b.md"), (1, 1))
        got = ask()
        check("landed: a file whose line endings alone a rule would change is unchanged (%r)" % (got,), got == same)
        put(os.path.join(new, "P-2-a b.md"), b"one\ntwo\n")
        check("landed: nor is one whose line endings differ in the checkout", ask() == same)
        states = {"edited": lambda: put(os.path.join(new, "P-2-d.md"), b"changed\n"),
                  "removed": lambda: os.unlink(os.path.join(new, "P-2-d.md")),
                  "a picture edited": lambda: put(os.path.join(new, "P-2-p.bin.png"), b"\x89PNG\r\n\x01"),
                  "a picture whose bytes read as line endings": lambda: put(os.path.join(new, "P-2-j.jpg"), b"\xff\xd8\n\x00"),
                  "committed otherwise": lambda: (put(os.path.join(new, "P-2-d.md"), b"theirs\n"),
                                                  git("commit", "-qm", "c", "--", pre + "/bundle-20261005/P-2-d.md")),
                  "left out by a sparse checkout, its pictures alone": lambda: git("sparse-checkout", "set", "--no-cone", "/*", "!*.jpg"),
                  "left out by a sparse checkout, whole": lambda: git("sparse-checkout", "set", "--no-cone", "/*", "!/specifications/"),
                  "another commit's": lambda: (git("sparse-checkout", "disable"), git("rm", "-q", "-r", "-f", pre + "/bundle-20261005"), git("commit", "-qm", "b"))}
        for label, make in states.items():
            make()
            was = ask()
            cure()
            got = ask()
            check("landed: %s is changed, and the printed restore cures it (%r, %r)" % (label, was, got),
                  len(was) == 4 and was[2] != [] and got == same)
        put(os.path.join(new, "P-2-new.md"), b"n\n")
        put(os.path.join(new, ".DS_Store"), b"n\n")
        check("landed: a file of the package's own name the ref does not hold is added", ask()[3] == ["P-2-new.md"])
        os.unlink(os.path.join(new, "P-2-new.md"))
        put(os.path.join(repo, pre, "bundle-20261009", "P-2-a.md"), b"n\n")
        got = ask()
        check("landed: a later package the ref does not hold is named and not taken (%r)" % (got,),
              got == ("bundle-20261005", "bundle-20261009", [], []))
        try:
            r = landed(os.path.join(repo, pre), "P-2")
            got = (r["bundle"], r["later"])
        except (Refused, NameError) as e:
            got = str(e)
        check("landed: with no ref, the folder's latest is taken (%r)" % (got,), got == ("bundle-20261009", None))
        cure()
        art = b"\x89PNG the picture itself"
        pointer = LFS_LINE + b"\noid sha256:" + hashlib.sha256(art).hexdigest().encode() + b"\nsize 23\n"
        put(os.path.join(repo, ".gitattributes"), b"")
        put(os.path.join(new, "P-2-lfs.png"), pointer)
        os.symlink("P-2-d.md", os.path.join(new, "P-2-l.md"))
        git("add", "-A", pre + "/bundle-20261005", ".gitattributes")
        git("commit", "-qm", "d")
        git("tag", "-f", "ref")
        got = ask()
        check("landed: a link the ref itself holds is named as one, never as changed, and a git-lfs pointer in a picture's "
              "place is named as one (%r)" % (got,), got == ("bundle-20261005", [], ["P-2-l.md"], ["P-2-lfs.png"]))
        put(os.path.join(new, "P-2-lfs.png"), art)
        got = ask()
        check("landed: the picture a pointer stands for is unchanged, whenever its file was written (%r)" % (got,),
              got == ("bundle-20261005", [], ["P-2-l.md"], []))
        put(os.path.join(new, "P-2-lfs.png"), art + b"!")
        check("landed: another picture in its place is changed", ask()[1] == ["P-2-lfs.png"])
        os.makedirs(os.path.join(repo, "specifications", "PRD-Q-3", "bundle-20261002"))
        check("landed: a folder whose package the ref does not hold has none, and the folder's is named",
              landed(os.path.join(repo, "specifications", "PRD-Q-3"), "Q-3", repo, "ref", env=env)
              == {"bundle": None, "later": "bundle-20261002", "changed": [], "added": [], "links": [], "pointers": []})
        try:
            got = landed(os.path.join(repo, pre), "P-2", repo, "no-such-ref", env=env)
        except Refused as e:
            got = str(e)
        check("landed: a ref git cannot read is refused in this script's own words (%r)" % (got,),
              isinstance(got, str) and "no-such-ref" not in got and "fatal" not in got)


        # a disk and a tree that spell the accents of a folder and of a document in two ways, as on macOS
        for held, other in (("NFC", "NFD"), ("NFD", "NFC")):
            there, here = (unicodedata.normalize(form, "specifications/PRD-P-3-l\u00f6sung-" + held) for form in (held, other))
            doc = "P-3-\u00fcbersicht.md"
            put(os.path.join(repo, there, "bundle-20261005", unicodedata.normalize(held, doc)), b"one\n")
            git("add", "-A", there)
            git("commit", "-qm", held)
            git("tag", "-f", "ref")
            with open(os.path.join(repo, ".git", "info", "exclude"), "w", encoding="utf-8") as fh:
                fh.write("/%s/\n" % here)
            real, plain = globals()["_one"], lambda path: unicodedata.normalize("NFC", os.path.realpath(path))
            if not os.path.exists(os.path.join(repo, here)):  # what a Mac shows as one folder stands here as two, so its disk is stood in for
                put(os.path.join(repo, here, "bundle-20261005", unicodedata.normalize(other, doc)), b"one\n")
                globals()["_one"] = lambda a, b: plain(a) == plain(b)  # realpath: a temporary folder can lie behind a link, as a Mac's does
            try:
                got = landed(os.path.join(repo, here), "P-3", repo, "ref", env=env)
            finally:
                globals()["_one"] = real
            check("landed: a package whose folder and document the tree spells %s, asked for as %s (%r)" % (held, other, got),
                  got["bundle"] == "bundle-20261005" and got["changed"] == got["added"] == [] and got["later"] is None)
            twin = os.path.join(repo, there, "bundle-20261005", unicodedata.normalize(other, doc))
            if not os.path.exists(twin):  # on another disk it is another document
                put(twin, b"two\n")
                got = landed(os.path.join(repo, there), "P-3", repo, "ref", env=env)
                check("landed: beside one held %s, a document under the other spelling is added (%r)" % (held, got),
                      got["changed"] == [] and got["added"] == [os.path.basename(twin)])
                shutil.rmtree(os.path.join(repo, here))
                os.symlink(os.path.basename(there), os.path.join(repo, here))
                both = [at + "/bundle-20261005" for at in (there, here)]
                got = [_spellings(repo, at) for at in both]
                check("landed: a link to a folder held %s, under the other spelling, is not that folder (%r)" % (held, got), got == [[at] for at in both])


def selftest():
    for k in ("REPOS_PATH", "DOCS_PATH", "ARCHITECTURE_REPO_PATH"):  # no clone of whoever runs this reaches a case
        os.environ[k] = os.devnull if k == "REPOS_PATH" else ""
    cases, failed = 0, 0

    def check(label, cond):
        nonlocal cases, failed
        cases += 1
        print(("ok    " if cond else "FAIL  ") + label)
        if not cond:
            failed += 1

    fam = {"names": {"product-workflows", "workflows-core", "prose-style"},
           "commands": {"brd-package", "brd-intake", "design"}, "agents": {"brd-reader", "impl-maintenance"},
           "reference_files": {"brd-format.md", "bundle-packaging.md", "handoff/test-writer.md",
                               "model-routing/classification.md", "question-budget.md", "cost-prices.yaml",
                               "components.md", "guidelines.md", "accessibility.md"},
           "reference_dirs": {"handoff", "model-routing"},
           "homes": {"/opt/mkt/plugins"}}

    def run(text, name="K-1-doc.md", **kw):
        kw.setdefault("fam", fam)
        kw.setdefault("machine", (set(), set()))
        kw.setdefault("clones", ())
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write(text)
            return scan([d], **kw)

    def got(r, *keys):
        return [tuple(g[k] for k in keys) for g in r["groups"]]

    S = SECTION
    r = run("Read ${CLAUDE_PLUGIN_ROOT}/x, references/x.md, docs/superpowers/y.md and "
            "/home/u/.claude/plugins/cache/m/p/1/x.md and /opt/mkt/plugins/p/commands/x.md.\n")
    check("plugin-root paths, expanded ones included, and both citation forms are hits",
          [t for t, in got(r, "token")] == ["CLAUDE_PLUGIN_ROOT", "references/", "docs/superpowers/",
                                            ".claude/plugins/", "/opt/mkt/plugins"])
    r = run('Skill(skill: "workflows-core:reference") and subagent_type, prose-style:prose-style-checker\n')
    check("a Skill call, family namespaces and subagent_type are hits",
          got(r, "token") == [("Skill(skill:",), ("workflows-core:reference",), ("subagent_type",),
                              ("prose-style:prose-style-checker",)])
    r = run("Run /brd-package, /design, /prose-style:check; see brd-reader.md, impl-maintenance.md.\n")
    check("hyphenated family commands, namespaced commands and agent filenames are certain; a one-word command is not",
          got(r, "token", "certain") == [("/brd-package", True), ("/design", False),
                                         ("/prose-style:check", True), ("brd-reader.md", True),
                                         ("impl-maintenance.md", True)])
    r = run("The brd-reader and impl-maintenance agents.\n")
    check("an agent's bare name is uncertain",
          got(r, "token", "certain") == [("brd-reader", False), ("impl-maintenance", False)])
    r = run("The /ratings endpoint, /home/u/x, /a.json, https://h/a/b, and/or 1/2, </details>; polls /config.\n")
    check("a leading-slash name no family command bears is no hit, nor are paths, URLs, words and closing tags",
          r["groups"] == [])
    r = run("- path: src/routes.ts\n  note: registers `GET /health`, `POST /login`, `GET /design` and logs to /tmp\n",
            name="K-1-code-grounding.md")
    check("a route named like a one-word family command is uncertain; any other route is no hit",
          got(r, "token", "certain") == [("/design", False)])
    r = run("Then run /brd-intake.\n")
    check("a command at a sentence's end is certain", got(r, "token", "certain") == [("/brd-intake", True)])
    r = run("- id: [CG#1]\n  evidence:\n    - path: src/main/resources/references/Billing.java\n      lines: [12]\n"
            "      note: the `GET /design` route reads src/references/Rates.java:4 and references/Billing.java\n",
            name="K-1-code-grounding.md")
    check("a path through the customer's references/ directory and a route named like a one-word command are uncertain",
          got(r, "token", "certain", "lines") == [("references/", False, [3, 5, 5]), ("/design", False, [5])])
    r = run("Rules in references/brd-format, references/model-routing/classification, [rules](references/question-budget "
            "\"x\"), references/question-budget#12, ./references/old-name.md, ../references/old-name.md, "
            "references/model-routing/, references/handoff/ and references/cost-prices.yaml.\n")
    check("a references/ pointer the family set resolves is certain: no extension, a link with a title, an anchor, "
          "a ./ or ../ before it, a family directory, a file that is not markdown",
          [(g["token"], g["certain"], g["count"]) for g in r["groups"]] == [("references/", True, 9)])
    r = run("- id: [CG#1]\n  evidence:\n    - path: references/api-spec.md\n      lines: [3]\n"
            "    - path: references/brd-format.md\n    - path: product-workflows/references/x.md\n"
            "    - references/api-spec.md:7\n  notes: see references/api-spec.md\n", name="K-1-code-grounding.md")
    check("in a grounding file's evidence path a references/ is certain only where the family resolves it or a "
          "family plugin's segment stands before it; outside one the bare markdown form stays certain",
          got(r, "token", "certain", "lines") == [("references/", False, [3, 7]), ("references/", True, [5, 6, 8])])
    r = run("Code in src/main/resources/references/components/Foo.java, app/references/handoff/x.java, "
            "references/guidelines.json and references/accessibility.json.\n")
    check("a customer path a family name only collides with is uncertain: a leading directory alone, or a "
          "family name under another extension, names no family reference",
          got(r, "token", "certain", "count") == [("references/", False, 4)])
    r = run("See references/model-routing/classification, references/model-routing/, references/model-routing, "
            "references/cost-prices.yaml, references/brd-format, references/question-budget#12, "
            "references/components.md and references/handoff/old-name.md.\n")
    check("a family file exactly, with its extension or with a markdown one dropped, a family directory, and a "
          "stale family path in markdown outside an evidence path are certain",
          got(r, "token", "certain", "count") == [("references/", True, 8)])
    r = run("- id: [CG#1]\n  evidence:\n    - path: references/handoff/old-name.md\n"
            "    - path: references/handoff/test-writer.md\n", name="K-1-code-grounding.md")
    check("in an evidence path a stale family path goes to the ruling, a family file exactly stops",
          got(r, "token", "certain", "lines") == [("references/", False, [3]), ("references/", True, [4])])
    r = run("    - path: references/api-spec.md\n", name="K-1-notes.md")
    check("an evidence-shaped line outside a grounding file is read as prose", got(r, "certain") == [(True,)])
    r = run("See src/references/Rates.java, then references/brd-format.md.\n")
    check("a certain and an uncertain reading of one token in one file are two groups, never one",
          got(r, "token", "certain") == [("references/", False), ("references/", True)])
    r = run("See references/brd-format.md, references/old-name.md, the references/ folder, "
            "references/handoff/test-writer.md, product-workflows/references/x.md, "
            "${CLAUDE_PLUGIN_ROOT}/references/y.md, docs/superpowers/z.md, Skill(skill: \"x\"), /brd-package and "
            "/product-workflows:brd-split.\n")
    check("plugin leakage stays certain: a bare references/<name>.md or references/, a family plugin's or "
          "reference's path, the plugin root, docs/superpowers/, Skill( and a family command written as one",
          [(t, c) for t, c in got(r, "token", "certain")] == [
              ("references/", True), ("CLAUDE_PLUGIN_ROOT", True), ("docs/superpowers/", True),
              ("Skill(skill:", True), ("/brd-package", True), ("/product-workflows:brd-split", True)]
          and [g["count"] for g in r["groups"]][0] == 6)
    r = run("- id: [CG#1]\n  evidence:\n    - path: docs/references/terminology.md\n    - src/references/dependencies.md:3\n"
            "    - path: web/references/handoff/\n    - app/references/upgrade:12\n  notes: src/references/brd-format.md\n",
            name="K-1-code-grounding.md")
    check("a segment that is no family plugin's before references/ is uncertain wherever it sits, though the rest "
          "names a family reference",
          got(r, "token", "certain", "lines") == [("references/", False, [3, 4, 5, 6, 7])])
    r = run("Cached: /workspace/.claude/plugins/cache/shipwright/workflows-core/1.109.2/references/brd-format.md, "
            "cache/m/product-workflows/3.95.0-rc.1/references/x.md and lib/1.2.0/references/x.java.\n")
    check("a version folder under a family plugin, the installed layout, counts as that plugin's segment; under "
          "another name it does not", got(r, "token", "certain", "count") == [
              (".claude/plugins/", True, 1), ("references/", True, 2), ("references/", False, 1)])
    r = run("Renamed: references/old-name, references/handoff/old-name, references/Brd-Format and "
            "references/api-guidelines/rest-api-guidelines/API Versioning.md.\n")
    check("outside an evidence path a bare references/ heading an extension-less path is certain, its case aside",
          got(r, "token", "certain", "count") == [("references/", True, 4)])
    r = run("Kept: references/cost-prices.yml, references/brd-format.txt, references/brd-format.md~ and "
            "references/accessibility.json.\n")
    check("a family name under another extension stays uncertain, as a customer's root file is",
          got(r, "token", "certain", "count") == [("references/", False, 4)])
    r = run("- id: [CG#1]\n  evidence:\n    - path: references/old-name\n    - path: references/Brd-Format\n",
            name="K-1-code-grounding.md")
    check("in an evidence path an extension-less name the family does not hold exactly, its case included, is "
          "uncertain", got(r, "token", "certain", "lines") == [("references/", False, [3, 4])])
    r = run("- id: [CG#1]\n  evidence:\n  - references/api-spec.md:7\n  - path: references/notes.md\n"
            "  commit: abc\n  notes: see references/notes.md\n- id: [CG#2]\n  claim: x\n", name="K-1-code-grounding.md")
    check("a compact evidence list -- entries at the key's own indent -- is read as the evidence path, and ends at "
          "the next key", got(r, "token", "certain", "lines") == [("references/", False, [3, 4]),
                                                                ("references/", True, [6])])
    r = run("Load it with workflows-core:\nreference, or Skill(\n  skill: x).\n")
    check("a namespace or a Skill( call ending its line is a hit",
          got(r, "token") == [("workflows-core:",), ("Skill(",)])
    r = run("The product-workflows plugin, workflows-core. Set $SPECS_PATH and ${DOCS_PATH}; it stopped with "
            "BRD_PACKAGE_DEAD_CITATION; Claude Opus 4.6 and Claude 3.5 Sonnet ran.\n")
    check("a family plugin's own name, a path variable of its and a stop id are certain; a model's name in words is not",
          got(r, "token", "class", "certain") == [
              ("product-workflows", "plugin-name", True), ("workflows-core", "plugin-name", True),
              ("$SPECS_PATH", "plugin-name", True), ("${DOCS_PATH", "plugin-name", True),
              ("BRD_PACKAGE_DEAD_CITATION", "plugin-name", True), ("Claude Opus 4.6", "model-id", False),
              ("Claude 3.5 Sonnet", "model-id", False)])
    r = run("Their .github/docs-workflows.yml, dev-workflows/x, PRD_DATABASE_URL, BRD_ID, DOCS_PATH, a prose-style text, "
            "Claude Monet and Claude 3 are no hit.\n")
    check("a path, a customer's PRD_ variable, a bare variable name and ordinary words are none of those", r["groups"] == [])
    r = run("Product-Workflows, /BRD-PACKAGE, Claude-Opus-5-6, claude opus 4.6, Opus 5.6 and "
            "product-workflows/scripts/bundle-scan.py.\n")
    check("neither case nor a path into a family plugin's folders hides a name; a model without its maker is uncertain",
          got(r, "token", "certain") == [("Product-Workflows", True), ("/BRD-PACKAGE", True), ("Claude-Opus-5-6", True),
                                         ("claude opus 4.6", False), ("Opus 5.6", False), ("product-workflows", True)])
    with tempfile.TemporaryDirectory() as d:
        d = os.path.realpath(d)
        os.mkdir(os.path.join(d, "real"))
        os.symlink(os.path.join(d, "real"), os.path.join(d, "link"))
        r = run("In %s/real/x and %s/link/x.\n" % (d, d), local_paths=[d + "//link"])
        check("--local-path is looked for as typed, made plain and by its real path",
              got(r, "token") == [(d + "/real",), (d + "/link",)])
    r = run("Ran in /srv/me/specs/PRD-1 and /srv/me/specs; not /srv/me/specs-old, x/srv/me/specs or /specs.\n",
            local_paths=["/srv/me/specs/", "/specs", ""])
    check("--local-path is found by its literal value; one of a single folder, which a route can equal, is not looked for",
          got(r, "token", "class", "certain", "count") == [("/srv/me/specs", "local-path", True, 2)])
    r = run("Per D12 and D3, not [DG#3], DEF#2 or 3D.\n")
    check("bare decision-row ids are hits, identifiers are not", got(r, "token") == [("D12",), ("D3",)])
    r = run("Ran on claude-opus-5-5[1m]; also claude-sonnet-4-6, claude-3-5-sonnet-20241022, claude-2.1.\n")
    check("model ids in every shape, with suffixes, are hits",
          got(r, "token") == [("claude-opus-5-5[1m]",), ("claude-sonnet-4-6",),
                              ("claude-3-5-sonnet-20241022",), ("claude-2.1",)])
    r = run("No bundle-20261012 date or abc1234 hash is a token.\n")
    check("a date and a hash are no hit", r["groups"] == [])
    cp = ["source/Customer BRD v2.md", "source/images/Q3 report.png"]
    r = run("See " + S + "3.4; source/Customer BRD v2.md › " + S + " 2 Monthly › " + S
            + " 2.1 D3 Columns`, and D4.\n## source/images/Q3 report.png\n", captured_paths=cp)
    check("a captured path with a space: its tail's opening section omitted, the rest of the tail placed",
          got(r, "token", "span") == [(S, "none"), (S, "locator-tail"), ("D3", "locator-tail"),
                                      ("D4", "none")] and r["omitted_locator_sections"] == 1)
    r = run("In source/Customer BRD v2.md › " + S + " 3 Totals, should D3 hold? Run /brd-package; see brd-reader.md.\n",
            captured_paths=cp)
    check("a certain command or agent name in a tail is placed as if no tail were there",
          got(r, "token", "span") == [("D3", "locator-tail"), ("/brd-package", "none"), ("brd-reader.md", "none")])
    r = run("source/other.md › " + S + " 2\n", captured_paths=cp)
    check("a source/ path naming no captured file is no locator",
          got(r, "token", "span") == [(S, "none")] and r["omitted_locator_sections"] == 0)
    inv = ("| id | text | source_anchor | defects |\n|---|---|---|---|\n"
           "| [BR#1] | Uses claude-sonnet-4-6 per D3 | " + S + " 2 Monthly | [DEF#1] |\n"
           "| [BR#2] | Net total per D4 | source/images/r.png › \"D5 total\" | |\n"
           "| [BR#3] | a \\| D6 inside | x | |\n")
    r = run(inv, name="K-1-brd-inventory.md", captured_paths=["source/images/r.png"])
    check("inventory text and anchor cells are placed, an anchor's opening section omitted",
          got(r, "token", "span", "image_row") == [
              ("claude-sonnet-4-6", "inventory-text", False), ("D3", "inventory-text", False),
              ("D4", "inventory-text", True), ("D5", "locator-tail", None), ("D6", "inventory-text", False)]
          and r["omitted_locator_sections"] == 1)
    led = ("| id | text | disposition | defects | evidence |\n|---|---|---|---|---|\n"
           "| [BR#1] | per D3 | unallocated | | |\n\nAfter the table, D9.\n")
    r = run(led, name="K-1-coverage-ledger.md")
    check("a ledger text cell is placed, text after the table is not",
          got(r, "token", "span", "image_row") == [("D3", "ledger-text", None), ("D9", "none", None)])
    r = run("Their D3 and claude-opus-5-5.\n", name="K-1-brief.md", captured=["K-1-brief.md"])
    check("every hit in a captured file is captured-file",
          got(r, "span") == [("captured-file",), ("captured-file",)])
    r = run("Ran on claude-opus-5-5. | [BR#1] | per D3 | unallocated | | |\n", name="P-2-x.md",
            prereq_keys=["P-2"])
    check("a prerequisite's file is flagged and its spans still computed",
          got(r, "token", "span", "prerequisite") == [("claude-opus-5-5", "none", True), ("D3", "none", True)])
    r = run("Their " + S + " 4.\n", name="P-2-brief.md", prereq_keys=["P-2"], captured=["P-2-brief.md"])
    check("a prerequisite's captured file is captured-file and prerequisite",
          got(r, "span", "prerequisite") == [("captured-file", True)])
    r = run("Ran on claude-opus-5-5.\n", name="P-22-x.md", prereq_keys=["P-2"])
    check("a key is a prefix only at a segment boundary", got(r, "prerequisite") == [(False,)])
    r = run("See K-1-notes" + S + "2.md, and " + S + " here; not K-1-D3-notes.md.\n",
            captured=["K-1-notes" + S + "2.md"])
    check("a hit inside a captured file's bundled name is a locator; -D3- in a name is no bare id",
          got(r, "token", "span") == [(S, "locator"), (S, "none")])
    r = run("D3 and D3\nD3\n")
    check("hits group by file, token and span with their lines",
          r["groups"] == [{"file": "K-1-doc.md", "token": "D3", "class": "decision-row", "span": "none",
                           "prerequisite": False, "image_row": None, "certain": True, "count": 3,
                           "lines": [1, 1, 2]}])
    r = run("D7\n", name="K-1-notes.MARKDOWN")
    check("a .markdown document is scanned", r["files"] == 1 and got(r, "token") == [("D7",)])
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "K-1-bad.md"), "wb") as f:
            f.write(b"\xff D3\n")
        try:
            scan([d], fam=fam)
            check("a file that is not UTF-8 is refused", False)
        except Refused:
            check("a file that is not UTF-8 is refused", True)
        try:
            r = got(scan([d], fam=fam, captured=["K-1-bad.md"]), "token", "span")
        except Refused as e:
            r = str(e)
        check("a captured one, which nobody may repair, is read all the same (%r)" % (r,), r == [("D3", "captured-file")])
        with open(os.path.join(d, "K-1-bad.md"), "wb") as f:
            f.write("Their D3 on claude-opus-5-6.\n".encode("utf-16"))
        check("and one saved as UTF-16 is read as UTF-16",
              got(scan([d], fam=fam, captured=["K-1-bad.md"]), "token") == [("D3",), ("claude-opus-5-6",)])
    try:
        scan(["/nonexistent/bundle-scan-selftest"], fam=fam)
        check("a missing path is refused", False)
    except Refused:
        check("a missing path is refused", True)
    with tempfile.TemporaryDirectory() as d:
        for p in ("plugins/a-workflows", "plugins/b"):
            os.makedirs(os.path.join(d, p, ".claude-plugin"))
            os.makedirs(os.path.join(d, p, "agents"))
        with open(os.path.join(d, "plugins/a-workflows/.claude-plugin/plugin.json"), "w") as f:
            f.write('{"name": "a-workflows"}')
        with open(os.path.join(d, "plugins/b/.claude-plugin/plugin.json"), "w") as f:
            f.write('{"name": "b"}')
        open(os.path.join(d, "plugins/b/agents/b-agent.md"), "w").close()
        os.makedirs(os.path.join(d, "cache/m/c/1.0/.claude-plugin"))
        with open(os.path.join(d, "cache/m/c/1.0/.claude-plugin/plugin.json"), "w") as f:
            f.write('{"name": "c"}')
        open(os.path.join(d, "plugins/b/agents/x.md"), "w").close()
        src = family(os.path.join(d, "plugins/a-workflows"))
        cache = family(os.path.join(d, "cache/m/c/1.0"))
        check("the family is read from the source tree and from the install cache",
              src["names"] == {"a-workflows", "b"} and src["agents"] == {"b-agent", "x"}
              and "c" in cache["names"])
    buf = io.StringIO()
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "K-1-a.md"), "w", encoding="utf-8") as f:
            f.write("D1\n")
        with contextlib.redirect_stdout(buf):
            code = main(["tokens", d])
    out = buf.getvalue()
    check("the command line prints one line of JSON and exits 0",
          code == 0 and out.count("\n") == 1 and json.loads(out)["groups"][0]["token"] == "D1")
    fam_here = family()
    check("this plugin's family is found", "product-workflows" in fam_here["names"]
          and "brd-package" in fam_here["commands"] and "brd-reader" in fam_here["agents"])
    citations_selftest(check)
    sets_selftest(check)
    place_selftest(check)
    findings_selftest(check)
    sources_selftest(check)
    homes_selftest(check)
    lists_selftest(check)
    clones_selftest(check)
    landed_selftest(check)
    print("SELFTEST " + ("PASS" if not failed else "FAIL") + " (%d cases, %d failed)" % (cases, failed))
    return 0 if not failed else 1


LISTS = {"home-paths": home_paths, "link-test": link_test, "data-links": data_links, "machine-folders": machine_folders}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="bundle-scan.py")
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    t = sub.add_parser("tokens")
    t.add_argument("paths", nargs="+")
    t.add_argument("--prereq-key", action="append", default=[])
    t.add_argument("--captured", action="append", default=[])
    t.add_argument("--captured-path", action="append", default=[])
    t.add_argument("--local-path", action="append", default=[])
    t.add_argument("--record")
    t.add_argument("--source-dir")
    t.add_argument("--prereq-copied", action="store_true")
    for name in LISTS:
        sub.add_parser(name).add_argument("--list", required=True)
    la = sub.add_parser("landed")
    la.add_argument("folder")
    la.add_argument("--key", required=True)
    la.add_argument("--specs")
    la.add_argument("--ref")
    fi = sub.add_parser("findings")
    fi.add_argument("file")
    fi.add_argument("--key", required=True)
    fi.add_argument("--source-dir", required=True)
    fi.add_argument("--corpus", action="append", default=[])
    fi.add_argument("--known-key", action="append", default=[])
    fi.add_argument("--local-path", action="append", default=[])
    c = sub.add_parser("citations")
    c.add_argument("bundle")
    c.add_argument("--key", required=True)
    c.add_argument("--prereq-key", action="append", default=[])
    c.add_argument("--copied-key", action="append", default=[])
    c.add_argument("--captured", action="append", default=[])
    c.add_argument("--captured-path", action="append", default=[])
    c.add_argument("--source-basename", action="append", default=[])
    c.add_argument("--manifest")
    c.add_argument("--known-key", action="append", default=[])
    c.add_argument("--prereq-aux", action="append", default=[])
    c.add_argument("--prereq-source", action="append", default=[])
    c.add_argument("--record")
    pl = sub.add_parser("place")
    pl.add_argument("bundle")
    pl.add_argument("--key", required=True)
    pl.add_argument("--source-dir", required=True)
    pl.add_argument("--brd-dir", required=True)
    pl.add_argument("--plan")
    pl.add_argument("--record")
    pl.add_argument("--prereq", action="append", default=[])
    pl.add_argument("--reserve", action="append", default=[])
    pl.add_argument("--dry-run", action="store_true")
    de = sub.add_parser("declare")
    de.add_argument("bundle")
    de.add_argument("--specs", required=True)
    de.add_argument("--set", required=True)
    de.add_argument("--out", required=True)
    pa = sub.add_parser("pack")
    pa.add_argument("bundle")
    pa.add_argument("--set", required=True)
    pa.add_argument("--out", required=True)
    s = sub.add_parser("sets")
    s.add_argument("bundle")
    s.add_argument("--key", required=True)
    s.add_argument("--date", required=True)
    s.add_argument("--manifest", required=True)
    s.add_argument("--note", required=True)
    s.add_argument("--unreviewed-prereq", action="append", default=[])
    s.add_argument("--source", action="append", default=[])
    s.add_argument("--record")
    s.add_argument("--set")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if a.cmd not in LISTS and a.cmd not in ("tokens", "findings", "citations", "sets", "place", "landed", "declare", "pack"):
        ap.print_usage(sys.stderr)
        return 2
    try:
        if a.cmd == "place":
            result = place(a.bundle, a.key, a.source_dir, a.brd_dir, a.plan, a.prereq, a.reserve, a.dry_run)
            if a.record:
                try:
                    with open(a.record, "w", encoding="utf-8") as fh:
                        json.dump(result, fh, ensure_ascii=False)
                except OSError as e:
                    raise Refused("cannot write the record " + a.record + ": " + e.__class__.__name__)
        elif a.cmd == "declare":
            result = declare(a.bundle, a.specs, a.out, a.set)
        elif a.cmd == "pack":
            result = pack(a.bundle, a.set, a.out)
        elif a.cmd == "sets":
            result = sets(a.bundle, a.key, a.date, a.manifest, a.note, a.unreviewed_prereq, a.source, a.record, a.set)
        elif a.cmd == "landed":
            if (a.specs is None) != (a.ref is None):
                raise Refused("landed takes --specs and --ref together, or neither")
            result = landed(a.folder, a.key, a.specs, a.ref)
        elif a.cmd in LISTS:
            try:
                result = LISTS[a.cmd](_list(a.list))
            except ValueError as e:  # a name no file system takes
                raise Refused("an entry names no file that can be read: " + e.__class__.__name__)
        elif a.cmd == "findings":
            result = findings(a.file, a.key, a.source_dir, a.corpus, a.known_key, a.local_path)
        elif a.cmd == "citations":
            sources = []
            for v in a.prereq_source:
                k, sep, d = v.partition("=")
                if not sep or not k or not d:
                    raise Refused("--prereq-source takes KEY=DIR, not " + v)
                sources.append((k, d))
            cap, cap_paths, bases, aux = _from_record(a.record)
            result = citations(a.bundle, a.key, a.prereq_key, a.copied_key, a.captured + cap,
                               a.captured_path + cap_paths, a.source_basename + bases, a.manifest, a.known_key,
                               a.prereq_aux + aux, prereq_sources=sources)
        else:
            cap, cap_paths, _, _ = _from_record(a.record)
            only = None
            if a.prereq_copied:
                if a.record is None:
                    raise Refused("--prereq-copied reads what --record names, and none was given")
                rec = _record(a.record)
                if rec.get("refused") or rec.get("pointers"):
                    raise Refused("--prereq-copied: the record names no copy, since place refused an entry or met a git-lfs pointer")
                only = {c["path"] for c in rec.get("copied", []) if c.get("kind") == "prerequisite"}
            result = scan(a.paths, a.prereq_key, a.captured + cap, a.captured_path + cap_paths,
                          local_paths=a.local_path, source_dir=a.source_dir, only=only)
    except Refused as e:
        print("bundle-scan.py: " + str(e), file=sys.stderr)
        return 2
    line = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
    try:
        line.encode("utf-8")
    except UnicodeEncodeError:  # a stray entry's name that is no UTF-8
        line = json.dumps(result, separators=(",", ":"))
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
