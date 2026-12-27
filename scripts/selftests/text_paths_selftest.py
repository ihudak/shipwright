#!/usr/bin/env python3
"""text_paths_selftest.py [<repository>] -- the programs that stand in the texts of commands, agents and references and ask where a
path lies find a folder under either spelling of its accents where the disk does, as a Mac's does, and take two folders for two
where it holds two. The path test and the clone test are asked their other questions here too.

A letter with an accent can be written as one sign or as two. What a person types has mostly the one, a disk can hold the other,
and a Mac's disk finds the folder by either, so a program that compares two whole paths as text takes a repository for another
folder than itself. Each program is read out of its text and asked, of a folder that is held in the one spelling and named in the
other, and the other way round: for the folder itself, and for one inside it. On a disk that finds a name by either spelling it is
run as a command runs it; on another, in this process, with the calls that ask the disk answering as a Mac's does. There the same
questions are asked of two folders as well. Exit 0 where every answer is the right one. Standard library only.
"""
import contextlib
import glob
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FAILED, ASKED = [], [0]


def program(path, holds):
    """The one program of a text that holds these words, as Python reads it."""
    with open(os.path.join(ROOT, "plugins", *path.split("/")), encoding="utf-8") as fh:
        text = fh.read()
    found = re.findall(r"-c '([^']+)'|<<'EOF'\n(.*?)\nEOF\n", text, re.S)
    found = {a or b for a, b in found if holds in (a or b)}
    if len(found) != 1:
        sys.exit("text_paths_selftest: %s holds %d programs with %r, not one" % (path, len(found), holds))
    return found.pop()


def held(path):
    """A path as this disk holds it, each name of it in the spelling the folder above lists, where it stands."""
    raw = isinstance(path, bytes)
    at, parts = "/", os.fsdecode(path).split("/")
    for name in filter(None, parts):
        if not REAL["lexists"](os.path.join(at, name)):
            with contextlib.suppress(OSError):
                name = next((n for n in REAL["listdir"](at) if unicodedata.normalize("NFC", n) == unicodedata.normalize("NFC", name)), name)
        at = os.path.join(at, name)
    return os.fsencode(at) if raw else at


REAL = {"listdir": os.listdir, "lstat": os.lstat}


def lexists(path):
    try:
        REAL["lstat"](path)
    except (OSError, ValueError):
        return False
    return True


REAL["lexists"] = lexists


@contextlib.contextmanager
def a_macs_disk():
    """The calls by which the programs ask the disk, and write to it, each taking a name in either spelling."""
    names = ("stat", "lstat", "readlink", "listdir", "scandir", "open", "mkdir", "unlink")
    was = {name: getattr(os, name) for name in names}

    def either(call):
        return lambda path, *a, **k: call(held(path) if isinstance(path, (str, bytes)) and os.path.isabs(path) else path, *a, **k)
    try:
        for name in names:
            setattr(os, name, either(was[name]))
        yield
    finally:
        for name in names:
            setattr(os, name, was[name])


def run(text, args, stand_in):
    """(exit code, what it printed, what it said on standard error) of a program."""
    if not stand_in:
        r = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", "-c", text, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return r.returncode, r.stdout.decode().strip(), r.stderr.decode().strip()
    out, err, code, argv = io.TextIOWrapper(io.BytesIO(), encoding="utf-8"), io.StringIO(), 0, sys.argv
    sys.argv = ["-c", *args]
    try:
        with a_macs_disk(), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                exec(compile(text, "<program>", "exec"), {"__name__": "__main__"})
            except SystemExit as end:
                code = end.code if isinstance(end.code, int) else 0 if end.code is None else 1
                if code == 1 and not isinstance(end.code, int):
                    print(end.code, file=err)
    finally:
        sys.argv = argv
    out.flush()
    return code, out.buffer.getvalue().decode().strip(), err.getvalue().strip()


def check(what, got, want):
    ASKED[0] += 1
    if got != want:
        FAILED.append(what)
        print("FAIL %s: %a, not %a" % (what, got, want))


def write(path, text=""):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def asked_with(folder, name, value):
    """A file of JSON a program is given."""
    write(os.path.join(folder, name), json.dumps(value, ensure_ascii=False))
    return os.path.join(folder, name)


