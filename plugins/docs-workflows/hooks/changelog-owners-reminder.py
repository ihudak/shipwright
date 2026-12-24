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
open it, every .md file under the repository lying under . ; against the built-in
default profile, which names no repository, a root is matched as a run of whole
segments anywhere in the path, and . matches nothing. A root that is no relative path
-- empty, absolute, opening with -, or holding a .. segment -- or whose form opens
with -, as ./-x does, matches nothing, as backlog-run.md section 3 refuses it. A path
holding a segment that opens with . -- .github/, .dev-workflows/, .vitepress/, a
dot-file; below the root, under the built-in profile -- is no page, as that section's
page-path class refuses one, so it matches no root either.

The payload is read as bytes and decoded as UTF-8, never by the locale's codec, and
changelog-owners-reminder.sh runs this script with python3 -I -X utf8 so that the file
system encoding is UTF-8 too: a path holding a character outside ASCII is compared with
the profile's roots, read as UTF-8, and opened by the bytes it names, whatever the
locale -- on a Python older than 3.15, under a locale that is neither UTF-8 nor C or
POSIX, the decoding alone would compare the right text and open the wrong file.

Whether git holds the page and it was changed is asked through this plugin's
scripts/git-read.py, loaded from beside this folder: no program the repository's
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


def _today():
    return datetime.date.today().isoformat()


def _first_changelog_date(fm):
    in_block = False
    for line in fm.splitlines():
        if re.match(r"^changelog:\s*$", line):
            in_block = True
            continue
        if in_block:
            item = re.match(r"^\s*-\s*(\d{4}-\d{2}-\d{2})\b", line)
            if item:
                return item.group(1)
            if line.strip() and not line.lstrip().startswith("-"):
                return None
    return None


def _owners(fm):
    present = bool(re.search(r"^owners:\s*$", fm, re.M))
    found = set()
    in_block = False
    for line in fm.splitlines():
        if re.match(r"^owners:\s*$", line):
            in_block = True
            continue
        if in_block:
            item = re.match(r"^\s*-\s*(\S+)", line)
            if item:
                found.add(item.group(1))
                continue
            if line.strip() and not line.lstrip().startswith("-"):
                break
    return present, found


def _required_owners():
    root = os.environ.get("CLAUDE_PLUGIN_ROOT", "")
    if not root:
        return []
    fpath = os.path.join(root, "references", "docs-profiles", "default-owners.txt")
    out = []
    try:
        with open(fpath, encoding="utf-8") as fh:
            for ln in fh:
                ln = ln.strip()
                if ln and not ln.startswith("#"):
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


def _under(path, root, top):
    """Whether the edited file lies under the content root, in its root form:
    relative to the profile's repository top where one was found, else (the
    built-in profile) as a run of whole segments anywhere in the path."""
    form = _root_form(root)
    if form is None:
        return False
    want = [] if form == "." else form.split("/")
    if top is None:
        if not want:
            return False
        segs = os.path.abspath(path).replace(os.sep, "/").split("/")
        return any(segs[k:k + len(want)] == want and len(segs) > k + len(want)
                   and not any(s.startswith(".") for s in segs[k + len(want):])
                   for k in range(len(segs)))
    rel = os.path.relpath(os.path.realpath(os.path.abspath(path)),
                          os.path.realpath(top)).replace(os.sep, "/")
    segs = rel.split("/")
    if rel in (".", "..") or segs[0] == "..":
        return False
    return (segs[:len(want)] == want and len(segs) > len(want)
            and not any(s.startswith(".") for s in segs))


def _spaces(start):
    """([(space_id, content_root)], top) from the applicable profile, top the
    directory holding the found profile's .dev-workflows/, or None for the built-in
    default. Tolerant line scan."""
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
    out, cur, in_spaces = [], None, False
    for ln in lines:
        if re.match(r"^spaces:\s*$", ln):
            in_spaces = True
            continue
        if in_spaces and re.match(r"^[a-z_]+:", ln):
            break
        if not in_spaces:
            continue
        m = re.match(r"^\s*-\s*id:\s*[\"']?([\w.-]+)", ln)
        if m:
            cur = m.group(1)
            continue
        m = re.match(r"^\s*content_root:\s*[\"']?([^\"'\s]+)", ln)
        if m and cur:
            out.append((cur, m.group(1)))
    return out, top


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
    m = re.search(r"^\s*owners_spaces:\s*$((?:\n\s+-\s*.+)+)", text, re.M)
    if m:
        return [x.strip().lstrip("-").strip().strip("\"'") for x in m.group(1).strip().splitlines()]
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


def main():
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    except Exception:
        return
    path = (data.get("tool_input") or {}).get("file_path") or ""
    if not path.endswith(".md"):
        return
    spaces, top = _spaces(path)
    matched = [sid for sid, root in spaces if _under(path, root, top)]
    if not matched:
        return
    needs_owners = bool(set(matched) & set(_owners_spaces(path)))
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return

    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    fm = m.group(1) if m else ""

    issues = []
    have = _first_changelog_date(fm) or "none"
    if have != _today() and _tracked_modified(path):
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
