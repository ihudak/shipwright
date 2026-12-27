#!/usr/bin/env python3
"""PostToolUse reminder for docs-repo frontmatter conventions.

Reads a Claude Code PostToolUse payload on stdin. If the edited file sits under a
content root declared by the applicable docs profile, prints a warn-only
{"systemMessage": ...} listing any missing changelog (today's entry) or required
page owners. Always exits 0.

Content roots are resolved from the profile, never hardcoded: the nearest
.dev-workflows/docs-profile.yml walking up from the edited file, else the built-in
default profile. Parsing is a tolerant line scan -- this hook must never depend on
PyYAML being installed, and must never raise.

A content root is compared in docs-workflows' root form (references/docs-iteration/
backlog-run.md section 3): every empty and . segment dropped, . where none is left,
so ./docs/ and docs are one root, and . is the whole repository. Against a profile
found in a repository, the edited file's path is taken relative to that repository's
top -- the directory holding .dev-workflows/ -- and lies under a root whose segments
open it, in either spelling of their accents where the disk finds one folder by both, as
a Mac's does, every .md file under the repository lying under . ; against the built-in
default profile, which names no repository, a root is matched as a run of whole
segments anywhere in the path, and . matches nothing. A root that is no relative path
-- empty, absolute, opening with -, or holding a .. segment -- or whose form opens
with -, as ./-x does, matches nothing, as backlog-run.md section 3 refuses it. A path
holding a segment that opens with . -- .github/, .dev-workflows/, .vitepress/, a
dot-file; below the root, under the built-in profile -- is no page, as that section's
page-path class refuses one, so it matches no root either. Nor is a file under a
snippet_root inside a content root: a snippet is inlined into a page that has
frontmatter of its own. Where the two roots are one, each file there counts as a page.

The changelog is one kind of site's (the docs-frontmatter skill): a page with no changelog:
key is asked for an entry only where another page under its content root carries the key. A
page whose frontmatter holds unit:, one the documentation backlog's commands write, is
asked for none on any site: the brief of a run that edits it forbids one
(references/docs-iteration/unit-brief.md).

The payload is read as bytes and decoded as UTF-8, never by the locale's codec, and
changelog-owners-reminder.sh runs this script with python3 -I -X utf8 so that the file
system encoding is UTF-8 too: a path holding a character outside ASCII is compared with
the profile's roots, read as UTF-8, and opened by the bytes it names, whatever the
locale -- on a Python older than 3.15, under a locale that is neither UTF-8 nor C or
POSIX, the decoding alone would compare the right text and open the wrong file.

Whether git holds the page and it was changed, and which pages name the key, is asked through
this plugin's scripts/git-read.py, loaded from beside this folder: no program the repository's
configuration names runs, so no filter either. A page a filter covers counts as
changed once it was written, as the tool call has just done; one that only the
filter could tell from what git holds is reminded of too. Where git gives no answer,
as with a git before 2.31 and a filter configured, the changelog is not looked at.
"""
import sys
import os
import json
import re
import datetime
import importlib.util
import unicodedata


def _today():
    return datetime.date.today().isoformat()


def _first_changelog_date(fm):
    listed = re.search(r"^changelog:\s*\[\s*[\"']?(\d{4}-\d{2}-\d{2})\b", fm, re.M)
    if listed:
        return listed.group(1)
    in_block = False
    for line in fm.splitlines():
        if re.match(r"^changelog:\s*(#.*)?$", line):
            in_block = True
            continue
        if in_block:
            item = re.match(r"^\s*-\s*[\"']?(\d{4}-\d{2}-\d{2})\b", line)
            if item:
                return item.group(1)
            if line.strip() and not line.lstrip().startswith(("-", "#")):
                return None
    return None


def _owners(fm):
    listed = re.search(r"^owners:\s*\[([^\]]*)\]", fm, re.M)
    if listed:
        return True, {x.strip().strip("\"'") for x in listed.group(1).split(",") if x.strip()}
    present = False
    found = set()
    for line in fm.splitlines():
        if re.match(r"^owners:\s*(#.*)?$", line):
            present = True
            continue
        if present:
            item = re.match(r"^\s*-\s*(\S+)", line)
            if item:
                found.add(item.group(1).strip("\"'"))
                continue
            if line.strip() and not line.lstrip().startswith(("-", "#")):
                break
    return present, found