def questions(tmp, top, named, sub, sub_named, stand_in, same, what):
    """Each program asked about the repository <top>, whose path the caller has as <named>, and its content root <sub>, which a
    profile writes as <sub_named>. same: whether these are one folder on this disk, or two."""
    inside, page, real = named + "/notes/a.md", named + "/" + sub + "/guide.md", os.path.realpath(top)
    place = program("docs-workflows/references/docs-workflow/repo-resolution.md", '"equal" if')
    contains = program("docs-workflows/references/docs-iteration/backlog-run.md", '"equal"')
    link = program("workflows-core/references/read-only-repos.md", "stopped at %r")
    ref = program("product-workflows/references/idea-format.md", '"inside": inside')
    returned = program("docs-workflows/references/docs-iteration/backlog-run.md", "capability_map[%d]")
    replace = program("docs-workflows/commands/document.md", "\"replace.json holds")
    put = program("docs-workflows/commands/document.md", "\"place.json holds")
    copy = program("docs-workflows/agents/doc-writer.md", "dest_roots, src_folders")

    def say(program_, *args):
        code, out, err = run(program_, args, stand_in)
        return out if code == 0 else "exit %d, %s" % (code, err or out)

    lies = lambda path: {named: "equal", inside: "inside"}[path] if same else "outside"
    for path in (named, inside):
        check("the place test, " + what, say(place, "/none:" + top, path), lies(path))
        check("the containment test, " + what, say(contains, top, path), lies(path))
    check("the place test of another folder, " + what, say(place, top, os.path.dirname(top) + "/other/a.md"), "outside")
    check("the path test, " + what, say(link, top, inside), "" if same else "exit 1, stopped at '..'")
    check("the path test of a file that is not there, " + what, say(link, top, named + "/new/b.md"), "" if same else "exit 1, stopped at '..'")
    check("the path test of the top itself, " + what, say(link, top, named), "exit 1, stopped at '..'")
    if same:
        for path, want in (("led/a.md", "led"), ("out.md", "out.md"), ("notes/../out.md", "notes/../out.md"), ("none/../notes/a.md", None),
                           ("none/../../x.md", "..")):
            check("the path test of %s, %s" % (path, what), say(link, top, named + "/" + path), "exit 1, stopped at %r" % want if want else "")
    check("a source's ref, " + what, json.loads(say(ref, top, inside)), {"ref": "notes/a.md" if same else "a.md", "inside": same})

    # what a scan of the repository gives back, less each page of the documentation
    given = asked_with(tmp, "scan.json", {"status": "OK", "repo_path": named, "capability_map": [{"theme": "t", "classification": "exists", "evidence": [
        {"path": sub + "/guide.md"}, {"path": "notes/a.md"}, {"path": named + "/notes/a.md"}, {"path": named + "/" + sub + "/guide.md"},
        {"path": top + "/notes/../notes/a.md"}, {"path": os.path.dirname(top) + "/../" + "/".join(top.split("/")[-2:]) + "/notes/a.md"},  # a .. is compared with nothing
        {"path": "src/deep/b.md"}, {"path": "src/page.md"}, {"path": "src/out.md"}, {"path": "src/new.py"}]}]})  # links to a folder of the content root, to a page of it, and out
    code, out, err = run(returned, (given, tmp + "/kept.json", top, sub_named), stand_in)
    left = [e["path"] for e in json.load(open(tmp + "/kept.json", encoding="utf-8"))["capability_map"][0]["evidence"]] if code == 0 else err
    check("a scan's return, " + what, left, (["notes/a.md", named + "/notes/a.md"] if same else ["notes/a.md"]) + ["src/out.md", "src/new.py"])

    # an image of a page that is replaced, one that is placed, and the copy of both
    asked = {"repo": top, "policy": None, "max_bytes": None, "public_prefix": None, "internal_prefix": None, "source": None,
             "occurrences": [{"target": page, "old_url": "pic.png"}]}
    got = json.loads(say(replace, asked_with(tmp, "replace.json", asked)))["occurrences"][0]
    check("an image replaced in place, " + what, (got["form"], got.get("dest")), ("in-place", named + "/" + sub + "/pic.png") if same else ("refused", None))
    shot = tmp + "/shots/new.png"
    asked = {"repo": top, "policy": "in-repo", "root": "assets", "root_recorded": True, "max_bytes": 100, "public_prefix": None, "internal_prefix": None,
             "content_roots": [sub_named], "staging_dir": None, "screenshots": [{"target": page, "src": shot, "dir": None}]}
    reader = os.path.join(ROOT, "plugins", "docs-workflows", "scripts", "git-read.py")
    got = json.loads(say(put, asked_with(tmp, "place.json", asked), reader))["screenshots"][0]
    check("a screenshot placed by the profile, " + what, (got["form"], got.get("dest")), ("copy", real + "/assets/guide/image-1.png") if same else ("refused", None))
    asked = dict(asked, root_recorded=False, root="%s/assets" % sub, content_roots=[sub_named, "."][:1])
    if same:
        got = json.loads(say(put, asked_with(tmp, "place.json", asked), reader))["screenshots"][0]
        check("a screenshot under a content root, " + what, (got["form"], got.get("dest")), ("copy", real + "/" + sub + "/assets/guide/image-1.png"))
    asked = dict(asked, policy=None, root=None, max_bytes=None, screenshots=[{"target": page, "src": shot, "dir": named + "/notes"}])
    got = json.loads(say(put, asked_with(tmp, "place.json", asked), reader))["screenshots"][0]
    check("a screenshot in a folder that was chosen, " + what, (got["form"], got.get("dest")), ("copy", real + "/notes/image-1.png") if same else ("refused", None))
    asked = dict(asked, policy="cdn", public_prefix="https://cdn.example/x", content_roots=[sub_named], staging_dir=top + "/notes",
                 screenshots=[{"target": top + "/" + sub_named + "/guide.md", "src": named + "/notes/shot.png", "dir": None}])
    if same:
        got = json.loads(say(put, asked_with(tmp, "place.json", asked), reader))["screenshots"][0]
        check("a screenshot that is staged already, " + what, (got["form"], got.get("staging")), ("url", named + "/notes/shot.png"))
    dest = named + "/notes/copied.png"
    code, out, err = run(copy, (asked_with(tmp, "copies.json", {"dest_roots": [top], "src_folders": [], "pairs": [{"src": shot, "dest": dest}]}),), stand_in)
    out = json.loads(out)
    check("a copy into the repository, " + what, (out["copied"], [e["error"].startswith("dest lies under no root") for e in out["failed"]]), ([dest], []) if same else ([], [True]))
    for path in glob.glob(glob.escape(top) + "/notes/copied.png"):
        os.remove(path)


