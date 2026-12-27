#!/usr/bin/env python3
"""architecture-init.py — the deterministic half of the init-architecture command.

  architecture-init.py --foundation <answers.json> --root <dir> [--replace <path>]… [--ci github|gitlab]
  architecture-init.py --state --root <dir> [--origin-heads <file>]
  architecture-init.py --inventory <clone> [<clone>…]
  architecture-init.py --radar <plan.json> --from <inventory.json> --root <dir> [--check]
  architecture-init.py --headings <document.md>
  architecture-init.py --selftest

--state: what the repository at <dir> holds already — its default branch, its remote, whether it is an architecture
repository, what else is in it, the branches of an earlier run, and the paths that are not committed, as `dirty`. Of
those, `unsure` names each one git-lfs or another filter covers: it was written since git last looked at it, and whether
its content changed only the filter could say, which is not run. `add` says whether standards can be added to it, and
`adding` names the branches that hold a standard it lacks. With --origin-heads, what `git ls-remote --heads origin`
printed, a branch origin has no more counts for neither. Reads only.
--foundation: writes the files bundled in ../scaffold/architecture into <dir>, with {"project", "approver", "date"}
from the answers file in their placeholders, and an applied.yaml that already holds the one decision they record. A
file that is there already is left as it stands and listed, unless --replace names it; a .gitignore gets the lines it
lacks.
--inventory: each technology the clones' npm, Composer, Python and container files declare, with its version and the
line that says so, one marked `own` where the clone gives a package of its own that name, and `fixture` where only a test's
fixture asks for it; as `undeclared`, what no package file says: the languages of the source files, container files, the
pipeline and Claude Code plugins, `few` on a language of only a few files; a script whose name has no ending is not counted; read at each clone's default
branch and never from its working tree; and the package files of other kinds, which it does not read, one entry for a kind with how many `more` there are. Each
clone's `branch` is the one read, `guessed` where nothing says it is the default.
--radar: writes radar/radar.yaml and its catalog entry from {"entries": [{"pick": [<n>, …], "name", "quadrant",
"ring", "note"}]}, `n` being an inventory's numbers, and "undeclared": [<name>, …] beside or in place of "pick" what it lists as
undeclared; an entry for what no file declares gives "components" and "source"
in place of both. What is in use where, at which version, is the inventory's to say
and never the plan's. With --check it validates the plan and writes nothing.
--headings: [line, heading] of each heading of a Markdown document, code, comments and frontmatter left out.

Git and the ledger are read and written through architecture-harvest.py and architecture-apply.py, loaded from beside
this file. Python standard library only.

Exit 0: it ran — problems are listed in the JSON. Exit 2: it could not run, and wrote nothing.
"""

import argparse
import collections
import datetime
import importlib.util
import json
import os
import re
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

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P = _load("architecture-apply")
S, H = P.S, P.H
Abort = H.Abort


def _remote(name):
    return name if name == "<an address>" or H.fit(name) else "a remote " + H.OUTSIDE


# how each key of the output is shown, besides text; a default branch of an unfit name counts as none (read-only-repos §3)
HOW = dict(H.FILES, **dict.fromkeys(("dirty", "unsure", "sources", "adrs", "other", "written", "kept", "same"), H.shown), **dict.fromkeys(("branch", "pending", "adding"), H.a_branch),
           default=lambda name: name if H.BRANCH_RE.fullmatch(name) else "", remotes=_remote, source=H.whole, headings=H.whole)
SCAFFOLD = os.path.join(os.path.dirname(HERE), "scaffold", "architecture")


MOVED = {"gitignore": ".gitignore", "ci/github.yml": ".github/workflows/architecture.yml", "ci/gitlab.yml": ".gitlab-ci.yml"}
ADR = "decisions/ADR-0001-record-architecture-decisions.md"


CITED_RE = re.compile(r"(?<![\w-])(ADR-\d{4}|STD-[A-Z0-9]+-\d{3}|(PRI|PAT|REF)-\d{3})(?![\w-])")  # as the bundled tests find one


def _answers(answers):
    """The three answers, each held to one line that stands unharmed in a heading, a table cell and a YAML string."""
    if not isinstance(answers, dict):
        raise Abort("the answers file holds no object")
    out = {}
    for key in ("project", "approver", "date"):
        v = answers.get(key)
        if not isinstance(v, str) or not v.strip():
            raise Abort("%s: give it as text" % key)
        v = v.strip()
        if len(v) > 80 or not v.isprintable() or re.search(r"[|`\\<>]|\{\{|\}\}", v):
            raise Abort("%s: one line of at most 80 characters, with no | ` \\ < > {{ or }}" % key)
        out[key] = v
        if CITED_RE.search(v):
            raise Abort("%s: %s reads as the id of an artifact here" % (key, CITED_RE.search(v).group(0)))
    try:
        if len(out["date"]) != 10:
            raise ValueError
        datetime.date.fromisoformat(out["date"])
    except ValueError:
        raise Abort("date: give it as YYYY-MM-DD")
    return out


def _fill(text, answers):
    for key, v in answers.items():  # in quotes it is a YAML string of its own, and elsewhere plain text
        text = text.replace('"{{%s}}"' % key.upper(), json.dumps(v, ensure_ascii=False)).replace("{{%s}}" % key.upper(), v)
    return text


def _rendered(answers, ci):
    """{path in the new repository: its text} of the whole foundation."""
    out = {}
    for d, _, names in os.walk(SCAFFOLD):
        for name in names:
            rel = os.path.relpath(os.path.join(d, name), SCAFFOLD).replace(os.sep, "/")
            if "__pycache__" in rel or rel.startswith("ci/") and rel != "ci/%s.yml" % ci:
                continue
            with open(os.path.join(d, name), encoding="utf-8") as fh:
                out[MOVED.get(rel, rel)] = _fill(fh.read(), answers)
    if ADR not in out:
        raise Abort("the bundled files are not beside this script")
    fm, body = H.split_frontmatter(out[ADR])
    said = "%s — %s" % (H.fm_scalar(H.fm_blocks(fm)[1], "title", strip_comment=False), P._section_of(body, "Decision"))
    out[P.LEDGER] = P.render_ledger([{"source": "ADR-0001", "digest": P.digest(said), "outcome": "applied", "chapters": ["README.md"]}])
    return out


def _regular(root, rel):
    """The path to write <rel> at: no part of it below <root> is a link, and what stands there is a file or nothing."""
    path, parts = root, rel.split("/")
    for i, part in enumerate(parts):
        path = os.path.join(path, part)
        if os.path.islink(path):
            raise Abort("%s is reached through a symbolic link" % rel)
        if i < len(parts) - 1 and os.path.lexists(path) and not os.path.isdir(path):
            raise Abort("%s cannot be written: %s is not a folder" % (rel, part))
    if os.path.lexists(path) and not os.path.isfile(path):
        raise Abort("%s is not a file" % rel)
    return path


def _write(root, files):
    """Write {path: text}, every path looked at before the first is written, and none written where one could not be."""
    todo = [(rel, _regular(root, rel), body) for rel, body in files.items()]
    for rel, path, _ in todo:
        at = path
        while not os.path.lexists(at):
            at = os.path.dirname(at)
        if not os.access(at, os.W_OK):
            raise Abort("%s cannot be written: %s is read-only" % (rel, os.path.relpath(at, root)))
    for _, path, body in todo:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", errors="surrogateescape", newline="") as fh:
            fh.write(body)


def foundation(into, answers, replace=(), ci=None):
    files = _rendered(_answers(answers), ci)
    lost = sorted(set(replace) - set(files))
    if lost:
        raise Abort("--replace %s: no file of the foundation" % lost[0])
    out, write = {"written": [], "kept": [], "same": []}, {}
    for rel in sorted(files):
        path = _regular(into, rel)
        there = None
        if os.path.exists(path):
            with open(path, "rb") as fh:
                there = fh.read()
        if rel == ".gitignore" and there is not None:  # the user's own lines stay, and the foundation's are added once
            mine = there.decode("utf-8", "surrogateescape")
            lost = [ln for ln in files[rel].splitlines() if ln not in mine.splitlines()]
            if not lost:
                out["same"].append(rel)
                continue
            write[rel] = mine + ("" if mine.endswith("\n") or not mine else "\n") + "\n".join(lost) + "\n"
            out["written"].append(rel)
        elif there == files[rel].encode("utf-8"):
            out["same"].append(rel)
        elif there is None or rel in replace:
            write[rel] = files[rel]
            out["written"].append(rel)
        else:
            out["kept"].append(rel)
    _write(into, write)
    return out


SOURCE_RE = re.compile(r"^(index\.(yaml|json)|catalog\.yaml|(radar/)?radar\.(yaml|yml|json|csv))$")  # architecture-grounding's validity gate
STANDARD_RE = re.compile(r"^standards/(?:.+/)?(STD-[A-Z0-9]+-\d+)[^/]*\.md$")
HOUSEKEEPING_RE = re.compile(r"^(README|LICEN[CS]E|COPYING|NOTICE|SECURITY|CODEOWNERS|AGENTS|CLAUDE)[^/]*$|^\.git|^(docs/)?CODEOWNERS$|^\.editorconfig$", re.I)


def _sources(files):
    """(what an architecture repository holds, ADRs that stand with neither a catalog nor a radar): a code repository keeps
    ADRs of its own, so they alone make none."""
    kept = [p for p in files if SOURCE_RE.match(p)]
    adrs = [p for p in files if p.endswith(".md") and p.startswith(S.ADR_DIRS)]
    return (sorted(kept + adrs), []) if kept else ([], adrs)


def _has(root, ref):
    return H.commit_of(root, ref) is not None


def _branches(root, at):
    return [r[len(at):] for r in H.refs(root, at) if r != "refs/remotes/origin/HEAD"]


def _set_up(root, ref):
    """Whether <ref> holds what a run of this command writes first and no other work is likely to add."""
    return {"index.yaml", P.LEDGER} <= set(H.list_files(root, ref))


RUN_BRANCH_RE = re.compile(r"(^|/)(init|standards)-\d{4}-\d{2}-\d{2}(-[0-9a-z]+)?$")  # what this command calls the branch it cuts


def _default(root, branch, heads=None):
    """Origin's HEAD branch; where nothing recorded it, the branch of origin that can only be it; with no branch on origin,
    the same of this clone's own, a run's branch never being it. Empty where nothing tells it."""
    name = (H.git(root, "symbolic-ref", "--quiet", "refs/remotes/origin/HEAD", none=1) or "").strip()[len("refs/remotes/origin/"):]
    if name and _has(root, "refs/remotes/origin/" + name):
        return name
    theirs, mine = [b for b in _branches(root, "refs/remotes/origin/") if heads is None or b in heads], _branches(root, "refs/heads/")
    held = theirs or mine
    usual = [b for b in ("main", "master") if b in held]
    if branch in usual or not held:
        return branch
    if usual:
        return usual[0]
    if theirs or not branch or branch not in mine:  # the last, a branch with no commit yet
        return held[0] if len(held) == 1 else branch
    others = [b for b in mine if b != branch and not RUN_BRANCH_RE.search(b)]
    ready = [b for b in others if _set_up(root, "refs/heads/" + b)]
    if ready and "standards-" in branch:  # a run that adds standards was cut from a branch that is set up
        return ready[0]
    others = [b for b in others if b not in ready]
    # a run's branch, committed to or stopped before that
    ours = RUN_BRANCH_RE.search(branch) or _set_up(root, "HEAD") or all(os.path.isfile(os.path.join(root, p)) for p in ("index.yaml", P.LEDGER))
    return others[0] if others and ours else branch


def _standards(files):
    """The ids of the standards among <files>, whatever a file is called behind its id."""
    return {m.group(1) for m in map(STANDARD_RE.search, files) if m}


def _new_standards(root, at, ref):
    """The ids of the standards <ref> added since it left <at>: a file the default branch renamed since is none."""
    base = (H.git(root, "merge-base", at, ref, none=1) or "").strip()
    held = _standards(H.list_files(root, ref))
    return held - _standards(H.list_files(root, base)) if base else held


def _host(root):
    """github or gitlab where origin's host name says so. The URL can hold a credential, so it is never shown."""
    url = (H.git(root, "config", "--get", "remote.origin.url", none=1) or "").strip()
    m = re.match(r"^(?:[A-Za-z][A-Za-z0-9+.-]*://)?(?:[^/@]*@)?([^/:]+)[:/]", url)
    return next((h for h in ("github", "gitlab") if m and h in m.group(1).lower()), None)


def _dirty(root):
    """(the paths git calls changed or untracked, those of them that may not be: nothing of theirs is staged). On a Mac an accented name can stand
    composed in the tree and decomposed on disk, or the other way round, and each setting of core.precomposeunicode calls
    one of the two changed: a name is only where both do."""
    def read(precompose=None):
        records, doubt = H.changes(root, precompose)
        return list(dict.fromkeys(p for _, paths in records for p in paths)), {paths[0] for xy, paths in records if xy[0] == " "} & doubt
    one = lambda p: unicodedata.normalize("NFC", p)
    dirty, doubt = read()
    if not all(p.isascii() for p in dirty):
        both = set.intersection(*({one(p) for p in read(v)[0]} for v in ("true", "false")))
        dirty = [p for p in dirty if one(p) in both]
    return dirty, [p for p in dirty if p in doubt]


def state(root, heads=None):
    H.check_top(root)
    branch = H.git(root, "branch", "--show-current").strip()
    dirty, unsure = _dirty(root)
    default = _default(root, branch, heads)
    remotes = [H.quoted(name) for name in H.git(root, "remote").split("\n") if name]  # one can be named by its URL
    local, theirs = "refs/heads/" + default, "refs/remotes/origin/" + default
    out = {"commit": None, "branch": branch, "default": default, "host": _host(root), "remotes": remotes, "dirty": dirty, "unsure": unsure, "ahead": 0, "behind": 0,
           "origin": "none" if "origin" not in remotes else "ok" if _has(root, theirs) else "empty",
           "sources": [], "adrs": [], "other": [], "other_count": 0, "pending": [], "add": False, "adding": []}
    at = next((r for r in (local, theirs, "HEAD") if _has(root, r)), None)
    if not at or not _has(root, "HEAD") and not _has(root, local):
        return out  # nothing here yet; what origin holds has to be pulled
    files = H.list_files(root, H.resolve(root, at))
    sources, adrs = _sources(files)
    other = [p for p in files if not HOUSEKEEPING_RE.match(p) and p not in sources and p not in adrs]
    out.update(commit=H.git(root, "rev-parse", "--short", at).strip(), sources=sources, adrs=adrs, other=other[:20], other_count=len(other))
    if out["origin"] == "ok" and at == local:
        out["behind"], out["ahead"] = (int(n) for n in H.git(root, "rev-list", "--left-right", "--count", "%s...%s" % (theirs, local)).split())
    for ref in H.unmerged(root, at, "refs/heads", "refs/remotes/origin"):
        if H.gone(ref, heads):
            continue
        # a run's branch holds both files from its first commit, and a branch that only adds an ADR is somebody's work
        if ref not in ("refs/remotes/origin/HEAD", theirs) and _set_up(root, ref) and not {"index.yaml", P.LEDGER} & set(files):
            out["pending"].append(re.sub(r"^refs/(heads|remotes)/", "", ref))
        if sources and ref not in ("refs/remotes/origin/HEAD", theirs) and _new_standards(root, at, ref) - _standards(files):
            out["adding"].append(re.sub(r"^refs/(heads|remotes)/", "", ref))
    out["add"] = {"index.yaml", "templates/STD-template.md"} <= set(files)
    return out


# --- the inventory -----------------------------------------------------------------------

UNREAD_RE = re.compile(r"(^|/)(go\.mod|CMakeLists\.txt|conanfile\.(txt|py)|vcpkg\.json|[^/]+\.tf|pom\.xml|build\.gradle(\.kts)?|build\.sbt|Cargo\.toml|Gemfile|Pipfile|Podfile|Package\.swift|pubspec\.yaml"
                       r"|mix\.exs|setup\.(py|cfg)|environment\.ya?ml|deno\.jsonc?|Chart\.yaml|[^/]*requirements[^/]*\.(txt|in)|[^/]+\.(cs|fs|vb)proj|(docker-)?compose[^/]*\.ya?ml\.\w+)$")
DOCKER_RE = re.compile(r"^(?!.*\.(?:sh|md|txt|json|ya?ml|html?|orig|bak|dockerignore)$)(?!dockerfile[._-].*\.?(?:py|js|ts|tsx|go|rb|rs|java)$)"
                       r"(.+\.)?([Dd]ockerfile|DOCKERFILE|[Cc]ontainerfile)([._-][^/]+)?$")  # Dockerfile.go is an image's, dockerfile.go a program's
COMPOSE_RE = re.compile(r"^(docker-)?compose[^/]*\.ya?ml$")
REQUIREMENTS_RE = re.compile(r"(^|/)(requirements([-_.][\w.-]+)?|(dev|develop|development|tests?|testing|lint|docs?|ci|prod|production|base|common|build"
                             r"|min|minimal|optional|extras?|local|runtime)[-_.]requirements|requirements/[^/]+)\.(txt|in)$")
# What a name and a version look like. Anything else can hold an address with a credential in it, and is never repeated.
NAME_RES = {"npm": re.compile(r"^(@[\w.~-]+/)?[\w.~-]+$"), "composer": re.compile(r"^(php|[\w.-]+/[\w.-]+)$"), "python": re.compile(r"^[\w.-]+$"),
            "container": re.compile(r"^([\w.-]+(:\d+)?/)?[\w.-]+(/[\w.-]+)*$")}
