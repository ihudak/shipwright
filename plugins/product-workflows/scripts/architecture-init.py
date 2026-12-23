#!/usr/bin/env python3
"""architecture-init.py — the deterministic half of the init-architecture command.

  architecture-init.py --foundation <answers.json> --root <dir> [--replace <path>]… [--ci github|gitlab]
  architecture-init.py --state --root <dir>
  architecture-init.py --inventory <clone> [<clone>…]
  architecture-init.py --radar <plan.json> --from <inventory.json> --root <dir> [--check]
  architecture-init.py --selftest

--state: what the repository at <dir> holds already — its default branch, its remote, whether it is an architecture
repository, what else is in it, and the branches of an earlier run. Reads only.
--foundation: writes the files bundled in ../scaffold/architecture into <dir>, with {"project", "approver", "date"}
from the answers file in their placeholders, and an applied.yaml that already holds the one decision they record. A
file that is there already is left as it stands and listed, unless --replace names it; a .gitignore gets the lines it
lacks.
--inventory: each technology the clones' npm, Composer, Python and container files declare, with its version and the
line that says so, read at each clone's default branch and never from its working tree; and the package files of other
kinds, which it does not read.
--radar: writes radar/radar.yaml and its catalog entry from {"entries": [{"pick": [<n>, …], "name", "quadrant",
"ring", "note"}]}, `n` being an inventory's numbers; an entry for what no file declares gives "components" and "source"
in place of "pick". What is in use where, at which version, is the inventory's to say
and never the plan's. With --check it validates the plan and writes nothing.

Git and the ledger are read and written through architecture-harvest.py and architecture-apply.py, loaded from beside
this file. Python standard library only.

Exit 0: it ran — problems are listed in the JSON. Exit 2: it could not run, and wrote nothing.
"""

import argparse
import datetime
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P = _load("architecture-apply")
S, H = P.S, P.H
Abort = H.Abort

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
    """Write {path: text}, every path looked at before the first is written."""
    for path, body in [(_regular(root, rel), body) for rel, body in files.items()]:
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
HOUSEKEEPING_RE = re.compile(r"^(README|LICEN[CS]E|COPYING|NOTICE|SECURITY|CODEOWNERS|AGENTS|CLAUDE)[^/]*$|^\.git|^(docs/)?CODEOWNERS$|^\.editorconfig$", re.I)


def _sources(files):
    return [p for p in files if SOURCE_RE.match(p) or p.endswith(".md") and p.startswith(S.ADR_DIRS)]


def _has(root, ref):
    return subprocess.run(["git", "-C", root, "rev-parse", "--verify", "--quiet", ref + "^{commit}"], stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL).returncode == 0


def _default(root, branch):
    """Origin's HEAD branch; where nothing recorded it, main or master, whichever origin holds, or this clone where it has
    no origin; else the one checked out."""
    try:
        name = H.git(root, "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD").strip()[len("origin/"):]
        if _has(root, "refs/remotes/origin/" + name):
            return name
    except Abort:
        pass
    held = [b for at in ("refs/remotes/origin/", "refs/heads/") for b in ("main", "master") if _has(root, at + b)]
    return branch if branch in held or not held else held[0]


def _host(root):
    """github or gitlab where origin's host name says so. The URL can hold a credential, so it is never shown."""
    try:
        url = H.git(root, "config", "--get", "remote.origin.url").strip()
    except Abort:
        return None
    m = re.match(r"^(?:[A-Za-z][A-Za-z0-9+.-]*://)?(?:[^/@]*@)?([^/:]+)[:/]", url)
    return next((h for h in ("github", "gitlab") if m and h in m.group(1).lower()), None)