def _required_owners():
    """The IDs the bundled list holds, but the stand-in this plugin ships in it: nobody, and
    the docs-frontmatter skill writes it to no page."""
    root = os.environ.get("CLAUDE_PLUGIN_ROOT", "")
    if not root:
        return []
    fpath = os.path.join(root, "references", "docs-profiles", "default-owners.txt")
    out = []
    try:
        with open(fpath, encoding="utf-8") as fh:
            for ln in fh:
                ln = ln.strip()
                if ln and not ln.startswith("#") and ln != "docs-owner-placeholder":
                    out.append(ln)
    except OSError:
        pass
    return out


def _profile_path(start):
    """Nearest .dev-workflows/docs-profile.yml walking up from the edited file."""
    d = os.path.dirname(os.path.abspath(start))
    while True:
        cand = os.path.join(d, ".dev-workflows", "docs-profile.yml")
        if os.path.isfile(cand):
            return cand
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def _builtin_profile():
    root = os.environ.get("CLAUDE_PLUGIN_ROOT", "")
    if not root:
        return None
    cand = os.path.join(root, "references", "docs-profiles", "docs-profile.default.yml")
    return cand if os.path.isfile(cand) else None


def _root_form(root):
    """The root form of a content root: every empty and . segment dropped, . where
    none is left; None where it is no relative path, or where its form opens with -."""
    if not root or root[0] in "/-" or ".." in root.split("/"):
        return None
    form = "/".join(s for s in root.split("/") if s not in ("", ".")) or "."
    return None if form.startswith("-") else form


def _one_folder(top, a, b):
    """Whether two folders below top, each a list of segments, are one: by name, or, where
    the accents alone are spelled otherwise, by the disk, since a Mac's finds the very
    same folder under both spellings and another holds two. Asked at each folder on the
    way: a link under the one name to the folder under the other is another thing."""
    if a == b:
        return True
    if [unicodedata.normalize("NFC", s) for s in a] != [unicodedata.normalize("NFC", s) for s in b]:
        return False
    try:
        return all(os.path.samestat(os.lstat(os.path.join(top, *a[:n])), os.lstat(os.path.join(top, *b[:n])))
                   for n in range(1, len(a) + 1))
    except OSError:
        return False


def _under(path, root, top):
    """The folder of the content root, in its root form, that the edited file lies under,
    or None: relative to the profile's repository top where one was found, else (the
    built-in profile) as a run of whole segments anywhere in the path."""
    form = _root_form(root)
    if form is None:
        return None
    want = [] if form == "." else form.split("/")
    if top is None:
        if not want:
            return None
        segs = os.path.abspath(path).replace(os.sep, "/").split("/")
        for end in range(len(want), len(segs)):
            if segs[end - len(want):end] == want and not any(s.startswith(".") for s in segs[end:]):
                return "/".join(segs[:end])
        return None
    rel = os.path.relpath(os.path.realpath(os.path.abspath(path)),
                          os.path.realpath(top)).replace(os.sep, "/")
    segs = rel.split("/")
    if rel in (".", "..") or segs[0] == ".." or any(s.startswith(".") for s in segs):
        return None
    if len(segs) <= len(want) or not _one_folder(os.path.realpath(top), segs[:len(want)], want):
        return None
    return os.path.join(os.path.realpath(top), *want)


def _page_of(path, space, top):
    """The folder of the space's content root where the edited file is a page of the space,
    under that root and not under a snippet root that lies inside it; None otherwise."""
    folder = _under(path, space["content_root"], top)
    pages, snippets = _root_form(space["content_root"]), _root_form(space.get("snippet_root", ""))
    inside = snippets not in (None, pages) and (pages == "." or snippets.startswith(pages + "/"))
    return None if folder is None or inside and _under(path, snippets, top) else folder


def _fields(line):
    """The id, content_root and snippet_root a line of the spaces list gives, in block
    form or in a one-line { } mapping, each in quotes or bare."""
    flow = re.match(r"^\s*-\s*\{", line)
    lead, bare = (r"[{,]\s*", r"[^\"'\s,{}]+") if flow else (r"^\s*(?:-\s+)?", r"[^\"'\s]+")
    found = re.finditer(lead + r"(id|content_root|snippet_root):\s*(?:\"([^\"]*)\"|'([^']*)'|(" + bare + "))", line)
    return {m.group(1): m.group(2) or m.group(3) or m.group(4) or "" for m in found}


