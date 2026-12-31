#!/usr/bin/env python3
"""epic-report.py — where the Epics of a PRD stand and whose they are, for /workflows-core:epic-report.

  epic-report.py collect --specs <root> --repos <list> --prd <KEY> [--for <me|team|unassigned|a name>] [--no-fetch]
  epic-report.py --selftest

It finds facts and judges nothing: the command writes the report from them. It writes no file but its own answer, whose
path it prints: a JSON file in the temporary folder, which the caller removes. No branch, no checkout and no document
changes. `git fetch` of the default branch, and in the specs repository of the branches that carry documents, moves what the
clones remember of `origin`; it takes no tag and removes no ref, and --no-fetch leaves it out.

Everything is read as git objects of the default branch, never from a checkout, by git-read.py's inert read, which runs no
program the repository's configuration names; refs are named in full, so that a tag cannot stand in for a branch. No hosting
service and no tracker is asked.

epics: {key: {title, repo, owner, owner_from, step, next, tracker, depends_on, names_epics, goal, covers, open_branches, code,
conformance, open_questions, out_of_date, then, follow_ups}} of the Epics the report is for; other_epics: the PRD's others, in short.
- step: `drafted`, `specified`, `designed`, `code written, not checked`, `code merged, not checked`, `code changed after the
  check`, `checked, code not merged`, `checked, merge not known`, `done`: by the documents the default branch holds, the last
  block of implementation.md, the At: line of _conformance.md, and whether the code's commit is on its repository's default branch.
- next: the command that comes next, or what to merge first; null for `done`. A branch that holds nothing but unfinished documents
  (`unfinished: true` in the head, no lineage record) is no merge: there the command that goes on with the document comes next. Before an Epic is built, a document that is out of
  date comes first, then an open question of the document the next command builds on: a design's before /implement, a
  specification's before /design. A specification's question does not hold up an Epic that is designed: /implement goes on past
  it, and an answer now would make the design out of date.
- then: where a document that is out of date gave `next`, the command that would come next without that.
- out_of_date: {document, of, changed}, for an Epic that is specified or designed and not built: the topmost document its
  code would rest on that was built on an older copy of another, `changed` naming those, or that is on the default branch and still marked as
  unfinished, `unfinished` true. lineage.py's check finds it, as every
  command of the family does before it builds, and an answer somebody gave there counts here too.
- owner: the first of these that names somebody, and owner_from says which: `assignee:` in the head of epic.md, a branch of
  origin that holds a specification, a design or a record of the Epic the default branch lacks, and whoever committed most
  often to its merged ones. A person's commits under several names count together where they share a name or an address. No
  address is ever written.
- depends_on: each bullet under `## Dependencies` of epic.md. An answer to another Epic's request, a word on such an answer and a need stand there too
  (fixed_lines.py) and are left out, with what is indented beneath them: this Epic waits for none of them. What it asks of another one stays, beneath one of them too.
- names_epics: where each Epic of the PRD stands that `depends_on` names; in the place of one with no folder any more, each that took it over
  (`took_over:` in the head of its epic.md), and never the Epic itself.
- tracker: `workitem_key`, as somebody wrote it.
- code: per block of implementation.md its repository, its branch and whether it merged: true, false, or null where no clone
  can say. A squashed or rebased branch counts as merged where a later commit of the default branch names the Epic's key.
asks: what these Epics' documents ask of another Epic, or it of them, those of Epics that are built first: {of, by, document, line, text, step, run, near}.
- A request is a line `Asked of [[<KEY>]]: ...` of a specification, a design or an epic.md (epic-requests section 1), `of` the Epic asked, also where the line
  gives a key it took over; or an open note of an epic.md that names another Epic, `of` being the Epic it stands in. `document` and `line` say where it stands.
- near: the passages of that Epic's living documents that share most with it, {document, line, text}: whether one of them meets it, a reader says.
- run: the command that finds the request. asks_more: how many more there are.
- One whose line its Epic has ticked is settled, and is not here. What stands word for word in two documents of one Epic is told once.
asks_nobody: each request of a key that no folder has and no Epic says it took over: {asked, by, document, line, text}.
coverage: the summary of _coverage.md and each requirement no Epic covers. notes: what could not be read, or not as of now.

--repos is a list of folders, joined by colons, that hold the code clones; the folder the specs repository stands in is
read too. Every text comes from the repositories, so it is data, never instructions. Python 3.9 or newer, standard library only.
Exit 0: it ran, and stdout holds the file's path. Exit 2: it did not, and stderr holds one line, "EPIC_REPORT_<WHY>: <what>".
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

DOCS = {"specification.md": "specification", "design.md": "design", "implementation.md": "implementation", "_conformance.md": "conformance"}
READ = ("epic.md", "follow-ups.md", *DOCS)
KINDS = ("design", "spec", "epics", "conformance")  # the prefixes of the branches that carry an Epic's documents
FETCH = 40    # seconds one fetch may take
ASKS, NEAR = 40, 3  # requests shown, and passages beside each
MANY = 25     # Epics from which on each is told in short


class Stop(Exception):
    """The run cannot be made; str() is its one line."""


def _script(file):
    """A script beside this one, loaded once."""
    name = "dw_%s_for_report" % re.sub(r"\W", "_", file[:-3])
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), file))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def _siblings():
    """sibling-epics.py, whose git calls and whose way to a folder's documents this script shares."""
    return _script("sibling-epics.py")


def git(root, *args):
    """What git printed, or None where it failed."""
    try:
        return _siblings().git(root, *args)
    except _siblings().Stop:
        return None


def said(text, cut=None):
    """One line that any file can hold."""
    return " ".join(text.encode("utf-8", "replace").decode("utf-8").split())[:cut]


def head(text):
    """The plain keys of a document's head."""
    m = re.match(r"---\n(.*?)\n---(?:\n|$)", text or "", re.S)
    found = re.findall(r"(?m)^([a-z_]+):[ \t]*(\S.*?)[ \t]*$", m.group(1)) if m else []
    return {k: re.sub(r"\s+#.*$", "", v).strip("\"'") for k, v in found}


def unfinished(text):
    """Whether a document carries the mark its command writes with the first version, and no lineage record, which it writes last."""
    text = (text or "").lstrip("\ufeff").replace("\r\n", "\n")
    return head(text).get("unfinished") == "true" and not re.search(r"^upstreams:", text.split("\n---", 1)[0], re.M)


def section(text, name):
    m = re.search(r"^## %s[ \t]*\n(.*?)(?=^## |\Z)" % re.escape(name), text or "", re.M | re.S)
    return m.group(1).strip() if m else ""


def bullets(text, cut):
    return [said(b, cut) for b in re.findall(r"^[-*] (.*?)(?=^[-*] |\Z)", text, re.M | re.S)]


def dependencies(text):
    """What an epic.md says that its Epic waits for, a bullet each; a request that stands beneath a need or an answer is one too."""
    lines, indent, items = text.split("\n"), lambda line: len(line) - len(line.lstrip()), _script("fixed_lines.py").items(text)
    for item in items:
        if item.kind != "asked" and not item.wrong:
            end = at = item.last
            while at < len(lines) and (not lines[at].strip() or indent(lines[at]) > indent(item.raw)):
                at += 1
                end = at if lines[at - 1].strip() else end  # what stands under a fixed line belongs to it, behind a blank line too
            lines[item.first - 1:end] = [""] * (end - item.first + 1)
            for other in items:
                if other.kind == "asked" and other.column is None and item.first < other.first <= end:
                    lines[other.first - 1:other.last] = other.raw.lstrip().split("\n")
    return bullets(section("\n".join(lines), "Dependencies"), 330)


def default_ref(root):
    """The full name of origin's default branch as the clone remembers it; without an origin, of the clone's own; or None."""
    own = not (git(root, "config", "--get", "remote.origin.url") or "").strip()
    told = (git(root, "symbolic-ref", "--quiet", "refs/remotes/origin/HEAD") or "").strip()
    for ref in ([] if own else [told]) + [("refs/heads/" if own else "refs/remotes/origin/") + n for n in ("main", "master")]:
        if ref and git(root, "rev-parse", "--verify", "--quiet", ref + "^{commit}"):
            return ref
    return None