def state(root):
    if not os.path.isdir(root):
        raise Abort("%s is not a directory" % root)
    try:
        top = H.git(root, "rev-parse", "--show-toplevel").strip()
    except Abort:
        raise Abort("%s is not a git repository" % root)
    if os.path.realpath(top) != os.path.realpath(root):
        raise Abort("%s is not its repository's top level (%s is)" % (root, top))
    branch = H.git(root, "branch", "--show-current").strip()
    dirty = [e[3:] for e in H.git(root, "status", "--porcelain", "-z", "--no-renames", "--untracked-files=all").split("\0") if e]
    default = _default(root, branch)
    remotes = H.git(root, "remote").split()
    local, theirs = "refs/heads/" + default, "refs/remotes/origin/" + default
    out = {"commit": None, "branch": branch, "default": default, "host": _host(root), "remotes": remotes, "dirty": dirty, "ahead": 0, "behind": 0,
           "origin": "none" if "origin" not in remotes else "ok" if _has(root, theirs) else "empty",
           "sources": [], "other": [], "other_count": 0, "pending": []}
    if not _has(root, "HEAD"):
        return out
    at = local if _has(root, local) else "HEAD"
    files = H.list_files(root, H.resolve(root, at))
    other = [p for p in files if not HOUSEKEEPING_RE.match(p) and p not in _sources(files)]
    out.update(commit=H.git(root, "rev-parse", "--short", at).strip(), sources=_sources(files), other=other[:20], other_count=len(other))
    if out["origin"] == "ok" and at == local:
        out["behind"], out["ahead"] = (int(n) for n in H.git(root, "rev-list", "--left-right", "--count", "%s...%s" % (theirs, local)).split())
    for ref in H.git(root, "for-each-ref", "--format=%(refname)", "--no-merged", at, "refs/heads", "refs/remotes/origin").split():
        # a run's branch holds both files from its first commit, and a branch that only adds an ADR is somebody's work
        if ref not in ("refs/remotes/origin/HEAD", theirs) and {"index.yaml", P.LEDGER} <= set(H.list_files(root, ref)) - set(files):
            out["pending"].append(re.sub(r"^refs/(heads|remotes)/", "", ref))
    return out


# --- the inventory -----------------------------------------------------------------------

UNREAD_RE = re.compile(r"(^|/)(go\.mod|pom\.xml|build\.gradle(\.kts)?|build\.sbt|Cargo\.toml|Gemfile|Pipfile|Podfile|Package\.swift|pubspec\.yaml"
                       r"|mix\.exs|setup\.(py|cfg)|environment\.ya?ml|deno\.jsonc?|Chart\.yaml|[^/]+\.(cs|fs|vb)proj)$")
DOCKER_RE = re.compile(r"^(.+\.)?(Dockerfile|Containerfile)([._-](?!(dockerignore|md|txt|sh)$)[^/]+)?$", re.I)
COMPOSE_RE = re.compile(r"^(docker-)?compose[^/]*\.ya?ml$")
REQUIREMENTS_RE = re.compile(r"(^|/)([^/]*requirements[^/]*|requirements/[^/]+)\.txt$")
IMAGE_RE = re.compile(r"^\w[\w./:-]*$")
DEV_RE = re.compile(r"(^|[-_./])(dev|develop|development|test|tests|testing|lint|docs|ci)($|[-_./])", re.I)
PIP_RE = re.compile(r"^([A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)\s*(?:\[[^\]]*\])?\s*\(?((?:[<>=!~][^;)]*)?)\)?\s*(?:;.*|@.*)?$")


def _line(lines, pattern, start=0):
    """The number, from 1, of the first line at or after index <start> that matches, or 0."""
    return next((n + 1 for n in range(start, len(lines)) if re.search(pattern, lines[n])), 0)


def _json(text):
    data = json.loads(text)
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
            if alias:
                name, version = alias.group(1), alias.group(2) or ""
            if not re.match(r"(workspace|file|link|portal):|\.{0,2}/", version):
                yield name, group, version, n


def _composer(text, path):
    data = _json(text)
    for section, group in (("require", "runtime"), ("require-dev", "dev")):
        for name, version, n in _json_section(text, data, section):
            if name == "php" or "/" in name:
                yield name, "platform" if name == "php" else group, version, n


def _pip(line):
    """(name, version) of one requirement, or None for an option, a path or a URL."""
    m = PIP_RE.match(re.sub(r"(^|\s)#.*$|\s--\w.*$|\\$", "", line.rstrip()).strip())
    return (m.group(1).lower(), m.group(2).strip()) if m else None