def _spaces(start):
    """([{id, content_root, snippet_root where given}], top) from the applicable profile,
    top the directory holding the found profile's .dev-workflows/, or None for the
    built-in default. Tolerant line scan."""
    found = _profile_path(start)
    fpath = found or _builtin_profile()
    top = os.path.dirname(os.path.dirname(found)) if found else None
    if not fpath:
        return [], None
    try:
        with open(fpath, encoding="utf-8") as fh:
            lines = fh.readlines()
    except (OSError, UnicodeDecodeError):
        return [], top
    out, dash, column, in_spaces = [], "", 0, False
    for ln in lines:
        if re.match(r"^spaces:\s*(#.*)?$", ln):
            in_spaces = True
            continue
        if in_spaces and re.match(r"^[a-z_]+:", ln):
            break
        if not in_spaces:
            continue
        item = re.match(r"^(\s*)-\s+", ln)
        if item and (not out or item.group(1) == dash):
            dash, column = item.group(1), len(item.group(0))
            out.append(_fields(ln))
        elif out and not item and len(ln) - len(ln.lstrip()) == column:  # a key of the space, never of a list or a mapping inside it
            out[-1].update(_fields(ln))
    return [s for s in out if s.get("id") and s.get("content_root")], top


def _owners_spaces(start):
    """Space ids whose pages require an owners block (frontmatter.owners_spaces)."""
    fpath = _profile_path(start) or _builtin_profile()
    if not fpath:
        return []
    try:
        text = open(fpath, encoding="utf-8").read()
    except OSError:
        return []
    m = re.search(r"^\s*owners_spaces:\s*\[([^\]]*)\]", text, re.M)
    if m:
        return [x.strip().strip("\"'") for x in m.group(1).split(",") if x.strip()]
    m = re.search(r"^\s*owners_spaces:\s*(?:#.*)?$((?:\n\s+-\s*.+)+)", text, re.M)
    if m:
        return re.findall(r"^\s*-\s*[\"']?([^\"'\s#]+)", m.group(1), re.M)
    return []


def _git_read():
    """scripts/git-read.py of the plugin this file is in, never a module found by its name."""
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "git-read.py")
    spec = importlib.util.spec_from_file_location("git_read", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _tracked_modified(path):
    """True only when git reports the file as tracked-and-modified (not new)."""
    try:
        gr = _git_read()
        read = gr.inert(os.path.dirname(path) or ".", timeout=2)  # a git call; about ten in all
        listed, _ = gr.changes(read, path, untracked="no", timeout=2)
    except Exception:
        return False
    return bool(listed) and "M" in listed[0][0] and listed[0][0][0] != "A"


def _frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    return m.group(1) if m else ""


def _has_changelog(fm):
    return bool(re.search(r"^changelog:", fm, re.M))


def _site_has_changelog(folder):
    """Whether a page git holds under the content root carries the changelog: key in its
    frontmatter, looked for in the first 50 files that hold such a line. False where git
    gives no answer: then the changelog is not looked at."""
    try:
        gr = _git_read()
        found = gr.run(gr.inert(folder, timeout=2), "grep", "-l", "-z", "-I", "-G", "--no-full-name", "-e", "^changelog:",
                       "--", "*.md", capture_output=True, timeout=2)
        for name in found.stdout.split(b"\0")[:50]:
            if name:
                with open(os.path.join(os.fsencode(folder), name), encoding="utf-8", errors="replace") as fh:
                    if _has_changelog(_frontmatter(fh.read())):
                        return True
    except Exception:
        pass
    return False


def main():
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    except Exception:
        return
    path = (data.get("tool_input") or {}).get("file_path") or ""
    if not path.endswith(".md"):
        return
    spaces, top = _spaces(path)
    matched = {s["id"]: folder for s in spaces for folder in [_page_of(path, s, top)] if folder}
    if not matched:
        return
    needs_owners = bool(set(matched) & set(_owners_spaces(path)))
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return

    fm = _frontmatter(text)

    issues = []
    have = _first_changelog_date(fm) or "none"
    if (have != _today() and not re.search(r"^unit:", fm, re.M) and _tracked_modified(path)
            and (_has_changelog(fm) or any(map(_site_has_changelog, matched.values())))):
        issues.append(
            "changelog: newest entry is %s, expected an entry dated %s"
            % (have, _today())
        )
    if needs_owners:
        required = _required_owners()
        if required:
            present, owners = _owners(fm)
            if not present:
                issues.append("owners: add an owners block with " + ", ".join(required))
            else:
                missing = [o for o in required if o not in owners]
                if missing:
                    issues.append("owners: add " + ", ".join(missing))

    if issues:
        msg = "%s — %s. Run the docs-frontmatter skill." % (
            os.path.basename(path), "; ".join(issues)
        )
        print(json.dumps({"systemMessage": msg}))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # warn-only: nothing it meets may block the tool call
        pass
    sys.exit(0)