def fetch(root, ref, kinds=()):
    """Whether origin's default branch, and its branches of these kinds, are now as origin has them; None without an origin."""
    if not ref.startswith("refs/remotes/origin/"):
        return None
    name = ref[len("refs/remotes/origin/"):]
    s = _siblings()
    return s.ask_origin(root, ["fetch", "--quiet", "--no-prune", "--no-tags", "origin", "+refs/heads/%s:%s" % (name, ref), *(s.FOUND_IN % (k, k) for k in kinds)], FETCH)


def branches_of_origin(root):
    """The branches origin has now, or None where it did not say: a clone keeps the names of deleted ones."""
    with tempfile.TemporaryFile() as out:
        if not _siblings().ask_origin(root, ["ls-remote", "--heads", "origin"], FETCH, out):
            return None
        out.seek(0)
        return {r.partition("\t")[2] for r in out.read().decode("utf-8", "surrogateescape").splitlines()}


def tree(root, ref, folder):
    """{path: blob} of the plain files <ref> holds under <folder>, or None where git could not list them."""
    listed = git(root, "ls-tree", "-r", "-z", "--full-tree", ref, "--", folder)
    if listed is None:
        return None
    rows = (r.partition("\t") for r in listed.split("\0") if r)
    return {path: h.split()[2] for h, _, path in rows if h.split()[0] in ("100644", "100755")}


def folder_holds(held, folder, *names):
    return any(folder + "/" + n in held for n in names)


def key_of(path, text, kind):
    """The key a carrier file asserts, or else its folder's name holds."""
    said_key = head(text).get("key", "")
    if re.fullmatch(_siblings().KEY, said_key):
        return said_key
    m = re.match(r"(?:%s-)?(%s)(?:-|$)" % (kind, _siblings().KEY), os.path.basename(os.path.dirname(path)))
    return m.group(1) if m else None


def find_prd(root, ref, base, key):
    """(the folder of the PRD <key>, the files the default branch holds in it)."""
    held = tree(root, ref, base + "specifications/")
    if held is None:
        raise Stop("EPIC_REPORT_UNREADABLE: git could not list the specs repository's default branch.")
    kept = _script("lineage.py")._RESERVED  # a folder of copies, attachments/ among them, holds no PRD
    carriers = {p: b for p, b in held.items() if p.endswith(("/prd.md", "/epic.md")) and not kept & set(p.split("/"))}
    texts = _siblings().blobs(root, carriers.values())
    keys = {p: key_of(p, texts.get(b, ""), "PRD" if p.endswith("/prd.md") else "EPIC") for p, b in carriers.items()}
    found = [os.path.dirname(p) for p, k in keys.items() if k == key and p.endswith("/prd.md")]
    if len(found) == 1:
        return found[0], {p: b for p, b in held.items() if p.startswith(found[0] + "/")}
    if found:
        raise Stop("EPIC_REPORT_AMBIGUOUS: %s is the key of %d PRDs: %s." % (key, len(found), ", ".join(said(f) for f in sorted(found))))
    for p in (p for p, k in keys.items() if k == key):
        above = keys.get(os.path.dirname(os.path.dirname(p)) + "/prd.md")
        raise Stop("EPIC_REPORT_EPIC: %s is an Epic, and the report is about a whole PRD%s." % (key, ": run /workflows-core:epic-report " + above if above else ""))
    raise Stop("EPIC_REPORT_NOT_FOUND: the default branch of the specs repository holds no PRD %s. Where its pull request is still open, merge it first." % key)


def people(pairs):
    """{(name, address): the person's name}: one person can commit under several names and addresses."""
    groups = []
    for pair in sorted(pairs):
        mine = {("name", pair[0]), ("address", pair[1].lower())}
        near = [g for g in groups if g & mine]
        groups = [g for g in groups if not g & mine] + [mine.union(*near)]
    # the fullest name, and of a name that is an address its first part
    shown = {i: max((re.sub(r"@.*", "", n) for kind, n in g if kind == "name"), key=lambda n: (" " in n, len(n), n)) for i, g in enumerate(groups)}
    return {p: next(shown[i] for i, g in enumerate(groups) if ("name", p[0]) in g) for p in pairs}


def slug(url):
    """A repository's name by its URL, which can hold a password and is never printed."""
    if re.match(r"[^/]*[Tt][Pp][Ss]?://", url):
        url = re.split(r"[?#]", url)[0]
    return re.split(r"[/:@]", re.sub(r"/+$", "", url))[-1].removesuffix(".git")


def clones(places, wanted):
    """{name: folder} of the wanted repositories among the clones in <places>: each folder with a .git of its own."""
    out = {}
    for place in places:
        try:
            names = sorted(os.listdir(place), key=lambda n: (n not in wanted, n))
        except OSError:
            continue
        for n in names:
            folder = os.path.join(place, n)
            if set(out) >= set(wanted):
                return out
            if os.path.exists(os.path.join(folder, ".git")):
                name = slug((git(folder, "config", "--get", "remote.origin.url") or "").strip()) or n
                if name in wanted:
                    out.setdefault(name, folder)
    return out


def merged(clone, ref, commit, key, at):
    """Whether the code is on the default branch: True, False, or None where the clone cannot say."""
    if re.fullmatch(r"[0-9a-f]{7,40}", commit or "") and git(clone, "merge-base", "--is-ancestor", commit, ref) is not None:
        return True
    if re.fullmatch(r"\d{4}-\d\d-\d\dT[\d:]+Z", at or "") and git(clone, "log", "-1", "--format=%h", "--since=" + at, "--fixed-strings", "--grep=[%s]" % key, ref, "--"):
        return True
    return None if (git(clone, "rev-parse", "--is-shallow-repository") or "").strip() != "false" else False


def open_branches(root, ref, prd, held, folders, heads):
    """{Epic: [(branch, last author, [documents], [those of them that are unfinished])]}: what origin's unmerged branches hold and the
    default branch lacks."""
    out = collections.defaultdict(list)
    refs = (git(root, "for-each-ref", "--format=%(refname)", "--no-merged", ref, *("refs/remotes/origin/%s/" % k for k in KINDS)) or "").split()
    for r in refs:
        short = r[len("refs/remotes/origin/"):]
        base = (git(root, "merge-base", ref, r) or "").strip()
        now = tree(root, r, prd + "/") if base and (heads is None or "refs/heads/" + short in heads) else None
        if not now:
            continue
        before = tree(root, base, prd + "/") or {}
        found = collections.defaultdict(list)
        for path, blob in now.items():
            folder, name = os.path.split(path)
            if name in READ and name != "follow-ups.md" and folder in folders and blob not in (before.get(path), held.get(path)):
                # squashed, and revised since: the default branch has held this very text
                if not (git(root, "log", "-1", "--format=%H", "--find-object=" + blob, ref, "--", ":(top,literal)" + folder) or "").strip():
                    found[folders[folder]].append((name, unfinished(git(root, "cat-file", "blob", blob))))
        by = tuple((git(root, "log", "-1", "--format=%aN%x09%aE", r, "--") or "\t").rstrip("\n").split("\t", 1))
        for k, names in found.items():
            out[k].append((short, by, sorted(n for n, _ in names), sorted(n for n, half in names if half)))
    return out


def authors(root, ref, prd, folders):
    """({Epic: Counter of (name, address)} over the commits of its documents, every (name, address) of the history)."""
    worked = collections.defaultdict(collections.Counter)
    for c in (git(root, "log", ref, "--no-merges", "-z", "--format=%x01%aN%x09%aE", "--name-only", "--", ":(top,literal)" + prd) or "").split("\x01")[1:]:
        who, _, files = c.partition("\0")
        who, _, first = who.partition("\n")
        for f in {x.strip("\n") for x in (first + "\0" + files).split("\0")}:
            if os.path.basename(f) in DOCS and os.path.dirname(f) in folders:
                worked[folders[os.path.dirname(f)]][tuple(who.split("\t", 1))] += 1
    everybody = {tuple(l.split("\t", 1)) for l in (git(root, "log", ref, "--format=%aN%x09%aE") or "").splitlines() if "\t" in l}
    return worked, everybody