def _requirements(text, path):
    for n, ln in enumerate(text.split("\n"), 1):
        got = _pip(ln)
        if got:
            yield got[0], "dev" if DEV_RE.search(path) else "runtime", got[1], n


def _pyproject(text, path):
    import tomllib  # Python 3.11's; without it the file is listed as unread
    data, lines = tomllib.loads(text), text.split("\n")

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
    poetry = [("tool.poetry.dependencies", table("tool", "poetry", "dependencies"), "runtime"),
              ("tool.poetry.dev-dependencies", table("tool", "poetry", "dev-dependencies"), "dev")]
    poetry += [("tool.poetry.group.%s.dependencies" % g, table("tool", "poetry", "group", g, "dependencies"), "dev") for g in table("tool", "poetry", "group")]
    for header, held, group in poetry:
        start = _line(lines, r"^\s*\[%s\]" % re.escape(header))
        for name, v in held.items():
            if isinstance(v, dict) and not isinstance(v.get("version"), str):
                continue  # a path, or a git repository
            v = v["version"] if isinstance(v, dict) else v if isinstance(v, str) else ""
            yield name.lower(), "platform" if name == "python" else group, v, _line(lines, r"^\s*[\"']?%s[\"']?\s*=" % re.escape(name), start) or start or 1


def _image(ref, known):
    """(name, tag) of an image reference, its variables filled from <known> or their own defaults; None where one has
    neither, or where what is left is no image's name."""
    def fill(m):
        v = known.get(m.group(1) or m.group(4)) or (m.group(3) if m.group(2) == "-" else None)
        if v is None:
            raise KeyError
        return v
    try:
        ref = re.sub(r"\$\{(\w+)(?::?([-?+])([^}]*))?\}|\$(\w+)", fill, ref).split("@", 1)[0]
    except KeyError:
        return None
    if not IMAGE_RE.match(ref):
        return None
    name, _, tag = ref.rpartition(":")
    if not name or "/" in tag:
        name, tag = ref, ""
    return re.sub(r"^(docker\.io/)?(library/)?", "", name), tag


def _found(ref, known, n):
    """One image as a reader yields it, or what could not be told. The reference itself is not repeated: it may hold anything."""
    got = _image(ref, known)
    return (got[0], "platform", got[1], n) if got else (None, None, "an image named by a variable with no default, or by no image's name", n)


def _instructions(text):
    """(line, instruction) of a Dockerfile, a continued one joined and its comments left out."""
    held, at = "", 0
    for n, ln in enumerate(text.split("\n"), 1):
        if ln.lstrip().startswith("#") or held and not ln.strip():
            continue
        at = at if held else n
        held += ln.rstrip()
        if held.endswith("\\"):
            held = held[:-1] + " "
            continue
        yield at, held.strip()
        held = ""
    if held:
        yield at, held.strip()


def _dockerfile(text, path):
    known, stages = {}, {"scratch"}
    for n, ln in _instructions(text):
        arg = re.match(r"^ARG\s+(\w+)=[\"']?([^\"'\s]*)", ln, re.I)
        m = re.match(r"^FROM\s+(?:--\S+\s+)*(\S+)(?:\s+AS\s+(\S+))?", ln, re.I)
        copied = re.match(r"^COPY\s+(?:--\S+\s+)*?--from=(\S+)", ln, re.I)
        if arg:
            known.setdefault(arg.group(1), arg.group(2))
        ref = (m or copied).group(1) if m or copied else None
        if ref and ref.lower() not in stages and not (copied and ref.isdigit()):
            yield _found(ref, known, n)
        if m and m.group(2):
            stages.add(m.group(2).lower())


def _scalar(v):
    """A YAML value written on its key's line, its anchor's name off; None for an alias, whose anchor is read where it stands."""
    v = re.sub(r"^&\S+\s*", "", v.strip())
    if v[:1] == "*" or not v:
        return None
    return v[1:].split(v[0], 1)[0] if v[0] in "\"'" else re.split(r"\s+#", v, maxsplit=1)[0].strip()