def repository(top, sub, away):
    """A repository with a folder of notes, a content root <sub> and a folder of code; led, a link to the notes; and links out of it, to <away>."""
    write(top + "/notes/a.md", "a\n")
    write(top + "/notes/shot.png", "x")
    write(top + "/" + sub + "/guide.md", "![x](pic.png)\n")
    write(top + "/" + sub + "/pic.png", "x")
    write(top + "/" + sub + "/deep/b.md", "b\n")
    os.mkdir(top + "/src")
    for name, to in ("led", "notes"), ("out.md", away), ("src/deep", "../%s/deep" % sub), ("src/page.md", "../%s/guide.md" % sub), ("src/out.md", away):
        os.symlink(to, top + "/" + name)
    subprocess.run(["git", "init", "-q", top], check=True)


def main():
    form = unicodedata.normalize
    with tempfile.TemporaryDirectory(prefix="text-paths-") as tmp:
        tmp = os.path.realpath(tmp)
        write(tmp + "/shots/new.png", "x")
        os.mkdir(tmp + "/" + form("NFC", "\u00e9"))
        folds = os.path.exists(tmp + "/" + form("NFD", "\u00e9"))
        for one, other in ("NFC", "NFD"), ("NFD", "NFC"):
            for place in "b\u00fccher", "b\u00fccher/repo":  # the repository's own folder, or one above it
                base = "%s/%s-%d/" % (tmp, one, len(place))
                sub = form(one, "\u00fcbersicht")
                repository(base + form(one, place), sub, tmp + "/shots/new.png")
                what = "held as %s, %s" % (one, "its own folder" if place.isalpha() else "one above it")
                for top, named, a, b in ((one, one, one, one), (one, other, one, one), (other, one, one, one), (one, one, one, other)):
                    if top == other:  # an answer names the repository by its real path, which is the caller's text
                        continue
                    questions(tmp, base + form(top, place), base + form(named, place), form(a, "\u00fcbersicht"), form(b, "\u00fcbersicht"), not folds, True,
                              "%s, named %s, its content root %s" % (what, named, b))
                # a link above the repository, or to it, is the user's own, whichever of the two paths leads through it
                os.symlink(form(one, "b\u00fccher"), base + "way")
                straight, led = base + form(one, place), base + "way" + form(one, place)[len(form(one, "b\u00fccher")):]
                questions(tmp, straight, led, sub, sub, not folds, True, what + ", named by way of a link")
                questions(tmp, led, straight, sub, sub, not folds, True, what + ", its top named by way of a link")
                link = program("workflows-core/references/read-only-repos.md", "stopped at %r")
                for text, args, want in ((link, (base + form(other, place), base + form(one, place) + "/notes/a.md"), (0, "", "")),
                                         (program("docs-workflows/references/docs-iteration/backlog-run.md", '"equal"'), (base + form(other, place), base + form(one, place)), (0, "equal", ""))):
                    check("the top itself named in the other spelling, " + what, run(text, args, not folds), want)
                if not folds:
                    two = base + form(other, place)
                    repository(two, sub, tmp + "/shots/new.png")
                    questions(tmp, base + form(one, place), two, sub, sub, False, False, what + ", and another folder has the other spelling")
                    # and two folders of one repository, of which the profile names one
                    top, twin = base + form(one, place), form(other, "\u00fcbersicht")
                    write(top + "/" + twin + "/guide.md", "two\n")
                    given = asked_with(tmp, "scan.json", {"status": "OK", "capability_map": [{"theme": "t", "evidence": [{"path": sub + "/guide.md"}, {"path": twin + "/guide.md"}]}]})
                    run(program("docs-workflows/references/docs-iteration/backlog-run.md", "capability_map[%d]"), (given, tmp + "/kept.json", top, sub), False)
                    check("a page of the other folder in a scan's return, " + what, json.load(open(tmp + "/kept.json", encoding="utf-8"))["capability_map"][0]["evidence"], [{"path": twin + "/guide.md"}])
        # the clone test's second line, a command of the shell: a clone, by its own path, by a link to it and in the other spelling
        with open(os.path.join(ROOT, "plugins", "workflows-core", "references", "read-only-repos.md"), encoding="utf-8") as fh:
            told = re.search(r"`(test \"\$\(git [^`]*rev-parse --show-toplevel\)\" -ef '<path>')`", fh.read())
        clone, other = tmp + "/NFC-6/" + form("NFC", "b\u00fccher"), tmp + "/NFC-6/" + form("NFD", "b\u00fccher")
        os.mkdir(clone + "/src/.git")
        for path, want in (clone, True), (tmp + "/NFC-6/way", True), (clone + "/notes", False), (clone + "/src", False), (tmp + "/none", False), (other, True):
            if path != other or folds:
                r = subprocess.run(["sh", "-c", told[1].replace("<path>", path)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) if told else None
                check("the clone test of %s" % path[len(tmp):], r and (r.returncode == 0, r.stdout), (want, b""))
        # a relative path, asked from the folder itself, whose name the disk gives
        if folds:
            top = tmp + "/NFD-6/" + form("NFC", "b\u00fccher")
            r = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", "-c", link, top, "notes/a.md"], cwd=top, stderr=subprocess.PIPE)
            check("a relative path", (r.returncode, r.stderr), (0, b""))
    print("text_paths_selftest: %s, %d answers, on a disk that %s" % ("FAIL (%d)" % len(FAILED) if FAILED else "PASS", ASKED[0], "finds a name by either spelling" if folds else "holds two"))
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