VERSION_RE = re.compile(r"^[\w.*+~^<>=!|, -]*(#[0-9a-f]{6,40}\b[\w.*+~^<>=!|, -]*)?(@(dev|alpha|beta|RC|stable))?$")
IMAGE_RE = re.compile(r"^((?:[\w.-]+(?::\d+)?/)?[\w.-]+(?:/[\w.-]+)*)(?::([\w.-]+))?(?:@sha256:[0-9a-f]+)?$")
DEV_RE = re.compile(r"(^|[-_./])(dev|develop|development|test|tests|testing|lint|docs|ci)($|[-_./])", re.I)
PIP_RE = re.compile(r"^([A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)\s*(?:\[[^\]]*\])?\s*\(?((?:[<>=!~][^;)]*)?)\)?\s*(?:;.*|@.*)?$")


# What no package file declares: the languages of a clone's own source files, by their endings, and what runs it.
LANGUAGES = {"py": "Python", "sh": "Bash", "bash": "Bash", "js": "JavaScript", "mjs": "JavaScript", "cjs": "JavaScript", "jsx": "JavaScript", "ts": "TypeScript", "mts": "TypeScript",
             "tsx": "TypeScript", "php": "PHP", "rb": "Ruby", "go": "Go", "rs": "Rust", "java": "Java", "kt": "Kotlin", "swift": "Swift", "cs": "C#", "c": "C", "cc": "C++", "cpp": "C++",
             "dart": "Dart", "scala": "Scala", "ex": "Elixir", "exs": "Elixir", "pl": "Perl", "lua": "Lua", "ps1": "PowerShell"}
# {ecosystem: {package or image: the technology it names}}
SAID_BY = {"npm": {"typescript": "TypeScript", "node": "JavaScript"}, "composer": {"php": "PHP"}, "python": {"python": "Python"},
           "container": {"python": "Python", "node": "JavaScript", "php": "PHP", "ruby": "Ruby", "golang": "Go", "rust": "Rust", "openjdk": "Java", "eclipse-temurin": "Java", "amazoncorretto": "Java",
                         "swift": "Swift", "dart": "Dart", "elixir": "Elixir", "perl": "Perl", "bash": "Bash", "docker": "Docker"}}
RUNS_ON = ((re.compile(r"^\.github/workflows/[^/]+\.ya?ml$"), "GitHub Actions"), (re.compile(r"^\.gitlab-ci\.yml$"), "GitLab CI/CD"), (re.compile(r"(^|/)Jenkinsfile$"), "Jenkins"),
           (re.compile(r"^\.circleci/config\.yml$"), "CircleCI"), (re.compile(r"^azure-pipelines\.yml$"), "Azure Pipelines"), (re.compile(r"^bitbucket-pipelines\.yml$"), "Bitbucket Pipelines"),
           (re.compile(r"(^|/)\.claude-plugin/(plugin|marketplace)\.json$"), "Claude Code plugins"))
FEW = 5  # a language with fewer files than this, and under a tenth of the clone's, is most often a helper script's
# what a test brings along is no part of the product; a folder that is only called `fixtures`, beside no tests, is
FIXTURE_RE = re.compile(r"(^|/)(__fixtures__|testdata|test[-_]fixtures?)/|(^|/)(__tests__|tests?|specs?|e2e|testing|selftests?)/(.*/)?fixtures?/")


def _undeclared(seen, rows, name):
    """{technology: (its files, whether they are few)} of <seen>, the same for one clone: a language no package or image there
    names, and what the clone runs on."""
    said = {SAID_BY[eco].get(package.rsplit("/", 1)[-1].lower()) for eco, package, _, place in rows if place["repo"] == name and not FIXTURE_RE.search(place["path"])}
    spoken = set(LANGUAGES.values())
    total = sum(len(paths) for what, paths in seen.items() if what in spoken)
    return {what: (paths, what in spoken and len(paths) < FEW and len(paths) * 10 < total) for what, paths in seen.items() if what not in said}


def _line(lines, pattern, start=0):
    """The number, from 1, of the first line at or after index <start> that matches, or 0."""
    return next((n + 1 for n in range(start, len(lines)) if re.search(pattern, lines[n])), 0)


def _loaded(load, text):
    try:
        return load(text)
    except RecursionError:
        raise ValueError("it is nested too deep to be read")


def _json(text):
    data = _loaded(json.loads, text)
    if not isinstance(data, dict):
        raise ValueError("it holds no object")
    return data


def _json_section(text, data, section):
    """(name, version, line) of each entry of a flat object at the top level of a package file."""
    held = data.get(section)
    for name, version in (held.items() if isinstance(held, dict) else ()):
        if not isinstance(version, str):
            continue
        at = 0
        for m in re.finditer(r'"%s"\s*:\s*\{([^{}]*)\}' % re.escape(section), text):
            k = re.search(r"%s\s*:" % re.escape(json.dumps(name, ensure_ascii=False)), m.group(1))
            if k:
                at = m.start(1) + k.start()
                break
        yield name, version, text.count("\n", 0, at) + 1


def _npm(text, path):
    data = _json(text)
    for name, version, n in _json_section(text, data, "engines"):
        if name == "node":
            yield name, "platform", version, n
    for section, group in (("dependencies", "runtime"), ("optionalDependencies", "runtime"), ("devDependencies", "dev")):
        for name, version, n in _json_section(text, data, section):
            alias = re.match(r"npm:(@?[^@]+)(?:@(.*))?$", version)
            if re.match(r"npm:[~^<>=v]*\d[^@]*$", version):  # Yarn's way to write a plain version
                version = version[4:]
            elif re.match(r"npm:[^@/]*$", version):  # Yarn's for a tag or for any
                version = version[4:]
            elif alias and NAME_RES["npm"].match(alias.group(1)) and VERSION_RE.match(alias.group(2) or ""):
                name, version = alias.group(1), alias.group(2) or ""
            if not re.match(r"(workspace|file|link|portal):|\.{0,2}/", version):
                yield name, group, version, n


def _composer(text, path):
    data = _json(text)
    for section, group in (("require", "runtime"), ("require-dev", "dev")):
        for name, version, n in _json_section(text, data, section):
            if name == "php" or "/" in name:
                yield name, "platform" if name == "php" else group, version, n


EGG_RE = re.compile(r"^(?:-e\s+|--editable[ =]\s*)?((?:git|hg|svn|bzr)\+\S+?|https?://\S+?)#(?:\S*&)?egg=([A-Za-z0-9][\w.-]*)")


def _pip(line):
    """(name, version) of one requirement, or None for an option, a path or a URL that gives no name."""
    egg = EGG_RE.match(line.strip())
    if egg:
        return egg.group(2).lower(), egg.group(1)
    m = PIP_RE.match(" ".join(re.sub(r"(^|\s)#.*$|\s--?[A-Za-z].*$|\\$", "", line.rstrip()).split()))
    return (m.group(1).lower(), m.group(2).strip()) if m else None


def _requirements(text, path):
    for n, ln in enumerate(text.split("\n"), 1):
        got = _pip(ln)
        if got:
            yield got[0], "dev" if DEV_RE.search(path) else "runtime", got[1], n
        elif re.match(r"\s*(?:-e\s+|--editable[ =]\s*)?(?:(?:git|hg|svn|bzr)\+|https?://)", ln):
            yield None, None, "a package asked for by its address alone, which is not shown", n


def _pyproject(text, path):
    import tomllib  # Python 3.11's; without it the file is listed as unread
    data, lines = _loaded(tomllib.loads, text), text.split("\n")

    def table(*keys):
        at = data
        for k in keys:
            at = at.get(k) if isinstance(at, dict) else None
        return at if isinstance(at, dict) else {}

    def listed(held, header, group):
        start = _line(lines, header)
        for spec in held if isinstance(held, list) else ():
            got = _pip(spec) if isinstance(spec, str) else None
            if got:
                yield got[0], group, got[1], _line(lines, r"[\"']%s[\"']" % re.escape(spec), max(start - 1, 0)) or start or 1

    project = table("project")
    if isinstance(project.get("requires-python"), str):
        yield "python", "platform", project["requires-python"], _line(lines, r"^\s*requires-python\s*=") or 1
    yield from listed(project.get("dependencies"), r"^\s*dependencies\s*=", "runtime")
    for name, held in table("project", "optional-dependencies").items():
        yield from listed(held, r"optional-dependencies", "dev" if DEV_RE.search(name) else "runtime")
    for held in table("dependency-groups").values():
        yield from listed(held, r"^\s*\[dependency-groups\]", "dev")
    yield from listed(table("tool", "uv").get("dev-dependencies"), r"^\s*dev-dependencies\s*=", "dev")
    for held in table("tool", "pdm", "dev-dependencies").values():
        yield from listed(held, r"^\s*\[tool\.pdm\.dev-dependencies\]", "dev")
    for name, env in table("tool", "hatch", "envs").items():
        for key in ("dependencies", "extra-dependencies"):
            yield from listed(env.get(key) if isinstance(env, dict) else None, r"^\s*\[tool\.hatch\.envs\.%s\]" % re.escape(name), "dev")
    for key in ("dependencies", "optional-dependencies"):
        held = table("tool", "setuptools", "dynamic").get(key)
        for f in [held] if key == "dependencies" else held.values() if isinstance(held, dict) else ():
            files = f.get("file") if isinstance(f, dict) else None
            for name in [files] if isinstance(files, str) else files if isinstance(files, list) else ():
                if isinstance(name, str) and not REQUIREMENTS_RE.search(name):
                    yield None, None, "its dependencies stand in another file, which is not read", _line(lines, re.escape(name)) or 1
    poetry = [("tool.poetry.dependencies", table("tool", "poetry", "dependencies"), "runtime"),
              ("tool.poetry.dev-dependencies", table("tool", "poetry", "dev-dependencies"), "dev")]
    poetry += [("tool.poetry.group.%s.dependencies" % g, table("tool", "poetry", "group", g, "dependencies"), "dev") for g in table("tool", "poetry", "group")]
    for header, held, group in poetry:
        start = _line(lines, r"^\s*\[%s\]" % re.escape(header))
        for name, v in held.items():
            if isinstance(v, dict):
                at = v.get("version") or v.get("git") and "git+%s" % v["git"] or v.get("url")
                if not isinstance(at, str):
                    continue  # a folder of this repository
                v = "git:" if at.startswith("git+") else at
            v = v if isinstance(v, str) else ""
            yield name.lower(), "platform" if name == "python" else group, v, _line(lines, r"^\s*[\"']?%s[\"']?\s*=" % re.escape(name), start) or start or 1


def _expand(ref, known):
    """An image reference with its variables filled from <known> or their own defaults, and a NUL for one that has neither."""
    return re.sub(r"\$\{(\w+)(?::?([-?+])([^}]*))?\}|\$(\w+)",
                  lambda m: known.get(m.group(1) or m.group(4)) or (m.group(3) if m.group(2) == "-" else "\0"), ref)


def _found(ref, n):
    """One image as a reader yields it, or that none could be told. The reference is not repeated: it may hold anything."""
    ref = re.sub(r":[^:/]*\0[^:/]*$", "", ref or "")  # its name is there, and its version a variable's
    m = IMAGE_RE.match(ref)
    if not m:
        return None, None, "an image named by a variable with no default, or by no image's name", n
    return re.sub(r"^(docker\.io/)?(library/)?", "", m.group(1)), "platform", m.group(2) or "", n


def _instructions(text):
    """(line, instruction) of a Dockerfile: a continued one joined, its comments and the bodies of its heredocs left out."""
    lines, held, at, ends = text.split("\n"), "", 0, []
    escape = "\\"
    for ln in lines:
        m = re.match(r"^#\s*(\w+)\s*=\s*(\S+)\s*$", ln)
        if not m:
            break
        escape = "`" if m.group(1).lower() == "escape" and m.group(2) == "`" else escape
    for n, ln in enumerate(lines, 1):
        if ends:
            if ln.strip() == ends[0]:
                ends.pop(0)
            continue
        if ln.lstrip().startswith("#") or held and not ln.strip():
            continue
        at = at if held else n
        held += ln.rstrip()
        if held.endswith(escape):
            held = held[:-1] + " "
            continue
        if re.match(r"\s*(RUN|COPY|ADD)\s", held, re.I):
            ends = re.findall(r"(?<!<)<<-?\s*[\"']?([A-Za-z_]\w*)[\"']?", held)
        yield at, held.strip()
        held = ""
    if held:
        yield at, held.strip()


def _dockerfile(text, path):
    known, stages = {}, {"scratch"}
    for n, ln in _instructions(text):
        arg = re.match(r"^ARG\s+(\w+)=[\"']?([^\"'\s]*)", ln, re.I)
        m = re.match(r"^FROM\s+(?:--\S+\s+)*(\S+)(?:\s+AS\s+(\S+))?", ln, re.I)
        copied = re.findall(r"(?i)^COPY\s+(?:--\S+\s+)*?--from=(\S+)", ln)
        if re.match(r"RUN\s", ln, re.I):  # a mount can come from an image too
            copied = [f for o in re.findall(r"--mount=(\S+)", ln) for f in re.findall(r"(?:^|,)from=([^,]+)", o)]
        if arg:
            known.setdefault(arg.group(1), arg.group(2))
        for ref in [m.group(1)] if m else copied:
            ref = _expand(ref, known)
            if ref.lower() not in stages and not (copied and ref.isdigit()):
                yield _found(ref, n)
        if m and m.group(2):
            stages.add(_expand(m.group(2), known).lower())


COMPOSE_KEY_RE = re.compile(r"^(\s*(?:-\s+)*)([\"']?)([^\"'#:{}\[\],&*!|>\s-][^\"':]*?)\2\s*:(?:\s+(.*))?$")


def _scalar(v):
    """A YAML value written on its key's line, its anchor and tag off; None for an alias, whose anchor is read where it stands."""
    v = re.sub(r"^([&!]\S+(\s+|$))+", "", v.strip())
    if v[:1] == "*" or not v:
        return None
    return v[1:].split(v[0], 1)[0] if v[0] in "\"'" else re.split(r"\s+#", v, maxsplit=1)[0].strip()


def _compose(text, path):
    """The images of the services, and of the top-level x- blocks services are made from. `image` anywhere else — a variable, a
    label, a script's text — names none. What stands in a flow map is not read, and is said."""
    held, stack, block, flow = [], [], None, None
    for n, ln in enumerate(text.split("\n"), 1):
        depth = len(ln) - len(ln.lstrip())
        if not ln.strip() or block is not None and depth > block:
            continue
        block = None
        bare = re.sub(r"\"[^\"]*\"|'[^']*'|\$\{[^}]*\}|(^|\s)#.*$", "", ln)
        balance = len(re.findall(r"[{\[]", bare)) - len(re.findall(r"[}\]]", bare))
        if flow:
            flow[1] += balance
            flow[2] += "\n" + ln
        elif not ln.lstrip().startswith("#"):
            m = COMPOSE_KEY_RE.match(ln)
            if m:
                at = len(m.group(1))
                stack = [x for x in stack if x[0] < at] + [(at, m.group(3).strip())]
                held.append((tuple(k for _, k in stack), n, m.group(4) or ""))
                if re.match(r"^(?:[&!]\S+\s+)*[|>][+-]?\d*\s*(#.*)?$", m.group(4) or ""):
                    block = at
            value = (m.group(4) or "") if m else re.sub(r"^\s*(-\s+)*", "", ln)
            if re.match(r"([&!]\S+\s+)*[{\[]", value):  # a bracket further in is text
                flow = [n, balance, ln, stack[0][1] if stack else ""]
        if flow and flow[1] <= 0:
            if (flow[3] == "services" or flow[3].startswith("x-")) and re.search(r"[{,\s][\"']?image[\"']?\s*:", flow[2]):
                yield None, None, "a service written as a flow map, which is not read", flow[0]
            flow = None
    if flow:
        yield None, None, "a bracket that is never closed: nothing after it was read", flow[0]
    paths = {p for p, _, _ in held}
    services = any(p == ("services",) for p in paths)
    for p, n, v in held:
        if p[-1] != "image" or p[:-1] + ("build",) in paths:  # built here, so the name is this project's own
            continue
        if len(p) == 3 and p[0] == "services" or p[0].startswith("x-") and len(p) in (2, 3) or not services and len(p) == 2:
            ref = _scalar(v)
            if ref and not re.search(r"\.(png|jpe?g|gif|svg|webp|avif)$", ref, re.I):  # a picture, in a file that only looks like one of Compose's
                yield _found(_expand(ref, {}), n)


def _version(v, eco=None):
    """A version as it may be shown: what looks like one, or the kind of address a package is asked for by, never the address."""
    v = v.strip()
    if VERSION_RE.match(v) or eco == "composer" and re.match(r"^dev-[\w./-]+(#[\w./-]+)?( as [\w.-]+)?$", v):  # a branch, whose name can hold a /
        return v
    kind = re.match(r"((?:git\+)?(?:https?|ssh|file)|git|github|gitlab|bitbucket):", v)
    return kind.group(1) + " URL" if kind else "URL" if re.search(r"[:/@]", v) else ""