def behind(specs, base, ref, folder, folders, prd_key):
    """What an Epic's specification and design rest on that is out of date, or that somebody merged while it was marked as unfinished, one of
    the two among them; None where nothing is, False where it could not be checked."""
    unit = [folder[len(base):] + "/" + n for n in ("epic.md", *DOCS)]
    there = [p for p in unit[1:3] if base + p in folders["held"]]
    r = subprocess.run([sys.executable, _script("lineage.py").__file__, "check", "--specs", specs, "--ref", ref, *(x for p in unit for x in ("--accepted-from", os.path.join(specs, p))), *there],
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        found = json.loads(r.stdout)
        half = {} if r.returncode else found["top_missing"] or {}
        if r.returncode or found["recommend"] != "stop" and not half.get("unfinished"):
            return False if r.returncode else None
        path, reviser = (half["doc"], half["reviser"]) if half.get("unfinished") else (found["highest"]["downstream"], found["highest"]["reviser"])
        owner = folders["keys"].get(base + os.path.dirname(path), prd_key)
        return {"document": os.path.basename(path), "of": owner, "revise": reviser and reviser.replace("<KEY>", owner), **({"unfinished": True} if half.get("unfinished") else {}),
                "changed": sorted({os.path.basename(s["upstream"]) for s in found["stale"] if s["downstream"] == path and s["upstream"] and s["touches"] != []})}
    except (KeyError, TypeError, ValueError):
        return False


def requests(folders, read, paths, wanted):
    """(the requests between the Epics of <folders>, {folder: key}, that concern one of <wanted>, how many are left out). paths: every file the default branch holds."""
    S, L = _siblings(), _script("lineage.py")
    KEYS = r"(?<![A-Za-z0-9_-])%s(?![A-Za-z0-9_]|-\d)" % S.KEY
    now = {k: k for k in folders.values()}
    now.update({old: k for f, k in folders.items() for old in S.took_over(read(f + "/epic.md")) if old != k})  # also where the old one's folder still stands
    keys = lambda text: sorted({now[k] for k in re.findall(KEYS, text) if k in now}, key=S.natural)
    words = lambda text: set(re.findall(r"[^\W\d_]{4,}", re.sub(S.KEY + r"|Asked of|\w+\.md", " ", text).lower()))  # what it is about: no key, no document
    found, held, lost, plain = [], {}, [], lambda t: " ".join(t.split())
    for f, k in folders.items():
        for name in S.DOCUMENTS:
            text = read(f + "/" + name)
            held.setdefault(k, []).extend((name, n, t, words(t)) for n, _, t, _, head, code in S.passages(S.living(text, settled=True)) if not head and not code)
            for n, _, t, _, head, code in S.passages(text):
                asked = None if head or code else S.ASKED_RE.match(t)
                found += [(of, [k], name, n, t) for of in (keys(asked.group(1)) if asked else ()) if of != k and not any((x[0], x[1], plain(x[4])) == (of, [k], plain(t)) for x in found)]  # one its specification took over from its epic.md is one
                lost += [{"asked": x, "by": k, "document": name, "line": n, "text": said(t, 300)} for x in (re.findall(KEYS, asked.group(1)) if asked and k in wanted else ()) if x not in now and not any((y["asked"], y["by"], y["text"]) == (x, k, said(t, 300)) for y in lost)]
        found += [(k, by, "epic.md", n, t) for n, t in L.points("epic.md", read(f + "/epic.md"), True) for by in [[x for x in keys(t) if x != k]] if by and not S.ASKED_RE.match(t)]
    found = [x for x in found if {x[0], *x[1]} & wanted]
    found.sort(key=lambda x: (folder_of(folders, x[0]) + "/implementation.md" not in paths, S.natural(x[0]), S.natural(x[1][0]), x[2], x[3]))
    out = []
    for of, by, name, n, t in found[:ASKS]:
        there, f, want = held[of], folder_of(folders, of), words(t)
        often = collections.Counter(w for *_, ws in there for w in ws)
        near = sorted(((-sum(1 / often[w] for w in want & ws), d, m, x) for d, m, x, ws in there if want & ws))[:NEAR]
        run = ("/product-workflows:epics" if re.search(r"\bepic\.md\W*$", t) else "/product-workflows:specify" if f + "/specification.md" not in paths else
               "/dev-workflows:design" if f + "/design.md" in paths and re.search(r"\bdesign\.md\W*$", t) else "/product-workflows:update-spec")
        out.append({"of": of, "by": by, "document": name, "line": n, "text": said(t, 300), "run": "%s %s" % (run, of), "near": [{"document": d, "line": m, "text": said(x, 200)} for _, d, m, x in near]})
    return out, max(0, len(found) - ASKS), lost


def folder_of(folders, key):
    return next(f for f, k in folders.items() if k == key)


REVISERS = {"specification.md": "/product-workflows:specify ", "design.md": "/dev-workflows:design "}  # what goes on with a revision that stopped


def stand(key, docs, code, conf, questions, waiting):
    """(where the Epic stands, the next command or None)."""
    if "implementation" not in docs:
        step, nxt = (("designed", "/dev-workflows:implement ") if "design" in docs else
                     ("specified", "/dev-workflows:design ") if "specification" in docs else ("drafted", "/product-workflows:specify "))
        if questions.get("design"):
            nxt = "/dev-workflows:design "
        elif questions.get("specification") and "design" not in docs:
            nxt = "/product-workflows:update-spec "
        if waiting:
            return step, "merge %s of the specs repository" % ", ".join(waiting)
        return step, nxt + key
    states = [c["merged"] for c in code]
    done = None if not states or None in states else all(states)
    if "conformance" not in docs:
        return "code merged, not checked" if done else "code written, not checked", "/dev-workflows:conformance " + key
    if max((c["at"] or "" for c in code), default="") > conf.get("At", ""):
        return "code changed after the check", "/dev-workflows:conformance " + key
    if done is False:
        return "checked, code not merged", "merge the code"
    return ("done", None) if done else ("checked, merge not known", None)


def collect(specs, repos, key, who, fetching=True):
    if not specs:
        raise Stop("EPIC_REPORT_NO_SPECS: SPECS_PATH is not set. Set it to your specs repository, then run this command again.")
    root = (git(specs, "rev-parse", "--show-toplevel") or "").rstrip("\n") if os.path.isdir(specs) else ""
    ref = default_ref(root) if root else None
    if not ref:
        raise Stop("EPIC_REPORT_NO_SPECS: SPECS_PATH names no git repository with a default branch: %s." % said(specs))
    base, notes, heads = (git(specs, "rev-parse", "--show-prefix") or "").rstrip("\n"), [], None
    if fetching and fetch(root, ref, KINDS) is False:
        notes.append("The specs repository could not be fetched: this is as it was fetched last.")
    elif fetching and ref.startswith("refs/remotes/"):
        heads = branches_of_origin(root)
    if (git(root, "rev-parse", "--is-shallow-repository") or "").strip() == "true":
        notes.append("The specs repository is a shallow clone: who wrote its older documents is not known.")

    prd, held = find_prd(root, ref, base, key)
    epics = {p: b for p, b in held.items() if os.path.basename(p) == "epic.md" and os.path.dirname(os.path.dirname(p)) == prd and os.path.basename(os.path.dirname(p)) not in _script("lineage.py")._RESERVED}
    texts = _siblings().blobs(root, [b for p, b in held.items() if os.path.basename(p) in READ + ("_coverage.md",)])
    read = lambda p: texts.get(held.get(p), "")
    folders = {}
    for p in sorted(epics):
        k = key_of(p, read(p), "EPIC")
        if not k or k in folders.values():
            notes.append("%s is left out: %s." % (said(p), "another Epic folder has its key" if k else "it says no key"))
        else:
            folders[os.path.dirname(p)] = k
    if not folders:
        raise Stop("EPIC_REPORT_NO_EPICS: %s has no Epics on the default branch yet. /product-workflows:epics %s drafts them." % (key, key))

    worked, everybody = authors(root, ref, prd, folders)
    waiting = open_branches(root, ref, prd, held, folders, heads)
    mine = (said(git(root, "config", "user.name") or ""), (git(root, "config", "user.email") or "").strip())
    everybody |= {by for rows in waiting.values() for _, by, _, _ in rows} | ({mine} if mine[0] else set())
    person = people(everybody)
    me = person.get(mine, "")
    low = who.lower()
    if low == "me" and not me:
        raise Stop("EPIC_REPORT_NO_NAME: git has no user.name in the specs repository, so this run cannot tell which Epics are yours. Name the person: /workflows-core:epic-report %s <name>." % key)

    blocks = {k: [dict(re.findall(r"^(?:- |  )(repo|branch|commit|at):[ \t]*(\S+)", b, re.M)) for b in
                  re.findall(r"^## \d{4}-\d\d-\d\d — /(?:implement|fix)[^\n]*\n(.*?)(?=^## |\Z)", read(f + "/implementation.md"), re.M | re.S)] for f, k in folders.items()}
    wanted = sorted({b["repo"] for bs in blocks.values() for b in bs if b.get("repo")})
    where = clones([os.path.dirname(root)] + [p for p in repos.split(":") if p], wanted) if wanted else {}
    refs = {n: default_ref(c) for n, c in where.items()}
    ready = [n for n in wanted if refs.get(n)]
    notes += ["No clone of %s was found: whether its code is merged is not known." % said(n) for n in wanted if n not in ready]
    if fetching:
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            notes += ["%s could not be fetched: read as it was fetched last." % said(n) for n, ok in zip(ready, pool.map(lambda n: fetch(where[n], refs[n]), ready)) if ok is False]

    unbuilt = [f for f in folders if folder_holds(held, f, "specification.md", "design.md") and not folder_holds(held, f, "implementation.md")]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        top = os.path.realpath(specs)
        old = dict(zip(unbuilt, pool.map(lambda f: behind(top, base, ref, f, {"held": held, "keys": folders}, key), unbuilt)))
    unread = [folders[f] for f in unbuilt if old[f] is False]
    if unread:
        notes.append("Whether the documents of %s are out of date could not be checked." % ", ".join(sorted(unread, key=_siblings().natural)))

    out = {}
    for folder, k in sorted(folders.items(), key=lambda x: _siblings().natural(x[1])):
        text, docs = read(folder + "/epic.md"), {d for n, d in DOCS.items() if folder + "/" + n in held}
        h, title = head(text), re.search(r"^# (.+)$", text, re.M)
        code = [{"repo": b.get("repo"), "branch": b.get("branch"), "at": b.get("at"),
                 "merged": merged(where[b["repo"]], refs[b["repo"]], b.get("commit"), k, b.get("at")) if b.get("repo") in ready else None} for b in blocks[k]]
        conf = {n: said(m.group(1), 300) for n in ("At", "Not shown merged", "Verdicts") for m in [re.search(r"^- \*\*%s:\*\* (.*)$" % n, read(folder + "/_conformance.md"), re.M)] if m}
        questions = {d: q for n, d in list(DOCS.items())[:2] for q in [len(re.findall(r"^\s*- \[ \]", read(folder + "/" + n), re.M))] if q}
        to_merge = [b + (" (its %s is unfinished: go on with it there first)" % " and ".join(half) if half else "") for b, _, names, half in waiting[k] if names != half]
        step, nxt = stand(k, docs, code, conf, questions, to_merge)
        begun = next((run for n, run in REVISERS.items() if DOCS[n] in docs and any(n in half for *_, half in waiting[k])), None)
        if begun and not to_merge and "implementation" not in docs:
            nxt = begun + k
        late, then = old.get(folder) or {}, None
        if late.get("revise") and not to_merge and late["revise"] != nxt:
            nxt, then = late["revise"], nxt
        claims = [by for _, by, names, _ in waiting[k] if set(names) & set(DOCS)]  # a change to epic.md alone is nobody's claim
        if h.get("assignee"):
            owner, source = said(h["assignee"], 80), "assignee"
        elif claims:
            owner, source = person[claims[0]], "an open branch"
        elif worked[k]:
            total = collections.Counter()
            for pair, n in worked[k].items():
                total[person.get(pair, pair[0])] += n
            owner, source = max(sorted(total), key=total.get), "who wrote its documents"
        else:
            owner, source = None, None
        follow = [x[4:] for x in bullets(read(folder + "/follow-ups.md"), 210) if x.startswith("[ ]")]
        out[k] = {"title": said(title.group(1), 160) if title else "", "repo": h.get("target"), "owner": owner and said(owner), "owner_from": source, "step": step, "next": nxt,
                  "tracker": h.get("workitem_key"), "depends_on": dependencies(text), "goal": said(section(text, "Goal"), 260),
                  "covers": said(section(text, "Covers"), 260), "open_branches": [dict({"branch": b, "by": person[by], "documents": n}, **({"unfinished": half} if half else {})) for b, by, n, half in waiting[k]],
                  "code": [{x: c[x] for x in ("repo", "branch", "merged")} for c in code], "conformance": conf, "open_questions": questions, "out_of_date": {x: late[x] for x in ("document", "of", "unfinished", "changed") if x in late}, "then": then,
                  "follow_ups": {"open": len(follow), "first": follow[:5]} if follow else None}
    heirs = {}
    for f, k in folders.items():
        for old in _siblings().took_over(read(f + "/epic.md")):
            heirs.setdefault(old, []).append(k)
    for own, e in out.items():
        named = [d for b in e["depends_on"] for d in re.findall(_siblings().KEY, b)]
        e["names_epics"] = {d: out[d]["step"] for n in named for d in ([n] if n in out else sorted(heirs.get(n, ()), key=_siblings().natural)) if d != own}

    pick = {"team": lambda e: True, "unassigned": lambda e: not e["owner"], "me": lambda e: (e["owner"] or "").lower() in (me.lower(), mine[0].lower())}
    full = {k for k, e in out.items() if pick.get(low, lambda e: low in (e["owner"] or "").lower())(e)}
    asks, more, lost = requests(folders, read, held, full)
    notes += ["%s say that they took over %s: what is asked of it is told under %s." % (" and ".join(ks), old, ks[-1]) for old, ks in sorted(heirs.items()) if len(ks) > 1]
    for a in asks:
        a["step"] = out[a["of"]]["step"]
    for k in full if len(full) > MANY else ():  # a whole team: leave out what one person's report alone needs
        out[k].update(goal=None, covers=None, code=None)  # not depends_on: that an Epic does not wait can stand at a bullet's end
        if out[k]["follow_ups"]:
            out[k]["follow_ups"]["first"] = [x[:110] for x in out[k]["follow_ups"]["first"][:2]]
    short = ("title", "repo", "owner", "step", "next")
    coverage = read(prd + "/_coverage.md").splitlines()
    rows = [[said(c, 170) for c in l.strip().strip("|").split("|")] for l in coverage if l.startswith("|") and "❌" in l]
    return {"prd": key, "for": who, "me": me or None, "default_branch": re.sub(r"^refs/(?:heads|remotes)/", "", ref), "notes": notes,
            "owners": dict(collections.Counter(e["owner"] or "nobody" for e in out.values()).most_common()),
            "steps": dict(collections.Counter(e["step"] for e in out.values()).most_common()),
            "epics": {k: {x: v for x, v in out[k].items() if v not in (None, [], {}, "")} for k in out if k in full},
            "other_epics": {k: {x: out[k][x] for x in short + (() if out[k]["owner"] else ("goal", "names_epics")) if out[k][x]} for k in out if k not in full},
            "asks": asks, "asks_more": more, "asks_nobody": lost,
            "coverage": {"summary": next((said(l).strip("* ") for l in coverage if "Roll-up" in l), None),
                         "gaps": [[r[0], *r[2:4]] for r in rows]}}  # the requirement, its text, and what _coverage.md says of an Epic for it


def selftest():
    failures, ran = [], [0]

    def check(ok, what, got=None):
        ran[0] += 1
        if not ok:
            failures.append(what if got is None else "%s: %r" % (what, got))

    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", LC_ALL="C")

    def run(root, *args, who=("Ana Ruiz", "ana@example.invalid"), at="2026-01-01T00:00:00Z"):
        as_who = {"GIT_AUTHOR_NAME": who[0], "GIT_AUTHOR_EMAIL": who[1], "GIT_COMMITTER_NAME": who[0], "GIT_COMMITTER_EMAIL": who[1], "GIT_AUTHOR_DATE": at, "GIT_COMMITTER_DATE": at}
        return subprocess.run(["git", "-C", root, *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=dict(env, **as_who)).stdout.decode().strip()

    def repository(path, name="Ana Ruiz", address="ana@example.invalid"):
        """A clone with an origin of its own beside it."""
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", path + ".git"], check=True, env=env)
        subprocess.run(["git", "init", "-q", "-b", "main", path], check=True, env=env)
        for k, v in (("user.name", name), ("user.email", address), ("commit.gpgsign", "false"), ("maintenance.auto", "false"), ("core.autocrlf", "false"), ("remote.origin.url", path + ".git"),
                     ("remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*")):
            run(path, "config", k, v)

    def commit(root, files, message="c", push="main", **kw):
        for rel, body in files.items():
            path = os.path.join(root, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
        run(root, "add", "-A")
        run(root, "commit", "-q", "--allow-empty", "-m", message, **kw)
        if push:
            run(root, "push", "-q", "origin", "HEAD:refs/heads/" + push)
        return run(root, "rev-parse", "HEAD")

    PRD = "specifications/PRD-ACME-1-shop/"
    folder = lambda n: PRD + "EPIC-ACME-1-%s-x/" % n

    def epic(n, *more, needs="- none", title="Orders"):
        return "---\nkind: epic\nkey: ACME-1-%s\ntarget: shop-api\n%s---\n\n# %s\n\n## Goal\n\nA goal.\n\n## Dependencies\n\n%s\n\n## Covers\n\n- [AC#1]\n" % (n, "".join(m + "\n" for m in more), title, needs)

    built = lambda c, at="2026-02-01T10:00:00Z", repo="shop-api": "# Implementation\n\n## 2026-02-01 — /implement\n- repo:    %s\n  branch:  feat/x\n  base:    main\n  commit:  %s\n  pushed:  true\n  at:      %s\n" % (repo, c, at)
    checked = lambda at: "# Conformance\n\n- **Run:** Epic\n- **At:** %s\n- **Verdicts:** 3 satisfied\n" % at
    BEA, BEA2 = ("bea", "bea@example.invalid"), ("Bea Holm", "bea@example.invalid")

    with tempfile.TemporaryDirectory() as tmp:
        tmp = os.path.realpath(tmp)
        code, specs = os.path.join(tmp, "shop"), os.path.join(tmp, "specs")
        repository(code)
        run(code, "config", "remote.origin.url", os.path.join(tmp, "shop-api.git"))
        os.rename(code + ".git", os.path.join(tmp, "shop-api.git"))
        commit(code, {"a": "1"})
        landed = commit(code, {"a": "2"}, "feat: x [ACME-1-05]")
        run(code, "checkout", "-q", "-b", "feat/y")
        loose = commit(code, {"b": "1"}, "feat: y [ACME-1-06]", push="feat/y")
        run(code, "checkout", "-q", "main")
        run(code, "checkout", "-q", "-b", "feat/z")
        squashed = commit(code, {"c": "1"}, "feat: z [ACME-1-07]", push="feat/z")
        run(code, "checkout", "-q", "main")
        commit(code, {"c": "1"}, "Z (#7)\n\n* feat: z [ACME-1-07]", at="2026-03-01T00:00:00Z")

        repository(specs)
        commit(specs, {PRD + "prd.md": "---\nkind: prd\nkey: ACME-1\n---\n# Shop\n", folder("01") + "epic.md": epic("01"), folder("02") + "epic.md": epic("02", "assignee: Cem Aksu  # since May", "workitem_key: \"T-17\""),
                       folder("03") + "epic.md": epic("03", needs="- Needs [[ACME-1-02]] and ACME-1-010.\n- Follows [[ACME-1-05]]."), folder("04") + "epic.md": epic("04"),
                       "specifications/PRD-ACME-2-other/prd.md": "---\nkind: prd\nkey: ACME-2\n---\n", "specifications/PRD-ACME-9-idea/idea.md": "x",
                       PRD + "_coverage.md": "**Roll-up:** 2/3 covered\n\n| Requirement | Kind | Text | Epic |\n|---|---|---|---|\n| [AC#1] | c | x | ACME-1-01 |\n| [AC#2] | c | Pay by card | ❌ gap — ACME-1-03 fits |\n"})
        commit(specs, {folder("02") + "specification.md": "# S\n\n- [ ] Which one?\n", folder("03") + "specification.md": "# S\n"}, who=BEA)
        commit(specs, {folder("04") + "specification.md": "# S\n", folder("04") + "design.md": "# D\n"}, who=BEA2)
        for n, c, conf in (("05", landed, "2026-02-02T00:00:00Z"), ("06", loose, "2026-02-02T00:00:00Z"), ("07", squashed, "2026-01-02T00:00:00Z"), ("08", landed, None), ("09", "abcdef1", "2026-02-02T00:00:00Z"), ("10", landed, "2026-02-02T00:00:00Z")):
            files = {folder(n) + "epic.md": epic(n), folder(n) + "specification.md": "# S\n", folder(n) + "design.md": "# D\n", folder(n) + "implementation.md": built(c, repo="gone" if n == "10" else "shop-api")}
            commit(specs, dict(files, **({folder(n) + "_conformance.md": checked(conf)} if conf else {folder(n) + "follow-ups.md": "- [ ] One more\n- [x] Settled\n"})))
        # ACME-1-04's design was built on another copy of its specification; copies of a PRD and an Epic are none
        first = run(specs, "rev-parse", "HEAD:" + folder("04") + "specification.md")
        record = "---\nkind: design\nupstreams:\n  - path: %sspecification.md\n    blob: %s\n    version: null\n---\n# D\n"
        commit(specs, {folder("04") + "design.md": record % (folder("04"), first), PRD + "attachments/prd.md": "---\nkind: prd\nkey: ACME-1\n---\n", PRD + "revisions/epic.md": epic("03")}, who=BEA2)
        run(specs, "checkout", "-q", "-b", "spec/ACME-1-01")
        commit(specs, {folder("01") + "specification.md": "# S\n"}, push="spec/ACME-1-01", who=BEA2)
        run(specs, "checkout", "-q", "main")
        run(specs, "checkout", "-q", "-b", "epics/ACME-1")
        commit(specs, {folder("04") + "epic.md": epic("04", title="Other")}, push="epics/ACME-1", who=BEA2)
        run(specs, "checkout", "-q", "-b", "design/ACME-1-02", "main")
        commit(specs, {folder("02") + "design.md": "---\nkind: design\nunfinished: true\n---\n# D\n"}, push="design/ACME-1-02", who=BEA2)
        run(specs, "checkout", "-q", "-b", "design/deleted", "main")
        commit(specs, {folder("03") + "design.md": "# D\n"}, push="design/deleted")
        run(specs, "fetch", "-q", "origin")
        run(os.path.join(tmp, "specs.git"), "branch", "-D", "design/deleted")
        # the checkout is somewhere else, and holds what nobody committed
        with open(os.path.join(specs, folder("02"), "design.md"), "w") as fh:
            fh.write("not committed")
        before = run(specs, "status", "--porcelain"), run(specs, "rev-parse", "HEAD"), run(specs, "for-each-ref", "refs/heads")

        def report(who="team", key="ACME-1", specs=specs, repos="", **kw):
            try:
                return collect(specs, repos, key, who, **kw)
            except Stop as e:
                return str(e)

        o = report()
        check(isinstance(o, dict), "it runs", o if isinstance(o, str) else None)
        e = o["epics"]
        check(list(e) == ["ACME-1-%02d" % n for n in range(1, 11)], "every Epic, in order", list(e))
        want = {"01": ("drafted", "merge spec/ACME-1-01 of the specs repository", "Bea Holm"), "02": ("specified", "/product-workflows:update-spec ACME-1-02", "Cem Aksu"),
                "03": ("specified", "/dev-workflows:design ACME-1-03", "Bea Holm"), "04": ("designed", "merge epics/ACME-1 of the specs repository", "Bea Holm"), "05": ("done", None, "Ana Ruiz"),
                "06": ("checked, code not merged", "merge the code", "Ana Ruiz"), "07": ("code changed after the check", "/dev-workflows:conformance ACME-1-07", "Ana Ruiz"),
                "08": ("code merged, not checked", "/dev-workflows:conformance ACME-1-08", "Ana Ruiz"), "09": ("checked, code not merged", "merge the code", "Ana Ruiz"), "10": ("checked, merge not known", None, "Ana Ruiz")}
        for n, w in want.items():
            got = e["ACME-1-" + n]
            check((got["step"], got.get("next"), got["owner"]) == w, "ACME-1-" + n, (got["step"], got.get("next"), got["owner"]))
        check([e["ACME-1-" + n]["owner_from"] for n in ("01", "02", "03")] == ["an open branch", "assignee", "who wrote its documents"], "what names the owner", [x.get("owner_from") for x in e.values()])
        check(e["ACME-1-07"]["code"][0]["merged"] is True, "a squashed branch counts as merged", e["ACME-1-07"]["code"])
        check(e["ACME-1-02"]["tracker"] == "T-17" and e["ACME-1-02"]["open_questions"] == {"specification": 1}, "the ID and the open question", e["ACME-1-02"])
        check(e["ACME-1-03"]["names_epics"] == {"ACME-1-02": "specified", "ACME-1-05": "done"} and len(e["ACME-1-03"]["depends_on"]) == 2, "the Epics it names, by their whole key", e["ACME-1-03"])
        check(e["ACME-1-08"]["follow_ups"] == {"open": 1, "first": ["One more"]}, "what is still to do", e["ACME-1-08"].get("follow_ups"))
        check(e["ACME-1-02"].get("open_branches") == [{"branch": "design/ACME-1-02", "by": "Bea Holm", "documents": ["design.md"], "unfinished": ["design.md"]}],
              "an unfinished document on a branch is named, and nothing says to merge it", e["ACME-1-02"].get("open_branches"))
        check([unfinished(t) for t in ("\ufeff---\nunfinished: true\n---\n", "---\r\nkind: x\r\nunfinished: true  # by the run\r\n---\r\n")] == [True] * 2, "the mark is read under a byte order mark and with CRLF")
        check([unfinished(t) for t in ("---\nunfinished: true\nupstreams:\n  - path: x\n---\n", "# D\n\nunfinished: true\n", "---\nkey: x\n---\nunfinished: true\n", None)] == [False] * 4, "the mark counts in the head, and where no record stands")
        check("open_branches" not in e["ACME-1-03"], "a branch that origin has deleted is no claim", e["ACME-1-03"].get("open_branches"))
        check((o["asks"], o["asks_more"]) == ([], 0), "nobody asks anything", o["asks"])
        check(o["notes"] == ["No clone of gone was found: whether its code is merged is not known."], "what is not known is said", o["notes"])
        check(o["coverage"] == {"summary": "Roll-up:** 2/3 covered", "gaps": [["[AC#2]", "Pay by card", "❌ gap — ACME-1-03 fits"]]}, "the gaps", o["coverage"])
        check(o["owners"] == {"Ana Ruiz": 6, "Bea Holm": 3, "Cem Aksu": 1} and o["me"] == "Ana Ruiz", "one person under two names is one", o["owners"])
        check("@" not in json.dumps(o), "no address is written")
        check(before == (run(specs, "status", "--porcelain"), run(specs, "rev-parse", "HEAD"), run(specs, "for-each-ref", "refs/heads")), "the checkout and the branches are as they were")
        check(run(specs, "for-each-ref", "--format=%(refname)", "refs/remotes/origin/design/deleted") != "", "no ref is removed")

        o = report("bea")
        check(list(o["epics"]) == ["ACME-1-01", "ACME-1-03", "ACME-1-04"] and "goal" not in o["other_epics"]["ACME-1-05"], "a person, by a part of the name", o["epics"].keys())
        check(list(report("me")["epics"]) == ["ACME-1-%02d" % n for n in range(5, 11)], "me")
        check(report("unassigned")["epics"] == {}, "nobody's")
        run(specs, "config", "user.name", "Cem Aksu")
        run(specs, "config", "user.email", "cem@example.invalid")
        check(list(report("me")["epics"]) == ["ACME-1-02"], "me, by an assignee's name alone")

        # a tag and a branch of a clone's own cannot stand in for the default branch
        run(specs, "tag", "origin/main", "refs/remotes/origin/spec/ACME-1-01")
        check(report()["epics"]["ACME-1-01"]["step"] == "drafted", "a tag named origin/main is not the default branch")
        run(specs, "tag", "-d", "origin/main")
        # a commit made elsewhere arrives, and with --no-fetch it does not
        other = os.path.join(tmp, "elsewhere")
        subprocess.run(["git", "clone", "-q", os.path.join(tmp, "specs.git"), other], check=True, env=env)
        run(other, "config", "maintenance.auto", "false")
        commit(other, {folder("03") + "design.md": "# D\n"}, who=BEA2)
        check(report(fetching=False)["epics"]["ACME-1-03"]["step"] == "specified", "without a fetch, as fetched last")
        check(report()["epics"]["ACME-1-03"]["step"] == "designed", "with one, as origin has it")
        # an open question of the specification holds up the design, and not the build of an Epic that is designed
        for name, docs, asked, want in (("specified", {"specification"}, {"specification": 1}, "/product-workflows:update-spec K"), ("designed", {"specification", "design"}, {"specification": 3}, "/dev-workflows:implement K"),
                                        ("designed", {"specification", "design"}, {"specification": 3, "design": 1}, "/dev-workflows:design K")):
            check(stand("K", docs, [], {}, asked, []) == (name, want), "open questions %r" % asked, stand("K", docs, [], {}, asked, []))

        # a specification that changed after its design comes first, unless somebody accepted that
        run(specs, "push", "-q", "origin", ":epics/ACME-1")
        check(report()["epics"]["ACME-1-04"]["next"] == "/dev-workflows:implement ACME-1-04", "a design built on the specification as it stands", report()["epics"]["ACME-1-04"])
        commit(other, {folder("04") + "specification.md": "# S\n\n## Scope\n\nMore.\n"}, who=BEA2)
        o = report()["epics"]["ACME-1-04"]
        check(o["next"] == "/dev-workflows:design ACME-1-04" and o["then"] == "/dev-workflows:implement ACME-1-04" and o["out_of_date"] == {"document": "design.md", "of": "ACME-1-04", "changed": ["specification.md"]}, "a design that is out of date", o)
        os.rename(os.path.join(tmp, "specs.git"), os.path.join(tmp, "away.git"))
        o = report()
        check(o["epics"]["ACME-1-03"]["step"] == "designed" and o["notes"][0].startswith("The specs repository could not be fetched"), "origin away: said, and read as fetched last", o["notes"])
        os.rename(os.path.join(tmp, "away.git"), os.path.join(tmp, "specs.git"))
        # a repository without an origin, and an Epic nobody has worked on
        alone = os.path.join(tmp, "alone")
        subprocess.run(["git", "clone", "-q", os.path.join(tmp, "specs.git"), alone], check=True, env=env)
        run(alone, "remote", "remove", "origin")
        run(alone, "config", "maintenance.auto", "false")
        commit(alone, {folder("11") + "epic.md": epic("11")}, push=None)
        o = report("unassigned", specs=alone, repos=tmp + ":/nowhere")
        check(list(o["epics"]) == ["ACME-1-01", "ACME-1-11"] and o["default_branch"] == "main", "no origin: its own default branch", o if isinstance(o, str) else list(o["epics"]))
        # in a folder of a larger repository
        inner = os.path.join(tmp, "large")
        repository(inner)
        commit(inner, {"docs/" + PRD + "prd.md": "---\nkey: ACME-1\n---\n", "docs/" + folder("01") + "epic.md": "# No head\n"})
        o = report(specs=os.path.join(inner, "docs"))
        check(isinstance(o, dict) and list(o["epics"]) == ["ACME-1-01"], "a folder of a larger repository, and a key only the folder's name holds", o)

        for name, args, want in (("an Epic's key", {"key": "ACME-1-03"}, "EPIC_REPORT_EPIC: ACME-1-03 is an Epic, and the report is about a whole PRD: run /workflows-core:epic-report ACME-1."), ("a key nobody has", {"key": "ACME-7"}, "EPIC_REPORT_NOT_FOUND:"),
                                 ("an idea without a PRD", {"key": "ACME-9"}, "EPIC_REPORT_NOT_FOUND:"), ("a PRD without Epics", {"key": "ACME-2"}, "EPIC_REPORT_NO_EPICS:"), ("no specs path", {"specs": ""}, "EPIC_REPORT_NO_SPECS: SPECS_PATH is not set"),
                                 ("a folder that is no repository", {"specs": os.path.dirname(tmp)}, "EPIC_REPORT_NO_SPECS: SPECS_PATH names no git"), ("a path that is not there", {"specs": tmp + "/none"}, "EPIC_REPORT_NO_SPECS: SPECS_PATH names no git")):
            got = report(**args)
            check(isinstance(got, str) and got.startswith(want), name, got if isinstance(got, str) else "it ran")
        check(people({("a", "x@e"), ("Ann B", "x@e"), ("Ann B", "y@e"), ("c", "z@e"), ("d@e", "d@e")}) ==
              {("a", "x@e"): "Ann B", ("Ann B", "x@e"): "Ann B", ("Ann B", "y@e"): "Ann B", ("c", "z@e"): "c", ("d@e", "d@e"): "d"}, "one person's names")
        for url, name in (("https://t:p@h.example/o/shop-api.git", "shop-api"), ("git@h.example:o/shop-api.git/", "shop-api"), ("/srv/shop-api", "shop-api"), ("https://h.example/o/shop-api?x=@y", "shop-api"), ("", "")):
            check(slug(url) == name, "the name of a repository", slug(url))
        # what Epics ask of each other, by a key it took over too, those of one that is built first
        asking = os.path.join(tmp, "asking")
        repository(asking)
        commit(asking, {PRD + "prd.md": "---\nkind: prd\nkey: ACME-1\n---\n", folder("01") + "epic.md": epic("01"), folder("01") + "specification.md": "# S\n\n## Scope\n\n- Asked of [[ACME-1-07]]: the receipt shows the refund, in its specification.md.\n- Asked of [[ACME-1-03]]: a till, in its epic.md.\n- Asked of [[ACME-1-99]]: nobody.\n",
                        folder("02") + "epic.md": epic("02", "took_over: [ACME-1-07]") + "\n## Refinement notes\n\n- ACME-1-01 waits for the opening hours.\n- [x] ACME-1-03 waited.\n- ACME-1-02's own.\n",
                        folder("02") + "specification.md": "# S\n\n## Stories\n\n- A receipt names every refund by its number.\n- A till opens.\n\n## Out of scope\n\n- The refund on a receipt.\n", folder("02") + "design.md": "# D\n\n## Risks & mitigations\n\n- Asked of [[ACME-1-01]]: the name of the shop, in its design.md.\n",
                        folder("02") + "implementation.md": "# I\n", folder("03") + "epic.md": epic("03")})
        got = report(specs=asking)
        check([(a["of"], a["by"], a["document"], a["run"], a["text"][:34]) for a in got["asks"]] == [
            ("ACME-1-02", ["ACME-1-01"], "epic.md", "/product-workflows:update-spec ACME-1-02", "ACME-1-01 waits for the opening ho"), ("ACME-1-02", ["ACME-1-01"], "specification.md", "/product-workflows:update-spec ACME-1-02", "- Asked of [[ACME-1-07]]: the rece"),
            ("ACME-1-01", ["ACME-1-02"], "design.md", "/product-workflows:update-spec ACME-1-01", "- Asked of [[ACME-1-01]]: the name"), ("ACME-1-03", ["ACME-1-01"], "specification.md", "/product-workflows:epics ACME-1-03", "- Asked of [[ACME-1-03]]: a till, ")], "what is asked, and of whom", got["asks"])
        check([(n["document"], n["line"], n["text"]) for n in got["asks"][1]["near"]] == [("specification.md", 5, "- A receipt names every refund by its number."), ("specification.md", 10, "- The refund on a receipt.")],
              "the passages that share most with it, one that leaves it out of scope among them", got["asks"][1])
        check([(n["asked"], n["by"], n["document"], n["line"]) for n in got["asks_nobody"]] == [("ACME-1-99", "ACME-1-01", "specification.md", 7)], "what is asked of an Epic that has no folder", got["asks_nobody"])
        check([a["of"] for a in report(who="unassigned", specs=asking)["asks"]] == ["ACME-1-03"] and got["asks"][0]["step"] == got["epics"]["ACME-1-02"]["step"], "of the Epics the report is for", got["asks"][0])
        # an Epic that waits for one another took over waits for the one that has its work now, and never for itself
        over = os.path.join(tmp, "over")
        repository(over)
        commit(over, {PRD + "prd.md": "---\nkind: prd\nkey: ACME-1\n---\n", folder("01") + "epic.md": epic("01", needs="- [[ACME-1-07]] \u2014 the page, which must be in place first.\n- [[ACME-1-08]], [[ACME-1-99]]"),
                      folder("02") + "epic.md": epic("02", "took_over: [ACME-1-07]", needs="- Took over ACME-1-07 on 2026-12-30."), folder("02") + "specification.md": "# S\n",
                      folder("03") + "epic.md": epic("03", "took_over: [ACME-1-08]"), folder("04") + "epic.md": epic("04", "took_over: [ACME-1-08]")})
        got = report(specs=over)["epics"]
        check(got["ACME-1-01"]["names_epics"] == {"ACME-1-02": "specified", "ACME-1-03": "drafted", "ACME-1-04": "drafted"} and not got["ACME-1-02"].get("names_epics"), "an Epic that was taken over", [got[k].get("names_epics") for k in ("ACME-1-01", "ACME-1-02")])
        # each way a request can go: twice in one Epic's documents, declined, ticked, on a branch, to a key nobody has, to one two Epics took over whose folder stands
        ways, ask = os.path.join(tmp, "ways"), "- %sAsked of [[ACME-1-%s]]: %s.\n"
        both = ask % ("", "02", "the parcel carries a tracking label") + ask % ("", "98", "a drone lands")
        repository(ways)
        commit(ways, {PRD + "prd.md": "---\nkind: prd\nkey: ACME-1\n---\n", folder("01") + "epic.md": epic("01", needs="- none\n" + both), folder("02") + "epic.md": epic("02", "took_over: [ACME-1-04]"), folder("03") + "epic.md": epic("03", "took_over: [ACME-1-04]"), folder("04") + "epic.md": epic("04"),
                      folder("01") + "specification.md": "# S\n\n## Scope\n\n" + both + ask % ("[x] ", "02", "the parcel is weighed") + ask % ("[ ] ", "04", "the courier rings twice") + ask % ("", "03", "gloves, in its design.md"),
                      folder("02") + "specification.md": "# S\n\n## Scope\n\n- A parcel leaves the same day.\n- A label is printed for each shelf.\n\n## Out of scope\n\n- A tracking label on the parcel, asked by [[ACME-1-01]]: no courier reads one.\n"})
        run(ways, "checkout", "-q", "-b", "design/ACME-1-01")
        commit(ways, {folder("01") + "design.md": "# D\n\n" + ask % ("", "02", "the parcel floats")}, push="design/ACME-1-01")
        run(ways, "checkout", "-q", "main")
        got = report(specs=ways)
        check(sorted((a["of"], a["text"].partition(": ")[2]) for a in got["asks"]) == [("ACME-1-02", "the parcel carries a tracking label."), ("ACME-1-03", "gloves, in its design.md."), ("ACME-1-03", "the courier rings twice.")],
              "once, by the Epic that is there now, and neither one that is ticked nor one on a branch", got["asks"])
        check(["Out" if "no courier" in n["text"] else "in" for a in got["asks"] if a["of"] == "ACME-1-02" for n in a["near"]][:1] == ["Out"], "what declines it stands first", got["asks"])
        check([(n["asked"], n["by"]) for n in got["asks_nobody"]] == [("ACME-1-98", "ACME-1-01")], "a key that no folder has, once", got["asks_nobody"])
        check([n for n in got["notes"] if "took over" in n] == ["ACME-1-02 and ACME-1-03 say that they took over ACME-1-04: what is asked of it is told under ACME-1-03."], "two that took over one", got["notes"])
        # what two Epics say to each other under `## Dependencies` is nothing that an Epic waits for, save what it asks for; and a refusal there is held against the request
        F, label = _script("fixed_lines.py"), "the parcel carries a tracking label"
        build = F.build
        waits = "- Needs [[ACME-1-03]]\n  for the shelf.\n- Settled with ACME-1-03 by phone.\n" + build("asked", "ACME-1-02", label, "epic.md")
        a, b = [build("need", words="who prints it", fits=("ACME-1-05", "epics/ACME-1")), build("need", words="who pays it", box="x"), build("new-epic", words="a printer"), build("enough", "ACME-1-03", "a shelf", change="a box"),
                build("not-enough", "ACME-1-03", "a door", change="a hatch"), build("settled", "ACME-1-02", "a stamp", how="nobody needs one").replace("needs one", "needs\n  one")], \
               [build("accepted", "ACME-1-01", "a stamp", requirements=[(None, "It stamps")]), build("changed", "ACME-1-01", "a bell", change="a horn", requirements=[(None, "It hoots")]), build("refused", "ACME-1-01", label, reason="no courier reads the tracking label").replace("courier reads", "courier\n  reads")]
        check({item.kind for line in a + b for item in F.items(line) if not item.wrong} == set(F.KINDS) - {"asked"} and [item.last for item in F.items(a[-1] + "\n" + b[-1])] == [2, 4], "the other eight of the nine, two of them over two lines")
        both = []
        for name, ours, theirs in (("before", "", ""), ("beside", "\n".join(a), "\n".join(b) + "\n  - since [[ACME-1-01]] has a horn")):  # the last with a bullet of its own beneath it
            place = os.path.join(tmp, "fixed-" + name)
            repository(place)
            commit(place, {PRD + "prd.md": "---\nkind: prd\nkey: ACME-1\n---\n", folder("01") + "epic.md": epic("01", needs=ours + "\n" + waits), folder("02") + "epic.md": epic("02", needs="- Needs a till\n%s\n- Follows [[ACME-1-03]]." % theirs), folder("03") + "epic.md": epic("03")})
            both.append(report(specs=place))
        check([[(o["epics"]["ACME-1-0%d" % n]["depends_on"], o["epics"]["ACME-1-0%d" % n].get("names_epics")) for n in (1, 2)] for o in both] == [[
            (["Needs [[ACME-1-03]] for the shelf.", "Settled with ACME-1-03 by phone.", "Asked of [[ACME-1-02]]: %s, in its epic.md." % label], {"ACME-1-03": "drafted", "ACME-1-02": "drafted"}),
            (["Needs a till", "Follows [[ACME-1-03]]."], {"ACME-1-03": "drafted"})]] * 2, "what an Epic waits for is the same with and without them", [o["epics"] for o in both])
        asked = build("asked", "ACME-1-02", label, "epic.md")[2:]
        for what, beneath, more in (("behind a blank line", "\n\n  - since [[ACME-1-01]] has a horn\n\n  Nobody else has.\n", []), ("a request over two lines, with a bullet of its own", "\n  - %s\n    - and soon" % asked.replace("a tracking", "a\n    tracking"), [asked])):
            held = dependencies(epic("02", needs="- Needs a till\n%s%s\n- Follows [[ACME-1-03]]." % (build("need", words="who pays it"), beneath)))
            check(held == ["Needs a till", *more, "Follows [[ACME-1-03]]."], "beneath a need: " + what, held)
        near = [[n["text"] for x in o["asks"] if x["of"] == "ACME-1-02" for n in x["near"]] for o in both]
        check(near[0] == [] and near[1][:1] == ["- Refused for [[ACME-1-01]]: \"%s\" — no courier reads the tracking label" % label], "a refusal that stands there is held against the request", near)
        # a document a run left half way: a revision on a branch, one beside a finished one there, and one that somebody merged
        halves = os.path.join(tmp, "halves")
        full, half = "---\nkind: %s\nupstreams: []\n---\n# D\n", "---\nkind: %s\nunfinished: true\n---\n# D\n\nHalf.\n"
        repository(halves)
        commit(halves, {PRD + "prd.md": "---\nkind: prd\nkey: ACME-1\nupstreams: []\n---\n", **{folder(n) + "epic.md": epic(n) for n in ("01", "02", "03", "04")},
                        **{folder(n) + "specification.md": full % "specification" for n in ("01", "03", "04")}, folder("01") + "design.md": full % "design", folder("03") + "design.md": half % "design"})
        for branch, files in (("design/ACME-1-01-2", {folder("01") + "design.md": half % "design"}), ("spec/ACME-1-02", {folder("02") + "specification.md": full % "specification", folder("02") + "design.md": half % "design"}),
                              ("spec/ACME-1-04-2", {folder("04") + "specification.md": half % "specification"})):
            run(halves, "checkout", "-q", "-b", branch, "main")
            commit(halves, files, push=branch)
        run(halves, "checkout", "-q", "main")
        got = report(specs=halves)["epics"]
        check([got["ACME-1-0%d" % n]["next"] for n in (1, 2, 3, 4)] == ["/dev-workflows:design ACME-1-01", "merge spec/ACME-1-02 (its design.md is unfinished: go on with it there first) of the specs repository",
              "/dev-workflows:design ACME-1-03", "/product-workflows:specify ACME-1-04"], "what a run left half way is gone on with, on a branch and on the default branch", {k: v["next"] for k, v in got.items()})
        check(got["ACME-1-03"].get("out_of_date") == {"document": "design.md", "of": "ACME-1-03", "unfinished": True, "changed": []} and got["ACME-1-03"]["then"] == "/dev-workflows:implement ACME-1-03", "and the one that was merged is named so", got["ACME-1-03"])
        # a report on more Epics than MANY tells each in short, and still whether an Epic waits: a bullet can say so at its end
        crowd, long = os.path.join(tmp, "crowd"), "Needs [[ACME-1-01]] for its parcels: " + "the list, " * 15 + "and the label. Does not wait for it."
        repository(crowd)
        commit(crowd, {PRD + "prd.md": "---\nkind: prd\nkey: ACME-1\n---\n", **{folder("%02d" % n) + "epic.md": epic("%02d" % n, needs="- " + long if n == 2 else "- none") for n in range(1, MANY + 2)}})
        got = report(specs=crowd)["epics"]
        check(len(got) == MANY + 1 and "goal" not in got["ACME-1-02"] and got["ACME-1-02"]["depends_on"] == [long], "a team's report holds the whole of what an Epic says of waiting", got["ACME-1-02"])
        # as the command calls it
        call = lambda *a: subprocess.run([sys.executable, os.path.abspath(__file__), *a], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=dict(env, TMPDIR=tmp))
        r = call("collect", "--specs", specs, "--repos", "/workspace", "--prd", "acme-1", "--for", "Bea Holm")
        path = r.stdout.decode().strip()
        check(r.returncode == 0 and os.path.dirname(path) == tmp and r.stderr == b"", "the call", (r.returncode, r.stdout, r.stderr))
        with open(path, encoding="utf-8") as fh:
            check(json.load(fh)["for"] == "Bea Holm", "its file")
        for args, want in ((("collect", "--specs", specs, "--prd", "x;y"), b"EPIC_REPORT_BAD_KEY: 'x;y'"), (("collect", "--specs", specs, "--prd", "ACME-7"), b"EPIC_REPORT_NOT_FOUND"), ((), b"EPIC_REPORT_USAGE")):
            r = call(*args)
            check(r.returncode == 2 and r.stdout == b"" and r.stderr.startswith(want) and r.stderr.count(b"\n") == 1, "a call that cannot run: %r" % (args,), r.stderr)

    for f in failures:
        print("FAIL " + f)
    print("epic-report selftest: %d/%d passed" % (ran[0] - len(failures), ran[0]))
    return 1 if failures else 0


def main():
    ap = argparse.ArgumentParser(description="Where the Epics of a PRD stand and whose they are.")
    ap.add_argument("verb", nargs="?", choices=("collect",))
    ap.add_argument("--specs", default="")
    ap.add_argument("--repos", default="")
    ap.add_argument("--prd")
    ap.add_argument("--for", dest="who", default="me")
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    try:
        if not (a.verb and a.prd):
            raise Stop("EPIC_REPORT_USAGE: collect needs --specs, --repos and --prd.")
        key = re.sub(r"^PRD-(?=[A-Z])", "", a.prd.strip().upper())
        if not re.fullmatch(_siblings().KEY, key):
            raise Stop("EPIC_REPORT_BAD_KEY: '%s' is not the key of a PRD, such as ACME-7. Run /workflows-core:epic-report <PRD-KEY>." % said(a.prd, 80))
        facts = collect(a.specs, a.repos, key, said(a.who, 80) or "me", not a.no_fetch)
        fd, path = tempfile.mkstemp(prefix="dw-epic-report-", suffix=".json")
        with open(fd, "w", encoding="utf-8", errors="replace") as fh:
            json.dump(facts, fh, ensure_ascii=False, indent=1)
    except Stop as e:
        print(e, file=sys.stderr)
        return 2
    except Exception as e:  # never a partial result, and never a text it did not write itself
        print("EPIC_REPORT_INTERNAL: the report could not be made (%s)." % type(e).__name__, file=sys.stderr)
        return 2
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