def _compose(text, path):
    lines = text.split("\n")
    depth = [len(ln) - len(ln.lstrip()) if ln.strip() and not ln.lstrip().startswith("#") else None for ln in lines]
    for n, ln in enumerate(lines):
        if depth[n] is None:
            continue
        flow = re.search(r"\{(.*[\s,])?[\"']?image[\"']?:\s*([^,{}]*(?:\$\{[^}]*\}[^,{}]*)*)", ln)
        m = re.match(r"^\s+[\"']?image[\"']?:\s*(.+)$", ln)
        if not (flow or m):
            continue
        a = b = n
        while not flow and a and (depth[a - 1] is None or depth[a - 1] >= depth[n]):
            a -= 1
        while not flow and b + 1 < len(lines) and (depth[b + 1] is None or depth[b + 1] >= depth[n]):
            b += 1
        if re.search(r"[{,\s]build:", ln) if flow else any(depth[i] == depth[n] and re.match(r"\s*[\"']?build[\"']?:", lines[i]) for i in range(a, b + 1)):
            continue  # built here, so the name is this project's own
        ref = _scalar(flow.group(2) if flow else m.group(1))
        if ref:
            yield _found(ref, {}, n + 1)


def _version(v):
    """A version as it may be shown. A package can be asked for by a URL, which can hold a credential: only its kind is kept."""
    v = v.strip()
    url = re.match(r"([A-Za-z][A-Za-z0-9+.-]*)://", v)
    if url:
        return url.group(1) + " URL"
    return "git URL" if re.match(r"[^\s@/]+@[^\s:]+:", v) else v if v.isprintable() else ""


def _text(raw):
    """A package file's text, whichever way an editor marked it as UTF-8."""
    if b"\0" in raw:
        raise ValueError("it is not UTF-8 text")
    return raw.decode("utf-8-sig", "replace")