def _text(raw):
    """A package file's text, whichever way an editor marked it as UTF-8."""
    if b"\0" in raw:
        raise ValueError("it is not UTF-8 text")
    return raw.decode("utf-8-sig", "replace")


class _Unread(ValueError):
    """git could not give a package file's content."""


def _show(root, sha, path):
    try:
        raw = H.git_bytes(root, "show", "%s:%s" % (sha, path), settings=H.AS_SPELLED)
    except Abort:
        raise _Unread("git could not read it" + (": this partial clone has not fetched it" if H.partial(root) else ""))
    return _text(raw)


def _own(eco, text):
    """The name a package file gives its own package, or None."""
    if eco in ("npm", "composer"):
        name = _json(text).get("name")
        return name if isinstance(name, str) else None
    m = re.search(r"(?ms)^\[(?:project|tool\.poetry)\]\s*$(?:(?!^\[).)*?^name\s*=\s*[\"']([^\"']+)", text)
    return m.group(1).lower() if m else None


def _catalogs(yamls, package):
    """{catalog: {package: version}} of a workspace, `default` the one with no name: pnpm's and Yarn's, a `catalog:` and a
    `catalogs:` block of a YAML file, and Bun's, the same two keys of the top-level package.json or of its `workspaces`."""
    out = {}
    for text in yamls:
        at, name = None, None
        for ln in text.split("\n"):
            if not ln.strip() or ln.lstrip().startswith("#"):
                continue
            m = re.match(r"^(\s*)[\"']?([^\s\"':][^\"':]*|@[^\"':]+)[\"']?\s*:(?:\s+(.*))?$", ln)
            if not ln[0].isspace():
                at, name = (m.group(2) if m else None), "default"
            elif m and at == "catalogs" and not (m.group(3) or "").strip():
                name = m.group(2)
            elif m and at in ("catalog", "catalogs"):
                out.setdefault(name, {}).setdefault(m.group(2), _scalar(m.group(3) or "") or "")
    try:
        data = _json(package) if package else {}
    except ValueError:
        data = {}
    for held in (data, data.get("workspaces")):
        if isinstance(held, dict):
            for name, block in [("default", held.get("catalog"))] + list((held.get("catalogs") or {}).items() if isinstance(held.get("catalogs"), dict) else ()):
                for k, v in (block.items() if isinstance(block, dict) else ()):
                    if isinstance(v, str):
                        out.setdefault(name, {}).setdefault(k, v)
    return out


def _reader(path):
    base = path.rsplit("/", 1)[-1]
    if base in ("package.json", "composer.json", "pyproject.toml"):
        return {"package.json": ("npm", _npm), "composer.json": ("composer", _composer), "pyproject.toml": ("python", _pyproject)}[base]
    if REQUIREMENTS_RE.search(path):
        return "python", _requirements
    return ("container", _dockerfile) if DOCKER_RE.match(base) else ("container", _compose) if COMPOSE_RE.match(base) else (None, None)


def _own_vendors(files):
    """The folders called `vendor` that hold a package file themselves. A CMakeLists.txt is none: it only adds what stands
    below it."""
    return {p[:p.rindex("/") + 1] for p in files if re.search(r"(^|/)vendor/[^/]+$", p) and not p.endswith("/CMakeLists.txt") and (_reader(p)[0] or UNREAD_RE.search(p))}


def _vendored(folders, held, own):
    """(the folder of fetched packages a path stands in or None, whether a tool's file there or beside it explains it). A tool puts each
    package it fetches in a folder of its own below `vendor`, so a `vendor` that holds a package file itself is somebody's
    own application, unless the file Composer or Go leaves there says otherwise."""
    for i, d in enumerate(folders):
        at = "/".join(folders[:i + 1]) + "/"
        if d == "node_modules":
            return at, True
        if d == "vendor":
            if any(at + f in held for f in ("autoload.php", "modules.txt", "composer/installed.json", "composer/autoload_real.php")):
                return at, True
            if at not in own:
                return at, any(at[:-len("vendor/")] + f in held for f in ("composer.json", "go.mod", "Gemfile", "Cargo.toml"))
    return None, False


ONE_NAME = {"go.mod", "CMakeLists.txt", "conanfile.txt", "conanfile.py", "vcpkg.json", "pom.xml", "build.gradle", "build.gradle.kts", "build.sbt", "Cargo.toml", "Gemfile",
            "Pipfile", "Podfile", "Package.swift", "pubspec.yaml", "mix.exs", "setup.py", "setup.cfg", "environment.yml", "environment.yaml", "deno.json", "deno.jsonc", "Chart.yaml"}


def _guessed(clone, default):
    """Says so where the branch read is only the one checked out: nothing tells the clone's default."""
    told = H.git(clone, "symbolic-ref", "--quiet", "refs/remotes/origin/HEAD", none=1)
    held = _branches(clone, "refs/remotes/origin/") or _branches(clone, "refs/heads/")
    return {} if told or default in ("main", "master") or len(held) < 2 else {"guessed": True}


def inventory(clones):
    out, rows, own = {"repos": [], "technologies": [], "undeclared": [], "unread": [], "problems": []}, [], set()  # own: (clone, ecosystem, name)
    bare, enough = {}, set()  # technology no package file declares -> its places; those with more than a few files in a clone
    for clone in clones:
        try:
            H.resolve(clone, "HEAD")
        except Abort as e:
            raise Abort("%s: %s" % (clone, "it has no commit" if "unknown ref" in str(e) else e))
        default = _default(clone, H.git(clone, "branch", "--show-current").strip())
        sha = H.resolve(clone, next((r for r in ("refs/remotes/origin/" + default, "refs/heads/" + default) if default and _has(clone, r)), "HEAD"))
        name = (P._repo_path(clone) or "").rsplit("/", 1)[-1]
        name = name if "/" in (P._repo_path(clone) or "") and re.fullmatch(r"[\w.-]+", name) else os.path.basename(os.path.realpath(clone))
        if name in [r["name"] for r in out["repos"]]:
            raise Abort("two clones are named %s" % name)
        commit, date = H.git(clone, "log", "-1", "--format=%h %cs", sha).split()
        out["repos"].append(dict({"name": name, "commit": commit, "date": date, "branch": default}, **_guessed(clone, default)))
        files, catalogs = sorted(H.list_files(clone, sha)), {}
        held, vendors = set(files), _own_vendors(files)
        named, dim = set(), []
        try:  # a Compose file can have any name: one with services at its top, and an image or a build under them
            if H.partial(clone):  # at a file it lacks, some gits exit 1, macOS's 2.54 among them, as where none matches
                raise Abort("each file is looked at by itself")
            hits = H.git(clone, "grep", "--no-color", "-lzE", "^[^a-zA-Z0-9#[:space:]-]{0,4}services[\"']?[[:space:]]*:", sha, "--", "*.yml", "*.yaml", none=1)
            named = {p.split(":", 1)[1] for p in (hits or "").split("\0") if ":" in p}
        except Abort:  # a grep ends at the first file a partial clone lacks, so each is looked at by itself
            for p in files:
                folders = p.split("/")[:-1]
                fetched, known = _vendored(folders, held, vendors)
                if not p.endswith((".yml", ".yaml")) or _reader(p)[0] or known or not fetched and any(d.startswith(".") for d in folders):
                    continue
                try:
                    if re.search(r"(?m)^[^a-zA-Z0-9#\s-]{0,4}services[\"']?[^\S\n]*:", _show(clone, sha, p)):
                        named.add(p)
                except _Unread:
                    dim.append(p)
                except ValueError:
                    pass

        def lost(kind, path, line, why):
            if not FIXTURE_RE.search(path):
                out["problems"].append(dict(H.problem(kind, path, line, why), repo=name))

        def catalogued(path, text, name, package):
            """The version a package file's `catalog:` stands for: of its own folder's workspace, or of the nearest above it
            that gives one, and none above the folder of a pnpm-workspace.yaml, where pnpm's workspace ends. text is the
            file's own, read already."""
            folder = path.rsplit("/", 1)[0] + "/" if "/" in path else ""
            while True:
                if folder not in catalogs:
                    texts = {}
                    for f in ("pnpm-workspace.yaml", ".yarnrc.yml", "package.json"):
                        try:
                            texts[f] = text if folder + f == path else _show(clone, sha, folder + f) if folder + f in held else ""
                        except ValueError as e:
                            texts[f] = ""
                            if f != "package.json":  # that one is read, and said, for itself
                                lost("unreadable", folder + f, 0, str(e))
                    catalogs[folder] = _catalogs((texts["pnpm-workspace.yaml"], texts[".yarnrc.yml"]), texts["package.json"])
                version = catalogs[folder].get(name, {}).get(package, "")
                if version or not folder or folder + "pnpm-workspace.yaml" in held:
                    return version
                folder = folder[:folder.rstrip("/").rfind("/") + 1]

        skipped, seen = {}, {}  # kind -> its one entry in `unread`; technology -> the files that show it

        def unread(path, kind):
            if FIXTURE_RE.search(path):
                return
            if kind in skipped:
                skipped[kind]["more"] = skipped[kind].get("more", 0) + 1
            else:
                skipped[kind] = {"repo": name, "path": path}
                out["unread"].append(skipped[kind])

        for path in files:
            folders = path.split("/")[:-1]
            eco, reader = _reader(path)
            fetched, known = _vendored(folders, held, vendors)
            if fetched:
                if not known and (eco or path in named or UNREAD_RE.search(path)):
                    unread(fetched, fetched)
                continue
            if not FIXTURE_RE.search(path):
                hidden = any(d.startswith(".") for d in folders)
                spoken = LANGUAGES.get(path.rsplit(".", 1)[-1].lower()) if "." in path.rsplit("/", 1)[-1] and not hidden else None
                for what in [spoken] * bool(spoken) + [w for pattern, w in RUNS_ON if pattern.search(path)]:
                    seen.setdefault(what, []).append(path)
            if not eco and path in named and not any(d.startswith(".") for d in folders):
                try:
                    said = _show(clone, sha, path)
                    if re.search(r"(?m)(^\s+|[{,]\s*)[\"']?(image|build)[\"']?\s*:", said):
                        eco, reader = "container", _compose
                except ValueError:
                    pass
            if not eco or any(d.startswith(".") for d in folders):  # a hidden folder's container is a tool's more often than the product's
                if eco:
                    unread(path, path)
                elif UNREAD_RE.search(path):  # one entry for a kind, however many modules or crates there are
                    base = path.rsplit("/", 1)[-1]
                    unread(path, base if base in ONE_NAME else re.sub(r"^.*(?=\.\w+$)", "", base))
                continue
            if eco == "container" and not FIXTURE_RE.search(path):
                seen.setdefault("Docker", []).append(path)
            try:
                text = _show(clone, sha, path)
                got = list(reader(text, path))
                if eco != "container" and not REQUIREMENTS_RE.search(path):
                    own.add((name, eco, _own(eco, text)))
            except ImportError:
                unread(path, "pyproject.toml")
                continue
            except ValueError as e:
                lost("unreadable", path, 0, " ".join(str(e).split()))
                continue
            for package, group, version, n in got:
                if package is None or not NAME_RES[eco].match(package):
                    lost("unknown-image" if eco == "container" else "unknown-package", path, n, version if package is None else "a name that is none, not repeated here")
                    continue
                if version.startswith("catalog:"):
                    version = catalogued(path, text, version[len("catalog:"):] or "default", package)
                    version = re.sub(r"^npm:(?=[^@/]*$)", "", version)
                    if not version:
                        lost("unknown-version", path, n, "its version stands in a catalog of the workspace, and none read here gives it")
                rows.append((eco, package, group, {"repo": name, "version": _version(version, eco), "path": path, "line": n}))
        if dim:
            lost("unreadable", dim[0], 0, "git could not read it%s%s, so whether it is a Compose file is not known" % (
                " and %d more YAML files" % (len(dim) - 1) if dim[1:] else "", ": this partial clone has not fetched them" if H.partial(clone) else ""))
        for what, (paths, few) in _undeclared(seen, rows, name).items():
            most = collections.Counter(p.split("/")[0] for p in paths).most_common(1)[0][0]  # an example from where most of them stand
            bare.setdefault(what, []).append({"repo": name, "files": len(paths), "path": next(p for p in paths if p.split("/")[0] == most)})
            enough.update([] if few else [what])
    for what in sorted(bare, key=lambda w: (w not in LANGUAGES.values(), w)):
        said = "; ".join("%s: %d file%s%s" % (p["repo"], p["files"], "s" * (p["files"] > 1), "" if H.described(p["path"]) else ", such as " + H.shown(p["path"])) for p in bare[what])
        out["undeclared"].append(dict({"name": what, "quadrant": "languages-frameworks" if what in LANGUAGES.values() else "platforms", "source": said, "places": bare[what]},
                                      **({} if what in enough else {"few": True})))
    found = {}
    for eco, package, group, place in rows:
        t = found.get((eco, package))
        if not t:
            t = found[eco, package] = {"n": len(found) + 1, "package": package, "ecosystem": eco, "group": group, "declared": []}
            out["technologies"].append(t)
        if group == "runtime" and t["group"] == "dev":
            t["group"] = "runtime"
        t["declared"].append(place)
    for t in out["technologies"]:
        if all((d["repo"], t["ecosystem"], t["package"]) in own for d in t["declared"]):
            t["own"] = True  # named like a package of the clone that asks for it: most often it is that one
        if all(FIXTURE_RE.search(d["path"]) for d in t["declared"]):
            t["fixture"] = True
    return out


# --- the radar ---------------------------------------------------------------------------

RADAR = "radar/radar.yaml"
RINGS = ("adopt", "trial", "assess", "hold", "retire")
QUADRANTS = ("languages-frameworks", "platforms", "tools", "techniques")
MOST = 4  # versions and places an entry names before it says how many more there are
RADAR_HEAD = """# The technologies in use, chosen or turned down, each in one ring:
# adopt (in use, the default choice), trial (use it on one feature and report), assess (look into it, do not ship it),
# hold (start nothing new with it), retire (remove it).
# Supporting packages are left out: type packages, build and test helpers, and add-ons of a listed entry. Add an entry
# for anything a design chooses between, or that a second package here already does.
# Versions are as declared at: %s
entries:
"""
RADAR_ENTRY = """  - id: RADAR
    type: radar
    title: "Technology radar"
    status: active
    path: radar/radar.yaml
    tags: []
"""


def _some(values, glue):
    values = list(dict.fromkeys(values))
    return glue.join(values[:MOST]) + (" and %d more" % (len(values) - MOST) if len(values) > MOST else "")


def radar(root, inv, plan, check=False):
    known, bare = {t["n"]: t for t in inv["technologies"]}, {u["name"]: u for u in inv.get("undeclared", [])}
    entries = plan.get("entries") if isinstance(plan, dict) else None
    if not isinstance(entries, list) or not entries or not all(isinstance(e, dict) for e in entries):
        raise Abort("the plan holds no entries")
    said = lambda v: re.sub(r"[\x7f-\x9f]", lambda m: "\\u%04x" % ord(m.group(0)), json.dumps(v, ensure_ascii=False))
    out, names, used = [], set(), set()
    for i, e in enumerate(entries, 1):
        pick, extra = e.get("pick", []), e.get("undeclared", [])
        ours = e.get("components"), e.get("source")  # a technology no file declares: a managed service, a hosted platform
        if not isinstance(extra, list) or not all(isinstance(w, str) and w in bare for w in extra) or len(set(extra)) != len(extra):
            raise Abort("entry %d: undeclared names nothing the inventory lists there, or one twice" % i)
        if (pick or extra) and ours != (None, None):
            raise Abort("entry %d: components and source are the inventory's to say where it picks from one" % i)
        if not pick and not extra and not (isinstance(ours[0], list) and all(isinstance(c, str) and c.isprintable() for c in ours[0])
                             and isinstance(ours[1], str) and ours[1] and ours[1].isprintable()):
            raise Abort("entry %d: pick names no technology of the inventory, and no components and source are given" % i)
        if pick and not isinstance(pick, list) or pick and any(type(n) is not int or n not in known or n in used for n in pick) or pick and len(set(pick)) != len(pick):
            raise Abort("entry %d: pick names no technology of the inventory, or one already taken" % i)
        used |= set(pick)
        packages = list(dict.fromkeys(known[n]["package"] for n in pick))
        name, ring, note = e.get("name") or (packages[0] if len(packages) == 1 else extra[0] if not packages and len(extra) == 1 else None), e.get("ring", "adopt"), e.get("note", "")
        for what, v in (("name", name), ("note", note)):
            if not isinstance(v, str) or not (v or what == "note") or v and not v.isprintable():
                raise Abort("entry %d: give its %s as one line of text" % (i, what))
        if name.casefold() in names:
            raise Abort("entry %d: %s is there twice" % (i, name))
        if ring not in RINGS or e.get("quadrant") not in QUADRANTS:
            raise Abort("entry %d: its ring is one of %s, and its quadrant one of %s" % (i, ", ".join(RINGS), ", ".join(QUADRANTS)))
        names.add(name.casefold())
        places = sorted((d for n in pick for d in known[n]["declared"]), key=lambda d: (d["repo"], d["path"], d["line"]))
        versions = _some([d["version"] for d in places if d["version"] not in ("", "*")], ", ")
        others = [p for p in packages if p.casefold() != name.casefold()]
        about = " ".join(x for x in (versions, "(%s)" % _some(others, ", ") if others else "") if x)
        out.append("  - name: %s\n    ring: %s\n    quadrant: %s\n    components: %s\n    note: %s\n    source: %s\n" % (
            said(name), ring, e["quadrant"], said(sorted({d["repo"] for d in places} | {p["repo"] for w in extra for p in bare[w]["places"]}) if pick or extra else ours[0]), said(". ".join(x for x in (about, note) if x)),
            said("; ".join([_some(["%s %s:%d" % (d["repo"], d["path"], d["line"]) for d in places], "; ")] * bool(pick) + [bare[w]["source"] for w in extra]) if pick or extra else ours[1])))
    with open(_regular(root, "index.yaml"), encoding="utf-8", newline="") as fh:
        catalog = fh.read()
    if not re.search(r"^artifacts:\s*$", catalog, re.M):
        raise Abort("index.yaml holds no artifacts: list")
    files = {RADAR: RADAR_HEAD % ", ".join("%s %s (%s)" % (r["name"], r["commit"], r["date"]) for r in inv["repos"]) + "".join(out)}
    if "path: %s\n" % RADAR not in catalog:
        files["index.yaml"] = catalog + ("" if catalog.endswith("\n") else "\n") + RADAR_ENTRY
    if not check:
        _write(root, files)
    return {"written": [] if check else sorted(files), "entries": len(out)}


