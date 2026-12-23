#!/usr/bin/env python3
"""architecture-init.py — the deterministic half of the init-architecture command.

  architecture-init.py --foundation <answers.json> --root <dir> [--replace <path>]… [--ci github|gitlab]
  architecture-init.py --state --root <dir>
  architecture-init.py --selftest

--state: what the repository at <dir> holds already — its default branch, its remote, whether it is an architecture
repository, what else is in it, and the branches of an earlier run. Reads only.
--foundation: writes the files bundled in ../scaffold/architecture into <dir>, with {"project", "approver", "date"}
from the answers file in their placeholders, and an applied.yaml that already holds the one decision they record. A
file that is there already is left as it stands and listed, unless --replace names it.

Git and the ledger are read and written through architecture-harvest.py and architecture-apply.py, loaded from beside
this file. Python standard library only.

Exit 0: it ran — problems are listed in the JSON. Exit 2: it could not run, and wrote nothing.
"""

import argparse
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
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", out["date"]):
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
    path = root
    for part in rel.split("/"):
        path = os.path.join(path, part)
        if os.path.islink(path):
            raise Abort("%s is reached through a symbolic link" % rel)
    if os.path.lexists(path) and not os.path.isfile(path):
        raise Abort("%s is not a file" % rel)
    return path


def _write(root, files):
    """Write {path: text}, every path looked at before the first is written."""
    for path, body in [(_regular(root, rel), body) for rel, body in files.items()]:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as fh:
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
        if there == files[rel].encode("utf-8"):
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
    """Origin's HEAD branch; where nothing recorded it, main or master, whichever origin holds; else the one checked out."""
    try:
        name = H.git(root, "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD").strip()[len("origin/"):]
        if _has(root, "refs/remotes/origin/" + name):
            return name
    except Abort:
        pass
    held = [b for b in ("main", "master") if _has(root, "refs/remotes/origin/" + b)]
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
    out = {"commit": None, "branch": branch, "default": default, "host": _host(root), "dirty": dirty, "ahead": 0,
           "origin": "none" if "origin" not in remotes else "ok" if _has(root, "refs/remotes/origin/" + default) else "empty",
           "sources": [], "other": [], "other_count": 0, "pending": []}
    if not _has(root, "HEAD"):
        return out
    files = H.list_files(root, H.resolve(root, "HEAD"))
    other = [p for p in files if not HOUSEKEEPING_RE.match(p) and p not in _sources(files)]
    out.update(commit=H.git(root, "rev-parse", "--short", "HEAD").strip(), sources=_sources(files), other=other[:20], other_count=len(other))
    if out["origin"] == "ok" and _has(root, "refs/heads/" + default):
        out["ahead"] = int(H.git(root, "rev-list", "--count", "refs/remotes/origin/%s..refs/heads/%s" % (default, default)))
    for ref in H.git(root, "for-each-ref", "--format=%(refname)", "--no-merged", "HEAD", "refs/heads", "refs/remotes/origin").split():
        if ref != "refs/remotes/origin/HEAD" and set(_sources(H.list_files(root, ref))) - set(files):
            out["pending"].append(re.sub(r"^refs/(heads|remotes)/", "", ref))
    return out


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
        for host, path in (("github", ".github/workflows/architecture.yml"), ("gitlab", ".gitlab-ci.yml"), (None, None)):
            to = os.path.join(tmp, "ci-%s" % host)
            code, out, err = cli("--foundation", answers(), "--root", to, *(["--ci", host] if host else []))
            check(code == 0 and tree(to) == sorted(WRITTEN + ([path] if path else [])), "foundation_ci %s: %s %r" % (host, err, out))
        for n, bad in enumerate(("a\nb", "a|b", "a`b", "a{{b", "x" * 81, "", "  ", 7, None)):
            to = os.path.join(tmp, "bad-%d" % n)
            code, out, err = cli("--foundation", answers(project=bad), "--root", to)
            check(code == 2 and "project" in err and not os.path.exists(to), "answers_refused %r: %s" % (bad, err))
        code, out, err = cli("--foundation", answers(date="tomorrow"), "--root", os.path.join(tmp, "bad-date"))
        check(code == 2 and "date" in err, "answers_refused date: %s" % err)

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
        commit(r, {"index.yaml": "artifacts: []\n"})
        git(r, "switch", "-q", "main")
        check(look("again").get("pending") == ["docs/init-1"], "state_pending: %r" % look("again"))
        git(r, "push", "-q", "origin", "docs/init-1")
        git(r, "branch", "-q", "-D", "docs/init-1")
        check(look("again").get("pending") == ["origin/docs/init-1"], "state_pending_on_origin: %r" % look("again"))
        git(r, "merge", "-q", "--squash", "origin/docs/init-1")
        git(r, "commit", "-q", "-m", "squashed")
        check(look("again").get("pending") == [] and look("again").get("sources") == ["index.yaml"], "state_pending_squashed: %r" % look("again"))
        for url, host in (("git@github.com:o/r.git", "github"), ("https://u:tok@gitlab.example.org/g/r", "gitlab"), ("https://example.org/github/r", None),
                          ("ssh://git@gitlab.example.org:22/g/r.git", "gitlab")):
            git(r, "remote", "set-url", "origin", url)
            got = look("again")
            check(got.get("host") == host and "tok" not in json.dumps(got), "state_host %s: %r" % (url, got))
        put(tmp, {"plain/a": "x"})
        for bad in ("plain", "missing", os.path.join("kb", "radar")):
            code, _, err = cli("--state", "--root", os.path.join(tmp, bad))
            check(code == 2 and err.count("\n") == 1, "state_refuses %s: %s" % (bad, err))

    print("architecture-init selftest: " + ("FAIL" if failures else "PASS"))
    for f in failures:
        print("  " + f)
    return 1 if failures else 0


def main():
    ap = argparse.ArgumentParser(description="Set up an architecture repository: its foundation.")
    ap.add_argument("--root", help="the repository to set up")
    ap.add_argument("--foundation", metavar="ANSWERS", help="write the bundled files, filled from an answers file")
    ap.add_argument("--state", action="store_true", help="print what the repository holds already")
    ap.add_argument("--replace", action="append", default=[], metavar="PATH", help="with --foundation: write over this file")
    ap.add_argument("--ci", choices=("github", "gitlab"), help="with --foundation: write that host's pipeline file too")
    ap.add_argument("--selftest", action="store_true", help="run the built-in fixtures and exit")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.root or bool(a.foundation) == a.state:
        print("architecture-init: give --root and exactly one of --state, --foundation", file=sys.stderr)
        return 2
    try:
        if a.state:
            print(json.dumps(state(a.root), indent=2))
            return 0
        with open(a.foundation, encoding="utf-8") as fh:
            out = foundation(a.root, json.load(fh), a.replace, a.ci)
    except Exception as e:  # anything unexpected is "could not run", never a partial result
        print("architecture-init: not run (%s: %s)" % (type(e).__name__, " ".join(str(e).split())), file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2))  # ASCII-escaped: valid JSON on any stdout encoding
    return 0


if __name__ == "__main__":
    sys.exit(main())