def _show(root, sha, path):
    r = subprocess.run(["git", "-C", root, "-c", "core.precomposeunicode=false", "show", "%s:%s" % (sha, path)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    if r.returncode:
        raise ValueError("git could not read it")
    return _text(r.stdout)


def _own(eco, text):
    """The name a package file gives its own package, which is no technology this project chose."""
    if eco in ("npm", "composer"):
        return _json(text).get("name")
    m = re.search(r"(?ms)^\[(?:project|tool\.poetry)\]\s*$(?:(?!^\[).)*?^name\s*=\s*[\"']([^\"']+)", text)
    return m.group(1).lower() if m else None


def _reader(path):
    base = path.rsplit("/", 1)[-1]
    if base in ("package.json", "composer.json", "pyproject.toml"):
        return {"package.json": ("npm", _npm), "composer.json": ("composer", _composer), "pyproject.toml": ("python", _pyproject)}[base]
    if REQUIREMENTS_RE.search(path):
        return "python", _requirements
    return ("container", _dockerfile) if DOCKER_RE.match(base) else ("container", _compose) if COMPOSE_RE.match(base) else (None, None)


def inventory(clones):
    out, rows, own = {"repos": [], "technologies": [], "unread": [], "problems": []}, [], set()
    for clone in clones:
        try:
            H.resolve(clone, "HEAD")
        except Abort as e:
            raise Abort("%s: %s" % (clone, "it has no commit" if "unknown ref" in str(e) else e))
        ref = "refs/remotes/origin/" + _default(clone, H.git(clone, "branch", "--show-current").strip())
        sha = H.resolve(clone, ref if _has(clone, ref) else "HEAD")
        name = (P._repo_path(clone) or "").rsplit("/", 1)[-1]
        name = name if "/" in (P._repo_path(clone) or "") and re.fullmatch(r"[\w.-]+", name) else os.path.basename(os.path.realpath(clone))
        if name in [r["name"] for r in out["repos"]]:
            raise Abort("two clones are named %s" % name)
        commit, date = H.git(clone, "log", "-1", "--format=%h %cs", sha).split()
        out["repos"].append({"name": name, "commit": commit, "date": date})
        files, catalog = sorted(H.list_files(clone, sha)), None

        def lost(kind, path, line, why):
            out["problems"].append(dict(H.problem(kind, path, line, why), repo=name))

        for path in files:
            folders = path.split("/")[:-1]
            if "node_modules" in folders or "vendor" in folders:
                continue
            eco, reader = _reader(path)
            if not eco or any(d.startswith(".") for d in folders):  # a hidden folder's container is a tool's more often than the product's
                if eco or UNREAD_RE.search(path):
                    out["unread"].append({"repo": name, "path": path})
                continue
            try:
                text = _show(clone, sha, path)
                got = list(reader(text, path))
                if eco != "container" and not REQUIREMENTS_RE.search(path):
                    own.add((eco, _own(eco, text)))
            except ImportError:
                out["unread"].append({"repo": name, "path": path})
                continue
            except ValueError as e:
                lost("unreadable", path, 0, " ".join(str(e).split()))
                continue
            for package, group, version, n in got:
                if package is None:
                    lost("unknown-image", path, n, version)
                    continue
                if version.startswith("catalog:"):
                    if catalog is None:
                        catalog = _show(clone, sha, "pnpm-workspace.yaml") if "pnpm-workspace.yaml" in files else ""
                    m = re.search(r"(?m)^\s+[\"']?%s[\"']?:\s*[\"']?([^\s\"'#]+)" % re.escape(package), catalog)
                    version = m.group(1) if m else ""
                rows.append((eco, package, group, {"repo": name, "version": _version(version), "path": path, "line": n}))
    found = {}
    for eco, package, group, place in rows:
        if (eco, package) in own:
            continue
        t = found.get((eco, package))
        if not t:
            t = found[eco, package] = {"n": len(found) + 1, "package": package, "ecosystem": eco, "group": group, "declared": []}
            out["technologies"].append(t)
        if group == "runtime" and t["group"] == "dev":
            t["group"] = "runtime"
        t["declared"].append(place)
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
    known = {t["n"]: t for t in inv["technologies"]}
    entries = plan.get("entries") if isinstance(plan, dict) else None
    if not isinstance(entries, list) or not entries or not all(isinstance(e, dict) for e in entries):
        raise Abort("the plan holds no entries")
    said = lambda v: re.sub(r"[\x7f-\x9f]", lambda m: "\\u%04x" % ord(m.group(0)), json.dumps(v, ensure_ascii=False))
    out, names, used = [], set(), set()
    for i, e in enumerate(entries, 1):
        pick = e.get("pick", [])
        ours = e.get("components"), e.get("source")  # a technology no file declares: a managed service, a hosted platform
        if pick and ours != (None, None):
            raise Abort("entry %d: components and source are the inventory's to say where it picks from one" % i)
        if not pick and not (isinstance(ours[0], list) and all(isinstance(c, str) and c.isprintable() for c in ours[0])
                             and isinstance(ours[1], str) and ours[1] and ours[1].isprintable()):
            raise Abort("entry %d: pick names no technology of the inventory, and no components and source are given" % i)
        if pick and not isinstance(pick, list) or pick and any(type(n) is not int or n not in known or n in used for n in pick) or pick and len(set(pick)) != len(pick):
            raise Abort("entry %d: pick names no technology of the inventory, or one already taken" % i)
        used |= set(pick)
        packages = list(dict.fromkeys(known[n]["package"] for n in pick))
        name, ring, note = e.get("name") or (packages[0] if len(packages) == 1 else None), e.get("ring", "adopt"), e.get("note", "")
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
            said(name), ring, e["quadrant"], said(sorted({d["repo"] for d in places}) if pick else ours[0]), said(". ".join(x for x in (about, note) if x)),
            said(_some(["%s %s:%d" % (d["repo"], d["path"], d["line"]) for d in places], "; ") if pick else ours[1])))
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
               "templates/STD-template.md", "tests/test_architecture.py"]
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

    # --- the state of the target
    with tempfile.TemporaryDirectory() as tmp:
        def look(name):
            code, out, err = cli("--state", "--root", os.path.join(tmp, name))
            check(code == 0, "state %s: %s" % (name, err))
            return out

        def remote(name, branch="main", push=True, files=None):
            """A clone <name> of a bare <name>.git, whose default branch is <branch>."""
            subprocess.run(["git", "init", "-q", "--bare", "-b", branch, os.path.join(tmp, name + ".git")], check=True)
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
        check("commit" in got and got["commit"] is None and got["dirty"] == ["a b.txt"], "state_no_commit: %r" % got)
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
                       "ssh": "git@github.com:a/b.git", "react": "npm:@preact/compat@^17", "vue": "catalog:", "own-lib": "*", "odd": "1\x7f"}}), "ui/package.json": '{"name": "own-lib", "dependencies": {"shop": "*"}}',
                       "pnpm-workspace.yaml": "packages:\n  - ui\ncatalog:\n  vue: ^3.5.0\n"}, origin="https://u:tok@host.example")
        got = said(out)
        check(not re.search("ghp_S|hunter2|tok", json.dumps(out)) and out["repos"][0]["name"] == "acme-api", "inv_no_credential: %r" % out)
        check({k: v[1][0][0] for k, v in got.items()} == {"ui": "git+https URL", "tar": "https URL", "ssh": "git URL", "@preact/compat": "^17", "vue": "^3.5.0", "odd": ""}, "inv_versions: %r" % got)
        check([scan({"README.md": "x"}, origin="https://h.example/r.git?token=tok")[1]["repos"][0]["name"], scan({"README.md": "x"}, origin="git@h:acme/shop.git")[1]["repos"][0]["name"]] == ["acme-api", "shop"], "inv_repo_name_is_a_name")
        # text as people's tools write it
        r = os.path.join(tmp, "enc")
        init(r)
        put(r, {"dev-requirements.txt": "black==24\n", "a/requirements.txt": "\ufeffdjango==5.2\nflask==3.0 --hash=sha256:cccc\nuvicorn==0.30 \\\n    --hash=sha256:aa \\\n    --hash=sha256:bb\nredis\n",
                "Dockerfile": "\ufeffFROM \\\n  # why\n  golang:1.25 AS b\nRUN psql -c \"SELECT 1 \\\n  FROM users\"\nCOPY --from=composer:2 /a /b\nCOPY --from=b /a /b\nCOPY --from=0 /a /b\n", "Dockerfile.md": "From the root run it\n",
                "Dockerfile-dev": "FROM node:26\n", "package.json": '\ufeff{"dependencies": {"vue": "3"}}', "x/pyproject.toml": '[project]\nname = "mypkg"\n[project.optional-dependencies]\nall = ["mypkg[dev]", "attrs"]\n',
                "compose.yml": "x: &i\n  image: &img postgres:16\nservices:\n  a:\n    image: *img\n  b: {image: \"redis:7\", restart: always}\n  c: {image: ours, build: .}\n  d:\n    image: \"mysql:${TAG:?set it}\"\n  e:\n    \"image\": 'nats:2'\n  f:\n    image: a^b\n"})
        with open(os.path.join(r, "requirements.txt"), "wb") as fh:
            fh.write("celery==5\n".encode("utf-16"))
        commit(r, {})
        code, out, err = cli("--inventory", r)
        got = {k: v[1] for k, v in dict(said(out, "npm"), **said(out, "python")).items()}
        check({k: got.get(k) for k in ("black", "django", "flask", "uvicorn", "redis", "vue")} == {"black": [("==24", "dev-requirements.txt", 1)], "django": [("==5.2", "a/requirements.txt", 1)],
              "flask": [("==3.0", "a/requirements.txt", 2)], "uvicorn": [("==0.30", "a/requirements.txt", 3)], "redis": [("", "a/requirements.txt", 6)], "vue": [("3", "package.json", 1)]}, "inv_text: %s %r" % (err, got))
        check({k: v[1] for k, v in said(out, "container").items()} == {"golang": [("1.25", "Dockerfile", 1)], "composer": [("2", "Dockerfile", 6)], "node": [("26", "Dockerfile-dev", 1)],
              "postgres": [("16", "compose.yml", 2)], "redis": [("7", "compose.yml", 6)], "nats": [("2", "compose.yml", 11)]}, "inv_images: %r" % said(out, "container"))
        check(sorted((p["file"], p["line"]) for p in out.get("problems", [])) == [("compose.yml", 9), ("compose.yml", 13), ("requirements.txt", 0)], "inv_says_what_it_lost: %r" % out.get("problems"))
        check("mypkg" not in got and ("attrs" in got or bool(out["unread"])), "inv_own_python_package: %r" % got)
        init(os.path.join(tmp, "hollow"))
        code, _, err = cli("--inventory", r, os.path.join(tmp, "hollow"))
        check(code == 2 and "hollow" in err, "inv_names_the_clone_it_cannot_read: %s" % err)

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
        _, code, out, err = draw(full[:1], keep=ar)
        check(code == 0 and text(ar, "radar/radar.yaml").count("- name:") == 1 and text(ar, "index.yaml").count("path: radar/radar.yaml") == 1, "radar_written_again_replaces: %s" % err)
        ar, code, out, err = draw(full, "--check")
        check(code == 0 and not os.path.exists(os.path.join(ar, "radar")), "radar_check_writes_nothing: %s" % err)
        for what, entries in (("unknown n", [dict(L, pick=[9])]), ("no pick", [dict(L, pick=[])]), ("a ring", [dict(L, ring="keep")]), ("a quadrant", [dict(L, quadrant="x")]), ("no entry", []),
                              ("no source", [{k: v for k, v in named.items() if k != "source"}]), ("both", [dict(named, pick=[1])]), ("two names", [L, dict(L, pick=[2], name="LARAVEL")]), ("one n twice", [L, dict(L, name="Other")]), ("a name", [dict(L, name="a\nb")]), ("no list", None)):
            ar, code, out, err = draw(entries)
            check(code == 2 and not os.path.exists(os.path.join(ar, "radar")) and "radar" not in text(ar, "index.yaml"), "radar_refuses %s: %r" % (what, out))

    print("architecture-init selftest: " + ("FAIL" if failures else "PASS"))
    for f in failures:
        print("  " + f)
    return 1 if failures else 0