def selftest():
    failures = []
    me = os.path.abspath(__file__)

    def check(ok, what):
        if not ok:
            failures.append(what)

    def git(tmp, *args):
        subprocess.run(["git", "-C", tmp, *args], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def init(tmp, branch="main"):
        os.makedirs(tmp, exist_ok=True)
        git(tmp, "init", "-q", "-b", branch)
        for k, v in (("user.email", "t@example.invalid"), ("user.name", "t"), ("commit.gpgsign", "false"),
                     ("maintenance.auto", "false")):
            git(tmp, "config", k, v)

    def put(tmp, files):
        for rel, body in files.items():
            path = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(body)

    def commit(tmp, files, message="c"):
        put(tmp, files)
        git(tmp, "add", "-A")
        git(tmp, "commit", "-q", "--allow-empty", "-m", message)

    def text(*path):
        with open(os.path.join(*path), encoding="utf-8", newline="") as fh:
            return fh.read()

    def tree(tmp):
        return sorted(os.path.relpath(os.path.join(d, f), tmp).replace(os.sep, "/")
                      for d, _, fs in os.walk(tmp) for f in fs if ".git" not in os.path.relpath(d, tmp).split(os.sep))

    def cli(*args):
        r = subprocess.run([sys.executable, me, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            out = json.loads(r.stdout) if r.returncode == 0 else None
        except ValueError:
            out = None
        return r.returncode, out or {}, r.stderr.decode("utf-8", "replace")

    # --- the foundation
    A = {"project": "Müller & Søn's: \"One\"", "approver": "The architect", "date": "2026-12-23"}
    WRITTEN = [".gitignore", "CONTRIBUTING.md", "GLOSSARY.md", "README.md", "applied.yaml", "decisions/ADR-0001-record-architecture-decisions.md",
               "decisions/README.md", "index.yaml", "templates/ADR-template.md", "templates/PAT-template.md", "templates/PRI-template.md",
               "templates/STD-template.md", "templates/radar.yaml", "tests/test_architecture.py"]
    with tempfile.TemporaryDirectory() as tmp:
        def answers(**over):
            put(tmp, {"answers.json": json.dumps(dict(A, **over))})
            return os.path.join(tmp, "answers.json")
        ar = os.path.join(tmp, "arch")
        init(ar)
        commit(ar, {"LICENSE": "MIT\n"})
        code, out, err = cli("--foundation", answers(), "--root", ar)
        check(code == 0 and sorted(out.get("written", [])) == WRITTEN and out.get("kept") == out.get("same") == [], "foundation_writes_all: %s %r" % (err, out))
        check(tree(ar) == sorted(WRITTEN + ["LICENSE"]), "foundation_writes_what_it_says: %r" % tree(ar))
        left = [p for p in tree(ar) if "{{" in text(ar, p)]
        check(left == [], "foundation_fills_every_placeholder: %r" % left)
        if code == 0:
            check(A["project"] in text(ar, "README.md") and 'deciders: "The architect"' in text(ar, WRITTEN[5]), "foundation_names_the_project")
            entries, bad = P.parse_ledger(text(ar, "applied.yaml"))
            check([(e["source"], e["outcome"], e["chapters"]) for e in entries] == [("ADR-0001", "applied", ["README.md"])] and not bad,
                  "foundation_ledger_parses: %r %r" % (entries, bad))
            before = {p: text(ar, p) for p in tree(ar)}
            code, out, err = cli("--foundation", answers(), "--root", ar)
            check(code == 0 and out["written"] == out["kept"] == [] and sorted(out["same"]) == WRITTEN, "foundation_same: %s %r" % (err, out))
            check(before == {p: text(ar, p) for p in tree(ar)}, "foundation_same_changes_nothing")
            commit(ar, {})
            sp = os.path.join(tmp, "specs")
            init(sp)
            commit(sp, {"README.md": "x\n"})
            got = P.collect(sp, "main", ar, "main")
            check(got["items"] == [] and got["problems"] == [] and got["done"] == 1, "foundation_ledger: %r" % got)
            # a file that was there
            put(ar, {"README.md": "# mine\n"})
            code, out, err = cli("--foundation", answers(), "--root", ar)
            check(code == 0 and out["kept"] == ["README.md"] and text(ar, "README.md") == "# mine\n", "foundation_keeps: %s %r" % (err, out))
            code, out, err = cli("--foundation", answers(), "--root", ar, "--replace", "README.md")
            check(code == 0 and out["written"] == ["README.md"] and A["project"] in text(ar, "README.md"), "foundation_replaces: %s %r" % (err, out))
            os.remove(os.path.join(ar, "GLOSSARY.md"))
            os.symlink(os.path.join(tmp, "elsewhere"), os.path.join(ar, "GLOSSARY.md"))
            code, out, err = cli("--foundation", answers(), "--root", ar, "--replace", "GLOSSARY.md")
            check(code == 2 and not os.path.exists(os.path.join(tmp, "elsewhere")), "foundation_follows_no_link: %s %r" % (err, out))
        to = os.path.join(tmp, "ignoring")
        put(to, {".gitignore": "node_modules/\n__pycache__/"})
        code, out, err = cli("--foundation", answers(), "--root", to)
        check(code == 0 and ".gitignore" in out["written"] and text(to, ".gitignore") == "node_modules/\n__pycache__/\n.pytest_cache/\n", "foundation_adds_to_gitignore: %s %r" % (err, out))
        check(".gitignore" in cli("--foundation", answers(), "--root", to)[1].get("same", []), "foundation_adds_to_gitignore_once")
        for host, path in (("github", ".github/workflows/architecture.yml"), ("gitlab", ".gitlab-ci.yml"), (None, None)):
            to = os.path.join(tmp, "ci-%s" % host)
            code, out, err = cli("--foundation", answers(), "--root", to, *(["--ci", host] if host else []))
            check(code == 0 and tree(to) == sorted(WRITTEN + ([path] if path else [])), "foundation_ci %s: %s %r" % (host, err, out))
        for n, bad in enumerate(("a\nb", "a|b", "a`b", "a{{b", "x" * 81, "", "  ", 7, None)):
            to = os.path.join(tmp, "bad-%d" % n)
            code, out, err = cli("--foundation", answers(project=bad), "--root", to)
            check(code == 2 and "project" in err and not os.path.exists(to), "answers_refused %r: %s" % (bad, err))
        for bad in ("tomorrow", "2026-99-99"):
            code, out, err = cli("--foundation", answers(date=bad), "--root", os.path.join(tmp, "bad-date"))
            check(code == 2 and "date" in err, "answers_refused date %s: %s" % (bad, err))
        code, out, err = cli("--foundation", answers(project="ACME PRI-100"), "--root", os.path.join(tmp, "bad-id"))
        check(code == 2 and "project" in err, "answers_refused: a name its own tests would read as a citation: %s" % err)
        put(tmp, {"blocked/tests": "a file"})
        code, out, err = cli("--foundation", answers(), "--root", os.path.join(tmp, "blocked"))
        check(code == 2 and tree(os.path.join(tmp, "blocked")) == ["tests"], "foundation_writes_nothing_where_it_cannot_write_all: %s %r" % (err, tree(os.path.join(tmp, "blocked"))))

    if os.name == "posix" and os.getuid():
        with tempfile.TemporaryDirectory() as tmp:
            put(tmp, {"README.md": "mine\n", "answers.json": json.dumps(A)})
            os.chmod(os.path.join(tmp, "README.md"), 0o444)
            before = tree(tmp)
            code, _, err = cli("--foundation", os.path.join(tmp, "answers.json"), "--root", tmp, "--replace", "README.md")
            check(code == 2 and "README.md" in err and tree(tmp) == before, "foundation_writes_all_or_nothing: %s %r" % (err, tree(tmp)))
            code, _, err = cli("--foundation", os.path.join(tmp, "answers.json"), "--root", tmp, "--replace", "nope.md")
            check(code == 2 and "nope.md" in err and tree(tmp) == before, "foundation_refuses_an_unknown_replace: %s" % err)

    with tempfile.TemporaryDirectory() as tmp:
        put(tmp, {"a.md": "# One\n\n```one-line``` opens a line\n\n## Two\n\n````md\n```\n# no\n```\n~~~\n````\n\n##### five\n### Three\n<!-- # no -->\n~~~sh\n# no\n~~~\n#### Four ##\n"})
        code, out, err = cli("--headings", os.path.join(tmp, "a.md"))
        check(out.get("headings") == [[1, "# One"], [5, "## Two"], [15, "### Three"], [20, "#### Four ##"]], "headings: %s %r" % (err, out))
    with tempfile.TemporaryDirectory() as tmp:
        put(tmp, {"a.md": "---\n# no\ntitle: x\n---\nTitle\n=====\n\n<!-- one\n# no\n-->\nPart\n---\n\n- item\n---\n\n| a |\n|---|\n\ntext\n\n---\n# Last\n"})
        out = cli("--headings", os.path.join(tmp, "a.md"))[1]
        check(out.get("headings") == [[5, "Title"], [11, "Part"], [23, "# Last"]], "headings_underlined: %r" % out)
    # --- the state of the target
    with tempfile.TemporaryDirectory() as tmp:
        def look(name):
            code, out, err = cli("--state", "--root", os.path.join(tmp, name))
            check(code == 0, "state %s: %s" % (name, err))
            return out

        def remote(name, branch="main", push=True, files=None):
            """A clone <name> of a bare <name>.git, whose default branch is <branch>."""
            subprocess.run(["git", "init", "-q", "--bare", "-b", branch, os.path.join(tmp, name + ".git")], check=True)
            git(os.path.join(tmp, name + ".git"), "config", "maintenance.auto", "false")  # a push starts git's own clean-up there
            r = os.path.join(tmp, name)
            init(r, branch)
            commit(r, files or {"README.md": "x\n", "LICENSE": "MIT\n"})
            git(r, "remote", "add", "origin", os.path.join(tmp, name + ".git"))
            if push:
                git(r, "push", "-q", "origin", branch)
                git(r, "remote", "set-head", "origin", "-a")
            return r

        init(os.path.join(tmp, "new"))
        commit(os.path.join(tmp, "new"), {"README.md": "x\n", "LICENSE": "MIT\n", ".gitignore": "x\n", ".github/CODEOWNERS": "* @a\n"})
        got = look("new")
        check({k: got.get(k) for k in ("branch", "default", "origin", "host", "ahead", "dirty", "sources", "other", "other_count", "pending")}
              == {"branch": "main", "default": "main", "origin": "none", "host": None, "ahead": 0, "dirty": [], "sources": [], "other": [],
                  "other_count": 0, "pending": []} and re.fullmatch(r"[0-9a-f]{7,}", got.get("commit") or ""), "state_new: %r" % got)
        init(os.path.join(tmp, "bare"))
        put(os.path.join(tmp, "bare"), {"a b.txt": "x"})
        got = look("bare")
        check("commit" in got and got["commit"] is None and got["dirty"] == ['"a b.txt"'], "state_no_commit: %r" % got)
        remote("unpushed", push=False)
        got = look("unpushed")
        check(got.get("origin") == "empty" and got.get("default") == "main", "state_empty_origin: %r" % got)
        r = remote("old", "master")
        got = look("old")
        check((got.get("default"), got.get("branch"), got.get("origin"), got.get("ahead")) == ("master", "master", "ok", 0), "state_master: %r" % got)
        git(r, "remote", "set-head", "origin", "-d")
        git(r, "switch", "-q", "-c", "work")
        commit(r, {"README.md": "y\n"})
        got = look("old")
        check((got.get("default"), got.get("branch"), got.get("origin")) == ("master", "work", "ok"), "state_no_origin_head: %r" % got)
        git(r, "switch", "-q", "master")
        commit(r, {"README.md": "z\n"})
        check(look("old").get("ahead") == 1, "state_ahead")
        git(r, "switch", "-q", "--detach")
        check(look("old").get("branch") == "", "state_detached")
        r = remote("kb", files={"radar/radar.yaml": "entries: []\n", "docs/adr/0001-x.md": "# x\n", "docs/adr/notes.txt": "x"})
        check(look("kb").get("sources") == ["docs/adr/0001-x.md", "radar/radar.yaml"], "state_existing: %r" % look("kb"))
        for name, path in (("cat", "catalog.yaml"), ("idx", "index.json")):
            remote(name, files={path: "x\n"})
            check(look(name).get("sources") == [path], "state_existing by its catalog: %r" % look(name))
        r = remote("own-adrs", files={"docs/adr/0001-x.md": "# x\n", "src/a.js": "x\n"})
        got = look("own-adrs")
        check((got.get("sources"), got.get("adrs"), got.get("other")) == ([], ["docs/adr/0001-x.md"], ["src/a.js"]), "state_adrs_alone_are_no_architecture_repository: %r" % got)
        # a name with an accent, as each system stores it, is no change
        for form in ("NFC", "NFD"):
            r = remote("accent-" + form, files={unicodedata.normalize(form, "l\u00f6sung/\u00e9.md"): "x\n"})
            check(look("accent-" + form).get("dirty") == [], "state_accented_names %s: %r" % (form, look("accent-" + form).get("dirty")))
        # nothing committed here, and origin has the branch
        r = os.path.join(tmp, "hollow-here")
        init(r)
        git(r, "remote", "add", "origin", os.path.join(tmp, "code-src.git"))
        remote("code-src")
        git(r, "fetch", "-q", "origin")
        got = look("hollow-here")
        check((got.get("commit"), got.get("origin")) == (None, "ok"), "state_origin_has_what_this_clone_lacks: %r" % got)
        r = remote("code", files={"package.json": "{}\n", "src/a.js": "x\n", "README.md": "x\n"})
        got = look("code")
        check(got.get("other") == ["package.json", "src/a.js"] and got.get("other_count") == 2, "state_code: %r" % got)
        # an earlier run's branch
        r = remote("again")
        git(r, "switch", "-q", "-c", "docs/init-1")
        commit(r, {"index.yaml": "artifacts: []\n", "applied.yaml": "applied: []\n"})
        got = look("again")
        check((got.get("branch"), got.get("default"), got.get("sources"), got.get("pending")) == ("docs/init-1", "main", [], ["docs/init-1"]), "state_on_the_stopped_runs_branch: %r" % got)
        git(r, "switch", "-q", "main")
        check(look("again").get("pending") == ["docs/init-1"], "state_pending: %r" % look("again"))
        git(r, "push", "-q", "origin", "docs/init-1")
        git(r, "branch", "-q", "-D", "docs/init-1")
        check(look("again").get("pending") == ["origin/docs/init-1"], "state_pending_on_origin: %r" % look("again"))
        heads = os.path.join(tmp, "heads.txt")
        for has, want in ((("main", "docs/init-1"), ["origin/docs/init-1"]), (("main",), [])):
            with open(heads, "w", encoding="utf-8") as fh:
                fh.write("".join("%s\trefs/heads/%s\n" % ("1" * 40, b) for b in has))
            code, out, err = cli("--state", "--root", os.path.join(tmp, "again"), "--origin-heads", heads)
            check(code == 0 and out["pending"] == want, "state_a_branch_origin_has_no_more_waits_for_nobody: %s: %r %s" % (has, out and out["pending"], err))
        git(r, "merge", "-q", "--squash", "origin/docs/init-1")
        git(r, "commit", "-q", "-m", "squashed")
        check(look("again").get("pending") == [] and look("again").get("sources") == ["index.yaml"], "state_pending_squashed: %r" % look("again"))
        git(r, "switch", "-q", "-c", "feature/x", "HEAD~1")
        commit(r, {"docs/adr/0001-x.md": "# x\n"})
        git(r, "switch", "-q", "main")
        check(look("again").get("pending") == [], "state_a_feature_branch_is_no_run: %r" % look("again"))
        r = remote("merged")
        git(r, "switch", "-q", "-c", "docs/init-2")
        commit(r, {"index.yaml": "artifacts: []\n", "applied.yaml": "applied: []\n"})
        git(r, "push", "-q", "origin", "docs/init-2:main")
        git(r, "switch", "-q", "main")
        git(r, "branch", "-q", "-D", "docs/init-2")
        got = look("merged")
        check(got.get("behind") == 1 and got.get("pending") == [], "state_merged_and_not_pulled: %r" % got)
        r = os.path.join(tmp, "local")
        init(r)
        commit(r, {"README.md": "x"})
        git(r, "switch", "-q", "-c", "docs/init-3")
        commit(r, {"index.yaml": "artifacts: []\n", "applied.yaml": "applied: []\n"})
        got = look("local")
        check((got.get("default"), got.get("pending"), got.get("remotes")) == ("main", ["docs/init-3"], []), "state_no_remote_on_the_runs_branch: %r" % got)
        git(r, "remote", "add", "upstream", "https://u:tok@example.org/x.git")
        got = look("local")
        check(got.get("origin") == "none" and got.get("remotes") == ["upstream"] and "tok" not in json.dumps(got), "state_a_remote_of_another_name: %r" % got)
        r = os.path.join(tmp, "trunk")
        init(r, "trunk")
        commit(r, {"README.md": "x"})
        git(r, "switch", "-q", "-c", "docs/init-4")
        commit(r, {"index.yaml": "artifacts: []\n", "applied.yaml": "applied: []\n"})
        git(r, "branch", "another", "trunk")
        check(look("trunk").get("pending") == ["docs/init-4"], "state_a_third_branch: %r" % look("trunk"))
        git(r, "branch", "-q", "-D", "another")
        got = look("trunk")
        check((got.get("default"), got.get("sources"), got.get("pending")) == ("trunk", [], ["docs/init-4"]), "state_another_name_on_the_runs_branch: %r" % got)
        # a tree that holds a name decomposed, checked out on this machine
        r = remote("decomposed")
        blob = subprocess.run(["git", "-C", r, "hash-object", "-w", "--stdin"], input=b"x\n", stdout=subprocess.PIPE, check=True).stdout.decode().strip()
        git(r, "-c", "core.precomposeunicode=false", "update-index", "--add", "--cacheinfo", "100644,%s,docs/e\u0301.md" % blob)
        git(r, "commit", "-q", "-m", "d")
        git(r, "-c", "core.precomposeunicode=false", "checkout", "-q", "HEAD", "--", ".")
        check(look("decomposed").get("dirty") == [], "state_a_tree_that_holds_it_decomposed: %r" % look("decomposed").get("dirty"))
        put(r, {"docs/\u00fc.md": "x\n"})
        check([unicodedata.normalize("NFC", x) for x in look("decomposed").get("dirty", [])] == ["docs/\u00fc.md"], "state_a_new_accented_file_is_dirty: %r" % look("decomposed").get("dirty"))
        # no origin, and no branch checked out; the run's own branch with nothing written; a branch with no commit beside one that has some
        r = os.path.join(tmp, "alone")
        init(r, "trunk")
        commit(r, {"README.md": "x"})
        git(r, "switch", "-q", "--detach")
        check((look("alone").get("default"), look("alone").get("branch")) == ("trunk", ""), "state_detached_with_no_origin: %r" % look("alone"))
        git(r, "switch", "-q", "trunk")
        git(r, "switch", "-q", "-c", "me/docs/init-2026-12-23")
        check(look("alone").get("default") == "trunk", "state_the_runs_branch_with_nothing_written: %r" % look("alone").get("default"))
        for name in ("me/docs/init-2026-12-23-ab12cd3", "docs/init-2026-12-23-2"):
            git(r, "switch", "-q", "trunk")
            git(r, "switch", "-q", "-c", name)
            check(look("alone").get("default") == "trunk", "state_the_runs_branch_with_a_suffix: %r" % look("alone").get("default"))
        git(r, "switch", "-q", "trunk")
        for b in ("me/docs/init-2026-12-23", "me/docs/init-2026-12-23-ab12cd3", "docs/init-2026-12-23-2"):
            git(r, "branch", "-q", "-D", b)
        git(r, "switch", "-q", "--orphan", "odd")
        got = look("alone")
        check((got.get("default"), got.get("branch"), bool(got.get("commit"))) == ("trunk", "odd", True), "state_a_stray_branch_beside_trunk: %r" % got)
        r = os.path.join(tmp, "stray")
        init(r)
        commit(r, {"README.md": "x"})
        git(r, "switch", "-q", "--orphan", "stray")
        got = look("stray")
        check((got.get("default"), got.get("branch"), bool(got.get("commit"))) == ("main", "stray", True), "state_a_stray_branch: %r" % got)
        # stopped before its first commit
        r = os.path.join(tmp, "early")
        init(r, "trunk")
        commit(r, {"README.md": "x"})
        git(r, "switch", "-q", "-c", "a-name-of-mine")
        check(look("early").get("default") == "a-name-of-mine", "state_a_branch_of_the_user_s")
        put(r, {"index.yaml": "artifacts: []\n", "applied.yaml": "applied: []\n"})
        got = look("early")
        check((got.get("default"), got.get("branch"), got.get("dirty")) == ("trunk", "a-name-of-mine", ["applied.yaml", "index.yaml"]), "state_stopped_before_its_first_commit: %r" % got)
        r = remote("gone")
        git(r, "switch", "-q", "-c", "docs/init-5")
        commit(r, {"index.yaml": "artifacts: []\n", "applied.yaml": "applied: []\n"})
        git(r, "branch", "-q", "-D", "main")
        got = look("gone")
        check((got.get("default"), got.get("sources"), got.get("pending")) == ("main", [], ["docs/init-5"]), "state_no_local_default: %r" % got)
        for theirs in ("master", "develop"):
            r = remote("other-" + theirs, theirs)
            git(r, "remote", "set-head", "origin", "-d")
            git(r, "switch", "-q", "-c", "main" if theirs == "master" else "work")
            got = look("other-" + theirs)
            check((got.get("default"), got.get("origin")) == (theirs, "ok"), "state_origin_says_its_default %s: %r" % (theirs, got))
        r = os.path.join(tmp, "again")
        for url, host in (("git@github.com:o/r.git", "github"), ("https://u:tok@gitlab.example.org/g/r", "gitlab"), ("https://example.org/github/r", None),
                          ("ssh://git@gitlab.example.org:22/g/r.git", "gitlab")):
            git(r, "remote", "set-url", "origin", url)
            got = look("again")
            check(got.get("host") == host and "tok" not in json.dumps(got), "state_host %s: %r" % (url, got))
        put(tmp, {"plain/a": "x"})
        for bad in ("plain", "missing", os.path.join("kb", "radar")):
            code, _, err = cli("--state", "--root", os.path.join(tmp, bad))
            check(code == 2 and err.count("\n") == 1, "state_refuses %s: %s" % (bad, err))

    # --- a repository that is set up already: standards can be added to it
    with tempfile.TemporaryDirectory() as tmp:
        r = os.path.join(tmp, "arch")
        init(r)
        base = {"index.yaml": "artifacts:\n", "templates/STD-template.md": "x\n", "applied.yaml": "applied:\n", "standards/a/STD-A-001-x.md": "x\n"}
        commit(r, base)
        look = lambda: cli("--state", "--root", r)[1]
        check((look()["add"], look()["adding"]) == (True, []), "state_can_add: %r" % look())
        git(r, "switch", "-q", "-c", "docs/other")
        commit(r, {"decisions/ADR-0002-y.md": "x\n", "standards/a/STD-A-001-x.md": "changed\n", "standards/README.md": "x\n"})
        git(r, "switch", "-q", "main")
        check(look()["adding"] == [] and look()["pending"] == [], "state_no_new_standard_there: %r" % look())
        git(r, "switch", "-q", "-c", "docs/standards-2026-12-24")
        commit(r, {"standards/b/STD-B-001-z.md": "x\n"})
        git(r, "switch", "-q", "main")
        check(look()["adding"] == ["docs/standards-2026-12-24"] and look()["default"] == "main", "state_names_a_branch_with_new_standards: %r" % look())
        git(r, "merge", "-q", "--squash", "docs/standards-2026-12-24")
        git(r, "commit", "-q", "-m", "squashed")
        check(look()["adding"] == [], "state_a_squashed_one_is_merged: %r" % look())
        git(r, "switch", "-q", "-c", "feat/glossary")
        commit(r, {"GLOSSARY.md": "x\n"})
        git(r, "switch", "-q", "main")
        git(r, "mv", "standards/b/STD-B-001-z.md", "standards/b/STD-B-001-renamed.md")
        git(r, "commit", "-q", "-m", "renamed")
        check(look()["adding"] == [], "state_a_rename_on_the_default_branch_adds_nothing: %r" % look())
        git(r, "switch", "-q", "docs/standards-2026-12-24")
        check(look()["default"] == "main", "state_a_run_branch_is_no_default: %r" % look()["default"])
        for lacks in ("index.yaml", "templates/STD-template.md"):
            o = os.path.join(tmp, lacks.replace("/", "-"))
            init(o)
            commit(o, dict({k: v for k, v in base.items() if k != lacks}, **{"radar.yaml": "x\n"}))
            got = cli("--state", "--root", o)[1]
            check(got["add"] is False and got["sources"] != [], "state_cannot_add_without %s: %r" % (lacks, got))

        # no origin, and a default branch of another name
        t = os.path.join(tmp, "trunk")
        init(t, "trunk")
        commit(t, {"README.md": "x\n"})
        commit(t, base)
        got = cli("--state", "--root", t)[1]
        check((got["default"], got["add"]) == ("trunk", True), "state_a_set_up_branch_is_the_default: %r" % got)
        git(t, "switch", "-q", "-c", "docs/standards-2026-12-24")
        commit(t, {"standards/b/STD-B-001-z.md": "x\n"})
        got = cli("--state", "--root", t)[1]
        check((got["default"], got["adding"]) == ("trunk", ["docs/standards-2026-12-24"]), "state_an_unfinished_addition_is_no_default: %r" % got)

    # --- the inventory
    with tempfile.TemporaryDirectory() as tmp:
        def scan(files, name="acme-api", origin=None):
            r = tempfile.mkdtemp(dir=tmp)
            r = os.path.join(r, name)
            init(r)
            commit(r, files)
            if origin:
                git(r, "remote", "add", "origin", origin)
            code, out, err = cli("--inventory", r)
            check(code == 0, "inventory: %s" % err)
            return r, out

        def said(out, eco=None):
            return {t["package"]: (t["group"], [(d["version"], d["path"], d["line"]) for d in t["declared"]])
                    for t in out.get("technologies", []) if eco in (None, t["ecosystem"])}

        pkg = '{\n  "name": "shop",\n  "engines": {"node": ">=22"},\n  "dependencies": {\n    "react": "^19.0.0",\n    "@mui/material": "7",\n    "own": "workspace:*",\n    "x": "file:../x",\n    "y": "link:../y"\n  },\n  "devDependencies": {\n    "vitest": "~4"\n  }\n}\n'
        r, out = scan({"package.json": pkg, "web/package.json": '{"dependencies": {"react": "^18"}}\n'}, origin="https://u:tok@example.org/acme/shop-api.git")
        check(said(out) == {"node": ("platform", [(">=22", "package.json", 3)]), "react": ("runtime", [("^19.0.0", "package.json", 5), ("^18", "web/package.json", 1)]),
                            "@mui/material": ("runtime", [("7", "package.json", 6)]), "vitest": ("dev", [("~4", "package.json", 12)])}, "inv_npm: %r" % said(out))
        check([x["name"] for x in out.get("repos", [])] == ["shop-api"] and "tok" not in json.dumps(out) and all(d["repo"] == "shop-api" for t in out["technologies"] for d in t["declared"])
              and [t["n"] for t in out["technologies"]] == [1, 2, 3, 4], "inv_repo_is_named_by_origin: %r" % out.get("repos"))
        r, out = scan({"composer.json": '{\n "require": {\n  "php": "^8.5",\n  "ext-json": "*",\n  "lib-icu": "*",\n  "laravel/framework": "^13.0"\n },\n "require-dev": {"laravel/pint": "^1"}\n}\n'})
        check(said(out) == {"php": ("platform", [("^8.5", "composer.json", 3)]), "laravel/framework": ("runtime", [("^13.0", "composer.json", 6)]),
                            "laravel/pint": ("dev", [("^1", "composer.json", 8)])}, "inv_composer: %r" % said(out))
        with open(os.path.join(r, "composer.json"), "w") as fh:
            fh.write('{"require": {"other/x": "1"}}')
        check("other/x" not in said(cli("--inventory", r)[1]), "inv_ref: the work tree is not read")
        toml = ('[project]\nname = "a"\nrequires-python = ">=3.13"\ndependencies = [\n  "fastapi",\n  "openai<3",\n  "psycopg[binary]==3.2 ; python_version > \'3\'",\n]\n'
                '[project.optional-dependencies]\nml = ["numpy>=2"]\n[dependency-groups]\ndev = ["pytest>=9", {include-group = "x"}]\nx = ["ruff"]\n'
                '[tool.poetry.dependencies]\npython = "^3.12"\nhttpx = "^1"\nlocal = {path = "../l"}\nredis = {version = "^6", extras = ["hiredis"]}\n[tool.poetry.group.dev.dependencies]\nmypy = "*"\n')
        _, out = scan({"pyproject.toml": toml, "requirements.txt": "# c\nDjango==5.2  # why\nuvicorn[standard]>=0.30 ; sys_platform != 'win32'\n-r other.txt\n--index-url https://u:tok@example.org\n./local\ngit+https://example.org/x.git\nzope.interface\n",
                       "requirements-dev.txt": "Black\n"})
        want = {"python": ("platform", [(">=3.13", "pyproject.toml", 3), ("^3.12", "pyproject.toml", 15)]), "fastapi": ("runtime", [("", "pyproject.toml", 5)]), "openai": ("runtime", [("<3", "pyproject.toml", 6)]),
                "psycopg": ("runtime", [("==3.2", "pyproject.toml", 7)]), "numpy": ("runtime", [(">=2", "pyproject.toml", 10)]), "pytest": ("dev", [(">=9", "pyproject.toml", 12)]),
                "ruff": ("dev", [("", "pyproject.toml", 13)]), "httpx": ("runtime", [("^1", "pyproject.toml", 16)]), "redis": ("runtime", [("^6", "pyproject.toml", 18)]), "mypy": ("dev", [("*", "pyproject.toml", 20)]),
                "django": ("runtime", [("==5.2", "requirements.txt", 2)]), "uvicorn": ("runtime", [(">=0.30", "requirements.txt", 3)]), "zope.interface": ("runtime", [("", "requirements.txt", 8)]),
                "black": ("dev", [("", "requirements-dev.txt", 1)])}
        try:
            import tomllib  # noqa: F401 — Python 3.11 has it, and the file is unread without it
            check(said(out) == want, "inv_python: %r" % {k: (said(out).get(k), want.get(k)) for k in set(want) | set(said(out)) if said(out).get(k) != want.get(k)})
        except ImportError:
            check([u["path"] for u in out.get("unread", [])] == ["pyproject.toml"] and "django" in said(out), "inv_python_without_tomllib: %r" % out)
        compose = ("services:\n  db:\n    image: 'postgres:17.11-alpine3.24'\n  app:\n    build: .\n    image: ours/app\n  web:\n    image: ours/web\n    build:\n      context: web\n"
                   "  cache:\n    image: ${REDIS_IMAGE:-redis:7.2}  # c\n  q:\n    image: ${Q}\n")
        _, out = scan({"Dockerfile": "ARG V=8.5\nFROM php:${V}-cli AS vendor\nRUN x\nfrom --platform=linux/amd64 node:26 AS builder\nFROM builder\nFROM scratch\nFROM $BASE\n",
                       "deploy/api.Dockerfile": "FROM python:3.13-slim@sha256:abc\n", "docker-compose.prod.yml": compose, "compose.yaml": "services:\n  s:\n    image: registry.example.org:5000/minio/minio\n"})
        check(said(out, "container") == {"php": ("platform", [("8.5-cli", "Dockerfile", 2)]), "node": ("platform", [("26", "Dockerfile", 4)]), "python": ("platform", [("3.13-slim", "deploy/api.Dockerfile", 1)]),
                                         "postgres": ("platform", [("17.11-alpine3.24", "docker-compose.prod.yml", 3)]), "redis": ("platform", [("7.2", "docker-compose.prod.yml", 12)]),
                                         "registry.example.org:5000/minio/minio": ("platform", [("", "compose.yaml", 3)])}, "inv_container: %r" % said(out))
        check([(p["file"], p["line"]) for p in out.get("problems", [])] == [("Dockerfile", 7), ("docker-compose.prod.yml", 14)], "inv_container_says_what_it_cannot_tell: %r" % out.get("problems"))
        _, out = scan({"node_modules/a/package.json": pkg, "vendor/b/composer.json": "{}", ".devcontainer/Dockerfile": "FROM a:1\n", "go.mod": "module x\n", "app/pom.xml": "<x/>", "a/Cargo.toml": "",
                       "package.json": "{broken", "composer.json": '["a list"]', "ok/package.json": '{"dependencies": {"vue": "3", "odd": null}}'})
        check(said(out) == {"vue": ("runtime", [("3", "ok/package.json", 1)])}, "inv_folders: %r" % said(out))
        check([u["path"] for u in out.get("unread", [])] == [".devcontainer/Dockerfile", "a/Cargo.toml", "app/pom.xml", "go.mod"], "inv_unread: %r" % out.get("unread"))
        check([p["file"] for p in out.get("problems", [])] == ["composer.json", "package.json"], "inv_broken_is_said: %r" % out.get("problems"))
        a, _ = scan({"package.json": '{"dependencies": {"react": "1"}}'}, "a")
        b, _ = scan({"package.json": '{"dependencies": {"react": "2"}}'}, "b")
        code, out, _ = cli("--inventory", a, b)
        check([[d["repo"] for d in t["declared"]] for t in out.get("technologies", [])] == [["a", "b"]], "inv_two_clones: %r" % out)
        c, _ = scan({"README.md": "x"}, "a")
        check(cli("--inventory", a, c)[0] == 2, "inv_two_clones_of_one_name")

        # what a version can carry
        r, out = scan({"package.json": json.dumps({"name": "shop", "workspaces": ["ui"], "dependencies": {"ui": "git+https://x:ghp_S@github.com/a/ui.git#v1", "tar": "https://bob:hunter2@npm.example.org/t.tgz",
                       "ssh": "git@github.com:a/b.git", "react": "npm:@preact/compat@^17", "vue": "catalog:", "next": "catalog:n19", "own-lib": "*", "odd": "1\x7f"}}), "ui/package.json": '{"name": "own-lib", "dependencies": {"shop": "*"}}',
                       "pnpm-workspace.yaml": "packages:\n  - ui\ncatalogs:\n  n17:\n    next: ^17\n    vue: ^2\n  n19:\n    next: ^19\ncatalog:\n  vue: ^3.5.0\n"}, origin="https://u:tok@host.example")
        got = said(out)
        _, odd = scan({"package.json": json.dumps({"dependencies": {"a": "^1 || https://u:tok7@h/x", "b": "user:tok8@host/repo", "c": "npm:https://u:tok6@host/x.tgz", "d": "github:acme/d#v1", "k": "npm:tok9@h:r", "e": ">=1.2.3 <2 || ~3.x", "https://u:tok5@h/x": "1"}}),
                       "composer.json": json.dumps({"require": {"acme/f": "^1.0@beta", "acme/g": "dev-main as 1.x"}}), "requirements.txt": "h==1 -i https://user:tok2@host/simple\ni @ https://u:tok3@h/i.whl\nj>=1,<2\n",
                       "Dockerfile": "ARG REG=bob:tok1@reg.example.org\nFROM https://bob:tok4@reg.example.org/x\nFROM ${REG}/x:1\nFROM reg.example.org:5000/y/z:1.2@sha256:abc\n"})
        check("tok" not in json.dumps(odd) and "bob" not in json.dumps(odd), "inv_no_credential_in_odd_places: %r" % odd)
        check({k: v[1][0][0] for k, v in said(odd).items()} == {"a": "URL", "b": "URL", "c": "URL", "k": "URL", "d": "github URL", "e": ">=1.2.3 <2 || ~3.x", "acme/f": "^1.0@beta", "acme/g": "dev-main as 1.x", "h": "==1", "i": "", "j": ">=1,<2",
              "reg.example.org:5000/y/z": "1.2"}, "inv_versions_and_names: %r" % said(odd))
        check(sorted((p["file"], p["line"]) for p in odd["problems"]) == [("Dockerfile", 2), ("Dockerfile", 3), ("package.json", 1)], "inv_says_which_names_it_refused: %r" % odd["problems"])
        check(not re.search("ghp_S|hunter2|tok", json.dumps(out)) and out["repos"][0]["name"] == "acme-api", "inv_no_credential: %r" % out)
        check([t["package"] for t in out["technologies"] if t.get("own")] == ["own-lib", "shop"], "inv_own_packages_are_marked: %r" % out["technologies"])
        check({k: v[1][0][0] for k, v in got.items() if k not in ("own-lib", "shop")} == {"ui": "git+https URL", "tar": "https URL", "ssh": "URL", "@preact/compat": "^17", "vue": "^3.5.0", "next": "^19", "odd": ""}, "inv_versions: %r" % got)
        check([scan({"README.md": "x"}, origin="https://h.example/r.git?token=tok")[1]["repos"][0]["name"], scan({"README.md": "x"}, origin="git@h:acme/shop.git")[1]["repos"][0]["name"]] == ["acme-api", "shop"], "inv_repo_name_is_a_name")
        # text as people's tools write it
        r = os.path.join(tmp, "enc")
        init(r)
        put(r, {"dev-requirements.txt": "black==24\n", "a/requirements.txt": "\ufeffdjango==5.2\nflask==3.0 --hash=sha256:cccc\nuvicorn==0.30 \\\n    --hash=sha256:aa \\\n    --hash=sha256:bb\nredis\n",
                "Dockerfile": "\ufeffFROM \\\n  # why\n  golang:1.25 AS b\nRUN psql -c \"SELECT 1 \\\n  FROM users\"\nCOPY --from=composer:2 /a /b\nCOPY --from=b /a /b\nCOPY --from=0 /a /b\n", "Dockerfile.md": "From the root run it\n",
                "Dockerfile-dev": "FROM node:26\n", "package.json": '\ufeff{"dependencies": {"vue": "3"}}', "x/pyproject.toml": '[project]\nname = "mypkg"\n[project.optional-dependencies]\nall = ["mypkg[dev]", "attrs"]\n',
                "compose.yml": "x-i: &i\n  image: &img postgres:16\nservices:\n  a:\n    image: *img\n  b: {image: \"redis:7\", restart: always}\n  c: {image: ours, build: .}\n  d:\n    image: \"mysql:${TAG:?set it}\"\n  e:\n    \"image\": 'nats:2'\n  f:\n    image: a^b\n"})
        with open(os.path.join(r, "requirements.txt"), "wb") as fh:
            fh.write("celery==5\n".encode("utf-16"))
        commit(r, {})
        code, out, err = cli("--inventory", r)
        got = {k: v[1] for k, v in dict(said(out, "npm"), **said(out, "python")).items()}
        check({k: got.get(k) for k in ("black", "django", "flask", "uvicorn", "redis", "vue")} == {"black": [("==24", "dev-requirements.txt", 1)], "django": [("==5.2", "a/requirements.txt", 1)],
              "flask": [("==3.0", "a/requirements.txt", 2)], "uvicorn": [("==0.30", "a/requirements.txt", 3)], "redis": [("", "a/requirements.txt", 6)], "vue": [("3", "package.json", 1)]}, "inv_text: %s %r" % (err, got))
        check({k: v[1] for k, v in said(out, "container").items()} == {"golang": [("1.25", "Dockerfile", 1)], "composer": [("2", "Dockerfile", 6)], "node": [("26", "Dockerfile-dev", 1)],
              "postgres": [("16", "compose.yml", 2)], "mysql": [("", "compose.yml", 9)], "nats": [("2", "compose.yml", 11)]}, "inv_images: %r" % said(out, "container"))
        check(sorted((p["file"], p["line"]) for p in out.get("problems", [])) == [("compose.yml", 6), ("compose.yml", 7), ("compose.yml", 13), ("requirements.txt", 0)], "inv_says_what_it_lost: %r" % out.get("problems"))
        check([t["package"] for t in out["technologies"] if t.get("own")] == (["mypkg"] if "attrs" in got else []), "inv_own_python_package: %r" % got)
        _, out = scan({"compose.yaml": "services:\n  image:\n    image: !!str rabbit:4\n    environment:\n      image: envimg\n    labels:\n      - image: listed\n    build_note: x\n  app:\n    command: >-\n      run\n      image: folded\n    configs:\n      - content: |\n          image: inside\n"
                       "  g: {\n    image: redis:7,\n    restart: always }\n  h:\n    # image: commented\n    image: 'last:1'\nconfigs:\n  c:\n    image: nosvc\n",
                       "Dockerfile": "# syntax=docker/dockerfile:1\nARG ENV=dev\nFROM node:26 AS base-dev\nRUN --mount=type=x <<EOF\nfrom accounts\nEOF\nRUN cat <<< word\nFROM base-${ENV} AS final\nCOPY --chown=a --from=busybox:1 --chmod=1 /a /b\n",
                       "win/Dockerfile": "# escape=`\nFROM mcr.example.org/nano:1 AS a\nCOPY x C:\\app\\\nRUN a `\n  b\nFROM alpine:3\n", "tools/dockerfile_parser.py": "from os import path\n", "docs/business-requirements.txt": "overview\nlogin\n",
                       "requirements/prod.txt": "gunicorn\n", "requirements_dev.txt": "mypy\n", "bad/package.json": '{"name": ["x"], "dependencies": {"ok": "1"}}'})
        check({k: v[1] for k, v in said(out).items()} == {"rabbit": [("4", "compose.yaml", 3)], "last": [("1", "compose.yaml", 21)], "node": [("26", "Dockerfile", 3)], "busybox": [("1", "Dockerfile", 9)],
              "mcr.example.org/nano": [("1", "win/Dockerfile", 2)], "alpine": [("3", "win/Dockerfile", 6)], "gunicorn": [("", "requirements/prod.txt", 1)], "mypy": [("", "requirements_dev.txt", 1)], "ok": [("1", "bad/package.json", 1)]},
              "inv_only_what_names_one: %r" % said(out))
        check([(p["file"], p["line"]) for p in out["problems"]] == [("compose.yaml", 16)], "inv_says_a_flow_map: %r" % out["problems"])
        _, out = scan({"package.json": '{"dependencies": {"vue": "^3"}}', "examples/a/package.json": '{"name": "vue"}', "pnpm-workspace.yaml": "\0"})
        check([(t["package"], t.get("own")) for t in out["technologies"]] == [("vue", True)], "inv_an_own_name_is_marked_and_kept: %r" % out)
        _, out = scan({"compose.yml": "services:\n  a:\n    environment:\n      - RE=^[a-z\n      - PS1=\\[\\e[1;32m\\]$\n      - MSG=it's {x\n      - OK=[1]\n    ports: [\"80:80\"]\n    image: aa:1\n  b:\n    image: bb:2\n", "b/compose.yml": "services:\n  a:\n    ports: [80\n    image: lost:1\n",
                       "Dockerfile.go": "FROM golang:1.23\nRUN echo $((1<<20))\nFROM alpine:3\n", "Dockerfile.java": "FROM eclipse-temurin:21\n", "dockerfile.py": "from os import path\n", "Dockerfile.md": "From x\n",
                       "web-requirements.txt": "x\n", "composer.json": '{"require": {"a/b": "dev-master#abc123 as 3.0.x-dev"}}'})
        check({k: v[1][0] for k, v in said(out).items()} == {"aa": ("1", "compose.yml", 9), "bb": ("2", "compose.yml", 11), "golang": ("1.23", "Dockerfile.go", 1), "alpine": ("3", "Dockerfile.go", 3), "eclipse-temurin": ("21", "Dockerfile.java", 1),
              "a/b": ("dev-master#abc123 as 3.0.x-dev", "composer.json", 1)}, "inv_loses_nothing_after_an_odd_line: %r" % said(out))
        check([(p["file"], p["line"]) for p in out["problems"]] == [("b/compose.yml", 3)] and [u["path"] for u in out["unread"]] == ["web-requirements.txt"], "inv_says_where_it_stopped: %r %r" % (out["problems"], out["unread"]))
        a, _ = scan({"package.json": '{"name": "vue"}'}, "a1")
        b, _ = scan({"package.json": '{"dependencies": {"vue": "^3", "z": "catalog:"}}', "pnpm-workspace.yaml": "\0"}, "b1")
        out = cli("--inventory", a, b)[1]
        check([(t["package"], t.get("own")) for t in out.get("technologies", [])] == [("vue", None), ("z", None)] and sorted((p["repo"], p["file"]) for p in out["problems"]) == [("b1", "package.json"), ("b1", "pnpm-workspace.yaml")], "inv_an_own_name_stays_in_its_clone: %r" % out)
        init(os.path.join(tmp, "hollow"))
        code, _, err = cli("--inventory", r, os.path.join(tmp, "hollow"))
        check(code == 2 and "hollow" in err, "inv_names_the_clone_it_cannot_read: %s" % err)

        # what people's repositories hold beside the usual
        FILES = {"package.json": '{"dependencies": {"react": "19"}}', "apps/vendor/package.json": '{"dependencies": {"express": "npm:4.21.0", "chalk": "npm:^5.3.0", "zod": "npm:@scope/zod@^3"}}',
                 "apps/vendor/Dockerfile": "FROM node:26\n", "php/composer.json": '{"require": {"a/b": "dev-feature/login", "c/d": "dev-feat#x/y as 1.0"}}', "php/vendor/e/f/composer.json": '{"require": {"no/no": "1"}}',
                 "go/go.mod": "module x\n", "go/vendor/g/package.json": '{"dependencies": {"nono": "1"}}', "lib/vendor/composer/installed.json": "{}", "lib/vendor/h/package.json": '{"dependencies": {"nonono": "1"}}',
                 "py/requirements.in": "django>=5\n-e git+https://u:tok@h.example/x.git@v1#egg=ours\ngit+https://u:tok@h.example/y.git\n", "production.yml": "services:\n  web:\n    image: caddy:2\n",
                 "config/services.yaml": "services:\n  App\\\\X:\n    arguments: [\n", "infra/main.tf": "x\n", "CMakeLists.txt": "x\n", "k8s/list.yml": "a: 1\n",
                 "Dockerfile": "ARG PY\nFROM python:${PY}\nRUN --mount=type=bind,from=golang:1.23,source=/a,target=/b true\nRUN --mount=type=cache,target=/x --mount=from=busybox:1,type=bind y\n",
                 "compose.yml": "services:\n  db:\n    image: postgres:${PG_VERSION}\n  es:\n    image: elasticsearch:${ES:?set}\n  r:\n    image: ${REG}/redis:7\n",
                 "u/pyproject.toml": '[project]\nname = "u"\ndynamic = ["dependencies"]\n[tool.setuptools.dynamic]\ndependencies = {file = ["deps.list"]}\n[tool.uv]\ndev-dependencies = ["ruff>=1"]\n'
                                     '[tool.pdm.dev-dependencies]\nt = ["pytest>=9"]\n[tool.hatch.envs.default]\ndependencies = ["mypy"]\nextra-dependencies = ["black"]\n'}
        r, out = scan(FILES)
        got = {k: v[1][0][0] for k, v in said(out).items()}
        want = {"react": "19", "express": "4.21.0", "chalk": "^5.3.0", "@scope/zod": "^3", "node": "26", "a/b": "dev-feature/login", "c/d": "dev-feat#x/y as 1.0", "django": ">=5", "ours": "git+https URL", "caddy": "2",
                "python": "", "golang": "1.23", "busybox": "1", "postgres": "", "elasticsearch": ""}
        try:
            import tomllib  # noqa: F401
            want.update(ruff=">=1", pytest=">=9", mypy="", black="")
        except ImportError:
            pass
        check(got == want, "inv_nothing_goes_missing: %r" % {k: (got.get(k), want.get(k)) for k in set(got) | set(want) if got.get(k) != want.get(k)})
        check("tok" not in json.dumps(out), "inv_no_credential_in_a_git_requirement")
        check([u["path"] for u in out["unread"] if u["path"] != "u/pyproject.toml"] == ["CMakeLists.txt", "go/go.mod", "infra/main.tf"], "inv_unread_kinds: %r" % out["unread"])
        check([(p["file"], p["line"]) for p in out["problems"] if p["file"] != "u/pyproject.toml"] == [("compose.yml", 7), ("py/requirements.in", 3)], "inv_problems: %r" % out["problems"])
        check("caddy" not in said(scan({"config/services.yaml": "services:\n  a:\n    class: x\n"})[1]), "inv_a_services_file_that_is_no_compose_file")
        # a folder called vendor: fetched code stands one level down, a project's own package file right in it
        tree = {"Cargo.toml": "x\n", "vendor/wasm-x/package.json": '{"dependencies": {"webpack": "5"}}', "cpp/vendor/fmt/doc/requirements.txt": "sphinx\n", "rb/Gemfile": "x\n", "rb/vendor/bundle/a/package.json": '{"dependencies": {"no1": "1"}}',
                "php/vendor/autoload.php": "x", "php/vendor/package.json": '{"dependencies": {"no2": "1"}}', "go/vendor/modules.txt": "x", "go/vendor/Dockerfile": "FROM no3:1\n",
                "shops/vendor/package.json": '{"dependencies": {"yes1": "1"}}', "shops/vendor/api/Dockerfile": "FROM yes2:1\n"}
        tree.update({"vendor/crate%d/Cargo.toml" % n: "x\n" for n in range(9)})
        tree.update({"infra/m%d/main.tf" % n: "x\n" for n in range(9)})
        _, out = scan(tree)
        check(sorted(said(out)) == ["yes1", "yes2"], "inv_vendor: %r" % sorted(said(out)))
        check(sorted((u["path"], u.get("more") or 0) for u in out["unread"]) == [("Cargo.toml", 0), ("cpp/vendor/", 0), ("infra/m0/main.tf", 8), ("rb/Gemfile", 0)], "inv_unread_is_grouped: %r" % out["unread"])
        _, out = scan({"vendor/CMakeLists.txt": "add_subdirectory(fmt)\n", "vendor/fmt/doc/requirements.txt": "sphinx\n", "vendor/grpc/Dockerfile": "FROM no4:1\n"})
        check(said(out) == {} and [u["path"] for u in out["unread"]] == ["vendor/"], "inv_vendor_built_by_cmake: %r" % out)
        t = time.monotonic()
        scan(dict({"vendor/x%d/src/f%d.rs" % (n % 200, n): "" for n in range(6000)}, **{"Cargo.toml": "x\n"}))
        check(time.monotonic() - t < 30, "inv_vendor_is_read_once: %.0f s" % (time.monotonic() - t))
        _, out = scan({"stack.yml": "services:\n  a:\n    image: caddy:2\n    environment:\n      HERO_IMAGE: /img/hero.png\n  b:\n    image: logo.png\n"})
        check(sorted(said(out)) == ["caddy"] and out["problems"] == [], "inv_a_picture_beside_an_image: %r" % out)
        # git's own colours, and a Compose file as people write it
        r, _ = scan({"stack.yml": "\ufeff\"services\":\n  a:\n    image: caddy:2\n", "flow.yaml": "services:\n  a: {image: redis:7}\n", "site/data.yml": "services:\n  consulting:\n    image: consulting.png\n    image_alt: x\n",
                     "p/pyproject.toml": '[tool.poetry]\nname = "p"\n[tool.poetry.dependencies]\nmine = {git = "https://u:tok@h.example/x.git", tag = "1"}\nwheel = {url = "https://u:tok@h.example/y.whl"}\nlocal = {path = "../l"}\n',
                     "package.json": json.dumps({"dependencies": {"x": "npm:next", "y": "npm:*", "z": "catalog:", "next": "15"}}), "pnpm-workspace.yaml": "catalog:\n  z: npm:^2\n"})
        git(r, "config", "color.ui", "always")
        out = cli("--inventory", r)[1]
        got = {k: v[1][0][0] for k, v in said(out).items()}
        want = {"caddy": "2", "x": "next", "y": "*", "z": "^2", "next": "15"}
        try:
            import tomllib  # noqa: F401
            want.update(mine="git URL", wheel="https URL")
        except ImportError:
            pass
        check(got == want and "tok" not in json.dumps(out), "inv_as_people_write_it: %r" % {k: (got.get(k), want.get(k)) for k in set(got) | set(want) if got.get(k) != want.get(k)})
        check([(p["file"], p["line"]) for p in out["problems"]] == [("flow.yaml", 2)], "inv_says_a_flow_map_in_any_file: %r" % out["problems"])
        r, _ = scan({"package.json": '{"dependencies": {"dev": "1"}}'})
        git(r, "branch", "-m", "main", "develop")
        git(r, "switch", "-q", "-c", "feature/x")
        out = cli("--inventory", r)[1]
        check([(x.get("branch"), x.get("guessed")) for x in out["repos"]] == [("feature/x", True)], "inv_says_which_branch_it_read: %r" % out["repos"])
        git(r, "update-ref", "refs/remotes/origin/feature/x", "HEAD")
        git(r, "update-ref", "refs/remotes/origin/develop", "HEAD")
        check([(x.get("branch"), x.get("guessed")) for x in cli("--inventory", r)[1]["repos"]] == [("feature/x", True)], "inv_says_so_with_two_odd_branches_on_origin")
        # versions that stand in a catalog
        _, out = scan({"package.json": json.dumps({"workspaces": {"packages": ["a"], "catalog": {"bun": "^1"}, "catalogs": {"t": {"vite": "^7"}}},
                       "dependencies": {"next": "catalog:", "vue": "catalog:v3", "bun": "catalog:", "vite": "catalog:t", "lost": "catalog:x"}}),
                       "pnpm-workspace.yaml": 'catalog:\n  next: ">=18 <20"\ncatalogs:\n  v3:\n    vue: ^3.5  # c\n', ".yarnrc.yml": "catalog:\n  other: 1\n"})
        got = {k: v[1][0][0] for k, v in said(out).items()}
        check(got == {"next": ">=18 <20", "vue": "^3.5", "bun": "^1", "vite": "^7", "lost": ""} and [p["kind"] for p in out["problems"]] == ["unknown-version"], "inv_catalogs: %r %r" % (got, out["problems"]))
        # what no package file declares: scripts, container files, pipelines, and a package of a test's own
        many = lambda pattern, n: {pattern % i: "x\n" for i in range(n)}
        _, out = scan(dict(many("bin/%d.sh", 6), **many("lib/%d.py", 5), **many("node_modules/x/%d.js", 9), **many(".hidden/%d.rb", 9), **many("tests/fixtures/%d.php", 9), **{
            "one.lua": "x\n", ".github/workflows/ci.yml": "on: push\n", ".github/workflows/b.yaml": "on: push\n", "Dockerfile": "FROM redis:7\n", "p/.claude-plugin/plugin.json": "{}\n"}))
        check([(u["name"], u["quadrant"], [(p["repo"], p["files"], p["path"]) for p in u["places"]]) for u in out["undeclared"]] == [
            ("Bash", "languages-frameworks", [("acme-api", 6, "bin/0.sh")]), ("Lua", "languages-frameworks", [("acme-api", 1, "one.lua")]), ("Python", "languages-frameworks", [("acme-api", 5, "lib/0.py")]),
            ("Claude Code plugins", "platforms", [("acme-api", 1, "p/.claude-plugin/plugin.json")]), ("Docker", "platforms", [("acme-api", 1, "Dockerfile")]),
            ("GitHub Actions", "platforms", [("acme-api", 2, ".github/workflows/b.yaml")])], "inv_undeclared: %r" % out["undeclared"])
        check(out["undeclared"][0]["source"] == "acme-api: 6 files, such as bin/0.sh", "inv_undeclared_source: %r" % out["undeclared"][0])
        _, out = scan({"a.sh": "x\n", "b.sh": "x\n"})
        check([u["name"] for u in out["undeclared"]] == ["Bash"] and out["technologies"] == [], "inv_undeclared_in_a_small_repository: %r" % out["undeclared"])
        _, out = scan(dict(many("app/%d.py", 60), **many("web/%d.ts", 8), **many("web/%d.js", 8), **many("t/%d.sh", 2), **{
            "Dockerfile": "FROM python:3.12\n", "package.json": json.dumps({"dependencies": {"vue": "^3"}, "devDependencies": {"typescript": "^5"}})}))
        check([(u["name"], u.get("few")) for u in out["undeclared"]] == [("Bash", True), ("JavaScript", None), ("Docker", None)], "inv_declared_ones_are_not_said_twice: %r" % out["undeclared"])
        _, out = scan({"package.json": json.dumps({"dependencies": {"vue": "^3", "both": "1"}}), "tests/fixtures/app/package.json": json.dumps({"dependencies": {"left": "1", "both": "1"}}),
                       "tests/fixtures/app/Dockerfile": "FROM redis:7\n", "src/testdata/package.json": json.dumps({"dependencies": {"right": "1"}})})
        check(sorted(t["package"] for t in out["technologies"] if t.get("fixture")) == ["left", "redis", "right"] and out["undeclared"] == [], "inv_a_tests_own_package_is_marked: %r %r" % (out["technologies"], out["undeclared"]))
        check(out["unread"] == [] and out["problems"] == [], "inv_a_fixture_is_no_problem: %r" % out)
        _, out = scan(dict(many("services/fixtures/%d.ts", 9), **{"services/fixtures/package.json": json.dumps({"dependencies": {"fastify": "5"}}), "requirements.txt": "docker==7.0\n", "Dockerfile": "FROM x/y:1\n",
                                                                "tests/fixtures/package.json": "{", "tests/a/fixtures/go.mod": "x\n", "__fixtures__/pom.xml": "x\n"}))
        check([t["package"] for t in out["technologies"] if t.get("fixture")] == [] and [u["name"] for u in out["undeclared"]] == ["TypeScript", "Docker"] and out["unread"] == [] and out["problems"] == [],
              "inv_a_service_called_fixtures: %r" % out)
        r1, _ = scan(many("s/%d.sh", 5), "one")
        r2, _ = scan(many("s/%d.sh", 7), "two")
        code, out, err = cli("--inventory", r1, r2)
        check([u["source"] for u in out["undeclared"]] == ["one: 5 files, such as s/0.sh; two: 7 files, such as s/0.sh"], "inv_undeclared_in_two: %r %s" % (out["undeclared"], err))

        # a workspace below the top: each package's own, the nearest that gives the version, and never one beside it
        ask = lambda *more: json.dumps({"dependencies": dict({"next": "catalog:"}, **{m: "catalog:" for m in more})})
        _, out = scan({"package.json": ask("top"), "pnpm-workspace.yaml": "catalog:\n  next: ^13\n  top: ^1\n",
                       "shop/pnpm-workspace.yaml": "catalog:\n  next: ^14\n", "shop/ui/package.json": ask("only-till"), "plain/package.json": ask("top"),
                       "bad/package.json": "{", "bad/in/package.json": ask(), "flow/pnpm-workspace.yaml": "catalog: {next: ^17}\n", "flow/package.json": ask(),
                       "till/.yarnrc.yml": "catalog:\n  next: ^15\n  only-till: ^3\n", "till/a/b/package.json": ask("only-till"),
                       "bun/package.json": json.dumps({"workspaces": {"catalog": {"next": "^16"}}, "dependencies": {"next": "catalog:"}}),
                       "odd/pnpm-workspace.yaml": "\0", "odd/package.json": ask()})
        got = {(t["package"], d["path"]): d["version"] for t in out["technologies"] for d in t["declared"]}
        check({k: v for k, v in got.items() if k[0] == "next"} == {("next", "package.json"): "^13", ("next", "shop/ui/package.json"): "^14", ("next", "till/a/b/package.json"): "^15", ("next", "bun/package.json"): "^16", ("next", "plain/package.json"): "^13", ("next", "bad/in/package.json"): "^13",
                                                                   ("next", "odd/package.json"): "", ("next", "flow/package.json"): ""}
              and [got[k] for k in (("top", "package.json"), ("top", "plain/package.json"), ("only-till", "till/a/b/package.json"), ("only-till", "shop/ui/package.json"))] == ["^1", "^1", "^3", ""],
              "inv_catalogs_below_the_top: %r" % got)
        check(sorted((p["kind"], p["file"]) for p in out["problems"]) == [("unknown-version", p) for p in ("flow/package.json", "odd/package.json", "shop/ui/package.json")] + [("unreadable", p) for p in ("bad/package.json", "odd/pnpm-workspace.yaml")], "inv_catalogs_below_the_top, what is said: %r" % out["problems"])
        # a signed commit where the user shows signatures; a clone with no origin that stands on another branch; origin's branch, not the checkout's
        r, _ = scan({"package.json": '{"dependencies": {"old": "1"}}'})
        git(r, "config", "log.showSignature", "true")
        git(r, "switch", "-q", "-c", "work")
        commit(r, {"package.json": '{"dependencies": {"new": "1"}}'})
        code, out, err = cli("--inventory", r)
        check(code == 0 and list(said(out)) == ["old"], "inv_reads_the_default_branch_of_a_clone_with_no_origin: %s %r" % (err, list(said(out))))
        o = r + "-o"
        subprocess.run(["git", "clone", "-q", "--branch", "main", r, o], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for k, v in (("user.email", "t@example.invalid"), ("user.name", "t"), ("commit.gpgsign", "false"), ("maintenance.auto", "false")):
            git(o, "config", k, v)
        git(o, "remote", "set-head", "origin", "main")
        commit(o, {"package.json": '{"dependencies": {"ahead": "1"}}'})
        check(list(said(cli("--inventory", o)[1])) == ["old"], "inv_reads_origin_s_branch_not_head")
        _, out = scan({"package.json": '{"optionalDependencies": {"o": "1"}, "devDependencies": {"both": "1"}}', "b/package.json": '{"dependencies": {"both": "1"}}'})
        check({k: v[0] for k, v in said(out).items()} == {"o": "runtime", "both": "runtime"}, "inv_optional_and_promoted: %r" % said(out))

        # git runs nothing the configuration names, and what a clone lacks is said, never read as not there
        r, want = scan({"package.json": '{"dependencies": {"vue": "1"}}', "svc.yml": "services:\n  a:\n    image: redis:7\n", "x/a.yml": "a: 1\n", "x/b.yaml": "b: 1\n", "x/pod.yml": "spec:\n  image: nginx:1\n",
                         "lib/vendor/z/odd.yml": "services:\n  a:\n    image: x\n", ".github/w.yml": "a: 1\n", "node_modules/p/x.yml": "a: 1\n", "README.md": "x"})
        check(sorted(said(want)) == ["redis", "vue"] and want["problems"] == [] and [u["path"] for u in want["unread"]] == ["lib/vendor/"], "inv_plain: %r" % want)
        put(tmp, {"lab/x": "", "labs/x": "", "sub/f": "x"})
        clones, fetched = H.lab_partial(r, os.path.join(tmp, "labs"))
        for name, clone in clones:
            code, state_, err = cli("--state", "--root", clone)
            if name == "full":
                full = state_
            check(code == 0 and state_ == full or name != "full" and code == 2 and "partial clone" in err, "state_in_a_%s_clone: %r %s" % (name, state_, err))
            code, out, err = cli("--inventory", clone)
            if name == "full":
                check(code == 0 and sorted(said(out)) == ["redis", "vue"], "inv_full: %s" % err)
            elif name == "tree:0":
                check(code == 2 and "partial clone" in err, "inv_treeless: %r %s" % (out, err))
            else:
                bad = [(p["kind"], p["file"], "and 4 more YAML files" in p["detail"]) for p in out.get("problems", [])]
                check(code == 0 and out["technologies"] == [] and bad == [("unreadable", "package.json", False), ("unreadable", "lib/vendor/z/odd.yml", True)], "inv_blobless: %r %s" % (out, err))
                check(not fetched(), "inv_fetches_nothing")
                for p in ("svc.yml", "x/pod.yml"):
                    H.lab_fetch(clone, "cat-file", "blob", "HEAD:" + p)
                _, out, _ = cli("--inventory", clone)
                bad = [(p["kind"], p["file"], "and 2 more YAML files" in p["detail"]) for p in out.get("problems", [])]
                check(sorted(said(out)) == ["redis"] and bad == [("unreadable", "package.json", False), ("unreadable", "lib/vendor/z/odd.yml", True)], "inv_blobless_with_two_fetched: %r" % out)
                H.lab_fetch(clone, "cat-file", "blob", "HEAD:lib/vendor/z/odd.yml")
                check([u["path"] for u in cli("--inventory", clone)[1]["unread"]] == ["lib/vendor/"], "inv_blobless_vendor")
                # origin's default branch names a commit that is lost, or nothing git can read: never another branch instead
                git(clone, "update-ref", "refs/remotes/origin/develop", "HEAD")
                git(clone, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/develop")
                for held in ("1" * 40, "0" * 40, "garbage", ""):
                    put(clone, {".git/refs/remotes/origin/develop": held + "\n" * bool(held)})
                    code, out, err = cli("--inventory", clone)
                    check(code == 2 and "refs/remotes/origin/" in err, "inv_a_default_branch_git_cannot_read: %r: %r %s" % (held, out.get("repos"), err))
        ran = H.lab_hostile(r, os.path.join(tmp, "lab"), "tr x y")
        init(os.path.join(tmp, "sub"))
        commit(os.path.join(tmp, "sub"), {})
        H._plain(r, "-c", "protocol.file.allow=always", "submodule", "--quiet", "add", os.path.join(tmp, "sub"), "sub", check=True)
        os.utime(os.path.join(r, "README.md"), (1, 1))
        commit(r, {})  # as the filter gives it
        now = time.time_ns() // 10**9 * 10**9 - 10**12 + 123
        for touched, inside, new in ((t, i, n) for t in (False, True) for i in (False, True) for n in (None, "new/n.txt", "n\u00e9.txt")):
            os.utime(os.path.join(r, "README.md"), ns=(now, now))
            H._plain(r, "add", "-A"), H._plain(r, "reset", "-q")
            if touched:
                os.utime(os.path.join(r, "README.md"), ns=(now + 10**10, now + 10**10))
            put(r, {"sub/f": "y" if inside else "x"})
            if new:
                put(r, {new: "x"})
            ran()
            code, got, err = cli("--state", "--root", r)
            names = ran()
            want = {p for p in ("README.md" if touched else None, "sub" if inside else None, new) if p}
            check(code == 0 and set(got["dirty"]) == want and got["unsure"] == ["README.md"] * touched and names == [], "state_runs_no_program: %r: %r %r %s" % (want, got, names, err))
            if new:
                os.remove(os.path.join(r, new))
        put(r, {"sub/f": "x"})
        H._plain(r, "mv", "README.md", "READ.md", check=True)
        os.utime(os.path.join(r, "READ.md"), ns=(now + 10**11, now + 10**11))
        code, got, err = cli("--state", "--root", r)
        check(code == 0 and sorted(got["dirty"]) == ["READ.md", "README.md"] and got["unsure"] == [], "state_a_staged_change_is_certain: %r %s" % (got, err))
        H._plain(r, "mv", "READ.md", "README.md", check=True)
        git(r, "config", "status.renames", "copies")
        put(r, {"x/a.yml": "a: 1\nb: 2\n", "x/copy.yml": "a: 1\n"})
        H._plain(r, "add", "-A")
        code, got, err = cli("--state", "--root", r)
        check(code == 0 and sorted(got["dirty"]) == ["x/a.yml", "x/copy.yml"], "state_names_a_path_once: %r %s" % (got, err))
        H._plain(r, "reset", "-q", "--hard")
        ran()
        code, got, err = cli("--inventory", r)
        check(code == 0 and sorted(said(got)) == ["redis", "vue"] and ran() == [], "inv_runs_no_program: %r %s" % (got, err))
        # a remote named by its URL, as `git fetch --filter=blob:none <URL>` leaves one
        git(r, "config", "remote.https://u:SECRET@h.example/o/r.git.promisor", "true")
        git(r, "config", "remote.upstream.url", "x")
        _, got, _ = cli("--state", "--root", r)
        check(sorted(got.get("remotes", [])) == ["<an address>", "upstream"] and "SECRET" not in json.dumps(got), "state_a_remote_named_by_its_url: %r" % got.get("remotes"))
        git(r, "config", "core.bare", "https://u:SECRET@h.example/o/r.git")
        code, _, err = cli("--state", "--root", r)
        check(code == 2 and "SECRET" not in err and "an address" in err, "state_no_credential_out_of_git_s_words: %r %s" % (code, err))

        # --- the radar
        inv = {"repos": [{"name": "acme-api", "commit": "abc1234", "date": "2026-12-20"}, {"name": "acme-web", "commit": "def5678", "date": "2026-12-21"}],
               "technologies": [{"n": 1, "package": "laravel/framework", "ecosystem": "composer", "group": "runtime", "declared": [{"repo": "acme-api", "version": "^13.0", "path": "composer.json", "line": 19}]},
                                {"n": 2, "package": "react", "ecosystem": "npm", "group": "runtime", "declared": [{"repo": "acme-web", "version": "^19", "path": "package.json", "line": 5}, {"repo": "acme-api", "version": "^18", "path": "ui/package.json", "line": 4}]},
                                {"n": 3, "package": "php", "ecosystem": "container", "group": "platform", "declared": [{"repo": "acme-api", "version": "8.5-cli", "path": "Dockerfile", "line": 2}]},
                                {"n": 4, "package": "php", "ecosystem": "composer", "group": "platform", "declared": [{"repo": "acme-api", "version": "^8.5", "path": "composer.json", "line": 3}]}]}
        L, Q = {"pick": [1], "name": "Laravel", "quadrant": "languages-frameworks"}, "languages-frameworks"

        def draw(entries, *more, keep=None):
            ar = keep or os.path.join(tempfile.mkdtemp(dir=tmp), "arch")
            if not keep:
                put(tmp, {"a.json": json.dumps(A)})
                cli("--foundation", os.path.join(tmp, "a.json"), "--root", ar)
            put(tmp, {"inv.json": json.dumps(inv), "plan.json": json.dumps({"entries": entries})})
            return (ar,) + cli("--radar", os.path.join(tmp, "plan.json"), "--from", os.path.join(tmp, "inv.json"), "--root", ar, *more)

        full = [L, {"pick": [2], "quadrant": Q, "ring": "hold", "note": 'being "replaced": see ADR'}, {"pick": [3, 4], "name": "PHP", "quadrant": Q}]
        ar, code, out, err = draw(full)
        got = text(ar, "radar/radar.yaml") if code == 0 else ""
        for want in ('  - name: "Laravel"\n    ring: adopt\n    quadrant: languages-frameworks\n    components: ["acme-api"]\n    note: "^13.0 (laravel/framework)"\n    source: "acme-api composer.json:19"\n',
                     '  - name: "react"\n    ring: hold\n    quadrant: languages-frameworks\n    components: ["acme-api", "acme-web"]\n    note: "^18, ^19. being \\"replaced\\": see ADR"\n    source: "acme-api ui/package.json:4; acme-web package.json:5"\n',
                     '    note: "8.5-cli, ^8.5"\n    source: "acme-api Dockerfile:2; acme-api composer.json:3"\n', "acme-web def5678 (2026-12-21)"):
            check(want in got, "radar_writes: %r not in %s %s" % (want, got, err))
        check(out.get("entries") == 3 and text(ar, "index.yaml").count("path: radar/radar.yaml") == (1 if code == 0 else 0) == 1, "radar_is_catalogued: %r" % out)
        named = {"name": "Managed queue", "quadrant": "platforms", "components": ["acme-api"], "source": "named by the architect, 2026-12-23"}
        new, code, out, err = draw([L, named])
        check(code == 0 and '  - name: "Managed queue"\n    ring: adopt\n    quadrant: platforms\n    components: ["acme-api"]\n    note: ""\n    source: "named by the architect, 2026-12-23"\n' in text(new, "radar/radar.yaml"), "radar_takes_what_no_file_declares: %s" % err)
        inv["technologies"][3]["declared"][0]["path"] = "a\x7f/composer.json"
        new, code, out, err = draw([dict(L, pick=[4])])
        check(code == 0 and "\x7f" not in text(new, "radar/radar.yaml") and "a\\u007f/composer.json:3" in text(new, "radar/radar.yaml"), "radar_escapes_control_characters: %s" % err)
        both = {"repos": inv["repos"], "technologies": inv["technologies"], "undeclared": [{"name": "PHP", "quadrant": "languages-frameworks", "source": "tools: 9 files, such as a.php", "places": [{"repo": "tools", "files": 9, "path": "a.php"}]}]}
        json.dump(both, open(os.path.join(tmp, "both.json"), "w"))
        for name, entry, want in (("one", {"pick": [1], "undeclared": ["PHP"], "name": "PHP", "quadrant": "languages-frameworks"}, "; tools: 9 files, such as a.php"),
                                  ("alone", {"undeclared": ["PHP"], "quadrant": "languages-frameworks"}, 'components: ["tools"]\n    note: ""\n    source: "tools: 9 files, such as a.php"')):
            json.dump({"entries": [entry]}, open(os.path.join(tmp, "p.json"), "w"))
            code, out, err = cli("--radar", os.path.join(tmp, "p.json"), "--from", os.path.join(tmp, "both.json"), "--root", ar)
            got = text(ar, "radar/radar.yaml") if code == 0 else err
            check(code == 0 and want in got and '"tools"' in got and "name: \"PHP\"" in got, "radar_takes_what_no_file_declares %s: %s" % (name, got[-400:]))
        json.dump({"entries": [{"undeclared": ["Go"], "quadrant": "platforms"}]}, open(os.path.join(tmp, "p.json"), "w"))
        check(cli("--radar", os.path.join(tmp, "p.json"), "--from", os.path.join(tmp, "both.json"), "--root", ar)[0] == 2, "radar_refuses_an_undeclared_one_it_does_not_know")
        _, code, out, err = draw(full[:1], keep=ar)
        check(code == 0 and text(ar, "radar/radar.yaml").count("- name:") == 1 and text(ar, "index.yaml").count("path: radar/radar.yaml") == 1, "radar_written_again_replaces: %s" % err)
        ar, code, out, err = draw(full, "--check")
        check(code == 0 and not os.path.exists(os.path.join(ar, "radar")), "radar_check_writes_nothing: %s" % err)
        for what, entries in (("unknown n", [dict(L, pick=[9])]), ("no pick", [dict(L, pick=[])]), ("a ring", [dict(L, ring="keep")]), ("a quadrant", [dict(L, quadrant="x")]), ("no entry", []),
                              ("no source", [{k: v for k, v in named.items() if k != "source"}]), ("both", [dict(named, pick=[1])]), ("two names", [L, dict(L, pick=[2], name="LARAVEL")]), ("one n twice", [L, dict(L, name="Other")]), ("a name", [dict(L, name="a\nb")]), ("no list", None)):
            ar, code, out, err = draw(entries)
            check(code == 2 and not os.path.exists(os.path.join(ar, "radar")) and "radar" not in text(ar, "index.yaml"), "radar_refuses %s: %r" % (what, out))

    # --- no name of a repository's is printed that is not fit to be read
    with tempfile.TemporaryDirectory() as tmp:
        X, hid = H.PLANT, "a %s whose name is outside the safe class"
        r = os.path.join(tmp, "arch")
        init(r)
        commit(r, {"index.yaml": "artifacts:\n", "templates/STD-template.md": "x\n", "docs/adr/0001-a%s.md" % X: "# x\n", "x%s.txt" % X: "x\n", "my notes.txt": "x\n", ".config/a.yml": "x: 1\n"})
        git(r, "checkout", "-q", "-b", "docs/standards$(id)\u202e")
        commit(r, {"standards/STD-A-001-x.md": "# x\n"})
        git(r, "checkout", "-q", "main")
        put(r, {"new%s.txt" % X: "x\n"})
        git(r, "config", "remote.up$(id)\u202e.url", "https://h.example/o/r.git")
        c = os.path.join(tmp, "code")
        init(c)
        package = json.dumps({"name": "x", "dependencies": {"laravel": "1.0", "bad" + X: "2.0"}})
        commit(c, {"app%s/package.json" % X: package, "@scope/my app/package.json": package, "broken%s/package.json" % X: '{"x%s' % X, "img%s/Dockerfile" % X: "FROM $WHAT\n", "go%s/go.mod" % X: "x\n",
                   "deep/package.json": "[" * 200000, "deep/pyproject.toml": "a = " + "[" * 3000, "long/requirements.txt": "x" + " " * 4000 + "a\nlaravel  >=  1.0,   <2\n",
                   "src%s.py" % X: "x\n", ".github/workflows/a%s.yml" % X: "x: 1\n"})
        git(c, "checkout", "-q", "-b", "trunk$(id)\u202e"), git(c, "branch", "-q", "-D", "main")
        put(tmp, {"doc.md": "# One%s\n\nTwo%s\n===\n" % (H.ODD, H.ODD)})
        got = {}
        for what in (("--state", "--root", r), ("--inventory", c), ("--headings", os.path.join(tmp, "doc.md"))):
            try:
                p = subprocess.run([sys.executable, me, *what], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
            except subprocess.TimeoutExpired:
                check(False, "planted_names %s takes forever" % what[0])
                got[what[0]] = {}
                continue
            leaks = H.lab_leaks(p.stdout) + H.lab_leaks(p.stderr)
            check(p.returncode == 0 and leaks == [], "planted_names %s: %r" % (what[0], (p.returncode, leaks or p.stderr[-300:])))
            got[what[0]] = json.loads(p.stdout) if p.returncode == 0 else {}
        s, v = got["--state"], got["--inventory"] or {"repos": [{}], "problems": [], "unread": [], "technologies": []}
        check((s.get("branch"), s.get("default"), s.get("adding"), s.get("dirty"), s.get("remotes")) == ("main", "main", [hid % "branch"], [hid % "file"], [hid % "remote"]) and hid % "file in docs/adr/" in s.get("sources", [])
              and {'"my notes.txt"', ".config/a.yml", hid % "file"} <= set(s.get("other", [])), "planted_names_keep_their_place: %r" % s)
        toml, unread = {("deep/pyproject.toml", "it is nested too deep to be read")}, [hid % "file"]
        try:
            import tomllib  # noqa: F401
        except ImportError:  # Python before 3.11: the file is listed as unread, whatever it holds
            toml, unread = set(), ["deep/pyproject.toml", hid % "file"]
        check([d["path"] for t in v.get("technologies", []) if t["ecosystem"] == "npm" for d in t["declared"]] == ['"@scope/my app/package.json"', hid % "file"] and v["repos"][0].get("branch") == hid % "branch"
              and {(p["kind"], p["file"]) for p in v["problems"]} >= {("unreadable", hid % "file"), ("unknown-package", hid % "file"), ("unknown-image", hid % "file")} and sorted(u["path"] for u in v["unread"]) == sorted(unread)
              and {(p["file"], p["detail"]) for p in v["problems"]} >= {("deep/package.json", "it is nested too deep to be read")} | toml
              and [d["version"] for t in v["technologies"] if t["ecosystem"] == "python" for d in t["declared"]] == [">= 1.0, <2"],
              "planted_names_in_a_clone_keep_their_place: %r" % v)
        json.dump(v, open(os.path.join(tmp, "inv.json"), "w"))
        json.dump({"entries": [{"pick": [t["n"] for t in v.get("technologies", []) if t["package"] == "laravel"], "name": "Laravel", "quadrant": "platforms"}]}, open(os.path.join(tmp, "p.json"), "w"))
        code, out, err = cli("--radar", os.path.join(tmp, "p.json"), "--from", os.path.join(tmp, "inv.json"), "--root", r)
        check(code == 0 and H.lab_leaks(text(r, "radar", "radar.yaml").encode()) == [] and json.dumps('code "@scope/my app/package.json":1')[1:-1] in text(r, "radar", "radar.yaml"), "planted_names_never_reach_the_radar: %s" % err)
        # origin's HEAD is read whole: beside a tag called origin/trunk, its short name is another
        bare, far = os.path.join(tmp, "far.git"), os.path.join(tmp, "far")
        subprocess.run(["git", "init", "-q", "--bare", "-b", "trunk", bare], check=True)
        git(r, "push", "-q", bare, "main:refs/heads/trunk", "main:refs/heads/feature")
        subprocess.run(["git", "clone", "-q", "-b", "feature", bare, far], check=True)
        git(far, "tag", "origin/trunk")
        s = cli("--state", "--root", far)[1]
        check((s.get("branch"), s.get("default")) == ("feature", "trunk"), "a_tag_called_as_origin_s_branch: %r" % s)
        git(r, "branch", "-q", "-m", "main", "main$(id)")
        s = cli("--state", "--root", r)[1]
        check((s.get("branch"), s.get("default")) == (hid % "branch", ""), "a_default_branch_of_such_a_name_is_none: %r" % s)
        code, _, err = cli("--state", "--root", os.path.join(tmp, "no" + X))
        check(code == 2 and err.count("\n") == 1 and H.lab_leaks(err.replace("Phase handoff", "").encode()) == [], "planted_names_on_stderr: %r" % err)

    print("architecture-init selftest: " + ("FAIL" if failures else "PASS"))
    for f in failures:
        print("  " + f)
    return 1 if failures else 0


def headings(path):
    """[line, heading] of each heading of a Markdown file, of the first four levels or underlined, none from its frontmatter, a
    comment or a code block: a fence is closed by its own character, at least as many of them and nothing after, and a line
    of code that opens with three backticks and holds another is none."""
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        lines = fh.read().split("\n")
    out, fence, comment = [], None, False
    ends = next((n for n, ln in enumerate(lines[1:], 2) if ln.rstrip() in ("---", "...")), 0) if lines[0].rstrip() == "---" else 0
    for n, ln in enumerate(lines, 1):
        if n <= ends:
            continue
        if comment or not fence and re.match(r"^ {0,3}<!--", ln):
            comment = "-->" not in ln
            continue
        m = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", ln)
        if fence:
            if m and m.group(1).startswith(fence) and not m.group(2).strip():
                fence = None
        elif m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            fence = m.group(1)
        elif re.match(r"^ {0,3}#{1,4}[ \t]", ln):
            out.append([n, ln.strip()])
        elif re.match(r"^ {0,3}(=+|-+)\s*$", ln) and n > ends + 1 and re.match(r"^ {0,3}(?![#>|<]|[-*+] |\d+[.)] |[`~]{3}|(?:[-*_] *){3,}$|=+\s*$)\S", lines[n - 2]):
            out.append([n - 1, lines[n - 2].strip()])
    return {"headings": out}


def main():
    ap = argparse.ArgumentParser(description="Set up an architecture repository: its foundation and its radar.")
    ap.add_argument("--root", help="the repository to set up")
    ap.add_argument("--foundation", metavar="ANSWERS", help="write the bundled files, filled from an answers file")
    ap.add_argument("--state", action="store_true", help="print what the repository holds already")
    ap.add_argument("--origin-heads", metavar="FILE", help="with --state: what git ls-remote --heads origin printed")
    ap.add_argument("--replace", action="append", default=[], metavar="PATH", help="with --foundation: write over this file")
    ap.add_argument("--ci", choices=("github", "gitlab"), help="with --foundation: write that host's pipeline file too")
    ap.add_argument("--inventory", nargs="+", metavar="CLONE", help="print the technologies the clones' package files declare")
    ap.add_argument("--radar", metavar="PLAN", help="write the radar a plan file picks from an inventory")
    ap.add_argument("--from", dest="from_", metavar="INVENTORY", help="with --radar: the file --inventory printed")
    ap.add_argument("--check", action="store_true", help="with --radar: validate the plan and write nothing")
    ap.add_argument("--headings", metavar="DOCUMENT", help="print a Markdown document's headings, code left out")
    ap.add_argument("--selftest", action="store_true", help="run the built-in fixtures and exit")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    modes = [m for m in ("state", "foundation", "inventory", "radar", "headings") if getattr(a, m)]
    if len(modes) != 1 or not (a.root or a.inventory or a.headings) or bool(a.radar) != bool(a.from_):
        print("architecture-init: give exactly one of --state, --foundation, --inventory, --radar, --headings, with --root for all but "
              "--inventory and --headings, and --from for --radar", file=sys.stderr)
        return 2

    def load(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)

    try:
        if a.state:
            out = state(a.root, H.origin_heads(a.origin_heads))
        elif a.headings:
            out = headings(a.headings)
        elif a.inventory:
            out = inventory(a.inventory)
        elif a.radar:
            out = radar(a.root, load(a.from_), load(a.radar), a.check)
        else:
            out = foundation(a.root, load(a.foundation), a.replace, a.ci)
    except Exception as e:  # anything unexpected is "could not run", never a partial result
        print(H.not_run("architecture-init", e), file=sys.stderr)
        return 2
    print(json.dumps(H.printed(out, HOW), indent=2))  # ASCII-escaped: valid JSON on any stdout encoding
    return 0


if __name__ == "__main__":
    sys.exit(main())