def main():
    ap = argparse.ArgumentParser(description="Set up an architecture repository: its foundation and its radar.")
    ap.add_argument("--root", help="the repository to set up")
    ap.add_argument("--foundation", metavar="ANSWERS", help="write the bundled files, filled from an answers file")
    ap.add_argument("--state", action="store_true", help="print what the repository holds already")
    ap.add_argument("--replace", action="append", default=[], metavar="PATH", help="with --foundation: write over this file")
    ap.add_argument("--ci", choices=("github", "gitlab"), help="with --foundation: write that host's pipeline file too")
    ap.add_argument("--inventory", nargs="+", metavar="CLONE", help="print the technologies the clones' package files declare")
    ap.add_argument("--radar", metavar="PLAN", help="write the radar a plan file picks from an inventory")
    ap.add_argument("--from", dest="from_", metavar="INVENTORY", help="with --radar: the file --inventory printed")
    ap.add_argument("--check", action="store_true", help="with --radar: validate the plan and write nothing")
    ap.add_argument("--selftest", action="store_true", help="run the built-in fixtures and exit")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    modes = [m for m in ("state", "foundation", "inventory", "radar") if getattr(a, m)]
    if len(modes) != 1 or not (a.root or a.inventory) or bool(a.radar) != bool(a.from_):
        print("architecture-init: give exactly one of --state, --foundation, --inventory, --radar, with --root for all but "
              "--inventory and --from for --radar", file=sys.stderr)
        return 2

    def load(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)

    try:
        if a.state:
            out = state(a.root)
        elif a.inventory:
            out = inventory(a.inventory)
        elif a.radar:
            out = radar(a.root, load(a.from_), load(a.radar), a.check)
        else:
            out = foundation(a.root, load(a.foundation), a.replace, a.ci)
    except Exception as e:  # anything unexpected is "could not run", never a partial result
        print("architecture-init: not run (%s: %s)" % (type(e).__name__, " ".join(str(e).split())), file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2))  # ASCII-escaped: valid JSON on any stdout encoding
    return 0


if __name__ == "__main__":
    sys.exit(main())
